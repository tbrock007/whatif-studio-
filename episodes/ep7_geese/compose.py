"""Ep7 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
import json, os, subprocess, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from overlays import *
import overlays as OV
from PIL import ImageEnhance

BASE = os.path.dirname(os.path.abspath(__file__))
FR = os.environ.get("FRAMES", f"{BASE}/frames")
TM = json.load(open(f"{BASE}/timing.json"))
B = json.load(open(f"{BASE}/beats.json"))
DUR = TM[-1]["end"] + 0.35
from edl import EDL
E = EDL(BASE, DUR)
SHOTS = [("s01_hook", 0.0), ("s02_snap", B["s02"]), ("s03_pick", B["s03"]), ("s04_bite", B["s04"]), ("s05_flag", B["s05"]), ("s06_end", B["s06"])]
OV.CAP["start"] = 3.0
CHUNKS = caption_chunks(TM)
KC = (200, 20, 35); GOOSE = (110, 85, 60); GREY = (90, 95, 110)
_cache = {}


def load(p):
    if p not in _cache:
        if len(_cache) > 40:
            _cache.clear()
        _cache[p] = Image.open(p).convert("RGB")
    return _cache[p]


def base_frame(t, T=None):
    name, a = SHOTS[0]
    for n, s in SHOTS:
        if t >= s:
            name, a = n, s
    T = E.old_to_new(t) if T is None else T
    d = f"{FR}/{name}"
    n = 1 + max(int(f[:4]) for f in os.listdir(d) if f[:4].isdigit())
    i = max(0, min(int(round((T - E.old_to_new(a)) * FPS)), n - 1))
    ext = "jpg" if os.path.exists(f"{d}/0000.jpg") else "png"
    while i > 0 and not os.path.exists(f"{d}/{i:04d}.{ext}"):   # rendered on twos: hold the previous frame
        i -= 1
    im = load(f"{d}/{i:04d}.{ext}").resize((W, H), Image.LANCZOS)
    return ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.15)).enhance(1.15)


def layer():
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); return L, ImageDraw.Draw(L)


def title(img, t):
    if t >= 3.0:
        return
    a = fade(t, -1, 3.0, 0.25)
    L, d = layer()
    rows = [("MAHOMES", KC, 0.1, 120), ("vs", GOLD, 0.6, 70), ("300", WHITE, 1.0, 150), ("CANADA GEESE", GOOSE, 1.4, 96)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 300 + i * 135), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    if a < 1:
        L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L)


def hud(img, t):
    if not (B["s02"] <= t < B["s06"] + 0.1):
        return
    L, d = layer()
    y = 120 + (1 - pop(t, B["s02"], 0.35)) * -80
    geese = "7" if t >= B["catch"] + 4.5 else "0"
    rrect(d, (60, y, 1020, y + 140), 24, (10, 12, 26, 235))
    rrect(d, (60, y, 330, y + 140), 24, GOOSE + (255,)); d.rectangle((300, y, 330, y + 140), fill=GOOSE + (255,))
    d.text((90, y + 45), "GEESE", font=F(40), fill=WHITE, anchor="lm"); d.text((310, y + 75), geese, font=F(92), fill=WHITE, anchor="rm")
    d.rectangle((330, y, 600, y + 140), fill=KC + (255,))
    d.text((360, y + 45), "CHIEFS", font=F(40), fill=WHITE, anchor="lm"); d.text((580, y + 75), "0", font=F(92), fill=WHITE, anchor="rm")
    d.text((630, y + 45), "1ST & 10", font=F(40), fill=GOLD, anchor="lm")
    d.text((630, y + 100), "O-LINE: UNCONSCIOUS" if t > B["faint"] else "OWN 25", font=F(26, False), fill=(190, 195, 215), anchor="lm")
    img.alpha_composite(L)


def overlays(img, t):
    title(img, t)
    tag(img, t, B["close"], B["rows"], "NOT PEOPLE. GEESE.", GOOSE, (W / 2, 420), size=60)
    tag(img, t, B["rows"] + 0.2, B["chiefs"], "HATE LEVEL: MAXIMUM", KC, (W / 2, 420), size=60)
    hud(img, t)
    tag(img, t, B["snap"] + 4.0, B["honk"] - 0.2, "...", GREY, (W / 2, 420), size=90)
    for k in range(4):
        stamp(img, t, B["honk"] + 0.5 * k, B["honk"] + 0.5 * k + 0.6, "HONK!", RED if k % 2 else GOLD, y=520 + 160 * k, size=150, rot=-8 + 6 * k)
    stamp(img, t, B["faint"] + 0.2, B["faint"] + 2.0, "O-LINE: K.O.", RED, y=760, size=120, rot=-5)
    stamp(img, t, B["catch"] + 0.1, B["catch"] + 1.6, "PICKED OFF", RED, y=760, size=140, rot=6)
    tag(img, t, B["catch"] + 1.7, B["catch"] + 3.6, "INT: GOOSE (WITH ITS NECK)", GOOSE, (W / 2, 420))
    stamp(img, t, B["catch"] + 4.5, B["s04"] - 0.1, "PICK SIX", GOLD, y=760, size=150, rot=-6)
    tag(img, t, B["wizard"], B["bite"] - 0.2, "WIZARD MODE: ON", KC, (W / 2, 420))
    stamp(img, t, B["bite"], B["bite"] + 2.0, "CHOMP", RED, y=760, size=190, rot=-8)
    if B["ref_reveal"] + 2.0 <= t < B["s06"]:   # the call, ref-mic style
        L, d = layer()
        p = pop(t, B["ref_reveal"] + 2.0, 0.3)
        rrect(d, (90, 1450, 990, 1640), 26, (250, 210, 20, int(240 * p)))
        d.text((W / 2, 1505), "UNSPORTSMANLIKE HONKING", font=F(52), fill=(15, 15, 20, int(255 * p)), anchor="mm")
        d.text((W / 2, 1585), "#15, OFFENSE  ·  15 YARDS", font=F(40, False), fill=(15, 15, 20, int(255 * p)), anchor="mm")
        img.alpha_composite(L)
    tag(img, t, B["ref_reveal"], B["ref_reveal"] + 2.0, "REF: ALSO A GOOSE", GREY, (W / 2, 420))
    if B["s06"] <= t:
        L, d = layer()
        p = pop(t, B["s06"] + 0.1, 0.35)
        rrect(d, (120, 230, 960, 470), 30, (10, 12, 26, int(235 * p)))
        d.text((W / 2, 285), "FINAL", font=F(46), fill=(190, 195, 215, int(255 * p)), anchor="mm")
        d.text((W / 2, 385), "GEESE 14  ·  CHIEFS 0", font=F(int(76 * (0.6 + 0.4 * p))), fill=WHITE + (int(255 * p),), anchor="mm")
        img.alpha_composite(L)


def frame(T):
    t = E.new_to_old(T)
    img = base_frame(t, T).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev7_{float(x):05.1f}.jpg", quality=85)
        sys.exit()
    n = int(E.new_dur() * FPS)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-vf", "unsharp=5:5:0.4", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", f"{BASE}/video_silent.mp4"]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i / FPS).tobytes())
        if i % 240 == 0:
            print(i, n, flush=True)
    p.stdin.close(); p.wait()
    print("done")
