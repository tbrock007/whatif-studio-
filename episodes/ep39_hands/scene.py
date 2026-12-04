"""Ep39: What if your QB's hands were two tiny QBs?  Made-up players, no logos.  python3 scene.py chunk|multi|times|plan ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="field", style=os.environ.get("STYLE_EP", "diorama"))
from goof import *
from field import *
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
_R = _rnd.Random(39)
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

SEC_Y = 7.0                                                              # section 112: no mini fans here, our real fans sit in it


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
                if random.random() < density and not (sgn > 0 and abs(y) < SEC_Y and r < 7):
                    fan(x + random.uniform(-0.1, 0.1), y + random.uniform(-0.1, 0.1), 0.5 + r * 0.5)
                y += 0.8
    for sgn in (-1, 1):
        for r in range(rows):
            y = sgn * (GL + EZ + 7 + r * 0.9)
            x = -HW - 12
            while x < HW + 12:
                if random.random() < density:
                    fan(x + random.uniform(-0.1, 0.1), y, 0.5 + r * 0.5)
                x += 0.8
    return merge_instances("crowd", items)


import random
CROWD = crowd_with_hole(rows=int(os.environ.get("CROWD_ROWS", "10")), density=float(os.environ.get("CROWD_DEN", "0.5")))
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
RED_, WHT_, GRN_, BLK_ = (0.8, 0.08, 0.1), (0.97, 0.97, 0.97), (0.1, 0.45, 0.25), (0.08, 0.08, 0.09)



def BG(name, h, kit, look, faces=FACES):
    g = Goof(name, h, kit, look, faces=faces)
    blockify(g, kit, look)
    return g


TF = ("determined", "shocked", "hyped", "smug", "sad", "scared", "stern", "flop", "bored", "stare")
HOMEK = dict(football=True, helmet=RED_, jersey=RED_, trim=WHT_, shorts=WHT_, socks=RED_, shoes=WHT_, sleeves=True)
AWAYK = dict(football=True, helmet=GRN_, jersey=GRN_, trim=WHT_, shorts=WHT_, socks=GRN_, shoes=BLK_, sleeves=True)
# Derek: helmet off so his face reads (a headband instead); the presser copy wears a polo
DEREK = BG("derek", 1.95, dict(jersey=RED_, trim=WHT_, number=7, shorts=WHT_, socks=RED_, shoes=WHT_, sleeves=True),
           dict(skin=SKINS[1], build=1.15, hair=(0.3, 0.18, 0.08), hair_style="short", visor=None), TF)
DEREKP = BG("derekp", 1.95, dict(jersey=(0.15, 0.15, 0.18), trim=RED_, pants=(0.25, 0.25, 0.3), shoes=BLK_, sleeves=False),
            dict(skin=SKINS[1], build=1.15, hair=(0.3, 0.18, 0.08), hair_style="short"), TF)
TINYK = dict(jersey=RED_, trim=WHT_, number=1, shorts=WHT_, socks=RED_, shoes=WHT_, sleeves=True)
LEFTY = BG("lefty", 0.5, TINYK, dict(skin=SKINS[1], build=1.0, hair=(0.95, 0.82, 0.35), hair_style="flat"), TF)
RIGHTY = BG("righty", 0.5, TINYK, dict(skin=SKINS[1], build=1.0, hair=(0.08, 0.06, 0.05), hair_style="buzz"), TF)
for g in (DEREK, DEREKP):          # no hands: the tiny guys stand where they would be
    for sd in ("L", "R"):
        for ch in g.limbs[sd]["hand"].children_recursive:
            ch.hide_render = True
OL = [BG(f"ol{i}", 2.0, dict(HOMEK, number=60 + i), dict(skin=SKINS[(i * 2 + 2) % 6], build=1.6), ("determined", "stern", "shocked")) for i in range(3)]
DL = [BG(f"dl{i}", 2.0, dict(AWAYK, number=90 + i), dict(skin=SKINS[(i * 3 + 1) % 6], build=1.6), ("stern", "smug", "determined", "hyped")) for i in range(3)]
WR = [BG(f"wr{i}", 1.85, dict(HOMEK, number=[11, 84][i]), dict(skin=SKINS[[0, 3][i]], build=1.0), ("determined", "shocked", "stare")) for i in range(2)]
RB = BG("rb", 1.8, dict(HOMEK, number=22), dict(skin=SKINS[2], build=1.15), ("determined", "shocked", "stare"))
REPS = [BG(f"rep{i}", 1.75, dict(jersey=c, trim=WHT_, pants=(0.25, 0.27, 0.32), shoes=BLK_, sleeves=False),
           dict(skin=SKINS[i % 6], build=1.05, hair=(0.1 + 0.12 * (i % 3), 0.08, 0.05), hair_style=["short", "ponytail", "buzz"][i % 3]), ("shocked", "hyped", "stare", "smug"))
        for i, c in enumerate([(0.3, 0.32, 0.4), (0.5, 0.3, 0.28), (0.25, 0.4, 0.35)])]
WD.settle()
PEOPLE = [DEREK, DEREKP, LEFTY, RIGHTY, RB] + OL + DL + WR + REPS

# ================================================================ props
BALL = make_football(); BALL.location = (0, -3000, -500)
HALVES = []
for k in range(2):
    h = make_football(); h.scale = (1.0, 0.5, 1.0); h.location = (0, -3000, -500); HALVES.append(h)
FLUFF = [ico(f"fluff{k}", 0.05, (0, -3000, -500), M("fluff", (0.97, 0.97, 0.95)), None, 1) for k in range(10)]
STAMPS = []
# press set far off the field: backdrop, table, mics
PX, PY = 300.0, 0.0
PB = STR.Batch("press")
PB.box((60, 60, 0.2), (PX, PY, -0.1), M("pfloor", (0.2, 0.2, 0.24)))
PB.box((12, 0.3, 6), (PX, PY + 2.6, 3), M("backdrop", (0.12, 0.14, 0.22)))
for i in range(-5, 6):
    for j in range(5):
        PB.box((0.7, 0.05, 0.36), (PX + i * 1.1, PY + 2.43, 0.6 + j * 1.1), M("tile", [(0.45, 0.12, 0.14), (0.55, 0.57, 0.62)][(i + j) % 2]))
PB.box((4.2, 1.1, 0.08), (PX, PY + 0.2, 0.82), M("tablecloth", (0.1, 0.12, 0.25)))
PB.box((4.2, 0.05, 0.8), (PX, PY - 0.34, 0.42), M("tablecloth", (0.1, 0.12, 0.25)))
PB.box((1.8, 0.06, 0.42), (PX, PY - 0.38, 0.5), M("redskirt", (0.75, 0.08, 0.1)))
for x, hgt in ((0.0, 0.42), (-0.55, 0.22), (0.55, 0.22)):
    PB.cyl(0.012, hgt, (PX + x, PY + 0.05, 0.86 + hgt / 2), M("mic", (0.12, 0.12, 0.14)), seg=8)
    PB.ico(0.045 if hgt > 0.3 else 0.028, (PX + x, PY + 0.0, 0.86 + hgt), M("micball", (0.2, 0.2, 0.22)))
PB.box((0.5, 0.5, 0.55), (PX, PY + 1.0, 0.27), M("chair", (0.12, 0.12, 0.14)))
PB.box((0.5, 0.1, 0.8), (PX, PY + 1.25, 0.95), M("chair", (0.12, 0.12, 0.14)))
PRESS = PB.done()
for x, y, e in ((PX - 3, PY - 4, 900), (PX + 3, PY - 4, 900)):
    bpy.ops.object.light_add(type="AREA", location=(x, y, 4)); L_ = bpy.context.object; L_.data.energy = e; L_.data.size = 3
    L_.rotation_euler = (math.radians(60), 0, math.radians(-30 if x < PX else 30)); L_.data.use_shadow = False
PROPS = [BALL, *HALVES, *FLUFF, POW, *SMOKE, *STARS]
BASESC = {o.name: tuple(o.scale) for o in PROPS}


def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    park(*PROPS)
    for o in PROPS:
        o.scale = BASESC[o.name]; o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0)


def fwd(face):
    return V(math.sin(math.radians(face)), math.cos(math.radians(face)), 0)


def hand(g, side="R"):
    WD.settle()
    return g.limbs[side]["hand"].matrix_world.translation.copy()


def tinies(g, t, faceL=None, faceR=None, exL="smug", exR="smug", poseL=None, poseR=None):
    """the two tiny QBs stand on the ends of the big guy's forearms, upright, always"""
    WD.settle()
    f = -math.degrees(g.root.matrix_world.to_euler().z)
    for tg, sd, fc, ex, ps in ((LEFTY, "L", faceL, exL, poseL), (RIGHTY, "R", faceR, exR, poseR)):
        p = hand(g, sd)
        tg.set_face(ex)
        kw = dict(ps or {})
        tg.pose(p.x, p.y, f if fc is None else fc, z=p.z - 0.01, **kw)
    WD.settle()


