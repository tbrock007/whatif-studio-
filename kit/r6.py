"""R6: blocky game-avatar characters (the "In this town" look). Box torso, box arms and legs that swing from the
shoulder / hip with no elbows or knees, a rounded cylinder head with a painted face decal, clothes painted on.
Same skeleton names + pose() as world.Person so the kit's moves work (elbow and knee angles are ignored).

R6(name, height=1.8, outfit=dict(...), look=dict(...), faces=(...))
  outfit: shirt, pants, shoes, sleeves ("short"|"long"|"none"), logo (text on chest), number (jersey number),
          jersey (bool: number front + back), pads (bool: lineman shoulder pads), hood (bool: hoodie pocket)
  look:   skin, hair (color), hair_style (messy|bowl|bun|long|bald|cap|beanie|helmet|bald_ring), hat (color),
          build (width mult: 1 normal, 1.6 = 320 lb lineman), belly (bool), kid (bool: big head small body)
Faces are images painted on the head (see FACES). set_face(ex) swaps them."""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix
import world as WD
from world import empty, settle, _PENDING, text3d
from brand import smat

ST = "slab"
YELLOW = (0.96, 0.8, 0.1)
_tex_dir = os.environ.get("R6_TEX", os.path.join(os.path.dirname(os.path.abspath(__file__)), "r6tex"))

FACES = ("smile", "happy", "grin", "sleepy", "shocked", "angry", "smug", "sweat", "cry", "huff", "wink", "dead", "flat", "scream", "freaky")


