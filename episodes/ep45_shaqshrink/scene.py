"""Ep45: What if Shaq shrank an inch every time he missed a free throw?  Arena set, Lakers-ish purple/gold, no logos.
python3 scene.py chunk|multi|times|plan ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
PUR, GLD = (0.33, 0.12, 0.5), (0.98, 0.75, 0.1)
WORLD_CFG = dict(set="arena", fans=[PUR, GLD, (0.95, 0.95, 0.95), PUR, (0.2, 0.2, 0.22)])
from goof import *
import street as STR
import world as WD
from mathutils import Matrix, Euler, Vector
from blocky import blockify
from goose import goose_template, hero_goose, waddle
from street import sign_text
import random as _rnd
TAU = 2 * math.pi

TM = json.load(open(os.path.join(HERE, "timing.json"))) if os.path.exists(os.path.join(HERE, "timing.json")) else [dict(end=40.0)]
DUR = TM[-1]["end"] + 0.8
goofify_world(bright=True)
WD.CAM.data.clip_end = 3000
_R = _rnd.Random(45)
WHT_, BLK, RED_ = (0.97, 0.97, 0.97), (0.07, 0.07, 0.08), (0.78, 0.08, 0.1)
GRN = (0.09, 0.3, 0.2)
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




# ================================================================ how tall is Shaq right now (inches); compose.py mirrors this
def bricks():
    return [W("01_first", "brick", k) for k in range(3)]


def height_in(t):
    h = 85.0
    b = bricks()
    for k, tb in enumerate(b):
        if t > tb + 0.35:
            h = 84 - k
    if t > L("02_season") - 0.12:
        h = 72
    if t > L("03_hack"):                                        # hack-a-shaq: melting the whole line
        u = clamp((t - L("03_hack")) / max(1.0, L("04_kid") - L("03_hack")))
        h = 72 - 21 * u
    if t > L("04_kid") - 0.12:
        h = 50
    if t > L("05_shoe") - 0.12:
        h = 6
    if t > L("06_finals") - 0.12:
        h = 3
    if t > W("07_goose", "swish") + 0.15:
        h = 4
    if t > W("07_goose", "count") - 0.05:
        h = 3
    return h


def shrink_pop(t):
    """a squash-and-settle right after every height change"""
    evs = [tb + 0.35 for tb in bricks()] + [W("07_goose", "swish") + 0.15, W("07_goose", "count") - 0.05]
    for e in evs:
        a = t - e
        if 0 <= a < 0.35:
            return 1.0 + 0.18 * math.sin(a / 0.35 * math.pi * 2) * (1 - a / 0.35)
    return 1.0


# ================================================================ cast
FACES = ("determined", "shocked", "hyped", "smug", "sad", "scared", "stern", "flop", "bored", "stare")
SKINS = [(0.36, 0.23, 0.15), (0.93, 0.77, 0.64), (0.6, 0.42, 0.3), (0.45, 0.3, 0.2), (0.9, 0.73, 0.6), (0.75, 0.55, 0.4)]


def BG(name, h, kit, look, faces=FACES):
    g = Goof(name, h, kit, look, faces=faces)
    blockify(g, kit, look)
    return g


SHAQ_H = 2.16
LAK = dict(jersey=GLD, trim=PUR, shorts=GLD, socks=WHT_, shoes=BLK)
SHAQ = BG("shaq", SHAQ_H, dict(LAK, number=34), dict(skin=(0.36, 0.24, 0.16), build=1.6, hair_style="bald",
                                                     beard=(0.05, 0.04, 0.03), beard_style="goatee"))
KOBE = BG("kobe", 1.98, dict(LAK, number=8), dict(skin=(0.45, 0.3, 0.2), build=1.1, hair=(0.05, 0.04, 0.03), hair_style="buzz"))
OPP = [BG(f"opp{k}", 2.0, dict(jersey=RED_, trim=WHT_, shorts=RED_, socks=WHT_, shoes=BLK, number=n), dict(skin=SKINS[k + 1], build=1.3))
       for k, n in enumerate((3, 21, 50))]
SEC = BG("security", 1.85, dict(jersey=(0.1, 0.1, 0.12), trim=(0.95, 0.8, 0.2), pants=(0.1, 0.1, 0.12), shoes=BLK, sleeves=True),
         dict(skin=SKINS[1], build=1.5, hair=(0.3, 0.2, 0.1), hair_style="buzz", glasses=True))
KIDS = [BG(f"kid{k}", 1.15, dict(jersey=c, trim=c, shorts=(0.25, 0.3, 0.5), socks=WHT_, shoes=WHT_), dict(skin=SKINS[(k * 2) % 6], build=0.9,
           hair=(0.2, 0.12, 0.05), hair_style=("short", "ponytail", "afro")[k]), ("hyped", "stare", "smug", "shocked"))
        for k, c in enumerate(((0.95, 0.4, 0.4), (0.4, 0.7, 0.95), (0.5, 0.85, 0.45)))]
PEOPLE = [SHAQ, KOBE, SEC] + OPP + KIDS
WD.settle()


def jersey_numbers(g, txt, col):
    """the blocky torso covers the kit's own numbers: put real ones on its front and back"""
    g.pose(0, 0, 0); WD.settle()
    Ti = g.torso.matrix_world.inverted()
    pts = [Ti @ (o.matrix_world @ Vector(c)) for o in g.torso.children if o.type == "MESH" for c in o.bound_box]
    xs, ys, zs = [q.x for q in pts], [q.y for q in pts], [q.z for q in pts]
    zc = min(zs) + (max(zs) - min(zs)) * 0.55; size = (max(xs) - min(xs)) * 0.42
    for y_, rz in ((max(ys) + 0.004, math.pi), (min(ys) - 0.004, 0.0)):
        f = sign_text(txt, size, col, (0, 0, 0)); f.parent = g.torso; f.matrix_parent_inverse = Matrix.Identity(4)
        f.location = (0, y_, zc); f.rotation_euler = (math.pi / 2, 0, rz)


