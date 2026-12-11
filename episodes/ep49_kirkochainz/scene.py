"""Ep49: What if Kirko Chainz could only say one thing?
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
_R = _rnd.Random(49)
VPU, VGD = (0.31, 0.15, 0.5), (1.0, 0.78, 0.18)                  # Vikings purple, gold
OGR, OGD = (0.1, 0.27, 0.18), (1.0, 0.72, 0.1)                   # Green Bay-ish green, gold
OPP1, OPP2 = (0.15, 0.2, 0.3), (0.9, 0.9, 0.92)
GRN, GLD, WHT_, RED_ = (0.09, 0.3, 0.2), (0.98, 0.74, 0.12), (0.97, 0.97, 0.97), (0.78, 0.08, 0.1)
BLK = (0.07, 0.07, 0.08)
_before = set(bpy.data.objects)
build_field(endzone=VPU, crowd_cols=[VPU, VGD, WHT_, VPU, (0.2, 0.2, 0.22), VGD])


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


random.seed(49)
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
ENDY = GL + EZ


def BG(name, h, kit, look, faces=FACES):
    g = Goof(name, h, kit, look, faces=faces)
    blockify(g, kit, look)
    return g


def VK(n):
    return dict(football=True, helmet=VPU, helmet_stripe=VGD, jersey=VPU, trim=VGD, shorts=WHT_, socks=VPU, shoes=BLK, sleeves=True, number=n)


BLKC = (0.08, 0.08, 0.1)
KIRK = BG("kirk", 1.9, VK(8), dict(skin=SKINS[1], build=1.15, hair=(0.4, 0.27, 0.15), hair_style="short"), FACES)            # game day
KIRKC = BG("kirkc", 1.9, dict(jersey=VPU, trim=VGD, pants=(0.22, 0.28, 0.45), shoes=WHT_, sleeves=True, number=8),
           dict(skin=SKINS[1], build=1.15, hair=(0.4, 0.27, 0.15), hair_style="short"), FACES)                           # street clothes
COPG = BG("cop", 1.85, dict(jersey=(0.12, 0.17, 0.4), trim=(0.95, 0.8, 0.2), pants=(0.12, 0.17, 0.4), shoes=BLK, sleeves=True),
          dict(skin=SKINS[2], build=1.4, hair=(0.1, 0.08, 0.06), hair_style="short", glasses=True), ("stern", "shocked", "smug", "scared"))
DENT = BG("dentist", 1.75, dict(jersey=(0.97, 0.97, 0.98), trim=(0.6, 0.85, 0.95), pants=(0.6, 0.85, 0.95), shoes=WHT_, sleeves=True),
          dict(skin=SKINS[4], build=1.0, hair=(0.6, 0.6, 0.62), hair_style="short", glasses=True), ("smug", "shocked", "scared", "stern"))
GARY = BG("gary", 1.75, dict(jersey=BLKC, trim=(0.9, 0.9, 0.9), pants=BLKC, shoes=BLK, sleeves=True),
          dict(skin=SKINS[1], build=1.3, hair=(0.85, 0.85, 0.87), hair_style="short", glasses=True), ("flop", "hyped", "smug", "shocked"))
MOURN = [BG(f"mourn{k}", 1.75, dict(jersey=BLKC, trim=BLKC, pants=BLKC, shoes=BLK, sleeves=True),
            dict(skin=SKINS[(0, 4, 2, 5)[k]], build=(1.2, 1.0, 1.4, 1.1)[k], hair=((0.1, 0.08, 0.06), (0.5, 0.35, 0.2), (0.2, 0.15, 0.1), (0.7, 0.7, 0.72))[k],
                 hair_style="short"), ("sad", "shocked", "scared", "stare")) for k in range(4)]
PASTOR = BG("pastor", 1.8, dict(jersey=BLKC, trim=(0.97, 0.97, 0.97), pants=BLKC, shoes=BLK, sleeves=True),
            dict(skin=SKINS[3], build=1.2, hair=(0.75, 0.75, 0.77), hair_style="short", glasses=True), ("sad", "shocked", "scared", "stare"))
COACH = BG("coach", 1.8, dict(jersey=VPU, trim=VGD, pants=(0.7, 0.62, 0.45), shoes=BLK, sleeves=True),
           dict(skin=SKINS[1], build=1.1, hair=(0.3, 0.22, 0.15), hair_style="short", glasses=True), ("stern", "shocked", "hyped", "determined"))
TEAM = [BG(f"vk{k}", 1.95, VK(n), dict(skin=SKINS[(0, 2)[k]], build=1.6), ("determined", "shocked", "hyped", "stare")) for k, n in enumerate((14, 55))]
PEOPLE = [KIRK, KIRKC, COPG, DENT, GARY, PASTOR, COACH] + MOURN + TEAM
WD.settle()

# ---- Kirko Chainz: the chains
_gold = M("chaingold", (1.0, 0.8, 0.2), gloss=True)


def chains(g):
    """three gold chains looped round the neck, the fronts hanging down onto the chest, plus a medallion"""
    g.pose(0, 0, 0); WD.settle()
    nk = head_of(g) + V(0, 0, -0.52)
    for k, (r, tilt) in enumerate(((0.15, 62), (0.18, 68), (0.21, 72))):
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.022, major_segments=24, minor_segments=6)
        c_ = bpy.context.active_object; c_.name = f"{g.root.name}_chain{k}"; c_.data.materials.append(_gold)
        c_.location = nk + V(0, 0.05 + 0.02 * k, -0.03 * k); c_.rotation_euler = (math.radians(tilt), 0, 0)
        WD.settle(); mw = c_.matrix_world.copy(); c_.parent = g.torso; c_.matrix_parent_inverse = g.torso.matrix_world.inverted(); c_.matrix_world = mw
    md = cyl(0.06, 0.02, (0, 0, 0), _gold, None, 12); md.location = nk + V(0, 0.19, -0.26); md.rotation_euler = (math.pi / 2, 0, 0)
    WD.settle(); mw = md.matrix_world.copy(); md.parent = g.torso; md.matrix_parent_inverse = g.torso.matrix_world.inverted(); md.matrix_world = mw


chains(KIRK); chains(KIRKC)

# ---- the goose (ref stripes, catches the game winner)
TPL = goose_template(); REFT = goose_template("refgoose_tpl", ref=True)
GOOSE = hero_goose(REFT, "goose")
for _o in (TPL, REFT):
    _o.location = (0, -3000, -500)
_bk = M("refstripe", (0.04, 0.04, 0.05))
for k in range(9):
    y_ = -0.36 + k * 0.09
    f = max(0.0, 1 - (y_ / 0.44) ** 2) ** 0.5
    if f <= 0.05:
        continue
    d = cyl(1.0, 0.045, (0, y_, 0.58), _bk, GOOSE, 16); d.rotation_euler = (math.pi / 2, 0, 0); d.scale = (0.262 * f + 0.006, 0.242 * f + 0.006, 1.0)
GOOSE.location = (0, -3000, -500)

# ================================================================ props
BALL = make_football(); BALL.location = (0, -3000, -500)
TASER = cube((0.08, 0.18, 0.1), (0, -3000, -500), M("taser", (0.98, 0.85, 0.1)))
ZAP = [cube((0.03, 0.03, 0.22), (0, -3000, -500), STR.glow("zap", (0.6, 0.9, 1.0), 5.0)) for _ in range(10)]
MIRROR = empty("dmirror")
cyl(0.008, 0.18, (0, 0, 0.09), STEEL, MIRROR, 6); cyl(0.03, 0.006, (0, 0, 0.19), STEEL, MIRROR, 10)
MIRROR.location = (0, -3000, -500)
PROPS = [BALL, TASER, POW, *SMOKE, *STARS, *ZAP]
BASESC = {o.name: tuple(o.scale) for o in PROPS}

# ================================================================ sets
# --- the road at x=500 (Kirk pulled over on the shoulder)
HX, HY = 500.0, 0.0
RB_ = STR.Batch("road")
RB_.box((60, 300, 0.2), (HX, HY + 100, -0.12), M("roadgrass", (0.35, 0.55, 0.3)))
RB_.box((9, 300, 0.1), (HX, HY + 100, -0.02), M("asphalt2", (0.22, 0.22, 0.24)))
for j in range(0, 75):
    RB_.box((0.15, 2.0, 0.01), (HX, HY - 40 + j * 4.0, 0.035), M("laneline2", (0.98, 0.85, 0.2)))
for k in range(40):
    x_ = HX + _R.choice((-1, 1)) * _R.uniform(7, 18); y_ = HY + _R.uniform(-30, 120)
    RB_.cyl(0.15, 1.2, (x_, y_, 0.6), M("trunk", (0.45, 0.3, 0.18)), seg=6)
    RB_.ico(_R.uniform(0.9, 1.5), (x_, y_, 1.9), M("leaf", (0.25, 0.6, 0.25)))
ROAD = RB_.done()
KCAR = STR.Car("kcar", "sedan", color=(0.85, 0.12, 0.1), roof=False)           # Kirk's red convertible
_kw = STR.wheel(KCAR)
for _o in [_kw] + list(_kw.children_recursive):                       # swap the default wheel for a clean one
    _o.hide_render = True
_sx, _sy, _sz = KCAR.seat
_wm, _hm = M("swheel", (0.08, 0.08, 0.09)), M("swhub", (0.55, 0.56, 0.6))
KWHEEL = empty("kwheel"); KWHEEL.parent = KCAR.root
KWHEEL.location = (_sx, _sy + 0.5, _sz + 0.62); KWHEEL.rotation_euler = (math.radians(60), 0, 0)
bpy.ops.mesh.primitive_torus_add(major_radius=0.18, minor_radius=0.022, major_segments=28, minor_segments=8)
_ring = bpy.context.active_object; _ring.name = "kwheel_ring"; _ring.data.materials.append(_wm); _ring.parent = KWHEEL
cyl(0.045, 0.04, (0, 0, 0), _hm, KWHEEL, 12)
for _a in (90, 210, 330):
    _sp = cube((0.18, 0.028, 0.016), (0.09 * math.cos(math.radians(_a)), 0.09 * math.sin(math.radians(_a)), 0), _wm, KWHEEL)
    _sp.rotation_euler = (0, 0, math.radians(_a))
cyl(0.024, 0.45, (0, 0, -0.22), _wm, KWHEEL, 8)
COPCAR = STR.Car("copcar", "sedan", color=(0.08, 0.08, 0.1))
for sx in (-1, 1):
    cube((0.06, 1.6, 0.35), (sx * COPCAR.W * 0.505, 0.0, 0.62), M("copwhite", (0.97, 0.97, 0.97)), COPCAR.root)
LBR = cube((0.5, 0.25, 0.14), (-0.27, -0.15, 1.6), STR.glow("lbr", (1.0, 0.05, 0.05), 4.0), COPCAR.root)
LBB = cube((0.5, 0.25, 0.14), (0.27, -0.15, 1.6), STR.glow("lbb", (0.1, 0.3, 1.0), 4.0), COPCAR.root)
CARS = [KCAR, COPCAR]
KPOS = V(HX + 3.0, HY + 20.0)                                                    # parked on the shoulder

# --- the dentist at x=300 (diorama, camera from -y)
DX_, DY_ = 300.0, 0.0
DB_ = STR.Batch("dentist")
DB_.box((7, 6, 0.1), (DX_, DY_ + 1.0, -0.05), M("dfloor", (0.85, 0.88, 0.9)))
DB_.box((7, 0.2, 3.4), (DX_, DY_ + 4.0, 1.7), M("dwall", (0.72, 0.88, 0.9)))
DB_.box((0.2, 6, 3.4), (DX_ - 3.5, DY_ + 1.0, 1.7), M("dwall", (0.72, 0.88, 0.9)))
DB_.box((1.4, 0.06, 1.0), (DX_ + 1.2, DY_ + 3.88, 2.0), M("toothposter", (0.98, 0.98, 1.0)))
DB_.box((0.6, 0.5, 0.45), (DX_, DY_ + 1.5, 0.22), M("dchairbase", (0.55, 0.56, 0.6)))           # chair: base, seat, reclined back, legs rest
DB_.box((0.7, 0.8, 0.15), (DX_, DY_ + 1.5, 0.52), M("dchair", (0.25, 0.7, 0.75)))
DB_.box((0.7, 0.9, 0.15), (DX_ - 0.62, DY_ + 1.5, 0.82), M("dchair", (0.25, 0.7, 0.75)))
DB_.box((0.8, 0.7, 0.12), (DX_ + 0.7, DY_ + 1.5, 0.4), M("dchair", (0.25, 0.7, 0.75)))
DB_.cyl(0.04, 2.2, (DX_ - 0.4, DY_ + 2.4, 1.1), M("lampar", (0.85, 0.86, 0.9)), seg=8)
DB_.box((0.05, 0.9, 0.05), (DX_ - 0.4, DY_ + 1.95, 2.2), M("lampar", (0.85, 0.86, 0.9)))
DB_.box((0.35, 0.25, 0.12), (DX_ - 0.4, DY_ + 1.5, 2.15), M("lamph", (0.95, 0.95, 0.97)))
DB_.box((0.6, 0.45, 0.9), (DX_ + 2.2, DY_ + 2.8, 0.45), M("dcab", (0.95, 0.95, 0.96)))
DENTIST = DB_.done()
_tp = sign_text("FLOSS!", 0.3, (0.2, 0.6, 0.85), (DX_ + 1.2, DY_ + 3.84, 2.0))
DSEAT = V(DX_ - 0.05, DY_ + 1.5, 0.7)

# --- the funeral at x=700 (camera from -y; the casket at the front, +y)
FX, FY = 700.0, 0.0
FB_ = STR.Batch("chapel")
FB_.box((10, 12, 0.1), (FX, FY, -0.05), M("cfloor", (0.45, 0.25, 0.2)))
FB_.box((10, 0.2, 5.0), (FX, FY + 5.5, 2.5), M("cwall", (0.88, 0.84, 0.76)))
for k, col in enumerate([(0.85, 0.2, 0.25), (0.25, 0.45, 0.9), (0.95, 0.8, 0.2)]):
    FB_.box((0.9, 0.06, 2.0), (FX - 1.4 + k * 1.4, FY + 5.38, 3.0), STR.glow("stained" + str(k), col, 1.4))
FB_.box((2.4, 0.9, 0.7), (FX, FY + 3.6, 0.35), M("casketstand", (0.35, 0.2, 0.12)))
FB_.box((2.2, 0.8, 0.5), (FX, FY + 3.6, 0.95), M("casket", (0.55, 0.32, 0.18)))
FB_.box((2.2, 0.8, 0.04), (FX, FY + 3.6, 1.21), M("casketlin", (0.95, 0.92, 0.85)))
FB_.box((1.1, 0.06, 0.5), (FX + 0.55, FY + 4.0, 1.42), M("casket", (0.55, 0.32, 0.18)))      # half lid up at the back
for k in range(2):
    FB_.cyl(0.04, 1.2, (FX + (-1.8, 1.8)[k], FY + 3.8, 0.6), M("fstand", (0.3, 0.3, 0.32)), seg=6)
    for j in range(6):
        FB_.ico(0.14, (FX + (-1.8, 1.8)[k] + 0.18 * math.cos(j), FY + 3.8 + 0.1 * math.sin(j), 1.25 + 0.05 * j), M("flower" + str(j % 3), [(0.98, 0.98, 1.0), (0.95, 0.4, 0.55), (0.98, 0.85, 0.2)][j % 3]))
FB_.box((0.6, 0.45, 1.1), (FX + 2.6, FY + 2.6, 0.55), M("podium", (0.4, 0.24, 0.15)))
for r in range(3):                                                    # pews
    for sx in (-1, 1):
        FB_.box((3.2, 0.45, 0.45), (FX + sx * 2.0, FY + 1.0 - r * 1.3, 0.225), M("pew", (0.4, 0.24, 0.15)))
        FB_.box((3.2, 0.1, 0.55), (FX + sx * 2.0, FY + 0.78 - r * 1.3, 0.72), M("pew", (0.4, 0.24, 0.15)))
for sx in (-1, 1):
    FB_.box((0.2, 12, 5.0), (FX + sx * 5.0, FY, 2.5), M("cwall", (0.88, 0.84, 0.76)))
FB_.box((10, 0.2, 5.0), (FX, FY - 6.0, 2.5), M("cwall", (0.88, 0.84, 0.76)))
FB_.box((10.4, 12.4, 0.2), (FX, FY, 5.0), M("cceiling", (0.8, 0.76, 0.68)))
for sx in (-1, 1):                                                    # side windows so the walls aren't blank
    for k in range(3):
        FB_.box((0.06, 0.9, 1.8), (FX + sx * 4.88, FY - 3.0 + k * 3.0, 2.8), STR.glow("sidewin" + str(k), [(0.85, 0.2, 0.25), (0.25, 0.45, 0.9), (0.95, 0.8, 0.2)][k], 1.2))
CHAPEL = FB_.done()
_ft = sign_text("UNCLE GARY 1951-2026", 0.2, (0.95, 0.9, 0.7), (FX, FY + 5.36, 4.4))
PEWSEATS = [V(FX + x, FY + 1.05 - r * 1.3, 0.55) for r, x in ((0, -2.8), (0, -1.6), (0, 1.4), (0, 2.6), (1, -2.2), (1, 1.9))]


# ================================================================ helpers
def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    park(*PROPS, GOOSE, MIRROR)
    for o in PROPS:
        o.scale = BASESC[o.name]; o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0)
    for c in CARS:
        c.root.location = (0, -3000, -500)


def fwd(face):
    return V(math.sin(math.radians(face)), math.cos(math.radians(face)), 0)


def face_to(a, b):
    return math.degrees(math.atan2(b.x - a.x, b.y - a.y))


def head_pos(g):
    return head_of(g)


def palm(g, side="R"):
    WD.settle(); return g.limbs[side]["hand"].matrix_world.translation.copy()


_REACH = {}


def reach(g, side, target, key, dab=0.0):
    """aim one arm so its hand lands on `target`: a coarse-to-fine search over shoulder (x, y, z) and elbow angles,
    solved once per (pose, target) and cached; `dab` wiggles it a few degrees around the solution"""
    sh, el = g.limbs[side]["sh"], g.limbs[side]["el"]

    def setp(f, sd, z, e):
        sh.rotation_euler = (math.radians(f), math.radians(sd), math.radians(z)); el.rotation_euler = (math.radians(e), 0, 0)

    if key not in _REACH:
        def ev(p):
            setp(*p); WD.settle()
            return (g.limbs[side]["hand"].matrix_world.translation - target).length
        best = min((ev(p), p) for p in ((f, 0, z, e) for f in range(-20, 181, 20) for z in range(-80, 81, 20) for e in range(0, 151, 25)))
        for step in (10, 4, 2):
            p0 = best[1]
            cands = [(p0[0] + a * step, p0[1] + b * step, p0[2] + c * step, max(0, p0[3] + d * step))
                     for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) for d in (-1, 0, 1)]
            best = min([best] + [(ev(p), p) for p in cands])
        _REACH[key] = best[1]
        if os.environ.get("DBG"):
            print("DBGREACH", key, round(best[0], 3), best[1])
    f, sd, z, e = _REACH[key]
    setp(f + 4 * dab, sd, z + 2 * dab, e + 6 * dab); WD.settle()




def flex(g, face, key, t, t0):
    """both fists up beside the head, elbows out: aimed with the reach solver so it's a real flex, not a T-pose"""
    WD.settle()
    hd = head_pos(g)
    f = fwd(face); r = V(f.y, -f.x, 0)
    a = ease(clamp((t - t0) / 0.15))
    for side, sg in (("R", 1), ("L", -1)):
        tgt = hd + r * (0.34 * sg) + f * 0.12 + V(0, 0, -0.02)
        reach(g, side, tgt, (key, side))
        if a < 1:                                               # swing up into it
            sh = g.limbs[side]["sh"]; el = g.limbs[side]["el"]
            sh.rotation_euler = tuple(v * a for v in sh.rotation_euler); el.rotation_euler = tuple(v * a for v in el.rotation_euler)
    WD.settle()