def _face_image(ex, skin, W=2048, H=512):
    """full 360 deg wrap of the head; the front of the face sits at u = 0.5"""
    fn = f"{_tex_dir}/{ex}{W}_{'%02x%02x%02x' % tuple(int(c * 255) for c in _srgb(skin))}.png"
    if os.path.exists(fn):
        return fn
    from PIL import Image, ImageDraw
    os.makedirs(_tex_dir, exist_ok=True)
    S2 = 2
    im = Image.new("RGB", (W * S2, H * S2), tuple(int(c * 255) for c in _srgb(skin)))
    d = ImageDraw.Draw(im)
    cx, cy = W * S2 // 2, int(H * S2 * 0.47)
    u = H * S2 / 256.0 * 1.25              # face units: the head front is ~ 230 px wide at 1024 wrap
    K = (20, 20, 22)
    ex_x = 34 * u; ey = cy - 18 * u

    def oval(x, y, rx, ry, f=K):
        d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=f)

    def arc(x, y, rx, ry, a0, a1, w=6):
        d.arc((x - rx, y - ry, x + rx, y + ry), a0, a1, fill=K, width=int(w * u))

    def brows(tilt, lift=0.0):
        for sx in (-1, 1):
            x0, x1 = cx + sx * 18 * u, cx + sx * 52 * u
            y0, y1 = ey - 30 * u - lift * u + tilt * u, ey - 30 * u - lift * u - tilt * u * 0.3
            d.line((x0, y0, x1, y1), fill=K, width=int(7 * u))

    mouth_y = cy + 30 * u
    if ex in ("smile", "sweat", "huff", "wink", "freaky"):
        if ex == "wink":
            oval(cx - ex_x, ey, 7 * u, 13 * u); arc(cx + ex_x, ey + 4 * u, 13 * u, 9 * u, 200, 340)
        elif ex == "freaky":
            for sx in (-1, 1):
                arc(cx + sx * ex_x, ey + 6 * u, 14 * u, 8 * u, 190, 350)   # half-lidded
                d.line((cx + sx * ex_x - 15 * u, ey + 2 * u, cx + sx * ex_x + 15 * u, ey + 2 * u), fill=K, width=int(6 * u))
            brows(-6, 4)
        else:
            oval(cx - ex_x, ey, 7 * u, 13 * u); oval(cx + ex_x, ey, 7 * u, 13 * u)
        if ex == "freaky":
            arc(cx + 6 * u, mouth_y - 22 * u, 36 * u, 26 * u, 20, 150, 6)
            oval(cx + 26 * u, mouth_y + 6 * u, 9 * u, 11 * u, (220, 70, 90))            # tongue out the corner
        else:
            arc(cx, mouth_y - 24 * u, 42 * u, 30 * u, 25, 155, 6)
        if ex == "sweat":
            d.polygon([(cx + 70 * u, ey - 26 * u), (cx + 62 * u, ey - 6 * u), (cx + 78 * u, ey - 6 * u)], fill=(120, 200, 255))
            oval(cx + 70 * u, ey - 4 * u, 8 * u, 8 * u, (120, 200, 255))
        if ex == "huff":
            for sx in (-1, 1):
                oval(cx + sx * 46 * u, cy + 8 * u, 12 * u, 6 * u, (240, 120, 110))     # flushed cheeks
    elif ex == "happy":
        for sx in (-1, 1):
            arc(cx + sx * ex_x, ey + 8 * u, 14 * u, 12 * u, 200, 340)
        d.chord((cx - 36 * u, mouth_y - 26 * u, cx + 36 * u, mouth_y + 16 * u), 0, 180, fill=K)
        d.chord((cx - 20 * u, mouth_y - 4 * u, cx + 20 * u, mouth_y + 14 * u), 0, 180, fill=(220, 70, 90))
    elif ex == "grin":
        oval(cx - ex_x, ey, 7 * u, 13 * u); oval(cx + ex_x, ey, 7 * u, 13 * u)
        d.chord((cx - 44 * u, mouth_y - 30 * u, cx + 44 * u, mouth_y + 18 * u), 0, 180, fill=K)
        d.rectangle((cx - 34 * u, mouth_y - 6 * u, cx + 34 * u, mouth_y), fill=(250, 250, 250))
    elif ex == "sleepy":
        for sx in (-1, 1):
            arc(cx + sx * ex_x, ey - 2 * u, 14 * u, 9 * u, 20, 160)
        d.line((cx - 10 * u, mouth_y - 4 * u, cx + 10 * u, mouth_y - 4 * u), fill=K, width=int(5 * u))
    elif ex in ("shocked", "scream"):
        for sx in (-1, 1):
            oval(cx + sx * ex_x, ey - 2 * u, 15 * u, 17 * u, (250, 250, 250)); oval(cx + sx * ex_x, ey - 2 * u, 6 * u, 6 * u)
        brows(-6, 8)
        if ex == "shocked":
            oval(cx, mouth_y, 13 * u, 17 * u)
        else:
            oval(cx, mouth_y + 2 * u, 26 * u, 24 * u); oval(cx, mouth_y + 12 * u, 14 * u, 9 * u, (220, 70, 90))
    elif ex == "angry":
        oval(cx - ex_x, ey, 8 * u, 10 * u); oval(cx + ex_x, ey, 8 * u, 10 * u)
        brows(10, -6)
        arc(cx, mouth_y + 14 * u, 30 * u, 16 * u, 200, 340, 6)
    elif ex == "smug":
        for sx in (-1, 1):
            d.chord((cx + sx * ex_x - 15 * u, ey - 10 * u, cx + sx * ex_x + 15 * u, ey + 16 * u), 0, 180, fill=K)
        brows(-4, 2)
        arc(cx + 10 * u, mouth_y - 16 * u, 30 * u, 18 * u, 20, 120, 6)
    elif ex == "cry":
        for sx in (-1, 1):
            arc(cx + sx * ex_x, ey - 2 * u, 14 * u, 9 * u, 20, 160)
            d.rectangle((cx + sx * ex_x - 5 * u, ey + 4 * u, cx + sx * ex_x + 5 * u, ey + 60 * u), fill=(110, 190, 255))
        arc(cx, mouth_y + 14 * u, 26 * u, 16 * u, 200, 340, 6)
    elif ex == "dead":
        for sx in (-1, 1):
            x = cx + sx * ex_x
            d.line((x - 12 * u, ey - 12 * u, x + 12 * u, ey + 12 * u), fill=K, width=int(6 * u))
            d.line((x - 12 * u, ey + 12 * u, x + 12 * u, ey - 12 * u), fill=K, width=int(6 * u))
        d.line((cx - 18 * u, mouth_y, cx + 18 * u, mouth_y), fill=K, width=int(5 * u))
    elif ex == "flat":
        oval(cx - ex_x, ey, 7 * u, 13 * u); oval(cx + ex_x, ey, 7 * u, 13 * u)
        d.line((cx - 22 * u, mouth_y, cx + 22 * u, mouth_y), fill=K, width=int(6 * u))
    im = im.resize((W, H), Image.LANCZOS)
    im.save(fn)
    return fn


