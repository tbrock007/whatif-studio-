"""ep62 v4: '64-bit' miniature-stadium look. Full-res (1020x1008) antialiased polys, rounded figures,
two-light shading, drop shadows, depth buffer -> tilt-shift depth of field, bloom, grade, grain.
Reuses ps1.py geometry, cameras and timing.   python r64.py out_dir stills "t1,t2" """
import math, os, sys, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px, px16, ps1
from ps1 import Mesh, T, RX, RY, RZ, KINDS, Cam, cuboid, EMIT, NOCULL, NOFOG, LZ, YF, ZCR, FCAM, ease, lerp
from px import SPANS, LINES, TOTAL, T_DICK, T_HE, T_SHORT, txt, tw, rect, box

RW, RH = 1020, 1008
ps1.Cam.proj.__defaults__ = (RW, RH)
ps1.ZCR = 0.9; ps1.YF = ps1.YC + (LZ - ps1.YC) * (ps1.HC - ps1.ZCR) / ps1.HC
YF, ZCR = ps1.YF, ps1.ZCR
OX, OY = 30, 336
F32 = ImageFont.truetype("/home/claude/fonts/PressStart2P.ttf", 32)
F24 = ImageFont.truetype("/home/claude/fonts/PressStart2P.ttf", 24)
FOG = np.array([44, 54, 92], np.float32)
KEYL = np.array([0.42, -0.5, 0.76], np.float32); KEYL /= np.linalg.norm(KEYL)
FILL = np.array([-0.6, 0.3, 0.45], np.float32); FILL /= np.linalg.norm(FILL)
KC = np.array([1.08, 0.98, 0.86], np.float32); FC = np.array([0.55, 0.68, 0.95], np.float32)

# ---------------- rounded primitives ----------------
def prism(m, M, r, length, col, off=(0, 0, 0), sides=8, flag=0, ry=None):
    ry = r if ry is None else ry; ox, oy, oz = off; h = length / 2
    ring = [(ox + r * math.cos(2 * math.pi * i / sides), oy + ry * math.sin(2 * math.pi * i / sides)) for i in range(sides)]
    def W(p): return (M @ np.array([p[0], p[1], p[2], 1], np.float32))[:3]
    R = M[:3, :3]
    for i in range(sides):
        a, b = ring[i], ring[(i + 1) % sides]
        ang = 2 * math.pi * (i + 0.5) / sides
        m.quad([W((a[0], a[1], oz - h)), W((b[0], b[1], oz - h)), W((b[0], b[1], oz + h)), W((a[0], a[1], oz + h))],
               col, R @ np.array([math.cos(ang), math.sin(ang), 0], np.float32), flag)
    for zc, nz in ((oz + h, 1), (oz - h, -1)):
        c = W((ox, oy, zc))
        for i in range(0, sides, 2):
            a, b, d = ring[i], ring[(i + 1) % sides], ring[(i + 2) % sides]
            m.quad([c, W((a[0], a[1], zc)), W((b[0], b[1], zc)), W((d[0], d[1], zc))], col, R @ np.array([0, 0, nz], np.float32), flag)

def ellip(m, M, rad, col, off=(0, 0, 0), lat=6, lon=10, flag=0):
    rx, ry, rz = rad if hasattr(rad, "__len__") else (rad, rad, rad); ox, oy, oz = off; R = M[:3, :3]
    def P(i, j):
        th = math.pi * i / lat; ph = 2 * math.pi * j / lon
        return np.array([math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)], np.float32)
    for i in range(lat):
        for j in range(lon):
            ps = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]
            n = sum(ps); n /= np.linalg.norm(n)
            pts = [(M @ np.array([ox + rx * p[0], oy + ry * p[1], oz + rz * p[2], 1], np.float32))[:3] for p in ps]
            m.quad(pts, col, R @ (n / np.array([rx, ry, rz]) / np.linalg.norm(n / np.array([rx, ry, rz]))), flag)

