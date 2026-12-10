"""Ep46: What if the Eagles' tush push never stopped?  Field -> stadium wall -> Broad Street -> the Atlantic -> Portugal -> Spain.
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
_R = _rnd.Random(46)
EGR, ESIL = (0.0, 0.28, 0.3), (0.72, 0.74, 0.78)                 # midnight green, silver
DNV = (0.04, 0.12, 0.3)
GRN, GLD, WHT_, RED_ = (0.09, 0.3, 0.2), (0.98, 0.74, 0.12), (0.97, 0.97, 0.97), (0.78, 0.08, 0.1)
BLK = (0.07, 0.07, 0.08)
_before = set(bpy.data.objects)
build_field(endzone=EGR, crowd_cols=[EGR, ESIL, WHT_, EGR, (0.2, 0.2, 0.22), EGR])
ENDY = GL + EZ                                                     # back line of the +y end zone
WALLY = ENDY + 6.4
# the +y goalpost and the middle of the +y wall get rebuilt as props so the pile can break them
for o in list(bpy.data.objects):
    if o in _before or o.type != "MESH":
        continue
    y = o.location.y
    if o.active_material and o.active_material.name.startswith("post") and y > 0:
        bpy.data.objects.remove(o)
    elif abs(y - WALLY) < 0.05 and o.dimensions.x > 20 and o.location.z < 1.0:
        bpy.data.objects.remove(o)
_wallm = smat("wall2", EGR, "slab")
for sx in (-1, 1):
    cube((HW + 5 - 3.0, 0.3, 1.4), (sx * (3.0 + (HW + 5 - 3.0) / 2), WALLY, 0.7), _wallm)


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
                if random.random() < density and not (sgn > 0 and abs(x) < 3.5):
                    fan(x + random.uniform(-0.1, 0.1), y, 0.5 + r * 0.5)
                x += 0.8
    return merge_instances("crowd", items)


random.seed(46)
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


def BG(name, h, kit, look, faces=FACES):
    g = Goof(name, h, kit, look, faces=faces)
    blockify(g, kit, look)
    return g


def HK(n):
    return dict(football=True, helmet=EGR, helmet_stripe=ESIL, jersey=EGR, trim=ESIL, shorts=WHT_, socks=EGR, shoes=BLK, sleeves=True, number=n)


def DK(n):
    return dict(football=True, helmet=DNV, helmet_stripe=ESIL, jersey=WHT_, trim=DNV, shorts=ESIL, socks=DNV, shoes=BLK, sleeves=True, number=n)


HURTS = BG("hurts", 1.86, HK(1), dict(skin=SKINS[0], build=1.25, beard=(0.05, 0.04, 0.04), beard_style="goatee"))
OL = [BG(f"ol{k}", 1.96, HK(n), dict(skin=SKINS[(2, 1, 3, 4, 0)[k]], build=1.75), ("determined", "hyped", "shocked", "smug"))
      for k, n in enumerate((62, 65, 69, 73, 53))]
DEF = [BG(f"def{k}", 1.92, DK(n), dict(skin=SKINS[(1, 2)[k]], build=1.65), ("determined", "shocked", "scared", "flop"))
       for k, n in enumerate((97, 90))]
SEC = BG("security", 1.82, dict(jersey=(0.98, 0.84, 0.1), trim=BLK, pants=BLK, shoes=BLK, sleeves=True),
         dict(skin=SKINS[4], build=1.5, hair=(0.3, 0.2, 0.1), hair_style="short"), ("stern", "shocked", "determined", "hyped"))
SOC = [BG(f"soc{k}", 1.8, dict(jersey=(0.8, 0.07, 0.12), trim=(0.0, 0.45, 0.2), shorts=(0.0, 0.45, 0.2), socks=(0.8, 0.07, 0.12),
                               shoes=BLK, sleeves=False, number=n),
          dict(skin=SKINS[(5, 1, 3)[k]], build=1.0, hair=(0.1, 0.07, 0.05), hair_style="short"), ("stern", "shocked", "hyped", "determined"))
       for k, n in enumerate((4, 8, 10))]
PEOPLE = [HURTS] + OL + DEF + [SEC] + SOC
WD.settle()
_sb = sign_text("SECURITY", 0.11, (0.05, 0.05, 0.05), (0, 0, 0))   # on the back of the yellow shirt
SEC.pose(0, 0, 0); WD.settle()
_Ti = SEC.torso.matrix_world.inverted()
_pts = [_Ti @ (o.matrix_world @ Vector(c)) for o in SEC.torso.children if o.type == "MESH" for c in o.bound_box]
_sb.parent = SEC.torso; _sb.matrix_parent_inverse = Matrix.Identity(4)
_sb.location = (0, min(q.y for q in _pts) - 0.004, min(q.z for q in _pts) + 0.6 * (max(q.z for q in _pts) - min(q.z for q in _pts)))
_sb.rotation_euler = (math.pi / 2, 0, 0)

# ---- the goose ref, striped, with a whistle, in a rowboat
TPL = goose_template(); REFT = goose_template("refgoose_tpl", ref=True)
REF = hero_goose(REFT, "ref_goose")
for _o in (TPL, REFT):
    _o.location = (0, -3000, -500)
_bk = M("refstripe", (0.04, 0.04, 0.05))
for k in range(9):
    y_ = -0.36 + k * 0.09
    f = max(0.0, 1 - (y_ / 0.44) ** 2) ** 0.5
    if f <= 0.05:
        continue
    d = cyl(1.0, 0.045, (0, y_, 0.58), _bk, REF, 16); d.rotation_euler = (math.pi / 2, 0, 0); d.scale = (0.262 * f + 0.006, 0.242 * f + 0.006, 1.0)
WHISTLE = empty("whistle"); WHISTLE.parent = REF
_wm = M("whistlem", (0.82, 0.83, 0.86))
cyl(0.032, 0.13, (0, 0.0, 0.0), _wm, WHISTLE, 10).rotation_euler = (math.pi / 2, 0, 0)
sphere(0.045, (0, -0.02, -0.03), _wm, WHISTLE)
WHISTLE.location = (0, 0.66, 1.1)
BOAT = empty("boat")
_hull = M("hull", (0.55, 0.32, 0.15)); _hin = M("hullin", (0.75, 0.52, 0.3))
cube((1.1, 2.4, 0.45), (0, 0, 0.22), _hull, BOAT); cube((0.9, 2.1, 0.1), (0, 0, 0.42), _hin, BOAT)
cube((1.1, 0.3, 0.12), (0, 0, 0.5), _hull, BOAT)
OARS = []
for sx in (-1, 1):
    o_ = empty(f"oarp{sx}"); o_.parent = BOAT; o_.location = (sx * 0.55, 0.1, 0.5)
    c_ = cyl(0.03, 1.6, (sx * 0.7, 0, 0), M("oar", (0.8, 0.62, 0.35)), o_, 8); c_.rotation_euler = (0, math.pi / 2, 0)
    cube((0.35, 0.05, 0.16), (sx * 1.45, 0, 0), M("oar", (0.8, 0.62, 0.35)), o_)
    OARS.append(o_)
BOAT.location = (0, -3000, -500)
FLAG = cube((0.18, 0.18, 0.04), (0, -3000, -500), M("flag", (1.0, 0.85, 0.05)))

# ================================================================ props
BALL = make_football(); BALL.location = (0, -3000, -500)
HOAG = empty("hoagie")
cyl(0.075, 0.46, (0, 0, 0), M("bread", (0.86, 0.62, 0.32)), HOAG, 10).rotation_euler = (0, math.pi / 2, 0)
cube((0.42, 0.13, 0.03), (0, 0, 0.055), M("lettuce", (0.35, 0.75, 0.2)), HOAG)
cube((0.4, 0.12, 0.03), (0, 0, 0.035), M("meat", (0.85, 0.3, 0.3)), HOAG)
HOAG.location = (0, -3000, -500)
DEBRIS = [cube((_R.uniform(0.3, 0.7), _R.uniform(0.15, 0.3), _R.uniform(0.2, 0.5)), (0, -3000, -500), M("wallbit", EGR)) for k in range(10)]
SHARDS = [cube((_R.uniform(0.2, 0.5), 0.04, _R.uniform(0.2, 0.5)), (0, -3000, -500), M("shard", (0.7, 0.88, 0.96), gloss=True)) for _ in range(14)]
BUBM = M("bubble", (0.85, 0.95, 1.0))
BUBS = [ico(f"bub{k}", 0.06, (0, -3000, -500), BUBM, None, 1) for k in range(18)]
SPLM = M("splash", (0.9, 0.97, 1.0))
SPLASH = [ico(f"spl{k}", 0.25, (0, -3000, -500), SPLM, None, 1) for k in range(12)]
PROPS = [BALL, HOAG, FLAG, POW, *SMOKE, *STARS, *DEBRIS, *SHARDS, *BUBS, *SPLASH]
BASESC = {o.name: tuple(o.scale) for o in PROPS}

# ---- breakable stadium bits (+y end)
GP = empty("goalpost"); GP.location = (0, ENDY + 1.0, 0)
_pm = M("post2", (0.98, 0.8, 0.08))
cyl(0.12, 3.05, (0, 0, 1.52), _pm, GP)
_c = cyl(0.1, 1.0, (0, -0.5, 3.05), _pm, GP); _c.rotation_euler = (math.pi / 2, 0, 0)
_c = cyl(0.1, 5.64, (0, -1.0, 3.05), _pm, GP); _c.rotation_euler = (0, math.pi / 2, 0)
for _sx in (-1, 1):
    cyl(0.07, 9.1, (_sx * 2.82, -1.0, 3.05 + 4.55), _pm, GP)
WALLMID = cube((6.0, 0.3, 1.4), (0, WALLY, 0.7), M("wallmid", EGR))


# ================================================================ sets far from the field (each faces the camera on +x)
# --- Broad Street at x=300: road along y, the hoagie shop straddling it
SX, SY = 300.0, 0.0
SB_ = STR.Batch("street")
SB_.box((60, 140, 0.2), (SX, SY + 20, -0.1), M("asphalt", (0.2, 0.2, 0.22)))
for j in range(-12, 24):
    SB_.box((0.15, 1.6, 0.01), (SX + 3.5, SY + j * 4.0, 0.005), M("laneline", (0.98, 0.85, 0.2)))
for sx in (-1, 1):
    SB_.box((3.0, 140, 0.18), (SX + sx * 8.5, SY + 20, 0.09), M("sidewalk", (0.7, 0.7, 0.68)))
_bcols = [(0.62, 0.28, 0.2), (0.75, 0.6, 0.45), (0.45, 0.5, 0.6), (0.7, 0.45, 0.3)]
for j in range(-6, 14):                                          # row houses behind (-x)
    if -1 <= j <= 2:
        continue
    h = _R.uniform(6, 10)
    SB_.box((6, 7.6, h), (SX - 13.0, SY + j * 8.0, h / 2), M("bldg" + str(j % 4), _bcols[j % 4]))
    for r in range(int(h // 2.5)):
        for c in (-2, 0, 2):
            SB_.box((0.1, 1.0, 1.1), (SX - 9.95, SY + j * 8.0 + c, 1.8 + r * 2.5), M("win", (0.55, 0.75, 0.9)))
# the shop: floor y 0..7, back wall at -x, roof, glass front at y=0, open back (+y) and open side (+x) like a diorama
SB_.box((9, 7, 0.06), (SX, SY + 3.5, 0.03), M("shopfloor", (0.85, 0.82, 0.75)))
SB_.box((0.3, 7, 3.6), (SX - 4.5, SY + 3.5, 1.8), M("shopwall", (0.92, 0.88, 0.75)))
SB_.box((9.4, 7.4, 0.3), (SX, SY + 3.5, 3.75), M("shoproof", (0.75, 0.12, 0.12)))
for sx in (-1, 1):
    SB_.box((0.3, 0.3, 3.6), (SX + sx * 4.5, SY + 7.0, 1.8), M("shopwall", (0.92, 0.88, 0.75)))
    SB_.box((0.3, 0.3, 3.6), (SX + sx * 4.5, SY + 0.0, 1.8), M("shopwall", (0.92, 0.88, 0.75)))
SB_.box((0.6, 2.6, 1.0), (SX + 2.0, SY + 3.4, 0.5), M("counter", (0.55, 0.35, 0.2)))           # deli counter, near (+x) side
SB_.box((0.7, 2.7, 0.06), (SX + 2.0, SY + 3.4, 1.03), M("countertop", (0.9, 0.9, 0.92)))
for k in range(3):
    SB_.box((0.14, 0.44, 0.14), (SX + 2.0, SY + 2.6 + k * 0.7, 1.13), M("bread", (0.86, 0.62, 0.32)))
SB_.box((0.2, 4.0, 1.0), (SX + 4.65, SY + 3.5, 4.3), M("shopsign", (0.75, 0.12, 0.12)))
SB_.cyl(0.07, 3.4, (SX - 5.6, SY - 7.0, 1.7), M("pole", (0.4, 0.4, 0.42)), seg=6)
SB_.box((0.08, 2.4, 0.55), (SX - 5.6, SY - 7.0, 3.3), M("streetsign", (0.05, 0.4, 0.2)))
STREET = SB_.done()
_ss1 = sign_text("HOAGIE HUT", 0.6, (0.98, 0.95, 0.85), (SX + 4.77, SY + 3.5, 4.2), rz=math.pi / 2)
_ss2 = sign_text("BROAD ST", 0.38, (0.97, 0.97, 0.97), (SX - 5.53, SY - 7.0, 3.2), rz=math.pi / 2)
SHOPGLASS = cube((9.0, 0.06, 3.0), (SX, SY + 0.0, 1.6), M("shopglass", (0.65, 0.85, 0.95), gloss=True))
HOAG_HOME = V(SX + 2.0, SY + 2.6, 1.13)

# --- beach at x=500: sand, then the Atlantic from y=10 on
BX_, BY_ = 500.0, 0.0
BB_ = STR.Batch("beach")
BB_.box((90, 40, 0.2), (BX_, BY_ - 10, -0.1), M("sand", (0.94, 0.85, 0.62)))
BB_.box((90, 6, 0.2), (BX_, BY_ + 13, -0.12), M("wetsand", (0.75, 0.66, 0.46)))
for k in range(14):
    BB_.ico(_R.uniform(0.1, 0.22), (BX_ + _R.uniform(-20, 8), BY_ + _R.uniform(-20, 8), 0.0), M("shell", (0.95, 0.9, 0.85)))
BB_.cyl(0.05, 2.4, (BX_ - 6.0, BY_ - 2.0, 1.2), M("pole2", (0.9, 0.9, 0.9)), seg=6)
BB_.cyl(1.4, 0.4, (BX_ - 6.0, BY_ - 2.0, 2.4), M("umb", (0.2, 0.55, 0.95)), seg=10, r2=0.05)
BEACH = BB_.done()
OCEAN = cube((90, 120, 0.3), (BX_, BY_ + 70, 0.02), M("ocean", (0.1, 0.45, 0.7)))
_sa = sign_text("ATLANTIC OCEAN", 0.45, (0.1, 0.1, 0.12), (BX_ - 6.0, BY_ + 6.0, 2.0), rz=math.pi / 2)
cube((0.08, 4.2, 0.8), (BX_ - 6.07, BY_ + 6.0, 2.05), M("signboard", (0.96, 0.92, 0.8)))
cyl(0.06, 1.8, (BX_ - 6.1, BY_ + 6.0, 0.9), M("pole2", (0.9, 0.9, 0.9)), None, 6)

# --- under the Atlantic at x=600
UX, UY = 600.0, 0.0
UB_ = STR.Batch("seabed")
UB_.box((80, 160, 0.2), (UX, UY + 40, -0.1), M("seabed", (0.78, 0.7, 0.5)))
UB_.box((80, 160, 0.3), (UX, UY + 40, 7.0), M("surface", (0.35, 0.7, 0.88)))
UB_.box((0.3, 160, 7.2), (UX - 14, UY + 40, 3.5), M("deep", (0.05, 0.25, 0.42)))
UB_.box((0.3, 160, 7.2), (UX + 30, UY + 40, 3.5), M("deep", (0.05, 0.25, 0.42)))
for k in range(26):
    x_ = UX + _R.choice((-1, 1)) * _R.uniform(3.5, 10); y_ = UY + _R.uniform(-15, 70); h_ = _R.uniform(1.5, 4.5)
    UB_.cyl(0.12, h_, (x_, y_, h_ / 2), M("kelp", (0.15, 0.55, 0.25)), seg=6)
for k in range(14):
    UB_.ico(_R.uniform(0.3, 0.9), (UX + _R.choice((-1, 1)) * _R.uniform(3, 10), UY + _R.uniform(-15, 70), 0.1), M("rock" + str(k % 2), [(0.45, 0.42, 0.4), (0.6, 0.35, 0.4)][k % 2]))
SEABED = UB_.done()
FISH = []
for k in range(6):
    f_ = empty(f"fish{k}"); col = [(1.0, 0.55, 0.1), (1.0, 0.85, 0.1), (0.3, 0.7, 1.0)][k % 3]
    o_ = sphere(0.22, (0, 0, 0), M("fish" + str(k % 3), col), f_); o_.scale = (1.0, 0.45, 0.7)
    t_ = cube((0.18, 0.04, 0.24), (-0.28, 0, 0), M("fish" + str(k % 3), col), f_)
    f_.location = (0, -3000, -500); FISH.append(f_)
SHARK = empty("shark")
_shm = M("sharkm", (0.45, 0.5, 0.58)); _shb = M("sharkb", (0.9, 0.92, 0.94))
_b = sphere(1.0, (0, 0, 0), _shm, SHARK); _b.scale = (0.42, 1.35, 0.42)
_bb = sphere(1.0, (0, 0.05, -0.12), _shb, SHARK); _bb.scale = (0.36, 1.2, 0.3)
_fn = cube((0.08, 0.55, 0.6), (0, -0.1, 0.55), _shm, SHARK); _fn.rotation_euler = (math.radians(-30), 0, 0)
SHTAIL = empty("sharktail"); SHTAIL.parent = SHARK; SHTAIL.location = (0, -1.3, 0)
cube((0.08, 0.5, 0.75), (0, -0.2, 0.15), _shm, SHTAIL).rotation_euler = (math.radians(25), 0, 0)
for _sx in (-1, 1):
    sphere(0.07, (_sx * 0.3, 1.0, 0.12), INK, SHARK)
    cube((0.35, 0.3, 0.05), (_sx * 0.35, 0.3, -0.2), _shm, SHARK).rotation_euler = (0, _sx * 0.5, 0)
for k in range(6):
    cube((0.05, 0.03, 0.07), (-0.18 + k * 0.07, 1.22, -0.08), WHT, SHARK)
cube((0.38, 0.06, 0.04), (0, 1.24, -0.03), INK, SHARK)
SHARK.location = (0, -3000, -500)

# --- Portugal at x=700: shore, a pitch, the Spanish border further along +y
PX, PY = 700.0, 0.0
PB_ = STR.Batch("portugal")
PB_.box((90, 30, 0.2), (PX, PY - 22, -0.14), M("sea2", (0.1, 0.45, 0.7)))
PB_.box((90, 8, 0.2), (PX, PY - 5, -0.1), M("sand2", (0.94, 0.85, 0.62)))
PB_.box((90, 150, 0.2), (PX, PY + 74, -0.1), M("grass", (0.25, 0.62, 0.22)))
for j in range(0, 4):
    PB_.box((90, 2.5, 0.01), (PX, PY + 2.5 + j * 5.0, 0.005), M("grass2", (0.29, 0.68, 0.25)))
PB_.box((0.15, 140, 0.01), (PX + 6.0, PY + 74, 0.012), M("pline", (0.97, 0.97, 0.97)))
for sx in (-1, 1):                                                   # a soccer goal off to the far side
    PB_.cyl(0.07, 2.4, (PX - 9.0, PY + 14 + sx * 3.6, 1.2), M("gpost", (0.97, 0.97, 0.97)), seg=8)
PB_.box((0.14, 7.3, 0.14), (PX - 9.0, PY + 14, 2.4), M("gpost", (0.97, 0.97, 0.97)))
PB_.box((2.0, 7.2, 2.3), (PX - 10.0, PY + 14, 1.15), M("gnet", (0.88, 0.88, 0.9)))
for k in range(2):                                                   # billboard + its legs
    PB_.cyl(0.08, 3.0, (PX - 7.0, PY + 3.0 + k * 6.0, 1.5), M("bpole", (0.4, 0.4, 0.42)), seg=6)
PB_.box((0.2, 9.0, 2.0), (PX - 7.0, PY + 6.0, 3.6), M("pboard", (0.0, 0.45, 0.2)))
PB_.box((0.22, 9.0, 0.5), (PX - 7.0, PY + 6.0, 2.85), M("pboard2", (0.8, 0.07, 0.12)))
BORDER = PY + 19.5
PB_.box((90, 0.4, 0.02), (PX, BORDER, 0.02), M("borderline", (0.98, 0.85, 0.1)))
PB_.box((90, 60, 0.2), (PX, BORDER + 30.2, -0.08), M("spaingrass", (0.6, 0.62, 0.25)))
PB_.cyl(0.08, 3.0, (PX - 5.0, BORDER + 1.0, 1.5), M("bpole", (0.4, 0.4, 0.42)), seg=6)
PB_.box((0.2, 6.0, 1.6), (PX - 5.0, BORDER + 1.0, 3.6), M("spboard", (0.85, 0.1, 0.1)))
PB_.box((0.22, 6.0, 0.5), (PX - 5.0, BORDER + 1.0, 3.6), M("spboard2", (0.98, 0.8, 0.1)))
PORT = PB_.done()
_ps = sign_text("BEM-VINDO A PORTUGAL", 0.55, (0.98, 0.95, 0.85), (PX - 6.88, PY + 6.0, 3.6), rz=math.pi / 2)
_sp = sign_text("WELCOME TO SPAIN", 0.48, (0.1, 0.05, 0.05), (PX - 4.88, BORDER + 1.0, 3.58), rz=math.pi / 2)
SEAWEED = [cube((0.5, 0.08, 0.06), (0, -3000, -500), M("weed", (0.15, 0.55, 0.25))) for _ in range(4)]
PROPS += SEAWEED
BASESC.update({o.name: tuple(o.scale) for o in SEAWEED})


# ================================================================ helpers
def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    park(*PROPS, REF, BOAT, SHARK, *FISH)
    REF.scale = (1, 1, 1)
    for o in PROPS:
        o.scale = BASESC[o.name]; o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0)
    GP.rotation_euler = (0, 0, 0)
    WALLMID.hide_render = False; SHOPGLASS.hide_render = False


def fwd(face):
    return V(math.sin(math.radians(face)), math.cos(math.radians(face)), 0)


def palm(g, side="R"):
    WD.settle(); return g.limbs[side]["hand"].matrix_world.translation.copy()


def head_pos(g):
    return head_of(g)


def keyed(t, keys):
    """piecewise-linear (eased per segment) through [(t, v), ...]; flat outside"""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            return lerp(v0, v1, clamp((t - t0) / max(1e-3, t1 - t0)))
    t0, v0 = keys[-1]
    return v0


# the pile, in its own frame: +y is the way it is going, x to its right
PUSHERS = [(OL[0], (0.0, 0.0)), (OL[1], (0.78, -0.15)), (OL[2], (-0.78, -0.15)), (HURTS, (0.0, -0.85)),
           (OL[3], (0.42, -1.6)), (OL[4], (-0.42, -1.6))]
FRONT = [(DEF[0], (0.42, 0.85)), (DEF[1], (-0.42, 0.85))]


def shove(g, p, t, ex="determined", ph=0.0, braced=False, speed=10.0, moving=True, face=0.0):
    s_ = math.sin(t * speed + ph) if moving else 0.0
    g.set_face(ex)
    if braced:                                  # getting driven backwards: leaning in, feet dragging
        g.pose(p.x, p.y, face, legL=30 + 6 * s_, legR=-8 - 6 * s_, knL=30, knR=40, armL=(88, -12), armR=(88, 12), elL=55, elR=55, lean=26, crouch=0.15)
    else:
        g.pose(p.x, p.y, face, legL=-12 + 30 * s_, legR=-12 - 30 * s_, knL=30 + 28 * max(0, s_), knR=30 + 28 * max(0, -s_),
               armL=(88, -12), armR=(88, 12), elL=45, elR=45, lean=36, crouch=0.2)


def hurts_extras(t, hoagie=False, ball=True):
    WD.settle()
    if ball:
        HURTS.limbs["L"]["sh"].rotation_euler = (math.radians(60), math.radians(15), 0); HURTS.limbs["L"]["el"].rotation_euler = (math.radians(110), 0, 0)
        WD.settle(); hold(BALL, HURTS, "L", off=(0, 0.02, -0.05), rot=(math.pi / 2, 0, 0))
    if hoagie:
        HURTS.limbs["R"]["sh"].rotation_euler = (math.radians(160), math.radians(-15), 0); HURTS.limbs["R"]["el"].rotation_euler = (math.radians(20), 0, 0)   # held up like a trophy
        WD.settle(); hold(HOAG, HURTS, "R", off=(0, 0, -0.04), rot=(0, 0, math.pi / 2))


def pile(P, t, moving=True, ex="determined", front=True, front_ex="shocked", hoagie=False, ball=True, z=0.0, extra=()):
    """the whole tush push at P (centre's feet), heading +y"""
    for k, (g, (dx, dy)) in enumerate(PUSHERS):
        shove(g, P + V(dx, dy), t, ex if g is not HURTS else ("determined" if not hoagie else "hyped"), ph=k * 1.3, moving=moving)
    if front:
        for k, (g, (dx, dy)) in enumerate(FRONT):
            shove(g, P + V(dx, dy), t, front_ex, ph=k * 2.1, braced=True, moving=moving, face=180)
    for g, (dx, dy), ex_ in extra:
        shove(g, P + V(dx, dy), t, ex_, ph=dx * 3, moving=moving)
    if z:
        WD.settle()
        for g in [g for g, _ in PUSHERS] + ([g for g, _ in FRONT] if front else []) + [e[0] for e in extra]:
            g.root.location.z += z
    hurts_extras(t, hoagie, ball)


def side_cam(P, t, d=7.0, back=-0.6, h=2.2, aim=(0, 0.2, 0.9), lens=24, amp=0.0):
    cam(P + V(d, back, h), P + V(*aim), lens, amp=amp, t=t)


def bubbles(t, P):
    for k, o in enumerate(BUBS):
        a = (t * 0.7 + k * 0.37) % 1.6
        x = ((k * 7) % 5 - 2) * 0.45
        o.location = P + V(x + 0.1 * math.sin(t * 3 + k), -1.2 + (k % 6) * 0.45, 1.9 + a * 2.6); o.scale = (1 + 0.5 * (k % 3),) * 3


def splash(t, t0, p, life=0.9):
    for k, o in enumerate(SPLASH):
        a = t - t0 - k * 0.015
        if 0 <= a < life:
            ang = k * TAU / len(SPLASH)
            o.location = p + V(math.cos(ang) * (0.5 + 2.2 * a), math.sin(ang) * 0.6 * (0.5 + 2.2 * a), max(0.05, 0.3 + 5.0 * a - 9.8 * a * a))
            o.scale = (1.2 - a,) * 3


def stripes_whistle(blowing):
    WHISTLE.scale = (1.15, 1.0, 1.15) if blowing else (1.0, 1.0, 1.0)


# ================================================================ shots
P0 = V(0.0, GL - 0.55)


def pushes():
    return [W("00_hook", "push", k) for k in (1, 2, 3)]


def hook_y(t):
    y = P0.y
    for k, tp in enumerate(pushes()):
        y += 0.09 * clamp((t - tp) / 0.25)
    return y


def s00_hook(t):
    reset(t)
    tp = pushes()
    P = V(0, hook_y(t))
    surging = any(0 <= t - x < 0.45 for x in tp)
    pile(P, t, moving=surging, ex="determined", front_ex="determined", ball=False)
    BALL.location = P + V(0, 0.35, 0.12); BALL.rotation_euler = (0, math.pi / 2, 0)
    if t < tp[0] - 0.2:                                     # fourth and inches: wide, from the end zone
        u = ease(clamp(t / max(0.5, tp[0] - 0.2)))
        cam(V(lerp(6.5, 4.6, u), GL + lerp(6.0, 4.2, u), lerp(3.0, 1.8, u)), P + V(0, 0, 0.8), 24)
    else:                                                   # push push PUSH: low profile, shaking harder each time
        k = sum(1 for x in tp if t >= x)
        side_cam(P, t, d=lerp(6.5, 4.6, (k - 1) / 2), back=-0.4, h=1.3, aim=(0, 0.3, 0.9), lens=22, amp=0.02 * k if surging else 0.0)


def field_y(t):
    tsnap, ttd = W("01_snap", "snap"), W("01_snap", "touchdown")
    tstill = W("01_snap", "still")
    tgp, twall = W("02_stadium", "goal"), W("02_stadium", "wall")
    y0 = hook_y(9e9)
    return keyed(t, [(tsnap, y0), (ttd, GL - 0.2), (tstill, GL + 2.0), (L("02_stadium"), GL + 4.0), (tgp, ENDY + 0.15),
                     (twall, WALLY - 1.0), (L("03_street") - 0.12, WALLY + 3.0)])


def s01_snap(t):
    reset(t)
    tsnap, ttd, tnob, tstill = W("01_snap", "snap"), W("01_snap", "touchdown"), W("01_snap", "nobody"), W("01_snap", "still")
    P = V(0, field_y(t))
    pile(P, t, moving=t > tsnap, ex="determined" if t < ttd else "hyped", front_ex="determined" if t < ttd else "shocked", ball=t > tsnap + 0.2)
    if t < tsnap + 0.2:                                     # the snap: centre to Hurts between the legs
        u = clamp((t - tsnap) / 0.2)
        BALL.location = (P + V(0, 0.35, 0.12)).lerp(palm(HURTS, "L"), u); BALL.rotation_euler = (0, math.pi / 2, 0)
    if t < ttd - 0.3:
        side_cam(P, t, d=5.2, back=-0.6, h=1.5, aim=(0, 0.1, 0.9), lens=22)
    elif t < tnob - 0.2:                                    # TOUCHDOWN: across the goal line
        side_cam(P, t, d=6.0, back=0.4, h=1.0, aim=(0, 0.6, 0.8), lens=22, amp=0.03)
    elif t < tstill - 0.2:                                  # nobody told them to stop: wide, from behind
        cam(P + V(3.5, -8.0, 3.2), P + V(0, 2.0, 0.8), 24)
    else:
        side_cam(P, t, d=6.5, back=-0.8, h=1.8, aim=(0, 0.5, 0.9), lens=22, amp=0.03)


def s02_stadium(t):
    reset(t)
    tgp, twall, tsec, tsec2 = W("02_stadium", "goal"), W("02_stadium", "wall"), W("02_stadium", "security", 0), W("02_stadium", "security", 1)
    P = V(0, field_y(t))
    joined = t > tsec2 - 0.25
    extra = [(SEC, (0.0, -2.35), "shocked" if t < tsec2 + 0.5 else "determined")] if joined else []
    pile(P, t, moving=True, ex="hyped", front_ex="scared", extra=extra)
    if t > tgp:                                             # goal post goes over backwards
        a = clamp((t - tgp) / 0.7)
        GP.rotation_euler = (-math.radians(88) * a * a, 0, 0)
        impact(t, tgp, V(0, ENDY + 0.9, 1.4), 1.0)
    if t > twall - 0.05:                                    # the wall pops out in chunks
        WALLMID.hide_render = True
        a = t - twall + 0.05
        for k, o in enumerate(DEBRIS):
            ang = -0.9 + k * 0.2
            o.location = V(math.sin(ang) * (0.5 + 2.5 * a), WALLY + 0.5 + 6.0 * a, max(0.1, 0.8 + 3.5 * a - 9.8 * a * a))
            o.rotation_euler = (a * 7 + k, a * 4, k)
        impact(t, twall, V(0, WALLY - 0.2, 1.0), 1.2)
    if tsec - 0.3 < t < tsec2 - 0.25:                       # security sprints over from the sideline
        u = clamp((t - tsec + 0.3) / (tsec2 - tsec))
        sp = V(lerp(7.0, 0.6, u), P.y + lerp(-6.0, -2.6, u))
        walk(SEC, sp, math.degrees(math.atan2(P.x - sp.x, P.y - 2.3 - sp.y)), t, "stern", run=True)
    if t < tgp + 0.4:
        side_cam(P, t, d=7.5, back=-1.2, h=2.6, aim=(0, 1.5, 1.6), lens=22, amp=0.03 if t > tgp else 0.0)
    elif t < tsec - 0.4:
        side_cam(P, t, d=7.0, back=-1.5, h=1.8, aim=(0, 1.2, 1.0), lens=22, amp=0.04)
    else:                                                   # security joins: from behind, the tunnel ahead
        cam(P + V(4.5, -7.5, 2.2), P + V(0, 0.5, 1.0), 22)


def s03_street(t):
    reset(t)
    tthru, tgrab, tstill = W("03_street", "through"), W("03_street", "grabs"), W("03_street", "still")
    t0 = L("03_street") - 0.12
    y = keyed(t, [(t0, -7.0), (tthru, -0.9), (tgrab, HOAG_HOME.y + 0.85), (tgrab + 6.0, HOAG_HOME.y + 0.85 + 11.0)])
    P = V(SX, SY + y)
    got = t > tgrab + 0.15
    pile(P, t, moving=True, ex="hyped", front_ex="scared", hoagie=got, extra=[(SEC, (0.0, -2.35), "determined")])
    if not got:
        HOAG.location = HOAG_HOME; HOAG.rotation_euler = (0, 0, math.pi / 2)
        if t > tgrab - 0.25:                               # the grab: right arm swipes it off the counter
            u = clamp((t - tgrab + 0.25) / 0.4)
            HURTS.limbs["R"]["sh"].rotation_euler = (math.radians(lerp(40, 80, u)), math.radians(-60 * (1 - u)), 0)
            WD.settle(); HOAG.location = HOAG_HOME.lerp(palm(HURTS, "R"), u)
    if t > tthru - 0.05:                                    # the glass front bursts
        SHOPGLASS.hide_render = True
        a = t - tthru + 0.05
        for k, o in enumerate(SHARDS):
            if a < 1.6:
                ang = k * 2.4
                o.location = (SX + math.cos(ang) * 1.6 + math.cos(ang) * 1.2 * a, SY + 0.2 + 4.0 * a, max(0.03, 1.6 + math.sin(ang) * 0.9 + 3.0 * a - 9.8 * a * a))
                o.rotation_euler = (a * 8 + k, a * 5, k)
        impact(t, tthru, V(SX, SY + 0.0, 1.4), 1.1)
    if t < tthru - 0.6:                                     # Broad Street: wide down the road
        cam(V(SX + 9.0, P.y - 7.0, 3.0), P + V(0, 3.0, 1.2), 22)
    elif t < tgrab - 0.7:
        side_cam(P, t, d=5.8, back=-0.4, h=1.7, aim=(0, 0.0, 1.0), lens=22, amp=0.03 if t < tthru + 0.3 else 0.0)
    elif t < tgrab + 0.6:                                   # over the counter: the grab
        cam(P + V(3.4, 2.6, 3.0), P + V(0.3, -0.7, 1.0), 24)
    else:                                                   # still pushing, hoagie in hand
        cam(P + V(3.2, -0.2, 3.6), P + V(0, -0.85, 1.4), 24)


def s04_ocean(t):
    reset(t)
    tatl, tunder, tshark, tshark2 = W("04_ocean", "atlantic"), W("04_ocean", "underwater"), W("04_ocean", "shark", 0), W("04_ocean", "shark", 1)
    ex2 = [(SEC, (0.0, -2.35), "determined")]
    if t < tunder - 0.25:                                   # on the beach, into the surf
        y = keyed(t, [(L("04_ocean") - 0.12, 2.0), (tatl, 10.5), (tunder, 13.0)])
        P = V(BX_, BY_ + y)
        z = -0.6 * clamp((y - 10.5) / 2.5)
        pile(P, t, moving=True, ex="hyped", front_ex="scared", hoagie=True, extra=ex2, z=z)
        splash(t, tatl - 0.1, P + V(0, 0.9, 0.0))
        side_cam(P, t, d=7.0, back=-1.0, h=1.6, aim=(0, 1.0, 0.9), lens=22, amp=0.03 if t > tatl else 0.0)
        return
    y = (t - tunder) * 1.4                                  # underwater, walking along the bottom
    P = V(UX, UY + y)
    shark_in = t > tshark2 - 0.3
    pile(P, t, moving=True, ex="determined", front_ex="scared", hoagie=True, extra=ex2)
    bubbles(t, P)
    for k, f_ in enumerate(FISH):
        f_.location = V(UX + (-6 + k * 2.4), UY + ((t * (1.5 + k * 0.2) + k * 7) % 30) - 6 + y, 1.2 + k * 0.6); f_.rotation_euler = (0, 0, math.pi / 2)
    SHARK.rotation_mode = "XYZ"
    if not shark_in:                                       # it comes at them head on
        u = clamp((t - tshark + 0.6) / 1.2)
        SHARK.location = P + V(0.0, lerp(9.0, 2.3, ease(u)), 1.3); SHARK.rotation_euler = (0, 0, math.pi)
        impact(t, tshark + 0.6, P + V(0, 1.4, 1.3), 1.0)
    else:                                                  # now it's pushing too, nose in the back of security
        SHARK.location = P + V(-0.9, -3.4, 1.05); SHARK.rotation_euler = (0, 0, 0)
    SHTAIL.rotation_euler = (0, 0, 0.5 * math.sin(t * 9))
    if t < tshark - 0.3:
        side_cam(P, t, d=6.5, back=-0.5, h=1.7, aim=(0, 0.6, 1.4), lens=22)
    elif not shark_in:                                     # the shark, from behind the pile
        cam(P + V(2.6, -5.0, 2.2), P + V(0, 3.0, 1.3), 24)
    else:
        side_cam(P, t, d=7.5, back=-1.4, h=1.8, aim=(0, -0.8, 1.1), lens=22)


def port_y(t):
    tlines, tabs = W("05_portugal", "lines"), W("05_portugal", "absolutely")
    return keyed(t, [(L("05_portugal") - 0.12, -9.0), (tlines, -1.0), (tabs, 4.3), (L("06_goose"), 7.5), (L("06_goose") + 30, 7.5 + 30 * 1.4)])


SOCX = [(1.5, 0.1), (-1.5, 0.1), (1.5, -0.95)]


def s05_portugal(t):
    reset(t)
    tlater, tport, tlines, tabs, tpile = (W("05_portugal", "later"), W("05_portugal", "portugal"), W("05_portugal", "lines"),
                                           W("05_portugal", "absolutely"), W("05_portugal", "pile"))
    y = port_y(t)
    P = V(PX, PY + y)
    joined = t > tpile - 0.2
    extra = [(SEC, (0.0, -2.35), "determined")] + ([(SOC[k], SOCX[k], "hyped") for k in range(3)] if joined else [])
    pile(P, t, moving=True, ex="determined", front_ex="flop", hoagie=True, extra=extra)
    SHARK.location = P + V(-0.9, -3.4, 1.05); SHARK.rotation_mode = "XYZ"; SHARK.rotation_euler = (0, 0, 0)
    SHTAIL.rotation_euler = (0, 0, 0.5 * math.sin(t * 9))
    for k, o in enumerate(SEAWEED):                          # seaweed still on the helmets
        g = (OL[0], OL[1], DEF[0], HURTS)[k]
        o.location = head_pos(g) + V(0, 0, 0.08); o.rotation_euler = (0, 0.3 * (k - 1.5), k)
    if not joined:                                          # the wall: hands over the crotch, like a free kick
        for k, g in enumerate(SOC):
            stand(g, V(PX + (-1.2 + k * 1.2), PY + 5.4), 180, "stern" if t < tabs else "shocked", armL=(25, -30), armR=(25, -30), elL=35, elR=35)
            if t > tabs:
                WD.settle(); g.root.location.y += min(1.0, (t - tabs) * 1.4)
        impact(t, tabs, P + V(0, 1.3, 1.1), 1.0)
    if t < tport - 0.2:                                     # three days later: out of the sea
        side_cam(P, t, d=8.0, back=-2.0, h=2.0, aim=(0, 0.5, 0.9), lens=22)
    elif t < tlines - 0.2:                                  # PORTUGAL
        cam(P + V(5.0, -6.5, 2.4), V(PX - 6.0, PY + 6.0, 2.6), 22)
    elif t < tabs - 0.2:                                    # the wall waits
        cam(V(PX + 4.0, PY + 9.5, 1.6), V(PX, PY + 4.0, 1.2), 24)
    else:
        side_cam(P, t, d=8.0, back=-1.0, h=2.0, aim=(0, 0.5, 0.9), lens=22, amp=0.03 if t < tabs + 0.5 else 0.0)


def s06_goose(t):
    reset(t)
    trows, tgrass, thold, tten, tso, tspain = (W("06_goose", "rows"), W("06_goose", "grass"), W("06_goose", "holding"),
                                               W("06_goose", "ten", 0), W("06_goose", "so"), W("06_goose", "spain"))
    shove_t = tso + 0.3
    yP = keyed(t, [(L("06_goose") - 0.12, 7.5), (thold, 9.0), (shove_t, 9.4), (tspain + 0.4, 9.4 + 9.14 + 2.5), (tspain + 8, 9.4 + 9.14 + 2.5 + 7)])
    P = V(PX, PY + yP)
    extra = [(SEC, (0.0, -2.35), "determined")] + [(SOC[k], SOCX[k], "hyped") for k in range(3)]
    pile(P, t, moving=t < thold - 0.2 or t > shove_t - 0.2, ex="determined" if t < shove_t else "hyped", front_ex="flop", hoagie=True, extra=extra)
    SHARK.location = P + V(-0.9, -3.4, 1.05); SHARK.rotation_mode = "XYZ"; SHARK.rotation_euler = (0, 0, 0)
    SHTAIL.rotation_euler = (0, 0, 0.5 * math.sin(t * 9))
    # the boat: rows in across the grass from the right, parks in front of the pile, then gets shoved ten yards
    bstop = V(PX, PY + 9.0 + 2.6)
    if t < thold:
        u = ease(clamp((t - trows + 0.8) / 1.8))
        bp = V(PX + lerp(14.0, 0.0, u), bstop.y)
        rowing = u < 1
    else:
        bp = V(PX, max(bstop.y, P.y + 2.4))
        rowing = False
    BOAT.location = (bp.x, bp.y, 0); BOAT.rotation_mode = "XYZ"; BOAT.rotation_euler = (0, 0, math.pi / 2 if t < thold else math.pi)
    for k, o_ in enumerate(OARS):
        o_.rotation_euler = (0, 0.4 * math.sin(t * 6) if rowing else 0.25, (0.6 * math.cos(t * 6) if rowing else 0.0) * (1 if k else -1))
    blowing = (thold - 0.2 < t < thold + 0.35) or (tten - 0.1 < t < tten + 0.3)
    standing = t > thold - 0.3
    gface = 270 if t < thold - 0.3 else 180
    waddle(REF, t, bp.x, bp.y, gface, speed=0.0, s=1.0, z=0.42 if standing else 0.2, honk=blowing or (t > tspain and (t * 3) % 1 < 0.5))
    stripes_whistle(blowing)
    if t > thold:                                            # the flag
        fu = clamp((t - thold) / 0.6)
        FLAG.location = WD.ball_arc(bp + V(0.3, -0.3, 1.4), V(PX + 1.4, PY + 10.0, 0.03), fu, 1.5); FLAG.rotation_euler = (fu * 12, fu * 8, 0)
    if t > tspain + 0.3:
        ko_stars(t, REF.matrix_world.translation + V(0, 0, 1.3))
    impact(t, shove_t, bp + V(0, -0.8, 1.0), 1.0)
    if t < trows + 0.4:                                     # he rows up. on grass.
        cam(V(PX + 7.5, bstop.y - 4.0, 1.8), V(bp.x, bp.y, 0.7), 24)
    elif t < tso - 0.2:                                     # HOLDING. TEN YARDS.
        cam(V(bp.x + 3.0, bp.y + 2.4, 1.6), V(bp.x, bp.y, 1.0), 28)
    elif t < tspain - 0.3:
        side_cam(P, t, d=8.5, back=0.4, h=2.2, aim=(0, 1.8, 0.9), lens=22, amp=0.03)
    else:                                                   # into Spain
        cam(V(PX + 10.0, BORDER - 4.0, 3.0), V(PX - 2.0, BORDER + 1.0, 1.5), 22)


SHOTS_ = [("s00_hook", None, s00_hook), ("s01_snap", "01_snap", s01_snap), ("s02_stadium", "02_stadium", s02_stadium),
          ("s03_street", "03_street", s03_street), ("s04_ocean", "04_ocean", s04_ocean), ("s05_portugal", "05_portugal", s05_portugal),
          ("s06_goose", "06_goose", s06_goose)]
_st = [0.0 if l is None else L(l) - 0.12 for n, l, f in SHOTS_]
SHOTS = [(n, _st[i], _st[i + 1] if i + 1 < len(_st) else DUR, f, False) for i, (n, l, f) in enumerate(SHOTS_)]
if __name__ == "__main__":
    run(SHOTS, DUR)
