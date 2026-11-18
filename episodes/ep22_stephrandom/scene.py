"""Ep22: What if Steph Curry could only shoot threes at random shit?  Four shots around the street kit: a garbage truck
from the gas station, a porta potty roof vent, grandma's open purse at the bus stop, a hot air balloon 300 ft up; then the
goose ref rules every one of them a two (his foot is on a painted line every time).  python3 scene.py chunk|multi|times|plan ..."""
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
_R = _rnd.Random(22)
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


# ================================================================ sets (all on the street kit: city blocks y -90..118, suburbs after)
ORANGE = smat("bball", (0.92, 0.45, 0.12), ST)
LINEW = smat("arcline", (0.97, 0.97, 0.97), ST)


def arc_line(name, c, face_deg, r=7.24):
    """a painted three-point arc (half circle) centred on c, opening toward face_deg; returns nothing (static)"""
    b = STR.Batch(name)
    f = math.radians(face_deg)
    for k in range(25):
        a = f - math.pi / 2 + math.pi * k / 24
        p = V(c.x + r * math.sin(a), c.y + r * math.cos(a), 0.03)
        b.box((0.95, 0.12, 0.01), (p.x, p.y, p.z), LINEW, rz=-a + math.pi / 2)
    b.done()


# --- 1. gas station on the west corner of the cross street; the garbage truck runs south in the southbound lane
GS = V(-44.0, -14.0)            # out past the city blocks, on the cross street
GB = STR.Batch("gas")
GB.box((14, 12, 0.03), (GS.x, GS.y, 0.025), smat("gaslot", (0.3, 0.3, 0.33), ST))
for sx in (-1, 1):
    GB.box((0.35, 0.35, 4.4), (GS.x + sx * 4.5, GS.y - 3.0, 2.2), STEEL); GB.box((0.35, 0.35, 4.4), (GS.x + sx * 4.5, GS.y + 3.0, 2.2), STEEL)
GB.box((11, 8, 0.6), (GS.x, GS.y, 4.7), smat("canopy", (0.92, 0.92, 0.94), ST)); GB.box((11.1, 8.1, 0.25), (GS.x, GS.y, 4.35), REDM)
for py in (-1.5, 1.5):
    GB.box((0.6, 1.0, 1.6), (GS.x + 1.0, GS.y + py, 0.8), smat("pump", (0.85, 0.15, 0.15), ST)); GB.box((0.5, 0.05, 0.35), (GS.x + 0.69, GS.y + py, 1.25), STR.glow("pumpscr", (0.3, 0.9, 0.4), 1.0))
GB.box((8, 6, 4), (GS.x - 9.5, GS.y, 2.0), smat("store", (0.85, 0.82, 0.7), ST))
GB.done()
STR.sign_text("GAS", 0.9, (0.85, 0.1, 0.12), (GS.x + 5.62, GS.y, 4.45), rz=math.pi / 2)
STEPH_CAR = STR.Car("stephcar", "suv", (0.15, 0.25, 0.55))
TRUCK = STR.Car("gtruck", "truck", (0.2, 0.45, 0.25))
TB = STR.Batch("hopper"); TB.box((2.1, 3.2, 1.9), (0, -1.5, 2.15), smat("hopperm", (0.2, 0.45, 0.25), ST)); TB.box((1.8, 0.3, 0.9), (0, -3.2, 1.35), INK)
TB.box((1.4, 0.4, 0.08), (0, -3.5, 0.55), STEEL)                       # the back step
HOP = TB.done(); HOP.parent = TRUCK.root
TRUCK_Y = 2.2                                          # the truck runs east along the cross street
SH1 = V(-40.0, -8.6)                                    # Steph shoots from the island edge, facing the road
T_REL1 = B["splash1"] - 0.95


