"""128-bit world: fast smooth primitives (precomputed unit meshes, numpy-transformed), anatomical people,
field paint texture, stadium bowl with a real crowd, light rigs and a jumbotron."""
import math, os, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ps1, r64
from ps1 import Mesh, T, RX, RY, RZ, cuboid, EMIT, NOCULL, NOFOG

# ---------------- triangle batches on Mesh ----------------
def add_batch(m, V, N, col, flag=0):
    if not hasattr(m, "tb"): m.tb = []
    m.tb.append((V.astype(np.float32), N.astype(np.float32), np.asarray(col, np.float32) / 255.0, float(flag)))

def _unit_sphere(lat=10, lon=18):
    th = np.linspace(0, math.pi, lat + 1); ph = np.linspace(0, 2 * math.pi, lon + 1)
    P = np.stack([np.outer(np.sin(th), np.cos(ph)), np.outer(np.sin(th), np.sin(ph)), np.outer(np.cos(th), np.ones_like(ph))], -1)
    tri = []
    for i in range(lat):
        for j in range(lon):
            a, b, c, d = P[i, j], P[i + 1, j], P[i + 1, j + 1], P[i, j + 1]
            tri += [a, b, c, a, c, d]
    return np.array(tri, np.float32)
US = _unit_sphere(5, 7)
def _unit_ring(sides=16):
    a = np.linspace(0, 2 * math.pi, sides + 1)
    tri = [];
    for i in range(sides):
        for (t0, t1) in ((0, 1),):
            p = [(a[i], 0.0), (a[i + 1], 0.0), (a[i + 1], 1.0), (a[i], 1.0)]
            tri += [p[0], p[1], p[2], p[0], p[2], p[3]]
    return np.array(tri, np.float32)   # (ang, t)
UR = _unit_ring(6)

def sph(m, M, rad, col, off=(0, 0, 0), flag=0):
    rad = np.asarray(rad if hasattr(rad, "__len__") else (rad, rad, rad), np.float32)
    V = US * rad + np.asarray(off, np.float32)
    N = US / rad; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    R = M[:3, :3]; Vw = V @ R.T + M[:3, 3]; Nw = N @ R.T
    add_batch(m, Vw, Nw, col, flag)

def frus(m, M, r0, r1, L, col, off=(0, 0, 0), ry=1.0, flag=0, caps=False):
    """tapered tube from joint (top, z=off) down -z by L. ry scales the y radius."""
    ang = UR[:, 0]; t = UR[:, 1]
    r = r0 * (1 - t) + r1 * t
    V = np.stack([r * np.cos(ang), r * ry * np.sin(ang), -t * L], 1) + np.asarray(off, np.float32)
    N = np.stack([np.cos(ang), np.sin(ang) / ry, np.full_like(ang, (r1 - r0) / max(L, 1e-4))], 1)
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    R = M[:3, :3]; add_batch(m, V @ R.T + M[:3, 3], N @ R.T, col, flag)
    if caps:
        sph(m, M, (r0, r0 * ry, r0 * 0.5), col, off, flag)
        sph(m, M, (r1, r1 * ry, r1 * 0.5), col, (off[0], off[1], off[2] - L), flag)

def ellip(m, M, rad, col, off=(0, 0, 0), lat=6, lon=10, flag=0): sph(m, M, rad, col, off, flag)
def prism(m, M, r, length, col, off=(0, 0, 0), sides=8, flag=0, ry=None):
    ox, oy, oz = off; frus(m, M, r, r, length, col, (ox, oy, oz + length / 2), (ry / r) if ry else 1.0, flag, caps=True)

