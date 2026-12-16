"""Ep59 compositor. One graphics package, two looks:
MODE=kling (default): retimed Kling clips from ai.json.   MODE=poly: Blender frames (frames/<shot>/NNNN.png, shots.json).
python3 compose.py [preview_times...]   ->   video_silent_<mode>.mp4"""
import json, os, subprocess, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from overlays import *
import overlays as OV
from PIL import ImageEnhance

BASE = os.path.dirname(os.path.abspath(__file__))
MODE = os.environ.get("MODE", "kling")
FR = os.environ.get("FRAMES", f"{BASE}/frames" if MODE == "poly" else f"{BASE}/frames_kling")
TM = json.load(open(f"{BASE}/timing.json"))
WJ = json.load(open(f"{BASE}/words.json"))
LS = {ln["id"]: ln["start"] for ln in TM}
LE = {ln["id"]: ln["end"] for ln in TM}


def Wt(lid, word, nth=0):
    hits = [s for s, e, w in WJ.get(lid, []) if w.lower().strip(".,!?'\"") == word.lower().strip(".,!?'\"")]
    return LS[lid] + hits[min(nth, len(hits) - 1)] if hits else LS[lid]


DUR = TM[-1]["end"] + 0.8
if MODE == "poly":
    SHOTS = [(n, a_) for n, a_, b_ in json.load(open(f"{BASE}/shots.json"))]
    AI = []
else:
    AI = json.load(open(f"{BASE}/ai.json"))
    SHOTS = [(n, a_) for n, a_, c_, i_ in AI]
AIN = {n for n, *_ in AI}


def extract_ai():
    for n, a_, clip, cin in AI:
        d = f"{FR}/{n}"
        if os.path.isdir(d) and os.listdir(d):
            continue
        os.makedirs(d, exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(cin), "-i", f"{BASE}/ai/{clip}", "-vf", f"fps={FPS},scale=1080:1920:flags=lanczos",
                        "-q:v", "3", "-start_number", "0", f"{d}/%04d.jpg"], check=True)


extract_ai()
OV.CAP["start"] = 0.0; OV.CAP["y"] = 1420


def word_chunks(max_words=2):
    words = []
    for ln in TM:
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
_cache = {}


def load(p):
    if p not in _cache:
        if len(_cache) > 40:
            _cache.clear()
        _cache[p] = Image.open(p).convert("RGB")
    return _cache[p]


def shot_at(t):
    name, a = SHOTS[0]
    for n, s in SHOTS:
        if t >= s:
            name, a = n, s
    return name, a


def base_frame(t):
    name, a = shot_at(t)
    d = f"{FR}/{name}"
    files = [f for f in os.listdir(d) if f[:4].isdigit()]
    n = 1 + max(int(f[:4]) for f in files)
    want = int(round((t - a) * FPS)); last = n - 1
    ext = "jpg" if os.path.exists(f"{d}/0000.jpg") else "png"
    i = max(0, min(want, last))
    while i > 0 and not os.path.exists(f"{d}/{i:04d}.{ext}"):
        i -= 1
    im = load(f"{d}/{i:04d}.{ext}").resize((W, H), Image.LANCZOS)
    if want > last:                                                       # held frame: slow push-in
        z = 1 + 0.05 * min(1.0, (want - last) / (FPS * 2.6))
        w2, h2 = int(W / z), int(H / z)
        im = im.crop(((W - w2) // 2, (H - h2) // 3, (W - w2) // 2 + w2, (H - h2) // 3 + h2)).resize((W, H))
    if MODE == "poly":
        im = ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.12)).enhance(1.3)
    return im


def layer():
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); return L, ImageDraw.Draw(L)


def clamp(u):
    return max(0.0, min(1.0, u))


GOLD_ = (245, 200, 60); RED_ = (230, 50, 50); WHITE = (255, 255, 255); NAVY = (16, 32, 82); NAVY2 = (8, 18, 52)
SIL = (205, 210, 222); LBLUE = (150, 200, 255); GBG = (24, 70, 40); GBY = (240, 190, 40); BUFB = (20, 60, 160); OKG = (60, 200, 90)


def chrome(d, box, r=18, fill=NAVY):
    x0, y0, x1, y1 = box
    rrect(d, (x0 - 6, y0 - 6, x1 + 6, y1 + 6), r + 6, (150, 156, 170, 255))
    rrect(d, (x0 - 3, y0 - 3, x1 + 3, y1 + 3), r + 3, SIL + (255,))
    rrect(d, (x0, y0, x1, y1), r, fill + (245,))
    d.line((x0 + r, y0 + 3, x1 - r, y0 + 3), fill=(90, 120, 200, 255), width=3)


