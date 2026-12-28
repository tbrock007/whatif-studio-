"""Ep80: What if the worst team in the NFL had to do the fantasy football last place punishment (24 hrs in a waffle diner)?
Generic diner, made-up team (teal), no logos.  python3 scene.py chunk|multi|times|plan ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="field")
from goof import *
import street as STR
import world as WD
from mathutils import Matrix, Euler, Vector
from blocky import blockify
import random
TAU = 2 * math.pi

TM = json.load(open(os.path.join(HERE, "timing.json"))) if os.path.exists(os.path.join(HERE, "timing.json")) else [dict(end=50.0)]
DUR = TM[-1]["end"] + 0.8
WD.CAM.data.clip_end = 400
WD.ball.hide_render = True
for _c in WD.ball.children_recursive:
    _c.hide_render = True
WD.ball.location = (0, -3000, -500)
SC = bpy.context.scene
wn = SC.world.node_tree.nodes["Background"]
wn.inputs[0].default_value = (0.05, 0.06, 0.14, 1); wn.inputs[1].default_value = 0.6
SC.world.color = (0.05, 0.06, 0.14)
for o in bpy.data.objects:
    if o.type == "LIGHT" and o.data.type == "AREA":
        o.hide_render = True; o.data.energy = 0.0


def V(x, y, z=0.0):
    return Vector((x, y, z))


def M(name, col, gloss=False):
    return smat(name, col, "slab", gloss=gloss)


def park(*os_):
    for o in os_:
        o.location = (0, -3000, -500)


def cam(pos, tgt, lens, amp=0.0, t=0.0):
    p, q = Vector(pos), Vector(tgt)
    if amp > 0:
        p += Vector((math.sin(t * 17.1), math.sin(t * 13.3 + 1.0), math.sin(t * 19.7 + 2.0))) * amp
        q += Vector((math.sin(t * 11.3 + 0.5), math.sin(t * 15.9 + 1.5), math.sin(t * 9.7 + 2.5))) * amp * 1.5
    look(tuple(p), tuple(q), lens)


def stand(g, p, face, ex="neutral", **kw):
    g.set_face(ex)
    g.pose(p.x, p.y, face, **kw)


def seat_hips(g, p):
    WD.settle()
    h = g.hips.matrix_world.translation
    g.root.location += p - h
    g._z = 1.0
    WD.settle()


def sit_at(g, p, face, ex=None, **kw):
    if ex:
        g.set_face(ex)
    base = dict(legL=-85, legR=-85, knL=85, knR=85)
    base.update(kw)
    g.pose(p.x, p.y, face, z=0.5, **base)
    seat_hips(g, p)


def palm(g, side="R"):
    WD.settle(); return g.limbs[side]["hand"].matrix_world.translation.copy()


def head_of(g):
    WD.settle()
    return g.neck.matrix_world.translation + Vector((0, 0, 0.3 * g.s))


# ================================================================ timing
WJ = json.load(open(os.path.join(HERE, "words.json"))) if os.path.exists(os.path.join(HERE, "words.json")) else {}
LS = {ln["id"]: ln["start"] for ln in TM if "id" in ln}


def W(lid, word, nth=0):
    hits = [s for s, e, w in WJ.get(lid, []) if w.lower().strip(".,!?'\"") == word.lower()]
    return LS[lid] + hits[min(nth, len(hits) - 1)] if hits else LS.get(lid, 0.0)


def L(lid):
    return LS.get(lid, 0.0)


# ================================================================ diner set
INK = M("ink", (0.02, 0.02, 0.025))
WHT = M("white", (0.97, 0.97, 0.97))
CREAM = M("cream", (0.96, 0.9, 0.74))
TILE_B = M("tileb", (0.08, 0.08, 0.09))
TILE_W = M("tilew", (0.92, 0.92, 0.9))
YEL = M("yel", (0.98, 0.78, 0.1))
RED = M("dred", (0.78, 0.1, 0.1))
CHROME = M("chrome", (0.72, 0.74, 0.78), gloss=True)
WOOD = M("wood", (0.45, 0.28, 0.15))
VINYL = M("vinyl", (0.7, 0.1, 0.12))
STEEL = M("steel", (0.32, 0.33, 0.36))
WALL = M("wall", (0.95, 0.88, 0.6))
WIN = STR.glow("nightwin", (0.08, 0.12, 0.35), 1.0)
SIGNG = STR.glow("signg", (1.0, 0.85, 0.2), 2.5)
WAF = M("waf", (0.86, 0.58, 0.2))
WAFD = M("wafd", (0.62, 0.36, 0.1))
BUTTER = M("butter", (1.0, 0.92, 0.5))
HASH = M("hash", (0.8, 0.55, 0.22))
TEAL = (0.02, 0.45, 0.5); SILV = (0.8, 0.82, 0.85); WHT_ = (0.97, 0.97, 0.97); BLK = (0.07, 0.07, 0.08)

ROOM = STR.Batch("diner")
for i in range(-7, 7):                       # checker floor (geometry: workbench ignores textures)
    for j in range(-5, 4):
        ROOM.box((1.0, 1.0, 0.04), (i + 0.5, j + 0.5, -0.02), TILE_B if (i + j) % 2 else TILE_W)
ROOM.box((14, 0.2, 3.4), (0, 4.0, 1.7), WALL)            # back wall
ROOM.box((0.2, 9.0, 3.4), (-7.0, -0.5, 1.7), WALL)       # left wall
ROOM.box((0.2, 3.3, 3.4), (7.0, -3.35, 1.7), WALL)      # right wall, with a restroom doorway at y -1.7..-0.7
ROOM.box((0.2, 4.7, 3.4), (7.0, 1.65, 1.7), WALL)
ROOM.box((0.2, 1.0, 1.3), (7.0, -1.2, 2.75), WALL)
ROOM.box((1.2, 1.4, 0.1), (7.7, -1.2, 2.15), INK)
ROOM.box((0.1, 1.4, 2.2), (8.3, -1.2, 1.1), M("rr", (0.3, 0.35, 0.4)))
for sy in (-1.95, -0.45):
    ROOM.box((1.2, 0.1, 2.2), (7.7, sy, 1.1), M("rr", (0.3, 0.35, 0.4)))
ROOM.box((14, 0.22, 0.25), (0, 3.88, 2.2), RED)          # red stripe
ROOM.box((14, 9, 0.1), (0, -0.5, 3.4), CREAM)            # ceiling
# counter: top at z=1.05 along x, customers on -y side
ROOM.box((8.2, 0.7, 0.08), (0.5, 1.0, 1.05), CHROME)
ROOM.box((8.0, 0.55, 1.0), (0.5, 1.05, 0.5), RED)
ROOM.box((8.0, 0.04, 0.12), (0.5, 0.74, 0.92), CHROME)
STOOLS = [-2.6 + 1.0 * k for k in range(7)]
for x in STOOLS:
    ROOM.cyl(0.05, 0.7, (x, 0.32, 0.35), CHROME, seg=8)
    ROOM.cyl(0.2, 0.08, (x, 0.32, 0.72), VINYL, seg=12)
# kitchen line behind the counter
ROOM.box((8.0, 0.7, 0.95), (0.5, 3.4, 0.475), STEEL)
ROOM.box((2.2, 0.66, 0.05), (-1.6, 3.4, 0.97), INK)      # griddle
IRONS = [1.2, 2.2, 3.2]
for x in IRONS:
    ROOM.box((0.5, 0.5, 0.14), (x, 3.35, 1.02), INK)
    ROOM.cyl(0.2, 0.03, (x, 3.35, 1.1), STEEL, seg=10)
# menu board on the back wall: only waffles
ROOM.box((3.6, 0.06, 1.0), (0.5, 3.88, 2.75), INK)
# booths along the front window wall
BOOTHS = [-4.6, -1.6, 1.4, 4.4]
for x in BOOTHS:
    ROOM.box((1.4, 0.8, 0.06), (x, -3.6, 0.78), WHT)                 # table
    ROOM.cyl(0.06, 0.75, (x, -3.6, 0.38), CHROME, seg=8)
    for dx in (-1.05, 1.05):
        ROOM.box((0.5, 0.9, 0.45), (x + dx, -3.6, 0.22), VINYL)      # seat
        ROOM.box((0.15, 0.9, 1.0), (x + dx * 1.3, -3.6, 0.6), VINYL)  # back
ROOM.box((14, 0.2, 1.0), (0, -4.9, 0.5), WALL)
ROOM.box((14, 0.2, 0.8), (0, -4.9, 3.0), WALL)
ROOM.box((14, 0.08, 1.6), (0, -4.95, 1.8), WIN)                       # night windows
# restroom door on the right wall
# pendant lights
for x in (-3, -1, 1, 3, 5):
    ROOM.cyl(0.18, 0.2, (x, 1.0, 2.9), YEL, seg=8, r2=0.05)
DINER = ROOM.done()
DINER.visible_shadow = True
MENU = text3d("WAFFLES", 0.42, SIGNG, None, (0.5, 3.82, 2.85), (math.pi / 2, 0, math.pi)); MENU.rotation_euler = (math.pi / 2, 0, 0)
MENU2 = text3d("WAFFLES  WAFFLES  WAFFLES", 0.13, YEL, None, (0.5, 3.82, 2.45), (math.pi / 2, 0, math.pi)); MENU2.rotation_euler = (math.pi / 2, 0, 0)
DOORSIGN = text3d("RESTROOM", 0.13, WHT, None, (6.82, -1.2, 1.85), (math.pi / 2, 0, -math.pi / 2)); DOORSIGN.rotation_euler = (math.pi / 2, 0, -math.pi / 2)
OPEN = text3d("OPEN 24 HRS", 0.2, SIGNG, None, (0, -4.85, 2.4), (math.pi / 2, 0, 0)); OPEN.rotation_euler = (math.pi / 2, 0, math.pi)


# ================================================================ props
def waffle_into(b, x, y, z, r=0.13, h=0.03):
    b.cyl(r, h, (x, y, z + h / 2), WAF, seg=10)
    for i in (-1, 0, 1):
        b.box((0.018, r * 1.6, 0.01), (x + i * 0.055, y, z + h + 0.004), WAFD)
        b.box((r * 1.6, 0.018, 0.01), (x, y + i * 0.055, z + h + 0.004), WAFD)


def plate_stack(name, n, butter=True):
    b = STR.Batch(name)
    b.cyl(0.19, 0.02, (0, 0, 0.01), WHT, seg=14)
    for k in range(n):
        waffle_into(b, 0.008 * math.sin(k * 2.1), 0.008 * math.cos(k * 1.7), 0.02 + k * 0.034)
    if butter:
        b.box((0.06, 0.05, 0.03), (0, 0, 0.02 + n * 0.034 + 0.015), BUTTER)
    o = b.done(); return o


def tower(name, n, seed):
    rr = random.Random(seed); b = STR.Batch(name)
    b.cyl(0.2, 0.02, (0, 0, 0.01), WHT, seg=12)
    x = y = 0.0
    for k in range(n):
        x += rr.uniform(-0.006, 0.006); y += rr.uniform(-0.006, 0.006)
        waffle_into(b, x, y, 0.02 + k * 0.034)
    return b.done()


QBPLATE = plate_stack("qbplate", 4)
EMPTYPLATES = [plate_stack(f"ep{k}", 0, butter=False) for k in range(6)]
SMALLSTACKS = [plate_stack(f"ss{k}", 2 + k % 3) for k in range(8)]
TOWERS = [tower(f"tw{k}", 28 + 7 * (k % 4), k) for k in range(10)]
BUCKET = STR.Batch("bucket"); BUCKET.cyl(0.17, 0.32, (0, 0, 0.16), STEEL, seg=12, r2=0.2); BUCKET.cyl(0.15, 0.02, (0, 0, 0.31), INK, seg=12)
BUCKET = BUCKET.done()
BINDER = STR.Batch("binder"); BINDER.box((0.34, 0.07, 0.44), (0, 0, 0), RED); BINDER.box((0.3, 0.075, 0.4), (0.01, 0, 0), WHT)
BINDER = BINDER.done()
PBWAF = STR.Batch("pbwaf"); waffle_into(PBWAF, 0, 0, 0, r=0.2, h=0.04)
for i, (dx, dy) in enumerate(((-0.08, -0.06), (0.07, 0.05), (-0.05, 0.08))):
    PBWAF.box((0.06, 0.012, 0.012), (dx, dy, 0.058), RED, rz=0.78); PBWAF.box((0.06, 0.012, 0.012), (dx, dy, 0.058), RED, rz=-0.78)
PBWAF = PBWAF.done()
LID = STR.Batch("ironlid"); LID.box((0.5, 0.5, 0.1), (0, 0.25, 0.05), INK); LID = LID.done()     # hinge at y=0
POT = STR.Batch("pot"); POT.cyl(0.09, 0.2, (0, 0, -0.1), STEEL, seg=10, r2=0.06); POT.cyl(0.08, 0.06, (0, 0, -0.17), INK, seg=10)
POT = POT.done()
HPLATE = STR.Batch("hplate"); HPLATE.cyl(0.19, 0.02, (0, 0, 0.0), WHT, seg=14); HPLATE.box((0.22, 0.14, 0.035), (0, 0, 0.03), HASH)
HPLATE = HPLATE.done()
MIC = STR.Batch("mic"); MIC.cyl(0.022, 0.2, (0, 0, -0.08), INK, seg=8); MIC.ico(0.045, (0, 0, -0.2), STEEL)
MIC = MIC.done()
FORK = STR.Batch("fork"); FORK.box((0.015, 0.015, 0.2), (0, 0, -0.08), CHROME); FORK = FORK.done()
CHAIRS = [cube((0.4, 0.4, 0.45), (0, -3000, -500), M("chair", (0.75, 0.1, 0.12))) for k in range(3)]
POWM = STR.glow("pow", (1.0, 0.95, 0.4), 5.0, alpha=0.9)
POW = ico("powburst", 0.3, (0, -3000, -500), POWM, None, 1); POW.visible_shadow = False
SWEATM = STR.glow("sweat", (0.55, 0.8, 1.0), 2.0)
SWEAT = [ico(f"sweat{k}", 0.03, (0, -3000, -500), SWEATM, None, 1) for k in range(6)]
PROPS = [QBPLATE, *EMPTYPLATES, *SMALLSTACKS, *TOWERS, BUCKET, BINDER, PBWAF, POT, HPLATE, MIC, FORK, *CHAIRS, POW, *SWEAT]
BASESC = {o.name: tuple(o.scale) for o in PROPS}
LID.location = (IRONS[1], 3.1, 1.09)

# ================================================================ cast
FACES = ("neutral", "determined", "shocked", "hyped", "smug", "sad", "scared", "stern", "flop", "bored", "stare")
SKINS = [(0.36, 0.23, 0.15), (0.93, 0.77, 0.64), (0.6, 0.42, 0.3), (0.45, 0.3, 0.2), (0.9, 0.73, 0.6), (0.75, 0.55, 0.4)]


def BG(name, h, kit, look, faces=FACES):
    g = Goof(name, h, kit, look, faces=faces)
    blockify(g, kit, look)
    return g


def TM_(n):
    return dict(jersey=TEAL, trim=WHT_, shorts=SILV, socks=TEAL, shoes=WHT_, sleeves=True, number=n)


QB = BG("qb", 1.86, TM_(12), dict(skin=SKINS[1], hair=(0.55, 0.38, 0.18), hair_style="short", build=1.0))
KICK = BG("kick", 1.74, TM_(3), dict(skin=SKINS[4], hair=(0.15, 0.1, 0.06), hair_style="short", build=0.95))
OL = [BG(f"ol{k}", 1.95, TM_((71, 65, 77)[k]), dict(skin=SKINS[(0, 3, 2)[k]], build=1.7 + 0.1 * k, hair=(0.08, 0.06, 0.05), hair_style=("buzz", "afro", "short")[k], beard=(0.1, 0.07, 0.05) if k != 1 else None)) for k in range(3)]
SK = [BG(f"sk{k}", 1.84, TM_((24, 88, 55)[k]), dict(skin=SKINS[(5, 0, 1)[k]], build=1.1 + 0.15 * k, hair=(0.1, 0.07, 0.05), hair_style=("short", "buzz", "bald")[k])) for k in range(3)]
TEAM = [QB, KICK, *OL, *SK]
WAIT = BG("wait", 1.68, dict(jersey=(0.55, 0.12, 0.12), trim=WHT_, sleeves=False, pants=BLK, shoes=BLK),
          dict(skin=SKINS[2], hair=(0.2, 0.12, 0.06), hair_style="bun", female=True, build=1.05, visor=(0.55, 0.12, 0.12)))
REP = BG("rep", 1.8, dict(jersey=(0.12, 0.18, 0.4), trim=WHT_, sleeves=True, pants=(0.25, 0.25, 0.28), shoes=BLK),
         dict(skin=SKINS[1], hair=(0.3, 0.2, 0.1), hair_style="short", build=1.0, glasses=True))
RG = [BG("reg0", 1.8, dict(jersey=(0.75, 0.15, 0.12), trim=BLK, sleeves=True, pants=(0.2, 0.3, 0.55), shoes=(0.35, 0.22, 0.12)),
         dict(skin=SKINS[4], beard=(0.55, 0.4, 0.3), hair=(0.55, 0.4, 0.3), build=1.4)),
      BG("reg1", 1.76, dict(jersey=(0.2, 0.4, 0.2), trim=BLK, sleeves=False, pants=(0.4, 0.35, 0.25), shoes=(0.35, 0.22, 0.12)),
         dict(skin=SKINS[5], hair=(0.6, 0.6, 0.62), hair_style="short", build=1.2, beard=(0.6, 0.6, 0.62), beard_style="goatee"))]
PEOPLE = [*TEAM, WAIT, REP, *RG]
WD.settle()

# apron for the waitress
AP = STR.Batch("apron"); AP.box((0.36 * WAIT.s, 0.04, 0.42 * WAIT.s), (0, 0.17 * WAIT.s, 0.05 * WAIT.s), WHT); APRON = AP.done(); APRON.parent = WAIT.torso
# hand props get parented per shot
HAND_PROPS = [MIC, FORK, POT, HPLATE, BINDER, BUCKET]


def attach(o, g, side="R", off=(0, 0, 0), rot=(0, 0, 0)):
    h = g.limbs[side]["hand"]
    o.parent = h; o.matrix_parent_inverse.identity(); o.location = off; o.rotation_euler = rot


def detach(o):
    o.parent = None; o.matrix_parent_inverse.identity()


def fat(g, k):
    g.root.scale = (k, k * 0.9, 1.0)


def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    for o in HAND_PROPS:
        detach(o)
    park(*PROPS)
    for o in PROPS:
        o.scale = BASESC[o.name]; o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0)
    LID.rotation_euler = (0, 0, 0)


def impact(t, t_hit, p, size=1.0, dur=0.25):
    a = t - t_hit
    if not (0 <= a < dur) or p is None:
        return
    k = a / dur
    POW.location = p; sc = (0.5 + 1.2 * k) * size; POW.scale = (sc * (1 - k * 0.5),) * 3


def sweat(g, t, n=6):
    hd = head_of(g)
    for k, o in enumerate(SWEAT[:n]):
        u = (t * 1.3 + k / n) % 1; sx = -1 if k % 2 else 1
        o.location = hd + V(sx * (0.15 + 0.2 * u), 0.0, 0.1 - 0.5 * u * u)


def eat(g, p, face, t, ex="determined", speed=1.0, ph=0.0, stool=True, **kw):
    c = 0.5 + 0.5 * math.sin((t * 4.2 + ph) * speed)
    sit_at(g, p, face, ex, armR=(55 + 60 * c, 0), elR=60 + 50 * c, armL=(55, 8), elL=70, lean=12, head=-5 + 8 * c, **kw)


def at_counter(g, i, t, ex="determined", ph=0.0, speed=1.0, **kw):
    eat(g, V(STOOLS[i], 0.32, 0.79), 0, t, ex, speed, ph, **kw)


# ================================================================ shots
def s00_hook(t):
    reset(t)
    a = t - L("00_hook")
    tw = W("00_hook", "twenty"); to = W("00_hook", "only")
    # team at the counter, waitress behind it
    for k, g in enumerate([SK[0], QB, OL[0], OL[1], KICK, OL[2], SK[1]]):
        at_counter(g, k, t, "stare" if t < to else "scared", ph=k * 1.3, speed=0.6)
        SMALLSTACKS[k].location = V(STOOLS[k], 0.82, 1.09)
    stand(WAIT, V(3.9, 1.8), -120, "smug", armR=(60, 0), elR=60)
    attach(POT, WAIT, "R", (0, 0.05, -0.02))
    if t < tw:          # from behind the counter: slow push down the line of faces
        u = clamp(a / max(0.5, tw - L("00_hook")))
        cam(V(lerp(4.4, 3.6, u), 2.3, 1.75), V(-1.0, 0.3, 1.2), 24)
    elif t < to - 0.1:  # wide: the whole room from the kitchen
        u = clamp((t - tw) / 2.0)
        cam(V(-3.4, 3.0, 2.5), V(lerp(0.5, 0.8, u), -1.0, 1.0), 20)
    else:               # the menu: WAFFLES only
        u = clamp((t - to) / 2.0)
        cam(V(0.5, 1.2 - 0.3 * u, 1.75), V(0.5, 3.8, 2.65), 26 + 6 * u)


def s01_qb(t):
    reset(t)
    a = t - L("01_qb")
    tf = W("01_qb", "four"); tt = W("01_qb", "taps"); tr = W("01_qb", "reporter"); tg = W("01_qb", "good"); ts = W("01_qb", "he")
    p = V(STOOLS[2], 0.32, 0.79)
    QBPLATE.location = V(STOOLS[2], 0.82, 1.09)
    n_left = 4 if t < tf else max(0, 4 - int((t - tf) / 0.35))
    QBPLATE.scale = (1, 1, max(0.05, n_left / 4))
    for k, g in [(0, SK[0]), (4, OL[0]), (5, SK[1])]:
        at_counter(g, k, t, "determined", ph=k, speed=0.8)
        SMALLSTACKS[k].location = V(STOOLS[k], 0.82, 1.09)
    if t < tt:
        eat(QB, p, 0, t, "determined", speed=1.6)
        attach(FORK, QB, "R", (0, 0.03, 0))
    elif t < tt + 0.9:                       # wrestling tap-out on the counter
        c = abs(math.sin((t - tt) * 11))
        sit_at(QB, p, 0, "flop", armR=(70, 5), elR=10 + 50 * c, armL=(80, 10), elL=40, lean=35, head=25)
    else:                                    # face down on the counter
        sit_at(QB, p, 0, "flop" if t < tr else "bored", armR=(80, 10), elR=70, armL=(80, 10), elL=70, lean=48 if t < tr else 30, head=28 if t < tr else -20)
    if t >= tr - 0.3:
        stand(REP, V(STOOLS[2] - 0.75, -0.05), 60, "stare", armR=(70, 15), elR=25)
        attach(MIC, REP, "R", (0, 0.05, 0.02), rot=(math.radians(-70), 0, 0))
    if t < tt:                               # over the counter, he's shoveling it in
        cam(V(STOOLS[2] + 0.9, 2.2, 1.6), V(STOOLS[2], 0.4, 1.3), 26)
    elif t < tr - 0.1:                       # tap out
        cam(V(STOOLS[2] - 0.5, 1.9, 1.45), V(STOOLS[2], 0.5, 1.2), 30)
    elif t < ts - 0.05:                      # two shot: reporter leans in
        cam(V(STOOLS[2] - 0.2, 2.3, 1.6), V(STOOLS[2] - 0.4, 0.2, 1.35), 24)
    else:                                    # hold on the QB, dead inside
        u = clamp((t - ts) / 2.5)
        cam(V(STOOLS[2] + 0.05, 1.75 - 0.2 * u, 1.36), V(STOOLS[2], 0.3, 1.28), 34)


def booth_ol(t, ex="determined", speed=1.0):
    bx = BOOTHS[1]
    for k, (g, dx, face) in enumerate([(OL[0], -1.05, 90), (OL[1], 1.05, -90), (OL[2], -1.05, 90)]):
        y = -3.85 if k == 0 else (-3.6 if k == 1 else -3.3)
        eat(g, V(bx + dx, y, 0.5), face, t, ex, speed, ph=k * 1.7)
    for k, o in enumerate(TOWERS):
        ang = k / len(TOWERS) * TAU
        o.location = V(bx + 1.0 * math.cos(ang) * (1.25 if abs(math.cos(ang)) > 0.5 else 0.6), -3.6 + 0.45 * math.sin(ang), 0.81)
    for k in range(3):
        SMALLSTACKS[k].location = V(bx - 0.4 + 0.4 * k, -3.6, 0.81)


def s02_oline(t):
    reset(t)
    a = t - L("02_oline")
    tth = W("02_oline", "three"); tb = W("02_oline", "batter"); tm = W("02_oline", "making"); tp = W("02_oline", "playbook")
    bx = BOOTHS[1]
    booth_ol(t)
    if t < tth:                              # tight on one lineman, then...
        cam(V(bx + 0.2, -2.6, 1.45), V(bx - 1.05, -3.85, 1.25), 26)
    elif t < tb - 0.4:                       # pull back: a skyline of waffles
        u = ease(clamp((t - tth) / 1.4))
        cam(V(bx + lerp(0.0, 2.6, u), lerp(-2.3, -0.2, u), lerp(1.4, 3.0, u)), V(bx, -3.6, lerp(1.2, 1.0, u)), lerp(28, 20, u))
    elif t < tm - 0.1:                       # waitress turns the batter bucket upside down
        stand(WAIT, V(IRONS[1], 2.6), 180, "bored", armR=(80, 0), elR=10, armL=(30, 10), elL=20)
        attach(BUCKET, WAIT, "R", (0, 0.05, -0.12), rot=(math.pi * 0.9, 0, 0))
        cam(V(IRONS[1] - 0.5, 0.4, 1.65), V(IRONS[1], 2.6, 1.5), 28)
    else:                                    # a lineman feeds the playbook into the waffle iron
        LID.location = (0, -3000, -500)
        if t < tp:                           # holds the playbook up over the iron
            stand(OL[0], V(IRONS[1], 2.7), 0, "determined", armR=(140, 0), elR=10, armL=(140, 0), elL=10)
            BINDER.location = V(IRONS[1], 3.0, 2.35)
        elif t < tp + 0.6:                   # slams it in
            stand(OL[0], V(IRONS[1], 2.7), 0, "hyped", armR=(80, 0), elR=10, armL=(80, 0), elL=10, lean=15)
            BINDER.location = V(IRONS[1], 3.35, lerp(2.0, 1.15, clamp((t - tp) / 0.25)))
            impact(t, tp + 0.25, V(IRONS[1], 3.35, 1.25), 0.7, 0.2)
        else:                                # out pops a playbook waffle
            stand(OL[0], V(IRONS[1], 2.7), 0, "hyped", armR=(60, 20), elR=60, armL=(60, 20), elL=60)
            PBWAF.location = V(IRONS[1], 3.35, 1.15 + 0.5 * math.sin(clamp((t - tp - 0.6) / 0.6) * math.pi))
            PBWAF.rotation_euler = (clamp((t - tp - 0.6) / 0.6) * TAU, 0, 0)
        cam(V(IRONS[1] + 0.5, 3.85, 2.0), V(IRONS[1], 2.7, 1.3), 26)


def s02_s(t):
    reset(t)
    stand(REP, V(BOOTHS[1] + 1.6, -2.6), -30, "shocked", armR=(60, 20), elR=40, armL=(150, 30), elL=30)
    attach(MIC, REP, "R", (0, 0.05, 0.02), rot=(math.radians(-70), 0, 0))
    booth_ol(t, "hyped", 1.4)
    PBWAF.location = V(BOOTHS[1], -3.6, 0.86)
    a = t - L("02_s")
    cam(V(BOOTHS[1] + 0.9, -1.3, 1.7), V(BOOTHS[1] + 1.6, -2.6, 1.62), lerp(30, 42, clamp(a / 0.8)), amp=0.02, t=t)


def s03_fight(t):
    reset(t)
    a = t - L("03_fight")
    tn = W("03_fight", "it's"); tr = W("03_fight", "regulars"); tl = W("03_fight", "nobody")
    # two regulars brawl in the aisle
    c = math.sin(t * 9); d = math.sin(t * 9 + 1.6)
    stand(RG[0], V(0.0 + 0.15 * c, -1.6), 90 + 10 * d, "stern", armR=(90 + 30 * c, 10), elR=40 * (1 - c), armL=(70, 20), elL=60, lean=10 + 10 * d)
    stand(RG[1], V(0.85 - 0.15 * c, -1.6), -90 + 10 * c, "scared" if c > 0.3 else "stern", armR=(80 - 30 * d, 10), elR=40 * (1 + d), armL=(140, 30), elL=20, lean=-10 * c)
    for k, o in enumerate(CHAIRS):
        o.location = V(-0.8 + 1.4 * k, -2.2 + 0.2 * k, 0.22); o.rotation_euler = (math.radians(90 * (k % 2)), 0, k)
    impact(t, math.floor(t * 9 / math.pi) * math.pi / 9, V(0.42, -1.6, 1.55), 0.6, 0.12)
    # the team keeps eating, backs to it
    for k, g in enumerate([SK[0], QB, OL[0], OL[1], KICK, OL[2], SK[1]]):
        at_counter(g, k, t, "bored", ph=k * 1.3, speed=0.5)
        SMALLSTACKS[k].location = V(STOOLS[k], 0.82, 1.09)
    if t < tn:                               # wide: chaos
        cam(V(-3.8, -3.6, 2.0), V(0.4, -1.0, 1.2), 20, amp=0.03, t=t)
    elif t < tl - 0.1:                       # the regulars, tight
        cam(V(0.4, -3.6, 1.6), V(0.42, -1.6, 1.4), 30, amp=0.02, t=t)
    else:                                    # held shot over the counter: nobody turns around
        u = clamp((t - tl) / 2.5)
        cam(V(0.5, 2.6, 2.3), V(0.4 - 0.1 * u, -1.2, 1.1), 22 + 4 * u)


def door_frame(t, crack=0.0):
    pass


def s04_kicker(t):
    reset(t)
    a = t - L("04_kicker")
    ts = W("04_kicker", "seven")
    # a teammate waits outside the restroom, then knocks
    c = max(0, math.sin(t * 10)) if t > ts else 0
    stand(SK[2], V(6.2, -1.3), 90, "bored" if t < ts else "stare", armR=(80 + 15 * c, 5), elR=40 - 20 * c, armL=(10, 5), elL=10)
    stand(SK[0], V(5.6, -0.4), 110, "bored", armR=(10, 8), elR=10, armL=(10, 8), elL=10)
    DOORP.rotation_euler = (0, 0, 0)
    cam(V(5.0, 0.9, 1.6), V(6.5, -1.1, 1.35), 26 + 4 * clamp(a / 3.0))


DOORP = STR.Batch("doorp"); DOORP.box((0.06, 1.0, 2.1), (0, 0.5, 1.05), WOOD); DOORP.cyl(0.04, 0.06, (-0.04, 0.88, 1.0), CHROME, seg=8, rot=(0, math.pi / 2, 0))
DOORP = DOORP.done(); DOORP.location = (6.95, -1.7, 0)


def s04_s(t):
    reset(t)
    a = t - L("04_s")
    # the door cracks, the kicker's terrified face peeks out, slam
    op = clamp(a / 0.2) if a < 1.0 else max(0, 1 - (a - 1.0) * 6)
    DOORP.rotation_euler = (0, 0, math.radians(-30 * op))
    stand(KICK, V(7.45, -0.82), -95, "scared", armR=(40, 10), elR=60, armL=(10, 5), elL=10, lean=-8)
    if op > 0.3:
        sweat(KICK, t)
    else:
        KICK.root.location = (0, -3000, -500)
    stand(SK[2], V(6.0, 0.4), 160, "shocked", armR=(30, 40), elR=20, armL=(30, 40), elL=20, lean=-12)
    cam(V(5.6, -1.05, 1.72), V(7.4, -0.8, 1.62), 34, amp=0.015 if a > 1.0 else 0.0, t=t)


def counter_tired(t, raise_=False, ex="flop", ph=0.0, upright=False):
    for k, g in enumerate([SK[0], QB, OL[0], OL[1], KICK, OL[2], SK[1]]):
        if upright:
            sit_at(g, V(STOOLS[k], 0.32, 0.79), 0, ex, armR=(70, 10), elR=60, armL=(70, 10), elL=60, lean=0, head=-5)
        elif raise_:
            sit_at(g, V(STOOLS[k], 0.32, 0.79), 0, ex, armR=(10, 160), elR=10, armL=(10, 20), elL=20, lean=-5)
        else:
            sit_at(g, V(STOOLS[k], 0.32, 0.79), 0, ex, armR=(80, 10), elR=70, armL=(80, 10), elL=70, lean=40 + 5 * math.sin(t * 1.5 + k), head=20)
        EMPTYPLATES[k % 6].location = V(STOOLS[k], 0.82, 1.09)


def s05_hash(t):
    reset(t)
    a = t - L("05_hash")
    tw = W("05_hash", "waitress"); th = W("05_hash", "hash"); tf = W("05_hash", "fifty"); ty = W("05_hash", "yes")
    counter_tired(t, raise_=t >= ty - 0.1, ex="hyped" if t >= ty - 0.1 else "flop")
    show = t >= th - 0.25
    stand(WAIT, V(0.0, 1.7), 180, "smug", armR=(85 if show else 20, 5), elR=15 if show else 10)
    if show:
        attach(HPLATE, WAIT, "R", (0, 0.0, -0.08), rot=(math.radians(-85), 0, 0))
    if t < tw - 0.1:                         # from the kitchen: everyone wrecked
        u = clamp(a / 3.0)
        cam(V(4.2 - u, 2.6, 1.9), V(-0.5, 0.3, 1.1), 22)
    elif t < tf - 0.1:                       # over the QB's shoulder onto the waitress
        cam(V(-0.9, -0.5, 1.9), V(0.0, 1.7, 1.55), 30 + 6 * clamp((t - th) / 1.2))
    else:                                    # behind the waitress: every hand goes up
        cam(V(1.3, 3.1, 1.8), V(0.3, 0.2, 1.4), 22)


def s05_s(t):
    reset(t)
    a = t - L("05_s")
    counter_tired(t, ex="shocked", upright=True)
    for g in TEAM[:1]:
        pass
    stand(WAIT, V(-0.6, 1.7), 180, "smug", armR=(85, 5), elR=15)
    attach(HPLATE, WAIT, "R", (0, 0.0, -0.08), rot=(math.radians(-85), 0, 0))
    u = clamp(a / 1.6)
    cam(V(STOOLS[1] + 0.1, lerp(2.4, 1.8, u), 1.45), V(STOOLS[1], 0.3, 1.35), lerp(30, 42, u), amp=0.02, t=t)


def s06_end(t):
    reset(t)
    a = t - L("06_end")
    tf = W("06_end", "now"); tp = W("06_end", "pounds")
    big = t >= tf - 0.05
    for k, g in enumerate([SK[0], QB, OL[0], OL[1], KICK, OL[2], SK[1]]):
        if big:
            fat(g, 1.6 + 0.1 * (k % 3))
            eat(g, V(STOOLS[k], 0.32, 0.79), 0, t, "flop" if t > tp else "bored", speed=0.4, ph=k)
            TOWERS[k].location = V(STOOLS[k] + 0.42, 0.85, 1.09)
        else:
            sit_at(g, V(STOOLS[k], 0.32, 0.79), 0, "sad", armR=(70, 10), elR=60, armL=(70, 10), elL=60, lean=5, head=0)
            EMPTYPLATES[k % 6].location = V(STOOLS[k], 0.82, 1.09)
    stand(WAIT, V(-2.8, 1.8), 150, "smug", armR=(60, 0), elR=60)
    attach(POT, WAIT, "R", (0, 0.05, -0.02))
    if not big:
        cam(V(0.5, 2.7, 1.6), V(0.5, 0.0, 1.2), 24)
    else:
        u = ease(clamp((t - tf) / 2.5))
        cam(V(lerp(0.5, 3.8, u), lerp(2.2, 3.0, u), lerp(1.5, 2.3, u)), V(0.3, 0.2, 1.1), lerp(26, 20, u))


SHOTS_ = [("s00_hook", None, s00_hook), ("s01_qb", "01_qb", s01_qb), ("s02_oline", "02_oline", s02_oline), ("s02_s", "02_s", s02_s),
          ("s03_fight", "03_fight", s03_fight), ("s04_kicker", "04_kicker", s04_kicker), ("s04_s", "04_s", s04_s),
          ("s05_hash", "05_hash", s05_hash), ("s05_s", "05_s", s05_s), ("s06_end", "06_end", s06_end)]
_st = [0.0 if l is None else L(l) - 0.12 for n, l, f in SHOTS_]
SHOTS = [(n, _st[i], _st[i + 1] if i + 1 < len(_st) else DUR, f, False) for i, (n, l, f) in enumerate(SHOTS_)]
json.dump([[n, a, b] for n, a, b, f, s in SHOTS], open(os.path.join(HERE, "shots.json"), "w"))
if __name__ == "__main__":
    run(SHOTS, DUR)
