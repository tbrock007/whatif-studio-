"""Football set: turf with yard lines + numbers, colored end zones, goalposts, stands with the Goof crowd, stadium lights,
a football (replaces the basketball for place_ball), and props: leaf blower + wind/vacuum streaks + paper fan bags.
Import AFTER world with WORLD_CFG set="field".  Coordinates: x across the field, y down the field in METERS,
goal lines at y = +-GL, midfield y = 0. yd(n) -> meters."""
from world import *
import world as WD
from brand import smat, loft, ico, mesh_obj
from goof import box, disc, goofify_world
import bmesh

YD = 0.9144
GL = 50 * YD                 # goal line
EZ = 10 * YD                 # end zone depth
HW = 26.65 * YD              # half width (53.3 yd wide)


def yd(n):
    return n * YD


def own(n):
    """y of the offense's own n-yard line (offense drives toward +y)"""
    return -GL + yd(n)


def build_field(endzone=(0.0, 0.13, 0.32), crowd_cols=None):
    st = "slab"
    g1 = smat("turf1", (0.04, 0.26, 0.05), st); g2 = smat("turf2", (0.055, 0.32, 0.065), st)
    W_ = smat("paint", (0.96, 0.96, 0.96), st)
    cube((HW * 2 + 14, 2 * (GL + EZ) + 14, 0.2), (0, 0, -0.1), smat("surround", (0.035, 0.22, 0.045), st))
    for k in range(20):
        y0 = -GL + k * yd(5)
        cube((HW * 2, yd(5), 0.01), (0, y0 + yd(2.5), 0.005), g1 if k % 2 else g2)
    for sgn in (-1, 1):
        cube((HW * 2, EZ, 0.012), (0, sgn * (GL + EZ / 2), 0.006), smat("ez" + str(endzone), endzone, st))
    # lines
    for k in range(21):
        y = -GL + k * yd(5)
        cube((HW * 2, 0.12, 0.004), (0, y, 0.014), W_)
    for sgn in (-1, 1):
        cube((0.12, 2 * (GL + EZ), 0.004), (sgn * HW, 0, 0.014), W_)
        cube((HW * 2, 0.12, 0.004), (0, sgn * (GL + EZ), 0.014), W_)
    for k in range(1, 100):
        y = -GL + yd(k)
        for hx in (-yd(3.08), yd(3.08), -HW + 0.6, HW - 0.6):
            cube((0.4, 0.08, 0.004), (hx, y, 0.014), W_)
    # yard numbers
    for n in (10, 20, 30, 40, 50, 40, 30, 20, 10):
        pass
    for i, n in enumerate((10, 20, 30, 40, 50, 40, 30, 20, 10)):
        y = -GL + yd(10 * (i + 1))
        for sx in (-1, 1):
            text3d(str(n), 1.6, W_, None, (sx * (HW - 5.5), y, 0.02), (0, 0, math.pi / 2 if sx > 0 else -math.pi / 2))
    # goalposts (yellow, at the end lines)
    Y = smat("post", (0.98, 0.8, 0.08), st)
    for sgn in (-1, 1):
        yb = sgn * (GL + EZ)
        cyl(0.12, 3.05, (0, yb + sgn * 1.0, 1.52), Y)
        c = cyl(0.1, 1.2, (0, yb + sgn * 0.5, 3.05), Y); c.rotation_euler = (math.pi / 2, 0, 0)
        c = cyl(0.1, 5.64, (0, yb, 3.05), Y); c.rotation_euler = (0, math.pi / 2, 0)
        for sx in (-1, 1):
            cyl(0.07, 9.1, (sx * 2.82, yb, 3.05 + 4.55), Y)
    # stands (both sidelines + end zones) with the Goof crowd
    if crowd_cols:
        WD._fan_cols[:] = crowd_cols
    goofify_world(bright=False)
    ST = smat("stand", (0.18, 0.2, 0.26), st)
    rows = 14
    for sgn in (-1, 1):
        for r in range(rows):
            x = sgn * (HW + 6 + r * 0.9)
            cube((0.9, 2 * (GL + EZ) + 10, 0.5), (x, 0, 0.25 + r * 0.5), ST)
    for sgn in (-1, 1):
        for r in range(rows):
            y = sgn * (GL + EZ + 7 + r * 0.9)
            cube((2 * HW + 30, 0.9, 0.5), (0, y, 0.25 + r * 0.5), ST)
    WALL = smat("wall", (0.0, 0.13, 0.32), st)
    for sgn in (-1, 1):
        cube((0.3, 2 * (GL + EZ) + 10, 1.4), (sgn * (HW + 5.4), 0, 0.7), WALL)
        cube((2 * HW + 10, 0.3, 1.4), (0, sgn * (GL + EZ + 6.4), 0.7), WALL)
    # light: bright stadium day
    wn = bpy.context.scene.world.node_tree.nodes["Background"]
    wn.inputs[0].default_value = (0.42, 0.6, 0.9, 1); wn.inputs[1].default_value = 1.1
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 60))
    sun = bpy.context.object; sun.data.energy = 3.2; sun.data.angle = math.radians(3); sun.rotation_euler = (math.radians(38), 0, math.radians(30))


