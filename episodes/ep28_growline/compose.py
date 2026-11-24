"""Ep28 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
SHOTS = [("s01_p0", 0.0)] + [(f"s0{k + 1}_p{k}", B[f"e{k}"]) for k in range(1, 8)] + [("s09_outro", B["e8"])]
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
    rows = [("WHAT IF THE PACKERS O-LINE", WHITE, 0.1, 62), ("GREW 10%", GOLDY, 0.6, 110), ("ON EVERY BEAT?", (90, 220, 120), 1.2, 96)]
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


def ptime(k, lb):
    return B["t0"] + (k * B["beats_per_play"] + lb) * BT


def scale_at(t):
    g = (t - B["t0"]) / BT - B["grow_from"]
    N = B["plays"] * B["beats_per_play"] - B["grow_from"]
    if g < 0:
        return 1.0
    if g >= N:
        return B["rate"] ** N
    n, fr = int(g), g - int(g)
    return B["rate"] ** (n + min(1.0, fr / 0.22))


CMP = [(1250, "EMPIRE STATE BUILDING"), (1083, "THE EIFFEL TOWER"), (605, "THE SPACE NEEDLE"), (305, "STATUE OF LIBERTY"),
       (100, "A 10-STORY BUILDING"), (45, "AN NFL GOALPOST"), (18, "A GIRAFFE"), (10, "A BASKETBALL HOOP")]


def hfmt(ft):
    if ft < 20:
        i = int(round(ft * 12)); return f"{i // 12}' {i % 12}\""
    return f"{int(round(ft)):,} ft"


def counter(img, t):
    if t < 3.4:
        return
    ft = 6.4167 * scale_at(t)
    L, d = layer()
    x0, y0 = 60, 150
    rrect(d, (x0, y0, x0 + 500, y0 + 260), 26, DARK + (215,))
    d.text((x0 + 30, y0 + 22), "O-LINE HEIGHT", font=F(34), fill=(200, 200, 210))
    d.text((x0 + 30, y0 + 62), hfmt(ft), font=F(78), fill=GOLDY)
    cmp_ = next((n for h, n in CMP if ft >= h), "AN NFL LINEMAN")
    d.text((x0 + 30, y0 + 160), "TALLER THAN" if ft >= 10 else "SIZE OF", font=F(30), fill=(200, 200, 210))
    d.text((x0 + 30, y0 + 192), cmp_, font=F(38 if len(cmp_) < 18 else 32), fill=WHITE)
    n = sum(1 for k in range(B["plays"]) if t >= ptime(k, B["sack"]))
    hot = any(0 <= t - ptime(k, B["sack"]) < 0.45 for k in range(B["plays"]))
    x1 = W - 360
    rrect(d, (x1, y0, x1 + 300, y0 + 160), 26, DARK + (215,))
    d.text((x1 + 150, y0 + 40), "LOVE SACKED", font=F(34), fill=(200, 200, 210), anchor="mm")
    d.text((x1 + 150, y0 + 105), str(n), font=F(int(84 * (1.3 if hot else 1.0))), fill=XRED, anchor="mm")
    img.alpha_composite(L)


LINES = {0: "Normal size. Jordan Love, sacked.",
         1: "Taller than a basketball hoop. Still sacked.",
         2: "Giraffe tall. He ran right through their fucking legs.",
         3: "Taller than the goalposts. Sack.",
         4: "Ten stories of offensive line. Sack.",
         5: "Twenty stories tall. Sacked AGAIN.",
         6: "Taller than the Statue of Liberty. They didn't even see him.",
         7: "Almost Eiffel Tower tall. Still a fucking sack."}
NOW = {1: "Already taller than anyone in the NFL.",
       2: "Now almost as tall as a giraffe.",
       3: "Now taller than a three-story house.",
       4: "Now taller than the goalposts.",
       5: "Now 16 stories tall.",
       6: "Now taller than the Statue of Liberty.",
       7: "Now taller than the Space Needle."}


def caption_at(t):
    """one line at a time, cut on the beat, held until the next one (pop-star style)"""
    evs = [(B["t0"], "Every beat, the O-line gets 10% bigger.")]
    for k in range(B["plays"]):
        if k in NOW:
            evs.append((ptime(k, B["snap"]), NOW[k]))
        evs.append((ptime(k, B["sack"]), LINES[k]))
    cur = None
    for t0, txt in evs:
        if t >= t0:
            cur = (t0, txt)
    if cur is None or t >= B["e8"] + 0.3:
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


def endcard(img, t):
    t0 = B["e8"] + 0.3
    if t < t0:
        return
    L, d = layer()
    p = pop(t, t0, 0.3)
    rrect(d, (90, 620, W - 90, 1100), 40, DARK + (230,))
    d.text((W / 2, 690), "REAL STAT", font=F(44), fill=GOLDY, anchor="mm")
    d.text((W / 2, 790), "The Packers allowed", font=F(56), fill=WHITE, anchor="mm")
    d.text((W / 2, 880), "8 SACKS", font=F(int(110 * (0.5 + 0.5 * p))), fill=XRED, anchor="mm")
    d.text((W / 2, 975), "in ONE game vs Minnesota", font=F(52), fill=WHITE, anchor="mm")
    d.text((W / 2, 1045), "this November.", font=F(44), fill=(200, 200, 210), anchor="mm")
    if t >= t0 + 1.6:
        d.text((W / 2, 1230), "How big do they need to be?", font=ITAL, fill=WHITE, anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
    img.alpha_composite(L)


def overlays(img, t):
    title(img, t)
    counter(img, t)
    for k in range(B["plays"]):
        tk = ptime(k, B["sack"])
        flash(img, t, tk, 0.12, 140)
        stamp(img, t, tk, tk + 0.75, "SACK!", XRED, y=640, size=190, rot=(-6 if k % 2 else 6))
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
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev28_{float(x):05.1f}.jpg", quality=85)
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
