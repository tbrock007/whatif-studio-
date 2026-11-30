"""Ep32: What if the Gatorade dump doubled every win?  Made-up team, no logos.  python3 scene.py chunk|multi|times|plan ..."""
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
import random as _rnd
TAU = 2 * math.pi

TM = json.load(open(os.path.join(HERE, "timing.json")))
DUR = TM[-1]["end"] + 0.6
B = json.load(open(os.path.join(HERE, "beats.json")))
BT = 60 / B["bpm"]
WD.CAM.data.clip_end = 3000
WD.ball.hide_render = True
for _c in WD.ball.children_recursive:
    _c.hide_render = True
WD.ball.location = (0, -3000, -500)
_R = _rnd.Random(32)
GRN, GLD, WHT_, RED_ = (0.09, 0.3, 0.2), (0.98, 0.74, 0.12), (0.97, 0.97, 0.97), (0.8, 0.08, 0.1)
PUR, BLK = (0.32, 0.12, 0.5), (0.07, 0.07, 0.08)
_before = set(bpy.data.objects)
build_field(endzone=(0.5, 0.03, 0.05), crowd_cols=[RED_, WHT_, (0.08, 0.12, 0.3), RED_, (0.2, 0.2, 0.22), (0.7, 0.72, 0.76)])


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



# ================================================================ sets & props
REDM = M("red", RED_)
SIDE_X = HW - 3.0                                                      # coach stands on the home (+x) sideline, facing the field
CP = V(SIDE_X, 0.0)
GAT = (1.0, 0.5, 0.04)
GATM = STR.glow("gatorade", GAT, 1.2, alpha=0.8)
GATS = STR.glow("gatsolid", GAT, 1.25)
bk = STR.Batch("bucket")
bk.cyl(0.24, 0.42, (0, 0, 0.21), M("bucketm", (1.0, 0.45, 0.02)), seg=12); bk.cyl(0.25, 0.04, (0, 0, 0.43), WHT, seg=12)
bk.cyl(0.2, 0.02, (0, 0, 0.42), GATS, seg=12)
BUCKET = bk.done()
BLOB = ico("blob", 0.5, (0, -3000, -500), GATM, None, 2); BLOB.visible_shadow = False
SKY = cube((1.0, 1.0, 1.0), (0, -3000, -500), GATM); SKY.visible_shadow = False
DROPS = [ico(f"drop{k}", 0.09, (0, -3000, -500), GATS, None, 1) for k in range(18)]
for o in DROPS:
    o.visible_shadow = False
FLOOD = cube((5000, 5000, 1.0), (0, -3000, -500), GATM); FLOOD.visible_shadow = False
WAVE = STR.Batch("wave")
WAVE.box((400, 120, 60), (0, 0, 30), GATM, rx=math.radians(-28)); WAVE.box((400, 30, 8), (0, 52, 62), M("foam", (1.0, 0.85, 0.6)), rx=math.radians(-28))
WAVE = WAVE.done(); WAVE.visible_shadow = False
BOARD = cube((0.7, 1.9, 0.12), (0, -3000, -500), M("cooler", (1.0, 0.5, 0.05)))
# v2 props: stream, puddle, water-park bucket, fire helicopter, fire plane, spray
STREAM = cyl(0.5, 1.0, (0, -3000, -500), GATM, None, verts=12); STREAM.visible_shadow = False
PUDDLE = cyl(1.0, 0.02, (0, -3000, -500), GATM, None, verts=20); PUDDLE.visible_shadow = False
YEL = M("wpyellow", (1.0, 0.82, 0.1)); BLU = M("wpblue", (0.1, 0.55, 0.95))
wp = STR.Batch("wptower")
for sx in (-1, 1):
    for sy in (-1, 1):
        wp.box((0.35, 0.35, 7.2), (sx * 1.9, sy * 1.9, 3.6), BLU)
wp.box((4.2, 0.3, 0.3), (0, -1.9, 7.2), BLU); wp.box((4.2, 0.3, 0.3), (0, 1.9, 7.2), BLU)
wp.box((0.3, 4.2, 0.3), (1.9, 0, 7.2), BLU); wp.box((0.3, 4.2, 0.3), (-1.9, 0, 7.2), BLU)
WPTOWER = wp.done()
wb = STR.Batch("wpbucket")
wb.cyl(1.25, 1.6, (0, 0, -0.8), YEL, seg=16); wb.cyl(1.3, 0.12, (0, 0, 0.0), M("wprim", (0.95, 0.2, 0.25)), seg=16)
wb.cyl(1.12, 0.04, (0, 0, -0.06), GATS, seg=16)
WPB = wb.done()                                                         # pivot at the rim centre
HR = M("helired", (0.85, 0.12, 0.1))


