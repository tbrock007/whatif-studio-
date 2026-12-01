"""Ep33: What if Krampus tried out for the NFL combine?  Made-up players, no logos.  python3 scene.py chunk|multi|times|plan ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="field", style=os.environ.get("STYLE_EP", "diorama"))
from goof import *
from field import *
import street as STR
import world as WD
from mathutils import Matrix, Euler
from blocky import blockify
from krampus import make_krampus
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
_R = _rnd.Random(33)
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

CROWD = build_crowd_field(rows=int(os.environ.get("CROWD_ROWS", "10")), density=float(os.environ.get("CROWD_DEN", "0.5")))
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
FACES = ("determined", "shocked", "hyped", "smug", "sad", "scared", "stern", "flop")
SKINS = [(0.45, 0.3, 0.2), (0.93, 0.77, 0.64), (0.6, 0.42, 0.3), (0.36, 0.24, 0.16), (0.9, 0.73, 0.6), (0.75, 0.55, 0.4)]


def BG(name, h, kit, look, faces=FACES):
    g = Goof(name, h, kit, look, faces=faces)
    blockify(g, kit, look)
    return g


KR = make_krampus()
KS = KR.s
COMBK = dict(jersey=(0.56, 0.58, 0.62), trim=(0.2, 0.2, 0.22), shorts=(0.1, 0.1, 0.12), socks=(0.95, 0.95, 0.95), shoes=(0.95, 0.95, 0.95), sleeves=True)
PROS = [BG(f"pro{i}", 1.9, COMBK, dict(skin=SKINS[(i * 3) % 6], build=1.25, hair=(0.08, 0.06, 0.05), hair_style="short"),
           ("determined", "shocked", "scared")) for i in range(2)]
SCOUTK = dict(jersey=(0.1, 0.16, 0.36), trim=(0.95, 0.95, 0.95), pants=(0.78, 0.68, 0.5), shoes=(0.32, 0.2, 0.12), sleeves=False)
SCOUTS = [BG(f"scout{i}", 1.78, SCOUTK, dict(skin=SKINS[[0, 1, 3, 4][i]], build=1.05 + 0.1 * (i % 2), visor=(0.1, 0.16, 0.36)),
             ("determined", "shocked", "scared", "flop", "hyped", "smug")) for i in range(4)]
SC0 = SCOUTS[0]
WD.settle()
PEOPLE = [KR] + PROS + SCOUTS
# belly bulge after he eats a man
BELLY = cube((0.62 * KS, 0.3 * KS, 0.36 * KS), (0, 0.24 * KS, 0.16 * KS), M("kbelly", (0.075, 0.05, 0.04)), KR.torso)

# ================================================================ props
SY, FY = -18.3, 18.3                                                   # 40-yard lane: start / finish (along +y)
LANE = STR.Batch("lane")
ORNG, REDM = M("orange", (1.0, 0.42, 0.05)), M("redsens", (0.85, 0.08, 0.06))
for y in (SY, FY):
    for sx in (-1, 1):
        LANE.cyl(0.03, 1.1, (sx * 1.7, y, 0.55), STEEL); LANE.box((0.16, 0.12, 0.12), (sx * 1.7, y, 1.12), REDM)
    LANE.box((3.2, 0.12, 0.012), (0, y, 0.012), WHT)
for k in range(9):
    y = SY + k * 4.575
    for sx in (-1, 1):
        LANE.cyl(0.14, 0.32, (sx * 2.3, y, 0.16), ORNG, seg=6, r2=0.02)
LANE = LANE.done()
SCORCH = cube((1.0, 1.0, 0.02), (0, -3000, -500), M("scorch", (0.06, 0.05, 0.05))); SCORCH.visible_shadow = False
FIREM = STR.glow("fire", (1.0, 0.22, 0.02), 1.5, alpha=0.85)
FIREM2 = STR.glow("fire2", (1.0, 0.55, 0.05), 1.6, alpha=0.85)
FIRE = [ico(f"fire{k}", 0.17, (0, -3000, -500), FIREM if k % 3 else FIREM2, None, 1) for k in range(40)]
for o in FIRE:
    o.visible_shadow = False


def make_watch(n):
    b = STR.Batch(n); b.cyl(0.075, 0.035, (0, 0, 0), STEEL, seg=10, rot=(math.pi / 2, 0, 0)); b.cyl(0.06, 0.037, (0, 0.002, 0), WHT, seg=10, rot=(math.pi / 2, 0, 0))
    b.box((0.02, 0.02, 0.03), (0, 0, 0.06), STEEL); return b.done()


WATCH = [make_watch(f"watch{i}") for i in range(4)]
CLIPM, PAPER = M("clipb", (0.62, 0.45, 0.26)), M("paper", (0.97, 0.97, 0.95))


def make_clip(n):
    b = STR.Batch(n); b.box((0.24, 0.012, 0.32), (0, 0, 0), CLIPM); b.box((0.2, 0.004, 0.25), (0, 0.008, -0.02), PAPER)
    b.box((0.09, 0.02, 0.04), (0, 0.008, 0.15), STEEL)
    if n != "clip0":
        for k in range(4):
            b.box((0.15 - 0.03 * (k % 2), 0.002, 0.008), (-0.01, 0.011, 0.06 - 0.05 * k), INK)
    return b.done()


CLIPS = [make_clip(f"clip{i}") for i in range(4)]
CLIP0 = CLIPS[0]
DRAFT = [sign_text(w, 0.06, (0.85, 0.05, 0.05), (0, 0.016, z), rz=math.pi) for w, z in (("DRAFT", 0.025), ("HIM", -0.07))]
for o in DRAFT:
    o.parent = CLIP0; o.location.y = -0.016 if False else 0.016
# bench + rack + barbell, built around its own origin (pad top at z=0.45)
BENCHB = STR.Batch("bench")
PADM, BLKM = M("pad", (0.08, 0.08, 0.1)), M("blk", (0.12, 0.12, 0.13))
BENCHB.box((1.3, 0.32, 0.1), (0, 0, 0.4), PADM)
for x in (-0.5, 0.5):
    BENCHB.box((0.06, 0.4, 0.36), (x, 0, 0.18), STEEL)
for sy in (-1, 1):
    BENCHB.box((0.06, 0.06, 1.1), (-0.62, sy * 0.45, 0.55), STEEL); BENCHB.box((0.12, 0.06, 0.06), (-0.58, sy * 0.45, 1.04), STEEL)
BENCHB.cyl(0.025, 2.1, (-0.58, 0, 1.1), STEEL, seg=8, rot=(math.pi / 2, 0, 0))
for sy in (-1, 1):
    BENCHB.cyl(0.22, 0.07, (-0.58, sy * 0.8, 1.1), BLKM, seg=12, rot=(math.pi / 2, 0, 0))
BENCH = BENCHB.done()
# vertec: tall pole with 30 flags; each flag is its own object so it can fly off
VP = V(0.75, 0.0)
POLE = STR.Batch("pole"); POLE.box((0.7, 0.7, 0.25), (VP.x, VP.y, 0.125), BLKM); POLE.cyl(0.05, 16.5, (VP.x, VP.y, 8.25), STEEL); POLE = POLE.done()
FLAGC = [M("vr", (0.85, 0.1, 0.1)), WHT, M("vb", (0.1, 0.3, 0.85))]
NFLAG = 30
FZ = [2.6 + k * 0.45 for k in range(NFLAG)]
FLAGS = [cube((0.62, 0.05, 0.11), (0, -3000, -500), FLAGC[k % 3]) for k in range(NFLAG)]
CRATER = cyl(1.0, 0.02, (0, -3000, -500), M("crater", (0.25, 0.2, 0.15)), None, verts=12); CRATER.visible_shadow = False
SLIMEM = STR.glow("slime", (0.35, 0.95, 0.15), 1.2, alpha=0.85)
SLIME = [ico(f"slime{k}", 0.09, (0, -3000, -500), SLIMEM, None, 1) for k in range(16)]
PUDDLE = cyl(1.0, 0.02, (0, -3000, -500), SLIMEM, None, verts=14); PUDDLE.visible_shadow = False
for o in SLIME:
    o.visible_shadow = False

PROPS = [SCORCH, *FIRE, *WATCH, *CLIPS, BENCH, POLE, *FLAGS, CRATER, *SLIME, PUDDLE, POW, *SMOKE, *STARS]
STATIC = [LANE]
BASESC = {o.name: tuple(o.scale) for o in PROPS}
BELLYSC = tuple(BELLY.scale)


def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    park(*PROPS)
    for o in PROPS:
        o.scale = BASESC[o.name]; o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0)
    BELLY.scale = (0, 0, 0)
    KR.tongue.rotation_euler = (math.radians(-6), 0, 0)
    for o in DRAFT:
        o.hide_render = True
    LANE.hide_render = True


def fwd(face):
    return V(math.sin(math.radians(face)), math.cos(math.radians(face)), 0)


def hand(g, side="R"):
    return g.limbs[side]["hand"].matrix_world.translation.copy()


def mouth(g=KR):
    return g.neck.matrix_world @ V(0, g.fy + 0.04 * g.s, 0.2 * g.s)


def tongue_wag(t, amp=12):
    KR.tongue.rotation_euler = (math.radians(-6 + amp * math.sin(t * 9)), 0, math.radians(amp * 0.6 * math.sin(t * 6.3)))


def scout_row(t, pos, face, ex, look=0, watch=False, clip=True, n=4, step=1.3, axis=V(1, 0, 0)):
    for i in range(n):
        g = SCOUTS[i]
        p = pos + axis * (i - (n - 1) / 2) * step
        if watch:
            stand(g, p, face, ex, armR=(115, 10), elR=95, armL=(20, 10), elL=20, head=look)
            WD.settle(); hold(WATCH[i], g, "R", off=(0, 0.06, -0.02), rot=(0, 0, 0))
            WATCH[i].rotation_euler = (math.radians(70), 0, -math.radians(face) + math.pi)
        else:
            stand(g, p, face, ex, armL=(55, 10), elL=70, armR=(10, 10), head=look)
            if clip:
                WD.settle(); c = CLIPS[i]; c.location = hand(g, "L") + fwd(face) * 0.08 + V(0, 0, 0.08)
                c.rotation_euler = (math.radians(-55), 0, -math.radians(face) + math.pi)


def sprint(g, p, face, t, speed=22.0, ex="stern"):
    s_ = math.sin(t * speed)
    g.set_face(ex)
    g.pose(p.x, p.y, face, legL=55 * s_, legR=-55 * s_, knL=max(0, -s_) * 70 + 15, knR=max(0, s_) * 70 + 15,
           armL=(-65 * s_, 12), armR=(65 * s_, 12), elL=85, elR=85, lean=28, crouch=0.06)


# ================================================================ s01: intro + the 40
def kr_dash(t):
    go, fin = B["go"], B["fin"]
    if t < B["chains"]:
        stand(KR, V(0, SY), 0, "stern", armL=(8, 14), armR=(8, 14))
        tongue_wag(t, 8)
    elif t < B["stance"]:                                               # rattles the chains at the camera
        sh = 10 * math.sin(t * 28)
        stand(KR, V(0, SY), 0, "hyped", armL=(95 + sh, 30), armR=(95 - sh, 30), elL=70, elR=70, lean=-4)
        tongue_wag(t, 14)
    elif t < go:                                                        # three-point stance
        u = ease(clamp((t - B["stance"]) / 0.35))
        KR.set_face("stern")
        KR.pose(0, SY, 0, crouch=0.3 * u, lean=lerp(0, 42, u), legL=lerp(0, -55, u), knL=lerp(0, 75, u), legR=lerp(0, 12, u), knR=lerp(0, 45, u),
                armR=(lerp(0, 95, u), 5), armL=(lerp(0, -35, u), 10), elR=0)
    else:
        a = t - go
        if a < 2.1:
            u = a / 2.1; y = SY + (FY - SY) * (0.12 * u + 0.88 * u * u if u < 0.25 else u)
            y = SY + (FY - SY) * u
            sprint(KR, V(0, y), 0, t)
        else:                                                           # skids to a stop past the line
            b = min(a - 2.1, 0.6); y = FY + 6.0 * (1 - (1 - b / 0.6) ** 2)
            KR.set_face("smug")
            KR.pose(0, y, 0, crouch=0.25, lean=-15, legL=35, legR=-10, knL=10, knR=30, armL=(30, 40), armR=(30, 40))
        WD.settle()


def dash_fire(t):
    go = B["go"]
    a = t - go
    if a < 0:
        return
    y = min(FY + 6, SY + (FY - SY) * min(1.0, a / 2.1))
    L = y - SY
    if L > 0.3:
        SCORCH.location = (0, SY + L / 2, 0.012); SCORCH.scale = (0.9, L, 0.02)
    for k, o in enumerate(FIRE):
        if k < 12:                                                      # flames licking right off his hooves
            fy_ = y - 0.7 - k * 0.35
        else:
            fy_ = SY + (k - 11.5) / (len(FIRE) - 12) * (FY - SY)
        if fy_ > y - 0.6 or fy_ < SY:
            continue
        born = go + (fy_ - SY) / (FY - SY) * 2.1
        age = t - born
        ph = (t * 3.1 + k * 0.37) % 1.0
        s_ = (1.6 * (1 - ph) + 0.4) * max(0.45, 1.0 - age * 0.25)
        o.location = (0.45 * math.sin(k * 2.3), fy_ + 0.15 * math.cos(k * 1.7), 0.12 + 0.5 * ph); o.scale = (s_ * 0.8, s_ * 0.8, s_ * 1.9)


def s01_dash(t):
    reset(t)
    LANE.hide_render = False
    kr_dash(t)
    WD.settle()
    for i, g in enumerate(PROS):
        x = (-1 if i == 0 else 1) * 3.2
        if t < B["go"]:
            stand(g, V(x, SY - 0.5), 0 if t < B["demon"] else (40 if i else -40), "shocked" if t >= B["demon"] else "determined", armL=(5, 10), armR=(5, 10))
        else:
            stand(g, V(x, SY - 0.5), 0, "shocked", armL=(150, 30), armR=(150, 30), elL=20, elR=20)
    after = t >= B["fin"] - 0.4
    scout_row(t, V(6.0, FY - 1.0), 270, "shocked" if after else "determined", look=0, watch=True, axis=V(0, 1, 0), step=1.2)
    dash_fire(t)
    WD.settle()
    if t < B["demon"]:                                                  # establishing: him at the line, slow push
        u = t / B["demon"]
        cam(vlerp(V(-8.0, SY + 9.0, 2.4), V(-6.0, SY + 7.0, 2.0), u), V(0, SY, 1.5), 26)
    elif t < B["horns"]:                                                # tilt up: hooves -> horns
        u = ease(clamp((t - B["demon"]) / 1.3))
        cam(V(-1.6, SY + 5.2, 1.1), V(0, SY, lerp(0.35, 2.5, u)), 26)
    elif t < B["chains"]:                                               # horns
        cam(V(-0.9, SY + 2.6, 3.1), V(0, SY, 2.85), 34)
    elif t < B["stance"]:                                               # chains
        cam(V(-1.2, SY + 4.2, 1.9), V(0, SY, 1.75), 28, amp=0.03, t=t)
    elif t < B["go"]:                                                   # side-on at the line
        cam(V(-6.5, SY + 0.8, 1.0), V(0, SY + 1.6, 0.9), 28)
    elif t < B["fin"] + 0.5:                                            # tracking side-on, fire behind him
        y = KR.root.location.y
        cam(V(-4.8, y - 2.2, 1.35), V(0, y + 0.9, 1.15), 26)
    else:                                                               # reverse: him at the line, the lane on fire behind, scouts staring
        cam(V(-2.4, FY + 12.5, 1.7), V(1.2, FY + 1.0, 1.3), 24, amp=0.08 if t >= B["hfs1"] else 0.0, t=t)


# ================================================================ s02: bench
BP = V(0, 0)                                                            # bench centre (pad along x)
KB = V(0, -0.78)                                                        # krampus stands at its side, facing +y


def s02_bench(t):
    reset(t)
    gr, up = B["grab"], B["up"]
    lift = 0.0
    if t < B["bar"]:                                                    # walks in from the left
        u = clamp((t - B["bwalk"]) / 0.95)
        p = V(-4.5, KB.y).lerp(KB, ease(u))
        if u < 1:
            walk(KR, p, 90, t, "stern", speed=9.0)
        else:
            stand(KR, KB, 0, "stern", armL=(8, 14), armR=(8, 14))
    elif t < gr - 0.3:                                                  # "doesn't lift the bar": finger wag
        stand(KR, KB, 0, "smug", armR=(95, 8), elR=85, armL=(8, 14), twR=18 * math.sin(t * 14))
    else:
        if t < up:
            lift = ease(clamp((t - gr) / (up - gr)))
        elif t < B["putdown"]:
            lift = 1.0
        else:                                                           # reps!
            lift = 0.82 + 0.18 * abs(math.cos((t - B["putdown"]) * 5.0))
        grab = clamp((t - (gr - 0.3)) / 0.3)
        KR.set_face("hyped" if t >= B["putdown"] else "determined")
        KR.pose(KB.x, KB.y, 0, crouch=lerp(0.35, 0.0, lift) * grab + 0.0, lean=lerp(22, -6, lift) * grab,
                armL=(lerp(lerp(8, 70, grab), 172, lift), 14), armR=(lerp(lerp(8, 70, grab), 172, lift), 14),
                elL=lerp(25, 4, lift), elR=lerp(25, 4, lift), knL=25 * (1 - lift) * grab, knR=25 * (1 - lift) * grab)
    WD.settle()
    if lift > 0 or (t >= gr - 0.3):
        hm = (hand(KR, "L") + hand(KR, "R")) / 2
        BENCH.location = V(BP.x, BP.y, 0) if t < gr else V(BP.x, BP.y + (hm.y - BP.y) * 0.0, hm.z - 0.36 - 0.04)
        BENCH.location.x = BP.x; BENCH.location.y = hm.y + 0.0
        if t < gr:
            BENCH.location = V(BP.x, BP.y, 0)
    else:
        BENCH.location = V(BP.x, BP.y, 0)
    bz = BENCH.location.z
    # the spotter, sitting on the pad the whole time
    sp = V(BENCH.location.x + 0.25, BENCH.location.y, bz + 0.5)
    scared = t >= gr + 0.2
    if scared:
        sit_at(PROS[0], sp, 0, "scared", armL=(lerp(60, 150, 0.5 + 0.5 * math.sin(t * 13)), 45), armR=(lerp(60, 150, 0.5 + 0.5 * math.cos(t * 12)), 45),
               elL=30, elR=30, legs=-75)
    else:
        sit_at(PROS[0], sp, 0, "determined", armL=(40, 20), armR=(40, 20), elL=60, elR=60)
    scout_row(t, V(0.4, -6.0), 0, "shocked" if t >= gr + 0.6 else "determined", look=-25 if t >= up - 0.3 else 0, n=3, step=1.4)
    WD.settle()
    if t < B["bar"]:
        cam(V(-4.0, 5.8, 1.9), V(-0.6, -0.4, 1.1), 26)
    elif t < gr - 0.2:
        cam(V(-1.9, 3.4, 2.0), V(-0.3, -0.4, 1.45), 30)
    elif t < B["spot"]:                                                 # the lift, wide enough to hold the whole bench overhead
        cam(V(-3.9, 2.4, 1.4), V(0, -0.4, lerp(1.3, 2.6, ease(clamp((t - gr) / (up - gr))))), 26)
    elif t < B["putdown"]:                                              # spotter, still on it
        hd = head_of(PROS[0])
        cam(hd + V(-1.6, 2.8, -1.0), hd + V(0, 0, -0.2), 30)
    else:
        cam(V(-3.9, 2.4, 1.4), V(0, -0.4, 2.6), 26, amp=0.1, t=t)


# ================================================================ s03: vertical
KV = V(0.0, 0.0)
ZPK = 13.2                                                              # root height at the peak (reach ~ 48 ft)


def jump_z(t):
    j, pk, ld = B["jump"], B["peak"], B["land"]
    if t < j:
        return 0.0
    if t < pk:
        u = (t - j) / (pk - j); return ZPK * (1 - (1 - u) ** 2)
    if t < pk + 0.5:
        return ZPK
    if t < ld:
        u = (t - pk - 0.5) / (ld - pk - 0.5); return ZPK * (1 - u * u)
    return 0.0


REACH = 3.15
FT = []                                                                 # when his hand clears each flag
for z in FZ:
    tt = B["jump"]
    while tt < B["peak"] and jump_z(tt) + REACH < z:
        tt += 0.005
    FT.append(tt if jump_z(tt) + REACH >= z else None)


def flags(t):
    for k, (o, z) in enumerate(zip(FLAGS, FZ)):
        base = V(VP.x - 0.36, VP.y, z)
        tk = FT[k]
        if tk is None or t < tk:
            o.location = base; continue
        a = t - tk
        r = _rnd.Random(k)
        vx, vy, vz = -1.5 - 2.5 * r.random(), (r.random() - 0.5) * 5, 2.0 + 3 * r.random()
        p = base + V(vx * a, vy * a, vz * a - 4.9 * a * a)
        if p.z <= 0.03:                                                 # lies where it landed
            ta = (vz + math.sqrt(vz * vz + 4 * 4.9 * (z - 0.03))) / 9.8
            p = base + V(vx * ta, vy * ta, 0); p.z = 0.03
            o.location = p; o.rotation_euler = (0, 0, r.random() * 6); continue
        o.location = p; o.rotation_euler = (a * (6 + 4 * r.random()), a * 5, a * 3)


def s03_vert(t):
    reset(t)
    POLE.location = (0, 0, 0)
    flags(t)
    z = jump_z(t)
    j, pk, ld = B["jump"], B["peak"], B["land"]
    if t < B["vcrouch"] + 0.1 or t >= ld + 0.25:
        if t >= ld + 0.25:
            arms_up(KR, KV, 0, "hyped", t=t)
        else:
            stand(KR, KV, 0, "stern", armL=(8, 14), armR=(8, 14))
    elif t < j:                                                         # load: crouch, arms swing back
        u = ease(clamp((t - B["vcrouch"] - 0.1) / (j - B["vcrouch"] - 0.1)))
        KR.set_face("determined")
        KR.pose(KV.x, KV.y, 0, crouch=0.5 * u, lean=30 * u, armL=(-50 * u, 10), armR=(-50 * u, 10), knL=60 * u, knR=60 * u, legL=-40 * u, legR=-40 * u)
    elif t < ld:
        up_ = t < pk + 0.5
        KR.set_face("hyped" if up_ else "smug")
        if up_:                                                         # right arm straight up, sweeping the flags
            KR.pose(KV.x, KV.y, 0, z=z, armR=(178, 4), elR=0, armL=(30, 25), elL=30, legL=-10, legR=12, knL=25, knR=8, head=-25)
        else:
            KR.pose(KV.x, KV.y, 0, z=z, armR=(60, 55), armL=(60, 55), elL=20, elR=20, legL=-20, legR=-20, knL=40, knR=40)
    else:                                                               # landing squat
        u = clamp((t - ld) / 0.25)
        KR.set_face("hyped")
        KR.pose(KV.x, KV.y, 0, crouch=0.45 * (1 - u), lean=20 * (1 - u), armL=(40, 50), armR=(40, 50), knL=60 * (1 - u), knR=60 * (1 - u), legL=-40 * (1 - u), legR=-40 * (1 - u))
    if t >= ld:
        CRATER.location = (KV.x, KV.y, 0.012); CRATER.scale = (1.7, 1.7, 1)
        puffs(t, ld, V(KV.x, KV.y, 0), n=10, spread=1.4, life=0.8, size=0.7)
    scout_row(t, V(0.2, -7.0), 0, "shocked" if t >= j + 0.3 else "determined", look=-35 if j + 0.3 <= t < ld else 0, n=3, step=1.4)
    WD.settle()
    if t < j:
        cam(V(-5.5, 5.5, 1.5), V(0.3, 0, 1.8), 26)
    elif t < pk:                                                        # riding up alongside him through the flags
        cam(V(-3.6, 4.6, z + 0.9), V(0.3, 0, z + 1.9), 24)
    elif t < pk + 1.1:                                                  # wide: 48 feet up, flags raining
        cam(V(-9.0, 13.0, 1.2), V(0.3, 0, 8.5), 18)
    elif t < ld - 0.15:                                                 # riding back down
        cam(V(-3.6, 4.6, z + 1.2), V(0.3, 0, z + 1.4), 24)
    else:
        cam(V(-4.8, 5.0, 1.1), V(0, 0, 1.3), 24, amp=0.14 if t < ld + 0.6 or t >= B["wtf"] else 0.0, t=t)


# ================================================================ s04: the interview
KP = V(0.0, 0.0)
KF = 125.0                                                               # krampus faces mostly +x, a touch toward camera
SP = V(1.25, -0.2)                                                       # where the scout stops


def neck_off(g):
    WD.settle(); return g.neck.matrix_world.translation - g.root.location


def kr_grab_pose(t):
    gr, gl = B["kgrab"], B["gulp"]
    reach = ease(clamp((t - gr) / 0.3)); lift = ease(clamp((t - gr - 0.3) / (gl - gr - 0.3)))
    KR.set_face("hyped")
    KR.pose(KP.x, KP.y, KF, crouch=0.18 * reach * (1 - lift), lean=18 * reach * (1 - lift),
            armR=(lerp(lerp(10, 62, reach), 128, lift), 6), elR=lerp(20, 62, lift), armL=(10, 14), head=lerp(18, 0, lift))


def s04_scout(t):
    reset(t)
    gr, gl, cl = B["kgrab"], B["gulp"], B["clip"]
    # krampus
    if t < gr:
        stand(KR, KP, KF, "stern" if t < B["talk"] else "smug", armL=(8, 14), armR=(8, 14), head=18 if t >= B["talk"] else 0)
        tongue_wag(t, 10)
    elif t < gl + 0.38:
        kr_grab_pose(t)
    else:                                                               # chewing, then patting the belly
        KR.set_face("smug")
        chew = 8 * abs(math.sin((t - gl) * 9)) if t < B["clip"] + 0.5 else 0
        pat = 10 * math.sin(t * 10) if t >= B["ate"] - 0.3 else 0
        KR.pose(KP.x, KP.y, KF, armL=(38 + pat, 8), elL=95, armR=(38 - pat, 8), elR=95, head=chew - 4, lean=-8 if t >= B["ate"] - 0.3 else 0)
        _u = ease(clamp((t - gl - 0.3) / 0.4)); BELLY.scale = tuple(v * _u for v in BELLYSC)
    WD.settle()
    # the scout
    off = None
    if t < gr + 0.3:
        u = clamp((t - B["swalk"]) / (B["talk"] - B["swalk"]))
        p = V(7.0, 1.2).lerp(SP, u)
        if u < 1:
            walk(SC0, p, 250, t, "determined", speed=8.0)
            WD.settle(); hold(CLIP0, SC0, "L", off=(0, 0.04, -0.05))
        else:                                                           # asks his question, clipboard up, pen pointing
            ex = "determined" if t < gr else "scared"
            stand(SC0, SP, 235, ex, armL=(70, 6), elL=60, armR=(55 + 12 * math.sin(t * 7), 4), elR=50, head=-28)
            WD.settle(); c = CLIP0; c.location = hand(SC0, "L") + fwd(235) * 0.06 + V(0, 0, 0.1)
            c.rotation_euler = (math.radians(-60), 0, -math.radians(235) + math.pi)
    elif t < gl:                                                        # dangling from krampus' fist by the collar
        SC0.set_face("scared")
        k_ = math.sin(t * 16)
        SC0.pose(0, 0, 200, legL=30 * k_, legR=-30 * k_, knL=40, knR=40, armL=(140 + 20 * k_, 40), armR=(140 - 20 * k_, 40), elL=20, elR=20, head=-20)
        WD.settle(); off = neck_off(SC0)
        hp = hand(KR, "R")
        SC0.root.location = hp - off - V(0, 0, 0.05)
        WD.settle(); hold(CLIP0, SC0, "L", off=(0, 0.04, -0.05))
    elif t < gl + 0.35:                                                 # GULP: into the mouth, shrinking
        u = ease((t - gl) / 0.35)
        SC0.set_face("scared"); SC0.pose(0, 0, 200, armL=(170, 20), armR=(170, 20), legL=0, legR=0)
        WD.settle(); off = neck_off(SC0)
        m = mouth(); hp = hand(KR, "R")
        SC0.root.scale = (1 - u,) * 3
        SC0.root.location = hp.lerp(m, u) - off * (1 - u)
    # clipboard: sticks out of his mouth, then gets slurped in
    if gl + 0.3 <= t < cl + 0.25:
        WD.settle(); m = mouth()
        f = fwd(KF)
        sl = clamp((t - cl) / 0.25)
        CLIP0.location = m + f * (0.14 * (1 - sl)) + V(0, 0, -0.04)
        CLIP0.rotation_euler = (math.radians(90), math.radians(90) + 0.2 * math.sin(t * 9) * (1 - sl), -math.radians(KF) + math.pi)
        CLIP0.scale = (1 - sl,) * 3
    impact(t, gl + 0.3, mouth() if t >= gl else None, 0.9, 0.2)
    # two more scouts watching from behind him
    for i, g in enumerate(SCOUTS[1:3]):
        p = V(-2.6 - 1.2 * i, 2.4 + 0.9 * i)
        sh = t >= gl
        stand(g, p, 125, "shocked" if sh else "determined", armL=(55, 10) if not sh else (150, 30), elL=70 if not sh else 20,
              armR=(10, 10) if not sh else (150, 30), elR=20)
        if not sh:
            WD.settle(); c = CLIPS[i + 1]; c.location = hand(g, "L") + fwd(125) * 0.08 + V(0, 0, 0.08)
            c.rotation_euler = (math.radians(-55), 0, -math.radians(125) + math.pi)
        else:                                                           # dropped
            c = CLIPS[i + 1]; c.location = p + fwd(125) * 0.5 + V(0, 0, 0.01); c.rotation_euler = (math.radians(90), 0, 0.4 * i)
    WD.settle()
    if t < B["talk"]:
        cam(V(2.0, -7.8, 1.8), V(2.4, 0.2, 1.3), 24)
    elif t < gr:
        cam(V(0.7, -4.6, 1.6), V(0.65, -0.1, 1.75), 28)
    elif t < gl + 0.6:                                                  # the grab and the gulp, both in frame
        cam(V(0.9, -4.4, 2.2), V(0.55, -0.2, 2.25), 28, amp=0.05 if t >= gl else 0.0, t=t)
    elif t < B["ate"]:                                                  # clipboard sticking out of his mouth
        m = mouth(); f = fwd(KF)
        cam(m + f * 1.6 + V(-0.9, -0.6, 0.0), m + V(0, 0, -0.05), 32)
    else:
        cam(V(0.9, -3.8, 1.7), V(0.1, 0.0, 1.75), 26, amp=0.1, t=t)


# ================================================================ s05: spat out, draft him
LP = V(2.9, -0.6)                                                        # where the scout lands


SF = 215.0                                                              # sitting scout faces down-left, toward camera


def slime(t, g, t0):
    hd = head_of(g)
    for k, o in enumerate(SLIME):
        r = _rnd.Random(k + 7)
        ang = r.random() * TAU
        if k < 6:                                                       # globs on the head and shoulders
            o.location = hd + V(math.cos(ang) * 0.16, math.sin(ang) * 0.14, 0.12 - 0.06 * k % 3 * 0.1); o.scale = (1.3,) * 3
        else:                                                           # drips running down
            ph = ((t - t0) * 0.6 + r.random()) % 1.0
            o.location = hd + V(math.cos(ang) * 0.25, math.sin(ang) * 0.2, -0.2 - 0.9 * ph); o.scale = (0.7, 0.7, 1.4)
    PUDDLE.location = (g.root.location.x, g.root.location.y, 0.015); PUDDLE.scale = (0.55, 0.55, 1)


def s05_draft(t):
    reset(t)
    sp, dr = B["spit"], B["draft"]
    # krampus: gags, spits, then smug
    if t < sp - 0.35:
        stand(KR, KP, KF, "smug", armL=(38, 8), elL=95, armR=(38, 8), elR=95)
        BELLY.scale = BELLYSC
    elif t < sp + 0.3:
        u = clamp((t - (sp - 0.35)) / 0.35)
        KR.set_face("shocked"); KR.pose(KP.x, KP.y, KF, lean=lerp(-10, 30, u), armL=(38, 8), elL=95, armR=(38, 8), elR=95, head=lerp(-15, 15, u))
        _u = 1 - clamp((t - sp) / 0.1); BELLY.scale = tuple(v * _u for v in BELLYSC)
    else:
        stand(KR, KP, KF, "smug", armL=(8, 14), armR=(8, 14))
        tongue_wag(t, 10)
    WD.settle()
    m = mouth()
    # scout: flies out of the mouth and lands on his butt
    if t < sp:
        pass
    elif t < sp + 0.6:
        u = (t - sp) / 0.6
        p = m.lerp(V(LP.x, LP.y, 0.0), u) + V(0, 0, 1.6 * 4 * u * (1 - u))
        SC0.set_face("scared")
        SC0.pose(0, 0, 250, armL=(160, 50), armR=(160, 50), legL=-60, legR=-60, knL=30, knR=30)
        SC0.root.location = p - V(0, 0, 0.9 * min(1.0, u * 1.2)); SC0.root.scale = (min(1.0, u / 0.15),) * 3
        SC0.root.rotation_euler = (0, 0, -math.radians(250)); SC0.root.rotation_euler.x = -u * 6.28
        WD.settle(); hold(CLIP0, SC0, "L", off=(0, 0.04, -0.05))
    else:
        hold_up = t >= B["hold"]
        wr = t >= B["write"]
        if t < dr:
            sit_at(SC0, V(LP.x, LP.y, 0.42), SF, "flop" if not hold_up else "determined",
                   armL=(100, 8) if hold_up else (20, 30), elL=55 if hold_up else 20,
                   armR=(85 + 6 * math.sin(t * 22) if wr else 20, 0 if wr else 30), elR=70 if wr else 20, head=10 if wr else 0)
            WD.settle()
            if hold_up:
                c = CLIP0; c.location = hand(SC0, "L") + fwd(SF) * 0.16 + V(0, 0, -0.02)
                c.rotation_euler = (math.radians(-50), 0, -math.radians(SF) + math.pi)
            else:
                hold(CLIP0, SC0, "L", off=(0, 0.04, -0.05))
        else:                                                           # turns the clipboard to us: DRAFT HIM
            sit_at(SC0, V(LP.x, LP.y, 0.42), 200, "hyped", armL=(110, 8), elL=40, armR=(110, 8), elR=40)
            WD.settle()
            hm = (hand(SC0, "L") + hand(SC0, "R")) / 2
            CLIP0.location = hm + fwd(200) * 0.12 + V(0, 0, 0.12)
            CLIP0.rotation_euler = (math.radians(-12), 0, -math.radians(200))
        if t >= B["write"] + 0.6:
            for o in DRAFT:
                o.hide_render = False
        if t >= sp + 0.6:
            slime(t, SC0, sp + 0.6)
    if sp + 0.55 <= t < sp + 0.9:
        impact(t, sp + 0.6, V(LP.x, LP.y, 0.4), 1.2, 0.22)
    WD.settle()
    if t < sp - 0.4:
        cam(V(2.3, -3.6, 1.7), V(0.2, 0.1, 1.75), 26)
    elif t < B["slime"]:                                                # wide enough for the whole arc
        cam(V(2.0, -7.6, 1.7), V(1.9, 0.4, 1.3), 24)
    elif t < B["hold"]:                                                 # slimed, face on
        hd = head_of(SC0); f = fwd(SF)
        cam(hd + f * 2.0 + V(0, 0, 0.05), hd + V(0, 0, -0.25), 30)
    elif t < dr:
        hd = head_of(SC0); f = fwd(SF)
        cam(hd + f * 2.6 + V(-f.y, f.x, 0) * 0.6 + V(0, 0, 0.4), hd + V(0.0, 0, -0.4), 28)
    elif t < B["hfs2"]:                                                 # DRAFT HIM, filling the frame
        c = CLIP0.location
        cam(c + fwd(200) * 1.05 + V(0, 0, 0.08), c, 40)
    else:                                                               # push in on a very pleased goat demon
        u = ease(clamp((t - B["hfs2"]) / 1.5))
        hd = head_of(KR)
        f = fwd(KF)
        cam(hd + f * lerp(3.2, 2.0, u) + V(0, 0, -0.1) + V(-f.y, f.x, 0) * -0.4, hd + V(0, 0, -0.15), 30)


SHOTS = [
    ("s01_dash", 0.0, B["s02"], s01_dash, False),
    ("s02_bench", B["s02"], B["s03"], s02_bench, False),
    ("s03_vert", B["s03"], B["s04"], s03_vert, False),
    ("s04_scout", B["s04"], B["s05"], s04_scout, False),
    ("s05_draft", B["s05"], DUR, s05_draft, False),
]
if __name__ == "__main__":
    run(SHOTS, DUR)
