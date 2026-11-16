"""Ep15 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
SHOTS = [("s01_hook", 0.0), ("s02_first", B["s02"]), ("s03_pile", B["s03"]), ("s04_lebron", B["s04"]), ("s05_goose", B["s05"]), ("s06_end", B["s06"])]
OV.CAP["start"] = 3.0
CHUNKS = caption_chunks(TM)
LAKE = (250, 190, 25); PURP = (120, 40, 160); GSWB = (20, 80, 180); WGOLD = (250, 190, 25); GREY = (90, 95, 110); SKY = (120, 200, 255)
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
    rows = [("WHAT IF", WHITE, 0.1, 90), ("STEPH'S SHOTS", WGOLD, 0.5, 110), ("NEVER", WHITE, 1.0, 140), ("CAME DOWN", GSWB, 1.5, 130)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 300 + i * 150), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    if a < 1:
        L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L)


def clamp(u):
    return max(0.0, min(1.0, u))


def threes(t):
    """how many have gone up (matches the launch schedule in scene.py)"""
    if t < B["h_shoot"]:
        return 0
    if t < B["bang"]:
        return 1
    if t < B["s03"] + 0.35:
        return 2
    if t < B["ten"]:
        return 2 + int(8 * (t - B["s03"] - 0.35) / (B["ten"] - B["s03"] - 0.35))
    if t < B["fifty"]:
        return 10 + int(40 * (t - B["ten"]) / (B["fifty"] - B["ten"]))
    u = clamp((t - B["fifty"] - 0.05) / (B["plane"] - 0.4 - B["fifty"]))
    n = 50 + int(549 * u ** (1 / 0.8))
    return min(600, n + (1 if t > B["block"] + 0.35 else 0))


def hud(img, t):
    if not (B["s02"] <= t < B["s06"]):
        return
    L, d = layer()
    y = 120 + (1 - pop(t, B["s02"], 0.35)) * -80
    rrect(d, (60, y, 1020, y + 140), 24, (10, 12, 26, 235))
    rrect(d, (60, y, 330, y + 140), 24, GSWB + (255,)); d.rectangle((300, y, 330, y + 140), fill=GSWB + (255,))
    d.text((90, y + 45), "WARRIORS", font=F(34), fill=WGOLD, anchor="lm")
    d.text((310, y + 75), "0", font=F(92), fill=WHITE, anchor="rm")
    d.rectangle((330, y, 600, y + 140), fill=PURP + (255,))
    d.text((360, y + 45), "LAKERS", font=F(36), fill=LAKE, anchor="lm"); d.text((580, y + 75), "0", font=F(92), fill=WHITE, anchor="rm")
    st = [(B["s02"], "1ST QTR"), (B["bang"], "BALL: MISSING"), (B["s03"], "BALLS IN SKY"), (B["s05"], "OFFICIAL REVIEW")]
    d.text((630, y + 45), [s_ for a_, s_ in st if t >= a_][-1], font=F(38), fill=GOLD, anchor="lm")
    d.text((630, y + 100), f"BALLS UP: {threes(t)}", font=F(30, False), fill=(190, 195, 215), anchor="lm")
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
    tag(img, t, B["h_stays"] + 0.2, B["s02"], "ALTITUDE: 200 FT", WHITE, (W / 2, 470), size=60)
    tag(img, t, B["pull"] - 0.4, B["bang"], "30 FT", WGOLD, (W / 2, 470), size=70)
    stamp(img, t, B["bang"], B["clouds"], "BANG", WGOLD, y=760, size=200, rot=-6)
    tag(img, t, B["ref"] + 0.3, B["nobody"], "REF: STILL LOOKING", GREY, (W / 2, 470), size=58)
    tag(img, t, B["nobody"] + 0.3, B["s03"], "RULEBOOK: NO HELP", GREY, (W / 2, 470), size=58)
    tag(img, t, B["cloud"] + 0.3, B["plane"] - 0.4, "FORECAST: 100% BALLS", WHITE, (W / 2, 560), size=58)
    tag(img, t, B["plane"] - 0.2, B["s04"], "FLIGHT 30: REROUTED", WHITE, (W / 2, 560), size=58)
    stamp(img, t, B["block"] + 0.45, B["jumps"], "BLOCKED?", LAKE, y=760, size=150, rot=-5)
    meter(img, t, B["jumps"], B["s05"], "LEBRON ALT", f"{int(min(185, max(0, (t - B['jumps']) * 140)))} FT")
    tag(img, t, B["ladder"] + 0.4, B["s05"], "LADDER: 16 FT", GREY, (W / 2, 470), size=60)
    call(img, t, B["blows"] + 0.4, B["s06"], "WHISTLE", "ALL BALLS: COME DOWN")
    meter(img, t, B["s06"], B["final"], "INCOMING", f"{max(0, 600 - int(max(0.0, t - B['s06'] - 0.8) * 240))}")
    stamp(img, t, B["goose"] + 0.15, B["final"], "BONK", RED, y=760, size=190, rot=6)
    if t >= B["final"]:
        L, d = layer()
        p = pop(t, B["final"], 0.35)
        rrect(d, (120, 230, 960, 520), 30, (10, 12, 26, int(235 * p)))
        d.text((W / 2, 285), "FINAL SCORE", font=F(46), fill=(190, 195, 215, int(255 * p)), anchor="mm")
        d.text((W / 2, 370), "STEPH  600", font=F(72), fill=WGOLD + (int(255 * p),), anchor="mm")
        q = pop(t, B["zero"], 0.3)
        if t >= B["zero"]:
            d.text((W / 2, 460), "GRAVITY  0", font=F(int(72 * (0.6 + 0.4 * q))), fill=WHITE + (int(255 * p),), anchor="mm")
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
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev15_{float(x):05.1f}.jpg", quality=85)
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
