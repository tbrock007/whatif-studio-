"""Ep23 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
SHOTS = [("s01_hook", 0.0), ("s02_floor", B["s02"]), ("s03_ninety", B["s03"]), ("s04_cruise", B["s04"]), ("s05_cop", B["s05"])]
OV.CAP["start"] = 3.3; OV.CAP["y"] = 1180
CHUNKS = caption_chunks(TM, max_words=2)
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




GOLDY = (250, 200, 40); XRED = (215, 30, 40); DARK = (10, 12, 26); GRN = (40, 190, 80); WHITE_ = (245, 245, 245)


def clamp(u):
    return max(0.0, min(1.0, u))


def title(img, t):
    if t >= 3.3:
        return
    a = fade(t, -1, 3.3, 0.25)
    L, d = layer()
    rows = [("WHY DO YOU HIT", WHITE, 0.1, 96), ("EVERY RED LIGHT", XRED, 0.5, 112), ("WHEN YOU'RE LATE?", GOLDY, 1.0, 100)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 330 + i * 150), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    if a < 1:
        L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L)


# the same speed profile scene.py drives (kept in step by hand: launch 20 m/s^2 to 90 mph, panic stops, 35 cruise)
A_GO, V90, DEC, V35 = 20.0, 40.0, 33.0, 15.6
T_GO = B["floor"] + 0.1; T_STOP1 = B["red"] + 1.15; MONT = [B["r1"], B["r2"], B["r3"]]; T_CRUISE = B["s04"] + 1.1; T_PULL = B["flashing"]


def speed(t):
    if t < T_GO:
        return 0.0
    if t < T_STOP1 - V90 / DEC:
        return min(V90, A_GO * (t - T_GO))
    if t < T_STOP1:
        return V90 - DEC * (t - (T_STOP1 - V90 / DEC))
    for k, tm in enumerate(MONT):
        if tm - 0.35 <= t < tm:
            return DEC * (tm - t)
    if t < T_CRUISE:
        return 0.0
    v = min(V35, 8.0 * (t - T_CRUISE))
    if t >= T_PULL:
        v = max(0.0, V35 * (1 - (t - T_PULL) / 1.6))
    return v


def speedo(img, t):
    if not (B["s02"] <= t < B["window"]):
        return
    mph = int(round(speed(t) * 2.237))
    L, d = layer()
    x0, y0 = W - 330, 150
    rrect(d, (x0, y0, x0 + 270, y0 + 170), 26, DARK + (225,))
    col = XRED if mph > 50 else (GRN if 33 <= mph <= 37 else WHITE)
    d.text((x0 + 135, y0 + 72), str(mph), font=F(96), fill=col, anchor="mm")
    d.text((x0 + 135, y0 + 140), "MPH", font=F(36), fill=GOLDY, anchor="mm")
    img.alpha_composite(L)


def flash(img, t, t0, dur=0.2, peak=230, col=(255, 255, 255)):
    if t0 <= t < t0 + dur:
        a = int(peak * (1 - (t - t0) / dur))
        img.alpha_composite(Image.new("RGBA", img.size, col + (a,)))


def ticket(img, t):
    t0 = B["ticket"] + 0.4
    if t < t0:
        return
    L, d = layer()
    p = ease_out_back(clamp((t - t0) / 0.35))
    x0, y0 = 150, int(1500 - 1330 * p)
    d.rectangle((x0, y0, W - x0, y0 + 600), fill=(250, 250, 240, 255))
    d.rectangle((x0, y0, W - x0, y0 + 95), fill=(25, 40, 90, 255))
    ink = (20, 20, 25)
    d.text((W / 2, y0 + 48), "TRAFFIC CITATION", font=F(58), fill=WHITE, anchor="mm")
    d.text((x0 + 45, y0 + 160), "VIOLATION:", font=F(42), fill=XRED, anchor="lm")
    d.text((x0 + 45, y0 + 225), "GOING THE SPEED LIMIT", font=F(48), fill=ink, anchor="lm")
    d.text((x0 + 45, y0 + 285), "IN THE FAST LANE", font=F(48), fill=ink, anchor="lm")
    d.line((x0 + 40, y0 + 345, W - x0 - 40, y0 + 345), fill=ink, width=5)
    d.text((x0 + 45, y0 + 410), "FINE", font=F(64), fill=ink, anchor="lm"); d.text((W - x0 - 45, y0 + 410), "$350", font=F(64), fill=XRED, anchor="rm")
    d.text((x0 + 45, y0 + 510), "OFFICER: GOOSE (BADGE #1)", font=F(40), fill=(60, 60, 70), anchor="lm")
    img.alpha_composite(L)


def overlays(img, t):
    title(img, t)
    speedo(img, t)
    tag(img, t, B["timed"], B["s02"], "TIMED FOR 35 MPH", GOLDY, (W / 2, 560), size=60)
    tag(img, t, B["semi"], B["floor"], "SEMI-GENIUS IDEA", WHITE_, (W / 2, 560), size=58)
    stamp(img, t, B["floor"], B["n90"], "FLOOR IT", GOLDY, y=780, size=200, rot=-6)
    for k in ("r1", "r2", "r3"):
        flash(img, t, B[k], 0.15, 120, (255, 30, 30))
        stamp(img, t, B[k], B[k] + 0.45 if k != "r3" else B["early"], "RED", XRED, y=780, size=280, rot=(-7 if k == "r2" else 6))
    tag(img, t, B["early"], B["s04"], "EARLY FOR EVERY LIGHT", XRED, (W / 2, 560), size=54)
    for k in ("g1", "g2"):
        stamp(img, t, B[k], B[k] + 0.7, "GREEN", GRN, y=780, size=250, rot=(6 if k == "g1" else -6))
    tag(img, t, B["smooth"], B["s05"], "CODE: CRACKED", GRN, (W / 2, 560), size=60)
    tag(img, t, B["cop"], B["window"], "WOOP WOOP", XRED, (W / 2, 560), size=60)
    flash(img, t, B["goose"], 0.15, 200)
    stamp(img, t, B["goose"], B["ticket"] + 0.4, "OFFICER GOOSE", GOLDY, y=780, size=150, rot=-5)
    ticket(img, t)


def frame(T):
    t = E.new_to_old(T)
    img = base_frame(t, T).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev23_{float(x):05.1f}.jpg", quality=85)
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