def make_heli(name, col):
    hb = STR.Batch(name); HC = M(name + "m", col)
    hb.box((1.8, 5.0, 1.9), (0, 0, 0), HC); hb.box((1.6, 1.4, 1.2), (0, 2.6, -0.1), M("heliglass", (0.3, 0.45, 0.6)))
    hb.box((0.5, 5.5, 0.5), (0, -5.0, 0.4), HC); hb.box((0.15, 0.9, 1.8), (0, -7.6, 0.9), HC)
    for sx in (-1, 1):
        hb.box((0.15, 4.4, 0.15), (sx * 1.0, 0.2, -1.4), INK)
    hb.box((0.35, 0.35, 0.5), (0, 0, 1.2), INK)
    body = hb.done()
    rot = cube((14.0, 0.5, 0.06), (0, -3000, -500), INK)
    cab = cyl(0.04, 1.0, (0, -3000, -500), INK, None, verts=6)
    bm = STR.Batch(name + "bambi"); bm.cyl(1.0, 1.4, (0, 0, -0.7), M("bambim", (0.95, 0.55, 0.1)), seg=12); bm = bm.done()
    return [body, rot, cab, bm]


HELIS = [make_heli("heliA", (0.85, 0.12, 0.1)), make_heli("heliB", (0.95, 0.78, 0.1))]
HELI, ROTOR, CABLE, BAMBI = HELIS[0]
MOUND = ico("mound", 1.0, (0, -3000, -500), GATS, None, 2)
pb = STR.Batch("tanker"); PW = M("planew2", (0.95, 0.95, 0.96))
pb.cyl(1.6, 22.0, (0, 0, 0), PW, seg=14, rot=(math.pi / 2, 0, 0)); pb.ico(1.6, (0, 11.0, 0), PW, sz=(1, 1.6, 1))
pb.box((30.0, 3.6, 0.35), (0, 1.0, 0.4), PW); pb.box((0.3, 3.0, 4.0), (0, -9.5, 2.4), HR); pb.box((10.0, 2.2, 0.3), (0, -9.5, 0.6), PW)
pb.box((3.34, 6.0, 0.6), (0, 0, -0.9), HR)
for sx in (-1, 1):
    for xo in (5.5, 10.0):
        pb.cyl(0.6, 2.4, (sx * xo, 1.8, -0.5), M("eng", (0.7, 0.7, 0.75)), seg=10, rot=(math.pi / 2, 0, 0))
PLANE = pb.done()
CURTAIN = [cube((6.0, 3.0, 1.2), (0, -3000, -500), GATM) for k in range(26)]
SPRAY = [ico(f"spray{k}", 0.12, (0, -3000, -500), M("foam2", (1.0, 0.88, 0.7)), None, 1) for k in range(14)]
for o in CURTAIN + SPRAY + [STREAM, PUDDLE, MOUND] + [h[1] for h in HELIS] + [h[2] for h in HELIS]:
    o.visible_shadow = False
bb = STR.Batch("bench"); bb.box((0.5, 10.0, 0.08), (0, 0, 0.48), M("benchseat", (0.55, 0.57, 0.6)))
for yy in (-4.5, 0, 4.5):
    bb.box((0.4, 0.08, 0.48), (0, yy, 0.24), INK)
BENCH = bb.done(); BENCH_P = V(HW + 2.4, 0.0)
CUP = cyl(0.04, 0.1, (0, -3000, -500), WHT, None, verts=8)
POWM = STR.glow("pow", (1.0, 0.95, 0.4), 5.0, alpha=0.9)
POW = ico("powburst", 0.3, (0, -3000, -500), POWM, None, 1); POW.visible_shadow = False
SMOKEM = STR.glow("smoke", (1.0, 0.75, 0.4), 0.8, alpha=0.7)
SMOKE = [ico(f"smoke{k}", 0.4, (0, -3000, -500), SMOKEM, None, 1) for k in range(12)]
for o in SMOKE:
    o.visible_shadow = False
