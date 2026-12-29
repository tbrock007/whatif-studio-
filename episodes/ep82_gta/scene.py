"""Ep82: What if an NFL game ran on GTA rules? Every fuck-up is a star, five stars send the big ref.
Mocap cast (kit/mocap_ual.py) filmed with the camera operator (kit/camop.py). Made-up teams, no logos.
Both carts are stand-up carts: nobody sits, no roof or windshield to clip through.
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
DUR = TM[-1]["end"] + 1.0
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
random.seed(82)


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
                if random.random() < 0.6:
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
STEEL = M("steel", (0.6, 0.62, 0.66)); ORNG = M("cooler", (0.98, 0.42, 0.04)); CARTW = M("cartw", (0.95, 0.95, 0.93))
CARTG = M("cartg", (0.12, 0.42, 0.24)); DECK = M("deck", (0.24, 0.25, 0.28)); TIRE = M("tire", (0.06, 0.06, 0.07)); LEATH = M("leath", (0.45, 0.24, 0.1))
SKYM, NAVM, REDM, CREAMM = M("sky", SKY), M("navy", NAVY), M("redm", RED), M("creamm", CREAM)
LR = STR.glow("lred", (1.0, 0.05, 0.05), 4.0); LB_ = STR.glow("lblue", (0.1, 0.3, 1.0), 4.0)
LOFFR = M("loffr", (0.35, 0.05, 0.05)); LOFFB = M("loffb", (0.05, 0.08, 0.35))

B = STR.Batch("bowl")
B.box((2 * HW + 60, 2 * (GL + EZ) + 60, 0.1), (0, 0, -0.075), M("apron", (0.035, 0.22, 0.045)))
for sgn in (-1, 1):
    B.box((0.3, 2 * (GL + EZ) + 20, 1.1), (sgn * (HW + 8), 0, 0.55), WALL)
    for r in range(12):
        B.box((0.9, 2 * (GL + EZ) + 20, 0.5 + r * 0.55), (sgn * (HW + 9 + r * 0.9), 0, (0.5 + r * 0.55) / 2 + 0.25), STEP)
        B.box((2 * HW + 14, 0.9, 0.55), (0, sgn * (GL + EZ + 9 + r * 0.9), 3.0 + r * 0.55), STEP)
TX, TY = -11.0, -(GL + EZ + 8)                             # tunnel mouth in the south wall
B.box((2 * HW + 16, 0.4, 3.3), (0, GL + EZ + 8, 1.65), WALL)
xl, xr = -HW - 8, HW + 8
B.box((TX - 2.2 - xl, 0.4, 3.3), ((xl + TX - 2.2) / 2, TY, 1.65), WALL)
B.box((xr - TX - 2.2, 0.4, 3.3), ((xr + TX + 2.2) / 2, TY, 1.65), WALL)
B.box((4.4, 0.4, 0.3), (TX, TY, 3.15), WALL)
B.box((4.4, 0.1, 3.0), (TX, TY - 7, 1.5), INK)
B.box((4.8, 7.4, 0.1), (TX, TY - 3.6, 3.05), INK)
for sx in (-1, 1):
    B.box((0.1, 7, 3.0), (TX + sx * 2.2, TY - 3.5, 1.5), INK)
    B.box((0.3, 0.6, 3.3), (TX + sx * 2.35, TY + 0.1, 1.65), CREAMM)
B.box((5.0, 0.6, 0.35), (TX, TY + 0.1, 3.4), CREAMM)
# benches, both sidelines (kept clear of the driving lane)
for sgn, m in ((-1, SKYM), (1, REDM)):
    for k in range(-2, 3):
        B.box((0.45, 3.2, 0.08), (sgn * (HW + 6.6), k * 4.0, 0.48), m)
        for q in (-1.3, 1.3):
            B.box((0.35, 0.08, 0.46), (sgn * (HW + 6.6), k * 4.0 + q, 0.23), STEEL)
BOWL = B.done()

# jersey rack on the other team's sideline
RK = V(-(HW + 3.4), 2.0)
B = STR.Batch("rack")
for sy in (-1, 1):
    B.box((0.06, 0.06, 1.75), (RK.x, RK.y + sy * 1.15, 0.875), STEEL); B.box((0.7, 0.08, 0.06), (RK.x, RK.y + sy * 1.15, 0.03), STEEL)
B.box((0.05, 2.36, 0.05), (RK.x, RK.y, 1.75), STEEL)
RACK = B.done()


def jersey(name, num):
    b = STR.Batch(name)                                    # hangs facing +x (toward the field)
    b.box((0.1, 0.46, 0.66), (0, 0, -0.45), SKYM); b.box((0.11, 0.18, 0.05), (0, 0, -0.13), NAVM)
    for s in (-1, 1):
        b.box((0.1, 0.2, 0.24), (0, s * 0.31, -0.25), SKYM, rx=s * 0.45); b.box((0.11, 0.2, 0.04), (0, s * 0.355, -0.36), NAVM, rx=s * 0.45)
    b.box((0.11, 0.47, 0.05), (0, 0, -0.77), NAVM); b.box((0.02, 0.02, 0.13), (0, 0, -0.06), STEEL)
    o = b.done()
    n = text3d(num, 0.3, WHT, o, (0.056, 0, -0.44), (math.pi / 2, 0, math.pi / 2)); n.matrix_parent_inverse.identity()
    return o


JS = [jersey(f"jersey{k}", n) for k, n in enumerate(("21", "12", "44"))]

# paper banner in front of the tunnel: 4 x 4 panels that fly when the cart comes through
BAN = []
for i in range(5):
    for j in range(4):
        q = STR.Batch(f"ban{i}{j}"); q.box((0.8, 0.02, 0.7), (0, 0, 0), REDM if (i + j) % 2 else CREAMM); BAN.append((q.done(), i, j))
PAPER = []
rr = random.Random(4)
for k in range(26):
    q = STR.Batch(f"pap{k}"); q.box((0.16, 0.012, 0.22), (0, 0, 0), WHT); PAPER.append((q.done(), V(rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(0.3, 1))))

# ================================================================ cast
FACES = ("neutral", "determined", "shocked", "hyped", "smug", "sad", "scared", "stern", "flop", "bored", "stare")
SK = [(0.36, 0.23, 0.15), (0.93, 0.77, 0.64), (0.6, 0.42, 0.3), (0.45, 0.3, 0.2), (0.9, 0.73, 0.6), (0.75, 0.55, 0.4)]


def BG(name, h, kit, look):
    g = Goof(name, h, kit, look, faces=FACES); blockify(g, kit, look); g.build = look.get("build", 1.0)
    return g


def team(n, j, t, s, **k):
    return dict(jersey=j, trim=t, pants=s, shoes=WHT_, sleeves=True, number=n, **k)


def stripe(g):
    """referee stripes as geometry (Workbench ignores textures): slats that hug the 8-sided torso front and back"""
    s, b = g.s, g.build
    tw, td = 0.205 * s * b, 0.14 * s * b ** 1.2
    c, q = math.cos(math.pi / 8), math.sin(math.pi / 8)
    n = 7
    for i in range(n):
        x = (i - (n - 1) / 2) * (2 * tw * 0.98 / n)
        if i % 2:
            continue
        ax = min(abs(x) + tw * 0.06, tw * c)
        d = td * c if ax <= tw * q else td * (c - (c - q) * (ax - tw * q) / (tw * (c - q)))
        d *= 1 + 0.4 * (b - 1); x *= 1 + 0.2 * (b - 1)
        o = box(g.root.name + "_str", (tw * 0.15, 2 * d * 1.07, 0.47 * s), (x, 0, 0.245 * s), smat("ink", (0.02, 0.02, 0.025), "slab"), g.torso)


def refkit():
    return dict(jersey=WHT_, trim=BLK, sleeves=True, pants=(0.06, 0.06, 0.07), shoes=BLK)


QBL = dict(skin=SK[1], hair=(0.55, 0.32, 0.12), hair_style="short", build=1.0)
QB = BG("qb", 1.86, team(12, RED, CREAM, CREAM), QBL)
QBB = BG("qbb", 1.86, team(12, SKY, WHT_, NAVY), QBL)
REF = BG("ref", 1.8, refkit(), dict(skin=SK[4], hair=(0.75, 0.73, 0.7), hair_style="buzz", build=1.05, visor=BLK))
BIG = BG("big", 2.35, refkit(), dict(skin=SK[2], hair=(0.42, 0.17, 0.06), hair_style="buzz", build=1.55, visor=BLK, beard=(0.5, 0.2, 0.07)))
stripe(REF); stripe(BIG)
WB = BG("wb", 1.72, dict(jersey=(0.98, 0.85, 0.2), trim=WHT_, shorts=(0.25, 0.27, 0.33), sleeves=True, shoes=WHT_), dict(skin=SK[5], hair=(0.1, 0.07, 0.05), hair_style="afro", build=0.95))
COACH = BG("coach", 1.78, dict(jersey=RED, trim=CREAM, sleeves=True, pants=(0.75, 0.68, 0.5), shoes=WHT_), dict(skin=SK[1], hair=(0.8, 0.8, 0.78), hair_style="short", build=1.4, visor=CREAM, glasses=True))
OL = [BG(f"ol{k}", 1.95, team((63, 70, 75)[k], RED, CREAM, CREAM), dict(skin=SK[(3, 0, 5)[k]], build=1.5, hair=(0.08, 0.06, 0.05), hair_style=("buzz", "afro", "short")[k])) for k in range(3)]
DF = [BG(f"df{k}", 1.9, team((21, 97, 55)[k], SKY, WHT_, NAVY), dict(skin=SK[(0, 2, 4)[k]], build=(1.1, 1.45, 1.4)[k], hair=(0.08, 0.06, 0.05), hair_style=("afro", "buzz", "short")[k])) for k in range(3)]
PEOPLE = [QB, QBB, REF, BIG, WB, COACH, *OL, *DF]
WD.settle()

b = STR.Batch("pad"); b.box((0.15, 0.02, 0.22), (0, 0, 0), WHT); b.box((0.16, 0.026, 0.05), (0, 0, 0.1), M("padtop", (0.95, 0.8, 0.1)))
PAD = b.done()
b = STR.Batch("clip"); b.box((0.24, 0.02, 0.32), (0, 0, 0), LEATH); b.box((0.2, 0.026, 0.26), (0, 0, -0.01), WHT)
CLIPB = b.done()
HAND_PROPS = [PAD, CLIPB]

# ================================================================ stand-up carts
WHEEL_HOLD = {"L": ((0.2, 0.62, -0.75), (0.12, 1.0, 0.0)), "R": ((-0.2, 0.62, -0.75), (-0.12, 1.0, 0.0))}
BIG_HOLD = {"L": ((0.42, 0.7, -0.6), (0.3, 1.0, 0.0)), "R": ((-0.42, 0.7, -0.6), (-0.3, 1.0, 0.0))}
DZ = 0.36                                                  # deck height


class Cart:
    """root at the driver's feet spot on the ground, +y is forward. boxes: solid parts in cart space for the audit"""
    def __init__(self, name, driver, hold, w, nose, tail, big=False):
        MC.act(driver, MC.IDLE, 0.4, 0, 0, 0, hold=hold, amp=0.5); WD.settle(); bpy.context.view_layer.update()
        hl, hr = (driver.limbs[k]["hand"].matrix_world.translation.copy() for k in "LR")
        c = (hl + hr) / 2; r = (hr - hl).length / 2
        self.hold, self.w, self.nose, self.tail = hold, w, nose, tail
        b = STR.Batch(name)
        L_ = nose - tail; my = (nose + tail) / 2
        body = CARTW if big else CARTG
        b.box((w, L_, 0.14), (0, my, DZ - 0.07), DECK)
        for sx in (-1, 1):
            b.box((0.07, L_, 0.2), (sx * w / 2, my, DZ - 0.06), body)
            for y in (nose - 0.35, tail + 0.35):
                b.cyl(0.21, 0.16, (sx * (w / 2 + 0.1), y, 0.21), TIRE, seg=10, rot=(0, math.pi / 2, 0))
                b.cyl(0.09, 0.18, (sx * (w / 2 + 0.1), y, 0.21), STEEL, seg=6, rot=(0, math.pi / 2, 0))
        ch = 0.5 if not big else 0.62                       # cowl: low enough to see the driver
        b.box((w, 0.24, ch), (0, nose - 0.12, DZ + ch / 2), body); b.box((w + 0.04, 0.3, 0.06), (0, nose - 0.12, DZ + ch + 0.03), INK if big else WHT)
        for sx in (-1, 1):
            b.cyl(0.08, 0.04, (sx * w * 0.33, nose + 0.01, DZ + 0.28), M("lamp", (1.0, 0.95, 0.6)), seg=8, rot=(math.pi / 2, 0, 0))
        # steering wheel exactly at the hands, column down to the cowl
        wz = DZ + c.z - 0.045 * driver.s; wy = c.y + 0.02
        for k in range(12):
            a = k * TAU / 12
            rim = V(-math.sin(a), 0.25 * math.cos(a), 0.2 * math.cos(a)).to_track_quat("Z", "Y").to_euler()
            b.cyl(0.02, 0.06 + r * 0.5, (r * math.cos(a), wy + 0.25 * r * math.sin(a), wz + 0.2 * r * math.sin(a)), INK, seg=5, rot=tuple(rim))
        b.box((2 * r, 0.03, 0.03), (0, wy, wz), INK)
        p0, p1 = V(0, wy, wz), V(0, nose - 0.2, DZ + 0.1); d = p1 - p0
        b.cyl(0.03, d.length, tuple((p0 + p1) / 2), STEEL, seg=6, rot=tuple(d.to_track_quat("Z", "Y").to_euler()))
        self.boxes = [(V(0, my, DZ - 0.09), V(w / 2 + 0.03, L_ / 2, 0.08)), (V(0, nose - 0.12, DZ + ch / 2), V(w / 2, 0.13, ch / 2))]
        ty = tail + 0.38
        if big:                                             # golf bag with clubs, plus a light bar on the cowl
            b.cyl(0.2, 0.85, (-0.28, ty, DZ + 0.42), REDM, seg=8); b.cyl(0.21, 0.08, (-0.28, ty, DZ + 0.82), INK, seg=8)
            for k, (dx, dy) in enumerate(((-0.08, 0.05), (0.07, 0.07), (0.0, -0.09), (0.1, -0.03))):
                b.cyl(0.014, 0.5, (-0.28 + dx, ty + dy, DZ + 1.05), STEEL, seg=5); b.box((0.05, 0.12, 0.07), (-0.28 + dx, ty + dy + 0.03, DZ + 1.3 + 0.03 * k), INK)
            b.cyl(0.18, 0.75, (0.3, ty, DZ + 0.38), M("bag2", (0.1, 0.2, 0.5)), seg=8)
            for k, (dx, dy) in enumerate(((-0.06, 0.05), (0.07, 0.0))):
                b.cyl(0.014, 0.5, (0.3 + dx, ty + dy, DZ + 0.95), STEEL, seg=5); b.box((0.05, 0.12, 0.07), (0.3 + dx, ty + dy + 0.03, DZ + 1.2), INK)
            self.boxes.append((V(0, ty, DZ + 0.5), V(0.5, 0.21, 0.5)))
        else:                                               # the big orange cooler, no branding
            b.cyl(0.36, 0.72, (0, ty, DZ + 0.36), ORNG, seg=10); b.cyl(0.38, 0.1, (0, ty, DZ + 0.77), WHT, seg=10)
            b.cyl(0.1, 0.05, (0, ty, DZ + 0.84), WHT, seg=8); b.box((0.08, 0.08, 0.08), (0, ty - 0.39, DZ + 0.14), WHT)
            for sx in (-1, 1):
                for k in range(3):
                    b.cyl(0.045, 0.12, (sx * 0.5, ty - 0.24 + k * 0.2, DZ + 0.06), WHT, seg=7)
            self.boxes.append((V(0, ty, DZ + 0.4), V(0.36, 0.36, 0.42)))
        self.o = b.done(); self.lights = []
        if big:
            for sx, on, off in ((-1, LR, LOFFR), (1, LB_, LOFFB)):
                pr = []
                for m in (on, off):
                    q = STR.Batch(name + "li"); q.box((w * 0.42, 0.2, 0.13), (sx * w * 0.23, nose - 0.12, DZ + ch + 0.125), m); o = q.done()
                    o.parent = self.o; o.matrix_parent_inverse.identity(); pr.append(o)
                self.lights.append(pr)

    def put(self, x, y, face, t=0.0, z=0.0):
        self.o.location = (x, y, z + 0.008 * math.sin(t * 23)); self.o.rotation_euler = (0, 0, -math.radians(face))
        for k, (on, off) in enumerate(self.lights):
            lit = (int(t * 7) + k) % 2 == 0
            on.hide_render = not lit; off.hide_render = lit

    def drive(self, g, x, y, face, t, ex, look_=None):
        """driver stands on the deck, both hands on the wheel, calm legs"""
        self.put(x, y, face, t)
        g.set_face(ex); MC.act(g, MC.IDLE, 0.4 + 0.25 * t, x, y, face, hold=self.hold, amp=0.5, look=look_)
        g.root.location.z = DZ + 0.008 * math.sin(t * 23)
        g.deck = self