# --- 2. porta potty on the east sidewalk, a few cones
PP = V(13.4, 48.0)                                     # clear of the lamp post at y=40
PB = STR.Batch("potty")
PB.box((1.3, 1.3, 2.3), (PP.x, PP.y, 1.15), smat("pottyb", (0.15, 0.45, 0.85), ST))
PB.box((1.4, 1.4, 0.12), (PP.x, PP.y, 2.36), smat("pottyroof", (0.92, 0.92, 0.95), ST))
PB.box((0.5, 0.5, 0.25), (PP.x, PP.y, 2.55), smat("vent", (0.92, 0.92, 0.95), ST))
PB.done()
DOORB = STR.Batch("pdoor"); DOORB.box((1.0, 0.06, 2.0), (0.5, 0, 1.05), smat("pottydoor", (0.1, 0.38, 0.75), ST)); DOOR = DOORB.done()
DOOR.location = (PP.x - 0.66, PP.y - 0.5, 0)              # hinge at the -y edge of the street-facing (-x) side; door spans +y
DOOR.rotation_euler = (0, 0, math.radians(90))
STR.sign_text("OCCUPIED", 0.09, (0.85, 0.1, 0.12), (PP.x - 0.72, PP.y + 0.05, 1.9), rz=-math.pi / 2)
for k, c in enumerate([V(11.6, 45.5), V(11.6, 50.5), V(11.4, 48.0)]):
    STR.traffic_cone((c.x, c.y, 0))
SH2 = V(4.5, 46.5)
T_REL2 = B["swish"] - 0.95

# --- 3. bus stop on the west sidewalk: shelter + bench
BS = V(-13.0, 70.0)
BB = STR.Batch("busstop")
BB.box((0.1, 4.0, 2.4), (BS.x - 0.9, BS.y, 1.2), smat("shelterglass", (0.55, 0.72, 0.85), ST, gloss=True))
BB.box((1.9, 4.2, 0.1), (BS.x, BS.y, 2.45), STEEL)
for sy in (-2, 2):
    BB.box((1.9, 0.08, 2.4), (BS.x, BS.y + sy, 1.2), smat("shelterglass", (0.55, 0.72, 0.85), ST, gloss=True))
BB.box((0.5, 2.6, 0.08), (BS.x - 0.3, BS.y, 0.48), smat("bench", (0.5, 0.3, 0.15), ST)); BB.box((0.08, 2.6, 0.4), (BS.x - 0.52, BS.y, 0.75), smat("bench", (0.5, 0.3, 0.15), ST))
BB.box((0.08, 0.08, 2.6), (BS.x + 0.9, BS.y + 2.6, 1.3), STEEL); BB.box((0.05, 0.6, 0.5), (BS.x + 0.9, BS.y + 2.6, 2.4), smat("busign", (0.1, 0.35, 0.75), ST))
BB.done()
STR.sign_text("BUS", 0.18, (0.97, 0.97, 0.97), (BS.x + 0.94, BS.y + 2.6, 2.33), rz=math.pi / 2)
PURSE = STR.Batch("purse"); PURSE.box((0.36, 0.18, 0.26), (0, 0, 0.13), smat("pursem", (0.65, 0.2, 0.45), ST)); PURSE.box((0.3, 0.13, 0.02), (0, 0, 0.27), INK)
PURSE.box((0.04, 0.02, 0.22), (-0.12, 0, 0.36), smat("pursem", (0.65, 0.2, 0.45), ST)); PURSE.box((0.04, 0.02, 0.22), (0.12, 0, 0.36), smat("pursem", (0.65, 0.2, 0.45), ST))
PURSE.box((0.28, 0.02, 0.04), (0, 0, 0.47), smat("pursem", (0.65, 0.2, 0.45), ST))
PURSEO = PURSE.done()
PURSE_HOME = BS + V(-0.25, -0.75, 0.52)
SH3 = V(-6.2, 64.0)
T_REL3 = B["bang"] - 0.95

# --- 4. hot air balloon over the suburbs
BAL = V(3.0, 210.0, 88.0)
ENV = ico("envelope", 7.0, (0, 0, 9.5), STR.glow("balloonm", (0.95, 0.35, 0.18), 0.9), None, 2); ENV.scale = (1, 1, 1.18)
ENV2 = ico("envband", 7.08, (0, 0, 9.5), STR.glow("balband", (0.98, 0.8, 0.15), 0.9), None, 2); ENV2.scale = (1, 1, 0.35)
ENV.visible_shadow = False; ENV2.visible_shadow = False
BKB = STR.Batch("basket"); BKB.box((1.6, 1.6, 0.7), (0, 0, 0.35), smat("wicker", (0.62, 0.42, 0.2), ST)); BKB.box((1.3, 1.3, 0.05), (0, 0, 0.7), INK)
for sx in (-1, 1):
    for sy in (-1, 1):
        BKB.box((0.04, 0.04, 3.4), (sx * 0.75, sy * 0.75, 2.7), INK)
