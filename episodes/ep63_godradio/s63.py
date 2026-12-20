"""ep63 God radio: scenes on the 64-bit engine.  python s63.py out stills "t1,t2" """
import math, os, sys, random
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px, px16, ps1, r64
from r64 import (render, person, prism, ellip, cuboid, Cam, T, RX, RY, RZ, Mesh, KINDS, EMIT, NOCULL, F32, F24,
                 RW, RH, OX, OY, grade, ease)
from px import SPANS, LINES, TOTAL, txt, tw, rect, box

KINDS["coach"] = dict(skin=(214, 164, 120), shirt=(196, 40, 44), pants=(170, 150, 110), sock=(40, 40, 40), shoe=(30, 30, 30), cap=(196, 40, 44), face="man")
KINDS["lineman"] = dict(KINDS["red"], num="77")
GOLD = (255, 220, 120)

def W(word, after=0.0, dflt=None):
    r = px.wt(word, after); return r[0] if r else dflt

def span(k): return SPANS[k]

_KC0, _FC0 = r64.KC.copy(), r64.FC.copy()
def underwater(on):
    if on:
        r64.FOG[:] = (16, 70, 110); r64.draw.__defaults__ = (None, (3.0, 26.0))
        r64.KC[:] = _KC0 * np.array([0.42, 0.55, 0.62]); r64.FC[:] = _FC0 * np.array([0.5, 0.75, 0.9])
    else:
        r64.FOG[:] = (44, 54, 92); r64.draw.__defaults__ = (None, (28, 140))
        r64.KC[:] = _KC0; r64.FC[:] = _FC0

def add_glow_poly(img, pts, col, strength=0.9, blur=25):
    lay = np.zeros(img.shape, np.float32)
    cv2.fillPoly(lay, [np.int32(pts)], col)
    lay = cv2.GaussianBlur(lay, (0, 0), blur)
    return np.clip(img.astype(np.float32) + lay * strength, 0, 255).astype(np.uint8)

def waves(d, x, y, t, n=3, col=(120, 220, 255), r0=20, sp=140):
    for k in range(n):
        rr = r0 + ((t * sp + k * 45) % 140)
        a = max(0, 255 - int(rr * 1.6))
        d.arc([x - rr, y - rr, x + rr, y + rr], -60, 60, fill=col, width=6)

# ---------------- big helmet ----------------
def helmet(m, M, col=(196, 40, 44), dot=0.0):
    ellip(m, M, (0.95, 1.05, 0.9), col, (0, 0, 0.9), 8, 14)
    for zz in (0.55, 0.78): cuboid(m, M, (1.3, 0.08, 0.07), (170, 170, 180), (0, 0.98, zz))
    for xx in (-0.35, 0.35): cuboid(m, M, (0.07, 0.08, 0.45), (170, 170, 180), (xx, 0.98, 0.66))
    cuboid(m, M, (0.18, 2.1, 0.06), (240, 240, 240), (0, 0, 1.8))
    g = (60, 200, 80) if dot <= 0 else tuple(min(255, int(c * (1 + dot))) for c in (60, 220, 90))
    ellip(m, M, (0.16, 0.05, 0.16), g, (0, -1.04, 1.25), 4, 10, EMIT)
    cuboid(m, M, (0.6, 0.6, 0.12), (40, 40, 48), (0, 0, -0.05))                             # stand top
    prism(m, M, 0.12, 2.4, (60, 60, 70), (0, 0, -1.2), 8)