def head_pos(g):
    WD.settle()
    return g.head.matrix_world.translation.copy() if hasattr(g, "head") else head_of(g)


def ball_in(g, off=(0, 0.06, 0.12)):
    """tiny guy hugging the ball against his chest"""
    WD.settle()
    BALL.matrix_world = g.torso.matrix_world @ Matrix.Translation(V(*off) * g.s / 0.28) @ Euler((0, math.pi / 2, 0)).to_matrix().to_4x4()
    BALL.scale = (0.55, 0.55, 0.55)


def stamp(*a):
    pass


L0 = -6.0                    # line of scrimmage (y), offense going +y
QBP = V(0, L0 - 4.2)


def huddle_line(t, snap, rush=False, ex_d="stern"):
    a = t - snap
    for i, g in enumerate(OL):
        x = (i - 1) * 1.3
        if a < 0:
            g.set_face("determined"); g.pose(x, L0 - 0.7, 0, crouch=0.35, lean=40, armL=(60, 10), armR=(60, 10))
        else:
            stand(g, V(x, L0 - 0.7 - min(a, 0.4)), 0, "determined", armL=(70, 20), armR=(70, 20), elL=60, elR=60, lean=15)
    for i, g in enumerate(DL):
        x = (i - 1) * 1.6
        if a < 0 or not rush:
            g.set_face(ex_d); g.pose(x, L0 + 0.8, 180, crouch=0.35, lean=40, armL=(60, 10), armR=(60, 10))
    for i, g in enumerate(WR):
        x = (-1, 1)[i] * 9.0
        stand(g, V(x, L0 - 0.4 + (a * 6 if a > 0 else 0)), 0, "determined", armL=(20, 15), armR=(20, 15))


