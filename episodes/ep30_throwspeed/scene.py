"""Ep30: What if a QB threw 10% harder on every pass?  Made-up team, no logos.  python3 scene.py chunk|multi|times|plan ..."""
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
_R = _rnd.Random(30)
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
EZB = GL + EZ
QBP, WRP = V(0, -9.0), V(0, 9.0)
# jumbotron over the far end-zone stands
JT = V(0.0, EZB + 15.0, 12.0)
jb = STR.Batch("jumbotron")
for sx in (-1, 1):
    jb.box((0.6, 0.6, 12.0), (JT.x + sx * 6.5, JT.y + 0.6, 6.0), M("jtpost", (0.3, 0.31, 0.35)))
jb.box((16.0, 0.8, 8.0), (JT.x, JT.y + 0.5, JT.z), M("jtframe", (0.12, 0.12, 0.14)))
JTB = jb.done()
JSCREEN = cube((15.0, 0.1, 7.0), (JT.x, JT.y, JT.z), STR.glow("screen", (0.2, 0.55, 1.0), 1.4))
JT_TXT = STR.sign_text("TOUCHDOWN!", 1.5, GLD, (JT.x, JT.y - 0.12, JT.z), rz=0.0)
JDEAD = cube((15.0, 0.1, 7.0), (0, -3000, -500), M("deadscreen", (0.05, 0.05, 0.06)))
SHARDM = STR.glow("shard", (0.35, 0.7, 1.0), 1.5)
SHARDS = [cube((0.5, 0.05, 0.4), (0, -3000, -500), SHARDM) for k in range(26)]
for k, o in enumerate(SHARDS):
    o["seed"] = (_R.uniform(-7, 7), _R.uniform(-3, 3), _R.uniform(0, 6.28))
# holes punched in the far stands (one per throw from #29 on)
HOLEM = M("holem", (0.02, 0.02, 0.025))
HOLES, HOLE_P = [], []
for k in range(33):
    r = _R.randrange(1, 10); x = _R.uniform(-16, 16)
    p = V(x, EZB + 7 + r * 0.9 - 0.5, 0.5 + r * 0.5 + 0.35)
    HOLE_P.append(p)
    o = cube((1.3, 0.3, 1.1), (0, -3000, -500), HOLEM); o.rotation_euler = (0, 0, _R.uniform(-0.3, 0.3)); HOLES.append(o)
# balls + speed trails
PIG = M("pigskin", (0.5, 0.26, 0.12))
FIREB = STR.glow("fireball", (1.0, 0.45, 0.08), 5.0)
TRAILM = STR.glow("trail", (1.0, 0.95, 0.85), 1.6, alpha=0.6)
FTRAILM = STR.glow("ftrail", (1.0, 0.45, 0.05), 4.0, alpha=0.8)
BALLS = []
for k in range(4):
    b = ico(f"ball{k}", 0.12, (0, -3000, -500), PIG, None, 1); b.scale = (1.4, 2.2, 1.4)
    tr = cyl(0.08, 1.0, (0, -3000, -500), TRAILM, None, verts=8); tr.visible_shadow = False
    ftr = cyl(0.14, 1.0, (0, -3000, -500), FTRAILM, None, verts=8); ftr.visible_shadow = False
    BALLS.append((b, tr, ftr))
BOOM = ico("boom", 1.0, (0, -3000, -500), STR.glow("boomm", (1.0, 1.0, 1.0), 1.0, alpha=0.25), None, 2); BOOM.visible_shadow = False
SCORCH = cube((0.6, 1.0, 0.02), (0, -3000, -500), M("scorch", (0.06, 0.05, 0.04)))
POWM = STR.glow("pow", (1.0, 0.95, 0.4), 5.0, alpha=0.9)
POW = ico("powburst", 0.3, (0, -3000, -500), POWM, None, 1); POW.visible_shadow = False
SMOKEM = STR.glow("smoke", (0.7, 0.68, 0.65), 0.7, alpha=0.75)
SMOKE = [ico(f"smoke{k}", 0.4, (0, -3000, -500), SMOKEM, None, 1) for k in range(12)]
FLAMES = [ico(f"glovefire{k}", 0.09, (0, -3000, -500), FIREB, None, 1) for k in range(6)]
for o in SMOKE + FLAMES:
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
QB = BG("qb", 1.9, HOMEK, dict(skin=SKINS[1], build=1.05), ("determined", "smug", "hyped", "shocked", "flop"))
WRS = [BG(f"wr{i}", 1.85, HOMEK, dict(skin=SKINS[(i * 2 + 3) % 6], build=1.0), ("determined", "scared", "shocked", "flop")) for i in range(4)]
WD.settle()
PEOPLE = [QB] + WRS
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
NT = B["throws"]
REL = V(0.35, 0.25, 2.05)                                              # release point, relative to the QB


