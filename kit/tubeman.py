"""Inflatable tube men (car-dealership flailers), Goof house style: hexagon eyes, big grin.
Every part is a plain object built from shared mesh data (cheap to create in bulk); each frame the body is
re-solved as a chain of points, so a tube can flail, flop, grow, deflate, wrap around somebody or fly.
    t = TubeMan("tm0", color)
    t.flail(time, (x, y), size=1.0, wild=1.0, droop=0.0, yaw=0.0)
    t.solve(body_pts, side, front)         # low level: any curve you like (python wrap, flying off)"""
from world import *
import world as WD
from brand import smat
import bmesh
import bpy
from mathutils import Vector, Matrix, Quaternion

N = 8            # body segments
NA = 3           # arm segments
H0 = 3.0         # standing height at size 1 (m)
R0 = 0.17        # body radius at size 1
_MESH = {}


def _cyl_mesh():
    if "cyl" not in _MESH:
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=1.0, radius2=1.0, depth=1.0)
        bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, 0.5))          # origin at the base, 1 m long on +z
        me = bpy.data.meshes.new("tube_cyl"); bm.to_mesh(me); bm.free()
        for p in me.polygons:
            p.use_smooth = True
        _MESH["cyl"] = me
    return _MESH["cyl"]


def _ball_mesh():
    if "ball" not in _MESH:
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=1.0)
        me = bpy.data.meshes.new("tube_ball"); bm.to_mesh(me); bm.free()
        for p in me.polygons:
            p.use_smooth = True
        _MESH["ball"] = me
    return _MESH["ball"]


def _hex_mesh():
    if "hex" not in _MESH:
        bm = bmesh.new()
        bmesh.ops.create_circle(bm, cap_ends=True, segments=6, radius=1.0)
        bmesh.ops.transform(bm, matrix=Matrix.Rotation(math.pi / 2, 4, "X"), verts=bm.verts)   # faces +y
        me = bpy.data.meshes.new("tube_hex"); bm.to_mesh(me); bm.free()
        _MESH["hex"] = me
    return _MESH["hex"]


def _box_mesh():
    if "box" not in _MESH:
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
        me = bpy.data.meshes.new("tube_box"); bm.to_mesh(me); bm.free()
        _MESH["box"] = me
    return _MESH["box"]


_MATS = {}


def _mat(name, col):
    if name not in _MATS:
        _MATS[name] = smat(name, col, "slab")
    return _MATS[name]


def _obj(name, mesh, mat):
    """object on shared mesh data; the material lives on the object slot so one mesh serves every color"""
    if len(mesh.materials) == 0:
        mesh.materials.append(None)
    o = bpy.data.objects.new(name, mesh)
    S.collection.objects.link(o)
    o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = mat
    o.rotation_mode = "QUATERNION"
    return o


ZUP = Vector((0, 0, 1))


