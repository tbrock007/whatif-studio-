"""Ep42 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
SHOTS = [("s00_hook", 0.0)] + [(n, LS[l] - 0.12) for n, l in (("s01_safety", "01_safety"), ("s02_door", "02_door"), ("s03_checkout", "03_checkout"), ("s04_beach", "04_beach"), ("s05_tornado", "05_tornado"), ("s06_goose", "06_goose"))]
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
    end = Wt("00_hook", "every")
    if t >= end:
        return
    a = fade(t, -1, end, 0.25)
    L, d = layer()
    rows = [("WHAT IF", WHITE, 0.1, 96), ("DERRICK HENRY", (110, 175, 245), Wt("00_hook", "derrick"), 92),
            ("HAD TO STIFF-ARM", WHITE, Wt("00_hook", "had"), 76), ("EVERYTHING?", (250, 205, 40), Wt("00_hook", "everything"), 96)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 300 + i * 125), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    if a < 1:
        L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L)


GOLDY2 = (250, 205, 40)


def overlays(img, t):
    title(img, t)
    for lid, w, nth in (("01_safety", "stiff", 0), ("02_door", "stiff", 0), ("03_checkout", "stiff", 0), ("04_beach", "stiff", 0),
                        ("05_tornado", "stiff", 0)):
        t0 = Wt(lid, w, nth)
        stamp(img, t, t0, t0 + 0.85, "STIFF ARM", XRED, y=640, size=150, rot=-5 if nth % 2 == 0 else 5)
    stamp(img, t, Wt("01_safety", "third"), Wt("01_safety", "eating") - 0.3, "3RD ROW", GOLDY2, y=640, size=160, rot=4)
    stamp(img, t, Wt("02_door", "since"), DUR, "SINCE TUESDAY", GOLDY2, y=640, size=120, rot=-4) if t < LS["03_checkout"] - 0.12 else None
    stamp(img, t, Wt("03_checkout", "unexpected"), Wt("03_checkout", "stiff") - 0.05, "UNEXPECTED ITEM", XRED, y=640, size=105, rot=3)
    stamp(img, t, Wt("03_checkout", "expected", 1), LS["04_beach"] - 0.15, "EXPECTED NOW", GRN, y=640, size=125, rot=-4)
    stamp(img, t, Wt("05_tornado", "category"), Wt("05_tornado", "coming"), "CAT 5", XRED, y=640, size=170, rot=5)
    stamp(img, t, Wt("06_goose", "unnecessary"), Wt("06_goose", "so") - 0.1, "15 YARDS", GOLDY2, y=640, size=150, rot=-4)
    stamp(img, t, Wt("06_goose", "stiff-arms", 1), DUR, "REVERSED", XRED, y=640, size=150, rot=5)


def frame(T):
    t = E.new_to_old(T)
    img = base_frame(t, T).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev42_{float(x):05.1f}.jpg", quality=85)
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