def shout(g, p, face, t, t0):
    """YOU LIKE THAT: both fists up and flexed, chest out, a little bounce"""
    a = clamp((t - t0) / 0.15)
    b = 0.06 * math.sin((t - t0) * 18) * max(0.0, 1 - (t - t0) / 1.2)
    g.pose(p.x, p.y, face, lean=-10 * a, head=-8 * a, legL=-6, legR=6)
    g.set_face("hyped")
    flex(g, face, (g.root.name, "stand", round(face)), t, t0)
    WD.settle(); g.root.location.z += max(0.0, b)


def shout_cam(g, t, t0, back=1.6, side=0.5, lens=26):
    """punch in on the face as he yells it"""
    hd = head_pos(g)
    u = ease(clamp((t - t0) / 0.35))
    f = fwd(math.degrees(-g.root.rotation_euler.z))
    cam(hd + f * lerp(back + 1.2, back, u) + V(side, 0, -0.1), hd + V(0, 0, -0.25), lens, amp=0.05 * max(0.0, 1 - (t - t0) / 0.8), t=t)


def zap(t, a, b):
    for k, o in enumerate(ZAP):
        u = (k + 0.5) / len(ZAP)
        o.location = a.lerp(b, u) + V(0.12 * math.sin(t * 60 + k * 2.3), 0.12 * math.cos(t * 47 + k), 0.1 * math.sin(t * 53 + k * 3))
        o.rotation_euler = (t * 30 + k, t * 20, k)


