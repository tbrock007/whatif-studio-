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
LINEK = dict(COMBK, jersey=(0.5, 0.52, 0.56))
LINE = [BG(f"line{i}", 1.95, LINEK, dict(skin=SKINS[(i * 2 + 2) % 6], build=1.7, hair=(0.08, 0.06, 0.05), hair_style="short"),
           ("scared", "shocked", "determined")) for i in range(4)]
WD.settle()
PEOPLE = [KR] + PROS + SCOUTS + LINE
# belly bulge after he eats a man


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
PADZ = 0.5                                                              # pad top
BENCHB.box((0.42, 1.5, 0.1), (0, 0, PADZ - 0.05), PADM)
for y in (-0.55, 0.55):
    BENCHB.box((0.4, 0.06, PADZ - 0.1), (0, y, (PADZ - 0.1) / 2), STEEL)
for sx in (-1, 1):
    BENCHB.box((0.06, 0.06, 1.7), (sx * 0.62, 0.95, 0.85), STEEL); BENCHB.box((0.06, 0.14, 0.06), (sx * 0.62, 0.88, 1.62), STEEL)
BENCH = BENCHB.done()
BARB = STR.Batch("bar")
BARB.cyl(0.05, 4.8, (0, 0, 0), STEEL, seg=8, rot=(0, math.pi / 2, 0))
for sx in (-1, 1):
    BARB.cyl(0.34, 0.08, (sx * 2.3, 0, 0), BLKM, seg=14, rot=(0, math.pi / 2, 0)); BARB.cyl(0.26, 0.08, (sx * 2.2, 0, 0), BLKM, seg=14, rot=(0, math.pi / 2, 0))
BAR = BARB.done()
SACKM, ROPEM = M("sack", (0.45, 0.32, 0.18)), M("rope", (0.75, 0.62, 0.38))
SACK = ico("sack", 1.0, (0, -3000, -500), SACKM, None, 2)
SNECK = cyl(0.2, 0.22, (0, -3000, -500), SACKM, None, verts=10)
SHOLE = cyl(0.17, 0.02, (0, -3000, -500), M("sackin", (0.08, 0.05, 0.03)), None, verts=10)
SKNOT = cyl(0.23, 0.07, (0, -3000, -500), ROPEM, None, verts=10)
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

PROPS = [SCORCH, *FIRE, *WATCH, *CLIPS, BENCH, BAR, SACK, SNECK, SHOLE, SKNOT, POLE, *FLAGS, CRATER, *SLIME, PUDDLE, POW, *SMOKE, *STARS]
STATIC = [LANE]
BASESC = {o.name: tuple(o.scale) for o in PROPS}



def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    park(*PROPS)
    for o in PROPS:
        o.scale = BASESC[o.name]; o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0)
    for o in DRAFT:
        o.hide_render = True
    LANE.hide_render = True


SACKSC = (0.52, 0.52, 0.56)


def sack(p, t=0.0, tied=False, wig=0.0, bulge=1.0):
    """burlap sack sitting on the ground at p; open neck unless tied"""
    w = wig * math.sin(t * 17)
    SACK.location = (p.x, p.y, SACKSC[2] * bulge); SACK.scale = (SACKSC[0] * bulge, SACKSC[1] * bulge, SACKSC[2] * bulge)
    SACK.rotation_euler = (0.12 * w, 0.1 * wig * math.cos(t * 13), 0)
    top = V(p.x, p.y, 2 * SACKSC[2] * bulge)
    SNECK.location = top + V(0, 0, 0.0); SNECK.scale = (0.75, 0.75, 1) if tied else (1, 1, 1)
    SNECK.rotation_euler = SACK.rotation_euler
    if tied:
        SKNOT.location = top + V(0, 0, 0.02); SKNOT.scale = (0.75, 0.75, 1)
    else:
        SHOLE.location = top + V(0, 0, 0.11)
    return top


def fwd(face):
    return V(math.sin(math.radians(face)), math.cos(math.radians(face)), 0)


