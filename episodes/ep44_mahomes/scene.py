"""Ep44: What if Patrick Mahomes' voice held the universe together?  No logos.  python3 scene.py chunk|multi|times|plan ..."""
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
from goose import goose_template, hero_goose, waddle
from street import sign_text
import random as _rnd
TAU = 2 * math.pi

TM = json.load(open(os.path.join(HERE, "timing.json"))) if os.path.exists(os.path.join(HERE, "timing.json")) else [dict(end=40.0)]
DUR = TM[-1]["end"] + 0.6
WD.CAM.data.clip_end = 3000
WD.ball.hide_render = True
for _c in WD.ball.children_recursive:
    _c.hide_render = True
WD.ball.location = (0, -3000, -500)
_R = _rnd.Random(44)
GRN, GLD, WHT_, RED_ = (0.09, 0.3, 0.2), (0.98, 0.74, 0.12), (0.97, 0.97, 0.97), (0.78, 0.08, 0.1)
NAVY, BLK, SILV = (0.08, 0.12, 0.3), (0.07, 0.07, 0.08), (0.7, 0.72, 0.76)
_before = set(bpy.data.objects)
build_field(endzone=RED_, crowd_cols=[RED_, GLD, WHT_, RED_, (0.2, 0.2, 0.22), RED_])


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

SEC_Y = 3.0                                                              # section 112: no mini fans here, our real fans sit in it


HOLE_Y = 0.0                                                               # set below, before the crowd is built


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
                if random.random() < density and not (sgn > 0 and abs(y - HOLE_Y) < SEC_Y and r < 6):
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


def lie_up(g, x, y, face, ex="flop", arms=(10, 70), z=0.0):
    """on his back, face to the sky; `face` is the way his head points"""
    g.set_face(ex)
    g.pose(0, 0, 0, armL=arms, armR=arms, elL=10, elR=10, knL=10, knR=10)
    g._z = 1.0
    r = g.root; r.rotation_mode = "XYZ"
    r.rotation_euler = Euler((math.pi / 2 * 0.985, 0, -math.radians(face) + math.pi), "XYZ")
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
        if a < 0 or a > life:
            continue
        ang = k / n * TAU
        o.location = p + V(math.cos(ang) * spread * a * 1.5, math.sin(ang) * spread * a * 1.5, 0.3 + 1.2 * a)
        s = size * (0.5 + 1.4 * a) * (1 - a / life); o.scale = (s, s, s)


def ko_stars(t, head, r=0.32):
    for k, o in enumerate(STARS):
        a = t * 6.0 + k * TAU / 3
        o.location = head + V(r * math.cos(a), r * math.sin(a), 0.32 + 0.04 * math.sin(t * 14 + k)); o.scale = (1.4,) * 3


# ================================================================ timing straight from the aligned words
WJ = json.load(open(os.path.join(HERE, "words.json"))) if os.path.exists(os.path.join(HERE, "words.json")) else {}
LS = {ln["id"]: ln["start"] for ln in TM if "id" in ln}


def W(lid, word, nth=0):
    """global start time of the nth word in a line containing `word` (case-insensitive)"""
    hits = [s for s, e, w in WJ.get(lid, []) if word.lower() in w.lower()]
    return LS[lid] + hits[min(nth, len(hits) - 1)] if hits else LS.get(lid, 0.0)


def L(lid):
    return LS[lid]




# ================================================================ lip flap from the real voice track
import wave as _wave, numpy as _np
try:
    _w = _wave.open(os.path.join(HERE, "voice.wav")); _sr = _w.getframerate()
    _a = _np.frombuffer(_w.readframes(_w.getnframes()), _np.int16).astype(_np.float32) / 32768.0
    _hop = _sr // 50
    ENV = _np.sqrt(_np.convolve(_a ** 2, _np.ones(_hop) / _hop, "same")[::_hop] + 1e-9)
except Exception:
    ENV = _np.zeros(5000)
PM_LINES = ("01_pm", "04_pm2", "08_pm3")


def loud(t):
    i = int(t * 50)
    return float(ENV[i]) if 0 <= i < len(ENV) else 0.0


def in_line(t, ids):
    return any(ln["start"] <= t <= ln["end"] for ln in TM if ln.get("id") in ids)


def talk(g, t, base="hyped", always=False):
    """mouth flaps with the actual audio on his lines; between them he keeps yapping on a rhythm"""
    if in_line(t, PM_LINES):
        g.set_face("shocked" if loud(t) > 0.05 and (t * 9) % 1 < 0.65 else base)
    elif always:
        g.set_face("shocked" if (t * 6.5) % 1 < 0.5 else base)
    else:
        g.set_face(base)