def kline(lid):
    return L(lid), L(lid) + 0.2
def seat_side(person, car, side=1, ex=None, **kw):
    """sit in the driver (side=-1, the car's own seat) or the passenger seat (side=+1)"""
    sx, sy, sz = car.seat
    rz = car.root.rotation_euler.z
    p = Vector(car.root.location) + Matrix.Rotation(rz, 3, "Z") @ Vector((abs(sx) * side, sy, sz))
    face = -math.degrees(rz)
    if ex:
        person.set_face(ex)
    a = dict(armL=(70, 10), armR=(70, 10), elL=40, elR=40, lean=0.0); a.update(kw)
    person.pose(p.x, p.y, face, z=p.z + 0.12 - person.base_h, legL=-85, legR=-85, knL=80, knR=80, **a)
    fit_in_car(person, car)



def fit_in_car(g, car):
    """keep a seated person inside the car: feet never below the floor; under a roof, curl them (lean back, knees up)
    rather than sinking them through the floor"""
    WD.settle()
    _, W_, BH_, (CL_, CH_, CO_), WR_, RIDE_ = STR.CAR_KINDS[car.kind]
    floor = car.root.location.z + RIDE_ + 0.06
    pts = [(o.matrix_world @ Vector(c)).z for o in g.root.children_recursive if o.type == "MESH" and not o.hide_render for c in o.bound_box]
    if min(pts) < floor:
        g.root.location.z += floor - min(pts)
        WD.settle()
    if car.has_roof if hasattr(car, "has_roof") else car.kind in ("truck",):
        roof = car.root.location.z + RIDE_ + BH_ + CH_ - 0.07
        pts = [(o.matrix_world @ Vector(c)).z for o in g.root.children_recursive if o.type == "MESH" and not o.hide_render for c in o.bound_box]
        if max(pts) > roof - 0.03 and os.environ.get("DBG"):
            print("DBGROOF", g.root.name, car.kind, round(max(pts) - roof, 3))