def hand(g, side="R"):
    return g.limbs[side]["hand"].matrix_world.translation.copy()


def mouth(g=KR):
    return g.neck.matrix_world @ V(0, g.fy + 0.04 * g.s, 0.2 * g.s)


def tongue_wag(t, amp=12):
    return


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
    elif t < B["sack"]:                                                 # rattles the chains at the camera
        sh = 10 * math.sin(t * 28)
        stand(KR, V(0, SY), 0, "hyped", armL=(95 + sh, 30), armR=(95 - sh, 30), elL=70, elR=70, lean=-4)
        tongue_wag(t, 14)
    elif t < B["stance"]:                                               # a sack for naughty kids
        stand(KR, V(0, SY), 0, "smug", armL=(8, 14), armR=(20, 35), elR=10)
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
    sack(V(1.45, SY - 0.2), t, tied=True, wig=0.6 if B["sack"] <= t < B["stance"] + 0.5 else 0.15)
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
    elif t < B["sack"]:                                                 # chains
        cam(V(-1.2, SY + 4.2, 1.9), V(0, SY, 1.75), 28, amp=0.03, t=t)
    elif t < B["stance"]:                                               # the sack, wriggling
        cam(V(-0.4, SY + 5.0, 1.5), V(0.7, SY - 0.1, 1.15), 26)
    elif t < B["go"]:                                                   # side-on at the line
        cam(V(-6.5, SY + 0.8, 1.0), V(0, SY + 1.6, 0.9), 28)
    elif t < B["fin"] + 0.5:                                            # tracking side-on, fire behind him
        y = KR.root.location.y
        cam(V(-4.8, y - 2.2, 1.35), V(0, y + 0.9, 1.15), 26)
    else:                                                               # reverse: him at the line, the lane on fire behind, scouts staring
        cam(V(-2.4, FY + 12.5, 1.7), V(1.2, FY + 1.0, 1.3), 24, amp=0.08 if t >= B["hfs1"] else 0.0, t=t)


# ================================================================ s02: bench (on his back, four linemen sitting on the bar)
BP = V(0, 0)


def on_back(g, hip, face, ex, **kw):
    """lies face-up: head toward -y (for face 0), hips placed exactly at `hip`"""
    g.set_face(ex)
    g.pose(0, 0, 0, **kw)
    g._z = 1.0
    r = g.root; r.rotation_mode = "XYZ"
    r.rotation_euler = Euler((math.pi / 2, 0, -math.radians(face)), "XYZ")
    r.location = (0, 0, 0)
    WD.settle()
    r.location += hip - g.hips.matrix_world.translation
    WD.settle()


LX = [-1.75, -0.95, 0.95, 1.75]


def rep_phase(t):
    kr, pd = B["krep"], B["putdown"]
    if t < kr:
        return 1.0                                                      # locked out, holding them up
    per = 1.4 if t < pd else 0.75
    return 0.5 + 0.5 * math.cos(2 * math.pi * (t - kr) / per)


def s02_bench(t):
    reset(t)
    BENCH.location = (BP.x, BP.y, 0)
    p = rep_phase(t)
    hip = V(BP.x, BP.y - 0.5, PADZ + 0.27)
    on_back(KR, hip, 180, "hyped" if t >= B["putdown"] else "determined",
            armL=(lerp(62, 90, p), 22), armR=(lerp(62, 90, p), 22), elL=lerp(100, 4, p), elR=lerp(100, 4, p),
            legL=-20, legR=-20, knL=85, knR=85, head=-10)
    hm = (hand(KR, "L") + hand(KR, "R")) / 2
    BAR.location = (BP.x, hm.y, hm.z + 0.03)
    flail = t >= B["putdown"]
    for i, g in enumerate(LINE):
        seat = V(BP.x + LX[i], hm.y, hm.z + 0.06)
        if flail:
            w = math.sin(t * 13 + i * 1.7)
            sit_at(g, seat, 30, "scared", armL=(150 + 25 * w, 45), armR=(150 - 25 * w, 45), elL=20, elR=20, legs=-80)
        else:
            sit_at(g, seat, 30, "scared" if t >= B["krep"] else "shocked", armL=(-8, 18), armR=(-8, 18), elL=5, elR=5, legs=-80)
    scout_row(t, V(-0.4, -4.8), 0, "shocked" if t >= B["krep"] else "determined", n=3, step=1.6)
    WD.settle()
    if t < B["krep"]:                                                   # slow push from the feet end
        u = clamp((t - B["s02"]) / (B["krep"] - B["s02"]))
        cam(vlerp(V(4.6, 4.0, 3.2), V(3.9, 3.4, 2.9), u), V(0, -0.3, 1.05), 22)
    elif t < B["putdown"]:
        cam(V(3.9, 3.4, 2.9), V(0, -0.3, 1.05), 22)
    else:
        cam(V(3.7, 3.2, 2.8), V(0, -0.3, 1.1), 22, amp=0.1, t=t)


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


