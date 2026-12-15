import math
"""Ep57 compositor (all AI clips): renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
    hits = [s for s, e, w in WJ.get(lid, []) if w.lower().strip(".,!?'\"") == word.lower().strip(".,!?'\"")]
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
OV.CAP["start"] = 0.0; OV.CAP["y"] = 1420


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


GOLD_ = (245, 190, 40); RED_ = (225, 40, 40); WHITE = (255, 255, 255); NAVY = (14, 24, 58); SIL = (200, 205, 215); BLUE_ = (60, 130, 255)
ANCHOR = ("a1_open", "a2_out")


def shot_at(t):
    name = SHOTS[0][0]
    for n, s in SHOTS:
        if t >= s:
            name = n
    return name


def hook(img, t):
    """big top title over the anchor intro so scrollers get it instantly"""
    end = LS["01_scout"] - 0.1
    if t >= end:
        return
    a = fade(t, -1, end, 0.25)
    L_, d = layer()
    rows = [("COWBOYS", WHITE, 0.15, 120), ("VS A TEAM", WHITE, Wt("00_open", "play"), 96), ("OF BABIES", GOLD_, Wt("00_open", "babies,"), 130)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 150 + i * 125), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=14, stroke_fill=(0, 0, 0))
    if a < 1:
        L_.putalpha(L_.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L_)


TICK = "   BREAKING: COWBOYS AGREE TO PLAY A DAYCARE   •   BABIES ENTER UNDEFEATED AT 14-0   •   BABIES' COACH IS A SIPPY CUP   •   DALLAS FRONT OFFICE 'VERY CONFIDENT'   •   NAP TIME MOVED TO HALFTIME   •   NO BABIES WERE HURT. SEVERAL COWBOYS WERE.  "


def ticker(img, t):
    L_, d = layer()
    y0, y1 = 1838, 1906
    d.rectangle((0, y0, W, y1), fill=(10, 14, 32, 240))
    f = F(40)
    tw = d.textlength(TICK, font=f)
    x = W - (t * 230) % (tw + W)
    d.text((x, (y0 + y1) / 2), TICK, font=f, fill=WHITE, anchor="lm")
    d.text((x + tw + 0, (y0 + y1) / 2), TICK, font=f, fill=WHITE, anchor="lm")
    d.rectangle((0, y0, 210, y1), fill=RED_ + (255,))
    d.text((105, (y0 + y1) / 2), "BREAKING", font=F(38), fill=WHITE, anchor="mm")
    img.alpha_composite(L_)


def live_bug(img, t):
    if shot_at(t) in ANCHOR:
        return
    L_, d = layer()
    rrect(d, (40, 60, 170, 122), 12, RED_ + (255,))
    d.text((105, 91), "LIVE", font=F(40), fill=WHITE, anchor="mm")
    img.alpha_composite(L_)


def scoreboard(img, t):
    if not (Wt("02_kick", "touchdown,") <= t < LS["05_sim"] - 0.1):
        return
    bump = 1.0 + 0.25 * max(0.0, 1 - (t - Wt("02_kick", "touchdown,")) / 0.3)
    L_, d = layer()
    x0, x1, y0, y1 = W / 2 - 300, W / 2 + 300, 58, 158
    rrect(d, (x0, y0, x1, y1), 26, (12, 12, 16, 235), outline=(255, 255, 255, 255), width=5)
    rrect(d, (x0 + 10, y0 + 10, W / 2 - 5, y1 - 10), 18, (235, 120, 170, 255))
    rrect(d, (W / 2 + 5, y0 + 10, x1 - 10, y1 - 10), 18, NAVY + (255,))
    d.text((x0 + 34, (y0 + y1) / 2), "BABIES", font=F(46), fill=WHITE, anchor="lm")
    d.text((W / 2 - 34, (y0 + y1) / 2), "7", font=F(int(64 * bump)), fill=GOLD_, anchor="rm")
    d.text((W / 2 + 34, (y0 + y1) / 2), "DAL", font=F(46), fill=SIL, anchor="lm")
    d.text((x1 - 34, (y0 + y1) / 2), "0", font=F(64), fill=WHITE, anchor="rm")
    img.alpha_composite(L_)


def bar(d, y, lab, pct_dal, t0, t):
    u = clamp((t - t0) / 0.9); u = 1 - (1 - u) ** 3
    p = pct_dal * u
    d.text((90, y), lab, font=F(58), fill=WHITE, anchor="lm", stroke_width=6, stroke_fill=(0, 0, 0))
    bx0, bx1, by0, by1 = 90, W - 90, y + 50, y + 150
    rrect(d, (bx0, by0, bx1, by1), 24, (235, 120, 170, 255))
    if p > 0:
        rrect(d, (bx0, by0, bx0 + (bx1 - bx0) * p / 100.0, by1), 24, NAVY + (255,))
    d.text((bx0 + 30, (by0 + by1) / 2), f"DAL {int(round(p))}%", font=F(54), fill=WHITE, anchor="lm", stroke_width=5, stroke_fill=(0, 0, 0))
    d.text((bx1 - 30, (by0 + by1) / 2), f"BABIES {100 - int(round(p))}%", font=F(54), fill=WHITE, anchor="rm", stroke_width=5, stroke_fill=(0, 0, 0))


def sim_panel(img, t):
    t0, t1 = Wt("05_sim", "so") - 0.05, LS["07_out"] - 0.1
    if not (t0 <= t < t1):
        return
    a = fade(t, t0, t1, 0.2)
    L_, d = layer()
    d.rectangle((0, 0, W, H), fill=(5, 8, 20, int(150 * a)))
    p = pop(t, Wt("05_sim", "simmed"), 0.3)
    if p > 0:
        d.text((W / 2, 330), "10,000", font=F(int(190 * (0.5 + 0.5 * p))), fill=GOLD_, anchor="mm", stroke_width=14, stroke_fill=(0, 0, 0))
        d.text((W / 2, 470), "SIMULATIONS", font=F(int(84 * (0.5 + 0.5 * p))), fill=WHITE, anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0))
    if t >= Wt("05_sim", "regular"):
        bar(d, 640, "REGULAR SEASON", 61, Wt("05_sim", "cowboys"), t)
    if t >= Wt("06_twist", "playoffs?"):
        bar(d, 900, "PLAYOFFS", 12, Wt("06_twist", "twelve"), t)
    if a < 1:
        L_.putalpha(L_.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L_)


def overlays(img, t):
    hook(img, t)
    live_bug(img, t)
    scoreboard(img, t)
    card(img, t, Wt("01_scout", "average") - 0.1, LS["02_kick"] - 0.15, "SCOUTING REPORT: BABIES", (235, 120, 170),
         [(Wt("01_scout", "height?"), "AVG HEIGHT", "2'1\""), (Wt("01_scout", "dash?"), "40-YD DASH", "9:00.00"),
          (Wt("01_scout", "fourteen"), "RECORD", "14-0")], y=200)
    stamp(img, t, Wt("02_kick", "nobody"), Wt("02_kick", "touchdown,") - 0.05, "NO TACKLE", WHITE, y=560, size=150, rot=-4)
    stamp(img, t, Wt("02_kick", "touchdown,"), LS["03_qb"] - 0.15, "TOUCHDOWN BABIES", (235, 120, 170), y=560, size=105, rot=4)
    stamp(img, t, Wt("03_qb", "bites"), Wt("03_qb", "down!") - 0.05, "ANKLE BITER", RED_, y=420, size=130, rot=-4)
    stamp(img, t, Wt("03_qb", "quarterback", 1) - 0.1, LS["04_half"] - 0.15, "QB IS CRYING", BLUE_, y=420, size=130, rot=4)
    stamp(img, t, Wt("04_half", "diaper"), Wt("04_half", "it") - 0.05, "DIAPER TIMEOUT", GOLD_, y=420, size=120, rot=-4)
    stamp(img, t, Wt("04_half", "playoff"), LS["05_sim"] - 0.15, "SMELLS LIKE JANUARY", (120, 200, 80), y=420, size=100, rot=4)
    sim_panel(img, t)
    stamp(img, t, Wt("06_twist", "dallas,"), LS["07_out"] - 0.15, "IT'S DALLAS BABY", RED_, y=1230, size=110, rot=-4)
    stamp(img, t, Wt("07_out", "contracts."), Wt("07_out", "back") - 0.05, "SIGNED", GOLD_, y=420, size=170, rot=-4)
    stamp(img, t, Wt("07_out", "god"), DUR, "GOD HELP US", RED_, y=420, size=130, rot=4)
    ticker(img, t)


def frame(T):
    t = E.new_to_old(T)
    img = base_frame(t, T).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev57_{float(x):05.1f}.jpg", quality=85)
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