jersey_numbers(SHAQ, "34", PUR)
jersey_numbers(KOBE, "8", PUR)
TPL = goose_template(); REFT = goose_template("refgoose_tpl", ref=True)
REF = hero_goose(REFT, "ref_goose")
_bk = M("refstripe", (0.04, 0.04, 0.05))
for k in range(9):                                                 # black bands across the white body = ref stripes
    y_ = -0.36 + k * 0.09
    f = max(0.0, 1 - (y_ / 0.44) ** 2) ** 0.5
    if f <= 0.05:
        continue
    d = cyl(1.0, 0.045, (0, y_, 0.58), _bk, REF, 16); d.rotation_euler = (math.pi / 2, 0, 0); d.scale = (0.262 * f + 0.006, 0.242 * f + 0.006, 1.0)
WHISTLE = empty("whistle"); WHISTLE.parent = REF
_wm = M("whistlem", (0.82, 0.83, 0.86))
cyl(0.032, 0.13, (0, 0.0, 0.0), _wm, WHISTLE, 10).rotation_euler = (math.pi / 2, 0, 0)
sphere(0.045, (0, -0.02, -0.03), _wm, WHISTLE)
cube((0.01, 0.01, 0.2), (0, -0.06, -0.12), M("lanyard", (0.9, 0.1, 0.1)), WHISTLE)
WHISTLE.location = (0, 0.66, 1.1)
TOOT = [cube((0.06, 0.015, 0.015), (0, -3000, -500), M("toot", (0.98, 0.98, 1.0))) for _ in range(3)]
for _o in (TPL, REFT):
    _o.location = (0, -3000, -500)
FLAG = cube((0.18, 0.18, 0.04), (0, -3000, -500), M("flag", (1.0, 0.85, 0.05)))

# ================================================================ props and little sets
BALL = WD.ball
TINYBALL = sphere(0.012, (0, -3000, -500), M("tinyball", (0.95, 0.45, 0.1)))
LADDER = empty("ladder")
_lm = M("ladderal", (0.75, 0.77, 0.8))
for sx in (-1, 1):
    for sy in (-1, 1):
        o = cube((0.06, 0.06, 2.0), (sx * 0.3, sy * 0.35 * 0.5, 1.0), _lm, LADDER); o.rotation_euler = (sy * math.radians(10), 0, 0)
for k in range(5):
    cube((0.66, 0.2, 0.04), (0, -0.18 + 0.0, 0.35 + k * 0.38), _lm, LADDER)
cube((0.66, 0.4, 0.06), (0, 0, 2.0), _lm, LADDER)
LADDER.location = (0, -3000, -500)
TREE = empty("xmastree")
for k in range(4):
    cyl(1.0 - k * 0.22, 0.6, (0, 0, 0.6 + k * 0.5), M("tree", (0.1, 0.45, 0.2)), TREE, 10)
cyl(0.12, 0.4, (0, 0, 0.2), M("trunk", (0.4, 0.25, 0.12)), TREE, 8)
sphere(0.14, (0, 0, 2.6), STR.glow("treestar", (1.0, 0.9, 0.3), 4.0), TREE)
for k in range(10):
    a = k * 2.4; z = 0.7 + (k % 4) * 0.45; r = 0.95 - (k % 4) * 0.2
    sphere(0.07, (r * math.cos(a), r * math.sin(a), z), M("orn", ((0.9, 0.1, 0.1), (0.95, 0.8, 0.2), (0.2, 0.4, 0.9))[k % 3]), TREE)
