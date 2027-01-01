import math
"""Ep87 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
OV.CAP["start"] = MK["toast"] - 0.05; OV.CAP["y"] = 1400
TOP = 150
DATES = [("three", "DEC 31, 11:58 PM"), ("toast", "JAN 1, 12:00 AM"), ("t1204", "JAN 1, 12:04 AM"), ("gym", "JAN 2, 6:00 PM"), ("clock", "JAN 3, 2:00 AM"), ("land", "JAN 3, 2026")]


def flagicon(d, x, y, k, on, glow):
    """a penalty flag: cloth on a weighted corner. Empty slots are outlines"""
    s = 30 * k; pts = [(x - s, y - s * 0.9), (x + s * 1.05, y - s * 0.7), (x + s * 0.8, y + s * 0.55), (x + s * 0.1, y + s * 0.3), (x - s * 0.75, y + s * 0.95)]
    if on:
        d.polygon(pts, fill=(255, 255, 255) if glow else (255, 208, 20)); d.line(pts + [pts[0]], fill=(0, 0, 0), width=5, joint="curve")
    else:
        d.polygon(pts, fill=(52, 55, 66)); d.line(pts + [pts[0]], fill=(110, 114, 128), width=4, joint="curve")


def bug(img, t):
    """date plate plus whose flags they are. Greg fills three, then the ref fills three of his own"""
    if t < MK["three"] - 0.1:
        return
    L_, d = layer(); y = TOP; date = [q for m, q in DATES if t >= MK[m] - (0.1 if m == "three" else 0)][-1] if t >= MK["three"] else DATES[0][1]
    mine = t >= LS["05_ref"] - 0.12; hits = [MK[q] for q in (("r1", "r2", "r3") if mine else ("f1", "f2", "f3"))]
    if t < MK["toast"]:                                     # the rule, counted out loud
        hits = [MK["three"], MK["three"] + 0.34, Wt("00_hook", "and")]
    d.rounded_rectangle((90, y, 560, y + 92), 14, fill=(18, 20, 30), outline=(0, 0, 0), width=6); d.text((325, y + 46), date, font=F(50), fill=(255, 255, 255), anchor="mm")
    d.rounded_rectangle((578, y, 990, y + 92), 14, fill=(200, 30, 35) if mine else (35, 95, 190), outline=(0, 0, 0), width=6)
    d.text((598, y + 46), "REF" if mine else "GREG", font=F(50), fill=(255, 255, 255), anchor="lm")
    for k, h in enumerate(hits):
        u = pop(t, h, 0.25); flagicon(d, 778 + 78 * k, y + 46, 1.0 if u <= 0 else 0.55 + 0.45 * u + 0.45 * max(0, 1 - (t - h) / 0.3), t >= h, h <= t < h + 0.1)
    img.alpha_composite(L_)


def title(img, t):
    if t >= MK["toast"] - 0.1:
        return
    L_, d = layer()
    rows = [("WHAT IF A REF", WHITE, 0.0, 104), ("ENFORCED YOUR", GOLD_, 0.0, 112), ("NEW YEAR'S RESOLUTION?!", (235, 60, 60), Wt("00_hook", "new") - 0.05, 68)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = 1.0 if t0 == 0 else pop(t, t0, 0.25)
        if p > 0:
            d.text((W / 2, 1420 + i * 116), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    img.alpha_composite(L_)


SPK = {r[0]: r[2] for r in json.load(open(os.path.join(BASE, "lines.json"))) if len(r) > 2}
TAG = {"ref": ("REF", (245, 245, 245)), "greg": ("GREG", (120, 210, 255))}


def overlays(img, t):
    title(img, t); bug(img, t)
    for lid, who in SPK.items():
        tag(img, t, LS[lid] - 0.05, TE[lid] + 0.1, TAG[who][0], TAG[who][1], (W / 2, 1560), 46)
    y = 400
    stamp(img, t, MK["f1"], LS["01_greg"] - 0.12, "FLAG", (230, 165, 10), y=y, size=190, rot=-5)
    stamp(img, t, MK["f2"], LS["03_two"] - 0.12, "FLAG 2", (230, 165, 10), y=y, size=180, rot=4)
    stamp(img, t, MK["s1"], MK["s2"], "UNNECESSARY", RED_, y=1360, size=112, rot=-3)
    stamp(img, t, MK["s2"], MK["out0"], "FUCKING", RED_, y=1310, size=160, rot=3)
    stamp(img, t, MK["desp"], MK["out0"], "DESPERATION", RED_, y=1480, size=108, rot=-2)
    stamp(img, t, MK["outta"] - 0.12, LS["04_greg"] - 0.12, "OUTTA HERE!", RED_, y=1400, size=150, rot=-4)


def frame(T):
    t = E.new_to_old(T)
    img = CO.smear(base_frame(t, T), t, MK["whips"]).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev87_{float(x):05.1f}.jpg", quality=85)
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
