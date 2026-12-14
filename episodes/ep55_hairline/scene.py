"""Ep55: What if LeBron James' hairline grew legs and ran away?
No logos.  python3 scene.py chunk|multi|times|plan ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
PUR_, GLD_ = (0.33, 0.12, 0.5), (0.98, 0.75, 0.1)
WORLD_CFG = dict(set="arena", fans=[PUR_, GLD_, (0.95, 0.95, 0.95), PUR_, (0.2, 0.2, 0.22)])
from goof import *
from field import *
import street as STR
import world as WD
from mathutils import Matrix, Euler, Vector
from blocky import blockify
from goose import goose_template, hero_goose, waddle
from street import sign_text
import random as _rnd
import random
TAU = 2 * math.pi

TM = json.load(open(os.path.join(HERE, "timing.json"))) if os.path.exists(os.path.join(HERE, "timing.json")) else [dict(end=40.0)]
DUR = TM[-1]["end"] + 0.8
WD.CAM.data.clip_end = 3000
WD.ball.hide_render = True
for _c in WD.ball.children_recursive:
    _c.hide_render = True
WD.ball.location = (0, -3000, -500)
_R = _rnd.Random(55)
NRED, NGLD = (0.7, 0.05, 0.07), (0.78, 0.6, 0.25)                # 49ers red, gold
OGR, OGD = (0.1, 0.27, 0.18), (1.0, 0.72, 0.1)                   # Green Bay-ish green, gold
OPP1, OPP2 = (0.15, 0.2, 0.3), (0.9, 0.9, 0.92)
GRN, GLD, WHT_, RED_ = (0.09, 0.3, 0.2), (0.98, 0.74, 0.12), (0.97, 0.97, 0.97), (0.78, 0.08, 0.1)
BLK = (0.07, 0.07, 0.08)
SC = bpy.context.scene
goofify_world(bright=True)


def V(x, y, z=0.0):
    return Vector((x, y, z))


def M(name, col, gloss=False):
    return smat(name, col, "slab", gloss=gloss)


INK = M("ink", (0.03, 0.03, 0.035)); WHT = M("white", (0.96, 0.96, 0.96))
STEEL = M("steel", (0.62, 0.64, 0.68), gloss=True)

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


def ko_stars(t, head, r=0.32):
    for k, o in enumerate(STARS):
        a = t * 6.0 + k * TAU / 3
        o.location = head + V(r * math.cos(a), r * math.sin(a), 0.32 + 0.04 * math.sin(t * 14 + k)); o.scale = (1.4,) * 3


# ================================================================ timing straight from the aligned words
WJ = json.load(open(os.path.join(HERE, "words.json"))) if os.path.exists(os.path.join(HERE, "words.json")) else {}
LS = {ln["id"]: ln["start"] for ln in TM if "id" in ln}


def W(lid, word, nth=0):
    """global start time of the nth word in a line equal to `word` (case-insensitive, punctuation stripped)"""
    hits = [s for s, e, w in WJ.get(lid, []) if w.lower().strip(".,!?'\"") == word.lower()]
    return LS[lid] + hits[min(nth, len(hits) - 1)] if hits else LS.get(lid, 0.0)


def L(lid):
    return LS[lid]


# ================================================================ cast
FACES = ("determined", "shocked", "hyped", "smug", "sad", "scared", "stern", "flop", "bored", "stare")
SKINS = [(0.36, 0.23, 0.15), (0.93, 0.77, 0.64), (0.6, 0.42, 0.3), (0.45, 0.3, 0.2), (0.9, 0.73, 0.6), (0.75, 0.55, 0.4)]


def BG(name, h, kit, look, faces=FACES):
    g = Goof(name, h, kit, look, faces=faces)
    blockify(g, kit, look)
    return g


LK = dict(jersey=PUR_, trim=GLD_, pants=PUR_, shoes=(0.97, 0.97, 0.97), sleeves=False, number=23)
LEBRON = BG("lebron", 2.06, LK, dict(skin=(0.36, 0.23, 0.15), build=1.45, hair=(0.04, 0.03, 0.03), hair_style="buzz",
                                     beard=(0.04, 0.03, 0.03), beard_style="full"))
PJ = BG("lebronpj", 2.06, dict(jersey=(0.4, 0.2, 0.6), trim=(0.4, 0.2, 0.6), pants=(0.4, 0.2, 0.6), shoes=(0.36, 0.23, 0.15), sleeves=True),
        dict(skin=(0.36, 0.23, 0.15), build=1.45, hair=(0.04, 0.03, 0.03), hair_style="buzz", beard=(0.04, 0.03, 0.03), beard_style="full"))
MATE = BG("mate", 1.95, dict(jersey=PUR_, trim=GLD_, pants=PUR_, shoes=(0.97, 0.97, 0.97), sleeves=False, number=3),
          dict(skin=SKINS[2], build=1.3), ("determined", "shocked", "hyped", "stare"))
OPPS = [BG(f"opp{k}", 1.95, dict(jersey=(0.95, 0.95, 0.95), trim=(0.1, 0.35, 0.7), pants=(0.95, 0.95, 0.95), shoes=BLK, sleeves=False, number=n),
           dict(skin=SKINS[(1, 0)[k]], build=1.3), ("determined", "shocked", "hyped", "stare")) for k, n in enumerate((11, 30))]
PEOPLE = [LEBRON, PJ, MATE] + OPPS
WD.settle()
LB_HAIR = [o for o in LEBRON.root.children_recursive if "_hair" in o.name]
PJ_HAIR = [o for o in PJ.root.children_recursive if "_hair" in o.name]


def show_hair(objs, v):
    for o in objs:
        o.hide_render = not v

# --- the goose ref
TPL = goose_template(); REFT = goose_template("refgoose_tpl", ref=True)
GOOSE = hero_goose(REFT, "goose")
for _o in (TPL, REFT):
    _o.location = (0, -3000, -500)
GOOSE.location = (0, -3000, -500)

# --- the hairline: a fuzzy black arc with googly eyes, skinny legs, tiny arms, red sneakers
HM = M("hlhair", (0.03, 0.025, 0.025)); HSK = M("hlskin", (0.36, 0.23, 0.15)); HRD = M("hlshoe", (0.85, 0.08, 0.1))
HL = empty("hairline")
HL_BODY = empty("hl_body"); HL_BODY.parent = HL; HL_BODY.location = (0, 0, 0.16)
for k in range(11):                                                   # the arc: curls along a half circle (x-z plane, opening down)
    a = math.pi * k / 10
    for j, (dr, rr) in enumerate(((0.0, 0.055), (0.035, 0.04), (-0.03, 0.038))):
        ico(f"hl_curl{k}_{j}", rr, (math.cos(a) * (0.17 + dr), (j - 1) * 0.025, math.sin(a) * (0.17 + dr) * 0.75), HM, HL_BODY, 1)
for sx in (-1, 1):                                                    # googly eyes on the front of the arc
    ico(f"hl_eye{sx}", 0.042, (sx * 0.045, 0.06, 0.13), WHT, HL_BODY, 2)
    ico(f"hl_pup{sx}", 0.02, (sx * 0.045, 0.098, 0.125), INK, HL_BODY, 1)
cube((0.05, 0.01, 0.012), (0, 0.075, 0.08), M("hlmouth", (0.45, 0.05, 0.08)), HL_BODY)
HL_SHIRT = empty("hl_shirt"); HL_SHIRT.parent = HL_BODY
for k in range(5):
    cube((0.024, 0.07, 0.075), (-0.048 + k * 0.024, 0, -0.035), WHT if k % 2 == 0 else INK, HL_SHIRT)
WHISTLE = cyl(0.012, 0.035, (0.03, 0.05, -0.02), STEEL, HL_SHIRT, 8); WHISTLE.rotation_euler = (math.pi / 2, 0, 0)
HL_LEGS = {}
HL_ARMS = {}
for side, sx in (("L", -1), ("R", 1)):
    hp = empty(f"hl_hip{side}"); hp.parent = HL; hp.location = (sx * 0.035, 0, 0.155)
    cyl(0.009, 0.13, (0, 0, -0.065), HSK, hp, 6)
    cube((0.035, 0.065, 0.025), (0, 0.012, -0.14), HRD, hp)
    cube((0.037, 0.02, 0.012), (0, 0.042, -0.15), WHT, hp)
    HL_LEGS[side] = hp
    sh = empty(f"hl_sh{side}"); sh.parent = HL_BODY; sh.location = (sx * 0.06, 0.01, -0.01)
    cyl(0.007, 0.08, (0, 0, -0.04), HSK, sh, 6)
    ico(f"hl_hand{side}", 0.014, (0, 0, -0.085), WHT, sh, 1)
    HL_ARMS[side] = sh
HL.location = (0, -3000, -500)
HL_PARTS = [o for o in bpy.data.objects if o.name.startswith("hl_")] + [HL]


def hairline(t, p, face=0.0, s=1.0, walk=0.0, shirt=False, legs=True, arms=True, z=0.0, hop=0.0, tilt=0.0):
    """walk: speed of the leg swing (0 = standing still); hop: little bounce height"""
    HL.location = Vector((p.x, p.y, z + hop * abs(math.sin(t * 9))))
    HL.rotation_mode = "XYZ"; HL.rotation_euler = (math.radians(tilt), 0, -math.radians(face))
    HL.scale = (s, s, s)
    ph = math.sin(t * (walk or 1) * 1.0)
    for side, sx in (("L", -1), ("R", 1)):
        HL_LEGS[side].rotation_euler = (math.radians(35 * ph * sx) if walk else 0, 0, 0)
        HL_ARMS[side].rotation_euler = (math.radians(-35 * ph * sx) if walk else 0, 0, math.radians(sx * 15))
        for o in [HL_LEGS[side]] + list(HL_LEGS[side].children_recursive):
            o.hide_render = not legs
        for o in [HL_ARMS[side]] + list(HL_ARMS[side].children_recursive):
            o.hide_render = not arms
    HL_BODY.location = (0, 0, 0.16 if legs else 0.0)
    HL_BODY.rotation_euler = (0, 0, 0)
    for o in [HL_SHIRT] + list(HL_SHIRT.children_recursive):
        o.hide_render = not shirt
    if walk:
        HL_BODY.location.z += 0.015 * abs(math.sin(t * walk))


def hl_arm(side, up=0.0, out=0.0):
    HL_ARMS[side].rotation_euler = (math.radians(-up), 0, math.radians(out))


# ================================================================ props
BALL = sphere(0.12, (0, -3000, -500), M("bball", (0.85, 0.42, 0.12)))
BOTTLE = empty("tonic")
cyl(0.07, 0.24, (0, 0, 0.12), M("tonicg", (0.2, 0.75, 0.35)), BOTTLE, 12)
cyl(0.03, 0.08, (0, 0, 0.28), M("tonicg", (0.2, 0.75, 0.35)), BOTTLE, 10)
cyl(0.035, 0.04, (0, 0, 0.34), WHT, BOTTLE, 10)
cube((0.1, 0.005, 0.09), (0, 0.068, 0.12), M("tonicl", (0.98, 0.95, 0.75)), BOTTLE)
ZZ = [sign_text("Z", 0.2, (0.6, 0.7, 1.0), (0, -3000, -500)) for _ in range(3)]
PROPS = [BALL, BOTTLE, POW, *SMOKE, *STARS, *ZZ]
BASESC = {o.name: tuple(o.scale) for o in PROPS}

# ================================================================ sets
# --- bedroom at x=300, night (ep48's proven room: bed along x, head at -x, camera from -y)
BRX, BRY = 300.0, 0.0
BB_ = STR.Batch("bedroom")
BB_.box((7, 6, 0.1), (BRX, BRY + 1.0, -0.05), M("wood_n", (0.3, 0.24, 0.22)))
BB_.box((7, 0.2, 3.4), (BRX, BRY + 4.0, 1.7), M("wall_n", (0.24, 0.26, 0.42)))
BB_.box((0.2, 6, 3.4), (BRX - 3.5, BRY + 1.0, 1.7), M("wall_n", (0.24, 0.26, 0.42)))
WINX = BRX + 1.4
BB_.box((1.6, 0.06, 1.2), (WINX, BRY + 3.92, 1.9), M("night", (0.05, 0.08, 0.22)))           # open window: night sky
BB_.box((1.8, 0.1, 0.1), (WINX, BRY + 3.86, 1.27), M("wframe_n", (0.75, 0.75, 0.8)))          # sill
BB_.box((1.8, 0.1, 0.1), (WINX, BRY + 3.86, 2.53), M("wframe_n", (0.75, 0.75, 0.8)))
for sx in (-1, 1):
    BB_.box((0.1, 0.1, 1.3), (WINX + sx * 0.85, BRY + 3.86, 1.9), M("wframe_n", (0.75, 0.75, 0.8)))
BB_.box((0.5, 0.5, 0.06), (WINX, BRY + 3.62, 1.25), M("wframe_n", (0.75, 0.75, 0.8)))           # inner sill ledge
for k in range(14):
    BB_.ico(0.025, (WINX - 0.6 + (k % 7) * 0.2, BRY + 3.9, 1.5 + (k // 7) * 0.6), M("starw", (1.0, 1.0, 0.85)))
BB_.box((2.2, 1.5, 0.45), (BRX - 0.9, BRY + 2.2, 0.22), M("bedframe", (0.45, 0.3, 0.2)))
BB_.box((2.1, 1.45, 0.18), (BRX - 0.9, BRY + 2.2, 0.54), M("mattress", (0.85, 0.85, 0.92)))
BB_.box((1.4, 1.5, 0.1), (BRX - 0.5, BRY + 2.2, 0.66), M("blanket_n", (0.32, 0.16, 0.5)))
BB_.box((0.45, 0.9, 0.14), (BRX - 1.75, BRY + 2.2, 0.68), M("pillow", (0.9, 0.9, 0.95)))
BB_.box((0.12, 1.6, 1.1), (BRX - 2.05, BRY + 2.2, 0.55), M("bedframe", (0.45, 0.3, 0.2)))
BB_.box((0.55, 0.5, 0.6), (BRX - 2.0, BRY + 0.95, 0.3), M("nstand", (0.4, 0.28, 0.2)))
BB_.box((0.34, 0.16, 0.18), (BRX - 2.0, BRY + 0.95, 0.69), M("clockb", (0.08, 0.08, 0.09)))
BB_.box((1.2, 0.06, 1.6), (BRX - 1.0, BRY + 3.88, 2.0), M("poster_n", (0.33, 0.12, 0.5)))
BEDROOM = BB_.done()
CLOCKT = sign_text("3:00", 0.09, (1.0, 0.1, 0.1), (BRX - 2.0, BRY + 0.865, 0.665))
_pt = sign_text("23", 0.5, (0.98, 0.75, 0.1), (BRX - 1.0, BRY + 3.84, 2.0))

# --- desert highway at x=500, night, along +y
HX, HY = 500.0, 0.0
RB_ = STR.Batch("road")
RB_.box((80, 500, 0.2), (HX, HY + 200, -0.12), M("sand_n", (0.36, 0.28, 0.24)))
RB_.box((8, 500, 0.1), (HX, HY + 200, -0.02), M("asphalt_n", (0.12, 0.12, 0.14)))
for j in range(0, 120):
    RB_.box((0.15, 2.0, 0.01), (HX, HY - 40 + j * 4.0, 0.035), M("lane_n", (0.9, 0.8, 0.3)))
for k in range(40):                                                  # cacti
    x_ = HX + _R.choice((-1, 1)) * _R.uniform(7, 30); y_ = HY + _R.uniform(-40, 200)
    h_ = _R.uniform(1.2, 2.6)
    RB_.cyl(0.16, h_, (x_, y_, h_ / 2), M("cactus", (0.15, 0.35, 0.2)), seg=8)
    if _R.random() < 0.7:
        RB_.cyl(0.1, 0.6, (x_ + 0.3, y_, h_ * 0.6), M("cactus", (0.15, 0.35, 0.2)), seg=8)
for k in range(10):                                                  # mesas on the horizon
    RB_.box((_R.uniform(20, 40), _R.uniform(10, 20), _R.uniform(8, 18)), (HX + _R.choice((-1, 1)) * _R.uniform(60, 120), HY + _R.uniform(80, 300), 4), M("mesa_n", (0.26, 0.17, 0.2)))
ROAD = RB_.done()
class _Semi:
    pass


SEMI = _Semi(); SEMI.root = empty("semi")
_RED, _CHR, _GL = M("semi_red", (0.75, 0.1, 0.08)), M("semi_chrome", (0.75, 0.76, 0.8), gloss=True), M("semi_glass", (0.06, 0.08, 0.14), gloss=True)
cube((2.4, 2.6, 2.4), (0, 0.6, 1.95), _RED, SEMI.root)                          # cab
cube((2.42, 0.05, 1.0), (0, 1.92, 2.45), _GL, SEMI.root)                          # windshield (dark, nobody visible)
for sx in (-1, 1):
    cube((0.05, 1.2, 0.8), (sx * 1.21, 0.9, 2.45), _GL, SEMI.root)              # side windows
cube((2.2, 1.8, 1.1), (0, 2.75, 1.25), _RED, SEMI.root)                          # hood
cube((1.6, 0.06, 0.9), (0, 3.66, 1.25), _CHR, SEMI.root)                         # grille
cube((2.5, 0.3, 0.35), (0, 3.7, 0.55), _CHR, SEMI.root)                          # bumper
for sx in (-1, 1):
    cyl(0.12, 2.2, (sx * 1.0, -0.65, 3.4), _CHR, SEMI.root, 10)                  # stacks
cube((2.5, 11.0, 3.0), (0, -6.6, 2.3), M("trailer", (0.88, 0.88, 0.9)), SEMI.root)
for (wy, sx) in [(wy, sx) for wy in (2.7, -0.3, -9.5, -10.9) for sx in (-1, 1)]:
    _w = cyl(0.55, 0.45, (sx * 1.05, wy, 0.55), M("tire_t", (0.05, 0.05, 0.06)), SEMI.root, 16)
    _w.rotation_euler = (0, math.pi / 2, 0)
HEADL = [cube((0.4, 0.05, 0.22), (sx * 0.8, 3.68, 1.45), STR.glow("headl", (1.0, 0.95, 0.75), 6.0), SEMI.root) for sx in (-1, 1)]
BEAM = cube((2.4, 10.0, 0.02), (0, 9.0, 0.04), STR.glow("beam", (1.0, 0.92, 0.6), 1.2, alpha=0.35), SEMI.root)
CARS = [SEMI]

# --- Utah at x=700: red rock arch at sunset
UX, UY = 700.0, 0.0
UB_ = STR.Batch("utah")
UB_.box((200, 200, 0.2), (UX, UY + 40, -0.1), M("redsand", (0.86, 0.45, 0.25)))
for k in range(14):
    UB_.box((_R.uniform(12, 30), _R.uniform(8, 18), _R.uniform(10, 26)), (UX + _R.uniform(-90, 90), UY + _R.uniform(60, 140), 6), M("butte", (0.72, 0.32, 0.18)))
for k in range(20):
    UB_.ico(_R.uniform(0.3, 0.9), (UX + _R.uniform(-12, 12), UY + _R.uniform(-4, 20), 0.1), M("rock", (0.66, 0.3, 0.17)))
UTAH = UB_.done()
bpy.ops.mesh.primitive_torus_add(major_radius=5.0, minor_radius=1.0, major_segments=24, minor_segments=8, location=(UX, UY + 12, 0))
ARCH = bpy.context.object; ARCH.data.materials.append(M("archm", (0.78, 0.33, 0.17))); ARCH.rotation_euler = (math.pi / 2, 0, 0)
ARCH.scale = (1.0, 1.35, 1.0)
for sx in (-1, 1):
    cube((2.4, 2.4, 1.2), (UX + sx * 5.0, UY + 12, 0.3), M("archm", (0.78, 0.33, 0.17)))

SKY = {"arena": (0.06, 0.06, 0.08), "night": (0.02, 0.03, 0.1), "utah": (0.98, 0.55, 0.35)}


def sky(k):
    try:
        wn = SC.world.node_tree.nodes["Background"]; wn.inputs[0].default_value = (*SKY[k], 1)
    except Exception:
        pass
    SC.world.color = SKY[k]


# ================================================================ helpers
def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    park(*PROPS, GOOSE, HL)
    for o in PROPS:
        o.scale = BASESC[o.name]; o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0)
    for c in CARS:
        c.root.location = (0, -3000, -500)
    show_hair(LB_HAIR, False); show_hair(PJ_HAIR, True)
    GOOSE.rotation_mode = "XYZ"; GOOSE.rotation_euler = (0, 0, 0); GOOSE.scale = (1, 1, 1)


def head_pos(g):
    WD.settle()
    return g.head.matrix_world.translation.copy() if hasattr(g, "head") else head_of(g)


def head_box(g):
    WD.settle()
    return [(o.matrix_world @ Vector(c)) for o in [g.head] + list(g.head.children_recursive) if o.type == "MESH" and not o.hide_render for c in o.bound_box]


def on_back(g, top_z):
    WD.settle()
    c = g.root.matrix_world.translation.copy()
    g.root.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(math.pi, 4, "X") @ Matrix.Translation(-c) @ g.root.matrix_world
    WD.settle()
    lo = min((o.matrix_world @ Vector(cc)).z for o in g.root.children_recursive if o.type == "MESH" and not o.hide_render for cc in o.bound_box)
    g.root.location.z += top_z - lo
    WD.settle()


def in_bed(g, ex):
    lie(g, BRX - 0.55, BRY + 2.2, 270, ex, arms=(10, 20))
    on_back(g, 0.63)
    back_of_head = min(q.x for q in head_box(g))
    g.root.location.x += (BRX - 1.9) - back_of_head
    WD.settle()


def forehead_spot(g):
    """top-front of the head (where the hairline sits) and the head's up/forward axes"""
    WD.settle()
    m = g.head.matrix_world
    ps = head_box(g)
    up = (m.to_3x3() @ Vector((0, 0, 1))).normalized(); fw = (m.to_3x3() @ Vector((0, 1, 0))).normalized()
    c = sum(ps, Vector()) / len(ps)
    top = max(ps, key=lambda q: (q - c).dot(up))
    return c + up * ((top - c).dot(up) * 0.92) + fw * 0.05, up, fw


