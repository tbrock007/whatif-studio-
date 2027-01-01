"""Street set for commute / city episodes. Import AFTER world with WORLD_CFG set="street".
Kevin drives toward +y. Northbound lanes (x>0): FAST=2.3 (left), MID=5.9, SLOW=9.5 (right). Southbound mirrored at x<0.
Zones along y:  city with an intersection at y=0 (stop line y=STOP)  ->  suburbs/highway from y=120 on
(merge taper ending at y=MERGE_END, the lone cone at y=CONE_Y)  ->  office park at y=OFFICE_Y.
Everything static is batched into a few merged meshes so the scene stays cheap per frame."""
from world import *
import world as WD
from brand import smat
import bmesh
from mathutils import Matrix, Euler

LANE = 3.6
FAST, MID, SLOW = 2.3, 5.9, 9.5
STOP = -8.0
MERGE_END = 300.0
CONE_Y = 400.0
OFFICE_Y = 760.0
ROAD_Y0, ROAD_Y1 = -90.0, 780.0
ST = "slab"


def glow(name, col, strength=3.0, alpha=1.0):
    """emissive material; alpha < 1 makes it see-through (beams, ghosts)"""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; out = nt.nodes["Material Output"]; p = nt.nodes["Principled BSDF"]; nt.nodes.remove(p)
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1); em.inputs["Strength"].default_value = strength
    if alpha < 1:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mix = nt.nodes.new("ShaderNodeMixShader")
        mix.inputs[0].default_value = alpha
        nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs[0])
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            m.blend_method = "BLEND"
    else:
        nt.links.new(em.outputs[0], out.inputs[0])
    return m


def set_glow(m, strength):
    m.node_tree.nodes["Emission"].inputs["Strength"].default_value = strength


class Batch:
    """many static boxes / cylinders / cones -> one mesh object"""
    def __init__(self, name):
        self.name = name; self.bm = bmesh.new(); self.mats = []; self.slot = {}

    def _paint(self, verts, m):
        if m.name not in self.slot:
            self.slot[m.name] = len(self.mats); self.mats.append(m)
        i = self.slot[m.name]
        for f in {f for v in verts for f in v.link_faces}:
            f.material_index = i

    def box(self, size, loc, m, rz=0.0, rx=0.0, ry=0.0):
        M = Matrix.LocRotScale(Vector(loc), Euler((rx, ry, rz)), Vector(size))
        self._paint(bmesh.ops.create_cube(self.bm, size=1.0, matrix=M)["verts"], m)

    def cyl(self, r, h, loc, m, seg=8, r2=None, rot=(0, 0, 0)):
        M = Matrix.LocRotScale(Vector(loc), Euler(rot), Vector((1, 1, 1)))
        v = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h, matrix=M)["verts"]
        self._paint(v, m)

    def ico(self, r, loc, m, sz=(1, 1, 1)):
        M = Matrix.LocRotScale(Vector(loc), Euler((0, 0, random.uniform(0, 6))), Vector(sz) * r)
        self._paint(bmesh.ops.create_icosphere(self.bm, subdivisions=1, radius=1.0, matrix=M)["verts"], m)

    def done(self):
        me = bpy.data.meshes.new(self.name); self.bm.to_mesh(me); self.bm.free()
        for p in me.polygons:
            p.use_smooth = False
        o = bpy.data.objects.new(self.name, me); S.collection.objects.link(o)
        for m in self.mats:
            o.data.materials.append(m)
        return o


def sign_text(t, size, col, loc, rz=0.0, rx=math.pi / 2):
    return text3d(t, size, smat("txt" + str(col), col, ST), None, loc, (rx, 0, rz))