# ================================================================ cast
FACES = ("determined", "shocked", "hyped", "smug", "sad", "scared", "stern", "flop", "bored", "stare", "neutral")
SKINS = [(0.36, 0.23, 0.15), (0.93, 0.77, 0.64), (0.6, 0.42, 0.3), (0.45, 0.3, 0.2), (0.9, 0.73, 0.6), (0.75, 0.55, 0.4)]
KRED, KGLD = (0.78, 0.06, 0.1), (0.98, 0.74, 0.12)


def BG(name, h, kit, look, faces=FACES):
    g = Goof(name, h, kit, look, faces=faces)
    blockify(g, kit, look)
    return g


PMK = dict(jersey=KRED, trim=KGLD, number=15, pants=(0.2, 0.2, 0.24), shoes=(0.95, 0.95, 0.95), sleeves=True)
PMLOOK = dict(skin=(0.72, 0.52, 0.38), build=1.15, hair=(0.12, 0.08, 0.06), hair_style="afro")
PM = BG("mahomes", 1.88, PMK, PMLOOK)
KEL = BG("kelce", 1.96, dict(jersey=KRED, trim=KGLD, number=87, pants=(0.2, 0.2, 0.24), shoes=(0.95, 0.95, 0.95), sleeves=True),
         dict(skin=(0.93, 0.77, 0.64), build=1.35, hair=(0.45, 0.32, 0.18), hair_style="short", beard=(0.45, 0.32, 0.18), beard_style="full"))
GUY = BG("guy", 1.78, dict(jersey=(0.92, 0.92, 0.95), trim=KRED, pants=(0.25, 0.25, 0.3), shoes=(0.1, 0.1, 0.1), sleeves=False),
         dict(skin=(0.93, 0.77, 0.64), build=1.0, hair=(0.35, 0.22, 0.1), hair_style="short", glasses=True))
REID = BG("reid", 1.8, dict(jersey=KRED, trim=KRED, pants=(0.2, 0.2, 0.24), shoes=(0.1, 0.1, 0.1), sleeves=True),
          dict(skin=(0.95, 0.78, 0.68), build=1.5, hair=(0.85, 0.82, 0.78), hair_style="short", beard=(0.85, 0.82, 0.78), beard_style="goatee",
               visor=KRED, glasses=True))
DOC = BG("dentist", 1.75, dict(jersey=(0.55, 0.8, 0.85), trim=(0.55, 0.8, 0.85), pants=(0.55, 0.8, 0.85), shoes=(0.95, 0.95, 0.95), sleeves=False),
         dict(skin=(0.6, 0.42, 0.3), build=1.0, hair=(0.1, 0.08, 0.06), hair_style="bun", glasses=True))
LINE = [BG(f"lineman{k}", 1.98, dict(football=True, helmet=KRED, helmet_stripe=KGLD, jersey=KRED, trim=KGLD, shorts=WHT_, socks=KRED, shoes=BLK,
                                     sleeves=True, number=n), dict(skin=SKINS[k % 4 + 1], build=1.75)) for k, n in enumerate((62, 71, 52))]
PEOPLE = [PM, KEL, GUY, REID, DOC] + LINE
WD.settle()

# ================================================================ props
BASE_PROPS = [POW, *SMOKE, *STARS]
# Kelce the lamp
LAMP = empty("lamp")
cyl(0.25, 0.06, (0, 0, 0.03), M("lampbase", (0.15, 0.15, 0.17)), LAMP, 16)
cyl(0.04, 1.6, (0, 0, 0.83), M("lamppole", (0.75, 0.62, 0.3)), LAMP, 8)
_sh = cyl(0.42, 0.55, (0, 0, 1.75), M("lampshade", KRED), LAMP, 16); _sh.data.materials.clear(); _sh.data.materials.append(M("lampshade", KRED))
_bulb = ico("bulb", 0.14, (0, 0, 1.5), STR.glow("bulbg", (1.0, 0.92, 0.6), 6.0), LAMP, 1)
_num = sign_text("87", 0.3, KGLD, (0, -0.43, 1.75)); _num.parent = LAMP; _num.matrix_parent_inverse = Matrix.Identity(4); _num.location = (0, -0.43, 1.68)
LAMP.location = (0, -3000, -500)
# cue cards the talk guy holds up
CARD = empty("card")
cube((0.7, 0.04, 0.5), (0, 0, 0), WHT, CARD)
CARDT = []
for k, txt in enumerate(("KETCHUP?", "CLOUDS?", "KEEP GOING")):
    tx = sign_text(txt, 0.11, (0.1, 0.1, 0.12), (0, 0, 0)); tx.parent = CARD; tx.matrix_parent_inverse = Matrix.Identity(4)
    tx.location = (0, -0.03, 0); tx.rotation_euler = (math.pi / 2, 0, 0); CARDT.append(tx)
