"""ep62 v3: PS1-style 32-bit 3D. Tiny painter's-order rasterizer: flat-shaded quads, vertex snap to
whole pixels, distance fog, 15-bit color with ordered dither. Scene 255x252 (x4 -> 1020x1008).
World units are yards. x across the field, y downfield, z up.
python ps1.py out_dir stills "t1,t2" """
import math, os, sys, random
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px, px16
from px import ease, SPANS, LINES, TOTAL, T_DICK, T_HE, T_SHORT, txt, tw, rect, box, FONT

RW, RH = 255, 252
OX, OY = 30, 336
LZ = 38.0
FOG = np.array([18, 22, 48], np.float32)

# ---------------- geometry buffers ----------------
class Mesh:
    def __init__(self): self.q = []; self.n = []; self.c = []; self.f = []
    def quad(self, pts, col, nrm, flag=0):
        self.q.append(np.asarray(pts, np.float32)); self.n.append(nrm); self.c.append(col); self.f.append(flag)
    def extend(self, m):
        self.q += m.q; self.n += m.n; self.c += m.c; self.f += m.f
    def arrays(self):
        if not self.q: return None
        return (np.stack(self.q), np.asarray(self.n, np.float32), np.asarray(self.c, np.float32), np.asarray(self.f, np.int32))

EMIT, NOCULL, NOFOG = 1, 2, 4

def cuboid(m, M, size, col, off=(0, 0, 0), flag=0):
    """box of size (sx,sy,sz) centered at off in the local frame M (4x4)."""
    sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
    ox, oy, oz = off
    v = np.array([[ox + a * sx, oy + b * sy, oz + c * sz, 1] for c in (-1, 1) for b in (-1, 1) for a in (-1, 1)], np.float32)
    w = (M @ v.T).T[:, :3]
    R = M[:3, :3]
    faces = [((0, 1, 3, 2), (0, 0, -1)), ((4, 5, 7, 6), (0, 0, 1)), ((0, 1, 5, 4), (0, -1, 0)),
             ((2, 3, 7, 6), (0, 1, 0)), ((0, 2, 6, 4), (-1, 0, 0)), ((1, 3, 7, 5), (1, 0, 0))]
    for idx, nl in faces:
        m.quad(w[list(idx)], col, R @ np.array(nl, np.float32), flag)

def T(x=0, y=0, z=0):
    M = np.eye(4, dtype=np.float32); M[:3, 3] = (x, y, z); return M
def RX(a):
    c, s = math.cos(a), math.sin(a); M = np.eye(4, dtype=np.float32); M[1:3, 1:3] = [[c, -s], [s, c]]; return M
def RZ(a):
    c, s = math.cos(a), math.sin(a); M = np.eye(4, dtype=np.float32); M[:2, :2] = [[c, -s], [s, c]]; return M
def RY(a):
    c, s = math.cos(a), math.sin(a); M = np.eye(4, dtype=np.float32); M[0, 0], M[0, 2], M[2, 0], M[2, 2] = c, s, -s, c; return M

# ---------------- people ----------------
KINDS = {
    "fan":   dict(skin=(70, 176, 78), shirt=(70, 176, 78), pants=(70, 176, 78), sock=(64, 166, 72), shoe=(58, 156, 66), fan=True),
    "sec":   dict(skin=(214, 164, 120), shirt=(34, 34, 42), pants=(150, 130, 96), sock=(40, 40, 40), shoe=(22, 22, 22), vest=True),
    "ref":   dict(skin=(214, 164, 120), shirt=(236, 236, 230), pants=(26, 26, 30), sock=(26, 26, 30), shoe=(16, 16, 16), stripes=True, cap=(245, 245, 245)),
    "red":   dict(skin=(150, 100, 70), shirt=(196, 40, 44), pants=(230, 230, 222), sock=(196, 40, 44), shoe=(22, 22, 22), helmet=(196, 40, 44), pads=True),
    "white": dict(skin=(214, 164, 120), shirt=(236, 236, 230), pants=(236, 236, 230), sock=(30, 60, 150), shoe=(22, 22, 22), helmet=(30, 60, 150), pads=True),
    "chain": dict(skin=(150, 100, 70), shirt=(255, 140, 30), pants=(30, 30, 34), sock=(30, 30, 34), shoe=(16, 16, 16), cap=(255, 140, 30)),
}