TREE.location = (0, -3000, -500)
# the shoe: size 22, three bedrooms
SHOE = empty("shoe")
_sw = M("shoewhite", (0.96, 0.96, 0.96)); _sb = M("shoeblack", (0.08, 0.08, 0.09)); _sg = M("shoegold", GLD)
cube((0.16, 0.42, 0.05), (0, 0, 0.025), _sb, SHOE)
cube((0.15, 0.4, 0.09), (0, 0.0, 0.09), _sw, SHOE)
cube((0.14, 0.2, 0.09), (0, -0.09, 0.17), _sw, SHOE)
cube((0.15, 0.08, 0.13), (0, -0.19, 0.17), _sg, SHOE)
for k in range(3):
    cube((0.004, 0.03, 0.025), (0.077, 0.08 + k * 0.06 - 0.1, 0.1), STR.glow("shoewin", (1.0, 0.85, 0.45), 3.0), SHOE)
cube((0.004, 0.035, 0.05), (0.077, 0.15, 0.08), M("shoedoor", (0.45, 0.28, 0.15)), SHOE)
cube((0.03, 0.02, 0.003), (0.08, 0.15, 0.004), M("doormat", (0.6, 0.2, 0.2)), SHOE)
SHOE.location = (0, -3000, -500)
# the pocket on Kobe's shorts
POCKET = empty("pocket")
_pm = M("pocketm", (0.88, 0.66, 0.08)); _ps = M("pocketstitch", PUR)
cube((0.012, 0.15, 0.11), (0.035, 0, 0), _pm, POCKET)                  # outer panel (local +x = away from the leg)
for _sy in (-1, 1):
    cube((0.035, 0.012, 0.11), (0.018, _sy * 0.075, 0), _pm, POCKET)
cube((0.035, 0.15, 0.012), (0.018, 0, -0.055), _pm, POCKET)
cube((0.014, 0.152, 0.008), (0.042, 0, 0.052), _ps, POCKET)            # stitched hem
POCKET_LOCAL = None
# concourse (x=300): ID check and the kids table
CX, CY = 300.0, 0.0
CB_ = STR.Batch("concourse")
CB_.box((40, 40, 0.2), (CX, CY, -0.1), M("cfloor", (0.55, 0.55, 0.58)))
CB_.box((20, 0.3, 4.5), (CX, CY + 4.0, 2.25), M("cwall", PUR))
CB_.box((6, 0.1, 1.0), (CX + 4, CY + 3.84, 3.2), M("cband", GLD))
CB_.box((1.6, 0.9, 0.06), (CX + 3.0, CY + 1.0, 0.6), M("kidtable", (0.95, 0.75, 0.2)))
CB_.box((0.08, 0.08, 0.6), (CX + 2.3, CY + 0.6, 0.3), M("kidtable", (0.95, 0.75, 0.2)))
CB_.box((0.08, 0.08, 0.6), (CX + 3.7, CY + 1.4, 0.3), M("kidtable", (0.95, 0.75, 0.2)))
CB_.box((0.08, 0.08, 0.6), (CX + 2.3, CY + 1.4, 0.3), M("kidtable", (0.95, 0.75, 0.2)))
CB_.box((0.08, 0.08, 0.6), (CX + 3.7, CY + 0.6, 0.3), M("kidtable", (0.95, 0.75, 0.2)))
CB_.box((1.2, 0.5, 1.1), (CX - 2.5, CY + 2.0, 0.55), M("gate", (0.3, 0.3, 0.33)))
CONC = CB_.done()
_ks = sign_text("KIDS TABLE", 0.22, (0.15, 0.1, 0.2), (CX + 3.0, CY + 1.47, 1.1))
IDCARD = cube((0.09, 0.005, 0.06), (0, -3000, -500), M("idcard", (0.85, 0.92, 1.0)))
CUP = cyl(0.04, 0.12, (CX + 3.2, CY + 0.9, 0.69), M("sippy", (0.3, 0.75, 0.95)), None, 10)
# drive thru (x=400)
DX_, DY_ = 400.0, 0.0
DB2 = STR.Batch("drivethru")
DB2.box((40, 40, 0.2), (DX_, DY_, -0.1), M("lot", (0.2, 0.2, 0.22)))
DB2.box((6, 4, 3.4), (DX_ + 3.5, DY_ + 2.0, 1.7), M("dtbuild", (0.95, 0.85, 0.6)))
DB2.box((6.2, 4.2, 0.5), (DX_ + 3.5, DY_ + 2.0, 3.6), M("dtroof", RED_))
DB2.box((0.12, 1.4, 1.0), (DX_ + 0.44, DY_ + 1.6, 1.4), M("dtwindow", (0.35, 0.55, 0.7)))
DT = DB2.done()
DTCAR = STR.Car("dtcar", "sedan", color=(0.2, 0.25, 0.6), roof=False)
for _o in DTCAR.root.children_recursive:                           # no glass at all: you see straight in
    if _o.type == "MESH" and _o.data.materials and "carglass" in _o.data.materials[0].name:
        _o.hide_render = True
