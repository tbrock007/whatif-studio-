"""Reusable world kit: render setup, arena + court, toy characters (Person), ball, camera, helpers, render runner.
An episode sets WORLD_CFG (optional) then `from world import *`, builds its cast and shots, and calls run(SHOTS, DUR)."""
import bpy, bmesh, math, random, sys, os, json, time
import time as _time
_T0 = _time.time()
from mathutils import Vector

random.seed(7)
OUT = os.environ.get("OUT_DIR", "/tmp/frames")
CFG = dict(fans=[(0.33, 0.12, 0.55), (0.98, 0.72, 0.1), (0.95, 0.95, 0.95), (0.1, 0.1, 0.12), (0.8, 0.15, 0.15), (0.15, 0.35, 0.75)],
           paint=(0.05, 0.12, 0.42), jumbo=(0.25, 0.1, 0.45), led=(0.1, 0.4, 1.0))
CFG.update(getattr(sys.modules.get("__main__"), "WORLD_CFG", {}))
os.makedirs(OUT, exist_ok=True)
FPS = 24
RIM = Vector((0, 12.37, 3.05))

# ---------------------------------------------------------------- setup
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.engine = "CYCLES"
S.cycles.device = "CPU"
S.cycles.samples = 8
S.cycles.use_denoising = True
S.cycles.max_bounces = 3
S.cycles.diffuse_bounces = 2
S.cycles.glossy_bounces = 1
S.cycles.transmission_bounces = 0
S.cycles.transparent_max_bounces = 8
S.render.use_persistent_data = True
if os.environ.get("GPU"):
    _p = bpy.context.preferences.addons["cycles"].preferences
    _type = "OPTIX"
    try:
        _p.compute_device_type = "OPTIX"; _p.get_devices()
        if not any(d.type == "OPTIX" for d in _p.devices):
            raise RuntimeError
    except Exception:
        _type = "CUDA"; _p.compute_device_type = "CUDA"; _p.get_devices()
    for _d in _p.devices:
        _d.use = _d.type == _type
    S.cycles.device = "GPU"
    S.cycles.denoiser = "OPENIMAGEDENOISE"  # OptiX denoiser fails in Modal containers; OIDN is proven
    S.cycles.samples = 16
    print("GPU devices:", [(d.name, d.type) for d in _p.devices if d.use], flush=True)
if os.environ.get("ENGINE") == "EEVEE":
    S.render.engine = "BLENDER_EEVEE"
    try:
        S.eevee.taa_render_samples = int(os.environ.get("TAA", "16")); S.eevee.use_raytracing = os.environ.get("RAYTRACE") is not None
    except Exception as e:
        print("eevee", e)
    S.view_settings.exposure = 0.35  # EEVEE renders ~25% darker than Cycles; match the v3 look
if os.environ.get("ENGINE") == "WORKBENCH":                         # flat cartoon look, fast on plain CPUs
    S.render.engine = "BLENDER_WORKBENCH"
    sh = S.display.shading
    sh.light = os.environ.get("WB_LIGHT", "FLAT"); sh.color_type = os.environ.get("WB_COLOR", "MATERIAL")
    sh.show_shadows = True; sh.shadow_intensity = 0.35
    sh.show_object_outline = True; sh.object_outline_color = (0.02, 0.02, 0.03)
    sh.show_cavity = bool(os.environ.get("WB_CAVITY"))
    if sh.show_cavity:
        sh.cavity_type = "BOTH"; sh.cavity_ridge_factor = 1.0; sh.cavity_valley_factor = 1.0
        sh.curvature_ridge_factor = 1.0; sh.curvature_valley_factor = 1.0
    S.display.render_aa = "8"
    S.display.light_direction = (0.35, -0.45, 0.82)
if os.environ.get("JPEG"):
    pass
S.render.image_settings.file_format = "JPEG" if os.environ.get("JPEG") else "PNG"
S.render.image_settings.quality = 92
S.view_settings.view_transform = "Standard"
world = bpy.data.worlds.new("w"); S.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.016, 0.035, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 1.0


