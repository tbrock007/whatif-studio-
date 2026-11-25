"""Ep31: What if every quarter of the Super Bowl was on a different planet?  Made-up teams, no logos.  python3 scene.py chunk|multi|times|plan ..."""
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
from goose import goose_template, hero_goose, waddle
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
_R = _rnd.Random(31)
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



# ================================================================ planets
PLANETS = {
    "moon": dict(sky=(0.0, 0.0, 0.01), skyl=(0.02, 0.02, 0.03), tint=(0.62, 0.62, 0.64), ta=0.75),
    "mars": dict(sky=(0.85, 0.5, 0.28), skyl=(0.95, 0.55, 0.3), tint=(0.75, 0.32, 0.16), ta=0.6),
    "jup": dict(sky=(0.78, 0.62, 0.42), skyl=(0.85, 0.68, 0.48), tint=(0.62, 0.48, 0.32), ta=0.55),
    "sun": dict(sky=(1.0, 0.55, 0.08), skyl=(1.0, 0.6, 0.15), tint=(1.0, 0.45, 0.05), ta=0.55),
}
TINTM = STR.glow("tintm", (0.6, 0.6, 0.6), 0.9, alpha=0.6)
TINT = cube((200, 260, 0.02), (0, 0, 0.02), TINTM); TINT.visible_shadow = False
EARTH = sphere(26.0, (60, 330, 150), STR.glow("earth", (0.2, 0.45, 0.95), 1.6), None, seg=20); EARTH.visible_shadow = False
LANDS = STR.Batch("lands"); LANDS.ico(11, (52, 306, 156), STR.glow("land", (0.2, 0.75, 0.3), 1.6), sz=(1.2, 0.4, 1)); LANDS.ico(9, (70, 308, 140), STR.glow("land", (0.2, 0.75, 0.3), 1.6), sz=(1, 0.4, 1.2))
LANDS = LANDS.done(); LANDS.visible_shadow = False
SMALLSUN = sphere(9.0, (-80, 340, 160), STR.glow("smallsun", (1.0, 0.92, 0.75), 4.0), None, seg=16); SMALLSUN.visible_shadow = False
JUP = STR.Batch("bands")
for k in range(5):
    JUP.box((1400, 4, 22), (0, 520, 60 + k * 70), STR.glow(f"band{k}", [(0.7, 0.45, 0.28), (0.9, 0.8, 0.62)][k % 2], 1.1))
JUP = JUP.done(); JUP.visible_shadow = False
BIGSUN = sphere(160.0, (0, 700, 120), STR.glow("bigsun", (1.0, 0.85, 0.4), 3.0), None, seg=24); BIGSUN.visible_shadow = False
SKYOBJ = [EARTH, LANDS, SMALLSUN, JUP, BIGSUN]


def planet(name):
    P = PLANETS[name]
    wn.inputs[0].default_value = P["skyl"] + (1,)
    _bg2.inputs[0].default_value = P["sky"] + (1,)
    nt = TINTM.node_tree
    nt.nodes["Emission"].inputs["Color"].default_value = P["tint"] + (1,)
    nt.nodes["Mix Shader"].inputs[0].default_value = P["ta"]
    for o in SKYOBJ:
        o.hide_render = True
    vis = {"moon": [EARTH, LANDS], "mars": [SMALLSUN], "jup": [JUP], "sun": [BIGSUN]}[name]
    for o in vis:
        o.hide_render = False


# props
FBALL = ico("football", 0.12, (0, -3000, -500), M("pigskin", (0.5, 0.26, 0.12)), None, 1); FBALL.scale = (1.2, 1.9, 1.2)
TRAIL = cyl(0.09, 1.0, (0, -3000, -500), STR.glow("trail", (1.0, 1.0, 1.0), 2.0, alpha=0.7), None, verts=8); TRAIL.visible_shadow = False
BLOODM = M("nosebleed", (0.75, 0.02, 0.02))
BLOOD = [cube((0.08, 0.05, 0.24), (0, -3000, -500), BLOODM) for k in range(12)]
FIREM = STR.glow("fire", (1.0, 0.25, 0.02), 2.2, alpha=0.9)
FIRE = [ico(f"fire{k}", 0.18, (0, -3000, -500), FIREM, None, 1) for k in range(40)]
for o in FIRE:
    o.visible_shadow = False