def person(m, kind, x, y, yaw=0.0, phase=0.0, pose="run", bend=0.0):
    """yaw 0 = facing +y (downfield). Returns nothing, appends to mesh."""
    k = KINDS[kind]; B = T(x, y, 0) @ RZ(yaw)
    sw = math.sin(phase) if pose == "run" else 0.0
    for side, a in ((-1, 0.75 * sw), (1, -0.75 * sw)):
        hip = B @ T(side * 0.11, 0, 1.0) @ RX(a)
        cuboid(m, hip, (0.2, 0.22, 0.46), k["pants"], (0, 0, -0.23))
        knee_b = max(0.0, -math.sin(phase + (0 if side < 0 else math.pi))) * 1.1 if pose == "run" else 0.0
        knee = hip @ T(0, 0, -0.46) @ RX(-knee_b)
        cuboid(m, knee, (0.16, 0.18, 0.44), k["sock"], (0, 0, -0.22))
        cuboid(m, knee @ T(0, 0, -0.44), (0.18, 0.32, 0.1), k["shoe"], (0, 0.06, -0.04))
    torso = B @ T(0, 0, 1.0) @ RX(-bend)
    cuboid(m, torso, (0.44, 0.24, 0.2), k["pants"], (0, 0, 0.08))
    tw_ = 0.66 if k.get("pads") else 0.5
    cuboid(m, torso, (0.48, 0.28, 0.42), k["shirt"], (0, 0, 0.38))
    cuboid(m, torso, (tw_, 0.3, 0.2), k["shirt"], (0, 0, 0.66))
    if k.get("stripes"):
        for sx in (-0.15, -0.05, 0.05, 0.15):
            cuboid(m, torso, (0.04, 0.31, 0.62), (20, 20, 24), (sx, 0, 0.46))
    if k.get("vest"):
        cuboid(m, torso, (0.5, 0.3, 0.06), (250, 210, 40), (0, 0, 0.5))
    # arms
    for side in (-1, 1):
        sh = torso @ T(side * (tw_ / 2 + 0.07), 0, 0.72)
        if pose == "run":
            a = -0.8 * sw * side; up = sh @ RX(a); el = up @ T(0, 0, -0.34) @ RX(1.0)
        elif pose == "up":
            up = sh @ RY(side * 0.25) @ RX(math.pi); el = up @ T(0, 0, -0.34)
        elif pose == "inch":
            up = sh @ RX(0.25); el = up @ T(0, 0, -0.34) @ RX(1.35) @ RY(-side * 0.55)
        elif pose == "pole":
            up = sh @ RX(0.5 if side > 0 else 0.1); el = up @ T(0, 0, -0.34) @ RX(0.9 if side > 0 else 0.2)
        elif pose == "reach":
            up = sh @ RX(1.2); el = up @ T(0, 0, -0.34) @ RX(0.4)
        else:
            up = sh @ RX(0.05); el = up @ T(0, 0, -0.34)
        sleeve = k["shirt"] if not k.get("fan") else k["skin"]
        cuboid(m, up, (0.14, 0.14, 0.36), sleeve, (0, 0, -0.17))
        cuboid(m, el, (0.12, 0.12, 0.34), k["skin"], (0, 0, -0.17))
    # head
    nk = torso @ T(0, 0, 0.78)
    cuboid(m, nk, (0.14, 0.14, 0.1), k["skin"], (0, 0, 0.04))
    hd = nk @ T(0, 0, 0.09)
    if k.get("helmet"):
        cuboid(m, hd, (0.32, 0.34, 0.32), k["helmet"], (0, 0, 0.16))
        cuboid(m, hd, (0.26, 0.04, 0.16), (150, 150, 160), (0, 0.18, 0.1))
    else:
        cuboid(m, hd, (0.27, 0.27, 0.29), k["skin"], (0, 0, 0.15))
        if k.get("cap"):
            cuboid(m, hd, (0.29, 0.29, 0.08), k["cap"], (0, 0, 0.28)); cuboid(m, hd, (0.26, 0.14, 0.03), k["cap"], (0, 0.19, 0.25))
        if k.get("fan"):
            for ex in (-0.065, 0.065):
                cuboid(m, hd, (0.06, 0.02, 0.06), (255, 255, 255), (ex, 0.14, 0.19), EMIT)
                cuboid(m, hd, (0.03, 0.02, 0.03), (10, 10, 10), (ex, 0.15, 0.185), EMIT)
            cuboid(m, hd, (0.12, 0.02, 0.07), (90, 20, 24), (0, 0.14, 0.06), EMIT)
        else:
            for ex in (-0.06, 0.06): cuboid(m, hd, (0.04, 0.02, 0.04), (20, 20, 20), (ex, 0.14, 0.17), EMIT)