def mat(name, color, rough=0.5, emit=0.0, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if emit:
        p.inputs["Emission Color"].default_value = (*color, 1)
        p.inputs["Emission Strength"].default_value = emit
    return m


POLY = os.environ.get("STYLE", CFG.get("style", "")) == "poly"


def add(obj, m=None, parent=None):
    if m:
        obj.data.materials.append(m)
    if parent:
        obj.parent = parent
    for poly in getattr(obj.data, "polygons", []):
        poly.use_smooth = not POLY
    return obj


def cube(size, loc, m=None, parent=None, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.scale = size
    if bevel:
        b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 2
    return add(o, m, parent)


def cyl(r, depth, loc, m=None, parent=None, verts=16):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, vertices=min(verts, 8) if POLY else verts)
    return add(bpy.context.object, m, parent)


def sphere(r, loc, m=None, parent=None, seg=24):
    if POLY:
        seg = min(seg, 10)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=max(5, seg // 2))
    return add(bpy.context.object, m, parent)


def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None)
    S.collection.objects.link(e)
    e.location = loc
    if parent:
        e.parent = parent
    return e


def strip(points, width, m, z=0.004):
    """flat line strip on the floor"""
    me = bpy.data.meshes.new("line"); bm = bmesh.new()
    prev = None
    for i in range(len(points) - 1):
        a, b = Vector((*points[i], z)), Vector((*points[i + 1], z))
        d = (b - a).normalized(); n = Vector((-d.y, d.x, 0)) * width / 2
        vs = [bm.verts.new(a - n), bm.verts.new(a + n), bm.verts.new(b + n), bm.verts.new(b - n)]
        bm.faces.new(vs)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("line", me); S.collection.objects.link(o)
    o.data.materials.append(m)
    return o


def arc(cx, cy, r, a0, a1, n=64):
    return [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


# ---------------------------------------------------------------- materials
M_WOOD = bpy.data.materials.new("wood"); M_WOOD.use_nodes = True
nt = M_WOOD.node_tree; p = nt.nodes["Principled BSDF"]
wave = nt.nodes.new("ShaderNodeTexWave"); wave.inputs["Scale"].default_value = 1.2
wave.bands_direction = "X"; wave.inputs["Distortion"].default_value = 3
ramp = nt.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].color = (0.42, 0.2, 0.07, 1)
ramp.color_ramp.elements[1].color = (0.58, 0.3, 0.11, 1)
nt.links.new(wave.outputs["Fac"], ramp.inputs[0]); nt.links.new(ramp.outputs[0], p.inputs["Base Color"])
p.inputs["Roughness"].default_value = 0.28
M_PAINT = mat("paint", CFG["paint"], 0.35)
M_LINE = mat("line", (0.95, 0.95, 0.92), 0.4)
M_OOB = mat("oob", (0.05, 0.07, 0.16), 0.4)
M_SKIN_K = mat("skinK", (0.8, 0.52, 0.42), 0.6)
M_SKIN_N = mat("skinN", (0.42, 0.27, 0.18), 0.6)
M_KEV = mat("kevin", (0.95, 0.22, 0.02), 0.55)
M_NBA = mat("nba", (0.33, 0.12, 0.55), 0.5)
M_NBA_TRIM = mat("nbatrim", (0.98, 0.72, 0.1), 0.45)
M_SHOE = mat("shoe", (0.95, 0.95, 0.95), 0.4)
M_SHOE_K = mat("shoeK", (0.15, 0.15, 0.15), 0.6)
M_BALL = mat("ball", (0.85, 0.32, 0.06), 0.65)
M_RIM = mat("rim", (1.0, 0.25, 0.02), 0.3, metal=0.6)
M_GLASS = mat("glass", (0.9, 0.95, 1.0), 0.05); M_GLASS.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.35
M_POLE = mat("pole", (0.1, 0.1, 0.12), 0.4, metal=0.5)
M_NET = mat("net", (0.98, 0.98, 0.98), 0.6)
M_SCREEN = mat("screen", (0.55, 0.85, 1.0), 0.2, emit=25.0)
M_PHONE = mat("phone", (0.02, 0.02, 0.02), 0.3)
M_HAIR = mat("hair", (0.12, 0.07, 0.04), 0.8)
M_GLASSES = mat("glasses", (0.05, 0.05, 0.05), 0.3)
SEATS = [mat(f"seat{i}", c, 0.7) for i, c in enumerate([(0.08, 0.1, 0.3), (0.5, 0.05, 0.05), (0.9, 0.9, 0.9), (0.2, 0.2, 0.2), (0.9, 0.6, 0.1), (0.1, 0.3, 0.6)])]
M_STAND = mat("stand", (0.03, 0.035, 0.06), 0.8)
M_LED = mat("led", CFG["led"], 0.5, emit=3.0)

if CFG.get("set", "arena") not in ("field", "street"):
    # ---------------------------------------------------------------- court
    floor = cube((30, 40, 0.2), (0, 6, -0.1), M_OOB) if CFG.get("set", "arena") == "arena" else None
    court = cube((15, 28, 0.02), (0, 0, 0.0), M_WOOD)
    key = cube((4.9, 5.8, 0.004), (0, 13.9 - 2.9, 0.012), M_PAINT)
    W = 0.06
    for pts in [
        [(-7.5, 13.9), (7.5, 13.9)], [(-7.5, -14), (-7.5, 13.9)], [(7.5, -14), (7.5, 13.9)], [(-7.5, 0), (7.5, 0)],
        [(-2.45, 13.9), (-2.45, 8.1), (2.45, 8.1), (2.45, 13.9)],
    ]:
        strip(pts, W, M_LINE, 0.016)
    strip(arc(0, 0, 1.8, 0, 2 * math.pi), W, M_LINE, 0.016)
    strip(arc(0, 8.1, 1.8, math.pi, 2 * math.pi), W, M_LINE, 0.016)
    a = math.acos(6.6 / 6.75)
    strip([(-6.6, 13.9), (-6.6, 12.37 - 0.0)] + arc(0, 12.37, 6.75, math.pi + a - 0.0, 2 * math.pi - a)[::-1][::-1] if False else
          [(-6.6, 13.9), (-6.6, 12.37 - 6.75 * math.sin(a))] + arc(0, 12.37, 6.75, math.pi + a, 2 * math.pi - a) + [(6.6, 12.37 - 6.75 * math.sin(a)), (6.6, 13.9)], W, M_LINE, 0.016)
    # fix arc orientation: arc should bulge toward half court (negative y) -> sin negative between pi and 2pi ok

    # hoop
    cyl(0.1, 3.4, (0, 14.9, 1.7), M_POLE)
    cube((0.12, 1.4, 0.12), (0, 14.2, 3.35), M_POLE)
    cube((1.83, 0.04, 1.07), (0, 12.75 + 0.0, 3.45), M_GLASS)
    for pts in [[(-0.3, 0), (0.3, 0)]]:
        pass
    cube((0.6, 0.045, 0.04), (0, 12.725, 3.2), M_LINE); cube((0.6, 0.045, 0.04), (0, 12.725, 3.62), M_LINE)
    cube((0.04, 0.045, 0.45), (-0.3, 12.725, 3.41), M_LINE); cube((0.04, 0.045, 0.45), (0.3, 12.725, 3.41), M_LINE)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.23, minor_radius=0.012, location=RIM)
    add(bpy.context.object, M_RIM)
    bpy.ops.mesh.primitive_cone_add(radius1=0.15, radius2=0.23, depth=0.42, location=(RIM.x, RIM.y, RIM.z - 0.21), end_fill_type="NOTHING", vertices=14)
    net = add(bpy.context.object, M_NET)
    wf = net.modifiers.new("w", "WIREFRAME"); wf.thickness = 0.008
    cube((0.1, 0.25, 0.03), (0, 12.55, 3.05), M_RIM)