def on_back(g, top_z):
    """flip a face-down lie() onto its back (about the body's long axis, world x) and rest it on a surface at top_z"""
    WD.settle()
    c = g.root.matrix_world.translation.copy()
    g.root.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(math.pi, 4, "X") @ Matrix.Translation(-c) @ g.root.matrix_world
    WD.settle()
    lo = min((o.matrix_world @ Vector(cc)).z for o in g.root.children_recursive if o.type == "MESH" and not o.hide_render for cc in o.bound_box)
    g.root.location.z += top_z - lo
    WD.settle()


def head_box(g):
    WD.settle()
    ps = [(o.matrix_world @ Vector(c)) for o in [g.head] + list(g.head.children_recursive) if o.type == "MESH" and not o.hide_render for c in o.bound_box]
    return ps


def in_bed(g, ex):
    lie(g, BRX - 0.55, BRY + 2.2, 270, ex, arms=(10, 20))
    on_back(g, 0.63)
    back_of_head = min(q.x for q in head_box(g))                  # the real head mesh, not a standing-height guess
    g.root.location.x += (BRX - 1.9) - back_of_head                # crown on the pillow, a clear gap to the headboard (x=-1.99)
    WD.settle()


def one_eye(g, base="flop", open_="shocked", side=1):
    """closed face, except the eye on `side` (+1 = his left on screen) pops open"""
    g.set_face(base)
    for o in g.faces[base]:
        if "_eye" in o.name and o.location.x * side > 0:
            o.hide_render = True
    for o in g.faces[open_]:
        if "_eye" in o.name and o.location.x * side > 0:
            o.hide_render = False



