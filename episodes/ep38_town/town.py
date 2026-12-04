"""Suburb set in the blocky game look: rows of two-storey houses with gable roofs, porches, shutters, lawns,
sidewalks, a road with yellow dashes, round trees, street lamps. Everything static goes into a few batched meshes."""
from world import *
import world as WD
from brand import smat
import street as STR
import random as _r
import bmesh
from mathutils import Matrix, Euler, Vector

ST = "slab"
WALLS = [(0.86, 0.88, 0.92), (0.95, 0.9, 0.8), (0.72, 0.8, 0.9), (0.93, 0.82, 0.76), (0.8, 0.85, 0.78), (0.97, 0.97, 0.97)]
ROOFS = [(0.2, 0.22, 0.32), (0.35, 0.16, 0.14), (0.25, 0.25, 0.27), (0.42, 0.3, 0.22)]
ROAD_W = 9.0
LOT = 13.0


from rbxenv import tmat
TEX = dict(wall=("siding", 1.2), roof=("shingle", 1.0), grass=("grass", 1.6), side=("concrete", 1.8), road=("asphalt", 2.0),
           porch=("wood", 1.4), step=("concrete", 1.2), brick=("brick", 1.0), curb=("concrete", 1.0), trunk=("wood", 0.6),
           trim=("plaster", 1.0), door=("wood", 0.7), shut=("wood", 0.5))


def M(n, c):
    if n in TEX:
        k, sc = TEX[n]
        return tmat(k, c, sc)
    return smat(n + str(c), c, ST)


def roof(B, w, d, h, loc, m, rz=0.0):
    """gable roof from two slabs (ridge along x before rz)"""
    sl = math.hypot(d / 2 + 0.4, h); ang = math.atan2(h, d / 2 + 0.4)
    for sy in (-1, 1):
        c = Vector((0, sy * (d / 4 + 0.2), h / 2))
        c.rotate(Euler((0, 0, rz)))
        B.box((w + 0.6, sl, 0.25), Vector(loc) + c, m, rz=rz, rx=sy * ang)
    # gable ends fill: stacked shrinking boxes (stepped triangle)
    return


def gable(B, w, d, h, base, m, rz):
    """triangular prism under the roof: ridge along local x"""
    import bmesh as _bm
    R = Matrix.Translation(base) @ Matrix.Rotation(rz, 4, "Z")
    vs = [B.bm.verts.new(R @ Vector(p)) for p in ((-w / 2, -d / 2, 0), (-w / 2, d / 2, 0), (-w / 2, 0, h), (w / 2, -d / 2, 0), (w / 2, d / 2, 0), (w / 2, 0, h))]
    fs = [B.bm.faces.new((vs[0], vs[1], vs[2])), B.bm.faces.new((vs[3], vs[5], vs[4])), B.bm.faces.new((vs[0], vs[3], vs[4], vs[1])),
          B.bm.faces.new((vs[1], vs[4], vs[5], vs[2])), B.bm.faces.new((vs[0], vs[2], vs[5], vs[3]))]
    _bm.ops.recalc_face_normals(B.bm, faces=fs)
    B._paint(vs, m)


