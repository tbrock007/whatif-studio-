"""Ep29: What if every touchdown celebration had to be crazier than the last one?  Made-up teams, no logos.  python3 scene.py chunk|multi|times|plan ..."""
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
_R = _rnd.Random(29)
GRN, GLD, WHT_, RED_ = (0.09, 0.3, 0.2), (0.98, 0.74, 0.12), (0.97, 0.97, 0.97), (0.78, 0.08, 0.1)
NAVY, BLK, SILV = (0.08, 0.12, 0.3), (0.07, 0.07, 0.08), (0.7, 0.72, 0.76)
_before = set(bpy.data.objects)
build_field(endzone=(0.5, 0.03, 0.05), crowd_cols=[RED_, WHT_, NAVY, RED_, (0.2, 0.2, 0.22), SILV])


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
REDM = M("red", RED_); NAVYM = M("navy", NAVY); STEEL = M("steel", (0.55, 0.57, 0.6), gloss=True)
EZB = GL + EZ                                                          # back line of the +y end zone
GPOST = V(0, EZB)                                                      # crossbar centre (z 3.05)
# opponent bench on the -x sideline
BENCH_X = -(HW + 2.4)
bb = STR.Batch("bench")
bb.box((0.5, 12.0, 0.08), (BENCH_X, 0, 0.48), M("benchseat", (0.55, 0.57, 0.6)))
for yy in (-5.5, 0, 5.5):
    bb.box((0.4, 0.08, 0.48), (BENCH_X, yy, 0.24), INK)
BENCH = bb.done()
COOLER = STR.Batch("cooler"); COOLER.cyl(0.32, 0.6, (0, 0, 0.3), M("cooler", (0.95, 0.45, 0.05)), seg=12)
COOLER.cyl(0.33, 0.08, (0, 0, 0.62), WHT, seg=12); COOLER = COOLER.done()
COOLER_P = V(BENCH_X + 0.2, 7.2)
# ramp for the motorcycle
RAMP = STR.Batch("ramp"); RAMP.box((1.6, 3.2, 0.12), (0, 0, 0.6), M("rampm", (0.45, 0.3, 0.18)), rx=math.radians(-22)); RAMP = RAMP.done()
RAMP_P = V(BENCH_X, -9.2)
# motorcycle
mb = STR.Batch("moto")
for yy in (-0.62, 0.62):
    mb.cyl(0.34, 0.14, (0, yy, 0.34), INK, seg=12, rot=(0, math.pi / 2, 0))
mb.box((0.28, 1.1, 0.32), (0, 0, 0.62), REDM); mb.box((0.24, 0.5, 0.12), (0, -0.2, 0.84), INK)
mb.box((0.7, 0.06, 0.06), (0, 0.5, 1.0), STEEL); mb.box((0.06, 0.1, 0.4), (0, 0.55, 0.8), STEEL)
MOTO = mb.done()
# monster truck
tb = STR.Batch("truck")
for sx in (-1, 1):
    for yy in (-1.7, 1.7):
        tb.cyl(1.05, 0.8, (sx * 1.35, yy, 1.05), INK, seg=14, rot=(0, math.pi / 2, 0))
        tb.cyl(0.45, 0.82, (sx * 1.35, yy, 1.05), M("rim", (0.8, 0.8, 0.82)), seg=10, rot=(0, math.pi / 2, 0))
tb.box((2.4, 4.6, 0.9), (0, 0, 2.35), M("truckbody", (0.15, 0.55, 0.95))); tb.box((2.2, 2.0, 0.9), (0, -0.5, 3.2), M("truckcab", (0.15, 0.55, 0.95)))
tb.box((2.0, 0.05, 0.6), (0, 0.52, 3.2), M("glass", (0.25, 0.32, 0.4))); tb.box((0.08, 4.0, 0.25), (1.21, 0, 2.4), M("flame", (1.0, 0.5, 0.05)))
TRUCK = tb.done()
# cannon at the back of the end zone, aimed at the jumbotron
CANNON_P = V(5.0, EZB - 3.0)
cn = STR.Batch("cannon")
for sx in (-1, 1):
    cn.cyl(0.55, 0.18, (sx * 0.6, 0, 0.55), M("cwood", (0.4, 0.25, 0.12)), seg=12, rot=(0, math.pi / 2, 0))