STARS = [ico(f"star{k}", 0.06, (0, -3000, -500), STR.glow("starm", (1.0, 0.9, 0.2), 4.0), None, 1) for k in range(3)]
CONF = []

# ================================================================ cast
FACES = ("determined", "shocked", "hyped", "smug", "sad", "scared", "stern", "flop")
SKINS = [(0.45, 0.3, 0.2), (0.93, 0.77, 0.64), (0.6, 0.42, 0.3), (0.36, 0.24, 0.16), (0.9, 0.73, 0.6), (0.75, 0.55, 0.4)]


def BG(name, h, kit, look, faces=FACES):
    g = Goof(name, h, kit, look, faces=faces)
    if WORLD_CFG.get("style") == "diorama":
        blockify(g, kit, look)
    return g


HOMEK = dict(football=True, helmet=RED_, jersey=RED_, trim=WHT_, shorts=WHT_, socks=RED_, shoes=WHT_, sleeves=True)
COACHK = dict(jersey=RED_, sleeves=True, trim=WHT_, pants=(0.78, 0.7, 0.55), shoes=(0.1, 0.08, 0.06), cap=RED_)
COACH = BG("coach", 1.8, COACHK, dict(skin=SKINS[2], hair=(0.2, 0.14, 0.1), hair_style="short", build=1.3), ("smug", "shocked", "scared", "flop", "hyped", "sad"))
DUMP = [BG(f"dump{i}", 1.95, HOMEK, dict(skin=SKINS[(i * 3) % 6], build=1.5), ("hyped", "smug", "scared")) for i in range(2)]
SWIM = [BG(f"swim{i}", 1.9, HOMEK, dict(skin=SKINS[(i * 2 + 1) % 6], build=1.2), ("hyped", "scared", "shocked")) for i in range(3)]
WD.settle()
PEOPLE = [COACH] + DUMP + SWIM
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



# ================================================================ timeline
BT = 60 / B["bpm"]
NW = B["wins"]


def tw(n):
    return B["t0"] + n * BT


def gal(n):
    return B["g0"] * 2 ** n


def cur_win(t):
    return int(max(0, min(NW - 1, math.floor((t - B["t0"] + 0.3) / BT))))


AREA = 127000.0                                                         # m^2 of bowl the flood fills


def level(t):
    """flood height: total gallons poured so far over the stadium bowl"""
    tot = 0.0
    for n in range(NW):
        h = tw(n) + 0.25
        if t >= h:
            tot += gal(n)
    m3 = tot * 0.003785
    lv = m3 / AREA
    return lv


def reset(t):
    for p in PEOPLE:
        if not p.root.visible_get():
            continue
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    park(BUCKET, BLOB, SKY, FLOOD, WAVE, BOARD, CUP, POW, STREAM, PUDDLE, WPTOWER, WPB, MOUND, *[o for h in HELIS for o in h], PLANE, *CURTAIN, *SPRAY, *DROPS, *SMOKE, *STARS)
    BUCKET.scale = (1, 1, 1); BUCKET.rotation_euler = (0, 0, 0)
    BENCH.location = (BENCH_P.x, BENCH_P.y, 0); BENCH.rotation_euler = (0, 0, 0)


def back_fall(g, p, ang, face_rad, ex="flop", arms=(150, 25)):
    g.set_face(ex)
    g.pose(0, 0, 0, armL=arms, armR=arms, elL=15, elR=15, legL=-10 + 0.25 * ang, legR=10 + 0.25 * ang)
    r_ = g.root; r_.rotation_mode = "XYZ"; r_.rotation_euler = (math.radians(ang), 0, face_rad)
    r_.location = (p.x, p.y, 0.0)
    WD.settle()
    lo = min((ob.matrix_world @ Vector(c)).z for ob in g.root.children_recursive if ob.type == "MESH" and ob.visible_get() for c in ob.bound_box)
    r_.location.z -= lo


COACH_FACE = 270                                                       # facing the field (-x)


def drops(t, t0, p, sc=1.0, up=4.0):
    for k, o in enumerate(DROPS):
        a = t - t0
        if 0 <= a < 0.8:
            ang = k * 0.35
            sp = sc * (1.0 + (k % 3) * 0.6)
            q = p + V(math.cos(ang) * sp * a, math.sin(ang) * sp * a, up * a * (0.6 + 0.2 * (k % 3)) - 9.8 * a * a)
            o.location = q if q.z > 0.05 else V(q.x, q.y, 0.05); s_ = sc; o.scale = (s_, s_, s_)


