import math
"""Ep86 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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


DUR = TM[-1]["end"] + 0.35
from edl import EDL
E = EDL(BASE, DUR)
SHOTS = [(n, a_) for n, a_, b_ in json.load(open(f"{BASE}/shots.json"))]
SHOUT = ("_s",)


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


GOLD_ = (250, 200, 40); RED_ = (225, 40, 40); BLUE_ = (60, 150, 245)
MK = json.load(open(f"{BASE}/marks.json"))
import camop as CO
OV.CAP["start"] = MK["lunch"] - 0.05; OV.CAP["y"] = 1400
TOP = 150
Q = [(0.0, "FINAL", 48, 1.0), (LS["01_kick"] - 0.12, "1ST", 0, 0.12), (LS["02_half"] - 0.12, "HALF", 30, 0.45), (LS["04_qb"] - 0.12, "4TH", 41, 0.72), (LS["05_final"] - 0.12, "FINAL", 48, 0.9)]


def bug(img, t):
    """score bug plus a meat thermometer: how badly the winners want dinner. One sniff and it dies"""
    L_, d = layer(); i = max(k for k, q in enumerate(Q) if t >= q[0]); t0, q, sc, lv = Q[i]; pv = Q[i - 1][3] if i > 1 else (lv if i == 0 else 0.0)
    if t >= MK["forks"] and i == 4:
        lv = 1.0 if t < MK["forks"] + 0.4 else 1.0
    k = CO.ramp(t, t0, t0 + 0.7); v = pv + (lv - pv) * k
    if t >= MK["nah"]:
        v = 1.0 - CO.ramp(t, MK["nah"], MK["nah"] + 0.45)
    y = TOP
    for x0, x1, col, txt, fs in ((90, 470, (215, 40, 28), f"RED  {sc}", 60), (470, 610, (18, 20, 28), q, 38), (610, 990, (30, 105, 235), "0  BLUE", 60)):
        d.rectangle((x0, y, x1, y + 84), fill=col); d.text(((x0 + x1) / 2, y + 42), txt, font=F(fs), fill=(255, 255, 255), anchor="mm")
    d.rectangle((90, y, 990, y + 84), outline=(0, 0, 0), width=6)
    bx0, bx1, by = 330, 960, y + 128; hot = v > 0.97 and int(t * 8) % 2
    d.rounded_rectangle((bx0 - 8, by - 26, bx1 + 8, by + 26), 26, fill=(0, 0, 0)); d.rounded_rectangle((bx0, by - 18, bx1, by + 18), 18, fill=(60, 62, 72))
    if v > 0.02:
        col = (int(255 - 25 * v), int(200 - 165 * v), 40) if not hot else (255, 240, 120)
        d.rounded_rectangle((bx0, by - 18, bx0 + max(38, (bx1 - bx0) * v), by + 18), 18, fill=col)
    d.text((bx0 - 24, by), "HUNGER", font=F(46), fill=(255, 255, 255), anchor="rm", stroke_width=7, stroke_fill=(0, 0, 0))
    img.alpha_composite(L_)


def title(img, t):
    if t >= MK["lunch"] - 0.1:
        return
    L_, d = layer()
    rows = [("WHAT IF THE WINNERS", WHITE, 0.05, 88), ("GOT TO EAT", GOLD_, Wt("00_hook", "got"), 118), ("THE LOSERS?!", (235, 60, 60), Wt("00_hook", "losers"), 128)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.25)
        if p > 0:
            d.text((W / 2, 1300 + i * 128), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    img.alpha_composite(L_)


SPK = {r[0]: r[2] for r in json.load(open(os.path.join(BASE, "lines.json"))) if len(r) > 2}
TAG = {"ref": ("REF", (245, 245, 245)), "tackle": ("LEFT TACKLE", (245, 215, 80)), "kicker": ("KICKER", (245, 215, 80)), "big": ("HUNGRY GUY", (245, 215, 80)), "qb": ("QB, DISGUSTING", (150, 200, 60))}


def overlays(img, t):
    title(img, t); bug(img, t)
    for lid, who in SPK.items():
        tag(img, t, LS[lid] - 0.05, TE[lid] + 0.1, TAG[who][0], TAG[who][1], (W / 2, 1560), 46)
    y = 470
    stamp(img, t, MK["bit"] + 0.02, LS["01_ref"] - 0.15, "CHOMP", RED_, y=y, size=190, rot=-5)
    stamp(img, t, MK["marb"], LS["02_tackle"] - 0.12, "GRADE A", (200, 60, 40), y=y, size=165, rot=4)
    stamp(img, t, MK["mozz"], LS["03_k"] - 0.12, "APPETIZER", (240, 150, 30), y=y, size=165, rot=-4)
    stamp(img, t, MK["genius"], LS["05_final"] - 0.12, "GENIUS", (60, 150, 60), y=y, size=180, rot=-4)
    stamp(img, t, MK["forks"] + 0.02, LS["06_big"] - 0.12, "FORKS", RED_, y=y, size=200, rot=-5)
    stamp(img, t, MK["nah"], LS["06_a"] - 0.12, "NAH", (90, 95, 110), y=y, size=210, rot=3)


def frame(T):
    t = E.new_to_old(T)
    img = CO.smear(base_frame(t, T), t, MK["whips"]).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev86_{float(x):05.1f}.jpg", quality=85)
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