# ---------------- fish ----------------
def fish(m, x, y, z, yaw, col, ph):
    M = T(x, y, z) @ RZ(yaw) @ np.diag([1.7, 1.7, 1.7, 1]).astype(np.float32)
    ellip(m, M, (0.17, 0.42, 0.24), col, (0, 0, 0), 5, 10)
    tail = M @ T(0, -0.42, 0) @ RZ(0.45 * math.sin(ph))
    cuboid(m, tail, (0.04, 0.3, 0.34), tuple(int(c * 0.8) for c in col), (0, -0.14, 0))
    for sx in (-0.13, 0.13):
        ellip(m, M, (0.04, 0.05, 0.05), (250, 250, 250), (sx, 0.26, 0.07), 3, 6, EMIT)
        ellip(m, M, (0.02, 0.03, 0.03), (10, 10, 10), (sx * 1.12, 0.28, 0.07), 3, 6, EMIT)

# ---------------- scenes ----------------
def sc_hook(t, lt_, u):
    cam = Cam((-14 + 6 * u, 15, 6.5 - 2 * u), (0, 27, 1.0), 42 - 8 * u)
    img = render(cam, ps1.formation, line=False, los=True, flash=8, t=t)
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    uu, vv, dp = cam.proj(np.array([[0, 25.5, 2.05]], np.float32))
    if dp[0] > 0: waves(d, uu[0], vv[0], lt_)
    return np.asarray(im)

def sc_dot(t, lt_, u):
    a = (math.pi - 0.9) * (1 - ease(min(1, u * 1.4)))
    cam = Cam((5.2 * math.sin(a), 5.2 * math.cos(a) * -1, 2.4), (0, 0, 1.0), 40)
    tg = W("green", span("01_dot")[0], span("01_dot")[1] - 1.5)
    pulse = max(0, math.sin((t - tg) * 9)) * 1.2 if t > tg else 0
    img = render(cam, lambda m: helmet(m, T(0, 0, 0), dot=pulse), world=False, bg=(18, 24, 56), dof=0.4)
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    if t > tg:
        uu, vv, dp = cam.proj(np.array([[0, -1.04, 1.25]], np.float32))
        if dp[0] > 0:
            x, y = int(uu[0]), int(vv[0])
            d.line([x + 30, y - 30, x + 170, y - 170], fill=(255, 255, 255), width=6)
            d.rounded_rectangle([x + 110, y - 250, x + 470, y - 170], 10, fill=(8, 10, 20))
            d.text((x + 290, y - 224), "SPEAKER", font=F32, fill=(90, 230, 110), anchor="ma")
    return np.asarray(im)

def sc_cutoff(t, lt_, u):
    s0, e0 = span("02_cutoff"); tf = W("fifteen", s0, e0 - 1.0)
    cam = Cam((-33.5, 22 + 3 * u, 2.6), (-20, 30, 1.2), 46)
    def act(m):
        person(m, "coach", -28.5, 26, -1.2, 0, "reach")
        cuboid(m, T(-28.5, 26, 0), (0.36, 0.06, 0.06), (20, 20, 22), (0, 0, 1.92))
        for i in range(5): person(m, "red", -4 + 2 * i, 29.2, 0, 0, "stance", bend=1.15, z0=-0.32)
        person(m, "red", 0, 25.5, 0, 0, "stand")
    img = render(cam, act, line=False, los=True, flash=6, t=t, focus=6.5)
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    cut = t > tf
    uu, vv, dp = cam.proj(np.array([[-28.5, 26, 2.0], [0, 25.5, 2.0]], np.float32))
    if not cut and (dp > 0).all():
        for k in range(6):
            p = ((lt_ * 0.9 + k / 6) % 1.0)
            x = uu[0] + (uu[1] - uu[0]) * p; y = vv[0] + (vv[1] - vv[0]) * p
            d.arc([x - 26, y - 26, x + 26, y + 26], -50, 50, fill=(120, 220, 255), width=6)
    clock = max(15, int(round(25 - (t - s0) / max(0.5, tf - s0) * 10)))
    d.rounded_rectangle([RW - 300, 30, RW - 30, 160], 12, fill=(6, 8, 14))
    d.text((RW - 165, 42), "PLAY CLOCK", font=F24, fill=(160, 170, 200), anchor="ma")
    d.text((RW - 165, 86), f":{clock:02d}", font=F32, fill=(255, 60, 60) if cut else (255, 214, 20), anchor="ma")
    if cut and t < tf + 2.0:
        x, y = RW // 2, 230
        d.rounded_rectangle([x - 150, y - 50, x + 150, y + 30], 10, fill=(200, 30, 30)); d.text((x, y - 34), "CUT", font=F32, fill=(255, 255, 255), anchor="ma")
    return np.asarray(im)