CARD.location = (0, -3000, -500)
HEADSET = cube((0.05, 0.25, 0.05), (0, -3000, -500), INK)
CLIP = cube((0.3, 0.04, 0.4), (0, -3000, -500), M("clipboard", (0.6, 0.45, 0.25)))
SHEET = cube((0.35, 0.03, 0.45), (0, -3000, -500), M("playsheet", (0.98, 0.95, 0.8)))
ZS = [sign_text("Z", 0.18 + 0.05 * k, (0.95, 0.95, 1.0), (0, -3000, -500)) for k in range(3)]
BUBS = [ico(f"bub{k}", 0.05 + 0.02 * (k % 3), (0, -3000, -500), M("bub", (0.8, 0.93, 1.0)), None, 1) for k in range(10)]
COWS = []
_cw = M("coww", (0.96, 0.96, 0.96)); _cb = M("cowb", (0.08, 0.08, 0.08)); _cp = M("cowpink", (0.95, 0.65, 0.7))
for k in range(4):
    c = empty(f"cow{k}")
    cube((1.3, 0.6, 0.6), (0, 0, 0.75), _cw, c); cube((0.4, 0.35, 0.35), (0.75, 0, 1.0), _cw, c); cube((0.5, 0.62, 0.3), (0.2, 0, 0.9), _cb, c)
    cube((0.15, 0.3, 0.14), (0.98, 0, 0.92), _cp, c)
    for dx in (-0.45, 0.45):
        for dy in (-0.2, 0.2):
            cube((0.12, 0.12, 0.45), (dx, dy, 0.22), _cw, c)
    c.location = (0, -3000, -500); COWS.append(c)
GPOST = empty("gpost")
_gy = M("goalyel", (0.98, 0.85, 0.1))
cyl(0.1, 3.0, (0, 0, 1.5), _gy, GPOST, 10); cube((5.6, 0.15, 0.15), (0, 0, 3.0), _gy, GPOST)
for _sx in (-1, 1):
    cyl(0.07, 6.0, (_sx * 2.8, 0, 6.0), _gy, GPOST, 10)
GPOST.location = (0, -3000, -500)
PROPS = BASE_PROPS + [HEADSET, CLIP, SHEET, *ZS, *BUBS]
BASESC = {o.name: tuple(o.scale) for o in PROPS}
FLOATERS = [LAMP, CARD, GPOST] + COWS


def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    park(*PROPS, *FLOATERS)
    for o in PROPS:
        o.scale = BASESC[o.name]; o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0)
    for o in FLOATERS:
        o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0)
    for k, tx in enumerate(CARDT):
        tx.hide_render = True


def head_pos(g):
    WD.settle(); return head_of(g)


def fwd(face):
    return V(math.sin(math.radians(face)), math.cos(math.radians(face)), 0)


def palm(g, side="R"):
    WD.settle(); return g.limbs[side]["hand"].matrix_world.translation.copy()


def floaty(g, p, face, t, ex="flop", z=2.0, spin=0.0, k=0):
    """drifting in zero gravity: limbs splayed, slow tumble"""
    g.set_face(ex)
    g.pose(p.x, p.y, face, armL=(20 + 30 * math.sin(t * 2 + k), 80), armR=(20 + 30 * math.cos(t * 2.2 + k), 80), elL=30, elR=30,
           legL=25 * math.sin(t * 1.7 + k), legR=-25 * math.sin(t * 1.7 + k), knL=30, knR=30)
    WD.settle(); g._z = 1.0
    g.root.location.z = z + 0.35 * math.sin(t * 1.3 + k)
    g.root.rotation_euler = (spin * math.sin(t * 0.7 + k), 0.4 * spin * math.sin(t * 0.9 + k), -math.radians(face) + spin * 0.3 * math.sin(t * 0.5 + k))


# ================================================================ sets
# press conference at x=300 (from ep39), red and gold
PX, PY = 300.0, 0.0
PB = STR.Batch("press")
PB.box((60, 60, 0.2), (PX, PY, -0.1), M("pfloor", (0.2, 0.2, 0.24)))
PB.box((12, 0.3, 6), (PX, PY + 2.6, 3), M("backdrop", (0.14, 0.08, 0.1)))
for i in range(-5, 6):
    for j in range(5):
        PB.box((0.7, 0.05, 0.36), (PX + i * 1.1, PY + 2.43, 0.6 + j * 1.1), M("tile", [(0.7, 0.08, 0.1), (0.95, 0.72, 0.15)][(i + j) % 2]))
