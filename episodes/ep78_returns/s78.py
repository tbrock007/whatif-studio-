"""ep73: Clank League News Tonight, anchor desk format."""
import math, os, sys, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px, px16, ps1, r64, r128, world128 as w
from r64 import Cam, T, RX, RY, RZ, cuboid, EMIT, NOCULL, F32, F24, RW, RH, OX, OY, grade, ease
from px import SPANS, LINES, TOTAL, box
r128.install()
def render(cam, actors=None, **kw):
    kw['dof'] = 0
    a = r128.render(cam, actors, W=RW // 3, H=RH // 3, **kw)
    a = (a // 20) * 20 + 10
    return cv2.resize(a, (RW, RH), interpolation=cv2.INTER_NEAREST)
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def W(word, after=0.0, dflt=None):
    r = px.wt(word, after); return r[0] if r else dflt
def span(k): return SPANS[k]
def nxt(k):
    i = LINES.index(k); return SPANS[LINES[i + 1]][0] if i + 1 < len(LINES) else TOTAL

_JT = [None]
def jumbo(l1, l2, wild=True):
    import time as _t
    if wild and random.random() < 0.12: l1, l2 = random.choice([(l1, l2), ("13 - 13", "AGAIN"), ("WHY", "ARE YOU HERE"), ("NOISE", "METER: YES"), (l1, f"OT PLAY {random.randrange(10**6, 10**7):,}")])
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

def sc_intro(t, lt_, u):
    jumbo("CLANK LEAGUE", "NEWS  /  THIS JUST IN" if (lt_ * 4) % 2 < 1.4 else "", wild=False)
    cam = Cam((0, 66 + 14 * u, 24), (0, 121, 28.5), 50)
    return render(cam, lambda m: lines_of_scrimmage(m), line=False, los=True, flash=0, t=t, focus=30, dof=0)

def sc_tie(t, lt_, u):
    jumbo("PIT 13  BAL 13", "FINAL / OT")
    cam = Cam((-9 + 3 * u, 30, 4.5 - 1.0 * u), (0, 44, 3.2), 54)
    return render(cam, lambda m: (lines_of_scrimmage(m), chaos_field(m, t)), line=False, los=True, flash=10, t=t, focus=14, dof=0.5)

def sc_still(t, lt_, u):
    n = 1 + int(lt_ * 900 + lt_ ** 2 * 3000)
    jumbo("PIT 13  BAL 13", f"OT PLAY {n:,}")
    cyc = (lt_ * 1.1) % 1.0; snap = max(0, (cyc - 0.25) / 0.75)
    cam = Cam((7, 32 + 2 * u, 2.6), (0, 42, 2.6), 54)
    return render(cam, lambda m: (lines_of_scrimmage(m, t * 12, snap=snap), chaos_field(m, t)), line=False, los=True, flash=8, t=t, focus=11, dof=0.5)

def arch(m, M):
    for s in (-1, 1): w.frus(m, M @ T(s * 1.1, 0, 0), 0.06, 0.06, 2.6, (240, 240, 240), (0, 0, 2.6))
    for k in range(12):
        a = math.pi * k / 11; w.sph(m, M, 0.12, (240, 180, 200) if k % 2 else (250, 250, 250), (1.1 * math.cos(a), 0, 2.6 + 0.7 * math.sin(a)))

def sc_2041(t, lt_, u):
    s0, e0 = span("02_2041"); tm = W("married", s0, e0 - 1.2)
    jumbo("PIT 13  BAL 13", "2041  OT PLAY 4,812,003")
    if t < tm:
        cam = Cam((1.2, 38.3, 1.15), (-0.3, 40.9, 0.85), 34)
        return render(cam, lambda m: (lines_of_scrimmage(m, old=True), chaos_field(m, t)), line=False, los=True, flash=6, t=t, focus=2.6, dof=0.7)
    cam = Cam((0.6, 45.0, 1.7), (0, 50, 1.6), 40)
    def act(m):
        arch(m, T(0, 51.2, 0))
        w.person(m, "ref", -0.45, 50.4, math.pi + 0.5, 0, "inch")
        w.person(m, "ref", 0.45, 50.4, math.pi - 0.5, 0, "inch")
        for i, x in enumerate((-3, -2.2, 2.2, 3)): w.person(m, "pit_old" if x < 0 else "bal_old", x, 49.5, math.pi, 0, "stand")
        chaos_field(m, t, los=50)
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
    squiggles(d, uu[0], vv[0], t, n=8, spread=1.2)
    return np.asarray(im)

def humpback(m, M, s, t, headset=False):
    S = M @ np.diag([s, s, s, 1]).astype(np.float32)
    w.sph(m, S, (1.2, 4.2, 1.15), (150, 180, 220))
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


# ---------------- CHAOS LAYER ----------------
def chaos_field(m, t, los=40.0, whale=True):
    for k in range(5):                                                           # fans storming
        x = -26 + ((t * (5 + k % 4) + k * 7.3) % 52); y = los - 14 + (k * 3.7) % 28
        w.person(m, "fan", x, y, -math.pi / 2, t * 14 + k, "run")
    for k in range(1): w.person(m, "sec", -30 + ((t * 7 + k * 6) % 52), los - 10 + k * 5, -math.pi / 2, t * 15 + k, "run")
    for j, (kd, dx) in enumerate((("pit", 0), ("bal", 0.4), ("pit", -0.3), ("bal", 0.2), ("ref", 0), ("fan", 0.3))):
        w.person(m, kd, 3.5 + dx, los + 3 + 0.2 * j, j * 1.3, 0, "huddle" if j < 5 else "up", z0=0.45 * j)   # dogpile
    bx = -6 + 3 * math.sin(t * 0.4)                                             # blimp on fire
    w.sph(m, T(bx, los + 24, 11), (6, 2.2, 2.2), (200, 200, 210))
    cuboid(m, T(bx, los + 24, 8.6), (2, 0.8, 0.5), (60, 60, 70), (0, 0, 0))
    rnd = random.Random(int(t * 12))
    for k in range(9):
        w.sph(m, T(bx - 4 + k * 1.0, los + 24, 12.8 + rnd.uniform(0, 2)), rnd.uniform(0.5, 1.4), rnd.choice([(255, 140, 20), (255, 210, 60), (255, 80, 10)]), flag=EMIT)
    if False: humpback(m, T(16 - (t * 5) % 34, los + 14, 7 + 1.5 * math.sin(t)) @ RZ(math.pi / 2) @ RX(0.2 * math.sin(t * 2)), 0.9, t)
    for b in range(1):                                                           # fireworks
        ph = (t * 0.9 + b * 0.27) % 1.0; cx, cy = -12 + b * 8, los + 26; cz = 9 + b * 1.5
        col = [(255, 60, 60), (80, 255, 120), (255, 214, 20), (120, 180, 255)][b]
        for a in range(10):
            ang = a * math.pi / 5; r = 0.5 + 4 * ph
            w.sph(m, T(cx + r * math.cos(ang), cy, cz + r * math.sin(ang)), 0.5 * (1 - ph) + 0.15, col, flag=EMIT)

ALERTS = ["OT PLAY 4,812,003", "WHALE ON FIELD", "REF PREGNANT", "BLIMP ON FIRE", "FANS ON FIELD: 400", "STILL 13-13",
          "DO NOT LOOK AT THE WHALE", "FLAG ON THE FLAG", "BREAKING: STILL TIED", "SEISMIC ACTIVITY", "OUT OF NACHOS",
          "TOUCHDOWN (NO)", "HE'S DOING THE NOISE AGAIN", "SNAP COUNT: YES", "REF #2 ALSO PREGNANT", "WHALE STATS: 0 TKL",
          "OVERTIME OVERTIME", "PLEASE LEAVE", "KICKOFF IN 2087", "MASCOT MISSING"]
TICK = "  ///  CLANK LEAGUE NEWS  ///  RETURN LINE ENTERS DAY 3  ///  AIR FRYER GUY STILL WAITING  ///  RECEIPTS NOW CONSIDERED MYTH  ///  STORE CREDIT ONLY  ///  2041: STILL TIED  ///  "
FA = ImageFont.truetype(FB, 54); FT = ImageFont.truetype(FB, 46)

_TK = []
def chaos_post(big, t):
    rnd = random.Random(int(t * 30)); H, Wd = big.shape[:2]
    if False:                                                                    # strobe tint
        tint = np.array(rnd.choice([(255, 0, 80), (0, 255, 200), (255, 220, 0), (120, 0, 255)]), np.uint8)
        big = cv2.addWeighted(big, 0.75, np.broadcast_to(tint, big.shape).copy(), 0.25, 0)
    im = Image.fromarray(big); d = ImageDraw.Draw(im)
    for row, (y, sp, c) in enumerate(((1640, 300, (255, 214, 20)),)):   # tickers
        if not _TK: 
            L = int(ImageDraw.Draw(Image.new("RGB", (8, 8))).textlength(TICK, font=FT)); st = Image.new("RGB", (L, 80), (8, 8, 16))
            ImageDraw.Draw(st).text((0, 14), TICK, font=FT, fill=c); _TK.append(np.asarray(st))
        strip = np.roll(_TK[0], -int(t * sp) % _TK[0].shape[1], axis=1); strip = np.tile(strip, (1, 2 + Wd // strip.shape[1], 1))[:, :Wd]
        im.paste(Image.fromarray(strip), (0, y))
    ov = Image.new("RGBA", (Wd, H), (0, 0, 0, 0))
    for k in range(int(t / 0.33) - 3, int(t / 0.33) + 1):                       # popup alerts (off)
        if True: continue
        age = t - k * 0.33
        if age < 0 or age > 1.25: continue
        r2 = random.Random(k * 31 + 7); txt = r2.choice(ALERTS)
        sc = min(1.0, age / 0.08) * (1.15 - 0.15 * min(1, age / 0.2))
        tw_ = int(d.textlength(txt, font=FA)) + 50; th = 90
        tile = Image.new("RGBA", (tw_, th), r2.choice([(230, 20, 40, 235), (255, 214, 20, 235), (20, 20, 30, 235), (0, 200, 120, 235)]))
        td = ImageDraw.Draw(tile); td.rectangle([0, 0, tw_ - 1, th - 1], outline=(255, 255, 255, 255), width=6)
        td.text((25, 16), txt, font=FA, fill=(255, 255, 255) if tile.getpixel((5, 5))[1] < 150 else (10, 10, 10))
        tile = tile.resize((max(1, int(tw_ * sc)), max(1, int(th * sc)))).rotate(r2.uniform(-14, 14), expand=True)
        pk = px.which(t); yy = r2.randrange(340, 1180)
        if pk in ("04_noises", "06_whale") or (pk == "05_mating" and t > SPANS[pk][0] + 1.5): yy = r2.choice([r2.randrange(330, 420), r2.randrange(1150, 1220)])
        ov.alpha_composite(tile, (r2.randrange(-40, max(1, Wd - tile.width + 40)), yy))
    im = im.convert("RGBA"); im.alpha_composite(ov); return np.asarray(im.convert("RGB"))

def shake_zoom(s, t):
    rnd = random.Random(int(t * 30)); amp = 3
    z = 1.0
    for wd in (px.WORDS or []):
        dt = t - wd["start"]
        if 0 <= dt < 0.25 and wd["word"].lower().strip(".,!?") in {h.strip(",.?!") for h in px.HOT}: z = max(z, 1 + 0.1 * (1 - dt / 0.25)); amp = 10
    h, w_ = s.shape[:2]
    M = np.float32([[z, 0, (1 - z) * w_ / 2 + rnd.uniform(-amp, amp)], [0, z, (1 - z) * h / 2 + rnd.uniform(-amp, amp)]])
    s = cv2.warpAffine(s, M, (w_, h), borderMode=cv2.BORDER_REFLECT)
    if False:                                                                    # replay PIP
        pip = cv2.resize(s[::-1, ::-1], (w_ // 3, h // 3)); pip = pip[..., [2, 0, 1]]
        s = s.copy(); s[30:30 + h // 3, w_ - w_ // 3 - 30:w_ - 30] = pip
        cv2.rectangle(s, (w_ - w_ // 3 - 30, 30), (w_ - 30, 30 + h // 3), (255, 255, 255), 5)
        cv2.putText(s, "REPLAY?", (w_ - w_ // 3 - 10, 80), cv2.FONT_HERSHEY_DUPLEX, 1.3, (255, 214, 20), 3)
    return s


NOFOG = r64.NOFOG if hasattr(r64, "NOFOG") else 0
def bantex():
    if _JT[0] == ("banner",): return
    im = Image.new("RGB", (1024, 384), (0, 110, 56)); d = ImageDraw.Draw(im)
    d.rectangle([14, 14, 1009, 369], outline=(250, 250, 250), width=12)
    d.text((512, 150), "NBA CUP", font=ImageFont.truetype(FB, 150), fill=(250, 250, 250), anchor="mm")
    d.text((512, 290), "2026 CHAMPIONS", font=ImageFont.truetype(FB, 64), fill=(250, 214, 60), anchor="mm")
    r128.SCR.write(np.asarray(im)[::-1].copy().tobytes()); r128.SCR.build_mipmaps(); _JT[0] = ("banner",)

def banner(m, M, wdt=3.2, hgt=1.2):
    pts = [tuple((M @ np.array([x, 0, z, 1], np.float32))[:3]) for x, z in ((-wdt / 2, -hgt / 2), (wdt / 2, -hgt / 2), (wdt / 2, hgt / 2), (-wdt / 2, hgt / 2))]
    nrm = tuple((M[:3, :3] @ np.array([0, -1, 0], np.float32)).tolist())
    m.quad(pts, (255, 255, 255), nrm, EMIT | 128 | NOCULL | NOFOG)
    A = np.array([[1 / wdt, 0, 0, 0.5], [0, 0, 1 / hgt, 0.5], [0, 0, 0, 0], [0, 0, 0, 1]], np.float32)
    r128.BM = A @ np.linalg.inv(M).astype(np.float32)
def banner_quad(m, c, wdt=3.2, hgt=1.2): banner(m, T(*c), wdt, hgt)
def banner_flat(m, c, wdt=3.2, hgt=1.2): banner(m, T(*c) @ RX(-math.pi / 2), wdt, hgt)

def wobble(m, c, wdt, hgt, col=(0, 110, 56), k=5, seed=1):          # crumpled banner
    r = random.Random(seed)
    for i in range(k):
        cuboid(m, T(c[0] + r.uniform(-wdt / 3, wdt / 3), c[1] + r.uniform(-hgt / 3, hgt / 3), c[2] + 0.06 * i) @ RZ(r.uniform(-1, 1)) @ RX(r.uniform(-0.4, 0.4)),
               (wdt * 0.5, hgt * 0.5, 0.05), col if i % 2 else (230, 230, 230), (0, 0, 0))

def gym(m, crowd=True):
    m.quad([(-20, -20, 0), (20, -20, 0), (20, 30, 0), (-20, 30, 0)], (176, 124, 72), (0, 0, 1))
    m.quad([(-2.4, 2, 0.01), (2.4, 2, 0.01), (2.4, 8, 0.01), (-2.4, 8, 0.01)], (0, 100, 54), (0, 0, 1))
    cuboid(m, T(0, 8.2, 0), (0.2, 0.2, 3.4), (60, 60, 66), (0, 0, 1.7))
    cuboid(m, T(0, 7.9, 3.4), (1.8, 0.06, 1.1), (240, 240, 240), (0, 0, 0))
    for a in range(8):
        cuboid(m, T(0.23 * math.cos(a * 0.785), 7.4 + 0.23 * math.sin(a * 0.785), 3.05) @ RZ(a * 0.785), (0.05, 0.2, 0.04), (240, 110, 20), (0, 0, 0))
    if crowd:
        r = random.Random(3)
        for row in range(4):
            cuboid(m, T(0, 13 + row * 1.2, row * 0.8), (30, 1.2, 0.8), (40, 40, 50), (0, 0, 0.4))
            for k in range(18):
                w.sph(m, T(-12 + k * 1.4 + r.uniform(-0.3, 0.3), 13 + row * 1.2, row * 0.8 + 1.1), 0.32, r.choice([(0, 122, 62), (240, 240, 240), (214, 164, 120), (150, 100, 70)]))
    for x in (-8, 0, 8): w.sph(m, T(x, 4, 9), (2, 0.6, 0.2), (255, 246, 220), flag=EMIT)

def sc_won(t, lt_, u):
    s0, e0 = span("01_won"); tc = W("championship", s0, e0 - 1.0); bantex()
    drop = ease(min(1, max(0, (t - tc) / 0.35)))
    cam = Cam((2.5 - 1.5 * u, -7 + 1.5 * u, 2.0), (0, 0.5, 1.8), 50)
    def act(m):
        gym(m)
        kinds = ["cel", "cel2", "cel", "cel2", "cel"]
        for i, x in enumerate((-2.6, -1.3, 0, 1.3, 2.6)):
            pose = "up" if drop < 0.5 else "stand"
            w.person(m, kinds[i], x, 0.6 + 0.3 * (i % 2), math.pi, t * 8 + i, pose)
        banner_quad(m, (0, 0.2, 2.6 - 2.0 * drop), 3.6, 1.35)
    img = render(cam, act, world=False, bg=((14, 14, 22), (40, 40, 56)), t=t)
    if 0 < t - tc < 0.15: img = cv2.addWeighted(img, 0.6, np.full_like(img, 255), 0.4, 0)
    return img

def closet(m):
    cuboid(m, T(0, 0, 0), (3, 3, 0.1), (90, 86, 80), (0, 0, 0))
    cuboid(m, T(0, 1.5, 0), (3, 0.1, 3), (150, 150, 130), (0, 0, 1.5)); cuboid(m, T(-1.5, 0, 0), (0.1, 3, 3), (140, 140, 122), (0, 0, 1.5))
    cuboid(m, T(1.5, 0, 0), (0.1, 3, 3), (140, 140, 122), (0, 0, 1.5))
    for z in (1.2, 2.0): cuboid(m, T(0, 1.2, z), (2.8, 0.5, 0.06), (120, 90, 60), (0, 0, 0))
    r = random.Random(5)
    for k in range(7): cuboid(m, T(-1.2 + k * 0.4, 1.2, 1.35 + (k % 2) * 0.8), (0.3, 0.3, 0.25 + r.random() * 0.2), r.choice([(190, 160, 110), (220, 220, 220), (60, 120, 200)]), (0, 0, 0.12))
    w.frus(m, T(0.9, 0.4, 0), 0.32, 0.26, 0.45, (240, 200, 30), (0, 0, 0.22))                   # mop bucket
    cuboid(m, T(0.9, 0.5, 1.0) @ RX(-0.25), (0.05, 0.05, 2.0), (170, 140, 100), (0, 0, 0))
    w.sph(m, T(0, 0, 2.85), 0.12, (255, 240, 200), flag=EMIT)

def car_trunk(m):
    m.quad([(-20, -20, 0), (20, -20, 0), (20, 20, 0), (-20, 20, 0)], (52, 54, 58), (0, 0, 1))
    for x in (-3, 3): m.quad([(x - 0.08, -10, 0.01), (x + 0.08, -10, 0.01), (x + 0.08, 10, 0.01), (x - 0.08, 10, 0.01)], (230, 230, 230), (0, 0, 1))
    cuboid(m, T(0, 1.8, 0.35), (1.9, 4.0, 0.7), (150, 30, 34), (0, 0, 0.35))                   # body
    cuboid(m, T(0, 2.6, 1.4), (1.7, 1.8, 0.7), (130, 26, 30), (0, 0, 0))                       # cabin
    cuboid(m, T(0, 0.3, 1.05), (1.8, 1.1, 0.06), (40, 40, 44), (0, 0, 0))                      # trunk floor
    for sx in (-0.88, 0.88): cuboid(m, T(sx, 0.3, 1.1), (0.06, 1.1, 0.3), (150, 30, 34), (0, 0, 0))
    cuboid(m, T(0, -0.25, 1.1), (1.8, 0.06, 0.3), (150, 30, 34), (0, 0, 0))
    cuboid(m, T(0, 0.8, 1.6) @ RX(1.1), (1.8, 1.2, 0.05), (150, 30, 34), (0, 0.6, 0))               # open lid
    for sx in (-0.9, 0.9): w.sph(m, T(sx, -0.24, 0.85), (0.12, 0.04, 0.08), (255, 40, 30), flag=EMIT)
    w.frus(m, T(-0.5, 0.5, 1.08), 0.32, 0.32, 0.18, (24, 24, 26), (0, 0, 0.09))                # spare tire
    cuboid(m, T(0.55, 0.0, 1.2) @ RZ(0.4), (0.3, 0.2, 0.25), (180, 40, 30), (0, 0, 0))           # fast food bag
    for k in range(5): cuboid(m, T(-0.6 + k * 0.25, 0.1, 1.12) @ RZ(k), (0.4, 0.02, 0.02), (220, 40 * k, 30), (0, 0, 0))

def sc_moved(t, lt_, u):
    s0, e0 = span("02_moved"); tcl = W("closet", s0, s0 + 2.5); ttr = W("trunk", tcl, e0 - 0.6); bantex()
    if t < tcl - 0.4:
        cam = Cam((1.5, 1.0, 1.8), (-0.6, 8, 2.0), 50)
        def act(m):
            gym(m, crowd=False)
            banner(m, T(-1.2, 8.05, 1.6) @ RY(0.3), 2.4, 0.9)
            w.person(m, "cel", -1.0, 4.0, 0.4, t * 10, "swing")
        return render(cam, act, world=False, bg=((14, 14, 22), (40, 40, 56)), t=t)
    if t < ttr - 0.3:
        cam = Cam((0.2, -1.2, 1.9), (0.1, 1.2, 1.0), 64)
        def act(m):
            closet(m); wobble(m, (-0.4, 0.4, 0.15), 1.2, 0.9, seed=2)
            banner_flat(m, (-0.3, 0.2, 0.42), 1.0, 0.38)
        return render(cam, act, world=False, bg=(10, 10, 12), t=t)
    cam = Cam((0.3, -2.6, 3.6), (0, 0.4, 1.1), 50)
    def act(m):
        car_trunk(m); banner_flat(m, (0.2, 0.4, 1.16), 1.1, 0.42)
    return render(cam, act, world=False, bg=((20, 22, 34), (60, 64, 90)), t=t)

def sc_sea(t, lt_, u):
    s0, e0 = span("03_sea"); tcr = W("cried", s0, e0 - 0.4); bantex()
    slide = 0.7 * min(1, max(0, (t - s0) / (tcr - s0))) + 0.3 * ease(min(1, max(0, (t - tcr + 0.1) / 0.5)))
    cam = Cam((-3.0, -4.6 + 0.4 * u, 4.3), (1.0, 0.1, 2.0), 56)
    def act(m):
        m.quad([(-200, -200, 0), (200, -200, 0), (200, 200, 0), (-200, 200, 0)], (24, 74, 130), (0, 0, 1))
        r = random.Random(1)
        for k in range(30):
            x, y = r.uniform(-30, 30), r.uniform(-10, 60)
            cuboid(m, T(x, y, 0.02 + 0.05 * math.sin(t * 3 + k)) @ RZ(r.random()), (1.4, 0.18, 0.04), (60, 120, 180), (0, 0, 0))
        cuboid(m, T(-2, 0, 0), (5, 3, 2.0), (110, 70, 40), (0, 0, 1.0))
        for y in (-1.45, 1.45): cuboid(m, T(-2, y, 2.0), (5, 0.08, 0.6), (220, 220, 220), (0, 0, 0.3))
        cuboid(m, T(1.2, 0, 2.0) @ RY(-0.25), (2.2, 0.6, 0.08), (150, 100, 60), (0, 0, 0))                # plank
        bx = 0.8 + 2.4 * slide; bz = 2.25 - 0.6 * slide - (6 * max(0, slide - 0.75) ** 2) * 6
        if bz > -0.3: banner(m, T(bx, 0, bz + 0.06) @ RY(-0.25 - 0.6 * max(0, slide - 0.75)) @ RX(-math.pi / 2), 1.6, 0.62)
        for i, (kd, y) in enumerate((("cel", -0.9), ("cel2", 0), ("cel", 0.9))):
            w.person(m, kd, -1.6, y, -math.pi / 2, 0, "stand", z0=2.0)
    img = render(cam, act, world=False, bg=((240, 140, 90), (120, 80, 140)), t=t)
    if t > tcr - 0.2:
        rnd = random.Random(int(t * 20)); im = img.copy()
        for k in range(18): cv2.circle(im, (rnd.randrange(300, 700), rnd.randrange(300, 700)), 8, (120, 200, 255), -1)
        img = im
    return img

def sc_found(t, lt_, u):
    bantex()
    cam = Cam((0.5 - 0.4 * u, 37.0, 3.0), (0, 41.4, 0.3), 50)
    def act(m):
        banner_flat(m, (0, 41.2, 0.04), 3.2, 1.2)
        r = random.Random(4)
        for k in range(10): w.sph(m, T(r.uniform(-1.6, 1.6), 41.2 + r.uniform(-0.6, 0.6), 0.06), (0.3, 0.12, 0.05), (30, 80, 40))
        for i, (kd, x) in enumerate((("pit_old", -2.6), ("bal_old", 2.6), ("pit_old", -1.2), ("bal_old", 1.4))):
            w.person(m, kd, x, 42.6 + 0.3 * i, math.pi, 0, "reach" if i < 2 else "stand")
        chaos_field(m, t, whale=False)
    return render(cam, act, line=False, flash=6, t=t)

def sc_vows(t, lt_, u):
    bantex()
    cam = Cam((0.6, 45.6 + 0.8 * u, 1.7), (0, 50, 1.4), 40)
    def act(m):
        arch(m, T(0, 51.2, 0))
        w.person(m, "ref", -0.8, 50.4, math.pi + 0.5, 0, "inch")
        w.person(m, "ref", 0.8, 50.4, math.pi - 0.5, 0, "inch")
        banner_quad(m, (0, 50.62, 1.3), 2.4, 0.9)
        w.sph(m, T(-0.8, 50.45, 1.95), (0.26, 0.26, 0.12), (250, 250, 250))
        for x in (-3, -2.2, 2.2, 3): w.person(m, "pit_old" if x < 0 else "bal_old", x, 49.5, math.pi, 0, "stand")
        chaos_field(m, t, los=50, whale=False)
    img = render(cam, act, line=False, flash=20, t=t)
    im = Image.fromarray(img); d = ImageDraw.Draw(im, "RGBA"); rnd = random.Random(int(t * 10))
    for k in range(40):
        x = rnd.randrange(RW); y = (rnd.randrange(RH) + int(t * 300)) % RH; d.rectangle([x, y, x + 10, y + 6], fill=random.Random(k).choice([(0, 160, 80, 220), (255, 255, 255, 220), (255, 214, 20, 220)]))
    return np.asarray(im)


FBOO = [ImageFont.truetype(FB, z) for z in (40, 60, 90, 140)]
def boos(img, t, n=14, x0=0, x1=RW, y0=RH // 3, y1=RH, seed=0, big=False):
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    for k in range(n):
        r = random.Random(seed * 100 + k); sp = r.uniform(0.6, 1.4); ph = (t * sp * 0.5 + r.random()) % 1.0
        x = r.uniform(x0, x1); y = y1 - (y1 - y0) * ph
        f = FBOO[r.randrange(2, 4) if big else r.randrange(0, 3)]
        txt = "BOO" + "O" * r.randrange(0, 4)
        d.text((x + 6 * math.sin(t * 9 + k), y), txt, font=f, fill=(255, 255, 255), stroke_width=5, stroke_fill=(200, 20, 40), anchor="mm")
    return np.asarray(im)

def arena(m):
    gym(m, crowd=False)
    m.quad([(-2.4, 2, 0.011), (2.4, 2, 0.011), (2.4, 8, 0.011), (-2.4, 8, 0.011)], (0, 80, 160), (0, 0, 1))
    r = random.Random(3)
    for row in range(5):
        cuboid(m, T(0, 12 + row * 1.2, row * 0.8), (34, 1.2, 0.8), (40, 40, 50), (0, 0, 0.4))
        for k in range(22):
            w.sph(m, T(-15 + k * 1.4 + r.uniform(-0.3, 0.3), 12 + row * 1.2, row * 0.8 + 1.1), 0.32, r.choice([(0, 90, 170), (200, 30, 50), (240, 240, 240), (214, 164, 120), (150, 100, 70)]))

def sc_first(t, lt_, u):
    s0, e0 = span("01_first"); tb = W("booed", s0, e0 - 1.0)
    cam = Cam((2.5 - 1.5 * u, -6 + 1.2 * u, 2.4), (0, 4, 2.2), 54)
    def act(m):
        arena(m)
        for i, (kd, x) in enumerate((("six", -2.4), ("six2", -1.2), ("six", 0), ("six2", 1.2), ("six", 2.4))):
            w.person(m, kd, x, 1.0 + 0.3 * (i % 2), math.pi, t * 8 + i, "up" if t < tb else "stand")
    img = render(cam, act, world=False, bg=((14, 14, 22), (40, 40, 56)), t=t)
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    d.rounded_rectangle([RW // 2 - 230, 40, RW // 2 + 230, 150], 12, fill=(10, 10, 16), outline=(255, 214, 20), width=5)
    d.text((RW // 2, 95), "EAST: #1", font=FBOO[1], fill=(255, 214, 20), anchor="mm")
    img = np.asarray(im)
    if t > tb: img = boos(img, t, n=int(min(22, 4 + (t - tb) * 14)), y0=200, y1=RH * 0.75, seed=1)
    return img

def stroller(m, M):
    for sx in (-0.25, 0.25):
        for sy in (-0.3, 0.3): w.sph(m, M, (0.02, 0.1, 0.1), (20, 20, 20), (sx, sy, 0.1))
    cuboid(m, M, (0.5, 0.7, 0.3), (180, 100, 140), (0, 0, 0.45))
    w.sph(m, M, (0.3, 0.3, 0.3), (180, 100, 140), (0, 0.25, 0.7), )
    w.sph(m, M, 0.13, (230, 180, 150), (0, 0, 0.7)); w.sph(m, M, 0.03, (20, 20, 20), (-0.05, -0.12, 0.74)); w.sph(m, M, 0.03, (20, 20, 20), (0.05, -0.12, 0.74))

def sc_spread(t, lt_, u):
    s0, e0 = span("02_spread"); tba = W("baby", s0, s0 + 2.0); tsu = W("sunrise", tba, e0 - 0.4)
    if t < tba - 0.3:
        cam = Cam((0.8, -3.0, 1.6), (0, 4, 1.6), 46)
        def act(m):
            arena(m); w.person(m, "singer", 0, 3.0, math.pi, 0, "reach")
            cuboid(m, T(0, 2.75, 0), (0.04, 0.04, 1.4), (30, 30, 30), (0, 0, 0.7)); w.sph(m, T(0, 2.7, 1.45), 0.06, (40, 40, 40))
        return boos(render(cam, act, world=False, bg=((14, 14, 22), (40, 40, 56)), t=t), t, n=16, seed=2)
    if t < tsu - 0.3:
        cam = Cam((1.4, 6.0, 1.3), (0, 10.2, 0.9), 40)
        def act(m):
            gym(m, crowd=False); stroller(m, T(0, 10.2, 0) @ np.diag([1.6, 1.6, 1.6, 1]).astype(np.float32))
        img = render(cam, act, world=False, bg=((14, 14, 22), (40, 40, 56)), t=t)
        img = boos(img, t, n=4, x0=60, x1=RW * 0.22, y0=120, y1=RH, seed=3)
        return boos(img, t, n=4, x0=RW * 0.78, x1=RW - 60, y0=120, y1=RH, seed=13)
    p = min(1, (t - tsu + 0.3) / 0.9)
    cam = Cam((0, -20, 4), (0, 40, 8), 50)
    def act(m):
        r = random.Random(8)
        m.quad([(-200, -50, 0), (200, -50, 0), (200, 300, 0), (-200, 300, 0)], (40, 40, 50), (0, 0, 1))
        for k in range(26):
            x = -30 + k * 2.4; h = r.uniform(4, 18)
            cuboid(m, T(x, 30 + r.uniform(-3, 3), 0), (2.0, 2.0, h), r.choice([(60, 60, 80), (80, 70, 90), (50, 60, 70)]), (0, 0, h / 2))
        w.sph(m, T(0, 70, -2 + 18 * p), 12, (255, 190, 70), flag=EMIT | NOFOG)
    img = render(cam, act, world=False, bg=((255, 150, 90), (90, 70, 150)), t=t)
    return boos(img, t, n=9, y0=RH * 0.55, y1=RH, seed=4)

def sc_noaa(t, lt_, u):
    s0, e0 = span("04_weather"); tk = W("kevin", s0, e0 - 0.5)
    im = Image.new("RGB", (RW, RH), (14, 40, 90)); d = ImageDraw.Draw(im)
    for gx in range(0, RW, 60): d.line([(gx, 0), (gx, RH)], fill=(24, 54, 110), width=2)
    for gy in range(0, RH, 60): d.line([(0, gy), (RW, gy)], fill=(24, 54, 110), width=2)
    coast = [(140, 0), (200, 120), (250, 200), (300, 320), (380, 420), (420, 520), (470, 600), (480, 720), (440, 840), (420, 1008), (0, 1008), (0, 0)]
    d.polygon(coast, fill=(54, 110, 60)); d.line(coast[:10], fill=(200, 220, 200), width=4)
    cx, cy = RW * 0.62, RH * 0.48
    for k in range(70):
        a = k * 0.42 - t * 2.4; r = 18 + k * 6.2
        x, y = cx + r * math.cos(a), cy + r * 0.8 * math.sin(a)
        col = [(255, 60, 60), (255, 214, 20), (80, 255, 120), (255, 255, 255)][k % 4]
        d.text((x, y), "BOO", font=FBOO[0 if k < 30 else 1], fill=col, stroke_width=3, stroke_fill=(0, 0, 0), anchor="mm")
    d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=(14, 40, 90))
    d.rounded_rectangle([40, 40, 520, 230], 16, fill=(200, 20, 40)); d.text((70, 60), "CAT 5 BOO", font=FBOO[2], fill=(255, 255, 255))
    d.text((70, 160), "WINDS: 190 BPH", font=FBOO[0], fill=(255, 255, 255))
    if t > tk - 0.1:
        d.rounded_rectangle([RW - 470, RH - 210, RW - 40, RH - 50], 16, fill=(250, 250, 250)); d.text((RW - 255, RH - 130), "\"KEVIN\"", font=FBOO[2], fill=(20, 20, 30), anchor="mm")
    return np.asarray(im)

def sc_land(t, lt_, u):
    jumbo("PIT 13  BAL 13", "BOO WARNING")
    cam = Cam((7, 32 + 2 * u, 2.6), (0, 42, 2.6), 54)
    img = render(cam, lambda m: lines_of_scrimmage(m, old=True), line=False, los=True, flash=8, t=t)
    img = (img * 0.6).astype(np.uint8)
    im = Image.fromarray(img); d = ImageDraw.Draw(im); r = random.Random(int(t * 30))
    for k in range(120):
        x, y = r.randrange(RW), r.randrange(RH); d.line([(x, y), (x - 14, y + 40)], fill=(170, 190, 220), width=2)
    img = np.asarray(im)
    if int(t * 5) % 9 == 0: img = cv2.addWeighted(img, 0.4, np.full_like(img, 255), 0.6, 0)
    im = Image.fromarray(img); d = ImageDraw.Draw(im); cx, cy = RW * 0.5, RH * 0.22
    for k in range(22):
        a = k * 0.55 - t * 3; rr = 30 + k * 12
        d.text((cx + rr * math.cos(a), cy + rr * 0.5 * math.sin(a)), "BOO", font=FBOO[1], fill=(255, 255, 255), stroke_width=4, stroke_fill=(200, 20, 40), anchor="mm")
    return np.asarray(im)

def sc_booback(t, lt_, u):
    s0, e0 = span("05_whale"); tb = W("booed", s0, e0 - 1.5)
    jumbo("PIT 13  BAL 13", "2041")
    cam = Cam((BX - 1.7, BY - 2.4 + 0.3 * u, BZ + 2.1), (BX + 1.1, BY + 1.1, BZ + 1.3), 60)
    img = render(cam, lambda m: booth(m, True, True, t), line=False, flash=6, t=t)
    if t > tb:
        im = Image.fromarray(img); d = ImageDraw.Draw(im); sc = min(1.0, (t - tb) / 0.12)
        f = ImageFont.truetype(FB, int(50 + 110 * sc))
        jit = 8 * math.sin(t * 40)
        d.text((RW * 0.5 + jit, RH * 0.16), "BOOOO", font=f, fill=(255, 214, 20), stroke_width=10, stroke_fill=(20, 20, 30), anchor="mm")
        img = np.asarray(im)
    return img



def booth2(m, ya=-1.2, yb=1.2, a=True, b=True, whale=False, wt=0.0, pose="reach", dz=0.0):
    booth(m, announcer=False, whale=whale, wt=wt)
    if a: w.person(m, "announcer", BX + 0.6, BY + ya, -math.pi / 2, 0, pose, z0=BZ - 0.5 + 0.05 + dz)
    if b: w.person(m, "ann2", BX + 0.6, BY + yb, -math.pi / 2, 0, pose, z0=BZ - 0.5 + 0.05 + dz)

def split_fx(img, g):
    h, wd = img.shape[:2]; out = np.zeros_like(img); c = wd // 2
    out[:, :c - g] = img[:, g:c]; out[:, c + g:] = img[:, c:wd - g]
    im = Image.fromarray(out); d = ImageDraw.Draw(im)
    pts = [(c - g + (18 if i % 2 else -18), i * h // 14) for i in range(15)]
    d.line(pts, fill=(255, 214, 20), width=6); d.line([(x + 2 * g, y) for x, y in pts], fill=(255, 214, 20), width=6)
    return np.asarray(im)

def sc_split(t, lt_, u):
    s0, e0 = span("01_split"); tb = W("broke", s0, s0 + 1.5)
    jumbo("PIT 13  BAL 13", "SUNDAY")
    cam = Cam((BX - 1.7, BY - 0.2 * u, BZ + 1.9), (BX + 2.2, BY, BZ + 1.3), 58)
    img = render(cam, lambda m: booth2(m), line=False, flash=4, t=t)
    if t > tb: img = split_fx(img, int(min(90, (t - tb) * 260)))
    return img

def sc_habit(t, lt_, u):
    s0, e0 = span("02_habit"); tsu = W("sunday", s0, e0 - 0.4)
    jumbo("PIT 13  BAL 13", "SUNDAY")
    p = ease(min(1, max(0, (t - s0 - 0.8) / 2.2)))
    cam = Cam((BX - 1.7, BY, BZ + 1.9), (BX + 2.2, BY, BZ + 1.3), 58)
    img = render(cam, lambda m: booth2(m, -1.2 + 0.85 * p, 1.2 - 0.85 * p), line=False, flash=4, t=t)
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    wk = 1 + int(max(0, t - tsu) * 18)
    d.rounded_rectangle([RW - 300, 40, RW - 40, 270], 14, fill=(24, 24, 34), outline=(255, 214, 20), width=5)
    d.rectangle([RW - 300, 40, RW - 40, 110], fill=(200, 20, 30))
    d.text((RW - 170, 75), "SUNDAY", font=FBOO[0], fill=(255, 255, 255), anchor="mm")
    d.text((RW - 170, 190), f"WK {wk}", font=FBOO[1], fill=(255, 255, 255), anchor="mm")
    return np.asarray(im)

def headset(m, M):
    for sx in (-1, 1): w.sph(m, M, (0.06, 0.09, 0.09), (24, 24, 28), (sx * 0.14, 0, 0))
    for k in range(9):
        a = math.pi * k / 8; cuboid(m, M @ T(0.14 * math.cos(a), 0, 0.14 * math.sin(a)) @ RY(-a), (0.02, 0.04, 0.05), (40, 40, 46), (0, 0, 0))
    cuboid(m, M @ T(0.14, 0.08, -0.05) @ RZ(0.5), (0.02, 0.18, 0.02), (40, 40, 46), (0, 0.09, 0))

def sc_custody(t, lt_, u):
    s0, e0 = span("03_custody"); tm = W("mondays", s0, s0 + 2.5); tth = W("thursday", tm, e0 - 0.3)
    jumbo("PIT 13  BAL 13", "2041")
    cam = Cam((BX + 0.5, BY - 0.6, BZ + 1.55), (BX + 1.4, BY, BZ + 1.2), 44)
    img = render(cam, lambda m: (booth2(m, a=False, b=False), headset(m, T(BX + 1.4, BY, BZ + 1.13) @ RZ(t * 1.5))), line=False, flash=4, t=t)
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    x0, y0, cw, ch = 70, 560, 125, 90
    d.rectangle([x0 - 10, y0 - 70, x0 + 7 * cw + 10, y0 + 4 * ch + 10], fill=(24, 24, 34), outline=(255, 214, 20), width=5)
    for i, dn in enumerate("MTWTFSS"): d.text((x0 + i * cw + cw // 2, y0 - 35), dn, font=FBOO[0], fill=(255, 255, 255), anchor="mm")
    for r_ in range(4):
        for c_ in range(7):
            bx, by = x0 + c_ * cw, y0 + r_ * ch; fill, lab = None, ""
            if c_ == 0 and t > tm: fill, lab = (0, 140, 80), "BUCK"
            if c_ == 3 and r_ % 2 == 0 and t > tth: fill, lab = (230, 110, 20), "AIK"
            d.rectangle([bx, by, bx + cw - 4, by + ch - 4], fill=fill or (50, 50, 64), outline=(90, 90, 110))
            if lab: d.text((bx + cw // 2, by + ch // 2), lab, font=ImageFont.truetype(FB, 30), fill=(255, 255, 255), anchor="mm")
    return np.asarray(im)

def ringbox(m, M):
    cuboid(m, M, (0.14, 0.14, 0.1), (160, 20, 30), (0, 0, 0)); cuboid(m, M @ T(0, 0.07, 0.05) @ RX(-0.9), (0.14, 0.02, 0.12), (160, 20, 30), (0, 0, 0.06))
    w.sph(m, M, 0.035, (220, 240, 255), (0, 0, 0.08), EMIT)

def sc_no(t, lt_, u):
    s0, e0 = span("05_no"); tn = W("no", s0 + 1.0, e0 - 1.0); ttw = W("twice", tn, e0 - 0.3)
    jumbo("PIT 13  BAL 13", "2041")
    cam = Cam((BX - 1.7, BY - 2.5, BZ + 1.7), (BX + 0.6, BY + 0.6, BZ + 1.0), 60)
    def act(m):
        booth2(m, -0.6, -1.6, whale=True, wt=t, pose="reach", dz=-0.35)
        for yy in (-0.35, -1.35): ringbox(m, T(BX + 0.95, BY + yy, BZ + 0.75))
    img = render(cam, act, line=False, flash=4, t=t)
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    if t > tn: d.text((RW * 0.62 + 6 * math.sin(t * 40), RH * 0.22), "NO", font=ImageFont.truetype(FB, 200), fill=(255, 60, 60), stroke_width=10, stroke_fill=(10, 10, 10), anchor="mm")
    if t > ttw: d.text((RW * 0.38 + 6 * math.sin(t * 37), RH * 0.42), "NO", font=ImageFont.truetype(FB, 260), fill=(255, 214, 20), stroke_width=12, stroke_fill=(10, 10, 10), anchor="mm")
    return np.asarray(im)


def desk_set(m, t):
    m.quad([(-12, 6, -2), (12, 6, -2), (12, 6, 10), (-12, 6, 10)], (16, 30, 70), (0, -1, 0))
    r = random.Random(2)
    for k in range(16):
        x = -9 + k * 1.2; h = r.uniform(1.5, 5)
        cuboid(m, T(x, 5.8, 0), (1.0, 0.2, h), (24, 40, 90), (0, 0, h / 2))
        for j in range(int(h / 0.6)):
            if r.random() < 0.5: w.sph(m, T(x + r.uniform(-0.3, 0.3), 5.65, 0.4 + j * 0.6), 0.06, (255, 220, 120), flag=EMIT)
    m.quad([(-12, -6, 0), (12, -6, 0), (12, 6, 0), (-12, 6, 0)], (30, 30, 40), (0, 0, 1))
    cuboid(m, T(0, 0.6, 0), (3.4, 0.9, 0.9), (190, 30, 40), (0, 0, 0.45)); cuboid(m, T(0, 0.6, 0.9), (3.6, 1.1, 0.08), (230, 230, 235), (0, 0, 0))
    cuboid(m, T(0, 0.14, 0.45), (3.0, 0.02, 0.4), (255, 214, 20), (0, 0, 0), EMIT)
    w.person(m, "anchor", 0, 1.3, math.pi, 0, "stand", z0=-0.35)
    cuboid(m, T(0.5, 0.5, 0.95), (0.3, 0.4, 0.01), (250, 250, 250), (0, 0, 0))

def desk_shot(t, label, sub, u):
    cam = Cam((0.6 - 0.4 * u, -3.2 + 0.4 * u, 1.55), (0, 1.3, 1.35), 40)
    img = render(cam, lambda m: desk_set(m, t), world=False, bg=((10, 14, 30), (20, 30, 60)), t=t)
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    d.rounded_rectangle([RW - 430, 60, RW - 40, 330], 14, fill=(14, 18, 34), outline=(255, 214, 20), width=6)
    d.text((RW - 235, 150), label, font=FBOO[1], fill=(255, 214, 20), anchor="mm")
    d.text((RW - 235, 250), sub, font=FBOO[0], fill=(255, 255, 255), anchor="mm")
    d.rectangle([0, RH - 150, RW, RH - 60], fill=(190, 30, 40)); d.rectangle([0, RH - 60, RW, RH], fill=(14, 18, 34))
    d.text((30, RH - 105), "CLANK LEAGUE NEWS TONIGHT", font=FBOO[0], fill=(255, 255, 255), anchor="lm")
    return np.asarray(im)

def phase(k, frac=0.4, mn=1.2):
    s0, e0 = span(k); return s0 + max(mn, (e0 - s0) * frac)

def truck(m, x):
    cuboid(m, T(x + 3.2, 0, 0.6), (1.6, 2.2, 1.8), (220, 220, 230), (0, 0, 0.9))
    cuboid(m, T(x + 3.9, 0, 1.6), (0.1, 1.9, 0.7), (120, 180, 230), (0, 0, 0), EMIT)
    cuboid(m, T(x, 0, 0.6), (5.2, 2.4, 0.3), (60, 60, 70), (0, 0, 0.15))
    for xx in (x - 1.8, x + 0.6, x + 3.2):
        for yy in (-1.2, 1.2): w.sph(m, T(xx, yy, 0.45), (0.45, 0.2, 0.45), (20, 20, 22))
    cuboid(m, T(x, 0, 1.2), (5.0, 2.3, 0.6), (40, 120, 200), (0, 0, 0))                 # the lake
    cuboid(m, T(x - 0.6, 0.2, 1.65), (0.6, 0.2, 0.15), (240, 240, 240), (0, 0, 0))
    m.tri([(x - 0.6, 0.2, 1.75), (x - 0.2, 0.2, 1.75), (x - 0.6, 0.2, 2.6)], (250, 250, 250), (0, -1, 0)) if hasattr(m, "tri") else cuboid(m, T(x - 0.5, 0.2, 2.1), (0.05, 0.05, 0.8), (200, 200, 200), (0, 0, 0))
    cuboid(m, T(x + 1.4, -0.4, 1.6) @ RZ(0.4), (0.8, 0.5, 0.35), (250, 200, 60), (0, 0, 0))                # cheese

def sc_giannis(t, lt_, u):
    pt = phase("01_giannis")
    if t < pt: return desk_shot(t, "TRADE", "MIL -> MIA", u)
    x = (t - pt) * 9 - 6
    cam = Cam((x - 7, -9, 4.5), (x + 1, 0, 1.2), 48)
    def act(m):
        m.quad([(-200, -40, 0), (200, -40, 0), (200, 40, 0), (-200, 40, 0)], (70, 110, 60), (0, 0, 1))
        m.quad([(-200, -3, 0.01), (200, -3, 0.01), (200, 3, 0.01), (-200, 3, 0.01)], (44, 44, 50), (0, 0, 1))
        for k in range(-20, 40): cuboid(m, T(k * 4.0, -0.0, 0.02), (1.8, 0.15, 0.01), (240, 220, 80), (0, 0, 0))
        r = random.Random(1)
        for k in range(30):
            px_, py = r.uniform(-30, 90), r.choice([-1, 1]) * r.uniform(6, 20)
            cuboid(m, T(px_, py, 0), (0.3, 0.3, 3.2), (120, 90, 60), (0, 0, 1.6)); w.sph(m, T(px_, py, 3.3), (1.4, 1.4, 0.4), (40, 140, 60))
        truck(m, x)
    img = render(cam, act, world=False, bg=((120, 190, 255), (230, 240, 255)), t=t)
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    d.rounded_rectangle([60, 140, 520, 320], 14, fill=(0, 110, 60), outline=(255, 255, 255), width=6)
    d.text((290, 195), "MIAMI", font=FBOO[1], fill=(255, 255, 255), anchor="mm"); d.text((290, 270), "1,400 MI", font=FBOO[0], fill=(255, 255, 255), anchor="mm")
    return np.asarray(im)

def horse(m, M, ph=0.0):
    w.sph(m, M, (0.3, 0.75, 0.34), (120, 72, 40), (0, 0, 1.15))
    frus = w.frus
    frus(m, M @ T(0, 0.65, 1.35) @ RX(-0.7), 0.13, 0.1, 0.55, (120, 72, 40), (0, 0, 0.27))
    H = M @ T(0, 1.05, 1.75)
    w.sph(m, H, (0.13, 0.32, 0.15), (120, 72, 40), (0, 0.1, -0.05))
    for k in range(5): w.sph(m, H, 0.06, (30, 20, 14), (0, -0.25 - 0.08 * k, 0.05 - 0.09 * k))
    for sx in (-1, 1): w.sph(m, H, 0.03, (10, 10, 10), (sx * 0.1, 0.12, 0.06), EMIT)
    w.sph(m, M, (0.06, 0.06, 0.4), (30, 20, 14), (0, -0.8, 1.0))
    for i, (lx, ly) in enumerate(((-0.17, 0.5), (0.17, 0.5), (-0.17, -0.5), (0.17, -0.5))):
        frus(m, M @ T(lx, ly, 0.95) @ RX(0.25 * math.sin(ph + i * math.pi)), 0.07, 0.05, 0.95, (110, 66, 36), (0, 0, -0.47))

def sc_lebron(t, lt_, u):
    pt = phase("02_lebron"); s0, e0 = span("02_lebron"); ta = W("appealing", s0 + 1.5, e0 - 0.4)
    if t < pt: return desk_shot(t, "RANKINGS", "ATHLETES 2026", u)
    cam = Cam((0.8, -5.2, 2.0), (0, 0.5, 1.4), 44)
    def act(m):
        m.quad([(-20, -20, 0), (20, -20, 0), (20, 20, 0), (-20, 20, 0)], (40, 40, 50), (0, 0, 1))
        m.quad([(-12, 6, -2), (12, 6, -2), (12, 6, 10), (-12, 6, 10)], (20, 24, 40), (0, -1, 0))
        cuboid(m, T(0, 0.5, 0), (1.6, 1.4, 0.5), (200, 200, 210), (0, 0, 0.25))
        horse(m, T(0, 0.5, 0.5) @ RZ(math.pi / 2 - 0.25), t * 2)
        if t > ta - 0.2: cuboid(m, T(0.5, -0.4, 1.3) @ RX(0.3), (0.4, 0.02, 0.55), (250, 250, 245), (0, 0, 0))
    img = render(cam, act, world=False, bg=((14, 14, 22), (40, 40, 56)), t=t)
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    d.rounded_rectangle([40, 50, 560, 330], 14, fill=(14, 18, 34), outline=(255, 214, 20), width=5)
    for i, (n, nm) in enumerate((("58.", "SOMEBODY"), ("59.", "LEBRON JAMES"), ("60.", "A HORSE"))):
        d.text((70, 100 + i * 80), f"{n} {nm}", font=FBOO[0], fill=(255, 214, 20) if i == 2 else (255, 255, 255))
    if t > ta - 0.2: d.text((RW * 0.66, RH * 0.33), "APPEAL", font=FBOO[2], fill=(255, 60, 60), stroke_width=6, stroke_fill=(10, 10, 10), anchor="mm")
    return np.asarray(im)

def chair(m, x, y, yaw):
    M = T(x, y, 0) @ RZ(yaw)
    cuboid(m, M, (0.6, 0.6, 0.1), (120, 40, 40), (0, 0, 0.45)); cuboid(m, M, (0.6, 0.1, 0.7), (120, 40, 40), (0, -0.3, 0.8))
    for sx in (-0.25, 0.25):
        for sy in (-0.25, 0.25): cuboid(m, M, (0.05, 0.05, 0.45), (30, 30, 30), (sx, sy, 0.22))

def sc_wemby(t, lt_, u):
    pt = phase("03_wemby"); s0, e0 = span("03_wemby"); tth = W("therapy", s0 + 1.5, e0 - 0.3)
    if t < pt: return desk_shot(t, "FREE THROWS", "0 FOR 2", u)
    cam = Cam((-4.4, 5.6, 1.9), (0, 7.6, 2.2), 56)
    def act(m):
        gym(m, crowd=False)
        chair(m, -1.2, 6.2, -0.9); w.person(m, "doc", -1.2, 6.2, math.pi - 0.9 + math.pi, 0, "sit") 
        cuboid(m, T(-0.9, 6.0, 1.0) @ RZ(0.6), (0.25, 0.03, 0.35), (200, 160, 100), (0, 0, 0))
    img = render(cam, act, world=False, bg=((14, 14, 22), (40, 40, 56)), t=t)
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    if t > tth - 0.2:
        d.rounded_rectangle([RW - 470, 60, RW - 40, 230], 14, fill=(14, 18, 34), outline=(120, 220, 255), width=5)
        d.text((RW - 255, 110), "SESSION 1", font=FBOO[0], fill=(120, 220, 255), anchor="mm"); d.text((RW - 255, 180), "\"it's not your fault\"", font=ImageFont.truetype(FB, 34), fill=(255, 255, 255), anchor="mm")
    return np.asarray(im)

def sc_weather(t, lt_, u):
    pt = phase("04_weather", 0.25, 0.9)
    if t < pt: return desk_shot(t, "WEATHER", "SEVERE", u)
    return sc_noaa(t, lt_, u)

def sc_signoff(t, lt_, u):
    s0, e0 = span("05_signoff"); tb = W("back", s0 + 0.5, s0 + 1.5)
    if t < tb: return desk_shot(t, "GOODNIGHT", "", u)
    jumbo("PIT 13  BAL 13", "2041  STILL TIED")
    cam = Cam((7, 32 + 2 * u, 2.6), (0, 42, 2.6), 54)
    return render(cam, lambda m: lines_of_scrimmage(m, old=True), line=False, los=True, flash=8, t=t)


SHOPPERS = ["shop1", "shop2", "dude", "shop3", "wife", "shop1", "golfer", "shop2", "beardo", "shop3", "dude", "wife"]
BOXC = [(200, 40, 40), (230, 200, 160), (60, 120, 200), (250, 250, 250), (40, 160, 90), (240, 180, 40)]

def rtex(l1, l2=""):
    key = ("rtex", l1, l2)
    if _JT[0] == key: return
    im = Image.new("RGB", (1024, 384), (200, 20, 30)); d = ImageDraw.Draw(im)
    d.text((512, 150), l1, font=ImageFont.truetype(FB, 170), fill=(255, 255, 255), anchor="mm")
    if l2: d.text((512, 300), l2, font=ImageFont.truetype(FB, 70), fill=(255, 230, 230), anchor="mm")
    r128.SCR.write(np.asarray(im)[::-1].copy().tobytes()); r128.SCR.build_mipmaps(); _JT[0] = key

def store(m, t):
    m.quad([(-30, -60, 0), (30, -60, 0), (30, 20, 0), (-30, 20, 0)], (190, 190, 184), (0, 0, 1))
    m.quad([(-30, 13, 0), (30, 13, 0), (30, 13, 9), (-30, 13, 9)], (236, 232, 226), (0, -1, 0))
    cuboid(m, T(0, 12.9, 6.8), (60, 0.1, 0.8), (200, 20, 30), (0, 0, 0))
    for x in (-8, -4, 0, 4, 8):
        for yy in range(-50, 12, 6): cuboid(m, T(x * 1.0, yy, 7.0), (0.4, 3.0, 0.08), (255, 250, 230), (0, 0, 0), EMIT)
    r = random.Random(3)
    for sx in (-1, 1):
        for row in range(6):
            x = sx * (4.0 + row * 2.6)
            for yy in range(-48, 10, 8):
                cuboid(m, T(x, yy, 0), (1.0, 7.0, 2.2), (220, 220, 215), (0, 0, 1.1))
                for q in range(6): cuboid(m, T(x + 0.4 * sx * -1, yy - 3 + q * 1.1, 0.5 + (q % 3) * 0.6), (0.4, 0.9, 0.45), r.choice(BOXC), (0, 0, 0.22))
    cuboid(m, T(0, 10.2, 0), (5.0, 1.0, 1.1), (236, 236, 236), (0, 0, 0.55)); cuboid(m, T(0, 9.68, 0.6), (5.0, 0.04, 0.5), (200, 20, 30), (0, 0, 0))
    rtex("RETURNS", "STORE CREDIT ONLY")
    banner(m, T(0, 12.8, 3.6), 5.2, 1.95)

def queue(m, t, y0=8.6, n=14, skip=(), x=0.0):
    for i in range(n):
        if i in skip: continue
        y = y0 - i * 1.05; xx = x + 0.25 * math.sin(i * 1.7)
        kd = SHOPPERS[i % len(SHOPPERS)]
        w.person(m, kd, xx, y, 0.15 * math.sin(i + t * 0.6), 0, "stand")
        cuboid(m, T(xx, y + 0.32, 1.05) @ RZ(0.3 * math.sin(i * 3)), (0.45, 0.35, 0.3), BOXC[i % len(BOXC)], (0, 0, 0))
        if i % 2 == 0:
            cuboid(m, T(x - 0.8, y, 0), (0.06, 0.06, 1.0), (60, 60, 66), (0, 0, 0.5)); cuboid(m, T(x + 0.8, y, 0), (0.06, 0.06, 1.0), (60, 60, 66), (0, 0, 0.5))
            cuboid(m, T(x - 0.8, y - 0.52, 0.9), (0.03, 1.05, 0.03), (200, 20, 30), (0, 0, 0)); cuboid(m, T(x + 0.8, y - 0.52, 0.9), (0.03, 1.05, 0.03), (200, 20, 30), (0, 0, 0))

def label(img, lines, y=60, col=(255, 214, 20)):
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    for i, ln in enumerate(lines):
        d.text((RW // 2, y + 80 * i), ln, font=FBOO[1], fill=col if i == 0 else (255, 255, 255), stroke_width=6, stroke_fill=(10, 10, 10), anchor="mm")
    return np.asarray(im)

def sc_open(t, lt_, u):
    cam = Cam((5.0, -26 + 4 * u, 4.5 + 1.5 * u), (0, 6, 1.2), 46)
    def act(m):
        store(m, t); queue(m, t, n=30)
        w.person(m, "cashier", 0, 10.8, math.pi, 0, "stand")
    img = render(cam, act, world=False, bg=((40, 40, 50), (60, 60, 70)), t=t)
    return label(img, ["WAIT TIME", f"{52 + int(lt_ * 20)} HRS"], y=70)

def airfryer(m, M):
    cuboid(m, M, (0.36, 0.34, 0.42), (24, 24, 28), (0, 0, 0)); cuboid(m, M, (0.12, 0.08, 0.05), (60, 60, 66), (0, 0.2, -0.02))
    cuboid(m, M, (0.25, 0.01, 0.06), (255, 150, 40), (0, 0.172, 0.12), EMIT)

def sc_beard(t, lt_, u):
    w.BEARD_LEN = min(1.0, lt_ / 2.5)
    cam = Cam((0.9, 3.4, 1.75), (0, 6.6, 1.45), 34)
    def act(m):
        store(m, t); queue(m, t, n=6, skip=(2,))
        w.person(m, "beardo", 0, 6.5, math.pi + 0.15, 0, "reach")
        airfryer(m, T(0.0, 6.1, 1.15))
    img = render(cam, act, world=False, bg=((40, 40, 50), (60, 60, 70)), t=t)
    w.BEARD_LEN = 0.0
    return label(img, [f"DAY {1 + int(lt_ * 1.4)}"], y=70)

def cart(m, M):
    for sx in (-0.32, 0.32): cuboid(m, M, (0.03, 0.9, 0.5), (170, 175, 180), (sx, 0, 0.75))
    cuboid(m, M, (0.66, 0.03, 0.5), (170, 175, 180), (0, 0.45, 0.75)); cuboid(m, M, (0.66, 0.03, 0.5), (170, 175, 180), (0, -0.45, 0.75))
    cuboid(m, M, (0.66, 0.9, 0.03), (150, 155, 160), (0, 0, 0.5)); cuboid(m, M, (0.7, 0.04, 0.04), (200, 20, 30), (0, -0.62, 1.05))
    for sx in (-0.28, 0.28):
        for sy in (-0.4, 0.4): cuboid(m, M, (0.04, 0.08, 0.5), (120, 120, 126), (sx, sy, 0.25)); w.sph(m, M, (0.03, 0.06, 0.06), (20, 20, 20), (sx, sy, 0.05))

def sc_mom(t, lt_, u):
    s0, e0 = span("02_mom"); tc = W("cart", s0 + 1.0, e0 - 0.3)
    near = t > tc - 0.25
    cam = Cam((2.6, 1.5, 2.2), (0, 4.6, 0.9), 40) if not near else Cam((1.2, 3.2, 1.6), (0, 4.6, 1.1), 34)
    def act(m):
        store(m, t); queue(m, t, n=8, skip=(4,))
        cart(m, T(0, 4.6, 0))
        w.person(m, "granny", 0, 4.6, math.pi, 0, "sit", z0=0.55)
        w.person(m, "dude", 0, 3.6, 0, 0, "reach")
    return render(cam, act, world=False, bg=((40, 40, 50), (60, 60, 70)), t=t)

def sc_receipt(t, lt_, u):
    s0, e0 = span("03_receipt"); tr = W("receipt", s0 + 1.0, e0 - 1.0); tx = W("explodes", tr, e0 - 0.2)
    if t < tr - 0.2:
        cam = Cam((2.0, 6.2, 1.9), (0, 10.2, 1.3), 42)
    elif t < tx - 0.1:
        cam = Cam((0.3, 8.4, 1.75), (0, 10.8, 1.65), 30 - 6 * min(1, (t - tr) / 1.2))
    else:
        cam = Cam((4.5, 2.5, 3.5), (0, 8.5, 1.4), 54)
    boom = max(0.0, t - tx)
    def act(m):
        store(m, t)
        r = random.Random(7)
        if boom <= 0:
            queue(m, t, y0=8.0, n=8, skip=(0,))
            w.person(m, "wife", 0, 9.3, 0, 0, "reach"); cuboid(m, T(0, 9.62, 1.05), (0.45, 0.35, 0.3), (60, 120, 200), (0, 0, 0))
            w.person(m, "cashier", 0, 10.8, math.pi, 0, "stand")
        else:
            for i in range(10):
                ang = r.uniform(0, 2 * math.pi); sp = r.uniform(3, 8)
                x = math.cos(ang) * sp * boom; y = 8 + math.sin(ang) * sp * boom * 0.6; z = max(0, 6 * boom - 9 * boom * boom) + 0.0
                w.person(m, SHOPPERS[i % len(SHOPPERS)], x, y, ang + boom * 8, t * 10, "up", z0=z)
            for i in range(26):
                ang = r.uniform(0, 2 * math.pi); sp = r.uniform(4, 12); z = max(0.2, r.uniform(4, 9) * boom - 6 * boom * boom)
                cuboid(m, T(math.cos(ang) * sp * boom, 8.5 + math.sin(ang) * sp * boom, z) @ RX(boom * 9 + i) @ RZ(i), (0.45, 0.35, 0.3), BOXC[i % len(BOXC)], (0, 0, 0))
            for i in range(8):
                rr = 0.6 + 4.0 * min(1, boom * 2.5); a = i * math.pi / 4
                w.sph(m, T(math.cos(a) * rr * 0.5, 9.5 + math.sin(a) * rr * 0.4, 1.0 + 0.6 * i % 3), rr * 0.55 * max(0.1, 1 - boom), [(255, 180, 40), (255, 100, 20), (255, 230, 120)][i % 3], flag=EMIT | NOFOG)
    img = render(cam, act, world=False, bg=((40, 40, 50), (60, 60, 70)), t=t)
    if tr - 0.2 <= t < tx - 0.1:
        img = label(img, ['"RECEIPT?"'], y=int(RH * 0.2), col=(255, 255, 255))
    if t >= tx and boom < 0.12: img = cv2.addWeighted(img, 0.2, np.full_like(img, 255), 0.8, 0)
    return img

def sc_state(t, lt_, u):
    s0, e0 = span("04_state"); tb = W("block", s0 + 0.6, e0 - 1.0); ts = W("state", tb + 0.3, e0 - 0.2)
    if t < ts - 0.15:
        hgt = 18 if t < tb - 0.1 else 60
        cam = Cam((-hgt * 0.6, -hgt * 0.9, hgt), (0, 0, 0), 46)
        def act(m):
            m.quad([(-200, -200, 0), (200, -200, 0), (200, 200, 0), (-200, 200, 0)], (70, 72, 78), (0, 0, 1))
            for x in range(-120, 121, 30):
                m.quad([(x - 3, -200, 0.01), (x + 3, -200, 0.01), (x + 3, 200, 0.01), (x - 3, 200, 0.01)], (40, 40, 44), (0, 0, 1))
            r = random.Random(2)
            for bx in range(-105, 106, 30):
                for by in range(-105, 106, 30):
                    if bx == 15 and by == 15: continue
                    h = r.uniform(3, 12); cuboid(m, T(bx, by, 0), (18, 18, h), r.choice([(150, 140, 130), (120, 130, 150), (170, 160, 140)]), (0, 0, h / 2))
            cuboid(m, T(0, 0, 0), (14, 10, 4), (230, 226, 220), (0, 0, 2)); cuboid(m, T(0, -5.05, 3.2), (14, 0.1, 0.8), (200, 20, 30), (0, 0, 0))
            path = [(0, -5.5)] + [(x, -7.5) for x in range(1, 9)] + [(9, y) for y in range(-7, 9)] + [(x, 9) for x in range(8, -10, -1)] + [(-9, y) for y in range(8, -30, -1)] + [(x, -30) for x in range(-8, 60)]
            for i, (px_, py) in enumerate(path[::1]):
                c = BOXC[i % len(BOXC)]
                cuboid(m, T(px_, py, 0), (0.35, 0.35, 0.9), c, (0, 0, 0.45)); w.sph(m, T(px_, py, 1.05), 0.17, (214, 164, 120))
        return render(cam, act, world=False, bg=((150, 190, 240), (230, 240, 250)), t=t)
    im = Image.new("RGB", (RW, RH), (40, 90, 160)); d = ImageDraw.Draw(im)
    poly = [(180, 160), (840, 160), (840, 560), (620, 560), (620, 860), (180, 860)]
    d.polygon(poly, fill=(220, 200, 150), outline=(255, 255, 255), width=6)
    pts = []; r = random.Random(5); x, y = 300, 260
    for k in range(40):
        x = min(820, max(200, x + r.uniform(-20, 40))); y = min(840, max(180, y + r.uniform(-10, 22))); pts.append((x, y))
    p = min(1, (t - ts + 0.15) / 0.9)
    shown = pts[:max(2, int(len(pts) * p))]
    d.line(shown, fill=(200, 20, 30), width=10)
    d.rectangle([280, 240, 320, 280], fill=(200, 20, 30))
    d.text((RW // 2, 930), "LINE LENGTH: 1 STATE", font=FBOO[1], fill=(255, 255, 255), stroke_width=6, stroke_fill=(10, 10, 10), anchor="mm")
    return np.asarray(im)

def necktie(m, M):
    cuboid(m, M, (0.08, 0.02, 0.08), (30, 40, 110), (0, 0, 0)); cuboid(m, M, (0.1, 0.02, 0.55), (30, 40, 110), (0, 0, -0.32))

def sc_tie(t, lt_, u):
    s0, e0 = span("05_tie"); tt_ = W("trying", s0 + 2.0, e0 - 1.0)
    jumbo("PIT 13  BAL 13", "2041  STILL TIED")
    if t < tt_ - 0.2:
        cam = Cam((7, 32 + 2 * u, 2.6), (0, 42, 2.6), 54)
        def act(m):
            lines_of_scrimmage(m, old=True)
            for i in range(14): w.person(m, SHOPPERS[i % len(SHOPPERS)], 9 + i * 0.9, 36.5, -math.pi / 2, t * 9 + i, "run" if i % 3 else "stand")
        return render(cam, act, line=False, los=True, flash=8, t=t)
    cam = Cam((1.6, 37.4, 1.6), (0, 40.2, 1.5), 36)
    def act(m):
        lines_of_scrimmage(m, old=True)
        w.person(m, "ref", 0.0, 41.0, math.pi, 0, "stand")
        w.person(m, "dude", 0.0, 39.9, 0, 0, "reach"); necktie(m, T(0.0, 40.35, 1.4))
        for i in range(5): w.person(m, SHOPPERS[i], 0.2 * math.sin(i), 38.8 - i * 1.0, 0, 0, "stand")
    img = render(cam, act, line=False, los=True, flash=6, t=t)
    return label(img, ["RETURN: 1 TIE", "NO RECEIPT"], y=int(RH * 0.12))

SCENES = {"00a_open": sc_open, "01_beard": sc_beard, "02_mom": sc_mom, "03_receipt": sc_receipt, "04_state": sc_state, "05_tie": sc_tie}

def hud(k, t, lt_, u):
    H = {"00a_open": (["BREAKING", "RETURN LINE"], (1,), True), "01_beard": (["AIR FRYER", "GUY"], (1,), True),
         "02_mom": (["RETURNING", "WIFE'S MOM"], (1,), True), "03_receipt": (["THE FRONT", "RECEIPT?"], (1,), True),
         "04_state": (["LINE", "LENGTH"], (1,), True), "05_tie": (["2041", "STILL TIED"], (1,), True)}
    hd, hl, live = H[k]; return None, hd, hl, live

def frame78(t):
    k = px.which(t); s0 = SPANS[k][0]; lt_ = t - s0
    i = LINES.index(k); u = lt_ / max(0.1, nxt(k) - s0)
    sc = SCENES[k](t, lt_, u)
    slow, head, hl, live = hud(k, t, lt_, u)
    im = px.bg(); d = ImageDraw.Draw(im); d.fontmode = "1"
    box(d, 3, 54, 176, 225, px.INK, px.GREY)
    px.badge(d, slow); px.header(d, head, hl); px.captions(d, t)
    big = cv2.resize(np.asarray(im), (1080, 1920), interpolation=cv2.INTER_NEAREST).copy()
    s = shake_zoom(grade(sc, t), t)
    if lt_ < 0.06 and i > 0: s = cv2.addWeighted(s, 0.45, np.full_like(s, 255), 0.55, 0)
    big[OY:OY + RH, OX:OX + RW] = s
    if live:
        ov = Image.new("RGBA", (180, 320), (0, 0, 0, 0)); od = ImageDraw.Draw(ov); od.fontmode = "1"
        px.rect(od, 7, 57, 41, 66, (6, 8, 18, 200))
        if int(t * 2) % 2: od.ellipse([9, 59, 13, 63], fill=px.RED)
        px.txt(od, (16, 58), "LIVE", px.WHITE)
        ovb = cv2.resize(np.asarray(ov), (1080, 1920), interpolation=cv2.INTER_NEAREST); al = ovb[..., 3:4].astype(np.float32) / 255
        big = (big * (1 - al) + ovb[..., :3] * al).astype(np.uint8)
    return chaos_post(big, t)

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for tt in sys.argv[3].split(","):
        Image.fromarray(frame78(float(tt))).resize((360, 640), Image.LANCZOS).save(f"{out}/s_{float(tt):05.2f}.png")
