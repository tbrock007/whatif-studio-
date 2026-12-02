"""Ep35: What if Bills-style tailgate table smashing was an Olympic sport?  Made-up people, no logos.  python3 scene.py chunk|multi|times|plan ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="street", style=os.environ.get("STYLE_EP", "diorama"))
from goof import *
from field import merge_instances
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
_R = _rnd.Random(35)
GRN, GLD, WHT_, RED_ = (0.09, 0.3, 0.2), (0.98, 0.74, 0.12), (0.97, 0.97, 0.97), (0.78, 0.08, 0.1)
NAVY, BLK, SILV = (0.08, 0.12, 0.3), (0.07, 0.07, 0.08), (0.7, 0.72, 0.76)
_before = set(bpy.data.objects)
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





wn.inputs[0].default_value = (0.72, 0.82, 0.93, 1); _bg2.inputs[0].default_value = (0.72, 0.84, 0.96, 1)

# ================================================================ the lot
RED_, BLU_, WHT_, BLK_ = (0.8, 0.08, 0.1), (0.05, 0.22, 0.6), (0.97, 0.97, 0.97), (0.08, 0.08, 0.09)
SNOW, ASPH = M("snow", (0.93, 0.95, 0.98)), M("asph", (0.32, 0.33, 0.36))
LOT = STR.Batch("lot")
LOT.box((220, 220, 0.1), (0, 0, -0.05), ASPH)
for k in range(9):                                                      # painted stalls
    LOT.box((0.12, 5.0, 0.012), (-14 + k * 3.2, 9.0, 0.006), WHT)
STATIC_PIECES = [LOT.done()]
# snowbanks and plowed piles
for k in range(14):
    r = _R.random()
    ang = k / 14 * TAU
    p = V(math.cos(ang) * (12 + 6 * r), math.sin(ang) * (12 + 6 * r) + 4)
    o = ico(f"bank{k}", 1.0, (p.x, p.y, 0.0), SNOW, None, 2); o.scale = (2.4 + 2 * r, 1.6 + r, 0.9 + 0.6 * r)
# the stadium wall in the back
WALLB = STR.Batch("stadium")
WALLB.box((140, 6, 22), (0, 60, 11), M("concrete", (0.62, 0.6, 0.58))); WALLB.box((140, 6.2, 2.2), (0, 60, 17), M("band", BLU_))
for x in range(-60, 61, 12):
    WALLB.box((1.2, 1.2, 34), (x, 56, 17), STEEL); WALLB.box((5, 1.0, 2.5), (x, 56, 34), M("lamps", (0.95, 0.95, 0.85)))
STATIC_PIECES.append(WALLB.done())
# pickup truck (faces +x, at -x of the event table)
TRK = STR.Batch("truck")
TC = M("truckc", (0.08, 0.2, 0.55))
TRK.box((4.6, 1.9, 0.75), (-5.0, 0, 0.75), TC); TRK.box((1.7, 1.85, 0.75), (-3.6, 0, 1.5), TC); TRK.box((1.4, 1.87, 0.5), (-3.55, 0, 1.55), M("glass", (0.35, 0.45, 0.55)))
for x in (-6.4, -3.7):
    for y in (-0.95, 0.95):
        TRK.cyl(0.4, 0.3, (x, y, 0.4), INK, seg=12, rot=(math.pi / 2, 0, 0))
STATIC_PIECES.append(TRK.done())
GROOF = V(-3.6, 0, 1.875)                                               # top of the cab
# rv (faces -x, at +x of the table)
RVB = STR.Batch("rv")
RVB.box((7.0, 2.5, 3.2), (6.4, 0, 1.75), M("rvw", (0.9, 0.88, 0.82))); RVB.box((7.02, 2.52, 0.5), (6.4, 0, 1.4), M("rvs", RED_))
for x in (4.4, 8.4):
    for y in (-1.25, 1.25):
        RVB.cyl(0.45, 0.3, (x, y, 0.45), INK, seg=12, rot=(math.pi / 2, 0, 0))
STATIC_PIECES.append(RVB.done())
RVROOF = V(3.25, 0, 3.35)
# cooler (behind the table)
COOLB = STR.Batch("cooler"); COOLB.box((0.9, 0.55, 0.5), (0, 2.1, 0.25), M("coolr", RED_)); COOLB.box((0.95, 0.6, 0.08), (0, 2.1, 0.52), WHT)
STATIC_PIECES.append(COOLB.done())
CTOP = V(0, 2.1, 0.56)
# judges' table (it never breaks)
JB = STR.Batch("judgetable"); JB.box((3.4, 0.8, 0.06), (3.6, -4.2, 0.74), WHT)
for x in (2.0, 5.2):
    JB.box((0.05, 0.7, 0.72), (x, -4.2, 0.36), STEEL)
for k in range(3):
    JB.box((0.5, 0.5, 0.06), (2.7 + k * 0.9, -3.4, 0.45), M("chair", (0.15, 0.15, 0.18))); JB.box((0.5, 0.06, 0.6), (2.7 + k * 0.9, -3.15, 0.75), M("chair", (0.15, 0.15, 0.18)))
STATIC_PIECES.append(JB.done())
# podium
PODB = STR.Batch("podium")
for x, h, n in ((0, 1.2, "1"), (-1.6, 0.8, "2"), (1.6, 0.5, "3")):
    PODB.box((1.5, 1.4, h), (x, 40.0, h / 2), WHT)
STATIC_PIECES.append(PODB.done())
for x, h, n in ((0, 1.2, "1"), (-1.6, 0.8, "2"), (1.6, 0.5, "3")):
    o = sign_text(n, 0.36, (0.9, 0.7, 0.1), (x, 40.0 - 0.71, h / 2 - 0.16), rz=0.0)
POD = {1: V(0, 40.0, 1.2), 2: V(-1.6, 40.0, 0.8), 3: V(1.6, 40.0, 0.5)}

# ================================================================ tables: two hinged halves each
TOP = 0.76
HL, TW_ = 0.9, 0.75                                                     # half length (along y), width (along x)
TABM, LEGM = M("tabletop", (0.95, 0.95, 0.93)), M("tleg", (0.25, 0.25, 0.27))


def make_half(name, sgn, legs=True):
    """origin at the outer hinge (y = sgn*HL at the table top); the slab runs inward toward the table centre"""
    b = STR.Batch(name)
    b.box((TW_, HL - 0.01, 0.045), (0, -sgn * (HL / 2 + 0.005), -0.0225), TABM)
    if legs:
        for x in (-0.28, 0.28):
            b.box((0.035, 0.035, TOP - 0.05), (x, -sgn * 0.12, -(TOP - 0.05) / 2 - 0.045), LEGM)
    return b.done()


class Table:
    def __init__(self, name, legs=True):
        self.h = [make_half(f"{name}_a", +1, legs), make_half(f"{name}_b", -1, legs)]

    def put(self, c, top, theta=0.0):
        """c: table centre (x, y); theta: how far each half has folded down (degrees)"""
        a = math.radians(theta)
        self.h[0].location = (c.x, c.y + HL, top); self.h[0].rotation_euler = (a, 0, 0)
        self.h[1].location = (c.x, c.y - HL, top); self.h[1].rotation_euler = (-a, 0, 0)

    def park(self):
        park(*self.h)


def fold(top, zb):
    """the table gets out of the way just ahead of the body: fully folded once the body is 0.15 below the old top"""
    return 58.0 * clamp((top + 0.25 - zb) / 0.4)


TABLE = Table("table")
SPARE = Table("spare", legs=False)                                                  # the half that ends up on the champ's back
TOWER_C = V(30.0, 0.0)
NT = 40
TZ = [2.4 + 0.9 * k for k in range(NT)]
TOWER = [Table(f"tw{k}", legs=False) for k in range(NT)]
SCAF = STR.Batch("scaffold")
for x in (-1.75, 1.75):
    for y in (-1.05, 1.05):
        SCAF.box((0.09, 0.09, TZ[-1] + 1.0), (TOWER_C.x + x, TOWER_C.y + y, (TZ[-1] + 1.0) / 2), M("scaf", (0.9, 0.55, 0.1)))
for z in TZ:
    for y in (-0.97, 0.97):
        SCAF.box((3.5, 0.06, 0.06), (TOWER_C.x, TOWER_C.y + y, z - 0.08), M("scaf", (0.9, 0.55, 0.1)))
STATIC_PIECES.append(SCAF.done())
TUBB = STR.Batch("tub")
TUBB.box((3.35, 0.15, 0.9), (TOWER_C.x, TOWER_C.y - 0.9, 0.45), M("tubw", (0.45, 0.3, 0.2))); TUBB.box((3.35, 0.15, 0.9), (TOWER_C.x, TOWER_C.y + 0.9, 0.45), M("tubw", (0.45, 0.3, 0.2)))
for x in (-1.6, 1.6):
    TUBB.box((0.15, 1.95, 0.9), (TOWER_C.x + x, TOWER_C.y, 0.45), M("tubw", (0.45, 0.3, 0.2)))
TUBB.box((3.05, 1.65, 0.05), (TOWER_C.x, TOWER_C.y, 0.78), M("water", (0.2, 0.65, 0.95)))
STATIC_PIECES.append(TUBB.done())
WATER_Z = 0.8
# helicopter
HB = STR.Batch("heli"); HC_ = M("helic", RED_)
HB.box((2.0, 5.0, 2.0), (0, 0, 0), HC_); HB.box((1.7, 1.4, 1.3), (0, 2.6, -0.1), M("heliglass", (0.3, 0.45, 0.6)))
HB.box((0.5, 5.5, 0.5), (0, -5.0, 0.4), HC_); HB.box((0.15, 0.9, 1.8), (0, -7.6, 0.9), HC_)
for sx in (-1, 1):
    HB.box((0.15, 4.4, 0.15), (sx * 1.1, 0.2, -1.5), INK)
    for y in (-1.2, 1.6):
        HB.box((0.08, 0.08, 0.5), (sx * 1.1, y, -1.25), INK)
HELI = HB.done()
ROTOR = cube((14.0, 0.5, 0.06), (0, -3000, -500), INK)
HELI_C = V(TOWER_C.x - 1.1, TOWER_C.y, 45.0)                            # body centre; the right skid is right over the tower

# splash + debris
SPLM = STR.glow("splash", (0.55, 0.85, 1.0), 1.4, alpha=0.85)
SPLASH = [ico(f"spl{k}", 0.14, (0, -3000, -500), SPLM, None, 1) for k in range(18)]
for o in SPLASH:
    o.visible_shadow = False


def splash(t, t0, p, n=18, up=6.0, spread=2.0):
    a = t - t0
    if a < 0 or a > 1.2:
        return
    for k, o in enumerate(SPLASH[:n]):
        r = _rnd.Random(k * 7 + 1)
        ang = r.random() * TAU; v = spread * (0.5 + r.random())
        z = p.z + up * (0.6 + 0.6 * r.random()) * a - 4.9 * a * a
        if z < p.z - 0.2:
            continue
        o.location = (p.x + math.cos(ang) * v * a, p.y + math.sin(ang) * v * a, z); o.scale = (1.4 - a,) * 3


# ================================================================ cast
FACES = ("determined", "shocked", "hyped", "smug", "sad", "scared", "stern", "flop")
SKINS = [(0.45, 0.3, 0.2), (0.93, 0.77, 0.64), (0.6, 0.42, 0.3), (0.36, 0.24, 0.16), (0.9, 0.73, 0.6), (0.75, 0.55, 0.4)]


def BG(name, h, kit, look, faces=FACES):
    g = Goof(name, h, kit, look, faces=faces)
    blockify(g, kit, look)
    return g


GARY = BG("gary", 1.82, dict(jersey=BLU_, trim=RED_, number=12, pants=(0.25, 0.25, 0.3), shoes=BLK_, sleeves=False),
          dict(skin=SKINS[1], build=1.35, hair=(0.4, 0.26, 0.12), hair_style="short", beard=(0.4, 0.26, 0.12), beard_style="full"))
GRAN = BG("gran", 1.6, dict(jersey=(0.95, 0.45, 0.65), trim=WHT_, pants=(0.95, 0.45, 0.65), shoes=WHT_, sleeves=True),
          dict(skin=SKINS[4], build=1.2, hair=(0.85, 0.85, 0.88), hair_style="short"))
FLIP = BG("flip", 1.85, dict(jersey=SKINS[0], trim=RED_, pants=(0.2, 0.3, 0.55), shoes=WHT_, sleeves=False),
          dict(skin=SKINS[0], build=1.15, hair=(0.08, 0.06, 0.05), hair_style="buzz"))
CHAMP = BG("champ", 1.88, dict(jersey=BLU_, trim=BLU_, pants=(0.75, 0.1, 0.12), shoes=WHT_, sleeves=False),
           dict(skin=SKINS[2], build=1.3, hair=(0.1, 0.08, 0.05), hair_style="afro"))
JUDGES = [BG(f"judge{i}", 1.75, dict(jersey=[RED_, BLU_, (0.2, 0.2, 0.22)][i], trim=WHT_, pants=(0.2, 0.2, 0.25), shoes=BLK_, sleeves=True),
             dict(skin=SKINS[[3, 1, 5][i]], build=1.1, hair=(0.6, 0.6, 0.62) if i == 1 else (0.1, 0.08, 0.05), hair_style=["short", "buzz", "ponytail"][i]),
             ("stern", "smug", "hyped", "shocked", "determined")) for i in range(3)]
FANS = [BG(f"fan{i}", 1.75, dict(jersey=[RED_, BLU_, WHT_, BLU_][i % 4], trim=WHT_, pants=(0.25, 0.3, 0.45), shoes=WHT_, sleeves=True),
           dict(skin=SKINS[i % 6], build=1.0 + 0.15 * (i % 3), hair=(0.1 + 0.1 * (i % 4), 0.08, 0.05), hair_style=["short", "ponytail", "buzz", "afro"][i % 4]),
           ("hyped", "shocked", "smug", "determined")) for i in range(8)]
WD.settle()
PEOPLE = [GARY, GRAN, FLIP, CHAMP] + JUDGES + FANS
TEARM = STR.glow("tear", (0.4, 0.75, 1.0), 1.5)
TEARS = [ico(f"tear{k}", 0.035, (0, -3000, -500), TEARM, None, 1) for k in range(6)]
MEDAL = cyl(0.11, 0.025, (0, -3000, -500), M("gold", (0.95, 0.75, 0.15)), None, verts=14)


# ================================================================ score cards
CARDM = M("card", WHT_)
CARDS = {}
for val in ("7", "10", "0"):
    for i in range(3):
        cb = STR.Batch(f"card{val}_{i}"); cb.box((0.55, 0.03, 0.42), (0, 0, 0), CARDM); c = cb.done()
        tx = sign_text(val, 0.26, (0.05, 0.05, 0.08), (0, 0, 0), rz=0.0); tx.parent = c; tx.location = (0, -0.02, -0.11)
        CARDS[(val, i)] = c

PROPS = [*TABLE.h, *SPARE.h, *[h for tb in TOWER for h in tb.h], HELI, ROTOR, MEDAL, *TEARS, *SPLASH, POW, *SMOKE, *STARS, *CARDS.values()]
BASESC = {o.name: tuple(o.scale) for o in PROPS}


def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    park(*PROPS)
    for o in PROPS:
        o.scale = BASESC[o.name]; o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0)


def fly(g, c, rx, face, zb=None, ex="hyped", **kw):
    """pose g, tip it rx degrees about its own side-to-side axis (negative = face-first), turn it to `face`,
    put its hips at c (x, y), and drop it so its lowest point sits exactly at zb (or its hips at c.z)"""
    g.set_face(ex)
    g.pose(0, 0, 0, **kw)
    g._z = 1.0
    r = g.root; r.rotation_mode = "XYZ"
    r.rotation_euler = Euler((math.radians(rx), 0, -math.radians(face)), "XYZ")
    r.location = (0, 0, 0)
    WD.settle()
    h = g.hips.matrix_world.translation
    r.location = (c.x - h.x, c.y - h.y, (c.z - h.z) if zb is None else 0.0)
    if zb is not None:
        floor_snap(g, zb)
    else:
        WD.settle()


# ---- the judges: seated behind their table, scorecards straight up when they score
JX = [2.7, 3.6, 4.5]


def judges(t, scores=()):
    """scores: [(time, value, judge index)]"""
    for i, g in enumerate(JUDGES):
        up = None
        for (ts, val, j) in scores:
            if j == i and t >= ts:
                up = (ts, val)
        if up is None:
            sit_at(g, V(JX[i], -3.4, 0.48 + 0.46), 180, "stern", armL=(55, 10), armR=(55, 10), elL=60, elR=60)
        else:
            u = ease(clamp((t - up[0]) / 0.25))
            sit_at(g, V(JX[i], -3.4, 0.48 + 0.46), 180, "hyped" if up[1] == "10" else "stern",
                   armR=(lerp(55, 172, u), 4), elR=lerp(60, 0, u), armL=(55, 10), elL=60)
            WD.settle()
            c = CARDS[(up[1], i)]
            c.location = hand(g, "R") + V(0, -0.18, 0.4); c.rotation_euler = (0, 0, 0)


def hand(g, side="R"):
    return g.limbs[side]["hand"].matrix_world.translation.copy()


def crowd(t, hype_at=None, face_c=V(0, 0)):
    spots = [V(-2.4, 3.6), V(-1.1, 4.3), V(1.2, 4.4), V(2.6, 3.5), V(-3.6, 2.4), V(3.8, 2.3), V(-1.8, 5.6), V(1.8, 5.7)]
    for i, (g, p) in enumerate(zip(FANS, spots)):
        f = math.degrees(math.atan2(face_c.x - p.x, face_c.y - p.y))
        if hype_at is not None and t >= hype_at:
            arms_up(g, p, f, "hyped", t=t + i * 0.3)
        else:
            stand(g, p, f, "smug" if i % 2 else "determined", armL=(40 + 10 * math.sin(t * 3 + i), 15), armR=(10, 15), elL=70)


# ================================================================ s01: the venue
def s01_intro(t):
    reset(t)
    TABLE.put(V(0, 0), TOP)
    crowd(t, hype_at=0.0 if t < B["judges"] else None)
    judges(t)
    stand(GARY, V(-3.6, -1.6), 40, "smug", armL=(-20, 40), armR=(-20, 40), elL=110, elR=110)
    WD.settle()
    if t < B["judges"]:                                                 # the lot, the table, the crowd
        u = t / B["judges"]
        cam(vlerp(V(-6.5, -10.5, 3.6), V(-4.5, -8.0, 2.8), u), V(0.2, 1.0, 1.1), 24)
    elif t < B["whole"]:                                                # judges
        cam(V(3.6, -8.2, 1.4), V(3.6, -3.4, 1.15), 32)
    else:
        cam(V(-1.2, -6.5, 1.4), V(0, 0, 0.9), 28)


# ================================================================ s02: Gary's swan dive
def gary(t):
    j, h = B["gjump"], B["ghit"]
    if t < j - 0.35:
        if t < B["gflex"]:
            stand(GARY, GROOF, 90, "smug", z=GROOF.z, armL=(-20, 40), armR=(-20, 40), elL=110, elR=110)
        else:
            arms_up(GARY, GROOF, 90, "hyped", t=t, z=GROOF.z)
        return None
    if t < j:                                                           # crouch, arms back
        u = ease((t - (j - 0.35)) / 0.35)
        GARY.set_face("determined")
        GARY.pose(GROOF.x, GROOF.y, 90, z=GROOF.z, crouch=0.3 * u, lean=25 * u, armL=(-40 * u, 20), armR=(-40 * u, 20))
        return None
    if t < h:                                                           # swan dive: up, over, flat
        u = (t - j) / (h - j)
        c = V(lerp(GROOF.x + 0.4, 0.0, u), 0.0)
        zb = lerp(GROOF.z + 0.4, TOP, u) + 1.4 * 4 * u * (1 - u)
        fly(GARY, c, lerp(-20, -88, ease(u)), 90, zb=zb, ex="hyped", armL=(lerp(60, 0, u), 85), armR=(lerp(60, 0, u), 85), elL=10, elR=10)
        return TOP + 1.0
    a = t - h                                                           # through the table to the ground
    zb = max(0.02, TOP - 4.9 * (a + 0.12) ** 2 + 4.9 * 0.12 ** 2 - 1.6 * a)
    fly(GARY, V(0, 0, 0), -88, 90, zb=zb, ex="flop" if a > 0.3 else "shocked", armL=(10, 80), armR=(10, 80))
    return zb


def s02_gary(t):
    reset(t)
    zb = gary(t)
    TABLE.put(V(0, 0), TOP, fold(TOP, zb) if zb is not None else 0.0)
    h = B["ghit"]
    if h <= t < h + 0.9:
        puffs(t, h, V(0, 0, 0.1), n=10, spread=1.6, life=0.8, size=0.6)
    crowd(t, hype_at=h, face_c=V(-1.5, 0))
    judges(t, [(B["gscore"], "7", 0), (B["gscore"], "7", 1), (B["gscore"], "7", 2)])
    WD.settle()
    if t < B["gjump"] - 0.4:                                            # gary on the cab, flexing
        cam(V(-1.4, -5.2, 2.4), V(-3.4, 0, 2.7), 30)
    elif t < h + 1.1:                                                   # side-on: launch, flight, the table snapping into a V
        cam(V(-1.8, -5.6, 1.6), V(-1.7, 0, 1.45), 24, amp=0.06 if t >= h else 0.0, t=t)
    elif t < B["gscore"] - 0.2:                                         # the aftermath, low
        cam(V(0.6, -3.6, 0.7), V(0, 0, 0.4), 30)
    else:                                                               # 7. 7. 7.
        cam(V(3.6, -8.2, 1.4), V(3.6, -3.4, 1.2), 32)


# ================================================================ s03: grandma's cannonball
TUCK = dict(legL=-115, legR=-115, knL=135, knR=135, armL=(70, -12), armR=(70, -12), elL=115, elR=115)


def gran(t):
    cl, j, h = B["mclimb"], B["mjump"], B["mhit"]
    if t < cl:                                                          # waddles up to the cooler
        u = clamp((t - B["s03"]) / (cl - B["s03"]))
        walk(GRAN, V(1.8, 3.4).lerp(V(CTOP.x, CTOP.y + 0.15), u), 200, t, "determined", speed=7.0)
        return None
    if t < j - 0.3:                                                     # on the cooler, pointing at the table
        stand(GRAN, V(CTOP.x, CTOP.y), 180, "smug", z=CTOP.z, armR=(95, 0), elR=0, armL=(10, 15))
        return None
    if t < j:
        u = ease((t - (j - 0.3)) / 0.3)
        GRAN.set_face("determined")
        GRAN.pose(CTOP.x, CTOP.y, 180, z=CTOP.z, crouch=0.35 * u, armL=(-30 * u, 20), armR=(-30 * u, 20))
        return None
    if t < h:                                                           # high, slow cannonball
        u = (t - j) / (h - j)
        c = V(0, lerp(CTOP.y, 0, u))
        zb = lerp(CTOP.z, TOP, u) + 2.6 * 4 * u * (1 - u)
        fly(GRAN, c, lerp(0, -25, u), 180, zb=zb, ex="hyped", **TUCK)
        return TOP + 1.0
    a = t - h
    zb = max(0.02, TOP - 4.9 * (a + 0.12) ** 2 + 4.9 * 0.12 ** 2 - 1.6 * a)
    fly(GRAN, V(0, 0, 0), -25, 180, zb=zb, ex="hyped", **TUCK)
    return zb


def s03_gran(t):
    reset(t)
    zb = gran(t)
    TABLE.put(V(0, 0), TOP, fold(TOP, zb) if zb is not None else 0.0)
    h = B["mhit"]
    if h <= t < h + 0.9:
        puffs(t, h, V(0, 0, 0.1), n=10, spread=1.6, life=0.8, size=0.6)
    crowd(t, hype_at=h, face_c=V(0, 0))
    judges(t, [(B["m1"], "10", 0), (B["m2"], "10", 1), (B["m3"], "10", 2)])
    WD.settle()
    if t < B["mjump"] - 0.3:                                            # grandma, snowsuit, on the cooler
        cam(V(-2.6, -2.6, 1.35), V(0, 1.9, 1.3), 30)
    elif t < h + 0.9:                                                   # the cannonball, side-on
        cam(V(-4.5, -4.5, 1.5), V(0, 0.9, 1.55), 26, amp=0.07 if t >= h else 0.0, t=t)
    elif t < B["m1"] - 0.2:                                             # perfectly in half: low and close on the V
        cam(V(-2.2, -2.6, 0.55), V(0, 0, 0.35), 30)
    else:
        cam(V(3.6, -8.2, 1.4), V(3.6, -3.4, 1.2), 32)


# ================================================================ s04: the backflip that doesn't break it
SIT = dict(legL=-90, legR=-90, knL=0, knR=0, armL=(30, 40), armR=(30, 40), elL=20, elR=20)


def flip(t):
    j, l, b = B["fjump"], B["fland"], B["fbounce"]
    if t < j - 0.3:
        arms_up(FLIP, RVROOF, 90, "hyped", t=t, z=RVROOF.z)              # faces away from the table: flips backward onto it
        return
    if t < j:
        u = ease((t - (j - 0.3)) / 0.3)
        FLIP.set_face("determined"); FLIP.pose(RVROOF.x, RVROOF.y, 90, z=RVROOF.z, crouch=0.3 * u, armL=(-40 * u, 20), armR=(-40 * u, 20))
        return
    if t < l:                                                           # a full backflip, ending seated
        u = (t - j) / (l - j)
        c = V(lerp(RVROOF.x - 0.3, 0.0, u), 0)
        zb = lerp(RVROOF.z, TOP, u) + 1.6 * 4 * u * (1 - u)
        k = ease(u)
        kw = dict(legL=lerp(0, -90, k), legR=lerp(0, -90, k), knL=lerp(60, 0, k), knR=lerp(60, 0, k), armL=(150, 30), armR=(150, 30))
        fly(FLIP, c, 360 * ease(u), 90, zb=zb, ex="hyped", **kw)
        return
    if t < b:                                                           # sat there. table fine. confused.
        a = t - l
        sq = 0.04 * math.exp(-a * 8) * math.sin(a * 40)
        fly(FLIP, V(0, 0, 0), 0, 90, zb=TOP + 0.045 + max(0, sq), ex="shocked" if a < 1.2 else "sad", **SIT)
        return
    a = t - b                                                           # boing: off the end, into the snowbank
    u = clamp(a / 0.85)
    c = V(0, lerp(0, 3.4, u))
    zb = lerp(TOP + 0.05, 0.25, u) + 1.4 * 4 * u * (1 - u)
    fly(FLIP, c, lerp(0, 75, ease(u)), 90, zb=zb, ex="shocked", **SIT)


def s04_flip(t):
    reset(t)
    flip(t)
    l = B["fland"]
    wob = 1.5 * math.exp(-(t - l) * 6) * math.sin((t - l) * 35) if t >= l else 0.0
    TABLE.put(V(0, 0), TOP)
    for hh in TABLE.h:
        hh.rotation_euler.y = math.radians(wob)
    if B["fbounce"] + 0.85 <= t < B["fbounce"] + 1.6:
        puffs(t, B["fbounce"] + 0.85, V(0, 3.4, 0.3), n=8, spread=1.0, life=0.7, size=0.5)
    crowd(t, face_c=V(0, 0))
    judges(t, [(B["fscore"], "0", 0), (B["fscore"], "0", 1), (B["fscore"], "0", 2)])
    WD.settle()
    if t < B["fjump"] - 0.3:                                            # on top of the rv
        cam(V(0.6, -5.0, 2.6), V(3.3, 0, 3.7), 28)
    elif t < B["fbounce"] - 0.1:                                        # the flip and the dud landing, side-on
        cam(V(-0.8, -6.0, 1.9), V(1.5, 0, 1.7), 24)
    elif t < B["fscore"] - 0.2:                                         # boing
        cam(V(-4.5, -4.0, 1.4), V(0, 1.8, 0.8), 26)
    else:
        cam(V(3.6, -8.2, 1.4), V(3.6, -3.4, 1.2), 32)


# ================================================================ s05: helicopter, 40 tables, hot tub
def body_z(t):
    """the champ's lowest point while he falls"""
    j, tt, sp = B["hjump"], B["htable"], B["hsplash"]
    top = TZ[-1] + 1.2
    if t < j + 0.6:
        return None
    if t < tt:                                                          # first drop to the top table
        u = (t - j - 0.6) / (tt - j - 0.6)
        return lerp(HELI_C.z - 1.9, TZ[-1], u * u)
    if t < sp:                                                          # straight down the tower
        u = (t - tt) / (sp - tt)
        return lerp(TZ[-1], WATER_Z - 0.35, u)
    return WATER_Z - 0.35


