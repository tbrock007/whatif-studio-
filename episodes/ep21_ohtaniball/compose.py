"""Ep21 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
SHOTS = [("s01_hook", 0.0), ("s02_swing", B["s02"]), ("s03_tacos", B["s03"]), ("s04_street", B["s04"]), ("s05_wedding", B["s05"]), ("s06_space", B["s06"]), ("s07_goose", B["s07"])]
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




DODB = (20, 70, 160); GOLDY = (250, 200, 40); XRED = (210, 30, 40); DARK = (10, 12, 26); ORANGE = (235, 120, 20); PINK = (230, 90, 150); SKYB = (30, 110, 230)


def clamp(u):
    return max(0.0, min(1.0, u))


def title(img, t):
    if t >= 3.0:
        return
    a = fade(t, -1, 3.0, 0.25)
    L, d = layer()
    rows = [("WHAT IF", WHITE, 0.1, 90), ("SHOHEI OHTANI", (110, 170, 255), 0.45, 118), ("HIT IT SO HARD", WHITE, 0.85, 100), ("IT NEVER LANDED", GOLDY, 1.25, 112)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 300 + i * 150), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    if a < 1:
        L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L)


STOPS_ = [("crack", "STADIUM"), ("s03", "TACO SHACK"), ("s04", "MAIN ST"), ("s05", "A WEDDING"), ("s06", "SPACE"), ("s07", "BACK HOME")]


def tracker(img, t):
    """'BALL TRACKER' bug: where the ball is right now and how far it's gone"""
    if not (B["crack"] <= t < B["catches"] + 0.3):
        return
    loc = STOPS_[0][1]
    for k, nm in STOPS_:
        if t >= B[k]:
            loc = nm
    miles = 0.0 if t < B["crack"] else (t - B["crack"]) ** 2.2 * 9.0
    L, d = layer()
    y = 120 + (1 - pop(t, B["crack"], 0.35)) * -80
    rrect(d, (60, y, 1020, y + 130), 24, DARK + (235,))
    rrect(d, (60, y, 470, y + 130), 24, DODB + (255,)); d.rectangle((440, y, 470, y + 130), fill=DODB + (255,))
    d.text((265, y + 65), "BALL TRACKER", font=F(46), fill=WHITE, anchor="mm")
    d.text((745, y + 42), loc, font=F(44), fill=GOLDY, anchor="mm")
    d.text((745, y + 96), f"{int(miles):,} MI", font=F(40), fill=WHITE, anchor="mm")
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


def overlays(img, t):
    title(img, t)
    tracker(img, t)
    tag(img, t, B["strikes"], B["pitch"], "BALLS 1  STRIKES 2", WHITE, (W / 2, 560), size=56)
    bars(img, t, B["crack"] - 0.1, B["crack"] + 0.5)
    flash(img, t, B["crack"], 0.18, 230)
    stamp(img, t, B["crack"], B["board"], "CRACK!", GOLDY, y=760, size=230, rot=-6)
    flash(img, t, B["board"] + 0.1, 0.15, 180)
    stamp(img, t, B["board"] + 0.1, B["holy"], "SCOREBOARD: DEAD", XRED, y=760, size=96, rot=5)
    stamp(img, t, B["holy"], B["s03"], "HOLY SHIT", ORANGE, y=760, size=180, rot=-5)
    flash(img, t, B["knocks"] + 0.13, 0.15, 200)
    stamp(img, t, B["knocks"] + 0.13, B["screams"] - 0.3, "BURRITO DOWN", XRED, y=760, size=120, rot=-6)
    stamp(img, t, B["screams"] + 0.4, B["s04"], "SON OF A BITCH", ORANGE, y=760, size=108, rot=5)
    stamp(img, t, B["stop"] + 0.05, B["stop"] + 1.0, "CLANG!", GOLDY, y=780, size=200, rot=-6)
    stamp(img, t, B["cop"] + 0.15, B["cop"] + 1.1, "WOOP WOOP", SKYB, y=780, size=170, rot=6)
    flash(img, t, B["head"], 0.15, 220)
    stamp(img, t, B["head"], B["echo"], "BONK!", XRED, y=760, size=250, rot=-7)
    tag(img, t, B["echo"], B["s05"], "*bonk*  *bonk*  *bonk*", WHITE, (W / 2, 560), size=54)
    flash(img, t, B["cake"], 0.15, 220)
    stamp(img, t, B["cake"], B["frosting"] - 0.3, "SPLAT!", PINK, y=780, size=230, rot=6)
    tag(img, t, B["frosting"], B["groom"], "BRIDE: FROSTED", PINK, (W / 2, 560), size=56)
    stamp(img, t, B["groom"], B["s06"], "HIS FAULT", XRED, y=780, size=170, rot=-5)
    tag(img, t, B["leaves"], B["laps"], "LEAVING EARTH", WHITE, (W / 2, 560), size=56)
    stamp(img, t, B["laps"], B["astronaut"], "LAP 1", GOLDY, y=780, size=220, rot=6)
    stamp(img, t, B["wtf"], B["s07"], "WTF", XRED, y=780, size=260, rot=-6)
    flash(img, t, B["catches"], 0.15, 200)
    stamp(img, t, B["catches"], B["honk"], "CAUGHT", GOLDY, y=780, size=190, rot=5)
    stamp(img, t, B["honk"], B["foul"], "HONK!", ORANGE, y=780, size=240, rot=-6)
    stamp(img, t, B["foul"], B["ohtani"], "FOUL BALL", XRED, y=780, size=190, rot=6)
    if t >= B["ohtani"] + 0.3:
        L, d = layer()
        p = pop(t, B["ohtani"] + 0.3, 0.35)
        rrect(d, (110, 230, 970, 520), 30, (10, 12, 26, int(235 * p)))
        d.text((W / 2, 310), "FINAL STAT LINE", font=F(70), fill=GOLDY + (int(255 * p),), anchor="mm")
        d.text((W / 2, 395), "EXIT VELO: YES", font=F(60), fill=WHITE + (int(255 * p),), anchor="mm")
        d.text((W / 2, 465), "RESULT: FOUL BALL", font=F(60), fill=XRED + (int(255 * p),), anchor="mm")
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
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev21_{float(x):05.1f}.jpg", quality=85)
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
