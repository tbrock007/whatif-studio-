"""Ep42: What if Derrick Henry had to stiff-arm everything?  No logos.  python3 scene.py chunk|multi|times|plan ..."""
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
from goose import goose_template, hero_goose, waddle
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
_R = _rnd.Random(42)
GRN, GLD, WHT_, RED_ = (0.09, 0.3, 0.2), (0.98, 0.74, 0.12), (0.97, 0.97, 0.97), (0.78, 0.08, 0.1)
NAVY, BLK, SILV = (0.08, 0.12, 0.3), (0.07, 0.07, 0.08), (0.7, 0.72, 0.76)
_before = set(bpy.data.objects)
build_field(endzone=NAVY, crowd_cols=[NAVY, (0.45, 0.7, 0.95), WHT_, NAVY, (0.2, 0.2, 0.22), SILV])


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

SEC_Y = 3.0                                                              # section 112: no mini fans here, our real fans sit in it


HOLE_Y = 0.0                                                               # set below, before the crowd is built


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
                if random.random() < density and not (sgn > 0 and abs(y - HOLE_Y) < SEC_Y and r < 6):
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
HNAVY, HSKY = (0.05, 0.1, 0.27), (0.45, 0.7, 0.95)
AWY = (0.85, 0.1, 0.12)


def BG(name, h, kit, look, faces=FACES):
    g = Goof(name, h, kit, look, faces=faces)
    blockify(g, kit, look)
    return g


HK = dict(football=True, helmet=HNAVY, helmet_stripe=HSKY, jersey=HNAVY, trim=HSKY, shorts=WHT_, socks=HNAVY, shoes=WHT_, sleeves=True, number=22)
CK = dict(jersey=HNAVY, trim=HSKY, number=22, shorts=(0.3, 0.32, 0.36), socks=WHT_, shoes=(0.08, 0.08, 0.09), sleeves=True)
HLOOK = dict(skin=SKINS[0], build=1.45, hair=(0.05, 0.04, 0.04), hair_style="ponytail", beard=(0.05, 0.04, 0.04), beard_style="goatee")
HEN = BG("henry", 1.92, HK, HLOOK)                     # in pads, on the field
HENC = BG("henryc", 1.92, CK, HLOOK)                   # off the field: jersey, no helmet
SAFE = BG("safety", 1.85, dict(football=True, helmet=AWY, jersey=AWY, trim=WHT_, shorts=WHT_, socks=AWY, shoes=BLK, sleeves=True, number=31),
          dict(skin=SKINS[1], build=1.05), ("determined", "shocked", "scared", "hyped", "smug", "flop"))
FAN1 = BG("fan1", 1.75, dict(jersey=HSKY, trim=HNAVY, pants=(0.2, 0.25, 0.4), shoes=WHT_, sleeves=True), dict(skin=SKINS[4], build=1.3,
          hair=(0.4, 0.25, 0.1), hair_style="short", beard=(0.4, 0.25, 0.1), beard_style="full"), ("shocked", "sad", "stare", "hyped"))
SUIT = BG("suit", 1.8, dict(jersey=(0.15, 0.15, 0.18), trim=WHT_, pants=(0.15, 0.15, 0.18), shoes=BLK, sleeves=True),
          dict(skin=SKINS[5], build=1.0, hair=(0.25, 0.18, 0.1), hair_style="short", glasses=True), ("scared", "shocked", "flop", "stare"))
SURF = BG("surfer", 1.8, dict(jersey=(0.98, 0.55, 0.1), trim=(0.98, 0.55, 0.1), shorts=(0.1, 0.6, 0.6), shoes=SKINS[1], sleeves=False),
          dict(skin=SKINS[1], build=0.95, hair=(0.95, 0.85, 0.45), hair_style="short"), ("hyped", "stare", "shocked", "smug"))
MATE = BG("mate", 1.95, dict(HK, number=74), dict(skin=SKINS[2], build=1.6), ("hyped", "shocked", "stare"))
PEOPLE = [HEN, HENC, SAFE, FAN1, SUIT, SURF, MATE]
WD.settle()

TPL = goose_template(); REFT = goose_template("refgoose_tpl", ref=True)
REF = hero_goose(REFT, "ref_goose")
for _o in (TPL, REFT):
    _o.location = (0, -3000, -500)
GWING = cube((0.55, 0.12, 0.08), (0, -3000, -500), M("gwing", (0.97, 0.97, 0.97)))     # the stiff-arming wing
GWING2 = cube((0.14, 0.14, 0.04), (0, -3000, -500), M("gwingtip", (0.05, 0.05, 0.06)))
FLAG = cube((0.18, 0.18, 0.04), (0, -3000, -500), M("flag", (1.0, 0.85, 0.05)))

# ================================================================ props
BALL = make_football(); BALL.location = (0, -3000, -500)
NACHO = cube((0.32, 0.22, 0.06), (0, -3000, -500), M("nacho", (0.98, 0.78, 0.2)))
DUMMY = cyl(0.3, 1.5, (0, -3000, -500), M("dummy", (0.85, 0.12, 0.1)), None, 12)
DEBRIS = [cube((_R.uniform(0.2, 0.6), _R.uniform(0.05, 0.3), _R.uniform(0.1, 0.5)), (0, -3000, -500),
               M("deb" + str(k % 3), [(0.45, 0.32, 0.2), (0.55, 0.55, 0.5), (0.7, 0.2, 0.15)][k % 3])) for k in range(10)]
COW = empty("cow")
_cw = M("coww", (0.96, 0.96, 0.96)); _cb = M("cowb", (0.08, 0.08, 0.08))
cube((1.3, 0.6, 0.6), (0, 0, 0.75), _cw, COW); cube((0.4, 0.35, 0.35), (0.75, 0, 1.0), _cw, COW); cube((0.5, 0.62, 0.3), (0.2, 0, 0.9), _cb, COW)
for _dx in (-0.45, 0.45):
    for _dy in (-0.2, 0.2):
        cube((0.12, 0.12, 0.45), (_dx, _dy, 0.22), _cw, COW)
