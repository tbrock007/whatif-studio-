"""Ep15: What if every shot Steph Curry took never came down?  Street set + plaza + the open-air arena (from ep14).
Goof Steph, Lakers/Warriors, LeBron who rides a shot up into the sky, a ball cloud of 600 (one mesh, every ball moved
per frame with foreach_set), a plane that swerves around it, the goose ref with a whistle, and the rain on the city.
python3 scene.py chunk|multi|times|plan ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="street")
from goof import *
import street as STR
from goose import goose_template, hero_goose, waddle
import field as FD
import world as WD
import numpy as np
from mathutils import Matrix
TAU = 2 * math.pi

TM = json.load(open(os.path.join(HERE, "timing.json")))
DUR = TM[-1]["end"] + 0.35
B = json.load(open(os.path.join(HERE, "beats.json")))
import time as _tm
_T0 = _tm.time()


def _stamp(k):
    print(f'[t] {k} {_tm.time() - _T0:.1f}', flush=True)


STR.build_street()
_stamp('street')
WD.CAM.data.clip_end = 5000
ST = "slab"
BLUE, GOLD_, WHT, BLK = (0.05, 0.3, 0.7), (0.98, 0.75, 0.1), (0.97, 0.97, 0.97), (0.06, 0.06, 0.07)
LGLD, PUR = (0.98, 0.75, 0.1), (0.33, 0.12, 0.5)
INK = smat("ink", (0.02, 0.02, 0.025), ST)


# ---------------------------------------------------------------- traffic (static all episode: the rain lands on these)
TCOL = [(0.75, 0.1, 0.1), (0.9, 0.9, 0.92), (0.2, 0.22, 0.25), (0.15, 0.35, 0.2), (0.55, 0.57, 0.6), (0.85, 0.75, 0.55), (0.1, 0.2, 0.45), (0.95, 0.55, 0.1)]
random.seed(15)
# a handful of template cars, every parked car is an instance of one of them in a single merged mesh (cars are static)
_CT = [STR.Car(f"ctpl{k}", kind, TCOL[k], tint=True) for k, kind in enumerate(["sedan", "suv", "hybrid", "truck", "sedan", "suv", "sedan", "hybrid"])]
for c in _CT:
    c.drive(0, 0, 0, dist=0.0)
WD.settle()
CARS = []                                         # (x, y, face, template index)
rnd = random.Random(21)
for x, face in [(STR.MID, 0), (STR.SLOW, 0), (-STR.MID, 180), (-STR.SLOW, 180), (STR.FAST, 0), (-STR.FAST, 180)]:
    y = -86.0 + rnd.uniform(0, 3)
    while y < -36:
        k = rnd.randrange(len(_CT))
        CARS.append((x, y, face, k))
        y += _CT[k].L + rnd.uniform(2.5, 5.0)
for row, yy in enumerate((-96.0, -101.0)):        # plaza parking
    for k in range(9):
        CARS.append((-38.0 + k * 3.2 + (k >= 5) * 46.0, yy, 90, (k + row) % len(_CT)))
_items = []
for x, y, face, k in CARS:
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(-math.radians(face), 4, "Z")
    for o in [_CT[k].root] + list(_CT[k].root.children_recursive):
        if o.type == "MESH":
            _items.append((o, M @ o.matrix_world))
TRAFFIC = FD.merge_instances("traffic", _items)
for c in _CT:
    c.root.location = (0, -3000, -200)
WD.settle()
_stamp('cars built')


def seat_lettering(g):
    """flat lettering on a curved chest sinks in or floats with a shadow: snug each piece onto the jersey"""
    g.pose(0, 0, 0); WD.settle()
    T = g.torso; Ti = T.matrix_world.inverted()
    meshes = [o for o in T.children_recursive if o.type == "MESH"] + ([T] if T.type == "MESH" else [])
    for f in [o for o in T.children if o.type == "FONT"]:
        hw_ = 0.5 * f.dimensions.x; hh = 0.5 * f.dimensions.y
        best = -1e9
        for fx in (-1, -0.5, 0, 0.5, 1):
            for fz in (-1, 0, 1):
                lp = Vector((f.location.x + fx * hw_, 50.0, f.location.z + fz * hh))
                for o in meshes:
                    Mi = o.matrix_world.inverted()
                    org = Mi @ (T.matrix_world @ lp); dv = (Mi.to_3x3() @ (T.matrix_world.to_3x3() @ Vector((0, -1, 0)))).normalized()
                    ok, loc, n_, i_ = o.ray_cast(org, dv)
                    if ok:
                        best = max(best, (Ti @ (o.matrix_world @ loc)).y)
        if best > -1e8:
            f.location.y = best + 0.006 * g.s


# ---------------------------------------------------------------- the people
FX = ("determined", "shocked", "scared", "smug", "hyped", "stare", "sad")
steph = Goof("steph", 1.88, dict(jersey=BLUE, trim=GOLD_, number=30, team="WARRIORS", shorts=BLUE, socks=WHT, shoes=WHT),
             dict(skin=(0.62, 0.43, 0.31), build=0.95, hair=(0.06, 0.04, 0.03), beard=(0.06, 0.04, 0.03), beard_style="stubble"), faces=FX)
LBLOOK = dict(skin=(0.38, 0.25, 0.17), build=1.35, hair=(0.05, 0.04, 0.03), hair_style="buzz", beard=(0.05, 0.04, 0.03), beard_style="full")
lebron = Goof("lebron", 2.06, dict(jersey=LGLD, trim=PUR, number=23, team="LAKERS", shorts=LGLD, socks=WHT, shoes=WHT, headband=WHT), LBLOOK, faces=FX)
SKINS = [(0.4, 0.27, 0.18), (0.55, 0.37, 0.25), (0.92, 0.75, 0.62), (0.36, 0.24, 0.16), (0.7, 0.5, 0.36)]
GSW = [Goof(f"gsw{i}", 1.98, dict(jersey=BLUE, trim=GOLD_, number=n, team="WARRIORS", shorts=BLUE, socks=WHT, shoes=WHT),
            dict(skin=SKINS[i], build=1.15), faces=FX) for i, n in enumerate([23, 11, 5, 0])]
LAL = [Goof(f"lal{i}", 2.0, dict(jersey=LGLD, trim=PUR, number=n, team="LAKERS", shorts=LGLD, socks=WHT, shoes=WHT),
            dict(skin=SKINS[(i + 2) % 5], build=1.2), faces=FX) for i, n in enumerate([3, 15, 1, 28])]
ref = Goof("ref", 1.85, dict(stripes=True, sleeves=True, pants=BLK, shoes=BLK), dict(skin=(0.9, 0.72, 0.6), hair=(0.3, 0.2, 0.1)), faces=FX)
for g_ in [steph, lebron] + GSW + LAL:
    seat_lettering(g_)
PEOPLE = [steph, lebron, ref] + GSW + LAL
_stamp('people')

# ---------------------------------------------------------------- plaza + open-air arena (same build as ep14, roofless from the start)
GRS = smat("grass_s", (0.2, 0.45, 0.14), ST); CON = smat("plaza", (0.72, 0.7, 0.66), ST); CON2 = smat("plaza2", (0.62, 0.6, 0.57), ST)
g = STR.Batch("plaza")
g.box((420, 700, 0.2), (0, -540, -0.12), GRS)
g.box((150, 160, 0.03), (0, -170, 0.0), CON)
for k in range(9):
    g.box((150, 0.3, 0.031), (0, -95 - k * 17, 0.0), CON2)
g.done()
AC = Vector((0, -130, 0)); AR = 24.0; AWH = 8.0
WALLM = smat("arena_wall", (0.88, 0.87, 0.9), ST); BANDM = smat("arena_band", (0.05, 0.3, 0.7), ST); GLDM = smat("arena_gold", GOLD_, ST)
GLSM = smat("arena_glass", (0.3, 0.42, 0.55), ST, gloss=True); DARKM = smat("arena_door", (0.04, 0.04, 0.05), ST)
wb = STR.Batch("arena_wall")
NW = 72
for i in range(NW):
    a = TAU * i / NW
    x, y = AC.x + AR * math.cos(a), AC.y + AR * math.sin(a)
    seg = TAU * AR / NW * 1.08
    if abs(a - math.pi / 2) < 0.05:
        wb.box((1.0, seg, AWH - 4.0), (x, y, 4.0 + (AWH - 4.0) / 2), WALLM, rz=a)
    else:
        wb.box((1.0, seg, AWH), (x, y, AWH / 2), WALLM, rz=a)
        wb.box((1.04, seg, 1.4), (x, y, 2.6), GLSM, rz=a)
    wb.box((1.06, seg, 1.3), (x, y, AWH - 1.6), BANDM, rz=a)
    wb.box((1.3, seg, 0.4), (x, y, AWH + 0.2), GLDM, rz=a)
wb.box((2.0, 0.2, 4.0), (0, AC.y + AR + 0.15, 2.0), DARKM)
wb.done()
STR.sign_text("ARENA", 2.0, GOLD_, (0, AC.y + AR + 0.65, 5.6), rz=math.pi)

CC = Vector((0, -130, 0))                       # centre court; court runs along y
RIM_N = Vector((0, CC.y + 14.3 - 1.6, 3.05)); RIM_S = Vector((0, CC.y - 14.3 + 1.6, 3.05))
WOOD = smat("court", (0.86, 0.62, 0.36), ST); LINEM = smat("courtline", WHT, ST); PAINT = smat("paint", BLUE, ST)
cb = STR.Batch("court")
cb.box((2 * AR - 1, 2 * AR - 1, 0.05), (AC.x, AC.y, 0.02), smat("arenafloor", (0.2, 0.2, 0.24), ST))
cb.box((15.2, 28.6, 0.05), (CC.x, CC.y, 0.05), WOOD)
for yy in (CC.y + 14.3, CC.y - 14.3, CC.y):
    cb.box((15.2, 0.08, 0.052), (CC.x, yy, 0.052), LINEM)
for xx in (-7.6, 7.6):
    cb.box((0.08, 28.6, 0.052), (CC.x + xx, CC.y, 0.052), LINEM)
cb.cyl(1.8, 0.052, (CC.x, CC.y, 0.052), PAINT, seg=24)
for yy, sgn in ((CC.y + 14.3, -1), (CC.y - 14.3, 1)):
    cb.box((4.9, 5.8, 0.053), (CC.x, yy + sgn * 2.9, 0.053), PAINT)
    for i in range(28):                         # three point arcs
        a = math.pi * i / 27
        cb.box((0.08, 0.5, 0.053), (CC.x + 6.75 * math.cos(a), yy + sgn * (1.6 + 6.75 * math.sin(a)), 0.053), LINEM, rz=a)
cb.done()
STANDM = [smat("stand0", (0.25, 0.25, 0.3), ST), smat("stand1", (0.3, 0.3, 0.36), ST)]
SEATS = []
sb = STR.Batch("stands")


def near_court(x, y, pad=1.3):
    return abs(x - CC.x) < 7.6 + pad and abs(y - CC.y) < 14.3 + pad


DOOR_A = 0.0                                    # the east tunnel, where the goose comes out
for k in range(6):
    r = 17.6 + k * 1.0; h = 0.45 + k * 0.5
    n = int(TAU * r / 1.0)
    for i in range(n):
        a = TAU * i / n
        x, y = AC.x + r * math.cos(a), AC.y + r * math.sin(a)
        if near_court(x, y) or abs(math.atan2(math.sin(a - DOOR_A), math.cos(a - DOOR_A))) < 0.09 or abs(a - math.pi / 2) < 0.07:
            continue
        sb.box((1.0, TAU * r / n * 1.05, h), (x, y, h / 2), STANDM[k % 2], rz=a)
        if (i + k) % 7 != 3:
            SEATS.append((x, y, h))
sb.done()
FAN_T = []
for ci, col in enumerate([BLUE, GOLD_, WHT, BLUE, LGLD]):
    bd = loft("fanb", [(0.0, 0.2, 0.15), (0.32, 0.21, 0.155), (0.44, 0.17, 0.13)], 8, smat("fb" + str(col), col, ST), None, False)
    hd = loft("fanh", [(0.0, 0.15, 0.13), (0.22, 0.155, 0.135), (0.3, 0.12, 0.105), (0.35, 0.05, 0.045)], 8, smat("fh" + str(ci), SKINS[ci], ST), None, False)
    for sx in (-1, 1):
        e = disc("fe", 0.03, 6, (sx * 0.05, 0.128, 0.17), INK, None, (1, 1.15), math.pi / 6); e.parent = hd
    bpy.ops.object.select_all(action="DESELECT")
    for ch in list(hd.children):
        ch.select_set(True)
    hd.select_set(True); bpy.context.view_layer.objects.active = hd; bpy.ops.object.join()
    bd.location = (0, 0, -80); hd.location = (0, 0, -80)
    FAN_T.append((bd, hd))


def crowd_mesh(name, look_up=None):
    rnd = random.Random(3); items = []
    for x, y, h in SEATS:
        bd, hd = FAN_T[rnd.randrange(len(FAN_T))]
        tx, ty, tz = (CC.x, CC.y, 1.5) if look_up is None else look_up
        f = math.atan2(tx - x, ty - y)
        Rz = Matrix.Rotation(-f, 4, "Z")
        pitch = 0.0 if look_up is None else math.atan2(tz - (h + 0.8), math.hypot(tx - x, ty - y))
        items.append((bd, Matrix.Translation((x, y, h)) @ Rz))
        items.append((hd, Matrix.Translation((x, y, h + 0.44)) @ Rz @ Matrix.Rotation(pitch, 4, "X")))
    return FD.merge_instances(name, items)


CROWD = crowd_mesh("crowd")
CROWD_UP = crowd_mesh("crowd_up", (CC.x, CC.y, 60.0))
for bd, hd in FAN_T:
    bpy.data.objects.remove(bd); bpy.data.objects.remove(hd)


_stamp('crowd')


def crowd(up=False):
    CROWD.location = (0, 0, -80) if up else (0, 0, 0)
    CROWD_UP.location = (0, 0, 0) if up else (0, 0, -80)


POLEM = smat("hooppole", (0.06, 0.12, 0.3), ST); ORM = smat("rimorange", (1.0, 0.32, 0.02), ST)
BOARDW = smat("boardwhite", (0.98, 0.98, 0.98), ST); PADM = smat("hooppad", (0.05, 0.3, 0.7), ST)
hb = STR.Batch("hoops")
for R_, sgn in ((RIM_N, 1), (RIM_S, -1)):
    by = R_.y + sgn * 1.6
    hb.cyl(0.16, 3.6, (R_.x, by + sgn * 1.6, 2.6), POLEM, seg=10)
    hb.box((0.22, 1.7, 0.22), (R_.x, by + sgn * 0.7, 4.3), POLEM)
    byb = R_.y + sgn * 0.38
    hb.box((1.83, 0.06, 1.07), (R_.x, byb, 3.5), BOARDW)
    for dz, w_, h_ in ((0.5, 1.83, 0.08), (-0.5, 1.83, 0.08)):     # orange frame
        hb.box((w_, 0.075, h_), (R_.x, byb, 3.5 + dz), ORM)
    for dx in (-0.88, 0.88):
        hb.box((0.08, 0.075, 1.07), (R_.x + dx, byb, 3.5), ORM)
    for dz in (-0.33, 0.12):                                         # the shooter's square
        hb.box((0.6, 0.075, 0.05), (R_.x, byb, 3.4 + dz), ORM)
    for dx in (-0.28, 0.28):
        hb.box((0.05, 0.075, 0.45), (R_.x + dx, byb, 3.295), ORM)
    hb.box((1.3, 1.3, 1.0), (R_.x, by + sgn * 1.6, 0.5), PADM)        # padded base
    for i in range(20):
        a = TAU * i / 20
        hb.box((0.06, 0.09, 0.05), (R_.x + 0.23 * math.cos(a), R_.y + 0.23 * math.sin(a), 3.05), ORM, rz=a)
    for i in range(10):
        a = TAU * i / 10
        hb.box((0.012, 0.012, 0.42), (R_.x + 0.2 * math.cos(a), R_.y + 0.2 * math.sin(a), 2.84), smat("net", WHT, ST), rz=a)
hb.done()

# the rebounding machine that feeds Steph during the barrage
MCH = Vector((-1.7, -126.4 - 0.2, 0))
mb = STR.Batch("machine")
mb.box((0.9, 0.9, 1.0), (MCH.x - 0.3, MCH.y, 0.5), smat("mach", (0.15, 0.17, 0.2), ST))
mb.box((0.8, 0.35, 0.35), (MCH.x + 0.05, MCH.y, 1.15), smat("chute", (0.95, 0.35, 0.05), ST))
MACHINE = mb.done(); MACHINE.location = (0, 0, -60)
CHUTE = Vector((MCH.x + 0.45, MCH.y, 1.15))

# puffy clouds the first shot pokes through
CLM = STR.glow("cloud", (0.97, 0.98, 1.0), 0.9)
clb = STR.Batch("clouds")
rc = random.Random(8)
for cx, cy, cz in [(-30, -100, 50), (14, -140, 53), (-22, -112, 55), (5, -100, 51), (28, -122, 56), (-14, -150, 52)]:
    for _ in range(9):
        clb.ico(rc.uniform(2.5, 4.5), (cx + rc.uniform(-5, 5), cy + rc.uniform(-3, 3), cz + rc.uniform(-1, 1.5)), CLM)
CLOUDS = clb.done()

# a ladder (5 m: very, very short)
lb_ = STR.Batch("ladder"); LDM = smat("ladderm", (0.75, 0.75, 0.78), ST)
for sx in (-0.25, 0.25):
    lb_.box((0.06, 0.06, 5.0), (sx, 0, 2.5), LDM)
for k in range(14):
    lb_.box((0.5, 0.04, 0.04), (0, 0, 0.3 + k * 0.34), LDM)
LADDER = lb_.done(); LADDER.location = (0, -3000, -200)

# a plane
pb = STR.Batch("plane"); PW = smat("planew", (0.95, 0.95, 0.97), ST); PB_ = smat("planeb", (0.1, 0.3, 0.75), ST)
pb.cyl(1.6, 26, (0, 0, 0), PW, seg=12, rot=(math.pi / 2, 0, 0))
pb.box((30, 4.0, 0.4), (0, 1.0, -0.3), PW)
pb.box((10, 2.2, 0.3), (0, -11.5, 0.3), PW)
pb.box((0.4, 3.0, 4.5), (0, -11.5, 2.5), PB_)
pb.box((3.3, 22, 0.5), (0, 0, -0.3), PB_)
for sx in (-7, 7):
    pb.cyl(0.8, 3.0, (sx, 2.0, -1.0), PB_, seg=10, rot=(math.pi / 2, 0, 0))
PLANE = pb.done(); PLANE.location = (0, -3000, -200)

# whistle for the goose
whb = STR.Batch("whistle")
whb.box((0.05, 0.12, 0.05), (0, 0.06, 0), smat("silver", (0.85, 0.86, 0.9), ST, gloss=True))
WHISTLE = whb.done(); WHISTLE.location = (0, -3000, -200)

# goose ref (normal size)
REFT = goose_template("refgoose_tpl", ref=True)
GOOSE = hero_goose(REFT, "ref_goose")
_GV = np.array([v.co[:] for v in GOOSE.data.vertices], dtype=np.float64)
# KO birds: three little yellow birds that circle his head once he's down
KOB = []
for k in range(3):
    kb = STR.Batch(f"ko{k}")
    YEL = smat("kobird", (1.0, 0.85, 0.1), ST); BEAKM = smat("kobeak", (1.0, 0.45, 0.05), ST)
    kb.ico(0.045, (0, 0, 0), YEL)
    kb.ico(0.032, (0, 0.04, 0.035), YEL)
    kb.box((0.02, 0.03, 0.012), (0, 0.075, 0.035), BEAKM)
    kb.box((0.07, 0.025, 0.008), (0.045, -0.005, 0.01), YEL, rz=0.3)
    kb.box((0.07, 0.025, 0.008), (-0.045, -0.005, 0.01), YEL, rz=-0.3)
    kb.box((0.012, 0.012, 0.012), (0.012, 0.062, 0.05), INK); kb.box((0.012, 0.012, 0.012), (-0.012, 0.062, 0.05), INK)
    o = kb.done(); o.location = (0, -3000, -200); KOB.append(o)


def ko_birds(t, t0):
    if t < t0:
        return
    WD.settle()
    hd = GOOSE.matrix_world @ Vector((0, 0.43, 1.16))
    for k, o in enumerate(KOB):
        a = (t - t0) * 7.0 + k * TAU / 3
        o.location = (hd.x + 0.32 * math.cos(a), hd.y + 0.32 * math.sin(a), hd.z + 0.34 + 0.04 * math.sin(t * 14 + k)); o.scale = (1.9, 1.9, 1.9)
        o.rotation_euler = (0, 0, a + math.pi)
RINGS = STR.honk_rings("whistlerings", 3)

_stamp('cars')


def park(*ps):
    for p in ps:
        p.root.location = (0, -3000, -200); p.root.rotation_euler = (0, 0, 0)


# ---------------------------------------------------------------- spots + the shot geometry
SPOT = Vector((0, -126.4, 0))                   # 30 feet from the north rim
for p in PEOPLE:
    park(p)


def jumper(t, t_rel, x, y, face=0.0, ex="determined"):
    """pull-up: gather 0.45s before release, jump, release at t_rel, land"""
    u = ease(clamp((t - (t_rel - 0.45)) / 0.4))
    j = math.sin(math.pi * clamp((t - (t_rel - 0.3)) / 0.75)) * 0.5
    fo = ease(clamp((t - t_rel) / 0.15)) * (1 - ease(clamp((t - t_rel - 0.6) / 0.4)))
    steph.set_face(ex)
    steph.pose(x, y, face, z=j, armR=(lerp(30, 160 + 10 * fo, u), 10), elR=lerp(60, 30 - 25 * fo, u), armL=(lerp(25, 140, u), 15), elL=40,
               legL=-15 * u if j > 0.05 else 0, knL=25 * u if j > 0.05 else 0)


jumper(B["bang"], B["bang"], SPOT.x, SPOT.y)
_h = steph.hand_world("R")
P0 = Vector((_h.x, _h.y + 0.05, _h.z + 0.14))   # release point
LB_SPOT = Vector((SPOT.x, SPOT.y + 1.3, 0))     # LeBron, closing out on the shooter
STUCK = Vector((SPOT.x + 0.2, SPOT.y + 1.4, 56.0))   # where LeBron ends up (feet height)

# ---------------------------------------------------------------- the 600 balls: one mesh, every ball moved each frame
NB = 600
import bmesh
_bm = bmesh.new()
_Bi = WD.ball.matrix_world.inverted()
_mats = []
for o in [WD.ball] + list(WD.ball.children):
    tb = bmesh.new(); tb.from_mesh(o.data)
    bmesh.ops.transform(tb, matrix=_Bi @ o.matrix_world, verts=tb.verts)
    m = o.data.materials[0] if o.data.materials else WD.ball.data.materials[0]
    if m not in _mats:
        _mats.append(m)
    mi = _mats.index(m)
    for f in tb.faces:
        f.material_index = mi
    _tmp = bpy.data.meshes.new("tmpball"); tb.to_mesh(_tmp); tb.free()
    _bm.from_mesh(_tmp); bpy.data.meshes.remove(_tmp)
_TV = np.array([v.co[:] for v in _bm.verts], dtype=np.float32)
_nv = len(_TV)
_bm.faces.ensure_lookup_table()
_faces = [[v.index for v in f.verts] for f in _bm.faces]
_mi = [f.material_index for f in _bm.faces]
_sm = [f.smooth for f in _bm.faces]
_bm.free()
_allv = np.tile(_TV, (NB, 1))
_allf = [[v + k * _nv for v in f] for k in range(NB) for f in _faces]
BM = bpy.data.meshes.new("balls")
BM.from_pydata(_allv.tolist(), [], _allf)
for m in _mats:
    BM.materials.append(m)
BM.polygons.foreach_set("material_index", _mi * NB)
BM.polygons.foreach_set("use_smooth", _sm * NB)
BALLS = bpy.data.objects.new("balls", BM); bpy.context.collection.objects.link(BALLS)

# launch times: #0 the hook, #1 first quarter, #2-9 by "ten", #10-49 by "fifty", #50-598 the barrage, #599 LeBron's
L = np.zeros(NB)
L[0] = B["h_shoot"]; L[1] = B["bang"]
L[2:10] = np.linspace(B["s03"] + 0.35, B["ten"], 8)
L[10:50] = np.linspace(B["ten"] + 0.08, B["fifty"], 40)
L[50:599] = B["fifty"] + 0.05 + (B["plane"] - 0.4 - B["fifty"]) * np.linspace(0, 1, 549) ** 0.8
L[599] = B["block"] + 0.35
RISE = 2.3
# cloud slots: a fat lens over the arena, earliest balls in the middle; keep a hole where LeBron gets stuck
rs = np.random.default_rng(15)
SLOT = []
while len(SLOT) < NB - 1:
    r = 17.0 * math.sqrt(rs.uniform()); a = rs.uniform(0, TAU)
    x, y = CC.x + r * math.cos(a), CC.y + r * math.sin(a)
    z = 62.0 + rs.normal(0, 1.0) * 3.2 * (1 - (r / 17.0) ** 2) ** 0.5
    if math.hypot(x - STUCK.x, y - STUCK.y) < 2.6 and z < STUCK.z + 3.2:
        continue
    if any((x - sx) ** 2 + (y - sy) ** 2 + (z - sz) ** 2 < 0.36 ** 2 for sx, sy, sz in SLOT[-60:]):
        continue
    SLOT.append((x, y, z))
SLOT.sort(key=lambda p: math.hypot(p[0] - CC.x, p[1] - CC.y))
SLOT.append((0, 0, 0))                          # #599 rides LeBron; filled per frame
SLOT = np.array(SLOT)
_stamp('slots')
BOB = rs.uniform(0, TAU, NB)


# ---------------------------------------------------------------- the rain: targets (raycast onto roofs, cars, court, stands)
TW = B["tw"]
GOOSE_SPOT = Vector((3.2, CC.y - 0.6, 0))       # where the goose stands to blow the whistle
LB_LAND = Vector((-2.6, CC.y + 1.2, 0))         # where LeBron comes down
STEPH_END = Vector((SPOT.x + 1.0, SPOT.y - 1.5, 0))
REF_END = Vector((-2.6, SPOT.y + 2.6, 0))
KEEP_OUT = [(Vector((3.2, CC.y - 8.0, 0)), 3.0), (Vector((GOOSE_SPOT.x - 1.8, GOOSE_SPOT.y - 3.6, 0)), 1.5), (Vector((0.0, -58.0, 0)), 3.0), (Vector((10.0, -92.0, 0)), 3.0), (GOOSE_SPOT, 1.3), (LB_LAND, 1.6), (STEPH_END, 1.0), (REF_END, 1.2), (Vector((REF_END.x + 0.5, REF_END.y, 0)), 1.0)]
WD.settle()
dg = bpy.context.evaluated_depsgraph_get()
BALLS.location = (0, 0, -500)
CROWD_UP.location = (0, 0, -80)
for o in (CLOUDS,):
    o.location.z -= 400
dg.update()


def surface_z(x, y):
    hit, loc, n_, i_, ob, mx = bpy.context.scene.ray_cast(dg, (x, y, 300.0), (0, 0, -1))
    return (loc.z if hit else 0.0), (ob.name if hit else "")


TGT = np.zeros((NB, 3)); DELAY = np.zeros(NB)
HERO = {}
rt = np.random.default_rng(42)
placed = []
car_tops = [(x, y) for x, y, face, k in CARS if -80 < y < -40 and 4 < abs(x) < 8]
roof_spots = []
for yy in np.linspace(-82, -40, 40):
    for xx in (-20.0, -24.0, 20.0, 24.0):
        z, nm = surface_z(xx, yy)
        if z > 6:
            roof_spots.append((xx, yy, z))
for i in range(NB - 1):
    for _ in range(60):
        k = rt.uniform()
        if k < 0.32:                            # inside the arena
            r = 22.5 * math.sqrt(rt.uniform()); a = rt.uniform(0, TAU)
            x, y = CC.x + r * math.cos(a), CC.y + r * math.sin(a)
        elif k < 0.55:                          # plaza
            x, y = rt.uniform(-60, 60), rt.uniform(-104, -96) if rt.uniform() < 0.4 else rt.uniform(-180, -88)
            if math.hypot(x - CC.x, y - CC.y) < 25.5:
                continue
        else:                                   # downtown, roofs and streets
            x, y = rt.uniform(-32, 32), rt.uniform(-86, -36)
        if any(math.hypot(x - p.x, y - p.y) < r_ for p, r_ in KEEP_OUT):
            continue
        if any((x - px) ** 2 + (y - py) ** 2 < 0.34 ** 2 for px, py in placed[-200:]):
            continue
        break
    z, nm = surface_z(x, y)
    placed.append((x, y))
    TGT[i] = (x, y, z + 0.12)
    DELAY[i] = rt.uniform(0, 2.2)
# hero balls: car roofs, rooftops, the goose
for j, (cx, cy) in enumerate(car_tops[:5]):
    i = 100 + j * 7
    z, nm = surface_z(cx, cy)
    TGT[i] = (cx, cy, z + 0.12); DELAY[i] = B["cars"] - 0.12 - TW - math.sqrt(2 * (62 - z) / 9.8) + j * 0.05
for j, (xx, yy, zz) in enumerate(roof_spots[:6]):
    i = 200 + j * 7
    TGT[i] = (xx, yy, zz + 0.12); DELAY[i] = B["roofs"] - 0.05 - TW - math.sqrt(2 * (62 - zz) / 9.8) + j * 0.04
GB = 300                                        # the one that bonks the goose
GOOSE_HEAD = Vector((GOOSE_SPOT.x + 0.43 * math.sin(math.radians(-20)), GOOSE_SPOT.y + 0.43 * math.cos(math.radians(-20)), 1.27))
TGT[GB] = tuple(GOOSE_HEAD + Vector((0, 0, 0.12)))
DELAY[GB] = B["goose"] + 0.1 - TW - math.sqrt(2 * (Vector(SLOT[GB]).z - 1.39) / 9.8)
DELAY = np.clip(DELAY, 0.0, 6.0)
CAR_HEROES = car_tops[:5]
ROOF_HEROES = roof_spots[:6]
for o in (CLOUDS,):
    o.location.z += 400
G_ = 9.8
BALLS.location = (0, 0, 0)
_stamp('targets')
E_ = 0.5


def ball_pos(i, t, lb_hand=None):
    """where ball i is at time t"""
    if t < L[i]:
        return None
    if i == NB - 1 and lb_hand is None:
        lb_hand = STUCK + Vector((0, 0, 2.8))
    if i == NB - 1:                              # LeBron's ball rides his hand until the whistle
        if t < TW + 0.2:
            if t < L[i] + 0.45:
                return None                      # still in Steph's hands / in flight to LeBron: drawn by the game ball
            return lb_hand
        c0 = lb_hand
    else:
        c0 = None
    s = Vector(SLOT[i]) if i < NB - 1 else None
    R = TW + DELAY[i]
    if t < R or (i == NB - 1 and t < TW + 0.2):
        u = (t - L[i]) / RISE
        if u < 1:
            e = 1 - (1 - u) ** 3
            p = P0 + (s - P0) * Vector((ease(u), ease(u), e))
            return p
        return s + Vector((0.25 * math.sin(t * 0.9 + BOB[i]), 0.25 * math.cos(t * 0.7 + BOB[i]), 0.35 * math.sin(t * 1.3 + BOB[i])))
    # falling
    if c0 is None:
        c0 = s + Vector((0.25 * math.sin(R * 0.9 + BOB[i]), 0.25 * math.cos(R * 0.7 + BOB[i]), 0.35 * math.sin(R * 1.3 + BOB[i])))
        R0 = R
    else:
        R0 = TW + 0.2
    tg = Vector(TGT[i])
    h = max(0.01, c0.z - tg.z)
    tf = math.sqrt(2 * h / G_)
    tau = t - R0
    if tau < tf:
        u = tau / tf
        return Vector((lerp(c0.x, tg.x, u), lerp(c0.y, tg.y, u), c0.z - 0.5 * G_ * tau * tau))
    if i == GB:                                  # off the goose's head and onto the court
        tau -= tf
        v = 2.5
        land = Vector((tg.x + 1.5, tg.y - 0.5, 0.17))
        tb = (v + math.sqrt(v * v + 2 * G_ * (tg.z - land.z))) / G_
        if tau < tb:
            u = tau / tb
            return Vector((lerp(tg.x, land.x, u), lerp(tg.y, land.y, u), tg.z + v * tau - 0.5 * G_ * tau * tau))
        return land
    tau -= tf
    v = G_ * tf
    for k in range(3):
        v = min(v * E_, 5.2 * E_ ** k)
        tb = 2 * v / G_
        if tau < tb:
            return Vector((tg.x, tg.y, tg.z + v * tau - 0.5 * G_ * tau * tau))
        tau -= tb
    return tg


_off = np.array([0, 0, -400.0], dtype=np.float32)


def balls(t, lb_hand=None, skip=()):
    P = np.zeros((NB, 3), dtype=np.float32)
    for i in range(NB):
        p = None if i in skip else ball_pos(i, t, lb_hand)
        P[i] = _off if p is None else (p.x, p.y, p.z)
    co = (_TV[None, :, :] + P[:, None, :]).reshape(-1)
    BM.vertices.foreach_set("co", co)
    BM.update()


# ---------------------------------------------------------------- shared
def reset(t):
    park(*PEOPLE)
    GOOSE.location = (0, -3000, -200); GOOSE.rotation_euler = (0, 0, 0)
    WHISTLE.location = (0, -3000, -200)
    for r in RINGS:
        r.scale = (0, 0, 0)
    LADDER.location = (0, -3000, -200); LADDER.rotation_euler = (0, 0, 0)
    PLANE.location = (0, -3000, -200)
    for o in KOB:
        o.location = (0, -3000, -200)
    MACHINE.location = (0, 0, -60)
    place_ball((0, 0, -50), False)
    crowd(t > B["clouds"])
    for p in PEOPLE:
        p.root.rotation_euler = (0, 0, 0)


def cam(pos, tgt, lens, amp=0.0, t=0.0):
    p, q = Vector(pos), Vector(tgt)
    if amp > 0:
        p += Vector((math.sin(t * 37.1), math.sin(t * 29.3 + 1.0), math.sin(t * 43.7 + 2.0))) * amp
        q += Vector((math.sin(t * 31.3 + 0.5), math.sin(t * 41.9 + 1.5), math.sin(t * 27.7 + 2.5))) * amp * 1.6
    look(tuple(p), tuple(q), lens)


def lookup(p, x, y, face, ex="stare", shrug=0.0, lean=-6, head=-32):
    p.set_face(ex)
    p.pose(x, y, face, head=head, lean=lean, armL=(lerp(8, 20, shrug), lerp(14, 62, shrug)), armR=(lerp(8, 20, shrug), lerp(14, 62, shrug)),
           elL=lerp(18, 95, shrug), elR=lerp(18, 95, shrug))


# game spots (attacking the north rim)
GSW_SPOTS = [(-5.6, -121.5), (5.8, -120.2), (-2.6, -117.6), (-5.0, -131.5)]
LAL_SPOTS = [(-4.6, -120.0), (4.6, -119.0), (-1.4, -116.4), (2.2, -125.0)]
REF_SPOT = (7.9, -123.0)


def team_stand(t, lookup_t=None, shrug_t=None, skip_lal=()):
    for i, p in enumerate(GSW):
        x, y = GSW_SPOTS[i]
        up = lookup_t is not None and t > lookup_t + 0.1 * i
        if up:
            lookup(p, x, y, facing(x, y, 0, -100), "stare" if i % 2 else "shocked", ease(clamp((t - shrug_t) / 0.5)) if shrug_t and t > shrug_t else 0.0)
        else:
            p.set_face("determined"); p.pose(x, y, facing(x, y, SPOT.x, SPOT.y), crouch=0.06, armL=(15, 20), armR=(15, 20), elL=30, elR=30)
    for i, p in enumerate(LAL):
        if i in skip_lal:
            continue
        x, y = LAL_SPOTS[i]
        up = lookup_t is not None and t > lookup_t + 0.08 * i
        if up:
            lookup(p, x, y, facing(x, y, 0, -100), "shocked" if i % 2 else "stare", ease(clamp((t - shrug_t) / 0.5)) if shrug_t and t > shrug_t else 0.0)
        else:
            p.set_face("determined"); p.pose(x, y, facing(x, y, SPOT.x, SPOT.y - 1), crouch=0.1, armL=(25, 35), armR=(25, 35), elL=30, elR=30)


# ---------------------------------------------------------------- s01: the hook
def s01_hook(t):
    reset(t)
    jumper(t, B["h_shoot"], SPOT.x, SPOT.y, ex="hyped" if t > B["h_shoot"] + 0.6 else "determined")
    if t < B["h_shoot"]:
        h = steph.hand_world("R")
        place_ball(WD.dribble_ball(h, t, 2.2) if t < B["h_shoot"] - 0.5 else (h.x, h.y + 0.05, h.z + 0.14))
    balls(t)
    if t < B["h_shoot"] + 0.1:                  # a normal day: Steph at 30 feet
        cam((2.4, SPOT.y - 4.4, 1.5), (SPOT.x, SPOT.y + 0.8, 1.5), 24)
    elif t < B["h_stays"]:                      # it goes up... and up
        p = ball_pos(0, t)
        u = ease(clamp((t - B["h_shoot"]) / 0.9))
        chase = p + Vector((1.1, -2.2, -0.9))
        cam(vlerp((2.4, SPOT.y - 4.4, 1.5), tuple(chase), u), tuple(vlerp((SPOT.x, SPOT.y + 0.8, 1.5), tuple(p), min(1.0, u * 1.6))), 26)
    else:                                       # and stays up there
        p = Vector(SLOT[0])
        cam((p.x + 2.2, p.y - 3.6, p.z - 0.9), (p.x, p.y, p.z - 0.2), 26)


# ---------------------------------------------------------------- s02: first quarter
def s02_first(t):
    reset(t)
    tb = B["bang"]
    if t < tb - 0.6:                            # brings it up
        u = clamp((t - B["s02"]) / (tb - 0.6 - B["s02"]))
        y = lerp(SPOT.y - 9.0, SPOT.y, ease(u))
        steph.set_face("determined")
        steph.pose(SPOT.x, y, 0, crouch=0.05, lean=10, armR=(30, 15), elR=60, armL=(25, 30), elL=40, **run_cycle(t, 9, 22 * (1 - u * u)))
        h = steph.hand_world("R"); place_ball(WD.dribble_ball(h, t, 3.0))
    else:
        jumper(t, tb, SPOT.x, SPOT.y, ex="smug" if t > tb + 1 else "determined")
        if t < tb:
            h = steph.hand_world("R"); place_ball((h.x, h.y + 0.05, h.z + 0.14))
        if t > B["ref"]:                         # looks up with everyone else
            lookup(steph, SPOT.x, SPOT.y, 0, "stare", ease(clamp((t - B["nobody"]) / 0.5)) if t > B["nobody"] else 0.0)
    # the defender closing out, then looking up
    d = LAL[3]
    if t < tb + 0.3:
        dy = lerp(SPOT.y - 6.0, SPOT.y + 1.6, ease(clamp((t - B["s02"]) / (tb - 0.8 - B["s02"]))))
        d.set_face("determined")
        d.pose(SPOT.x + 0.3, dy if t < tb - 0.8 else SPOT.y + 1.6, 180, crouch=0.1, armL=(25, 35), armR=(150 if t > tb - 0.5 else 25, 15), elL=30, elR=10)
    else:
        lookup(d, SPOT.x + 0.3, SPOT.y + 1.6, 180, "shocked", ease(clamp((t - B["nobody"]) / 0.5)) if t > B["nobody"] else 0.0)
    team_stand(t, tb + 0.4, B["nobody"], skip_lal=(3,))
    rx, ry = REF_SPOT
    lookup(ref, rx, ry, -90, "stare", 0.0, head=-48 if t > tb + 0.5 else 0)
    balls(t)
    if t < B["clouds"]:                         # pull up from thirty feet... BANG
        cam((5.2, SPOT.y - 6.0, 2.0), (SPOT.x, SPOT.y + 2.0, 2.0), 22)
    elif t < B["ref"]:                          # straight into the clouds
        p = ball_pos(1, t)
        cam((p.x + 3.0, p.y - 5.0, p.z - 1.6), (p.x, p.y, p.z), 24)
    elif t < B["nobody"]:                       # the ref is still looking up
        cam((rx - 2.0, ry - 0.7, 2.7), (rx, ry, 1.75), 30)
    else:                                       # nobody knows what to do
        cam((2.8, SPOT.y - 2.6, 1.6), (0, SPOT.y + 1.0, 1.7), 20)


# ---------------------------------------------------------------- s03: the barrage
def barrage(t):
    """machine feeds, Steph fires as fast as it can feed him"""
    i = int(np.searchsorted(L, t))               # next ball to go
    i = max(2, min(i, 598))
    tl = L[i]; tp = L[i - 1] if i > 2 else tl - 0.4
    per = max(0.06, tl - tp)
    u = clamp((t - tp) / per)                   # 0 just released, 1 releasing the next
    up = ease(clamp((u - 0.35) / 0.65))
    steph.set_face("hyped")
    steph.pose(SPOT.x, SPOT.y, 0, z=0.12 * up, armR=(lerp(40, 165, up), 10), elR=lerp(70, 20, up), armL=(lerp(35, 140, up), 15), elL=lerp(55, 40, up))
    return i, u


def s03_pile(t):
    reset(t)
    MACHINE.location = (0, 0, 0)
    skip = ()
    if t < B["ten"]:
        i, u = barrage(t)
        h = steph.hand_world("R"); hb_ = Vector((h.x, h.y + 0.05, h.z + 0.14))
        if u < 0.35:                            # feed: chute -> hands
            place_ball(tuple(CHUTE.lerp(hb_, ease(u / 0.35))))
        else:
            place_ball(tuple(hb_))
    else:
        steph.set_face("hyped"); barrage(t)
    team_stand(t, B["s03"] - 1.0, None)
    lookup(ref, REF_SPOT[0], REF_SPOT[1], -90, "shocked", 0.0, head=-48)
    balls(t, skip=skip)
    pl = None
    if t > B["plane"] - 1.0:                    # the plane swerves around the cloud
        u = (t - (B["plane"] - 1.0)) / 3.2
        x = lerp(-150, 150, u)
        y = CC.y + 34.0 * math.exp(-(x / 45.0) ** 2) - 6.0
        dy = 34.0 * math.exp(-(x / 45.0) ** 2) * (-2 * x / 45.0 ** 2)
        PLANE.location = (x, y, 63.0)
        PLANE.rotation_euler = (0, math.radians(-25) * math.copysign(min(1.0, abs(dy) * 1.5), -x), -math.pi / 2 + math.atan(dy))
        pl = Vector((x, y, 63.0))
    if t < B["ten"]:                            # so he keeps shooting (the machine can barely keep up)
        cam((2.6, SPOT.y + 4.6, 1.5), (SPOT.x - 0.3, SPOT.y, 2.2), 22)
    elif t < B["cloud"]:                        # ten threes, fifty threes: the stream from above
        cam((7.0, SPOT.y - 9.0, 24.0), (SPOT.x, SPOT.y, 30.0), 22)
    elif t < B["plane"] - 0.4:                  # a whole cloud over the arena
        u = ease((t - B["cloud"]) / (B["plane"] - 0.4 - B["cloud"]))
        cam(vlerp((26.0, -104.0, 40.0), (30.0, -100.0, 44.0), u), (CC.x, CC.y, 60.0), 24)
    else:                                       # a plane has to fly around it
        cam((60.0, -205.0, 58.0), (0, CC.y + 5.0, 62.0), 20)


# ---------------------------------------------------------------- s04: LeBron
def lb_z(t):
    tb = B["block"]
    if t < tb:
        return 0.0
    tc = tb + 0.45                               # gets a hand on it at the top of his jump
    if t < tc:
        return 0.95 * math.sin(math.pi * 0.5 * (t - tb) / 0.45)
    u = clamp((t - tc) / (B["stuck"] - tc))
    return 0.95 + (STUCK.z - 0.95) * (1 - (1 - u) ** 2.2)


def lebron_pose(t, x=None, y=None):
    tb = B["block"]
    z = lb_z(t)
    x = LB_SPOT.x if x is None else x; y = LB_SPOT.y if y is None else y
    if t < tb:
        lebron.set_face("determined")
        lebron.pose(x, y, 180, crouch=0.1, armL=(25, 35), armR=(lerp(25, 150, ease(clamp((t - (tb - 0.4)) / 0.4))), 12), elL=30, elR=10)
        return
    up = t > tb + 0.45
    fl = math.sin(t * 9) if t > B["stuck"] - 0.6 else 0.0
    lebron.set_face("hyped" if t < tb + 0.9 else ("shocked" if t < B["stuck"] + 0.4 else "scared"))
    if z > 2:
        lebron.pose(x, y, 180, z=z + (STUCK.y - y) * 0, armR=(0, 168), elR=6, armL=(20 + 25 * fl, 70 + 20 * fl), elL=30,
                    legL=-30 + 25 * fl, legR=20 - 25 * fl, knL=40 + 20 * fl, knR=50 - 20 * fl, head=-20)
    else:
        lebron.pose(x, y, 180, z=z, armR=(0, 160), elR=10, armL=(20, 50), elL=30, legL=-25, knL=40)


def ladder_at_ref():
    WD.settle()
    h = ref.hand_world("R")
    rz = ref.root.rotation_euler.z
    side = Vector((math.cos(rz), math.sin(rz), 0))
    LADDER.location = (h.x + side.x * 0.3, h.y + side.y * 0.3, 0.0)
    LADDER.rotation_euler = (0, 0, rz)


def lb_ball():
    h = lebron.hand_world("R")
    return Vector((h.x, h.y, h.z + 0.14))


def s04_lebron(t):
    reset(t)
    tb = B["block"]
    sy = LB_SPOT.y + (STUCK.y - LB_SPOT.y) * clamp((t - tb) / 1.0)
    lebron_pose(t, STUCK.x * clamp((t - tb) / 1.0) + LB_SPOT.x * (1 - clamp((t - tb) / 1.0)), sy)
    tr = L[NB - 1]
    jumper(t, tr, SPOT.x, SPOT.y, ex="shocked" if t > tr + 0.6 else "determined")
    if t > B["stuck"]:
        lookup(steph, SPOT.x, SPOT.y, 0, "stare", 0.0, head=-48)
    if t < tr:
        h = steph.hand_world("R"); place_ball((h.x, h.y + 0.05, h.z + 0.14))
    elif t < tr + 0.45:                         # into LeBron's palm
        u = (t - tr) / 0.45
        place_ball(tuple(P0.lerp(lb_ball(), ease(u))))
    team_stand(t, tr + 0.6, None)
    # the ref brings a ladder
    if t > B["ladder"] - 1.4:
        u = clamp((t - (B["ladder"] - 1.4)) / 1.6)
        rx, ry = lerp(9.5, REF_END.x + 0.0, ease(u)), lerp(CC.y + 6.0, REF_END.y, ease(u))
        ref.set_face("determined" if u < 1 else "stare")
        ref.pose(rx, ry, facing(rx, ry, REF_END.x, REF_END.y) if u < 1 else 0, head=-40 if u >= 1 else 0, armR=(35, 25), elR=40, armL=(20, 20), elL=30,
                 **(run_cycle(t, 8, 22) if u < 1 else {}))
        ladder_at_ref()
    else:
        lookup(ref, REF_SPOT[0], REF_SPOT[1], -90, "shocked", 0.0, head=-48)
    balls(t, lb_ball() if t > tr + 0.45 else None)
    WD.settle(); lb = lebron.neck.matrix_world.translation.copy()
    if t < tb + 0.5:                            # LeBron tries to block one
        cam((-4.2, SPOT.y - 4.0, 1.9), (SPOT.x, SPOT.y + 1.0, 2.2), 22)
    elif t < B["stuck"] - 0.2:                  # he jumps so high...
        cam((-6.0, lb.y - 9.0, max(2.0, lb.z - 3.0)), (lb.x, lb.y, lb.z + 0.5), 24)
    elif t < B["ladder"] - 0.3:                 # ...he gets stuck up there too
        cam((lb.x + 3.4, lb.y - 5.0, lb.z - 0.4), (lb.x, lb.y, lb.z + 0.2), 26)
    else:                                       # somebody get a ladder
        cam((REF_END.x - 3.2, REF_END.y - 3.4, 0.8), (REF_END.x + 0.2, REF_END.y + 0.5, 6.5), 16)


# ---------------------------------------------------------------- s05: the goose and the whistle
def goose_s05(t):
    t0 = B["s05"]; ta = t0 + 1.9
    if t < ta:
        u = ease(clamp((t - t0) / (ta - t0)))
        x = lerp(10.5, GOOSE_SPOT.x, u)
        waddle(GOOSE, t, x, GOOSE_SPOT.y, -90, speed=1.0)
    else:
        f = -90 + 70 * ease(clamp((t - ta) / 0.4))
        hk = B["blows"] + 0.1 < t < B["blows"] + 1.0 or (TW - 0.1 < t < TW + 0.5)
        waddle(GOOSE, t, GOOSE_SPOT.x, GOOSE_SPOT.y, f, speed=0.0, honk=hk)
    WD.settle()
    WHISTLE.matrix_world = GOOSE.matrix_world @ Matrix.Translation((0, 0.66, 1.12))


def lb_stuck_pose(t, x=None):
    lebron_pose(max(t, B["stuck"] + 0.5), STUCK.x, STUCK.y)


def lb_fall(t):
    """after the whistle LeBron drops with the balls and lands sitting"""
    R0 = TW + 0.2
    tf = math.sqrt(2 * STUCK.z / G_)
    tau = t - R0
    if tau < tf:
        u = tau / tf
        x, y = lerp(STUCK.x, LB_LAND.x, u), lerp(STUCK.y, LB_LAND.y, u)
        lebron.set_face("scared")
        lebron.pose(x, y, 180, z=STUCK.z - 0.5 * G_ * tau * tau, armL=(10, 150), armR=(10, 150), elL=20, elR=20, legL=-20, legR=20, knL=30, knR=30)
    else:                                       # sitting on the court, dazed
        lebron.set_face("sad")
        lebron.pose(LB_LAND.x, LB_LAND.y, 150, legL=-85, legR=-85, knL=10, knR=10, lean=-14, armL=(-20, 25), armR=(-20, 25), elL=10, elR=10)


def s05_goose(t):
    reset(t)
    if t < TW + 0.2:
        lb_stuck_pose(t)
    else:
        lb_fall(t)
    goose_s05(t)
    if B["blows"] + 0.1 < t < B["blows"] + 1.1:
        bk = GOOSE.matrix_world @ Vector((0, 0.72, 1.12))
        for k, r in enumerate(RINGS):
            u = ((t - B["blows"] - 0.1 - k * 0.2) / 0.6) % 1.0 if t - B["blows"] - 0.1 - k * 0.2 > 0 else -1
            if 0 <= u <= 1:
                r.location = bk + Vector((0, 0, 0.1 + 0.4 * u)); r.rotation_euler = (0, 0, 0); sc = 0.12 + 0.45 * u; r.scale = (sc, sc, sc * 0.3)
    lookup(steph, SPOT.x, SPOT.y, -60, "stare", 0.0, head=-20)
    ref.set_face("stare"); ref.pose(REF_END.x, REF_END.y, 0, head=-40, armR=(35, 25), elR=40, armL=(20, 20), elL=30)
    ladder_at_ref()
    team_stand(t, B["s05"] - 5, None)
    balls(t, lb_ball())
    if t < B["blows"]:                          # the goose ref waddles out
        gl = GOOSE.location
        cam((gl.x + 1.0, gl.y - 5.0, 0.8), (gl.x - 0.8, gl.y, 0.7), 24)
    elif t < TW:                                # he blows the whistle
        cam((GOOSE_SPOT.x + 0.4, GOOSE_SPOT.y + 3.6, 1.35), (GOOSE_SPOT.x - 0.1, GOOSE_SPOT.y, 1.15), 30)
    else:                                       # every single ball comes down at once
        u = ease(clamp((t - TW) / 2.4))
        cam((CC.x + 30.0, CC.y - 30.0, lerp(70.0, 45.0, u)), (CC.x, CC.y, lerp(60.0, 25.0, u)), 22)


# ---------------------------------------------------------------- s06: the rain
def s06_end(t):
    reset(t)
    lb_fall(t)
    tg = B["goose"] + 0.1
    if t < tg:
        waddle(GOOSE, t, GOOSE_SPOT.x, GOOSE_SPOT.y, -20, speed=0.0)
    else:                                       # bonk: keels over onto his side, sitting on the floor (not in it)
        u = ease(clamp((t - tg) / 0.45))
        waddle(GOOSE, t, GOOSE_SPOT.x, GOOSE_SPOT.y, -20, speed=0.0)
        GOOSE.rotation_euler = (0, math.radians(88 * u), -math.radians(-20))
        GOOSE.location.z = 0.0
        WD.settle()
        Mw = np.array(GOOSE.matrix_world)
        zs = _GV @ Mw[2, :3] + Mw[2, 3]
        GOOSE.location.z = -float(zs.min()) + 0.005
    WD.settle()
    ko_birds(t, tg + 0.45)
    WHISTLE.matrix_world = GOOSE.matrix_world @ Matrix.Translation((0, 0.66, 1.12))
    sh = ease(clamp((t - B["final"]) / 0.6))
    lookup(steph, STEPH_END.x, STEPH_END.y, -30, "smug" if t > B["final"] else "shocked", sh, head=lerp(-25, 0, sh))
    ref.set_face("shocked"); ref.pose(REF_END.x, REF_END.y, 0, head=-10, armR=(35, 25), elR=40, armL=(20, 20), elL=30)
    ladder_at_ref()
    team_stand(t, B["s05"] - 5, None)
    balls(t, lb_ball())
    c = Vector((CAR_HEROES[0][0], CAR_HEROES[0][1], 0)) if CAR_HEROES else Vector((5.9, -60, 0))
    if t < B["cars"] - 0.6:                     # six hundred basketballs rain on the city
        if t < B["s06"] + 1.4:
            cam((0.0, -58.0, 2.4), (0, -112.0, 26.0), 18)
        else:
            cam((10.0, -92.0, 2.2), (-2.0, -60.0, 14.0), 18)
    elif t < B["roofs"]:                        # cars!
        cam((c.x - 0.9, c.y - 3.4, 3.8), (c.x, c.y, 1.7), 26)
    elif t < B["goose"]:                        # roofs!
        rx, ry, rz = ROOF_HEROES[0] if ROOF_HEROES else (20, -60, 20)
        cam((rx * 0.6, ry - 8.0, rz + 7.0), (rx, ry + 1.5, rz), 24)
    elif t < B["final"]:                        # the goose!
        cam((GOOSE_SPOT.x - 1.8, GOOSE_SPOT.y - 3.6, 1.0), (GOOSE_SPOT.x, GOOSE_SPOT.y, 0.8), 26)
    else:                                       # final score
        u = ease((t - B["final"]) / (DUR - B["final"]))
        cam(vlerp((3.0, CC.y - 7.5, 2.2), (3.4, CC.y - 8.5, 2.6), u), (0.5, CC.y + 1.2, 1.0), 28)


SHOTS = [
    ("s01_hook", 0.0, B["s02"], s01_hook, False),
    ("s02_first", B["s02"], B["s03"], s02_first, False),
    ("s03_pile", B["s03"], B["s04"], s03_pile, False),
    ("s04_lebron", B["s04"], B["s05"], s04_lebron, False),
    ("s05_goose", B["s05"], B["s06"], s05_goose, False),
    ("s06_end", B["s06"], DUR, s06_end, False),
]

if __name__ == "__main__":
    run(SHOTS, DUR)
