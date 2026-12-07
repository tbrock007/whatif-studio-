"""Ep43: The monster dances first. Blocky game-avatar town, a giant purple fur monster, real dance motion capture
(CMU Graphics Lab Motion Capture Database, mocap.cs.cmu.edu) on every dancer.  python3 scene.py multi|times|plan ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="street")
from world import *
import world as WD
import street as STR
from brand import smat, ico as _bico


def ico(r, loc, m, parent=None, sub=2):
    return _bico('ico', r, loc, m, parent, sub)
from mathutils import Matrix, Euler, Vector, Quaternion
from r6 import R6, rbox
from r6b import R6B
import mocap_rig as MR
import bmesh
import random as _rnd
TAU = 2 * math.pi

TM = json.load(open(os.path.join(HERE, "timing.json"))) if os.path.exists(os.path.join(HERE, "timing.json")) else [{"id": "x", "start": 0, "end": 60}]
DUR = TM[-1]["end"] + 1.2
WJ = json.load(open(os.path.join(HERE, "words.json"))) if os.path.exists(os.path.join(HERE, "words.json")) else {}
LS = {ln["id"]: ln["start"] for ln in TM}
WD.CAM.data.clip_end = 3000
WD.ball.hide_render = True
for _c in WD.ball.children_recursive:
    _c.hide_render = True
WD.ball.location = (0, -3000, -500)
_R = _rnd.Random(43)
_bg = next(n for n in bpy.context.scene.world.node_tree.nodes if n.type == "BACKGROUND")
_bg.inputs[0].default_value = (0.38, 0.66, 0.98, 1)                          # bright blue game sky


def V(x, y, z=0.0):
    return Vector((x, y, z))


def W(lid, word, nth=0):
    hits = [s for s, e, w in WJ.get(lid, []) if word.lower() in w.lower()]
    return LS.get(lid, 0.0) + hits[min(nth, len(hits) - 1)] if hits else LS.get(lid, 0.0)


def L(lid):
    return LS.get(lid, 0.0)


def M(n, c):
    return smat(n + str(c), c, "slab")


def fwd(face):
    return V(math.sin(math.radians(face)), math.cos(math.radians(face)), 0)


def cam(pos, tgt, lens, amp=0.0, t=0.0):
    p, q = Vector(pos), Vector(tgt)
    if amp > 0:
        p += Vector((math.sin(t * 7.1), math.sin(t * 5.3 + 1.0), math.sin(t * 6.7 + 2.0))) * amp
        q += Vector((math.sin(t * 4.3 + 0.5), math.sin(t * 5.9 + 1.5), math.sin(t * 3.7 + 2.5))) * amp * 1.2
    look(tuple(p), tuple(q), lens)


def ease(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def lerp(a, b, u):
    return a + (b - a) * u


# ================================================================ the town square
SB = STR.Batch("square")
STONE = M("stone", (0.78, 0.74, 0.68)); STONE2 = M("stone2", (0.7, 0.66, 0.6))
CARPET = M("carpet", (0.86, 0.12, 0.1)); GOLD = M("gold", (0.98, 0.78, 0.2)); GOLD2 = M("gold2", (0.95, 0.62, 0.12))
SB.box((300, 300, 0.2), (0, 0, -0.1), STONE)
for i in range(-30, 31):
    SB.box((0.05, 120, 0.01), (i * 2.0, 0, 0.005), STONE2)
    SB.box((120, 0.05, 0.01), (0, i * 2.0, 0.005), STONE2)
SB.box((36, 30, 0.04), (0, 2, 0.03), CARPET)                                  # the red carpet
SB.cyl(4.2, 0.05, (0, 0, 0.055), GOLD2, seg=40)                               # the dance circle
SB.cyl(3.7, 0.06, (0, 0, 0.06), GOLD, seg=40)
# town hall: columns, steps, pediment, behind the stage
HALL_Y = 15.0
HW_ = M("hallw", (0.93, 0.86, 0.72)); HR_ = M("hallr", (0.55, 0.25, 0.18)); COL = M("col", (0.96, 0.93, 0.86))
SB.box((26, 10, 12), (0, HALL_Y + 5, 6), HW_)
for i in range(3):
    SB.box((22 - i * 1.0, 1.0, 0.35), (0, HALL_Y - 0.5 - i * 0.6 * 0 - i * 0.9, 0.17 + i * 0.35), STONE2)
for i in range(6):
    SB.cyl(0.55, 9.0, (-8.75 + i * 3.5, HALL_Y - 0.6, 4.5), COL, seg=16)
SB.box((22, 2.0, 1.0), (0, HALL_Y - 0.6, 9.4), COL)
SB.box((24, 10.5, 0.6), (0, HALL_Y + 5, 12.2), HR_)
for k in range(5):                                                            # stepped pediment
    SB.box((20 - k * 4, 1.2, 0.8), (0, HALL_Y - 0.3, 10.3 + k * 0.8), COL)
for i in range(4):
    for j in range(2):
        SB.box((2.0, 0.2, 2.6), (-7.5 + i * 5, HALL_Y - 0.05, 3.0 + j * 4.2), M("hallwin", (0.3, 0.42, 0.55)))
SB.box((3.0, 0.2, 4.0), (0, HALL_Y - 0.05, 2.0), M("halldoor", (0.42, 0.26, 0.16)))
# colourful town houses round the square
FAC = [(0.92, 0.55, 0.45), (0.95, 0.85, 0.55), (0.55, 0.75, 0.88), (0.85, 0.6, 0.75), (0.65, 0.82, 0.6), (0.95, 0.72, 0.4),
       (0.8, 0.8, 0.85), (0.98, 0.95, 0.85)]
WIN = M("win", (0.25, 0.35, 0.48)); TRIM = M("trim", (0.97, 0.97, 0.95)); ROOF = M("roofs", (0.45, 0.22, 0.16))


def facade(x, y, w, h, rz, col, door=True):
    """a narrow town house facing the square; rz rotates it to face the centre"""
    R_ = Matrix.Rotation(rz, 3, "Z")
    def at(dx, dy, dz):
        return tuple(Vector((x, y, 0)) + R_ @ Vector((dx, dy, dz)))
    m = M("fac", col)
    SB.box((w, 6, h), at(0, 3, h / 2), m, rz=rz)
    rows, cols = int(h // 3.2), max(1, int(w // 2.4))
    for j in range(1, rows):
        for i in range(cols):
            dx = -w / 2 + (i + 0.5) * w / cols
            SB.box((1.1, 0.25, 1.6), at(dx, -0.02, j * 3.2 + 0.4), WIN, rz=rz)
            SB.box((1.4, 0.3, 0.18), at(dx, -0.04, j * 3.2 - 0.5), TRIM, rz=rz)
    if door:
        SB.box((1.4, 0.25, 2.4), at(0, -0.02, 1.2), M("door", (0.35, 0.22, 0.14)), rz=rz)
    for k in range(3):                                                          # stepped gable
        SB.box((w - k * w / 3.2, 6.0, 0.9), at(0, 3, h + 0.45 + k * 0.9), ROOF if k == 2 else m, rz=rz)


for k in range(7):                                                            # left side, facing +x
    facade(-22.0, -14 + k * 6.2, 6.0, _R.choice((10, 13, 16, 19)), -math.pi / 2, FAC[k % len(FAC)])
for k in range(7):                                                            # right side, facing -x
    facade(22.0, -14 + k * 6.2, 6.0, _R.choice((10, 13, 16, 19)), math.pi / 2, FAC[(k + 3) % len(FAC)])
for k in range(-3, 4):                                                        # far skyline behind the hall
    if k == 0:
        continue
    SB.box((8, 8, _R.choice((22, 28, 34))), (k * 11.0, 48 + abs(k) * 2, 14), M("tower", FAC[(k + 5) % len(FAC)]))
# the narrator's house (s09): a lone house across from the square with Mom's window
NHX, NHY = 120.0, 0.0
SB.box((60, 60, 0.2), (NHX, NHY, -0.09), M("lawn", (0.35, 0.62, 0.25)))
SB.box((9, 7, 7), (NHX, NHY + 3.5, 3.5), M("nhouse", (0.98, 0.9, 0.7)))
for k in range(4):
    SB.box((10 - k * 2.4, 7.4, 0.9), (NHX, NHY + 3.5, 7.45 + k * 0.9), ROOF)
SB.box((1.5, 0.3, 2.4), (NHX - 2.6, NHY - 0.02, 1.2), M("door", (0.35, 0.22, 0.14)))
WINLIT = M("winlit", (1.0, 0.9, 0.55))
SB.box((2.6, 0.2, 1.9), (NHX + 1.8, NHY - 0.02, 4.6), WINLIT)               # Mom's window, lit
SB.box((3.0, 0.35, 0.22), (NHX + 1.8, NHY - 0.1, 3.55), TRIM)
SB.box((3.0, 0.3, 0.18), (NHX + 1.8, NHY - 0.08, 5.62), TRIM)
SB.box((0.15, 0.3, 2.1), (NHX + 1.8, NHY - 0.08, 4.6), TRIM)
SB.box((2.6, 0.2, 1.9), (NHX - 2.4, NHY - 0.02, 4.6), WIN)
SQUARE = SB.done()
STR.sign_text("TOWN HALL", 0.9, (0.3, 0.2, 0.12), (0, HALL_Y - 1.65, 9.4))
# the banner: poles and a cloth sign hung over the stage edge
BAN_Y = 6.0
for sx in (-1, 1):
    cyl(0.18, 7.0, (sx * 4.6, BAN_Y, 3.5), M("pole", (0.4, 0.28, 0.18)), None, 10)
    cyl(0.32, 0.4, (sx * 4.6, BAN_Y, 7.1), GOLD, None, 10)
BANNER = cube((8.6, 0.08, 2.4), (0, BAN_Y, 5.6), M("cloth", (0.97, 0.96, 0.92)))
STR.sign_text("THE MONSTER", 0.85, (0.82, 0.1, 0.1), (0, BAN_Y - 0.06, 6.05))
STR.sign_text("DANCES FIRST", 0.85, (0.82, 0.1, 0.1), (0, BAN_Y - 0.06, 5.0))
# clouds
CLW = M("cloudw", (0.98, 0.98, 1.0))
for k in range(14):
    c = V(_R.uniform(-80, 80), _R.uniform(60, 140), _R.uniform(30, 55))
    for j in range(4):
        o = ico(_R.uniform(4, 8), c + V(_R.uniform(-8, 8), _R.uniform(-2, 2), _R.uniform(-1.5, 2)), CLW, None, 2)
# crowd: cheap blocky townsfolk round the carpet
SHIRTS = [(0.85, 0.15, 0.12), (0.15, 0.35, 0.8), (0.2, 0.6, 0.3), (0.95, 0.8, 0.2), (0.95, 0.95, 0.95), (0.5, 0.3, 0.7), (0.9, 0.5, 0.15)]
SKINS = [(0.98, 0.84, 0.62), (0.81, 0.6, 0.42), (0.55, 0.36, 0.22), (0.96, 0.78, 0.6), (0.68, 0.47, 0.3)]
CB = STR.Batch("crowd")
CROWD_HEADS = []
for side in (-1, 1):
    for row in range(3):
        for k in range(16):
            x = side * (9.0 + row * 1.6) + _R.uniform(-0.2, 0.2); y = -12 + k * 1.5 + _R.uniform(-0.2, 0.2)
            sk = M("sk", _R.choice(SKINS)); sh = M("sh", _R.choice(SHIRTS)); pn = M("pn", _R.choice(((0.15, 0.15, 0.2), (0.2, 0.3, 0.55), (0.35, 0.3, 0.25))))
            sc = _R.uniform(0.9, 1.05)
            CB.box((0.36 * sc, 0.36 * sc, 0.75 * sc), (x - 0.19 * sc, y, 0.37 * sc), pn); CB.box((0.36 * sc, 0.36 * sc, 0.75 * sc), (x + 0.19 * sc, y, 0.37 * sc), pn)
            CB.box((0.74 * sc, 0.38 * sc, 0.75 * sc), (x, y, 1.12 * sc), sh)
            CB.box((0.34 * sc, 0.36 * sc, 0.72 * sc), (x - 0.55 * sc, y, 1.12 * sc), sh); CB.box((0.34 * sc, 0.36 * sc, 0.72 * sc), (x + 0.55 * sc, y, 1.12 * sc), sh)
            CB.box((0.5 * sc, 0.46 * sc, 0.48 * sc), (x, y, 1.75 * sc), sk)
            CROWD_HEADS.append(V(x, y, 1.75 * sc))
for k in range(-6, 7):                                                        # front rows facing the stage from -y
    for row in range(2):
        x = k * 1.4 + _R.uniform(-0.15, 0.15); y = -13.5 - row * 1.6
        sk = M("sk", _R.choice(SKINS)); sh = M("sh", _R.choice(SHIRTS)); pn = M("pn", (0.18, 0.2, 0.3))
        CB.box((0.36, 0.36, 0.75), (x - 0.19, y, 0.37), pn); CB.box((0.36, 0.36, 0.75), (x + 0.19, y, 0.37), pn)
        CB.box((0.74, 0.38, 0.75), (x, y, 1.12), sh); CB.box((0.5, 0.46, 0.48), (x, y, 1.75), sk)
CROWD = CB.done()


# ================================================================ the monster
class Monster:
    """giant purple fur beast on the R6 skeleton layout, so the same dance capture drives it"""

    def __init__(self, name, height=11.0):
        st = height / 5.6; self.st = st; self.s = height / 1.8
        legL = 1.9 * st; torH = 2.2 * st; torW = 2.4 * st
        self.base_h = legL
        self.dims = dict(torW=torW, torD=1.3 * st, torH=torH, legL=legL, limbW=st)
        self.root = empty(name)
        self.hips = empty(name + "_hips", (0, 0, legL), self.root)
        self.torso = empty(name + "_torso", (0, 0, 0), self.hips)
        self.neck = empty(name + "_neck", (0, 0, torH), self.torso)
        F = [M("fur0", (0.42, 0.16, 0.62)), M("fur1", (0.55, 0.24, 0.78)), M("fur2", (0.32, 0.1, 0.48)), M("fur3", (0.66, 0.36, 0.88))]
        self.FUR = F
        self._fur(name + "_tor", (torW, 1.3 * st, torH), (0, 0, torH / 2), self.torso, 700, 0.9 * st)
        # head: a fur ball with a huge mouth, three glowing eyes and two horns
        hr = 1.25 * st
        self.head = empty(name + "_head", (0, 0, hr * 0.85), self.neck)
        self._fur(name + "_hd", (2.3 * hr, 2.0 * hr, 1.9 * hr), (0, 0, 0), self.head, 420, 0.6 * st, ball=True)
        mouth = M("maw", (0.12, 0.02, 0.08)); tooth = M("tooth", (0.98, 0.97, 0.92))
        mo = ico(1.0, (0, hr * 0.78, -hr * 0.2), mouth, self.head, 2); mo.scale = (hr * 0.95, hr * 0.35, hr * 0.62)
        bm = bmesh.new()
        for k in range(11):
            a = -1.0 + k * 0.2
            for up, zz in ((1, hr * 0.32), (-1, -hr * 0.72)):
                ln = (0.42 if k % 2 == 0 else 0.3) * hr
                c = Vector((a * hr * 0.88, hr * 0.98 + 0.02 * k % 2, zz))
                bmesh.ops.create_cone(bm, cap_ends=True, segments=5, radius1=0.09 * hr, radius2=0.0, depth=ln,
                                      matrix=Matrix.Translation(c + Vector((0, 0, -up * ln / 2))) @ Matrix.Rotation(math.pi if up > 0 else 0, 4, "X"))
        me = bpy.data.meshes.new(name + "_teeth"); bm.to_mesh(me); bm.free(); te = bpy.data.objects.new(name + "_teeth", me)
        bpy.context.collection.objects.link(te); te.data.materials.append(tooth); te.parent = self.head
        EYE = STR.glow("meye", (0.55, 1.0, 0.35), 3.0); PUP = M("pupil", (0.05, 0.05, 0.05))
        self.eyes = []
        for ex, ez, r in ((-0.48, 0.55, 0.3), (0.48, 0.55, 0.3), (0.0, 0.88, 0.24)):
            e = ico(r * hr, (ex * hr, hr * 0.88, ez * hr), EYE, self.head, 2); e.scale = (1, 0.6, 1)
            p = ico(r * hr * 0.42, (ex * hr, hr * 0.88 + r * hr * 0.55, ez * hr), PUP, self.head, 2)
            self.eyes.append((e, p))
        HORN = M("horn", (0.96, 0.94, 0.86))
        for sx in (-1, 1):
            bm = bmesh.new(); pts = []
            for k in range(10):
                u = k / 9
                pts.append((Vector((sx * (0.75 + 0.9 * u) * hr, -0.1 * hr * u, (0.6 + 1.1 * u - 0.5 * u * u) * hr)), 0.28 * hr * (1 - u) + 0.02))
            for (c, r) in pts:
                bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r, matrix=Matrix.Translation(c))
            me = bpy.data.meshes.new(name + f"_horn{sx}"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name + f"_horn{sx}", me)
            bpy.context.collection.objects.link(o); o.data.materials.append(HORN); o.parent = self.head
        self.limbs = {}
        for side, sx in (("L", -1), ("R", 1)):
            sh = empty(f"{name}_arm{side}", (sx * (torW / 2 + 0.45 * st), 0, torH - 0.45 * st), self.torso)
            self._fur(name + "_arm" + side, (0.9 * st, 0.9 * st, 2.3 * st), (0, 0, -1.05 * st), sh, 320, 0.75 * st)
            bm = bmesh.new()                                                  # claws
            for k in range(3):
                bmesh.ops.create_cone(bm, cap_ends=True, segments=5, radius1=0.12 * st, radius2=0.0, depth=0.7 * st,
                                      matrix=Matrix.Translation(Vector(((k - 1) * 0.28 * st, 0.2 * st, -2.45 * st))) @ Matrix.Rotation(math.pi, 4, "X"))
            me = bpy.data.meshes.new(name + "_claw" + side); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name + "_claw" + side, me)
            bpy.context.collection.objects.link(o); o.data.materials.append(HORN); o.parent = sh
            hand = empty(f"{name}_hand{side}", (0, 0.2 * st, -2.5 * st), sh)
            hp = empty(f"{name}_leg{side}", (sx * 0.62 * st, 0, 0), self.hips)
            self._fur(name + "_leg" + side, (1.05 * st, 1.05 * st, legL), (0, 0, -legL / 2), hp, 300, 0.75 * st)
            self.limbs[side] = dict(sh=sh, hand=hand, hp=hp, kn=empty(f"{name}_kn{side}", (0, 0, 0), hp))

    def _fur(self, name, size, c, parent, n, ln, ball=False):
        """a core block bristling with drooping fur spikes"""
        sx, sy, sz = size
        bms = [bmesh.new() for _ in self.FUR]
        core = bms[2]
        if ball:
            bmesh.ops.create_icosphere(core, subdivisions=2, radius=1.0, matrix=Matrix.Translation(Vector(c)) @ Matrix.Diagonal((sx / 2, sy / 2, sz / 2, 1)))
        else:
            bmesh.ops.create_cube(core, size=1.0, matrix=Matrix.Translation(Vector(c)) @ Matrix.Diagonal((sx, sy, sz, 1)))
        rr = _rnd.Random(hash(name) % 1000)
        for k in range(n):
            # a random point on the block surface and its outward normal
            d = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 1)))
            if ball:
                nrm = d.normalized(); p = Vector(c) + Vector((nrm.x * sx / 2, nrm.y * sy / 2, nrm.z * sz / 2))
            else:
                ax = max(range(3), key=lambda i: abs(d[i]) / (size[i] or 1) * size[i])
                ax = rr.choice((0, 1, 2)) if rr.random() < 0.15 else max(range(3), key=lambda i: abs(d[i]))
                nrm = Vector((0, 0, 0)); nrm[ax] = 1 if d[ax] > 0 else -1
                p = Vector(c) + Vector((d.x * sx / 2, d.y * sy / 2, d.z * sz / 2)); p[ax] = c[ax] + nrm[ax] * size[ax] / 2
            dirv = (nrm + Vector((0, 0, -0.9)) + Vector((rr.uniform(-0.3, 0.3), rr.uniform(-0.3, 0.3), 0))).normalized()
            L_ = ln * rr.uniform(0.6, 1.3)
            q = Vector((0, 0, 1)).rotation_difference(dirv).to_matrix().to_4x4()
            bmesh.ops.create_cone(bms[k % 4], cap_ends=False, segments=4, radius1=0.16 * L_ + 0.03, radius2=0.0, depth=L_,
                                  matrix=Matrix.Translation(p + dirv * (L_ * 0.4)) @ q)
        for i, bm in enumerate(bms):
            if not bm.verts:
                bm.free(); continue
            me = bpy.data.meshes.new(f"{name}_{i}"); bm.to_mesh(me); bm.free()
            o = bpy.data.objects.new(f"{name}_{i}", me); bpy.context.collection.objects.link(o)
            o.data.materials.append(self.FUR[i]); o.parent = parent; o.location = (0, 0, 0)


MON = Monster("monster", 21.0)
MON_HOME = V(0, 9.0)


def blink_eyes(k):
    for e, p in MON.eyes:
        e.scale = (1, 0.6, max(0.05, k)); p.hide_render = k < 0.3


# ================================================================ cast (made-up townsfolk)
SK = dict(light=(0.98, 0.84, 0.62), tan=(0.81, 0.6, 0.42), brown=(0.55, 0.36, 0.22), pale=(0.96, 0.85, 0.72))
ME = R6B("me", 1.5, dict(style="suit", color=(0.1, 0.45, 0.4), sleeve="long"), dict(style="pants", color=(0.08, 0.08, 0.1), shoes=(0.95, 0.95, 0.95)),
         dict(style="swoop", color=(0.06, 0.05, 0.05)), SK["tan"], faces=("flat", "sweat", "smile", "shocked", "smug", "grin"), kid=True)
CHEF = R6B("chef", 1.8, dict(style="tee", color=(0.97, 0.97, 0.97), sleeve="long"), dict(style="pants", color=(0.15, 0.15, 0.18), shoes=(0.1, 0.1, 0.1)),
           dict(style="messy", color=(0.3, 0.2, 0.1)), SK["pale"], acc=("beanie:0.98,0.98,0.98",), faces=("grin", "sweat", "smile"))
MAIL = R6B("mail", 1.8, dict(style="polo", color=(0.35, 0.5, 0.75), sleeve="short"), dict(style="shorts", color=(0.2, 0.25, 0.45), shoes=(0.1, 0.1, 0.1)),
           dict(style="spiky", color=(0.1, 0.08, 0.06)), SK["brown"], acc=("cap:0.2,0.3,0.55",), faces=("happy", "sweat", "scream"))
BODY = R6B("body", 2.0, dict(style="tee", color=(0.9, 0.15, 0.12), sleeve="short"), dict(style="shorts", color=(0.1, 0.1, 0.12), shoes=(0.95, 0.95, 0.95)),
           dict(style="bald", color=(0.1, 0.08, 0.06)), SK["tan"], faces=("smug", "huff", "grin"))
GPA = R6B("gpa", 1.7, dict(style="flannel", color=(0.2, 0.55, 0.35), sleeve="long"), dict(style="pants", color=(0.5, 0.42, 0.3), shoes=(0.35, 0.22, 0.12)),
          dict(style="bald_ring", color=(0.9, 0.9, 0.9)), SK["light"], faces=("happy", "sweat", "scream"))
MOM = R6B("mom", 1.75, dict(style="tee", color=(0.95, 0.5, 0.65), sleeve="short"), dict(style="jeans", color=(0.25, 0.35, 0.6), shoes=(0.95, 0.95, 0.95)),
          dict(style="bun", color=(0.2, 0.12, 0.06)), SK["tan"], faces=("happy", "shocked", "sweat", "grin"))
RIGS = [ME, CHEF, MAIL, BODY, GPA, MOM, MON]
# the goat: a four-legged blocky goat that dances on its hind legs with the same rig layout
GOAT = R6("goat", 1.3, dict(jersey=(0.95, 0.95, 0.93), pants=(0.95, 0.95, 0.93), shoes=(0.2, 0.18, 0.15), sleeves=True),
          dict(skin=(0.95, 0.95, 0.93)), faces=("smile",))
_gh = M("goathorn", (0.45, 0.4, 0.35))
for sx in (-1, 1):
    o = cyl(0.06, 0.4, (sx * 0.15, 0, 0.62), _gh, GOAT.head, 6); o.rotation_euler = (math.radians(-25), sx * math.radians(15), 0)
cube((0.12, 0.08, 0.25), (0, 0.32, 0.05), M("beard", (0.9, 0.9, 0.88)), GOAT.head)
RIGS.append(GOAT)
WD.settle()
PROPS = []


def reset(t):
    for r in RIGS:
        r.root.location = (0, -3000, -500); r.root.rotation_mode = "XYZ"; r.root.rotation_euler = (0, 0, 0); r.root.scale = (1, 1, 1)
        for o in [r.hips, r.torso, r.neck] + [r.limbs[s][k] for s in ("L", "R") for k in ("sh", "hp")]:
            o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0); o.rotation_quaternion = (1, 0, 0, 0)
        r.hips.location = (0, 0, r.base_h)
    blink_eyes(1.0)


# dance takes, picked by description once the capture library is in (fallbacks keep QA running)
try:
    IDX = json.load(open(os.path.join(MR.DIR, "index.json")))
except Exception:
    IDX = {}


def take(*words, n=0):
    ks = [k for k, v in sorted(IDX.items()) if any(w in v["desc"].lower() for w in words)]
    return ks[n % len(ks)] if ks else (sorted(IDX)[n % len(IDX)] if IDX else None)


def dance(rig, tid, t, pos, face=0.0, **kw):
    if tid:
        MR.apply(rig, tid, t, pos, face, **kw)
    else:
        rig.root.location = pos; rig.root.rotation_euler = (0, 0, -math.radians(face))


def test_shot(t):
    reset(t)
    dance(MON, take("dance", n=0), t, MON_HOME, 180)
    dance(CHEF, take("dance", n=1), t, V(0, 0), 180)
    if t < 3:
        cam(V(6, -16, 4.0), V(0, 4, 9.0), 22)
    else:
        cam(V(2.5, -4.5, 1.6), V(0, 0, 1.0), 26)


SHOTS = [("s00_test", 0.0, DUR, test_shot, False)]
if __name__ == "__main__":
    run(SHOTS, DUR)
