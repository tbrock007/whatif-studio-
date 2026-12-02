"""Ep34 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
import json, os, subprocess, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from overlays import *
import overlays as OV
from PIL import ImageEnhance

BASE = os.path.dirname(os.path.abspath(__file__))
FR = os.environ.get("FRAMES", f"{BASE}/frames")
TM = json.load(open(f"{BASE}/timing.json"))
WJ = json.load(open(f"{BASE}/words.json"))
B = json.load(open(f"{BASE}/beats.json"))
DUR = TM[-1]["end"] + 0.6
from edl import EDL
E = EDL(BASE, DUR)
SHOTS = [(n, B[k] if k else 0.0) for n, k in (("s01_stands", None), ("s02_suit", "s02"), ("s03_route", "s03"), ("s04_hit", "s04"), ("s05_kiss", "s05"), ("s06_cart", "s06"))]
SHOUT = ("_hfs", "_s")
OV.CAP["start"] = 2.2; OV.CAP["y"] = 1400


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
    if t >= 2.2:
        return
    a = fade(t, -1, 2.2, 0.25)
    L, d = layer()
    rows = [("WHAT IF THE DAD WHO YELLS", WHITE, 0.1, 66), ('"I COULD\'VE CAUGHT THAT"', GOLDY, 0.6, 76), ("HAD TO PLAY?", (235, 60, 50), 1.1, 112)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 330 + i * 130), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    if a < 1:
        L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L)


def clock(img, t):
    """the 45 second slant: a game clock that runs way too long"""
    t0, t1 = B["snap"] + 0.4, B["ground"] + 1.6
    if not (t0 <= t < B["s04"]):
        return
    secs = min(45, int(45 * clamp((t - t0) / (t1 - t0))))
    L, d = layer()
    rrect(d, (W / 2 - 230, 170, W / 2 + 230, 330), 26, DARK + (225,))
    d.text((W / 2, 205), "ROUTE TIME", font=F(34), fill=(200, 200, 210), anchor="mm")
    d.text((W / 2, 275), f"0:{secs:02d}", font=F(96), fill=XRED if secs >= 30 else GOLDY, anchor="mm")
    img.alpha_composite(L)


def kisscam(img, t):
    if not (B["kiss"] <= t < B["dougsad"]):
        return
    L, d = layer()
    p = pop(t, B["kiss"], 0.25)
    for k in range(4):                                                   # pink frame
        m = 34 + k * 6
        d.rounded_rectangle((m, 120 + m, W - m, H - 380 - m), 40, outline=(255, 80, 150, 255 - 40 * k), width=6)
    d.text((W / 2, 230), "KISS CAM", font=F(int(110 * (0.5 + 0.5 * p))), fill=(255, 90, 160), anchor="mm", stroke_width=12, stroke_fill=(255, 255, 255))
    img.alpha_composite(L)


def endcard(img, t):
    t0 = B["record"] + 1.0
    if t < t0:
        return
    L, d = layer()
    p = pop(t, t0, 0.3)
    rrect(d, (50, 520, W - 50, 900), 34, DARK + (230,))
    d.text((W / 2, 610), "FOR THE RECORD", font=F(46), fill=(200, 200, 210), anchor="mm")
    d.text((W / 2, 700), "HE COULD NOT", font=F(int(96 * (0.5 + 0.5 * p))), fill=XRED, anchor="mm")
    d.text((W / 2, 800), "HAVE CAUGHT THAT", font=F(int(80 * (0.5 + 0.5 * p))), fill=GOLDY, anchor="mm")
    img.alpha_composite(L)


def overlays(img, t):
    title(img, t)
    stamp(img, t, B["beer"] - 0.1, B["cardio"] - 0.05, "BEER #6", XRED, y=640, size=150, rot=-5)
    stamp(img, t, B["cardio"], B["catch"] - 0.1, "CARDIO: 0", XRED, y=640, size=140, rot=5)
    stamp(img, t, B["suit"], B["s03"], "SUIT UP", XRED, y=640, size=170, rot=-5)
    clock(img, t)
    stamp(img, t, B["hit"] + 0.1, B["hit"] + 1.2, "HOLY SHIT", XRED, y=640, size=170, rot=6)
    stamp(img, t, B["td"], B["s05"], "HOT DOG TD", XRED, y=640, size=150, rot=-5)
    kisscam(img, t)
    endcard(img, t)


def frame(T):
    t = E.new_to_old(T)
    img = base_frame(t, T).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev34_{float(x):05.1f}.jpg", quality=85)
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
