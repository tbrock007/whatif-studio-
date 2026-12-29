"""Ep83: What if every punt put a drunk fan in the game? A starter goes up to section 340, a drunk comes down.
Mocap cast (kit/mocap_ual.py) filmed with the camera operator (kit/camop.py). Made-up teams, no logos, nobody sits.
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
DUR = TM[-1]["end"] + 0.35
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


# ================================================================ world
WHT_, BLK = (0.97, 0.97, 0.97), (0.05, 0.05, 0.06)
RED, CREAM = (0.85, 0.16, 0.1), (0.98, 0.9, 0.7)          # home team
SKY, NAVY = (0.2, 0.55, 0.95), (0.05, 0.09, 0.3)          # other team
WD.CAM.data.clip_end = 4000
_before = set(bpy.data.objects)
build_field(endzone=RED, crowd_cols=[RED, CREAM, SKY, NAVY, WHT_, (0.3, 0.3, 0.32)])
for _o in [o for o in bpy.data.objects if o not in _before and o.type == "MESH" and o.data.materials and o.data.materials[0] and o.data.materials[0].name.split(".")[0] in ("slab_stand", "slab_wall")]:
    bpy.data.objects.remove(_o, do_unlink=True)            # the kit's stands would sit across the tunnel mouth: this episode has its own bowl
BALL = make_football()
random.seed(83)
SY0, SY1 = -4.2, 4.4                                       # section 340 along y (home sideline, x > 0)
RY0, RY1 = 5.2, 9.0                                        # the ramp beside it


def row(r):
    """x and floor height of a row on the home side"""
    return HW + 9 + r * 0.9, 0.75 + r * 0.55


def ramp_z(x):
    return max(0.0, (x - HW - 8.55) * 0.6111 + 0.75)


def fans():
    items = []

    def fan(x, y, z, fx, fy):
        R = Matrix.Rotation(-math.atan2(fx, fy), 4, "Z")
        items.append((random.choice(WD._fan_body), Matrix.Translation((x, y, z)) @ R))
        items.append((random.choice(WD._fan_head), Matrix.Translation((x, y, z + 0.44)) @ R))
    for sgn in (-1, 1):
        for r in range(12):
            y = -(GL + EZ) - 4
            while y < GL + EZ + 4:
                clear = sgn > 0 and ((SY0 - 0.6 < y < SY1 + 0.6 and r < 5) or RY0 - 0.6 < y < RY1 + 0.6)
                if random.random() < 0.6 and not clear:
                    fan(sgn * (HW + 9 + r * 0.9), y, 1.0 + r * 0.55, -sgn, 0)
                y += 0.8
            x = -HW - 6
            while x < HW + 6:
                if random.random() < 0.6:
                    fan(x, sgn * (GL + EZ + 9 + r * 0.9), 3.3 + r * 0.55, 0, -sgn)
                x += 0.8
    return merge_instances("crowd", items)


CROWD = fans(); CROWD.visible_shadow = False
SC = bpy.context.scene
wn = SC.world.node_tree.nodes["Background"]
wn.inputs[0].default_value = (0.36, 0.5, 0.85, 1); wn.inputs[1].default_value = 0.6

WALL = M("bowlwall", (0.05, 0.12, 0.32)); STEP = M("step", (0.2, 0.22, 0.29)); INK = M("ink", (0.02, 0.02, 0.025)); WHT = M("white", WHT_)
STEEL = M("steel", (0.6, 0.62, 0.66)); LEATH = M("leath", (0.45, 0.24, 0.1)); RAMP = M("ramp", (0.42, 0.44, 0.5))
SKYM, NAVM, REDM, CREAMM = M("sky", SKY), M("navy", NAVY), M("redm", RED), M("creamm", CREAM)
BEER, FOAM = M("beer", (0.95, 0.6, 0.08)), M("foam", (1.0, 0.97, 0.88)); CHIP, CHEESE = M("chip", (0.95, 0.72, 0.25)), M("cheese", (1.0, 0.5, 0.02))

B = STR.Batch("bowl"); YL = GL + EZ + 10
B.box((2 * HW + 60, 2 * (GL + EZ) + 60, 0.1), (0, 0, -0.075), M("apron", (0.035, 0.22, 0.045)))
B.box((0.3, 2 * YL, 1.1), (-(HW + 8), 0, 0.55), WALL)
WALLS = []
for y0, y1 in ((-YL, RY0), (RY1, YL)):                     # home wall, open at the ramp
    B.box((0.3, y1 - y0, 1.1), (HW + 8, (y0 + y1) / 2, 0.55), WALL); WALLS.append((V(HW + 8, (y0 + y1) / 2, 0.55), V(0.15, (y1 - y0) / 2, 0.55)))
B.box((0.34, SY1 - SY0, 0.12), (HW + 8, (SY0 + SY1) / 2, 1.1), CREAMM)
for sgn in (-1, 1):
    for r in range(12):
        B.box((0.9, 2 * YL, 0.5 + r * 0.55), (sgn * (HW + 9 + r * 0.9), 0, (0.5 + r * 0.55) / 2 + 0.25), STEP)
        B.box((2 * HW + 14, 0.9, 0.55), (0, sgn * (GL + EZ + 9 + r * 0.9), 3.0 + r * 0.55), STEP)
    B.box((2 * HW + 16, 0.4, 3.3), (0, sgn * (GL + EZ + 8), 1.65), WALL)
rl = 12.6; ra = math.atan(0.6111); rx0 = HW + 7.32
B.box((RY1 - RY0, rl, 0.1), (rx0 + rl / 2 * math.cos(ra) + 0.05 * math.sin(ra), (RY0 + RY1) / 2, rl / 2 * math.sin(ra) - 0.05 * math.cos(ra)), RAMP, rz=-math.pi / 2, rx=ra)
for y in (RY0 + 0.05, RY1 - 0.05):
    B.box((0.1, rl, 0.35), (rx0 + rl / 2 * math.cos(ra), y, rl / 2 * math.sin(ra) + 0.15), CREAMM, rz=-math.pi / 2, rx=ra)
for k in (-2, -1, 0, 1, 2):
    B.box((0.45, 3.2, 0.08), (-(HW + 6.6), k * 4.0, 0.48), SKYM)
    for q in (-1.3, 1.3):
        B.box((0.35, 0.08, 0.46), (-(HW + 6.6), k * 4.0 + q, 0.23), STEEL)
BOWL = B.done()
sg = text3d("SECTION 340", 0.62, CREAMM, BOWL, (HW + 7.83, 0.1, 0.55), (math.pi / 2, 0, -math.pi / 2)); sg.matrix_parent_inverse.identity()

# ================================================================ cast
FACES = ("neutral", "determined", "shocked", "hyped", "smug", "sad", "scared", "stern", "flop", "bored", "stare")
SK = [(0.36, 0.23, 0.15), (0.93, 0.77, 0.64), (0.6, 0.42, 0.3), (0.45, 0.3, 0.2), (0.9, 0.73, 0.6), (0.75, 0.55, 0.4)]


def BG(name, h, kit, look):
    g = Goof(name, h, kit, look, faces=FACES); blockify(g, kit, look); g.build = look.get("build", 1.0)
    return g


def team(n, j, t, s, **k):
    return dict(jersey=j, trim=t, pants=s, shoes=WHT_, sleeves=True, number=n, **k)


JEANS = (0.13, 0.24, 0.5)


def fan_kit(shirt, trim=WHT_, sleeves=True, **k):
    return dict(jersey=shirt, trim=trim, pants=JEANS, shoes=(0.9, 0.9, 0.88), sleeves=sleeves, **k)


QBL = dict(skin=SK[1], hair=(0.55, 0.32, 0.12), hair_style="short", build=1.0)
QB = BG("qb", 1.86, team(12, RED, CREAM, CREAM), QBL)
QBD = BG("qbd", 1.86, dict(jersey=RED, trim=CREAM, pants=CREAM, shoes=WHT_, sleeves=False, number=12, headband=CREAM), QBL)
DON = BG("donny", 1.9, fan_kit(CREAM, RED), dict(skin=SK[4], hair=(0.3, 0.14, 0.05), hair_style="short", build=1.5, visor=RED, beard=(0.34, 0.16, 0.06)))
FN = [BG("fan0", 1.75, fan_kit((0.98, 0.78, 0.15)), dict(skin=SK[2], hair=(0.05, 0.04, 0.04), hair_style="afro", build=1.0)),
      BG("fan1", 1.8, fan_kit((0.25, 0.65, 0.35), sleeves=False), dict(skin=SK[1], hair=(0.75, 0.6, 0.3), hair_style="flat", build=1.3, beard=(0.6, 0.45, 0.2))),
      BG("fan2", 1.7, fan_kit((0.9, 0.35, 0.6)), dict(skin=SK[5], hair=(0.1, 0.06, 0.04), hair_style="ponytail", female=True, build=0.95)),
      BG("fan3", 1.95, fan_kit((0.45, 0.25, 0.7)), dict(skin=SK[0], hair=(0.05, 0.04, 0.04), hair_style="buzz", build=1.15, glasses=True))]
GRAN = BG("gran", 1.6, fan_kit(RED, CREAM), dict(skin=SK[4], hair=(0.86, 0.86, 0.88), hair_style="bun", female=True, build=1.05, glasses=True))
COACH = BG("coach", 1.78, dict(jersey=RED, trim=CREAM, sleeves=True, pants=(0.75, 0.68, 0.5), shoes=WHT_), dict(skin=SK[1], hair=(0.8, 0.8, 0.78), hair_style="short", build=1.4, visor=CREAM))
PUN = BG("punter", 1.82, team(4, RED, CREAM, CREAM), dict(skin=SK[3], hair=(0.06, 0.05, 0.04), hair_style="buzz", build=0.95))
OL = [BG(f"ol{k}", 1.95, team((63, 70)[k], RED, CREAM, CREAM), dict(skin=SK[(3, 5)[k]], build=1.5, hair=(0.08, 0.06, 0.05), hair_style=("buzz", "short")[k])) for k in range(2)]
DF = [BG(f"df{k}", (2.3, 2.45, 2.35)[k], team((97, 99, 55)[k], SKY, WHT_, NAVY), dict(skin=SK[(0, 2, 4)[k]], build=(1.45, 1.6, 1.5)[k], hair=(0.08, 0.06, 0.05), hair_style=("afro", "buzz", "short")[k])) for k in range(3)]
PEOPLE = [QB, QBD, DON, *FN, GRAN, COACH, PUN, *OL, *DF]
WD.settle()


def cup(name):
    b = STR.Batch(name); b.cyl(0.05, 0.15, (0, 0, 0), BEER, seg=8, r2=0.062); b.cyl(0.066, 0.045, (0, 0, 0.09), FOAM, seg=8); return b.done()


CUPS = [cup(f"cup{k}") for k in range(4)]
b = STR.Batch("finger")                                    # foam finger, points along the arm
b.box((0.24, 0.1, 0.26), (0, 0, -0.1), REDM); b.box((0.09, 0.1, 0.34), (-0.05, 0, -0.38), REDM); b.box((0.08, 0.1, 0.13), (0.15, 0, -0.1), REDM); b.box((0.12, 0.11, 0.1), (0, 0, -0.1), CREAMM)
FINGER = b.done()
b = STR.Batch("nachos"); b.box((0.34, 0.26, 0.06), (0, 0, 0), REDM); b.box((0.3, 0.22, 0.05), (0, 0, 0.04), CHEESE)
rr = random.Random(5)
for k in range(13):
    b.cyl(0.055, 0.014, (rr.uniform(-0.12, 0.12), rr.uniform(-0.08, 0.08), 0.09 + 0.012 * (k % 4)), CHIP, seg=3, rot=(rr.uniform(-0.7, 0.7), rr.uniform(-0.7, 0.7), rr.uniform(0, 6)))
NACHO = b.done()
PAPER = []
for k in range(22):                                        # confetti for the touchdown
    q = STR.Batch(f"pap{k}"); q.box((0.13, 0.012, 0.16), (0, 0, 0), (REDM, CREAMM, WHT)[k % 3]); PAPER.append((q.done(), V(rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(0.3, 1))))
PROPS = [*CUPS, FINGER, NACHO]


def attach(o, g, side="R", off=(0, 0, 0), rot=(0, 0, 0)):
    o.parent = g.limbs[side]["hand"]; o.matrix_parent_inverse.identity(); o.location = off; o.rotation_euler = rot


PARK = V(0, -3000, -500)



def reset():
    for p in PEOPLE:
        p.root.location = PARK; p.root.rotation_euler = (0, 0, 0); p.lying = False
    for o in PROPS:
        o.parent = None; o.matrix_parent_inverse.identity(); o.location = PARK; o.rotation_euler = (0, 0, 0)
    for o, _ in PAPER:
        o.location = PARK; o.rotation_euler = (0, 0, 0)
    BALL.location = PARK; CROWD.location.z = 0


def lie(g, clip, a, x, y, face, z=0.0):
    """knockdown clip: the whole body, not just the soles, is kept on top of the grass"""
    MC.act(g, clip, a, x, y, face, airborne=True); WD.settle(); bpy.context.view_layer.update()
    pts = [(c, r) for c, r, n in MC._pts(g)]
    for ob in (g.hips, g.torso, g.neck):
        m = ob.matrix_world
        td = 0.17 * g.s * g.build ** 1.2 if ob is not g.neck else 0.21 * g.s
        for zz in ((0.0, 0.25, 0.47) if ob is g.torso else (0.1, 0.35, 0.6) if ob is g.neck else (0.0,)):
            pts.append((m @ V(0, 0, zz * g.s), td))
    lo = min(c.z - r for c, r in pts)
    if a > 0.25 or lo < 0:
        g.hips.location.z -= lo
    g.root.location.z = z; g.lying = True


def stand(g, t, x, y, face, ex, clip=MC.IDLE, amp=0.6, **k):
    g.set_face(ex); MC.act(g, clip, t, x, y, face, amp=amp, **k)


def head(g, dz=0.0):
    """eye-level aim point for someone standing at root height z"""
    return V(g.root.location.x, g.root.location.y, g.root.location.z + 1.38 * g.s + dz)


def at(p, face, dist, side, z):
    """camera spot: dist in front of someone facing `face`, side metres to their right"""
    a = math.radians(face); f = V(math.sin(a), math.cos(a)); r = V(math.cos(a), -math.sin(a))
    q = p + f * dist + r * side
    return (q.x, q.y, z)


def carry(o, g, side="R", dz=0.05, fwd=0.04, tilt=0.0):
    """prop kept upright in the hand, in world space"""
    WD.settle(); bpy.context.view_layer.update()
    h = g.limbs[side]["hand"].matrix_world.translation; a = -g.root.rotation_euler[2]
    o.location = h + V(math.sin(a) * fwd, math.cos(a) * fwd, dz); o.rotation_euler = (tilt, 0, -a)


CUPH = ((0.12, 0.55, -0.82), (-0.1, 0.95, 0.25))           # holding a drink
CHEER = ((0.35, 0.35, 0.85), (0.05, 0.15, 1.0))            # arm up
LOWH = ((0.28, 0.1, -0.95), (0.2, 0.3, -0.9))
TRAY = {"L": ((0.1, 0.5, -0.85), (0.3, 0.95, 0.08)), "R": ((-0.1, 0.5, -0.85), (-0.3, 0.95, 0.08))}


def mir(h):
    return tuple((-a, b, c) for a, b, c in h)


def seat(g, t, r, y, ex, clip=MC.IDLE, amp=0.7, face=-90, **k):
    """stand someone on row r of section 340"""
    x, z = row(r); stand(g, t, x, y, face, ex, clip, amp, **k); g.root.location.z = z


def kick(g, t, tk, x, y, face, ex):
    """no punt in the mocap library: idle body with one clean leg swing, foot meets the ball at tk"""
    a = t - tk
    out = {"L": ((-0.75, 0.35, -0.55), (-0.7, 0.6, -0.1)), "R": ((0.75, 0.35, -0.55), (0.7, 0.6, -0.1))}
    hold_ = {"L": ((0.1, 0.6, -0.8), (0.35, 0.9, 0.1)), "R": ((-0.1, 0.6, -0.8), (-0.35, 0.9, 0.1))}
    u = CO.ramp(a, -0.32, -0.1)
    stand(g, t, x, y, face, ex, hold={s: tuple(V(*p).lerp(V(*q), u) for p, q in zip(hold_[s], out[s])) for s in "LR"}, amp=0.4)
    th = -42 * CO.ramp(a, -0.34, -0.14) + 142 * CO.ramp(a, -0.14, 0.1) - 100 * CO.ramp(a, 0.35, 0.85)
    kn = -55 * CO.ramp(a, -0.34, -0.14) + 55 * CO.ramp(a, -0.12, 0.02)
    g.limbs["R"]["hp"].rotation_euler = (math.radians(th), 0, 0); g.limbs["R"]["kn"].rotation_euler = (math.radians(kn), 0, 0)
    WD.settle(); bpy.context.view_layer.update()
    f = V(math.sin(math.radians(face)), math.cos(math.radians(face))); r_ = V(f.y, -f.x)
    hs = [g.limbs[s]["hand"].matrix_world.translation for s in "LR"]; h = (hs[0] + hs[1]) / 2
    foot = V(x, y) + f * 0.62 * g.s + r_ * 0.1 + V(0, 0, 0.52 * g.s)
    if a < -0.3:
        BALL.location = h + V(0, 0, 0.05)
    elif a < 0:
        BALL.location = (h + V(0, 0, 0.05)).lerp(foot, ((a + 0.3) / 0.3) ** 1.6)
    else:
        BALL.location = foot + f * 9.0 * a + V(0, 0, 13.0 * a - 4.9 * a * a)
    spiral(t, f + V(0, 0, 1.2 if a > 0 else 0.4))


# ================================================================ timing marks
L = LS
LOS = own(38); QP = V(0.0, LOS - 5.0)                       # first half of the story
LOS2 = GL - 18.0; QP2 = V(0.0, LOS2 - 4.6)                  # fourth and one
T_fan = W("00_hook", "drunk"); T_start = W("00_hook", "starter")
T_p1 = W("01_punt", "punt"); T_under = W("02_donny", "underwear")
T_snap = W("03_snap", "snap"); T_flat = W("03_snap", "flattens") + 0.1; T_p2 = W("03_snap", "punt")
T_ten = W("04_ten", "ten"); T_allq = W("04_ten", "donny's"); T_beer = W("05_beer", "beer")
T_pit = W("07_donny", "punt"); T_p3 = W("07_who", "punted"); T_who = W("07_who", "so")
T_throw = W("09_td", "throw") - 0.28; T_td = W("09_td", "touchdown")
WHIPS = [T_who - 0.05]


# ================================================================ shots
def section(t, don=True, hype=False, others=True):
    """section 340 with its regulars"""
    ex = "hyped" if hype else "neutral"
    if don:
        seat(DON, t, 1, 0.0, "hyped", hold={"R": CHEER, "L": mir(CUPH)}); attach(FINGER, DON, "R", (0, 0, -0.02)); carry(CUPS[0], DON, "L")
    seat(GRAN, t + 1, 1, -1.45, "hyped" if hype else "smug", hold={"R": CUPH}); carry(CUPS[1], GRAN, "R")
    if others:
        seat(FN[0], t + 2, 1, 1.6, ex, hold={"R": CHEER} if hype else None)
        seat(FN[1], t + 3, 2, -0.75, "hyped" if hype else "bored", MC.ARMS if not hype else MC.IDLE, 1.0, hold={"L": mir(CHEER)} if hype else None)
        seat(FN[2], t + 4, 2, 0.8, "hyped", MC.YES if hype else MC.IDLE, 0.8)
        seat(FN[3], t + 5, 2, 2.4, "stare" if not hype else "hyped", hold={"R": CUPH}); carry(CUPS[2], FN[3], "R")


def s00_hook(t):
    """starts on Donny's face, backs off to show where he lives"""
    section(t); x, z = row(1); h = V(x, 0, z + 1.36 * DON.s)
    c = CO.Op((x - 2.15, 0.55, h.z - 0.05), tuple(h - V(0, 0, 0.02)), 31, t, 1).punch(T_fan, 1.12, 0.2, 0.5, 0.5)
    a = T_fan + 0.55
    return c.pull(a, T_start + 0.2, 1.7).refocus(a, T_start + 0.2, (x, 0.2, z + 0.75), lens=26).orbit(0, T_start, -10)