def lineman_stance(m, x=0.0, y=29.2, yaw=0.0, z0=-0.32):
    person(m, "lineman", x, y, yaw, 0, "stance", bend=1.15, z0=z0)

def sc_freq(t, lt_, u):
    cam = Cam((2.4 - 1.0 * u, 26.2, 1.25), (0, 29.2, 0.85), 40 - 8 * u)
    img = render(cam, lambda m: (lineman_stance(m), [person(m, "red", xo, 29.2, 0, 0, "stance", bend=1.15, z0=-0.32) for xo in (-2, 2, 4)]),
                 line=False, los=True, flash=4, t=t, focus=3.2)
    rnd = random.Random(int(t * 30)); img = img.copy()
    if u > 0.35:
        for _ in range(int(12 * u)):
            y = rnd.randrange(RH - 8); hh = rnd.randrange(2, 7); img[y:y + hh] = np.clip(img[y:y + hh].astype(np.int16) + rnd.randrange(30, 90), 0, 255)
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    d.rounded_rectangle([60, RH - 190, RW - 60, RH - 60], 14, fill=(8, 10, 20))
    for i in range(0, 25):
        x = 90 + i * 35; d.line([x, RH - 120, x, RH - (100 if i % 5 else 140)], fill=(120, 130, 160), width=3)
    d.text((140, RH - 178), "COACH", font=F24, fill=(120, 220, 255)); d.text((RW - 300, RH - 178), "???", font=F24, fill=GOLD)
    nx = 160 + (RW - 420) * ease(min(1, max(0, (u - 0.2) / 0.6)))
    d.rectangle([nx - 3, RH - 186, nx + 3, RH - 64], fill=(255, 60, 60))
    return np.asarray(im)

def beam(img, cam, base, top_h=40, w0=0.35, w1=2.2, col=(255, 220, 140), s=0.85):
    x, y, z = base
    pts3 = np.array([[x - w1, y, top_h], [x + w1, y, top_h], [x + w0, y, z], [x - w0, y, z]], np.float32)
    uu, vv, dp = cam.proj(pts3)
    if (dp <= 0).any(): return img
    return add_glow_poly(img, list(zip(uu, vv)), col, s, 22)

def sc_god(t, lt_, u):
    cam = Cam((1.4, 23.8 + 1.2 * u, 1.5), (0, 29.2, 1.6 + 1.0 * u), 50)
    up = W("god", span("04_god")[0], span("04_god")[0] + 0.3) or 0
    def act(m):
        person(m, "lineman", 0, 29.2, math.pi, 0, "up" if t > up + 0.3 else "stand")
        for xo in (-2, 2): person(m, "red", xo, 29.2, 0, 0, "stance", bend=1.15, z0=-0.32)
    img = render(cam, act, line=False, los=True, flash=2, t=t, dof=0.6)
    img = beam(img, cam, (0, 29.4, 0.0), w0=0.6, w1=3.0, s=0.25 + 0.3 * ease(u))
    return img