def back_fall(g, p, ang, face=0, ex="flop", arms=(150, 25), z=0.0):
    """knocked over backward (positive ang tips the head toward his back)"""
    g.set_face(ex)
    g.pose(0, 0, 0, armL=arms, armR=arms, elL=15, elR=15, legL=-10 + 0.3 * ang, legR=10 + 0.3 * ang)
    g._z = 1.0
    r_ = g.root; r_.rotation_mode = "XYZ"; r_.rotation_euler = (math.radians(ang), 0, -math.radians(face))
    r_.location = (p.x, p.y, 0.0)
    WD.settle()
    lo = min((ob.matrix_world @ Vector(c)).z for ob in g.root.children_recursive if ob.type == "MESH" and ob.visible_get() for c in ob.bound_box)
    r_.location.z += -lo + z
    WD.settle()


# ================================================================ shots
def derek_ready(t, p=QBP, ex="determined", **kw):
    a = dict(armL=(55, 18), armR=(55, 18), elL=50, elR=50); a.update(kw)
    stand(DEREK, p, 0, ex, **a)


def s01_hook(t):
    """push in on Derek in the pocket, then down to his hands: two tiny QBs looking right back at us"""
    reset(t)
    huddle_line(t, 999)
    derek_ready(t, ex="stare", armL=(48, 26), armR=(48, 26), elL=70, elR=70)
    tinies(DEREK, t, faceL=200, faceR=160, exL="hyped", exR="smug",
           poseL=dict(armR=(0, 150 + 10 * math.sin(t * 9)), elR=15), poseR=dict(armL=(-20, 40), armR=(-20, 40), elL=110, elR=110))
    hl, hr = hand(DEREK, "L"), hand(DEREK, "R")
    mid = (hl + hr) / 2
    hd = head_pos(DEREK)
    u = ease(clamp((t - 0.0) / 2.2))
    tgt = hd.lerp(mid + V(0, 0, 0.25), u)
    cam(V(0.7, QBP.y + lerp(3.4, 1.7, u), lerp(1.95, 1.25, u)), tgt, lerp(30, 34, u))