def s00_swap(t):
    """the rule in one picture: a starter trudges up, a drunk bounces down"""
    section(t, don=False)
    a = T_start - 0.12; e = LE["00_hook"]
    x = HW + 9.0 + 1.0 * (t - a); stand(OL[0], t, x, 6.15, 90, "sad", MC.WALK, 1.0); OL[0].root.location.z = ramp_z(x) + 0.02
    x = HW + 14.6 - 1.5 * (t - a); stand(DON, t, x, 7.95, -90, "hyped", MC.WALK, 1.0, hold={"R": CHEER}); DON.root.location.z = ramp_z(x) + 0.02
    attach(FINGER, DON, "R", (0, 0, -0.02))
    c = CO.Op((HW + 5.4, 10.9, 3.5), (HW + 11.6, 7.2, 3.35), 25, t, 2)
    return c.push(a, e, 0.22).orbit(a, e, 12).punch(W("00_hook", "drunk", 1), 1.22, 0.3)


def pros(t, ex="determined", tackle=True):
    for k, g in enumerate(OL):
        stand(g, t + k * 0.4, k * 1.75, LOS - 0.8, 0, ex, MC.CROUCH, 1.0)
    for k, g in enumerate(DF):
        stand(g, t + k * 0.7, (-2.0, 0.0, 2.0)[k], LOS + 1.5, 180, "stern", MC.CROUCH, 1.0)