# stands with toy fans (linked duplicates for speed)
_fan_cols = CFG["fans"]
_skins = [(0.93, 0.72, 0.58), (0.62, 0.42, 0.3), (0.42, 0.27, 0.17), (0.85, 0.62, 0.48)]
_fan_body = []
for c in _fan_cols:
    bpy.ops.mesh.primitive_cylinder_add(radius=0.2, depth=0.5, vertices=12, location=(0, 0, -50))
    o = bpy.context.object; bv = o.modifiers.new("b", "BEVEL"); bv.width = 0.15; bv.segments = 3; bv.limit_method = "NONE"
    o.data.materials.append(mat("fan", c, 0.7)); _fan_body.append(o)
_fan_head = []
for c in _skins:
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.15, segments=12, ring_count=8, location=(0, 0, -50))
    o = bpy.context.object; o.data.materials.append(mat("fanskin", c, 0.6)); _fan_head.append(o)


def _fan(x, y, z):
    b = random.choice(_fan_body).copy(); b.location = (x, y, z + 0.25); S.collection.objects.link(b)
    h = random.choice(_fan_head).copy(); h.location = (x, y, z + 0.62 + random.uniform(-0.03, 0.05)); S.collection.objects.link(h)


_CROWD = {"built": False}


def build_crowd():
    """built last: every bpy.ops call gets slower with each object in the scene.
    Builds once: scenes that build + merge their own crowd must not get a second, unmerged one from run()."""
    if not ARENA or _CROWD["built"]:
        return
    _CROWD["built"] = True
    for side in (-1, 1):
        for row in range(9):
            x = side * (10 + row * 0.9)
            cube((0.9, 34, 0.5), (x, 4, 0.25 + row * 0.5), M_STAND)
            for k in range(44):
                if random.random() < 0.85:
                    _fan(x + random.uniform(-0.12, 0.12), -17 + k * 0.78 + random.uniform(-0.1, 0.1), 0.5 + row * 0.5)
    for row in range(9):
        y = 18 + row * 0.9
        cube((34, 0.9, 0.5), (0, y, 0.25 + row * 0.5), M_STAND)
        for k in range(42):
            if random.random() < 0.85:
                _fan(-16 + k * 0.78 + random.uniform(-0.1, 0.1), y, 0.5 + row * 0.5)

ARENA = CFG.get("set", "arena") == "arena"
if ARENA:
    for side in (-1, 1):
        cube((0.1, 30, 0.6), (side * 9.3, 4, 0.3), M_LED)
    cube((20, 0.1, 0.6), (0, 17.2, 0.3), M_LED)
    # roof, truss lights, jumbotron
    cube((60, 60, 0.5), (0, 4, 16), mat("roof", (0.02, 0.025, 0.04), 0.9))
    for x in (-6, -2, 2, 6):
        for y in (-6, 0, 6, 12):
            cube((0.5, 0.5, 0.15), (x, y, 15.6), mat("lamp", (1, 0.97, 0.9), 0.3, emit=8))
    jb = cube((4.2, 2.4, 2.4), (0, 4, 11.5), mat("jbody", (0.05, 0.05, 0.06), 0.5))
    for sx, sy, rz in ((0, -1.21, 0), (0, 9.21 - 4, 0)):
        pass
    cube((3.8, 0.02, 1.9), (0, 4 - 1.22, 11.5), mat("jscreen", CFG["jumbo"], 0.3, emit=2.5))
    # lights
    for x, y in [(-4, -4), (4, -4), (-4, 6), (4, 6), (0, 12)]:
        bpy.ops.object.light_add(type="AREA", location=(x, y, 11))
        L = bpy.context.object; L.data.energy = 1100; L.data.size = 5; L.data.color = (1, 0.96, 0.9)
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 20))
    sun = bpy.context.object; sun.data.energy = 0.35; sun.rotation_euler = (0.6, 0.3, 0.4)

