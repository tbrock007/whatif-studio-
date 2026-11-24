"""Ep27 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
SHOTS = [(n, B[k] if k else 0.0) for n, k in (("s01_hook", None), ("s02_deck", "s02"), ("s03_half", "s03"), ("s04_q4", "s04"), ("s05_ring", "s05"))]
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
    if t >= 4.35:
        return
    a = fade(t, -1, 4.35, 0.25)
    L, d = layer()
    rows = [("WHAT IF EVERY", WHITE, 0.15, 92), ("TOUCHDOWN SHRANK", GOLDY, 0.9, 88), ("THE STADIUM 10%?", (90, 220, 120), 2.4, 92)]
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


STEPS = [("td1", 1), ("s02", 2), ("s73", 3), ("s03", 8), ("s39", 9), ("s04", 21), ("s10", 22), ("falling", 23), ("s05", 43), ("s1", 44)]


def tds(t):
    n, tk = 0, -9
    for k, v in STEPS:
        if t >= B[k]:
            n, tk = v, B[k]
    return n, tk


def counter(img, t):
    if t < 4.35 or t >= B["hfs2"]:
        return
    n, tk = tds(t)
    pct = 100 * 0.9 ** n
    if t >= B["finger"]:
        pct = 0.04 if t >= B["ring"] else 100 * math.exp(math.log(0.9 ** 44) + (math.log(0.0006) - math.log(0.9 ** 44)) * clamp((t - B["finger"]) / (B["ring"] - B["finger"])))
    L, d = layer()
    x0, y0 = W - 400, 150
    rrect(d, (x0, y0, x0 + 340, y0 + 190), 26, DARK + (225,))
    d.text((x0 + 170, y0 + 38), "STADIUM", font=F(38), fill=WHITE, anchor="mm")
    hot = 0 <= t - tk < 0.5
    txt = f"{pct:.0f}%" if pct >= 9.5 else (f"{pct:.1f}%" if pct >= 0.95 else f"{pct:.2f}%")
    col = (90, 220, 120) if pct > 60 else (GOLDY if pct > 20 else XRED)
    d.text((x0 + 170, y0 + 100), txt, font=F(int(76 * (1.25 if hot else 1.0))), fill=col, anchor="mm")
    d.text((x0 + 170, y0 + 160), f"TD {n}", font=F(36), fill=WHITE, anchor="mm")
    img.alpha_composite(L)


def overlays(img, t):
    title(img, t)
    counter(img, t)
    for k in ("td1", "s73", "s39", "s10", "falling", "s1"):
        flash(img, t, B[k], 0.12, 120)
    stamp(img, t, B["td1"], B["notices"], "TOUCHDOWN", GOLDY, y=560, size=140, rot=-5)
    stamp(img, t, B["notices"], B["s02"], "NOBODY NOTICED", WHITE_, y=560, size=104, rot=4)
    tag(img, t, B["upper"], B["folds"], "UPPER DECK", WHITE_, (W / 2, 360), size=58)
    stamp(img, t, B["folds"] + 0.3, B["sandwich"], "CRUNCH", XRED, y=560, size=180, rot=-6)
    stamp(img, t, B["sandwich"] + 0.9, B["hfs1"] - 0.03, "FAN SANDWICH", GOLDY, y=560, size=120, rot=5)
    brilliant(img, t, B["hfs1"], B["s03"])
    tag(img, t, B["forty"] + 0.3, B["quits"], "40 YARD FIELD", WHITE_, (W / 2, 360), size=58)
    stamp(img, t, B["quits"] + 0.6, B["show"], "PUNTER QUIT", XRED, y=560, size=124, rot=-5)
    tag(img, t, B["show"] + 0.3, B["tiny"], "HALFTIME SHOW", (240, 90, 160), (W / 2, 360), size=58)
    brilliant(img, t, B["tiny"], B["s04"])
    stamp(img, t, B["wedged"] + 0.8, B["ref"], "STUCK", XRED, y=560, size=170, rot=6)
    tag(img, t, B["ref"] + 0.2, B["falling"] - 0.4, "REF: PARKING LOT", WHITE_, (W / 2, 360), size=56)
    stamp(img, t, B["falling"] + 0.4, B["wtf"] - 0.03, "TOUCHDOWN", GOLDY, y=560, size=140, rot=-5)
    brilliant(img, t, B["wtf"], B["s05"])
    stamp(img, t, B["ring"] + 0.2, B["pocket"], "STADIUM RING", GOLDY, y=520, size=112, rot=-4)
    stamp(img, t, B["pocket"] + 0.8, B["sixty"], "POCKET STADIUM", GOLDY, y=560, size=104, rot=5)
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
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev27_{float(x):05.1f}.jpg", quality=85)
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