def s01_punt(t):
    p = V(0.4, LOS - 9.0); pros(t); kick(PUN, t, T_p1, p.x, p.y, 0, "determined" if t < T_p1 else "sad")
    a = L["01_punt"]
    c = CO.Op((2.3, p.y + 3.7, 1.15), (p.x, p.y, 1.25), 28, t, 3).orbit(a, T_p1, 16).push(a, T_p1, 0.22)
    k = 0.55 * CO.ramp(t, T_p1 + 0.02, T_p1 + 0.4)
    c.tgt = [u + (v - u) * k for u, v in zip(c.tgt, BALL.location)]
    return c.jolt(T_p1, 0.9)


def hurdle(g, t, t0, ex):
    up = {"R": CHEER}                                       # the foam finger or the beer stays high
    """off row 1, over the wall, onto the grass and straight at the camera. returns (x, z)"""
    a = t - t0; x1, z1 = row(1); x0, z0 = row(0)
    if a < 0.28:
        u = max(0, a) / 0.28; x, z = lerp(x1, x0, u), lerp(z1, z0, CO.ease(u)); air = False
    elif a < 0.86:
        u = (a - 0.28) / 0.58; x, z = lerp(x0, HW + 5.4, u), z0 * (1 - u) + 1.15 * 4 * u * (1 - u); air = True
    else:
        x, z = HW + 5.4 - 5.6 * (a - 0.86), 0.0; air = False
    g.set_face(ex)
    if air:
        MC.act(g, MC.SPRINT, 0.12 + 0.1 * (a - 0.28), x, 0.0, -90, airborne=True, hold=up)
    else:
        MC.act(g, MC.SPRINT, a, x, 0.0, -90, hold=up)
    g.root.location.z = z
    return x, z


