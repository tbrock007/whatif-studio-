"""Ep50: What if the Jets' quarterback spot was literally cursed?
No logos.  python3 scene.py chunk|multi|times|plan ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="field")
from goof import *
from field import *
import street as STR
import world as WD
from mathutils import Matrix, Euler, Vector
from blocky import blockify
from goose import goose_template, hero_goose, waddle
from street import sign_text
import random as _rnd
import random
TAU = 2 * math.pi

TM = json.load(open(os.path.join(HERE, "timing.json"))) if os.path.exists(os.path.join(HERE, "timing.json")) else [dict(end=40.0)]
DUR = TM[-1]["end"] + 0.8
WD.CAM.data.clip_end = 3000
WD.ball.hide_render = True
for _c in WD.ball.children_recursive:
    _c.hide_render = True
WD.ball.location = (0, -3000, -500)
_R = _rnd.Random(50)
JGR, JWH = (0.07, 0.3, 0.2), (0.97, 0.97, 0.97)                  # Jets green, white
OGR, OGD = (0.1, 0.27, 0.18), (1.0, 0.72, 0.1)                   # Green Bay-ish green, gold
OPP1, OPP2 = (0.15, 0.2, 0.3), (0.9, 0.9, 0.92)
GRN, GLD, WHT_, RED_ = (0.09, 0.3, 0.2), (0.98, 0.74, 0.12), (0.97, 0.97, 0.97), (0.78, 0.08, 0.1)
BLK = (0.07, 0.07, 0.08)
_before = set(bpy.data.objects)
build_field(endzone=JGR, crowd_cols=[JGR, JWH, WHT_, JGR, (0.2, 0.2, 0.22), JGR])


def merge_static(objs, name):
    objs = [o for o in objs if o.name in bpy.data.objects and o.parent is None and o.type in ("MESH", "FONT") and not o.hide_render]
    if len(objs) < 2:
        return
    for o in bpy.data.objects:
        o.select_set(False)
    fonts = [o for o in objs if o.type == "FONT"]
    if fonts:
        with bpy.context.temp_override(selected_objects=fonts, selected_editable_objects=fonts, active_object=fonts[0], object=fonts[0]):
            bpy.ops.object.convert(target="MESH")
    objs = [bpy.data.objects[o.name] for o in objs if o.name in bpy.data.objects]
    with bpy.context.temp_override(selected_objects=objs, selected_editable_objects=objs, active_object=objs[0], object=objs[0]):
        bpy.ops.object.join()
    objs[0].name = name


def crowd_with_hole(rows=10, density=0.5):
    items = []

    def fan(x, y, z):
        rz = -math.atan2(0 - x, 0 - y)
        R = Matrix.Rotation(rz, 4, "Z")
        items.append((random.choice(WD._fan_body), Matrix.Translation((x, y, z)) @ R))
        items.append((random.choice(WD._fan_head), Matrix.Translation((x, y, z + 0.44 + random.uniform(-0.02, 0.04))) @ R))
    for sgn in (-1, 1):
        for r in range(rows):
            x = sgn * (HW + 6 + r * 0.9)
            y = -(GL + EZ) - 4
            while y < GL + EZ + 4:
                if random.random() < density:
                    fan(x + random.uniform(-0.1, 0.1), y + random.uniform(-0.1, 0.1), 0.5 + r * 0.5)
                y += 0.8
    for sgn in (-1, 1):
        for r in range(rows):
            y = sgn * (GL + EZ + 7 + r * 0.9)
            x = -HW - 12
            while x < HW + 12:
                if random.random() < density :
                    fan(x + random.uniform(-0.1, 0.1), y, 0.5 + r * 0.5)
                x += 0.8
    return merge_instances("crowd", items)


random.seed(50)
CROWD = crowd_with_hole(rows=10, density=0.5)
CROWD.visible_shadow = False
_tmpl = set(getattr(WD, "_fan_body", [])) | set(getattr(WD, "_fan_head", []))
merge_static([o for o in bpy.data.objects if o not in _before and o not in _tmpl and o is not CROWD], "field_static")
SC = bpy.context.scene
wn = SC.world.node_tree.nodes["Background"]
wn.inputs[0].default_value = (0.42, 0.68, 0.95, 1); wn.inputs[1].default_value = 0.6
for o in bpy.data.objects:
    if o.type == "LIGHT" and o.data.type == "AREA":
        o.hide_render = True; o.data.energy = 0.0


def V(x, y, z=0.0):
    return Vector((x, y, z))


def M(name, col, gloss=False):
    return smat(name, col, "slab", gloss=gloss)


INK = M("ink", (0.03, 0.03, 0.035)); WHT = M("white", (0.96, 0.96, 0.96))
STEEL = M("steel", (0.62, 0.64, 0.68), gloss=True)

# ================================================================ props
POWM = STR.glow("pow", (1.0, 0.95, 0.4), 5.0, alpha=0.9)
POW = ico("powburst", 0.3, (0, -3000, -500), POWM, None, 1); POW.visible_shadow = False
SMOKEM = STR.glow("smoke", (0.72, 0.62, 0.48), 0.8, alpha=0.75)
SMOKE = [ico(f"smoke{k}", 0.4, (0, -3000, -500), SMOKEM, None, 1) for k in range(12)]
for o in SMOKE:
    o.visible_shadow = False
STARS = [ico(f"star{k}", 0.06, (0, -3000, -500), STR.glow("starm", (1.0, 0.9, 0.2), 4.0), None, 1) for k in range(3)]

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


def stand(g, p, face, ex="smug", z=0.0, **kw):
    g.set_face(ex)
    g.pose(p.x, p.y, face, **kw)
    if z:
        g.root.location.z = z


def seat_hips(g, p):
    WD.settle()
    h = g.hips.matrix_world.translation
    g.root.location += p - h
    g._z = 1.0
    WD.settle()


def sit_at(g, p, face, ex=None, lean=0, armL=(25, 15), armR=(25, 15), elL=40, elR=40, head=0, legs=-85, **kw):
    if ex:
        g.set_face(ex)
    g.pose(p.x, p.y, face, z=0.5, legL=legs, legR=legs, knL=85, knR=85, lean=lean, armL=armL, armR=armR, elL=elL, elR=elR, head=head, **kw)
    seat_hips(g, p)


def floor_snap(g, z=0.0):
    WD.settle()
    lo = min((ob.matrix_world @ Vector(c)).z for ob in g.root.children_recursive if ob.type == "MESH" and ob.visible_get() for c in ob.bound_box)
    g.root.location.z += z - lo
    WD.settle()


def lie(g, x, y, face, ex="flop", arms=(10, 70), legs=(0, 0), z=0.0):
    g.set_face(ex)
    g.pose(0, 0, 0, armL=arms, armR=arms, elL=10, elR=10, legL=legs[0], legR=legs[1], knL=10, knR=10)
    g._z = 1.0
    r = g.root; r.rotation_mode = "XYZ"
    r.rotation_euler = Euler((-math.pi / 2 * 0.985, 0, -math.radians(face)), "XYZ")
    r.location = (x, y, 0)
    floor_snap(g, z)


def walk(g, p, face, t, ex="smug", speed=7.0, amp=22, run=False):
    s_ = math.sin(t * speed)
    if run:
        amp = 40; s_ = math.sin(t * speed * 1.6)
    g.set_face(ex)
    g.pose(p.x, p.y, face, legL=amp * s_, legR=-amp * s_, knL=max(0, -s_) * 45 + 5, knR=max(0, s_) * 45 + 5,
           armL=(-amp * s_ * 0.9, 8), armR=(amp * s_ * 0.9, 8), elL=30 if run else 15, elR=30 if run else 15, lean=12 if run else 0)


def arms_up(g, p, face, ex="hyped", t=0.0, z=0.0):
    w = 8 * math.sin(t * 11)
    g.set_face(ex)
    g.pose(p.x, p.y, face, armL=(0, 150 + w), armR=(0, 150 - w), elL=15, elR=15, lean=-6, head=-12, legL=-4, legR=4)
    if z:
        g.root.location.z = z; WD.settle()


def tuck(g, p, face, rot=0.0):
    """cannonball: knees to chest, arms hugging them"""
    g.set_face("hyped")
    g.pose(0, 0, 0, legL=-100, legR=-100, knL=120, knR=120, armL=(70, -10), armR=(70, -10), elL=80, elR=80, lean=25)
    g._z = 1.0
    r = g.root; r.rotation_mode = "XYZ"; r.rotation_euler = (rot, 0, -math.radians(face)); r.location = p
    WD.settle()


def hold(o, g, side="R", off=(0, 0, -0.02), rot=(0, 0, 0)):
    WD.settle()
    o.matrix_world = g.limbs[side]["hand"].matrix_world @ Matrix.Translation(off) @ Euler(rot).to_matrix().to_4x4()


def hold2(o, g, fwd=0.32, z=1.2, face=0.0):
    """held in front with both hands (book, calculator, contract)"""
    WD.settle()
    hL = g.limbs["L"]["hand"].matrix_world.translation; hR = g.limbs["R"]["hand"].matrix_world.translation
    o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, -math.radians(face)); o.location = (hL + hR) / 2 + V(0, 0, 0.12)


def impact(t, t_hit, p, size=1.0, dur=0.25):
    a = t - t_hit
    if not (0 <= a < dur) or p is None:
        return
    k = a / dur
    POW.location = p; sc = (0.5 + 1.2 * k) * size; POW.scale = (sc * (1 - k * 0.5),) * 3


def puffs(t, t0, p, n=10, spread=1.5, life=1.4, size=1.0):
    for k, o in enumerate(SMOKE[:n]):
        a = t - t0 - k * 0.02


def ko_stars(t, head, r=0.32):
    for k, o in enumerate(STARS):
        a = t * 6.0 + k * TAU / 3
        o.location = head + V(r * math.cos(a), r * math.sin(a), 0.32 + 0.04 * math.sin(t * 14 + k)); o.scale = (1.4,) * 3


# ================================================================ timing straight from the aligned words
WJ = json.load(open(os.path.join(HERE, "words.json"))) if os.path.exists(os.path.join(HERE, "words.json")) else {}
LS = {ln["id"]: ln["start"] for ln in TM if "id" in ln}


def W(lid, word, nth=0):
    """global start time of the nth word in a line containing `word` (case-insensitive)"""
    hits = [s for s, e, w in WJ.get(lid, []) if word.lower() in w.lower()]
    return LS[lid] + hits[min(nth, len(hits) - 1)] if hits else LS.get(lid, 0.0)


def L(lid):
    return LS[lid]


# ================================================================ cast
FACES = ("determined", "shocked", "hyped", "smug", "sad", "scared", "stern", "flop", "bored", "stare")
SKINS = [(0.36, 0.23, 0.15), (0.93, 0.77, 0.64), (0.6, 0.42, 0.3), (0.45, 0.3, 0.2), (0.9, 0.73, 0.6), (0.75, 0.55, 0.4)]
OP1, OP2 = (0.1, 0.16, 0.36), (0.75, 0.1, 0.12)


def BG(name, h, kit, look, faces=FACES):
    g = Goof(name, h, kit, look, faces=faces)
    blockify(g, kit, look)
    return g


def JK(n):
    return dict(football=True, helmet=JGR, helmet_stripe=JWH, jersey=JGR, trim=JWH, shorts=JWH, socks=JGR, shoes=BLK, sleeves=True, number=n)


def OK_(n):
    return dict(football=True, helmet=OP1, helmet_stripe=OP2, jersey=OP1, trim=OP2, shorts=(0.75, 0.75, 0.78), socks=OP1, shoes=BLK, sleeves=True, number=n)


QB = [BG(f"qb{k}", 1.9, JK(n), dict(skin=SKINS[(1, 3, 4)[k]], build=1.15), FACES) for k, n in enumerate((8, 4, 12))]
CTR = BG("center", 1.95, JK(65), dict(skin=SKINS[2], build=1.75), ("determined", "shocked", "scared", "sad"))
OL = [BG(f"ol{k}", 1.95, JK(n), dict(skin=SKINS[(0, 1)[k]], build=1.7), ("determined", "shocked", "scared", "sad")) for k, n in enumerate((70, 77))]
DEF = [BG(f"def{k}", 1.9, OK_(n), dict(skin=SKINS[(0, 4)[k]], build=1.3), ("hyped", "smug", "determined", "shocked")) for k, n in enumerate((24, 31))]
ROBOT = BG("robot", 1.95, JK(0), dict(skin=(0.72, 0.74, 0.78), build=1.5), ("stare", "stern", "smug", "shocked"))
PEOPLE = QB + [CTR] + OL + DEF + [ROBOT]
WD.settle()
ROBOT.pose(0, 0, 0); WD.settle()
_ha = head_of(ROBOT)
_ant = cyl(0.02, 0.35, (0, 0, 0), M("antenna", (0.5, 0.5, 0.55)), None, 6); _ant.location = _ha + V(0, 0, 0.45)
_bulb = sphere(0.06, (0, 0, 0), STR.glow("antbulb", (1.0, 0.15, 0.1), 4.0), None); _bulb.location = _ha + V(0, 0, 0.64)
for _o in (_ant, _bulb):
    WD.settle(); mw = _o.matrix_world.copy(); _o.parent = ROBOT.head; _o.matrix_parent_inverse = ROBOT.head.matrix_world.inverted(); _o.matrix_world = mw

# ---- the goat
GOAT = empty("goat")
GOATM = M("goatfur", (0.95, 0.95, 0.93))
_gb = sphere(1.0, (0, 0, 0.7), GOATM, GOAT); _gb.scale = (0.26, 0.48, 0.28)
for sx in (-1, 1):
    for sy in (-1, 1):
        cyl(0.05, 0.5, (sx * 0.14, sy * 0.3, 0.25), GOATM, GOAT, 6)
        cyl(0.055, 0.06, (sx * 0.14, sy * 0.3, 0.02), INK, GOAT, 6)
cyl(0.09, 0.3, (0, 0.42, 0.95), GOATM, GOAT, 8).rotation_euler = (math.radians(-40), 0, 0)
_gh = sphere(1.0, (0, 0.55, 1.12), GOATM, GOAT); _gh.scale = (0.13, 0.2, 0.13)
for sx in (-1, 1):
    h_ = cyl(0.025, 0.28, (sx * 0.07, 0.5, 1.32), M("horn", (0.45, 0.38, 0.3)), GOAT, 6); h_.rotation_euler = (math.radians(-35), sx * 0.3, 0)
    e_ = cube((0.14, 0.05, 0.06), (sx * 0.15, 0.5, 1.15), GOATM, GOAT); e_.rotation_euler = (0, sx * 0.4, 0)
    sphere(0.025, (sx * 0.07, 0.72, 1.17), INK, GOAT)
cyl(0.03, 0.14, (0, 0.68, 0.96), M("goatbeard", (0.85, 0.85, 0.82)), GOAT, 6)
GOAT.location = (0, -3000, -500)

# ---- the goose QB, in a green jersey
TPL = goose_template(); GOOSE = hero_goose(TPL, "goose")
TPL.location = (0, -3000, -500)
_sh = sphere(1.0, (0, 0, 0.6), M("jetsshirt", JGR), GOOSE); _sh.scale = (0.31, 0.5, 0.3)
for loc, rot in (((0.315, -0.02, 0.64), (math.pi / 2, 0, math.pi / 2)), ((-0.315, -0.02, 0.64), (math.pi / 2, 0, -math.pi / 2))):
    tx = sign_text("QB", 0.2, (0.98, 0.98, 0.98), (0, 0, 0)); tx.parent = GOOSE; tx.matrix_parent_inverse = Matrix.Identity(4); tx.location = loc; tx.rotation_euler = rot
GOOSE.location = (0, -3000, -500)

# ================================================================ props
BALL = make_football(); BALL.location = (0, -3000, -500)
BOLTM = STR.glow("bolt", (1.0, 0.95, 0.45), 8.0)
BOLT = [cube((0.16, 0.16, 1.6), (0, -3000, -500), BOLTM) for _ in range(14)]
SPARK = [cube((0.05, 0.05, 0.25), (0, -3000, -500), STR.glow("spark", (1.0, 0.85, 0.3), 6.0)) for _ in range(12)]
CLOUD = empty("cloud")
for k in range(9):
    ico(f"cl{k}", _R.uniform(1.4, 2.2), (_R.uniform(-2.6, 2.6), _R.uniform(-1.6, 1.6), _R.uniform(-0.4, 0.5)), M("cloudm", (0.25, 0.26, 0.3)), CLOUD, 1)
CLOUD.location = (0, -3000, -500)
PROPS = [BALL, POW, *SMOKE, *STARS, *BOLT, *SPARK]
BASESC = {o.name: tuple(o.scale) for o in PROPS}
TUNY = 12.0                                                       # tunnel mouth in the sideline wall
_tm = cube((0.4, 3.0, 2.6), (HW + 5.0, TUNY, 1.3), M("tunnelm", (0.04, 0.04, 0.05)))


# ================================================================ helpers
def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    park(*PROPS, GOAT, GOOSE)
    for o in PROPS:
        o.scale = BASESC[o.name]; o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0)
    GOATM.diffuse_color = (0.95, 0.95, 0.93, 1)
    CLOUD.location = (0, -3000, -500); CLOUD.scale = (1, 1, 1)


def fwd(face):
    return V(math.sin(math.radians(face)), math.cos(math.radians(face)), 0)


def face_to(a, b):
    return math.degrees(math.atan2(b.x - a.x, b.y - a.y))


def head_pos(g):
    return head_of(g)


def palm(g, side="R"):
    WD.settle(); return g.limbs[side]["hand"].matrix_world.translation.copy()


SCRIM = V(0, -10.0)                                               # line of scrimmage: the offence faces -y
QBSPOT = SCRIM + V(0, 1.2)


def formation(t, qb=True):
    stand(CTR, SCRIM + V(0, 0.15), 180, "determined", crouch=0.35, lean=30, armL=(45, 5), armR=(45, -5), knL=40, knR=40)
    for k, g in enumerate(OL):
        stand(g, SCRIM + V((-0.95, 0.95)[k], 0.25), 180, "determined", crouch=0.35, lean=28, armL=(40, 10), armR=(40, 10), knL=40, knR=40)
    for k, g in enumerate(DEF):
        stand(g, SCRIM + V((-1.2, 1.4)[k], -2.6 - 1.5 * k), 0, "smug", crouch=0.2, lean=10, armL=(30, 10), armR=(30, 10))


def cloud_over(p, t, h=11.0):
    CLOUD.location = V(p.x, p.y, h + 0.3 * math.sin(t * 1.3)); CLOUD.rotation_euler = (0, 0, t * 0.1)


def strike(t, t0, target, life=0.45):
    """a zig-zag bolt from the cloud down onto target, flickering"""
    a = t - t0
    if not (0 <= a < life) or (int(a * 30) % 3 == 2):
        return False
    top = V(target.x, target.y, 11.0)
    n = len(BOLT)
    pts = [top.lerp(target, k / n) + V(0.35 * math.sin(k * 2.7 + t0 * 9), 0.3 * math.cos(k * 1.9 + t0 * 7), 0) for k in range(n + 1)]
    pts[-1] = target
    for k, o in enumerate(BOLT):
        p0, p1 = pts[k], pts[k + 1]; d = p1 - p0
        o.location = (p0 + p1) / 2
        o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
        o.scale = (0.16, 0.16, d.length)
    for k, o in enumerate(SPARK):
        ang = k * TAU / len(SPARK)
        o.location = target + V(math.cos(ang) * (0.2 + 1.5 * a), math.sin(ang) * (0.2 + 1.5 * a), 0.2 + 1.2 * a)
        o.rotation_euler = (ang, a * 9, 0)
    return True


def fried(g, t, t0, p, face=180):
    """jolted stiff for half a second, then flat on his back smoking"""
    a = t - t0
    if a < 0.5:
        g.set_face("shocked")
        g.pose(p.x + 0.04 * math.sin(t * 80), p.y, face, armL=(160, 50), armR=(160, -50), elL=0, elR=0, legL=-10, legR=10)
        WD.settle(); g.root.location.z += 0.15 * abs(math.sin(a * 30))
    else:
        lie(g, p.x, p.y - 0.4, face, "flop", arms=(170, 40))
        puffs(t, t0 + 0.5, head_pos(g) + V(0, 0, 0.2), n=6, spread=0.5, life=2.0, size=0.6)
        ko_stars(t, head_pos(g))


def snap_to(qpos, t, tsnap):
    u = clamp((t - tsnap) / 0.25)
    BALL.location = (SCRIM + V(0, 0.45, 0.2)).lerp(qpos + V(0, -0.25, 1.0), u); BALL.rotation_euler = (math.pi / 2, 0, 0)


def side_cam(t, amp=0.0, d=5.5, h=2.6, aim_y=0.3, lens=24):
    """from the side and a step behind the QB spot, up high: the line is in front of him, never between"""
    cam(V(QBSPOT.x + d, QBSPOT.y - 2.4, h + 1.2), V(QBSPOT.x, QBSPOT.y, 1.2), lens, amp=amp, t=t)   # front-side and high, over the line


def goose_head():
    WD.settle(); return GOOSE.matrix_world @ Vector((0, 0.43, 1.16))


# ================================================================ shots
def s00_hook(t):
    reset(t)
    formation(t)
    stand(QB[0], QBSPOT, 180, "determined", crouch=0.15, armL=(50, 10), armR=(50, -10), elL=40, elR=40)
    cloud_over(QBSPOT, t)
    u = ease(clamp(t / 3.0))
    cam(V(lerp(14.0, 7.0, u), QBSPOT.y + lerp(8.0, 4.0, u), lerp(6.0, 4.0, u)), V(QBSPOT.x, QBSPOT.y, lerp(2.0, 6.0, u)), 22)


def s01_qb1(t):
    reset(t)
    tsnap, tlight = W("01_qb1", "touches"), W("01_qb1", "lightning")
    formation(t)
    cloud_over(QBSPOT, t)
    if t < tlight:
        stand(QB[0], QBSPOT, 180, "determined", crouch=0.15, armL=(50, 10), armR=(50, -10), elL=40, elR=40)
        if t > tsnap - 0.3:
            snap_to(QBSPOT, t, tsnap - 0.3)
        else:
            BALL.location = SCRIM + V(0, 0.45, 0.2); BALL.rotation_euler = (math.pi / 2, 0, 0)
        side_cam(t)
    else:
        fried(QB[0], t, tlight, QBSPOT)
        strike(t, tlight, head_pos(QB[0]) + V(0, 0, 0.3))
        BALL.location = QBSPOT + V(0.6, -0.8, 0.15)
        side_cam(t, amp=0.06 if t - tlight < 0.6 else 0.0, d=4.8, h=2.2)


def s02_qb2(t):
    reset(t)
    tback, tstruck, tthird, tleaves = W("02_qb2", "backup"), W("02_qb2", "struck"), W("02_qb2", "third"), W("02_qb2", "leaves")
    formation(t)
    cloud_over(QBSPOT, t)
    lie(QB[0], QBSPOT.x - 3.0, QBSPOT.y + 1.5, 90, "flop", arms=(170, 40))
    puffs(t, L("02_qb2"), head_pos(QB[0]) + V(0, 0, 0.2), n=5, spread=0.4, life=2.5, size=0.5)
    if t < tstruck:
        u = clamp((t - tback) / 1.0)
        p = V(QBSPOT.x + 4.0, QBSPOT.y + 2.0).lerp(QBSPOT, ease(u))
        if u < 1:
            walk(QB[1], p, face_to(p, QBSPOT), t, "scared", run=True)
        else:
            stand(QB[1], QBSPOT, 180, "scared", crouch=0.15, armL=(50, 10), armR=(50, -10), elL=40, elR=40)
        side_cam(t)
    elif t < tthird - 0.2:
        fried(QB[1], t, tstruck, QBSPOT)
        strike(t, tstruck, head_pos(QB[1]) + V(0, 0, 0.3))
        side_cam(t, amp=0.06 if t - tstruck < 0.6 else 0.0, d=4.8, h=2.2)
    else:                                                     # the third-stringer just walks into the tunnel and leaves
        u = clamp((t - tthird + 0.2) / max(0.8, tleaves - tthird + 1.0))
        p = V(HW - 0.5, TUNY - 6.0).lerp(V(HW + 5.3, TUNY), u)
        walk(QB[2], p, face_to(p, V(HW + 5.3, TUNY)), t, "bored")
        cam(V(HW - 6.0, TUNY - 9.0, 2.2), V(HW + 2.5, TUNY - 1.5, 1.3), 24)


def s03_goat(t):
    reset(t)
    treal, tsnap, tlight = W("03_goat", "real"), W("03_goat", "snap"), W("03_goat", "lightning")
    formation(t)
    cloud_over(QBSPOT, t)
    GOAT.location = (QBSPOT.x, QBSPOT.y, 0); GOAT.rotation_euler = (0, 0, math.pi)
    if t < tlight:
        if t > tsnap - 0.2:
            snap_to(QBSPOT + V(0, 0.2, -0.3), t, tsnap - 0.2)
        else:
            BALL.location = SCRIM + V(0, 0.45, 0.2); BALL.rotation_euler = (math.pi / 2, 0, 0)
        if t < treal + 0.4:
            cam(V(QBSPOT.x + 3.4, QBSPOT.y + 1.2, 1.4), V(QBSPOT.x, QBSPOT.y - 0.3, 0.9), 26)    # a real goat, side-on
        else:
            side_cam(t, d=4.5, h=2.0)
    else:
        a = t - tlight
        burnt = clamp(a / 0.3)
        GOATM.diffuse_color = (lerp(0.95, 0.18, burnt), lerp(0.95, 0.12, burnt), lerp(0.93, 0.08, burnt), 1)
        if a < 0.5:
            GOAT.location = (QBSPOT.x + 0.04 * math.sin(t * 80), QBSPOT.y, 0.15 * abs(math.sin(a * 30)))
        else:
            GOAT.location = (QBSPOT.x, QBSPOT.y, 0.0); GOAT.rotation_euler = (0, math.pi / 2, math.pi)     # legs up, cooked
            puffs(t, tlight + 0.5, QBSPOT + V(0, 0, 0.8), n=8, spread=0.6, life=2.0, size=0.7)
        strike(t, tlight, QBSPOT + V(0, 0, 1.2))
        side_cam(t, amp=0.06 if a < 0.6 else 0.0, d=4.5, h=2.0)


def s04_robot(t):
    reset(t)
    tten, thits, tthrow = W("04_robot", "ten"), W("04_robot", "hits"), W("04_robot", "throwing")
    formation(t)
    cloud_over(QBSPOT, t)
    if t < thits:
        stand(ROBOT, QBSPOT, 180, "stare", crouch=0.1, armL=(50, 10), armR=(50, -10), elL=40, elR=40)
        if t < tten + 0.5:
            hd = head_pos(ROBOT); park(CTR.root, *[o.root for o in OL]); cam(hd + V(1.9, -2.3, 0.5), hd + V(0, 0, -0.35), 28)
        else:
            side_cam(t)
        return
    a = t - thits
    strike(t, thits, head_pos(ROBOT) + V(0, 0, 0.4))
    if a < 0.6:
        ROBOT.set_face("shocked"); ROBOT.pose(QBSPOT.x + 0.04 * math.sin(t * 90), QBSPOT.y, 180, armL=(160, 50), armR=(160, -50))
        side_cam(t, amp=0.06, d=4.8, h=2.2)
        return
    ROBOT.set_face("smug")                                   # rebooted wrong: turns round and fires it to the other team
    turn = clamp((a - 0.6) / 0.4)
    ROBOT.pose(QBSPOT.x, QBSPOT.y, lerp(180, 0, turn), armR=(160, -10) if t < tthrow + 0.3 else (110, 0), elR=60 if t < tthrow + 0.3 else 10)
    hold(BALL, ROBOT, "R", off=(0, 0.03, -0.05), rot=(math.pi / 2, 0, 0))
    cp = V(QBSPOT.x + 2.0, QBSPOT.y + 7.0)
    stand(DEF[1], cp, 180, "hyped", armL=(150, 20), armR=(150, -20))
    if t > tthrow + 0.3:
        u = clamp((t - tthrow - 0.3) / 0.8)
        BALL.location = WD.ball_arc(head_pos(ROBOT) + V(0, 0.2, 0.2), cp + V(0, 0, 2.0), u, 2.5)
    for k, o in enumerate(SPARK):
        o.location = head_pos(ROBOT) + V(0.3 * math.sin(t * 20 + k), 0.3 * math.cos(t * 17 + k), 0.2 + 0.2 * math.sin(t * 13 + k))
    park(CTR.root, *[o.root for o in OL])
    cam(V(QBSPOT.x - 2.2, QBSPOT.y - 3.2, 2.6), V(QBSPOT.x + 1.0, QBSPOT.y + 4.5, 1.3), 22)    # over his shoulder: straight to the other team


def s05_goose(t):
    reset(t)
    tno, tcrowd = W("05_goose", "lightning"), W("05_goose", "crowd")
    formation(t)
    cloud_over(QBSPOT, t)
    waddle(GOOSE, t, QBSPOT.x, QBSPOT.y, 180, speed=0.0, s=1.4, honk=t > tcrowd - 0.1)
    if tno - 0.2 < t < tno + 0.4:                            # the cloud tries... and fizzles: the bolt stops short
        a = t - tno + 0.2
        top = V(QBSPOT.x, QBSPOT.y, 11.0)
        for k, o in enumerate(BOLT[:6]):
            p0 = top + V(0.3 * math.sin(k * 2.7), 0.3 * math.cos(k * 1.9), -k * 1.0); p1 = p0 + V(0, 0, -1.0)
            o.location = (p0 + p1) / 2; o.scale = (0.12, 0.12, 1.0 * (1 - a))
    hp = goose_head()
    if t < tcrowd - 0.3:
        cam(hp + V(5.5, -7.5, 2.2), hp + V(0, 0, 3.6), 18)                       # the goose under the cloud
    else:                                                    # the goose, honking at the sky, untouchable
        park(CTR.root, *[o.root for o in OL])                # line out of the close-up so they don't block the goose
        cam(hp + V(1.4, -1.9, 1.0), hp + V(0, 0, -0.15), 26, amp=0.03, t=t)


def s06_end(t):
    reset(t)
    tthrows, tcurse = W("06_end", "throws"), W("06_end", "curse")
    formation(t)
    cloud_over(QBSPOT, t)
    throws = [tthrows + 0.1 + k * 0.55 for k in range(4)]
    waddle(GOOSE, t, QBSPOT.x, QBSPOT.y, 180, speed=0.0, s=1.4, honk=any(0 <= t - x < 0.2 for x in throws))
    WD.settle(); bp = GOOSE.matrix_world @ Vector((0, 0.62, 1.05))
    done = [x for x in throws if x <= t]
    if done:                                                 # four picks, rapid fire
        last = max(done); k = throws.index(last)
        cp = V(QBSPOT.x + (-2.0, 2.5, -1.0, 1.5)[k], QBSPOT.y - (6.0, 8.0, 5.0, 9.0)[k])
        u = clamp((t - last) / 0.45)
        BALL.location = WD.ball_arc(bp, cp + V(0, 0, 1.9), u, 2.0)
        stand(DEF[k % 2], cp, 0, "hyped", armL=(150, 20), armR=(150, -20))
    if t < tcurse - 0.2:
        cam(V(QBSPOT.x + 6.0, QBSPOT.y + 3.0, 3.4), V(QBSPOT.x, QBSPOT.y - 4.5, 1.0), 22)
    else:
        hp = goose_head()
        park(CTR.root, *[o.root for o in OL])
        cam(hp + V(1.4, -2.0, 1.0), hp + V(0, 0, -0.15), 26)


SHOTS_ = [("s00_hook", None, s00_hook), ("s01_qb1", "01_qb1", s01_qb1), ("s02_qb2", "02_qb2", s02_qb2), ("s03_goat", "03_goat", s03_goat),
          ("s04_robot", "04_robot", s04_robot), ("s05_goose", "05_goose", s05_goose), ("s06_end", "06_end", s06_end)]
_st = [0.0 if l is None else L(l) - 0.12 for n, l, f in SHOTS_]
SHOTS = [(n, _st[i], _st[i + 1] if i + 1 < len(_st) else DUR, f, False) for i, (n, l, f) in enumerate(SHOTS_)]
if __name__ == "__main__":
    run(SHOTS, DUR)