PB.box((4.2, 1.1, 0.08), (PX, PY + 0.2, 0.82), M("tablecloth", (0.12, 0.12, 0.14)))
PB.box((4.2, 0.05, 0.8), (PX, PY - 0.34, 0.42), M("tablecloth", (0.12, 0.12, 0.14)))
PB.box((1.8, 0.06, 0.42), (PX, PY - 0.38, 0.5), M("redskirt", KRED))
for x, hgt in ((0.0, 0.42), (-0.55, 0.22), (0.55, 0.22), (-0.3, 0.3), (0.3, 0.32)):
    PB.cyl(0.012, hgt, (PX + x, PY + 0.05, 0.86 + hgt / 2), M("mic", (0.12, 0.12, 0.14)), seg=8)
    PB.ico(0.045 if hgt > 0.3 else 0.028, (PX + x, PY + 0.0, 0.86 + hgt), M("micball", (0.2, 0.2, 0.22)))
PB.box((0.5, 0.5, 0.55), (PX, PY + 1.0, 0.27), M("chair", (0.12, 0.12, 0.14)))
PB.box((0.5, 0.1, 0.8), (PX, PY + 1.25, 0.95), M("chair", (0.12, 0.12, 0.14)))
for i in range(-3, 4):                                       # reporters' chairs
    for j in range(2):
        PB.box((0.5, 0.5, 0.5), (PX + i * 1.1, PY - 4.0 - j * 1.4, 0.25), M("rchair", (0.2, 0.2, 0.24)))
PRESS = PB.done()
PSEAT = V(PX, PY + 0.95, 0.6)
# Mahomes' living room at x=400: couch, TV, bed in the corner
LX, LY = 400.0, 0.0
LB = STR.Batch("living")
LB.box((40, 40, 0.2), (LX, LY, -0.1), M("lfloor", (0.62, 0.45, 0.3)))
LB.box((14, 0.3, 5), (LX, LY + 4.0, 2.5), M("lwall", (0.85, 0.82, 0.74)))
LB.box((0.3, 12, 5), (LX - 6.5, LY, 2.5), M("lwall", (0.85, 0.82, 0.74)))
LB.box((5, 6, 0.04), (LX - 1.0, LY, 0.02), M("rug", (0.7, 0.12, 0.14)))
LB.box((3.0, 1.0, 0.45), (LX, LY + 2.6, 0.32), M("couch", (0.3, 0.32, 0.4)))         # couch: seat, back, arms
LB.box((3.0, 0.3, 0.9), (LX, LY + 3.2, 0.6), M("couch", (0.3, 0.32, 0.4)))
for _sx in (-1, 1):
    LB.box((0.3, 1.0, 0.7), (LX + _sx * 1.6, LY + 2.6, 0.45), M("couch", (0.3, 0.32, 0.4)))
LB.box((2.4, 0.15, 1.4), (LX, LY - 3.0, 1.5), M("tv", (0.05, 0.05, 0.06)))
LB.box((2.6, 0.5, 0.6), (LX, LY - 3.0, 0.3), M("tvstand", (0.4, 0.28, 0.18)))
LB.box((2.2, 2.4, 0.5), (LX - 4.6, LY + 2.4, 0.25), M("bed", (0.95, 0.95, 0.97)))     # bed
LB.box((2.2, 0.3, 1.0), (LX - 4.6, LY + 3.7, 0.5), M("headboard", (0.4, 0.28, 0.18)))
LB.box((0.8, 0.5, 0.2), (LX - 4.6, LY + 3.2, 0.6), M("pillow", (0.97, 0.97, 0.98)))
LB.box((2.2, 1.6, 0.12), (LX - 4.6, LY + 1.9, 0.56), M("blanket", KRED))
LIVING = LB.done()
COUCH = V(LX, LY + 2.6, 0.55)
BED = V(LX - 4.6, LY + 2.4, 0.5)
# dentist at x=450
DX_, DY_ = 450.0, 0.0
DB2 = STR.Batch("dentist")
DB2.box((30, 30, 0.2), (DX_, DY_, -0.1), M("dfloor", (0.85, 0.88, 0.9)))
DB2.box((10, 0.3, 5), (DX_, DY_ + 3.5, 2.5), M("dwall", (0.7, 0.88, 0.9)))
DB2.box((0.95, 2.3, 0.22), (DX_, DY_ + 0.55, 0.62), M("dchair", (0.3, 0.6, 0.7)))          # one long recliner cushion
DB2.box((0.6, 0.35, 0.16), (DX_, DY_ + 1.55, 0.79), M("dchair2", (0.25, 0.5, 0.6)))          # headrest
DB2.box((0.12, 1.4, 0.08), (DX_ - 0.52, DY_ + 0.5, 0.78), STEEL); DB2.box((0.12, 1.4, 0.08), (DX_ + 0.52, DY_ + 0.5, 0.78), STEEL)
DB2.cyl(0.2, 0.5, (DX_, DY_ + 0.55, 0.25), STEEL, seg=10)
DB2.cyl(0.25, 0.08, (DX_ + 0.6, DY_ + 0.8, 2.1), STR.glow("dlamp", (1.0, 0.98, 0.9), 4.0), seg=12)
DENTIST = DB2.done()
# pool at x=500
QX, QY = 500.0, 0.0
QB = STR.Batch("pool")
QB.box((40, 40, 0.2), (QX, QY, -0.1), M("deck", (0.88, 0.85, 0.78)))
QB.box((8, 6, 0.1), (QX, QY + 1, 0.9), M("water", (0.2, 0.65, 0.88)))
for _sx in (-1, 1):
    QB.box((0.3, 6.6, 1.0), (QX + _sx * 4.15, QY + 1, 0.5), M("poolrim", (0.95, 0.95, 0.95)))
