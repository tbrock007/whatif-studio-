"""Stadium bowl with a Goof crowd on all four sides (from ep83, minus its section 340).
    import bowl; ST = bowl.build(home=RED, trim=CREAM, away=SKY, dark=NAVY)   -> dict(crowd, walls)
Call right after `from field import *` with WORLD_CFG set="field"."""
import random
from field import *
import street as STR
import world as WD
from mathutils import Matrix


def build(home, trim, away, dark, seed=1, wall=(0.05, 0.12, 0.32)):
    m = lambda n, c: smat(n, c, "slab")
    before = set(bpy.data.objects)
    build_field(endzone=home, crowd_cols=[home, trim, away, dark, (0.97, 0.97, 0.97), (0.3, 0.3, 0.32)])
    for o in [o for o in bpy.data.objects if o not in before and o.type == "MESH" and o.data.materials and o.data.materials[0] and o.data.materials[0].name.split(".")[0] in ("slab_stand", "slab_wall")]:
        bpy.data.objects.remove(o, do_unlink=True)
    R_ = random.Random(seed); random.seed(seed); items = []

    def fan(x, y, z, fx, fy):
        R = Matrix.Rotation(-math.atan2(fx, fy), 4, "Z")
        items.append((R_.choice(WD._fan_body), Matrix.Translation((x, y, z)) @ R)); items.append((R_.choice(WD._fan_head), Matrix.Translation((x, y, z + 0.44)) @ R))
    for sgn in (-1, 1):
        for r in range(12):
            y = -(GL + EZ) - 4
            while y < GL + EZ + 4:
                if R_.random() < 0.6:
                    fan(sgn * (HW + 9 + r * 0.9), y, 1.0 + r * 0.55, -sgn, 0)
                y += 0.8
            x = -HW - 6
            while x < HW + 6:
                if R_.random() < 0.6:
                    fan(x, sgn * (GL + EZ + 9 + r * 0.9), 3.3 + r * 0.55, 0, -sgn)
                x += 0.8
    crowd = merge_instances("crowd", items); crowd.visible_shadow = False
    wn = bpy.context.scene.world.node_tree.nodes["Background"]; wn.inputs[0].default_value = (0.36, 0.5, 0.85, 1); wn.inputs[1].default_value = 0.6
    WL, STP = m("bowlwall", wall), m("step", (0.2, 0.22, 0.29)); YL = GL + EZ + 10; B = STR.Batch("bowl")
    B.box((2 * HW + 60, 2 * (GL + EZ) + 60, 0.1), (0, 0, -0.075), m("apron", (0.035, 0.22, 0.045)))
    for sgn in (-1, 1):
        B.box((0.3, 2 * YL, 1.1), (sgn * (HW + 8), 0, 0.55), WL)
        for r in range(12):
            B.box((0.9, 2 * YL, 0.5 + r * 0.55), (sgn * (HW + 9 + r * 0.9), 0, (0.5 + r * 0.55) / 2 + 0.25), STP)
            B.box((2 * HW + 14, 0.9, 0.55), (0, sgn * (GL + EZ + 9 + r * 0.9), 3.0 + r * 0.55), STP)
        B.box((2 * HW + 16, 0.4, 3.3), (0, sgn * (GL + EZ + 8), 1.65), WL)
    B.done()
    C, CL, cr = STR.Batch("clouds"), m("cloud", (0.93, 0.95, 1.0)), random.Random(seed + 1)          # the sky behind every field shot used to be empty
    for sgn in (-1, 1):
        for k in range(16):
            x0, z0 = -210 + k * 28 + cr.uniform(-8, 8), cr.uniform(48, 120)
            for j in range(5): C.ico(cr.uniform(4, 8) * (1 - 0.13 * abs(j - 2)), (x0 + (j - 2) * 5.5, sgn * 190 + cr.uniform(-3, 3), z0 + cr.uniform(-1.5, 1.5)), CL)
    C.done()
    return dict(crowd=crowd)
