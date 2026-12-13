"""PS2 kit: low-poly sports-game humans with real elbows/knees, a giant referee goose, a snowy small-town street,
Cycles lighting tuned to look like a 2004 sports-game cutscene.  Mocap (CMU) drives every joint via apply().
Rig front is +y (the camera sits on +y looking back at -y to see faces)."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Quaternion, Euler
import mocap_rig as MR

S = bpy.context.scene
C = S.collection
_M = {}


# ---------------------------------------------------------------- basics
def mat(name, col, rough=0.6, emit=0.0, metal=0.0, spec=0.3):
    if name in _M:
        return _M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*col, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    for k in ("Specular IOR Level", "Specular"):
        if k in p.inputs:
            p.inputs[k].default_value = spec
    if emit:
        p.inputs["Emission Color"].default_value = (*col, 1)
        p.inputs["Emission Strength"].default_value = emit
    _M[name] = m
    return m


def stripes(name, a, b, n=10, axis="X"):
    """vertical referee stripes along object-local X"""
    if name in _M:
        return _M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]; p.inputs["Roughness"].default_value = 0.7
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = n
    fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.5
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs[6].default_value = (*a, 1); mix.inputs[7].default_value = (*b, 1)
    nt.links.new(tc.outputs["Object"], sep.inputs[0]); nt.links.new(sep.outputs[axis], mul.inputs[0])
    nt.links.new(mul.outputs[0], fr.inputs[0]); nt.links.new(fr.outputs[0], gt.inputs[0])
    nt.links.new(gt.outputs[0], mix.inputs[0]); nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    _M[name] = m
    return m


def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); C.objects.link(o)
    o.empty_display_size = 0.05
    if parent:
        o.parent = parent
    o.location = loc
    return o


def _link(ob, m, parent, loc, rot=(0, 0, 0), smooth=False):
    C.objects.link(ob)
    if m:
        ob.data.materials.append(m)
    ob.parent = parent; ob.location = loc; ob.rotation_euler = rot
    for p in ob.data.polygons:
        p.use_smooth = smooth
    return ob


def _bm_obj(name, bm):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return bpy.data.objects.new(name, me)


def box(name, size, loc, m, parent=None, rot=(0, 0, 0), taper=None):
    """size (x,y,z); taper (tx,ty) scales the top face (+z) for chunky tapered limbs and torsos"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
        if taper and v.co.z > 0:
            v.co.x *= taper[0]; v.co.y *= taper[1]
    return _link(_bm_obj(name, bm), m, parent, loc, rot)


def cyl(name, r, h, loc, m, parent=None, seg=8, r2=None, rot=(0, 0, 0), smooth=False):
    """cylinder from z=0 down to z=-h (limb hanging from its joint); r2 = radius at the bottom"""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r2 if r2 is not None else r, radius2=r, depth=h)
    for v in bm.verts:
        v.co.z -= h / 2
    return _link(_bm_obj(name, bm), m, parent, loc, rot, smooth)


def ico(name, r, loc, m, parent=None, sub=2, scale=(1, 1, 1), smooth=True):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    for v in bm.verts:
        v.co = Vector((v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2]))
    return _link(_bm_obj(name, bm), m, parent, loc, (0, 0, 0), smooth)


def text(name, s, size, loc, m, parent, rot=(math.pi / 2, 0, 0)):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = s; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    cu.extrude = 0.004
    try:
        cu.font = bpy.data.fonts.load("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", check_existing=True)
    except Exception:
        pass
    o = bpy.data.objects.new(name, cu); C.objects.link(o); o.data.materials.append(m)
    o.parent = parent; o.location = loc; o.rotation_euler = rot
    return o


# ---------------------------------------------------------------- humans
SKIN = {"light": (0.86, 0.66, 0.52), "tan": (0.72, 0.5, 0.36), "dark": (0.36, 0.22, 0.14), "pale": (0.92, 0.75, 0.62)}
GB_GREEN, GB_GOLD = (0.06, 0.2, 0.12), (0.98, 0.72, 0.08)