DTCAR.root.location = (0, -3000, -500)
STABLE = empty("scorerstable")
cube((0.9, 3.0, 0.74), (0, 0, 0.37), M("stable", (0.12, 0.12, 0.14)), STABLE)
cube((0.92, 3.02, 0.03), (0, 0, 0.755), M("stabletop", GLD), STABLE)
STABLE.location = (0, -3000, -500)
PROPS = [FLAG, *TOOT, TINYBALL, LADDER, TREE, SHOE, POCKET, IDCARD, STABLE, POW, *SMOKE, *STARS]
BASESC = {o.name: tuple(o.scale) for o in PROPS}

FT = V(0.0, 7.85)                                                 # the free throw line, facing the hoop (+y)
RIM_ = WD.RIM.copy() if hasattr(WD, "RIM") else V(0, 12.37, 3.05)


def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    park(*PROPS, REF, DTCAR.root)
    BALL.location = (0, -3000, -500); BALL.scale = (1, 1, 1); BALL.hide_render = False
    for _c in BALL.children_recursive:
        _c.hide_render = False
    for o in PROPS:
        o.scale = BASESC[o.name]; o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0)


def size_shaq(t, extra=1.0):
    k = height_in(t) / 85.0 * shrink_pop(t) * extra
    SHAQ.root.scale = (k, k, k)
    return k


def mesh_z(g):
    WD.settle()
    zs = [(o.matrix_world @ Vector(c)).z for o in g.root.children_recursive if o.type == "MESH" and not o.hide_render for c in o.bound_box]
    return min(zs), max(zs)


def put_on(g, z):
    """stand a (possibly tiny) character exactly on a surface at height z"""
    WD.settle()
    lo = min((o.matrix_world @ Vector(c)).z for o in g.root.children_recursive if o.type == "MESH" and not o.hide_render for c in o.bound_box)
    g.root.location.z += z - lo
    WD.settle()


def head_pos(g):
    WD.settle(); return head_of(g)


def fwd(face):
    return V(math.sin(math.radians(face)), math.cos(math.radians(face)), 0)


def palm(g, side="R"):
    WD.settle(); return g.limbs[side]["hand"].matrix_world.translation.copy()


def shoot(g, p, face, t, t_rel, ball, brick=True, ex="determined", scale=1.0, ball_obj=None):
    """Shaq's free throw: ball up on the right hand by his ear, left hand guiding, pushed off the right hand at 0"""
    bo = ball_obj or BALL
    r_ = 0.12 * scale
    if t_rel < 0:
        g.set_face(ex)
        dip = clamp(1 + t_rel)                                    # knees bend into the shot
        g.pose(p.x, p.y, face, armR=(150, 12), elR=105, armL=(115, -28), elL=75, knL=10 + 22 * dip, knR=10 + 22 * dip)
        if ball:
            WD.settle(); bo.location = palm(g, "R") + V(0, 0, r_ * 1.05)
        return
    g.set_face(ex if t_rel < 0.8 else ("shocked" if brick else "hyped"))
    u = clamp(t_rel / 0.18)                                        # the push: right arm snaps straight, left falls away
    g.pose(p.x, p.y, face, armR=(lerp(150, 172, u), lerp(12, 4, u)), elR=lerp(105, 6, u), armL=(lerp(115, 70, u), -28), elL=lerp(75, 30, u))
    if not ball:
        return
    WD.settle()
    rim = RIM_
    if t_rel < 0.12:
        bo.location = palm(g, "R") + V(0, 0, r_ * 1.05); return
    start = palm(g, "R") + V(0, 0, r_ * 1.05)
    tt = t_rel - 0.12
    if tt < 0.9:
        bo.location = WD.ball_arc(start, rim + V(0, -0.05, 0.15 if brick else 0.0), tt / 0.9, 1.6 * max(0.4, scale) + 0.3)
    elif brick:
        a = tt - 0.9
        bo.location = rim + V(1.6 * a, -2.2 * a, 0.15 + 2.5 * a - 4.9 * a * a)
        if bo.location.z < 0.12:
            bo.location.z = 0.12 + abs(math.sin(a * 9)) * 0.3
    else:
        a = tt - 0.9
        bo.location = rim + V(0, 0, -min(3.0, 3.5 * a + 4.9 * a * a))
    bo.rotation_euler = (-t_rel * 14, 0, 0)                        # backspin


