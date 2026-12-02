"""Ep34: What if the dad who yells "I could have caught that" had to play?  Made-up players, no logos.  python3 scene.py chunk|multi|times|plan ..."""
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
_R = _rnd.Random(34)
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


def sit_at(g, p, face, ex=None, lean=0, armL=(25, 15), armR=(25, 15), elL=40, elR=40, head=0, legs=-85):
    if ex:
        g.set_face(ex)
    g.pose(p.x, p.y, face, z=0.5, legL=legs, legR=legs, knL=85, knR=85, lean=lean, armL=armL, armR=armR, elL=elL, elR=elR, head=head)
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


DADK = dict(jersey=WHT_, trim=RED_, number="DAD", pants=(0.22, 0.32, 0.55), shoes=WHT_, sleeves=False)
DOUG = BG("doug", 1.8, DADK, dict(skin=SKINS[1], build=1.5, hair=(0.42, 0.28, 0.14), hair_style="short", beard=(0.42, 0.28, 0.14), beard_style="stubble", visor=RED_))
DS = DOUG.s
_td = 0.13 * DS * 1.5 ** 1.15
_dad = sign_text("DAD", 0.15 * DS, RED_, (0, 0, 0), rz=0.0); _dad.parent = DOUG.torso; _dad.location = (0, -_td - 0.012 * DS, 0.3 * DS)
BELLY = ico("dougbelly", 0.21 * DS, (0, _td * 0.62, 0.13 * DS), M("bellyw", WHT_), DOUG.torso, 2); BELLY.scale = (1.35, 1.0, 1.15)
HOMEK = dict(football=True, helmet=RED_, jersey=RED_, trim=WHT_, shorts=WHT_, socks=RED_, shoes=WHT_, sleeves=True)
AWAYK = dict(football=True, helmet=GRN_, jersey=GRN_, trim=WHT_, shorts=WHT_, socks=GRN_, shoes=BLK_, sleeves=True)
QB = BG("qb", 1.9, dict(HOMEK, number=7), dict(skin=SKINS[0], build=1.05), ("determined", "smug", "shocked", "flop"))
OL = [BG(f"ol{i}", 1.95, dict(HOMEK, number=60 + i), dict(skin=SKINS[(i * 2 + 2) % 6], build=1.6), ("determined", "stern")) for i in range(3)]
LB = BG("lb", 2.0, dict(AWAYK, number=55), dict(skin=SKINS[3], build=1.55), ("stern", "hyped", "smug", "determined"))
DL = [BG(f"dl{i}", 1.95, dict(AWAYK, number=90 + i), dict(skin=SKINS[(i * 3 + 1) % 6], build=1.6), ("stern", "smug", "determined")) for i in range(2)]
CB = BG("cb", 1.85, dict(AWAYK, number=24), dict(skin=SKINS[2], build=1.0), ("stern", "smug", "determined"))
REF = BG("ref", 1.85, dict(jersey=WHT_, stripes=True, trim=BLK_, pants=BLK_, shoes=BLK_, sleeves=True), dict(skin=SKINS[4], build=1.1, hair=(0.6, 0.6, 0.62), hair_style="buzz", visor=BLK_), ("stern", "smug", "hyped", "determined"))
COACH = BG("coach", 1.85, dict(jersey=RED_, trim=WHT_, pants=(0.75, 0.66, 0.5), shoes=BLK_, sleeves=False), dict(skin=SKINS[5], build=1.25, visor=RED_), ("stern", "smug", "determined", "shocked"))
WIFE = BG("wife", 1.7, dict(jersey=(0.95, 0.45, 0.6), trim=WHT_, pants=(0.22, 0.32, 0.55), shoes=WHT_, sleeves=False), dict(skin=SKINS[4], build=0.9, hair=(0.95, 0.8, 0.35), hair_style="ponytail"), ("smug", "hyped", "determined", "shocked"))
KICK = BG("kicker", 1.8, dict(jersey=RED_, trim=WHT_, number=3, shorts=WHT_, socks=RED_, shoes=WHT_, sleeves=True), dict(skin=SKINS[1], build=0.95, hair=(0.95, 0.85, 0.4), hair_style="flat"), ("smug", "hyped", "determined", "shocked"))
MEDIC = BG("medic", 1.8, dict(jersey=(0.95, 0.95, 0.95), trim=RED_, pants=(0.2, 0.2, 0.25), shoes=BLK_, sleeves=False), dict(skin=SKINS[0], build=1.1), ("determined", "stern"))
FANS = [BG(f"fan{i}", 1.75, dict(jersey=[RED_, WHT_, (0.2, 0.25, 0.5)][i % 3], trim=WHT_, pants=(0.25, 0.3, 0.45), shoes=WHT_, sleeves=False),
           dict(skin=SKINS[i % 6], build=1.0 + 0.15 * (i % 3), hair=(0.1 + 0.1 * (i % 4), 0.08, 0.05), hair_style=["short", "ponytail", "buzz", "afro"][i % 4]),
           ("smug", "hyped", "shocked", "determined")) for i in range(7)]