# ---------------- people ----------------
KINDS = r64.KINDS
KINDS.update({
    "red":   dict(skin=(150, 100, 70), shirt=(190, 30, 36), pants=(236, 226, 200), sock=(190, 30, 36), shoe=(24, 24, 26), helmet=(190, 30, 36), pads=True, glove=(240, 240, 240), stripe=(240, 240, 240)),
    "white": dict(skin=(214, 164, 120), shirt=(238, 238, 234), pants=(238, 238, 234), sock=(30, 60, 150), shoe=(24, 24, 26), helmet=(30, 60, 150), pads=True, glove=(30, 60, 150), stripe=(240, 240, 240)),
    "lineman": dict(skin=(150, 100, 70), shirt=(190, 30, 36), pants=(236, 226, 200), sock=(190, 30, 36), shoe=(24, 24, 26), helmet=(190, 30, 36), pads=True, glove=(240, 240, 240), stripe=(240, 240, 240), wide=1.12),
    "tackle": dict(skin=(214, 164, 120), shirt=(190, 30, 36), pants=(236, 226, 200), sock=(190, 30, 36), shoe=(24, 24, 26), helmet=(190, 30, 36), pads=True, glove=(240, 240, 240), stripe=(240, 240, 240), wide=1.15),
    "fan":   dict(skin=(70, 176, 78), shirt=(70, 176, 78), pants=(70, 176, 78), sock=(70, 176, 78), shoe=(62, 160, 70), belly=True, fanface=True),
    "secg":  dict(skin=(70, 176, 78), shirt=(70, 176, 78), pants=(70, 176, 78), sock=(70, 176, 78), shoe=(62, 160, 70), vest=True),
    "sec":   dict(skin=(214, 164, 120), shirt=(30, 30, 36), pants=(150, 130, 96), sock=(40, 40, 40), shoe=(22, 22, 22), vest=True),
    "ref":   dict(skin=(214, 164, 120), shirt=(240, 240, 236), pants=(26, 26, 30), sock=(26, 26, 30), shoe=(16, 16, 16), stripes=True, cap=(245, 245, 245)),
    "coach": dict(skin=(214, 164, 120), shirt=(190, 30, 36), pants=(170, 150, 110), sock=(40, 40, 40), shoe=(30, 30, 30), cap=(190, 30, 36), headset=True),
    "chain": dict(skin=(150, 100, 70), shirt=(255, 140, 30), pants=(30, 30, 34), sock=(30, 30, 34), shoe=(14, 14, 14), cap=(255, 140, 30)),
    "golfer": dict(skin=(214, 164, 120), shirt=(40, 120, 200), pants=(200, 186, 150), sock=(240, 240, 240), shoe=(240, 240, 240), cap=(240, 240, 240), glove=(250, 250, 250)),
    "mad":   dict(skin=(232, 112, 96), shirt=(230, 60, 140), pants=(240, 240, 236), sock=(240, 240, 240), shoe=(30, 30, 30), cap=(30, 30, 30), glove=(250, 250, 250), angry=True),
    "dude":  dict(skin=(214, 164, 120), shirt=(130, 134, 144), pants=(50, 70, 120), sock=(50, 70, 120), shoe=(230, 230, 230), hair=None),
    "pit":   dict(skin=(150, 100, 70), shirt=(30, 30, 34), pants=(214, 174, 56), sock=(30, 30, 34), shoe=(20, 20, 22), helmet=(24, 24, 28), pads=True, glove=(30, 30, 34), stripe=(214, 174, 56)),
    "bal":   dict(skin=(214, 164, 120), shirt=(76, 40, 140), pants=(238, 238, 234), sock=(76, 40, 140), shoe=(20, 20, 22), helmet=(70, 36, 130), pads=True, glove=(76, 40, 140), stripe=(30, 30, 30)),
    "pit_old": dict(skin=(150, 100, 70), shirt=(30, 30, 34), pants=(214, 174, 56), sock=(30, 30, 34), shoe=(20, 20, 22), helmet=(24, 24, 28), pads=True, glove=(30, 30, 34), stripe=(214, 174, 56), beard=(210, 210, 214)),
    "bal_old": dict(skin=(214, 164, 120), shirt=(76, 40, 140), pants=(238, 238, 234), sock=(76, 40, 140), shoe=(20, 20, 22), helmet=(70, 36, 130), pads=True, glove=(76, 40, 140), stripe=(30, 30, 30), beard=(220, 220, 224)),
    "announcer": dict(skin=(214, 164, 120), shirt=(40, 44, 60), pants=(40, 44, 60), sock=(30, 30, 30), shoe=(20, 20, 20), headset=True),
    "cel":   dict(skin=(150, 100, 70), shirt=(0, 122, 62), pants=(0, 122, 62), sock=(240, 240, 240), shoe=(240, 240, 240)),
    "cel2":  dict(skin=(214, 164, 120), shirt=(0, 122, 62), pants=(0, 122, 62), sock=(240, 240, 240), shoe=(20, 20, 20)),
    "six":   dict(skin=(150, 100, 70), shirt=(0, 90, 170), pants=(0, 90, 170), sock=(240, 240, 240), shoe=(240, 240, 240)),
    "six2":  dict(skin=(214, 164, 120), shirt=(0, 90, 170), pants=(0, 90, 170), sock=(200, 30, 50), shoe=(20, 20, 20)),
    "singer": dict(skin=(214, 164, 120), shirt=(200, 30, 50), pants=(30, 30, 40), sock=(30, 30, 30), shoe=(20, 20, 20), hair=(60, 40, 24)),
    "santa": dict(skin=(230, 180, 150), shirt=(200, 20, 30), pants=(200, 20, 30), sock=(20, 20, 20), shoe=(20, 20, 20), belly=True, santa=True),
    "ann2":  dict(skin=(196, 150, 110), shirt=(110, 110, 120), pants=(110, 110, 120), sock=(30, 30, 30), shoe=(20, 20, 20), headset=True),
    "anchor": dict(skin=(214, 164, 120), shirt=(26, 34, 70), pants=(26, 34, 70), sock=(30, 30, 30), shoe=(20, 20, 20), hair=(50, 34, 22)),
    "doc":   dict(skin=(196, 150, 110), shirt=(230, 230, 235), pants=(60, 60, 70), sock=(30, 30, 30), shoe=(20, 20, 20), hair=(140, 140, 140)),
    "beardo": dict(skin=(214, 164, 120), shirt=(90, 110, 80), pants=(50, 60, 90), sock=(50, 60, 90), shoe=(200, 200, 200), hair=(80, 52, 30), beard2=(90, 58, 34)),
    "granny": dict(skin=(226, 184, 150), shirt=(150, 120, 190), pants=(120, 100, 150), sock=(226, 184, 150), shoe=(240, 240, 240), hair=(220, 220, 225)),
    "cashier": dict(skin=(150, 100, 70), shirt=(200, 20, 30), pants=(30, 30, 40), sock=(30, 30, 40), shoe=(20, 20, 20), hair=(30, 20, 14)),
    "shop1": dict(skin=(150, 100, 70), shirt=(240, 200, 60), pants=(40, 40, 50), sock=(40, 40, 50), shoe=(240, 240, 240)),
    "shop2": dict(skin=(214, 164, 120), shirt=(60, 160, 200), pants=(200, 186, 150), sock=(240, 240, 240), shoe=(60, 40, 30), hair=(170, 120, 60)),
    "shop3": dict(skin=(196, 150, 110), shirt=(220, 100, 150), pants=(60, 70, 112), sock=(60, 70, 112), shoe=(240, 240, 240), hair=(30, 20, 14)),
    "wife":  dict(skin=(214, 164, 120), shirt=(128, 72, 150), pants=(60, 70, 112), sock=(214, 164, 120), shoe=(60, 40, 40), hair=(64, 38, 24)),
})
SHADOWS = []
BEARD_LEN = 0.0

