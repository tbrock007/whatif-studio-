"""Ep40: What if a big hit sent a receiver into the backrooms?  Made-up players, no logos.  python3 scene.py chunk|multi|times|plan ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="field", style=os.environ.get("STYLE_EP", "diorama"))
from goof import *
from field import *
import street as STR
import world as WD
from mathutils import Matrix, Euler, Vector
from blocky import blockify
from street import sign_text
import random as _rnd
TAU = 2 * math.pi

TM = json.load(open(os.path.join(HERE, "timing.json"))) if os.path.exists(os.path.join(HERE, "timing.json")) else [dict(end=40.0)]
DUR = TM[-1]["end"] + 0.6
B = json.load(open(os.path.join(HERE, "beats.json"))) if os.path.exists(os.path.join(HERE, "beats.json")) else {}
WD.CAM.data.clip_end = 3000
WD.ball.hide_render = True
for _c in WD.ball.children_recursive:
    _c.hide_render = True
WD.ball.location = (0, -3000, -500)
_R = _rnd.Random(40)
GRN, GLD, WHT_, RED_ = (0.09, 0.3, 0.2), (0.98, 0.74, 0.12), (0.97, 0.97, 0.97), (0.78, 0.08, 0.1)
NAVY, BLK, SILV = (0.08, 0.12, 0.3), (0.07, 0.07, 0.08), (0.7, 0.72, 0.76)
_before = set(bpy.data.objects)
build_field(endzone=RED_, crowd_cols=[RED_, WHT_, NAVY, RED_, (0.2, 0.2, 0.22), SILV])


def merge_static(objs, name):
    """hundreds of static field pieces (yard lines, hashes, numbers, posts, stands) -> one mesh: the farm's 2-CPU
    containers spend most of each frame syncing objects, not shading them"""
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

SEC_Y = 7.0                                                              # section 112: no mini fans here, our real fans sit in it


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
                if random.random() < density and not (sgn > 0 and abs(y) < SEC_Y and r < 7):
                    fan(x + random.uniform(-0.1, 0.1), y + random.uniform(-0.1, 0.1), 0.5 + r * 0.5)
                y += 0.8
    for sgn in (-1, 1):
        for r in range(rows):
            y = sgn * (GL + EZ + 7 + r * 0.9)
            x = -HW - 12
            while x < HW + 12:
                if random.random() < density:
                    fan(x + random.uniform(-0.1, 0.1), y, 0.5 + r * 0.5)
                x += 0.8
    return merge_instances("crowd", items)


import random
CROWD = crowd_with_hole(rows=int(os.environ.get("CROWD_ROWS", "10")), density=float(os.environ.get("CROWD_DEN", "0.5")))
CROWD.visible_shadow = False                                    # thousands of fans casting shadows = the farm's slowest frame
print("crowd polys", len(CROWD.data.polygons))
_tmpl = set(getattr(WD, "_fan_body", [])) | set(getattr(WD, "_fan_head", []))
merge_static([o for o in bpy.data.objects if o not in _before and o not in _tmpl and o is not CROWD], "field_static")
SC = bpy.context.scene
SC.view_settings.exposure = float(os.environ.get("EXPO", "0.0"))
wn = SC.world.node_tree.nodes["Background"]
wn.inputs[0].default_value = (0.42, 0.68, 0.95, 1); wn.inputs[1].default_value = 0.6
_wt = SC.world.node_tree
_bg2 = _wt.nodes.new("ShaderNodeBackground"); _bg2.inputs[0].default_value = (0.45, 0.72, 1.0, 1); _bg2.inputs[1].default_value = 1.0
_lp = _wt.nodes.new("ShaderNodeLightPath"); _mx = _wt.nodes.new("ShaderNodeMixShader")
_wo = next(n for n in _wt.nodes if n.type == "OUTPUT_WORLD")
_wt.links.new(_lp.outputs["Is Camera Ray"], _mx.inputs[0]); _wt.links.new(wn.outputs[0], _mx.inputs[1]); _wt.links.new(_bg2.outputs[0], _mx.inputs[2])
_wt.links.new(_mx.outputs[0], _wo.inputs["Surface"])
_suns = 0
for o in bpy.data.objects:                                       # one shadow sun only; the kit's 5 shadowed area lights (an
    if o.type == "LIGHT" and o.data.type == "AREA":             # indoor-court rig) made every frame ~8x slower on the farm
        o.hide_render = True; o.data.energy = 0.0
    elif o.type == "LIGHT" and o.data.type == "SUN":
        o.data.energy = 3.0 if _suns == 0 else 0.0; o.data.color = (1.0, 0.94, 0.84); o.data.use_shadow = _suns == 0
        o.hide_render = _suns > 0; _suns += 1
for rz in (150, 60):
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 60))
    f = bpy.context.object; f.data.energy = 1.6; f.data.use_shadow = False; f.rotation_euler = (math.radians(58), 0, math.radians(rz))


def V(x, y, z=0.0):
    return Vector((x, y, z))


def M(name, col, gloss=False):
    return smat(name, col, "slab", gloss=gloss)


INK = M("ink", (0.03, 0.03, 0.035)); WHT = M("white", (0.96, 0.96, 0.96))
STEEL = M("steel", (0.62, 0.64, 0.68), gloss=True)
GOLDM = M("gold", GLD); GREENM = M("green", GRN)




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
        if not (0 <= a < life):
            continue
        ang = k / n * TAU
        o.location = p + V(math.cos(ang) * spread * a * 1.5, math.sin(ang) * spread * a * 1.5, 0.3 + 1.2 * a)
        s = size * (0.5 + 1.4 * a) * (1 - a / life); o.scale = (s, s, s)


def splash(parts, t, t0, p, sc=1.0, up=6.0):
    for k, o in enumerate(parts):
        a = t - t0
        if a < 0 or a > 1.1:
            continue
        ang = k / len(parts) * TAU
        q = p + V(math.cos(ang) * 2 * a * sc, math.sin(ang) * 2 * a * sc, (up + (k % 3)) * a * sc - 9.8 * a * a * sc)
        if q.z < p.z - 0.05:
            continue
        o.location = q; o.scale = (sc,) * 3


def ko_stars(t, head, r=0.32):
    for k, o in enumerate(STARS):
        a = t * 6.0 + k * TAU / 3
        o.location = head + V(r * math.cos(a), r * math.sin(a), 0.32 + 0.04 * math.sin(t * 14 + k)); o.scale = (1.4,) * 3


def confetti(t, t0, center):
    for o in CONF:
        a = t - t0
        if a < 0:
            continue
        dx, dy, dz, ph = o["seed"]
        z = 9 + dz - 2.2 * a
        if z < 0.05:
            z = 0.05
        o.location = center + V(dx + 0.4 * math.sin(a * 3 + ph), dy + 0.4 * math.cos(a * 2.6 + ph), z)
        o.rotation_euler = (a * 4 + ph, a * 3, ph)





# ================================================================ cast
FACES = ("determined", "shocked", "hyped", "smug", "sad", "scared", "stern", "flop")
SKINS = [(0.45, 0.3, 0.2), (0.93, 0.77, 0.64), (0.6, 0.42, 0.3), (0.36, 0.24, 0.16), (0.9, 0.73, 0.6), (0.75, 0.55, 0.4)]
RED_, WHT_, GRN_, BLK_ = (0.8, 0.08, 0.1), (0.97, 0.97, 0.97), (0.1, 0.45, 0.25), (0.08, 0.08, 0.09)





def BG(name, h, kit, look, faces=FACES):
    g = Goof(name, h, kit, look, faces=faces)
    blockify(g, kit, look)
    return g


TF = ("determined", "shocked", "hyped", "smug", "sad", "scared", "stern", "flop", "bored", "stare")
HOMEK = dict(football=True, helmet=RED_, jersey=RED_, trim=WHT_, shorts=WHT_, socks=RED_, shoes=WHT_, sleeves=True)
AWAYK = dict(football=True, helmet=GRN_, jersey=GRN_, trim=WHT_, shorts=WHT_, socks=GRN_, shoes=BLK_, sleeves=True)
JK = dict(jersey=RED_, trim=WHT_, number=88, shorts=WHT_, socks=RED_, shoes=WHT_, sleeves=True)
JAY = BG("jay", 1.85, JK, dict(skin=SKINS[0], build=1.0, hair=(0.06, 0.05, 0.05), hair_style="short"), TF)
OLD = BG("oldj", 1.8, JK, dict(skin=SKINS[0], build=0.95, hair=(0.8, 0.8, 0.8), hair_style="short", beard=(0.85, 0.85, 0.85), beard_style="full",
                               brows=(0.85, 0.85, 0.85)), TF)
LB = BG("lb", 2.05, dict(AWAYK, number=54), dict(skin=SKINS[3], build=1.55), ("stern", "smug", "determined", "shocked"))
QB = BG("qb", 1.9, dict(HOMEK, number=12), dict(skin=SKINS[1], build=1.1), ("determined", "hyped", "shocked"))
DB = BG("db", 1.85, dict(AWAYK, number=24), dict(skin=SKINS[2], build=1.0), ("determined", "shocked", "sad"))
MATES = [BG(f"mate{i}", 1.9, dict(HOMEK, number=[71, 33, 12][i]), dict(skin=SKINS[(i * 2 + 1) % 6], build=1.2 + 0.2 * (i == 0)), ("hyped", "shocked", "sad"))
         for i in range(3)]
GBLUE = (0.18, 0.42, 0.95)
GMAN = BG("gman", 1.75, dict(jersey=GBLUE, trim=(0.98, 0.55, 0.1), pants=(0.14, 0.34, 0.85), shoes=(0.14, 0.34, 0.85), sleeves=True),
          dict(skin=(0.35, 0.62, 1.0), build=1.15, beard=(0.22, 0.48, 0.98), beard_style="full", brows=(0.2, 0.42, 0.95)), TF)
REFK = dict(jersey=(0.96, 0.96, 0.96), trim=BLK_, pants=BLK_, shoes=BLK_, sleeves=True)
REFS = [BG(f"ref{i}", 1.8, REFK, dict(skin=SKINS[[1, 4][i]], build=1.1, hair=(0.3, 0.3, 0.3), hair_style="buzz"), ("stern", "stare", "shocked", "smug"))
        for i in range(2)]
WD.settle()
# the Gatorade man's orange bottle cap
CAPM = M("gcap", (0.98, 0.55, 0.1))
CAP = cyl(0.16, 0.12, (0, 0, 0), CAPM, None, 20)
PEOPLE = [JAY, OLD, LB, QB, DB, GMAN, *MATES, *REFS]

# ================================================================ backrooms at x=300: a grid of yellow corridors
BX, BY = 300.0, 0.0
RB_ = STR.Batch("rooms")
WALLY = M("wally", (0.86, 0.79, 0.42)); CARP = M("carp", (0.62, 0.55, 0.3)); CEIL = M("ceil", (0.9, 0.87, 0.68))
LIGHTM = STR.glow("flu", (1.0, 0.98, 0.85), 2.2)
RB_.box((80, 80, 0.1), (BX, BY + 20, -0.05), CARP)
RB_.box((80, 80, 0.1), (BX, BY + 20, 3.05), CEIL)
CW = 3.4                                         # corridor width
for j in range(-6, 7):                           # pillars of wall between a grid of 3.4 m corridors every 8 m
    for i in range(-4, 8):
        cx, cy = BX + j * 8 + 4, BY + i * 8 + 4
        RB_.box((8 - CW, 8 - CW, 3.0), (cx, cy, 1.5), WALLY)
        for k in range(6):                       # stripe of wallpaper texture
            RB_.box((8 - CW + 0.02, 0.04, 0.02), (cx, cy - (8 - CW) / 2 + 0.6 + k * 0.7, 2.2), M("wline", (0.78, 0.7, 0.36))) if False else None
for j in range(-6, 7):
    for i in range(-4, 8):
        RB_.box((1.2, 0.5, 0.04), (BX + j * 8, BY + i * 8 + 1.5, 3.0), LIGHTM)
        RB_.box((0.5, 1.2, 0.04), (BX + j * 8 + 2.5, BY + i * 8, 3.0), LIGHTM)
ROOMS = RB_.done()
# baseboard + damp stains on the main corridor (x = BX), and the exit door at its far end
RB2 = STR.Batch("rooms2")
for i in range(-3, 6):
    RB2.box((0.3, 1.0, 0.02), (BX + _R.uniform(-1.2, 1.2), BY + i * 8 + _R.uniform(-2, 2), 0.01), M("stain", (0.5, 0.44, 0.22)))
DOORY = BY + 46.0
RB2.box((CW + 0.2, 0.3, 3.0), (BX, DOORY + 0.2, 1.5), WALLY)
RB2.box((1.2, 0.1, 2.2), (BX, DOORY + 0.03, 1.1), STR.glow("doorglow", (1.0, 1.0, 1.0), 4.0))
RB2.box((1.4, 0.12, 0.1), (BX, DOORY, 2.25), M("doorframe", (0.5, 0.4, 0.25)))
ROOMS2 = RB2.done()
# tally marks: forty years of them on the corridor wall (left wall face at x = BX - CW/2)
TALLY = []
TM_ = M("tally", (0.1, 0.08, 0.05))
for k in range(60):
    col, row = k % 15, k // 15
    o = cube((0.02, 0.03, 0.22), (0, -3000, -500), TM_)
    o["home"] = (BX - CW / 2 + 0.01, BY + 6.0 + col * 0.14 + (0.2 if col % 5 == 4 else 0), 1.4 + row * 0.32)
    TALLY.append(o)

# ================================================================ props
BALL = make_football(); BALL.location = (0, -3000, -500)
GLITCH = [cube((_R.uniform(0.1, 0.4), 0.02, _R.uniform(0.05, 0.2)), (0, -3000, -500), M("glitch" + str(k % 3), [(0.9, 0.1, 0.8), (0.1, 0.9, 0.9), (0.95, 0.95, 0.2)][k % 3])) for k in range(14)]
MONITOR = cube((0.7, 0.08, 0.5), (0, -3000, -500), M("mon", (0.05, 0.05, 0.07)))
PROPS = [BALL, CAP, POW, *SMOKE, *STARS, *GLITCH, *TALLY, MONITOR]
BASESC = {o.name: tuple(o.scale) for o in PROPS}

L0 = GL - 26.0                  # line of scrimmage, offense going +y
QBP = V(0, L0 - 4.5)
HIT = V(0.5, L0 + 11.0)
JSTART = V(9.0, L0 - 0.5)


def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    park(*PROPS)
    for o in PROPS:
        o.scale = BASESC[o.name]; o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0)


def head_pos(g):
    WD.settle()
    return head_of(g)


def fwd(face):
    return V(math.sin(math.radians(face)), math.cos(math.radians(face)), 0)


def back_fall(g, p, ang, face=0, ex="flop", arms=(150, 25), z=0.0):
    g.set_face(ex)
    g.pose(0, 0, 0, armL=arms, armR=arms, elL=15, elR=15, legL=-10 + 0.3 * ang, legR=10 + 0.3 * ang)
    g._z = 1.0
    r_ = g.root; r_.rotation_mode = "XYZ"; r_.rotation_euler = (math.radians(ang), 0, -math.radians(face))
    r_.location = (p.x, p.y, 0.0)
    WD.settle()
    lo = min((ob.matrix_world @ Vector(c)).z for ob in g.root.children_recursive if ob.type == "MESH" and ob.visible_get() for c in ob.bound_box)
    r_.location.z += -lo + z
    WD.settle()


def cap_on(g):
    WD.settle()
    CAP.location = g.neck.matrix_world.translation + V(0, 0, 0.6 * g.s)


def route(t, t0, speed=7.5):
    """Jaylen's route: up the right side, then a hard cut across the middle"""
    d = max(0.0, (t - t0) * speed)
    a = JSTART; b = V(5.0, L0 + 9.0); c = HIT
    l1 = (b - a).length
    if d < l1:
        return a.lerp(b, d / l1), -math.degrees(math.atan2(b.x - a.x, b.y - a.y)) * -1
    d2 = min(d - l1, (c - b).length)
    return b.lerp(c, d2 / (c - b).length), math.degrees(math.atan2(c.x - b.x, c.y - b.y))


