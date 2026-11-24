"""Ep27: What if every touchdown shrank the stadium 10%?  Diorama style, blocky cast. Made-up teams, no logos.  python3 scene.py chunk|multi|times|plan ..."""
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
WD.CAM.data.clip_end = 3000
WD.ball.hide_render = True
for _c in WD.ball.children_recursive:
    _c.hide_render = True
WD.ball.location = (0, -3000, -500)
_R = _rnd.Random(27)
GRN, GLD, WHT_, RED_ = (0.33, 0.13, 0.52), (0.98, 0.74, 0.12), (0.97, 0.97, 0.97), (0.8, 0.08, 0.1)
ORG, BLK = (0.95, 0.45, 0.08), (0.07, 0.07, 0.08)
_before = set(bpy.data.objects)
build_field(endzone=(0.16, 0.05, 0.27), crowd_cols=[GRN, ORG, WHT_, GRN, ORG, (0.2, 0.2, 0.22)])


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



# ================================================================ the shrinking stadium
STAD = empty("stadium_root"); STAD.location = (0, 0, 0)
UPPER_X = HW + 8.0
ub = STR.Batch("upperdeck")
for r in range(6):                                             # upper deck bleachers on the +x sideline
    x = UPPER_X + r * 1.4; z = 8.0 + r * 0.8
    ub.box((1.4, 2 * (GL + EZ), 0.35), (x, 0, z), M("udeck", (0.55, 0.56, 0.6)))
    yy = -(GL + EZ) + 0.6
    while yy < GL + EZ - 0.6:
        if _R.random() < 0.55:
            col = [GRN, ORG, WHT_, (0.2, 0.2, 0.22)][_R.randrange(4)]
            ub.box((0.45, 0.4, 0.55), (x + _R.uniform(-0.2, 0.2), yy, z + 0.45), M(f"ufan{col}", col))
            ub.box((0.3, 0.3, 0.3), (x + _R.uniform(-0.2, 0.2), yy, z + 0.85), M("ufanhead", (0.85, 0.66, 0.5)))
        yy += 0.9
ub.box((0.6, 2 * (GL + EZ), 2.2), (UPPER_X + 8.6, 0, 13.2), M("udeckwall", (0.3, 0.31, 0.35)))
UDECK = ub.done(); UDECK.parent = STAD
cb_ = STR.Batch("udeckcols")
for k in range(9):
    cb_.box((0.7, 0.7, 8.0), (UPPER_X + 7.0, -(GL + EZ) + k * (GL + EZ) / 4, 4.0), M("ucol", (0.45, 0.46, 0.5)))
UCOLS = cb_.done(); UCOLS.parent = STAD
for o in list(bpy.data.objects):                               # everything the field build made goes under the root
    if o is not STAD and o.parent is None and o.type in ("MESH", "FONT") and (o.name.startswith("field_static") or o is CROWD):
        o.parent = STAD
SANDWICH_Z = -6.2

# parking lot + cars (never shrink)
pk = STR.Batch("parking")
pk.box((1800, 1800, 0.1), (0, 0, -0.08), M("asphalt", (0.17, 0.17, 0.19)))
for sgn in (-1, 1):
    for row in range(4):
        x0 = sgn * (62 + row * 22)
        for k in range(-40, 41):
            pk.box((5.2, 0.14, 0.02), (x0, k * 3.0, -0.02), WHT)
CARC = [(0.8, 0.1, 0.12), (0.15, 0.3, 0.7), (0.9, 0.9, 0.92), (0.15, 0.15, 0.17), (0.95, 0.7, 0.1), (0.3, 0.55, 0.3)]
CARS = []
for sgn in (-1, 1):
    for row in range(4):
        x0 = sgn * (62 + row * 22)
        for k in range(-40, 41):
            if _R.random() < 0.45:
                c = M(f"car{_R.randrange(6)}", CARC[_R.randrange(6)])
                pk.box((4.2, 1.8, 0.9), (x0 + sgn * 0.2, k * 3.0 + 1.5, 0.6), c)
                pk.box((2.2, 1.6, 0.7), (x0 - sgn * 0.3, k * 3.0 + 1.5, 1.35), M("glass", (0.25, 0.32, 0.4)))
pk.done()
REF_CAR = V(HW + 35.0, 4.0)