def _limb(parent, a, b, r, mat):
    """a cylinder from a to b (parent-local)"""
    d = b - a
    o = cyl(r, d.length, (0, 0, 0), mat, parent, 8)
    o.location = (a + b) / 2
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return o




# ================================================================ shots
def s00_hook(t):
    reset(t)
    P = V(0, -6.0)
    KIRK.set_face("smug")
    KIRK.pose(P.x, P.y, 180, armL=(20, 10), armR=(150, -10), elR=10)    # pointing at the crowd
    u = ease(clamp(t / 3.0))
    hd = head_pos(KIRK)
    cam(hd + V(lerp(3.5, 1.2, u), lerp(-6.0, -3.0, u), lerp(1.2, -0.1, u)), hd + V(0, 0, -0.35), 26)


def s01_k1(t):
    reset(t)
    P = V(0, -6.0)
    shout(KIRK, P, 180, t, L("01_k1"))
    shout_cam(KIRK, t, L("01_k1"))


def road_scene(t, kirk_shout_t=None, taser_t=None):
    KCAR.drive(KPOS.x, KPOS.y, 0, dist=0)
    COPCAR.drive(KPOS.x, KPOS.y - 7.0, 0, dist=0)
    flash = (t * 4) % 1 < 0.5
    STR.set_glow(LBR.data.materials[0], 6.0 if flash else 0.3); STR.set_glow(LBB.data.materials[0], 0.3 if flash else 6.0)
    WD.settle()
    sp = KCAR.world_seat()
    cp = V(sp.x - 1.15, sp.y + 0.1)                                 # the cop at the driver's door, leaning in
    return sp, cp