class Human:
    """low-poly sports-game player. kit: jersey/pants/socks/shoes colours + number; hair: bald|short|long_blond|shaggy;
    hoodie=True swaps the uniform for a hoodie and jeans."""

    def __init__(self, name, h=1.85, skin="light", jersey=GB_GREEN, trim=GB_GOLD, pants=GB_GOLD, socks=GB_GREEN,
                 shoes=(0.95, 0.95, 0.95), number=None, num_col=(0.97, 0.97, 0.97), hair="short", hair_col=(0.18, 0.12, 0.07),
                 beard=False, hoodie=False, jeans=(0.16, 0.24, 0.42), build=1.0, cheese=False):
        k = h / 1.85; self.k = k; self.name = name
        sk = mat(f"skin_{skin}", SKIN.get(skin, skin) if isinstance(skin, str) else skin, 0.55)
        J = mat(f"{name}_top", jersey, 0.75); T = mat(f"{name}_trim", trim, 0.6)
        PA = mat(f"{name}_pants", jeans if hoodie else pants, 0.7); SO = mat(f"{name}_socks", socks, 0.7)
        SH = mat(f"{name}_shoes", shoes, 0.45); HR = mat(f"{name}_hair", hair_col, 0.8)
        EYE = mat("eye_white", (0.95, 0.95, 0.93), 0.3); PUP = mat("eye_pupil", (0.04, 0.03, 0.03), 0.2)
        DK = mat("mouth_dk", (0.18, 0.05, 0.05), 0.6); NUM = mat(f"{name}_num", num_col, 0.5)
        legL = 0.92 * k; th = 0.46 * k; sh = 0.44 * k; torH = 0.56 * k; ua = 0.3 * k; fa = 0.28 * k
        bw = build
        self.base_h = legL; self.dims = dict(legL=legL)
        self.root = empty(name)
        self.hips = empty(name + "_hips", (0, 0, legL), self.root)
        self.torso = empty(name + "_torso", (0, 0, 0.04 * k), self.hips)
        # pelvis + chest (shoulder pads read as a football player)
        box(name + "_pelvis", (0.36 * k * bw, 0.22 * k, 0.2 * k), (0, 0, 0.0), PA, self.hips)
        if hoodie:
            box(name + "_chest", (0.38 * k, 0.24 * k, torH), (0, 0, torH / 2), J, self.torso, taper=(1.1, 1.0))
            box(name + "_hood", (0.3 * k, 0.12 * k, 0.16 * k), (0, -0.14 * k, torH + 0.02 * k), J, self.torso, rot=(0.4, 0, 0))
            box(name + "_pocket", (0.26 * k, 0.02 * k, 0.1 * k), (0, 0.125 * k, 0.16 * k), mat(f"{name}_pk", tuple(c * 0.8 for c in jersey)), self.torso)
        else:
            box(name + "_chest", (0.42 * k * bw, 0.27 * k * bw, torH), (0, 0, torH / 2), J, self.torso, taper=(1.32, 1.1))
            box(name + "_pads", (0.62 * k * bw, 0.32 * k * bw, 0.1 * k), (0, 0, torH - 0.06 * k), J, self.torso)
            box(name + "_collar", (0.2 * k, 0.2 * k, 0.03 * k), (0, 0, torH - 0.005 * k), T, self.torso)
            if number is not None:
                text(name + "_numB", str(number), 0.26 * k, (0, -0.17 * k * bw, torH * 0.55), NUM, self.torso)
                text(name + "_numF", str(number), 0.2 * k, (0, 0.17 * k * bw, torH * 0.6), NUM, self.torso, rot=(math.pi / 2, 0, math.pi))
        self.neck = empty(name + "_neck", (0, 0, torH), self.torso)
        cyl(name + "_neckm", 0.065 * k, 0.1 * k, (0, 0, 0.1 * k), sk, self.neck, seg=8)
        self.head = empty(name + "_head", (0, 0, 0.08 * k), self.neck)
        hz = 0.14 * k
        self.head.scale = (1.18, 1.18, 1.18)
        ico(name + "_skull", 0.13 * k, (0, 0, hz), sk, self.head, sub=2, scale=(0.9, 1.0, 1.1))
        box(name + "_jaw", (0.16 * k, 0.13 * k, 0.08 * k), (0, 0.025 * k, hz - 0.08 * k), sk, self.head, taper=(1.15, 1.0))
        box(name + "_nose", (0.03 * k, 0.04 * k, 0.05 * k), (0, 0.13 * k, hz - 0.01 * k), sk, self.head)
        for sx in (-1, 1):
            box(name + f"_eye{sx}", (0.04 * k, 0.01 * k, 0.025 * k), (sx * 0.045 * k, 0.118 * k, hz + 0.02 * k), EYE, self.head)
            box(name + f"_pup{sx}", (0.018 * k, 0.008 * k, 0.02 * k), (sx * 0.045 * k, 0.125 * k, hz + 0.02 * k), PUP, self.head)
            box(name + f"_brow{sx}", (0.055 * k, 0.015 * k, 0.014 * k), (sx * 0.045 * k, 0.12 * k, hz + 0.055 * k), HR if hair != "bald" else mat("brow_dk", (0.12, 0.08, 0.05)), self.head,
                rot=(0, sx * 0.15, 0))
            box(name + f"_ear{sx}", (0.02 * k, 0.04 * k, 0.06 * k), (sx * 0.12 * k, 0, hz), sk, self.head)
        box(name + "_mouth", (0.06 * k, 0.01 * k, 0.012 * k), (0, 0.12 * k, hz - 0.065 * k), DK, self.head)
        if hair == "short":
            ico(name + "_hair", 0.135 * k, (0, -0.01 * k, hz + 0.03 * k), HR, self.head, sub=1, scale=(0.93, 1.02, 0.92))
        elif hair in ("long_blond", "shaggy"):
            ico(name + "_hair", 0.14 * k, (0, -0.01 * k, hz + 0.035 * k), HR, self.head, sub=1, scale=(0.98, 1.05, 0.95))
            ln = 0.42 * k if hair == "long_blond" else 0.22 * k
            self.mane = empty(name + "_mane", (0, -0.06 * k, hz + 0.04 * k), self.head)
            box(name + "_maneB", (0.26 * k, 0.09 * k, ln), (0, -0.04 * k, -ln / 2), HR, self.mane, taper=(0.85, 1.0))
            for sx in (-1, 1):
                box(name + f"_maneS{sx}", (0.06 * k, 0.12 * k, ln * 0.8), (sx * 0.12 * k, 0.04 * k, -ln * 0.4), HR, self.mane)
        if beard:
            box(name + "_beard", (0.18 * k, 0.12 * k, 0.11 * k), (0, 0.05 * k, hz - 0.1 * k), HR, self.head, taper=(1.1, 1.05))
        if cheese:
            ch = mat("cheese", (1.0, 0.78, 0.15), 0.5)
            w = box(name + "_cheese", (0.34 * k, 0.26 * k, 0.12 * k), (0, 0, hz + 0.16 * k), ch, self.head, taper=(0.15, 1.0))
        self.limbs = {}
        for side, sx in (("L", -1), ("R", 1)):
            shx = sx * (0.27 * k * (bw if not hoodie else 0.9))
            shj = empty(f"{name}_sh{side}", (shx, 0, torH - 0.08 * k), self.torso)
            cyl(f"{name}_ua{side}", 0.068 * k * bw, ua, (0, 0, 0), J if (hoodie or True) else sk, shj, seg=7, r2=0.058 * k * bw)
            if not hoodie:
                cyl(f"{name}_uaSk{side}", 0.056 * k * bw, ua * 0.45, (0, 0, -ua * 0.55), sk, shj, seg=7)
                cyl(f"{name}_band{side}", 0.07 * k * bw, 0.035 * k, (0, 0, -ua * 0.42), T, shj, seg=7)
            el = empty(f"{name}_el{side}", (0, 0, -ua), shj)
            ico(f"{name}_elb{side}", 0.056 * k * bw, (0, 0, 0), J if hoodie else sk, el, sub=1)
            cyl(f"{name}_fa{side}", 0.054 * k * bw, fa, (0, 0, 0), J if hoodie else sk, el, seg=7, r2=0.045 * k * bw)
            hand = empty(f"{name}_hand{side}", (0, 0, -fa), el)
            box(f"{name}_handm{side}", (0.085 * k, 0.05 * k, 0.11 * k), (0, 0, -0.055 * k), sk, hand)
            box(f"{name}_thumb{side}", (0.025 * k, 0.03 * k, 0.05 * k), (-sx * 0.045 * k, 0.02 * k, -0.035 * k), sk, hand)
            hpj = empty(f"{name}_hp{side}", (sx * 0.1 * k * bw, 0, 0), self.hips)
            cyl(f"{name}_th{side}", 0.095 * k * bw, th, (0, 0, 0), PA, hpj, seg=7, r2=0.075 * k * bw)
            kn = empty(f"{name}_kn{side}", (0, 0, -th), hpj)
            ico(f"{name}_knee{side}", 0.075 * k * bw, (0, 0, 0), PA, kn, sub=1)
            cyl(f"{name}_sh{side}m", 0.07 * k * bw, sh, (0, 0, 0), PA if hoodie else SO, kn, seg=7, r2=0.055 * k)
            ft = empty(f"{name}_ft{side}", (0, 0, -sh), kn)
            box(f"{name}_shoe{side}", (0.1 * k, 0.24 * k, 0.08 * k), (0, 0.06 * k, -0.035 * k), SH, ft)
            self.limbs[side] = dict(sh=shj, el=el, hand=hand, hp=hpj, kn=kn, ft=ft)
        self.parts = [o for o in bpy.data.objects if o.name.startswith(name + "_") or o.name == name]

    def hide(self, v=True):
        for o in self.parts:
            o.hide_render = v

    def place(self, x, y, face=0.0):
        self.root.location = (x, y, 0); self.root.rotation_euler = (0, 0, -math.radians(face))


