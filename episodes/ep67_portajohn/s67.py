"""ep67: the Porta-John Man. Nature doc. Full-frame 1080x1920, no HUD, TikTok captions."""
import math, os, sys, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px, ps1, r64, r128, world128 as w
from r64 import Cam, T, RX, RY, RZ, cuboid, EMIT, NOCULL, ease
from px import SPANS, LINES, TOTAL
FW, FH = 1080, 1920
r128.install(); r128.RW, r128.RH = FW, FH
render = lambda *a, **k: r128.render(*a, W=FW, H=FH, **k)
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FSI = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf" if os.path.exists("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf") else FB
CAPF = ImageFont.truetype(FB, 92); LTF = ImageFont.truetype(FB, 54); LTS = ImageFont.truetype(FSI, 44)
NIGHT = ((8, 10, 24), (30, 34, 62))
w.KINDS["pj"] = dict(skin=(168, 186, 150), shirt=(168, 186, 150), pants=(168, 186, 150), sock=(168, 186, 150), shoe=(150, 168, 132), fanface=True)
w.KINDS["pjw"] = dict(skin=(176, 184, 156), shirt=(176, 184, 156), pants=(176, 184, 156), sock=(176, 184, 156), shoe=(150, 168, 132), fanface=True, hair=(70, 60, 40))
w.KINDS["babyqb"] = dict(skin=(168, 186, 150), shirt=(190, 30, 36), pants=(236, 226, 200), sock=(190, 30, 36), shoe=(24, 24, 26), helmet=(190, 30, 36), pads=True, glove=(168, 186, 150), stripe=(240, 240, 240))
BLUE = (40, 92, 186); LIQ = (30, 110, 210)

def W(word, after=0.0, dflt=None):
    r = px.wt(word, after); return r[0] if r else dflt
def span(k): return SPANS[k]
def nxt(k):
    i = LINES.index(k); return SPANS[LINES[i + 1]][0] if i + 1 < len(LINES) else TOTAL

# ---------------- sets ----------------
def porta(m, x, cut=False, num=None):
    M = T(x, 0, 0)
    cuboid(m, M, (1.25, 1.25, 0.06), (60, 64, 76), (0, 0, 0.03))                        # floor
    cuboid(m, M, (1.25, 0.06, 2.4), BLUE, (0, 0.6, 1.2))                                # back
    for sx in (-1, 1): cuboid(m, M, (0.06, 1.25, 2.4), BLUE, (sx * 0.6, 0, 1.2))
    cuboid(m, M, (1.35, 1.35, 0.12), (232, 232, 236), (0, 0, 2.46))                    # roof
    for sx in (-1, 1): cuboid(m, M, (0.02, 0.5, 0.08), (232, 232, 236), (sx * 0.64, -0.2, 2.2))
    if not cut:
        cuboid(m, M, (1.25, 0.06, 2.4), BLUE, (0, -0.6, 1.2))
        cuboid(m, M, (0.9, 0.02, 0.24), (238, 238, 240), (0, -0.635, 2.0))
        cuboid(m, M, (0.18, 0.04, 0.08), (230, 60, 50), (0.4, -0.64, 1.2))            # occupied tab
    cuboid(m, M, (1.1, 0.6, 0.55), (52, 110, 196), (0, 0.27, 0.3))                     # seat box
    w.disk_ring(m, M @ T(0, 0.25, 0.58) @ RX(math.pi), 0.0, 0.17, (12, 16, 30))         # hole
    w.disk_ring(m, M @ T(0, 0.25, 0.579) @ RX(math.pi), 0.17, 0.24, (230, 230, 236))   # seat ring

def chamber(m, x, who=None):
    M = T(x, 0, 0)
    cuboid(m, M, (2.6, 0.08, 2.6), (92, 104, 140), (0, 1.0, -1.3))                     # back wall
    for sx in (-1, 1): cuboid(m, M, (0.08, 2.0, 2.6), (84, 96, 130), (sx * 1.3, 0, -1.3))
    w.sph(m, M, (0.12, 0.12, 0.06), (255, 236, 190), (0, 0.6, -0.05), EMIT)
    cuboid(m, M, (2.6, 2.0, 0.08), (36, 40, 60), (0, 0, -2.6))
    m.quad([(x - 1.3, -1.0, -1.3), (x + 1.3, -1.0, -1.3), (x + 1.3, 1.0, -1.3), (x - 1.3, 1.0, -1.3)], (60, 150, 240), (0, 0, 1), EMIT)
    m.quad([(x - 1.3, -1.0, -2.6), (x + 1.3, -1.0, -2.6), (x + 1.3, -1.0, -1.3), (x - 1.3, -1.0, -1.3)], (26, 96, 196), (0, -1, 0), EMIT)
    w.frus(m, T(x, 0.25, 0.3), 0.17, 0.2, 0.32, (30, 34, 46))                          # chute
    if who: who(m)

