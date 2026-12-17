"""Ep61: What if Bucky Irving actually retired at 24? (retirement home)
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
_R = _rnd.Random(61)
GRN, GLD, WHT_, RED_ = (0.07, 0.24, 0.16), (0.98, 0.74, 0.12), (0.97, 0.97, 0.97), (0.78, 0.08, 0.1)
BLU = (0.06, 0.2, 0.62)
NAVY = (0.06, 0.08, 0.18)
CHEESE = (1.0, 0.78, 0.12)
BLK = (0.07, 0.07, 0.08)
_before = set(bpy.data.objects)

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


random.seed(61)
SC = bpy.context.scene
wn = SC.world.node_tree.nodes["Background"]
wn.inputs[0].default_value = (0.55, 0.7, 0.85, 1); wn.inputs[1].default_value = 0.6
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
GREY, WHITEH = (0.78, 0.78, 0.8), (0.95, 0.95, 0.95)
BUCR, PEW = (0.72, 0.1, 0.12), (0.42, 0.42, 0.44)


def BG(name, h, kit, look, faces=FACES):
    g = Goof(name, h, kit, look, faces=faces)
    blockify(g, kit, look)
    return g


def cardigan(col):
    return dict(jersey=col, trim=(0.9, 0.88, 0.8), pants=(0.45, 0.42, 0.38), shoes=(0.25, 0.18, 0.12), sleeves=True)


BUCKY = BG("bucky", 1.78, dict(jersey=BUCR, trim=PEW, pants=PEW, shoes=WHT_, sleeves=True, number=7), dict(skin=SKINS[0], build=1.15))
OLDS = [BG(f"old{k}", (1.7, 1.68, 1.72, 1.65)[k], cardigan(((0.55, 0.4, 0.3), (0.35, 0.45, 0.4), (0.6, 0.55, 0.4), (0.4, 0.4, 0.55))[k]),
           dict(skin=SKINS[(1, 4, 2, 1)[k]], build=1.05 + 0.1 * (k % 2), hair=(WHITEH, GREY, WHITEH, GREY)[k], hair_style=("short", "buzz", "flat", "short")[k],
                glasses=(k % 2 == 0))) for k in range(4)]
LADY = BG("lady", 1.6, dict(jersey=(0.85, 0.5, 0.6), trim=WHT_, skirt=True, pants=(0.85, 0.5, 0.6), shoes=WHT_, sleeves=True),
          dict(skin=SKINS[1], build=1.05, hair=(0.85, 0.85, 0.9), hair_style="bun", glasses=True, female=True))
NURSES = [BG(f"nurse{k}", 1.75, dict(jersey=((0.4, 0.75, 0.75), (0.95, 0.6, 0.7), (0.4, 0.75, 0.75))[k], trim=WHT_, pants=((0.4, 0.75, 0.75), (0.95, 0.6, 0.7), (0.4, 0.75, 0.75))[k], shoes=WHT_, sleeves=False),
             dict(skin=SKINS[(3, 1, 5)[k]], build=1.35 + 0.1 * k, hair=((0.1, 0.07, 0.05), (0.5, 0.3, 0.1), (0.1, 0.07, 0.05))[k], hair_style=("bun", "ponytail", "buzz")[k], female=k < 2)) for k in range(3)]
LUCK = BG("luck", 1.92, cardigan((0.45, 0.3, 0.2)), dict(skin=SKINS[1], build=1.15, hair=(0.3, 0.2, 0.12), hair_style="short", beard=(0.3, 0.2, 0.12), beard_style="full", glasses=True))
AB = BG("ab", 1.85, dict(jersey=WHT_, trim=WHT_, pants=(0.1, 0.1, 0.12), shoes=WHT_, sleeves=False), dict(skin=SKINS[0], build=1.1, hair=(0.08, 0.06, 0.05), hair_style="short"))
ABB = BG("abb", 1.85, dict(jersey=SKINS[0], trim=SKINS[0], pants=(0.1, 0.1, 0.12), shoes=WHT_, sleeves=False), dict(skin=SKINS[0], build=1.1, hair=(0.08, 0.06, 0.05), hair_style="short"))
GRONK = BG("gronk", 2.0, dict(jersey=(0.95, 0.5, 0.15), stripes=False, trim=(0.2, 0.7, 0.8), pants=(0.75, 0.7, 0.55), shoes=WHT_, sleeves=False),
           dict(skin=SKINS[1], build=1.6, hair=(0.35, 0.25, 0.15), hair_style="short", shades=(0.05, 0.05, 0.06)))
BARRY = BG("barry", 1.75, dict(jersey=(0.0, 0.45, 0.72), trim=(0.75, 0.75, 0.78), shorts=(0.75, 0.75, 0.78), socks=(0.0, 0.45, 0.72), shoes=BLK, sleeves=True, number=20),
           dict(skin=SKINS[0], build=1.1, hair=(0.08, 0.06, 0.05), hair_style="buzz"))
PEOPLE = [BUCKY, *OLDS, LADY, *NURSES, LUCK, AB, ABB, GRONK, BARRY]
WD.settle()

# ================================================================ Sunny Acres (main room, centred on 0,0)
_static = set(bpy.data.objects)
FL1, FL2 = M("tile1", (0.88, 0.86, 0.78)), M("tile2", (0.72, 0.78, 0.7))
for ix in range(-9, 9):
    for iy in range(-8, 8):
        cube((1.0, 1.0, 0.04), (ix + 0.5, iy + 0.5, -0.02), FL1 if (ix + iy) % 2 else FL2)
WALL = M("wallg", (0.72, 0.84, 0.72)); TRIMW = M("trimw", (0.95, 0.93, 0.85))
cube((18, 0.3, 4), (0, 8.15, 2), WALL); cube((0.3, 16, 4), (-9.15, 0, 2), WALL); cube((0.3, 16, 4), (9.15, 0, 2), WALL)
cube((8.2, 0.3, 4), (-4.9, -8.15, 2), WALL); cube((8.2, 0.3, 4), (4.9, -8.15, 2), WALL); cube((1.6, 0.3, 1.4), (0, -8.15, 3.3), WALL)
for y in (8.0, -8.0):
    cube((18, 0.05, 0.2), (0, y, 0.1), TRIMW)
DOOR = cube((1.6, 0.12, 2.6), (0, -8.2, 1.3), M("door", (0.55, 0.35, 0.2)))
cube((0.1, 0.14, 0.1), (0.6, -8.1, 1.2), M("knob", (0.9, 0.8, 0.3)))
_b = sign_text("SUNNY ACRES", 0.7, (0.85, 0.5, 0.1), (0, 0, 0)); _b.location = (0, 7.95, 3.1)
_b2 = sign_text("RETIREMENT HOME", 0.32, (0.3, 0.35, 0.5), (0, 0, 0)); _b2.location = (0, 7.95, 2.45)
for x in (-6, 6):                                                     # windows on the back wall
    cube((2.0, 0.1, 1.3), (x, 7.98, 2.0), M("glass", (0.6, 0.85, 1.0)))
    cube((2.2, 0.12, 0.1), (x, 7.96, 2.7), TRIMW); cube((2.2, 0.12, 0.1), (x, 7.96, 1.3), TRIMW)
# wall clock stuck at 4:00
CLK = (-8.95, -2.0, 2.6)
cyl(0.45, 0.08, CLK, M("clockf", (0.97, 0.97, 0.95)), None, 16).rotation_euler = (0, math.pi / 2, 0)
_h = cube((0.03, 0.05, 0.28), (CLK[0] + 0.06, CLK[1], CLK[2] + 0.13), M("hand", (0.05, 0.05, 0.05)))
_m = cube((0.03, 0.22, 0.05), (CLK[0] + 0.06, CLK[1] + 0.1, CLK[2] + 0.0), M("hand", (0.05, 0.05, 0.05)))
_m.rotation_euler = (math.radians(-30), 0, 0)
# cafeteria counter (left wall)
CNT = M("counter", (0.7, 0.72, 0.75)); TRAY = M("tray", (0.55, 0.42, 0.3))
cube((1.2, 6.0, 1.0), (-8.0, 3.0, 0.5), CNT); cube((0.3, 6.0, 0.06), (-7.3, 3.0, 0.95), M("rail", (0.5, 0.5, 0.52)))
JELM = M("jello", (0.3, 0.9, 0.3))
for k in range(4):
    cube((0.4, 0.3, 0.03), (-7.9, 1.0 + k * 1.3, 1.02), TRAY)
    cube((0.14, 0.14, 0.12), (-7.9, 1.0 + k * 1.3, 1.1), JELM)
# dining tables
TBL = M("table", (0.6, 0.45, 0.3)); CHR = M("chair", (0.35, 0.3, 0.45))
TABLES = [V(2.5, 3.0), V(5.8, 5.2), V(-2.5, 4.5)]
for tp in TABLES:
    cyl(0.9, 0.08, (tp.x, tp.y, 0.78), TBL, None, 12); cyl(0.12, 0.76, (tp.x, tp.y, 0.38), TBL, None, 8)
    for a in range(4):
        ang = a * math.pi / 2 + 0.4
        cube((0.45, 0.45, 0.06), (tp.x + 1.2 * math.cos(ang), tp.y + 1.2 * math.sin(ang), 0.48), CHR)
# shuffleboard court on the floor (right side)
SB = M("sbcourt", (0.25, 0.45, 0.7))
cube((1.4, 7.0, 0.012), (6.5, -4.2, 0.006), SB)
for k in range(3):
    cube((1.4, 0.05, 0.014), (6.5, -1.4 - k * 0.6, 0.008), M("sbline", (0.95, 0.95, 0.95)))
# bingo table
cube((3.4, 1.0, 0.08), (-3.5, -3.0, 0.78), TBL); cube((0.1, 0.8, 0.76), (-5.0, -3.0, 0.38), TBL); cube((0.1, 0.8, 0.76), (-2.0, -3.0, 0.38), TBL)
for k in range(4):
    cube((0.3, 0.3, 0.01), (-4.6 + k * 0.75, -3.0, 0.83), M("card", (0.97, 0.97, 0.9)))
CAGE = ico("bingocage", 0.25, (-3.5, -2.2, 1.1), M("cage", (0.9, 0.75, 0.2)), None, 1)
_bg = sign_text("BINGO", 0.35, (0.9, 0.2, 0.25), (0, 0, 0)); _bg.location = (-3.5, -1.95, 1.65)
# front desk by the door
cube((2.4, 0.8, 1.1), (3.4, -6.2, 0.55), M("desk", (0.6, 0.45, 0.3)))
BELL = cyl(0.08, 0.06, (3.0, -6.2, 1.13), M("bellm", (0.9, 0.8, 0.3)), None, 10)
_d = sign_text("CHECK IN", 0.22, (0.2, 0.25, 0.4), (0, 0, 0)); _d.location = (3.4, -5.78, 1.4); _d.rotation_euler = (math.pi / 2, 0, math.pi)
# armchairs (Luck's corner)
ARM = M("armchair", (0.55, 0.25, 0.25))
LCH = V(-6.5, -6.0)
cube((1.0, 0.9, 0.5), (LCH.x, LCH.y, 0.25), ARM); cube((1.0, 0.2, 1.0), (LCH.x, LCH.y - 0.4, 0.6), ARM)
cube((0.9, 0.7, 0.45), (LCH.x + 1.6, LCH.y, 0.22), M("tv", (0.15, 0.15, 0.17)))
merge_static([o for o in bpy.data.objects if o not in _static and o.parent is None and o not in (DOOR, CAGE, BELL)], "home_static")

# ---- hallway set at x = 60 (long corridor along y)
HX = 60.0
_static = set(bpy.data.objects)
cube((3.0, 40, 0.04), (HX, 0, -0.02), M("hallfloor", (0.8, 0.78, 0.7)))
for sx in (-1, 1):
    cube((0.2, 40, 3.2), (HX + sx * 1.6, 0, 1.6), WALL)
    for k in range(-8, 9):
        if k % 2 == 0:
            cube((0.05, 1.0, 2.2), (HX + sx * 1.48, k * 2.0, 1.1), M("hdoor", (0.6, 0.42, 0.25)))
        cube((0.08, 0.08, 0.1), (HX + sx * 1.45, k * 2.0, 2.6), M("hlight", (1.0, 0.95, 0.8)))
cube((3.0, 0.05, 0.25), (HX, 0, 0.12), TRIMW)
merge_static([o for o in bpy.data.objects if o not in _static and o.parent is None], "hall_static")

# ---- the hidden back room at x = 120 (dark, one lamp)
RX = 120.0
_static = set(bpy.data.objects)
cube((8, 8, 0.04), (RX, 0, -0.02), M("rfloor", (0.18, 0.14, 0.12)))
for sx in (-1, 1):
    cube((0.2, 8, 3.2), (RX + sx * 4.0, 0, 1.6), M("rwall", (0.16, 0.18, 0.24)))
cube((8, 0.2, 3.2), (RX, 4.0, 1.6), M("rwall", (0.16, 0.18, 0.24)))
SHELF = M("shelf", (0.4, 0.26, 0.15))
cube((2.2, 0.5, 2.6), (RX - 2.5, -3.6, 1.3), SHELF)
for k in range(4):
    for j in range(5):
        cube((0.12, 0.3, 0.4), (RX - 3.3 + j * 0.35, -3.4, 0.4 + k * 0.62), M(f"book{(k + j) % 3}", ((0.6, 0.15, 0.15), (0.15, 0.3, 0.6), (0.5, 0.45, 0.2))[(k + j) % 3]))
LAMPB = cube((0.4, 0.4, 0.4), (RX + 2.8, 3.2, 2.6), STR.glow("lamp", (1.0, 0.85, 0.5), 3.0))
_tr = cube((1.0, 2.0, 0.25), (RX + 1.5, 1.0, 0.12), M("treadmill", (0.1, 0.1, 0.12)))
cube((0.9, 0.1, 1.1), (RX + 1.5, 1.95, 0.6), M("treadmill", (0.1, 0.1, 0.12)))
for k, (yr, tx) in enumerate(((1999, 0), (2000, 1))):
    pass
_note = sign_text("SINCE 1999", 0.3, (0.95, 0.85, 0.5), (0, 0, 0)); _note.location = (RX, 3.85, 2.2)
merge_static([o for o in bpy.data.objects if o not in _static and o.parent is None and o is not LAMPB], "room_static")

# ================================================================ props
PHONE = cube((0.09, 0.015, 0.17), (0, -3000, -500), M("phonem", (0.05, 0.05, 0.06)))
SCREEN = cube((0.075, 0.004, 0.15), (0, -0.01, 0), STR.glow("screen", (0.7, 0.85, 1.0), 3.0), PHONE)
BAG = cube((0.55, 0.3, 0.3), (0, -3000, -500), M("duffel", (0.15, 0.15, 0.17)))
WALKER = empty("walker")
WK = M("walkerm", (0.75, 0.76, 0.8))
for sx in (-1, 1):
    for sy in (-1, 1):
        cube((0.04, 0.04, 0.85), (sx * 0.28, sy * 0.2, 0.42), WK, WALKER)
    cube((0.04, 0.45, 0.04), (sx * 0.28, 0, 0.85), WK, WALKER)
cube((0.6, 0.04, 0.04), (0, 0.2, 0.85), WK, WALKER)
for sx in (-1, 1):
    for sy in (-1, 1):
        cube((0.09, 0.09, 0.09), (sx * 0.28, sy * 0.2, 0.04), M("tennisball", (0.85, 0.95, 0.2)), WALKER)
MYTRAY = empty("mytray")
cube((0.42, 0.3, 0.03), (0, 0, 0), TRAY, MYTRAY)
JELLO = cube((0.16, 0.16, 0.14), (0, 0, 0.08), JELM, MYTRAY)
JELLO2 = cube((0.16, 0.16, 0.14), (0, -3000, -500), JELM)
PAPER = cube((0.3, 0.02, 0.38), (0, -3000, -500), M("paper", (0.97, 0.97, 0.92)))
PEN = cube((0.02, 0.02, 0.15), (0, -3000, -500), M("pen", (0.1, 0.2, 0.6)))
SUIT = cube((0.5, 0.22, 0.7), (0, -3000, -500), M("suitcase", (0.9, 0.2, 0.25)))
PUCK = cyl(0.14, 0.05, (0, -3000, -500), M("puck", (0.9, 0.3, 0.2)), None, 10)
SHIRTBITS = [cube((0.22, 0.03, 0.18), (0, -3000, -500), M("tee", (0.97, 0.97, 0.97))) for k in range(6)]
BCARD = cube((0.3, 0.3, 0.01), (0, -3000, -500), M("card2", (0.97, 0.97, 0.9)))
DUST = STR.glow("dust", (1.0, 1.0, 1.0), 1.0, alpha=0.8)
TRAIL = [ico(f"trail{k}", 0.25, (0, -3000, -500), DUST, None, 1) for k in range(10)]
JBASE = tuple(JELLO.scale)
PROPS = [PHONE, BAG, WALKER, MYTRAY, JELLO2, PAPER, PEN, SUIT, PUCK, *SHIRTBITS, BCARD, *TRAIL, POW, *SMOKE, *STARS]
BASESC = {o.name: tuple(o.scale) for o in PROPS}
WD.settle()


# ================================================================ helpers
def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    park(*PROPS)
    for o in PROPS:
        o.scale = BASESC[o.name]; o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0)
    JELLO.location = (0, 0, 0.08); JELLO.scale = JBASE
    DOOR.rotation_euler = (0, 0, 0); DOOR.location = (0, -8.2, 1.3)


def face_to(a, b):
    return math.degrees(math.atan2(b.x - a.x, b.y - a.y))


def palm(g, side="R"):
    WD.settle(); return g.limbs[side]["hand"].matrix_world.translation.copy()


REST = dict(armL=(4, 12), armR=(4, 12), elL=15, elR=15)
OLDP = dict(armL=(10, 10), armR=(10, 10), elL=25, elR=25, lean=14, head=10)       # stooped


def old_stand(g, p, face, ex="bored", **kw):
    a = dict(OLDP); a.update(kw)
    stand(g, p, face, ex, crouch=0.08, **a)


def shuffle(g, p, face, t, ex="bored", speed=4.0):
    s_ = math.sin(t * speed)
    g.set_face(ex)
    g.pose(p.x, p.y, face, legL=10 * s_, legR=-10 * s_, armL=(10, 10), armR=(10, 10), elL=25, elR=25, lean=16, head=10, crouch=0.08)


def sit(g, p, face, ex="bored", **kw):
    a = dict(armL=(40, 10), armR=(40, 10), elL=50, elR=50); a.update(kw)
    sit_at(g, V(p.x, p.y, 0), face, ex, **a)


def jolt(t, hits, rate=9.0):
    past = [h for h in hits if h <= t]
    return math.exp(-(t - max(past)) * rate) if past else 0.0


def launch(g, t, t0, a, b, face, dur=0.55, h=1.4, ex="shocked"):
    u = (t - t0) / dur
    if u < 1:
        g.set_face(ex)
        p = a.lerp(b, u)
        g.pose(p.x, p.y, face, armL=(160, 40), armR=(160, -40), legL=30, legR=-20, lean=-30)
        WD.settle(); g.root.location.z += h * 4 * u * (1 - u)
        return False
    lie(g, b.x, b.y, face + 180, "flop", arms=(170, 40))
    ko_stars(t, head_of(g))
    return True


def background_olds(t, skip=()):
    """the regulars, always somewhere: two at a table, one at shuffleboard"""
    tp = TABLES[0]
    if 0 not in skip:
        sit(OLDS[0], tp + V(1.2 * math.cos(0.4), 1.2 * math.sin(0.4)), face_to(tp + V(1.2 * math.cos(0.4), 1.2 * math.sin(0.4)), tp), "bored")
    if 1 not in skip:
        a2 = 0.4 + math.pi
        sit(OLDS[1], tp + V(1.2 * math.cos(a2), 1.2 * math.sin(a2)), face_to(tp + V(1.2 * math.cos(a2), 1.2 * math.sin(a2)), tp), "smug")


# ================================================================ shots
def s00_hook(t):
    reset(t)
    tseven, tchecks, thome = W("00_hook", "seven"), W("00_hook", "checks"), W("00_hook", "home")
    if t < tchecks - 0.1:                                          # posting "7 out" on the phone
        BUCKY.set_face("sad" if t < tseven else "stern")
        BUCKY.pose(0, -11.0, 180, armL=(45, -10), armR=(45, 10), elL=95, elR=95, head=18)
        hold2(PHONE, BUCKY, face=180)
        hd = head_of(BUCKY)
        u = ease(clamp(t / 3.0))
        cam(hd + V(0.3, -lerp(3.6, 1.6, u), lerp(0.2, -0.1, u)), hd + V(0, 0, -0.3), 28)
        return
    # walks in through the front door with his bag
    a = t - tchecks + 0.1
    DOOR.rotation_euler = (0, 0, -min(1.4, a * 3.0)); DOOR.location = (-0.8 + 0.8 * math.cos(min(1.4, a * 3.0)), -8.2 - 0.8 * math.sin(min(1.4, a * 3.0)), 1.3)
    p = V(0, -9.2 + a * 1.6)
    walk(BUCKY, p, 0, t, "sad", speed=6)
    hold(BAG, BUCKY, "R", off=(0, 0, -0.15)); BAG.scale = BASESC[BAG.name]
    background_olds(t)
    shuffle(OLDS[2], V(6.5, -3.0), 0, t, "bored")
    cam(V(2.2, -3.5, 1.9), p + V(0, 0, 1.2), 24)


def s01_home(t):
    reset(t)
    tjell, tdinner, tbucky = W("01_home", "jell-o"), W("01_home", "dinner"), W("01_home", "bucky")
    background_olds(t)
    if t < tjell - 0.1:                                            # shuffleboard
        a = t - L("01_home")
        old_stand(OLDS[2], V(6.5, -6.9), 0, "determined", armR=(70, 0), elR=10 + 20 * math.sin(a * 3), lean=30)
        PUCK.location = V(6.5, -6.3 + min(4.5, a * 3.0), 0.04); PUCK.scale = BASESC[PUCK.name]
        cam(V(7.7, -7.7, 1.1), V(6.4, -4.0, 0.4), 24)
    elif t < tdinner - 0.1:                                        # the Jell-O wobbles
        a = t - tjell
        tp = TABLES[0]
        b_ = BASESC[JELLO2.name]; w_ = 0.18 * math.sin(a * 25) * math.exp(-a * 1.5)
        JELLO2.location = tp + V(0, 0, 0.9); JELLO2.scale = (b_[0] * (1 + w_), b_[1] * (1 - w_), b_[2] * (1 - 0.5 * w_))
        cam(tp + V(0.6, -1.0, 1.1), tp + V(0, 0, 0.9), 30)
    elif t < tbucky - 0.1:                                         # the clock
        cam(V(CLK[0] + 2.2, CLK[1] - 0.4, CLK[2]), V(*CLK), 30)
    else:                                                          # Bucky in the middle of it, youngest by 60 years
        bp = V(0.6, 0.2)
        stand(BUCKY, bp, 180, "stare", **REST)
        shuffle(OLDS[2], V(-1.0, -0.8), 60, t, "bored")
        shuffle(OLDS[3], V(1.9, -1.2), -40, t + 1, "bored")
        LADY.set_face("smug"); LADY.pose(-0.6, 1.4, 160, **REST)
        cam(bp + V(0.5, -4.0, 1.4), bp + V(0, 0, 1.0), 24)


def s02_walker(t):
    reset(t)
    tstiff, tfumb, tjell = W("02_walker", "stiff"), W("02_walker", "fumbles"), W("02_walker", "jell-o")
    bp = V(-6.2, 2.4); op = V(-6.2, 3.4)
    background_olds(t)
    if t < tstiff - 0.15:                                          # in line, tray in hand, grandpa in front
        stand(BUCKY, bp, 0, "smug", armL=(50, 10), armR=(50, -10), elL=80, elR=80)
        MYTRAY.location = (palm(BUCKY, "L") + palm(BUCKY, "R")) / 2 + V(0, 0.1, 0.02)
        old_stand(OLDS[3], op, 180, "stern", armL=(55, 10), armR=(55, -10), elL=20, elR=20)
        WALKER.location = op + V(0, -0.5, 0); WALKER.rotation_euler = (0, 0, math.pi)
        if t < W("02_walker", "ninety") - 0.1:
            cam(bp + V(2.4, -1.6, 1.5), (bp + op) / 2 + V(0, 0, 1.1), 26)
        else:                                                      # meet grandpa
            hd = head_of(OLDS[3])
            cam(hd + V(0.8, -1.4, -0.1), hd + V(0, 0, -0.2), 30)
        return
    a = t - tstiff + 0.15
    # stiff arm: grandpa's arm snaps straight into Bucky's facemask, Bucky goes flying
    old_stand(OLDS[3], op, 180, "stern", armR=(90, -4), elR=4, armL=(55, 10), elL=20, lean=4)
    WALKER.location = op + V(0.4, -0.5, 0); WALKER.rotation_euler = (0, 0, math.pi)
    impact(t, tstiff - 0.1, bp + V(0, 0.4, 1.6), 1.0, 0.22)
    land = bp + V(0.6, -3.2)
    launch(BUCKY, t, tstiff, bp, land, 0, dur=0.6, h=1.2)
    u = clamp(a / 0.9)                                             # tray + Jell-O fly
    MYTRAY.location = WD.ball_arc(bp + V(0, 0.2, 1.1), bp + V(1.6, -1.0, 0.0), u, 1.6); MYTRAY.rotation_euler = (u * 9, u * 4, 0)
    if t >= tfumb:
        JELLO.location = MYTRAY.matrix_world.inverted() @ (land + V(0.1, 0.9, 0.06 + 0.12 * abs(math.sin((t - tfumb) * 12)) * math.exp(-(t - tfumb) * 3)))
    if t < tfumb - 0.1:
        cam(bp + V(3.0, -1.8, 1.5), bp + V(0, -0.8, 1.0), 24, amp=0.05 if a < 0.4 else 0.0, t=t)
    else:                                                          # the Jell-O on the floor, wobbling
        cam(land + V(1.7, 1.0, 0.9), land + V(0.0, 0.45, 0.15), 26)


def s03_luck(t):
    reset(t)
    tret, tcross, thap = W("03_luck", "retired"), W("03_luck", "crosswords"), W("03_luck", "never")
    lp = LCH + V(0, 0.15)
    sit(LUCK, lp, 0, "smug" if t < thap - 0.1 else "hyped", armL=(55, 5), armR=(55, -5), elL=70, elR=70 + 10 * math.sin(t * 6))
    hold2(PAPER, LUCK, face=0); PAPER.scale = BASESC[PAPER.name]
    PEN.location = palm(LUCK, "R") + V(0, 0, 0.05)
    bp = lp + V(1.3, 0.9)
    stand(BUCKY, bp, face_to(bp, lp), "shocked" if t < tcross else "stare", armL=(6, 10), armR=(70, -10), elR=90)
    if t < tret - 0.1:
        cam(lp + V(1.2, 3.2, 1.3), lp + V(0.5, 0.3, 0.9), 24)
    elif t < thap - 0.1:
        hd = head_of(LUCK)
        cam(hd + V(0.4, 1.6, 0.0), hd + V(0, 0, -0.3), 30)
    else:
        hd = head_of(LUCK)
        cam(hd + V(-0.2, 1.2, 0.1), hd + V(0, 0, -0.05), 32)       # the happiest man alive


def s04_ab(t):
    reset(t)
    trips, tquits, tgame = W("04_ab", "rips"), W("04_ab", "quits"), W("04_ab", "game")
    if t < trips - 0.05:                                           # sprinting down the hallway, shirt on
        a = t - L("04_ab")
        p = V(HX, -12.0 + a * 7.0)
        walk(AB, p, 0, t, "hyped", run=True)
        cam(V(HX + 0.6, p.y + 4.0, 1.3), p + V(0, 0, 1.1), 26)
        return
    if t < tquits - 0.1:                                           # rips the shirt off mid-sprint
        a = t - trips + 0.05
        p = V(HX, -12.0 + (trips - L("04_ab")) * 7.0 + a * 3.0)
        ABB.set_face("hyped"); ABB.pose(p.x, p.y, 0, armL=(0, 150), armR=(0, 150), elL=20, elR=20, legL=25 * math.sin(t * 14), legR=-25 * math.sin(t * 14))
        for k, o in enumerate(SHIRTBITS):
            u = a * 1.8
            o.location = p + V((k - 2.5) * 0.25 * (1 + u), 0.3 * math.sin(k) * u, 1.3 + 1.6 * u - 2.2 * u * u); o.rotation_euler = (u * (3 + k), u * 2, k)
        cam(V(HX + 0.4, p.y + 3.0, 1.4), p + V(0, 0, 1.3), 26)
        return
    # bingo: slaps the card down, quits halfway through, walks out shirtless
    a = t - tquits + 0.1
    background_olds(t)
    for k in range(2):
        sit(NURSES[0] if k == 0 else OLDS[2], V(-4.4 + k * 1.6, -3.9), 0, "bored", armL=(60, 5), armR=(60, -5), elL=60, elR=60)
    LADY.set_face("shocked"); LADY.pose(-3.5, -1.8, 180, armR=(80, -5), elR=30, armL=(10, 10))
    p = V(-3.0, -2.2) + V(a * 2.2 if a > 0.6 else 0, -a * 1.2 if a > 0.6 else 0)
    if a < 0.6:
        ABB.set_face("stern"); ABB.pose(p.x, p.y, 180, armR=(90, -5), elR=10 + 60 * clamp(a / 0.2), armL=(6, 12), elL=15)
        BCARD.location = V(-3.0, -2.9, 0.84)
    else:
        walk(ABB, p, 120, t, "smug", speed=7)
        BCARD.location = V(-3.0, -2.9, 0.84)
    cam(V(-1.0, -6.2, 1.6), V(-3.2, -2.6, 1.0), 24)


def s05_gronk(t):
    reset(t)
    tretired, tchecks, thotel = W("05_gronk", "retired"), W("05_gronk", "checks"), W("05_gronk", "hotel")
    dp = V(3.4, -6.9)
    NURSES[1].set_face("bored"); NURSES[1].pose(4.3, -5.5, 200, **REST)
    if t < tchecks - 0.1:                                          # rings the bell, party face
        GRONK.set_face("hyped")
        ring = (t * 3) % 1 < 0.3
        GRONK.pose(dp.x - 0.4, dp.y, 0, armR=(70 if ring else 55, 5), elR=20 if ring else 40, armL=(15, 10), elL=20)
        hold(SUIT, GRONK, "L", off=(0, 0, -0.35)); SUIT.scale = BASESC[SUIT.name]
        cam(dp + V(-1.5, 2.7, 1.5), dp + V(0.1, 0, 1.3), 24)
        return
    # checks in, checks out, checks in: the door flaps, he flips direction on every word
    a = t - tchecks + 0.1
    phase = int(a / 0.55)
    goin = phase % 2 == 0
    u = (a % 0.55) / 0.55
    p = V(0.2 + 0.6 * math.sin(phase), -9.0 + 2.4 * u) if goin else V(0.2, -6.6 - 2.4 * u)
    walk(GRONK, p, 0 if goin else 180, t, "hyped", run=True)
    hold(SUIT, GRONK, "L", off=(0, 0, -0.35)); SUIT.scale = BASESC[SUIT.name]
    DOOR.rotation_euler = (0, 0, -1.2 * abs(math.sin(a * 6))); DOOR.location = (-0.8 + 0.8 * math.cos(1.2 * abs(math.sin(a * 6))), -8.2 - 0.8 * math.sin(1.2 * abs(math.sin(a * 6))), 1.3)
    cam(V(2.6, -4.2, 1.7), V(0.2, -7.8, 1.2), 24)


def s06_escape(t):
    reset(t)
    tnur, tnob = W("06_escape", "nurses"), W("06_escape", "nobody")
    background_olds(t)
    if t < tnur - 0.15:                                            # the break for the door
        a = t - L("06_escape")
        p = V(-1.0, 1.0).lerp(V(0, -6.4), clamp(a / 1.6))
        walk(BUCKY, p, face_to(V(-1, 1), V(0, -6.4)), t, "determined", run=True)
        cam(V(2.4, -5.8, 1.5), p + V(0, 0, 1.1), 24)
        return
    a = t - tnur + 0.15
    bp = V(0, -6.8)
    hits = [tnur - 0.05, tnur + 0.15, tnur + 0.3]
    if a < 0.35:
        stand(BUCKY, bp, 180, "shocked", armL=(60, 40), armR=(60, 40), elL=30, elR=30)
    else:
        lie(BUCKY, bp.x, bp.y - 0.4, 0, "flop", arms=(160, 30))
    starts = [V(-3.0, -5.0), V(3.0, -5.2), V(0.4, -2.5)]
    for k, n in enumerate(NURSES):
        u = clamp((t - hits[k] + 0.4) / 0.4)
        p = starts[k].lerp(bp + V((-0.5, 0.5, 0.0)[k], (0.3, 0.2, 0.7)[k]), u)
        if u < 1:
            n.set_face("stern"); n.pose(p.x, p.y, face_to(starts[k], bp), armL=(160, 30), armR=(160, -30), elL=10, elR=10, lean=40, legL=30, legR=-30)
            WD.settle(); n.root.location.z += 0.6 * 4 * u * (1 - u)
        elif t < tnob - 0.1:                                       # dogpile
            n.set_face("stern"); n.pose(p.x, p.y, face_to(starts[k], bp), armL=(90, 20), armR=(90, -20), elL=40, elR=40, lean=55, crouch=0.35)
        else:                                                      # "nobody leaves": the big one stands over him
            n.set_face("stern" if k != 2 else "smug")
            n.pose(p.x, p.y, face_to(starts[k], bp), armL=(30, 50) if k == 2 else (60, 20), armR=(30, 50) if k == 2 else (60, -20), elL=110 if k == 2 else 40, elR=110 if k == 2 else 40)
        impact(t, hits[k] + 0.05, bp + V(0, 0, 1.0), 0.8, 0.18)
    jl = jolt(t, hits, 12)
    if t < tnob - 0.1:
        cam(V(2.6, -3.6, 2.0), bp + V(0, 0.2, 0.6), 24, amp=0.06 if jl > 0.3 else 0.0, t=t)
    else:
        hd = head_of(NURSES[2])
        cam(hd + V(0.6, 1.6, -0.6), hd + V(0, 0, -0.1), 26)          # low angle on the nurse


def s07_barry(t):
    reset(t)
    tits, tbarry, tsince, tstill = W("07_barry", "it's"), W("07_barry", "barry"), W("07_barry", "since"), W("07_barry", "still")
    if t < tits - 0.1:                                             # pushes the bookshelf, creeps in
        a = t - L("07_barry")
        p = V(RX - 2.4, -5.6 + min(2.2, a * 0.9))
        BUCKY.set_face("scared"); walk(BUCKY, p, 0, t, "scared", speed=3)
        cam(V(RX - 1.0, -6.6, 1.5), p + V(0, 0.8, 1.2), 26)
        return
    if t < tstill - 0.1:                                           # Barry, jogging on a treadmill in the dark
        bp = V(RX + 1.5, 1.0)
        walk(BARRY, bp, 180, t, "smug", run=True); BARRY.root.location.z += 0.25; WD.settle()
        stand(BUCKY, V(RX - 0.6, -2.0), face_to(V(RX - 0.6, -2.0), bp), "shocked", armL=(40, 40), armR=(40, 40), elL=30, elR=30)
        if t < tsince - 0.1:
            hd = head_of(BARRY)
            cam(hd + V(-0.4, -2.0, -0.1), hd + V(0, 0, -0.2), 28)
        else:
            cam(V(RX - 0.6, -3.0, 1.6), bp + V(-0.8, 0, 1.1), 24)
        return
    # still faster than all of them: he blows through the main room, everyone spins
    a = t - tstill + 0.1
    x = lerp(-8.0, 8.0, clamp(a / 0.9))
    ph = math.sin(a * 18)
    bp = V(x, -1.0 + 0.8 * ph)
    walk(BARRY, bp, 90 + 35 * ph, t, "hyped", run=True)
    for k, o in enumerate(TRAIL):
        tx = x - (k + 1) * 0.7
        if tx > -8.0:
            o.location = V(tx, -1.0 + 0.8 * math.sin((a - (k + 1) * 0.04) * 18), 0.4); o.scale = (1 - k * 0.08,) * 3
    for k, g in enumerate((OLDS[0], OLDS[1], NURSES[0], LUCK, GRONK)):
        q = V(-5.0 + k * 2.4, 1.2 + (k % 2) * 1.6)
        passed = x > q.x
        spin = (a * 900 if passed else 0) % 360
        g.set_face("shocked" if passed else "bored")
        g.pose(q.x, q.y, 180 + spin, armL=(20, 70), armR=(20, 70), elL=10, elR=10)
    stand(BUCKY, V(-6.0, -3.4), 90, "shocked", armL=(60, 40), armR=(60, 40), elL=30, elR=30)
    cam(V(x - 1.2, -4.6, 1.3), bp + V(0, 0, 1.0), 24)


SHOTS_ = [("s00_hook", None, s00_hook), ("s01_home", "01_home", s01_home), ("s02_walker", "02_walker", s02_walker), ("s03_luck", "03_luck", s03_luck),
          ("s04_ab", "04_ab", s04_ab), ("s05_gronk", "05_gronk", s05_gronk), ("s06_escape", "06_escape", s06_escape), ("s07_barry", "07_barry", s07_barry)]
_st = [0.0 if l is None else L(l) - 0.12 for n, l, f in SHOTS_]
SHOTS = [(n, _st[i], _st[i + 1] if i + 1 < len(_st) else DUR, f, False) for i, (n, l, f) in enumerate(SHOTS_)]
if __name__ == "__main__":
    run(SHOTS, DUR)
