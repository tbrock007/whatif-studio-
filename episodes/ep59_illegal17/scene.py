"""Ep59: In this town, a 17-point lead is illegal (Packers blow 30-13 to the Bills).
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
_R = _rnd.Random(59)
GRN, GLD, WHT_, RED_ = (0.07, 0.24, 0.16), (0.98, 0.74, 0.12), (0.97, 0.97, 0.97), (0.78, 0.08, 0.1)
BLU = (0.06, 0.2, 0.62)
NAVY = (0.06, 0.08, 0.18)
CHEESE = (1.0, 0.78, 0.12)
BLK = (0.07, 0.07, 0.08)
_before = set(bpy.data.objects)
build_field(endzone=GRN, crowd_cols=[GRN, GLD, WHT_, GRN, GLD, (0.2, 0.2, 0.22)])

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


random.seed(59)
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


def GBK(n):
    return dict(football=True, helmet=GLD, helmet_stripe=GRN, jersey=GRN, trim=GLD, shorts=GLD, socks=GRN, shoes=BLK, sleeves=True, number=n)


def BUK(n):
    return dict(football=True, helmet=WHT_, helmet_stripe=RED_, jersey=BLU, trim=RED_, shorts=WHT_, socks=BLU, shoes=BLK, sleeves=True, number=n)


GB = [BG(f"gb{k}", (1.95, 1.9, 1.85, 1.88)[k], GBK(n), dict(skin=SKINS[(1, 0, 3, 4)[k]], build=(1.7, 1.35, 1.2, 1.25)[k]))
      for k, n in enumerate((63, 33, 12, 87))]
KICKER = BG("kicker", 1.8, GBK(6), dict(skin=SKINS[1], build=1.0))
ALLEN = BG("allen", 1.98, BUK(17), dict(skin=SKINS[1], build=1.3))
BUF = [BG(f"bu{k}", 1.9, BUK(n), dict(skin=SKINS[(0, 5)[k]], build=1.35)) for k, n in enumerate((26, 1))]
COPKIT = dict(jersey=NAVY, trim=(0.85, 0.7, 0.2), pants=NAVY, shoes=BLK, sleeves=True)
COPS = [BG(f"cop{k}", 1.85, COPKIT, dict(skin=SKINS[(1, 0, 4, 2, 5, 3)[k]], build=1.3, hair=(0.12, 0.09, 0.06), hair_style="short",
                                         visor=NAVY, shades=(0.04, 0.04, 0.05) if k % 2 else None)) for k in range(6)]
COACH = BG("coach", 1.82, dict(jersey=GRN, trim=GLD, pants=(0.12, 0.12, 0.14), shoes=BLK, sleeves=True),
           dict(skin=SKINS[1], build=1.2, hair=(0.25, 0.18, 0.12), hair_style="short", visor=GRN), FACES)
MASCOT = BG("mascot", 1.9, dict(jersey=CHEESE, trim=CHEESE, pants=CHEESE, shoes=BLK, sleeves=True), dict(skin=CHEESE, build=1.3), FACES)
FANS = [BG(f"fan{k}", 1.8, dict(jersey=(GRN, GLD, GRN, (0.85, 0.85, 0.85))[k], trim=WHT_, pants=(0.2, 0.22, 0.35), shoes=BLK, sleeves=True),
           dict(skin=SKINS[(1, 3, 4, 0)[k]], build=1.15 + 0.1 * (k % 2), hair=(0.2, 0.14, 0.08), hair_style="short",
                beard=(0.2, 0.14, 0.08) if k == 1 else None), FACES) for k in range(4)]
ME = BG("me", 1.78, dict(jersey=(0.42, 0.43, 0.46), trim=(0.42, 0.43, 0.46), pants=(0.15, 0.17, 0.25), shoes=WHT_, sleeves=True),
        dict(skin=SKINS[4], build=1.0, hair=(0.3, 0.2, 0.1), hair_style="short"), FACES)
PEOPLE = [*GB, KICKER, ALLEN, *BUF, *COPS, COACH, MASCOT, *FANS, ME]
WD.settle()

# ---- cop hats: flat crown + badge on top of the visor band
for g in COPS + [COACH]:
    s = g.s
    top = cyl(g.hw * 1.12, 0.09 * s, (0, 0.01 * s, 0.6 * s), M("capm" + ("c" if g is COACH else ""), GRN if g is COACH else NAVY), g.neck, verts=10)
    if g is not COACH:
        cube((0.05 * s, 0.01, 0.05 * s), (0, g.hd * 1.12, 0.58 * s), M("badgem", (0.95, 0.78, 0.25)), g.neck)
# ---- coach headset
for sx in (-1, 1):
    cube((0.03, 0.08, 0.1), (sx * COACH.hw * 1.08, 0, 0.28 * COACH.s), M("headset", (0.05, 0.05, 0.06)), COACH.neck)
_mic = cube((0.02, 0.16, 0.02), (COACH.hw * 0.9, COACH.hd * 0.7, 0.16 * COACH.s), M("headset", (0.05, 0.05, 0.06)), COACH.neck)


def wedge(name, r, depth, loc=(0, -3000, -500), parent=None):
    """foam cheese wedge: a 3-sided prism, holes on the faces"""
    o = cyl(r, depth, loc, M("cheese", CHEESE), parent, verts=3)
    for k in range(3):
        a = k * TAU / 3 + 0.4
        d = cyl(r * 0.16, 0.02, (r * 0.45 * math.cos(a), r * 0.45 * math.sin(a), depth / 2 + 0.005), M("holes", (0.85, 0.6, 0.05)), o, verts=8)
    return o


# mascot: huge wedge for a body
MW = wedge("mascotwedge", 0.75, 0.6)


def mascot_wedge(fall=0.0):
    """the costume: a huge wedge around the mascot's body, triangle face to the front"""
    WD.settle()
    c = MASCOT.torso.matrix_world.translation
    yaw = MASCOT.root.rotation_euler.z
    MW.rotation_mode = "XYZ"
    if fall <= 0:
        MW.location = c + V(0, 0, 0.35); MW.rotation_euler = (math.pi / 2, -math.pi / 2, yaw)
    else:
        MW.location = c + V(0, 0, 0.35 * (1 - fall) + 0.05); MW.rotation_euler = (math.pi / 2 - math.radians(88) * fall, -math.pi / 2, yaw)
