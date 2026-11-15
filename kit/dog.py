"""Low-poly cartoon golden retriever (Goof house style: hexagon eyes, chunky shapes). Import after world/field.
d = Dog("rex", s=1.0, coat=(0.86, 0.6, 0.25), collar=(0.8, 0.1, 0.1))
d.pose(x, y, face, z=0, pitch=0, legs=(fl, fr, bl, br), head=(pitch, yaw), tail=0, tongue=True, hump=0)
d.trot(t, x, y, face, speed)        -> trotting gait with bob + wag
d.sit(x, y, face)  /  d.sniff(t, x, y, face)  /  d.pee(x, y, face)  /  d.humping(t, x, y, face)
parts_for_merge() -> [(obj, matrix relative to the dog root)] for stamping whole packs into one mesh"""
from world import *
import world as WD
from brand import smat
from goof import disc, box
import bpy
from mathutils import Vector, Matrix


class Dog:
    def __init__(self, name, s=1.0, coat=(0.86, 0.6, 0.25), collar=(0.8, 0.1, 0.12)):
        self.s = s; S_ = s
        st = "slab"
        C = smat("dog" + str(coat), coat, st); CD = smat("dogd" + str(coat), tuple(c * 0.78 for c in coat), st)
        CL = smat("dogl" + str(coat), tuple(min(1, c * 1.12 + 0.05) for c in coat), st)
        BK = smat("dog_black", (0.03, 0.03, 0.035), st); WH = smat("dog_white", (0.98, 0.98, 0.98), st)
        PK = smat("dog_tongue", (0.95, 0.42, 0.5), st); COL = smat("collar" + str(collar), collar, st)
        self.H = H = 0.58 * S_
        self.root = empty(name)
        self.bod = empty(name + "_bod", (0, 0, H), self.root)                     # body pivot (pitch)
        b = sphere(1.0, (0, 0, 0), C, self.bod, seg=10); b.scale = (0.24 * S_, 0.47 * S_, 0.25 * S_)
        ch = sphere(1.0, (0, 0.28 * S_, 0.02 * S_), CL, self.bod, seg=8); ch.scale = (0.2 * S_, 0.18 * S_, 0.22 * S_)
        cyl(0.15 * S_, 0.06 * S_, (0, 0.42 * S_, 0.17 * S_), COL, self.bod, verts=10).rotation_euler = (math.radians(70), 0, 0)
        # head on a neck pivot
        self.neck = empty(name + "_neck", (0, 0.42 * S_, 0.16 * S_), self.bod)
        hp = self.neck
        hd = sphere(1.0, (0, 0.1 * S_, 0.17 * S_), C, hp, seg=10); hd.scale = (0.19 * S_, 0.2 * S_, 0.18 * S_)
        sn = cube((0.17 * S_, 0.22 * S_, 0.12 * S_), (0, 0.3 * S_, 0.1 * S_), CL, hp, bevel=0.02 * S_)
        sphere(0.045 * S_, (0, 0.415 * S_, 0.14 * S_), BK, hp, seg=8)                                     # nose
        cube((0.1 * S_, 0.02 * S_, 0.012 * S_), (0, 0.4 * S_, 0.055 * S_), BK, hp)                       # mouth line
        self.tongue = cube((0.07 * S_, 0.1 * S_, 0.015 * S_), (0, 0.42 * S_, 0.02 * S_), PK, hp)
        self.tongue.rotation_euler = (math.radians(-35), 0, 0); self._tongue = tuple(self.tongue.scale)
        self.ears = []
        for sx in (-1, 1):
            e = empty(name + "_ear", (sx * 0.16 * S_, 0.07 * S_, 0.27 * S_), hp)
            ear = sphere(1.0, (sx * 0.02 * S_, 0, -0.1 * S_), CD, e, seg=8); ear.scale = (0.05 * S_, 0.1 * S_, 0.14 * S_)
            e.rotation_euler = (0, math.radians(sx * 12), 0); self.ears.append(e)
            disc(name + "_eye", 0.045 * S_, 6, (sx * 0.075 * S_, 0.27 * S_, 0.24 * S_), WH, hp, (1.0, 1.15), math.pi / 6)
            disc(name + "_pup", 0.024 * S_, 6, (sx * 0.072 * S_, 0.285 * S_, 0.235 * S_), BK, hp, (1.0, 1.1), math.pi / 6)
            br = box(name + "_brow", (0.06 * S_, 0.015 * S_, 0.016 * S_), (sx * 0.075 * S_, 0.27 * S_, 0.31 * S_), CD, hp,
                     rot=(0, math.radians(-sx * 10), 0))
        # legs: hip pivots with a thigh-ish cylinder and a paw
        self.legs = []
        for sy, sx in ((1, -1), (1, 1), (-1, -1), (-1, 1)):                       # fl, fr, bl, br
            p = empty(name + "_leg", (sx * 0.13 * S_, sy * 0.3 * S_, -0.08 * S_), self.bod)
            L = H - 0.08 * S_ - 0.045 * S_
            c = cyl(0.07 * S_, L, (0, 0, -L / 2), C if sy > 0 else CD, p, verts=8)
            sphere(1.0, (0, 0.03 * S_, -L), CL, p, seg=8).scale = (0.075 * S_, 0.1 * S_, 0.05 * S_)
            self.legs.append(p)
        # tail: pivot at the rump, curls up
        self.tail = empty(name + "_tail", (0, -0.44 * S_, 0.1 * S_), self.bod)
        tl = cyl(0.05 * S_, 0.36 * S_, (0, 0, 0.18 * S_), CD, self.tail, verts=8)
        tip = sphere(1.0, (0, 0, 0.37 * S_), CL, self.tail, seg=8); tip.scale = (0.06 * S_, 0.06 * S_, 0.09 * S_)
        self.root.location = (0, -300, 0)

    # ------------------------------------------------------------------ pose
    def pose(self, x, y, face=0.0, z=0.0, pitch=0.0, legs=(0, 0, 0, 0), head=(0, 0), tail=0.0, tongue=True, ears=0.0, roll=0.0):
        r = math.radians
        self.root.location = (x, y, z); self.root.rotation_euler = (0, 0, r(-face))
        self.bod.rotation_euler = (r(pitch), r(roll), 0)
        for p, a in zip(self.legs, legs):
            p.rotation_euler = (r(a), 0, 0)
        self.neck.rotation_euler = (r(-head[0]), 0, r(-head[1]))
        self.tail.rotation_euler = (r(-50), r(tail), 0)
        self.tongue.scale = self._tongue if tongue else (0, 0, 0)
        for k, e in enumerate(self.ears):
            e.rotation_euler = (r(ears), r((-1 if k == 0 else 1) * 12), 0)

    def trot(self, t, x, y, face=0.0, speed=1.0, head=(0, 0), wag=True):
        ph = t * 10 * speed
        sw = 32 * math.sin(ph)
        self.pose(x, y, face, z=0.03 * abs(math.sin(ph)), pitch=2 * math.sin(ph * 2), legs=(sw, -sw, -sw, sw),
                  head=(head[0] + 5 * math.sin(ph), head[1]), tail=40 * math.sin(t * 14) if wag else 0, ears=12 * math.sin(ph))

    def stand(self, t, x, y, face=0.0, head=(0, 0), wag=True):
        self.pose(x, y, face, head=head, tail=35 * math.sin(t * 13) if wag else 0)

    def sit(self, t, x, y, face=0.0, head=(10, 0), wag=True):
        """rear down, front legs straight"""
        self.pose(x, y, face, z=-0.12 * self.s, pitch=28, legs=(-28, -28, -62, -62), head=(head[0] - 25, head[1]),
                  tail=30 * math.sin(t * 13) if wag else 0)

    def sniff(self, t, x, y, face=0.0):
        """nose down, sniffing"""
        self.pose(x, y, face, pitch=-6, head=(-38 + 4 * math.sin(t * 22), 8 * math.sin(t * 3)), tail=50 * math.sin(t * 16), tongue=False)

    def pee(self, t, x, y, face=0.0):
        """hind leg up, looking smug about it"""
        self.pose(x, y, face, roll=-8, legs=(0, 0, 0, 0), head=(5, 25), tail=10 * math.sin(t * 4), tongue=False)
        self.legs[3].rotation_euler = (math.radians(-20), math.radians(-75), 0)

    def humping(self, t, x, y, face=0.0):
        """up on the hind legs, front legs wrapped forward, going for it"""
        k = math.sin(t * 16)
        fx, fy = math.sin(math.radians(face)), math.cos(math.radians(face))
        self.pose(x + fx * 0.05 * k, y + fy * 0.05 * k, face, z=0.18 * self.s, pitch=48, legs=(-75, -75, -45, -45), head=(-30, 0),
                  tail=20 * math.sin(t * 16), ears=20 * k)

    def stream_from(self):
        """where the pee comes out (world)"""
        WD.settle() if hasattr(WD, "settle") else None
        return self.legs[3].matrix_world.translation.copy()

    def parts_for_merge(self):
        bpy.context.view_layer.update()
        Ri = self.root.matrix_world.inverted()
        return [(o, Ri @ o.matrix_world) for o in self.root.children_recursive if o.type == "MESH"]


def pee_stream(drops, t, src, dst, height=0.25):
    """yellow arc of droplets from src to dst"""
    for k, d in enumerate(drops):
        u = ((t * 2.2) + k / len(drops)) % 1.0
        p = Vector(src).lerp(Vector(dst), u); p.z += 4 * height * u * (1 - u)
        d.location = p