WD.settle()
PEOPLE = [DOUG, QB, LB, CB, REF, COACH, WIFE, KICK, MEDIC] + OL + DL + FANS

# ================================================================ props
CUP = STR.Batch("cup"); CUP.cyl(0.05, 0.13, (0, 0, 0.065), M("solo", (0.85, 0.08, 0.1)), seg=10, r2=0.065); CUP.cyl(0.066, 0.015, (0, 0, 0.13), WHT, seg=10)
CUP.cyl(0.058, 0.01, (0, 0, 0.122), M("beer", (0.95, 0.75, 0.2)), seg=10); CUP = CUP.done()
HD = STR.Batch("hotdog"); HD.box((0.22, 0.08, 0.06), (0, 0, 0), M("bun", (0.92, 0.7, 0.4))); HD.cyl(0.03, 0.27, (0, 0, 0.035), M("dog", (0.7, 0.25, 0.15)), seg=8, rot=(0, math.pi / 2, 0))
HD.box((0.2, 0.01, 0.012), (0, 0, 0.068), M("mustard", (1.0, 0.85, 0.1))); HD = HD.done()
BALL = make_football(); BALL.location = (0, -3000, -500)
CART = STR.Batch("cart")
CART.box((1.2, 2.6, 0.35), (0, 0, 0.55), WHT); CART.box((1.2, 0.9, 0.9), (0, 1.55, 0.95), WHT)
CART.box((0.5, 0.02, 0.14), (0.0, 2.01, 1.0), M("redx", RED_)); CART.box((0.14, 0.02, 0.5), (0.0, 2.01, 1.0), M("redx", RED_))
for sx in (-1, 1):
    for y in (-0.9, 1.6):
        CART.cyl(0.26, 0.16, (sx * 0.62, y, 0.26), INK, seg=12, rot=(0, math.pi / 2, 0))
CART = CART.done()
HEARTS = [ico(f"heart{k}", 0.12, (0, -3000, -500), STR.glow("heartm", (1.0, 0.2, 0.45), 2.0), None, 1) for k in range(6)]
HD.scale = (2.0, 2.0, 2.0)
PROPS = [CUP, HD, BALL, CART, POW, *SMOKE, *STARS, *HEARTS]
BASESC = {o.name: tuple(o.scale) for o in PROPS}


def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    park(*PROPS)
    for o in PROPS:
        o.scale = BASESC[o.name]; o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0)


def fwd(face):
    return V(math.sin(math.radians(face)), math.cos(math.radians(face)), 0)


def hand(g, side="R"):
    return g.limbs[side]["hand"].matrix_world.translation.copy()


def cup_in(g, side="R"):
    WD.settle(); CUP.location = hand(g, side) + V(0, 0, 0.02); CUP.rotation_euler = (0, 0, 0)


def dog_in(g, side="L"):
    WD.settle(); HD.location = hand(g, side) + V(0, 0, 0.03); HD.rotation_euler = (0, 0, 0.3)