def hurdle_cam(t, t0, x, z, seed):
    c = CO.Op((HW + 1.6, 1.5, 0.95), (x, 0, z + 1.35), 24, t, seed)
    if t > t0 + 0.9:                                        # back off ahead of him
        c.pos[0] -= 4.6 * (t - t0 - 0.9)
    return c.jolt(t0 + 0.86, 1.6)


def s01_donny(t):
    t0 = L["01_donny"] - 0.02
    x, z = hurdle(DON, t, t0, "hyped"); attach(FINGER, DON, "R", (0, 0, -0.02))
    section(t, don=False, hype=True)
    return hurdle_cam(t, t0, x, z, 4).streamer(t0 + 0.25, t0 + 1.35, 0.8)


DP = V(-1.9, LOS - 0.9)                                     # left tackle


def meetset(t, dface="hyped", qface="scared", dturn=0.0, qface_dir=None):
    for k, g in enumerate(OL):
        stand(g, t + k, 0.1 + k * 1.8, LOS - 0.8, face_to((0.1 + k * 1.8, LOS - 0.8), DP), ("stare", "shocked")[k])
    stand(DON, t, DP.x, DP.y, dturn, dface, hold={"R": CHEER, "L": mir(CUPH)}); attach(FINGER, DON, "R", (0, 0, -0.02)); carry(CUPS[0], DON, "L")


