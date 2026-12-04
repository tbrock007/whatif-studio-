"""R6B: blocky avatars that read as the real game avatars. Standard proportions for everybody (torso 2x1x2, limbs
1x1x2, classic round head), clothing painted on as textures (kit/rbxpaint.py), mesh hair and accessories.
Size differences come from scale and accessories (a lineman is a bigger standard avatar wearing a jersey and pads),
never from blob bodies.

R6B(name, height=1.8, top=dict(style, color, logo, number, trim, sleeve, extra), bottom=dict(style, color, shoes),
    hair=dict(style, color), skin=YELLOW, acc=("pads", "helmet:<colour>", "cap:<colour>", ...), faces=(...))
Same skeleton / pose() as r6.R6."""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix, Euler
import world as WD
from world import empty, settle, _PENDING
from brand import smat
from r6 import head_mesh, _face_mat, YELLOW, R6
import rbxpaint as RP

_MATS = {}


def tex_mat(path, rough=0.55):
    if path in _MATS:
        return _MATS[path]
    m = bpy.data.materials.new("tx_" + os.path.basename(path)); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(path, check_existing=True); tx.interpolation = "Linear"
    nt.links.new(tx.outputs["Color"], p.inputs["Base Color"]); nt.nodes.active = tx
    p.inputs["Roughness"].default_value = rough
    try:
        p.inputs["Specular IOR Level"].default_value = 0.35
    except Exception:
        pass
    _MATS[path] = m
    return m


def uvbox(name, w, d, h, st, loc, img, parent, bev=0.045):
    """box (studs w x d x h, st metres per stud) with each face UV-mapped into its template cell"""
    cells = RP.uv_cells(w, d, h)
    W, D, H = w * st, d * st, h * st
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= W; v.co.y *= D; v.co.z *= H
    uv = bm.loops.layers.uv.new()
    for f in bm.faces:
        n = f.normal
        if n.y > 0.5:
            k = "front"; fu = lambda c: (-c.x + W / 2) / W; fv = lambda c: (c.z + H / 2) / H
        elif n.y < -0.5:
            k = "back"; fu = lambda c: (c.x + W / 2) / W; fv = lambda c: (c.z + H / 2) / H
        elif n.x < -0.5:
            k = "left"; fu = lambda c: (-c.y + D / 2) / D; fv = lambda c: (c.z + H / 2) / H
        elif n.x > 0.5:
            k = "right"; fu = lambda c: (c.y + D / 2) / D; fv = lambda c: (c.z + H / 2) / H
        elif n.z > 0.5:
            k = "top"; fu = lambda c: (c.x + W / 2) / W; fv = lambda c: (c.y + D / 2) / D
        else:
            k = "bottom"; fu = lambda c: (c.x + W / 2) / W; fv = lambda c: (-c.y + D / 2) / D
        u0, v0, du, dv = cells[k]
        for lp in f.loops:
            c = lp.vert.co
            lp[uv].uv = (u0 + max(0.002, min(0.998, fu(c))) * du, v0 + max(0.002, min(0.998, fv(c))) * dv)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); WD.S.collection.objects.link(o)
    o.data.materials.append(tex_mat(img)); o.parent = parent; o.location = loc
    if bev:
        b = o.modifiers.new("b", "BEVEL"); b.width = bev * st; b.segments = 3; b.limit_method = "NONE"
        b.harden_normals = False
    for p in me.polygons:
        p.use_smooth = True
    o.modifiers.new("n", "WEIGHTED_NORMAL").keep_sharp = True
    return o