def ti(i):
    return B["t0"] + i * BT


def mph(i):
    return B["v0"] * B["rate"] ** i


def slide(j):
    return 0.15 * 1.13 ** j if j < 15 else 1.2


def S(c):
    return sum(slide(j) for j in range(c + 1)) if c >= 0 else 0.0


def target(i):
    if i < 24:
        return WRP + V(0, S(i - 1), 1.2)
    if i < 27:
        return WRP + V((i - 25) * 1.8, 0.0, 1.2)
    if i == 27:
        return V(JT.x - 2.0, JT.y - 0.1, JT.z + 1.0)
    if i < 60:
        return HOLE_P[(i - 28) % len(HOLE_P)]
    return None


def flight(i):
    tg = target(i)
    if tg is None:
        return 9.0
    d = (tg - (QBP + REL)).length
    return max(0.05, min(0.55, d / (mph(i) * 0.447)))


def arrive(i):
    return ti(i) + 0.12 + flight(i)


def ball_at(i, t):
    """position of throw i at time t (None if not in the air)"""
    r0 = ti(i) + 0.12
    if t < r0:
        return None
    a = t - r0
    R = QBP + REL
    if i == NT - 1:                                                    # the orbital one
        d = V(0, 0.55, 0.835).normalized()
        return R + d * (90.0 * a + 25 * a * a)
    fl = flight(i)
    if a > fl:
        return None
    u = a / fl
    tg = target(i)
    return R.lerp(tg, u) + V(0, 0, 1.4 * fl * math.sin(u * math.pi))


def reset(t):
    for p in PEOPLE:
        if not p.root.visible_get():
            continue
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    for b, tr, ftr in BALLS:
        park(b, tr, ftr)
    park(BOOM, SCORCH, POW, JDEAD, *SHARDS, *HOLES, *SMOKE, *FLAMES, *STARS)
    JSCREEN.location = (JT.x, JT.y, JT.z); JT_TXT.location = (JT.x, JT.y - 0.12, JT.z)


def place_trail(tr, p, back, L):
    d = back.normalized()
    tr.location = p + d * (L / 2); tr.scale = (1, 1, L)
    tr.rotation_mode = "QUATERNION"; tr.rotation_quaternion = d.to_track_quat("Z", "Y")


def balls(t):
    k = 0
    for i in range(NT):
        if k >= len(BALLS):
            break
        p = ball_at(i, t)
        if p is None:
            continue
        b, tr, ftr = BALLS[k]; k += 1
        hot = i >= 44
        b.data.materials[0] = FIREB if hot else PIG
        b.location = p; b.rotation_euler = (t * 20, 0, 0)
        R = QBP + REL
        v = mph(i)
        L = min((p - R).length, 1.5 + max(0.0, (v - 120) / 40.0))
        if L > 0.3:
            place_trail(ftr if hot else tr, p, R - p, L)
            if hot:
                place_trail(tr, p, R - p, L * 0.6)


def qb(t, i, fire=False):
    """a throw on every beat"""
    u = clamp((t - (ti(i) - 0.15)) / 0.3)
    QB.set_face("smug" if i < 30 else "hyped")
    QB.pose(QBP.x, QBP.y, 0, armR=(lerp(115, 40, u), lerp(25, 10, u)), elR=lerp(115, 10, u), armL=(lerp(45, 20, u), -10), elL=40, lean=lerp(-4, 18, u))
    WD.settle()
    if fire:
        h = QB.limbs["R"]["hand"].matrix_world.translation
        for k, o in enumerate(FLAMES):
            ph = (t * 3 + k / len(FLAMES)) % 1.0
            o.location = h + V(0.1 * math.cos(k * 2.1), 0.1 * math.sin(k * 2.1), 0.05 + 0.4 * ph); s_ = 1.6 * (1 - ph); o.scale = (s_, s_, s_)


def cur_throw(t):
    return int(max(0, min(NT - 1, round((t - B["t0"]) / BT))))