POWM = STR.glow("pow", (1.0, 0.95, 0.4), 5.0, alpha=0.9)
POW = ico("powburst", 0.3, (0, -3000, -500), POWM, None, 1); POW.visible_shadow = False
SMOKEM = STR.glow("smoke", (0.7, 0.68, 0.65), 0.7, alpha=0.75)
SMOKE = [ico(f"smoke{k}", 0.4, (0, -3000, -500), SMOKEM, None, 1) for k in range(10)]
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
AWAYK = dict(football=True, helmet=SILV, jersey=NAVY, trim=SILV, shorts=SILV, socks=NAVY, shoes=BLK, sleeves=True)
PUNTER = BG("punter", 1.84, HOMEK, dict(skin=SKINS[4], build=0.95), ("determined", "shocked", "scared", "flop", "hyped"))
WR = BG("wr", 1.86, HOMEK, dict(skin=SKINS[3], build=1.0), ("hyped", "determined", "shocked", "scared", "flop"))
LB = BG("lb", 1.9, AWAYK, dict(skin=SKINS[1], build=1.35), ("determined", "shocked", "scared", "flop"))
HL = [BG(f"hl{i}", 1.95, HOMEK, dict(skin=SKINS[(i * 2) % 6], build=1.55), ("determined", "shocked", "scared", "sad", "flop")) for i in range(3)]
AL = [BG(f"al{i}", 1.95, AWAYK, dict(skin=SKINS[(i * 2 + 1) % 6], build=1.55), ("determined", "shocked", "scared", "sad", "flop")) for i in range(3)]
WD.settle()
PEOPLE = [PUNTER, WR, LB] + HL + AL
GT = goose_template("goose_tpl")
GOOSE = hero_goose(GT, "goose")
GH = STR.Batch("goosehelm"); GH.box((0.26, 0.3, 0.2), (0, 0, 0), M("red", RED_)); GH.box((0.22, 0.03, 0.03), (0, 0.17, -0.06), M("fmask", (0.75, 0.76, 0.8)))
GHO = GH.done(); GHO.parent = GOOSE; GHO.location = (0, 0.4, 1.24); GHO.visible_shadow = False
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



# ================================================================ helpers (ep31)
PP = V(0, -20.0)                                                        # punter spot


def reset(t):
    for p in PEOPLE:
        if not p.root.visible_get():
            continue
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    park(FBALL, TRAIL, POW, *BLOOD, *FIRE, *SMOKE, *STARS)
    GOOSE.location = (0, -3000, -500); GOOSE.scale = (1, 1, 1); GOOSE.rotation_euler = (0, 0, 0)


def punt_ball(t, tk, dist, T, peak=None):
    """ball off the foot at tk, lands dist metres downfield after T seconds of screen time"""
    a = t - tk
    if a < 0:
        return None
    u = min(1.0, a / T)
    h = peak if peak is not None else dist * 0.32
    p = V(0, PP.y + 0.8 + dist * u, 0.5 + 4 * h * u * (1 - u))
    if u >= 1:
        bb = (a - T)
        p = V(0, PP.y + 0.8 + dist + 0.6 * min(bb, 0.6), 0.12 + 0.25 * abs(math.sin(bb * 9)) * math.exp(-bb * 4))
    FBALL.location = p; FBALL.rotation_euler = (a * 6, 0, 0)
    if u < 1 and a > 0.05:
        u0 = max(0.0, (a - 0.12) / T)
        q = V(0, PP.y + 0.8 + dist * u0, 0.5 + 4 * h * u0 * (1 - u0))
        dv = p - q; L = dv.length
        if L > 0.2:
            d = dv.normalized()
            TRAIL.location = p - d * (L / 2); TRAIL.scale = (1 + 0.02 * p.z, 1 + 0.02 * p.z, L)
            TRAIL.rotation_mode = "QUATERNION"; TRAIL.rotation_quaternion = d.to_track_quat("Z", "Y")
        s_ = 1.0 + p.z / 25.0; FBALL.scale = (1.2 * s_, 1.9 * s_, 1.2 * s_)
    else:
        FBALL.scale = (1.2, 1.9, 1.2)
    return p