def house(B, BG, x, y, face_rz, seed, night=False):
    """two-storey house at (x, y), front door facing +Y rotated by face_rz"""
    R = _r.Random(seed)
    w, d, h1 = R.uniform(8.5, 10.0), 7.5, 6.4
    wall = M("wall", R.choice(WALLS)); rf = M("roof", R.choice(ROOFS))
    trim = M("trim", (0.97, 0.97, 0.97)); shut = M("shut", R.choice([(0.08, 0.12, 0.3), (0.1, 0.25, 0.15), (0.06, 0.06, 0.08)]))
    door = M("door", R.choice([(0.45, 0.08, 0.1), (0.1, 0.2, 0.45), (0.15, 0.3, 0.2)]))
    glass = STR.glow("winglow", (1.0, 0.85, 0.55), 1.6) if night else M("glass", (0.12, 0.16, 0.3))
    rot = Matrix.Rotation(face_rz, 4, "Z")

    def P(lx, ly, lz):
        return Vector((x, y, 0)) + (rot @ Vector((lx, ly, lz)))
    B.box((w, d, h1), P(0, 0, h1 / 2), wall, rz=face_rz)
    B.box((w + 0.2, d + 0.2, 0.25), P(0, 0, h1 / 2), trim, rz=face_rz)                 # floor band
    rh = 2.6
    # roof: ridge along local x
    sl = math.hypot(d / 2 + 0.5, rh); ang = math.atan2(rh, d / 2 + 0.5)
    for sy in (-1, 1):
        B.box((w + 0.7, sl, 0.3), P(0, sy * (d / 4 + 0.25), h1 + rh / 2), rf, rz=face_rz, rx=-sy * ang)
    gable(B, w - 0.04, d, rh - 0.12, P(0, 0, h1), wall, face_rz)
    # chimney
    B.box((0.9, 0.9, 2.4), P(w * 0.3, -d * 0.15, h1 + 1.6), M("brick", (0.55, 0.2, 0.15)), rz=face_rz)
    fy = d / 2
    # windows: 2 up, 1 down + door
    for wx, wz in ((-w * 0.25, 4.6), (w * 0.25, 4.6), (w * 0.27, 1.9)):
        B.box((1.7, 0.12, 1.6), P(wx, fy + 0.04, wz), trim, rz=face_rz)
        BG.box((1.4, 0.1, 1.3), P(wx, fy + 0.08, wz), glass, rz=face_rz)
        B.box((1.5, 0.08, 0.08), P(wx, fy + 0.14, wz), trim, rz=face_rz)
        B.box((0.08, 0.08, 1.3), P(wx, fy + 0.14, wz), trim, rz=face_rz)
        for sx in (-1, 1):
            B.box((0.45, 0.1, 1.6), P(wx + sx * 1.15, fy + 0.06, wz), shut, rz=face_rz)
    dx = -w * 0.2
    B.box((1.3, 0.14, 2.3), P(dx, fy + 0.05, 1.15 + 0.3), door, rz=face_rz)
    B.box((1.6, 0.1, 2.5), P(dx, fy + 0.01, 1.25 + 0.3), trim, rz=face_rz)
    B.box((0.12, 0.08, 0.12), P(dx + 0.42, fy + 0.15, 1.4), M("knob", (0.85, 0.7, 0.2)), rz=face_rz)
    # porch
    pw, pd = 3.6, 2.0
    B.box((pw, pd, 0.3), P(dx, fy + pd / 2, 0.15), M("porch", (0.62, 0.5, 0.38)), rz=face_rz)
    B.box((pw * 0.6, 0.7, 0.15), P(dx, fy + pd + 0.35, 0.075), M("step", (0.7, 0.7, 0.72)), rz=face_rz)
    B.box((pw + 0.4, pd + 0.3, 0.25), P(dx, fy + pd / 2, 3.1), trim, rz=face_rz)
    for sx in (-1, 1):
        B.box((0.25, 0.25, 2.8), P(dx + sx * (pw / 2 - 0.1), fy + pd - 0.15, 1.6), trim, rz=face_rz)
    # porch light
    BG.box((0.25, 0.2, 0.35), P(dx + 1.0, fy + 0.12, 2.6), STR.glow("plight", (1.0, 0.85, 0.5), 2.5 if night else 0.6), rz=face_rz)
    return dict(door=P(dx, fy + pd + 0.9, 0), front=P(0, fy, 0), win=P(w * 0.27, fy + 0.13, 1.9), rz=face_rz)


