import math
"""Ep54 compositor (all AI clips): renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
SHOTS = [(n, a_) for n, a_, b_ in json.load(open(f"{BASE}/shots.json"))]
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
    return load(f"{d}/{i:04d}.{ext}").resize((W, H), Image.LANCZOS)            # PS2 Cycles renders: upscale, no pixel filter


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
    end = Wt("00_rule", "the", 0) + 0.3
    if t >= end:
        return
    a = fade(t, -1, end, 0.25)
    L_, d = layer()
    p = pop(t, 0.05, 0.35)
    d.text((W / 2, 520), "IN THIS TOWN", font=F(int(130 * (0.4 + 0.6 * p))), fill=WHITE, anchor="mm", stroke_width=14, stroke_fill=(0, 0, 0))
    if a < 1:
        L_.putalpha(L_.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L_)


def rule(img, t):
    t0, t1 = Wt("00_rule", "the", 0), LS["01_cheese"] - 0.15
    if not (t0 <= t < t1):
        return
    L_, d = layer()
    rows = [("RULE #1", (255, 200, 50), t0), ("GOOSE DANCES", WHITE, Wt("00_rule", "dances")), ("YOU COPY IT", WHITE, Wt("00_rule", "copy")),
            ("OR GET EATEN", (230, 50, 50), Wt("00_rule", "perfectly"))]
    for i, (txt, col, s0) in enumerate(rows):
        p = pop(t, s0, 0.25)
        if p > 0:
            d.text((W / 2, 300 + i * 110), txt, font=F(int(92 * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    img.alpha_composite(L_)


GOLD_ = (245, 190, 40); RED_ = (225, 40, 40); WHITE = (255, 255, 255); GRN_ = (90, 220, 90); CHZ = (255, 205, 40)


def overlays(img, t):
    title(img, t)
    rule(img, t)
    stamp(img, t, Wt("01_cheese", "gone"), LS["02_driver"] - 0.15, "GONE", RED_, y=420, size=200, rot=-4)
    stamp(img, t, Wt("02_driver", "perfect", 0), LS["03_favre"] - 0.15, "PERFECT", GRN_, y=420, size=170, rot=4)
    stamp(img, t, Wt("03_favre", "pick"), Wt("03_favre", "gone") - 0.05, "PICK", GOLD_, y=420, size=170, rot=-4)
    stamp(img, t, Wt("03_favre", "gone"), LS["04_clay"] - 0.15, "GONE", RED_, y=420, size=200, rot=4)
    stamp(img, t, Wt("04_clay", "slapped"), Wt("04_clay", "somehow") - 0.05, "HAIR SLAP", GOLD_, y=420, size=140, rot=-4)
    stamp(img, t, Wt("04_clay", "perfect"), LS["05_cheddar"] - 0.15, "PERFECT", GRN_, y=420, size=170, rot=4)
    stamp(img, t, Wt("05_cheddar", "grab"), Wt("05_cheddar", "except") - 0.05, "GRAB A CHEESE", CHZ, y=420, size=120, rot=-4)
    stamp(img, t, Wt("05_cheddar", "except"), LS["06_me"] - 0.15, "EXCEPT ME", RED_, y=420, size=140, rot=4)
    stamp(img, t, Wt("06_me", "night"), LS["07_rodgers"] - 0.15, "EVERY NIGHT", GRN_, y=420, size=130, rot=-4)
    stamp(img, t, Wt("08_end", "cannot"), Wt("08_end", "eats") - 0.05, "CANNOT DANCE", RED_, y=420, size=120, rot=4)
    stamp(img, t, Wt("08_end", "eats"), DUR, "DINNER TIME", GOLD_, y=420, size=130, rot=-4)


def frame(T):
    t = E.new_to_old(T)
    img = base_frame(t, T).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev54_{float(x):05.1f}.jpg", quality=85)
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
