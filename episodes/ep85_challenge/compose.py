import math
"""Ep85 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
import json, os, subprocess, sys, math, random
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
OV.CAP["start"] = MK["title"] - 0.05; OV.CAP["y"] = 1400
TOP = 150
OK_, BAD, ODD = (35, 150, 75), (205, 35, 40), (225, 135, 20)
# reality, as currently ruled. Each slot: (mark it changes on, text, colour)
SLOTS = [[("inc", "INCOMPLETE", BAD), ("catch", "CATCH", OK_), ("incq", "INCOMPLETE", BAD)],
         [("tkt", "TICKET", BAD), ("no", "NO TICKET", OK_), ("back", "TICKET", BAD)],
         [("court", "DIVORCED", BAD), ("still", "MARRIED", ODD), ("dv", "DIVORCED", BAD), ("im", "DIVORCED!!", OK_)],
         [("fires", "FIRED", BAD), ("nf", "NOT FIRED", OK_), ("fired", "FIRED", BAD)]]


def bug(img, t):
    """the reality board: four facts of his life, each flipped by a ruling, then all flipped back"""
    if t < MK["inc"] - 0.05:
        return
    L_, d = layer()
    for i, sl in enumerate(SLOTS):
        cur = [q for q in sl if t >= MK[q[0]] - 0.03]
        if not cur: continue
        m, txt, col = cur[-1]; u = pop(t, MK[m], 0.22); k = 0.75 + 0.25 * u + 0.16 * max(0, 1 - (t - MK[m]) / 0.25); cx, cy = 315 + 450 * (i % 2), TOP + 42 + 100 * (i // 2); hw, hh = 212 * k, 42 * k
        col = (255, 255, 255) if MK[m] <= t < MK[m] + 0.08 else col
        d.rounded_rectangle((cx - hw, cy - hh, cx + hw, cy + hh), 16, fill=col, outline=(0, 0, 0), width=7); d.text((cx, cy), txt, font=F(int(54 * k)), fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0))
    img.alpha_composite(L_)


def rewind(img, t):
    """none of this happened"""
    a, b = MK["none"] - 0.05, LS["06_undo"] - 0.12
    if not a <= t < b: return
    L_, d = layer(); r = random.Random(int(t * 24))
    for k in range(7):
        y = (int(t * 1500) + k * 290 + r.randint(0, 60)) % H; d.rectangle((0, y, W, y + r.randint(6, 34)), fill=(255, 255, 255, r.randint(40, 110)))
    if int(t * 6) % 2 == 0:
        for k in range(2): d.polygon([(470 + k * 90, 470), (470 + k * 90, 590), (380 + k * 90, 530)], fill=(255, 255, 255), outline=(0, 0, 0))
    img.alpha_composite(L_)


def title(img, t):
    if t >= MK["title"] - 0.1:
        return
    L_, d = layer()
    rows = [("WHAT IF A COACH", WHITE, 0.0, 98), ("COULD CHALLENGE", GOLD_, 0.0, 100), ("ANYTHING?!", (235, 60, 60), Wt("00_hook", "anything") - 0.05, 130)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = 1.0 if t0 == 0 else pop(t, t0, 0.25)
        if p > 0:
            d.text((W / 2, 1420 + i * 116), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    img.alpha_composite(L_)


SPK = {r[0]: r[2] for r in json.load(open(os.path.join(BASE, "lines.json"))) if len(r) > 2}
TAG = {"ref": ("REF", (245, 245, 245)), "coach": ("COACH", (255, 205, 60)), "opp": ("OTHER COACH", (70, 215, 200))}


def overlays(img, t):
    title(img, t); rewind(img, t); bug(img, t)
    for lid, who in SPK.items():
        tag(img, t, LS[lid] - 0.05, TE[lid] + 0.1, TAG[who][0], TAG[who][1], (W / 2, 1560), 46)
    y = 490
    stamp(img, t, MK["hit2"], LS["02_ref"] - 0.12, "CHALLENGED", RED_, y=y, size=140, rot=-5)
    stamp(img, t, MK["hit3"], LS["03_ref"] - 0.12, "CHALLENGED", RED_, y=y, size=140, rot=4)
    stamp(img, t, MK["hit4"], LS["04_ref"] - 0.12, "CHALLENGED", RED_, y=y, size=140, rot=-4)
    stamp(img, t, MK["she"] + 0.25, MK["kik"] + 0.6, "HIS WIFE + THE KICKER", (200, 60, 120), y=y, size=74, rot=-3)
    stamp(img, t, MK["out"] - 0.02, MK["incq"] - 0.1, "TOE: OUT", RED_, y=y, size=170, rot=-4)


def frame(T):
    t = E.new_to_old(T)
    img = CO.smear(base_frame(t, T), t, MK["whips"]).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev85_{float(x):05.1f}.jpg", quality=85)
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