def s05_heli(t):
    reset(t)
    j, sp = B["hjump"], B["hsplash"]
    HELI.location = HELI_C + V(0, 0, 0.25 * math.sin(t * 2)); HELI.rotation_euler = (0, 0, math.radians(90))
    ROTOR.location = HELI.location + V(0, 0, 1.25); ROTOR.rotation_euler = (0, 0, t * 25)
    skid = HELI.location + V(1.1, 0, -1.6)
    zb = body_z(t)
    if zb is None:
        if t < j:
            arms_up(CHAMP, V(skid.x, skid.y), 180, "hyped", t=t, z=skid.z)
        else:                                                           # steps off, tipping face-down
            u = ease((t - j) / 0.6)
            fly(CHAMP, V(TOWER_C.x, TOWER_C.y, 0), lerp(0, -88, u), 90, zb=skid.z - 1.2 * u * u, ex="hyped", armL=(10, 85), armR=(10, 85))
    else:
        fly(CHAMP, V(TOWER_C.x, TOWER_C.y, 0), -88, 90, zb=zb, ex="hyped" if t < sp else "flop", armL=(10, 85), armR=(10, 85))
    for k, tb in enumerate(TOWER):
        th = 0.0 if zb is None else fold(TZ[k], zb)
        tb.put(TOWER_C, TZ[k], th)
    splash(t, sp, V(TOWER_C.x, TOWER_C.y, WATER_Z), up=7.0, spread=2.2)
    WD.settle()
    if t < j + 0.6:                                                     # looking up at the heli over the tower
        cam(V(TOWER_C.x - 9.0, -14.0, 2.0), V(TOWER_C.x, 0, 30.0), 22)
    elif t < sp - 0.1:                                                  # riding down beside him
        z = CHAMP.hips.matrix_world.translation.z
        cam(V(TOWER_C.x + 4.6, -5.6, z + 1.4), V(TOWER_C.x, 0, z - 0.3), 26)
    else:                                                               # SPLASH
        cam(V(TOWER_C.x + 4.0, -6.0, 3.2), V(TOWER_C.x, 0, 1.0), 26, amp=0.08, t=t)