# props
SKINS_F = (0.93, 0.77, 0.64)
FBALL = ico("football", 0.12, (0, -3000, -500), M("pigskin", (0.5, 0.26, 0.12)), None, 1); FBALL.scale = (0.85, 1.4, 0.85)
KAZOO = STR.Batch("kazoo"); KAZOO.cyl(0.03, 0.16, (0, 0, 0), M("kazoom", (0.95, 0.15, 0.6)), seg=6, rot=(math.pi / 2, 0, 0)); KAZOO = KAZOO.done()
HELM = cube((0.32, 0.36, 0.3), (0, -3000, -500), GREENM)
POWM = STR.glow("pow", (1.0, 0.95, 0.4), 5.0, alpha=0.9)
POW = ico("powburst", 0.3, (0, -3000, -500), POWM, None, 1)
SMOKEM = STR.glow("smoke", (0.6, 0.58, 0.55), 0.6, alpha=0.7)
SMOKE = [ico(f"smoke{k}", 0.4, (0, -3000, -500), SMOKEM, None, 1) for k in range(14)]
for o in SMOKE + [POW]:
    o.visible_shadow = False
CONF = []
CCOLS = [M("cf1", GLD), M("cf2", GRN), M("cf3", WHT_), M("cf4", ORG)]
for k in range(50):
    o = cube((0.12, 0.12, 0.02), (0, -3000, -500), CCOLS[k % 4]); o.visible_shadow = False
    o["seed"] = (_R.uniform(-4, 4), _R.uniform(-4, 4), _R.uniform(0, 3), _R.uniform(0, 6.28))
    CONF.append(o)
FINGER = cube((0.022, 0.022, 0.12), (0, -3000, -500), M("fingerskin", SKINS_F))
NOTES = [cube((0.08, 0.02, 0.14), (0, -3000, -500), INK) for k in range(4)]
STARS = []

# ================================================================ cast
FACES = ("determined", "shocked", "hyped", "smug", "sad", "scared", "stern", "flop")
SKINS = [(0.45, 0.3, 0.2), (0.93, 0.77, 0.64), (0.6, 0.42, 0.3), (0.36, 0.24, 0.16), (0.9, 0.73, 0.6), (0.75, 0.55, 0.4)]


def BG(name, h, kit, look, faces=FACES):
    g = Goof(name, h, kit, look, faces=faces)
    if WORLD_CFG.get("style") == "diorama":
        blockify(g, kit, look)
    return g


HOME = dict(football=True, helmet=GRN, jersey=GRN, trim=WHT_, shorts=WHT_, socks=GRN, shoes=WHT_, sleeves=True)
AWAY = dict(football=True, helmet=BLK, jersey=ORG, trim=BLK, shorts=BLK, socks=ORG, shoes=BLK, sleeves=True)
QB = BG("qb", 1.88, HOME, dict(skin=SKINS[1], build=1.05), ("smug", "hyped", "shocked", "determined"))
RB = BG("rb", 1.8, HOME, dict(skin=SKINS[3], build=1.15), ("hyped", "determined", "flop", "smug"))
WR = BG("wr", 1.86, HOME, dict(skin=SKINS[0], build=0.95), ("hyped", "smug", "shocked"))
PUNT = BG("punt", 1.82, HOME, dict(skin=SKINS[4], build=0.95), ("sad", "stern", "smug"))
OL = [BG(f"ol{i}", 1.95, HOME, dict(skin=SKINS[(i + 2) % 6], build=1.6), ("shocked", "scared", "sad")) for i in range(5)]
DEF = [BG(f"def{i}", 1.9, AWAY, dict(skin=SKINS[(i + 1) % 6], build=1.35), ("determined", "shocked", "sad")) for i in range(5)]
REF = BG("ref", 1.8, dict(jersey=(0.95, 0.95, 0.95), sleeves=True, trim=BLK, pants=BLK, shoes=BLK, cap=BLK),
         dict(skin=SKINS[5], hair=(0.3, 0.3, 0.3), hair_style="short", build=1.15), ("stern", "hyped"))
KAZ = BG("kaz", 1.75, dict(jersey=GLD, sleeves=True, trim=(0.95, 0.15, 0.6), pants=GLD, shoes=WHT_),
         dict(skin=SKINS[2], hair=(0.1, 0.08, 0.06), hair_style="short", build=1.0), ("hyped", "smug"))
WD.settle()
SOLO = [QB, RB, WR, PUNT, REF, KAZ]
PEOPLE = SOLO + OL + DEF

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
    WD.settle()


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



