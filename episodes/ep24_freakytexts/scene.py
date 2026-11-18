"""Ep24: What if the NFL could review your freaky texts?  A kitchen built on the sideline of the football set: Tyler and
Grandma side by side at the table, a pantry, a back wall that folds down onto a packed stadium with a Jumbotron.
A striped ref, two red challenge flags, a bowl of cereal, a plate of tater tots, a phone.
python3 scene.py chunk|multi|times|plan ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="field")
from goof import *
from field import *
import street as STR
import world as WD
from mathutils import Matrix, Euler
import random as _rnd
TAU = 2 * math.pi

TM = json.load(open(os.path.join(HERE, "timing.json")))
DUR = TM[-1]["end"] + 0.6
B = json.load(open(os.path.join(HERE, "beats.json")))
WD.CAM.data.clip_end = 3000
WD.ball.hide_render = True
ST = "slab"
_R = _rnd.Random(24)
build_field(endzone=(0.05, 0.15, 0.4), crowd_cols=[(0.05, 0.15, 0.4), (0.95, 0.95, 0.95), (0.85, 0.15, 0.15), (0.98, 0.75, 0.1), (0.2, 0.2, 0.22)])
build_crowd_field(rows=14, density=float(os.environ.get("CROWD", "0.7")))
for _o in bpy.data.objects:                                # tone the stadium sun down a touch (the farm renders bright)
    if _o.type == "LIGHT" and _o.data.type == "SUN":
        _o.data.energy = 2.4
if bpy.context.scene.render.engine == "BLENDER_EEVEE":      # the render farm is EEVEE (+0.35 exposure by default): an
    bpy.context.scene.view_settings.exposure = float(os.environ.get("EXPO", "0.0"))     # open-roofed sunny kitchen blows out
    bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value = float(os.environ.get("WSTR", "0.35"))   # no sky leaking through the ceiling
INK = smat("ink", (0.02, 0.02, 0.025), ST)
WHT = smat("white", (0.95, 0.95, 0.95), ST)
FLAGR = smat("flagred", (0.9, 0.08, 0.1), ST)
STEEL = smat("steel", (0.62, 0.64, 0.68), ST, gloss=True)


def V(x, y, z=0.0):
    return Vector((x, y, z))


# ================================================================ the kitchen (on the field, its back wall facing midfield)
K = V(-19.0, 0.0)                                         # table centre
BACKX = K.x + 2.1                                         # the back wall (the one that folds down onto the stadium)
ROOM_Y = 3.4
KB = STR.Batch("kitchen")
FLOOR = smat("kfloor", (0.75, 0.62, 0.45), ST); WALLK = smat("kwall", (0.93, 0.85, 0.66), ST); TRIMK = smat("ktrim", (0.98, 0.96, 0.9), ST)
CAB = smat("cabinet", (0.55, 0.38, 0.24), ST); CTOP = smat("ctop", (0.86, 0.86, 0.84), ST)
for i in range(8):
    for j in range(9):
        KB.box((0.9, 0.9, 0.03), (K.x - 4.0 + i * 0.9 + 0.45, K.y - 3.6 + j * 0.9 + 0.45, 0.02), FLOOR if (i + j) % 2 else smat("kfloor2", (0.68, 0.55, 0.4), ST))
for sy in (-1, 1):                                        # side walls (left one has the pantry door gap)
    if sy > 0:
        KB.box((3.4, 0.2, 3.0), (K.x - 2.6, K.y + sy * ROOM_Y, 1.5), WALLK)
        KB.box((1.1, 0.2, 3.0), (K.x + 1.55, K.y + sy * ROOM_Y, 1.5), WALLK)
        KB.box((1.0, 0.2, 0.75), (K.x + 0.5, K.y + sy * ROOM_Y, 2.62), WALLK)
    else:
        KB.box((6.2, 0.2, 3.0), (K.x - 1.0, K.y + sy * ROOM_Y, 1.5), WALLK)
KB.box((6.4, 7.0, 0.2), (K.x - 1.0, K.y, 3.1), smat("kceil", (0.92, 0.9, 0.86), ST))
# counters + fridge along the right wall
KB.box((3.2, 0.7, 0.92), (K.x - 2.4, K.y - ROOM_Y + 0.45, 0.46), CAB); KB.box((3.3, 0.75, 0.05), (K.x - 2.4, K.y - ROOM_Y + 0.45, 0.94), CTOP)
KB.box((3.2, 0.4, 0.8), (K.x - 2.4, K.y - ROOM_Y + 0.3, 2.2), CAB)
KB.box((0.95, 0.8, 2.0), (K.x - 0.25, K.y - ROOM_Y + 0.5, 1.0), smat("fridge", (0.86, 0.87, 0.9), ST, gloss=True))
KB.box((0.04, 0.05, 0.5), (K.x - 0.7, K.y - ROOM_Y + 0.92, 1.3), STEEL)
# the table + chairs
TBL = smat("table", (0.6, 0.42, 0.26), ST)
KB.box((1.0, 2.0, 0.06), (K.x, K.y, 0.76), TBL)
for sx in (-1, 1):
    for sy in (-1, 1):
        KB.box((0.07, 0.07, 0.74), (K.x + sx * 0.42, K.y + sy * 0.9, 0.37), TBL)
KB.box((0.9, 1.8, 0.01), (K.x, K.y, 0.795), smat("placemat", (0.85, 0.3, 0.25), ST))
CHAIRM = smat("chair", (0.45, 0.3, 0.18), ST)


def chair(b, x, y, face=90):
    a = math.radians(face)
    b.box((0.45, 0.45, 0.05), (x, y, 0.47), CHAIRM)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box((0.04, 0.04, 0.47), (x + sx * 0.19, y + sy * 0.19, 0.23), CHAIRM)
    bx = x + 0.21 * math.sin(a); by = y + 0.21 * math.cos(a)
    b.box((0.05 if abs(math.sin(a)) > 0.5 else 0.45, 0.45 if abs(math.sin(a)) > 0.5 else 0.05, 0.5), (bx, by, 0.75), CHAIRM)


TY_SEAT = V(K.x + 0.75, K.y + 0.33)                       # Tyler (left of frame from the camera) and Grandma, shoulder to shoulder
GM_SEAT = V(K.x + 0.75, K.y - 0.33)
chair(KB, TY_SEAT.x, TY_SEAT.y); chair(KB, GM_SEAT.x, GM_SEAT.y)
KB.done().visible_shadow = False
KITCH = [o for o in bpy.data.objects if o.name.startswith("kitchen")]
# the ref's chair (pulled out at the end): its own object
RCB = STR.Batch("refchair"); chair(RCB, 0, 0, 90); REFCHAIR = RCB.done()
RCHAIR_HOME = V(K.x - 0.15, K.y - 1.45)
STR.sign_text("CHALLENGE", 0.001, (0, 0, 0), (0, -3000, 0))
# the back wall: its own object, hinged at the floor on the stadium side
BWB = STR.Batch("backwall")
BWB.box((0.2, 2 * ROOM_Y + 0.2, 3.0), (0, 0, 1.5), WALLK)
BWB.box((0.05, 1.4, 1.0), (-0.12, 0.9, 1.7), smat("window", (0.55, 0.75, 0.9), ST, gloss=True))
BWB.box((0.05, 1.5, 0.08), (-0.14, 0.9, 2.22), TRIMK); BWB.box((0.05, 1.5, 0.08), (-0.14, 0.9, 1.18), TRIMK)
BWB.cyl(0.25, 0.05, (-0.13, -1.3, 2.2), smat("clock", (0.97, 0.97, 0.95), ST), seg=16, rot=(0, math.pi / 2, 0))
BWB.box((0.05, 0.02, 0.17), (-0.16, -1.3, 2.27), INK); BWB.box((0.05, 0.12, 0.02), (-0.16, -1.25, 2.2), INK)
BWB.box((0.05, 1.0, 0.7), (-0.12, -1.5, 1.3), smat("calendar", (0.97, 0.94, 0.85), ST))
BACKWALL = BWB.done(); BACKWALL.visible_shadow = False
BACKWALL.location = (BACKX + 0.1, K.y, 0)
BACKWALL.rotation_mode = "XYZ"
# hinge: rotate about the y axis through the wall's base, falling toward +x
# (location = base point, the wall built with its base at z 0 and centred on x 0 -> rotate about y)
STR.sign_text("BLESS THIS MESS", 0.12, (0.4, 0.25, 0.15), (-0.13, 0.9, 2.55), rz=-math.pi / 2).parent = BACKWALL
PANTRY_HINGE = V(K.x + 0.0, K.y + ROOM_Y - 0.1)
PNB = STR.Batch("pantrybox")                               # the pantry closet behind the door: shelves, cans, cereal boxes
PNB.box((1.4, 0.15, 3.0), (K.x + 0.5, K.y + ROOM_Y + 1.35, 1.5), WALLK)
for sx in (-1, 1):
    PNB.box((0.15, 1.4, 3.0), (K.x + 0.5 + sx * 0.7, K.y + ROOM_Y + 0.7, 1.5), WALLK)
for k in range(4):
    PNB.box((1.2, 0.5, 0.04), (K.x + 0.5, K.y + ROOM_Y + 1.0, 0.6 + k * 0.5), CAB)
    for j in range(4):
        PNB.box((0.16, 0.12, 0.26), (K.x + 0.1 + j * 0.27, K.y + ROOM_Y + 1.05, 0.75 + k * 0.5), smat("box%d" % ((j + k) % 4), [(0.9, 0.3, 0.2), (0.95, 0.75, 0.2), (0.3, 0.55, 0.85), (0.4, 0.7, 0.35)][(j + k) % 4], ST))
PNB.box((1.4, 1.4, 0.1), (K.x + 0.5, K.y + ROOM_Y + 0.7, 3.05), smat("kceil", (0.92, 0.9, 0.86), ST))
PNB.done().visible_shadow = False
PDB = STR.Batch("pantrydoor"); PDB.box((1.0, 0.06, 2.2), (0.5, 0, 1.1), smat("pdoor", (0.98, 0.96, 0.9), ST)); PDB.ico(0.04, (0.88, -0.06, 1.05), STEEL)
PDOOR = PDB.done(); PDOOR.location = PANTRY_HINGE
STR.sign_text("PANTRY", 0.12, (0.4, 0.25, 0.15), (0.5, -0.04, 1.9), rz=0).parent = PDOOR
# Jumbotron over the far stands, facing the kitchen
JB = V(HW + 22.0, 0.0, 18.0)
JTB = STR.Batch("jumbotron"); JTB.box((1.2, 22, 13), (0, 0, 0), INK)
for sy in (-1, 1):
    JTB.box((0.8, 0.8, 18), (0.3, sy * 9, -9 - 6.5), STEEL)
JUMBO = JTB.done(); JUMBO.location = JB
JSCR = STR.Batch("jscreen"); JSCR.box((0.1, 20.5, 11.5), (0, 0, 0), STR.glow("jscr", (0.12, 0.2, 0.5), 1.4)); JSCR = JSCR.done(); JSCR.location = JB + V(-0.65, 0, 0)
STR.sign_text("INSTANT REPLAY", 1.9, (0.98, 0.82, 0.12), (JB.x - 0.75, JB.y, JB.z + 3.3), rz=-math.pi / 2)
STR.sign_text("UNDER REVIEW", 1.4, (0.97, 0.97, 0.97), (JB.x - 0.75, JB.y, JB.z - 3.8), rz=-math.pi / 2)

# props: cereal bowl (milk + loops), a spoon, tater tots, Tyler's phone, the ref's phone, two flags
BOWL_P = V(K.x - 0.12, TY_SEAT.y + 0.05, 0.8)
BWL = STR.Batch("bowl"); BWL.cyl(0.13, 0.09, (0, 0, 0.045), smat("bowlm", (0.2, 0.45, 0.8), ST), seg=14, r2=0.1)
BWL.cyl(0.115, 0.01, (0, 0, 0.085), smat("milk", (0.97, 0.96, 0.92), ST), seg=14)
for k in range(9):
    a = k * 0.7; r = 0.07 * ((k * 37) % 10) / 10
    BWL.ico(0.018, (r * math.cos(a), r * math.sin(a), 0.093), smat("loop%d" % (k % 3), [(0.95, 0.6, 0.1), (0.9, 0.2, 0.25), (0.3, 0.7, 0.3)][k % 3], ST))
BWL.box((0.02, 0.18, 0.01), (0.07, 0.03, 0.12), STEEL, rx=0.6)
BOWL = BWL.done(); BOWL.location = BOWL_P
PLATE_P = V(K.x - 0.12, GM_SEAT.y - 0.05, 0.8)
PLB = STR.Batch("plate"); PLB.cyl(0.15, 0.015, (0, 0, 0.008), WHT, seg=16)
TOTM = smat("tot", (0.85, 0.62, 0.25), ST)
for k in range(8):
    a = k * TAU / 8 + 0.2
    PLB.cyl(0.022, 0.04, (0.07 * math.cos(a), 0.07 * math.sin(a), 0.03), TOTM, seg=8, rot=(math.pi / 2, 0, a))
PLATE = PLB.done(); PLATE.location = PLATE_P
TOT = cyl(0.022, 0.04, (0, -3000, -500), TOTM, None, 8); TOT.rotation_euler = (math.pi / 2, 0, 0)
TOT_HOME = PLATE_P + V(0.0, 0.0, 0.04)
PHB = STR.Batch("phone"); PHB.box((0.075, 0.012, 0.15), (0, 0, 0), INK); PHB.box((0.066, 0.004, 0.135), (0, -0.008, 0), STR.glow("phscr", (0.65, 0.8, 1.0), 1.5))
PHONE = PHB.done(); PHONE.visible_shadow = False
RPB = STR.Batch("refphone"); RPB.box((0.075, 0.012, 0.15), (0, 0, 0), INK); RPB.box((0.066, 0.004, 0.135), (0, -0.008, 0), STR.glow("rphscr", (1.0, 0.55, 0.75), 2.2))
RPHONE = RPB.done(); RPHONE.visible_shadow = False


def make_flag(name):
    fb = STR.Batch(name)
    fb.box((0.34, 0.26, 0.02), (0, 0, 0), FLAGR); fb.ico(0.05, (0, 0, -0.02), smat("flagweight", (0.15, 0.15, 0.15), ST))
    o = fb.done(); o.visible_shadow = False; return o


FLAG1 = make_flag("flag1"); FLAG2 = make_flag("flag2")
MILK = []
for k in range(18):
    o = ico(f"milk{k}", 0.025, (0, -3000, -500), smat("milkd", (0.97, 0.96, 0.92), ST), None, 1); o.visible_shadow = False
    MILK.append((o, V(_R.uniform(-1.2, 1.2), _R.uniform(-1.2, 1.2), _R.uniform(1.5, 3.2))))

# ================================================================ cast
tyler = Goof("tyler", 1.78, dict(jersey=(0.55, 0.57, 0.6), sleeves=True, trim=(0.4, 0.42, 0.45), pants=(0.2, 0.25, 0.4), shoes=(0.95, 0.95, 0.95)),
             dict(skin=(0.93, 0.78, 0.65), hair=(0.35, 0.22, 0.12), hair_style="flat", build=0.95), faces=("smug", "shocked", "scared", "stare", "hyped", "sad"))
granny = Goof("granny", 1.6, dict(jersey=(0.55, 0.28, 0.6), sleeves=True, trim=(0.95, 0.9, 0.95), pants=(0.4, 0.38, 0.48), shoes=(0.9, 0.9, 0.9)),
              dict(skin=(0.95, 0.82, 0.72), hair=(0.93, 0.93, 0.96), hair_style="bun", glasses=True, female=True, build=1.2),
              faces=("stare", "smug", "stern", "hyped", "shocked"))
ref = Goof("ref", 1.85, dict(stripes=True, sleeves=True, pants=(0.95, 0.95, 0.95), shoes=(0.05, 0.05, 0.06)),
           dict(skin=(0.6, 0.42, 0.3), hair=(0.12, 0.1, 0.08), hair_style="buzz", build=1.15, beard=(0.25, 0.22, 0.2), beard_style="goatee"),
           faces=("stern", "stare", "shocked", "smug", "hyped"))
rs = ref.s
RCAP = STR.Batch("refcap"); RCAP.cyl(0.215 * rs, 0.12 * rs, (0, 0, 0.6 * rs), WHT, seg=12); RCAP.box((0.3 * rs, 0.16 * rs, 0.02 * rs), (0, 0.24 * rs, 0.56 * rs), WHT)
RCAPO = RCAP.done(); RCAPO.parent = ref.neck
HSB = STR.Batch("headset")
HSB.box((0.04 * rs, 0.06 * rs, 0.42 * rs), (0, 0, 0), INK)
for sx in (-1, 1):
    HSB.ico(0.07 * rs, (sx * 0.0, 0, 0), INK)
HSB.box((0.2 * rs, 0.02 * rs, 0.02 * rs), (0.0, 0.1 * rs, -0.18 * rs), INK, rz=0.3)
HEADSET = HSB.done()
HS_LOCAL = Matrix.Translation((0.235 * rs, 0.0, 0.38 * rs)) @ Matrix.Rotation(0, 4, "Z")
PEOPLE = [tyler, granny, ref]


# ================================================================ helpers
def park(*os_):
    for o in os_:
        o.location = (0, -3000, -500)


def cam(pos, tgt, lens, amp=0.0, t=0.0):
    p, q = Vector(pos), Vector(tgt)
    if amp > 0:
        p += Vector((math.sin(t * 17.1), math.sin(t * 13.3 + 1.0), math.sin(t * 19.7 + 2.0))) * amp
        q += Vector((math.sin(t * 11.3 + 0.5), math.sin(t * 15.9 + 1.5), math.sin(t * 9.7 + 2.5))) * amp * 1.5
    look(tuple(p), tuple(q), lens)


def head_of(g):
    WD.settle()
    return g.neck.matrix_world.translation + Vector((0, 0, 0.3 * g.s))


def seat_hips(g, x, y, z):
    WD.settle()
    h = g.hips.matrix_world.translation
    g.root.location += Vector((x, y, z)) - h
    g._z = 1.0
    WD.settle()


def sit(g, p, face, ex=None, lean=0, armL=(25, 15), armR=(25, 15), elL=40, elR=40, head=0, seat_z=0.6):
    if ex:
        g.set_face(ex)
    g.pose(p.x, p.y, face, z=0.5, legL=-85, legR=-85, knL=85, knR=85, lean=lean, armL=armL, armR=armR, elL=elL, elR=elR, head=head)
    seat_hips(g, p.x, p.y, seat_z)


def heading(dx, dy):
    return math.degrees(math.atan2(dx, dy))


def arc(p0, p1, u, h):
    return p0.lerp(p1, u) + V(0, 0, 4 * h * u * (1 - u))


def flag_flight(o, t, t0, t1, p0, p1, h=0.9):
    """a thrown flag: tumbling arc from p0 at t0 to p1 at t1, then lying flat"""
    if t < t0:
        park(o); return False
    u = clamp((t - t0) / (t1 - t0))
    o.location = arc(p0, p1, u, h)
    o.rotation_euler = (u * 9.0 if u < 1 else 0.0, u * 4.0 if u < 1 else 0.0, u * 3.0)
    return u >= 1


def splash(t, t0, p):
    for o, v in MILK:
        a = t - t0
        if a < 0 or a > 0.8:
            o.location = (0, -3000, -500); continue
        q = p + v * a * 0.6 + V(0, 0, -4.9 * a * a)
        if q.z < 0.8:
            o.location = (0, -3000, -500); continue
        o.location = q


def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0)
    park(FLAG1, FLAG2, TOT, RPHONE)
    BACKWALL.rotation_euler = (0, 0, 0)
    PDOOR.rotation_euler = (0, 0, 0)
    REFCHAIR.location = RCHAIR_HOME; REFCHAIR.rotation_euler = (0, 0, 0)
    HEADSET.parent = None
    splash(t, -99, V(0, 0, 0))


# ---------------------------------------------------------------- the pieces everyone shares
FACE_CAM = 270                                            # Tyler + Grandma face -x (toward the camera side)
REF_SPOT = V(K.x - 0.25, K.y + 1.55)                      # where the ref stands to rule (end of the table, by the pantry)
T_FLAG1 = B["flag1"]                                      # the throw from the pantry
T_LAND1 = B["cereal"]
T_WALL = B["wall"]


def wall(t):
    u = clamp((t - T_WALL) / 1.3)
    k = u * u                                              # falls like a slab: slow start, fast slam
    BACKWALL.rotation_euler = (0, math.radians(90 * k), 0)
    return u


def tyler_phone_pose(t, ex="smug", tap=0.0):
    """both hands on the phone in front of his chest, thumb tapping"""
    sit(tyler, TY_SEAT, FACE_CAM, ex, lean=8, armL=(60, -12), armR=(60, 12), elL=95 + 5 * tap, elR=95, head=-12)
    WD.settle()
    c = (tyler.hand_world("L") + tyler.hand_world("R")) / 2
    PHONE.matrix_world = Matrix.Translation(c + V(-0.03, 0, 0.06)) @ Euler((math.radians(-20), 0, math.radians(90)), "XYZ").to_matrix().to_4x4()


def granny_peek(t, ex="stare", lean=22):
    """leaning in shoulder to shoulder, reading the screen over her glasses"""
    sit(granny, GM_SEAT, FACE_CAM + 22, ex, lean=lean, armL=(30, 10), armR=(30, 10), elL=70, elR=70, head=-14)


def flag1(t, p_from):
    land = BOWL_P + V(0, 0, 0.11)
    done = flag_flight(FLAG1, t, T_FLAG1, T_LAND1, p_from, land, 0.9)
    if done:
        FLAG1.location = land; FLAG1.rotation_euler = (math.radians(8), 0, 0.4)
    splash(t, T_LAND1, land)


PANTRY_THROW = PANTRY_HINGE + V(0.6, -0.4, 1.6)


# ================================================================ shots
def s01_text(t):
    reset(t)
    tap = 1.0 if (B["come"] - 0.3 <= t < B["send"] and (t * 8) % 1 < 0.5) else 0.0
    tyler_phone_pose(t, "smug" if t < T_LAND1 else "shocked", tap)
    granny_peek(t, "stare")
    if t >= T_FLAG1 - 0.4:                                # the pantry door cracks, a striped arm flings the flag
        k = ease(clamp((t - (T_FLAG1 - 0.4)) / 0.3)) * (1 - ease(clamp((t - (T_FLAG1 + 0.6)) / 0.3)))
        PDOOR.rotation_euler = (0, 0, math.radians(-35 * k))
    flag1(t, PANTRY_THROW)
    if t < B["send"] + 0.4:                               # insert: the thumb, the phone (the text is a crisp overlay)
        WD.settle(); c = PHONE.matrix_world.translation
        hd = head_of(tyler)
        cam(hd + V(-0.28, 0.0, -0.12), c + V(0, 0, -0.02), 34)
    elif t < B["font"] + 0.3:                             # pull back: Grandma is RIGHT there, reading over her glasses
        u = ease(clamp((t - (B["send"] + 0.4)) / 2.4))
        WD.settle(); c = PHONE.matrix_world.translation
        cam(vlerp(c + V(-0.7, 0.1, 0.3), V(K.x - 2.4, K.y + 0.0, 1.45), u), V(K.x + 0.6, K.y, 1.05), lerp(34, 28, u))
    else:                                                 # the flag: from the pantry, into the cereal (wide, sees both ends)
        cam(V(K.x - 2.9, K.y - 1.4, 1.6), V(K.x + 0.2, K.y + 1.0, 1.0), 24, amp=0.03 if t > T_LAND1 else 0.0, t=t)


def ref_walk(t, t0, t1, p0, p1):
    u = clamp((t - t0) / (t1 - t0))
    p = p0.lerp(p1, ease(u))
    return p, u


def s02_ref(t):
    reset(t)
    flag1(t, PANTRY_THROW)
    tyler_phone_pose(t, "shocked" if t < T_WALL else "scared")
    granny_peek(t, "stare" if t < T_WALL else "shocked", lean=10)
    # the ref steps out of the pantry, walks to the end of the table, points at Tyler, announces
    tp = B["pantry"] - 0.4
    k = ease(clamp((t - tp) / 0.4))
    PDOOR.rotation_euler = (0, 0, math.radians(-95 * k))
    p0 = PANTRY_HINGE + V(0.5, 0.6); p1 = REF_SPOT
    p, u = ref_walk(t, tp + 0.2, tp + 1.4, p0, p1)
    ref.set_face("stern")
    if u < 1:
        ref.pose(p.x, p.y, heading(p1.x - p0.x, p1.y - p0.y), armL=(10, 10), armR=(10, 10), elL=20, elR=20, **run_cycle(t, 7, 18))
    elif t < B["challenging"] - 0.1:                      # points at Tyler
        ref.pose(p.x, p.y, 150, armR=(90, 5), elR=5, armL=(15, 10), elL=20)
    else:                                                 # the announcement: hand on the headset mic, other arm out
        ref.pose(p.x, p.y, 230, armR=(160, 10), elR=140, armL=(80, -40), elL=10, head=-4)
    WD.settle()
    HEADSET.matrix_world = ref.neck.matrix_world @ HS_LOCAL
    wall(t)
    if t < B["pantry"] + 1.2:                             # the ref steps out of the pantry
        cam(V(K.x - 2.6, K.y - 0.6, 1.5), V(K.x + 0.1, K.y + 2.2, 1.25), 26)
    elif t < T_WALL - 0.15:                               # the ruling: on the ref
        hd = head_of(ref)
        cam(hd + V(-1.8, -1.2, -0.25), hd + V(0, 0, -0.35), 30)
    else:                                                 # THE WALL FOLDS DOWN: one wide shot, the whole stadium behind them
        u = ease(clamp((t - T_WALL) / 2.5))
        cam(vlerp(V(K.x - 3.2, K.y - 0.2, 1.05), V(K.x - 4.0, K.y - 0.3, 1.15), u), V(K.x + 2.5, K.y, 1.5 + 0.8 * u), lerp(24, 20, u))


# ---- the replay: an overhead re-staging of the send, with a painted sideline down the middle of the table
SIDELINE = STR.Batch("sideline"); SIDELINE.box((1.0, 0.035, 0.004), (0, 0, 0), smat("paintline", (0.98, 0.98, 0.98), ST)); SIDELINE = SIDELINE.done()
SIDELINE_P = V(K.x, K.y + 0.03, 0.8)
REPLAY_T0 = B["jumbo"]
REPLAY_SLOW = B["elbow"]                                  # the elbow crossing lands at this (voice) time


def replay_clock(t):
    """voice time -> replay action (0 = start, 1 = grab done); slowed near the elbow"""
    t_fr = B["hitsend"] - 0.2                               # slow push to the moment, then a freeze-frame on the elbow
    return 0.5 * clamp((t - REPLAY_T0) / (t_fr - REPLAY_T0)) ** 0.8


def granny_reach(r):
    """r 0..1: reaches across Tyler for a tater tot on his side; returns her hand"""
    k = math.sin(math.pi * r) if r < 1 else 0.0
    sit(granny, GM_SEAT, FACE_CAM + lerp(22, 10, k), "smug", lean=lerp(10, 14, k), armR=(lerp(30, 62, k), lerp(10, 78, k)), elR=lerp(70, 5, k),
        armL=(30, 10), elL=70, head=-10)
    WD.settle()
    return granny.hand_world("R")


TOT_SIDE = granny_reach(0.5) + V(0, 0, -0.04)             # the tot she steals sits right where her fingers land, Tyler's side of the line
TOT_SIDE.z = max(TOT_SIDE.z, 0.82)
WD.settle()
SIDELINE_P.y = granny.limbs["R"]["el"].matrix_world.translation.y - 0.07     # the painted sideline sits just under her elbow: it's over the line


def s03_replay(t):
    reset(t)
    BACKWALL.rotation_euler = (0, math.radians(90), 0)
    in_replay = t < B["tylersays"] or B["elbow"] - 0.1 <= t   # back to the frozen replay for "her elbow was in bounds"
    if in_replay:                                          # the overhead replay
        r = replay_clock(t)
        SIDELINE.location = SIDELINE_P
        tap = 1.0 if 0.35 < r < 0.55 else 0.0
        tyler_phone_pose(t, "smug", tap)
        h = granny_reach(r)
        if r < 0.5:
            TOT.location = TOT_SIDE
        else:
            TOT.location = h + V(0, 0, -0.03) if r < 0.98 else PLATE_P + V(0.03, 0.02, 0.04)
        BOWL.location = (0, -3000, -500)
        cam(V(K.x - 0.15, K.y, 2.85), V(K.x + 0.45, K.y + 0.0, 0.9), 26)
        WD.CAM.rotation_mode = "XYZ"
        return
    SIDELINE.location = (0, -3000, -500)
    BOWL.location = BOWL_P
    FLAG1.location = BOWL_P + V(0, 0, 0.11); FLAG1.rotation_euler = (math.radians(8), 0, 0.4)
    ref.set_face("stern")
    if t < B["points"] - 0.1:                             # "she was outside the frame"
        sit(tyler, TY_SEAT, FACE_CAM - 25, "scared", lean=4, armL=(40, 40), armR=(40, 40), elL=60, elR=60)
        WD.settle(); c = (tyler.hand_world("L") + tyler.hand_world("R")) / 2
        PHONE.matrix_world = Matrix.Translation(tyler.hand_world("R") + V(0, 0, 0.05)) @ Euler((0, 0, math.radians(90)), "XYZ").to_matrix().to_4x4()
        granny_peek(t, "smug", lean=4)
        ref.pose(REF_SPOT.x, REF_SPOT.y, 200, armL=(10, 20), armR=(10, 20), elL=90, elR=90)
        hd = head_of(tyler)
        cam(hd + V(-1.7, -0.6, -0.2), hd + V(0, 0, -0.3), 30)
    else:                                                 # "her elbow was in bounds": the ref points at the Jumbotron
        tyler_phone_pose(t, "sad")
        granny_peek(t, "smug", lean=4)
        ref.pose(REF_SPOT.x, REF_SPOT.y, 100, armR=(150, 5), elR=5, armL=(10, 10), elL=20)
        WD.settle()
        cam(V(K.x - 3.2, K.y + 2.6, 1.2), V(K.x + 3.0, K.y - 1.5, 2.2), 22)
    WD.settle()
    HEADSET.matrix_world = ref.neck.matrix_world @ HS_LOCAL


def s04_linda(t):
    reset(t)
    BACKWALL.rotation_euler = (0, math.radians(90), 0)
    FLAG1.location = BOWL_P + V(0, 0, 0.11); FLAG1.rotation_euler = (math.radians(8), 0, 0.4)
    tg = B["grabs"]
    # Grandma grabs the phone (one clean motion: his hands -> her right hand) and reads it, then glares at him
    if t < tg:
        tyler_phone_pose(t, "sad")
        granny_peek(t, "stern", lean=6)
    else:
        k = ease(clamp((t - tg) / 0.45))
        sit(tyler, TY_SEAT, FACE_CAM, "shocked", lean=4, armL=(lerp(60, 40, k), -12), armR=(lerp(60, 40, k), 12), elL=lerp(95, 60, k), elR=lerp(95, 60, k), head=-6)
        ex = "stern" if t < B["cutref"] else "smug"
        sit(granny, GM_SEAT, FACE_CAM + lerp(0, 40, ease(clamp((t - (tg + 1.2)) / 0.4))) if t < B["cutref"] else FACE_CAM - 20, ex, lean=8,
            armR=(lerp(40, 70, k), lerp(-20, 0, k)), elR=lerp(30, 100, k), armL=(30, 10), elL=70, head=-8)
        WD.settle()
        PHONE.matrix_world = Matrix.Translation(granny.hand_world("R") + V(0, 0, 0.07)) @ Euler((math.radians(-20), 0, math.radians(90 + 20)), "XYZ").to_matrix().to_4x4()
    if t < tg:
        WD.settle(); c = (tyler.hand_world("L") + tyler.hand_world("R")) / 2
        PHONE.matrix_world = Matrix.Translation(c + V(-0.03, 0, 0.06)) @ Euler((math.radians(-20), 0, math.radians(90)), "XYZ").to_matrix().to_4x4()
    # the ref: his phone lights up; he looks at her, at Tyler, takes off his headset
    th = B["headset"]
    look_ = 0.0
    if t >= B["cutref"]:
        look_ = 1.0 if t < B["linda"] + 1.0 else (-1.0 if t < th - 0.2 else 0.0)
    if t < th:
        ref.set_face("stare" if t < B["linda"] else "shocked")
        ref.pose(REF_SPOT.x, REF_SPOT.y, 200 + 25 * look_, armR=(70, 5), elR=95, armL=(10, 10), elL=20, head=-10 if t < B["linda"] + 1.0 else 0)
        WD.settle()
        if t >= B["cutref"]:
            RPHONE.matrix_world = Matrix.Translation(ref.hand_world("R") + V(0, 0, 0.08)) @ Euler((math.radians(-25), 0, math.radians(200 + 25 * look_)), "XYZ").to_matrix().to_4x4()
        HEADSET.matrix_world = ref.neck.matrix_world @ HS_LOCAL
    else:                                                 # slowly, the headset comes off
        k = ease(clamp((t - th) / 1.6))
        ref.set_face("stare" if t < B["review"] else "smug")
        ref.pose(REF_SPOT.x, REF_SPOT.y, 210, armL=(lerp(10, 150, math.sin(math.pi * min(1, k * 1.1))), lerp(10, -10, k)), elL=lerp(20, 120, math.sin(math.pi * min(1, k * 1.1))),
                 armR=(20, 10), elR=40)
        WD.settle()
        hs = ref.neck.matrix_world @ HS_LOCAL
        if k > 0.45:
            hs = Matrix.Translation(ref.hand_world("L") + V(0, 0, -0.05)) @ hs.to_3x3().to_4x4()
        HEADSET.matrix_world = hs
    if t < B["sameline"] - 0.2:                           # the grab (two-shot, tight)
        cam(V(K.x - 1.9, K.y, 1.35), V(K.x + 0.75, K.y, 1.05), 30)
    elif t < B["cutref"]:                                 # "why the hell are you using the same line I sent him?"
        hd = head_of(granny)
        cam(hd + V(-1.5, -0.7, -0.15), hd + V(0, 0, -0.3), 32)
    elif t < B["linda"] - 0.2:                            # cut to the ref: his phone lights up
        WD.settle(); hd = head_of(ref)
        cam(hd + V(-1.4, -1.0, -0.35), hd + V(0, 0, -0.55), 30)
    elif t < th:                                          # BIG LINDA (contact card overlay); his face
        hd = head_of(ref)
        cam(hd + V(-1.2, -1.0, -0.1), hd + V(0, 0, -0.2), 34)
    else:                                                 # the headset comes off, "I'm staying for dinner"
        hd = head_of(ref)
        cam(hd + V(-1.6, -1.3, -0.25), hd + V(0, 0, -0.35), 30)


def s05_step(t):
    reset(t)
    BACKWALL.rotation_euler = (0, math.radians(90), 0)
    FLAG1.location = BOWL_P + V(0, 0, 0.11); FLAG1.rotation_euler = (math.radians(8), 0, 0.4)
    # the ref pulls out the chair (scrape) and sits down at the end of the table, Grandma's side
    tc = B["s05"]
    k = ease(clamp((t - tc) / 0.7))
    REFCHAIR.location = RCHAIR_HOME + V(-0.35 * k, 0.0, 0); REFCHAIR.rotation_euler = (0, 0, math.radians(-90))
    if t < tc + 0.9:
        ref.set_face("smug")
        ref.pose(RCHAIR_HOME.x - 0.35 * k - 0.45, RCHAIR_HOME.y + 0.1, 90, armR=(60, 10), elR=40, armL=(20, 10), elL=30)
    else:
        sit(ref, RCHAIR_HOME + V(-0.35, 0, 0), 0, "smug", armL=(40, 10), armR=(40, 10), elL=80, elR=80)
    WD.settle()
    HEADSET.matrix_world = ref.neck.matrix_world @ Matrix.Translation((0, 0.12 * rs, -0.02 * rs)) @ Euler((math.radians(90), 0, math.radians(90))).to_matrix().to_4x4()   # around his neck now
    # Tyler gets up to leave... freezes halfway
    tl = B["leave"]
    tf = B["second"] + 0.25                               # flag 2: release at tf, lands on his seat at tf + 0.7
    land2 = TY_SEAT + V(0, 0, 0.52)
    if t < tl:
        sit(tyler, TY_SEAT, FACE_CAM, "sad", lean=4)
    else:
        k = ease(clamp((t - tl) / 0.8))
        frz = t >= tf + 0.7
        tyler.set_face("scared" if frz else "stare")
        tyler.pose(TY_SEAT.x + 0.15 * k, TY_SEAT.y + 0.45 * k, FACE_CAM + 90 * k if not frz else FACE_CAM + 90, crouch=lerp(0.35, 0.18, k), lean=lerp(10, 25, k),
                   legL=lerp(-80, -40, k), legR=lerp(-80, -40, k), knL=lerp(85, 50, k), knR=lerp(85, 50, k), armL=(20, 30), armR=(20, 30), elL=20, elR=20, head=-8 if frz else 0)
    # Grandma: winds up and throws flag 2 onto his empty seat
    g_hand = None
    if t < tf - 0.5:
        sit(granny, GM_SEAT, FACE_CAM, "stern", lean=6, armR=(30, 10), elR=70)
    else:
        k = clamp((t - (tf - 0.5)) / 0.5)
        sit(granny, GM_SEAT, FACE_CAM + 50, "stern", lean=lerp(6, 18, k), armR=(lerp(30, 160, ease(min(1, k * 1.6))) if k < 0.62 else lerp(160, 80, (k - 0.62) / 0.38), lerp(10, 25, k)),
            elR=lerp(70, 10, k), armL=(30, 10), elL=70)
    WD.settle()
    g_hand = granny.hand_world("R")
    if t < tf:
        FLAG2.location = g_hand + V(0, 0, -0.03); FLAG2.rotation_euler = (0, 0, 0)
    else:
        done = flag_flight(FLAG2, t, tf, tf + 0.7, g_hand if False else REL2, land2, 0.6)
        if done:
            FLAG2.location = land2; FLAG2.rotation_euler = (0, 0, 0.6)
    PHONE.matrix_world = Matrix.Translation(V(K.x - 0.35, K.y - 0.25, 0.81)) @ Euler((math.radians(90), 0, 0.3)).to_matrix().to_4x4()
    if t < tf - 0.5:                                      # the ref sits down; Tyler gets up (wide two-shot from the front)
        cam(V(K.x - 3.6, K.y - 1.0, 1.25), V(K.x + 0.3, K.y - 0.45, 1.1), 22)
    elif t < tf + 0.9:                                    # flag 2: release to landing (wide)
        cam(V(K.x - 2.9, K.y - 1.2, 1.7), V(K.x + 0.6, K.y + 0.3, 0.9), 26)
    elif t < B["step"] + 0.2:                             # "sit your ass down"
        hd = head_of(granny)
        cam(hd + V(-1.6, -0.5, -0.1), hd + V(0, 0, -0.3), 30)
    else:                                                 # step-grandpa: hold on Tyler's face
        hd = head_of(tyler)
        cam(hd + V(0.3, 1.5, -0.05), hd + V(0, 0, -0.25), 32)


REL2 = GM_SEAT + V(-0.15, -0.35, 1.75)                    # where her throw releases (above her shoulder)

SHOTS = [
    ("s01_text", 0.0, B["s02"], s01_text, False),
    ("s02_ref", B["s02"], B["s03"], s02_ref, False),
    ("s03_replay", B["s03"], B["s04"], s03_replay, False),
    ("s04_linda", B["s04"], B["s05"], s04_linda, False),
    ("s05_step", B["s05"], DUR, s05_step, False),
]

if __name__ == "__main__":
    run(SHOTS, DUR)
