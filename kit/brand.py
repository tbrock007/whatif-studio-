"""Brand character styles. Same skeleton + pose() as world.Person, new bodies:
   slab   - faceted low-poly humans (sculpted V-taper torso, tapered limbs, flat shading)
   bobble - sports-bobblehead caricatures (giant glossy head, small athletic body)
   ink    - 3D cartoon with toon shading + black ink outlines
Athlete(name, height, style, kit=dict(...), look=dict(...))"""
from world import *
import world as WD
import bmesh

TAU = 2 * math.pi
_mcache = {}


def smat(name, col, style, rough=0.6, gloss=False):
    """material in the brand's shading language"""
    key = (name, tuple(col), style, gloss)
    if key in _mcache:
        return _mcache[key]
    m = bpy.data.materials.new(f"{style}_{name}"); m.use_nodes = True
    nt = m.node_tree; out = nt.nodes["Material Output"]; p = nt.nodes["Principled BSDF"]
    if style == "ink":
        nt.nodes.remove(p)
        toon = nt.nodes.new("ShaderNodeBsdfToon"); toon.inputs["Color"].default_value = (*col, 1)
        toon.inputs["Size"].default_value = 0.62; toon.inputs["Smooth"].default_value = 0.02
        em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1); em.inputs["Strength"].default_value = 0.6
        add_ = nt.nodes.new("ShaderNodeAddShader")
        nt.links.new(toon.outputs[0], add_.inputs[0]); nt.links.new(em.outputs[0], add_.inputs[1])
        nt.links.new(add_.outputs[0], out.inputs[0])
    else:
        p.inputs["Base Color"].default_value = (*col, 1)
        p.inputs["Roughness"].default_value = 0.22 if gloss else (0.75 if style == "slab" else rough)
        if gloss:
            p.inputs["Coat Weight"].default_value = 0.6
    _mcache[key] = m
    return m


INK = None


def ink_outline(o, width):
    """inverted-hull outline that works in Cycles and EEVEE"""
    global INK
    if INK is None:
        INK = bpy.data.materials.new("ink_line"); INK.use_nodes = True
        nt = INK.node_tree; out = nt.nodes["Material Output"]; nt.nodes.remove(nt.nodes["Principled BSDF"])
        geo = nt.nodes.new("ShaderNodeNewGeometry"); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        bl = nt.nodes.new("ShaderNodeEmission"); bl.inputs["Color"].default_value = (0.02, 0.02, 0.03, 1)
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(geo.outputs["Backfacing"], mix.inputs[0]); nt.links.new(bl.outputs[0], mix.inputs[1]); nt.links.new(tr.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs[0])

    if o.type != "MESH":
        return
    o.data.materials.append(INK)
    sol = o.modifiers.new("ink", "SOLIDIFY"); sol.thickness = width; sol.offset = 1.0
    sol.use_flip_normals = True; sol.material_offset = len(o.data.materials) - 1


def mesh_obj(name, bm, m, parent, smooth):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o)
    o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth = smooth
    if parent:
        o.parent = parent
    return o


def loft(name, rings, sides, m, parent, smooth, cap=True):
    """rings: [(z, rx, ry, (cx, cy))...] top to bottom or bottom to top; ellipses joined into a tube"""
    bm = bmesh.new(); prev = None; first = None
    for r in rings:
        z, rx, ry = r[:3]; cx, cy = r[3] if len(r) > 3 else (0, 0)
        ring = [bm.verts.new((cx + rx * math.cos(TAU * i / sides + math.pi / sides), cy + ry * math.sin(TAU * i / sides + math.pi / sides), z)) for i in range(sides)]
        if prev:
            for i in range(sides):
                bm.faces.new((prev[i], prev[(i + 1) % sides], ring[(i + 1) % sides], ring[i]))
        else:
            first = ring
        prev = ring
    if cap:
        bm.faces.new(list(reversed(first))); bm.faces.new(prev)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_obj(name, bm, m, parent, smooth)