# ---------------- stadium (static) ----------------
def tile_col(x, y, rnd):
    ax = abs(x)
    if ax > 26.67:
        return (34, 96, 44) if ax < 37 else (40, 44, 70)
    if y < 0 or y > 100: return (28, 40, 110)
    g = rnd.uniform(-6, 6)
    return (50 + g, 148 + g, 60 + g) if int(math.floor(y / 5)) % 2 else (42 + g, 128 + g, 50 + g)

def build_ground():
    m = Mesh(); rnd = random.Random(1)
    xs = [-40, -37, -33.3, -30, -26.67] + [round(-26.67 + i * 26.67 / 8, 3) for i in range(1, 16)] + [26.67, 30, 33.3, 37, 40]
    ys = [y * 2.5 for y in range(-6, 47)]
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            x0, x1, y0, y1 = xs[i], xs[i + 1], ys[j], ys[j + 1]
            m.quad([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], tile_col((x0 + x1) / 2, (y0 + y1) / 2, rnd), (0, 0, 1))
    return m

def strip(m, x0, x1, y0, y1, col, seg=6.67, flag=0, z=0.0):
    nx = max(1, int(math.ceil((x1 - x0) / seg))); ny = max(1, int(math.ceil((y1 - y0) / seg)))
    for i in range(nx):
        for j in range(ny):
            a0, a1 = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx
            b0, b1 = y0 + (y1 - y0) * j / ny, y0 + (y1 - y0) * (j + 1) / ny
            m.quad([(a0, b0, z), (a1, b0, z), (a1, b1, z), (a0, b1, z)], col, (0, 0, 1), flag)

def build_marks():
    m = Mesh(); W_ = (236, 236, 226)
    for y in range(0, 101, 5): strip(m, -26.67, 26.67, y - 0.08, y + 0.08, W_)
    for s in (-1, 1): strip(m, s * 26.67 - 0.15 * (s > 0), s * 26.67 + 0.15 * (s < 0), -10, 110, W_, seg=8)
    for y in range(1, 100):
        if y % 5:
            for hx in (-3.1, 3.1): m.quad([(hx - 0.3, y - 0.06, 0), (hx + 0.3, y - 0.06, 0), (hx + 0.3, y + 0.06, 0), (hx - 0.3, y + 0.06, 0)], W_, (0, 0, 1))
    return m

def build_stadium():
    m = Mesh(); rnd = random.Random(7)
    cols = [(200, 50, 50), (235, 235, 235), (40, 80, 190), (230, 180, 50), (90, 90, 110), (200, 120, 60), (60, 60, 70)]
    for s in (-1, 1):
        # padded wall
        for y in range(-20, 130, 10):
            m.quad([(s * 37, y, 0), (s * 37, y + 10, 0), (s * 37, y + 10, 1.3), (s * 37, y, 1.3)], (30, 40, 90), (-s, 0, 0))
        # stands slope + crowd
        for y in range(-20, 130, 10):
            for r in range(4):
                x0, x1 = s * (38 + r * 6), s * (38 + (r + 1) * 6); z0, z1 = 1.3 + r * 4.5, 1.3 + (r + 1) * 4.5
                m.quad([(x0, y, z0), (x0, y + 10, z0), (x1, y + 10, z1), (x1, y, z1)], (34, 36, 58), (-s * 0.6, 0, 0.8))
        for r in range(14):
            for yy in np.arange(-18, 128, 1.1):
                if rnd.random() < 0.85:
                    xb = s * (39 + r * 1.65); zb = 1.3 + (r * 1.65 + 1) * 0.75 + 0.2
                    c = rnd.choice(cols)
                    m.quad([(xb, yy, zb), (xb, yy + 0.8, zb), (xb, yy + 0.8, zb + 0.9), (xb, yy, zb + 0.9)], c, (-s, 0, 0.2), NOCULL)
                    m.quad([(xb, yy + 0.15, zb + 0.9), (xb, yy + 0.65, zb + 0.9), (xb, yy + 0.65, zb + 1.35), (xb, yy + 0.15, zb + 1.35)],
                           (210, 160, 120) if rnd.random() < 0.7 else (120, 80, 50), (-s, 0, 0.2), NOCULL)
    for e, ys in ((-1, -12), (1, 112)):
        for x in range(-40, 40, 10):
            m.quad([(x, ys, 0), (x + 10, ys, 0), (x + 10, ys, 1.3), (x, ys, 1.3)], (30, 40, 90), (0, -e, 0))
            for r in range(4):
                y0, y1 = ys + e * (1 + r * 6), ys + e * (1 + (r + 1) * 6); z0, z1 = 1.3 + r * 4.5, 1.3 + (r + 1) * 4.5
                m.quad([(x, y0, z0), (x + 10, y0, z0), (x + 10, y1, z1), (x, y1, z1)], (34, 36, 58), (0, -e * 0.6, 0.8))
        for r in range(14):
            for xx in np.arange(-38, 38, 1.1):
                if rnd.random() < 0.85:
                    yb = ys + e * (2 + r * 1.65); zb = 1.3 + (r * 1.65 + 1) * 0.75 + 0.2
                    m.quad([(xx, yb, zb), (xx + 0.8, yb, zb), (xx + 0.8, yb, zb + 0.9), (xx, yb, zb + 0.9)], rnd.choice(cols), (0, -e, 0.2), NOCULL)
    # light towers
    for (tx, ty) in ((-50, -2), (50, -2), (-50, 102), (50, 102)):
        cuboid(m, T(tx, ty, 0), (0.8, 0.8, 34), (70, 74, 90), (0, 0, 17))
        nx, ny = -np.sign(tx), 0.0
        for i in range(4):
            for j in range(3):
                yy = ty - 4.5 + i * 3; zz = 32 + j * 2.4
                m.quad([(tx, yy, zz), (tx, yy + 2.4, zz), (tx, yy + 2.4, zz + 2), (tx, yy, zz + 2)], (255, 250, 225), (nx, ny, 0), EMIT | NOCULL | NOFOG)
    return m