QC = Cart("qcart", QB, WHEEL_HOLD, 1.25, 1.0, -1.25)
GC = Cart("gcart", BIG, BIG_HOLD, 1.5, 1.2, -1.35, big=True)
CARTS = [QC, GC]


def attach(o, g, side="R", off=(0, 0, 0), rot=(0, 0, 0)):
    o.parent = g.limbs[side]["hand"]; o.matrix_parent_inverse.identity(); o.location = off; o.rotation_euler = rot


PARK = V(0, -3000, -500)


def reset():
    for p in PEOPLE:
        p.root.location = PARK; p.root.rotation_euler = (0, 0, 0); p.deck = None; p.lying = False
    for o in HAND_PROPS:
        o.parent = None; o.matrix_parent_inverse.identity(); o.location = PARK; o.rotation_euler = (0, 0, 0)
    for c in CARTS:
        c.o.location = PARK
    for o in [o for o, _, _ in BAN] + [o for o, _ in PAPER]:
        o.location = PARK; o.rotation_euler = (0, 0, 0)
    BALL.location = PARK
    for k, j in enumerate(JS):
        j.location = V(RK.x, RK.y - 0.75 + 0.75 * k, 1.73); j.rotation_euler = (0, 0, 0)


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


REFPAD = {"L": ((0.05, 0.55, -0.8), (0.35, 0.95, 0.15))}


