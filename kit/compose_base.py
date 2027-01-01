"""Shared compositor. In compose.py:
    import os, sys; BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(BASE, "..", "..", "kit"))
    exec(compile(open(os.path.join(BASE, "..", "..", "kit", "compose_base.py")).read(), "compose_base.py", "exec"))
    def overlays(img, t): title(img, t, rows); chips(img, t, slots); tags(img, t, TAG); stamp(...)
    main(overlays)"""
import json, os, subprocess, sys, math, random
from overlays import *
import overlays as OV
from PIL import ImageEnhance

FR = os.environ.get("FRAMES", f"{BASE}/frames")
TM = json.load(open(f"{BASE}/timing.json"))
WJ = json.load(open(f"{BASE}/words.json"))
LS = {ln["id"]: ln["start"] for ln in TM}
TE = {ln["id"]: ln["end"] for ln in TM}
LE = {ln["id"]: ln["end"] for ln in TM}


def Wt(lid, word, nth=0):
    hits = [s for s, e, w in WJ.get(lid, []) if w.lower().strip(".,!?'\"") == word.lower()]
    return LS[lid] + hits[min(nth, len(hits) - 1)] if hits else LS[lid]


DUR = TM[-1]["end"] + json.load(open(f"{BASE}/marks.json")).get("tail", 0.35)
from edl import EDL
E = EDL(BASE, DUR)
SHOTS = [(n, a_) for n, a_, b_ in json.load(open(f"{BASE}/shots.json"))]
import captions as CP
CAPS = CP.load(BASE)                                       # kit/captions.py: python3 ../../kit/captions.py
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
TOP = 150
OK_, BAD, ODD, NEU = (35, 150, 75), (205, 35, 40), (225, 135, 20), (45, 60, 110)
SPK = {r[0]: r[2] for r in json.load(open(os.path.join(BASE, "lines.json"))) if len(r) > 2}


def chips(img, t, slots):
    """on-screen tracker. slots: lists of (mark name or time, text, colour). Two per row, one alone is centred and wide"""
    L_, d = layer(); n = len(slots)
    for i, sl in enumerate(slots):
        T_ = [(MK[q[0]] if isinstance(q[0], str) else q[0], q[1], q[2]) for q in sl]; cur = [q for q in T_ if t >= q[0] - 0.03]
        if not cur: continue
        t0, txt, col = cur[-1]; u = pop(t, t0, 0.22); k = 0.75 + 0.25 * u + 0.16 * max(0, 1 - (t - t0) / 0.25); cx, cy, hw = (540, TOP + 48, 330 * k) if n == 1 else (315 + 450 * (i % 2), TOP + 42 + 100 * (i // 2), 212 * k); hh = (50 if n == 1 else 42) * k
        col = (255, 255, 255) if t0 <= t < t0 + 0.08 else col; sz = (60 if n == 1 else 50) * k; sz *= min(1, (2 * hw - 36) / max(1, d.textlength(txt, font=F(int(sz)))))
        d.rounded_rectangle((cx - hw, cy - hh, cx + hw, cy + hh), 16, fill=col, outline=(0, 0, 0), width=7); d.text((cx, cy), txt, font=F(int(sz)), fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0))
    img.alpha_composite(L_)


def title(img, t, rows):
    """rows: (text, colour, time it pops, size). Gone when the rule starts being captioned"""
    if t >= CAPS["title_end"]: return
    L_, d = layer()
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = 1.0 if t0 == 0 else pop(t, t0, 0.25)
        if p > 0:
            sz *= min(1, 980 / d.textlength(txt, font=F(sz))); d.text((W / 2, 1420 + i * 116), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    img.alpha_composite(L_)


def tags(img, t, names):
    for lid, who in SPK.items():
        a, b = CP.span(CAPS, lid); tag(img, t, a, b, names[who][0], names[who][1], (W / 2, 1585), 46)


def frame(T):
    """one finished frame. Uses the overlays() that the episode's compose.py defines"""
    t = E.new_to_old(T); img = CO.smear(base_frame(t, T), t, MK["whips"]).convert("RGBA"); overlays(img, t); CP.draw(img, t, CAPS); return img.convert("RGB")


def main(_=None):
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
