"""Ep84: What if the New Year's ball drop was an NFL punt? The punter shanks it into New Jersey and the year never starts.
Mocap cast (kit/mocap_ual.py), camera operator (kit/camop.py). Generic city and tower, made-up team, no logos.
    python3 scene.py chunk|multi|times|plan|audit|faces ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="field")
from goof import *
from field import *
import street as STR
import world as WD
from mathutils import Matrix, Euler, Vector, Quaternion
from blocky import blockify
import mocap_ual as MC
import camop as CO
import random
TAU = 2 * math.pi

TM = json.load(open(os.path.join(HERE, "timing.json")))
WJ = json.load(open(os.path.join(HERE, "words.json")))
DUR = TM[-1]["end"] + 0.6
LS = {ln["id"]: ln["start"] for ln in TM}; LE = {ln["id"]: ln["end"] for ln in TM}


def W(lid, word, nth=0):
    hits = [s for s, e, w in WJ.get(lid, []) if w.lower().strip(".,!?'\"") == word.lower()]
    assert hits, (lid, word, WJ.get(lid))
    return LS[lid] + hits[min(nth, len(hits) - 1)]


def V(x, y, z=0.0):
    return Vector((x, y, z))


def M(name, col, gloss=False):
    return smat(name, col, "slab", gloss=gloss)


def face_to(a, b):
    return math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))


# ================================================================ world: the field is built only for its crowd templates
WHT_, BLK = (0.97, 0.97, 0.97), (0.05, 0.05, 0.06)
TEAL, ORNG = (0.0, 0.5, 0.55), (0.98, 0.5, 0.1)
WD.CAM.data.clip_end = 4000
build_field(endzone=TEAL, crowd_cols=[TEAL, ORNG, WHT_, (0.85, 0.2, 0.3), (0.2, 0.3, 0.8), (0.3, 0.3, 0.32)])
SC = bpy.context.scene
wn = SC.world.node_tree.nodes["Background"]
wn.inputs[0].default_value = (0.02, 0.03, 0.1, 1); wn.inputs[1].default_value = 0.6
for o in bpy.data.objects:
    if o.type == "LIGHT" and o.data.type == "AREA":
        o.hide_render = True; o.data.energy = 0.0
random.seed(84)

INK = M("ink", (0.02, 0.02, 0.025)); WHT = M("white", WHT_); ASPH = M("asph", (0.12, 0.12, 0.14)); SIDEW = M("sidew", (0.32, 0.32, 0.35))
STEEL = M("steel", (0.45, 0.47, 0.52), gloss=True); DSTEEL = M("dsteel", (0.18, 0.19, 0.22))
BLDG = [M("b0", (0.16, 0.17, 0.24)), M("b1", (0.22, 0.18, 0.2)), M("b2", (0.12, 0.16, 0.2)), M("b3", (0.25, 0.24, 0.27))]
WINL = STR.glow("winl", (1.0, 0.85, 0.5), 1.6)
GLOWS = [STR.glow("gpink", (1.0, 0.2, 0.6), 2.5), STR.glow("gcyan", (0.1, 0.85, 1.0), 2.5), STR.glow("gyel", (1.0, 0.85, 0.15), 2.5), STR.glow("gred", (1.0, 0.15, 0.1), 2.5)]
SCREEN = STR.glow("screen", (0.02, 0.02, 0.05), 1.0)
BALLG = STR.glow("ballg", (1.0, 0.92, 0.55), 4.0)
TAXI = M("taxi", (0.98, 0.78, 0.08)); CART = M("cart", (0.8, 0.8, 0.82)); UMB = M("umb", (0.9, 0.15, 0.1)); UMB2 = M("umb2", (0.98, 0.85, 0.2))
GRASS = M("grass", (0.08, 0.3, 0.1)); HOUSE = M("house", (0.75, 0.68, 0.55)); ROOF = M("roof", (0.3, 0.12, 0.1)); DOOR = M("door", (0.35, 0.2, 0.1))
TRASH = M("trash", (0.25, 0.35, 0.3)); SIGNG = M("signg", (0.1, 0.45, 0.2)); STAGE = M("stage", (0.1, 0.1, 0.14)); TRIM = M("trim", ORNG)

# ---------------------------------------------------------------- the city (x around CX)
CX = 600.0
TW = V(CX, 26.0)                    # tower base
TOP = 14.0                          # platform height
C = STR.Batch("city")
C.box((40, 90, 0.1), (CX, 5, -0.05), ASPH)
for sx in (-1, 1):
    C.box((3, 90, 0.18), (CX + sx * 9.5, 5, 0.09), SIDEW)
for sx in (-1, 1):                                       # buildings with lit window bands and glowing billboards
    for k in range(7):
        y = -24 + k * 10.0; h = 22 + 14 * ((k * 7 + (sx > 0) * 3) % 5)
        x = CX + sx * 15.0
        C.box((9, 9, h), (x, y, h / 2), BLDG[(k + (sx > 0)) % 4])
        for z in range(2, int(h) - 1, 3):
            C.box((0.06, 7.6, 0.9), (x - sx * 4.53, y, z + 0.5), WINL)
        if k % 2 == 0:
            C.box((0.1, 6.0, 3.5), (x - sx * 4.6, y, 6 + (k % 3) * 2.5), GLOWS[(k + (sx > 0)) % 4])
C.box((70, 9, 40), (CX, 60, 20), BLDG[1])                # skyline behind the tower
for z in range(3, 38, 3):
    C.box((60, 0.06, 0.9), (CX, 55.45, z), WINL)
# the tower
C.box((2.6, 2.6, TOP), (TW.x, TW.y, TOP / 2), DSTEEL)
for z in range(1, int(TOP), 2):
    C.box((2.7, 2.7, 0.12), (TW.x, TW.y, z), STEEL)
C.box((3.6, 3.6, 0.2), (TW.x, TW.y, TOP + 0.1), STEEL)
for sx, sy in ((-1, 0), (1, 0), (0, 1)):                 # railing, open at the front so the camera can see him
    if sy:
        C.box((3.6, 0.06, 0.9), (TW.x, TW.y + 1.77, TOP + 0.65), STEEL)
    else:
        C.box((0.06, 3.6, 0.9), (TW.x + sx * 1.77, TW.y, TOP + 0.65), STEEL)
C.box((0.12, 0.12, 4.5), (TW.x, TW.y + 1.2, TOP + 2.4), STEEL)  # the empty pole the ball should be sliding down
# countdown screen on the tower face
C.box((8, 0.3, 4.2), (TW.x, TW.y - 1.5, 9.0), INK)
C.box((7.6, 0.1, 3.8), (TW.x, TW.y - 1.66, 9.0), SCREEN)
# host stage
HSP = V(CX - 5.8, -9.0)
C.box((4.0, 3.0, 0.7), (HSP.x, HSP.y, 0.35), STAGE); C.box((4.0, 0.1, 0.12), (HSP.x, HSP.y - 1.5, 0.66), TRIM)
# hot dog cart and the cab
CARTP = V(CX + 6.5, 8.0); CABP = V(CX + 7.2, 15.0)
C.box((1.6, 0.9, 0.9), (CARTP.x, CARTP.y, 0.65), CART); C.cyl(0.22, 0.08, (CARTP.x - 0.55, CARTP.y - 0.45, 0.22), INK, seg=10, rot=(0, math.pi / 2, 0))
C.cyl(0.04, 1.4, (CARTP.x, CARTP.y, 1.8), STEEL, seg=6)
for k in range(8):
    C.box((0.95, 0.5, 0.06), (CARTP.x + 0.42 * math.cos(k * TAU / 8), CARTP.y + 0.42 * math.sin(k * TAU / 8), 2.45), UMB if k % 2 else UMB2, rz=k * TAU / 8)
C.box((1.9, 4.2, 0.8), (CABP.x, CABP.y, 0.65), TAXI); C.box((1.7, 2.2, 0.6), (CABP.x, CABP.y - 0.2, 1.35), TAXI)
C.box((1.72, 2.0, 0.42), (CABP.x, CABP.y - 0.2, 1.36), INK); C.box((0.6, 0.25, 0.22), (CABP.x, CABP.y - 0.2, 1.78), WHT)
for sx in (-1, 1):
    for sy in (-1.4, 1.4):
        C.cyl(0.33, 0.25, (CABP.x + sx * 0.95, CABP.y + sy, 0.33), INK, seg=10, rot=(0, math.pi / 2, 0))
CITY = C.done()
OPEN = text3d("HAPPY NEW YEAR", 0.9, GLOWS[2], None, (CX, 55.3, 12), (math.pi / 2, 0, 0)); OPEN.rotation_euler = (math.pi / 2, 0, 0)
CLOCK = text3d("0:10", 2.4, GLOWS[3], None, (TW.x, TW.y - 1.75, 8.1), (math.pi / 2, 0, 0)); CLOCK.rotation_euler = (math.pi / 2, 0, 0)
CLOCK.location = (TW.x, TW.y - 1.75, 8.1)


def crowd():
    items = []
    for k in range(900):
        x = CX + random.uniform(-7.6, 7.6); y = random.uniform(-14, 19)
        if (x - HSP.x) ** 2 / 9 + (y - HSP.y) ** 2 / 6 < 1.4 or (abs(x - CARTP.x) < 1.5 and abs(y - CARTP.y) < 1.2) or (abs(x - CABP.x) < 1.6 and abs(y - CABP.y) < 2.8):
            continue
        if abs(x - (CX - 1.5)) < 1.3 and y < -3:           # an aisle for the camera
            continue
        R = Matrix.Rotation(-math.atan2(TW.x - x, TW.y - y) + random.uniform(-0.3, 0.3), 4, "Z")
        items.append((random.choice(WD._fan_body), Matrix.Translation((x, y, -0.48)) @ R))
        items.append((random.choice(WD._fan_head), Matrix.Translation((x, y, -0.04)) @ R))
    return merge_instances("crowd", items)


CROWD = crowd(); CROWD.visible_shadow = False

# ---------------------------------------------------------------- the New Jersey yard (x around NX)
NX = -600.0
NJ = STR.Batch("nj")
NJ.box((60, 60, 0.1), (NX, 0, -0.05), GRASS)
NJ.box((60, 5, 0.06), (NX, -8, 0.0), ASPH)
NJ.box((8, 6, 4.2), (NX, 7, 2.1), HOUSE)
NJ.box((8.6, 3.6, 0.3), (NX, 5.4, 4.9), ROOF, rx=0.55); NJ.box((8.6, 3.6, 0.3), (NX, 8.6, 4.9), ROOF, rx=-0.55)
NJ.box((1.1, 0.1, 2.1), (NX - 1.0, 3.95, 1.05), DOOR)
for x in (-3, 2.5):
    NJ.box((1.4, 0.08, 1.1), (NX + x, 3.96, 2.2), WINL)
for k in range(-2, 3):
    if k:
        NJ.box((7, 5.5, 3.6), (NX + k * 13, 9, 1.8), HOUSE); NJ.box((7.6, 3.2, 0.3), (NX + k * 13, 7.6, 4.2), ROOF, rx=0.55)
        NJ.box((1.2, 0.08, 1.0), (NX + k * 13, 6.21, 2.0), WINL)
TRASHP = V(NX + 2.4, 2.2)
NJ.cyl(0.4, 1.0, (TRASHP.x, TRASHP.y, 0.5), TRASH, seg=10); NJ.cyl(0.44, 0.08, (TRASHP.x, TRASHP.y, 1.02), TRASH, seg=10)
NJ.box((0.08, 0.08, 2.0), (NX - 5.5, -4.6, 1.0), STEEL); NJ.box((2.8, 0.08, 1.0), (NX - 5.5, -4.6, 2.2), SIGNG)
NJ.box((0.05, 0.05, 0.8), (NX + 3.6, -2.4, 0.4), STEEL); NJ.box((1.3, 0.05, 0.6), (NX + 3.6, -2.4, 0.9), WHT)
NJYARD = NJ.done()
NJS = text3d("NEW JERSEY", 0.32, WHT, None, (NX - 5.5, -4.66, 2.12), (math.pi / 2, 0, 0)); NJS.rotation_euler = (math.pi / 2, 0, 0); NJS.location = (NX - 5.5, -4.66, 2.12)
LAWN = text3d("2027", 0.32, INK, None, (NX + 3.6, -2.45, 0.8), (math.pi / 2, 0, 0)); LAWN.rotation_euler = (math.pi / 2, 0, 0); LAWN.location = (NX + 3.6, -2.45, 0.8)
LAWN.hide_render = True

# ---------------------------------------------------------------- props
BALL = ico("nyball", 0.3, (0, -3000, -500), BALLG, None, 2); BALL.visible_shadow = False
SPARK = [ico(f"spk{k}", 0.06, (0, -3000, -500), GLOWS[k % 4], None, 1) for k in range(40)]
for o in SPARK:
    o.visible_shadow = False
DEBRIS = []
for k in range(10):                                       # hot dogs and buns flying out of the cart
    b = STR.Batch(f"deb{k}"); b.cyl(0.04, 0.22, (0, 0, 0), UMB if k % 2 else UMB2, seg=6, rot=(0, math.pi / 2, 0)); DEBRIS.append(b.done())
MIC = STR.Batch("mic"); MIC.cyl(0.022, 0.2, (0, 0, -0.08), INK, seg=8); MIC.ico(0.045, (0, 0, -0.2), STEEL); MIC = MIC.done()
PROPS = [BALL, *SPARK, *DEBRIS, MIC]
PARK = V(0, -3000, -500)

# ================================================================ cast
FACES = ("neutral", "determined", "shocked", "hyped", "smug", "sad", "scared", "stern", "flop", "bored", "stare")
SK = [(0.36, 0.23, 0.15), (0.93, 0.77, 0.64), (0.6, 0.42, 0.3), (0.45, 0.3, 0.2), (0.9, 0.73, 0.6), (0.75, 0.55, 0.4)]


def BG(name, h, kit, look):
    g = Goof(name, h, kit, look, faces=FACES); blockify(g, kit, look); g.build = look.get("build", 1.0)
    return g


def coat(col, pants=(0.18, 0.18, 0.22), **k):
    return dict(jersey=col, trim=WHT_, sleeves=True, pants=pants, shoes=BLK, **k)


PUN = BG("punter", 1.82, dict(jersey=TEAL, trim=ORNG, pants=WHT_, shoes=WHT_, sleeves=True, number=4), dict(skin=SK[3], hair=(0.06, 0.05, 0.04), hair_style="buzz", build=0.95))
HOST = BG("host", 1.8, coat((0.55, 0.1, 0.15)), dict(skin=SK[1], hair=(0.15, 0.1, 0.06), hair_style="short", build=1.05))
FN = [BG("fan0", 1.75, coat((0.98, 0.78, 0.15), (0.13, 0.24, 0.5)), dict(skin=SK[2], hair=(0.05, 0.04, 0.04), hair_style="afro", build=1.0)),
      BG("fan1", 1.82, coat((0.25, 0.65, 0.35), (0.13, 0.24, 0.5)), dict(skin=SK[1], hair=(0.75, 0.6, 0.3), hair_style="flat", build=1.3, beard=(0.6, 0.45, 0.2))),
      BG("fan2", 1.7, coat((0.9, 0.35, 0.6), (0.13, 0.24, 0.5)), dict(skin=SK[5], hair=(0.1, 0.06, 0.04), hair_style="ponytail", female=True, build=0.95))]
DAD = BG("dad", 1.8, coat((0.35, 0.18, 0.45), (0.55, 0.15, 0.15)), dict(skin=SK[4], hair=(0.4, 0.3, 0.2), hair_style="short", build=1.4, glasses=True))
NB = [BG("nb0", 1.72, coat((0.2, 0.45, 0.75), (0.3, 0.3, 0.32)), dict(skin=SK[0], hair=(0.05, 0.04, 0.04), hair_style="buzz", build=1.1)),
      BG("nb1", 1.66, coat((0.85, 0.55, 0.2), (0.3, 0.25, 0.35)), dict(skin=SK[1], hair=(0.6, 0.4, 0.2), hair_style="bun", female=True, build=1.0))]
PEOPLE = [PUN, HOST, *FN, DAD, *NB]
WD.settle()


def attach(o, g, side="R", off=(0, 0, 0), rot=(0, 0, 0)):
    o.parent = g.limbs[side]["hand"]; o.matrix_parent_inverse.identity(); o.location = off; o.rotation_euler = rot


def reset():
    for p in PEOPLE:
        p.root.location = PARK; p.root.rotation_euler = (0, 0, 0); p.lying = False
    for o in PROPS:
        o.parent = None; o.matrix_parent_inverse.identity(); o.location = PARK; o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1)
    LAWN.hide_render = True


def stand(g, t, x, y, face, ex, clip=MC.IDLE, amp=0.6, z=0.0, **k):
    g.set_face(ex); MC.act(g, clip, t, x, y, face, amp=amp, **k); g.root.location.z = z


def head(g, dz=0.0):
    return V(g.root.location.x, g.root.location.y, g.root.location.z + 1.38 * g.s + dz)


def at(p, face, dist, side, z):
    a = math.radians(face); f = V(math.sin(a), math.cos(a)); r = V(math.cos(a), -math.sin(a))
    q = p + f * dist + r * side
    return (q.x, q.y, z)


def mir(h):
    return tuple((-a, b, c) for a, b, c in h)


CHEER = ((0.35, 0.35, 0.85), (0.05, 0.15, 1.0))
HANDS_HEAD = ((0.6, 0.2, 0.75), (-0.5, 0.1, 0.85))
SHRUG = ((0.55, 0.25, -0.8), (0.4, 0.75, 0.5))
MIC_HOLD = ((0.0, 0.75, -0.65), (0.0, 0.55, 0.85))

# ================================================================ timing marks
T_punt = W("00_hook", "punt"); T_ten = W("01_host", "ten"); T_tower = W("01_host", "tower"); T_high = W("01_punter", "high")
T_3, T_2, T_1 = W("02_count", "three"), W("02_count", "two"), W("02_count", "one")
T_shank = W("02_shank", "shanks"); T_side = W("02_shank", "sideways")
T_cart = W("03_path", "cart"); T_cab = W("03_path", "cab"); T_all = W("03_path", "all"); T_jersey = W("03_path", "jersey")
T_drop = W("04_host", "dropping"); T_forever = W("05_stuck", "forever"); T_bad = W("06_punter", "bad")
T_finds = W("07_dad", "finds"); T_trash = W("07_dad", "trash"); T_yells = W("07_dad", "yells"); T_ahead = W("08_end", "ahead")
T_kick = T_shank - 0.15
PUNP = V(TW.x, TW.y - 0.6)
FOOT = V(TW.x + 0.55, TW.y - 0.1, TOP + 0.85)
P_CART = V(CARTP.x, CARTP.y, 1.3); P_CAB = V(CABP.x, CABP.y - 0.2, 1.9); P_AWAY = V(CX + 70, 30, 30)
WHIPS = [T_all - 0.05]


def arc(p0, p1, u, h):
    return p0.lerp(p1, u) + V(0, 0, h * 4 * u * (1 - u))


def ball_city(t):
    """after the kick: sideways off the tower, into the cart, off the cab roof, gone over the rooftops"""
    if t < T_kick:
        return None
    if t < T_cart:
        return arc(FOOT, P_CART, CO.ease((t - T_kick) / (T_cart - T_kick)) ** 1.15, 3.0)
    if t < T_cab:
        return arc(P_CART, P_CAB, (t - T_cart) / (T_cab - T_cart), 3.5)
    return arc(P_CAB, P_AWAY, min(1.0, (t - T_cab) / 1.6) ** 1.3, 18.0)


def kick(t, ex):
    """no punt clip: idle body, ball dropped from both hands, one clean right leg swing (sideways shank)"""
    a = t - T_kick
    hold_ = {"L": ((0.1, 0.6, -0.8), (0.35, 0.9, 0.1)), "R": ((-0.1, 0.6, -0.8), (-0.35, 0.9, 0.1))}
    out = {"L": ((-0.75, 0.35, -0.55), (-0.7, 0.6, -0.1)), "R": ((0.75, 0.35, -0.55), (0.7, 0.6, -0.1))}
    u = CO.ramp(a, -0.32, -0.1)
    stand(PUN, t, PUNP.x, PUNP.y, 180, ex, hold={s: tuple(V(*p).lerp(V(*q), u) for p, q in zip(hold_[s], out[s])) for s in "LR"}, amp=0.4, z=TOP + 0.2)
    th = -42 * CO.ramp(a, -0.34, -0.14) + 142 * CO.ramp(a, -0.14, 0.1) - 100 * CO.ramp(a, 0.35, 0.85)
    kn = -55 * CO.ramp(a, -0.34, -0.14) + 55 * CO.ramp(a, -0.12, 0.02)
    PUN.limbs["R"]["hp"].rotation_euler = (math.radians(th), 0, math.radians(25 * CO.ramp(a, -0.14, 0.1)))
    PUN.limbs["R"]["kn"].rotation_euler = (math.radians(kn), 0, 0)
    WD.settle(); bpy.context.view_layer.update()
    hs = [PUN.limbs[s]["hand"].matrix_world.translation for s in "LR"]; h = (hs[0] + hs[1]) / 2 + V(0, -0.15, 0.05)
    if a < -0.3:
        BALL.location = h
    elif a < 0:
        BALL.location = h.lerp(FOOT, ((a + 0.3) / 0.3) ** 1.6)
    else:
        BALL.location = ball_city(t)


def clock_text(t):
    if t < T_ten:
        return "0:12"
    if t < T_3:
        return f"0:{max(4, 10 - int((t - T_ten) / ((T_3 - T_ten) / 6))):02d}"
    if t < T_2:
        return "3"
    if t < T_1:
        return "2"
    if t < T_shank:
        return "1"
    if t < LS["05_stuck"]:
        return "0:01"
    return "2026"


def plaza(t, ex="hyped", cheer=False, react=None):
    """the three hero fans near the stage"""
    spots = [V(CX - 3.2, -7.6), V(CX - 2.2, -9.4), V(CX - 3.9, -10.6)]
    for k, (g, p) in enumerate(zip(FN, spots)):
        e = react or ex
        hold = {"R": CHEER, "L": mir(CHEER)} if cheer else ({"R": HANDS_HEAD, "L": mir(HANDS_HEAD)} if react == "shocked" else None)
        stand(g, t + k * 0.7, p.x, p.y, face_to(p, TW) if not react else face_to(p, HSP), e, MC.YES if cheer else MC.IDLE, 0.8, hold=hold)


def host(t, ex, clip=MC.TALK, hold=None):
    h = {"L": MIC_HOLD}
    if hold:
        h.update(hold)
    stand(HOST, t, HSP.x, HSP.y, 25, ex, clip, 0.7, z=0.7, hold=h); attach(MIC, HOST, "L", (0, 0.05, 0.02), rot=(math.radians(-70), 0, 0))


def sparks(t, t0, center, n=40, size=6.0):
    a = t - t0
    if a < 0 or a > 2.2:
        return
    rr = random.Random(int(t0 * 100))
    for k, o in enumerate(SPARK[:n]):
        d = V(rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-0.6, 1)).normalized()
        o.location = center + d * size * min(1, a / 0.6) - V(0, 0, 1.5 * a * a)
        o.scale = (max(0.05, 1 - a / 2.2),) * 3


# ================================================================ shots
def s00_hook(t):
    """down in the crowd, looking up at the tower: the ball sits where the ball should be"""
    plaza(t, "hyped"); BALL.location = V(TW.x, TW.y + 1.2, TOP + 4.6)
    c = CO.Op((CX - 1.5, -12.5, 1.7), (TW.x, TW.y, 11.0), 26, t, 1).crane(0, T_punt, 2.5).push(0, LE["00_hook"], 0.18)
    return c.punch(T_punt, 1.25, 0.2)


def s01_host(t):
    a = LS["01_host"]; host(t, "hyped"); plaza(t, "hyped"); BALL.location = V(TW.x, TW.y + 1.2, TOP + 4.6)
    c = CO.Op(at(HSP, 25, 2.6, 0.5, 2.35), tuple(head(HOST)), 30, t, 2).push(a, a + 2.5, 0.15).orbit(a, a + 3, -10)
    return c.punch(T_tower, 1.2, 0.2)


def s01_punter(t):
    """on top of the tower, then the camera drops its eyes to show how far down it is"""
    a = LS["01_punter"]
    stand(PUN, t, PUNP.x, PUNP.y, 180, "scared", amp=0.5, z=TOP + 0.2, hold={"L": ((0.1, 0.6, -0.8), (0.35, 0.9, 0.1)), "R": ((-0.1, 0.6, -0.8), (-0.35, 0.9, 0.1))})
    WD.settle(); bpy.context.view_layer.update()
    hs = [PUN.limbs[s]["hand"].matrix_world.translation for s in "LR"]; BALL.location = (hs[0] + hs[1]) / 2 + V(0, -0.15, 0.05)
    c = CO.Op((PUNP.x + 1.1, PUNP.y - 2.6, TOP + 1.95), tuple(head(PUN)), 30, t, 3)
    return c.refocus(T_high - 0.35, T_high + 0.45, (TW.x - 2, TW.y - 22, 0.0), lens=22).push(a, T_high, 0.12)


def s02_count(t):
    plaza(t, "hyped", cheer=True)
    stand(PUN, t, PUNP.x, PUNP.y, 180, "scared", amp=0.4, z=TOP + 0.2)
    BALL.location = PARK
    c = CO.Op((CX - 1.6, -6.5, 1.6), (TW.x, TW.y - 1.6, 9.3), 24, t, 4)
    c.punch(T_3, 1.08, 0.12, 0.2, 0.15).punch(T_2, 1.16, 0.12, 0.2, 0.15)
    return c.punch(T_1, 1.3, 0.14, 0.4)


def s02_shank(t):
    kick(t, "determined" if t < T_kick + 0.2 else "shocked")
    a = LS["02_shank"]
    if t < T_kick + 0.35:
        c = CO.Op((PUNP.x - 3.4, PUNP.y - 3.2, TOP + 1.3), (PUNP.x, PUNP.y, TOP + 1.0), 28, t, 5).push(a, T_kick, 0.2)
        return c.jolt(T_kick, 0.7)
    b = BALL.location.copy()
    return CO.Op((PUNP.x - 2.0, PUNP.y - 4.5, TOP + 2.0), tuple(b), 26, t, 5).pull(T_kick + 0.35, LE["02_shank"], 0.3)


def s03_path(t):
    plaza(t, "shocked")
    stand(PUN, t, PUNP.x, PUNP.y, 180, "shocked", amp=0.4, z=TOP + 0.2, hold={"R": HANDS_HEAD, "L": mir(HANDS_HEAD)})
    b = ball_city(t); BALL.location = b
    sparks(t, T_cart, P_CART, 20, 3.0)
    for k, o in enumerate(DEBRIS):                     # the cart explodes into hot dogs
        a = t - T_cart
        if a > 0:
            d = V(math.cos(k * 0.63), math.sin(k * 0.63), 0.0)
            o.location = P_CART + d * 2.2 * a + V(0, 0, 3.2 * a - 4.9 * a * a + 0.3); o.rotation_euler = (a * 9 + k, a * 6, 0)
            if o.location.z < 0.05:
                o.location.z = 0.05
    if t < T_cart - 0.6:
        c = CO.Op((CX + 1.0, 2.0, 4.0), tuple(b), 28, t, 6)
    elif t < (T_cart + T_cab) / 2:
        c = CO.Op((CX + 2.4, 4.0, 2.2), tuple(b), 24, t, 7).jolt(T_cart, 1.0)
    elif t < T_cab + 0.6:
        c = CO.Op((CX + 3.6, 10.5, 1.8), tuple(b), 26, t, 17).jolt(T_cab, 0.8)
    else:
        c = CO.Op((CX + 5.0, 10.0, 2.0), tuple(b), 22, t, 8)
    return c.whip_out(WHIPS[0], +1)


def s03_jersey(t):
    """New Jersey: the sign, then the ball screams in from the sky and craters the lawn"""
    land = T_jersey + 0.35
    if t < land:
        BALL.location = V(NX + 0.5, 0.2, 0.3).lerp(V(NX - 40, -30, 40), 1 - (t - (T_all)) / (land - T_all)) if t > T_all else PARK
    else:
        BALL.location = V(NX + 0.5, 0.2, 0.3)
    sparks(t, land, V(NX + 0.5, 0.2, 0.3), 24, 2.0)
    c = CO.Op((NX - 3.0, -10.5, 1.5), (NX - 4.0, -4.6, 2.0), 26, t, 9).whip_in(WHIPS[0], +1)
    return c.refocus(land - 0.5, land + 0.2, (NX + 0.5, 0.2, 0.4), lens=24).jolt(land, 0.9)


def s03_s(t):
    """the one streamer-cam moment: the stage loses its mind"""
    a = LS["03_s"]
    host(t, "shocked", MC.IDLE, {"R": HANDS_HEAD}); plaza(t, react="shocked")
    c = CO.Op(at(HSP, 25, 3.4, -1.4, 2.0), tuple(head(HOST, -0.1)), 26, t, 10)
    return c.streamer(a, LE["03_s"] + 0.1).punch(a + 0.15, 1.15, 0.12)


def s04_host(t):
    a = LS["04_host"]
    host(t, "scared" if t < T_drop - 0.6 else "flop", MC.TALK if t < T_drop - 0.6 else MC.IDLE)
    plaza(t, "sad")
    c = CO.Op(at(HSP, 25, 2.2, 0.4, 2.3), tuple(head(HOST)), 34, t, 11).push(a, LE["04_host"], 0.2)
    return c.punch(T_drop, 1.25, 0.6, 1.0)


def s05_stuck(t):
    plaza(t, "sad"); stand(PUN, t, PUNP.x, PUNP.y, 180, "sad", amp=0.4, z=TOP + 0.2)
    a = LS["05_stuck"]
    c = CO.Op((CX - 1.5, -11.0, 2.2), (TW.x, TW.y - 1.6, 8.8), 24, t, 12).push(a, LE["05_stuck"], 0.2)
    return c.punch(T_forever, 1.3, 0.25, 1.0)


def s06_punter(t):
    a = LS["06_punter"]
    stand(PUN, t, PUNP.x, PUNP.y, 180, "sad" if t < T_bad - 0.2 else "smug", amp=0.5, z=TOP + 0.2, hold={"R": SHRUG, "L": mir(SHRUG)})
    c = CO.Op((PUNP.x - 0.9, PUNP.y - 2.3, TOP + 1.75), tuple(head(PUN)), 34, t, 13).orbit(a, LE["06_punter"] + 0.4, 12)
    return c.punch(T_bad, 1.18, 0.15)


DOORP = V(NX - 1.0, 3.3)


def s07_dad(t):
    """dad walks out, picks up the glowing ball, bins it, celebrates the new year"""
    a = LS["07_dad"]; ball = V(NX + 0.5, 0.2, 0.3)
    stop = ball + V(0, 0.6)
    if t < T_finds - 0.1:
        u = CO.ramp(t, a, T_finds - 0.1); p = DOORP.lerp(stop, u)
        stand(DAD, t, p.x, p.y, face_to(DOORP, stop), "stare", MC.WALK, 1.0); BALL.location = ball
    elif t < T_trash - 0.9:
        stand(DAD, t, stop.x, stop.y, 180, "stare", MC.PICK, 1.0, clip_t=None) if False else None
        DAD.set_face("stare"); MC.act(DAD, MC.PICK, t - T_finds + 0.1, stop.x, stop.y, 180)
        if t - T_finds > 0.55:
            attach(BALL, DAD, "R", (0, 0, -0.05))
        else:
            BALL.location = ball
    elif t < T_trash + 0.5:
        p2 = TRASHP + V(-0.95, 0.0)
        u = CO.ramp(t, T_trash - 0.9, T_trash - 0.35); p = stop.lerp(p2, u)
        if t < T_trash - 0.35:
            DAD.set_face("stare"); MC.act(DAD, MC.WALK, t, p.x, p.y, face_to(stop, p2), hold={"R": ((0.25, 0.7, -0.6), (0.1, 0.9, 0.2))}); attach(BALL, DAD, "R", (0, 0, -0.05))
        else:
            DAD.set_face("smug"); MC.act(DAD, MC.THROW, t - (T_trash - 0.35), p2.x, p2.y, 90, amp=0.7)
            k = CO.ramp(t, T_trash - 0.05, T_trash + 0.25)
            BALL.location = V(TRASHP.x - 0.6, TRASHP.y, 1.9).lerp(V(TRASHP.x, TRASHP.y, 0.8), k) + V(0, 0, 0.6 * math.sin(k * math.pi))
    else:
        p2 = TRASHP + V(-0.95, 0.0)
        stand(DAD, t, p2.x, p2.y, 180, "hyped", MC.YES, 1.0, hold={"R": CHEER, "L": mir(CHEER)})
    if t >= T_yells:
        LAWN.hide_render = False
    if t < T_trash - 0.9:
        c = CO.Op((NX + 3.6, -4.8, 1.6), (NX, 0.8, 1.0), 26, t, 14).push(a, T_trash, 0.25).orbit(a, T_trash, -14)
    else:
        c = CO.Op((NX + 0.2, -2.2, 1.6), (TRASHP.x - 0.6, TRASHP.y, 1.2), 28, t, 15).punch(T_trash, 1.2, 0.15)
    return c


def s08_end(t):
    """the whole street partying under fireworks, one year ahead of everybody"""
    a = LS["08_end"]; LAWN.hide_render = False
    p2 = TRASHP + V(-0.95, 0.0)
    stand(DAD, t, p2.x, p2.y, 180, "hyped", MC.DANCE, 1.0)
    for k, g in enumerate(NB):
        p = V(NX - 2.6 + 1.6 * k, -0.6 - 0.6 * k)
        stand(g, t + k, p.x, p.y, 200 - 40 * k, "hyped", MC.YES if k else MC.DANCE, 0.9, hold={"R": CHEER} if k else None)
    for j in range(3):
        sparks(t, a + 0.2 + j * 0.7, V(NX - 6 + j * 6, 10 + j * 2, 12 + j * 2), 13, 4.5)
    c = CO.Op((NX + 1.0, -7.5, 1.6), (NX - 0.5, 1.0, 1.4), 24, t, 16).crane(a, DUR, 3.2).pull(a, DUR, 0.25)
    return c.punch(T_ahead, 1.15, 0.2)


E_ = 0.1
SHOTS_ = [("s00_hook", None, s00_hook), ("s01_host", LS["01_host"] - E_, s01_host), ("s01_punter", LS["01_punter"] - E_, s01_punter),
          ("s02_count", LS["02_count"] - E_, s02_count), ("s02_shank", LS["02_shank"] - E_, s02_shank), ("s03_path", LS["03_path"] - E_, s03_path),
          ("s03_jersey", WHIPS[0], s03_jersey), ("s03_s", LS["03_s"] - E_, s03_s), ("s04_host", LS["04_host"] - E_, s04_host),
          ("s05_stuck", LS["05_stuck"] - E_, s05_stuck), ("s06_punter", LS["06_punter"] - E_, s06_punter), ("s07_dad", LS["07_dad"] - E_, s07_dad),
          ("s08_end", LS["08_end"] - E_, s08_end)]


def shot(fn):
    def f(t):
        reset(); CLOCK.data.body = clock_text(t); c = fn(t); WD.settle(); c.shoot()
    return f


_st = [0.0 if s is None else s for n, s, f in SHOTS_]
SHOTS = [(n, _st[i], _st[i + 1] if i + 1 < len(_st) else DUR, shot(f), False) for i, (n, s, f) in enumerate(SHOTS_)]
json.dump([[n, a, b] for n, a, b, f, s in SHOTS], open(os.path.join(HERE, "shots.json"), "w"))
json.dump(dict(whips=WHIPS, kick=T_kick, cart=T_cart, cab=T_cab, jersey=T_jersey, land=T_jersey + 0.35, forever=T_forever, trash=T_trash, yells=T_yells, ahead=T_ahead, punt=T_punt),
          open(os.path.join(HERE, "marks.json"), "w"))


# ================================================================ checks
def each(step):
    for n, a, b, f, s in SHOTS:
        t = a + 0.02
        while t < b:
            f(t); bpy.context.view_layer.update(); yield n, t
            t += step


def audit(step=0.15):
    probs = {}
    for n, t in each(step):
        live = [p for p in PEOPLE if p.root.location.z > -100]
        for pr in MC.check(live, [(V(HSP.x, HSP.y, 0.35), V(2.0, 1.5, 0.35))] if False else []):
            probs.setdefault(f"{n}: {pr}", []).append(round(t, 2))
        for i, p in enumerate(live):
            for q in live[i + 1:]:
                d = (p.hips.matrix_world.translation - q.hips.matrix_world.translation).to_2d().length
                if d < 0.32 * (p.s * p.build + q.s * q.build):
                    probs.setdefault(f"{n}: {p.root.name}/{q.root.name} too close", []).append(round(t, 2))
        for nm in CO.crowding(live, 0.75):
            probs.setdefault(f"{n}: lens crowded by {nm}", []).append(round(t, 2))
    for pr, ts in sorted(probs.items(), key=lambda x: -len(x[1])):
        print("CLIP", pr, "x", len(ts), ts[:5], flush=True)
    print("audit done", len(probs), "problems", flush=True)


LEAD = {"s01_host": [HOST], "s01_punter": [PUN], "s02_shank": [PUN], "s03_s": [HOST], "s04_host": [HOST], "s06_punter": [PUN], "s07_dad": [DAD], "s08_end": [DAD]}


def faces(step=0.3):
    bad = {}
    for n, t in each(step):
        r = CO.faces([p for p in LEAD.get(n, []) if p.root.location.z > -100])
        for k, v in r.items():
            if v != "ok":
                bad.setdefault((n, k, v), []).append(round(t, 2))
    for k, ts in bad.items():
        print("FACE", *k, "x", len(ts), ts[:8], flush=True)
    print("faces done", flush=True)


if __name__ == "__main__":
    if "audit" in sys.argv or "faces" in sys.argv:
        if "audit" in sys.argv: audit()
        if "faces" in sys.argv: faces()
    else:
        run(SHOTS, DUR)
