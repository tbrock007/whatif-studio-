"""Ep86: What if the winners got to eat the losers? Called live by an announcer who skipped lunch.
Mocap cast (kit/mocap_ual.py), camera operator (kit/camop.py), shared helpers (kit/moves.py), stadium (kit/bowl.py).
Made-up teams, no logos, nobody sits.     python3 scene.py chunk|multi|times|plan|audit|faces ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="field")
from goof import *
from field import *
import street as STR
import world as WD
from blocky import blockify
import mocap_ual as MC
import camop as CO
import moves as MV
from moves import V, face_to, stand, lie, head, spot, carry, weld, mir, mix, CHEER, LOW, DRINK, POINT, BALLGRIP
import bowl, random

TM = json.load(open(os.path.join(HERE, "timing.json"))); WJ = json.load(open(os.path.join(HERE, "words.json")))
DUR = TM[-1]["end"] + 0.35
L = {ln["id"]: ln["start"] for ln in TM}; LE = {ln["id"]: ln["end"] for ln in TM}


def W(lid, word, nth=0):
    hits = [s for s, e, w in WJ.get(lid, []) if w.lower().strip(".,!?'\"") == word.lower()]
    assert hits, (lid, word, WJ.get(lid))
    return L[lid] + hits[min(nth, len(hits) - 1)]


def M(name, col):
    return smat(name, col, "slab")


# ================================================================ world
WHT_, BLK = (0.97, 0.97, 0.97), (0.05, 0.05, 0.06)
RED, CREAM = (0.85, 0.16, 0.1), (0.98, 0.9, 0.7)          # the winners
BLU, NAVY = (0.12, 0.42, 0.95), (0.05, 0.09, 0.3)         # the food
CROWD = bowl.build(RED, CREAM, BLU, NAVY, seed=86)["crowd"]
BALL = make_football()
INK, WHT, STEEL, DARK = M("ink", (0.02, 0.02, 0.025)), M("white", WHT_), M("steel", (0.6, 0.62, 0.66)), M("dark", (0.1, 0.1, 0.12))
REDM, CREAMM, BLUM, NAVM = M("redm", RED), M("creamm", CREAM), M("blum", BLU), M("navm", NAVY)
FIRE, FIRE2, COAL = M("fire", (1.0, 0.42, 0.03)), M("fire2", (1.0, 0.85, 0.15)), M("coal", (0.9, 0.2, 0.03))
BUTR, BUN_, SEED, LET = M("butter", (1.0, 0.86, 0.25)), M("bun", (0.86, 0.52, 0.18)), M("seed", (1.0, 0.93, 0.75)), M("lettuce", (0.3, 0.75, 0.15))
GUNK, GUNK2, STINK = M("gunk", (0.3, 0.17, 0.05)), M("gunk2", (0.35, 0.42, 0.08)), M("stink", (0.5, 0.8, 0.2))
WOOD, ORNG, YEL = M("wood", (0.5, 0.28, 0.12)), M("orng", (1.0, 0.5, 0.05)), M("yel", (1.0, 0.82, 0.1))

GRILL, GZ = V(0, 0), 0.95                                  # stadium-size grill, people stand on the grate
b = STR.Batch("grill")
b.box((5.4, 2.0, 0.55), (0, 0, 0.55), DARK); b.box((5.5, 2.1, 0.08), (0, 0, 0.84), STEEL)
b.box((5.2, 1.8, 0.05), (0, 0, 0.88), COAL)
for k in range(27):
    b.box((0.06, 1.95, 0.05), (-2.6 + k * 0.2, 0, GZ - 0.025), STEEL)
for x in (-2.4, 2.4):
    for y in (-0.8, 0.8):
        b.cyl(0.09, 0.4, (x, y, 0.2), STEEL)
for x in (-1.5, 0, 1.5):
    b.cyl(0.11, 0.08, (x, 1.03, 0.55), REDM, seg=10, rot=(math.pi / 2, 0, 0))
b.done()
FLAMES = []
rr = random.Random(3)
for k in range(24):
    q = STR.Batch(f"flame{k}"); q.cyl(0.13, 0.42, (0, 0, 0.21), FIRE, seg=5, r2=0.0); q.cyl(0.075, 0.26, (0, 0.05, 0.14), FIRE2, seg=5, r2=0.0)
    o = q.done(); FLAMES.append((o, rr.uniform(0, 6))); o.location = (-2.5 + (k % 12) * 0.455, 0.88 if k < 12 else -0.88, GZ - 0.05)

BUNP = V(11, 0); BZ = 0.42                                 # the bun
b = STR.Batch("bun"); BUNPARTS = b; b.cyl(1.05, 0.3, (BUNP.x, 0, 0.15), BUN_, seg=14, r2=1.2); b.cyl(1.27, 0.05, (BUNP.x, 0, 0.32), LET, seg=9); b.cyl(1.1, 0.07, (BUNP.x, 0, 0.385), M("tomato", (0.9, 0.14, 0.08)), seg=12)
c0 = V(BUNP.x + 3.4, -1.6, 0.95)                          # top bun, waiting behind him
b.cyl(1.15, 0.3, c0, BUN_, seg=14, r2=0.95, rot=(-1.2, 0, 0)); b.cyl(0.95, 0.24, c0 + V(0, 0.25, 0.1), BUN_, seg=14, r2=0.5, rot=(-1.2, 0, 0))
BUNOB = b.done()

SCP = V(-11, 0); SZ = 0.16                                 # the scale
b = STR.Batch("scale"); b.box((1.3, 1.0, SZ), (SCP.x, 0, SZ / 2), STEEL); b.box((0.12, 0.12, 2.5), (SCP.x, -0.62, 1.25), STEEL); b.box((1.7, 0.14, 0.75), (SCP.x, -0.62, 2.75), DARK); b.done()
T160 = text3d("160 LB", 0.5, YEL, None, (SCP.x, -0.53, 2.75), (math.pi / 2, 0, math.pi)); T0 = text3d("0 LB", 0.5, REDM, None, (SCP.x, -0.53, 2.75), (math.pi / 2, 0, math.pi))
SHOE = STR.Batch("cleat"); SHOE.box((0.13, 0.3, 0.08), (0, 0.02, 0.06), WHT); SHOE.box((0.12, 0.13, 0.13), (0, -0.05, 0.14), WHT); SHOE.box((0.132, 0.1, 0.03), (0, 0.06, 0.1), BLUM)
for x in (-0.04, 0.04):
    for y in (-0.08, 0.04, 0.13):
        SHOE.cyl(0.014, 0.03, (x, y, 0.01), INK, seg=5)
SHOE = SHOE.done()

POT = V(-22 + 6, 14)                                       # porta potty
b = STR.Batch("potty"); PB = M("pottyb", (0.1, 0.5, 0.55))
for sz, lc in (((0.08, 1.5, 2.5), (-0.75, 0, 1.25)), ((0.08, 1.5, 2.5), (0.75, 0, 1.25)), ((1.58, 0.08, 2.5), (0, -0.75, 1.25)), ((1.7, 1.7, 0.12), (0, 0, 2.56)), ((1.5, 1.5, 0.04), (0, 0, 0.02))):
    b.box(sz, lc, WHT if sz[2] == 0.12 else PB)
b.box((1.4, 0.03, 2.4), (0, -0.7, 1.25), INK); POTTY = b.done(); POTTY.location = POT
b = STR.Batch("door"); b.box((1.42, 0.06, 2.4), (0.71, 0, 1.25), M("pottyd", (0.14, 0.62, 0.66))); b.box((0.5, 0.075, 0.12), (0.71, 0, 2.2), WHT); b.box((0.1, 0.09, 0.2), (1.25, 0, 1.2), INK); DOOR = b.done()
STK = []
for k in range(7):
    q = STR.Batch(f"stk{k}"); q.ico(0.13, (0, 0, 0), STINK); STK.append(q.done())

b = STR.Batch("board")                                     # scoreboard behind the grill
b.box((13, 0.5, 5.2), (0, -20, 7.2), DARK); b.box((13.4, 0.4, 5.6), (0, -20.1, 7.2), STEEL)
for x in (-4.5, 4.5):
    b.box((0.6, 0.5, 4.6), (x, -20.1, 2.3), STEEL)
b.done()
ROT = (math.pi / 2, 0, math.pi)
text3d("RED", 1.3, REDM, None, (3.2, -19.7, 8.7), ROT); text3d("BLUE", 1.3, BLUM, None, (-3.2, -19.7, 8.7), ROT)
PTS = {k: text3d(k, 2.7, YEL, None, (3.2, -19.7, 6.4), ROT) for k in ("0 ", "30", "41", "48")}; text3d("0", 2.7, YEL, None, (-3.2, -19.7, 6.4), ROT)

BO = V(300, 0)                                             # announcer booth
b = STR.Batch("booth"); BW, BW2 = M("bwall", (0.09, 0.13, 0.3)), M("bwall2", (0.98, 0.45, 0.08))
b.box((9, 7, 0.1), (300, 1.5, -0.05), M("bfloor", (0.2, 0.2, 0.25))); b.box((9, 0.15, 4.6), (300, -1.7, 2.3), BW)
for k in range(5):
    b.box((0.3, 0.05, 4.6), (296.6 + k * 1.7, -1.6, 2.3), M("bstr", (0.13, 0.2, 0.45)))
b.box((3.4, 0.7, 0.98), (300, 1.0, 0.49), BW2); b.box((3.6, 0.8, 0.06), (300, 1.0, 1.0), M("desktop", (0.12, 0.08, 0.2)))
for x, c in ((298.35, REDM), (301.65, BLUM)):               # two monitors on the wall
    b.box((1.25, 0.1, 0.85), (x, -1.55, 2.35), INK); b.box((1.12, 0.04, 0.72), (x, -1.49, 2.35), M("mon", (0.1, 0.42, 0.12))); b.box((0.35, 0.03, 0.3), (x, -1.46, 2.3), c)
b.box((1.5, 0.12, 0.42), (300, -1.55, 3.1), REDM); b.done()
text3d("ON AIR", 0.27, WHT, None, (300, -1.47, 3.1), ROT)
DESK = [(V(300, 1.0, 0.5), V(1.8, 0.4, 0.53))]; DZ = 1.03

# ================================================================ cast
FACES = ("neutral", "determined", "shocked", "hyped", "smug", "sad", "scared", "stern", "flop", "bored", "stare")
SK = [(0.36, 0.23, 0.15), (0.93, 0.77, 0.64), (0.6, 0.42, 0.3), (0.45, 0.3, 0.2), (0.9, 0.73, 0.6), (0.75, 0.55, 0.4)]


def BG(name, h, kit, look):
    g = Goof(name, h, kit, look, faces=FACES); blockify(g, kit, look); g.build = look.get("build", 1.0)
    return g


def team(n, j, t, s, **k):
    return dict(jersey=j, trim=t, pants=s, shoes=WHT_, sleeves=True, number=n, **k)


ANN = BG("ann", 1.85, dict(jersey=(1.0, 0.72, 0.08), trim=WHT_, pants=NAVY, shoes=BLK, sleeves=True), dict(skin=SK[1], hair=(0.82, 0.22, 0.05), hair_style="afro", build=1.2, beard=None))
BIG = BG("big", 2.45, team(99, RED, CREAM, CREAM), dict(skin=SK[0], hair=(0.05, 0.04, 0.04), hair_style="buzz", build=1.6))
G2 = BG("g2", 2.35, team(77, RED, CREAM, CREAM), dict(skin=SK[4], hair=(0.4, 0.2, 0.06), hair_style="short", build=1.55, beard=(0.42, 0.2, 0.06)))
G3 = BG("g3", 2.3, team(90, RED, CREAM, CREAM), dict(skin=SK[2], hair=(0.06, 0.05, 0.04), hair_style="afro", build=1.5))
QBK = dict(skin=SK[1], hair=(0.9, 0.7, 0.25), hair_style="short", build=1.0)
QB = BG("qb", 1.86, team(12, BLU, WHT_, WHT_), QBK); QBG = BG("qbg", 1.86, team(12, BLU, WHT_, WHT_), QBK)
TAC = BG("tackle", 2.0, team(72, BLU, WHT_, WHT_), dict(skin=SK[4], hair=(0.25, 0.13, 0.05), hair_style="buzz", build=1.8))
KIC = BG("kicker", 1.6, team(3, BLU, WHT_, WHT_), dict(skin=SK[5], hair=(0.08, 0.05, 0.03), hair_style="flat", build=0.8))
RET = BG("returner", 1.72, team(21, BLU, WHT_, WHT_), dict(skin=SK[3], hair=(0.05, 0.04, 0.04), hair_style="afro", build=0.9))
REF = BG("ref", 1.8, dict(jersey=WHT_, trim=BLK, sleeves=True, pants=(0.06, 0.06, 0.07), shoes=BLK), dict(skin=SK[4], hair=(0.75, 0.73, 0.7), hair_style="buzz", build=1.05, visor=BLK))
s_, b_ = REF.s, REF.build                                   # referee stripes as geometry
tw, td = 0.205 * s_ * b_, 0.14 * s_ * b_ ** 1.2; cc, qq = math.cos(math.pi / 8), math.sin(math.pi / 8)
for i in range(0, 7, 2):
    x = (i - 3) * (2 * tw * 0.98 / 7); ax = min(abs(x) + tw * 0.06, tw * cc)
    d = td * cc if ax <= tw * qq else td * (cc - (cc - qq) * (ax - tw * qq) / (tw * (cc - qq)))
    box("ref_str", (tw * 0.15, 2 * d * 1.08, 0.47 * s_), (x, 0, 0.245 * s_), INK, REF.torso)
PEOPLE = [ANN, BIG, G2, G3, QB, QBG, TAC, KIC, RET, REF]
WD.settle()


def wear(o, par, loc=(0, 0, 0)):
    o.parent = par; o.matrix_parent_inverse.identity(); o.location = loc
    return o


def bib(g):
    """paper lobster-shack bib over the number"""
    s, d = g.s, 0.14 * g.s * g.build ** 1.2; q = STR.Batch(g.root.name + "_bib")
    q.box((0.26 * s * g.build ** 0.6, 0.02, 0.33 * s), (0, d * 1.06 + 0.02, 0.27 * s), WHT); q.box((0.16 * s, 0.03, 0.025 * s), (0, d * 1.06 + 0.025, 0.33 * s), REDM)
    q.box((0.03 * s, 0.03, 0.2 * s), (0, d * 1.06 + 0.025, 0.24 * s), REDM); q.box((0.24 * s, 0.05, 0.035 * s), (0, d * 0.98, 0.45 * s), WHT)
    return wear(q.done(), g.torso)


for g in (BIG, G2, G3):
    bib(g)
ABIB = bib(ANN)
s = ANN.s; q = STR.Batch("headset")                         # headset with a boom mic
q.box((0.47 * s, 0.07, 0.04), (0, 0.02, 0.8 * s), INK)
for sx in (-1, 1):
    q.box((0.035, 0.07, 0.44 * s), (sx * 0.235 * s, 0.02, 0.58 * s), INK); q.cyl(0.09 * s, 0.06, (sx * 0.24 * s, 0, 0.34 * s), M("cups", (0.9, 0.1, 0.1)), seg=8, rot=(0, math.pi / 2, 0))
q.box((0.022, 0.26 * s, 0.022), (0.235 * s, 0.13 * s, 0.2 * s), INK, rx=0.25); q.box((0.13 * s, 0.022, 0.022), (0.185 * s, 0.265 * s, 0.17 * s), INK); q.ico(0.04 * s, (0.12 * s, 0.27 * s, 0.165 * s), INK)
wear(q.done(), ANN.neck)
s = TAC.s; TD = 0.14 * s * TAC.build ** 1.2; TW = 0.205 * s * TAC.build
PATS = []                                                   # butter pats land one by one
for k, (x, y, z) in enumerate(((-0.62, 0, 0.5), (0.62, 0, 0.5), (0.35, 0.95, 0.36), (-0.4, 0.95, 0.2), (0.1, 0.95, 0.12))):
    q = STR.Batch(f"pat{k}"); q.box((0.19, 0.19, 0.06) if y == 0 else (0.19, 0.06, 0.19), (0, 0, 0), BUTR); PATS.append((wear(q.done(), TAC.torso, (x * TW, y * TD + (0.03 if y else 0), z * s)), k))
q = STR.Batch("pathead"); q.box((0.24, 0.24, 0.08), (0, 0, 0), BUTR); PATS.append((wear(q.done(), TAC.neck, (0, 0, 0.72 * s)), 5))
s = QBG.s; r2 = random.Random(8); q = STR.Batch("gunkt")    # what he rolled in
for k in range(15):
    a = r2.uniform(0, 6.28); z = r2.uniform(0.03, 0.46) * s; e = r2.uniform(0.05, 0.11)
    q.box((e * 1.3, 0.05, e), (0.2 * s * math.sin(a), 0.135 * s * math.cos(a), z), (GUNK, GUNK2)[k % 3 == 0], rz=-a)
wear(q.done(), QBG.torso); q = STR.Batch("gunkh")
for x, y, z, e in ((-0.12, 0.2, 0.52, 0.09), (0.13, 0.2, 0.12, 0.07), (0.2, 0.02, 0.4, 0.12), (-0.21, 0.0, 0.25, 0.1), (0.05, 0.19, 0.6, 0.08)):
    q.box((e if abs(y) > 0.1 else 0.04, 0.04 if abs(y) > 0.1 else e, e), (x * s, y * s, z * s), GUNK)
q.cyl(0.085, 0.13, (0.02, 0, 0.72 * s), WHT, seg=10, rot=(0, math.pi / 2, 0)); q.cyl(0.035, 0.135, (0.02, 0, 0.72 * s), M("tube", (0.55, 0.4, 0.25)), seg=8, rot=(0, math.pi / 2, 0)); wear(q.done(), QBG.neck)   # a roll on top, naturally


def fork(n):
    q = STR.Batch(n); q.cyl(0.03, 1.15, (0, 0, 0.12), STEEL, seg=6); q.box((0.36, 0.05, 0.07), (0, 0, 0.72), STEEL)
    for x in (-0.155, -0.052, 0.052, 0.155):
        q.box((0.045, 0.04, 0.38), (x, 0, 0.93), STEEL)
    return q.done()


FORKS = [fork(f"fork{k}") for k in range(3)]


def brush(n):
    q = STR.Batch(n); q.cyl(0.03, 0.75, (0, 0, 0.22), WOOD, seg=6); q.box((0.24, 0.07, 0.08), (0, 0, 0.62), STEEL); q.box((0.24, 0.08, 0.16), (0, 0, 0.73), BUTR); return q.done()


BRSH = [brush(f"brush{k}") for k in range(2)]
q = STR.Batch("ranch"); q.cyl(0.1, 0.32, (0, 0, 0.02), WHT, seg=8); q.cyl(0.1, 0.09, (0, 0, 0.225), WHT, seg=8, r2=0.035); q.cyl(0.04, 0.07, (0, 0, 0.3), LET, seg=8); q.box((0.17, 0.02, 0.15), (0, 0.098, 0.02), LET); RANCH = q.done()
rt = text3d("RANCH", 0.048, WHT, RANCH, (0, 0.113, 0.02), ROT); rt.matrix_parent_inverse.identity()
q = STR.Batch("salt"); q.cyl(0.06, 0.16, (0, 0, 0.02), WHT, seg=8); q.cyl(0.062, 0.05, (0, 0, 0.12), STEEL, seg=8, r2=0.04); SALT = q.done()
GRAINS = []
for k in range(26):
    q = STR.Batch(f"grain{k}"); q.box((0.028, 0.028, 0.028), (0, 0, 0), WHT if k % 3 else INK); GRAINS.append((q.done(), rr.uniform(-1, 1), rr.uniform(-1, 1), rr.random()))
q = STR.Batch("plate"); q.cyl(0.36, 0.03, (0, 0, 0.012), BLUM, seg=16, r2=0.42); q.cyl(0.31, 0.03, (0, 0, 0.02), WHT, seg=16)
for x, y, a in ((-0.17, 0.05, 0.5), (0.18, -0.02, -0.6), (-0.1, -0.15, 1.3)):
    q.cyl(0.022, 0.2, (x, y, 0.06), SEED, seg=6, rot=(math.pi / 2, 0, a))
    for e in (-1, 1):
        q.ico(0.04, (x - e * 0.1 * math.sin(a), y + e * 0.1 * math.cos(a), 0.06), SEED)
PLATE = q.done()
q = STR.Batch("flag"); q.box((0.3, 0.24, 0.03), (0, 0, 0.02), YEL); q.ico(0.06, (0.05, 0, 0.05), YEL); FLAG = q.done()
PROPS = [*FORKS, *BRSH, RANCH, SALT, PLATE, SHOE, FLAG, *STK, *(g[0] for g in GRAINS), T160, T0]
PARK = V(0, -3000, -500); T_HOME = V(SCP.x, -0.53, 2.75)


def reset(t):
    for p in PEOPLE:
        p.root.location = PARK; p.root.rotation_euler = (0, 0, 0); p.lying = False
    for o in PROPS:
        o.location = PARK
        if o not in (T160, T0):
            o.rotation_euler = (0, 0, 0)
    BALL.location = PARK; T160.location = T_HOME; CROWD.location.z = 0; BUNOB.location.z = -50; ABIB.hide_render = True
    POTTY.rotation_euler = (0, 0, 0); door(0)
    now = "48" if t < L["01_kick"] - 0.12 or t >= L["05_final"] - 0.12 else "0 " if t < L["02_half"] - 0.12 else "30" if t < L["04_qb"] - 0.12 else "41"
    for k, o in PTS.items():
        o.location.z = 6.4 if k == now else -50
    for o, p in FLAMES:
        k = 0.85 + 0.28 * math.sin(7.3 * t + p) + 0.14 * math.sin(12.1 * t + 2 * p); o.scale = (1, 1, k); o.rotation_euler = (0, 0.12 * math.sin(5 * t + p), 0)


def door(deg):
    DOOR.location = POT + V(-0.71, 0.78); DOOR.rotation_euler = (0, 0, math.radians(deg))


# ================================================================ timing marks
T_eat = W("00_hook", "eat"); T_lunch = W("00_hook", "oh"); T_ohh = W("01_kick", "ohhh"); T_bit = W("01_kick", "bit"); T_bit2 = W("01_kick", "bit", 1)
T_but = W("02_half", "buttering"); T_marb = W("02_half", "marbling"); T_bun = W("02_tackle", "bun")
T_buck = W("03_kicker", "buck"); T_mozz = W("03_kicker", "mozzarella"); T_ranch = W("03_a", "ranch")
T_roll = W("04_qb", "rolling"); T_gross = W("04_qb", "gross"); T_he = W("04_qb", "he's"); T_gen = W("04_qb", "genius")
T_over = W("05_final", "it's"); T_get = W("05_final", "get"); T_fork = W("05_final", "forks"); T_nah = W("06_big", "nah")
T_cont = W("07_big", "contagious"); T_cow = W("07_qb", "coward"); T_seas = W("08_grill", "he's", 1); T_whr = W("09_where", "where's")
T_kick = W("09_end", "kicker")

ANNP = V(300, 0.12)
HYPE2 = {"R": CHEER, "L": mir(CHEER)}
EDGE = ((0.2, 0.55, -0.8), (-0.05, 0.9, -0.12))             # hands planted over the desk
CLAW = ((0.45, 0.7, 0.2), (0.25, 0.5, 0.85))


def booth(t, ex, pose=None, look=None, yaw=0.0):
    stand(ANN, t, ANNP.x, ANNP.y, yaw, ex, z=0.3, hold=pose or {"R": EDGE, "L": mir(EDGE)}, look=look)


def ease2(p, q, t, t0, d=0.18):
    """both arms snap from pose p to pose q as a word lands"""
    k = mix(p, q, CO.ramp(t, t0 - d, t0)); return {"R": k, "L": mir(k)}


def forked(g, k, side="R", d=(0, 0.25, 1), pose=((0.35, 0.55, -0.5), (0.05, 0.6, 0.75))):
    return {side: pose if side == "R" else mir(pose)}


def armed(g, k, t, x, y, f, ex, clip=MC.IDLE, amp=0.5, up=0.0, tip=0.25, **kw):
    """a giant with a fork in the right fist. up 0..1 lifts it overhead"""
    stand(g, t, x, y, f, ex, clip, amp, hold={"R": mix(((0.4, 0.55, -0.5), (0.1, 0.75, 0.55)), CHEER, up)}, **kw)
    a = math.radians(f); weld(FORKS[k], g, "R", (tip * math.sin(a), tip * math.cos(a), 1), 0.0)
    FORKS[k].rotation_euler.rotate_axis("Z", -a)


# ================================================================ shots
def dinner(t, people=None):
    """the losers, on the grill"""
    for g, x, ex in people or ((KIC, -0.95, "scared"), (TAC, 0.05, "shocked"), (RET, 1.1, "scared")):
        stand(g, t + x, x, 0, 0, ex, amp=0.7, z=GZ)


def s00_hook(t):
    """frame one: three guys on a grill and somebody's fork"""
    dinner(t)
    armed(BIG, 0, t, -0.62, -1.95, 6, "hyped", tip=0.05, up=0.75); armed(G2, 1, t + 1, 0.95, -1.95, -6, "smug", tip=0.05, up=0.75)
    c = CO.Op((0.7, 5.7, 1.5), (0, 0, 1.9), 27, t, 1).push(0, T_lunch, 0.24).orbit(0, T_lunch, 14)
    return c.punch(T_eat, 1.13, 0.18)


