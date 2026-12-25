"""ep62 v2: 16-bit renderer. Scene at 340x336 (x3), chunky HUD from px.py at 180x320 (x6).
python px16.py out_dir stills "t1,t2"   |   imported by render16.py"""
import math, os, sys, random
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px
from px import ease, SPANS, LINES, TOTAL, T_DICK, T_HE, T_SHORT, txt, tw, rect, box, FONT

SW, SH = 340, 336          # scene px, x3 -> 1020x1008 at (30, 336) final
OX, OY = 30, 336
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 - 0.47)

def quant(a, step=14):
    h, w = a.shape[:2]
    b = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]
    if a.ndim == 3: b = b[..., None]
    return np.clip(np.floor(a / step + 0.5 + b) * step, 0, 255)

def hsh(a, b):
    v = np.sin(a * 12.9898 + b * 78.233) * 43758.5453
    return v - np.floor(v)

# ---------------- sprites (48x104 base, shaded) ----------------
def dk(c, k=0.6): return tuple(int(v * k) for v in c)
def lt(c, k=1.35): return tuple(min(255, int(v * k + 12)) for v in c)

def srect(d, x0, y0, x1, y1, c, outline=True):
    if outline: d.rectangle([x0 - 1, y0 - 1, x1 + 1, y1 + 1], fill=dk(c, 0.45))
    d.rectangle([x0, y0, x1, y1], fill=c)
    if x1 - x0 >= 3:
        d.rectangle([x0, y0, x0, y1], fill=lt(c))
        d.rectangle([x1 - 1, y0, x1, y1], fill=dk(c, 0.75))