cn.cyl(0.42, 3.0, (0, 0.7, 1.6), INK, seg=14, rot=(math.radians(-55), 0, 0))
CANNON = cn.done(); CANNON.location = (CANNON_P.x, CANNON_P.y, 0)
MUZZLE = V(CANNON_P.x, CANNON_P.y + 0.7 + 1.5 * math.sin(math.radians(55)), 1.6 + 1.5 * math.cos(math.radians(55)))
# jumbotron above the end-zone stands
JT = V(5.0, EZB + 15.0, 12.0)
jb = STR.Batch("jumbotron")
for sx in (-1, 1):
    jb.box((0.6, 0.6, 12.0), (JT.x + sx * 6.5, JT.y + 0.6, 6.0), M("jtpost", (0.3, 0.31, 0.35)))
jb.box((16.0, 0.8, 8.0), (JT.x, JT.y + 0.5, JT.z), M("jtframe", (0.12, 0.12, 0.14)))
JTB = jb.done()
JSCREEN = cube((15.0, 0.1, 7.0), (JT.x, JT.y, JT.z), STR.glow("screen", (0.2, 0.55, 1.0), 1.4))
JT_TXT = STR.sign_text("TOUCHDOWN!", 1.5, GLD, (JT.x, JT.y - 0.12, JT.z), rz=0.0)
JHOLE = cube((2.2, 0.2, 2.6), (0, -3000, -500), INK)
# rocket on the fifty
RK = STR.Batch("rocket"); RW = M("rocketw", (0.95, 0.95, 0.96))
RK.cyl(1.0, 7.0, (0, 0, 4.5), RW, seg=16); RK.ico(1.0, (0, 0, 8.4), RW, sz=(1, 1, 1.9))
for k in range(3):
    RK.cyl(1.02, 0.5, (0, 0, 2.2 + 2.2 * k), REDM, seg=16)
for a in range(4):
    RK.box((0.12, 1.4, 2.0), (math.cos(a * math.pi / 2) * 1.2, math.sin(a * math.pi / 2) * 1.2, 1.6), REDM, rz=a * math.pi / 2 + math.pi / 2)
RK.cyl(0.5, 0.25, (1.0, 0, 5.8), M("porthole", (0.3, 0.45, 0.65)), seg=10, rot=(0, math.pi / 2, 0))
ROCKET = RK.done()
FLAME = ico("flame", 0.9, (0, -3000, -500), STR.glow("flamem", (1.0, 0.55, 0.1), 6.0), None, 2); FLAME.visible_shadow = False
# the moon (its own far-away set)
MOON = V(3000, 0)
mo = STR.Batch("moon")
mo.box((400, 400, 0.2), (MOON.x, MOON.y, -0.1), M("moonrock", (0.42, 0.42, 0.44)))
for k in range(40):
    r_ = _R.uniform(1.0, 6.0); x_, y_ = _R.uniform(-80, 80), _R.uniform(-40, 140)
    mo.cyl(r_, 0.25, (MOON.x + x_, MOON.y + y_, 0.0), M("crater", (0.5, 0.5, 0.52)), seg=12)
    mo.cyl(r_ * 0.8, 0.27, (MOON.x + x_, MOON.y + y_, 0.0), M("crater2", (0.44, 0.44, 0.46)), seg=12)
MOONSET = mo.done()
EARTH = sphere(40.0, (MOON.x - 60, MOON.y + 420, 120), STR.glow("earth", (0.2, 0.45, 0.95), 1.5), None, seg=20)
EARTH.visible_shadow = False
LAND = STR.Batch("landmass"); LAND.ico(18, (MOON.x - 72, MOON.y + 386, 128), STR.glow("land", (0.2, 0.75, 0.3), 1.5), sz=(1.2, 0.4, 1))
LAND.ico(14, (MOON.x - 45, MOON.y + 388, 100), STR.glow("land", (0.2, 0.75, 0.3), 1.5), sz=(1, 0.4, 1.3)); LAND = LAND.done(); LAND.visible_shadow = False
MFLAG = STR.Batch("moonflag"); MFLAG.cyl(0.03, 2.2, (0, 0, 1.1), STEEL, seg=6); MFLAG.box((0.9, 0.03, 0.55), (0.45, 0, 1.9), REDM); MFLAG = MFLAG.done()

