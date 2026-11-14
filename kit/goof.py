"""GOOF: the house character style. Goofy low-poly figures: tall dome head sitting right on the torso, flat hexagon eyes,
chunky brows, stubby body, but detailed limbs (deltoids, elbows, mitten hands with thumbs, knees, socks, chunky sneakers).
Same skeleton + pose() as world.Person, so every move in the kit works.

Goof(name, height, kit=dict(...), look=dict(...), faces=(...))
  kit:  jersey, trim, shorts, number, team, sleeves (bool), pants, shoes, socks, stripes (bool, ref shirt), headband
  look: skin, hair, hair_style (short|buzz|ponytail|bun|afro|bald|flat), beard (color), beard_style (full|goatee|stubble),
        glasses, build (1 normal, >1 heavier, <1 lean), female, legs (leg length mult), brows (color)"""
from brand import smat, loft, ico, mesh_obj, cut_mesh
from world import *
import world as WD
import bmesh

# expressions: eye squash (w, h), brow lift + tilt (deg, + = angry/inner down), brow inner shift, mouth type
GFACE = {
    "neutral":    dict(eye=(1.0, 1.0), lift=0.0, tilt=0, mouth="line"),
    "smug":       dict(eye=(1.05, 0.55), lift=-0.01, tilt=-8, mouth="smirk"),
    "determined": dict(eye=(1.0, 0.8), lift=-0.012, tilt=18, mouth="line_wide"),
    "shocked":    dict(eye=(1.15, 1.25), lift=0.03, tilt=-10, mouth="o_big"),
    "scared":     dict(eye=(0.8, 1.2), lift=0.025, tilt=-22, mouth="wobble"),
    "hyped":      dict(eye=(1.0, 0.45), lift=0.02, tilt=-6, mouth="grin"),
    "flop":       dict(eye=(1.1, 0.15), lift=0.02, tilt=-25, mouth="o_big"),
    "stare":      dict(eye=(1.0, 0.5), lift=-0.006, tilt=6, mouth="line"),
    "stern":      dict(eye=(1.0, 0.75), lift=-0.016, tilt=24, mouth="frown"),
    "bored":      dict(eye=(1.0, 0.45), lift=-0.004, tilt=0, mouth="line"),
    "sad":        dict(eye=(0.9, 0.9), lift=0.01, tilt=-20, mouth="frown"),
}