def soil(m, xs):
    x0, x1 = min(xs) - 6, max(xs) + 6
    m.quad([(x0, -1.02, -4), (x1, -1.02, -4), (x1, -1.02, -2.7), (x0, -1.02, -2.7)], (70, 52, 38), (0, -1, 0))
    edges = sorted([(x - 1.38, x + 1.38) for x in xs]); cur = x0
    for a, b in edges:
        m.quad([(cur, -1.02, -2.7), (a, -1.02, -2.7), (a, -1.02, 0), (cur, -1.02, 0)], (78, 58, 42), (0, -1, 0)); cur = b
    m.quad([(cur, -1.02, -2.7), (x1, -1.02, -2.7), (x1, -1.02, 0), (cur, -1.02, 0)], (78, 58, 42), (0, -1, 0))
    m.quad([(x0, -1.02, 0), (x1, -1.02, 0), (x1, 8, 0), (x0, 8, 0)], (90, 92, 98), (0, 0, 1))      # concrete

def pjman(m, x=0.0, pose="stand", yaw=math.pi, kind="pj", prop=None, extra=None):
    w.person(m, kind, x, -0.05, yaw, 0, pose, z0=-2.39, prop=prop)
    if extra: extra(m)

def foam_finger(m, Hd):
    cuboid(m, Hd @ T(0, 0.04, -0.1), (0.2, 0.08, 0.26), (255, 210, 30), (0, 0, 0))
    cuboid(m, Hd @ T(0, 0.04, -0.1), (0.06, 0.07, 0.3), (255, 210, 30), (0.03, 0, 0.26))

def lamp_glow(img, pts, col=(255, 210, 140), s=0.5, r=180):
    lay = np.zeros(img.shape, np.float32)
    for (x, y) in pts: cv2.circle(lay, (int(x), int(y)), r, col, -1)
    lay = cv2.GaussianBlur(lay, (0, 0), r * 0.6)
    return np.clip(img.astype(np.float32) + lay * s, 0, 255).astype(np.uint8)

# ---------------- scenes ----------------
def sc_this(t, lt_, u):
    p = ease(u)
    cam = Cam((-1.0 + 1.5 * p, -9.5 + 4.0 * p, 2.2 - 0.4 * p), (0.3, 0, 1.3), 40)
    def act(m):
        for i, x in enumerate((-4.2, -2.8, -1.4, 0, 1.4, 2.8)): porta(m, x)
        m.quad([(-30, -12, 0), (30, -12, 0), (30, 12, 0), (-30, 12, 0)], (84, 86, 92), (0, 0, 1))
        for x in (-6, 5): w.frus(m, T(x, -1.5, 0), 0.07, 0.07, 6, (50, 50, 56), (0, 0, 6)); w.sph(m, T(x, -1.5, 6.1), 0.25, (255, 226, 170), (0, 0, 0), EMIT)
        cuboid(m, T(0, 6, 0), (40, 1, 14), (36, 38, 54), (0, 0, 7))
        cuboid(m, T(0, 5.4, 0), (8, 0.1, 1.2), (220, 220, 225), (0, 0, 9.2), EMIT)
    img = render(cam, act, world=False, bg=NIGHT, focus=float(9.5 - 4 * p), dof=0.4)
    uu, vv, _ = cam.proj(np.array([[-6, -1.5, 6.1], [5, -1.5, 6.1]], np.float32), FW, FH)
    return lamp_glow(img, list(zip(uu, vv)), s=0.55)

def section_cam(u, tgt=(0, 0, -0.6), dist=7.0, fov=44, dx=0.0):
    return Cam((tgt[0] + dx + 0.4 * math.sin(u * 1.5), -dist, tgt[2] + 0.6), tgt, fov)

def base_section(m, who=None, xs=(0.0,)):
    soil(m, xs)
    for x in xs: porta(m, x, cut=True); chamber(m, x, who if x == xs[0] else None)

def sc_since(t, lt_, u):
    cam = section_cam(u, (0, 0, -0.3), 7.6 - 1.2 * ease(u), 46)
    return render(cam, lambda m: base_section(m, lambda mm: pjman(mm, prop=foam_finger)), world=False, bg=NIGHT, focus=7.0, dof=0.3)