def ico(name, r, loc, m, parent, subdiv, scale=(1, 1, 1), smooth=False):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=r)
    o = mesh_obj(name, bm, m, parent, smooth); o.location = loc; o.scale = scale
    return o


def cut_mesh(o, keep):
    """delete vertices of o (local coords) where keep(x,y,z) is False"""
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep(*v.co)], context="VERTS")
    bm.to_mesh(o.data); bm.free()


class Athlete(Person):
    """kit: jersey, trim, shorts, number, team, pants, shoes, socks, sleeves(bool)
       look: skin, hair (color), hair_style (short|buzz|ponytail|bald|bun|curly), beard (color), glasses, build (1=athletic, >1 heavier), female"""

    def __init__(self, name, height, style, kit, look, faces=("neutral",)):
        s = height / 1.8; self.s = s; self.kevin = False; self.style = style
        self.root = empty(name)
        self.hips = empty(name + "_hips", (0, 0, 0.92 * s), self.root)
        self.torso = empty(name + "_torso", (0, 0, 0), self.hips)
        smooth = style != "slab"; SIDES = 7 if style == "slab" else 18
        b = look.get("build", 1.0); fem = look.get("female", False)
        J = smat("jersey" + str(kit["jersey"]), kit["jersey"], style)
        SH = smat("shorts" + str(kit.get("shorts", kit["jersey"])), kit.get("shorts", kit["jersey"]), style)
        SK = smat("skin" + str(look["skin"]), look["skin"], style, gloss=(style == "bobble"))
        TR = smat("trim" + str(kit.get("trim", (1, 1, 1))), kit.get("trim", (1, 1, 1)), style)
        PA = smat("pants" + str(kit["pants"]), kit["pants"], style) if kit.get("pants") else None
        parts = []
        sh_w = (0.215 if not fem else 0.19) * s
        # ---- torso: V-taper loft, waist -> chest -> shoulders -> neck
        tor = loft(name + "_tor", [
            (0.02 * s, 0.150 * s * b, 0.105 * s * b),
            (0.20 * s, (0.150 if not fem else 0.135) * s * b ** 1.4, 0.115 * s * b ** 1.5, (0, 0.012 * s * (b - 1) * 8)),
            (0.40 * s, (0.190 if not fem else 0.160) * s * b ** 1.1, 0.125 * s * b ** 1.1, (0, 0.01 * s)),
            (0.55 * s, sh_w * 1.02, 0.11 * s),
            (0.63 * s, 0.11 * s, 0.075 * s),
        ], SIDES, J, self.torso, smooth); parts.append(tor)
        # jersey trim: collar + armholes
        loft(name + "_collar", [(0.615 * s, 0.112 * s, 0.077 * s), (0.645 * s, 0.096 * s, 0.07 * s)], SIDES, TR, self.torso, smooth, cap=False)
        # ---- shorts / pants: waistband on the hips + one tube per leg (moves with the leg)
        loft(name + "_waist", [(0.07 * s, 0.152 * s * b, 0.108 * s * b), (-0.07 * s, 0.17 * s * b, 0.118 * s * b)], SIDES, PA or SH, self.hips, smooth)
        # ---- neck + head
        self.neck = empty(name + "_neck", (0, 0, 0.66 * s), self.torso)
        loft(name + "_neckc", [(-0.06 * s, 0.05 * s, 0.05 * s), (0.08 * s, 0.045 * s, 0.045 * s)], SIDES, SK, self.neck, smooth)
        HR = {"slab": 0.108, "ink": 0.118, "bobble": 0.26}[style] * s
        hz = 0.13 * s if style != "bobble" else 0.25 * s
        self.HR, self.HZ = HR, hz
        if style == "slab":
            self.head = ico(name + "_head", HR, (0, 0, hz), SK, self.neck, 2, (0.86, 0.95, 1.12))
            jaw = loft(name + "_jaw", [(hz - 0.075 * s, 0.06 * s, 0.05 * s, (0, 0.02 * s)), (hz - 0.02 * s, 0.085 * s, 0.075 * s, (0, 0.01 * s))], 6, SK, self.neck, False)
        else:
            self.head = sphere(HR, (0, 0, hz), SK, self.neck, seg=32); self.head.scale = (0.9, 0.96, 1.08)
        # nose + ears
        nz = hz - 0.01 * HR / 0.108
        nose = ico(name + "_nose", 0.02 * s * HR / (0.108 * s), (0, HR * 0.93, nz), SK, self.neck, 1 if style == "slab" else 2,
                   (0.8, 0.9, 1.25) if style != "bobble" else (1.0, 1.0, 1.1), smooth)
        for sx in (-1, 1):
            ico(name + "_ear", 0.025 * s * HR / (0.108 * s), (sx * HR * 0.86, -0.005 * s, hz), SK, self.neck, 1, (0.45, 0.9, 1.3), smooth)
        # ---- hair
        hs = look.get("hair_style", "short"); hc = look.get("hair")
        if hc and hs != "bald":
            HM = smat("hair" + str(hc), hc, style, rough=0.9)
            front = {"short": 0.55, "buzz": 0.62, "ponytail": 0.35, "bun": 0.4, "curly": 0.45}[hs]
            cap = ico(name + "_hair", HR * (1.07 if hs != "curly" else 1.14), (0, -0.01 * s, hz + (0.012 if hs != "curly" else 0.02) * s), HM,
                      self.neck, 2 if style == "slab" else 3, (0.9, 1.0, 1.1 if hs != "buzz" else 1.05), smooth)
            R0 = HR * (1.07 if hs != "curly" else 1.14)
            back = 0.42 if not fem else 0.62
            cut_mesh(cap, lambda x, y, z: z > R0 * (-0.12 + front * max(y / R0, 0) ** 1.3 - back * max(-y / R0, 0) ** 1.1))
            if hs == "ponytail":
                pt = loft(name + "_pony", [(0.0, 0.035 * s, 0.03 * s), (-0.09 * s, 0.045 * s, 0.04 * s), (-0.2 * s, 0.025 * s, 0.022 * s), (-0.24 * s, 0.005 * s, 0.005 * s)],
                          6 if style == "slab" else 12, HM, self.neck, smooth)
                pt.location = (0, -HR * 0.95, hz + HR * 0.35); pt.rotation_euler = (math.radians(-25), 0, 0)
                ico(name + "_scrunch", 0.03 * s, (0, -HR * 0.93, hz + HR * 0.35), TR, self.neck, 1, (1, 0.7, 1), smooth)
            if hs == "bun":
                ico(name + "_bun", 0.055 * s, (0, -HR * 0.55, hz + HR * 0.85), HM, self.neck, 1 if style == "slab" else 2, (1, 1, 0.9), smooth)
        if look.get("beard"):
            BM_ = smat("beard" + str(look["beard"]), look["beard"], style)
            k = HR / (0.108 * s)
            cube((0.042 * s * k, 0.008 * s * k, 0.006 * s * k), (0, HR * 0.95, hz - 0.035 * s * k), BM_, self.neck, bevel=0.002)
            ico(name + "_goatee", 0.02 * s * k, (0, HR * 0.85, hz - 0.075 * s * k), BM_, self.neck, 1, (1.2, 0.6, 1.0), smooth)
        if look.get("glasses"):
            GM = smat("glasses", (0.05, 0.05, 0.06), style)
            k = HR / (0.108 * s)
            for sx in (-1, 1):
                bpy.ops.mesh.primitive_torus_add(major_radius=0.03 * s * k, minor_radius=0.004 * s * k, location=(sx * 0.04 * s * k, HR * 1.0, hz + 0.018 * s * k),
                                                 rotation=(math.pi / 2, 0, 0), major_segments=8 if style == "slab" else 24, minor_segments=4)
                g = bpy.context.object; g.data.materials.append(GM); g.parent = self.neck
        # ---- limbs (tapered)
        self.limbs = {}
        bs = b ** 0.6
        for side, sx in (("L", -1), ("R", 1)):
            sh = empty(f"{name}_arm{side}", (sx * (sh_w - 0.025 * s), 0, 0.55 * s), self.torso)
            arm_m = smat("sleeve" + str(kit["jersey"]), kit["jersey"], style) if kit.get("sleeves") else SK
            loft(name + "_ua", [(0.02 * s, 0.056 * s * bs, 0.056 * s * bs), (-0.33 * s, 0.04 * s * bs, 0.04 * s * bs)], max(6, SIDES - 2), arm_m, sh, smooth)
            ico(name + "_delt", 0.06 * s * bs, (0, 0, -0.005 * s), arm_m if kit.get("sleeves") else SK, sh, 1 if style == "slab" else 2, (1, 1, 1), smooth)
            el = empty(f"{name}_el{side}", (0, 0, -0.33 * s), sh)
            loft(name + "_fa", [(0.01 * s, 0.04 * s * bs, 0.04 * s * bs), (-0.30 * s, 0.03 * s * bs, 0.028 * s * bs)], max(6, SIDES - 2), SK, el, smooth)
            hand = empty(f"{name}_hand{side}", (0, 0, -0.34 * s), el)
            ico(name + "_hand", 0.045 * s, (0, 0, 0.0), SK, hand, 1, (0.65, 1.0, 1.15), smooth)
            hp = empty(f"{name}_leg{side}", (sx * 0.095 * s * b, 0, -0.05 * s), self.hips)
            LM = PA or SK
            if not PA:
                loft(name + "_sleg", [(0.04 * s, 0.1 * s * b, 0.112 * s * b), (-0.21 * s, 0.098 * s * b, 0.104 * s * b, (sx * 0.006 * s, 0))], SIDES, SH, hp, smooth)
                loft(name + "_shem", [(-0.19 * s, 0.1 * s * b, 0.106 * s * b, (sx * 0.006 * s, 0)), (-0.215 * s, 0.1 * s * b, 0.106 * s * b, (sx * 0.006 * s, 0))], SIDES, TR, hp, smooth, cap=False)
            loft(name + "_th", [(0.0, 0.085 * s * bs, 0.088 * s * bs), (-0.44 * s, 0.056 * s * bs, 0.058 * s * bs)], SIDES, LM, hp, smooth)
            kn = empty(f"{name}_kn{side}", (0, 0, -0.44 * s), hp)
            loft(name + "_sh", [(0.02 * s, 0.056 * s * bs, 0.058 * s * bs), (-0.18 * s, 0.054 * s * bs, 0.06 * s * bs, (0, -0.008 * s)),
                                (-0.40 * s, 0.035 * s * bs, 0.036 * s * bs)], SIDES, LM, kn, smooth)
            if not PA:
                loft(name + "_sock", [(-0.26 * s, 0.042 * s, 0.044 * s), (-0.41 * s, 0.037 * s, 0.038 * s)], SIDES,
                     smat("sock" + str(kit.get("socks", (0.96, 0.96, 0.96))), kit.get("socks", (0.96, 0.96, 0.96)), style), kn, smooth)
            self.limbs[side] = dict(sh=sh, el=el, hand=hand, hp=hp, kn=kn)
        self.base_h = 0.92 * s
        bpy.context.view_layer.update()
        for side in ("L", "R"):
            kn = self.limbs[side]["kn"]
            sp = SNK.make_sneaker(color=kit.get("shoes", (0.95, 0.95, 0.95)), scale=0.74 * s)
            SNK.place(sp, kn.matrix_world @ Matrix.Translation((0, 0.03 * s, -0.43 * s)))
            for p in sp:
                p.parent = kn; p.matrix_parent_inverse = kn.matrix_world.inverted()
                if style == "slab":
                    for poly in p.data.polygons:
                        poly.use_smooth = False
        # ---- lettering
        if kit.get("number") is not None:
            text3d(str(kit["number"]), 0.15 * s, TR, self.torso, (0, 0.128 * s, 0.33 * s), (math.pi / 2, 0, math.pi))
            if kit.get("team"):
                text3d(kit["team"], 0.048 * s, TR, self.torso, (0, 0.123 * s, 0.455 * s), (math.pi / 2 - 0.12, 0, math.pi))
        self.faces = {ex: self.build_face2(ex, SK) for ex in faces}
        self.set_face(faces[0])
        if style == "ink":
            shoe_parts = set()
            for side in ("L", "R"):
                for c in self.limbs[side]["kn"].children:
                    if not c.name.startswith(name):
                        shoe_parts.add(c.name)
            for o in [c for c in bpy.data.objects if (c.name.startswith(name) or self._is_mine(c)) and c.name not in shoe_parts]:
                if o.type == "MESH" and not o.name.startswith(name + "_face"):
                    small = max(o.dimensions) < 0.12 * s
                    ink_outline(o, (0.004 if small else 0.011) * s)

    def _is_mine(self, o):
        p = o.parent
        while p:
            if p == self.root:
                return True
            p = p.parent
        return False

    def build_face2(self, ex, skin):
        s = self.s; E = WD.FACE[ex]; P = []; HR, hz, st = self.HR, self.HZ, self.style
        k = HR / (0.108 * s)
        er = {"slab": 0.018, "ink": 0.024, "bobble": 0.026}[st] * s * k
        y0 = HR * 0.9
        W = smat("eyew", (0.97, 0.97, 0.97), st); B = smat("pupil", (0.03, 0.03, 0.04), st)
        BR = smat("brow", (0.08, 0.06, 0.05), st); MO = smat("mouth", (0.25, 0.05, 0.06), st)
        for sx in (-1, 1):
            ec = (sx * 0.042 * s * k, y0, hz + 0.018 * s * k)
            if st == "slab":  # simple dark eyes, no big whites
                o = ico(self.root.name + "_face_e", er * 0.75, ec, B, self.neck, 1, (1, 0.5, 1.25 * E["eye_h"])); P.append(o)
            else:
                o = sphere(er, ec, W, self.neck, seg=16); o.scale = (1, 0.5, E["eye_h"]); P.append(o)
                o = sphere(er * 0.55 * E["pupil"], (ec[0], y0 + er * 0.4, ec[2] + E["pdz"] * s), B, self.neck, seg=12); P.append(o)
            if E["lid"]:
                o = sphere(er * 1.08, (ec[0], y0 + 0.002 * s, ec[2] + er * (1.0 - 1.15 * E["lid"])), skin, self.neck, seg=12); o.scale = (1.05, 0.6, 0.62); P.append(o)
            bz = hz + (0.052 + E["bdz"]) * s * k
            b = cube((0.036 * s * k, 0.008 * s * k, (0.012 if st != "ink" else 0.01) * s * k), (ec[0], y0 + 0.006 * s * k, bz), BR, self.neck, bevel=0.002)
            b.rotation_euler = (0, math.radians(-sx * E["tilt"]), 0); P.append(b)
        mc = (0, y0 + 0.004 * s * k, hz - 0.048 * s * k); m = E["mouth"]
        if m in ("o_small", "o_big"):
            o = sphere((0.014 if m == "o_small" else 0.021) * s * k, mc, MO, self.neck, seg=12); o.scale = (1.0, 0.45, 1.35)
        elif m == "grin_big":
            o = sphere(0.024 * s * k, mc, MO, self.neck, seg=16); o.scale = (1.6, 0.45, 0.9)
            P.append(cube((0.05 * s * k, 0.006 * s * k, 0.008 * s * k), (0, mc[1] + 0.008 * s * k, mc[2] + 0.012 * s * k), smat("teeth", (0.97, 0.97, 0.95), st), self.neck))
        elif m == "smirk":
            o = cube((0.036 * s * k, 0.006 * s * k, 0.006 * s * k), (0.008 * s * k, mc[1], mc[2]), MO, self.neck); o.rotation_euler = (0, math.radians(-14), 0)
        else:
            o = cube((0.036 * s * k, 0.006 * s * k, 0.006 * s * k), mc, MO, self.neck)
        P.append(o)
        for o in P:
            o.name = self.root.name + "_face_" + o.name
            if st == "slab":
                for poly in getattr(o.data, "polygons", []):
                    poly.use_smooth = False
        return P