def on_back(g, hip, face, ex, **kw):
    g.set_face(ex)
    g.pose(0, 0, 0, **kw)
    g._z = 1.0
    r = g.root; r.rotation_mode = "XYZ"
    r.rotation_euler = Euler((math.pi / 2, 0, -math.radians(face)), "XYZ")
    r.location = (0, 0, 0)
    WD.settle()
    r.location += hip - g.hips.matrix_world.translation
    WD.settle()


def back_fall(g, p, ang, face=180, ex="flop", arms=(150, 25), z=0.0):
    """knocked over backward (falls toward his back)"""
    g.set_face(ex)
    g.pose(0, 0, 0, armL=arms, armR=arms, elL=15, elR=15, legL=-10 + 0.3 * ang, legR=10 + 0.3 * ang)
    r_ = g.root; r_.rotation_mode = "XYZ"; r_.rotation_euler = (math.radians(ang), 0, -math.radians(face) + 0.0)
    r_.location = (p.x, p.y, 0.0)
    WD.settle()
    lo = min((ob.matrix_world @ Vector(c)).z for ob in g.root.children_recursive if ob.type == "MESH" and ob.visible_get() for c in ob.bound_box)
    r_.location.z += -lo + z


def jog(g, p, face, t, ex="flop", speed=5.0):
    """the saddest jog in the league: short choppy steps, leaning back, arms flapping"""
    s_ = math.sin(t * speed)
    g.set_face(ex)
    g.pose(p.x, p.y, face, legL=18 * s_, legR=-18 * s_, knL=max(0, -s_) * 30 + 8, knR=max(0, s_) * 30 + 8,
           armL=(-25 * s_, 25), armR=(25 * s_, 25), elL=60, elR=60, lean=-6, z=0.03 * abs(math.cos(t * speed)))


def spiral(b, d, t):
    q = d.to_track_quat("Y", "Z")
    from mathutils import Quaternion
    b.rotation_mode = "QUATERNION"; b.rotation_quaternion = q @ Quaternion(V(0, 1, 0), t * 30.0)


def arc(p0, p1, u, h):
    return p0.lerp(p1, u) + V(0, 0, h * 4 * u * (1 - u))


# ================================================================ s01: section 112
ROW = lambda r: (HW + 6 + r * 0.9, 0.5 + r * 0.5)                         # x, step height of stand row r
DX, DZ = ROW(1)
DP = V(DX, 0.0)
FANSPOTS = [(0, -1.6), (0, 1.5), (1, -2.4), (1, 1.6), (2, -0.8), (2, 0.9), (2, -2.6)]
WSEAT, KSEAT = (3, 2.4), (3, 3.15)


def section(t, yell=True, ex="hyped"):
    for i, (r, y) in enumerate(FANSPOTS):
        x, z = ROW(r)
        sit_at(FANS[i], V(x, y, z + 0.46), 270, "smug" if i % 2 else "determined", armL=(20, 15), armR=(20, 15))
    for g, (r, y), f in ((WIFE, WSEAT, 270), (KICK, KSEAT, 270)):
        x, z = ROW(r)
        sit_at(g, V(x, y, z + 0.46), f, "smug", armL=(20, 15), armR=(20, 15))


def doug_yell(t, ex="hyped"):
    pump = math.sin(t * 9)
    stand(DOUG, DP, 270, ex, z=DZ, armR=(115 + 18 * pump, 22), elR=25, armL=(92, -8), elL=0, head=-6)
    cup_in(DOUG, "R")


def s01_stands(t):
    reset(t)
    section(t)
    if t < B["catch"]:
        doug_yell(t, "smug" if t < B["beer"] else "hyped")
    else:                                                               # I COULD HAVE CAUGHT THAT
        doug_yell(t * 1.6, "shocked")
    WD.settle()
    if t < B["beer"]:                                                   # every stadium has this guy
        u = ease(clamp(t / B["beer"]))
        cam(vlerp(V(HW + 2.4, -3.8, DZ + 1.6), V(HW + 3.0, -2.9, DZ + 1.6), u), V(DX, 0.0, DZ + 1.3), 28)
    elif t < B["cardio"]:                                               # sixth beer
        cam(V(HW + 3.6, -1.9, DZ + 1.5), V(DX, 0.1, DZ + 1.55), 32)
    elif t < B["catch"]:                                                # zero cardio: the belly
        cam(V(HW + 3.9, -1.3, DZ + 0.9), V(DX, 0.0, DZ + 1.05), 32)
    else:                                                               # screaming it, low angle
        cam(V(HW + 3.3, -1.0, DZ + 0.7), V(DX, 0.0, DZ + 1.6), 28, amp=0.04, t=t)


