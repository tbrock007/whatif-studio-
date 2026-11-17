"""Ep18: What if Tom Brady was your Uber driver?  Street set (city -> highway) + an airport built past the office park.
Black convertible, the 60-yard suitcase, Omaha, the red light, the bus juke, the phone spike, straight through the terminal,
through security, onto the runway, and the goose ref flying the plane.  python3 scene.py chunk|multi|times|plan ..."""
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
STR.build_street()
WD.CAM.data.clip_end = 5000
ST = "slab"
_R = _rnd.Random(18)
WHT, BLK = (0.97, 0.97, 0.97), (0.06, 0.06, 0.07)
NAVY, RED = (0.06, 0.12, 0.3), (0.78, 0.1, 0.15)
INK = smat("ink", (0.02, 0.02, 0.025), ST)
FAST, MID, SLOW = STR.FAST, STR.MID, STR.SLOW


# ---------------------------------------------------------------- the street keeps going south (the pickup shot looks that way)
def extend_south(y0=-330.0, y1=-89.0):
    A = smat("asphalt", (0.09, 0.09, 0.1), ST); WH = smat("line_w", (0.92, 0.92, 0.9), ST); YE = smat("line_y", (0.95, 0.75, 0.1), ST)
    SW = smat("sidewalk", (0.62, 0.6, 0.57), ST); CU = smat("curb", (0.75, 0.74, 0.72), ST); GR = smat("grass", (0.2, 0.45, 0.14), ST)
    WIN = smat("window", (0.45, 0.62, 0.78), ST, gloss=True)
    BLD = [smat(f"bld{i}", c, ST) for i, c in enumerate([(0.78, 0.5, 0.36), (0.85, 0.8, 0.68), (0.55, 0.6, 0.66), (0.75, 0.68, 0.5),
                                                         (0.6, 0.36, 0.3), (0.88, 0.86, 0.82), (0.4, 0.45, 0.52)])]
    L = y1 - y0; yc = (y0 + y1) / 2
    g = STR.Batch("road_south")
    g.box((400, L + 40, 0.2), (0, yc - 20, -0.12), GR)
    g.box((24.0, L, 0.02), (0, yc, 0.0), A)
    for sx in (-1, 1):
        g.box((3.0, L, 0.18), (sx * 12.8, yc, 0.09), SW)
        g.box((0.25, L, 0.2), (sx * 11.4, yc, 0.1), CU)
        g.box((0.15, L, 0.005), (sx * 11.2, yc, 0.012), WH)
        for xl in (4.1, 7.7):
            y = y0
            while y < y1:
                g.box((0.13, 3.0, 0.005), (sx * xl, y, 0.012), WH); y += 9
    g.box((0.12, L, 0.005), (-0.12, yc, 0.012), YE); g.box((0.12, L, 0.005), (0.12, yc, 0.012), YE)
    rr = _rnd.Random(7)
    for sx in (-1, 1):
        y = y0
        while y < y1:
            w = rr.uniform(10, 20); h = rr.choice([8, 11, 14, 18, 24, 30]); d = rr.uniform(10, 16)
            x = sx * (15.5 + d / 2)
            g.box((d, w - 0.8, h), (x, y + w / 2, h / 2), rr.choice(BLD))
            for k in range(int(h / 3.2)):
                g.box((0.08, w - 2.4, 1.3), (x - sx * (d / 2 + 0.02), y + w / 2, 1.9 + k * 3.2), WIN)
            y += w
    g.done()


extend_south()


def park(*os_):
    for o in os_:
        o.location = (0, -3000, -500)


# ---------------------------------------------------------------- the airport (past the office park)
TY0, TY1 = 840.0, 880.0                          # terminal front / back glass
PLANE_Y = 952.0
AP = STR.Batch("airport")
TARM = smat("tarmac", (0.2, 0.2, 0.22), ST); TARM2 = smat("tarmac2", (0.26, 0.26, 0.27), ST)
YEL = smat("tyel", (0.95, 0.75, 0.1), ST); WHM = smat("twht", (0.92, 0.92, 0.9), ST)
TER = smat("terminal", (0.82, 0.84, 0.88), ST); TROOF = smat("troof", (0.55, 0.58, 0.64), ST)
FLOOR = smat("tfloor", (0.9, 0.88, 0.84), ST); STEEL = smat("steel", (0.5, 0.52, 0.56), ST)
TSAB = smat("tsablue", (0.16, 0.26, 0.5), ST); CURBM = smat("curbm", (0.75, 0.74, 0.72), ST)
AP.box((60, 70, 0.04), (0, 810, 0.02), TARM)                                         # approach + drop-off lanes
AP.box((0.3, 46, 0.2), (12.6, 812, 0.1), CURBM)                                      # drop-off curb
AP.box((5.0, 46, 0.03), (15.2, 812, 0.04), TARM2)                                     # the drop-off lane he ignores
for k in range(6):
    AP.box((1.0, 0.25, 0.01), (15.2, 792 + k * 7, 0.06), WHM, rz=0.6)
AP.box((70, 40, 0.06), (0, 860, 0.03), FLOOR)                                        # terminal floor
AP.box((70, 0.4, 12), (0, TY0 - 0.3, 6.0 + 4.2), TER)                               # facade band above the glass
for x0, x1 in ((-35, -7), (9, 35)):                                                  # front wall either side of the glass bay
    AP.box((x1 - x0, 0.5, 4.2), ((x0 + x1) / 2, TY0, 2.1), TER)
    AP.box((x1 - x0, 0.5, 4.2), ((x0 + x1) / 2, TY1, 2.1), TER)
AP.box((70, 0.4, 12), (0, TY1 + 0.3, 6.0 + 4.2), TER)
for s in (-1, 1):
    AP.box((0.5, 40, 16), (s * 35, 860, 8), TER)
AP.box((71, 41, 0.5), (0, 860, 16.2), TROOF)
for x in (-20, -8, 14, 26):                                                          # columns inside
    AP.cyl(0.35, 16, (x, 860, 8), STEEL, seg=8)
# security: metal detector arches + x-ray belt
ARCHES = []
for k, x in enumerate((-3.5, -1.0, 1.5)):
    if k == 2:
        continue
    AP.box((0.2, 0.6, 2.3), (x - 0.5, 857, 1.15), TSAB); AP.box((0.2, 0.6, 2.3), (x + 0.5, 857, 1.15), TSAB); AP.box((1.2, 0.6, 0.25), (x, 857, 2.4), TSAB)
AP.box((1.0, 7.0, 0.9), (5.4, 856, 0.45), STEEL); AP.box((1.2, 1.6, 1.5), (5.4, 856, 1.0), TSAB)
# tarmac + runway
AP.box((400, 300, 0.05), (0, 1030, 0.025), TARM)
AP.box((400, 46, 0.06), (0, 1010, 0.03), TARM2)
for x in range(-190, 200, 18):
    AP.box((9, 0.6, 0.01), (x, 1010, 0.07), WHM)
AP.box((0.3, 70, 0.01), (FAST, 915, 0.06), YEL)
AP_O = AP.done(); AP_O.visible_shadow = False   # no roof shadow: the terminal interior stays lit
STR.sign_text("DEPARTURES", 2.2, (0.1, 0.18, 0.4), (0, TY0 - 0.55, 9.5), rz=math.pi)
STR.sign_text("DROP OFF", 0.9, (0.98, 0.98, 0.98), (15.2, 790, 3.6), rz=math.pi)
dsg = STR.Batch("dropsign"); dsg.cyl(0.08, 3.4, (13.4, 790.5, 1.7), STEEL, seg=6); dsg.box((4.6, 0.08, 1.3), (15.2, 790.5, 3.55), smat("dsgreen", (0.1, 0.45, 0.25), ST)); dsg.done()
STR.sign_text("SECURITY", 0.8, (0.98, 0.98, 0.98), (-2.2, 852.5, 3.9), rz=math.pi)
ssg = STR.Batch("secsign"); ssg.box((5.2, 0.1, 1.1), (-2.2, 852.6, 3.85), TSAB); ssg.done()

