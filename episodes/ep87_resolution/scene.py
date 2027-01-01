"""Ep87: What if a ref enforced your New Year's resolution? Three flags and you're kicked out of the year.
Mocap cast (kit/mocap_ual.py), camera operator (kit/camop.py), shared helpers (kit/moves.py).
Five small sets side by side, no stadium. Nobody sits.     python3 scene.py chunk|multi|times|plan|audit|faces ..."""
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
from moves import V, face_to, stand, lie, head, carry, weld, mir, mix, CHEER, LOW, DRINK, POINT, TRAY
import random

TM = json.load(open(os.path.join(HERE, "timing.json"))); WJ = json.load(open(os.path.join(HERE, "words.json")))
DUR = TM[-1]["end"] + 0.35
L = {ln["id"]: ln["start"] for ln in TM}; LE = {ln["id"]: ln["end"] for ln in TM}


def W(lid, word, nth=0):
    hits = [s for s, e, w in WJ.get(lid, []) if w.lower().strip(".,!?'\"") == word.lower()]
    assert hits, (lid, word, WJ.get(lid))
    return L[lid] + hits[min(nth, len(hits) - 1)]


def M(name, col):
    return smat(name, col, "slab")


WD.CAM.data.clip_end = 4000
WD.ball.hide_render = True
for _c in WD.ball.children_recursive:
    _c.hide_render = True
WD.ball.location = (0, -3000, -500)
wn = bpy.context.scene.world.node_tree.nodes["Background"]; wn.inputs[0].default_value = (0.36, 0.5, 0.85, 1); wn.inputs[1].default_value = 0.6

# ================================================================ sets: each is open toward +y, camera looks toward -y
WHT_, BLK = (0.97, 0.97, 0.97), (0.05, 0.05, 0.06)
INK, WHT, STEEL, DARK = M("ink", (0.02, 0.02, 0.025)), M("white", WHT_), M("steel", (0.6, 0.62, 0.66)), M("dark", (0.1, 0.1, 0.12))
YEL, ORNG, REDM, GRN = M("yel", (1.0, 0.82, 0.05)), M("orng", (1.0, 0.5, 0.05)), M("redm", (0.88, 0.12, 0.1)), M("grn", (0.25, 0.72, 0.2))
PINK, TEAL, WOOD, TOMB = M("pink", (1.0, 0.3, 0.6)), M("teal", (0.1, 0.7, 0.7)), M("wood", (0.5, 0.28, 0.12)), M("bone", (0.93, 0.9, 0.8))
ROT = (math.pi / 2, 0, math.pi); rr = random.Random(87)
AX, GX, NX, KX, DX = 0, 100, 200, 300, 400                 # party, gym, bedroom, the kick, 2026


def room(x0, wall, stripe, floor, name, hole=None, w=11.0, h=12, y=-2.6):
    b = STR.Batch(name); WL, SP, FL = M(name + "w", wall), M(name + "s", stripe), M(name + "f", floor)
    b.box((w + 4, 14, 0.1), (x0, 4.2, -0.05), FL)
    if hole:                                                # wall built around a doorway-size hole at hx
        hx, hw, hh = hole; l0, l1, r0, r1 = x0 - w / 2 - 2, hx - hw, hx + hw, x0 + w / 2 + 2
        b.box((l1 - l0, 0.2, h), ((l0 + l1) / 2, y, h / 2), WL); b.box((r1 - r0, 0.2, h), ((r0 + r1) / 2, y, h / 2), WL); b.box((2 * hw, 0.2, h - hh), (hx, y, hh + (h - hh) / 2), WL)
    else:
        b.box((w + 4, 0.2, h), (x0, y, h / 2), WL)
    b.box((w + 4, 0.06, 0.22), (x0, y + 0.13, 0.11) if not hole else (x0 - 30, -50, -50), SP)
    return b, SP


PW = -2.6; HX, HWD, HH = 1.55, 0.72, 2.35                   # where the ref comes through
b, SP = room(AX, (0.3, 0.12, 0.42), (0.95, 0.75, 0.2), (0.45, 0.28, 0.2), "party", hole=(HX, HWD, HH))
b.box((1.9, 0.08, 1.6), (-1.6, PW + 0.12, 2.9), WHT); b.box((1.7, 0.1, 1.4), (-1.6, PW + 0.13, 2.9), M("night", (0.03, 0.04, 0.14)))
b.box((5, 0.1, 4.4), (HX, PW - 1.6, 1.7), M("hall", (0.13, 0.05, 0.2))); b.box((5, 1.6, 0.1), (HX, PW - 0.85, -0.05), M("hall", (0.13, 0.05, 0.2)))                       # dark hallway behind the hole
for k, c in enumerate((PINK, YEL, TEAL, ORNG, GRN, PINK, YEL, TEAL)):                          # bunting
    b.cyl(0.17, 0.02, (-3.3 + k * 0.95, PW + 0.16, 4.55 - 0.22 * math.sin(math.pi * k / 7)), c, seg=3, rot=(math.pi / 2, 0, math.pi / 6))
b.box((1.9, 0.75, 0.9), (-3.5, -1.5, 0.45), M("counter", (0.95, 0.9, 0.85))); b.box((2.0, 0.85, 0.06), (-3.5, -1.5, 0.93), WOOD)
for x, c in ((-3.9, REDM), (-3.6, GRN), (-3.2, TEAL)):
    b.cyl(0.07, 0.3, (x, -1.55, 1.11), c, seg=7); b.cyl(0.03, 0.14, (x, -1.55, 1.32), c, seg=7)
b.done()
text3d("2027", 0.95, YEL, None, (0.35, PW + 0.16, 3.75), ROT)
BURSTS = []
for k, (x, z, c) in enumerate(((-2.0, 3.2, PINK), (-1.2, 2.8, YEL), (-1.7, 2.6, TEAL))):
    q = STR.Batch(f"burst{k}")
    for j in range(10):
        a = j * math.pi / 5; q.box((0.16, 0.02, 0.03), (0.2 * math.cos(a), 0, 0.2 * math.sin(a)), c, ry=-a)
    o = q.done(); o.location = (x, PW + 0.2, z); BURSTS.append((o, k * 0.37))
BALLOONS = []
for k, (x, y, z, c) in enumerate(((-2.9, -2.0, 3.3, PINK), (-2.45, -2.1, 3.75, TEAL), (3.1, -2.0, 3.4, YEL), (3.5, -2.1, 3.0, ORNG))):
    q = STR.Batch(f"bal{k}"); q.ico(0.26, (0, 0, 0), c); q.cyl(0.008, 1.7, (0, 0, -1.1), WHT, seg=4); o = q.done(); o.location = (x, y, z); BALLOONS.append((o, (x, y, z), k))