# cheese hats (worn or thrown)
HATS = []
for k in range(4):
    h = wedge(f"hat{k}", 0.26, 0.2)
    HATS.append(h)
COPHAT = wedge("cophat", 0.3, 0.24)

# ================================================================ props
BALL = make_football(); BALL.location = (0, -3000, -500); BALL.scale = tuple(v * 1.6 for v in BALL.scale)
GLOWR = STR.glow("sirenr", (1.0, 0.08, 0.06), 8.0)
GLOWB = STR.glow("sirenb", (0.1, 0.25, 1.0), 8.0)
# police car on the sideline
PCAR = STR.Car("pcar", "sedan", (0.95, 0.95, 0.96), tint=True)
PCR = PCAR.root
cube((1.6, 0.35, 0.16), (0, 0.1, 1.62), M("lbar", (0.1, 0.1, 0.12)), PCR)
LB_R = cube((0.7, 0.3, 0.14), (-0.42, 0.1, 1.72), GLOWR, PCR)
LB_B = cube((0.7, 0.3, 0.14), (0.42, 0.1, 1.72), GLOWB, PCR)
cube((0.02, 2.6, 0.45), (-0.97, 0.0, 0.62), M("pstripe", NAVY), PCR)
cube((0.02, 2.6, 0.45), (0.97, 0.0, 0.62), M("pstripe", NAVY), PCR)
# helicopter
HELI = empty("heli")
HM_ = M("helim", (0.1, 0.12, 0.2))
cube((1.6, 3.4, 1.5), (0, 0, 0), HM_, HELI)
cube((1.4, 0.05, 0.8), (0, 1.72, 0.2), M("helig", (0.35, 0.55, 0.7)), HELI)
_tb = cyl(0.22, 4.0, (0, -3.6, 0.3), HM_, HELI); _tb.rotation_euler = (math.pi / 2, 0, 0)
cube((0.1, 0.8, 1.0), (0, -5.5, 0.6), HM_, HELI)
for sx in (-1, 1):
    cube((0.1, 3.2, 0.1), (sx * 0.8, 0, -1.05), HM_, HELI)
ROTOR = empty("rotor", (0, 0, 0.95), HELI)
cube((8.0, 0.3, 0.05), (0, 0, 0), M("rotorm", (0.05, 0.05, 0.06)), ROTOR)
cube((0.3, 8.0, 0.05), (0, 0, 0), M("rotorm", (0.05, 0.05, 0.06)), ROTOR)
SPOTM = STR.glow("spot", (1.0, 0.97, 0.8), 2.0, alpha=0.25)
bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=4.0, radius2=0.3, depth=14, location=(0, 0, -7.8))
BEAM = bpy.context.object; BEAM.data.materials.append(SPOTM); BEAM.visible_shadow = False; BEAM.parent = HELI; BEAM.hide_render = True
HELI.location = (0, -3000, -500)
# sparks for the taser
SPARKM = STR.glow("spark", (0.4, 0.7, 1.0), 9.0)
SPARKS = [ico(f"spark{k}", 0.05, (0, -3000, -500), SPARKM, None, 1) for k in range(14)]
TASER = cube((0.08, 0.22, 0.1), (0, -3000, -500), M("taserm", (0.95, 0.85, 0.1)))
WIRE = [cube((0.015, 0.015, 0.015), (0, -3000, -500), SPARKM) for k in range(10)]
# railing for the front row
RAILM = M("rail", (0.55, 0.57, 0.6))
RAILY = 0.0
RAILX = HW + 2.2
cube((0.1, 9.0, 0.1), (RAILX, RAILY, 1.1), RAILM)
for k in range(7):
    cube((0.08, 0.08, 1.1), (RAILX, RAILY - 4.2 + k * 1.4, 0.55), RAILM)