def columns(t, n, zc):
    """later wins just fall out of the sky as giant orange columns"""
    a = t - tw(n)
    if -0.3 <= a < 0.3:
        edge = min(26.0, (gal(n) * 0.003785) ** (1 / 3.0))
        u = (a + 0.3) / 0.6
        cp_ = COACH.root.location
        c = V(cp_.x - 30 + 12 * math.sin(n * 2.1), cp_.y + 25 + 10 * math.cos(n * 1.3))
        SKY.location = c + V(0, 0, zc + edge / 2 + lerp(220, 0, u)); SKY.scale = (edge, edge, edge * 1.6)
        drops(t, tw(n) + 0.3, c + V(0, 0, zc), sc=3.0, up=12.0)


# ---------------------------------------------------------------- v2 helpers
def fwd_fall(g, p, ang, face, ex="flop", arms=(160, 25), slide=0.0):
    """knocked forward onto his face (the water hits him from behind and above)"""
    g.set_face(ex)
    g.pose(0, 0, 0, armL=arms, armR=arms, elL=20, elR=20, legL=-0.2 * ang, legR=-0.1 * ang, knL=0.3 * ang, knR=0.2 * ang)
    r_ = g.root; r_.rotation_mode = "XYZ"; r_.rotation_euler = (-math.radians(ang), 0, -math.radians(face))
    r_.location = (p.x, p.y, 0.0)
    WD.settle()
    lo = min((ob.matrix_world @ Vector(c)).z for ob in g.root.children_recursive if ob.type == "MESH" and ob.visible_get() for c in ob.bound_box)
    r_.location.z -= lo


def stream(a, b, r):
    d = b - a; L = d.length
    if L < 0.05:
        return
    STREAM.location = (a + b) / 2; STREAM.scale = (r / 0.5, r / 0.5, L)
    STREAM.rotation_mode = "QUATERNION"; STREAM.rotation_quaternion = d.normalized().to_track_quat("Z", "Y")


def puddle(c, r):
    PUDDLE.location = (c.x, c.y, 0.015); PUDDLE.scale = (r, r, 1)


def coach_hit(t, n, hit, pos, knock):
    """standing flinch for small dumps, knocked onto his face (and back up) for bigger ones"""
    a = t - hit
    if a < 0 and n > 0 and knock:                                       # still going down from the previous one
        a += BT
    if not knock:
        rec = math.exp(-max(0.0, a) * 6) if a >= 0 else 0.0
        stand(COACH, pos, COACH_FACE, "smug" if a < 0 else "shocked", armL=(10 + 140 * rec, 30), armR=(10 + 140 * rec, 30), elL=60, elR=60,
              lean=25 * rec, crouch=0.2 * rec, head=20 * rec)
        return
    if a < 0:
        stand(COACH, pos, COACH_FACE, "scared", armL=(30, 20), armR=(30, 20), crouch=0.1)
    elif a < 0.24:
        fwd_fall(COACH, pos, 88 * ease(a / 0.24), COACH_FACE, "shocked", arms=(lerp(30, 150, a / 0.24), 30))
    elif a < 0.34:
        fwd_fall(COACH, pos, 88, COACH_FACE, "flop")
    else:                                                               # pushes back up for the next one
        fwd_fall(COACH, pos, lerp(88, 25, ease(min(1.0, (a - 0.34) / 0.24))), COACH_FACE, "scared", arms=(70, 20))


