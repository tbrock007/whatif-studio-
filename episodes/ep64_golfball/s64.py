"""ep64: what's inside a golf ball. 128-bit engine, fast cuts."""
import math, os, sys, random
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px, px16, ps1, r64, r128, world128 as w
from r64 import Cam, T, RX, RY, RZ, cuboid, EMIT, NOCULL, F32, F24, RW, RH, OX, OY, grade, ease
from px import SPANS, LINES, TOTAL, txt, tw, rect, box
r128.install()
render = r128.render
SKY = ((52, 104, 196), (132, 176, 222))

def W(word, after=0.0, dflt=None):
    r = px.wt(word, after); return r[0] if r else dflt
def span(k): return SPANS[k]

def day(on=True):
    if on:
        r64.FOG[:] = (128, 172, 218); r64.draw.__defaults__ = (None, (60.0, 260.0))
    else:
        r64.FOG[:] = (44, 54, 92); r64.draw.__defaults__ = (None, (28, 140))

def course(m, green=False):
    for i in range(-6, 30):
        y0, y1 = i * 6.0, i * 6.0 + 6.0
        c = (52, 116, 48) if i % 2 else (46, 104, 42)
        if green: c = (58, 128, 56) if i % 2 else (52, 118, 50)
        m.quad([(-14, y0, 0), (14, y0, 0), (14, y1, 0), (-14, y1, 0)], c, (0, 0, 1))
        for s in (-1, 1):
            m.quad([(s * 14, y0, 0), (s * 60, y0, 0), (s * 60, y1, 0), (s * 14, y1, 0)][::(1 if s > 0 else -1)], (36, 80, 34), (0, 0, 1))
    rnd = random.Random(3)
    for i in range(26):
        x = rnd.choice((-1, 1)) * rnd.uniform(18, 40); y = rnd.uniform(-20, 170); h = rnd.uniform(5, 9)
        w.frus(m, T(x, y, 0), 0.35, 0.25, 2.2, (96, 70, 48), (0, 0, 2.2))
        w.sph(m, T(x, y, 0), (h * 0.4, h * 0.4, h * 0.55), (40 + rnd.randint(0, 20), 100 + rnd.randint(0, 30), 46), (0, 0, 2.2 + h * 0.5))

# ---------------- scenes ----------------
def sc_hook(t, lt_, u):
    s0, e0 = span("00_hook"); dur = SPANS["01_layers"][0] - s0
    q = min(1.0, lt_ / max(0.3, dur * 0.55)); imp = 0.6
    by = 0.0; bz = 0.05; br = 0.09
    if q > imp:
        f = ease(min(1, (lt_ - dur * 0.55 * imp) / (dur * 0.5))); by = 0.3 + 10.6 * f; bz = 0.05 + 1.3 * math.sin(f * math.pi * 0.6)
    cam = Cam((0.4, 12.0, 1.0), (0.2, 0.0, 0.95), 34)
    day(True)
    def act(m):
        course(m)
        cuboid(m, T(0, 0, 0), (2.2, 2.2, 0.04), (58, 132, 54), (0, 0, 0.02))
        w.person(m, "golfer", -0.65, -0.1, -math.pi / 2, q, "swing", prop=w.club)
        w.golf_ball(m, T(0, by, bz), br, dimples=by > 8)
    img = render(cam, act, world=False, bg=SKY, focus=max(1.0, 12.0 - by) if q > imp else 12.0, dof=0.7)
    day(False)
    return img

def sc_layers(t, lt_, u):
    sep = 0.55 * ease(min(1, lt_ / 0.5)); spin = 0.35 * u
    cam = Cam((3.0, -3.6, 2.0), (0.0, 0.0, 1.2), 34)
    def act(m):
        R = RZ(-0.5 + spin)
        w.ball_half(m, T(0, 0, 1.2) @ R @ T(-sep, 0, 0) @ RY(-math.pi / 2), 1.0)
        w.ball_half(m, T(0, 0, 1.2) @ R @ T(sep, 0, 0) @ RY(math.pi / 2), 1.0)
    img = render(cam, act, world=False, bg=((14, 20, 50), (40, 54, 110)), dof=0.3)
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    R = RZ(-0.5 + spin); M = T(0, 0, 1.2) @ R @ T(-sep, 0, 0) @ RY(-math.pi / 2)
    s0 = span("01_layers")[0]
    labs = (("CORE", "core", (0, 0, 0)), ("WOUND", "wound", (0.74, 0, 0)), ("COVER", "dimpled", (0, 0.95, 0)))
    for lab, word, lp in labs:
        tw_ = W(word, s0, None)
        if tw_ is None or t < tw_: continue
        p = (M @ np.array([lp[0], lp[1], -0.01, 1], np.float32))[:3]
        uu, vv, dp = cam.proj(np.array([p], np.float32))
        x, y = int(uu[0]), int(vv[0]); tx, ty = x + (-300 if lab == "CORE" else 140), y - 160
        d.line([x, y, tx + 80, ty + 40], fill=(255, 255, 255), width=5); d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(255, 214, 20))
        d.rounded_rectangle([tx - 10, ty, tx + int(F32.getlength(lab)) + 30, ty + 64], 10, fill=(8, 10, 20)); d.text((tx + 10, ty + 16), lab, font=F32, fill=(255, 214, 20))
    return np.asarray(im)