def offense(t, snap, skip=()):
    a = t - snap
    if QB not in skip:
        if a < 0:
            QB.set_face("determined"); QB.pose(QBP.x, QBP.y + 3.6, 0, crouch=0.2, lean=20, armL=(40, 10), armR=(40, 10))
        else:
            k = clamp(a / 0.6)
            stand(QB, QBP.lerp(QBP, 1), 0, "determined", armR=(lerp(40, 150, k), 20), elR=lerp(40, 30, k), armL=(50, 15), elL=50)
    for i, g in enumerate(MATES[:2]):
        if g in skip:
            continue
        g.set_face("determined"); g.pose((i - 0.5) * 1.6, L0 - 0.7, 0, crouch=0.35, lean=40, armL=(60, 10), armR=(60, 10))


# ================================================================ shots
def s01_hook(t):
    reset(t)
    sn = 0.6
    offense(t, sn)
    p, f = route(t, sn)
    walk(JAY, p, f, t, "determined", run=True)
    stand(LB, V(-0.8, L0 + 7.5), 180, "stern", armL=(40, 20), armR=(40, 20), elL=60, elR=60)
    stand(DB, V(8.5, L0 + 7.0), 180, "determined", armL=(30, 20), armR=(30, 20))
    u = ease(clamp(t / B["s02"]))
    cam(V(14.0 - 3.0 * u, L0 + lerp(-2, 3, u), lerp(7.0, 4.0, u)), V(3.0, L0 + 6.0, 0.8), 24)