def zzz(t, p):
    for k, o in enumerate(ZZ):
        a = (t * 0.6 + k / 3) % 1.0
        o.location = p + V(0.15 * k + 0.3 * a, 0.2 * a, 0.2 + 0.9 * a); o.scale = (0.6 + 0.8 * a,) * 3
        o.rotation_euler = (math.pi / 2, 0, 0.3)


def stand_court(g, p, face, ex, **kw):
    g.set_face(ex); g.pose(p.x, p.y, face, **kw)


def stamp_hit(t, t0):
    return 0 <= t - t0 < 0.3


# ================================================================ shots
def s00_hook(t):
    reset(t); sky("arena")
    tlegs, tran = W("00_hook", "legs"), W("00_hook", "ran")
    lp = V(0, 2.0)
    LEBRON.set_face("stare" if t < tran else "shocked")
    LEBRON.pose(lp.x, lp.y, 0, armL=(20, 10), armR=(20, 10) if t < tran + 0.3 else (0, 150), elL=20, elR=20 if t < tran + 0.3 else 120)
    hd, up, fw = forehead_spot(LEBRON)
    if t < tran:                                                     # sitting on his head; legs sprout on "legs"
        hairline(t, V(hd.x, hd.y), 0, s=1.15, legs=t > tlegs, arms=t > tlegs, z=hd.z - (0.16 * 1.15 if t > tlegs else 0.0) - 0.02)
        if t > tlegs:
            HL.location.z = hd.z - 0.02
    else:                                                            # hops off and sprints away across the court
        u = clamp((t - tran) / 0.35)
        p = V(hd.x, hd.y).lerp(V(lp.x + 0.6, lp.y + 0.8), u)
        z = lerp(hd.z - 0.02, 0, u) + 0.6 * math.sin(math.pi * u)
        if u >= 1:
            p = V(lp.x + 0.6 + (t - tran - 0.35) * 2.6, lp.y + 0.8 + (t - tran - 0.35) * 1.2)
            z = 0
        hairline(t, p, 70, s=1.15, walk=26 if u >= 1 else 0, z=z)
    if t < tlegs - 0.2:
        u = ease(clamp(t / 1.8))
        cam(V(lp.x + lerp(3.5, 1.2, u), lp.y + lerp(5.0, 2.2, u), lerp(1.6, 2.3, u)), V(lp.x, lp.y, lerp(1.4, 2.1, u)), 28)
    elif t < tran + 0.2:
        cam(hd + V(0.45, 1.5, 0.05), hd + V(0, 0, -0.2), 28)
    else:
        cam(V(lp.x + 1.4, lp.y + 3.8, 1.1), V(lp.x + 0.9, lp.y + 0.8, 0.95), 20)