BKB.cyl(0.25, 0.4, (0, 0, 4.2), smat("burner", (0.3, 0.3, 0.32), ST), seg=8)
BASKET = BKB.done()
FLAME = ico("flame", 0.35, (0, 0, 4.5), STR.glow("flamem", (1.0, 0.55, 0.1), 5.0), None, 1); FLAME.visible_shadow = False
for o in (ENV, ENV2, FLAME):
    o.parent = BASKET
SH4 = V(2.0, 186.0)
T_REL4 = B["splash2"] - 1.9

LNB = STR.Batch("footlines")                                       # a painted line right under his front foot at every spot
for c, f in ((SH1, 90), (SH2, 80), (SH3, 315), (SH4, 0)):
    LNB.box((2.2, 0.14, 0.012), (c.x, c.y, 0.032), LINEW, rz=-math.radians(f))
LNB.done()

# ================================================================ cast
steph = Goof("steph", 1.88, dict(jersey=(0.1, 0.3, 0.65), sleeves=False, trim=(0.98, 0.78, 0.15), number=30, shorts=(0.1, 0.3, 0.65), socks=(0.97, 0.97, 0.97), shoes=(0.98, 0.78, 0.15)),
             dict(skin=(0.72, 0.52, 0.38), hair=(0.06, 0.04, 0.03), hair_style="short", build=0.92, beard=(0.06, 0.04, 0.03), beard_style="stubble"),
             faces=("hyped", "smug", "determined", "shocked", "scared", "stare"))
gman = Goof("gman", 1.8, dict(jersey=(0.98, 0.55, 0.1), sleeves=True, trim=(0.85, 0.9, 0.3), pants=(0.25, 0.3, 0.4), shoes=(0.2, 0.15, 0.1)),
            dict(skin=(0.9, 0.72, 0.58), hair=(0.3, 0.2, 0.1), hair_style="short", beard=(0.3, 0.2, 0.1), beard_style="full", build=1.25), faces=("bored", "shocked", "stern"))
pdude = Goof("pdude", 1.78, dict(jersey=(0.95, 0.85, 0.2), sleeves=False, trim=(0.95, 0.5, 0.1), pants=(0.25, 0.3, 0.45), shoes=(0.4, 0.3, 0.2)),
             dict(skin=(0.55, 0.37, 0.25), hair=(0.05, 0.05, 0.05), hair_style="buzz", build=1.15, visor=(0.95, 0.85, 0.2)), faces=("stern", "shocked"))
granny = Goof("granny", 1.55, dict(jersey=(0.6, 0.75, 0.6), sleeves=True, trim=(0.95, 0.95, 0.95), pants=(0.45, 0.42, 0.55), shoes=(0.9, 0.9, 0.9)),
              dict(skin=(0.95, 0.82, 0.72), hair=(0.92, 0.92, 0.95), hair_style="bun", glasses=True, female=True, build=1.05), faces=("bored", "shocked", "stern"))
pilot = Goof("pilot", 1.75, dict(jersey=(0.55, 0.35, 0.2), sleeves=True, trim=(0.9, 0.85, 0.7), pants=(0.3, 0.3, 0.32), shoes=(0.2, 0.15, 0.1)),
             dict(skin=(0.95, 0.8, 0.7), hair=(0.85, 0.7, 0.4), hair_style="short", beard=(0.85, 0.7, 0.4), beard_style="full", glasses=True), faces=("bored", "hyped", "smug"))
PEOPLE = [steph, gman, pdude, granny, pilot]
REFT = goose_template("ref_tpl", ref=True)
GOOSE = hero_goose(REFT, "ref_goose")
RINGS = STR.honk_rings("honk", 3)
FLB = STR.Batch("flag"); FLB.ico(0.11, (0, 0, 0), YELM, sz=(1.2, 1.0, 0.6)); FLAG = FLB.done()
def make_bball(name):
    o = ico(name, 0.12, (0, -3000, -500), ORANGE, None, 2)
    for ang in (0, 90):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.121, minor_radius=0.005, location=(0, 0, 0))
        sm = bpy.context.object; sm.data.materials.append(INK); sm.parent = o; sm.rotation_euler = (0, math.radians(ang), 0)
    return o


