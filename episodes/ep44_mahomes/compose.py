"""Ep44 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
    end = Wt("00_hook", "if", 1)
    if t >= end:
        return
    a = fade(t, -1, end, 0.25)
    L_, d = layer()
    rows = [("WHAT IF", WHITE, 0.1, 96), ("MAHOMES' VOICE", (250, 205, 40), Wt("00_hook", "patrick"), 92),
            ("HELD THE UNIVERSE", WHITE, Wt("00_hook", "holding"), 80), ("TOGETHER?", (235, 60, 60), Wt("00_hook", "together"), 96)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 300 + i * 125), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    if a < 1:
        L_.putalpha(L_.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L_)


import random as _rr
import math
TAU = 2 * math.pi


def glitch(img, t, k):
    """RGB split, torn horizontal slices and dead pixel blocks; k = 0..1"""
    if k <= 0:
        return img
    R = _rr.Random(int(t * 24))
    rgb = img.convert("RGB"); r, g, b = rgb.split()
    off = int(8 + 40 * k)
    r = r.transform(r.size, Image.AFFINE, (1, 0, off * R.choice((-1, 1)), 0, 1, 0)); b = b.transform(b.size, Image.AFFINE, (1, 0, -off, 0, 1, 0))
    out = Image.merge("RGB", (r, g, b))
    for _ in range(int(3 + 14 * k)):
        y0 = R.randrange(0, H - 40); hh = R.randrange(8, int(30 + 140 * k)); dx = R.randrange(-int(200 * k) - 10, int(200 * k) + 10)
        strip = out.crop((0, y0, W, min(H, y0 + hh))); out.paste(strip, (dx, y0))
    d = ImageDraw.Draw(out)
    for _ in range(int(6 * k)):
        x0, y0 = R.randrange(0, W), R.randrange(0, H)
        d.rectangle((x0, y0, x0 + R.randrange(20, 160), y0 + R.randrange(10, 60)), fill=R.choice([(255, 0, 255), (0, 255, 255), (0, 0, 0), (255, 255, 255)]))
    return out.convert("RGBA")


def loading(img, t, t0):
    """the sky becomes a loading screen"""
    a = min(1.0, (t - t0) / 0.25)
    L_, d = layer()
    d.rectangle((0, 0, W, int(H * 0.47)), fill=(18, 18, 22, int(255 * a)))
    cx, cy = W // 2, int(H * 0.2)
    for k in range(12):
        ang = (k / 12) * TAU + t * 6
        al = int(255 * a * (0.25 + 0.75 * ((k + int(t * 12)) % 12) / 11))
        x, y = cx + math.cos(ang) * 90, cy + math.sin(ang) * 90
        d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(255, 255, 255, al))
    d.text((cx, cy + 190), "LOADING REALITY...", font=F(64), fill=(255, 255, 255, int(255 * a)), anchor="mm")
    pr = min(0.97, 0.12 + (t - t0) * 0.08)
    d.rectangle((140, cy + 260, W - 140, cy + 290), outline=(255, 255, 255, int(255 * a)), width=4)
    d.rectangle((146, cy + 266, 146 + int((W - 292) * pr), cy + 284), fill=(250, 205, 40, int(255 * a)))
    img.alpha_composite(L_)


def error_box(img, t, t0):
    p = pop(t, t0, 0.2)
    if p <= 0:
        return
    L_, d = layer()
    w, h = int(860 * (0.6 + 0.4 * p)), int(330 * (0.6 + 0.4 * p)); x0, y0 = W // 2 - w // 2, int(H * 0.36) - h // 2
    d.rectangle((x0, y0, x0 + w, y0 + h), fill=(236, 236, 236), outline=(40, 40, 40), width=4)
    d.rectangle((x0, y0, x0 + w, y0 + 64), fill=(30, 80, 200))
    d.text((x0 + 24, y0 + 32), "reality.exe", font=F(40), fill=(255, 255, 255), anchor="lm")
    d.text((x0 + w - 40, y0 + 32), "X", font=F(40), fill=(255, 255, 255), anchor="mm")
    d.text((W // 2, y0 + 150), "has stopped responding", font=F(52), fill=(20, 20, 20), anchor="mm")
    d.rectangle((W // 2 - 110, y0 + h - 100, W // 2 + 110, y0 + h - 36), fill=(210, 210, 210), outline=(60, 60, 60), width=3)
    d.text((W // 2, y0 + h - 68), "OK", font=F(40), fill=(20, 20, 20), anchor="mm")
    img.alpha_composite(L_)


GOLDY2 = (250, 205, 40)


def glitch_k(t):
    k = 0.0
    if Wt("00_hook", "reality") <= t < LS["01_pm"] - 0.12:
        k = 0.9
    if Wt("02_glitch", "breath") + 0.35 <= t < LS["03_hire"] - 0.12:
        k = max(k, 0.45 + 0.35 * ((t * 3) % 1 < 0.3))
    if Wt("06_bye", "nap") + 0.2 <= t < LS["07_grav"] - 0.12:
        k = max(k, 0.9)
    if LS["07_grav"] - 0.12 <= t < LS["08_pm3"] - 0.12:
        k = max(k, 0.18 + 0.5 * ((t * 2.3) % 1 < 0.12))
    if LS["08_pm3"] - 0.12 <= t < Wt("08_pm3", "up") + 0.2:
        k = max(k, 0.8)
    return k


def overlays(img, t):
    title(img, t)
    stamp(img, t, Wt("03_hire", "twenty"), LS["04_pm2"] - 0.15, "24/7", GOLDY2, y=640, size=190, rot=-5)
    stamp(img, t, Wt("06_bye", "bye"), Wt("06_bye", "guy") - 0.15, "BYE WEEK", XRED, y=640, size=150, rot=4)
    stamp(img, t, Wt("07_grav", "gravity"), Wt("07_grav", "cows") - 0.1, "GRAVITY: OFF", XRED, y=640, size=130, rot=-4)
    stamp(img, t, Wt("09_end", "ever", 2), DUR, "NEVER STOPS", GOLDY2, y=640, size=140, rot=4)


def frame(T):
    t = E.new_to_old(T)
    img = base_frame(t, T).convert("RGBA")
    if Wt("02_glitch", "flips") - 0.05 <= t < Wt("02_glitch", "travis") - 0.15:
        img = img.transpose(Image.FLIP_TOP_BOTTOM)                        # the stadium flips inside out
    if Wt("02_glitch", "sky") - 0.1 <= t < Wt("02_glitch", "flips") - 0.05:
        loading(img, t, Wt("02_glitch", "sky") - 0.1)
    img = glitch(img, t, glitch_k(t))
    if Wt("00_hook", "reality") <= t < LS["01_pm"] - 0.12:
        error_box(img, t, Wt("00_hook", "reality"))
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev44_{float(x):05.1f}.jpg", quality=85)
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