COW.location = (0, -3000, -500)
PROPS = [BALL, NACHO, DUMMY, FLAG, GWING, GWING2, POW, *SMOKE, *STARS, *DEBRIS]
BASESC = {o.name: tuple(o.scale) for o in PROPS}


def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    park(*PROPS, REF, COW)
    if t < L("03_checkout") - 0.5 or t > L("04_beach"):
        KIOSK.location = (0, -3000, -500)
    REF.scale = (1, 1, 1)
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


def stiff(g, p, face, k=1.0, ex="determined", ball=True, t=0.0):
    """THE stiff arm: right arm locked out straight ahead, ball tucked in the left, mid-stride, leaning in"""
    k = clamp(k)
    g.set_face(ex)
    g.pose(p.x, p.y, face, legL=30, legR=-22, knL=20, knR=35, armR=(lerp(45, 88, k), lerp(10, 0, k)), elR=lerp(95, 0, k),
           armL=(55, -15) if ball else (20, 10), elL=110 if ball else 30, lean=lerp(10, 22, k), head=-8)
    if ball:
        hold(BALL, g, "L", off=(0, 0.02, -0.05), rot=(math.pi / 2, 0, 0))


def tote(g, p, face, t, ex="determined", speed=8.0):
    """running with the ball tucked"""
    walk(g, p, face, t, ex, run=True, speed=speed)
    WD.settle()
    g.limbs["L"]["sh"].rotation_euler = (math.radians(55), math.radians(15), 0); g.limbs["L"]["el"].rotation_euler = (math.radians(110), 0, 0)
    hold(BALL, g, "L", off=(0, 0.02, -0.05), rot=(math.pi / 2, 0, 0))


def palm(g):
    WD.settle()
    return g.limbs["R"]["hand"].matrix_world.translation.copy()


def tumble(o_root, t, a, spin=(9, 0, 5)):
    o_root.rotation_mode = "XYZ"; o_root.rotation_euler = (a * spin[0], a * spin[1], a * spin[2])


# ================================================================ sets (each on its own patch far from the field)
def ground(name, x, y, size, col, z=0.0):
    return cube((size, size, 0.2), (x, y, z - 0.1), M(name, col))


# --- revolving door plaza at x=300
DX, DY = 300.0, 0.0
DB_ = STR.Batch("plaza")
DB_.box((80, 80, 0.2), (DX, DY, -0.1), M("plazaf", (0.55, 0.55, 0.57)))
for i in range(-20, 21):
    DB_.box((0.04, 80, 0.01), (DX + i * 2, DY, 0.005), M("plazal", (0.45, 0.45, 0.47)))
GLASSM = M("tower", (0.32, 0.55, 0.72), gloss=True); FRAMEM = M("frame", (0.2, 0.2, 0.22))
DB_.box((40, 1.0, 30), (DX, DY + 2.2, 15), GLASSM)                  # the tower face, door drum cut into it
for i in range(-10, 11):
    DB_.box((0.12, 1.1, 30), (DX + i * 2, DY + 2.15, 15), FRAMEM)
for j in range(1, 10):
    DB_.box((40, 1.1, 0.12), (DX, DY + 2.15, j * 3.2), FRAMEM)
DB_.cyl(1.75, 0.3, (DX, DY + 0.4, 2.65), FRAMEM, seg=24)            # drum canopy and floor plate
DB_.cyl(1.75, 0.04, (DX, DY + 0.4, 0.02), M("drumfloor", (0.25, 0.25, 0.28)), seg=24)
DB_.box((5, 0.3, 1.0), (DX, DY + 2.2, 3.2), M("lobsign", (0.1, 0.1, 0.12)))
PLAZA = DB_.done()
_lob = sign_text("TOWER ONE", 0.55, (0.95, 0.95, 0.95), (DX, DY + 2.0, 3.0))
DOORW = empty("doorw"); DOORW.location = (DX, DY + 0.4, 0)
DGLASS = M("doorglass", (0.6, 0.8, 0.9), gloss=True)
for q in range(4):                                                    # four glass wings round a centre post
    wg = empty(f"wing{q}"); wg.parent = DOORW; wg.location = (0, 0, 0); wg.rotation_euler = (0, 0, q * math.pi / 2)
    cube((0.06, 0.06, 2.3), (0.85, 0, 1.25), FRAMEM, wg)
    cube((1.6, 0.1, 0.1), (0.85, 0, 2.42), FRAMEM, wg); cube((0.1, 0.1, 2.4), (1.62, 0, 1.25), FRAMEM, wg)
    cube((1.6, 0.1, 0.1), (0.85, 0, 0.1), FRAMEM, wg)
cyl(0.08, 2.5, (0, 0, 1.25), FRAMEM, DOORW, 10)

# --- grocery store at x=400: self checkout by the front glass, parking lot beyond (+y)
GX_, GY_ = 400.0, 0.0
GB_ = STR.Batch("store")
GB_.box((60, 60, 0.2), (GX_, GY_ + 20, -0.1), M("asphalt", (0.16, 0.16, 0.18)))
for i in range(-6, 7):
    GB_.box((0.12, 5.0, 0.01), (GX_ + i * 3.0, GY_ + 16, 0.005), M("lotline", (0.95, 0.95, 0.9)))
GB_.box((24, 14, 0.06), (GX_, GY_ - 4.0, 0.03), M("storefloor", (0.86, 0.86, 0.82)))
for i in range(-6, 6):
    for j in range(-3, 4):
        if (i + j) % 2:
            GB_.box((1.0, 1.0, 0.01), (GX_ + i + 0.5, GY_ - 4 + j * 1.0, 0.065), M("tile", (0.72, 0.74, 0.76)))
GB_.box((24, 0.3, 4.0), (GX_, GY_ - 11, 2.0), M("storewall", (0.9, 0.88, 0.8)))      # back wall
for sx in (-1, 1):
    GB_.box((0.3, 14, 4.0), (GX_ + sx * 12, GY_ - 4.0, 2.0), M("storewall", (0.9, 0.88, 0.8)))
