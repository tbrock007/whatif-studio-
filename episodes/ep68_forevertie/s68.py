"""ep68: the tie that never ended + the booth. 128-bit engine, chunky HUD frame."""
import math, os, sys, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px, px16, ps1, r64, r128, world128 as w
from r64 import Cam, T, RX, RY, RZ, cuboid, EMIT, NOCULL, F32, F24, RW, RH, OX, OY, grade, ease
from px import SPANS, LINES, TOTAL, box
r128.install()
render = r128.render
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def W(word, after=0.0, dflt=None):
    r = px.wt(word, after); return r[0] if r else dflt
def span(k): return SPANS[k]
def nxt(k):
    i = LINES.index(k); return SPANS[LINES[i + 1]][0] if i + 1 < len(LINES) else TOTAL

_JT = [None]
def jumbo(l1, l2):
    if _JT[0] == (l1, l2): return
    im = Image.new("RGB", (1024, 384), (10, 12, 30)); d = ImageDraw.Draw(im)
    d.rectangle([10, 10, 1013, 373], outline=(255, 210, 40), width=10)
    f1 = ImageFont.truetype(FB, 120); f2 = ImageFont.truetype(FB, 64)
    d.text((512, 140), l1, font=f1, fill=(255, 255, 255), anchor="mm"); d.text((512, 290), l2, font=f2, fill=(255, 210, 40), anchor="mm")
    r128.SCR.write(np.asarray(im)[::-1].copy().tobytes()); r128.SCR.build_mipmaps(); _JT[0] = (l1, l2)

def lines_of_scrimmage(m, ph=0.0, old=False, snap=0.0, los=40.0):
    po, bo = ("pit_old", "bal_old") if old else ("pit", "bal")
    for i in range(5): w.person(m, po, -2 + i, los - 0.8 - snap * 0.6, 0, ph, "stance" if snap < 0.1 else "run")
    w.person(m, po, 0, los - 4.2 - snap * 2, 0, ph, "stand" if snap < 0.1 else "run")
    for i in range(4): w.person(m, bo, -1.5 + i, los + 0.8 + snap * 0.4, math.pi, ph, "stance" if snap < 0.1 else "run")
    for (x, y) in ((-5, los + 5), (5, los + 5.5), (0, los + 7)): w.person(m, bo, x, y, math.pi, ph, "stand" if snap < 0.1 else "run")

def sc_tie(t, lt_, u):
    jumbo("PIT 13  BAL 13", "FINAL / OT")
    cam = Cam((-9 + 3 * u, 30, 5.5 - 1.2 * u), (0, 41, 1.2), 46)
    return render(cam, lambda m: lines_of_scrimmage(m), line=False, los=True, flash=10, t=t, focus=14, dof=0.5)

def sc_still(t, lt_, u):
    n = 1 + int(lt_ * 900 + lt_ ** 2 * 3000)
    jumbo("PIT 13  BAL 13", f"OT PLAY {n:,}")
    cyc = (lt_ * 1.1) % 1.0; snap = max(0, (cyc - 0.25) / 0.75)
    cam = Cam((7, 32 + 2 * u, 3.2), (0, 40.5, 1.1), 44)
    return render(cam, lambda m: lines_of_scrimmage(m, t * 12, snap=snap), line=False, los=True, flash=8, t=t, focus=11, dof=0.5)

def arch(m, M):
    for s in (-1, 1): w.frus(m, M @ T(s * 1.1, 0, 0), 0.06, 0.06, 2.6, (240, 240, 240), (0, 0, 2.6))
    for k in range(12):
        a = math.pi * k / 11; w.sph(m, M, 0.12, (240, 180, 200) if k % 2 else (250, 250, 250), (1.1 * math.cos(a), 0, 2.6 + 0.7 * math.sin(a)))

