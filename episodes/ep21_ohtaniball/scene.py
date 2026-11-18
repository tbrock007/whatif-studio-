"""Ep21: What if Shohei Ohtani hit a baseball so hard it never came down?  One ball, one continuous flight path through
five sets spread across one world: the ballpark (south), a taco shack drive-thru (east lot), the city street (street kit),
a backyard wedding (west lawn) and low orbit (a starfield dome far away), then back to the ballpark where the goose ref
is the home plate umpire.  python3 scene.py chunk|multi|times|plan ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="street")
from goof import *
import street as STR
from goose import goose_template, hero_goose, waddle
import world as WD
from mathutils import Matrix, Euler
import random as _rnd
TAU = 2 * math.pi

TM = json.load(open(os.path.join(HERE, "timing.json")))
DUR = TM[-1]["end"] + 0.35
B = json.load(open(os.path.join(HERE, "beats.json")))
WD.CAM.data.clip_end = 6000
ST = "slab"
_R = _rnd.Random(21)
STR.build_street()
for _o in bpy.data.objects:                         # the street kit's bright morning blows out on the render farm: tone it down
    if _o.type == "LIGHT" and _o.data.type == "SUN":
        _o.data.energy = 2.2
bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.75
WD.ball.hide_render = True
INK = smat("ink", (0.02, 0.02, 0.025), ST)
WHT = smat("white", (0.95, 0.95, 0.95), ST)
REDM = smat("xred", (0.85, 0.1, 0.12), ST)
YELM = smat("xyel", (0.98, 0.82, 0.12), ST)
STEEL = smat("steel", (0.62, 0.64, 0.68), ST, gloss=True)
GLASSM = STR.glow("shard", (0.7, 0.85, 1.0), 0.8, alpha=0.6)


def V(x, y, z=0.0):
    return Vector((x, y, z))


# ================================================================ the ballpark (home plate at S, centre field toward +y)
S = V(0, -700)
BP = STR.Batch("ballpark")
GRASS = smat("bgrass", (0.2, 0.5, 0.16), ST); GRASS2 = smat("bgrass2", (0.24, 0.56, 0.19), ST)
DIRT = smat("dirt", (0.62, 0.4, 0.24), ST); WALLB = smat("fence", (0.1, 0.25, 0.45), ST)
SEATM = [smat(f"seat{k}", c, ST) for k, c in enumerate([(0.3, 0.32, 0.38), (0.36, 0.38, 0.44)])]
BP.box((420, 420, 0.2), (S.x, S.y + 60, -0.13), GRASS)
for k in range(10):                                                     # mowed stripes
    BP.box((200, 6.0, 0.01), (S.x, S.y + 8 + k * 12, 0.0), GRASS2)
BP.box((30, 30, 0.02), (S.x, S.y + 19.4, 0.012), DIRT, rz=math.pi / 4)  # infield dirt
BP.box((24, 24, 0.02), (S.x, S.y + 19.4, 0.016), GRASS, rz=math.pi / 4)
BP.cyl(2.7, 0.25, (S.x, S.y + 18.4, 0.12), DIRT, seg=16)                # mound
BP.box((0.6, 0.15, 0.04), (S.x, S.y + 18.4, 0.26), WHT)                 # rubber
BP.cyl(3.4, 0.02, (S.x, S.y, 0.018), DIRT, seg=16)                     # home plate circle
BP.box((0.43, 0.43, 0.02), (S.x, S.y, 0.03), WHT, rz=math.pi / 4)
for sx in (-1, 1):
    BP.box((0.05, 1.8, 0.005), (S.x + sx * 0.55, S.y, 0.032), WHT); BP.box((0.05, 1.8, 0.005), (S.x + sx * 1.75, S.y, 0.032), WHT)
    BP.box((1.25, 0.05, 0.005), (S.x + sx * 1.15, S.y + 0.9, 0.032), WHT); BP.box((1.25, 0.05, 0.005), (S.x + sx * 1.15, S.y - 0.9, 0.032), WHT)
for bx, by in ((19.4, 19.4), (0, 38.8), (-19.4, 19.4)):
    BP.box((0.4, 0.4, 0.08), (S.x + bx, S.y + by, 0.05), WHT, rz=math.pi / 4)
for sx in (-1, 1):                                                      # foul lines
    BP.box((0.1, 130, 0.005), (S.x + sx * 46, S.y + 46, 0.02), WHT, rz=-sx * math.pi / 4)
FR = 95.0
for k in range(36):                                                     # outfield wall (an arc), then bleachers behind it
    a0 = math.radians(-50 + k * 100 / 36); a1 = math.radians(-50 + (k + 1) * 100 / 36); am = (a0 + a1) / 2
    seg = FR * (a1 - a0) + 0.2
    BP.box((seg, 0.8, 3.2), (S.x + FR * math.sin(am), S.y + FR * math.cos(am), 1.6), WALLB, rz=-am)
    for r in range(8):
        rr = FR + 2.5 + r * 2.0
        BP.box((rr * (a1 - a0) + 0.2, 2.0, 1.0 + r * 1.3), (S.x + rr * math.sin(am), S.y + rr * math.cos(am), (1.0 + r * 1.3) / 2 + 2.0), SEATM[r % 2], rz=-am)
for k in range(30):                                                     # stands behind home plate
    a0 = math.radians(130 + k * 100 / 30); a1 = math.radians(130 + (k + 1) * 100 / 30); am = (a0 + a1) / 2
    for r in range(10):
        rr = 22 + r * 2.0
        BP.box((rr * (a1 - a0) + 0.2, 2.0, 0.8 + r * 1.2), (S.x + rr * math.sin(am), S.y + rr * math.cos(am), (0.8 + r * 1.2) / 2), SEATM[r % 2], rz=-am)
BP.box((14, 0.3, 3.5), (S.x, S.y - 18, 1.75), smat("backstop", (0.15, 0.17, 0.2), ST))
# scoreboard over centre field
SB = V(S.x, S.y + 116, 0)
BP.box((0.8, 0.8, 16), (SB.x - 9, SB.y + 0.6, 8), STEEL); BP.box((0.8, 0.8, 16), (SB.x + 9, SB.y + 0.6, 8), STEEL)
BP.box((26, 1.4, 12), (SB.x, SB.y + 0.8, 20), INK)
BP.done().visible_shadow = False
SCREEN = STR.Batch("sbscreen"); SCREEN.box((24, 0.1, 10), (0, 0, 0), STR.glow("sbglow", (0.08, 0.12, 0.3), 1.2)); SCREEN = SCREEN.done()
SCREEN.location = (SB.x, SB.y + 0.05, 20); SCREEN.visible_shadow = False
for txt, z, col in (("OHTANI  17", 23.0, (0.98, 0.82, 0.12)), ("BALLS 1   STRIKES 2", 19.6, (0.97, 0.97, 0.97)), ("OUTS 2", 16.6, (0.97, 0.97, 0.97))):
    STR.sign_text(txt, 1.7 if z > 22 else 1.3, col, (SB.x, SB.y - 0.06, z), rz=0)
# crowd: little coloured people dots on the bleachers
CRB = STR.Batch("crowd")
CCOL = [smat(f"cr{k}", c, ST) for k, c in enumerate([(0.85, 0.2, 0.25), (0.2, 0.45, 0.8), (0.95, 0.85, 0.75), (0.3, 0.6, 0.35), (0.98, 0.98, 0.98), (0.95, 0.65, 0.15)])]
for k in range(1400):
    if k < 900:
        am = math.radians(_R.uniform(-49, 49)); r = _R.randrange(8); rr = FR + 2.5 + r * 2.0; z = 2.0 + 1.0 + r * 1.3
    else:
        am = math.radians(_R.uniform(132, 228)); r = _R.randrange(10); rr = 22 + r * 2.0; z = 0.8 + r * 1.2
    p = V(S.x + rr * math.sin(am), S.y + rr * math.cos(am), z)
    CRB.box((0.45, 0.35, 0.55), (p.x, p.y, p.z + 0.27), CCOL[k % 6], rz=-am); CRB.ico(0.17, (p.x, p.y, p.z + 0.7), CCOL[2 if k % 3 else 3])
CRB.done().visible_shadow = False
SHARDS = []                                                             # scoreboard screen shards
for k in range(30):
    o = ico(f"sbshard{k}", 0.35, (0, -3000, -500), smat("sbshardm", (0.1, 0.15, 0.35), ST), None, 1); o.scale = (1.4, 0.2, 1.0); o.visible_shadow = False
    SHARDS.append((o, V(_R.uniform(-6, 6), _R.uniform(2, 10), _R.uniform(-2, 6)), V(_R.uniform(-8, 8), _R.uniform(-8, 8), _R.uniform(-8, 8))))

# ================================================================ the taco shack (east lot)
T0 = V(72, 40)
TB = STR.Batch("tacoshack")
TB.box((40, 30, 0.03), (T0.x, T0.y + 4, 0.025), smat("lotasph", (0.16, 0.16, 0.18), ST))
SHACKM = smat("shack", (0.95, 0.62, 0.2), ST); TRIMM = smat("shacktrim", (0.55, 0.15, 0.4), ST)
TB.box((10, 8, 0.3), (T0.x, T0.y, 4.6), TRIMM)                          # roof
for sx in (-1, 1):
    TB.box((0.3, 8, 4.5), (T0.x + sx * 5, T0.y, 2.25), SHACKM)
TB.box((10, 0.3, 4.5), (T0.x, T0.y - 4, 2.25), SHACKM)
TB.box((3.0, 0.3, 4.5), (T0.x - 3.5, T0.y + 4, 2.25), SHACKM); TB.box((5.0, 0.3, 4.5), (T0.x + 2.5, T0.y + 4, 2.25), SHACKM)   # north wall, gap = drive-thru window
TB.box((2.0, 0.3, 1.1), (T0.x - 1.0, T0.y + 4, 0.55), SHACKM); TB.box((2.0, 0.3, 2.3), (T0.x - 1.0, T0.y + 4, 3.35), SHACKM)
TB.box((2.4, 0.6, 0.12), (T0.x - 1.0, T0.y + 4.25, 1.12), STEEL)       # window sill
TB.box((0.2, 3.0, 1.6), (T0.x - 5.1, T0.y - 1.0, 2.0), smat("frontwin", (0.4, 0.55, 0.7), ST, gloss=True))
TB.box((0.08, 0.08, 4.2), (T0.x - 5.0, T0.y - 3.8, 6.8), STEEL)
TB.box((0.3, 5.5, 1.8), (T0.x - 5.0, T0.y - 1.0, 6.3), TRIMM)            # roof sign board
for k in range(10):                                                     # drive-thru lane arrows / curb
    TB.box((0.2, 0.2, 0.15), (T0.x - 12 + k * 2.4, T0.y + 8.0, 0.08), smat("curbY", (0.95, 0.8, 0.1), ST))
TB.done()
STR.sign_text("TACO SHACK", 0.8, (0.98, 0.82, 0.12), (T0.x - 5.2, T0.y - 1.0, 6.05), rz=-math.pi / 2)
STR.sign_text("DRIVE THRU", 0.28, (0.97, 0.97, 0.97), (T0.x - 1.0, T0.y + 4.17, 2.55), rz=math.pi)
TWIN = [STR.Batch(f"twin{k}") for k in range(2)]
TWIN[0].box((0.06, 3.0, 1.6), (0, 0, 0), STR.glow("tw0", (0.6, 0.78, 0.92), 0.3, alpha=0.35)); TWIN[0] = TWIN[0].done(); TWIN[0].location = (T0.x - 5.2, T0.y - 1.0, 2.0)
TWIN[1].box((2.0, 0.05, 1.0), (0, 0, 0), STR.glow("tw1", (0.6, 0.78, 0.92), 0.3, alpha=0.35)); TWIN[1] = TWIN[1].done(); TWIN[1].location = (T0.x - 1.0, T0.y + 4.1, 1.7)
CAR = STR.Car("dudecar", "sedan", (0.15, 0.5, 0.35), roof=False)
CAR_P = V(T0.x - 1.3, T0.y + 6.15)
TURN = float(os.environ.get("TURN", "70"))
STR.wheel(CAR)
BURR = STR.Batch("burrito"); BURR.cyl(0.07, 0.26, (0, 0, 0), smat("tortilla", (0.92, 0.8, 0.55), ST), seg=8, rot=(0, math.pi / 2, 0))
BURR.cyl(0.072, 0.06, (0.1, 0, 0), smat("foil", (0.8, 0.82, 0.85), ST, gloss=True), seg=8, rot=(0, math.pi / 2, 0)); BURR = BURR.done()
SALSA = [ico(f"salsa{k}", 0.05, (0, -3000, -500), smat("salsa", (0.75, 0.15, 0.08), ST), None, 1) for k in range(14)]
TSHARD = [ico(f"tshard{k}", 0.12, (0, -3000, -500), GLASSM, None, 1) for k in range(24)]
for o in TSHARD:
    o.scale = (1.0, 0.15, 0.8); o.visible_shadow = False
TSV = [V(_R.uniform(-2, 2), _R.uniform(-2, 2), _R.uniform(1, 4)) for _ in TSHARD]

# ================================================================ the street (street kit): stop sign, cop car, bald guy
SS = V(11.9, 72)
SGB = STR.Batch("stopsign"); SGB.cyl(0.06, 2.4, (0, 0, 1.2), STEEL, seg=6)
SGB.cyl(0.45, 0.05, (0, 0, 2.6), REDM, seg=8, rot=(math.pi / 2, 0, math.pi / 8)); SGB.cyl(0.47, 0.04, (0, 0.01, 2.6), WHT, seg=8, rot=(math.pi / 2, 0, math.pi / 8))
STOPS = SGB.done(); STOPS.location = SS
st_txt = STR.sign_text("STOP", 0.24, (0.97, 0.97, 0.97), (0, 0.03, 2.52), rz=math.pi); st_txt.parent = STOPS
COP = STR.Car("copcar", "sedan", (0.95, 0.95, 0.95), roof=True)
COP_P = V(9.0, 52.0)
CB2 = STR.Batch("copdeco"); CB2.box((1.92, 1.6, 0.35), (0, 1.3, 0.63), INK); CB2.box((1.92, 1.0, 0.35), (0, -1.6, 0.63), INK)
LBR = STR.glow("lbred", (1.0, 0.1, 0.1), 4.0); LBB = STR.glow("lbblue", (0.1, 0.3, 1.0), 4.0)
CB2.box((0.5, 0.3, 0.15), (-0.3, -0.15, 1.65), LBR); CB2.box((0.5, 0.3, 0.15), (0.3, -0.15, 1.65), LBB); CB2.box((1.3, 0.35, 0.06), (0, -0.15, 1.56), INK)
COPD = CB2.done(); COPD.parent = COP.root
STR.sign_text("POLICE", 0.3, (0.97, 0.97, 0.97), (0.97, 0.0, 0.62), rz=math.pi / 2).parent = COP.root
BALD_P = V(-12.6, 30.0)
WIN_HIT = V(-15.35, 44.0, 5.0)

# ================================================================ the wedding (west lawn)
WL = V(-70, 160)
WB = STR.Batch("wedding")
WB.box((30, 30, 0.03), (WL.x, WL.y, 0.02), smat("wlawn", (0.3, 0.6, 0.22), ST))
WB.box((1.4, 14, 0.02), (WL.x, WL.y - 4, 0.045), WHT)                   # aisle runner
FLOW = [smat(f"flw{k}", c, ST) for k, c in enumerate([(0.95, 0.5, 0.65), (0.98, 0.95, 0.95), (0.9, 0.3, 0.4)])]
for sx in (-1, 1):                                                      # the arch
    WB.box((0.18, 0.18, 2.8), (WL.x + sx * 1.3, WL.y + 3.4, 1.4), WHT)
for k in range(9):
    a = math.pi * k / 8
    WB.box((0.2, 0.2, 0.5), (WL.x + 1.3 * math.cos(a), WL.y + 3.4, 2.8 + 0.7 * math.sin(a)), WHT, rx=0)
    WB.ico(0.16, (WL.x + 1.3 * math.cos(a), WL.y + 3.35, 2.85 + 0.7 * math.sin(a)), FLOW[k % 3])
for r in range(4):                                                      # chairs both sides
    for c in range(4):
        for sx in (-1, 1):
            p = V(WL.x + sx * (1.4 + c * 0.75), WL.y - 2.0 - r * 1.4)
            WB.box((0.5, 0.5, 0.06), (p.x, p.y, 0.45), WHT); WB.box((0.5, 0.06, 0.55), (p.x, p.y - 0.25, 0.72), WHT)
            for lx in (-0.2, 0.2):
                WB.box((0.04, 0.04, 0.45), (p.x + lx, p.y, 0.22), WHT)
CAKE_P = V(WL.x + 3.0, WL.y + 2.4)
WB.box((1.4, 0.9, 0.05), (CAKE_P.x, CAKE_P.y, 0.9), WHT); WB.box((1.5, 1.0, 0.86), (CAKE_P.x, CAKE_P.y, 0.45), smat("tablecloth", (0.97, 0.94, 0.9), ST))
WB.done()
CAKE = STR.Batch("cake")
for k, (r, h) in enumerate([(0.42, 0.28), (0.32, 0.25), (0.22, 0.22)]):
    CAKE.cyl(r, h, (0, 0, 0.95 + sum(x[1] for x in [(0.42, 0.28), (0.32, 0.25), (0.22, 0.22)][:k]) + h / 2), smat("cakem", (0.98, 0.96, 0.92), ST), seg=14)
CAKE.ico(0.06, (0, 0, 1.75), FLOW[0]); CAKE.ico(0.05, (0.05, 0.03, 1.73), FLOW[2])
CAKEO = CAKE.done(); CAKEO.location = CAKE_P
FROST = []
for k in range(40):
    o = ico(f"frost{k}", 0.06 + 0.04 * _R.random(), (0, -3000, -500), smat("frostm", (0.98, 0.62, 0.78), ST), None, 1); o.visible_shadow = False
    FROST.append(o)
FROSTV = [V(_R.uniform(-5.5, -1.5), _R.uniform(-1.5, 1.5), _R.uniform(1.0, 3.5)) for _ in FROST]
CAKEP = [ico(f"cakechunk{k}", 0.12, (0, -3000, -500), smat("cakem", (0.98, 0.96, 0.92), ST), None, 1) for k in range(10)]
CAKEPV = [V(_R.uniform(-3, 3), _R.uniform(-3, 3), _R.uniform(2, 5)) for _ in CAKEP]

# ================================================================ low orbit: a black star dome, the planet, an astronaut
SP = V(5000, 5000, 0)
DOME = ico("spacedome", 800.0, tuple(SP), STR.glow("space", (0.005, 0.005, 0.02), 1.0), None, 2); DOME.visible_shadow = False
STB = STR.Batch("stars")
STARM = STR.glow("star", (1.0, 1.0, 0.95), 6.0)
for k in range(500):
    d = V(_R.gauss(0, 1), _R.gauss(0, 1), _R.gauss(0, 1)).normalized()
    STB.ico(_R.uniform(0.8, 2.2), tuple(SP + d * 760), STARM)
STB.done().visible_shadow = False
ER = 60.0
EARTH = ico("earth", ER, tuple(SP), smat("ocean", (0.1, 0.32, 0.75), ST), None, 3)
LAND = STR.Batch("land")
LANDM = smat("landm", (0.25, 0.55, 0.22), ST); ICEM = smat("icem", (0.95, 0.97, 1.0), ST); CLOUDM = smat("cloudm", (0.98, 0.98, 1.0), ST)
for k in range(60):
    d = V(_R.gauss(0, 1), _R.gauss(0, 1), _R.gauss(0, 0.8)).normalized()
    LAND.ico(_R.uniform(6, 14), tuple(SP + d * (ER - 3.0)), LANDM, sz=(1.0, 1.0, 0.45))
for sz in (-1, 1):
    LAND.ico(14, tuple(SP + V(0, 0, sz * (ER - 4.0))), ICEM, sz=(1.0, 1.0, 0.4))
for k in range(40):
    d = V(_R.gauss(0, 1), _R.gauss(0, 1), _R.gauss(0, 1)).normalized()
    LAND.ico(_R.uniform(3, 6), tuple(SP + d * (ER + 1.5)), CLOUDM, sz=(1.6, 1.0, 0.3))
LAND.done()
ATMO = ico("atmo", ER + 4.0, tuple(SP), STR.glow("atmom", (0.4, 0.7, 1.0), 0.6, alpha=0.18), None, 3); ATMO.visible_shadow = False
ORB = ER + 14.0
AST_P = SP + V(0, -ORB, 8.0)                                           # the astronaut floats on the orbit, facing the camera side
SPACE_SUN = None

# ================================================================ cast
SKO = (0.92, 0.76, 0.6)
DODB = (0.05, 0.25, 0.6)
ohtani = Goof("ohtani", 1.9, dict(jersey=(0.97, 0.97, 0.97), sleeves=True, trim=DODB, number=17, pants=(0.95, 0.95, 0.95), shoes=(0.06, 0.06, 0.08)),
              dict(skin=SKO, hair=(0.05, 0.04, 0.04), hair_style="short", build=1.05, visor=DODB), faces=("determined", "stare", "hyped", "shocked", "bored"))
pitcher = Goof("pitcher", 1.85, dict(jersey=(0.55, 0.12, 0.15), sleeves=True, trim=(0.95, 0.95, 0.95), number=44, pants=(0.85, 0.85, 0.85), shoes=(0.06, 0.06, 0.08)),
               dict(skin=(0.85, 0.66, 0.5), hair=(0.4, 0.25, 0.12), hair_style="short", beard=(0.4, 0.25, 0.12), beard_style="full", visor=(0.55, 0.12, 0.15)),
               faces=("stern", "shocked"))
catcher = Goof("catcher", 1.75, dict(jersey=(0.55, 0.12, 0.15), sleeves=True, trim=(0.95, 0.95, 0.95), pants=(0.85, 0.85, 0.85), shoes=(0.06, 0.06, 0.08)),
               dict(skin=(0.55, 0.37, 0.25), hair=(0.05, 0.05, 0.05), hair_style="buzz", visor=(0.55, 0.12, 0.15)), faces=("stern", "shocked"))
dude = Goof("dude", 1.78, dict(jersey=(0.95, 0.75, 0.2), sleeves=False, pants=(0.2, 0.25, 0.4), shoes=(0.9, 0.9, 0.9)),
            dict(skin=(0.93, 0.78, 0.66), hair=(0.55, 0.35, 0.15), hair_style="flat", beard=(0.55, 0.35, 0.15), beard_style="stubble"), faces=("hyped", "shocked", "stern"))
baldy = Goof("baldy", 1.82, dict(jersey=(0.3, 0.55, 0.85), sleeves=False, pants=(0.75, 0.65, 0.45), shoes=(0.5, 0.3, 0.15)),
             dict(skin=(0.95, 0.78, 0.68), hair=None, hair_style="bald", build=1.3, glasses=True), faces=("bored", "shocked", "sad", "flop"))
bride = Goof("bride", 1.68, dict(jersey=(0.99, 0.99, 0.99), sleeves=False, trim=(0.99, 0.99, 0.99), pants=(0.99, 0.99, 0.99), shoes=(0.99, 0.99, 0.99)),
             dict(skin=(0.9, 0.72, 0.58), hair=(0.3, 0.18, 0.1), hair_style="bun", female=True), faces=("hyped", "shocked", "stern", "stare"))
groom = Goof("groom", 1.82, dict(jersey=(0.08, 0.08, 0.1), sleeves=True, trim=(0.97, 0.97, 0.97), pants=(0.08, 0.08, 0.1), shoes=(0.04, 0.04, 0.05)),
             dict(skin=(0.6, 0.42, 0.3), hair=(0.05, 0.04, 0.04), hair_style="short"), faces=("hyped", "shocked", "scared"))
astro = Goof("astro", 1.8, dict(jersey=(0.92, 0.92, 0.94), sleeves=True, trim=(0.9, 0.3, 0.1), pants=(0.92, 0.92, 0.94), shoes=(0.85, 0.85, 0.88)),
             dict(skin=(0.93, 0.8, 0.68), hair=(0.4, 0.28, 0.15), hair_style="short", beard=(0.4, 0.28, 0.15), beard_style="stubble"), faces=("bored", "shocked", "stare"))
# veil, bow tie, astronaut bubble + pack
VEIL = ico("veil", 0.3 * bride.s, (0, -0.13 * bride.s, 0.45 * bride.s), STR.glow("veilm", (1.0, 1.0, 1.0), 0.4, alpha=0.55), bride.neck, 2); VEIL.scale = (1.1, 0.5, 1.4)
box("bowtie", (0.1 * groom.s, 0.03, 0.05 * groom.s), (0, 0.15 * groom.s, 0.47 * groom.s), INK, groom.torso)
BUBBLE = ico("bubble", 0.47 * astro.s, (0, 0, 0.32 * astro.s), STR.glow("bubm", (0.75, 0.88, 1.0), 0.25, alpha=0.22), astro.neck, 3); BUBBLE.visible_shadow = False
box("pack", (0.36 * astro.s, 0.2 * astro.s, 0.48 * astro.s), (0, -0.22 * astro.s, 0.26 * astro.s), smat("packm", (0.85, 0.85, 0.88), ST), astro.torso)
GUESTS = []
for k in range(12):
    g = STR.Batch(f"guest{k}")
    cm = smat(f"gcoat{k % 5}", [(0.2, 0.25, 0.45), (0.6, 0.3, 0.45), (0.15, 0.15, 0.17), (0.4, 0.55, 0.75), (0.75, 0.6, 0.35)][k % 5], ST)
    g.cyl(0.22, 0.6, (0, 0, 0.75), cm, seg=8, r2=0.18); g.ico(0.2, (0, 0, 1.22), smat(f"gsk{k % 3}", [(0.93, 0.78, 0.66), (0.55, 0.37, 0.25), (0.8, 0.6, 0.45)][k % 3], ST), sz=(1, 0.95, 1.15))
    g.ico(0.205, (0, -0.03, 1.29), smat(f"ghair{k % 3}", [(0.1, 0.07, 0.05), (0.55, 0.35, 0.15), (0.85, 0.8, 0.75)][k % 3], ST), sz=(1, 0.95, 0.7))
    g.box((0.14, 0.02, 0.05), (0, 0.19, 1.22), INK)
    o = g.done(); GUESTS.append(o)
GUEST_SPOTS = [V(WL.x + sx * (1.4 + c * 0.75), WL.y - 2.0 - r * 1.4) for r in range(3) for c in (0, 2) for sx in (-1, 1)]
PEOPLE = [ohtani, pitcher, catcher, dude, baldy, bride, groom, astro]
REFT = goose_template("ref_tpl", ref=True)
GOOSE = hero_goose(REFT, "ref_goose")
RINGS = STR.honk_rings("honk", 3)
# the bat: a tapered cylinder along +z from the grip
BATB = STR.Batch("bat"); BATB.cyl(0.03, 0.3, (0, 0, 0.0), smat("batgrip", (0.1, 0.1, 0.12), ST), seg=8)
BATB.cyl(0.032, 0.86, (0, 0, 0.55), smat("batwood", (0.78, 0.6, 0.38), ST), seg=8, r2=0.062); BATO = BATB.done(); BATO.rotation_mode = "QUATERNION"
GLOVEM = smat("mitt", (0.45, 0.25, 0.1), ST)
MITT = ico("mitt", 0.14, (0, 0, -0.03), GLOVEM, catcher.limbs["L"]["hand"], 1, (1.0, 0.8, 1.2))

# the ball + a comet trail so it reads at any speed
BALL = ico("hball", 0.11, (0, -3000, -500), WHT, None, 2)
for sgn in (-1, 1):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.112, minor_radius=0.008, location=(0, 0, 0))
    sm = bpy.context.object; sm.data.materials.append(REDM); sm.parent = BALL; sm.rotation_euler = (math.radians(70 * sgn), 0, 0)
TRAILM = STR.glow("trail", (1.0, 0.85, 0.4), 3.0, alpha=0.7)
TRAIL = []
for k in range(16):
    o = ico(f"trail{k}", 0.1, (0, -3000, -500), TRAILM, None, 1); o.visible_shadow = False; TRAIL.append(o)

POWM = STR.glow("pow", (1.0, 0.95, 0.6), 5.0, alpha=0.85)
POW = ico("powburst", 0.25, (0, -3000, -500), POWM, None, 1); POW.visible_shadow = False
POWS = []
for k in range(8):
    pb = STR.Batch(f"powray{k}"); pb.box((0.05, 0.05, 0.5), (0, 0, 0.45), POWM); o = pb.done(); o.visible_shadow = False
    POWS.append(o)
KOB = []
for k in range(3):
    kb = STR.Batch(f"ko{k}")
    YEL = smat("kobird", (1.0, 0.85, 0.1), ST); BEAKM = smat("kobeak", (1.0, 0.45, 0.05), ST)
    kb.ico(0.045, (0, 0, 0), YEL); kb.ico(0.032, (0, 0.04, 0.035), YEL); kb.box((0.02, 0.03, 0.012), (0, 0.075, 0.035), BEAKM)
    kb.box((0.07, 0.025, 0.008), (0.045, -0.005, 0.01), YEL, rz=0.3); kb.box((0.07, 0.025, 0.008), (-0.045, -0.005, 0.01), YEL, rz=-0.3)
    KOB.append(kb.done())


# ================================================================ helpers
def park(*os_):
    for o in os_:
        o.location = (0, -3000, -500)


def impact(t, t_hit, p, size=1.0):
    a = t - t_hit
    if not (0 <= a < 0.2) or p is None:
        return
    k = a / 0.2
    POW.location = p; sc = (0.4 + 0.9 * k) * size; POW.scale = (sc * (1 - k * 0.6),) * 3
    for i, o in enumerate(POWS):
        o.location = p; o.rotation_euler = (0, i * TAU / 8, 0); o.scale = (0.7 * size, 0.7 * size, (0.3 + 0.6 * k) * size)


def ko_birds(t, t0, head):
    for k, o in enumerate(KOB):
        if t < t0:
            o.location = (0, -3000, -500); continue
        a = (t - t0) * 6.0 + k * TAU / 3
        o.location = (head.x + 0.36 * math.cos(a), head.y + 0.36 * math.sin(a), head.z + 0.38 + 0.05 * math.sin(t * 14 + k)); o.scale = (1.6,) * 3
        o.rotation_euler = (0, 0, a + math.pi)


def cam(pos, tgt, lens, amp=0.0, t=0.0):
    p, q = Vector(pos), Vector(tgt)
    if amp > 0:
        p += Vector((math.sin(t * 17.1), math.sin(t * 13.3 + 1.0), math.sin(t * 19.7 + 2.0))) * amp
        q += Vector((math.sin(t * 11.3 + 0.5), math.sin(t * 15.9 + 1.5), math.sin(t * 9.7 + 2.5))) * amp * 1.5
    look(tuple(p), tuple(q), lens)


def head_of(g):
    WD.settle()
    return g.neck.matrix_world.translation + Vector((0, 0, 0.3 * g.s))


def floor_snap(g, z=0.0):
    WD.settle()
    lo = min((ob.matrix_world @ Vector(c)).z for ob in g.root.children_recursive if ob.type == "MESH" and ob.visible_get() and "bubble" not in ob.name for c in ob.bound_box)
    g.root.location.z += z - lo
    WD.settle()


def lie(g, x, y, face, z=0.0, ex="sad", arms=(10, 70), legs=(0, 0)):
    g.set_face(ex)
    g.pose(0, 0, 0, armL=arms, armR=arms, elL=10, elR=10, legL=legs[0], legR=legs[1], knL=10, knR=10)
    g._z = 1.0
    r = g.root; r.rotation_mode = "XYZ"
    r.rotation_euler = Euler((math.pi / 2 * 0.985, 0, -math.radians(face)), "XYZ")
    r.location = (x, y, 0)
    floor_snap(g, z)


def tip_back(g, face, u, loc, ex="shocked", arms=(20, 120), legs=(-35, -15)):
    g.set_face(ex)
    g.pose(0, 0, 0, armL=arms, armR=arms, elL=20, elR=20, legL=legs[0], legR=legs[1], knL=20, knR=20)
    g._z = 1.0
    g.root.rotation_mode = "XYZ"
    g.root.rotation_euler = Euler((math.pi / 2 * 0.985 * u, 0, -math.radians(face)), "XYZ")
    g.root.location = loc


def heading(dx, dy):
    return math.degrees(math.atan2(dx, dy))


def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0)
    BALL.scale = (1, 1, 1)
    park(GOOSE, BATO, BALL, POW, *POWS, *KOB, *SALSA, *TSHARD, *FROST, *CAKEP, BURR, *GUESTS, *[s[0] for s in SHARDS])
    for o in TRAIL:
        o.location = (0, -3000, -500)
    for r in RINGS:
        r.scale = (0, 0, 0)
    CAR.root.location = CAR_P; CAR.root.rotation_euler = (0, 0, math.radians(90))      # facing -x, driver side toward the window
    COP.root.location = COP_P; COP.root.rotation_mode = "XYZ"; COP.root.rotation_euler = (0, 0, 0)
    STOPS.rotation_euler = (0, 0, 0)
    CAKEO.location = CAKE_P; CAKEO.scale = (1, 1, 1)
    SCREEN.scale = (1, 1, 1)
    for o in TWIN:
        o.scale = (1, 1, 1)


# ================================================================ the ball's whole trip: (time, position, arc height to the next key)
HOME_C = S + V(0.15, 0.35, 0.95)                    # where the bat meets it
REL = S + V(-0.25, 17.4, 2.0)                       # pitcher's release point
KEYS = [
    (B["pitch"] + 0.62, REL, 0.25),
    (B["crack"], HOME_C, 9.0),
    (B["board"] + 0.1, SB + V(0.0, 0.0, 20.5), 4.0),
    (B["outof"] + 0.25, S + V(-6, 165, 45), 6.0),
    (B["holy"] + 1.3, S + V(-10, 260, 110), 0.0),
    # (cut) the taco shack: in through the front window, out the drive-thru window, into the burrito
    (B["taco"] - 0.6, T0 + V(-22, -6, 13), 0.0),
    (B["thru"], T0 + V(-5.2, -1.0, 2.0), 0.0),
    (B["thru"] + 0.42, T0 + V(-1.0, 4.1, 1.7), 0.0),
    (B["knocks"] + 0.13, T0 + V(-1.23, 5.14, 1.15), 0.0),
    (B["screams"] + 1.4, T0 + V(-28, 40, 30), 0.0),
    # (cut) the street: down the middle, the stop sign, the cop car roof, a window, the bald head, up and away
    (B["pinball"] - 0.2, V(1.0, 112, 7.0), 0.5),
    (B["stop"] + 0.05, SS + V(0, 0.05, 2.6), 0.8),
    (B["cop"] + 0.15, COP_P + V(0, -0.2, 1.62), 2.2),
    (B["head"] - 0.65, WIN_HIT, 0.4),
    (B["head"], BALD_P + V(0, 0, 1.95), 0.0),
    (B["echo"] + 1.0, BALD_P + V(4, -14, 40), 0.0),
    # (cut) the wedding: out of the sky, through the cake, off across the lawn and gone
    (B["wedding"] - 0.3, CAKE_P + V(14, 10, 26), 0.0),
    (B["cake"], CAKE_P + V(0, 0, 1.25), 0.0),
    (B["frosting"], CAKE_P + V(-30, -12, 3), 0.0),
]
for k in range(32):                                  # low orbit: up off the planet, one lap, past the astronaut, back down
    pass
SPACE_T0, SPACE_T1 = B["s06"], B["s07"]


def space_ball(t):
    """up out of the atmosphere (from below the camera), a lap of the planet, a slow pass right by the astronaut"""
    t_up, t_lap0, t_lap1, t_ast = B["leaves"] + 0.3, B["laps"] - 0.2, B["planet"] + 1.0, B["astronaut"] + 1.0
    if t < t_up:
        u = clamp((t - SPACE_T0) / (t_up - SPACE_T0))
        d = V(0.35, -1.0, 0.3).normalized()
        return SP + d * lerp(ER - 2, ORB, ease(u))
    if t < t_lap1:
        u = clamp((t - t_up) / (t_lap1 - t_up))
        a0 = math.atan2(-1.0, 0.35)
        a = a0 + TAU * ease(u)
        return SP + V(ORB * math.cos(a) * 0.95, ORB * math.sin(a) * 0.95, 0.3 * ORB * math.cos(a * 0.5) * 0.3 + 20 * (1 - u) * 0 + 0.3 * ORB * (0.3 if True else 0))
    # the pass: from far left across the astronaut's face to far right, then dive at the planet
    u = clamp((t - t_lap1) / (SPACE_T1 - t_lap1))
    a = AST_P + V(-40, -6, 0); b = AST_P + V(0.0, -1.4, 0.55); c = AST_P + V(40, 8, -30)
    k = (t - t_lap1) / (t_ast - t_lap1)
    if k < 1:
        return a.lerp(b, k)
    return b.lerp(c, clamp((t - t_ast) / (SPACE_T1 - t_ast)) ** 1.5)


FINAL_T0 = B["stadium"] - 0.3
CATCH_T = B["catches"]


def ball_pos(t):
    if SPACE_T0 <= t < SPACE_T1:
        return space_ball(t)
    if t >= FINAL_T0:                                 # back home: whistling down out of the sky into the goose's beak
        if t < CATCH_T:
            u = clamp((t - FINAL_T0) / (CATCH_T - FINAL_T0))
            a = S + V(30, 120, 140); b = goose_beak()
            return a.lerp(b, u ** 1.6) + V(0, 0, 6 * math.sin(math.pi * u) * (1 - u))
        return goose_beak()
    if t < KEYS[0][0]:
        return REL
    for i in range(len(KEYS) - 1):
        (t0, p0, h), (t1, p1, _) = KEYS[i], KEYS[i + 1]
        if t0 <= t < t1:
            u = (t - t0) / (t1 - t0)
            return p0.lerp(p1, u) + V(0, 0, h * 4 * u * (1 - u))
    return KEYS[-1][1]


def place_ball(t, trail=True, spacing=0.012):
    p = ball_pos(t)
    BALL.location = p; BALL.rotation_euler = (t * 40, t * 31, 0)
    if trail:
        for k, o in enumerate(TRAIL):
            q = ball_pos(t - (k + 1) * spacing)
            if (q - p).length > 40 or (k and (q - ball_pos(t - k * spacing)).length > 15):
                o.location = (0, -3000, -500); continue
            o.location = q; s = 1.0 - k / len(TRAIL); o.scale = (s, s, s)
    return p


# ---------------------------------------------------------------- the goose (home plate ump, behind the catcher)
G_SPOT = S + V(0.0, -2.0, 0.0)
GS = 0.85


def goose_beak():
    WD.settle()
    return GOOSE.matrix_world @ V(0, 0.62, 1.12)


# ---------------------------------------------------------------- Ohtani at the plate (bats left: stands on the +x side, faces -x)
OH_P = S + V(1.05, 0.05, 0.0)


def bat_dir(u):
    """u: 0 = loaded, 1 = contact, 2 = finished. Returns a world direction for the bat (grip -> barrel)."""
    keys = [V(0.25, -0.55, 0.8), V(-0.15, 0.95, 0.1), V(0.35, -0.6, 0.72)]
    if u <= 1:
        a, b, k = keys[0], keys[1], u
    else:
        a, b, k = keys[1], keys[2], u - 1
    return a.normalized().slerp(b.normalized(), ease(k)) if False else (a * (1 - ease(k)) + b * ease(k)).normalized()


def ohtani_bat(t):
    """stance -> load -> swing (contact at the crack) -> follow-through; then holds the follow-through, then bat on the shoulder"""
    tc = B["crack"]
    a = t - tc
    if a < -0.5:
        u = 0.0; tw = 25; arms = dict(armL=(55, -18), armR=(55, 18), elL=95, elR=95); lean = 8
    elif a < 0:
        k = (a + 0.5) / 0.5
        u = k ** 2; tw = lerp(25, -10, k ** 2); arms = dict(armL=(lerp(55, 85, k), lerp(-18, -5, k)), armR=(lerp(55, 85, k), lerp(18, 5, k)), elL=lerp(95, 20, k), elR=lerp(95, 20, k)); lean = 10
    elif a < 0.35:
        k = a / 0.35
        u = 1 + ease(k); tw = lerp(-10, -70, ease(k)); arms = dict(armL=(lerp(85, 120, k), lerp(-5, 10, k)), armR=(lerp(85, 120, k), lerp(5, 30, k)), elL=lerp(20, 90, k), elR=lerp(20, 90, k)); lean = 4
    else:
        u = 2.0; tw = -70; arms = dict(armL=(120, 10), armR=(120, 30), elL=90, elR=90); lean = 2
    ohtani.pose(OH_P.x, OH_P.y, 270, crouch=0.05, legL=-12, legR=14, knL=18, knR=16, lean=lean, **arms)
    ohtani.torso.rotation_euler.z = math.radians(tw)
    WD.settle()
    grip = (ohtani.hand_world("L") + ohtani.hand_world("R")) / 2
    d = bat_dir(u)
    BATO.location = grip; BATO.rotation_quaternion = V(0, 0, 1).rotation_difference(d)


def ohtani_after(t, ex="stare"):
    """standing at the plate, bat on his shoulder, watching"""
    ohtani.set_face(ex)
    ohtani.pose(OH_P.x, OH_P.y, 270 - 50, armL=(40, -10), armR=(65, 30), elL=60, elR=110, head=-12)
    WD.settle()
    g = ohtani.hand_world("R")
    BATO.location = g; BATO.rotation_quaternion = V(0, 0, 1).rotation_difference(V(-0.2, -0.5, 0.85).normalized())


def battery(t, watch=False):
    """pitcher on the mound, catcher squatting, goose ump behind"""
    tp = B["pitch"]
    a = t - tp
    if a < 0:
        pitcher.set_face("stern"); pitcher.pose(S.x, S.y + 18.4, 180, armL=(30, 10), armR=(30, 10), elL=90, elR=90, lean=4)
    elif a < 0.62:                                    # wind-up and throw
        k = a / 0.62
        pitcher.set_face("stern")
        pitcher.pose(S.x, S.y + 18.4 - 0.6 * ease(k), 180, legL=lerp(0, 80, math.sin(math.pi * clamp(k * 1.4))) if k < 0.7 else lerp(80, -20, (k - 0.7) / 0.3),
                     knL=60, armR=(lerp(-40, 150, ease(k)), 30), elR=lerp(90, 10, k), armL=(60, 30), elL=40, lean=lerp(-10, 30, k))
    else:
        pitcher.set_face("shocked" if t > B["crack"] + 0.2 else "stern")
        pitcher.pose(S.x, S.y + 17.8, 180 if not watch else 0, armR=(60, 20), armL=(30, 20), elR=30, elL=30, lean=10 if not watch else -12, head=-25 if watch else 0)
    catcher.set_face("shocked" if t > B["crack"] + 0.2 else "stern")
    catcher.pose(S.x, S.y - 0.95, 0, crouch=0.45, legL=-80, legR=-80, knL=130, knR=130, armL=(70, 10), elL=40, armR=(20, 20), elR=60, lean=18)
    WD.settle()


def goose_ump(t, honk=False, face=0.0, hop=0.0):
    waddle(GOOSE, t, G_SPOT.x, G_SPOT.y, face, 0.0, GS, z=hop, honk=honk)


# ================================================================ shots
def s01_hook(t):
    reset(t)
    ohtani_bat(min(t, B["crack"] - 0.6))
    ohtani.set_face("determined")
    battery(min(t, B["pitch"] - 0.1))
    goose_ump(t)
    BALL.location = REL
    if t < 3.0:                                      # the ballpark, drifting down toward the plate
        u = ease(t / 3.0)
        cam(vlerp(S + V(-28, -30, 26), S + V(-12, -16, 10), u), S + V(0, 20, 2), 22)
    else:                                            # Ohtani in the box (low, from the pitcher's side)
        u = ease(clamp((t - 3.0) / 3.0))
        cam(vlerp(S + V(-3.5, 5.5, 1.3), S + V(-2.6, 4.2, 1.4), u), OH_P + V(0, 0, 1.45), 26)


def scoreboard_smash(t, t_hit):
    a = t - t_hit
    if a < 0:
        SCREEN.scale = (1, 1, 1); return
    SCREEN.scale = (0.0, 0.0, 0.0) if a > 0.02 else (1, 1, 1)
    for o, v, sp in SHARDS:
        p = SB + V(0, 0, 20) + v * a + V(0, 0, -4.9 * a * a)
        o.location = p; o.rotation_euler = tuple(sp * a)


def s02_swing(t):
    reset(t)
    ohtani_bat(t)
    ohtani.set_face("determined" if t < B["crack"] else "hyped")
    battery(t, watch=t > B["crack"] + 0.3)
    goose_ump(t, face=0 if t < B["crack"] + 0.4 else -30)
    p = place_ball(t, trail=t > B["crack"])
    if t < KEYS[0][0]:
        WD.settle(); BALL.location = pitcher.hand_world("R") + V(0, 0, 0.05)
    if t > B["crack"] + 0.8:
        ohtani_after(t, "shocked"); ohtani.neck.rotation_euler.x = math.radians(22)   # looking up after it
    scoreboard_smash(t, B["board"] + 0.1)
    impact(t, B["crack"], HOME_C if t >= B["crack"] else None, 1.3)
    impact(t, B["board"] + 0.1, SB + V(0, -0.5, 20.5) if t >= B["board"] + 0.1 else None, 6.0)
    if t < B["pitch"]:                               # two strikes: the pitcher's stare (over Ohtani's shoulder)
        cam(OH_P + V(1.0, -2.4, 1.9), S + V(0, 18.4, 1.4), 55)
    elif t < B["crack"] - 0.05:                      # the pitch: low behind the plate, the ball coming in
        cam(S + V(-1.6, -3.3, 1.2), S + V(0, 9.0, 1.3), 26)
    elif t < B["crack"] + 0.35:                      # CRACK: side-on, tight on the bat
        cam(S + V(-3.6, 0.4, 1.3), S + V(0.5, 0.2, 1.1), 26, amp=0.05, t=t)
    elif t < B["board"] - 0.15:                      # chase the ball out to the scoreboard
        cam(p + V(4.5, -9.0, 2.5), p, 26)
    elif t < B["outof"] + 0.5:                       # the board explodes, the ball goes out of the park
        cam(SB + V(-30, -60, 16), p, 24)
    else:                                            # holy shit: Ohtani and the catcher looking up
        hd = head_of(ohtani)
        cam(hd + V(-2.5, 2.2, -0.6), hd + V(0, 0, 0.4), 24)


def s03_tacos(t):
    reset(t)
    p = place_ball(t)
    th = B["knocks"] + 0.13
    # the dude: seated in the car, arm out the window for his burrito
    STR.seat_driver(dude, CAR, 0)
    if t < th:
        dude.set_face("hyped")
        STR.seat_driver(dude, CAR, 0, face_ex="hyped", armL=(15, 95), elL=10, armR=(60, 10), elR=40)
        WD.settle(); BURR.location = dude.hand_world("L") + V(0, 0, 0.03); BURR.rotation_euler = (0, 0, 0)
    else:
        a = t - th
        scream = t > B["screams"] - 0.2
        dude.set_face("shocked" if not scream else "stern")
        scream = scream
        if scream:                                    # turns to the window and lets the cashier have it
            STR.seat_driver(dude, CAR, 0, armL=(10, 150), armR=(10, 150), elL=20, elR=20, head=-15)
            dude.torso.rotation_euler.z = math.radians(TURN)
        else:
            STR.seat_driver(dude, CAR, 0, armL=(15, 95), elL=10, armR=(60, 10), elR=40)
        # the burrito flies off spinning, splats on the lot
        b0 = T0 + V(-1.23, 5.14, 1.15); vb = V(-3.5, 2.0, 4.0)
        tl = 1.0
        q = b0 + vb * min(a, tl) + V(0, 0, -4.9 * min(a, tl) ** 2)
        if q.z < 0.07 or a > tl:
            q = b0 + vb * tl + V(0, 0, -4.9 * tl * tl); q.z = 0.07
        BURR.location = q; BURR.rotation_euler = (a * 9 if a < tl else 0, a * 7 if a < tl else 1.57, 0)
        for k, o in enumerate(SALSA):
            sa = a - 0.02 * k
            if sa < 0:
                continue
            v = V(math.cos(k * 1.7) * 2.2, math.sin(k * 1.7) * 2.2, 2.5 + (k % 3))
            sp = b0 + v * min(sa, 0.9) + V(0, 0, -4.9 * min(sa, 0.9) ** 2)
            sp.z = max(0.04, sp.z); o.location = sp
    # windows break
    for k, o in enumerate(TSHARD):
        tw = B["thru"] if k < 12 else B["thru"] + 0.42
        a = t - tw
        if a < 0:
            continue
        base = T0 + (V(-5.2, -1.0, 2.0) if k < 12 else V(-1.0, 4.1, 1.7))
        q = base + TSV[k] * min(a, 1.0) + V(0, 0, -4.9 * min(a, 1.0) ** 2) + (V(1.5, 0, 0) if k < 12 else V(0, 1.5, 0)) * min(a, 1.0)
        q.z = max(0.03, q.z); o.location = q; o.rotation_euler = (a * 8, a * 5, 0)
    TWIN[0].scale = (0, 0, 0) if t > B["thru"] else (1, 1, 1)
    TWIN[1].scale = (0, 0, 0) if t > B["thru"] + 0.42 else (1, 1, 1)
    impact(t, th, T0 + V(-1.23, 5.14, 1.15) if t >= th else None, 1.5)
    if t < B["taco"] - 0.2:                          # the ball screaming in from the sky over the lot
        cam(T0 + V(-22, -14, 6), p, 24)
    elif t < B["thru"] + 0.5:                        # through the front window, wide on the shack
        cam(T0 + V(-14, -9, 3.5), T0 + V(-3, 1, 2), 24)
    elif t < th + 0.35:                              # the drive-thru: in front of the hood, down the driver's side
        cam(T0 + V(-5.6, 4.9, 1.7), T0 + V(-1.3, 5.2, 1.35), 34, amp=0.04 if t > th else 0.0, t=t)
    elif t < th + 1.3:                               # the burrito tumbling across the lot (front of the car)
        cam(T0 + V(-7.5, 6.5, 2.2), BURR.location, 26)
    else:                                            # YOU SON OF A BITCH (the cashier's view, through the window)
        hd = head_of(dude)
        cam(T0 + V(-1.0, 2.9, 1.75), hd + V(0, 0, -0.15), 30, amp=0.02, t=t)


def s04_street(t):
    reset(t)
    p = place_ball(t)
    tst, tcop, thd = B["stop"] + 0.05, B["cop"] + 0.15, B["head"]
    # the stop sign wobbles
    a = t - tst
    if a >= 0:
        STOPS.rotation_euler = (math.radians(-18 * math.exp(-a * 3) * math.cos(a * 18)), 0, 0)
    # the cop car rocks on its springs
    a = t - tcop
    if a >= 0:
        COP.root.rotation_euler = (math.radians(-4 * math.exp(-a * 3) * math.cos(a * 14)), 0, 0)
        COP.root.location = COP_P + V(0, 0, -0.08 * math.exp(-a * 4) * abs(math.cos(a * 14)))
    LBR.node_tree.nodes.get("Emission").inputs[1].default_value = 6.0 if (a >= 0 and (t * 6) % 1 < 0.5) else 0.6
    LBB.node_tree.nodes.get("Emission").inputs[1].default_value = 6.0 if (a >= 0 and (t * 6) % 1 >= 0.5) else 0.6
    # the bald guy: strolling up the sidewalk, BONK, out cold
    a = t - thd
    if a < 0:
        baldy.set_face("bored")
        y = BALD_P.y - 1.2 * (thd - t) if t > thd - 4 else BALD_P.y - 4.8
        baldy.pose(BALD_P.x, min(y, BALD_P.y), 0, **run_cycle(t, 6, 18), armL=(15 * math.sin(t * 6), 8), armR=(-15 * math.sin(t * 6), 8), elL=15, elR=15)
    elif a < 0.6:
        u = a / 0.6
        tip_back(baldy, 0, ease(u), BALD_P + V(0, -0.4 * u, 0), ex="flop", arms=(20, 70), legs=(-20, 5))
        floor_snap(baldy)
    else:
        lie(baldy, BALD_P.x, BALD_P.y - 0.4, 0, ex="flop", arms=(15, 70), legs=(-15, 8))
        ko_birds(t, thd + 0.6, head_of(baldy) + V(0, 0, -0.1))
    impact(t, tst, SS + V(0, 0, 2.6) if t >= tst else None, 1.4)
    impact(t, tcop, COP_P + V(0, 0, 1.65) if t >= tcop else None, 1.6)
    impact(t, thd - 0.65, WIN_HIT if t >= thd - 0.65 else None, 1.4)
    impact(t, thd, BALD_P + V(0, 0, 1.95) if t >= thd else None, 1.8)
    if t < tst - 0.6:                                # pinballing down the street (low, looking up the street at it)
        cam(p + V(1.4, -4.2, 0.3), p, 26)
    elif t < tst + 0.4:                              # STOP sign
        cam(SS + V(-3.4, -3.6, 1.9), SS + V(0, 0, 2.3), 24, amp=0.04 if t > tst else 0.0, t=t)
    elif t < tcop + 0.5:                             # the cop car roof
        cam(COP_P + V(-5.2, -5.0, 2.8), COP_P + V(0, 0.4, 1.0), 24, amp=0.04 if t > tcop else 0.0, t=t)
    elif t < thd + 0.6:                              # off a window, down onto the bald head
        cam(BALD_P + V(4.6, -4.4, 1.9), BALD_P + V(0, 1.5, 1.8), 24, amp=0.05 if t > thd else 0.0, t=t)
    else:                                            # that shit echoed (on the bald guy, out cold)
        cam(BALD_P + V(2.2, -2.6, 1.6), BALD_P + V(0, -0.4, 0.3), 26)


def s05_wedding(t):
    reset(t)
    p = place_ball(t)
    tc = B["cake"]
    for k, o in enumerate(GUESTS):
        q = GUEST_SPOTS[k]
        o.location = (q.x, q.y, 0.05 * abs(math.sin(t * 3 + k)) if t > tc else 0.0); o.rotation_euler = (0, 0, 0)
    bp = V(WL.x - 0.55, WL.y + 2.6); gp = V(WL.x + 0.55, WL.y + 2.6)
    if t < tc:
        bride.set_face("hyped"); groom.set_face("hyped")
        bride.pose(bp.x, bp.y, 90, armL=(30, 5), armR=(30, 5), elL=60, elR=60)
        groom.pose(gp.x, gp.y, 270, armL=(40, 0), armR=(40, 0), elL=30, elR=30)
    elif t < B["groom"] - 0.25:                      # frosted: arms out, dripping
        bride.set_face("shocked"); groom.set_face("shocked")
        bride.pose(bp.x, bp.y, 120, armL=(15, 50), armR=(15, 50), elL=20, elR=20, lean=-6)
        groom.pose(gp.x, gp.y, 250, armL=(10, 40), armR=(10, 40), elL=30, elR=30)
    else:                                            # she turns and stares at him; he shrugs
        k = ease(clamp((t - (B["groom"] - 0.25)) / 0.35))
        bride.set_face("stern"); groom.set_face("scared")
        bride.pose(bp.x, bp.y, lerp(120, 90, k), armL=(15, 30), armR=(15, 30), elL=120, elR=120, lean=6 * k, head=-6)
        groom.pose(gp.x, gp.y, 270, armL=(20, 55), armR=(20, 55), elL=95, elR=95, head=8)
    # the cake: gone on impact, chunks and frosting everywhere, most of it on the bride
    a = t - tc
    if a >= 0:
        CAKEO.scale = (0, 0, 0)
        for k, o in enumerate(CAKEP):
            q = CAKE_P + V(0, 0, 1.3) + CAKEPV[k] * min(a, 1.1) + V(0, 0, -4.9 * min(a, 1.1) ** 2); q.z = max(0.08, q.z)
            o.location = q
        WD.settle()
        hb = bride.neck.matrix_world
        for k, o in enumerate(FROST):
            land = hb @ V(_R.Random(k).uniform(-0.2, 0.2) * bride.s if False else ((k * 0.37) % 0.4 - 0.2) * bride.s,
                          0.17 * bride.s if k % 3 else 0.05 * bride.s, (-0.25 + ((k * 0.53) % 0.9)) * bride.s) if k < 28 else None
            fly = min(1.0, a / 0.35)
            if land is None:
                q = CAKE_P + V(0, 0, 1.3) + FROSTV[k] * min(a, 1.0) + V(0, 0, -4.9 * min(a, 1.0) ** 2); q.z = max(0.05, q.z)
                o.location = q
            else:
                o.location = (CAKE_P + V(0, 0, 1.3)).lerp(land, fly) + V(0, 0, 0.4 * math.sin(math.pi * fly))
    impact(t, tc, CAKE_P + V(0, 0, 1.3) if t >= tc else None, 1.8)
    if t < tc - 0.6:                                 # the ceremony, the ball dropping in from the sky
        cam(WL + V(5.5, -9.0, 2.6), WL + V(0.8, 2.6, 1.6), 24)
    elif t < tc + 0.5:                               # through the cake (low, tight)
        cam(CAKE_P + V(2.4, -3.0, 1.4), CAKE_P + V(-0.6, 0, 1.2), 26, amp=0.05 if t > tc else 0.0, t=t)
    elif t < B["groom"] - 0.3:                       # the bride, covered
        hd = head_of(bride)
        cam(hd + V(1.6, -1.9, -0.25), hd + V(0, 0, -0.35), 28)
    else:                                            # the look (two-shot)
        cam(WL + V(0.0, -0.9, 1.75), WL + V(0, 2.6, 1.45), 26)


def s06_space(t):
    reset(t)
    p = place_ball(t, spacing=0.02)
    big = 1.0 if t >= B["planet"] + 1.0 else 7.0
    BALL.scale = (big,) * 3
    for k, o in enumerate(TRAIL):
        o.scale = tuple(v * big for v in o.scale)
    # the astronaut, floating, slowly turning; tracks the ball with his head when it passes
    tast = B["astronaut"] + 1.0
    astro.set_face("bored" if t < tast - 0.4 else ("shocked" if t < B["wtf"] - 0.1 else "stare"))
    drift = 0.15 * math.sin(t * 0.8)
    look_ = clamp((t - (tast - 0.6)) / 1.2)
    astro.pose(0, 0, 0, z=0, armL=(20, 30), armR=(20, 30), elL=40, elR=40, legL=10, legR=-15, knL=25, knR=30, head=-5)
    astro._z = 1.0
    astro.root.rotation_mode = "XYZ"
    astro.root.rotation_euler = Euler((math.radians(-10), math.radians(8 * math.sin(t * 0.6)), math.radians(180 + lerp(25, -40, look_))), "XYZ")
    astro.root.location = AST_P + V(0, 0, drift - 1.0)
    if t < B["leaves"] + 0.3:                        # leaving the atmosphere: the planet below, the ball rising at us
        cam(SP + V(50, -140, 30), p, 26)
    elif t < B["planet"] + 1.0:                      # one lap of the planet (wide)
        cam(SP + V(0, -175, 45), SP, 26)
    elif t < B["wtf"] - 0.1:                         # the pass: the astronaut, the ball zipping past his visor
        hd = head_of(astro)
        cam(hd + V(1.4, -3.0, 0.3), hd + V(0, 0, -0.2), 28)
    else:                                            # what the fuck (close)
        hd = head_of(astro)
        cam(hd + V(0.5, -1.6, 0.1), hd + V(0, 0, -0.1), 30)


def s07_goose(t):
    reset(t)
    ohtani_after(t, "stare" if t < B["ohtani"] else "bored")
    battery(B["crack"] + 1.0, watch=True)
    tc = CATCH_T
    th = B["honk"]
    honk = (th <= t < th + 0.45) or (B["fbitch"] - 0.1 <= t < B["fbitch"] + 0.3)
    hop = 0.0
    if tc - 0.45 <= t < tc + 0.35:                   # the leap for the catch
        hop = 1.1 * math.sin(math.pi * (t - (tc - 0.45)) / 0.8)
    goose_ump(t, honk=honk, face=0 if t < tc + 0.5 else 300, hop=hop)
    if tc - 0.45 <= t < tc + 0.35:
        GOOSE.rotation_euler.x = math.radians(-25)
    p = place_ball(t, trail=t < tc)
    if honk:
        t0 = th if t < th + 1 else B["fbitch"] - 0.1
        STR.honk(RINGS, t, t0, GOOSE.matrix_world @ V(0, 0.6, 1.15), (0.8, 0.2, 0.25))
    impact(t, tc, p if t >= tc else None, 1.2)
    if t < B["goose"] - 0.4:                         # all the way back: the ball streaking down over the stadium
        cam(G_SPOT + V(1.8, 6.5, 1.0), G_SPOT + V(0, 0, 2.2), 22)
    elif t < tc + 0.5:                               # the goose ref leaps and snags it
        cam(G_SPOT + V(-3.2, 2.6, 1.0), G_SPOT + V(0, 0, 1.2 + hop), 24)
    elif t < B["ohtani"] - 0.1:                      # HONK. foul ball, bitch.
        cam(G_SPOT + V(-1.9, 2.0, 1.1), G_SPOT + V(0, 0, 1.0), 26, amp=0.03 if th <= t < th + 0.5 else 0.0, t=t)
    else:                                            # Ohtani, just standing there
        hd = head_of(ohtani)
        cam(hd + V(-2.4, 0.9, -0.35), hd + V(0, 0, -0.35), 28)


SHOTS = [
    ("s01_hook", 0.0, B["s02"], s01_hook, False),
    ("s02_swing", B["s02"], B["s03"], s02_swing, False),
    ("s03_tacos", B["s03"], B["s04"], s03_tacos, False),
    ("s04_street", B["s04"], B["s05"], s04_street, False),
    ("s05_wedding", B["s05"], B["s06"], s05_wedding, False),
    ("s06_space", B["s06"], B["s07"], s06_space, False),
    ("s07_goose", B["s07"], DUR, s07_goose, False),
]

if __name__ == "__main__":
    run(SHOTS, DUR)