BALL = make_bball("bball")
TRAILM = STR.glow("trail", (1.0, 0.6, 0.2), 3.0, alpha=0.6)
TRAIL = []
for k in range(12):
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
    kb.ico(0.045, (0, 0, 0), YEL); kb.ico(0.032, (0, 0.04, 0.035), YEL)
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
    park(GOOSE, BALL, POW, *POWS, *KOB, FLAG, BASKET)
    for o in TRAIL:
        o.location = (0, -3000, -500)
    for r in RINGS:
        r.scale = (0, 0, 0)
    STEPH_CAR.root.location = GS + V(1.0, -3.6, 0); STEPH_CAR.root.rotation_euler = (0, 0, 0)
    TRUCK.root.location = (0, -3000, 0); TRUCK.root.rotation_euler = (0, 0, -math.pi / 2)
    DOOR.rotation_euler = (0, 0, math.radians(90))
    PURSEO.location = PURSE_HOME; PURSEO.rotation_euler = (0, 0, 0)


# ---------------------------------------------------------------- Steph's jumper
def shot_pose(pos, face, t, t_rel, ex=None):
    """triple threat -> dip -> rise -> release at the top -> hold the follow-through -> land; returns the jump height"""
    a = t - t_rel
    z = 0.0
    if a < -0.6:
        kw = dict(armL=(45, 12), armR=(45, -2), elL=95, elR=95, crouch=0.04, lean=6)
    elif a < -0.25:
        k = ease((a + 0.6) / 0.35)
        kw = dict(armL=(lerp(45, 70, k), 12), armR=(lerp(45, 75, k), -2), elL=lerp(95, 110, k), elR=lerp(95, 115, k), crouch=lerp(0.04, 0.16, k), lean=lerp(6, 12, k))
    elif a < 0.0:
        k = ease((a + 0.25) / 0.25)
        z = 0.38 * k
        kw = dict(armL=(lerp(70, 135, k), lerp(12, -18, k)), armR=(lerp(75, 158, k), lerp(-2, 6, k)), elL=lerp(110, 55, k), elR=lerp(115, 20, k), crouch=lerp(0.16, 0.0, k), lean=lerp(12, -2, k))
    elif a < 0.35:
        k = a / 0.35
        z = 0.38 * (1 - k * k)
        kw = dict(armL=(135, -18), armR=(160, 6), elL=55, elR=8, crouch=0.0, lean=-2)
    elif a < 1.4:                                 # holds the follow-through (the goose neck)
        kw = dict(armL=(lerp(135, 40, clamp((a - 1.0) / 0.4)), -18), armR=(lerp(160, 40, clamp((a - 1.0) / 0.4)), 6), elL=40, elR=lerp(8, 70, clamp((a - 1.0) / 0.4)), crouch=0.0, lean=0)
    else:
        kw = dict(armL=(25, 8), armR=(25, 8), elL=50, elR=50, lean=0)
    steph.set_face(ex or ("determined" if a < 0.2 else "smug"))
    steph.pose(pos.x, pos.y, face, z=z, **kw)
    if z > 0:
        steph._z = 1.0
    WD.settle()
    return z


def release_point(pos, face, t_rel):
    shot_pose(pos, face, t_rel - 0.01, t_rel)
    p = (steph.hand_world("L") + steph.hand_world("R")) / 2 + V(0, 0, 0.18)
    return p


def arc(p0, p1, u, apex):
    top = max(p0.z, p1.z) + apex
    q = p0.lerp(p1, u)
    # a parabola through p0 and p1 whose peak is ~apex above the higher end
    h = top - (p0.z + (p1.z - p0.z) * u)
    q.z += 4 * h * u * (1 - u) * (1.0 if u < 1 else 0)
    return q


def steph_shot(t, pos, face, t_rel, target, dur, apex, ex=None):
    """full shot: pose, ball in hands before release, flight after, trail; returns (ball pos or None, in_flight)"""
    p0 = release_point(pos, face, t_rel)
    shot_pose(pos, face, t, t_rel, ex)
    a = t - t_rel
    if a < 0:
        hp = (steph.hand_world("L") + steph.hand_world("R")) / 2 + V(0, 0, 0.18 if a > -0.25 else 0.05)
        BALL.location = hp
        return hp, False
    u = a / dur
    if u >= 1:
        return None, False
    q = arc(p0, target(t_rel + dur), u, apex)
    BALL.location = q; BALL.rotation_euler = (-t * 14, 0, 0)
    for k, o in enumerate(TRAIL):
        uk = (a - (k + 1) * 0.02) / dur
        if uk < 0:
            o.location = (0, -3000, -500); continue
        o.location = arc(p0, target(t_rel + dur), uk, apex); s = 0.9 * (1 - k / len(TRAIL)); o.scale = (s, s, s)
    return q, True


