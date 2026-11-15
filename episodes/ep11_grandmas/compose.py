"""Ep11 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
SHOTS = [("s01_hook", 0.0), ("s02_jacket", B["s02"]), ("s03_potty", B["s03"]), ("s04_eat", B["s04"]), ("s05_goose", B["s05"]), ("s06_end", B["s06"])]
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


def title(img, t):
    if t >= 3.0:
        return
    a = fade(t, -1, 3.0, 0.25)
    L, d = layer()
    rows = [("THE GOOSE", GREY, 0.1, 110), ("GOT FIRED", RED, 0.6, 110), ("NEW REFS:", WHITE, 1.1, 90), ("GRANDMAS", LAV, 1.5, 130)]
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
    # the game clock: normal, then it just runs during the picnic
    if t < B["picnic"]:
        secs = 15 * 60 - int((t - B["s02"]) * 1.0)
    else:
        secs = max(0, 15 * 60 - int((B["picnic"] - B["s02"])) - int((t - B["picnic"]) * 140))
    d.text((630, y + 45), f"Q1  {secs // 60}:{secs % 60:02d}", font=F(40), fill=GOLD if t < B["clock"] else RED, anchor="lm")
    d.text((630, y + 100), "REFS: GRANDMAS", font=F(26, False), fill=(190, 195, 215), anchor="lm")
    img.alpha_composite(L)


def flagcount(img, t):
    """penalty yards running total"""
    if not (B["flag1"] <= t < B["s06"]):
        return
    n = 10 if t < B["flag2"] else (25 if t < B["stop"] else 25)
    L, d = layer()
    rrect(d, (560, 300, 1020, 410), 22, (250, 210, 20, 235))
    d.text((580, 355), "PENALTY YDS", font=F(32), fill=(15, 15, 20), anchor="lm")
    d.text((1000, 355), str(n), font=F(60), fill=(15, 15, 20), anchor="rm")
    img.alpha_composite(L)


def call(img, t, t0, t1, title_, sub):
    if t0 <= t < t1:
        L, d = layer()
        p = pop(t, t0, 0.3)
        rrect(d, (90, 1450, 990, 1640), 26, (250, 210, 20, int(240 * p)))
        d.text((W / 2, 1505), title_, font=F(56), fill=(15, 15, 20, int(255 * p)), anchor="mm")
        d.text((W / 2, 1585), sub, font=F(40, False), fill=(15, 15, 20, int(255 * p)), anchor="mm")
        img.alpha_composite(L)


def bubble(img, t, t0, t1, txt, pos):
    """speech bubble"""
    if t0 <= t < t1:
        L, d = layer()
        p = pop(t, t0, 0.25)
        x, y = pos
        rrect(d, (x - 230 * p, y - 80 * p, x + 230 * p, y + 80 * p), 40, (255, 255, 255, 245))
        d.polygon([(x - 40, y + 70 * p), (x - 90, y + 150 * p), (x + 10, y + 70 * p)], fill=(255, 255, 255, 245))
        d.text((x, y), txt, font=F(int(80 * p) + 1), fill=(15, 15, 20), anchor="mm")
        img.alpha_composite(L)


def overlays(img, t):
    title(img, t)
    hud(img, t)
    flagcount(img, t)
    tag(img, t, B["grandmas"] + 0.3, B["seven"], "NEW OFFICIATING CREW", LAV, (W / 2, 470), size=60)
    tag(img, t, B["zero"] + 0.2, B["teams"], "RULES KNOWLEDGE: 0", GREY, (W / 2, 470), size=64)
    stamp(img, t, B["flag1"], B["jacket"] - 0.1, "FLAG", GOLD, y=760, size=180, rot=-6)
    call(img, t, B["ten"], B["s03"], "NO JACKET", "#15, OFFENSE  ·  10 YARDS  ·  IT'S NOVEMBER")
    bubble(img, t, B["badword"], B["flag2"] - 0.1, "#@%&!", (W / 2 + 230, 560))
    stamp(img, t, B["flag2"], B["fifteen"], "FLAG", GOLD, y=760, size=180, rot=6)
    call(img, t, B["fifteen"], B["s04"], "POTTY MOUTH", "#17, OFFENSE  ·  15 YARDS  ·  SOAP")
    tag(img, t, B["thin"], B["picnic"], "DIAGNOSIS: TOO THIN", LAV, (W / 2, 470), size=60)
    tag(img, t, B["picnic"] + 0.3, B["s05"], "OFFICIAL TIMEOUT: CASSEROLE", GOLD, (W / 2, 470), size=54)
    tag(img, t, B["coat"] + 0.3, B["s06"], "EX-REF: THE GOOSE", GREY, (W / 2, 470), size=60)
    stamp(img, t, B["purse"] + 0.05, B["honk"], "BONK", RED, y=760, size=190, rot=-8)
    stamp(img, t, B["honk"], B["flags"], "HONK", GOLD, y=760, size=190, rot=6)
    stamp(img, t, B["flags"] + 0.3, B["final"], "7 FLAGS", GOLD, y=760, size=150, rot=-5)
    if t >= B["final"]:
        L, d = layer()
        p = pop(t, B["final"], 0.35)
        rrect(d, (120, 230, 960, 470), 30, (10, 12, 26, int(235 * p)))
        d.text((W / 2, 285), "FINAL", font=F(46), fill=(190, 195, 215, int(255 * p)), anchor="mm")
        d.text((W / 2, 385), "CHIEFS ?  ·  BILLS ?", font=F(int(76 * (0.6 + 0.4 * p))), fill=WHITE + (int(255 * p),), anchor="mm")
        img.alpha_composite(L)
    tag(img, t, B["cookie"], DUR, "EVERYBODY GOT A COOKIE", (180, 120, 60), (W / 2, 560), size=56)


_VIG = {}


def blackout(img, t):
    """lights out: crush the frame down and leave a pool of light in the middle (the spotlight)"""
    k = clamp((t - B["dark"]) / 0.5) if t < B["s06"] else 0.0
    if k <= 0:
        return img
    if "m" not in _VIG:
        from PIL import ImageFilter
        m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
        d.ellipse((W * 0.05, H * 0.28, W * 0.95, H * 0.88), fill=255)
        _VIG["m"] = m.filter(ImageFilter.GaussianBlur(160))
    dark = ImageEnhance.Brightness(img).enhance(1.0 - 0.72 * k)
    lit = ImageEnhance.Brightness(img).enhance(1.0 - 0.25 * k)
    return Image.composite(lit, dark, _VIG["m"])


def frame(T):
    t = E.new_to_old(T)
    img = blackout(base_frame(t, T), t).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev11_{float(x):05.1f}.jpg", quality=85)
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