SHADOWS = []
def person(m, kind, x, y, yaw=0.0, phase=0.0, pose="run", bend=0.0, z0=0.0, base=None, remote=False):
    k = KINDS[kind]; B = (T(x, y, z0) @ RZ(yaw)) if base is None else base
    if base is None and z0 == 0.0: SHADOWS.append((x, y, 0.42))
    sw = math.sin(phase) if pose == "run" else 0.0
    for side, a in ((-1, 0.75 * sw), (1, -0.75 * sw)):
        hip = B @ T(side * 0.11, 0, 1.0) @ RX(a)
        prism(m, hip, 0.1, 0.48, k["pants"], (0, 0, -0.23))
        kb = max(0.0, -math.sin(phase + (0 if side < 0 else math.pi))) * 1.1 if pose == "run" else 0.0
        if pose == "sit": hip = B @ T(side * 0.11, 0, 1.0) @ RX(math.pi / 2); kb = math.pi / 2
        if pose == "stance": hip = B @ T(side * 0.13, 0, 1.0) @ RX(0.95 if side < 0 else 0.6); kb = 1.55 if side < 0 else 1.2
        knee = hip @ T(0, 0, -0.46) @ RX(-kb)
        prism(m, knee, 0.08, 0.44, k["sock"], (0, 0, -0.22))
        ellip(m, knee @ T(0, 0, -0.44), (0.09, 0.17, 0.06), k["shoe"], (0, 0.06, -0.02), 4, 8)
    torso = B @ T(0, 0, 1.0) @ RX(-bend)
    ellip(m, torso, (0.22, 0.13, 0.13), k["pants"], (0, 0, 0.07), 4, 10)
    prism(m, torso, 0.24, 0.5, k["shirt"], (0, 0, 0.38), 10, ry=0.14)
    wid = 0.36 if k.get("pads") else 0.27
    ellip(m, torso, (wid, 0.17, 0.12), k["shirt"], (0, 0, 0.64), 5, 10)
    if k.get("stripes"):
        for sx in (-0.16, -0.06, 0.06, 0.16): cuboid(m, torso, (0.035, 0.3, 0.5), (20, 20, 24), (sx, 0, 0.4))
    if k.get("vest"): prism(m, torso, 0.25, 0.07, (250, 210, 40), (0, 0, 0.5), 10, ry=0.15)
    for side in (-1, 1):
        sh = torso @ T(side * (wid + 0.04), 0, 0.68)
        if pose == "run": up = sh @ RX(-0.8 * sw * side); el = up @ T(0, 0, -0.34) @ RX(1.0)
        elif pose == "stance":
            up = sh @ RX(bend if side > 0 else bend * 0.6); el = up @ T(0, 0, -0.34) @ RX(0.0 if side > 0 else 0.9)
        elif pose == "sit": up = sh @ RX(0.35); el = up @ T(0, 0, -0.34) @ RX(1.25 if not (remote == "aim" and side > 0) else 0.2)
        elif pose == "up": up = sh @ RY(side * 0.25) @ RX(math.pi); el = up @ T(0, 0, -0.34)
        elif pose == "inch": up = sh @ RX(0.25); el = up @ T(0, 0, -0.34) @ RX(1.35) @ RY(-side * 0.55)
        elif pose == "pole": up = sh @ RX(0.5 if side > 0 else 0.1); el = up @ T(0, 0, -0.34) @ RX(0.9 if side > 0 else 0.2)
        elif pose == "reach": up = sh @ RX(1.2); el = up @ T(0, 0, -0.34) @ RX(0.4)
        else: up = sh @ RX(0.05); el = up @ T(0, 0, -0.34)
        prism(m, up, 0.075, 0.36, k["shirt"] if not k.get("fan") else k["skin"], (0, 0, -0.17), 6)
        prism(m, el, 0.065, 0.32, k["skin"], (0, 0, -0.16), 6)
        ellip(m, el @ T(0, 0, -0.34), 0.07, k["skin"], (0, 0, 0), 4, 6)
        if remote and side > 0: cuboid(m, el @ T(0, 0, -0.38), (0.06, 0.06, 0.2), (20, 20, 24), (0, 0.02, -0.04))
    nk = torso @ T(0, 0, 0.76)
    prism(m, nk, 0.07, 0.12, k["skin"], (0, 0, 0.05), 6)
    hd = nk @ T(0, 0, 0.1)
    if k.get("helmet"):
        ellip(m, hd, (0.17, 0.18, 0.17), k["helmet"], (0, 0, 0.16))
        for zz in (0.08, 0.14): cuboid(m, hd, (0.24, 0.03, 0.02), (170, 170, 180), (0, 0.19, zz))
        cuboid(m, hd, (0.03, 0.36, 0.03), (240, 240, 240), (0, 0, 0.33))
    else:
        ellip(m, hd, (0.14, 0.145, 0.16), k["skin"], (0, 0, 0.15))
        if k.get("hair"):
            ellip(m, hd, (0.155, 0.16, 0.13), k["hair"], (0, -0.02, 0.22), 4, 10)
            prism(m, hd, 0.15, 0.36, k["hair"], (0, -0.07, 0.05), 8, ry=0.09)
        if k.get("cap"):
            ellip(m, hd, (0.145, 0.15, 0.07), k["cap"], (0, 0, 0.25), 3, 10); cuboid(m, hd, (0.22, 0.14, 0.02), k["cap"], (0, 0.17, 0.24))
        if k.get("fan"):
            for ex in (-0.06, 0.06):
                ellip(m, hd, (0.035, 0.02, 0.04), (255, 255, 255), (ex, 0.125, 0.19), 3, 6, EMIT)
                ellip(m, hd, (0.017, 0.01, 0.02), (10, 10, 10), (ex, 0.142, 0.188), 3, 6, EMIT)
            ellip(m, hd, (0.06, 0.02, 0.04), (90, 20, 24), (0, 0.13, 0.06), 3, 8, EMIT)
        else:
            for ex in (-0.055, 0.055): ellip(m, hd, (0.02, 0.01, 0.02), (20, 20, 20), (ex, 0.14, 0.17), 3, 6, EMIT)

# ---------------- raster with depth ----------------
def draw(d, dd, cam, arr, W, H, flat=None, fog=(28, 140)):
    if arr is None: return
    Q, N, C, F = arr
    u, v, dep = cam.proj(Q.reshape(-1, 3), W, H)
    u = u.reshape(Q.shape[0], 4); v = v.reshape(Q.shape[0], 4); dep = dep.reshape(Q.shape[0], 4)
    ok = (dep > 0.2).all(1)
    view = Q.mean(1) - cam.p
    ok &= ((N * view).sum(1) < 0) | ((F & NOCULL) > 0)
    ok &= (u.max(1) > -4) & (u.min(1) < W + 4) & (v.max(1) > -4) & (v.min(1) < H + 4)
    idx = np.nonzero(ok)[0]
    if not len(idx): return
    md = dep[idx].mean(1); o = np.argsort(-md); idx = idx[o]; md = md[o]
    if flat is not None:
        cols = np.tile(np.asarray(flat, np.float32), (len(idx), 1))
    else:
        n = N[idx]
        lk = np.clip(n @ KEYL, 0, 1)[:, None]; lf = np.clip(n @ FILL, 0, 1)[:, None]
        lit = 0.34 + 0.62 * lk * KC + 0.3 * lf * FC
        cols = np.where(((F[idx] & EMIT) > 0)[:, None], C[idx], C[idx] * lit)
        fg = np.clip((md - fog[0]) / (fog[1] - fog[0]), 0, 0.8)
        fg = np.where((F[idx] & NOFOG) > 0, 0, fg)
        cols = cols * (1 - fg[:, None]) + FOG * fg[:, None]
    U = u[idx]; V = v[idx]; cols = np.clip(cols, 0, 255).astype(int)
    for i in range(len(idx)):
        pts = [(U[i, 0], V[i, 0]), (U[i, 1], V[i, 1]), (U[i, 2], V[i, 2]), (U[i, 3], V[i, 3])]
        d.polygon(pts, fill=tuple(cols[i]))
        if dd is not None: dd.polygon(pts, fill=float(md[i]))