# ================================================================ stadium scale
STEPS = [("td1", 1), ("s02", 2), ("s73", 3), ("s03", 8), ("s39", 9), ("s04", 21), ("s10", 22), ("falling", 23), ("s05", 43), ("s1", 44)]
RING = 0.0006


def tds(t):
    n = 0
    for k, v in STEPS:
        if t >= B[k]:
            n = v
    return n


def scale_at(t):
    """0.9^touchdowns, each shrink is a quick ease with a little wobble"""
    prev, n = 0, 0
    for k, v in STEPS:
        if t >= B[k]:
            prev, n, tk = n, v, B[k]
    if n == 0:
        return 1.0
    a = t - tk
    s0, s1 = 0.9 ** prev, 0.9 ** n
    if k_is_cut(tk):
        return s1
    if a < 0.3:
        u = ease(a / 0.3); return lerp(s0, s1, u) * (1 - 0.04 * math.sin(u * math.pi))
    return s1 * (1 + 0.025 * math.exp(-(a - 0.3) * 6) * math.sin((a - 0.3) * 30))


def k_is_cut(tk):
    return any(abs(tk - B[c]) < 1e-6 for c in ("s02", "s03", "s04", "s05"))


def set_stad(s, at=(0, 0, 0)):
    STAD.location = at; STAD.scale = (s, s, s)


def fp(x, y, s):
    """field coords -> world, for a stadium at scale s centred on the origin"""
    return V(x * s, y * s)


def reset(t):
    for p in PEOPLE:
        if not p.root.visible_get():
            continue
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    park(FINGER, FBALL, KAZOO, HELM, POW, *SMOKE, *CONF, *NOTES)
    STAD.rotation_euler = (0, 0, 0); CROWD.scale = (1, 1, 1)
    UDECK.location = (0, 0, 0); UCOLS.scale = (1, 1, 1)
    WD.CAM.data.clip_start = 0.1
    if t >= B["folds"]:
        a = t - B["folds"]
        UDECK.location.z = SANDWICH_Z * min(1.0, (a / 0.35) ** 2) + (0.25 * math.exp(-a * 8) * abs(math.sin(a * 30)) if a > 0.35 else 0)
        UCOLS.scale = (1, 1, max(0.02, 1 - a / 0.3))
    set_stad(scale_at(t))


# ================================================================ shots
def s01_hook(t):
    reset(t)
    s = scale_at(t)
    run0, run1 = B["td1"] - 2.2, B["td1"]
    u = clamp((t - run0) / (run1 - run0))
    rbp = fp(-4, lerp(GL - 30, GL + 4, u), s)
    for i, d in enumerate(DEF):                                        # defense chasing, too slow
        dp = fp(-10 + i * 4.5, lerp(GL - 34, GL - 2, u) - 3 - (i % 2) * 2, s)
        walk(d, dp, 0, t + i, "determined" if t < B["td1"] else "sad", run=t < B["td1"] + 0.3)
    if t < run1:
        walk(RB, rbp, 0, t, "determined", run=True); WD.settle()
        hold(FBALL, RB)
    else:                                                              # touchdown. the stadium shrinks. nobody notices.
        arms_up(RB, rbp, 180, "hyped", t=t)
        FBALL.location = rbp + V(0.6, 0.4, 0.15)
        walk(WR, fp(4, GL + 2, s) + V(0, 0, 0), 250, t, "hyped")
        if t >= B["notices"]:
            stand(WR, rbp + V(1.0, 0.0), 270, "hyped", armR=(150, 20), armL=(150, 20))
    WD.settle()
    if t < B["drive"]:                                                 # drone dive over the full stadium
        k = ease(clamp(t / B["drive"]))
        cam(vlerp(V(-110, -150, 95), V(-28, GL - 34, 9), k), vlerp(V(0, 0, 0), V(0, GL - 6, 1), k), lerp(20, 24, k))
    elif t < run1 + 0.2:
        cam(rbp + V(-6.5, -3.5, 1.8), rbp + V(0, 2.0, 0.9), 24)
    else:                                                              # wide so you can see the stands jump inward
        cam(V(-22 * s, (GL - 16) * s, 5.5), V(0, GL * s + 2, 1.2), 22)