def s00_ann(t):
    a = T_lunch - 0.1; booth(t, "hyped", ease2(EDGE, CLAW, t, a + 0.35))
    return CO.Op((300.6, 3.4, 1.75), (300, 0.1, 1.72), 36, t, 2).push(a, a + 1.8, 0.2).punch(W("00_hook", "lunch"), 1.15, 0.18)


def s01_ann(t):
    a = L["01_kick"] - 0.12; booth(t, "shocked", ease2(CLAW, CHEER, t, a + 0.25))
    return CO.Op((299.4, 3.0, 1.5), (300, 0.1, 1.85), 29, t, 3).push(a, a + 0.9, 0.18)


RUNY = 6.0


def s01_run(t):
    """the returner is having a great kickoff"""
    a = T_ohh - 0.1; x = -1.5 + 6.0 * (t - a)
    stand(RET, t, x, RUNY, 90, "hyped" if t < T_bit - 0.42 else "shocked", MC.SPRINT, 1.0, hold={"R": ((-0.1, 0.35, -0.9), (-0.7, 0.7, 0.15))}); MV.fresh()
    BALL.location = MV.hand(RET, "R") + V(0.08, 0.05, 0.02); spiral(t, (1, 0.2, 0.3)); sx = -1.5 + 6.0 * (T_bit - 0.12 - a) + 1.55
    stand(BIG, t, sx, RUNY, -90, "hyped", hold={"R": CLAW, "L": mir(CLAW)})
    c = CO.Op((x + 2.9, RUNY + 2.7, 1.05), (x + 0.35, RUNY, 1.35), 24, t, 4)
    return c