# ---------------------------------------------------------------- wins 1-4: the bucket (grows into a giant cooler)
def stage_bucket(t, n):
    a = t - tw(n)
    s = (gal(n) / 5.0) ** (1 / 3.0)
    hit = tw(n) + 0.18
    lift = clamp((a + 0.32) / 0.22); tip = ease(clamp((a + 0.02) / 0.2))
    for k, g in enumerate(DUMP):                                       # one on each side of the bucket, arms up holding it
        p = CP + V(1.25 + 0.15 * s, (k - 0.5) * (0.75 + 0.42 * s))
        stand(g, p, COACH_FACE + (25 if k else -25), "hyped", armL=(lerp(70, 170, lift) - 30 * tip, 10), armR=(lerp(70, 170, lift) - 30 * tip, 10), elL=10, elR=10,
              lean=lerp(0, -6, lift) + 14 * tip)
    WD.settle()
    hold_pt = CP + V(0.85 + 0.1 * s, 0, lerp(1.5, 2.25, lift) + 0.08 * s)   # held up over the back of his head
    BUCKET.scale = (s, s, s)
    BUCKET.rotation_euler = (0, math.radians(-125 * tip), 0)          # tips toward the coach (-x)
    BUCKET.location = hold_pt + V(0.0, 0, -0.21 * s * (1 - tip))
    knock = n >= 2
    WD.settle()
    if 0.0 <= a < 0.4:                                                 # the pour: lip -> his head
        lip = BUCKET.matrix_world @ V(0, 0, 0.42)
        hd = head_of(COACH) if COACH.root.location.z > -100 else CP + V(0, 0, 1.7)
        u = min(1.0, a / 0.16)
        stream(lip, lip.lerp(CP + V(0.15, 0, 1.6), u), 0.12 * s)
    coach_hit(t, n, hit, CP, knock)
    drops(t, hit, CP + V(0, 0, 1.6), sc=0.6 + 0.2 * s, up=2.5)
    puddle(CP + V(0.2, 0), 0.4 + 0.25 * n + 0.4 * clamp((t - hit) / 0.3))


# ---------------------------------------------------------------- wins 5-8: water-park tipping bucket
def stage_waterpark(t, n):
    a = t - tw(n)
    hit = tw(n) + 0.22
    WPTOWER.location = (CP.x + 0.4, CP.y, 0)
    tip = ease(clamp((a + 0.05) / 0.25)) if a < 0.35 else ease(clamp(1 - (a - 0.35) / 0.25))
    WPB.location = (CP.x + 0.9, CP.y, 7.0); WPB.rotation_euler = (0, math.radians(-115 * tip), 0)
    WPB.scale = (1, 1, 1)
    if 0.02 <= a < 0.42:
        lip = WPB.matrix_world @ V(-1.2, 0, 0.0)
        stream(lip, V(CP.x - 0.2, CP.y, 0.2), 0.55)
    for k, g in enumerate(DUMP):                                       # the players just watch and lose it
        arms_up(g, CP + V(2.5, (k - 0.5) * 5.0), COACH_FACE + (30 if k else -30), "hyped", t=t + k)
    coach_hit(t, n, hit, CP, True)
    drops(t, hit, CP + V(0, 0, 0.4), sc=1.6, up=4.0)
    puddle(CP + V(0.2, 0), 3.0 + 0.4 * (n - 4) + 0.8 * clamp((t - hit) / 0.3))


# ---------------------------------------------------------------- wins 9-12: fire helicopter, wins 13-17: fire plane
SPOT = V(CP.x, CP.y + 5.1)                                              # where he stands for the air drops
HTIMES = [(B["b8"], B["b8"] + 0.4, B["b8"] + 0.9, B["b8"] + 1.4),   # heli A: arrive, open, close, gone
          (B["b8"] + 0.8, B["b8"] + 1.2, B["b8"] + 1.7, B["b8"] + 2.4)]
HITS = [h[1] + 0.15 for h in HTIMES]


def place_heli(h, t, k):
    body, rot, cab, bm = h
    ta, to, tc, tg = HTIMES[k]
    if t < ta or t > tg:
        return None
    if t < to:
        u = ease((t - ta) / (to - ta)); off = V(0, lerp(-45, 0, u), lerp(14, 0, u))
    elif t < tc:
        off = V(0, 0, 0)
    else:
        u = ease((t - tc) / (tg - tc)); off = V(0, lerp(0, 60, u), lerp(0, 10, u))
    hc = SPOT + V(4.0, -1.5 + (0.6 if k else 0), 22.0 + 0.3 * math.sin(t * 2)) + off
    body.location = hc; body.rotation_euler = (0.08 if t < to else -0.05, -0.05, math.radians(10))
    rot.location = hc + V(0, 0, 1.45); rot.rotation_euler = (0, 0, t * 25)
    bp = hc + V(-3.2, 1.8, -13.0) + V(0.3 * math.sin(t * 1.3), 0, 0)
    bm.location = bp; bm.rotation_euler = (0.1 * math.sin(t * 1.7), 0.1 * math.sin(t * 1.3), 0)
    top = hc + V(0, 0, -1.2)
    d = top - bp; cab.location = (top + bp) / 2; cab.scale = (1, 1, d.length)
    cab.rotation_mode = "QUATERNION"; cab.rotation_quaternion = d.normalized().to_track_quat("Z", "Y")
    return bp, to, tc