def punter(t, tk, ex="determined", pre=0.5):
    """drop and kick"""
    if t < tk - pre:
        stand(PUNTER, PP, 0, ex, armL=(70, 10), armR=(70, 10), elL=20, elR=20)
        WD.settle(); FBALL.location = PUNTER.limbs["R"]["hand"].matrix_world.translation + V(-0.15, 0.2, 0); return
    u = clamp((t - (tk - 0.25)) / 0.5)
    PUNTER.set_face(ex)
    PUNTER.pose(PP.x, PP.y, 0, armL=(60, 40), armR=(60, 40), legR=lerp(-30, 110, u), knR=lerp(60, 0, u), lean=lerp(0, -15, u))
    WD.settle()


def nosebleed(t, gs):
    k = 0
    for g in gs:
        if not g.root.visible_get() or g.root.location.z < -100:
            continue
        hd = head_of(g)
        fa = -g.root.rotation_euler.z
        f = V(math.sin(fa), math.cos(fa), 0)
        for j in range(2):
            if k >= len(BLOOD):
                return
            BLOOD[k].location = hd + f * 0.3 + V((j - 0.5) * 0.1, 0, -0.22 - 0.06 * ((t * 1.5 + j * 0.4) % 1)); BLOOD[k].rotation_euler = (0, 0, -fa); k += 1


def flames(t, gs, start=0):
    k = start
    for g in gs:
        if g.root.location.z < -100:
            continue
        base = g.root.location
        for j in range(5):
            if k >= len(FIRE):
                return k
            ph = (t * 2.2 + j * 0.2 + k * 0.13) % 1.0
            off = V(math.cos(j * 1.9 + k) * 0.5, math.sin(j * 1.9 + k) * 0.7, 0.1 + 0.9 * ph)
            FIRE[k].location = base + off; s_ = 1.6 * (1 - ph) + 0.3; FIRE[k].scale = (s_, s_, s_ * 1.4); k += 1
    return k


def flat(g, x, y, face):
    lie(g, x, y, face, "flop", arms=(160, 30))
    g.root.scale = (1, 0.2, 1); floor_snap(g)


# ================================================================ shots
def s01_moon(t):
    reset(t); planet("moon")
    tk = B["kick1"]
    punter(t, tk, "determined" if t < tk else "shocked")
    for i, g in enumerate(HL):
        stand(g, PP + V(-3 + 3 * i, 6), 0, "determined" if t < tk + 1.2 else "shocked", armL=(5, 8), armR=(5, 8), head=-30 if t >= tk + 1.2 else 0)
    p = punt_ball(t, tk, 277.0, 7.0, peak=180.0)
    if p is None:
        if t < tk - 0.5:
            pass
    WD.settle()
    if t < 3.8:                                                        # title: the moon over the stadium
        cam(V(-14, -46, 4), V(0, -14, 6), 22)
    elif t < tk + 0.4:
        cam(PP + V(-4.5, -3.5, 1.4), PP + V(0, 1.0, 1.0), 26)
    else:                                                              # it just keeps going up
        tgt = p if p is not None else V(0, 0, 0)
        cam(PP + V(-3.0, -6.0, 1.0), tgt.lerp(PP + V(0, 30, 60), 0.0) if tgt.z < 90 else PP + V(10, 120, 90), 22)


def s02_float(t):
    reset(t); planet("moon")
    jp, ms = B["jump"], B["lbmiss"]
    wp = V(0, 10.0)
    a = t - jp
    if a < 0:
        stand(WR, wp, 180, "determined", armL=(60, 10), armR=(60, 10))
    else:                                                               # 18 ft vertical, slow-mo moon gravity
        u = min(1.0, a / 2.4)
        z = 5.5 * 4 * u * (1 - u)
        arms_up(WR, wp, 180, "hyped", t=t, z=z)
        WD.settle()
        if u < 0.5:
            FBALL.location = V(0, wp.y + 8 - 16 * u, 6.5 - 2 * u)
        else:
            FBALL.location = WR.limbs["R"]["hand"].matrix_world.translation
    lp = V(0, 4.0)
    if t < ms:
        stand(LB, lp, 0, "determined", crouch=0.3, lean=25, armL=(70, 20), armR=(70, 20))
    else:                                                               # whiffs, and drifts away into the upper deck
        a2 = t - ms
        dest = V(HW + 14, 6.0, 9.0)
        u = clamp(a2 / 5.0)
        p = lp.lerp(dest, u) + V(0, 0, 2.5 * math.sin(min(1, u * 1.2) * math.pi / 2))
        LB.set_face("shocked"); LB.pose(0, 0, 0, armL=(150, 40), armR=(150, 40), legL=30, legR=-20)
        r_ = LB.root; r_.rotation_mode = "XYZ"; r_.rotation_euler = (a2 * 0.8, a2 * 0.5, 0); r_.location = p
    WD.settle()
    if t < ms - 0.3:
        cam(wp + V(-6, -7, 1.2), wp + V(0, 0, 3.2), 20)
    else:
        L = LB.root.location
        cam(L + V(-7.0, -5.0, -1.0), L + V(0, 0, 0.6), 26)