def swish_ring(t, t0, p):
    """a little ring burst where the ball drops in"""
    impact(t, t0, p if t0 <= t < t0 + 0.2 else None, 1.2)


# ================================================================ shots
def s01_hook(t):
    reset(t)
    # Steph walking down the sidewalk spinning a ball on his finger, looking around for something to shoot at
    y = 14 + 1.2 * t
    steph.set_face("smug")
    steph.pose(-12.4, y, 0, armR=(20, 165), elR=10, armL=(20, 10), elL=30, **run_cycle(t, 6, 18))
    WD.settle()
    BALL.location = steph.hand_world("R") + V(0, 0, 0.16); BALL.rotation_euler = (0, 0, t * 25)
    hd = head_of(steph)
    if t < 3.4:
        cam(V(-10.9, y + 3.4, 1.5), hd + V(0, 0, -0.45), 28)
    else:
        cam(V(-11.2, y + 2.0, 1.8), hd + V(0, 0, 0.0), 30)


def truck_x(t):
    ts = B["splash1"]; xl = SH1.x + 1.5
    if t < ts:
        return xl - 9.0 * (ts - t)
    a = t - ts
    return xl + (9.0 * min(a, 1.2) - 9.0 * min(a, 1.2) ** 2 / 2.4)


def hopper_top(t):
    return V(truck_x(t) - 1.5, TRUCK_Y, 3.25)


def s02_truck(t):
    reset(t)
    TRUCK.root.location = (truck_x(t), TRUCK_Y, 0)
    # the garbage man rides the back step facing forward, then turns to Steph: WTF
    gp = V(truck_x(t) - 3.65, TRUCK_Y, 0.62)
    if t < B["gman"]:
        gman.set_face("bored")
        gman.pose(gp.x, gp.y, 90, z=gp.z, armL=(120, 10), armR=(120, -10), elL=40, elR=40)
    else:
        k = ease(clamp((t - B["gman"]) / 0.4))
        gman.set_face("shocked" if t < B["wtf1"] - 0.2 else "stern")
        gman.pose(gp.x, gp.y, lerp(90, 200, k), z=gp.z, armL=(lerp(120, 10, k), lerp(10, 140, k)), armR=(lerp(120, 10, k), lerp(-10, 140, k)), elL=30, elR=30, head=-8)
    gman._z = 1.0
    WD.settle()
    if t < B["gas"] + 0.9:                        # pumping gas, nozzle in the SUV
        steph.set_face("bored" if False else "stare")
        steph.pose(GS.x + 1.0 - 1.15, GS.y - 3.0, 90, armR=(70, 10), elR=40, armL=(20, 10), elL=30)
        BALL.location = (GS.x + 0.2, GS.y - 2.4, 0.13)
    else:
        # walks to the island edge with the ball, shoots
        k = clamp((t - (B["gas"] + 0.9)) / 0.9)
        if t < T_REL1 - 0.7:
            p = V(GS.x - 0.15, GS.y - 3.0).lerp(SH1, ease(k))
            steph.set_face("smug"); steph.pose(p.x, p.y, 15 if k > 0.6 else heading(SH1.x - (GS.x - 0.15), SH1.y - (GS.y - 3.0)), armL=(45, 12), armR=(45, -2), elL=95, elR=95, **run_cycle(t, 8, 22))
            WD.settle(); BALL.location = (steph.hand_world("L") + steph.hand_world("R")) / 2 + V(0, 0, 0.05)
        else:
            q, fl = steph_shot(t, SH1, 15, T_REL1, hopper_top, 0.95, 3.0)
            if q is None:                         # inside the hopper, riding along
                BALL.location = hopper_top(t) + V(0, 0, -0.6)
    swish_ring(t, B["splash1"], hopper_top(t) + V(0, 0, 0.2))
    if t < B["truck"] - 0.2:                      # at the pump
        cam(GS + V(-4.2, -6.4, 1.7), GS + V(-0.2, -3.0, 1.2), 28)
    elif t < B["splash1"] + 0.4:                  # the truck coming, Steph rising, the ball going over (from behind Steph)
        cam(SH1 + V(3.5, -4.0, 2.2), SH1 + V(-1.0, 6.0, 1.8), 24)
    elif t < B["gman"]:                           # SPLASH: on the hopper
        cam(hopper_top(t) + V(-7.0, -6.5, 0.2), hopper_top(t) + V(0, 0, -0.8), 26)
    else:                                         # the garbage man turns: what the fuck (all of him in frame)
        cam(gp + V(-3.4, -4.6, 1.2), gp + V(0, 0, 0.95), 26)