def s02_deck(t):
    reset(t)
    s = scale_at(t)
    if t < B["upper"]:                                                  # three in. seventy-three percent.
        ez = fp(0, GL + 4, s)
        for i, g in enumerate((QB, RB, WR)):
            arms_up(g, ez + V(-1.5 + 1.5 * i, 0), 180, "hyped", t=t + i)
        for i, d in enumerate(DEF):
            stand(d, fp(-8 + i * 4, GL - 8, s), 0, "sad", armL=(5, 8), armR=(5, 8))
        WD.settle()
        cam(V(-30 * s - 6, (GL - 20) * s, 14), V(0, GL * s - 6, 0), 22)
        return
    for i, d in enumerate(DEF):
        stand(d, fp(HW - 6, -8 + 4 * i, s), 90, "shocked" if t >= B["folds"] else "determined", armL=(5, 8), armR=(5, 8))
    WD.settle()
    sh = 0.35 if B["folds"] + 0.3 <= t < B["folds"] + 0.9 or t >= B["hfs1"] else 0.0
    if t >= B["folds"] + 0.3:
        puffs(t, B["folds"] + 0.3, V((HW + 10) * s, -10 * s, 2.0 * s), n=14, spread=6 * s, life=1.8, size=4 * s)
    if t < B["sandwich"] - 0.6:                                         # the upper deck folds down onto the lower deck
        cam(V((HW - 3) * s, -20 * s, 2.0), V((HW + 10) * s, 0, 4.8 * s), 20, amp=sh, t=t)
    else:                                                               # fan sandwich
        cam(V((HW + 3.5) * s, -14 * s, 2.4 * s + 0.6), V((HW + 10) * s, -4 * s, 1.6 * s), 22, amp=sh * 0.4, t=t)