# the arch he hits (its own object so it can fly)
ARCH = STR.Batch("arch")
ARCH.box((0.2, 0.6, 2.3), (-0.5, 0, 1.15), TSAB); ARCH.box((0.2, 0.6, 2.3), (0.5, 0, 1.15), TSAB); ARCH.box((1.2, 0.6, 0.25), (0, 0, 2.4), TSAB)
ARCH = ARCH.done()
BINS = []
for k in range(5):
    bb = STR.Batch(f"bin{k}"); bb.box((0.6, 0.45, 0.14), (0, 0, 0.07), smat("bin", (0.55, 0.58, 0.62), ST))
    bb.box((0.4, 0.3, 0.25), (0, 0, 0.2), smat(f"bag{k}", [(0.8, 0.2, 0.2), (0.2, 0.3, 0.7), (0.15, 0.15, 0.15), (0.9, 0.7, 0.2), (0.3, 0.6, 0.3)][k], ST))
    BINS.append(bb.done())

# glass walls made of shards (they sit tiled as panes until he hits them)
GLASS = STR.glow("glassm", (0.62, 0.8, 0.92), 0.6, alpha=0.38)
EDGE = smat("glassedge", (0.75, 0.88, 0.95), ST, gloss=True)


def glass_wall(name, y, x0=-7.0, x1=9.0, z1=4.2, nx=16, nz=6):
    out = []
    w, h = (x1 - x0) / nx, z1 / nz
    for i in range(nx):
        for j in range(nz):
            b_ = STR.Batch(f"{name}{i}_{j}")
            b_.box((w * 0.97, 0.06, h * 0.97), (0, 0, 0), GLASS)
            o = b_.done(); o.visible_shadow = False
            home = Vector((x0 + (i + 0.5) * w, y, (j + 0.5) * h))
            o.location = home
            out.append(dict(o=o, home=home, v=None, spin=Vector((_R.uniform(-9, 9), _R.uniform(-9, 9), _R.uniform(-9, 9)))))
    fr = STR.Batch(name + "frame")
    for i in range(nx + 1):
        fr.box((0.08, 0.1, z1), (x0 + i * w, y, z1 / 2), EDGE)
    fr.box((x1 - x0, 0.12, 0.12), ((x0 + x1) / 2, y, z1), EDGE)
    frame_o = fr.done()
    return out, frame_o


FRONT, FRONT_F = glass_wall("gf", TY0)
BACK, BACK_F = glass_wall("gb", TY1)


def shatter(shards, t, t_hit, car_x, vy, frame_o=None):
    """before t_hit: tiled panes. after: every shard flies out ahead of the car, spinning, falls, skids to a stop"""
    a = t - t_hit
    for sd in shards:
        o, h = sd["o"], sd["home"]
        if a < 0:
            o.location = h; o.rotation_euler = (0, 0, 0); continue
        if sd["v"] is None:
            d = h.x - car_x
            sd["v"] = Vector((d * 1.6 + _R.uniform(-2, 2), vy * _R.uniform(0.35, 0.8), _R.uniform(1.0, 5.0)))
        v = sd["v"]
        tl = min(a, 1.4)
        p = h + v * tl * (1 - 0.25 * tl) + Vector((0, 0, -4.9 * tl * tl))
        if p.z < 0.04:
            p.z = 0.04
        o.location = p
        o.rotation_euler = tuple(sd["spin"] * tl)
    if frame_o is not None:
        frame_o.scale = (1, 1, 1) if a < 0 else (0, 0, 0)


# ---------------------------------------------------------------- the plane
PL = STR.Batch("plane")
PW = smat("planewhite", (0.95, 0.95, 0.96), ST); PB = smat("planeblue", (0.12, 0.24, 0.55), ST); PG = smat("planegrey", (0.6, 0.62, 0.66), ST)
PWIN = smat("pwin", (0.08, 0.1, 0.14), ST, gloss=True)
PL.cyl(2.2, 34, (0, 0, 3.4), PW, seg=20, rot=(0, math.pi / 2, 0))                      # fuselage along x, nose at +x
PL.cyl(2.2, 4.0, (19.0, 0, 3.4), PW, seg=20, rot=(0, math.pi / 2, 0), r2=0.9)            # nose cone
PL.cyl(2.2, 6.0, (-20.0, 0, 3.8), PW, seg=20, rot=(0, -math.pi / 2, 0), r2=0.5)           # tail cone
PL.box((34.4, 4.46, 0.5), (0, 0, 2.6), PB)                                              # belly stripe
PL.box((6, 26, 0.5), (-1, 0, 2.2), PG)                                                  # wings
PL.box((3, 9, 0.35), (-19.5, 0, 4.4), PG)
PL.box((4.5, 0.4, 6.0), (-20.5, 0, 7.4), PB)                                            # tail fin
for s in (-1, 1):
    PL.cyl(0.95, 3.6, (0.5, s * 6.5, 1.3), PG, seg=14, rot=(0, math.pi / 2, 0))
for k in range(22):
    PL.box((0.45, 4.48, 0.55), (-14 + k * 1.3, 0, 4.25), PWIN)                          # cabin windows (both sides)
PL.box((1.2, 4.0, 0.7), (19.4, 0, 4.25), PWIN)                                           # cockpit windscreen band
PL.box((1.2, 0.3, 2.2), (14.0, -2.2, 3.3), PB)                                           # door
PL.box((1.4, 0.06, 0.95), (15.6, -1.86, 4.6), PWIN)                                         # open cockpit side window
for g in ((-2, -1.6), (17.5, -0.9)):                                                     # gear
    PL.cyl(0.45, 0.4, (g[0], -1.2, 0.45), BLK and smat("tyre", BLK, ST), seg=10, rot=(math.pi / 2, 0, 0))
    PL.cyl(0.45, 0.4, (g[0], 1.2, 0.45), smat("tyre", BLK, ST), seg=10, rot=(math.pi / 2, 0, 0))
PLANE = PL.done()
STAIRS = STR.Batch("stairs")
for k in range(12):
    STAIRS.box((1.6, 0.42, 0.24), (0, -k * 0.42, 3.0 - k * 0.27), smat("stairwhite", (0.9, 0.9, 0.9), ST))
for sx in (-1, 1):                               # side stringers + handrails (the treads stay visible)
    STAIRS.box((0.1, 5.4, 0.3), (sx * 0.85, -2.35, 1.55), STEEL, rx=0.53)
    STAIRS.box((0.06, 5.4, 0.06), (sx * 0.85, -2.35, 2.55), STEEL, rx=0.53)
    for k in range(4):
        STAIRS.box((0.05, 0.05, 1.0), (sx * 0.85, -0.5 - k * 1.3, 3.0 - (0.5 + k * 1.3) * 0.584 + 0.35), STEEL)
STAIRS.box((1.9, 1.2, 0.04), (0, -4.9, 0.02), STEEL)
STAIRS = STAIRS.done()
STAIRS.location = (14.0, PLANE_Y - 2.4, 0)
PX0 = FAST - 14.0
LEAN_X = float(os.environ.get("LEAN_X", "-32"))                                # plane x so the door lines up with the car's lane