# small props
FBALL = ico("football", 0.12, (0, -3000, -500), M("pigskin", (0.5, 0.26, 0.12)), None, 1); FBALL.scale = (0.85, 1.4, 0.85)
FLAG = cube((0.22, 0.22, 0.05), (0, -3000, -500), M("yflag", (1.0, 0.85, 0.05)))
POWM = STR.glow("pow", (1.0, 0.95, 0.4), 5.0, alpha=0.9)
POW = ico("powburst", 0.3, (0, -3000, -500), POWM, None, 1); POW.visible_shadow = False
SMOKEM = STR.glow("smoke", (0.7, 0.68, 0.65), 0.7, alpha=0.75)
SMOKE = [ico(f"smoke{k}", 0.5, (0, -3000, -500), SMOKEM, None, 1) for k in range(16)]
DIRTM = M("dirt", (0.35, 0.24, 0.14))
DIRT = [ico(f"dirt{k}", 0.15, (0, -3000, -500), DIRTM, None, 1) for k in range(12)]
OJ = M("gatorade", (1.0, 0.5, 0.05))
SPL = [ico(f"spl{k}", 0.16, (0, -3000, -500), OJ, None, 1) for k in range(14)]
SPARK = [ico(f"spark{k}", 0.12, (0, -3000, -500), STR.glow("sparkm", (1.0, 0.85, 0.3), 6.0), None, 1) for k in range(14)]
for o in SMOKE + DIRT + SPL + SPARK:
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
WR = BG("wr", 1.86, HOMEK, dict(skin=SKINS[3], build=1.0), ("hyped", "smug", "determined", "shocked", "flop"))
REF = BG("ref", 1.82, dict(jersey=(0.95, 0.95, 0.95), sleeves=True, trim=BLK, pants=BLK, shoes=BLK, cap=BLK),
         dict(skin=SKINS[1], hair=(0.4, 0.4, 0.42), hair_style="short", build=1.2), ("stern", "shocked", "smug"))
BENCHG = [BG(f"opp{i}", 1.9, AWAYK, dict(skin=SKINS[(i * 2 + 1) % 6], build=1.25), ("sad", "shocked", "scared", "flop")) for i in range(4)]
KICKER = BG("kicker", 1.78, AWAYK, dict(skin=SKINS[4], build=0.9), ("smug", "scared", "flop"))
DEF = [BG(f"def{i}", 1.9, AWAYK, dict(skin=SKINS[(i + 2) % 6], build=1.3), ("determined", "shocked", "sad")) for i in range(2)]
WD.settle()
PEOPLE = [WR, REF] + BENCHG + [KICKER] + DEF
GT = goose_template("goose_tpl")
GOOSE = hero_goose(GT, "goose")
GH = STR.Batch("goosehelm"); GH.box((0.26, 0.3, 0.2), (0, 0, 0), REDM); GH.box((0.22, 0.03, 0.03), (0, 0.17, -0.06), M("fmask", (0.75, 0.76, 0.8)))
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



# ================================================================ helpers (ep29)
def reset(t):
    for p in PEOPLE:
        if not p.root.visible_get():
            continue
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    park(FBALL, FLAG, POW, CANNON, MOTO, TRUCK, ROCKET, FLAME, JHOLE, COOLER, RAMP, MFLAG, *SMOKE, *DIRT, *SPL, *SPARK, *STARS)
    GOOSE.location = (0, -3000, -500); GOOSE.scale = (1, 1, 1)
    BENCH.scale = (1, 1, 1)
    sky(False)


def sky(space):
    wn.inputs[0].default_value = (0.0, 0.0, 0.01, 1) if space else (0.42, 0.68, 0.95, 1)
    _bg2.inputs[0].default_value = (0.0, 0.0, 0.015, 1) if space else (0.45, 0.72, 1.0, 1)