def s02_cop(t):
    reset(t)
    tleans, tsir = W("02_cop", "leans"), W("02_cop", "sir")
    sp, cp = road_scene(t)
    seat_side(KIRKC, KCAR, -1, "smug", armL=(70, 10), armR=(70, 10))
    WD.settle()
    for side, sg in (("L", -1), ("R", 1)):
        a_ = math.radians(55)
        reach(KIRKC, side, KWHEEL.matrix_world @ Vector((sg * 0.18 * math.sin(a_), 0.18 * math.cos(a_), 0.0)), ("kwheel", side))
    if t < tleans - 0.3:                                   # pulled over: the cruiser behind him, lights going
        u = clamp((t - L("02_cop") + 0.12) / 1.2)
        COPG.root.location = (0, -3000, -500)
        cam(V(KPOS.x - 5.5, KPOS.y + 6.0, 2.4), V(KPOS.x, KPOS.y - 3.0, 0.9), 22)
        return
    COPG.set_face("stern")
    COPG.pose(cp.x, cp.y, 90, lean=22, armL=(20, 10), armR=(60, 20), elR=60)
    if t < tsir - 0.2:
        cam(V(sp.x + 2.4, sp.y + 2.4, 1.9), V(sp.x - 0.7, sp.y, 1.2), 26)
    else:                                                   # "sir, do you know how fast you were going": cop and Kirk, from the hood
        cam(V(sp.x + 1.9, sp.y + 1.7, 1.6), V(sp.x - 0.8, sp.y, 1.3), 26)       # from the passenger side: the cop's face, Kirk in profile


def s03_k2(t):
    reset(t)
    sp, cp = road_scene(t)
    t0 = L("03_k2")
    seat_side(KIRKC, KCAR, -1, "hyped", armL=(lerp(70, 160, clamp((t - t0) / 0.15)), 30), armR=(lerp(70, 160, clamp((t - t0) / 0.15)), -30), elL=40, elR=40)
    COPG.set_face("shocked"); COPG.pose(cp.x, cp.y, 90, lean=-10, armL=(40, 30), armR=(40, -30), elL=60, elR=60)
    hd = head_pos(KIRKC)
    u = ease(clamp((t - t0) / 0.3))
    cam(hd + V(lerp(2.4, 1.6, u), lerp(2.0, 1.3, u), 0.15), hd + V(0, 0, -0.25), 26, amp=0.05, t=t)


def s04_dentist(t):
    reset(t)
    ttase, tnext, thurt = W("04_dentist", "tased"), W("04_dentist", "next"), W("04_dentist", "hurt")
    if t < tnext - 0.2:                                     # tased, through the open top, every chain rattling
        sp, cp = road_scene(t)
        seat_side(KIRKC, KCAR, -1, "shocked", armL=(150 + 20 * math.sin(t * 50), 40), armR=(150 + 20 * math.sin(t * 47), -40), elL=20, elR=20)
        WD.settle(); KIRKC.root.rotation_euler.z += 0.06 * math.sin(t * 60); KIRKC.root.location.z += 0.03 * math.sin(t * 70)
        COPG.set_face("smug"); COPG.pose(cp.x, cp.y, 90, lean=5, armR=(85, 0), elR=0, armL=(20, 10))
        WD.settle()
        TASER.location = palm(COPG, "R") + V(0.08, 0, 0)
        if t > ttase - 0.1:
            zap(t, palm(COPG, "R") + V(0.15, 0, 0), head_pos(KIRKC) + V(0, 0, -0.35))
        cam(V(sp.x + 2.1, sp.y + 1.9, 1.7), V(sp.x - 0.7, sp.y, 1.2), 24, amp=0.04, t=t)
        return
    # the dentist: Kirk flat on his back in the chair, head at the chair's back (-x), the dentist over him with the mirror
    lie(KIRKC, DX_ + 0.1, DSEAT.y, 270, "shocked", arms=(10, 20))
    on_back(KIRKC, 0.6)
    b_ = min(q.x for q in head_box(KIRKC)); KIRKC.root.location.x += (DX_ - 0.95) - b_; WD.settle()
    hd = head_pos(KIRKC)
    hb = head_box(KIRKC); hc = sum(hb, Vector()) / len(hb)
    dp = V(hc.x + 0.15, hc.y + 0.75)
    DENT.set_face("smug"); DENT.pose(dp.x, dp.y, 180, lean=30, armR=(80, -10), elR=30, armL=(40, 10))
    WD.settle()
    reach(DENT, "R", hc + V(0.05, 0.0, 0.22), ("dent", "R"))
    MIRROR.location = palm(DENT, "R"); MIRROR.rotation_euler = (math.radians(150), 0, 0)
    if t < thurt - 0.3:
        cam(V(DX_ + 1.2, DY_ - 1.8, 2.1), V(DX_ - 0.4, DY_ + 1.6, 0.8), 24)
    else:                                                    # "Kirk, does this hurt?"
        cam(hc + V(0.9, -1.4, 0.9), hc + V(0, 0.3, 0.2), 28)


