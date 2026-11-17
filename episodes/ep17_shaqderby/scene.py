"""Ep17: What if Shaq was a jockey at the Kentucky Derby?  A straight dirt track with a starting gate, rails, a grandstand
with spires and a finish line; jointed horses that gallop; Shaq on a horse the size of a golden retriever; and the goose
ref riding a giant goose for the win.  python3 scene.py chunk|multi|times|plan ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="street")
from goof import *
import street as STR
from goose import goose_template, hero_goose, waddle
import field as FD
import world as WD
from mathutils import Matrix
import numpy as np
TAU = 2 * math.pi

TM = json.load(open(os.path.join(HERE, "timing.json")))
DUR = TM[-1]["end"] + 0.35
B = json.load(open(os.path.join(HERE, "beats.json")))
WD.CAM.data.clip_end = 3000
ST = "slab"
INK = smat("ink", (0.02, 0.02, 0.025), ST)
WHT = smat("white", (0.96, 0.96, 0.96), ST)
WD.ball.hide_render = True
WN = bpy.context.scene.world.node_tree.nodes["Background"]
WN.inputs[0].default_value = (0.55, 0.72, 0.9, 1); WN.inputs[1].default_value = 1.0
bpy.ops.object.light_add(type="SUN", location=(0, 0, 60))
SUN = bpy.context.object; SUN.data.energy = 3.4; SUN.data.angle = math.radians(4)
SUN.rotation_euler = (math.radians(42), 0, math.radians(35))

# ---------------------------------------------------------------- the track: straight, north (+y) to the finish
FIN = 480.0
DIRTM = smat("dirt", (0.62, 0.45, 0.3), ST); DIRT2 = smat("dirt2", (0.58, 0.42, 0.28), ST)
GRS = smat("infield", (0.22, 0.52, 0.18), ST); GRS2 = smat("infield2", (0.26, 0.58, 0.2), ST)
g = STR.Batch("track")
g.box((900, 1400, 0.2), (0, 300, -0.11), GRS)
g.box((24.6, 760, 0.04), (0, 250, 0.0), DIRTM)
for k in range(0, 76):                          # harrow lines in the dirt
    g.box((24.6, 0.12, 0.041), (0, -125 + k * 10, 0.0), DIRT2)
for k in range(30):                             # mowed infield
    g.box((40, 25, 0.02), (-34, -100 + k * 25, 0.0), GRS2 if k % 2 else GRS)
g.box((24.6, 0.25, 0.045), (0, FIN, 0.0), WHT)  # the finish line
for sx in (-1, 1):                              # white rails both sides
    x = sx * 12.6
    g.box((0.12, 760, 0.12), (x, 250, 1.05), WHT)
    for y in range(-125, 635, 4):
        g.box((0.1, 0.1, 1.05), (x, y, 0.52), WHT)
g.cyl(0.08, 7.0, (-12.9, FIN, 3.5), WHT, seg=8)                 # finish pole
g.cyl(0.7, 0.08, (-12.9, FIN, 7.2), smat("finishdisc", (0.95, 0.85, 0.2), ST), seg=16, rot=(0, math.pi / 2, 0))
g.done()
# grandstand on the east side near the finish, with the twin spires
GSTAND = smat("stand", (0.88, 0.86, 0.82), ST); GROOF = smat("standroof", (0.25, 0.32, 0.45), ST); GREENM = smat("greenm", (0.1, 0.35, 0.2), ST)
gb = STR.Batch("grandstand")
SEATS = []
for k in range(10):
    x0 = 16.0 + k * 1.3; h = 0.6 + k * 0.75
    gb.box((1.3, 220, h), (x0, FIN - 20, h / 2), GSTAND if k % 2 else smat("stand2", (0.8, 0.78, 0.74), ST))
    y = FIN - 128
    while y < FIN + 86:
        if (int(y * 7) + k) % 9 != 4:
            SEATS.append((x0, y, h))
        y += 0.85
gb.box((14, 222, 0.4), (23.0, FIN - 20, 10.2), GROOF)
for y in range(int(FIN - 128), int(FIN + 90), 12):
    gb.cyl(0.14, 9.8, (29.0, y, 4.9), GSTAND, seg=8)
gb.box((8, 222, 12), (33.0, FIN - 20, 6), GSTAND)
for sy in (-8, 8):                              # two spires on the roof
    gb.box((3, 3, 6), (30.0, FIN - 20 + sy, 15.4), WHT)
    gb.cyl(2.0, 6, (30.0, FIN - 20 + sy, 21.4), WHT, seg=8, r2=0.05)
    for k in range(4):
        gb.box((0.5, 3.05, 1.6), (28.5, FIN - 20 + sy, 13.5 + k * 1.5), GREENM)
gb.done()
FAN_T = []
SKINS = [(0.95, 0.8, 0.68), (0.55, 0.37, 0.25), (0.88, 0.7, 0.58), (0.36, 0.24, 0.16), (0.72, 0.52, 0.38)]
HATC = [(0.95, 0.4, 0.6), (0.95, 0.85, 0.3), (0.4, 0.7, 0.95), (0.95, 0.95, 0.95), (0.6, 0.85, 0.5)]
for ci in range(5):
    bd = loft("fanb", [(0.0, 0.2, 0.15), (0.32, 0.21, 0.155), (0.44, 0.17, 0.13)], 8, smat("fb" + str(ci), HATC[(ci + 2) % 5], ST), None, False)
    hd = loft("fanh", [(0.0, 0.15, 0.13), (0.22, 0.155, 0.135), (0.3, 0.12, 0.105), (0.35, 0.05, 0.045)], 8, smat("fh" + str(ci), SKINS[ci], ST), None, False)
    for sx in (-1, 1):
        e = disc("fe", 0.03, 6, (sx * 0.05, 0.128, 0.17), INK, None, (1, 1.15), math.pi / 6); e.parent = hd
    hat = cyl(0.26, 0.03, (0, 0, 0.3), smat("hat" + str(ci), HATC[ci], ST), None)       # derby hats
    hat.parent = hd
    bpy.ops.object.select_all(action="DESELECT")
    for ch in list(hd.children):
        ch.select_set(True)
    hd.select_set(True); bpy.context.view_layer.objects.active = hd; bpy.ops.object.join()
    bd.location = (0, 0, -80); hd.location = (0, 0, -80)
    FAN_T.append((bd, hd))
rnd = random.Random(3); items = []
for x, y, h in SEATS:
    bd, hd = FAN_T[rnd.randrange(5)]
    Rz = Matrix.Rotation(-math.radians(-90), 4, "Z")      # facing -x, toward the track
    items.append((bd, Matrix.Translation((x, y, h)) @ Rz))
    items.append((hd, Matrix.Translation((x, y, h + 0.44)) @ Rz))
CROWD = FD.merge_instances("crowd", items)
for bd, hd in FAN_T:
    bpy.data.objects.remove(bd); bpy.data.objects.remove(hd)
# a tote board in the infield
tb = STR.Batch("tote")
tb.box((1.0, 16, 6), (-24, FIN - 60, 5), smat("tote", (0.08, 0.1, 0.12), ST))
for k in range(2):
    tb.cyl(0.3, 2.5, (-24, FIN - 66 + k * 12, 1.25), WHT, seg=8)
tb.done()
STR.sign_text("DERBY", 2.2, (0.98, 0.8, 0.2), (-23.4, FIN - 60, 5.2), rz=-math.pi / 2)

# ---------------------------------------------------------------- the starting gate (8 stalls across the track at y = 0)
LANES = [-8.75 + 2.5 * k for k in range(8)]
SHAQ_LANE = 4
GATEM = smat("gate", (0.12, 0.45, 0.25), ST)
gt = STR.Batch("gate")
for k in range(9):
    x = -10.0 + 2.5 * k
    gt.box((0.15, 3.6, 2.6), (x, 0, 1.3), GATEM)
gt.box((22.6, 3.8, 0.4), (0, 0, 2.8), GATEM)
for k, x in enumerate(LANES):
    STR.sign_text(str(k + 1), 0.45, (1, 1, 1), (x, 1.92, 2.8), rz=math.pi)
gt.done()
DOORS = []
for x in LANES:
    for sx in (-1, 1):
        db = STR.Batch("door"); db.box((1.15, 0.08, 1.5), (sx * 0.575, 0, 0.95), smat("gatedoor", (0.92, 0.92, 0.9), ST))
        o = db.done(); o.location = (x - sx * 1.17, 1.85, 0); o["sx"] = sx; DOORS.append(o)


def gate(t):
    u = ease(clamp((t - B["open"]) / 0.25))
    for o in DOORS:
        o.rotation_euler = (0, 0, o["sx"] * -math.radians(100) * u)


# ---------------------------------------------------------------- horses: jointed, so they can gallop, fold and dangle
HOOF = smat("hoof", (0.08, 0.07, 0.06), ST)


def make_horse(name, s, coat, mane, cloth, num):
    C = smat("coat" + str(coat), coat, ST); M = smat("mane" + str(mane), mane, ST); CL = smat("cloth" + str(cloth), cloth, ST)
    r = empty(name)
    body = empty(name + "_body", (0, 0, 0), r)
    cube((0.55 * s, 1.7 * s, 0.62 * s), (0, 0, 1.33 * s), C, body)
    cube((0.58 * s, 0.7 * s, 0.4 * s), (0, -0.05 * s, 1.42 * s), CL, body)          # saddle cloth
    text3d(str(num), 0.22 * s, WHT, body, (0.3 * s, -0.05 * s, 1.36 * s), (math.pi / 2, 0, math.pi / 2))
    text3d(str(num), 0.22 * s, WHT, body, (-0.3 * s, -0.05 * s, 1.36 * s), (math.pi / 2, 0, -math.pi / 2))
    cube((0.3 * s, 0.4 * s, 0.07 * s), (0, -0.05 * s, 1.66 * s), smat("saddle", (0.25, 0.15, 0.08), ST), body)
    neck = empty(name + "_neck", (0, 0.72 * s, 1.5 * s), body); neck.rotation_euler = (-0.62, 0, 0)
    cube((0.3 * s, 0.34 * s, 0.85 * s), (0, 0, 0.38 * s), C, neck)
    cube((0.08 * s, 0.12 * s, 0.85 * s), (0, -0.2 * s, 0.4 * s), M, neck)          # mane
    head = empty(name + "_head", (0, 0, 0.8 * s), neck); head.rotation_euler = (1.25, 0, 0)
    cube((0.28 * s, 0.6 * s, 0.32 * s), (0, 0.18 * s, -0.02 * s), C, head)
    cube((0.24 * s, 0.22 * s, 0.24 * s), (0, 0.44 * s, -0.06 * s), smat("muzzle" + str(coat), tuple(c * 0.7 for c in coat), ST), head)
    for sx in (-1, 1):
        cube((0.07 * s, 0.05 * s, 0.16 * s), (sx * 0.09 * s, -0.08 * s, 0.22 * s), C, head)           # ears
        cube((0.02 * s, 0.09 * s, 0.09 * s), (sx * 0.142 * s, 0.12 * s, 0.05 * s), WHT, head)            # eyes
        cube((0.022 * s, 0.045 * s, 0.05 * s), (sx * 0.148 * s, 0.14 * s, 0.05 * s), INK, head)
    tail = empty(name + "_tail", (0, -0.85 * s, 1.55 * s), body); tail.rotation_euler = (0.5, 0, 0)
    T = smat("tail" + str(mane), tuple(c * 0.45 for c in mane) if sum(mane) > 1.5 else mane, ST)
    cube((0.14 * s, 0.14 * s, 0.22 * s), (0, -0.02 * s, -0.08 * s), T, tail)          # dock
    cube((0.24 * s, 0.1 * s, 0.5 * s), (0, -0.05 * s, -0.42 * s), T, tail)           # bushy fan
    cube((0.3 * s, 0.08 * s, 0.18 * s), (0, -0.06 * s, -0.7 * s), T, tail)
    legs = []
    for fy, sx in ((0.62, -1), (0.62, 1), (-0.62, -1), (-0.62, 1)):
        hip = empty(name + "_hip", (sx * 0.18 * s, fy * s, 1.05 * s), body)
        cube((0.17 * s, 0.2 * s, 0.53 * s), (0, 0, -0.24 * s), C, hip)
        knee = empty(name + "_knee", (0, 0, -0.52 * s), hip)
        cube((0.12 * s, 0.12 * s, 0.44 * s), (0, 0, -0.21 * s), C, knee)
        cube((0.15 * s, 0.17 * s, 0.1 * s), (0, 0.01 * s, -0.48 * s), HOOF, knee)
        legs.append((hip, knee))
    return dict(root=r, body=body, neck=neck, head=head, tail=tail, legs=legs, s=s)


PH = [0.0, 0.35, 0.55, 0.9]                      # gallop footfall order (FL, FR, BL, BR)


def horse_pose(h, x, y, face=0.0, t=0.0, gait=0.0, rate=9.0, lie=0.0, dangle=0.0, strain=0.0):
    """gait 0 stand .. 1 full gallop; lie 0..1 folds the legs and puts the belly on the dirt; dangle = held in the air"""
    s = h["s"]
    r = h["root"]; r.location = (x, y, 0); r.rotation_euler = (0, 0, -math.radians(face))
    bob = 0.07 * s * gait * abs(math.sin(t * rate))
    h["body"].location = (0, 0, bob - lie * 0.98 * s)
    h["body"].rotation_euler = (0.06 * gait * math.sin(t * rate), 0, 0)
    for i, (hip, knee) in enumerate(h["legs"]):
        front = i < 2
        a = math.sin(t * rate + PH[i] * TAU)
        sw = gait * (0.75 + 0.25 * strain) * a
        kb = gait * max(0.0, math.sin(t * rate + PH[i] * TAU + 1.2)) * 1.2
        if dangle:
            sw, kb = 0.15 * math.sin(t * 6 + i), 0.25
        if lie:
            sw = lerp(sw, 1.45 if front else -1.45, lie); kb = lerp(kb, 2.6 if front else 2.4, lie)
        hip.rotation_euler = (sw, 0, 0)
        knee.rotation_euler = ((-kb if front else kb), 0, 0)
    h["neck"].rotation_euler = (-0.62 - 0.25 * gait * math.sin(t * rate) - 0.35 * strain + 0.5 * lie, 0, 0)
    h["tail"].rotation_euler = (-(0.22 + 0.95 * gait) - 0.12 * gait * math.sin(t * rate), 0.3 * math.sin(t * 2.6) * (1 - 0.6 * gait), 0)   # streams BACK, swishes side to side


COATS = [(0.45, 0.28, 0.15), (0.12, 0.1, 0.09), (0.62, 0.36, 0.18), (0.6, 0.6, 0.6), (0.3, 0.18, 0.1), (0.9, 0.88, 0.84), (0.55, 0.32, 0.16)]
MANES = [(0.1, 0.07, 0.05), (0.05, 0.05, 0.05), (0.3, 0.16, 0.08), (0.9, 0.9, 0.9), (0.08, 0.05, 0.04), (0.8, 0.78, 0.7), (0.15, 0.09, 0.05)]
SILKS = [(0.9, 0.15, 0.15), (0.15, 0.4, 0.9), (0.95, 0.8, 0.1), (0.2, 0.7, 0.3), (0.95, 0.5, 0.1), (0.55, 0.2, 0.75), (0.1, 0.65, 0.7)]
OTHER_LANES = [k for k in range(8) if k != SHAQ_LANE]
HORSES = [make_horse(f"horse{k}", 1.0, COATS[i], MANES[i], SILKS[i], k + 1) for i, k in enumerate(OTHER_LANES)]
PONY = make_horse("pony", 0.68, (0.72, 0.42, 0.2), (0.3, 0.17, 0.08), (0.95, 0.3, 0.6), SHAQ_LANE + 1)

# ---------------------------------------------------------------- jockeys + Shaq
FX = ("determined", "shocked", "scared", "smug", "hyped", "stare", "sad")


def seat_lettering(g_):
    pass


def helmet(gf, col, name):
    s = gf.s
    cb_ = STR.Batch(name)
    m = smat(name + "m", col, ST)
    cb_.cyl(0.215 * s, 0.09 * s, (0, 0, 0.63 * s), m, seg=16, r2=0.16 * s)
    cb_.box((0.22 * s, 0.12 * s, 0.014 * s), (0, gf.fy + 0.04 * s, 0.6 * s), m)
    o = cb_.done(); o.parent = gf.neck
    return o


JOCKS = []
for i, k in enumerate(OTHER_LANES):
    j = Goof(f"jock{k}", 1.55, dict(jersey=SILKS[i], sleeves=True, pants=(0.95, 0.95, 0.93), shoes=(0.05, 0.05, 0.06)),
             dict(skin=SKINS[i % 5], build=0.9), faces=FX)
    helmet(j, SILKS[(i + 3) % 7], f"helm{k}")
    JOCKS.append(j)
SILK_S = (0.95, 0.3, 0.6)
shaq = Goof("shaq", 2.16, dict(jersey=SILK_S, sleeves=True, pants=(0.96, 0.96, 0.94), shoes=(0.05, 0.05, 0.06)),
            dict(skin=(0.36, 0.24, 0.16), build=1.6, beard=(0.05, 0.04, 0.03), beard_style="goatee"), faces=FX)
helmet(shaq, (0.3, 0.1, 0.5), "shaqhelm")

# ---------------------------------------------------------------- the goose ref, riding a giant goose
GT = goose_template("mount_tpl")
MOUNT = hero_goose(GT, "mount")
REFT = goose_template("ref_tpl", ref=True)
RIDER = hero_goose(REFT, "rider")
MS = 3.0
WINGS = []
for sx in (-1, 1):
    wb = STR.Batch(f"wing{sx}")
    wb.box((1.5, 0.75, 0.07), (sx * 0.75, 0, 0), smat("wingm", (0.38, 0.29, 0.2), ST))
    wb.box((0.6, 0.6, 0.071), (sx * 1.25, -0.1, 0), smat("wingtip", (0.08, 0.08, 0.09), ST))
    o = wb.done(); o["sx"] = sx; WINGS.append(o)


def goose_fly(t, x, y, z, face=0.0, pitch=-6.0):
    f = math.radians(face)
    MOUNT.location = (x, y, z); MOUNT.rotation_euler = (math.radians(pitch), 0, -f); MOUNT.scale = (MS, MS, MS)
    WD.settle()
    M = MOUNT.matrix_world
    RIDER.matrix_world = M @ Matrix.Translation((0, -0.22, 0.6)) @ Matrix.Diagonal((0.55, 0.55, 0.55, 1))
    flap = math.sin(t * 7.5)
    for o in WINGS:
        sx = o["sx"]
        o.matrix_world = M @ Matrix.Translation((sx * 0.2, -0.02, 0.72)) @ Matrix.Rotation(sx * 0.65 * flap, 4, "Y") @ Matrix.Diagonal((1 / 1.0, 1, 1, 1)) @ Matrix.Diagonal((0.55, 0.55, 0.55, 1))


def park(*os_):
    for o in os_:
        o.location = (0, -3000, -500); o.rotation_euler = (0, 0, 0)


# ---------------------------------------------------------------- poses for Shaq
def seat_hips(x, y, z):
    """move Shaq so his hips land exactly at (x, y, z)"""
    bpy.context.view_layer.update()
    h = shaq.hips.matrix_world.translation
    shaq.root.location += Vector((x, y, z)) - h
    bpy.context.view_layer.update()


def shaq_ride(x, y, t, ex="determined", pump=0.0, feet_up=0.0, gait=0.0, rate=9.0):
    """sitting in the saddle: hips on the pony's back, thighs out around its sides, feet hanging near the dirt"""
    s_ = PONY["s"]
    shaq.set_face(ex)
    sw = math.sin(t * 12)
    shaq.pose(x, y, 0, lean=6 + 8 * pump, legL=-14 - 10 * gait * math.sin(t * rate), legR=-14 + 10 * gait * math.sin(t * rate), knL=20, knR=20,
              armL=(62 + 18 * pump * sw, 10), armR=(62 - 18 * pump * sw, 10), elL=55, elR=55)
    shaq.limbs["L"]["hp"].rotation_euler[1] += math.radians(24)
    shaq.limbs["R"]["hp"].rotation_euler[1] -= math.radians(24)
    bob = 0.07 * s_ * gait * abs(math.sin(t * rate))
    seat_hips(x, y, 1.69 * s_ + bob + 0.04)


