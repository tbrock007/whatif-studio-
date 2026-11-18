"""Ep20 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
SHOTS = [("s01_hook", 0.0), ("s02_doors", B["s02"]), ("s03_juke", B["s03"]), ("s04_cop", B["s04"]), ("s05_dive", B["s05"]), ("s06_goose", B["s06"])]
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




RAV = (60, 25, 110); GOLDY = (250, 200, 40); XRED = (210, 30, 40); DARK = (10, 12, 26); GRN = (40, 170, 80)


def clamp(u):
    return max(0.0, min(1.0, u))


def run_y(t):
    a = max(0.0, t - B["takes"]); tau = 0.35
    return 9.6 + 5.5 * (a - tau * (1 - math.exp(-a / tau)))


Y_END = run_y(B["dives"]) + 6.0                  # where the belly slide stops (matches scene.py)


def title(img, t):
    if t >= 3.0:
        return
    a = fade(t, -1, 3.0, 0.25)
    L, d = layer()
    rows = [("WHAT IF", WHITE, 0.1, 90), ("LAMAR JACKSON", (150, 90, 230), 0.45, 118), ("SURVIVED", WHITE, 0.85, 100), ("BLACK FRIDAY", GOLDY, 1.25, 128)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 300 + i * 150), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    if a < 1:
        L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L)


def hud(img, t):
    """broadcast bug: RAVENS #8 and his rushing yards, live, from the take-off to the end zone"""
    if not (B["takes"] - 0.2 <= t < B["s06"]):
        return
    L, d = layer()
    y = 120 + (1 - pop(t, B["takes"] - 0.2, 0.35)) * -80
    yds = int(round(99 * clamp((run_y(min(t, B["dives"] + 1.4)) - 9.6) / (Y_END - 9.6))))
    rrect(d, (60, y, 1020, y + 130), 24, DARK + (235,))
    rrect(d, (60, y, 420, y + 130), 24, RAV + (255,)); d.rectangle((390, y, 420, y + 130), fill=RAV + (255,))
    d.text((240, y + 65), "LAMAR #8", font=F(54), fill=WHITE, anchor="mm")
    d.text((600, y + 65), "RUSH YDS", font=F(46), fill=GOLDY, anchor="mm")
    d.text((900, y + 65), str(yds), font=F(84), fill=WHITE, anchor="mm")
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


def big_num(img, t):
    for k, nxt, txt in (("y40", "y20", "40"), ("y20", "y10", "20"), ("y10", "s05", "10")):
        t0, t1 = B[k], B[nxt]
        if t0 <= t < t1:
            L, d = layer()
            p = pop(t, t0, 0.25)
            d.text((W / 2, 760), txt, font=F(int(380 * (0.5 + 0.5 * p))), fill=WHITE, anchor="mm", stroke_width=18, stroke_fill=(0, 0, 0))
            img.alpha_composite(L)


def receipt(img, t):
    """the final bill"""
    t0 = B["price"]
    if t < t0:
        return
    L, d = layer()
    p = ease_out_back(clamp((t - t0) / 0.35))
    x0, y0 = 160, int(1500 - 1240 * p)
    d.rectangle((x0, y0, W - x0, y0 + 620), fill=(250, 250, 245, 255))
    for i in range(0, W - 2 * x0, 40):                                   # torn bottom edge
        d.polygon([(x0 + i, y0 + 620), (x0 + i + 20, y0 + 650), (x0 + i + 40, y0 + 620)], fill=(250, 250, 245, 255))
    ink = (20, 20, 25)
    d.text((W / 2, y0 + 70), "MEGA MALL", font=F(64), fill=ink, anchor="mm")
    d.text((x0 + 50, y0 + 170), "65\" TV  x1", font=F(48), fill=ink, anchor="lm"); d.text((W - x0 - 50, y0 + 170), "$9,000", font=F(48), fill=ink, anchor="rm")
    d.text((x0 + 50, y0 + 250), "COUPON 99%", font=F(48), fill=XRED, anchor="lm"); d.text((W - x0 - 50, y0 + 250), "EXPIRED", font=F(48), fill=XRED, anchor="rm")
    d.line((x0 + 40, y0 + 320, W - x0 - 40, y0 + 320), fill=ink, width=5)
    d.text((x0 + 50, y0 + 400), "TOTAL", font=F(72), fill=ink, anchor="lm"); d.text((W - x0 - 50, y0 + 400), "$9,000", font=F(72), fill=ink, anchor="rm")
    d.text((W / 2, y0 + 520), "YOU SAVED: $0", font=F(56), fill=XRED, anchor="mm")
    img.alpha_composite(L)