def build_street(seed=4):
    random.seed(seed)
    A = smat("asphalt", (0.09, 0.09, 0.1), ST); A2 = smat("asphalt2", (0.12, 0.12, 0.13), ST)
    WH = smat("line_w", (0.92, 0.92, 0.9), ST); YE = smat("line_y", (0.95, 0.75, 0.1), ST)
    SW = smat("sidewalk", (0.62, 0.6, 0.57), ST); CURB = smat("curb", (0.75, 0.74, 0.72), ST)
    GR = smat("grass", (0.2, 0.45, 0.14), ST); GR2 = smat("grass2", (0.26, 0.52, 0.17), ST)
    TRUNK = smat("trunk", (0.35, 0.22, 0.12), ST); LEAF = smat("leaf", (0.12, 0.42, 0.16), ST); LEAF2 = smat("leaf2", (0.2, 0.5, 0.12), ST)
    POLE = smat("pole", (0.35, 0.37, 0.4), ST); DARK = smat("dark", (0.05, 0.05, 0.06), ST)
    WIN = smat("window", (0.45, 0.62, 0.78), ST, gloss=True)
    BLD = [smat(f"bld{i}", c, ST) for i, c in enumerate([(0.78, 0.5, 0.36), (0.85, 0.8, 0.68), (0.55, 0.6, 0.66), (0.75, 0.68, 0.5),
                                                         (0.6, 0.36, 0.3), (0.88, 0.86, 0.82), (0.4, 0.45, 0.52)])]
    L = (ROAD_Y1 - ROAD_Y0); yc = (ROAD_Y0 + ROAD_Y1) / 2
    g = Batch("ground")
    g.box((400, L + 200, 0.2), (0, yc, -0.12), GR)
    g.box((2 * (2 * LANE * 1.5 + 1.0) + 0.4, L, 0.02), (0, yc, 0.0), A)
    g.box((260, 14, 0.021), (0, 0, 0.0), A2)                          # cross street
    for s in (-1, 1):
        g.box((3.0, L, 0.18), (s * 12.8, yc, 0.09), SW)
        g.box((0.25, L, 0.2), (s * 11.4, yc, 0.1), CURB)
    g.box((0.12, L, 0.005), (-0.12, yc, 0.012), YE); g.box((0.12, L, 0.005), (0.12, yc, 0.012), YE)
    for s in (-1, 1):                                                   # dashed lane lines
        for xl in (4.1, 7.7):
            y = ROAD_Y0
            while y < ROAD_Y1:
                if not (-8 < y < 8):
                    g.box((0.13, 3.0, 0.005), (s * xl, y, 0.012), WH)
                y += 9
        g.box((0.15, L, 0.005), (s * 11.2, yc, 0.012), WH)
    g.box((11.0, 0.45, 0.005), (5.7, STOP, 0.013), WH)                  # stop line
    for i in range(8):                                                   # crosswalks
        for yy in (-7.0 + 0, 7.0):
            g.box((0.6, 3.0, 0.005), (-10 + i * 2.8, yy - 1.0 if yy < 0 else yy + 1.0, 0.013), WH)
    # merge taper: the slow lane (x=SLOW) ends at MERGE_END - chevrons + diagonal edge line
    for k in range(12):
        y = MERGE_END - 60 + k * 5
        g.box((1.6, 0.25, 0.005), (SLOW + 0.4, y, 0.013), WH, rz=0.7)
    g.box((0.15, 62, 0.005), (SLOW - 0.2, MERGE_END - 30, 0.013), WH, rz=math.atan2(3.6, 60))
    g.box((LANE, 120, 0.03), (SLOW, MERGE_END + 60, 0.02), GR2)         # lane gone after the taper
    g.done()

    # city blocks y in (-90, 120): buildings both sides
    b = Batch("buildings")
    for s in (-1, 1):
        y = ROAD_Y0 + 6
        while y < 118:
            if -12 < y < 12:
                y = 12
            w = random.uniform(10, 20); h = random.choice([8, 11, 14, 18, 24, 30]); dpt = random.uniform(10, 16)
            m = random.choice(BLD); x = s * (15.5 + dpt / 2)
            b.box((dpt, w - 0.8, h), (x, y + w / 2, h / 2), m)
            fl = 3.2; nf = int(h / fl)
            for k in range(nf):                                          # window bands on the street face
                b.box((0.08, w - 2.4, 1.3), (x - s * (dpt / 2 + 0.02), y + w / 2, 1.9 + k * fl), WIN)
            b.box((dpt + 0.4, w - 0.4, 0.4), (x, y + w / 2, h + 0.2), CURB)   # roof lip
            y += w
    # suburbs / highway shoulder: trees, hills, a billboard, lamp posts
    for s in (-1, 1):
        for y in range(125, int(ROAD_Y1), 14):
            x = s * random.uniform(17, 45)
            hh = random.uniform(3.5, 6.5)
            b.cyl(0.25, hh * 0.45, (x, y + random.uniform(-4, 4), hh * 0.22), TRUNK, seg=6)
            b.ico(hh * 0.38, (x, y, hh * 0.62), random.choice([LEAF, LEAF2]), sz=(1, 1, 1.25))
        for y in range(140, int(ROAD_Y1), 70):
            b.ico(random.uniform(25, 45), (s * random.uniform(80, 130), y, -8), GR2, sz=(1.6, 1.0, 0.45))
    for s in (-1, 1):
        for y in range(-80, int(ROAD_Y1), 40):
            b.cyl(0.12, 8.0, (s * 11.9, y, 4.0), POLE, seg=6)
            b.box((2.2, 0.3, 0.2), (s * 10.9, y, 8.0), POLE)
            b.box((0.7, 0.45, 0.15), (s * 9.9, y, 7.92), CURB)
    b.done()

    # ---- traffic light over the northbound lanes, facing Kevin (-y)
    # one set of lamp materials per lane head so a single lane can go green
    WD.SIG = {}
    t = Batch("signal")
    t.cyl(0.25, 7.2, (12.6, STOP + 1.5, 3.6), POLE, seg=8)
    t.box((11.0, 0.25, 0.25), (7.2, STOP + 1.5, 6.9), POLE)
    for x in (FAST, MID, SLOW):
        lm = WD.SIG[x] = {"red": glow(f"lamp_red{x}", (1.0, 0.08, 0.05), 0.05), "yellow": glow(f"lamp_yel{x}", (1.0, 0.65, 0.05), 0.05),
                          "green": glow(f"lamp_grn{x}", (0.1, 1.0, 0.35), 0.05)}
        t.box((0.75, 0.55, 2.1), (x, STOP + 1.5, 5.9), smat("sighead", (0.12, 0.12, 0.08), ST))
        for k, key in enumerate(("red", "yellow", "green")):
            t.cyl(0.24, 0.12, (x, STOP + 1.2, 6.55 - k * 0.65), lm[key], seg=12, rot=(math.pi / 2, 0, 0))
            t.box((0.6, 0.35, 0.06), (x, STOP + 1.05, 6.85 - k * 0.65), smat("visor", (0.08, 0.08, 0.08), ST))
    t.done()
    signs = []
    # LANE ENDS sign (yellow diamond) before the taper, right shoulder
    s = Batch("signs")
    YS = smat("sign_y", (0.98, 0.78, 0.08), ST)
    for y in (MERGE_END - 120, MERGE_END - 70):
        s.cyl(0.07, 2.6, (12.2, y, 1.3), POLE, seg=6)
        s.box((1.6, 0.06, 1.6), (12.2, y - 0.05, 2.9), YS, rx=0, rz=0)
    # ROAD WORK AHEAD, orange
    OS = smat("sign_o", (0.98, 0.45, 0.05), ST)
    s.cyl(0.07, 2.6, (12.2, CONE_Y - 90, 1.3), POLE, seg=6); s.box((1.7, 0.06, 1.7), (12.2, CONE_Y - 90.05, 2.95), OS)
    # office park
    OB = smat("office", (0.75, 0.8, 0.86), ST)
    s.box((40, 26, 16), (36, OFFICE_Y + 10, 8), OB)
    for k in range(4):
        s.box((0.1, 24, 2.2), (15.95, OFFICE_Y + 10, 2.8 + k * 3.6), WIN)
    s.box((24, 50, 0.03), (24, OFFICE_Y - 10, 0.03), A2)
    for k in range(8):
        s.box((0.15, 5.0, 0.01), (14.5 + k * 2.8, OFFICE_Y - 22, 0.05), WH)
    s.done()
    for y in (MERGE_END - 120, MERGE_END - 70):
        sign_text("LANE", 0.32, (0.05, 0.05, 0.05), (12.2 - 0.0, y - 0.1, 3.05), rz=math.pi)
        sign_text("ENDS", 0.32, (0.05, 0.05, 0.05), (12.2, y - 0.1, 2.68), rz=math.pi)
    sign_text("ROAD WORK", 0.24, (0.05, 0.05, 0.05), (12.2, CONE_Y - 90.12, 3.1), rz=math.pi)
    sign_text("AHEAD", 0.3, (0.05, 0.05, 0.05), (12.2, CONE_Y - 90.12, 2.7), rz=math.pi)
    sign_text("OFFICE", 2.4, (0.1, 0.2, 0.45), (15.9, OFFICE_Y + 10, 13.2), rz=-math.pi / 2)

    # light: bright morning
    wn = bpy.context.scene.world.node_tree.nodes["Background"]
    wn.inputs[0].default_value = (0.5, 0.66, 0.92, 1); wn.inputs[1].default_value = 1.15
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 60))
    sun = bpy.context.object; sun.data.energy = 3.4; sun.data.angle = math.radians(3)
    sun.rotation_euler = (math.radians(40), 0, math.radians(-35))
    WD.ball.hide_render = True; WD.ball.hide_viewport = True
    set_signal("red")