def s02_intro(t):
    reset(t)
    tb = B["s02"]
    if t < B["hands"]:          # meet Derek: hero pose at midfield, money stamp
        sw = math.sin(t * 2.0)
        stand(DEREK, V(0, 0), 180, "smug", armL=(-15, 35), armR=(-15, 35), elL=100, elR=100, head=-4)
        tinies(DEREK, t, exL="smug", exR="smug", faceL=180, faceR=180,
               poseL=dict(armL=(-20, 40), armR=(-20, 40), elL=110, elR=110), poseR=dict(armL=(-20, 40), armR=(-20, 40), elL=110, elR=110))
        u = ease(clamp((t - tb) / (B["hands"] - tb)))
        cam(V(0.7 + 0.3 * u, -lerp(3.8, 2.9, u), 1.05), V(0, 0, 1.3), 28)
    else:                       # Lil Lefty, Lil Righty: each waves in close-up
        stand(DEREK, V(0, 0), 180, "stare", armL=(55, 26), armR=(55, 26), elL=60, elR=60)
        wl = t >= B["lefty"] and t < B["righty"]; wr = t >= B["righty"]
        tinies(DEREK, t, faceL=180, faceR=180, exL="hyped" if wl else "smug", exR="hyped" if wr else "smug",
               poseL=dict(armR=(0, 150 + 12 * math.sin(t * 10)), elR=15) if wl else dict(armL=(-20, 40), armR=(-20, 40), elL=110, elR=110),
               poseR=dict(armL=(0, 150 + 12 * math.sin(t * 10)), elL=15) if wr else dict(armL=(-20, 40), armR=(-20, 40), elL=110, elR=110))
        if t < B["lefty"]:
            mid = (hand(DEREK, "L") + hand(DEREK, "R")) / 2
            cam(mid + V(0.2, -2.0, 0.35), mid + V(0, 0, 0.2), 30)
        else:
            tg = LEFTY if not wr else RIGHTY
            hp = head_pos(tg)
            cam(hp + V(0.12, -0.95, 0.02), hp + V(0, 0, -0.1), 30)


def s03_snap(t):
    """both think they're QB1; the snap; Righty cocks to throw, Lefty yanks the other way to hand off"""
    reset(t)
    sn = B["snapped"]
    huddle_line(t, sn)
    a = t - sn
    stand(RB, V(-2.6, QBP.y - 0.6), 0, "determined", armL=(30, 10), armR=(30, 10))
    if t < sn:                  # both point at themselves: I'm QB1
        derek_ready(t, ex="stare", armL=(55, 26), armR=(55, 26), elL=60, elR=60)
        tinies(DEREK, t, faceL=135, faceR=225, exL="smug", exR="smug",
               poseL=dict(armR=(70, -30), elR=120, lean=-8), poseR=dict(armL=(70, -30), elL=120, lean=-8))
        if t < B["snapped"] - 1.0:
            mid = (hand(DEREK, "L") + hand(DEREK, "R")) / 2
            cam(mid + V(0.25, 1.9, 0.4), mid + V(0, 0, 0.2), 30)
        else:
            cam(V(1.8, QBP.y + 2.4, 1.6), QBP + V(0, 0, 1.2), 26)
        if t >= sn - 0.4:
            BALL.location = V(0, L0 - 0.2, 0.15); BALL.rotation_euler = (0, math.pi / 2, 0)
        return
    # after the snap: a tug of war with his own arms
    pull = clamp((t - B["throwwant"]) / 0.5); pull2 = clamp((t - B["handwant"]) / 0.5)
    shake_ = 6 * math.sin(t * 30) * (pull2 > 0)
    stand(DEREK, QBP + V(0, -0.4 * clamp(a / 0.4)), 0, "shocked" if pull2 > 0 else "determined",
          armR=(lerp(55, 150, pull), lerp(18, 30, pull) + shake_), elR=lerp(50, 20, pull),
          armL=(lerp(55, 40, pull2), lerp(18, 85, pull2) - shake_), elL=lerp(50, 5, pull2), lean=-4)
    tinies(DEREK, t, faceL=270, faceR=0, exL="stern" if pull2 > 0 else "determined", exR="determined",
           poseR=dict(armR=(150, 15), elR=30, lean=-10), poseL=dict(armL=(80, 10), armR=(80, -10), elL=20, elR=20, lean=20))
    if a < 0.5:
        BALL.location = V(0, L0 - 0.2, 0.15).lerp(hand(DEREK, "R") + V(0, 0, 0.3), ease(a / 0.5))
    else:
        ball_in(RIGHTY)
    cam(V(1.8, QBP.y + 2.0, 1.7), QBP + V(0, -0.5, 1.45), 26)