def jock_ride(j, x, y, t, rate=9.0, gait=1.0, ex="determined"):
    """crouched up over the withers, legs short in the irons"""
    j.set_face(ex)
    j.pose(x, y + 0.25, 0, z=1.42, lean=52, legL=-55, legR=-55, knL=110, knR=110, armL=(70 + 15 * gait * math.sin(t * rate), 10), armR=(70 + 15 * gait * math.sin(t * rate + 1), 10), elL=40, elR=40,
           head=-30)
    j.limbs["L"]["hp"].rotation_euler[1] += math.radians(20)
    j.limbs["R"]["hp"].rotation_euler[1] -= math.radians(20)
    j.root.location.z += 0.07 * gait * abs(math.sin(t * rate))
    bpy.context.view_layer.update()


def field_at(t, y_of):
    """place the 7 other horses + jockeys: y_of(i, t) -> y"""
    for i, k in enumerate(OTHER_LANES):
        y, gait = y_of(i, t)
        x = LANES[k]
        horse_pose(HORSES[i], x, y, 0, t + i * 0.37, gait, rate=9.0 + 0.4 * (i % 3))
        jock_ride(JOCKS[i], x, y, t + i * 0.37, 9.0, gait)


def pack_from_gate(i, t):
    """the real race: out of the gate at 'burst', up to speed, steady"""
    t0 = B["burst"] + 0.05 * i
    if t < t0:
        return 0.0, 0.0
    u = t - t0
    v = 12.0 + 0.35 * ((i * 37) % 5)
    y = v * u - v * 0.6 * (1 - math.exp(-u / 0.6)) * 0.6
    return y, min(1.0, u / 0.6)