# ---------------------------------------------------------------- characters
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sneaker as SNK  # noqa
from mathutils import Matrix
FACE = {
    "neutral":    dict(eye_h=1.05, pupil=1.0, pdz=0.0, lid=0, tilt=0, bdz=0.0, mouth="line"),
    "scared":     dict(eye_h=1.3, pupil=0.75, pdz=0.0, lid=0, tilt=20, bdz=0.012, mouth="o_small"),
    "bored":      dict(eye_h=1.05, pupil=1.0, pdz=-0.006, lid=0.55, tilt=0, bdz=-0.004, mouth="line"),
    "determined": dict(eye_h=1.0, pupil=1.0, pdz=0.0, lid=0.25, tilt=-18, bdz=-0.006, mouth="line"),
    "hyped":      dict(eye_h=1.15, pupil=1.0, pdz=0.0, lid=0, tilt=-6, bdz=0.012, mouth="grin_big"),
    "shocked":    dict(eye_h=1.4, pupil=0.65, pdz=0.0, lid=0, tilt=0, bdz=0.018, mouth="o_big"),
    "smug":       dict(eye_h=1.0, pupil=1.0, pdz=-0.003, lid=0.5, tilt=0, bdz=0.0, mouth="smirk"),
}
M_EYE = mat("eyew", (0.98, 0.98, 0.98), 0.2); M_PUP = mat("pupil", (0.03, 0.03, 0.03), 0.15)
M_MOUTH = mat("mouth", (0.35, 0.07, 0.07), 0.6); M_TEETH = mat("teeth", (0.98, 0.98, 0.96), 0.3)
M_BROW = mat("brow", (0.1, 0.07, 0.05), 0.8); M_SOCK = mat("sock", (0.98, 0.98, 0.98), 0.8)


def text3d(t, size, m, parent, loc, rot):
    bpy.ops.object.text_add(location=loc, rotation=rot)
    o = bpy.context.object; o.data.body = t; o.data.size = size; o.data.align_x = "CENTER"; o.data.align_y = "CENTER"
    o.data.extrude = 0.004
    fp = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    if os.path.exists(fp): o.data.font = bpy.data.fonts.load(fp, check_existing=True)
    o.data.materials.append(m); o.parent = parent; return o