def s04_fight(t):
    reset(t)
    tb, ts, th, tk = B["s04"], B["slap"], B["headbutt"], B["sacked"]
    huddle_line(t, tb - 1.0, rush=True)
    a = t - tb
    drop = QBP + V(0, -min(2.0, 1.6 * a))
    if t < tk:
        # arms pulled together in front of his chest so the tiny guys can brawl
        slapL = 1.0 if ts <= t < ts + 0.25 else 0.0
        stand(DEREK, drop, 0, "shocked", armL=(70, -20), armR=(70, -20), elL=90, elR=90, twL=40, twR=40)
        exL = "hyped" if t >= ts else "stern"; exR = "flop" if ts <= t < th else ("hyped" if t >= th else "stern")
        pl = dict(armR=(lerp(20, 95, slapL), -60 if slapL else 30), elR=10, lean=10)
        pr = dict(armL=(40, 30), armR=(40, 30), elL=80, elR=80, lean=-25 if th <= t < th + 0.3 else (-15 if slapL else 0), head=25 if th <= t < th + 0.3 else 0)
        if t >= th:
            exL = "flop" if t < th + 0.6 else "stern"
            pl = dict(lean=-30 if t < th + 0.3 else -8, armL=(60, 30), armR=(60, 30))
            pr = dict(lean=35 if t < th + 0.25 else 10, armL=(30, 20), armR=(30, 20))
        tinies(DEREK, t, faceL=90, faceR=270, exL=exL, exR=exR, poseL=pl, poseR=pr)
        ball_in(RIGHTY) if t < ts else None
        impact(t, ts, head_pos(RIGHTY) + V(0, -0.15, 0.12), 0.22); impact(t, th, (head_pos(RIGHTY) + head_pos(LEFTY)) / 2 + V(0, -0.15, 0.12), 0.25)
        if t < ts:
            WD.settle(); d = DEREK.root.location
            cam(V(3.0, d.y + 3.0, 1.9), V(d.x, d.y, 1.3), 26)
        else:
            mid = (hand(DEREK, "L") + hand(DEREK, "R")) / 2
            cam(mid + V(0.35, 1.6, 0.3), mid + V(0, 0, 0.18), 30, 0.02 if (t - ts) % 1.8 < 0.3 else 0.0, t)
        # rushers close in
        for i, g in enumerate(DL):
            st = V((i - 1) * 1.6, L0 + 0.8); en = drop + V((i - 1) * 1.1, 1.2)
            u = clamp((t - (tb + 0.3)) / (tk - tb - 0.3))
            walk(g, st.lerp(en, u), 180 + (i - 1) * 15, t, "stern", run=True)
    else:
        # sacked: Derek flat on his back, three dudes on top, his arms up still brawling
        k = clamp((t - tk) / 0.35)
        back_fall(DEREK, drop, 88 * ease(k), 0, "flop", arms=(170, 12))
        for i, g in enumerate(DL):
            if k < 1:
                walk(g, drop + V((i - 1) * 1.0, 1.0 - k), 180 + (i - 1) * 20, t, "stern", run=True)
            else:
                stand(g, drop + V((i - 1) * 1.1, 0.9 + 0.2 * abs(i - 1)), 180 + (i - 1) * 25, "smug", armL=(-20, 40), armR=(-20, 40), elL=110, elR=110)
        sw = math.sin(t * 14)
        tinies(DEREK, t, faceL=90, faceR=270, exL="stern", exR="stern",
               poseL=dict(armR=(80 + 40 * sw, -30), elR=10, lean=10), poseR=dict(armL=(80 - 40 * sw, -30), elL=10, lean=10))
        impact(t, tk + 0.3, drop + V(0, 0, 0.6), 1.4)
        puffs(t, tk + 0.3, drop, n=10, spread=1.4, life=1.0)
        WD.settle(); d = drop
        cam(V(d.x + 2.6, d.y - 3.6, 4.2), V(d.x, d.y + 0.2, 0.4), 26)