CHUNKS = []                                                 # the wall he used to respect
for k in range(20):
    q = STR.Batch(f"chunk{k}"); sz = rr.uniform(0.18, 0.42); q.box((sz, 0.16, sz * rr.uniform(0.6, 1.1)), (0, 0, 0), M("partyw", (0.3, 0.12, 0.42)) if k % 3 else WHT)
    CHUNKS.append((q.done(), HX + rr.uniform(-0.6, 0.6), rr.uniform(0.3, 2.2), rr.uniform(-1.3, 1.9), rr.uniform(1.0, 2.9), rr.uniform(0.5, 2.6), rr.uniform(-7, 7), rr.uniform(-7, 7)))
q = STR.Batch("plug"); q.box((2 * HWD, 0.2, HH), (0, 0, HH / 2), M("partyw", (0.3, 0.12, 0.42))); PLUG = q.done()
CONF = []
for k in range(46):
    q = STR.Batch(f"conf{k}"); q.box((0.06, 0.012, 0.09), (0, 0, 0), (PINK, YEL, TEAL, WHT, ORNG)[k % 5]); CONF.append((q.done(), rr.uniform(-3, 3), rr.uniform(-1.9, 2.0), rr.random(), rr.uniform(0.45, 0.8)))

b, SP = room(GX, (0.16, 0.42, 0.5), (0.98, 0.55, 0.1), (0.2, 0.2, 0.23), "gym")                 # gym
b.box((7.5, 0.05, 0.3), (GX, PW + 0.12, 1.2), M("gs2", (0.98, 0.55, 0.1)))
for s_ in range(3):
    b.box((2.6, 0.5, 0.07), (GX - 3.2, -2.15, 0.45 + 0.5 * s_), STEEL)
    for k in range(5):
        x = GX - 4.2 + k * 0.5; r = 0.13 - 0.02 * s_
        for e in (-1, 1):
            b.cyl(r, 0.1, (x, -2.15 + e * 0.13, 0.48 + 0.5 * s_ + r), DARK, seg=6, rot=(math.pi / 2, 0, 0))
        b.cyl(0.03, 0.2, (x, -2.15, 0.48 + 0.5 * s_ + r), STEEL, seg=5, rot=(math.pi / 2, 0, 0))
BNX, BNY = GX - 0.95, -0.95                                 # the bench he is not using
b.box((1.5, 0.42, 0.12), (BNX, BNY, 0.48), REDM)
for e in (-0.6, 0.6):
    b.box((0.08, 0.36, 0.42), (BNX + e, BNY, 0.21), STEEL)
for e in (-0.5, 0.5):
    b.box((0.07, 0.07, 1.2), (BNX - 0.8, BNY + e, 0.6), STEEL)
b.cyl(0.025, 2.1, (BNX - 0.8, BNY, 1.24), STEEL, seg=6, rot=(math.pi / 2, 0, 0))
for e in (-0.85, 0.85):
    b.cyl(0.27, 0.1, (BNX - 0.8, BNY + e, 1.24), DARK, seg=12, rot=(math.pi / 2, 0, 0))
b.done()
text3d("NEW YEAR NEW YOU", 0.42, WHT, None, (GX, PW + 0.14, 3.5), ROT)

b, SP = room(NX, (0.07, 0.1, 0.26), (0.16, 0.2, 0.42), (0.1, 0.09, 0.2), "bed")                  # bedroom
b.box((1.5, 0.08, 1.5), (NX + 1.75, PW + 0.12, 3.1), M("wf", (0.3, 0.33, 0.5))); b.box((1.3, 0.1, 1.3), (NX + 1.75, PW + 0.13, 3.1), M("nsky", (0.02, 0.03, 0.1))); b.cyl(0.25, 0.06, (NX + 1.95, PW + 0.2, 3.3), M("moon", (1.0, 0.95, 0.7)), seg=12, rot=(math.pi / 2, 0, 0))
b.box((1.9, 1.5, 0.42), (NX + 2.5, -1.7, 0.21), WOOD); b.box((1.8, 1.45, 0.26), (NX + 2.5, -1.7, 0.55), M("sheet", (0.45, 0.5, 0.8))); b.box((0.7, 0.4, 0.16), (NX + 2.5, -2.2, 0.75), WHT)
CLX = NX - 1.15                                             # closet, set into the wall line
CLW = M("closet", (0.34, 0.22, 0.16)); b.box((1.7, 0.1, 2.9), (CLX, PW + 0.15, 1.45), INK)
for e in (-0.87, 0.87):
    b.box((0.12, 0.95, 2.9), (CLX + e, PW + 0.5, 1.45), CLW)
b.box((1.86, 0.95, 0.14), (CLX, PW + 0.5, 2.97), CLW); b.box((1.7, 0.04, 0.05), (CLX, PW + 0.5, 2.6), STEEL)
b.box((0.6, 0.5, 0.75), (NX + 1.05, -2.1, 0.375), WOOD); b.done()
CDOOR = []
for e in (-1, 1):
    q = STR.Batch(f"cdoor{e}"); q.box((0.8, 0.06, 2.75), (-e * 0.4, 0, 1.42), M("cdoorm", (0.48, 0.32, 0.22))); q.ico(0.045, (-e * 0.7, 0.06, 1.4), YEL); o = q.done(); o.location = (CLX + e * 0.81, PW + 0.99, 0); CDOOR.append((o, e))
CK = V(NX + 1.05, -1.95, 0.75); b = STR.Batch("aclock"); b.box((0.52, 0.2, 0.3), (CK.x, CK.y, CK.z + 0.15), INK); b.box((0.3, 0.1, 0.05), (CK.x, CK.y, CK.z + 0.32), STEEL); b.done()
text3d("2:00", 0.2, REDM, None, (CK.x, CK.y + 0.11, CK.z + 0.15), ROT)

b = STR.Batch("gate"); CL1, CL2 = M("cloud", (0.93, 0.95, 1.0)), M("dais", (0.98, 0.75, 0.2))    # the edge of the year
b.box((5.0, 2.6, 0.4), (KX + 0.4, 0, -0.2), CL2); b.box((5.2, 2.8, 0.1), (KX + 0.4, 0, -0.42), WHT)
for x in (KX - 1.95, KX + 2.75):
    b.box((0.3, 0.3, 3.6), (x, -0.9, 1.8), CL2)
b.box((5.3, 0.36, 1.15), (KX + 0.4, -0.9, 4.1), M("gsign", (0.1, 0.14, 0.4)))
for k in range(13):
    b.ico(rr.uniform(0.5, 1.1), (KX - 7 + k * 1.15, rr.uniform(-7, -4), rr.uniform(-1.4, -0.2)), CL1)
b.done(); text3d("2027", 0.95, YEL, None, (KX + 0.4, -0.7, 4.1), ROT)

b = STR.Batch("bad"); GRY = M("gry", (0.34, 0.33, 0.36))                                        # 2026
b.box((40, 30, 0.1), (DX, 4, -0.05), M("mud", (0.24, 0.2, 0.17))); b.box((60, 0.3, 24), (DX, -13, 11), M("smog", (0.45, 0.38, 0.36)))
for k in range(11):
    h = rr.uniform(3, 8); b.box((rr.uniform(1.4, 2.6), 1, h), (DX - 12 + k * 2.4, -11, h / 2), GRY, ry=rr.uniform(-0.08, 0.08))