class Person:
    def build_face(self, ex, skin):
        s = self.s; E = FACE[ex]; P = []
        for sx in (-1, 1):
            ec = (sx * 0.045 * s, 0.104 * s, 0.158 * s)
            o = sphere(0.03 * s, ec, M_EYE, self.neck, seg=16); o.scale = (1, 0.55, E["eye_h"]); P.append(o)
            o = sphere(0.015 * s * E["pupil"], (ec[0], 0.121 * s, ec[2] + E["pdz"] * s), M_PUP, self.neck, seg=12); P.append(o)
            if E["lid"]:
                o = sphere(0.032 * s, (ec[0], 0.106 * s, ec[2] + (0.03 - 0.035 * E["lid"]) * s), skin, self.neck, seg=16); o.scale = (1.05, 0.62, 0.62); P.append(o)
            b = cube((0.042 * s, 0.008 * s, 0.01 * s), (ec[0], 0.118 * s, (0.196 + E["bdz"]) * s), M_BROW, self.neck, bevel=0.002)
            b.rotation_euler = (0, math.radians(-sx * E["tilt"]), 0); P.append(b)
        mc = (0, 0.12 * s, 0.098 * s); m = E["mouth"]
        if m == "o_small":
            o = sphere(0.016 * s, mc, M_MOUTH, self.neck, seg=12); o.scale = (1.1, 0.5, 1.3)
        elif m == "o_big":
            o = sphere(0.024 * s, mc, M_MOUTH, self.neck, seg=12); o.scale = (1.0, 0.5, 1.45)
        elif m == "grin_big":
            o = sphere(0.027 * s, (0, 0.116 * s, 0.094 * s), M_MOUTH, self.neck, seg=16); o.scale = (1.6, 0.5, 0.95)
            P.append(cube((0.055 * s, 0.006 * s, 0.009 * s), (0, 0.128 * s, 0.108 * s), M_TEETH, self.neck, bevel=0.002))
        elif m == "smirk":
            o = cube((0.04 * s, 0.006 * s, 0.006 * s), (0.008 * s, 0.121 * s, 0.1 * s), M_MOUTH, self.neck, bevel=0.002); o.rotation_euler = (0, math.radians(-14), 0)
        else:
            o = cube((0.04 * s, 0.006 * s, 0.006 * s), mc, M_MOUTH, self.neck, bevel=0.002)
        P.append(o)
        return P

    def hair_cap(self, col, s, front=0.24, back=0.1, temple=0.17):
        """short hair: head-shaped shell, cut below a hairline that sits high at the forehead and low at the nape"""
        import bmesh as _bm
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.131 * s, segments=32, ring_count=20, location=(0, 0, 0))
        o = bpy.context.object
        bm = _bm.new(); bm.from_mesh(o.data)
        kill = []
        for v in bm.verts:
            x, y, z = v.co.x / s, v.co.y / s, v.co.z / s
            # hairline height above the head centre: high at the forehead, ear level at the sides, low at the nape
            fy = y / 0.131
            h = 0.035 + 0.06 * max(fy, 0.0) ** 1.6 - 0.075 * max(-fy, 0.0) ** 1.2
            if z < h * s:
                kill.append(v)
        _bm.ops.delete(bm, geom=kill, context="VERTS"); bm.to_mesh(o.data); bm.free()
        for p in o.data.polygons:
            p.use_smooth = True
        o.data.materials.append(mat("hair_" + str(col), col, 0.85))
        o.parent = self.neck; o.location = (0, -0.004 * s, 0.145 * s); o.scale = (0.95, 1.03, 1.16)
        return o

    def set_face(self, ex):
        for k, parts in self.faces.items():
            for p in parts:
                p.hide_render = k != ex

    def __init__(self, name, height, jersey, skin, shoe, kevin=False, number=None, team=None, faces=("neutral",),
                 shoe_color=None, headband=True, hair=None, beard=None, trim=None, pants=None, sleeves=None, belly=None):
        s = height / 1.8
        self.s = s; self.kevin = kevin
        self.root = empty(name)
        self.hips = empty(name + "_hips", (0, 0, 0.92 * s), self.root)
        self.torso = empty(name + "_torso", (0, 0, 0), self.hips)
        belly = belly or (1.25 if kevin else 1.0)
        t = sphere(0.21 * s, (0, 0, 0.32 * s), jersey, self.torso)
        t.scale = (1.0 * belly, 0.62 * belly, 1.55)
        shorts = cyl(0.2 * s * (1.12 if kevin else 1), 0.26 * s, (0, 0, 0.0), jersey, self.hips)
        self.neck = empty(name + "_neck", (0, 0, 0.66 * s), self.torso)
        self.head = sphere(0.125 * s, (0, 0, 0.14 * s), skin, self.neck)
        self.head.scale = (0.92, 1.0, 1.08)
        if kevin:
            h = sphere(0.128 * s, (0, -0.015 * s, 0.17 * s), M_HAIR, self.neck); h.scale = (0.95, 1.02, 0.8)
            for sx in (-1, 1):
                bpy.ops.mesh.primitive_torus_add(major_radius=0.036 * s, minor_radius=0.0045 * s, location=(sx * 0.045 * s, 0.124 * s, 0.158 * s), rotation=(math.pi / 2, 0, 0))
                g = bpy.context.object; g.data.materials.append(M_GLASSES); g.parent = self.neck
            cube((0.02 * s, 0.006 * s, 0.006 * s), (0, 0.126 * s, 0.162 * s), M_GLASSES, self.neck)
        else:
            if headband:
                band = cyl(0.128 * s, 0.03 * s, (0, 0, 0.215 * s), mat("hb", (0.97, 0.97, 0.97), 0.6), self.neck)
            if hair:
                self.hair_cap(hair, s)
            if beard:
                bm_ = mat("beard_" + str(beard), beard, 0.85)
                ms = cube((0.046 * s, 0.008 * s, 0.006 * s), (0, 0.123 * s, 0.117 * s), bm_, self.neck, bevel=0.0025)
                ch = sphere(0.021 * s, (0, 0.104 * s, 0.062 * s), bm_, self.neck, seg=14); ch.scale = (1.15, 0.55, 1.0)
        self.limbs = {}
        for side, sx in (("L", -1), ("R", 1)):
            sh = empty(f"{name}_arm{side}", (sx * 0.27 * s * (1.12 if kevin else 1), 0, 0.55 * s), self.torso)
            cyl(0.055 * s * (1.25 if sleeves else 1), 0.34 * s, (0, 0, -0.17 * s), sleeves or skin, sh)
            el = empty(f"{name}_el{side}", (0, 0, -0.33 * s), sh)
            sphere(0.052 * s, (0, 0, 0), skin, el, seg=12)
            cyl(0.048 * s, 0.32 * s, (0, 0, -0.16 * s), skin, el)
            hand = empty(f"{name}_hand{side}", (0, 0, -0.34 * s), el)
            sphere(0.055 * s, (0, 0, 0), skin, hand, seg=10)
            sleeve = sphere(0.075 * s, (0, 0, -0.03 * s), jersey, sh, seg=10)
            hp = empty(f"{name}_leg{side}", (sx * 0.1 * s, 0, -0.05 * s), self.hips)
            cyl(0.075 * s * (1.12 if pants else 1), 0.44 * s, (0, 0, -0.22 * s), pants or skin, hp)
            kn = empty(f"{name}_kn{side}", (0, 0, -0.44 * s), hp)
            sphere(0.068 * s * (1.12 if pants else 1), (0, 0, 0), pants or skin, kn, seg=12)
            cyl(0.06 * s * (1.15 if pants else 1), 0.42 * s, (0, 0, -0.21 * s), pants or skin, kn)
            self.limbs[side] = dict(sh=sh, el=el, hand=hand, hp=hp, kn=kn)
        self.base_h = 0.92 * s
        # sneakers + socks on each shin
        bpy.context.view_layer.update()
        for side in ("L", "R"):
            kn = self.limbs[side]["kn"]
            parts = SNK.make_sneaker(color=shoe_color or (0.95, 0.95, 0.95), scale=0.8 * s)
            SNK.place(parts, kn.matrix_world @ Matrix.Translation((0, 0.03 * s, -0.43 * s)))
            for p in parts:
                p.parent = kn; p.matrix_parent_inverse = kn.matrix_world.inverted()
            if not kevin and not pants:
                cyl(0.064 * s, 0.14 * s, (0, 0, -0.23 * s), M_SOCK, kn)
        # jersey lettering
        if number is not None:
            text3d(str(number), 0.15 * s, (trim or M_NBA_TRIM), self.torso, (0, 0.142 * s, 0.33 * s), (math.pi / 2, 0, math.pi))
            if team:
                text3d(team, 0.05 * s, (trim or M_NBA_TRIM), self.torso, (0, 0.136 * s, 0.45 * s), (math.pi / 2 - 0.15, 0, math.pi))
        self.faces = {ex: self.build_face(ex, skin) for ex in faces}
        self.set_face(faces[0])

    def pose(self, x, y, face=0.0, z=0.0, legL=0, legR=0, knL=0, knR=0, armL=(0, 0), armR=(0, 0), elL=0, elR=0,
             lean=0, head=0, crouch=0.0, twL=0, twR=0):
        """angles in degrees. arm=(forward, sideways-out). face in degrees, 0 = +Y
        ARMS UP: raise them SIDEWAYS (out 120-160, forward ~0). forward > ~100 tucks the arm behind the big dome head."""
        r = math.radians
        self.root.location = (x, y, 0)
        self.root.rotation_euler = (0, 0, r(-face))
        self.hips.location = (0, 0, self.base_h - crouch * self.s + z)
        self.torso.rotation_euler = (r(-lean), 0, 0)
        self.neck.rotation_euler = (r(-head), 0, 0)
        L, R = self.limbs["L"], self.limbs["R"]
        L["hp"].rotation_euler = (r(-legL), 0, 0); R["hp"].rotation_euler = (r(-legR), 0, 0)
        L["kn"].rotation_euler = (r(-knL), 0, 0); R["kn"].rotation_euler = (r(-knR), 0, 0)
        L["sh"].rotation_euler = (r(armL[0]), r(armL[1]), r(-twL))   # tw: swing the raised arm around the body (deg)
        R["sh"].rotation_euler = (r(armR[0]), r(-armR[1]), r(twR))
        L["el"].rotation_euler = (r(elL), 0, 0); R["el"].rotation_euler = (r(elR), 0, 0)
        # ground snap is deferred: settle() does ONE depsgraph update for everybody posed this frame
        self._z = z
        _PENDING[id(self)] = self

    def hand_world(self, side="R"):
        settle()
        return self.limbs[side]["hand"].matrix_world.translation.copy()