class TubeMan:
    def __init__(self, name, color, stripe=(0.98, 0.98, 0.95)):
        cyl, ball, hx, bx = _cyl_mesh(), _ball_mesh(), _hex_mesh(), _box_mesh()
        M = _mat("tube_" + str(color), color); MS = _mat("tube_s" + str(stripe), stripe)
        WH = _mat("tube_white", (0.98, 0.98, 0.98)); BK = _mat("tube_black", (0.03, 0.03, 0.035))
        self.body = [_obj(f"{name}_b{i}", cyl, MS if i in (2, 5) else M) for i in range(N)]
        self.arms = [[_obj(f"{name}_a{s}{i}", cyl, M) for i in range(NA)] for s in (0, 1)]
        self.hands = [_obj(f"{name}_h{s}", ball, M) for s in (0, 1)]
        self.head = _obj(f"{name}_head", ball, M)
        self.face = [_obj(f"{name}_eye{s}", hx, WH) for s in (0, 1)] + [_obj(f"{name}_pup{s}", hx, BK) for s in (0, 1)] + \
                    [_obj(f"{name}_mouth", bx, BK), _obj(f"{name}_brow0", bx, BK), _obj(f"{name}_brow1", bx, BK)]
        self.fan = _obj(f"{name}_fan", bx, _mat("tube_fan", (0.12, 0.12, 0.14)))
        self.seed = (hash(name) % 1000) / 97.0
        self.pts = []

    def parts(self):
        return self.body + [o for a in self.arms for o in a] + self.hands + [self.head] + self.face + [self.fan]

    def hide(self):
        for o in self.parts():
            o.location = (0, -300, -60)

    # ------------------------------------------------------------ low level
    @staticmethod
    def _seg(o, a, b, r):
        d = b - a
        L = max(d.length, 1e-4)
        o.location = a
        o.rotation_quaternion = ZUP.rotation_difference(d / L)
        o.scale = (r, r, L * 1.12)          # a little overlap hides the joints

    def solve(self, P, side, front, r, arm_wave=None, t=0.0, base=None, show_fan=True):
        """P: list of N+1 body points (base -> top). side/front: unit vectors at the shoulders."""
        self.pts = P
        for i, o in enumerate(self.body):
            self._seg(o, P[i], P[i + 1], r * (1.0 - 0.12 * i / N))
        top = P[-1]; up = (P[-1] - P[-2]).normalized()
        hr = r * 1.25
        self.head.location = top + up * hr * 0.6
        self.head.rotation_quaternion = ZUP.rotation_difference(up)
        self.head.scale = (hr, hr, hr * 1.35)
        # face on the front of the head
        fr = (front - up * front.dot(up)).normalized() if (front - up * front.dot(up)).length > 1e-3 else front
        sd = up.cross(fr).normalized()
        q = Vector((0, 1, 0)).rotation_difference(fr)
        c = self.head.location
        for k, sx in enumerate((-1, 1)):
            e = self.face[k]; e.location = c + fr * hr * 0.98 + sd * sx * hr * 0.42 + up * hr * 0.25
            e.rotation_quaternion = q; e.scale = (hr * 0.3, hr * 0.3, hr * 0.38)
            p = self.face[2 + k]; p.location = c + fr * hr * 1.02 + sd * sx * hr * 0.4 + up * hr * 0.22
            p.rotation_quaternion = q; p.scale = (hr * 0.14, hr * 0.14, hr * 0.17)
            b = self.face[5 + k]; b.location = c + fr * hr * 0.94 + sd * sx * hr * 0.42 + up * hr * 0.68
            b.rotation_quaternion = q @ Quaternion((0, 1, 0), math.radians(18 * sx)); b.scale = (hr * 0.38, hr * 0.06, hr * 0.08)
        m = self.face[4]; m.location = c + fr * hr * 0.9 - up * hr * 0.35
        m.rotation_quaternion = q; m.scale = (hr * 0.85, hr * 0.15, hr * 0.32)
        # arms from the shoulders, waving
        sh = P[N - 2]
        ar = r * 0.55
        for s, sx in enumerate((-1, 1)):
            a = sh + side * sx * r * 0.8
            phi = 0.0
            for i, o in enumerate(self.arms[s]):
                w = arm_wave(s, i) if arm_wave else 0.0
                phi += w
                d = (side * sx * math.cos(phi) + up * math.sin(phi)).normalized()
                b = a + d * math.sqrt(r / R0) * 0.42      # arms grow slower than the body
                self._seg(o, a, b, ar); a = b
            self.hands[s].location = a; self.hands[s].scale = (ar * 1.4,) * 3
            self.hands[s].rotation_quaternion = Quaternion()
        if base is not None and show_fan:
            k = getattr(self, "_size", r / R0)
            self.fan.location = (base[0], base[1], 0.18 * k); self.fan.scale = (0.7 * k, 0.7 * k, 0.36 * k)
            self.fan.rotation_quaternion = Quaternion()
        elif not show_fan:
            self.fan.location = (0, -300, -60)

    # ------------------------------------------------------------ the classic flail
    def flail(self, t, base, size=1.0, wild=1.0, droop=0.0, yaw=0.0, lift=0.0):
        """base: (x, y). wild 0..3 (3 = feral). droop 0..1 deflates it into a puddle. yaw: which way the face points (deg)."""
        s = self.seed; self._size = size
        L = H0 * size / N * (1.0 - 0.8 * droop)
        r = R0 * size * (1.0 + 0.5 * droop)
        f = 2.2 + 1.4 * wild
        flop = max(0.0, math.sin(0.8 * t * (1 + 0.3 * wild) + s)) ** 5 * (1.1 + 0.4 * wild)    # the big bend-to-the-ground
        tx = ty = 0.0
        P = [Vector((base[0], base[1], lift))]
        yr = math.radians(yaw + 25 * math.sin(0.6 * t + s))
        cy, sy = math.cos(yr), math.sin(yr)
        for i in range(N):
            k = (i + 1) / N
            tx += (0.10 + 0.16 * wild) * math.sin(f * t + i * 0.8 + s) * k + flop * 0.32 * k * k + droop * 0.5 * (1 if i < 2 else 0.2)
            ty += (0.06 + 0.12 * wild) * math.sin(0.73 * f * t + i * 0.6 + 2 * s) * k
            dx, dy, dz = math.sin(tx), math.sin(ty) * math.cos(tx), math.cos(tx) * math.cos(ty)
            d = Vector((dx * cy - dy * sy, dx * sy + dy * cy, dz))
            nxt = P[-1] + d.normalized() * L
            nxt.z = max(nxt.z, r * 0.9)
            P.append(nxt)
        front = Vector((math.sin(yr), math.cos(yr), 0))
        side = Vector((math.cos(yr), -math.sin(yr), 0))
        aw = lambda sd, i: (0.5 + 0.35 * wild) * math.sin(f * 1.3 * t + i * 1.1 + sd * 2.0 + s) + (0.4 if i == 0 else 0.0) * (1 - droop)
        self.solve(P, side, front, r, aw, t, base=base)
        return P