def s03_mars(t):
    reset(t); planet("mars")
    tk = B["kick2"]
    punter(t, tk)
    for i, g in enumerate(HL + AL):
        side = 1 if i < 3 else -1
        stand(g, V(-5 + (i % 3) * 5, 8 + (i // 3) * 6), 180 if i >= 3 else 0, "shocked" if t >= B["nose"] else "determined",
              armL=(5, 8), armR=(5, 8), head=-25 if B["sky"] <= t < B["nose"] else 0)
    p = punt_ball(t, tk, 121.0, 3.2, peak=45.0)
    WD.settle()
    if t >= B["nose"]:
        nosebleed(t, HL + AL)
    if t < tk + 0.3:
        cam(PP + V(-4.5, -3.5, 1.4), PP + V(0, 1.0, 1.0), 26)
    elif t < B["sky"]:
        cam(V(-12, 0, 3), (p if p is not None else V(0, 60, 20)), 22)
    elif t < B["nose"]:
        cam(V(-7, 2, 1.2), V(0, 40, 22), 18)
    else:
        g = HL[1]; hd = head_of(g)
        cam(hd + V(0.6, 2.4, -0.1), hd + V(0, 0, -0.15), 30, amp=0.06 if t >= B["mars_s"] else 0.0, t=t)


def crawl(g, x, y, face, t, speed=0.25, k=0):
    """belly crawl: 2.5 g and nobody can stand"""
    lie(g, x, y, face, "scared", arms=(150 + 15 * math.sin(t * 3 + k), 20))
    g.root.location.y += 0 if True else 0


def s04_jup(t):
    reset(t); planet("jup")
    tk = B["kick3"]
    if t < tk + 0.6:
        punter(t, tk, "scared", pre=0.4)
        PUNTER.root.location.z = 0.0
        PUNTER.pose(PP.x, PP.y, 0, crouch=0.45, lean=25, armL=(60, 40), armR=(60, 40), legR=lerp(-20, 40, clamp((t - tk + 0.25) / 0.5)), knR=40)
    else:
        lie(PUNTER, PP.x, PP.y + 1.0, 0, "flop", arms=(160, 20))
    p = punt_ball(t, tk, 18.3, 0.9, peak=2.2)
    if p is not None and t >= tk + 0.9:
        impact(t, tk + 0.9, p + V(0, 0, 0.2), 1.2, 0.2)
    cr = clamp((t - B["crawl"]) / 4.0)
    for i in range(3):                                                  # crawling at each other
        crawl(HL[i], -4 + 4 * i, 2.0 + 1.4 * cr, 0, t, k=i)
        crawl(AL[i], -4 + 4 * i, 6.5 - 1.4 * cr, 180, t, k=i + 3)
    WD.settle()
    if t < tk - 0.4:
        cam(V(-9, -10, 2.0), V(0, 3.5, 0.3), 22)
    elif t < B["crawl"] - 0.2:
        cam(PP + V(-4.5, -1.5, 1.0), PP + V(0, 6, 0.4), 22)
    else:
        cam(V(-7.5, 4.3, 1.1), V(0, 4.3, 0.2), 22, amp=0.12 if t >= B["wtf"] else 0.0, t=t)


def s05_sun(t):
    reset(t); planet("sun")
    tk = B["kick4"]
    fl = B["flat"]
    if t < fl:
        PUNTER.set_face("scared")
        PUNTER.pose(PP.x, PP.y, 0, crouch=0.6, lean=40, armL=(40, 40), armR=(40, 40), legR=lerp(-20, 25, clamp((t - tk + 0.25) / 0.4)), knR=60)
        floor_snap(PUNTER)
        for i, g in enumerate(HL + AL):
            stand(g, V(-6 + (i % 3) * 6, 6 + (i // 3) * 5), 0 if i < 3 else 180, "scared", crouch=0.55, lean=45, armL=(30, 20), armR=(30, 20))
    else:
        flat(PUNTER, PP.x, PP.y + 0.8, 0)
        for i, g in enumerate(HL + AL):
            flat(g, -6 + (i % 3) * 6, 6 + (i // 3) * 5, 0 if i < 3 else 180)
    p = punt_ball(t, tk, 1.8, 0.3, peak=0.4)
    WD.settle()
    if t >= B["fire"] - 0.2:
        flames(t, [PUNTER] + HL + AL)
    if t < B["helmet"]:
        cam(V(-12, -26, 3.5), V(0, 0, 3.0), 22)
    elif t < fl - 0.1:
        cam(PP + V(-3.0, -2.5, 1.2), PP + V(0, 1.2, 0.7), 26)
    else:
        cam(V(-9, -6, 3.2), V(0, 6, 0.0), 22, amp=0.15 if t >= B["deg"] else 0.0, t=t)


def s06_goose(t):
    reset(t); planet("sun")
    flat(PUNTER, PP.x, PP.y + 0.8, 0)
    for i, g in enumerate(HL + AL):
        flat(g, -6 + (i % 3) * 6, 6 + (i // 3) * 5, 0 if i < 3 else 180)
    WD.settle()
    flames(t, [PUNTER] + HL + AL)
    pk, wd, td = B["picks"], B["waddles"], B["td"]
    ball0 = V(0, PP.y + 2.6, 0.12)
    gp0 = V(2.5, PP.y + 0.5)
    if t < pk:
        waddle(GOOSE, t, gp0.x, gp0.y, 315, 0.0, 1.25)
        FBALL.location = ball0
    else:
        u = clamp((t - wd) / (td - wd))
        y = lerp(ball0.y, GL + 4.0, ease(u)) if t >= wd else ball0.y
        waddle(GOOSE, t, 0.0, y, 0, 1.4 if t >= wd and u < 1 else 0.0, 1.25, honk=t >= td and t < td + 0.8)
        WD.settle()
        FBALL.location = GOOSE.matrix_world @ V(0.22, 0.25, 0.55); FBALL.rotation_euler = (0.3, 0, 0)
    WD.settle()
    gp = GOOSE.location
    if t < wd:
        cam(V(gp.x + 3.0, gp.y - 4.0, 1.3), V(gp.x - 0.5, gp.y + 0.5, 0.6), 24)
    elif t < B["hfs2"]:
        cam(V(gp.x + 4.0, gp.y - 5.5, 1.6), V(gp.x, gp.y + 2.0, 0.7), 24)
    else:
        u = ease(clamp((t - B["hfs2"]) / 1.4))
        cam(vlerp(V(gp.x + 4.0, gp.y - 5.5, 1.6), V(gp.x + 1.4, gp.y - 2.0, 0.8), u), V(gp.x, gp.y, 0.7), 26)


SHOTS = [
    ("s01_moon", 0.0, B["s02"], s01_moon, False),
    ("s02_float", B["s02"], B["s03"], s02_float, False),
    ("s03_mars", B["s03"], B["s04"], s03_mars, False),
    ("s04_jup", B["s04"], B["s05"], s04_jup, False),
    ("s05_sun", B["s05"], B["s06"], s05_sun, False),
    ("s06_goose", B["s06"], DUR, s06_goose, False),
]
if os.environ.get("CAMOVR"):
    _c = [float(v) for v in os.environ["CAMOVR"].split(",")]
    SHOTS = [(n, a_, b_, (lambda f: (lambda t: (f(t), cam(V(*_c[:3]), V(*_c[3:6]), _c[6]))))(fn), st) for n, a_, b_, fn, st in SHOTS]
if __name__ == "__main__":
    run(SHOTS, DUR)