def sc_2041(t, lt_, u):
    s0, e0 = span("02_2041"); tm = W("married", s0, e0 - 1.2)
    jumbo("PIT 13  BAL 13", "2041  OT PLAY 4,812,003")
    if t < tm:
        cam = Cam((1.2, 38.3, 1.15), (-0.3, 40.9, 0.85), 34)
        return render(cam, lambda m: lines_of_scrimmage(m, old=True), line=False, los=True, flash=6, t=t, focus=2.6, dof=0.7)
    cam = Cam((0.6, 45.0, 1.7), (0, 50, 1.6), 40)
    def act(m):
        arch(m, T(0, 51.2, 0))
        w.person(m, "ref", -0.45, 50.4, math.pi + 0.5, 0, "inch")
        w.person(m, "ref", 0.45, 50.4, math.pi - 0.5, 0, "inch")
        for i, x in enumerate((-3, -2.2, 2.2, 3)): w.person(m, "pit_old" if x < 0 else "bal_old", x, 49.5, math.pi, 0, "stand")
    img = render(cam, act, line=False, flash=20, t=t, focus=5.0, dof=0.6)
    im = Image.fromarray(img); d = ImageDraw.Draw(im, "RGBA"); rnd = random.Random(int(t * 10))
    for k in range(40):
        x = rnd.randrange(RW); y = (rnd.randrange(RH) + int(t * 300)) % RH; d.rectangle([x, y, x + 10, y + 6], fill=random.Random(k).choice([(255, 180, 200, 220), (255, 255, 255, 220), (255, 214, 20, 220)]))
    return np.asarray(im)

BX, BY, BZ = -44.0, 40.0, 19.0          # booth position (high, west sideline, facing +x to the field)
def booth(m, announcer=True, whale=False, wt=0.0):
    M = T(BX, BY, BZ)
    cuboid(m, M, (4.0, 6.0, 0.12), (60, 56, 52), (0, 0, 0))                               # floor
    cuboid(m, M, (0.12, 6.0, 3.0), (96, 100, 120), (-2.0, 0, 1.5))                          # back wall
    cuboid(m, M, (4.0, 0.12, 3.0), (104, 108, 128), (0, 3.0, 1.5)); cuboid(m, M, (4.0, 0.12, 3.0), (104, 108, 128), (0, -3.0, 1.5))
    cuboid(m, M, (0.12, 6.0, 0.9), (52, 54, 70), (2.0, 0, 0.45)); cuboid(m, M, (0.12, 6.0, 0.6), (52, 54, 70), (2.0, 0, 2.7))
    cuboid(m, M, (4.0, 6.0, 0.12), (40, 40, 50), (0, 0, 3.0))
    for yy in (-1.8, 0, 1.8): cuboid(m, M, (1.2, 0.5, 0.04), (255, 244, 220), (0, yy, 2.93), EMIT)
    cuboid(m, M, (1.0, 5.0, 0.08), (90, 70, 50), (1.4, 0, 0.95))                           # desk
    for yy in (-1.2, 1.2): cuboid(m, M, (0.06, 0.5, 0.35), (20, 20, 24), (1.5, yy, 1.2)); cuboid(m, M, (0.04, 0.46, 0.3), (120, 180, 230), (1.47, yy, 1.2), EMIT)
    if announcer: w.person(m, "announcer", BX + 0.6, BY - 1.2, -math.pi / 2, 0, "reach", z0=BZ - 0.5 + 0.05)
    else: cuboid(m, M, (0.6, 0.6, 0.5), (30, 30, 36), (0.6, -1.2, 0.25))
    if whale: humpback(m, T(BX + 0.3, BY + 1.3, BZ + 1.0) @ RZ(-math.pi / 2) @ RX(0.15), 0.42, wt, headset=True)

def sc_booth(t, lt_, u):
    jumbo("PIT 13  BAL 13", "2041")
    cam = Cam((BX - 1.6, BY - 2.4 + 0.5 * u, BZ + 2.0), (BX + 3, BY - 0.4, BZ + 0.9), 52)
    return render(cam, lambda m: booth(m), line=False, flash=6, t=t, focus=3.0, dof=0.5)

def squiggles(d, x, y, t, n=6, spread=1.0):
    for k in range(n):
        p = (t * 0.9 + k / n) % 1.0
        xx = x + 520 * p * spread; yy = y - 60 * math.sin(k * 2.1) - 80 * p
        pts = [(xx + i * 9, yy + 22 * math.sin(i * 0.9 + t * 12 + k)) for i in range(16)]
        d.line(pts, fill=[(255, 214, 20), (120, 220, 255), (255, 120, 180)][k % 3], width=6)

