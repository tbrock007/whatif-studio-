"""Moon set: low-poly cratered surface, black sky with stars, Earth, lander, flag. Import AFTER world with WORLD_CFG set="moon".
build_moon(craters=[(x, y, radius, depth), ...]) ; MOON_G = 1.62"""
from world import *
import world as WD
from brand import smat, loft, ico, mesh_obj
import bmesh

MOON_G = 1.62
BASE_CRATERS = [(-30, 40, 9, 2.0), (25, 55, 14, 3.0), (-60, 90, 20, 4.0), (40, -30, 11, 2.2), (-45, -60, 16, 3.2),
                (70, 20, 25, 5.0), (-90, 10, 30, 5.5), (15, 160, 22, 4.0), (-20, 230, 35, 6.0), (60, 260, 28, 5.0)]


def terrain_z(x, y, craters):
    edge = max(abs(x) - 9.5, abs(y) - 16.5, 0.0)
    amp = min(1.0, edge / 30.0)
    z = 0.35 * math.sin(x * 0.07) * math.cos(y * 0.05) + 0.25 * math.sin(x * 0.19 + y * 0.13) + 0.6 * math.sin(x * 0.011 + 1.3) * math.cos(y * 0.013)
    for cx, cy, R, D in craters:
        d = math.hypot(x - cx, y - cy) / R
        if d < 1.0:
            z -= D * (1 - d * d)
        z += 0.3 * D * math.exp(-((d - 1.0) / 0.18) ** 2)
    return -0.04 + z * amp * amp * (3 - 2 * amp)


def grid(name, x0, x1, y0, y1, nx, ny, craters, m):
    bm = bmesh.new(); vs = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            x = lerp(x0, x1, i / nx); y = lerp(y0, y1, j / ny)
            row.append(bm.verts.new((x, y, terrain_z(x, y, craters))))
        vs.append(row)
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    return mesh_obj(name, bm, m, None, False)