QB.box((8.6, 0.3, 1.0), (QX, QY - 2.15, 0.5), M("poolrim", (0.95, 0.95, 0.95)))
QB.box((8.6, 0.3, 1.0), (QX, QY + 4.15, 0.5), M("poolrim", (0.95, 0.95, 0.95)))
POOL = QB.done()
# beach at x=600: the talk guy's vacation
BX_, BY_ = 600.0, 0.0
BB_ = STR.Batch("beach")
BB_.box((90, 30, 0.2), (BX_, BY_ - 8, -0.1), M("sand", (0.94, 0.85, 0.62)))
BB_.box((90, 120, 0.2), (BX_, BY_ + 67, -0.05), M("ocean", (0.1, 0.45, 0.7)))
BB_.cyl(0.05, 2.4, (BX_ - 0.8, BY_ - 0.5, 1.2), M("pole", (0.9, 0.9, 0.9)), seg=6)
BB_.cyl(1.4, 0.4, (BX_ - 0.8, BY_ - 0.5, 2.4), M("umb", (0.95, 0.75, 0.2)), seg=10, r2=0.05)
BB_.box((0.7, 1.4, 0.08), (BX_, BY_ - 0.2, 0.3), M("lounger", (0.9, 0.3, 0.3)))
BEACH = BB_.done()
LOUNGE = V(BX_, BY_ - 0.4, 0.38)


# ================================================================ shots
def k_in(t, t0, d=0.18):
    return ease(clamp((t - t0) / d))


def presser(t, ex="hyped", always=True, mic=False):
    sit_at(PM, PSEAT, 180, ex, armL=(55, 0), armR=(55, 0) if not mic else (75, -10), elL=85, elR=85 if not mic else 60, twL=12, twR=12)
    talk(PM, t, ex, always)


def s00_hook(t):
    reset(t)
    tuni, tif, treal = W("00_hook", "universe"), W("00_hook", "if", 1), W("00_hook", "reality")
    if t < tuni:                                             # the presser: he never stops
        presser(t)
        u = ease(t / tuni)
        cam(V(PX + 0.3, PY - lerp(5.5, 2.4, u), 1.5), V(PX, PY + 0.9, 1.25), 26)
    elif t < tif - 0.1:                                      # ...holding the universe together
        cam(V(0, -18, 1.4), V(HW + 25, 10, 22), 20)
    elif t < treal - 0.1:                                    # if he stops talking
        presser(t, "stare", always=False)
        hd = head_pos(PM); cam(hd + V(0.3, -1.5, 0.05), hd + V(0, 0, -0.08), 30)
    else:                                                    # reality breaks
        cam(V(0, -18, 1.4), V(HW + 25, 10, 22), 20, amp=0.08, t=t)


def s01_pm(t):
    reset(t)
    toline, tfans, tmic, tlove = W("01_pm", "o-line"), W("01_pm", "fans"), W("01_pm", "microphone"), W("01_pm", "love")
    presser(t, mic=t > tlove)
    if t < toline - 0.2:
        cam(V(PX + 0.4, PY - 2.3, 1.5), V(PX, PY + 0.9, 1.3), 28)
    elif t < tfans - 0.1:                                    # shoutout the O-line: the big guys wave from the field
        for k, g in enumerate(LINE):
            arms_up(g, V(-2.5 + k * 2.5, 0), 180, "hyped", t)
        cam(V(1.0, -7.0, 1.6), V(0, 0, 1.4), 24)
    elif t < tmic - 0.1:                                     # shoutout the fans
        cam(V(HW - 2, -6, 1.6), V(HW + 12, 4, 6), 22)
    else:                                                    # shoutout this microphone. love this microphone.
        hd = head_pos(PM); cam(hd + V(0.6, -1.6, -0.1), hd + V(0, 0, -0.25), 30)