def refpose(t, x, y, face, ex, clip=MC.IDLE, **k):
    REF.set_face(ex); h = dict(REFPAD); h.update(k.pop("hold", {}))
    MC.act(REF, clip, t * 0.7, x, y, face, hold=h, amp=0.6, **k); attach(PAD, REF, "L", (0.02, 0.05, -0.06), (math.radians(65), 0, 0))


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


# ================================================================ timing marks
L = LS
LOS = own(38)
QP = V(0.0, LOS - 5.0); RP = V(-1.9, LOS - 5.6)
ft_ = face_to
T_five = W("00_hook", "five"); T_thr = W("01_pick", "throws") ; T_wrong = W("01_pick", "wrong")
T_runs = W("03_cart", "runs"); T_three = W("03_cart", "three"); T_jack = W("03_cart", "carjacks"); T_mid = W("03_cart", "mid")
T_flat = W("04_coach", "flattens"); T_change = W("06_nar", "change"); T_steal = W("07_swap", "steals"); T_jers = W("07_swap", "jersey")
T_stars = W("07_swap", "stars"); T_dis = W("07_swap", "disappear")
WHIPS = []


def whip(t):
    if t not in WHIPS:
        WHIPS.append(t)
    return t


# ================================================================ shots
def lineup(t, freeze=False):
    for k, g in enumerate(OL):
        stand(g, t + k * 0.4, (k - 1) * 1.7, LOS - 0.8, 0, "determined", MC.CROUCH, 1.0)
    for k, g in enumerate(DF[1:]):
        stand(g, t + k * 0.7, (-1.0, 1.0)[k], LOS + 0.9, 180, "stern", MC.CROUCH, 1.0)