def throw_flag(t, t0, ref_p, land, face=0.0):
    """the ref winds up and the yellow flag arcs out"""
    a = t - t0
    if a < -0.35:
        stand(REF, ref_p, face, "stern", armL=(5, 8), armR=(5, 8))
        return
    if a < 0:
        stand(REF, ref_p, face, "stern", armR=(lerp(20, 170, (a + 0.35) / 0.35), 15), elR=20, armL=(5, 8))
        WD.settle(); hold(FLAG, REF)
        return
    stand(REF, ref_p, face, "stern", armR=(lerp(170, 60, min(1, a / 0.2)), 15), elR=10, armL=(5, 8))
    WD.settle()
    h0 = REF.limbs["R"]["hand"].matrix_world.translation
    u = min(1.0, a / 0.7)
    p = h0.lerp(land, u) + V(0, 0, 2.2 * math.sin(u * math.pi))
    FLAG.location = p if u < 1 else land + V(0, 0, 0.03); FLAG.rotation_euler = (a * 9 * (1 - u), a * 6 * (1 - u), 0)


def bench_squad(t, squish_y=None):
    """four opponents sitting on the bench; a truck passing their spot flattens them"""
    for i, g in enumerate(BENCHG):
        y = -4.5 + 3.0 * i
        if squish_y is not None and squish_y >= y:
            lie(g, BENCH_X + 0.6, y, 90, "flop", arms=(160, 30))
            g.root.scale = (1, 0.22, 1); floor_snap(g)
        else:
            sit_at(g, V(BENCH_X, y, 0.58), 90, "sad" if squish_y is None else "scared", armL=(30, 10), armR=(30, 10))


def run_in(t, t0, t1, y0, y1, x=0.0):
    u = clamp((t - t0) / (t1 - t0))
    p = V(x, lerp(y0, y1, u))
    walk(WR, p, 0, t, "determined", run=True); WD.settle(); hold(FBALL, WR)
    return p


# ================================================================ shots
def s01_spike(t):
    reset(t)
    td = B["td1"]
    if t < td + 0.15:                                                  # touchdown one
        p = run_in(t, 0.0, td + 0.15, GL - 30, GL + 3, x=-3.0)
        for i, d in enumerate(DEF):
            walk(d, p + V(-2 - 2.5 * i, -4 - 2.0 * i), 0, t + i, "determined", run=True)
        throw_flag(t, 99, V(9, GL + 1), V(0, 0, 0), face=270)
        WD.settle()
        if t < 3.6:
            k = ease(clamp(t / 3.6))
            cam(vlerp(V(-28, GL - 48, 16), p + V(-9, -6, 2.4), k), vlerp(V(0, GL - 10, 0), p + V(0, 3, 0.9), k), 22)
        else:
            cam(p + V(-8, -5, 2.0), p + V(0, 3, 0.9), 24)
        return
    p = V(-3.0, GL + 3)
    sp = B["spike"]
    if t < sp:
        stand(WR, p, 210, "smug", armR=(150, 10), elR=20); WD.settle(); hold(FBALL, WR)
    else:
        a = t - sp
        stand(WR, p, 210, "hyped", armR=(lerp(150, 20, min(1, a / 0.12)), 10), elR=10, lean=12 * min(1, a / 0.12))
        FBALL.location = p + V(-0.3, -0.5, 0.12 + max(0, 1.6 * a - 0.0) * math.exp(-a * 3) * abs(math.sin(a * 9))); FBALL.rotation_euler = (a * 8, 0, 0)
        impact(t, sp, p + V(0.3, 0.5, 0.2), 0.8, 0.18)
    for i, d in enumerate(DEF):
        stand(d, p + V(-3 - 2.5 * i, -5 - i), 20, "sad", armL=(5, 8), armR=(5, 8))
    throw_flag(t, B["flag1"], V(6, GL + 1.5), p + V(1.5, -0.5, 0.0), face=250)
    WD.settle()
    if t < B["flag1"] - 0.6:
        cam(p + V(-3.4, -3.0, 1.4), p + V(0, 0.4, 0.8), 26)
    else:
        cam(V(1.0, GL - 3.5, 1.6), V(3.5, GL + 1.2, 1.2), 24)


