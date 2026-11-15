"""Ep13 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
SHOTS = [("s01_hook", 0.0), ("s02_snap", B["s02"]), ("s03_fetch", B["s03"]), ("s04_pee", B["s04"]), ("s05_goose", B["s05"]), ("s06_end", B["s06"])]
OV.CAP["start"] = 3.0
CHUNKS = caption_chunks(TM)
KC = (200, 20, 35); BIL = (0, 60, 160); LAV = (170, 140, 220); GREY = (90, 95, 110)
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


DOGC = (215, 150, 60)


def title(img, t):
    if t >= 3.0:
        return
    a = fade(t, -1, 3.0, 0.25)
    L, d = layer()
    rows = [("MAHOMES'", KC, 0.1, 110), ("O-LINE:", WHITE, 0.6, 90), ("5 GOLDEN", DOGC, 1.0, 120), ("RETRIEVERS", DOGC, 1.4, 120)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 300 + i * 135), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    if a < 1:
        L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L)


def clamp(u):
    return max(0.0, min(1.0, u))


def hud(img, t):
    if not (B["s02"] <= t < B["s06"]):
        return
    L, d = layer()
    y = 120 + (1 - pop(t, B["s02"], 0.35)) * -80
    rrect(d, (60, y, 1020, y + 140), 24, (10, 12, 26, 235))
    rrect(d, (60, y, 330, y + 140), 24, KC + (255,)); d.rectangle((300, y, 330, y + 140), fill=KC + (255,))
    d.text((90, y + 45), "CHIEFS", font=F(40), fill=WHITE, anchor="lm"); d.text((310, y + 75), "0", font=F(92), fill=WHITE, anchor="rm")
    d.rectangle((330, y, 600, y + 140), fill=BIL + (255,))
    d.text((360, y + 45), "BILLS", font=F(40), fill=WHITE, anchor="lm"); d.text((580, y + 75), "0", font=F(92), fill=WHITE, anchor="rm")
    st = [(B["s02"], "1ST & 10"), (B["folded"], "2ND & 25"), (B["s04"], "4TH & GOAL"), (B["s05"], "PENALTY")]
    d.text((630, y + 45), [s_ for a_, s_ in st if t >= a_][-1], font=F(40), fill=GOLD, anchor="lm")
    d.text((630, y + 100), "O-LINE: GOOD BOYS", font=F(26, False), fill=(190, 195, 215), anchor="lm")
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
        d.text((W / 2, 1585), sub, font=F(40, False), fill=(15, 15, 20, int(255 * p)), anchor="mm")
        img.alpha_composite(L)


def live(img, t):
    """broadcast bug for 'on national television'"""
    if B["tv"] <= t < B["refuse"]:
        L, d = layer()
        if (t * 2) % 1 < 0.8:
            rrect(d, (60, 300, 260, 380), 14, (210, 20, 30, 240)); d.ellipse((80, 325, 110, 355), fill=(255, 255, 255, 255))
            d.text((180, 340), "LIVE", font=F(44), fill=WHITE, anchor="mm")
        rrect(d, (60, 1460, 1020, 1600), 18, (10, 12, 26, 230))
        d.text((W / 2, 1530), "VIEWERS: 114,000,000", font=F(54), fill=WHITE, anchor="mm")
        img.alpha_composite(L)


def overlays(img, t):
    title(img, t)
    hud(img, t)
    tag(img, t, B["training"], B["helmets"], "TRAINING: NONE", GREY, (W / 2, 470), size=60)
    tag(img, t, B["helmets"], B["vibes"], "HELMETS: NO", GREY, (W / 2, 470), size=60)
    tag(img, t, B["vibes"], B["bladder"], "VIBES: IMMACULATE", DOGC, (W / 2, 470), size=60)
    tag(img, t, B["bladder"], B["chiefs"], "BLADDER CONTROL: 0", RED, (W / 2, 470), size=60)
    tag(img, t, B["sniff"], B["defense"], "BLOCKING SCHEME: SNIFF", DOGC, (W / 2, 470), size=56)
    stamp(img, t, B["folded"], B["s03"], "FOLDED", RED, y=760, size=170, rot=-6)
    stamp(img, t, B["catch"], B["back"], "INTERCEPTED (BY OWN DOG)", DOGC, y=760, size=72, rot=5)
    meter(img, t, B["back"], B["s04"], "SLOBBER", "MAX")
    meter(img, t, B["lift"], B["refuse"], "PEE TIME", f"{max(0.0, t - B['lift'] - 0.6):.1f}s")
    live(img, t)
    tag(img, t, B["refuse"], B["s05"], "KICKER: ABSOLUTELY NOT", KC, (W / 2, 470), size=56)
    tag(img, t, B["goose"] + 0.2, B["hump"], "REF: THE GOOSE (AGAIN)", GREY, (W / 2, 470))
    call(img, t, B["flag"] + 0.3, B["s06"], "UNNECESSARY HUMPING", "#2 DOG, OFFENSE  ·  15 YARDS")
    tag(img, t, B["treat"], B["flood"], '"TREAT!!!"', GOLD, (W / 2, 470), size=80)
    meter(img, t, B["flood"], B["cancel"], "DOGS ON FIELD", f"{min(500, int(5 + (t - B['flood']) * 220))}")
    if t >= B["cancel"]:
        L, d = layer()
        p = pop(t, B["cancel"], 0.35)
        rrect(d, (120, 230, 960, 470), 30, (10, 12, 26, int(235 * p)))
        d.text((W / 2, 285), "FINAL", font=F(46), fill=(190, 195, 215, int(255 * p)), anchor="mm")
        d.text((W / 2, 385), "GAME CANCELLED", font=F(int(76 * (0.6 + 0.4 * p))), fill=WHITE + (int(255 * p),), anchor="mm")
        img.alpha_composite(L)
    tag(img, t, B["goodboy"], B["not"], "GOOD BOYS: 505", DOGC, (W / 2, 560), size=60)
    tag(img, t, B["not"], DUR, "GOOD BOYS: 504", GREY, (W / 2, 560), size=60)


def frame(T):
    t = E.new_to_old(T)
    img = base_frame(t, T).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev13_{float(x):05.1f}.jpg", quality=85)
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