def s02_hit(t):
    reset(t)
    tb, th = B["s02"], B["lights"]
    sn = tb - 2.2
    offense(t, sn)
    tr = th - (((V(5.0, L0 + 9.0) - JSTART).length + (HIT - V(5.0, L0 + 9.0)).length) / 7.5)
    if t < th:
        p, f = route(t, tr)
        walk(JAY, p, f, t, "determined", run=True)
        u = clamp((t - (th - 0.8)) / 0.8)
        lb = V(-3.5, L0 + 10.0).lerp(HIT + V(-0.9, 0.2), ease(u))
        walk(LB, lb, 90, t, "stern", run=True) if u > 0 else stand(LB, V(-3.5, L0 + 10.0), 120, "stern", armL=(40, 20), armR=(40, 20), elL=60, elR=60)
        # the ball arriving
        k = clamp((t - (th - 0.9)) / 0.9)
        if k > 0:
            BALL.location = (QBP + V(0, 0, 2.2)).lerp(HIT + V(0, 0, 1.6), k) + V(0, 0, 3.0 * math.sin(k * math.pi))
            BALL.rotation_euler = (0, math.pi / 2, t * 20)
        WD.settle(); jp = JAY.root.location
        cam(V(jp.x + 5.5, jp.y + 4.0, 1.8), V(jp.x - 0.5, jp.y, 1.1), 24)
    else:
        # lit up, then sinks straight through the turf, glitching
        a = t - th
        sink = clamp((t - B["clips"]) / 0.9)
        jit = V(_R.uniform(-1, 1), _R.uniform(-1, 1), 0) * 0.05 * (sink > 0)
        JAY.set_face("shocked" if sink == 0 else "scared")
        JAY.pose(HIT.x + jit.x - min(a, 0.3) * 1.5, HIT.y + jit.y, 270, armL=(160, 30), armR=(160, 30), elL=10, elR=10, lean=-15)
        WD.settle(); JAY._z = 1.0; JAY.root.location.z = -sink * 2.3
        stand(LB, HIT + V(-1.2 + min(a, 0.3) * 1.2, 0.2), 90, "smug" if a > 0.5 else "stern", armL=(70, 10), armR=(70, 10), elL=20, elR=20, lean=20)
        impact(t, th, HIT + V(-0.5, 0, 1.3), 1.4)
        if sink > 0:
            for k, o in enumerate(GLITCH):
                if (int(t * 24) + k) % 3:
                    o.location = HIT + V(_R.uniform(-0.9, 0.3), _R.uniform(-0.5, 0.5), _R.uniform(0.05, 1.8) * (1 - sink))
                    o.rotation_euler = (0, 0, _R.uniform(0, 3))
        cam(V(HIT.x + 4.2, HIT.y + 3.2, 1.4), V(HIT.x - 0.4, HIT.y, 0.7), 26)