def s01_night(t):
    reset(t); sky("night")
    tpeel, ttip, twin = W("01_night", "peels"), W("01_night", "tiptoes"), W("01_night", "window")
    in_bed(PJ, "flop")
    zzz(t, head_pos(PJ) + V(0.2, 0, 0.2))
    hd, up, fw = forehead_spot(PJ)
    show_hair(PJ_HAIR, t < tpeel - 0.05)
    if t < tpeel:                                                    # lying flat on his forehead, arc along the hairline
        hairline(t, V(hd.x, hd.y), 90, s=1.05, legs=False, arms=False, z=hd.z - 0.03)
        HL.rotation_euler = (math.radians(-90), 0, math.radians(-90))
    elif t < ttip:                                                   # peels up like a band-aid and stands on the pillow
        u = ease(clamp((t - tpeel) / 0.9))
        pz = 0.75
        hairline(t, V(lerp(hd.x, BRX - 1.62, u), lerp(hd.y, BRY + 2.0, u)), 0, s=1.05, legs=u > 0.6, arms=u > 0.6, z=lerp(hd.z - 0.03, pz, u))
        HL.rotation_euler = (math.radians(-90 * (1 - u)), 0, math.radians(-90 * (1 - u)))
    else:                                                            # tiptoes: pillow -> floor -> across the room -> sill -> out
        path = [(0.0, V(BRX - 1.62, BRY + 2.0, 0.75)), (0.5, V(BRX - 1.62, BRY + 1.1, 0.0)), (1.0, V(WINX, BRY + 3.3, 0.0)),
                (1.35, V(WINX, BRY + 3.62, 1.28)), (1.65, V(WINX, BRY + 4.3, 1.28))]
        tt = (t - ttip) / max(0.5, twin - ttip + 0.3) * 1.65
        for (a0, p0), (a1, p1) in zip(path, path[1:]):
            if tt <= a1:
                u = clamp((tt - a0) / (a1 - a0)); p = p0.lerp(p1, u)
                arc = 0.35 * math.sin(math.pi * u) if a0 in (0.0, 1.0) else 0.0
                face = math.degrees(math.atan2(p1.x - p0.x, p1.y - p0.y)) if (p1 - p0).length > 0.01 else 0
                hairline(t, V(p.x, p.y), face, s=1.05, walk=30, z=p.z + arc)
                break
        else:
            HL.location = (0, -3000, -500)
    if t < tpeel - 0.3:
        u = ease(clamp((t - L("01_night")) / 2.0))
        cam(V(BRX + lerp(2.6, 0.6, u), BRY - lerp(3.0, 1.0, u), lerp(2.3, 1.5, u)), V(BRX - 1.3, BRY + 2.2, 0.75), 24)
    elif t < ttip:
        cam(hd + V(0.9, -1.1, 0.7), hd + V(0, 0, 0.05), 28)
    else:
        cam(V(BRX + 0.2, BRY - 2.2, 1.6), V(BRX - 0.2, BRY + 2.6, 0.9), 22)