def build_town(night=False, rows=6, seed=3, sky_ground=(0.3, 0.55, 0.2)):
    B = STR.Batch("town"); BG = STR.Batch("townglow"); BT = STR.Batch("trees")

    def blob(r, loc, m, sz=(1, 1, 1)):
        M_ = Matrix.LocRotScale(Vector(loc), Euler((0, 0, 0)), Vector(sz) * r)
        BT._paint(bmesh.ops.create_icosphere(BT.bm, subdivisions=3, radius=1.0, matrix=M_)["verts"], m)
    grass = M("grass", sky_ground); side = M("side", (0.55, 0.56, 0.58)); road = M("road", (0.12, 0.12, 0.14))
    curb = M("curb", (0.85, 0.85, 0.86)); dash = M("dash", (0.95, 0.75, 0.1))
    L = rows * LOT
    B.box((400, 400, 0.2), (0, L / 2 - LOT, -0.12), grass)
    B.box((ROAD_W, L + 200, 0.1), (0, L / 2, -0.03), road)
    for sx in (-1, 1):
        B.box((2.2, L + 200, 0.18), (sx * (ROAD_W / 2 + 1.1), L / 2, 0.0), side)
        B.box((0.25, L + 200, 0.22), (sx * (ROAD_W / 2 + 0.05), L / 2, 0.0), curb)
    for i in range(int((L + 200) / 6)):
        B.box((0.25, 2.5, 0.02), (0, -100 + i * 6 + L / 2 - (L + 200) / 2 + 100, 0.03), dash)
    houses = []
    trunk = M("trunk", (0.4, 0.26, 0.16)); leaf = M("leaf", (0.2, 0.5, 0.18)); leaf2 = M("leaf2", (0.28, 0.6, 0.22))
    pole = M("pole", (0.2, 0.2, 0.22))
    for sx in (-1, 1):
        for i in range(rows):
            y = i * LOT
            x = sx * (ROAD_W / 2 + 2.2 + 6 + 7.5 / 2)
            hz = house(B, BG, x, y, math.pi / 2 * sx, seed * 100 + i * 2 + (sx > 0), night)
            houses.append(hz)
            # front walk + lawn tree + mailbox
            wx = sx * (ROAD_W / 2 + 2.2 + 3)
            B.box((6, 1.4, 0.06), (wx, y - 1.9, 0.02), side)
            if i % 2 == 0:
                tx = sx * (ROAD_W / 2 + 2.2 + 6.2); ty = y + 6.2
                B.cyl(0.3, 2.6, (tx, ty, 1.3), trunk, seg=8)
                blob(2.0, (tx, ty, 3.7), leaf if i % 4 == 0 else leaf2, sz=(1, 1, 0.92))
                blob(1.35, (tx + 0.9, ty - 0.6, 4.7), leaf2, sz=(1, 1, 0.92))
                blob(1.2, (tx - 1.0, ty + 0.5, 4.4), leaf, sz=(1, 1, 0.92))
            if sx > 0:
                B.box((0.12, 0.12, 1.1), (sx * (ROAD_W / 2 + 2.6), y - 3.3, 0.55), pole)
                B.box((0.5, 0.8, 0.45), (sx * (ROAD_W / 2 + 2.6), y - 3.3, 1.2), M("mail", (0.2, 0.25, 0.6)))
            if i % 2 == 1 and sx > 0:   # street lamps on the right side only
                lx = sx * (ROAD_W / 2 + 2.7)
                B.cyl(0.12, 5.5, (lx, y + 6, 2.75), pole, seg=8)
                B.box((2.4, 0.2, 0.2), (lx - sx * 1.1, y + 6, 5.4), pole)
                BG.box((0.6, 0.5, 0.25), (lx - sx * 2.2, y + 6, 5.25), STR.glow("lamp", (1.0, 0.9, 0.65), 3.0 if night else 0.8))
    o1 = B.done(); o2 = BG.done(); o3 = BT.done()
    for p_ in o3.data.polygons:
        p_.use_smooth = True
    return houses
