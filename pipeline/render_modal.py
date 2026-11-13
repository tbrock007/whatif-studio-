"""Renders an episode's plan.json on Modal GPUs (EEVEE first, Cycles fallback) -> <ep>/frames/<shot>/NNNN.jpg
   EP=episodes/<ep> modal run pipeline/render_modal.py"""
import io, os, time, json, zipfile, shutil, tempfile
from pathlib import Path
import modal

ROOT = Path(__file__).resolve().parent.parent
EP = Path(os.environ.get("EP", "episodes/ep2_sga"))
EPD = (ROOT / EP) if not EP.is_absolute() else EP

image = (modal.Image.debian_slim(python_version="3.13")
         .apt_install("libxrender1", "libxxf86vm1", "libxfixes3", "libxi6", "libxkbcommon0", "libsm6", "libgl1", "libegl1", "libgomp1")
         .pip_install("bpy==5.3.0")
         .add_local_dir(ROOT / "kit", "/root/kit")
         .add_local_dir(EPD, "/root/ep", ignore=["frames", "voice", "*.wav", "*.mp4", "*.zip"]))
app = modal.App("whatif-render", image=image)


def _run(args, engine, out):
    import subprocess
    env = dict(os.environ, GPU="1", JPEG="1", OUT_DIR=out, KIT_DIR="/root/kit", ENGINE=engine)
    while args and "=" in args[-1]:   # trailing KEY=VALUE args become env for the scene (NOBLUR=1, TAA=8, ...)
        k, v = args[-1].split("=", 1); env[k] = v; args = args[:-1]
    return subprocess.run(["python", "/root/ep/scene.py", *args], env=env, capture_output=True, text=True, cwd="/root/ep")


def _count(out):
    return sum(1 for _, _, fs in os.walk(out) for f in fs if f.endswith(".jpg"))


@app.function(gpu=["L4", "A10G", "T4"], cpu=4.0, memory=8192, timeout=int(os.environ.get("CHUNK_TIMEOUT", "900")), retries=0, max_containers=10)
def render(args: list, prefer: str = "EEVEE") -> bytes:
    out = tempfile.mkdtemp(); t0 = time.time(); used = prefer
    import subprocess, glob
    gi = subprocess.run("nvidia-smi --query-gpu=name --format=csv,noheader; ls /usr/share/glvnd/egl_vendor.d/ 2>&1; ls /usr/lib/x86_64-linux-gnu/ | grep -i nvidia | head -5",
                        shell=True, capture_output=True, text=True).stdout
    p = _run(args, prefer, out)
    if p.returncode != 0 or _count(out) == 0:
        shutil.rmtree(out); out = tempfile.mkdtemp(); used = "CYCLES"
        p = _run(args, "CYCLES", out)
    n = _count(out)
    if p.returncode != 0 or n == 0:
        raise RuntimeError(f"{args} failed on {used}:\n{(p.stdout + p.stderr)[-2500:]}")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_STORED) as z:
        for root, _, fs in os.walk(out):
            for f in fs:
                z.write(os.path.join(root, f), os.path.relpath(os.path.join(root, f), out))
    shutil.rmtree(out)
    print(args, used, n, f"{time.time() - t0:.0f}s", "| HW:", gi.replace("\n", " ; "))
    timing = "\n".join(l for l in p.stdout.splitlines() if l.startswith(("BUILD", "FRAME", "SECONDS", "GL")))
    if os.environ.get("PROBE") or True:
        with zipfile.ZipFile(buf, "a") as z:
            z.writestr(f"logs/{'_'.join(a.replace('=', '-').replace(' ', '') for a in args)}.txt", f"engine {used}\nHW {gi}\n{timing}\n")
    return buf.getvalue()


@app.local_entrypoint()
def main(scale: float = 0.75, probe: bool = False, max_cost: float = 5.0, env: str = "", variants: str = ""):
    plan = json.load(open(EPD / "plan.json"))
    if probe:
        plan = [plan[len(plan) // 2][:2] + [plan[len(plan) // 2][1] + 6]]
    def have(n, f0, f1):  # frames restored from an earlier, interrupted run
        return all((EPD / "frames" / n / f"{f:04d}.jpg").exists() for f in range(f0, f1))
    todo = plan if probe else [c for c in plan if not have(*c)]
    if len(todo) < len(plan):
        print(f"Resuming: {len(plan) - len(todo)} of {len(plan)} chunks already rendered")
    E = env.split()
    jobs = [(["chunk", n, str(f0), str(f1), str(scale), *E],) for n, f0, f1 in todo]
    if probe and variants:   # same 6 frames under several settings, side by side: "NOBLUR=1|TAA=8 NOBLUR=1"
        n, f0, f1 = todo[0]
        jobs = [(["chunk", n, str(f0), str(f1), str(scale), *v.split()],) for v in [""] + variants.split("|")]
    if not probe and todo:
        # cost gate: time 6 frames of a middle chunk, project the whole run, refuse if it's over max_cost
        n, f0, f1 = todo[len(todo) // 2]
        data = render.remote(["chunk", n, str(f0), str(min(f1, f0 + 6)), str(scale), *E])
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            log = "".join(z.read(nm).decode() for nm in z.namelist() if nm.startswith("logs/"))
        build = next(float(l.split()[1]) for l in log.splitlines() if l.startswith("BUILD"))
        fr = sorted(float(l.split()[2]) for l in log.splitlines() if l.startswith("FRAME"))[1:]  # drop the warm-up frame
        per = sum(fr) / max(1, len(fr)); frames = sum(b - a for _, a, b in todo)
        hours = (frames * per + len(todo) * (build + 20)) / 3600
        cost = hours * float(os.environ.get("RATE_PER_HOUR", "1.25"))
        print(f"COST GATE: build {build:.0f}s, {per:.2f}s/frame, {frames} frames, {len(todo)} chunks -> ~{hours:.1f} GPU-hours, ~${cost:.2f} (cap ${max_cost:.2f})", flush=True)
        if cost > max_cost:
            raise SystemExit(f"Refusing to render: projected ${cost:.2f} is over the ${max_cost:.2f} cap. Speed the scene up or rerun with a higher max_cost.")
    print(f"Rendering {len(jobs)} jobs for {EPD.name}")
    t0 = time.time(); done = 0
    for data in render.starmap(jobs, order_outputs=False):
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            z.extractall(EPD / "frames")
            if probe:
                for nm in z.namelist():
                    if nm.startswith("logs/"):
                        print(z.read(nm).decode())
        done += 1
        print(f"  {done}/{len(jobs)} ({time.time() - t0:.0f}s)", flush=True)
