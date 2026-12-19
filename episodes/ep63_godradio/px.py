"""ep62 first down line: 2D pixel renderer. 180x320 logical, x6 -> 1080x1920.
python px.py out_dir [t0 t1]   writes frames as PNG"""
import json, math, os, sys, random
from PIL import Image, ImageDraw, ImageFont

EP = os.path.dirname(os.path.abspath(__file__))
FPS = 30
W, H = 180, 320
VX, VY, VW, VH = 0, 56, 180, 168          # scene viewport
FONT = ImageFont.truetype("/home/claude/fonts/PressStart2P.ttf", 8)

# ---------- palette ----------
NAVY = (14, 20, 44); GRID = (24, 33, 66); INK = (6, 8, 18)
WHITE = (240, 240, 232); YEL = (255, 212, 0); BLUE = (40, 110, 255)
RED = (214, 52, 52); ORANGE = (255, 130, 20); GREY = (120, 128, 150)
G1 = (46, 140, 58); G2 = (56, 160, 68); GD = (22, 78, 32); GFAN = (52, 150, 62)
KEY = {G1, G2, GFAN}                      # the "grass" the computer paints on
SKIN = (222, 170, 120)

# ---------- timing ----------
LINES = [l[0] for l in json.load(open(f"{EP}/lines.json"))]
try:
    TIM = json.load(open(f"{EP}/timing_rt.json" if os.path.exists(f"{EP}/timing_rt.json") else f"{EP}/timing.json"))
    SPANS = {v["id"]: (v["start"], v["end"]) for v in TIM}
except Exception:
    SPANS = None
if not SPANS:
    est = [2.6, 4.6, 4.4, 4.0, 3.8, 3.2, 3.6]; t = 0.3; SPANS = {}
    for k, d in zip(LINES, est):
        SPANS[k] = (t, t + d); t += d + 0.35
try:
    WORDS = json.load(open(f"{EP}/words_rt.json" if os.path.exists(f"{EP}/words_rt.json") else f"{EP}/words.json"))
except Exception:
    WORDS = None
END_HOLD = 2.0
def wt(word, after=0.0):
    for w_ in (WORDS or []):
        if w_["word"].lower().strip(".,?") == word and w_["start"] >= after: return w_["start"], w_["end"]
    return None
_r = SPANS.get("06c_short") or SPANS.get("06_review") or SPANS[LINES[-1]]; _sh = wt("short", _r[0]); _he = wt("he", _r[0]); _dk = wt("dick", SPANS["05_dick"][0]) if "05_dick" in SPANS else None
T_SHORT = _sh[0] if _sh else _r[1] - 0.5
T_HE = _he[0] if _he else T_SHORT - 0.3
T_DICK = _dk[0] if _dk else 0.0
TOTAL = SPANS[LINES[-1]][1] + END_HOLD

def which(t):
    """line id whose scene owns time t (scene runs from its start to next start)"""
    cur = LINES[0]
    for k in LINES:
        if t >= SPANS[k][0] - 0.05: cur = k
    return cur

def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

# ---------- helpers ----------
def txt(d, xy, s, c=WHITE, anchor="la"):
    d.text(xy, s, font=FONT, fill=c, anchor=anchor)

def tw(s): return int(FONT.getlength(s))

def rect(d, x0, y0, x1, y1, c): d.rectangle([x0, y0, x1, y1], fill=c)

def box(d, x0, y0, x1, y1, fill=INK, edge=YEL):
    rect(d, x0, y0, x1, y1, edge); rect(d, x0 + 1, y0 + 1, x1 - 1, y1 - 1, INK); rect(d, x0 + 2, y0 + 2, x1 - 2, y1 - 2, fill)

def bg():
    im = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(im)
    for x in range(0, W, 12): d.line([x, 0, x, H], fill=GRID)
    for y in range(0, H, 12): d.line([0, y, W, y], fill=GRID)
    return im