def wr0(t):
    """catches everything, slides further back every time, then starts getting flattened"""
    c = -1
    for i in range(min(24, NT)):
        if arrive(i) <= t:
            c = i
    if c < 0:
        stand(WRS[0], WRP, 180, "determined", armL=(75, 10), armR=(75, 10), elL=30, elR=30)
        return
    a = t - arrive(c)
    y = WRP.y + S(c - 1) + slide(c) * ease(min(1.0, a / 0.25))
    g = WRS[0]
    if c < 15:
        stand(g, V(0, y), 180, "determined" if c < 8 else "scared", armL=(85, 8), armR=(85, 8), elL=30, elR=30, lean=-10 if a < 0.25 else 0)
        if c > 6 and a < 0.5:
            puffs(t, arrive(c), V(0, y, 0.0), n=6, spread=0.4, life=0.5, size=0.5)
    else:
        if a < 0.32:
            lie(g, 0, y + 0.8, 180, "flop", arms=(160, 20))
        else:
            stand(g, V(0, y), 180, "scared", armL=(85, 8), armR=(85, 8), elL=30, elR=30)
        if a < 0.4:
            impact(t, arrive(c), V(0, y - 0.3, 1.2), 0.9, 0.2)


def launched(t):
    for k in range(3):
        i = 24 + k
        g = WRS[k + 1]
        base = WRP + V((i - 25) * 1.8, 0.0)
        ta = arrive(i)
        if t < ta:
            stand(g, base, 180, "determined" if t < ta - 0.6 else "scared", armL=(85, 8), armR=(85, 8), elL=30, elR=30)
        else:
            u = clamp((t - ta) / 0.7)
            land = V(base.x * 2.5, EZB + 9.5, 0.0)
            land.z = 0.5 + ((land.y - (EZB + 7)) / 0.9) * 0.5 + 0.3
            p = base.lerp(land, u) + V(0, 0, 6.0 * math.sin(u * math.pi))
            if u < 1:
                tuck(g, p, 180, rot=TAU * 1.5 * u)
            else:
                lie(g, land.x, land.y, 180, "flop", arms=(160, 20), z=land.z)


def boom(t):
    ta = arrive(27)
    if t < ta:
        return
    a = t - ta
    if a < 0.6:
        s_ = 60 * a; BOOM.location = (JT.x, JT.y - 4, JT.z); BOOM.scale = (s_, s_, s_)
    park(JSCREEN, JT_TXT)
    JDEAD.location = (JT.x, JT.y, JT.z)
    for o in SHARDS:
        dx, dz, ph = o["seed"]
        z = JT.z + dz + 3 * a - 9.8 * a * a / 2
        o.location = (JT.x + dx + dx * 0.2 * a, JT.y - 0.3 - 4 * a, max(0.05, z)); o.rotation_euler = (a * 7 + ph, a * 5, ph)


def holes(t):
    for i in range(28, NT - 1):
        ta = arrive(i)
        if t >= ta:
            HOLES[(i - 28) % len(HOLES)].location = HOLE_P[(i - 28) % len(HOLE_P)]
            if t - ta < 0.2:
                impact(t, ta, HOLE_P[(i - 28) % len(HOLE_P)] + V(0, -0.6, 0), 1.6, 0.2)


def world(t, i):
    if t >= ti(44):
        SCORCH.location = (0, (QBP.y + 52) / 2, 0.012); SCORCH.scale = (0.6, 52 - QBP.y, 0.02)
    boom(t)
    holes(t)
    if t < ti(24) + 0.1:
        wr0(t)
    elif t < ti(28):
        launched(t)
    else:
        for k in range(3):
            g = WRS[k + 1]; base = WRP + V((24 + k - 25) * 1.8, 0.0)
            land = V(base.x * 2.5, EZB + 9.5); z = 0.5 + ((land.y - (EZB + 7)) / 0.9) * 0.5 + 0.3
            lie(g, land.x, land.y, 180, "flop", arms=(160, 20), z=z)


def play(t):
    reset(t)
    i = cur_throw(t)
    if t < B["orbit"] + 0.4:
        qb(t, i, fire=i >= 52)
    else:
        stand(QB, QBP, 0, "smug", armR=(40, 10), elR=10)
    world(t, i)
    balls(t)
    WD.settle()
    return i