SUB = V(0.0, 5.0)


def sub(t, bite, clip_t):
    """a grown man held like a foot-long: his spine lies along the giant's grin, legs still running"""
    s = BIG.s; mz = 1.12 * s; y = SUB.y + 0.25 * s + 0.19 * RET.s + 0.42 * (1 - bite)
    hz = {"R": ((0.45, 0.85, -0.3), (0.15, 0.97, 0.1)), "L": ((-0.45, 0.85, -0.3), (-0.15, 0.97, 0.1))}
    stand(BIG, t * 0.4, SUB.x, SUB.y, 0, "hyped", hold=hz)
    RET.set_face("shocked"); MC.act(RET, MC.SPRINT, clip_t, 0, 0, 0, airborne=True, hold={"R": CHEER, "L": mir(CHEER)})
    RET.root.rotation_mode = "XYZ"; RET.root.rotation_euler = (0, math.radians(-90), 0)       # head toward -x, chest to camera
    RET.root.location = (SUB.x + 0.62 * RET.s, y, mz)


def s01_bite(t):
    a = T_bit - 0.12; k = CO.ramp(t, a, T_bit + 0.04); k2 = 1 - 0.75 * CO.ramp(t, T_bit2 - 0.55, T_bit2 - 0.3) + 0.75 * CO.ramp(t, T_bit2 - 0.12, T_bit2 + 0.02)
    sub(t, k if t < T_bit2 - 0.6 else k2, t)
    c = CO.Op((-0.9, SUB.y + 4.1, 1.5), (0, SUB.y, 1.6), 27, t, 5).push(T_bit, T_bit2, 0.16).orbit(a, L["01_ref"], 16)
    return c.jolt(T_bit, 1.4).streamer(T_bit, T_bit + 0.8, 0.7).punch(T_bit2, 1.15, 0.14)