def s02_hitch(t):
    reset(t); sky("night")
    tpick, tnob = W("02_hitch", "pick"), W("02_hitch", "nobody")
    hp = V(HX + 4.6, HY + 20.0)                                      # roadside, right shoulder
    stop_y = hp.y - 1.5                                               # truck front stops next to it
    if t < tpick + 0.35:                                             # thumb out
        hairline(t, hp, 270, s=1.6)
        hl_arm("L", up=160, out=-20)
    # the semi rolls in from behind, stops, hairline hops onto the hood, truck pulls away
    t_arr = tpick - 1.6
    if t < t_arr:
        y = stop_y - 60
    elif t < tpick:
        u = (t - t_arr) / 1.6; y = stop_y - 60 * (1 - u) ** 2
    elif t < tnob:
        y = stop_y
    else:
        y = stop_y + 7.0 * (t - tnob) ** 2
    SEMI.root.location = (HX + 2.0, y, 0); SEMI.root.rotation_euler = (0, 0, 0)
    WD.settle()
    hood = SEMI.root.matrix_world @ Vector((0, 2.9, 1.8))
    if tpick + 0.35 <= t:
        u = clamp((t - tpick - 0.35) / 0.4)
        p = hp.lerp(V(hood.x, hood.y), u); z = lerp(0, hood.z, u) + 0.8 * math.sin(math.pi * u)
        hairline(t, p, 270 if u < 1 else 0, s=1.6, z=z)
        if u >= 1 and t > tnob:
            hl_arm("L", up=150, out=-20); hl_arm("R", up=150, out=20)
    if t < tpick - 1.8:
        cam(V(hp.x + 2.6, hp.y + 2.2, 0.55), V(hp.x, hp.y, 0.45), 24)                # close on the thumb
    elif t < tnob:
        cam(V(HX + 8.5, HY + 25.0, 1.6), V(HX + 3.0, HY + 18.5, 1.3), 20)
    else:
        cam(V(HX + 8.0, hood.y + 5.0, 2.4), V(hood.x, hood.y, 1.8), 20)