def sc_hears(t, lt_, u):
    cam = Cam((0.9, -3.2, -0.5), (0, 0.1, -0.85), 36)
    def ear(m):
        w.person(m, "pj", 0, -0.05, math.pi, 0, "inch", z0=-2.39)
    img = render(cam, lambda m: base_section(m, ear), world=False, bg=NIGHT, focus=3.3, dof=0.5)
    im = Image.fromarray(img); d = ImageDraw.Draw(im, "RGBA")
    for k in range(3):
        r = 80 + ((lt_ * 120 + k * 70) % 210)
        d.arc([FW / 2 - r, 260 - r, FW / 2 + r, 260 + r], 20, 160, fill=(255, 255, 255, int(200 - r * 0.7)), width=8)
    return np.asarray(im)

def chips(m, t0, t, x=0.0, n=10, seed=1):
    rnd = random.Random(seed)
    for i in range(n):
        born = t0 + i * 0.13; a = t - born
        if a < 0: continue
        z = 0.2 - 3.2 * a * a - 0.2 * i % 1
        if z < -0.85: continue
        cuboid(m, T(x + rnd.uniform(-0.15, 0.15), 0.05 + rnd.uniform(-0.1, 0.1), z) @ RZ(a * 6 + i) @ RX(a * 4), (0.12, 0.12, 0.015), (240, 190, 60))

def sc_nachos(t, lt_, u):
    cam = Cam((0.8, -3.6, -0.2), (0, 0.1, -0.7), 40)
    def act(m):
        base_section(m, lambda mm: w.person(mm, "pj", 0, -0.05, math.pi, 0, "reach", z0=-2.39))
        chips(m, span("03_nachos")[0], t)
        for i in range(6):
            a = (t * 1.3 + i / 6) % 1.0; w.sph(m, T(0.05 * math.sin(i), 0.1, 0.2 - 1.0 * a), (0.03, 0.03, 0.05), (255, 150, 20))
    return render(cam, act, world=False, bg=NIGHT, focus=3.6, dof=0.5)

def glasses(m):
    for sx in (-0.045, 0.045): w.disk_ring(m, T(sx, 0.08 - 0.12, -0.6) @ RX(math.pi / 2), 0.03, 0.038, (20, 20, 20))

def sc_mail(t, lt_, u):
    cam = Cam((0.55, -2.4, -0.45), (0, 0.05, -0.72), 34)
    unroll = ease(min(1, lt_ / 1.2))
    def act(m):
        def who(mm):
            w.person(mm, "pj", 0, -0.05, math.pi, 0, "holdball", z0=-2.39)
            cuboid(mm, T(0, -0.25, -0.82 + 0.3 * (1 - unroll)), (0.34, 0.01, 0.12 + 0.5 * unroll), (246, 246, 240), (0, 0, 0))
            for sx in (-0.05, 0.05): cuboid(mm, T(sx, -0.03, -0.43), (0.075, 0.012, 0.05), (16, 16, 16), (0, 0, 0))
            cuboid(mm, T(0, -0.03, -0.43), (0.03, 0.012, 0.012), (16, 16, 16), (0, 0, 0))
        base_section(m, who)
    img = render(cam, act, world=False, bg=NIGHT, focus=2.4, dof=0.6)
    if unroll > 0.6:
        im = Image.fromarray(img); d = ImageDraw.Draw(im); f = ImageFont.truetype(FSI, 40)
        uu, vv, _ = cam.proj(np.array([[0, -0.26, -0.7]], np.float32), FW, FH)
        d.text((uu[0], vv[0] - 40), "Dear", font=f, fill=(60, 60, 70), anchor="mm")
        img = np.asarray(im)
    return img

def santa(m):
    w.frus(m, T(0, 0.15, -0.38) @ RY(0.4), 0.12, 0.02, 0.3, (210, 30, 30), (0, 0, 0.3))
    w.sph(m, T(0.12, 0.15, -0.12), 0.04, (250, 250, 250))