def rim_cam(t):
    cam(V(1.9, RIM_.y - 3.4, 3.3), RIM_ + V(0, -0.3, -0.2), 26, amp=0.03, t=t)


def ft_cam(t, k=1.0, dist=3.2, side=1.4, lens=26):
    """from under the hoop, looking back at Shaq's face at the line"""
    hd = V(FT.x, FT.y, SHAQ_H * 0.75 * k)
    cam(hd + V(side * max(0.3, k), dist * max(0.15, k), 0.15 * k), hd, lens)


# ================================================================ shots
def s00_hook(t):
    reset(t)
    k = size_shaq(t)
    tb = W("00_hook", "brick")
    shoot(SHAQ, FT, 0, t, t - (tb - 0.9), True, True, "determined")
    rel = t - (tb - 0.9)
    if 0.72 < rel < 1.6:
        rim_cam(t)
    elif t < W("00_hook", "every", 1) - 0.1:
        u = ease(t / 3.0)
        cam(V(lerp(5.0, 3.6, u), FT.y - lerp(6.5, 4.0, u), 1.6), V(0, FT.y + 1.5, 1.8), 22)
    else:
        ft_cam(t, k, 3.4, 1.6, 24)


def s01_first(t):
    reset(t)
    k = size_shaq(t)
    b = bricks()
    nxt = [x for x in b if x > t - 1.6]
    tb = nxt[0] if nxt else b[-1]
    shoot(SHAQ, FT, 0, t, t - (tb - 0.9), True, True, "determined" if t < b[0] + 0.3 else "sad")
    if t > b[0] + 0.35:
        puffs(t, max(x + 0.35 for x in b if x + 0.35 <= t), V(FT.x, FT.y, 0.2), 8, 0.5, 0.6, 0.5)
    rel = t - (tb - 0.9)
    if 0.72 < rel < 1.5:
        rim_cam(t)
    elif t < W("01_first", "steps") - 0.1:
        cam(V(4.5, FT.y - 3.5, 1.7), V(0, FT.y, 1.4), 24)
    else:
        ft_cam(t, 1.0, 3.2, 1.3, 24)


def s02_season(t):
    reset(t)
    tdunk, tlad = W("02_season", "dunking"), W("02_season", "stepladder")
    k = size_shaq(t)
    TREE.location = V(-5.5, 11.0, 0)
    lp = V(0, RIM_.y - 0.55)
    LADDER.location = lp; LADDER.scale = (1.0, 1.0, 0.95)
    top = 2.0 * 0.95 + 0.03
    if t < tdunk - 0.2:                                            # six feet even. ho ho ho
        stand(SHAQ, V(-3.6, 10.2), 120, "smug", armL=(15, 10), armR=(15, 10))
        cam(V(-1.5, 6.0, 1.4), V(-4.2, 10.8, 1.2), 24)
    else:                                                          # still dunking: off a stepladder
        a = (t - tdunk) % 1.6
        up = a > 0.5
        SHAQ.set_face("hyped" if up else "determined")
        if not up:                                                 # ball cradled at the chest
            SHAQ.pose(lp.x, lp.y, 0, armL=(70, -20), armR=(70, -20), elL=90, elR=90, twL=40, twR=40)
        else:                                                      # both hands on it, up and through
            w_ = clamp((a - 0.5) / 0.3)
            SHAQ.pose(lp.x, lp.y, 0, armL=(lerp(70, 170, w_), lerp(-20, -10, w_)), armR=(lerp(70, 170, w_), lerp(-20, -10, w_)),
                      elL=lerp(90, 25, w_), elR=lerp(90, 25, w_), twL=40, twR=40)
        WD.settle(); SHAQ._z = 1.0; SHAQ.root.location.z = top + (0.25 * math.sin(clamp((a - 0.5) / 0.4) * math.pi) if up else 0)
        WD.settle()
        mid = (palm(SHAQ, "L") + palm(SHAQ, "R")) / 2
        BALL.location = mid + fwd(0) * 0.1 * k
        if a > 0.95:                                               # hands let go above the rim, ball through the net
            BALL.location = RIM_ + V(0, 0, -min(2.5, (a - 0.95) * 5))
        cam(V(3.6, RIM_.y - 1.6, 2.5), V(0, RIM_.y - 0.4, 2.7), 22)