def sc_noises(t, lt_, u):
    cam = Cam((BX - 1.2, BY - 2.5, BZ + 1.8), (BX + 0.8, BY - 1.15, BZ + 1.5), 46)
    img = render(cam, lambda m: booth(m), line=False, flash=4, t=t, focus=2.8, dof=0.6)
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    uu, vv, _ = cam.proj(np.array([[BX + 0.75, BY - 1.15, BZ + 1.55]], np.float32))
    squiggles(d, uu[0], vv[0], t)
    return np.asarray(im)

def humpback(m, M, s, t, headset=False):
    S = M @ np.diag([s, s, s, 1]).astype(np.float32)
    w.sph(m, S, (1.2, 4.2, 1.15), (96, 116, 146))
    w.sph(m, S, (1.0, 3.6, 0.7), (190, 196, 206), (0, 0.2, -0.55))
    for sx in (-1, 1):
        w.sph(m, S @ T(sx * 1.1, 1.2, -0.3) @ RY(sx * (0.6 + 0.2 * math.sin(t * 2))), (2.2, 0.5, 0.12), (60, 72, 90), (sx * 1.6, 0, 0))
        w.sph(m, S, (0.12, 0.1, 0.12), (12, 12, 14), (sx * 0.95, 3.2, 0.2), EMIT)
    Tl = S @ T(0, -4.0, 0) @ RX(0.25 * math.sin(t * 2.5))
    for sx in (-1, 1): w.sph(m, Tl @ RZ(sx * 0.35), (1.3, 0.4, 0.1), (52, 64, 82), (sx * 1.1, -0.4, 0))
    if headset:
        w.frus(m, S @ T(0, 2.6, 1.0) @ RY(math.pi / 2), 0.08, 0.08, 2.4, (20, 20, 22), (0, 0, 1.2))
        for sx in (-1.2, 1.2): w.sph(m, S, (0.25, 0.35, 0.35), (20, 20, 22), (sx, 2.6, 0.4))
        cuboid(m, S, (0.1, 1.0, 0.1), (20, 20, 22), (-1.1, 3.2, 0.1))

def sc_mating(t, lt_, u):
    s0, e0 = span("05_mating"); tw = W("humpback", s0, s0 + 2.0)
    r64.FOG[:] = (10, 50, 90); r64.draw.__defaults__ = (None, (4.0, 60.0))
    if t < tw:
        cam = Cam((3.0, -5.0, 1.6), (0, 0, 0.9), 44)
        def act(m):
            m.quad([(-40, -40, 0), (40, -40, 0), (40, 80, 0), (-40, 80, 0)], (70, 80, 70), (0, 0, 1))
            w.frus(m, T(0, 0, 0), 0.04, 0.04, 1.2, (60, 60, 66), (0, 0, 1.2)); w.sph(m, T(0, 0, 1.25), 0.18, (230, 200, 40))
        img = render(cam, act, world=False, bg=((4, 20, 40), (20, 70, 110)), focus=5.8, dof=0.5)
        im = Image.fromarray(img); d = ImageDraw.Draw(im)
        d.rounded_rectangle([60, RH - 250, RW - 60, RH - 60], 14, fill=(6, 8, 14))
        pts = [(90 + i * 4, RH - 155 + 60 * math.sin(i * 0.15 + t * 10) * math.sin(i * 0.02)) for i in range(210)]
        d.line(pts, fill=(255, 214, 20), width=5); d.text((100, RH - 240), "HYDROPHONE", font=F24, fill=(120, 220, 255))
        out = np.asarray(im)
    else:
        p = ease(min(1, (t - tw) / 2.0))
        cam = Cam((-6, -14 + 4 * p, 3), (0, 0, 2.2), 46)
        out = render(cam, lambda m: humpback(m, T(0, -4 + 6 * p, 2.4) @ RZ(0.3 * (1 - p)), 1.0, t), world=False, bg=((4, 20, 40), (20, 70, 110)), focus=14, dof=0.4)
        im = Image.fromarray(out); d = ImageDraw.Draw(im)
        for k in range(5):
            r = 80 + ((t * 160 + k * 60) % 320); d.arc([RW * 0.6 - r, RH * 0.4 - r, RW * 0.6 + r, RH * 0.4 + r], -40, 40, fill=(160, 230, 255), width=6)
        out = np.asarray(im)
    r64.FOG[:] = (44, 54, 92); r64.draw.__defaults__ = (None, (28, 140))
    rnd = random.Random(9); out = out.copy()
    for k in range(25):
        x = int(rnd.uniform(0, RW)); y = int(RH - ((t * rnd.uniform(60, 160) + rnd.random() * RH) % (RH + 50)))
        cv2.circle(out, (x, y), int(rnd.uniform(4, 10)), (200, 230, 255), 2)
    return out

