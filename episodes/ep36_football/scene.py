"""Ep36: The football tells its war stories.  Made-up players, no logos.  python3 scene.py chunk|multi|times|plan ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="field", style=os.environ.get("STYLE_EP", "diorama"))
from goof import *
from field import *
import street as STR
import world as WD
from mathutils import Matrix, Euler, Vector, Quaternion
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
_R = _rnd.Random(36)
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






# ================================================================ the hero: a football with a face
from dog import Dog
BS = 1.7                                                                # cartoon-sized ball
BALLR = empty("heroball")
_fb = make_football(); _fb.parent = BALLR; _fb.location = (0, 0, 0); _fb.rotation_euler = (-math.pi / 2, math.pi, -math.pi / 2)   # long axis X, laces up
for c in [_fb] + list(_fb.children):
    c.hide_render = False
WHTM, BLKM = M("eyew", (0.98, 0.98, 0.98)), M("eyeb", (0.03, 0.03, 0.04))
LIDM, BRWM = M("lid", (0.38, 0.17, 0.07)), M("brow", (0.05, 0.03, 0.02))
EYES, PUPS, LIDS, BROWS = [], [], [], []
for sx in (-1, 1):
    e = ico(f"beye{sx}", 0.034, (sx * 0.046, 0.068, 0.018), WHTM, BALLR, 2); e.scale = (1, 0.7, 1.15); EYES.append(e)
    PUPS.append(ico(f"bpup{sx}", 0.016, (sx * 0.044, 0.094, 0.014), BLKM, BALLR, 2))
    lid = ico(f"blid{sx}", 0.037, (sx * 0.046, 0.07, 0.02), LIDM, BALLR, 2); lid.scale = (1, 0.72, 1.2); LIDS.append(lid)
    b = cube((0.05, 0.012, 0.012), (sx * 0.046, 0.088, 0.064), BRWM, BALLR); BROWS.append(b)
BALLR.scale = (BS, BS, BS)
BALLR.location = (0, -3000, -500)

FACE = dict(                                                            # lid drop (0 open .. 1 shut), pupil scale, brow tilt (deg, + = angry), brow lift
    tired=(0.55, 1.0, -12, 0.0), shocked=(0.0, 0.6, -25, 0.012), offended=(0.25, 1.0, 22, -0.004),
    dizzy=(0.2, 1.3, 0, 0.004), bliss=(1.0, 1.0, -18, 0.008), sad=(0.35, 1.1, -28, 0.006), neutral=(0.2, 1.0, 0, 0.0))


def ball_face(ex, t=0.0):
    lid, ps, tilt, lift = FACE[ex]
    for k, sx in enumerate((-1, 1)):
        LIDS[k].location = (sx * 0.046, 0.07 - 0.0 * lid, 0.02 + 0.034 * (1 - lid))           # lid slides down over the eye
        LIDS[k].scale = (1.03, 0.75, 1.2) if lid > 0.02 else (0, 0, 0)
        PUPS[k].scale = (ps, ps, ps) if lid < 0.95 else (0, 0, 0)
        if ex == "dizzy":
            a = t * 9 + k * math.pi
            PUPS[k].location = (sx * 0.044 + 0.008 * math.cos(a), 0.094, 0.014 + 0.008 * math.sin(a))
        else:
            PUPS[k].location = (sx * 0.044, 0.094, 0.014)
        BROWS[k].location = (sx * 0.046, 0.088, 0.064 + lift)
        BROWS[k].rotation_euler = (0, math.radians(sx * tilt), 0)


def ball_at(p, look_at, ex="tired", t=0.0, roll=0.0, squash=1.0):
    """ball centred at p, face turned toward look_at (normally the camera), laces up"""
    BALLR.location = p
    d = (Vector(look_at) - Vector(p)); d.z *= 0.6
    q = d.normalized().to_track_quat("Y", "Z")
    BALLR.rotation_mode = "QUATERNION"; BALLR.rotation_quaternion = q @ Quaternion(V(0, 1, 0), math.radians(roll))
    BALLR.scale = (BS, BS, BS * squash)
    ball_face(ex, t)


# ================================================================ cast
FACES = ("determined", "shocked", "hyped", "smug", "sad", "scared", "stern", "flop")
SKINS = [(0.45, 0.3, 0.2), (0.93, 0.77, 0.64), (0.6, 0.42, 0.3), (0.36, 0.24, 0.16), (0.9, 0.73, 0.6), (0.75, 0.55, 0.4)]
RED_, WHT_, GRN_, BLK_ = (0.8, 0.08, 0.1), (0.97, 0.97, 0.97), (0.1, 0.45, 0.25), (0.08, 0.08, 0.09)


def BG(name, h, kit, look, faces=FACES):
    g = Goof(name, h, kit, look, faces=faces)
    blockify(g, kit, look)
    return g


HOMEK = dict(football=True, helmet=RED_, jersey=RED_, trim=WHT_, shorts=WHT_, socks=RED_, shoes=WHT_, sleeves=True)
AWAYK = dict(football=True, helmet=GRN_, jersey=GRN_, trim=WHT_, shorts=WHT_, socks=GRN_, shoes=BLK_, sleeves=True)
QB = BG("qb", 1.9, dict(HOMEK, number=12), dict(skin=SKINS[1], build=1.05), ("determined", "smug", "hyped"))
KICK = BG("kicker", 1.8, dict(HOMEK, number=3), dict(skin=SKINS[4], build=0.95), ("determined", "hyped", "smug"))
RET = BG("returner", 1.9, dict(AWAYK, number=21), dict(skin=SKINS[0], build=1.15), ("determined", "shocked", "flop"))
KEV = BG("kevin", 2.0, dict(HOMEK, number=99), dict(skin=SKINS[5], build=1.75), ("hyped", "smug", "determined"))
REF = BG("ref", 1.85, dict(jersey=WHT_, stripes=True, trim=BLK_, pants=BLK_, shoes=BLK_, sleeves=True), dict(skin=SKINS[4], build=1.1, hair=(0.6, 0.6, 0.62), hair_style="buzz", visor=BLK_), ("stern", "smug", "determined"))
REF2 = BG("ref2", 1.85, dict(jersey=WHT_, stripes=True, trim=BLK_, pants=BLK_, shoes=BLK_, sleeves=True), dict(skin=SKINS[2], build=1.2, visor=BLK_), ("stern", "smug", "determined"))
P2 = BG("p2", 1.9, dict(AWAYK, number=8), dict(skin=SKINS[3], build=1.1), ("determined", "smug"))
P3 = BG("p3", 1.9, dict(HOMEK, number=88), dict(skin=SKINS[1], build=1.1), ("determined", "smug"))
WD.settle()
PEOPLE = [QB, KICK, RET, KEV, REF, REF2, P2, P3]
DOG = Dog("goldie", s=1.35)

# ================================================================ backyard (far away from the stadium)
YD = V(400.0, 0.0)
YB = STR.Batch("yard")
YB.box((60, 60, 0.1), (YD.x, YD.y, -0.04), M("lawn", (0.35, 0.62, 0.25)))
for k in range(24):
    YB.box((0.12, 0.05, 1.3), (YD.x - 7 + k * 0.6, YD.y + 6.0, 0.65), M("fence", (0.92, 0.88, 0.8)))
for z in (0.4, 1.0):
    YB.box((14.4, 0.06, 0.1), (YD.x, YD.y + 5.95, z), M("fence", (0.92, 0.88, 0.8)))
YB.box((9, 6, 4.2), (YD.x - 8, YD.y + 11, 2.1), M("house", (0.75, 0.55, 0.45))); YB.box((9.4, 6.4, 0.4), (YD.x - 8, YD.y + 11, 4.4), M("roof", (0.3, 0.2, 0.18)))
YB.cyl(0.25, 3.2, (YD.x + 4.5, YD.y + 8, 1.6), M("trunk", (0.4, 0.26, 0.14)), seg=8)
YARD = YB.done()
CANOPY = ico("canopy", 1.8, (YD.x + 4.5, YD.y + 8, 3.8), M("leaves", (0.2, 0.5, 0.2)), None, 2)
SUN = ico("sunball", 3.0, (YD.x - 10, YD.y + 60, 9), STR.glow("sunm", (1.0, 0.75, 0.35), 2.0), None, 2)
HEARTS = [ico(f"heart{k}", 0.07, (0, -3000, -500), STR.glow("heartm", (1.0, 0.25, 0.45), 2.0), None, 1) for k in range(6)]
TEE = STR.Batch("tee"); TEE.cyl(0.07, 0.06, (0, 0, 0.03), M("teec", (1.0, 0.5, 0.1)), seg=8, r2=0.035); TEE = TEE.done()
PROPS = [BALLR, TEE, POW, *SMOKE, *STARS, *HEARTS]


def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    DOG.root.location = (0, -3000, -500)
    park(*PROPS)


def hand(g, side="R"):
    return g.limbs[side]["hand"].matrix_world.translation.copy()


def hands(g):
    return (hand(g, "L") + hand(g, "R")) / 2


def fwd(face):
    return V(math.sin(math.radians(face)), math.cos(math.radians(face)), 0)


def arc(p0, p1, u, h):
    return p0.lerp(p1, u) + V(0, 0, h * 4 * u * (1 - u))


def shoot(pos, tgt, lens, amp=0.0, t=0.0):
    """remember where the camera is (the ball looks at it), then place it"""
    global CAMP
    CAMP = Vector(pos)
    cam(pos, tgt, lens, amp=amp, t=t)


CAMP = Vector((0, -10, 2))


# ================================================================ s01: the old vet, alone on the turf
BP0 = V(0, 0, 0.15)


def s01_intro(t):
    reset(t)
    flinch = None
    for k in ("kicked", "thrown", "spiked"):
        if B[k] <= t < B[k] + 0.32:
            flinch = t - B[k]
    ex = "shocked" if flinch is not None else ("sad" if t >= B["felt"] else "tired")
    jolt = V(0.03 * math.sin(t * 70), 0, 0.02 * abs(math.sin(t * 50))) if flinch is not None else V(0, 0, 0)
    u = ease(clamp(t / B["s02"]))
    cpos = vlerp(V(0.9, -3.4, 0.5), V(0.35, -1.25, 0.32), u)
    ball_at(BP0 + jolt, cpos, ex, t, roll=6 * math.sin(t * 0.7))
    shoot(cpos, BP0 + V(0, 0, 0.03), 34, amp=0.02 if flinch is not None else 0.0, t=t)


# ================================================================ s02: the quarterback
QP = V(0, -30.0)


def s02_qb(t):
    reset(t)
    g, th = QB, B["throw"]
    if t < B["grab"]:                                                   # under center, waiting
        g.set_face("determined"); g.pose(QP.x, QP.y, 0, crouch=0.25, lean=25, armL=(55, 5), armR=(55, 5), elL=40, elR=40)
        stand(P3, QP + V(0, 0.9), 0, "determined")
        P3.set_face("determined"); P3.pose(QP.x, QP.y + 0.9, 0, crouch=0.4, lean=55, armL=(75, 5), armR=(10, 15))
        WD.settle()
        bp = hand(P3, "L") + V(0, 0.05, -0.04)
        ex = "tired"
    elif t < th:
        close = ease(clamp((t - B["close"]) / 0.6))
        hut = t >= B["hut"]
        g.set_face("smug" if close > 0.5 else "determined")
        g.pose(QP.x, QP.y, 0, armL=(lerp(60, 95, close), 8), armR=(lerp(60, 95, close), 8), elL=lerp(40, 115, close), elR=lerp(40, 115, close),
               lean=lerp(0, 8, close), head=12 if hut else 0)
        WD.settle()
        hm = hands(g)
        bp = hm + fwd(0) * lerp(0.14, 0.2, close) + V(0, 0, 0.05)
        ex = "neutral" if close < 0.5 else ("shocked" if hut else "bliss")
    else:                                                               # and he throws me away
        u = clamp((t - th) / 0.28)
        g.set_face("determined")
        g.pose(QP.x, QP.y, 0, armR=(lerp(-30, 150, u), 15), elR=lerp(100, 20, u), armL=(40, -10))
        WD.settle()
        rel = th + 0.22
        if t < rel:
            bp = hand(g, "R") + V(0, 0, 0.12); ex = "sad"
        else:
            a = t - rel
            p0 = QP + V(0.3, 0.6, 2.3)
            bp = p0 + V(0.5 * a, 16 * a, 5 * a - 4.9 * a * a)
            ex = "sad"
    if t < B["grab"]:
        cpos = QP + V(-2.6, 3.2, 1.0)
        shoot(cpos, QP + V(0, 0.6, 0.6), 30)
    elif t < B["close"]:
        cpos = QP + V(-1.8, 2.4, 1.5)
        shoot(cpos, QP + V(0, 0.2, 1.3), 30)
    elif t < th:                                                        # close: the qb's face, the ball's face
        cpos = QP + V(-1.0, 1.55, 1.65)
        shoot(cpos, QP + V(0, 0.25, 1.55), 34)
    else:
        cpos = QP + V(-3.2, 1.0, 1.7)
        shoot(cpos, QP + V(0, 3.5, 2.4), 26)
    ball_at(bp, CAMP, ex, t)


# ================================================================ s03: kickoff into a grown man's chest
KP = V(0, -15.0)
RP = V(-1.0, 40.0)


def s03_kick(t):
    reset(t)
    kb, ch = B["boot"], B["chest"]
    tee = KP + V(0, 0, 0.0)
    TEE.location = (tee.x, tee.y, 0)
    # kicker: run-up, plant, boot
    if t < B["kickrun"]:
        stand(KICK, KP + V(-2.2, -4.5), 25, "determined", armL=(10, 15), armR=(10, 15))
    elif t < kb - 0.12:
        u = (t - B["kickrun"]) / (kb - 0.12 - B["kickrun"])
        walk(KICK, (KP + V(-2.2, -4.5)).lerp(KP + V(-0.35, -0.75), u), 25, t, "determined", speed=12.0, run=True)
    else:
        u = clamp((t - (kb - 0.12)) / 0.3)
        KICK.set_face("hyped"); KICK.pose(KP.x - 0.35, KP.y - 0.75, 15, legR=lerp(-50, 95, u), knR=lerp(60, 0, u), armL=(40, 70), armR=(-20, 40), lean=-10)
    # returner waiting deep, ball hits him square
    if t < ch:
        stand(RET, RP, 180, "determined", armL=(30, 20), armR=(30, 20), elL=60, elR=60)
    else:
        a = t - ch
        RET.set_face("shocked" if a < 0.6 else "flop")
        RET.pose(RP.x, RP.y + 0.35 * min(1, a / 0.2), 180, lean=-18 * min(1, a / 0.2), armL=(70, 10), armR=(70, 10), elL=95, elR=95)
    WD.settle()
    chestp = RET.torso.matrix_world @ V(0, 0.42 * RET.s, 0.32 * RET.s)
    if t < kb:
        bp = V(tee.x, tee.y, 0.06 + 0.145); ex = "tired" if t < B["kickrun"] else "shocked"
    elif t < ch:
        u = (t - kb) / (ch - kb)
        p0 = V(tee.x, tee.y, 0.2)
        bp = arc(p0, chestp, u, 22.0); ex = "shocked"
    else:                                                               # pinned to his chest, squished, offended
        bp = chestp; ex = "shocked" if t < B["dinner"] - 0.2 else "offended"
    if ch <= t < ch + 0.3:
        impact(t, ch, chestp + V(0, -0.2, 0), 1.0, 0.22)
    if t < B["kickrun"]:
        cpos = tee + V(0.8, -1.5, 0.35)
        shoot(cpos, tee + V(0, 0, 0.18), 34)
    elif t < kb + 0.3:
        cpos = KP + V(-5.0, 1.0, 1.0)
        shoot(cpos, KP + V(-0.6, -1.5, 0.6), 26)
    elif t < ch - 0.4:                                                  # riding along beside the ball
        cpos = bp + V(-3.0, -1.5, 0.4)
        shoot(cpos, bp, 30)
    elif t < B["dinner"] - 0.2:
        cpos = RP + V(-3.2, -4.0, 1.5)
        shoot(cpos, RP + V(0, 0, 1.3), 28, amp=0.05 if t >= ch else 0.0, t=t)
    else:                                                               # close on the ball against his chest
        cpos = chestp + V(-0.5, -1.6, 0.15)
        shoot(cpos, chestp, 34)
    ball_at(bp, CAMP, ex, t, squash=0.85 if t >= ch else 1.0)


# ================================================================ s04: Big Kevin
EZ_P = V(1.5, GL + 4.0)


def kevin_worm(t, ball_top, under):
    """face-down over the ball, rolling a wave through the body; his lowest point never goes below the top of the ball"""
    w = math.sin(t * 7)
    KEV.set_face("hyped")
    KEV.pose(0, 0, 0, armL=(10, 70 + 15 * w), armR=(10, 70 - 15 * w), elL=20, elR=20, legL=10 * w, legR=10 * w, knL=15 + 15 * w, knR=15 + 15 * w, head=-20)
    KEV._z = 1.0
    r = KEV.root; r.rotation_mode = "XYZ"
    r.rotation_euler = Euler((math.radians(-88 + 5 * w), 0, 0), "XYZ")
    r.location = (0, 0, 0)
    WD.settle()
    ch = KEV.torso.matrix_world.translation
    r.location = (under.x - ch.x, under.y - ch.y, 0)
    floor_snap(KEV, ball_top + 0.02 + 0.06 * (0.5 + 0.5 * w))


def s04_kevin(t):
    reset(t)
    sp, wm = B["spike"], B["worm"]
    bground = V(EZ_P.x, EZ_P.y + 0.9, 0.0)
    if t < sp - 0.35:                                                   # struts into the end zone, ball high
        u = clamp((t - B["s04"]) / (sp - 0.35 - B["s04"]))
        walk(KEV, V(EZ_P.x, EZ_P.y - 4.0).lerp(EZ_P, u), 0, t, "hyped", speed=9.0)
        KEV.pose(KEV.root.location.x, KEV.root.location.y, 0, armR=(170, 10), elR=10, armL=(20, 20), legL=20 * math.sin(t * 9), legR=-20 * math.sin(t * 9))
        KEV.set_face("hyped")
        WD.settle(); bp = hand(KEV, "R") + V(0, 0, 0.2); ex = "sad"
    elif t < sp + 0.1:                                                  # SPIKE
        u = clamp((t - (sp - 0.35)) / 0.45)
        KEV.set_face("hyped"); KEV.pose(EZ_P.x, EZ_P.y, 0, armR=(lerp(170, 40, u), 10), elR=10, armL=(20, 20), lean=20 * u, crouch=0.2 * u)
        WD.settle()
        h = hand(KEV, "R") + V(0, 0.1, 0.1)
        bp = h.lerp(bground + V(0, 0, 0.12), clamp((t - (sp - 0.12)) / 0.2)) if t >= sp - 0.12 else h
        ex = "shocked"
    elif t < wm - 0.4:                                                  # smashed, bouncing, dizzy; kevin flexing
        arms_up(KEV, EZ_P, 0, "hyped", t=t)
        a = t - sp - 0.1
        bp = bground + V(0, 0.4 * min(a, 0.5), 0.12 + abs(0.6 * math.sin(a * 7) * math.exp(-a * 3)))
        ex = "dizzy"
        if t < sp + 0.4:
            impact(t, sp + 0.1, bground + V(0, 0, 0.2), 1.0, 0.2)
    else:                                                               # THE WORM. on top of me.
        under = bground + V(0, 0.2, 0)
        bp = under + V(0, 0, 0.12 * 0.6)
        kevin_worm(t, 0.145 * 2 * 0.6, under)
        ex = "shocked" if t < B["ontop"] else "offended"
    if t < sp + 0.3:
        cpos = EZ_P + V(-3.6, 3.2, 1.4)
        shoot(cpos, EZ_P + V(0, 0.4, 1.2), 28)
    elif t < wm - 0.4:
        cpos = bground + V(-0.9, -1.8, 0.4)
        shoot(cpos, bground + V(0, 0.2, 0.15), 32)
    elif t < B["ontop"]:                                                # side: a man doing the worm on a football
        cpos = bground + V(-4.2, -1.2, 0.9)
        shoot(cpos, bground + V(0, 0.4, 0.4), 28)
    elif t < B["crowd"]:                                                # ground level: the ball's face peeking out from under him
        cpos = bground + V(-0.55, -1.35, 0.14)
        shoot(cpos, bground + V(0, 0.2, 0.1), 32)
    else:                                                               # seventy thousand people watched this
        cpos = bground + V(-9.0, -9.0, 4.0)
        shoot(cpos, bground + V(0, 0, 0.6), 24)
    ball_at(bp, CAMP, ex, t, squash=0.6 if t >= wm - 0.4 else (0.75 if sp <= t < sp + 0.4 else 1.0))


# ================================================================ s05: passed around like a party favor
CC = V(-6.0, 0.0)
RING = [REF, P2, REF2, P3]


def s05_ref(t):
    reset(t)
    n = len(RING)
    spots = [CC + V(1.25 * math.sin(k / n * TAU), -1.25 * math.cos(k / n * TAU)) for k in range(n)]
    for k, (g, p) in enumerate(zip(RING, spots)):
        f = math.degrees(math.atan2(CC.x - p.x, CC.y - p.y))
        stand(g, p, f, "smug" if g in (REF, REF2) else "determined", armL=(80, 8), armR=(80, 8), elL=25, elR=25)
    WD.settle()
    hold_pts = [hands(g) + fwd(math.degrees(math.atan2(CC.x - p.x, CC.y - p.y))) * 0.2 + V(0, 0, 0.05) for g, p in zip(RING, spots)]
    per = 0.62 if t < B["quarter"] else 0.42
    a = max(0.0, t - B["pass"])
    k = int(a / per); u = (a / per) - k
    if t < B["pass"]:
        bp = hold_pts[0]; ex = "tired"
    else:
        p0, p1 = hold_pts[k % n], hold_pts[(k + 1) % n]
        bp = arc(p0, p1, ease(min(1, u / 0.6)), 0.6) if u < 0.6 else p1
        ex = "dizzy"
    if True:
        ang = 0.25 * (t - B["pass"])
        cpos = CC + V(4.6 * math.sin(ang - 0.6), -4.6 * math.cos(ang - 0.6), 2.4)
        shoot(cpos, CC + V(0, 0, 1.2), 28)
    ball_at(bp, CAMP, ex, t, roll=25 * math.sin(t * 6) if t >= B["pass"] else 0)


# ================================================================ s06: retired. golden retriever's mouth.
DP = YD + V(0, 0)


def s06_dog(t):
    reset(t)
    w = math.sin(t * 9)
    DOG.pose(DP.x, DP.y, 180, z=-0.3 * DOG.s, legs=(85, 85, -85, -85), head=(-8, 6 * math.sin(t * 0.8)), tail=45 * w, tongue=False)
    WD.settle()
    mouthp = DOG.neck.matrix_world @ V(0, 0.4 * DOG.s, 0.06 * DOG.s)
    for k, o in enumerate(HEARTS):
        if t >= B["warm"]:
            ph = ((t - B["warm"]) * 0.5 + k / len(HEARTS)) % 1.0
            o.location = mouthp + V(0.35 * math.sin(k * 2.3), -0.1, 0.25 + 0.9 * ph); o.scale = (1.2 - 0.8 * ph,) * 3
    u = ease(clamp((t - B["s06"]) / 6.0))
    if t < B["happier"]:
        cpos = mouthp + V(*vlerp(V(1.2, -3.6, 0.6), V(0.35, -1.5, 0.15), u))
        shoot(cpos, mouthp + V(0, 0, 0.05), 32)
    else:                                                               # close: bliss
        cpos = mouthp + V(0.2, -1.1, 0.08)
        shoot(cpos, mouthp, 36)
    ball_at(mouthp + V(0, -0.02, 0.0), CAMP, "bliss", t, roll=3 * math.sin(t * 2))


SHOTS = [
    ("s01_intro", 0.0, B["s02"], s01_intro, False),
    ("s02_qb", B["s02"], B["s03"], s02_qb, False),
    ("s03_kick", B["s03"], B["s04"], s03_kick, False),
    ("s04_kevin", B["s04"], B["s05"], s04_kevin, False),
    ("s05_ref", B["s05"], B["s06"], s05_ref, False),
    ("s06_dog", B["s06"], DUR, s06_dog, False),
]
if __name__ == "__main__":
    run(SHOTS, DUR)