_SKY = None
def sky():
    global _SKY
    if _SKY is None:
        g = np.linspace(0, 1, RH)[:, None]
        a = (np.array([6, 8, 24]) * (1 - g) + np.array([46, 54, 104]) * g)[:, None, :] * np.ones((1, RW, 1))
        _SKY = Image.fromarray(a.astype(np.uint8))
    return _SKY.copy()

def render(cam, actors=None, W=RW, H=RH, line=True, los=False, flash=0, t=0.0, extra=None, world=True, bg=(40, 42, 60), focus=None, dof=1.0, post=None):
    global SHADOWS
    small = W != RW or H != RH
    im = sky() if (world and not small) else Image.new("RGB", (W, H), (10, 12, 30) if world else bg)
    if world and small:
        g = np.linspace(0, 1, H)[:, None]; im = Image.fromarray(((np.array([6, 8, 24]) * (1 - g) + np.array([46, 54, 104]) * g)[:, None, :] * np.ones((1, W, 1))).astype(np.uint8))
    dep = Image.new("F", (W, H), 900.0)
    d = ImageDraw.Draw(im); dd = ImageDraw.Draw(dep)
    if world:
        draw(d, dd, cam, ps1.GROUND, W, H); draw(d, dd, cam, ps1.MARKS, W, H)
    SHADOWS = []; m = Mesh()
    if actors: actors(m)
    if SHADOWS and world:
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        for (sx, sy, r) in SHADOWS:
            pts = np.array([[sx + r * math.cos(a) + 0.25, sy + r * 0.8 * math.sin(a) + 0.15, 0.01] for a in np.linspace(0, 2 * math.pi, 18)], np.float32)
            uu, vv, dp = cam.proj(pts, W, H)
            if (dp > 0.3).all(): od.polygon(list(zip(uu, vv)), fill=(0, 12, 0, 120))
        im.paste(ov, (0, 0), ov)
    if world: draw(d, dd, cam, ps1.STADIUM, W, H)
    draw(d, dd, cam, m.arrays(), W, H)
    a = np.asarray(im).astype(np.int16)
    green = (a[..., 1] > a[..., 0] + 14) & (a[..., 1] > a[..., 2] + 14) & (a[..., 1] > 36)
    for on, arr, col in ((los, ps1.LOS, (70, 140, 255)), (line, ps1.LINE, (255, 216, 30))):
        if not on or not world: continue
        mk = Image.new("RGB", (W, H), 0); draw(ImageDraw.Draw(mk), None, cam, arr, W, H, flat=(255, 255, 255))
        mm = (np.asarray(mk)[..., 0] > 0) & green
        shade = np.clip(a[..., 1] / 150.0, 0.75, 1.1)
        for c in range(3): a[..., c] = np.where(mm, np.clip(col[c] * shade, 0, 255), a[..., c])
    if flash and world:
        rnd = random.Random(int(t * 15))
        for _ in range(int(flash)):
            fx, fy = rnd.randrange(W), rnd.randrange(int(H * 0.6))
            if a[fy, fx, 2] > a[fy, fx, 1] - 10: a[max(0, fy - 2):fy + 3, max(0, fx - 2):fx + 3] = 255
    a = np.clip(a, 0, 255).astype(np.uint8)
    if post is not None: a = post(a)
    im = Image.fromarray(a)
    if extra: extra(ImageDraw.Draw(im))
    out = np.asarray(im).copy(); D = np.asarray(dep)
    if dof and not small:
        if focus is None:
            c_ = D[int(H * 0.35):int(H * 0.65), int(W * 0.4):int(W * 0.6)]; focus = float(np.percentile(c_, 30))
        coc = np.clip(np.abs(1.0 / np.maximum(D, 0.3) - 1.0 / focus) * focus * 0.65 * dof, 0, 1)
        coc = cv2.GaussianBlur(coc.astype(np.float32), (0, 0), 6)
        b1 = cv2.GaussianBlur(out, (0, 0), 3); b2 = cv2.GaussianBlur(out, (0, 0), 7); b3 = cv2.GaussianBlur(out, (0, 0), 13)
        x = (coc * 3)[..., None]
        o = np.where(x < 1, out * (1 - x) + b1 * x, np.where(x < 2, b1 * (2 - x) + b2 * (x - 1), b2 * (3 - x) + b3 * (x - 2)))
        out = np.clip(o, 0, 255).astype(np.uint8)
    return out