# ---------- sprites ----------
def person(colors, h, phase=0.0, arms="run", facing="front"):
    """front-view person, base 16x34 drawn then scaled to height h (nearest)."""
    body, out, pants, head, extra = colors
    s = Image.new("RGBA", (18, 34), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    sw = math.sin(phase)
    # legs
    l1 = int(round(2 * sw)); l2 = -l1
    rect(d, 5, 21, 7, 31 + min(0, l1), out); rect(d, 6, 21, 7, 30 + min(0, l1), pants)
    rect(d, 10, 21, 12, 31 + min(0, l2), out); rect(d, 10, 21, 11, 30 + min(0, l2), pants)
    # torso
    rect(d, 4, 9, 13, 21, out); rect(d, 5, 10, 12, 20, body)
    if extra == "stripes":
        for x in range(5, 13, 2): rect(d, x, 10, x, 20, INK)
    if extra == "vest":
        rect(d, 5, 13, 12, 14, YEL)
    # arms
    if arms == "run":
        a = int(round(3 * sw))
        rect(d, 2, 10 + a, 4, 17 + a, out); rect(d, 3, 11 + a, 3, 16 + a, head if extra != "fan" else body)
        rect(d, 13, 10 - a, 15, 17 - a, out); rect(d, 14, 11 - a, 14, 16 - a, head if extra != "fan" else body)
    elif arms == "up":
        rect(d, 1, 2, 4, 11, out); rect(d, 2, 3, 3, 10, body)
        rect(d, 13, 2, 16, 11, out); rect(d, 14, 3, 15, 10, body)
    elif arms == "small":                     # ref: hands held an inch apart in front
        rect(d, 2, 11, 4, 16, out); rect(d, 13, 11, 15, 16, out)
        rect(d, 5, 15, 7, 17, out); rect(d, 10, 15, 12, 17, out)
        rect(d, 6, 16, 6, 16, SKIN); rect(d, 11, 16, 11, 16, SKIN)
    else:
        rect(d, 2, 10, 4, 19, out); rect(d, 13, 10, 15, 19, out)
    # head
    rect(d, 6, 1, 11, 8, out); rect(d, 7, 2, 10, 7, head)
    if extra == "fan":
        rect(d, 7, 4, 7, 4, WHITE); rect(d, 10, 4, 10, 4, WHITE); rect(d, 8, 6, 9, 6, GD)
    else:
        rect(d, 7, 4, 7, 4, INK); rect(d, 10, 4, 10, 4, INK)
    if extra == "stripes":
        rect(d, 6, 0, 11, 2, WHITE)          # ref cap
    sc = max(1, h) / 34.0
    return s.resize((max(1, int(18 * sc)), max(1, int(34 * sc))), Image.NEAREST)

FAN = (GFAN, GD, GFAN, GFAN, "fan")
SEC = ((30, 30, 36), INK, (30, 30, 36), SKIN, "vest")
REF = (WHITE, INK, (20, 20, 24), SKIN, "stripes")

def top_player(d, x, y, team, dirn=0, phase=0.0):
    """top-down player ~10px, dirn 0 = facing up screen"""
    c = RED if team == 0 else WHITE
    leg = int(round(2 * math.sin(phase)))
    rect(d, x - 3, y + 2 + leg, x - 2, y + 5 + leg, INK); rect(d, x + 2, y + 2 - leg, x + 3, y + 5 - leg, INK)
    rect(d, x - 5, y - 1, x + 5, y + 2, INK); rect(d, x - 4, y, x + 4, y + 1, c)       # shoulders
    rect(d, x - 2, y - 3, x + 2, y + 1, INK); rect(d, x - 1, y - 2, x + 1, y, c if team else (150, 30, 30))  # helmet

def chroma(im, rows, col=YEL, x0=0, x1=None):
    """the actual trick: paint col only where the pixel is grass green."""
    px = im.load(); x1 = im.width if x1 is None else x1
    for y in rows:
        if 0 <= y < im.height:
            for x in range(max(0, x0), min(im.width, x1)):
                if px[x, y] in KEY: px[x, y] = col

# ---------- top-down field ----------
YD = 4   # px per yard
def topfield(w, h, cam, line_yd=None, los_yd=None, players=(), fan=None):
    """cam = yard at top of view. yards increase downward."""
    im = Image.new("RGB", (w, h), G1); d = ImageDraw.Draw(im)
    for py in range(h):
        yd = cam + py / YD
        if int(yd // 5) % 2: d.line([0, py, w, py], fill=G2)
    for k in range(int(cam // 5) * 5, int(cam + h / YD) + 6, 5):
        py = int((k - cam) * YD)
        d.line([10, py, w - 11, py], fill=WHITE)
        if k % 10 == 0 and 0 < k < 100:
            n = str(50 - abs(50 - k))
            txt(d, (14, py - 4), n, WHITE); txt(d, (w - 14 - tw(n), py - 4), n, WHITE)
        for hx in (64, w - 64):
            pass
    for k in range(int(cam), int(cam + h / YD) + 2):
        py = int((k - cam) * YD)
        rect(d, 70, py, 72, py, WHITE); rect(d, w - 73, py, w - 71, py, WHITE)
    rect(d, 0, 0, 9, h, (210, 210, 200)); rect(d, w - 10, 0, w, h, (210, 210, 200))
    rect(d, 8, 0, 9, h, WHITE); rect(d, w - 10, 0, w - 9, h, WHITE)
    for (x, yd, team, ph) in players:
        top_player(d, x, int((yd - cam) * YD), team, 0, ph)
    if los_yd is not None:
        py = int((los_yd - cam) * YD); chroma(im, range(py - 1, py + 1), BLUE, 10, w - 10)
    if line_yd is not None:
        py = int((line_yd - cam) * YD); chroma(im, range(py - 1, py + 2), YEL, 10, w - 10)
    return im

# ---------- front (end zone camera) view ----------
HOR = 40; F = 600.0
def zy(z): return HOR + F / z
def frontfield(w, h, items=(), line_z=20.0, show_line=True, crowd_t=0.0):
    im = Image.new("RGB", (w, h), G1); d = ImageDraw.Draw(im)
    # stands
    rect(d, 0, 0, w, HOR, (40, 44, 70)); rnd = random.Random(7)
    for y in range(4, HOR - 4, 4):
        for x in range(0, w, 3):
            c = rnd.choice([(200, 60, 60), (230, 230, 230), (60, 90, 200), (220, 180, 60), (90, 90, 110)])
            if rnd.random() < 0.15 and int(crowd_t * 8 + x) % 3 == 0: c = WHITE
            d.point((x + (y // 4) % 2, y), fill=c); d.point((x + 1, y), fill=c)
    rect(d, 0, HOR - 3, w, HOR - 1, (80, 84, 110))
    for py in range(HOR, h):
        z = F / max(0.5, py - HOR)
        if z < 36 and int(z // 5) % 2: d.line([0, py, w, py], fill=G2)
    for k in range(5, 36, 5):
        py = int(zy(k))
        if HOR < py < h: d.line([0, py, w, py], fill=WHITE)
    # sidelines (field +-26 yd)
    for sgn in (-1, 1):
        pts = [(w / 2 + sgn * 26 * F / 2.0 / z, zy(z)) for z in (300, 3)]
        d.line(pts, fill=WHITE)
    # people far to near
    for (xw, z, spr) in sorted(items, key=lambda i: -i[1]):
        y = zy(z); x = w / 2 + xw * (F / 2.0) / z
        im.paste(spr, (int(x - spr.width / 2), int(y - spr.height)), spr)
    if show_line:
        py = zy(line_z); t = max(2, int(round(F / line_z - F / (line_z + 0.45))))
        chroma(im, range(int(py) - t + 1, int(py) + 1))
    return im

def fan_items(t, zf, phase, secs=True, arms="run"):
    hz = F * 2 / 2.0 / zf / 1.0
    items = [(0.0, zf, person(FAN, int(2 * F / zf / 2 * 1.0 * 1.0 * 0.5 * 2), phase, arms))]
    if secs:
        for i, xo in enumerate((-2.4, 2.8)):
            z2 = zf + 6 + 2 * i
            items.append((xo, z2, person(SEC, int(F / z2), phase + 1.7 * i)))
    return items

# fan height: 2 yd tall person -> F*2/z/2... keep it simple: px height = F/z
def fan_spr(zf, phase, arms="run"): return person(FAN, int(F / zf), phase, arms)

# crotch alignment: feet y - 0.40*h == line y  ->  F/z*(1-0.40) = F/LZ  -> z = 0.60*LZ
LZ = 20.0; ZC = 0.66 * LZ

# ---------- HUD ----------
def badge(d, slow):
    if slow:
        s = f"SLOW-MO {slow}"; box(d, 3, 2, 14 + tw(s) + 4, 13, NAVY, WHITE)
        rect(d, 7, 5, 7, 10, WHITE); rect(d, 9, 5, 9, 10, WHITE); txt(d, (13, 4), s, WHITE)
    else:
        s = "REAL SPEED"; box(d, 3, 2, 14 + tw(s) + 4, 13, NAVY, ORANGE)
        d.polygon([(6, 4), (6, 10), (10, 7)], fill=ORANGE); txt(d, (13, 4), s, ORANGE)

def header(d, lines_, hl=()):
    box(d, 6, 16, W - 7, 52, NAVY, WHITE)
    n = len(lines_); y0 = 34 - n * 6 + 1
    for i, s in enumerate(lines_):
        txt(d, (W // 2, y0 + i * 12), s, YEL if i in hl else WHITE, "ma")

def gauge(d, cx, cy, frac, label):
    r = 15
    d.ellipse([cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2], fill=INK)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(30, 34, 50), outline=GREY)
    for i in range(9):
        a = math.radians(210 - 240 * i / 8)
        d.point((cx + (r - 2) * math.cos(a), cy - (r - 2) * math.sin(a)), fill=WHITE if i < 7 else RED)
    a = math.radians(210 - 240 * max(0, min(1, frac)))
    d.line([cx, cy, cx + (r - 4) * math.cos(a), cy - (r - 4) * math.sin(a)], fill=RED)
    d.point((cx, cy), fill=WHITE)
    tl = tw(label); rect(d, cx - tl // 2 - 2, cy + r + 2, cx + tl // 2 + 1, cy + r + 12, INK); txt(d, (cx, cy + r + 4), label, WHITE, "ma")

# ---------- captions ----------
HOT = {"green", "dot", "fifteen", "god.", "god", "plays.", "fart", "ocean.", "stance.", "two.", "eleven", "fish", "him.", "ad", "space.", "six", "all", "them.", "minutes.", "wife", "yellow", "first", "down", "line", "sixty", "green", "green.", "pixels.", "behind", "2014,", "entire", "dick.", "short."}
def cap_words():
    out = []
    if WORDS:
        for w_ in WORDS:
            out.append((w_["word"], w_["start"], w_["end"]))
        return out
    for k, (s, e) in SPANS.items():
        txt_ = dict(json.load(open(f"{EP}/lines.json")))[k].split()
        for i, w_ in enumerate(txt_):
            out.append((w_, s + (e - s) * i / len(txt_), s + (e - s) * (i + 1) / len(txt_)))
    return out
CW = cap_words()
def wrap(ws):
    rows = [[]]
    for w_ in ws:
        if rows[-1] and len(" ".join([x[0] for x in rows[-1]] + [w_[0]])) > 19: rows.append([])
        rows[-1].append(w_)
    return rows

def chunks():
    """group words into 2-line pages, max ~19 chars/line, break at sentence end"""
    pages = []; cur = []; ln = [0]
    def flush():
        if cur: pages.append(list(cur)); cur.clear()
    lines_ = []
    for i, (w_, s, e) in enumerate(CW):
        if cur and len(wrap(cur + [(w_.upper(), s, e)])) > 2: flush()
        cur.append((w_.upper(), s, e))
        txtlen = sum(len(x[0]) + 1 for x in cur)
        nxt_gap = CW[i + 1][1] - e if i + 1 < len(CW) else 9
        if txtlen > 30 or w_.endswith((".", "?", ",")) and txtlen > 12 or (nxt_gap > 0.45 and (len(cur) > 1 or w_.endswith((".", "?", ",")))): flush()
    flush(); return pages
PAGES = chunks()
def captions(d, t):
    pg = None
    for p in PAGES:
        if p[0][1] - 0.05 <= t <= p[-1][2] + 0.25: pg = p
    if not pg: return
    box(d, 6, 228, W - 7, 262, (28, 44, 120), WHITE)
    rows = wrap(pg); y0 = 245 - len(rows) * 6 + 1
    for r_, row in enumerate(rows):
        shown = [w_ for w_ in row if w_[1] - 0.04 <= t]
        full = " ".join(x[0] for x in row); x = W // 2 - tw(full) // 2
        for w_ in row:
            if w_[1] - 0.04 <= t:
                key = w_[0].lower().strip(",.?") in {h.strip(",.?") for h in HOT}
                txt(d, (x, y0 + r_ * 12), w_[0], YEL if key else WHITE)
            x += tw(w_[0] + " ")

# ---------- scenes ----------
def loc(k, t): s, e = SPANS[k]; return t - s, e - s

def scene(t):
    k = which(t); lt, dur = loc(k, t)
    nxt = LINES.index(k) + 1
    span_end = SPANS[LINES[nxt]][0] if nxt < len(LINES) else TOTAL
    full = span_end - SPANS[k][0]; u = lt / max(0.1, full)
    slow = None; head = ["HOW DOES THE", "FIRST DOWN LINE", "WORK?"]; hl = (1,); g = (0.83, "10 YDS")
    if k == "00_hook":
        cam = 20 + 2.0 * u
        ply = [(40 + 20 * i, 31, 0, 0) for i in range(5)] + [(40 + 20 * i, 29.4, 1, 0) for i in range(5)] + [(90, 34, 0, 0)]
        sc = topfield(VW, VH, cam, line_yd=40 if lt > 0.6 else None, los_yd=30.0, players=ply)
        if 0.6 < lt < 1.1 and int(lt * 20) % 2: sc = topfield(VW, VH, cam, los_yd=30.0, players=ply)
        tv = True
    elif k == "01_paint":
        head = ["IT'S NOT ON", "THE FIELD."]; hl = (); g = (0.83, "10 YDS")
        sc = Image.new("RGB", (VW, VH), NAVY); d = ImageDraw.Draw(sc)
        for x in range(0, VW, 12): d.line([x, 0, x, VH], fill=GRID)
        ply = [(50, 31, 0, 0), (90, 31, 0, 0), (130, 31, 0, 0), (70, 29.4, 1, 0), (110, 29.4, 1, 0)]
        a = topfield(VW - 20, 56, 23, los_yd=30, players=[(p[0] - 10,) + p[1:] for p in ply])
        b = topfield(VW - 20, 56, 23, line_yd=34, los_yd=30, players=[(p[0] - 10,) + p[1:] for p in ply])
        box(d, 8, 8, VW - 9, 70, GD, WHITE); sc.paste(a, (10, 12)); box(d, 8, 98, VW - 9, 160, GD, WHITE); sc.paste(b, (10, 102))
        g = None
        # computer box in the middle
        box(d, 58, 72, 122, 96, (40, 46, 64), GREY)
        n = int(lt * 60) % 10000; txt(d, (90, 76), "FRAME", GREY, "ma"); txt(d, (90, 86), f"{n:04d}", YEL, "ma")
        for y in range(70, 98, 2):
            if (y + int(lt * 30)) % 6 < 2: d.point((40, y), fill=YEL); d.point((140, y), fill=YEL)
        txt(d, (VW - 14, 1), "", WHITE)
        box(d, 12, 58, 12 + tw('STADIUM') + 6, 70, INK, WHITE); txt(d, (15, 61), 'STADIUM', WHITE)
        box(d, 12, 148, 12 + tw('YOUR TV') + 6, 160, INK, YEL); txt(d, (15, 151), 'YOUR TV', YEL)
        sc_ = sc; sc = sc_; tv = False
    elif k == "02_green":
        head = ["GREEN = PAINT"]; hl = (0,); slow = "1/32"; g = (0.83, "10 YDS")
        sc = Image.new("RGB", (VW, VH), NAVY); d = ImageDraw.Draw(sc)
        for x in range(0, VW, 12): d.line([x, 0, x, VH], fill=GRID)
        C = 12; gx0, gy0, cols, rows = 18, 22, 12, 10
        rnd = random.Random(3); cells = {}
        for r in range(rows):
            for c in range(cols):
                v = G1 if rnd.random() < 0.5 else G2
                if r == 2: v = WHITE                       # yard line
                if 7 <= c <= 8 and 3 <= r <= 9: v = RED    # a player's leg
                if 7 <= c <= 8 and r == 9: v = INK
                cells[(r, c)] = v
        band = (5, 6); scan = u * 1.25 * cols * 2
        for r in range(rows):
            for c in range(cols):
                v = cells[(r, c)]
                if r in band:
                    idx = (r - band[0]) * cols + c
                    if idx < scan and v in KEY: v = YEL
                rect(d, gx0 + c * C, gy0 + r * C, gx0 + c * C + C - 2, gy0 + r * C + C - 2, v)
        idx = int(min(scan, 2 * cols - 1)); r, c = band[0] + idx // cols, idx % cols
        if scan < 2 * cols:
            d.rectangle([gx0 + c * C - 2, gy0 + r * C - 2, gx0 + c * C + C, gy0 + r * C + C], outline=WHITE)
            if cells[(r, c)] not in KEY: txt(d, (gx0 + c * C + 2, gy0 + r * C - 10), "X", RED)
        txt(d, (18, 4), "KEY:", WHITE)
        for i, cc in enumerate([G1, G2, GFAN]): rect(d, 58 + i * 12, 3, 66 + i * 12, 11, cc)
        txt(d, (98, 4), "=PAINT", YEL); g = None
        tv = False
    elif k == "03_body":
        head = ["NOT GREEN", "= BEHIND"]; hl = (1,); g = (0.83, "10 YDS")
        cross = 0.45; slow = "1/4" if abs(u - cross) < 0.18 else None
        yd = 30 + 16 * ease(u * 1.1)
        ply = [(90, yd, 0, lt * 14), (60, 33 + 8 * u, 1, lt * 12), (130, 34 + 7 * u, 1, lt * 12)]
        sc = topfield(VW, VH, 22 + 6 * u, line_yd=40, los_yd=30, players=ply); tv = True
    elif k in ("04_fan",):
        head = ["2014"]; hl = (0,); g = (0.83, "10 YDS")
        zf = 70 - (70 - ZC) * ease(u / 0.85); ph = lt * 13 if u < 0.85 else 0
        its = [(0.0, zf, fan_spr(zf, ph))]
        for i, xo in enumerate((-2.5, 2.9)):
            z2 = zf + 9 + 3 * i + 10 * max(0, u - 0.85)
            its.append((xo, z2, person(SEC, int(F / z2), ph + 2 * i)))
        sc = frontfield(VW, VH, its, LZ, crowd_t=lt); tv = True
    elif k == "05_dick":
        head = ["GREEN = PAINT"]; hl = (0,); slow = "1/32"; g = (0.83, "10 YDS")
        its = [(0.0, ZC, fan_spr(ZC, 0.9, "up"))] + [(-2.5, ZC + 9, person(SEC, int(F / (ZC + 9)), 0.4)), (2.9, ZC + 12, person(SEC, int(F / (ZC + 12)), 2.0))]
        base = frontfield(VW, VH, its, LZ, crowd_t=0)
        z = 1 + 1.6 * ease(lt / 0.8)
        cx, cy = VW / 2, zy(LZ)
        cw, ch = VW / z, VH / z
        crop = base.crop((int(cx - cw / 2), int(cy - ch / 2), int(cx - cw / 2) + int(cw), int(cy - ch / 2) + int(ch)))
        sc = crop.resize((VW, VH), Image.NEAREST); d = ImageDraw.Draw(sc)
        if t > T_DICK:                                     # telestrator circle draws on
            p = ease((t - T_DICK) / 0.4); n = int(40 * p)
            pts = [(VW / 2 + 38 * math.cos(2 * math.pi * i / 40 - 2), VH / 2 + 2 + 20 * math.sin(2 * math.pi * i / 40 - 2)) for i in range(n + 1)]
            if len(pts) > 1: d.line(pts, fill=ORANGE, width=2)
        tv = True
    else:   # 06_review and end card
        g = (0.83 * (1 - ease((t - T_SHORT + 0.1) / 0.6)) + 0.02, "INCHES" if t > T_SHORT + 0.2 else "10 YDS")
        if t < T_HE - 0.55:
            head = ["UNDER REVIEW"]; hl = (0,) if int(lt * 4) % 2 else ()
            sc = Image.new("RGB", (VW, VH), (30, 32, 44)); d = ImageDraw.Draw(sc)
            for x in range(0, VW, 12): d.line([x, 0, x, VH], fill=GRID)
            rect(d, 0, 130, VW, VH, (60, 62, 76))
            box(d, 52, 52, 128, 130, (20, 20, 28), GREY)                # review booth
            rect(d, 60, 60, 120, 100, (14, 16, 26)); txt(d, (90, 64), "REVIEW", RED, "ma")
            sec_ = int(ease(lt / max(0.5, T_HE - 0.7 - SPANS[k][0])) * 240); txt(d, (90, 80), f"{sec_ // 60}:{sec_ % 60:02d}", YEL, "ma")
            r_ = person(REF, 64, 0, "down"); sc.paste(r_, (20, 68), r_)
            rect(d, 22, 62, 58, 80, INK); rect(d, 23, 63, 57, 79, (40, 40, 52))   # the hood
            g = None
            tv = False
        else:
            head = ["4TH & INCHES"] if t > T_SHORT + 0.6 else ["UNDER REVIEW"]; hl = (0,)
            its = [(0.0, ZC, fan_spr(ZC, 0.9, "up")), (-1.15, ZC + 0.3, person(REF, int(F / (ZC + 0.3)), 0, "small"))]
            base = frontfield(VW, VH, its, LZ, crowd_t=lt)
            z = 1.9; cx, cy = VW / 2 - 12, zy(LZ) - 6
            cw, ch = VW / z, VH / z
            sc = base.crop((int(cx - cw / 2), int(cy - ch / 2), int(cx - cw / 2) + int(cw), int(cy - ch / 2) + int(ch))).resize((VW, VH), Image.NEAREST)
            d = ImageDraw.Draw(sc)
            if t > T_SHORT:                                           # SHORT stamp
                p = min(1.0, (lt - 2.3) / 0.12); s = "SHORT."
                bw = tw(s) + 10
                box(d, VW // 2 - bw // 2, 18, VW // 2 + bw // 2, 34, RED, WHITE); txt(d, (VW // 2, 22), s, WHITE, "ma")
            tv = True
    return sc, slow, head, hl, g, tv

def frame(t):
    im = bg(); d = ImageDraw.Draw(im); d.fontmode = "1"
    sc, slow, head, hl, g, tv = scene(t)
    box(d, VX + 3, VY - 2, VX + VW - 4, VY + VH + 1, INK, GREY)
    sc = sc.crop((3, 0, VW - 3, VH))
    im.paste(sc, (VX + 5, VY)) if False else im.paste(sc.crop((2, 0, sc.width - 2, VH - 1)), (VX + 5, VY))
    if tv:
        dd = ImageDraw.Draw(im)
        if int(t * 2) % 2: dd.ellipse([10, VY + 4, 14, VY + 8], fill=RED)
        txt(dd, (17, VY + 3), "LIVE", WHITE)
    badge(d, slow); header(d, head, hl)
    if g: gauge(d, 28, VY + VH - 30, *g)
    captions(d, t)
    return im

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    t0 = float(sys.argv[2]) if len(sys.argv) > 2 else 0; t1 = float(sys.argv[3]) if len(sys.argv) > 3 else TOTAL
    if len(sys.argv) > 4:   # stills: list of times
        for tt in sys.argv[4].split(","):
            frame(float(tt)).resize((W * 3, H * 3), Image.NEAREST).save(f"{out}/s_{float(tt):05.2f}.png")
        sys.exit()
    n0, n1 = int(t0 * FPS), int(t1 * FPS)
    for n in range(n0, n1):
        frame(n / FPS).resize((W * 6, H * 6), Image.NEAREST).save(f"{out}/f_{n:05d}.png", compress_level=1)
    print("total", TOTAL)