def sc_plays(t, lt_, u):
    s0, e0 = span("05_plays")
    t2 = W("tell", s0, s0 + 2.5); th = W("hold", s0, s0 + 5.0); t3 = W("run", s0, s0 + 8.0)
    if th <= t < t3:                                        # holding the left tackle's hand during the anthem
        cam = Cam((0.3, 24.5 - 0.8 * ease((t - th) / 3), 1.5), (0.0, 30.0, 1.15), 30)
        def act(m):
            for i, xo in enumerate((-4.5, -3.0, -1.5, 1.5, 3.0, 4.5)):
                person(m, "red", xo, 30, math.pi, 0, "stand")
            person(m, "lineman", 0.45, 30, math.pi, 0, "stand")
            person(m, "tackle", -0.45, 30, math.pi, 0, "stand")
            prism(m, T(0, 36, 0), 0.06, 9, (200, 200, 210), (0, 0, 4.5), 8)
            cuboid(m, T(0.9, 36, 7.2), (1.8, 0.04, 1.1), (40, 60, 160), (0, 0, 0))
            for k in range(6): cuboid(m, T(0.9, 35.98, 6.7 + 0.18 * k), (1.8, 0.05, 0.09), (200, 40, 44) if k % 2 == 0 else (240, 240, 240), (0, 0, 0))
        img = render(cam, act, line=False, flash=6, t=t, focus=8.0)
        im = Image.fromarray(img); d = ImageDraw.Draw(im)
        uu, vv, dp = cam.proj(np.array([[0.0, 29.85, 0.95]], np.float32))
        if dp[0] > 0:
            x, y = int(uu[0]), int(vv[0]); d.ellipse([x - 34, y - 34, x + 34, y + 34], outline=(255, 214, 20), width=8)
        return np.asarray(im)
    if t < t2:                                              # fart in the huddle
        cam = Cam((5.5, 31.5, 3.2), (0, 29, 1.0), 44)
        def act(m):
            for i in range(8):
                a = 2 * math.pi * i / 8; person(m, "red", 1.25 * math.cos(a), 29 + 1.25 * math.sin(a), a + math.pi / 2 + math.pi / 2, 0, "stand", bend=0.55)
            person(m, "lineman", 1.25, 29, math.pi, 0, "stand", bend=0.55)
        img = render(cam, act, line=False, flash=4, t=t)
        im = Image.fromarray(img); d = ImageDraw.Draw(im, "RGBA")
        uu, vv, dp = cam.proj(np.array([[1.25, 29.35, 1.0]], np.float32))
        rnd = random.Random(2)
        for k in range(26):
            p = (t - s0) * 0.9 + rnd.random()
            r = 18 + 40 * (p % 1.0); x = uu[0] + rnd.uniform(-1, 1) * 130 * (p % 1.0); y = vv[0] - 160 * (p % 1.0) + rnd.uniform(-30, 30)
            d.ellipse([x - r, y - r, x + r, y + r], fill=(120, 200, 60, int(150 * (1 - p % 1.0))))
        return np.asarray(im)
    if t < t3:                                              # whisper to the center
        cam = Cam((-2.6, 26.8, 1.3), (0.4, 29.2, 1.0), 38)
        turn = ease((t - t2) / 1.2)
        def act(m):
            person(m, "red", 0, 29.2, 0, 0, "stance", bend=1.15 - 0.9 * turn, z0=-0.32 * (1 - turn))
            person(m, "lineman", 0.75, 29.0, -0.9, 0, "stand", bend=0.3)
        img = render(cam, act, line=False, los=True, flash=4, t=t, focus=3.4)
        im = Image.fromarray(img); d = ImageDraw.Draw(im)
        uu, vv, dp = cam.proj(np.array([[0.75, 29.0, 1.95]], np.float32))
        d.rounded_rectangle([uu[0] + 20, vv[0] - 40, uu[0] + 300, vv[0] + 30], 12, fill=(250, 250, 250))
        d.text((uu[0] + 160, vv[0] - 18), "psst", font=F32, fill=(20, 20, 20), anchor="ma")
        return np.asarray(im)
    # run it into the ocean
    p = (t - t3) / max(0.5, e0 + 0.6 - t3)
    yy = -2 + 13 * p
    cam = Cam((-3.5, yy - 6, 1.7), (0, yy + 6, 0.8), 50)
    def beach(m):
        m.quad([(-40, -20, 0), (40, -20, 0), (40, 6, 0), (-40, 6, 0)], (132, 110, 76), (0, 0, 1))
        for i in range(10):
            z = 0.02 + 0.01 * math.sin(t * 3 + i); yb = 6 + i * 3
            m.quad([(-40, yb, z), (40, yb, z), (40, yb + 3, z), (-40, yb + 3, z)], (24 + 3 * i, 74 + 3 * i, 120 + 2 * i), (0, 0, 1))
        m.quad([(-40, 5.5, 0.03), (40, 5.5, 0.03), (40, 6.4, 0.03), (-40, 6.4, 0.03)], (245, 245, 240), (0, 0, 1))
        person(m, "lineman", 0, yy, 0, t * 14, "run", z0=-max(0, yy - 6) * 0.25)
    underwater(True); r64.FOG[:] = (110, 96, 160); r64.draw.__defaults__ = (None, (12.0, 60.0))
    img = render(cam, beach, world=False, bg=(110, 96, 160), dof=0.35, focus=6.5)
    underwater(False); return img