def s00_hook(t):
    """through the line to the quarterback"""
    lineup(t); stand(QB, t, QP.x, QP.y, 0, "determined", amp=0.8)
    c = CO.Op((3.0, LOS + 2.7, 2.5), (0, QP.y + 0.3, 1.45), 27, t, 1).push(-0.3, T_five, 0.5).orbit(-0.3, T_five, 14).crane(0, T_five, -0.35)
    return c.punch(W("00_hook", "star"), 1.18, 0.25, 0.7, 0.7)


def s00_tease(t):
    """the big ref from behind, watching the game from the end zone"""
    lineup(t); stand(QB, t, QP.x, QP.y, 0, "determined", amp=0.8)
    p = V(1.0, -(GL) - 2.0)
    stand(BIG, t, p.x, p.y, 0, "stern", MC.ARMS, 1.0)
    t0 = L["00_hook"]; a = T_five
    return CO.Op((2.0, p.y - 3.4, 0.7), (p.x - 0.1, p.y, 1.75), 27, t, 2).crane(a, a + 3, 1.0).push(a, a + 3, 0.15).orbit(a, a + 3, -14)


CATCH = V(3.2, LOS + 9.0)
T_rel = T_thr + 0.35; T_cat = T_wrong


def s01_pick(t):
    lineup(t)
    D = DF[0]
    aim_ = face_to(QP, CATCH)
    if t < T_rel - 0.5:                                    # dropback set: ball held at the chest
        stand(QB, t, QP.x, QP.y, aim_, "determined", hold={"R": ((-0.25, 0.7, -0.6), (-0.5, 0.75, 0.55)), "L": ((0.25, 0.7, -0.6), (0.5, 0.75, 0.55))})
    else:
        stand(QB, t - (T_rel - 0.5), QP.x, QP.y, aim_, "determined" if t < T_rel + 0.3 else "shocked", MC.THROW, 1.0)
    up = {"L": ((0.1, 0.9, 0.35), (0.35, 0.8, 0.5)), "R": ((-0.1, 0.9, 0.35), (-0.35, 0.8, 0.5))}
    tuck = {"R": ((0.15, 0.35, -0.9), (-0.55, 0.8, 0.15))}
    f = face_to(CATCH, QP)
    stand(D, t, CATCH.x, CATCH.y, f, "determined" if t < T_cat else "hyped", hold=up)
    WD.settle(); bpy.context.view_layer.update()
    if t < T_rel:
        h = QB.limbs["R"]["hand"].matrix_world.translation; BALL.location = h + V(0, 0, 0.06); spiral(t, (0.3, 1, 0.2))
    else:
        hs = [D.limbs[k]["hand"].matrix_world.translation for k in "LR"]; tgt = (hs[0] + hs[1]) / 2
        if t < T_cat:
            u = clamp((t - T_rel) / (T_cat - T_rel)); p = ball_arc(QP + V(0.3, 0.3, 1.9), tgt, u, 1.5)
            d = (ball_arc(QP + V(0.3, 0.3, 1.9), tgt, min(1, u + 0.02), 1.5) - p); BALL.location = p; spiral(t, d if d.length > 1e-4 else (0, 1, 0))
        else:
            BALL.location = tgt; spiral(t, (1, 0, 0.1))
    if t < T_rel + 0.22:                                   # front of the QB, moving round
        a = L["01_pick"]
        return CO.Op((1.9, LOS - 0.2 + 2.2, 2.0), (QP.x, QP.y, 1.55), 30, t, 3).push(a, T_rel, 0.22).orbit(a, T_rel, -12)
    # over the catch: the ball comes in and the camera tilts down with it
    c = CO.Op(at(CATCH, f, 3.6, -1.5, 1.7), (CATCH.x, CATCH.y, 1.75), 28, t, 4)
    c.tgt = list(BALL.location.lerp(V(CATCH.x, CATCH.y, 1.65), 0.35 + 0.65 * CO.ramp(t, T_rel, T_cat)))
    return c.push(T_cat, T_cat + 1.4, 0.18).jolt(T_cat, 1.2).whip_out(whip(L["01_ref"] - 0.12), -1)