def _aim(d):
    return Vector((0, 0, -1)).rotation_difference(d.normalized())


def dance(rig, tid, t, pos, face=0.0, travel=0.25, hold=0, speed=1.0, amp=1.0, offset=0.0):
    """full-body mocap: hips, torso, head, upper+lower arms, thighs+shins (real elbows and knees)"""
    P, m = MR.frame_at(tid, t + offset, hold, speed, True)
    root = rig.root
    root.rotation_mode = "XYZ"; root.rotation_euler = (0, 0, -math.radians(face))
    s = rig.dims["legL"] / max(0.3, m["leg"])
    drift = P["root"].copy(); drift.z = 0
    off = Vector((drift.x * travel * s, drift.y * travel * s, (P["root"].z - m["leg"]) * s * 0.92))
    root.location = Vector(pos) + Matrix.Rotation(-math.radians(face), 3, "Z") @ Vector((off.x, off.y, 0))
    rig.hips.location = (0, 0, rig.base_h + off.z)
    q_hips = MR._basis(P["rhipjoint"] - P["lhipjoint"], P["lowerback"] - P["root"])
    q_tor = MR._basis(P["rclavicle"] - P["lclavicle"], P["lowerneck"] - P["lowerback"])
    q_head = MR._basis(P["rclavicle"] - P["lclavicle"], P["head"] - P["lowerneck"])
    I = Quaternion()
    if amp < 1:
        q_hips = I.slerp(q_hips, amp); q_tor = I.slerp(q_tor, amp); q_head = I.slerp(q_head, amp)
    for o in (rig.hips, rig.torso, rig.neck):
        o.rotation_mode = "QUATERNION"
    rig.hips.rotation_quaternion = q_hips
    rig.torso.rotation_quaternion = q_hips.inverted() @ q_tor
    rig.neck.rotation_quaternion = q_tor.inverted() @ q_head
    for side, c in (("L", "l"), ("R", "r")):
        ua = _aim(P[c + "humerus"] - P[c + "clavicle"]); fa = _aim(P[c + "radius"] - P[c + "humerus"])
        tq = _aim(P[c + "femur"] - P[c + "hipjoint"]); sq = _aim(P[c + "tibia"] - P[c + "femur"])
        if amp < 1:
            ua, fa, tq, sq = (I.slerp(q, amp) for q in (ua, fa, tq, sq))
        L = rig.limbs[side]
        for k in ("sh", "el", "hp", "kn", "ft"):
            L[k].rotation_mode = "QUATERNION"
        L["sh"].rotation_quaternion = q_tor.inverted() @ ua
        L["el"].rotation_quaternion = ua.inverted() @ fa
        L["hp"].rotation_quaternion = q_hips.inverted() @ tq
        L["kn"].rotation_quaternion = tq.inverted() @ sq
        L["ft"].rotation_quaternion = sq.inverted()                 # feet stay level with the ground
    return P