_PENDING = {}


def settle():
    """keep shoes on the floor for everyone posed since the last call: planted -> lowest sole exactly on the floor,
    jumping -> never below it. Two depsgraph updates total instead of one per character."""
    from mathutils import Vector as _V
    bpy.context.view_layer.update()
    if not _PENDING:
        return
    moved = False
    for p in list(_PENDING.values()):
        fo = getattr(p, "foot_off", (0.03, -0.43))
        lo = min((p.limbs[k]["kn"].matrix_world @ _V((0, fo[0] * p.s, fo[1] * p.s))).z - p.root.location.z for k in ("L", "R"))
        corr = -lo if p._z <= 0.001 else max(0.0, -lo)
        if abs(corr) > 1e-4:
            p.hips.location.z += corr; moved = True
    _PENDING.clear()
    if moved:
        bpy.context.view_layer.update()


ball = sphere(0.12, (0, 0, 0.12), M_BALL, seg=24)
for ang in (0, 90):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.121, minor_radius=0.004, location=(0, 0, 0))
    seam = add(bpy.context.object, M_POLE, ball); seam.rotation_euler = (0, math.radians(ang), 0); seam.location = (0, 0, 0)
# camera
cam_t = empty("camtarget")
bpy.ops.object.camera_add(location=(0, -3, 1.5))
CAM = bpy.context.object; S.camera = CAM
CAM.data.lens = 28
tr = CAM.constraints.new("TRACK_TO"); tr.target = cam_t; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"


def look(pos, target, lens=28):
    CAM.location = pos; cam_t.location = target; CAM.data.lens = lens


# ---------------------------------------------------------------- helpers
def lerp(a, b, u):
    return a + (b - a) * u


def clamp(u):
    return max(0.0, min(1.0, u))


def ease(u):
    u = clamp(u); return u * u * (3 - 2 * u)


def vlerp(a, b, u):
    return tuple(lerp(a[i], b[i], u) for i in range(len(a)))


DEF_SPOTS = [(-2.6, 9.2), (-1.3, 10.4), (0, 8.6), (1.3, 10.4), (2.6, 9.2)]


