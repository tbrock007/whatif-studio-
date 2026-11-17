"""Ep18 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
SHOTS = [("s01_hook", 0.0), ("s02_bag", B["s02"]), ("s03_drive", B["s03"]), ("s04_stop", B["s04"]), ("s05_airport", B["s05"]), ("s06_goose", B["s06"])]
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




NAVYC = (20, 40, 95); BRED = (200, 25, 40); GOLDY = (250, 200, 40); DARK = (10, 12, 26)
T_JUKE = B["juke"] + 0.25
T_FRONT = B["straight"] + 0.3


def clamp(u):
    return max(0.0, min(1.0, u))


def title(img, t):
    if t >= 3.0:
        return
    a = fade(t, -1, 3.0, 0.25)
    L, d = layer()
    rows = [("WHAT IF", WHITE, 0.1, 90), ("TOM BRADY", BRED, 0.45, 140), ("WAS YOUR", WHITE, 0.85, 105), ("UBER DRIVER", GOLDY, 1.25, 120)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 300 + i * 150), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    if a < 1:
        L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L)


def clock(t):
    """game clock: 2:00 at 'drill', 0:01 at 'left'"""
    if t < B["drill"]:
        return None
    u = clamp((t - B["drill"]) / (B["left"] - B["drill"]))
    s = max(1, int(round(120 - 119 * u)))
    return f"{s // 60}:{s % 60:02d}"


def star(d, cx, cy, r, fill, outline=None, w=0):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill, outline=outline, width=w)


def hud(img, t):
    """the ride card, which turns into a scoreboard at the two minute drill"""
    if not (B["s02"] <= t < B["rings"]) or B["goose"] - 0.35 <= t < B["onestar"]:
        return
    for a_, b_ in ((B["launch"] - 0.15, B["launch"] + 1.2), (T_JUKE - 0.65, T_JUKE + 0.85), (T_FRONT - 0.1, T_FRONT + 0.95)):
        if a_ <= t < b_:
            return
    L, d = layer()
    y = 120 + (1 - pop(t, B["s02"], 0.35)) * -80
    rrect(d, (60, y, 1020, y + 140), 24, DARK + (235,))
    rrect(d, (60, y, 330, y + 140), 24, (15, 15, 18, 255)); d.rectangle((300, y, 330, y + 140), fill=(15, 15, 18, 255))
    d.text((195, y + 50), "RIDE", font=F(44), fill=WHITE, anchor="mm")
    d.text((195, y + 102), "UBER X", font=F(28, False), fill=(190, 195, 215), anchor="mm")
    d.text((360, y + 45), "TOM B.  #12", font=F(40), fill=WHITE, anchor="lm")
    rt = "1.00" if t >= B["onestar"] else "4.97"
    star(d, 378, y + 100, 18, GOLDY + (255,))
    d.text((405, y + 100), rt, font=F(34), fill=(BRED if rt == "1.00" else WHITE), anchor="lm")
    ck = clock(t)
    if ck is None:
        d.text((1000, y + 45), "TO: AIRPORT", font=F(30), fill=GOLDY, anchor="rm")
        d.text((1000, y + 100), "ETA 22 MIN", font=F(32, False), fill=WHITE, anchor="rm")
    else:
        rrect(d, (760, y + 14, 1006, y + 126), 16, (BRED if t < B["td"] else (30, 140, 60)) + (255,))
        d.text((883, y + 42), "4TH QTR" if t < B["td"] else "FINAL", font=F(26), fill=WHITE, anchor="mm")
        d.text((883, y + 92), ck if t < B["td"] else "TD", font=F(52), fill=WHITE, anchor="mm")
    img.alpha_composite(L)


def big_clock(img, t, t0, t1, txt, col):
    if t0 <= t < t1:
        L, d = layer()
        p = pop(t, t0, 0.3)
        sz = int(260 * (0.5 + 0.5 * p))
        rrect(d, (W / 2 - 300, 560, W / 2 + 300, 860), 40, (10, 10, 14, int(225 * min(1, p))))
        d.text((W / 2, 710), txt, font=F(sz), fill=col, anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0))
        img.alpha_composite(L)


def flash(img, t, t0, dur=0.25, peak=255):
    if t0 <= t < t0 + dur:
        a = int(peak * (1 - (t - t0) / dur))
        L = Image.new("RGBA", img.size, (255, 255, 255, a)); img.alpha_composite(L)


def bars(img, t, t0, t1, h=260):
    if t0 - 0.05 <= t < t1 + 0.2:
        k = ease_out_back(clamp((t - t0) / 0.25)) if t < t1 else 1 - clamp((t - t1) / 0.2)
        L, d = layer(); bh = int(h * min(1.0, k))
        d.rectangle((0, 0, W, bh), fill=(0, 0, 0, 255)); d.rectangle((0, H - bh, W, H), fill=(0, 0, 0, 255))
        img.alpha_composite(L)


def bullet_time(img, t, t0, t1):
    """bars + a little BULLET TIME label in the corner"""
    bars(img, t, t0, t1, 170)
    if t0 <= t < t1:
        L, d = layer()
        d.text((W - 60, 210), "BULLET TIME", font=F(34), fill=GOLDY + (255,), anchor="rm")
        img.alpha_composite(L)


def pilot_card(img, t):
    t0, t1 = B["goose"], B["onestar"] - 0.05
    bars(img, t, t0 - 0.3, t1)
    p = pop(t, t0 + 0.05, 0.35)
    if p > 0 and t < t1:
        L, d = layer()
        x = int(-700 * (1 - p)) + W // 2; a_ = int(255 * min(1.0, p))
        rrect(d, (x - 480, 300, x + 480, 490), 24, (12, 12, 18, int(220 * min(1.0, p))), outline=GOLDY + (a_,), width=6)
        text_outlined(d, (x, 370), "CAPTAIN GOOSE REF", F(78), GOLDY + (a_,), stroke=8)
        d.text((x, 450), "PILOT  -  REFEREE  -  UNDEFEATED", font=F(32), fill=(235, 235, 240, a_), anchor="mm")
        img.alpha_composite(L)


def rating(img, t):
    """RATE YOUR DRIVER: one star, slammed in by a goose wing"""
    t0, t1 = B["onestar"] - 0.05, B["rings"]
    if not (t0 <= t < t1):
        return
    L, d = layer()
    p = pop(t, t0, 0.3)
    yc = 760 + (1 - p) * 500
    rrect(d, (110, yc - 260, 970, yc + 260), 40, (250, 250, 252, 245), outline=(20, 20, 26, 255), width=6)
    d.text((W / 2, yc - 190), "RATE YOUR DRIVER", font=F(48), fill=(20, 20, 26), anchor="mm")
    d.text((W / 2, yc - 120), "TOM B.  -  UBER X", font=F(36, False), fill=(90, 95, 110), anchor="mm")
    k = clamp((t - (t0 + 0.35)) / 0.2)
    for i in range(5):
        cx = W / 2 + (i - 2) * 160
        if i == 0 and k > 0:
            star(d, cx, yc + 10, 62 * (1 + 0.4 * (1 - k)), GOLDY + (255,), (20, 20, 26, 255), 5)
        else:
            star(d, cx, yc + 10, 62, (225, 228, 235, 255), (150, 155, 165, 255), 4)
    d.text((W / 2, yc + 140), "TIP: $0.00", font=F(44), fill=BRED, anchor="mm")
    d.text((W / 2, yc + 205), "COMMENT: HONK", font=F(32, False), fill=(90, 95, 110), anchor="mm")
    img.alpha_composite(L)


def overlays(img, t):
    title(img, t)
    hud(img, t)
    tag(img, t, B["pulls"], B["eyeblack"], "DRIVER: TOM B.  4.97", NAVYC, (W / 2, 560), size=56)
    tag(img, t, B["eyeblack"] + 0.1, B["s02"], "EYE BLACK: ON", (20, 20, 26), (W / 2, 560), size=60)
    stamp(img, t, B["snap"], B["snap"] + 0.7, "HIKE!", GOLDY, y=760, size=170, rot=-6)
    bullet_time(img, t, B["launch"] - 0.1, B["launch"] + 1.0)
    stamp(img, t, B["yards"] + 0.4, B["yards"] + 1.6, "60 YARDS", BRED, y=760, size=150, rot=5)
    stamp(img, t, B["truck"] + 0.15, B["s03"], "COMPLETE", (30, 150, 70), y=760, size=150, rot=-5)
    stamp(img, t, B["omaha"], B["omaha"] + 0.65, "OMAHA!", GOLDY, y=700, size=170, rot=-8)
    stamp(img, t, B["omaha2"], B["omaha2"] + 0.8, "OMAHA!!", BRED, y=820, size=190, rot=7)
    tag(img, t, B["red"] - 0.2, T_JUKE - 0.6, "LIGHT: RED", BRED, (W / 2, 560), size=60)
    bullet_time(img, t, T_JUKE - 0.6, T_JUKE + 0.65)
    stamp(img, t, T_JUKE - 0.1, B["s04"], "JUKED", GOLDY, y=760, size=200, rot=-6)
    tag(img, t, B["stop"] - 0.2, B["spikes"], "+1 STOP?", (240, 240, 245), (W / 2, 560), size=60)
    flash(img, t, B["dash"] - 0.05, 0.18, 200)
    stamp(img, t, B["dash"], B["nostops"], "SPIKED", BRED, y=760, size=190, rot=6)
    stamp(img, t, B["nostops"], B["drill"], "NO STOPS", (20, 20, 26), y=760, size=170, rot=-5)
    big_clock(img, t, B["drill"], B["drill"] + 0.95, "2:00", BRED)
    tag(img, t, B["drop"] - 0.1, T_FRONT - 0.1, "DROP-OFF LANE: IGNORED", (240, 240, 245), (W / 2, 560), size=52)
    flash(img, t, T_FRONT - 0.03, 0.2, 230)
    bullet_time(img, t, T_FRONT - 0.05, T_FRONT + 0.75)
    stamp(img, t, B["security"], B["security"] + 0.9, "TSA: SKIPPED", BRED, y=760, size=140, rot=-6)
    stamp(img, t, B["runway"], B["s06"], "ON THE RUNWAY", GOLDY, y=760, size=130, rot=5)
    big_clock(img, t, B["left"] - 0.3, B["td"] - 0.05, "0:01", BRED)
    flash(img, t, B["td"])
    stamp(img, t, B["td"], B["cockpit"], "TOUCHDOWN", GOLDY, y=760, size=150, rot=-5)
    pilot_card(img, t)
    flash(img, t, B["goose"] - 0.05, 0.2, 220)
    rating(img, t)
    if t >= B["rings"]:
        L, d = layer()
        p = pop(t, B["rings"], 0.35)
        rrect(d, (120, 230, 960, 560), 30, (10, 12, 26, int(235 * p)))
        d.text((W / 2, 320), "7 RINGS", font=F(110), fill=GOLDY + (int(255 * p),), anchor="mm")
        p2 = pop(t, B["rings"] + 1.4, 0.3)
        if p2 > 0:
            star(d, W / 2 - 150, 470, 42, GOLDY + (int(255 * p2),))
            d.text((W / 2 + 30, 470), "1 STAR", font=F(90), fill=BRED + (int(255 * p2),), anchor="mm")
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
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev18_{float(x):05.1f}.jpg", quality=85)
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
