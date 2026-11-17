"""Ep19 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
SHOTS = [("s01_hook", 0.0), ("s02_naughty", B["s02"]), ("s03_elves", B["s03"]), ("s04_reindeer", B["s04"]), ("s05_roof", B["s05"]), ("s06_goose", B["s06"])]
OV.CAP["start"] = 3.0
CHUNKS = caption_chunks(TM)
LAKE = (250, 190, 25); PURP = (120, 40, 160); GSWB = (20, 80, 180); WGOLD = (250, 190, 25); TRED = (200, 20, 30); GGRN = (20, 110, 60); STORMG = (70, 80, 95); PINK = (235, 80, 150); DERBYG = (20, 90, 50); ROSE = (190, 20, 40); GREY = (90, 95, 110); SKY = (120, 200, 255)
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




XRED = (205, 25, 35); XGRN = (25, 140, 60); GOLDY = (250, 200, 40); DARK = (10, 12, 26)
T_HIT = B["punch"] + 0.1
PT = [B["p1"], B["p2"], B["p3"], B["bing"], B["bang"], B["boom"]]
T_UP = B["massive"] + 0.55


def clamp(u):
    return max(0.0, min(1.0, u))


def title(img, t):
    if t >= 3.0:
        return
    a = fade(t, -1, 3.0, 0.25)
    L, d = layer()
    rows = [("WHAT IF", WHITE, 0.1, 90), ("MIKE TYSON", XRED, 0.45, 135), ("FOUGHT A", WHITE, 0.85, 100), ("MALL SANTA", XGRN, 1.25, 130)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 300 + i * 150), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    if a < 1:
        L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L)


def hud(img, t):
    """fight-night bar: TYSON vs SANTA, then vs ELVES, then the round clock"""
    if not (B["s02"] - 0.2 <= t < B["s06"]) or (T_UP - 0.4 <= t < T_UP + 1.0):
        return
    L, d = layer()
    y = 120 + (1 - pop(t, B["s02"] - 0.2, 0.35)) * -80
    rrect(d, (60, y, 1020, y + 130), 24, DARK + (235,))
    rrect(d, (60, y, 380, y + 130), 24, XRED + (255,)); d.rectangle((350, y, 380, y + 130), fill=XRED + (255,))
    d.text((220, y + 65), "TYSON", font=F(54), fill=WHITE, anchor="mm")
    d.text((540, y + 65), "VS", font=F(44), fill=GOLDY, anchor="mm")
    opp = "SANTA" if t < B["s03"] or t >= B["s04"] else "ELVES x6"
    rrect(d, (700, y, 1020, y + 130), 24, XGRN + (255,)); d.rectangle((700, y, 730, y + 130), fill=XGRN + (255,))
    d.text((860, y + 65), opp, font=F(50 if len(opp) < 7 else 44), fill=WHITE, anchor="mm")
    img.alpha_composite(L)


def flash(img, t, t0, dur=0.2, peak=230):
    if t0 <= t < t0 + dur:
        a = int(peak * (1 - (t - t0) / dur))
        img.alpha_composite(Image.new("RGBA", img.size, (255, 255, 255, a)))


def bars(img, t, t0, t1, h=170):
    if t0 - 0.05 <= t < t1 + 0.2:
        k = ease_out_back(clamp((t - t0) / 0.25)) if t < t1 else 1 - clamp((t - t1) / 0.2)
        L, d = layer(); bh = int(h * min(1.0, k))
        d.rectangle((0, 0, W, bh), fill=(0, 0, 0, 255)); d.rectangle((0, H - bh, W, H), fill=(0, 0, 0, 255))
        img.alpha_composite(L)


def combo(img, t):
    """video-game combo counter for the elves"""
    if not (PT[0] <= t < B["s04"]):
        return
    n = sum(1 for x in PT if t >= x)
    L, d = layer()
    last = max(x for x in PT if t >= x)
    p = pop(t, last, 0.18)
    sz = int(120 * (1.0 + 0.35 * (1 - p)))
    d.text((W - 70, 560), f"COMBO x{n}", font=F(sz), fill=GOLDY, anchor="rm", stroke_width=10, stroke_fill=(0, 0, 0))
    if n == 6 and t > PT[5] + 0.15:
        d.text((W - 70, 690), "K.O.!", font=F(110), fill=XRED, anchor="rm", stroke_width=10, stroke_fill=(0, 0, 0))
    img.alpha_composite(L)


def count(img, t):
    for i, (k, txt) in enumerate([("eight", "8"), ("nine", "9"), ("ten", "10")]):
        t0 = B[k]
        t1 = B[["nine", "ten", "done"][i]]
        if t0 <= t < t1:
            L, d = layer()
            p = pop(t, t0, 0.25)
            sz = int(420 * (0.5 + 0.5 * p))
            d.text((W / 2, 700), txt, font=F(sz), fill=WHITE, anchor="mm", stroke_width=18, stroke_fill=(0, 0, 0))
            img.alpha_composite(L)


def overlays(img, t):
    title(img, t)
    hud(img, t)
    tag(img, t, B["picture"], B["asks"], "SMILE FOR THE ELF!", XGRN, (W / 2, 560), size=56)
    tag(img, t, B["asks"] + 0.4, B["s02"], "NAUGHTY OR NICE?", XRED, (W / 2, 560), size=60)
    stamp(img, t, B["says"] + 0.3, T_HIT - 0.1, "NAUGHTY", XRED, y=760, size=180, rot=-6)
    flash(img, t, T_HIT, 0.15, 200)
    stamp(img, t, T_HIT, T_HIT + 0.9, "POW!", GOLDY, y=720, size=210, rot=7)
    bars(img, t, T_HIT + 0.2, T_HIT + 1.4)
    stamp(img, t, B["house"] + 0.65, B["kids"], "DEMOLISHED", (130, 75, 30), y=760, size=150, rot=-5)
    tag(img, t, B["kids"], B["ginger"], "KIDS: TRAUMATIZED", (240, 240, 245), (W / 2, 560), size=56)
    combo(img, t)
    for nm, k in (("BING!", "bing"), ("BANG!", "bang"), ("BOOM!", "boom")):
        stamp(img, t, B[k], B[k] + 0.5 if k != "boom" else B["s04"], nm, GOLDY if k != "boom" else XRED, y=780, size=190, rot=-6 if k == "bang" else 6)
    tag(img, t, B["whistle"] - 0.1, B["reindeer"], "*WHISTLE*", (240, 240, 245), (W / 2, 560), size=60)
    stamp(img, t, B["bust"], B["jumps"], "REINDEER LOOSE", XRED, y=760, size=130, rot=-5)
    flash(img, t, B["skylight"], 0.18, 200)
    stamp(img, t, B["leap"] + 0.4, T_UP - 0.4, "ROOF CHASE", GOLDY, y=760, size=140, rot=5)
    bars(img, t, T_UP - 0.4, T_UP + 0.9)
    flash(img, t, T_UP, 0.18, 230)
    stamp(img, t, T_UP + 0.05, B["cold"] + 0.4, "UPPERCUT", GOLDY, y=760, size=180, rot=-6)
    stamp(img, t, B["cold"], B["s06"], "OUT COLD", XRED, y=760, size=170, rot=5)
    count(img, t)
    stamp(img, t, B["done"], B["steals"], "K.O.", XRED, y=760, size=260, rot=-4)
    tag(img, t, B["steals"], B["flies"], "+1 SLEIGH  +1 HAT", XGRN, (W / 2, 560), size=56)
    if t >= B["merry"]:
        L, d = layer()
        p = pop(t, B["merry"], 0.35)
        rrect(d, (110, 230, 970, 590), 30, (10, 12, 26, int(235 * p)))
        d.text((W / 2, 330), "NAUGHTY LIST", font=F(96), fill=XRED + (int(255 * p),), anchor="mm")
        d.text((W / 2, 440), "1. MIKE TYSON", font=F(64), fill=WHITE + (int(255 * p),), anchor="mm")
        d.text((W / 2, 520), "2. THE GOOSE", font=F(64), fill=GOLDY + (int(255 * p),), anchor="mm")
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
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev19_{float(x):05.1f}.jpg", quality=85)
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