def build_moon(craters=()):
    C = list(BASE_CRATERS) + list(craters)
    st = "slab"
    G1 = smat("moon", (0.42, 0.42, 0.44), st); G2 = smat("moon2", (0.36, 0.36, 0.38), st)
    grid("moon_near", -60, 60, -45, 75, 60, 60, C, G1)
    for (x0, x1, y0, y1) in ((-450, -60, -450, 450), (60, 450, -450, 450), (-60, 60, 75, 450), (-60, 60, -450, -45)):
        grid("moon_far", x0, x1, y0, y1, max(8, int((x1 - x0) / 9)), max(8, int((y1 - y0) / 9)), C, G2)
    # scattered rocks
    R = smat("rock", (0.33, 0.33, 0.35), st)
    random.seed(7)
    for i in range(140):
        x = random.uniform(-70, 70); y = random.uniform(-50, 90)
        if abs(x) < 9.5 and -16 < y < 17:
            continue
        r = random.uniform(0.15, 0.9)
        ico("rock", r, (x, y, terrain_z(x, y, C) + r * 0.3), R, None, 1, (1, random.uniform(0.7, 1.3), random.uniform(0.5, 0.9)))
    # sky: black + stars
    wn = bpy.context.scene.world.node_tree.nodes["Background"]
    wn.inputs[0].default_value = (0.004, 0.004, 0.008, 1); wn.inputs[1].default_value = 1.0
    star_m = mat("star", (1, 1, 1), 0.5, emit=6.0)
    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.6, subdivisions=1, location=(0, 0, -500))
    star = bpy.context.object; star.data.materials.append(star_m)
    for i in range(700):
        th = random.uniform(0, 2 * math.pi); ph = random.uniform(0.04, 1.45)
        r = 600
        o = star.copy(); S.collection.objects.link(o)
        o.location = (r * math.cos(th) * math.cos(ph), r * math.sin(th) * math.cos(ph), r * math.sin(ph))
        o.scale = (random.uniform(0.4, 1.6),) * 3
    # Earth
    earth = sphere(28, (-140, 380, 120), None, None, seg=32)
    em = bpy.data.materials.new("earth"); em.use_nodes = True
    nt = em.node_tree; p = nt.nodes["Principled BSDF"]
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.2; nz.inputs["Detail"].default_value = 3
    rp = nt.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.interpolation = "CONSTANT"
    rp.color_ramp.elements[0].color = (0.03, 0.18, 0.6, 1); rp.color_ramp.elements[1].position = 0.55; rp.color_ramp.elements[1].color = (0.15, 0.5, 0.15, 1)
    e3 = rp.color_ramp.elements.new(0.68); e3.color = (0.95, 0.95, 0.97, 1)
    nt.links.new(nz.outputs["Fac"], rp.inputs[0]); nt.links.new(rp.outputs[0], p.inputs["Base Color"])
    nt.links.new(rp.outputs[0], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = 0.35
    earth.data.materials.append(em)
    for poly in earth.data.polygons:
        poly.use_smooth = True
    # lander
    GOLD = smat("foil", (0.85, 0.62, 0.15), st); GREY = smat("landg", (0.7, 0.7, 0.72), st)
    lx, ly = -14, 22; lz = terrain_z(lx, ly, C)
    loft("lander", [(lz + 1.0, 1.6, 1.6), (lz + 2.4, 1.7, 1.7), (lz + 2.5, 1.3, 1.3)], 8, GOLD, None, False)
    loft("lander_top", [(lz + 2.5, 1.1, 1.0), (lz + 3.6, 1.0, 0.9), (lz + 3.8, 0.6, 0.5)], 6, GREY, None, False)
    for a in range(4):
        ang = a * math.pi / 2 + math.pi / 4
        fx, fy = lx + 2.4 * math.cos(ang), ly + 2.4 * math.sin(ang)
        o = loft("leg", [(0, 0.08, 0.08), (2.2, 0.06, 0.06)], 6, GREY, None, False)
        o.location = (fx, fy, lz); o.rotation_euler = (math.radians(-28) * math.sin(ang) * 0, 0, 0)
        loft("pad", [(lz, 0.35, 0.35), (lz + 0.08, 0.3, 0.3)], 8, GREY, None, False).location = (fx, fy, 0)
    for o in [ob for ob in bpy.data.objects if ob.name.startswith("lander")]:
        o.location.x += lx; o.location.y += ly
    # flag
    fx, fy = 11.5, 19.0; fz = terrain_z(fx, fy, C)
    cyl(0.03, 2.6, (fx, fy, fz + 1.3), mat("flagpole", (0.85, 0.85, 0.87), 0.3, metal=0.7))
    fl = bpy.data.materials.new("flag"); fl.use_nodes = True
    nt = fl.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 13 * math.pi
    nt.links.new(sep.outputs[2], mul.inputs[0])
    sn = nt.nodes.new("ShaderNodeMath"); sn.operation = "SINE"; nt.links.new(mul.outputs[0], sn.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; nt.links.new(sn.outputs[0], gt.inputs[0])
    stripes = nt.nodes.new("ShaderNodeMix"); stripes.data_type = "RGBA"
    stripes.inputs[6].default_value = (0.97, 0.97, 0.97, 1); stripes.inputs[7].default_value = (0.75, 0.05, 0.08, 1)
    nt.links.new(gt.outputs[0], stripes.inputs[0])
    # canton: x < 0.4 and z > 0.46
    cx_ = nt.nodes.new("ShaderNodeMath"); cx_.operation = "LESS_THAN"; cx_.inputs[1].default_value = 0.4; nt.links.new(sep.outputs[0], cx_.inputs[0])
    cz_ = nt.nodes.new("ShaderNodeMath"); cz_.operation = "GREATER_THAN"; cz_.inputs[1].default_value = 0.46; nt.links.new(sep.outputs[2], cz_.inputs[0])
    both = nt.nodes.new("ShaderNodeMath"); both.operation = "MULTIPLY"; nt.links.new(cx_.outputs[0], both.inputs[0]); nt.links.new(cz_.outputs[0], both.inputs[1])
    can = nt.nodes.new("ShaderNodeMix"); can.data_type = "RGBA"; can.inputs[7].default_value = (0.05, 0.1, 0.4, 1)
    nt.links.new(both.outputs[0], can.inputs[0]); nt.links.new(stripes.outputs[2], can.inputs[6]); nt.links.new(can.outputs[2], p.inputs["Base Color"])
    cube((1.5, 0.02, 0.85), (fx + 0.76, fy, fz + 2.15), fl)
    cyl(0.02, 1.5, (fx + 0.76, fy, fz + 2.58), mat("flagpole2", (0.85, 0.85, 0.87), 0.3)).rotation_euler = (0, math.pi / 2, 0)
    # light: hard low sun + faint earthshine fill
    for o in list(bpy.data.objects):
        if o.type == "LIGHT":
            bpy.data.objects.remove(o)
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 50))
    sun = bpy.context.object; sun.data.energy = 4.2; sun.data.angle = math.radians(1.0); sun.rotation_euler = (math.radians(-52), 0, math.radians(28))
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 50))
    fill = bpy.context.object; fill.data.energy = 0.9; fill.data.color = (0.6, 0.7, 1.0); fill.rotation_euler = (math.radians(45), 0, math.radians(-20))
    return C


