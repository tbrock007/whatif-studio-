import math
"""Ep80 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
SHOUT = ("_s",)
OV.CAP["start"] = LS["01_qb"] - 0.1; OV.CAP["y"] = 1400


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
    end = LS["01_qb"] - 0.1
    if t >= W_("00_hook", "twenty"):
        return
    L_, d = layer()
    rows = [("WHAT IF", WHITE, 0.1, 92), ("THE WORST NFL TEAM", (40, 200, 210), Wt("00_hook", "worst"), 78),
            ("DID THE LAST PLACE", WHITE, Wt("00_hook", "last"), 74), ("PUNISHMENT?", GOLD_, Wt("00_hook", "punishment"), 104)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 280 + i * 120), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    img.alpha_composite(L_)


def W_(lid, w, n=0):
    return Wt(lid, w, n)


HOURS = [("01_qb", 1), ("02_oline", 6), ("03_fight", 11), ("04_kicker", 19), ("05_hash", 23)]


def hour_now(t):
    h = None
    for lid, v in HOURS:
        if t >= LS[lid] - 0.12:
            h = v
    tr = Wt("06_end", "resets")
    if t >= tr:
        h = max(0, int(round(23 * (1 - clamp((t - tr) / 0.7)))))
    return h


def hour_sign(img, t):
    h = hour_now(t)
    if h is None:
        return
    L_, d = layer()
    reset = t >= Wt("06_end", "resets") + 0.7
    shake = (6 * math.sin(t * 60)) if LS["05_s"] - 0.1 <= t < LS["06_end"] else 0
    x0, x1, y0, y1 = W / 2 - 300 + shake, W / 2 + 300 + shake, 80, 290
    flash = reset and int(t * 6) % 2
    d.rounded_rectangle((x0, y0, x1, y1), 36, fill=(250, 200, 30, 245) if not flash else (225, 40, 40, 245), outline=(20, 20, 20, 255), width=8)
    d.text((W / 2 + shake, y0 + 80), f"HOUR {h}", font=F(96), fill=(20, 20, 20), anchor="mm")
    d.text((W / 2 + shake, y0 + 168), f"{24 - h} HRS TO GO", font=F(46), fill=(150, 20, 20) if not flash else WHITE, anchor="mm")
    img.alpha_composite(L_)


def rules(img, t):
    t0 = Wt("00_hook", "twenty"); t1 = LS["01_qb"] - 0.15
    card(img, t, t0, t1, "THE PUNISHMENT", (215, 30, 40),
         [(t0 + 0.2, "Time", "24 HRS"), (Wt("00_hook", "only"), "Menu", "WAFFLES"), (Wt("00_hook", "order"), "Anything else", "CLOCK RESETS")], y=210)


def overlays(img, t):
    title(img, t)
    rules(img, t)
    hour_sign(img, t)
    stamp(img, t, Wt("01_qb", "taps"), Wt("01_qb", "reporter") - 0.1, "TAPPED OUT", RED_, y=640, size=150, rot=-4)
    stamp(img, t, Wt("02_oline", "three"), Wt("02_oline", "batter") - 0.3, "300 WAFFLES", GOLD_, y=640, size=150, rot=4)
    stamp(img, t, Wt("02_oline", "playbook") + 0.3, LS["02_s"] - 0.1, "PLAYBOOK WAFFLE", RED_, y=640, size=120, rot=-4)
    stamp(img, t, LS["02_s"], LS["03_fight"] - 0.15, "BRO, WHAT?!", RED_, y=640, size=170, rot=5)
    stamp(img, t, Wt("04_kicker", "seven"), LS["04_s"] - 0.1, "7 HRS", (60, 120, 220), y=640, size=180, rot=-4)
    stamp(img, t, LS["04_s"], LS["05_hash"] - 0.15, "HE'S NOT COMING OUT", RED_, y=640, size=110, rot=4)
    stamp(img, t, LS["05_s"], LS["06_end"] - 0.15, "NO NO NO", RED_, y=640, size=170, rot=-5)
    stamp(img, t, Wt("06_end", "two"), Wt("06_end", "now") - 0.1, "2-15", WHITE_, y=640, size=200, rot=4)
    stamp(img, t, Wt("06_end", "pounds"), DUR, "2-15 & 400 LBS", RED_, y=640, size=130, rot=-4)


def frame(T):
    t = E.new_to_old(T)
    img = base_frame(t, T).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev80_{float(x):05.1f}.jpg", quality=85)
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
