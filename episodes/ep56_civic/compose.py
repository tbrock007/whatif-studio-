import math
"""Ep56 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
OV.CAP["start"] = LS["01_scout"] - 0.1; OV.CAP["y"] = 1400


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
    end = LS["01_scout"] - 0.1
    if t >= end:
        return
    a = fade(t, -1, end, 0.25)
    L_, d = layer()
    rows = [("COULD THE RAIDERS", WHITE, 0.1, 92), ("BEAT A PARKED", WHITE, Wt("00_hook", "beat"), 96),
            ("2003 CIVIC?", (235, 70, 70), Wt("00_hook", "honda"), 128)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 300 + i * 130), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    if a < 1:
        L_.putalpha(L_.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L_)


GOLD_ = (245, 190, 40); RED_ = (225, 40, 40); MAROON = (150, 25, 35); SIL = (190, 195, 205)


def scoreboard(img, t):
    if t < LS["02_run"] - 0.1:
        return
    civ = 0
    for w_t, v in ((Wt("02_run", "touchdown"), 7), (Wt("03_pass", "safety"), 9), (Wt("04_airbag", "sixteen"), 16), (Wt("05_half", "thirty"), 31)):
        if t >= w_t:
            civ = v
    last = max([x for x in (Wt("02_run", "touchdown"), Wt("03_pass", "safety"), Wt("04_airbag", "sixteen"), Wt("05_half", "thirty")) if x <= t], default=-9)
    bump = 1.0 + 0.25 * max(0.0, 1 - (t - last) / 0.3)
    L_, d = layer()
    x0, x1, y0, y1 = W / 2 - 330, W / 2 + 330, 90, 200
    d.rounded_rectangle((x0, y0, x1, y1), 30, fill=(12, 12, 16, 230), outline=(255, 255, 255, 255), width=5)
    d.rounded_rectangle((x0 + 12, y0 + 12, W / 2 - 6, y1 - 12), 22, fill=MAROON)
    d.rounded_rectangle((W / 2 + 6, y0 + 12, x1 - 12, y1 - 12), 22, fill=(40, 40, 46))
    d.text((x0 + 40, (y0 + y1) / 2), "CIVIC", font=F(54), fill=WHITE, anchor="lm")
    d.text((W / 2 - 40, (y0 + y1) / 2), str(civ), font=F(int(70 * bump)), fill=GOLD_, anchor="rm")
    d.text((W / 2 + 40, (y0 + y1) / 2), "LV", font=F(54), fill=SIL, anchor="lm")
    d.text((x1 - 40, (y0 + y1) / 2), "0", font=F(70), fill=WHITE, anchor="rm")
    img.alpha_composite(L_)


def overlays(img, t):
    title(img, t)
    scoreboard(img, t)
    tn, tc, tp = Wt("01_scout", "nobody's"), Wt("01_scout", "check"), Wt("01_scout", "on", 2)
    card(img, t, tn - 0.05, LS["02_run"] - 0.15, "SCOUTING REPORT", MAROON,
         [(tn, "DRIVER", "NONE"), (tc, "CHECK ENGINE", "ON SINCE 2011"), (tp, "MILES", "287,000")])
    stamp(img, t, Wt("02_run", "elite"), Wt("02_run", "running") - 0.05, "RUN D: ELITE", GOLD_, y=640, size=120, rot=-4)
    stamp(img, t, Wt("02_run", "touchdown"), LS["03_pass"] - 0.15, "TOUCHDOWN CIVIC", RED_, y=640, size=110, rot=4)
    stamp(img, t, Wt("03_pass", "safety"), LS["04_airbag"] - 0.15, "SAFETY", RED_, y=640, size=170, rot=-4)
    stamp(img, t, Wt("04_airbag", "fuck"), Wt("04_airbag", "sixteen") - 0.05, "KO'D BY AIRBAG", RED_, y=640, size=110, rot=4)
    stamp(img, t, Wt("05_half", "locked"), Wt("05_half", "the") - 0.05, "LOCKED OUT", SIL, y=640, size=140, rot=-4)
    stamp(img, t, Wt("05_half", "parking"), Wt("05_half", "and") - 0.05, "$250 TICKET", GOLD_, y=640, size=130, rot=4)
    stamp(img, t, Wt("05_half", "thirty"), LS["06_pro"] - 0.15, "31-0", RED_, y=640, size=200, rot=-4)
    stamp(img, t, Wt("06_pro", "zero"), Wt("06_pro", "voted") - 0.05, "0 YARDS", WHITE, y=640, size=170, rot=4)
    stamp(img, t, Wt("06_pro", "voted"), LS["07_end"] - 0.15, "PRO BOWL", GOLD_, y=640, size=170, rot=-4)
    stamp(img, t, Wt("07_end", "two"), Wt("07_end", "the", 1) - 0.05, "2 FIRST ROUNDERS", GOLD_, y=640, size=100, rot=4)
    stamp(img, t, Wt("07_end", "no"), DUR, "DECLINED", RED_, y=640, size=170, rot=-4)


def frame(T):
    t = E.new_to_old(T)
    img = base_frame(t, T).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev56_{float(x):05.1f}.jpg", quality=85)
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