GROUND = build_ground().arrays(); MARKS = build_marks().arrays(); STADIUM = build_stadium().arrays()

def line_mesh(y, w=0.62):
    m = Mesh(); strip(m, -26.67, 26.67, y - w / 2, y + w / 2, (255, 255, 255), seg=3.0); return m.arrays()
LINE = line_mesh(LZ); LOS = line_mesh(30.0, 0.4)

# ---------------- camera + raster ----------------
class Cam:
    def __init__(self, pos, tgt, fov=50.0, roll=0.0):
        self.p = np.asarray(pos, np.float32); t = np.asarray(tgt, np.float32)
        f = t - self.p; f /= np.linalg.norm(f)
        r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, f)
        if roll:
            c, s = math.cos(roll), math.sin(roll); r, u = r * c + u * s, -r * s + u * c
        self.f, self.r, self.u = f, r, u; self.fov = fov
    def proj(self, P, W=RW, H=RH):
        P = np.asarray(P, np.float32) - self.p
        x = P @ self.r; y = P @ self.f; z = P @ self.u
        fl = (W / 2) / math.tan(math.radians(self.fov) / 2)
        y_ = np.maximum(y, 1e-3)
        return W / 2 + fl * x / y_, H / 2 - fl * z / y_, y

LIGHT = np.array([0.35, -0.45, 0.82], np.float32); LIGHT /= np.linalg.norm(LIGHT)

def draw(d, cam, arr, W, H, flat=None, fog=(25, 120)):
    if arr is None: return
    Q, N, C, F = arr
    u, v, dep = cam.proj(Q.reshape(-1, 3), W, H)
    u = u.reshape(Q.shape[0], 4); v = v.reshape(Q.shape[0], 4); dep = dep.reshape(Q.shape[0], 4)
    ok = (dep > 0.25).all(1)
    ctr = Q.mean(1); view = ctr - cam.p
    facing = ((N * view).sum(1) < 0) | ((F & NOCULL) > 0)
    ok &= facing
    ok &= (u.max(1) > -2) & (u.min(1) < W + 2) & (v.max(1) > -2) & (v.min(1) < H + 2)
    idx = np.nonzero(ok)[0]
    if not len(idx): return
    md = dep[idx].mean(1); idx = idx[np.argsort(-md)]; md = dep[idx].mean(1)
    if flat is not None:
        cols = np.tile(np.asarray(flat, np.float32), (len(idx), 1))
    else:
        lam = 0.58 + 0.42 * np.clip(N[idx] @ LIGHT, 0, 1)
        cols = np.where(((F[idx] & EMIT) > 0)[:, None], C[idx], C[idx] * lam[:, None])
        fg = np.clip((md - fog[0]) / (fog[1] - fog[0]), 0, 0.85)
        fg = np.where((F[idx] & NOFOG) > 0, 0, fg)
        cols = cols * (1 - fg[:, None]) + FOG * fg[:, None]
    U = np.round(u[idx]).astype(int); V = np.round(v[idx]).astype(int)        # PS1 vertex snap
    cols = np.clip(cols, 0, 255).astype(int)
    for i in range(len(idx)):
        d.polygon([(U[i, 0], V[i, 0]), (U[i, 1], V[i, 1]), (U[i, 2], V[i, 2]), (U[i, 3], V[i, 3])], fill=tuple(cols[i]))