def stripes_mat(name, a=(0.97, 0.97, 0.97), b=(0.03, 0.03, 0.035), period=0.06):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]; p.inputs["Roughness"].default_value = 0.75
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 2 * math.pi / period
    nt.links.new(sep.outputs[0], mul.inputs[0])
    sn = nt.nodes.new("ShaderNodeMath"); sn.operation = "SINE"; nt.links.new(mul.outputs[0], sn.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; nt.links.new(sn.outputs[0], gt.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs[6].default_value = (*b, 1); mix.inputs[7].default_value = (*a, 1)
    nt.links.new(gt.outputs[0], mix.inputs[0]); nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    return m


def box(name, size, loc, m, parent, rot=(0, 0, 0), bevel=0.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
    o = mesh_obj(name, bm, m, parent, False); o.location = loc; o.rotation_euler = rot
    if bevel:
        b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 1
    return o


def disc(name, r, sides, loc, m, parent, scale=(1, 1), rot_extra=0.0, depth=0.008):
    """flat polygon facing +Y (eyes, mouths)"""
    bm = bmesh.new()
    top = [bm.verts.new((r * scale[0] * math.cos(2 * math.pi * i / sides + rot_extra), depth / 2, r * scale[1] * math.sin(2 * math.pi * i / sides + rot_extra))) for i in range(sides)]
    bot = [bm.verts.new((v.co.x, -depth / 2, v.co.z)) for v in top]
    bm.faces.new(top[::-1]); bm.faces.new(bot)
    for i in range(sides):
        bm.faces.new((top[i], top[(i + 1) % sides], bot[(i + 1) % sides], bot[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = mesh_obj(name, bm, m, parent, False); o.location = loc
    return o


class Goof(Person):
    def __init__(self, name, height=1.8, kit=None, look=None, faces=("neutral",)):
        kit = kit or {}; look = look or {}
        s = height / 1.8; self.s = s; self.kevin = False; self.style = "goof"
        st = "slab"
        b = look.get("build", 1.0); fem = look.get("female", False); L = look.get("legs", 1.0)
        thigh, shin, foot = 0.25 * s * L, 0.25 * s * L, 0.075 * s
        self.base_h = 0.045 * s + thigh + shin + foot
        self.foot_off = (0.03, -(shin + foot) / s)
        self.root = empty(name)
        self.hips = empty(name + "_hips", (0, 0, self.base_h), self.root)
        self.torso = empty(name + "_torso", (0, 0, 0), self.hips)
        J = smat("j" + str(kit.get("jersey")), kit.get("jersey", (0.4, 0.6, 0.4)), st) if not kit.get("stripes") else stripes_mat(name + "_stripes")
        TR = smat("t" + str(kit.get("trim")), kit.get("trim", (1, 1, 1)), st)
        SH = smat("s" + str(kit.get("shorts")), kit.get("shorts", kit.get("jersey", (0.2, 0.3, 0.8))), st)
        PA = smat("p" + str(kit.get("pants")), kit["pants"], st) if kit.get("pants") else None
        SK = smat("k" + str(look.get("skin")), look.get("skin", (0.95, 0.8, 0.65)), st)
        BLK = smat("ink", (0.02, 0.02, 0.025), st)
        HC = look.get("hair"); HM = smat("h" + str(HC), HC, st, rough=0.9) if HC else None
        BRW = smat("b" + str(look.get("brows", HC or (0.1, 0.07, 0.05))), look.get("brows", HC or (0.1, 0.07, 0.05)), st)
        tw = 0.205 * s * b * (0.9 if fem else 1.0); td = 0.14 * s * b ** 1.2
        # ---- torso: chunky 8-sided block
        loft(name + "_tor", [(0.0, tw * 0.95, td * 0.95), (0.12 * s, tw * (1 + 0.06 * (b - 1) * 4), td * (1 + 0.1 * (b - 1) * 4)),
                             (0.38 * s, tw * 1.06, td), (0.5 * s, tw * 0.94, td * 0.92)], 8, J, self.torso, False)
        loft(name + "_col", [(0.485 * s, tw * 0.62, td * 0.75), (0.505 * s, tw * 0.6, td * 0.73)], 8, TR, self.torso, False, cap=False)
        # ---- waist + shorts / pants
        loft(name + "_waist", [(0.03 * s, tw * 0.97, td * 0.97), (-0.06 * s, tw * 1.0, td * 1.0)], 8, PA or SH, self.hips, False)
        # ---- head: tall dome that sits straight on the shoulders (no neck)
        self.neck = empty(name + "_neck", (0, 0, 0.47 * s), self.torso)
        hw, hd = 0.215 * s, 0.19 * s; self.hw, self.hd = hw, hd
        HS = 10
        rings = [(0.0, hw * 0.86, hd * 0.86), (0.06 * s, hw * 0.98, hd * 0.98), (0.38 * s, hw, hd), (0.5 * s, hw * 0.93, hd * 0.93),
                 (0.58 * s, hw * 0.74, hd * 0.74), (0.635 * s, hw * 0.46, hd * 0.46), (0.66 * s, hw * 0.12, hd * 0.12)]
        self.head = loft(name + "_head", rings, HS, SK, self.neck, False)
        fy = hd * math.cos(math.pi / HS) + 0.002 * s   # front surface
        self.fy = fy
        # ears + little nose
        for sx in (-1, 1):
            box(name + "_ear", (0.025 * s, 0.05 * s, 0.075 * s), (sx * hw * 0.98, -0.01 * s, 0.27 * s), SK, self.neck)
        box(name + "_nose", (0.04 * s, 0.035 * s, 0.05 * s), (0, fy + 0.012 * s, 0.24 * s), SK, self.neck, rot=(math.radians(8), 0, 0))
        # ---- hair
        hs = look.get("hair_style", "short") if HC else "bald"
        if hs in ("short", "buzz", "ponytail", "bun", "flat", "afro"):
            grow = {"short": 1.07, "buzz": 1.035, "ponytail": 1.06, "bun": 1.06, "flat": 1.07, "afro": 1.28}[hs]
            hr = [(z, rx * grow, ry * grow) for z, rx, ry in rings[1:]]
            if hs == "flat":
                hr = [(z, rx, ry) for z, rx, ry in hr[:3]] + [(hr[2][0] + 0.12 * s, hw * 1.05, hd * 1.05), (hr[2][0] + 0.13 * s, hw * 0.9, hd * 0.9)]
            if hs == "afro":
                hr = [(0.3 * s, hw * 1.15, hd * 1.15), (0.5 * s, hw * 1.35, hd * 1.3), (0.66 * s, hw * 1.3, hd * 1.25), (0.78 * s, hw * 0.9, hd * 0.9), (0.82 * s, hw * 0.3, hd * 0.3)]
            hcap = loft(name + "_hair", hr, HS, HM, self.neck, False)
            line = {"short": 0.47, "buzz": 0.5, "ponytail": 0.45, "bun": 0.47, "flat": 0.47, "afro": 0.47}[hs] * s
            back = (0.12 if not fem else 0.06) * s
            def keep(x, y, z, line=line, back=back):
                u = max(0.0, min(1.0, (y / hd + 0.15) / 0.75))      # 0 at the back of the head -> 1 at the forehead
                return z >= back + (line - back) * u * u
            cut_mesh(hcap, keep)
            if hs == "ponytail":
                pt = loft(name + "_pony", [(0.0, 0.06 * s, 0.05 * s), (-0.12 * s, 0.07 * s, 0.06 * s), (-0.3 * s, 0.04 * s, 0.035 * s), (-0.36 * s, 0.01 * s, 0.01 * s)], 6, HM, self.neck, False)
                pt.location = (0, -hd * 1.0, 0.5 * s); pt.rotation_euler = (math.radians(-30), 0, 0)
                box(name + "_scr", (0.06 * s, 0.03 * s, 0.03 * s), (0, -hd * 1.02, 0.5 * s), TR, self.neck)
            if hs == "bun":
                ico(name + "_bun", 0.08 * s, (0, -hd * 0.5, 0.66 * s), HM, self.neck, 1)
        if kit.get("headband"):
            loft(name + "_hb", [(0.44 * s, hw * 1.04, hd * 1.04), (0.5 * s, hw * 1.0, hd * 1.0)], HS, smat("hb" + str(kit["headband"]), kit["headband"], st), self.neck, False, cap=False)
        # ---- beard
        if look.get("beard"):
            BM_ = smat("bd" + str(look["beard"]), look["beard"], st); bs_ = look.get("beard_style", "full")
            if bs_ == "full":  # frame around the face like the reference, open where the mouth is
                fr = loft(name + "_beard", [(-0.01 * s, hw * 0.92, hd * 0.95), (0.08 * s, hw * 1.05, hd * 1.06), (0.22 * s, hw * 1.04, hd * 1.05)], HS, BM_, self.neck, False, cap=False)
                cut_mesh(fr, lambda x, y, z: y > -0.02 * s)
                for sx in (-1, 1):
                    box(name + "_burn", (0.04 * s, 0.09 * s, 0.22 * s), (sx * hw * 0.98, 0.04 * s, 0.28 * s), BM_, self.neck)
            if bs_ in ("goatee", "full"):
                box(name + "_goat", (0.08 * s, 0.03 * s, 0.06 * s) if bs_ == "goatee" else (0.2 * s, 0.03 * s, 0.06 * s), (0, fy + 0.005 * s, 0.045 * s), BM_, self.neck)
                box(name + "_stache", (0.1 * s, 0.02 * s, 0.022 * s), (0, fy + 0.008 * s, 0.17 * s), BM_, self.neck)
            if bs_ == "stubble":
                box(name + "_stub", (0.16 * s, 0.01 * s, 0.1 * s), (0, fy - 0.002 * s, 0.09 * s), BM_, self.neck)
        if look.get("glasses"):
            GM = smat("gls", (0.04, 0.04, 0.05), st)
            for sx in (-1, 1):
                loft(name + "_lens", [(0.0, 0.062 * s, 0.062 * s, (sx * 0.075 * s, 0)), (0.0, 0.05 * s, 0.05 * s, (sx * 0.075 * s, 0))], 6, GM, self.neck, False, cap=False)
            for o in [c for c in self.neck.children if c.name.startswith(name + "_lens")]:
                o.rotation_euler = (math.pi / 2, 0, 0); o.location = (0, fy + 0.02 * s, 0.34 * s)
            box(name + "_bridge", (0.04 * s, 0.012 * s, 0.012 * s), (0, fy + 0.022 * s, 0.33 * s), GM, self.neck)
        # ---- arms: deltoid, upper arm (sleeve or skin), elbow, forearm, mitten hand with thumb
        self.limbs = {}
        for side, sx in (("L", -1), ("R", 1)):
            sh = empty(f"{name}_arm{side}", (sx * (tw + 0.025 * s), 0, 0.43 * s), self.torso)
            AM = J if kit.get("sleeves") else SK
            ico(name + "_delt", 0.065 * s * b ** 0.5, (0, 0, -0.01 * s), J if kit.get("sleeves") else SK, sh, 1, (1.0, 1.0, 1.05))
            loft(name + "_ua", [(0.0, 0.055 * s * b ** 0.5, 0.055 * s * b ** 0.5), (-0.2 * s, 0.045 * s, 0.045 * s)], 6, AM, sh, False)
            if kit.get("sleeves"):
                loft(name + "_cuff", [(-0.13 * s, 0.058 * s, 0.058 * s), (-0.15 * s, 0.058 * s, 0.058 * s)], 6, TR, sh, False, cap=False)
            el = empty(f"{name}_el{side}", (0, 0, -0.2 * s), sh)
            ico(name + "_elb", 0.043 * s, (0, 0, 0), SK, el, 1)
            loft(name + "_fa", [(0.0, 0.043 * s, 0.043 * s), (-0.16 * s, 0.034 * s, 0.032 * s)], 6, SK, el, False)
            hand = empty(f"{name}_hand{side}", (0, 0, -0.2 * s), el)
            box(name + "_palm", (0.075 * s, 0.04 * s, 0.085 * s), (0, 0, 0.0), SK, hand)
            box(name + "_fing", (0.07 * s, 0.038 * s, 0.045 * s), (0, 0.006 * s, -0.06 * s), SK, hand, rot=(math.radians(18), 0, 0))
            box(name + "_thumb", (0.024 * s, 0.026 * s, 0.05 * s), (sx * -0.0 * s, 0.035 * s, 0.01 * s), SK, hand, rot=(math.radians(-30), 0, 0))
            # legs
            hp = empty(f"{name}_leg{side}", (sx * tw * 0.48, 0, -0.045 * s), self.hips)
            LM = PA or SK
            if not PA:
                loft(name + "_sleg", [(0.03 * s, 0.1 * s * b, 0.11 * s * b), (-0.17 * s, 0.095 * s * b, 0.1 * s * b)], 8, SH, hp, False)
                loft(name + "_shem", [(-0.15 * s, 0.097 * s * b, 0.102 * s * b), (-0.175 * s, 0.097 * s * b, 0.102 * s * b)], 8, TR, hp, False, cap=False)
            loft(name + "_th", [(0.0, 0.072 * s * b ** 0.6, 0.075 * s * b ** 0.6), (-thigh, 0.058 * s, 0.06 * s)], 7, LM, hp, False)
            kn = empty(f"{name}_kn{side}", (0, 0, -thigh), hp)
            ico(name + "_knee", 0.058 * s, (0, 0.006 * s, 0), LM, kn, 1)
            loft(name + "_shin", [(0.0, 0.056 * s, 0.058 * s), (-shin * 0.45, 0.054 * s, 0.06 * s, (0, -0.006 * s)), (-shin, 0.04 * s, 0.042 * s)], 7, LM, kn, False)
            if not PA:
                loft(name + "_sock", [(-shin * 0.5, 0.05 * s, 0.052 * s), (-shin - 0.01 * s, 0.043 * s, 0.045 * s)], 7,
                     smat("sk" + str(kit.get("socks", (0.97, 0.97, 0.97))), kit.get("socks", (0.97, 0.97, 0.97)), st), kn, False)
            self.limbs[side] = dict(sh=sh, el=el, hand=hand, hp=hp, kn=kn)
        bpy.context.view_layer.update()
        for side in ("L", "R"):
            kn = self.limbs[side]["kn"]
            sp = SNK.make_sneaker(color=kit.get("shoes", (0.96, 0.96, 0.96)), scale=0.95 * s)
            SNK.place(sp, kn.matrix_world @ Matrix.Translation((0, 0.03 * s, -(shin + foot))))
            for p in sp:
                p.parent = kn; p.matrix_parent_inverse = kn.matrix_world.inverted()
                for poly in p.data.polygons:
                    poly.use_smooth = False
        # ---- football gear: shoulder pads, helmet with facemask, knee pants
        if kit.get("football"):
            for sx in (-1, 1):
                pad = ico(name + "_pad", 0.13 * s, (sx * (tw * 0.75), 0, 0.47 * s), J, self.torso, 1, (1.15, 1.05, 0.55))
            HC_ = smat("helm" + str(kit["helmet"]), kit["helmet"], st)
            hr_ = [(z, rx * 1.13, ry * 1.13) for z, rx, ry in rings[1:]]
            hel = loft(name + "_helmet", [(-0.02 * s, hw * 1.08, hd * 1.1)] + hr_, HS, HC_, self.neck, False)
            cut_mesh(hel, lambda x, y, z: not (y > hd * 0.25 and 0.03 * s < z < 0.47 * s and abs(x) < hw * 0.78))
            if kit.get("helmet_stripe"):   # narrow band that hugs the shell from brow to the back of the neck
                hsr = [(z, rx * 1.018, ry * 1.018) for z, rx, ry in hr_]
                hs_ = loft(name + "_hstripe", hsr, HS * 2, smat("hs" + str(kit["helmet_stripe"]), kit["helmet_stripe"], st), self.neck, False)
                cut_mesh(hs_, lambda x, y, z: abs(x) < hw * 0.17 and not (y > hd * 0.25 and z < 0.47 * s))
            FM = smat("mask", kit.get("facemask", (0.85, 0.85, 0.88)), st)
            yb = hd * 1.1
            for zb in (0.1 * s, 0.22 * s):
                box(name + "_bar", (hw * 1.45, 0.024 * s, 0.024 * s), (0, yb, zb), FM, self.neck)
            box(name + "_vbar", (0.024 * s, 0.024 * s, 0.15 * s), (0, yb, 0.16 * s), FM, self.neck)
            for sx in (-1, 1):   # cage sides run back into the shell
                box(name + "_mside", (0.024 * s, hd * 0.3, 0.024 * s), (sx * hw * 0.72, yb - hd * 0.15, 0.16 * s), FM, self.neck)
                box(name + "_mside2", (0.024 * s, hd * 0.3, 0.024 * s), (sx * hw * 0.72, yb - hd * 0.15, 0.22 * s), FM, self.neck)
        if look.get("visor"):
            VC = smat("visor" + str(look["visor"]), look["visor"], st)
            loft(name + "_vband", [(0.47 * s, hw * 1.03, hd * 1.03), (0.53 * s, hw * 1.02, hd * 1.02)], HS, VC, self.neck, False, cap=False)
            box(name + "_brim", (hw * 1.5, 0.16 * s, 0.015 * s), (0, hd * 1.05, 0.48 * s), VC, self.neck, rot=(math.radians(-10), 0, 0))
        if look.get("shades"):
            GM2 = smat("shade", (0.03, 0.03, 0.04), st)
            box(name + "_shades", (hw * 1.25, 0.02 * s, 0.075 * s), (0, self.fy + 0.025 * s if hasattr(self, "fy") else hd + 0.025 * s, 0.34 * s), GM2, self.neck)
        # ---- lettering
        if kit.get("number") is not None:
            text3d(str(kit["number"]), 0.15 * s, TR, self.torso, (0, td * 1.0 + 0.004 * s, 0.24 * s), (math.pi / 2, 0, math.pi))
            if kit.get("team"):
                text3d(kit["team"], 0.042 * s, TR, self.torso, (0, td * 1.0 + 0.004 * s, 0.39 * s), (math.pi / 2, 0, math.pi))
        self.BLK, self.BRW, self.SKm = BLK, BRW, SK
        self.fem = fem
        self.mouth_y = 0.03 * s if look.get("beard") else 0.0
        self.faces = {ex: self.build_face2(ex) for ex in faces}
        self.set_face(faces[0])

    def build_face2(self, ex):
        s = self.s; E = GFACE[ex]; P = []; fy = self.fy; n = self.root.name
        ew, eh = E["eye"]
        for sx in (-1, 1):
            ec = (sx * 0.072 * s, fy, 0.34 * s)
            P.append(disc(n + "_eye", 0.043 * s, 6, ec, self.BLK, self.neck, (ew, eh), math.pi / 6))
            if self.fem:
                lash = box(n + "_lash", (0.03 * s, 0.01 * s, 0.01 * s), (ec[0] + sx * 0.038 * s, fy + 0.004 * s, ec[2] + 0.03 * s * eh), self.BLK, self.neck,
                           rot=(0, math.radians(-sx * 30), 0)); P.append(lash)
            bz = 0.42 * s + E["lift"] * s + (0.01 * s if eh > 1.1 else 0)
            br = box(n + "_brow", (0.085 * s, 0.022 * s, 0.024 * s), (sx * 0.075 * s, fy + 0.006 * s, bz), self.BRW, self.neck,
                     rot=(0, math.radians(-sx * E["tilt"]), 0))
            P.append(br)
        mz = 0.12 * s; m = E["mouth"]; fy = fy + self.mouth_y
        if m == "line":
            P.append(box(n + "_m", (0.09 * s, 0.014 * s, 0.016 * s), (0, fy, mz), self.BLK, self.neck))
        elif m == "line_wide":
            P.append(box(n + "_m", (0.12 * s, 0.014 * s, 0.018 * s), (0, fy, mz), self.BLK, self.neck))
        elif m == "smirk":
            P.append(box(n + "_m", (0.09 * s, 0.014 * s, 0.016 * s), (0.012 * s, fy, mz + 0.006 * s), self.BLK, self.neck, rot=(0, math.radians(-12), 0)))
        elif m == "frown":
            for sx in (-1, 1):
                P.append(box(n + "_m", (0.055 * s, 0.014 * s, 0.016 * s), (sx * 0.024 * s, fy, mz - 0.004 * s), self.BLK, self.neck, rot=(0, math.radians(sx * 18), 0)))
        elif m == "o_big":
            P.append(disc(n + "_m", 0.04 * s, 6, (0, fy, mz - 0.01 * s), self.BLK, self.neck, (0.9, 1.25), math.pi / 6))
        elif m == "wobble":
            for i in range(3):
                P.append(box(n + "_m", (0.035 * s, 0.014 * s, 0.014 * s), ((i - 1) * 0.032 * s, fy, mz + (0.006 if i % 2 else -0.006) * s), self.BLK, self.neck,
                             rot=(0, math.radians(25 if i % 2 else -25), 0)))
        elif m == "grin":
            P.append(disc(n + "_m", 0.06 * s, 6, (0, fy, mz), self.BLK, self.neck, (1.2, 0.55), 0))
            P.append(box(n + "_teeth", (0.1 * s, 0.012 * s, 0.018 * s), (0, fy + 0.004 * s, mz + 0.012 * s), smat("teeth", (0.97, 0.97, 0.95), "slab"), self.neck))
        return P


# ---------------------------------------------------------------- matching world: Goof crowd + brighter, flatter light
def goofify_world(bright=True):
    """swap the peg-people crowd for mini Goof fans (dome heads, hexagon eyes) and brighten the arena"""
    st = "slab"
    blk = smat("ink", (0.02, 0.02, 0.025), st)
    WD._fan_body.clear(); WD._fan_head.clear()
    for c in WD._fan_cols:
        o = loft("fanbody", [(0.0, 0.2, 0.15), (0.32, 0.21, 0.155), (0.44, 0.17, 0.13)], 8, smat("fb" + str(c), c, st), None, False)
        o.location = (0, 0, -50); WD._fan_body.append(o)
    for c in WD._skins:
        h = loft("fanhead", [(0.0, 0.15, 0.13), (0.22, 0.155, 0.135), (0.3, 0.12, 0.105), (0.35, 0.05, 0.045)], 8, smat("fh" + str(c), c, st), None, False)
        for sx in (-1, 1):
            e = disc("fe", 0.03, 6, (sx * 0.05, 0.128, 0.17), blk, None, (1, 1.15), math.pi / 6)
            e.parent = h
        h.location = (0, 0, -50)
        # join eyes into the head so each fan stays one object
        bpy.ops.object.select_all(action="DESELECT")
        for ch in list(h.children):
            ch.select_set(True)
        h.select_set(True); bpy.context.view_layer.objects.active = h
        bpy.ops.object.join()
        WD._fan_head.append(h)
    # fans face the court: the original builder places heads at z+0.62; our dome sits a bit lower
    _orig = WD._fan

    def _fan(x, y, z):
        bd = random.choice(WD._fan_body).copy(); bd.location = (x, y, z); S.collection.objects.link(bd)
        hd = random.choice(WD._fan_head).copy(); hd.location = (x, y, z + 0.44 + random.uniform(-0.02, 0.04)); S.collection.objects.link(hd)
        hd.rotation_euler = (0, 0, -math.atan2(0 - x, 4 - y))
        bd.rotation_euler = hd.rotation_euler
    WD._fan = _fan
    if bright:
        wn = bpy.context.scene.world.node_tree.nodes["Background"]
        wn.inputs[0].default_value = (0.05, 0.06, 0.11, 1); wn.inputs[1].default_value = 1.6
        for o in bpy.data.objects:
            if o.type == "LIGHT" and o.data.type == "SUN":
                o.data.energy = 1.4
            if o.type == "LIGHT" and o.data.type == "AREA":
                o.data.energy *= 1.15
