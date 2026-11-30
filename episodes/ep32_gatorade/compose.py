"""Ep32 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
import json, os, subprocess, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from overlays import *
import overlays as OV
from PIL import ImageEnhance

BASE = os.path.dirname(os.path.abspath(__file__))
FR = os.environ.get("FRAMES", f"{BASE}/frames")
TM = json.load(open(f"{BASE}/timing.json"))
WJ = json.load(open(f"{BASE}/words.json"))
B = json.load(open(f"{BASE}/beats.json"))
DUR = TM[-1]["end"] + 0.6
from edl import EDL
E = EDL(BASE, DUR)
SHOTS = [(n, B[k] if k else 0.0) for n, k in (("s01_bucket", None), ("s02_sky", "b8"), ("s03_flood", "b17"), ("s04_surf", "k25"), ("s05_ocean", "k33"), ("s06_loss", "loss"))]
BT = 60 / B["bpm"]
SHOUT = ("_hfs", "_s")
OV.CAP["start"] = 4.95; OV.CAP["y"] = 1420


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


CHUNKS = []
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
    if t >= 3.4:
        return
    a = fade(t, -1, 3.4, 0.25)
    L, d = layer()
    rows = [("WHAT IF THE", WHITE, 0.1, 92), ("GATORADE DUMP", (255, 140, 20), 0.6, 104), ("DOUBLED EVERY WIN?", (90, 220, 120), 1.2, 84)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 330 + i * 145), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    if a < 1:
        L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L)


HFS = {}                                                     # shout start -> [(word time, word)]
for ln in TM:
    if ln["id"].endswith(SHOUT):
        import re as _re
        script = [w for w in _re.sub(r"\[[a-z ]+\]", "", dict(json.load(open(f"{BASE}/lines.json")))[ln["id"]]).split()]
        HFS[round(ln["start"], 2)] = [(ln["start"] + a, (script[i] if i < len(script) else w).upper().strip(".,")) for i, (a, b_, w) in enumerate(WJ[ln["id"]])]


def brilliant(img, t, t0, t1, small=False):
    """HOLY / FUCKING / SHIT! stacked, each word slammed in on its spoken word, shaking"""
    k = min(HFS, key=lambda x: abs(x - t0)); words = HFS[k]
    a = fade(t, words[0][0] - 0.03, t1, 0.1)
    if a <= 0:
        return
    L, d = layer()
    sz = 0.6 if small else 1.0
    y0 = 470 if not small else 470
    cols = [WHITE, GOLDY, XRED, WHITE]
    for i, (tw, w) in enumerate(words[:4]):
        if t < tw - 0.03:
            continue
        sc = 1.9 - 0.9 * min(1, (t - tw + 0.03) / 0.1)
        jx = 9 * math.sin(t * 63 + i) if t - tw < 0.5 else 0
        size = min(190, 1700 / max(4, len(w))) * sc * sz
        d.text((W / 2 + jx, y0 + i * (175 if len(words) < 4 else 150) * sz), w, font=F(int(size)), fill=cols[i % 3], anchor="mm", stroke_width=int(15 * sc * sz), stroke_fill=(0, 0, 0))
    L = L.rotate(-4 if not small else 3, center=(W / 2, y0 + 175))
    if a < 1:
        L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L)


def flash(img, t, t0, dur=0.2, peak=230, col=(255, 255, 255)):
    if t0 <= t < t0 + dur:
        a = int(peak * (1 - (t - t0) / dur))
        img.alpha_composite(Image.new("RGBA", img.size, col + (a,)))


from PIL import ImageFont as _IF
ITAL = _IF.truetype(os.path.join(os.path.dirname(OV.__file__), "fonts", "Poppins-BoldItalic.ttf"), 64)


def tw(n):
    return B["t0"] + n * BT


def gal_at(t):
    n = int(max(0, min(B["wins"] - 1, (t - B["t0"]) / BT + 0.5)))
    return B["g0"] * 2 ** n, n


CMP = [(9.3e12, "LAKE MEAD"), (8.4e7, "A SUPERTANKER"), (7.5e5, "NIAGARA FALLS (1 SEC)"), (6.6e5, "AN OLYMPIC POOL"),
       (2.0e4, "A BACKYARD POOL"), (9.0e3, "A TANKER TRUCK"), (400, "A HOT TUB"), (40, "A BATHTUB")]


def gfmt(g):
    for v, sfx in ((1e12, " TRILLION"), (1e9, " BILLION"), (1e6, " MILLION")):
        if g >= v:
            return f"{g / v:.1f}{sfx}"
    return f"{int(round(g)):,}"


def counter(img, t):
    if t < 3.4 or t >= B["loss"]:
        return
    g, n = gal_at(t)
    L, d = layer()
    x0, y0 = 60, 150
    rrect(d, (x0, y0, x0 + 560, y0 + 260), 26, DARK + (215,))
    d.text((x0 + 30, y0 + 22), "GATORADE (GALLONS)", font=F(32), fill=(200, 200, 210))
    d.text((x0 + 30, y0 + 62), gfmt(g), font=F(70 if g < 1e6 else 60), fill=(255, 150, 30))
    cmp_ = next((nm for h, nm in CMP if g >= h), "A BUCKET")
    d.text((x0 + 30, y0 + 160), "MORE THAN" if g >= 40 else "THAT'S", font=F(30), fill=(200, 200, 210))
    d.text((x0 + 30, y0 + 196), cmp_, font=F(38 if len(cmp_) < 18 else 30), fill=WHITE)
    x1 = W - 280
    rrect(d, (x1, y0, x1 + 220, y0 + 160), 26, DARK + (215,))
    d.text((x1 + 110, y0 + 40), "WIN", font=F(34), fill=(200, 200, 210), anchor="mm")
    d.text((x1 + 110, y0 + 105), f"#{n + 1}", font=F(72), fill=WHITE, anchor="mm")
    img.alpha_composite(L)


EVENTS = [(1.2, "Every win, the Gatorade dump doubles."),
          (tw(0), "Win 1. A normal 5 gallon bucket."),
          (tw(2), "Win 3. Coach is getting fucking knocked over."),
          (tw(4), "Win 5. Now it's a water park bucket."),
          (tw(8) - 0.3, "Win 9. They called in a fire helicopter."),
          (B["b8"] + 1.2, "Win 11. A second fucking helicopter."),
          (tw(12) - 0.3, "Win 13. A fucking fire plane."),
          (tw(15), "Coach is buried in Gatorade."),
          (tw(17), "Win 18. An Olympic pool. Coach is swimming for his life."),
          (tw(19), "More than Niagara Falls pours in a second."),
          (tw(21), "He found the cooler lid. He's fucking surfing."),
          (tw(24), "Win 25. A supertanker of Gatorade."),
          (tw(28), "The stadium is gone. It's an orange ocean."),
          (tw(34), "Coach is still surfing."),
          (tw(41), "Win 42. 11 trillion gallons. More than Lake Mead."),
          (B["loss"] + 0.1, "Then they lost the Super Bowl."),
          (B["cup"] - 0.1, "The other team dumped one cup.")]


def caption_at(t):
    cur = None
    for t0, txt in EVENTS:
        if t >= t0:
            cur = (t0, txt)
    if cur is None or t >= B["card"]:
        return None
    return cur


def italic(img, t, y=1370):
    c = caption_at(t)
    if not c:
        return
    t0, txt = c
    p = min(1.0, (t - t0) / 0.12)
    L, d = layer()
    words = txt.split(); rows = []; cur = ""
    for w_ in words:
        if d.textlength((cur + " " + w_).strip(), font=ITAL) > W - 190:
            rows.append(cur); cur = w_
        else:
            cur = (cur + " " + w_).strip()
    rows.append(cur)
    lh = 84
    top = y - (len(rows) - 1) * lh / 2
    wmax = max(d.textlength(r, font=ITAL) for r in rows)
    rrect(d, (W / 2 - wmax / 2 - 36, top - 58, W / 2 + wmax / 2 + 36, top + (len(rows) - 1) * lh + 58), 30, (0, 0, 0, 150))
    for i, r in enumerate(rows):
        d.text((W / 2, top + i * lh), r, font=ITAL, fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0))
    if p < 1:
        L = L.resize((max(1, int(W * (0.92 + 0.08 * p))), max(1, int(H * (0.92 + 0.08 * p)))))
        L2 = Image.new("RGBA", (W, H), (0, 0, 0, 0)); L2.alpha_composite(L, ((W - L.width) // 2, (H - L.height) // 2)); L = L2
    img.alpha_composite(L)


def endcard(img, t):
    t0 = B["card"]
    if t < t0:
        return
    L, d = layer()
    p = pop(t, t0, 0.3)
    rrect(d, (90, 600, W - 90, 1120), 40, DARK + (230,))
    d.text((W / 2, 670), "REAL MATH", font=F(44), fill=GOLDY, anchor="mm")
    d.text((W / 2, 765), "Double a 5 gallon bucket", font=F(52), fill=WHITE, anchor="mm")
    d.text((W / 2, 835), "41 times and you get", font=F(52), fill=WHITE, anchor="mm")
    d.text((W / 2, 940), "11 TRILLION GAL", font=F(int(96 * (0.5 + 0.5 * p))), fill=(255, 140, 20), anchor="mm")
    d.text((W / 2, 1040), "Lake Mead holds ~9 trillion when full.", font=F(38), fill=(200, 200, 210), anchor="mm")
    if t >= t0 + 1.6:
        d.text((W / 2, 1240), "What should double next?", font=ITAL, fill=WHITE, anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
    img.alpha_composite(L)


def overlays(img, t):
    title(img, t)
    counter(img, t)
    for n in (8, 17, 24, 41):
        flash(img, t, tw(n) + 0.15, 0.12, 120, (255, 160, 40))
    stamp(img, t, 3.45, tw(4), "FACE FIRST", XRED, y=640, size=110, rot=-5)
    stamp(img, t, tw(8) + 0.1, tw(9), "AIR SUPPORT", XRED, y=640, size=104, rot=5)
    stamp(img, t, tw(15) + 0.1, tw(17) - 0.3, "BURIED", XRED, y=640, size=170, rot=-5)
    stamp(img, t, tw(21) + 0.1, tw(22) + 0.3, "SURF'S UP", (80, 200, 255), y=640, size=150, rot=-5)
    stamp(img, t, tw(41) + 0.2, B["loss"], "LAKE MEAD", (80, 200, 255), y=640, size=160, rot=5)
    stamp(img, t, B["cup"] + 0.2, B["card"], "1 CUP", (80, 200, 255), y=640, size=190, rot=-6)
    italic(img, t)
    endcard(img, t)


def frame(T):
    t = E.new_to_old(T)
    img = base_frame(t, T).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev32_{float(x):05.1f}.jpg", quality=85)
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