def pose_params(pose, phase, bend):
    P = dict(hipL=0.0, hipR=0.0, kneeL=0.05, kneeR=0.05, shL=0.0, shR=0.0, rlL=0.1, rlR=0.1, elL=0.2, elR=0.2,
             bend=bend, hipz=1.02, head=0.0, ankL=0.0, ankR=0.0, spread=0.0)
    s = math.sin(phase)
    if pose == "run":
        P.update(hipL=0.75 * s + 0.15, hipR=-0.75 * s + 0.15,
                 kneeL=0.3 + 1.2 * max(0.0, -math.sin(phase - 0.7)), kneeR=0.3 + 1.2 * max(0.0, math.sin(phase - 0.7)),
                 shL=-0.75 * s, shR=0.75 * s, elL=1.45, elR=1.45, rlL=0.12, rlR=0.12, bend=max(bend, 0.18),
                 hipz=1.0 - 0.035 * abs(math.cos(phase)), head=0.12)
    elif pose == "stance":
        P.update(bend=1.33, hipz=0.66, hipL=1.2, kneeL=1.75, hipR=0.75, kneeR=1.85, ankL=0.4, ankR=0.9,
                 shR=1.45, elR=0.0, rlR=0.05, shL=0.85, elL=0.9, rlL=0.25, head=1.05, spread=0.05)
    elif pose == "stance_hold":
        P.update(bend=1.33, hipz=0.66, hipL=1.2, kneeL=1.75, hipR=0.75, kneeR=1.85, ankL=0.4, ankR=0.9,
                 shR=1.45, elR=0.0, rlR=0.05, shL=1.25, elL=0.1, rlL=1.25, head=1.05, spread=0.05)
    elif pose == "stance_holdR":
        P.update(bend=1.33, hipz=0.66, hipL=1.2, kneeL=1.75, hipR=0.75, kneeR=1.85, ankL=0.4, ankR=0.9,
                 shL=1.45, elL=0.0, rlL=0.05, shR=1.25, elR=0.1, rlR=1.25, head=1.05, spread=0.05)
    elif pose == "up":
        P.update(shL=math.pi - 0.25, shR=math.pi - 0.25, rlL=0.3, rlR=0.3, elL=0.25, elR=0.25, head=0.25)
    elif pose == "inch":
        P.update(shL=0.75, shR=0.75, elL=1.25, elR=1.25, rlL=-0.32, rlR=-0.32)
    elif pose == "reach":
        P.update(shL=1.15, shR=1.15, elL=0.55, elR=0.55, rlL=-0.1, rlR=-0.1)
    elif pose == "pole":
        P.update(shR=0.55, elR=1.2, rlR=-0.15, shL=0.1, elL=0.3)
    elif pose == "sit":
        P.update(hipL=1.57, hipR=1.57, kneeL=1.57, kneeR=1.57, shL=0.45, shR=0.45, elL=1.15, elR=1.15, rlL=-0.05, rlR=-0.05)
    elif pose == "swing":                                   # phase 0..1: address -> top -> impact -> finish
        q = phase % 1.0
        if q < 0.45: a = 0.4 + (2.5 - 0.4) * (q / 0.45)                       # backswing
        elif q < 0.6: a = 2.5 - (2.5 + 0.2) * ((q - 0.45) / 0.15)             # downswing
        else: a = -0.2 - 1.6 * min(1, (q - 0.6) / 0.25)                      # follow through
        P.update(bend=0.42, hipz=0.98, kneeL=0.28, kneeR=0.28, hipL=0.18, hipR=0.18, spread=0.06,
                 shL=a, shR=a, rlL=-0.45, rlR=-0.45, elL=0.15, elR=0.35, head=0.35)
    elif pose == "throw":
        q = phase % 1.0
        if q < 0.5: a, e = 2.75, 1.7
        elif q < 0.65: f = (q - 0.5) / 0.15; a, e = 2.75 - 1.9 * f, 1.7 - 1.5 * f
        else: f = min(1, (q - 0.65) / 0.25); a, e = 0.85 - 1.3 * f, 0.2
        P.update(shR=a, elR=e, rlR=0.25, shL=1.1, elL=0.5, rlL=-0.2, bend=0.12, hipL=0.25, kneeL=0.25, hipR=-0.1, kneeR=0.15)
    elif pose == "holdball":
        P.update(shL=0.95, shR=0.95, elL=1.35, elR=1.35, rlL=-0.38, rlR=-0.38, head=-0.25)
    elif pose == "huddle":
        P.update(bend=0.75, hipL=0.55, hipR=0.55, kneeL=0.85, kneeR=0.85, hipz=0.9, shL=0.9, shR=0.9, elL=0.6, elR=0.6, rlL=0.2, rlR=0.2, head=0.5)
    return P

