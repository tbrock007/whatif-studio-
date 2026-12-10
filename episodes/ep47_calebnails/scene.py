"""Ep47: What if Caleb Williams opened a nail salon inside Soldier Field during games?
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
_R = _rnd.Random(47)
BNV, BOR = (0.05, 0.09, 0.2), (0.85, 0.33, 0.06)                 # Bears navy, orange
OGR, OGD = (0.1, 0.27, 0.18), (1.0, 0.72, 0.1)
GRN, GLD, WHT_, RED_ = (0.09, 0.3, 0.2), (0.98, 0.74, 0.12), (0.97, 0.97, 0.97), (0.78, 0.08, 0.1)
BLK = (0.07, 0.07, 0.08)
_before = set(bpy.data.objects)
build_field(endzone=BNV, crowd_cols=[BNV, BOR, WHT_, BNV, (0.2, 0.2, 0.22), BOR])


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


random.seed(47)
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


def BK(n):
    return dict(football=True, helmet=BNV, helmet_stripe=BOR, jersey=BNV, trim=BOR, shorts=WHT_, socks=BNV, shoes=BLK, sleeves=True, number=n)


def OK_(n):
    return dict(football=True, helmet=OGR, helmet_stripe=OGD, jersey=OGR, trim=OGD, shorts=OGD, socks=OGR, shoes=WHT_, sleeves=True, number=n)


CALEB = BG("caleb", 1.85, BK(18), dict(skin=SKINS[3], build=1.15), FACES)
OL = [BG(f"bol{k}", 1.95, BK(n), dict(skin=SKINS[(1, 2, 0)[k]], build=1.7), ("determined", "shocked", "stare", "hyped")) for k, n in enumerate((62, 63, 71))]
LB = BG("lb", 1.9, OK_(50), dict(skin=SKINS[1], build=1.55, beard=(0.4, 0.25, 0.1), beard_style="full"), FACES)
D2 = BG("d2", 1.93, OK_(97), dict(skin=SKINS[0], build=1.7), FACES)
D3 = BG("d3", 1.88, OK_(23), dict(skin=SKINS[2], build=1.2), FACES)
KICK = BG("kicker", 1.78, OK_(3), dict(skin=SKINS[4], build=0.95), FACES)
REFH = BG("refh", 1.8, dict(jersey=WHT_, trim=BLK, pants=BLK, shoes=BLK, sleeves=True), dict(skin=SKINS[5], build=1.2, hair=(0.25, 0.2, 0.15), hair_style="short"), FACES)
COACH = BG("coach", 1.8, dict(jersey=BNV, trim=BOR, pants=(0.7, 0.62, 0.45), shoes=BLK, sleeves=True),
           dict(skin=SKINS[1], build=1.2, hair=(0.35, 0.25, 0.15), hair_style="short", glasses=True), FACES)
FAN = [BG(f"fan{k}", 1.75, dict(jersey=(BOR, BNV)[k], trim=(BNV, BOR)[k], pants=(0.25, 0.3, 0.45), shoes=WHT_, sleeves=True),
          dict(skin=SKINS[(4, 2)[k]], build=(1.4, 1.0)[k], hair=(0.3, 0.2, 0.1), hair_style="short", **(dict(beard=(0.3, 0.2, 0.1), beard_style="full") if k == 0 else {})),
          ("hyped", "shocked", "stare", "smug")) for k in range(2)]
PEOPLE = [CALEB] + OL + [LB, D2, D3, KICK, REFH, COACH] + FAN
WD.settle()


def torso_box(g):
    g.pose(0, 0, 0); WD.settle()
    Ti = g.torso.matrix_world.inverted()
    pts = [Ti @ (o.matrix_world @ Vector(c)) for o in g.torso.children if o.type == "MESH" for c in o.bound_box]
    return [min(q.x for q in pts), max(q.x for q in pts)], [min(q.y for q in pts), max(q.y for q in pts)], [min(q.z for q in pts), max(q.z for q in pts)]


(_x0, _x1), (_y0, _y1), (_z0, _z1) = torso_box(REFH)               # ref stripes: black bands down the white shirt
for k in range(5):
    x_ = lerp(_x0, _x1, (k + 0.5) / 5)
    st_ = cube((0.035, (_y1 - _y0) + 0.012, (_z1 - _z0) * 0.92), (0, 0, 0), INK)
    st_.parent = REFH.torso; st_.matrix_parent_inverse = Matrix.Identity(4); st_.location = (x_, (_y0 + _y1) / 2, (_z0 + _z1) / 2)

# ---- the goose ref in a Utah Utes shirt, with a whistle
TPL = goose_template(); REFT = goose_template("refgoose_tpl", ref=True)
REF = hero_goose(REFT, "ref_goose")
for _o in (TPL, REFT):
    _o.location = (0, -3000, -500)
UTERED = (0.75, 0.05, 0.1)
_sh = sphere(1.0, (0, 0, 0.6), M("utesshirt", UTERED), REF); _sh.scale = (0.31, 0.5, 0.3)
_col = cyl(0.11, 0.12, (0, 0.33, 0.8), M("utesshirt", UTERED), REF, 12); _col.rotation_euler = (math.radians(-35), 0, 0)
for (loc, rot, sz) in (((0.315, -0.02, 0.64), (math.pi / 2, 0, math.pi / 2), 0.18), ((-0.315, -0.02, 0.64), (math.pi / 2, 0, -math.pi / 2), 0.18),
                       ((0, 0.505, 0.62), (math.pi / 2, 0, math.pi), 0.13)):
    tx = sign_text("UTES", sz, (0.98, 0.98, 0.98), (0, 0, 0)); tx.parent = REF; tx.matrix_parent_inverse = Matrix.Identity(4)
    tx.location = loc; tx.rotation_euler = rot
WHISTLE = empty("whistle"); WHISTLE.parent = REF
_wm = M("whistlem", (0.82, 0.83, 0.86))
cyl(0.032, 0.13, (0, 0.0, 0.0), _wm, WHISTLE, 10).rotation_euler = (math.pi / 2, 0, 0)
sphere(0.045, (0, -0.02, -0.03), _wm, WHISTLE)
WHISTLE.location = (0, 0.66, 1.1)
TOOT = [cube((1.0, 1.0, 1.0), (0, -3000, -500), M("toot", (0.98, 0.98, 1.0))) for _ in range(3)]

# ================================================================ props
BALL = make_football(); BALL.location = (0, -3000, -500)
BRUSH = cyl(0.012, 0.14, (0, -3000, -500), M("brush", (0.95, 0.2, 0.5)), None, 6)
BOOK = empty("book")
cube((0.42, 0.04, 0.3), (0, 0, 0), M("bookc", (0.95, 0.35, 0.6)), BOOK)
cube((0.38, 0.045, 0.26), (0, 0.003, 0), M("bookp", (0.98, 0.98, 0.96)), BOOK)
BOOK.location = (0, -3000, -500)
_bt = sign_text("FULL", 0.07, (0.85, 0.1, 0.1), (0, 0, 0)); _bt.parent = BOOK; _bt.matrix_parent_inverse = Matrix.Identity(4)
_bt.location = (0, 0.03, 0.0); _bt.rotation_euler = (math.pi / 2, 0, math.pi)
FLYB = [cyl(0.04, 0.1, (0, -3000, -500), M("pol" + str(k % 4), [(0.95, 0.2, 0.5), (0.85, 0.1, 0.1), (0.55, 0.2, 0.85), (0.98, 0.75, 0.1)][k % 4]), None, 8) for k in range(8)]
PROPS = [BALL, BRUSH, BOOK, POW, *SMOKE, *STARS, *FLYB, *TOOT]
BASESC = {o.name: tuple(o.scale) for o in PROPS}

# ================================================================ the salon, on the fifty (everything parented so it can pop in)
SALON = empty("salon")
PINK, LILAC = M("pinktop", (0.98, 0.6, 0.75)), M("lilac", (0.72, 0.55, 0.9))
CHAIRM = M("chair", (0.95, 0.95, 0.96)); LEGM = M("tableleg", (0.75, 0.76, 0.8))


def table(at, parent):
    t_ = empty("table"); t_.parent = parent; t_.location = at
    cube((0.75, 0.72, 0.06), (0, 0, 0.75), PINK, t_)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cube((0.05, 0.05, 0.72), (sx * 0.32, sy * 0.3, 0.36), LEGM, t_)
    for k, col in enumerate([(0.95, 0.2, 0.5), (0.85, 0.1, 0.1), (0.55, 0.2, 0.85), (0.98, 0.75, 0.1), (0.3, 0.8, 0.9)]):
        cyl(0.035, 0.09, (-0.3, -0.3 + k * 0.06, 0.83), M("pol" + str(k), col), t_, 8)
        cyl(0.02, 0.05, (-0.3, -0.3 + k * 0.06, 0.9), INK, t_, 6)
    return t_


def chair(at, face, parent):
    c_ = empty("chair"); c_.parent = parent; c_.location = at; c_.rotation_euler = (0, 0, -math.radians(face))
    cube((0.5, 0.5, 0.08), (0, 0, 0.46), CHAIRM, c_)
    cube((0.5, 0.08, 0.55), (0, -0.25, 0.75), CHAIRM, c_)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cube((0.05, 0.05, 0.44), (sx * 0.2, sy * 0.2, 0.22), LEGM, c_)
    return c_


T1 = table((0, 0, 0), SALON)
T2 = table((0, 3.2, 0), SALON)
CH = {k: chair(p, f, SALON) for k, (p, f) in dict(c1=((0, -0.56, 0), 0), k1=((0, 0.46, 0), 180), c2=((0, 2.64, 0), 0), k2=((0, 3.66, 0), 180)).items()}
LAMP = empty("lamp"); LAMP.parent = T1; LAMP.location = (-0.13, 0.02, 0.78); LAMP.scale = (0.8, 0.8, 0.8)
cube((0.36, 0.3, 0.04), (0, 0, 0.2), M("lampb", (0.95, 0.95, 0.97)), LAMP)
for sx in (-1, 1):
    cube((0.04, 0.3, 0.2), (sx * 0.17, 0, 0.1), M("lampb", (0.95, 0.95, 0.97)), LAMP)
LAMPGLOW = cube((0.3, 0.26, 0.02), (0, 0, 0.17), STR.glow("uv", (0.6, 0.3, 1.0), 0.5), LAMP)
TUBC = V(1.0, -4.0)                                                 # pedicure: big chair facing +x, tub in front of it
PCH = empty("pedichair"); PCH.parent = SALON; PCH.location = (0, -4.0, 0)
cube((0.75, 0.7, 0.5), (0, 0, 0.25), M("pchair", (0.2, 0.2, 0.25)), PCH)
cube((0.2, 0.7, 0.8), (-0.33, 0, 0.85), M("pchair", (0.2, 0.2, 0.25)), PCH)
for sy in (-1, 1):
    cube((0.7, 0.12, 0.25), (0, sy * 0.36, 0.62), M("pchair", (0.2, 0.2, 0.25)), PCH)
TUB = empty("tub"); TUB.parent = SALON; TUB.location = (1.0, -4.0, 0)
cyl(0.36, 0.32, (0, 0, 0.16), M("tub", (0.97, 0.97, 0.98)), TUB, 18)
TUBW = cyl(0.31, 0.02, (0, 0, 0.31), M("water", (0.35, 0.75, 0.95)), TUB, 18)
DOORF = empty("doorframe"); DOORF.parent = SALON; DOORF.location = (-3.6, 0.0, 0)      # a door, standing alone on the field
_dfm = M("dframe", (0.98, 0.98, 0.98))
for sy in (-1, 1):
    cube((0.15, 0.12, 2.4), (0, sy * 0.68, 1.2), _dfm, DOORF)
cube((0.15, 1.5, 0.15), (0, 0, 2.45), _dfm, DOORF)
cube((0.18, 3.0, 0.7), (0, 0, 2.9), M("salonsign", (0.98, 0.45, 0.7)), DOORF)
DOORP = empty("doorpanel"); DOORP.parent = DOORF; DOORP.location = (0, -0.62, 0)
cube((0.07, 1.22, 2.3), (0, 0.61, 1.16), M("doorpink", (0.95, 0.55, 0.72)), DOORP)
sphere(0.05, (0.06, 1.1, 1.1), STEEL, DOORP)
_sn = sign_text("CALEB'S NAILS", 0.32, (1.0, 1.0, 1.0), (0, 0, 0)); _sn.parent = DOORF; _sn.matrix_parent_inverse = Matrix.Identity(4)
_sn.location = (0.1, 0, 2.86); _sn.rotation_euler = (math.pi / 2, 0, math.pi / 2)
ABOARD = empty("aboard"); ABOARD.parent = SALON; ABOARD.location = (1.6, -6.8, 0)
_ab = cube((0.06, 0.8, 1.1), (0, 0, 0.6), M("aboardm", (0.1, 0.1, 0.12)), ABOARD); _ab.rotation_euler = (0, math.radians(-12), 0)
_at = sign_text("NOW BOOKING", 0.12, (1.0, 0.6, 0.8), (0, 0, 0)); _at.parent = ABOARD; _at.matrix_parent_inverse = Matrix.Identity(4)
_at.location = (0.07, 0, 0.72); _at.rotation_euler = (math.pi / 2, math.radians(-12), math.pi / 2)
WAITB = empty("waitboard"); WAITB.parent = SALON; WAITB.location = (-1.2, 6.0, 0)
cyl(0.04, 1.6, (0, 0, 0.8), LEGM, WAITB, 6)
cube((0.06, 1.6, 0.6), (0, 0, 1.8), M("waitb", (0.98, 0.98, 0.96)), WAITB)
_wt = sign_text("WAIT: 3 QUARTERS", 0.13, (0.85, 0.1, 0.1), (0, 0, 0)); _wt.parent = WAITB; _wt.matrix_parent_inverse = Matrix.Identity(4)
_wt.location = (0.04, 0, 1.8); _wt.rotation_euler = (math.pi / 2, 0, math.pi / 2)
for k in range(5):                                                   # velvet rope for the line
    cyl(0.04, 0.9, (-1.15, 1.2 + k * 1.2, 0.45), STEEL, SALON, 8)
    if k < 4:
        r_ = cyl(0.025, 1.2, (-1.15, 1.8 + k * 1.2, 0.8), M("rope", (0.75, 0.1, 0.15)), SALON, 6); r_.rotation_euler = (math.pi / 2, 0, 0)
SALON.location = (0, 0, 0)
POPS = sorted([c for c in SALON.children], key=lambda o: (-o.location.x, o.location.y))   # pieces pop in back-to-front
POPBASE = {o.name: tuple(o.scale) for o in POPS}

SEAT_C1, SEAT_K1 = V(0, -0.56, 0.55), V(0, 0.46, 0.55)
SEAT_C2, SEAT_K2 = V(0, 2.64, 0.55), V(0, 3.66, 0.55)
QUEUE = [V(-1.75, 1.3 + k * 0.95) for k in range(7)]


# ================================================================ helpers
def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    park(*PROPS, REF)
    REF.scale = (1, 1, 1)
    for o in PROPS:
        o.scale = BASESC[o.name]; o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0)
    SALON.scale = (1, 1, 1); SALON.location = (0, 0, 0)
    T1.location = (0, 0, 0); T1.rotation_euler = (0, 0, 0); T1.hide_render = False
    for o in POPS:
        o.scale = POPBASE[o.name]
    TUB.location = (1.0, -4.0, 0); TUB.scale = (1, 1, 1)
    DOORP.rotation_euler = (0, 0, 0)
    STR.set_glow(LAMPGLOW.data.materials[0], 0.5)


def fwd(face):
    return V(math.sin(math.radians(face)), math.cos(math.radians(face)), 0)


def palm(g, side="R"):
    WD.settle(); return g.limbs[side]["hand"].matrix_world.translation.copy()


def head_pos(g):
    return head_of(g)


def face_to(a, b):
    return math.degrees(math.atan2(b.x - a.x, b.y - a.y))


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


def paint(g, seat, face, t, on=True, who=None):
    """Caleb at the table: left hand cradles the client's fingers, right hand dabs the brush on their nails"""
    s_ = math.sin(t * 9) if on else 0.0
    sit_at(g, seat, face, "determined", armL=(62, -10), elL=35, armR=(70, 12), elR=40, lean=24)
    if who is not None:
        WD.settle()
        tR = palm(who, "L") + V(0, -0.02, 0.08); tL = palm(who, "R") + V(0, -0.02, -0.04)
        k_ = (tuple(round(c, 2) for c in seat), who.root.name)
        reach(g, "L", tL, k_ + ("L",))
        reach(g, "R", tR, k_ + ("R",), dab=s_)
    hold(BRUSH, g, "R", off=(0, 0, -0.06), rot=(math.radians(150), 0, 0))


