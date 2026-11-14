"""Low-poly cartoon Canada goose (Goof house style: hexagon eyes, angry brows). Import after world/field.
goose_template()  -> one joined mesh object (hidden at z=-50), feet at z=0, facing +y, ~1.05 m tall
hero_goose(tpl)   -> a linked copy you can move/rotate per frame
flock(tpl, spots) -> ONE merged mesh of many geese (static, cheap); move the whole object to make them fly"""
from world import *
import world as WD
from brand import smat
from goof import disc, stripes_mat
import bpy


def goose_template(name="goose", ref=False):
    st = "slab"
    BR = smat("g_brown", (0.42, 0.32, 0.22), st); BRD = smat("g_brown_d", (0.3, 0.22, 0.15), st)
    CR = smat("g_cream", (0.88, 0.84, 0.74), st); BK = smat("g_black", (0.04, 0.04, 0.05), st)
    WH = smat("g_white", (0.97, 0.97, 0.97), st); OR = smat("g_beak", (0.12, 0.12, 0.12), st)
    parts = []
    if ref:   # referee shirt: vertical black-and-white stripes on the body, breast and wings
        BR = BRD = CR = stripes_mat("g_ref_stripes", period=0.09)
    def add(o):
        parts.append(o); return o
    b = add(sphere(1.0, (0, 0, 0.58), BR, None, seg=10)); b.scale = (0.26, 0.44, 0.24)
    add(sphere(1.0, (0, 0.2, 0.55), CR, None, seg=8)).scale = (0.21, 0.24, 0.21)
    add(sphere(1.0, (0, -0.4, 0.66), BRD, None, seg=8)).scale = (0.13, 0.16, 0.08)          # tail
    for sx in (-1, 1):
        w = add(sphere(1.0, (sx * 0.21, -0.05, 0.63), BRD, None, seg=8)); w.scale = (0.07, 0.34, 0.14)  # folded wings
    n = add(cyl(0.06, 0.52, (0, 0.33, 0.9), BK, None, verts=8)); n.rotation_euler = (math.radians(-18), 0, 0)
    h = add(sphere(1.0, (0, 0.43, 1.16), BK, None, seg=10)); h.scale = (0.1, 0.13, 0.1)
    add(cube((0.21, 0.12, 0.07), (0, 0.41, 1.11), WH, None))                                  # white chinstrap
    bk = add(cyl(0.035, 0.14, (0, 0.59, 1.13), OR, None, verts=6)); bk.rotation_euler = (math.radians(90), 0, 0)
    for sx in (-1, 1):
        e = add(disc("ge", 0.035, 6, (sx * 0.075, 0.49, 1.19), WH, None, (1, 1.2), math.pi / 6)); e.rotation_euler = (0, 0, -math.radians(90 * sx))
        p = add(disc("gp", 0.016, 6, (sx * 0.082, 0.51, 1.185), BK, None, (1, 1), math.pi / 6)); p.rotation_euler = (0, 0, -math.radians(90 * sx))
        br = add(cube((0.012, 0.06, 0.016), (sx * 0.08, 0.5, 1.235), WH, None)); br.rotation_euler = (math.radians(25 * sx), 0, 0)  # angry brows
        add(cyl(0.02, 0.36, (sx * 0.08, 0.02, 0.18), BK, None, verts=6))                       # legs
        add(cube((0.09, 0.12, 0.02), (sx * 0.08, 0.06, 0.01), BK, None))                       # feet
    if ref:   # whistle on a lanyard + a little black ref cap
        add(cyl(0.022, 0.1, (0.05, 0.6, 1.1), smat("whistle", (0.75, 0.75, 0.78), st), None, verts=6)).rotation_euler = (math.radians(90), 0, 0)
        cap = add(sphere(1.0, (0, 0.42, 1.24), BK, None, seg=8)); cap.scale = (0.105, 0.12, 0.05)
        add(cube((0.16, 0.1, 0.012), (0, 0.55, 1.225), BK, None))
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    g = bpy.context.object; g.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)   # origin at the feet
    g.location = (0, 0, -50)
    return g


def hero_goose(tpl, name="hero_goose"):
    o = tpl.copy(); o.name = name; S.collection.objects.link(o)
    o.location = (0, -300, 0)
    return o


def waddle(o, t, x, y, face=0.0, speed=1.0, s=1.0, z=0.0, honk=False):
    """place a hero goose: side-to-side waddle, bob; honk=True stretches it tall"""
    ph = t * 9 * speed
    o.location = (x, y, z + 0.03 * abs(math.sin(ph)))
    o.rotation_euler = (math.radians(-12 if honk else 0), math.radians(8 * math.sin(ph)), -math.radians(face))
    o.scale = (s, s, s * (1.25 if honk else 1.0))


def flock(tpl, spots, name="flock"):
    """spots: [(x, y, face_deg, scale)] -> one merged mesh"""
    from field import merge_instances
    from mathutils import Matrix
    items = []
    for x, y, f, sc in spots:
        M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(-math.radians(f), 4, "Z") @ Matrix.Scale(sc, 4)
        items.append((tpl, M))
    return merge_instances(name, items)
