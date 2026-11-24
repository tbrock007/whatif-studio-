"""Ep26: What if the Green Bay Packers killed their own O-line to trigger a disaster draft?  Diorama style, blocky cast.
Made-up characters only (no real players / staff, no team logo).  python3 scene.py chunk|multi|times|plan ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="field", style=os.environ.get("STYLE_EP", "diorama"))
from goof import *
from field import *
import street as STR
from goose import goose_template, hero_goose, waddle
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
_R = _rnd.Random(26)
GRN, GLD, WHT_, RED_ = (0.09, 0.3, 0.2), (0.98, 0.74, 0.12), (0.97, 0.97, 0.97), (0.8, 0.08, 0.1)
_before = set(bpy.data.objects)
build_field(endzone=GRN, crowd_cols=[GRN, GLD, WHT_, GRN, GLD, (0.2, 0.2, 0.22)])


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
CHEESE = M("cheese", (0.95, 0.4, 0.02)); STEEL = M("steel", (0.62, 0.64, 0.68), gloss=True)
GOLDM = M("gold", GLD); GREENM = M("green", GRN)

# ================================================================ sets
VAT = V(0, 6); VAT_R, VAT_H = 3.2, 2.4
vb = STR.Batch("vat")
vb.cyl(VAT_R, VAT_H, (VAT.x, VAT.y, VAT_H / 2), STEEL, seg=20)
for k in range(4):
    a = k / 4 * TAU + 0.4
    vb.cyl(0.12, 0.5, (VAT.x + math.cos(a) * VAT_R * 0.8, VAT.y + math.sin(a) * VAT_R * 0.8, 0.1), INK, seg=6)
vb.box((1.6, 4.5, 0.2), (VAT.x, VAT.y - VAT_R - 2.0, VAT_H / 2), STEEL, rx=math.radians(28))       # ramp up to the rim
vb.done()
CHEESE_TOP = cyl(VAT_R - 0.05, 0.06, (VAT.x, VAT.y, VAT_H + 0.02), CHEESE, None, verts=20)
SIGN = STR.Batch("nachosign"); SIGN.box((3.2, 0.12, 1.1), (VAT.x - 5.5, VAT.y - 2, 2.2), M("signboard", (0.98, 0.96, 0.9)))
SIGN.cyl(0.07, 1.8, (VAT.x - 5.5, VAT.y - 2, 0.9), INK, seg=6); SIGN.done()
STR.sign_text("FREE NACHOS", 0.42, (0.85, 0.12, 0.1), (VAT.x - 5.5, VAT.y - 2.08, 2.2))
CHAIR = STR.Batch("chair")                                    # the GM's lifeguard chair beside the vat
CHX = V(VAT.x + 6.0, VAT.y - 1.0)
for sx in (-1, 1):
    for sy in (-1, 1):
        CHAIR.cyl(0.06, 2.4, (CHX.x + sx * 0.5, CHX.y + sy * 0.5, 1.2), WHT, seg=6)
CHAIR.box((1.3, 1.3, 0.12), (CHX.x, CHX.y, 2.4), M("chairseat", (0.85, 0.2, 0.15)))
CHAIR.done()
CHAIR_TOP = V(CHX.x, CHX.y, 2.46)
FLOOD = cyl(1.0, 0.25, (0, -3000, 0), CHEESE, None, verts=40)
bpy.ops.mesh.primitive_cylinder_add(radius=1.0, depth=1.0, vertices=40, end_fill_type="NOTHING", location=(0, -3000, 0))
WAVE = bpy.context.object; WAVE.data.materials.append(CHEESE)

# draft stage (own 20) facing the camera at -y
STAGE = V(0, -28)
sb = STR.Batch("stage")
sb.box((12, 5, 0.8), (STAGE.x, STAGE.y, 0.4), M("stagewood", (0.25, 0.2, 0.18)))
sb.box((12, 0.3, 5), (STAGE.x, STAGE.y + 2.5, 2.9), GREENM)
sb.box((4.5, 0.2, 2.4), (STAGE.x, STAGE.y + 2.3, 3.4), INK)
sb.box((0.9, 0.7, 1.2), (STAGE.x - 2.5, STAGE.y - 0.8, 1.4), M("podium", (0.15, 0.17, 0.24)))
sb.done()
STR.sign_text("PICK 1", 0.9, GLD, (STAGE.x, STAGE.y + 2.15, 3.6))
STR.sign_text("DRAFT", 0.55, WHT_, (STAGE.x, STAGE.y + 2.15, 2.75))
STAGE_TOP = 0.8

# Lake Michigan, frozen (far away, its own little world)
LAKE = V(700, 0)
ib = STR.Batch("ice")
ib.box((400, 400, 0.2), (LAKE.x, LAKE.y, -0.1), M("ice", (0.84, 0.92, 0.98)))
SNOW = M("snow", (0.97, 0.98, 1.0)); PINE = [M("pine1", (0.12, 0.38, 0.24)), M("pine2", (0.16, 0.45, 0.28))]; TRK = M("trunk", (0.45, 0.3, 0.2))
for k in range(70):
    a = _R.uniform(0, TAU); r = _R.uniform(45, 110)
    x, y, h = LAKE.x + math.cos(a) * r, LAKE.y + math.sin(a) * r, _R.uniform(6, 11)
    ib.cyl(0.25 * h / 7, h * 0.25, (x, y, h * 0.12), TRK, seg=6)
    for j in range(3):
        rr = h * (0.3 - 0.07 * j); zc = h * (0.32 + 0.2 * j)
        ib.cyl(rr, h * 0.3, (x, y, zc), PINE[(j + k) % 2], seg=7, r2=rr * 0.25)
        ib.cyl(rr * 0.55, h * 0.08, (x, y, zc + h * 0.11), SNOW, seg=7, r2=rr * 0.2)
for k in range(30):
    a = _R.uniform(0, TAU); r = _R.uniform(25, 60)
    ib.ico(_R.uniform(1.0, 2.5), (LAKE.x + math.cos(a) * r, LAKE.y + math.sin(a) * r, 0.2), SNOW, sz=(1.4, 1.2, 0.5))
ib.done()
FISH = V(LAKE.x, LAKE.y + 9)                                  # the fishing party
WATERM = M("lakewater", (0.05, 0.22, 0.42))
HOLE_WATER = cyl(1.0, 0.03, (0, -3000, 0), WATERM, None, verts=24)
CRACKS = STR.Batch("cracks")
for k in range(10):
    a = k / 10 * TAU + 0.2
    L = _R.uniform(3.5, 7)
    CRACKS.box((0.07, L, 0.02), (FISH.x + math.cos(a) * L / 2, FISH.y + math.sin(a) * L / 2, 0.015), INK, rz=a - math.pi / 2)
CRACKS = CRACKS.done(); CRACKS.location = (0, -3000, 0)
CANNON_P = V(LAKE.x, LAKE.y - 9)
cn = STR.Batch("cannon")
cn.cyl(0.32, 2.4, (0, 0.6, 0.9), INK, seg=12, rot=(math.radians(-62), 0, 0))
for sx in (-1, 1):
    cn.cyl(0.5, 0.15, (sx * 0.45, 0, 0.5), M("cwheel", (0.4, 0.26, 0.15)), seg=12, rot=(0, math.pi / 2, 0))
CANNON = cn.done(); CANNON.location = CANNON_P
MUZZLE = CANNON_P + V(0, 0.6 + 1.2 * math.cos(math.radians(62)), 0.9 + 1.2 * math.sin(math.radians(62)))
BRAT = STR.Batch("brat"); BRAT.cyl(0.18, 0.9, (0, 0, 0), M("brat", (0.55, 0.3, 0.16)), seg=10, rot=(math.pi / 2, 0, 0))
for sy in (-1, 1):
    BRAT.ico(0.18, (0, sy * 0.45, 0), M("brat", (0.55, 0.3, 0.16)))
BRAT = BRAT.done(); BRAT.location = (0, -3000, -500)
BUCKETS = []
for k in range(5):
    BUCKETS.append(cyl(0.22, 0.42, (0, -3000, 0), M("bucket", (0.95, 0.5, 0.1)), None, verts=12))
HOLES = STR.Batch("holes")
for k in range(5):
    a = k / 5 * TAU
    HOLES.cyl(0.35, 0.02, (FISH.x + math.cos(a) * 2.1, FISH.y + math.sin(a) * 2.1, 0.012), WATERM, seg=14)
HOLES.done()

# ================================================================ props
BOOK = STR.Batch("rulebook"); BOOK.box((0.46, 0.08, 0.58), (0, 0, 0), M("bookred", (0.75, 0.1, 0.12))); BOOK.box((0.42, 0.09, 0.54), (0.02, -0.005, 0), WHT)
BOOK = BOOK.done()
CALC = STR.Batch("calc"); CALC.box((0.55, 0.08, 0.8), (0, 0, 0), M("calcbody", (0.18, 0.19, 0.22))); CALC.box((0.45, 0.09, 0.22), (0, 0, 0.24), M("calcscreen", (0.6, 0.75, 0.55)))
for i in range(3):
    for j in range(3):
        CALC.box((0.1, 0.1, 0.08), (-0.14 + 0.14 * i, -0.02, -0.02 - 0.14 * j), WHT)
CALC = CALC.done()
CALC_TXT = {}
for k, txt in (("9", "9"), ("15", "15")):
    o = STR.sign_text(txt, 0.16, (0.05, 0.08, 0.05), (0, 0, 0)); o.parent = CALC; o.location = (0, -0.06, 0.24); CALC_TXT[k] = o
DETON = STR.Batch("detonator"); DETON.box((0.4, 0.3, 0.3), (0, 0, 0), M("tnt", (0.75, 0.15, 0.1))); DETON.cyl(0.03, 0.4, (0, 0, 0.3), INK, seg=6)
DETON.box((0.36, 0.06, 0.06), (0, 0, 0.5), INK); DETON = DETON.done()
PAPER = STR.Batch("contract"); PAPER.box((0.42, 0.56, 0.01), (0, 0, 0), WHT); PAPER = PAPER.done()
TABLE = STR.Batch("table"); TABLE.box((1.6, 0.9, 0.08), (0, 0, 0.76), M("tablewood", (0.5, 0.34, 0.2)))
for sx in (-1, 1):
    for sy in (-1, 1):
        TABLE.cyl(0.04, 0.76, (sx * 0.7, sy * 0.35, 0.38), INK, seg=6)
TABLE = TABLE.done(); TABLE_P = V(-9, 2); TABLE.location = TABLE_P
PEN = cyl(0.015, 0.16, (0, -3000, 0), INK, None, verts=6)
FBALL = ico("football", 0.12, (0, -3000, -500), M("pigskin", (0.5, 0.26, 0.12)), None, 1); FBALL.scale = (0.85, 1.4, 0.85)
TROPHY = STR.Batch("trophy"); SILV = M("silver", (0.85, 0.87, 0.9), gloss=True)
TROPHY.cyl(0.16, 0.12, (0, 0, 0.06), INK, seg=10); TROPHY.cyl(0.05, 0.4, (0, 0, 0.32), SILV, seg=8, r2=0.03)
TROPHY.ico(0.12, (0, 0, 0.6), SILV, sz=(0.85, 1.4, 0.85)); TROPHY = TROPHY.done()
POWM = STR.glow("pow", (1.0, 0.95, 0.4), 5.0, alpha=0.9)
POW = ico("powburst", 0.3, (0, -3000, -500), POWM, None, 1)
SMOKEM = STR.glow("smoke", (0.85, 0.85, 0.85), 0.8, alpha=0.6)
SMOKE = [ico(f"smoke{k}", 0.4, (0, -3000, -500), SMOKEM, None, 1) for k in range(10)]
for o in SMOKE + [POW]:
    o.visible_shadow = False
SPL = [ico(f"spl{k}", 0.18, (0, -3000, -500), CHEESE, None, 1) for k in range(14)]
WSPL = [ico(f"wspl{k}", 0.16, (0, -3000, -500), M("wsplash", (0.6, 0.82, 1.0)), None, 1) for k in range(14)]
CONF = []
CCOLS = [M("cf1", GLD), M("cf2", GRN), M("cf3", WHT_), M("cf4", (0.9, 0.2, 0.3))]
for k in range(70):
    o = cube((0.12, 0.12, 0.02), (0, -3000, -500), CCOLS[k % 4]); o.visible_shadow = False
    o["seed"] = (_R.uniform(-5, 5), _R.uniform(-5, 5), _R.uniform(0, 3), _R.uniform(0, 6.28))
    CONF.append(o)
STARS = [ico(f"star{k}", 0.06, (0, -3000, -500), STR.glow("starm", (1.0, 0.9, 0.2), 4.0), None, 1) for k in range(3)]
FLOAT_HELM = []                                                 # helmets bobbing in the cheese
for k in range(9):
    b = STR.Batch(f"fhelm{k}"); b.box((0.55, 0.6, 0.42), (0, 0, 0.12), GOLDM); b.box((0.5, 0.04, 0.04), (0, 0.32, 0.05), M("fmask", (0.75, 0.76, 0.8)))
    FLOAT_HELM.append(b.done())

# ================================================================ cast
FACES = ("determined", "shocked", "hyped", "smug", "sad", "scared", "stern", "flop")
SKINS = [(0.45, 0.3, 0.2), (0.93, 0.77, 0.64), (0.6, 0.42, 0.3), (0.36, 0.24, 0.16), (0.9, 0.73, 0.6), (0.75, 0.55, 0.4)]


def BG(name, h, kit, look, faces=FACES):
    g = Goof(name, h, kit, look, faces=faces)
    if WORLD_CFG.get("style") == "diorama":
        blockify(g, kit, look)
    return g


PKR = dict(football=True, helmet=GLD, jersey=GRN, trim=GLD, shorts=GLD, socks=GRN, shoes=WHT_, sleeves=True)
OPP = dict(football=True, helmet=WHT_, jersey=RED_, trim=WHT_, shorts=WHT_, socks=RED_, shoes=WHT_, sleeves=True)
SUIT = dict(jersey=(0.15, 0.17, 0.24), sleeves=True, trim=(0.95, 0.95, 0.95), pants=(0.15, 0.17, 0.24), shoes=(0.08, 0.06, 0.05))
gm = BG("gm", 1.8, SUIT, dict(skin=(0.93, 0.77, 0.64), hair=(0.55, 0.55, 0.58), hair_style="short", build=1.25))
com = BG("commish", 1.82, dict(SUIT, jersey=(0.3, 0.32, 0.36), pants=(0.3, 0.32, 0.36)), dict(skin=(0.9, 0.72, 0.6), hair=(0.68, 0.68, 0.7), hair_style="short", build=1.1))
OL = [BG(f"ol{i}", 1.95, PKR, dict(skin=SKINS[i % 6], build=1.6), ("hyped",)) for i in range(9)]
ICE = [BG(f"ice{i}", 1.8 + 0.05 * (i % 2), PKR, dict(skin=SKINS[(i + 2) % 6], build=1.0 + 0.1 * (i % 3)), ("smug", "scared")) for i in range(5)]
mascot = BG("mascot", 1.8, dict(jersey=GLD, sleeves=True, pants=GLD, shoes=(0.9, 0.55, 0.1)), dict(skin=(0.93, 0.77, 0.64)), ("hyped", "scared"))
fan = BG("cheesehead", 1.78, dict(jersey=GRN, sleeves=True, pants=(0.2, 0.25, 0.4), shoes=WHT_), dict(skin=(0.93, 0.77, 0.64), hair=(0.35, 0.2, 0.1), hair_style="short", build=1.3), ("hyped", "scared"))
DEF = [BG(f"def{i}", 1.92, OPP, dict(skin=SKINS[(i + 1) % 6], build=1.4), ("determined", "shocked", "flop")) for i in range(4)]
WD.settle()
CW = STR.Batch("cheesecostume")                                   # the mascot: a giant cheese wedge with holes
CW.box((0.95, 0.75, 1.0), (0, 0, 0.0), CHEESE)
for p_ in [(-0.2, -0.38, 0.2), (0.25, -0.38, -0.15), (0.0, -0.38, -0.32)]:
    CW.cyl(0.1, 0.04, p_, M("cheesehole", (0.85, 0.5, 0.05)), seg=10, rot=(math.pi / 2, 0, 0))
CWO = CW.done(); CWO.parent = mascot.torso; CWO.location = (0, 0, 0.3 * mascot.s); CWO.rotation_euler = (0, 0, math.pi)
for g_, sz in ((fan, 0.5), (mascot, 0.0)):
    if sz:
        hb = STR.Batch(g_.root.name + "_wedge"); hb.box((0.55, 0.45, 0.2), (0, 0, 0), CHEESE)
        hb.box((0.55, 0.06, 0.32), (0, -0.2, 0.1), CHEESE)
        wo = hb.done(); wo.parent = g_.neck; wo.location = (0, 0, 0.74 * g_.s); wo.visible_shadow = False
PEOPLE = [gm, com, mascot, fan] + OL + ICE + DEF
GT = goose_template("goose_tpl")
GOOSE = hero_goose(GT, "goose")
GH = STR.Batch("goosehelm"); GH.box((0.26, 0.3, 0.2), (0, 0, 0), GOLDM); GH.box((0.22, 0.03, 0.03), (0, 0.17, -0.06), M("fmask", (0.75, 0.76, 0.8)))
GHO = GH.done(); GHO.parent = GOOSE; GHO.location = (0, 0.4, 1.24); GHO.visible_shadow = False
GHOSTS = []
for k in range(9):
    gh = STR.ghost(f"ghost{k}")
    hb = STR.Batch(f"ghelm{k}"); hb.box((0.8, 0.8, 0.36), (0, 0, 0), GOLDM); hb.box((0.7, 0.04, 0.05), (0, 0.42, -0.2), M("fmask", (0.75, 0.76, 0.8)))
    ho = hb.done(); ho.parent = gh; ho.location = (0, 0, 1.12)
    GHOSTS.append(gh)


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


def ghost_place(k, p, t, s=1.0, face=0.0, tilt=0.0):
    gh = GHOSTS[k]
    gh.location = p + V(0, 0, 0.1 * math.sin(t * 3 + k * 1.3))
    gh.rotation_mode = "XYZ"; gh.rotation_euler = (math.radians(tilt), 0, -math.radians(face)); gh.scale = (s, s, s)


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


def reset(t):
    for p in PEOPLE:
        if not p.root.visible_get() and p not in (gm,):
            continue
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    park(BOOK, CALC, DETON, PAPER, PEN, FBALL, TROPHY, BRAT, POW, HOLE_WATER, CRACKS, FLOOD, WAVE, *SMOKE, *SPL, *WSPL, *CONF, *STARS, *FLOAT_HELM, *BUCKETS)
    for gh in GHOSTS:
        gh.location = (0, -3000, -500); gh.scale = (0, 0, 0)
    GOOSE.location = (0, -3000, -500); GOOSE.rotation_mode = "XYZ"; GOOSE.rotation_euler = (0, 0, 0); GOOSE.scale = (1, 1, 1)
    CHEESE_TOP.location = (VAT.x, VAT.y, VAT_H + 0.02); CHEESE_TOP.scale = (1, 1, 1)
    for o in CALC_TXT.values():
        o.hide_render = True


# ================================================================ shots
def s01_rule(t):
    """the GM at midfield reading the rulebook, the hook over a wide of the stadium"""
    reset(t)
    gp = V(-2.0, -6.0)
    stand(gm, gp, 15, "smug" if t > B["fifteen"] else "determined", armL=(35, -14), armR=(35, -14), elL=55, elR=55, head=14)
    hold2(BOOK, gm, face=15); BOOK.location.z -= 0.15; BOOK.rotation_euler.x = math.radians(-35)
    if t < 4.3:                                                         # crane down over Lambeau onto the GM
        u = ease(clamp(t / 4.3))
        cam(vlerp(V(-20, -45, 38), gp + V(2.2, 4.4, 2.3), u), vlerp(V(0, 0, 0), gp + V(0, 0, 1.3), u), lerp(22, 30, u))
    else:
        hd = head_of(gm)
        u = ease(clamp((t - 4.3) / 4.5))
        cam(gp + V(2.2, 4.4, 2.3) + V(0, -0.8 * u, -0.2 * u), hd + V(0, 0, -0.55), lerp(30, 34, u))


def lineman_path(i, t):
    """lineman i trots in from the sideline and leaps into the vat: (pos, airborne, landed)"""
    tj = B["jump0"] + i * 0.36
    x0 = VAT.x - 8 + i * 2.0
    start = V(x0, VAT.y - 12)
    edge = V(VAT.x + (i - 4) * 0.5, VAT.y - VAT_R - 1.2)
    if t < tj - 1.6:
        return start, False, False
    if t < tj:
        u = clamp((t - (tj - 1.6)) / 1.6)
        return start.lerp(edge, u), False, False
    u = clamp((t - tj) / 0.55)
    inside = V(VAT.x + (i - 4) * 0.45, VAT.y + (i % 3 - 1) * 0.8, VAT_H - 1.2)
    q = edge.lerp(inside, u) + V(0, 0, 4 * 2.8 * u * (1 - u))
    if u < 1:
        q.z += lerp(0, VAT_H - 1.2, u) * 0
        return q, True, False
    return inside, True, True


def helmet_bob(i, t, center, r_):
    a = i / 9 * TAU + 0.3
    return center + V(math.cos(a) * r_, math.sin(a) * r_, 0) + V(0, 0, 0.05 * math.sin(t * 4 + i))


def s02_cheese(t):
    reset(t)
    tt = B["tsunami"]
    if t < tt:
        stand(gm, CHAIR_TOP + V(0, 0, 0), 230, "smug", armL=(30, 20), armR=(70, -10), elR=30)
        gm.root.location.z = CHAIR_TOP.z; WD.settle()
        for i, g in enumerate(OL):
            p, air, landed = lineman_path(i, t)
            if landed:
                FLOAT_HELM[i].location = helmet_bob(i, t, V(VAT.x, VAT.y, VAT_H + 0.02), 1.6)
                continue
            if air:
                g.set_face("hyped")
                g.pose(0, 0, 0, armL=(0, 150), armR=(0, 150), legL=-30, legR=20, knL=40, knR=20)
                g.root.location = p; g.root.rotation_euler = (0, 0, 0); WD.settle()
            else:
                walk(g, p, 0, t + i, "hyped", run=True)
            splash(SPL, t, B["jump0"] + i * 0.36 + 0.55, V(VAT.x, VAT.y, VAT_H), 0.5, 4)
        if t < B["jump0"] + 0.8:
            cam(V(VAT.x - 9, VAT.y - 18, 3.2), V(VAT.x - 1, VAT.y - 3, 1.5), 24)
        else:
            cam(V(VAT.x - 7.5, VAT.y - 10, 5.5), V(VAT.x, VAT.y, 1.8), 26)
        return
    # CHEESE TSUNAMI: the vat bursts, a wave of nacho cheese rolls across Lambeau, nine helmets riding it
    a = t - tt
    R_ = VAT_R + 26 * (1 - math.exp(-a * 1.3))
    FLOOD.location = (VAT.x, VAT.y, 0.12); FLOOD.scale = (R_, R_, 1)
    hw_ = max(0.0, 1.8 * math.exp(-a * 0.9))
    WAVE.location = (VAT.x, VAT.y, hw_ / 2); WAVE.scale = (R_ + 0.05, R_ + 0.05, max(0.01, hw_))
    CHEESE_TOP.location = (VAT.x, VAT.y, max(0.3, VAT_H + 0.02 - 2.0 * a)) if a < 0.2 else (0, -3000, 0)
    for i in range(9):
        FLOAT_HELM[i].location = helmet_bob(i, t, V(VAT.x, VAT.y, 0.22), min(R_ - 1.0, 2 + 5 * a + i * 0.4))
        FLOAT_HELM[i].rotation_euler = (0.2 * math.sin(t * 3 + i), 0.2 * math.cos(t * 2 + i), i * 0.7 + t * 0.4)
    if t < B["fb1"]:
        stand(gm, CHAIR_TOP, 230, "shocked", armL=(40, 30), armR=(40, 30), elL=30, elR=30)
        gm.root.location.z = CHAIR_TOP.z; WD.settle()
        cam(V(VAT.x - 18, VAT.y - 24, 9), V(VAT.x, VAT.y, 0.5), 24, amp=0.08 if a < 0.6 else 0.0, t=t)
    else:                                                               # HOLY FUCKING SHIT: arms up on the lifeguard chair
        arms_up(gm, CHAIR_TOP, 230, t=t, z=CHAIR_TOP.z)
        cam(CHAIR_TOP + V(-3.4, -4.2, -0.6), CHAIR_TOP + V(0, 0, 1.1), 26)


COM_P = V(-4.0, -10.0); GM_P = V(-2.3, -10.0)


def s03_count(t):
    reset(t)
    FLOOD.location = (VAT.x, VAT.y, 0.12); FLOOD.scale = (VAT_R + 26, VAT_R + 26, 1)
    for i in range(9):
        FLOAT_HELM[i].location = helmet_bob(i, t, V(VAT.x, VAT.y, 0.22), 6 + i * 1.1)
        FLOAT_HELM[i].rotation_euler = (0.2 * math.sin(t * 3 + i), 0.2 * math.cos(t * 2 + i), i * 0.7)
    show = t > B["calc"]
    stand(com, COM_P, 90, "stern", armL=(70, -12) if show else (5, 8), armR=(70, -12) if show else (5, 8), elL=50, elR=50, head=8)
    if show:
        hold2(CALC, com, face=0)
        CALC_TXT["15" if t > B["need"] else "9"].hide_render = t < B["nine"] - 0.2
    sad = t > B["near"]
    stand(gm, GM_P, 270, "sad" if sad else "smug", lean=18 if t > B["fuck"] else 0, head=25 if t > B["fuck"] else 0,
          armL=(5, 8), armR=(5, 8))
    if t < B["nine"] - 0.3:
        cam(V(-3.15, -15.5, 1.7), V(-3.15, -10.0, 1.35), 28)
    elif t < B["near"]:                                                 # the calculator
        WD.settle(); c = CALC.matrix_world.translation
        cam(c + V(0.0, -1.6, 0.12), c + V(0, 0, 0.05), 34)
    else:
        hd = head_of(gm)
        cam(hd + V(-1.9, -0.9, -0.1), hd + V(0, 0, -0.35), 30)


def fish_spot(k):
    a = k / 5 * TAU
    return FISH + V(math.cos(a) * 2.9, math.sin(a) * 2.9)


def brat_pos(t):
    t0, t1 = B["fire"], B["hit"]
    if not (t0 <= t < t1):
        return None
    u = (t - t0) / (t1 - t0)
    return MUZZLE.lerp(V(FISH.x, FISH.y, 0.2), u) + V(0, 0, 4 * 9 * u * (1 - u))


def s04_ice(t):
    reset(t)
    th = B["hit"]
    a = t - th
    for k, g in enumerate(ICE):
        sp = fish_spot(k)
        face = math.degrees(math.atan2(FISH.x + math.cos(k / 5 * TAU) * 2.1 - sp.x, FISH.y + math.sin(k / 5 * TAU) * 2.1 - sp.y))
        sink = 0.0 if a < 0.15 else min(3.0, (a - 0.15) * 4.0)
        BUCKETS[k].location = (sp.x, sp.y, 0.21 - sink)
        if sink < 2.8:
            sit_at(g, V(sp.x, sp.y, 0.45 - sink), face, "scared" if a > -0.4 else "smug", armR=(50, 10), elR=30, armL=(30 if a < 0 else 150, 10))
            if a > 0.1:
                g.root.rotation_euler.x += math.radians(25 * math.sin(a * 6 + k)); WD.settle()
    if a >= 0:
        CRACKS.location = (0, 0, 0)
        r = min(5.2, 0.5 + a * 14)
        HOLE_WATER.location = (FISH.x, FISH.y, 0.02); HOLE_WATER.scale = (r, r, 1)
        splash(WSPL, t, th + 0.12, V(FISH.x, FISH.y, 0.05), 1.2, 7)
        impact(t, th, V(FISH.x, FISH.y, 0.8), 2.5, 0.3)
    q = brat_pos(t)
    if q is not None:
        BRAT.location = q; BRAT.rotation_euler = (t * 9, t * 5, 0)
    fired = t >= B["fire"]
    if fired and t < B["fire"] + 1.4:
        puffs(t, B["fire"], MUZZLE, 6, 0.6, 1.2, 1.2)
    gpos = CANNON_P + V(1.4, -0.6)
    if t < B["fb3"]:
        stand(gm, gpos, 20, "determined" if not fired else "hyped", armR=(60, 10), elR=20, armL=(20, 10))
    else:
        arms_up(gm, gpos, 200, t=t)
    if t < B["cracks"]:                                                 # the fishing party (slow orbit)
        ang = 0.4 + 0.04 * (t - B["s04"])
        cam(FISH + V(math.sin(ang) * 9, -math.cos(ang) * 9, 3.2), FISH + V(0, 0, 0.6), 24)
    elif t < B["fire"] + 0.35:                                          # behind the GM and the bratwurst cannon
        cam(CANNON_P + V(-2.4, -4.8, 1.9), FISH + V(0, 0, 1.0), 26)
    elif t < B["fourteen"]:                                             # side: the brat arcing in, KABOOM
        cam(V(LAKE.x - 12, LAKE.y + 1, 3.6), V(LAKE.x, LAKE.y + 4, 3.0), 26, amp=0.1 if 0 <= a < 0.5 else 0.0, t=t)
    elif t < B["fb3"]:                                                  # fourteen: helmets in the hole
        for k in range(5):
            FLOAT_HELM[k].location = FISH + V(math.cos(k * 1.3) * 1.6, math.sin(k * 1.3) * 1.6, 0.08 + 0.04 * math.sin(t * 4 + k))
        cam(FISH + V(-3.5, -7.5, 6.5), FISH + V(0, 0, 0), 26)
    else:
        cam(gpos + V(0.8, -3.6, 0.9), gpos + V(0, 0, 1.2), 26)


SIDE = V(HW + 2.2, 4.0)


def s05_fans(t):
    reset(t)
    tb = B["boom"]
    a = t - tb
    mp, fp = SIDE + V(0.2, 1.2), SIDE + V(0.4, -0.6)
    for g, p, k in ((mascot, mp, 0), (fan, fp, 1)):
        if a < 0:
            stand(g, p, 250, "hyped", armL=(0, 140 if k else 40), armR=(0, 140), elL=10, elR=10)
        elif a < 2.2:                                                   # BOOM: flung spinning into the sky
            g.set_face("scared")
            g.pose(0, 0, 0, armL=(0, 160), armR=(0, 160), legL=-30, legR=30)
            g.root.location = p + V(3.0 * a * (1 if k else 0.6), (2.0 if k else -1.0) * a, 14 * a - 4.9 * a * a)
            g.root.rotation_euler = (a * 7, a * 5 * (1 if k else -1), 0); WD.settle()
    impact(t, tb, (mp + fp) / 2 + V(0, 0, 1.0), 4.0, 0.45)
    puffs(t, tb, (mp + fp) / 2, 10, 2.0, 1.6, 2.0)
    gp = V(HW - 6.0, 1.5)
    pushed = a >= -0.05
    gm.set_face("smug" if t < B["commish"] else "shocked")
    if t < B["fb4"]:
        gm.pose(gp.x, gp.y, 75, armL=(50, -15), armR=(50, -15), elL=60, elR=60, lean=lerp(0, 18, 1.0 if pushed else 0.0), head=10)
        WD.settle()
        hL = gm.limbs["L"]["hand"].matrix_world.translation; hR = gm.limbs["R"]["hand"].matrix_world.translation
        DETON.location = (hL + hR) / 2 + V(0, 0, -0.35); DETON.rotation_euler = (0, 0, -math.radians(75))
    else:                                                               # ARE YOU SHITTING ME: hopping mad
        hop = abs(math.sin((t - B["fb4"]) * 9)) * 0.35
        gm.set_face("stern")
        gm.pose(gp.x, gp.y, 75, z=hop, armL=(20, 120 + 25 * math.sin(t * 18)), armR=(20, 120 - 25 * math.sin(t * 18)), elL=70, elR=70, head=-10)
        DETON.location = gp + V(0.6, 0.4, 0.15)
    if t >= B["commish"]:
        stand(com, gp + V(1.2, -1.6), 10, "stern", armL=(5, 8), armR=(60 + 30 * math.sin(t * 8), -20), elR=30)
    if t < B["blows"]:
        cam(gp + V(-1.6, -2.4, 1.7), SIDE + V(0, 0.3, 1.2), 30)
    elif t < B["commish"]:                                              # the boom, wide
        cam(V(HW - 8, -6, 2.5), SIDE + V(0, 1, 2.0 + max(0, a) * 3.0), 26, amp=0.12 if 0 <= a < 0.5 else 0.0, t=t)
    else:
        cam(gp + V(-0.6, -5.6, 1.7), gp + V(0.6, -0.8, 1.2), 26)


def s06_gm(t):
    reset(t)
    ts, tr, tj, tsp = B["signs"], B["run"], B["jump"], B["splash"]
    if t < tr:                                                           # one-day contract
        stand(gm, TABLE_P + V(0, -0.75), 0, "smug", armL=(50, -10), armR=(55 + 8 * math.sin(t * 14), -14), elL=50, elR=50, lean=20, head=20)
        PAPER.location = TABLE_P + V(0, 0, 0.81)
        hold(PEN, gm, off=(0, 0.02, -0.06), rot=(0.4, 0, 0))
        stand(com, TABLE_P + V(1.4, 0.4), 230, "stern", armL=(5, 8), armR=(5, 8))
        cam(TABLE_P + V(-1.8, -2.8, 1.9), TABLE_P + V(0, 0, 0.95), 28)
        return
    run0, take = TABLE_P + V(0, -0.75), V(VAT.x - 2.0, VAT.y - VAT_R - 3.0)
    if t < tj:                                                          # sprint at the vat
        u = clamp((t - tr) / (tj - tr))
        p = run0.lerp(take, u)
        walk(gm, p, math.degrees(math.atan2(take.x - run0.x, take.y - run0.y)), t, "hyped", run=True)
        cam(p + V(-4.0, -3.5, 1.6), p + V(1.5, 2.0, 1.0), 24)
        return
    if t < tsp:                                                         # CANNONBALL
        u = clamp((t - tj) / (tsp - tj))
        q = V(take.x, take.y, 0.4).lerp(V(VAT.x, VAT.y, VAT_H + 0.2), u) + V(0, 0, 4 * 5.0 * u * (1 - u))
        tuck(gm, q, 30, rot=u * 4.5)
        cam(V(VAT.x - 9, VAT.y - 7, 4.5), V(VAT.x - 0.8, VAT.y - 1.5, 4.2), 24)
        return
    splash(SPL, t, tsp, V(VAT.x, VAT.y, VAT_H), 1.4, 7)
    CHEESE_TOP.location = (VAT.x, VAT.y, VAT_H + 0.02 + 0.08 * math.sin((t - tsp) * 9) * math.exp(-(t - tsp)))
    FLOAT_HELM[0].location = V(VAT.x + 0.4, VAT.y, VAT_H)                # the GM's slicked hair? no: a lone tie floats. keep a helmet-free top
    FLOAT_HELM[0].location = (0, -3000, -500)
    WD.settle()
    if t < B["draft"]:
        cam(V(VAT.x - 9, VAT.y - 7, 4.5), V(VAT.x - 0.8, VAT.y - 1.5, 3.0), 24, amp=0.08 if t - tsp < 0.4 else 0.0, t=t)
    else:                                                               # DISASTER DRAFT: the whole stadium, low and wide
        cam(V(VAT.x - 16, VAT.y - 26, 2.5), V(VAT.x, VAT.y, 4.0), 22)


def play_pos(t):
    """the goose's touchdown run: midfield -> end zone"""
    t0, t1 = B["play"], B["sb"] - 0.35
    u = clamp((t - t0) / (t1 - t0))
    return V(0.0 + 2.5 * math.sin(u * 3), lerp(5, GL + EZ * 0.5, u))