def refscene(t, qface="shocked", rface="stare", qclip=MC.IDLE, qamp=0.6):
    refpose(t, RP.x, RP.y, face_to(RP, QP), rface); stand(QB, t, QP.x, QP.y, face_to(QP, RP), qface, qclip, qamp)
    for k, g in enumerate(OL):
        stand(g, t + k, 2.6 + k * 1.5, LOS - 2.0 - 0.5 * k, face_to((2.6 + k * 1.5, LOS - 2), QP), ("shocked", "flop", "sad")[k])


def s01_ref(t):
    refscene(t); f = face_to(RP, QP); a = L["01_ref"]
    return CO.Op(at(RP, f, 2.5, 1.3, 1.6), head(REF, -0.12), 34, t, 5).whip_in(whip(a - 0.12), -1).push(a + 0.2, a + 2.4, 0.16)


def s02_qb(t):
    a = L["02_qb"]; tp = W("02_qb", "pick")
    refscene(t, "stern" if t < W("02_qb", "for") else "shocked", qclip=MC.IDLE)
    f = face_to(QP, RP)
    return CO.Op(at(QP, f, 2.7, -1.5, 1.7), head(QB, -0.1), 32, t, 6).orbit(a, a + 2, 12).punch(tp, 1.42, 0.16)


def s02_ref(t):
    refscene(t); f = face_to(RP, QP); a = L["02_ref"]
    return CO.Op(at(RP, f, 2.1, 0.9, 1.62), head(REF, -0.06), 36, t, 7).push(a, a + 2.4, 0.3)


# ---- the carjack. sideline lane on the home side; the cart rolls toward +y
LX = HW + 2.4
CJ = V(LX, -8.0)                                            # where the carjack happens
HOP = 0.4


def s03_run(t):
    """he bolts; camera tracks beside him"""
    refpose(t, RP.x, RP.y, 70, "stare")
    a = L["03_cart"] - 0.12
    s = V(1.0, LOS - 5.0); d = V(1.0, 0.12).normalized(); p = s + d * 6.2 * (t - a)
    stand(QB, t, p.x, p.y, face_to((0, 0), d), "scared", MC.SPRINT, 1.0)
    c = CO.Op((p.x + 4.0, p.y + 1.5, 1.5), (p.x, p.y, 1.35), 29, t, 8).orbit(a, T_jack, -30)
    return c.punch(T_three, 1.15, 0.2, 0.6)


T_JA = T_jack - 0.55                                       # cut to the cart
T_HIT = T_jack + 0.25


def cart_y(t):
    return CJ.y + 2.2 * (t - T_HIT) if t < T_HIT + 0.5 else CJ.y + 1.1 + 2.2 * (t - T_HIT - 0.5) + 2.6 * (t - T_HIT - 0.5) ** 2


def s03_jack(t):
    cy = cart_y(t)
    if t < T_HIT:                                          # QB sprints in from the field side, water boy has no idea
        QC.drive(WB, LX, cy, 0, t, "bored")
        u = clamp((T_HIT - t) / 0.8); x = LX - 1.35 - 4.6 * u
        stand(QB, t, x, cy - 0.1, 90, "determined", MC.SPRINT, 1.0)
    else:
        a = t - T_HIT
        QC.put(LX, cy, 0, t)
        k = clamp(a / HOP)                                 # QB hops onto the deck
        if k < 1:
            QB.set_face("determined"); MC.act(QB, MC.IDLE, 0.4, LX - 1.35 * (1 - CO.ease(k)), cy, 90 * (1 - k), hold=WHEEL_HOLD, amp=0.5)
            QB.root.location.z = DZ * k + 0.45 * math.sin(math.pi * k)
        else:
            QC.drive(QB, LX, cy, 0, t, "hyped")
        f = clamp(a / 0.6)                                 # water boy leaves by the other side and lands clear of it
        WB.set_face("shocked"); wx = LX + 0.75 + 1.35 * CO.ease(min(1, f * 1.15 + 0.12)); wy = CJ.y + 0.6 * f
        lie(WB, "Hit_Knockback", a * 1.0, wx, wy, -90, z=max(0.0, DZ * (1 - f)) + 0.9 * math.sin(math.pi * min(1, f)) * (f < 1))
    c = CO.Op((LX + 1.4, CJ.y + 7.6, 2.3), (LX + 0.75, CJ.y + 0.3, 1.1), 27, t, 9)     # wide enough to keep the water boy whole
    c.orbit(T_JA, T_HIT + 1.0, -14).refocus(T_HIT + 0.8, T_HIT + 1.7, (LX, cy + 0.2, 1.5), pos=(LX - 1.3, cy + 5.0, 1.8))
    return c.jolt(T_HIT, 1.0)


