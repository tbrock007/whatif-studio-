"""Ep35 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
SHOTS = [(n, B[k] if k else 0.0) for n, k in (("s01_intro", None), ("s02_gary", "s02"), ("s03_gran", "s03"), ("s04_flip", "s04"), ("s05_heli", "s05"), ("s06_podium", "s06"))]
SHOUT = ("_hfs", "_s")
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
    if t >= 2.6:
        return
    a = fade(t, -1, 2.6, 0.25)
    L, d = layer()
    rows = [("WHAT IF", WHITE, 0.1, 80), ("TABLE SMASHING", GOLDY, 0.5, 104), ("WAS AN OLYMPIC SPORT?", (235, 60, 50), 1.0, 76)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 330 + i * 130), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    if a < 1:
        L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L)


TOP = 0.76
TZ = [2.4 + 0.9 * k for k in range(40)]


def body_z(t):
    j, tt, sp = B["hjump"], B["htable"], B["hsplash"]
    if t < tt:
        return 99.0
    if t < sp:
        return TZ[-1] + (0.45 - TZ[-1]) * (t - tt) / (sp - tt)
    return 0.0


def counter(img, t):
    if not (B["htable"] - 0.4 <= t < B["s06"]):
        return
    n = sum(1 for z in TZ if body_z(t) <= z + 0.1)
    L, d = layer()
    rrect(d, (W / 2 - 260, 170, W / 2 + 260, 330), 26, DARK + (225,))
    d.text((W / 2, 205), "TABLES BROKEN", font=F(34), fill=(200, 200, 210), anchor="mm")
    d.text((W / 2, 275), f"{n}/40", font=F(96), fill=XRED if n >= 40 else GOLDY, anchor="mm")
    img.alpha_composite(L)


def scorebar(img, t, t0, t1, name, score, col):
    if not (t0 <= t < t1):
        return
    L, d = layer()
    p = pop(t, t0, 0.25)
    rrect(d, (60, 170, W - 60, 320), 26, DARK + (225,))
    d.text((W / 2, 210), name, font=F(38), fill=(200, 200, 210), anchor="mm")
    d.text((W / 2, 272), score, font=F(int(84 * (0.5 + 0.5 * p))), fill=col, anchor="mm")
    img.alpha_composite(L)


def overlays(img, t):
    title(img, t)
    stamp(img, t, B["slowmo"], B["whole"], "SLOW MO", XRED, y=640, size=170, rot=-5)
    stamp(img, t, B["ghit"] + 0.05, B["ghit"] + 1.1, "CLEAN BREAK", XRED, y=640, size=140, rot=5)
    scorebar(img, t, B["gscore"], B["s03"], "GARY, ORCHARD PARK", "7.0", GOLDY)
    stamp(img, t, B["mhit"] + 0.05, B["mhit"] + 1.0, "HOLY SHIT", XRED, y=640, size=170, rot=-6)
    scorebar(img, t, B["m3"], B["s04"], "GRANDMA", "PERFECT 10", GRN)
    stamp(img, t, B["fland"] + 1.3, B["fbounce"], "IT DIDN'T BREAK", XRED, y=640, size=92, rot=4)
    scorebar(img, t, B["fscore"], B["s05"], "ROOF GUY", "0.0", XRED)
    counter(img, t)
    stamp(img, t, B["hsplash"], B["s06"], "SPLASH", XRED, y=640, size=170, rot=-5)
    stamp(img, t, B["s06"] + 0.1, B["crying"], "GOLD", GOLDY if False else XRED, y=640, size=200, rot=5)


def frame(T):
    t = E.new_to_old(T)
    img = base_frame(t, T).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev35_{float(x):05.1f}.jpg", quality=85)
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