# ================================================================ s04: the interview -> the sack
KP = V(0.0, 0.0)
KF = 180.0                                                              # faces the camera
SP = V(-1.0, -1.05)                                                     # where the scout stops to talk
SPF = 125.0
LIFT = dict(armR=(-10, 125), elR=0, armL=(8, 14))


def neck_off(g):
    WD.settle(); return g.neck.matrix_world.translation - g.root.location


_SK = {}


def sack_spot():
    """the sack sits right under his fist at full lift"""
    if "p" not in _SK:
        stand(KR, KP, KF, "smug", **LIFT); WD.settle()
        h = hand(KR, "R"); _SK["p"] = V(h.x, h.y, 0); _SK["hz"] = h.z
    return _SK["p"]


def kr_s04(t):
    gr, st = B["kgrab"], B["stuff"]
    if t < gr:
        stand(KR, KP, KF, "stern" if t < B["talk"] else "smug", armL=(8, 14), armR=(8, 14), head=12 if t >= B["talk"] else 0)
    elif t < st + 0.35:
        reach = ease(clamp((t - gr) / 0.3)); lift = ease(clamp((t - gr - 0.3) / 0.5))
        KR.set_face("hyped")
        arm = (lerp(lerp(8, 35, reach), -10, lift), lerp(lerp(14, 40, reach), 125, lift))
        KR.pose(KP.x, KP.y, KF, armR=arm, elR=lerp(15, 0, lift), armL=(8, 14), crouch=0.12 * reach * (1 - lift), lean=10 * reach * (1 - lift))
    else:                                                               # hands on hips, very pleased
        stand(KR, KP, KF, "smug", armL=(-20, 40), armR=(-20, 40), elL=110, elR=110)
    WD.settle()


def scout_held(t):
    """scout dangling from his fist by the collar (call after krampus is posed)"""
    gr = B["kgrab"]
    k_ = math.sin(t * 15)
    SC0.set_face("scared")
    SC0.pose(0, 0, 160, legL=30 * k_, legR=-30 * k_, knL=35, knR=35, armL=(130 + 20 * k_, 35), armR=(130 - 20 * k_, 35), elL=20, elR=20)
    WD.settle(); off = neck_off(SC0)
    target = hand(KR, "R") - off - V(0, 0, 0.06)
    u = ease(clamp((t - gr) / 0.3))
    if u < 1:                                                           # snatched up off his feet
        target = V(SP.x, SP.y, 0).lerp(target, u)
    SC0.root.location = target
    WD.settle(); hold(CLIP0, SC0, "L", off=(0, 0.05, -0.05))


