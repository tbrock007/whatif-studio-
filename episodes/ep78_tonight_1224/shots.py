"""CLANK LEAGUE NEWS TONIGHT shot library.

A story is a list of shots. Each shot starts on a word of the narration and acts out what that
words says, the way a late night highlight show cuts from the desk to the play.

  "shots": [
    {"action": "desk", "box": ["QB CHANGE", "ATL"]},                                  # first shot: no "at"
    {"at": "benched", "action": "fb_bench", "cam": "side", "home": ["red", "black"], "labels": {"player": "DALTON"}},
    {"at": "Jones", "action": "fb_sub_in", "cam": "behind", "labels": {"player": "JONES"}, "fx": {"stamp": "QB #4"}},
    {"at": "Santa", "action": "fb_warmup", "who": "santa", "cam": "tight", "fx": {"stamp": "QB #5"}}
  ]

shot keys
  at      word in the story text where the shot starts (first shot may omit it)
  action  one of ACTIONS (python3 shots.py lists them with their slots)
  cam     wide tight low high side behind front push orbit dolly overhead (default per action)
  home / away   team colors: [primary, secondary] by name (see COLORS) or [r,g,b]
  who     kind for the hero in actions that take one (santa, anchor, doc, coach, ref, horse...)
  hit     word where the key moment lands (ball in, puck in, pen down); default 0.9 s into the shot
  labels  {slot: "NAME"} floating name tags on the actors
  n       repeats for count actions (bb_three, bb_free_throw, fb_warmup, mlb_homer)
  fx      overlays: stamp "TEXT" (slams in at hit) | counter {"to": 20, "label": "THREES"} | boos 1 | cheer 1
          confetti 1 | flashes 1 | replay 1 | bug ["DET 127", "OKC 117"] | lower "HEADLINE" | circle "slot"
          clock "0.0" | sign "TEXT" (crowd sign) | text "BIG CARD TEXT"
  box     desk only: [title, sub] for the over the shoulder box
  args    legacy stage args when action is stage:<old stage name>
"""
import math, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import world128 as w
from r64 import Cam, T, RX, RY, RZ, cuboid, EMIT, RW, RH, ease

FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
_F = {}
def F(z):
    z = max(8, int(z))
    if z not in _F: _F[z] = ImageFont.truetype(FB, z)
    return _F[z]

R = {}                       # injected by tonight_scenes: render, jumbo, legacy stages, word lookup
def init(**kw): R.update(kw)

COLORS = {"red": (190, 30, 36), "black": (28, 28, 32), "navy": (20, 36, 90), "blue": (0, 90, 170), "royal": (40, 70, 200),
          "sky": (110, 180, 240), "green": (0, 122, 62), "kelly": (40, 160, 70), "gold": (214, 174, 56), "yellow": (250, 210, 40),
          "orange": (240, 110, 20), "purple": (76, 40, 140), "teal": (0, 130, 140), "silver": (170, 174, 180), "white": (238, 238, 234),
          "maroon": (120, 24, 40), "brown": (100, 60, 30), "pink": (240, 120, 170), "grey": (110, 110, 120), "cream": (236, 226, 200)}
SKINS = [(214, 164, 120), (150, 100, 70), (190, 140, 100), (110, 72, 50)]
def C(c, dflt=(190, 30, 36)):
    if c is None: return dflt
    if isinstance(c, str): return COLORS.get(c.lower(), dflt)
    return tuple(int(v) for v in c)

_KC = {}
def kind(sport, cols, i=0, role=""):
    """register a team look for a sport and return its KINDS key"""
    c1, c2 = C(cols[0] if cols else None), C(cols[1] if cols and len(cols) > 1 else "white", (238, 238, 234))
    key = f"_{sport}{role}_{c1}_{c2}_{i % 4}"
    if key in _KC: return key
    sk = SKINS[i % 4]
    if sport == "fb":
        k = dict(skin=sk, shirt=c1, pants=c2, sock=c1, shoe=(20, 20, 22), helmet=c1, pads=True, glove=c2, stripe=c2)
    elif sport == "bb":
        k = dict(skin=sk, shirt=c1, pants=c1, sock=(240, 240, 240), shoe=c2)
    elif sport == "hk":
        k = dict(skin=sk, shirt=c1, pants=(24, 24, 30), sock=c1, shoe=(20, 20, 22), helmet=c1, pads=True, glove=c2, stripe=c2, wide=1.35 if role == "g" else 1.05)
    elif sport == "mlb":
        k = dict(skin=sk, shirt=c2, pants=c2, sock=c1, shoe=(20, 20, 22), cap=c1)
    elif sport == "soc":
        k = dict(skin=sk, shirt=c1, pants=(240, 240, 240), sock=c1, shoe=(20, 20, 22))
    elif sport == "suit":
        k = dict(skin=sk, shirt=c1, pants=c1, sock=(30, 30, 30), shoe=(20, 20, 20), hair=(50, 34, 22))
    else:
        k = dict(skin=sk, shirt=c1, pants=c2, sock=c1, shoe=(20, 20, 22))
    w.KINDS[key] = k; _KC[key] = 1
    return key

def yaw_to(dx, dy): return math.atan2(-dx, dy)
def lerp(a, b, f): return tuple(a[i] + (b[i] - a[i]) * f for i in range(len(a)))
def clamp01(x): return max(0.0, min(1.0, x))
def arc(p0, p1, f, h):
    p = lerp(p0, p1, f); return (p[0], p[1], p[2] + 4 * h * f * (1 - f))

# ---------------------------------------------------------------- props
def ball_bb(m, p, r=0.13): w.sph(m, T(*p), r, (230, 110, 30))
def ball_fb(m, p, yaw=0.0): w.football(m, T(*p) @ RZ(yaw) @ RX(0.3), 0.55)
def ball_base(m, p): w.sph(m, T(*p), 0.05, (245, 245, 245))
def ball_soc(m, p): w.sph(m, T(*p), 0.12, (245, 245, 245)); w.sph(m, T(*p), (0.05, 0.05, 0.125), (20, 20, 20))
def puck(m, p): w.frus(m, T(p[0], p[1], 0.01), 0.04, 0.04, 0.025, (14, 14, 16), caps=True)
def stick(m, Hd): cuboid(m, Hd, (0.03, 0.03, 1.2), (150, 110, 60), (0, 0.05, -0.5)); cuboid(m, Hd, (0.05, 0.3, 0.06), (40, 40, 40), (0, 0.18, -1.1))
def bat(m, Hd): w.frus(m, Hd, 0.02, 0.04, 0.85, (190, 150, 90), (0, 0, -0.85))
def pen(m, Hd): cuboid(m, Hd, (0.015, 0.015, 0.14), (20, 20, 30), (0, 0.03, -0.07))
def cup(m, M, s=1.0):
    gold = (240, 196, 40)
    w.frus(m, M, 0.1 * s, 0.14 * s, 0.15 * s, gold, caps=True); w.frus(m, M @ T(0, 0, 0.15 * s), 0.03 * s, 0.03 * s, 0.2 * s, gold)
    w.frus(m, M @ T(0, 0, 0.35 * s), 0.08 * s, 0.22 * s, 0.32 * s, gold, caps=True)
    for sx in (-1, 1): w.sph(m, M @ T(sx * 0.24 * s, 0, 0.55 * s), (0.04 * s, 0.03 * s, 0.09 * s), gold)
def bucket(m, M, col=(240, 110, 20)): w.frus(m, M, 0.2, 0.24, 0.42, col, caps=True)
def horse(m, M, ph=0.0):
    br = (120, 80, 50)
    w.sph(m, M @ T(0, 0, 1.25), (0.35, 0.8, 0.35), br)
    for sx in (-0.2, 0.2):
        for sy in (-0.55, 0.55): w.frus(m, M @ T(sx, sy, 0), 0.07, 0.06, 1.0, br, (0, 0, 0));
    w.frus(m, M @ T(0, 0.7, 1.4) @ RX(-0.6), 0.14, 0.12, 0.6, br); w.sph(m, M @ T(0, 1.05, 1.9), (0.13, 0.3, 0.14), br)
    cuboid(m, M @ T(0, 0.55, 1.75), (0.05, 0.4, 0.3), (40, 26, 16), (0, 0, 0))

# ---------------------------------------------------------------- venues (world=False unless football)
def _crowd(m, xs, y_of_row, z_of_row, rows, cols, seed=3, along="x"):
    r = random.Random(seed)
    for row in range(rows):
        for k in range(len(xs)):
            x = xs[k] + r.uniform(-0.2, 0.2)
            if along == "x": p = (x, y_of_row(row), z_of_row(row))
            else: p = (y_of_row(row), x, z_of_row(row))
            w.sph(m, T(*p), 0.3, r.choice(cols))

