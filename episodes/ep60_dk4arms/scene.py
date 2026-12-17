"""Ep60: What if DK Metcalf had four arms?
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
_R = _rnd.Random(60)
GRN, GLD, WHT_, RED_ = (0.07, 0.24, 0.16), (0.98, 0.74, 0.12), (0.97, 0.97, 0.97), (0.78, 0.08, 0.1)
BLU = (0.06, 0.2, 0.62)
NAVY = (0.06, 0.08, 0.18)
CHEESE = (1.0, 0.78, 0.12)
BLK = (0.07, 0.07, 0.08)
_before = set(bpy.data.objects)
STL, SGD = (0.06, 0.06, 0.07), (0.98, 0.75, 0.1)
build_field(endzone=STL, crowd_cols=[STL, SGD, WHT_, STL, SGD, (0.2, 0.2, 0.22)])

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


random.seed(60)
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
    hits = [s for s, e, w in WJ.get(lid, []) if w.lower().strip(".,!?'\"") == word.lower()]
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


def SK_(n):
    return dict(football=True, helmet=STL, helmet_stripe=SGD, jersey=STL, trim=SGD, shorts=SGD, socks=STL, shoes=BLK, sleeves=True, number=n)


OPPK = dict(football=True, helmet=WHT_, helmet_stripe=RED_, jersey=WHT_, trim=RED_, shorts=WHT_, socks=RED_, shoes=BLK, sleeves=True, number=24)
DKLOOK = dict(skin=SKINS[0], build=1.5)
DK = BG("dk", 2.0, SK_(4), DKLOOK)
DK2 = BG("dk2", 2.0, SK_(4), DKLOOK)                 # only its arms render: the bolted-on pair
QB = BG("qb", 1.9, SK_(8), dict(skin=SKINS[1], build=1.15))
DB = BG("db", 1.85, OPPK, dict(skin=SKINS[3], build=1.2))
DOCS = [BG(f"doc{k}", 1.8, dict(jersey=(0.96, 0.96, 0.97), trim=(0.6, 0.8, 0.9), pants=(0.45, 0.7, 0.8), shoes=WHT_, sleeves=True),
           dict(skin=SKINS[(1, 4)[k]], build=1.1, hair=((0.5, 0.5, 0.5), (0.2, 0.12, 0.06))[k], hair_style="short", glasses=True)) for k in range(2)]
SCOUTS = [BG(f"scout{k}", 1.8, dict(jersey=(0.15, 0.15, 0.2), trim=(0.9, 0.9, 0.9), pants=(0.15, 0.15, 0.2), shoes=BLK, sleeves=True),
             dict(skin=SKINS[(4, 2, 1)[k]], build=1.2 + 0.1 * k, hair=(0.3, 0.25, 0.2), hair_style="short")) for k in range(3)]
REF = BG("ref", 1.82, dict(jersey=WHT_, stripes=True, trim=BLK, pants=WHT_, shoes=BLK, sleeves=True), dict(skin=SKINS[1], build=1.15, hair=(0.3, 0.3, 0.3), hair_style="short"))
FAN = BG("fan", 1.8, dict(jersey=SGD, trim=STL, pants=(0.2, 0.22, 0.35), shoes=BLK, sleeves=True), dict(skin=SKINS[4], build=1.35, hair=(0.25, 0.18, 0.1), hair_style="short"))
MASC = BG("masc", 1.95, dict(jersey=(0.78, 0.33, 0.16), trim=(0.95, 0.75, 0.2), pants=(0.78, 0.33, 0.16), shoes=BLK, sleeves=True), dict(skin=SKINS[1], build=1.4))
SEC = BG("sec", 1.9, dict(jersey=(0.98, 0.85, 0.1), trim=BLK, pants=(0.1, 0.1, 0.12), shoes=BLK, sleeves=True), dict(skin=SKINS[2], build=1.45, hair=(0.08, 0.06, 0.05), hair_style="buzz"))
KID = BG("kid", 1.25, dict(jersey=SGD, trim=STL, pants=(0.25, 0.28, 0.45), shoes=WHT_, sleeves=False), dict(skin=SKINS[4], build=2.1, hair=(0.55, 0.35, 0.15), hair_style="short"))
PEOPLE = [DK, DK2, QB, DB, *DOCS, *SCOUTS, REF, FAN, MASC, SEC, KID]
WD.settle()

# hide everything on DK2 except the two arms
_keep = set()
for side in ("L", "R"):
    for o in [DK2.limbs[side]["sh"], *DK2.limbs[side]["sh"].children_recursive]:
        _keep.add(o.name)
for o in DK2.root.children_recursive:
    if o.type in ("MESH", "FONT") and o.name not in _keep:
        o.hide_render = True
ARM_DROP = 0.2 * DK.s                                 # the new pair sits this far below the real shoulders


def dk(p, face, ex="smug", arms2=None, z=0.0, **kw):
    """DK with four arms: kw poses the real body + top arms; arms2 = dict(armL, armR, elL, elR) for the bolted pair"""
    DK.set_face(ex)
    DK.pose(p.x, p.y, face, **kw)
    if z:
        DK.root.location.z = z
    sync2(arms2, kw)


def sync2(arms2, kw):
    a2 = dict(armL=kw.get("armL", (0, 0)), armR=kw.get("armR", (0, 0)), elL=kw.get("elL", 0), elR=kw.get("elR", 0))
    if arms2:
        a2.update(arms2)
    body = {k: v for k, v in kw.items() if k in ("lean", "crouch", "legL", "legR", "knL", "knR", "head", "twL", "twR")}
    DK2.pose(0, 0, 0, **a2, **body)
    WD.settle()
    DK2.root.matrix_world = DK.root.matrix_world @ Matrix.Translation((0, 0, -ARM_DROP))
    WD.settle()


def hide2():
    DK2.root.location = (0, -3000, -500)


for _sx in (-1, 1):                                   # bun halves either side of the body
    _bh = cyl(0.36, 1.5, (0, 0, 0), M("bunc", (0.88, 0.62, 0.3)), MASC.torso, verts=8)
    _bh.location = (_sx * 0.33 * MASC.s, -0.1 * MASC.s, 0.2 * MASC.s); _bh.scale = (0.35, 0.8, 0.8)
cube((0.5, 0.06, 0.08), (0, MASC.hd * 1.5, 0.6 * MASC.s), M("mustard", (1.0, 0.85, 0.1)), MASC.torso)
cube((0.16, 0.03, 0.06), (0, KID.fy + 0.03, 0.16 * KID.s), M("nacho", (1.0, 0.6, 0.05)), KID.neck)
cube((0.07, 0.03, 0.09), (0.09, KID.fy + 0.03, 0.12 * KID.s), M("nacho", (1.0, 0.6, 0.05)), KID.neck)
WD.settle()


# ================================================================ props
BALL = make_football(); BALL.location = (0, -3000, -500); BALL.scale = tuple(v * 1.9 for v in BALL.scale)
BALL2 = make_football(); BALL2.location = (0, -3000, -500); BALL2.scale = tuple(v * 1.9 for v in BALL2.scale)
for _b in (BALL, BALL2):
    _b.hide_render = False
    for _c in _b.children_recursive:
        _c.hide_render = False
HOTDOG = empty("hotdog")
_bun = cyl(0.05, 0.26, (0, 0, 0), M("bun", (0.85, 0.6, 0.3)), HOTDOG, verts=8); _bun.rotation_euler = (0, math.pi / 2, 0); _bun.scale = (1, 1.5, 1)
_dog = cyl(0.03, 0.32, (0, 0, 0.04), M("dog", (0.7, 0.25, 0.15)), HOTDOG, verts=8); _dog.rotation_euler = (0, math.pi / 2, 0)
cube((0.22, 0.02, 0.012), (0, 0, 0.075), M("mustard", (1.0, 0.85, 0.1)), HOTDOG)
FLAG = cube((0.16, 0.16, 0.05), (0, -3000, -500), M("flagm", (1.0, 0.9, 0.05)))
LETTER = empty("letter")
cube((0.3, 0.02, 0.2), (0, 0, 0), M("envm", (0.97, 0.97, 0.92)), LETTER)
cube((0.07, 0.025, 0.07), (0.09, 0, 0.04), M("sealm", (0.8, 0.1, 0.1)), LETTER)
_lt = sign_text("$$$", 0.07, (0.1, 0.4, 0.15), (0, 0, 0)); _lt.parent = LETTER; _lt.matrix_parent_inverse = Matrix.Identity(4); _lt.location = (-0.04, -0.015, -0.03)
# seagull
GULL = empty("gull")
GW = M("gullw", (0.97, 0.97, 0.97)); GG = M("gullg", (0.6, 0.63, 0.68))
cube((0.16, 0.42, 0.16), (0, 0, 0), GW, GULL)
cube((0.14, 0.14, 0.14), (0, 0.25, 0.08), GW, GULL)
cube((0.04, 0.12, 0.04), (0, 0.38, 0.06), M("beak", (1.0, 0.8, 0.1)), GULL)
for sx in (-1, 1):
    cube((0.025, 0.025, 0.025), (sx * 0.072, 0.28, 0.11), M("ink2", (0.02, 0.02, 0.02)), GULL)
GWING = []
for sx in (-1, 1):
    piv = empty(f"gwing{sx}", (sx * 0.08, 0, 0.04), GULL)
    cube((0.42, 0.22, 0.03), (sx * 0.21, 0, 0), GG, piv)
    GWING.append((piv, sx))
# doctor tools + sparks
SPARKM = STR.glow("spark", (1.0, 0.85, 0.3), 9.0)
SPARKS = [ico(f"spark{k}", 0.04, (0, -3000, -500), SPARKM, None, 1) for k in range(12)]
WRENCH = cube((0.05, 0.05, 0.35), (0, -3000, -500), M("steelm", (0.7, 0.72, 0.76)))
TEARM = STR.glow("tear", (0.5, 0.8, 1.0), 2.0)
TEARS = [ico(f"tear{k}", 0.035, (0, -3000, -500), TEARM, None, 1) for k in range(8)]
CLIP = cube((0.22, 0.03, 0.3), (0, -3000, -500), M("clipm", (0.6, 0.45, 0.25)))
# railing (front row) on the +x sideline
RAILM = M("rail", (0.55, 0.57, 0.6))
RAILX = HW + 2.2
cube((0.1, 9.0, 0.1), (RAILX, 0, 1.1), RAILM)
for k in range(7):
    cube((0.08, 0.08, 1.1), (RAILX, -4.2 + k * 1.4, 0.55), RAILM)
cube((2.6, 10.0, 0.3), (RAILX + 1.4, 0, 0.15), M("standfloor", (0.2, 0.22, 0.28)))
BOOM = M("boo", (0.9, 0.2, 0.2))
PROPS = [BALL, BALL2, HOTDOG, FLAG, LETTER, GULL, POW, *SMOKE, *STARS, *SPARKS, WRENCH, *TEARS, CLIP]
BASESC = {o.name: tuple(o.scale) for o in PROPS}
WD.settle()


# ================================================================ helpers
def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    park(*PROPS)
    for o in PROPS:
        o.scale = BASESC[o.name]; o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0)


def face_to(a, b):
    return math.degrees(math.atan2(b.x - a.x, b.y - a.y))


def palm(g, side="R"):
    WD.settle(); return g.limbs[side]["hand"].matrix_world.translation.copy()


def gull_at(p, face, t, flap=True):
    GULL.location = p; GULL.rotation_mode = "XYZ"; GULL.rotation_euler = (0, 0, -math.radians(face))
    for piv, sx in GWING:
        piv.rotation_euler = (0, sx * math.radians(35 * math.sin(t * 22)) if flap else 0, 0)


def cry(g, t):
    hd = head_of(g)
    for k, o in enumerate(TEARS[:4] if g is SCOUTS[0] else TEARS[4:]):
        u = (t * 1.6 + k * 0.25) % 1
        sx = -1 if k % 2 else 1
        o.location = hd + V(sx * 0.16 + sx * 0.3 * u, 0.1, 0.05 - 0.9 * u * u)


REST = dict(armL=(4, 12), armR=(4, 12), elL=15, elR=15)
REST2 = dict(armL=(14, 6), armR=(14, 6), elL=30, elR=30)
FLEX = dict(armL=(0, 150), armR=(0, 150), elL=40, elR=40)
FLEX2 = dict(armL=(0, 115), armR=(0, 115), elL=60, elR=60)
GUARD = dict(armL=(55, 15), armR=(55, -15), elL=115, elR=115)
GUARD2 = dict(armL=(45, 18), armR=(45, -18), elL=105, elR=105)


def punch_arm(t, t_hit, side="R", base=GUARD):
    """wind-up -> snap extension at t_hit -> recover. returns pose dict for that arm"""
    a = t - t_hit
    k = dict(base)
    if -0.28 < a < 0:                                   # cock it back
        k["arm" + side] = (20, 25 if side == "L" else -25); k["el" + side] = 135
    elif 0 <= a < 0.16:                                 # full extension
        k["arm" + side] = (90, 4 if side == "L" else -4); k["el" + side] = 4
    elif 0.16 <= a < 0.34:
        u = (a - 0.16) / 0.18
        k["arm" + side] = (lerp(90, base["arm" + side][0], u), base["arm" + side][1]); k["el" + side] = lerp(4, base["el" + side], u)
    return k


def jolt(t, hits, rate=9.0):
    past = [h for h in hits if h <= t]
    return math.exp(-(t - max(past)) * rate) if past else 0.0


def fold(g, p, face, u, ex="flop"):
    """jackknife: legs up, torso back -> a V on the ground"""
    g.set_face(ex)
    g.pose(0, 0, 0, armL=(90 * u + 40 * (1 - u), 10), armR=(90 * u + 40 * (1 - u), -10), elL=10, elR=10, legL=-95 * u, legR=-95 * u, knL=5, knR=5)
    r = g.root; r.rotation_mode = "XYZ"; r.rotation_euler = (math.radians(50) * u, 0, -math.radians(face)); r.location = (p.x, p.y, 0)
    floor_snap(g)
REACH = dict(armL=(85, 12), armR=(85, -12), elL=10, elR=10)
REACH2 = dict(armL=(70, 25), armR=(70, -25), elL=10, elR=10)
CENTER = V(0, 0)


# ================================================================ shots
def s00_hook(t):
    reset(t)
    tbolt, tnow, toct = W("00_hook", "bolt"), W("00_hook", "now"), W("00_hook", "octopus")
    p = CENTER
    if t < tbolt - 0.1:                                            # normal DK, two arms
        hide2()
        DK.set_face("smug"); DK.pose(p.x, p.y, 180, **FLEX)
        u = ease(clamp(t / 2.4))
        cam(p + V(lerp(1.6, 0.9, u), -lerp(5.0, 3.2, u), 1.6), p + V(0, 0, 1.3), 26)
        return
    if t < tnow - 0.1:                                             # the doctors bolt on two more
        a = t - tbolt + 0.1
        grow = ease(clamp(a / 0.9))
        dk(p, 180, "shocked", arms2=dict(armL=(14, 6 + 40 * (1 - grow)), armR=(14, 6 + 40 * (1 - grow)), elL=30, elR=30), **REST)
        for k, g in enumerate(DOCS):
            q = p + V((-0.8, 0.8)[k], -0.3)
            stand(g, q, face_to(q, p), "determined", armR=(80, (-10, 10)[k]), elR=30, armL=(60, 10), elL=40, lean=10)
        hold(WRENCH, DOCS[0], "R", off=(0, 0, -0.1))
        WRENCH.scale = BASESC[WRENCH.name]
        for k, o in enumerate(SPARKS):
            ang = k * 1.7 + t * 25
            side = -1 if k % 2 else 1
            o.location = p + V(side * 0.45 + 0.15 * math.cos(ang), -0.15, 1.15 + 0.12 * math.sin(ang * 1.3))
        cam(p + V(0.4, -3.0, 1.5), p + V(0, 0, 1.2), 28, amp=0.02, t=t)
        return
    # flexing all four
    w = 8 * math.sin(t * 8)
    dk(p, 180, "hyped", arms2=dict(armL=(0, 115 + w), armR=(0, 115 - w), elL=60, elR=60), armL=(0, 150 - w), armR=(0, 150 + w), elL=40, elR=40)
    if t < toct - 0.15:
        cam(p + V(0.0, -3.4, 1.4), p + V(0, 0, 1.3), 26)
    else:
        a = t - toct
        cam(p + V(1.2 * math.sin(a * 0.8), -2.6, 1.0), p + V(0, 0, 1.5), 24)


def s01_scouts(t):
    reset(t)
    tfour = W("01_scouts", "four")
    if t < tfour - 0.1:
        base = V(-HW + 1.5, 2.0)
        for k, g in enumerate(SCOUTS):
            q = base + V(0, k * 1.1)
            g.set_face("sad")
            g.pose(q.x, q.y, 90, armL=(80, -15), armR=(80, 15), elL=120, elR=120, head=8)   # face in hands
        hold(CLIP, SCOUTS[2], "L"); CLIP.scale = BASESC[CLIP.name]
        cry(SCOUTS[0], t); cry(SCOUTS[1], t)
        cam(base + V(3.4, -0.6, 1.4), base + V(0, 1.1, 1.4), 26)
        return
    # one scout screaming at the camera, DK flexing behind
    q = V(-1.2, -1.4)
    w = 10 * math.sin(t * 9)
    SCOUTS[1].set_face("hyped"); SCOUTS[1].pose(q.x, q.y, 180, armL=(0, 140 + w), armR=(0, 140 - w), elL=20, elR=20)
    dk(V(0.8, 1.2), 200, "smug", arms2=FLEX2, **FLEX)
    cam(q + V(0.5, -3.0, 1.0), q + V(0.6, 0.8, 1.5), 24)


QBP = V(0, -6.0)
def s02_drop(t):
    reset(t)
    thits, tdrop, tfour, tall = W("02_drop", "ball"), W("02_drop", "drops"), W("02_drop", "four"), W("02_drop", "all")
    tthrow = L("02_drop") + 0.2
    rp = V(0.6, 8.0)
    stand(QB, QBP, 0, "determined", armR=(150 if t < tthrow + 0.2 else 100, -10), elR=60 if t < tthrow else 10, armL=(50, 15))
    stand(DB, rp + V(1.4, 1.2), 200, "smug", crouch=0.2, armL=(40, 20), armR=(40, -20))
    if t < thits:                                                  # ball in the air, DK reaching with all four
        u = clamp((t - tthrow) / max(0.4, thits - tthrow))
        BALL.location = WD.ball_arc(QBP + V(0.2, 0.3, 2.1), rp + V(0, -0.5, 1.5), u, 4.0); BALL.rotation_euler = (math.pi / 2, u * 10, 0)
        dk(rp, 180, "determined", arms2=REACH2, **REACH)
        if u < 0.55:
            cam(QBP + V(2.2, -3.0, 2.2), rp + V(0, 0, 1.5), 22)
        else:
            cam(rp + V(1.4, -3.2, 1.6), rp + V(0, 0, 1.4), 26)
        return
    a = t - thits
    # bounces between hands like a pinball, then hits the turf
    if t < tdrop:
        k = int(a / 0.18) % 4
        dk(rp, 180, "determined", arms2=dict(armL=(75, 20 + 15 * math.sin(a * 25)), armR=(75, -20 - 15 * math.sin(a * 25)), elL=30, elR=30),
           armL=(85, 12 + 15 * math.sin(a * 23)), armR=(85, -12 - 15 * math.sin(a * 23)), elL=20, elR=20)
        hands = [palm(DK, "L"), palm(DK2, "R"), palm(DK, "R"), palm(DK2, "L")]
        BALL.location = hands[k] + V(0, -0.2, 0.12 + 0.1 * math.sin(a * 30)); BALL.rotation_euler = (a * 20, a * 13, 0)
        cam(rp + V(1.0, -2.6, 1.5), rp + V(0, 0, 1.4), 28)
        return
    b = t - tdrop
    BALL.location = rp + V(0.3, -0.7, max(0.15, 1.2 - b * 4) + 0.25 * abs(math.sin(b * 9)) * math.exp(-b * 2)); BALL.rotation_euler = (b * 8, 0, b * 3)
    dk(rp, 180, "shocked", arms2=dict(armL=(60, 50), armR=(60, 50), elL=40, elR=40), armL=(40, 60), armR=(40, 60), elL=30, elR=30, head=10)
    if t < tfour - 0.1:
        cam(rp + V(1.0, -2.6, 1.5), rp + V(0, 0, 1.2), 26)
    else:                                                          # close: four empty hands
        hd = head_of(DK)
        cam(hd + V(0.3, -2.2, -0.4), hd + V(0, 0, -0.5), 28, amp=0.02 if t < tall + 0.4 else 0.0, t=t)


def s03_two(t):
    reset(t)
    tthrow, tdrop = W("03_two", "throws"), W("03_two", "drops")
    rp = V(0.6, 4.0)
    stand(QB, QBP, 0, "hyped", armR=(150 if t < tthrow + 0.15 else 100, -10), armL=(150 if t < tthrow + 0.15 else 100, 10), elR=50, elL=50)
    tl = tthrow + 0.2
    for k, B in enumerate((BALL, BALL2)):
        u = clamp((t - tl) / (tdrop - tl))
        if u < 1:
            B.location = WD.ball_arc(QBP + V((-0.3, 0.3)[k], 0.3, 2.1), rp + V((-0.4, 0.4)[k], -0.4, 1.9), u, 3.0)
            B.rotation_euler = (math.pi / 2, u * 10, 0)
        else:
            b = t - tdrop
            B.location = rp + V((-0.8, 0.9)[k] * min(1, b * 2), -0.6 - b, max(0.15, 1.9 - b * 4) + 0.3 * abs(math.sin(b * 8 + k)) * math.exp(-b * 2))
            B.rotation_euler = (b * 9, k, b * 4)
    if t < tdrop:
        dk(rp, 180, "determined", arms2=REACH2, **REACH)
    else:
        dk(rp, 180, "shocked", arms2=dict(armL=(60, 50), armR=(60, 50), elL=40, elR=40), armL=(40, 60), armR=(40, 60), elL=30, elR=30)
        impact(t, tdrop, rp + V(0, -0.3, 2.0), 0.8)
    if t < tthrow + 0.4:
        cam(QBP + V(1.6, -2.6, 1.6), QBP + V(0, 3, 1.6), 24)
    else:
        cam(rp + V(1.6, -3.4, 1.7), rp + V(0, 0, 1.5), 24)


def s04_hotdog(t):
    reset(t)
    tthrows, tone, tcatch, teats = W("04_hotdog", "throws"), W("04_hotdog", "one"), W("04_hotdog", "catch"), W("04_hotdog", "eats")
    fp = V(RAILX + 0.8, 0.5)
    rp = V(SIDEX - 1.5, 0.3)
    FAN.set_face("hyped")
    throw = t > tthrows + 0.15
    FAN.pose(fp.x, fp.y, -90, armR=(150 if not throw else 70, -10), elR=40 if not throw else 10, armL=(30, 20))
    FAN.root.location.z += 0.3; WD.settle()
    tc = tone
    if t < tc:
        if not throw:
            HOTDOG.location = palm(FAN, "R") + V(0, 0, 0.08)
        else:
            u = clamp((t - tthrows - 0.15) / (tc - tthrows - 0.15))
            HOTDOG.location = WD.ball_arc(palm(FAN, "R"), rp + V(0.6, 0, 2.2), u, 1.2); HOTDOG.rotation_euler = (u * 8, 0, u * 3)
        dk(rp, 90, "stare", arms2=REST2, **REST)
        cam(rp + V(-2.4, -1.6, 1.7), V(RAILX + 0.8, 0.5, 2.1), 30)
        return
    if t < teats - 0.1:                                            # one hand. perfect.
        dk(rp, 90, "smug", arms2=REST2, armR=(0, 170), elR=5, armL=(4, 12), elL=15)
        HOTDOG.location = palm(DK, "R") + V(0, 0, 0.1); HOTDOG.rotation_euler = (0, 0, math.pi / 2)
        stamp_t = t - tc
        hd = head_of(DK)
        cam(hd + V(1.9, -1.4, -0.1), hd + V(0, 0, 0.3), 26)
        return
    # eats it on the sideline: hand to mouth, bite, chew, again
    sp = V(-SIDEX + 2.5, -2.0)
    a = t - teats + 0.1
    cyc = (a * 1.4) % 1                                            # one bite every ~0.7s
    up = cyc < 0.45
    bites = int(a * 1.4)
    dk(sp, 180, "hyped" if up else "smug", arms2=REST2,
       armR=(75, 10) if up else (45, 12), elR=140 if up else 105, armL=(4, 12), elL=15, head=-6 if up else 4)
    hp = palm(DK, "R")
    HOTDOG.location = hp + V(0.0, -0.06, 0.06); HOTDOG.rotation_euler = (0, 0, 0)
    HOTDOG.scale = (max(0.25, 1 - 0.28 * bites), 1, 1)
    hd = head_of(DK)
    cam(hd + V(0.7, -2.3, -0.35), hd + V(0, 0, -0.45), 28)


def s05_catches(t):
    reset(t)
    tflag, tgull, tletter, tmid = W("05_catches", "penalty"), W("05_catches", "seagull"), W("05_catches", "fine"), W("05_catches", "mid")
    if t < tgull - 0.12:                                           # the flag
        rp = V(1.0, 10.0)
        rf = V(-1.6, 8.6)
        REF.set_face("stern"); REF.pose(rf.x, rf.y, face_to(rf, rp), armR=(150 - 120 * clamp((t - tflag + 0.2) / 0.3), -10), elR=10)
        u = clamp((t - tflag + 0.1) / 0.45)
        dk(rp, face_to(rp, rf), "smug", arms2=dict(armL=(10, 10), armR=(10, 10)), armL=(85, 15), elL=10, armR=(10, 8))
        FLAG.location = palm(REF, "R").lerp(palm(DK, "L") + V(0, 0, 0.05), u) + V(0, 0, 0.6 * 4 * u * (1 - u))
        cam(V(1.2, 5.6, 1.5), V(-0.3, 9.3, 1.4), 26)
        return
    if t < tletter - 0.12:                                         # the seagull swoops into hand number three
        rp = V(0.0, 10.0)
        u = clamp((t - tgull + 0.12) / 0.6)
        dk(rp, 180, "smug", arms2=dict(armL=(90, 20), armR=(10, 10), elL=15), armL=(10, 8), armR=(10, 8))
        hp = palm(DK2, "L")
        gull_at(V(-6, 6, 6).lerp(hp + V(0, 0, 0.12), ease(u)), 90 if u < 1 else 180, t, flap=u < 1)
        cam(rp + V(1.0, -3.4, 1.5), rp + V(0, 0, 1.4), 26)
        return
    # the fine letter, mid route
    a = t - tletter + 0.12
    rp = V(-1.0 + a * 4.0, 2.0)
    DK.set_face("stare")
    walk(DK, rp, 90, t, "stare", run=True)
    sync2(dict(armL=(90, 25), armR=(-20, 8), elL=20, elR=20), dict(lean=12))
    gull_at(V(0, -3000, -500), 0, t)
    LETTER.location = palm(DK2, "L") + V(0, 0, 0.12); LETTER.rotation_euler = (0, 0, math.pi / 2)
    cam(rp + V(1.2, -2.4, 1.3), rp + V(0.2, 0, 1.4), 28)


def s06_fight(t):
    reset(t)
    tdk, tknock, tmasc, tfold, thalf = W("06_fight", "dk"), W("06_fight", "knocks"), W("06_fight", "mascot"), W("06_fight", "folds"), W("06_fight", "half")
    if t < tdk - 0.1:                                              # boo
        FAN.set_face("stern"); FAN.pose(RAILX + 0.8, 0.5, -90, armL=(60, -20), armR=(60, 20), elL=10, elR=10)
        FAN.root.location.z += 0.3; WD.settle()
        dp = V(SIDEX - 2.0, 0.0)
        dk(dp, 90, "sad", arms2=REST2, **REST, head=10)
        cam(V(dp.x - 2.6, -2.0, 1.5), V(RAILX, 0.6, 1.9), 26)
        return
    if t < tfold - 0.15:                                           # round 1: the hot dog mascot
        dp = V(0.0, 0.0); mp = V(0.0, 1.05)
        hits = [tknock + 0.05, tknock + 0.5, tmasc - 0.05]
        pose = dict(GUARD)
        for k_, h in enumerate(hits):
            pose = punch_arm(t, h, "R" if k_ % 2 == 0 else "L", pose) if abs(t - h) < 0.4 else pose
        p2 = dict(GUARD2)
        for k_, h in enumerate(hits):
            if abs(t - h - 0.1) < 0.4:
                p2 = punch_arm(t, h + 0.1, "L" if k_ % 2 == 0 else "R", p2)
        dk(dp, 0, "stern", arms2=p2, lean=8, **pose)
        if t < tknock - 0.3:                                       # boxer bounce while he sizes him up
            DK.root.location.z += 0.06 * abs(math.sin(t * 9)); sync2(p2, dict(lean=8, **pose))
        last = hits[-1]
        if t < last + 0.05:
            jl = jolt(t, hits)
            MASC.set_face("shocked" if jl > 0.2 else "smug")
            MASC.pose(mp.x, mp.y + 0.25 * jl, 180, armL=(40, 30), armR=(40, -30), elL=40, elR=40, lean=-28 * jl, head=-20 * jl)
        else:                                                      # timber
            u = ease(clamp((t - last) / 0.35))
            lie(MASC, mp.x, mp.y + 0.9 * u + 0.6, 0, "flop") if u >= 1 else None
            if u < 1:
                MASC.set_face("flop"); MASC.pose(mp.x, mp.y + 0.6 * u, 180, armL=(30, 60), armR=(30, 60), lean=-80 * u)
            else:
                ko_stars(t, head_of(MASC))
        for h in hits:
            impact(t, h + 0.03, mp + V(0, -0.1, 1.75), 0.8, 0.2)
        shake = jolt(t, hits, 14) > 0.3
        cam((dp + mp) / 2 + V(3.1, 1.3, 1.3), (dp + mp) / 2 + V(0, 0, 1.2), 26, amp=0.05 if shake else 0.0, t=t)
        return
    # round 2: the security guard, gut shot, folds like a lawn chair
    dp = V(4.0, 3.0); gp = V(4.0, 4.0)
    th = tfold + 0.05
    pose = punch_arm(t, th, "R", GUARD)
    p2 = punch_arm(t, th + 0.08, "L", GUARD2)
    p2 = punch_arm(t, th + 0.08, "R", p2)
    dk(dp, 0, "stern", arms2=p2, lean=10, **pose)
    if t < th:
        SEC.set_face("stern"); SEC.pose(gp.x, gp.y, 180, armL=(60, 20), armR=(60, -20), elL=60, elR=60)
    else:
        u = ease(clamp((t - th) / 0.3))
        fold(SEC, gp + V(0, 0.5 * u), 180, u, "shocked" if u < 0.6 else "flop")
        if u >= 1:
            ko_stars(t, head_of(SEC))
    impact(t, th + 0.03, gp + V(0, -0.2, 1.05), 1.0, 0.22)
    cam((dp + gp) / 2 + V(3.1, 1.2, 1.2), (dp + gp) / 2 + V(0, 0, 1.0), 26, amp=0.06 if 0 <= t - th < 0.3 else 0.0, t=t)


def s07_kid(t):
    reset(t)
    tsteps, tbeats, thelp, thigh = W("07_kid", "steps"), W("07_kid", "beats"), W("07_kid", "help"), W("07_kid", "high")
    dp = V(0.0, 0.0); kp0 = V(3.0, 1.6); kp = V(0.0, 0.85)
    if t < tbeats - 0.1:                                           # the kid walks up, cheese face, dead calm
        u = clamp((t - L("07_kid")) / max(0.6, tbeats - 0.3 - L("07_kid")))
        if u < 1:
            walk(KID, kp0.lerp(kp, u), face_to(kp0, kp), t, "stare", speed=5)
        else:
            stand(KID, kp, 180, "stare", **GUARD)
        dk(dp, 0, "smug", arms2=REST2, **GUARD)
        if t < tsteps - 0.1:
            hd = head_of(KID)
            cam(hd + V(-0.8, 1.3, 0.05), hd + V(0, 0, -0.15), 28)       # meet the kid (from the side away from DK)
        else:
            cam((dp + kp) / 2 + V(2.8, 1.0, 1.0), (dp + kp) / 2 + V(0, 0, 0.9), 26)
        return
    hits = [tbeats - 0.05 + k * 0.27 for k in range(14)]
    down = thelp - 0.35                                           # DK goes down before the arms join in
    if t < down:
        jl = jolt(t, hits)
        kpose = punch_arm(t, max([h for h in hits if h <= t + 0.28] or [hits[0]]), "R" if int((t - hits[0]) / 0.27) % 2 == 0 else "L", GUARD)
        stand(KID, kp, 180, "stern", lean=12, **kpose)
        DK.set_face("shocked" if jl > 0.3 else "scared")
        dk(dp + V(0, -0.15 * jl), 0, "shocked" if jl > 0.3 else "scared", arms2=REST2, armL=(40, 40), armR=(40, 40), elL=60, elR=60,
           lean=-22 * jl, head=-18 * jl, crouch=0.15)
        for h in hits:
            impact(t, h + 0.03, dp + V(0, 0.2, 1.05 + 0.25 * ((hits.index(h)) % 2)), 0.7, 0.16)
        cam((dp + kp) / 2 + V(2.8, 1.0, 1.0), (dp + kp) / 2 + V(0, 0, 0.9), 26, amp=0.05 if jl > 0.4 else 0.0, t=t)
        return
    # on his back; kid stomps, the bolted-on arms punch his own face, then high five the kid
    DK.set_face("flop" if t > thigh else "shocked")
    DK.pose(0, 0, 0, armL=(10, 70), armR=(10, 70), elL=10, elR=10)
    DK._z = 1.0
    r = DK.root; r.rotation_mode = "XYZ"; r.rotation_euler = (math.pi / 2 * 0.985, 0, 0); r.location = (dp.x, dp.y, 0)
    floor_snap(DK)
    hd = head_of(DK)
    if t < thigh - 0.1:
        ph = int((t - down) / 0.22) % 2
        sync2(dict(armL=(150, 20) if ph else (95, 25), armR=(95, -25) if ph else (150, -20), elL=60, elR=60), {})
        for k in range(12):
            impact(t, down + 0.11 + k * 0.22, hd + V(0, 0, 0.15), 0.6, 0.14)
        kq = V(hd.x + 0.75, hd.y - 0.1)
        KID.set_face("hyped"); KID.pose(kq.x, kq.y, -90, armL=(0, 150), armR=(0, 150), elL=20, elR=20)   # cheering them on
        cam(hd + V(-2.2, -0.7, 0.9), hd + V(0.3, -0.5, 0.35), 26, amp=0.04, t=t)
        return
    # high five: one bolted arm up, the kid slaps it
    sync2(dict(armL=(95, 0), armR=(90, -35), elL=5, elR=10), {})
    WD.settle()
    hand = palm(DK2, "L")
    kq = V(hand.x + 0.55, hand.y)
    KID.set_face("hyped"); KID.pose(kq.x, kq.y, -90, armR=(0, 150), elR=10, armL=(0, 20), elL=20)
    WD.settle()
    impact(t, thigh, (hand + palm(KID, "R")) / 2, 0.9, 0.25)
    ko_stars(t, hd)
    cam(hd + V(-2.2, -0.8, 0.9), (hd + hand) / 2 + V(0.2, 0, 0.2), 26)


SIDEX = HW - 1.5
SHOTS_ = [("s00_hook", None, s00_hook), ("s01_scouts", "01_scouts", s01_scouts), ("s02_drop", "02_drop", s02_drop), ("s03_two", "03_two", s03_two),
          ("s04_hotdog", "04_hotdog", s04_hotdog), ("s05_catches", "05_catches", s05_catches), ("s06_fight", "06_fight", s06_fight), ("s07_kid", "07_kid", s07_kid)]
_st = [0.0 if l is None else L(l) - 0.12 for n, l, f in SHOTS_]
SHOTS = [(n, _st[i], _st[i + 1] if i + 1 < len(_st) else DUR, f, False) for i, (n, l, f) in enumerate(SHOTS_)]
if __name__ == "__main__":
    run(SHOTS, DUR)