def sc_flush(t, lt_, u):
    s0, e0 = span("05_flush"); tf = W("flush", s0, s0 + 1.5); tc = W("christmas.", s0, e0 - 0.6) or (e0 - 0.6)
    cam = Cam((0.3 * math.sin(lt_ * 2), -5.2, 0.2), (0, 0, -0.9), 44)
    spin = max(0.0, t - tf)
    def act(m):
        def who(mm):
            w.person(mm, "pj", 0, -0.05, math.pi + spin * 7, 0, "up", z0=-2.39)
            if t > tc - 0.3: santa(mm)
        base_section(m, who)
        if t > tf:
            for i in range(120):
                a = i * 0.32 + spin * 9; r = 0.15 + i * 0.009
                w.sph(m, T(r * math.cos(a), 0.1 + r * math.sin(a) * 0.6, -1.28), (0.05, 0.05, 0.015), (170, 220, 255) if i % 2 else (20, 70, 160))
            for k in range(16):
                z = 0.4 - ((spin * 4 + k * 0.2) % 1.6); w.sph(m, T(0.05 * math.sin(k * 3 + spin * 10), 0.25, z), (0.06, 0.06, 0.12), (60, 140, 230))
    img = render(cam, act, world=False, bg=NIGHT, focus=5.0, dof=0.3)
    if t > tc - 0.3:
        img = img.copy(); rnd = random.Random(int(t * 6))
        for i in range(60):
            x = int(40 + (FW - 80) * i / 59); y = 300 + int(40 * math.sin(i * 0.7))
            col = [(255, 40, 40), (40, 220, 80), (255, 210, 40), (60, 140, 255)][(i + int(t * 6)) % 4]
            cv2.circle(img, (x, y), 14, col, -1)
        img = lamp_glow(img, [(int(40 + (FW - 80) * i / 59), 300) for i in range(0, 60, 3)], (255, 200, 120), 0.25, 60)
    return img

def sc_wife(t, lt_, u):
    cam = Cam((1.6, -9.6 + 1.0 * ease(u), -0.2), (1.6, 0, -0.9), 48)
    def act(m):
        base_section(m, lambda mm: w.person(mm, "pj", 0.6, -0.05, math.pi / 2, 0, "reach", z0=-2.39), xs=(0.0, 3.2))
        w.person(m, "pjw", 2.6, 0.15, -math.pi / 2, 0, "reach", z0=-2.39)
        w.frus(m, T(1.3, 0.3, -1.0) @ RY(math.pi / 2), 0.13, 0.13, 0.6, (120, 124, 130), (0, 0, 0.3))
        w.frus(m, T(1.9, 0.3, -1.0) @ RY(math.pi / 2), 0.13, 0.13, 0.6, (120, 124, 130), (0, 0, 0.3))
    img = render(cam, act, world=False, bg=NIGHT, focus=9.4, dof=0.2)
    im = Image.fromarray(img); d = ImageDraw.Draw(im); f = ImageFont.truetype(FB, 46)
    uu, vv, _ = cam.proj(np.array([[0.9, 0.0, -0.4], [2.3, 0.0, -0.4]], np.float32), FW, FH)
    if (lt_ % 1.6) < 0.8: d.rounded_rectangle([uu[0] - 80, vv[0] - 70, uu[0] + 80, vv[0]], 20, fill=(250, 250, 250)); d.text((uu[0], vv[0] - 35), "hey", font=f, fill=(20, 20, 20), anchor="mm")
    else: d.rounded_rectangle([uu[1] - 80, vv[1] - 70, uu[1] + 80, vv[1]], 20, fill=(250, 250, 250)); d.text((uu[1], vv[1] - 35), "hey", font=f, fill=(20, 20, 20), anchor="mm")
    return np.asarray(im)

def sc_baby(t, lt_, u):
    cam = Cam((0.2, -3.6 + 0.6 * ease(u), -0.5), (0, 0.1, -0.8), 38)
    def act(m):
        base_section(m, lambda mm: w.person(mm, "pj", -0.35, -0.05, math.pi, 0, "holdball", z0=-2.39))
        w.person(m, "pjw", 0.35, -0.05, math.pi, 0, "holdball", z0=-2.39)
        w.sph(m, T(0, -0.15, -0.72), (0.16, 0.12, 0.11), (240, 236, 226)); w.sph(m, T(0, -0.2, -0.62), 0.075, (168, 186, 150))
    img = render(cam, act, world=False, bg=NIGHT, focus=3.6, dof=0.6)
    uu, vv, _ = cam.proj(np.array([[0, -0.2, -0.62]], np.float32), FW, FH)
    return lamp_glow(img, [(uu[0], vv[0])], (255, 230, 170), 0.35, 120)

def sc_qb(t, lt_, u):
    s0, e0 = span("08_qb"); tq = W("starting", s0, e0 - 1.5)
    if t < tq:
        cam = Cam((0.0, -2.6, -0.75), (0, 0.1, -1.0), 34)
        def act(m):
            base_section(m, lambda mm: w.person(mm, "pj", -0.6, 0.3, math.pi, 0, "stand", z0=-2.39))
            w.person(m, "pjw", 0.6, 0.3, math.pi, 0, "stand", z0=-2.39)
            w.person(m, "babyqb", 0, -0.2, math.pi, 0, "stand", z0=-1.3, scale=0.36)
        return render(cam, act, world=False, bg=NIGHT, focus=2.7, dof=0.5)
    p = ease(min(1, (t - tq) / 2.5))
    cam = Cam((0.7, 27.0 + 0.4 * p, 0.55), (0, 28.6, 0.45), 42 - 6 * p)
    def act(m):
        for i in range(5): w.person(m, "red", -2 + i, 29.2, 0, 0, "stance")
        for i in range(4): w.person(m, "white", -1.5 + i, 31.2, math.pi, 0, "stance")
        w.person(m, "babyqb", 0, 28.5, 0, 0, "holdball", scale=0.36)
    return render(cam, act, line=False, los=True, flash=40, t=t, focus=2.2, dof=0.7)