def s01_ref(t):
    a = L["01_ref"] - 0.12; sub(t, 0.7 + 0.3 * math.sin(t * 5.0), t); FLAG.location = (0.7, SUB.y + 2.0, 0)
    stand(REF, t, 1.35, SUB.y + 1.75, 24, "bored", hold={"R": CHEER, "L": mir(LOW)})
    return CO.Op((1.0, SUB.y + 5.2, 1.5), (0.62, SUB.y + 1.2, 1.5), 27, t, 6).push(a, a + 2.4, 0.13).punch(W("01_ref", "eating"), 1.12, 0.2)


def basting(t, ex, BZ=BZ):
    """two giants paint him with butter: slow strokes down the shoulders"""
    stand(TAC, t * 0.6, BUNP.x, 0, 0, ex, amp=0.4, z=BZ, hold={"R": ((0.5, 0.1, -0.85), (0.35, 0.35, -0.85)), "L": ((-0.5, 0.1, -0.85), (-0.35, 0.35, -0.85))})
    for k, (g, sd) in enumerate(((G2, 1), (G3, -1))):
        u = 0.5 + 0.5 * math.sin(3.4 * t + 1.6 * k); side = "L" if sd > 0 else "R"; x = BUNP.x + sd * 1.2
        h = ((-0.25, 0.85, 0.1), (-0.3, 0.9, 0.3)); stand(g, t * 0.6 + k, x, -1.15, -8 * sd, "smug" if k else "hyped", hold={side: h if side == "R" else mir(h)})
        tip = V(BUNP.x + sd * (0.34 + 0.16 * u) * TAC.s, 0.0, BZ + (1.14 - 0.06 * u) * TAC.s); p = MV.hand(g, side); d = tip - p; weld(BRSH[k], g, side, d, d.length - 0.8)
    n = 6 if t >= L["02_tackle"] - 0.12 else sum(t > T_but - 0.35 + 0.28 * j for j in range(6))
    for o, k in PATS:
        o.hide_render = k >= n