def _mesh(name, bm, m, parent, loc=(0, 0, 0), smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    o = bpy.data.objects.new(name, me); WD.S.collection.objects.link(o)
    o.data.materials.append(m); o.parent = parent; o.location = loc
    return o


def hair_mesh(name, style, color, hr, hh, st, parent, top_z):
    """mesh hair sitting on the classic head (radius hr, height hh); parent = neck empty, head bottom at z=0.02*st"""
    HM = smat("hair" + str(color), color, "slab")
    bm = bmesh.new()

    def ell(c, r, rot=(0, 0, 0), sub=2):
        M = Matrix.Translation(Vector(c)) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((*r, 1))
        bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0, matrix=M)

    def spike(base, tip, r):
        b = Vector(base); t_ = Vector(tip); ax = (t_ - b)
        M = Matrix.Translation(b + ax / 2) @ ax.to_track_quat("Z", "Y").to_matrix().to_4x4()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=r, radius2=r * 0.12, depth=ax.length, matrix=M)

    z = top_z
    if style in ("spiky", "messy", "swoop"):
        ell((0, -0.04 * st, z - 0.18 * st), (hr * 1.06, hr * 1.06, 0.42 * st))
        ell((0, -0.25 * st, z - 0.45 * st), (hr * 1.04, hr * 0.85, 0.45 * st))      # back of the head
        import random
        R = random.Random(len(name))
        n = 14 if style != "swoop" else 9
        for i in range(n):
            a = -0.9 * math.pi + (i / (n - 1)) * 1.8 * math.pi
            rr = hr * R.uniform(0.25, 0.75)
            bx, by = math.sin(a) * rr, math.cos(a) * rr * 0.8
            fwd = 0.55 if style != "swoop" else 1.0
            tip = (bx * 1.5 + R.uniform(-0.1, 0.1) * st, by * 1.3 + fwd * 0.35 * st, z + R.uniform(0.25, 0.5) * st)
            spike((bx, by, z - 0.05 * st), tip, R.uniform(0.22, 0.3) * st)
        if style == "swoop":
            ell((hr * 0.15, hr * 0.75, z - 0.2 * st), (hr * 0.9, 0.3 * st, 0.24 * st), (0.4, 0, 0.3))
    elif style in ("bun", "long", "bob"):
        ell((0, -0.03 * st, z - 0.15 * st), (hr * 1.07, hr * 1.07, 0.4 * st))
        L = {"bun": 0.5, "bob": 0.85, "long": 1.5}[style]
        ell((0, -hr * 0.45, z - L * 0.5 * hh), (hr * 1.08, hr * 0.7, L * 0.55 * hh))
        for sx in (-1, 1):
            ell((sx * hr * 0.85, -hr * 0.1, z - L * 0.42 * hh), (hr * 0.32, hr * 0.75, L * 0.48 * hh))
        if style == "bun":
            ell((0, -hr * 0.3, z + 0.18 * st), (0.36 * st, 0.36 * st, 0.32 * st))
    elif style == "curly":
        import random
        R = random.Random(len(name) + 3)
        for i in range(26):
            a = R.uniform(0, 2 * math.pi); e = R.uniform(0.0, 1.2)
            ell((math.sin(a) * hr * math.cos(e * 0.8) * 0.95, math.cos(a) * hr * 0.9 * math.cos(e * 0.8) - 0.05 * st, z - 0.35 * st + math.sin(e) * 0.45 * st),
                (0.3 * st, 0.3 * st, 0.28 * st), sub=1)
    elif style == "bald_ring":
        for sx in (-1, 1):
            ell((sx * hr * 0.92, -hr * 0.2, z - hh * 0.5), (hr * 0.2, hr * 0.7, hh * 0.22))
        ell((0, -hr * 0.9, z - hh * 0.5), (hr * 0.8, hr * 0.2, hh * 0.22))
    elif style == "bald":
        bm.free(); return None
    return _mesh(name + "_hair", bm, HM, parent)


def hat(name, kind, color, hr, hh, st, parent, top_z):
    M_ = smat("hat" + str(color), color, "slab")
    bm = bmesh.new()

    def ell(c, r, sub=3):
        bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0, matrix=Matrix.Translation(Vector(c)) @ Matrix.Diagonal((*r, 1)))
    z = top_z
    if kind == "cap":
        ell((0, 0, z - 0.2 * st), (hr * 1.1, hr * 1.1, 0.5 * st))
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(Vector((0, hr * 1.25, z - 0.32 * st))) @ Matrix.Diagonal((hr * 1.5, hr * 1.0, 0.06 * st, 1)))
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < z - 0.36 * st and v.co.y < hr * 0.7], context="VERTS")
    elif kind == "beanie":
        ell((0, 0, z - 0.15 * st), (hr * 1.1, hr * 1.1, 0.58 * st))
        ell((0, 0, z + 0.42 * st), (0.18 * st, 0.18 * st, 0.18 * st))
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < z - 0.42 * st], context="VERTS")
    elif kind == "helmet":
        ell((0, -0.05 * st, z - hh * 0.4), (hr * 1.28, hr * 1.3, hh * 0.78))
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < z - hh * 0.95 or (v.co.y > hr * 0.55 and v.co.z < z - hh * 0.25)], context="VERTS")
    o = _mesh(name + "_" + kind, bm, M_, parent)
    if kind == "helmet":
        FM = smat("facemask", (0.85, 0.85, 0.88), "slab")
        for zz in (0.3, 0.52):
            bar = bpy.data.objects.new(name + "_bar", bpy.data.meshes.new(name + "_barm")); WD.S.collection.objects.link(bar)
            b2 = bmesh.new(); bmesh.ops.create_cube(b2, size=1.0, matrix=Matrix.Diagonal((hr * 1.9, 0.07 * st, 0.07 * st, 1)))
            b2.to_mesh(bar.data); b2.free(); bar.data.materials.append(FM); bar.parent = parent; bar.location = (0, hr * 1.18, zz * hh + 0.02 * st)
    return o