DGN, DGN2 = M("dump", (0.13, 0.4, 0.24)), M("dump2", (0.08, 0.26, 0.16)); DY, DZ0 = 0.0, 0.8   # an open dumpster with a real floor
b.box((3.0, 0.1, 1.35), (DX, DY + 0.85, 0.78), DGN); b.box((3.0, 0.1, 1.35), (DX, DY - 0.85, 0.78), DGN2)
for e in (-1, 1):
    b.box((0.1, 1.7, 1.35), (DX + e * 1.45, DY, 0.78), DGN2); b.box((0.14, 0.14, 1.2), (DX + e * 0.95, DY + 0.93, 0.78), DGN2); b.cyl(0.12, 0.1, (DX + e * 1.2, DY + 0.8, 0.09), INK, seg=8, rot=(0, math.pi / 2, 0))
b.box((3.1, 0.18, 0.1), (DX, DY + 0.85, 1.48), DGN2); b.box((2.8, 1.6, 0.1), (DX, DY, DZ0 - 0.05), DGN2)
for x, y, r in ((-2.3, 0.3, 0.42), (-2.75, -0.5, 0.5), (2.35, 0.1, 0.45), (2.9, -0.6, 0.5), (2.1, 1.0, 0.3)):
    b.ico(r, (DX + x, DY + y, r * 0.8), INK)
b.done(); text3d("2026", 0.72, WHT, None, (DX, DY + 0.92, 0.8), ROT)
FLAMES = []
for k in range(9):
    q = STR.Batch(f"fl{k}"); q.cyl(0.17, 0.75, (0, 0, 0.37), M("fire", (1.0, 0.42, 0.03)), seg=5, r2=0.0); q.cyl(0.1, 0.45, (0, 0.06, 0.22), M("fire2", (1.0, 0.85, 0.15)), seg=5, r2=0.0); o = q.done(); o.location = (DX - 1.3 + k * 0.32, DY - 1.1, 1.05); FLAMES.append((o, rr.uniform(0, 6)))

# ================================================================ cast
FACES = ("neutral", "determined", "shocked", "hyped", "smug", "sad", "scared", "stern", "flop", "bored", "stare")
SK = [(0.36, 0.23, 0.15), (0.93, 0.77, 0.64), (0.6, 0.42, 0.3), (0.45, 0.3, 0.2), (0.9, 0.73, 0.6), (0.75, 0.55, 0.4)]


def BG(name, h, kit, look):
    g = Goof(name, h, kit, look, faces=FACES); blockify(g, kit, look); g.build = look.get("build", 1.0)
    return g


def kit(j, t, p, s=WHT_, sl=True):
    return dict(jersey=j, trim=t, pants=p, shoes=s, sleeves=sl)


GK = dict(skin=SK[1], hair=(0.42, 0.24, 0.1), hair_style="short", build=1.12, beard=(0.42, 0.24, 0.1))
GP = BG("greg_party", 1.8, kit((0.1, 0.62, 0.45), WHT_, (0.2, 0.25, 0.5)), GK)
GG = BG("greg_gym", 1.8, kit((1.0, 0.45, 0.1), (0.1, 0.1, 0.12), (0.12, 0.12, 0.15), sl=False), dict(GK, headband=(1.0, 0.9, 0.2)))
GB = BG("greg_bed", 1.8, kit((0.55, 0.75, 1.0), WHT_, (0.55, 0.75, 1.0), (0.95, 0.5, 0.6)), GK)
REF = BG("ref", 1.88, kit(WHT_, BLK, (0.06, 0.06, 0.07), BLK), dict(skin=SK[4], hair=(0.75, 0.73, 0.7), hair_style="buzz", build=1.1, visor=BLK))
P1 = BG("p1", 1.72, kit((1.0, 0.3, 0.6), WHT_, NAV := (0.1, 0.12, 0.3)), dict(skin=SK[2], hair=(0.06, 0.05, 0.04), hair_style="bun", build=0.9))
P2 = BG("p2", 1.9, kit((0.95, 0.75, 0.15), WHT_, (0.3, 0.2, 0.15)), dict(skin=SK[0], hair=(0.05, 0.04, 0.04), hair_style="flat", build=1.05))
W1 = BG("w1", 2.05, kit((0.5, 0.15, 0.6), WHT_, BLK), dict(skin=SK[3], hair=(0.05, 0.04, 0.04), hair_style="buzz", build=1.45))
W2 = BG("w2", 1.7, kit((0.15, 0.6, 0.9), WHT_, (0.2, 0.2, 0.25)), dict(skin=SK[5], hair=(0.1, 0.06, 0.04), hair_style="ponytail", build=0.9))
SKE = BG("skeleton", 1.8, kit((0.06, 0.06, 0.07), (0.06, 0.06, 0.07), (0.06, 0.06, 0.07), (0.93, 0.9, 0.8)), dict(skin=(0.95, 0.93, 0.85), hair=(0.95, 0.93, 0.85), hair_style="buzz", build=0.8))
s_, b_ = REF.s, REF.build                                   # referee stripes as geometry
tw, td = 0.205 * s_ * b_, 0.14 * s_ * b_ ** 1.2; cc, qq = math.cos(math.pi / 8), math.sin(math.pi / 8)
for i in range(0, 7, 2):
    x = (i - 3) * (2 * tw * 0.98 / 7); ax = min(abs(x) + tw * 0.06, tw * cc)
    d = td * cc if ax <= tw * qq else td * (cc - (cc - qq) * (ax - tw * qq) / (tw * (cc - qq)))
    box("ref_str", (tw * 0.15, 2 * d * 1.08, 0.47 * s_), (x, 0, 0.245 * s_), INK, REF.torso)
PEOPLE = [GP, GG, GB, REF, P1, P2, W1, W2, SKE]
WD.settle()


def wear(o, par, loc=(0, 0, 0)):
    o.parent = par; o.matrix_parent_inverse.identity(); o.location = loc
    return o


for g, c, c2 in ((GP, YEL, PINK), (P1, TEAL, WHT), (P2, PINK, YEL)):                             # party hats
    q = STR.Batch(g.root.name + "_hat"); q.cyl(0.13, 0.34, (0, 0, 0.17), c, seg=8, r2=0.0); q.ico(0.05, (0, 0, 0.35), c2); wear(q.done(), g.neck, (0, 0, 0.72 * g.s))
s = SKE.s; d = 0.14 * s * 0.8 ** 1.2; q = STR.Batch("ribs")
for k in range(4):
    q.box(((0.26 - 0.03 * k) * s * 0.9, 0.03, 0.04 * s), (0, d + 0.01, (0.4 - 0.085 * k) * s), TOMB)
q.box((0.04 * s, 0.035, 0.38 * s), (0, d + 0.01, 0.25 * s), TOMB); wear(q.done(), SKE.torso)
q = STR.Batch("web")                                        # he has been here a while
for a in (0.4, 0.9, 1.4):
    q.box((0.42, 0.008, 0.012), (0.2 * math.cos(a) + 0.14, 0, 0.62 * s + 0.2 * math.sin(a)), WHT, ry=-a)