def alpha(L_, a):
    if a < 1:
        L_.putalpha(L_.getchannel("A").point(lambda v: int(v * a)))
    return L_


def hook(img, t):
    end = LS["01_up"] - 0.1
    if t >= end:
        return
    a = fade(t, -1, end, 0.25)
    L_, d = layer()
    rows = [("IN THIS TOWN", LBLUE, 0.2, 92), ("A 17-POINT LEAD", WHITE, Wt("00_hook", "seventeen"), 104), ("IS ILLEGAL", RED_, Wt("00_hook", "illegal"), 150)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 170 + i * 135), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=14, stroke_fill=NAVY2)
    img.alpha_composite(alpha(L_, a))


TICK = "   REAL SCORE: BILLS 40, PACKERS 37   •   GREEN BAY LED 30-13 IN THE 3RD   •   59-YARD FIELD GOAL TRY NO GOOD   •   JOSH ALLEN: 5 TOTAL TOUCHDOWNS   •   PACKERS FALL TO 7-6   "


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
    d.rectangle((0, y0, 290, y1), fill=SIL + (255,))
    d.text((145, (y0 + y1) / 2), "THIS TOWN", font=F(40), fill=NAVY2, anchor="mm")
    img.alpha_composite(L_)


def score_state(t):
    """(buf, gb, clock) -- Allen's TDs tick the Bills up during his line"""
    if t < Wt("01_up", "thirty") or t >= LS["06_me"] - 0.1:
        return None
    if t < Wt("04_allen", "five"):
        return 13, 30, "3RD"
    if t < Wt("04_allen", "cops"):
        steps = [13, 20, 27, 34, 40]
        k = min(4, int((t - Wt("04_allen", "five")) / 0.22))
        return steps[k], 30 if k < 4 else 37, "4TH"
    return 40, 37, "FINAL" if t >= LS["05_final"] else "4TH 0:21"


def scoreboard(img, t):
    st = score_state(t)
    if not st:
        return
    b, g, clk = st
    lead = g - b
    L_, d = layer()
    x0, x1, y0, y1 = W / 2 - 330, W / 2 + 330, 130, 230
    chrome(d, (x0, y0, x1, y1), 16)
    rrect(d, (x0 + 10, y0 + 10, x0 + 250, y1 - 10), 12, BUFB + (255,))
    rrect(d, (x0 + 260, y0 + 10, x0 + 500, y1 - 10), 12, GBG + (255,))
    d.text((x0 + 30, (y0 + y1) / 2), "BUF", font=F(46), fill=WHITE, anchor="lm")
    d.text((x0 + 232, (y0 + y1) / 2), str(b), font=F(60), fill=WHITE, anchor="rm")
    d.text((x0 + 280, (y0 + y1) / 2), "GB", font=F(46), fill=GBY, anchor="lm")
    d.text((x0 + 482, (y0 + y1) / 2), str(g), font=F(60), fill=WHITE, anchor="rm")
    d.text((x1 - 70, (y0 + y1) / 2), clk, font=F(30 if len(clk) > 4 else 38), fill=SIL, anchor="mm")
    # legality badge under the bug
    if lead >= 17:
        on = (t * 3) % 1 < 0.6
        chrome(d, (W / 2 - 250, y1 + 22, W / 2 + 250, y1 + 92), 12, fill=(170, 25, 35) if on else (110, 15, 25))
        d.text((W / 2, y1 + 57), f"LEAD +{lead}: ILLEGAL", font=F(42), fill=WHITE, anchor="mm")
    elif t >= Wt("05_final", "legal") - 0.1:
        p = pop(t, Wt("05_final", "legal") - 0.1, 0.25)
        chrome(d, (W / 2 - 250, y1 + 22, W / 2 + 250, y1 + 92), 12, fill=(25, 120, 55))
        d.text((W / 2, y1 + 57), "BUF +3: LEGAL", font=F(int(42 * (0.6 + 0.4 * p))), fill=WHITE, anchor="mm")
    img.alpha_composite(L_)


def lower(img, t, t0, t1, top, sub, col=LBLUE):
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


