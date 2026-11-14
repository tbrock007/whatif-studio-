"""Ep4 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
from edl import EDL
E = EDL(BASE, DUR)
SHOTS = [("s01_hook", 0.0), ("s02_setup", 12.2), ("s03_play1", 22.65), ("s04_play2", 35.8), ("s05_play3", 51.05), ("s06_fg", 65.48), ("s07_end", 81.9)]
OV.CAP["start"] = 3.59
CHUNKS = caption_chunks(TM)
NAVY = (0, 34, 82); SILV = (150, 160, 175); PINK = (235, 120, 110); GREEN2 = (40, 150, 70)
_cache = {}


def load(p):
    if p not in _cache:
        if len(_cache) > 40:
            _cache.clear()
        _cache[p] = Image.open(p).convert("RGB")
    return _cache[p]


def base_frame(t, T=None):
    """t: original-timeline time (picks the shot); T: edited-timeline time (picks the frame)"""
    name, a = SHOTS[0]
    for n, s in SHOTS:
        if t >= s:
            name, a = n, s
    T = E.old_to_new(t) if T is None else T
    d = f"{FR}/{name}"
    n = 1 + max(int(f[:4]) for f in os.listdir(d) if f[:4].isdigit())   # highest frame index (works on twos too)
    i = max(0, min(int(round((T - E.old_to_new(a)) * FPS)), n - 1))
    ext = "jpg" if os.path.exists(f"{d}/0000.jpg") else "png"
    while i > 0 and not os.path.exists(f"{d}/{i:04d}.{ext}"):   # rendered on twos: hold the previous frame
        i -= 1
    return load(f"{d}/{i:04d}.{ext}").resize((W, H), Image.LANCZOS)


def title(img, t):
    if t >= 3.55:
        return
    a = fade(t, -1, 3.55, 0.25)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    lines = [("53 COWBOYS", WHITE, 0.15, 104), ("vs", GOLD, 0.8, 70), ("1 DAD WITH A", WHITE, 1.4, 88), ("LEAF BLOWER", PINK, 2.0, 112)]
    for i, (txt, col, t0, sz) in enumerate(lines):
        p = pop(t, t0, 0.3)
        if p <= 0:
            continue
        d.text((W / 2, 290 + i * 125), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    if a < 1:
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(layer)


def down_text(t):
    return "1st & 10" if t < 35.8 else "2nd & 10" if t < 51.05 else "3rd & 10" if t < 65.48 else "4th & 10"


def hud(img, t):
    if not (22.65 <= t < 81.9):
        return
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    y = 120 + (1 - pop(t, 22.65, 0.35)) * -80
    rrect(d, (60, y, 1020, y + 140), 24, (10, 12, 26, 235))
    rrect(d, (60, y, 330, y + 140), 24, PINK + (255,)); d.rectangle((300, y, 330, y + 140), fill=PINK + (255,))
    d.text((90, y + 45), "GARY", font=F(40), fill=WHITE, anchor="lm")
    g = 2 if t >= 79.7 else 0
    pp = 1 + 0.8 * (1 - min(1, (t - 79.7) / 0.4)) if 79.7 <= t < 80.1 else 1
    d.text((310, y + 75), str(g), font=F(int(92 * pp)), fill=WHITE, anchor="rm")
    d.rectangle((330, y, 600, y + 140), fill=NAVY + (255,))
    d.text((360, y + 45), "DAL", font=F(40), fill=WHITE, anchor="lm")
    d.text((580, y + 75), "0", font=F(92), fill=WHITE, anchor="rm")
    d.text((630, y + 45), down_text(t), font=F(40), fill=GOLD, anchor="lm")
    d.text((630, y + 100), "BALL ON DAL 20" if t < 65.48 else "40-YD FG ATTEMPT", font=F(26, False), fill=(190, 195, 215), anchor="lm")
    img.alpha_composite(layer)


def overlays(img, t):
    title(img, t)
    card(img, t, 3.6, 9.2, "THE MATCHUP", NAVY, [(3.7, "Cowboys", "53 pros"), (5.2, "Gary", "1 dad"), (6.6, "Contact allowed", "NONE")], y=170)
    card(img, t, 13.4, 21.0, "GARY", PINK, [(14.3, "Visor", "Yes"), (16.0, "Fucks left to give", "0"), (17.7, "Wind speed", "200 mph"), (19.4, "HOA rage", "MAX")], y=170)
    hud(img, t)
    stamp(img, t, 28.5, 30.2, "INTO THE THIRD ROW", RED, y=760, size=100, rot=-5)
    tag(img, t, 31.4, 35.4, "CAUGHT BY: SOME DUDE", GREY if "GREY" in globals() else (90, 95, 110), (W / 2, 400))
    tag(img, t, 40.2, 42.0, "BALL: GONE", RED, (W / 2, 400), size=64)
    tag(img, t, 47.0, 50.8, "BALLS IN HAND: 0", (90, 95, 110), (W / 2, 400))
    stamp(img, t, 58.45, 60.2, "VACUUM MODE", PINK, y=720, size=140, rot=4)
    tag(img, t, 61.0, 63.4, "OFFENSIVE LINE: GONE", RED, (W / 2, 400))
    stamp(img, t, 74.3, 75.4, "IT'S GOOD!", GREEN2, y=720, size=140)
    stamp(img, t, 79.7, 81.8, "SAFETY", RED, y=700, size=190)
    if 82.0 <= t < 86.0:
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        p = pop(t, 82.05, 0.35)
        rrect(d, (120, 230, 960, 470), 30, (10, 12, 26, int(235 * p)))
        d.text((W / 2, 285), "FINAL", font=F(46), fill=(190, 195, 215, int(255 * p)), anchor="mm")
        d.text((W / 2, 385), "GARY 2  -  COWBOYS 0", font=F(int(70 * (0.6 + 0.4 * p))), fill=(255, 255, 255, int(255 * p)), anchor="mm")
        img.alpha_composite(layer)


def frame(T):
    t = E.new_to_old(T)
    img = base_frame(t, T).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev_{float(x):05.1f}.jpg", quality=85)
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