def s07_draft(t):
    reset(t)
    if t < B["play"]:                                                   # the draft stage: "...the goose"
        stand(com, STAGE + V(-2.5, -0.3), 180, "stern" if t < B["goose"] else "shocked", z=STAGE_TOP,
              armR=(80, 30) if t >= B["select"] else (5, 8), elR=10, armL=(5, 8))
        if t >= B["goose"] - 0.1:
            u = clamp((t - B["goose"] + 0.1) / 0.8)
            waddle(GOOSE, t, STAGE.x + lerp(3.6, 0.6, u), STAGE.y - 0.4, 270 if u < 1 else 180, 1.0, 1.15, z=STAGE_TOP)
        if t < B["select"]:
            cam(STAGE + V(-1.0, -11, 2.4), STAGE + V(-1.0, 0, 2.5), 26)
        else:
            cam(STAGE + V(0.0, -7.5, 1.7), STAGE + V(-0.8, 0, 1.8), 24)
        return
    if t < B["sb"]:                                                     # the play: ghost O-line in front, defenders bounce off
        gp = play_pos(t)
        waddle(GOOSE, t, gp.x, gp.y, 0, 1.6, 1.15)
        WD.settle()
        FBALL.location = GOOSE.matrix_world @ V(0.22, 0.15, 0.55); FBALL.rotation_euler = (0.3, 0, 0)
        for k in range(9):
            row = k // 3; col = k % 3
            ghost_place(k, gp + V(-1.6 + col * 1.6, 2.2 + row * 1.1, 0.25), t, 1.1, face=0, tilt=-15)
        for i, d in enumerate(DEF):
            dp = V(-3.0 + i * 2.0, GL - 6 - (i % 2) * 6)
            hit_t = B["play"] + (dp.y - 5) / (GL + EZ * 0.5 - 5) * (B["sb"] - 0.35 - B["play"])
            if t < hit_t - 0.5:
                d.set_face("determined"); d.pose(dp.x, dp.y, 180, crouch=0.15, lean=25, armL=(60, 20), armR=(60, 20))
            elif t < hit_t:                                             # dives straight THROUGH a ghost
                u = (t - hit_t + 0.5) / 0.5
                d.set_face("shocked"); d.pose(0, 0, 0, armL=(170, 0), armR=(170, 0), legL=-10, legR=10)
                d.root.location = dp + V(0, -2.5 * u, 0.5 + 0.6 * math.sin(u * math.pi)); d.root.rotation_euler = (-math.radians(70 * u), 0, math.pi); WD.settle()
            else:
                lie(d, dp.x, dp.y - 3.0, 0, "flop")
        if t < B["tackle"]:
            cam(gp + V(-6.5, -6.0, 2.6), gp + V(0, 3.0, 0.8), 24)
        else:
            cam(gp + V(7.0, 1.0, 1.6), gp + V(0, 2.0, 0.8), 26)
        return
    # Super Bowl: goose on the stage... in the end zone, trophy, confetti, the ghost line around him
    ez = V(0, GL + EZ * 0.5)
    waddle(GOOSE, t, ez.x, ez.y, 180, 0.5, 1.2)
    WD.settle()
    TROPHY.location = GOOSE.matrix_world @ V(0.32, 0.28, 0.55); TROPHY.scale = (1.5, 1.5, 1.5)
    for k in range(9):
        a = math.radians(-70 + k * 17.5)
        ghost_place(k, ez + V(math.sin(a) * 3.0, math.cos(a) * 3.0 + 0.8, 0.3 + 0.25 * abs(math.sin(t * 5 + k))), t, 1.0, face=180)
    confetti(t, B["sb"] - 0.2, ez)
    if t < B["fb5"]:
        cam(ez + V(0.8, -5.0, 1.6), ez + V(0, 0, 1.4), 26)
    else:                                                               # holy fucking shit (whisper): close on the champ
        cam(ez + V(0.6, -3.2, 1.1), ez + V(0, 0, 1.25), 28)