CANS = [(0.9, 0.2, 0.15), (0.2, 0.55, 0.9), (0.98, 0.8, 0.2), (0.3, 0.7, 0.35)]
for k, sx in enumerate((-7.0, -3.5, 3.5, 7.0)):                     # aisles of shelves
    GB_.box((1.0, 7.0, 2.0), (GX_ + sx, GY_ - 6.0, 1.0), M("shelf", (0.85, 0.85, 0.86)))
    for r in range(4):
        GB_.box((1.05, 6.6, 0.25), (GX_ + sx, GY_ - 6.0, 0.35 + r * 0.45), M("can" + str((k + r) % 4), CANS[(k + r) % 4]))
GB_.box((24, 0.2, 0.6), (GX_, GY_ + 3.0, 0.3), M("storefront", (0.3, 0.3, 0.33)))        # front: low sill + header
GB_.box((24, 0.4, 0.8), (GX_, GY_ + 3.0, 3.6), M("storefront", (0.3, 0.3, 0.33)))
GB_.box((10, 0.4, 1.2), (GX_, GY_ + 3.0, 4.6), M("redsign", (0.85, 0.12, 0.1)))
STORE = GB_.done()
_ss = sign_text("FOOD MART", 0.8, (0.98, 0.95, 0.9), (GX_, GY_ + 3.25, 4.35), rz=math.pi)
FRONTGLASS = cube((24, 0.06, 2.6), (GX_, GY_ + 3.0, 1.9), M("frontglass", (0.65, 0.82, 0.92), gloss=True))
SHARDS = [cube((_R.uniform(0.2, 0.5), 0.04, _R.uniform(0.2, 0.5)), (0, -3000, -500), M("shard", (0.7, 0.88, 0.96), gloss=True)) for _ in range(14)]
PROPS += SHARDS
BASESC.update({o.name: tuple(o.scale) for o in SHARDS})
KIOSK = empty("kiosk")
cube((0.7, 0.6, 1.0), (0, 0, 0.5), M("kbody", (0.85, 0.86, 0.88)), KIOSK)
cube((0.9, 0.9, 0.06), (-0.75, 0, 0.9), M("kbag", (0.8, 0.8, 0.82)), KIOSK)             # bagging area
cube((0.62, 0.06, 0.45), (0, -0.2, 1.3), M("kscreen", (0.08, 0.1, 0.14)), KIOSK).rotation_euler = (math.radians(-20), 0, 0)
KLIGHT = cyl(0.08, 0.22, (0.25, 0.2, 1.75), STR.glow("klight", (1.0, 0.12, 0.08), 6.0), KIOSK, 12)
cyl(0.02, 0.5, (0.25, 0.2, 1.5), FRAMEM, KIOSK, 6)
KTEXT = sign_text("UNEXPECTED ITEM", 0.075, (1.0, 0.25, 0.2), (0, -0.25, 1.32), rx=math.radians(70))
KTEXT.parent = KIOSK; KTEXT.matrix_parent_inverse = Matrix.Identity(4); KTEXT.location = (0, -0.235, 1.3); KTEXT.rotation_euler = (math.radians(70), 0, 0); KTEXT.scale.y *= -1
KHOME = V(GX_, GY_ + 1.0)
LOTCARS = []
for i, (cx, col) in enumerate(((-6.0, (0.7, 0.1, 0.1)), (-3.0, (0.2, 0.3, 0.6)), (3.0, (0.85, 0.85, 0.88)), (6.0, (0.15, 0.4, 0.25)))):
    c = STR.Car(f"lot{i}", "sedan", color=col); c.root.location = (GX_ + cx, GY_ + 16.0, 0); LOTCARS.append(c)

# --- beach at x=500: sand, wet sand, the ocean (+y)
BX_, BY_ = 500.0, 0.0
BB_ = STR.Batch("beach")
BB_.box((90, 30, 0.2), (BX_, BY_ - 8, -0.1), M("sand", (0.94, 0.85, 0.62)))
BB_.box((90, 120, 0.2), (BX_, BY_ + 67, -0.12), M("wetsand", (0.72, 0.62, 0.42)))
for k in range(18):
    BB_.ico(_R.uniform(0.1, 0.25), (BX_ + _R.uniform(-25, 25), BY_ + _R.uniform(10, 60), 0.0), M("shell", (0.95, 0.9, 0.85)))
BB_.cyl(0.05, 2.4, (BX_ - 4.0, BY_ - 2.0, 1.2), M("pole", (0.9, 0.9, 0.9)), seg=6)
BB_.cyl(1.4, 0.4, (BX_ - 4.0, BY_ - 2.0, 2.4), M("umb", (0.95, 0.25, 0.3)), seg=10, r2=0.05)
BB_.box((0.8, 1.8, 0.05), (BX_ - 3.0, BY_ - 2.5, 0.03), M("towel", (0.2, 0.55, 0.95)))
BEACH = BB_.done()
OCEAN = cube((90, 120, 0.3), (BX_, BY_ + 67, -0.02), M("ocean", (0.1, 0.45, 0.7)))
WAVE = empty("wave")
_wm = M("wavem", (0.12, 0.5, 0.78)); _fm = M("foam", (0.96, 0.98, 1.0))
w_ = cyl(3.0, 60, (0, 0, 0), _wm, WAVE, 24); w_.rotation_euler = (0, math.pi / 2, 0); w_.scale = (1.0, 1.0, 1.0)
f_ = cyl(0.9, 60.2, (0, -1.6, 2.6), _fm, WAVE, 12); f_.rotation_euler = (0, math.pi / 2, 0)
WAVE.location = (0, -3000, -500)
BOARD = cube((0.55, 2.0, 0.08), (0, -3000, -500), M("board", (0.98, 0.95, 0.3)))
PROPS += [BOARD]; BASESC[BOARD.name] = tuple(BOARD.scale)

