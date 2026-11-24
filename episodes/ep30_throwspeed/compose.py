"""Ep30 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
SHOTS = [(n, B[k] if k else 0.0) for n, k in (("s01_a1", None), ("s02_a2", "k8"), ("s03_b", "k15"), ("s04_c", "k24"), ("s05_boom", "k27"),
                                                 ("s06_d", "k28"), ("s07_e", "k44"), ("s08_orbit", "k60"), ("s09_later", "later"))]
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
    rows = [("WHAT IF A QB THREW", WHITE, 0.1, 84), ("10% HARDER", GOLDY, 0.6, 110), ("EVERY PASS?", (90, 220, 120), 1.2, 100)]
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


def ti(i):
    return B["t0"] + i * BT


def mph_at(t):
    i = int(max(0, min(B["throws"] - 1, (t - B["t0"]) / BT + 0.5)))
    return B["v0"] * B["rate"] ** i, i


CMP = [(17500, "ORBITAL SPEED"), (3836, "MACH 5"), (2200, "AN SR-71 BLACKBIRD"), (1700, "A RIFLE BULLET"), (767, "THE SPEED OF SOUND"),
       (570, "A BOEING 747"), (230, "AN F1 CAR"), (100, "A 100 MPH FASTBALL"), (70, "A CHEETAH")]


def counter(img, t):
    if t < 3.4 or t >= B["later"]:
        return
    v, i = mph_at(t)
    L, d = layer()
    x0, y0 = 60, 150
    rrect(d, (x0, y0, x0 + 520, y0 + 260), 26, DARK + (215,))
    d.text((x0 + 30, y0 + 22), "BALL SPEED", font=F(34), fill=(200, 200, 210))
    col = GOLDY if v < 767 else ((255, 120, 30) if v < 3836 else XRED)
    d.text((x0 + 30, y0 + 62), f"{int(round(v)):,} mph", font=F(78), fill=col)
    cmp_ = next((n for h, n in CMP if v >= h), "A NORMAL NFL THROW")
    d.text((x0 + 30, y0 + 160), "FASTER THAN" if v >= 70 else "SAME AS", font=F(30), fill=(200, 200, 210))
    d.text((x0 + 30, y0 + 196), cmp_, font=F(38 if len(cmp_) < 18 else 32), fill=WHITE)
    x1 = W - 300
    rrect(d, (x1, y0, x1 + 240, y0 + 160), 26, DARK + (215,))
    d.text((x1 + 120, y0 + 40), "PASS", font=F(34), fill=(200, 200, 210), anchor="mm")
    d.text((x1 + 120, y0 + 105), f"#{i + 1}", font=F(72), fill=WHITE, anchor="mm")
    img.alpha_composite(L)


EVENTS = [(1.2, "Every pass, he throws 10% harder."),
          (ti(2), "Faster than a cheetah."),
          (ti(6), "Faster than a 100 mph fastball."),
          (ti(10), "His receiver's hands are fucked."),
          (ti(15), "F1 car speed. He's catching it with his whole fucking body."),
          (ti(24), "747 speed. Receivers are now in the stands."),
          (ti(27), "Speed of sound. SONIC BOOM."),
          (ti(30), "Nobody is catching that shit."),
          (ti(36), "Faster than a rifle bullet. Straight through the fucking stadium."),
          (ti(44), "Mach 5. The ball is on fire."),
          (ti(52), "His glove is on fire. He keeps throwing."),
          (ti(60), "18,269 mph. That is orbital speed."),
          (B["later"] + 1.0, "It went all the way around the Earth."),
          (B["bonk"] + 0.4, "Right in the back of his fucking head.")]


def caption_at(t):
    cur = None
    for t0, txt in EVENTS:
        if t >= t0:
            cur = (t0, txt)
    if cur is None or t >= B["card"]:
        return None
    if B["later"] <= t < B["later"] + 1.0:
        return None
    return cur


def italic(img, t, y=1185):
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


def later_card(img, t):
    t0 = B["later"]
    if not (t0 <= t < t0 + 1.0):
        return
    L, d = layer()
    a = min(1.0, (t - t0) / 0.1, (t0 + 1.0 - t) / 0.15)
    d.rectangle((0, 0, W, H), fill=(0, 0, 0, int(235 * a)))
    d.text((W / 2, H / 2), "90 MINUTES LATER", font=ITAL, fill=(255, 255, 255, int(255 * a)), anchor="mm")
    img.alpha_composite(L)


def endcard(img, t):
    t0 = B["card"]
    if t < t0:
        return
    L, d = layer()
    p = pop(t, t0, 0.3)
    rrect(d, (90, 620, W - 90, 1110), 40, DARK + (230,))
    d.text((W / 2, 690), "REAL PHYSICS", font=F(44), fill=GOLDY, anchor="mm")
    d.text((W / 2, 790), "At 17,500 mph, one lap", font=F(54), fill=WHITE, anchor="mm")
    d.text((W / 2, 865), "around Earth takes", font=F(54), fill=WHITE, anchor="mm")
    d.text((W / 2, 975), "~90 MINUTES", font=F(int(104 * (0.5 + 0.5 * p))), fill=XRED, anchor="mm")
    d.text((W / 2, 1060), "(that's how the ISS orbits)", font=F(38), fill=(200, 200, 210), anchor="mm")
    if t >= t0 + 1.6:
        d.text((W / 2, 1240), "What should he throw next?", font=ITAL, fill=WHITE, anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
    img.alpha_composite(L)


def overlays(img, t):
    title(img, t)
    counter(img, t)
    flash(img, t, ti(27) + 0.15, 0.2, 230)
    stamp(img, t, ti(27) + 0.15, ti(28) + 0.3, "SONIC BOOM", XRED, y=640, size=150, rot=-6)
    stamp(img, t, ti(60) + 0.15, B["later"], "ORBIT", (255, 120, 30), y=640, size=190, rot=5)
    stamp(img, t, B["bonk"], B["bonk"] + 0.9, "BONK", XRED, y=640, size=200, rot=-6)
    flash(img, t, B["bonk"], 0.15, 180)
    later_card(img, t)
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
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev30_{float(x):05.1f}.jpg", quality=85)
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