def s03_ref(t):
    """he never turns round"""
    a = L["03_ref"] - 0.12; te = L["04_qb"] - 0.12
    p = V(HW - 1.0, 4.0); refpose(t, p.x, p.y, -90, "stare")
    u = (t - a) / (te - a); QC.drive(QB, p.x + 3.6, lerp(-5.5, 13.0, u), 0, t, "scared")
    return CO.Op(at(p, -90, 2.9, -0.9, 1.75), head(REF, -0.12), 28, t, 10).push(a, te, 0.24)


V_ = 7.5


def s04_qb(t):
    a = L["04_qb"] - 0.12; y = -14 + V_ * (t - a)
    QC.drive(QB, LX, y, 0, t, "shocked")
    c = CO.Op((LX - 1.0, y + 3.5, 1.75), (LX, y, 1.75), 26, t, 11).orbit(a, a + 2.2, 24).push(a, a + 2, 0.12)
    return c.punch(W("04_qb", "bad"), 1.22, 0.18)


CO_Y = 22.0
T_BONK = T_flat + 0.12


def coach_scene(t):
    """cart brakes on contact: the nose stops where the coach was standing"""
    stop = CO_Y - QC.nose - 0.36
    y = stop - 7.0 * (T_BONK - t) if t < T_BONK else stop
    QC.drive(QB, LX, y, 0, t if t < T_BONK + 0.1 else T_BONK, "shocked" if t < T_BONK + 0.5 else "scared", look_=(0, -16) if t > T_BONK + 0.7 else None)
    if t < T_BONK:
        near = t > T_BONK - 0.35
        stand(COACH, t, LX, CO_Y, 180, "shocked" if near else "stern", hold={"L": ((0.05, 0.5, -0.85), (0.4, 0.95, 0.2))})
        attach(CLIPB, COACH, "L", (0.02, 0.08, -0.06), (math.radians(65), 0, 0))
    else:
        b_ = t - T_BONK; s = CO.ease(b_ / 0.7) * 1.5
        COACH.set_face("flop"); lie(COACH, "Hit_Knockback", b_ * 0.95, LX, CO_Y + 0.25 + s, 180, z=0.55 * math.sin(math.pi * clamp(b_ / 0.55)))
        CLIPB.location = V(LX - 0.7 - 0.6 * s, CO_Y + 0.6 + 0.4 * s, max(0.03, 1.1 + 2.2 * b_ - 4.9 * b_ * b_)); CLIPB.rotation_euler = (min(b_, 0.75) * 9 + 0.1, 0, b_ if b_ < 0.75 else 0.75)
        if b_ > 0.7:
            CLIPB.rotation_euler = (math.pi / 2, 0, 0.75)
    for k, o_ in enumerate(PAPER):                         # playbook pages everywhere
        o, d = o_
        if t >= T_BONK:
            b_ = t - T_BONK; z = 1.2 + 2.6 * d.z * b_ - 1.7 * b_ * b_
            o.location = V(LX - 0.3 + 1.5 * d.x * min(b_, 1.6), CO_Y + 0.5 + 1.5 * d.y * min(b_, 1.6) + 0.6 * min(b_, 1), max(0.02, z))
            o.rotation_euler = (b_ * 5 * d.x + k, b_ * 4 * d.y, k) if z > 0.02 else (math.pi / 2, 0, k)


def s04_coach(t):
    coach_scene(t); a = L["04_coach"] - 0.12
    c = CO.Op((LX - 4.9, CO_Y - 2.6, 1.9), (LX, CO_Y - 0.3, 1.1), 28, t, 12).orbit(a, a + 2.6, -20).refocus(T_BONK, T_BONK + 1.0, (LX, CO_Y + 0.8, 0.95), lens=26)
    return c.jolt(T_BONK, 1.8)


def s05_qb(t):
    coach_scene(t); a = L["05_qb"] - 0.12; y = CO_Y - QC.nose - 0.36
    c = CO.Op((LX - 1.3, y + 3.0, 1.85), (LX, y, DZ + 1.36 * QB.s), 28, t, 13).push(a, a + 2.6, 0.3)
    return c.punch(W("05_qb", "five"), 1.25, 0.2)


# ---- the five-star ref
T_BURST = L["05_big"] + 0.05


def s05_big(t):
    a = t - T_BURST; y0 = TY + 1.6
    y = y0 - GC.nose + 7.5 * a
    GC.drive(BIG, TX, y, 0, t, "stern" if a < 0 else "shocked")
    for o, i, j in BAN:                                    # banner stands in the mouth, tears open from the middle
        x, z = (i - 2) * 0.8, 0.36 + j * 0.7
        if a < 0:
            o.location = V(TX + x, y0 + 0.02, z)
        else:
            sp = 2.5 + (i * 7 + j * 3) % 4; dx = (x if abs(x) > 0.1 else (0.5 if j % 2 else -0.5))
            yy = y0 + 0.05 + 8.6 * a / (1 + 1.3 * a) + 0.2 * sp * min(a, 1)
            o.location = V(TX + x + math.copysign(1.0, dx) * (1.3 + sp * 0.7) * min(a, 1.4) + 0.0, yy, max(0.03, z + (3.4 + sp * 0.5) * a - 4.9 * a * a))
            o.rotation_euler = (a * sp * 1.6, a * sp, a * sp * 0.7) if o.location.z > 0.03 else (math.pi / 2, 0, i + j)
    te = L["06_qb"] - 0.12; cut = T_BURST + 0.62 * (te - T_BURST)
    if t < cut:                                            # wide: he comes at us, streamer cam on the burst
        c = CO.Op((TX + 2.8, y0 + 9.2, 1.0), (TX, max(y, y0 - 1) + 0.4, 1.75), 26, t, 14)
        return c.streamer(T_BURST - 0.05, cut).jolt(T_BURST, 1.2)
    c = CO.Op((TX - 1.0, y + 4.2, 1.9), (TX, y, DZ + 1.36 * BIG.s), 30, t, 15)     # riding in front of his face
    return c.push(cut, te, 0.22).orbit(cut, te, -14)