def court(m, home=("blue", "red")):
    m.quad([(-40, -40, -0.01), (40, -40, -0.01), (40, 40, -0.01), (-40, 40, -0.01)], (24, 24, 32), (0, 0, 1))
    m.quad([(-7.5, -14, 0), (7.5, -14, 0), (7.5, 14, 0), (-7.5, 14, 0)], (186, 132, 78), (0, 0, 1))
    pc = C(home[0] if home else None, (0, 90, 170))
    for s in (-1, 1):
        y0, y1 = s * 14, s * 8.2
        m.quad([(-2.45, min(y0, y1), 0.005), (2.45, min(y0, y1), 0.005), (2.45, max(y0, y1), 0.005), (-2.45, max(y0, y1), 0.005)], pc, (0, 0, 1))
        cy = s * 12.4
        for a in range(48):                                           # three point arc
            th = -math.pi / 2 + math.pi * a / 47; x, y = 6.75 * math.sin(th), cy - s * 6.75 * math.cos(th)
            if abs(y) <= 14 and abs(x) < 6.7: cuboid(m, T(x, y, 0.006), (0.2, 0.2, 0.004), (245, 245, 245), (0, 0, 0))
        hoop(m, s)
    for a in range(36): cuboid(m, T(1.8 * math.cos(a * 0.1745), 1.8 * math.sin(a * 0.1745), 0.006), (0.14, 0.14, 0.004), (245, 245, 245), (0, 0, 0))
    cuboid(m, T(0, 0, 0.006), (15, 0.08, 0.004), (245, 245, 245), (0, 0, 0))
    for sx in (-1, 1):
        for row in range(6): cuboid(m, T(sx * (10 + row * 1.1), 0, row * 0.7), (1.1, 34, 0.7), (40, 40, 52), (0, 0, 0.35))
        _crowd(m, list(np.arange(-15, 15, 1.2)), lambda r_: sx * (10 + r_ * 1.1), lambda r_: r_ * 0.7 + 1.0, 6,
               [pc, (240, 240, 240), C(home[1] if home and len(home) > 1 else "white"), (214, 164, 120), (150, 100, 70)], seed=4 + sx, along="y")
    for y in (-8, 0, 8): w.sph(m, T(0, y, 11), (3, 0.8, 0.2), (255, 246, 220), flag=EMIT)

def hoop(m, s, shake=0.0):
    by = s * 13.2
    cuboid(m, T(0, s * 14.6, 0), (0.4, 0.4, 3.9), (60, 60, 66), (0, 0, 1.95))
    cuboid(m, T(0, (by + s * 14.6) / 2, 3.7), (0.2, abs(14.6 - 13.2), 0.2), (60, 60, 66), (0, 0, 0))
    cuboid(m, T(shake * 0.5, by, 3.45), (1.8, 0.06, 1.05), (240, 240, 240), (0, 0, 0))
    cuboid(m, T(shake * 0.5, by - s * 0.02, 3.25), (0.6, 0.02, 0.45), (200, 40, 40), (0, 0, 0))
    rx, ry = shake, s * 12.42
    for a in range(12):
        an = a * math.pi / 6; cuboid(m, T(rx + 0.23 * math.cos(an), ry + 0.23 * math.sin(an), 3.05) @ RZ(an), (0.05, 0.13, 0.03), (240, 110, 20), (0, 0, 0))
    w.frus(m, T(rx, ry, 2.65), 0.15, 0.22, 0.4, (245, 245, 245), (0, 0, 0))
RIM = lambda s: (0.0, s * 12.42, 3.08)

def rink(m, home=("navy", "white")):
    m.quad([(-60, -60, -0.01), (60, -60, -0.01), (60, 60, -0.01), (-60, 60, -0.01)], (20, 22, 30), (0, 0, 1))
    m.quad([(-13, -30, 0), (13, -30, 0), (13, 30, 0), (-13, 30, 0)], (128, 142, 162), (0, 0, 1))
    for y, c, wd in ((0, (200, 30, 40), 0.3), (-7.6, (30, 60, 170), 0.3), (7.6, (30, 60, 170), 0.3), (-26.6, (200, 30, 40), 0.06), (26.6, (200, 30, 40), 0.06)):
        cuboid(m, T(0, y, 0.004), (26, wd, 0.004), c, (0, 0, 0))
    for a in range(30): cuboid(m, T(4.5 * math.cos(a * 0.21), 4.5 * math.sin(a * 0.21), 0.005), (0.08, 0.08, 0.004), (30, 60, 170), (0, 0, 0))
    for s in (-1, 1):
        m.quad([(-1.8, s * 26.6, 0.006), (1.8, s * 26.6, 0.006), (1.8, s * 24.8, 0.006), (-1.8, s * 24.8, 0.006)], (120, 170, 230), (0, 0, 1))
        net(m, s)
        for sx in (-1, 1): cuboid(m, T(sx * 13.1, 0, 0), (0.2, 60, 1.1), (245, 245, 245), (0, 0, 0.55))
        cuboid(m, T(0, s * 30.1, 0), (26.4, 0.2, 1.1), (245, 245, 245), (0, 0, 0.55))
        cuboid(m, T(0, s * 30.1, 0.05), (26.4, 0.22, 0.15), (240, 214, 40), (0, 0, 0))
    pc = C(home[0] if home else None, (20, 36, 90))
    for sx in (-1, 1):
        for row in range(6): cuboid(m, T(sx * (14.5 + row * 1.1), 0, row * 0.8), (1.1, 64, 0.8), (40, 40, 52), (0, 0, 0.4))
        _crowd(m, list(np.arange(-30, 30, 1.3)), lambda r_: sx * (14.5 + r_ * 1.1), lambda r_: r_ * 0.8 + 1.1, 6,
               [pc, (240, 240, 240), (214, 164, 120), (150, 100, 70), (200, 30, 40)], seed=7 + sx, along="y")
    for y in (-15, 0, 15): w.sph(m, T(0, y, 14), (4, 1, 0.2), (255, 250, 240), flag=EMIT)

def net(m, s, light=False):
    y = s * 26.6; red = (210, 30, 30)
    for sx in (-0.92, 0.92): w.frus(m, T(sx, y, 0), 0.03, 0.03, 1.22, red, (0, 0, 0))
    w.frus(m, T(-0.92, y, 1.22) @ RY(math.pi / 2), 0.03, 0.03, 1.84, red, (0, 0, 0))
    for k in range(9):                                                    # mesh as a lattice so the goalie shows through
        x = -0.92 + k * 0.23; w.frus(m, T(x, y, 1.22) @ RX(s * (math.pi - 0.69)), 0.008, 0.008, 1.57, (235, 235, 235), (0, 0, 0))
    for k in range(6):
        f = k / 5; cuboid(m, T(0, y + s * 1.0 * (1 - f), 1.22 * f), (1.84, 0.015, 0.015), (235, 235, 235), (0, 0, 0))
    lc = (255, 40, 40) if light else (90, 20, 20)
    w.sph(m, T(0, y + s * 3.6, 1.6), 0.18, lc, flag=EMIT if light else 0)
NET = lambda s: (0.0, s * 26.9, 0.5)

def diamond(m, home=("navy", "white")):
    m.quad([(-90, -30, -0.01), (90, -30, -0.01), (90, 120, -0.01), (-90, 120, -0.01)], (60, 130, 60), (0, 0, 1))
    m.quad([(0, -2, 0.003), (21, 19, 0.003), (0, 40, 0.003), (-21, 19, 0.003)], (176, 124, 80), (0, 0, 1))
    m.quad([(0, 4, 0.006), (15, 19, 0.006), (0, 34, 0.006), (-15, 19, 0.006)], (66, 140, 66), (0, 0, 1))
    w.frus(m, T(0, 18.4, 0), 2.7, 2.4, 0.25, (176, 124, 80), caps=True)
    for p in ((19.4, 19.4), (0, 38.8), (-19.4, 19.4)): cuboid(m, T(p[0] * 0.7, p[1] * 0.5 + (0 if p[1] < 30 else 19.4 * 0), 0.05), (0.4, 0.4, 0.08), (250, 250, 250), (0, 0, 0))
    cuboid(m, T(0, 0, 0.02), (0.45, 0.45, 0.03), (250, 250, 250), (0, 0, 0))
    for a in range(40):
        th = -0.8 + 1.6 * a / 39; x, y = 110 * math.sin(th), 110 * math.cos(th) - 8
        cuboid(m, T(x, y, 0) @ RZ(-th), (9, 0.5, 3.2), (20, 70, 40), (0, 0, 1.6))
    pc = C(home[0] if home else None, (20, 36, 90))
    for row in range(8):
        cuboid(m, T(0, -12 - row * 1.2, row * 0.9), (80, 1.2, 0.9), (40, 40, 52), (0, 0, 0.45))
    _crowd(m, list(np.arange(-38, 38, 1.4)), lambda r_: -12 - r_ * 1.2, lambda r_: r_ * 0.9 + 1.2, 8, [pc, (240, 240, 240), (214, 164, 120), (150, 100, 70)], seed=9)