SCENES = {"00_this": sc_this, "01_since": sc_since, "02_hears": sc_hears, "03_nachos": sc_nachos, "04_mail": sc_mail,
          "05_flush": sc_flush, "06_wife": sc_wife, "07_baby": sc_baby, "08_qb": sc_qb}

# ---------------- look ----------------
_G = [np.random.default_rng(i).normal(0, 7, (FH // 2, FW // 2)).astype(np.float32) for i in range(6)]
YY, XX = np.mgrid[0:FH, 0:FW]
VIG = (1 - 0.5 * (((XX - FW / 2) / (FW / 2)) ** 2 * 0.6 + ((YY - FH / 2) / (FH / 2)) ** 2) ** 1.3).clip(0.4, 1)[..., None].astype(np.float32)
def look(a, t):
    q = cv2.resize(a, (FW // 4, FH // 4), interpolation=cv2.INTER_AREA)
    br = (q * (q.max(2)[..., None] > 205)).astype(np.uint8)
    a = cv2.addWeighted(a, 1.0, cv2.resize(cv2.GaussianBlur(br, (0, 0), 8), (FW, FH)), 0.7, 0)
    a = a.astype(np.float32) * np.array([1.04, 1.0, 0.93]) * 1.22 * VIG
    a += cv2.resize(_G[int(t * 24) % 6], (FW, FH), interpolation=cv2.INTER_NEAREST)[..., None]
    a[:110] *= 0.0; a[-110:] *= 0.0                                                           # letterbox bars
    return np.clip(a, 0, 255).astype(np.uint8)

def captions(im, t):
    words = [(x["word"], x["start"], x["end"]) for x in (px.WORDS or [])]
    cur = [i for i, x in enumerate(words) if x[1] - 0.05 <= t <= x[2] + 0.35]
    if not cur: return
    i = cur[-1]; g0 = (i // 3) * 3; grp = words[g0:g0 + 3]
    if t > grp[-1][2] + 0.35 and i == g0 + len(grp) - 1 and False: return
    d = ImageDraw.Draw(im); txts = [x[0].upper() for x in grp]
    F = CAPF; total = sum(F.getlength(s + " ") for s in txts) - F.getlength(" ")
    if total > 960: F = ImageFont.truetype(FB, int(92 * 960 / total)); total = sum(F.getlength(s + " ") for s in txts) - F.getlength(" ")
    x = FW / 2 - total / 2; y = 1360
    for j, (s, wd) in enumerate(zip(txts, grp)):
        if wd[1] - 0.05 > t: break
        col = (255, 226, 40) if g0 + j == i else (255, 255, 255)
        d.text((x, y), s, font=F, fill=col, stroke_width=9, stroke_fill=(0, 0, 0))
        x += F.getlength(s + " ")

def lower_third(im, t):
    s0 = span("00_this")[0] + 0.6; e = span("01_since")[1]
    if not (s0 < t < e): return
    a = min(1, (t - s0) / 0.4, (e - t) / 0.4)
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle([70, 1640, 78, 1760], fill=(255, 255, 255, int(255 * a)))
    d.text((100, 1640), "PORTA-JOHN MAN", font=LTF, fill=(255, 255, 255, int(255 * a)))
    d.text((100, 1705), "Homo flushus", font=LTS, fill=(220, 220, 220, int(255 * a)))

def frame67(t):
    k = px.which(t); s0 = SPANS[k][0]; lt_ = t - s0
    i = LINES.index(k); u = lt_ / max(0.1, nxt(k) - s0)
    a = look(SCENES[k](t, lt_, u), t)
    if lt_ < 0.05 and i > 0: a = cv2.addWeighted(a, 0.6, np.zeros_like(a), 0.4, 0)
    im = Image.fromarray(a); captions(im, t); lower_third(im, t)
    return np.asarray(im)

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for tt in sys.argv[3].split(","):
        Image.fromarray(frame67(float(tt))).resize((360, 640), Image.LANCZOS).save(f"{out}/s_{float(tt):05.2f}.png")
