"""Ep25 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
SHOTS = [("s01_rule", 0.0), ("s02_cheese", B["s02"]), ("s03_count", B["s03"]), ("s04_ice", B["s04"]), ("s05_fans", B["s05"]),
         ("s06_gm", B["s06"]), ("s07_draft", B["s07"])]
OV.CAP["start"] = 4.95; OV.CAP["y"] = 1420


def word_chunks(max_words=2):
    """captions from the real word timestamps; the FUCKING BRILLIANT shouts are left to the stamp"""
    words = []
    for ln in TM:
        if ln["id"].endswith("_hfs"):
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
    if t >= 4.9:
        return
    a = fade(t, -1, 4.9, 0.25)
    L, d = layer()
    rows = [("WHAT IF THE PACKERS", WHITE, 0.1, 88), ("KILLED THEIR O-LINE", GOLDY, 1.1, 92), ("FOR A DISASTER DRAFT?", (90, 220, 120), 2.3, 84)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 330 + i * 145), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    if a < 1:
        L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L)


HFS = {}                                                     # shout start -> [(word time, word)]
for ln in TM:
    if ln["id"].endswith("_hfs"):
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


def yardage(img, t):
    t0, t1 = B["yards"] - 0.1, B["fb1"] - 0.1
    if not (t0 <= t < t1):
        return
    L, d = layer()
    p = ease_out_back(clamp((t - t0) / 0.3))
    yd = int(400 * clamp((t - t0) / 0.7))
    x0, y0 = W / 2 - 230, int(-260 + 470 * p)
    rrect(d, (x0, y0, x0 + 460, y0 + 210), 30, DARK + (230,))
    d.text((W / 2, y0 + 90), f"{yd}", font=F(120), fill=GOLDY, anchor="mm")
    d.text((W / 2, y0 + 170), "YARDS", font=F(48), fill=WHITE, anchor="mm")
    img.alpha_composite(L)


def fuel(img, t):
    t0, t1 = B["gas"] - 0.05, B["go"]
    if not (t0 <= t < t1):
        return
    L, d = layer()
    cx, cy, R = W / 2, 620, 230
    p = pop(t, t0, 0.25)
    rrect(d, (cx - R - 30, cy - R - 30, cx + R + 30, cy + 90), 40, DARK + (int(230 * p),))
    for k in range(11):
        a = math.radians(200 - k * 22)
        r0, r1 = R - 34, R - 6
        d.line((cx + r0 * math.cos(a), cy - r0 * math.sin(a), cx + r1 * math.cos(a), cy - r1 * math.sin(a)), fill=WHITE, width=8)
    d.text((cx - R + 40, cy + 35), "E", font=F(60), fill=XRED, anchor="mm"); d.text((cx + R - 40, cy + 35), "F", font=F(60), fill=GRN, anchor="mm")
    u = clamp((t - t0 - 0.15) / 0.5); u = 1 - (1 - u) ** 3
    a = math.radians(200 - 220 * u + 3 * math.sin(t * 40) * u)
    d.line((cx, cy, cx + (R - 50) * math.cos(a), cy - (R - 50) * math.sin(a)), fill=(255, 200, 30), width=14)
    d.ellipse((cx - 24, cy - 24, cx + 24, cy + 24), fill=WHITE)
    d.text((cx, cy - 95), "FUEL", font=F(50), fill=WHITE, anchor="mm")
    img.alpha_composite(L)


VMAX, ACC = 45.0, 75.0


def mph(t):
    a = max(0.0, t - B["go"])
    if t >= B["launch"]:
        return 200
    return int(round(min(VMAX, ACC * a) / VMAX * 200))


def speedo(img, t):
    if not (B["go"] <= t < B["launch"] + 0.4) or B["fb3"] - 0.1 <= t < B["s05"]:
        return
    L, d = layer()
    x0, y0 = W - 330, 150
    rrect(d, (x0, y0, x0 + 270, y0 + 170), 26, DARK + (225,))
    v = mph(t)
    d.text((x0 + 135, y0 + 72), str(v), font=F(96), fill=XRED if v > 150 else WHITE, anchor="mm")
    d.text((x0 + 135, y0 + 140), "MPH", font=F(36), fill=GOLDY, anchor="mm")
    img.alpha_composite(L)


def flash(img, t, t0, dur=0.2, peak=230, col=(255, 255, 255)):
    if t0 <= t < t0 + dur:
        a = int(peak * (1 - (t - t0) / dur))
        img.alpha_composite(Image.new("RGBA", img.size, col + (a,)))


GREENY = (60, 200, 110)


def landings():
    return [B["jump0"] + i * 0.36 + 0.55 for i in range(9)]


def dead(t):
    """the running body count, and whether it has just been overruled"""
    if t < B["s02"]:
        return None
    if t < B["s04"]:
        return sum(1 for x in landings() if t >= x)
    if t < B["hit"] + 0.2:
        return 9
    if t < B["boom"] + 0.15:
        return 14
    if t < B["commish"] + 0.3:
        return 16
    if t < B["splash"]:
        return 14
    if t < B["s07"]:
        return 15
    return None


def counter(img, t):
    n = dead(t)
    if n is None:
        return
    L, d = layer()
    x0, y0 = W - 360, 150
    hot = (t >= B["boom"] + 0.15 and t < B["commish"] + 0.3)
    rrect(d, (x0, y0, x0 + 300, y0 + 150), 26, DARK + (225,))
    d.text((x0 + 150, y0 + 42), "DEAD", font=F(40), fill=WHITE, anchor="mm")
    col = XRED if n < 15 else GREENY
    if hot:
        col = GOLDY
    d.text((x0 + 150, y0 + 105), f"{n}/15", font=F(78), fill=col, anchor="mm")
    if B["commish"] + 0.3 <= t < B["s06"] and B["s05"] <= t:
        d.line((x0 + 40, y0 + 130, x0 + 260, y0 + 20), fill=XRED, width=10)
    img.alpha_composite(L)


def rulecard(img, t):
    t0, t1 = B["rule"], B["s02"] - 0.1
    if not (t0 <= t < t1):
        return
    L, d = layer()
    p = ease_out_back(clamp((t - t0) / 0.3))
    y0 = int(-300 + 560 * p)
    rrect(d, (90, y0, W - 90, y0 + 300), 30, (250, 246, 235, 240))
    d.text((W / 2, y0 + 55), "NFL DISASTER RULE", font=F(54), fill=XRED, anchor="mm")
    d.text((W / 2, y0 + 140), "15+ PLAYERS DIE", font=F(76), fill=DARK, anchor="mm")
    if t >= B["team"] - 0.3:
        d.text((W / 2, y0 + 230), "= BRAND NEW TEAM", font=F(64), fill=(30, 140, 70), anchor="mm")
    img.alpha_composite(L)


def overlays(img, t):
    title(img, t)
    rulecard(img, t)
    counter(img, t)
    tag(img, t, B["lures"], B["tsunami"], "FREE NACHOS", GOLDY, (W / 2, 330), size=58)
    flash(img, t, B["tsunami"], 0.15, 160, (255, 200, 60))
    stamp(img, t, B["tsunami"], B["fb1"] - 0.05, "CHEESE TSUNAMI", (255, 150, 20), y=560, size=120, rot=-6)
    brilliant(img, t, B["fb1"], B["s03"])
    stamp(img, t, B["near"], B["fuck"], "NEAR DISASTER", XRED, y=560, size=120, rot=5)
    stamp(img, t, B["fuck"], B["s04"], "NO DRAFT", XRED, y=560, size=150, rot=-5)
    tag(img, t, B["s04"] + 0.3, B["cracks"], "LAKE MICHIGAN", WHITE_, (W / 2, 330), size=56)
    tag(img, t, B["cracks"], B["fire"], "BRATWURST CANNON", GOLDY, (W / 2, 330), size=56)
    flash(img, t, B["hit"], 0.15, 200)
    stamp(img, t, B["hit"], B["fourteen"], "KABRAT", XRED, y=560, size=170, rot=6)
    brilliant(img, t, B["fb3"], B["s05"])
    flash(img, t, B["boom"], 0.22, 240, (255, 220, 120))
    stamp(img, t, B["boom"], B["commish"], "BOOM", XRED, y=560, size=220, rot=-7)
    stamp(img, t, B["commish"] + 0.3, B["fb4"], "FANS DON'T COUNT", WHITE_, y=560, size=110, rot=4)
    brilliant(img, t, B["fb4"], B["s06"])
    stamp(img, t, B["signs"], B["run"], "1-DAY CONTRACT", GOLDY, y=560, size=120, rot=-5)
    stamp(img, t, B["jump"], B["splash"], "CANNONBALL", WHITE_, y=520, size=140, rot=5)
    flash(img, t, B["splash"], 0.15, 150, (255, 200, 60))
    stamp(img, t, B["draft"], B["s07"], "DISASTER DRAFT!", GREENY, y=560, size=120, rot=-6)
    stamp(img, t, B["goose"], B["play"], "THE GOOSE", GOLDY, y=520, size=170, rot=6)
    stamp(img, t, B["tackle"], B["sb"], "CAN'T TACKLE A GHOST", WHITE_, y=520, size=90, rot=-4)
    stamp(img, t, B["sb"], B["fb5"], "SUPER BOWL CHAMPS", GOLDY, y=520, size=110, rot=5)
    brilliant(img, t, B["fb5"], DUR + 1, small=True)


def frame(T):
    t = E.new_to_old(T)
    img = base_frame(t, T).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev25_{float(x):05.1f}.jpg", quality=85)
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
