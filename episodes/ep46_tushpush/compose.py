"""Ep46 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
import json, os, subprocess, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from overlays import *
import overlays as OV
from PIL import ImageEnhance

BASE = os.path.dirname(os.path.abspath(__file__))
FR = os.environ.get("FRAMES", f"{BASE}/frames")
TM = json.load(open(f"{BASE}/timing.json"))
WJ = json.load(open(f"{BASE}/words.json"))
LS = {ln["id"]: ln["start"] for ln in TM}


def Wt(lid, word, nth=0):
    hits = [s for s, e, w in WJ.get(lid, []) if word.lower() in w.lower()]
    return LS[lid] + hits[min(nth, len(hits) - 1)] if hits else LS[lid]


DUR = TM[-1]["end"] + 0.6
from edl import EDL
E = EDL(BASE, DUR)
SHOTS = [(n, a_) for n, a_, b_ in json.load(open(f"{BASE}/shots.json"))]
SHOUT = ("_nothing_",)
OV.CAP["start"] = 2.6; OV.CAP["y"] = 1400


def word_chunks(max_words=2):
    """captions from the real word timestamps; the FUCKING BRILLIANT shouts are left to the stamp"""
    words = []
    for ln in TM:
        if ln["id"].endswith(SHOUT):
            continue
        for s, e, w in WJ[ln["id"]]:
            s, e = ln["start"] + s, ln["start"] + e
            words.append(dict(w=w.lstrip("-"), s=s, e=e, line=ln["id"]))
    chunks, cur = [], []
    for wd in words:
        if cur and (cur[-1]["line"] != wd["line"] or len(cur) == max_words or cur[-1]["w"][-1] in ".?!,"):
            chunks.append(cur); cur = []
        cur.append(wd)
    chunks.append(cur)
    for i, c in enumerate(chunks):
        c_end = chunks[i + 1][0]["s"] if i + 1 < len(chunks) else c[-1]["e"] + 0.6
        for wd in c:
            wd["chunk_end"] = min(c_end, c[-1]["e"] + 0.45)
    return chunks


CHUNKS = word_chunks()
GOLDY = (250, 200, 40); XRED = (215, 30, 40); DARK = (10, 12, 26); GRN = (40, 190, 80); WHITE_ = (245, 245, 245); PINK = (240, 90, 160)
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
    while i > 0 and not os.path.exists(f"{d}/{i:04d}.{ext}"):
        i -= 1
    return pixelate(load(f"{d}/{i:04d}.{ext}"))


PIX_W, PIX_COLORS = int(os.environ.get("PIX_W", "0")), int(os.environ.get("PIX_COLORS", "64"))


def pixelate(im):
    """retro pixel-art look: punch the colours, shrink to ~160 px wide, snap to a 64-colour palette, blow back up with
    hard pixel edges"""
    if not PIX_W:
        return ImageEnhance.Color(ImageEnhance.Contrast(im.resize((W, H), Image.LANCZOS)).enhance(1.12)).enhance(1.35)
    im = ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.15)).enhance(1.35)
    sm = im.resize((PIX_W, int(PIX_W * 16 / 9)), Image.BOX)
    sm = sm.quantize(colors=PIX_COLORS, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    return sm.resize((W, H), Image.NEAREST)


def layer():
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); return L, ImageDraw.Draw(L)


def clamp(u):
    return max(0.0, min(1.0, u))


def title(img, t):
    end = Wt("00_hook", "fourth") - 0.1
    if t >= end:
        return
    a = fade(t, -1, end, 0.25)
    L_, d = layer()
    rows = [("WHAT IF", WHITE, 0.1, 96), ("THE TUSH PUSH", (120, 230, 200), Wt("00_hook", "tush"), 100),
            ("NEVER STOPPED?", WHITE, Wt("00_hook", "never"), 96)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 320 + i * 130), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    if a < 1:
        L_.putalpha(L_.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L_)


def pushed(t):
    """how far the pile has gone, as the HUD shows it"""
    if t < Wt("01_snap", "touchdown"):
        return "4 INCHES" if t > Wt("00_hook", "push", 1) else "0 INCHES"
    if t < LS["02_stadium"]:
        return "1 YARD"
    if t < Wt("02_stadium", "wall"):
        return "11 YARDS"
    if t < LS["03_street"] - 0.12:
        return "18 YARDS"
    if t < LS["04_ocean"] - 0.12:
        u = clamp((t - LS["03_street"]) / (LS["04_ocean"] - LS["03_street"]))
        return f"{1 + u * 4:.1f} MILES"
    if t < Wt("04_ocean", "underwater") - 0.25:
        return "92 MILES"
    if t < LS["05_portugal"] - 0.12:
        u = clamp((t - Wt("04_ocean", "underwater")) / (LS["05_portugal"] - Wt("04_ocean", "underwater")))
        return f"{int(92 + u * 3000):,} MILES"
    if t < Wt("06_goose", "so") + 0.3:
        return "3,412 MILES"
    return "3,412 MI + 10 YDS"


def hud(img, t):
    if t < Wt("00_hook", "fourth") - 0.1:
        return
    v = pushed(t)
    t0 = t
    while t0 > 0 and pushed(t0 - 1 / 24) == v:
        t0 -= 1 / 24
        if t - t0 > 0.6:
            break
    p = pop(t, t0, 0.25) if t - t0 < 0.6 else 1.0
    L_, d = layer()
    d.rounded_rectangle((W / 2 - 300, 96, W / 2 + 300, 290), 34, fill=(0, 40, 44, 215), outline=(200, 205, 210, 255), width=6)
    d.text((W / 2, 138), "TUSH PUSH DISTANCE", font=F(42), fill=(140, 235, 210), anchor="mm")
    sz = int((84 if len(v) < 13 else 66) * (0.8 + 0.2 * p))
    d.text((W / 2, 218), v, font=F(sz), fill=WHITE, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
    img.alpha_composite(L_)


def underwater(img, t):
    a, b = Wt("04_ocean", "underwater") - 0.25, LS["05_portugal"] - 0.12
    if not (a <= t < b):
        return
    L_ = Image.new("RGBA", (W, H), (20, 90, 160, 70))
    img.alpha_composite(L_)


TEAL = (0, 125, 110)


def overlays(img, t):
    underwater(img, t)
    title(img, t)
    hud(img, t)
    stamp(img, t, Wt("00_hook", "fourth"), Wt("00_hook", "push", 1) - 0.1, "4TH & INCHES", GOLDY, y=640, size=140, rot=-4)
    for k in (1, 2, 3):
        tp = Wt("00_hook", "push", k)
        stamp(img, t, tp, tp + 0.6, "PUSH!", TEAL, y=640, size=130 + 30 * k, rot=(-6, 5, -3)[k - 1])
    stamp(img, t, Wt("01_snap", "touchdown"), Wt("01_snap", "but") - 0.1, "TOUCHDOWN", GRN, y=640, size=150, rot=4)
    stamp(img, t, Wt("02_stadium", "security", 1), LS["03_street"] - 0.15, "SECURITY JOINED", GOLDY, y=640, size=110, rot=-4)
    stamp(img, t, Wt("03_street", "grabs") + 0.15, LS["04_ocean"] - 0.15, "HOAGIE ACQUIRED", GOLDY, y=640, size=110, rot=4)
    stamp(img, t, Wt("04_ocean", "shark", 1), LS["05_portugal"] - 0.15, "SHARK JOINED", (70, 95, 130), y=640, size=120, rot=-4)
    stamp(img, t, Wt("05_portugal", "pile"), LS["06_goose"] - 0.15, "TEAM PORTUGAL JOINED", XRED, y=640, size=96, rot=4)
    stamp(img, t, Wt("06_goose", "holding"), Wt("06_goose", "so") - 0.1, "HOLDING -10", (250, 220, 40), y=640, size=140, rot=-4)
    stamp(img, t, Wt("06_goose", "spain"), DUR, "WELCOME TO SPAIN", XRED, y=640, size=110, rot=4)


def frame(T):
    t = E.new_to_old(T)
    img = base_frame(t, T).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev46_{float(x):05.1f}.jpg", quality=85)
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