def s02_glitch(t):
    reset(t)
    tbr, tsky, tflip, tkel, tlamp = (W("02_glitch", "breath"), W("02_glitch", "sky"), W("02_glitch", "flips"),
                                     W("02_glitch", "travis"), W("02_glitch", "lamp"))
    if t < tsky - 0.15:                                      # the second he takes a breath
        presser(t, "neutral" if t < tbr else "stare", always=t < tbr - 0.6)
        hd = head_pos(PM); u = ease((t - L("02_glitch")) / 1.6)
        cam(hd + V(0.2, -lerp(1.8, 1.1, u), 0.0), hd + V(0, 0, -0.05), 32)
    elif t < tkel - 0.15:                                    # the sky is a loading screen / the stadium flips
        if t < tflip - 0.1:
            cam(V(0, -18, 1.4), V(HW + 25, 10, 22), 20, amp=0.05, t=t)
        else:
            cam(V(-4, -24, 6.0), V(HW + 8, 6, 4), 22, amp=0.08, t=t)
    else:                                                    # Travis Kelce turns into a lamp
        p = V(HW + 1.2, 2.0)
        if t < tlamp:
            stand(KEL, p, -90, "hyped", armL=(15, 10), armR=(15, 10))
        else:
            LAMP.location = (p.x, p.y, 0); LAMP.rotation_euler = (0, 0, math.radians(90))
            puffs(t, tlamp, V(p.x, p.y, 1.0), 10, 1.0, 0.9, 1.0)
        cam(V(p.x - 3.6, p.y - 1.0, 1.6), V(p.x, p.y, 1.3), 28)


def s03_hire(t):
    reset(t)
    tguy, tone, tkeep, t247 = W("03_hire", "guy"), W("03_hire", "one"), W("03_hire", "keep"), W("03_hire", "twenty")
    presser(t)
    gp = V(PX + 1.3, PY + 1.0)
    if t < tguy:
        u = ease((t - L("03_hire") + 0.12) / max(0.4, tguy - L("03_hire")))
        walk(GUY, gp + V(4.0 * (1 - u), 0), -90, t, "smug", speed=5)
    elif t < tkeep:
        stand(GUY, gp, 200, "stare", armL=(60, -10), elL=80, armR=(10, 10))
        CLIP.location = palm(GUY, "L") + V(0.12, 0.05, -0.2)
    else:                                                    # pokes him to keep him going
        stand(GUY, gp, 250, "stern", armL=(60, -10), elL=80, armR=(lerp(40, 85, 0.5 + 0.5 * math.sin(t * 14)), 0), elR=10)
        CLIP.location = palm(GUY, "L") + V(0.12, 0.05, -0.2)
    WD.settle()
    HEADSET.location = head_pos(GUY) + V(0, 0, 0.18); HEADSET.rotation_euler = (0, 0, math.radians(20))
    if t < tone - 0.1:
        cam(V(PX + 1.8, PY - 2.8, 1.6), V(PX + 0.8, PY + 0.9, 1.3), 24)
    elif t < t247 - 0.1:
        cam(V(PX + 1.5, PY - 2.4, 1.5), V(PX + 0.7, PY + 1.0, 1.3), 28)
    else:
        hd = head_pos(GUY); cam(hd + V(-0.4, -1.8, 0.0), hd + V(0, 0, -0.1), 30)


def s04_pm2(t):
    reset(t)
    tcl, tlike = W("04_pm2", "have"), W("04_pm2", "like")
    presser(t)
    gp = V(PX - 1.7, PY - 0.9)
    stand(GUY, gp, 165, "stern", armL=(150, 10), elL=10, armR=(150, -10), elR=10)
    WD.settle()
    CARD.location = (palm(GUY, "L") + palm(GUY, "R")) / 2 + V(0, -0.05, 0.25); CARD.rotation_euler = (0, 0, math.radians(-15))
    k = 0 if t < tcl else (1 if t < tlike else 2)
    CARDT[k].hide_render = False
    HEADSET.location = head_pos(GUY) + V(0, 0, 0.18)
    if (t - L("04_pm2")) % 4.0 < 2.0:
        cam(V(PX - 0.2, PY - 4.2, 1.6), V(PX - 0.8, PY + 0.2, 1.5), 24)
    else:
        hd = head_pos(PM); cam(hd + V(-0.5, -1.7, 0.0), hd + V(0, 0, -0.15), 30)