def s02_flip(t):
    reset(t)
    base = V(0.0, EZB - 0.55)
    c0, f0 = B["climb"], B["flip"]
    if t < c0:
        p = run_in(t, B["s02"], c0, GL - 2, base.y)
    elif t < f0:                                                       # up the post
        u = ease(clamp((t - c0) / (f0 - c0 - 0.15)))
        WR.set_face("hyped")
        WR.pose(base.x, base.y, 0, armL=(170, 10), armR=(150, 10), elL=20, elR=30, legL=-40 * math.sin(t * 14), legR=40 * math.sin(t * 14))
        WR.root.location.z = 3.1 * u; WD.settle(); hold(FBALL, WR)
    else:                                                              # backflip off the crossbar
        a = t - f0
        u = clamp(a / 0.85)
        if u < 1:
            tuck(WR, V(base.x, base.y - 3.0 * u, 3.1 + 1.6 * math.sin(u * math.pi) - 2.0 * u * u + 0.6), 0, rot=TAU * u)
        else:
            arms_up(WR, V(base.x, base.y - 3.0), 180, "hyped", t=t)
    throw_flag(t, B["flag2"], V(7, EZB - 4.5), V(0.8, EZB - 4.0, 0), face=250)
    WD.settle()
    if t < c0:
        cam(V(-6.0, WR.root.location.y - 6.0, 2.0), V(0, WR.root.location.y + 2.0, 1.2), 24)
    elif t < f0 - 0.2:
        cam(V(-5.5, EZB - 6.5, 2.2), V(0, EZB, 2.4), 22)
    elif t < B["flag2"] - 0.4:
        cam(V(-7.5, EZB - 4.5, 2.0), V(0, EZB - 1.8, 2.4), 22)
    else:
        cam(V(-1.0, EZB - 9.5, 1.7), V(4.0, EZB - 4.5, 1.3), 24)


def moto_path(t):
    """sideline run, ramp, over the whole bench, land"""
    j = B["jump"]
    if t < j:
        y = lerp(-17.0, -7.8, clamp((t - B["moto"] - 0.9) / (j - B["moto"] - 0.9)))
        z = 0.0 if y < -10.4 else (y + 10.4) / 2.6 * 1.2
        return V(BENCH_X, y, z), math.radians(-20) if y >= -10.4 else 0.0
    a = t - j
    u = clamp(a / 1.05)
    y = lerp(-7.8, 11.0, u); z = 1.2 + 4.0 * math.sin(u * math.pi) * (1 - 0.3 * u) - 1.2 * u
    if u >= 1:
        y = 11.0 + 2.5 * min(1.0, (a - 1.05) / 0.8)
        z = 0.0
    return V(BENCH_X, y, max(0.0, z)), math.radians(lerp(-20, 15, u)) if u < 1 else math.radians(-25 * math.exp(-(a - 1.05) * 3))


def s03_moto(t):
    reset(t)
    RAMP.location = (RAMP_P.x, RAMP_P.y, 0)
    m0 = B["moto"]
    bench_squad(t)
    for g in BENCHG:
        if t >= B["jump"]:
            g.set_face("shocked")
    if t < m0:
        run_in(t, B["s03"], m0, -24, -17.0, x=BENCH_X + 2.5)
        cam(V(BENCH_X + 9, -26, 2.2), V(BENCH_X + 2, -17, 1.0), 24)
        return
    if t < m0 + 0.9:                                                   # rips it out of the turf
        u = ease(clamp((t - m0) / 0.6))
        MOTO.location = (BENCH_X, -17.0, lerp(-1.3, 0.0, u)); MOTO.rotation_euler = (math.radians(-25 * (1 - u)), 0, 0)
        stand(WR, V(BENCH_X + 0.9, -17.0), 270, "hyped", armL=(90, -20), armR=(90, -20), elL=10, elR=10, lean=-15 + 30 * u)
        for k, o in enumerate(DIRT):
            a = t - m0 - k * 0.02
            if 0 <= a < 1.0:
                ang = k * 0.52
                o.location = V(BENCH_X + math.cos(ang) * 2 * a, -17 + math.sin(ang) * 2 * a, 3.5 * a - 5 * a * a + 0.1)
        WD.settle()
        cam(V(BENCH_X + 6, -22, 1.6), V(BENCH_X, -17, 0.8), 24)
        return
    p, pitch = moto_path(t)
    MOTO.location = p; MOTO.rotation_euler = (pitch, 0, 0)
    WR.set_face("hyped")
    WR.pose(0, 0, 0, crouch=0.0, lean=20, armL=(70, 10), armR=(70, 10), elL=20, elR=20, legL=-75, legR=-75, knL=80, knR=80)
    WD.settle()
    r_ = WR.root; r_.rotation_mode = "XYZ"; r_.rotation_euler = (pitch, 0, 0)
    r_.location = MOTO.matrix_world @ V(0, -0.15, 0.15) if False else p + V(0, -0.1, 0.2)
    WD.settle()
    if t < B["jump"] - 0.1:
        cam(p + V(4.5, -5.5, 1.6), p + V(0, 2, 0.8), 24)
    elif t < B["hfs1"] + 0.2:                                          # over the whole fucking bench
        cam(V(BENCH_X + 7.5, 2.0, 1.1), p + V(0, 0, 0.6), 22, amp=0.05, t=t)
    else:
        cam(V(BENCH_X + 4, 18.5, 1.3), p + V(0, -0.5, 0.7), 26, amp=0.2 if t < B["hfs1"] + 0.9 else 0.0, t=t)