def coach_air(t, hits, face=180, look=True):
    """stands looking up until a load actually lands on him, goes down face first, gets back up"""
    past = [h for h in hits if h <= t]
    if not past:
        stand(COACH, SPOT, face, "scared", armL=(40, 30), armR=(40, 30), head=-35 if look else 0, crouch=0.1)
        return
    a = t - past[-1]
    if a < 0.24:
        fwd_fall(COACH, SPOT, 88 * ease(a / 0.24), face, "shocked", arms=(lerp(40, 150, a / 0.24), 30))
    elif a < 0.45:
        fwd_fall(COACH, SPOT, 88, face, "flop")
    elif a < 0.85:
        fwd_fall(COACH, SPOT, lerp(88, 0, ease((a - 0.45) / 0.4)), face, "scared", arms=(70, 20))
    else:
        stand(COACH, SPOT, face, "scared", armL=(40, 30), armR=(40, 30), head=-35 if look else 0, crouch=0.1)


def stage_heli(t, n):
    for k, h in enumerate(HELIS):
        r = place_heli(h, t, k)
        if r is None:
            continue
        bp, to, tc = r
        if to <= t < tc:                                               # the bucket opens. once.
            u = clamp((t - to) / 0.15)
            stream(bp + V(0, 0, -1.4), (bp + V(0, 0, -1.4)).lerp(SPOT + V(0, 0, 0.1), u), 0.8 + 0.25 * k)
    coach_air(t, HITS)
    for i, hh in enumerate(HITS):
        drops(t, hh, SPOT + V(0, 0, 0.3), sc=2.0 + 0.5 * i, up=5.0)
        if 0 <= t - hh < 0.25:
            impact(t, hh, SPOT + V(0, 0, 0.8), 1.4, 0.2)
    puddle(SPOT, 4.0 + 1.5 * len([h for h in HITS if h <= t]))


def plane_xy(t):
    t0, t1 = tw(12) - 0.4, tw(17) - 0.3
    u = clamp((t - t0) / (t1 - t0))
    return V(SPOT.x, lerp(-50, 90, u), 34.0 - 4 * math.sin(u * math.pi)), u


BURY = tw(15)


def stage_plane(t, n):
    pp, u = plane_xy(t)
    PLANE.location = pp; PLANE.rotation_euler = (math.radians(4), math.radians(-6), 0)
    t0 = tw(12) - 0.4
    for k, o in enumerate(CURTAIN):
        ts = t0 + k * 0.12
        a = t - ts
        if a < 0 or a > 2.2:
            continue
        src, _ = plane_xy(ts)
        z = src.z - 1.0 - 0.5 * 30 * a * a
        if z < 0:
            continue
        sz = 1.0 + 1.6 * a
        o.location = (src.x + 0.6 * math.sin(k), src.y + 5 * a, z); o.scale = (1.6 * sz, 2.0 + 1.0 * a, 2.0 + 4.0 * a)
    st = tw(12) - 0.3
    if t < BURY:
        if t < st + 0.5:                                               # still getting up from the second heli
            fwd_fall(COACH, SPOT, lerp(88, 0, ease((t - st) / 0.5)), 180, "scared", arms=(70, 20))
        else:                                                           # bracing, staring up at the plane
            stand(COACH, SPOT, 180, "scared", armL=(150, 35), armR=(150, 35), elL=80, elR=80, head=-40, crouch=0.2, lean=-8)
    else:                                                               # buried. gone.
        a = t - BURY
        g = ease(min(1.0, a / 0.5))
        MOUND.location = (SPOT.x, SPOT.y, 0.0); MOUND.scale = (3.6 * g, 3.6 * g, 2.6 * g)
        if a < 0.35:
            stand(COACH, SPOT, 180, "shocked", armL=(165, 25), armR=(165, 25), head=-40)
            COACH.root.location.z = -1.8 * ease(a / 0.35)
        drops(t, BURY, SPOT + V(0, 0, 1.0), sc=3.0, up=7.0)
        if a < 0.3:
            impact(t, BURY, SPOT + V(0, 0, 1.5), 2.2, 0.25)
    puddle(SPOT, 7.0)