# ---------------- grade ----------------
_GRAIN = [np.random.default_rng(i).normal(0, 6, (RH // 2, RW // 2)).astype(np.float32) for i in range(6)]
YY, XX = np.mgrid[0:RH, 0:RW]
VIG = (1 - 0.42 * (((XX - RW / 2) / (RW / 2)) ** 2 + ((YY - RH / 2) / (RH / 2)) ** 2) ** 1.4).clip(0.45, 1)[..., None].astype(np.float32)
_x = np.arange(256) / 255.0
LUT = np.clip(255 * (_x + 0.18 * (_x - 0.5) * (1 - abs(2 * _x - 1))), 0, 255).astype(np.uint8)
def grade(a, t, bloom=True):
    if a.shape[:2] != (RH, RW): a = cv2.resize(a, (RW, RH), interpolation=cv2.INTER_LINEAR)
    if bloom:
        q = cv2.resize(a, (RW // 4, RH // 4), interpolation=cv2.INTER_AREA)
        br = (q * (q.max(2)[..., None] > 200)).astype(np.uint8)
        gl = cv2.resize(cv2.GaussianBlur(br, (0, 0), 6), (RW, RH)); gl2 = cv2.resize(cv2.GaussianBlur(br, (0, 0), 20), (RW, RH))
        a = cv2.add(cv2.addWeighted(a, 1.0, gl, 0.75, 0), (gl2 * 0.5).astype(np.uint8))
    a = cv2.LUT(a, LUT).astype(np.float32)
    a *= np.array([1.02, 1.0, 0.97], np.float32)
    a = a * VIG
    gr = cv2.resize(_GRAIN[int(t * 24) % 6], (RW, RH), interpolation=cv2.INTER_NEAREST)[..., None]
    return np.clip(a + gr, 0, 255).astype(np.uint8)

# ---------------- scenes (reuse ps1 cameras; swap in the new person/render) ----------------
ps1.person = person; ps1.render = render; ps1.RW, ps1.RH = RW, RH

def sparkles(d, cam, t0, lt_):
    rnd = random.Random(5)
    for i in range(40):
        xw = -26 + 52 * rnd.random(); born = t0 + (xw + 26) / 52 * 0.4; age = lt_ - born
        if 0 <= age < 0.55:
            u, v, dp = cam.proj([[xw, LZ, 0.2 + age * 1.5 * rnd.random()]])
            if dp[0] > 0:
                x, y = int(u[0]), int(v[0]); s_ = 9 if age < 0.25 else 5
                d.line([x - s_, y, x + s_, y], fill=(255, 240, 160), width=3); d.line([x, y - s_, x, y + s_], fill=(255, 240, 160), width=3)
ps1.sparkles = sparkles

def sc_paint(t, lt_, u):
    S = 4; H_ = 1600
    tall = Image.new("RGB", (RW, H_), (14, 20, 44)); d = ImageDraw.Draw(tall)
    for x in range(0, RW, 48): d.line([x, 0, x, H_], fill=(22, 30, 62), width=2)
    cam = Cam((-40, 30, 14), (0, 33, 0), 40)
    pa = render(cam, ps1.formation, W=860, H=440, line=False, los=True, flash=10, t=t, dof=0)
    pb = render(cam, ps1.formation, W=860, H=440, line=True, los=True, flash=10, t=t, dof=0)
    for (yy, cc, im_, lab) in ((56, (240, 240, 232), pa, "STADIUM"), (1088, (255, 214, 20), pb, "YOUR TV")):
        d.rounded_rectangle([68, yy - 12, 952, yy + 452], 20, fill=cc); tall.paste(Image.fromarray(im_), (80, yy))
        lw_ = int(F32.getlength(lab)) + 32
        d.rounded_rectangle([80, yy + 380, 80 + lw_, yy + 440], 10, fill=(8, 10, 20)); d.text((96, yy + 394), lab, font=F32, fill=cc)
    d.rounded_rectangle([288, 632, 728, 952], 24, fill=(8, 10, 20)); d.rounded_rectangle([296, 640, 720, 944], 20, fill=(48, 54, 76))
    for r in range(3):
        d.rounded_rectangle([320, 664 + r * 44, 696, 692 + r * 44], 6, fill=(24, 28, 40))
        for j in range(6):
            on = (int(lt_ * 12) + r * 3 + j * 5) % 7 < 3
            d.ellipse([336 + j * 24, 670 + r * 44, 348 + j * 24, 682 + r * 44], fill=(70, 255, 100) if on else (20, 60, 30))
    n = int(lt_ * 60) % 100000
    d.rounded_rectangle([320, 808, 696, 928], 10, fill=(6, 8, 14))
    d.text((508, 822), "FRAME", font=F24, fill=(130, 140, 170), anchor="ma"); d.text((508, 868), f"{n:05d}", font=F32, fill=(255, 214, 20), anchor="ma")
    for (ya, yb) in ((508, 632), (952, 1076)):
        d.line([508, ya, 508, yb], fill=(70, 74, 96), width=12)
        for k in range(3):
            py = ya + ((lt_ * 280 + k * 44) % (yb - ya)); d.ellipse([498, py - 10, 518, py + 10], fill=(255, 230, 80))
    oy = int(ease(min(1, u * 1.15)) * (H_ - RH))
    return np.asarray(tall.crop((0, oy, RW, oy + RH)))

def sc_green(t, lt_, u):
    cols, rows = 16, 12; rnd = random.Random(3)
    def cell(r, c):
        if r == 2: return (236, 236, 226)
        if c in (8, 9) and 3 <= r <= 10: return (196, 40, 44) if r % 3 else (236, 236, 230)
        if c in (7, 8, 9, 10) and r == 11: return (24, 24, 24)
        g = rnd.random(); return (40 + int(16 * g), 128 + int(36 * g), 48 + int(14 * g))
    grid = [[cell(r, c) for c in range(cols)] for r in range(rows)]
    band = (6, 7); n = 2 * cols; scan = min(n, u * 1.3 * n)
    cam = Cam((-3 + 6 * u, -9.5, 7.5 - 1.2 * u), (0.5 + 1.5 * u, 1.0, 0.2), 46)
    labels = []
    def act(m):
        for r in range(rows):
            for c in range(cols):
                v = grid[r][c]; x = (c - cols / 2) * 1.05; y = (rows / 2 - r) * 1.05
                isg = v[1] > v[0] + 16 and v[1] > v[2] + 16
                idx = (r - band[0]) * cols + c
                hgt = 0.35
                if r in band and idx < scan:
                    if isg:
                        p = min(1, (scan - idx) / 1.5); v = (255, 214, 20); hgt = 0.35 + 0.45 * math.sin(min(1, p) * math.pi) + 0.15
                    else: labels.append((x, y, 0.8))
                cuboid(m, T(x, y, 0), (1.0, 1.0, hgt), v, (0, 0, hgt / 2), EMIT if v == (255, 214, 20) else 0)
        if scan < n:
            i = int(scan); r, c = band[0] + i // cols, i % cols
            bx = (c - cols / 2) * 1.05
            m.quad([(bx, -7, 0), (bx, 7, 0), (bx, 7, 2.2), (bx, -7, 2.2)], (255, 250, 210), (-1, 0, 0), EMIT | NOCULL)
    def ex(d):
        for (x, y, z) in labels:
            uu, vv, _ = cam.proj([[x, y, z]]); d.text((int(uu[0]), int(vv[0])), "X", font=F32, fill=(255, 70, 70), anchor="mm")
    img = render(cam, act, world=False, bg=(16, 22, 50), extra=ex, dof=0.8)
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    d.rounded_rectangle([24, 24, 650, 84], 10, fill=(8, 10, 20))
    d.text((44, 40), "KEY:", font=F32, fill=(240, 240, 232))
    for i, cc in enumerate([(42, 130, 50), (50, 150, 60), (60, 166, 70)]): d.rounded_rectangle([196 + i * 52, 34, 236 + i * 52, 74], 6, fill=cc)
    d.text((372, 40), "= PAINT", font=F32, fill=(255, 214, 20))
    d.rounded_rectangle([24, RH - 92, 560, RH - 32], 10, fill=(8, 10, 20)); d.text((44, RH - 76), "NOT GREEN = SKIP", font=F32, fill=(255, 90, 90))
    return np.asarray(im)

def sc_dick(t, lt_, u):
    z = ease(lt_ / 0.7)
    cam = Cam(FCAM, (0, YF, 1.0 + (ZCR - 1.0) * z), 48 - 32 * z, roll=0.06 * math.sin(lt_ * 1.5) * z)
    def ex(d):
        if t > T_DICK:
            pp = ease((t - T_DICK) / 0.4); n = int(64 * pp)
            u_, v_, _ = cam.proj([[0, YF, ZCR]]); cx, cy = u_[0], v_[0]
            pts = [(cx + 232 * math.cos(2 * math.pi * i / 64 - 2.2), cy + 104 * math.sin(2 * math.pi * i / 64 - 2.2)) for i in range(n + 1)]
            if len(pts) > 1:
                d.line(pts, fill=(160, 60, 0), width=22); d.line(pts, fill=(255, 140, 20), width=14); d.line(pts, fill=(255, 225, 160), width=4)
    return render(cam, ps1.fan_still, flash=6, t=t, extra=ex, focus=float(YF - FCAM[1]))

def sc_review(t, lt_, u):
    e_ = ease(u)
    cam = Cam((-2.6 + 0.8 * e_, -42.9 + 0.4 * e_, 1.9), (0.5, -39.7, 1.35), 40 - 6 * e_)
    def room(m):
        m.quad([(-6, -46, 0), (6, -46, 0), (6, -34, 0), (-6, -34, 0)], (52, 120, 60), (0, 0, 1))          # sideline turf
        cuboid(m, T(0.9, -39.1, 0), (2.0, 1.1, 1.0), (40, 42, 52), (0, 0, 0.5))                           # booth cart
        cuboid(m, T(0.9, -38.65, 1.0), (2.0, 0.12, 1.4), (26, 28, 36), (0, 0, 0.7))                       # back panel
        for sx in (-0.05, 1.85): cuboid(m, T(sx, -39.2, 1.0), (0.08, 1.2, 1.4), (34, 36, 46), (0, 0, 0.7))  # side panels
        cuboid(m, T(0.9, -39.25, 2.4), (2.1, 1.3, 0.08), (34, 36, 46), (0, 0, 0))                        # canopy
        m.quad([(-0.1, -39.85, 2.36), (1.9, -39.85, 2.36), (1.9, -39.85, 2.1), (-0.1, -39.85, 2.1)], (210, 210, 220), (0, -1, 0))
        cuboid(m, T(0.9, -38.85, 1.0), (1.3, 0.12, 0.8), (12, 12, 16), (0, 0, 0.42))                     # monitor
        m.quad([(0.33, -38.92, 1.08), (1.47, -38.92, 1.08), (1.47, -38.92, 1.74), (0.33, -38.92, 1.74)], (120, 200, 255), (0, -1, 0), EMIT)
        person(m, "ref", 0.9, -39.75, 0.0, 0, "reach", bend=0.18)
        cuboid(m, T(0.9, -39.75, 0), (0.42, 0.06, 0.08), (20, 20, 22), (0, 0, 1.9))                     # headset band
    img = render(cam, room, world=False, bg=(24, 28, 52), dof=0.5)
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    uu, vv, _ = cam.proj(np.array([[0.33, -38.92, 1.74], [1.47, -38.92, 1.08]], np.float32))
    x0, y0, x1, y1 = int(min(uu)), int(min(vv)), int(max(uu)), int(max(vv))
    if x1 - x0 > 20 and y1 - y0 > 20:
        mon = render(Cam(FCAM, (0, YF, ZCR), 24), lambda m: ps1.fan_still(m, False), W=x1 - x0, H=y1 - y0, dof=0)
        im.paste(Image.fromarray(mon), (x0, y0))
    sec_ = int(ease(lt_ / max(0.5, SPANS["06b_ref"][0] - 0.3 - SPANS["06_review"][0])) * 240)
    d.rounded_rectangle([32, 32, 368, 136], 12, fill=(6, 6, 10)); d.text((56, 44), "REVIEW", font=F32, fill=(255, 60, 60)); d.text((56, 92), f"{sec_ // 60}:{sec_ % 60:02d}", font=F32, fill=(255, 214, 20))
    return np.asarray(im)

def sc_ref(t, lt_, u):
    yr = YF - 2.6
    cam = Cam((0.35 * math.sin(lt_ * 0.6), yr - 4.4 + 0.6 * ease(u), 1.65), (0, yr, 1.45), 38)
    def act(m):
        person(m, "ref", 0, yr, math.pi, 0, "inch")
        cuboid(m, T(0, yr, 0), (0.07, 0.05, 0.05), (16, 16, 18), (-0.12, -0.15, 1.68))                    # lapel mic
        person(m, "fan", 0.6, YF, math.pi, 0, "up")
        for xo in (-2.4, 2.1):
            person(m, "chain", xo, YF + 0.8, math.pi, 0, "pole")
            prism(m, T(xo + 0.35, YF + 0.55, 0), 0.05, 2.8, (255, 140, 30), (0, 0, 1.4), 6)
    return render(cam, act, flash=10, t=t, focus=4.4)

def _outdoor_review(t, lt_, u):
    push = ease((t - SPANS["06c_short"][0]) / 2.5)
    shake = max(0, 1 - (t - T_SHORT) / 0.35) * 0.06 * math.sin(t * 90) if t > T_SHORT else 0
    cam = Cam(FCAM, (-0.3 + shake, YF, 1.15 + shake), 52 - 6 * push)
    def act(m):
        person(m, "fan", 0, YF, math.pi, 0, "up")
        person(m, "ref", -1.15, YF + 0.35, math.pi - 0.3, 0, "inch")
        for xo in (-2.3, 1.9):
            person(m, "chain", xo, YF + 0.8, math.pi, 0, "pole")
            prism(m, T(xo + 0.35, YF + 0.55, 0), 0.05, 2.8, (255, 140, 30), (0, 0, 1.4), 6)
            cuboid(m, T(xo + 0.35, YF + 0.55, 2.8), (0.4, 0.12, 0.3), (255, 214, 20), (0, 0, 0.15))
        for i in range(27):
            cuboid(m, T(-1.95 + i * 0.155, YF + 0.5, ZCR + 0.02), (0.1, 0.03, 0.05), (200, 200, 212))
    return render(cam, act, flash=8 + (60 if t > T_SHORT else 0), t=t, focus=float(YF - FCAM[1]))

# ---------------- escalation scenes ----------------
KINDS["secg"] = dict(KINDS["fan"], vest=True)
KINDS["wife"] = dict(skin=(214, 164, 120), shirt=(128, 72, 150), pants=(60, 70, 112), sock=(214, 164, 120), shoe=(60, 40, 40), hair=(64, 38, 24), face="man")
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def logo(lines_, bg, fg, w=520, h=260):
    im = Image.new("RGBA", (w, h), bg + (255,)); d = ImageDraw.Draw(im)
    d.rectangle([8, 8, w - 9, h - 9], outline=fg + (255,), width=8)
    n = len(lines_)
    for i, (txt_, sz) in enumerate(lines_):
        f = ImageFont.truetype(FB, sz); d.text((w // 2, h * (i + 0.5) / n + 4), txt_, font=f, fill=fg + (255,), anchor="mm")
    return np.asarray(im)
LOGO_A = logo([("DALE'S", 64), ("MATTRESS WORLD", 52), ("FIRM. AFFORDABLE.", 28)], (30, 60, 170), (255, 255, 255))
LOGO_B = logo([("PREMIUM", 46), ("PORTA-JOHNS", 60), ("WE HANDLE IT", 26)], (220, 40, 40), (255, 236, 120))

def key_logo(a, cam, corners, lg, alpha):
    """chroma-key a logo onto green pixels, like a virtual ad. corners: 4 world pts TL,TR,BR,BL"""
    if alpha <= 0: return a
    u, v, dp = cam.proj(np.array(corners, np.float32))
    if (dp <= 0.3).any(): return a
    H_, W_ = a.shape[:2]; h, w = lg.shape[:2]
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32(list(zip(u, v))))
    wl = cv2.warpPerspective(lg, M, (W_, H_), flags=cv2.INTER_LINEAR)
    g = a.astype(np.int16)
    green = (g[..., 1] > g[..., 0] + 14) & (g[..., 1] > g[..., 2] + 14)
    al = (wl[..., 3:4].astype(np.float32) / 255) * green[..., None] * alpha
    return (a * (1 - al) + wl[..., :3] * al).astype(np.uint8)

def sc_ads(t, lt_, u):
    a_ = -1.25 + 1.35 * ease(u * 1.15); r = 4.2
    cam = Cam((r * math.sin(a_ + math.pi), YF - r * math.cos(a_ + math.pi), 1.45), (0, YF, 1.05), 40)
    sway = 0.15 * math.sin(lt_ * 4)
    def act(m): person(m, "fan", 0, YF, math.pi + sway, 0, "up")
    pa = min(1, max(0, (u - 0.28) / 0.06)); pb = min(1, max(0, (u - 0.55) / 0.06))
    def post(a):
        R = RZ(math.pi + sway)
        def W(x, z, y=0.16): return (T(0, YF, 0) @ R @ np.array([x, -y, z, 1], np.float32))[:3]
        a = key_logo(a, cam, [W(-0.26, 1.66), W(0.26, 1.66), W(0.26, 1.16), W(-0.26, 1.16)], LOGO_A, pa)
        a = key_logo(a, cam, [W(-0.24, 1.08, 0.15), W(0.24, 1.08, 0.15), W(0.24, 0.82, 0.15), W(-0.24, 0.82, 0.15)], LOGO_B, pb)
        return a
    return render(cam, act, flash=10, t=t, focus=4.2, post=post)

def lying(m, kind, x, y, z, yaw, ph):
    B = T(x, y, z) @ RZ(yaw) @ RX(-math.pi / 2) @ T(0, 0, -1.0)
    person(m, kind, 0, 0, 0, ph, "run", base=B)
    SHADOWS.append((x, y, 0.7))

PILE = [("fan", 0.0, 0.0, 0.16, 0.2), ("sec", 0.3, -0.4, 0.44, 1.4), ("secg", -0.4, 0.3, 0.72, -0.6), ("sec", 0.2, 0.5, 0.98, 2.6),
        ("secg", -0.2, -0.3, 1.24, 0.9), ("secg", 0.4, 0.1, 1.5, -1.9), ("sec", -0.1, 0.2, 1.76, 3.6)]
def sc_pile(t, lt_, u):
    YP = LZ - 3.2
    cam = Cam((-1.6 + 1.2 * u, LZ - 12.5, 1.55), (0, YP, 0.7), 34 - 4 * u)
    def act(m):
        for i, (k, dx, dy, z, yaw) in enumerate(PILE):
            land = 0.12 + i * 0.22; p = min(1, max(0, (lt_ - land) / 0.25))
            if lt_ < land: continue
            zz = z + (1 - ease(p)) * 3.0
            lying(m, k, dx, YP + dy, zz, yaw, lt_ * (10 if i == 0 else 3) + i)
    return render(cam, act, flash=20, t=t, focus=12.5 - 3.2)

def sc_wife(t, lt_, u):
    s0, e0 = SPANS["07_wife"]; off_t = e0 + 0.25
    tv_on = t < off_t
    cam = Cam((-1.3 + 0.3 * ease(u), -62.4 + 0.5 * ease(u), 1.95), (0.55, -57.4, 0.95), 50 - 6 * ease(u))
    def room(m):
        m.quad([(-6, -64, 0), (6, -64, 0), (6, -54, 0), (-6, -54, 0)], (96, 70, 52), (0, 0, 1))
        m.quad([(-6, -55.6, 0), (6, -55.6, 0), (6, -55.6, 3.2), (-6, -55.6, 3.2)], (150, 140, 118), (0, -1, 0))
        m.quad([(4, -64, 0), (4, -54, 0), (4, -54, 3.2), (4, -64, 3.2)], (138, 128, 108), (-1, 0, 0))
        cuboid(m, T(0.6, -56.1, 0), (2.2, 0.6, 0.55), (60, 44, 34), (0, 0, 0.27))                 # tv stand
        cuboid(m, T(0.6, -56.0, 0.55), (1.9, 0.12, 1.1), (14, 14, 16), (0, 0, 0.55))            # tv
        m.quad([(-0.3, -56.07, 0.62), (1.5, -56.07, 0.62), (1.5, -56.07, 1.58), (-0.3, -56.07, 1.58)],
               (120, 190, 240) if tv_on else (8, 8, 10), (0, -1, 0), EMIT)
        cuboid(m, T(0.4, -59.8, 0), (2.6, 0.9, 0.45), (52, 60, 96), (0, 0, 0.22))               # couch
        cuboid(m, T(0.4, -60.25, 0.45), (2.6, 0.25, 0.65), (46, 54, 88), (0, 0, 0.32))
        for sx in (-0.95, 1.75): cuboid(m, T(sx, -59.8, 0.45), (0.25, 0.9, 0.3), (46, 54, 88), (0, 0, 0.15))
        cuboid(m, T(2.9, -59.5, 0), (0.4, 0.4, 0.6), (60, 44, 34), (0, 0, 0.3))                  # lamp table
        ellip(m, T(2.9, -59.5, 0.95), (0.22, 0.22, 0.25), (255, 230, 170), (0, 0, 0), 4, 8, EMIT)
        aim = "aim" if (t > off_t - 0.6) else True
        person(m, "wife", 0.4, -59.75, 0.0, 0, "sit", z0=-0.5, remote=aim)
    img = render(cam, room, world=False, bg=(30, 26, 30), dof=0.7)
    im = Image.fromarray(img)
    uu, vv, dp = cam.proj(np.array([[-0.3, -56.07, 1.58], [1.5, -56.07, 0.62]], np.float32))
    x0, y0, x1, y1 = int(min(uu)), int(min(vv)), int(max(uu)), int(max(vv))
    if tv_on and x1 - x0 > 20 and y1 - y0 > 20:
        mc = Cam(FCAM, (0, YF, ZCR), 22)
        mon = render(mc, lambda m: ps1.fan_still(m, False), W=x1 - x0, H=y1 - y0, dof=0)
        mon = cv2.addWeighted(mon, 0.85, np.full_like(mon, (90, 140, 200)), 0.15, 0)
        im.paste(Image.fromarray(mon), (x0, y0))
    elif not tv_on and t < off_t + 0.18:
        d = ImageDraw.Draw(im); cy = (y0 + y1) // 2; k_ = 1 - (t - off_t) / 0.18
        d.rectangle([x0, cy - int((y1 - y0) * 0.5 * k_), x1, cy + int((y1 - y0) * 0.5 * k_)], fill=(235, 245, 255))
    return np.asarray(im)

HUD_X = {"05b_ads": (None, ["AD SPACE", "AVAILABLE"], (0, 1), (0.83, "10 YDS"), True),
         "05c_pile": ("1/8", ["6 GUARDS.", "3 GREEN."], (1,), (0.83, "10 YDS"), True)}
def hud_x(k, t, lt_, u):
    if k in HUD_X:
        sl, hd, hl, g, lv = HUD_X[k]
        if k == "05c_pile" and lt_ > 2.0: sl = None
        return sl, hd, hl, g, lv
    if k == "06_review": return None, ["UNDER REVIEW"], (0,) if int(lt_ * 4) % 2 else (), None, False
    if k == "06b_ref":
        lw_ = px.wt("laterally", SPANS["06b_ref"][0]); tl = lw_[0] if lw_ else SPANS["06b_ref"][1] - 0.8
        return None, (["4TH & INCHES", "(LATERALLY)"] if t > tl else ["AFTER REVIEW"]), ((1,) if t > tl else ()), (0.83, "10 YDS"), True
    if k == "06c_short":
        g = (0.83 * (1 - ease((t - T_SHORT + 0.1) / 0.6)) + 0.02, "INCHES" if t > T_SHORT + 0.2 else "10 YDS")
        return None, (["4TH & INCHES"] if t > T_SHORT + 0.6 else ["RULING"]), (0,), g, True
    if k == "07_wife":
        off_t = SPANS["07_wife"][1] + 0.25
        return None, (["NO REVIEW", "NEEDED."] if t > off_t else ["HOME", "VIEWING"]), (0, 1) if t > off_t else (), None, False
    return px16.hud_info(k, t, lt_, u)

def wrap(f):
    def g(t, lt_, u):
        r = f(t, lt_, u); return np.asarray(r) if not isinstance(r, np.ndarray) else r
    return g
SCENES = {"00_hook": wrap(ps1.sc_hook), "01_paint": sc_paint, "02_green": sc_green, "03_body": wrap(ps1.sc_body),
          "04_fan": wrap(ps1.sc_fan), "05_dick": sc_dick, "05b_ads": sc_ads, "05c_pile": sc_pile, "06_review": sc_review, "06b_ref": sc_ref, "06c_short": _outdoor_review, "07_wife": sc_wife}

def frame64(t):
    k = px.which(t); s0 = SPANS[k][0]; lt_ = t - s0
    i = LINES.index(k); nxt = SPANS[LINES[i + 1]][0] if i + 1 < len(LINES) else TOTAL
    u = lt_ / max(0.1, nxt - s0)
    sc = SCENES[k](t, lt_, u)
    slow, head, hl, g, live = hud_x(k, t, lt_, u)
    im = px.bg(); d = ImageDraw.Draw(im); d.fontmode = "1"
    box(d, 3, 54, 176, 225, px.INK, px.GREY)
    px.badge(d, slow); px.header(d, head, hl); px.captions(d, t)
    big = cv2.resize(np.asarray(im), (1080, 1920), interpolation=cv2.INTER_NEAREST).copy()
    s = grade(sc, t)
    if lt_ < 0.1 and i > 0: s = cv2.addWeighted(s, 0.45, np.full_like(s, 255), 0.55, 0)
    big[OY:OY + RH, OX:OX + RW] = s
    ov = Image.new("RGBA", (180, 320), (0, 0, 0, 0)); od = ImageDraw.Draw(ov); od.fontmode = "1"
    if live:
        rect(od, 7, 57, 41, 66, (6, 8, 18, 200))
        if int(t * 2) % 2: od.ellipse([9, 59, 13, 63], fill=px.RED)
        txt(od, (16, 58), "LIVE", px.WHITE)
    if g: px.gauge(od, 28, 194, *g)
    if k == "06c_short" and t > T_SHORT:
        sz = "SHORT."; bw = tw(sz) + 12; jit = int(2 * max(0, 1 - (t - T_SHORT) / 0.3) * math.sin(t * 80))
        box(od, 90 - bw // 2 + jit, 74, 90 + bw // 2 + jit, 92, px.RED, px.WHITE); txt(od, (90 + jit, 79), sz, px.WHITE, "ma")
    ovb = cv2.resize(np.asarray(ov), (1080, 1920), interpolation=cv2.INTER_NEAREST)
    al = ovb[..., 3:4].astype(np.float32) / 255
    return (big * (1 - al) + ovb[..., :3] * al).astype(np.uint8)

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for tt in sys.argv[3].split(","):
        Image.fromarray(frame64(float(tt))).resize((360, 640), Image.LANCZOS).save(f"{out}/s_{float(tt):05.2f}.png")