# ================================================================ s02: alright Doug, suit up
CP = V(HW + 1.2, -0.6)


def s02_suit(t):
    reset(t)
    section(t)
    look = t >= B["looked"]
    if t < B["doug"]:
        stand(COACH, CP, 90 if look else 200, "stern", armL=(10, 15), armR=(10, 15), head=-22 if look else 0)
        doug_yell(t)
    elif t < B["suit"]:                                                 # points right at him
        stand(COACH, CP, 90, "determined", armR=(140, 8), elR=0, armL=(10, 15), head=-22)
        stand(DOUG, DP, 270, "shocked", z=DZ, armR=(60, 20), elR=40, armL=(55, -25), elL=100)       # me?
        cup_in(DOUG, "R")
    else:
        stand(COACH, CP, 90, "smug", armR=(140, 8), elR=0, armL=(10, 15), head=-22)
        arms_up(DOUG, DP, 270, "hyped", t=t, z=DZ)
        cup_in(DOUG, "R")
    WD.settle()
    if t < B["doug"]:                                                   # over the coach's shoulder, up at the stands
        cam(V(HW - 2.2, -3.0, 1.5), V(HW + 4.6, 0.0, 2.2), 28)
    else:
        cam(V(HW + 3.2, -1.6, DZ + 1.1), V(DX, 0.0, DZ + 1.45), 30)


# ================================================================ s03: the 45 second slant
L0 = GL - 25.0
DST, DTG = V(-9.0, L0 - 0.5), V(-3.2, L0 + 8.0)                         # doug: start, slant target


def doug_route(t):
    a = t - B["snap"]
    if a < 0:
        return DST
    u = min(1.0, a / 10.0)                                              # he'd need 16 s of screen time to get there
    return DST.lerp(DTG, u)


def line(t, snap, los, hips_on=False):
    """offense + defense at the line; after the snap everyone gives up and waits"""
    a = t - snap
    for i, g in enumerate(OL):
        x = (i - 1) * 1.25
        if a < 0:
            g.set_face("determined"); g.pose(x, los - 0.7, 0, crouch=0.35, lean=40, armL=(60, 10), armR=(60, 10))
        else:
            stand(g, V(x, los - 0.7 - min(a, 0.4)), 0, "stern", armL=(-20, 40), armR=(-20, 40), elL=110, elR=110)
    for i, g in enumerate(DL):
        x = (i - 0.5) * 1.6
        if a < 0:
            g.set_face("stern"); g.pose(x, los + 0.8, 180, crouch=0.35, lean=40, armL=(60, 10), armR=(60, 10))
        else:
            stand(g, V(x, los + 0.8 + min(a, 0.4)), 180, "smug", armL=(-20, 40), armR=(-20, 40), elL=110, elR=110)