cube((2.6, 10.0, 0.3), (RAILX + 1.4, RAILY, 0.15), M("standfloor", (0.2, 0.22, 0.28)))
# confetti
CONF = [cube((0.09, 0.09, 0.015), (0, -3000, -500), STR.glow(f"conf{k % 4}", ((1, 0.85, 0.2), (0.1, 0.55, 0.25), (1, 1, 1), (0.98, 0.74, 0.12))[k % 4], 1.5))
        for k in range(70)]
# phone
PHONE = cube((0.09, 0.015, 0.17), (0, -3000, -500), M("phonem", (0.05, 0.05, 0.06)))
SCREEN = cube((0.075, 0.004, 0.15), (0, -0.01, 0), STR.glow("screen", (0.7, 0.85, 1.0), 3.0), PHONE)

# ================================================================ bedroom (far off the field)
BX, BY = 400.0, 0.0
WALLM = M("bwall", (0.16, 0.18, 0.28)); FLOORM = M("bfloor", (0.22, 0.16, 0.12))
cube((7, 7, 0.1), (BX, BY, -0.05), FLOORM)
# back wall at y = BY+2 with a window hole x in [-0.8, 0.8], z in [1.0, 2.2]
WY = BY + 2.0
cube((2.7, 0.2, 3.2), (BX - 0.8 - 1.35, WY, 1.6), WALLM)
cube((2.7, 0.2, 3.2), (BX + 0.8 + 1.35, WY, 1.6), WALLM)
cube((1.6, 0.2, 1.0), (BX, WY, 0.5), WALLM)
cube((1.6, 0.2, 1.0), (BX, WY, 2.7), WALLM)
FRM = M("wframe", (0.85, 0.85, 0.82))
for (sx, sz, x, z) in ((1.7, 0.08, 0, 1.0), (1.7, 0.08, 0, 2.2), (0.08, 1.3, -0.82, 1.6), (0.08, 1.3, 0.82, 1.6), (0.05, 1.2, 0, 1.6)):
    cube((sx, 0.26, sz), (BX + x, WY, z), FRM)
cube((0.2, 7, 3.2), (BX - 3.4, BY, 1.6), WALLM)
# night outside + flashing lights
cube((12, 0.2, 8), (BX, WY + 5.0, 2.0), M("night", (0.02, 0.03, 0.08)))
FLR = cube((2.5, 0.1, 2.5), (BX - 2.2, WY + 4.6, 1.4), GLOWR)
FLB = cube((2.5, 0.1, 2.5), (BX + 2.2, WY + 4.6, 1.4), GLOWB)
# bed
cube((1.8, 2.4, 0.45), (BX + 0.9, BY + 0.6, 0.25), M("bedm", (0.12, 0.16, 0.32)))
cube((1.8, 0.2, 1.0), (BX + 0.9, BY + 1.85, 0.5), M("headboard", (0.25, 0.17, 0.1)))
cube((0.7, 0.4, 0.18), (BX + 0.9, BY + 1.5, 0.56), M("pillow", (0.9, 0.9, 0.92)))
LAMP = cube((0.3, 0.3, 0.3), (BX - 1.5, BY + 1.5, 0.8), STR.glow("lamp", (1.0, 0.75, 0.4), 1.2))
cube((0.5, 0.5, 0.65), (BX - 1.5, BY + 1.5, 0.33), M("nightstand", (0.25, 0.17, 0.1)))

PROPS = [MW, BALL, POW, *SMOKE, *STARS, *SPARKS, TASER, *WIRE, *CONF, PHONE, *HATS, COPHAT, HELI]
BASESC = {o.name: tuple(o.scale) for o in PROPS}
WD.settle()


# ================================================================ helpers
def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    park(*PROPS)
    PCR.location = (0, -3000, -500)
    for o in PROPS:
        o.scale = BASESC[o.name]; o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0)
    sirens(t, False)


def sirens(t, on, hz=3.0):
    a = on and (t * hz) % 1 < 0.5
    STR.set_glow(GLOWR, 9.0 if a else (1.0 if on else 0.3))
    STR.set_glow(GLOWB, 9.0 if (on and not a) else (1.0 if on else 0.3))