# --- Kansas at x=650: prairie, a barn, a fence, a sign
KX, KY = 650.0, 0.0
KB_ = STR.Batch("prairie")
KB_.box((200, 200, 0.2), (KX, KY + 60, -0.1), M("prairie", (0.55, 0.68, 0.25)))
KB_.box((6.0, 200, 0.02), (KX - 9.0, KY + 60, 0.01), M("dirtroad", (0.62, 0.5, 0.32)))
KB_.box((5.0, 7.0, 4.0), (KX + 34.0, KY + 45.0, 2.0), M("barn", (0.65, 0.12, 0.1)))
KB_.box((5.4, 7.2, 0.3), (KX + 34.0, KY + 45.0, 4.6), M("barnroof", (0.25, 0.25, 0.27)), rx=0.0)
for i in range(30):
    KB_.box((0.12, 0.12, 1.1), (KX - 6.0, KY - 6 + i * 3.0, 0.55), M("fence", (0.5, 0.38, 0.25)))
    KB_.box((0.06, 3.0, 0.1), (KX - 6.0, KY - 4.5 + i * 3.0, 0.9), M("fence", (0.5, 0.38, 0.25)))
KB_.cyl(0.06, 2.6, (KX - 7.0, KY + 3.0, 1.3), M("signpost", (0.5, 0.5, 0.52)), seg=6)
KB_.box((2.6, 0.08, 1.0), (KX - 7.0, KY + 3.0, 2.6), M("roadsign", (0.1, 0.45, 0.2)))
PRAIRIE = KB_.done()
_ks = sign_text("KANSAS  ^", 0.38, (0.97, 0.97, 0.97), (KX - 7.0, KY + 2.95, 2.5), rz=0.0)
TORN = empty("tornado")
_tm = [M("torn0", (0.42, 0.42, 0.46)), M("torn1", (0.52, 0.52, 0.56)), M("torn2", (0.35, 0.35, 0.39))]
TRINGS = []
for k in range(9):
    r = 0.7 + k * 0.75
    o = cyl(r, 2.3, (0, 0, 1.1 + k * 2.1), _tm[k % 3], TORN, 14)
    TRINGS.append(o)
TORN.location = (0, -3000, -500)
SKYDARK = M("cloud", (0.3, 0.3, 0.34))
CLOUD = cube((500, 500, 3), (0, -3000, -500), SKYDARK)


def tornado(t, p, spin=1.0, tilt=0.0):
    TORN.location = p; TORN.rotation_mode = "XYZ"; TORN.rotation_euler = (tilt, 0, 0)
    for k, o in enumerate(TRINGS):
        o.rotation_euler = (0, 0, t * (6 + k) * spin)
        o.location = (0.35 * math.sin(t * 2.3 + k * 0.6), 0.35 * math.cos(t * 1.9 + k * 0.5), 1.1 + k * 2.1)
    for k, o in enumerate(DEBRIS):
        a = t * (3.0 + 0.3 * k) * spin + k
        rr = 2.0 + k * 0.5
        o.location = (p.x + rr * math.cos(a), p.y + rr * math.sin(a), p.z + 1.0 + k * 1.1)
        o.rotation_euler = (a * 2, a, 0)


# ================================================================ field geometry
L0 = -18.0                                   # Henry's first carry heads +y; the hit lands at midfield (y = 0)
SPD = 7.5


def ref_goose(t, p, face, honk=False, s=1.5, speed=0.5):
    waddle(REF, t, p.x, p.y, face, speed=speed, s=s, honk=honk)


def gwing(p, face, k, s=1.5):
    """the goose's stiff arm: a white wing shooting straight out of its side toward `face`"""
    f = fwd(face)
    reach = (0.35 + 0.55 * clamp(k)) * s
    c = p + f * (reach / 2 + 0.15 * s) + V(0, 0, 0.55 * s)
    GWING.location = c; GWING.rotation_euler = (0, 0, math.atan2(f.y, f.x)); GWING.scale = (BASESC[GWING.name][0] * reach / 0.55, BASESC[GWING.name][1], BASESC[GWING.name][2])
    GWING2.location = c + f * (reach / 2 + 0.05); GWING2.rotation_euler = (0, 0, math.atan2(f.y, f.x))


# ================================================================ shots
def side_cam(p, face, right=3.6, ahead=1.2, h=1.5, aim_ahead=0.9, aim_h=1.2, lens=24, t=0.0, amp=0.0):
    """profile / front three-quarter on a character facing `face`: the angle a stiff arm reads from"""
    f = fwd(face); r = V(f.y, -f.x, 0)
    cam(p + r * right + f * ahead + V(0, 0, h), p + f * aim_ahead + V(0, 0, aim_h), lens, amp=amp, t=t)
def k_in(t, t0, d=0.18):
    return ease(clamp((t - t0) / d))