def pack_finish(i, t):
    """near the line at the end: they come past sitting Shaq and finish after the goose"""
    lead = B["laugh"] - 0.5
    y = FIN - 3.0 + 13.0 * (t - lead) - [0, 2.5, 6, 9, 13, 16, 21][i]
    return y, 1.0


# ---------------------------------------------------------------- shared
def reset(t):
    for p in [shaq] + JOCKS:
        p.root.location = (0, -3000, -500); p.root.rotation_euler = (0, 0, 0)
    for h in HORSES + [PONY]:
        h["root"].location = (0, -3000, -500)
    park(MOUNT, RIDER, *WINGS)
    if "FW" in globals():
        park(*TRAIL, AURA, SUN, RAYS, *[o for o, _ in CONF], *[o for f in FW for o in f[2]])
    gate(t)


def cam(pos, tgt, lens, amp=0.0, t=0.0):
    if os.environ.get("CAMDBG"):
        v = [float(x) for x in os.environ["CAMDBG"].split(",")]
        pos, tgt, lens, amp = (SX + v[0], v[1], v[2]), (SX, v[3], v[4]), v[5], 0.0
    p, q = Vector(pos), Vector(tgt)
    if amp > 0:
        p += Vector((math.sin(t * 17.1), math.sin(t * 13.3 + 1.0), math.sin(t * 19.7 + 2.0))) * amp
        q += Vector((math.sin(t * 11.3 + 0.5), math.sin(t * 15.9 + 1.5), math.sin(t * 9.7 + 2.5))) * amp * 1.5
    look(tuple(p), tuple(q), lens)