def s02_meet(t):
    meetset(t, "hyped", dturn=20); a = L["02_meet"] - 0.12; e = L["02_qb"]
    c = CO.Op((DP.x + 2.5, DP.y + 3.4, 0.95), (DP.x + 0.15, DP.y, 1.4), 26, t, 5).orbit(a, e, 34).push(a, e, 0.2)
    return c.punch(W("02_meet", "left"), 1.15, 0.2)


QM = V(-1.6, LOS - 3.1)


def qbtalk(t, dex, qex):
    f = face_to(DP, QM); meetset(t, dex, dturn=f); stand(QB, t * 0.8, QM.x, QM.y, face_to(QM, DP), qex, look=(0, -14) if qex == "scared" else None)
    return f


def s02_qb(t):
    a = L["02_qb"] - 0.12; qbtalk(t, "hyped", "scared" if t < W("02_qb", "jeans") else "shocked"); f = face_to(QM, DP)
    return CO.Op(at(QM, f, 1.95, 1.15, 1.7), head(QB, -0.1), 32, t, 6).push(a, a + 2, 0.18).punch(W("02_qb", "jeans"), 1.22, 0.18)


def s02_donny(t):
    a = L["02_donny"] - 0.12; f = qbtalk(t, "smug" if t < T_under else "hyped", "shocked")
    return CO.Op(at(DP, f, 2.35, -1.25, 1.35), head(DON, -0.16), 28, t, 7).orbit(a, a + 2, -10).punch(T_under, 1.35, 0.18)


def s03_snap(t):
    """he turns round and runs straight through his own quarterback"""
    a = L["03_snap"] - 0.12; go = T_flat - 0.72; D = (QP - DP).normalized(); stop = QP - D * 0.98
    for k, g in enumerate(OL):
        stand(g, t + k * 0.4, 0.1 + k * 1.8, LOS - 0.8, 0, "determined", MC.CROUCH, 1.0)
    for k, g in enumerate(DF):
        stand(g, t + k * 0.7, (-2.0, 0.0, 2.0)[k], LOS + 1.5, 180, "stern" if t < T_flat else "shocked", MC.CROUCH, 1.0)
    fq = face_to(QP, DP)
    if t < go:
        stand(DON, t, DP.x, DP.y, 180 * CO.ramp(t, a + 0.15, go) + 0 if False else CO.ramp(t, a + 0.1, go) * (face_to(DP, QP) % 360), "hyped")
    elif t < T_flat:
        u = (t - go) / (T_flat - go); p = DP.lerp(stop, u ** 1.15); stand(DON, t, p.x, p.y, face_to(DP, QP), "hyped", MC.SPRINT, 1.0)
    else:
        u = CO.ramp(t, T_flat, T_flat + 0.3); stand(DON, t, stop.x, stop.y, face_to(DP, QP), "hyped", hold={"R": tuple(V(*p).lerp(V(*q), u) for p, q in zip(LOWH, CHEER)), "L": mir(tuple(tuple(V(*p).lerp(V(*q), u)) for p, q in zip(LOWH, CHEER)))})
    grip = {"R": ((-0.25, 0.7, -0.6), (-0.5, 0.75, 0.55)), "L": ((0.25, 0.7, -0.6), (0.5, 0.75, 0.55))}
    if t < T_flat:
        stand(QB, t, QP.x, QP.y, fq * CO.ramp(t, go, go + 0.3), "determined" if t < go + 0.15 else "shocked", hold=grip)
        WD.settle(); bpy.context.view_layer.update(); hs = [QB.limbs[k]["hand"].matrix_world.translation for k in "LR"]
        BALL.location = (hs[0] + hs[1]) / 2; spiral(t, (1, 0, 0.2))
    else:
        b_ = t - T_flat; s = 1.75 * CO.ease(b_ / 0.65); p = QP + D * (0.15 + s); QB.set_face("flop")
        lie(QB, "Hit_Knockback", b_ * 0.95, p.x, p.y, fq, z=0.6 * math.sin(math.pi * clamp(b_ / 0.55)))
        BALL.location = QP + V(1.2 * b_, 0.5 * b_, max(0.12, 1.4 + 3.2 * b_ - 4.9 * b_ * b_)); spiral(t, (1, 0.4, math.sin(b_ * 9)))
    c = CO.Op((5.0, QP.y + 2.9, 1.8), (-0.6, QP.y + 1.2, 1.15), 26, t, 8).orbit(a, T_flat, -8)
    c.refocus(T_flat - 0.1, T_flat + 0.5, (0.2, QP.y - 0.75, 0.85), pos=(5.9, QP.y + 0.9, 1.9), lens=24)
    return c.jolt(T_flat, 1.9)


def s03_punt(t):
    p = V(-0.6, LOS - 9.0); kick(PUN, t, T_p2 + 0.02, p.x, p.y, 0, "bored")
    for k, g in enumerate(OL):
        stand(g, t + k * 0.4, k * 1.75, LOS - 0.8, 0, "sad", MC.CROUCH, 1.0)
    c = CO.Op((p.x - 1.5, p.y + 3.1, 0.55), (p.x, p.y, 1.2), 24, t, 9); k = CO.ramp(t, T_p2 + 0.05, T_p2 + 0.42)
    c.tgt = [u + (v - u) * k for u, v in zip(c.tgt, BALL.location)]
    return c.jolt(T_p2 + 0.02, 0.8)


HC_ = V(0.0, 4.0)                                           # huddle


def s04_coach(t):
    a = L["04_coach"] - 0.12
    pts = {FN[1]: V(1.05, 4.75), DON: V(-1.45, 4.9), FN[0]: V(-1.5, 2.9), OL[0]: V(1.5, 2.8)}
    for g, p in pts.items():
        f = face_to(p, HC_)
        if g is FN[1]:
            stand(g, t, p.x, p.y, f, "stare", hold=TRAY); carry_tray(g)
        elif g is DON:
            stand(g, t, p.x, p.y, f, "smug", hold={"L": mir(CUPH)}); carry(CUPS[0], g, "L")
        else:
            stand(g, t + p.x, p.x, p.y, f, "sad" if g is OL[0] else "bored", MC.ARMS if g is OL[0] else MC.IDLE, 0.9)
    stand(COACH, t, HC_.x, HC_.y - 0.1, 24, "stern" if t < W("04_coach", "who") else "shocked", MC.TALK, 0.7)
    c = CO.Op((HC_.x + 0.35, HC_.y + 3.5, 1.75), (HC_.x + 0.32, HC_.y, 1.35), 26, t, 10).push(a, a + 1.8, 0.1).orbit(a, a + 2, -8)
    return c.punch(W("04_coach", "nachos"), 1.14, 0.2)