def bg_scouts(t, shocked_at):
    for i, g in enumerate(SCOUTS[1:3]):
        p = V(1.9 + 1.0 * i, -0.6 - 0.5 * i)
        sh = t >= shocked_at
        stand(g, p, 215, "shocked" if sh else "determined", armL=(55, 10) if not sh else (150, 30), elL=70 if not sh else 20,
              armR=(10, 10) if not sh else (150, 30), elR=20)
        c = CLIPS[i + 1]
        if not sh:
            WD.settle(); c.location = hand(g, "L") + fwd(215) * 0.08 + V(0, 0, 0.08)
            c.rotation_euler = (math.radians(-55), 0, -math.radians(215) + math.pi)
        else:
            c.location = p + fwd(215) * 0.5 + V(0, 0, 0.01); c.rotation_euler = (math.radians(90), 0, 0.4 * i)


def s04_scout(t):
    reset(t)
    gr, st = B["kgrab"], B["stuff"]
    sk = sack_spot()
    kr_s04(t)
    # sack: open until he's in, then bulging, wiggling, tied
    inside = t >= st + 0.22
    sack(sk, t, tied=t >= B["clip"], wig=(0.0 if not inside else (0.5 if t < B["ate"] else 1.0)), bulge=1.12 if inside else 1.0)
    if t < gr:
        u = clamp((t - B["swalk"]) / (B["talk"] - B["swalk"]))
        p = V(-6.5, -1.6).lerp(SP, u)
        if u < 1:
            walk(SC0, p, 80, t, "determined", speed=8.0)
            WD.settle(); hold(CLIP0, SC0, "L", off=(0, 0.04, -0.05))
        else:                                                           # asks his question, clipboard up, pen pointing
            stand(SC0, SP, SPF, "determined", armL=(70, 6), elL=60, armR=(55 + 12 * math.sin(t * 7), 4), elR=50, head=-25)
            WD.settle(); c = CLIP0; c.location = hand(SC0, "L") + fwd(SPF) * 0.06 + V(0, 0, 0.1)
            c.rotation_euler = (math.radians(-60), 0, -math.radians(SPF) + math.pi)
    elif t < st:
        scout_held(t)
    elif t < st + 0.22:                                                 # dropped straight down into the sack
        a = (t - st) / 0.22
        scout_held(st - 0.001)
        SC0.root.location.z -= (SC0.root.location.z + 0.6) * a * a
        WD.settle(); hold(CLIP0, SC0, "L", off=(0, 0.05, -0.05))
    if st - 0.05 <= t < st + 0.9:
        puffs(t, st + 0.2, V(sk.x, sk.y, 1.15), n=8, spread=0.6, life=0.7, size=0.4)
    if B["clip"] <= t < B["clip"] + 0.6:
        puffs(t, B["clip"], V(sk.x, sk.y, 1.3), n=5, spread=0.4, life=0.5, size=0.3)
    bg_scouts(t, st + 0.1)
    WD.settle()
    if t < B["talk"]:
        cam(V(-2.2, -7.0, 1.7), V(-1.6, 0.0, 1.3), 24)
    elif t < gr:
        cam(V(-0.8, -4.4, 1.6), V(-0.6, -0.4, 1.65), 26)
    elif t < st + 0.6:                                                  # grab, lift, drop: all three in one frame
        cam(V(-0.8, -4.9, 1.7), V(-0.75, 0.0, 1.65), 24)
    elif t < B["ate"]:
        cam(V(-0.8, -4.0, 1.4), V(-0.7, 0.0, 1.2), 26)
    else:
        cam(V(-0.8, -4.0, 1.4), V(-0.7, 0.0, 1.2), 26, amp=0.1, t=t)


# ================================================================ s05: climbs out, draft him
LP = V(-0.55, -1.7)                                                     # where the scout lands after climbing out
SF = 165.0