def s06_qb(t):
    a = L["06_qb"] - 0.12; te = L["06_nar"] - 0.12; y = -20 + V_ * (t - a); x = 6.0
    QC.drive(QB, x, y, 0, t, "scared" if t < W("06_qb", "five") else "shocked")
    GC.drive(BIG, x - 2.5, y - 5.4 + 0.8 * CO.ramp(t, a, te), 0, t, "stern")
    for k, g in enumerate((OL[0], DF[1], OL[2], DF[2])):    # players along the lane, well clear of it
        p = V(x + (3.6 if k % 2 else -6.4), -12 + 6.5 * k); stand(g, t + k, p.x, p.y, face_to(p, (x, y)), "shocked")
    c = CO.Op((x + 1.2, y + 3.6, 2.05), (x - 0.7, y - 1.0, 1.7), 25, t, 16).pull(a, te, 0.4).crane(a, te, 0.5)
    return c.whip_out(whip(te), 1)


# ---- the jersey
SP = RK + V(1.0, 0.0)                                       # QB's spot at the rack


def s06_nar(t):
    a = L["06_nar"] - 0.12
    f = -90
    x = SP.x + 3.4 * (1 - CO.ramp(t, a, T_change - 0.05)) + 0.2
    if x > SP.x + 0.24:
        stand(QB, t, x, SP.y - 0.05 + 1.3 * 0, f, "scared", MC.WALK, 1.0)
    else:
        stand(QB, t, x, SP.y - 0.05, -30, "smug")
    c = CO.Op((RK.x + 2.9, RK.y + 4.4, 1.9), (RK.x + 0.5, RK.y + 0.2, 1.3), 27, t, 17).whip_in(whip(a), 1)
    return c.push(a + 0.2, T_change + 0.8, 0.2).orbit(a, T_change + 1.2, -16)


T_POOF = T_jers + 0.15
LINE = [(DF[0], -1.5), (None, 0.0), (DF[1], 1.7), (DF[2], 3.3)]


def s07_swap(t):
    a = L["07_swap"] - 0.12
    if t < T_POOF:
        u = CO.ramp(t, T_steal - 0.1, T_steal + 0.35)
        hold = {"R": (V(0.2, 0.25, -0.95).lerp(V(-0.1, 0.9, 0.15), u), V(0.2, 0.4, -0.9).lerp(V(-0.1, 1.0, 0.25), u))}
        stand(QB, t, SP.x + 0.2, SP.y, -90, "smug", hold=hold, look=(55, 0))
        if t > T_steal + 0.35:                              # comes off the rack in his hand
            WD.settle(); bpy.context.view_layer.update()
            k = CO.ramp(t, T_steal + 0.35, T_jers); JS[1].location = QB.limbs["R"]["hand"].matrix_world.translation + V(0.02 - 0.12 * k, 0, -0.02)
        c = CO.Op((SP.x + 0.9, SP.y + 3.6, 1.7), (SP.x - 0.1, SP.y, 1.4), 27, t, 18).orbit(a, T_POOF, -18).push(a, T_POOF, 0.12)
        return c
    # blue now, standing in their line like he was always there
    b0 = t - T_POOF
    JS[1].location = PARK
    bench(t, "smug")
    c = CO.Op((SP.x + 5.4, SP.y + 1.9, 1.75), (SP.x + 0.6, SP.y + 0.3, 1.4), 27, t, 19).orbit(T_POOF, L["08_big"], -22).push(T_POOF, T_dis, 0.2)
    return c.punch(T_dis, 1.22, 0.25)


def bench(t, ex, clip=MC.ARMS):
    for g, dy in LINE:
        g = g or QBB
        q = g is QBB
        stand(g, t * 0.8 + dy, SP.x + 0.6, SP.y + dy, 90, ex if q else ("bored", "stare", "neutral")[DF.index(g)], clip if q else MC.ARMS, 1.0)


# ---- the ruling, a few steps out on the field
R2P = V(-(HW - 4.5), -1.0); B2P = V(-(HW - 4.5), 1.4)


def ruling(t, bface, rface, rhold=None):
    bench(t, "smug"); JS[1].location = PARK
    stand(BIG, t * 0.7, B2P.x, B2P.y, face_to(B2P, R2P), bface, amp=0.5)
    refpose(t, R2P.x, R2P.y, face_to(R2P, B2P), rface, hold=rhold or {}, look=None)
    GC.put(B2P.x + 4.2, B2P.y + 3.4, -20, t)


def s08_big(t):
    a = L["08_big"] - 0.12; ruling(t, "stern" if t < W("08_big", "their") else "shocked", "stare")
    c = CO.Op((R2P.x + 2.3, R2P.y - 1.0, 1.95), (B2P.x + 0.1, B2P.y - 0.25, 2.15), 29, t, 20).push(a, a + 2.8, 0.16).orbit(a, a + 3, -12)
    return c.punch(W("08_big", "their"), 1.22, 0.2)


def s08_ref(t):
    a = L["08_ref"] - 0.12; tc = W("08_ref", "completion"); sm = W("08_ref", "that's", 1)
    u = CO.ramp(t, tc - 0.3, tc)
    ruling(t, "shocked", "stare" if t < sm else "smug", rhold={"R": (V(0.2, 0.1, -0.95).lerp(V(0.8, 0.3, 0.55), u), V(0.2, 0.25, -0.9).lerp(V(0.15, 0.2, 0.95), u))})
    f = face_to(R2P, B2P)
    c = CO.Op(at(R2P, f, 2.0, 2.0, 1.65), head(REF, -0.1), 28, t, 21).push(a, tc - 0.2, 0.2).orbit(a, tc, 10)
    return c.punch(tc, 1.45, 0.18)