def s03_potty(t):
    reset(t)
    vent = V(PP.x, PP.y, 2.75)
    tl = T_REL2 + 0.95
    q, fl = steph_shot(t, SH2, 80, T_REL2, lambda _t: vent, 0.95, 2.6)
    if t < T_REL2 - 0.9:
        shot_pose(SH2, 80, T_REL2 - 1.5, T_REL2, "stare")
        BALL.location = (steph.hand_world("L") + steph.hand_world("R")) / 2 + V(0, 0, 0.05)
    if q is None and t >= tl:
        BALL.location = (0, -3000, -500)
    tb = B["busts"] - 0.15
    if t >= tb:                                    # the door flies open, the dude storms out holding the ball
        k = ease(clamp((t - tb) / 0.25))
        DOOR.rotation_euler = (0, 0, math.radians(90 + 105 * k))
        w = ease(clamp((t - tb) / 0.6))
        pd = V(PP.x - 0.2 - 1.3 * w, PP.y + 0.0)
        pdude.set_face("stern")
        pdude.pose(pd.x, pd.y, 270, armL=(10, 140), armR=(95, 20), elL=20, elR=10, lean=-6, **(run_cycle(t, 8, 18) if w < 1 else {}))
        WD.settle(); BALL.location = pdude.hand_world("R") + V(0, 0.0, 0.14)
    swish_ring(t, tl, vent + V(0, 0, 0.1))
    if t < B["somebody"] - 0.1:                   # Steph spots it
        cam(SH2 + V(-3.0, -6.5, 1.8), SH2.lerp(PP, 0.4) + V(0, 0, 1.3), 24)
    elif t < T_REL2 - 0.4:                        # *somebody's in there* (the potty, close, a little rock)
        cam(PP + V(-4.0, -2.4, 1.6), PP + V(0, 0, 1.3), 28)
    elif t < tl + 0.6:                            # the shot: wide, both of them
        cam(V(5.6, 37.0, 2.6), V(8.6, 47.4, 1.6), 22)
    elif t < tb:                                  # swish. silence.
        cam(PP + V(-3.6, -2.8, 2.6), PP + V(0, 0, 1.6), 26)
    else:                                         # WHO THE FUCK DID THAT (the whole dude in frame)
        cam(PP + V(-5.6, -1.6, 1.5), PP + V(-1.4, 0.0, 1.1), 26)