def s05_sleep(t):
    reset(t)
    tunder, troot = W("05_sleep", "underwater"), W("05_sleep", "through")
    if t < tunder - 0.25:                                    # talks in his sleep
        lie_up(PM, BED.x, BED.y - 0.6, 0, "bored", z=0.5)
        PM.set_face("shocked" if (t * 6.5) % 1 < 0.5 else "bored")
        for k, z in enumerate(ZS):
            a = ((t * 0.6 + k / 3) % 1)
            z.location = V(BED.x + 0.3 + a * 0.5, BED.y + 1.0, 1.2 + a * 1.2); z.rotation_euler = (math.pi / 2, 0, 0)
        cam(V(BED.x + 0.4, BED.y - 1.2, 3.0), V(BED.x, BED.y + 0.7, 0.7), 28)
    elif t < troot - 0.2:                                    # talks underwater
        p = V(QX, QY + 1.0)
        stand(PM, p, 180, "shocked", z=-0.55, armL=(30, 40), armR=(30, 40))
        PM.set_face("shocked" if (t * 6.5) % 1 < 0.5 else "hyped")
        hd = head_pos(PM)
        for k, b in enumerate(BUBS):
            a = ((t * 0.9 + k / 10) % 1)
            b.location = hd + V(0.15 * math.sin(k * 2.1), -0.2, 0.05 + a * 0.9)
        cam(V(QX + 0.8, QY - 1.6, 1.25), hd + V(0, 0, 0.05), 30)
    else:                                                    # through a whole root canal
        lie_up(PM, DX_, DY_ + 0.45, 0, "shocked", arms=(10, 15), z=0.73)
        PM.set_face("shocked" if (t * 6.5) % 1 < 0.5 else "hyped")
        stand(DOC, V(DX_ + 0.85, DY_ + 1.1), -90, "stare", armR=(80, -10), elR=40, armL=(50, 0), elL=60, lean=18)
        cam(V(DX_ - 1.3, DY_ - 0.6, 2.4), V(DX_ + 0.1, DY_ + 0.9, 0.9), 26)


def s06_bye(t):
    reset(t)
    tguy, tmah, tnap = W("06_bye", "guy"), W("06_bye", "mahomes"), W("06_bye", "nap")
    if t < tguy - 0.15:                                      # the bye week: an empty stadium
        cam(V(0, -12, 1.8), V(0, 30, 3.0), 22)
    elif t < tmah - 0.15:                                    # the guy goes on vacation
        lie_up(GUY, LOUNGE.x, LOUNGE.y - 0.4, 0, "smug", arms=(10, 70), z=0.38)
        cam(V(BX_ + 1.0, BY_ - 1.6, 1.9), V(BX_, BY_ + 0.3, 0.5), 28)
    else:                                                    # Mahomes lays down. just one nap...
        k = clamp((t - tmah) / 0.8)
        if k < 1:
            sit_at(PM, COUCH, 180, "bored")
        else:
            lie_up(PM, COUCH.x, COUCH.y - 0.1, 90, "bored", z=0.5)
            PM.set_face("flop" if t > tnap else "bored")
        cam(V(LX + 1.8, LY + 1.0, 2.5), V(LX + 1.3, LY + 2.5, 0.7), 28)


def float_scene(t, k_up, slam=None):
    """the field with gravity off: cows, linemen, the coach, a goalpost"""
    for k, c in enumerate(COWS):
        base = V(-6 + k * 4.0, 6 + (k % 2) * 4.0, 0)
        z = k_up * (3.0 + k * 1.5 + 0.4 * math.sin(t * 1.1 + k))
        if slam is not None:
            z *= 1 - ease(clamp((t - slam) / 0.25))
        c.location = base + V(0, 0, z); c.rotation_euler = (k_up * 0.5 * math.sin(t * 0.6 + k), k_up * 0.3 * math.sin(t * 0.8 + k), k + t * 0.2 * k_up)
    for k, g in enumerate(LINE):
        p = V(-4 + k * 4.0, -2.0)
        z = k_up * (1.5 + k * 0.9)
        if slam is not None:
            z *= 1 - ease(clamp((t - slam) / 0.25))
        if z > 0.05:
            floaty(g, p, 180, t, "flop", z, 0.6, k)
        else:
            g.set_face("flop"); g.pose(p.x, p.y, 180, crouch=0.3, armL=(30, 30), armR=(30, 30))
    rp = V(2.0, 1.5)
    z = k_up * 2.6
    if slam is not None:
        z *= 1 - ease(clamp((t - slam) / 0.25))
    if z > 0.05:
        floaty(REID, rp, 200, t, "stern", z, 0.25, 5)
        WD.settle(); SHEET.location = palm(REID, "R") + V(0, -0.1, 0.1); SHEET.rotation_euler = (math.radians(70), 0, 0)
        REID.limbs["R"]["sh"].rotation_euler = (math.radians(100), 0, 0)
    else:
        stand(REID, rp, 200, "stern", armR=(60, 0), elR=40)
    GPOST.location = V(0, 14, 0.0 + k_up * 4.0 * (1 - (ease(clamp((t - slam) / 0.25)) if slam is not None else 0)))
    GPOST.rotation_euler = (k_up * 0.2 * math.sin(t * 0.5), k_up * 0.25, 0)