def truck_y(t):
    keys = [(B["s04"], -26.0), (B["crush"], -5.0), (B["cooler"], 7.2), (B["kicker"], 11.2), (B["kicker"] + 1.2, 24.0)]
    if t <= keys[0][0]:
        return keys[0][1]
    for (ta, ya), (tb_, yb) in zip(keys, keys[1:]):
        if t <= tb_:
            return lerp(ya, yb, (t - ta) / (tb_ - ta))
    return keys[-1][1]


def s04_truck(t):
    reset(t)
    y = truck_y(t)
    TRUCK.location = (BENCH_X + 0.3, y, 0.0 + 0.08 * abs(math.sin(t * 13))); TRUCK.rotation_euler = (0, 0, 0)
    front = y + 2.6
    BENCH.scale = (1, 1, 0.3) if front > -6 else (1, 1, 1)
    bench_squad(t, squish_y=front - 1.0)
    if front < COOLER_P.y:
        COOLER.location = (COOLER_P.x, COOLER_P.y, 0)
    else:
        COOLER.location = (COOLER_P.x, COOLER_P.y, 0); COOLER.scale = (1.2, 1.2, 0.15)
        splash(SPL, t, B["cooler"], V(COOLER_P.x, COOLER_P.y, 0.4), 1.2, 6)
    kp = V(BENCH_X + 0.4, 11.2)
    if front < kp.y:
        stand(KICKER, kp, 180, "smug" if t < B["cooler"] else "scared", armL=(5, 8), armR=(5, 8))
    else:
        lie(KICKER, kp.x, kp.y, 180, "flop", arms=(160, 30)); KICKER.root.scale = (1, 0.2, 1); floor_snap(KICKER)
        impact(t, B["kicker"], kp + V(0, 0, 0.5), 1.4, 0.25)
    # WR on the roof
    arms_up(WR, V(BENCH_X + 0.3, y - 0.5), 0, "hyped", t=t, z=3.65 + 0.08 * abs(math.sin(t * 13)))
    throw_flag(t, B["flag3"], V(BENCH_X + 7, 16.0), V(BENCH_X + 3.0, 18.5, 0), face=250)
    WD.settle()
    sh = 0.12 if B["crush"] <= t < B["kicker"] + 0.6 else (0.25 if t >= B["wtf"] else 0.0)
    if t < B["crush"] - 0.4:
        cam(V(BENCH_X + 6.5, -2, 1.6), V(BENCH_X, y + 2, 1.8), 22)
    elif t < B["flag3"] - 0.4:
        cam(V(BENCH_X + 5.5, y + 8.0, 1.3), V(BENCH_X, y + 2.5, 1.3), 20, amp=sh, t=t)
    else:
        cam(V(BENCH_X + 7, 7, 2.0), V(BENCH_X + 1, 13, 1.0), 22, amp=sh, t=t)