class R6B(R6):
    def __init__(self, name, height=1.8, top=None, bottom=None, hair=None, skin=YELLOW, acc=(), faces=("smile",), kid=False):
        T = dict(style="tee", color=(0.9, 0.35, 0.05), sleeve="short"); T.update(top or {})
        Bt = dict(style="jeans", color=(0.12, 0.22, 0.48), shoes=(0.96, 0.96, 0.96)); Bt.update(bottom or {})
        Hr = dict(style="spiky", color=(0.06, 0.05, 0.05)); Hr.update(hair or {})
        st = height / (5.25 if not kid else 4.2)
        self.s = height / 1.8; self.st = st; self.style = "r6"; self.kevin = False
        SKc = skin; self.SKc = SKc
        legL = 2.0 * st if not kid else 1.4 * st
        torH = 2.0 * st if not kid else 1.6 * st
        self.base_h = legL
        self.root = empty(name)
        self.hips = empty(name + "_hips", (0, 0, legL), self.root)
        self.torso = empty(name + "_torso", (0, 0, 0), self.hips)
        self.dims = dict(torW=2 * st, torD=st, torH=torH, legL=legL, limbW=st)
        th = torH / st
        timg = RP.paint_torso(T["style"], T["color"], 2.0, 1.0, th, T.get("logo"), T.get("number"), T.get("trim", (0.97, 0.97, 0.97)), len(name), T.get("extra"))
        uvbox(name + "_tor", 2.0, 1.0, th, st, (0, 0, torH / 2), timg, self.torso)
        hr = 0.63 * st * (1.0 if not kid else 1.12); hh = 1.25 * st * (1.0 if not kid else 1.12)
        self.neck = empty(name + "_neck", (0, 0, torH), self.torso)
        self.head = head_mesh(name + "_head", hr, hh, _face_mat(faces[0], SKc), self.neck, (0, 0, hh / 2 + 0.02 * st))
        self.hr, self.hh = hr, hh
        top_z = hh + 0.02 * st
        hats = [a for a in acc if a.split(":")[0] in ("cap", "beanie", "helmet")]
        if not any(a.startswith("helmet") for a in acc):
            hair_mesh(name, Hr["style"] if not any(a.startswith(("cap", "beanie")) for a in acc) or Hr["style"] in ("long", "bob", "bun") else "bald",
                      Hr["color"], hr, hh, st, self.neck, top_z)
        for a in hats:
            k, _, c = a.partition(":")
            col = tuple(float(v) for v in c.split(",")) if c else (0.8, 0.1, 0.1)
            hat(name, k, col, hr, hh, st, self.neck, top_z)
        self.limbs = {}
        aimg = RP.paint_arm(T["style"], T["color"], SKc, 1.0, 1.0, th, T.get("sleeve", "short"), True, len(name))
        for side, sx in (("L", -1), ("R", 1)):
            sh = empty(f"{name}_arm{side}", (sx * 1.5 * st, 0, torH - 0.5 * st), self.torso)
            uvbox(name + "_arm" + side, 1.0, 1.0, th, st, (0, 0, 0.5 * st - torH / 2), aimg, sh)
            el = empty(f"{name}_el{side}", (0, 0, 0.5 * st - torH * 0.5), sh)
            hand = empty(f"{name}_hand{side}", (0, 0, 0.5 * st - torH * 0.92), sh)
            hp = empty(f"{name}_leg{side}", (sx * 0.5 * st, 0, 0), self.hips)
            limg = RP.paint_leg(Bt["style"], Bt["color"], Bt["shoes"], 1.0, 1.0, legL / st, sx, len(name), SKc)
            uvbox(name + "_leg" + side, 0.99, 1.0, legL / st, st, (0, 0, -legL / 2), limg, hp)
            kn = empty(f"{name}_kn{side}", (0, 0, 0), hp)
            self.limbs[side] = dict(sh=sh, el=el, hand=hand, hp=hp, kn=kn)
        if "pads" in acc:     # shoulder pads ride on the torso, just above the arms
            PM = smat("pads" + str(T["color"]), T["color"], "slab")
            bm = bmesh.new()
            for sx in (-1, 1):
                bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0, matrix=Matrix.Translation(Vector((sx * 1.15 * st, 0, torH - 0.05 * st))) @ Matrix.Diagonal((1.05 * st, 0.8 * st, 0.4 * st, 1)))
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < torH - 0.22 * st], context="VERTS")
            _mesh(name + "_pads", bm, PM, self.torso)
        self.foot_off = (0.0, -legL / self.s)
        self.faces = {ex: _face_mat(ex, SKc) for ex in faces}
        self.cur_face = faces[0]