def s03_route(t):
    reset(t)
    snap = B["snap"]
    a = t - snap
    line(t, snap, L0)
    # qb: drop, throw, then waits too
    if a < 0:
        stand(QB, V(0, L0 - 4.5), 0, "determined", armL=(40, 10), armR=(40, 10), elL=60, elR=60)
    elif a < 0.8:
        p = V(0, L0 - 4.5 - 2.0 * ease(a / 0.8)); stand(QB, p, 0, "determined", armR=(-30, 20), elR=100, armL=(60, 10))
    elif a < 1.05:
        stand(QB, V(0, L0 - 6.5), 0, "determined", armR=(lerp(-30, 150, (a - 0.8) / 0.25), 15), elR=20, armL=(40, -10))
    else:
        stand(QB, V(0, L0 - 6.5), 0, "flop", armL=(-20, 40), armR=(-20, 40), elL=110, elR=110)
    # ball: thrown at the spot he should be, lands, sits there
    rel, land = snap + 1.0, snap + 1.9
    if t >= rel:
        p0 = V(0, L0 - 6.5, 2.2); p1 = V(DTG.x, DTG.y, 0.12)
        u = clamp((t - rel) / (land - rel))
        if u < 1:
            p = arc(p0, p1, u, 4.0); BALL.location = p
            spiral(BALL, (arc(p0, p1, min(1, u + 0.02), 4.0) - p).normalized(), t)
        else:
            BALL.location = p1; BALL.rotation_mode = "XYZ"; BALL.rotation_euler = (0, math.pi / 2, 0.4)
    # doug
    p = doug_route(t)
    if a < 0:
        DOUG.set_face("determined"); DOUG.pose(DST.x, DST.y, 0, crouch=0.15, lean=15, armL=(20, 15), armR=(20, 15))
    else:
        jog(DOUG, p, math.degrees(math.atan2(DTG.x - DST.x, DTG.y - DST.y)), t)
    dog_in(DOUG, "L")
    # defense waits: cb hands on hips, lb arms crossed, ref checks his watch
    stand(CB, V(-7.5, L0 + 6.5), 200, "smug" if a > 1 else "stern", armL=(-20, 40), armR=(-20, 40), elL=110, elR=110)
    stand(LB, V(0.5, L0 + 5.0), 180, "smug" if a > 1 else "stern", armL=(-20, 40), armR=(-20, 40), elL=110, elR=110)
    watch = a > 2.5
    stand(REF, V(-1.5, L0 + 13.0), 200, "stern", armL=(75, 5) if watch else (10, 15), elL=110 if watch else 10, armR=(10, 15), head=18 if watch else 0)
    WD.settle()
    if t < snap + 0.9:                                                  # the formation, from behind the offense
        cam(V(-6.5, L0 - 9.0, 3.0), V(-4.0, L0 + 1.5, 0.8), 26)
    elif t < B["ground"]:                                               # tracking the jog from the side, the ball lands ahead of him
        d = DOUG.root.location
        cam(V(-14.0, d.y - 1.0, 1.6), V(-6.8, d.y + 1.6, 1.0), 26)
    else:                                                               # ball on the turf up front, doug still coming
        cam(V(-2.6, L0 + 10.4, 0.5), V(-4.4, L0 + 5.2, 0.9), 30)


# ================================================================ s04: the hit, the hot dog touchdown
L1 = GL - 9.0
CATCH = V(-3.5, GL - 4.0)
LAND = V(-3.5, GL - 1.0)
DOGLAND = V(-2.6, GL + 4.6)


