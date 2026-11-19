"""Ep25: What if you had to finish 18 holes no matter what?  First toon-style episode (kit/toon.py: cel paint + ink
outlines).  A golf hole: tee box, striped fairway, a lake, a cart path, a bunker lip, a picnic, a green.
Gary (pink polo, visor), the goose (used as a driver), a golf cart, a family of four -> four ghost caddies.
python3 scene.py chunk|multi|times|plan ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="street", style=os.environ.get("STYLE_EP", "diorama"))
from goof import *
import street as STR
from goose import goose_template, hero_goose, waddle
import world as WD
from mathutils import Matrix, Euler
import random as _rnd
TAU = 2 * math.pi

TM = json.load(open(os.path.join(HERE, "timing.json")))
DUR = TM[-1]["end"] + 0.6
B = json.load(open(os.path.join(HERE, "beats.json")))
WD.CAM.data.clip_end = 3000
WD.ball.hide_render = True
for _c in WD.ball.children_recursive:                    # the kit basketball's seam rings sat on the tee as a "dome"
    _c.hide_render = True; _c.hide_viewport = True
WD.ball.location = (0, -3000, -500)
ST = "slab"
_R = _rnd.Random(25)
SC = bpy.context.scene
SC.view_settings.exposure = float(os.environ.get("EXPO", "0.0"))   # the farm defaults EEVEE to +0.35: pin it
wn = SC.world.node_tree.nodes["Background"]
wn.inputs[0].default_value = (0.42, 0.68, 0.95, 1); wn.inputs[1].default_value = float(os.environ.get("WSTR", "0.6"))
_wt = SC.world.node_tree                                     # the sky the camera sees stays bright; the light it casts is soft
_bg2 = _wt.nodes.new("ShaderNodeBackground"); _bg2.inputs[0].default_value = (0.45, 0.72, 1.0, 1); _bg2.inputs[1].default_value = 1.0
_lp = _wt.nodes.new("ShaderNodeLightPath"); _mx = _wt.nodes.new("ShaderNodeMixShader")
_wo = next(n for n in _wt.nodes if n.type == "OUTPUT_WORLD")
_wt.links.new(_lp.outputs["Is Camera Ray"], _mx.inputs[0]); _wt.links.new(wn.outputs[0], _mx.inputs[1]); _wt.links.new(_bg2.outputs[0], _mx.inputs[2])
_wt.links.new(_mx.outputs[0], _wo.inputs["Surface"])
if os.environ.get("LOOK"):
    SC.view_settings.view_transform = "AgX"; SC.view_settings.look = os.environ["LOOK"]


def V(x, y, z=0.0):
    return Vector((x, y, z))


def M(name, col, gloss=False):
    return smat(name, col, ST, gloss=gloss)


INK = M("ink", (0.02, 0.02, 0.025)); WHT = M("white", (0.96, 0.96, 0.96))
bpy.ops.object.light_add(type="SUN", location=(0, 0, 60))
SUN = bpy.context.object; SUN.data.energy = float(os.environ.get("SUNE", "3.0")); SUN.data.color = (1.0, 0.94, 0.84); SUN.data.angle = math.radians(3)
SUN.rotation_euler = (math.radians(45), 0, math.radians(35))
bpy.ops.object.light_add(type="SUN", location=(0, 0, 60))                       # shadowless fill: faces never go grey
FILL = bpy.context.object; FILL.data.energy = float(os.environ.get("FILLE", "2.0")); FILL.data.color = (1.0, 0.95, 0.9)
FILL.data.use_shadow = False; FILL.rotation_euler = (math.radians(55), 0, math.radians(150))
bpy.ops.object.light_add(type="SUN", location=(0, 0, 60))                       # second fill from +x (the face-on tee camera)
FILL2 = bpy.context.object; FILL2.data.energy = float(os.environ.get("FILL2E", "1.8")); FILL2.data.color = (1.0, 0.96, 0.92)
FILL2.data.use_shadow = False; FILL2.rotation_euler = (math.radians(60), 0, math.radians(90))

# ================================================================ the hole (target line = +y)
TEE = V(0, 0)
LAKE = V(6, 70); LAKE_R = 9.0
CART0 = V(16.5, 62)                                   # cart parked on the path beside the lake
# the cart's run: parked at CART0, floors it at "go", 45 m/s, hits the ramp top exactly at "launch"
T_GO = B.get("go", 24.45); T_LAUNCH = B.get("launch", 30.62); T_LAND = B.get("land", 33.4)
VMAX, ACC = 45.0, 75.0


def cart_dist(t):
    a = max(0.0, t - T_GO); ta = VMAX / ACC
    return 0.5 * ACC * a * a if a < ta else 0.5 * ACC * ta * ta + VMAX * (a - ta)


RAMP_TOP_Y = CART0.y + cart_dist(T_LAUNCH)
LIP = V(16.5, RAMP_TOP_Y - 2.0)                       # bunker lip (launch ramp) on the cart path
PICNIC = V(16.5, RAMP_TOP_Y + 38.0)
GREEN = V(-4, PICNIC.y + 34); CUP = GREEN + V(2.5, 3.0)
G_PUTT = CUP + V(-1.2, -17.5)                          # sixty feet out

gb = STR.Batch("ground")
gb.box((900, 900, 0.2), (0, 100, -0.1), M("rough", (0.27, 0.55, 0.2)))
FW1, FW2 = M("fw1", (0.42, 0.74, 0.3)), M("fw2", (0.36, 0.67, 0.26))
for k in range(int((GREEN.y + 40) / 10) + 3):        # mowing stripes down the fairway
    gb.box((34, 10.0, 0.02), (6, -20 + k * 10 + 5, 0.005), FW1 if k % 2 else FW2)
gb.box((7, 7, 0.06), (0, 0.5, 0.03), M("teebox", (0.5, 0.82, 0.38)))
PATHM = M("path", (0.78, 0.76, 0.72))
gb.box((2.6, LIP.y - CART0.y + 12, 0.03), (CART0.x, (LIP.y + CART0.y) / 2 - 4, 0.012), PATHM)
GROUND = gb.done()
# the diorama: faceted round trees, layered pines, rocks, bushes, rolling hills behind
tb = STR.Batch("trees")
TRK = M("trunk", (0.48, 0.32, 0.2))
LV = [M("leaf1", (0.42, 0.72, 0.22)), M("leaf2", (0.3, 0.6, 0.2)), M("leaf3", (0.55, 0.78, 0.25))]
PN = [M("pine1", (0.12, 0.42, 0.24)), M("pine2", (0.16, 0.5, 0.28))]
ROCK = [M("rock1", (0.62, 0.63, 0.66)), M("rock2", (0.52, 0.53, 0.57))]
BUSH = [M("bush1", (0.3, 0.62, 0.22)), M("bush2", (0.4, 0.7, 0.25))]


def round_tree(b, x, y, h):
    b.cyl(0.32 * h / 6, h * 0.5, (x, y, h * 0.25), TRK, seg=6)
    b.ico(h * 0.36, (x, y, h * 0.62), LV[int(x * 7 + y) % 3], sz=(1, 1, 0.9))


def pine(b, x, y, h):
    b.cyl(0.25 * h / 7, h * 0.25, (x, y, h * 0.12), TRK, seg=6)
    for j in range(3):                                   # three stacked tiers like the reference
        r = h * (0.3 - 0.07 * j); zc = h * (0.32 + 0.2 * j)
        b.cyl(r, h * 0.3, (x, y, zc), PN[(j + int(y)) % 2], seg=7, r2=r * 0.25)


for k in range(150):
    side = -1 if k % 2 else 1
    x = 6 + side * _R.uniform(22, 70); y = _R.uniform(-40, GREEN.y + 80)
    h = _R.uniform(5, 10)
    (pine if _R.random() < 0.45 else round_tree)(tb, x, y, h)
for k in range(int((LIP.y - CART0.y) / 9)):           # a row along the cart path: speed reads at 200 mph
    y = CART0.y + 6 + k * 9 + _R.uniform(-1.5, 1.5)
    (pine if k % 3 == 0 else round_tree)(tb, 24.0, y, _R.uniform(4.5, 7))
for k in range(26):                                   # trees framing the tee box
    a = _R.uniform(0, TAU); r = _R.uniform(12, 22)
    x, y = TEE.x + math.cos(a) * r, TEE.y - 6 + math.sin(a) * r * 0.6
    if abs(x) < 9 and y > -6:
        continue
    (pine if k % 2 else round_tree)(tb, x, y, _R.uniform(5, 8))
tb.done()
rb = STR.Batch("rocks")
for k in range(90):
    side = -1 if k % 2 else 1
    x = 6 + side * _R.uniform(16, 40); y = _R.uniform(-20, GREEN.y + 40)
    if 20 < x < 27 and CART0.y - 5 < y < LIP.y + 5:
        continue
    r = _R.uniform(0.4, 1.3)
    if k % 3:
        rb.ico(r, (x, y, r * 0.35), ROCK[k % 2], sz=(1.2, 1.0, 0.75))
    else:
        rb.ico(r * 0.8, (x, y, r * 0.3), BUSH[k % 2], sz=(1.2, 1.1, 0.8))
for k in range(14):                                   # rocks and bushes near the tee (the reference shot)
    a = _R.uniform(0, TAU); r = _R.uniform(6, 11)
    x, y = TEE.x + math.cos(a) * r, TEE.y + math.sin(a) * r
    if abs(y) < 5 and abs(x) < 5:
        continue
    rr = _R.uniform(0.35, 0.8)
    rb.ico(rr, (x, y, rr * 0.35), (ROCK if k % 2 else BUSH)[k % 2], sz=(1.2, 1.0, 0.75))
rb.done()
hb = STR.Batch("hills")
HL = [M("hill1", (0.36, 0.62, 0.3)), M("hill2", (0.3, 0.55, 0.28)), M("hill3", (0.42, 0.68, 0.34))]
for k in range(14):
    x = -160 + k * 26 + _R.uniform(-8, 8); y = GREEN.y + _R.uniform(110, 170)
    hb.ico(_R.uniform(40, 70), (x, y, -12), HL[k % 3], sz=(1.4, 1.0, 0.75))
for side in (-1, 1):
    for k in range(10):
        y = -40 + k * 55; x = 6 + side * _R.uniform(120, 150)
        hb.ico(_R.uniform(40, 60), (x, y, -14), HL[k % 3], sz=(1.0, 1.4, 0.7))
hb.done()
cb = STR.Batch("clouds"); CLOUDM = STR.glow("cloudm", (1.0, 1.0, 1.0), 1.0)
for k in range(12):
    cx, cy, cz = _R.uniform(-120, 140), _R.uniform(40, GREEN.y + 160), _R.uniform(110, 140)
    for j in range(4):
        cb.ico(_R.uniform(4, 7), (cx + j * 5, cy + _R.uniform(-2, 2), cz + _R.uniform(-1, 1.5)), CLOUDM, sz=(1.3, 1, 0.7))
CLOUDS = cb.done(); CLOUDS.visible_shadow = False
# the lake: mud bed under a water disc that shrinks as Gary drinks it
lb = STR.Batch("lakebed"); lb.cyl(LAKE_R + 0.6, 0.04, (LAKE.x, LAKE.y, 0.03), M("mud", (0.42, 0.3, 0.18)), seg=40)
lb.cyl(LAKE_R + 0.9, 0.03, (LAKE.x, LAKE.y, 0.02), M("bank", (0.55, 0.45, 0.28)), seg=40); lb.done()
WATER = cyl(LAKE_R, 0.05, (LAKE.x, LAKE.y, 0.07), M("water", (0.18, 0.52, 0.9)), None, verts=40)
# bunker + launch lip
bb = STR.Batch("bunker"); SAND = M("sand", (0.93, 0.83, 0.58))
bb.cyl(5.5, 0.04, (LIP.x - 3.0, LIP.y - 2.0, 0.03), SAND, seg=24)
bb.box((3.0, 4.2, 0.2), (LIP.x, LIP.y, 0.6), SAND, rx=math.radians(16))
bb.box((3.0, 1.4, 1.15), (LIP.x, LIP.y + 2.05, 0.58), SAND)
bb.done()
RAMP_TOP = V(LIP.x, LIP.y + 2.0, 1.2)
# picnic blanket (red/white check) + basket
pb = STR.Batch("picnic")
RED, CHK = M("chk_r", (0.88, 0.14, 0.14)), M("chk_w", (0.97, 0.95, 0.92))
for i in range(6):
    for j in range(6):
        pb.box((0.5, 0.5, 0.02), (PICNIC.x - 1.25 + i * 0.5, PICNIC.y - 1.25 + j * 0.5, 0.02), RED if (i + j) % 2 else CHK)
pb.box((0.5, 0.35, 0.3), (PICNIC.x + 0.8, PICNIC.y + 0.9, 0.17), M("basket", (0.7, 0.5, 0.25)))
pb.done()
# the green, cup, flag
grb = STR.Batch("green")
grb.cyl(9.5, 0.03, (GREEN.x, GREEN.y, 0.02), M("green", (0.5, 0.86, 0.38)), seg=48)
GREENO = grb.done()
CUP_R, CUP_D = 0.11, 0.14


def _cut_hole(o, c, r, depth=1.0):
    """a real hole: boolean the cup out of the ground + green so the ball can actually drop in"""
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=(c.x, c.y, 0), vertices=24)
    cutter = bpy.context.object
    md = o.modifiers.new("cup", "BOOLEAN"); md.object = cutter; md.solver = "EXACT"
    try:
        md.use_self = True
    except Exception:
        pass
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.remove(md); o.data = me
    bpy.data.objects.remove(cutter, do_unlink=True)


_cut_hole(GREENO, CUP, CUP_R)
_cut_hole(GROUND, CUP, CUP_R)
LINERM = M("cupliner", (0.16, 0.13, 0.1)); CUPDARK = M("cupdark", (0.06, 0.05, 0.04))
bpy.ops.mesh.primitive_cylinder_add(radius=CUP_R, depth=CUP_D, location=(CUP.x, CUP.y, 0.035 - CUP_D / 2), vertices=24, end_fill_type="NOTHING")
LINER = bpy.context.object; LINER.data.materials.append(LINERM)
for poly in LINER.data.polygons:
    poly.use_smooth = True
fb_ = STR.Batch("cupbottom"); fb_.cyl(CUP_R, 0.02, (CUP.x, CUP.y, 0.035 - CUP_D), CUPDARK, seg=24)
fb_.cyl(0.025, 2.4, (CUP.x, CUP.y, 0.035 - CUP_D + 1.2), WHT, seg=8)                       # the pin sits in the cup
fb_.box((0.02, 0.75, 0.48), (CUP.x, CUP.y + 0.38, 2.05), M("flag", (0.95, 0.15, 0.15)))
fb_.done()

# ================================================================ props
GBALL = sphere(0.06, (0, -3000, -500), M("ballw", (0.99, 0.99, 0.99)), None, seg=16)
for _p in GBALL.data.polygons:
    _p.use_smooth = True
GBALL["noink"] = 1
TEEPEG = cyl(0.012, 0.06, (TEE.x, TEE.y, 0.03), M("peg", (0.95, 0.8, 0.2)), None, verts=6)
SHAFT = M("shaft", (0.55, 0.57, 0.62), gloss=True); HEADM = M("clubhead", (0.14, 0.14, 0.18), gloss=True)


GRIPM = M("grip", (0.06, 0.06, 0.07))


def club(name, L=0.86, head=(0.12, 0.06, 0.06)):
    """club along -z from the grip (origin), head at the end pointing +y"""
    b = STR.Batch(name); b.cyl(0.017, L, (0, 0, -L / 2), SHAFT, seg=8)
    b.cyl(0.026, 0.22, (0, 0, -0.11), GRIPM, seg=8)
    b.box(head, (0, 0.04, -L), HEADM)
    o = b.done(); o["noink"] = 1
    return o


DRIVER = club("driver", 0.95, (0.15, 0.1, 0.09))
STUB = STR.Batch("stub"); STUB.cyl(0.017, 0.4, (0, 0, -0.2), SHAFT, seg=8); STUB.cyl(0.026, 0.22, (0, 0, -0.11), GRIPM, seg=8); STUB = STUB.done(); STUB["noink"] = 1
SNAP = STR.Batch("snap"); SNAP.cyl(0.017, 0.5, (0, 0, 0.25), SHAFT, seg=8); SNAP.box((0.15, 0.1, 0.09), (0, 0.04, 0.0), HEADM); SNAP = SNAP.done()
PUTTER = club("putter", 0.78, (0.12, 0.03, 0.035))
STRAW = STR.Batch("straw"); SR = M("straw_r", (0.95, 0.3, 0.45)); SW_ = M("straw_w", (0.98, 0.95, 0.95))
for k in range(10):
    STRAW.cyl(0.045, 0.25, (0, 0, -0.125 - k * 0.25), SR if k % 2 else SW_, seg=8)
STRAW = STRAW.done()                                    # 2.5 m giant straw along -z from the mouth end
PEE = []                                                # steam puffs at the gas cap
STEAMM = STR.glow("steam", (1.0, 0.92, 0.35), 1.2, alpha=0.7)
for k in range(8):
    o = ico(f"steam{k}", 0.12, (0, -3000, -500), STEAMM, None, 1); o.visible_shadow = False; PEE.append(o)
FIREM = STR.glow("fire", (1.0, 0.55, 0.1), 6.0); FIRE2 = STR.glow("fire2", (1.0, 0.9, 0.3), 6.0)
FIRE = [ico(f"fire{k}", 0.18, (0, -3000, -500), FIREM if k % 2 else FIRE2, None, 1) for k in range(10)]
for o in FIRE:
    o.visible_shadow = False
SPLASH = []
SPLM = M("splash", (0.6, 0.85, 1.0))
for k in range(16):
    a = k / 16 * TAU
    o = ico(f"spl{k}", 0.16, (0, -3000, -500), SPLM, None, 1); SPLASH.append((o, V(math.cos(a) * 2.2, math.sin(a) * 2.2, 6 + 2 * (k % 3))))
DUST = [ico(f"dust{k}", 0.4, (0, -3000, -500), STR.glow("dustm", (0.97, 0.94, 0.86), 0.9, alpha=0.22), None, 2) for k in range(12)]
for o in DUST:
    o.visible_shadow = False
POWM = STR.glow("pow", (1.0, 0.95, 0.4), 5.0, alpha=0.9)
POW = ico("powburst", 0.3, (0, -3000, -500), POWM, None, 1)
STARS = [ico(f"star{k}", 0.06, (0, -3000, -500), STR.glow("starm", (1.0, 0.9, 0.2), 4.0), None, 1) for k in range(3)]
TRAIL = [ico(f"trail{k}", 0.05, (0, -3000, -500), STR.glow("trailm", (1.0, 1.0, 1.0), 2.0, alpha=0.8), None, 1) for k in range(10)]
RINGS = STR.honk_rings("honk", 3)

# the golf cart: white tub, tan bench, roof on posts, gas cap at the back. Faces +y.
CART = empty("cart")
cb_ = STR.Batch("cartbody")
CW = M("cartw", (0.95, 0.95, 0.93)); CT = M("cartseat", (0.8, 0.62, 0.38)); TIRE = M("tire", (0.08, 0.08, 0.09))
cb_.box((1.25, 2.4, 0.42), (0, 0, 0.45), CW)
cb_.box((1.25, 0.7, 0.45), (0, 0.95, 0.85), CW)                          # front cowl
cb_.box((1.15, 0.55, 0.14), (0, -0.25, 0.73), CT); cb_.box((1.15, 0.12, 0.5), (0, -0.55, 1.0), CT)   # bench + back
for sx in (-1, 1):
    for sy in (-1, 1):
        cb_.cyl(0.24, 0.18, (sx * 0.62, sy * 0.8, 0.24), TIRE, seg=12, rot=(0, math.pi / 2, 0))
        cb_.cyl(0.025, 1.3, (sx * 0.55, sy * 0.55 + (0.1 if sy > 0 else -0.2), 1.6), CW, seg=6)
cb_.box((1.3, 1.6, 0.06), (0, -0.05, 2.25), CW)
cb_.cyl(0.07, 0.06, (0.38, -1.2, 0.6), M("gascap", (0.2, 0.2, 0.22)), seg=8, rot=(math.pi / 2, 0, 0))
cb_.cyl(0.035, 0.38, (0, 0.85, 1.12), INK, seg=6, rot=(math.radians(-30), 0, 0))   # steering column
cb_.cyl(0.16, 0.03, (0, 0.75, 1.3), INK, seg=12, rot=(math.radians(-30), 0, 0))    # wheel
CARTB = cb_.done(); CARTB.parent = CART
CART.location = (0, -3000, 0)
SEAT_LOCAL = V(0.25, -0.2, 0.86)                                         # driver's seat (right side)
CAP_LOCAL = V(0.38, -1.25, 0.6)

# ================================================================ cast
FACES = ("determined", "shocked", "hyped", "smug", "flop", "sad", "scared", "stern", "bored")
from blocky import blockify


def BG(name, h, kit, look, faces):
    g = Goof(name, h, kit, look, faces=faces)
    if WORLD_CFG.get("style") == "diorama":
        blockify(g, kit, look)
    return g


gary = BG("gary", 1.8, dict(jersey=(0.96, 0.5, 0.72), sleeves=True, trim=(0.98, 0.98, 0.98), pants=(0.93, 0.9, 0.82), shoes=(0.98, 0.98, 0.98)),
            dict(skin=(0.96, 0.78, 0.64), hair=(0.85, 0.65, 0.3), hair_style="short", visor=(0.12, 0.42, 0.26), build=1.15), FACES)
FAM = [
    BG("dad", 1.85, dict(jersey=(0.25, 0.5, 0.85), sleeves=True, shorts=(0.85, 0.75, 0.55), shoes=(0.4, 0.3, 0.2)),
         dict(skin=(0.75, 0.55, 0.4), hair=(0.15, 0.1, 0.06), hair_style="short", beard=(0.15, 0.1, 0.06), beard_style="full", build=1.2), ("neutral", "shocked", "scared")),
    BG("mom", 1.72, dict(jersey=(0.98, 0.82, 0.25), sleeves=True, pants=(0.3, 0.35, 0.55), shoes=(0.95, 0.95, 0.95)),
         dict(skin=(0.75, 0.55, 0.4), hair=(0.35, 0.18, 0.08), hair_style="ponytail", female=True), ("neutral", "shocked", "scared")),
    BG("kid1", 1.2, dict(jersey=(0.3, 0.75, 0.4), sleeves=False, shorts=(0.2, 0.25, 0.4), shoes=(0.95, 0.3, 0.3)),
         dict(skin=(0.75, 0.55, 0.4), hair=(0.15, 0.1, 0.06), hair_style="afro"), ("neutral", "shocked", "scared")),
    BG("kid2", 1.1, dict(jersey=(0.75, 0.4, 0.85), sleeves=False, shorts=(0.95, 0.6, 0.7), shoes=(0.95, 0.95, 0.95)),
         dict(skin=(0.75, 0.55, 0.4), hair=(0.35, 0.18, 0.08), hair_style="bun", female=True), ("neutral", "shocked", "scared")),
]
FAM_SPOTS = [(V(-0.75, 0.5), 120), (V(0.75, 0.55), 240), (V(-0.55, -0.7), 30), (V(0.55, -0.75), -30)]
PEOPLE = [gary] + FAM
GT = goose_template("goose_tpl")
GOOSE = hero_goose(GT, "goose")
GHOSTS = []
for k, s_ in enumerate((1.25, 1.15, 0.85, 0.8)):
    gh = STR.ghost(f"ghost{k}")
    for sx in (-1, 1):                                   # angry brows
        br = cube((0.16, 0.03, 0.04), (sx * 0.14, 0.4, 0.93), INK, gh); br.rotation_euler = (0, math.radians(22 * sx), 0)
    gh["s"] = s_; GHOSTS.append(gh)
BAGS = []
for k, c in enumerate([(0.85, 0.15, 0.15), (0.15, 0.35, 0.8), (0.95, 0.75, 0.15), (0.2, 0.6, 0.3)]):
    b = STR.Batch(f"bag{k}"); b.cyl(0.16, 0.85, (0, 0, 0.42), M(f"bag{k}", c), seg=10); b.cyl(0.17, 0.08, (0, 0, 0.8), WHT, seg=10)
    for j in range(3):
        b.cyl(0.015, 0.35, (-0.06 + j * 0.06, 0, 0.98), SHAFT, seg=5); b.box((0.08, 0.05, 0.05), (-0.06 + j * 0.06, 0.03, 1.15), HEADM)
    BAGS.append(b.done())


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


def arc(p0, p1, u, h):
    return p0.lerp(p1, u) + V(0, 0, 4 * h * u * (1 - u))


def floor_snap(g, z=0.0):
    WD.settle()
    lo = min((ob.matrix_world @ Vector(c)).z for ob in g.root.children_recursive if ob.type == "MESH" and ob.visible_get() for c in ob.bound_box)
    g.root.location.z += z - lo
    WD.settle()


def lie(g, x, y, face, ex="flop", arms=(10, 70), legs=(0, 0)):
    """flat on the back, feet toward `face`"""
    g.set_face(ex)
    g.pose(0, 0, 0, armL=arms, armR=arms, elL=10, elR=10, legL=legs[0], legR=legs[1], knL=10, knR=10)
    g._z = 1.0
    r = g.root; r.rotation_mode = "XYZ"
    r.rotation_euler = Euler((-math.pi / 2 * 0.985, 0, -math.radians(face)), "XYZ")
    r.location = (x, y, 0)
    floor_snap(g, 0.0)


def hold(o, g, side="R", off=(0, 0, -0.02), rot=(0, 0, 0)):
    WD.settle()
    o.matrix_world = g.limbs[side]["hand"].matrix_world @ Matrix.Translation(off) @ Euler(rot).to_matrix().to_4x4()


def grip(o, g, k=0.0, hinge=0.55, goose=False, aim=None, L=0.95, zmin=0.035):
    """both hands on it: grip at the midpoint of the hands. Near address/impact (|k| small) the head is aimed at `aim`
    (the ball); elsewhere it runs along the arms with a wrist hinge. The head never goes below the grass."""
    WD.settle()
    hL = g.limbs["L"]["hand"].matrix_world.translation; hR = g.limbs["R"]["hand"].matrix_world.translation
    gp_ = (hL + hR) / 2
    sh = (g.limbs["L"]["sh"].matrix_world.translation + g.limbs["R"]["sh"].matrix_world.translation) / 2
    d = (gp_ - sh).normalized()
    d = (d + V(0, 0, -hinge * (1 - abs(k)))).normalized()
    stretch = 1.0
    if aim is not None:
        da = (aim - gp_).normalized()
        w = clamp(1 - abs(k) / 0.45); w = w * w * (3 - 2 * w)
        d = (d * (1 - w) + da * w).normalized()
        stretch = lerp(1.0, (aim - gp_).length / L, w)                    # the head lands exactly behind the ball
    L = L * stretch
    if gp_.z + d.z * L < zmin:                                           # clamp: the head skims the grass instead of sinking
        h = V(d.x, d.y, 0)
        h = h.normalized() if h.length > 1e-4 else V(0, 1, 0)
        dz = max(-1.0, min(1.0, (zmin - gp_.z) / L))
        d = h * math.sqrt(1 - dz * dz) + V(0, 0, dz)
    q = d.to_track_quat("-Z", "Y")
    if goose:
        o.matrix_world = Matrix.Translation(gp_) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((0.72, 0.72, 0.72, 1)) @ \
            Euler((math.atan2(0.36, 0.58), 0, 0)).to_matrix().to_4x4() @ Matrix.Translation(-GOOSE_NECK)
    else:
        o.matrix_world = Matrix.Translation(gp_ + d * 0.03) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, stretch, 1))


def arms_to(g, G):
    """two-arm aim IK: point both straight arms from their shoulders at the grip point G so the hands actually meet on it"""
    WD.settle()
    for side in ("L", "R"):
        sh = g.limbs[side]["sh"]; g.limbs[side]["el"].rotation_euler = (math.radians(4), 0, 0)
        sh.rotation_mode = "XYZ"; sh.rotation_euler = (0, 0, 0)
    WD.settle()
    for side in ("L", "R"):
        sh = g.limbs[side]["sh"]
        pq = sh.parent.matrix_world.to_quaternion()
        d = pq.inverted() @ (G - sh.matrix_world.translation).normalized()
        sh.rotation_euler = V(0, 0, -1).rotation_difference(d).to_euler()
    WD.settle()


def arm_len(g):
    WD.settle()
    sh = g.limbs["R"]["sh"].matrix_world.translation; hd = g.limbs["R"]["hand"].matrix_world.translation
    return getattr(g, "_alen", None) or (sh - hd).length


def swing(g, p, face, k, ex="determined", lean=18):
    """golf swing, right-handed, target to the golfer's LEFT. k: 0 address, -1 top of backswing, +1 finish.
    The hands travel round the swing plane and both arms are aimed at that grip point, so the club is always in his hands."""
    u = abs(k)
    yaw = (-75 if k < 0 else 90) * u
    g.swing_k = k
    g.set_face(ex)
    g.pose(p.x, p.y, face, legL=-6, legR=6, knL=14, knR=14, crouch=0.04, lean=lean * (1 - 0.6 * u),
           armL=(20, 0), armR=(20, 0), elL=0, elR=0, head=lerp(14, -5, u))
    g.torso.rotation_euler = (math.radians(-lean * (1 - 0.6 * u)), 0, math.radians(yaw))
    WD.settle()
    if not hasattr(g, "_alen"):
        g.pose(p.x, p.y, face, armL=(0, 0), armR=(0, 0), elL=0, elR=0); WD.settle()
        g._alen = (g.limbs["R"]["sh"].matrix_world.translation - g.limbs["R"]["hand"].matrix_world.translation).length
        return swing(g, p, face, k, ex, lean)
    shL = g.limbs["L"]["sh"].matrix_world.translation; shR = g.limbs["R"]["sh"].matrix_world.translation
    mid = (shL + shR) / 2; half = (shL - shR).length / 2
    F = V(math.sin(math.radians(face)), math.cos(math.radians(face)), 0)          # facing
    T = V(-F.y, F.x, 0)                                                          # target side (golfer's left)
    U = (F * 0.42 + V(0, 0, -1)).normalized()                                    # address: hands hang just in front
    th = math.radians(-k * 150)
    Dd = (U * math.cos(th) - T * math.sin(th)).normalized()
    reach = math.sqrt(max(0.01, g._alen ** 2 - half ** 2)) * 0.96
    arms_to(g, mid + Dd * reach)


def splash(t, t0, p, sc=1.0):
    for o, v in SPLASH:
        a = t - t0
        if a < 0 or a > 1.1:
            o.location = (0, -3000, -500); continue
        q = p + V(v.x * a * 2 * sc, v.y * a * 2 * sc, v.z * a * sc - 9.8 * a * a * sc)
        if q.z < 0.05:
            o.location = (0, -3000, -500); continue
        o.location = q; o.scale = (sc,) * 3


def impact(t, t_hit, p, size=1.0, dur=0.25):
    a = t - t_hit
    if not (0 <= a < dur) or p is None:
        return
    k = a / dur
    POW.location = p; sc = (0.5 + 1.2 * k) * size; POW.scale = (sc * (1 - k * 0.5),) * 3


def ko_stars(t, head, r=0.32):
    for k, o in enumerate(STARS):
        a = t * 6.0 + k * TAU / 3
        o.location = head + V(r * math.cos(a), r * math.sin(a), 0.32 + 0.04 * math.sin(t * 14 + k)); o.scale = (1.4,) * 3


def trail(t, f, dt=0.035):
    for k, o in enumerate(TRAIL):
        q = f(t - (k + 1) * dt)
        if q is None:
            o.location = (0, -3000, -500); continue
        o.location = q; s = 1.0 - k / len(TRAIL); o.scale = (s,) * 3


def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
        p.torso.scale = (1, 1, 1)
    park(GBALL, DRIVER, STUB, SNAP, PUTTER, STRAW, GOOSE, POW, *PEE, *FIRE, *DUST, *STARS, *TRAIL, *BAGS)
    for o, v in SPLASH:
        park(o)
    for gh in GHOSTS:
        gh.location = (0, -3000, -500); gh.scale = (0, 0, 0)
    for r in RINGS:
        r.scale = (0, 0, 0)
    CART.location = (0, -3000, 0); CART.rotation_euler = (0, 0, 0)
    WATER.scale = (1, 1, 1); WATER.location = (LAKE.x, LAKE.y, 0.07)
    TEEPEG.location = (TEE.x, TEE.y, 0.03)
    GOOSE.rotation_mode = "XYZ"; GOOSE.scale = (1, 1, 1)
    belly(0.0)


# ================================================================ shot pieces
GARY_TEE = TEE + V(-0.78, -0.05)
BALL_TEE = TEE + V(0, 0, 0.085)
POLO = M("polo_belly", (0.96, 0.5, 0.72))
BELLY = sphere(0.24 * gary.s, (0, 0.06 * gary.s, 0.2 * gary.s), POLO, gary.torso, seg=16)
BELLY.scale = (0.001,) * 3
GOOSE_NECK = V(0, 0.36, 0.98)                                       # where Gary's hand closes on the goose


def belly(u):
    """0 = flat, 1 = a whole lake in there"""
    if u <= 0.001:
        BELLY.scale = (0.001,) * 3; return
    k = 0.6 + 1.5 * u
    BELLY.location = (0, (0.04 + 0.2 * u) * gary.s, 0.2 * gary.s); BELLY.scale = (k, k * 1.05, k * 0.95)


def goose_club(g, side="R"):
    """the goose held by the neck: hanging along the arm line, feet out where a club head would be"""
    WD.settle()
    th = math.atan2(0.36, 0.58)
    GOOSE.matrix_world = g.limbs[side]["hand"].matrix_world @ Matrix.Translation((0, 0, -0.03)) @ Matrix.Diagonal((0.72, 0.72, 0.72, 1)) @ \
        Euler((th, 0, 0)).to_matrix().to_4x4() @ Matrix.Translation(-GOOSE_NECK)


def goose_ko(p, face, t=None):
    """the goose out cold: on its back, feet up, neck flopped on the grass"""
    GOOSE.rotation_mode = "XYZ"; GOOSE.scale = (1, 1, 1)
    GOOSE.matrix_world = Matrix.Translation(p + V(0, 0, 0.27)) @ Euler((0, 0, -math.radians(face))).to_matrix().to_4x4() @ \
        Euler((math.radians(-53), 0, 0)).to_matrix().to_4x4() @ Euler((math.pi, 0, 0)).to_matrix().to_4x4() @ Matrix.Translation(V(0, 0, -0.58))
    if t is not None:
        WD.settle()
        hd = GOOSE.matrix_world @ V(0, 0.43, 1.16)
        ko_stars(t, hd + V(0, 0, 0.05), 0.22)
        for k, o in enumerate(STARS):                                  # stars stay above the grass
            o.location.z = max(o.location.z, 0.25)


def ball_flight(t):
    """tee -> the lake: 'four hundred yards' (screen time 10.3 -> splash)"""
    t0, t1 = B["hit"], B["splash"]
    if t < t0:
        return None
    u = clamp((t - t0) / (t1 - t0))
    p0, p1 = BALL_TEE, LAKE + V(0, 0, 0.08)
    q = p0.lerp(p1, u) + V(0, 0, 4 * 28 * u * (1 - u) * (1 - 0.35 * u))
    return q if u < 1 else None


def walk(g, p, face, t, ex="smug", speed=7.0, amp=22, armL=None, armR=None, elL=15, elR=15):
    s_ = math.sin(t * speed)
    g.set_face(ex)
    g.pose(p.x, p.y, face, legL=amp * s_, legR=-amp * s_, knL=max(0, -s_) * 35 + 5, knR=max(0, s_) * 35 + 5,
           armL=armL or (-amp * s_ * 0.8, 8), armR=armR or (amp * s_ * 0.8, 8), elL=elL, elR=elR)


def arms_up(g, p, face, ex="hyped", t=0.0, lean=-6, z=0.0):
    w = 8 * math.sin(t * 11)
    g.set_face(ex)
    g.pose(p.x, p.y, face, z=z, armL=(0, 150 + w), armR=(0, 150 - w), elL=15, elR=15, lean=lean, head=-12, legL=-4, legR=4)


# ---------------------------------------------------------------- the cart
def cart_state(t):
    """(position, face_deg, pitch_deg, mode)"""
    if t < T_GO:
        return V(CART0.x, CART0.y, 0), 0.0, 0.0, "parked"
    if t < T_LAUNCH:
        y = CART0.y + cart_dist(t)
        z, pitch = 0.0, 0.0
        if y > LIP.y - 2.0:                                                     # climbing the lip
            z = (y - (LIP.y - 2.0)) / 4.0 * 1.18; pitch = 16.0
        return V(CART0.x, y, z), 0.0, pitch, "drive"
    if t < T_LAND:
        u = (t - T_LAUNCH) / (T_LAND - T_LAUNCH)
        p0, p1 = V(LIP.x, RAMP_TOP_Y, 1.2), V(PICNIC.x, PICNIC.y, 0.18)
        q = p0.lerp(p1, u) + V(0, 0, 4 * 13 * u * (1 - u))
        return q, 6 * math.sin(u * 3), lerp(16, -24, u), "fly"
    a = t - T_LAND
    bounce = 0.35 * abs(math.sin(min(a, 0.6) / 0.6 * math.pi)) * (1 - min(a, 0.6) / 0.6)
    return V(PICNIC.x, PICNIC.y, 0.18 + bounce), 8.0, -3.0, "landed"


def place_cart(t, ex="hyped", armL=(70, 5), armR=(70, 5), elL=30, elR=30, head=0, lean=0, driver=True):
    p, face, pitch, mode = cart_state(t)
    CART.location = p; CART.rotation_mode = "XYZ"
    roll = 5 * math.sin(t * 3.1) if mode == "fly" else (2.5 if mode == "landed" else 0)
    CART.rotation_euler = (math.radians(pitch), math.radians(roll), -math.radians(face))
    WD.settle()
    if driver:
        seat = CART.matrix_world @ SEAT_LOCAL
        sit_at(gary, seat, face, ex, lean=lean, armL=armL, armR=armR, elL=elL, elR=elR, head=head, legs=-80)
        gary.root.rotation_mode = "XYZ"
        gary.root.rotation_euler = (math.radians(pitch), math.radians(roll), -math.radians(face))
        seat_hips(gary, seat)
    if mode in ("drive", "fly") and t > T_GO + 0.1:                       # rocket exhaust
        for k, o in enumerate(FIRE):
            ph = (t * 9 + k * 0.37) % 1.0
            o.location = CART.matrix_world @ V(0.38 + 0.15 * math.sin(k * 2.1), -1.35 - 1.6 * ph, 0.55 + 0.25 * math.sin(k * 1.7) * ph)
            sc = 1.6 * (1 - ph) + 0.3; o.scale = (sc,) * 3
    if mode == "drive" and t > T_GO:
        for k, o in enumerate(DUST):
            ph = (t * 3 + k / len(DUST)) % 1.0
            o.location = CART.matrix_world @ V((-1 if k % 2 else 1) * 0.7, -1.2 - 7 * ph, 0.25 + 0.8 * ph); sc = 0.6 + 2.2 * ph; o.scale = (sc, sc, sc * 0.6)
    return p, face, mode


def family(t, ex="neutral", look_up=0.0):
    """sitting round the blanket eating"""
    for g, (off, face) in zip(FAM, FAM_SPOTS):
        p = PICNIC + off
        bob = 4 * math.sin(t * 5 + face)
        sit_at(g, V(p.x, p.y, 0.32 * g.s), face, ex, lean=lerp(12, -25, look_up), armR=(lerp(70 + bob, 40, look_up), 10), elR=lerp(95, 30, look_up),
               armL=(lerp(25, 60, look_up), 15), elL=40, head=lerp(10, -45, look_up), legs=-85)


def squashed():
    """legs sticking out from under the cart, pancaked"""
    for k, g in enumerate(FAM):
        a = math.radians(30 + k * 90)
        d = V(math.cos(a), math.sin(a), 0)
        g.set_face("flop")
        g.pose(0, 0, 0, armL=(10, 60), armR=(10, 60), elL=10, elR=10, legL=-8 + 6 * k % 3, legR=6, knL=5, knR=5)
        g._z = 1.0
        r = g.root; r.rotation_mode = "XYZ"
        r.rotation_euler = Euler((-math.pi / 2 * 0.985, 0, -math.radians(math.degrees(math.atan2(d.x, d.y)))), "XYZ")
        r.location = PICNIC + d * (0.85 + 0.15 * g.s)
        r.scale = (1.0, 1.0, 0.35)
        WD.settle()


def ghost_place(k, p, t, s=None, tilt=0.0, face=0.0, bob=True):
    gh = GHOSTS[k]; s = s if s is not None else gh["s"]
    gh.location = p + V(0, 0, (0.08 * math.sin(t * 3 + k * 1.3)) if bob else 0)
    gh.rotation_mode = "XYZ"; gh.rotation_euler = (math.radians(tilt), 0, -math.radians(face)); gh.scale = (s, s, s)


def bag_with(k, t):
    WD.settle()
    gh = GHOSTS[k]
    BAGS[k].matrix_world = gh.matrix_world @ Matrix.Translation((0.48, 0.05, -0.05)) @ Euler((0, math.radians(-14), 0)).to_matrix().to_4x4() @ Matrix.Diagonal((1 / max(gh["s"], 0.01),) * 3 + (1,))


# ================================================================ shots
def s01_tee(t):
    reset(t)
    GBALL.location = BALL_TEE
    ts, tsn = B["swing"], B["snap"]
    if t < ts:                                                          # addressing the ball, waggle
        swing(gary, GARY_TEE, 90, -0.06 * (1 + math.sin(t * 5)) if t > B["first"] else 0.0)
    elif t < tsn - 0.32:
        swing(gary, GARY_TEE, 90, -ease(clamp((t - ts) / (tsn - 0.32 - ts))))
    elif t < tsn:
        swing(gary, GARY_TEE, 90, -1 + (t - (tsn - 0.32)) / 0.32)
    else:
        swing(gary, GARY_TEE, 90, min(0.75, (t - tsn) / 0.25 * 0.75), "shocked" if t > tsn + 0.15 else "determined")
    if t < tsn:
        grip(DRIVER, gary, gary.swing_k, aim=BALL_TEE + V(-0.07, 0, -0.04), L=0.98)
    else:                                                               # snapped: the stub in his hands, the head end flying
        grip(STUB, gary, gary.swing_k, hinge=0.0, L=0.42)
        a = t - tsn
        SNAP.location = BALL_TEE + V(0.1, 0.6, 0.05) + V(-1.2 * a, 3.0 * a, 7.0 * a - 4.9 * a * a)
        SNAP.rotation_euler = (a * 14, a * 9, a * 5)
        impact(t, tsn, BALL_TEE + V(0, 0.05, 0.12), 0.5, 0.18)
    if t < B["first"]:                                                  # what if... the whole hole, crane down onto the tee
        u = ease(clamp(t / B["first"]))
        cam(vlerp(TEE + V(-1.6, -7.5, 2.6), TEE + V(-1.2, -4.2, 1.7), u), vlerp(TEE + V(2, 60, 0), TEE + V(1.5, 40, 0.5), u), 26)   # down the line (the reference)
    elif t < tsn + 0.4:                                                 # face-on
        cam(TEE + V(3.3, -1.4, 1.2), TEE + V(-0.6, 0.2, 0.9), 28)
    else:                                                               # the stub (push in on him)
        u = ease(clamp((t - tsn - 0.4) / 0.6))
        hd = head_of(gary)
        cam(vlerp(TEE + V(3.4, -0.4, 1.15), hd + V(1.6, 1.5, -0.3), u), vlerp(TEE + V(-0.7, 0.2, 0.95), hd + V(0, 0, -0.5), u), lerp(28, 26, u))


def s02_goose(t):
    reset(t)
    tg, hit = B["grabs"], B["hit"]
    gq = TEE + V(-0.9, 2.3)
    if t < tg:                                                          # no problem. (tosses the stub, eyes the goose)
        gary.set_face("smug")
        gary.pose(GARY_TEE.x, GARY_TEE.y, lerp(90, 20, ease(clamp((t - B["s02"]) / 0.6))), armR=(30, 20), elR=40, armL=(10, 10), elL=10)
        GBALL.location = BALL_TEE
        waddle(GOOSE, t, gq.x + 0.3 * math.sin(t * 1.5), gq.y, 200, 0.8, 1.0)
        cam(TEE + V(3.0, -2.5, 1.3), TEE + V(-0.6, 1.2, 0.8), 24)
        return
    GBALL.location = BALL_TEE if t < hit else V(0, -3000, -500)
    if t < B["uses"]:                                                   # grabbed: holds it up by the neck, then addresses
        u = ease(clamp((t - tg) / 0.5))
        if t < tg + 0.9:
            gary.set_face("smug")
            gary.pose(GARY_TEE.x, GARY_TEE.y, lerp(20, 60, u), armR=(lerp(30, 95, u), 20), elR=lerp(40, 15, u), armL=(10, 10), elL=10)
        else:
            swing(gary, GARY_TEE, 90, 0.0, "determined")
        goose_club(gary) if t < tg + 0.9 else grip(GOOSE, gary, 0.0, hinge=0.3, goose=True, aim=BALL_TEE + V(-0.25, 0, -0.06), L=0.75, zmin=0.06)
    else:
        ts = B["uses"]
        if t < hit - 0.3:
            swing(gary, GARY_TEE, 90, -ease(clamp((t - ts) / (hit - 0.3 - ts))))
        elif t < hit:
            swing(gary, GARY_TEE, 90, -1 + (t - (hit - 0.3)) / 0.3)
        elif t < B["fb1"] - 0.25:
            swing(gary, GARY_TEE, 90, min(1.0, (t - hit) / 0.25), "hyped" if t > hit + 0.3 else "determined")
        if t < B["fb1"] - 0.25:
            grip(GOOSE, gary, gary.swing_k, hinge=0.3, goose=True, aim=BALL_TEE + V(-0.25, 0, -0.06), L=0.75, zmin=0.06)
        impact(t, hit, BALL_TEE + V(0, 0.15, 0.1), 0.9, 0.22)
    if t < B["uses"] or t < hit + 0.15:                                 # face-on, wider so the goose stays in
        cam(TEE + V(4.0, -1.6, 1.3), TEE + V(-0.6, 0.3, 0.9), 26)
    elif t < B["fb1"] - 0.25:                                           # the drive: chase the ball out over the fairway
        q = ball_flight(t)
        GBALL.location = q
        trail(t, ball_flight)
        cam(q + V(-2.5, -7.5, -0.8), q + V(0, 4.0, -0.5), 30)
    else:                                                               # FUCKING BRILLIANT: arms up, goose out cold
        arms_up(gary, GARY_TEE, 60, t=t)
        goose_ko(TEE + V(0.3, 0.9), 30, t)
        cam(TEE + V(2.4, -1.9, 1.1), TEE + V(-0.4, 0.3, 1.0), 22)


LK_G = LAKE + V(0, -LAKE_R - 0.75)                                      # Gary at the water's edge


def straw_tip():
    return LAKE + V(0.0, -5.5, 0.06)


def s03_lake(t):
    reset(t)
    tdr, tdone = B["drinks"], B["drained"]
    u = ease(clamp((t - tdr) / (tdone - tdr)))
    tip = straw_tip()
    WATER.scale = (1 - u + 1e-3, 1 - u + 1e-3, 1)
    c = tip.lerp(LAKE, 1 - u); WATER.location = (c.x, c.y, 0.07)
    if t < B["sogary"]:                                                 # the ball drops in: splash
        q = ball_flight(t)
        if q:
            GBALL.location = q; trail(t, ball_flight)
        splash(t, B["splash"], LAKE + V(0, 0, 0.1), 2.6)
        cam(LAKE + V(-8, -12, 2.6), LAKE + V(0, 0, 2.8), 26)
        return
    GBALL.location = LAKE + V(0, 0, 0.06)
    if t < B["straw"]:                                                  # so Gary gets a straw (holds it up proudly)
        gary.set_face("smug")
        gary.pose(LK_G.x, LK_G.y, 0, armR=(5, 160), elR=10, armL=(10, 15), elL=20)
        hold(STRAW, gary, off=(0, 0, 0.0), rot=(0, 0, 0))
        hd = head_of(gary)
        cam(LK_G + V(2.6, -3.2, 1.4), LK_G + V(0, 0, 1.6), 26)
        return
    k = ease(clamp((t - B["straw"]) / 0.5))
    if t < B["fb2"] - 0.2:                                              # bent over, slurping the whole lake
        gary.set_face("determined" if u < 0.95 else "smug")
        gary.pose(LK_G.x, LK_G.y, 0, lean=lerp(0, 32, k), crouch=0.1 * k, legL=-10 * k, legR=-10 * k, knL=20 * k, knR=20 * k,
                  armR=(lerp(5, 60, k), 10), elR=lerp(10, 50, k), armL=(30, 10), elL=40, head=lerp(0, 12, k))
        belly(u)
        WD.settle()
        hd = head_of(gary)
        mouth = gary.neck.matrix_world @ V(0, 0.2 * gary.s, 0.12 * gary.s)
        d = (tip - mouth); L = d.length
        STRAW.matrix_world = Matrix.Translation(mouth) @ d.to_track_quat("-Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, L / 2.5, 1))
        if t < tdr + 0.6:
            cam(LK_G + V(5.0, -3.5, 2.2), LK_G + V(-0.5, 3.5, 0.8), 24)
        else:                                                           # high wide: the lake disappearing up the straw
            cam(LAKE + V(13, -22, 13), LAKE + V(0, -3, 0), 26)
    else:                                                               # BRILLIANT: huge belly, arms up, the ball on the mud
        belly(1.0)
        arms_up(gary, LK_G, 0, t=t)
        WD.settle()
        cam(LK_G + V(-2.4, 4.0, 2.0), LK_G + V(0, 0, 1.45), 24)


def s04_cart(t):
    reset(t)
    if t < B["pisses"]:                                                 # has to piss like a racehorse (knees together, bouncing)
        belly(1.0)
        bob = abs(math.sin(t * 9)) * 0.05
        gary.set_face("scared")
        p = CART0 + V(-3.5, -4.0)
        gary.pose(p.x, p.y, 200, crouch=0.06 + bob, legL=8, legR=-8, knL=25, knR=25, armL=(35, -20), armR=(35, -20), elL=30, elR=30, lean=8)
        place_cart(t, driver=False)
        hd = head_of(gary)
        cam(hd + V(-1.1, -2.9, -0.4), hd + V(0, 0, -0.6), 26)
        return
    if t < B["go"]:                                                     # into the gas tank (his back, steam, the tank)
        u = clamp((t - B["pisses"]) / (B["go"] - 0.3 - B["pisses"]))
        belly(1.0 - u)
        place_cart(t, driver=False)
        cap = CART.matrix_world @ CAP_LOCAL
        p = V(cap.x, cap.y - 0.55)
        gary.set_face("smug" if u > 0.3 else "determined")
        gary.pose(p.x, p.y, 0, armL=(40, -15), armR=(40, -15), elL=40, elR=40, head=-5 + 6 * math.sin(t * 2))
        for k, o in enumerate(PEE):
            ph = (t * 1.6 + k / len(PEE)) % 1.0
            o.location = cap + V(0.15 * math.sin(k * 2.3), -0.2, 0.1 + 1.4 * ph); sc = 0.5 + 1.6 * ph; o.scale = (sc,) * 3
        cam(p + V(-2.0, -4.2, 1.6), cap + V(0, 0, 0.6), 26)
        return
    ex = "hyped"
    if t < B["fb3"] - 0.1:
        p, face, mode = place_cart(t, "determined" if t < B["two"] else "hyped", armL=(70, 5), armR=(70, 5))
        if t < B["two"]:                                               # floors it (low behind the cart)
            cam(V(CART0.x - 1.2, CART0.y - 7.0, 0.7), p + V(0, 3.0, 1.0), 24, amp=0.05, t=t)
        else:                                                           # 200 mph alongside, trees whipping by
            cam(p + V(-3.4, 2.4, 1.3), p + V(0, 0.4, 1.0), 24, amp=0.06, t=t)
    else:                                                               # BRILLIANT: one arm up, from the hood
        p, face, mode = place_cart(t, "hyped", armL=(70, 5), armR=(0, 150 + 8 * math.sin(t * 11)), elR=15)
        cam(p + V(0.6, 3.6, 2.6), p + V(0.25, -0.2, 1.5), 26, amp=0.05, t=t)


def s05_picnic(t):
    reset(t)
    landed = t >= T_LAND
    if not landed:
        family(t, "neutral" if t < B["family"] + 0.3 else "shocked", look_up=ease(clamp((t - B["family"] - 0.3) / 0.4)))
    else:
        squashed()
    if t < B["brakes"]:                                                 # Problem. (smug at 200 mph)
        p, face, mode = place_cart(t, "smug")
        hd = head_of(gary)
        cam(p + V(1.2, 3.2, 2.4), hd + V(0, 0, -0.3), 26, amp=0.05, t=t)
    elif t < B["launch"] - 0.55:                                        # no real brakes: stomping, nothing
        stomp = abs(math.sin(t * 12)) * 25
        p, face, mode = place_cart(t, "shocked", armL=(80, 5), armR=(80, 5), lean=-10)
        gary.limbs["R"]["hp"].rotation_euler.x += math.radians(stomp); WD.settle()
        hd = head_of(gary)
        cam(p + V(-1.9, 2.6, 2.3), hd + V(0, 0, -0.4), 26, amp=0.05, t=t)
    elif t < B["launch"] + 0.15:                                        # the lip coming up (behind the cart)
        p, face, mode = place_cart(t, "scared", armL=(120, 30), armR=(120, 30), elL=20, elR=20)
        cam(V(LIP.x - 3.0, LIP.y - 32.0, 3.2), V(LIP.x, LIP.y + 1, 1.2), 26)
    elif t < B["family"]:                                               # airborne (wide side, against the sky)
        p, face, mode = place_cart(t, "scared", armL=(10, 150 + 20 * math.sin(t * 15)), armR=(10, 150 - 20 * math.sin(t * 15)), elL=20, elR=20)
        cam(V(LIP.x - 14, p.y - 4, max(2.0, p.z - 1.5)), p + V(0, 1.5, 0), 26)
    elif t < B["ohshit"]:                                               # a family of four having a picnic... incoming
        p, face, mode = place_cart(t, "scared", armL=(10, 150), armR=(10, 150), elL=20, elR=20)
        impact(t, T_LAND, PICNIC + V(0, 0, 0.6), 2.2, 0.35)
        for k, o in enumerate(DUST):
            a = t - T_LAND
            if 0 <= a < 1.2:
                ang = k / len(DUST) * TAU
                o.location = PICNIC + V(math.cos(ang) * (1.4 + 3 * a), math.sin(ang) * (1.4 + 3 * a), 0.3 + 0.5 * a); sc = (0.6 + 1.0 * a) * (1 - a / 1.2); o.scale = (sc, sc, sc * 0.6)
        cam(PICNIC + V(-5.0, -1.2, 1.1), PICNIC + V(0, -0.6, 2.0 if not landed else 0.9), 20, amp=0.08 if 0 <= t - T_LAND < 0.4 else 0.0, t=t)
    else:                                                               # oh shit (Gary, frozen in the wrecked cart)
        p, face, mode = place_cart(t, "shocked", armL=(70, 5), armR=(70, 5))
        hd = head_of(gary)
        cam(hd + V(0.5, 1.8, 0.3), hd + V(0, 0, -0.2), 30)


def ghost_spot(k):
    a = math.radians(30 + k * 90)
    return PICNIC + V(math.cos(a), math.sin(a), 0) * 2.3


def s06_ghosts(t):
    reset(t)
    squashed()
    place_cart(T_LAND + 1.0, driver=False)
    tg = B["s06"]
    if t < B["sogary2"]:                                                # four very pissed off ghosts float up out of it
        sit_at(gary, CART.matrix_world @ SEAT_LOCAL, 8, "scared", armL=(60, 5), armR=(60, 5))
        for k in range(4):
            u = ease(clamp((t - tg - 0.25 * k) / 0.9))
            p = PICNIC.lerp(ghost_spot(k), u) + V(0, 0, lerp(0.2, 1.0, u))
            ghost_place(k, p, t, GHOSTS[k]["s"] * u, face=heading_to(p, CART.location))
        cam(PICNIC + V(-4.5, -7.5, 1.4), PICNIC + V(0, 0, 1.4), 24)
        return
    gp = PICNIC + V(-1.6, -2.4)
    for k in range(4):
        ghost_place(k, ghost_spot(k) + V(0, 0, 1.0), t, face=heading_to(ghost_spot(k), gp))
    if t < B["free"]:                                                   # so he hires them as caddies: bags pop onto them
        gary.set_face("smug")
        gary.pose(gp.x, gp.y, 30, armR=(80, 30), elR=10, armL=(10, 10), elL=10)
        for k in range(4):
            if t >= B["hires"] + 0.18 * k:
                bag_with(k, t)
                sc = ease(clamp((t - B["hires"] - 0.18 * k) / 0.25)); BAGS[k].scale = BAGS[k].scale * sc if sc < 1 else BAGS[k].scale
        cam(gp + V(-3.8, -3.6, 1.6), PICNIC + V(-0.6, 0, 1.3), 24)
        return
    tw = B["free"]
    w = gp + V(-1.3 * (t - tw), 0)                                      # the caddies' parade (low, from the front), away from the wreck
    if t < B["fb4"] - 0.1:
        walk(gary, w, -90, t, "smug")
    else:
        arms_up(gary, w, -90, t=t)
    for k in range(4):
        ghost_place(k, w + V(1.7 + 0.3 * (k % 2), -1.5 + 1.0 * k, 0.9), t, face=-90)
        bag_with(k, t)
    cam(w + V(-4.4, -0.6, 0.85), w + V(1.0, 0, 1.3), 24)


def heading_to(a, b):
    return math.degrees(math.atan2(b.x - a.x, b.y - a.y))


def putt_ball(t):
    """sixty feet with a big right-to-left break, dropping into the cup at 'cup'"""
    t0, t1 = B["putt"] + 0.1, B["cup"]
    zr = 0.035 + 0.06
    p0 = V(G_PUTT.x + 0.35, G_PUTT.y, zr); p1 = V(CUP.x, CUP.y, zr)
    if t < t0:
        return p0
    if t >= t1:
        return V(CUP.x, CUP.y, lerp(zr - 0.03, 0.035 - CUP_D + 0.075, clamp((t - t1) / 0.1)))
    u = clamp((t - t0) / (t1 - t0)); u2 = 1 - (1 - u) ** 1.6
    return p0.lerp(p1, u2) + V(3.2 * math.sin(u2 * math.pi), 0, 0)


def s07_putt(t):
    reset(t)
    GBALL.location = putt_ball(t)
    gp = V(G_PUTT.x, G_PUTT.y)
    ts = B["putt"]
    for k in range(1, 4):                                               # caddies on the fringe
        ghost_place(k, GREEN + V(-7.5 + 1.2 * k, -6.0 + 0.4 * k, 0.9), t, face=40); bag_with(k, t)
    if t < B["goose"]:
        if t < ts - 0.4:
            k_ = 0.0
        elif t < ts:
            k_ = -0.35 * ease((t - (ts - 0.4)) / 0.4)
        else:
            k_ = -0.35 + 0.65 * ease(clamp((t - ts) / 0.25))
        if t < B["cup"] + 0.05:
            swing(gary, gp, 90, k_ * 0.18, "determined", lean=30)
            grip(PUTTER, gary, k_, hinge=0.15, aim=putt_ball(min(t, B["putt"])) + V(-0.08, 0, -0.03), L=0.8)
        else:
            arms_up(gary, gp, 30, t=t)
        if t < ts - 0.3:                                                # ghost dad reads the green (lying low behind the line)
            ghost_place(0, gp + V(0.6, -1.9, 0.22), t, 0.95, tilt=-55, face=0, bob=False)
            cam(gp + V(-3.4, -3.8, 1.1), gp + V(0.2, -0.8, 0.5), 26)
        else:                                                           # drains it (behind the ball, following)
            ghost_place(0, gp + V(-0.4, 1.7, 0.95), t, face=200)
            b = GBALL.location.copy() if t < B["cup"] else V(CUP.x, CUP.y, 0)
            cam(gp + V(-3.6, -4.6, 1.9), b.lerp(gp, 0.6) + V(0, 0, 0.5), 20)
        return
    if t < B["beats"]:                                                  # the goose wakes up (back on the tee)
        up = t >= B["wakes"]
        if not up:
            goose_ko(TEE + V(0.3, 0.9), 30, t)
            cam(TEE + V(2.8, -1.6, 1.0), TEE + V(0.3, 0.9, 0.35), 26)
        else:
            waddle(GOOSE, t, TEE.x + 0.3, TEE.y + 0.9, 200, 0.0, 1.0, honk=True)
            STR.honk(RINGS, t, B["wakes"] + 0.1, TEE + V(0.3, 0.3, 1.1), (0.4, -1, 0.1))
            cam(TEE + V(1.0, -2.4, 0.7), TEE + V(0.3, 0.9, 0.85), 26)
        return
    # beats the absolute shit out of him: on the green, Gary flat on his back, the goose on his chest
    ta = B["beats"]
    lie(gary, gp.x, gp.y, 90, "flop", arms=(10, 70 + 25 * math.sin(t * 13)))
    WD.settle()
    chest = gary.torso.matrix_world.translation + V(0, 0, 0.22)
    hop = abs(math.sin((t - ta) * 13)) * 0.35
    GOOSE.rotation_mode = "XYZ"
    GOOSE.location = chest + V(0, 0, hop - 0.05); GOOSE.rotation_euler = (math.radians(25 * math.sin(t * 26)), 0, -math.radians(90 + 25 * math.sin(t * 7))); GOOSE.scale = (1, 1, 1)
    for j in range(8):
        impact(t, ta + 0.1 + j * 0.26, chest + V(0.25 * math.sin(j * 2.1), 0.2 * math.cos(j * 1.3), 0.5), 0.8, 0.14)
    if t < B["fb5"]:
        cam(gp + V(-3.6, -2.8, 2.0), chest + V(0, 0, 0.3), 24, amp=0.04, t=t)
    else:                                                               # fucking brilliant (whispered): top down on his face
        hd = gary.neck.matrix_world @ V(0, 0, 0.3 * gary.s)
        gq = V(hd.x + 0.2, hd.y + 0.95, 0)
        GOOSE.rotation_euler = (0, 0, -math.radians(180)); GOOSE.location = gq
        STR.honk(RINGS, t, B["fb5"] + 0.6, gq + V(0, -0.5, 1.1), (0, -1, -0.3))
        ko_stars(t, hd, 0.3)
        cam(hd + V(-0.7, -1.9, 1.4), hd + V(0.15, 0.35, 0.35), 26)


SHOTS = [
    ("s01_tee", 0.0, B["s02"], s01_tee, False),
    ("s02_goose", B["s02"], B["s03"], s02_goose, False),
    ("s03_lake", B["s03"], B["s04"], s03_lake, False),
    ("s04_cart", B["s04"], B["s05"], s04_cart, False),
    ("s05_picnic", B["s05"], B["s06"], s05_picnic, False),
    ("s06_ghosts", B["s06"], B["s07"], s06_ghosts, False),
    ("s07_putt", B["s07"], DUR, s07_putt, False),
]
if os.environ.get("CAMOVR"):                                            # debug: force a camera (x,y,z,tx,ty,tz,lens)
    _c = [float(v) for v in os.environ["CAMOVR"].split(",")]
    SHOTS = [(n, a_, b_, (lambda f: (lambda t: (f(t), cam(V(*_c[:3]), V(*_c[3:6]), _c[6]))))(fn), st) for n, a_, b_, fn, st in SHOTS]
if __name__ == "__main__":
    run(SHOTS, DUR)