def s04_granny(t):
    reset(t)
    tl = T_REL3 + 0.95
    tgt = PURSE_HOME + V(0, 0, 0.22)
    if t < T_REL3 - 0.9:
        shot_pose(SH3, 315, T_REL3 - 1.5, T_REL3, "smug")
        BALL.location = (steph.hand_world("L") + steph.hand_world("R")) / 2 + V(0, 0, 0.05)
        q = None
    else:
        q = None
        if t < tl + 0.8:
            q, fl = steph_shot(t, SH3, 315, T_REL3, lambda _t: tgt, 0.95, 2.2)
    if t >= tl:
        BALL.location = (0, -3000, -500)           # in the purse
    gb = V(BS.x - 0.3, BS.y + 0.3)
    tw = tl + 0.8                                  # Steph struts over to celebrate; she gets up and goes to work
    if t < tw:
        granny.set_face("bored" if t < tl else "shocked")
        granny.pose(gb.x, gb.y, 90, z=0.5, legL=-85, legR=-85, knL=85, knR=85, armL=(25, 10), armR=(25, 10), elL=50, elR=50)
        granny._z = 1.0
        WD.settle(); granny.root.location += V(gb.x + 0.05, gb.y, 0.5) - granny.hips.matrix_world.translation; WD.settle()
    sp = BS + V(1.35, -0.9)
    if t >= tl + 0.8:
        k = ease(clamp((t - (tl + 0.8)) / 0.8))
        p = SH3.lerp(sp, k)
        whack = t > B["beats"] - 0.4
        if not whack:
            steph.set_face("smug")
            steph.pose(p.x, p.y, heading(sp.x - SH3.x, sp.y - SH3.y) if k < 1 else 135, armL=(10, 40), armR=(80, 30), elL=20, elR=60, **(run_cycle(t, 7, 16) if k < 1 else {}))
        else:                                       # cowering, arms over his head
            steph.set_face("scared")
            steph.pose(sp.x, sp.y, 135, crouch=0.22, lean=25, armL=(150, -20), armR=(150, 20), elL=110, elR=110, head=12)
        WD.settle()
        # granny: stands, grabs the purse, swings it at his head over and over
        gs = sp + V(-0.55, 0.62)
        if not whack:
            granny.set_face("stern")
            granny.pose(gs.x, gs.y, heading(sp.x - gs.x, sp.y - gs.y), armR=(30, 10), elR=60, armL=(20, 10), elL=40)
            WD.settle(); PURSEO.location = granny.hand_world("R") + V(0, 0, -0.45); PURSEO.rotation_euler = (0, 0, 0)
        else:
            a = t - (B["beats"] - 0.4)
            sw = math.sin(a * 9.0)
            granny.set_face("stern")
            granny.pose(gs.x, gs.y, heading(sp.x - gs.x, sp.y - gs.y), armR=(lerp(40, 165, 0.5 + 0.5 * sw), 10), elR=20, armL=(40, 20), elL=60, lean=8 + 6 * sw)
            WD.settle(); hr = granny.hand_world("R")
            PURSEO.location = hr + V(0, 0, -0.42); PURSEO.rotation_euler = (math.radians(30 * sw), 0, 0)
            for k2 in range(4):                     # a POW on every whack
                th = B["beats"] - 0.4 + (math.pi / 2 + k2 * TAU) / 9.0
                impact(t, th, head_of(steph) + V(0, 0, -0.1) if abs(t - th) < 0.2 else None, 0.9)
    if t < T_REL3 - 0.9:                          # grandma on the bench, purse wide open
        cam(BS + V(3.0, -2.8, 1.3), BS + V(-0.3, -0.4, 0.8), 26)
    elif t < tl + 0.8:                            # the shot (behind Steph, the bus stop in front)
        cam(SH3 + V(2.8, -3.2, 1.8), SH3.lerp(BS, 0.5) + V(0, 0, 1.2), 22)
    else:                                         # she beats the shit out of him (both, head to toe)
        cam(BS + V(2.4, 3.2, 1.5), BS + V(0.95, -0.55, 1.0), 28, amp=0.02 if t > B["beats"] - 0.4 else 0.0, t=t)


def s05_balloon(t):
    reset(t)
    sway = V(0.4 * math.sin(t * 0.7), 0, 0.3 * math.sin(t * 0.9))
    bp = BAL + sway
    BASKET.location = bp; BASKET.rotation_euler = (0, math.radians(3 * math.sin(t * 0.8)), 0)
    WD.settle()
    tl = T_REL4 + 1.9
    catch = bp + V(0, -0.3, 1.55)
    q, fl = steph_shot(t, SH4, 0, T_REL4, lambda _t: catch, 1.9, 12.0)
    pilot.set_face("bored" if t < tl - 0.3 else ("hyped" if t < B["fuckit"] else "smug"))
    if t < tl:
        pilot.pose(bp.x, bp.y + 0.1, 180, z=bp.z + 0.02, armL=(30, 10), armR=(70, 10), elL=40, elR=120)
    else:
        k = ease(clamp((t - tl) / 0.3))
        hold = t > B["fuckit"]
        pilot.pose(bp.x, bp.y + 0.1, 180, z=bp.z + 0.02, armL=(lerp(60, 150, 0 if hold else k), 10), armR=(lerp(60, 150, 0 if hold else k), -10),
                   elL=(70 if hold else 20), elR=(70 if hold else 20))
    pilot._z = 1.0
    WD.settle()
    if t >= tl:
        BALL.location = (pilot.hand_world("L") + pilot.hand_world("R")) / 2 + V(0, -0.05, 0.1)
    swish_ring(t, tl, catch)
    if t < B["feet300"] + 0.5:                    # the balloon, way up there
        cam(SH4 + V(1.0, -4.5, 0.5), (SH4 + V(0, 0, 1.5)).lerp(bp, 0.08), 16)
    elif t < tl - 0.5:                            # the shot, from behind him, everything up and away
        cam(SH4 + V(1.0, -5.5, 1.6), SH4.lerp(bp, 0.45) + V(0, 0, 0), 20)
    elif t < tl + 0.6:                            # in the basket
        cam(bp + V(2.6, -3.8, 2.5), bp + V(0, 0, 1.8), 26)
    else:                                         # fuck it, I'm keeping this
        cam(bp + V(1.4, -3.0, 2.4), bp + V(0, 0.1, 2.0), 28)


