"""Ep9 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
SHOTS = [("s01_hook", 0.0), ("s02_tip", B["s02"]), ("s03_dunk", B["s03"]), ("s04_ankles", B["s04"]), ("s05_goose", B["s05"]), ("s06_end", B["s06"])]
OV.CAP["start"] = 3.0
CHUNKS = caption_chunks(TM)
SPUR = (30, 30, 34); SILV = (190, 192, 198); KID = (240, 110, 160); GREY = (90, 95, 110)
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
    rows = [("WEMBY", SILV, 0.1, 130), ("vs", GOLD, 0.6, 70), ("100", WHITE, 1.0, 150), ("TODDLERS", KID, 1.4, 110)]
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
    wem = "2" if t >= B["dunk"] + 0.3 else "0"
    rrect(d, (60, y, 1020, y + 140), 24, (10, 12, 26, 235))
    rrect(d, (60, y, 330, y + 140), 24, SPUR + (255,)); d.rectangle((300, y, 330, y + 140), fill=SPUR + (255,))
    d.text((90, y + 45), "WEMBY", font=F(40), fill=SILV, anchor="lm"); d.text((310, y + 75), wem, font=F(92), fill=WHITE, anchor="rm")
    d.rectangle((330, y, 600, y + 140), fill=KID + (255,))
    d.text((350, y + 45), "TODDLERS", font=F(36), fill=WHITE, anchor="lm"); d.text((580, y + 75), "0", font=F(92), fill=WHITE, anchor="rm")
    st = [(B["s02"], "1ST QTR"), (B["s03"], "1ST QTR"), (B["s04"], "2ND QTR"), (B["fall"], "ANKLES: GONE"), (B["s05"], "TECHNICAL")]
    d.text((630, y + 45), [s for a_, s in st if t >= a_][-1], font=F(40), fill=GOLD, anchor="lm")
    d.text((630, y + 100), "SNACK TIME IN 4:00", font=F(26, False), fill=(190, 195, 215), anchor="lm")
    img.alpha_composite(L)


def climbers(img, t):
    """how many toddlers are currently on Wemby"""
    if not (B["climb"] <= t < B["s04"]):
        return
    n = min(30, int((t - B["climb"]) / 0.12) + 1)
    L, d = layer()
    p = pop(t, B["climb"], 0.3)
    rrect(d, (560, 300, 1020, 410), 22, (250, 210, 20, int(235 * p)))
    d.text((580, 355), "ON WEMBY", font=F(34), fill=(15, 15, 20), anchor="lm")
    d.text((1000, 355), str(n), font=F(64), fill=(15, 15, 20), anchor="rm")
    img.alpha_composite(L)


def replay(img, t, a, b):
    if a <= t < b and (t * 2) % 1 < 0.75:
        L, d = layer()
        rrect(d, (60, 1300, 330, 1380), 18, (200, 20, 35, 230))
        d.text((195, 1340), "REPLAY", font=F(44), fill=WHITE, anchor="mm")
        img.alpha_composite(L)


def overlays(img, t):
    title(img, t)
    hud(img, t)
    climbers(img, t)
    tag(img, t, B["tall_shot"] + 0.1, B["diapers"], "7 FT 4 IN", SILV, (W / 2, 470), size=70)
    tag(img, t, B["diapers"] + 0.1, B["tipoff"], "AVERAGE HEIGHT: 2 FT 9", KID, (W / 2, 470), size=56)
    tag(img, t, B["hold"] + 0.2, B["climb"], "REACH: ZERO TODDLERS", GREY, (W / 2, 470), size=56)
    stamp(img, t, B["dunk"] + 0.1, B["poster"] - 0.05, "SLAM", GOLD, y=760, size=180, rot=-6)
    replay(img, t, B["poster"], B["s04"])
    tag(img, t, B["poster"] + 0.2, B["s04"], "POSTERIZED: ONE (1) DAYCARE", KID, (W / 2, 470), size=52)
    stamp(img, t, B["cross"] - 0.05, B["cross"] + 1.0, "CROSSOVER", KID, y=760, size=120, rot=5)
    stamp(img, t, B["legs"] - 0.05, B["fall"] + 0.4, "NUTMEG", GOLD, y=760, size=150, rot=-6)
    stamp(img, t, B["fall"] + 0.5, B["s05"] - 0.2, "ANKLES BROKEN", RED, y=760, size=110, rot=4)
    tag(img, t, B["fall"] + 1.7, B["s05"], "AGE OF DEFENDER: 3", GREY, (W / 2, 470), size=56)
    tag(img, t, B["reveal"], B["tech"], "REF: THE GOOSE (AGAIN)", GREY, (W / 2, 470))
    if B["tech"] <= t < B["s06"]:            # the call
        L, d = layer()
        p = pop(t, B["tech"], 0.3)
        rrect(d, (90, 1450, 990, 1640), 26, (250, 210, 20, int(240 * p)))
        d.text((W / 2, 1505), "TECHNICAL FOUL", font=F(56), fill=(15, 15, 20, int(255 * p)), anchor="mm")
        d.text((W / 2, 1585), "#1, SPURS  ·  BEING TOO TALL", font=F(40, False), fill=(15, 15, 20, int(255 * p)), anchor="mm")
        img.alpha_composite(L)
    if t >= B["s06"]:
        L, d = layer()
        p = pop(t, B["s06"] + 0.1, 0.35)
        rrect(d, (120, 230, 960, 470), 30, (10, 12, 26, int(235 * p)))
        d.text((W / 2, 285), "FINAL", font=F(46), fill=(190, 195, 215, int(255 * p)), anchor="mm")
        d.text((W / 2, 385), "WEMBY 112  ·  TODDLERS 4", font=F(int(70 * (0.6 + 0.4 * p))), fill=WHITE + (int(255 * p),), anchor="mm")
        img.alpha_composite(L)
    tag(img, t, B["nap"] + 0.1, DUR, "NAP TIME", (120, 140, 200), (W / 2, 560), size=64)


def frame(T):
    t = E.new_to_old(T)
    img = base_frame(t, T).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev9_{float(x):05.1f}.jpg", quality=85)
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