def s00_hook(t):
    reset(t)
    ts_word = W("00_hook", "stiff"); tdude, tdoor, tgd = W("00_hook", "dude"), W("00_hook", "door"), W("00_hook", "goddamn")
    if t < tdude - 0.35:                                   # hero shot at midfield; snaps into the stiff arm on "stiff-arm"
        p = V(0, 0)
        if t < ts_word - 0.1:
            stand(HEN, p, 0, "smug", armL=(55, -15), elL=110, armR=(10, 8), elR=15)
            hold(BALL, HEN, "L", off=(0, 0.02, -0.05), rot=(math.pi / 2, 0, 0))
        else:
            stiff(HEN, p, 0, k_in(t, ts_word - 0.1), "determined")
        u = ease(clamp(t / 2.5))
        cam(V(lerp(2.2, 1.6, u), lerp(4.6, 3.3, u), lerp(0.7, 1.0, u)), V(0.2, 0, 1.4), 26, amp=0.04 if t > ts_word else 0.0, t=t)
    elif t < tdoor - 0.3:                                  # every dude
        a = t - tdude
        p = V(0, 0)
        stiff(HEN, p, 0, k_in(t, tdude - 0.25, 0.15), "determined")
        if a < 0:
            walk(MATE, V(0, 2.2 + 3 * (-a)), 180, t, "hyped", run=True)
        else:
            q = WD.ball_arc(V(0, 1.6, 0), V(0, 16, 0), a / 1.2, 4.0)
            MATE.set_face("shocked"); MATE.pose(q.x, q.y, 180, armL=(0, 150), armR=(0, 150), legL=20, legR=-20)
            WD.settle(); MATE._z = 1.0; MATE.root.location.z = q.z; MATE.root.rotation_euler = (-a * 6, 0, math.pi)
            impact(t, tdude, V(0, 1.2, 1.5), 1.2)
        side_cam(p, 0, right=5.5, ahead=2.0, aim_ahead=1.6 + min(1.0, max(0, a)) * 1.5, aim_h=1.6, lens=20, amp=0.05 if a > 0 else 0, t=t)
    elif t < tgd - 0.3:                                    # every door
        a = t - tdoor
        p = V(DX + 0.9, DY - 1.7)
        stiff(HENC, p, 0, k_in(t, tdoor - 0.25, 0.15), "determined", ball=False)
        DOORW.rotation_euler = (0, 0, 0.6 + (max(0.0, a) * 24))
        impact(t, tdoor, V(DX + 0.9, DY - 0.6, 1.5), 1.0)
        side_cam(p, 0, right=3.6, ahead=1.6, aim_ahead=1.2, lens=24, amp=0.05 if a > 0 else 0, t=t)
    else:                                                  # every goddamn thing: a cow
        a = t - tgd
        p = V(KX - 2.0, KY + 4.0)
        stiff(HENC, p, 0, k_in(t, tgd - 0.2, 0.15), "determined", ball=False)
        COW.rotation_mode = "XYZ"
        if a < 0:
            COW.location = (p.x + 0.9, p.y + 1.6, 0); COW.rotation_euler = (0, 0, math.pi / 2)
        else:
            q = WD.ball_arc(V(p.x + 0.9, p.y + 1.6, 0), V(p.x - 3, p.y + 16, 0), a / 1.6, 4.5)
            COW.location = q; COW.rotation_euler = (a * 7, a * 3, math.pi / 2 + a * 4)
            impact(t, tgd, V(p.x + 0.4, p.y + 1.0, 1.4), 1.1)
        cam(p + V(7.5, -1.0, 1.6), p + V(0.5, 3.0, 1.8), 20)


def s01_safety(t):
    reset(t)
    tS = W("01_safety", "stiff"); trow = W("01_safety", "third"); teat = W("01_safety", "eating")
    SEAT = V(HW + 6 + 2 * 0.9, 0.0, 1.55)
    if t < tS:                                             # first carry, the safety comes in hot
        y = (t - tS) * SPD - 0.9
        if t < tS - 0.3:
            tote(HEN, V(0.2, y), 0, t)
        else:
            stiff(HEN, V(0.2, y), 0, k_in(t, tS - 0.3, 0.25), "determined")
        walk(SAFE, V(0.25, 0.45 - (t - tS) * SPD * 0.8), 180, t, "determined", run=True)
        if t < L("01_safety") + 1.0:
            cam(V(6.0, y + 7.0, 1.8), V(0.2, y + 1.0, 1.1), 26)
        else:
            side_cam(V(0.2, y), 0, right=4.0, ahead=1.4, aim_ahead=0.7, lens=24)
    elif t < trow - 0.15:                                  # launched into the stands
        a = t - tS
        stiff(HEN, V(0.2, a * SPD * 0.6 - 0.9), 0, 1.0, "smug")
        q = WD.ball_arc(V(0.3, 0.45, 0.2), SEAT + V(0, 0, 0.3), a / max(0.4, trow - 0.15 - tS), 6.0)
        SAFE.set_face("scared"); SAFE.pose(0, 0, -90, armL=(0, 150), armR=(0, 150), legL=30, legR=-30, knL=40, knR=40)
        WD.settle(); SAFE._z = 1.0; SAFE.root.location = q; tumble(SAFE.root, t, a, (0, 7, 0))
        impact(t, tS, V(0.3, -0.2, 1.4), 1.3)
        cam(V(q.x - 7.0, q.y - 9.0, max(2.0, q.z * 0.6)), q, 26, amp=0.06, t=t)
    else:                                                  # third row, sitting with his nachos
        sit_at(SAFE, SEAT, -90, "flop" if t < teat - 0.2 else "smug", armL=(30, 15), elL=40,
               armR=(lerp(40, 110, clamp((t - teat) / 0.3)) if t > teat else 40, 10), elR=120 if t > teat else 50)
        sit_at(FAN1, SEAT + V(0, 1.1, 0), -90, "shocked" if t < teat else "sad", armL=(50, 10), armR=(50, 10), elL=60, elR=60)
        WD.settle()
        NACHO.location = SEAT + V(-0.45, -0.05, 0.2)
        if t > teat:
            NACHO.location = palm(SAFE) + V(0, 0, 0.05)
        hd = head_pos(SAFE)
        if t < teat - 0.3:
            cam(V(HW + 2.5, -3.2, 2.3), SEAT + V(-0.3, 0.6, 0.6), 26)
        else:
            cam(hd + V(-2.4, -1.4, 0.15), hd + V(0, 0.45, -0.3), 28)


def door_angle(t):
    ts1, tS = W("02_door", "starts"), W("02_door", "stiff")
    th = 0.5 * t
    if t > ts1:
        th += 0.6 * (t - ts1) ** 2
    if t > tS:
        th += 30.0 * (t - tS)
    return th