def seafloor(m, t):
    m.quad([(-30, -10, 0), (30, -10, 0), (30, 60, 0), (-30, 60, 0)], (120, 116, 92), (0, 0, 1))
    rnd = random.Random(4)
    for i in range(18):
        x = rnd.uniform(-9, 9); y = rnd.uniform(4, 30)
        if abs(x) < 2 and y < 12: continue
        h = rnd.uniform(1.5, 4.5); sway = 0.15 * math.sin(t * 1.3 + i)
        prism(m, T(x, y, 0) @ RY(sway), 0.08, h, (40, 120, 60), (0, 0, h / 2), 6)
    for i in range(10):
        x = rnd.uniform(-8, 8); y = rnd.uniform(3, 20)
        ellip(m, T(x, y, 0), (rnd.uniform(0.3, 0.8), rnd.uniform(0.3, 0.7), rnd.uniform(0.15, 0.4)), (110, 104, 96), (0, 0, 0.1), 4, 8)

def water_post(img, t, cam):
    h, w = img.shape[:2]
    lay = np.zeros(img.shape, np.float32)
    for k in range(5):
        x = (k * 260 + t * 30) % (w + 400) - 200
        cv2.fillPoly(lay, [np.int32([[x, 0], [x + 120, 0], [x + 380, h], [x + 200, h]])], (90, 160, 200))
    lay = cv2.GaussianBlur(lay, (0, 0), 30)
    out = np.clip(img.astype(np.float32) * np.array([0.8, 0.95, 1.08]) + lay * 0.25, 0, 255).astype(np.uint8)
    d = ImageDraw.Draw(im := Image.fromarray(out), "RGBA")
    rnd = random.Random(9)
    for k in range(30):
        x0 = rnd.uniform(0, w); sp = rnd.uniform(60, 160); ph = rnd.random()
        y = h - ((t * sp + ph * h) % (h + 50)); x = x0 + 10 * math.sin(t * 2 + k); r = rnd.uniform(4, 11)
        d.ellipse([x - r, y - r, x + r, y + r], outline=(220, 240, 255, 180), width=2)
    return np.asarray(im)

def sea_scene(t, cam, extra_act=None, god=0.0, dof=0.5, focus=None):
    underwater(True)
    def act(m):
        seafloor(m, t)
        person(m, "lineman", 0, 8, 0, 0, "stance_hold")
        person(m, "tackle", -1.5, 8, 0, 0, "stance_holdR")
        if extra_act: extra_act(m)
    img = render(cam, act, world=False, bg=(10, 50, 90), dof=dof, focus=focus)
    underwater(False)
    if god > 0:
        img = beam(img, cam, (0, 8, 0.0), top_h=30, w0=0.5, w1=3.5, col=(200, 230, 200), s=0.22 * god)
    return water_post(img, t, cam)