def arrest_card(img, t):
    """Allen's line: the stat card the cops care about"""
    t0, t1 = Wt("04_allen", "cops") - 0.05, LS["05_final"] - 0.15
    a = fade(t, t0, t1)
    if a <= 0:
        return
    L_, d = layer()
    x, y, w = 80, 330, W - 160
    rows = [(t0, "TOUCHDOWNS", "5", GOLD_), (Wt("04_allen", "salute"), "ARRESTS", "0", OKG), (Wt("04_allen", "hero"), "KEY TO THE CITY", "YES", OKG)]
    shown = [r for r in rows if t >= r[0]]
    h = 120 + 96 * len(shown)
    chrome(d, (x, y, x + w, y + h), 20)
    d.text((x + 40, y + 60), "JOSH ALLEN  •  POLICE REPORT", font=F(50), fill=WHITE, anchor="lm")
    d.line((x + 30, y + 108, x + w - 30, y + 108), fill=SIL + (255,), width=3)
    for i, (ta, lab, val, col) in enumerate(shown):
        p = pop(t, ta, 0.25); yy = y + 160 + i * 96
        d.text((x + 40, yy), lab, font=F(44, False), fill=SIL, anchor="lm")
        d.text((x + w - 40, yy), val, font=F(int(64 * (0.6 + 0.4 * p))), fill=col, anchor="rm")
    img.alpha_composite(alpha(L_, a))


def fantasy_phone(img, t):
    """the fantasy app: up 17 -> the red warning"""
    t0, t1 = Wt("06_me", "fantasy") - 0.05, Wt("06_me", "there's") - 0.1
    a = fade(t, t0, t1, 0.2)
    if a <= 0:
        return
    L_, d = layer()
    p = pop(t, t0, 0.3)
    x0, y0, x1, y1 = 70, 300 + (1 - p) * 80, 600, 1010 + (1 - p) * 80
    rrect(d, (x0 - 14, y0 - 14, x1 + 14, y1 + 14), 60, (20, 20, 24, 255))
    rrect(d, (x0, y0, x1, y1), 48, (245, 246, 250, 255))
    d.text(((x0 + x1) / 2, y0 + 70), "MY LEAGUE  •  WK 15", font=F(36), fill=(60, 70, 90), anchor="mm")
    d.text((x0 + 45, y0 + 190), "ME", font=F(56), fill=(30, 40, 60), anchor="lm")
    d.text((x1 - 45, y0 + 190), "117.4", font=F(70), fill=(30, 40, 60), anchor="rm")
    d.text((x0 + 45, y0 + 300), "DAVE", font=F(56), fill=(120, 125, 140), anchor="lm")
    d.text((x1 - 45, y0 + 300), "100.4", font=F(70), fill=(120, 125, 140), anchor="rm")
    tw = Wt("06_me", "seventeen")
    if t >= tw - 0.1:
        q = pop(t, tw - 0.1, 0.25); on = (t * 3) % 1 < 0.6
        rrect(d, (x0 + 30, y0 + 400, x1 - 30, y0 + 640), 28, ((200, 30, 40) if on else (150, 20, 30)) + (255,))
        d.text(((x0 + x1) / 2, y0 + 470), "+17", font=F(int(110 * (0.6 + 0.4 * q))), fill=WHITE, anchor="mm")
        d.text(((x0 + x1) / 2, y0 + 575), "ILLEGAL LEAD", font=F(50), fill=WHITE, anchor="mm")
    img.alpha_composite(alpha(L_, a))


def stamps(img, t):
    stamp(img, t, Wt("01_up", "tased"), LS["02_kick"] - 0.15, "TASED", GOLD_, y=760, size=170, rot=-8)
    stamp(img, t, Wt("06_me", "cheese") - 0.05, DUR, "CHEESE HAT", GOLD_, y=760, size=130, rot=-6)


def overlays(img, t):
    hook(img, t)
    scoreboard(img, t)
    stamps(img, t)
    lower(img, t, Wt("02_kick", "fifty"), LS["03_fans"] - 0.15, "59-YARD FG ATTEMPT", "GOAL: GET RID OF THE LEAD", RED_)
    lower(img, t, Wt("03_fans", "please"), LS["04_allen"] - 0.15, "CHEESEHEADS BEGGING", "BUFFALO, PLEASE SCORE", GOLD_)
    arrest_card(img, t)
    lower(img, t, Wt("05_final", "green"), LS["06_me"] - 0.15, "GREEN BAY CELEBRATES", "LOSING 40-37", GOLD_)
    fantasy_phone(img, t)
    ticker(img, t)


def frame(t):
    img = base_frame(t).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(float(x)).resize((540, 960)).save(f"/tmp/prev59{MODE[0]}_{float(x):05.1f}.jpg", quality=85)
        sys.exit()
    n = int(DUR * FPS)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-vf", "unsharp=5:5:0.4", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", f"{BASE}/video_silent_{MODE}.mp4"]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i / FPS).tobytes())
        if i % 240 == 0:
            print(i, n, flush=True)
    p.stdin.close(); p.wait()
    print("done")