def overlays(img, t):
    title(img, t)
    hud(img, t)
    tag(img, t, B["tv"], B["pct"], "1 TV LEFT", GOLDY, (W / 2, 560), size=60)
    stamp(img, t, B["pct"], B["shoppers"], "99% OFF", XRED, y=760, size=220, rot=-7)
    tag(img, t, B["shoppers"], B["s02"], "500 SHOPPERS WAITING", WHITE, (W / 2, 560), size=54)
    flash(img, t, B["open"], 0.15, 160)
    stamp(img, t, B["stampede"] + 0.3, B["grabs"] - 0.3, "STAMPEDE", XRED, y=760, size=190, rot=6)
    tag(img, t, B["grabs"] + 0.2, B["tucks"], "LAST TV: SECURED", GRN, (W / 2, 560), size=56)
    stamp(img, t, B["tucks"] + 0.1, B["takes"], "BALL SECURITY", GOLDY, y=760, size=130, rot=-5)
    stamp(img, t, B["grandma"] - 0.05, B["grandma"] + 1.0, "JUKED", GOLDY, y=780, size=200, rot=-6)
    stamp(img, t, B["cart"] - 0.2, B["cart"] + 1.0, "HURDLE", GOLDY, y=780, size=190, rot=6)
    stamp(img, t, B["ps5"] - 0.3, B["ps5"] + 0.9, "SPIN MOVE", GOLDY, y=780, size=160, rot=-5)
    flash(img, t, B["trucked"], 0.15, 200)
    stamp(img, t, B["trucked"], B["s04"], "TRUCKED", XRED, y=780, size=200, rot=6)
    tag(img, t, B["segway"], B["stiff"], "MALL COP  |  TOP SPEED 12 MPH", WHITE, (W / 2, 560), size=50)
    bars(img, t, B["arm"] - 0.15, B["arm"] + 0.9)
    flash(img, t, B["arm"], 0.15, 220)
    stamp(img, t, B["arm"], B["fountain"] - 0.3, "STIFF ARM", GOLDY, y=760, size=180, rot=-6)
    stamp(img, t, B["fountain"] - 0.3, B["y40"], "SPLASH", (30, 110, 230), y=760, size=200, rot=5)
    big_num(img, t)
    flash(img, t, B["touchdown"], 0.2, 230)
    stamp(img, t, B["touchdown"], B["spikes"] - 0.1, "TOUCHDOWN", GOLDY, y=760, size=170, rot=-6)
    stamp(img, t, B["spikes"] + 0.1, B["s06"], "SPIKED!", XRED, y=760, size=200, rot=5)
    tag(img, t, B["scans"] + 0.1, B["gref"], "*BEEP*", WHITE, (W / 2, 560), size=60)
    tag(img, t, B["coupon"], B["honk"], "COUPON: 99% OFF", GOLDY, (W / 2, 560), size=56)
    flash(img, t, B["honk"], 0.15, 200)
    stamp(img, t, B["honk"], B["expired"] - 0.05, "HONK!", (235, 120, 20), y=760, size=230, rot=6)
    stamp(img, t, B["expired"] - 0.05, B["full"], "EXPIRED", XRED, y=760, size=210, rot=-7)
    tag(img, t, B["expired"] + 0.5, B["full"], "FLAG ON THE PLAY", GOLDY, (W / 2, 560), size=56)
    receipt(img, t)


def frame(T):
    t = E.new_to_old(T)
    img = base_frame(t, T).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev20_{float(x):05.1f}.jpg", quality=85)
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