wear(q.done(), SKE.neck)
TEARS = []
for k in range(6):
    q = STR.Batch(f"tear{k}"); q.ico(0.035, (0, 0, 0), M("tear", (0.35, 0.75, 1.0))); TEARS.append(wear(q.done(), REF.neck))


def flag(n):
    q = STR.Batch(n); q.box((0.36, 0.34, 0.025), (0, 0, 0), YEL); q.box((0.3, 0.025, 0.2), (-0.02, 0.19, -0.085), YEL, rx=0.3, ry=0.12); q.box((0.025, 0.28, 0.16), (0.195, 0, -0.07), YEL, rz=0.1, ry=-0.3); q.ico(0.05, (0.12, 0.22, -0.18), ORNG); return q.done()


FL = [flag(f"flag{k}") for k in range(4)]
q = STR.Batch("nachos"); q.box((0.62, 0.42, 0.04), (0, 0, 0), REDM)
for k in range(30):
    a = rr.uniform(0, 6.28); r_ = rr.uniform(0, 0.19); q.cyl(0.085, 0.018, (1.35 * r_ * math.cos(a), r_ * math.sin(a) * 0.85, 0.05 + (0.2 - r_) * 0.75 + rr.uniform(0, 0.03)), (YEL, ORNG, YEL)[k % 3], seg=3, rot=(rr.uniform(-0.8, 0.8), rr.uniform(-0.8, 0.8), a))
q.ico(0.1, (0, 0, 0.18), M("cheese", (1.0, 0.62, 0.02))); q.ico(0.07, (0.11, 0.07, 0.13), M("cheese", (1.0, 0.62, 0.02))); q.box((0.2, 0.03, 0.13), (-0.05, 0.1, 0.2), GRN, ry=0.5); NACH = q.done()   # one leaf: a salad
q = STR.Batch("chip"); q.cyl(0.085, 0.02, (0, 0, 0), YEL, seg=3, rot=(math.pi / 2, 0, 0)); q.ico(0.035, (0, 0.01, -0.02), M("cheese", (1.0, 0.62, 0.02))); CHIP = q.done()
q = STR.Batch("phone"); q.box((0.11, 0.02, 0.2), (0, 0, 0.05), INK); q.box((0.095, 0.01, 0.175), (0, -0.012, 0.05), M("glow", (0.65, 0.9, 1.0))); PHONE = q.done()
PX = 500                                                    # the text, full screen
b = STR.Batch("bigphone"); b.box((30, 0.2, 30), (PX, -3, 0), M("bedw", (0.07, 0.1, 0.26))); b.box((2.5, 0.2, 4.9), (PX, 0, 0), INK); b.box((2.3, 0.1, 4.6), (PX, 0.08, 0), WHT); b.box((2.3, 0.05, 0.62), (PX, 0.14, 1.98), M("bar", (0.82, 0.84, 0.88)))
b.box((1.25, 0.05, 0.42), (PX + 0.42, 0.15, 1.1), M("bub2", (0.84, 0.85, 0.88))); b.box((1.25, 0.05, 0.42), (PX + 0.42, 0.15, 0.55), M("bub2", (0.84, 0.85, 0.88))); b.done()
text3d("DO NOT TEXT", 0.25, REDM, None, (PX, 0.2, 1.98), ROT); text3d("we're done", 0.19, INK, None, (PX + 0.42, 0.2, 1.1), ROT); text3d("lose my #", 0.19, INK, None, (PX + 0.42, 0.2, 0.55), ROT)
b = STR.Batch("sent"); b.box((1.15, 0.05, 0.5), (0, 0, 0), M("bub", (0.1, 0.5, 1.0))); SENT = b.done(); SENTT = text3d("u up?", 0.3, WHT, SENT, (0, 0.04, 0), ROT); SENTT.matrix_parent_inverse.identity()
q = STR.Batch("replay"); q.box((0.1, 0.1, 1.2), (0, 0, 0.6), STEEL); q.box((0.7, 0.6, 0.06), (0, 0, 0.03), DARK); q.box((0.85, 0.1, 0.62), (0, -0.32, 1.5), DARK); q.box((0.74, 0.04, 0.5), (0, -0.25, 1.5), M("scr", (0.2, 0.75, 0.4)))
q.box((0.95, 0.72, 0.05), (0, 0.02, 1.86), INK); q.box((0.05, 0.72, 0.7), (0.47, 0.02, 1.5), INK); q.box((0.05, 0.72, 0.7), (-0.47, 0.02, 1.5), INK); q.box((0.9, 0.7, 0.05), (0, 0, 1.17), INK); REPLAY = q.done(); text3d("REPLAY", 0.16, YEL, REPLAY, (-0.5, 0.02, 1.52), (math.pi / 2, 0, -math.pi / 2)).matrix_parent_inverse.identity()
q = STR.Batch("boot"); S_ = 1.0                             # the league office, size 400
q.box((3.2, 1.25, 0.8), (1.6, 0, 0.4), INK); q.box((1.5, 1.2, 1.3), (2.45, 0, 1.3), INK); q.box((3.3, 1.3, 0.16), (1.6, 0, 0.0), WHT); q.box((1.2, 1.0, 7), (2.5, 0, 5.3), M("trou", (0.12, 0.14, 0.3)))
for k in range(3):
    q.box((0.1, 1.0, 0.08), (0.75 + 0.35 * k, 0, 0.84), WHT)
BOOT = q.done()
PROPS = [*FL, NACH, CHIP, PHONE, SENT, REPLAY, BOOT, PLUG, *(c[0] for c in CHUNKS), *(c[0] for c in CONF)]
PARK = V(0, -3000, -500)


def reset(t):
    for p in PEOPLE:
        p.root.location = PARK; p.root.rotation_euler = (0, 0, 0); p.lying = False
    for o in PROPS:
        o.location = PARK; o.rotation_euler = (0, 0, 0)
    for o in TEARS:
        o.hide_render = True
    for o, p in FLAMES:
        o.scale = (1, 1, 0.85 + 0.28 * math.sin(7.3 * t + p) + 0.14 * math.sin(12.1 * t + 2 * p))
    for o, p in BURSTS:
        u = (t * 0.9 + p) % 1.0; k = 0.2 + 1.3 * u if u < 0.8 else 0.01; o.scale = (k, 1, k)
    for o, p, k in BALLOONS:
        o.location = V(*p) + V(0.05 * math.sin(1.3 * t + k), 0, 0.06 * math.sin(1.7 * t + 2 * k))
    closet(0)


def closet(u):
    for o, e in CDOOR:
        o.rotation_euler = (0, 0, e * math.radians(105) * u)


def confetti(t, t0, amt=1.0):
    for o, x, y, p, v in CONF:
        u = (t - t0) * v * 0.55 + p
        if t > t0 and (u % 1.0) > 0:
            o.location = (AX + x + 0.15 * math.sin(3 * t + 9 * p), y, 4.6 * (1 - u % 1.0) + 0.03); o.rotation_euler = (5 * t + 9 * p, 3 * t, 7 * p)


