"""Ep10 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
SHOTS = [("s01_hook", 0.0), ("s02_press", B["s02"]), ("s03_tall", B["s03"]), ("s04_feral", B["s04"]), ("s05_goose", B["s05"]), ("s06_end", B["s06"])]
OV.CAP["start"] = 3.0
CHUNKS = caption_chunks(TM)
GSW = (20, 75, 170); GOLDW = (250, 190, 30); TUBE = (230, 40, 60); GREY = (90, 95, 110)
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
    rows = [("STEPH", GSW, 0.1, 140), ("vs", GOLD, 0.6, 70), ("50", WHITE, 1.0, 150), ("TUBE MEN", TUBE, 1.4, 120)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 300 + i * 135), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    if a < 1:
        L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L)


def hud(img, t):
    if not (B["s02"] <= t < B["s06"]):
        return
    L, d = layer()
    y = 120 + (1 - pop(t, B["s02"], 0.35)) * -80
    rrect(d, (60, y, 1020, y + 140), 24, (10, 12, 26, 235))
    rrect(d, (60, y, 330, y + 140), 24, GSW + (255,)); d.rectangle((300, y, 330, y + 140), fill=GSW + (255,))
    d.text((90, y + 45), "STEPH", font=F(40), fill=GOLDW, anchor="lm"); d.text((310, y + 75), "0", font=F(92), fill=WHITE, anchor="rm")
    d.rectangle((330, y, 600, y + 140), fill=TUBE + (255,))
    d.text((345, y + 45), "TUBE MEN", font=F(27), fill=WHITE, anchor="lm"); d.text((580, y + 75), "0", font=F(92), fill=WHITE, anchor="rm")
    st = [(B["s02"], "1ST QTR"), (B["blocked"], "BLOCKED"), (B["crank"], "THEY GREW"), (B["feral"], "FERAL"), (B["s05"], "FLAGRANT")]
    d.text((630, y + 45), [s_ for a_, s_ in st if t >= a_][-1], font=F(40), fill=GOLD, anchor="lm")
    d.text((630, y + 100), "VISIBILITY: 0%" if t > B["cantsee"] else "VISIBILITY: LOW", font=F(26, False), fill=(190, 195, 215), anchor="lm")
    img.alpha_composite(L)


def fan_meter(img, t):
    """FAN SPEED meter: climbs with the chaos, past the red, then dies when he unplugs"""
    if not (B["flail"] <= t < B["swish"]):
        return
    if t < B["crank"]:
        v = 3
    elif t < B["feral"]:
        v = 3 + int(5 * clamp((t - B["crank"]) / 2.0))
    elif t < B["unplug"]:
        v = 8 + int(4 * clamp((t - B["feral"]) / 1.5))
    else:
        v = max(0, 12 - int((t - B["unplug"]) * 12))
    L, d = layer()
    rrect(d, (560, 300, 1020, 410), 22, (250, 210, 20, 235) if v <= 10 else (230, 40, 40, 245))
    d.text((580, 355), "FAN SPEED", font=F(34), fill=(15, 15, 20) if v <= 10 else WHITE, anchor="lm")
    d.text((1000, 355), f"{v}/10", font=F(56), fill=(15, 15, 20) if v <= 10 else WHITE, anchor="rm")
    img.alpha_composite(L)


def clamp(u):
    return max(0.0, min(1.0, u))


def overlays(img, t):
    title(img, t)
    hud(img, t)
    fan_meter(img, t)
    tag(img, t, B["flailers"] + 0.1, B["fifty"], "SPONSORED BY: A HONDA DEALERSHIP", GREY, (W / 2, 470), size=50)
    tag(img, t, B["press"], B["weird"], "DEFENSE: FULL COURT FLAIL", TUBE, (W / 2, 470), size=56)
    stamp(img, t, B["blocked"], B["bytube"] - 0.1, "REJECTED", TUBE, y=760, size=150, rot=-6)
    tag(img, t, B["crank"] + 1.2, B["forest"], "HEIGHT: 18 FT", GOLDW, (W / 2, 470), size=64)
    stamp(img, t, B["wrap"] + 0.4, B["fly"] - 0.2, "PYTHON", (60, 170, 60), y=760, size=160, rot=5)
    stamp(img, t, B["fly"] + 1.0, B["s05"] - 0.1, "STUCK IN THE JUMBOTRON", GOLDW, y=760, size=78, rot=-4)
    tag(img, t, B["ride"], B["flagrant"], "REF: THE GOOSE (ON A TUBE)", GREY, (W / 2, 470))
    if B["flagrant"] <= t < B["s06"]:            # the call
        L, d = layer()
        p = pop(t, B["flagrant"], 0.3)
        rrect(d, (90, 1450, 990, 1640), 26, (250, 210, 20, int(240 * p)))
        d.text((W / 2, 1505), "FLAGRANT FOUL", font=F(56), fill=(15, 15, 20, int(255 * p)), anchor="mm")
        d.text((W / 2, 1585), "#30, WARRIORS  ·  BEING IN THE WAY", font=F(40, False), fill=(15, 15, 20, int(255 * p)), anchor="mm")
        img.alpha_composite(L)
    stamp(img, t, B["unplug"] + 0.1, B["halfcourt"], "UNPLUGGED", RED, y=760, size=140, rot=-5)
    stamp(img, t, B["swish"], B["pile"], "SPLASH", GOLDW, y=760, size=180, rot=6)
    if t >= B["pile"]:
        L, d = layer()
        p = pop(t, B["pile"], 0.35)
        rrect(d, (120, 230, 960, 470), 30, (10, 12, 26, int(235 * p)))
        d.text((W / 2, 285), "FINAL", font=F(46), fill=(190, 195, 215, int(255 * p)), anchor="mm")
        d.text((W / 2, 385), "STEPH 3  ·  TUBE MEN 0", font=F(int(70 * (0.6 + 0.4 * p))), fill=WHITE + (int(255 * p),), anchor="mm")
        img.alpha_composite(L)
    tag(img, t, B["still"] + 0.2, DUR, "TUBES STILL INFLATED: 1", GREY, (W / 2, 560), size=56)


def frame(T):
    t = E.new_to_old(T)
    img = base_frame(t, T).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev10_{float(x):05.1f}.jpg", quality=85)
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
