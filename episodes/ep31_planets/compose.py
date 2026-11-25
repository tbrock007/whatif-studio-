"""Ep31 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
SHOTS = [(n, B[k] if k else 0.0) for n, k in (("s01_moon", None), ("s02_float", "s02"), ("s03_mars", "s03"), ("s04_jup", "s04"), ("s05_sun", "s05"), ("s06_goose", "s06"))]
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
    if t >= 3.9:
        return
    a = fade(t, -1, 3.9, 0.25)
    L, d = layer()
    rows = [("WHAT IF EVERY QUARTER", WHITE, 0.15, 80), ("WAS ON A DIFFERENT", GOLDY, 1.0, 82), ("PLANET?", (90, 220, 120), 2.2, 120)]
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


Q = [("s01", "THE MOON", "0.17 g", "303 YDS", "27 SEC", (200, 200, 210)),
     ("s03", "MARS", "0.38 g", "132 YDS", "12 SEC", (255, 130, 70)),
     ("s04", "JUPITER", "2.53 g", "20 YDS", "1.8 SEC", (230, 180, 120)),
     ("s05", "THE SUN", "28 g", "6 FEET", "0.2 SEC", (255, 170, 30)),
     ("s06", "THE SUN", "28 g", "6 FEET", "0.2 SEC", (255, 170, 30))]


def quarter(t):
    cur = Q[0]
    for q in Q:
        k = q[0]
        if k == "s01" or t >= B[k]:
            cur = q
    return cur


def counter(img, t):
    if t < 3.7:
        return
    _, name, g, punt, hang, col = quarter(t)
    L, d = layer()
    d.text((W / 2, 175), name, font=F(88), fill=col, anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
    x0, y0 = 60, 240
    rrect(d, (x0, y0, W - 60, y0 + 150), 26, DARK + (215,))
    cols = [("GRAVITY", g), ("PUNT", punt), ("HANG TIME", hang)]
    for i, (lab, val) in enumerate(cols):
        cx = x0 + (W - 120) * (i + 0.5) / 3
        d.text((cx, y0 + 40), lab, font=F(30), fill=(200, 200, 210), anchor="mm")
        d.text((cx, y0 + 100), val, font=F(54), fill=GOLDY if i else WHITE, anchor="mm")
    img.alpha_composite(L)


def overlays(img, t):
    title(img, t)
    counter(img, t)
    stamp(img, t, B["kick1"] + 0.3, B["hfs1"] - 0.05, "300 YD PUNT", GOLDY, y=640, size=130, rot=-5)
    brilliant(img, t, B["hfs1"], B["s02"])
    stamp(img, t, B["jump"] + 0.4, B["lbmiss"], "18 FT VERTICAL", GOLDY, y=640, size=110, rot=5)
    stamp(img, t, B["lbmiss"] + 1.0, B["s03"], "SEE YOU", XRED, y=640, size=170, rot=-5)
    stamp(img, t, B["kick2"] + 0.3, B["sky"], "130 YDS", (80, 200, 255), y=640, size=170, rot=5)
    stamp(img, t, B["nose"], B["mars_s"] - 0.05, "NOSEBLEEDS", XRED, y=640, size=130, rot=-5)
    brilliant(img, t, B["mars_s"], B["s04"])
    stamp(img, t, B["weigh"], B["kick3"], "633 LB LINEMEN", (230, 180, 120), y=640, size=110, rot=5)
    stamp(img, t, B["kick3"] + 0.9, B["crawl"], "THUD", XRED, y=640, size=190, rot=-6)
    brilliant(img, t, B["wtf"], B["s05"])
    stamp(img, t, B["helmet"], B["kick4"], "140 LB HELMET", (80, 200, 255), y=640, size=118, rot=-5)
    stamp(img, t, B["kick4"] + 0.3, B["flat"], "6 FEET", (80, 200, 255), y=640, size=180, rot=6)
    stamp(img, t, B["flat"], B["fire"], "PANCAKES", (80, 200, 255), y=640, size=150, rot=-5)
    brilliant(img, t, B["deg"], B["s06"])
    stamp(img, t, B["td"], B["hfs2"] - 0.05, "TOUCHDOWN", (80, 200, 255), y=640, size=140, rot=5)
    brilliant(img, t, B["hfs2"], DUR + 1, small=True)


def frame(T):
    t = E.new_to_old(T)
    img = base_frame(t, T).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev31_{float(x):05.1f}.jpg", quality=85)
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