def merge_instances(name, items):
    """items: [(template_obj, Matrix)] -> ONE mesh object (keeps per-face materials). Thousands of crowd objects
    make every depsgraph update crawl; one merged mesh renders the same and costs nothing per frame."""
    bm = bmesh.new(); mats = []; slot = {}
    for tmpl, M in items:
        tb = bmesh.new(); tb.from_mesh(tmpl.data); bmesh.ops.transform(tb, matrix=M, verts=tb.verts)
        remap = []
        for m in tmpl.data.materials:
            if m.name not in slot:
                slot[m.name] = len(mats); mats.append(m)
            remap.append(slot[m.name])
        vmap = {}
        for v in tb.verts:
            vmap[v.index] = bm.verts.new(v.co)
        bm.verts.index_update()
        for f in tb.faces:
            try:
                nf = bm.faces.new([vmap[v.index] for v in f.verts])
                nf.material_index = remap[f.material_index] if remap else 0
            except ValueError:
                pass
        tb.free()
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o)
    for m in mats:
        o.data.materials.append(m)
    return o


def build_crowd_field(rows=14, density=0.8):
    """fans on every row of all four stands, merged into one mesh"""
    items = []
    def fan(x, y, z):
        rz = -math.atan2(0 - x, 0 - y)
        R = Matrix.Rotation(rz, 4, "Z")
        items.append((random.choice(WD._fan_body), Matrix.Translation((x, y, z)) @ R))
        items.append((random.choice(WD._fan_head), Matrix.Translation((x, y, z + 0.44 + random.uniform(-0.02, 0.04))) @ R))
    for sgn in (-1, 1):
        for r in range(rows):
            x = sgn * (HW + 6 + r * 0.9)
            y = -(GL + EZ) - 4
            while y < GL + EZ + 4:
                if random.random() < density:
                    fan(x + random.uniform(-0.1, 0.1), y + random.uniform(-0.1, 0.1), 0.5 + r * 0.5)
                y += 0.8
    for sgn in (-1, 1):
        for r in range(rows):
            y = sgn * (GL + EZ + 7 + r * 0.9)
            x = -HW - 12
            while x < HW + 12:
                if random.random() < density:
                    fan(x + random.uniform(-0.1, 0.1), y, 0.5 + r * 0.5)
                x += 0.8
    return merge_instances("crowd", items)


def make_football():
    """low-poly prolate ball, long axis = local Y; replaces the basketball in place_ball()"""
    st = "slab"
    o = loft("football", [(-0.15, 0.01, 0.01), (-0.11, 0.06, 0.06), (-0.04, 0.085, 0.085), (0.04, 0.085, 0.085), (0.11, 0.06, 0.06), (0.15, 0.01, 0.01)], 8,
             smat("pigskin", (0.45, 0.2, 0.08), st), None, False)
    o.rotation_euler = (-math.pi / 2, 0, 0)   # lofts run along z: tip it so the long axis is Y
    lace = box("lace", (0.012, 0.09, 0.006), (0, 0, 0.0), smat("lace", (0.97, 0.97, 0.97), st), o)
    lace.location = (0, -0.0, 0.086); lace.rotation_euler = (math.pi / 2, 0, 0)
    for k in range(4):
        box("lace", (0.03, 0.006, 0.006), (0, 0.086, -0.03 + k * 0.02), smat("lace", (0.97, 0.97, 0.97), st), o)
    WD.ball.hide_render = True
    for c in WD.ball.children:
        c.hide_render = True
    WD.ball = o
    return o