SKY_CACHE = {}
def sky(W, H):
    if (W, H) not in SKY_CACHE:
        a = np.zeros((H, W, 3), np.float32); g = np.linspace(0, 1, H)[:, None]
        a[:] = (np.array([6, 8, 22]) * (1 - g) + np.array([30, 36, 78]) * g)[:, None, :]
        SKY_CACHE[(W, H)] = Image.fromarray(a.astype(np.uint8))
    return SKY_CACHE[(W, H)].copy()

def render(cam, actors=None, W=RW, H=RH, line=True, los=False, flash=0, t=0.0, extra=None):
    im = sky(W, H); d = ImageDraw.Draw(im)
    draw(d, cam, GROUND, W, H); draw(d, cam, MARKS, W, H); draw(d, cam, STADIUM, W, H)
    m = Mesh()
    if actors: actors(m)
    draw(d, cam, m.arrays(), W, H)
    if extra: extra(d)
    a = np.asarray(im).astype(np.int16)
    green = (a[..., 1] > a[..., 0] + 14) & (a[..., 1] > a[..., 2] + 14) & (a[..., 1] > 36)
    for on, arr, col in ((los, LOS, (60, 130, 255)), (line, LINE, (255, 214, 20))):
        if not on: continue
        mk = Image.new("RGB", (W, H), 0); draw(ImageDraw.Draw(mk), cam, arr, W, H, flat=(255, 255, 255))
        mm = (np.asarray(mk)[..., 0] > 0) & green
        for c in range(3): a[..., c] = np.where(mm, col[c], a[..., c])
    if flash:
        rnd = random.Random(int(t * 15))
        for _ in range(int(flash)):
            fx, fy = rnd.randrange(W), rnd.randrange(H)
            if a[fy, fx, 2] > a[fy, fx, 1] - 10 and fy < H * 0.6: a[max(0, fy - 1):fy + 1, max(0, fx - 1):fx + 1] = 255
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def ps1_post(im):
    """15-bit color + ordered dither, x4 nearest, bloom."""
    a = np.asarray(im).astype(np.float32)
    h, w = a.shape[:2]
    b = np.tile(px16.BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w][..., None]
    a = np.clip(np.floor(a / 8 + 0.5 + b) * 8, 0, 255).astype(np.uint8)
    big = cv2.resize(a, (w * 4, h * 4), interpolation=cv2.INTER_NEAREST)
    small = cv2.resize(big, (w, h), interpolation=cv2.INTER_AREA)
    br = (small * (small.max(2)[..., None] > 205)).astype(np.uint8)
    glow = cv2.resize(cv2.GaussianBlur(br, (0, 0), 3), (w * 4, h * 4), interpolation=cv2.INTER_LINEAR)
    big = cv2.addWeighted(big, 1.0, glow, 0.9, 0)
    big[3::4] = (big[3::4] * 0.9).astype(np.uint8)
    return big

# ---------------- scenes ----------------
def lerp(a, b, s): return tuple(x + (y - x) * s for x, y in zip(a, b))

def sparkles(d, cam, t0, lt_, W=RW, H=RH):
    rnd = random.Random(5)
    for i in range(36):
        xw = -26 + 52 * rnd.random(); born = t0 + (xw + 26) / 52 * 0.4; age = lt_ - born
        if 0 <= age < 0.5:
            u, v, dp = cam.proj([[xw, LZ, 0.2 + age * 1.5 * rnd.random()]], W, H)
            if dp[0] > 0:
                x, y = int(u[0]), int(v[0]); s_ = 2 if age < 0.25 else 1
                d.line([x - s_, y, x + s_, y], fill=(255, 240, 150)); d.line([x, y - s_, x, y + s_], fill=(255, 240, 150))