# the pilot: the goose ref, head out of the cockpit side window, in a pilot hat
REFT = goose_template("ref_tpl", ref=True)
PILOT = hero_goose(REFT, "pilot")
HAT = STR.Batch("pilothat")
HAT.cyl(0.16, 0.1, (0, 0, 0.05), smat("hatnavy", (0.06, 0.08, 0.2), ST), seg=14)
HAT.box((0.2, 0.14, 0.03), (0, 0.13, 0.0), BLK and smat("hatbill", BLK, ST))
HAT.box((0.3, 0.02, 0.04), (0, 0.155, 0.07), smat("hatgold", (0.98, 0.78, 0.2), ST, gloss=True))
HAT = HAT.done()


# ---------------------------------------------------------------- vehicles
UBER = STR.Car("uber", "sedan", (0.04, 0.04, 0.05), roof=False)
_pm = bpy.data.materials.get("uber_paint")
if _pm and _pm.use_nodes:
    for _n in _pm.node_tree.nodes:
        if _n.type == "BSDF_PRINCIPLED":
            _n.inputs["Roughness"].default_value = 0.55
STR.wheel(UBER)
# open interior: drop the kit's tall seat blocks + the solid back bench, put in thin cushions, low backs, small headrests
WD.settle()
_W = UBER.W
_zc = None
for _o in list(UBER.root.children):
    d = _o.dimensions
    if _o.type == "MESH" and ((abs(d.x - _W * 0.32) < 0.02 and abs(d.y - 0.35) < 0.02 and abs(d.z - 0.5) < 0.02)
                              or (abs(d.x - _W * 0.84) < 0.02 and abs(d.y - 0.9) < 0.02 and abs(d.z - 0.35) < 0.02)):
        if abs(d.z - 0.35) < 0.02:
            _zc = _o.location.z - 0.05; _bench_y = _o.location.y
        else:
            _seat_y = _o.location.y + 0.45
        bpy.data.objects.remove(_o, do_unlink=True)
SEATM = smat("seatblk", (0.05, 0.05, 0.06), ST)
_int = STR.Batch("uber_interior")
for _sy, _side in ((_seat_y - 0.05, (-1, 1)), (_bench_y + 0.05, (-1, 1))):
    for _sx in _side:
        _x = _sx * _W * 0.22
        _int.box((_W * 0.3, 0.55, 0.05), (_x, _sy, _zc - 0.12), SEATM)                 # cushion, sunk into the tub
        _int.box((_W * 0.28, 0.07, 0.22), (_x, _sy - 0.33, _zc - 0.02), SEATM)           # low seatback
        _int.box((0.03, 0.03, 0.3), (_x, _sy - 0.33, _zc + 0.2), SEATM)                  # headrest post
        _int.box((0.22, 0.08, 0.14), (_x, _sy - 0.33, _zc + 0.4), SEATM)                 # small headrest
_INT = _int.done(); _INT.parent = UBER.root; _INT.location = (0, 0, 0)
LIGHT = STR.Batch("uberlight"); LIGHT.box((0.5, 0.25, 0.12), (0, 0, 0), STR.glow("uberglow", (0.98, 0.98, 1.0), 2.0)); LIGHT = LIGHT.done()
LIGHT.parent = UBER.root; LIGHT.location = (0.55, 1.6, 0.98)
TRUCK = STR.Car("movetruck", "truck", (0.92, 0.92, 0.9))
BUS = STR.Batch("bus")
BY = smat("busyel", (0.98, 0.72, 0.08), ST); BW = smat("buswin", (0.15, 0.2, 0.26), ST, gloss=True)
BUS.box((12.0, 2.6, 2.6), (0, 0, 1.75), BY); BUS.box((11.4, 2.64, 0.8), (-0.3, 0, 2.3), BW); BUS.box((0.1, 2.3, 1.1), (6.02, 0, 2.2), BW)
for x in (-3.8, 3.8):
    for s in (-1, 1):
        BUS.cyl(0.5, 0.3, (x, s * 1.25, 0.5), smat("tyre", BLK, ST), seg=12, rot=(math.pi / 2, 0, 0))
BUS = BUS.done()                                 # faces +x
TRAFFIC = [STR.Car(f"traf{k}", kind, col, tint=True) for k, (kind, col) in enumerate(
    [("suv", (0.55, 0.12, 0.12)), ("sedan", (0.25, 0.4, 0.6)), ("hybrid", (0.8, 0.8, 0.82)), ("sedan", (0.2, 0.5, 0.3)), ("suv", (0.3, 0.3, 0.32))])]

# props
SUIT = STR.Batch("suitcase"); SUIT.box((0.3, 0.17, 0.46), (0, 0, 0), smat("suitc", (0.85, 0.15, 0.2), ST)); SUIT.box((0.16, 0.04, 0.04), (0, 0, 0.25), BLK and smat("handle", BLK, ST))
SUIT = SUIT.done()
PHONE = STR.Batch("phone"); PHONE.box((0.08, 0.012, 0.16), (0, 0, 0), smat("phoneblk", BLK, ST)); PHONE.box((0.07, 0.013, 0.14), (0, -0.001, 0), STR.glow("phonescr", (0.45, 0.75, 1.0), 1.5))
PHONE = PHONE.done(); PHONE.scale = (2.4, 2.4, 2.4)
PSHARDS = []
for k in range(14):
    b_ = STR.Batch(f"ps{k}"); b_.box((0.03, 0.01, 0.04), (0, 0, 0), STR.glow("phonescr", (0.45, 0.75, 1.0), 1.5) if k % 2 else smat("phoneblk", BLK, ST))
    o = b_.done(); o.scale = (2.2, 2.2, 2.2); PSHARDS.append((o, Vector((_R.uniform(-1, 1), _R.uniform(-1, 1), _R.uniform(0.6, 1.6))).normalized() * _R.uniform(2.5, 4.5)))
SMOKE = []
for k in range(26):
    SMOKE.append(ico(f"smoke{k}", 0.5, (0, -3000, -500), STR.glow("smokem", (0.78, 0.78, 0.8), 0.9, alpha=0.4), None, 1))
CONF = []
for ci, col in enumerate([(0.95, 0.3, 0.6), (1.0, 0.8, 0.2), (0.2, 0.7, 1.0), (0.95, 0.95, 0.95), (0.3, 0.85, 0.4)]):
    m = smat(f"conf{ci}", col, ST)
    for j in range(18):
        cb_ = STR.Batch(f"conf{ci}_{j}"); cb_.box((0.16, 0.1, 0.012), (0, 0, 0), m); o = cb_.done(); o.visible_shadow = False
        CONF.append((o, [_R.uniform(0, 1) for _ in range(4)]))
RINGS = STR.honk_rings("pilot_honk", 3)

# ---------------------------------------------------------------- people
FX = ("smug", "hyped", "determined", "shocked", "sad", "scared", "stern")
brady = Goof("brady", 1.93, dict(jersey=NAVY, trim=RED, number=12, sleeves=True, shorts=(0.75, 0.76, 0.8), socks=WHT, shoes=WHT),
             dict(skin=(0.95, 0.78, 0.66), hair=(0.42, 0.3, 0.18), build=1.05), faces=FX)
bs = brady.s
for sx in (-1, 1):                               # eye black
    box("eyeblack", (0.078 * bs, 0.008 * bs, 0.026 * bs), (sx * 0.072 * bs, brady.fy + 0.006 * bs, 0.305 * bs), INK, brady.neck)
you = Goof("you", 1.78, dict(jersey=(0.45, 0.48, 0.52), sleeves=True, pants=(0.2, 0.25, 0.4), shoes=(0.85, 0.85, 0.85)),
           dict(skin=(0.72, 0.52, 0.38), hair=(0.08, 0.06, 0.05), build=1.0), faces=("hyped", "shocked", "scared", "sad", "smug"))