def s02_door(t):
    reset(t)
    trev, tsp, tS, tthat = W("02_door", "revolving"), W("02_door", "starts"), W("02_door", "stiff"), W("02_door", "that")
    th = door_angle(t)
    DOORW.rotation_euler = (0, 0, th)
    c = V(DX, DY + 0.4)
    sa = th + math.pi / 4                                   # the suit rides the compartment between two wings
    sp = c + V(0.95 * math.cos(sa), 0.95 * math.sin(sa))
    sface = -math.degrees(sa) - 90 + 180
    if t < tS:
        walk(SUIT, sp, sface, t, "stare" if t < tsp else "scared", speed=3.0, amp=10)
    else:
        SUIT.set_face("flop"); SUIT.pose(sp.x, sp.y, sface + (t - tS) * 1700, armL=(0, 140), armR=(0, 140), legL=20, legR=-20)
    if t < trev - 0.1:                                      # postgame: walks up to the tower
        y = lerp(DY - 14.0, DY - 4.0, ease(clamp((t - L("02_door")) / (trev - L("02_door")))))
        walk(HENC, V(DX + 0.9, y), 0, t, "smug", speed=6)
        cam(V(DX + 7.0, y + 1.5, 1.6), V(DX + 0.9, y + 1.2, 1.4), 24)
    elif t < tS - 0.3:                                      # the door, and a guy riding it
        stand(HENC, V(DX + 0.9, DY - 2.2), 0, "stare" if t < tsp else "stern", armL=(10, 10), armR=(10, 10))
        if t < tsp:
            cam(V(DX - 1.6, DY - 4.2, 1.6), V(DX + 0.0, DY + 0.4, 1.3), 24)
        else:
            side_cam(V(DX + 0.9, DY - 2.2), 0, right=3.8, ahead=1.2, aim_ahead=0.9, lens=22)
    elif t < tthat:                                         # STIFF ARM
        stiff(HENC, V(DX + 0.9, DY - 1.75), 0, k_in(t, tS - 0.3, 0.25), "determined", ball=False)
        impact(t, tS, V(DX + 0.9, DY - 0.6, 1.5), 1.1)
        side_cam(V(DX + 0.9, DY - 1.75), 0, right=3.6, ahead=1.0, aim_ahead=1.0, lens=24, amp=0.06 if t > tS else 0, t=t)
    else:                                                   # still spinning since Tuesday
        walk(HENC, V(DX + 2.2 + (t - tthat) * 1.2, DY - 3.0), 100, t, "smug", speed=6)
        ko_stars(t, head_pos(SUIT))
        cam(V(DX + 0.6, DY - 5.2, 1.6), V(DX + 0.6, DY + 0.0, 1.3), 24)


def s03_checkout(t):
    reset(t)
    tself, tun, tS, tlot, texp = (W("03_checkout", "self"), W("03_checkout", "unexpected"), W("03_checkout", "stiff"),
                                  W("03_checkout", "parking"), W("03_checkout", "expected", 1))
    hp = KHOME + V(0, -1.0)
    flash = (t * 4) % 1 < 0.55 and t > tun - 0.1
    STR.set_glow(KLIGHT.data.materials[0], 9.0 if flash else 0.5)
    KTEXT.hide_render = True
    KIOSK.rotation_mode = "XYZ"
    lot = V(GX_ - 1.5, GY_ + 12.5, 0)
    if t < tS:
        KIOSK.location = (KHOME.x, KHOME.y, 0); KIOSK.rotation_euler = (0, 0, 0)
        FRONTGLASS.hide_render = False
    else:
        a = t - tS
        u = clamp(a / max(0.5, tlot - tS))
        q = WD.ball_arc(V(KHOME.x, KHOME.y, 0), lot, u, 2.5)
        KIOSK.location = q; KIOSK.rotation_euler = (u * 4 * math.pi + (math.pi / 2 if u >= 1 else 0) * 0, 0, u * 2.0)
        if u >= 1:
            KIOSK.rotation_euler = (math.pi / 2, 0, 2.0)
        FRONTGLASS.hide_render = a > 0.18
        for k, o in enumerate(SHARDS):                       # the front glass bursts outward
            b = a - 0.15
            if 0 < b < 1.6:
                ang = k * 2.4
                z = max(0.03, 1.6 + math.sin(ang) * 0.9 + 3.0 * b - 9.8 * b * b)
                o.location = (KHOME.x + math.cos(ang) * 1.2 + math.cos(ang) * 1.5 * b, GY_ + 3.0 + 5.0 * b, z)
                o.rotation_euler = (b * 8 + k, b * 5, k)
    if t < tself - 0.1:                                      # down the aisle
        y = lerp(GY_ - 9.0, hp.y, ease(clamp((t - L("03_checkout")) / (tself - 0.1 - L("03_checkout")))))
        walk(HENC, V(GX_, y), 0, t, "smug", speed=6)
        hold(BALL, HENC, "R")
        cam(V(GX_ + 2.6, y + 4.4, 1.7), V(GX_, y, 1.3), 24)
    elif t < tun - 0.1:                                      # self checkout: he bags the football
        u = clamp((t - tself) / 0.8)
        stand(HENC, hp, 0, "smug", armR=(lerp(30, 70, u), 30), elR=20, armL=(10, 10))
        BALL.location = KHOME + V(-0.75, 0, 1.0 + 0.3 * (1 - u)); BALL.rotation_euler = (0, math.pi / 2, 0)
        cam(V(GX_ + 2.2, GY_ + 2.4, 1.7), V(GX_ - 0.3, KHOME.y - 0.3, 1.2), 24)
    elif t < tS - 0.3:                                       # UNEXPECTED ITEM IN THE BAGGING AREA
        stand(HENC, hp, 0, "stare", armL=(10, 10), armR=(10, 10))
        BALL.location = KHOME + V(-0.75, 0, 1.0); BALL.rotation_euler = (0, math.pi / 2, 0)
        u = ease(clamp((t - tun) / 1.4))
        cam(V(GX_ + lerp(1.2, 0.9, u), KHOME.y - lerp(1.6, 1.25, u), 1.8), V(GX_, KHOME.y - 0.2, 1.3), 28)
    else:
        stiff(HENC, hp + V(0, 0.15), 0, k_in(t, tS - 0.3, 0.25), "determined", ball=False)
        BALL.location = KHOME + V(-0.75, 0, 1.0); BALL.rotation_euler = (0, math.pi / 2, 0)
        if t < tS + 0.15:
            BALL.location = KHOME + V(-0.75, 0, 1.0)
        else:
            BALL.location = KIOSK.location + V(-0.75, 0, 0.9)
        impact(t, tS, KHOME + V(0, -0.4, 1.2), 1.0)
        if t < tlot - 0.2:
            if t < tS + 0.35:
                side_cam(hp, 0, right=2.9, ahead=0.8, aim_ahead=0.7, lens=20, amp=0.06, t=t)
            else:
                kl = KIOSK.location
                cam(V(GX_ + 7.0, GY_ + 1.0, 2.0), V(kl.x, kl.y, max(0.8, kl.z)) * 0.7 + V(GX_, GY_ + 2.0, 1.2) * 0.3, 24, amp=0.04, t=t)
        elif t < texp - 0.2:                                 # it's in the parking lot
            cam(V(lot.x + 3.0, lot.y - 4.5, 1.6), lot + V(0, 0, 0.5), 26)
        else:                                                # it's expected now
            cam(V(lot.x + 2.2, lot.y - 1.8, 0.9), lot + V(0, 0.2, 0.4), 28)
    if t >= tS and t > tlot:
        BALL.location = (0, -3000, -500)


