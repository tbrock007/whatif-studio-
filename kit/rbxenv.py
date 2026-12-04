"""Textured materials for sets in the blocky game look: a tileable grey pattern (PIL) multiplied by a colour and
box-projected in object space, so batched meshes need no UVs. tmat(kind, colour, scale) -> material.
kinds: siding, shingle, wood, grass, concrete, brick, carpet, asphalt, plaster, tile, plastic (no pattern)."""
import bpy, os, random
try:
    from PIL import Image, ImageDraw, ImageFilter
except ImportError:
    Image = ImageDraw = ImageFilter = None

DIR = os.environ.get("R6_TEX", os.path.join(os.path.dirname(os.path.abspath(__file__)), "r6tex")) + "/env"
_M = {}


def _tile(kind):
    fn = f"{DIR}/{kind}_v3.png"
    if os.path.exists(fn):
        return fn
    os.makedirs(DIR, exist_ok=True)
    N = 512; R = random.Random(kind)
    im = Image.new("L", (N, N), 210); d = ImageDraw.Draw(im)
    if kind == "siding":                     # horizontal boards, shadow under each lap
        for y in range(0, N, 64):
            for k in range(64):
                d.line((0, y + k, N, y + k), fill=int(225 - 40 * (k / 64) ** 3))
            d.line((0, y + 62, N, y + 62), fill=120, width=3)
    elif kind == "shingle":
        for r, y in enumerate(range(0, N, 64)):
            off = 32 * (r % 2)
            for x in range(-64, N, 64):
                v = R.randint(160, 215)
                d.rectangle((x + off, y, x + off + 60, y + 60), fill=v)
                d.line((x + off, y + 60, x + off + 62, y + 60), fill=80, width=4)
    elif kind == "wood":
        for r, y in enumerate(range(0, N, 64)):
            off = R.randint(0, N)
            for x in range(-N, N, 256):
                v = R.randint(170, 225)
                d.rectangle((x + off, y, x + off + 254, y + 61), fill=v)
                for g in range(6):
                    gy = y + R.randint(4, 58)
                    d.line((x + off, gy, x + off + 254, gy + R.randint(-3, 3)), fill=v - 18, width=2)
                d.line((x + off + 254, y, x + off + 254, y + 62), fill=90, width=3)
            d.line((0, y + 62, N, y + 62), fill=95, width=3)
    elif kind == "brick":
        for r, y in enumerate(range(0, N, 48)):
            off = 64 * (r % 2)
            for x in range(-128, N, 128):
                d.rectangle((x + off + 3, y + 3, x + off + 124, y + 44), fill=R.randint(170, 215))
        im = im.point(lambda v: v if v > 0 else 0)
    elif kind in ("grass", "concrete", "asphalt", "carpet", "plaster"):
        amp = dict(grass=60, concrete=10, asphalt=30, carpet=22, plaster=6)[kind]
        n = Image.effect_noise((N, N), amp)
        big = Image.effect_noise((N // 16, N // 16), amp).resize((N, N), Image.BICUBIC)
        im = Image.blend(n, big, 0.65).point(lambda v: int(190 + (v - 128) * 0.35))
        if kind == "grass":
            d = ImageDraw.Draw(im)
            for _ in range(900):
                x, y = R.randint(0, N), R.randint(0, N)
                d.line((x, y, x + R.randint(-3, 3), y - R.randint(6, 14)), fill=R.choice([110, 230]), width=2)
        if kind == "concrete":
            d = ImageDraw.Draw(im)
            d.line((0, N - 2, N, N - 2), fill=110, width=4); d.line((N - 2, 0, N - 2, N), fill=110, width=4)
    elif kind == "tile":
        for y in range(0, N, 128):
            for x in range(0, N, 128):
                d.rectangle((x + 3, y + 3, x + 124, y + 124), fill=R.randint(200, 228))
        im = Image.composite(im, Image.new("L", (N, N), 140), im.point(lambda v: 255 if v > 150 else 0))
    else:
        im = Image.new("L", (N, N), 210)
    if kind not in ("grass",):
        im = im.filter(ImageFilter.GaussianBlur(1.0))
    im = im.point(lambda v: int(min(255, v * 255 / 225)))
    im.save(fn); return fn


def tmat(kind, color, scale=1.0, rough=0.7, name=None):
    key = (kind, tuple(round(c, 3) for c in color), scale)
    if key in _M:
        return _M[key]
    m = bpy.data.materials.new(name or f"{kind}_{len(_M)}"); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = rough
    m.diffuse_color = (*color, 1)
    if kind != "plastic":
        tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1 / scale, 1 / scale, 1 / scale)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(_tile(kind), check_existing=True)
        tx.image.colorspace_settings.name = "Non-Color"
        tx.projection = "BOX"; tx.projection_blend = 0.2
        nt.links.new(mp.outputs["Vector"], tx.inputs["Vector"])
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
        ins = [i for i in mix.inputs if i.type == "RGBA"]; outs = [o for o in mix.outputs if o.type == "RGBA"]
        mix.inputs[0].default_value = 1.0
        ins[0].default_value = (*color, 1)
        nt.links.new(tx.outputs["Color"], ins[1])
        nt.links.new(outs[0], p.inputs["Base Color"])
    else:
        p.inputs["Base Color"].default_value = (*color, 1)
    _M[key] = m
    return m