def set_signal(state, lanes=(FAST, MID, SLOW)):
    for x in lanes:
        for k, m in WD.SIG[x].items():
            set_glow(m, 2.2 if state == k else 0.12)


# ---------------------------------------------------------------- cars
CAR_KINDS = {
    #          length width body_h  cabin(len, h, offset)  wheel_r  ride
    "sedan":  (4.6, 1.9, 0.62, (2.4, 0.62, -0.15), 0.36, 0.28),
    "truck":  (5.6, 2.15, 0.95, (2.2, 0.75, -0.55), 0.55, 0.55),
    "hybrid": (4.5, 1.85, 0.6, (2.9, 0.66, 0.05), 0.33, 0.26),
    "suv":    (4.8, 2.0, 0.8, (3.0, 0.7, -0.35), 0.42, 0.36),
}


class Car:
    """root empty (car faces +y). Open side windows so the driver reads. .drive(x, y, face, dist) spins the wheels."""
    def __init__(self, name, kind="sedan", color=(0.2, 0.5, 0.55), driver_seat=True, roof=True, tint=False):
        Ln, W, BH, (CL, CH, CO), WR, RIDE = CAR_KINDS[kind]
        self.kind = kind; self.L = Ln; self.W = W; self.WR = WR
        self.root = empty(name); r = self.root
        body = smat(name + "_paint", color, ST, gloss=True)
        trim = smat("cartrim", (0.06, 0.06, 0.07), ST); glass = smat("carglass", (0.35, 0.5, 0.6), ST, gloss=True)
        chrome = smat("chrome", (0.75, 0.76, 0.78), ST, gloss=True)
        z0 = RIDE
        cube((W, Ln, BH), (0, 0, z0 + BH / 2), body, r)
        cube((W * 1.01, Ln * 0.18, 0.18), (0, -Ln * 0.43, z0 + 0.12), trim, r)       # bumpers
        cube((W * 1.01, Ln * 0.18, 0.18), (0, Ln * 0.43, z0 + 0.12), trim, r)
        if kind == "truck":                                                          # open bed + rails
            cube((W * 0.92, Ln * 0.38, 0.06), (0, -Ln * 0.27, z0 + BH + 0.02), trim, r)
        zc = z0 + BH
        # cabin: roof slab + four pillars, no side glass (driver visible); windshield + rear glass panels
        if roof:
            cube((W * 0.9, CL, 0.09), (0, CO, zc + CH), body, r)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    cube((0.09, 0.09, CH), (sx * W * 0.43, CO + sy * CL * 0.47, zc + CH / 2), body, r)
            rw = cube((W * 0.84, 0.05, CH * 0.95), (0, CO - CL / 2 - 0.05, zc + CH / 2), glass, r); rw.rotation_euler = (math.radians(-25), 0, 0)   # top leans in (+y) toward the cabin
            if tint:   # background traffic: dark side glass so the empty cabins don't read
                dk = smat("tint", (0.08, 0.1, 0.13), ST, gloss=True)
                for sx in (-1, 1):
                    cube((0.04, CL * 0.92, CH * 0.9), (sx * W * 0.44, CO, zc + CH * 0.5), dk, r)
        else:   # convertible: seats + headrests show instead of a roof
            rw = cube((W * 0.84, 0.05, 0.01), (0, CO - CL / 2, zc), trim, r)
            for sx in (-1, 1):
                cube((W * 0.32, 0.35, 0.5), (sx * W * 0.22, CO - 0.45, zc + 0.12), trim, r)
            cube((W * 0.84, 0.9, 0.35), (0, CO - CL / 2 + 0.2, zc + 0.05), trim, r)
        ws = cube((W * 0.84, 0.05, CH * (1.05 if roof else 0.75)), (0, CO + CL / 2 + 0.05, zc + CH * (0.5 if roof else 0.36)), glass, r)
        ws.rotation_euler = (math.radians(28), 0, 0)    # top leans back (-y) into the roof, like a real windshield
        self.wheels = []
        for sx in (-1, 1):
            for sy in (-1, 1):
                wl = cyl(WR, 0.32, (sx * W * 0.46, sy * Ln * 0.31, WR), trim, r, verts=12); wl.rotation_euler = (0, math.pi / 2, 0)
                hub = cyl(WR * 0.5, 0.34, (sx * W * 0.46, sy * Ln * 0.31, WR), chrome, r, verts=8); hub.rotation_euler = (0, math.pi / 2, 0)
                hub.parent = wl; hub.location = (0, 0, 0); hub.rotation_euler = (0, 0, 0)
                sp = cube((WR * 1.5, 0.08, 0.36), (0, 0, 0), chrome, wl)   # spoke so the roll reads
                wl.rotation_mode = "ZYX"
                self.wheels.append(wl)
        # lights
        self.m_head = glow(name + "_head", (1.0, 0.95, 0.8), 1.5)
        self.m_tail = glow(name + "_tail", (1.0, 0.05, 0.03), 1.2)
        self.m_blink = glow(name + "_blink", (1.0, 0.55, 0.02), 0.1)
        for sx in (-1, 1):
            cube((0.42, 0.06, 0.16), (sx * W * 0.33, Ln / 2 + 0.01, z0 + BH * 0.62), self.m_head, r)
            cube((0.4, 0.06, 0.14), (sx * W * 0.35, -Ln / 2 - 0.01, z0 + BH * 0.62), self.m_tail, r)
        cube((0.18, 0.08, 0.1), (-W * 0.47, Ln / 2 - 0.02, z0 + BH * 0.62), self.m_blink, r)   # left blinkers front + back
        cube((0.18, 0.08, 0.1), (-W * 0.47, -Ln / 2 + 0.02, z0 + BH * 0.62), self.m_blink, r)
        cube((0.05, 0.28, 0.1), (-W / 2 - 0.02, Ln * 0.3, z0 + BH * 0.75), self.m_blink, r)
        # high beams: two long see-through cones out the front, hidden (scale 0) until brights()
        self.m_beam = glow(name + "_beam", (1.0, 0.92, 0.45), 10.0, alpha=0.55)
        self.m_flare = glow(name + "_flare", (1.0, 0.97, 0.8), 25.0)
        self.beams = []
        for sx in (-1, 1):
            bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.1, radius2=1.1, depth=18, location=(0, 0, 0))
            c = bpy.context.object; c.data.materials.append(self.m_beam); c.parent = r
            c.location = (sx * W * 0.33, Ln / 2 + 9.0, z0 + BH * 0.62 + 1.2); c.rotation_euler = (math.radians(-82), 0, 0)
            c.scale = (0, 0, 0); self.beams.append(c)
            f = sphere(0.32, (sx * W * 0.33, Ln / 2 + 0.15, z0 + BH * 0.62), self.m_flare, r, seg=10)
            f.scale = (0, 0, 0); self.beams.append(f)
        self.seat = (-W * 0.22, CO - 0.05, z0 + 0.25)     # driver seat (left side, like the US)
        self.dist = 0.0

    def drive(self, x, y, face=0.0, dist=None):
        self.root.location = (x, y, 0); self.root.rotation_euler = (0, 0, -math.radians(face))
        d = y if dist is None else dist
        for wl in self.wheels:
            wl.rotation_euler = (-d / self.WR, math.pi / 2, 0)   # rolls forward with travel

    def brights(self, on):
        for c in self.beams:
            c.scale = (1, 1, 1) if on else (0, 0, 0)   # beams + flares
        set_glow(self.m_head, 6.0 if on else 1.5)

    def blink(self, t, on=True, hz=1.6):
        set_glow(self.m_blink, 7.0 if on and (t * hz) % 1 < 0.5 else 0.1)

    def world_seat(self):
        WD.settle()
        return self.root.matrix_world @ Vector(self.seat)