def burst(t, t0):
    """the wall gives up at t0. Pieces fly out in front of the hole and stay where they land"""
    PLUG.location = (HX, PW, 0) if t < t0 else PARK
    for o, x, z, vx, vy, vz, wx, wy in CHUNKS:
        if t < t0:
            continue
        u = t - t0; tl = (vz + math.sqrt(vz * vz + 2 * 9.8 * (z - 0.1))) / 9.8; q = min(u, tl)
        o.location = (x + vx * 0.8 * q, PW + 0.25 + vy * q, max(0.1, z + vz * q - 4.9 * q * q)); o.rotation_euler = (wx * q if u < tl else math.pi / 2, wy * q if u < tl else 0, wx)


def cry(t, t0=0.0):
    s = REF.s
    for k, o in enumerate(TEARS):
        u = (t * 1.5 + k * 0.17) % 1.0; sd = -1 if k % 2 else 1
        if t > t0:
            o.hide_render = False; o.location = (sd * (0.1 + 0.03 * u) * s, (0.215 + 0.02 * u) * s, (0.34 - 0.36 * u) * s)


def fly(o, t, t0, p0, p1, dur=0.34, top=0.5, spin=9.0, drape=True):
    """thrown flag: hand at t0, target at t0+dur, then it stays there"""
    u = clamp((t - t0) / dur); o.location = V(*p0).lerp(V(*p1), u) + V(0, 0, 4 * top * u * (1 - u)); o.rotation_euler = (spin * (1 - u) * (u > 0), 0.5 * spin * (1 - u) * (u > 0), 0.4)
    if t < t0:
        o.location = V(*p0)


def crown(g):
    """top of the head, in world space"""
    MV.fresh(); return g.neck.matrix_world @ V(0, 0.0, 0.76 * g.s)


# ================================================================ timing marks
T_burst = W("00_hook", "enforced") - 0.1; T_three = W("00_hook", "three"); T_kout = W("00_hook", "kicked")
T_quit = W("01_mid", "quits"); T_1204 = W("01_mid", "twelve"); T_nach = W("01_ref", "nachos"); T_sal = W("01_greg", "salad")
T_jan = L["02_gym"]; T_forty = W("02_ref", "forty"); T_rest = W("02_greg", "resting")
T_two = W("03_two", "two"); T_opens = W("03_two", "greg"); T_ex = W("03_two", "ex's"); T_up = W("03_greg", "up"); T_desp = W("03_s", "desperation"); T_outta = W("03_s", "outta")
T_your = W("04_greg", "your"); T_ass = W("04_ref", "asshole"); T_rev = W("05_rev", "reviewing"); T_onme = W("05_ref", "on"); T_kick = W("06_out", "kicked"); T_land = W("06_out", "twenty-six") if any(w[2].lower().startswith("twenty-six") for w in WJ["06_out"]) else LE["06_out"] - 0.4
T_na = W("06_greg", "nachos"); T_chz = W("06_ref", "cheese")
E_ = 0.12
BITE = ((0.25, 0.75, -0.3), (-0.62, 0.35, 0.7))             # right hand up to the mouth
HOLDT = {"R": ((0.12, 0.38, -0.92), (-0.12, 0.98, 0.05)), "L": ((-0.12, 0.38, -0.92), (0.12, 0.98, 0.05))}
THROWN = ((0.3, 0.85, -0.25), (0.1, 0.98, -0.25))
COCK = ((0.6, -0.1, 0.5), (0.25, -0.35, 0.9))
OUT = ((0.55, 0.45, 0.65), (0.75, 0.3, 0.6))
TEXTING = {"R": ((0.12, 0.45, -0.85), (-0.42, 0.75, 0.5)), "L": ((-0.25, 0.1, -0.95), (-0.15, 0.3, -0.9))}


def tray(g, dz=0.03):
    NACH.location = MV.mid(g) + V(0, 0.0, dz); NACH.rotation_euler = (0, 0, g.root.rotation_euler[2])


def pitch(t, t0):
    """wind up and throw: pose for the right arm, letting go at t0"""
    return mix(COCK, THROWN, CO.ramp(t, t0 - 0.12, t0 + 0.05)) if t > t0 - 0.3 else mix(LOW, COCK, CO.ramp(t, t0 - 0.5, t0 - 0.3))


def phone(g):
    h = MV.hand(g, "R"); a = -g.root.rotation_euler[2]
    PHONE.location = h + V(0.02 * math.cos(a), 0.0, 0.04); PHONE.rotation_euler = (-0.5, 0, -a)


# ================================================================ shots
GP0 = V(-0.75, 0.35)


def s00_hook(t):
    """frame one: a man, his nachos and a wall about to lose"""
    stand(GP, t, GP0.x, GP0.y, 8, "hyped" if t < T_burst else "shocked", hold=HOLDT, amp=0.5); tray(GP); burst(t, T_burst)
    u = CO.ramp(t, T_burst - 0.28, T_burst + 0.45); y = PW - 1.5 + 2.6 * u
    if t > T_burst - 0.3:
        stand(REF, t, HX, y, 0 if u < 0.97 else -8, "stern", MC.SPRINT if u < 0.9 else MC.IDLE, 1.0 if u < 0.9 else 0.5, hold=None if u < 0.9 else {"R": mix(LOW, POINT, CO.ramp(t, T_burst + 0.5, T_burst + 0.75))})
    c = CO.Op((0.35, 5.0, 1.45), (0.3, 0, 1.55), 27, t, 1).push(0, T_burst, 0.08)
    return c.jolt(T_burst, 1.7).streamer(T_burst, T_burst + 0.75, 0.8).punch(W("00_hook", "resolution"), 1.1, 0.2)


def s00_flags(t):
    """three strikes, explained"""
    a = T_three - 0.1; burst(t, T_burst); n = 1 + (t > T_three + 0.34) + (t > W("00_hook", "and"))
    stand(REF, t, 0.35, 0.4, 0, "stern", hold={"R": CHEER, "L": mir(LOW)}, amp=0.4); h = MV.hand(REF, "R")
    for k in range(n):
        FL[k].location = h + V(0.27 * (k - 1), 0.03, 0.2 + 0.1 * (k == 1)); FL[k].rotation_euler = (math.pi / 2 + 0.15, 0.45 * (k - 1), 0)
    stand(GP, t, -1.35, -0.55, 20, "scared", hold=HOLDT, amp=0.5); tray(GP)
    c = CO.Op((0.55, 4.3, 1.5), (0.3, 0.4, 1.85), 31, t, 2).push(a, T_kout, 0.13)
    return c.punch(T_kout, 1.16, 0.18)