SX = LANES[SHAQ_LANE]
SIT_AHEAD = 1.8                                  # where Shaq lands in the dirt, in front of the dead pony
PONY_Y_OFF = 0.40                                # pony sits forward so its head is out in front of his chest


# ---------------------------------------------------------------- s01: the hook (in the stall, gate closed)
def s01_hook(t):
    reset(t)
    PY = -24.0                                   # the post parade, behind the gate
    horse_pose(PONY, SX, PY + PONY_Y_OFF, 0, t, 0.0)
    shaq_ride(SX, PY, t, "smug" if t < B["retriever"] else "stare")
    field_at(t, lambda i, t_: (PY + 0.4, 0.0))
    if t < B["stats"]:                           # the Derby: Shaq lined up with the real jockeys
        u = ease(t / B["stats"])
        cam(vlerp((SX + 6.0, PY + 13.0, 3.2), (SX + 4.5, PY + 10.0, 2.4), u), (SX - 1.0, PY, 1.3), 22)
    elif t < B["retriever"]:                     # seven foot one, three twenty five
        cam((SX + 1.2, PY + 4.6, 1.7), (SX, PY, 1.5), 28)
    else:                                        # on a horse the size of a golden retriever
        cam((SX + 1.8, PY + 2.8, 0.5), (SX, PY, 0.55), 24)