# ---------------------------------------------------------------- wins 18+: out of hand. swim, then surf
def surf_path(t):
    """carving S-turns across the flooded stadium"""
    x = SIDE_X - 10 + 7 * math.sin(t * 0.55)
    y = -6 + 9 * t * 0.35 % 60 - 20 if False else 18 * math.sin(t * 0.3)
    dx = 7 * 0.55 * math.cos(t * 0.55); dy = 18 * 0.3 * math.cos(t * 0.3)
    return V(x, y), math.atan2(dx, dy)


def swim_pose(g, p, heading_deg, t, z, k=0):
    """freestyle: face down, arms windmilling, legs kicking"""
    w = 7.0
    g.set_face("scared" if k else "determined")
    g.pose(0, 0, 0, armL=(90 + 120 * math.sin(t * w + k), 15), armR=(90 - 120 * math.sin(t * w + k), 15), elL=20, elR=20,
           legL=18 * math.sin(t * w * 1.6 + k), legR=-18 * math.sin(t * w * 1.6 + k))
    r_ = g.root; r_.rotation_mode = "XYZ"
    r_.rotation_euler = (-math.radians(84), 0.12 * math.sin(t * w + k), -math.radians(heading_deg))
    r_.location = (p.x, p.y, z - 0.28)


def surf(t, z):
    p, hd = surf_path(t)
    yaw = hd                                                            # board points where he's going
    carve = 0.18 * math.cos(t * 0.55)
    BOARD.location = (p.x, p.y, z + 0.06); BOARD.rotation_mode = "XYZ"; BOARD.rotation_euler = (0.0, carve, -yaw)
    face = math.degrees(yaw) + 90                                       # stands sideways on the board
    COACH.set_face("hyped")
    COACH.pose(0, 0, 0, crouch=0.38, lean=8, armL=(25, 85), armR=(25, 85), elL=15, elR=15, legL=-22, legR=22, knL=35, knR=35, head=-60)
    r_ = COACH.root; r_.rotation_mode = "XYZ"; r_.rotation_euler = (0, carve, -math.radians(face)); r_.location = (p.x, p.y, z + 0.12)
    back = V(-math.sin(yaw), -math.cos(yaw), 0)
    for k, o in enumerate(SPRAY):                                       # spray off the tail
        ph = (t * 2.5 + k / len(SPRAY)) % 1.0
        side = V(math.cos(yaw), -math.sin(yaw), 0) * (0.6 if k % 2 else -0.6)
        o.location = p + back * (1.0 + 2.5 * ph) + side * ph + V(0, 0, z + 0.2 + 1.2 * ph - 2.0 * ph * ph)
        s_ = 1.5 * (1 - ph) + 0.3; o.scale = (s_, s_, s_)
    return p


def flood_stage(t, n):
    lv = level(t)
    zc = max(0.6, min(lv, 46.0))
    FLOOD.location = (0, 0, zc - 0.5)
    tsurf = tw(21)
    if t < tsurf:                                                      # swimming for his life first
        p = V(SPOT.x - 2.5 - 2.2 * (t - tw(17)), SPOT.y + 1.0)
        swim_pose(COACH, p, 270, t, zc)
        if t >= tsurf - 0.6:                                           # the cooler lid floats up next to him
            BOARD.location = (p.x - 1.2, p.y + 0.4, zc + 0.06); BOARD.rotation_euler = (0, 0, 0.3)
    else:
        p = surf(t, zc)
    for k, g in enumerate(SWIM):
        q = p + V(-4 - 3 * k, 3 + 3 * k)
        swim_pose(g, q, 200 + 40 * k, t, zc, k=k + 1)
    BENCH.location = (p.x - 6, p.y + 9, zc - 0.4 + 0.1 * math.sin(t * 2)); BENCH.rotation_euler = (0.1, 0.05, 0.6)
    columns(t, n, zc)
    if t >= B["k41"] - 0.2:                                            # win 42: the lake-sized one, a wall of orange
        u = clamp((t - B["k41"] + 0.2) / 1.0)
        WAVE.location = (0, lerp(-500, p.y - 40, u), zc - 20); WAVE.rotation_euler = (0, 0, 0)
    return p


# ================================================================ shots
def main(t):
    reset(t)
    n = cur_win(t)
    if n < 4:
        stage_bucket(t, n)
    elif n < 8:
        stage_waterpark(t, n)
    elif n < 12:
        stage_heli(t, n)
    elif n < 17:
        stage_plane(t, n)
    else:
        flood_stage(t, n)
    WD.settle()
    cams(t, n)