def s07_grav(t):
    reset(t)
    tcow, tline, treid = W("07_grav", "cows"), W("07_grav", "linemen"), W("07_grav", "andy")
    float_scene(t, ease((t - L("07_grav")) / 1.0))
    if t < tcow - 0.15:
        cam(V(9, -14, 2.0), V(0, 4, 3.5), 20)
    elif t < tline - 0.15:
        cam(V(4, -1.0, 2.6), V(-1, 8, 4.0), 22)
    elif t < treid - 0.15:
        cam(V(5.0, -9.0, 2.6), V(0, -2, 2.8), 22)
    if t >= treid - 0.15:
        hd = head_pos(REID); cam(hd + V(0.8, -3.2, 0.2), hd + V(0, 0, -0.5), 26)
    else:
        hd = head_pos(REID); cam(hd + V(1.6, -2.8, 0.3), hd + V(0, 0, -0.4), 26)


def s08_pm3(t):
    reset(t)
    tup, ttwo = W("08_pm3", "up"), W("08_pm3", "two")
    u = ease(clamp((t - tup) / 3.0)) if t > tup else 0.0
    z = lerp(2.2, 1.2, u)
    p = V(LX, LY + 1.0)
    floaty(PM, p, 180, t, "shocked", z, 0.35, 2)
    talk(PM, t, "hyped" if t > ttwo else "shocked", True)
    hd = head_pos(PM)
    if t < ttwo - 0.15:
        cam(V(LX + 2.6, LY - 3.2, 1.8), V(LX, LY + 1.0, z + 0.6), 24, amp=0.04, t=t)
    else:
        cam(hd + V(0.4, -1.9, -0.1), hd + V(0, 0, -0.1), 30)


def s09_end(t):
    reset(t)
    tslam, tthat = W("09_end", "slams"), W("09_end", "that's")
    if t < tthat - 0.15:                                     # everything slams back down
        float_scene(t, 1.0, slam=tslam)
        for k, c in enumerate(COWS):
            puffs(t, tslam + 0.25, V(c.location.x, c.location.y, 0.3), 6, 1.2, 0.9, 0.8)
        cam(V(7, -10, 2.0), V(0, 3, 2.2), 20, amp=0.08 if t > tslam + 0.2 else 0.0, t=t)
    else:                                                    # and that's why he never stops talking. ever.
        presser(t)
        stand(GUY, V(PX + 1.3, PY + 1.0), 200, "smug", armL=(60, -10), elL=80)
        WD.settle(); HEADSET.location = head_pos(GUY) + V(0, 0, 0.18); CLIP.location = palm(GUY, "L") + V(0.12, 0.05, -0.2)
        u = ease((t - tthat) / 3.5)
        cam(V(PX + 0.6, PY - lerp(3.6, 2.2, u), 1.5), V(PX + 0.4, PY + 0.9, 1.3), 26)


SHOTS_ = [("s00_hook", None, s00_hook), ("s01_pm", "01_pm", s01_pm), ("s02_glitch", "02_glitch", s02_glitch), ("s03_hire", "03_hire", s03_hire),
          ("s04_pm2", "04_pm2", s04_pm2), ("s05_sleep", "05_sleep", s05_sleep), ("s06_bye", "06_bye", s06_bye), ("s07_grav", "07_grav", s07_grav),
          ("s08_pm3", "08_pm3", s08_pm3), ("s09_end", "09_end", s09_end)]
_st = [0.0 if l is None else L(l) - 0.12 for n, l, f in SHOTS_]
SHOTS = [(n, _st[i], _st[i + 1] if i + 1 < len(_st) else DUR, f, False) for i, (n, l, f) in enumerate(SHOTS_)]
if __name__ == "__main__":
    run(SHOTS, DUR)