TSA = [Goof(f"tsa{k}", 1.8, dict(jersey=(0.75, 0.82, 0.92), sleeves=True, pants=(0.1, 0.12, 0.2), shoes=BLK),
            dict(skin=[(0.55, 0.37, 0.25), (0.9, 0.72, 0.6)][k], hair=(0.1, 0.07, 0.05), build=1.1), faces=("shocked", "scared")) for k in range(2)]
PED = Goof("ped", 1.75, dict(jersey=(0.7, 0.3, 0.25), sleeves=True, pants=(0.3, 0.3, 0.32), shoes=BLK), dict(skin=(0.85, 0.66, 0.52), hair=(0.5, 0.35, 0.2)),
           faces=("shocked", "scared"))


def reset(t):
    for p in [brady, you, PED] + TSA:
        p.root.location = (0, -3000, -500)
    for c in [UBER, TRUCK] + TRAFFIC:
        c.root.location = (0, -3000, -500)
    park(BUS, SUIT, PHONE, PILOT, HAT, ARCH, *BINS, *[o for o, _ in PSHARDS], *SMOKE, *[o for o, _ in CONF])
    for r in RINGS:
        r.location = (0, -3000, -500)
    PLANE.location = (PX0, PLANE_Y, 0); PLANE.rotation_euler = (0, 0, 0)
    STAIRS.location = (FAST, PLANE_Y - 2.4, 0)
    ARCH.location = (FAST, 857, 0)
    shatter(FRONT, t, 1e9, 0, 0, FRONT_F); shatter(BACK, t, 1e9, 0, 0, BACK_F)
    STR.set_signal("red")


def cam(pos, tgt, lens, amp=0.0, t=0.0):
    p, q = Vector(pos), Vector(tgt)
    if amp > 0:
        p += Vector((math.sin(t * 17.1), math.sin(t * 13.3 + 1.0), math.sin(t * 19.7 + 2.0))) * amp
        q += Vector((math.sin(t * 11.3 + 0.5), math.sin(t * 15.9 + 1.5), math.sin(t * 9.7 + 2.5))) * amp * 1.5
    look(tuple(p), tuple(q), lens)


def orbit(c, r, a_deg, h, lens):
    a = math.radians(a_deg)
    look(tuple(Vector(c) + Vector((r * math.cos(a), r * math.sin(a), h))), tuple(c), lens)


def car_at(x, y, face=0.0, dist=None):
    UBER.drive(x, y, face, dist)
    WD.settle()


def car_pt(local):
    """a point in the Uber's frame -> world"""
    WD.settle()
    return UBER.root.matrix_world @ Vector(local)


def drive_brady(t, ex="determined", **kw):
    STR.seat_driver(brady, UBER, t, face_ex=ex, **kw)
    brady._z = 1.0                                # seated: never snap the shoes to the street


def ride_you(t, ex="hyped", armR=None, elR=40, armL=(20, 10)):
    """you, in the back seat behind the passenger side"""
    p = car_pt((UBER.W * 0.22, -1.15, 0.53))
    you.set_face(ex)
    face = -math.degrees(UBER.root.rotation_euler.z)
    you.pose(p.x, p.y, face, z=p.z + 0.12 - you.base_h, legL=-85, legR=-85, knL=80, knR=80, armL=armL, armR=armR or (20, 10), elL=30, elR=elR)
    you._z = 1.0


def brady_stand_in_car(t, ex="hyped", armL=(10, 20), armR=(150, 10), elL=20, elR=10, lean=0, head=0):
    """standing up on the driver's seat (the car keeps going)"""
    p = car_pt((-UBER.W * 0.22, -0.2, 0.55))
    brady.set_face(ex)
    face = -math.degrees(UBER.root.rotation_euler.z)
    brady.pose(p.x, p.y, face, z=p.z, legL=0, legR=0, knL=5, knR=5, armL=armL, armR=armR, elL=elL, elR=elR, lean=lean, head=head)


def smoke(t, t0, t1, pts_fn):
    """tire smoke puffs spawned along the path between t0 and t1, each living 1.2s"""
    for k, o in enumerate(SMOKE):
        ts = t0 + (t1 - t0) * k / len(SMOKE)
        a = t - ts
        if a < 0 or a > 1.4 or ts > t1:
            o.location = (0, -3000, -500); continue
        p = pts_fn(ts) + Vector((0.4 * math.sin(k * 2.1), 0.3 * math.cos(k * 1.3), 0.3 + 0.8 * a))
        o.location = p; s = 0.5 + 1.6 * a; o.scale = (s, s, s * 0.8)


def confetti(t, t0, c):
    a0 = t - t0
    for i, (o, r) in enumerate(CONF):
        a = a0 - 0.4 * r[3]
        if a0 < 0 or a < 0:
            o.location = (0, -3000, -500); continue
        x = c[0] - 4 + 8 * r[0] + 0.3 * math.sin(a * 3 + i)
        y = c[1] - 4 + 8 * r[1] + 0.3 * math.cos(a * 2.5 + i)
        z = max(0.02, 6.5 + 2.5 * r[2] - 1.2 * a)
        o.location = (x, y, z); o.rotation_euler = (a * 5 + i, a * 3.7 + i * 0.5, i)


# ---------------------------------------------------------------- the pickup (city curb, south of the intersection)
PICK_Y = -62.0
CURB_X = 9.6


def s01_hook(t):
    reset(t)
    tp = B["pulls"]
    # the Uber rolls in and stops at the curb right as he pulls up
    u = clamp(t / tp)
    y = PICK_Y - 20.0 * (1 - ease(u)) ** 1.4 if t < tp else PICK_Y
    car_at(CURB_X - 0.2, y)
    drive_brady(t, "smug" if t >= B["eyeblack"] else "determined", head=-10 if t >= B["eyeblack"] else 0)
    # you on the sidewalk with your bag
    you.set_face("hyped" if t < tp else "shocked")
    you.pose(12.3, PICK_Y - 1.0, 200 if t < tp else 270, armL=(5, 12), armR=(8, 12), elL=10, elR=10)
    WD.settle()
    h = you.hand_world("L"); SUIT.location = (h.x, h.y, max(0.33, h.z - 0.3)); SUIT.rotation_euler = (0, 0, math.radians(-20))
    for k, c in enumerate(TRAFFIC[:3]):
        c.drive([MID, -MID, -FAST][k], PICK_Y - 70 + 12 * t if k == 0 else 30 - 11 * t - 25 * k, 0 if k == 0 else 180)
    if t < 2.5:                                  # what if Tom Brady was your Uber driver: the black convertible rolling up
        u2 = ease(t / 2.5)
        cam(vlerp((6.0, PICK_Y + 9, 3.2), (6.8, PICK_Y + 6, 2.0), u2), (CURB_X - 0.3, y + 1.0, 0.9), 26)
    elif t < tp:                                 # you just need a ride to the airport
        cam((14.6, PICK_Y + 3.5, 1.6), (12.0, PICK_Y - 1.5, 1.2), 26)
    elif t < B["eyeblack"]:                      # he pulls up...
        cam((13.6, PICK_Y + 4.0, 1.1), (CURB_X - 0.6, PICK_Y, 1.2), 30)
    else:                                        # ...wearing eye black (slow push to his face)
        u3 = ease(clamp((t - B["eyeblack"]) / (B["s02"] - B["eyeblack"])))
        WD.settle(); hd = brady.neck.matrix_world.translation + Vector((0, 0, 0.25 * bs))
        cam(vlerp(hd + Vector((2.4, 1.6, 0.2)), hd + Vector((1.1, 0.7, 0.05)), u3), tuple(hd), 32)