def s03_utah(t):
    reset(t); sky("utah")
    tref, twh = W("03_utah", "ref"), W("03_utah", "whistle")
    p = V(UX, UY + 3.0)
    if t < tref - 0.2:                                               # walks in under the arch
        u = clamp((t - L("03_utah")) / 1.6)
        hairline(t, V(UX - 3 + 3 * u, UY + 3.0), 90 if u < 1 else 0, s=2.2, walk=24 if u < 1 else 0)
    else:
        hairline(t, p, 0, s=2.2, shirt=True)
        hl_arm("L", up=20, out=-60); hl_arm("R", up=20, out=60)       # hands on hips pride
        if t > twh - 0.15:
            hl_arm("R", up=150, out=-30)                              # whistle to the mouth
            WHISTLE.location = (0.0, 0.1, 0.06)
        else:
            WHISTLE.location = (0.03, 0.05, -0.02)
    u = ease(clamp((t - L("03_utah")) / 5.0))
    cam(V(UX + lerp(1.6, 0.8, u), UY + 3.0 - lerp(2.6, 1.5, u), 0.4), V(UX, UY + 3.0, lerp(0.9, 0.5, u)), 22)


def s04_game(t):
    reset(t); sky("arena")
    tcatch, ttrav = W("04_game", "catches"), W("04_game", "traveling")
    lp = V(0, 4.0)
    beats = [ttrav, W("04_game", "every"), W("04_game", "single"), W("04_game", "fucking"), W("04_game", "play")]
    stand_court(MATE, V(-4.0, 0.5), 45, "determined", armL=(70, 10), armR=(70, -10), elL=30, elR=30)
    stand_court(OPPS[0], V(1.4, 5.8), 180, "stare", crouch=0.15, armL=(40, 30), armR=(40, -30))
    if t < tcatch:                                                   # pass in flight
        u = clamp((t - tcatch + 0.7) / 0.7)
        BALL.location = WD.ball_arc(V(-3.8, 0.8, 1.4), V(lp.x - 0.3, lp.y + 0.2, 1.25), u, 0.6) if u > 0 else V(-3.8, 0.8, 1.4)
        LEBRON.set_face("determined"); LEBRON.pose(lp.x, lp.y, 225, armL=(70, 10), armR=(70, -10), elL=30, elR=30)
    else:
        mad = t > ttrav
        LEBRON.set_face("shocked" if mad else "smug")
        LEBRON.pose(lp.x, lp.y, 200 if mad else 225, armL=(60, 30), armR=(60, -30) if not mad else (40, -60), elL=60, elR=60, lean=-5 if mad else 0)
        hold(BALL, LEBRON, "L", off=(0, 0.05, -0.1))
    hp = V(lp.x + 0.9, lp.y - 0.9)
    hairline(t, hp, 210, s=1.6, shirt=True)
    hit = any(0 <= t - b < 0.45 for b in beats)
    if hit:                                                          # whistle + rolling travel signal
        ph = (t - max(b for b in beats if b <= t)) * 25
        hl_arm("L", up=90 + 30 * math.sin(ph), out=-20); hl_arm("R", up=90 - 30 * math.sin(ph), out=20)
        WHISTLE.location = (0.0, 0.1, 0.06)
    else:
        hl_arm("L", up=20, out=-60); hl_arm("R", up=20, out=60)
        WHISTLE.location = (0.03, 0.05, -0.02)
    if t < ttrav - 0.1:
        cam(V(lp.x - 2.8, lp.y - 3.6, 1.7), V(lp.x, lp.y, 1.3), 24)
    else:
        k = sum(1 for b in beats if b <= t) % 2
        if k == 1:
            cam(V(hp.x + 0.2, hp.y - 3.4, 0.7), V(hp.x - 0.45, hp.y + 0.4, 1.0), 22, amp=0.02 if hit else 0.0, t=t)
        else:
            cam(V(lp.x - 1.6, lp.y - 3.0, 1.5), V(lp.x + 0.3, lp.y - 0.4, 1.0), 22, amp=0.02 if hit else 0.0, t=t)