def carry_tray(g):
    WD.settle(); bpy.context.view_layer.update()
    hs = [g.limbs[k]["hand"].matrix_world.translation for k in "LR"]; a = -g.root.rotation_euler[2]
    NACHO.location = (hs[0] + hs[1]) / 2 + V(math.sin(a) * 0.1, math.cos(a) * 0.1, 0.05); NACHO.rotation_euler = (0, 0, -a)


def drunks(t, face=0.0, ex=None, y=None, don=True, dface="hyped", hype=False):
    """the new offense: four fans on the line and Donny under centre"""
    y = LOS2 - 0.9 if y is None else y
    stand(FN[0], t, -3.2, y, face, ex or "smug", MC.DANCE, 1.0)
    stand(FN[1], t, -1.6, y, face, ex or "stare", hold=TRAY); carry_tray(FN[1])
    stand(FN[2], t + 1, 0.0, y, face, ex or "hyped", hold={"R": CHEER}); 
    stand(FN[3], t + 2, 1.6, y, face, ex or "flop", hold={"R": CUPH}); carry(CUPS[2], FN[3], "R")


def s04_ten(t):
    """slide down the line, land on Donny"""
    a = L["04_ten"] - 0.12; drunks(t, 0.0)
    p = V(3.4, LOS2 - 0.9)
    grip = {"R": ((-0.25, 0.7, -0.6), (-0.5, 0.75, 0.4)), "L": ((0.25, 0.7, -0.6), (0.5, 0.75, 0.4))}
    stand(DON, t, p.x, p.y, 0, "smug" if t < T_allq else "hyped", hold=grip); WD.settle(); bpy.context.view_layer.update()
    hs = [DON.limbs[k]["hand"].matrix_world.translation for k in "LR"]; BALL.location = (hs[0] + hs[1]) / 2; spiral(t, (1, 0, 0.2))
    c = CO.Op((-3.6, p.y + 3.1, 1.6), (-3.2, p.y, 1.35), 28, t, 11)
    c.refocus(a + 0.1, T_allq + 0.05, (p.x - 0.05, p.y, 1.42), pos=(p.x - 0.5, p.y + 2.9, 1.6))
    return c.punch(W("04_ten", "quarterback"), 1.2, 0.2)


def s05_beer(t):
    """the real quarterback, in full uniform, in the cheap seats"""
    a = L["05_beer"] - 0.12; e = L["06_fourth"]; u = CO.ramp(t, T_beer - 0.75, T_beer - 0.1)
    near = V(*CUPH[0]).lerp(V(0.75, 0.62, -0.45), u), V(*CUPH[1]).lerp(V(0.95, 0.35, 0.1), u)
    seat(GRAN, t, 1, 1.05, "smug", face=-90 - 38 * u, hold={"L": tuple((-v.x, v.y, v.z) for v in near)})
    take = CO.ramp(t, T_beer - 0.45, T_beer - 0.05)
    seat(QB, t * 0.7, 1, 0.0, "sad" if t < T_beer else "stare", amp=0.5, hold={"R": tuple(V(*p).lerp(V(*q), take) for p, q in zip(LOWH, CUPH))}, look=(22 * u, -8))
    WD.settle(); bpy.context.view_layer.update()
    hg, hq = GRAN.limbs["L"]["hand"].matrix_world.translation, QB.limbs["R"]["hand"].matrix_world.translation
    CUPS[1].location = hg.lerp(hq, CO.ramp(t, T_beer - 0.15, T_beer + 0.1)) + V(-0.04, 0, 0.05)
    x, z = row(1)
    c = CO.Op((x - 3.3, -1.1, z + 1.45), (x, 0.25, z + 1.1), 26, t, 12).push(a, e, 0.32).orbit(a, e, -12)
    return c.punch(T_beer, 1.16, 0.25)


def giants(t, ex="stern", clip=MC.ARMS):
    for k, g in enumerate(DF):
        stand(g, t * 0.7 + k, (-2.3, 0.0, 2.3)[k], LOS2 + 1.5, 180, ex, clip, 1.0)


def s06_fourth(t):
    a = L["06_fourth"] - 0.12; e = L["06_qb"]; drunks(t, 0.0, y=LOS2 - 0.9); giants(t)
    stand(DON, t, QP2.x + 0.7, QP2.y, 0, "scared", hold={"R": ((-0.25, 0.7, -0.6), (-0.5, 0.75, 0.4)), "L": ((0.25, 0.7, -0.6), (0.5, 0.75, 0.4))}); WD.settle(); bpy.context.view_layer.update()
    hs = [DON.limbs[k]["hand"].matrix_world.translation for k in "LR"]; BALL.location = (hs[0] + hs[1]) / 2; spiral(t, (1, 0, 0.2))
    CROWD.location.z = 0.13 * abs(math.sin(t * 6.5))
    c = CO.Op((-7.6, LOS2 - 0.4, 0.8), (-0.4, LOS2 + 0.2, 1.45), 25, t, 13).orbit(a, e, 9).crane(a, e, 1.7)
    return c.push(a, e, 0.12)


def s06_qb(t):
    a = L["06_qb"] - 0.12; CROWD.location.z = 0.13 * abs(math.sin(t * 6.5))
    seat(GRAN, t + 1, 1, -1.5, "hyped", hold={"R": CHEER}); seat(QBD, t * 1.2, 1, 0.0, "shocked", MC.TALK, 0.5, hold={"R": CHEER, "L": mir(CUPH)})
    carry(CUPS[0], QBD, "R", dz=0.08); carry(CUPS[1], QBD, "L")
    x, z = row(1)
    c = CO.Op((x - 2.6, 0.9, z + 1.0), (x, 0.0, z + 1.32 * QBD.s), 28, t, 14).push(a, a + 1.6, 0.16).orbit(a, a + 2, 14)
    return c.punch(W("06_qb", "pussy"), 1.3, 0.16)