def client(g, seat, face, ex):
    """hands laid out on the middle of the table, fingers toward Caleb"""
    sit_at(g, seat, face, ex, armL=(65, 8), armR=(65, -8), elL=15, elR=15, lean=8)
    tc = V(seat.x, seat.y - 0.46, 0.8)
    reach(g, "L", tc + V(0.17, 0.02, 0.02), (tuple(round(c, 2) for c in seat), g.root.name, "cL"))
    reach(g, "R", tc + V(-0.17, 0.02, 0.02), (tuple(round(c, 2) for c in seat), g.root.name, "cR"))


def formation(t, ex="determined", caleb=True):
    """the Bears offense lined up at y=-9 (going +y), the defense across"""
    for k, g in enumerate(OL):
        stand(g, V(-0.9 + 0.9 * k, -8.0), 0, ex, crouch=0.35, lean=25, armL=(40, 10), armR=(40, 10), knL=40, knR=40)
    if caleb:
        stand(CALEB, V(0, -10.5), 0, "determined", crouch=0.15, lean=10, armL=(50, -15), armR=(50, 15), elL=60, elR=60)
        hold(BALL, CALEB, "R", off=(0, 0.03, -0.05), rot=(math.pi / 2, 0, 0))
    for g, p in ((LB, V(0, -4.8)), (D2, V(1.4, -6.8)), (D3, V(-1.5, -6.6))):
        stand(g, p, 180, "stern", crouch=0.3, lean=22, armL=(35, 10), armR=(35, 10), knL=35, knR=35)