def fwd(face):
    return V(math.sin(math.radians(face)), math.cos(math.radians(face)), 0)


def face_to(a, b):
    return math.degrees(math.atan2(b.x - a.x, b.y - a.y))


def palm(g, side="R"):
    WD.settle(); return g.limbs[side]["hand"].matrix_world.translation.copy()


def kneel(g, p, face, ex="sad", **kw):
    g.set_face(ex)
    g.pose(p.x, p.y, face, knL=90, knR=90, legL=10, legR=10, crouch=0.62, lean=10, **kw)


def hat_on(h, g, tilt=0.0):
    WD.settle()
    hd = g.neck.matrix_world.translation + V(0, 0, 0.74 * g.s)
    h.location = hd; h.rotation_mode = "XYZ"
    yaw = g.root.rotation_euler.z
    h.rotation_euler = (math.pi / 2, -math.pi / 2 + tilt, yaw)


def salute(g, p, face, ex="stern"):
    g.set_face(ex)
    g.pose(p.x, p.y, face, armR=(85, 40), elR=120, armL=(0, 6), elL=5, head=-4)


def beg(g, p, face, t, ex="sad", ph=0.0):
    w = 10 * math.sin(t * 9 + ph)
    g.set_face(ex)
    g.pose(p.x, p.y, face, armL=(75 + w, -18), armR=(75 + w, 18), elL=95, elR=95, lean=14, head=-10)


def celebrate(g, p, face, t, ph=0.0, ex="hyped", hop=0.35):
    arms_up(g, p, face, ex, t + ph)
    z = hop * abs(math.sin(t * 7 + ph))
    g.root.location.z += z
    WD.settle()


def flee(g, p, face, t):
    walk(g, p, face, t, "scared", run=True)


def run_to(g, a, b, t, t0, dur, ex="determined"):
    u = clamp((t - t0) / dur)
    p = a.lerp(b, u)
    if 0 < u < 1:
        walk(g, p, face_to(a, b), t, ex, run=True)
    else:
        stand(g, p, face_to(a, b), ex)
    return p


def confetti(t, t0, c, spread=4.0, h=7.0):
    for k, o in enumerate(CONF):
        fx = math.sin(k * 12.9898) * spread; fy = math.sin(k * 78.233) * spread
        z = h - ((t - t0) * 2.0 + (k * 0.37) % h) % h
        o.location = c + V(fx, fy, z); o.rotation_euler = (t * 3 + k, t * 2.3 + k * 0.5, k)


# ================================================================ spots
SCRIM = V(0, 8.0)                       # Packers drive toward +y; Lambeau-ish crowd all round
SIDEX = HW - 1.5


def formation(t, ex="determined", y=None):
    y = SCRIM.y if y is None else y
    for k, g in enumerate(GB):
        p = V((-1.4, 0.0, 0.0, 6.0)[k], y + (0.1, -4.0, -1.0, 0.0)[k])
        if k == 0:
            stand(g, p, 0, ex, crouch=0.35, lean=30, armL=(45, 5), armR=(45, -5), knL=40, knR=40)
        elif k == 2:
            stand(g, p, 0, ex, crouch=0.15, armL=(50, 10), armR=(50, -10), elL=40, elR=40)
        else:
            stand(g, p, 0, ex, crouch=0.2, lean=12, armL=(25, 10), armR=(25, 10))


# ================================================================ shots
def s00_hook(t):
    reset(t)
    tup, tcops, tstorm = W("00_hook", "go"), W("00_hook", "cops"), W("00_hook", "storm")
    if t < tcops - 0.2:
        formation(t, "smug")
        u = ease(clamp(t / 4.4))
        cam(V(lerp(5.0, 2.6, u), SCRIM.y - lerp(9.0, 5.0, u), lerp(4.0, 1.8, u)), V(0, SCRIM.y - 1.5, 1.0), 30)
        return
    a = t - tcops + 0.2
    sirens(t, True)
    for k, g in enumerate(GB):                                     # scatter
        p0 = V((-1.4, 0.0, 0.0, 6.0)[k], SCRIM.y + (0.1, -4.0, -1.0, 0.0)[k])
        d = V((-1, -0.3, 0.4, 1)[k], (0.6, -1, 0.8, 0.3)[k]).normalized()
        flee(g, p0 + d * a * 4.2, face_to(V(0, 0), d), t + k)
    for k, g in enumerate(COPS):
        p0 = V(9.0 + (k % 2) * 1.2, SCRIM.y - 4 + k * 1.4)
        p = p0 + V(-a * 5.0, 0)
        walk(g, p, -90, t + k * 0.4, "stern", run=True)
        g.pose(p.x, p.y, -90, armR=(120, -20), elR=40, legL=30 * math.sin(t * 13 + k), legR=-30 * math.sin(t * 13 + k), lean=14)
    PCAR.drive(13.0 - min(a, 1.2) * 2.5, SCRIM.y - 6.0, -90, dist=0.0)
    cam(V(-3.0, SCRIM.y - 6.5, 1.9), V(3.5, SCRIM.y - 1.0, 1.0), 24, amp=0.05, t=t)