def spiral(t, axis_dir=(0, 1, 0)):
    """orientation for a thrown spiral pointing along axis_dir"""
    d = Vector(axis_dir).normalized()
    q = Vector((0, 1, 0)).rotation_difference(d)
    e = q.to_euler()
    WD.ball.rotation_euler = (e.x - math.pi / 2, e.y, e.z)


# ---------------------------------------------------------------- leaf blower + wind
def leaf_blower(person):
    """backpack blower + tube held in both hands. returns dict(nozzle=empty)"""
    st = "slab"; s = person.s
    OR = smat("blower", (0.95, 0.45, 0.05), st); BK = smat("blowk", (0.12, 0.12, 0.13), st)
    pack = box(person.root.name + "_pack", (0.3 * s, 0.2 * s, 0.36 * s), (0, -0.25 * s, 0.3 * s), OR, person.torso)
    box(person.root.name + "_eng", (0.22 * s, 0.1 * s, 0.14 * s), (0, -0.37 * s, 0.25 * s), BK, person.torso)
    # tube rides with the right hand
    hand = person.limbs["R"]["hand"]
    tube = loft(person.root.name + "_tube", [(0.05 * s, 0.05 * s, 0.05 * s), (-0.75 * s, 0.045 * s, 0.045 * s), (-0.95 * s, 0.035 * s, 0.035 * s)], 8, OR, hand, False)
    noz = empty(person.root.name + "_nozzle", (0, 0, -0.95 * s), hand)    # tube runs along the arm (hand -Z)
    return dict(nozzle=noz, tube=tube)


_streaks = []


def build_streaks(n=60):
    m = bpy.data.materials.new("wind"); m.use_nodes = True
    nt = m.node_tree; out = nt.nodes["Material Output"]; nt.nodes.remove(nt.nodes["Principled BSDF"])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.95, 0.97, 1.0, 1); em.inputs["Strength"].default_value = 1.4
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = 0.55
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
    leafm = [smat("leaf" + str(c), c, "slab") for c in ((0.85, 0.45, 0.05), (0.7, 0.25, 0.05), (0.9, 0.7, 0.1))]
    random.seed(11)
    for i in range(n):
        if i % 3 == 0:
            o = box("leaf", (0.12, 0.08, 0.006), (0, 0, -50), random.choice(leafm), None)
        else:
            o = loft("streak", [(0.0, 0.012, 0.012), (0.9, 0.005, 0.005)], 4, m, None, False)
        o.hide_render = True
        _streaks.append((o, random.random(), random.uniform(-1, 1), random.uniform(-1, 1), i % 3 == 0))


def wind(t, origin, direction, on=True, length=9.0, spread=0.18, speed=1.6, suck=False):
    """animated air streaks + leaves from origin along direction (suck=True runs them backwards into the nozzle)"""
    d = Vector(direction).normalized()
    side = d.cross(Vector((0, 0, 1))); side.normalize() if side.length > 1e-4 else None
    up = side.cross(d)
    q = Vector((0, 0, 1)).rotation_difference(d)
    for o, ph, a, b, isleaf in _streaks:
        if not on:
            o.hide_render = True; continue
        u = (t * speed + ph) % 1.0
        if suck:
            u = 1 - u
        dist = u * length
        r = spread * dist
        p = Vector(origin) + d * dist + side * a * r + up * b * r
        o.hide_render = False; o.location = p
        if isleaf:
            o.rotation_euler = (t * 7 + ph * 10, t * 5 + a * 6, t * 3)
        else:
            o.rotation_euler = q.to_euler(); o.scale = (1, 1, 0.6 + 0.8 * (1 - u))


def paper_bag(person):
    st = "slab"; s = person.s
    b = loft(person.root.name + "_bag", [(0.0, person.hw * 1.12, person.hd * 1.12), (0.72 * s, person.hw * 1.12, person.hd * 1.12)], 4,
             smat("bag", (0.72, 0.58, 0.38), st), person.neck, False)
    for sx in (-1, 1):
        disc(person.root.name + "_bageye", 0.03 * s, 6, (sx * 0.07 * s, person.hd * 1.13, 0.36 * s), smat("ink", (0.02, 0.02, 0.025), st), person.neck)
    return b


def nozzle(lb):
    """world position + blowing direction of the leaf blower"""
    WD.settle()
    m = lb["nozzle"].matrix_world
    return m.translation.copy(), (m.to_quaternion() @ Vector((0, 0, -1))).normalized()
