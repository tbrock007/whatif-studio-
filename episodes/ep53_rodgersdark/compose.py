import math
"""Ep53 compositor (all AI clips): renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
import json, os, subprocess, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from overlays import *
import overlays as OV
from PIL import ImageEnhance, ImageChops

BASE = os.path.dirname(os.path.abspath(__file__))
FR = os.environ.get("FRAMES", f"{BASE}/frames")
TM = json.load(open(f"{BASE}/timing.json"))
WJ = json.load(open(f"{BASE}/words.json"))
LS = {ln["id"]: ln["start"] for ln in TM}
LE = {ln["id"]: ln["end"] for ln in TM}


def Wt(lid, word, nth=0):
    hits = [s for s, e, w in WJ.get(lid, []) if word.lower() in w.lower()]
    return LS[lid] + hits[min(nth, len(hits) - 1)] if hits else LS[lid]


DUR = TM[-1]["end"] + 0.6
from edl import EDL
E = EDL(BASE, DUR)
SHOTS = []
AI = json.load(open(f"{BASE}/ai.json"))
AIN = {n for n, *_ in AI}
SHOTS = sorted(SHOTS + [(n, a_) for n, a_, c_, i_ in AI], key=lambda x: x[1])
BLOCKY_END = AI[0][1]


def extract_ai():
    """AI clips -> frames/<shot>/NNNN.jpg starting at the clip's in-point (held on the last frame if the shot runs longer)"""
    for n, a_, clip, cin in AI:
        d = f"{FR}/{n}"
        if os.path.isdir(d) and os.listdir(d):
            continue
        os.makedirs(d, exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(cin), "-i", f"{BASE}/ai/{clip}", "-vf", f"fps={FPS},scale=1080:1920:flags=lanczos",
                        "-q:v", "3", "-start_number", "0", f"{d}/%04d.jpg"], check=True)


extract_ai()
SHOUT = ("_nothing_",)
OV.CAP["start"] = 2.6; OV.CAP["y"] = 1400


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
    if name in AIN:
        want = int(round((T - E.old_to_new(a)) * FPS)); last = n - 1
        im = load(f"{d}/{min(want, last):04d}.jpg").resize((W, H))
        if want > last:                                                   # held frame: keep it alive with a slow push-in
            z = 1 + 0.05 * min(1.0, (want - last) / (FPS * 2.6))
            w2, h2 = int(W / z), int(H / z)
            im = im.crop(((W - w2) // 2, (H - h2) // 3, (W - w2) // 2 + w2, (H - h2) // 3 + h2)).resize((W, H))
        return im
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
    end = LS["01_half"] - 0.1
    if t >= end:
        return
    a = fade(t, -1, end, 0.25)
    L_, d = layer()
    rows = [("WHAT IF", WHITE, 0.1, 96), ("AARON RODGERS", (255, 200, 50), Wt("00_hook", "rodgers"), 100),
            ("DID A DARKNESS RETREAT", WHITE, Wt("00_hook", "darkness"), 70), ("IN A PORTA POTTY?", (110, 170, 255), Wt("00_hook", "porta"), 96)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 280 + i * 120), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    if a < 1:
        L_.putalpha(L_.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L_)


def daycard(img, t, t0, t1, txt):
    if not (t0 <= t < t1):
        return
    p = pop(t, t0, 0.25)
    L_, d = layer()
    d.text((W / 2, 300), txt, font=F(int(150 * (0.5 + 0.5 * p))), fill=WHITE, anchor="mm", stroke_width=14, stroke_fill=(0, 0, 0))
    img.alpha_composite(L_)


GOLD_ = (245, 190, 40); RED_ = (225, 40, 40); WHITE = (255, 255, 255); GRN_ = (90, 220, 90)


def overlays(img, t):
    title(img, t)
    stamp(img, t, Wt("01_half", "locks"), LS["02_coach"] - 0.15, "OCCUPIED", RED_, y=420, size=150, rot=-4)
    stamp(img, t, Wt("02_coach", "ancestors"), LS["03_days"] - 0.15, "SPIRIT WALK", GRN_, y=420, size=130, rot=4)
    stamp(img, t, Wt("03_days", "sixty"), Wt("03_days", "day", 0) - 0.05, "L 0-60", RED_, y=420, size=160, rot=-4)
    daycard(img, t, Wt("03_days", "day", 0), Wt("03_days", "day", 1), "DAY 2")
    daycard(img, t, Wt("03_days", "day", 1), LS["04_out"] - 0.1, "DAY 3")
    daycard(img, t, LS["04_out"], Wt("04_out", "door"), "DAY 4")
    stamp(img, t, Wt("04_out", "god", 1), LS["05_goose"] - 0.15, "BIBLICAL", GRN_, y=420, size=150, rot=4)
    stamp(img, t, Wt("05_goose", "suspicious"), LS["06_2011"] - 0.15, "SUSPICIOUS", (150, 100, 50), y=420, size=140, rot=-4)
    stamp(img, t, Wt("06_2011", "2011"), Wt("06_2011", "raccoon") - 0.05, "IT'S 2026 BRO", GOLD_, y=420, size=120, rot=4)
    stamp(img, t, Wt("06_2011", "agent"), LS["07_end"] - 0.15, "NEW AGENT", WHITE, y=420, size=140, rot=-4)
    stamp(img, t, Wt("07_end", "delay"), Wt("07_end", "four") - 0.05, "DELAY OF GAME", GOLD_, y=420, size=120, rot=-4)
    stamp(img, t, Wt("07_end", "four"), DUR, "4 DAYS", RED_, y=420, size=200, rot=4)


def frame(T):
    t = E.new_to_old(T)
    img = base_frame(t, T).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev53_{float(x):05.1f}.jpg", quality=85)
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