def s03_hack(t):
    reset(t)
    tbus, tdrive = W("03_hack", "bus"), W("03_hack", "they", 1) + 0.1   # drive-thru starts on the second "They foul him"
    k = size_shaq(t)
    if t < tbus - 0.9:                                             # hack-a-shaq: chops, slaps, a bear hug
        p = V(0, 3.0)
        hits = [L("03_hack") + 0.25 + j * 0.33 for j in range(40)]
        last = max([h for h in hits if h <= t] or [hits[0]])
        jolt = math.exp(-(t - last) * 9) if t >= hits[0] else 0
        SHAQ.set_face("shocked" if int((t - L("03_hack")) * 3) % 2 else "scared")
        SHAQ.pose(p.x, p.y, 0, armL=(60, 30), armR=(60, -30), elL=50, elR=50, lean=-8 - 14 * jolt, knL=25, knR=25)
        WD.settle()
        hd = head_pos(SHAQ)
        # 0: punches at his head from the front-left, 1: karate-chops his arm from the right, 2: bear hug from behind
        ph = (t * 3.0) % 1
        g = OPP[0]; q = p + V(-0.75, 0.55)
        g.set_face("smug"); g.pose(q.x, q.y, 130, armR=(90 if ph < 0.5 else 60, 0), elR=5 if ph < 0.5 else 100,
                                   armL=(90 if ph >= 0.5 else 60, 0), elL=5 if ph >= 0.5 else 100, lean=10)
        g = OPP[1]; q = p + V(0.8, 0.3); ch = (t * 2.6) % 1
        g.set_face("stern"); g.pose(q.x, q.y, -110, armR=(lerp(170, 70, clamp(ch * 3)), 0), elR=10, armL=(30, 10), lean=12 * clamp(ch * 3))
        g = OPP[2]; q = p + V(0.05, -0.55)
        g.set_face("smug"); g.pose(q.x, q.y, 0, armL=(85, 25), armR=(85, -25), elL=70, elR=70, twL=30, twR=30, lean=15)
        for j, h in enumerate(hits[:12]):
            impact(t, h, hd + V((-0.3, 0.35, 0.0)[j % 3], 0.1, (0.0, -0.45, -0.8)[j % 3]), 0.7, 0.18)
        if t > hits[6]:
            ko_stars(t, hd)
        cam(p + V(1.6, 4.2, 2.1), p + V(0, 0, 1.0), 22, amp=0.05 if jolt > 0.3 else 0.0, t=t)
    elif t < tdrive - 0.2:                                         # they foul him walking to the bus
        p = V(-4.5 + (t - tbus) * 1.2, -11.0)
        walk(SHAQ, p, 90, t, "sad", speed=4)
        walk(OPP[0], p + V(-0.55, 0.4), 90, t, "smug", speed=4)
        OPP[0].limbs["R"]["sh"].rotation_euler = (math.radians(80), 0, math.radians(-30))
        cam(p + V(0.6, -3.6, 1.3), p + V(0, 0.2, 0.8), 24)
    else:                                                          # at the drive thru
        cp = V(DX_ - 0.9, DY_ + 1.6)
        DTCAR.root.location = cp; DTCAR.root.rotation_euler = (0, 0, 0)
        WD.settle()
        sit_at(SHAQ, DTCAR.world_seat() + V(0, 0, 0.18), 0, "shocked", armL=(70, 10), armR=(70, 10))
        wl = max(DTCAR.wheels, key=lambda o: (o.matrix_world.translation.y, -o.matrix_world.translation.x))   # front, driver side
        wp = wl.matrix_world.translation
        kp = V(wp.x - 0.75, wp.y + 0.1)
        kk = (t * 2.2) % 1
        OPP[1].set_face("smug")
        OPP[1].pose(kp.x, kp.y, 90, legR=lerp(-30, 70, clamp(kk * 4)) if kk < 0.4 else -30, knR=10, armL=(40, 20), armR=(40, 20), lean=-6)
        impact(t, math.floor(t * 2.2) / 2.2 + 0.11, V(wp.x - 0.2, wp.y, 0.35), 0.6, 0.15)
        mid = V(cp.x - 0.35, cp.y + 0.6)                           # whole car, the kicker and Shaq in the seat
        cam(V(mid.x - 6.2, mid.y - 1.2, 2.6), V(mid.x, mid.y, 0.7), 20)