def s05_throw(t):
    reset(t)
    tb, ta, tbth, trip = B["s05"], B["agree"], B["boththrow"], B["rip"]
    huddle_line(t, tb + 0.6)
    a = t - tb
    if t < tbth:
        # third down: they turn to each other, nod, fist bump over the ball
        derek_ready(t, ex="stare" if t < ta else "hyped", armL=(55, 26), armR=(55, 26), elL=60, elR=60)
        bump = t >= ta
        tinies(DEREK, t, faceL=90, faceR=270, exL="hyped" if bump else "stern", exR="hyped" if bump else "stern",
               poseL=dict(armR=(80, -20), elR=10) if bump else dict(head=8 * math.sin(t * 8)),
               poseR=dict(armL=(80, -20), elL=10) if bump else dict(head=8 * math.sin(t * 8 + 1)))
        ball_in(RIGHTY)
        mid = (hand(DEREK, "L") + hand(DEREK, "R")) / 2
        if t < ta:
            cam(V(2.2, QBP.y + 2.4, 1.8), QBP + V(0, 0, 1.35), 28)
        else:
            cam(mid + V(0.3, 1.7, 0.3), mid + V(0, 0, 0.15), 30)
        return
    # both throw: arms fling out to the sides, ball tears in half
    k = clamp((t - tbth) / 0.35)
    stand(DEREK, QBP, 0, "shocked" if t >= trip else "hyped", armL=(lerp(55, 20, k), lerp(26, 120, k)), armR=(lerp(55, 20, k), lerp(26, 120, k)),
          elL=lerp(60, 5, k), elR=lerp(60, 5, k))
    tinies(DEREK, t, faceL=270, faceR=90, exL="determined" if t < trip else "shocked", exR="determined" if t < trip else "shocked",
           poseL=dict(armR=(150, 20), elR=20), poseR=dict(armR=(150, 20), elR=20))
    if t < trip:
        ball_in(RIGHTY)
    else:
        u = t - trip
        for sgn, hv in ((-1, HALVES[0]), (1, HALVES[1])):
            p0 = QBP + V(sgn * 1.2, 0.4, 1.9)
            hv.location = p0 + V(sgn * 9.0 * u, 3.5 * u, 3.0 * u - 4.9 * u * u)
            if hv.location.z < 0.1:
                hv.location.z = 0.1
            hv.rotation_euler = (u * 12, 0, math.pi / 2)
        for j, o in enumerate(FLUFF):
            ang = j / len(FLUFF) * TAU
            o.location = QBP + V(math.cos(ang) * 1.2 * u, 0.5 + math.sin(ang) * 0.6 * u, max(0.05, 1.95 + 1.6 * u - 2.0 * u * u))
            s = 1.0 + 3 * u; o.scale = (s, s, s)
        impact(t, trip, QBP + V(0, 0.4, 1.95), 0.9)
    for i, g in enumerate(WR):
        stand(g, V((-1, 1)[i] * 9.0, L0 + 6.0), 180 - (-1, 1)[i] * 40, "shocked" if t >= trip + 0.6 else "determined", armL=(80, 10), armR=(80, 10))
    cam(V(0.3, QBP.y + 2.7, 2.5), QBP + V(0, 0.2, 1.4), 22)


PSEAT = V(PX, PY + 1.0)