def rest(rig, x, y, face=0.0):
    rig.place(x, y, face); rig.hips.location = (0, 0, rig.base_h)
    for o in (rig.hips, rig.torso, rig.neck):
        o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Quaternion()
    for side, sx in (("L", -1), ("R", 1)):
        L = rig.limbs[side]
        for k in ("sh", "el", "hp", "kn", "ft"):
            L[k].rotation_mode = "QUATERNION"; L[k].rotation_quaternion = Quaternion()
        L["sh"].rotation_quaternion = Euler((0, sx * 0.12, 0)).to_quaternion()


# ---------------------------------------------------------------- the goose referee (same rig layout: wings are arms)
class Goose:
    def __init__(self, name="goose", scale=1.0):
        BR = mat("g_body", (0.36, 0.27, 0.19), 0.85); CR = mat("g_cream", (0.9, 0.87, 0.8), 0.8)
        BK = mat("g_black", (0.03, 0.03, 0.035), 0.6); BE = mat("g_beak", (0.12, 0.1, 0.09), 0.5)
        OR = mat("g_legs", (0.2, 0.17, 0.14), 0.6); ST = stripes("g_ref", (0.95, 0.95, 0.95), (0.03, 0.03, 0.03), n=11)
        SIL = mat("whistle", (0.8, 0.8, 0.82), 0.25, metal=1.0); YEL = mat("flagY", (1.0, 0.82, 0.05), 0.5)
        EYE = mat("eye_white", (0.95, 0.95, 0.93), 0.3); PUP = mat("eye_pupil", (0.04, 0.03, 0.03), 0.2)
        legL = 0.55; self.base_h = legL; self.dims = dict(legL=legL); self.name = name
        self.root = empty(name); self.root.scale = (scale,) * 3
        self.hips = empty(name + "_hips", (0, 0, legL), self.root)
        self.torso = empty(name + "_torso", (0, 0, 0.05), self.hips)
        ico(name + "_shirt", 0.37, (0, 0.02, 0.3), ST, self.torso, sub=3, scale=(0.92, 1.0, 1.08))
        ico(name + "_bottom", 0.3, (0, -0.02, 0.02), BR, self.torso, sub=2, scale=(1.0, 1.1, 0.55))
        ico(name + "_tail", 0.12, (0, -0.36, 0.12), BK, self.torso, sub=1, scale=(1.4, 1.0, 0.6))
        cyl(name + "_belt", 0.33, 0.045, (0, 0.02, 0.1), BK, self.torso, seg=20, smooth=True)
        box(name + "_flag", (0.06, 0.12, 0.16), (0.3, 0.12, 0.0), YEL, self.torso, rot=(0, 0.25, 0))
        self.neck = empty(name + "_neck", (0, 0.12, 0.62), self.torso)
        cyl(name + "_neck1", 0.09, 0.32, (0, 0, 0.32), BK, self.neck, seg=10, r2=0.12, smooth=True)
        cyl(name + "_neck2", 0.08, 0.3, (0, 0.04, 0.6), BK, self.neck, seg=10, r2=0.09, smooth=True)
        self.head = empty(name + "_head", (0, 0.06, 0.62), self.neck)
        ico(name + "_skullG", 0.13, (0, 0.04, 0.06), BK, self.head, sub=2, scale=(0.85, 1.25, 0.9))
        ico(name + "_chin", 0.08, (0, 0.02, -0.02), CR, self.head, sub=1, scale=(1.3, 1.0, 0.7))
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.055, radius2=0.012, depth=0.2)
        beak = _link(_bm_obj(name + "_beak", bm), BE, self.head, (0, 0.24, 0.03), (-math.pi / 2 - 0.15, 0, 0))
        beak.scale = (1.2, 0.8, 1.0)
        for sx in (-1, 1):
            ico(name + f"_eyeG{sx}", 0.028, (sx * 0.09, 0.12, 0.09), EYE, self.head, sub=1)
            ico(name + f"_pupG{sx}", 0.016, (sx * 0.105, 0.13, 0.09), PUP, self.head, sub=1)
            box(name + f"_browG{sx}", (0.07, 0.02, 0.02), (sx * 0.08, 0.12, 0.13), BK, self.head, rot=(0, -sx * 0.4, 0))
        cyl(name + "_cap", 0.13, 0.08, (0, 0.0, 0.2), BK, self.head, seg=12, r2=0.14)
        box(name + "_brim", (0.2, 0.14, 0.015), (0, 0.15, 0.13), BK, self.head)
        cyl(name + "_whistle", 0.02, 0.07, (0.08, 0.36, 0.5), SIL, self.torso, rot=(math.pi / 2, 0, 0))
        self.limbs = {}
        for side, sx in (("L", -1), ("R", 1)):
            shj = empty(f"{name}_sh{side}", (sx * 0.33, 0.02, 0.5), self.torso)
            ico(f"{name}_wing1{side}", 0.2, (0, -0.02, -0.17), BR, shj, sub=2, scale=(0.35, 0.75, 1.0))
            el = empty(f"{name}_el{side}", (0, 0, -0.32), shj)
            ico(f"{name}_wing2{side}", 0.19, (0, -0.04, -0.17), mat("g_wingtip", (0.22, 0.17, 0.12), 0.85), el, sub=2, scale=(0.25, 0.6, 1.05))
            for j in range(3):
                box(f"{name}_feath{side}{j}", (0.03, 0.08, 0.16), (0, -0.08 + j * 0.06, -0.36), mat("g_wingtip", (0.22, 0.17, 0.12), 0.85), el, taper=(0.5, 0.4))
            hand = empty(f"{name}_hand{side}", (0, 0, -0.34), el)
            hpj = empty(f"{name}_hp{side}", (sx * 0.14, 0, 0.02), self.hips)
            cyl(f"{name}_th{side}", 0.05, 0.28, (0, 0, 0), OR, hpj, seg=6, r2=0.035)
            kn = empty(f"{name}_kn{side}", (0, 0, -0.28), hpj)
            cyl(f"{name}_sh{side}m", 0.03, 0.25, (0, 0, 0), OR, kn, seg=6)
            ft = empty(f"{name}_ft{side}", (0, 0, -0.25), kn)
            bm = bmesh.new()
            vs = [bm.verts.new(v) for v in ((-0.1, -0.03, 0), (0.1, -0.03, 0), (0.13, 0.2, 0), (0, 0.24, 0), (-0.13, 0.2, 0))]
            bm.faces.new(vs); bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.02)
            _link(_bm_obj(f"{name}_web{side}", bm), OR, ft, (0, 0, -0.02))
            self.limbs[side] = dict(sh=shj, el=el, hand=hand, hp=hpj, kn=kn, ft=ft)
        self.parts = [o for o in bpy.data.objects if o.name.startswith(name + "_") or o.name == name]

    def hide(self, v=True):
        for o in self.parts:
            o.hide_render = v

    def place(self, x, y, face=0.0):
        self.root.location = (x, y, 0); self.root.rotation_euler = (0, 0, -math.radians(face))

    def head_world(self):
        bpy.context.view_layer.update()
        return self.head.matrix_world.translation.copy()


