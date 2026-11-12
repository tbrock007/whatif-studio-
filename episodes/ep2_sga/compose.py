"""Ep2 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from overlays import *
import overlays as OV

BASE = os.path.dirname(os.path.abspath(__file__))
FR = os.environ.get("FRAMES", f"{BASE}/frames")
TM = json.load(open(f"{BASE}/timing.json"))
DUR = TM[-1]["end"] + 0.35
SHOTS = [("s01_hook", 0.0), ("s02_reveal", 2.9), ("s03_standoff", 9.2), ("s04_setup", 11.2), ("s05_try1", 20.2),
         ("s06_try2", 29.2), ("s07_try3", 38.2), ("s08_stare", 48.8), ("s09_call", 57.0), ("s10_ft", 61.1), ("s11_end", 66.4)]
OV.CAP["start"] = 5.7
CHUNKS = caption_chunks(TM)
THUNDER = (0, 110, 200); GREY = (90, 95, 110); GREEN = (40, 140, 70)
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
    if t >= 5.75:
        return
    a = fade(t, -1, 5.75, 0.25)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    lines = [("COULD SGA", THUNDER, 0.1, 104), ("DRAW A FOUL", WHITE, 0.9, 96), ("FROM A", WHITE, 2.9, 80), ("MANNEQUIN?", GOLD, 3.3, 118)]
    for i, (txt, col, t0, sz) in enumerate(lines):
        p = pop(t, t0, 0.3)
        if p <= 0:
            continue
        d.text((W / 2, 290 + i * 128), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    if a < 1:
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(layer)


def try_no(t):
    return 1 if t < 29.2 else 2 if t < 38.2 else 3 if t < 48.8 else 4


def hud(img, t):
    if not (20.2 <= t < 66.4):
        return
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    sl = (1 - pop(t, 20.2, 0.35)) * -80
    y = 120 + sl
    rrect(d, (70, y, 1010, y + 150), 26, (10, 12, 26, 230))
    rrect(d, (70, y, 520, y + 150), 26, THUNDER + (255,))
    d.rectangle((480, y, 520, y + 150), fill=THUNDER + (255,))
    d.text((110, y + 48), "SGA", font=F(46), fill=WHITE, anchor="lm")
    d.text((110, y + 108), "FOULS DRAWN", font=F(28, False), fill=(210, 230, 255), anchor="lm")
    f = 1 if t >= 57.95 else 0
    pp = 1 + 0.7 * (1 - min(1, (t - 57.95) / 0.4)) if 57.95 <= t < 58.35 else 1
    d.text((470, y + 78), str(f), font=F(int(100 * pp)), fill=GOLD if f else WHITE, anchor="rm")
    n = try_no(t)
    d.text((560, y + 46), "ATTEMPT" if n < 4 else "STRATEGY", font=F(34, False), fill=(180, 185, 210), anchor="lm")
    starts = {1: 20.2, 2: 29.2, 3: 38.2, 4: 48.8}
    bump = 1.25 if t - starts[n] < 0.3 else 1
    d.text((560, y + 102), f"#{n}" if n < 4 else "THE STARE", font=F(int((62 if n < 4 else 50) * bump)), fill=GOLD, anchor="lm")
    img.alpha_composite(layer)


def overlays(img, t):
    title(img, t)
    card(img, t, 5.75, 11.05, "THE OPPONENT", GREY,
         [(5.8, "Arms", "0"), (6.35, "Lateral quickness", "None"), (7.8, "Vertical", '0"')], y=170)
    card(img, t, 11.9, 20.1, "THE RULES", GREEN,
         [(12.3, "Mannequin", "x1"), (13.3, "Referee", "x1"), (14.7, "Whistle", "Real NBA"), (16.0, "Attempts", "Unlimited"),
          (18.4, "Needs", "1 foul call")], y=170)
    hud(img, t)
    tag(img, t, 24.4, 26.0, "BOUNCED OFF", RED, (W / 2, 420))
    stamp(img, t, 26.1, 27.6, "NO CALL", RED, y=700, size=150)
    tag(img, t, 36.2, 38.1, "REACTION TIME: NEVER", GREY, (W / 2, 420))
    tag(img, t, 44.9, 46.3, "SLID 24 FEET", RED, (W / 2, 420))
    tag(img, t, 51.6, 53.0, "0:05", GREY, (W / 2, 430), size=70)
    tag(img, t, 53.0, 54.4, "0:08", GREY, (W / 2, 430), size=70)
    tag(img, t, 54.4, 56.9, "0:10", RED, (W / 2, 430), size=70)
    stamp(img, t, 57.95, 58.8, "FOUL!", RED, y=700, size=170)
    stamp(img, t, 59.9, 61.1, "AND ONE!", ORANGE, y=700, size=160, rot=6)
    stamp(img, t, 62.6, 63.7, "SPLASH", THUNDER, y=650, size=160)
    card(img, t, 66.6, DUR, "FINAL STAT LINE", THUNDER,
         [(67.8, "Fouls drawn", "1"), (69.7, "Times mannequin moved", "0"), (72.4, "MVPs", "2")], y=170)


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