def s04_kid(t):
    reset(t)
    tcard, ttab = W("04_kid", "carded"), W("04_kid", "kids")
    k = size_shaq(t)
    if t < tcard - 0.2:                                            # four foot two
        stand(SHAQ, V(CX - 1.0, CY), 180, "sad", armL=(15, 10), armR=(15, 10))
        stand(SEC, V(CX - 2.3, CY + 0.4), 140, "stare")
        cam(V(CX - 0.4, CY - 3.6, 1.2), V(CX - 1.4, CY + 0.2, 0.9), 24)
    elif t < ttab - 0.2:                                           # carded at his own arena
        stand(SHAQ, V(CX - 1.6, CY), 30, "shocked", armR=(70, 0), elR=20)
        stand(SEC, V(CX - 2.3, CY + 0.9), 200, "stern", armR=(80, 0), elR=30)
        WD.settle(); IDCARD.location = palm(SEC, "R") + V(0, -0.04, 0.05)
        cam(V(CX - 0.3, CY - 1.4, 1.5), V(CX - 2.0, CY + 0.6, 1.2), 26)
    else:                                                          # the kids table
        for j, g in enumerate(KIDS):
            sit_at(g, V(CX + 2.45 + j * 0.55, CY + 1.55, 0.35), 180, ("hyped", "stare", "smug")[j], armL=(60, 0), armR=(60, 0))
        sit_at(SHAQ, V(CX + 3.0, CY + 0.35, 0.35), 0, "sad", armL=(55, 0), armR=(55, 0))
        cam(V(CX + 3.4, CY - 2.2, 1.6), V(CX + 3.0, CY + 1.0, 0.8), 26)


def s05_shoe(t):
    reset(t)
    tthree = W("05_shoe", "three")
    k = size_shaq(t)
    sp = V(1.5, -2.0, 0)
    SHOE.location = sp; SHOE.rotation_euler = (0, 0, 0)
    stand(SHAQ, sp + V(0.11, 0.15), 90, "smug" if t < tthree else "hyped", armR=(150, 0) if t > tthree else (10, 10), elR=10)
    if t < tthree - 0.2:
        cam(sp + V(0.75, -0.55, 0.22), sp + V(0.05, 0.02, 0.08), 28)
    else:
        cam(sp + V(0.42, 0.12, 0.08), sp + V(0.1, 0.13, 0.06), 30)


def kobe_pos(t):
    return V(-2.0 + ((t * 2.2) % 18.0) * 0.0, -6.0 + ((t - L("06_finals")) * 3.0) % 16.0)


def s06_finals(t):
    reset(t)
    tpocket, tfifty, tscream = W("06_finals", "pocket"), W("06_finals", "fifty"), W("06_finals", "screaming")
    k = size_shaq(t)
    if t < tpocket - 0.2:                                          # three inches tall at the scorer's table
        STABLE.location = V(6.5, 0.2, 0)
        stand(SHAQ, V(6.5, 0.2), 270, "stern", armL=(15, 10), armR=(80, 10))
        put_on(SHAQ, 0.772)
        cam(V(6.18, 0.08, 0.82), V(6.5, 0.2, 0.808), 30)
    else:                                                          # from inside Kobe's pocket
        if t < tfifty - 0.1:
            kp = V(1.0, -2.0); walk(KOBE, kp, 0, t, "determined", run=False, speed=4)
        else:                                                      # Kobe drops fifty (fadeaway)
            kp = V(1.2, 5.5)
            a = (t - tfifty) % 1.4
            KOBE.set_face("determined")
            KOBE.pose(kp.x, kp.y, 0, armL=(165, -5), armR=(170, 5), elL=10, elR=15, lean=-12)
            WD.settle(); KOBE._z = 1.0; KOBE.root.location.z = 0.45 * math.sin(clamp(a / 0.7) * math.pi)
            WD.settle()
            BALL.location = WD.ball_arc((palm(KOBE, "L") + palm(KOBE, "R")) / 2, RIM_, clamp((a - 0.3) / 0.9), 2.2) if a > 0.3 else (palm(KOBE, "L") + palm(KOBE, "R")) / 2
        WD.settle()
        thigh = KOBE.limbs["R"]["hp"]
        Ti = thigh.matrix_world.inverted()                         # sew it on: outside of the right thigh, at the top of the shorts
        pts = [Ti @ (o.matrix_world @ Vector(c)) for o in thigh.children if o.type == "MESH" and o is not POCKET for c in o.bound_box]
        if True:
            POCKET.parent = thigh; POCKET.matrix_parent_inverse = Matrix.Identity(4)
            POCKET.location = (max(q.x for q in pts), 0, max(q.z for q in pts) - 0.07); POCKET.rotation_euler = (0, 0, 0); POCKET.scale = (0.8, 0.8, 0.8)
        WD.settle()
        PW = POCKET.matrix_world
        out = (PW.to_3x3() @ Vector((1, 0, 0))).normalized()
        pk = PW @ Vector((0.018, 0, -0.05))                         # pocket floor
        face_out = math.degrees(math.atan2(out.x, out.y))
        SHAQ.set_face("hyped" if (t * 6) % 1 < 0.5 else "shocked")
        SHAQ.pose(pk.x, pk.y, face_out, armL=(150 + 15 * math.sin(t * 11), 25), armR=(150 + 25 * math.sin(t * 14 + 1), -25), elL=25, elR=25)
        hem = (PW @ Vector((0.035, 0, 0.055))).z
        put_on(SHAQ, pk.z + 0.004)
        lo, hi = mesh_z(SHAQ)
        SHAQ.root.location.z += max(0.0, hem + 0.6 * (hi - lo) - hi)  # head and waving arms clear the hem
        WD.settle()
        if os.environ.get("DBG"):
            print("DBG", t, tuple(round(v,2) for v in KOBE.root.location), tuple(round(v,2) for v in out), KOBE.root.rotation_euler[:], tuple(round(v, 3) for v in SHAQ.root.location), mesh_z(SHAQ), hem, tuple(round(v,3) for v in pk), SHAQ.root.scale[:])
        pk = PW @ Vector((0.0, 0, 0.0))
        hd = head_pos(SHAQ)
        side = V(out.x, out.y, 0).normalized()
        if t < tscream - 0.1:
            cam(pk + side * 0.7 + fwd(0) * 0.9 + V(0, 0, 0.3), pk + V(0, 0, 0.05), 28)
        else:
            cam(pk + side * 0.22 + fwd(0) * 0.32 + V(0, 0, 0.12), pk + V(0, 0, 0.06), 28)


