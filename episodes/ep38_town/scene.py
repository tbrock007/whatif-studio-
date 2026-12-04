"""Ep38: In this town everyone is a 320 lb lineman except me. Blocky game-avatar look (kit/r6.py + kit/rlook.py, EEVEE).
Made-up people, no logos.  python3 scene.py multi|times|plan ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="street")
from world import *
import world as WD
import street as STR
from brand import smat, ico
from mathutils import Matrix, Euler, Vector
from r6 import R6, rbox
from r6b import R6B
from rlook import rbx_look, set_sky
from town import build_town, ROAD_W, LOT, gable
import random as _rnd
TAU = 2 * math.pi

TM = json.load(open(os.path.join(HERE, "timing.json")))
DUR = TM[-1]["end"] + 0.6
B = json.load(open(os.path.join(HERE, "beats.json")))
WD.CAM.data.clip_end = 3000
WD.ball.hide_render = True
for _c in WD.ball.children_recursive:
    _c.hide_render = True
WD.ball.location = (0, -3000, -500)
_R = _rnd.Random(38)


def V(x, y, z=0.0):
    return Vector((x, y, z))


from rbxenv import tmat
STEX = dict(hwall=("plaster", 1.0), asph=("asphalt", 2.0), hgrass=("grass", 1.6), hwalk=("concrete", 1.6), cwall=("plaster", 1.0),
            cwood=("wood", 1.2), carpet=("carpet", 0.6), cfloor=("wood", 1.4), cceil=("plaster", 1.0), swall=("plaster", 1.0),
            stile=("tile", 1.0), glot=("asphalt", 2.0), counter=("wood", 0.8), lwall=("plaster", 1.0), lfloor=("wood", 1.3),
            rug=("carpet", 0.5), couch=("carpet", 0.4), bwall=("plaster", 1.0), bfloor=("carpet", 0.8), bgrass=("grass", 1.6),
            island=("concrete", 1.0), shelf=("plastic", 1.0))


def M(n, c):
    if n in STEX:
        k, sc = STEX[n]
        return tmat(k, c, sc)
    return smat(n + str(c), c, "slab")


def fwd(face):
    return V(math.sin(math.radians(face)), math.cos(math.radians(face)), 0)


def cam(pos, tgt, lens, amp=0.0, t=0.0):
    p, q = Vector(pos), Vector(tgt)
    if amp > 0:
        p += Vector((math.sin(t * 7.1), math.sin(t * 5.3 + 1.0), math.sin(t * 6.7 + 2.0))) * amp
        q += Vector((math.sin(t * 4.3 + 0.5), math.sin(t * 5.9 + 1.5), math.sin(t * 3.7 + 2.5))) * amp * 1.2
    look(tuple(p), tuple(q), lens)


def shake(t, t0, amp=0.12, dur=0.35):
    a = t - t0
    if 0 <= a < dur:
        k = (1 - a / dur) * amp
        return V(math.sin(a * 90) * k, math.sin(a * 77 + 1) * k, math.sin(a * 83 + 2) * k * 0.6)
    return V(0, 0, 0)


# ================================================================ sets
# town street (s01, s03, s05, s08 exterior)
HOUSES = build_town(night=False, rows=8, seed=5)
XL = -(ROAD_W / 2 + 1.1)                     # left sidewalk centre line
LAWN_L = -(ROAD_W / 2 + 2.2 + 3.0)           # left lawn centre (between sidewalk and house fronts)
HOUSE_FRONT_L = -(ROAD_W / 2 + 2.2 + 6)      # x of the left house front walls (+ porch sticks out ~2 m)
WIN_GLOW = [o for o in bpy.data.materials if o.name.startswith("winglow")]

# --- hospital + parking lot at x=300
HX, HY = 300.0, 0.0
HB = STR.Batch("hosp")
WALLH = M("hwall", (0.92, 0.93, 0.95)); BLUEG = M("hglass", (0.25, 0.45, 0.65)); ASPH = M("asph", (0.16, 0.16, 0.18))
LINE = M("pline", (0.95, 0.95, 0.95)); GRASS = M("hgrass", (0.3, 0.55, 0.2)); REDM = M("hred", (0.85, 0.12, 0.12))
HB.box((200, 200, 0.2), (HX, HY, -0.12), GRASS)
HB.box((40, 30, 0.1), (HX, HY - 8, -0.03), ASPH)
HB.box((30, 14, 14), (HX, HY + 14, 7), WALLH)                         # building, front face at y = HY+7
for i in range(5):
    for j in range(3):
        if j == 0 and i == 2:
            continue
        HB.box((3.0, 0.2, 2.2), (HX - 11 + i * 5.5, HY + 6.95, 2.4 + j * 3.8), BLUEG)
HB.box((5, 0.3, 3.2), (HX, HY + 6.9, 1.6), M("hdoor", (0.55, 0.75, 0.85)))           # sliding doors
HB.box((0.15, 0.35, 3.2), (HX, HY + 6.85, 1.6), M("hdf", (0.75, 0.76, 0.78)))
HB.box((7, 3, 0.3), (HX, HY + 5.6, 3.6), WALLH)                                         # canopy
HB.box((1.6, 0.3, 0.5), (HX, HY + 6.8, 12.0), REDM); HB.box((0.5, 0.3, 1.6), (HX, HY + 6.8, 12.0), REDM)       # cross
HB.box((20, 4, 0.16), (HX, HY + 4.5, 0.02), M("hwalk", (0.7, 0.7, 0.72)))
for i in range(8):
    HB.box((0.15, 5, 0.02), (HX - 14 + i * 4, HY - 7, 0.03), LINE)
HOSP = HB.done()
sign_txt = STR.sign_text("HOSPITAL", 1.2, (0.15, 0.3, 0.7), (HX, HY + 6.75, 9.6))


def blocky_car(name, col):
    r = empty(name)
    body = M(name + "p", col); dk = M("cglass", (0.15, 0.2, 0.28)); tire = M("tire", (0.08, 0.08, 0.09))
    rbox(name + "_b", (2.0, 4.4, 0.9), (0, 0, 0.75), body, r, bev=0.12)
    rbox(name + "_c", (1.8, 2.3, 0.75), (0, -0.25, 1.55), dk, r, bev=0.1)
    rbox(name + "_rf", (1.82, 2.0, 0.12), (0, -0.25, 1.95), body, r, bev=0.05)
    for sx in (-1, 1):
        for sy in (-1.4, 1.4):
            o = cyl(0.42, 0.35, (sx * 0.95, sy, 0.42), tire, r, 16); o.rotation_euler = (0, math.pi / 2, 0)
    for sx in (-0.65, 0.65):
        rbox(name + "_hl", (0.4, 0.06, 0.2), (sx, 2.21, 0.9), M("hl", (1.0, 0.95, 0.7)), r, bev=0.02)
    return r


CAR1 = blocky_car("car1", (0.2, 0.45, 0.75)); CAR1.location = (HX - 2, HY - 13.5, 0); CAR1.rotation_euler = (0, 0, 0)
CAR2 = blocky_car("car2", (0.8, 0.2, 0.15)); CAR2.location = (HX - 4.0, HY - 12.9, 0)
CAR3 = blocky_car("car3", (0.95, 0.95, 0.95)); CAR3.location = (HX - 8.0, HY - 12.9, 0)
CAR4 = blocky_car("car4", (0.3, 0.3, 0.32)); CAR4.location = (HX + 4.0, HY - 12.9, 0)
CAR1B = V(HX - 2, HY - 13.5, 0)

# --- church interior at x=400 (aisle along +y, altar at the +y end)
CX, CY = 400.0, 0.0
CB = STR.Batch("church")
CWALL = M("cwall", (0.93, 0.9, 0.84)); WOOD = M("cwood", (0.45, 0.27, 0.15)); CARPET = M("carpet", (0.65, 0.1, 0.12))
CB.box((16, 30, 0.2), (CX, CY, -0.1), M("cfloor", (0.6, 0.45, 0.3)))
CB.box((2.4, 30, 0.04), (CX, CY, 0.01), CARPET)
for sx in (-1, 1):
    CB.box((0.4, 30, 10), (CX + sx * 8, CY, 5), CWALL)
    for i in range(4):     # tall coloured windows
        cols = [(0.9, 0.3, 0.3), (0.3, 0.5, 0.95), (0.95, 0.8, 0.2), (0.3, 0.8, 0.4)]
        CB.box((0.1, 2.0, 4.2), (CX + sx * 7.78, CY - 9 + i * 6, 5.0), STR.glow(f"stain{i}", cols[i], 1.6))
CB.box((16, 0.4, 10), (CX, CY + 15, 5), CWALL); CB.box((16, 0.4, 10), (CX, CY - 15, 5), CWALL)
CB.box((16, 30, 0.4), (CX, CY, 10), M("cceil", (0.8, 0.75, 0.68)))
CB.box((10, 4, 0.5), (CX, CY + 12.5, 0.25), WOOD)                                    # altar step
CB.box((2.6, 1.0, 1.1), (CX, CY + 13.3, 1.05), M("altar", (0.95, 0.93, 0.88)))
CB.box((0.3, 0.3, 3.4), (CX, CY + 14.6, 4.2), M("cross", (0.85, 0.7, 0.2))); CB.box((1.6, 0.3, 0.3), (CX, CY + 14.6, 4.9), M("cross", (0.85, 0.7, 0.2)))
PEW_Y = [CY + 4.0 - i * 2.4 for i in range(6)]
for i, py in enumerate(PEW_Y):
    for sx in (-1, 1):
        if i == 0:
            continue                    # the front-row pews are props (they get flipped)
        CB.box((5.0, 0.5, 0.5), (CX + sx * 4.0, py, 0.5), WOOD)
        CB.box((5.0, 0.18, 1.2), (CX + sx * 4.0, py - 0.35, 0.9), WOOD)
CHURCH = CB.done()
for x, y in ((CX - 4, CY + 6), (CX + 4, CY + 6), (CX, CY - 6)):
    bpy.ops.object.light_add(type="AREA", location=(x, y, 9.7)); L_ = bpy.context.object; L_.data.size = 3.0; L_.data.energy = 900; L_.data.color = (1.0, 0.88, 0.7); L_.data.shadow_soft_size = 1.5
PEW0 = []
for sx in (-1, 1):
    r = empty(f"pew0{sx}"); r.location = (CX + sx * 4.0, PEW_Y[0], 0)
    rbox("pewseat", (5.0, 0.5, 0.5), (0, 0, 0.5), WOOD, r, bev=0.04); rbox("pewback", (5.0, 0.18, 1.2), (0, -0.35, 0.9), WOOD, r, bev=0.04)
    PEW0.append(r)

# --- gas station store at x=500: counter along x, front window wall at y = GY-4 (customer side), outside lot beyond
GX, GY = 500.0, 0.0
GB = STR.Batch("store")
SW = M("swall", (0.95, 0.95, 0.93)); STILE = M("stile", (0.85, 0.85, 0.82))
GB.box((60, 60, 0.2), (GX, GY - 12, -0.12), M("glot", (0.35, 0.35, 0.37)))
GB.box((12, 10, 0.06), (GX, GY, 0.0), STILE)
GB.box((12, 0.3, 4), (GX, GY + 5, 2), SW)
for sx in (-1, 1):
    GB.box((0.3, 10, 4), (GX + sx * 6, GY, 2), SW)
GB.box((12, 10, 0.3), (GX, GY, 4.1), M("sceil", (0.9, 0.9, 0.9)))
# front wall: solid below 0.9 m and above 3.0 m, window hole x in [-4, 2]
GB.box((12, 0.3, 0.9), (GX, GY - 5, 0.45), SW); GB.box((12, 0.3, 1.0), (GX, GY - 5, 3.5), SW)
GB.box((2.0, 0.3, 2.1), (GX - 5.0, GY - 5, 1.95), SW); GB.box((4.0, 0.3, 2.1), (GX + 4.0, GY - 5, 1.95), SW)
GB.box((2.4, 0.9, 1.15), (GX + 0.0, GY + 1.2, 0.58), M("counter", (0.75, 0.2, 0.15)))            # counter
GB.box((2.5, 1.0, 0.08), (GX, GY + 1.2, 1.19), M("ctop", (0.9, 0.9, 0.9)))
GB.box((0.5, 0.4, 0.35), (GX + 0.7, GY + 1.3, 1.4), M("register", (0.2, 0.2, 0.22)))
for i in range(3):          # shelves with snacks
    for j in range(3):
        sx_ = GX - 4.6 + i * 0.01
        GB.box((0.6, 3.0, 0.08), (GX - 5.3, GY + 2.0 - i * 3.2, 0.5 + j * 0.7), M("shelf", (0.6, 0.6, 0.62)))
        for k in range(5):
            GB.box((0.35, 0.4, 0.35), (GX - 5.3, GY + 0.9 - i * 3.2 + k * 0.55, 0.72 + j * 0.7),
                   M("snack", [(0.9, 0.2, 0.2), (0.95, 0.75, 0.1), (0.2, 0.5, 0.9), (0.3, 0.75, 0.3)][(i + j + k) % 4]))
GB.box((3.0, 0.2, 0.6), (GX, GY + 4.8, 3.2), M("smenu", (0.15, 0.2, 0.35)))
GB.box((6, 1.2, 0.5), (GX + 8, GY - 16, 0.25), M("island", (0.8, 0.8, 0.82)))                       # pumps outside
for k in range(2):
    GB.box((0.9, 0.7, 1.8), (GX + 6.5 + k * 3, GY - 16, 1.15), M("pump", (0.85, 0.15, 0.12)))
GB.box((8, 6, 0.3), (GX + 8, GY - 16, 5.0), M("canopy", (0.95, 0.95, 0.95)))
for sx in (-1, 1):
    GB.box((0.4, 0.4, 4.8), (GX + 8 + sx * 3.5, GY - 16, 2.4), M("canopy", (0.95, 0.95, 0.95)))
GB.box((12.2, 0.4, 1.2), (GX, GY - 5.1, 4.6), M("ssign", (0.15, 0.35, 0.8)))
STORE = GB.done()
STORE_SIGN = STR.sign_text("GAS + SNACKS", 0.7, (0.98, 0.98, 0.98), (GX, GY - 5.35, 4.6), rz=0.0)
GLASSM = M("glass", (0.55, 0.75, 0.9))
_gp = GLASSM.node_tree.nodes["Principled BSDF"]; _gp.inputs["Alpha"].default_value = 0.16
try:
    GLASSM.surface_render_method = "BLENDED"
except Exception:
    pass
GLASS = cube((6.0, 0.06, 2.1), (GX - 1.0, GY - 5, 1.95), GLASSM)
SHARDS = [cube((_R.uniform(0.25, 0.6), 0.04, _R.uniform(0.25, 0.6)), (0, -3000, -500), GLASSM) for _ in range(16)]
for x, y in ((GX - 2, GY - 1), (GX + 2, GY + 2)):
    bpy.ops.object.light_add(type="AREA", location=(x, y, 3.9)); L_ = bpy.context.object; L_.data.size = 2.0; L_.data.energy = 260; L_.data.color = (1.0, 0.97, 0.9)
COIN = [cyl(0.06, 0.015, (0, -3000, -500), M("coin", (0.85, 0.75, 0.3)), None, 12) for _ in range(5)]

# --- living room at x=600 (TV wall at +y, couch at -y facing +y; bench in the middle)
LX, LY = 600.0, 0.0
LB = STR.Batch("living")
LWALL = M("lwall", (0.78, 0.86, 0.95))
LB.box((12, 12, 0.2), (LX, LY, -0.1), M("lfloor", (0.55, 0.36, 0.2)))
LB.box((5, 4, 0.03), (LX, LY, 0.01), M("rug", (0.55, 0.7, 0.4)))
for sx in (-1, 1):
    LB.box((0.3, 12, 4.4), (LX + sx * 6, LY, 2.2), LWALL)
LB.box((12, 0.3, 4.4), (LX, LY + 6, 2.2), LWALL); LB.box((12, 0.3, 4.4), (LX, LY - 6, 2.2), LWALL)
LB.box((12, 12, 0.3), (LX, LY, 4.5), M("lceil", (0.95, 0.95, 0.95)))
LB.box((3.2, 0.2, 1.8), (LX, LY + 5.8, 2.0), M("tv", (0.05, 0.05, 0.07)))
LB.box((3.0, 0.1, 1.6), (LX, LY + 5.68, 2.0), STR.glow("tvglow", (0.3, 0.55, 0.9), 1.2))
LB.box((3.6, 0.8, 0.6), (LX, LY + 5.5, 0.3), WOOD)
COUCH = M("couch", (0.55, 0.3, 0.6))
LB.box((4.2, 1.2, 0.5), (LX - 0.4, LY - 4.6, 0.45), COUCH); LB.box((4.2, 0.4, 1.0), (LX - 0.4, LY - 5.2, 0.95), COUCH)
for sx in (-1, 1):
    LB.box((0.4, 1.2, 0.8), (LX - 0.4 + sx * 2.2, LY - 4.6, 0.6), COUCH)
LB.box((1.2, 3.0, 2.0), (LX + 5.2, LY + 2.5, 1.0), WOOD)                                    # bookshelf
LB.box((1.5, 0.12, 1.1), (LX - 3.0, LY + 5.84, 2.6), M("frame", (0.9, 0.75, 0.3)))
LB.box((1.3, 0.1, 0.9), (LX - 3.0, LY + 5.8, 2.6), M("pic", (0.4, 0.65, 0.95)))
# weight bench: pad along y (head end at +y), legs
BENCH_Y = LY + 0.6
LB.box((0.6, 2.0, 0.18), (LX, BENCH_Y, 0.55), M("benchpad", (0.1, 0.1, 0.12)))
for sy in (-0.8, 0.8):
    LB.box((0.12, 0.12, 0.46), (LX, BENCH_Y + sy, 0.23), M("benchleg", (0.5, 0.5, 0.55)))
LIVING = LB.done()
for x, y in ((LX - 2, LY - 1), (LX + 2, LY + 2)):
    bpy.ops.object.light_add(type="AREA", location=(x, y, 4.3)); L_ = bpy.context.object; L_.data.size = 2.0; L_.data.energy = 260; L_.data.color = (1.0, 0.9, 0.75)

# --- bedroom at x=700, night: bed along x, window in the +y wall, three faces outside
BX, BY = 700.0, 0.0
BBt = STR.Batch("bedroom")
BWALL = M("bwall", (0.25, 0.32, 0.6))
BBt.box((8, 8, 0.2), (BX, BY, -0.1), M("bfloor", (0.3, 0.22, 0.16)))
BBt.box((40, 40, 0.2), (BX, BY + 20, -0.15), M("bgrass", (0.1, 0.2, 0.12)))
for sx in (-1, 1):
    BBt.box((0.3, 8, 4), (BX + sx * 4, BY, 2), BWALL)
BBt.box((8, 0.3, 4), (BX, BY - 4, 2), BWALL)
BBt.box((8, 8, 0.3), (BX, BY, 4.1), M("bceil", (0.8, 0.8, 0.85)))
# window wall y = BY+4, hole x in [-1.2, 1.2] z in [1.0, 2.6]
BBt.box((8, 0.3, 1.0), (BX, BY + 4, 0.5), BWALL); BBt.box((8, 0.3, 1.4), (BX, BY + 4, 3.3), BWALL)
BBt.box((2.8, 0.3, 1.6), (BX - 2.6, BY + 4, 1.8), BWALL); BBt.box((2.8, 0.3, 1.6), (BX + 2.6, BY + 4, 1.8), BWALL)
WTRIM = M("wtrim", (0.95, 0.95, 0.95))
BBt.box((2.6, 0.36, 0.12), (BX, BY + 4, 1.0), WTRIM); BBt.box((2.6, 0.36, 0.12), (BX, BY + 4, 2.6), WTRIM)
BBt.box((0.12, 0.36, 1.7), (BX - 1.25, BY + 4, 1.8), WTRIM); BBt.box((0.12, 0.36, 1.7), (BX + 1.25, BY + 4, 1.8), WTRIM)
BBt.box((0.08, 0.3, 1.6), (BX, BY + 4, 1.8), WTRIM); BBt.box((2.4, 0.3, 0.08), (BX, BY + 4, 1.8), WTRIM)
# bed against the -x wall, head at -x
BBt.box((2.4, 1.6, 0.55), (BX - 2.6, BY + 0.5, 0.3), WOOD)
BBt.box((2.3, 1.5, 0.22), (BX - 2.6, BY + 0.5, 0.67), M("sheet", (0.92, 0.94, 0.98)))
BBt.box((0.2, 1.6, 1.3), (BX - 3.75, BY + 0.5, 0.65), WOOD)
BBt.box((0.5, 1.0, 0.18), (BX - 3.35, BY + 0.5, 0.86), M("pillow", (0.97, 0.97, 0.97)))
BBt.box((1.5, 1.52, 0.1), (BX - 2.1, BY + 0.5, 0.82), M("blanket", (0.3, 0.45, 0.85)))
BBt.box((0.8, 0.6, 0.8), (BX - 3.4, BY + 2.0, 0.4), WOOD)
BBt.box((0.25, 0.25, 0.35), (BX - 3.4, BY + 2.0, 0.98), STR.glow("lamp", (1.0, 0.8, 0.45), 3.0))
BBt.box((1.4, 0.1, 1.4), (BX - 3.84, BY - 1.6, 2.4), M("poster", (0.15, 0.3, 0.8)))
BEDROOM = BBt.done()
BWIN = cube((2.4, 0.05, 1.6), (BX, BY + 4.0, 1.8), GLASSM)
bpy.ops.object.light_add(type="POINT", location=(BX - 3.2, BY + 2.0, 1.4)); L_ = bpy.context.object; L_.data.energy = 60; L_.data.color = (1.0, 0.75, 0.45)
bpy.ops.object.light_add(type="POINT", location=(BX, BY + 6.5, 3.0)); L_ = bpy.context.object; L_.data.energy = 90; L_.data.color = (0.55, 0.65, 1.0)

# ================================================================ props / fx
SMOKEM = M("puff", (0.92, 0.9, 0.86))
SMOKE = [ico(f"smoke{k}", 0.3, (0, -3000, -500), SMOKEM, None, 2) for k in range(14)]
FOGM = M("fog", (0.9, 0.93, 0.97))
FOG = [ico(f"fog{k}", 0.12, (0, -3000, -500), FOGM, None, 2) for k in range(12)]
for o in SMOKE + FOG:
    o.visible_shadow = False
    for p in o.data.polygons:
        p.use_smooth = True
POWM = STR.glow("pow", (1.0, 0.92, 0.35), 3.0)
POW = ico("pow", 0.3, (0, -3000, -500), POWM, None, 1); POW.visible_shadow = False
LETTERS = [cube((0.28, 0.02, 0.18), (0, -3000, -500), M("letter", (0.97, 0.97, 0.95))) for _ in range(10)]
MAILBAG = rbox("mailbag", (0.45, 0.2, 0.4), (0, -3000, -500), M("bag", (0.45, 0.3, 0.18)), None, bev=0.05)
PROPS = [*SMOKE, *FOG, POW, *LETTERS, MAILBAG, *SHARDS, *COIN]
BASESC = {o.name: tuple(o.scale) for o in PROPS}


def vis(o, show):
    """only touch hide_render when it changes: any write re-syncs the GPU scene and can drop a frame"""
    if o.hide_render == show:
        o.hide_render = not show


def park(*os_):
    for o in os_:
        o.location = (0, -3000, -500)


def puffs(t, t0, p, n=10, spread=1.2, life=1.0, size=1.0, parts=None):
    parts = parts or SMOKE
    for k, o in enumerate(parts[:n]):
        a = t - t0 - k * 0.015
        if not (0 <= a < life):
            continue
        ang = k / n * TAU
        o.location = p + V(math.cos(ang) * spread * a * 1.5, math.sin(ang) * spread * a * 1.5, 0.15 + 0.8 * a)
        s = size * (0.6 + 1.6 * a) * (1 - a / life) ** 0.7; o.scale = (s, s, s)


def pow_(t, t0, p, size=1.0, dur=0.22):
    a = t - t0
    if 0 <= a < dur:
        POW.location = p; s = size * (0.5 + 2.2 * a / dur) * (1 - 0.4 * a / dur); POW.scale = (s, s, s)


def breath(t, g, period=1.1, phase=0.0, parts=None, k0=0, amp=0.06):
    """lineman breathing: chest heaves and a little puff leaves the face each exhale"""
    u = 0.5 + 0.5 * math.sin((t / period + phase) * TAU)
    g.torso.scale = (1 + amp * u, 1 + amp * 1.6 * u, 1 + amp * 0.5 * u)
    if parts:
        a = ((t / period + phase) % 1.0)
        WD.settle()
        hd = g.head.matrix_world.translation
        f = g.root.matrix_world.to_3x3() @ V(0, 1, 0)
        for j, o in enumerate(parts):
            aa = a - j * 0.12
            if 0 <= aa < 0.6:
                o.location = hd + f * (g.hr * 1.5 + aa * 1.3) + V(0, 0, -0.2 * g.hh + aa * 0.2)
                s = (0.3 + aa * 1.3) * g.st / 0.35; o.scale = (s, s, s)
            else:
                park(o)


# ================================================================ cast
YEL = (0.96, 0.8, 0.1)
SKINS = [YEL, YEL, YEL, (0.95, 0.75, 0.55), (0.62, 0.42, 0.28), (0.42, 0.27, 0.17)]
FACE_SET = ("smile", "angry", "huff", "flat", "shocked", "scream", "dead", "smug", "happy", "freaky", "grin", "sweat", "sleepy", "cry")


def LM(name, color, pants, num, hair=("bald", (0.06, 0.05, 0.05)), h=2.3, faces=FACE_SET, skin=YEL, acc=("pads",), style="jersey",
       shoes=(0.08, 0.08, 0.09), bottom="pants", trim=(0.97, 0.97, 0.97), sleeve="short", extra=None, logo=None):
    return R6B(name, h, dict(style=style, color=color, number=num, trim=trim, sleeve=sleeve, extra=extra, logo=logo),
               dict(style=bottom, color=pants, shoes=shoes), dict(style=hair[0], color=hair[1]), skin=skin, acc=acc, faces=faces)


ME = R6B("me", 1.75, dict(style="hoodie", color=(0.95, 0.33, 0.04), logo="JR", sleeve="long"), dict(style="jeans", color=(0.12, 0.2, 0.45)),
         dict(style="spiky", color=(0.05, 0.04, 0.04)), faces=("smile", "sweat", "shocked", "scream", "dead", "flat", "sleepy", "cry", "grin"))
NEIGH = [
    LM("n1", (0.8, 0.1, 0.12), (0.97, 0.97, 0.97), 72, acc=("pads", "cap:0.1,0.1,0.12")),
    LM("n2", (0.12, 0.35, 0.75), (0.85, 0.85, 0.88), 64, ("curly", (0.08, 0.05, 0.03)), skin=SKINS[4]),
    LM("n3", (0.15, 0.55, 0.25), (0.95, 0.95, 0.95), 55),
    LM("n4", (0.95, 0.7, 0.1), (0.2, 0.2, 0.25), 77, skin=SKINS[3], acc=("pads", "beanie:0.85,0.2,0.2")),
    LM("n5", (0.5, 0.2, 0.6), (0.9, 0.9, 0.9), 68, ("swoop", (0.06, 0.05, 0.05)), skin=SKINS[5]),
    LM("n6", (0.2, 0.2, 0.22), (0.75, 0.6, 0.2), 79, acc=("pads", "cap:0.15,0.4,0.8")),
    LM("n7", (0.9, 0.45, 0.6), (0.3, 0.3, 0.35), 61, ("long", (0.5, 0.3, 0.12))),
    LM("n8", (0.1, 0.6, 0.65), (0.95, 0.95, 0.95), 70, skin=SKINS[4]),
]
BABY = R6B("baby", 1.15, dict(style="jersey", color=(0.45, 0.75, 1.0), number=0, sleeve="short"), dict(style="pants", color=(0.97, 0.97, 0.97), shoes=(0.97, 0.97, 0.97)),
           dict(style="bald", color=(0, 0, 0)), acc=("pads",), faces=("angry", "huff", "smile"), kid=True)
NURSE = LM("nurse", (0.3, 0.7, 0.65), (0.3, 0.7, 0.65), None, ("bun", (0.3, 0.18, 0.08)), style="scrubs", acc=(), shoes=(0.96, 0.96, 0.96))
GMA = LM("gma", (0.6, 0.38, 0.7), (0.28, 0.28, 0.34), 99, ("bun", (0.88, 0.88, 0.9)), trim=(1, 0.85, 0.25))
MAIL = LM("mail", (0.45, 0.6, 0.8), (0.12, 0.18, 0.35), None, style="polo", acc=("cap:0.12,0.18,0.35",), bottom="shorts", shoes=(0.1, 0.1, 0.1))
PRIEST = LM("priest", (0.06, 0.06, 0.07), (0.06, 0.06, 0.07), None, ("bald_ring", (0.55, 0.55, 0.58)), style="priest", acc=(), sleeve="long")
ROW = [LM(f"row{k}", c, (0.12, 0.12, 0.15), None, (hs, (0.1, 0.07, 0.05)), style="suit", acc=(), sleeve="long", skin=SKINS[k % 6])
       for k, (c, hs) in enumerate([((0.15, 0.17, 0.3), "spiky"), ((0.3, 0.15, 0.12), "bald"), ((0.25, 0.25, 0.28), "curly"), ((0.12, 0.25, 0.18), "swoop")])]
CASH = LM("cash", (0.85, 0.15, 0.15), (0.2, 0.2, 0.25), None, style="polo", extra="DALE", acc=("cap:0.85,0.15,0.15",))
MOM = LM("mom", (0.95, 0.5, 0.65), (0.25, 0.25, 0.3), 88, ("long", (0.35, 0.2, 0.08)))
DAD = LM("dad", (0.2, 0.45, 0.3), (0.55, 0.45, 0.32), 74, ("spiky", (0.12, 0.08, 0.05)), style="flannel", acc=(), sleeve="long")
PEOPLE = [ME, *NEIGH, BABY, NURSE, GMA, MAIL, PRIEST, *ROW, CASH, MOM, DAD]
LAWN_GUYS = NEIGH


def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
        p.torso.scale = (1, 1, 1); p._z = 0.0
    park(*PROPS)
    for o in PROPS:
        o.scale = BASESC[o.name]; o.rotation_euler = (0, 0, 0)
    for k, r in enumerate(PEW0):
        r.location = (CX + (-1, 1)[k] * 4.0, PEW_Y[0], 0); r.rotation_euler = (0, 0, 0)
    vis(GLASS, True)
    park(ENDWIN)
    CAR1.location = CAR1B; CAR1.rotation_euler = (0, 0, 0)


def stand(g, p, face, ex="smile", **kw):
    g.set_face(ex)
    g.pose(p.x, p.y, face, **kw)


def walk(g, p, face, t, ex="smile", speed=1.0, amp=30, arms=True, run=False, lean=0, **kw):
    if run:
        amp = 50; speed *= 1.8
    w = math.sin(t * TAU * 1.5 * speed) * amp
    g.set_face(ex)
    a = dict(armL=(w * 0.9, 5), armR=(-w * 0.9, 5)) if arms else {}
    a.update(kw)
    g.pose(p.x, p.y, face, legL=-w, legR=w, lean=lean + (10 if run else 0), **a)


def stance(g, p, face, ex="angry", hand="R", rock=0.0):
    """three-point stance: split legs, chest forward, one hand on the ground"""
    g.set_face(ex)
    arm_dn = (62, 4); arm_up = (35, 30)
    g.pose(p.x, p.y, face, legL=34 + rock, legR=-24 + rock, lean=58, head=-40,
           armR=arm_dn if hand == "R" else arm_up, armL=arm_up if hand == "R" else arm_dn)


def place_rot(g, hip, rx, face, ex, rz_extra=0.0, ry=0.0, **kw):
    """whole body rotated about its hips (dives, flights, tumbles): pose at origin, tilt by rx (deg, +forward), turn, put hips at `hip`"""
    g.set_face(ex)
    g.pose(0, 0, 0, **kw)
    g._z = 1.0
    r = g.root
    m = Matrix.Rotation(-math.radians(face), 4, "Z") @ Matrix.Rotation(math.radians(ry), 4, "Y") @ Matrix.Rotation(math.radians(-rx), 4, "X")
    r.matrix_world = m
    WD.settle()
    r.location += hip - g.hips.matrix_world.translation
    WD.settle()


def lowest(g):
    WD.settle()
    return min((ob.matrix_world @ Vector(c)).z for ob in g.root.children_recursive if ob.type == "MESH" for c in ob.bound_box)


def floor_snap(g, z=0.0):
    lo = lowest(g)
    g.root.location.z += z - lo
    WD.settle()


def on_back(g, x, y, face, ex, z=0.0, **kw):
    """lying face-up, head toward `face`"""
    place_rot(g, V(0, 0, 5), -90, face, ex, **kw)
    lo = lowest(g)
    g.root.location += V(x, y, 0) - V(g.hips.matrix_world.translation.x, g.hips.matrix_world.translation.y, 0) + V(0, 0, z - lo)
    WD.settle()


def head_pos(g):
    WD.settle()
    return g.head.matrix_world.translation.copy()


def ar(t, a, b):
    return clamp((t - a) / (b - a))


# ================================================================ s01: the hook (street, sunset)
def street_life(t, y0=0.0, skip=()):
    """linemen lined up along the left lawn edge facing up the sidewalk: chest bumps, a stance pair, a flexer, a jogger"""
    G = LAWN_GUYS
    for k, (g, sx) in enumerate(((G[0], -1), (G[1], 1))):          # chest bump pair, bumping across x
        if g in skip:
            continue
        c = V(XL - 3.2, y0 + 9.0)
        ph = (t * 0.9) % 1.0
        d = 1.5 - 0.95 * math.sin(clamp(ph / 0.5) * math.pi)
        hop = max(0.0, math.sin(clamp((ph - 0.12) / 0.32) * math.pi)) * 0.45
        stand(g, c + V(sx * d, 0), 270 if sx > 0 else 90, "huff", z=hop, armL=(30, 40), armR=(30, 40), lean=-8 + 20 * (1 - d / 1.5))
    for k, g in enumerate((G[2], G[3])):                              # stance pair glaring down the sidewalk
        if g in skip:
            continue
        stance(g, V(XL - 2.0 - k * 2.6, y0 + 13.5 + k * 0.6), 125, "angry", rock=3 * math.sin(t * 3 + k))
    g = G[4]                                                          # jogger up the road toward camera
    if g not in skip:
        walk(g, V(-1.8, y0 + 30 - t * 2.4), 180, t, "huff", run=True)
    g = G[5]                                                          # flexer
    if g not in skip:
        w = math.sin(t * 4) * 8
        stand(g, V(XL - 2.0, y0 + 17.5), 120, "smug", armL=(0, 95 + w), armR=(0, 95 - w), head=-8)
    for k, g in enumerate((G[6], G[7])):                              # two just standing there breathing
        if g in skip:
            continue
        stand(g, V(XL - 2.4 - k * 2.6, y0 + 21.5 + k * 1.0), 125, "flat", armL=(10, 8), armR=(10, 8))
        breath(t + k * 0.4, g)


def s01_hook(t):
    reset(t); set_sky("sunset")
    street_life(t)
    yme = 30.0 - t * 1.05 if t < B["except"] else 24.0 - t * 1.05
    walk(ME, V(XL + 0.15, yme), 180, t, "sweat" if t >= B["except"] else "smile", speed=0.9)
    if t < B["everyone"]:          # crane down over the street
        u = ease(ar(t, 0.0, B["everyone"]))
        cam(V(XL + 4.0, lerp(-14, -10, u), lerp(9.0, 4.0, u)), V(XL - 1.0, 12.0, lerp(1.0, 1.6, u)), 22)
    elif t < B["except"]:          # track up the sidewalk past the linemen
        u = ar(t, B["everyone"], B["except"])
        p = V(-1.0, lerp(4.5, 19.5, u), 1.6)
        cam(p, V(XL - 3.2, p.y + 1.8, 1.5), 26, 0.01, t)
    else:                          # me
        hd = head_pos(ME)
        u = ease(ar(t, B["except"], B["s02"]))
        cam(hd + V(0.5, -lerp(2.9, 2.3, u), -0.25), hd + V(0, 0, -0.45), 30, 0.006, t)


# ================================================================ s02: babies born in pads (hospital)
DOOR = V(HX, HY + 5.4)
CAR1.location = (HX, -50, 0)


def s02_babies(t):
    reset(t); set_sky("day")
    tb = B["s02"]; tp = B["pick"]; td = B["drive"]; T_HIT = 1.45
    bp = DOOR + V(0, -1.4)                     # baby in front of the doors, facing out at the lot
    np_ = DOOR + V(0, -1.4 - BABY.dims["torD"] * 0.6 - NURSE.dims["torD"] * 0.7 - 0.75)
    CAR1.location = V(HX, np_.y - (2.0 * T_HIT + 4.2 * T_HIT ** 2) - NURSE.dims["torD"] * 0.5 - 2.25, 0)
    if t < tp:
        stance(BABY, bp, 180, "angry", rock=4 * math.sin(t * 5))
        breath(t, BABY, 0.6, amp=0.08)
        u = ar(t, tb + 0.6, tp - 0.1)
        if u < 1:
            walk(NURSE, np_ + V(0, -lerp(6.0, 0.0, u)), 0, t, "happy", speed=0.85)
        else:
            stand(NURSE, np_, 0, "happy", armL=(10, 8), armR=(10, 8))
        if t < B["nurse"]:    # low and close on the baby in pads
            u2 = ease(ar(t, tb, B["nurse"]))
            cam(bp + V(lerp(1.6, 1.2, u2), -lerp(2.2, 1.7, u2), 0.35), bp + V(0, 0, 0.45), 28)
        else:
            cam(V(HX + 5.0, np_.y - 1.8, 1.8), V(HX, (np_.y + bp.y) / 2, 0.9), 24)
    elif t < td:
        u = ease(ar(t, tp, tp + 0.5))
        stand(NURSE, np_, 0, "happy", lean=lerp(0, 40, u), armL=(lerp(10, 80, u), 16), armR=(lerp(10, 80, u), 16))
        stance(BABY, bp, 180, "angry", rock=4 * math.sin(t * 9))
        cam(V(HX + 2.4, DOOR.y + 1.0, 2.3), V(HX, (np_.y + bp.y) / 2, 1.0), 20)
    else:
        a = t - td
        hit = a >= T_HIT
        aa = min(a, T_HIT)
        dist = 2.0 * aa + 4.2 * aa * aa                       # ~11.7 m at the hit
        ny = np_.y - dist
        wob = math.sin(a * 22)
        NURSE.set_face("scream" if not hit else "dead")
        NURSE.pose(HX, ny, 0, legL=35 * wob if not hit else 10, legR=-35 * wob if not hit else -10,
                   armL=(40 + 40 * wob, 70), armR=(40 - 40 * wob, 70), lean=-8 if not hit else -14)
        by = ny + NURSE.dims["torD"] * 0.5 + 0.05 + BABY.dims["torD"] * 1.2
        BABY.set_face("huff")
        BABY.pose(HX, by, 180, legL=45 * wob, legR=-45 * wob, armL=(95, 4), armR=(95, 4), lean=30)
        CAR1.location = V(HX, np_.y - (2.0 * T_HIT + 4.2 * T_HIT ** 2) - NURSE.dims["torD"] * 0.5 - 2.25, 0)
        if hit:
            k = clamp((a - T_HIT) / 0.35)
            CAR1.location += V(0.25 * math.sin(a * 60) * (1 - k), -0.3 * (1 - (1 - k) ** 2), 0)
            CAR1.rotation_euler = (math.radians(5 * (1 - k) * math.sin(a * 50)), 0, 0)
        puffs(t, td + 0.05, V(HX, ny + 0.8, 0), n=7, spread=0.6, life=0.7)
        pow_(t, td + T_HIT, V(HX, ny - 0.4, 1.7), 2.4)
        cam(V(HX + 5.5, ny + 2.4, 1.1) + shake(t, td + T_HIT, 0.15), V(HX, ny + 0.2, 1.3), 24)


# ================================================================ s03: grandma pancakes the mailman (morning street)
G_HOUSE = HOUSES[2]
PORCH = V(HOUSE_FRONT_L + 2.3, 2 * LOT + 1.9)        # grandma on the lawn right off her porch steps
WALK0 = V(XL - 1.6, 2 * LOT + 1.9)


def s03_grandma(t):
    reset(t); set_sky("day", 0.95)
    street_life(t, y0=-40)
    tb = B["s03"]; tl = B["launch"]; th = tl + 0.42
    mp = WALK0 + V(-(t - tb) * 1.15, 0)
    mp_hit = WALK0 + V(-(tl - tb) * 1.15 - 0.45, 0)
    gp0 = PORCH
    if t < tl:
        walk(MAIL, mp, 270, t, "smile", speed=0.85)
        stance(GMA, gp0, 90, "angry", rock=4 * math.sin(t * 6))
        cam(V(XL - 1.2, gp0.y + 7.0, 1.8), V(-9.0, gp0.y, 1.2), 26, 0.008, t)
        return
    a = t - tl
    land = V(mp_hit.x + 0.7, mp_hit.y)
    if t < th:   # grandma flies off the lawn, low and flat
        u = ease(a / 0.42)
        gp = gp0.lerp(land + V(-0.6, 0), u)
        place_rot(GMA, V(gp.x, gp.y, lerp(1.0, 1.0, u) + 0.45 * math.sin(u * math.pi)), lerp(40, 80, u), 90, "scream",
                  armL=(150, 10), armR=(150, 10), legL=-20, legR=-20)
        walk(MAIL, mp_hit, 270, t, "shocked", speed=0.85)
        cam(V(XL - 1.2, gp0.y + 7.0, 1.8), V(-9.0, gp0.y, 1.2), 26)
        return
    u = ease(clamp((t - th) / 0.2))
    on_back(MAIL, land.x + 0.4 * u, land.y, 90, "dead" if t > th + 0.5 else "shocked", armL=(0, 70), armR=(0, 70))
    if t < B["since"]:
        WD.settle()
        top = lowest(MAIL)
        place_rot(GMA, V(land.x + 0.4 * u - 0.3, land.y, 0), 90, 90, "huff", armL=(170, 25), armR=(170, 25), legL=0, legR=0)
        floor_snap(GMA, MAIL.dims["torD"] * 1.25)
        cam(V(land.x + 0.8, land.y - 5.5, 2.4) + shake(t, th, 0.14), V(land.x, land.y, 0.5), 24)
    else:        # she gets up and flexes over him, letters everywhere
        stand(GMA, V(land.x - 2.2, land.y + 0.6), 60, "smug", armL=(0, 100 + 8 * math.sin(t * 5)), armR=(0, 100 - 8 * math.sin(t * 5)))
        uu = ease(ar(t, B["since"], B["s04"]))
        cam(V(land.x + lerp(3.6, 3.0, uu), land.y - lerp(4.8, 4.0, uu), 3.0), V(land.x - 1.0, land.y + 0.3, 0.7), 24)
    pow_(t, th, V(land.x, land.y, 1.0), 2.2)
    puffs(t, th, V(land.x, land.y, 0), n=12, spread=1.0, life=0.9)
    for k, o in enumerate(LETTERS):
        aa = t - th
        ang = k / len(LETTERS) * TAU
        z = 1.2 + 5.5 * aa - 6.0 * aa * aa
        o.location = V(land.x + math.cos(ang) * 1.6 * min(aa, 1.0), land.y + math.sin(ang) * 1.6 * min(aa, 1.0), max(0.03, z))
        o.rotation_euler = (aa * 6 + k, aa * 4, k) if z > 0.03 else (math.pi / 2, 0, k)


# ================================================================ s04: priest three-point stance, front row fires off
def s04_priest(t):
    reset(t); set_sky("interior", 0.0, 0.75)
    th = B["hut"]
    py = CY + 10.6
    rx = [CX - 4.6, CX - 3.1, CX + 3.1, CX + 4.6]
    if t < th + 0.05:
        stance(PRIEST, V(CX, py), 180, "angry", rock=3 * math.sin(t * 4))
        for k, g in enumerate(ROW):
            stance(g, V(rx[k], PEW_Y[0] + 0.9), 0, "angry", hand="L" if k % 2 else "R", rock=3 * math.sin(t * 5 + k))
        if t < B["stance"]:
            u = ease(ar(t, B["s04"], B["stance"]))
            cam(V(CX + 0.4, CY - 12 + u * 2.5, 2.6), V(CX, CY + 8, 2.0), 24)
        else:
            u = ease(ar(t, B["stance"], th))
            cam(V(CX + 2.4 - u * 0.6, py - 3.6 + u * 0.8, 1.1), V(CX, py, 1.1), 26)
    else:
        a = t - th
        # front row explodes out of the stance toward the altar; the priest fires back at them; they meet at the step
        for k, g in enumerate(ROW):
            d = min(1.0, a / 0.45)
            gx = lerp(rx[k], CX + (k - 1.5) * 1.15, ease(d))
            gy = lerp(PEW_Y[0] + 0.9, py - 1.9, ease(d))
            w = math.sin(a * 18 + k)
            g.set_face("scream")
            g.pose(gx, gy, 0, legL=40 * w, legR=-40 * w, armL=(95, 10), armR=(95, 10), lean=lerp(58, 30, d))
        d = min(1.0, a / 0.45)
        PRIEST.set_face("scream")
        PRIEST.pose(CX, lerp(py, py - 0.4, d), 180, legL=30 * math.sin(a * 18), legR=-30 * math.sin(a * 18), armL=(95, 10), armR=(95, 10), lean=lerp(58, 30, d))
        pow_(t, th + 0.45, V(CX, py - 1.2, 1.6), 3.0)
        puffs(t, th, V(CX, PEW_Y[0] + 0.9, 0), n=12, spread=1.8, life=0.9)
        # the front pews get kicked over backwards
        for k, r in enumerate(PEW0):
            u = ease(clamp(a / 0.5))
            r.rotation_euler = (math.radians(-80 * u), 0, 0)
            r.location = (CX + (-1, 1)[k] * 4.0, PEW_Y[0] - 0.6 * u, 0)
        u = ease(clamp(a / 0.8))
        cam(V(CX + 7.5 - u * 0.4, py - 1.8, 2.3) + shake(t, th + 0.45, 0.16), V(CX + 0.6, py - 1.3, 1.1), 22)


# ================================================================ s05: they just breathe
def s05_breath(t):
    reset(t); set_sky("sunset", 0.9)
    tb = B["s05"]
    G = LAWN_GUYS
    spots = [V(LAWN_L - 0.5, 4.0), V(LAWN_L - 1.2, 8.5), V(LAWN_L - 0.2, 13.5), V(LAWN_L - 1.0, 18.0),
             V(-LAWN_L + 0.4, 5.5), V(-LAWN_L + 1.0, 10.5), V(-LAWN_L - 0.2, 15.0), V(-LAWN_L + 0.6, 19.5)]
    yme = 1.5 + (t - tb) * 1.1
    mp = V(XL + 0.15, yme)
    for k, g in enumerate(G):
        sp = spots[k]
        stand(g, sp, facing(sp.x, sp.y, mp.x, mp.y), "huff", armL=(8, 10), armR=(8, 10), head=-4)
        breath(t, g, 1.0, k * 0.13, FOG[k:k + 1] if t >= B["breathe"] else None)
    if t < B["breathe"]:     # wide: the whole street staring, me walking up the sidewalk
        walk(ME, mp, 0, t, "sweat", speed=0.9)
        cam(V(XL + 2.5, yme - 5.0, 1.2), V(XL - 0.6, yme + 6, 1.6), 22)
    elif t < B["loud"]:      # close on one lineman's face, puffing
        walk(ME, mp, 0, t, "sweat", speed=0.9)
        WD.settle(); hd = head_pos(G[0])
        f = fwd(facing(spots[0].x, spots[0].y, mp.x, mp.y))
        u = ease(ar(t, B["breathe"], B["loud"]))
        cam(hd + f * lerp(2.2, 1.6, u) + V(0.25, 0, -0.1), hd + V(0, 0, -0.1), 32)
    else:                    # me, side-eyeing, while every head turns with me
        walk(ME, mp, 0, t, "sweat", speed=0.7)
        WD.settle(); hd = head_pos(ME)
        cam(hd + V(1.6, 2.6, 0.1), hd + V(-0.6, -0.2, -0.25), 26)


# ================================================================ s06: the cashier's two hand touch
STAND_ME = V(GX + 0.0, GY + 0.3)
CASH_P = V(GX + 0.0, GY + 2.3)


def s06_cashier(t):
    reset(t); set_sky("day")
    tb = B["s06"]; tt = B["touch"]
    stand(CASH, CASH_P, 180, "smile" if t < tt else "smug", armL=(10, 8), armR=(10, 8))
    if t < tt:
        u = ease(ar(t, tt - 0.6, tt))
        stand(CASH, CASH_P, 180, "smile", armL=(lerp(10, 88, u), 10), armR=(lerp(10, 88, u), 10), lean=lerp(0, 12, u))
        stand(ME, STAND_ME, 0, "smile", armR=(lerp(10, 32, ar(t, tb + 0.6, tb + 1.2)), 8))
        for k, o in enumerate(COIN[:3]):
            o.location = STAND_ME + V(0.15 * (k - 1), 0.55, 1.42 + 0.02 * k) if t >= tb + 0.9 else V(0, -3000, -500)
        if t < tb + 1.5:
            cam(V(GX + 3.2, GY - 2.6, 1.9), V(GX - 0.2, GY + 1.0, 1.4), 24)
        else:
            u = ease(ar(t, tb + 1.5, tt))
            cam(V(GX + 2.6 - u * 0.4, GY - 1.6, 1.55), V(GX - 0.1, GY + 0.6, 1.45), 28)
    else:
        a = t - tt
        stand(CASH, CASH_P, 180, "smug", armL=(88, 10), armR=(88, 10), lean=12)
        if a < 0.18:    # the tiny tap
            stand(ME, STAND_ME, 0, "shocked")
            cam(V(GX + 2.2, GY - 1.6, 1.55), V(GX - 0.1, GY + 0.6, 1.45), 28)
        else:
            # launch: backwards across the store, through the window, tumbling into the lot
            u = a - 0.18
            y = STAND_ME.y - (9.5 * u + 2.0 * u * u)
            z = 1.0 + 3.0 * u - 4.9 * u * u
            land = z < 0.35
            u_l = (3.0 + math.sqrt(9.0 + 4 * 4.9 * 0.65)) / (2 * 4.9)
            if land:
                z = 0.35
                y_l = STAND_ME.y - (9.5 * u_l + 2.0 * u_l * u_l)
                y = y_l - 2.2 * (1 - math.exp(-(u - u_l) * 3.0))
            place_rot(ME, V(GX - 0.6 * u, y, z), -(70 + 520 * u) if not land else -90, 0, "scream" if not land else "dead",
                      armL=(150, 40), armR=(150, 40), legL=30, legR=-30)
            if land:
                on_back(ME, GX - 0.6 * u, y, 180, "dead", armL=(10, 70), armR=(10, 70))
            vis(GLASS, not (y < GY - 4.7))
            tg = None
            if y < GY - 4.7:
                # when did he cross the glass (solve 9.5u + 2u^2 = 4.45)
                ug = (-9.5 + math.sqrt(9.5 ** 2 + 4 * 2.0 * (STAND_ME.y - GY + 5.0))) / (2 * 2.0)
                for k, o in enumerate(SHARDS):
                    aa = u - ug
                    sx = ((k % 4) - 1.5) * 1.3; sz = 1.0 + (k // 4) * 0.45
                    p = V(GX - 1.0 + sx * (1 + aa), GY - 5.0 - (5.0 + (k % 3)) * aa, max(0.03, sz + 2.0 * aa - 4.9 * aa * aa))
                    o.location = p; o.rotation_euler = (aa * 9 + k, aa * 7, k)
                    if p.z <= 0.03:
                        o.rotation_euler = (math.pi / 2, 0, k)
            if y > GY - 4.6:
                cam(V(GX + 3.6, GY + 1.8, 1.9), V(GX - 0.6, GY - 3.2, 1.3), 22)
            elif not land:
                cam(V(GX + 4.2, GY - 11.0, 1.3), V(GX - 0.8, GY - 6.5, 1.1), 24)
            else:
                cam(V(GX + 4.2, GY - 11.0, 1.3), V(GX - 1.2, lerp(GY - 6.5, y, clamp((u - u_l) / 0.5)), 0.9), 24)


# ================================================================ s07: mom benches dad
def s07_mom(t):
    reset(t); set_sky("interior", 0.0, 0.75)
    tb = B["s07"]
    # me on the couch
    ME.set_face("sweat")
    ME.pose(LX - 0.4, LY - 4.5, 0, z=0.0, legL=-90, legR=-90, armL=(20, 10), armR=(20, 10))
    WD.settle()
    ME.root.location.z += (0.72 - ME.hips.matrix_world.translation.z)
    # mom on her back on the bench, head at +y, pressing dad
    rep = 0.5 + 0.5 * math.sin((t - tb) * TAU * 0.9)
    ang = lerp(62, 90, rep)
    on_back(MOM, LX, BENCH_Y + 0.25, 0, "smile" if t < B["bench"] else "happy", z=0.64 - 0.0, armL=(ang, 8), armR=(ang, 8), legL=0, legR=0)
    WD.settle()
    hL = MOM.limbs["L"]["hand"].matrix_world.translation; hR = MOM.limbs["R"]["hand"].matrix_world.translation
    top = (hL + hR) / 2
    # dad held flat overhead, parallel to her, bored
    on_back(DAD, top.x, top.y + 0.15, 0, "flat", armL=(0, 6), armR=(0, 6))
    WD.settle()
    lo = lowest(DAD)
    DAD.root.location.z += (top.z + 0.06) - lo
    if t < B["bench"]:
        WD.settle(); hd = head_pos(ME)
        u = ease(ar(t, B["s07"], B["bench"]))
        cam(V(LX + 0.9, LY - 0.8 - u * 0.4, 1.5), hd + V(0, 0, -0.2), 26)
    else:
        u = ease(ar(t, B["bench"], B["s08"]))
        cam(V(LX + 4.2 + u * 0.3, BENCH_Y + 4.2 + u * 0.3, 2.3), V(LX - 0.3, LY - 1.6, 1.1), 22)


# ================================================================ s08: 3 AM, they're all outside my window
ENDHOUSE = HOUSES[4]
ENDWIN = cube((1.42, 0.06, 1.32), (0, -3000, -500), STR.glow("endwin", (1.0, 0.82, 0.5), 2.2))
ENDWIN.rotation_euler = (0, 0, ENDHOUSE["rz"])


def s08_end(t):
    reset(t); set_sky("night")
    for m in WIN_GLOW:
        pass
    tb = B["s08"]; to = B["outside"]; tbr = B["breathing"]
    if t < to or t >= tbr:
        # bedroom: me in bed eyes wide; faces pressed to the window, breath fogging it
        on_back(ME, BX - 2.4, BY + 0.5, 270, "shocked" if t < tbr else "cry", z=0.78, armL=(0, 10), armR=(0, 10))
        for k, g in enumerate(NEIGH[:3]):
            stand(g, V(BX - 0.8 + k * 0.8, BY + 4.0 + g.dims["torD"] * 0.9 + 0.18), 180, "huff", armL=(60, 8), armR=(60, 8), lean=8)
            breath(t, g, 0.9, k * 0.3, FOG[k * 3:k * 3 + 3])
        if t < to:
            u = ease(ar(t, tb, to))
            cam(V(BX + 1.4 - u * 0.3, BY - 2.6 + u * 0.4, 2.4), V(BX - 1.3, BY + 1.9, 0.9), 20)
        else:
            u = ease(ar(t, tbr, DUR))
            cam(V(BX + 0.2, BY + 1.2 - u * 0.4, 1.95), V(BX, BY + 4.6, 1.95), lerp(26, 34, u))
    else:
        # outside: the whole street on my lawn at night staring at one lit window
        hx, hy = HOUSE_FRONT_L, 4 * LOT
        ENDWIN.location = ENDHOUSE["win"]
        for k, g in enumerate(NEIGH + [GMA, MAIL, CASH, PRIEST, MOM, DAD]):
            row, col = divmod(k, 5)
            p = V(hx + 3.3 + row * 2.0, hy - 4.6 + col * 2.2 + (row % 2) * 0.9)
            stand(g, p, 270, "huff", armL=(8, 8), armR=(8, 8), head=12)
            breath(t, g, 1.0, k * 0.17)
        u = ease(ar(t, to, tbr))
        cam(V(XL + 6.0 + u * 1.5, hy - 12.0 + u * 2.0, 1.4), V(hx, hy - 1.0, 2.6), 22)


SHOTS = [
    ("s01_hook", 0.0, B["s02"], s01_hook, False),
    ("s02_babies", B["s02"], B["s03"], s02_babies, False),
    ("s03_grandma", B["s03"], B["s04"], s03_grandma, False),
    ("s04_priest", B["s04"], B["s05"], s04_priest, False),
    ("s05_breath", B["s05"], B["s06"], s05_breath, False),
    ("s06_cashier", B["s06"], B["s07"], s06_cashier, False),
    ("s07_mom", B["s07"], B["s08"], s07_mom, False),
    ("s08_end", B["s08"], DUR, s08_end, False),
]
rbx_look("sunset", os.environ.get("RLOOK_ENGINE", "EEVEE"))
if __name__ == "__main__":
    run(SHOTS, DUR)