def seat_driver(person, car, t=0.0, face_ex=None, hands=(70, 10), lean=0.0, armL=None, armR=None, elL=40, elR=40, head=0):
    """sit person in car's driver seat, hands on the wheel unless arms given"""
    rz = car.root.rotation_euler.z
    p = Vector(car.root.location) + Matrix.Rotation(rz, 3, "Z") @ Vector(car.seat)
    face = -math.degrees(car.root.rotation_euler.z)
    if face_ex:
        person.set_face(face_ex)
    person.pose(p.x, p.y, face, z=p.z + 0.12 - person.base_h, legL=-85, legR=-85, knL=80, knR=80, lean=lean, head=head,
                armL=armL or (hands[0], hands[1]), armR=armR or (hands[0], hands[1]), elL=elL, elR=elR)


def wheel(car):
    """steering wheel in front of the driver seat"""
    sx, sy, sz = car.seat
    bpy.ops.mesh.primitive_torus_add(major_radius=0.19, minor_radius=0.03, location=(sx, sy + 0.55, sz + 0.75),
                                     major_segments=16, minor_segments=6)
    w = bpy.context.object; w.data.materials.append(smat("cartrim", (0.06, 0.06, 0.07), ST)); w.parent = car.root
    w.rotation_euler = (math.radians(65), 0, 0)
    return w