def s04_beach(t):
    reset(t)
    twave, tS, tocean, tdude = W("04_beach", "wave"), W("04_beach", "stiff"), W("04_beach", "ocean"), W("04_beach", "some")
    hp = V(BX_, BY_ + 5.0)
    if t < tS:
        u = ease(clamp((t - twave + 0.3) / (tS - twave + 0.3)))
        wy, ws = lerp(45.0, hp.y + 5.0, u), lerp(0.6, 2.0, u)
    else:
        a = t - tS
        u = ease(clamp(a / 1.8))
        wy, ws = lerp(hp.y + 5.0, 120.0, u), lerp(2.0, 0.6, u)
    WAVE.location = (BX_, wy, 1.2 * ws); WAVE.scale = (1, ws, ws)
    oc = max(0.0, t - tocean + 0.4)
    OCEAN.location = (BX_, BY_ + 67 + 60 * ease(clamp(oc / 2.0)), -0.02)
    if t < tS - 0.3:
        stand(HENC, hp, 0, "smug" if t < twave else "stern", armL=(10, 10), armR=(10, 10))
    else:
        stiff(HENC, hp, 0, k_in(t, tS - 0.3, 0.25), "determined" if t < tocean else "smug", ball=False)
    if t > tdude - 0.3:                                       # a surfer, surfing, on dry sand
        sp = V(BX_ + 2.5, BY_ + 14.0)
        BOARD.location = sp + V(0, 0, 0.05); BOARD.rotation_euler = (0, 0, 0.3)
        SURF.set_face("stare"); SURF.pose(sp.x, sp.y, 70, legL=25, legR=-25, knL=35, knR=35, armL=(0, 80), armR=(0, 80), crouch=0.2, lean=8)
        WD.settle(); SURF._z = 1.0; SURF.root.location.z = 0.1
    if t < twave - 0.2:
        cam(V(BX_ + 4.0, hp.y + 3.0, 1.6), hp + V(0, 0, 1.2), 26)
    elif t < tS + 0.6:                                        # low profile: Henry versus a wall of water
        cam(hp + V(7.5, 0.0, 1.0), hp + V(0, 1.8, 2.2), 20, amp=0.04 if t > tS else 0, t=t)
    elif t < tdude - 0.3:                                     # the ocean goes backwards
        cam(hp + V(3.0, -3.5, 3.2), hp + V(0, 18.0, 0.3), 24)
    else:
        cam(V(BX_ + 6.0, BY_ + 10.5, 1.4), V(BX_ + 2.5, BY_ + 14.0, 1.0), 28)


def s05_tornado(t):
    reset(t)
    tt, tcat, tcome, tlow, tS, tback = (W("05_tornado", "tornado"), W("05_tornado", "category"), W("05_tornado", "coming"),
                                        W("05_tornado", "lowers"), W("05_tornado", "stiff"), W("05_tornado", "kansas"))
    hp = V(KX - 3.0, KY + 4.0)
    CLOUD.location = (KX, KY + 60, 26)
    if t < tS:
        u = ease(clamp((t - tcome + 0.2) / (tS - tcome + 0.2)))
        tp = V(KX, KY + lerp(80.0, 8.0, u), 0)
        tornado(t, tp)
    else:
        a = t - tS
        u = ease(clamp(a / 2.2))
        tp = V(KX - 3.0 * u, KY + lerp(8.0, 160.0, u), 3.0 * u)
        tornado(t, tp, spin=-1.0, tilt=math.radians(-25 * u))
    COW.rotation_mode = "XYZ"
    if t < tcat:                                              # a cow, grazing
        COW.location = (KX + 3.0, KY + 14.0, 0); COW.rotation_euler = (0, 0, 0.4)
    elif t < tS + 1.2:                                        # category five: the cow goes up
        a = t - tcat
        ang = a * 4
        COW.location = (TORN.location.x + 3.5 * math.cos(ang), TORN.location.y + 3.5 * math.sin(ang), min(14.0, 2.0 + a * 4))
        COW.rotation_euler = (a * 5, a * 3, a * 2)
    else:                                                     # spat back out next to him, standing
        a = t - (tS + 1.2)
        q = WD.ball_arc(V(KX, KY + 30, 14), V(hp.x - 2.6, hp.y + 1.5, 0), a / 1.0, 2.0)
        COW.location = q; COW.rotation_euler = (0, 0, -0.6) if a > 1.0 else (a * 6, 0, 0)
    if t < tlow - 0.2:
        stand(HENC, hp, 0, "smug" if t < tt else "stern", armL=(10, 10), armR=(10, 10))
    elif t < tS - 0.25:                                       # lowers the shoulder
        HENC.set_face("determined")
        HENC.pose(hp.x, hp.y, 0, legL=30, legR=-25, knL=40, knR=40, crouch=0.25, lean=30, armR=(40, 30), elR=60, armL=(40, 30), elL=60, head=-10)
    elif t < tback - 0.6:
        stiff(HENC, hp, 0, k_in(t, tS - 0.25, 0.2), "determined", ball=False)
    else:                                                     # turns to us, smug, while it heads for Kansas
        stand(HENC, hp, 190, "smug", armL=(10, 10), armR=(10, 10))
    if t < tt - 0.2:
        cam(hp + V(3.2, 4.0, 1.5), hp + V(0, 0, 1.3), 26)
    elif t < tcome - 0.2:                                     # the tornado and the cow
        cam(hp + V(4.5, -2.5, 1.4), V(KX, KY + 40.0, 7.0), 24)
    elif t < tback - 0.6:                                     # profile: Henry left, tornado right
        tl = TORN.location
        cam(hp + V(3.0, -9.0, 1.8), hp + V(1.0, 8.0, 3.2 if tl.y - hp.y > 12 else 4.5), 20, amp=0.05 if t > tS else 0.02, t=t)
    else:                                                     # back to Kansas
        cam(hp + V(0.8, -5.0, 1.9), hp + V(-1.0, 10.0, 2.2), 24)