# ---------------------------------------------------------------- the town
def town(seed=54, length=70.0, stadium=True):
    R = random.Random(seed)
    SNOW = mat("snow", (0.86, 0.89, 0.95), 0.45, spec=0.5); ROAD = mat("road", (0.05, 0.05, 0.06), 0.62, spec=0.5)
    SLUSH = mat("slush", (0.55, 0.57, 0.62), 0.5); WALK = mat("walk", (0.42, 0.42, 0.45), 0.7)
    WIN = mat("window", (1.0, 0.68, 0.32), 0.5, emit=8.0); WIN2 = mat("window2", (1.0, 0.82, 0.5), 0.5, emit=5.0)
    ROOFC = [mat(f"roof{i}", c, 0.8) for i, c in enumerate([(0.25, 0.13, 0.1), (0.15, 0.18, 0.22), (0.3, 0.27, 0.25), (0.12, 0.2, 0.14)])]
    WALLC = [mat(f"wall{i}", c, 0.85) for i, c in enumerate([(0.42, 0.15, 0.11), (0.5, 0.45, 0.38), (0.22, 0.28, 0.36), (0.45, 0.33, 0.22),
                                                            (0.14, 0.24, 0.18), (0.4, 0.38, 0.37)])]
    PINE = mat("pine", (0.07, 0.17, 0.11), 0.9); TRUNK = mat("trunk", (0.2, 0.13, 0.08), 0.9)
    POLE = mat("pole", (0.06, 0.06, 0.07), 0.4, metal=0.6); LAMP = mat("lamp", (1.0, 0.8, 0.5), 0.3, emit=12.0)
    root = empty("town")
    box("ground", (300, 300, 0.2), (0, 0, -0.1), SNOW, root)
    box("road", (8.0, length * 2, 0.04), (0, 0, 0.0), ROAD, root)
    for sx in (-1, 1):
        box(f"bank{sx}", (0.7, length * 2, 0.22), (sx * 4.3, 0, 0.05), SLUSH, root, taper=(0.5, 1.0))
        box(f"walk{sx}", (2.4, length * 2, 0.1), (sx * 5.9, 0, 0.05), WALK, root)
        box(f"walksnow{sx}", (1.0, length * 2, 0.06), (sx * 6.9, 0, 0.12), SNOW, root)
    for i in range(int(length * 2 / 2.2)):                        # dashed centre line
        box(f"dash{i}", (0.12, 1.1, 0.01), (0, -length + i * 2.2, 0.025), mat("paint", (0.9, 0.78, 0.25), 0.5), root)
    y = -length
    k = 0
    while y < length:                                            # houses and storefronts, both sides
        for sx in (-1, 1):
            w = R.uniform(5.0, 8.0); d = R.uniform(6, 9); h = R.uniform(4.5, 9.5)
            x = sx * (7.5 + d / 2)
            wall = R.choice(WALLC)
            b = box(f"hs{k}{sx}", (d, w - 0.4, h), (x, y + w / 2, h / 2), wall, root)
            if R.random() < 0.6:                                  # gable roof with snow
                bm = bmesh.new()
                hw, hd = (w - 0.2) / 2, d / 2 + 0.3
                v = [bm.verts.new(p) for p in ((-hd, -hw, 0), (hd, -hw, 0), (0, -hw, h * 0.35), (-hd, hw, 0), (hd, hw, 0), (0, hw, h * 0.35))]
                for f in ((0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (0, 2, 5, 3), (1, 4, 5, 2)):
                    bm.faces.new([v[i] for i in f])
                _link(_bm_obj(f"roof{k}{sx}", bm), R.choice(ROOFC), root, (x, y + w / 2, h))
                bm = bmesh.new()
                v = [bm.verts.new(p) for p in ((-hd, -hw, 0.06), (0, -hw, h * 0.35 + 0.08), (0, hw, h * 0.35 + 0.08), (-hd, hw, 0.06))]
                bm.faces.new(v); bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.12)
                _link(_bm_obj(f"rsnow{k}{sx}", bm), SNOW, root, (x, y + w / 2, h))
            else:
                box(f"cap{k}{sx}", (d + 0.3, w - 0.1, 0.35), (x, y + w / 2, h + 0.17), SNOW, root)
            face_x = x - sx * d / 2 - sx * 0.02
            rows = max(1, int(h // 2.6))
            for r in range(rows):
                for c in range(max(1, int((w - 1) // 1.8))):
                    if R.random() < 0.8:
                        box(f"w{k}{sx}{r}{c}", (0.05, 0.8, 1.0), (face_x, y + 1.0 + c * 1.8, 1.6 + r * 2.6), WIN if R.random() < 0.7 else WIN2, root)
            box(f"door{k}{sx}", (0.06, 1.0, 2.0), (face_x, y + w - 1.3, 1.0), mat("door", (0.18, 0.1, 0.06), 0.7), root)
        y += R.uniform(5.5, 8.5); k += 1
    for i in range(16):                                           # streetlights
        yy = -length + 4 + i * 9.0
        for sx in (-1, 1):
            p = cyl(f"pole{i}{sx}", 0.07, 5.0, (sx * 5.0, yy, 5.0), POLE, root, seg=6)
            box(f"arm{i}{sx}", (0.9, 0.08, 0.08), (sx * 4.6, yy, 4.95), POLE, root)
            box(f"lamp{i}{sx}", (0.45, 0.3, 0.14), (sx * 4.2, yy, 4.85), LAMP, root)
            L = bpy.data.lights.new(f"sl{i}{sx}", "POINT"); L.energy = 450; L.color = (1.0, 0.7, 0.42); L.shadow_soft_size = 0.4
            lo = bpy.data.objects.new(f"sl{i}{sx}", L); C.objects.link(lo); lo.location = (sx * 4.2, yy, 4.5)
    for i in range(40):                                           # pines behind the houses
        x = R.choice((-1, 1)) * R.uniform(19, 40); yy = R.uniform(-length, length); s = R.uniform(0.8, 1.6)
        cyl(f"tr{i}", 0.25 * s, 1.2 * s, (x, yy, 1.2 * s), TRUNK, root, seg=6)
        for j in range(3):
            bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=7, radius1=(2.2 - j * 0.55) * s, radius2=0.05, depth=2.4 * s)
            _link(_bm_obj(f"pn{i}{j}", bm), PINE, root, (x, yy, (2.4 + j * 1.5) * s))
            bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=7, radius1=(1.2 - j * 0.3) * s, radius2=0.04, depth=1.0 * s)
            _link(_bm_obj(f"pns{i}{j}", bm), SNOW, root, (x, yy, (3.2 + j * 1.5) * s))
    if stadium:                                                   # glowing stadium at the end of the street
        sy = length + 45
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=24, radius1=34, radius2=40, depth=22)
        st = _link(_bm_obj("stadium", bm), mat("stad", (0.18, 0.19, 0.22), 0.7), root, (0, sy, 11))
        st.scale = (1.0, 0.6, 1.0)
        ring = cyl("stadring", 40.5, 1.6, (0, sy, 23), mat("stadlight", (1.0, 0.95, 0.85), 0.3, emit=8.0), root, seg=24)
        ring.scale = (1.0, 0.6, 1.0)
        for j, sx in enumerate((-1, 1)):
            cyl(f"tower{j}", 0.4, 30, (sx * 30, sy - 10, 30), POLE, root, seg=6)
            box(f"bank_{j}", (6, 1, 3.5), (sx * 30, sy - 10, 31), mat("floods", (1.0, 0.97, 0.9), 0.3, emit=25.0), root)
            L = bpy.data.lights.new(f"fl{j}", "SPOT"); L.energy = 400000; L.spot_size = 1.4; L.color = (0.95, 0.95, 1.0)
            lo = bpy.data.objects.new(f"fl{j}", L); C.objects.link(lo); lo.location = (sx * 30, sy - 12, 31)
            lo.rotation_euler = (math.radians(70), 0, sx * math.radians(150))
    return root


def townsfolk(spots, seed=1):
    """little cheesehead locals on the sidewalks (low detail, static rest pose with a bob)"""
    R = random.Random(seed); out = []
    for i, (x, y, f) in enumerate(spots):
        top = R.choice([GB_GREEN, GB_GOLD, (0.55, 0.12, 0.1), (0.2, 0.25, 0.4), (0.15, 0.15, 0.16)])
        h = Human(f"tf{i}", h=R.uniform(1.6, 1.85), skin=R.choice(list(SKIN)), jersey=top, pants=(0.15, 0.17, 0.25), socks=(0.15, 0.17, 0.25),
                  shoes=(0.12, 0.1, 0.08), number=None, hair=R.choice(["short", "short", "bald"]), hoodie=R.random() < 0.5, cheese=R.random() < 0.7,
                  jeans=(0.15, 0.2, 0.35), hair_col=R.choice([(0.18, 0.12, 0.07), (0.45, 0.33, 0.18), (0.08, 0.06, 0.05)]))
        rest(h, x, y, f); out.append(h)
    return out


def snowfall(n=500, area=(30, 60), seed=3):
    R = random.Random(seed); SN = mat("flake", (1, 1, 1), 0.4, emit=0.6); out = []
    for i in range(n):
        o = ico(f"flake{i}", 0.035, (0, 0, 0), SN, None, sub=0, smooth=False)
        o["p"] = (R.uniform(-area[0] / 2, area[0] / 2), R.uniform(-area[1] / 2, area[1] / 2), R.uniform(0, 14), R.uniform(0.6, 1.2), R.uniform(0, 6.28))
        out.append(o)
    return out


def snow_at(flakes, t, cx=0.0, cy=0.0):
    for o in flakes:
        x, y, z0, sp, ph = o["p"]
        z = (z0 - t * sp) % 14
        yy = cy + y
        if yy > cy + 1.5:                                   # nothing right in front of the lens
            yy -= 30
        o.location = (cx + x + 0.3 * math.sin(t * 0.8 + ph), yy, z)


def lights_and_sky(cam_target=(0, 0, 1)):
    """dusk: deep blue sky with a warm horizon, a cool moon key, warm fill near the camera"""
    w = S.world or bpy.data.worlds.new("W"); S.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld"); bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.55, 0.32, 0.32, 1)
    ramp.color_ramp.elements[1].position = 0.35; ramp.color_ramp.elements[1].color = (0.05, 0.08, 0.2, 1)
    e = ramp.color_ramp.elements.new(0.12); e.color = (0.28, 0.2, 0.34, 1)
    nt.links.new(sky.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 0.45
    nt.links.new(bg.outputs[0], out.inputs[0])
    L = bpy.data.lights.new("moon", "SUN"); L.energy = 0.35; L.color = (0.6, 0.7, 1.0); L.angle = 0.3
    lo = bpy.data.objects.new("moon", L); C.objects.link(lo); lo.rotation_euler = (math.radians(55), 0, math.radians(160))
    L = bpy.data.lights.new("rim", "SUN"); L.energy = 0.35; L.color = (1.0, 0.82, 0.6); L.angle = 0.1
    lo = bpy.data.objects.new("rim", L); C.objects.link(lo); lo.rotation_euler = (math.radians(70), 0, math.radians(0))


def key_light(pos, target, energy=260, color=(1.0, 0.86, 0.72), size=2.5):
    """soft warm key on the hero, like a cutscene light rig"""
    L = bpy.data.lights.new("key", "AREA"); L.energy = energy; L.color = color; L.size = size
    lo = bpy.data.objects.new("key", L); C.objects.link(lo); lo.location = Vector(pos)
    lo.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    return lo


def camera():
    cd = bpy.data.cameras.new("cam"); cd.lens = 30; cd.clip_end = 600
    co = bpy.data.objects.new("cam", cd); C.objects.link(co); S.camera = co
    return co


def look(co, pos, target, lens=30):
    co.location = Vector(pos); co.data.lens = lens
    d = Vector(target) - Vector(pos)
    co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def render_setup(w=576, h=1024, samples=20):
    S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = samples
    S.cycles.use_denoising = True
    try:
        S.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    S.cycles.max_bounces = 3; S.cycles.diffuse_bounces = 2; S.cycles.glossy_bounces = 1; S.cycles.transmission_bounces = 0
    S.cycles.use_light_tree = True
    S.render.resolution_x, S.render.resolution_y = w, h; S.render.resolution_percentage = 100
    S.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in S.view_settings.bl_rna.properties["view_transform"].enum_items] else "Filmic"
    try:
        S.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    S.view_settings.exposure = -0.35
    S.render.image_settings.file_format = "JPEG"; S.render.image_settings.quality = 92
