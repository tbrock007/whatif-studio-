"""Ep17 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
SHOTS = [("s01_hook", 0.0), ("s02_gate", B["s02"]), ("s03_carry", B["s03"]), ("s04_ride", B["s04"]), ("s05_out", B["s05"]), ("s06_goose", B["s06"])]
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




def title(img, t):
    if t >= 3.4:
        return
    a = fade(t, -1, 3.4, 0.25)
    L, d = layer()
    rows = [("WHAT IF", WHITE, 0.1, 90), ("SHAQ WAS A", WHITE, 0.45, 105), ("JOCKEY", PINK, 0.9, 150), ("AT THE DERBY", WGOLD, 1.35, 105)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 300 + i * 150), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    if a < 1:
        L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L)


def clamp(u):
    return max(0.0, min(1.0, u))


def place(t):
    if t < B["run"]:
        return 8
    if t < B["passing"]:
        return 8
    if t < B["fourth"]:
        return 6
    if t < B["second"]:
        return 4
    if t < B["ride"]:
        return 2
    if t < B["gives"]:
        return 1
    if t < B["wins"]:
        return 1
    return 9


def hud(img, t):
    if not (B["s02"] <= t < B["laugh"] + 1.0):
        return
    L, d = layer()
    y = 120 + (1 - pop(t, B["s02"], 0.35)) * -80
    rrect(d, (60, y, 1020, y + 140), 24, (10, 12, 26, 235))
    rrect(d, (60, y, 380, y + 140), 24, DERBYG + (255,)); d.rectangle((350, y, 380, y + 140), fill=DERBYG + (255,))
    d.text((90, y + 45), "THE DERBY", font=F(38), fill=WHITE, anchor="lm")
    d.text((90, y + 100), "1 1/4 MILES", font=F(30, False), fill=(200, 230, 200), anchor="lm")
    d.text((410, y + 45), "#5 SHAQ", font=F(40), fill=PINK, anchor="lm")
    p = place(t)
    d.text((410, y + 100), "POSITION: " + ("LAST" if p >= 8 else f"{p}" + {1: "ST", 2: "ND", 3: "RD"}.get(p, "TH")), font=F(32, False), fill=(190, 195, 215), anchor="lm")
    d.text((1000, y + 45), "PONY", font=F(30), fill=GOLD, anchor="rm")
    d.text((1000, y + 100), "TIRED" if t < B["gives"] else "DONE", font=F(34), fill=WHITE, anchor="rm")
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


def flash(img, t, t0, dur=0.25):
    if t0 <= t < t0 + dur:
        a = int(255 * (1 - (t - t0) / dur))
        L = Image.new("RGBA", img.size, (255, 255, 255, a)); img.alpha_composite(L)


def star_goose(img, t):
    """cinema bars + a gold fighter-intro name card while he hangs in the air"""
    t0, t1 = B["goose"], B["over"]
    if not (t0 - 0.05 <= t < t1 + 0.25):
        return
    k = ease_out_back(clamp((t - t0) / 0.3)) if t < t1 else 1 - clamp((t - t1) / 0.25)
    L, d = layer()
    bh = int(300 * min(1.0, k))
    d.rectangle((0, 0, W, bh), fill=(0, 0, 0, 255)); d.rectangle((0, H - bh, W, H), fill=(0, 0, 0, 255))
    p = pop(t, t0 + 0.25, 0.35)
    if p > 0 and t < t1:
        x = int(-700 * (1 - p)) + W // 2
        a_ = int(255 * min(1.0, p))
        rrect(d, (x - 470, 320, x + 470, 500), 24, (12, 12, 18, int(220 * min(1.0, p))), outline=WGOLD + (a_,), width=6)
        text_outlined(d, (x, 390), "THE GOOSE REF", F(96), WGOLD + (a_,), stroke=8)
        d.text((x, 465), "UNDEFEATED  -  0 LOSSES  -  ALL CALLS FINAL", font=F(30), fill=(235, 235, 240, a_), anchor="mm")
    img.alpha_composite(L)


def overlays(img, t):
    title(img, t)
    hud(img, t)
    tag(img, t, B["stats"], B["stats"] + 1.6, "HEIGHT: 7'1\"", PINK, (W / 2, 470), size=64)
    tag(img, t, B["stats"] + 1.6, B["retriever"], "WEIGHT: 325 LBS", PINK, (W / 2, 470), size=64)
    tag(img, t, B["retriever"] + 0.3, B["s02"], "HORSE: 61 LBS", DERBYG, (W / 2, 470), size=64)
    stamp(img, t, B["open"], B["open"] + 1.2, "AND THEY'RE OFF", WGOLD, y=760, size=110, rot=-5)
    stamp(img, t, B["lie"] + 0.4, B["fat"], "NOPE", RED, y=760, size=190, rot=6)
    stamp(img, t, B["fat"] + 2.2, B["s03"], "WIDE LOAD", WGOLD, y=760, size=150, rot=-5)
    meter(img, t, B["run"] + 0.3, B["s04"], "SHAQ SPEED", f"{min(41, int((t - B['run']) * 14))} MPH")
    tag(img, t, B["everything"], B["line"], "PONY: GIVING 110%", PINK, (W / 2, 560), size=58)
    tag(img, t, B["tenft"] + 0.2, B["dirt"], "10 FT TO GO", RED, (W / 2, 560), size=64)
    flash(img, t, B["wins"])
    flash(img, t, B["nowhere"] + 0.05, 0.35)
    flash(img, t, B["over"] + 0.85, 0.15)
    star_goose(img, t)
    stamp(img, t, B["wins"] + 0.05, B["laugh"] + 0.4, "PHOTO FINISH", WGOLD, y=760, size=120, rot=-4)
    if t >= B["last"] - 0.3:
        L, d = layer()
        p = pop(t, B["last"] - 0.3, 0.35)
        rrect(d, (120, 230, 960, 560), 30, (10, 12, 26, int(235 * p)))
        d.text((W / 2, 285), "OFFICIAL RESULT", font=F(46), fill=(190, 195, 215, int(255 * p)), anchor="mm")
        d.text((W / 2, 385), "1ST: THE GOOSE", font=F(68), fill=WGOLD + (int(255 * p),), anchor="mm")
        d.text((W / 2, 480), "LAST: SHAQ", font=F(56), fill=PINK + (int(255 * p),), anchor="mm")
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
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev17_{float(x):05.1f}.jpg", quality=85)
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
