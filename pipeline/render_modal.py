"""Renders an episode's plan.json on Modal GPUs (EEVEE first, Cycles fallback) -> <ep>/frames/<shot>/NNNN.jpg
   EP=episodes/<ep> modal run pipeline/render_modal.py"""
import io, os, time, json, zipfile, shutil, tempfile
from pathlib import Path
import modal

ROOT = Path(__file__).resolve().parent.parent
EP = Path(os.environ.get("EP", "episodes/ep2_sga"))
EPD = (ROOT / EP) if not EP.is_absolute() else EP

image = (modal.Image.debian_slim(python_version="3.13")
         .apt_install("libxrender1", "libxxf86vm1", "libxfixes3", "libxi6", "libxkbcommon0", "libsm6", "libgl1", "libegl1", "libgomp1",
                      "libegl-mesa0", "libgl1-mesa-dri", "libglx-mesa0")
         .pip_install("bpy==5.3.0")
         .add_local_dir(ROOT / "kit", "/root/kit")
         .add_local_dir(EPD, "/root/ep", ignore=["frames", "voice", "*.wav", "*.mp4", "*.zip"]))
app = modal.App("whatif-render", image=image)


def _run(args, engine, out, cpu=False):
    import subprocess
    env = dict(os.environ, JPEG="1", OUT_DIR=out, KIT_DIR="/root/kit", ENGINE=engine)
    if not cpu:
        env["GPU"] = "1"
    while args and "=" in args[-1]:   # trailing KEY=VALUE args become env for the scene (NOBLUR=1, TAA=8, ...)
        k, v = args[-1].split("=", 1); env[k] = v; args = args[:-1]
    return subprocess.run(["python", "/root/ep/scene.py", *args], env=env, capture_output=True, text=True, cwd="/root/ep")


def _count(out):
    return sum(1 for _, _, fs in os.walk(out) for f in fs if f.endswith(".jpg"))


GPUS = ["T4", "L4"]            # T4 renders this style as fast as L4 with blur off, for ~25% less
RATE = {"T4": 0.59, "L4": 0.80, "A10": 1.10}   # $/hr GPU (modal.com/pricing); + CPU/memory below
CPU, MEM_GB = 2.0, 8
CPU_MEM_RATE = CPU * 0.0472 + MEM_GB * 0.0080
TIMEOUT = 1500                 # one container's bundle; the gate refuses plans that would come close
CPU_BOX = 16                   # CPU-only render: software GL (the same path the local QA uses), no GPU shader-compile gaps
CPU_BOX_RATE = CPU_BOX * 0.0472 + 16 * 0.0080


@app.function(gpu=GPUS, cpu=CPU, memory=MEM_GB * 1024, timeout=TIMEOUT, retries=0, max_containers=10)
def render(args: list, prefer: str = "EEVEE") -> bytes:
    return _render(args, prefer)


@app.function(cpu=CPU_BOX, memory=16 * 1024, timeout=TIMEOUT, retries=0, max_containers=10)
def render_cpu(args: list, prefer: str = "EEVEE") -> bytes:
    os.environ["LP_NUM_THREADS"] = str(CPU_BOX)
    return _render(args, prefer, cpu=True)


def _render(args, prefer, cpu=False):
    out = tempfile.mkdtemp(); t0 = time.time(); used = prefer
    import subprocess, glob
    gi = f"CPU x{CPU_BOX} llvmpipe" if cpu else subprocess.run("nvidia-smi --query-gpu=name --format=csv,noheader; ls /usr/share/glvnd/egl_vendor.d/ 2>&1; ls /usr/lib/x86_64-linux-gnu/ | grep -i nvidia | head -5",
                        shell=True, capture_output=True, text=True).stdout
    p = _run(args, prefer, out, cpu)
    if p.returncode != 0 or _count(out) == 0:
        shutil.rmtree(out); out = tempfile.mkdtemp(); used = "CYCLES"
        p = _run(args, "CYCLES", out, cpu)
    n = _count(out)
    if p.returncode != 0 or n == 0:
        raise RuntimeError(f"{args} failed on {used}:\n{(p.stdout + p.stderr)[-2500:]}")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_STORED) as z:
        for root, _, fs in os.walk(out):
            for f in fs:
                z.write(os.path.join(root, f), os.path.relpath(os.path.join(root, f), out))
    shutil.rmtree(out)
    nb = sum(1 for l in p.stdout.splitlines() if l.startswith("BLANK"))
    print(args, used, n, f"{time.time() - t0:.0f}s", "blank retries", nb, "| HW:", gi.replace("\n", " ; "))
    timing = "\n".join(l for l in p.stdout.splitlines() if l.startswith(("BUILD", "FRAME", "SECONDS", "GL", "BLANK")))
    if os.environ.get("PROBE") or True:
        with zipfile.ZipFile(buf, "a") as z:
            z.writestr(f"logs/{'_'.join(a.replace('=', '-').replace(' ', '') for a in args)}.txt", f"engine {used}\nHW {gi}\n{timing}\n")
    return buf.getvalue()