def defenders_stance(t, arms_out=True, spots=DEF_SPOTS, face_to=None, skip=()):
    for i, d in enumerate(D):
        if i in skip:
            continue
        x, y = spots[i]
        fx, fy = face_to if face_to else (x * 0.5, 0)
        face = math.degrees(math.atan2(fx - x, fy - y))
        b = math.sin(t * 5 + i) * 0.03
        if arms_out:
            d.pose(x, y, face, crouch=0.12 + b, knL=25, knR=25, legL=-12, legR=-12, armL=(15, 70 + 8 * math.sin(t * 4 + i)),
                   armR=(15, 70 + 8 * math.sin(t * 4.3 + i)), elL=30, elR=30, lean=12)
        else:
            d.pose(x, y, face, armL=(0, 6), armR=(0, 6), lean=0)


def run_cycle(t, speed=8.0, amp=35):
    s = math.sin(t * speed)
    return dict(legL=amp * s, legR=-amp * s, knL=max(0, -s) * 50 + 10, knR=max(0, s) * 50 + 10)


def dribble_ball(hand, t, freq=3.0, ground=0.12):
    ph = (t * freq) % 1.0
    h = hand.z
    z = ground + (h - ground) * abs(math.cos(ph * math.pi))
    return (hand.x, hand.y + 0.05, z)


def place_ball(p, visible=True):
    ball.location = p; ball.hide_render = not visible



# ---------------------------------------------------------------- render runner (shots are on the voice timeline)
def run(SHOTS, DUR, on_chunk=None, ep_dir=None):
    """SHOTS: [(name, start, end, fn, still)] in seconds of the final voiceover.
    python3 scene.py chunk <shot> <f0> <f1> <scale>  |  still <shot> <t> <scale>  |  plan"""
    from edl import EDL
    E = EDL(ep_dir or os.path.dirname(os.path.abspath(sys.argv[0])), DUR)
    FN = {n: (a, b, fn, st) for n, a, b, fn, st in SHOTS}
    cur = {"shot": None}

    def nframes(n):
        a, b, fn, st = FN[n]
        b = DUR if n == SHOTS[-1][0] else b
        return int(round((E.old_to_new(b) - E.old_to_new(a)) * FPS))

    def at_frame(n, f):
        """old-timeline time for frame f of shot n (frames live on the edited timeline)"""
        return E.new_to_old(E.old_to_new(FN[n][0]) + f / FPS)

    def on_frame(scene, depsgraph=None):
        n = cur["shot"]
        if n is None:
            return
        f = scene.frame_current + scene.frame_subframe
        FN[n][2](at_frame(n, f))
        settle()
    bpy.app.handlers.frame_change_pre.append(on_frame)
    build_crowd()
    if S.render.engine == "BLENDER_WORKBENCH":
        import toon; toon.workbench_colors()
    if os.environ.get("TOON") or CFG.get("style") == "toon":
        import toon; toon.toonify()
    elif CFG.get("style") == "soft":
        import toon; toon.softify()
    elif CFG.get("style") == "diorama":
        import toon; toon.diorama()
    args = sys.argv[1:]
    mode = args[0]
    if mode == "plan":
        out = []
        for n, a, b, fn, st in SHOTS:
            if st:
                out.append([n, -1, -1]); continue
            nf = nframes(n)
            for f0 in range(0, nf, 40):
                out.append([n, f0, min(nf, f0 + 40)])
        print(json.dumps(out)); return
    scale = float(args[-1])
    if mode == "times":  # python3 scene.py times 1.5,5,7.5 <scale>  -> OUT/times/tNNN.jpg, one scene build
        S.render.resolution_x = int(1080 * scale); S.render.resolution_y = int(1920 * scale)
        S.render.use_motion_blur = False
        os.makedirs(f"{OUT}/times", exist_ok=True)
        for tt in [float(v) for v in args[1].split(",")]:
            for n, a, b, fn, st in SHOTS:
                if a <= tt < (b if n != SHOTS[-1][0] else 1e9):
                    fn(tt); settle()
                    S.render.filepath = f"{OUT}/times/t{tt:06.2f}.jpg"; S.render.image_settings.file_format = "JPEG"
                    bpy.ops.render.render(write_still=True); break
        return
    S.render.resolution_x = int(1080 * scale); S.render.resolution_y = int(1920 * scale)
    S.render.resolution_percentage = 100
    ext = "jpg" if os.environ.get("JPEG") else "png"
    t0 = time.time()
    if mode == "multi":   # one scene build, many ranges: multi s03:0:40,s03:40:80,s04:0:40 <scale>
        S.render.use_motion_blur = os.environ.get("BLUR") is not None; S.render.motion_blur_shutter = 0.5
        print("BUILD", round(_time.time() - _T0, 1), "objects", len(bpy.data.objects), "materials", len(bpy.data.materials), flush=True)
        for seg in args[1].split(","):
            name, f0, f1 = seg.split(":")
            d = f"{OUT}/{name}"; os.makedirs(d, exist_ok=True)
            if on_chunk and cur["shot"] != name:
                on_chunk(name)
            cur["shot"] = name
            _render_range(S, d, ext, int(f0), int(f1))
        print("SECONDS", round(time.time() - t0, 1), flush=True)
        return
    name = args[1]
    d = f"{OUT}/{name}"; os.makedirs(d, exist_ok=True)
    if on_chunk:
        on_chunk(name)
    if mode == "still":
        a, b, fn, st = FN[name]
        t = float(args[2]) if len(args) > 3 else a + 0.4
        S.render.use_motion_blur = False
        fn(t); settle()
        S.render.filepath = f"{d}/still.{ext}" if len(args) <= 3 else f"{d}/t{t:06.2f}.{ext}"
        bpy.ops.render.render(write_still=True)
    elif mode == "chunk":
        cur["shot"] = name
        S.render.use_motion_blur = os.environ.get("BLUR") is not None; S.render.motion_blur_shutter = 0.5
        print("BUILD", round(_time.time() - _T0, 1), "objects", len(bpy.data.objects), "materials", len(bpy.data.materials), flush=True)
        _render_range(S, d, ext, int(args[2]), int(args[3]))
    print("SECONDS", round(time.time() - t0, 1), flush=True)