# ================================================================ s06: podium
def s06_podium(t):
    reset(t)
    p = POD[1]
    stand(CHAMP, V(p.x, p.y), 180, "sad" if t >= B["crying"] else "hyped", z=p.z, armL=(10, 15), armR=(150, 10) if t < B["crying"] else (20, 15), elR=20)
    stand(GRAN, V(POD[2].x, POD[2].y), 180, "smug", z=POD[2].z, armL=(10, 15), armR=(10, 15))
    stand(GARY, V(POD[3].x, POD[3].y), 180, "smug", z=POD[3].z, armL=(10, 15), armR=(10, 15))
    WD.settle()
    # gold medal on his chest; half a table stuck on his back, a hand's width off it
    MEDAL.location = CHAMP.torso.matrix_world @ V(0, 0.33 * CHAMP.s, 0.3 * CHAMP.s); MEDAL.rotation_euler = (math.pi / 2, 0, 0)
    back = CHAMP.torso.matrix_world @ V(0.05, -0.42 * CHAMP.s, 0.55 * CHAMP.s)
    SPARE.h[0].location = back; SPARE.h[0].rotation_euler = (math.radians(-78), math.radians(14), 0)
    if t >= B["crying"]:                                                # tears streaming off both cheeks
        for k, o in enumerate(TEARS):
            side = -1 if k % 2 else 1
            ph = ((t - B["crying"]) * 1.3 + k / 6) % 1.0
            o.location = CHAMP.neck.matrix_world @ V(side * 0.1 * CHAMP.s, CHAMP.fy + 0.02, (0.33 - 0.25 * ph) * CHAMP.s)
    for i, g in enumerate(FANS[:6]):
        arms_up(g, V(-3.5 + i * 1.4, 43.2 + 0.6 * (i % 2)), 180, "hyped", t=t + i * 0.4)
    WD.settle()
    if t < B["crying"]:                                                 # the podium, wide
        cam(V(0.5, 33.0, 1.6), V(0, 40.0, 1.9), 26)
    elif t < B["back"]:                                                 # tears
        hd = head_of(CHAMP)
        cam(hd + V(0.2, -2.6, -0.15), hd + V(0, 0, -0.2), 32)
    else:                                                               # around the back: the table
        u = ease(clamp((t - B["back"]) / 1.2))
        hd = head_of(CHAMP)
        ang = lerp(-0.4, 2.8, u)
        cam(hd + V(3.0 * math.sin(ang), -3.0 * math.cos(ang), -0.3), hd + V(0, 0, -0.6), 28)


SHOTS = [
    ("s01_intro", 0.0, B["s02"], s01_intro, False),
    ("s02_gary", B["s02"], B["s03"], s02_gary, False),
    ("s03_gran", B["s03"], B["s04"], s03_gran, False),
    ("s04_flip", B["s04"], B["s05"], s04_flip, False),
    ("s05_heli", B["s05"], B["s06"], s05_heli, False),
    ("s06_podium", B["s06"], DUR, s06_podium, False),
]
if __name__ == "__main__":
    run(SHOTS, DUR)