def s01_toast(t):
    a = L["01_mid"] - E_; PLUG.location = (HX, PW, 0); confetti(t, a - 2.0); up = CO.ramp(t, T_quit - 0.3, T_quit)
    stand(GP, t, 0, 0.5, 0, "smug", hold={"R": mix(LOW, CHEER, up), "L": mir(LOW)})
    stand(P1, t + 1, 1.45, -0.35, -18, "hyped", hold={"R": CHEER, "L": mir(CHEER)}); stand(P2, t + 2, -1.5, -0.4, 18, "hyped", hold={"R": CHEER, "L": mir(CHEER)})
    return CO.Op((-0.5, 5.2, 1.3), (0, 0, 1.75), 27, t, 3).push(a, T_1204, 0.14).orbit(a, T_1204, 10)


def snack(t, ex="stare", chew=True):
    """four minutes later"""
    PLUG.location = (HX, PW, 0); u = 0.5 + 0.5 * math.sin(6.0 * t) if chew else 0.0
    stand(GP, t, -1.55, -0.25, 24, ex, amp=0.4, hold={"L": ((-0.15, 0.35, -0.93), (0.35, 0.92, 0.02)), "R": mix(BITE, ((0.3, 0.7, -0.5), (-0.5, 0.8, 0.2)), u)})
    h = MV.hand(GP, "L"); NACH.location = h + V(0.12, 0.1, 0.06); CHIP.location = MV.hand(GP, "R") + V(0, 0.04, 0.05)


def s01_snack(t):
    a = T_1204 - 0.12; snack(t, "scared")
    return CO.Op((-0.6, 3.3, 1.4), (-1.5, -0.2, 1.5), 31, t, 4).push(a, L["01_ref"] - E_, 0.14)


RP = V(0.5, 0.2); HATZ = V(0, 0, 0.31)


def s01_ref(t):
    a = L["01_ref"] - E_; rel = T_nach + 0.05; snack(t, "shocked", False); f = face_to(RP, GP.root.location)
    stand(REF, t, RP.x, RP.y, f * 0.68, "stern", hold={"R": pitch(t, rel), "L": mir(LOW)}, amp=0.4); h = MV.hand(REF, "R") + V(0, 0.05, 0.05)
    fly(FL[0], t, rel, h, crown(GP) + HATZ, 0.3, 0.25)
    c = CO.Op((-0.3, 5.6, 1.4), (-0.5, 0.0, 1.65), 28, t, 5).push(a, rel, 0.08)
    return c.punch(T_nach, 1.08, 0.14).jolt(rel + 0.3, 0.8)


def s01_greg(t):
    a = L["01_greg"] - E_; snack(t, "scared" if t < T_sal else "smug", False); FL[0].location = crown(GP) + HATZ; FL[0].rotation_euler = (0.1, 0, 0.4)
    stand(REF, t, RP.x + 0.15, RP.y - 1.0, -40, "bored", MC.ARMS, 0.8)
    return CO.Op((-0.85, 2.7, 1.5), (-1.45, -0.2, 1.5), 32, t, 6).push(a, T_sal, 0.12).punch(T_sal, 1.14, 0.16)


GYG = V(GX + 0.15, 0.1)


def lifters(t, ex="bored"):
    stand(W1, t, GX + 1.75, -0.75, -25, ex, MC.ARMS, 1.0); stand(W2, t + 1, GX + 2.75, -1.3, -28, ex, MC.ARMS, 1.0)
    stand(SKE, t + 2, GX + 3.5, -0.35, -32, "stare", amp=0.15, hold={"R": LOW, "L": mir(LOW)})


def gymgreg(t, ex="neutral", f=6):
    stand(GG, t, GYG.x, GYG.y, f, ex, amp=0.4, hold=TEXTING, look=(0, 14) if ex == "neutral" else None); phone(GG)


def s02_gym(t):
    a = L["02_gym"] - E_; gymgreg(t); lifters(t)
    return CO.Op((GX - 0.5, 4.9, 1.35), (GX + 0.55, 0, 1.45), 31, t, 7).push(a, L["02_ref"], 0.16).orbit(a, L["02_ref"], -8)


GR = V(GX - 1.15, 0.9)


def s02_ref(t):
    """folded arms is the real signal for delay of game"""
    a = L["02_ref"] - E_; gymgreg(t, "neutral"); lifters(t); stand(REF, t, GR.x, GR.y, 10, "stern", MC.ARMS, 1.0)
    return CO.Op((GX - 0.5, 4.9, 1.5), (GX - 0.62, 0.6, 1.62), 30, t, 8).push(a, T_forty, 0.16)


def s02_line(t):
    """pan down the line: somebody didn't make it"""
    a = T_forty - 0.14; gymgreg(t, "neutral"); lifters(t); e = L["02_greg"] - E_
    return CO.Op((GX + 1.0, 4.4, 1.5), (GX + 1.3, -0.5, 1.5), 30, t, 9).refocus(a + 0.3, e - 0.45, (GX + 3.35, -0.45, 1.35), pos=(GX + 2.9, 3.2, 1.45), lens=34).punch(e - 0.3, 1.1, 0.2)


def s02_greg(t):
    a = L["02_greg"] - E_; rel = a + 0.02; gymgreg(t, "stern", 0); cr = crown(GG); fly(FL[1], t, rel, cr + V(-1.5, 1.0, 0.1), cr, 0.3, 0.25)
    return CO.Op((GX + 0.55, 3.2, 1.5), (GYG.x, GYG.y, 1.5), 32, t, 10).push(a, a + 1.1, 0.14).punch(T_rest, 1.12, 0.16)


BP = V(NX + 0.25, 0.25)


def bedgreg(t, ex, f=0, hold=TEXTING, **k):
    stand(GB, t, BP.x, BP.y, f, ex, amp=0.4, hold=hold, **k)
    if hold is TEXTING:
        phone(GB)


def s03_clock(t):
    a = L["03_two"] - E_
    return CO.Op((CK.x - 0.3, CK.y + 2.1, CK.z + 0.45), (CK.x, CK.y, CK.z + 0.25), 40, t, 11).push(a, T_opens, 0.25)


def s03_greg(t):
    a = T_opens - 0.12; bedgreg(t, "neutral" if t < T_ex else "smug", 0, look=(0, 12))
    return CO.Op((NX + 0.9, 3.9, 1.5), (BP.x, BP.y, 1.5), 29, t, 12).push(a, L["03_ref"], 0.16)


RC = V(CLX, PW + 0.52)


def s03_ref(t):
    """he has been in there since the first"""
    a = L["03_ref"] - E_; closet(CO.ramp(t, a - 0.1, a + 0.45)); bedgreg(t, "scared" if t > a + 0.4 else "neutral", 0)
    stand(REF, t, RC.x, RC.y, 12, "stare", amp=0.25, hold={"R": LOW, "L": mir(LOW)})
    return CO.Op((NX + 0.35, 3.7, 1.55), (NX - 0.45, -1.0, 1.55), 28, t, 13).refocus(a + 0.3, a + 0.8, (RC.x + 0.15, RC.y, 1.6), lens=37)