def cams(t, n):
    if t < B["t0"]:
        k = ease(clamp(t / B["t0"]))
        cam(vlerp(V(-10, -40, 14), V(SIDE_X - 6.0, -3.6, 1.9), k), CP + V(0.8, 0, 1.6), 24)
    elif n < 4:                                                         # front-side: coach, bucket, dumpers all in frame
        cam(CP + V(0.2, -5.6, 1.7), CP + V(0.6, 0, 1.55), 26)
    elif n < 8:
        cam(V(SIDE_X - 9.5, -6.5, 2.4), CP + V(0.6, 0, 3.4), 22)
    elif n < 12:
        cam(V(SIDE_X - 10, SPOT.y - 9, 1.6), V(SIDE_X + 1, SPOT.y + 1, 8.0), 20)
    elif t < BURY - 0.2:
        cam(V(SIDE_X - 13, SPOT.y - 12, 1.2), V(SIDE_X - 1, SPOT.y, 8.5), 16)
    elif n < 17:
        cam(V(SIDE_X - 8, SPOT.y - 7, 2.6), SPOT + V(0, 0, 1.2), 22, amp=0.15 if t < BURY + 0.5 else 0.0, t=t)
    elif t < tw(21):
        cp = COACH.root.location
        cam(cp + V(-1.2, -4.8, 1.7), cp + V(-0.8, 0, 0.0), 24)
    elif t < B["k33"]:
        cp = COACH.root.location
        cam(cp + V(-5.0, -5.5, 1.6), cp + V(0, 0, 1.0), 24)
    elif t < B["k41"] - 0.2:
        cp = COACH.root.location
        u = ease(clamp((t - B["k33"]) / 4.0))
        cam(cp + V(lerp(-5, -14, u), lerp(-5.5, -13, u), lerp(1.6, 5.0, u)), cp + V(0, 0, 1.2), 22)
    else:
        cp = COACH.root.location
        cam(cp + V(-5.0, 13.0, 2.6), cp + V(0, -18, 9.0), 20, amp=0.15, t=t)


def loss(t):
    """they lost the Super Bowl. the other team dumped one cup."""
    reset(t)
    stand(COACH, CP, 90, "sad", armL=(5, 8), armR=(5, 8), lean=8)
    cu = B["cup"]
    tos = clamp((t - cu + 0.3) / 0.3)
    g = SWIM[0]
    stand(g, CP + V(0.35, 1.15), 200, "smug", armR=(lerp(60, 150, tos), 20), elR=20)
    WD.settle()
    h = g.limbs["R"]["hand"].matrix_world.translation
    if t < cu:
        CUP.location = h + V(0, 0, 0.05); CUP.rotation_euler = (0, math.radians(-120 * tos), 0)
    else:
        CUP.location = h + V(0, 0, 0.05); CUP.rotation_euler = (0, math.radians(-120), 0)
        hd = head_of(COACH)
        for k, o in enumerate(DROPS[:5]):
            a = t - cu - 0.05 * k
            if 0 <= a < 0.5:
                o.location = h.lerp(hd, min(1, a / 0.25)) + V(0, 0, -max(0, a - 0.25) * 2); o.scale = (0.4, 0.4, 0.4)
    hd = head_of(COACH)
    cam(hd + V(3.0, -1.0, -0.3), hd + V(0.1, 0.5, -0.45), 24)


SHOTS = [
    ("s01_bucket", 0.0, B["b8"], main, False),
    ("s02_sky", B["b8"], B["b17"], main, False),
    ("s03_flood", B["b17"], B["k25"], main, False),
    ("s04_surf", B["k25"], B["k33"], main, False),
    ("s05_ocean", B["k33"], B["loss"], main, False),
    ("s06_loss", B["loss"], DUR, loss, False),
]
if os.environ.get("CAMOVR"):
    _c = [float(v) for v in os.environ["CAMOVR"].split(",")]
    SHOTS = [(n, a_, b_, (lambda f: (lambda t: (f(t), cam(V(*_c[:3]), V(*_c[3:6]), _c[6]))))(fn), st) for n, a_, b_, fn, st in SHOTS]
if __name__ == "__main__":
    run(SHOTS, DUR)