def formation(m, ph=0.0):
    for i in range(5): person(m, "red", -4 + 2 * i, 29.2, 0, 0, "stand", bend=0.5)
    person(m, "red", 0, 25.5, 0, 0, "stand"); person(m, "red", -9, 29.0, 0, 0, "stand"); person(m, "red", 10, 28.6, 0, 0, "stand")
    for i in range(4): person(m, "white", -3 + 2 * i, 31.0, math.pi, 0, "stand", bend=0.5)
    for (x, y) in ((-6, 34), (6, 34.5), (0, 36), (-12, 40), (12, 41)): person(m, "white", x, y, math.pi, 0, "stand")

def sc_hook(t, lt_, u):
    a = -0.35 + 0.5 * ease(u)
    pos = (-38 * math.cos(a) * 0.85, 33 + 38 * math.sin(a) * 0.85, 17 - 5 * ease(u))
    cam = Cam(pos, (0, 34 + 2 * u, 0), 44 - 6 * u)
    return render(cam, formation, line=lt_ > 0.55, los=True, flash=6, t=t,
                  extra=(lambda d: sparkles(d, cam, 0.55, lt_)) if lt_ < 1.4 else None)

def sc_paint(t, lt_, u):
    W_, H_ = RW, RH
    tall = Image.new("RGB", (W_, 400), (14, 20, 44)); d = ImageDraw.Draw(tall)
    for x in range(0, W_, 12): d.line([x, 0, x, 400], fill=(22, 30, 62))
    cam = Cam((-40, 30, 14), (0, 33, 0), 40)
    pa = render(cam, formation, W=215, H=110, line=False, los=True, flash=3, t=t)
    pb = render(cam, formation, W=215, H=110, line=True, los=True, flash=3, t=t)
    for (yy, cc, im_, lab) in ((14, (240, 240, 232), pa, "STADIUM"), (272, (255, 214, 20), pb, "YOUR TV")):
        d.rectangle([17, yy - 3, 237, yy + 113], fill=(8, 10, 20)); d.rectangle([18, yy - 2, 236, yy + 112], fill=cc)
        tall.paste(im_, (20, yy)); lw_ = tw(lab) + 8
        d.rectangle([20, yy + 98, 20 + lw_, yy + 110], fill=(8, 10, 20)); txt(d, (24, yy + 100), lab, cc)
    d.rectangle([72, 158, 182, 238], fill=(8, 10, 20)); d.rectangle([74, 160, 180, 236], fill=(44, 50, 70))
    for r in range(3):
        d.rectangle([80, 166 + r * 11, 174, 173 + r * 11], fill=(24, 28, 40))
        for j in range(6):
            on = (int(lt_ * 12) + r * 3 + j * 5) % 7 < 3
            d.rectangle([84 + j * 6, 168 + r * 11, 86 + j * 6, 170 + r * 11], fill=(60, 255, 90) if on else (20, 60, 30))
    n = int(lt_ * 60) % 100000
    d.rectangle([80, 202, 174, 232], fill=(6, 8, 14)); txt(d, (127, 205), "FRAME", (130, 140, 170), "ma"); txt(d, (127, 219), f"{n:05d}", (255, 214, 20), "ma")
    for (ya, yb) in ((128, 158), (238, 269)):
        d.line([127, ya, 127, yb], fill=(70, 74, 96), width=3)
        for k in range(3):
            py = ya + ((lt_ * 70 + k * 11) % (yb - ya)); d.rectangle([125, py - 2, 129, py + 2], fill=(255, 230, 80))
    oy = int(ease(min(1, u * 1.15)) * (400 - H_))
    return tall.crop((0, oy, W_, oy + H_))

def sc_green(t, lt_, u):
    return px16.sc_green(t, lt_, u).resize((RW, RH), Image.NEAREST)

def sc_body(t, lt_, u):
    yr = LZ + 12 - 22 * ease(u * 1.05); slow = abs(u - 0.5) < 0.2
    ph = lt_ * (5 if slow else 13)
    orbit = -0.5 + 0.8 * u
    cam = Cam((10 * math.sin(orbit), yr - 10 * math.cos(orbit) - 2, 1.4), (1, yr + 2, 1.0), 52)
    def act(m):
        person(m, "red", 1, yr, math.pi, ph)
        person(m, "white", -2.5, yr + 4 + 2 * u, math.pi, ph + 1); person(m, "white", 4, yr + 6, math.pi, ph + 2)
        if slow:
            for k in (1.0, 2.0): person(m, "red", 1, yr + k * 0.9, math.pi, ph - k * 0.4)
    return render(cam, act, los=True, flash=5, t=t)