def _apply_quality(S):
    """env knobs for cheaper renders: SHADOWQ=low (1 ray/step, half-res maps) or off (no area-light shadows)"""
    q = os.environ.get("SHADOWQ")
    if q in ("low", "off"):
        for k, v in (("shadow_ray_count", 1), ("shadow_step_count", 1), ("shadow_resolution_scale", 0.5)):
            if hasattr(S.eevee, k):
                setattr(S.eevee, k, v)
    if q == "off":
        for o in bpy.data.objects:
            if o.type == "LIGHT" and o.data.type == "AREA":
                o.data.use_shadow = False


def _blank(fp):
    """True when the bottom third of the frame is a smooth gradient: no ground, no props, only sky"""
    if os.environ.get("NOBLANKCHECK"):
        return False
    import numpy as _np
    im = bpy.data.images.load(fp, check_existing=False)
    try:
        w, h = im.size
        px = _np.empty(w * h * 4, dtype=_np.float32); im.pixels.foreach_get(px)
        a = _np.clip(px.reshape(h, w, 4)[: h // 3, ::4, :3], 0, 1) ** (1 / 2.2)   # rows start at the bottom; back to display values
        lum = a @ _np.array([0.3, 0.59, 0.11], dtype=_np.float32)
        rough = _np.abs(_np.diff(lum, axis=1)).mean() + _np.abs(_np.diff(lum, axis=0)).mean()
        return rough < 0.0002
    finally:
        bpy.data.images.remove(im)


def _render_range(S, d, ext, f0, f1):
    if not globals().get("_QSET"):
        globals()["_QSET"] = 1; _apply_quality(S)
    for f in range(f0, f1, int(os.environ.get("STRIDE", "1"))):   # STRIDE>1: cheap motion preview
        tf = _time.time()
        S.frame_set(f); bpy.context.view_layer.update(); ts = _time.time() - tf
        S.render.filepath = f"{d}/{f:04d}.{ext}"
        bpy.ops.render.render(write_still=True)
        tries = 0
        while S.render.engine.startswith("BLENDER_EEVEE") and tries < 20 and _blank(S.render.filepath):
            tries += 1                       # GPU EEVEE returns sky only while shaders are still compiling: wait, render again
            print("BLANK", f, "retry", tries, flush=True)
            _time.sleep(min(3.0, 0.5 * tries))
            bpy.ops.render.render(write_still=True)
        print("FRAME", f, round(_time.time() - tf, 2), "set", round(ts, 2), flush=True)
        if not globals().get("_GLSAID"):
            globals()["_GLSAID"] = 1
            try:
                import gpu; print("GL", gpu.platform.vendor_get(), "|", gpu.platform.renderer_get(), flush=True)
            except Exception as e:
                print("GL unknown", e, flush=True)


# ---------------------------------------------------------------- shot-library helpers
POSE0 = dict(x=0.0, y=0.0, face=0.0, z=0.0, legL=0, legR=0, knL=0, knR=0, armL=(0, 6), armR=(0, 6), elL=10, elR=10,
             lean=0, head=0, crouch=0.0)


def P(**kw):
    d = dict(POSE0); d.update(kw); return d


def _mix(a, b, u):
    if isinstance(a, tuple):
        return tuple(lerp(a[i], b[i], u) for i in range(len(a)))
    return lerp(a, b, u)


def K(t, keys, smooth=True):
    """keys: [(time, value)] value = number, tuple or pose dict. Eased between neighbours."""
    if t <= keys[0][0]:
        return keys[0][1]
    for i in range(1, len(keys)):
        t0, v0 = keys[i - 1]; t1, v1 = keys[i]
        if t <= t1:
            u = (t - t0) / (t1 - t0) if t1 > t0 else 1.0
            u = ease(u) if smooth else clamp(u)
            if isinstance(v0, dict):
                return {k: _mix(v0[k], v1[k], u) for k in v0}
            return _mix(v0, v1, u)
    return keys[-1][1]


def facing(x, y, tx, ty):
    return math.degrees(math.atan2(tx - x, ty - y))


def ball_arc(p0, p1, u, apex):
    u = clamp(u)
    p = Vector(p0).lerp(Vector(p1), u)
    p.z += 4 * apex * u * (1 - u)
    return p