# ---------------------------------------------------------------- s02: the snap, the 60-yard bag
CX = CURB_X - 0.2
CENTER = Vector((CX, PICK_Y - 3.1, 0))           # you, bent over the bag behind the trunk, facing the car like a center
QB = Vector((CX, PICK_Y - 4.25, 0))              # Brady under center, behind you
LAND_T = B["truck"] + 0.1
TRUCK_V = 9.0
LAND_P = Vector((MID, PICK_Y + 58.0, 1.4))       # where the truck bed is at LAND_T
BT_A, BT_B, BT_K = B["launch"] - 0.1, B["launch"] + 1.0, 0.25   # bullet time window (real) and its speed
T_HIKE = 0.3                                      # bag in the air between his legs
THROW_DUR = 0.25                                  # arm motion, animation clock
REL_U = 0.56                                      # bag leaves the hand this far into the throw


def truck_y(t):
    return LAND_P.y + 1.55 + TRUCK_V * (t - LAND_T)


def throw_slow(t):
    """bullet time: the animation clock runs at BT_K through the throw"""
    if t < BT_A:
        return t
    if t < BT_B:
        return BT_A + (t - BT_A) * BT_K
    return BT_A + (BT_B - BT_A) * BT_K + (t - BT_B)


def real_from_anim(ta):
    if ta < BT_A:
        return ta
    if ta < BT_A + (BT_B - BT_A) * BT_K:
        return BT_A + (ta - BT_A) / BT_K
    return BT_B + (ta - (BT_A + (BT_B - BT_A) * BT_K))


T_REL = real_from_anim(B["launch"] + REL_U * THROW_DUR)


def center_pose(ex="hyped"):
    """bent over the bag, feet wide, arms straight down between the legs"""
    you.set_face(ex)
    you.pose(CENTER.x, CENTER.y, 0, lean=72, crouch=0.08, knL=30, knR=30, legL=18, legR=18, armL=(72, 4), armR=(72, 4), elL=4, elR=4, head=-40)
    you.limbs["L"]["hp"].rotation_euler[1] += math.radians(16)
    you.limbs["R"]["hp"].rotation_euler[1] -= math.radians(16)


def qb_stance():
    brady.set_face("determined")
    brady.pose(QB.x, QB.y, 0, lean=14, crouch=0.05, knL=22, knR=22, legL=10, legR=10, armL=(48, 6), armR=(48, 6), elL=28, elR=28, head=-10)
    brady.limbs["L"]["hp"].rotation_euler[1] += math.radians(10)
    brady.limbs["R"]["hp"].rotation_euler[1] -= math.radians(10)


def bag_between_hands(g, z_off=0.0):
    WD.settle()
    h = (g.hand_world("L") + g.hand_world("R")) / 2
    return h + Vector((0, 0, z_off))


def throw_pose(u):
    """the keyed throw (u 0..1 on the throw clock)"""
    K = [  # u, armR, elR, armL, elL, lean, legL, legR, knL, knR, twist
        (0.00, (52, 14), 78, (52, 14), 78, 6, 0, 0, 8, 8, 0),
        (0.18, (-40, 130), 70, (85, 10), 15, -8, -22, 12, 10, 14, -32),
        (0.42, (-40, 130), 70, (85, 10), 15, -8, -22, 12, 10, 14, -36),
        (0.60, (120, 10), 20, (40, 35), 30, 12, -18, -4, 14, 22, 6),
        (1.00, (40, -30), 10, (10, 40), 20, 26, 20, -14, 12, 30, 32),
    ]
    for i in range(len(K) - 1):
        if K[i][0] <= u <= K[i + 1][0]:
            k0, k1 = K[i], K[i + 1]; break
    else:
        k0 = k1 = K[-1]
    f = ease((u - k0[0]) / max(1e-6, k1[0] - k0[0])) if k1 is not k0 else 1.0
    L_ = lambda i: lerp(k0[i], k1[i], f)
    L2 = lambda i: (lerp(k0[i][0], k1[i][0], f), lerp(k0[i][1], k1[i][1], f))
    brady.pose(QB.x, QB.y - 2.6, 0, armR=L2(1), elR=L_(2), armL=L2(3), elL=L_(4), lean=L_(5), legL=L_(6), legR=L_(7), knL=L_(8), knR=L_(9))
    brady.torso.rotation_euler.z = math.radians(L_(10))


def s02_bag(t):
    reset(t)
    car_at(CX, PICK_Y)
    ts, tl = B["snap"], B["launch"]
    tt = throw_slow(t)
    TRUCK.drive(MID, truck_y(t), 0)
    TRAFFIC[0].drive(FAST, PICK_Y - 30 + 11 * t, 0)
    football = (math.radians(90), 0, 0)          # carry-on lying long-ways, like a football
    # ---- you: walk the bag round to the back, set up over it like a center, snap it
    if t < B["trunk"] + 0.4:
        u = ease(clamp((t - B["s02"]) / 1.3))
        you.set_face("hyped")
        kw = run_cycle(t, 7, 18) if u < 1 else {}
        you.pose(lerp(12.3, CENTER.x, u), lerp(PICK_Y - 1.0, CENTER.y, u), lerp(220, 0, u), armL=(5, 12), armR=(8, 12), elL=10, elR=10, **kw)
        WD.settle(); h = you.hand_world("L"); SUIT.location = (h.x, h.y, max(0.25, h.z - 0.24)); SUIT.rotation_euler = (0, 0, 0)
    elif t < ts + T_HIKE + 0.6:
        center_pose("hyped" if t < ts else "shocked")
    else:                                        # he stands up and turns round to watch it go
        u = ease(clamp((t - (ts + T_HIKE + 0.6)) / 0.5))
        you.set_face("shocked")
        you.pose(CENTER.x + 0.5 * u, CENTER.y, lerp(0, 160, u), lean=lerp(72, 0, u), armL=(30 * u, 40 * u), armR=(30 * u, 40 * u), elL=30, elR=30)
    # ---- Brady
    if t < ts + T_HIKE:
        qb_stance()
    elif tt < tl:                                # drop back three steps, bag tucked at the chest
        u = ease(clamp((tt - (ts + T_HIKE)) / (tl - (ts + T_HIKE))))
        brady.set_face("determined")
        kw = run_cycle(tt, 11, 22 * (1 - u * 0.6))
        brady.pose(QB.x, QB.y - 2.6 * u, 0, lean=6, armL=(52, 14), armR=(52, 14), elL=78, elR=78, **kw)
    else:                                        # the throw: tuck -> cock it back by his ear -> whip -> follow through
        brady.set_face("hyped")
        throw_pose(clamp((tt - tl) / THROW_DUR))
    # ---- the bag: under you -> snapped back between your legs -> his chest -> his throwing hand -> 60 yards -> truck bed
    if B["trunk"] + 0.4 <= t < ts:
        p = bag_between_hands(you, -0.2); SUIT.location = p; SUIT.rotation_euler = football
    elif ts <= t < ts + T_HIKE:
        u = (t - ts) / T_HIKE
        WD.settle(); a_ = bag_between_hands(you, -0.2); b_ = bag_between_hands(brady)
        SUIT.location = a_.lerp(b_, u) + Vector((0, 0, 0.25 * math.sin(math.pi * u))); SUIT.rotation_euler = (math.radians(90) + 6 * u, 0, 0)
    elif t >= ts + T_HIKE and tt < tl:
        SUIT.location = bag_between_hands(brady, 0.02); SUIT.rotation_euler = football
    elif tt >= tl and t < T_REL:
        WD.settle()
        u = clamp((tt - tl) / THROW_DUR)
        hr = brady.hand_world("R") + Vector((0, 0.02, 0.06))
        if u < 0.18:                             # the bag moves from the two-handed tuck into his throwing hand
            hc = (brady.hand_world("L") + brady.hand_world("R")) / 2
            hr = hc.lerp(hr, ease(u / 0.18))
        SUIT.location = hr; SUIT.rotation_euler = football
    elif t >= T_REL:
        throw_pose(REL_U); WD.settle(); P0 = brady.hand_world("R") + Vector((0, 0.02, 0.06))   # exactly where it left his hand
        throw_pose(clamp((tt - tl) / THROW_DUR)); WD.settle()
        if t < LAND_T:
            u = (t - T_REL) / (LAND_T - T_REL)
            SUIT.location = P0.lerp(LAND_P, u) + Vector((0, 0, 15.0 * math.sin(math.pi * u)))
            SUIT.rotation_euler = Euler((math.radians(90), (t - T_REL) * 22.0, 0), "XYZ")
        else:
            WD.settle()
            SUIT.location = TRUCK.root.matrix_world @ Vector((0, -1.55, 1.3)); SUIT.rotation_euler = (math.radians(90), 0, 0.3)
    # ---- cameras
    if t < ts:                                   # walking the bag round, lining up over it
        cam((CX + 4.2, PICK_Y - 6.0, 1.3), (CX, PICK_Y - 3.6, 0.8), 26)
    elif t < BT_A:                               # takes the snap, drops back
        cam((CX + 5.6, PICK_Y - 5.6, 1.4), (CX, PICK_Y - 5.0, 1.0), 24)
    elif t < BT_B:                               # BULLET TIME: orbit the throw
        u = (t - BT_A) / (BT_B - BT_A)
        orbit((QB.x, QB.y - 2.6, 1.5), 3.6, lerp(-40, 80, ease(u)), 0.25, 30)
    elif t < LAND_T - 0.4:                       # chase the bag down the street
        p = SUIT.location
        cam((p.x + 1.6, p.y - 3.6, p.z + 0.7), tuple(p), 30)
    else:                                        # into the back of a moving truck
        WD.settle(); tp_ = TRUCK.root.location
        cam((tp_.x + 5.5, tp_.y - 5.5, 3.6), (tp_.x, tp_.y - 1.2, 1.2), 24, amp=0.05 if t < LAND_T + 0.3 else 0.0, t=t)