def cams(t, i):
    if t < B["t0"]:
        k = ease(clamp(t / B["t0"]))
        cam(vlerp(V(-16, -30, 9), V(1.3, -14.0, 2.5), k), V(0, 4, 1.2), 24)
    elif t < B["k8"]:                                                  # over the shoulder
        cam(V(1.3, -14.0, 2.5), V(0, 6, 1.3), 26)
    elif t < B["k15"]:                                                 # the receiver, ball coming at us
        y = WRS[0].root.location.y
        cam(V(3.0, y - 4.5, 1.5), V(0, y, 1.1), 24)
    elif t < B["k24"]:                                                 # flattened, side-on
        y = WRS[0].root.location.y
        cam(V(5.0, y - 0.5, 1.4), V(0, y + 0.3, 0.8), 24)
    elif t < B["k27"]:                                                 # receivers into the stands
        cam(V(2.0, -3.0, 2.4), V(0, 40, 4.0), 24)
    elif t < B["k28"]:                                                 # SONIC BOOM
        cam(V(-8, 30, 3.5), V(JT.x, JT.y, JT.z - 1), 26, amp=0.25 if t >= arrive(27) else 0.0, t=t)
    elif t < B["k36"]:                                                 # straight through the far stands
        cam(V(1.0, -13.5, 2.2), V(0, 60, 4.0), 55)
    elif t < B["k44"]:
        cam(V(-6, 38, 3.2), V(0, 62, 3.6), 24)
    elif t < B["k52"]:                                                 # on fire, scorching the turf
        cam(V(2.6, -5.0, 1.0), V(-0.6, 4.0, 1.6), 20)
    elif t < B["orbit"]:                                               # his glove is on fire
        h = QB.limbs["R"]["hand"].matrix_world.translation
        cam(QBP + V(2.2, 2.4, 2.2), QBP + V(0.2, 0.2, 1.8), 26)
    elif t < B["later"]:                                               # orbit
        p = ball_at(NT - 1, t)
        cam(V(2.5, -14, 1.4), p if p.z < 400 else V(0, 260, 400), 24)
    else:
        cam(QBP + V(5.2, -0.6, 1.5), QBP + V(0, 0, 1.3), 26)


def later(t):
    reset(t)
    bk = B["bonk"]
    if t < bk:
        arms_up(QB, QBP, 0, "hyped", t=t)
        WD.settle()
        a = bk - t
        if a < 0.5:
            hd = head_of(QB)
            b, tr, ftr = BALLS[0]
            b.data.materials[0] = FIREB
            p = hd + V(0, -60 * a, 3 * a)
            b.location = p
            place_trail(ftr, p, V(0, -1, 0.05), min(12.0, 60 * (0.5 - a)))
    else:
        f = clamp((t - bk) / 0.35)
        QB.set_face("flop" if f >= 1 else "shocked")
        QB.pose(0, 0, 0, armL=(lerp(150, 170, f), 20), armR=(lerp(150, 170, f), 20), elL=15, elR=15)
        r_ = QB.root; r_.rotation_mode = "XYZ"; r_.rotation_euler = (-math.radians(84) * ease(f), 0, 0); r_.location = QBP + V(0, 0.3 * f, 0)
        WD.settle()
        lo = min((ob.matrix_world @ Vector(c)).z for ob in QB.root.children_recursive if ob.type == "MESH" and ob.visible_get() for c in ob.bound_box)
        r_.location.z -= lo
        hd = head_of(QB)
        impact(t, bk, hd + V(0, -0.2, 0.1), 1.6, 0.25)
        b, tr, ftr = BALLS[0]; b.location = QBP + V(0.8, -1.6 * min(1, (t - bk) / 0.5), 0.12 + 0.8 * math.sin(min(math.pi, (t - bk) * 6)))
        if t > bk + 0.5:
            ko_stars(t, hd)
    WD.settle()
    cams(t, NT)


def main_shot(t):
    i = play(t)
    cams(t, i)


SHOTS = [
    ("s01_a1", 0.0, B["k8"], main_shot, False),
    ("s02_a2", B["k8"], B["k15"], main_shot, False),
    ("s03_b", B["k15"], B["k24"], main_shot, False),
    ("s04_c", B["k24"], B["k27"], main_shot, False),
    ("s05_boom", B["k27"], B["k28"], main_shot, False),
    ("s06_d", B["k28"], B["k44"], main_shot, False),
    ("s07_e", B["k44"], B["k60"], main_shot, False),
    ("s08_orbit", B["k60"], B["later"], main_shot, False),
    ("s09_later", B["later"], DUR, later, False),
]
if os.environ.get("CAMOVR"):
    _c = [float(v) for v in os.environ["CAMOVR"].split(",")]
    SHOTS = [(n, a_, b_, (lambda f: (lambda t: (f(t), cam(V(*_c[:3]), V(*_c[3:6]), _c[6]))))(fn), st) for n, a_, b_, fn, st in SHOTS]
if __name__ == "__main__":
    run(SHOTS, DUR)
