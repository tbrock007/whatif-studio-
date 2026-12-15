import math
"""Ep58 compositor (all AI clips): renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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


GOLD_ = (245, 200, 60); RED_ = (230, 50, 50); WHITE = (255, 255, 255); NAVY = (16, 32, 82); NAVY2 = (8, 18, 52)
SIL = (205, 210, 222); LBLUE = (150, 200, 255); GBG = (24, 70, 40); GBY = (240, 190, 40); BUFB = (20, 60, 160)
ANCHOR = ("a1_open", "a2_out")


def shot_at(t):
    name = SHOTS[0][0]
    for n, s in SHOTS:
        if t >= s:
            name = n
    return name


def chrome(d, box, r=18, fill=NAVY):
    """the anchor banner look: navy plate, silver chrome rim with a light inner edge"""
    x0, y0, x1, y1 = box
    rrect(d, (x0 - 6, y0 - 6, x1 + 6, y1 + 6), r + 6, (150, 156, 170, 255))
    rrect(d, (x0 - 3, y0 - 3, x1 + 3, y1 + 3), r + 3, SIL + (255,))
    rrect(d, (x0, y0, x1, y1), r, fill + (245,))
    d.line((x0 + r, y0 + 3, x1 - r, y0 + 3), fill=(90, 120, 200, 255), width=3)


def hook(img, t):
    end = LS["01_lead"] - 0.1
    if t >= end:
        return
    a = fade(t, -1, end, 0.25)
    L_, d = layer()
    rows = [("PACKERS UP 17", WHITE, 0.2, 104), ("AT LAMBEAU", LBLUE, Wt("00_open", "lambeau,"), 92), ("STILL LOST", GOLD_, Wt("00_open", "shit"), 130)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 150 + i * 125), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=14, stroke_fill=NAVY2)
    if a < 1:
        L_.putalpha(L_.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L_)


TICK = "   BILLS 40, PACKERS 37 (FINAL)   •   GREEN BAY BLOWS 30-13 LEAD   •   JOSH ALLEN: 5 TOTAL TOUCHDOWNS   •   59-YARD FIELD GOAL TRY NO GOOD   •   PACKERS FALL TO 7-6   •   LAMBEAU WALL REPORTEDLY 'HURT'   "


def ticker(img, t):
    L_, d = layer()
    y0, y1 = 1840, 1906
    d.rectangle((0, y0 - 6, W, y0 - 2), fill=SIL + (255,))
    d.rectangle((0, y0, W, y1), fill=NAVY2 + (245,))
    f = F(40)
    tw = d.textlength(TICK, font=f)
    x = W - (t * 230) % (tw + W)
    d.text((x, (y0 + y1) / 2), TICK, font=f, fill=WHITE, anchor="lm")
    d.text((x + tw, (y0 + y1) / 2), TICK, font=f, fill=WHITE, anchor="lm")
    d.rectangle((0, y0, 230, y1), fill=SIL + (255,))
    d.text((115, (y0 + y1) / 2), "BREAKING", font=F(40), fill=NAVY2, anchor="mm")
    img.alpha_composite(L_)


def live_bug(img, t):
    if shot_at(t) in ANCHOR:
        return
    L_, d = layer()
    chrome(d, (44, 64, 184, 120), 10, fill=(170, 30, 40))
    d.text((114, 92), "LIVE", font=F(38), fill=WHITE, anchor="mm")
    img.alpha_composite(L_)


def score_state(t):
    if t < LS["01_lead"]:
        return None
    if t < Wt("03_allen", "five"):
        return 13, 30, "3RD"
    if t < Wt("04_sneak", "one!"):
        return 34, 37, "4TH 0:24"
    if t < LS["07_stat"] - 0.1:
        return 40, 37, "4TH 0:21" if t < Wt("06_pat", "forty") else "FINAL"
    return None


def scoreboard(img, t):
    st = score_state(t)
    if not st or shot_at(t) in ANCHOR:
        return
    b, g, clk = st
    flip = Wt("04_sneak", "one!")
    bump = 1.0 + 0.3 * max(0.0, 1 - (t - flip) / 0.35) if t >= flip else 1.0
    L_, d = layer()
    x0, x1, y0, y1 = W / 2 - 330, W / 2 + 330, 150, 250
    chrome(d, (x0, y0, x1, y1), 16)
    rrect(d, (x0 + 10, y0 + 10, x0 + 250, y1 - 10), 12, BUFB + (255,))
    rrect(d, (x0 + 260, y0 + 10, x0 + 500, y1 - 10), 12, GBG + (255,))
    d.text((x0 + 30, (y0 + y1) / 2), "BUF", font=F(46), fill=WHITE, anchor="lm")
    d.text((x0 + 232, (y0 + y1) / 2), str(b), font=F(int(60 * bump)), fill=WHITE, anchor="rm")
    d.text((x0 + 280, (y0 + y1) / 2), "GB", font=F(46), fill=GBY, anchor="lm")
    d.text((x0 + 482, (y0 + y1) / 2), str(g), font=F(60), fill=WHITE, anchor="rm")
    d.text((x1 - 70, (y0 + y1) / 2), clk, font=F(30 if len(clk) > 4 else 38), fill=SIL, anchor="mm")
    img.alpha_composite(L_)


def lower(img, t, t0, t1, top, sub, col=LBLUE):
    """anchor-banner style lower third callout"""
    if not (t0 <= t < t1):
        return
    p = pop(t, t0, 0.25)
    L_, d = layer()
    y = 1130 + (1 - p) * 60
    chrome(d, (70, y, W - 70, y + 190), 16)
    fs = 78
    while fs > 40 and d.textlength(top, font=F(fs)) > W - 220:
        fs -= 4
    d.text((W / 2, y + 72), top, font=F(fs), fill=WHITE, anchor="mm")
    d.line((140, y + 122, W - 140, y + 122), fill=SIL + (255,), width=3)
    d.text((W / 2, y + 156), sub, font=F(40), fill=col, anchor="mm")
    img.alpha_composite(L_)


def allen_card(img, t):
    t0, t1 = Wt("03_allen", "five") - 0.1, LS["04_sneak"] - 0.15
    a = fade(t, t0, t1)
    if a <= 0:
        return
    L_, d = layer()
    x, y, w = 80, 300, W - 160
    rows = [(Wt("03_allen", "five"), "PASSING TD", "4"), (Wt("03_allen", "touchdowns."), "RUSHING TD", "1"), (Wt("03_allen", "five", 1), "STRAIGHT TD DRIVES", "5")]
    shown = [r for r in rows if t >= r[0]]
    h = 120 + 96 * len(shown)
    chrome(d, (x, y, x + w, y + h), 20)
    d.text((x + 40, y + 60), "JOSH ALLEN  •  TONIGHT", font=F(54), fill=WHITE, anchor="lm")
    d.line((x + 30, y + 108, x + w - 30, y + 108), fill=SIL + (255,), width=3)
    for i, (ta, lab, val) in enumerate(shown):
        p = pop(t, ta, 0.25); yy = y + 160 + i * 96
        d.text((x + 40, yy), lab, font=F(44, False), fill=SIL, anchor="lm")
        d.text((x + w - 40, yy), val, font=F(int(64 * (0.6 + 0.4 * p))), fill=GOLD_, anchor="rm")
    if a < 1:
        L_.putalpha(L_.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L_)


def streak_panel(img, t):
    t0, t1 = LS["07_stat"] - 0.05, LS["08_out"] - 0.1
    if not (t0 <= t < t1):
        return
    a = fade(t, t0, t1, 0.2)
    L_, d = layer()
    d.rectangle((0, 0, W, H), fill=(4, 8, 24, int(150 * a)))
    p = pop(t, Wt("07_stat", "eighty"), 0.3)
    n = int(80 * clamp((t - Wt("07_stat", "eighty")) / 0.6)) if t >= Wt("07_stat", "eighty") else 0
    chrome(d, (90, 330, W - 90, 900), 26)
    d.text((W / 2, 420), "HOME GAMES UP 17+", font=F(58), fill=LBLUE, anchor="mm")
    if t < Wt("07_stat", "streak's"):
        d.text((W / 2, 610), f"{n}-0", font=F(int(230 * (0.6 + 0.4 * p))) if p > 0 else F(138), fill=WHITE, anchor="mm", stroke_width=6, stroke_fill=NAVY2)
    d.text((W / 2, 800), "STRAIGHT WINS", font=F(66), fill=SIL, anchor="mm")
    if t >= Wt("07_stat", "streak's"):
        q = pop(t, Wt("07_stat", "streak's"), 0.25)
        d.text((W / 2, 610), "80-1", font=F(int(230 * (0.6 + 0.4 * q))), fill=RED_, anchor="mm", stroke_width=10, stroke_fill=NAVY2)
    if a < 1:
        L_.putalpha(L_.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L_)


def overlays(img, t):
    hook(img, t)
    live_bug(img, t)
    scoreboard(img, t)
    lower(img, t, Wt("01_lead", "cheeseheads"), LS["02_fg"] - 0.15, "PARADE PLANNED", "3RD QUARTER  •  GB 30, BUF 13")
    lower(img, t, Wt("02_fg", "misses!"), LS["03_allen"] - 0.15, "59 YARDS: NO GOOD", "INSTEAD OF A PUNT", RED_)
    allen_card(img, t)
    lower(img, t, Wt("04_sneak", "one!"), LS["05_leap"] - 0.15, "ALLEN SNEAK, TD", "21 SECONDS LEFT  •  BUF 40, GB 37")
    lower(img, t, Wt("05_leap", "two"), LS["06_pat"] - 0.15, "LAMBEAU LEAP: DECLINED", "TWO THUMBS DOWN", GOLD_)
    lower(img, t, Wt("06_pat", "missed"), Wt("06_pat", "forty") - 0.05, "PAT NO GOOD", "AND GREEN BAY STILL LOSES", RED_)
    lower(img, t, Wt("06_pat", "forty"), LS["07_stat"] - 0.15, "FINAL: BUF 40, GB 37", "PACKERS FALL TO 7-6")
    streak_panel(img, t)
    lower(img, t, Wt("08_out", "cheeseheads,"), DUR, "HAT BACK ON?", "PACKERS 7-6  •  1 GAME OUT", GOLD_)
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
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev58_{float(x):05.1f}.jpg", quality=85)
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