def person(m, kind, x, y, yaw=0.0, phase=0.0, pose="run", bend=0.0, z0=0.0, base=None, remote=False, prop=None, scale=1.0):
    k = KINDS[kind]
    if pose == "stand" and kind in ("red", "white", "lineman", "tackle") and bend > 0.3: pose = "huddle"
    P = pose_params(pose, phase, bend)
    B = (T(x, y, z0) @ RZ(yaw)) if base is None else base
    if scale != 1.0: B = B @ np.diag([scale, scale, scale, 1]).astype(np.float32)
    if base is None: SHADOWS.append((x, y, 0.45))
    wd = k.get("wide", 1.0)
    # legs
    for side, hp, kn, an in ((-1, P["hipL"], P["kneeL"], P["ankL"]), (1, P["hipR"], P["kneeR"], P["ankR"])):
        H = B @ T(side * (0.1 + P["spread"]) * wd, 0, P["hipz"]) @ RX(hp) @ RY(-side * 0.04)
        frus(m, H, 0.108 * wd, 0.068 * wd, 0.47, k["pants"])                            # thigh
        Kn = H @ T(0, 0, -0.47) @ RX(-kn)
        sph(m, Kn, (0.07 * wd, 0.075 * wd, 0.07 * wd), k["pants"], (0, 0.012, 0))         # knee
        frus(m, Kn, 0.062 * wd, 0.074 * wd, 0.15, k["sock"])                             # upper calf
        frus(m, Kn, 0.074 * wd, 0.044 * wd, 0.31, k["sock"], (0, 0, -0.15))              # lower calf
        A = Kn @ T(0, 0, -0.46) @ RX(an)
        sph(m, A, 0.045, k["sock"])
        sph(m, A, (0.055, 0.14, 0.045), k["shoe"], (0, 0.06, -0.04))                      # cleat
    # torso
    Pv = B @ T(0, 0, P["hipz"]) @ RX(-P["bend"])
    sph(m, Pv, (0.2 * wd, 0.13 * wd, 0.13), k["pants"], (0, 0, 0.02))
    if k.get("belly"):
        sph(m, Pv, (0.21, 0.19, 0.2), k["shirt"], (0, 0.05, 0.2)); sph(m, Pv, (0.21, 0.14, 0.17), k["shirt"], (0, 0, 0.44))
    else:
        sph(m, Pv, (0.18 * wd, 0.12 * wd, 0.18), k["shirt"], (0, 0, 0.2))
        sph(m, Pv, (0.22 * wd, 0.14 * wd, 0.19), k["shirt"], (0, 0, 0.42))
    if k.get("pads"):
        sph(m, Pv, (0.34 * wd, 0.18 * wd, 0.12), k["shirt"], (0, 0, 0.58))
        for sx in (-0.2, 0.2): sph(m, Pv, (0.13 * wd, 0.14 * wd, 0.1), k["stripe"], (sx * wd, 0, 0.62))
    if k.get("stripes"):
        for sx in (-0.15, -0.075, 0.0, 0.075, 0.15):
            cuboid(m, Pv, (0.03, 0.29, 0.5), (18, 18, 22), (sx, 0, 0.34))
    if k.get("vest"): frus(m, Pv, 0.2, 0.2, 0.07, (250, 210, 40), (0, 0, 0.42), ry=0.72)
    sw = (0.3 if k.get("pads") else 0.23) * wd
    # arms
    for side, sp, el, rl in ((-1, P["shL"], P["elL"], P["rlL"]), (1, P["shR"], P["elR"], P["rlR"])):
        S = Pv @ T(side * sw, 0, 0.56) @ RX(sp) @ RY(-side * rl)
        sph(m, S, 0.07 * wd, k["shirt"] if not k.get("fanface") else k["skin"])
        frus(m, S, 0.066 * wd, 0.05 * wd, 0.3, k["shirt"] if kind in ("ref", "sec", "coach", "chain", "wife") else k["skin"])
        E = S @ T(0, 0, -0.3) @ RX(el)
        sph(m, E, 0.05 * wd, k["skin"])
        frus(m, E, 0.05 * wd, 0.038 * wd, 0.26, k["skin"])
        Hd = E @ T(0, 0, -0.27)
        sph(m, Hd, (0.042, 0.03, 0.055), k.get("glove", k["skin"]), (0, 0, -0.03))
        if remote and side > 0: cuboid(m, Hd, (0.05, 0.05, 0.17), (20, 20, 24), (0, 0.03, -0.06))
        if prop is not None and side > 0: prop(m, Hd)
    # neck + head
    Nk = Pv @ T(0, 0, 0.64) @ RX(P["head"] * 0.5)
    frus(m, Nk, 0.058, 0.052, 0.1, k["skin"], (0, 0, 0.1))
    Hh = Nk @ T(0, 0, 0.12) @ RX(P["head"] * 0.5)
    if k.get("helmet"):
        sph(m, Hh, (0.135, 0.15, 0.14), k["helmet"], (0, -0.005, 0.12))
        Sx = Hh @ T(0, -0.005, 0.12) @ np.diag([0.019, 0.1535, 0.1432, 1]).astype(np.float32)
        add_batch(m, UH @ Sx[:3, :3].T + Sx[:3, 3], UH @ Hh[:3, :3].T, k["stripe"])                  # stripe hugs the shell
        for zz in (0.06, 0.1, 0.14): cuboid(m, Hh, (0.21, 0.012, 0.012), (200, 200, 210), (0, 0.158, zz))
        for xx in (-0.1, 0.1): cuboid(m, Hh, (0.012, 0.06, 0.1), (200, 200, 210), (xx, 0.13, 0.1))
        cuboid(m, Hh, (0.01, 0.012, 0.1), (200, 200, 210), (0, 0.158, 0.1))
        sph(m, Hh, (0.07, 0.03, 0.06), k["skin"], (0, 0.115, 0.1))
        if k.get("beard"):
            sph(m, Hh, (0.12, 0.08, 0.17), k["beard"], (0, 0.15, -0.06)); sph(m, Hh, (0.07, 0.05, 0.1), k["beard"], (0, 0.19, -0.2))
        if kind in ("lineman", "tackle", "red") and pose.startswith("stance") or kind == "lineman":
            sph(m, Hh, (0.022, 0.008, 0.022), (60, 220, 90), (0, -0.152, 0.17), EMIT)          # green dot
    else:
        sph(m, Hh, (0.095, 0.105, 0.118), k["skin"], (0, 0, 0.1))
        sph(m, Hh, (0.022, 0.03, 0.03), k["skin"], (0, 0.1, 0.08))                           # nose
        for sx in (-0.095, 0.095): sph(m, Hh, (0.015, 0.025, 0.03), k["skin"], (sx, 0, 0.1))   # ears
        if k.get("fanface"):
            for sx in (-0.038, 0.038):
                sph(m, Hh, (0.025, 0.01, 0.022), (255, 255, 255), (sx, 0.095, 0.13), EMIT); sph(m, Hh, (0.011, 0.006, 0.011), (10, 10, 10), (sx, 0.103, 0.13), EMIT)
            sph(m, Hh, (0.04, 0.012, 0.028), (90, 20, 24), (0, 0.093, 0.04), EMIT)
        else:
            for sx in (-0.035, 0.035): sph(m, Hh, (0.011, 0.006, 0.011), (20, 20, 20), (sx, 0.1, 0.12), EMIT)
            cuboid(m, Hh, (0.05, 0.006, 0.008), (130, 70, 60), (0, 0.103, 0.05))
            if k.get("angry"):
                for sx in (-1, 1): cuboid(m, Hh @ RY(sx * 0.5), (0.05, 0.008, 0.012), (40, 20, 20), (sx * 0.04, 0.104, 0.155))
        if k.get("beard2"):
            bl = BEARD_LEN
            sph(m, Hh, (0.1, 0.075, 0.06 + 0.1 * bl), k["beard2"], (0, 0.07, -0.02 - 0.08 * bl)); sph(m, Hh, (0.06, 0.05, 0.05 + 0.12 * bl), k["beard2"], (0, 0.09, -0.08 - 0.16 * bl))
        if k.get("santa"):
            sph(m, Hh, (0.105, 0.08, 0.13), (245, 245, 245), (0, 0.07, 0.0)); sph(m, Hh, (0.06, 0.05, 0.08), (245, 245, 245), (0, 0.1, -0.1))
            frus(m, Hh @ T(0, 0, 0.17) @ RX(-0.5), 0.1, 0.01, 0.24, (200, 20, 30), (0, 0, 0.12)); sph(m, Hh @ T(0, 0, 0.17) @ RX(-0.5), 0.035, (250, 250, 250), (0, 0, 0.25))
            frus(m, Hh, 0.108, 0.108, 0.035, (250, 250, 250), (0, 0, 0.17))
        if k.get("cap"):
            sph(m, Hh, (0.1, 0.11, 0.06), k["cap"], (0, -0.005, 0.18)); cuboid(m, Hh, (0.16, 0.1, 0.012), k["cap"], (0, 0.12, 0.175))
        if k.get("headset"):
            for sx in (-0.1, 0.1): sph(m, Hh, (0.02, 0.035, 0.035), (20, 20, 22), (sx, 0, 0.1))
            cuboid(m, Hh, (0.02, 0.06, 0.012), (20, 20, 22), (0.08, 0.07, 0.04))
        if k.get("hair"):
            sph(m, Hh, (0.105, 0.115, 0.1), k["hair"], (0, -0.015, 0.16)); frus(m, Hh, 0.1, 0.09, 0.3, k["hair"], (0, -0.05, 0.12), ry=0.6)