D2 = V(0.0, LOS2 - 2.0)


def s07_donny(t):
    """between two very large men"""
    a = L["07_donny"] - 0.12; giants(t)
    stand(DON, t, D2.x + 0.0, D2.y, 0, "scared" if t < T_pit - 0.3 else "stare", hold={"R": ((-0.25, 0.7, -0.6), (-0.5, 0.75, 0.4)), "L": ((0.25, 0.7, -0.6), (0.5, 0.75, 0.4))}, look=(0, 16 * (1 - CO.ramp(t, T_pit - 0.5, T_pit - 0.2))))
    WD.settle(); bpy.context.view_layer.update(); hs = [DON.limbs[k]["hand"].matrix_world.translation for k in "LR"]; BALL.location = (hs[0] + hs[1]) / 2; spiral(t, (1, 0, 0.2))
    c = CO.Op((1.15, LOS2 + 3.6, 2.15), (0.35, D2.y, 1.55), 25, t, 15)
    c.refocus(a + 0.25, T_pit - 0.35, (D2.x, D2.y, 1.5), pos=(1.05, LOS2 + 0.35, 1.6), lens=29)
    return c.punch(T_pit, 1.18, 0.2)


def s07_who(t):
    a = L["07_who"] - 0.12; giants(t, "shocked", MC.IDLE); tk = T_p3 + 0.02
    kick(DON, t, tk, 0.0, D2.y, 0, "scared" if t < tk + 0.15 else "hyped")
    if t < WHIPS[0]:
        c = CO.Op((-1.9, D2.y + 2.35, 1.0), (0, D2.y, 1.45), 22, t, 16); k = 0.42 * CO.ramp(t, tk + 0.05, tk + 0.5)
        c.tgt = [u + (v - u) * k for u, v in zip(c.tgt, BALL.location)]
        return c.jolt(tk, 0.9).whip_out(WHIPS[0], 1)
    section(t, don=False, others=False)                      # who is it? he's already on the rail
    seat(QBD, t, 1, 0.0, "smug", hold={"L": mir(CUPH)}); carry(CUPS[0], QBD, "L")
    x, z = row(1)
    c = CO.Op((x - 5.6, -1.4, 2.2), (x, 0.0, z + 1.05), 27, t, 17).whip_in(WHIPS[0], 1)
    return c.push(WHIPS[0] + 0.1, L["08_qb"], 0.45)


def s08_qb(t):
    t0 = L["08_qb"] - 0.02
    x, z = hurdle(QBD, t, t0, "hyped"); carry(CUPS[0], QBD, "R", dz=0.08)
    seat(GRAN, t + 1, 1, -1.5, "hyped", hold={"R": CHEER})
    CROWD.location.z = 0.13 * abs(math.sin(t * 6.5))
    return hurdle_cam(t, t0, x, z, 18).streamer(t0 + 0.25, t0 + 1.35, 0.8)


CATCH = V(-1.5, GL + 4.0)


def s09_throw(t):
    a = L["09_td"] - 0.12; rel = T_throw
    for g, x in ((FN[0], -2.6), (FN[2], 0.9), (FN[3], 2.8)):
        stand(g, t + x, x, LOS2 - 0.9, 0, "hyped")
    giants(t)
    aim = face_to(QP2, CATCH); sway = 0.06 * math.sin(t * 2.2)
    grip = {"R": ((-0.25, 0.7, -0.6), (-0.5, 0.75, 0.55)), "L": ((0.25, 0.7, -0.6), (0.5, 0.75, 0.55))}
    if t < rel - 0.3:
        stand(QBD, t, QP2.x + sway, QP2.y, aim, "flop", hold=grip)
    else:
        stand(QBD, t - (rel - 0.3), QP2.x + sway * (1 - CO.ramp(t, rel - 0.3, rel - 0.2)), QP2.y, aim, "determined", MC.THROW, 0.6)
    WD.settle(); bpy.context.view_layer.update(); h = QBD.limbs["R"]["hand"].matrix_world.translation
    if t < rel:
        BALL.location = h + V(0, 0, 0.06); spiral(t, (0.3, 1, 0.2))
    else:
        u = clamp((t - rel) / 1.5); BALL.location = ball_arc(QP2 + V(0.3, 0.3, 1.9), V(CATCH.x, CATCH.y, 1.8), u, 5.0); spiral(t, (0, 1, 0.4))
    c = CO.Op((-2.3, QP2.y + 3.7, 0.75), (QP2.x, QP2.y, 1.6), 34, t, 19).orbit(a, rel, 14).push(a, rel - 0.2, 0.15)
    k = 0.02 * CO.ramp(t, rel + 0.02, rel + 0.5); c.tgt = [u + (v - u) * k for u, v in zip(c.tgt, BALL.location)]
    return c


T_catch = T_td + 0.12


def s09_td(t):
    """the nacho guy never puts the nachos down"""
    g = FN[1]; f = face_to(CATCH, QP2)
    one = {"L": TRAY["L"], "R": ((0.15, 0.55, 0.65), (-0.05, 0.45, 0.9))}
    stand(g, t, CATCH.x, CATCH.y, f, "stare" if t < T_catch else "hyped", hold=one); WD.settle(); bpy.context.view_layer.update()
    hl, hr = (g.limbs[k]["hand"].matrix_world.translation.copy() for k in "LR"); r_ = -g.root.rotation_euler[2]
    NACHO.location = hl + V(math.sin(r_) * 0.14, math.cos(r_) * 0.14, 0.05); NACHO.rotation_euler = (0, 0, -r_)
    goal = hr + V(0, 0, 0.12)
    if t < T_catch:
        u = 1 - (T_catch - t) / 1.1; BALL.location = ball_arc(QP2 + V(0, 0, 1.9), goal, clamp(u), 6.0); spiral(t, (0, 1, -0.6))
    else:
        BALL.location = goal; spiral(t, (1, 0, 0.1))
    stand(DF[0], t, CATCH.x - 3.4, CATCH.y + 1.0, 100, "shocked"); CROWD.location.z = 0.13 * abs(math.sin(t * 6.5))
    for k, (o, d) in enumerate(PAPER):
        b_ = t - T_catch
        if b_ >= 0:
            o.location = V(CATCH.x + 2.4 * d.x, CATCH.y + 1.8 * d.y - 0.4, max(0.02, 2.9 + 1.6 * d.z - 1.1 * b_)); o.rotation_euler = (b_ * 5 * d.x + k, b_ * 4 * d.y, k)
    c = CO.Op(at(CATCH, f, 3.7, -1.5, 1.25), (CATCH.x, CATCH.y, 1.5), 27, t, 20).push(T_catch, T_catch + 1.0, 0.2).orbit(T_catch - 0.4, T_catch + 1.2, 14)
    return c.jolt(T_catch, 1.1)