def sc_ocean(t, lt_, u):
    a = -0.8 + 1.0 * u
    cam = Cam((-0.75 + 4.8 * math.sin(a), 8 - 4.8 * math.cos(a), 1.6), (-0.75, 8, 0.7), 44)
    return sea_scene(t, cam, focus=4.6)

def sc_hike(t, lt_, u):
    cam = Cam((-1.6, 2.4 - 1.0 * u, 3.4 + 1.0 * u), (-0.75, 8, 2.6), 50)
    img = sea_scene(t, cam, god=1.0, focus=6.5)
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    yrs = 1 + int(ease(min(1, u * 1.2)) * 10)
    d.rounded_rectangle([RW - 420, 30, RW - 30, 170], 12, fill=(6, 8, 14))
    d.text((RW - 225, 44), "SNAP COUNT", font=F24, fill=(160, 170, 200), anchor="ma")
    d.text((RW - 225, 90), f"YEAR {yrs}", font=F32, fill=GOLD, anchor="ma")
    return np.asarray(im)

FORMATION = [(-2.1, 10.3, 0.55), (-0.7, 10.3, 0.55), (0.7, 10.3, 0.55), (2.1, 10.3, 0.55),
             (-2.8, 12.8, 1.0), (0, 13.0, 1.0), (2.8, 12.8, 1.0), (-5.0, 14.8, 1.4), (5.0, 14.8, 1.4), (-1.8, 17, 1.7), (1.8, 17, 1.7)]
FCOL = [(255, 140, 40), (255, 200, 40), (60, 140, 230), (230, 80, 80), (255, 140, 40), (250, 230, 90), (90, 200, 220), (255, 160, 60), (200, 90, 200), (255, 200, 40), (60, 140, 230)]

def sc_fish(t, lt_, u):
    a = 0.55 - 0.35 * u
    cam = Cam((5.5 * math.sin(a), 8 - 5.5 * math.cos(a), 2.0 + 0.6 * u), (0, 11, 0.8), 46)
    def act(m):
        for i, ((fx, fy, fz), col) in enumerate(zip(FORMATION, FCOL)):
            arrive = 0.08 * i; p = ease(min(1, max(0, (lt_ - arrive) / 1.3)))
            sx = fx + (1 - p) * (12 if i % 2 else -12); sy = fy + (1 - p) * 6
            fish(m, sx, sy, fz + 0.06 * math.sin(t * 2 + i), math.pi + (1 - p) * (0.8 if i % 2 else -0.8), col, t * 9 + i)
    return sea_scene(t, cam, act, god=0.5, focus=5.0)

def fish_helmet(m, x, y, z, yaw, col, ph):
    fish(m, x, y, z, yaw, col, ph)
    M = T(x, y, z) @ RZ(yaw) @ np.diag([1.7, 1.7, 1.7, 1]).astype(np.float32)
    ellip(m, M, (0.2, 0.22, 0.2), (190, 30, 36), (0, 0.18, 0.12))
    for zz in (0.02, 0.08): cuboid(m, M, (0.3, 0.02, 0.02), (200, 200, 210), (0, 0.42, zz))
    ellip(m, M, (0.04, 0.012, 0.04), (60, 220, 90), (0, -0.03, 0.3), 3, 6, EMIT)