def s05_cannon(t):
    reset(t)
    CANNON.location = (CANNON_P.x, CANNON_P.y, 0)
    c0, fi, hit = B["climbs"], B["fires"], B["fires"] + 0.6
    JHOLE.location = (0, -3000, -500)
    if t < c0 + 0.5:
        p = V(CANNON_P.x - 1.2, CANNON_P.y - 1.0)
        if t < c0:
            run_in(t, B["s05"], c0, GL - 6, p.y, x=p.x)
        else:
            stand(WR, p + V(0.6 * clamp((t - c0) / 0.5), 0.8 * clamp((t - c0) / 0.5)), 30, "hyped", armL=(160, 10), armR=(160, 10))
            WR.root.location.z = 1.4 * clamp((t - c0) / 0.5)
    elif t < fi:
        pass                                                           # he's in the barrel
    elif t < hit:
        u = (t - fi) / (hit - fi)
        p = MUZZLE.lerp(V(JT.x, JT.y - 0.4, JT.z), u) + V(0, 0, 3.5 * math.sin(u * math.pi))
        tuck(WR, p, 0, rot=-TAU * 2 * u)
    else:
        JHOLE.location = (JT.x, JT.y - 0.05, JT.z)
        if t >= B["fine"] - 0.2:                                       # he's fine
            arms_up(WR, V(JT.x, JT.y - 0.3), 180, "hyped", t=t, z=JT.z - 1.0)
        for k, o in enumerate(SPARK):
            a = t - hit - k * 0.03
            if 0 <= a < 1.2:
                ang = k * 0.45
                o.location = V(JT.x + math.cos(ang) * 3 * a, JT.y - 0.5 - 2 * a, JT.z + math.sin(ang) * 3 * a - 4 * a * a)
        impact(t, hit, V(JT.x, JT.y - 0.5, JT.z), 2.5, 0.3)
    if t >= fi:
        puffs(t, fi, MUZZLE, n=10, spread=1.2, life=1.4, size=1.6)
        impact(t, fi, MUZZLE, 1.6, 0.2)
    WD.settle()
    if t < fi - 0.3:
        cam(V(CANNON_P.x - 7, CANNON_P.y - 9, 2.2), V(CANNON_P.x, CANNON_P.y + 2, 2.5), 22)
    elif t < hit + 0.8:
        cam(V(CANNON_P.x - 12, CANNON_P.y - 10, 3.0), V(JT.x, JT.y - 6, 7.0), 20, amp=0.15 if t >= hit else 0.0, t=t)
    else:
        cam(V(JT.x - 4.5, JT.y - 9.0, JT.z - 1.5), V(JT.x, JT.y, JT.z - 0.2), 26, amp=0.06 if t >= B["fine"] else 0.0, t=t)


def s06_rocket(t):
    reset(t)
    b0, l0, mn = B["builds"], B["launch"], B["moon"]
    if t < mn:                                                          # build it on the fifty, light it up
        g = ease(clamp((t - b0) / 1.0))
        ROCKET.location = (0, 0, 0); ROCKET.scale = (1, 1, max(0.02, g)); ROCKET.rotation_euler = (0, 0, 0)
        if t < l0:
            stand(WR, V(2.6, -1.5), 300, "hyped", armR=(100, 30) if t < b0 + 1.0 else (160, 10), elR=40, armL=(40, 10))
            for k, o in enumerate(SPARK[:6]):
                if b0 <= t < b0 + 1.0:
                    o.location = V(1.1 * math.cos(t * 9 + k), 1.1 * math.sin(t * 9 + k), 1 + 7 * g * ((k * 0.37 + t) % 1))
            WD.settle()
            cam(V(8, -12, 3.0), V(0, 0, 4.0), 22)
        else:
            a = t - l0
            ROCKET.location = (0, 0, 2.5 * a * a)
            FLAME.location = (0, 0, 2.5 * a * a - 0.6); FLAME.scale = (1.0, 1.0, 2.0 + 0.4 * math.sin(t * 40))
            puffs(t, l0, V(0, 0, 0.3), n=16, spread=3.0, life=2.2, size=2.6)
            WD.settle()
            cam(V(10, -16, 2.0), V(0, 0, 4.0 + 2.5 * a * a * 0.8), 20, amp=0.15, t=t)
        return
    sky(True)                                                           # THE MOON
    ROCKET.location = (MOON.x - 6, MOON.y + 6, 0); ROCKET.scale = (1, 1, 1)
    sp, rf, fl = B["moonspike"], B["refup"], B["flag5"]
    wp = V(MOON.x, MOON.y)
    if t < sp:
        stand(WR, wp, 200, "smug", armR=(150, 10), elR=20); WD.settle(); hold(FBALL, WR)
    else:
        a = t - sp
        stand(WR, wp, 200, "hyped", armR=(lerp(150, 20, min(1, a / 0.12)), 10), elR=10, lean=12 * min(1, a / 0.12))
        FBALL.location = wp + V(-0.4, -0.4, 0.12 + 1.2 * a * math.exp(-a * 0.8)); FBALL.rotation_euler = (a * 3, 0, 0)    # low gravity
        impact(t, sp, wp + V(-0.4, -0.4, 0.2), 0.8, 0.2)
        MFLAG.location = (MOON.x + 2.5, MOON.y + 2.0, 0)
    if t >= rf:                                                          # the ref floats down from orbit
        u = clamp((t - rf) / 1.4)
        rp = V(MOON.x - 3.0, MOON.y - 1.5)
        throw_flag(t, fl, rp, wp + V(0.8, -0.6, 0.0), face=60)
        REF.root.location.z = 12.0 * (1 - ease(u))
        if t >= B["exc"]:
            REF.set_face("stern"); REF.pose(rp.x, rp.y, 60, armR=(90, 0), elR=0, armL=(5, 8))
    WD.settle()
    if t < rf:
        cam(wp + V(-4.0, -5.5, 1.8), wp + V(0, 0.5, 1.2), 24)
    elif t < fl + 0.8:
        cam(wp + V(-5.5, -6.5, 1.9), wp + V(-1.5, 0, 1.6), 24)
    else:
        cam(V(MOON.x - 1.2, MOON.y - 7.5, 1.6), V(MOON.x - 1.2, MOON.y, 1.3), 24, amp=0.08 if t >= B["exc"] else 0.0, t=t)