def sc_whale(t, lt_, u):
    jumbo("PIT 13  BAL 13", "2041")
    cam = Cam((BX - 1.7, BY - 2.4 + 0.3 * u, BZ + 2.1), (BX + 1.1, BY + 1.1, BZ + 1.3), 60)
    img = render(cam, lambda m: booth(m, True, True, t), line=False, flash=6, t=t, focus=3.6, dof=0.5)
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    uu, vv, _ = cam.proj(np.array([[BX + 1.0, BY + 1.6, BZ + 1.9]], np.float32))
    if int(t * 3) % 2: d.rounded_rectangle([uu[0] - 120, vv[0] - 160, uu[0] + 120, vv[0] - 80], 18, fill=(250, 250, 250)); d.text((uu[0], vv[0] - 138), "great snap", font=F24, fill=(20, 20, 20), anchor="ma")
    return np.asarray(im)

SCENES = {"00_tie": sc_tie, "01_still": sc_still, "02_2041": sc_2041, "03_booth": sc_booth, "04_noises": sc_noises,
          "05_mating": sc_mating, "06_whale": sc_whale}

def hud(k, t, lt_, u):
    H = {"00_tie": (["PIT 13", "BAL 13"], (0, 1), True), "01_still": (["OVERTIME", "NEVER ENDED"], (1,), True),
         "02_2041": (["2041"], (0,), True), "03_booth": (["THE BOOTH"], (0,), True), "04_noises": (["NO WORDS", "SINCE 2029"], (0, 1), True),
         "05_mating": (["MATING CALL", "DETECTED"], (0, 1), False), "06_whale": (["COLOR", "COMMENTARY"], (0, 1), True)}
    hd, hl, live = H[k]; return None, hd, hl, live

def frame68(t):
    k = px.which(t); s0 = SPANS[k][0]; lt_ = t - s0
    i = LINES.index(k); u = lt_ / max(0.1, nxt(k) - s0)
    sc = SCENES[k](t, lt_, u)
    slow, head, hl, live = hud(k, t, lt_, u)
    im = px.bg(); d = ImageDraw.Draw(im); d.fontmode = "1"
    box(d, 3, 54, 176, 225, px.INK, px.GREY)
    px.badge(d, slow); px.header(d, head, hl); px.captions(d, t)
    big = cv2.resize(np.asarray(im), (1080, 1920), interpolation=cv2.INTER_NEAREST).copy()
    s = grade(sc, t)
    if lt_ < 0.06 and i > 0: s = cv2.addWeighted(s, 0.45, np.full_like(s, 255), 0.55, 0)
    big[OY:OY + RH, OX:OX + RW] = s
    if live:
        ov = Image.new("RGBA", (180, 320), (0, 0, 0, 0)); od = ImageDraw.Draw(ov); od.fontmode = "1"
        px.rect(od, 7, 57, 41, 66, (6, 8, 18, 200))
        if int(t * 2) % 2: od.ellipse([9, 59, 13, 63], fill=px.RED)
        px.txt(od, (16, 58), "LIVE", px.WHITE)
        ovb = cv2.resize(np.asarray(ov), (1080, 1920), interpolation=cv2.INTER_NEAREST); al = ovb[..., 3:4].astype(np.float32) / 255
        big = (big * (1 - al) + ovb[..., :3] * al).astype(np.uint8)
    return big

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for tt in sys.argv[3].split(","):
        Image.fromarray(frame68(float(tt))).resize((360, 640), Image.LANCZOS).save(f"{out}/s_{float(tt):05.2f}.png")
