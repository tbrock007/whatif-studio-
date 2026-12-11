"""Ep48: What if Brock Purdy overslept on Super Bowl Sunday?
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
_R = _rnd.Random(48)
NRED, NGLD = (0.7, 0.05, 0.07), (0.78, 0.6, 0.25)                # 49ers red, gold
OGR, OGD = (0.1, 0.27, 0.18), (1.0, 0.72, 0.1)                   # Green Bay-ish green, gold
OPP1, OPP2 = (0.15, 0.2, 0.3), (0.9, 0.9, 0.92)
GRN, GLD, WHT_, RED_ = (0.09, 0.3, 0.2), (0.98, 0.74, 0.12), (0.97, 0.97, 0.97), (0.78, 0.08, 0.1)
BLK = (0.07, 0.07, 0.08)
_before = set(bpy.data.objects)
build_field(endzone=NRED, crowd_cols=[NRED, NGLD, WHT_, NRED, (0.2, 0.2, 0.22), NGLD])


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


random.seed(48)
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


def NK(n):
    return dict(football=True, helmet=NGLD, helmet_stripe=NRED, jersey=NRED, trim=NGLD, shorts=NGLD, socks=NRED, shoes=BLK, sleeves=True, number=n)


def OK_(n):
    return dict(football=True, helmet=OPP1, helmet_stripe=OPP2, jersey=OPP2, trim=OPP1, shorts=OPP1, socks=OPP1, shoes=BLK, sleeves=True, number=n)


PJ = (0.55, 0.72, 0.96); CROC = (0.45, 0.88, 0.25)
PURDY = BG("purdy", 1.85, dict(jersey=PJ, trim=(0.97, 0.97, 0.97), pants=PJ, shoes=CROC, sleeves=True),
           dict(skin=SKINS[1], build=1.1, hair=(0.82, 0.66, 0.38), hair_style="short"), FACES)
TM = [BG(f"tm{k}", 1.95, NK(n), dict(skin=SKINS[(0, 2, 3)[k]], build=1.6), ("hyped", "shocked", "determined", "stare")) for k, n in enumerate((69, 75, 85))]
OPP = [BG(f"op{k}", 1.9, OK_(n), dict(skin=SKINS[(1, 0)[k]], build=1.5), ("determined", "shocked", "flop", "stare")) for k, n in enumerate((54, 24))]
CHZ = [BG(f"chz{k}", 1.78, dict(jersey=(OGR, OGD, OGR)[k], trim=(OGD, OGR, OGD)[k], pants=(0.25, 0.3, 0.45), shoes=(0.3, 0.2, 0.1), sleeves=True),
          dict(skin=SKINS[(4, 1, 5)[k]], build=(1.5, 1.1, 1.3)[k], hair=(0.4, 0.3, 0.2), hair_style="short"), ("stare", "bored", "shocked", "smug"))
       for k in range(3)]
PEOPLE = [PURDY] + TM + OPP + CHZ
WD.settle()
_cheese = M("cheese", (1.0, 0.8, 0.15)); _hole = M("cheesehole", (0.85, 0.62, 0.08))


def wedge(name, w, d, h, mat):
    """a cheese wedge: triangle cross-section in y-z (flat base, peak up), extruded along x"""
    me = bpy.data.meshes.new(name)
    v = [(-w / 2, -d / 2, 0), (-w / 2, d / 2, 0), (-w / 2, -d * 0.1, h), (w / 2, -d / 2, 0), (w / 2, d / 2, 0), (w / 2, -d * 0.1, h)]
    f = [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]
    me.from_pydata(v, [], f); me.update(); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    return o


def head_top(g):
    WD.settle()
    ps = [(o.matrix_world @ Vector(c)) for o in [g.head] + list(g.head.children_recursive) if o.type == "MESH" and not o.hide_render for c in o.bound_box]
    return Vector((sum(q.x for q in ps) / len(ps), sum(q.y for q in ps) / len(ps), max(q.z for q in ps))), max(q.x for q in ps) - min(q.x for q in ps)


for k, g in enumerate(CHZ):                                         # cheesehead hats, fitted to each head and riding on it
    g.pose(0, 0, 0); WD.settle()
    top, wid = head_top(g)
    w_ = wedge(f"cheesehat{k}", wid * 1.15, wid * 0.95, wid * 0.55, _cheese)
    w_.location = top - Vector((0, 0, wid * 0.12))
    for j in range(3):
        sphere(0.03, (wid * (0.3 * (j - 1)), -wid * 0.3, wid * 0.12 + 0.03 * j), _hole, w_)
    WD.settle()
    mw = w_.matrix_world.copy(); w_.parent = g.head; w_.matrix_parent_inverse = g.head.matrix_world.inverted(); w_.matrix_world = mw

# ---- the raccoon (Uber driver)
RAC = empty("raccoon")
_rg, _rd, _rl = M("racg", (0.5, 0.5, 0.53)), M("racd", (0.1, 0.1, 0.12)), M("racl", (0.82, 0.82, 0.84))
_b = sphere(1.0, (0, 0, 0.3), _rg, RAC); _b.scale = (0.2, 0.18, 0.28)
sphere(0.16, (0, 0.05, 0.64), _rg, RAC)
cube((0.3, 0.06, 0.07), (0, 0.18, 0.66), _rd, RAC)
for sx in (-1, 1):
    sphere(0.03, (sx * 0.06, 0.21, 0.665), WHT, RAC); sphere(0.016, (sx * 0.06, 0.235, 0.665), INK, RAC)
    cyl(0.05, 0.1, (sx * 0.1, 0.03, 0.8), _rg, RAC, 6)
    sphere(0.05, (sx * 0.14, 0.4, 0.72), _rd, RAC)                                       # little black paws up on the wheel
    a_ = cyl(0.035, 0.36, (sx * 0.15, 0.24, 0.6), _rg, RAC, 6); a_.rotation_euler = (math.radians(-50), 0, 0)
sphere(0.07, (0, 0.2, 0.58), _rl, RAC); sphere(0.025, (0, 0.27, 0.6), INK, RAC)
for k in range(5):
    c_ = cyl(0.07, 0.12, (0, -0.2 - 0.11 * k, 0.15 + 0.03 * k), (_rg, _rd)[k % 2], RAC, 8); c_.rotation_euler = (math.radians(70), 0, 0)
cyl(0.14, 0.05, (0, 0.04, 0.79), M("raccap", (0.1, 0.1, 0.1)), RAC, 10)
RAC.location = (0, -3000, -500)

# ---- goose cop
TPL = goose_template(); COP = hero_goose(TPL, "cop_goose")
TPL.location = (0, -3000, -500)
_navy = M("copnavy", (0.08, 0.1, 0.25))
CAP = empty("copcap"); CAP.parent = COP; CAP.location = (0, 0.42, 1.3)
cyl(0.125, 0.09, (0, 0, 0.0), _navy, CAP, 12); cube((0.2, 0.12, 0.02), (0, 0.13, -0.035), _navy, CAP); cube((0.255, 0.255, 0.025), (0, 0, -0.04), M("capband", (0.05, 0.05, 0.08)), CAP)
sphere(0.03, (0, 0.13, 0.03), M("badge", (0.95, 0.8, 0.2)), CAP)
_bd = cube((0.08, 0.02, 0.1), (0, 0.42, 0.78), M("badge", (0.95, 0.8, 0.2)), COP)
TICKET = cube((0.12, 0.01, 0.2), (0, -3000, -500), M("ticket", (0.98, 0.98, 0.95)))
COP.location = (0, -3000, -500)

# ================================================================ props
BALL = make_football(); BALL.location = (0, -3000, -500)
ZZ = [sign_text("Z", 0.22, (0.2, 0.3, 0.9), (0, -3000, -500)) for _ in range(3)]
SNOWF = [ico(f"flake{k}", 0.035, (0, -3000, -500), M("flake", (0.99, 0.99, 1.0)), None, 1) for k in range(90)]
SPRAY = [ico(f"spray{k}", 0.22, (0, -3000, -500), M("spray", (0.97, 0.98, 1.0)), None, 1) for k in range(14)]
BOARDS = [cube((_R.uniform(0.6, 1.4), 0.08, _R.uniform(0.5, 1.0)), (0, -3000, -500), M("bboard", (0.95, 0.85, 0.2))) for _ in range(8)]
PROPS = [BALL, TICKET, POW, *SMOKE, *STARS, *ZZ, *SNOWF, *SPRAY, *BOARDS]
BASESC = {o.name: tuple(o.scale) for o in PROPS}

# ================================================================ sets
# --- bedroom at x=300 (diorama: back wall +y, left wall -x, camera from -y)
BRX, BRY = 300.0, 0.0
BB_ = STR.Batch("bedroom")
BB_.box((7, 6, 0.1), (BRX, BRY + 1.0, -0.05), M("wood", (0.62, 0.45, 0.3)))
BB_.box((7, 0.2, 3.4), (BRX, BRY + 4.0, 1.7), M("wall", (0.86, 0.82, 0.72)))
BB_.box((0.2, 6, 3.4), (BRX - 3.5, BRY + 1.0, 1.7), M("wall", (0.86, 0.82, 0.72)))
BB_.box((1.6, 0.06, 1.2), (BRX + 1.4, BRY + 3.88, 1.9), M("window", (0.7, 0.88, 1.0)))
BB_.box((1.8, 0.08, 0.1), (BRX + 1.4, BRY + 3.86, 1.9), M("wframe", (0.97, 0.97, 0.97)))
BB_.box((0.1, 0.08, 1.3), (BRX + 1.4, BRY + 3.86, 1.9), M("wframe", (0.97, 0.97, 0.97)))
BB_.box((2.2, 1.5, 0.45), (BRX - 0.9, BRY + 2.2, 0.22), M("bedframe", (0.45, 0.3, 0.2)))          # bed along x, head at -x
BB_.box((2.1, 1.45, 0.18), (BRX - 0.9, BRY + 2.2, 0.54), M("mattress", (0.97, 0.97, 0.97)))
BB_.box((1.4, 1.5, 0.1), (BRX - 0.5, BRY + 2.2, 0.66), M("blanket", (0.85, 0.15, 0.2)))
BB_.box((0.45, 0.9, 0.14), (BRX - 1.75, BRY + 2.2, 0.68), M("pillow", (0.98, 0.98, 1.0)))
BB_.box((0.12, 1.6, 1.1), (BRX - 2.05, BRY + 2.2, 0.55), M("bedframe", (0.45, 0.3, 0.2)))
BB_.box((0.55, 0.5, 0.6), (BRX - 2.0, BRY + 0.95, 0.3), M("nstand", (0.55, 0.38, 0.25)))      # nightstand + clock
BB_.box((0.34, 0.16, 0.18), (BRX - 2.0, BRY + 0.95, 0.69), M("clockb", (0.08, 0.08, 0.09)))
BB_.box((1.2, 0.06, 1.6), (BRX - 1.0, BRY + 3.88, 2.0), M("poster", (0.7, 0.05, 0.07)))
BEDROOM = BB_.done()
CLOCKT = sign_text("4:00", 0.09, (1.0, 0.1, 0.1), (BRX - 2.0, BRY + 0.865, 0.665))
_pt = sign_text("FOOTBALL", 0.17, (0.95, 0.8, 0.3), (BRX - 1.0, BRY + 3.84, 2.0))
CLOCK_AT = V(BRX - 2.0, BRY + 0.86, 0.69)

# --- the road at x=500, along +y (Uber stretch, then snowy plow stretch further up)
HX, HY = 500.0, 0.0
RB_ = STR.Batch("road")
RB_.box((60, 900, 0.2), (HX, HY + 400, -0.12), M("roadgrass", (0.35, 0.55, 0.3)))
RB_.box((9, 900, 0.1), (HX, HY + 400, -0.02), M("asphalt2", (0.22, 0.22, 0.24)))
for j in range(0, 225):
    RB_.box((0.15, 2.0, 0.01), (HX, HY + j * 4.0, 0.035), M("laneline2", (0.98, 0.98, 0.95)))
for k in range(60):                                                  # trees along the Uber stretch
    x_ = HX + _R.choice((-1, 1)) * _R.uniform(7, 16); y_ = HY + _R.uniform(-10, 300)
    RB_.cyl(0.15, 1.2, (x_, y_, 0.6), M("trunk", (0.45, 0.3, 0.18)), seg=6)
    RB_.ico(_R.uniform(0.9, 1.5), (x_, y_, 1.9), M("leaf", (0.25, 0.6, 0.25)))
RB_.box((60, 520, 0.05), (HX, HY + 620, 0.0), M("snowground", (0.95, 0.96, 0.99)))          # snowy from y=360 on
for sx in (-1, 1):
    for j in range(0, 130):
        RB_.box((1.4, 3.8, _R.uniform(0.4, 0.9)), (HX + sx * 5.4, HY + 370 + j * 4.0, 0.3), M("snowbank", (0.97, 0.98, 1.0)))
for k in range(70):
    x_ = HX + _R.choice((-1, 1)) * _R.uniform(8, 20); y_ = HY + _R.uniform(370, 880)
    RB_.cyl(0.9, 2.6, (x_, y_, 1.3), M("pine", (0.12, 0.38, 0.22)), seg=6, r2=0.05)
    RB_.cyl(0.92, 0.3, (x_, y_, 2.2), M("snowcap", (0.97, 0.98, 1.0)), seg=6, r2=0.4)
ROAD = RB_.done()
BILLY = HY + 470.0                                                    # the billboard he takes out
BILL = empty("billboard"); BILL.location = (HX + 5.3, BILLY, 0)
for sy in (-1, 1):
    cyl(0.1, 3.0, (0, sy * 1.5, 1.5), M("bpole", (0.4, 0.4, 0.42)), BILL, 6)
cube((0.2, 4.4, 2.0), (0, 0, 3.6), M("bboard", (0.95, 0.85, 0.2)), BILL)
_bt = sign_text("EAT CHEESE", 0.55, (0.1, 0.27, 0.18), (0, 0, 0)); _bt.parent = BILL; _bt.matrix_parent_inverse = Matrix.Identity(4)
_bt.location = (-0.11, 0, 3.55); _bt.rotation_euler = (math.pi / 2, 0, -math.pi / 2)

# --- Green Bay at x=700: snow lot outside a stadium wall
GX, GY = 700.0, 0.0
GB_ = STR.Batch("greenbay")
GB_.box((80, 80, 0.2), (GX, GY, -0.1), M("snowlot", (0.95, 0.96, 0.99)))
GB_.box((60, 1.0, 9.0), (GX, GY + 14, 4.5), M("gbwall", OGR))
GB_.box((60, 1.05, 0.8), (GX, GY + 14, 7.6), M("gbband", OGD))
for k in range(9):
    GB_.box((2.4, 1.1, 3.2), (GX - 20 + k * 5.0, GY + 13.9, 1.6), M("gbgate", (0.15, 0.15, 0.17)))
for k in range(16):
    GB_.box((_R.uniform(2, 5), _R.uniform(1.5, 4), _R.uniform(0.3, 0.9)), (GX + _R.uniform(-25, 25), GY + _R.uniform(-15, 10), 0.2), M("drift", (0.98, 0.98, 1.0)))
GREENBAY = GB_.done()
_gbs = sign_text("GREEN BAY", 1.5, (1.0, 0.8, 0.15), (GX, GY + 13.45, 5.2))
PLOW_PARK = V(GX + 6.5, GY + 2.0)

# ================================================================ vehicles
UBER = STR.Car("uber", "sedan", color=(0.12, 0.12, 0.14), roof=False)       # open top: you can see right in
_uw = STR.wheel(UBER)
for _o in [_uw] + list(_uw.children_recursive):                       # replaced by a cleaner raccoon-sized wheel below
    _o.hide_render = True
_sx, _sy, _sz = UBER.seat
_wm, _hm = M("swheel", (0.08, 0.08, 0.09)), M("swhub", (0.55, 0.56, 0.6))
UWHEEL = empty("uwheel"); UWHEEL.parent = UBER.root
UWHEEL.location = (_sx, _sy + 0.42, _sz + 0.5); UWHEEL.rotation_euler = (math.radians(60), 0, 0)   # faces the driver, top tipped back
bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.02, major_segments=28, minor_segments=8)
_ring = bpy.context.active_object; _ring.name = "uwheel_ring"; _ring.data.materials.append(_wm); _ring.parent = UWHEEL
cyl(0.04, 0.04, (0, 0, 0), _hm, UWHEEL, 12)
for _a in (90, 210, 330):                                             # three spokes
    _sp = cube((0.16, 0.025, 0.015), (0.08 * math.cos(math.radians(_a)), 0.08 * math.sin(math.radians(_a)), 0), _wm, UWHEEL)
    _sp.rotation_euler = (0, 0, math.radians(_a))
_col = cyl(0.022, 0.4, (0, 0, -0.2), _wm, UWHEEL, 8)                   # column runs from the hub into the dash
RAC.parent = UBER.root; RAC.matrix_parent_inverse = Matrix.Identity(4)
RAC.location = (_sx, _sy - 0.04, _sz + 0.05); RAC.rotation_euler = (0, 0, 0)
cube((0.42, 0.42, 0.14), (_sx, _sy - 0.02, _sz + 0.0), M("booster", (0.2, 0.45, 0.9)), UBER.root)   # booster seat


def _limb(parent, a, b, r, mat):
    """a cylinder from a to b (parent-local)"""
    d = b - a
    o = cyl(r, d.length, (0, 0, 0), mat, parent, 8)
    o.location = (a + b) / 2
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return o


WD.settle()
_Wm = UWHEEL.matrix_local                                               # paws at ten and two on the rim, arms from the shoulders
for _side in (-1, 1):
    a_ = math.radians(52)
    paw = _Wm @ Vector((_side * 0.16 * math.sin(a_), 0.16 * math.cos(a_), 0.0))
    sh = Vector(RAC.location) + Vector((_side * 0.15, 0.1, 0.5))
    _limb(UBER.root, sh, paw, 0.035, _rg)
    sphere(0.045, paw, _rd, UBER.root)
for _o in list(RAC.children):                                         # drop the old hands-and-arms that were built for the old wheel
    if _o.type == "MESH" and _o.location.y > 0.2 and _o.location.z < 0.8 and _o.location.z > 0.45 and abs(_o.location.x) > 0.1:
        _o.hide_render = True
PLOW = STR.Car("plow", "truck", color=(0.95, 0.5, 0.08))
STR.wheel(PLOW)
_bl = empty("blade"); _bl.parent = PLOW.root; _bl.location = (0, PLOW.L / 2 + 0.55, 0)
b_ = cube((2.9, 0.15, 0.95), (0, 0, 0.5), M("blade", (0.98, 0.8, 0.1)), _bl); b_.rotation_euler = (math.radians(-15), 0, math.radians(-12))
PLOWLIGHT = cube((1.0, 0.25, 0.15), (0, -0.6, 2.35), STR.glow("amber", (1.0, 0.6, 0.05), 3.0), PLOW.root)
COPCAR = STR.Car("copcar", "sedan", color=(0.08, 0.08, 0.1))
for sx in (-1, 1):
    cube((0.06, 1.6, 0.35), (sx * COPCAR.W * 0.505, 0.0, 0.62), M("copwhite", (0.97, 0.97, 0.97)), COPCAR.root)
LBR = cube((0.5, 0.25, 0.14), (-0.27, -0.15, 1.6), STR.glow("lbr", (1.0, 0.05, 0.05), 4.0), COPCAR.root)
LBB = cube((0.5, 0.25, 0.14), (0.27, -0.15, 1.6), STR.glow("lbb", (0.1, 0.3, 1.0), 4.0), COPCAR.root)
CARS = [UBER, PLOW, COPCAR]
_K = STR.CAR_KINDS
CAR_DIMS = {k: (_K[k][3][0], _K[k][3][1], _K[k][5] + _K[k][2] + _K[k][3][1]) for k in ("sedan", "truck")}   # cabin length, cabin height, roof underside z

# --- the inflatable tunnel at the +y end of the Super Bowl field, mouth facing -y
TUN = empty("tunnel"); TUN.location = (0, ENDY + 1.0, 0)
_tr, _tg = M("tunred", NRED), M("tungold", NGLD)
for sx in (-1, 1):
    cube((0.6, 5.0, 3.0), (sx * 1.8, 2.5, 1.5), _tr, TUN)
    cyl(0.32, 3.1, (sx * 1.8, 0.0, 1.55), _tg, TUN, 12)
cube((4.2, 5.0, 0.6), (0, 2.5, 3.2), _tr, TUN)
c_ = cyl(0.32, 4.2, (0, 0.0, 3.25), _tg, TUN, 12); c_.rotation_euler = (0, math.pi / 2, 0)
cube((3.0, 0.1, 3.0), (0, 4.9, 1.5), M("tundark", (0.05, 0.05, 0.06)), TUN)
_ts = sign_text("SUPER BOWL", 0.42, (1.0, 1.0, 1.0), (0, 0, 0)); _ts.parent = TUN; _ts.matrix_parent_inverse = Matrix.Identity(4)
_ts.location = (0, -0.34, 3.25); _ts.rotation_euler = (math.pi / 2, 0, 0)


# ================================================================ helpers
def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    park(*PROPS, COP)
    for o in PROPS:
        o.scale = BASESC[o.name]; o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0)
    for c in CARS:
        c.root.location = (0, -3000, -500)
    BILL.rotation_euler = (0, 0, 0); BILL.location = (HX + 5.3, BILLY, 0)
    CLOCKT.location = (BRX - 2.0, BRY + 0.865, 0.665)


def fwd(face):
    return V(math.sin(math.radians(face)), math.cos(math.radians(face)), 0)


def face_to(a, b):
    return math.degrees(math.atan2(b.x - a.x, b.y - a.y))


def head_pos(g):
    return head_of(g)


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


def snowfall(t, c, w=9.0, h=6.0, d=9.0):
    """flakes falling in a box around c, looping"""
    for k, o in enumerate(SNOWF):
        rx = ((k * 37) % 100) / 100 - 0.5; ry = ((k * 61) % 100) / 100 - 0.5
        z = h - ((t * 1.3 + k * 0.137) % 1.0) * h
        o.location = c + V(rx * w + 0.3 * math.sin(t * 2 + k), ry * d, z)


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


def zzz(t, p):
    for k, o in enumerate(ZZ):
        a = (t * 0.6 + k / 3) % 1.0
        o.location = p + V(0.15 * k + 0.3 * a, 0.2 * a, 0.2 + 0.9 * a); o.scale = (0.6 + 0.8 * a,) * 3
        o.rotation_euler = (math.pi / 2, 0, 0.3)


# ================================================================ shots
def s00_hook(t):
    reset(t)
    tk = W("00_hook", "kickoff")
    in_bed(PURDY, "flop")                                           # asleep on his back
    zzz(t, head_pos(PURDY))
    if t < tk - 0.2:
        u = ease(clamp(t / 3.0))
        cam(V(BRX + lerp(2.6, 1.4, u), BRY - lerp(3.5, 2.6, u), lerp(2.4, 1.9, u)), V(BRX - 1.2, BRY + 2.2, 0.8), 24)
    else:                                                    # the clock: 4:00. kickoff is 4:30.
        cam(CLOCK_AT + V(0.15, -0.7, 0.12), CLOCK_AT, 30)


def s01_wake(t):
    reset(t)
    teye, tclock, tfuck, tfall = W("01_wake", "eye"), W("01_wake", "clock"), W("01_wake", "fuck"), W("01_wake", "falls")
    if t < tfuck - 0.15:
        in_bed(PURDY, "flop")
        if t > teye:
            one_eye(PURDY)                                          # just the one eye
        if t < teye:
            zzz(t, head_pos(PURDY))
        if t < tclock - 0.2:
            hd = head_pos(PURDY)
            cam(hd + V(0.35, -0.25, 1.25), hd, 30)                   # straight down onto his face: eyes snap open
        else:
            cam(CLOCK_AT + V(0.15, -0.65, 0.1), CLOCK_AT, 30)
    elif t < tfall - 0.1:                                    # OH FUCK: bolt upright
        sit_at(PURDY, V(BRX - 1.25, BRY + 2.2, 0.7), 90, "shocked", armL=(150, 30), armR=(150, -30), elL=20, elR=20, legs=-88)
        hd = head_pos(PURDY)
        cam(hd + V(1.4, -1.6, 0.2), hd + V(0, 0, -0.2), 26, amp=0.04, t=t)
    else:                                                    # off the side, face down on the floor
        a = clamp((t - tfall + 0.1) / 0.35)
        if a < 1:
            sit_at(PURDY, V(BRX - 1.25, BRY + lerp(2.2, 1.2, a), lerp(0.7, 0.3, a)), 90, "scared", armL=(150, 30), armR=(150, -30), legs=-88, lean=-40 * a)
        else:
            lie(PURDY, BRX - 1.0, BRY + 0.9, 90, "flop", arms=(170, 30))
            ko_stars(t, head_pos(PURDY))
        impact(t, tfall + 0.25, V(BRX - 0.8, BRY + 0.9, 0.3), 1.0)
        cam(V(BRX + 1.8, BRY - 2.4, 1.8), V(BRX - 0.9, BRY + 1.2, 0.4), 24)


def s02_uber(t):
    reset(t)
    tcall, trac, twrong = W("02_uber", "calls"), W("02_uber", "raccoon"), W("02_uber", "wrong")
    if t < tcall + 0.6:                                     # still in the bedroom: phone to his ear, sprinting for the door
        stand(PURDY, V(BRX + 0.5, BRY + 1.0), 120, "scared", armR=(150, 20), elR=140, armL=(30, 20))
        cam(V(BRX + 2.8, BRY - 2.6, 1.7), V(BRX + 0.3, BRY + 1.0, 1.0), 24)
        return
    y = HY + 20 + (t - tcall) * 22.0
    UBER.drive(HX - 2.0, y, 0, dist=y)
    WD.settle()
    sp = UBER.world_seat()
    seat_side(PURDY, UBER, 1, "scared" if t < twrong else "shocked", armL=(40, 40), armR=(40, -40), elL=50, elR=50)
    if t < trac - 0.3:                                      # the car pulls up the road
        cam(V(HX + 4.5, y + 7.0, 1.4), V(HX - 2.0, y, 1.0), 24)
    elif t < twrong - 0.2:                                  # the driver: a fucking raccoon
        cam(sp + V(-0.6, 1.05, 2.55), sp + V(0.28, 0.0, 0.42), 26)       # from above the open top: raccoon at the wheel, Purdy beside him
    else:
        cam(V(HX + 5.0, y - 3.0, 2.0), V(HX - 2.0, y + 2.0, 1.0), 24)


def s03_greenbay(t):
    reset(t)
    tbliz, tstate, tchz = W("03_greenbay", "blizzard"), W("03_greenbay", "state"), W("03_greenbay", "cheeseheads")
    UBER.drive(GX - 3.0, GY + 1.0, 90, dist=0)
    WD.settle()
    sp = UBER.world_seat()
    pp = V(GX - 2.2, GY - 0.6)
    shiver = 0.04 * math.sin(t * 40)
    stand(PURDY, pp + V(shiver, 0), 0 if t < tstate else 200, "shocked" if t < tchz else "sad",
          armL=(40, 60), armR=(40, -60), elL=120, elR=120)          # hugging himself in pajamas
    for k, g in enumerate(CHZ):
        cp = V(GX + 0.2 + k * 1.1, GY + 1.6 + 0.3 * k)
        stand(g, cp, face_to(cp, pp), "stare", armL=(10, 10), armR=(10, 10))
    snowfall(t, V(GX - 1.0, GY + 0.5, 0))
    if t < tstate - 0.2:
        cam(V(GX - 1.0, GY - 9.0, 2.2), V(GX, GY + 6.0, 3.2), 22)
    elif t < tchz - 0.2:
        hd = head_pos(PURDY)
        cam(hd + V(0.8, -1.8, 0.0), hd + V(0, 0, -0.2), 28, amp=0.03, t=t)
    else:                                                   # the cheeseheads, staring
        cam(pp + V(-1.0, -2.6, 1.2), V(GX + 1.0, GY + 1.8, 1.4), 24)


def plow_y(t):
    t0 = L("04_plow") - 0.12; tninety = W("04_plow", "ninety")
    if t < tninety - 0.2:
        return None
    return HY + 400 + (t - tninety + 0.2) * 30.0


def s04_plow(t):
    reset(t)
    tsteal, tninety, tsnow, tbill = W("04_plow", "steals"), W("04_plow", "ninety"), W("04_plow", "snow", 1), W("04_plow", "billboard")
    y = plow_y(t)
    if y is None:                                           # the plow, parked in the lot. he runs for it.
        PLOW.drive(PLOW_PARK.x, PLOW_PARK.y, 0, dist=0)
        snowfall(t, V(GX + 4.0, GY + 1.0, 0))
        u = clamp((t - tsteal + 0.4) / 0.9)
        p = V(GX - 2.2, GY - 0.6).lerp(V(PLOW_PARK.x - 1.4, PLOW_PARK.y + 0.4), ease(u))
        if u < 1:
            walk(PURDY, p, face_to(p, PLOW_PARK), t, "determined", run=True)
        else:
            seat_side(PURDY, PLOW, -1, "hyped")
        for k, g in enumerate(CHZ):
            cp = V(GX + 0.2 + k * 1.1, GY + 1.6 + 0.3 * k)
            stand(g, cp, face_to(cp, p), "shocked", armL=(10, 10), armR=(10, 10))
        cam(V(GX + 1.0, GY - 7.0, 2.4), V(PLOW_PARK.x - 1.0, PLOW_PARK.y, 1.2), 22)
        return
    hit = y > BILLY - 2.0
    swerve = clamp((t - tbill + 0.9) / 0.7)
    x = HX + lerp(1.6, 3.4, swerve) if t < tbill + 0.4 else HX + lerp(3.4, 1.6, clamp((t - tbill - 0.4) / 0.8))
    PLOW.drive(x, y, 0 + 8 * math.sin(t * 6) * (1 - swerve), dist=y)
    seat_side(PURDY, PLOW, -1, "hyped" if t < tbill else "shocked", armL=(70, 10), armR=(70, 10))
    snowfall(t, V(x, y + 3.0, 0), w=10, d=14)
    for k, o in enumerate(SPRAY):                            # snow off the blade
        a = (t * 2.2 + k / len(SPRAY)) % 1.0
        o.location = V(x + 1.6 + 3.0 * a, y + 3.4 + 1.0 * a, 0.4 + 2.2 * a - 2.4 * a * a); o.scale = ((1.2 - a) * 1.4,) * 3
    if t > tbill - 0.1:                                      # the billboard goes
        a = t - tbill + 0.1
        BILL.rotation_euler = (math.radians(70) * clamp(a / 0.6), 0, 0)
        for k, o in enumerate(BOARDS):
            ang = k * 0.8
            o.location = V(HX + 5.3 + math.cos(ang) * 2.0 * a, BILLY + 4.0 * a, max(0.1, 3.5 + 4.0 * a - 9.8 * a * a)); o.rotation_euler = (a * 6 + k, a * 4, k)
        impact(t, tbill, V(HX + 4.6, BILLY, 2.0), 1.4)
    if t < tsnow - 0.2:
        cam(V(x + 6.0, y + 9.0, 2.2), V(x, y, 1.2), 22, amp=0.03, t=t)
    elif t < tbill - 0.6:                                   # in the cab: PURDY FLOORING IT
        sp = PLOW.world_seat()
        cam(sp + V(-3.4, 2.4, 1.3), sp + V(0, 0, 0.7), 28, amp=0.03, t=t)
    else:
        cam(V(HX - 2.0, BILLY + 9.0, 3.0), V(HX + 3.0, BILLY, 1.8), 22, amp=0.04 if t > tbill else 0.0, t=t)


def s05_goose(t):
    reset(t)
    tsir, tno, tcop, tticket, tniner = W("05_goose", "sirens"), W("05_goose", "no"), W("05_goose", "cop"), W("05_goose", "ticket"), W("05_goose", "niner")
    yP = HY + 560.0
    PLOW.drive(HX + 3.2, yP, 0, dist=yP)
    COPCAR.drive(HX + 3.2, yP - 7.5, 0, dist=yP)
    flash = (t * 4) % 1 < 0.5
    STR.set_glow(LBR.data.materials[0], 6.0 if flash else 0.3); STR.set_glow(LBB.data.materials[0], 0.3 if flash else 6.0)
    seat_side(PURDY, PLOW, -1, "scared" if t < tcop else "sad", armL=(70, 10), armR=(70, 10))
    snowfall(t, V(HX + 2.0, yP - 2.0, 0), w=10, d=14)
    WD.settle()
    sp = PLOW.world_seat()
    gp = V(sp.x - 1.6, sp.y - 0.2)
    if t < tcop - 0.3:                                       # sirens behind him
        cam(V(HX - 4.0, yP + 6.0, 2.0), V(HX + 3.2, yP - 5.0, 1.2), 22)
        return
    # he struts up from the cruiser, stops at the window, and honks out each charge as the ticket gets longer
    u = clamp((t - tcop + 0.3) / 1.1)
    q = V(HX + 1.0, yP - 6.0).lerp(gp, ease(u))
    charges = [W("05_goose", "speeding"), W("05_goose", "littering"), tniner]
    honking = any(c - 0.05 < t < c + 0.35 for c in charges)
    waddle(COP, t, q.x, q.y, face_to(q, sp) if u < 1 else 90, speed=0.7 if u < 1 else 0.0, s=1.35, honk=honking)
    if u >= 1 and not honking:                               # little head-bob nod while he writes
        COP.rotation_euler.x = math.radians(6 * math.sin(t * 7))
    if t > tticket - 0.2:
        WD.settle()
        n = 1 + sum(1 for c in charges if t > c)
        ln = 0.2 * (1 + 2.2 * (n - 1) + 0.6 * clamp((t - tticket) / 0.6))
        bp = COP.matrix_world @ Vector((0.12, 0.62, 0.98))      # held out in front of the beak
        TICKET.location = bp + V(0, 0, -ln / 2 + 0.1); TICKET.scale = (0.12, 0.01, ln)
    if t < tticket - 0.2:
        cam(V(sp.x - 1.5, sp.y + 3.6, 1.7), V(sp.x - 1.0, sp.y - 0.3, 1.2), 24)
    else:                                                    # side-on: the cop goose, the ticket, Purdy in the cab
        cam(V(sp.x - 0.9, sp.y + 2.9, 1.5), V(sp.x - 0.9, sp.y - 0.3, 1.25), 26)


def s06_tunnel(t):
    reset(t)
    tbur, tholy, tcrocs = W("06_tunnel", "bursts"), W("06_tunnel", "holy"), W("06_tunnel", "crocs")
    u = clamp((t - tbur) / 1.6)
    p = V(0, ENDY + 4.0).lerp(V(0, ENDY - 5.0), u)
    if u < 1:
        walk(PURDY, p, 180, t, "hyped", run=True)
    else:
        stand(PURDY, p, 180, "hyped", armL=(170, 20), armR=(170, -20), elL=10, elR=10)
    puffs(t, tbur, V(0, ENDY + 1.0, 1.0), n=10, spread=2.5, life=1.4, size=1.3)
    for k, g in enumerate(TM):                               # his team lines the way out, losing it
        sx = (-1, 1, -1)[k]
        gp_ = V(sx * 2.2, ENDY - 1.0 - 2.0 * k)
        stand(g, gp_, 90 if sx < 0 else 270, "shocked" if t > tholy else "hyped", armL=(160, 20), armR=(160, -20), elL=10, elR=10)
    if t < tholy - 0.2:
        cam(V(3.5, ENDY - 9.0, 2.0), V(0, ENDY + 1.0, 1.6), 22)
    elif t < tcrocs - 0.4:
        hd = head_pos(PURDY)
        cam(hd + V(1.2, -2.0, 0.0), hd + V(0, 0, -0.3), 26)
    else:                                                    # the Crocs
        WD.settle()
        fp = PURDY.root.location
        cam(V(fp.x + 1.0, fp.y - 1.6, 0.45), V(fp.x, fp.y, 0.2), 28)


def s07_end(t):
    reset(t)
    tfirst, truns, ttd, tlies, tsleep = W("07_end", "first"), W("07_end", "runs"), W("07_end", "touchdown"), W("07_end", "lies"), W("07_end", "sleep")
    yG = -GL                                                  # running it in at the -y end
    if t < tlies - 0.3:
        u = clamp((t - truns + 0.3) / max(0.4, ttd - truns + 0.3))
        p = V(0.0, yG + 9.0).lerp(V(0.4, yG - 3.0), ease(u))
        if t < truns - 0.3:
            stand(PURDY, V(0, yG + 9.0), 180, "determined", crouch=0.2, armL=(60, 10), armR=(60, 10), elL=60, elR=60)
        else:
            walk(PURDY, p, 180, t, "hyped", run=True)
        hold(BALL, PURDY, "R", off=(0, 0.03, -0.05), rot=(math.pi / 2, 0, 0))
        for k, g in enumerate(OPP):                          # the defence, faceplanting as he goes by
            dp = V((-0.8, 1.0)[k], yG + (4.5, 1.5)[k])
            if t > truns + 0.2 * k:
                lie(g, dp.x, dp.y, 0, "flop", arms=(160, 30))
            else:
                stand(g, dp, 0, "determined", crouch=0.3, lean=20, armL=(40, 10), armR=(40, 10))
        cam(V(4.2, p.y - 3.5, 1.7), V(0.2, p.y - 0.5, 1.0), 24)
        return
    lie(PURDY, 0.4, yG - 4.0, 90, "flop", arms=(60, 40))      # back to sleep, hugging the ball, in the end zone
    WD.settle()
    hold(BALL, PURDY, "R", off=(0, 0.03, -0.05), rot=(math.pi / 2, 0, 0))
    zzz(t, head_pos(PURDY))
    u = ease(clamp((t - tlies + 0.3) / 3.0))
    cam(V(lerp(2.0, 6.0, u), yG - 4.0 + lerp(-2.0, -6.0, u), lerp(1.2, 4.0, u)), V(0.4, yG - 4.0, 0.3), 24)


SHOTS_ = [("s00_hook", None, s00_hook), ("s01_wake", "01_wake", s01_wake), ("s02_uber", "02_uber", s02_uber),
          ("s03_greenbay", "03_greenbay", s03_greenbay), ("s04_plow", "04_plow", s04_plow), ("s05_goose", "05_goose", s05_goose),
          ("s06_tunnel", "06_tunnel", s06_tunnel), ("s07_end", "07_end", s07_end)]
_st = [0.0 if l is None else L(l) - 0.12 for n, l, f in SHOTS_]
SHOTS = [(n, _st[i], _st[i + 1] if i + 1 < len(_st) else DUR, f, False) for i, (n, l, f) in enumerate(SHOTS_)]
if __name__ == "__main__":
    run(SHOTS, DUR)