def s01_up(t):
    reset(t)
    tsir, theli, tsome, ttase = W("01_up", "sirens"), W("01_up", "helicopters"), W("01_up", "somebody"), W("01_up", "tased")
    ez = V(0, GL + 4.0)
    if t < tsir - 0.15:                                            # TD party in the end zone
        for k, g in enumerate(GB):
            celebrate(g, ez + V(-3 + k * 2.0, (k % 2) * 1.2), 180, t, k * 0.9)
        cam(V(1.0, GL - 2.0, 1.4), ez + V(0, 0, 1.3), 28)
        return
    if t < theli - 0.1:                                            # SIRENS: car skids in, cops pile out
        sirens(t, True, hz=4)
        a = t - tsir + 0.15
        PCAR.drive(lerp(8.0, 2.0, ease(clamp(a / 0.5))), GL - 1.0, -90 + 20 * (1 - clamp(a / 0.5)), dist=0.0)
        for k, g in enumerate(GB):
            stand(g, ez + V(-3 + k * 2.0, (k % 2) * 1.2), 180 + (k - 1.5) * 20, "shocked", armL=(60, 30), armR=(60, -30), elL=20, elR=20)
        for k, g in enumerate(COPS[:3]):
            p = V(2.5 + k * 1.1, GL - 2.6 + a * 2.5)
            walk(g, p, 0, t + k, "stern", run=True)
        cam(V(-3.5, GL - 9.0, 1.4), V(2.0, GL + 0.5, 1.2), 22, amp=0.04, t=t)
        return
    if t < tsome - 0.1:                                            # HELICOPTERS: dropping in with the spotlight
        sirens(t, True, hz=4)
        a = t - theli + 0.1
        HELI.location = V(0, GL - 2.0, lerp(22.0, 12.0, ease(clamp(a / 0.9))))
        HELI.rotation_euler = (math.radians(-8), math.radians(4 * math.sin(t * 2)), math.radians(15))
        ROTOR.rotation_euler = (0, 0, t * 40)
        for k, g in enumerate(GB):
            stand(g, ez + V(-3 + k * 2.0, (k % 2) * 1.2 - 4.0), 180, "scared", armL=(130, 30), armR=(130, -30), elL=40, elR=40)
        cam(V(7.0, GL - 16.0, 9.0), HELI.location + V(0, 0, -4.0), 26, amp=0.06, t=t)
        return
    # TASED: the cheese mascot gets lit up
    sirens(t, True, hz=4)
    HELI.location = V(-3, GL - 1.0, 13.0); ROTOR.rotation_euler = (0, 0, t * 40)
    HELI.rotation_euler = (math.radians(-8), 0, math.radians(15))
    mp = V(1.2, GL - 4.0)
    cp = V(-1.6, GL - 5.2)
    stand(COPS[0], cp, face_to(cp, mp), "stern", armR=(90, -5), elR=5, armL=(20, 10), lean=6)
    hp = palm(COPS[0], "R")
    TASER.location = hp + V(0, 0, 0.05); TASER.rotation_euler = (0, 0, -math.radians(face_to(cp, mp)))
    zapped = t > ttase - 0.05
    if not zapped:
        MASCOT.set_face("smug"); MASCOT.pose(mp.x, mp.y, 200, armL=(20, 40), armR=(20, 40), elL=20, elR=20); mascot_wedge()
    else:
        a = t - ttase
        if a < 0.9:
            j = math.sin(t * 60)
            MASCOT.set_face("shocked")
            MASCOT.pose(mp.x + 0.04 * j, mp.y, 200, armL=(10, 80 + 15 * j), armR=(10, 80 - 15 * j), elL=5, elR=5, legL=6 * j, legR=-6 * j)
            MASCOT.root.location.z += 0.05 * abs(j); WD.settle(); mascot_wedge()
            for k, o in enumerate(SPARKS):
                ang = k * 0.9 + t * 30
                o.location = head_of(MASCOT) + V(0.7 * math.cos(ang), 0.4 * math.sin(ang * 1.3), -0.6 - 0.9 * ((k * 0.37 + t * 5) % 1))
        else:
            u = ease(clamp((a - 0.9) / 0.35))
            MASCOT.set_face("flop")
            MASCOT.pose(mp.x, mp.y, 200, armL=(10, 80), armR=(10, 80), elL=5, elR=5)
            r = MASCOT.root; r.rotation_mode = "XYZ"; r.rotation_euler = (-math.radians(88) * u, 0, -math.radians(200))
            floor_snap(MASCOT); mascot_wedge(u)
            ko_stars(t, head_of(MASCOT)) if u >= 1 else None
        mc = MASCOT.torso.matrix_world.translation if a < 0.9 else None
        if mc is not None:
            for k, o in enumerate(WIRE):
                u2 = (k + 1) / (len(WIRE) + 1)
                o.location = hp.lerp(mc, u2) + V(0, 0, 0.05 * math.sin(t * 50 + k))
    for k, g in enumerate(GB[:3]):
        stand(g, V(3.4 + k * 1.1, GL - 3.0 + k * 0.8), face_to(V(3.4, GL - 3.0), mp), "shocked", armL=(100, 30), armR=(100, -30), elL=60, elR=60)
    cam(V(-0.2, GL - 11.0, 1.7), V(0.0, GL - 4.2, 1.3), 26, amp=0.05 if zapped else 0.0, t=t)