def astronaut(name, height=1.8, faces=("neutral",), skin=(0.95, 0.78, 0.65), visor=False):
    from goof import Goof
    a = Goof(name, height, dict(jersey=(0.94, 0.94, 0.95), pants=(0.94, 0.94, 0.95), sleeves=True, trim=(0.75, 0.75, 0.78), shoes=(0.85, 0.85, 0.88)),
             dict(skin=skin, hair=(0.3, 0.2, 0.1), build=1.25), faces=faces)
    bubble(a)
    WHITE = smat("suit", (0.94, 0.94, 0.95), "slab")
    loft(name + "_pack", [(0.08 * a.s, 0.17 * a.s, 0.07 * a.s, (0, -0.2 * a.s)), (0.5 * a.s, 0.17 * a.s, 0.07 * a.s, (0, -0.2 * a.s))], 4, WHITE, a.torso, False)
    return a


def bubble(person):
    """clear fishbowl helmet"""
    g = bpy.data.materials.get("helmet_glass")
    if g is None:
        g = bpy.data.materials.new("helmet_glass"); g.use_nodes = True
        nt = g.node_tree; out = nt.nodes["Material Output"]; nt.nodes.remove(nt.nodes["Principled BSDF"])
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); gl = nt.nodes.new("ShaderNodeEmission"); gl.inputs["Color"].default_value = (0.85, 0.93, 1.0, 1); gl.inputs["Strength"].default_value = 0.8
        fr = nt.nodes.new("ShaderNodeLayerWeight"); fr.inputs["Blend"].default_value = 0.15
        mx = nt.nodes.new("ShaderNodeMixShader")
        k = nt.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = 0.35
        nt.links.new(fr.outputs["Fresnel"], k.inputs[0]); nt.links.new(k.outputs[0], mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2])
        geo = nt.nodes.new("ShaderNodeNewGeometry"); mx2 = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(geo.outputs["Backfacing"], mx2.inputs[0]); nt.links.new(mx.outputs[0], mx2.inputs[1]); nt.links.new(tr.outputs[0], mx2.inputs[2])
        nt.links.new(mx2.outputs[0], out.inputs[0])
    s = person.s
    h = sphere(0.42 * s, (0, 0, 0.33 * s), g, person.neck, seg=24)
    loft(person.root.name + "_ring", [(-0.02 * s, 0.24 * s, 0.22 * s), (0.04 * s, 0.25 * s, 0.23 * s)], 12, smat("ring", (0.75, 0.75, 0.78), "slab"), person.neck, False, cap=False)
    for poly in h.data.polygons:
        poly.use_smooth = True
    return h