def s06_goose(t):
    reset(t)
    tg = B["goose"]
    steph.set_face("smug" if t < B["honk"] else ("shocked" if t < B["every"] else "stare"))
    steph.pose(SH4.x, SH4.y, 0, armL=(25, 10), armR=(25, 10), elL=40, elR=40, head=8 if B["looks"] < t < B["honk"] else 0)
    gp0 = SH4 + V(6.0, -5.0); gp1 = SH4 + V(0.75, 0.35)
    if t < tg:
        park(GOOSE)
    else:
        k = clamp((t - tg) / 1.8)
        p = gp0.lerp(gp1, ease(k))
        honk = (B["honk"] <= t < B["honk"] + 0.45) or (B["two"] <= t < B["two"] + 0.35)
        look_ = B["looks"] <= t < B["honk"]
        waddle(GOOSE, t, p.x, p.y, heading(gp1.x - gp0.x, gp1.y - gp0.y) if k < 1 else 245, 1.0 if k < 1 else 0.0, 0.8, honk=honk)
        if look_:
            GOOSE.rotation_euler.x = math.radians(14)          # head down, staring at his shoe
        if honk:
            t0 = B["honk"] if t < B["honk"] + 1 else B["two"]
            STR.honk(RINGS, t, t0, GOOSE.matrix_world @ V(0, 0.6, 1.0), (-0.8, 0.0, 0.3))
    a = t - (B["foot"] + 0.1)
    if a >= 0:                                    # the flag, at his foot
        WD.settle()
        st = GOOSE.matrix_world @ V(0, 0.4, 0.9); en = SH4 + V(0.15, 0.05, 0.07)
        u = clamp(a / 0.45)
        FLAG.location = st.lerp(en, u) + V(0, 0, 0.6 * math.sin(math.pi * u)); FLAG.rotation_euler = (a * 6 if u < 1 else 0, 0, a * 3 if u < 1 else 0)
    if t < tg + 1.0:                              # the ref waddles in
        cam(SH4 + V(-3.2, 4.2, 1.5), SH4 + V(1.5, -1.0, 0.9), 24)
    elif t < B["honk"] - 0.05:                    # he looks at Steph's feet (low, the line under his shoe)
        cam(SH4 + V(-1.4, 2.2, 0.5), SH4 + V(0.3, 0.1, 0.3), 26)
    elif t < B["every"]:                          # HONK. FOOT ON THE LINE.
        cam(SH4 + V(-2.2, 3.4, 1.3), SH4 + V(0.4, 0.2, 1.0), 26, amp=0.03 if t < B["honk"] + 0.5 else 0.0, t=t)
    else:                                         # every single one of them: Steph, devastated
        hd = head_of(steph)
        cam(hd + V(-0.4, 2.2, -0.1), hd + V(0, 0, -0.25), 30)


SHOTS = [
    ("s01_hook", 0.0, B["s02"], s01_hook, False),
    ("s02_truck", B["s02"], B["s03"], s02_truck, False),
    ("s03_potty", B["s03"], B["s04"], s03_potty, False),
    ("s04_granny", B["s04"], B["s05"], s04_granny, False),
    ("s05_balloon", B["s05"], B["s06"], s05_balloon, False),
    ("s06_goose", B["s06"], DUR, s06_goose, False),
]

if __name__ == "__main__":
    run(SHOTS, DUR)
