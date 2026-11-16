"""Ep16 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
SHOTS = [("s01_hook", 0.0), ("s02_drive", B["s02"]), ("s03_caddie", B["s03"]), ("s04_putt", B["s04"]), ("s05_goose", B["s05"]), ("s06_end", B["s06"])]
OV.CAP["start"] = 3.0
CHUNKS = caption_chunks(TM)
LAKE = (250, 190, 25); PURP = (120, 40, 160); GSWB = (20, 80, 180); WGOLD = (250, 190, 25); TRED = (200, 20, 30); GGRN = (20, 110, 60); STORMG = (70, 80, 95); GREY = (90, 95, 110); SKY = (120, 200, 255)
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
    if t >= 3.3:
        return
    a = fade(t, -1, 3.3, 0.25)
    L, d = layer()
    rows = [("WHAT IF", WHITE, 0.1, 90), ("TIGER WOODS", TRED, 0.45, 115), ("PLAYED IN A", WHITE, 0.9, 100), ("HURRICANE", WGOLD, 1.35, 140)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 300 + i * 150), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    if a < 1:
        L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L)


def clamp(u):
    return max(0.0, min(1.0, u))


def strokes(t):
    n = 0
    for k in ("impact", "putt", "tapin"):
        if t >= B[k]:
            n += 1
    if t >= B["penalty"] + 0.3:
        n += 2
    return n


def hud(img, t):
    if not (B["s02"] <= t < B["final"]):
        return
    L, d = layer()
    y = 120 + (1 - pop(t, B["s02"], 0.35)) * -80
    rrect(d, (60, y, 1020, y + 140), 24, (10, 12, 26, 235))
    rrect(d, (60, y, 380, y + 140), 24, GGRN + (255,)); d.rectangle((350, y, 380, y + 140), fill=GGRN + (255,))
    d.text((90, y + 45), "HOLE 1", font=F(40), fill=WHITE, anchor="lm")
    d.text((90, y + 100), "PAR 4", font=F(34, False), fill=(200, 230, 200), anchor="lm")
    d.text((410, y + 45), "WOODS", font=F(40), fill=WHITE, anchor="lm")
    d.text((410, y + 100), f"STROKES: {strokes(t)}", font=F(32, False), fill=(190, 195, 215), anchor="lm")
    d.text((1000, y + 45), "WIND", font=F(30), fill=GOLD, anchor="rm")
    d.text((1000, y + 100), "150 MPH", font=F(34), fill=WHITE, anchor="rm")
    img.alpha_composite(L)


def meter(img, t, t0, t1, label, val):
    if t0 <= t < t1:
        L, d = layer()
        rrect(d, (520, 300, 1020, 410), 22, (250, 210, 20, 235))
        d.text((540, 355), label, font=F(32), fill=(15, 15, 20), anchor="lm")
        d.text((1000, 355), val, font=F(54), fill=(15, 15, 20), anchor="rm")
        img.alpha_composite(L)


def call(img, t, t0, t1, title_, sub):
    if t0 <= t < t1:
        L, d = layer()
        p = pop(t, t0, 0.3)
        rrect(d, (90, 1450, 990, 1640), 26, (250, 210, 20, int(240 * p)))
        d.text((W / 2, 1505), title_, font=F(56), fill=(15, 15, 20, int(255 * p)), anchor="mm")
        d.text((W / 2, 1585), sub, font=F(38, False), fill=(15, 15, 20, int(255 * p)), anchor="mm")
        img.alpha_composite(L)


def overlays(img, t):
    title(img, t)
    hud(img, t)
    meter(img, t, B["wind"], B["refuse"], "WIND", f"{min(150, int((t - B['wind']) * 160))} MPH")
    tag(img, t, B["refuse"] + 0.3, B["s02"], "TEE TIME: STILL ON", TRED, (W / 2, 470), size=62)
    stamp(img, t, B["impact"], B["grab"], "FORE!", WGOLD, y=760, size=190, rot=-6)
    tag(img, t, B["planet"] + 0.2, B["later"], "DISTANCE: 24,901 MI", GSWB, (W / 2, 560), size=58)
    meter(img, t, B["later"], B["bonk"] - 0.2, "WAITING", f"0:{min(20, int((t - B['later']) * 8.5)):02d}")
    stamp(img, t, B["bonk"], B["s03"], "BONK", RED, y=760, size=200, rot=6)
    tag(img, t, B["lift"] + 0.3, B["florida"], "CADDIE: AIRBORNE", STORMG, (W / 2, 470), size=60)
    tag(img, t, B["florida"] + 0.2, B["s04"], "LAST SEEN: FLORIDA", TRED, (W / 2, 560), size=62)
    tag(img, t, B["s04"] + 0.6, B["cart"] - 0.2, "PUTTER: TREE BRANCH", GGRN, (W / 2, 470), size=58)
    tag(img, t, B["cart"], B["cow"] - 0.1, "CART: AIRBORNE", STORMG, (W / 2, 470), size=60)
    tag(img, t, B["cow"], B["putt"], "COW: ALSO AIRBORNE", STORMG, (W / 2, 470), size=60)
    stamp(img, t, B["tornado"] + 0.6, B["s05"], "GONE", RED, y=760, size=200, rot=-5)
    call(img, t, B["penalty"] + 0.2, B["s06"], "TWO STROKE PENALTY", "PLAYING IN A GODDAMN HURRICANE")
    stamp(img, t, B["tapin"] + 0.35, B["rip"], "IN!", WGOLD, y=760, size=200, rot=-6)
    tag(img, t, B["rip"] + 0.2, B["final"], "THE GREEN: LEAVING", STORMG, (W / 2, 470), size=60)
    if t >= B["final"]:
        L, d = layer()
        p = pop(t, B["final"], 0.35)
        rrect(d, (120, 230, 960, 560), 30, (10, 12, 26, int(235 * p)))
        d.text((W / 2, 285), "FINAL SCORE", font=F(46), fill=(190, 195, 215, int(255 * p)), anchor="mm")
        if t >= B["under"]:
            q = pop(t, B["under"], 0.3)
            d.text((W / 2, 380), "TIGER  -3", font=F(int(76 * (0.6 + 0.4 * q))), fill=TRED + (int(255 * p),), anchor="mm")
        if t >= B["course"]:
            q = pop(t, B["missing"] - 0.1, 0.3) if t >= B["missing"] - 0.1 else 0.0
            d.text((W / 2, 480), "GOLF COURSE: MISSING" if t >= B["missing"] - 0.1 else "GOLF COURSE: ...", font=F(int(52 * (0.7 + 0.3 * q))), fill=WHITE + (int(255 * p),), anchor="mm")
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
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev16_{float(x):05.1f}.jpg", quality=85)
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