def s05_chase(t):
    reset(t); sky("arena")
    t0, tcome = L("05_chase") - 0.12, W("05_chase", "come")
    tc = W("05_chase", "chases")
    u = max(0.0, t - tc)
    hx = -5.0 + u * 2.6
    hp = V(hx, 0.0)
    lx = hx - 2.0 + 0.25 * math.sin(u * 2)
    if t < tc:
        LEBRON.set_face("shocked"); LEBRON.pose(-7.0, 0.0, 90, armL=(10, 10), armR=(10, 10))
        hold(BOTTLE, LEBRON, "R", off=(0, 0, -0.08))
        hairline(t, V(-5.0, 0.0), 270, s=1.6, shirt=True)
        hl_arm("L", up=150, out=-30)                                  # waves bye
        cam(V(-6.0, -5.0, 1.5), V(-6.0, 0, 1.0), 22)
        return
    walk(LEBRON, V(lx, 0.0), 90, t, "shocked", run=True)
    hold(BOTTLE, LEBRON, "R", off=(0, 0, -0.08))
    hairline(t, hp, 90, s=2.0, shirt=True, walk=30)
    if t > tcome - 0.2:
        LEBRON.set_face("sad")
    cam(V(lx + 1.0, -4.4, 1.0), V(lx + 1.0, 0, 0.95), 20)