CORR = lambda y: V(BX, BY + y)


def s03_rooms(t):
    reset(t)
    tb, tw = B["s03"], B["yellow"]
    if t < tw:          # wakes up face-up on the carpet, sits up
        k = ease(clamp((t - tb - 0.6) / 1.0))
        back_fall(JAY, CORR(2.0), lerp(88, 30, k), 0, "scared" if k > 0 else "flop", arms=(lerp(150, 40, k), 25))
        hd = head_pos(JAY)
        cam(hd + V(1.3, 1.6, 1.0), hd + V(0, 0, -0.2), 26)
    else:               # walking the hallways, looking around; slow push down the corridor
        y = 3.0 + (t - tw) * 1.1
        look_ = 35 * math.sin((t - tw) * 1.6)
        walk(JAY, CORR(y), 0, t, "scared", speed=5.5, amp=16)
        JAY.neck.rotation_euler.z += math.radians(look_)
        u = t - tw
        if t < B["damp"]:
            cam(CORR(y + 4.5) + V(0.6, 0, 1.6), CORR(y) + V(0, 0, 1.4), 24)
        else:
            cam(CORR(y - 3.5) + V(0.8, 0, 2.3), CORR(y + 8) + V(-0.4, 0, 1.0), 20)


def s04_gatorade(t):
    reset(t)
    tb, tblue, tpat, troute = B["s04"], B["blue"], B["patience"], B["routes"]
    if t < tblue:       # the old blue man steps out from a side corridor
        k = ease(clamp((t - tb - 0.4) / 1.2))
        stand(JAY, CORR(16.0), 0, "scared", armL=(30, 20), armR=(30, 20))
        walk(GMAN, CORR(20.0) + V(lerp(4.0, 0.6, k), 0), 270 if k < 1 else 200, t, "smug", speed=4.0, amp=14) if k < 1 else \
            stand(GMAN, CORR(20.0) + V(0.6, 0), 200, "smug", armL=(10, 10), armR=(60, 10), elR=90)
        cap_on(GMAN)
        cam(CORR(17.5) + V(1.2, -3.4, 1.5), CORR(19.0) + V(0.5, 0, 1.3), 24)
    elif t < tpat:      # Blue flavor: close on him
        stand(GMAN, CORR(20.0) + V(0.6, 0), 200, "smug", armL=(10, 10), armR=(60, 10), elR=90)
        cap_on(GMAN)
        stand(JAY, CORR(16.0), 0, "stare", armL=(10, 10), armR=(10, 10))
        hd = head_pos(GMAN)
        cam(hd + V(-0.5, -1.5, -0.05), hd + V(0, 0, -0.1), 30)
    elif t < troute:    # patience: both sitting cross-legged on the carpet, eyes closed
        sit_at(GMAN, CORR(19.7) + V(-0.2, 0, 0.35), 180, "bored", armL=(30, 40), armR=(30, 40), elL=60, elR=60, legs=-80)
        sit_at(JAY, CORR(18.0) + V(-0.2, 0, 0.35), 0, "bored", armL=(30, 40), armR=(30, 40), elL=60, elR=60, legs=-80)
        cap_on(GMAN)
        cam(CORR(18.85) + V(1.55, -0.2, 1.15), CORR(18.85) + V(-0.2, 0, 0.75), 16)
    else:               # route running: Jaylen cuts at the corridor crossing while the blue man points
        a = t - troute
        y = 12.0 + min(a, 1.0) * 6.0
        if a < 1.0:
            walk(JAY, CORR(y), 0, t, "determined", run=True)
        else:
            x = (a - 1.0) * 6.0
            walk(JAY, CORR(18.0) + V(min(x, 6.0), 0), 90, t, "determined", run=True)
        stand(GMAN, CORR(21.0) + V(-0.6, 0), 160, "hyped", armR=(90, -20), elR=5, armL=(10, 10))
        cap_on(GMAN)
        cam(CORR(14.0) + V(1.0, -2.0, 2.2), CORR(18.0) + V(0.8, 0, 1.0), 22)