# ---------------------------------------------------------------- s02: the gates open
def sit_astride(x, py, lie):
    """Shaq stays seated as the pony goes down: hips ride its back down, legs splay out, feet to the dirt"""
    s_ = PONY["s"]
    shaq.set_face("sad")
    shaq.pose(x, py, 0, lean=lerp(6, -4, lie), legL=lerp(-14, -72, lie), legR=lerp(-14, -72, lie), knL=lerp(20, 22, lie), knR=lerp(20, 22, lie),
              armL=(lerp(62, 15, lie), 25), armR=(lerp(62, 15, lie), 25), elL=30, elR=30)
    shaq.limbs["L"]["hp"].rotation_euler[1] += math.radians(lerp(24, 40, lie))
    shaq.limbs["R"]["hp"].rotation_euler[1] -= math.radians(lerp(24, 40, lie))
    seat_hips(x, py, (1.69 - 0.98 * lie) * s_ + 0.04)


def s02_gate(t):
    reset(t)
    field_at(t, pack_from_gate)
    ts, tl = B["step"], B["lie"]
    step = ease(clamp((t - ts) / 0.45))
    lie = ease(clamp((t - tl) / 0.45))
    py = 1.4 * step
    horse_pose(PONY, SX, PONY_Y_OFF + py, 0, t, 0.35 * (1 if ts < t < ts + 0.45 else 0), lie=lie)
    if lie > 0:                                  # down he goes, still astride it, feet out wide on the dirt
        sit_astride(SX, py, lie)
    else:
        shaq_ride(SX, py, t, "determined" if t < B["shaqs"] else "stare")
    if t < B["burst"]:                           # the gates open
        cam((SX + 6.0, 16.0, 2.4), (0.0, 1.5, 1.4), 20)
    elif t < B["shaqs"]:                         # every horse takes off
        ly = max(pack_from_gate(i, t)[0] for i in range(7))
        cam((13.6, max(ly - 6.0, 4.5), 2.6), (0.0, max(ly - 2.0, 1.0), 1.3), 18)
    elif t < B["fat"]:                           # Shaq's horse takes one step... and lies down
        cam((SX + 3.2, 6.0, 1.2), (SX, 1.0, 0.7), 24)
    else:                                        # because Shaq is so fat: slow push in on him flattening it
        u = ease(clamp((t - B["fat"]) / (B["s03"] - B["fat"])))
        cam(vlerp((SX + 2.6, 4.9, 1.1), (SX + 1.5, 3.7, 0.95), u), (SX, 1.45, 0.75), 26)


# ---------------------------------------------------------------- s03: he carries the horse
def carry_pose(t, x, y, running=0.0, ex="hyped"):
    shaq.set_face(ex)
    kw = run_cycle(t, 13, 38 * running) if running else {}
    shaq.pose(x, y, 0, lean=8 + 14 * running, armL=(88, 6), armR=(88, 6), elL=30, elR=30, **kw)
    WD.settle()
    L, R = shaq.hand_world("L"), shaq.hand_world("R")
    m = (L + R) / 2
    PS = PONY["s"]
    horse_pose(PONY, m.x, m.y + 0.85 * PS, 0, t, 0.0, dangle=1.0)
    PONY["root"].location.z = m.z - 0.98 * PS


def shaq_run_y(t):
    """distance down the track once he starts running with the pony"""
    tr = B["run"]
    if t < tr:
        return 0.0
    u = t - tr
    return 17.0 * u - 17.0 * 0.4 * (1 - math.exp(-u / 0.4))


