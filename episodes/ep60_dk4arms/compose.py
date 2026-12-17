import math
"""Ep60 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
OV.CAP["start"] = LS["01_scouts"] - 0.1; OV.CAP["y"] = 1400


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
    end = LS["01_scouts"] - 0.1
    if t >= end:
        return
    a = fade(t, -1, end, 0.25)
    L_, d = layer()
    rows = [("WHAT IF", WHITE, 0.1, 92), ("DK METCALF HAD", WHITE, Wt("00_hook", "dk"), 96), ("FOUR ARMS?", GOLD_, Wt("00_hook", "four"), 140)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 300 + i * 135), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    if a < 1:
        L_.putalpha(L_.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L_)


def tracker(img, t):
    """running stat bug: hands / catches / drops"""
    if t < LS["02_drop"] - 0.1 or t >= LS["07_kid"] - 0.1:
        return
    drops = 0
    for w_t, v in ((Wt("02_drop", "drops"), 1), (Wt("03_two", "drops"), 3)):
        if t >= w_t:
            drops = v
    catches = "0"
    if t >= Wt("04_hotdog", "one"):
        catches = "1*"
    if t >= Wt("05_catches", "penalty"):
        catches = "2*"
    if t >= Wt("05_catches", "seagull"):
        catches = "3*"
    if t >= Wt("05_catches", "letter"):
        catches = "4*"
    L_, d = layer()
    x0, x1, y0, y1 = W / 2 - 390, W / 2 + 390, 90, 200
    d.rounded_rectangle((x0, y0, x1, y1), 30, fill=(12, 12, 16, 230), outline=(255, 255, 255, 255), width=5)
    cols = [("HANDS", "4", GOLD_), ("CATCHES", catches, GRN_), ("DROPS", str(drops), RED_)]
    cw = (x1 - x0) / 3
    for i, (lab, val, col) in enumerate(cols):
        cx = x0 + cw * (i + 0.5)
        d.text((cx, y0 + 34), lab, font=F(30), fill=SIL, anchor="mm")
        d.text((cx, y0 + 80), val, font=F(56), fill=col, anchor="mm")
    if t >= Wt("04_hotdog", "one"):
        d.text((W / 2, y1 + 30), "*NOT FOOTBALLS", font=F(30), fill=WHITE, anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0))
    img.alpha_composite(L_)


def overlays(img, t):
    title(img, t)
    tracker(img, t)
    ts, tf, tu = Wt("01_scouts", "scouts"), Wt("01_scouts", "four"), Wt("01_scouts", "unguardable")
    card(img, t, ts - 0.05, LS["02_drop"] - 0.15, "SCOUTING REPORT", BLK_,
         [(ts, "ARMS", "4"), (tf, "HANDS", "4"), (tu, "GRADE", "A++")])
    stamp(img, t, Wt("00_hook", "bolt"), Wt("00_hook", "now") - 0.05, "+2 ARMS", GOLD_, y=1120, size=150, rot=-4)
    stamp(img, t, Wt("02_drop", "drops"), Wt("02_drop", "four", 1) - 0.05, "DROPPED", RED_, y=640, size=170, rot=4)
    stamp(img, t, Wt("03_two", "drops"), LS["04_hotdog"] - 0.15, "DROPPED x2", RED_, y=640, size=150, rot=-4)
    stamp(img, t, Wt("04_hotdog", "perfect"), Wt("04_hotdog", "eats") - 0.05, "CAUGHT", GRN_, y=640, size=170, rot=4)
    stamp(img, t, Wt("05_catches", "penalty"), Wt("05_catches", "seagull") - 0.05, "FLAG: CAUGHT", GOLD_, y=640, size=120, rot=-4)
    stamp(img, t, Wt("05_catches", "seagull"), Wt("05_catches", "and") - 0.05, "SEAGULL: CAUGHT", WHITE, y=640, size=110, rot=4)
    stamp(img, t, Wt("05_catches", "fine"), LS["06_fight"] - 0.15, "FINED $$$", RED_, y=640, size=150, rot=-4)
    stamp(img, t, Wt("06_fight", "mascot"), Wt("06_fight", "folds") - 0.05, "MASCOT: KO", RED_, y=640, size=150, rot=4)
    stamp(img, t, Wt("06_fight", "half"), LS["07_kid"] - 0.15, "FOLDED", GOLD_, y=640, size=170, rot=-4)
    stamp(img, t, Wt("07_kid", "ass"), Wt("07_kid", "help") - 0.05, "LOST TO A KID", RED_, y=640, size=130, rot=4)
    stamp(img, t, Wt("07_kid", "help"), Wt("07_kid", "high") - 0.05, "BETRAYED", RED_, y=640, size=160, rot=-4)
    stamp(img, t, Wt("07_kid", "high"), DUR, "HIGH FIVE", GOLD_, y=640, size=170, rot=4)

def frame(T):
    t = E.new_to_old(T)
    img = base_frame(t, T).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev60_{float(x):05.1f}.jpg", quality=85)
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
