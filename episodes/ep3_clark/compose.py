"""Ep3 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from overlays import *
import overlays as OV


def lerp(a, b, u):
    return a + (b - a) * u


def clamp(u):
    return max(0.0, min(1.0, u))

BASE = os.path.dirname(os.path.abspath(__file__))
FR = os.environ.get("FRAMES", f"{BASE}/frames")
TM = json.load(open(f"{BASE}/timing.json"))
DUR = TM[-1]["end"] + 0.35
SHOTS = [("s01_hook", 0.0), ("s02_setup", 10.6), ("s03_shot1", 21.2), ("s04_shot2", 33.6), ("s05_shot3", 46.75),
         ("s06_final", 56.42), ("s07_swish", 65.29), ("s08_end", 68.88)]
OV.CAP["start"] = 3.56
CHUNKS = caption_chunks(TM)
NAVY = (12, 35, 90); GOLD2 = (250, 175, 30); GREY = (90, 95, 110); MOONC = (120, 125, 140)
_cache = {}


def load(p):
    if p not in _cache:
        if len(_cache) > 40:
            _cache.clear()
        _cache[p] = Image.open(p).convert("RGB")
    return _cache[p]


def base_frame(t):
    name, a = SHOTS[0]
    for n, s in SHOTS:
        if t >= s:
            name, a = n, s
    d = f"{FR}/{name}"
    n = len([f for f in os.listdir(d) if f[0].isdigit()])
    i = max(0, min(int(round((t - a) * FPS)), n - 1))
    ext = "jpg" if os.path.exists(f"{d}/0000.jpg") else "png"
    return load(f"{d}/{i:04d}.{ext}").resize((W, H), Image.LANCZOS)


def title(img, t):
    if t >= 3.5:
        return
    a = fade(t, -1, 3.5, 0.25)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    lines = [("CAN CAITLIN CLARK", WHITE, 0.15, 84), ("HIT A LOGO THREE", GOLD2, 0.9, 92), ("ON THE MOON?", WHITE, 1.9, 118)]
    for i, (txt, col, t0, sz) in enumerate(lines):
        p = pop(t, t0, 0.3)
        if p <= 0:
            continue
        d.text((W / 2, 300 + i * 130), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    if a < 1:
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(layer)


SHOT_START = {1: 21.34, 2: 33.74, 3: 56.55}
DIST = {1: "29 FT", 2: "29 FT", 3: "1,320 FT"}


def shot_no(t):
    return 1 if t < 33.74 else 2 if t < 46.87 else (0 if t < 56.55 else 3)


def hud(img, t):
    if not (21.34 <= t < 68.88):
        return
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    y = 120 + (1 - pop(t, 21.34, 0.35)) * -80
    rrect(d, (70, y, 1010, y + 150), 26, (10, 12, 26, 230))
    rrect(d, (70, y, 500, y + 150), 26, NAVY + (255,)); d.rectangle((460, y, 500, y + 150), fill=NAVY + (255,))
    d.text((110, y + 48), "CLARK", font=F(46), fill=WHITE, anchor="lm")
    d.text((110, y + 108), "MAKES", font=F(28, False), fill=(200, 215, 255), anchor="lm")
    mk = 1 if t >= 65.45 else 0
    pp = 1 + 0.7 * (1 - min(1, (t - 65.45) / 0.4)) if 65.45 <= t < 65.85 else 1
    d.text((450, y + 78), str(mk), font=F(int(100 * pp)), fill=GOLD2 if mk else WHITE, anchor="rm")
    n = shot_no(t)
    if n:
        d.text((540, y + 46), f"SHOT #{n}", font=F(34, False), fill=(180, 185, 210), anchor="lm")
        bump = 1.2 if t - SHOT_START[n] < 0.3 else 1
        d.text((540, y + 104), DIST[n], font=F(int(58 * bump)), fill=GOLD2, anchor="lm")
    else:
        d.text((540, y + 46), "BACKING UP", font=F(34, False), fill=(180, 185, 210), anchor="lm")
        ft = int(lerp(29, 1320, clamp((t - 46.87) / 9.0) ** 2))
        d.text((540, y + 104), f"{ft:,} FT", font=F(58), fill=GOLD2, anchor="lm")
    img.alpha_composite(layer)


def overlays(img, t):
    title(img, t)
    card(img, t, 3.6, 9.1, "MOON vs EARTH", MOONC, [(3.7, "Gravity", "1/6"), (5.2, "Air resistance", "None"), (7.0, "Hang time", "6x longer")], y=170)
    card(img, t, 13.8, 17.3, "THE COURT", NAVY, [(13.9, "Rim", "10 ft"), (14.7, "Ball", "Regulation"), (15.6, "Wind", "0 mph")], y=170)
    hud(img, t)
    stamp(img, t, 27.55, 29.2, "OVER THE BACKBOARD", RED, y=700, size=80)
    tag(img, t, 31.4, 33.5, "STATUS: IN ORBIT", GREY, (W / 2, 420))
    tag(img, t, 42.3, 44.0, "400 FT", RED, (W / 2, 420), size=64)
    tag(img, t, 44.6, 46.6, "STILL BOUNCING", GREY, (W / 2, 420))
    tag(img, t, 54.2, 56.4, "0.25 MILES FROM THE RIM", RED, (W / 2, 420))
    tag(img, t, 60.94, 62.3, "HANG TIME 0:10", GREY, (W / 2, 430), size=60)
    tag(img, t, 62.3, 63.1, "HANG TIME 0:20", GREY, (W / 2, 430), size=60)
    tag(img, t, 64.4, 65.4, "HANG TIME 0:30", RED, (W / 2, 430), size=60)
    stamp(img, t, 65.45, 66.6, "SPLASH", GOLD2, y=650, size=170)
    stamp(img, t, 66.4, 68.3, "FROM A QUARTER MILE", NAVY, y=820, size=96, rot=-4)
    card(img, t, 69.2, DUR, "FINAL STAT LINE", NAVY,
         [(70.3, "Shots", "3"), (72.0, "Balls lost to space", "1"), (74.6, "Longest three ever", "1,320 ft")], y=170)


def frame(t):
    img = base_frame(t).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(float(x)).resize((540, 960)).save(f"/tmp/prev_{float(x):05.1f}.jpg", quality=85)
        sys.exit()
    n = int(DUR * FPS)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-vf", "unsharp=5:5:0.4", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", f"{BASE}/video_silent.mp4"]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i / FPS).tobytes())
        if i % 240 == 0:
            print(i, n, flush=True)
    p.stdin.close(); p.wait()
    print("done")