def pitch(m, home=("red", "white")):
    m.quad([(-80, -80, -0.01), (80, -80, -0.01), (80, 80, -0.01), (-80, 80, -0.01)], (24, 24, 32), (0, 0, 1))
    for k in range(10): m.quad([(-34, -52 + k * 10.4, 0), (34, -52 + k * 10.4, 0), (34, -52 + (k + 1) * 10.4, 0), (-34, -52 + (k + 1) * 10.4, 0)], (54, 140, 60) if k % 2 else (64, 154, 70), (0, 0, 1))
    for y in (-52, 0, 52): cuboid(m, T(0, y, 0.005), (68, 0.12, 0.004), (245, 245, 245), (0, 0, 0))
    for s in (-1, 1):
        for x in (-20, 20): cuboid(m, T(x, s * 44, 0.005), (0.12, 16, 0.004), (245, 245, 245), (0, 0, 0))
        cuboid(m, T(0, s * 36, 0.005), (40, 0.12, 0.004), (245, 245, 245), (0, 0, 0))
        for x in (-3.66, 3.66): w.frus(m, T(x, s * 52, 0), 0.06, 0.06, 2.44, (250, 250, 250), (0, 0, 0))
        cuboid(m, T(0, s * 52, 2.44), (7.4, 0.1, 0.1), (250, 250, 250), (0, 0, 0))
        m.quad([(-3.66, s * 54, 0), (3.66, s * 54, 0), (3.66, s * 52, 2.44), (-3.66, s * 52, 2.44)], (235, 235, 235), (0, -s, 0.5))
    pc = C(home[0] if home else None)
    for sx in (-1, 1):
        for row in range(7): cuboid(m, T(sx * (38 + row * 1.2), 0, row * 0.9), (1.2, 110, 0.9), (40, 40, 52), (0, 0, 0.45))
        _crowd(m, list(np.arange(-52, 52, 1.4)), lambda r_: sx * (38 + r_ * 1.2), lambda r_: r_ * 0.9 + 1.2, 7, [pc, (240, 240, 240), (214, 164, 120), (150, 100, 70)], seed=11 + sx, along="y")
GOAL = lambda s: (0.0, s * 52.5, 1.2)

def studio(m, t=0.0, desk_col=(190, 30, 36)):
    m.quad([(-12, 6, -2), (12, 6, -2), (12, 6, 10), (-12, 6, 10)], (16, 30, 70), (0, -1, 0))
    r = random.Random(2)
    for k in range(16):
        x = -9 + k * 1.2; h = r.uniform(1.5, 5)
        cuboid(m, T(x, 5.8, 0), (1.0, 0.2, h), (24, 40, 90), (0, 0, h / 2))
        for j in range(int(h / 0.6)):
            if r.random() < 0.5: w.sph(m, T(x + r.uniform(-0.3, 0.3), 5.65, 0.4 + j * 0.6), 0.06, (255, 220, 120), flag=EMIT)
    m.quad([(-12, -6, 0), (12, -6, 0), (12, 6, 0), (-12, 6, 0)], (30, 30, 40), (0, 0, 1))
    cuboid(m, T(0, 0.6, 0), (3.4, 0.9, 0.9), desk_col, (0, 0, 0.45)); cuboid(m, T(0, 0.6, 0.9), (3.6, 1.1, 0.08), (230, 230, 235), (0, 0, 0))
    cuboid(m, T(0, 0.14, 0.45), (3.0, 0.02, 0.4), (255, 214, 20), (0, 0, 0), EMIT)

def room(m, wall=(60, 64, 84), floor=(90, 70, 56)):
    m.quad([(-10, -10, 0), (10, -10, 0), (10, 10, 0), (-10, 10, 0)], floor, (0, 0, 1))
    m.quad([(-10, 4, 0), (10, 4, 0), (10, 4, 6), (-10, 4, 6)], wall, (0, -1, 0))
    m.quad([(-4, -10, 0), (-4, 10, 0), (-4, 10, 6), (-4, -10, 6)], tuple(int(c * 0.85) for c in wall), (1, 0, 0))
    w.sph(m, T(0, 0, 5.5), (2, 2, 0.1), (255, 246, 220), flag=EMIT)

def presser_set(m, home=("navy", "white")):
    room(m, wall=(30, 34, 50), floor=(40, 40, 50))
    c1, c2 = C(home[0] if home else None, (20, 36, 90)), C(home[1] if home and len(home) > 1 else "white")
    for i in range(10):
        for j in range(4): cuboid(m, T(-4.5 + i, 3.95, 0.5 + j * 1.0), (0.96, 0.04, 0.96), c1 if (i + j) % 2 else c2, (0, 0, 0))
    cuboid(m, T(0, 1.5, 0), (0.8, 0.5, 1.15), (30, 30, 40), (0, 0, 0.575)); cuboid(m, T(0, 1.3, 0.8), (0.6, 0.02, 0.3), c1, (0, 0, 0))
    for k in range(3): w.frus(m, T(-0.1 + k * 0.1, 1.3, 1.15) @ RX(-0.6), 0.01, 0.01, 0.35, (20, 20, 20)); w.sph(m, T(-0.1 + k * 0.1, 1.1, 1.45), 0.03, (20, 20, 20))

def locker_set(m, home=("navy", "white")):
    room(m, wall=(50, 54, 70), floor=(70, 70, 80))
    c1 = C(home[0] if home else None, (20, 36, 90))
    for i in range(8):
        x = -4 + i * 1.0
        cuboid(m, T(x, 3.6, 0), (0.92, 0.7, 2.2), (34, 36, 46), (0, 0, 1.1)); cuboid(m, T(x, 3.24, 1.9), (0.8, 0.02, 0.25), c1, (0, 0, 0))
    cuboid(m, T(0, 2.4, 0.4), (8, 0.45, 0.08), (150, 110, 70), (0, 0, 0))
    for x in (-3.5, 3.5): cuboid(m, T(x, 2.4, 0), (0.08, 0.3, 0.4), (60, 60, 60), (0, 0, 0.2))

def office_set(m):
    room(m, wall=(90, 80, 70), floor=(70, 50, 40))
    cuboid(m, T(0, 1.2, 0), (2.4, 1.1, 0.75), (90, 56, 30), (0, 0, 0.375)); cuboid(m, T(0, 1.2, 0.75), (2.5, 1.2, 0.05), (110, 70, 40), (0, 0, 0))
    cuboid(m, T(0.2, 1.0, 0.78), (0.4, 0.5, 0.01), (250, 250, 250), (0, 0, 0))
    for x in (-3, 3): cuboid(m, T(x, 3.9, 2.4), (1.2, 0.05, 0.9), (60, 90, 140), (0, 0, 0))

def chair(m, x, y, yaw, col=(110, 60, 40)):
    M = T(x, y, 0) @ RZ(yaw)
    cuboid(m, M, (0.6, 0.6, 0.45), col, (0, 0, 0.225)); cuboid(m, M, (0.6, 0.12, 0.6), col, (0, -0.3, 0.75))

def couch(m, x, y, yaw, col=(120, 60, 50)):
    M = T(x, y, 0) @ RZ(yaw)
    cuboid(m, M, (1.9, 0.8, 0.45), col, (0, 0, 0.225)); cuboid(m, M, (1.9, 0.2, 0.55), col, (0, -0.35, 0.72))
    for sx in (-0.9, 0.9): cuboid(m, M, (0.18, 0.8, 0.3), col, (sx, 0, 0.6))

def uprights(m, y, col=(250, 214, 40)):
    s = 1 if y > 50 else -1
    w.frus(m, T(0, y + s * 1.5, 0), 0.12, 0.12, 3.0, col, (0, 0, 0)); cuboid(m, T(0, y + s * 0.7, 3.0), (0.12, 1.6, 0.12), col, (0, 0, 0))
    cuboid(m, T(0, y, 3.0), (5.6, 0.12, 0.12), col, (0, 0, 0))
    for x in (-2.8, 2.8): w.frus(m, T(x, y, 3.0), 0.07, 0.07, 9.0, col, (0, 0, 0))

def bench(m, x, y0, y1, col=(60, 60, 70)):
    cuboid(m, T(x, (y0 + y1) / 2, 0.45), (0.5, abs(y1 - y0), 0.08), col, (0, 0, 0))
    for y in np.arange(min(y0, y1), max(y0, y1), 3): cuboid(m, T(x, y, 0), (0.08, 0.08, 0.45), (40, 40, 40), (0, 0, 0.22))

# ---------------------------------------------------------------- actions
# each action: (venue, sport, fn(m, tt, hit, a, S) -> None, focus point, heading, default cam)
#   tt = seconds since shot start, hit = seconds to the key moment, S = dict of named slots (world xyz) for labels/circles
#   fn may set S["_flash"]=True or S["_light"] for venue effects.
ACTIONS = {}
def action(name, venue, sport, focus, heading=0.0, cam="wide", slots=(), desc=""):
    def deco(fn):
        ACTIONS[name] = dict(venue=venue, sport=sport, fn=fn, focus=focus, heading=heading, cam=cam, slots=slots, desc=desc); return fn
    return deco

def team(a, side="home", i=0, role="", sport=None):
    return kind(sport or a["_sport"], a.get(side) or (["red", "white"] if side == "home" else ["white", "navy"]), i, role)

def hero(a, sport, i=0):
    wh = a.get("who")
    if wh and wh in w.KINDS: return wh
    return team(a, "home", i, sport=sport)

def run_pos(p0, p1, f): return lerp(p0, p1, clamp01(f))