KSPOT = V(0, -GL + yd(10) + yd(49) - yd(7))         # 59-yard try: snap at the 41, kick from about the 49 (going toward -y goal)
def s02_kick(t):
    reset(t)
    tpan, tsend, tfifty, tfg, tjust, tball = W("02_kick", "panics"), W("02_kick", "sends"), W("02_kick", "fifty"), W("02_kick", "goal"), W("02_kick", "just"), W("02_kick", "ball")
    cp = V(-SIDEX - 0.5, 4.0)
    if t < tsend - 0.1:                                            # LaFleur losing it
        w = math.sin(t * 14)
        COACH.set_face("shocked" if t > tpan - 0.15 else "scared")
        COACH.pose(cp.x, cp.y, 90, armL=(10, 130 + 25 * w), armR=(10, 130 - 25 * w), elL=30, elR=30, head=8 * w)
        for k in range(2):
            stand(COPS[k], cp + V(-1.5, 1.6 + k * 1.2), 90, "stern", armL=(70, -40), armR=(70, 40), elL=110, elR=110)
        hd = head_of(COACH)
        cam(hd + V(2.3, -1.9, -0.1), hd + V(0, 0, -0.3), 30, amp=0.03, t=t)
        return
    kp = KSPOT
    hold_p = kp + V(0.0, -1.3)
    if t < tfg - 0.05:                                             # lining up a 59 yarder
        u = clamp((t - (tfg - 0.6)) / 0.6)
        if u <= 0:
            stand(KICKER, kp + V(-1.6, 1.8), face_to(kp + V(-1.6, 1.8), hold_p), "scared")
        else:
            walk(KICKER, (kp + V(-1.6, 1.8)).lerp(kp + V(-0.25, 0.4), u), face_to(kp, hold_p), t, "determined", run=True)
        kneel(GB[2], hold_p + V(0.5, 0), -90, "determined", armL=(70, 5), elL=20)
        BALL.location = hold_p + V(0, 0, 0.25); BALL.rotation_euler = (0, 0, 0)
        if t < tfifty - 0.1:
            cam(kp + V(3.2, 0.8, 1.2), kp + V(-0.3, -0.2, 0.8), 38)
        else:
            cam(kp + V(1.0, 5.0, 1.2), kp + V(0, -30, 3.0), 22)   # behind the kicker: the posts are a dot
        return
    a = t - tfg + 0.05
    KICKER.set_face("hyped" if a < 0.6 else "shocked")
    KICKER.pose(kp.x, kp.y - 0.4, 180, legR=min(110, a * 600), knR=10, legL=-10, armL=(10, 60), armR=(10, 60), lean=-12)
    kneel(GB[2], hold_p + V(0.5, 0), -90, "shocked", armL=(70, 5), elL=20)
    goal = V(-(HW + 9.0), kp.y - 26.0, 6.0)                        # way wide, into the seats
    u = clamp(a / 2.0)
    BALL.location = WD.ball_arc(hold_p + V(0, 0, 0.25), goal, u, 12.0); BALL.rotation_euler = (u * 30, 0, 0)
    BALL.scale = tuple(v * 3.0 for v in BASESC[BALL.name])
    for k in range(2):
        stand(COPS[k], kp + V(3.5 + k, 2.0), face_to(kp + V(3.5 + k, 2.0), BALL.location), "bored", armL=(70, -40), armR=(70, 40), elL=110, elR=110)
    if t < tjust - 0.1:
        cam(kp + V(3.0, 3.5, 1.4), BALL.location.lerp(kp, 0.35), 22)
    else:                                                          # into the crowd, nowhere near the posts
        cam(kp + V(4.0, 6.0, 2.0), BALL.location.lerp(goal, 0.3), 24)