def s06_presser(t):
    reset(t)
    tl, tr, tw = B["lsays"], B["rsays"], B["wife"]
    sit_at(DEREKP, V(PX, PY + 0.95, 0.6), 180, "stare", armL=(55, 0), armR=(55, 0), elL=85, elR=85, twL=12, twR=12)
    sw = math.sin(t * 9)
    lt = tl <= t < tr; rt = t >= tr
    look_l = t >= tw
    DEREKP.set_face("shocked" if look_l else ("bored" if t < tr else "stare"))
    if look_l:
        sit_at(DEREKP, V(PX, PY + 0.95, 0.6), 180, "shocked", armL=(55, 0), armR=(55, 0), elL=85, elR=85, twL=12, twR=12, head=0)
        DEREKP.neck.rotation_euler.z += math.radians(-35)
    tinies(DEREKP, t, faceL=180 if not rt else 120, faceR=180 if not lt else 240,
           exL="hyped" if lt else ("smug" if look_l else "stern"), exR="hyped" if rt else ("stern" if lt else "smug"),
           poseL=dict(armR=(80, -35 + 15 * sw), elR=10) if lt else dict(armL=(-20, 40), armR=(-20, 40), elL=110, elR=110),
           poseR=dict(armL=(80, -35 + 15 * sw), elL=10) if rt else dict(armL=(-20, 40), armR=(-20, 40), elL=110, elR=110))
    for i, g in enumerate(REPS):
        sit_at(g, V(PX - 1.6 + i * 1.6, PY - 4.2, 0.5), 0, "shocked" if look_l else "stare", armL=(60, 8), armR=(25, 15), elL=90, elR=40)
    if t < tl:
        cam(V(PX + 0.3, PY - 2.1, 1.45), V(PX, PY + 0.9, 1.2), 28)
    elif t < tw:
        tg = LEFTY if lt else RIGHTY
        hp = head_pos(tg)
        cam(hp + V(0.08, -1.05, 0.05), hp + V(0, 0, -0.08), 30)
    else:
        u = ease(clamp((t - tw) / 1.0))
        cam(V(PX + 0.2, PY - lerp(2.6, 1.8, u), 1.6), V(PX - 0.15, PY + 0.9, 1.45), 28)


def s07_end(t):
    reset(t)
    tc, tsl = B["s07"], B["slapped"]
    k = ease(clamp((t - tc) / 0.6))
    hit = t >= tsl
    sit_at(DEREKP, V(PX, PY + 0.95, 0.6), 180, "sad" if not hit else "flop",
           armL=(lerp(55, 150, k), lerp(0, -8, k)), armR=(lerp(55, 150, k), lerp(0, -8, k)), elL=lerp(85, 120, k), elR=lerp(85, 120, k), twL=lerp(12, 0, k), twR=lerp(12, 0, k),
           head=(-25 if (tsl <= t < tsl + 0.25) else (25 if (tsl + 0.35 <= t < tsl + 0.6) else 0)), lean=-8 if hit else 4)
    slapL = tsl <= t < tsl + 0.25; slapR = tsl + 0.35 <= t < tsl + 0.6
    tinies(DEREKP, t, faceL=0, faceR=0, exL="hyped" if hit else "stern", exR="hyped" if hit else "stern",
           poseL=dict(armR=(95, -60), elR=5) if slapL else dict(armL=(-20, 40), armR=(-20, 40), elL=110, elR=110),
           poseR=dict(armL=(95, -60), elL=5) if slapR else dict(armL=(-20, 40), armR=(-20, 40), elL=110, elR=110))
    hd = head_pos(DEREKP)
    impact(t, tsl, hd + V(0.3, -0.2, 0.05), 0.3); impact(t, tsl + 0.35, hd + V(-0.3, -0.2, 0.05), 0.3)
    if hit and t > tsl + 0.7:
        ko_stars(t, hd)
    cam(V(PX + 0.15, PY - 2.0, 1.6), hd + V(0, 0, -0.2), 28, 0.03 if (slapL or slapR) else 0.0, t)


SHOTS = [
    ("s01_hook", 0.0, B["s02"], s01_hook, False),
    ("s02_intro", B["s02"], B["s03"], s02_intro, False),
    ("s03_snap", B["s03"], B["s04"], s03_snap, False),
    ("s04_fight", B["s04"], B["s05"], s04_fight, False),
    ("s05_throw", B["s05"], B["s06"], s05_throw, False),
    ("s06_presser", B["s06"], B["s07"], s06_presser, False),
    ("s07_end", B["s07"], DUR, s07_end, False),
]
if __name__ == "__main__":
    run(SHOTS, DUR)