def s09_end(t):
    a = L["09_end"] - 0.12; JS[1].location = PARK
    for g, dy in LINE:
        g = g or QBB
        if g is QBB:
            stand(g, t, SP.x + 2.2, SP.y, 90, "hyped", MC.DANCE, 1.0)
        else:
            stand(g, t + dy, SP.x + 0.6, SP.y + dy * 1.25, 90, ("hyped", "hyped", "bored")[DF.index(g)], MC.YES if DF.index(g) < 2 else MC.ARMS, 0.8)
    p = V(SP.x + 4.1, SP.y - 0.7); COACH.set_face("flop"); lie(COACH, "Hit_Knockback", 0.68, p.x, p.y, 180)
    c = CO.Op((SP.x + 5.0, SP.y - 0.6, 1.7), (SP.x + 2.2, SP.y, 1.5), 30, t, 22)
    return c.pull(a, a + 2.2, 1.0).crane(a, a + 2.2, 0.9).orbit(a, a + 3, 14)


SHOTS_ = [("s00_hook", None, s00_hook), ("s00_tease", T_five - 0.12, s00_tease), ("s01_pick", L["01_pick"] - 0.12, s01_pick), ("s01_ref", L["01_ref"] - 0.12, s01_ref),
          ("s02_qb", L["02_qb"] - 0.12, s02_qb), ("s02_ref", L["02_ref"] - 0.12, s02_ref), ("s03_run", L["03_cart"] - 0.12, s03_run), ("s03_jack", T_JA, s03_jack),
          ("s03_ref", L["03_ref"] - 0.12, s03_ref), ("s04_qb", L["04_qb"] - 0.12, s04_qb), ("s04_coach", L["04_coach"] - 0.12, s04_coach), ("s05_qb", L["05_qb"] - 0.12, s05_qb),
          ("s05_big", L["05_big"] - 0.25, s05_big), ("s06_qb", L["06_qb"] - 0.12, s06_qb), ("s06_nar", L["06_nar"] - 0.12, s06_nar), ("s07_swap", L["07_swap"] - 0.12, s07_swap),
          ("s08_big", L["08_big"] - 0.12, s08_big), ("s08_ref", L["08_ref"] - 0.12, s08_ref), ("s09_end", L["09_end"] - 0.12, s09_end)]


def shot(fn):
    def f(t):
        reset(); c = fn(t); WD.settle(); c.shoot()
    return f


_st = [0.0 if s is None else s for n, s, f in SHOTS_]
SHOTS = [(n, _st[i], _st[i + 1] if i + 1 < len(_st) else DUR, shot(f), False) for i, (n, s, f) in enumerate(SHOTS_)]
json.dump([[n, a, b] for n, a, b, f, s in SHOTS], open(os.path.join(HERE, "shots.json"), "w"))
json.dump(dict(whips=[L["01_ref"] - 0.12, L["06_nar"] - 0.12], cat=T_cat, hit=T_HIT, bonk=T_BONK, burst=T_BURST, poof=T_POOF, dis=T_dis, three=T_three, rel=T_rel),
          open(os.path.join(HERE, "marks.json"), "w"))


# ================================================================ checks
def each(step):
    for n, a, b, f, s in SHOTS:
        t = a + 0.02
        while t < b:
            f(t); bpy.context.view_layer.update(); yield n, t
            t += step


def audit(step=0.12):
    """limbs in bodies, in carts, under the deck or the floor; bodies too close; anyone or the lens inside a cart"""
    probs = {}

    def add(k, t):
        probs.setdefault(k, []).append(round(t, 2))
    rack = (V(RK.x, RK.y, 0.87), V(0.05, 1.2, 0.88))
    for n, t in each(step):
        live = [p for p in PEOPLE if p.root.location.z > -100]
        for pr in MC.check(live, [rack]):
            add(f"{n}: {pr}", t)
        for i, p in enumerate(live):
            for q in live[i + 1:]:
                d = (p.hips.matrix_world.translation - q.hips.matrix_world.translation).to_2d().length
                if d < 0.32 * (p.s * p.build + q.s * q.build):
                    add(f"{n}: {p.root.name}/{q.root.name} too close", t)
        for c in CARTS:
            if c.o.location.z < -100:
                continue
            inv = c.o.matrix_world.inverted()
            for p in live:
                pts = MC._pts(p) + [(p.hips.matrix_world.translation, 0.12 * p.s, "hips"), (p.torso.matrix_world @ V(0, 0, 0.25 * p.s), 0.14 * p.s, "torso"), (p.neck.matrix_world @ V(0, 0, 0.3 * p.s), 0.18 * p.s, "head")]
                for w, r, nm in pts:
                    l = inv @ w
                    for k, (bc, hs) in enumerate(c.boxes):
                        if all(abs(l[i] - bc[i]) < hs[i] + r * 0.6 - 0.02 for i in range(3)):
                            add(f"{n}: {p.root.name}.{nm} in {c.o.name}[{('deck', 'cowl', 'load')[k]}]", t); break
            e = inv @ WD.CAM.matrix_world.translation
            if abs(e.x) < c.w / 2 + 0.2 and c.tail - 0.2 < e.y < c.nose + 0.2:
                add(f"{n}: camera inside {c.o.name}", t)
        for nm in CO.crowding(live, 0.75):
            add(f"{n}: lens crowded by {nm}", t)
    for pr, ts in sorted(probs.items(), key=lambda x: -len(x[1])):
        print("CLIP", pr, "x", len(ts), ts[:5], flush=True)
    print("audit done", len(probs), "problems", flush=True)


LEAD = {"s00_hook": [QB], "s01_ref": [REF], "s02_qb": [QB], "s02_ref": [REF], "s03_ref": [REF], "s03_run": [QB], "s04_qb": [QB], "s05_qb": [QB], "s05_big": [BIG], "s06_qb": [QB, BIG],
        "s07_swap": [QB, QBB], "s08_big": [BIG], "s08_ref": [REF], "s09_end": [QBB], "s06_nar": [QB], "s03_jack": [QB, WB], "s04_coach": [COACH, QB], "s01_pick": [QB, DF[0]]}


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
