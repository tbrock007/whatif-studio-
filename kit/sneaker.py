"""Cartoon sneaker modeled after the reference: white toe cap, thick wrap-up sole, chunky ankle upper, laces."""
import bpy, bmesh, math
from mathutils import Vector, Matrix


def _mat(name, color, rough=0.5):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1); p.inputs["Roughness"].default_value = rough
    return m


def _link(me, name):
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


def _footprint(n=28, length=0.34, width=0.15, toe_round=1.0):
    """top-view outline: wider rounded toe, slimmer rounded heel (y forward)"""
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        x, y = math.cos(a), math.sin(a)
        w = width / 2 * (1.0 if y > 0 else 0.86)
        l = length / 2 * (1.0 if y > 0 else 0.92)
        # squarer toe
        px = math.copysign(abs(x) ** 0.8, x) * w
        py = math.copysign(abs(y) ** (0.75 if y > 0 else 0.9), y) * l
        pts.append((px, py + length * 0.06))
    return pts


def _extrude(outline, z0, z1, name, top_scale=1.0, top_shift=(0, 0)):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    lo = [bm.verts.new((x, y, z0)) for x, y in outline]
    hi = [bm.verts.new((x * top_scale + top_shift[0], y * top_scale + top_shift[1], z1)) for x, y in outline]
    bm.faces.new(lo[::-1]); bm.faces.new(hi)
    n = len(outline)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    return _link(me, name)


def _smooth(o, sub=2, bevel=0.0):
    if bevel:
        b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 3; b.limit_method = "NONE"
    if sub:
        s = o.modifiers.new("s", "SUBSURF"); s.levels = sub; s.render_levels = sub
    for f in o.data.polygons:
        f.use_smooth = True
    return o


def _rbox(size, loc, mat, bevel, name, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 8; b.limit_method = "NONE"
    for f in o.data.polygons: f.use_smooth = True
    o.data.materials.append(mat); return o


def _ell(scale, loc, mat, name):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=loc, segments=40, ring_count=20)
    o = bpy.context.object; o.name = name; o.scale = scale
    for f in o.data.polygons: f.use_smooth = True
    o.data.materials.append(mat); return o


def make_sneaker(color=(0.85, 0.08, 0.08), sole=(0.97, 0.97, 0.97), lace=(0.97, 0.97, 0.97), scale=1.0, high=1.0):
    """returns parts at the origin, +Y = toe, z=0 = ground. Built like a cartoon high-top: rounded upper, dome toe cap, thick sole."""
    k = scale
    up_m = _mat(f"shoe_{color}", color, 0.45)
    so_m = _mat(f"sole_{sole}", sole, 0.55)
    la_m = _mat(f"lace_{lace}", lace, 0.5)
    dark = _mat("shoe_inside", (0.12, 0.06, 0.06), 0.9)
    P = []
    # thick rounded sole (footprint extrude, beveled, no shrink)
    fp = _footprint(length=0.37 * k, width=0.175 * k)
    so = _extrude(fp, 0.0, 0.05 * k, "sole")
    b = so.modifiers.new("b", "BEVEL"); b.width = 0.018 * k; b.segments = 4; b.limit_method = "NONE"
    for f in so.data.polygons: f.use_smooth = True
    so.data.materials.append(so_m); P.append(so)
    # upper: rounded box, tall at the heel
    H = 0.17 * high * k
    P.append(_rbox((0.15 * k, 0.24 * k, H), (0, -0.045 * k, 0.04 * k + H / 2), up_m, 0.055 * k, "upper"))
    # big white toe cap dome
    P.append(_ell((0.082 * k, 0.11 * k, 0.07 * k), (0, 0.105 * k, 0.055 * k), so_m, "toecap"))
    # opening at the top + padded collar
    top = 0.04 * k + H
    P.append(_ell((0.05 * k, 0.065 * k, 0.012 * k), (0, -0.075 * k, top - 0.004 * k), dark, "opening"))
    # tongue sticking up at the front of the opening
    P.append(_rbox((0.075 * k, 0.03 * k, 0.07 * k), (0, -0.002 * k, top - 0.005 * k), up_m, 0.014 * k, "tongue", rot=(math.radians(-18), 0, 0)))
    # laces: across the front face of the upper, stepping down to the toe cap
    front = (-0.045 + 0.12) * k
    for j in range(4):
        z = top - 0.03 * k - j * 0.028 * k
        bpy.ops.mesh.primitive_cylinder_add(radius=0.0085 * k, depth=0.105 * k, location=(0, front + 0.002 * k, z), rotation=(0, math.pi / 2, 0), vertices=16)
        l = bpy.context.object; l.data.materials.append(la_m)
        for f in l.data.polygons: f.use_smooth = True
        P.append(l)
    return P


def place(parts, matrix):
    for p in parts:
        p.matrix_world = matrix @ p.matrix_world
    return parts