def s07_goose(t):
    reset(t)
    hk, wk = B["honk"], B["walk"]
    ez = V(0, GL + 4.0)
    if t < hk:
        u = clamp((t - B["s07"]) / (hk - B["s07"] - 0.3))
        waddle(GOOSE, t, ez.x, lerp(GL - 5, ez.y, u), 0, 1.3, 1.25)
    elif t < wk:
        waddle(GOOSE, t, ez.x, ez.y, 0, 0.0, 1.25, honk=(t - hk) < 0.8)
    else:
        u = clamp((t - wk) / 3.0)
        waddle(GOOSE, t, ez.x + 4.0 * u, ez.y, 90, 1.0, 1.25)
    WD.settle()
    if t < wk:
        FBALL.location = GOOSE.matrix_world @ V(0.22, 0.25, 0.55); FBALL.rotation_euler = (0.3, 0, 0)
    else:
        FBALL.location = ez + V(0, 0.3, 0.12)
    REF.set_face("smug" if t >= hk + 0.6 else "stern")
    REF.pose(ez.x - 3.5, ez.y + 1.5, 120, armL=(60, -40), armR=(60, -40), elL=110, elR=110, head=10 * math.sin(t * 6) if t >= hk + 0.6 else 0)
    WD.settle()
    gp = GOOSE.location
    if t < B["hfs2"]:
        cam(V(gp.x + 3.2, gp.y - 4.6, 1.3), V(gp.x - 0.6, gp.y, 0.7), 24)
    else:
        u = ease(clamp((t - B["hfs2"]) / 1.4))
        cam(vlerp(V(gp.x + 3.2, gp.y - 4.6, 1.3), V(gp.x + 1.2, gp.y - 1.8, 0.8), u), V(gp.x, gp.y, 0.7), 26)


SHOTS = [
    ("s01_spike", 0.0, B["s02"], s01_spike, False),
    ("s02_flip", B["s02"], B["s03"], s02_flip, False),
    ("s03_moto", B["s03"], B["s04"], s03_moto, False),
    ("s04_truck", B["s04"], B["s05"], s04_truck, False),
    ("s05_cannon", B["s05"], B["s06"], s05_cannon, False),
    ("s06_rocket", B["s06"], B["s07"], s06_rocket, False),
    ("s07_goose", B["s07"], DUR, s07_goose, False),
]
if os.environ.get("CAMOVR"):
    _c = [float(v) for v in os.environ["CAMOVR"].split(",")]
    SHOTS = [(n, a_, b_, (lambda f: (lambda t: (f(t), cam(V(*_c[:3]), V(*_c[3:6]), _c[6]))))(fn), st) for n, a_, b_, fn, st in SHOTS]
if __name__ == "__main__":
    run(SHOTS, DUR)