def s06_goose(t):
    reset(t)
    tf, toh, tref, tun, tS1, tS2 = (L("06_goose"), W("06_goose", "oh"), W("06_goose", "goose"), W("06_goose", "unnecessary"),
                                    W("06_goose", "stiff-arms", 0), W("06_goose", "stiff-arms", 1))
    hp = V(0.0, 10.0)
    RX0 = V(-6.0, 14.0)
    gp_home = hp + V(0.0, 2.0)
    # the flag
    fu = clamp((t - (tf - 0.6)) / 0.8)
    FLAG.location = WD.ball_arc(V(-8.0, 13.0, 1.4), hp + V(0.6, 0.9, 0.03), fu, 2.0) if fu < 1 else hp + V(0.6, 0.9, 0.03)
    FLAG.rotation_euler = (fu * 12, fu * 8, 0)
    # the goose ref: waddles over, plants itself, honks the call
    wu = ease(clamp((t - tref + 0.6) / 1.6))
    gp = RX0.lerp(gp_home, wu)
    if t > tS1:                                               # Henry's stiff arm shoves it back
        gp = gp_home + V(0, 1.3 * ease(clamp((t - tS1) / 0.25)))
    gface = math.degrees(math.atan2(hp.x - gp.x, hp.y - gp.y))
    honk = (tun - 0.1 < t < tun + 1.6) or (t > tS2 + 0.6 and (t * 3) % 1 < 0.5)
    if t > tref - 1.0:
        ref_goose(t, gp, gface, honk=honk, speed=0.5 if 0 < wu < 1 else 0.2)
    if t > tS2 - 0.15:                                        # and the goose stiff-arms him back
        gwing(gp, gface, k_in(t, tS2 - 0.15, 0.15))
    # Henry
    if t < tS1 - 0.3:
        stand(HEN, hp, 0 if t < tref else 300, "shocked" if t > toh - 0.1 else "smug", armL=(55, -15), elL=110, armR=(15, 10), elR=20)
        hold(BALL, HEN, "L", off=(0, 0.02, -0.05), rot=(math.pi / 2, 0, 0))
        hface = 0
    elif t < tS2:
        stiff(HEN, hp, 0, k_in(t, tS1 - 0.3, 0.25), "determined")
    else:
        a = t - tS2
        u = ease(clamp(a / 0.6))
        p = hp + V(0, -2.6 * u)
        if a < 0.35:
            HEN.set_face("shocked"); HEN.pose(p.x, p.y, 0, armL=(0, 150), armR=(0, 150), legL=20, legR=-20, lean=-20)
            WD.settle(); HEN._z = 1.0; HEN.root.location.z = 1.2 * math.sin(clamp(a / 0.6) * math.pi)
        else:
            back_fall(HEN, p, 88 * clamp((a - 0.2) / 0.4), 0, "flop", arms=(150, 30))
            BALL.location = p + V(0.8, -0.8, 0.15); BALL.rotation_euler = (0, math.pi / 2, 0.4)
            if a > 0.7:
                ko_stars(t, head_pos(HEN))
        impact(t, tS2, gp + V(0, -0.6, 0.9), 0.9)
    impact(t, tS1, hp + V(0, 1.4, 0.9), 0.9)
    # cameras
    if t < toh - 0.1:                                         # flag on the play
        cam(V(hp.x + 3.0, hp.y + 4.0, 1.5), hp + V(0, 0.5, 0.8), 26)
    elif t < tref - 0.3:                                      # oh no.
        hd = head_pos(HEN)
        cam(hd + V(0.5, 1.9, 0.0), hd + V(0, 0, -0.05), 32)
    elif t < tun - 0.2:                                       # it's the goose ref
        u = ease(clamp((t - tref + 0.3) / 1.6))
        cam(gp + V(lerp(1.6, 1.2, u), lerp(2.6, 1.8, u), 0.8), gp + V(0, 0, 0.8), 30)
    elif t < tS1 - 0.4:                                       # unnecessary roughness... on weather
        cam(V(hp.x + 4.0, hp.y + 1.0, 1.6), hp + V(0, 1.0, 1.0), 26)
    elif t < tS2 + 0.6:
        cam(V(hp.x + 6.0, hp.y + 1.6, 1.5), hp + V(0, 1.6, 1.0), 24, amp=0.05 if t > tS1 else 0, t=t)
    else:
        cam(V(hp.x + 11.0, hp.y + 0.6, 2.4), hp + V(0, 0.9, 0.7), 20)


SHOTS = [
    ("s00_hook", 0.0, L("01_safety") - 0.12, s00_hook, False),
    ("s01_safety", L("01_safety") - 0.12, L("02_door") - 0.12, s01_safety, False),
    ("s02_door", L("02_door") - 0.12, L("03_checkout") - 0.12, s02_door, False),
    ("s03_checkout", L("03_checkout") - 0.12, L("04_beach") - 0.12, s03_checkout, False),
    ("s04_beach", L("04_beach") - 0.12, L("05_tornado") - 0.12, s04_beach, False),
    ("s05_tornado", L("05_tornado") - 0.12, L("06_goose") - 0.12, s05_tornado, False),
    ("s06_goose", L("06_goose") - 0.12, DUR, s06_goose, False),
]
if __name__ == "__main__":
    run(SHOTS, DUR)
