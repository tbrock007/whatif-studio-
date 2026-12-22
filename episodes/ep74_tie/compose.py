import math
"""Ep74 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
LE = {ln["id"]: ln["end"] for ln in TM}


def Wt(lid, word, nth=0):
    hits = [s for s, e, w in WJ.get(lid, []) if w.lower().strip(".,!?'\"") == word.lower()]
    return LS[lid] + hits[min(nth, len(hits) - 1)] if hits else LS[lid]


DUR = TM[-1]["end"] + 0.6
from edl import EDL
E = EDL(BASE, DUR)
SHOTS = [(n, a_) for n, a_, b_ in json.load(open(f"{BASE}/shots.json"))]
SHOUT = ("_nothing_",)
OV.CAP["start"] = LS["01_ot"] - 0.1; OV.CAP["y"] = 1400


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


GOLD_ = (245, 190, 40); RED_ = (225, 40, 40); BLK_ = (14, 14, 16); SIL = (190, 195, 205); GRN_ = (60, 200, 90)

def title(img, t):
    end = LS["01_ot"] - 0.1
    if t >= end:
        return
    a = fade(t, -1, end, 0.25)
    L_, d = layer()
    rows = [("WHAT IF", WHITE, 0.1, 92), ("STEELERS VS RAVENS", GOLD_, Wt("00_hook", "steelers"), 80), ("HAD TO PLAY", WHITE, Wt("00_hook", "keep"), 70),
            ("UNTIL SOMEBODY WON?", WHITE, Wt("00_hook", "somebody"), 74)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 280 + i * 115), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    if a < 1:
        L_.putalpha(L_.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L_)


def clock(t):
    if t < LS["02_day9"] - 0.1:
        return "OT  %d:%02d" % (14 - int(t - LS["01_ot"]), 59 - int((t * 17) % 60))
    if t < LS["04_kid"] - 0.1:
        return "OT  DAY 9"
    if t < LS["06_year40"] - 0.1:
        return "OT  MONTH 6"
    return "OT  YEAR 40"


def scorebug(img, t):
    if t < LS["01_ot"] - 0.1:
        return
    L_, d = layer()
    x0, x1, y0, y1 = W / 2 - 400, W / 2 + 400, 90, 210
    d.rounded_rectangle((x0, y0, x1, y1), 30, fill=(12, 12, 16, 235), outline=(255, 255, 255, 255), width=5)
    d.text((x0 + 130, y0 + 38), "PIT", font=F(32), fill=(250, 190, 30), anchor="mm")
    d.text((x0 + 130, y0 + 86), "13", font=F(64), fill=WHITE, anchor="mm")
    d.text((W / 2, y0 + 60), clock(t), font=F(36), fill=GOLD_, anchor="mm")
    d.text((x1 - 130, y0 + 38), "BAL", font=F(32), fill=(170, 120, 255), anchor="mm")
    d.text((x1 - 130, y0 + 86), "13", font=F(64), fill=WHITE, anchor="mm")
    img.alpha_composite(L_)


def daycard(img, t):
    for lid, txt in (("02_day9", "DAY 9"), ("04_kid", "MONTH 6"), ("06_year40", "YEAR 40")):
        t0 = LS[lid]
        if t0 - 0.05 <= t < t0 + 1.2:
            L_, d = layer()
            p = pop(t, t0, 0.25)
            d.text((W / 2, 330), txt, font=F(int(120 * (0.4 + 0.6 * p))), fill=WHITE, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
            img.alpha_composite(L_)


def still_watching(img, t):
    t0 = Wt("03_netflix", "are")
    if not (t0 - 0.05 <= t < LS["04_kid"] - 0.15):
        return
    dim = Image.new("RGBA", img.size, (0, 0, 0, 140)); img.alpha_composite(dim)
    L_, d = layer()
    p = pop(t, t0, 0.25)
    cy = 820
    bw, bh = int(420 * (0.5 + 0.5 * p)), int(250 * (0.5 + 0.5 * p))
    d.rounded_rectangle((W / 2 - bw, cy - bh, W / 2 + bw, cy + bh), 24, fill=(22, 22, 24, 250))
    d.text((W / 2, cy - 140), "Are you still watching?", font=F(52), fill=WHITE, anchor="mm")
    d.text((W / 2, cy - 72), "PIT vs BAL: Overtime (Day 9)", font=F(30), fill=(170, 170, 170), anchor="mm")
    d.rounded_rectangle((W / 2 - 300, cy - 10, W / 2 + 300, cy + 70), 10, fill=(229, 9, 20, 255))
    d.text((W / 2, cy + 30), "Continue Watching", font=F(38), fill=WHITE, anchor="mm")
    d.rounded_rectangle((W / 2 - 300, cy + 100, W / 2 + 300, cy + 180), 10, outline=(150, 150, 150, 255), width=4)
    d.text((W / 2, cy + 140), "Back", font=F(38), fill=WHITE, anchor="mm")
    if t > Wt("03_netflix", "nobody"):
        d.text((W / 2, cy + 260), "0 viewers", font=F(44), fill=(229, 9, 20), anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
    img.alpha_composite(L_)


def tint(img, t):
    if LS["02_day9"] - 0.12 <= t < Wt("02_day9", "kicker") - 0.1:
        img.alpha_composite(Image.new("RGBA", img.size, (10, 20, 60, 120)))
    if LS["05_cancel"] - 0.12 <= t < LS["06_year40"] - 0.12:
        k = min(1.0, max(0.0, (t - Wt("05_cancel", "dark")) / 0.3))
        img.alpha_composite(Image.new("RGBA", img.size, (0, 0, 0, int(40 + 175 * k))))


def overlays(img, t):
    tint(img, t)
    title(img, t)
    scorebug(img, t)
    daycard(img, t)
    still_watching(img, t)
    stamp(img, t, Wt("01_ot", "nobody"), LS["02_day9"] - 0.15, "NOBODY SCORES", RED_, y=640, size=120, rot=-4)
    stamp(img, t, Wt("02_day9", "shitting"), LS["03_netflix"] - 0.15, "OCCUPIED", RED_, y=640, size=150, rot=4)
    stamp(img, t, Wt("04_kid", "thirteen"), LS["05_cancel"] - 0.15, "IT'S A BOY", GOLD_, y=640, size=140, rot=-4)
    stamp(img, t, Wt("05_cancel", "cancels"), Wt("05_cancel", "dark") - 0.05, "CANCELED", RED_, y=640, size=170, rot=4)
    stamp(img, t, LS["07_block"], LS["08_end"] - 0.1, "BLOCKED", RED_, y=640, size=210, rot=-6)
    stamp(img, t, Wt("08_end", "thirteen"), DUR, "13-13", GOLD_, y=640, size=230, rot=4)


def frame(T):
    t = E.new_to_old(T)
    img = base_frame(t, T).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev73_{float(x):05.1f}.jpg", quality=85)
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