# ---- football (world stadium: field across x, length along y, LOS ~ y 40)
@action("fb_pass_td", "football", "fb", (6, 58, 1), 0.0, "side", ("qb", "wr"), "QB throws deep, receiver catches it in the end zone")
def _(m, tt, hit, a, S):
    qb = (0, 36 - min(tt, 0.6) * 4); wr0, wr1 = (10, 40), (12, 101)
    f = clamp01(tt / (hit + 0.1)); wr = run_pos(wr0, wr1, f * 0.98 + 0.02)
    w.person(m, team(a, "home", 0), qb[0], qb[1], 0, tt * 2, "throw" if tt < hit * 0.4 else "stand")
    w.person(m, team(a, "home", 1), wr[0], wr[1], 0 if tt < hit else math.pi, tt * 10, "run" if tt < hit else "up")
    for i, (x, y) in enumerate(((11, 46), (8, 52), (14, 60))):
        p = run_pos((x, y), (wr[0] - 1.5 + i, wr[1] - 3 - i * 1.5), clamp01(tt / (hit + 0.4)))
        w.person(m, team(a, "away", i), p[0], p[1], math.pi if tt < 0.2 else 0, tt * 10 + i, "run")
    for i in range(5): w.person(m, team(a, "home", 2 + i), -2 + i, 39.2, 0, 0, "stance" if tt < 0.2 else "stand")
    t0 = hit * 0.4
    if tt > t0:
        g = clamp01((tt - t0) / max(0.2, hit - t0)); bp = arc((qb[0], qb[1], 2.1), (wr1[0], wr1[1], 1.4), g, 7)
        if tt < hit: ball_fb(m, bp, yaw_to(wr1[0] - qb[0], wr1[1] - qb[1]))
    S.update(qb=(qb[0], qb[1], 2.3), wr=(wr[0], wr[1], 2.3), _focus=(wr[0] - 2, min(wr[1], 99) - 3, 1))

@action("fb_run_td", "football", "fb", (0, 70, 1), 0.0, "side", ("rb",), "running back breaks tackles and scores")
def _(m, tt, hit, a, S):
    f = clamp01(tt / (hit + 0.05)); rb = run_pos((0, 36), (3, 101), f)
    w.person(m, team(a, "home", 0), rb[0], rb[1], 0 if tt < hit else math.pi, tt * 11, "run" if tt < hit else "up", prop=lambda mm, Hd: w.football(mm, Hd @ T(0, 0.05, -0.05), 0.45))
    for i in range(5):
        ang = i * 1.1; dx, dy = 2.5 * math.cos(ang), 6 + i * 9
        dive = clamp01((rb[1] - dy - 30) / 3)
        if dive > 0: w.person(m, team(a, "away", i), dx + 1, dy + 34, 0, 0, "stand", base=T(dx + 1, dy + 34, 0.2) @ RZ(ang) @ RX(-1.4))
        else: w.person(m, team(a, "away", i), dx, dy + 34, math.pi, tt * 10, "run")
    S.update(rb=(rb[0], rb[1], 2.3), _focus=(rb[0], min(rb[1], 100), 1))

@action("fb_field_goal", "football", "fb", (0, 92, 2), math.pi, "behind", ("kicker",), "kick sails through (miss: 1 for wide right)")
def _(m, tt, hit, a, S):
    uprights(m, 110)
    k = (0, 78 - 1.5 * clamp01(0.3 - tt)); h = (0.6, 80)
    w.person(m, team(a, "home", 0), k[0], k[1], 0, tt * 6, "run" if tt < 0.3 else "stand")
    w.person(m, team(a, "home", 1), h[0], h[1], 0, 0, "huddle")
    for i in range(7): w.person(m, team(a, "home", 2 + i), -3 + i, 86.5, 0, 0, "stance")
    for i in range(7): w.person(m, team(a, "away", i), -3 + i + 0.5, 88, math.pi, tt * 8, "up" if tt > 0.3 else "stance")
    if tt > 0.3:
        g = clamp01((tt - 0.3) / max(0.2, hit - 0.3)); end = (4.5 if a.get("miss") else 0.0, 111, 4.2)
        ball_fb(m, arc((h[0], h[1], 0.3), end, g, 6), tt * 9)
    S.update(kicker=(k[0], k[1], 2.3), _focus=(0, 80 + 25 * clamp01((tt - 0.3) / max(0.2, hit - 0.3)), 2))
    S["_good"] = tt > hit and not a.get("miss")

@action("fb_sack", "football", "fb", (0, 36, 1), 0.0, "side", ("qb", "rusher"), "pass rusher gets home, QB goes down")
def _(m, tt, hit, a, S):
    qb = (0, 36 - min(tt, 0.7) * 3); f = clamp01(tt / hit); ru = run_pos((5, 41), (qb[0] + 0.5, qb[1] + 0.6), f)
    if tt < hit:
        w.person(m, team(a, "home", 0), qb[0], qb[1], 0, tt * 3, "throw", prop=lambda mm, Hd: w.football(mm, Hd, 0.45))
        w.person(m, team(a, "away", 0), ru[0], ru[1], yaw_to(qb[0] - ru[0], qb[1] - ru[1]), tt * 12, "run")
    else:
        w.person(m, team(a, "home", 0), qb[0], qb[1], 0, 0, "stand", base=T(qb[0], qb[1] - 0.6, 0.25) @ RX(1.45))
        w.person(m, team(a, "away", 0), qb[0] + 1.2, qb[1], math.pi / 2, tt * 8, "up")
    for i in range(5): w.person(m, team(a, "home", 1 + i), -2 + i, 38.8, 0, tt * 5 + i, "stance" if tt < 0.15 else "stand")
    for i in range(4): w.person(m, team(a, "away", 1 + i), -1.5 + i, 40.4, math.pi, tt * 5 + i, "stand")
    S.update(qb=(qb[0], qb[1], 2.3), rusher=(ru[0], ru[1], 2.3))

@action("fb_bench", "football", "fb", (30, 50, 1), -math.pi / 2, "behind", ("player", "coach"), "player walks off the field and sits on the bench")
def _(m, tt, hit, a, S):
    bench(m, 31.5, 44, 56); f = clamp01(tt / (hit + 0.01)); p = run_pos((26, 46.5), (31.6, 50), f)
    if tt < hit: w.person(m, team(a, "home", 0), p[0], p[1], yaw_to(1, 0.3), tt * 5, "run")
    else: w.person(m, team(a, "home", 0), 31.6, 50, -math.pi / 2, 0, "sit", z0=0.0)
    for i, y in enumerate((45, 47, 53, 55)): w.person(m, team(a, "home", 1 + i), 31.6, y, -math.pi / 2, 0, "sit")
    w.person(m, "coach" if "coach" in w.KINDS else team(a, "home", 5), 29.5, 52.5, math.pi / 2 + 0.3, 0, "pole")
    S.update(player=(p[0], p[1], 2.2), coach=(29.5, 52.5, 2.2))

@action("fb_sub_in", "football", "fb", (20, 50, 1), math.pi / 2, "behind", ("player",), "player runs from the sideline into the huddle")
def _(m, tt, hit, a, S):
    f = clamp01(tt / (hit + 0.4)); p = run_pos((30, 50), (3.5, 50), f)
    w.person(m, team(a, "home", 0), p[0], p[1], yaw_to(-1, 0), tt * 10, "run" if f < 1 else "huddle")
    for i in range(10):
        an = i / 10 * 2 * math.pi; w.person(m, team(a, "home", 1 + i), 1.4 * math.cos(an), 50 + 1.4 * math.sin(an), yaw_to(-math.cos(an), -math.sin(an)), 0, "huddle")
    S.update(player=(p[0], p[1], 2.3), _focus=(p[0] * 0.7, 50, 1))

@action("fb_warmup", "football", "fb", (31, 31.5, 1.2), -math.pi / 2, "behind", ("player",), "someone warms up throwing on the sideline (who: santa etc)")
def _(m, tt, hit, a, S):
    who = hero(a, "fb"); n = a.get("n", 3); per = 1.1; q = (tt % per) / per
    w.person(m, who, 31, 28, yaw_to(0, 1), q, "throw")
    w.person(m, team(a, "home", 3), 31, 35.5, math.pi, 0, "holdball" if q > 0.85 else "stand")
    if q > 0.6: ball_fb(m, arc((31, 28.4, 2.1), (31, 35.1, 1.4), (q - 0.6) / 0.4, 1.8), tt * 8)
    cuboid(m, T(33.5, 30, 0), (0.5, 0.5, 0.9), (240, 110, 20), (0, 0, 0.45))
    S.update(player=(31, 28, 2.3))