# ---------------------------------------------------------------- s03: audibles, the red light, the bus juke
VD = 13.0                                         # cruising speed through town
T_STOPLINE = B["red"] + 0.6                       # blows the stop line right on "...the red light!"
T_JUKE = B["juke"] + 0.25                         # mid-spin, bus nose inches away
_A0 = T_STOPLINE - ((STR.STOP - PICK_Y) / VD + 0.75)


def drive_y(t):
    a = max(0.0, t - _A0)
    if a < 1.5:
        return PICK_Y + 0.5 * VD / 1.5 * a * a
    return PICK_Y + VD * (a - 0.75)


BUS_Y = drive_y(T_JUKE)


def juke_path(t):
    """straight down the lane, then a full 360 spin move right in front of the bus"""
    y = drive_y(t)
    u = clamp((t - (T_JUKE - 0.55)) / 1.1)
    return FAST + 0.7 * math.sin(math.pi * u), y, 360.0 * ease(u)


def bus_x(t):
    return (FAST - 1.35 - 6.0) + (9.0 * (t - T_JUKE) if t > T_JUKE else 7.0 * (t - T_JUKE))


def s03_drive(t):
    reset(t)
    STR.set_signal("red")
    x, y, yaw = juke_path(t)
    if t < T_JUKE - 0.6:
        x = lerp(CURB_X - 0.2, FAST, ease(clamp((t - B["s03"]) / 2.0)))
    car_at(x, y, yaw)
    BUS.location = (bus_x(t), BUS_Y, 0); BUS.rotation_euler = (0, 0, 0)
    for k, c in enumerate(TRAFFIC[2:]):
        c.drive(-[FAST, MID, SLOW][k], -12 - 6 * k + 0.0 * t, 180)        # stopped southbound at the light
    PED.set_face("scared" if t > B["red"] - 0.3 else "shocked")
    PED.pose(-10.5, 6.5, 90, armL=(20, 140) if t > B["red"] else (5, 10), armR=(20, 140) if t > B["red"] else (5, 10), elL=10, elR=10)
    you.set_face("scared" if t > B["red"] else "shocked")
    ride_you(t, you.faces and ("scared" if t > B["red"] else "shocked"), armR=(130, 20), armL=(130, 20), elR=10)
    if B["omaha"] - 0.2 <= t < B["red"] - 0.6:   # stands up in the seat: OMAHA! OMAHA!
        pump = math.sin((t - B["omaha"]) * 9)
        brady_stand_in_car(t, "hyped", armR=(150 + 15 * pump, 10), armL=(60, 30), elR=10, elL=60)
    else:
        drive_brady(t, "hyped" if t < B["juke"] else "smug")
    smoke(t, T_JUKE - 0.55, T_JUKE + 0.55, lambda ts: Vector(juke_path(ts)[:2] + (0.0,)))
    if t < B["audibles"]:                        # pulls off from the curb
        cam((CURB_X + 2.5, y - 7.0, 1.4), (x, y + 2.0, 1.0), 24)
    elif t < B["omaha"] - 0.2:                   # front-on, coming at us
        cam((FAST + 1.2, y + 6.5, 1.3), (x, y, 1.1), 30)
    elif t < B["red"] - 0.6:                     # OMAHA: tracking alongside, low
        cam((x + 4.2, y + 2.6, 1.3), (x, y + 0.2, 1.7), 26, amp=0.03, t=t)
    elif t < T_JUKE - 0.6:                       # the red light: from the far corner, light overhead, he blows through it
        cam((8.5, -2.0, 1.2), (x, y, 2.6), 22)
    elif t < T_JUKE + 0.65:                      # BULLET TIME orbit through the spin with the bus inches away
        u = (t - (T_JUKE - 0.6)) / 1.25
        orbit((x - 1.0, y, 1.0), 9.5, lerp(70, -35, ease(u)), 2.2, 22)
    else:                                        # pulls away, bus driver losing it
        cam((x + 6.5, y - 8.0, 2.0), (x, y + 2.0, 1.0), 24)


# ---------------------------------------------------------------- s04: one stop? phone spiked
HWY_V = 24.0


def hwy_y(t):
    return 220.0 + HWY_V * (t - B["s04"])