def s06_goose(t):
    reset(t); sky("arena")
    tstep, tlb, thl, tsides = W("06_goose", "steps"), W("06_goose", "lebron"), W("06_goose", "hairline", 0), W("06_goose", "sides")
    gp = V(0, 0)
    lp, hp = V(-1.4, 0.3), V(0.85, 0.1)
    LEBRON.set_face("sad")
    LEBRON.pose(lp.x, lp.y, 150, knL=90, knR=90, legL=10, legR=10, crouch=0.62, lean=10, armL=(80, 5), armR=(80, -5), elL=95, elR=95)
    floor_snap(LEBRON)
    hairline(t, hp, 270, s=1.6, shirt=True)
    if t < tstep + 0.4:
        u = clamp((t - L("06_goose")) / 1.2)
        g = V(0, -3.5).lerp(gp, ease(u))
        waddle(GOOSE, t, g.x, g.y, 0 if u < 1 else 180, speed=1.0 if u < 1 else 0, s=1.5)
    else:
        face = 180
        if tlb - 0.1 < t < thl - 0.2:
            face = 250                                                # looks at LeBron (-x)
        elif thl - 0.2 <= t < tsides - 0.2:
            face = 110                                                # looks at the hairline (+x)
        elif t >= tsides - 0.2:
            face = 140
        waddle(GOOSE, t, gp.x, gp.y, face, speed=0.0, s=1.5, honk=t > tsides and t < tsides + 0.6)
    if t > tsides:                                                    # the hairline does a little victory hop
        hairline(t, hp, 270, s=1.6, shirt=True, hop=0.06)
        hl_arm("L", up=150, out=-30); hl_arm("R", up=150, out=30)
    cam(V(0.0, -3.6, 1.1), V(-0.2, 0.2, 0.8), 24)