def s02_ann(t):
    a = L["02_half"] - 0.12; booth(t, "hyped", ease2(EDGE, CHEER, t, a + 0.3))
    return CO.Op((300.5, 3.2, 1.5), (300, 0.1, 1.85), 30, t, 7).push(a, a + 1.6, 0.15)


def s02_baste(t):
    a = T_but - 0.75; basting(t, "stare", 0.0)
    c = CO.Op((BUNP.x - 0.5, 4.6, 1.75), (BUNP.x, 0, 1.6), 34, t, 8).orbit(a, L["02_tackle"], 14)
    return c.refocus(T_marb - 0.7, T_marb - 0.1, (BUNP.x, 0, 1.5), lens=43)


def s02_tackle(t):
    a = L["02_tackle"] - 0.12; basting(t, "scared"); BUNOB.location.z = 0
    c = CO.Op((BUNP.x + 0.35, 3.4, 1.95), (BUNP.x, 0, BZ + 1.42 * TAC.s), 56, t, 9)
    return c.refocus(T_bun - 0.42, T_bun + 0.12, (BUNP.x + 0.25, 0, 1.15), pos=(BUNP.x + 0.5, 6.0, 1.7), lens=27)


def weigh(t, ex, big=True):
    stand(KIC, t, SCP.x, 0, 0, ex, amp=0.8, z=SZ, hold={"R": ((0.25, 0.25, -0.95), (-0.35, 0.85, 0.3)), "L": ((-0.25, 0.25, -0.95), (0.35, 0.85, 0.3))})
    if big:
        armed(BIG, 0, t, SCP.x + 1.6, -0.75, -30, "hyped", tip=0.12); stand(G3, t + 1, SCP.x - 1.55, -0.8, 30, "smug", MC.ARMS, 1.0)