@app.local_entrypoint()
def main(scale: float = 0.75, probe: bool = False, max_cost: float = 5.0, env: str = "", variants: str = ""):
    plan = json.load(open(EPD / "plan.json"))
    fn = render_cpu if os.environ.get("RENDER_CPU") == "true" else render
    print("BACKEND", "CPU" if fn is render_cpu else "GPU", flush=True)
    if probe:
        plan = [plan[len(plan) // 2][:2] + [plan[len(plan) // 2][1] + 6]]
    STEP = int(next((e.split("=")[1] for e in env.split() if e.startswith("STRIDE=")), "1"))
    def have(n, f0, f1):  # frames restored from an earlier, interrupted run
        return all((EPD / "frames" / n / f"{f:04d}.jpg").exists() for f in range(f0, f1, STEP))
    todo = plan if probe else [c for c in plan if not have(*c)]
    if len(todo) < len(plan):
        print(f"Resuming: {len(plan) - len(todo)} of {len(plan)} chunks already rendered")
    E = env.split()
    # one scene build per container: split the remaining frames into <= MAXC balanced bundles of plan chunks
    MAXC = int(os.environ.get("CONTAINERS", "10"))
    total = sum(b - a for _, a, b in todo)
    bundles, cur, acc = [], [], 0
    for c in todo:
        cur.append(c); acc += c[2] - c[1]
        if acc >= total / MAXC and len(bundles) < MAXC - 1:
            bundles.append(cur); cur, acc = [], 0
    if cur:
        bundles.append(cur)
    spec = lambda b: ",".join(f"{n}:{f0}:{f1}" for n, f0, f1 in b)
    jobs = [(["multi", spec(b), str(scale), *E],) for b in bundles]
    if probe and variants:   # same 6 frames under several settings, side by side: "BLUR=1|TAA=8"
        n, f0, f1 = todo[0]
        jobs = [(["chunk", n, str(f0), str(f1), str(scale), *v.split()],) for v in [""] + variants.split("|")]
    if not probe and todo:
        # cost gate: time 8 frames of a middle chunk on a real container, project the run, add 25% headroom,
        # refuse if that worst case is over max_cost. The number printed is the one to quote.
        n, f0, f1 = todo[len(todo) // 2]
        data = fn.remote(["chunk", n, str(f0), str(min(f1, f0 + 8)), str(scale), *E])
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            log = "".join(z.read(nm).decode() for nm in z.namelist() if nm.startswith("logs/"))
        L = log.splitlines()
        build = next(float(l.split()[1]) for l in L if l.startswith("BUILD"))
        fr = [float(l.split()[2]) for l in L if l.startswith("FRAME")]
        warm, per = fr[0], sum(sorted(fr[1:])[-4:]) / 4          # first frame compiles shaders; take the slowest 4 of the rest
        hw = next((l.split(None, 1)[1] for l in L if l.startswith("HW")), "")
        gpu_rate = max(RATE.values()) if not any(k in hw for k in RATE) else next(v for k, v in RATE.items() if k in hw)
        rate = CPU_BOX_RATE if fn is render_cpu else max(gpu_rate, max(RATE[g] for g in GPUS)) + CPU_MEM_RATE   # dearest GPU we might get
        stride = int(next((e.split("=")[1] for e in E if e.startswith("STRIDE=")), "1"))   # STRIDE=2: animate on twos
        secs = total / stride * per + len(bundles) * (build + warm + 30)
        est = secs / 3600 * rate; worst = est * 1.25
        print(f"COST GATE: {hw.strip()} build {build:.0f}s, {per:.2f}s/frame, {total} frames in {len(bundles)} containers "
              f"-> ~{secs / 3600:.2f} container-hours, ~${est:.2f}, worst case ${worst:.2f} (cap ${max_cost:.2f})", flush=True)
        longest = max(sum(c[2] - c[1] for c in b) for b in bundles) / stride * per + build + warm
        if longest > 0.7 * TIMEOUT:
            raise SystemExit(f"Refusing to render: one container would need ~{longest / 60:.0f} min, too close to the {TIMEOUT // 60} min limit.")
        if worst > max_cost:
            raise SystemExit(f"Refusing to render: worst case ${worst:.2f} is over the ${max_cost:.2f} cap.")
    if not jobs:   # every frame already rendered (e.g. an overlay-only fix): nothing to send to Modal
        print(f"Nothing to render for {EPD.name}: all frames cached"); return
    print(f"Rendering {len(jobs)} jobs for {EPD.name}")
    t0 = time.time(); done = 0
    for data in fn.starmap(jobs, order_outputs=False):
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            z.extractall(EPD / "frames")
            if probe:
                for nm in z.namelist():
                    if nm.startswith("logs/"):
                        print(z.read(nm).decode())
        done += 1
        print(f"  {done}/{len(jobs)} ({time.time() - t0:.0f}s)", flush=True)