def s07_end(t):
    reset(t); sky("arena")
    ttech, tej = W("07_end", "technical"), W("07_end", "ejected")
    gp = V(0.3, 0.0)
    waddle(GOOSE, t, gp.x, gp.y, 40, speed=0.0, s=1.5, honk=0 <= t - ttech < 0.6)
    WD.settle()
    cap = GOOSE.matrix_world @ Vector((0, 0.43, 1.32))
    hairline(t, V(cap.x, cap.y), 40, s=1.3, shirt=True, z=cap.z - 0.06)
    hl_arm("R", up=150 + 25 * math.sin(t * 9), out=20)                # waving bye
    u = clamp((t - tej + 0.2) / 3.0)
    lp = V(-1.6, 0.0).lerp(V(-1.6, -9.0), u)
    if t < tej - 0.2:
        LEBRON.set_face("shocked"); LEBRON.pose(-1.6, 0.0, 90, armL=(40, 40), armR=(40, -40), elL=70, elR=70)
    else:
        walk(LEBRON, lp, 180, t, "sad", speed=6.0, amp=16)
    cam(V(2.6, 2.6, 1.5), V(-0.6, -1.0, 1.4), 22)


SHOTS_ = [("s00_hook", None, s00_hook), ("s01_night", "01_night", s01_night), ("s02_hitch", "02_hitch", s02_hitch),
          ("s03_utah", "03_utah", s03_utah), ("s04_game", "04_game", s04_game), ("s05_chase", "05_chase", s05_chase),
          ("s06_goose", "06_goose", s06_goose), ("s07_end", "07_end", s07_end)]
_st = [0.0 if l is None else L(l) - 0.12 for n, l, f in SHOTS_]
SHOTS = [(n, _st[i], _st[i + 1] if i + 1 < len(_st) else DUR, f, False) for i, (n, l, f) in enumerate(SHOTS_)]
if __name__ == "__main__":
    run(SHOTS, DUR)