# fan geometry: camera fixed at FC, line at LZ; crotch (z=0.98) lines up with the line when the fan stands at YF
HC = 2.0; YC = LZ - 15.0; ZCR = 0.99
YF = YC + (LZ - YC) * (HC - ZCR) / HC
FCAM = (0.0, YC, HC)

def sc_fan(t, lt_, u):
    p = ease(min(1, u / 0.82)); yf = YF + 45 * (1 - p)
    ph = lt_ * 14 if u < 0.82 else 0
    back = 12 * (1 - p)                                                   # camera trucks back with him
    sh = 0.08 * math.sin(lt_ * 23) * (1 - p)
    cam = Cam((FCAM[0] + sh, YC + back, HC + 0.6 * (1 - p)), (0, yf, 1.0), 48 - 8 * p)
    def act(m):
        person(m, "fan", 0, yf, math.pi, ph, "run" if u < 0.82 else "up")
        for i, xo in enumerate((-2.6, 2.9)):
            person(m, "sec", xo + 0.4 * math.sin(lt_ * 3 + i), yf + 6 + 2.5 * i + 10 * max(0, u - 0.82), math.pi, ph + 1.5 * i)
    return render(cam, act, flash=8 + 40 * u, t=t)

def fan_still(m, extra_people=True):
    person(m, "fan", 0, YF, math.pi, 0, "up")
    if extra_people:
        person(m, "sec", -2.6, YF + 7, math.pi, 0.4); person(m, "sec", 2.9, YF + 9.5, math.pi, 2.0)

def sc_dick(t, lt_, u):
    z = ease(lt_ / 0.7)
    cam = Cam(FCAM, (0, YF, lerp((1.0,), (ZCR,), z)[0]), 48 - 32 * z, roll=0.06 * math.sin(lt_ * 1.5) * z)
    def ex(d):
        if t > T_DICK:
            pp = ease((t - T_DICK) / 0.4); n = int(48 * pp)
            u_, v_, _ = cam.proj([[0, YF, ZCR]])
            cx, cy = u_[0], v_[0]
            pts = [(cx + 58 * math.cos(2 * math.pi * i / 48 - 2.2), cy + 26 * math.sin(2 * math.pi * i / 48 - 2.2)) for i in range(n + 1)]
            if len(pts) > 1:
                d.line(pts, fill=(160, 60, 0), width=5); d.line(pts, fill=(255, 140, 20), width=3)
    im = render(cam, fan_still, flash=2, t=t)
    ex(ImageDraw.Draw(im))
    return im

def sc_review(t, lt_, u):
    if t < T_HE - 0.55:
        e_ = ease(u * 1.6)
        cam = Cam((-3.6 + 1.0 * e_, -42.6 + 0.3 * e_, 2.4 - 0.2 * e_), (0.5, -39.6, 1.25), 36 - 6 * e_)
        im = Image.new("RGB", (RW, RH), (40, 42, 60)); d = ImageDraw.Draw(im)
        room = Mesh()
        room.quad([(-6, -46, 0), (6, -46, 0), (6, -34, 0), (-6, -34, 0)], (78, 78, 98), (0, 0, 1))
        room.quad([(-6, -38.6, 0), (6, -38.6, 0), (6, -38.6, 4), (-6, -38.6, 4)], (56, 60, 86), (0, -1, 0))
        cuboid(room, T(0.9, -39.2, 0), (1.6, 0.9, 1.05), (34, 34, 40), (0, 0, 0.52))           # desk
        cuboid(room, T(0.9, -39.3, 1.05), (1.5, 0.3, 1.0), (12, 12, 16), (0, 0, 0.5))          # monitor
        room.quad([(0.2, -39.46, 1.12), (1.6, -39.46, 1.12), (1.6, -39.46, 1.98), (0.2, -39.46, 1.98)], (120, 200, 255), (0, -1, 0), EMIT)
        person(room, "ref", 0.0, -40.0, 0.0, 0, "reach", bend=0.55)
        cuboid(room, T(0.0, -39.75, 1.55), (0.62, 0.62, 0.62), (14, 14, 18))                     # the hood
        draw(d, cam, room.arrays(), RW, RH, fog=(30, 60))
        # monitor shows the freeze frame
        uu, vv, _ = cam.proj([[0.2, -39.46, 1.98], [1.6, -39.46, 1.12]])
        x0, y0, x1, y1 = int(min(uu)), int(min(vv)), int(max(uu)), int(max(vv))
        if x1 - x0 > 6 and y1 - y0 > 6:
            mc = Cam(FCAM, (0, YF, 1.0), 30)
            mon = render(mc, lambda m: fan_still(m, False), W=x1 - x0, H=y1 - y0, flash=0)
            im.paste(mon, (x0, y0))
        sec_ = int(ease(lt_ / max(0.5, T_HE - 0.7 - SPANS["06_review"][0])) * 240)
        d.rectangle([8, 8, 92, 34], fill=(6, 6, 10)); txt(d, (14, 11), "REVIEW", (255, 60, 60)); txt(d, (14, 23), f"{sec_ // 60}:{sec_ % 60:02d}", (255, 214, 20))
        return im
    push = ease((t - (T_HE - 0.55)) / 3.0)
    shake = max(0, 1 - (t - T_SHORT) / 0.35) * 0.06 * math.sin(t * 90) if t > T_SHORT else 0
    cam = Cam(FCAM, (-0.6 + shake, YF, 1.1 + shake), 44 - 6 * push)
    def act(m):
        person(m, "fan", 0, YF, math.pi, 0, "up")
        person(m, "ref", -1.15, YF + 0.35, math.pi - 0.3, 0, "inch")
        for xo in (-3.0, 2.4):
            person(m, "chain", xo, YF + 0.8, math.pi, 0, "pole")
            cuboid(m, T(xo + 0.35, YF + 0.55, 0), (0.09, 0.09, 2.8), (255, 140, 30), (0, 0, 1.4))
            cuboid(m, T(xo + 0.35, YF + 0.55, 2.8), (0.4, 0.12, 0.3), (255, 214, 20), (0, 0, 0.15))
        cuboid(m, T(-0.3, YF + 0.5, ZCR + 0.02), (5.4, 0.04, 0.04), (190, 190, 200))      # the chain, at crotch height
    return render(cam, act, flash=4 + (50 if t > T_SHORT else 0), t=t)