def s07_goose(t):
    reset(t)
    tsw, tlane, tcount = W("07_goose", "swish"), W("07_goose", "lane"), W("07_goose", "count")
    k = size_shaq(t)
    rel = t - (tsw - 0.9)
    if t < tlane - 0.6:                                            # game seven: three inches at the line
        shoot(SHAQ, FT, 0, t, rel, True, False, "determined", scale=k, ball_obj=TINYBALL)
        if t > tsw + 0.15:
            puffs(t, tsw + 0.15, V(FT.x, FT.y, 0.02), 8, 0.1, 0.6, 0.12)
            SHAQ.set_face("hyped")
        if t < tsw - 0.2 or t > tsw + 0.35:
            cam(V(FT.x + 0.25, FT.y + 0.35, 0.08), V(FT.x, FT.y, 0.07), 26)
        else:
            cam(V(1.2, FT.y - 1.0, 0.6), V(0, RIM_.y - 1.5, 2.0), 20)
    else:                                                          # the goose ref: lane violation
        stand(SHAQ, FT, 180 if t < tcount else 200, "shocked" if t < tcount else "sad", armL=(15, 10), armR=(15, 10))
        gp = V(FT.x + 0.55, FT.y - 0.35)
        blows = [tlane - 0.35, tlane + 0.25, tcount - 0.3]
        blowing = any(0 <= t - b_ < 0.3 for b_ in blows)
        waddle(REF, t, gp.x, gp.y, -60, speed=0.15, s=1.0, honk=blowing)
        WHISTLE.scale = (1.0, 1.0, 1.0) if not blowing else (1.15, 1.0, 1.15)
        WD.settle()
        wp = WHISTLE.matrix_world @ Vector((0, 0.08, 0))
        wd = (WHISTLE.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
        for j, o in enumerate(TOOT):                                # blast lines fanning out of the whistle
            if blowing:
                b0 = max(b_ for b_ in blows if b_ <= t); a_ = (t - b0) / 0.3
                sp_ = Matrix.Rotation(math.radians((-25, 0, 25)[j]), 3, "Z") @ wd
                o.location = wp + sp_ * (0.05 + 0.25 * a_); o.rotation_euler = (0, 0, math.atan2(sp_.y, sp_.x)); o.scale = (0.06 * (1.0 + a_), 0.015, 0.015)
        cam(V(FT.x + 2.4, FT.y - 2.8, 0.9), V(FT.x + 0.3, FT.y - 0.2, 0.55), 24)


SHOTS_ = [("s00_hook", None, s00_hook), ("s01_first", "01_first", s01_first), ("s02_season", "02_season", s02_season),
          ("s03_hack", "03_hack", s03_hack), ("s04_kid", "04_kid", s04_kid), ("s05_shoe", "05_shoe", s05_shoe),
          ("s06_finals", "06_finals", s06_finals), ("s07_goose", "07_goose", s07_goose)]
_st = [0.0 if l is None else L(l) - 0.12 for n, l, f in SHOTS_]
SHOTS = [(n, _st[i], _st[i + 1] if i + 1 < len(_st) else DUR, f, False) for i, (n, l, f) in enumerate(SHOTS_)]
if __name__ == "__main__":
    run(SHOTS, DUR)