def s03_fans(t):
    reset(t)
    tthrow, tscore, tplease, tkids = W("03_fans", "throwing"), W("03_fans", "score"), W("03_fans", "please"), W("03_fans", "kids")
    base = V(RAILX + 0.9, RAILY - 2.4)
    for k, g in enumerate(FANS):
        p = base + V(0.1 * (k % 2), k * 1.5)
        thrown = t > tthrow + k * 0.18
        if not thrown:
            g.set_face("sad"); g.pose(p.x, p.y, -90, armL=(30, 20), armR=(30, 20), elL=60, elR=60, lean=6)
            g.root.location.z += 0.3; WD.settle()
            hat_on(HATS[k], g)
        else:
            a = t - (tthrow + k * 0.18)
            if a < 0.5:                                            # wind up and chuck it
                g.set_face("sad"); g.pose(p.x, p.y, -90, armR=(160 - a * 200, -10), elR=20, armL=(30, 20), lean=10)
                g.root.location.z += 0.3; WD.settle()
            else:
                beg(g, p, -90, t, "sad" if t < tscore else "scared", k)
                g.root.location.z += 0.3; WD.settle()
            u = clamp(a / 1.3)
            s0 = p + V(0, 0, 2.6); s1 = V(SIDEX - 3.0 - k * 0.8, p.y + 1.5 * (k - 1.5), 0.15)
            HATS[k].location = WD.ball_arc(s0, s1, u, 2.5); HATS[k].rotation_euler = (math.pi / 2 + u * 9, u * 5, u * 3)
    for k, g in enumerate(BUF):                                    # Bills look at the hats raining on them
        q = V(SIDEX - 4.5 - k * 1.2, RAILY + (k - 0.5) * 2.0)
        stand(g, q, 90, "bored" if t < tscore else "smug", armL=(10, 10), armR=(10, 10))
    if t < tscore - 0.1:
        cam(base + V(-4.6, -2.8, 1.9), base + V(-0.8, 2.2, 1.8), 22)
    elif t < tkids - 0.1:                                          # begging, close
        f = FANS[1]; hd = head_of(f)
        cam(hd + V(-2.4, -1.2, -0.2), hd + V(0, 0.8, -0.4), 26, amp=0.02, t=t)
    else:
        cam(base + V(-3.2, -1.0, 1.4), base + V(0, 2.2, 1.6), 24)


def s04_allen(t):
    reset(t)
    tfive, tcops, tsal, thero = W("04_allen", "five"), W("04_allen", "cops"), W("04_allen", "salute"), W("04_allen", "hero")
    ez = V(0, -GL - 3.0)
    if t < tcops - 0.1:                                            # five times through the green guys
        a = t - L("04_allen")
        u = clamp(a / 2.3)
        p = V(0.5, -GL + 14.0).lerp(ez, u)
        if u < 1:
            walk(ALLEN, p, 180, t, "determined", run=True)
            hold(BALL, ALLEN, "R", off=(0, 0.05, -0.05), rot=(math.pi / 2, 0, 0))
        else:
            arms_up(ALLEN, ez, 0, "hyped", t)
            BALL.location = ez + V(0.6, 0.3, 0.15)
        for k, g in enumerate(GB):                                 # bounced off like pins
            hitu = clamp((u - 0.15 - k * 0.15) / 0.12)
            gp = V((-1.0, 1.4, -1.6, 1.0)[k], -GL + 11.0 - k * 2.4)
            if hitu <= 0:
                stand(g, gp, 0, "determined", crouch=0.2, armL=(60, 20), armR=(60, -20))
            else:
                lie(g, gp.x + (1.6 if k % 2 else -1.6) * hitu, gp.y - 0.4, 90 if k % 2 else -90, "flop")
                if hitu < 1:
                    g.root.location.z += 1.2 * hitu * (1 - hitu) * 4; WD.settle()
        cam(p + V(3.6, -3.2, 1.6), p + V(0, 0.5, 1.0), 24)
        return
    # the salute line
    line_x = -SIDEX + 1.5
    a = t - tcops + 0.1
    for k, g in enumerate(COPS):
        q = V(line_x - 1.2, -GL + 4.0 + k * 1.3)
        if t > tsal - 0.1:
            salute(g, q, 90, "stern" if k % 2 else "hyped")
        else:
            stand(g, q, 90, "stern")
    p = V(line_x, -GL + 2.0 + a * 2.4)
    walk(ALLEN, p, 0, t, "smug")
    if t < thero - 0.1:
        cam(p + V(3.0, 3.2, 1.5), p + V(-0.9, -0.6, 1.3), 24)
    else:
        hd = head_of(ALLEN)
        cam(hd + V(2.0, 2.6, -0.3), hd + V(0, 0, -0.1), 28)
        confetti(t, thero, hd + V(0, 0, -2.0), spread=2.5)