def feet_of(g):
    """centre of the two feet (the lowest bits of each shin) in world space"""
    WD.settle()
    pts = []
    for side in ("L", "R"):
        ps = [(o.matrix_world @ Vector(c)) for o in g.limbs[side]["kn"].children_recursive if o.type == "MESH" and not o.hide_render for c in o.bound_box]
        zmin = min(q.z for q in ps)
        low = [q for q in ps if q.z < zmin + 0.08]
        pts.append(sum(low, Vector()) / len(low))
    return (pts[0] + pts[1]) / 2, pts


def tub_on_feet(fe, depth=0.14):
    """put the tub around the feet, tall enough that the water line sits `depth` above the soles"""
    c, _ = fe
    TUB.location = (c.x, c.y, 0)
    TUB.scale = (1.0, 1.0, max(1.0, (c.z + depth) / 0.32))


def toot(t, blowing, t0):
    if not blowing:
        return
    WD.settle()
    wp = WHISTLE.matrix_world @ Vector((0, 0.08, 0)); wd = (WHISTLE.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
    a_ = clamp((t - t0) / 0.3)
    for j, o in enumerate(TOOT):
        sp_ = Matrix.Rotation(math.radians((-25, 0, 25)[j]), 3, "Z") @ wd
        o.location = wp + sp_ * (0.08 + 0.4 * a_); o.rotation_euler = (0, 0, math.atan2(sp_.y, sp_.x)); o.scale = (0.1 * (1 + a_), 0.02, 0.02)


# ================================================================ shots
def s00_hook(t):
    reset(t)
    tdur, tmid = W("00_hook", "during"), W("00_hook", "mid")
    t0 = tdur - 0.1
    if t < t0:
        SALON.location = (0, -3000, -500)
        formation(t)
        u = ease(clamp(t / 2.5))
        cam(V(lerp(5.5, 4.0, u), -16.0, lerp(3.6, 2.6, u)), V(0, -6.0, 1.0), 24)
        return
    n = len(POPS)
    for k, o in enumerate(POPS):                            # each piece pops in place, back to front, with a puff
        a = (t - t0 - k * (0.9 / n)) / 0.22
        sc = 0.0 if a <= 0 else (1.0 if a >= 1 else math.sin(a * math.pi * 0.75) / math.sin(math.pi * 0.75))
        b0 = POPBASE[o.name]
        o.scale = (b0[0] * max(1e-4, sc), b0[1] * max(1e-4, sc), b0[2] * max(1e-4, sc))
        if k < len(SMOKE) and 0 <= a < 1.4:
            p_ = o.matrix_world.translation if o.parent else o.location
            SMOKE[k].location = V(p_.x, p_.y, 0.5); SMOKE[k].scale = ((0.4 + 1.2 * min(a, 1.0)) * (1.4 - a),) * 3
    if t >= tmid - 0.1:                                     # Caleb leaves the huddle and jogs to his station
        u = clamp((t - tmid + 0.1) / 1.0)
        p = V(1.2, -6.5).lerp(V(0.6, -1.5), ease(u))
        if u < 1:
            walk(CALEB, p, face_to(p, V(0.6, -1.5)), t, "hyped", run=True)
        else:
            paint(CALEB, SEAT_C1, 0, t, on=False)
    cam(V(6.4, 0.6, 2.6), V(-1.2, -0.3, 0.9), 22)


def s01_open(t):
    reset(t)
    tto, tcl, tfr = W("01_open", "timeout"), W("01_open", "client"), W("01_open", "french")
    if t < tcl - 0.25:
        formation(t, caleb=False)
        if t < tto - 0.1:
            stand(CALEB, V(0, -10.5), 0, "determined", crouch=0.15, lean=10, armL=(50, -15), armR=(50, 15), elL=60, elR=60)
            hold(BALL, CALEB, "R", off=(0, 0.03, -0.05), rot=(math.pi / 2, 0, 0))
            cam(V(4.0, -14.5, 2.0), V(0, -8.0, 1.2), 24)
        else:                                               # the T: timeout
            stand(CALEB, V(0, -10.5), 180, "stern", armL=(0, 90), elL=0, armR=(90, 0), elR=90)
            hd = head_pos(CALEB)
            cam(hd + V(1.8, -2.8, -0.3), hd + V(0, 0, -0.35), 28)
        return
    client(LB, SEAT_K1, 180, "smug" if t < tfr else "hyped")
    paint(CALEB, SEAT_C1, 0, t, who=LB)
    stand(D2, QUEUE[0], 180, "bored", armL=(10, 10), armR=(10, 10))
    if t < tfr - 0.2:
        cam(V(4.2, 0.3, 1.7), V(0, 0, 0.95), 24)
    else:                                                   # french tip, close
        cam(V(1.5, -0.15, 1.3), V(0, -0.05, 0.85), 24)


def s02_line(t):
    reset(t)
    tline, tbook, trefs, tlamp = W("02_line", "line"), W("02_line", "booking"), W("02_line", "refs"), W("02_line", "lamp")
    for k, g in enumerate((LB, D2, D3, KICK)):
        stand(g, QUEUE[k], 180 + 10 * math.sin(k), ("bored", "stare", "smug", "bored")[k], armL=(10, 10), armR=(10, 10))
    if t > tbook - 0.2:                                     # booking: phones out
        for g in (D2, D3):
            WD.settle(); g.limbs["R"]["sh"].rotation_euler = (math.radians(70), 0, 0); g.limbs["R"]["el"].rotation_euler = (math.radians(80), 0, 0)
    if t > trefs - 0.3:
        client(REFH, SEAT_K1, 180, "hyped")
        WD.settle()
        STR.set_glow(LAMPGLOW.data.materials[0], 6.0 if t > tlamp - 0.2 else 0.5)
        paint(CALEB, SEAT_C1, 0, t, who=REFH)
    else:
        client(OL[0], SEAT_K1, 180, "smug")
        paint(CALEB, SEAT_C1, 0, t, who=OL[0])
    if t < tbook + 0.6:                                     # the line, from the front of it
        cam(V(1.4, 9.5, 2.0), V(-1.5, 2.5, 1.2), 22)
    elif t < tlamp - 0.3:
        cam(V(4.0, 0.6, 1.7), V(0, 0.2, 1.0), 24)
    else:                                                   # the ref, hands under the UV lamp
        hd = head_pos(REFH)
        cam(hd + V(1.6, -0.6, 0.0), hd + V(0, -0.4, -0.4), 28)


def s03_chaos(t):
    reset(t)
    tped, tkick, tcoach, tnob = W("03_chaos", "pedicure"), W("03_chaos", "kicker"), W("03_chaos", "coach"), W("03_chaos", "nobody")
    # thighs flat on the seat, shins straight down off the front edge, both feet in the water
    KICK.set_face("hyped" if t > tkick else "bored")
    _kp = V(-0.08, -4.0, 0.64)
    KICK.pose(_kp.x, _kp.y, 90, z=0.5, legL=-88, legR=-88, knL=90, knR=90, lean=-12, armL=(20, 30), armR=(20, 30), elL=10, elR=10)
    seat_hips(KICK, _kp)
    tub_on_feet(feet_of(KICK))
    client(COACH, SEAT_K2, 180, "smug")
    paint(CALEB, SEAT_C2, 0, t, who=COACH)
    stand(REFH, V(1.1, -1.2), 200, "hyped", armL=(60, 10), armR=(60, -10), elL=40, elR=40)   # admiring his gel
    stand(D2, QUEUE[1], 180, "bored", armL=(10, 10), armR=(10, 10)); stand(D3, QUEUE[2], 180, "stare", armL=(10, 10), armR=(10, 10))
    if t < tkick - 0.2:                                     # the fifty yard line, halftime
        cam(V(7.5, -3.5, 3.6), V(0, -0.5, 0.6), 22)
    elif t < tcoach - 0.2:                                  # the kicker, feet in the tub
        cam(V(3.2, -2.4, 1.5), V(0.4, -4.0, 0.6), 26)
    elif t < tnob - 0.2:                                    # the coach, acrylics
        cam(V(3.0, 3.5, 1.7), V(0, 3.2, 0.95), 26)
    else:                                                   # nobody is playing football: wide, empty field
        cam(V(9.0, -9.0, 5.0), V(0, 0.5, 0.5), 22)


def s04_fans(t):
    reset(t)
    tfans, twait, tbooked = W("04_fans", "fans"), W("04_fans", "wait"), W("04_fans", "booked")
    line = (LB, D2, D3, KICK, REFH)
    for k, g in enumerate(line):
        stand(g, QUEUE[k], 180, ("bored", "stare", "sad", "bored", "smug")[k], armL=(10, 10), armR=(10, 10))
    for k, g in enumerate(FAN):                             # fans down out of the stands to the back of the line
        tgt = QUEUE[5 + k]
        u = clamp((t - tfans + 0.3 - 0.4 * k) / 2.2)
        p = V(-7.0 - 1.5 * k, 9.0 + 1.5 * k).lerp(tgt, ease(u))
        if u < 1:
            walk(g, p, face_to(p, tgt), t, "hyped", run=True)
        else:
            stand(g, tgt, 180, "stare", armL=(10, 10), armR=(10, 10))
    client(COACH, SEAT_K1, 180, "smug")
    if t < tbooked - 0.2:
        paint(CALEB, SEAT_C1, 0, t, who=COACH)
    else:                                                   # Caleb shows us the book: FULL
        stand(CALEB, V(1.0, -1.3), 120, "smug", armL=(45, -20), elL=70, armR=(45, 20), elR=70)
        WD.settle()
        hL = palm(CALEB, "L"); hR = palm(CALEB, "R")
        BOOK.location = (hL + hR) / 2 + V(0, 0, 0.05); BOOK.rotation_euler = (0, 0, -math.radians(120) + math.pi)
    if t < twait - 0.2:
        cam(V(4.0, 14.0, 3.2), V(-5.0, 6.0, 1.0), 22)
    elif t < tbooked - 0.2:                                 # the wait board and the line
        cam(V(3.2, 8.5, 1.9), V(-1.2, 4.5, 1.3), 24)
    else:
        hd = head_pos(CALEB)
        cam(hd + V(2.2, -1.0, -0.2), hd + V(0, 0, -0.35), 28)


GOOSE_IN = V(-2.3, 0.0)


def goose_scene(t, door_t, enter_t):
    a = clamp((t - door_t + 0.15) / 0.25)
    DOORP.rotation_euler = (0, 0, -math.radians(105) * ease(a))
    impact(t, door_t, V(-3.4, 0.0, 1.2), 1.2)
    u = clamp((t - enter_t) / 1.2)
    gp = V(-3.75, 0.0).lerp(GOOSE_IN, ease(u))
    return gp, u


def s05_goose(t):
    reset(t)
    tdoor, tgo, tutah, twh, tshut = (W("05_goose", "door"), W("05_goose", "goose"), W("05_goose", "utah"), W("05_goose", "whistle"),
                                    W("05_goose", "shuts"))
    gp, u = goose_scene(t, tdoor + 0.2, tdoor + 0.35)
    blowing = (twh - 0.05 < t < twh + 0.45) or (tshut < t < tshut + 0.5)
    tb = twh - 0.05 if t < tshut else tshut
    waddle(REF, t, gp.x, gp.y, 90, speed=0.5 if u < 1 else 0.0, s=1.4, honk=blowing or (tutah < t < tutah + 0.5))
    if t < tdoor + 0.35:                                    # behind the closed door: nobody sees him until it bursts
        REF.location = (0, -3000, -500)
    WHISTLE.scale = (1.15, 1.0, 1.15) if blowing else (1.0, 1.0, 1.0)
    toot(t, blowing, tb)
    froze = t > tdoor + 0.3
    ex = "shocked" if froze else None
    for k, g in enumerate((D2, D3, KICK, FAN[0], FAN[1])):
        stand(g, QUEUE[k + 1], face_to(QUEUE[k + 1], gp) if froze else 180, ex or "bored", armL=(10, 10), armR=(10, 10))
    if froze:
        stand(CALEB, V(0.6, -1.4), face_to(V(0.6, -1.4), gp), "scared", armL=(40, 30), armR=(40, 30), elL=60, elR=60)
        hold(BRUSH, CALEB, "R", off=(0, 0, -0.06))
        stand(LB, V(0.6, 1.4), face_to(V(0.6, 1.4), gp), "scared", armL=(70, 10), armR=(70, -10), elL=20, elR=20)
    else:
        client(LB, SEAT_K1, 180, "smug")
        paint(CALEB, SEAT_C1, 0, t, who=LB)
    if t < tgo - 0.2:                                       # the door
        cam(V(1.5, 0.4, 1.7), V(-3.6, 0.0, 1.4), 24, amp=0.04 if t > tdoor + 0.2 else 0.0, t=t)
    elif t < twh - 0.3:                                     # it's the goose ref. in a Utes shirt.
        cam(gp + V(2.4, -0.5, 1.0), gp + V(0, 0, 0.95), 28)
    else:                                                   # shut it down
        cam(gp + V(2.4, 2.4, 1.5), gp + V(0.2, -0.1, 0.95), 24, amp=0.04 if blowing else 0.0, t=t)


def s06_end(t):
    reset(t)
    tflip, tev, tsits, tped = W("06_end", "flips"), W("06_end", "everybody"), W("06_end", "sits"), W("06_end", "pedicure")
    DOORP.rotation_euler = (0, 0, -math.radians(105))
    if t < tsits - 0.2:
        gp = GOOSE_IN + V(1.0, -0.2)
        waddle(REF, t, gp.x, gp.y, 90, speed=0.0, s=1.4, honk=tflip - 0.1 < t < tflip + 0.4)
        if t > tflip:                                       # the polish table goes flying
            a = t - tflip
            q = WD.ball_arc(V(0, 0, 0), V(3.5, 2.5, 0), clamp(a / 0.9), 2.5)
            T1.location = q; T1.rotation_euler = (a * 7, a * 3, a * 2) if a < 0.9 else (math.pi, 0, 1.5)
            for k, o in enumerate(FLYB):
                ang = k * TAU / len(FLYB)
                b = min(a, 1.0)
                o.location = V(0.27, 0, 0.85) + V(math.cos(ang) * 2.5 * b, math.sin(ang) * 2.5 * b, max(0.05, 3.5 * b - 4.9 * b * b))
                o.rotation_euler = (b * 9, b * 5, k)
            impact(t, tflip, V(0.3, 0, 1.0), 1.1)
        runners = (CALEB, LB, D2, D3, KICK, REFH, FAN[0], FAN[1])
        for k, g in enumerate(runners):
            home = V(-2.0 + 0.6 * k, -1.5 + 0.4 * (k % 3))
            if t < tev - 0.1:
                stand(g, home, face_to(home, gp), "scared", armL=(20, 20), armR=(20, 20))
            else:                                           # everybody back on the field, sprinting
                a = t - tev + 0.1
                p = home + V(0.4 * (k - 3), 7.0 * a)
                walk(g, p, 0, t + k * 0.3, "scared", run=True)
        if t < tev - 0.1:
            cam(V(4.6, -3.4, 1.8), V(0, 0, 0.9), 22, amp=0.04 if t > tflip else 0.0, t=t)
        else:
            cam(V(5.5, -6.0, 2.6), V(0, 4.0, 1.0), 22)
        return
    # he sits down in the pedicure chair, webbed feet in the tub, and Caleb kneels at the tub
    waddle(REF, t, 0.6, -4.0, 90, speed=0.0, s=1.4, z=0.42, honk=tped < t < tped + 0.4)
    WD.settle()
    MW = REF.matrix_world
    fL, fR = MW @ Vector((-0.08, 0.06, 0.01)), MW @ Vector((0.08, 0.06, 0.01))
    fc = (fL + fR) / 2
    TUB.location = (fc.x, fc.y, 0); TUB.scale = (1.0, 1.0, (fc.z + 0.12) / 0.32)   # tall enough that the water covers his feet
    k_ = math.sin(t * 8)
    CALEB.set_face("sad")
    CALEB.pose(fc.x + 0.52, fc.y, 270, legL=-80, legR=10, knL=90, knR=100, crouch=0.35, lean=48)
    WD.settle()
    reach(CALEB, "L", fL + V(0, 0, 0.12), ("pedi", "L"))
    reach(CALEB, "R", fR + V(0, 0, 0.16), ("pedi", "R"), dab=k_)
    hold(BRUSH, CALEB, "R", off=(0, 0, -0.06), rot=(math.radians(150), 0, 0))
    if t < tped - 0.2:
        cam(V(3.6, -1.2, 1.6), V(0.8, -4.0, 0.8), 26)
    else:
        cam(V(-0.2, -0.9, 1.6), V(0.9, -4.0, 1.0), 26)


SHOTS_ = [("s00_hook", None, s00_hook), ("s01_open", "01_open", s01_open), ("s02_line", "02_line", s02_line),
          ("s03_chaos", "03_chaos", s03_chaos), ("s04_fans", "04_fans", s04_fans), ("s05_goose", "05_goose", s05_goose),
          ("s06_end", "06_end", s06_end)]
_st = [0.0 if l is None else L(l) - 0.12 for n, l, f in SHOTS_]
SHOTS = [(n, _st[i], _st[i + 1] if i + 1 < len(_st) else DUR, f, False) for i, (n, l, f) in enumerate(SHOTS_)]
if __name__ == "__main__":
    run(SHOTS, DUR)
