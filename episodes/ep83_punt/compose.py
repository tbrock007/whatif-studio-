import math
"""Ep83 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
OV.CAP["start"] = Wt("00_hook", "starter") - 0.2; OV.CAP["y"] = 1400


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
COUNT = [MK["land1"], MK["p2"] + 0.45] + [MK["ten"] + 0.1 + 0.13 * k for k in range(9)]      # one more drunk each time
SY, GAP = 205, 82


def mug(d, x, y, s, on, a=255):
    w, h = 27 * s, 36 * s
    body = [(x - w, y - h), (x + w, y - h), (x + w * 0.8, y + h), (x - w * 0.8, y + h)]
    if on:
        d.polygon(body, fill=(245, 165, 25, a)); d.rounded_rectangle((x - w * 1.12, y - h * 1.35, x + w * 1.12, y - h * 0.62), 9 * s, fill=(255, 250, 235, a), outline=(0, 0, 0, a), width=5)
        d.line(body + body[:1], fill=(0, 0, 0, a), width=6, joint="curve")
        d.rounded_rectangle((x - w * 1.12, y - h * 1.35, x + w * 1.12, y - h * 0.62), 9 * s, fill=(255, 250, 235, a), outline=(0, 0, 0, a), width=5)
    else:
        d.polygon(body, fill=(20, 22, 30, 130)); d.line(body + body[:1], fill=(235, 235, 240, 190), width=5, joint="curve")


def meter(img, t):
    """eleven cups, one per man on the field: each fills when a drunk replaces a starter"""
    L_, d = layer(); hook = t < LS["01_punt"] - 0.12; n = 0
    for k in range(11):
        t0 = MK["fan"] if hook else COUNT[k]; on = t >= t0 and (k == 0 or not hook); n += on
        s = 1 + 0.9 * (1 - (t - t0) / 0.28) ** 2 if on and t - t0 < 0.28 else 1.0
        mug(d, W / 2 + (k - 5) * GAP, SY, s, on)
    d.text((W / 2, SY + 82), f"DRUNKS IN THE GAME: {n}/11", font=F(40), fill=(255, 255, 255), anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0))
    img.alpha_composite(L_)


def title(img, t):
    if t >= MK["start"] - 0.1:
        return
    L_, d = layer()
    rows = [("WHAT IF EVERY PUNT", WHITE, 0.05, 88), ("PUT A DRUNK FAN", GOLD_, Wt("00_hook", "put"), 104), ("IN THE GAME?", (235, 60, 60), Wt("00_hook", "in"), 112)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.25)
        if p > 0:
            d.text((W / 2, 1250 + i * 122), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    img.alpha_composite(L_)


SPK = {r[0]: r[2] for r in json.load(open(os.path.join(BASE, "lines.json"))) if len(r) > 2}
TAG = {"donny": ("DONNY", (250, 200, 40)), "qb": ("QB", (60, 130, 235)), "coach": ("COACH", (240, 240, 240)), "qbd": ("QB, HAMMERED", (60, 130, 235))}
SPK["06_qb"] = SPK["08_qb"] = "qbd"


def overlays(img, t):
    title(img, t); meter(img, t)
    for lid, who in SPK.items():
        tag(img, t, LS[lid] - 0.05, TE[lid] + 0.1, TAG[who][0], TAG[who][1], (W / 2, 1560), 46)
    stamp(img, t, MK["p1"] + 0.02, LS["01_donny"] - 0.12, "PUNT", RED_, y=440, size=190, rot=-5)
    stamp(img, t, Wt("02_meet", "left"), TE["02_meet"] + 0.1, "LEFT TACKLE", (60, 130, 235), y=440, size=140, rot=-3)
    stamp(img, t, MK["p2"] + 0.02, LS["04_coach"] - 0.12, "PUNT", RED_, y=440, size=190, rot=4)
    stamp(img, t, Wt("06_fourth", "fourth"), LS["06_qb"] - 0.12, "4TH & 1", (30, 140, 70), y=440, size=170, rot=-3)
    stamp(img, t, MK["p3"] + 0.02, MK["whips"][0] - 0.1, "PUNT", RED_, y=440, size=190, rot=-4)
    stamp(img, t, MK["catch"] + 0.02, LS["10_end"] - 0.12, "TOUCHDOWN", (30, 170, 75), y=440, size=165, rot=-4)


def frame(T):
    t = E.new_to_old(T)
    img = CO.smear(base_frame(t, T), t, MK["whips"]).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev83_{float(x):05.1f}.jpg", quality=85)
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