def s05_draft(t):
    reset(t)
    cb, dr = B["climb"], B["draft"]
    sk = sack_spot()
    stand(KR, KP, KF, "smug" if t < cb else ("shocked" if t < B["hold"] else "smug"), armL=(-20, 40), armR=(-20, 40), elL=110, elR=110)
    WD.settle()
    if t < cb:
        sack(sk, t, tied=True, wig=0.8, bulge=1.12)
    else:
        sack(sk, t, tied=False, wig=0.0, bulge=1.0)
        a = t - cb
        if a < 0.6:                                                     # knot pops off
            SKNOT.location = V(sk.x, sk.y, 1.12 + 3.0 * a - 4.9 * a * a); SKNOT.rotation_euler = (a * 8, a * 5, 0)
    if t >= cb:
        a = t - cb
        if a < 0.3:                                                     # pops up out of the sack
            u = ease(a / 0.3)
            stand(SC0, V(sk.x, sk.y), SF, "shocked", armL=(165, 25), armR=(165, 25))
            SC0.root.location.z = lerp(-0.6, 0.75, u)
        elif a < 0.75:                                                  # hops down next to it
            u = (a - 0.3) / 0.45
            p = V(sk.x, sk.y).lerp(LP, u)
            stand(SC0, p, SF, "shocked", armL=(120, 40), armR=(120, 40), legL=-25, legR=-25, knL=40, knR=40)
            SC0.root.location.z = lerp(0.75, 0.0, u) + 0.6 * 4 * u * (1 - u)
        elif t < B["hold"]:                                             # dazed
            stand(SC0, LP, SF, "flop", armL=(15, 25), armR=(15, 25))
            WD.settle(); hd = head_of(SC0)
            for k, o in enumerate(STARS):
                ang = t * 6 + k * TAU / 3
                o.location = hd + V(0.28 * math.cos(ang), 0.28 * math.sin(ang), 0.28); o.scale = (1.6,) * 3
        elif t < dr:                                                    # reads it, then writes
            wr = t >= B["write"]
            stand(SC0, LP, SF, "determined", armL=(80, 8), elL=45, armR=(70 + 6 * math.sin(t * 22) if wr else 15, 4 if wr else 20), elR=70 if wr else 20, head=12)
        else:                                                           # holds it up to us
            stand(SC0, LP, SF, "hyped", armL=(110, 8), elL=40, armR=(110, 8), elR=40)
        WD.settle()
        if a < 0.75:
            hold(CLIP0, SC0, "L", off=(0, 0.05, -0.05))
        elif t < dr:
            c = CLIP0; c.location = hand(SC0, "L") + fwd(SF) * 0.16 + V(0, 0, 0.02)
            c.rotation_euler = (math.radians(-50), 0, -math.radians(SF) + math.pi)
        else:
            hm = (hand(SC0, "L") + hand(SC0, "R")) / 2
            CLIP0.location = hm + fwd(SF) * 0.12 + V(0, 0, 0.12)
            CLIP0.rotation_euler = (math.radians(-12), 0, -math.radians(SF))
        if t >= B["write"] + 0.6:
            for o in DRAFT:
                o.hide_render = False
    bg_scouts(t, B["climb"] + 0.3)
    WD.settle()
    if t < B["hold"]:
        cam(V(-0.9, -4.6, 1.5), V(-0.8, -0.4, 1.15), 24, amp=0.04 if t < cb else 0.0, t=t)
    elif t < dr:
        hd = head_of(SC0); f = fwd(SF)
        cam(hd + f * 2.5 + V(0, 0, 0.25), hd + V(0, 0, -0.4), 28)
    elif t < B["hfs2"]:
        c = CLIP0.location
        cam(c + fwd(SF) * 1.05 + V(0, 0, 0.08), c, 40)
    else:                                                               # push in on a very pleased goat demon
        u = ease(clamp((t - B["hfs2"]) / 1.5))
        hd = head_of(KR)
        cam(hd + fwd(KF) * lerp(3.2, 2.0, u) + V(0.3, 0, -0.1), hd + V(0, 0, -0.15), 30)


SHOTS = [
    ("s01_dash", 0.0, B["s02"], s01_dash, False),
    ("s02_bench", B["s02"], B["s03"], s02_bench, False),
    ("s03_vert", B["s03"], B["s04"], s03_vert, False),
    ("s04_scout", B["s04"], B["s05"], s04_scout, False),
    ("s05_draft", B["s05"], DUR, s05_draft, False),
]
if __name__ == "__main__":
    run(SHOTS, DUR)