KINDS = {
    "fan":   dict(skin=(70, 176, 78), shirt=(70, 176, 78), pants=(70, 176, 78), sock=(70, 176, 78), shoe=(70, 176, 78), face="fan"),
    "sec":   dict(skin=(214, 164, 120), shirt=(34, 34, 42), pants=(150, 130, 96), sock=(40, 40, 40), shoe=(20, 20, 20), vest=True, face="man"),
    "ref":   dict(skin=(214, 164, 120), shirt=(235, 235, 230), pants=(26, 26, 30), sock=(26, 26, 30), shoe=(14, 14, 14), stripes=True, face="man", cap=(245, 245, 245)),
    "red":   dict(skin=(150, 100, 70), shirt=(196, 40, 44), pants=(230, 230, 222), sock=(196, 40, 44), shoe=(20, 20, 20), helmet=(196, 40, 44), num="12"),
    "white": dict(skin=(214, 164, 120), shirt=(236, 236, 230), pants=(236, 236, 230), sock=(30, 60, 150), shoe=(20, 20, 20), helmet=(30, 60, 150), num="54"),
    "chain": dict(skin=(150, 100, 70), shirt=(255, 140, 30), pants=(30, 30, 34), sock=(30, 30, 34), shoe=(14, 14, 14), face="man", cap=(255, 140, 30)),
}
_SPR = {}
def sprite(kind, phase=0.0, pose="run", back=False):
    key = (kind, round(phase % (2 * math.pi), 1), pose, back)
    if key in _SPR: return _SPR[key]
    k = KINDS[kind]; s = Image.new("RGBA", (48, 106), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    sw = math.sin(phase) if pose == "run" else 0.0
    lift_l = int(max(0, sw) * 9); lift_r = int(max(0, -sw) * 9)
    # legs
    for (x0, lift) in ((14, lift_l), (26, lift_r)):
        srect(d, x0, 62, x0 + 8, 92 - lift, k["pants"]); srect(d, x0, 84 - lift, x0 + 8, 98 - lift, k["sock"])
        srect(d, x0 - 2, 98 - lift, x0 + 9, 102 - lift, k["shoe"])
    # torso
    srect(d, 13, 24, 34, 62, k["shirt"])
    if k.get("helmet"): srect(d, 9, 24, 38, 34, k["shirt"])                     # pads
    if k.get("stripes"):
        for x in range(15, 34, 4): d.rectangle([x, 24, x + 1, 62], fill=(20, 20, 24))
    if k.get("vest"):
        d.rectangle([13, 40, 34, 44], fill=(250, 210, 40)); d.rectangle([13, 41, 34, 41], fill=(255, 240, 120))
    if k.get("num"):
        n = k["num"]; d.text((24 - tw(n) // 2, 36), n, font=FONT, fill=k["pants"] if kind == "red" else (30, 60, 150))
    # arms
    if pose == "up":
        srect(d, 4, 2, 11, 30, k["skin"]); srect(d, 36, 2, 43, 30, k["skin"])
    elif pose == "inch":                                   # hands held an inch apart in front
        srect(d, 6, 26, 12, 46, k["shirt"]); srect(d, 35, 26, 41, 46, k["shirt"])
        srect(d, 10, 44, 22, 50, k["shirt"]); srect(d, 25, 44, 37, 50, k["shirt"])
        srect(d, 19, 43, 22, 51, k["skin"]); srect(d, 25, 43, 28, 51, k["skin"])
    elif pose == "pole":
        srect(d, 6, 26, 12, 54, k["shirt"]); srect(d, 35, 26, 41, 44, k["shirt"]); srect(d, 35, 40, 41, 46, k["skin"])
    else:
        a = int(round(7 * sw))
        srect(d, 6, 26 + a, 12, 52 + a, k["shirt"] if kind != "fan" else k["skin"]); srect(d, 6, 48 + a, 12, 54 + a, k["skin"])
        srect(d, 35, 26 - a, 41, 52 - a, k["shirt"] if kind != "fan" else k["skin"]); srect(d, 35, 48 - a, 41, 54 - a, k["skin"])
    # head
    srect(d, 18, 20, 29, 25, k["skin"])                                          # neck
    if k.get("helmet"):
        srect(d, 14, 1, 33, 22, k["helmet"]); d.rectangle([16, 3, 19, 6], fill=lt(k["helmet"], 1.6))
        if not back:
            d.rectangle([16, 10, 31, 12], fill=(150, 150, 160)); d.rectangle([16, 15, 31, 16], fill=(150, 150, 160))
            d.rectangle([18, 13, 29, 14], fill=k["skin"])
        else:
            d.rectangle([22, 1, 25, 22], fill=(240, 240, 240))
    else:
        srect(d, 16, 3, 31, 21, k["skin"])
        if k.get("cap"): srect(d, 15, 1, 32, 6, k["cap"]); d.rectangle([13, 6, 34, 7], fill=dk(k["cap"], 0.8))
        if not back:
            if k["face"] == "fan":
                d.rectangle([18, 9, 21, 12], fill=(255, 255, 255)); d.rectangle([26, 9, 29, 12], fill=(255, 255, 255))
                d.rectangle([20, 10, 21, 11], fill=(10, 10, 10)); d.rectangle([26, 10, 27, 11], fill=(10, 10, 10))
                d.rectangle([20, 15, 27, 19], fill=(90, 20, 24)); d.rectangle([21, 18, 26, 19], fill=(230, 110, 130))
            else:
                d.rectangle([19, 10, 20, 11], fill=(20, 20, 20)); d.rectangle([27, 10, 28, 11], fill=(20, 20, 20))
                d.rectangle([21, 16, 26, 16], fill=dk(k["skin"], 0.6))
    _SPR[key] = s; return s

# ---------------- crowd + sky ----------------
_rnd = random.Random(11)
CROWD_COLS = [(200, 50, 50), (235, 235, 235), (40, 80, 190), (230, 180, 50), (90, 90, 110), (30, 30, 40), (200, 120, 60)]
CROWD = np.zeros((48, 1200, 3), np.float32)
for y in range(0, 48, 4):
    CROWD[y:y + 4] = (26 + y // 3, 30 + y // 3, 52 + y // 2)
    for x in range(0, 1200, 3):
        if _rnd.random() < 0.9:
            c = _rnd.choice(CROWD_COLS); CROWD[y + 1:y + 3, x:x + 2] = c
            CROWD[y + 1, x:x + 2] = (210, 160, 120) if _rnd.random() < 0.7 else (120, 80, 50)

def sky_and_stands(a, hor, camx, t, flash):
    H_ = a.shape[0]; top = int(hor) - 48
    yy = np.arange(H_)[:, None]
    g = np.clip(yy / max(1, top), 0, 1)
    a[:] = np.where((yy < top)[..., None], (np.array([8, 10, 26]) * (1 - g[..., None]) + np.array([30, 34, 74]) * g[..., None]), a)
    # light beams
    W_ = a.shape[1]
    for lx in (45, W_ - 45):
        for y in range(max(0, top - 60), max(0, top)):
            spread = (y - (top - 60)) * 0.9
            x0, x1 = int(lx - spread), int(lx + spread)
            a[y, max(0, x0):max(0, min(W_, x1))] += 10
    # stands
    off = int(camx * 6) % 500; W_ = a.shape[1]
    y0 = max(0, top); y1 = max(0, min(H_, int(hor)))
    if y1 > y0:
        a[y0:y1] = CROWD[y0 - top:y1 - top, 300 + off:300 + off + W_]
    rnd = random.Random(int(t * 15))
    for _ in range(int(flash)):
        fx, fy = rnd.randrange(W_), rnd.randrange(max(0, top), max(1, int(hor) - 1))
        if 0 <= fy < H_: a[max(0, fy - 1):fy + 2, max(0, fx - 1):fx + 2] = 255
    # light towers
    for lx in (45, W_ - 45):
        by = top - 70
        if by + 18 > 0:
            a[max(0, by + 18):max(0, top), lx - 1:lx + 2] = (60, 64, 80)
            for i in range(5):
                for j in range(3):
                    yy0 = by + j * 6; xx0 = lx - 14 + i * 6
                    if yy0 + 4 > 0: a[max(0, yy0):yy0 + 4, xx0:xx0 + 4] = (255, 250, 225)
    a[max(0, y1 - 2):y1] = (70, 72, 96)                                           # wall
    return a

# ---------------- perspective field ----------------
def field3d(cam, t, items=(), line_z=None, los_z=None, w=SW, h=SH, flash=4, dim=1.0, trail=()):
    """cam: x, z, h (height yd), f (px), hor (screen y of horizon)"""
    cx, cz, ch, f, hor = cam["x"], cam["z"], cam["h"], cam["f"], cam["hor"]
    a = np.zeros((h, w, 3), np.float32)
    ys = np.arange(h)[:, None].astype(np.float32); xs = np.arange(w)[None, :].astype(np.float32)
    dy = np.maximum(ys - hor, 0.5); dz = f * ch / dy; Z = cz + dz; X = cx + (xs - w / 2) * dz / f
    ground = (ys > hor) & np.ones_like(X, bool)
    stripe = (np.floor(Z / 5) % 2)[..., None]
    base = np.where(stripe > 0, np.array([50, 148, 60]), np.array([42, 128, 50])).astype(np.float32) * np.ones_like(X)[..., None]
    grain = hsh(np.floor(X * 4), np.floor(Z * 4))[..., None]
    base *= (0.9 + 0.2 * grain)
    rowpx = dz / dy
    lw = np.maximum(0.1, 0.6 * rowpx)
    ydl = np.abs(Z - np.round(Z / 5) * 5) < lw
    hashm = (np.abs(Z - np.round(Z)) < np.maximum(0.06, 0.6 * rowpx)) & (np.abs(np.abs(X) - 3.1) < 0.35)
    side = np.abs(X) > 26.67
    sl = side & (np.abs(X) < 27.5)
    near = (rowpx < 0.9)
    base = np.where(((ydl & ~side) | hashm | sl)[..., None] & near[..., None], np.array([236, 236, 226], np.float32), base)
    base = np.where((side & ~sl)[..., None], np.array([34, 96, 44], np.float32) * (0.9 + 0.2 * grain), base)
    wall = Z > 112
    base = np.where(wall[..., None], np.array([44, 48, 70], np.float32) * np.ones_like(base), base)
    light = 1.12 - 0.35 * np.clip(dz / 90, 0, 1) - 0.12 * np.clip((np.abs(X) - 18) / 20, 0, 1)
    base *= light[..., None] * dim
    a = np.where(ground[..., None], base, a)
    a = sky_and_stands(a, hor, cx, t, flash) if hor > 0 else a
    a = quant(a)
    im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA")
    # sprites, far to near, with drop shadows
    def proj(xw, zw):
        dzz = zw - cz
        if dzz <= 0.3: return None
        return w / 2 + (xw - cx) * f / dzz, hor + f * ch / dzz, f / dzz
    for (xw, zw, spr, hyd, alpha) in sorted(list(trail) + [(i + (255,)) if len(i) == 4 else i for i in items], key=lambda i: -i[1]):
        p = proj(xw, zw)
        if not p: continue
        sx, sy, sc = p; ph = max(2, int(hyd * sc)); pw = max(1, int(ph * spr.width / spr.height))
        if ph > 900: continue
        d.ellipse([sx - pw * 0.45, sy - ph * 0.04, sx + pw * 0.45, sy + ph * 0.03], fill=(0, 20, 0, 90 * alpha // 255))
        sp = spr.resize((pw, ph), Image.NEAREST)
        if alpha < 255:
            al = sp.split()[3].point(lambda v: v * alpha // 255); sp.putalpha(al)
        im.paste(sp, (int(sx - pw / 2), int(sy - ph)), sp)
    # chroma key: paint where the pixel is green, like the real thing
    arr = np.asarray(im).astype(np.int16)
    green = (arr[..., 1] > arr[..., 0] + 16) & (arr[..., 1] > arr[..., 2] + 16) & (arr[..., 1] > 40)
    out = arr.copy()
    for zl, col in ((los_z, (60, 130, 255)), (line_z, (255, 214, 20))):
        if zl is None: continue
        m = ground & (np.abs(Z - zl) < np.maximum(0.3, 1.1 * rowpx)) & (np.abs(X) < 26.67) & green
        shade = (0.92 + 0.12 * hsh(np.floor(X * 3), 1.0))
        for c in range(3): out[..., c] = np.where(m, np.clip(col[c] * shade, 0, 255), out[..., c])
    return Image.fromarray(out.astype(np.uint8)), proj

def solve_fan(dzl, ch, hyd=2.0, c=0.43):
    return dzl * (ch - c * hyd) / ch

def sparkle(d, x, y, s, col=(255, 240, 150)):
    d.rectangle([x - s, y, x + s, y], fill=col); d.rectangle([x, y - s, x, y + s], fill=col); d.point((x, y), fill=(255, 255, 255))

# ---------------- scenes ----------------
LZ = 38.0
def cam(x=0, z=0, h=6, f=300, hor=80): return dict(x=x, z=z, h=h, f=f, hor=hor)

def sc_hook(t, lt_, u):
    c = cam(x=-2 + 4 * u, z=14 + 5 * u, h=8 - 2 * u, f=300 + 40 * u, hor=58)
    ph = 0
    its = [(-8 + 4 * i, 29.2, sprite("red", 0, "stand", back=True), 2.0) for i in range(5)] + [(0, 24.5, sprite("red", 0, "stand", back=True), 2.0)]
    its += [(-10 + 5 * i, 31.2, sprite("white", 0, "stand"), 2.0) for i in range(5)] + [(-4, 36, sprite("white", 0, "stand"), 2.0), (6, 37, sprite("white", 0, "stand"), 2.0)]
    lz = LZ if lt_ > 0.55 else None
    im, proj = field3d(c, t, its, line_z=lz, los_z=30)
    d = ImageDraw.Draw(im)
    if 0.55 < lt_ < 1.6:                                   # sparks sweep along the line
        rnd = random.Random(5)
        for i in range(40):
            xw = -26 + 52 * rnd.random(); born = 0.55 + (xw + 26) / 52 * 0.35
            age = lt_ - born
            if 0 <= age < 0.5:
                p = proj(xw, LZ)
                if p: sparkle(d, int(p[0]), int(p[1] - age * 40 * rnd.random()), 2 if age < 0.25 else 1)
    return im

def panel(d, x0, y0, x1, y1, label, col):
    lw_ = tw(label) + 8; d.rectangle([x0, y1 - 13, x0 + lw_, y1], fill=(10, 12, 24)); txt(d, (x0 + 4, y1 - 10), label, col)

def sc_paint(t, lt_, u):
    tall = Image.new("RGB", (SW, 520), (14, 20, 44)); d = ImageDraw.Draw(tall)
    for x in range(0, SW, 16): d.line([x, 0, x, 520], fill=(22, 30, 62))
    for y in range(0, 520, 16): d.line([0, y, SW, y], fill=(22, 30, 62))
    c = cam(x=0, z=12, h=8, f=260, hor=30)
    its = [(-6 + 6 * i, 29.2, sprite("red", 0, "stand", back=True), 2.0) for i in range(3)] + [(-3 + 6 * i, 31.2, sprite("white", 0, "stand"), 2.0) for i in range(2)]
    a, _ = field3d(c, t, its, line_z=None, los_z=30, w=280, h=150, flash=3)
    b, _ = field3d(c, t, its, line_z=35, los_z=30, w=280, h=150, flash=3)
    for (yy, cc) in ((24, (240, 240, 232)), (350, (255, 214, 20))):
        d.rectangle([27, yy - 3, 312, yy + 152], fill=(10, 12, 24)); d.rectangle([28, yy - 2, 311, yy + 151], fill=cc)
    tall.paste(a, (30, 24)); panel(d, 30, 24, 309, 173, "STADIUM", (240, 240, 232))
    tall.paste(b, (30, 350)); panel(d, 30, 350, 309, 499, "YOUR TV", (255, 214, 20))
    # broadcast truck rack
    d.rectangle([108, 210, 232, 312], fill=(8, 10, 20)); d.rectangle([110, 212, 230, 310], fill=(44, 50, 70))
    for r in range(4):
        d.rectangle([116, 218 + r * 12, 224, 226 + r * 12], fill=(24, 28, 40))
        for j in range(6):
            on = (int(lt_ * 12) + r * 3 + j * 5) % 7 < 3
            d.rectangle([120 + j * 6, 221 + r * 12, 122 + j * 6, 223 + r * 12], fill=(60, 255, 90) if on else (20, 60, 30))
    n = int(lt_ * 60) % 100000
    d.rectangle([116, 268, 224, 304], fill=(6, 8, 14)); txt(d, (170, 272), "FRAME", (130, 140, 170), "ma"); txt(d, (170, 288), f"{n:05d}", (255, 214, 20), "ma")
    # cables with pulses
    for (xa, ya, xb, yb) in ((170, 176, 170, 210), (170, 312, 170, 347)):
        d.line([xa, ya, xb, yb], fill=(70, 74, 96), width=3)
        for k in range(3):
            py = ya + ((lt_ * 80 + k * 13) % (yb - ya))
            d.rectangle([xa - 2, py - 2, xa + 2, py + 2], fill=(255, 230, 80))
    oy = int(ease(min(1, u * 1.15)) * (520 - SH))
    return tall.crop((0, oy, SW, oy + SH))

CELL = 16
def sc_green(t, lt_, u):
    im = Image.new("RGB", (SW, SH), (14, 20, 44)); d = ImageDraw.Draw(im)
    for x in range(0, SW, 16): d.line([x, 0, x, SH], fill=(22, 30, 62))
    cols, rows = 18, 15; gx, gy = (SW - cols * CELL) // 2, 44
    rnd = random.Random(3)
    def cell(r, c):
        if r == 3: return (236, 236, 226)
        if c in (9, 10) and 4 <= r <= 11: return (196, 40, 44) if r % 3 else (236, 236, 230)
        if c in (8, 9, 10, 11) and r in (12,): return (24, 24, 24)
        g = rnd.random(); return (40 + int(16 * g), 128 + int(36 * g), 48 + int(14 * g))
    grid = [[cell(r, c) for c in range(cols)] for r in range(rows)]
    band = (7, 8); n = 2 * cols; scan = min(n, u * 1.3 * n)
    for r in range(rows):
        for c in range(cols):
            v = grid[r][c]; x0, y0 = gx + c * CELL, gy + r * CELL
            isg = v[1] > v[0] + 16 and v[1] > v[2] + 16
            idx = (r - band[0]) * cols + c
            painted = r in band and idx < scan and isg
            if painted: v = (255, 214, 20)
            pop = 1 if (r in band and 0 <= scan - idx < 1.2 and isg) else 0
            d.rectangle([x0 - pop, y0 - pop, x0 + CELL - 2 + pop, y0 + CELL - 2 + pop], fill=v)
            d.rectangle([x0 - pop, y0 - pop, x0 + CELL - 2 + pop, y0 - pop], fill=lt(v, 1.15))
            d.rectangle([x0 - pop, y0 + CELL - 3 + pop, x0 + CELL - 2 + pop, y0 + CELL - 2 + pop], fill=dk(v, 0.8))
            if r in band and idx < scan and not isg: txt(d, (x0 + 4, y0 + 4), "X", (255, 60, 60))
    if scan < n:
        i = int(scan); r, c = band[0] + i // cols, i % cols
        bx = gx + c * CELL + CELL // 2
        d.rectangle([bx - 1, gy - 6, bx + 1, gy + rows * CELL + 4], fill=(255, 250, 200))
        d.rectangle([gx + c * CELL - 3, gy + r * CELL - 3, gx + c * CELL + CELL, gy + r * CELL + CELL], outline=(255, 255, 255), width=2)
        rnd2 = random.Random(int(lt_ * 30))
        for _ in range(5): sparkle(d, bx + rnd2.randint(-10, 10), gy + r * CELL + rnd2.randint(-10, 18), 1)
    txt(d, (gx, 14), "KEY:", (240, 240, 232))
    for i, cc in enumerate([(42, 130, 50), (50, 150, 60), (60, 166, 70)]):
        d.rectangle([gx + 40 + i * 14, 12, gx + 50 + i * 14, 22], fill=cc)
    txt(d, (gx + 90, 14), "= PAINT IT", (255, 214, 20))
    txt(d, (gx, gy + rows * CELL + 10), "NOT GREEN", (255, 90, 90)); txt(d, (gx + 90, gy + rows * CELL + 10), "= SKIP", (255, 90, 90))
    z = 1.0 + 0.12 * u
    if z > 1.001:
        cw, chh = int(SW / z), int(SH / z); x0 = (SW - cw) // 2; y0 = (SH - chh) // 2
        im = im.crop((x0, y0, x0 + cw, y0 + chh)).resize((SW, SH), Image.NEAREST)
    return im

def sc_body(t, lt_, u):
    c = cam(x=0, z=LZ - 22 - 3 * u, h=4.5, f=320, hor=70)
    zr = LZ + 12 - 22 * ease(u * 1.05)
    ph = lt_ * (6 if abs(u - 0.5) < 0.2 else 14)
    its = [(1.0, zr, sprite("red", ph, "run"), 2.0)]
    its += [(-5, zr + 5 + 2 * u, sprite("white", ph + 1, "run"), 2.0), (6, zr + 7, sprite("white", ph + 2, "run"), 2.0)]
    trail = []
    if abs(u - 0.5) < 0.2:
        for k in range(1, 4): trail.append((1.0, zr + k * 0.9, sprite("red", ph - k * 0.5, "run"), 2.0, 70 - k * 15))
    im, _ = field3d(c, t, its, line_z=LZ, los_z=30, trail=trail)
    return im

def fan_cam(dzl, ch=3.0, f=300):
    return cam(x=0, z=LZ - dzl, h=ch, f=f, hor=110)

def sc_fan(t, lt_, u):
    dzl = 14.0; c = fan_cam(dzl); zstop = c["z"] + solve_fan(dzl, 3.0)
    p = ease(min(1, u / 0.82)); zf = LZ + 40 - (LZ + 40 - zstop) * p
    ph = lt_ * 14 if u < 0.82 else 0
    c["x"] = 0.4 * math.sin(lt_ * 9) * (1 - p)                                   # handheld shake
    its = [(0.0, zf, sprite("fan", ph, "run" if u < 0.82 else "up"), 2.0)]
    for i, xo in enumerate((-3.5, 4.0)):
        zs = zf + 8 + 3 * i + 12 * max(0, u - 0.82)
        its.append((xo + 0.5 * math.sin(lt_ * 3 + i), zs, sprite("sec", ph + 1.5 * i, "run"), 2.0))
    im, _ = field3d(c, t, its, line_z=LZ, flash=6 + 30 * u)
    return im

def sc_dick(t, lt_, u):
    dzl = 14.0; c = fan_cam(dzl); zstop = c["z"] + solve_fan(dzl, 3.0)
    zm = 1 + 1.7 * ease(lt_ / 0.7)
    c["f"] = 300 * zm
    yl = SH * 0.52; c["hor"] = yl - c["f"] * c["h"] / dzl
    its = [(0.0, zstop, sprite("fan", 0, "up"), 2.0), (-3.5, zstop + 9, sprite("sec", 0.3, "run"), 2.0), (4.0, zstop + 12, sprite("sec", 2.0, "run"), 2.0)]
    im, _ = field3d(c, t, its, line_z=LZ, flash=2, dim=0.85)
    d = ImageDraw.Draw(im)
    if t > T_DICK:
        pp = ease((t - T_DICK) / 0.4); n = int(48 * pp)
        rx, ry = 66, 30
        pts = [(SW / 2 + rx * math.cos(2 * math.pi * i / 48 - 2.2), yl + 4 + ry * math.sin(2 * math.pi * i / 48 - 2.2)) for i in range(n + 1)]
        if len(pts) > 1:
            d.line(pts, fill=(160, 60, 0), width=6); d.line(pts, fill=(255, 140, 20), width=4); d.line(pts, fill=(255, 220, 140), width=1)
    return im

def sc_review(t, lt_, u):
    if t < T_HE - 0.55:
        im = Image.new("RGB", (SW, SH), (16, 16, 26)); d = ImageDraw.Draw(im, "RGBA")
        for y in range(0, SH, 4): d.line([0, y, SW, y], fill=(20, 20, 32))
        d.rectangle([0, 250, SW, SH], fill=(40, 40, 54))
        # monitor shows the freeze frame
        mc = fan_cam(14.0); mc["f"] = 300 * 0.5 * 1.8; mc["hor"] = 110 * 0.52 - mc["f"] * 3.0 / 14.0
        mon, _ = field3d(mc, t, [(0.0, LZ - 14 + solve_fan(14, 3.0), sprite("fan", 0, "up"), 2.0)], line_z=LZ, w=150, h=110, flash=0)
        d.rectangle([166, 110, 326, 230], fill=(6, 6, 10)); im.paste(mon, (171, 115))
        d.polygon([(166, 110), (110, 70), (110, 260), (166, 230)], fill=(120, 200, 255, 26))   # monitor glow
        r = sprite("ref", 0, "stand", back=True).resize((96, 212), Image.NEAREST); im.paste(r, (80, 70), r)
        d.rectangle([70, 52, 172, 118], fill=(12, 12, 16)); d.rectangle([72, 54, 170, 116], fill=(34, 34, 44))   # hood
        sec_ = int(ease(lt_ / max(0.5, T_HE - 0.7 - SPANS["06_review"][0])) * 240)
        d.rectangle([20, 14, 150, 44], fill=(6, 6, 10)); txt(d, (28, 18), "REVIEW", (255, 60, 60)); txt(d, (28, 30), f"{sec_ // 60}:{sec_ % 60:02d}", (255, 214, 20))
        return im
    dzl = 14.0; c = fan_cam(dzl); zstop = c["z"] + solve_fan(dzl, 3.0)
    push = ease((t - (T_HE - 0.55)) / 3.0)
    c["f"] = 300 * (1.35 + 0.25 * push); c["hor"] = SH * 0.55 - c["f"] * c["h"] / dzl; c["x"] = -0.6
    shake = 0
    if t > T_SHORT: shake = max(0, 1 - (t - T_SHORT) / 0.35) * 3 * math.sin(t * 90)
    c["x"] += shake * 0.05
    its = [(0.0, zstop, sprite("fan", 0, "up"), 2.0), (-1.4, zstop + 0.4, sprite("ref", 0, "inch"), 2.0),
           (-3.2, zstop + 1.0, sprite("chain", 0, "pole"), 2.0), (2.6, zstop + 1.0, sprite("chain", 0, "pole"), 2.0)]
    im, proj = field3d(c, t, its, line_z=LZ, flash=4 + (40 if t > T_SHORT else 0))
    d = ImageDraw.Draw(im)
    pa, pb = proj(-3.2 + 0.4, zstop + 1.0), proj(2.6 + 0.4, zstop + 1.0)
    if pa and pb:                                                       # poles + the chain at line height
        for p_ in (pa, pb):
            x = int(p_[0] + 0.25 * p_[2]); top = int(p_[1] - 2.8 * p_[2])
            d.rectangle([x - 2, top, x + 2, int(p_[1])], fill=(255, 140, 30)); d.rectangle([x - 6, top - 6, x + 6, top + 2], fill=(255, 214, 20))
        yl = proj(0, LZ)[1] if proj(0, LZ) else pa[1]
        y_ch = int(pa[1] - 0.94 * pa[2])
        for xx in range(int(pa[0] + 0.25 * pa[2]), int(pb[0] + 0.25 * pb[2]), 4):
            d.rectangle([xx, y_ch, xx + 2, y_ch + 1], fill=(190, 190, 200))
    return im

SCENES = {"00_hook": sc_hook, "01_paint": sc_paint, "02_green": sc_green, "03_body": sc_body,
          "04_fan": sc_fan, "05_dick": sc_dick, "06_review": sc_review}

def hud_info(k, t, lt_, u):
    slow, head, hl, g, live = None, ["HOW DOES THE", "FIRST DOWN LINE", "WORK?"], (1,), (0.83, "10 YDS"), True
    if k == "01_paint": head, hl, g, live = ["IT'S NOT ON", "THE FIELD."], (), None, False
    if k == "02_green": head, hl, slow, g, live = ["GREEN = PAINT"], (0,), "1/32", None, False
    if k == "03_body":
        head, hl = ["NOT GREEN", "= BEHIND"], (1,)
        slow = "1/4" if abs(u - 0.5) < 0.2 else None
    if k == "04_fan": head, hl = ["2014"], (0,)
    if k == "05_dick": head, hl, slow = ["GREEN = PAINT"], (0,), "1/32"
    if k == "06_review":
        g = (0.83 * (1 - ease((t - T_SHORT + 0.1) / 0.6)) + 0.02, "INCHES" if t > T_SHORT + 0.2 else "10 YDS")
        if t < T_HE - 0.55: head, hl, g, live = ["UNDER REVIEW"], (0,) if int(lt_ * 4) % 2 else (), None, False
        else: head, hl = (["4TH & INCHES"] if t > T_SHORT + 0.6 else ["UNDER REVIEW"]), (0,)
    return slow, head, hl, g, live

def post(sc):
    """x3 upscale, bloom, scanlines"""
    a = cv2.resize(np.asarray(sc), (SW * 3, SH * 3), interpolation=cv2.INTER_NEAREST)
    small = cv2.resize(a, (SW * 3 // 4, SH * 3 // 4), interpolation=cv2.INTER_AREA)
    lum = small.max(axis=2)
    br = (small * (lum[..., None] > 200)).astype(np.uint8)
    glow = cv2.GaussianBlur(br, (0, 0), 7)
    glow = cv2.resize(glow, (SW * 3, SH * 3), interpolation=cv2.INTER_LINEAR)
    a = cv2.addWeighted(a, 1.0, glow, 0.85, 0)
    a[2::3] = (a[2::3] * 0.86).astype(np.uint8)
    return a

def frame16(t):
    k = px.which(t); s0 = SPANS[k][0]; lt_ = t - s0
    i = LINES.index(k); nxt = SPANS[LINES[i + 1]][0] if i + 1 < len(LINES) else TOTAL
    u = lt_ / max(0.1, nxt - s0)
    sc = SCENES[k](t, lt_, u)
    slow, head, hl, g, live = hud_info(k, t, lt_, u)
    # chunky HUD base
    im = px.bg(); d = ImageDraw.Draw(im); d.fontmode = "1"
    box(d, 3, 54, 176, 225, px.INK, px.GREY)
    px.badge(d, slow); px.header(d, head, hl); px.captions(d, t)
    big = cv2.resize(np.asarray(im), (1080, 1920), interpolation=cv2.INTER_NEAREST).copy()
    s = post(sc)
    if lt_ < 0.12 and i > 0:                                 # flash cut
        s = cv2.addWeighted(s, 0.5, np.full_like(s, 255), 0.5, 0)
    big[OY:OY + SH * 3, OX:OX + SW * 3] = s
    # overlays: LIVE, gauge, SHORT stamp
    ov = Image.new("RGBA", (180, 320), (0, 0, 0, 0)); od = ImageDraw.Draw(ov); od.fontmode = "1"
    if live:
        if int(t * 2) % 2: od.ellipse([9, 59, 13, 63], fill=px.RED)
        rect(od, 7, 57, 41, 66, (6, 8, 18, 200));
        if int(t * 2) % 2: od.ellipse([9, 59, 13, 63], fill=px.RED)
        txt(od, (16, 58), "LIVE", px.WHITE)
    if g: px.gauge(od, 28, 194, *g)
    if k == "06_review" and t > T_SHORT:
        sz = "SHORT."; bw = tw(sz) + 12; jit = int(2 * max(0, 1 - (t - T_SHORT) / 0.3) * math.sin(t * 80))
        box(od, 90 - bw // 2 + jit, 74, 90 + bw // 2 + jit, 92, px.RED, px.WHITE); txt(od, (90 + jit, 79), sz, px.WHITE, "ma")
    ovb = cv2.resize(np.asarray(ov), (1080, 1920), interpolation=cv2.INTER_NEAREST)
    al = ovb[..., 3:4].astype(np.float32) / 255
    big = (big * (1 - al) + ovb[..., :3] * al).astype(np.uint8)
    return big

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for tt in sys.argv[3].split(","):
        Image.fromarray(frame16(float(tt))).resize((360, 640), Image.LANCZOS).save(f"{out}/s_{float(tt):05.2f}.png")