def s03_kicker(t):
    a = L["03_kicker"] - 0.12; weigh(t, "scared")
    c = CO.Op((SCP.x - 0.6, 5.4, 0.9), (SCP.x, 0, 1.6), 26, t, 10).orbit(a, T_mozz, -9)
    return c.refocus(T_buck + 0.6, T_mozz, (SCP.x, 0, 1.45), lens=36).punch(T_mozz, 1.18, 0.16)


def s03_k(t):
    a = L["03_k"] - 0.12; weigh(t, "scared" if t < W("03_k", "family") else "sad")
    return CO.Op((SCP.x + 0.55, 2.2, 1.45), (SCP.x, 0, SZ + 1.3 * KIC.s), 31, t, 11).push(a, a + 1.5, 0.18)


def s03_a(t):
    a = L["03_a"] - 0.12; up = CO.ramp(t, T_ranch - 0.45, T_ranch - 0.12)
    booth(t, "hyped", {"R": mix(EDGE, ((0.35, 0.75, 0.3), (0.0, 0.8, 0.65)), up), "L": mir(EDGE)}); carry(RANCH, ANN, "R", dz=0.1, fwd=0.06)
    return CO.Op((299.5, 3.3, 1.65), (300, 0.1, 1.75), 34, t, 12).push(a, a + 1.6, 0.15).punch(T_ranch, 1.2, 0.16)


def s04_ann(t):
    a = L["04_qb"] - 0.12; booth(t, "shocked", ease2(EDGE, CLAW, t, a + 0.3), look=(8, 0))
    return CO.Op((300.8, 3.1, 1.7), (300, 0.1, 1.75), 34, t, 13).push(a, a + 1.6, 0.15)


T_open = T_he - 0.28


def s04_potty(t):
    """something is happening in there"""
    a = T_roll - 0.75; sh = 1 - CO.ramp(t, T_open - 0.25, T_open); e = LE["04_qb"]
    POTTY.rotation_euler = (0.035 * sh * math.sin(17 * t), 0.045 * sh * math.sin(21 * t + 1), 0)
    door(0); DOOR.rotation_euler = POTTY.rotation_euler if t < T_open else (0, 0, math.radians(108 * CO.ramp(t, T_open, T_open + 0.22)))
    if t >= T_open:
        u = CO.ramp(t, T_open + 0.05, T_open + 0.85); y = POT.y + 0.1 + 1.75 * u
        stand(QBG, t, POT.x, y, 0, "smug", MC.WALK if u < 0.97 else MC.IDLE, 1.0 if u < 0.97 else 0.5, hold={"R": mix(LOW, CHEER, CO.ramp(t, T_gen - 0.3, T_gen)), "L": mir(LOW)})
    stand(G2, t, POT.x + 2.7, POT.y + 2.1, -120 if t < T_open + 0.3 else -100, "bored" if t < T_open + 0.3 else "shocked", MC.ARMS if t < T_open + 0.3 else MC.IDLE, 1.0)
    for k, o in enumerate(STK):
        u = (t * 0.55 + k / 7) % 1.0; o.location = V(POT.x + (0.75 if k % 2 else -0.75) * (0.8 + 0.3 * math.sin(k * 2.4)) + 0.12 * math.sin(3 * t + k), POT.y + 1.0 + 0.4 * math.cos(k * 1.7) + (0.8 if t > T_open else 0), 1.5 + 1.7 * u); r = 0.5 + 0.9 * math.sin(math.pi * u); o.scale = (r, r, r)
    c = CO.Op((POT.x - 1.3, POT.y + 6.4, 1.35), (POT.x + 0.35, POT.y, 1.4), 27, t, 14).push(a, T_open, 0.14)
    return c.jolt(T_open + 0.2, 1.0).refocus(T_open + 0.1, T_open + 0.7, (POT.x + 0.1, POT.y + 1.8, 1.45), pos=(POT.x - 1.0, POT.y + 5.8, 1.45), lens=31).punch(T_gen, 1.2, 0.18)