def s05_years(t):
    reset(t)
    tb, told, tbeard = B["s05"], B["old"], B["beard"]
    n = int(clamp((t - tb) / (told - tb + 0.4)) * len(TALLY))
    for k, o in enumerate(TALLY[:n]):
        o.location = o["home"]
    if t < told:        # tallies fill the wall while he paces, ageing in jumps
        w = math.sin(t * 6)
        g = JAY if t < tb + (told - tb) * 0.55 else OLD
        walk(g, CORR(7.0) + V(-0.6, 0.8 * w), 90 if w > 0 else 270, t, "bored", speed=4.0, amp=14)
        cam(CORR(7.2) + V(1.2, -0.2, 1.5), CORR(7.2) + V(-1.6, 0, 1.4), 22)
    else:               # old Jaylen: hunched, long beard, still in his pads
        u = ease(clamp((t - told) / 2.0))
        stand(OLD, CORR(9.5), 180, "bored" if t < tbeard else "stare", lean=18, head=-15, armL=(20, 10), armR=(20, 10), elL=30, elR=30)
        hd = head_pos(OLD)
        cam(hd + V(0.3, -lerp(3.0, 1.6, u), lerp(-0.4, 0.0, u)), hd + V(0, 0, -0.35 + 0.2 * u), 26)