def s04_hit(t):
    reset(t)
    snap, th, hit = B["snap2"], B["throw"], B["hit"]
    a = t - snap
    line(t, snap, L1)
    # doug jogs to the spot, turns around for it
    st = V(-7.0, L1 - 0.5)
    if a < 0:
        DOUG.set_face("determined"); DOUG.pose(st.x, st.y, 0, crouch=0.15, lean=15, armL=(20, 15), armR=(20, 15)); dog_in(DOUG)
    elif t < hit - 0.45:
        u = clamp(a / (hit - 0.45 - snap))
        jog(DOUG, st.lerp(CATCH, u), math.degrees(math.atan2(CATCH.x - st.x, CATCH.y - st.y)), t); dog_in(DOUG)
    elif t < hit:                                                       # turns, hands up
        stand(DOUG, CATCH, 180, "hyped", armR=(150, 10), elR=20, armL=(120, 25), elL=30); dog_in(DOUG)
    else:                                                               # LAUNCHED backward, toward the end zone
        u = clamp((t - hit) / 0.8)
        p = CATCH.lerp(LAND, ease(u))
        z = 1.4 * 4 * u * (1 - u)
        back_fall(DOUG, p, 90 * min(1.0, u * 1.3), 180, "shocked" if u < 1 else "flop", z=z)
        if u >= 1 and t >= B["stars"]:
            ko_stars(t, head_of(DOUG))
    # the hot dog keeps going
    if t >= hit:
        WD.settle()
        u = clamp((t - hit) / 1.2)
        p0 = CATCH + V(0.3, 0.3, 1.3)
        HD.location = arc(p0, V(DOGLAND.x, DOGLAND.y, 0.05), u, 5.0)
        HD.rotation_euler = (u * 12, u * 7, 0.3) if u < 1 else (0, 0, 0.3)
    # qb throws it
    if t < th:
        stand(QB, V(0, L1 - 5.5), 0, "determined", armR=(-30, 20), elR=100, armL=(60, 10))
    else:
        u_ = clamp((t - th) / 0.25)
        stand(QB, V(0, L1 - 5.5), 0, "determined" if t < hit else "shocked", armR=(lerp(-30, 150, u_), 15), elR=20, armL=(40, -10))
    if th + 0.2 <= t:
        p0 = V(0, L1 - 5.5, 2.2); p1 = CATCH + V(0, 0.1, 1.9)
        u = clamp((t - th - 0.2) / (hit - th - 0.2))
        if u < 1:
            p = arc(p0, p1, u, 3.5); BALL.location = p
            spiral(BALL, (arc(p0, p1, min(1, u + 0.02), 3.5) - p).normalized(), t)
        else:                                                           # pops loose and dies on the turf
            b = min(t - hit, 0.9)
            BALL.location = p1 + V(0.6 * b, -1.2 * b, 3.0 * b - 4.9 * b * b)
            BALL.location.z = max(0.12, BALL.location.z)
            BALL.rotation_mode = "XYZ"; BALL.rotation_euler = (b * 9, 0, b * 4)
    # the linebacker: full sprint, contact, then flexes over the spot
    lb0 = V(1.5, GL - 9.5)
    if t < hit:
        u = clamp((t - (hit - 1.1)) / 1.1)
        p = lb0.lerp(CATCH - V(0, 0.9), u)
        if u <= 0:
            stand(LB, lb0, 330, "stern", armL=(30, 20), armR=(30, 20))
        else:
            sprint_pose(LB, p, math.degrees(math.atan2(CATCH.x - lb0.x, CATCH.y - lb0.y)), t)
    else:
        arms_up(LB, CATCH - V(0, 0.6), 0, "hyped", t=t)
    if hit - 0.02 <= t < hit + 0.3:
        impact(t, hit, CATCH + V(0, 0, 1.3), 1.4, 0.25)
    # ref signals touchdown over the hot dog
    if t >= B["td"]:
        arms_up(REF, DOGLAND + V(0.7, 1.3), 10, "hyped", t=t)
    else:
        stand(REF, V(-1.0, GL + 7.0), 180, "stern", armL=(10, 15), armR=(10, 15))
    stand(CB, V(-0.8, GL + 1.8), 200, "shocked" if t >= hit else "stern", armL=(10, 15), armR=(10, 15))
    WD.settle()
    if t < hit - 0.55:                                                  # wide, from behind the qb
        cam(V(-6.0, L1 - 7.5, 2.6), V(-3.0, GL - 5.0, 1.0), 26)
    elif t < hit + 1.3:                                                 # side-on at the goal line: the hit and the flight
        dy = DOUG.root.location.y if t >= hit else CATCH.y
        cam(V(-10.5, dy - 0.6, 1.5), V(-3.4, dy, 1.3), 24, amp=0.08 if t >= hit else 0.0, t=t)
    elif t < B["td"] - 0.3:                                             # doug a yard short, hot dog in the end zone
        cam(V(-7.5, GL + 6.5, 2.2), V(-3.0, GL + 1.6, 0.3), 26)
    else:                                                               # TOUCHDOWN, hot dog
        cam(V(-3.6, GL + 8.6, 1.1), V(-2.4, GL + 5.0, 0.9), 30)


def sprint_pose(g, p, face, t, speed=20.0):
    s_ = math.sin(t * speed)
    g.set_face("stern")
    g.pose(p.x, p.y, face, legL=50 * s_, legR=-50 * s_, knL=max(0, -s_) * 65 + 12, knR=max(0, s_) * 65 + 12,
           armL=(-60 * s_, 12), armR=(60 * s_, 12), elL=85, elR=85, lean=25, crouch=0.05)