def s03_text(t):
    a = L["03_greg"] - E_; u = CO.ramp(t, T_up - 0.14, T_up + 0.04); SENT.location = (PX - 0.45, 0.16, -0.35 - 1.0 * (1 - u)); k = 0.05 + 0.95 * u; SENT.scale = (k, 1, k)
    return CO.Op((PX + 0.25, 7.6, 0.2), (PX, 0, 0.15), 33, t, 14).push(a, a + 1.0, 0.12).punch(T_up, 1.1, 0.14)


RB = V(NX - 1.05, 0.65)


def s03_s(t):
    """out of the closet at a full sprint"""
    a = L["03_s"] - E_; closet(1); u = CO.ramp(t, a, a + 0.5); y = RC.y + (RB.y - RC.y) * u; x = RC.x + (RB.x - RC.x) * u; rel = T_desp + 0.2
    bedgreg(t, "shocked", -20); stand(REF, t, x, y, 0 if u < 0.95 else 18, "stern", MC.SPRINT if u < 0.9 else MC.IDLE, 1.0 if u < 0.9 else 0.4, hold=None if u < 0.9 else {"R": pitch(t, rel), "L": mir(LOW)})
    if t > rel - 0.35:
        h = MV.hand(REF, "R") + V(0, 0.05, 0.05); fly(FL[2], t, rel, h, crown(GB), 0.3, 0.25)
    c = CO.Op((NX - 0.2, 5.0, 1.45), (NX - 0.35, 0.3, 1.6), 27, t, 15).push(a, rel, 0.14)
    return c.streamer(T_desp - 0.1, T_desp + 0.9, 0.8).punch(T_desp, 1.13, 0.14).jolt(rel + 0.3, 1.0)


def s03_out(t):
    a = T_outta - 0.42; closet(1); u = CO.ramp(t, T_outta - 0.12, T_outta + 0.06); bedgreg(t, "scared", -20); FL[2].location = crown(GB); FL[2].rotation_euler = (0.1, 0, 0.4)
    stand(REF, t, RB.x, RB.y, 8, "stern", hold={"R": mix(((0.5, 0.2, -0.6), (-0.5, 0.5, 0.6)), OUT, u), "L": mir(LOW)}, amp=0.4)
    return CO.Op((NX - 1.5, 3.7, 1.2), (RB.x + 0.05, RB.y, 1.7), 30, t, 16).push(a, T_outta, 0.1).punch(T_outta, 1.18, 0.14)


def s04_greg(t):
    a = L["04_greg"] - E_; closet(1); bedgreg(t, "stern", -22, hold={"R": mix(LOW, POINT, CO.ramp(t, T_your - 0.25, T_your)), "L": mir(LOW)}); FL[2].location = crown(GB); FL[2].rotation_euler = (0.1, 0, 0.4)
    return CO.Op((NX - 0.75, 3.4, 1.5), (BP.x, BP.y, 1.5), 30, t, 17).push(a, a + 1.9, 0.14).punch(T_your, 1.14, 0.16)


def s04_ref(t):
    a = LE["04_greg"] + 0.12; closet(1); stand(REF, t * 0.5, RB.x, RB.y, 14, "stare" if t < a + 0.6 else "sad", hold={"R": LOW, "L": mir(LOW)}, amp=0.3, look=(0, 8 * CO.ramp(t, a, T_ass)))
    return CO.Op((NX - 0.55, 4.0, 1.5), (RB.x, RB.y, 1.66), 31, t, 18).push(a, LE["04_ref"] + 0.1, 0.34)


RV = V(NX - 1.25, 0.2)


def s05_rev(t):
    """under the hood"""
    a = L["05_rev"] - E_; REPLAY.location = (RV.x, RV.y, 0); REPLAY.rotation_euler = (0, 0, math.radians(-90)); closet(1)
    stand(REF, t, RV.x + 0.56, RV.y, -90, "determined", amp=0.3, hold={"R": ((0.15, 0.5, -0.85), (-0.1, 0.9, -0.1)), "L": ((-0.15, 0.5, -0.85), (0.1, 0.9, -0.1))}, look=(0, 16), crouch=0.1)
    stand(GB, t, NX + 0.95, 0.55, -60, "stare", MC.ARMS, 0.8)
    return CO.Op((NX + 0.1, 5.1, 1.5), (NX - 0.35, 0.2, 1.55), 27, t, 19).push(a, a + 1.5, 0.05).punch(T_rev, 1.1, 0.16)


def s05_ref(t):
    """three flags, self-inflicted"""
    a = L["05_ref"] - E_; closet(1); stand(REF, t * 0.6, RB.x + 0.35, RB.y, 4, "sad", hold={"R": LOW, "L": mir(LOW)}, amp=0.3); cry(t); cr = crown(REF)
    for k, t0 in enumerate((W("05_ref", "three"), W("05_ref", "flags"), T_onme)):
        if t > t0 - 0.28:
            off = V((-0.02, 0.05, -0.04)[k], 0.02, 0.05 + 0.055 * k); u = clamp((t - t0 + 0.28) / 0.28); FL[k].location = cr + off + V(0, 0, 1.5 * (1 - u * u)); FL[k].rotation_euler = (4 * (1 - u), 3 * (1 - u), 0.5 * k)
    stand(GB, t, NX + 1.15, -0.25, -40, "sad", amp=0.4)
    return CO.Op((NX - 0.35, 4.0, 1.5), (RB.x + 0.4, RB.y, 1.72), 31, t, 20).push(a, LE["05_ref"], 0.2)


def s06_kick(t):
    """the league office acts"""
    a = L["06_out"] - E_; hit = T_kick + 0.05; gx, rx = KX + 0.95, KX - 0.35; u = max(0.0, t - hit)
    for g, x, ex, w in ((GB, gx, "scared", 1.0), (REF, rx, "sad", 0.85)):
        if t < hit:
            stand(g, t, x, 0.0, 0, ex, amp=0.4, hold={"R": LOW, "L": mir(LOW)})
        else:
            g.set_face("shocked"); MC.act(g, MC.SPRINT, t * 1.3, 0, 0, -90, airborne=True, hold={"R": CHEER, "L": mir(CHEER)}); g.root.rotation_mode = "XYZ"
            g.root.location = (x - 11.5 * u, 0.0, 5.2 * u - 1.5 * u * u + 0.02); g.root.rotation_euler = (0, -2.6 * w * u, g.root.rotation_euler[2])
    bx = gx + 0.36; k = (hit - t) / 0.42 if t < hit else 0.0      # the toe reaches his back on the frame he leaves
    BOOT.location = (bx + 7.5 * clamp(k) - (1.3 * (1 - math.exp(-5 * u))), 0.0, 0.38 + 1.1 * clamp(k)); BOOT.rotation_euler = (0, 0.5 * clamp(k) - 0.22 * (1 - math.exp(-5 * u)), 0)
    if t < hit - 0.42:
        BOOT.location = PARK
    c = CO.Op((KX - 0.3, 7.6, 1.2), (KX + 0.3, 0, 1.9), 30, t, 21).push(a, hit, 0.1)
    return c.jolt(hit, 1.8)