def core_open(m, sep, golfer_fn=None):
    for s in (-1, 1):
        w.hemi(m, T(s * sep, 0, 3.0) @ RY(s * math.pi / 2), 3.0, (222, 74, 42))
    if golfer_fn: golfer_fn(m)

def sc_core(t, lt_, u):
    sep = 2.6 * ease(min(1, lt_ / 1.0))
    cam = Cam((0.5 + 1.2 * u, -9.0 + 3.0 * ease(u), 2.4), (0, 0, 1.6), 36)
    def act(m):
        core_open(m, sep)
        cuboid(m, T(0, 0, 0.2), (1.6, 1.6, 0.06), (58, 132, 54), (0, 0, 0))
        w.person(m, "golfer", 0, 0, 0.0, 0, "stand", z0=0.23, prop=w.club)
    return render(cam, act, world=False, bg=((60, 18, 8), (140, 44, 20)), focus=8.0, dof=0.6)

def mad_scene(m, t, speed=1.6):
    cuboid(m, T(0, 0, 0.2), (1.6, 1.6, 0.06), (58, 132, 54), (0, 0, 0))
    q = (t * speed) % 1.0
    w.person(m, "mad", -0.55, 0, -math.pi / 2, q, "swing", z0=0.23, prop=w.club)
    if q < 0.6: w.golf_ball(m, T(0, 0, 0.27), 0.03, dimples=False)
    else:
        f = (q - 0.6) / 0.4; w.golf_ball(m, T(0, 6 * f, 0.27 + 1.2 * f), 0.03, dimples=False)

def sc_mad(t, lt_, u):
    cam = Cam((2.2 - 0.6 * u, -2.4, 1.5), (-0.4, 0.2, 1.2), 38)
    def act(m):
        core_open(m, 2.6); mad_scene(m, t)
    img = render(cam, act, world=False, bg=((60, 18, 8), (140, 44, 20)), focus=3.2, dof=0.6)
    im = Image.fromarray(img); d = ImageDraw.Draw(im, "RGBA")
    uu, vv, dp = cam.proj(np.array([[-0.55, 0, 2.35]], np.float32))
    rnd = random.Random(1)
    for k in range(10):
        p = (t * 1.3 + k / 10) % 1.0; x = uu[0] + rnd.uniform(-40, 40) + 30 * p; y = vv[0] - 260 * p; r = 16 + 40 * p
        d.ellipse([x - r, y - r, x + r, y + r], fill=(240, 240, 240, int(170 * (1 - p))))
    return np.asarray(im)

def xray(t, size):
    cam = Cam((1.8, -2.0, 1.3), (-0.4, 0.3, 1.1), 44)
    img = render(cam, lambda m: mad_scene(m, t, 3.2), W=size, H=size, world=False, bg=(10, 30, 60), dof=0)
    g = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    return cv2.merge([(g * 0.5).astype(np.uint8), (g * 0.85).astype(np.uint8), np.clip(g * 1.2 + 30, 0, 255).astype(np.uint8)])