def sc_land(t, lt_, u):
    s0, e0 = span("09_land"); tg = W("first", s0, e0 - 1.5)
    if t < tg:                                               # close-up: the fish in a helmet, god light on it
        cam = Cam((1.9 - 0.3 * u, 8.6, 0.95), (-0.7, 10.3, 0.65), 34)
        def act(m):
            for i, ((fx, fy, fz), col) in enumerate(zip(FORMATION, FCOL)):
                if i == 1: fish_helmet(m, fx, fy, fz + 0.05 * math.sin(t * 2), math.pi, col, t * 9)
                else: fish(m, fx, fy, fz + 0.06 * math.sin(t * 2 + i), math.pi, col, t * 9 + i)
        img = sea_scene(t, cam, act, god=0.6, focus=4.3)
        return img
    # run it onto land: fish flopping into the end zone
    p = (t - tg) / max(0.6, TOTAL - tg)
    cam = Cam((-7 + 2 * p, 3.5, 4.2), (0, -5.5, 0.3), 44)
    def act(m):
        for i, col in enumerate(FCOL):
            fx = -3.5 + 0.7 * i; fy = -3.0 - 4.0 * ease(min(1, p * 1.6)) - 0.4 * (i % 3)
            hop = abs(math.sin(t * 7 + i * 1.3)) * 0.45
            M = T(fx, fy, 0.18 + hop) @ RY(math.sin(t * 9 + i) * 0.9)
            ellip(m, M, (0.29, 0.71, 0.4), col, (0, 0, 0))
            if i == 1: ellip(m, M, (0.34, 0.37, 0.34), (190, 30, 36), (0, 0.3, 0.2))
    return render(cam, act, line=False, flash=30, t=t, focus=5.5)

SCENES = {"00_hook": sc_hook, "01_dot": sc_dot, "02_cutoff": sc_cutoff, "03_freq": sc_freq, "04_god": sc_god,
          "05_plays": sc_plays, "06_ocean": sc_ocean, "07_hike": sc_hike, "08_fish": sc_fish, "09_land": sc_land}

def hud(k, t, lt_, u):
    live = k in ("00_hook", "02_cutoff", "03_freq", "04_god")
    H = {"00_hook": (["HOW DO HELMET", "RADIOS WORK?"], (1,)), "01_dot": (["GREEN DOT", "= SPEAKER"], (0,)),
         "02_cutoff": (["CUTS OFF", "AT :15"], (1,)), "03_freq": (["UNKNOWN", "FREQUENCY"], (1,)),
         "04_god": (["NEW OFFENSIVE", "COORDINATOR"], (0, 1)), "06_ocean": (["STILL IN", "HIS STANCE"], (1,)),
         "07_hike": (["HIKE ON 2"], (0,)), "08_fish": (["FISH:", "4-3 DEFENSE"], (1,)), "09_land": (["NEW OFFENSIVE", "COORDINATOR"], (0, 1))}
    if k == "09_land":
        s0, e0 = span("09_land"); tg = W("first", s0, e0 - 1.5)
        return None, (["FISH OFFENSE", "PLAY 1"] if t > tg else ["NEW OFFENSIVE", "COORDINATOR"]), (1,) if t > tg else (0, 1), None, t > tg
    if k == "05_plays":
        s0 = span("05_plays")[0]; t2 = W("tell", s0, s0 + 2.5); th = W("hold", s0, s0 + 5.0); t3 = W("run", s0, s0 + 8.0)
        n = 1 if t < t2 else 2 if t < th else 3 if t < t3 else 4
        return None, [f"PLAY {n}"], (0,), None, n < 4
    hd, hl = H[k]
    return None, hd, hl, None, live

def frame63(t):
    k = px.which(t); s0 = SPANS[k][0]; lt_ = t - s0
    i = LINES.index(k); nxt = SPANS[LINES[i + 1]][0] if i + 1 < len(LINES) else TOTAL
    u = lt_ / max(0.1, nxt - s0)
    sc = SCENES[k](t, lt_, u)
    slow, head, hl, g, live = hud(k, t, lt_, u)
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
    ovb = cv2.resize(np.asarray(ov), (1080, 1920), interpolation=cv2.INTER_NEAREST)
    al = ovb[..., 3:4].astype(np.float32) / 255
    return (big * (1 - al) + ovb[..., :3] * al).astype(np.uint8)

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for tt in sys.argv[3].split(","):
        Image.fromarray(frame63(float(tt))).resize((360, 640), Image.LANCZOS).save(f"{out}/s_{float(tt):05.2f}.png")