# ================================================================ s05: kiss cam
def s05_kiss(t):
    reset(t)
    section(t)
    reveal = t >= B["shes"]
    kx, kz = ROW(WSEAT[0])
    if t >= B["kiss"]:                                                  # lean in for the kiss cam
        sit_at(WIFE, V(kx, WSEAT[1], kz + 0.46), 300, "hyped", armL=(20, 15), armR=(20, 15), lean=10)
        sit_at(KICK, V(kx, KSEAT[1], kz + 0.46), 240, "smug", armL=(20, 15), armR=(20, 15), lean=10)
    for k, o in enumerate(HEARTS):
        if t >= B["kiss"]:
            ph = ((t - B["kiss"]) * 0.7 + k / len(HEARTS)) % 1.0
            o.location = V(kx - 0.5, (WSEAT[1] + KSEAT[1]) / 2 + 0.6 * math.sin(k * 2.1), kz + 1.6 + 1.2 * ph); o.scale = (1.0 - 0.6 * ph,) * 3
    if t < B["dougsad"]:
        stand(DOUG, V(-3.5, GL - 1.0), 0, "flop", armL=(10, 15), armR=(10, 15)); DOUG.root.location.z = -3000   # not in this shot
    else:                                                               # doug, sitting up on the turf, staring at the big screen
        sit_at(DOUG, V(-3.5, GL - 1.0, 0.32), 20, "sad", armL=(-30, 25), armR=(-30, 25), elL=0, elR=0, head=-20, legs=-80)
    WD.settle()
    hm = V(kx, (WSEAT[1] + KSEAT[1]) / 2, kz + 1.25)
    if t < B["shes"]:                                                   # tight on his wife only
        cam(hm + V(-2.6, -1.0, 0.55), V(kx, WSEAT[1] - 0.05, kz + 1.25), 44)
    elif t < B["dougsad"]:                                              # wider: oh. the kicker.
        cam(hm + V(-3.4, -0.4, 0.6), hm, 30)
    else:
        hd = head_of(DOUG)
        cam(hd + V(0.9, 2.4, 0.1), hd + V(0, 0, -0.25), 30)


# ================================================================ s06: carted off, beer up
def s06_cart(t):
    reset(t)
    a = t - B["s06"]
    stop = B["record"]
    y = GL - 2.0 - 2.4 * min(a, stop - B["s06"])
    CART.location = (-3.5, y, 0); CART.rotation_euler = (0, 0, math.pi)
    on_back(DOUG, V(-3.5, y + 0.35, 0.73 + 0.28), 180, "flop" if t < stop else "smug",
            armR=(95, 6), elR=0, armL=(15, 25), legL=0, legR=0)
    cup_in(DOUG, "R")
    sit_at(MEDIC, V(-3.5, y - 1.55, 1.05), 180, "determined", armL=(60, 10), armR=(60, 10), elL=60, elR=60)
    WD.settle()
    if t < stop:                                                        # tracking alongside
        cam(V(-11.0, y - 1.2, 1.7), V(-3.5, y - 0.4, 1.0), 26)
    else:                                                               # push in on the beer, held high
        u = ease(clamp((t - stop) / 1.6))
        c = CUP.location
        cam(c + V(*vlerp(V(-4.0, 1.2, 0.4), V(-2.4, 0.8, 0.1), u)), c + V(0, 0, -0.5), 30)


SHOTS = [
    ("s01_stands", 0.0, B["s02"], s01_stands, False),
    ("s02_suit", B["s02"], B["s03"], s02_suit, False),
    ("s03_route", B["s03"], B["s04"], s03_route, False),
    ("s04_hit", B["s04"], B["s05"], s04_hit, False),
    ("s05_kiss", B["s05"], B["s06"], s05_kiss, False),
    ("s06_cart", B["s06"], DUR, s06_cart, False),
]
if __name__ == "__main__":
    run(SHOTS, DUR)