# per-shot groups: characters a shot doesn't use are excluded from the view layer, so every settle() evaluates
# ~200 objects instead of ~1200 (the farm's 2-CPU containers were spending 3+ s a frame on scene updates)
def _group(name, roots):
    col = bpy.data.collections.new(name); SC.collection.children.link(col)
    for r in roots:
        for o in [r] + list(r.children_recursive):
            for c in list(o.users_collection):
                c.objects.unlink(o)
            col.objects.link(o)
    return name


GROUPS = {
    "g_ol": _group("g_ol", [g.root for g in OL] + FLOAT_HELM[:0]),
    "g_ice": _group("g_ice", [g.root for g in ICE]),
    "g_fans": _group("g_fans", [mascot.root, fan.root]),
    "g_def": _group("g_def", [g.root for g in DEF]),
    "g_ghosts": _group("g_ghosts", GHOSTS),
    "g_com": _group("g_com", [com.root]),
}
NEED = {"s01_rule": (), "s02_cheese": ("g_ol",), "s03_count": ("g_com",), "s04_ice": ("g_ice",), "s05_fans": ("g_fans", "g_com"),
        "s06_gm": ("g_com",), "s07_draft": ("g_com", "g_def", "g_ghosts")}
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


SHOTS = [
    ("s01_rule", 0.0, B["s02"], s01_rule, False),
    ("s02_cheese", B["s02"], B["s03"], s02_cheese, False),
    ("s03_count", B["s03"], B["s04"], s03_count, False),
    ("s04_ice", B["s04"], B["s05"], s04_ice, False),
    ("s05_fans", B["s05"], B["s06"], s05_fans, False),
    ("s06_gm", B["s06"], B["s07"], s06_gm, False),
    ("s07_draft", B["s07"], DUR, s07_draft, False),
]
SHOTS = [(n, a_, b_, _wrap(n, fn), st) for n, a_, b_, fn, st in SHOTS]
if os.environ.get("CAMOVR"):
    _c = [float(v) for v in os.environ["CAMOVR"].split(",")]
    SHOTS = [(n, a_, b_, (lambda f: (lambda t: (f(t), cam(V(*_c[:3]), V(*_c[3:6]), _c[6]))))(fn), st) for n, a_, b_, fn, st in SHOTS]
if __name__ == "__main__":
    run(SHOTS, DUR)