# ---------------- field paint texture ----------------
PX = 40                                   # px per yard
FX0, FX1, FY0, FY1 = -30.0, 30.0, -12.0, 112.0
def build_paint():
    Wp, Hp = int((FX1 - FX0) * PX), int((FY1 - FY0) * PX)
    im = Image.new("RGB", (Wp, Hp), (0, 0, 0)); d = ImageDraw.Draw(im)
    def X(x): return (x - FX0) * PX
    def Y(y): return (FY1 - y) * PX            # texture row 0 = far end
    W_ = (255, 0, 0)
    for yd in range(0, 101, 5): d.rectangle([X(-26.67), Y(yd) - 2, X(26.67), Y(yd) + 2], fill=W_)
    for yd in range(1, 100):
        if yd % 5:
            for hx in (-3.1, 3.1): d.rectangle([X(hx - 0.33), Y(yd) - 1, X(hx + 0.33), Y(yd) + 1], fill=W_)
            for sx in (-26.0, 26.0): d.rectangle([X(sx - 0.33), Y(yd) - 1, X(sx + 0.33), Y(yd) + 1], fill=W_)
    for sx in (-1, 1): d.rectangle([X(sx * 26.67 - 0.33), Y(110), X(sx * 26.67 + 0.33), Y(-10)], fill=W_)
    for ey in (-10, 110): d.rectangle([X(-26.67), Y(ey) - 7, X(26.67), Y(ey) + 7], fill=W_)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(2.0 * PX * 1.3))
    for yd in range(10, 100, 10):
        n = str(50 - abs(50 - yd))
        for sx, rot in ((-1, -90), (1, 90)):
            t_ = Image.new("L", (int(4 * PX), int(2.6 * PX)), 0); td = ImageDraw.Draw(t_)
            td.text((t_.width // 2, t_.height // 2), n[0] + "  " + n[1], font=f, fill=255, anchor="mm")
            t_ = t_.rotate(rot, expand=True)
            cx, cy = X(sx * 16.7), Y(yd)
            im.paste(Image.merge("RGB", (t_, Image.new("L", t_.size, 0), Image.new("L", t_.size, 0))), (int(cx - t_.width / 2), int(cy - t_.height / 2)), t_)
    fz = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(7 * PX))
    for ey, rot in ((-5, 0), (105, 180)):
        t_ = Image.new("L", (int(40 * PX), int(8 * PX)), 0); td = ImageDraw.Draw(t_)
        td.text((t_.width // 2, t_.height // 2), "GOD", font=fz, fill=255, anchor="mm")
        t_ = t_.rotate(rot, expand=True)
        im.paste(Image.merge("RGB", (Image.new("L", t_.size, 0), t_, Image.new("L", t_.size, 0))), (int(X(0) - t_.width / 2), int(Y(ey) - t_.height / 2)), t_)
    return np.asarray(im)

# ---------------- stadium ----------------
def build_stadium():
    m = Mesh(); rnd = random.Random(7)
    shirts = [(196, 40, 44), (230, 230, 230), (40, 70, 170), (200, 40, 44), (230, 180, 50), (60, 60, 70), (196, 40, 44), (240, 240, 240)]
    skins = [(214, 164, 120), (150, 100, 70), (190, 140, 100), (110, 72, 50)]
    def tier(axis, sgn, inner, rows, z0, rise, depth, span0, span1, density=0.9, rail=None):
        # bowl surface + people. axis 'x': stands along a sideline (x = sgn*(inner..)), 'y': end zone
        step = depth / rows
        for r in range(rows):
            d0, d1 = inner + r * step, inner + (r + 1) * step; zz = z0 + r * rise
            for s in np.arange(span0, span1, 8.0):
                s1 = min(span1, s + 8.0)
                if axis == "x":
                    m.quad([(sgn * d0, s, zz), (sgn * d0, s1, zz), (sgn * d1, s1, zz), (sgn * d1, s, zz)], (40, 42, 58), (0, 0, 1))
                    m.quad([(sgn * d1, s, zz), (sgn * d1, s1, zz), (sgn * d1, s1, zz + rise), (sgn * d1, s, zz + rise)], (52, 54, 74), (-sgn, 0, 0))
                else:
                    m.quad([(s, sgn * d0, zz), (s1, sgn * d0, zz), (s1, sgn * d1, zz), (s, sgn * d1, zz)], (40, 42, 58), (0, 0, 1))
                    m.quad([(s, sgn * d1, zz), (s1, sgn * d1, zz), (s1, sgn * d1, zz + rise), (s, sgn * d1, zz + rise)], (52, 54, 74), (0, -sgn, 0))
            for s in np.arange(span0, span1, 0.62):
                if rnd.random() > density: continue
                dd = d0 + step * 0.45; h = 0.36 + rnd.uniform(-0.04, 0.05); up = 1 if rnd.random() < 0.06 else 0
                px_, py_ = (sgn * dd, s) if axis == "x" else (s, sgn * dd)
                M = T(px_, py_, zz)
                cuboid(m, M, (0.42, 0.42, h + 0.15 * up), rnd.choice(shirts), (0, 0, h / 2))
                cuboid(m, M, (0.22, 0.22, 0.22), rnd.choice(skins), (0, 0, h + 0.13 + 0.15 * up))
    for sgn in (-1, 1):
        tier("x", sgn, 38.5, 16, 1.4, 0.75, 22, -22, 132)
        tier("x", sgn, 64, 11, 17.5, 0.95, 16, -18, 128, 0.85)
        for y in range(-22, 132, 10):
            m.quad([(sgn * 37.2, y, 0), (sgn * 37.2, y + 10, 0), (sgn * 37.2, y + 10, 1.4), (sgn * 37.2, y, 1.4)], (30, 40, 96), (-sgn, 0, 0))
            m.quad([(sgn * 63.5, y, 15.5), (sgn * 63.5, y + 10, 15.5), (sgn * 63.5, y + 10, 17.4), (sgn * 63.5, y, 17.4)],
                   (230, 40, 50) if (y // 10) % 2 else (40, 120, 240), (-sgn, 0, 0), EMIT)                  # LED ribbon
    for e, y0 in ((-1, -13), (1, 113)):
        for x in range(-40, 40, 10):
            m.quad([(x, y0, 0), (x + 10, y0, 0), (x + 10, y0, 1.4), (x, y0, 1.4)], (30, 40, 96), (0, -e, 0))
    tierE = lambda e, y0: None
    for e, y0 in ((-1, 13.5), (1, 113.5)):
        pass
    # end stands (simple tiers with people)
    def endtier(e, ybase):
        rows = 14; step = 1.5
        for r in range(rows):
            y0 = ybase + e * r * step; y1 = y0 + e * step; zz = 1.4 + r * 0.8
            for x in range(-44, 44, 8):
                m.quad([(x, y0, zz), (x + 8, y0, zz), (x + 8, y1, zz), (x, y1, zz)], (40, 42, 58), (0, 0, 1))
                m.quad([(x, y1, zz), (x + 8, y1, zz), (x + 8, y1, zz + 0.8), (x, y1, zz + 0.8)], (52, 54, 74), (0, -e, 0))
            for x in np.arange(-44, 44, 0.62):
                if rnd.random() > 0.88: continue
                M = T(x, y0 + e * step * 0.45, zz); h = 0.38
                cuboid(m, M, (0.42, 0.42, h), rnd.choice(shirts), (0, 0, h / 2)); cuboid(m, M, (0.22, 0.22, 0.22), rnd.choice(skins), (0, 0, h + 0.13))
    endtier(-1, -14); endtier(1, 114)
    # light rigs
    for (tx, ty) in ((-56, -6), (56, -6), (-56, 106), (56, 106)):
        cuboid(m, T(tx, ty, 0), (1.0, 1.0, 44), (70, 74, 90), (0, 0, 22))
        nx = -np.sign(tx)
        for i in range(6):
            for j in range(3):
                yy = ty - 6 + i * 2.2; zz = 42 + j * 2.0
                m.quad([(tx + nx * 0.6, yy, zz), (tx + nx * 0.6, yy + 1.8, zz), (tx + nx * 0.6, yy + 1.8, zz + 1.6), (tx + nx * 0.6, yy, zz + 1.6)],
                       (255, 250, 228), (nx, 0, 0), EMIT | NOCULL | NOFOG)
    # jumbotron behind the far end zone
    cuboid(m, T(0, 121, 0), (1.2, 1.2, 22), (60, 62, 76), (0, 0, 11))
    cuboid(m, T(0, 121, 22), (34, 1.4, 13), (24, 24, 30), (0, 0, 6.5))
    m.quad([(-16, 120.25, 22.6), (16, 120.25, 22.6), (16, 120.25, 34.4), (-16, 120.25, 34.4)], (255, 255, 255), (0, -1, 0), EMIT | 16 | NOFOG)
    return m

def jumbo_texture(lines_=("HOME 14   AWAY 10", "3RD & 4")):
    im = Image.new("RGB", (1024, 384), (10, 14, 40)); d = ImageDraw.Draw(im)
    f1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 110); f2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 90)
    d.rectangle([10, 10, 1013, 373], outline=(255, 210, 40), width=10)
    d.text((512, 120), lines_[0], font=f1, fill=(255, 255, 255), anchor="mm"); d.text((512, 270), lines_[1], font=f2, fill=(255, 210, 40), anchor="mm")
    return np.asarray(im)[::-1].copy()


# ---------------- golf ----------------
def club(m, Hd):
    frus(m, Hd, 0.012, 0.008, 1.05, (40, 40, 46), (0, 0, -0.03))
    cuboid(m, Hd, (0.05, 0.12, 0.05), (190, 190, 200), (0, 0.04, -1.08))

def _hemi():
    keep = []
    for i in range(0, len(US), 3):
        tri = US[i:i + 3]
        if (tri[:, 2] >= -1e-4).all(): keep.append(tri)
    return np.concatenate(keep)
UH = _hemi()

def hemi(m, M, r, col, flag=0):
    V = UH * r; N = UH.copy(); R = M[:3, :3]
    add_batch(m, V @ R.T + M[:3, 3], N @ R.T, col, flag)

def disk_ring(m, M, r0, r1, col, z=0.0, n=40, flag=0):
    a = np.linspace(0, 2 * math.pi, n + 1); V = []
    for i in range(n):
        p = [(r0 * math.cos(a[i]), r0 * math.sin(a[i])), (r1 * math.cos(a[i]), r1 * math.sin(a[i])),
             (r1 * math.cos(a[i + 1]), r1 * math.sin(a[i + 1])), (r0 * math.cos(a[i + 1]), r0 * math.sin(a[i + 1]))]
        for j in (0, 1, 2, 0, 2, 3): V.append((p[j][0], p[j][1], z))
    V = np.array(V, np.float32); N = np.tile(np.array([0, 0, -1.0], np.float32), (len(V), 1))
    R = M[:3, :3]; add_batch(m, V @ R.T + M[:3, 3], N @ R.T, col, flag)

_DIMP = None
def golf_ball(m, M, r, dimples=True):
    global _DIMP
    sph(m, M, r, (244, 244, 240))
    if dimples:
        if _DIMP is None:
            g = (1 + 5 ** 0.5) / 2; pts = []
            n = 160
            for i in range(n):
                z = 1 - 2 * (i + 0.5) / n; rr = math.sqrt(1 - z * z); th = 2 * math.pi * i / g
                pts.append((rr * math.cos(th), rr * math.sin(th), z))
            _DIMP = np.array(pts, np.float32)
        for p in _DIMP:
            sph(m, M, (r * 0.075, r * 0.075, r * 0.075), (214, 214, 210), tuple((p * r * 0.975).tolist()))

def ball_half(m, M, r, core_open=0.0):
    """a cut golf ball half: shell + cross-section rings (cover, wound layer, core). cut face points -z in M."""
    hemi(m, M, r, (244, 244, 240))
    disk_ring(m, M, r * 0.9, r, (250, 250, 246), 0.0)
    disk_ring(m, M, r * 0.58, r * 0.9, (196, 176, 150), 0.0)
    for k in range(6): disk_ring(m, M, r * (0.6 + 0.05 * k), r * (0.61 + 0.05 * k), (150, 130, 108), -0.001)
    if core_open <= 0: disk_ring(m, M, 0.0, r * 0.58, (220, 70, 40), 0.0)
    else: disk_ring(m, M, r * 0.52, r * 0.58, (220, 70, 40), 0.0); disk_ring(m, M, 0.0, r * 0.52, (40, 14, 10), 0.002)


# ---------------- football ----------------
FB = (124, 62, 32)
def football(m, M, s=1.0, laces=True):
    S = M @ np.diag([s, s, s, 1]).astype(np.float32)
    sph(m, S, (0.095, 0.155, 0.095), FB)
    if laces:
        cuboid(m, S, (0.012, 0.13, 0.008), (245, 245, 240), (0, 0, 0.096))
        for k in range(8): cuboid(m, S, (0.05, 0.008, 0.01), (245, 245, 240), (0, -0.045 + k * 0.0128, 0.097))

def ball_shell(m, M, s, top):
    S = M @ np.diag([0.095 * s, 0.155 * s, 0.095 * s, 1]).astype(np.float32)
    if not top: S = S @ RX(math.pi)
    V = UH.copy(); N = UH / np.array([0.095, 0.155, 0.095], np.float32); N /= np.linalg.norm(N, axis=1, keepdims=True)
    R = S[:3, :3]; Rn = M[:3, :3] @ (RX(math.pi)[:3, :3] if not top else np.eye(3, dtype=np.float32))
    add_batch(m, V @ R.T + S[:3, 3], N @ Rn.T, FB)

def pod(m, M, s, openf, inner=None):
    ball_shell(m, M, s, False)
    H = M @ T(0, -0.155 * s, 0) @ RX(-openf * 1.95) @ T(0, 0.155 * s, 0)
    ball_shell(m, H, s, True)
    S = H @ np.diag([s, s, s, 1]).astype(np.float32)
    cuboid(m, S, (0.012, 0.13, 0.008), (245, 245, 240), (0, 0, 0.096))
    for k in range(8): cuboid(m, S, (0.05, 0.008, 0.01), (245, 245, 240), (0, -0.045 + k * 0.0128, 0.097))
    if inner: inner(m)
