"""Render an episode on THIS computer (no Modal): checks -> GPU render -> sound -> captions -> mp4.

    python pipeline/render_local.py episodes/ep6_allstar            # full render
    python pipeline/render_local.py episodes/ep6_allstar --twos      # every other frame (half the time)
    python pipeline/render_local.py episodes/ep6_allstar --jobs 3    # parallel Blender processes (default 2)
    python pipeline/render_local.py episodes/ep6_allstar --preview   # quick low-res check, no mp4

Needs: Python 3.11 (matching bpy), `pip install bpy==5.3.0 numpy soundfile pillow`, and ffmpeg on PATH.
Voice (voice.wav + timing.json) still comes from the GitHub voice workflow: git pull first.
Works on Windows, macOS and Linux. Frames already rendered are kept, so a stopped run picks up where it left off."""
import argparse, json, os, shutil, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable


def run(cmd, **kw):
    print(">", " ".join(str(c) for c in cmd), flush=True)
    subprocess.run([str(c) for c in cmd], check=True, **kw)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--scale", type=float, default=0.75)
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--twos", action="store_true")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--skip-qa", action="store_true")
    ap.add_argument("--finish-only", action="store_true", help="frames already rendered: just sound + captions + mp4")
    a = ap.parse_args()
    EP = (ROOT / a.episode).resolve(); NAME = EP.name
    for need in ("timing.json", "voice.wav"):
        if not (EP / need).exists():
            sys.exit(f"{EP / need} missing: run the voice workflow on GitHub, then `git pull`.")
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg not found on PATH")

    t0 = time.time()
    frames = EP / ("preview_frames" if a.preview else "frames")
    if a.finish_only:
        return finish(EP, NAME, frames, t0)
    run([PY, ROOT / "pipeline" / "plan.py", EP])
    if not a.skip_qa:
        out = subprocess.run([PY, ROOT / "pipeline" / "qa.py", EP], capture_output=True, text=True)
        print("\n".join(l for l in out.stdout.splitlines() if l.startswith(("QA", "OVERLAP"))) or out.stderr[-2000:])
        if "OVERLAP" in out.stdout or out.returncode:
            sys.exit("QA failed: fix the overlaps above (or pass --skip-qa).")

    plan = json.load(open(EP / "plan.json"))
    stride = 6 if a.preview else (2 if a.twos else 1)
    scale = 0.2 if a.preview else a.scale
    have = lambda n, f0, f1: all((frames / n / f"{f:04d}.jpg").exists() for f in range(f0, f1, stride))
    todo = [c for c in plan if not have(*c)]
    print(f"{len(plan) - len(todo)} of {len(plan)} chunks already rendered; {len(todo)} to go", flush=True)

    # split the remaining chunks across N Blender processes, one scene build each
    groups = [todo[i::a.jobs] for i in range(a.jobs) if todo[i::a.jobs]]
    env = dict(os.environ, GPU="1", JPEG="1", ENGINE=os.environ.get("ENGINE", "EEVEE"), OUT_DIR=str(frames),
               KIT_DIR=str(ROOT / "kit"), STRIDE=str(stride))
    t0 = time.time(); procs = []
    for i, g in enumerate(groups):
        spec = ",".join(f"{n}:{f0}:{f1}" for n, f0, f1 in g)
        log = open(EP / f"render_{i}.log", "w")
        procs.append((subprocess.Popen([PY, str(EP / "scene.py"), "multi", spec, str(scale)], cwd=EP, env=env, stdout=log, stderr=subprocess.STDOUT), log))
    total = sum(f1 - f0 for _, f0, f1 in todo) // stride
    while any(p.poll() is None for p, _ in procs):
        time.sleep(15)
        done = sum(1 for d in frames.glob("*/*.jpg")) if frames.exists() else 0
        print(f"  {done} frames on disk, {time.time() - t0:.0f}s elapsed", flush=True)
    bad = [i for i, (p, _) in enumerate(procs) if p.returncode]
    if bad:
        sys.exit(f"render process(es) {bad} failed: see {EP}/render_<n>.log")
    print(f"rendered {total} frames in {time.time() - t0:.0f}s", flush=True)
    if a.preview:
        print(f"preview frames in {frames}"); return

    finish(EP, NAME, frames, t0)


def finish(EP, NAME, frames, t0):
    """sfx -> mix (+ edit) -> composite -> mux   (same as pipeline/finish.sh, without bash)"""
    run([PY, EP / "sfx.py"], cwd=EP)
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", EP / "voice.wav", "-i", EP / "sfx.wav", "-filter_complex",
         "[0:a]aresample=48000[v];[1:a]volume=0.55[s];[v][s]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]",
         "-map", "[a]", "-ar", "48000", EP / "mix.wav"])
    if (EP / "edit.json").exists():
        sys.path.insert(0, str(ROOT / "kit"))
        from edl import EDL
        t = json.load(open(EP / "timing.json"))
        F = EDL(str(EP), t[-1]["end"] + 0.35).ffmpeg_filter()
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", EP / "mix.wav", "-filter_complex", F, "-map", "[aout]", "-ar", "48000", EP / "mix_edit.wav"])
        os.replace(EP / "mix_edit.wav", EP / "mix.wav")
    run([PY, EP / "compose.py"], cwd=EP, env=dict(os.environ, FRAMES=str(frames)))
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", EP / "video_silent.mp4", "-i", EP / "mix.wav", "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", EP / f"{NAME}.mp4"])
    print(f"\nDONE: {EP / (NAME + '.mp4')}  ({time.time() - t0:.0f}s total)")


if __name__ == "__main__":
    main()
