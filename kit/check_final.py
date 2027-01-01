"""Finish and check a rendered episode:  python3 kit/check_final.py <raw.mp4> <episode dir> <out.mp4>
Sets loudness (about -14.6 LUFS, peak under -1 dB), transcribes every line off the final mix and lays out the first and last frame
of every caption on sheets (/tmp/cf_<ep>_N.jpg) so the words, the scene and the timing can be checked by eye."""
import json, os, re, subprocess, sys, glob
from PIL import Image, ImageDraw
raw, ep, out = sys.argv[1:4]; name = os.path.basename(os.path.normpath(ep)); gain = sys.argv[4] if len(sys.argv) > 4 else "2.3"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-c:v", "copy", "-af", f"volume={gain}dB,alimiter=limit=0.79:level=false:attack=3:release=60", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", out, "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"], capture_output=True, text=True).stderr; print(re.findall(r"Duration: \S+", r)[:1], re.findall(r"I:\s+-\S+ LUFS", r)[-1:], re.findall(r"Peak:\s+-\S+ dBFS", r)[-1:])
ear = os.environ.get("EAR", "/tmp/ear/ear.py")
if os.path.exists(ear):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", out, "-ac", "1", "-ar", "16000", "/tmp/cf.wav"], check=True); t = subprocess.run([sys.executable, ear, "/tmp/cf.wav", f"{ep}/timing.json"], capture_output=True, text=True).stdout; want = {l[0]: re.sub(r"\[.*?\]\s*", "", l[1]) for l in json.load(open(f"{ep}/lines.json"))}
    for l in t.splitlines():
        k = l.split(" ")[0]
        if k in want: print(f"{k:10s} {want[k]}\n{'':10s} {l.split('|')[-1].strip()}")
C = json.load(open(f"{ep}/caps.json")); L = C if isinstance(C, list) else next(v for v in C.values() if isinstance(v, list)); ims = []
for c in L:
    a, b = (c.get("a", c.get("start", c.get("t0"))), c.get("b", c.get("end", c.get("t1")))) if isinstance(c, dict) else (c[0], c[1])
    for t in (a + 0.06, b - 0.08):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", out, "-frames:v", "1", "-vf", "scale=165:-1", "/tmp/cf.jpg"]); i = Image.open("/tmp/cf.jpg").convert("RGB"); ImageDraw.Draw(i).text((2, 2), f"{t:.2f}", fill="red"); ims.append(i)
w, h = ims[0].size
for p in range(0, len(ims), 36):
    s = Image.new("RGB", (w * 12, h * 3)); [s.paste(i, (w * (k % 12), h * (k // 12))) for k, i in enumerate(ims[p:p + 36])]; s.save(f"/tmp/cf_{name}_{p // 36}.jpg", quality=88); print(f"/tmp/cf_{name}_{p // 36}.jpg")