def s04_stop(t):
    reset(t)
    STR.set_signal("green")
    y = hwy_y(t)
    car_at(FAST, y, 0)
    TRAFFIC[1].drive(MID, y + 14 - 4 * (t - B["s04"]), 0); TRAFFIC[1].root.location.y = y + 18 - 5 * (t - B["s04"])
    tg, tsp = B["spikes"] - 0.15, B["dash"] - 0.05
    DASH_L = Vector((-0.12, 0.88, 0.95))          # dashboard, in the car's frame (in front of the wheel, passenger side of it)
    t_grab = tg + 0.3
    if t < tg:                                   # you hold your phone up between the seats
        r = ease(clamp((t - (B["s04"] + 0.3)) / 0.5))       # you lean in and hold the phone out between the seats
        ride_you(t, "hyped", armR=(lerp(20, 96, r), lerp(10, -24, r)), elR=lerp(40, 10, r), armL=(20, 10))
        drive_brady(t, "determined")
        WD.settle(); h = you.hand_world("R")
        wig = 0.03 * math.sin(t * 9) * r
        PHONE.location = h + Vector((0.0, 0.08, 0.1 + wig)); PHONE.rotation_euler = (0, 0, math.pi / 2); PHONE.scale = (2.0, 2.0, 2.0)
    else:
        ride_you(t, "shocked" if t < tsp else "scared", armR=(96, -24) if t < t_grab else (40, 40), elR=10, armL=(20, 10) if t < tsp else (40, 40))
        if t < t_grab:                           # reaches back and snatches it
            u = ease((t - tg) / (t_grab - tg))
            drive_brady(t, "stern", armR=(lerp(60, 95, u), lerp(10, -35, u)), elR=lerp(40, 10, u))
            WD.settle()
            hb, hy = brady.hand_world("R"), you.hand_world("R")
            PHONE.location = hy.lerp(hb, ease(clamp((u - 0.6) / 0.4))) + Vector((0.0, 0.08, 0.1)); PHONE.rotation_euler = (0, 0, math.pi / 2); PHONE.scale = (2.0, 2.0, 2.0)
        elif t < tsp:                            # winds it up over his head... and SPIKES it
            u = (t - t_grab) / (tsp - t_grab)
            if u < 0.6:
                k = ease(u / 0.6); fwd, el = lerp(95, 165, k), lerp(10, 25, k)
            else:
                k = ((u - 0.6) / 0.4) ** 2; fwd, el = lerp(165, 55, k), lerp(25, 5, k)
            drive_brady(t, "hyped", armR=(fwd, 12), elR=el)
            WD.settle(); h = brady.hand_world("R")
            PHONE.location = h + Vector((0, 0.04, 0.05)); PHONE.rotation_euler = Euler((math.radians(fwd - 90), 0, 0), "XYZ")
        else:                                    # stuck in the dash, cracked, smoking a little
            drive_brady(t, "smug", armR=(55, 12), elR=5) if t < tsp + 0.5 else drive_brady(t, "smug")
            PHONE.location = car_pt(tuple(DASH_L + Vector((0, 0, -0.04))))
            PHONE.rotation_euler = Euler((math.radians(-35), math.radians(12), UBER.root.rotation_euler.z), "XYZ")
            PHONE.scale = (2.0, 2.0, 2.0 * 0.75)
    a = t - tsp
    for o, v in PSHARDS:                         # shards burst out of the dash and ride along with the car
        if a < 0 or a > 1.3:
            o.location = (0, -3000, -500); continue
        lp = DASH_L + Vector((v.x * 0.5, v.y * 0.35 - 1.4 * a, 0)) * a + Vector((0, 0, v.z * a - 4.9 * a * a))
        lp.z = max(0.95 if abs(lp.x) < 0.95 and lp.y > -2.3 else 0.05, lp.z)
        o.location = car_pt(tuple(lp)); o.rotation_euler = (a * 14, a * 9, 0)
    if t < tg:                                   # you ask (from beside the back seat)
        cam(tuple(car_pt((2.9, -1.6, 2.1))), tuple(car_pt((-0.15, -0.35, 1.25))), 26)
    elif t < tsp + 0.9:                          # he spikes it (close, slightly above, shaking at impact)
        sh = 0.06 * max(0.0, 1 - abs(t - tsp) / 0.4)
        cam(tuple(car_pt((1.5, 0.05, 2.1))), tuple(car_pt((-0.3, 0.45, 1.2))), 24, amp=sh + 0.005, t=t)
    elif t < B["drill"]:                         # NO STOPS: his face, front-on through the windshield
        cam(tuple(car_pt((-0.4, 4.2, 1.5))), tuple(car_pt((-0.42, -0.2, 1.4))), 34, amp=0.01, t=t)
    else:                                        # two minute drill: wide, he floors it down the highway
        u = ease(clamp((t - B["drill"]) / 0.9))
        cam(tuple(car_pt((lerp(3.0, 5.0, u), lerp(-3.0, -12.0, u), lerp(1.0, 2.6, u)))), tuple(car_pt((0, 6.0, 0.8))), 22)


# ---------------------------------------------------------------- s05: through the terminal, through security, the runway
V_AP = 26.0
T_FRONT = B["straight"] + 0.3                     # hits the front glass


def ap_y(t):
    return TY0 - 2.3 + V_AP * (t - T_FRONT)


def ap_slow(t):
    """a beat of bullet time as he goes through the glass"""
    a, b = T_FRONT - 0.05, T_FRONT + 0.75
    if t < a:
        return t
    if t < b:
        return a + (t - a) * 0.3
    return a + (b - a) * 0.3 + (t - b)


def s05_airport(t):
    reset(t)
    tt = ap_slow(t)
    y = ap_y(tt)
    T_BACK = T_FRONT + (TY1 - TY0) / V_AP
    t_back_real = None
    x = FAST
    yaw = 0.0
    if y > TY1 + 6:                              # out on the tarmac he throws it into a slide
        a = (y - (TY1 + 6)) / V_AP
        yaw = -30.0 * math.sin(min(1.0, a / 1.2) * math.pi / 2)
        x = FAST + 2.0 * math.sin(min(1.0, a / 1.2) * math.pi / 2)
    car_at(x, y, yaw)
    drive_brady(tt, "hyped" if tt < B["runway"] else "hyped")
    ride_you(tt, "scared", armR=(140, 30), armL=(140, 30), elR=10)
    shatter(FRONT, tt, T_FRONT, FAST, V_AP, FRONT_F)
    shatter(BACK, tt, T_BACK, FAST, V_AP, BACK_F)
    # security: the arch gets launched, bins fly, two agents dive
    t_arch = T_FRONT + (857 - TY0 + 2.3 - 2.3) / V_AP
    a = tt - t_arch
    if a > 0:
        ARCH.location = (FAST + 0.6 * a, 857 + 14 * a, max(0.0, 1.5 + 6 * a - 4.9 * a * a) if a < 1.5 else 0)
        ARCH.rotation_euler = (min(a, 1.4) * 5, min(a, 1.4) * 2, 0)
    for k, o in enumerate(BINS):
        a2 = tt - (t_arch + 0.05)
        base = Vector((5.4, 853.5 + 1.4 * k, 0.9))
        if a2 < 0:
            o.location = base
        else:
            o.location = base + Vector((2 + k * 0.6, 4 + k, 0)) * a2 + Vector((0, 0, max(-0.9, 5 * a2 - 4.9 * a2 * a2)))
            o.rotation_euler = (a2 * (3 + k), a2 * 2, a2)
    for k, g in enumerate(TSA):
        a3 = tt - (t_arch - 0.25)
        u = clamp(a3 / 0.4)
        sx = (-1, 1)[k]
        g.set_face("scared" if a3 > 0 else "shocked")
        g.pose(FAST + sx * lerp(1.6, 4.2, ease(u)), 858.5 + k * 1.5, 90 * -sx, z=0.6 * math.sin(math.pi * u),
               lean=lerp(0, -70, u), armL=(lerp(10, 170, u), 20), armR=(lerp(10, 170, u), 20), elL=10, elR=10)
    if tt < T_FRONT - 0.05 and t < B["straight"]:    # doesn't use the drop-off lane: blows past it
        cam((FAST + 2.6, y - 8.0, 1.7), (FAST + 1.2, y + 20.0, 2.2), 22)
    elif t < T_FRONT - 0.05:                     # into the glass, front-on from inside the terminal
        cam((FAST + 2.0, TY0 + 9.0, 1.3), (FAST, TY0 - 4.0, 1.3), 22)
    elif t < T_FRONT + 0.75:                     # BULLET TIME: orbit through the glass
        u = (t - (T_FRONT - 0.05)) / 0.8
        orbit((FAST, y + 0.5, 1.1), 6.5, lerp(40, 150, ease(u)), 1.4, 22)
    elif y < 860:                                # through security
        cam((FAST + 6.5, 862.0, 2.0), (FAST, y + 1.0, 1.2), 22)
    elif t < B["runway"] - 0.1:                  # out the back glass
        cam((FAST - 3.0, TY1 + 14.0, 1.0), (FAST, TY1 - 2.0, 1.5), 20)
    else:                                        # on the runway, baby: low, wide, plane in frame, he's sliding
        cam((FAST - 14.0, TY1 + 30.0, 1.2), (x, y, 1.0), 24)
    smoke(tt, TY1 + 6 / V_AP * 1 + T_BACK, T_BACK + 2.5, lambda ts: Vector((x, ap_y(ts), 0)))


