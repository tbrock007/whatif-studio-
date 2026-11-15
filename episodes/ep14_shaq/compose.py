"""Ep14 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
SHOTS = [("s01_hook", 0.0), ("s02_city", B["s02"]), ("s03_arena", B["s03"]), ("s04_dunk", B["s04"]), ("s05_goose", B["s05"]), ("s06_end", B["s06"])]
OV.CAP["start"] = 3.0
CHUNKS = caption_chunks(TM)
LAKE = (250, 190, 25); PURP = (120, 40, 160); CELT = (0, 120, 60); GREY = (90, 95, 110); SKY = (120, 200, 255)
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
    rows = [("WHAT IF", WHITE, 0.1, 90), ("SHAQ WAS", LAKE, 0.5, 120), ("50 FEET", LAKE, 1.0, 150), ("TALL", PURP, 1.4, 150)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 300 + i * 150), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    if a < 1:
        L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L)


def clamp(u):
    return max(0.0, min(1.0, u))


def hud(img, t):
    if not (B["s04"] <= t < B["s05"]):
        return
    L, d = layer()
    y = 120 + (1 - pop(t, B["s04"], 0.35)) * -80
    rrect(d, (60, y, 1020, y + 140), 24, (10, 12, 26, 235))
    rrect(d, (60, y, 330, y + 140), 24, PURP + (255,)); d.rectangle((300, y, 330, y + 140), fill=PURP + (255,))
    d.text((90, y + 45), "LAKERS", font=F(38), fill=LAKE, anchor="lm")
    d.text((310, y + 75), "2" if t >= B["impact"] else "0", font=F(92), fill=WHITE, anchor="rm")
    d.rectangle((330, y, 600, y + 140), fill=CELT + (255,))
    d.text((360, y + 45), "CELTICS", font=F(36), fill=WHITE, anchor="lm"); d.text((580, y + 75), "0", font=F(92), fill=WHITE, anchor="rm")
    st = [(B["s04"], "TIP OFF"), (B["impact"], "1ST QTR  11:58"), (B["shake"], "DELAYED")]
    d.text((630, y + 45), [s_ for a_, s_ in st if t >= a_][-1], font=F(40), fill=GOLD, anchor="lm")
    d.text((630, y + 100), "SHAQ: 50 FT  BUS: 1", font=F(26, False), fill=(190, 195, 215), anchor="lm")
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


def clock(img, t):
    """late for tip off: a countdown card"""
    if B["late"] + 0.3 <= t < B["s02"]:
        L, d = layer()
        p = pop(t, B["late"] + 0.3, 0.3)
        rrect(d, (240, 300, 840, 470), 24, (10, 12, 26, int(235 * p)))
        d.text((W / 2, 345), "TIP-OFF IN", font=F(40), fill=(190, 195, 215, int(255 * p)), anchor="mm")
        s = max(0.0, 30 - (t - B["late"] - 0.3) * 9)
        col = (255, 60, 60) if (t * 3) % 1 < 0.5 else (255, 255, 255)
        d.text((W / 2, 420), f"0:{int(s):02d}", font=F(80), fill=col + (int(255 * p),), anchor="mm")
        img.alpha_composite(L)


def overlays(img, t):
    title(img, t)
    hud(img, t)
    tag(img, t, B["tall"] + 0.8, B["shoes"], "HEIGHT: 50 FT", LAKE, (W / 2, 470), size=64)
    tag(img, t, B["shoes"], B["head"], "SHOE SIZE: 4,000", LAKE, (W / 2, 470), size=64)
    tag(img, t, B["head"] + 0.4, B["late"], "HEAD: 1 BUS", LAKE, (W / 2, 470), size=64)
    clock(img, t)
    tag(img, t, B["s02"] + 0.2, B["kick"], "RUSH HOUR", GREY, (W / 2, 470), size=60)
    stamp(img, t, B["kick"] + 0.65, 15.4, "PUNTED", RED, y=760, size=170, rot=-6)
    stamp(img, t, B["prius"] + 0.05, B["notice"], "FLAT", RED, y=760, size=190, rot=5)
    tag(img, t, B["notice"] + 0.6, B["s03"], "SHAQ NOTICED: NO", GREY, (W / 2, 470), size=60)
    tag(img, t, B["fit"] + 0.3, B["rip"], "DOOR: 13 FT", GREY, (W / 2, 470), size=64)
    stamp(img, t, B["fling"], B["inside"], "ROOF: OFF", RED, y=760, size=150, rot=-5)
    tag(img, t, B["inside"] + 0.3, B["nostril"], "FANS: 20,000", LAKE, (W / 2, 470), size=64)
    tag(img, t, B["nostril"] + 0.4, B["s04"], "NOSTRIL: 6 FT WIDE", GREY, (W / 2, 470), size=60)
    stamp(img, t, B["impact"] + 0.05, B["rim"], "BUS DUNK", LAKE, y=760, size=170, rot=-6)
    tag(img, t, B["rim"] + 0.1, B["rim"] + 1.2, "RIM: GONE", RED, (W / 2, 560), size=64)
    tag(img, t, B["rim"] + 1.2, B["shake"], "BACKBOARD: GONE", RED, (W / 2, 560), size=64)
    meter(img, t, B["shake"], B["s05"], "RICHTER", f"{min(7.9, 4.0 + (t - B['shake']) * 3):.1f}")
    meter(img, t, B["s05"] + 0.3, B["ohno"], "RUMBLE", "???")
    tag(img, t, B["closeg"] - 0.4, B["flagrant"], "REF: THE GOOSE (ALSO 50 FT)", GREY, (W / 2, 470), size=54)
    call(img, t, B["flagrant"] + 0.3, B["s06"], "FLAGRANT FOUL", "#34 SHAQ  ·  DESTROYING THE CITY")
    tag(img, t, B["s06"] + 0.2, B["swat"], "SHAQ VS GOOSE", LAKE, (W / 2, 470), size=70)
    stamp(img, t, B["hit"] + 0.02, B["honk"], "SWATTED", LAKE, y=760, size=160, rot=-6)
    meter(img, t, B["windows"], B["final"], "WINDOWS LEFT", f"{max(0, int(48000 - (t - B['windows']) * 60000)):,}")
    if t >= B["final"]:
        L, d = layer()
        p = pop(t, B["final"], 0.35)
        rrect(d, (120, 230, 960, 470), 30, (10, 12, 26, int(235 * p)))
        d.text((W / 2, 285), "FINAL SCORE", font=F(46), fill=(190, 195, 215, int(255 * p)), anchor="mm")
        q = pop(t, B["lost"], 0.3)
        d.text((W / 2, 385), "THE CITY LOST" if t >= B["lost"] else "...", font=F(int(76 * (0.6 + 0.4 * (q if t >= B["lost"] else p)))), fill=WHITE + (int(255 * p),), anchor="mm")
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
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev14_{float(x):05.1f}.jpg", quality=85)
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