@action("fb_gatorade", "football", "fb", (30, 50, 1), -math.pi / 2, "tight", ("coach",), "players dump the bucket on the coach")
def _(m, tt, hit, a, S):
    w.person(m, "coach" if "coach" in w.KINDS else team(a, "home", 5), 30, 50, -math.pi / 2, 0, "stand" if tt < hit else "up")
    tip = clamp01((tt - hit + 0.3) / 0.3)
    for i, y in enumerate((49.2, 50.8)):
        w.person(m, team(a, "home", i), 29.0, y, -math.pi / 2 + math.pi, tt * 4, "reach")
        bucket(m, T(29.6, y + (0.4 if i == 0 else -0.4), 1.6 + 0.3 * tip) @ RY(-2.2 * tip), (240, 110, 20) if i == 0 else (40, 160, 230))
    if tt > hit - 0.1:
        r = random.Random(int(tt * 30))
        for k in range(60): w.sph(m, T(30 + r.uniform(-0.6, 0.6), 50 + r.uniform(-0.6, 0.6), r.uniform(0, 2.4)), 0.05, (250, 160, 40), flag=EMIT)
    S.update(coach=(30, 50, 2.3), _focus=(30, 50, 1.4))

@action("fb_celebrate", "football", "fb", (0, 104, 1), 0.0, "front", ("player",), "team mobs the end zone")
def _(m, tt, hit, a, S):
    for i in range(9):
        an = i * 0.7; r_ = 0.8 + (i % 3) * 0.7
        w.person(m, team(a, "home", i), r_ * math.cos(an), 104 + r_ * math.sin(an), yaw_to(-math.cos(an), -math.sin(an)), tt * 9 + i, "up", z0=0.25 * abs(math.sin(tt * 7 + i)))
    S.update(player=(0, 104, 2.4))

@action("fb_huddle", "football", "fb", (0, 40, 1), 0.0, "behind", ("qb",), "line of scrimmage, pre snap")
def _(m, tt, hit, a, S):
    for i in range(5): w.person(m, team(a, "home", i), -2 + i, 39.2, 0, 0, "stance")
    w.person(m, team(a, "home", 6), 0, 36, 0, 0, "stand")
    for i in range(7): w.person(m, team(a, "away", i), -3 + i, 41, math.pi, 0, "stance" if i % 2 else "stand")
    S.update(qb=(0, 36, 2.3))

@action("fb_kneel", "football", "fb", (0, 40, 1), 0.0, "behind", ("qb",), "victory formation kneel")
def _(m, tt, hit, a, S):
    k = clamp01(tt / hit)
    w.person(m, team(a, "home", 0), 0, 37, 0, 0, "stand", base=T(0, 37, -0.35 * k), prop=lambda mm, Hd: w.football(mm, Hd, 0.45))
    for i in range(5): w.person(m, team(a, "home", 1 + i), -2 + i, 39.2, 0, 0, "stance")
    for x in (-1.2, 1.2): w.person(m, team(a, "home", 7), x, 36, 0, 0, "stand")
    for i in range(6): w.person(m, team(a, "away", i), -2.5 + i, 41, math.pi, 0, "stand")
    S.update(qb=(0, 37, 2.2))

