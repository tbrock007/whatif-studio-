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
WOOD = M("wood", (0.5, 0.32, 0.18))
# press conference stage (own 20) facing the camera at -y; the draft happens here later too
STAGE = V(0, -28)
sb = STR.Batch("stage")
sb.box((12, 5, 0.8), (STAGE.x, STAGE.y, 0.4), M("stagewood", (0.25, 0.2, 0.18)))
sb.box((12, 0.3, 5), (STAGE.x, STAGE.y + 2.5, 2.9), GREENM)
sb.box((4.5, 0.2, 2.4), (STAGE.x, STAGE.y + 2.3, 3.4), INK)
sb.box((0.9, 0.7, 0.95), (STAGE.x, STAGE.y - 0.95, 1.27), M("podium", (0.15, 0.17, 0.24)))
for k in range(3):
    sb.cyl(0.02, 0.35, (STAGE.x - 0.25 + 0.25 * k, STAGE.y - 1.1, 1.88), INK, seg=6, rot=(math.radians(-30), 0, 0))
    sb.ico(0.06, (STAGE.x - 0.25 + 0.25 * k, STAGE.y - 1.2, 2.03), INK)
sb.done()
PRESS_TXT = STR.sign_text("PRESS", 0.8, GLD, (STAGE.x, STAGE.y + 2.15, 3.55))
DRAFT_TXT = STR.sign_text("PICK 1", 0.9, GLD, (STAGE.x, STAGE.y + 2.15, 3.55))
STAGE_TOP = 0.8
CHAIRS = STR.Batch("pchairs")
REP_SEATS = [V(-2.2, -34.0), V(0.0, -34.6), V(2.2, -34.0)]
for p_ in REP_SEATS:
    CHAIRS.box((0.55, 0.55, 0.08), (p_.x, p_.y, 0.48), M("chairm", (0.75, 0.15, 0.12)))
    CHAIRS.box((0.55, 0.08, 0.6), (p_.x, p_.y - 0.27, 0.8), M("chairm", (0.75, 0.15, 0.12)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            CHAIRS.cyl(0.025, 0.48, (p_.x + sx * 0.24, p_.y + sy * 0.24, 0.24), INK, seg=5)
CHAIRS.done()
TRAP_P = V(0.0, -31.8)                                      # the trap door in front of the stage
TRAPDOOR = cube((1.3, 1.3, 0.06), (0, -3000, 0), M("trapdoor", (0.35, 0.25, 0.15)))
HOLE = cube((1.3, 1.3, 0.02), (0, -3000, 0), INK)

# the cheese catapult at midfield
CATA = V(0, 4)
cb = STR.Batch("catapult")
cb.box((3.2, 5.0, 0.5), (CATA.x, CATA.y, 0.45), WOOD)
for sx in (-1, 1):
    cb.box((0.35, 0.35, 3.2), (CATA.x + sx * 1.2, CATA.y + 0.6, 2.0), WOOD)
    cb.cyl(0.6, 0.25, (CATA.x + sx * 1.6, CATA.y - 2.0, 0.6), WOOD, seg=10, rot=(0, math.pi / 2, 0))
    cb.cyl(0.6, 0.25, (CATA.x + sx * 1.6, CATA.y + 2.0, 0.6), WOOD, seg=10, rot=(0, math.pi / 2, 0))
cb.box((2.8, 0.35, 0.35), (CATA.x, CATA.y + 0.35, 3.5), WOOD)
cb.done()
ARM = empty("cata_arm"); ARM.location = (CATA.x, CATA.y + 0.6, 1.4)
ab = STR.Batch("arm"); ab.box((0.4, 7.0, 0.35), (0, -2.6, 0), WOOD)
ab.cyl(1.5, 0.6, (0, -6.0, 0.35), CHEESE, seg=16)              # the cheese-wheel bucket
ARMO = ab.done(); ARMO.parent = ARM
BUCKET_LOCAL = V(0, -6.0, 0.9)
SUN_P = V(30, 520, 260)
SUN = sphere(45.0, (SUN_P.x, SUN_P.y, SUN_P.z), STR.glow("sunm", (1.0, 0.45, 0.08), 1.6), None, seg=24)
SUN.visible_shadow = False

# the team plane (its own little airport, far away)
AIR = V(-700, 0)
pb = STR.Batch("airport")
pb.box((300, 300, 0.2), (AIR.x, AIR.y, -0.1), M("tarmac", (0.2, 0.21, 0.23)))
pb.box((14, 260, 0.02), (AIR.x, AIR.y, 0.01), M("runway", (0.12, 0.12, 0.13)))
for k in range(20):
    pb.box((0.5, 5, 0.02), (AIR.x, AIR.y - 120 + k * 13, 0.025), WHT)
PW = M("planew", (0.95, 0.95, 0.96))
pb.cyl(2.2, 26, (AIR.x, AIR.y + 6, 4.0), PW, seg=16, rot=(math.pi / 2, 0, 0))
pb.ico(2.2, (AIR.x, AIR.y + 19, 4.0), PW, sz=(1, 1.4, 1))
pb.box((30, 5, 0.4), (AIR.x, AIR.y + 6, 3.2), PW)
pb.box((0.4, 4, 5), (AIR.x, AIR.y - 6, 7.5), GREENM)
pb.box((4.45, 26, 0.6), (AIR.x, AIR.y + 6, 4.2), GREENM)
for sx in (-1, 1):
    pb.cyl(1.25, 3.6, (AIR.x + sx * 7, AIR.y + 7, 2.0), M("engine", (0.75, 0.76, 0.8)), seg=16, rot=(math.pi / 2, 0, 0))
    pb.cyl(1.05, 0.1, (AIR.x + sx * 7, AIR.y + 8.85, 2.0), INK, seg=16, rot=(math.pi / 2, 0, 0))
for k in range(8):
    pb.cyl(0.25, 0.25, (AIR.x - 1.4 + 0.4 * k, AIR.y + 15, 4.8), M("windows", (0.2, 0.35, 0.5)), seg=8, rot=(0, math.pi / 2, 0))
pb.done()
INTAKE = V(AIR.x - 7, AIR.y + 8.9, 2.0)
FAN = cyl(1.0, 0.08, (INTAKE.x, INTAKE.y - 0.05, INTAKE.z), STEEL, None, verts=8)
FAN.rotation_euler = (math.pi / 2, 0, 0)

# storm cloud + lightning over the long snapper (midfield, the other 40)
SNAP_P = V(6, 18)
stb = STR.Batch("storm")
for k in range(9):
    stb.ico(_R.uniform(2.0, 3.2), (SNAP_P.x + _R.uniform(-3, 3), SNAP_P.y + _R.uniform(-2, 2), 14 + _R.uniform(-0.6, 0.6)), M("stormc", (0.3, 0.31, 0.36)), sz=(1.3, 1, 0.7))
STORM = stb.done(); STORM.visible_shadow = False
BOLTS = []
for b_ in range(2):
    bb = STR.Batch(f"bolt{b_}"); BM_ = STR.glow(f"boltm{b_}", (0.85, 0.9, 1.0), 12.0)
    pts = [(0.0, 13.0)]
    while pts[-1][1] > 1.6:
        pts.append((pts[-1][0] + _R.uniform(-0.9, 0.9), pts[-1][1] - _R.uniform(1.2, 2.2)))
    pts[-1] = (pts[-1][0], 0.6)
    ye = pts[-1][0]
    pts = [(y - ye * (13.0 - z) / 12.4, z) for y, z in pts]           # ends right on the snapper
    for (y0, z0), (y1, z1) in zip(pts, pts[1:]):
        bb.box((0.2, 0.2, math.hypot(y1 - y0, z1 - z0) + 0.1), (0, (y0 + y1) / 2, (z0 + z1) / 2), BM_, rx=math.atan2(y1 - y0, z0 - z1))
    bo = bb.done(); bo.visible_shadow = False; bo.location = (0, -3000, 0); BOLTS.append(bo)

# the 40-foot bratwurst (sideline)
BRAT_P = V(-HW + 3.0, 30)
BRAT_PIV = empty("brat_pivot"); BRAT_PIV.location = (BRAT_P.x, BRAT_P.y, 0)
BRATM = M("bratskin", (0.62, 0.33, 0.16))
bw = STR.Batch("bratmonster")
bw.cyl(1.7, 9.0, (0, 0, 5.2), BRATM, seg=16)
bw.ico(1.7, (0, 0, 9.7), BRATM, sz=(1, 1, 0.8)); bw.ico(1.7, (0, 0, 0.7), BRATM, sz=(1, 1, 0.5))
for sx in (-1, 1):
    bw.ico(0.55, (sx * 0.65, 1.45, 8.4), WHT); bw.ico(0.25, (sx * 0.62, 1.95, 8.35), INK)
for k in range(5):
    bw.box((3.6, 0.12, 0.08), (0, 1.55, 2.5 + 1.2 * k), M("grill", (0.3, 0.15, 0.06)), rx=math.radians(25))
BRATO = bw.done(); BRATO.parent = BRAT_PIV
JAW = cube((2.4, 0.4, 1.6), (0, 0, 0), INK); JAW.parent = BRAT_PIV; JAW.location = (0, 1.55, 6.6)

# the boiling Miller Lite vat (under the stage... far away)
BEER = V(400, 0)
bv = STR.Batch("beervat")
bv.box((80, 80, 0.2), (BEER.x, BEER.y, -0.1), M("basement", (0.25, 0.22, 0.2)))
bv.cyl(3.4, 2.6, (BEER.x, BEER.y, 1.3), STEEL, seg=24)
bv.box((40, 0.4, 14), (BEER.x, BEER.y + 12, 7), M("bwall", (0.42, 0.36, 0.3)))
bv.done()
BEERTOP = cyl(3.3, 0.06, (BEER.x, BEER.y, 2.62), M("beer", (0.95, 0.72, 0.15)), None, verts=24)
FOAM = []
for k in range(14):
    a = k / 14 * TAU
    o = ico(f"foam{k}", 0.5, (BEER.x + math.cos(a) * 2.6, BEER.y + math.sin(a) * 2.6, 2.7), M("foam", (0.98, 0.97, 0.92)), None, 1)
    o.scale = (1.2, 1.2, 0.6); FOAM.append(o)
BUBBLES = [ico(f"bub{k}", 0.15, (0, -3000, -500), M("foam", (0.98, 0.97, 0.92)), None, 1) for k in range(16)]
ARM_REST, ARM_FIRE = 0.15, -1.3

# ================================================================ props
PAPER = STR.Batch("contract"); PAPER.box((0.42, 0.01, 0.56), (0, 0, 0), WHT); PAPER = PAPER.done()
PEN = cyl(0.015, 0.16, (0, -3000, 0), INK, None, verts=6)
MIC = STR.Batch("mic"); MIC.cyl(0.03, 0.22, (0, 0, 0), INK, seg=6); MIC.ico(0.06, (0, 0, 0.14), M("micgrey", (0.45, 0.46, 0.5))); MIC = MIC.done()
ROD = cyl(0.04, 2.4, (0, -3000, 0), STEEL, None, verts=6)
FBALL = ico("football", 0.12, (0, -3000, -500), M("pigskin", (0.5, 0.26, 0.12)), None, 1); FBALL.scale = (0.85, 1.4, 0.85)
TROPHY = STR.Batch("trophy"); SILV = M("silver", (0.85, 0.87, 0.9), gloss=True)
TROPHY.cyl(0.16, 0.12, (0, 0, 0.06), INK, seg=10); TROPHY.cyl(0.05, 0.4, (0, 0, 0.32), SILV, seg=8, r2=0.03)
TROPHY.ico(0.12, (0, 0, 0.6), SILV, sz=(0.85, 1.4, 0.85)); TROPHY = TROPHY.done()
POWM = STR.glow("pow", (1.0, 0.95, 0.4), 5.0, alpha=0.9)
POW = ico("powburst", 0.3, (0, -3000, -500), POWM, None, 1)
SMOKEM = STR.glow("smoke", (0.55, 0.55, 0.57), 0.6, alpha=0.7)
SMOKE = [ico(f"smoke{k}", 0.4, (0, -3000, -500), SMOKEM, None, 1) for k in range(12)]
for o in SMOKE + [POW]:
    o.visible_shadow = False
BEERM = M("beerdrop", (0.98, 0.78, 0.2))
SPL = [ico(f"spl{k}", 0.2, (0, -3000, -500), BEERM if k % 3 else M("foam2", (0.98, 0.97, 0.92)), None, 1) for k in range(16)]
SHRED = []
for k in range(30):
    o = cube((0.4, 0.28, 0.05), (0, -3000, -500), [M("sh1", GRN), M("sh2", GLD), M("sh3", WHT_)][k % 3]); o.visible_shadow = False
    o["seed"] = (_R.uniform(-1, 1), _R.uniform(-1, 1), _R.uniform(0, 1), _R.uniform(0, 6.28)); SHRED.append(o)
CONF = []
CCOLS = [M("cf1", GLD), M("cf2", GRN), M("cf3", WHT_), M("cf4", (0.9, 0.2, 0.3))]
for k in range(70):
    o = cube((0.12, 0.12, 0.02), (0, -3000, -500), CCOLS[k % 4]); o.visible_shadow = False
    o["seed"] = (_R.uniform(-5, 5), _R.uniform(-5, 5), _R.uniform(0, 3), _R.uniform(0, 6.28))
    CONF.append(o)
STARS = [ico(f"star{k}", 0.06, (0, -3000, -500), STR.glow("starm", (1.0, 0.9, 0.2), 4.0), None, 1) for k in range(3)]

WD.CAM.data.clip_end = 3000
WD.ball.hide_render = True
for _c in WD.ball.children_recursive:
    _c.hide_render = True
WD.ball.location = (0, -3000, -500)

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
gm = BG("gm", 1.8, SUIT, dict(skin=(0.93, 0.77, 0.64), hair=(0.55, 0.55, 0.58), hair_style="short", build=1.25), ("smug", "hyped", "stern", "scared", "shocked"))
REPK = [dict(jersey=(0.55, 0.2, 0.18), sleeves=True, pants=(0.3, 0.27, 0.22), shoes=(0.1, 0.08, 0.06)),
        dict(jersey=(0.25, 0.4, 0.6), sleeves=True, pants=(0.2, 0.2, 0.25), shoes=(0.1, 0.08, 0.06)),
        dict(jersey=(0.5, 0.5, 0.45), sleeves=True, pants=(0.18, 0.2, 0.3), shoes=(0.1, 0.08, 0.06))]
REP = [BG(f"rep{i}", 1.75, REPK[i], dict(skin=SKINS[(i * 2 + 1) % 6], hair=(0.2, 0.13, 0.08) if i != 1 else (0.75, 0.6, 0.3), hair_style="short", build=1.0 + 0.2 * (i == 0)),
          ("determined", "shocked", "scared", "hyped")) for i in range(3)]
OL = [BG(f"ol{i}", 1.95, PKR, dict(skin=SKINS[i % 6], build=1.6), ("hyped", "scared")) for i in range(9)]
ST = [BG(f"st{i}", 1.8 + 0.05 * (i % 2), PKR, dict(skin=SKINS[(i + 2) % 6], build=1.0 + 0.1 * (i % 3)), ("smug", "scared", "hyped", "flop")) for i in range(5)]
KICK, PUNT, SNAP, QB1, QB2 = ST
DEF = [BG(f"def{i}", 1.92, OPP, dict(skin=SKINS[(i + 1) % 6], build=1.4), ("determined", "shocked", "flop")) for i in range(4)]
WD.settle()
PEOPLE = [gm] + REP + OL + ST + DEF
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
        if not p.root.visible_get() and p is not gm:
            continue
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    park(STORM, PAPER, PEN, MIC, ROD, FBALL, TROPHY, POW, SUN, HOLE, *BOLTS, *SMOKE, *SPL, *SHRED, *CONF, *STARS, *BUBBLES)
    for gh in GHOSTS:
        gh.location = (0, -3000, -500); gh.scale = (0, 0, 0)
    GOOSE.location = (0, -3000, -500); GOOSE.rotation_mode = "XYZ"; GOOSE.rotation_euler = (0, 0, 0); GOOSE.scale = (1, 1, 1)
    ARM.rotation_mode = "XYZ"; ARM.rotation_euler = (ARM_REST, 0, 0)
    BRAT_PIV.location = (0, -3000, -500); BRAT_PIV.rotation_mode = "XYZ"; BRAT_PIV.rotation_euler = (0, 0, -math.pi / 2); BRAT_PIV.scale = (1, 1, 1); JAW.scale = (1, 1, 1)
    TRAPDOOR.location = (TRAP_P.x, TRAP_P.y, 0.03)
    FAN.rotation_euler = (math.pi / 2, t * 40, 0)
    BEERTOP.location.z = 2.62
    for k, o in enumerate(FOAM):
        a = k / len(FOAM) * TAU
        o.location = (BEER.x + math.cos(a) * 2.6, BEER.y + math.sin(a) * 2.6, 2.7 + 0.06 * math.sin(t * 7 + k))
    for k, o in enumerate(BUBBLES):                                         # it is BOILING
        ph = (t * 0.9 + k * 0.137) % 1.0
        a = k * 2.4
        o.location = (BEER.x + math.cos(a) * 2.2 * ((k * 0.37) % 1), BEER.y + math.sin(a) * 2.2 * ((k * 0.37) % 1), 2.66 + 0.15 * ph)
        s_ = 1.6 * math.sin(ph * math.pi); o.scale = (s_, s_, s_)
    PRESS_TXT.hide_render = t >= B["s09"]; DRAFT_TXT.hide_render = t < B["s09"]

# ================================================================ shots
GM_P = STAGE + V(0, -0.15)
MAIN_P = V(0.0, -33.9)                                                   # main reporter stands in front of his chair


def press_base(t, main="determined", stand_main=True, others="determined", gm_ex="smug", gm_kw=None):
    stand(gm, GM_P, 180, gm_ex, z=STAGE_TOP, **(gm_kw or dict(armL=(20, 8), armR=(20, 8), elL=40, elR=40)))
    for i, g in enumerate(REP):
        if i == 0 and stand_main:
            stand(g, MAIN_P, 0, main, armR=(70, 10), elR=95, armL=(5, 8))
            hold(MIC, g, off=(0, 0, 0.05)); MIC.rotation_euler = (math.radians(-60), 0, 0)
        else:
            sit_at(g, REP_SEATS[i] + V(0, 0.05, 0.6), 0, others if i else main, armL=(40, 10), armR=(40, 10), elL=60, elR=60)


def gm_close(t, lens=32):
    hd = head_of(gm)
    cam(GM_P + V(-1.3, -4.4, 2.9), hd + V(0, 0, -0.35), lens)


def s01_press(t):
    reset(t)
    press_base(t, stand_main=t >= B["asks"], main="determined",
               gm_kw=dict(armL=(20, 8), armR=(60 + 10 * math.sin(t * 6), -10), elL=40, elR=60, head=-5) if t >= B["trip"] else None)
    if t < 4.3:                                                         # crane down over the stadium onto the press conference
        u = ease(clamp(t / 4.3))
        cam(vlerp(V(-25, -75, 34), STAGE + V(4.0, -12.0, 2.6), u), vlerp(V(0, -10, 0), STAGE + V(0, -2.5, 1.8), u), lerp(22, 26, u))
    elif t < B["trip"]:                                                 # over the GM's shoulder onto the reporter
        hd = head_of(REP[0])
        cam(V(STAGE.x + 1.7, STAGE.y + 1.1, 2.9), hd + V(0, 0, -0.4), 30)
    else:
        gm_close(t)


def bucket():
    a = ARM.rotation_euler.x
    return Vector(ARM.location) + Matrix.Rotation(a, 3, "X") @ BUCKET_LOCAL


OFFS = [V(-0.8 + 0.8 * (k % 3), -0.8 + 0.8 * (k // 3), 0) for k in range(9)]


def arm_angle(t):
    u = clamp((t - B["launch"]) / 0.22)
    return lerp(ARM_REST, ARM_FIRE, u * u)


def fly(k, t, start):
    t0 = B["launch"] + 0.22
    u = clamp((t - t0) / (B["sunhit"] - t0)) ** 1.5
    tgt = SUN_P + V((k % 3 - 1) * 9, 0, (k // 3 - 1) * 9)
    return start.lerp(tgt, u) + V(0, 0, 30 * math.sin(u * math.pi)), u


def s02_sun(t):
    reset(t)
    SUN.location = SUN_P
    if t >= B["sunhit"]:                                                 # the sun burps
        a = t - B["sunhit"]; sc = 1.0 + 0.35 * math.exp(-a * 3) * abs(math.sin(a * 14))
        SUN.scale = (sc, sc, sc)
    else:
        SUN.scale = (1, 1, 1)
    ARM.rotation_euler = (arm_angle(t), 0, 0)
    t0 = B["launch"] + 0.22
    b = bucket()
    ARM.rotation_euler = (ARM_FIRE, 0, 0); rel = bucket(); ARM.rotation_euler = (arm_angle(t), 0, 0); WD.settle()
    ps = []
    for k, g in enumerate(OL):
        if t < t0:
            stand(g, b + OFFS[k], 0 if k % 2 else 20, "hyped", z=b.z - 0.25, armL=(0, 150), armR=(0, 150), elL=15, elR=15)
            ps.append(b + OFFS[k])
        elif t < B["sunhit"]:
            p, u = fly(k, t, rel + OFFS[k] * 1.4)
            g.set_face("scared"); g.pose(0, 0, 0, armL=(170, 20), armR=(170, 20), legL=30, legR=-20)
            r = g.root; r.rotation_mode = "XYZ"; r.rotation_euler = ((t - t0) * 9 + k, (t - t0) * 5, k); r.location = p
            ps.append(p)
    WD.settle()
    if t < B["nine1"]:                                                  # the reveal: a giant cheese catapult
        cam(CATA + V(-14, -13, 2.0), CATA + V(0, -1, 3.0), 22)
    elif t < B["launch"]:                                               # all nine, packed in the bucket
        cam(b + V(-4.5, -5.5, 2.4), b + V(0, 0, 1.6), 26)
    elif t < t0 + 0.3:                                                  # FIRE
        cam(CATA + V(-17, -7, 4.0), CATA + V(0, 0, 6.0), 22, amp=0.12, t=t)
    elif t < B["sunhit"] + 0.05:                                        # chase them into the sun
        u = clamp((t - t0) / (B["sunhit"] - t0)) ** 1.5
        mean = fly(4, t, rel + OFFS[4] * 1.4)[0]
        d = (SUN_P - rel).normalized()
        camp = rel.lerp(SUN_P, min(u, 0.72)) + V(0, 0, 30 * math.sin(min(u, 0.72) * math.pi)) - d * 14 + V(-3, 0, 2.5)
        cam(camp, mean.lerp(SUN_P, 0.35), 24)
    else:
        u = 0.72; d = (SUN_P - rel).normalized()
        camp = rel.lerp(SUN_P, u) + V(0, 0, 30 * math.sin(u * math.pi)) - d * 14 + V(-3, 0, 2.5)
        cam(camp, SUN_P, 24, amp=0.5 if t < B["hfs1"] + 0.6 else 0.0, t=t)


def s03_nine(t):
    reset(t)
    if t < B["nocomment"] - 0.9:                                        # "that's only nine. you need fifteen."
        press_base(t, main="determined", others="shocked")
        hd = head_of(REP[0])
        cam(MAIN_P + V(1.3, 3.4, 1.9), hd + V(0, 0, -0.25), 30)
    else:                                                               # "no comment."
        press_base(t, gm_ex="stern", gm_kw=dict(armL=(5, 8), armR=(85, -5), elL=10, elR=100, head=8))
        gm_close(t, 30)


def suck(g, k, t, p0):
    """spiralling into the intake"""
    u = clamp((t - B["suck"] - 0.12 * k) / (B["shred"] - B["suck"] - 0.25))
    u = u * u
    r_ = 1.3 * (1 - u)
    a = t * 13 + k * 3
    p = p0.lerp(INTAKE, u) + V(r_ * math.cos(a), 0, r_ * math.sin(a) * 0.7)
    g.set_face("scared"); g.pose(0, 0, 0, armL=(160, 30), armR=(160, 30), legL=20, legR=-30)
    rr = g.root; rr.rotation_mode = "XYZ"; rr.rotation_euler = (math.radians(-80 * u), a * 0.6, k); rr.location = p
    s_ = 1 - 0.5 * u; rr.scale = (s_, s_, s_)
    return u >= 1


def s04_jet(t):
    reset(t)
    if t >= B["wtf"]:                                                   # WHAT THE FUCK: back at the presser
        for i, g in enumerate(REP):
            stand(g, REP_SEATS[i] + V(0, 0.75), 0, "shocked", armL=(150, 20), armR=(150, 20), elL=60, elR=60, lean=-10)
        cam(V(0, -29.6, 2.6), V(0, -34.2, 1.3), 15, amp=0.04, t=t)
        return
    k0, p0 = INTAKE + V(-0.9, 5.5, -2.0), INTAKE + V(1.3, 6.5, -2.0)
    for k, (g, p) in enumerate(((KICK, k0), (PUNT, p0))):
        if t < B["suck"]:
            stand(g, p, 200 if k == 0 else 160, "smug", armR=(40, 10) if k == 0 else (5, 8), elR=60)
            if k == 0:
                hold(FBALL, g)
        else:
            gone = suck(g, k, t, p + V(0, 0, 0.4))
            if gone:
                g.root.location = (0, -3000, -500)
    if t >= B["shred"]:                                                 # jersey confetti out the back
        a = t - B["shred"]
        ex = INTAKE + V(0, -3.8, 0)
        for o in SHRED:
            dx, dz, sp, ph = o["seed"]
            q = ex + V(dx * 3.0 * a, -(4 + 4 * sp) * a, dz * 1.5 * a + 3.0 * a - 4.9 * a * a)
            if q.z < 0.03:
                q.z = 0.03
            o.location = q; o.rotation_euler = (a * 9 + ph, a * 7, ph)
        puffs(t, B["shred"], ex + V(0, -1.5, -1.2), n=12, spread=2.0, life=1.6, size=2.2)
    WD.settle()
    if t < B["suck"]:
        cam(AIR + V(-19, 24, 3.0), AIR + V(-5, 9, 2.4), 22)
    elif t < B["shred"]:
        cam(INTAKE + V(-7.5, 8.5, 0.0), INTAKE + V(0, 2.5, -0.6), 24, amp=0.05, t=t)
    else:
        cam(INTAKE + V(-4.0, -15.0, -0.4), INTAKE + V(0, -6.0, 0.0), 22, amp=0.1 if t - B["shred"] < 0.6 else 0.0, t=t)


BOLT_ROT = math.atan2(-4.4, -3.4)


def s05_bolt(t):
    reset(t)
    STORM.location = (0, 0, 0)
    b1, b2 = B["bolt1"], B["bolt2"]
    dead = t >= b2 + 0.3
    if t < B["rod"]:                                                     # the long snapper, snapping
        SNAP.set_face("smug"); SNAP.pose(SNAP_P.x, SNAP_P.y, 200, crouch=0.35, lean=45, armL=(75, 5), armR=(75, 5), elL=10, elR=10, legL=-30, legR=-30, knL=50, knR=50)
        floor_snap(SNAP)
        FBALL.location = SNAP_P + V(-0.25, -0.85, 0.12)
    elif not dead:                                                      # ...holding a lightning rod. on purpose.
        zap = (b1 <= t < b1 + 0.25) or (b2 <= t < b2 + 0.3)
        SNAP.set_face("scared" if zap else "hyped")
        j = 6 * math.sin(t * 70) if zap or t >= b1 else 0
        SNAP.pose(SNAP_P.x, SNAP_P.y, 200, armL=(0, 165 + j), armR=(0, 165 - j), elL=5, elR=5, lean=-4 + j * 0.3, head=-15)
        WD.settle()
        hL = SNAP.limbs["L"]["hand"].matrix_world.translation; hR = SNAP.limbs["R"]["hand"].matrix_world.translation
        ROD.rotation_euler = (0, 0, 0); ROD.location = (hL + hR) / 2 + V(0, 0, 1.0)
        for bt, bo in ((b1, BOLTS[0]), (b2, BOLTS[1])):
            if bt <= t < bt + 0.16:
                bo.location = SNAP_P + V(0, 0, 2.3); bo.rotation_euler = (0, 0, BOLT_ROT)
        if t >= b1:
            hd = head_of(SNAP)
            impact(t, b1, hd, 1.2, 0.15); impact(t, b2, hd, 1.5, 0.2)
            puffs(t, b1, SNAP_P + V(0, 0, 1.6), n=6, spread=0.6, life=1.2, size=0.8)
    else:                                                               # flat. smoking. crispy.
        lie(SNAP, SNAP_P.x, SNAP_P.y, 200, "flop", arms=(170, 10))
        ROD.rotation_euler = (0, math.pi / 2, 0.4); ROD.location = SNAP_P + V(1.0, -0.4, 0.06)
        puffs(t, b2 + 0.3, SNAP_P + V(0, 0, 0.2), n=12, spread=0.7, life=1.5, size=1.0)
        puffs(t, b2 + 1.8, SNAP_P + V(0, 0, 0.2), n=12, spread=0.7, life=1.5, size=1.0)
        ko_stars(t, SNAP_P + V(0, 0.9, 0.1) if False else head_of(SNAP))
    WD.settle()
    shake = 0.25 if (b1 <= t < b1 + 0.3 or b2 <= t < b2 + 0.4) else 0.0
    if t < B["purpose"] + 0.4:
        cam(SNAP_P + V(-3.4, -4.4, 0.9), SNAP_P + V(0, 0, 3.0), 18, amp=shake, t=t)
    else:
        cam(SNAP_P + V(-2.6, -3.4, 1.7), SNAP_P + V(0, 0, 0.3), 26)


QB_P = [BRAT_P + V(6.3, -0.75), BRAT_P + V(6.3, 0.75)]


def brat_bend(t):
    e, c = B["eat"], B["chomp"]
    if t < e:
        return 0.0
    if t < e + 0.37:
        return -1.1 * ease(clamp((t - e) / 0.37))
    return -1.1 * (1 - ease(clamp((t - e - 0.37) / 0.3)))


def s06_brat(t):
    reset(t)
    BRAT_PIV.location = (BRAT_P.x, BRAT_P.y, 0)
    a = brat_bend(t)
    idle = 0.04 * math.sin(t * 3)
    BRAT_PIV.rotation_euler = (a + idle, 0.03 * math.sin(t * 2.2), -math.pi / 2)
    if t >= B["chomp"]:                                                 # chewing
        JAW.scale = (1, 1, 0.35 + 0.65 * abs(math.sin((t - B["chomp"]) * 9)))
        BRAT_PIV.scale = (1, 1, 1 + 0.03 * math.sin((t - B["chomp"]) * 18))
    WD.settle()
    mouth = JAW.matrix_world.translation
    for k, g in enumerate((QB1, QB2)):
        if t < B["eat"] + 0.37:
            stand(g, QB_P[k], 270, "smug" if t < B["eat"] - 0.3 else "scared", armL=(30, 20) if t < B["eat"] - 0.3 else (150, 25), armR=(30, 20) if t < B["eat"] - 0.3 else (150, 25), elL=40, elR=40)
        elif t < B["chomp"] + 0.05:
            g.set_face("scared"); g.pose(0, 0, 0, armL=(170, 30), armR=(170, 30), legL=25, legR=-25)
            g.root.location = mouth + V(0, (k - 0.5) * 0.8, -1.3); g.root.rotation_euler = (0, 0, -math.radians(270))
        else:
            g.root.location = (0, -3000, -500)
    if t >= B["bro"]:                                                    # burp
        puffs(t, B["bro"], mouth + V(0.6, 0, 0.2), n=8, spread=1.0, life=1.0, size=1.2)
    WD.settle()
    if t < B["eat"]:
        cam(BRAT_P + V(16, -9, 1.4), BRAT_P + V(3, 0, 5.2), 20)
    elif t < B["chomp"] + 0.6:
        cam(BRAT_P + V(13, -7, 1.6), BRAT_P + V(4, 0, 4.0), 20, amp=0.1 if t >= B["chomp"] else 0.0, t=t)
    else:
        u = ease(clamp((t - B["chomp"] - 0.6) / 3.0))
        cam(BRAT_P + V(lerp(13, 9, u), lerp(-7, -4.5, u), lerp(1.6, 2.5, u)), BRAT_P + V(0.5, 0, 7.0), 22, amp=0.08 if t >= B["bro"] else 0.0, t=t)


def s07_trap(t):
    reset(t)
    if t < B["signs"]:                                                  # the GM points at the reporter
        pt = t >= B["points"]
        press_base(t, main="scared" if pt else "determined", others="shocked" if pt else "determined",
                   gm_kw=dict(armL=(5, 8), armR=(105, 25), elL=10, elR=0, lean=8) if pt else None)
        if pt:                                                          # POV: the GM points right at YOU
            cam(MAIN_P + V(-1.2, 0.3, 1.7), GM_P + V(0, 0, STAGE_TOP + 1.35), 55)
        else:
            gm_close(t)
        return
    stand(gm, GM_P, 180, "smug", z=STAGE_TOP, armL=(20, 8), armR=(20, 8), elL=40, elR=40)
    for i, g in enumerate(REP[1:], 1):
        sit_at(g, REP_SEATS[i] + V(0, 0.05, 0.6), 0, "shocked", armL=(40, 10), armR=(40, 10), elL=60, elR=60)
    rep = REP[0]
    if t < B["drops"]:                                                  # signing a one-day contract on the trap door
        stand(rep, TRAP_P, 180, "hyped", armL=(55, -10), armR=(55 + 8 * math.sin(t * 14), -14), elL=50, elR=50, head=20)
        hold2(PAPER, rep, face=180); PAPER.rotation_euler = (math.radians(-60), 0, math.pi)
        hold(PEN, rep, off=(0, 0.02, -0.06), rot=(0.4, 0, 0))
    else:                                                               # trap door
        a = t - B["drops"]
        TRAPDOOR.location = (0, -3000, 0); HOLE.location = (TRAP_P.x, TRAP_P.y, 0.012)
        stand(rep, TRAP_P, 180, "scared", armL=(0, 165), armR=(0, 165), elL=5, elR=5)
        rep.root.location.z = -5.0 * a * a - 0.5 * a
    WD.settle()
    cam(TRAP_P + V(2.2, -4.2, 1.9), TRAP_P + V(0, 0, 1.0), 26)


def s08_vat(t):
    reset(t)
    rep = REP[0]
    sp = B["splash"]
    if t < B["baby"]:
        if t < sp:                                                       # falling from the ceiling
            u = clamp((t - B["s08"]) / (sp - B["s08"]))
            stand(rep, BEER, 0, "scared", armL=(0, 165), armR=(0, 165), elL=5, elR=5)
            rep.root.location.z = lerp(14.0, 2.6, u * u); rep.root.rotation_euler = (0.2 * math.sin(t * 8), 0, t * 2)
        else:                                                           # sinking, hands up
            a = t - sp
            arms_up(rep, BEER, 220, "scared", t=t)
            rep.root.location.z = 2.62 - min(0.55, 1.2 * a)
            splash(SPL, t, sp, V(BEER.x, BEER.y, 2.65), 1.2, 7)
            BEERTOP.location.z = 2.62 + 0.1 * math.sin(a * 10) * math.exp(-a * 1.5)
        WD.settle()
        WD.settle()
        tz = rep.root.location.z + 1.2 if t < sp else 2.9
        cam(BEER + V(-4.5, -5.5, 4.6), BEER + V(0, 0, min(tz, 9.0)), 22, amp=0.1 if 0 <= t - sp < 0.4 else 0.0, t=t)
        return
    arms_up(gm, GM_P, 180, "hyped", t=t, z=STAGE_TOP)                    # DISASTER DRAFT, BABY!
    WD.settle()
    gm_close(t, 28)


def s09_pick(t):
    reset(t)
    stand(gm, STAGE + V(-2.4, -0.4), 160, "hyped", z=STAGE_TOP, armR=(80, 40), elR=10, armL=(5, 8))
    u = clamp((t - B["goose"] + 0.5) / 0.8)
    waddle(GOOSE, t, STAGE.x + lerp(4.5, 0.8, u), STAGE.y - 0.5, 270 if u < 1 else 180, 1.0, 1.15, z=STAGE_TOP)
    WD.settle()
    cam(STAGE + V(-0.6, -5.2, 2.3), STAGE + V(-0.6, 0, 1.7), 20)


def play_pos(t):
    t0, t1 = B["s10"], B["sb"] - 0.3
    u = clamp((t - t0) / (t1 - t0))
    return V(0.0 + 2.5 * math.sin(u * 3), lerp(5, GL + EZ * 0.5, u))


def s10_play(t):
    reset(t)
    if t < B["sb"]:                                                     # ghost O-line, defenders dive right through
        gp = play_pos(t)
        waddle(GOOSE, t, gp.x, gp.y, 0, 1.6, 1.15)
        WD.settle()
        FBALL.location = GOOSE.matrix_world @ V(0.22, 0.15, 0.55); FBALL.rotation_euler = (0.3, 0, 0)
        for k in range(9):
            row = k // 3; col = k % 3
            ghost_place(k, gp + V(-1.6 + col * 1.6, 2.2 + row * 1.1, 0.25), t, 1.1, face=0, tilt=-15)
        for i, d in enumerate(DEF):
            dp = V(-3.0 + i * 2.0, GL - 6 - (i % 2) * 6)
            hit_t = B["s10"] + (dp.y - 5) / (GL + EZ * 0.5 - 5) * (B["sb"] - 0.3 - B["s10"])
            if t < hit_t - 0.4:
                d.set_face("determined"); d.pose(dp.x, dp.y, 180, crouch=0.15, lean=25, armL=(60, 20), armR=(60, 20))
            elif t < hit_t:
                u = (t - hit_t + 0.4) / 0.4
                d.set_face("shocked"); d.pose(0, 0, 0, armL=(170, 0), armR=(170, 0), legL=-10, legR=10)
                d.root.location = dp + V(0, -2.5 * u, 0.5 + 0.6 * math.sin(u * math.pi)); d.root.rotation_euler = (-math.radians(70 * u), 0, math.pi); WD.settle()
            else:
                lie(d, dp.x, dp.y - 3.0, 0, "flop")
        if t < B["block"]:
            cam(gp + V(-6.5, -6.0, 2.6), gp + V(0, 3.0, 0.8), 24)
        else:
            cam(gp + V(7.0, 1.0, 1.6), gp + V(0, 2.0, 0.8), 26)
        return
    ez = V(0, GL + EZ * 0.5)                                            # Super Bowl champs
    waddle(GOOSE, t, ez.x, ez.y, 180, 0.5, 1.2, honk=int(t * 3) % 2 == 0)
    WD.settle()
    TROPHY.location = GOOSE.matrix_world @ V(0.32, 0.28, 0.55); TROPHY.scale = (1.5, 1.5, 1.5)
    for k in range(9):
        a = math.radians(-70 + k * 17.5)
        ghost_place(k, ez + V(math.sin(a) * 3.0, math.cos(a) * 3.0 + 0.8, 0.3 + 0.25 * abs(math.sin(t * 5 + k))), t, 1.0, face=180)
    confetti(t, B["sb"] - 0.2, ez)
    cam(ez + V(0.8, -5.0, 1.6), ez + V(0, 0, 1.4), 26)


GZ_P = STAGE + V(1.4, -0.6)


def s11_eat(t):
    reset(t)
    g_ = ease(clamp((t - B["grow"]) / 0.4))
    s_ = lerp(1.15, 5.5, g_)
    waddle(GOOSE, t, GZ_P.x, GZ_P.y, 270, 0.6, s_, z=STAGE_TOP)
    e = B["eats"]
    lunge = math.sin(math.pi * clamp((t - e) / 0.6))
    GOOSE.rotation_euler.x = -0.75 * lunge
    WD.settle()
    beak = GOOSE.matrix_world @ V(0, 0.55, 1.1)
    if t < e + 0.25:
        scared = t >= B["grow"]
        stand(gm, STAGE + V(-1.6, -0.6), 120, "scared" if scared else "hyped", z=STAGE_TOP,
              armL=(150, 20) if scared else (5, 8), armR=(150, 20) if scared else (100, 20), elL=30, elR=30 if scared else 10)
        if not scared:
            hold(TROPHY, gm, off=(0, 0, 0.05)); TROPHY.rotation_euler = (0, 0, 0)
    elif t < e + 0.6:                                                   # gulp
        gm.set_face("scared"); gm.pose(0, 0, 0, armL=(170, 30), armR=(170, 30), legL=30, legR=-30)
        gm.root.location = beak + V(0, 0, -1.2); gm.root.rotation_euler = (0.4, 0, 1.0)
    else:
        TROPHY.location = STAGE + V(-1.6, -1.2, STAGE_TOP + 0.05); TROPHY.rotation_euler = (math.pi / 2, 0, 0.6)
    WD.settle()
    if t < B["hfs2"]:
        cam(STAGE + V(-1.0, -11.5, 2.2), STAGE + V(0, 0, 3.6), 18, amp=0.15 if e <= t < e + 0.8 else 0.0, t=t)
    else:                                                               # holy fucking shit (whisper): slow push on the goose
        u = ease(clamp((t - B["hfs2"]) / 1.6))
        hd = GHO.matrix_world.translation - V(0, 0, 0.6)
        cam(vlerp(STAGE + V(-1.0, -11.5, 2.2), hd + V(-2.0, -10.0, -1.5), u), hd + V(0, 0, -0.2), lerp(18, 24, u))


# per-shot groups: characters a shot doesn't use are excluded from the view layer (farm frame time)
def _group(name, roots):
    col = bpy.data.collections.new(name); SC.collection.children.link(col)
    for r in roots:
        for o in [r] + list(r.children_recursive):
            for c in list(o.users_collection):
                c.objects.unlink(o)
            col.objects.link(o)
    return name


GROUPS = {
    "g_ol": _group("g_ol", [g.root for g in OL]),
    "g_rep": _group("g_rep", [g.root for g in REP]),
    "g_st": _group("g_st", [g.root for g in ST]),
    "g_def": _group("g_def", [g.root for g in DEF]),
    "g_ghosts": _group("g_ghosts", GHOSTS),
}
NEED = {"s01_press": ("g_rep",), "s02_sun": ("g_ol",), "s03_nine": ("g_rep",), "s04_jet": ("g_st", "g_rep"), "s05_bolt": ("g_st",),
        "s06_brat": ("g_st",), "s07_trap": ("g_rep",), "s08_vat": ("g_rep",), "s09_pick": (), "s10_play": ("g_def", "g_ghosts"), "s11_eat": ()}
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
    ("s01_press", 0.0, B["s02"], s01_press, False),
    ("s02_sun", B["s02"], B["s03"], s02_sun, False),
    ("s03_nine", B["s03"], B["s04"], s03_nine, False),
    ("s04_jet", B["s04"], B["s05"], s04_jet, False),
    ("s05_bolt", B["s05"], B["s06"], s05_bolt, False),
    ("s06_brat", B["s06"], B["s07"], s06_brat, False),
    ("s07_trap", B["s07"], B["s08"], s07_trap, False),
    ("s08_vat", B["s08"], B["s09"], s08_vat, False),
    ("s09_pick", B["s09"], B["s10"], s09_pick, False),
    ("s10_play", B["s10"], B["s11"], s10_play, False),
    ("s11_eat", B["s11"], DUR, s11_eat, False),
]
SHOTS = [(n, a_, b_, _wrap(n, fn), st) for n, a_, b_, fn, st in SHOTS]
if os.environ.get("CAMOVR"):
    _c = [float(v) for v in os.environ["CAMOVR"].split(",")]
    SHOTS = [(n, a_, b_, (lambda f: (lambda t: (f(t), cam(V(*_c[:3]), V(*_c[3:6]), _c[6]))))(fn), st) for n, a_, b_, fn, st in SHOTS]
if __name__ == "__main__":
    run(SHOTS, DUR)