def s06_return(t):
    reset(t)
    tb, tout, tsame, tzero = B["s06"], B["walks"], B["same"], B["zero"]
    if t < tout:        # finds the door, shuffles to it
        y = lerp(DOORY - 6.0, DOORY - 0.8, ease(clamp((t - tb) / (tout - tb))))
        walk(OLD, CORR(y), 0, t, "shocked", speed=3.5, amp=12)
        OLD.torso.rotation_euler.x += math.radians(-15)
        cam(CORR(y - 3.0) + V(0.8, 0, 1.6), CORR(DOORY) + V(0, 0, 1.2), 24)
    else:               # same game, same play: he rises out of the turf where he went down; the LB is mid-hit
        k = ease(clamp((t - tout) / 0.8))
        offense(t, tout - 2.0)
        stand(OLD, HIT + V(0.3, 0), 0, "stare", lean=18, head=-10, armL=(20, 10), armR=(20, 10))
        WD.settle(); OLD._z = 1.0; OLD.root.location.z += -(1 - k) * 1.8
        stand(LB, HIT + V(-1.9, 0.2), 90, "shocked" if t > tzero else "stern", armL=(70, 10), armR=(70, 10), elL=20, elR=20, lean=20)
        if t < tsame + 0.4:
            cam(V(HIT.x + 4.2, HIT.y + 3.2, 1.6), V(HIT.x - 0.4, HIT.y, 1.0), 26)
        else:
            cam(V(HIT.x - 6.0, HIT.y + 6.0, 3.0), V(HIT.x, HIT.y, 1.0), 26)