# ---- basketball (court along y, hoops at y = +-12.4)
@action("bb_three", "court", "bb", (0, 9, 1.8), 0.0, "behind", ("shooter",), "three pointer swishes; n repeats + counter fx")
def _(m, tt, hit, a, S):
    n = max(1, a.get("n", 1)); per = max(0.7, hit) if n > 1 else hit + 0.6
    q = tt % per if n > 1 else tt; i = int(tt // per) if n > 1 else 0
    spots = [(-6.2, 9.4), (0, 5.4), (6.2, 9.4), (-4.4, 6.9), (4.4, 6.9)]
    sp = spots[i % len(spots)]; up = clamp01(q / 0.25); rise = 0.45 * math.sin(math.pi * clamp01(q / 0.5))
    w.person(m, team(a, "home", 0), sp[0], sp[1], yaw_to(-sp[0], 12.4 - sp[1]), 0.0, "up" if q < 0.5 else "stand", z0=rise)
    df = (sp[0] * 0.8, sp[1] + 1.2); w.person(m, team(a, "away", 0), df[0], df[1], math.pi, q * 6, "up" if q < 0.4 else "reach")
    fl = per * 0.85 if n > 1 else hit
    if q > 0.2 and q < fl + 0.4:
        g = clamp01((q - 0.2) / max(0.2, fl - 0.2)); p0 = (sp[0], sp[1], 2.6 + rise); rim = RIM(1)
        bp = arc(p0, (rim[0], rim[1], rim[2] + 0.05), g, 2.4) if g < 1 else (rim[0], rim[1], rim[2] - 0.8 * clamp01((q - fl) / 0.3))
        ball_bb(m, bp)
    for k in range(3): w.person(m, team(a, "away", 1 + k), -3 + k * 3, 10.5, math.pi, tt * 4 + k, "reach")
    S.update(shooter=(sp[0], sp[1], 2.4), _focus=(sp[0] * 0.75, sp[1] + 1.2, 2.0), _made=int(tt // per) if n > 1 else (1 if tt > hit else 0))

@action("bb_dunk", "court", "bb", (0, 10, 2), 0.0, "side", ("dunker",), "player soars and throws it down")
def _(m, tt, hit, a, S):
    f = clamp01(tt / hit); p = run_pos((1.5, 4), (0, 11.7), f); z = 1.3 * math.sin(math.pi * clamp01((tt - hit + 0.5) / 0.7)) if tt > hit - 0.5 else 0
    hang = tt > hit and tt < hit + 0.7
    if hang: w.person(m, team(a, "home", 0), 0, 11.9, 0, 0, "up", z0=0.75)
    else: w.person(m, team(a, "home", 0), p[0], p[1], yaw_to(-p[0], 12.4 - p[1]), tt * 10, "run" if z < 0.1 else "up", z0=max(0, z))
    if tt < hit: ball_bb(m, (p[0] + 0.25, p[1] + 0.2, 1.2 + max(0, z) * 1.6 + (0.6 if z > 0 else 0)))
    else: ball_bb(m, (0, 12.42, max(0.15, 2.8 - 6 * (tt - hit))))
    w.person(m, team(a, "away", 0), -1.2, 10.8, math.pi, 0, "up" if z > 0 else "stand")
    S.update(dunker=(p[0], p[1], 2.4 + max(0, z)), _shake=0.06 * math.sin(tt * 60) if hang else 0)

@action("bb_free_throw", "court", "bb", (0, 7, 1.8), 0.0, "behind", ("shooter",), "free throws, n repeats")
def _(m, tt, hit, a, S):
    n = max(1, a.get("n", 1)); per = 1.0; q = tt % per if n > 1 else tt
    w.person(m, team(a, "home", 0), 0, 8.0, 0, 0, "up" if q < 0.35 else "stand")
    for k, x in enumerate((-2.6, 2.6, -2.6, 2.6)): w.person(m, team(a, "away" if k % 2 else "home", 1 + k), x, 10 + (k // 2) * 1.2, yaw_to(-x, 0), 0, "stand")
    g = clamp01((q - 0.25) / 0.55)
    if q > 0.25: ball_bb(m, arc((0, 8.2, 2.5), RIM(1), g, 1.4) if g < 1 else (0, 12.42, 3.0 - 2 * (q - 0.8)))
    S.update(shooter=(0, 8.0, 2.4), _made=int(tt // per) if n > 1 else (1 if tt > hit else 0))

@action("bb_buzzer", "court", "bb", (0, 2, 2), 0.0, "behind", ("shooter",), "half court heave at the buzzer, team mobs him")
def _(m, tt, hit, a, S):
    if tt < hit + 0.2:
        w.person(m, team(a, "home", 0), 0, -1, 0, 0, "up" if tt < 0.4 else "stand")
        g = clamp01((tt - 0.3) / max(0.3, hit - 0.3))
        if tt > 0.3: ball_bb(m, arc((0, -0.8, 2.6), RIM(1), g, 6))
    else:
        for i in range(7):
            an = i * 0.9; w.person(m, team(a, "home", i), 0.8 * math.cos(an), -1 + 0.8 * math.sin(an), an, tt * 9 + i, "up", z0=0.2 * abs(math.sin(tt * 8 + i)))
    S.update(shooter=(0, -1, 2.4), _focus=(0, 6 * clamp01(tt / hit), 2.4))

@action("bb_block", "court", "bb", (0, 10, 2), 0.0, "side", ("shooter", "blocker"), "big man swats the shot")
def _(m, tt, hit, a, S):
    w.person(m, team(a, "away", 0), 0, 9.5, 0, 0, "up", z0=0.4 * math.sin(math.pi * clamp01(tt / hit)))
    w.person(m, team(a, "home", 0), 0.2, 10.6, math.pi, 0, "up", z0=0.7 * math.sin(math.pi * clamp01(tt / (hit + 0.2))), scale=1.1)
    bp = (0.1, 9.9, 2.9) if tt < hit else (0.1 + 3 * (tt - hit), 9.9 - 6 * (tt - hit), max(0.13, 3.2 - 4 * (tt - hit)))
    ball_bb(m, bp)
    S.update(shooter=(0, 9.5, 2.4), blocker=(0.2, 10.6, 2.8))

@action("bb_bench_party", "court", "bb", (8.2, 0, 1.3), math.pi / 2, "front", ("player",), "bench goes wild")
def _(m, tt, hit, a, S):
    for i in range(7):
        y = -3 + i; jump = abs(math.sin(tt * 7 + i)) * 0.35
        w.person(m, team(a, "home", i), 8.2, y, -math.pi / 2, tt * 8 + i, "up", z0=jump)
    S.update(player=(8.2, 0, 2.3))

@action("bb_rim", "court", "bb", (0, 12.4, 3.0), 0.0, "tight", ("rim",), "close on the rim: shake 1, smoke 1, balls rain if n")
def _(m, tt, hit, a, S):
    S["_shake"] = (0.05 * math.sin(tt * 50) if a.get("shake", 1) else 0.0)
    n = a.get("n", 4)
    for k in range(n):
        q = (tt * 1.4 + k / max(1, n)) % 1.0; ball_bb(m, (0.3 * math.sin(k * 2.1), 12.42 - 2.5 * (1 - q) if q < 0.5 else 12.42, 3.5 + 2 * (0.5 - q) if q < 0.5 else 3.0 - 3 * (q - 0.5)))
    if a.get("smoke"):
        r = random.Random(int(tt * 12))
        for k in range(14): w.sph(m, T(r.uniform(-0.3, 0.3), 12.42 + r.uniform(-0.3, 0.3), 3.1 + r.uniform(0, 1.2)), 0.12, (160, 160, 160))
    S.update(rim=(0, 12.42, 3.3))

# ---- hockey (rink along y, nets at y = +-26.6)
@action("hk_shootout", "rink", "hk", (0, 21, 1), 0.0, "behind", ("shooter", "goalie"), "skater dekes, puck slides five hole, goal light")
def _(m, tt, hit, a, S):
    f = clamp01(tt / hit); dk = 0.9 * math.sin(f * 7) * (1 - f)
    p = (dk, 12 + 12.5 * f)
    w.person(m, team(a, "home", 0), p[0], p[1], 0, tt * 6, "run" if tt < hit else ("up" if tt > hit + 0.25 else "stand"), bend=0.35, prop=stick)
    g_drop = clamp01((tt - hit + 0.25) / 0.2)
    w.person(m, team(a, "away", 0, "g", "hk"), -0.3 * g_drop, 25.9, math.pi, 0, "huddle", prop=stick)
    if tt < hit: puck(m, (p[0] + 0.2, p[1] + 0.9, 0))
    else: puck(m, (0, min(27.2, 25.6 + (tt - hit) * 5), 0))
    S.update(shooter=(p[0], p[1], 2.3), goalie=(0, 25.9, 2.2), _light=tt > hit, _focus=(0, 14 + 10 * f, 1))

@action("hk_slapshot", "rink", "hk", (0, 18, 1.2), 0.0, "behind", ("shooter", "goalie"), "big slapshot from the point, top corner")
def _(m, tt, hit, a, S):
    w.person(m, team(a, "home", 0), 4, 16, yaw_to(-4, 10.6), tt * 2, "swing", bend=0.3)
    w.person(m, team(a, "away", 0, "g", "hk"), 0, 25.9, math.pi, 0, "huddle", prop=stick)
    for k, (x, y) in enumerate(((-3, 22), (2, 23), (-1, 20))): w.person(m, team(a, "away", 1 + k), x, y, math.pi, tt * 5 + k, "stand", bend=0.3)
    st = hit - 0.25
    if tt > st:
        g = clamp01((tt - st) / 0.25); pp = lerp((4, 16.6, 0.02), (0.75, 26.7, 1.05), g); w.sph(m, T(*pp), 0.05, (14, 14, 16))
    else: puck(m, (3.6, 16.7, 0))
    S.update(shooter=(4, 16, 2.3), goalie=(0, 25.9, 2.2), _light=tt > hit)

@action("hk_save", "rink", "hk", (0, 24, 1), math.pi, "front", ("goalie",), "goalie flashes the glove")
def _(m, tt, hit, a, S):
    w.person(m, team(a, "home", 0, "g", "hk"), 0, 25.9, math.pi, 0, "huddle" if tt < hit - 0.1 else "up", prop=stick)
    w.person(m, team(a, "away", 0), 0.5, 18, 0, tt * 2, "swing", bend=0.3)
    g = clamp01((tt - hit + 0.3) / 0.3); w.sph(m, T(*lerp((0.6, 18.6, 0.05), (0.4, 25.7, 1.6), g)), 0.05, (14, 14, 16))
    S.update(goalie=(0, 25.9, 2.2))

@action("hk_celebrate", "rink", "hk", (8, 18, 1), 0.0, "front", ("player",), "knee slide into the glass, teammates pile in")
def _(m, tt, hit, a, S):
    f = clamp01(tt / hit); p = run_pos((2, 14), (12.2, 18), f)
    w.person(m, team(a, "home", 0), p[0], p[1], yaw_to(1, 0.4), 0, "up", base=T(p[0], p[1], -0.45) @ RZ(yaw_to(1, 0.4)), prop=stick)
    for k in range(3):
        q = run_pos((-2 + k, 10 - k), (11 - k * 0.8, 17 - k * 0.7), clamp01((tt - 0.3) / hit)); w.person(m, team(a, "home", 1 + k), q[0], q[1], yaw_to(1, 0.4), tt * 7 + k, "up", prop=stick)
    S.update(player=(p[0], p[1], 1.8))

@action("hk_goal_light", "rink", "hk", (0, 26.6, 1), 0.0, "tight", (), "close on the net, red light spinning")
def _(m, tt, hit, a, S):
    puck(m, (0.1, 27.0, 0)); S["_light"] = True

# ---- baseball (home plate at origin, mound y 18.4, outfield +y)
@action("mlb_homer", "diamond", "mlb", (0, 2, 1.2), 0.0, "behind", ("batter",), "batter crushes one over the wall")
def _(m, tt, hit, a, S):
    sw = clamp01((tt - hit + 0.15) / 0.3)
    w.person(m, team(a, "home", 0), -0.7, -0.2, yaw_to(1, 0), sw, "swing", prop=bat)
    w.person(m, team(a, "away", 0), 0, 18.4, math.pi, clamp01(tt / hit), "throw")
    w.person(m, team(a, "away", 1), 0, -1.2, 0, 0, "huddle")
    if tt < hit: ball_base(m, lerp((0, 17.6, 2.0), (0, 0.4, 1.0), clamp01((tt - 0.1) / max(0.2, hit - 0.1))))
    else: ball_base(m, arc((0, 0.4, 1.0), (-25, 115, 12), clamp01((tt - hit) / 1.6), 26))
    S.update(batter=(-0.7, -0.2, 2.3), _focus=(0, 2 + (40 * clamp01((tt - hit) / 1.6)), 1.2 + 10 * clamp01((tt - hit) / 1.6)))

@action("mlb_strikeout", "diamond", "mlb", (0, 6, 1.5), 0.0, "behind", ("pitcher", "batter"), "pitcher paints the corner, batter whiffs")
def _(m, tt, hit, a, S):
    w.person(m, team(a, "home", 0), 0, 18.4, math.pi, clamp01(tt / hit), "throw")
    w.person(m, team(a, "away", 0), -0.7, -0.2, yaw_to(1, 0), clamp01((tt - hit + 0.15) / 0.3) * 0.7, "swing", prop=bat)
    w.person(m, team(a, "home", 1), 0, -1.2, 0, 0, "huddle")
    ball_base(m, lerp((0, 17.6, 2.0), (0.3, -1.0, 0.8), clamp01((tt - 0.2) / max(0.2, hit - 0.2))))
    S.update(pitcher=(0, 18.4, 2.3), batter=(-0.7, -0.2, 2.3))

# ---- soccer (goals at y = +-52)
@action("soc_goal", "pitch", "soc", (0, 40, 1), 0.0, "behind", ("striker", "keeper"), "striker curls it in, keeper dives")
def _(m, tt, hit, a, S):
    f = clamp01(tt / hit); p = run_pos((-4, 28), (-1.5, 38), f)
    w.person(m, team(a, "home", 0), p[0], p[1], 0, tt * 10, "run" if tt < hit * 0.7 else "up")
    dv = clamp01((tt - hit * 0.7) / 0.3)
    w.person(m, team(a, "away", 0), 0, 51.4, math.pi, 0, "up", base=T(-1.0 * dv, 51.4, 0.3 * dv) @ RZ(math.pi) @ RY(-1.2 * dv) if dv > 0 else None)
    if tt > hit * 0.7: ball_soc(m, arc((p[0], p[1] + 0.5, 0.12), (2.8, 52.6, 1.9), clamp01((tt - hit * 0.7) / (hit * 0.3 + 0.01)), 1.0))
    else: ball_soc(m, (p[0] + 0.3, p[1] + 0.5, 0.12))
    for k in range(3): w.person(m, team(a, "away", 1 + k), -6 + k * 4, 44, math.pi, tt * 8 + k, "run")
    S.update(striker=(p[0], p[1], 2.3), keeper=(0, 51.4, 2.3))

# ---- people places
@action("presser", "presser", "suit", (0, 1.4, 1.5), math.pi, "front", ("speaker",), "someone at the press podium, camera flashes (who)")
def _(m, tt, hit, a, S):
    w.person(m, hero(a, "suit"), 0, 1.9, math.pi, 0, "reach" if int(tt * 1.5) % 2 else "stand")
    for k in range(5): w.person(m, kind("suit", ["grey", "grey"], k), -2 + k, -2.5 - (k % 2) * 0.6, 0, 0, "stand")
    S.update(speaker=(0, 1.9, 2.2), _flashes=True)

@action("contract", "office", "suit", (0, 1.2, 1.0), math.pi, "front", ("player", "exec"), "player signs the deal (pen down at hit)")
def _(m, tt, hit, a, S):
    wr = math.sin(tt * 14) * 0.15 if tt < hit else 0
    w.person(m, hero(a, "bb"), 0.2, 0.3, 0, tt, "reach", prop=pen, base=T(0.2 + wr, 0.2, -0.3))
    w.person(m, kind("suit", ["navy", "navy"], 1), -1.3, 1.9, math.pi, tt * 6, "up" if tt > hit else "stand")
    chair(m, 0.2, 0.0, 0)
    S.update(player=(0.2, 0.2, 2.0), exec=(-1.3, 1.9, 2.2))

@action("trophy", "presser", "suit", (0, 1.8, 1.6), math.pi, "front", ("player",), "player hoists the trophy")
def _(m, tt, hit, a, S):
    up = clamp01(tt / hit)
    w.person(m, hero(a, "bb"), 0, 2.4, math.pi, 0, "up" if up > 0.5 else "reach")
    cup(m, T(0, 2.25, 1.4 + 1.0 * up), 1.0)
    S.update(player=(0, 2.4, 2.6))

@action("locker", "locker", "bb", (0, 2.4, 1.0), math.pi, "front", ("player",), "player alone at his locker (who)")
def _(m, tt, hit, a, S):
    w.person(m, hero(a, a.get("sport", "bb")), 0, 2.5, math.pi, 0, "sit", z0=0.0)
    S.update(player=(0, 2.5, 1.9))

@action("walk_off", "football", "fb", (0, 112, 1), math.pi, "behind", ("player",), "slow walk down the tunnel")
def _(m, tt, hit, a, S):
    y = 104 + tt * 1.6; w.person(m, hero(a, "fb"), 0, y, 0, tt * 4, "run")
    S.update(player=(0, y, 2.3), _focus=(0, y + 2, 1.2))

@action("crowd_boo", "court", "bb", (10.5, 0, 2.2), math.pi / 2, "front", (), "arena crowd booing (boos fx auto)")
def _(m, tt, hit, a, S):
    for i in range(6): w.person(m, kind("x", a.get("home") or ["blue", "white"], i), 8.6, -3 + i * 1.2, -math.pi / 2, tt * 8 + i, "up" if int(tt * 3 + i) % 2 else "stand")
    S["_boos"] = True

@action("crowd_cheer", "court", "bb", (10.5, 0, 2.2), math.pi / 2, "front", (), "arena crowd losing it (confetti)")
def _(m, tt, hit, a, S):
    for i in range(6): w.person(m, kind("x", a.get("home") or ["blue", "white"], i), 8.6, -3 + i * 1.2, -math.pi / 2, tt * 8 + i, "up", z0=0.2 * abs(math.sin(tt * 8 + i)))
    S["_confetti"] = True

@action("therapy", "room", "suit", (0, 0.5, 1.0), math.pi * 0.85, "front", ("patient", "doc"), "patient on the couch with a doctor (who: kind, hoop, ball, puck, horse)")
def _(m, tt, hit, a, S):
    couch(m, 0.6, 1.5, math.pi); chair(m, -1.6, 0.0, -0.9)
    w.person(m, "doc", -1.6, 0.0, 2 * math.pi - 0.9 + math.pi, 0, "sit")
    wh = a.get("who", "hoop")
    if wh == "hoop":
        M = T(0.6, 1.4, 0.45)
        cuboid(m, M, (0.9, 0.04, 0.6), (240, 240, 240), (0, 0.15, 0.6))
        for k in range(10):
            an = k * 0.628; cuboid(m, M @ T(0.22 * math.cos(an), -0.1 + 0.22 * math.sin(an), 0.4 + 0.02 * math.sin(tt * 30)) @ RZ(an), (0.05, 0.13, 0.03), (240, 110, 20), (0, 0, 0))
        w.frus(m, M @ T(0, -0.1, 0.05), 0.14, 0.2, 0.33, (245, 245, 245))
    elif wh == "ball": w.sph(m, T(0.6, 1.4, 0.65), 0.22, (230, 110, 30))
    elif wh == "football": w.football(m, T(0.6, 1.4, 0.65), 1.2)
    elif wh == "puck": w.frus(m, T(0.6, 1.4, 0.48), 0.2, 0.2, 0.1, (14, 14, 16), caps=True)
    elif wh == "horse": horse(m, T(0.6, 1.9, 0) @ RZ(math.pi / 2), tt)
    else: w.person(m, wh if wh in w.KINDS else team(a, "home", 0), 0.6, 1.5, math.pi, 0, "sit")
    S.update(patient=(0.6, 1.5, 1.4), doc=(-1.6, 0.0, 1.8))

@action("desk", "studio", "suit", (0, 1.3, 1.35), math.pi, "front", ("anchor",), "anchor at the desk with an over the shoulder box (box)")
def _(m, tt, hit, a, S):
    w.person(m, "anchor", 0, 1.3, math.pi, 0, "stand", z0=-0.35)
    cuboid(m, T(0.5, 0.5, 0.95), (0.3, 0.4, 0.01), (250, 250, 250), (0, 0, 0))
    S.update(anchor=(0, 1.3, 1.8))

VENUES = {"football": None, "court": court, "rink": rink, "diamond": diamond, "pitch": pitch, "studio": None,
          "presser": presser_set, "locker": locker_set, "office": lambda m, h=None: office_set(m), "room": lambda m, h=None: room(m)}
BG = {"court": ((10, 10, 16), (30, 30, 44)), "rink": ((10, 10, 16), (30, 30, 44)), "diamond": ((60, 120, 200), (170, 210, 250)),
      "pitch": ((10, 14, 30), (30, 40, 70)), "studio": ((10, 14, 30), (20, 30, 60)), "presser": ((10, 10, 16), (30, 30, 40)),
      "locker": ((10, 10, 16), (30, 30, 40)), "office": ((10, 10, 16), (30, 30, 40)), "room": ((14, 14, 22), (40, 40, 56))}

# ---------------------------------------------------------------- cameras
CAMS = {   # dist, height, angle offset from heading (0 = looking along heading from behind), fov
    "wide": (16, 7, 0.55, 50), "tight": (4.2, 1.7, 0.45, 40), "low": (5.5, 0.5, 0.35, 52), "high": (11, 11, 0.2, 46),
    "side": (11, 3.2, math.pi / 2, 46), "behind": (7.5, 2.6, 0.0, 50), "front": (6.0, 1.9, math.pi, 46), "overhead": (2, 22, 0.0, 50),
    "push": (12, 3.5, 0.3, 48), "orbit": (8, 3, 0.0, 48), "dolly": (9, 2.8, -0.6, 48)}
SCALE = {"football": 1.6, "court": 1.0, "rink": 1.0, "diamond": 2.2, "pitch": 2.4, "studio": 0.55, "presser": 0.75, "locker": 0.7, "office": 0.65, "room": 0.75}

def make_cam(name, focus, heading, u, venue):
    d, h, ao, fov = CAMS.get(name, CAMS["wide"]); s = SCALE.get(venue, 1.0)
    if name == "push": d = d * (1 - 0.55 * ease(u))
    if name == "orbit": ao = -0.9 + 1.8 * u
    if name == "dolly": ao = -0.6 + 0.5 * u
    d *= s; h = h * s if name != "low" else h
    ang = heading + ao
    fx, fy, fz = focus
    ex, ey = fx + d * math.sin(ang), fy - d * math.cos(ang)
    if name == "overhead": ex, ey = fx, fy - 2 * s
    return Cam((ex, ey, max(0.3, fz + h)), (fx, fy, fz), fov)

# ---------------------------------------------------------------- overlays
def _stroke(d, xy, s, f, fill, sw=6, sf=(0, 0, 0), anchor="mm"): d.text(xy, s, font=f, fill=fill, stroke_width=sw, stroke_fill=sf, anchor=anchor)

def overlays(img, cam, S, fx, labels, tt, hit, t):
    im = Image.fromarray(img); d = ImageDraw.Draw(im, "RGBA")
    for slot, name in (labels or {}).items():
        if slot not in S: continue
        u_, v_, dep = cam.proj(S[slot])
        if dep <= 0.3 or not (-50 < u_ < RW + 50 and -50 < v_ < RH + 50): continue
        f = F(38); tw = d.textlength(name, font=f)
        x0, y0 = max(10, min(RW - tw - 40, u_ - tw / 2 - 14)), max(10, v_ - 78)
        d.rounded_rectangle([x0, y0, x0 + tw + 28, y0 + 54], 10, fill=(10, 12, 24, 225), outline=(255, 214, 20, 255), width=4)
        d.polygon([(x0 + tw / 2 + 4, y0 + 54), (x0 + tw / 2 + 24, y0 + 54), (u_, min(RH, v_ - 8))], fill=(255, 214, 20, 255))
        d.text((x0 + 14, y0 + 27), name, font=f, fill=(255, 255, 255), anchor="lm")
    if fx.get("circle") and fx["circle"] in S and tt > hit * 0.5:
        u_, v_, dep = cam.proj(S[fx["circle"]])
        if dep > 0.3:
            r_ = 70 + 10 * math.sin(tt * 10); d.ellipse([u_ - r_, v_ - r_ + 40, u_ + r_, v_ + r_ + 40], outline=(255, 230, 40, 255), width=8)
    if fx.get("bug"):
        b = fx["bug"]; x0 = RW - 360; d.rounded_rectangle([x0, 24, RW - 24, 40 + 52 * len(b)], 10, fill=(10, 12, 24, 230), outline=(255, 255, 255, 200), width=3)
        for i, s in enumerate(b): d.text((x0 + 20, 58 + 52 * i), s, font=F(40), fill=(255, 214, 20) if i == 0 else (255, 255, 255), anchor="lm")
    if fx.get("clock"):
        d.rounded_rectangle([RW - 260, 200, RW - 24, 286], 10, fill=(10, 12, 24, 230)); d.text((RW - 142, 243), fx["clock"], font=F(60), fill=(255, 60, 60), anchor="mm")
    if fx.get("counter"):
        c = fx["counter"]; to = int(c.get("to", 10)); made = S.get("_made")
        val = min(to, made if isinstance(made, int) and c.get("from_action", True) and made else int(to * clamp01(tt / max(0.4, c.get("over", 2.0)))))
        if c.get("time"): val = int(to * clamp01(tt / max(0.4, c.get("over", 2.0))))
        d.rounded_rectangle([RW - 330, RH - 250, RW - 24, RH - 60], 16, fill=(10, 12, 24, 235), outline=(255, 214, 20, 255), width=5)
        d.text((RW - 177, RH - 175), str(val), font=F(110), fill=(255, 214, 20), anchor="mm")
        d.text((RW - 177, RH - 95), c.get("label", ""), font=F(36), fill=(255, 255, 255), anchor="mm")
    if fx.get("replay"):
        d.rounded_rectangle([24, 120, 250, 186], 10, fill=(200, 20, 40, 240)); d.text((137, 153), "REPLAY", font=F(40), fill=(255, 255, 255), anchor="mm")
    if fx.get("sign"):
        d.rounded_rectangle([RW // 2 - 280, 40, RW // 2 + 280, 150], 12, fill=(10, 10, 16, 235), outline=(255, 214, 20, 255), width=5)
        d.text((RW // 2, 95), fx["sign"], font=F(60), fill=(255, 214, 20), anchor="mm")
    if fx.get("text"):
        ls = fx["text"] if isinstance(fx["text"], list) else [fx["text"]]
        y0 = int(RH * 0.52); d.rounded_rectangle([40, y0, RW - 40, y0 + 70 + 95 * len(ls)], 18, fill=(10, 12, 24, 230), outline=(255, 214, 20, 255), width=6)
        for i, ln in enumerate(ls): d.text((RW // 2, y0 + 70 + 95 * i), ln, font=F(80 if i == 0 else 54), fill=(255, 214, 20) if i == 0 else (255, 255, 255), anchor="mm")
    if fx.get("lower"):
        d.rectangle([0, RH - 150, RW, RH - 80], fill=(190, 30, 40, 245)); d.rectangle([0, RH - 80, RW, RH - 40], fill=(14, 18, 34, 245))
        d.text((24, RH - 115), fx["lower"], font=F(44), fill=(255, 255, 255), anchor="lm")
    if fx.get("stamp") and tt > hit:
        k = clamp01((tt - hit) / 0.12); z = 1.0 + 1.5 * (1 - k)
        _stroke(d, (RW // 2, int(RH * 0.4)), fx["stamp"], F(130 * z), (255, 214, 20), sw=10)
    out = np.asarray(im).copy()
    if fx.get("replay"): out = cv2.addWeighted(out, 0.85, np.full_like(out, (40, 60, 120)[0]), 0.15, 0)
    if S.get("_boos") or fx.get("boos"): out = boos(out, t)
    if S.get("_confetti") or fx.get("confetti") or (fx.get("confetti_hit") and tt > hit): out = confetti(out, t)
    if S.get("_flashes") or fx.get("flashes"): out = flashes(out, t)
    if (S.get("_light") or S.get("_good")) and int(t * 6) % 2: out = cv2.addWeighted(out, 0.82, np.full_like(out, 0) + np.array([255, 30, 30], np.uint8), 0.18, 0)
    return out

def boos(img, t, n=16):
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    for k in range(n):
        r = random.Random(k); ph = (t * r.uniform(0.3, 0.7) + r.random()) % 1.0
        x = r.uniform(40, RW - 40); y = RH - (RH * 0.7) * ph
        d.text((x + 6 * math.sin(t * 9 + k), y), "BOO" + "O" * r.randrange(0, 4), font=F(r.choice((40, 60, 90))), fill=(255, 255, 255), stroke_width=5, stroke_fill=(200, 20, 40), anchor="mm")
    return np.asarray(im)

def confetti(img, t, n=140):
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    for k in range(n):
        r = random.Random(900 + k); x = (r.uniform(0, RW) + 40 * math.sin(t * 2 + k)) % RW; y = (r.uniform(0, RH) + t * r.uniform(120, 260)) % RH
        c = r.choice([(255, 214, 20), (255, 60, 60), (80, 200, 255), (255, 255, 255), (80, 255, 120)]); d.rectangle([x, y, x + 10, y + 16], fill=c)
    return np.asarray(im)

def flashes(img, t):
    im = Image.fromarray(img); d = ImageDraw.Draw(im); r = random.Random(int(t * 10))
    for _ in range(4):
        x, y = r.uniform(0, RW), r.uniform(RH * 0.55, RH); d.ellipse([x - 30, y - 30, x + 30, y + 30], fill=(255, 255, 255))
    return np.asarray(im)

# ---------------------------------------------------------------- render one shot
def render_shot(t, ts, spec, u, story_hit=None):
    act_name = spec.get("action", "desk")
    if act_name.startswith("stage:"):
        return R["stages"][act_name[6:]](t, spec.get("_k"), spec.get("args", {}), u, ts)
    A = ACTIONS[act_name]; a = dict(spec); a["_sport"] = A["sport"]
    tt = (t - ts) * spec.get("speed", 1.0)
    hit = story_hit if story_hit is not None else spec.get("hit_s", 0.9)
    S = {}
    venue = A["venue"]
    def actors(m):
        V = VENUES.get(venue)
        if venue == "studio": studio(m, t)
        elif V is not None: V(m, a.get("home"))
        if venue == "court" and A["sport"] == "bb": pass
        A["fn"](m, tt, hit, a, S)
        if venue == "rink": net(m, 1, light=bool(S.get("_light")))
        if venue == "court" and S.get("_shake"): hoop(m, 1, S["_shake"])
    # first pass decides focus (actions may move it), so run a dry pass for S
    from ps1 import Mesh
    A["fn"](Mesh(), tt, hit, a, S)
    focus = S.get("_focus", A["focus"])
    cam = make_cam(spec.get("cam", A["cam"]), focus, A["heading"], u, venue)
    if venue == "football":
        if R.get("jumbo"): R["jumbo"](*(spec.get("jumbo") or ["CLANK LEAGUE", "HIGHLIGHTS"]))
        img = R["render"](cam, actors, world=True, line=False, los=False, flash=6, t=t)
    else:
        img = R["render"](cam, actors, world=False, bg=BG.get(venue, ((14, 14, 22), (40, 40, 56))), t=t)
    fx = dict(spec.get("fx", {}))
    if act_name == "desk" and spec.get("box"):
        im = Image.fromarray(img); d = ImageDraw.Draw(im); b = spec["box"]
        d.rounded_rectangle([RW - 430, 60, RW - 40, 330], 14, fill=(14, 18, 34), outline=(255, 214, 20), width=6)
        d.text((RW - 235, 150), b[0], font=F(60 if len(b[0]) < 11 else 46), fill=(255, 214, 20), anchor="mm")
        if len(b) > 1: d.text((RW - 235, 250), b[1], font=F(40 if len(b[1]) < 15 else 32), fill=(255, 255, 255), anchor="mm")
        img = np.asarray(im)
        fx.setdefault("lower", "CLANK LEAGUE NEWS TONIGHT")
    return overlays(img, cam, S, fx, spec.get("labels"), tt, hit, t)


def catalog():
    n_cam = len(CAMS); n = 0; out = []
    for k, A in ACTIONS.items():
        out.append(f"{k:16s} {A['venue']:9s} slots={','.join(A['slots']) or '-':18s} {A['desc']}"); n += n_cam
    return out, n

if __name__ == "__main__":
    lines, n = catalog()
    print("\n".join(lines)); print(f"\n{len(ACTIONS)} actions x {len(CAMS)} cameras = {n} base looks, before team colors, who, labels and fx")