def s05_k3(t):
    reset(t)
    t0 = L("05_k3")
    a = clamp((t - t0) / 0.15)
    KIRKC.set_face("hyped")
    KIRKC.pose(DSEAT.x, DSEAT.y, 90, legL=-80, legR=-80, knL=10, knR=10, lean=lerp(-55, -5, a))
    seat_hips(KIRKC, DSEAT)
    flex(KIRKC, 90, ("dentchair",), t, t0)
    u = clamp((t - t0 - 0.1) / 0.6)                          # the dentist gets blown into the cabinet
    dp = V(DX_ - 0.7, DY_ + 2.25).lerp(V(DX_ + 1.9, DY_ + 2.3), ease(u))
    if u < 1:
        DENT.set_face("shocked"); DENT.pose(dp.x, dp.y, 10 + 200 * u, lean=-30, armL=(150, 40), armR=(150, -40))
        WD.settle(); DENT.root.location.z += 0.8 * math.sin(u * math.pi)
    else:
        lie(DENT, DX_ + 1.7, DY_ + 2.0, 30, "flop", arms=(160, 30)); ko_stars(t, head_pos(DENT))
    impact(t, t0 + 0.7, V(DX_ + 2.0, DY_ + 2.5, 0.8), 1.1)
    hd = head_pos(KIRKC)
    cam(V(DX_ + 2.3, DY_ - 2.2, 1.7), hd + V(0.8, 0.2, -0.5), 24, amp=0.05, t=t)


def look_round(g, target, seat_face=0.0, share=0.45):
    """stay seated facing forward; twist the upper body and neck toward target (no whole-body spin through the pew)"""
    WD.settle()
    me = g.root.location
    a = face_to(V(me.x, me.y), V(target.x, target.y)) - seat_face
    a = (a + 180) % 360 - 180
    a = max(-85.0, min(85.0, a))
    r = math.radians
    tx = g.torso.rotation_euler.x; nx = g.neck.rotation_euler.x
    g.torso.rotation_euler = (tx, 0, r(-a * share)); g.neck.rotation_euler = (nx, 0, r(-a * (1 - share)))
    WD.settle()


def chapel(t, kirk_up=False, turned=False, gary_up=0.0, ex_m="sad"):
    kp = V(PEWSEATS[0].x, PEWSEATS[0].y + 0.35)
    for k, g in enumerate(MOURN):
        sit_at(g, PEWSEATS[k + 2 if k >= 1 else k + 1], 0, "shocked" if turned else ex_m, armL=(20, 10), armR=(20, -10))
        if turned:
            look_round(g, kp)
    if not kirk_up:
        sit_at(KIRKC, PEWSEATS[0], 0, "stare", armL=(20, 10), armR=(20, -10))
    PASTOR.set_face("shocked" if turned else "sad")
    PASTOR.pose(FX + 2.6, FY + 3.1, 200, armL=(50, 10), armR=(50, -10), elL=40, elR=40)
    if gary_up <= 0:                                            # Gary, at rest
        lie(GARY, FX - 0.1, FY + 3.6, 270, "flop", arms=(10, 20))
        on_back(GARY, 1.2)
        WD.settle()
        b = min(q.x for q in head_box(GARY))
        GARY.root.location.x += (FX - 0.95) - b
    else:                                                      # Gary sits up in the casket
        sit_at(GARY, V(FX - 0.55, FY + 3.6, 1.25 - 0.1 * (1 - gary_up)), 180, "hyped", legs=-88, lean=lerp(-70, 0, ease(gary_up)),
               armL=(lerp(10, 90, gary_up), 10), armR=(lerp(10, 160, gary_up), -10), elR=20)


def s06_funeral(t):
    reset(t)
    twords = W("06_funeral", "words")
    chapel(t)
    if t < twords - 0.6:
        u = ease(clamp((t - L("06_funeral") + 0.12) / 3.0))
        cam(V(FX + lerp(1.0, 0.3, u), FY - 5.3, lerp(3.2, 2.4, u)), V(FX, FY + 3.0, 1.2), 20)
    else:                                                      # the pastor asks. Kirk perks up.
        hd = head_pos(KIRKC)
        cam(hd + V(1.4, 1.7, 0.1), hd + V(0, 0, -0.25), 28)


def s07_k4(t):
    reset(t)
    t0 = L("07_k4")
    chapel(t, kirk_up=True, turned=t > t0 + 0.2)
    p = V(PEWSEATS[0].x, PEWSEATS[0].y + 0.35)
    shout(KIRKC, p, 0, t, t0)
    hd = head_pos(KIRKC)
    u = ease(clamp((t - t0) / 0.35))
    cam(hd + V(lerp(1.8, 1.0, u), lerp(3.4, 2.0, u), -0.1), hd + V(0, 0, -0.25), 26, amp=0.05, t=t)


def s08_gary(t):
    reset(t)
    tbud, tcask, tsits, tliked = W("08_gary", "buddy"), W("08_gary", "casket"), W("08_gary", "sits"), W("08_gary", "liked")
    up = clamp((t - tsits + 0.1) / 0.6)
    chapel(t, kirk_up=True, turned=True, gary_up=up)
    p = V(PEWSEATS[0].x, PEWSEATS[0].y + 0.35)
    KIRKC.set_face("smug" if t < tsits else "shocked")
    KIRKC.pose(p.x, p.y, 0 if t < tcask else 30, armL=(20, 10), armR=(20, -10))
    if t < tcask - 0.2:                                        # the room, dead silent, everyone staring at him
        cam(V(FX + 4.2, FY - 1.6, 3.4), V(FX - 1.0, FY + 1.6, 0.9), 22)
    elif t < tliked - 0.3:                                     # the casket
        cam(V(FX + 1.5, FY + 0.6, 1.9), V(FX - 0.4, FY + 3.6, 1.3), 26, amp=0.03 if up > 0 else 0.0, t=t)
    else:                                                      # Gary liked that
        hd = head_pos(GARY)
        cam(hd + V(0.4, -1.8, 0.1), hd + V(0, 0, -0.3), 28)