TDP = V(1.5, GL + 3.0)


def s07_td(t):
    reset(t)
    tb, tcrowd, tdie = B["s07"], B["crowd"], B["dies"]
    if t < tcrowd:      # shuffles into the end zone, the ball drops right into his arms
        k = ease(clamp((t - tb) / (tcrowd - tb - 0.3)))
        p = HIT.lerp(TDP, k)
        walk(OLD, p, 10, t, "determined", speed=3.5, amp=12) if k < 1 else \
            stand(OLD, TDP, 180, "hyped", armL=(60, 10), armR=(60, 10), elL=70, elR=70, lean=15)
        bk = clamp((t - (tcrowd - 1.3)) / 1.0)
        if bk > 0:
            BALL.location = (QBP + V(0, 0, 2.2)).lerp(TDP + V(0, 0.5, 1.2), bk) + V(0, 0, 6.0 * math.sin(bk * math.pi))
            BALL.rotation_euler = (0, math.pi / 2, t * 20)
        WD.settle(); op = OLD.root.location
        cam(V(op.x + 5.0, op.y + 5.0, 1.8), V(op.x, op.y, 1.1), 24)
    else:
        if t < tdie:    # spikes it, teammates jump
            stand(OLD, TDP, 180, "hyped", armL=(0, 150), armR=(0, 150), elL=15, elR=15, lean=10)
            BALL.location = TDP + V(0.4, -0.5, 0.15); BALL.rotation_euler = (0, math.pi / 2, 0)
            for i, g in enumerate(MATES):
                hop = abs(math.sin(t * 7 + i)) * 0.5
                arms_up(g, TDP + V(-2.6 + i * 2.6, 1.6 + 0.4 * (i == 1)), 180, "hyped", t, z=hop)
            cam(V(TDP.x + 1.0, TDP.y - 5.5, 1.9), TDP + V(0, 0, 1.2), 24)
        else:           # and dies of old age in the end zone
            k = ease(clamp((t - tdie) / 0.8))
            back_fall(OLD, TDP, 88 * k, 180, "flop", arms=(lerp(150, 60, k), 30))
            BALL.location = TDP + V(0.4, -0.5, 0.15); BALL.rotation_euler = (0, math.pi / 2, 0)
            for i, g in enumerate(MATES):
                stand(g, TDP + V(-2.6 + i * 2.6, 1.6 + 0.4 * (i == 1)), 180, "shocked", armL=(60, 10), armR=(60, 10), elL=60, elR=60)
            if k >= 1:
                ko_stars(t, head_pos(OLD))
            cam(V(TDP.x + 1.6, TDP.y - 3.4, 2.7), TDP + V(0, 0.3, 0.5), 24)