def s05_final(t):
    reset(t)
    tup, tlegal, tgb, twon = W("05_final", "up"), W("05_final", "legal"), W("05_final", "green"), W("05_final", "won")
    c = V(0, 0)
    if t < tgb - 0.1:                                              # cop checks the math: up three, fine
        q = c + V(-1.0, 0)
        COPS[2].set_face("bored" if t < tlegal else "smug")
        if t > tlegal - 0.15:
            COPS[2].pose(q.x, q.y, 90, armR=(90, -10), elR=10, armL=(10, 10))   # thumbs up-ish
        else:
            COPS[2].pose(q.x, q.y, 90, armL=(70, -40), armR=(70, 40), elL=110, elR=110)
        stand(ALLEN, c + V(1.0, 0.3), -90, "smug", armL=(15, 10), armR=(15, 10))
        stand(BUF[0], c + V(1.8, -1.2), -100, "smug")
        sirens(t, False)
        cam(V(0.2, -2.9, 1.5), c + V(0, 0, 1.3), 28)
        return
    # Green Bay parties like they won it all
    a = t - tgb + 0.1
    for k, g in enumerate(GB + [KICKER]):
        celebrate(g, c + V(-3.0 + k * 1.5, 1.0 + (k % 2) * 1.2), 180, t, k * 1.3, ex="hyped")
    COACH.set_face("hyped"); arms_up(COACH, c + V(0, -1.2), 180, "hyped", t + 0.5)
    for k, g in enumerate([ALLEN] + BUF):
        q = c + V(-2.0 + k * 2.0, 6.5)
        g.set_face("stare"); g.pose(q.x, q.y, 180, armL=(20, 50), armR=(20, 50), elL=70, elR=70, head=8)   # shrug
    confetti(t, tgb, c + V(0, 1.0), spread=5.0)
    if t < twon - 0.1:
        cam(V(0.8, -4.8, 1.7), c + V(0, 1.6, 1.4), 22)
    else:
        cam(V(-1.2, -3.2, 0.9), c + V(0, 1.6, 1.9), 20)


def s06_me(t):
    reset(t)
    tup, there, tcop, tand, tcheese = W("06_me", "up"), W("06_me", "there's"), W("06_me", "cop"), W("06_me", "and"), W("06_me", "cheese")
    flash = (t * 3) % 1 < 0.5
    STR.set_glow(GLOWR, 9.0 if flash else 1.0); STR.set_glow(GLOWB, 1.0 if flash else 9.0)
    sp = V(BX + 0.6, BY + 0.2)
    look_back = t > there - 0.2
    sit_at(ME, V(sp.x, sp.y, 0), 180, "scared" if look_back else ("stare" if t < tup else "shocked"),
           armL=(75, -15), armR=(75, 15), elL=80, elR=80, head=(-25 if not look_back else 0))
    if look_back:
        ME.root.rotation_euler.z = -math.radians(180 - 150 * ease(clamp((t - there + 0.2) / 0.4))); WD.settle()
    hold2(PHONE, ME, face=180)
    # the cop at the glass
    cp = V(BX + 0.15, WY + 0.55)
    COPS[3].set_face("stare")
    COPS[3].pose(cp.x, cp.y, 180, armR=(100, -5), elR=60 + (25 * math.sin(t * 10) if t > tcop else 0), armL=(10, 10), lean=12)
    if t > tand - 0.3:
        hat_on(COPHAT, COPS[3])
    if t < there - 0.1:                                            # lit by the phone
        hd = head_of(ME)
        cam(hd + V(0.4, -2.9, 0.3), hd + V(0, 0, -0.35), 28)
    elif t < tand - 0.1:                                           # over the shoulder: the window
        cam(V(BX - 0.6, BY - 2.2, 1.5), V(BX + 0.1, WY, 1.6), 26)
    else:                                                          # push in on the cheese hat
        u = ease(clamp((t - tand) / 1.6))
        hd = head_of(COPS[3])
        cam(V(BX + 0.1, WY - lerp(3.2, 1.7, u), 1.8 + 0.2 * u), hd + V(0, 0, 0.25), 30)


SHOTS_ = [("s00_hook", None, s00_hook), ("s01_up", "01_up", s01_up), ("s02_kick", "02_kick", s02_kick), ("s03_fans", "03_fans", s03_fans),
          ("s04_allen", "04_allen", s04_allen), ("s05_final", "05_final", s05_final), ("s06_me", "06_me", s06_me)]
_st = [0.0 if l is None else L(l) - 0.12 for n, l, f in SHOTS_]
SHOTS = [(n, _st[i], _st[i + 1] if i + 1 < len(_st) else DUR, f, False) for i, (n, l, f) in enumerate(SHOTS_)]
if __name__ == "__main__":
    run(SHOTS, DUR)