SCENES = {"00_hook": sc_hook, "01_paint": sc_paint, "02_green": sc_green, "03_body": sc_body,
          "04_fan": sc_fan, "05_dick": sc_dick, "06_review": sc_review}

def frame32(t):
    k = px.which(t); s0 = SPANS[k][0]; lt_ = t - s0
    i = LINES.index(k); nxt = SPANS[LINES[i + 1]][0] if i + 1 < len(LINES) else TOTAL
    u = lt_ / max(0.1, nxt - s0)
    sc = SCENES[k](t, lt_, u)
    slow, head, hl, g, live = px16.hud_info(k, t, lt_, u)
    im = px.bg(); d = ImageDraw.Draw(im); d.fontmode = "1"
    box(d, 3, 54, 176, 225, px.INK, px.GREY)
    px.badge(d, slow); px.header(d, head, hl); px.captions(d, t)
    big = cv2.resize(np.asarray(im), (1080, 1920), interpolation=cv2.INTER_NEAREST).copy()
    s = ps1_post(sc)
    if lt_ < 0.1 and i > 0: s = cv2.addWeighted(s, 0.45, np.full_like(s, 255), 0.55, 0)
    big[OY:OY + s.shape[0], OX:OX + s.shape[1]] = s
    ov = Image.new("RGBA", (180, 320), (0, 0, 0, 0)); od = ImageDraw.Draw(ov); od.fontmode = "1"
    if live:
        rect(od, 7, 57, 41, 66, (6, 8, 18, 200))
        if int(t * 2) % 2: od.ellipse([9, 59, 13, 63], fill=px.RED)
        txt(od, (16, 58), "LIVE", px.WHITE)
    if g: px.gauge(od, 28, 194, *g)
    if k == "06_review" and t > T_SHORT:
        sz = "SHORT."; bw = tw(sz) + 12; jit = int(2 * max(0, 1 - (t - T_SHORT) / 0.3) * math.sin(t * 80))
        box(od, 90 - bw // 2 + jit, 74, 90 + bw // 2 + jit, 92, px.RED, px.WHITE); txt(od, (90 + jit, 79), sz, px.WHITE, "ma")
    ovb = cv2.resize(np.asarray(ov), (1080, 1920), interpolation=cv2.INTER_NEAREST)
    al = ovb[..., 3:4].astype(np.float32) / 255
    return (big * (1 - al) + ovb[..., :3] * al).astype(np.uint8)

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for tt in sys.argv[3].split(","):
        Image.fromarray(frame32(float(tt))).resize((360, 640), Image.LANCZOS).save(f"{out}/s_{float(tt):05.2f}.png")