def s06_land(t):
    """special delivery"""
    a = T_land - 0.42
    for g, x, t0 in ((GB, DX - 0.62, T_land), (REF, DX + 0.62, T_land + 0.13)):
        u = clamp((t - t0 + 0.5) / 0.5); z = DZ0 - 1.15 + 7.0 * (1 - u * u) if u < 1 else -200
        if z > DZ0 + 0.9:                                   # feet first, gone below the rim
            g.set_face("shocked"); MC.act(g, MC.IDLE, t, x, DY, 0, airborne=True, hold={"R": CHEER, "L": mir(CHEER)}); g.root.location.z = z
    c = CO.Op((DX - 0.8, 6.4, 1.6), (DX, 0, 1.55), 27, t, 22)
    return c.jolt(T_land + 0.02, 1.3).jolt(T_land + 0.15, 1.0)


def bin2(t, gx="sad", rx="sad"):
    up = CO.ramp(t, L["06_greg"] - E_ - 0.15, L["06_greg"] + 0.2); z = DZ0 - 0.0; give = CO.ramp(t, T_na - 0.3, T_na)
    stand(GB, t, DX - 0.64, DY - 0.1, mix_a(0, 22, give), gx, z=z, amp=0.3, hold={"R": ((0.2, 0.42, -0.88), (-0.15, 0.98, 0.1)), "L": ((-0.15, 0.42, -0.88), (0.2, 0.98, 0.1))}); tray(GB, 0.02); NACH.location.y = max(NACH.location.y, DY + 0.35)
    stand(REF, t + 1, DX + 0.64, DY - 0.1, -14, rx, z=z, amp=0.3, hold={"R": LOW, "L": mir(LOW)}); cry(t)
    for k in range(3):
        FL[k].location = crown(REF) + V((-0.02, 0.05, -0.04)[k], 0.02, 0.05 + 0.055 * k); FL[k].rotation_euler = (0.06 * k, 0, 0.5 * k)


def mix_a(a, b, u):
    return a + (b - a) * u


def s06_greg(t):
    a = LE["06_out"] + 0.12; bin2(t)
    return CO.Op((DX - 0.55, 4.3, 1.95), (DX - 0.1, 0, 2.0), 30, t, 23).push(a, a + 1.4, 0.1)


def s06_ref(t):
    a = LE["06_greg"] + 0.12; bin2(t)
    c = CO.Op((DX + 0.85, 3.3, 2.0), (DX + 0.5, 0, 2.15), 32, t, 24).push(a, T_chz - 0.25, 0.1)
    return c.refocus(T_chz - 0.15, DUR - 0.1, (DX, 0, 1.75), pos=(DX + 0.2, 5.6, 1.7), lens=28)


SHOTS_ = [("s00_hook", None, s00_hook), ("s00_flags", T_three - 0.1, s00_flags), ("s01_toast", L["01_mid"] - E_, s01_toast), ("s01_snack", T_1204 - 0.12, s01_snack), ("s01_ref", L["01_ref"] - E_, s01_ref), ("s01_greg", L["01_greg"] - E_, s01_greg),
          ("s02_gym", L["02_gym"] - E_, s02_gym), ("s02_ref", L["02_ref"] - E_, s02_ref), ("s02_line", T_forty - 0.14, s02_line), ("s02_greg", L["02_greg"] - E_, s02_greg),
          ("s03_clock", L["03_two"] - E_, s03_clock), ("s03_greg", T_opens - 0.12, s03_greg), ("s03_ref", L["03_ref"] - E_, s03_ref), ("s03_text", L["03_greg"] - E_, s03_text), ("s03_s", L["03_s"] - E_, s03_s), ("s03_out", T_outta - 0.42, s03_out),
          ("s04_greg", L["04_greg"] - E_, s04_greg), ("s04_ref", LE["04_greg"] + 0.12, s04_ref), ("s05_rev", L["05_rev"] - E_, s05_rev), ("s05_ref", L["05_ref"] - E_, s05_ref),
          ("s06_kick", L["06_out"] - E_, s06_kick), ("s06_land", T_land - 0.42, s06_land), ("s06_greg", LE["06_out"] + 0.12, s06_greg), ("s06_ref", LE["06_greg"] + 0.12, s06_ref)]


def shot(fn):
    def f(t):
        reset(t); c = fn(t); WD.settle(); c.shoot()
    return f


_st = [0.0 if q is None else q for n, q, f in SHOTS_]
assert all(y > x for x, y in zip(_st, _st[1:])), [(n, round(q, 2)) for (n, _, _), q in zip(SHOTS_, _st)]
SHOTS = [(n, _st[i], _st[i + 1] if i + 1 < len(_st) else DUR, shot(f), False) for i, (n, q, f) in enumerate(SHOTS_)]
json.dump([[n, x, y] for n, x, y, f, q in SHOTS], open(os.path.join(HERE, "shots.json"), "w"))
json.dump(dict(whips=[], burst=T_burst, three=T_three, kout=T_kout, toast=L["01_mid"] - E_, t1204=T_1204, f1=T_nach + 0.35, salad=T_sal, gym=T_jan - E_, forty=T_forty, f2=L["02_greg"] + 0.2, clock=L["03_two"] - E_, closet=L["03_ref"] - E_, up=T_up, desp=T_desp, f3=T_desp + 0.5, s1=W("03_s", "unnecessary"), s2=W("03_s", "fucking"), out0=T_outta - 0.42, outta=T_outta,
               your=T_your, ass=T_ass, rev=T_rev, r1=W("05_ref", "three"), r2=W("05_ref", "flags"), r3=T_onme, kick=T_kick + 0.05, land=T_land, na=T_na, chz=T_chz), open(os.path.join(HERE, "marks.json"), "w"))
LEAD = {"s00_hook": [GP], "s00_flags": [REF], "s01_toast": [GP], "s01_snack": [GP], "s01_ref": [REF], "s01_greg": [GP], "s02_gym": [GG], "s02_ref": [REF], "s02_greg": [GG], "s03_greg": [GB], "s03_s": [REF], "s03_out": [REF], "s04_greg": [GB], "s04_ref": [REF], "s05_ref": [REF], "s06_greg": [GB, REF], "s06_ref": [REF]}
WALLS = [(V(-3.5, -1.5, 0.48), V(1.0, 0.42, 0.5)), (V(BNX, BNY, 0.48), V(0.75, 0.21, 0.07)), (V(BNX - 0.8, BNY, 0.62), V(0.05, 0.9, 0.62)), (V(NX + 2.5, -1.7, 0.35), V(0.95, 0.75, 0.35)), (V(DX, DY + 0.85, 0.78), V(1.5, 0.05, 0.68)), (V(DX, DY - 0.85, 0.78), V(1.5, 0.05, 0.68))]

if __name__ == "__main__":
    if "audit" in sys.argv: MV.audit(SHOTS, PEOPLE, WALLS)
    if "faces" in sys.argv: MV.faces(SHOTS, LEAD)
    if not {"audit", "faces"} & set(sys.argv): run(SHOTS, DUR)