def s03_carry(t):
    reset(t)
    tf, tp, tr = B["off"], B["pick"], B["run"]
    if t < tf:                                   # still sitting on the lying pony
        horse_pose(PONY, SX, PONY_Y_OFF + 1.4, 0, t, 0.0, lie=1.0)
        sit_astride(SX, 1.4, 1.0)
    elif t < tp:                                 # gets off, stands beside it
        u = ease(clamp((t - tf) / 0.5))
        horse_pose(PONY, SX, PONY_Y_OFF + 1.4, 0, t, 0.0, lie=1.0)
        if u < 0.02:
            sit_astride(SX, 1.4, 1.0)
        else:
            shaq.set_face("determined"); shaq.pose(SX - 0.9 * u, lerp(1.4, 1.2, u), 0, lean=lerp(-4, 10, u), legL=lerp(-72, 0, u), legR=lerp(-72, 0, u), knL=lerp(22, 4, u), knR=lerp(22, 4, u))
    elif t < tr:                                 # scoops it up
        u = ease(clamp((t - tp) / 0.55))
        if u < 1:
            horse_pose(PONY, lerp(SX, SX - 0.9, u), lerp(PONY_Y_OFF + 1.4, 1.2 + 0.5, u), 0, t, 0.0, lie=1 - u)
            PONY["root"].location.z = 0.9 * u * u
            shaq.set_face("determined"); shaq.pose(SX - 0.9, 1.2, 0, lean=lerp(40, 8, u), crouch=0.15 * (1 - u), armL=(68, 4), armR=(68, 4), elL=40, elR=40)
        else:
            carry_pose(t, SX - 0.9, 1.2, 0.0, "hyped")
    if t >= tr and t < B["passing"]:             # and starts running with it
        y = 1.2 + shaq_run_y(t)
        carry_pose(t, SX - 0.9, y, 1.0, "hyped")
    if t >= B["passing"]:                        # passing horses: shown in the pack's frame
        u = t - B["passing"]
        base = 260.0
        pack = lambda i, t_: (base + 12.5 * (t_ - B["passing"]) + [6, 3, -1, -5, -8, -11, -16][i] - 6.0, 1.0)
        field_at(t, pack)
        y = base - 26.0 + 19.0 * u
        carry_pose(t, SX - 0.9, y, 1.0, "hyped")
    if t < tr:                                   # gets off, picks up the horse
        cam((SX + 3.6, 6.4, 1.5), (SX - 0.5, 1.2, 1.0), 24)
    elif t < B["passing"]:
        y = 1.2 + shaq_run_y(t)
        cam((SX + 5.0, y + 4.5, 1.6), (SX - 0.9, y, 1.2), 22)
    else:                                        # he's in fourth... he's in second
        y = shaq.root.location.y
        cam((13.4, y - 3.0, 2.0), (SX - 2.0, y + 2.0, 1.2), 20)


# ---------------------------------------------------------------- s04 + s05: final stretch, the pony gives out
Y_OUT = FIN - 4.2                                # pony gives out here; Shaq ends up sitting ten feet from the line


def ride_y(t):
    """riding down the stretch, arriving at Y_OUT when the pony gives out (decelerating into the collapse)"""
    tg = B["gives"]
    v = 11.0
    if t < tg:
        return Y_OUT - v * (tg - t)
    u = t - tg
    return Y_OUT + 0.0 * u


def s04_ride(t):
    reset(t)
    td, tr = B["down"], B["ride"]
    if t < tr:                                   # sets the pony down, climbs back on
        u = ease(clamp((t - td) / 0.6))
        y0 = Y_OUT - 11.0 * (B["gives"] - tr)
        if u < 1:
            carry_pose(t, SX, y0, 0.0, "determined")
            PONY["root"].location.z *= (1 - u)
        else:
            horse_pose(PONY, SX, y0 + PONY_Y_OFF, 0, t, 0.0)
            shaq_ride(SX, y0, t, "determined")
        cam((SX + 4.0, y0 + 4.0, 1.4), (SX, y0, 1.0), 24)
        return
    y = ride_y(t)
    st = clamp((t - B["everything"]) / 0.4)
    horse_pose(PONY, SX, y + PONY_Y_OFF, 0, t, 1.0, rate=16.0 + 6 * st, strain=st)
    shaq_ride(SX, y, t, "hyped" if t < B["everything"] else "determined", pump=1.0, gait=1.0, rate=16.0 + 6 * st)
    if t < B["everything"]:                      # the final stretch
        cam((SX + 4.2, y + 3.0, 1.2), (SX, y, 1.0), 22)
    elif t < B["line"]:                          # giving it everything it's got
        cam((SX + 1.3, y + 2.4, 0.45), (SX, y + 0.4, 0.55), 24)
    else:                                        # the finish line is right there
        cam((SX + 1.6, y - 4.2, 1.9), (SX - 0.3, y + 14.0, 1.1), 24)


def collapse(t):
    u = ease(clamp((t - B["gives"]) / 0.5))
    slide = 1.6 * (1 - math.exp(-max(0.0, t - B["gives"]) / 0.25))
    return u, slide


def sit_in_dirt(x, y, u, ex="sad", look_back=0.0):
    shaq.set_face(ex)
    shaq.pose(x, y, 0 + 160 * look_back, legL=lerp(-15, -82, u), legR=lerp(-15, -82, u), knL=lerp(35, 6, u), knR=lerp(35, 6, u), lean=lerp(24, -8, u),
              armL=(lerp(55, -15, u), 25), armR=(lerp(55, -15, u), 25), elL=15, elR=15, z=0.0)
    sp = 14 * u
    shaq.limbs["L"]["hp"].rotation_euler[1] += math.radians(24 * (1 - u) + sp)
    shaq.limbs["R"]["hp"].rotation_euler[1] -= math.radians(24 * (1 - u) + sp)
    bpy.context.view_layer.update()


def s05_out(t):
    reset(t)
    u, slide = collapse(t)
    y = Y_OUT - 1.6 + slide
    if t < B["gives"]:
        y = ride_y(t) - 1.6 + 0.0
        y = Y_OUT - 1.6 - 11.0 * (B["gives"] - t)
    horse_pose(PONY, SX, y + PONY_Y_OFF, 0, t, 1.0 - u, rate=20.0, strain=1.0 - u, lie=u)
    if u <= 0:
        shaq_ride(SX, y, t, "determined", pump=1.0, gait=1.0, rate=20.0)
    else:
        sit_in_dirt(SX, y + SIT_AHEAD * u, u, "shocked" if t < B["dirt"] else "sad")
    if t < B["tenft"]:                           # and the horse gives out
        cam((SX + 5.5, Y_OUT + 0.6, 1.4), (SX, Y_OUT - 0.2, 0.7), 22)
    elif t < B["dirt"]:                          # ten feet from the line (from above: Shaq, the gap, the line)
        cam((SX - 4.6, Y_OUT - 2.2, 1.6), (SX, Y_OUT + 2.4, 0.5), 22)
    else:                                        # Shaq, sitting in the dirt
        cam((SX + 1.3, Y_OUT + 3.6, 1.0), (SX, Y_OUT + 0.6, 0.9), 28)