SLP = V(0.3, GL - 0.1)


def s10_end(t):
    a = L["10_end"] - 0.12
    QBD.set_face("flop"); lie(QBD, "Hit_Knockback", 0.95, SLP.x, SLP.y, 100); BALL.location = SLP + V(-0.2, -1.0, 0.12); spiral(0, (1, 0.3, 0))
    WD.settle(); bpy.context.view_layer.update(); CUPS[0].location = QBD.torso.matrix_world @ V(0, 0.25 * QBD.s, 0.22 * QBD.s); CUPS[0].rotation_euler = (0, 0, 0)
    for g, x, clip, ex in ((FN[0], -2.7, MC.DANCE, "hyped"), (FN[2], -0.9, MC.YES, "hyped"), (FN[3], 2.7, MC.DANCE, "hyped")):
        stand(g, t + x, x, GL + 2.4, 180, ex, clip, 1.0)
    stand(COACH, t, 0.9, GL + 2.3, 180, "stare", MC.ARMS, 1.0); CROWD.location.z = 0.13 * abs(math.sin(t * 6.5))
    c = CO.Op((SLP.x - 0.6, SLP.y - 2.2, 1.55), (SLP.x - 0.35, SLP.y + 0.1, 0.35), 29, t, 21)
    return c.pull(a + 0.35, a + 2.1, 0.95).refocus(a + 0.35, a + 2.1, (0.0, GL + 1.2, 1.0), lens=26).crane(a + 0.35, a + 2.1, 0.4)


E_ = 0.12
SHOTS_ = [("s00_hook", None, s00_hook), ("s00_swap", T_start - E_, s00_swap), ("s01_punt", L["01_punt"] - E_, s01_punt), ("s01_donny", L["01_donny"] - 0.1, s01_donny),
          ("s02_meet", L["02_meet"] - E_, s02_meet), ("s02_qb", L["02_qb"] - E_, s02_qb), ("s02_donny", L["02_donny"] - E_, s02_donny), ("s03_snap", L["03_snap"] - E_, s03_snap),
          ("s03_punt", T_p2 - 0.38, s03_punt), ("s04_coach", L["04_coach"] - E_, s04_coach), ("s04_ten", L["04_ten"] - E_, s04_ten), ("s05_beer", L["05_beer"] - E_, s05_beer),
          ("s06_fourth", L["06_fourth"] - E_, s06_fourth), ("s06_qb", L["06_qb"] - E_, s06_qb), ("s07_donny", L["07_donny"] - E_, s07_donny), ("s07_who", L["07_who"] - E_, s07_who),
          ("s08_qb", L["08_qb"] - 0.1, s08_qb), ("s09_throw", L["09_td"] - E_, s09_throw), ("s09_td", T_td - 0.4, s09_td), ("s10_end", L["10_end"] - E_, s10_end)]


def shot(fn):
    def f(t):
        reset(); c = fn(t); WD.settle(); c.shoot()
    return f


_st = [0.0 if s is None else s for n, s, f in SHOTS_]
SHOTS = [(n, _st[i], _st[i + 1] if i + 1 < len(_st) else DUR, shot(f), False) for i, (n, s, f) in enumerate(SHOTS_)]
json.dump([[n, a, b] for n, a, b, f, s in SHOTS], open(os.path.join(HERE, "shots.json"), "w"))
json.dump(dict(whips=WHIPS, p1=T_p1, p2=T_p2, p3=T_p3, flat=T_flat, land1=L["01_donny"] + 0.84, land2=L["08_qb"] + 0.84, throw=T_throw, catch=T_catch, ten=T_ten, allq=T_allq, beer=T_beer, start=T_start, fan=T_fan),
          open(os.path.join(HERE, "marks.json"), "w"))


# ================================================================ checks
def each(step):
    for n, a, b, f, s in SHOTS:
        t = a + 0.02
        while t < b:
            f(t); bpy.context.view_layer.update(); yield n, t
            t += step


def audit(step=0.12):
    """limbs in bodies, in the wall, under the floor; bodies too close; the lens crowded"""
    probs = {}

    def add(k, t):
        probs.setdefault(k, []).append(round(t, 2))
    for n, t in each(step):
        live = [p for p in PEOPLE if p.root.location.z > -100]
        for pr in MC.check(live, WALLS):
            add(f"{n}: {pr}", t)
        for i, p in enumerate(live):
            for q in live[i + 1:]:
                d = (p.hips.matrix_world.translation - q.hips.matrix_world.translation).to_2d().length
                if d < 0.32 * (p.s * p.build + q.s * q.build):
                    add(f"{n}: {p.root.name}/{q.root.name} too close", t)
        for nm in CO.crowding(live, 0.75):
            add(f"{n}: lens crowded by {nm}", t)
        e = WD.CAM.matrix_world.translation
        if e.z < 0.15 or (e.x > HW + 7.6 and e.z < 1.3):
            add(f"{n}: camera in the wall or floor", t)
    for pr, ts in sorted(probs.items(), key=lambda x: -len(x[1])):
        print("CLIP", pr, "x", len(ts), ts[:5], flush=True)
    print("audit done", len(probs), "problems", flush=True)


LEAD = {"s00_hook": [DON], "s00_swap": [DON], "s01_punt": [PUN], "s01_donny": [DON], "s02_meet": [DON], "s02_qb": [QB], "s02_donny": [DON], "s03_snap": [QB], "s03_punt": [PUN], "s04_coach": [COACH, FN[1]],
        "s04_ten": [DON], "s05_beer": [QB, GRAN], "s06_qb": [QBD], "s07_donny": [DON], "s07_who": [DON, QBD], "s08_qb": [QBD], "s09_throw": [QBD], "s09_td": [FN[1]], "s10_end": [COACH]}


def faces(step=0.25):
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
