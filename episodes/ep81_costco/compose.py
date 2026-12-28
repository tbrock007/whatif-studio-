import math
"""Ep81 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
TE = {ln["id"]: ln["end"] for ln in TM}
LE = {ln["id"]: ln["end"] for ln in TM}


def Wt(lid, word, nth=0):
    hits = [s for s, e, w in WJ.get(lid, []) if w.lower().strip(".,!?'\"") == word.lower()]
    return LS[lid] + hits[min(nth, len(hits) - 1)] if hits else LS[lid]


DUR = TM[-1]["end"] + 0.6
from edl import EDL
E = EDL(BASE, DUR)
SHOTS = [(n, a_) for n, a_, b_ in json.load(open(f"{BASE}/shots.json"))]
SHOUT = ("_s",)
OV.CAP["start"] = LS["01_presser"] - 0.1; OV.CAP["y"] = 1400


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
    if t >= LS["01_presser"] - 0.1:
        return
    L_, d = layer()
    rows = [("WHAT IF", WHITE, 0.1, 92), ("AN NFL GM TRADED", (245, 190, 40), Wt("00_hook", "nfl"), 80),
            ("HIS FRANCHISE QB", WHITE, Wt("00_hook", "franchise"), 80), ("FOR A WAREHOUSE", (230, 60, 60), Wt("00_hook", "for"), 84),
            ("CLUB MEMBERSHIP?", (230, 60, 60), Wt("00_hook", "membership"), 84)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 250 + i * 115), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    img.alpha_composite(L_)


SPK = {}
for row in json.load(open(os.path.join(BASE, "lines.json"))):
    if len(row) > 2:
        SPK[row[0]] = row[2]


def speaker(img, t):
    for lid, who in SPK.items():
        if LS[lid] - 0.05 <= t < TE[lid] + 0.1:
            tag(img, t, LS[lid] - 0.05, TE[lid] + 0.1, "THE GM" if who == "gm" else "REPORTER", (245, 190, 40) if who == "gm" else (225, 60, 60), (W / 2, 1210), 46)


def overlays(img, t):
    title(img, t)
    speaker(img, t)
    stamp(img, t, Wt("01_gm", "four"), TE["01_gm"] + 0.1, "$4.99", GOLD_, y=520, size=190, rot=-5)
    stamp(img, t, Wt("02_gm2", "zero"), TE["02_gm2"] + 0.1, "0 INTERCEPTIONS", RED_, y=520, size=120, rot=4)
    stamp(img, t, Wt("03_sunday", "sack"), Wt("03_sunday", "second") - 0.1, "SACKED", RED_, y=520, size=170, rot=-4)
    stamp(img, t, Wt("03_sunday", "eats"), LS["03_s"] - 0.1, "EATEN", RED_, y=520, size=180, rot=5)
    stamp(img, t, LS["03_s"], LS["04_backup"] - 0.1, "HE ATE THE QB", RED_, y=520, size=140, rot=-4)
    stamp(img, t, Wt("04_backup", "plastic"), LS["05_rep"] - 0.1, "STILL IN THE PLASTIC", (60, 140, 230), y=520, size=100, rot=4)
    stamp(img, t, Wt("05_rep", "fifty"), TE["05_rep"] + 0.1, "52-0", RED_, y=520, size=200, rot=-5)
    stamp(img, t, Wt("05_gm", "zero"), TE["05_gm"] + 0.1, "0 INTERCEPTIONS", GOLD_, y=520, size=120, rot=4)
    stamp(img, t, Wt("05_chair", "throws") + 1.0, LS["06_end"] - 0.1, "CHAIR SHOT", RED_, y=520, size=150, rot=-4)
    stamp(img, t, Wt("06_end", "happiest"), DUR, "HAPPIEST MAN ALIVE", GOLD_, y=520, size=105, rot=4)


def frame(T):
    t = E.new_to_old(T)
    img = base_frame(t, T).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev81_{float(x):05.1f}.jpg", quality=85)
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