# ---------------------------------------------------------------- s06: the goose ref, riding a goose (THE STAR)
import random as _rnd
_R = _rnd.Random(17)


def _pool(name, n, r, col, strength=4.0, alpha=1.0, sub=1):
    base = ico(name + "_0", r, (0, -3000, -500), STR.glow(name + "m", col, strength, alpha), None, sub)
    out = [base]
    for i in range(1, n):
        o = bpy.data.objects.new(f"{name}_{i}", base.data); bpy.context.scene.collection.objects.link(o)
        o.location = (0, -3000, -500); out.append(o)
    for o in out:
        o.visible_shadow = False
    return out


GOLDC = (1.0, 0.78, 0.2)
TRAIL = _pool("trail", 36, 0.2, GOLDC, 2.2)
AURA = _pool("aura", 1, 1.0, (1.0, 0.8, 0.3), 1.6, alpha=0.09, sub=3)[0]
SUN = _pool("sun", 1, 1.0, (1.0, 0.88, 0.5), 3.5, sub=3)[0]
RAYS = empty("rays")
for k in range(14):
    rb = STR.Batch(f"ray{k}")
    rb.box((0.5 + 0.4 * (k % 3), 0.05, 26.0 + 6 * (k % 4)), (0, 0, 15.0), STR.glow(f"raym{k%2}", (1.0, 0.75, 0.3), 2.2, alpha=0.24))
    ro = rb.done(); ro.parent = RAYS; ro.rotation_euler = (0, k * TAU / 14, 0); ro.visible_shadow = False
FW_COLS = [GOLDC, (1.0, 0.35, 0.65), (0.95, 0.95, 1.0), (0.3, 0.85, 1.0), (0.6, 1.0, 0.4)]
FW = []                                          # (time, centre, colour index, sparks)
for i, (dt, c) in enumerate([(0.15, (9.0, 7.0, 11.0)), (0.5, (14.0, -3.0, 14.0)), (0.85, (6.0, 13.0, 13.0)), (1.25, (16.0, 6.0, 10.5)), (1.7, (10.0, 1.0, 16.0)), (2.2, (13.0, 10.0, 12.0))]):
    sp = _pool(f"fw{i}", 30, 0.36, FW_COLS[i % 5], 2.6)
    dirs = []
    for _ in sp:
        v = Vector((_R.gauss(0, 1), _R.gauss(0, 1), _R.gauss(0, 1))).normalized(); dirs.append(v)
    FW.append((dt, Vector(c), sp, dirs))
CONF = []
CCOLS = [(0.95, 0.3, 0.6), (1.0, 0.8, 0.2), (0.2, 0.7, 1.0), (0.95, 0.95, 0.95), (0.3, 0.85, 0.4)]
for ci, col in enumerate(CCOLS):
    m = smat(f"conf{ci}", col, ST)
    cb_ = STR.Batch(f"conf{ci}_0"); cb_.box((0.3, 0.2, 0.015), (0, 0, 0), m); base = cb_.done(); base.visible_shadow = False
    CONF.append((base, [_R.uniform(0, 1) for _ in range(4)]))
    for j in range(1, 22):
        o = bpy.data.objects.new(f"conf{ci}_{j}", base.data); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False
        CONF.append((o, [_R.uniform(0, 1) for _ in range(4)]))

SUNP = Vector((SX - 5.0, Y_OUT - 75.0, 24.0))     # where the sun bursts open, up over the backstretch
HERO = Vector((SX + 0.8, Y_OUT - 16.0, 4.6))      # where he hangs in the air for his close-up
YS = Y_OUT + SIT_AHEAD                            # Shaq
T_PASS = B["over"] + 0.85                         # right over Shaq's head


def goose_path(t):
    """out of the sun -> slow-mo hero hang -> screaming low over Shaq -> across the line -> victory climb"""
    t0, tg, to, tw = B["nowhere"] + 0.2, B["goose"], B["over"], B["wins"]
    if t < t0:
        return None
    if t < tg:                                    # dives out of the sun
        u = (t - t0) / (tg - t0); e = 1 - (1 - u) ** 2.2
        return SUNP.lerp(HERO, e) + Vector((0, 0, 3.0 * math.sin(math.pi * e)))
    if t < to:                                    # slow motion: barely drifting
        u = (t - tg) / (to - tg)
        return HERO + Vector((0, 3.2 * u, 0.35 * math.sin(math.pi * u)))
    h2 = HERO + Vector((0, 3.2, 0))
    if t < T_PASS:                                # accelerates down at Shaq
        u = (t - to) / (T_PASS - to); e = u * u
        return Vector((SX + 0.4, lerp(h2.y, YS, e), lerp(h2.z, 2.35, e)))
    if t < tw:                                    # on to the line
        u = (t - T_PASS) / (tw - T_PASS)
        return Vector((SX + 0.4, lerp(YS, FIN, u), lerp(2.35, 3.0, u)))
    d = t - tw                                    # victory climb
    return Vector((SX + 0.4 + 0.8 * d, FIN + 10.0 * d, 3.0 + 1.6 * d * d + 2.0 * d))


def flap_rate(t):
    return 2.4 if B["goose"] <= t < B["over"] else 8.0


def goose_star(t):
    gp = goose_path(t)
    if gp is None:
        return None
    slow = B["goose"] <= t < B["over"]
    ft = (B["goose"] + (t - B["goose"]) * 2.4 / 7.5) if slow else t * 8.0 / 7.5
    pitch = -22.0 if t < B["goose"] else (18.0 if t >= B["wins"] else (-12.0 if t >= B["over"] else -4.0))
    goose_fly(ft, gp.x, gp.y, gp.z, 0.0, pitch)
    # sparkle trail: where he was a moment ago
    for k, o in enumerate(TRAIL):
        tk = t - 0.03 * (k + 1)
        pk = goose_path(tk)
        if pk is None or (B["goose"] <= t < B["over"] and k > 22):
            o.location = (0, -3000, -500); continue
        j = Vector((math.sin(k * 2.3 + t * 9), math.cos(k * 1.7 + t * 7), math.sin(k * 3.1))) * 0.18 * (k / 12)
        o.location = pk + Vector((0, -1.0, 1.4)) + j
        sc = 1.25 * (1 - k / len(TRAIL)) * (0.7 + 0.3 * math.sin(t * 30 + k)); o.scale = (sc, sc, sc)
    return gp