def sc_flies(t, lt_, u):
    x = 30 * u
    cam = Cam((x - 1.0, -3.4, 21.0), (x + 0.2, 0, 20.4), 30)
    day(True)
    def act(m):
        course(m)
        w.golf_ball(m, T(x, 0, 20.5 + 0.6 * math.sin(u * 2)), 0.42)
    img = render(cam, act, world=False, bg=SKY, focus=3.6, dof=1.2)
    day(False)
    im = Image.fromarray(img); d = ImageDraw.Draw(im, "RGBA")
    for k in range(14):
        yy = RH * (0.25 + 0.5 * random.Random(k).random()); xx = (k * 157 - t * 2600) % (RW + 400) - 200
        d.line([xx, yy, xx + 260, yy], fill=(255, 255, 255, 120), width=4)
    uu, vv, _ = cam.proj(np.array([[x, 0, 20.5 + 0.6 * math.sin(u * 2)]], np.float32))
    S = 330; xr = xray(t, S); mask = Image.new("L", (S, S), 0); ImageDraw.Draw(mask).ellipse([0, 0, S - 1, S - 1], fill=255)
    cx, cy = int(uu[0]) - S // 2, int(vv[0]) - S // 2
    im.paste(Image.fromarray(xr), (cx, cy), mask)
    d.ellipse([cx, cy, cx + S, cy + S], outline=(120, 220, 255, 255), width=8)
    d.rounded_rectangle([cx + S - 80, cy - 30, cx + S + 120, cy + 30], 10, fill=(8, 10, 20, 230)); d.text((cx + S + 20, cy - 14), "X-RAY", font=F24, fill=(120, 220, 255), anchor="ma")
    return np.asarray(im)

def sc_laid(t, lt_, u):
    s0, e0 = span("05_laid"); tl = W("laid", s0, e0 - 0.5)
    roll = ease(min(1, lt_ / 1.2)); by = -3.0 + 3.0 * roll
    rock = 0.0
    if t > s0 + 1.5: rock = 0.14 * math.sin((t - s0 - 1.5) * 2 * math.pi * 2.2)
    cam = Cam((2.2, -5.2, 1.0), (0, 0.3, 1.2), 38)
    day(True)
    def act(m):
        course(m, green=True)
        w.disk_ring(m, T(0, 0, 0.012) @ RX(math.pi), 0.0, 0.07, (12, 12, 14))
        P = T(0, 0, 0) @ RX(rock) @ RY(rock * 0.6)
        w.frus(m, P, 0.012, 0.012, 2.3, (245, 245, 245), (0, 0, 2.3))
        cuboid(m, P, (0.02, 0.6, 0.38), (220, 30, 40), (0, 0.3, 2.1))
        if roll < 1: w.golf_ball(m, T(0, by, 0.045), 0.045)
    img = render(cam, act, world=False, bg=SKY, focus=3.4, dof=0.8)
    day(False)
    return img

SCENES = {"00_hook": sc_hook, "01_layers": sc_layers, "02_core": sc_core, "03_mad": sc_mad, "04_flies": sc_flies, "05_laid": sc_laid}

def hud(k, t, lt_, u):
    if k == "00_hook": return ("1/8" if u > 0.6 else None), ["WHAT'S INSIDE", "A GOLF BALL?"], (1,)
    if k == "01_layers": return None, ["3 LAYERS"], (0,)
    if k == "02_core": return None, ["LAYER 4"], (0,)
    if k == "03_mad":
        n = 4812330 + int(lt_ * 37); return None, ["SWINGS TODAY", f"{n:,}"], (1,)
    if k == "04_flies": return None, ["THAT'S WHY", "IT FLIES"], (1,)
    s0, e0 = span("05_laid"); tl = W("laid", s0, e0 - 0.5)
    return None, (["ACE."] if t > tl else ["HOLE IN ONE"]), (0,)

def frame64(t):
    k = px.which(t); s0 = SPANS[k][0]; lt_ = t - s0
    i = LINES.index(k); nxt = SPANS[LINES[i + 1]][0] if i + 1 < len(LINES) else TOTAL
    u = lt_ / max(0.1, nxt - s0)
    sc = SCENES[k](t, lt_, u)
    slow, head, hl = hud(k, t, lt_, u)
    im = px.bg(); d = ImageDraw.Draw(im); d.fontmode = "1"
    box(d, 3, 54, 176, 225, px.INK, px.GREY)
    px.badge(d, slow); px.header(d, head, hl); px.captions(d, t)
    big = cv2.resize(np.asarray(im), (1080, 1920), interpolation=cv2.INTER_NEAREST).copy()
    s = grade(sc, t)
    if lt_ < 0.07 and i > 0: s = cv2.addWeighted(s, 0.45, np.full_like(s, 255), 0.55, 0)
    big[OY:OY + RH, OX:OX + RW] = s
    return big

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for tt in sys.argv[3].split(","):
        Image.fromarray(frame64(float(tt))).resize((360, 640), Image.LANCZOS).save(f"{out}/s_{float(tt):05.2f}.png")