def s09_game(t):
    reset(t)
    tgrab, tplay = W("09_game", "grabs"), W("09_game", "play")
    sl = V(HW - 0.8, -3.0)                                     # the sideline
    KIRK.set_face("determined")
    KIRK.pose(sl.x, sl.y, 270, armL=(20, 10), armR=(20, -10))
    cp = sl + V(0.15, 0.8)
    COACH.set_face("stern")
    if t < tgrab - 0.2:
        COACH.pose(cp.x, cp.y, 270, armL=(60, 20), elL=110, armR=(15, 10))       # headset
        cam(V(sl.x - 7.0, sl.y - 6.0, 3.2), V(sl.x, sl.y, 1.0), 22)
    else:
        COACH.pose(cp.x, cp.y, 270, lean=10, armR=(80, 30), elR=30, armL=(60, 20), elL=110)  # hand on his shoulder
        cam(V(sl.x - 3.0, sl.y + 0.4, 1.7), V(sl.x + 0.35, sl.y + 0.1, 1.45), 26)     # two-shot: coach's hand on Kirk


def s10_k5(t):
    reset(t)
    t0 = L("10_k5")
    sl = V(HW - 0.8, -3.0)
    shout(KIRK, sl, 270, t, t0)
    COACH.set_face("shocked"); COACH.pose(sl.x + 0.15, sl.y + 0.8, 270, lean=-15, armL=(40, 30), armR=(40, -30), elL=60, elR=60)
    shout_cam(KIRK, t, t0, back=1.7, side=0.0)


def s11_end(t):
    reset(t)
    tthrow, ttd, tturn, thonk = W("11_end", "throws"), W("11_end", "touchdown"), W("11_end", "turns"), W("11_end", "honks")
    qb = V(0, -GL + 14.0)
    gp = V(1.2, -GL - 4.0)                                      # the goose, all alone in the end zone
    if t < tthrow + 0.15:
        KIRK.set_face("determined"); KIRK.pose(qb.x, qb.y, 180, armR=(160, 20), elR=80, armL=(70, -20), lean=-10)
        hold(BALL, KIRK, "R", off=(0, 0.03, -0.05), rot=(math.pi / 2, 0, 0))
    else:
        KIRK.set_face("hyped"); KIRK.pose(qb.x, qb.y, 180, armR=(120, 0), elR=10, armL=(30, -20), lean=12)
        u = clamp((t - tthrow - 0.15) / 1.0)
        WD.settle()
        BALL.location = WD.ball_arc(qb + V(0.3, -0.3, 2.2), gp + V(0, 0.5, 1.1), u, 6.0); BALL.rotation_euler = (t * 20, 0, 0)
    for k, g in enumerate(TEAM):
        stand(g, qb + V((-1.2, 1.2)[k], -1.0), 180, "hyped" if t > ttd else "determined", armL=(160 if t > ttd else 30, 20), armR=(160 if t > ttd else 30, -20))
    caught = t > tthrow + 1.15
    face_g = 0 if t < tturn else 90
    waddle(GOOSE, t, gp.x, gp.y, face_g, speed=0.0, s=1.4, honk=t > thonk - 0.05)
    if caught:
        WD.settle(); BALL.location = GOOSE.matrix_world @ Vector((0, 0.62, 1.05)); BALL.rotation_euler = (0, math.pi / 2, 0)
    if t < tthrow + 0.6:
        cam(V(4.5, qb.y + 3.0, 2.2), V(0, qb.y - 2.0, 1.4), 24)
    elif t < tturn - 0.2:                                      # the ball, the goose, TOUCHDOWN
        cam(V(4.0, gp.y + 6.0, 2.0), V(gp.x, gp.y, 0.9), 24)
    else:                                                      # the goose turns to the crowd. and honks.
        WD.settle()
        hp = GOOSE.matrix_world @ Vector((0, 0.43, 1.16))
        cam(hp + V(2.4, -0.4, 0.1), hp + V(0, 0, -0.25), 26, amp=0.05 if t > thonk else 0.0, t=t)


SHOTS_ = [("s00_hook", None, s00_hook), ("s01_k1", "01_k1", s01_k1), ("s02_cop", "02_cop", s02_cop), ("s03_k2", "03_k2", s03_k2),
          ("s04_dentist", "04_dentist", s04_dentist), ("s05_k3", "05_k3", s05_k3), ("s06_funeral", "06_funeral", s06_funeral),
          ("s07_k4", "07_k4", s07_k4), ("s08_gary", "08_gary", s08_gary), ("s09_game", "09_game", s09_game), ("s10_k5", "10_k5", s10_k5),
          ("s11_end", "11_end", s11_end)]
_st = [0.0 if l is None else L(l) - 0.12 for n, l, f in SHOTS_]
SHOTS = [(n, _st[i], _st[i + 1] if i + 1 < len(_st) else DUR, f, False) for i, (n, l, f) in enumerate(SHOTS_)]
if __name__ == "__main__":
    run(SHOTS, DUR)
