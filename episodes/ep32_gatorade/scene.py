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
    park(BUCKET, BLOB, SKY, FLOOD, WAVE, BOARD, CUP, POW, *DROPS, *SMOKE, *STARS)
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


# ---------------------------------------------------------------- stage A: buckets carried and dumped (wins 1-8)
def stageA(t, n):
    a = t - tw(n)                                                      # -0.3 .. +0.3 around the dump
    s = 2 ** (n / 3.0)                                                 # bucket grows with the cube root of the volume
    hit = tw(n) + 0.16
    knocked = n >= 3
    # coach
    if t < hit or not knocked:
        rec = math.exp(-max(0, t - hit) * 6) if t >= hit else 0.0
        stand(COACH, CP, COACH_FACE, "smug" if t < hit else "shocked", armL=(10 + 150 * rec, 20), armR=(10 + 150 * rec, 20), elL=20, elR=20, lean=-15 * rec)
    else:
        u = ease(min(1.0, (t - hit) / 0.22))
        back_fall(COACH, CP + V(0.0, 0.0), 88 * u, -math.radians(COACH_FACE), "shocked" if u < 1 else "flop")
    # the two dumpers behind him, lifting and tipping
    lift = clamp((a + 0.3) / 0.25); tip = clamp((a - 0.0) / 0.16)
    for k, g in enumerate(DUMP):
        p = CP + V(1.3 + 0.12 * s, (k - 0.5) * (0.7 + 0.25 * s))
        stand(g, p, COACH_FACE, "hyped", armL=(lerp(60, 165, lift), 10), armR=(lerp(60, 165, lift), 10), elL=20, elR=20, lean=lerp(0, -10, lift) + 18 * tip)
    WD.settle()
    top = CP + V(1.0 + 0.1 * s, 0.0, 2.3 + 0.15 * s)
    BUCKET.location = top + V(0, 0, -0.1); BUCKET.scale = (s, s, s)
    BUCKET.rotation_euler = (0, math.radians(-150 * ease(tip)), 0)
    if 0.0 <= a < 0.35:                                                # the pour
        u = a / 0.35
        hd = CP + V(0, 0, 1.6)
        BLOB.location = top.lerp(hd, u) + V(0, 0, 0.2 * s * (1 - u)); BLOB.scale = (0.5 * s, 0.5 * s, 0.9 * s * (0.6 + u))
    drops(t, hit, CP + V(0, 0, 1.6), sc=0.6 + 0.15 * s, up=3.0)


# ---------------------------------------------------------------- stage B: too heavy to lift, it falls out of the sky (wins 9-17)
def stageB(t, n):
    a = t - tw(n)
    side = math.radians(COACH_FACE)
    y = CP.y + 1.6 * (n - 8) + 1.6 * ease(clamp((t - tw(n) - 0.12) / 0.3))   # swept down the sideline
    cpos = V(CP.x, y)
    m3 = gal(n) * 0.003785
    edge = m3 ** (1 / 3.0)
    if a < 0.12:
        back_fall(COACH, cpos, 40, -side, "scared", arms=(120, 20))
    else:
        back_fall(COACH, cpos, 88, -side, "flop", arms=(160, 30))
    if -0.3 <= a < 0.15:                                                # the cube of Gatorade falls
        u = (a + 0.3) / 0.45
        SKY.location = cpos + V(0, 0, edge / 2 + lerp(40, 0, u * u)); SKY.scale = (edge, edge, edge)
    elif 0.15 <= a < 0.45:                                              # and splatters flat
        u = (a - 0.15) / 0.3
        SKY.location = cpos + V(0, 0, edge * 0.1 * (1 - u)); SKY.scale = (edge * (1 + 1.5 * u), edge * (1 + 1.5 * u), max(0.05, edge * 0.2 * (1 - u)))
    drops(t, tw(n) + 0.15, cpos + V(0, 0, 0.3), sc=1.0 + 0.15 * (n - 8), up=6.0)
    if a >= 0.15 and a < 0.4:
        impact(t, tw(n) + 0.15, cpos + V(0, 0, 0.8), 1.5, 0.2)
    if n >= 12:                                                        # the bench floats off
        BENCH.location = (BENCH_P.x + 0.3 * (n - 12), BENCH_P.y + 0.8 * (n - 12), 0.05 * math.sin(t * 3))