def s03_half(t):
    reset(t)
    s = scale_at(t)
    team = [QB, RB, WR] + OL
    for i, g in enumerate(team):                                       # 22 grown men on a 40 yard field
        stand(g, fp(-14 + (i % 4) * 9, -6 + (i // 4) * 10, s), 90 if i % 2 else 270, "shocked" if i >= 3 else "smug", armL=(5, 8), armR=(5, 8))
    for i, d in enumerate(DEF):
        stand(d, fp(12 + (i % 2) * 6, -20 + i * 9, s), 270, "shocked", armL=(5, 8), armR=(5, 8))
    pq = B["quits"]
    if t < pq:
        stand(PUNT, fp(-6, -GL + 6, s), 0, "stern", armL=(5, 8), armR=(5, 8))
    else:                                                               # the punter quits: helmet down, walks out over the stands
        a = t - pq
        pp = fp(-6, -GL + 6, s) + V(-1.9 * a, -0.6 * a)
        walk(PUNT, pp, 250, t, "sad")
        HELM.location = fp(-6, -GL + 6, s) + V(0.3, 0.4, 0.16)
        WD.settle()
        if a > 0.0:
            PUNT.root.location.z = max(0.0, min(2.1 * s, ((pp.x - (-HW - 4) * s) * -1.0) * 0.5)) if pp.x < (-HW - 4) * s else 0.0
    if t >= B["show"]:
        k = KAZ; mid = fp(0, 0, s) + V(0, 2.5 * s - 3.0)
        bob = 0.06 * abs(math.sin(t * 9))
        stand(k, mid, 180, "hyped", armR=(95, 25), elR=120, armL=(30, 40), elL=30)
        k.root.location.z = bob; WD.settle()
        KAZOO.location = head_of(k) + V(0, -0.25, -0.12); KAZOO.rotation_euler = (0, 0, 0)
        for j, o in enumerate(NOTES):
            a = (t * 1.3 + j * 0.25) % 1.0
            o.location = head_of(k) + V(0.3 + 0.4 * a, -0.2, 0.2 + 1.0 * a); o.rotation_euler = (0, 0.3 * math.sin(t * 6 + j), 0)
    WD.settle()
    if t >= B["tiny"]:                                                  # BRO, IT'S TINY: the reveal from the sky
        u = ease(clamp((t - B["tiny"]) / 1.2))
        cam(vlerp(V(-40, -70, 30), V(-170, -260, 190), u), V(0, 0, 0), 22, amp=0.3 * (1 - u), t=t)
    elif t >= B["show"]:
        hd = head_of(KAZ)
        cam(hd + V(1.4, -3.6, -0.3), hd + V(0, 0, -0.4), 26)
    elif t >= pq:
        pp = PUNT.root.location
        cam(V(pp.x - 2.6, pp.y - 4.6, 1.8), V(pp.x, pp.y, 1.0), 26)
    elif t >= B["forty"]:                                               # low down the length of the 40 yard field
        cam(fp(0, -GL - EZ - 6, s) + V(-2, 0, 1.6), fp(0, GL, s) + V(0, 0, 1.0), 20)
    else:
        cam(V(-36, -48, 26), V(0, 0, 0), 22)


GP_Y = GL + EZ                                                          # the goalpost line


def s04_q4(t):
    reset(t)
    s = scale_at(t)
    for i, g in enumerate(OL):                                         # wedged around the goalposts
        p = fp(0, GP_Y, s) + V(-2.2 + 1.1 * i, -0.4 + 0.5 * (i % 2))
        if i in (1, 3):
            lie(g, p.x, p.y, 0 if i == 1 else 180, "scared", arms=(150, 20))
        else:
            sit_at(g, p + V(0, 0, 0.55), 180, "sad", lean=12, armL=(10, 20), armR=(10, 20))
    for i, d in enumerate(DEF):
        stand(d, fp(-HW + 4, -20 + 10 * i, s) + V(-2.5, 0), 90, "shocked", armL=(5, 8), armR=(5, 8))
    rp = REF_CAR
    if t < B["ref"] + 1.2:
        stand(REF, rp, 270, "stern", armR=(95, 0), elR=0, armL=(5, 8))
    else:
        arms_up(REF, rp, 270, "hyped", t=t)
    f0 = B["falling"]
    bp = fp(0, GL, s) + V(0.0, -2.4)
    a = clamp((t - f0 + 0.15) / 0.45)
    RB.set_face("determined" if a < 1 else "flop")
    RB.pose(bp.x, bp.y, 0, armL=(170 * a, 10), armR=(170 * a, 10), elL=10, elR=10)
    r_ = RB.root; r_.rotation_mode = "XYZ"; r_.rotation_euler = (-math.radians(88) * a * a, 0, 0)
    WD.settle()
    hold(FBALL, RB)
    stand(QB, bp + V(1.8, -1.2), 0, "smug", armL=(5, 8), armR=(5, 8))
    WD.settle()
    sh = 0.25 if t >= B["wtf"] else 0.0
    if t < B["wedged"]:                                                # giants on a field the size of a living room
        cam(V(-6.0, -8.0, 4.2), V(0, 0.5, 0.6), 24)
    elif t < B["ref"]:
        cam(fp(0, GP_Y, s) + V(-1.5, -5.2, 1.7), fp(0, GP_Y, s) + V(0, 0, 0.7), 24)
    elif t < f0 - 1.0:                                                  # the ref, out in the parking lot
        cam(rp + V(-3.5, -5.5, 1.5), rp + V(-0.6, 0, 1.1), 24)
    elif t < B["wtf"]:
        cam(bp + V(-2.2, -3.6, 1.7), bp + V(0, 1.5, 0.3), 24)
    else:
        cam(V(-9, -12, 8), V(0, 0, 0.5), 22, amp=sh, t=t)


RING_T0, RING_T1 = "finger", "ring"


def s05_ring(t):
    reset(t)
    s = scale_at(t)
    q = V(-0.9, 0.0)
    if t >= B["hfs2"]:                                                  # an empty parking lot where a stadium used to be
        set_stad(1e-5, (0, -3000, -500))
        stand(QB, V(0, 0), 200, "smug", armL=(5, 8), armR=(5, 8))
        for i, g in enumerate((RB, WR, REF, KAZ, PUNT)):
            a = i * 1.26
            stand(g, V(6 * math.cos(a) + 3, 7 * math.sin(a), 0), 90 + i * 60, "shocked" if g is not KAZ else "hyped", armL=(5, 8), armR=(5, 8))
        WD.settle()
        u = ease(clamp((t - B["hfs2"]) / 1.6))
        cam(vlerp(V(-4.5, -7, 2.4), V(-11, -17, 7.5), u), V(0, 0, 0.6), 22)
        return
    f0, f1 = B[RING_T0], B[RING_T1]
    if t < f0:                                                         # one percent: a stadium you could carry
        QB.set_face("smug")
        QB.pose(q.x, q.y, 90, crouch=0.6, lean=30, armL=(40, 10), armR=(40, 10), elL=30, elR=30, head=25)
        floor_snap(QB)
        set_stad(s, (0.6, 0, 0))
        WD.settle()
        cam(V(1.6, -3.4, 1.0), V(0.4, 0, 0.35), 26)
        return
    up = ease(clamp((t - f0) / 0.6))
    QB.set_face("smug")
    pocket = t >= B["pocket"]
    if not pocket:
        QB.pose(q.x, q.y, 90, armR=(lerp(40, 85, up), lerp(10, 45, up)), elR=lerp(30, 20, up), armL=(5, 8), head=-5 * up)
    else:
        pa = ease(clamp((t - B["pocket"]) / 0.7))
        QB.pose(q.x, q.y, 90, armR=(lerp(85, 0, pa), lerp(45, 14, pa)), elR=lerp(20, 25, pa), armL=(5, 8), head=0)
    WD.settle()
    hand = QB.limbs["R"]["hand"].matrix_world.translation
    hip = QB.hips.matrix_world.translation + V(0.1, -0.24, -0.1)
    k = clamp((t - f0) / (f1 - f0))
    sc = math.exp(lerp(math.log(0.9 ** 44), math.log(RING), ease(k)))
    ground = V(0.6, 0, 0)
    pos = ground.lerp(hand + V(0, 0, 0.1), ease(k))
    if pocket:
        pa = clamp((t - B["pocket"]) / 0.7)
        pos = (hand + V(0, 0, 0.1)).lerp(hip + V(0.04, -0.06, 0.05), ease(pa))
    if t >= f0 + 0.6 and not (pocket and clamp((t - B["pocket"]) / 0.7) > 0.3):
        FINGER.location = hand + V(0, 0, 0.09); FINGER.rotation_euler = (0, 0, 0)
    set_stad(sc, pos)
    if pocket:
        STAD.rotation_euler = (0.7 * ease(clamp((t - B["pocket"]) / 0.7)), 0, 0)
    WD.CAM.data.clip_start = 0.01
    if t < f1 + 0.2:
        cam(V(1.8, -3.0, 1.6), V(0.0, 0, 1.1), 24)
    elif not pocket:                                                    # a stadium ring
        cam(hand + V(0.2, -0.36, 0.34), hand + V(0, 0, 0.1), 40)
    elif t < B["sixty"]:
        cam(V(1.6, -3.2, 1.5), V(-0.8, 0, 1.0), 26)
    else:                                                               # sixty thousand fans, still cheering, in his pocket
        u = ease(clamp((t - B["sixty"]) / 2.5))
        cam(hip + V(lerp(0.4, 0.25, u), lerp(-0.7, -0.5, u), 0.4), hip + V(0.04, -0.06, 0.05), 40)


SHOTS = [
    ("s01_hook", 0.0, B["s02"], s01_hook, False),
    ("s02_deck", B["s02"], B["s03"], s02_deck, False),
    ("s03_half", B["s03"], B["s04"], s03_half, False),
    ("s04_q4", B["s04"], B["s05"], s04_q4, False),
    ("s05_ring", B["s05"], DUR, s05_ring, False),
]


def _group(name, roots):
    col = bpy.data.collections.new(name); SC.collection.children.link(col)
    for r in roots:
        for o in [r] + list(r.children_recursive):
            for c in list(o.users_collection):
                c.objects.unlink(o)
            col.objects.link(o)
    return name


GROUPS = {"g_ol": _group("g_ol", [g.root for g in OL]), "g_def": _group("g_def", [g.root for g in DEF])}
NEED = {"s01_hook": ("g_def",), "s02_deck": ("g_def",), "s03_half": ("g_ol", "g_def"), "s04_q4": ("g_ol", "g_def"), "s05_ring": ()}
_cur = [None]


def _use(shot):
    if _cur[0] == shot:
        return
    _cur[0] = shot
    for gname in GROUPS:
        bpy.context.view_layer.layer_collection.children[gname].exclude = gname not in NEED[shot]
    bpy.context.view_layer.update()


def _wrap(name, fn):
    def f(t):
        _use(name); return fn(t)
    return f


SHOTS = [(n, a_, b_, _wrap(n, fn), st) for n, a_, b_, fn, st in SHOTS]
if os.environ.get("CAMOVR"):
    _c = [float(v) for v in os.environ["CAMOVR"].split(",")]
    SHOTS = [(n, a_, b_, (lambda f: (lambda t: (f(t), cam(V(*_c[:3]), V(*_c[3:6]), _c[6]))))(fn), st) for n, a_, b_, fn, st in SHOTS]
if __name__ == "__main__":
    run(SHOTS, DUR)
