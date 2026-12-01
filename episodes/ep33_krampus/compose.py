"""Ep33 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
SHOTS = [(n, B[k] if k else 0.0) for n, k in (("s01_dash", None), ("s02_bench", "s02"), ("s03_vert", "s03"), ("s04_scout", "s04"), ("s05_draft", "s05"))]
SHOUT = ("_hfs", "_s")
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
    if t >= 2.6:
        return
    a = fade(t, -1, 2.6, 0.25)
    L, d = layer()
    rows = [("WHAT IF KRAMPUS", (235, 60, 50), 0.15, 104), ("WENT TO THE", WHITE, 0.9, 82), ("NFL COMBINE?", GOLDY, 1.5, 112)]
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
    y0 = 560
    cols = [WHITE, GOLDY, XRED, WHITE]
    n5 = len(words) >= 5
    if n5:
        sz *= 0.85
    for i, (tw, w) in enumerate(words[:5]):
        if t < tw - 0.03:
            continue
        sc = 1.9 - 0.9 * min(1, (t - tw + 0.03) / 0.1)
        jx = 9 * math.sin(t * 63 + i) if t - tw < 0.5 else 0
        size = min(190 if len(words) < 5 else 140, 1700 / max(4, len(w))) * sc * sz
        d.text((W / 2 + jx, y0 + i * (170 if len(words) < 4 else (150 if len(words) == 4 else 140)) * sz), w, font=F(int(size)), fill=cols[i % 3], anchor="mm", stroke_width=int(15 * sc * sz), stroke_fill=(0, 0, 0))
    L = L.rotate(-4 if not small else 3, center=(W / 2, y0 + 175))
    if a < 1:
        L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L)


def flash(img, t, t0, dur=0.2, peak=230, col=(255, 255, 255)):
    if t0 <= t < t0 + dur:
        a = int(peak * (1 - (t - t0) / dur))
        img.alpha_composite(Image.new("RGBA", img.size, col + (a,)))


RES = [("40 YARD", "fin", "2.1 SEC"), ("BENCH", "krep", "4 LINEMEN"), ("VERTICAL", "peak", "48 FT"), ("INTERVIEW", "stuff", "BAGGED HIM")]


def results(img, t):
    """combine results card: each drill fills in the moment he does it"""
    if t < 2.6:
        return
    L, d = layer()
    x0, y0 = 60, 150
    rrect(d, (x0, y0, W - 60, y0 + 250), 26, DARK + (215,))
    d.text((W / 2, y0 + 36), "COMBINE RESULTS", font=F(36), fill=(235, 60, 50), anchor="mm")
    for i, (lab, k, val) in enumerate(RES):
        cx = x0 + (W - 120) * ((i % 2) + 0.5) / 2; cy = y0 + 100 + (i // 2) * 95
        d.text((cx, cy - 20), lab, font=F(28), fill=(200, 200, 210), anchor="mm")
        if t >= B[k]:
            p = pop(t, B[k], 0.25)
            d.text((cx, cy + 22), val, font=F(int(48 * (0.5 + 0.5 * p))), fill=GOLDY, anchor="mm")
        else:
            d.text((cx, cy + 22), "--", font=F(48), fill=(120, 120, 130), anchor="mm")
    img.alpha_composite(L)


BLUE = (80, 200, 255)


def overlays(img, t):
    title(img, t)
    results(img, t)
    stamp(img, t, B["fin"], B["hfs1"] - 0.05, "2.1 SEC", XRED, y=640, size=190, rot=-5)
    brilliant(img, t, B["hfs1"], B["s02"])
    stamp(img, t, B["krep"] + 0.3, B["putdown"] - 0.1, "4 LINEMEN", XRED, y=640, size=150, rot=5)
    brilliant(img, t, B["putdown"], B["s03"])
    stamp(img, t, B["peak"], B["peak"] + 1.8, "48 FEET", XRED, y=640, size=170, rot=-5)
    brilliant(img, t, B["wtf"], B["s04"])
    stamp(img, t, B["stuff"] + 0.25, B["ate"] - 0.1, "BAGGED", XRED, y=640, size=190, rot=6)
    brilliant(img, t, B["ate"], B["s05"])
    stamp(img, t, B["climb"] + 0.3, B["climb"] + 1.2, "HE'S OUT", XRED, y=640, size=160, rot=-5)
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
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev33_{float(x):05.1f}.jpg", quality=85)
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
