"""Ep11: What if the goose ref got fired and the NFL replaced it with a crew of grandmas?  Field set, Goof cast.
Beat times live in beats.json (timed to words.json).  python3 scene.py chunk|multi|times|plan ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="field")
from goof import *
from field import *
from goose import goose_template, hero_goose, waddle
import street as STR
import world as WD
TAU = 2 * math.pi

TM = json.load(open(os.path.join(HERE, "timing.json")))
DUR = TM[-1]["end"] + 0.35
B = json.load(open(os.path.join(HERE, "beats.json")))
RED, GOLD_, WHT, BLUE = (0.8, 0.05, 0.1), (0.98, 0.75, 0.1), (0.97, 0.97, 0.97), (0.0, 0.2, 0.58)
build_field(endzone=(0.75, 0.05, 0.1), crowd_cols=[RED, GOLD_, WHT, BLUE, RED, (0.2, 0.2, 0.22)])
LOS = 0.0
CHIEFS = dict(football=True, helmet=RED, helmet_stripe=WHT, jersey=RED, trim=GOLD_, shorts=WHT, socks=RED, shoes=WHT)
BILLS = dict(football=True, helmet=WHT, helmet_stripe=RED, jersey=BLUE, trim=RED, shorts=WHT, socks=BLUE, shoes=WHT)
PF = ("determined", "shocked", "scared", "sad", "hyped", "smug")
mahomes = Goof("mahomes", 1.9, dict(CHIEFS, number=15), dict(skin=(0.72, 0.5, 0.36), build=1.15), faces=PF)
kelce = Goof("kelce", 1.95, dict(CHIEFS, number=87), dict(skin=(0.95, 0.8, 0.68), build=1.3), faces=PF)
allen = Goof("allen", 1.98, dict(BILLS, number=17), dict(skin=(0.93, 0.77, 0.64), build=1.3), faces=PF + ("stern",))
OL = [Goof(f"ol{i}", 1.95, dict(CHIEFS, number=n), dict(skin=s, build=1.6), faces=PF)
      for i, (n, s) in enumerate([(62, (0.4, 0.27, 0.18)), (65, (0.92, 0.75, 0.62)), (52, (0.5, 0.33, 0.22))])]
BD = [Goof(f"bd{i}", 1.95, dict(BILLS, number=n), dict(skin=s, build=1.5), faces=PF)
      for i, (n, s) in enumerate([(91, (0.45, 0.3, 0.2)), (95, (0.9, 0.73, 0.6)), (58, (0.36, 0.24, 0.16)), (23, (0.6, 0.42, 0.3))])]
PLAYERS = [mahomes, kelce, allen] + OL

# ---------------------------------------------------------------- the crew: seven grandmas
HAIR = [(0.93, 0.93, 0.95), (0.72, 0.72, 0.76), (0.8, 0.76, 0.95), (0.96, 0.96, 0.97), (0.85, 0.85, 0.88), (0.65, 0.66, 0.7), (0.9, 0.86, 0.98)]
SKN = [(0.95, 0.8, 0.7), (0.55, 0.37, 0.25), (0.88, 0.7, 0.58), (0.4, 0.27, 0.18), (0.93, 0.76, 0.64), (0.62, 0.43, 0.31), (0.97, 0.83, 0.74)]
SKIRT = [(0.45, 0.35, 0.6), (0.3, 0.32, 0.45), (0.55, 0.3, 0.4), (0.25, 0.4, 0.45), (0.5, 0.45, 0.35), (0.35, 0.3, 0.5), (0.6, 0.35, 0.45)]
GF = ("stern", "hyped", "smug", "shocked", "determined", "sad")
GR = []
for i in range(7):
    g = Goof(f"granny{i}", 1.55, dict(stripes=True, sleeves=True, pants=(0.12, 0.12, 0.14), shoes=(0.35, 0.25, 0.2), socks=(0.9, 0.85, 0.8)),
             dict(skin=SKN[i], hair=HAIR[i], hair_style="bun", glasses=True, female=True, build=1.3, brows=HAIR[i]), faces=GF)
    s = g.s
    bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.26 * s, radius2=0.17 * s, depth=0.36 * s, location=(0, 0, 0))
    sk = bpy.context.object; sk.data.materials.append(smat("skirt" + str(i), SKIRT[i], "slab")); sk.parent = g.hips; sk.location = (0, 0, -0.1 * s)
    GR.append(g)
G0 = GR[0]                              # the head grandma: purse, soap, casserole
PU = smat("purse", (0.55, 0.12, 0.25), "slab")
purse = empty("purse", (0, 0, 0), G0.limbs["L"]["hand"])
cube((0.26 * G0.s, 0.1 * G0.s, 0.2 * G0.s), (0, 0, -0.16 * G0.s), PU, purse)
cube((0.03, 0.03, 0.14 * G0.s), (0, 0, -0.03 * G0.s), PU, purse)
soap = cube((0.11, 0.06, 0.05), (0, 0, -50), smat("soap", (1.0, 0.75, 0.85), "slab"))
BUB = smat("bubble", (0.95, 0.97, 1.0), "slab")
bubbles = [sphere(0.03 + 0.012 * (i % 3), (0, 0, -50), BUB, None, seg=8) for i in range(10)]
FLAGM = smat("flag", (1.0, 0.85, 0.05), "slab")
FLAGS = [cube((0.16, 0.16, 0.04), (0, 0, -50), FLAGM) for _ in range(7)]

# Mahomes' giant puffy November jacket
OR = smat("puffy", (0.95, 0.45, 0.1), "slab")
jacket = empty("jacket", (0, 0, 0), mahomes.torso)
for k, (z, r) in enumerate([(0.08, 0.28), (0.22, 0.31), (0.36, 0.29), (0.47, 0.24)]):      # quilted rings
    o = sphere(1.0, (0, 0.0, z * mahomes.s), OR, jacket, seg=12); o.scale = (r * mahomes.s * 1.15, r * mahomes.s * 0.95, 0.09 * mahomes.s)
hood = sphere(1.0, (0, -0.12 * mahomes.s, 0.58 * mahomes.s), smat("hoodfur", (0.95, 0.92, 0.85), "slab"), jacket, seg=10)
hood.scale = (0.2 * mahomes.s, 0.12 * mahomes.s, 0.08 * mahomes.s)
jacket.scale = (0, 0, 0)
SLV = []
for side in ("L", "R"):
    o = sphere(1.0, (0, 0, -0.08 * mahomes.s), OR, mahomes.limbs[side]["sh"], seg=10); o.scale = (0.11 * mahomes.s, 0.11 * mahomes.s, 0.19 * mahomes.s)
    o2 = sphere(1.0, (0, 0, -0.1 * mahomes.s), OR, mahomes.limbs[side]["el"], seg=10); o2.scale = (0.09 * mahomes.s, 0.09 * mahomes.s, 0.16 * mahomes.s)
    SLV += [o, o2]
for o in SLV:
    o["full"] = tuple(o.scale); o.scale = (0, 0, 0)


def wear_jacket(on):
    jacket.scale = (1, 1, 1) if on else (0, 0, 0)
    for o in SLV:
        o.scale = o["full"] if on else (0, 0, 0)


# picnic: checkered blanket + casserole, parked until the picnic
picnic = empty("picnic", (0, -300, 0))
RW = smat("checkr", (0.85, 0.12, 0.12), "slab"); WW = smat("checkw", (0.96, 0.96, 0.94), "slab")
for a in range(6):
    for b in range(6):
        cube((0.5, 0.5, 0.012), (-1.25 + a * 0.5, -1.25 + b * 0.5, 0.012), RW if (a + b) % 2 else WW, picnic)
cube((0.5, 0.36, 0.1), (0, 0, 0.07), smat("dish", (0.9, 0.92, 0.95), "slab", gloss=True), picnic)
cube((0.44, 0.3, 0.03), (0, 0, 0.12), smat("casserole", (0.95, 0.6, 0.15), "slab"), picnic)

# the goose ref: fired, then back in a trench coat and fedora
REFT = goose_template("refgoose_tpl", ref=True)
REF = hero_goose(REFT, "ref_goose")
TAN = smat("trench", (0.62, 0.5, 0.33), "slab"); HAT = smat("fedora", (0.18, 0.15, 0.12), "slab")
coat = empty("coat", (0, 0, 0), REF)
bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.47, radius2=0.25, depth=0.74, location=(0, 0, 0))
c = bpy.context.object; c.data.materials.append(TAN); c.parent = coat; c.location = (0, -0.02, 0.5)
for sx in (-1, 1):   # popped lapels
    l_ = cube((0.05, 0.16, 0.2), (sx * 0.17, 0.2, 0.78), TAN, coat); l_.rotation_euler = (math.radians(-20), 0, math.radians(sx * 25))
bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.21, radius2=0.14, depth=0.2, location=(0, 0, 0))
c = bpy.context.object; c.data.materials.append(TAN); c.parent = coat; c.location = (0, 0.22, 0.9); c.rotation_euler = (math.radians(-18), 0, 0)
cyl(0.2, 0.025, (0, 0.42, 1.27), HAT, coat); cyl(0.11, 0.14, (0, 0.42, 1.34), HAT, coat)
fired_box = cube((0.36, 0.28, 0.22), (0, -300, -50), smat("cardbox", (0.72, 0.58, 0.4), "slab"))
coat.scale = (0, 0, 0)
spot = None
bpy.ops.object.light_add(type="SPOT", location=(0, -300, 12))
spot = bpy.context.object; spot.data.energy = 0; spot.data.spot_size = math.radians(30); spot.data.spot_blend = 0.4
SUN = [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"][0]
SUN_E = SUN.data.energy
BG = bpy.context.scene.world.node_tree.nodes["Background"]
BG_C = tuple(BG.inputs[0].default_value); BG_S = BG.inputs[1].default_value

# cookies for everybody at the end
CK = smat("cookie", (0.72, 0.48, 0.22), "slab"); CHIP = smat("chip", (0.2, 0.12, 0.06), "slab")
COOKIES = []
for p in PLAYERS + GR:
    o = cyl(0.09 * p.s, 0.02, (0, 0.06 * p.s, -0.04 * p.s), CK, p.limbs["R"]["hand"]); o.rotation_euler = (math.pi / 2, 0, 0)
    o.scale = (0, 0, 0); COOKIES.append(o)
goose_cookie = cyl(0.08, 0.018, (0, 0.62, 1.12), CK, REF); goose_cookie.rotation_euler = (math.pi / 2, 0, 0); goose_cookie.scale = (0, 0, 0)
make_football()
build_crowd_field(rows=10, density=float(os.environ.get("CROWD", "0.55")))


# ---------------------------------------------------------------- helpers
def lights(level=1.0, spot_at=None):
    SUN.data.energy = SUN_E * level
    BG.inputs[1].default_value = BG_S * (0.08 + 0.92 * level)
    if spot_at is None:
        spot.data.energy = 0; spot.location = (0, -300, 12)
    else:
        spot.location = (spot_at[0], spot_at[1] - 4, 11); spot.data.energy = 16000
        d = Vector(spot_at) - spot.location
        spot.rotation_euler = Vector((0, 0, -1)).rotation_difference(d).to_euler()


def park(*objs):
    for o in objs:
        if isinstance(o, Goof):
            o.root.location = (0, -300, 0); o.root.rotation_euler = (0, 0, 0)
        else:
            o.location = (0, -300, -50)


def reset(t):
    lights(1.0)
    park(*PLAYERS, *BD, *GR, REF, soap, *bubbles, *FLAGS, fired_box)
    picnic.location = (0, -300, 0)
    coat.scale = (0, 0, 0); wear_jacket(False)
    for o in COOKIES:
        o.scale = (0, 0, 0)
    goose_cookie.scale = (0, 0, 0)
    place_ball((0, 0, -50), False)


def stand(p, x, y, face, ex="determined", **kw):
    p.root.rotation_euler = (0, 0, 0)
    p.set_face(ex); p.pose(x, y, face, **kw)


def stance(p, x, y, face, ex="determined"):
    p.set_face(ex)
    p.pose(x, y, face, crouch=0.25, lean=35, armL=(60, 10), armR=(30, 10), elL=20, elR=20, knL=45, knR=45, legL=-30, legR=-30)


def lay(p, x, y, face=0.0, ex="shocked", sit=0.0):
    """flat on his back; sit 0..1 props him up on his elbows"""
    p.set_face(ex)
    p.pose(0, 0, 0, z=0.0015, armL=(lerp(0, -40, sit), lerp(120, 25, sit)), armR=(lerp(0, -40, sit), lerp(120, 25, sit)), elL=20, elR=20,
           legL=-10, legR=8, knL=15, knR=10)
    p.root.rotation_euler = (math.radians(lerp(90, 50, sit)), 0, -math.radians(face))
    p.root.location = (x, y, 0.16)


def sit(p, x, y, face, ex="hyped", eat=0.0, t=0.0):
    """sitting on the blanket, legs out, maybe shoveling casserole"""
    p.set_face(ex)
    ph = (math.sin(t * 6 + x) + 1) / 2 * eat
    p.pose(x, y, face, z=-p.base_h + 0.18, legL=-85, legR=-85, knL=10, knR=10, lean=-5,
           armR=(lerp(40, 110, ph), 15), elR=lerp(40, 120, ph), armL=(40, 20), elL=60)


def throw_flag(f, t, t0, frm, to, dur=0.9):
    if t < t0:
        f.location = (0, -300, -50); return
    u = clamp((t - t0) / dur)
    f.location = WD.ball_arc(Vector(frm), Vector((to[0], to[1], 0.03)), u, 2.2).to_tuple()
    f.rotation_euler = (u * 14, u * 9, u * 3) if u < 1 else (0, 0, 0.5)


def granny_signal(g, x, y, face, t, kind="flag", ex="stern"):
    """ref signals, grandma style"""
    g.set_face(ex)
    if kind == "flag":       # arm up, throwing motion
        g.pose(x, y, face, armR=(20, 150), elR=15, armL=(10, 15), elL=20)
    elif kind == "yards":    # both arms out, flapping
        w = 15 * math.sin(t * 8)
        g.pose(x, y, face, armL=(0, 90 + w), armR=(0, 90 - w), elL=10, elR=10)
    elif kind == "wag":      # finger wag
        g.pose(x, y, face, armR=(80, 25), elR=50 + 25 * math.sin(t * 14), armL=(10, 20), elL=60, lean=8)
    else:
        g.pose(x, y, face, armL=(15, 15), armR=(15, 15), elL=40, elR=40)


def crew(t, spots, face_to=None, ex="stern", skip=()):
    for i, (g, (x, y)) in enumerate(zip(GR, spots)):
        if i in skip:
            continue
        f = facing(x, y, *face_to) if face_to else 180
        stand(g, x, y, f, ex, armL=(10, 15), armR=(10, 15), elL=40 + 10 * math.sin(t * 2 + i), elR=40)


LINEUP = [(-4.5 + 1.5 * i, LOS + 9.0) for i in range(7)]
REFSPOTS = [(-2.0, LOS + 6.5), (6.5, LOS + 11.0), (-HW + 1.2, LOS + 3.0), (HW - 1.2, LOS - 2.0), (4.2, LOS - 9.0), (-6.0, LOS - 6.5), (-7.0, LOS + 13.0)]


def defense(t, engaged=False):
    """Bills D across the line from the Chiefs"""
    for i, d in enumerate(BD[:3]):
        x = -1.3 + 1.3 * i
        if engaged:
            d.set_face("determined")
            d.pose(x + 0.05, LOS + 0.55, 180, crouch=0.15, lean=40, armL=(80, 10), armR=(80, 10), elL=30, elR=30, legL=-20, legR=25, knL=30, knR=20)
        else:
            stance(d, x, LOS + 0.7, 180)
    stand(BD[3], 2.6, LOS + 5.0, 180, "determined", crouch=0.12, lean=15, armL=(20, 30), armR=(20, 30), elL=40, elR=40)


def refs(t, skip=(0,), face_to=(0, LOS)):
    for i, (g, (x, y)) in enumerate(zip(GR, REFSPOTS)):
        if i in skip:
            continue
        stand(g, x, y, facing(x, y, *face_to), "stern", armL=(10, 15), armR=(10, 15), elL=40 + 8 * math.sin(t * 2 + i), elR=40)


# ---------------------------------------------------------------- shots
def s01_hook(t):
    reset(t)
    if t < B["grandmas"]:                # the goose ref, fired, carrying its box out
        x, y = 1.0, LOS - 2.0 - 1.2 * t
        waddle(REF, t, x, y, 180, speed=0.5, s=1.3)
        fired_box.location = (x + 0.42, y + 0.05, 0.11)
        look((x + 2.4, y - 3.2, 1.0), (x, y, 0.8), 28)
        return
    walk = clamp((t - B["grandmas"]) / 3.0)
    spots = [(x, lerp(LOS + 22, y, ease(walk))) for x, y in LINEUP]
    if t < B["teams"]:
        for i, (g, (x, y)) in enumerate(zip(GR, spots)):
            g.set_face("stern" if i % 2 else "smug")
            g.pose(x, y, 180, armL=(15, 12), armR=(15, 12), elL=30, elR=30, **(run_cycle(t + i, 7, 18) if walk < 1 else {}))
    else:                                # Chiefs vs Bills, the crew spread out at their ref spots
        refs(t, skip=())
        for i, o in enumerate(OL):
            stance(o, -1.3 + 1.3 * i, LOS - 0.7, 0)
        stand(mahomes, 0, LOS - 4.5, 0, "determined", armR=(25, 15), elR=100)
        stand(kelce, 3.6, LOS - 0.9, 0, "determined", crouch=0.15, lean=20)
        defense(t)
    if t < B["seven"]:                   # a crew of grandmas walks out: wide
        look((7.0, LOS - 1.0, 3.0), (0, LOS + 12, 1.0), 24)
    elif t < B["zero"]:                  # seven of them: dolly across the faces
        u = (t - B["seven"]) / (B["zero"] - B["seven"])
        x = lerp(-4.5, 4.5, u)
        look((x, LOS + 5.8, 1.35), (x, LOS + 9.0, 1.2), 28)
    elif t < B["teams"]:                 # zero rules knowledge: one of them holding the flag upside down, confused
        g = GR[3]; g.set_face("shocked"); g.pose(*LINEUP[3], 180, armR=(70, 10), elR=30, head=15)
        look((LINEUP[3][0] + 0.5, LINEUP[3][1] - 2.2, 1.3), (LINEUP[3][0], LINEUP[3][1], 1.1), 30)
        FLAGS[0].location = (LINEUP[3][0] - 0.25, LINEUP[3][1] - 0.45, 0.95)
    else:                                # Chiefs versus Bills. let's go.
        look((0.8, LOS - 15, 5.0), (0, LOS + 2, 1.0), 24)


def chiefs_play(t, snap):
    """Chiefs on offense at midfield: line, Mahomes drops back"""
    for i, o in enumerate(OL):
        stance(o, -1.3 + 1.3 * i, LOS - 0.7, 0)
    d = ease(clamp((t - snap) / 1.0))
    my = LOS - 1.6 - 3.0 * d
    return my


def s02_jacket(t):
    reset(t)
    my = chiefs_play(t, B["snap"])
    on = t > B["jacket_on"]
    wear_jacket(on)
    stopped = t > B["flag1"]
    mahomes.set_face("determined" if not stopped else ("sad" if on else "shocked"))
    mahomes.pose(0, my, 0 if not stopped else 160, crouch=0.05, armR=(25, 15), elR=100, armL=(20, 25) if not on else (0, 45), elL=40 if not on else 10,
                 **(run_cycle(t, 9, 25) if B["snap"] < t < B["snap"] + 1.0 else {}))
    h = mahomes.hand_world("R"); place_ball((h.x, h.y + 0.08, h.z + 0.04)); spiral(0, (0, 1, 0.3))
    stand(kelce, 3.6, LOS + (2.0 if t > B["snap"] else -0.9), 0, "determined")
    # grandma: throws the flag, marches over, puts the coat on him, signals ten yards
    gx, gy = -3.2, my + 2.6
    walk = ease(clamp((t - B["jacket"]) / 1.0))
    x, y = lerp(gx, -0.6, walk), lerp(gy, my + 0.9, walk)
    if t < B["flag1"] + 0.6:
        granny_signal(G0, gx, gy, facing(gx, gy, 0, my), t, "flag")
    elif t < B["ten"]:
        granny_signal(G0, x, y, facing(x, y, 0, my), t, "wag" if walk >= 1 else "stand")
    else:
        granny_signal(G0, x, y, 90, t, "yards", "smug")
    throw_flag(FLAGS[0], t, B["flag1"], (gx, gy, 1.7), (0.4, my + 1.0))
    refs(t, skip=(0,), face_to=(0, my))
    defense(t, engaged=B["snap"] < t < B["flag1"] + 0.4)
    if t < B["flag1"]:                   # the snap: behind the line
        look((0.6, LOS - 11, 2.4), (0, LOS + 3, 1.3), 26)
    elif t < B["jacket"]:                # flag: on grandma
        look((gx - 1.6, gy - 2.6, 1.4), (gx, gy, 1.3), 30)
    elif t < B["sweetheart"]:            # she puts a coat on him: two-shot
        look((2.8, my - 1.2, 1.6), (-0.3, my + 0.4, 1.3), 26)
    else:                                # it's November, sweetheart
        look((x + 2.1, y - 0.4, 1.35), (x, y, 1.2), 30)


AY = LOS - 5.0                         # Allen's sack spot


def allen_fall(t, t0, sit_t=None, ex="shocked"):
    """knocked flat on his back (head toward +y, he was facing -y), then props himself up on his elbows"""
    a = ease(clamp((t - t0) / 0.4))
    sit_ = ease(clamp((t - sit_t) / 0.5)) if sit_t is not None else 0.0
    allen.set_face(ex)
    allen.pose(0, AY, 180, z=0.0015, armL=(lerp(40, lerp(0, -40, sit_), a), lerp(30, lerp(120, 25, sit_), a)),
               armR=(lerp(40, lerp(0, -40, sit_), a), lerp(30, lerp(120, 25, sit_), a)), elL=20, elR=20,
               legL=lerp(0, -10, a), legR=lerp(0, 8, a), knL=15 * a, knR=10 * a)
    ang = lerp(90 * a, 55, sit_) if a >= 1 else 90 * a
    allen.root.rotation_euler = (math.radians(ang), 0, -math.radians(180))
    allen.root.location = (0, AY, 0.16 * math.sin(math.radians(ang)))


def s03_potty(t):
    reset(t)
    sk = B["sack"]
    for i, d in enumerate(BD[:3]):       # Allen's line, beaten
        stance(d, -1.3 + 1.3 * i, AY - 2.6, 180, "scared" if t > sk else "determined")
    if t < sk:                           # drops back (toward +y), two Chiefs come through clean
        d = ease(clamp((t - B["s03"]) / 0.9))
        stand(allen, 0, AY - 2.0 + 2.0 * d, 180, "determined" if t < sk - 0.4 else "scared", armR=(25, 15), elR=100, **(run_cycle(t, 9, 25) if d < 1 else {}))
        h = allen.hand_world("R"); place_ball((h.x, h.y - 0.08, h.z + 0.04)); spiral(0, (0, 1, 0.3))
        for i, o in enumerate(OL[:2]):
            u = clamp((t - B["s03"]) / (sk - B["s03"]))
            x0 = -3.0 + 6.0 * i
            stand(o, lerp(x0, -0.35 + 0.7 * i, u), lerp(AY - 6.0, AY - 0.7, u), facing(x0, AY - 6.0, 0, AY), "determined",
                  lean=25, armL=(70, 10), armR=(70, 10), elL=20, elR=20, **run_cycle(t, 10, 30))
    else:
        allen_fall(t, sk, B["badword"] - 0.5, "stern" if t < B["flag2"] else ("shocked" if t < B["soap"] else "sad"))
        for i, o in enumerate(OL[:2]):
            x = -1.0 + 2.0 * i
            stand(o, x, AY - 1.4, facing(x, AY - 1.4, 0, AY) + 180, "hyped", armL=(0, 150), armR=(0, 150), elL=10, elR=10)
        place_ball((0.9, AY + 0.4, 0.15), True)
    WD.settle()
    mouth = allen.neck.matrix_world @ Vector((0, allen.fy + 0.03 * allen.s, 0.12 * allen.s))
    gx, gy = 2.4, AY - 3.2
    sx, sy = mouth.x + 0.62, mouth.y - 0.15          # kneeling-height spot beside his face
    walk = ease(clamp((t - (B["fifteen"] + 0.8)) / 0.8))
    x, y = lerp(gx, sx, walk), lerp(gy, sy, walk)
    if t < B["fifteen"]:
        granny_signal(G0, gx, gy, facing(gx, gy, 0, AY), t, "flag" if t > B["flag2"] - 0.3 else "stand", "stern")
    elif t < B["soap"]:
        granny_signal(G0, x, y, facing(x, y, mouth.x, mouth.y), t, "yards" if walk < 0.05 else "stand", "stern")
    else:                                # bent over him, facing his mouth, scrubbing
        G0.set_face("stern")
        G0.pose(sx, sy, facing(sx, sy, mouth.x, mouth.y), armR=(lerp(60, 85, 0.5 + 0.5 * math.sin(t * 16)), 8), elR=25, armL=(30, 20), elL=60,
                lean=35, crouch=0.12, head=20)
        soap.location = mouth + Vector((0.05 * math.sin(t * 16), 0, 0.02)); soap.rotation_euler = (0, 0, t * 3)
        for k, b_ in enumerate(bubbles):
            ph = ((t * 0.9) + k / len(bubbles)) % 1.0
            b_.location = (mouth.x + 0.3 * math.sin(k * 2.3 + t), mouth.y + 0.2 * math.cos(k * 1.7), mouth.z + 1.2 * ph)
    throw_flag(FLAGS[1], t, B["flag2"], (gx, gy, 1.7), (1.0, AY - 0.8))
    if t < sk + 0.6:                     # the sack: side-on
        look((5.0, AY - 1.0, 1.6), (0, AY - 0.3, 1.0), 26)
    elif t < B["flag2"]:                 # one bad word: in his face
        look((0.5, AY - 1.4, 1.15), (mouth.x, mouth.y, mouth.z), 30)
    elif t < B["soap"]:                  # flag, potty mouth, fifteen yards
        look((gx - 1.4, gy - 2.6, 1.4), (gx, gy, 1.3), 28)
    elif t < B["fifty"]:                 # washing his mouth out with soap: side-on, both faces
        look((mouth.x - 0.3, mouth.y - 2.4, 1.15), ((mouth.x + sx) / 2, (mouth.y + sy) / 2, mouth.z + 0.15), 28)
    else:                                # on the fifty yard line: wide
        look((7.0, AY - 4.0, 4.5), (0, AY, 0.5), 24)


PY = LOS + 6.0                         # picnic spot


def s04_eat(t):
    reset(t)
    stp = B["stop"]
    if t < B["picnic"]:
        u = clamp((t - B["route"]) / (stp - B["route"]))
        ky = lerp(PY - 6, PY - 1.2, u)
        moving = u < 1
        kelce.set_face("determined" if t < stp else "shocked")
        kelce.pose(0.5, ky, 0, lean=15 if moving else 0, armL=(60 * math.sin(t * 12), 25) if moving else (10, 15), armR=(60 * math.sin(t * 12 + 3), 25) if moving else (10, 15),
                   elL=70 if moving else 30, elR=70 if moving else 30, **(run_cycle(t, 11, 35) if moving else {}))
        thin = t > B["thin"]
        G0.set_face("stern" if not thin else "sad")
        if thin:                         # pinches his cheek
            G0.pose(0.5, ky + 0.85, 180, armR=(150, 20), elR=40, armL=(20, 20), elL=40, head=-25)
        else:
            G0.pose(0.5, ky + 1.1, 180, armL=(0, 90), armR=(0, 90), elL=5, elR=5)   # STOP. arms out.
        if t < stp:
            look((3.0, ky - 2.5, 1.6), (0.5, ky + 2, 1.3), 26)
        elif t < B["thin"]:              # grandma stops the whole game
            look((3.2, ky + 0.2, 1.5), (0.5, ky + 0.5, 1.3), 26)
        else:                            # he looks thin
            look((2.2, ky + 0.45, 1.6), (0.5, ky + 0.45, 1.6), 30)
        return
    # the entire Chiefs offense on a picnic blanket eating casserole
    picnic.location = (0, PY, 0)
    seats = [(kelce, -1.6, 0.0), (mahomes, 1.6, 0.0), (OL[0], 0.0, 1.65), (OL[1], -1.1, -1.4), (OL[2], 1.1, -1.4)]
    wear_jacket(True)
    for i, (p, dx, dy) in enumerate(seats):
        sit(p, dx, PY + dy, facing(dx, PY + dy, 0, PY), "hyped", eat=1.0, t=t)
    G0.set_face("smug")
    G0.pose(-0.4, PY + 2.1, 180, armR=(70, 10), elR=60, armL=(60, 15), elL=70, lean=10)
    for i, g in enumerate(GR[1:]):
        x, y = [(-3.5, PY + 2.5), (3.4, PY + 2.4), (-3.2, PY - 2.4), (3.3, PY - 2.6), (2.0, PY + 3.4), (-2.0, PY + 3.5)][i]
        stand(g, x, y, facing(x, y, 0, PY), "hyped", armL=(10, 15), armR=(10, 15), elL=40, elR=40)
    if t < B["clock"]:                   # the picnic: medium, slow push
        u = ease((t - B["picnic"]) / (B["clock"] - B["picnic"]))
        look(vlerp((4.5, PY - 5.5, 2.6), (3.2, PY - 4.0, 2.0), u), (0, PY, 0.6), 26)
    else:                                # the clock is still running: wide, high
        look((-6.0, PY - 9.0, 5.5), (0, PY, 0.5), 24)


def s05_goose(t):
    reset(t)
    dk = B["dark"]
    lv = 1.0 - ease(clamp((t - dk) / 0.5))
    gy = lerp(LOS - 22, LOS - 7.0, ease(clamp((t - B["steps"]) / 5.0)))
    gx = 0.0
    coat.scale = (1, 1, 1)
    lit = t > B["steps"] - 0.2
    lights(max(lv, 0.18), (gx, gy, 0.8) if lit else None)
    staring = t > B["coat"]
    waddle(REF, t, gx, gy, 0, speed=0.0 if staring else 0.5, s=1.45, honk=t > B["job"] + 1.4 and (t * 3) % 1 < 0.5)
    # everybody on the field turns to look
    for i, g in enumerate(GR):
        x, y = -4.5 + 1.5 * i, LOS + 0.5
        stand(g, x, y, facing(x, y, gx, gy) if t > B["reveal"] else 0, "shocked" if t > B["reveal"] else "stern",
              armL=(10, 15), armR=(10, 15), elL=40, elR=40)
    for i, p in enumerate((mahomes, kelce, allen)):
        x, y = -2 + 2 * i, LOS + 2.5
        stand(p, x, y, facing(x, y, gx, gy) if t > B["reveal"] else 0, "scared" if t > B["reveal"] else "determined")
    if t < dk:                           # the stadium: lights about to go
        look((7.0, LOS - 8.0, 4.5), (0, LOS + 2, 1.0), 24)
    elif t < B["reveal"]:                # footsteps: low, the spotlight finds something walking in
        if t < B["steps"]:
            look((0.6, LOS - 2.5, 0.35), (gx, LOS - 14, 0.6), 24)
        else:                            # low on the feet walking in through the spotlight
            look((gx + 0.9, gy + 3.2, 0.35), (gx, gy, 0.45), 26)
    elif t < B["coat"]:                  # it's the goose: medium, slow push
        u = ease((t - B["reveal"]) / (B["coat"] - B["reveal"]))
        look(vlerp((gx + 1.5, gy + 5.5, 1.2), (gx + 1.0, gy + 3.6, 1.2), u), (gx, gy, 1.1), 28)
    elif t < B["job"]:                   # in a trench coat: tilt up from the coat to the fedora
        u = ease((t - B["coat"]) / (B["job"] - B["coat"]))
        look((gx + 0.7, gy + 2.4, 0.9), (gx, gy, lerp(0.6, 1.7, u)), 30)
    else:                                # and it wants its fucking job back
        look((gx + 0.25, gy + 1.6, 1.6), (gx, gy, 1.75), 32)


def s06_end(t):
    reset(t)
    coat.scale = (1, 1, 1)
    hit, hk, fl = B["purse"], B["honk"], B["flags"]
    gx, gy = 0.0, LOS + 1.6
    # the standoff
    v = t - hit
    if v <= 0:
        spin = 0.0
    elif v < 0.45:                       # BONK: spun halfway round
        spin = 2.6 * ease(v / 0.45)
    else:                                # shakes it off and turns back to face her for the honk
        spin = 2.6 * (1 - ease(clamp((v - 0.6) / max(0.2, hk - 0.15 - hit - 0.6))))
    if t < B["final"]:
        lunge = 0.35 * ease(clamp((t - hk) / 0.2)) * (1 - clamp((t - hk - 1.0) / 0.3))
        waddle(REF, t, gx + 0.6 * clamp(v / 0.4) if v > 0 else gx, gy - lunge, 180 + math.degrees(spin), speed=0.2 if not (0 < v < 0.45) else 0.0, s=1.45,
               honk=hk < t < hk + 1.2 and (t * 3) % 1 < 0.5)
        G0.set_face("stern" if v < 0 else "smug")
        sw = clamp((t - (hit - 0.35)) / 0.35)
        G0.pose(gx - 0.2, gy - 1.6, 0, armL=(lerp(-40, 120, sw), lerp(20, 60, sw)), elL=10, armR=(15, 15), elR=40, lean=lerp(-5, 15, sw))
        for i, g in enumerate(GR[1:]):
            a = math.radians(200 + i * 28)
            x, y = gx + 4.2 * math.cos(a), gy + 4.2 * math.sin(a)
            if t < fl:
                stand(g, x, y, facing(x, y, gx, gy), "stern", armL=(10, 15), armR=(10, 15), elL=40, elR=40)
            else:
                granny_signal(g, x, y, facing(x, y, gx, gy), t, "flag")
            throw_flag(FLAGS[i], t, fl + 0.05 * i, (x, y, 1.6), (gx + 0.3 * math.cos(i * 1.3), gy + 0.3 * math.sin(i * 1.3)))
        for i, p in enumerate(PLAYERS):
            a = math.radians(-20 + i * 30)
            x, y = gx + 7.5 * math.cos(a), gy + 7.5 * math.sin(a)
            stand(p, x, y, facing(x, y, gx, gy), "shocked" if t > hit else "scared")
        if t < hit - 0.4:                # grandma versus goose at midfield
            look((7.0, gy - 1.0, 1.0), (0, gy - 0.8, 1.0), 24)
        elif t < hk:                     # the purse
            look((gx + 3.6, gy - 1.2, 1.4), (gx - 0.1, gy - 0.8, 1.15), 26)
        elif t < fl:                     # the goose honks
            look((gx + 3.6, gy - 1.2, 1.4), (gx - 0.1, gy - 0.8, 1.15), 26)
        else:                            # every grandma throws a flag at once
            look((5.0, gy - 6.0, 3.6), (gx, gy, 1.2), 24)
        return
    # final: nobody knows. everybody got a cookie.
    ck = t > B["cookie"] - 0.3
    for o in COOKIES:
        o.scale = (1, 1, 1) if ck else (0, 0, 0)
    goose_cookie.scale = (1, 1, 1) if ck else (0, 0, 0)
    waddle(REF, t, gx, gy - 0.4, 180, speed=0.2, s=1.45)
    for i, f in enumerate(FLAGS):
        f.location = (gx + 0.35 * math.cos(i * 1.3), gy + 0.35 * math.sin(i * 1.3), 0.03)
    row = PLAYERS + GR
    for i, p in enumerate(row):
        x = (-2.25 + 0.75 * i) if i < 7 else (-1.9 + 0.75 * (i - 7)); y = gy + (1.0 if i < 7 else 1.8)
        stand(p, x, y, 180, "hyped" if ck else "shocked", armR=(70, 10) if ck else (10, 12), elR=60 if ck else 30, armL=(10, 12), elL=30)
    look((0.0, gy - 5.6, 1.5), (0.0, gy + 0.8, 1.05), 28)


SHOTS = [
    ("s01_hook", 0.0, B["s02"], s01_hook, False),
    ("s02_jacket", B["s02"], B["s03"], s02_jacket, False),
    ("s03_potty", B["s03"], B["s04"], s03_potty, False),
    ("s04_eat", B["s04"], B["s05"], s04_eat, False),
    ("s05_goose", B["s05"], B["s06"], s05_goose, False),
    ("s06_end", B["s06"], DUR, s06_end, False),
]

if __name__ == "__main__":
    run(SHOTS, DUR)
