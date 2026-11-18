"""Ep22 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
SHOTS = [("s01_hook", 0.0), ("s02_truck", B["s02"]), ("s03_potty", B["s03"]), ("s04_granny", B["s04"]), ("s05_balloon", B["s05"]), ("s06_goose", B["s06"])]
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




WBLUE = (20, 70, 160); GOLDY = (250, 200, 40); XRED = (210, 30, 40); DARK = (10, 12, 26); ORANGE = (235, 120, 20); GRN = (40, 170, 80)


def clamp(u):
    return max(0.0, min(1.0, u))


def title(img, t):
    if t >= 3.4:
        return
    a = fade(t, -1, 3.4, 0.25)
    L, d = layer()
    rows = [("WHAT IF", WHITE, 0.1, 90), ("STEPH CURRY", GOLDY, 0.45, 130), ("COULD ONLY SHOOT", WHITE, 0.85, 92), ("AT RANDOM SHIT", (120, 170, 255), 1.25, 112)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 300 + i * 150), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    if a < 1:
        L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L)


MAKES = [("splash1", "GARBAGE TRUCK"), ("swish", "PORTA POTTY"), ("bang", "GRANNY'S PURSE"), ("splash2", "HOT AIR BALLOON")]


def scoreboard(img, t):
    """STEPH: N for N from three; after the honk every 3 flips to a 2"""
    if not (B["splash1"] - 0.4 <= t < B["every"] - 0.2):
        return
    n = sum(1 for k, _ in MAKES if t >= B[k])
    pts = n * (2 if t >= B["two"] else 3)
    L, d = layer()
    y = 120 + (1 - pop(t, B["splash1"] - 0.4, 0.35)) * -80
    rrect(d, (60, y, 1020, y + 130), 24, DARK + (235,))
    rrect(d, (60, y, 420, y + 130), 24, WBLUE + (255,)); d.rectangle((390, y, 420, y + 130), fill=WBLUE + (255,))
    d.text((240, y + 65), "STEPH #30", font=F(54), fill=GOLDY, anchor="mm")
    d.text((600, y + 65), f"{n}/{n} FROM 3", font=F(46), fill=WHITE, anchor="mm")
    d.text((900, y + 65), f"{pts} PTS", font=F(56), fill=XRED if t >= B["two"] else WHITE, anchor="mm")
    img.alpha_composite(L)


def flash(img, t, t0, dur=0.2, peak=230):
    if t0 <= t < t0 + dur:
        a = int(peak * (1 - (t - t0) / dur))
        img.alpha_composite(Image.new("RGBA", img.size, (255, 255, 255, a)))


def recap(img, t):
    """every one of them was a two"""
    if t < B["every"] - 0.1:
        return
    L, d = layer()
    p = pop(t, B["every"] - 0.1, 0.35)
    rrect(d, (90, 220, 990, 720), 30, (10, 12, 26, int(235 * p)))
    d.text((W / 2, 300), "OFFICIAL REVIEW", font=F(68), fill=GOLDY + (int(255 * p),), anchor="mm")
    for i, (k, nm) in enumerate(MAKES):
        q = pop(t, B["every"] + 0.25 * i, 0.25)
        if q > 0:
            d.text((140, 390 + i * 82), nm, font=F(52), fill=WHITE + (int(255 * q),), anchor="lm")
            d.text((940, 390 + i * 82), "2", font=F(64), fill=XRED + (int(255 * q),), anchor="rm")
    img.alpha_composite(L)


def overlays(img, t):
    title(img, t)
    scoreboard(img, t)
    tag(img, t, B["gas"], B["truck"], "PUMP 4  |  $87.43", WHITE, (W / 2, 560), size=54)
    flash(img, t, B["splash1"], 0.15, 200)
    stamp(img, t, B["splash1"], B["gman"], "SPLASH!", GOLDY, y=780, size=230, rot=-6)
    stamp(img, t, B["wtf1"] - 0.3, B["s03"], "WTF", XRED, y=780, size=260, rot=6)
    tag(img, t, B["somebody"], B["swish"] - 0.2, "OCCUPIED", XRED, (W / 2, 560), size=60)
    flash(img, t, B["swish"], 0.15, 200)
    stamp(img, t, B["swish"], B["busts"] - 0.2, "SWISH!", GOLDY, y=780, size=230, rot=5)
    stamp(img, t, B["busts"], B["s04"], "WHO DID THAT", XRED, y=780, size=140, rot=-5)
    tag(img, t, B["purse"], B["bang"], "PURSE: WIDE OPEN", (230, 90, 150), (W / 2, 560), size=56)
    flash(img, t, B["bang"], 0.15, 200)
    stamp(img, t, B["bang"], B["beats"] - 0.4, "NOTHING BUT PURSE", GOLDY, y=780, size=105, rot=-5)
    stamp(img, t, B["beats"] - 0.4, B["s05"], "GRANDMA: 1", XRED, y=780, size=170, rot=6)
    tag(img, t, B["feet300"], B["splash2"], "300 FT", WHITE, (W / 2, 560), size=64)
    flash(img, t, B["splash2"], 0.15, 200)
    stamp(img, t, B["splash2"], B["fuckit"], "SPLASH!", GOLDY, y=780, size=230, rot=-6)
    stamp(img, t, B["fuckit"], B["s06"], "STOLEN", XRED, y=780, size=210, rot=5)
    flash(img, t, B["honk"], 0.15, 200)
    stamp(img, t, B["honk"], B["foot"], "HONK!", ORANGE, y=780, size=240, rot=-6)
    stamp(img, t, B["foot"], B["every"] - 0.1, "FOOT ON THE LINE", XRED, y=780, size=115, rot=5)
    recap(img, t)


def frame(T):
    t = E.new_to_old(T)
    img = base_frame(t, T).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev22_{float(x):05.1f}.jpg", quality=85)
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