def sun_fx(t):
    t0 = B["nowhere"]
    if not (t0 <= t < B["goose"] + 0.4):
        SUN.location = (0, -3000, -500); RAYS.location = (0, -3000, -500); return
    u = ease(clamp((t - t0) / 0.35)) * (1 - ease(clamp((t - B["goose"]) / 0.4)))
    SUN.location = SUNP; SUN.scale = (6.0 * u,) * 3
    RAYS.location = SUNP; RAYS.scale = (u, u, u)
    RAYS.rotation_euler = (0, 0.55 * (t - t0), 0)    # fan faces down the track, slowly spinning


def aura_fx(t, gp):
    if gp is not None and B["goose"] - 0.2 <= t < B["over"] + 0.2:
        AURA.location = gp + Vector((0, 0, 1.3)); sc = 2.3 + 0.15 * math.sin(t * 5); AURA.scale = (sc, sc * 1.1, sc)
    else:
        AURA.location = (0, -3000, -500)


def fireworks(t):
    for dt, c, sp, dirs in FW:
        tb = B["wins"] + dt; a = t - tb
        for o, d in zip(sp, dirs):
            if a < 0 or a > 1.7:
                o.location = (0, -3000, -500); continue
            r = 10.0 * a * (1 - 0.32 * a)
            o.location = Vector((c.x, FIN + c.y, c.z)) + d * r - Vector((0, 0, 1.4 * a * a))
            sc = max(0.05, 1.0 - a / 1.7) * (1.3 if a < 0.12 else 1.0); o.scale = (sc, sc, sc)


def confetti(t):
    a0 = t - (B["wins"] + 0.1)
    for i, (o, r) in enumerate(CONF):
        if a0 < 0:
            o.location = (0, -3000, -500); continue
        a = a0 - 0.6 * r[3]
        if a < 0:
            o.location = (0, -3000, -500); continue
        x = SX - 5.0 + 11.0 * r[0] + 0.35 * math.sin(a * 3 + i)
        y = FIN - 5.0 + 9.0 * r[1] + 0.3 * math.cos(a * 2.5 + i)
        z = max(0.02, 9.5 + 3.0 * r[2] - 1.1 * a)
        o.location = (x, y, z)
        o.rotation_euler = (a * 5 + i, a * 3.7 + i * 0.5, i) if z > 0.02 else (0, 0, i)


def s06_goose(t):
    reset(t)
    PONY_REST = Y_OUT
    sit_in_dirt(SX, PONY_REST + SIT_AHEAD, 1.0, "stare" if t < B["nowhere"] + 0.4 else ("shocked" if t < B["laugh"] else "sad"))
    horse_pose(PONY, SX, PONY_REST + PONY_Y_OFF, 0, t, 0.0, lie=1.0)
    gp = goose_star(t)
    sun_fx(t); aura_fx(t, gp); fireworks(t); confetti(t)
    if t > B["laugh"] - 0.4:
        field_at(t, pack_finish)
    if t < B["nowhere"]:                          # then...
        cam((SX + 1.3, Y_OUT + 3.6 + SIT_AHEAD - 1.15, 1.0), (SX, Y_OUT + SIT_AHEAD - 0.6, 0.9), 28)
    elif t < B["goose"]:                          # out of nowhere: the sky splits open
        u = ease(clamp((t - B["nowhere"]) / (B["goose"] - B["nowhere"])))
        tgt = SUNP.lerp(gp if gp is not None else SUNP, 0.25 + 0.6 * u)
        cam(vlerp((SX + 2.6, YS + 3.5, 0.7), (SX + 2.0, YS + 1.2, 0.9), u), tuple(tgt), lerp(22, 30, u), amp=0.03 + 0.08 * u, t=t)
    elif t < B["over"]:                           # THE GOOSE REF, riding a goose: slow-mo hero orbit
        u = (t - B["goose"]) / (B["over"] - B["goose"]); a = math.radians(lerp(-55, 115, ease(u)))
        c = gp + Vector((0, 0, 1.0))
        cam(tuple(c + Vector((7.2 * math.cos(a), 7.2 * math.sin(a), 0.4 + 1.2 * math.sin(math.pi * u)))), tuple(c), 30)
    elif t < B["wins"]:                           # flies right over him: worm's-eye from his feet
        sh = 0.1 * max(0.0, 1 - abs(t - T_PASS) / 0.5)
        cam((SX + 1.0, YS + 2.4, 0.3), (SX - 0.2, YS - 4.0, 2.9), 16, amp=0.01 + sh, t=t)
    elif t < B["laugh"]:                          # and wins the whole Derby: fireworks
        cam((-11.5, FIN - 6.0, 2.0), (SX + 6.0, FIN + 4.0, 7.0), 17)
    elif t < B["last"]:                           # the field comes past him
        cam((-6.0, Y_OUT - 9.0, 1.6), (SX, Y_OUT, 1.0), 20)
    else:                                         # Shaq finishes last
        cam((SX + 7.0, Y_OUT - 7.0, 4.0), (SX, Y_OUT + 1.0, 0.6), 22)


SHOTS = [
    ("s01_hook", 0.0, B["s02"], s01_hook, False),
    ("s02_gate", B["s02"], B["s03"], s02_gate, False),
    ("s03_carry", B["s03"], B["s04"], s03_carry, False),
    ("s04_ride", B["s04"], B["s05"], s04_ride, False),
    ("s05_out", B["s05"], B["s06"], s05_out, False),
    ("s06_goose", B["s06"], DUR, s06_goose, False),
]

if __name__ == "__main__":
    run(SHOTS, DUR)