# ---------------------------------------------------------------- stage C/D: flood, surfing
def surf(t, z, p):
    BOARD.location = (p.x, p.y, z + 0.06); BOARD.rotation_euler = (0.08 * math.sin(t * 3), 0.1 * math.sin(t * 2.3), math.radians(10))
    COACH.set_face("hyped")
    COACH.pose(p.x, p.y, 90, crouch=0.35, lean=15, armL=(80, 70), armR=(80, 70), elL=10, elR=10, legL=-25, legR=25)
    COACH.root.location.z = z + 0.12
    COACH.root.rotation_euler = (0.08 * math.sin(t * 3), 0.1 * math.sin(t * 2.3), -math.radians(90))


def swimmers(t, z):
    for k, g in enumerate(SWIM):
        p = V(SIDE_X - 6 - 3 * k, -6 + 6 * k)
        stand(g, p, 90 + 40 * k, "scared" if k else "hyped", armL=(170, 20 + 15 * math.sin(t * 6 + k)), armR=(170, 20 - 15 * math.sin(t * 6 + k)))
        g.root.location.z = z - 1.45 + 0.1 * math.sin(t * 2 + k)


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


# ================================================================ shots
def main(t):
    reset(t)
    n = cur_win(t)
    if t < B["b8"]:
        stageA(t, n)
    elif t < B["b17"]:
        stageB(t, n)
    else:
        lv = level(t)
        zc = min(lv, 46.0)
        FLOOD.location = (0, 0, zc - 0.5)
        p = V(SIDE_X - 8 + 6 * math.sin(t * 0.4), 20 * math.sin(t * 0.25))
        surf(t, zc, p)
        swimmers(t, zc)
        for k, g in enumerate(SWIM):
            g.root.location.x = p.x - 4 - 3 * k; g.root.location.y = p.y + 3 + 3 * k
        BENCH.location = (p.x - 6, p.y + 9, zc - 0.4 + 0.1 * math.sin(t * 2)); BENCH.rotation_euler = (0.1, 0.05, 0.6)
        columns(t, n, zc)
        if t >= B["k41"] - 0.2:                                         # win 42: the lake-sized one, a wall of orange
            u = clamp((t - B["k41"] + 0.2) / 1.0)
            WAVE.location = (0, lerp(-500, p.y - 40, u), zc - 20); WAVE.rotation_euler = (0, 0, 0)
    WD.settle()
    cams(t, n)


def cams(t, n):
    if t < B["t0"]:
        k = ease(clamp(t / B["t0"]))
        cam(vlerp(V(-10, -40, 14), V(SIDE_X - 7, -4.5, 1.9), k), CP + V(0.8, 0, 1.6), 24)
    elif t < B["k3"]:
        cam(V(SIDE_X - 6.5, -4.0, 1.8), CP + V(0.8, 0, 1.6), 26)
    elif t < B["b8"]:
        cam(V(SIDE_X - 7.5, -5.5, 2.4), CP + V(1.0, 0, 1.5), 24)
    elif t < B["b17"]:
        y = COACH.root.location.y
        cam(V(SIDE_X - 6.5, y - 6.0, 2.6), V(SIDE_X, y + 1.0, 0.8), 22)
    elif t < B["k25"]:
        cp = COACH.root.location
        cam(cp + V(-4.5, -3.2, 0.9), cp + V(0, 0, 1.1), 24)
    elif t < B["k33"]:
        cp = COACH.root.location
        cam(cp + V(-7.0, -6.0, 2.2), cp + V(0, 0, 1.0), 22)
    elif t < B["k41"] - 0.2:
        cp = COACH.root.location
        u = ease(clamp((t - B["k33"]) / 4.0))
        cam(cp + V(lerp(-7, -16, u), lerp(-6, -13, u), lerp(2.2, 6.0, u)), cp + V(0, 0, 1.2), 22)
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
