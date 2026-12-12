import math
"""Ep52 compositor (blocky renders + AI clips): renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
    end = LS["01_flag"] - 0.1
    if t >= end:
        return
    a = fade(t, -1, end, 0.25)
    L_, d = layer()
    rows = [("WHAT IF", WHITE, 0.1, 96), ("RAY LEWIS", (180, 120, 255), Wt("00_hook", "lewis"), 110),
            ("HIT THE GOOSE REF", WHITE, Wt("00_hook", "hit"), 76), ("SO HARD IT BROKE", WHITE, Wt("00_hook", "hard"), 76),
            ("THE GRAPHICS?", (255, 200, 50), Wt("00_hook", "graphics"), 110)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 280 + i * 118), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    if a < 1:
        L_.putalpha(L_.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L_)


import random as _rr


def glitch(img, t):
    """reality cracks: RGB split, torn scanline slices, block noise, then a white-out into the new graphics"""
    t0, t1 = Wt("03_hit", "reality") - 0.05, BLOCKY_END
    if not (t0 <= t < t1 + 0.35):
        return img
    if t >= t1:                                                       # white flash fading into the new world
        a = 1 - (t - t1) / 0.35
        Wl = Image.new("RGBA", (W, H), (255, 255, 255, int(255 * a))); img.alpha_composite(Wl)
        return img
    k = clamp((t - t0) / (t1 - t0))
    rr = _rr.Random(int(t * FPS))
    rgb = img.convert("RGB"); r, g, b = rgb.split()
    sh = int(10 + 60 * k)
    r = ImageChops.offset(r, sh, 0); b = ImageChops.offset(b, -sh, int(sh * 0.3))
    out = Image.merge("RGB", (r, g, b))
    for _ in range(int(6 + 30 * k)):                                  # torn slices
        y = rr.randrange(0, H - 10); hgt = rr.randrange(6, int(20 + 140 * k))
        dx = rr.randrange(-int(40 + 300 * k), int(40 + 300 * k))
        sl = out.crop((0, y, W, min(H, y + hgt))); out.paste(ImageChops.offset(sl, dx, 0), (0, y))
    d = ImageDraw.Draw(out)
    for _ in range(int(20 * k * k + 2)):                              # block noise
        x, y = rr.randrange(0, W), rr.randrange(0, H); s_ = rr.randrange(20, 120)
        d.rectangle((x, y, x + s_, y + s_ // 3), fill=rr.choice([(255, 0, 200), (0, 255, 220), (255, 255, 255), (0, 0, 0), (40, 255, 40)]))
    for y in range(0, H, 6):
        d.line((0, y, W, y), fill=(0, 0, 0), width=1)
    img = out.convert("RGBA")
    if k > 0.35:                                                      # the settings popup
        L_, dd = layer()
        dd.rounded_rectangle((110, 760, W - 110, 1100), 18, fill=(10, 14, 40, 235), outline=(120, 200, 255, 255), width=6)
        dd.text((W / 2, 830), "GRAPHICS QUALITY", font=F(60), fill=(150, 210, 255), anchor="mm")
        lv = "LOW" if k < 0.6 else ("MEDIUM" if k < 0.75 else "ULTRA")
        dd.text((W / 2, 960), lv, font=F(130), fill=(255, 220, 60) if lv == "ULTRA" else WHITE, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
        dd.rectangle((170, 1050, 170 + int((W - 340) * min(1, (k - 0.35) / 0.55)), 1072), fill=(120, 255, 140))
        img.alpha_composite(L_)
    return img


GOLD_ = (245, 190, 40); RED_ = (225, 40, 40); WHITE = (255, 255, 255); PURP = (150, 90, 255)


def overlays(img, t):
    title(img, t)
    stamp(img, t, Wt("01_flag", "scary"), LS["02_dance"] - 0.15, "TOO SCARY", RED_, y=640, size=150, rot=-4)
    stamp(img, t, Wt("02_dance", "dance"), Wt("02_dance", "goose", 0) - 0.1, "THE DANCE", PURP, y=640, size=150, rot=4)
    stamp(img, t, Wt("03_hit", "hard"), Wt("03_hit", "reality") - 0.05, "BOOM", GOLD_, y=640, size=200, rot=-6)
    stamp(img, t, Wt("04_real", "pores"), Wt("04_real", "the", 1) - 0.05, "PORES", GOLD_, y=1660, size=150, rot=-3)
    stamp(img, t, Wt("04_real", "soul"), LS["05_hands"] - 0.15, "A SOUL", GOLD_, y=1660, size=150, rot=3)
    stamp(img, t, Wt("06_flag2", "fifteen"), LS["07_end"] - 0.15, "15 YARDS", GOLD_, y=420, size=170, rot=-4)
    stamp(img, t, Wt("06_flag2", "illegal"), LS["07_end"] - 0.15, "ILLEGAL GRAPHICS UPGRADE", RED_, y=600, size=78, rot=3)
    stamp(img, t, Wt("07_end", "safe"), DUR, "NOBODY'S SAFE", RED_, y=420, size=120, rot=-4)


def frame(T):
    t = E.new_to_old(T)
    img = base_frame(t, T).convert("RGBA")
    img = glitch(img, t)
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev52_{float(x):05.1f}.jpg", quality=85)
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