def s05_board(t):
    a = L["05_final"] - 0.12; CROWD.location.z = 0.13 * abs(math.sin(t * 6.5)); dinner(t, ((QB, 0.0, "sad"), (KIC, -1.3, "scared"), (TAC, 1.35, "sad")))
    c = CO.Op((-1.2, 9.5, 1.3), (0, -12, 6.7), 25, t, 15)
    return c.refocus(T_over - 0.35, T_over + 0.25, (0, 0, 2.3), pos=(-0.6, 7.0, 1.7), lens=26)


def s05_forks(t):
    """dinner is served, from the plate's point of view"""
    a = T_get - 0.1; u = CO.ramp(t, T_fork - 0.35, T_fork - 0.02); CROWD.location.z = 0.13 * abs(math.sin(t * 6.5)); y = 16 - 2.4 * (t - a)
    for k, (g, x) in enumerate(((G2, -1.7), (BIG, 0.0), (G3, 1.7))):
        armed(g, (1, 0, 2)[k], t + 0.17 * k, x, y - (0.9 if g is BIG else 0), 180, "hyped", MC.WALK, 1.0, up=u, tip=0.1)
    c = CO.Op((0.5, y - 5.2, 0.7), (0, y, 1.95), 25, t, 16)
    return c.streamer(T_fork - 0.15, L["06_big"] - 0.12, 0.8).punch(T_fork, 1.12, 0.14)


QP = V(0, 9.0); BP = V(0.1, 7.95)                           # sniff test


def s06_big(t):
    a = L["06_big"] - 0.12; f = face_to(BP, QP); sn = CO.ramp(t, a + 0.05, a + 0.4) * (1 - CO.ramp(t, T_nah - 0.35, T_nah - 0.05))
    stand(QBG, t, QP.x, QP.y, 180 + f, "scared", amp=0.5)
    stand(BIG, t, BP.x, BP.y - 0.1, f, "determined" if t < T_nah - 0.35 else "bored", look=(-14 * CO.ramp(t, T_nah - 0.3, T_nah), 24 * sn), crouch=0.14 * sn)
    c = CO.Op((-4.6, 9.7, 1.5), (0.05, 8.68, 1.45), 25, t, 17).push(a, T_nah, 0.12)
    return c.refocus(T_nah - 0.3, T_nah + 0.05, tuple(head(BIG, 0.02)), pos=(-2.2, 9.9, 1.8), lens=36)


def s06_a(t):
    a = L["06_a"] - 0.12; booth(t, "shocked", {"R": CLAW, "L": mir(CLAW)})
    return CO.Op((300.25, 3.0, 1.7), (300, 0.1, 1.82), 34, t, 18).push(a, a + 1.0, 0.26)


def s07_big(t):
    a = L["07_big"] - 0.12
    armed(BIG, 0, t, 0.75, 11.0, 0, "bored", tip=0.1); stand(G2, t + 1, 2.9, 10.2, 0, "bored", MC.NO, 0.9)
    for g, x, y, ex in ((TAC, -1.75, 8.6, "sad"), (KIC, -0.6, 8.0, "sad"), (RET, -2.7, 9.6, "shocked")):
        stand(g, t + x, x, y, face_to((x, y), (0.75, 11.0)) * 0.5, ex)
    return CO.Op((0.15, 14.9, 1.35), (0.35, 11.0, 1.7), 28, t, 19).push(a, T_cont, 0.13).punch(T_cont, 1.2, 0.2)


def s07_qb(t):
    a = L["07_qb"] - 0.12; stand(QBG, t, 0, 10.0, 12, "stern", MC.TALK, 0.8, hold={"R": mix(LOW, POINT, CO.ramp(t, a, a + 0.25))})
    c = CO.Op((-0.95, 13.0, 1.55), (0, 10.0, 1.38), 29, t, 20).push(a, a + 1.8, 0.2)
    return c.punch(T_cow, 1.22, 0.16)


def s08_grill(t):
    """climbs on, tops himself"""
    a = L["08_grill"] - 0.12; up = T_seas - 0.55; CROWD.location.z = 0.13 * abs(math.sin(t * 6.5))
    if t < up:                                               # one big step up from a crate-high hop
        u = CO.ramp(t, a + 0.1, up); y = 2.6 - 2.6 * u; z = GZ * CO.ramp(u, 0.12, 0.55) + 0.45 * math.sin(math.pi * clamp((u - 0.05) / 0.75)) if u > 0.05 else 0
        QBG.set_face("determined"); MC.act(QBG, "NinjaJump_Idle_Loop" if 0.05 < u < 0.8 else MC.IDLE, t, 0.0, y, 180 if t < up - 0.12 else 180, airborne=True, hold={"R": CHEER, "L": mir(CHEER)}); QBG.root.location.z = z
    else:
        f = 180 * (1 - CO.ramp(t, up, up + 0.35)); shk = 0.16 * math.sin(20 * t)
        stand(QBG, t, 0, 0, f, "hyped", z=GZ, hold={"R": ((0.55, 0.25, 0.75), (-0.55 + shk, 0.25, 0.62 + shk)), "L": ((-0.6, 0.2, -0.6), (0.3, 0.75, -0.3))}); h = MV.hand(QBG, "R")
        SALT.location = h + V(0, 0, 0.02); SALT.rotation_euler = (math.pi + 0.3, 0.2 + shk, 0)
        for o, dx, dy, p in GRAINS:
            u = ((t - up) * 1.9 + p) % 1.0
            if t > up + 0.4:
                o.location = h + V(0.16 * dx * (0.4 + u), 0.05 + 0.14 * dy * (0.4 + u), -0.12 - 1.0 * u ** 1.6)
    stand(BIG, t, 1.3, -1.95, -20, "shocked"); stand(G2, t + 1, -1.35, -1.95, 20, "shocked")
    c = CO.Op((0.5, 6.2, 1.5), (0, 0.9, 1.6), 26, t, 21).orbit(a, LE["08_grill"], 9)
    return c.refocus(up, up + 0.45, (0, 0, GZ + 1.12), lens=37).punch(W("08_grill", "seasoning"), 1.13, 0.18)