def s08_end(t):
    reset(t)
    tb, tcount = B["s08"], B["counts"]
    back_fall(OLD, TDP, 88, 180, "flop", arms=(60, 30))
    for i, g in enumerate(MATES):
        stand(g, TDP + V(-2.6 + i * 2.6, 1.6 + 0.4 * (i == 1)), 180, "sad", armL=(10, 10), armR=(10, 10))
    if t < tcount:      # replay review at the monitor
        stand(REFS[0], TDP + V(5.0, -1.0), 90, "stare", armL=(40, 10), armR=(40, 10), elL=60, elR=60, lean=12)
        MONITOR.location = TDP + V(5.75, -1.0, 1.35); MONITOR.rotation_euler = (0, 0, math.pi / 2)
        stand(REFS[1], TDP + V(4.6, -1.8), 60, "stare", armL=(10, 10), armR=(10, 10))
        cam(V(TDP.x + 3.2, TDP.y - 3.6, 1.7), TDP + V(5.2, -1.0, 1.4), 26)
    else:               # TOUCHDOWN, over the body
        stand(REFS[0], TDP + V(1.6, -1.6), 200, "stern", armL=(0, 175), armR=(0, 175), elL=0, elR=0)
        stand(REFS[1], TDP + V(4.6, -1.8), 230, "stare", armL=(10, 10), armR=(10, 10))
        cam(V(TDP.x + 1.2, TDP.y - 6.0, 2.0), TDP + V(0.8, 0, 1.2), 24)


SHOTS = [
    ("s01_hook", 0.0, B["s02"], s01_hook, False),
    ("s02_hit", B["s02"], B["s03"], s02_hit, False),
    ("s03_rooms", B["s03"], B["s04"], s03_rooms, False),
    ("s04_gatorade", B["s04"], B["s05"], s04_gatorade, False),
    ("s05_years", B["s05"], B["s06"], s05_years, False),
    ("s06_return", B["s06"], B["s07"], s06_return, False),
    ("s07_td", B["s07"], B["s08"], s07_td, False),
    ("s08_end", B["s08"], DUR, s08_end, False),
]
if __name__ == "__main__":
    run(SHOTS, DUR)
