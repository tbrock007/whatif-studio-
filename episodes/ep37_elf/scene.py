"""Ep37: The team hires a creepy little elf as head of discipline.  Made-up players, no logos.  python3 scene.py chunk|multi|times|plan ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="field", style=os.environ.get("STYLE_EP", "diorama"))
from goof import *
from field import *
import street as STR
import world as WD
from mathutils import Matrix, Euler, Vector, Quaternion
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
_R = _rnd.Random(37)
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
import goof as _goof
_goof.GFACE["wink"] = dict(eye=(1.0, 1.0), lift=0.0, tilt=-6, mouth="smirk")
_goof.GFACE["wide"] = dict(eye=(1.12, 1.18), lift=0.01, tilt=4, mouth="line")
FACES = ("determined", "shocked", "hyped", "smug", "sad", "scared", "stern", "flop")
SKINS = [(0.45, 0.3, 0.2), (0.93, 0.77, 0.64), (0.6, 0.42, 0.3), (0.36, 0.24, 0.16), (0.9, 0.73, 0.6), (0.75, 0.55, 0.4)]
RED_, WHT_, GRN_, BLK_ = (0.8, 0.08, 0.1), (0.97, 0.97, 0.97), (0.1, 0.45, 0.25), (0.08, 0.08, 0.09)
ELFG = (0.12, 0.5, 0.2)


def BG(name, h, kit, look, faces=FACES):
    g = Goof(name, h, kit, look, faces=faces)
    blockify(g, kit, look)
    return g


# the elf: knee-high, green suit, striped stockings, pointy hat with a bell, pointy ears, rosy cheeks, notebook
ELF = BG("elf", 0.9, dict(jersey=ELFG, trim=RED_, pants=RED_, socks=WHT_, shoes=(0.35, 0.18, 0.08), sleeves=True),
         dict(skin=(0.96, 0.82, 0.72), build=1.0, hair=(0.85, 0.65, 0.3), hair_style="short"), ("wide", "stern", "wink", "smug"))
ES = ELF.s
for o in ELF.faces["wink"]:
    if o.name.startswith("elf_eye") and o.location.x < 0:              # one eye squeezed shut
        o.scale = (o.scale[0] * 1.1, o.scale[1], o.scale[2] * 0.12) if abs(o.scale[2]) > 1e-6 else o.scale
        break
_hat = cyl(0.21 * ES, 0.52 * ES, (0, -0.03 * ES, 0.62 * ES + 0.26 * ES), M("elfhat", ELFG), ELF.neck, verts=10)
_hat.data.vertices.foreach_set("co", [c for v in _hat.data.vertices for c in ((v.co.x * (0.05 if v.co.z > 0 else 1.0)), (v.co.y * (0.05 if v.co.z > 0 else 1.0)), v.co.z)])
_hat.rotation_euler = (math.radians(-14), 0, 0)
cyl(0.23 * ES, 0.07 * ES, (0, -0.0 * ES, 0.63 * ES), M("elfbrim", WHT_), ELF.neck, verts=12)
ico("elfbell", 0.055 * ES, (0, -0.16 * ES, 1.12 * ES), M("bell", (0.95, 0.78, 0.15)), ELF.neck, 2)
for sx in (-1, 1):
    ear = cyl(0.06 * ES, 0.2 * ES, (sx * 0.25 * ES, -0.01 * ES, 0.38 * ES), M("elfskin", (0.96, 0.82, 0.72)), ELF.neck, verts=6)
    ear.data.vertices.foreach_set("co", [c for v in ear.data.vertices for c in ((v.co.x * (0.1 if v.co.z > 0 else 1.0)), (v.co.y * (0.1 if v.co.z > 0 else 1.0)), v.co.z)])
    ear.rotation_euler = (0, math.radians(sx * 62), 0)
    ch = ico(f"elfcheek{sx}", 0.05 * ES, (sx * 0.13 * ES, ELF.fy - 0.004 * ES, 0.22 * ES), M("cheek", (0.95, 0.45, 0.5)), ELF.neck, 2); ch.scale = (1, 0.35, 0.8)
NOTE = STR.Batch("notebook"); NOTE.box((0.13, 0.17, 0.02), (0, 0, 0), M("nbook", (0.75, 0.12, 0.12))); NOTE.box((0.12, 0.16, 0.022), (0, 0, 0.002), WHT); NOTE = NOTE.done()
PENC = cube((0.012, 0.012, 0.12), (0, -3000, -500), M("pencil", (1.0, 0.8, 0.1)))
PHONE = STR.Batch("phone"); PHONE.box((0.08, 0.012, 0.15), (0, 0, 0), BLK_ and M("phoneb", BLK_)); PHONE.box((0.07, 0.014, 0.13), (0, -0.001, 0), STR.glow("screen", (0.55, 0.8, 1.0), 2.0)); PHONE = PHONE.done()

HOMEK = dict(football=True, helmet=RED_, jersey=RED_, trim=WHT_, shorts=WHT_, socks=RED_, shoes=WHT_, sleeves=True)
AWAYK = dict(football=True, helmet=GRN_, jersey=GRN_, trim=WHT_, shorts=WHT_, socks=GRN_, shoes=BLK_, sleeves=True)
PRAC = dict(jersey=RED_, trim=WHT_, shorts=(0.2, 0.2, 0.22), socks=WHT_, shoes=WHT_, sleeves=False)      # practice gear, faces visible
RB = BG("rb", 1.85, dict(HOMEK, number=28), dict(skin=SKINS[0], build=1.15), ("determined", "shocked", "scared"))
OL = BG("ol", 1.95, dict(HOMEK, number=71), dict(skin=SKINS[1], build=1.65), ("determined", "scared"))
DL = BG("dl", 1.95, dict(AWAYK, number=94), dict(skin=SKINS[3], build=1.6), ("stern", "shocked"))
KICK = BG("kicker", 1.8, dict(PRAC, number=3), dict(skin=SKINS[4], build=0.95, hair=(0.9, 0.8, 0.4), hair_style="flat"), ("determined", "shocked", "scared", "sad"))
LIFT = BG("lifter", 1.9, dict(PRAC, number=55, jersey=(0.3, 0.3, 0.33)), dict(skin=SKINS[2], build=1.6, hair=(0.08, 0.06, 0.05), hair_style="buzz"), ("determined", "scared", "shocked"))
TUBG = BG("tubguy", 1.9, dict(jersey=SKINS[3], trim=SKINS[3], shorts=(0.2, 0.3, 0.6), sleeves=False), dict(skin=SKINS[3], build=1.4, hair=(0.08, 0.06, 0.05), hair_style="afro"), ("smug", "scared", "shocked"))
SHWR = BG("showerguy", 1.88, dict(jersey=SKINS[1], trim=SKINS[1], pants=WHT_, shoes=SKINS[1], sleeves=False), dict(skin=SKINS[1], build=1.3, hair=(0.4, 0.26, 0.12), hair_style="short"), ("smug", "scared", "shocked"))
ROOK = BG("rookie", 1.85, dict(PRAC, number=19), dict(skin=SKINS[5], build=1.1, hair=(0.1, 0.08, 0.05), hair_style="afro"), ("determined", "shocked", "scared"))
SNAP = BG("snapper", 1.9, dict(PRAC, number=46), dict(skin=SKINS[4], build=1.2, hair=(0.45, 0.3, 0.15), hair_style="short", beard=(0.45, 0.3, 0.15), beard_style="full"), ("determined", "hyped", "shocked"))
ROSTER = [BG(f"plr{i}", 1.9, dict(PRAC, number=[12, 88, 33, 77][i]), dict(skin=SKINS[(i * 2) % 6], build=1.1 + 0.15 * (i % 3), hair=(0.1, 0.08, 0.05), hair_style=["short", "buzz", "afro", "flat"][i]),
             ("determined", "sad", "shocked", "flop")) for i in range(4)]
WD.settle()
PEOPLE = [ELF, RB, OL, DL, KICK, LIFT, TUBG, SHWR, ROOK, SNAP] + ROSTER

# ================================================================ the facility (far off the field)
IX = V(300.0, 0.0)
FB = STR.Batch("facility")
FB.box((60, 30, 0.1), (IX.x + 14, IX.y, -0.05), M("floor", (0.55, 0.55, 0.58)))
FB.box((60, 0.3, 4.5), (IX.x + 14, IX.y + 4.9, 2.25), M("wallc", (0.82, 0.8, 0.76)))
# locker room: 10 lockers along the back wall, open side facing -y
LKX = [IX.x - 4.5 + k * 1.0 for k in range(10)]
LKY = IX.y + 4.4
LKC = M("locker", (0.15, 0.2, 0.42)); LKIN = M("lockin", (0.62, 0.64, 0.68))
for x in LKX:
    FB.box((0.96, 0.05, 2.2), (x, LKY + 0.28, 1.1), LKIN)
    for sx in (-1, 1):
        FB.box((0.04, 0.6, 2.2), (x + sx * 0.48, LKY, 1.1), LKC)
    FB.box((0.96, 0.6, 0.04), (x, LKY, 2.2), LKC); FB.box((0.96, 0.6, 0.04), (x, LKY, 0.02), LKC); FB.box((0.92, 0.5, 0.03), (x, LKY + 0.03, 1.75), LKC)
FB.box((8.0, 0.45, 0.08), (IX.x, LKY - 1.4, 0.46), M("benchw", (0.7, 0.5, 0.3)))
for x in (-3.5, 0, 3.5):
    FB.box((0.08, 0.35, 0.44), (IX.x + x, LKY - 1.4, 0.22), STEEL)
# weight room corner
WRP = IX + V(14.0, 0.0)
FB.box((0.42, 1.5, 0.1), (WRP.x, WRP.y, 0.45), M("pad", (0.08, 0.08, 0.1)))
for sx in (-1, 1):
    FB.box((0.06, 0.06, 1.7), (WRP.x + sx * 0.62, WRP.y + 0.95, 0.85), STEEL)
for k in range(4):
    FB.cyl(0.3 - 0.04 * k, 0.07, (WRP.x + 1.4, WRP.y + 0.5, 0.04 + 0.075 * k), M("plates", (0.12, 0.12, 0.13)), seg=14)
# cold tub
CTP = IX + V(21.0, 0.0)
for sx in (-1, 1):
    FB.box((0.12, 1.8, 0.95), (CTP.x + sx * 1.2, CTP.y, 0.475), STEEL); FB.box((2.5, 0.12, 0.95), (CTP.x, CTP.y + sx * 0.9, 0.475), STEEL)
FB.box((2.3, 1.7, 0.04), (CTP.x, CTP.y, 0.8), M("icewater", (0.55, 0.85, 1.0)))
for k in range(8):
    FB.box((0.14, 0.14, 0.1), (CTP.x - 0.9 + 0.26 * k, CTP.y + 0.6 * math.sin(k * 2.3), 0.83), M("ice", (0.92, 0.97, 1.0)))
# showers: tiled wall, a pipe, a vent
SHP = IX + V(28.0, 0.0)
for i in range(10):
    for j in range(8):
        FB.box((0.48, 0.02, 0.48), (SHP.x - 2.25 + i * 0.5, IX.y + 4.74, 0.25 + j * 0.5), M("tile", (0.9, 0.93, 0.95)))
FB.cyl(0.04, 0.6, (SHP.x, IX.y + 4.5, 2.4), STEEL, seg=8); FB.cyl(0.12, 0.05, (SHP.x, IX.y + 4.3, 2.15), STEEL, seg=10)
VENT = V(SHP.x + 1.4, IX.y + 4.7, 2.9)
FB.box((0.7, 0.06, 0.45), (VENT.x, VENT.y + 0.04, VENT.z), M("venthole", (0.02, 0.02, 0.03)))
for k in range(5):
    FB.box((0.72, 0.05, 0.035), (VENT.x, VENT.y - 0.02, VENT.z - 0.18 + k * 0.09), M("slat", (0.7, 0.72, 0.75)))
FACILITY = FB.done()
VENTEYES = [ico(f"venteye{k}", 0.05, (0, -3000, -500), STR.glow("venteyem", (1.0, 0.12, 0.08), 3.0), None, 1) for k in range(2)]
# locker doors (hinge at the locker's left edge)
DOORS = []
for k, x in enumerate(LKX):
    db = STR.Batch(f"door{k}"); db.box((0.92, 0.03, 2.12), (0.46, 0, 1.08), LKC); db.box((0.04, 0.03, 0.2), (0.82, -0.03, 1.1), STEEL)
    for j in range(4):
        db.box((0.5, 0.035, 0.03), (0.46, 0, 1.85 + j * 0.06), LKIN)
    d = db.done(); d.location = (x - 0.46, LKY - 0.31, 0); DOORS.append(d)
COAL = []
for k in range(5):
    for j in range(3):
        o = ico(f"coal{k}{j}", 0.15, (0, -3000, -500), M("coalm", (0.06, 0.06, 0.07)), None, 1); o.scale = (1.2, 1, 0.9); COAL.append(o)
KEYS = STR.Batch("keys"); KEYS.box((0.06, 0.02, 0.09), (0, 0, 0), M("fob", RED_)); KEYS.cyl(0.03, 0.01, (0, 0, 0.07), M("gold", (0.95, 0.78, 0.15)), seg=10, rot=(math.pi / 2, 0, 0)); KEYS = KEYS.done()
KEYGLOW = ico("keyglow", 0.18, (0, -3000, -500), STR.glow("keyg", (1.0, 0.85, 0.3), 1.5, alpha=0.5), None, 2)
LIGHTS = STR.Batch("xmaslights")
for k in range(40):
    LIGHTS.box((0.06, 0.06, 0.09), (LKX[0] - 0.4 + k * 0.245, LKY - 0.32, 2.3 - 0.06 * abs(math.sin(k * 0.8))), [M("l1", RED_), M("l2", (0.1, 0.7, 0.2)), M("l3", (1.0, 0.85, 0.2)), M("l4", (0.2, 0.4, 1.0))][k % 4])
LIGHTS = LIGHTS.done()
TREE = STR.Batch("tree")
for k in range(4):
    TREE.cyl(0.55 - 0.12 * k, 0.6, (0, 0, 0.35 + 0.42 * k), M("treeg", (0.1, 0.4, 0.18)), seg=10, r2=0.05)
TREE.cyl(0.07, 0.3, (0, 0, 0.15), M("trunk", (0.4, 0.26, 0.14)), seg=8)
TREE = TREE.done()
# the long snapper's car: a low red sports car with a giant gold bow
CARB = STR.Batch("car"); CR = M("carred", (0.85, 0.06, 0.06)); GLD = M("bowgold", (0.95, 0.75, 0.15))
CARB.box((2.0, 4.4, 0.55), (0, 0, 0.52), CR); CARB.box((1.6, 1.7, 0.42), (0, -0.2, 0.98), M("carglass", (0.2, 0.25, 0.3)))
CARB.box((1.9, 0.6, 0.18), (0, 2.0, 0.55), CR); CARB.box((2.1, 0.25, 0.08), (0, -2.15, 0.95), CR)
for sx in (-1, 1):
    for y in (-1.4, 1.4):
        CARB.cyl(0.36, 0.28, (sx * 1.0, y, 0.36), INK, seg=14, rot=(0, math.pi / 2, 0))
CARB.box((0.18, 4.42, 0.02), (0, 0, 1.2), GLD); CARB.box((2.02, 0.18, 0.02), (0, 0.6, 0.8), GLD)
CAR = CARB.done()
BOW = [ico(f"bow{k}", 0.35, (0, -3000, -500), GLD, None, 2) for k in range(3)]
FLAG = cube((0.25, 0.25, 0.03), (0, -3000, -500), M("flag", (1.0, 0.85, 0.1)))
BALL = make_football(); BALL.location = (0, -3000, -500)
PROPS = [NOTE, PENC, PHONE, *VENTEYES, *COAL, KEYS, KEYGLOW, CAR, *BOW, FLAG, BALL, POW, *SMOKE, *STARS]
BASESC = {o.name: tuple(o.scale) for o in PROPS}
SKY_DAY = (0.6, 0.8, 0.98)


def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    park(*PROPS)
    for o in PROPS:
        o.scale = BASESC[o.name]; o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0)
    for d in DOORS:
        d.rotation_euler = (0, 0, 0)
    bpy.context.scene.world.color = SKY_DAY


def hand(g, side="R"):
    return g.limbs[side]["hand"].matrix_world.translation.copy()


def fwd(face):
    return V(math.sin(math.radians(face)), math.cos(math.radians(face)), 0)


def arc(p0, p1, u, h):
    return p0.lerp(p1, u) + V(0, 0, h * 4 * u * (1 - u))


def elf_write(p, face, t, ex="wide", z=0.0, writing=True, head=0):
    """the elf, notebook in his left hand, pencil going in his right"""
    w = math.sin(t * 24) if writing else 0.0
    stand(ELF, p, face, ex, z=z, armL=(70, 8), elL=70, armR=(65 + 6 * w, -8), elR=80, head=head)
    WD.settle()
    f = fwd(face)
    NOTE.location = hand(ELF, "L") + f * 0.06 + V(0, 0, 0.03); NOTE.rotation_euler = (math.radians(55), 0, -math.radians(face))
    PENC.location = hand(ELF, "R") + V(0, 0, 0.05); PENC.rotation_euler = (math.radians(35), 0, -math.radians(face))


def elf_sit(p, face, ex="wide", head=0, z=None):
    sit_at(ELF, V(p.x, p.y, (p.z if z is None else z) + 0.22), face, ex, armL=(60, 10), armR=(60, 10), elL=70, elR=70, head=head)


def open_door(k, u):
    DOORS[k].rotation_euler = (0, 0, math.radians(-105 * ease(clamp(u))))


def coal_in(k, slot):
    x = LKX[k]
    for j in range(3):
        COAL[slot * 3 + j].location = (x - 0.24 + 0.24 * j, LKY + 0.02, 0.17 + (0.2 if j == 1 else 0))
BARB = STR.Batch("bar"); BARB.cyl(0.03, 2.0, (0, 0, 0), STEEL, seg=8, rot=(0, math.pi / 2, 0))
for sx in (-1, 1):
    BARB.cyl(0.24, 0.07, (sx * 0.85, 0, 0), M("plates", (0.12, 0.12, 0.13)), seg=14, rot=(0, math.pi / 2, 0))
BAR = BARB.done()
COOLB = STR.Batch("cooler"); COOLB.cyl(0.32, 0.75, (0, 0, 0.375), M("gator", (1.0, 0.5, 0.08)), seg=12); COOLB.cyl(0.34, 0.06, (0, 0, 0.78), WHT, seg=12)
COOLER = COOLB.done()
SBENCH = STR.Batch("sidebench"); SBENCH.box((0.5, 3.0, 0.08), (0, 0, 0.46), M("sb", (0.75, 0.75, 0.78)))
for y in (-1.3, 1.3):
    SBENCH.box((0.4, 0.06, 0.44), (0, y, 0.22), STEEL)
SBENCH = SBENCH.done()
PROPS += [BAR, COOLER, SBENCH, TREE]
BASESC.update({o.name: tuple(o.scale) for o in (BAR, COOLER, SBENCH, TREE)})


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


ELFTOP = V(LKX[5], LKY - 0.05, 2.22)                                    # perched on top of a locker


def dressing(t, scared_at=None):
    for k, g in enumerate(ROSTER):
        x = LKX[[1, 3, 7, 8][k]]
        sc = scared_at is not None and t >= scared_at
        stand(g, V(x, LKY - 0.95), 0 if not sc else 20 * (1 if k % 2 else -1), "sad" if sc else "determined",
              armL=(20, 15), armR=(20, 15), head=-30 if sc else 0)


# ================================================================ s01: the hire
def s01_hook(t):
    reset(t)
    stand(ELF, ELFTOP, 180, "wide", z=ELFTOP.z, armL=(70, 8), elL=70, armR=(10, 15))
    WD.settle()
    NOTE.location = hand(ELF, "L") + fwd(180) * 0.06 + V(0, 0, 0.03); NOTE.rotation_euler = (math.radians(55), 0, math.pi)
    dressing(t, scared_at=B["creepy"])
    WD.settle()
    hd = head_of(ELF)
    if t < B["creepy"]:                                                 # the locker room
        cam(V(IX.x - 2.0, LKY - 6.5, 1.7), V(IX.x + 0.3, LKY - 0.5, 1.6), 24)
    elif t < B["blink"]:                                                # up on the lockers, looking down at everyone
        cam(V(IX.x + 0.8, LKY - 3.6, 1.2), hd + V(0, 0, -0.25), 30)
    else:                                                               # nobody has ever seen him blink
        u = ease(clamp((t - B["blink"]) / 2.0))
        cam(hd + V(0.1, -lerp(1.6, 0.9, u), -0.05), hd + V(0, 0, -0.05), 60)


# ================================================================ s02: weight room, cold tub, shower vents
def s02_places(t):
    reset(t)
    if t < B["tub"]:                                                    # benching, and the elf is sitting on the plates
        BAR.location = (WRP.x, WRP.y - 0.25, 1.35)
        on_back(LIFT, V(WRP.x, WRP.y + 0.4, 0.5 + 0.27), 180, "scared", armL=(90, 22), armR=(90, 22), elL=4, elR=4, legL=-20, legR=-20, knL=85, knR=85, head=-10)
        elf_sit(V(WRP.x + 1.4, WRP.y + 0.5, 0.34), 240, "wide")
        WD.settle()
        cam(V(WRP.x + 1.6, WRP.y - 2.6, 1.3), V(WRP.x + 0.6, WRP.y + 0.0, 0.8), 26)
    elif t < B["shower"]:                                               # cold tub: a head comes up out of the ice
        sit_at(TUBG, V(CTP.x - 0.45, CTP.y, 0.35), 150, "scared" if t >= B["tub"] + 0.4 else "smug", armL=(20, 30), armR=(20, 30), legs=-80)
        rise = ease(clamp((t - B["tub"] - 0.1) / 0.5))
        stand(ELF, V(CTP.x + 0.45, CTP.y - 0.1), 255, "wide", z=lerp(-0.4, 0.2, rise), armL=(10, 15), armR=(10, 15))
        WD.settle()
        cam(V(CTP.x - 0.2, CTP.y - 3.2, 1.6), V(CTP.x, CTP.y, 0.95), 28)
    else:                                                               # showers: two glowing eyes in the vent
        turned = t >= B["vent"] + 0.25
        stand(SHWR, V(SHP.x + 0.4, IX.y + 3.5), 200 if turned else 0, "scared" if turned else "smug", armL=(20, 15), armR=(20, 15), head=-35 if turned else 0)
        if t >= B["vent"]:
            for k, o in enumerate(VENTEYES):
                o.location = (VENT.x - 0.13 + 0.26 * k, VENT.y - 0.07, VENT.z + 0.03); o.scale = (1.8, 0.4, 1.4)
        WD.settle()
        cam(V(SHP.x - 1.4, IX.y + 0.2, 1.3), V(SHP.x + 0.9, IX.y + 4.2, 2.2), 26)


# ================================================================ s03: he writes it down
SL = V(-HW - 1.6, 0.0)                                                  # the elf's spot on the sideline, standing on a cooler


def elf_sideline(t, y, ex="wide"):
    COOLER.location = (SL.x, y, 0)
    elf_write(V(SL.x, y), 90, t, ex, z=0.8)


def s03_book(t):
    reset(t)
    if t < B["fwrite"]:                                                 # FUMBLE
        y0 = -10.0
        a = t - B["s03"]
        p = V(-6.0, y0 + 7.5 * a)
        walk(RB, p, 0, t, "determined" if t < B["fumble"] else "shocked", speed=12, run=True)
        WD.settle()
        if t < B["fumble"]:
            BALL.location = hand(RB, "R") + V(0, 0.05, 0.05)
        else:
            b = t - B["fumble"]
            BALL.location = V(p.x + 0.8 * b, p.y + 1.0 + 2.5 * b, max(0.12, 1.1 + 3.0 * b - 4.9 * b * b)); BALL.rotation_euler = (b * 12, b * 5, 0)
        cam(V(p.x - 4.6, p.y - 1.2, 1.3), V(p.x, p.y + 0.9, 1.0), 28)
    elif t < B["holding"]:
        elf_sideline(t, -6.0)
        cam(V(SL.x + 2.6, -7.2, 1.3), V(SL.x, -6.0, 1.25), 30)
    elif t < B["hwrite"]:                                               # HOLDING: arms locked around the guy, flag flies in
        stand(OL, V(0, 0.0), 0, "scared", armL=(85, 18), armR=(85, 18), elL=40, elR=40, lean=10)
        stand(DL, V(0, 1.05), 180, "shocked", armL=(140, 40), armR=(140, 40))
        b = t - B["holding"]
        FLAG.location = (lerp(4.0, 1.0, min(1, b / 0.5)), lerp(-3.0, 0.2, min(1, b / 0.5)), max(0.02, 2.2 * (1 - min(1, b / 0.5)) + 1.6 * math.sin(math.pi * min(1, b / 0.5))))
        FLAG.rotation_euler = (b * 6, b * 4, 0)
        WD.settle()
        cam(V(-3.6, -2.6, 1.5), V(0, 0.5, 1.2), 28)
    elif t < B["kick"]:
        elf_sideline(t, -6.0)
        cam(V(SL.x + 2.6, -7.2, 1.3), V(SL.x, -6.0, 1.25), 30)
    elif t < B["kwrite"]:                                               # the extra point: wide right
        kp = V(0, GL - 13.0)
        a = t - B["kick"]
        if a < 0.3:
            u = a / 0.3
            KICK.set_face("determined"); KICK.pose(kp.x - 0.3, kp.y - 0.6, 10, legR=lerp(-50, 95, u), knR=lerp(60, 0, u), armL=(40, 70), armR=(-20, 40), lean=-10)
            BALL.location = (kp.x, kp.y, 0.15)
        else:
            KICK.set_face("shocked"); KICK.pose(kp.x - 0.3, kp.y - 0.6, 10, legR=95, armL=(150, 30), armR=(150, 30))
            u = min(1.0, (a - 0.3) / 1.2)
            BALL.location = arc(V(kp.x, kp.y, 0.2), V(7.5, GL + EZ + 4, 4.0), u, 7.0); BALL.rotation_euler = (a * 14, 0, 0.3)
        WD.settle()
        cam(V(kp.x - 2.0, kp.y - 6.0, 2.0), V(2.5, GL + EZ, 3.5), 24)
    elif t < B["stare"]:
        elf_sideline(t, -6.0)
        cam(V(SL.x + 2.6, -7.2, 1.3), V(SL.x, -6.0, 1.25), 30)
    else:                                                               # ...and then he stares at him. for 45 minutes.
        bp = V(-HW - 3.0, -10.0)
        SBENCH.location = (bp.x, bp.y, 0)
        sit_at(KICK, V(bp.x, bp.y - 0.35, 0.95), 90, "scared" if t < B["lapse0"] else "sad", armL=(40, 10), armR=(40, 10), elL=80, elR=80, head=10)
        stand(ELF, V(bp.x, bp.y + 0.45), 180, "wide", z=0.5, armL=(10, 15), armR=(10, 15))
        u = clamp((t - B["lapse0"]) / (B["lapse1"] - B["lapse0"]))
        sky = [V(*SKY_DAY), V(1.0, 0.6, 0.3), V(0.08, 0.1, 0.25)]
        c = sky[0].lerp(sky[1], u * 2) if u < 0.5 else sky[1].lerp(sky[2], (u - 0.5) * 2)
        bpy.context.scene.world.color = tuple(c)
        WD.settle()
        cam(V(bp.x + 2.4, bp.y - 0.2, 1.15), V(bp.x, bp.y + 0.05, 1.05), 30)


# ================================================================ s04: scrolling through his DMs
def s04_phone(t):
    reset(t)
    bench = V(IX.x + 0.6, LKY - 1.4)
    look = ease(clamp((t - (B["back"] + 0.9)) / 0.8))
    w = math.sin(t * 6)
    sit_at(ELF, V(bench.x, bench.y, 0.5 + 0.22), lerp(180, 110, look), "wide" if look < 0.5 else "stern",
           armL=(75, 8), armR=(70 + 4 * w, -6), elL=80, elR=85)
    WD.settle()
    f = fwd(lerp(180, 110, look))
    PHONE.location = hand(ELF, "L") + f * 0.08 + V(0, 0, 0.08); PHONE.rotation_euler = (math.radians(-30), 0, -math.radians(lerp(180, 110, look)) + math.pi)
    if t < B["back"]:
        pass
    else:
        u = clamp((t - B["back"]) / 0.7)
        p = V(IX.x + 4.5, LKY - 2.2).lerp(V(IX.x + 2.3, LKY - 2.0), u)
        if u < 1:
            walk(ROOK, p, 270, t, "determined", speed=8)
        else:
            stand(ROOK, p, 260, "shocked", armL=(20, 25), armR=(20, 25))
    WD.settle()
    hd = head_of(ELF)
    if t < B["back"]:                                                   # the empty locker room, then: him. on the bench. on the phone.
        cam(V(IX.x - 1.2, LKY - 4.8, 1.2), V(bench.x, bench.y, 0.8), 28)
    elif t < B["scroll"]:
        cam(V(IX.x - 0.6, LKY - 5.2, 1.3), V(IX.x + 1.4, bench.y - 0.3, 0.9), 26)
    else:                                                               # his face lit by the screen
        cam(hd + V(-0.6, -1.4, -0.15), hd + V(0, 0, -0.3), 32)


# ================================================================ s05: coal. coal. coal. coal.
CK = [1, 3, 5, 7]


def s05_coal(t):
    reset(t)
    TREE.location = (IX.x + 6.0, LKY - 1.2, 0)
    for k, g in enumerate(ROSTER):
        x = LKX[CK[k]]
        opened = t >= B["lockers"] if k < 0 else t >= B[f"c{k + 1}"] - 0.15
        stand(g, V(x - 0.4, LKY - 1.0), 0, "sad" if opened else "determined", armR=(60, 10) if not opened else (10, 15), elR=20, armL=(10, 15), head=10 if opened else 0)
        if opened:
            open_door(CK[k], (t - (B[f"c{k + 1}"] - 0.15)) / 0.25)
            coal_in(CK[k], k)
    stand(SNAP, V(LKX[9], LKY - 1.0), 0, "determined", armL=(10, 15), armR=(10, 15))
    stand(ELF, ELFTOP, 180, "wide", z=ELFTOP.z, armL=(70, 8), elL=70, armR=(10, 15))
    WD.settle()
    NOTE.location = hand(ELF, "L") + fwd(180) * 0.06 + V(0, 0, 0.03); NOTE.rotation_euler = (math.radians(55), 0, math.pi)
    cur = None
    for k in range(4):
        if t >= B[f"c{k + 1}"] - 0.2:
            cur = k
    if cur is None:                                                     # christmas morning, lights up, everybody at their locker
        cam(V(IX.x + 1.0, LKY - 6.4, 1.8), V(IX.x + 0.6, LKY - 0.4, 1.4), 24)
    else:                                                               # over the shoulder, into the locker: coal
        x = LKX[CK[cur]]
        cam(V(x + 0.75, LKY - 1.6, 1.2), V(x, LKY + 0.0, 0.35), 30)


# ================================================================ s06: except the long snapper
CARP = V(0, 0)


def s06_car(t):
    reset(t)
    if t < B["ferrari"]:
        for k, g in enumerate(ROSTER):
            stand(g, V(LKX[CK[k]] - 0.4, LKY - 1.0), 0, "sad", armL=(10, 15), armR=(10, 15))
            open_door(CK[k], 1.0); coal_in(CK[k], k)
        opened = t >= B["sopen"]
        stand(SNAP, V(LKX[9], LKY - 1.0), 0 if not opened else 0, "shocked" if opened else "determined", armR=(60, 10), elR=20, armL=(10, 15))
        if opened:
            open_door(9, (t - B["sopen"]) / 0.25)
            KEYS.location = (LKX[9], LKY + 0.05, 1.55); KEYGLOW.location = KEYS.location; KEYGLOW.scale = (1 + 0.1 * math.sin(t * 8),) * 3
        TREE.location = (IX.x + 6.0, LKY - 1.2, 0)
        WD.settle()
        x = LKX[9]
        cam(V(x - 1.4, LKY - 2.6, 1.9), V(x, LKY + 0.05, 1.35), 30)
    else:                                                               # a red sports car with a bow on it, on the fifty
        CAR.location = (CARP.x, CARP.y, 0)
        for k, o in enumerate(BOW):
            o.location = (CARP.x + (-0.35, 0.35, 0)[k], CARP.y + 0.6, 1.25 + (0.05 if k < 2 else 0)); o.scale = ((1.0, 0.5, 0.6) if k < 2 else (0.45, 0.45, 0.45))
        arms_up(SNAP, CARP + V(-1.6, -1.6), 200, "hyped", t=t)
        for k, g in enumerate(ROSTER):
            p = CARP + V(-3.2 + 1.6 * k, -4.0 - 0.6 * (k % 2))
            stand(g, p, math.degrees(math.atan2(CARP.x - p.x, CARP.y - p.y)), "shocked" if t < B["why"] else "sad", armL=(10, 15), armR=(10, 15))
        WD.settle()
        if t < B["why"]:
            cam(V(-5.0, -8.5, 3.4), V(0, 0, 0.6), 26)
        else:                                                           # their faces, over the car
            cam(V(3.0, 4.6, 2.2), V(-0.4, -3.0, 1.1), 26)


# ================================================================ s07: the elf just winks
def s07_wink(t):
    reset(t)
    CAR.location = (CARP.x, CARP.y, 0)
    for k, o in enumerate(BOW):
        o.location = (CARP.x + (-0.35, 0.35, 0)[k], CARP.y + 0.6, 1.25 + (0.05 if k < 2 else 0)); o.scale = ((1.0, 0.5, 0.6) if k < 2 else (0.45, 0.45, 0.45))
    elf_sit(V(CARP.x + 0.4, CARP.y + 1.8, 0.8), 200, "wink" if t >= B["wink"] else "wide")
    WD.settle()
    hd = head_of(ELF)
    u = ease(clamp((t - B["s07"]) / 1.0))
    cam(hd + fwd(200) * lerp(1.6, 0.85, u) + V(0, 0, -0.05), hd + V(0, 0, -0.08), 34)


SHOTS = [
    ("s01_hook", 0.0, B["s02"], s01_hook, False),
    ("s02_places", B["s02"], B["s03"], s02_places, False),
    ("s03_book", B["s03"], B["s04"], s03_book, False),
    ("s04_phone", B["s04"], B["s05"], s04_phone, False),
    ("s05_coal", B["s05"], B["s06"], s05_coal, False),
    ("s06_car", B["s06"], B["s07"], s06_car, False),
    ("s07_wink", B["s07"], DUR, s07_wink, False),
]
if __name__ == "__main__":
    run(SHOTS, DUR)