def s09_ann(t):
    a = L["09_where"] - 0.12; booth(t, "shocked", ease2(EDGE, CLAW, t, a + 0.25), look=(28 * math.sin(3.0 * (t - a)), 0))
    return CO.Op((299.6, 3.3, 1.65), (300, 0.1, 1.75), 34, t, 22).push(a, a + 1.0, 0.15)


def s09_scale(t):
    a = T_whr - 0.1; T160.location = PARK; T0.location = T_HOME; SHOE.location = (SCP.x - 0.2, 0.15, SZ + 0.02); SHOE.rotation_euler = (0, 0, 0.7)
    stand(REF, t, SCP.x + 1.7, -0.3, -60, "stare")
    return CO.Op((SCP.x - 1.0, 4.6, 1.5), (SCP.x + 0.3, 0, 1.75), 27, t, 23).refocus(a + 0.35, a + 1.1, (SCP.x + 0.1, 0, 1.55), lens=29)


def s09_end(t):
    a = L["09_end"] - 0.12; ABIB.hide_render = False; PLATE.location = (300.02, 1.0, DZ); SHOE.location = (300.05, 1.02, DZ + 0.03); SHOE.rotation_euler = (0, 0, 0.9); RANCH.location = (300.62, 0.95, DZ + 0.14)
    booth(t, "stare" if t < T_kick + 0.35 else "smug", look=(0, 6 * CO.ramp(t, T_kick, T_kick + 0.4)))
    c = CO.Op((300.15, 3.1, 1.95), (300, 0.1, 2.15), 46, t, 24).push(a, T_kick - 0.35, 0.12)
    return c.refocus(T_kick - 0.3, T_kick + 0.3, (300.03, 0.55, 1.24), pos=(300.25, 3.35, 2.25), lens=34)


E_ = 0.12
SHOTS_ = [("s00_hook", None, s00_hook), ("s00_ann", T_lunch - 0.1, s00_ann), ("s01_ann", L["01_kick"] - E_, s01_ann), ("s01_run", T_ohh - 0.1, s01_run), ("s01_bite", T_bit - 0.12, s01_bite),
          ("s01_ref", L["01_ref"] - E_, s01_ref), ("s02_ann", L["02_half"] - E_, s02_ann), ("s02_baste", T_but - 0.75, s02_baste), ("s02_tackle", L["02_tackle"] - E_, s02_tackle),
          ("s03_kicker", L["03_kicker"] - E_, s03_kicker), ("s03_k", L["03_k"] - E_, s03_k), ("s03_a", L["03_a"] - E_, s03_a), ("s04_ann", L["04_qb"] - E_, s04_ann), ("s04_potty", T_roll - 0.75, s04_potty),
          ("s05_board", L["05_final"] - E_, s05_board), ("s05_forks", T_get - 0.1, s05_forks), ("s06_big", L["06_big"] - E_, s06_big), ("s06_a", L["06_a"] - E_, s06_a), ("s07_big", L["07_big"] - E_, s07_big),
          ("s07_qb", L["07_qb"] - E_, s07_qb), ("s08_grill", L["08_grill"] - E_, s08_grill), ("s09_ann", L["09_where"] - E_, s09_ann), ("s09_scale", T_whr - 0.1, s09_scale), ("s09_end", L["09_end"] - E_, s09_end)]


def shot(fn):
    def f(t):
        reset(t); c = fn(t); WD.settle(); c.shoot()
    return f


_st = [0.0 if q is None else q for n, q, f in SHOTS_]
assert all(y > x for x, y in zip(_st, _st[1:])), [(n, round(q, 2)) for (n, _, _), q in zip(SHOTS_, _st)]
SHOTS = [(n, _st[i], _st[i + 1] if i + 1 < len(_st) else DUR, shot(f), False) for i, (n, q, f) in enumerate(SHOTS_)]
json.dump([[n, x, y] for n, x, y, f, q in SHOTS], open(os.path.join(HERE, "shots.json"), "w"))
json.dump(dict(whips=[], eat=T_eat, lunch=T_lunch, bit=T_bit, bit2=T_bit2, butter=T_but, marb=T_marb, bun=T_bun, buck=T_buck, mozz=T_mozz, ranch=T_ranch, roll=T_roll, open=T_open, genius=T_gen, gross=T_gross, over=T_over,
               get=T_get, forks=T_fork, nah=T_nah, cont=T_cont, seas=T_seas, where=T_whr, kick=T_kick), open(os.path.join(HERE, "marks.json"), "w"))
LEAD = {"s00_hook": [KIC, TAC, RET], "s00_ann": [ANN], "s01_ann": [ANN], "s01_run": [RET], "s01_bite": [BIG], "s01_ref": [REF], "s02_ann": [ANN], "s02_baste": [TAC], "s02_tackle": [TAC], "s03_kicker": [KIC], "s03_k": [KIC], "s03_a": [ANN],
        "s04_ann": [ANN], "s05_forks": [BIG], "s06_big": [BIG], "s06_a": [ANN], "s07_big": [BIG], "s07_qb": [QBG], "s08_grill": [], "s09_ann": [ANN], "s09_end": [ANN]}

if __name__ == "__main__":
    if "audit" in sys.argv: MV.audit(SHOTS, PEOPLE, DESK, allow=("returner", ))
    if "faces" in sys.argv: MV.faces(SHOTS, LEAD)
    if not {"audit", "faces"} & set(sys.argv): run(SHOTS, DUR)