def _srgb(c):
    return tuple((1.055 * (x ** (1 / 2.4)) - 0.055) if x > 0.0031308 else 12.92 * x for x in c[:3])


def _face_mat(ex, skin):
    fn = _face_image(ex, skin)
    key = os.path.basename(fn)
    if key in bpy.data.materials:
        return bpy.data.materials[key]
    m = bpy.data.materials.new(key); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(fn, check_existing=True)
    tx.interpolation = "Linear"
    nt.links.new(tx.outputs["Color"], p.inputs["Base Color"]); nt.nodes.active = tx
    p.inputs["Roughness"].default_value = 0.6
    m.diffuse_color = (*skin, 1)
    return m


def rbox(name, size, loc, m, parent, bev=0.06, seg=2):
    """box with softly rounded edges (the plastic part look)"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); WD.S.collection.objects.link(o)
    o.data.materials.append(m); o.parent = parent; o.location = loc
    if bev:
        b = o.modifiers.new("b", "BEVEL"); b.width = min(bev, min(size) * 0.45); b.segments = seg; b.limit_method = "NONE"
        o.modifiers.new("n", "WEIGHTED_NORMAL").keep_sharp = True
    for p in me.polygons:
        p.use_smooth = True
    return o


def head_mesh(name, r, h, m, parent, loc, seg=32):
    """classic head: a cylinder with rounded top and bottom, UV wrapped 360 deg with the face at the front (+Y)"""
    bm = bmesh.new()
    rings = []
    # profile (radius, z): rounded caps
    prof = []
    rc = r * 0.42
    for i in range(7):
        a = -math.pi / 2 + (math.pi / 2) * i / 6
        prof.append((r - rc + rc * math.cos(a), -h / 2 + rc + rc * math.sin(a)))
    for i in range(7):
        a = (math.pi / 2) * i / 6
        prof.append((r - rc + rc * math.cos(a), h / 2 - rc + rc * math.sin(a)))
    prof = [(0.0001, -h / 2)] + prof + [(0.0001, h / 2)]
    for pr, pz in prof:
        ring = []
        for j in range(seg + 1):
            a = 2 * math.pi * j / seg                     # a=0 at the back, a=pi at the front (+Y)
            ring.append(bm.verts.new((pr * math.sin(a), -pr * math.cos(a), pz)))
        rings.append(ring)
    uv = bm.loops.layers.uv.new()
    zs = [pz for _, pz in prof]
    for k in range(len(rings) - 1):
        for j in range(seg):
            f = bm.faces.new((rings[k][j], rings[k][j + 1], rings[k + 1][j + 1], rings[k + 1][j]))
            for lp, (kk, jj) in zip(f.loops, ((k, j), (k, j + 1), (k + 1, j + 1), (k + 1, j))):
                lp[uv].uv = (jj / seg, (zs[kk] + h / 2) / h)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me); WD.S.collection.objects.link(o)
    o.data.materials.append(m); o.parent = parent; o.location = loc
    return o


class R6(WD.Person):
    def __init__(self, name, height=1.8, outfit=None, look=None, faces=("smile",)):
        of = outfit or {}; lk = look or {}
        kid = lk.get("kid", False)
        st = height / (5.2 if not kid else 4.3)          # metres per stud
        self.s = height / 1.8; self.st = st; self.style = "r6"; self.kevin = False
        b = lk.get("build", 1.0)
        SKc = lk.get("skin", YELLOW)
        SK = smat("r6sk" + str(SKc), SKc, ST)
        SH = smat("r6sh" + str(of.get("shirt")), of.get("shirt", (0.9, 0.35, 0.05)), ST)
        PA = smat("r6pa" + str(of.get("pants")), of.get("pants", (0.12, 0.2, 0.42)), ST)
        SHO = smat("r6so" + str(of.get("shoes")), of.get("shoes", (0.95, 0.95, 0.95)), ST)
        legL = 2.0 * st if not kid else 1.3 * st
        torH = 2.0 * st if not kid else 1.5 * st
        torW = 2.0 * st * b; torD = 1.0 * st * (1 + (b - 1) * 0.8)
        limbW = 1.0 * st * (1 + (b - 1) * 0.55); limbD = 1.0 * st * (1 + (b - 1) * 0.6)
        armL = torH
        self.base_h = legL
        self.root = empty(name)
        self.hips = empty(name + "_hips", (0, 0, legL), self.root)
        self.torso = empty(name + "_torso", (0, 0, 0), self.hips)
        self.dims = dict(torW=torW, torD=torD, torH=torH, legL=legL, limbW=limbW)
        # ---- torso
        rbox(name + "_tor", (torW, torD, torH), (0, 0, torH / 2), SH, self.torso, bev=0.08 * st)
        if lk.get("belly"):
            rbox(name + "_belly", (torW * 0.8, torD * 0.5, torH * 0.55), (0, torD * 0.42, torH * 0.36), SH, self.torso, bev=0.25 * st)
        if of.get("hood"):
            pk = smat("r6pk" + str(of.get("shirt")), tuple(c * 0.8 for c in of.get("shirt", (0.9, 0.35, 0.05))), ST)
            rbox(name + "_pocket", (torW * 0.55, 0.04 * st, torH * 0.22), (0, torD / 2 + 0.01 * st, torH * 0.2), pk, self.torso, bev=0.02 * st)
        if of.get("pads"):
            for sx in (-1, 1):
                rbox(name + "_pad", (torW * 0.42, torD * 1.25, 0.45 * st), (sx * torW * 0.33, 0, torH + 0.1 * st), SH, self.torso, bev=0.18 * st)
        TX = smat("r6tx" + str(of.get("trim")), of.get("trim", (0.97, 0.97, 0.97)), ST)
        if of.get("logo"):
            text3d(of["logo"], 0.3 * st, TX, self.torso, (-torW * 0.18, torD / 2 + 0.012 * st, torH * 0.72), (math.pi / 2, 0, math.pi))
        if of.get("number") is not None:
            fy_ = (torD * 0.42 + torD * 0.25 + 0.012 * st) if lk.get("belly") else (torD / 2 + 0.012 * st)
            text3d(str(of["number"]), 0.8 * st, TX, self.torso, (0, fy_, torH * (0.42 if lk.get("belly") else 0.5)), (math.pi / 2, 0, math.pi))
            text3d(str(of["number"]), 0.9 * st, TX, self.torso, (0, -(torD / 2 + 0.012 * st), torH * 0.5), (math.pi / 2, 0, 0))
        # ---- head
        hr = 0.62 * st * (1.0 if not kid else 1.15); hh = 1.2 * st * (1.0 if not kid else 1.15)
        self.neck = empty(name + "_neck", (0, 0, torH), self.torso)
        self.SKc = SKc
        self.head = head_mesh(name + "_head", hr, hh, _face_mat(faces[0], SKc), self.neck, (0, 0, hh / 2 + 0.02 * st))
        self.hr, self.hh = hr, hh
        self._build_hair(name, lk, hr, hh, st)
        # ---- arms (pivot near the top, at the shoulder)
        self.limbs = {}
        sleeves = of.get("sleeves", "short")
        for side, sx in (("L", -1), ("R", 1)):
            sh = empty(f"{name}_arm{side}", (sx * (torW / 2 + limbW / 2 + 0.01 * st), 0, torH - 0.5 * st), self.torso)
            top = 0.5 * st
            if sleeves == "long":
                rbox(name + "_sl", (limbW, limbD, armL - 0.35 * st), (0, 0, top - (armL - 0.35 * st) / 2), SH, sh, bev=0.07 * st)
                rbox(name + "_hd", (limbW * 0.98, limbD * 0.98, 0.37 * st), (0, 0, top - armL + 0.18 * st), SK, sh, bev=0.07 * st)
            elif sleeves == "none":
                rbox(name + "_ar", (limbW, limbD, armL), (0, 0, top - armL / 2), SK, sh, bev=0.07 * st)
            else:
                sl = 0.75 * st
                rbox(name + "_sl", (limbW * 1.02, limbD * 1.02, sl), (0, 0, top - sl / 2), SH, sh, bev=0.07 * st)
                rbox(name + "_ar", (limbW, limbD, armL - sl + 0.02 * st), (0, 0, top - sl - (armL - sl) / 2 + 0.01 * st), SK, sh, bev=0.07 * st)
            el = empty(f"{name}_el{side}", (0, 0, top - armL * 0.5), sh)
            hand = empty(f"{name}_hand{side}", (0, 0, top - armL * 0.92), sh)
            # ---- leg (pivot at the hip)
            hp = empty(f"{name}_leg{side}", (sx * torW / 4 * (1 if b <= 1 else 1.0), 0, 0), self.hips)
            lw = torW / 2 - 0.01 * st
            shoe = 0.32 * st
            rbox(name + "_lg", (lw, limbD, legL - shoe + 0.02 * st), (0, 0, -(legL - shoe) / 2), PA, hp, bev=0.07 * st)
            rbox(name + "_sho", (lw * 1.01, limbD * 1.04, shoe), (0, 0.01 * st, -legL + shoe / 2), SHO, hp, bev=0.07 * st)
            kn = empty(f"{name}_kn{side}", (0, 0, 0), hp)
            self.limbs[side] = dict(sh=sh, el=el, hand=hand, hp=hp, kn=kn)
        self.foot_off = (0.0, -legL / self.s)
        self.faces = {ex: _face_mat(ex, SKc) for ex in faces}
        self.cur_face = faces[0]

    def _build_hair(self, name, lk, hr, hh, st):
        hs = lk.get("hair_style", "messy" if lk.get("hair") else "bald")
        HC = lk.get("hair", (0.08, 0.06, 0.05))
        HM = smat("r6h" + str(HC), HC, ST)
        top = hh + 0.02 * st
        if hs == "bald":
            return
        if hs in ("messy", "bowl", "long", "bun", "bald_ring"):
            if hs != "bald_ring":
                rbox(name + "_hair", (hr * 2.12, hr * 2.12, hh * 0.38), (0, -0.02 * st, top - hh * 0.12), HM, self.neck, bev=hr * 0.35, seg=3)
            if hs == "messy":     # chunky tufts on top, swept forward
                for i, (x, y, z, rx, rz) in enumerate([(-0.3, 0.25, 0.1, 25, 10), (0.05, 0.35, 0.14, 30, -8), (0.38, 0.2, 0.08, 22, 15),
                                                     (-0.2, -0.2, 0.12, -10, 5), (0.25, -0.15, 0.1, -12, -12)]):
                    t = rbox(name + "_tuft", (0.45 * st, 0.5 * st, 0.28 * st), (x * st, y * st, top + z * st), HM, self.neck, bev=0.1 * st)
                    t.rotation_euler = (math.radians(rx), 0, math.radians(rz))
            if hs in ("bowl", "long", "bun"):   # sides + back come down
                rbox(name + "_hback", (hr * 2.1, hr * 0.5, hh * (0.6 if hs == "bowl" else 1.05)), (0, -hr * 0.82, top - hh * (0.3 if hs == "bowl" else 0.5)), HM, self.neck, bev=0.12 * st)
                for sx in (-1, 1):
                    rbox(name + "_hside", (hr * 0.3, hr * 1.5, hh * (0.45 if hs == "bowl" else 0.8)), (sx * hr * 0.92, -hr * 0.2, top - hh * (0.25 if hs == "bowl" else 0.42)), HM, self.neck, bev=0.08 * st)
            if hs == "bun":
                rbox(name + "_bun", (0.6 * st, 0.6 * st, 0.5 * st), (0, -0.1 * st, top + 0.3 * st), HM, self.neck, bev=0.22 * st)
            if hs == "bald_ring":
                for sx in (-1, 1):
                    rbox(name + "_hside", (hr * 0.25, hr * 1.4, hh * 0.35), (sx * hr * 0.95, -hr * 0.2, top - hh * 0.45), HM, self.neck, bev=0.08 * st)
                rbox(name + "_hback", (hr * 2.0, hr * 0.3, hh * 0.35), (0, -hr * 0.92, top - hh * 0.45), HM, self.neck, bev=0.08 * st)
        if hs in ("cap", "beanie"):
            HAT = smat("r6hat" + str(lk.get("hat")), lk.get("hat", (0.8, 0.1, 0.1)), ST)
            rbox(name + "_hat", (hr * 2.1, hr * 2.1, hh * 0.42), (0, 0, top - hh * 0.15), HAT, self.neck, bev=hr * 0.4, seg=3)
            if hs == "cap":
                rbox(name + "_brim", (hr * 1.5, hr * 1.1, 0.06 * st), (0, hr * 1.2, top - hh * 0.3), HAT, self.neck, bev=0.03 * st)
            else:
                rbox(name + "_pom", (0.32 * st, 0.32 * st, 0.32 * st), (0, 0, top + 0.12 * st), smat("r6pom", (0.97, 0.97, 0.97), ST), self.neck, bev=0.14 * st)
        if hs == "helmet":
            HAT = smat("r6hel" + str(lk.get("hat")), lk.get("hat", (0.7, 0.1, 0.1)), ST)
            rbox(name + "_helm", (hr * 2.3, hr * 2.3, hh * 1.0), (0, -0.05 * st, top - hh * 0.42), HAT, self.neck, bev=hr * 0.55, seg=4)
            FM = smat("r6fm", (0.85, 0.85, 0.88), ST)
            for z in (0.28, 0.48):
                rbox(name + "_bar", (hr * 1.7, 0.08 * st, 0.07 * st), (0, hr * 1.2, z * hh), FM, self.neck, bev=0.02 * st)
            # the helmet hides the face top: shift the head so the face decal reads through the cage
        if hs == "priest":
            pass

    def set_face(self, ex):
        if ex == getattr(self, "cur_face", None):
            return
        m = self.faces.get(ex) or _face_mat(ex, self.SKc)
        self.head.data.materials[0] = m; self.cur_face = ex

    def pose(self, x, y, face=0.0, z=0.0, legL=0, legR=0, knL=0, knR=0, armL=(0, 0), armR=(0, 0), elL=0, elR=0,
             lean=0, head=0, crouch=0.0, twL=0, twR=0):
        """R6 has no elbows or knees: those angles are ignored. crouch lowers the hips (use with legs swung forward)."""
        r = math.radians
        self.root.location = (x, y, 0)
        self.root.rotation_euler = (0, 0, r(-face))
        self.hips.location = (0, 0, self.base_h - crouch * self.s + z)
        self.torso.rotation_euler = (r(-lean), 0, 0)
        self.neck.rotation_euler = (r(-head), 0, 0)
        L, R = self.limbs["L"], self.limbs["R"]
        L["hp"].rotation_euler = (r(-legL), 0, 0); R["hp"].rotation_euler = (r(-legR), 0, 0)
        L["sh"].rotation_euler = (r(armL[0]), r(armL[1]), r(-twL))
        R["sh"].rotation_euler = (r(armR[0]), r(-armR[1]), r(twR))
        self._z = z
        _PENDING[id(self)] = self


def r6_walk(p, x, y, face, t, speed=1.0, amp=32, arms=True, **kw):
    """the stiff R6 walk: legs and arms swing as rigid blocks, opposite phase"""
    w = math.sin(t * 2 * math.pi * 1.6 * speed) * amp
    a = dict(armL=(w * 0.9, 4), armR=(-w * 0.9, 4)) if arms else {}
    a.update(kw)
    p.pose(x, y, face, legL=-w, legR=w, **a)
