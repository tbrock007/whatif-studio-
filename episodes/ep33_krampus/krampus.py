"""Krampus: blocky goat demon built on the Goof rig. Front of every Goof is +y."""
import math
from goof import Goof, box
from goof import box as hardbox
from blocky import blockify
from brand import smat
import street as STR

FUR, FUR2 = (0.075, 0.05, 0.04), (0.04, 0.03, 0.025)
SKINK = (0.7, 0.1, 0.07)
HORN = (0.2, 0.17, 0.15)
HTIP = (0.86, 0.8, 0.66)
IRON = (0.34, 0.35, 0.38)
TONG = (0.85, 0.12, 0.18)


def M(n, c):
    return smat(n, c, "slab")


def make_krampus(name="krampus", height=2.45, faces=("stern", "smug", "hyped", "determined", "shocked")):
    kit = dict(jersey=FUR, trim=FUR2, shorts=FUR, pants=FUR, socks=FUR, shoes=(0.05, 0.04, 0.04), sleeves=True)
    look = dict(skin=SKINK, build=1.55, hair=FUR2, hair_style="short")
    g = Goof(name, height, kit, look, faces=faces)
    blockify(g, kit, look)
    import os as _os
    ROUND = bool(_os.environ.get("NOBLOCK"))
    s = g.s; fy = g.fy; hw = 0.2 * s
    if ROUND:                                                           # cartoon style: soft round fur clumps, black hooves
        import bpy as _bpy
        _hoof = M("hoof", (0.04, 0.03, 0.03))
        for side in ("L", "R"):
            for p in g.limbs[side]["kn"].children:
                if not p.name.startswith(name) and p.type == "MESH":
                    p.data.materials.clear(); p.data.materials.append(_hoof)

        def box(nm, size, loc, mat, parent, rot=(0, 0, 0)):        # same call shape as the blocky box(), but a soft clump
            _bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.5, location=loc)
            o = _bpy.context.object; o.name = nm; o.scale = size; o.rotation_euler = rot
            o.data.materials.append(mat); o.parent = parent
            for poly in o.data.polygons:
                poly.use_smooth = True
            return o
    HM, FM, IM, TM, F2 = M("horn", HORN), M("kfur", FUR), M("iron", IRON), M("tongue", TONG), M("kfur2", FUR2)
    # horns: one continuous tapered curve per side, rooted in the top corners of the skull, out-up then curling back
    from mathutils import Vector
    import bpy
    for sx in (-1, 1):
        pts = [Vector((sx * x * s, y * s, z * s)) for x, y, z in
               [(0.13, 0.0, 0.62), (0.22, 0.0, 0.74), (0.3, -0.03, 0.86), (0.35, -0.1, 0.96), (0.36, -0.2, 1.02), (0.33, -0.3, 1.03)]]
        rad = [0.075, 0.065, 0.054, 0.042, 0.03, 0.018]
        for k in range(len(pts) - 1):
            p0, p1 = pts[k], pts[k + 1]; d = p1 - p0
            bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=rad[k] * s, radius2=rad[k + 1] * s, depth=d.length * 1.12, location=(p0 + p1) / 2)
            o = bpy.context.object; o.name = f"{name}_horn{sx}{k}"
            o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.normalized().to_track_quat("Z", "Y")
            o.data.materials.append(M("htip", HTIP) if k >= 3 else HM)
            o.parent = g.neck
    # pointy ears out to the side
    for sx in (-1, 1):
        box(f"{name}_kear{sx}", (0.16 * s, 0.05 * s, 0.06 * s), (sx * (hw + 0.06 * s), -0.02 * s, 0.4 * s), M("kskin", SKINK), g.neck, rot=(0, sx * math.radians(-20), 0))
    # goat beard + long tongue hanging over it
    box(f"{name}_gbeard", (0.2 * s, 0.07 * s, 0.24 * s), (0, fy - 0.0 * s, -0.08 * s), F2, g.neck)
    g.tongue = None
    # shaggy fur: shoulder tufts and a hairy back
    td = 0.13 * s * 1.55 ** 1.15; tw = 0.2 * s * 1.55
    for sx in (-1, 1):
        box(f"{name}_tuft{sx}", (0.22 * s, 2 * td * 1.08, 0.12 * s), (sx * tw * 0.8, 0, 0.47 * s), F2, g.torso, rot=(0, sx * math.radians(-12), 0))
    box(f"{name}_mane", (2 * tw * 0.8, 0.08 * s, 0.4 * s), (0, -td - 0.03 * s, 0.32 * s), F2, g.torso)
    # jagged fur fringe: torso hem, sleeve cuffs, shins flaring over the hooves
    for k in range(10):
        ang = k / 10 * 2 * math.pi
        x, y = math.cos(ang) * tw * 1.02, math.sin(ang) * td * 1.05
        box(f"{name}_hem{k}", (0.09 * s, 0.09 * s, (0.09 + 0.05 * (k % 2)) * s), (x, y, -0.02 * s), F2, g.torso, rot=(0, 0, ang))
    for side in ("L", "R"):
        lb = g.limbs[side]
        for k in range(4):
            ang = k / 4 * 2 * math.pi + 0.4
            box(f"{name}_cuff{side}{k}", (0.07 * s, 0.07 * s, 0.08 * s), (math.cos(ang) * 0.07 * s, math.sin(ang) * 0.07 * s, -0.2 * s), F2, lb["sh"])
            box(f"{name}_shag{side}{k}", (0.08 * s, 0.08 * s, (0.1 + 0.04 * (k % 2)) * s), (math.cos(ang) * 0.08 * s, math.sin(ang) * 0.085 * s, -0.2 * s), F2, lb["kn"])
    # iron chain bandolier across the chest + shackles on both wrists
    n = 9
    for k in range(n):
        u = k / (n - 1)
        x = (-tw * 0.85) + u * tw * 1.7; z = 0.47 * s - u * 0.4 * s
        hardbox(f"{name}_link{k}", (0.075 * s, 0.03 * s, 0.045 * s), (x, td + 0.015 * s, z), IM, g.torso, rot=(0, math.radians(40 + (k % 2) * 50), 0))
    g.shackles = []
    for side in ("L", "R"):
        el = g.limbs[side]["el"]
        hardbox(f"{name}_shk{side}", (0.14 * s, 0.14 * s, 0.07 * s), (0, 0, -0.17 * s), IM, el)
        for k in range(3):
            hardbox(f"{name}_dang{side}{k}", (0.03 * s, 0.05 * s, 0.07 * s), (0.06 * s, 0, -0.24 * s - k * 0.06 * s), IM, el, rot=(0, 0, math.radians(90 * (k % 2))))
    return g