# ---------------------------------------------------------------- props
def traffic_cone(loc, s=1.0):
    o = empty("cone", loc)
    OR = smat("cone_o", (1.0, 0.36, 0.02), ST); WH = smat("line_w", (0.92, 0.92, 0.9), ST)
    cube((0.5 * s, 0.5 * s, 0.05 * s), (0, 0, 0.025 * s), OR, o)
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.2 * s, radius2=0.04 * s, depth=0.72 * s, location=(0, 0, 0.41 * s))
    c = bpy.context.object; c.data.materials.append(OR); c.parent = o
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.135 * s, depth=0.12 * s, location=(0, 0, 0.46 * s))
    b = bpy.context.object; b.data.materials.append(WH); b.parent = o
    o.location = loc
    return o


def honk_rings(name, n=3):
    m = glow(name + "_ring", (1.0, 0.95, 0.4), 4.0, alpha=0.8)
    rs = []
    for i in range(n):
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.05, major_segments=24, minor_segments=6)
        r = bpy.context.object; r.data.materials.append(m); r.scale = (0, 0, 0); rs.append(r)
    return rs


def honk(rings, t, t0, origin, direction=(0, 1, 0), dur=0.7):
    """rings shoot out of origin along direction for dur seconds after t0"""
    d = Vector(direction).normalized()
    rot = d.to_track_quat("Z", "Y").to_euler()
    for i, r in enumerate(rings):
        u = (t - t0 - i * 0.12) / dur
        if 0 <= u <= 1:
            s = 0.25 + 1.3 * u
            r.location = Vector(origin) + d * (0.4 + 4 * u); r.rotation_euler = rot; r.scale = (s, s, s * (1 - u) + 0.05)
        else:
            r.scale = (0, 0, 0)


def ghost(name="soul"):
    """classic cartoon ghost (Kevin's soul): see-through body, two black eyes"""
    o = empty(name)
    m = glow(name + "_m", (0.85, 0.95, 1.0), 1.4, alpha=0.6)
    rings = [(0.0, 0.42, 0.42), (0.35, 0.45, 0.45), (0.75, 0.4, 0.4), (1.05, 0.28, 0.28), (1.2, 0.05, 0.05)]
    from brand import loft
    b = loft(name + "_body", [(z, rx, ry, (0, 0)) for z, rx, ry in rings], 16, m, o, smooth=True, cap=True)
    for k in range(5):   # wavy hem
        a = k / 5 * 2 * math.pi
        sphere(0.13, (0.36 * math.cos(a), 0.36 * math.sin(a), -0.02), m, o, seg=8)
    E = smat("ghost_eye", (0.02, 0.02, 0.03), ST)
    for sx in (-1, 1):
        e = sphere(0.07, (sx * 0.14, 0.38, 0.8), E, o, seg=10); e.scale = (1, 0.5, 1.5)
    o.scale = (0, 0, 0)
    return o