# ---------------------------------------------------------------- s06: one second left, touchdown, the goose pilot
STOP_Y = PLANE_Y - 11.0
PILOT_P = Vector((PX0 + 15.6, PLANE_Y - 1.45, 3.35))  # inside, by the cockpit side window (-y side)


def ease_out_back_(u):
    c = 1.7
    return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2


def s06_goose(t):
    reset(t)
    tl, td, tc, tg, t1 = B["left"], B["td"], B["cockpit"], B["goose"], B["onestar"]
    # the car slides in and stops at the stairs
    u = ease(clamp((t - B["s06"]) / 1.4))
    car_at(lerp(FAST + 1.0, FAST + 3.2, u), lerp(STOP_Y - 12.0, STOP_Y, u), lerp(-28, -88, u))
    # plane: parked until 'rings', then rolls and lifts off
    a = t - B["rings"]
    if a > 0:                                     # cut: the plane is already rolling down the runway behind him, lifting off
        PLANE.location = (-70.0 + 34.0 * a, 1010.0, 0.0 if a < 0.8 else 2.2 * (a - 0.8) ** 1.6)
        PLANE.rotation_euler = (0, -math.radians(9) * clamp((a - 0.8) / 0.6), 0)
    WD.settle()
    # you: out of the car and up the stairs
    if t < tl:
        ride_you(t, "scared", armR=(140, 30), armL=(140, 30), elR=10)
    else:
        u2 = clamp((t - tl) / 1.6)
        you.set_face("hyped")
        kw = run_cycle(t, 12, 30)
        sy = lerp(STOP_Y + 1.0, PLANE_Y - 2.6, u2)
        sz = 0.0 if sy < PLANE_Y - 7.4 else min(3.0, (sy - (PLANE_Y - 7.4)) / 4.8 * 3.0)
        if u2 >= 1:
            park(*[])
            you.root.location = (0, -3000, -500)
        else:
            you.pose(FAST, sy, 0, z=sz, lean=15, armL=(40, 10), armR=(-30, 10), elL=40, elR=40, **kw)
    # Brady: touchdown signal, then waits for his rating, then the rings
    if t < td - 0.1:
        drive_brady(t, "determined")
    elif t < tg:
        brady_stand_in_car(t, "hyped", armL=(-10, 140), armR=(-10, 140), elL=0, elR=0)
    elif t < B["rings"]:
        brady_stand_in_car(t, "hyped" if t < t1 else "shocked", armL=(10, 20), armR=(10, 20), elL=10, elR=10)
    else:                                        # seven rings... one star: on his knees on the tarmac
        p = Vector((FAST + 3.6, STOP_Y + 4.2, 0))
        brady.set_face("sad")
        brady.pose(p.x, p.y, 0, knL=90, knR=90, legL=0, legR=0, lean=25, armL=(10, 10), armR=(10, 10), elL=5, elR=5, crouch=0.42, head=20)
    confetti(t, td, (FAST, STOP_Y + 2.0))
    # the pilot: sits upright in the cockpit, pops his head out of the side window
    PS = 1.5
    base = Vector(PLANE.location) + Vector((15.6, -1.95 + 0.45 * PS, 4.65 - 1.15 * PS))
    if t >= tc + 0.6:
        pop = ease_out_back_(clamp((t - (tc + 0.6)) / 0.35))
        honk = tg <= t < tg + 0.5 or t1 <= t < t1 + 0.6
        look_ = 14 * math.sin((t - tc) * 2.2) if t < tg else 0.0
        PILOT.location = base + Vector((0, 0, -0.7 * (1 - pop)))
        PILOT.rotation_euler = (math.radians(-10 if honk else 0), 0, math.radians(180 + look_))
        PILOT.scale = (PS, PS, PS * (1.12 if honk else 1.0))
        WD.settle()
        HAT.location = PILOT.matrix_world @ Vector((0, 0.42, 1.26)); HAT.rotation_euler = PILOT.rotation_euler; HAT.scale = (PS * 1.05,) * 3
        if honk:
            STR.honk(RINGS, t, tg if t < tg + 0.5 else t1, PILOT.matrix_world @ Vector((0, 0.66, 1.15)), (0, -1, 0.15))
    pp = base + Vector((0, -0.45 * PS, 1.15 * PS))  # his head
    # cameras
    if t < tl:                                   # one second left: he slides in sideways
        WD.settle(); cp = UBER.root.location
        cam((cp.x - 6.5, cp.y - 7.5, 1.2), (cp.x, cp.y + 1.0, 1.0), 22)
    elif t < td - 0.1:                           # you sprint for the stairs
        cam((FAST - 5.5, STOP_Y - 3.0, 1.6), (FAST, PLANE_Y - 5.0, 2.2), 22)
    elif t < tc:                                 # TOUCHDOWN: low hero angle, confetti
        WD.settle(); hd = brady.neck.matrix_world.translation
        fw = (brady.root.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
        cam(tuple(hd + fw * 3.6 + Vector((0.0, -1.2, -1.0))), (hd.x, hd.y, hd.z + 0.3), 22)
    elif t < tg - 0.3:                           # then you look in the cockpit: slow crane up the nose
        u = ease(clamp((t - tc) / (tg - 0.3 - tc)))
        cam(vlerp(pp + Vector((4.5, -11.0, -2.0)), pp + Vector((1.5, -4.6, 0.2)), u), tuple(pp + Vector((0, 0, lerp(-0.8, 0.6, u)))), lerp(24, 34, u))
    elif t < t1 - 0.2:                           # the pilot is the goose ref: snap zoom
        u = ease(clamp((t - (tg - 0.3)) / 0.25))
        hp = Vector(HAT.location) - Vector((0, 0, 0.3))
        cam(tuple(hp + Vector((2.0, -2.4, 0.25))), tuple(hp), lerp(28, 40, u), amp=0.01, t=t)
    elif t < B["rings"]:                         # one fucking star: Brady's face
        WD.settle(); hd = brady.neck.matrix_world.translation + Vector((0, 0, 0.25 * bs))
        fw = (brady.root.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
        cam(tuple(hd + fw * 2.3 + Vector((0.5, -0.4, 0.15))), tuple(hd), 34)
    else:                                        # seven rings. one star. (he watches it take off without him)
        cam((FAST + 4.6, STOP_Y + 1.6, 1.3), (FAST - 6.0, 1010.0, 7.0), 24)


SHOTS = [
    ("s01_hook", 0.0, B["s02"], s01_hook, False),
    ("s02_bag", B["s02"], B["s03"], s02_bag, False),
    ("s03_drive", B["s03"], B["s04"], s03_drive, False),
    ("s04_stop", B["s04"], B["s05"], s04_stop, False),
    ("s05_airport", B["s05"], B["s06"], s05_airport, False),
    ("s06_goose", B["s06"], DUR, s06_goose, False),
]

if __name__ == "__main__":
    run(SHOTS, DUR)
