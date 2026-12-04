"""Painted clothing for the blocky avatars, laid out like a shirt / pants template: every body part is one box whose
six faces map into one image. Layout per part (P px per stud):
  row 0 (height h): front | back | left | right      row 1 (height d): top | bottom
paint_torso / paint_arm / paint_leg return the path of a cached PNG. Pure PIL, run once at build (cached on disk)."""
import os, hashlib, json, random
try:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
except ImportError:      # render boxes: every texture is already painted and committed
    Image = ImageDraw = ImageFilter = ImageFont = None

DIR = os.environ.get("R6_TEX", os.path.join(os.path.dirname(os.path.abspath(__file__)), "r6tex")) + "/clothes"
P = 192
FONT = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
if not os.path.exists(FONT):
    FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def srgb(c):
    return tuple(int(255 * max(0, min(1, (1.055 * (x ** (1 / 2.4)) - 0.055) if x > 0.0031308 else 12.92 * x))) for x in c[:3])


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


def layout(w, d, h):
    W, D, H = int(w * P), int(d * P), int(h * P)
    cells = dict(front=(0, 0, W, H), back=(W, 0, W, H), left=(2 * W, 0, D, H), right=(2 * W + D, 0, D, H),
                 top=(0, H, W, D), bottom=(W, H, W, D))
    return (2 * W + 2 * D, H + D), cells


def uv_cells(w, d, h):
    """normalised (u0, v0, du, dv) per face for the UV mapper (v from the bottom of the image)"""
    (IW, IH), cells = layout(w, d, h)
    return {k: (x / IW, 1 - (y + ch) / IH, cw / IW, ch / IH) for k, (x, y, cw, ch) in cells.items()}


def _key(*a):
    return hashlib.md5(json.dumps(a, sort_keys=True, default=str).encode()).hexdigest()[:12]


def _fabric(im, box, base, seed, folds=True, grain=6):
    """base colour with soft top-light shading, darker edges and a little cloth grain"""
    x0, y0, cw, ch = box
    R = random.Random(seed)
    d = ImageDraw.Draw(im)
    for yy in range(ch):
        k = 1.05 - 0.1 * (yy / max(1, ch - 1))
        d.line((x0, y0 + yy, x0 + cw - 1, y0 + yy), fill=shade(base, k))
    # side darkening
    ov = Image.new("L", (cw, ch), 0); od = ImageDraw.Draw(ov)
    e = max(4, cw // 10)
    for i in range(e):
        a = int(38 * (1 - i / e) ** 2)
        od.line((i, 0, i, ch), fill=a); od.line((cw - 1 - i, 0, cw - 1 - i, ch), fill=a)
    dark = Image.new("RGB", (cw, ch), shade(base, 0.6))
    reg = im.crop((x0, y0, x0 + cw, y0 + ch)); reg = Image.composite(dark, reg, ov)
    if folds:   # a few soft diagonal fold shadows
        fl = Image.new("L", (cw, ch), 0); fd = ImageDraw.Draw(fl)
        for _ in range(3):
            fx = R.uniform(0.15, 0.85) * cw; fy = R.uniform(0.3, 0.9) * ch
            fd.line((fx - cw * 0.12, fy - ch * 0.08, fx + cw * 0.1, fy + ch * 0.05), fill=70, width=max(3, cw // 25))
        fl = fl.filter(ImageFilter.GaussianBlur(max(3, cw // 18)))
        reg = Image.composite(Image.new("RGB", (cw, ch), shade(base, 0.84)), reg, fl)
    # grain
    gn = Image.effect_noise((cw, ch), grain * 4).point(lambda v: 128 + (v - 128) // 6)
    reg = Image.blend(reg, Image.merge("RGB", (gn, gn, gn)), 0.06)
    im.paste(reg, (x0, y0))


def _text(d, xy, s, size, fill, stroke=0, sfill=(0, 0, 0)):
    f = ImageFont.truetype(FONT, size)
    d.text(xy, s, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=sfill)


def paint_torso(style, color, w=2.0, d=1.0, h=2.0, logo=None, number=None, trim=(0.97, 0.97, 0.97), seed=0, extra=None):
    key = _key("torso5b", style, color, w, d, h, logo, number, trim, seed, extra)
    fn = f"{DIR}/t_{key}.png"
    if os.path.exists(fn):
        return fn
    os.makedirs(DIR, exist_ok=True)
    (IW, IH), C = layout(w, d, h)
    base = srgb(color); tr = srgb(trim)
    im = Image.new("RGB", (IW, IH), base); dr = ImageDraw.Draw(im)
    for k in ("front", "back", "left", "right", "top", "bottom"):
        _fabric(im, C[k], base, seed + len(k) * 7, folds=k in ("front", "back"))
    fx, fy, fw, fh = C["front"]; bx, by, bw, bh = C["back"]
    cx = fx + fw // 2
    if style == "hoodie":
        # hood folded behind the neck, kangaroo pocket, drawstrings, ribbed hem and cuffs
        dk = shade(base, 0.7)
        dr.chord((cx - fw * 0.32, fy - fh * 0.14, cx + fw * 0.32, fy + fh * 0.16), 0, 180, fill=shade(base, 0.82), outline=dk, width=4)
        hb = bx + bw // 2
        dr.rounded_rectangle((hb - bw * 0.34, by, hb + bw * 0.34, by + bh * 0.28), 30, fill=shade(base, 0.88), outline=dk, width=4)
        pk = (cx - fw * 0.3, fy + fh * 0.6, cx + fw * 0.3, fy + fh * 0.86)
        dr.rounded_rectangle(pk, 18, fill=shade(base, 0.9), outline=dk, width=4)
        dr.line((pk[0] + 14, pk[1] + 8, pk[0] + 4, pk[3] - 6), fill=dk, width=4); dr.line((pk[2] - 14, pk[1] + 8, pk[2] - 4, pk[3] - 6), fill=dk, width=4)
        for sx in (-1, 1):
            x = cx + sx * fw * 0.08
            dr.line((x, fy + fh * 0.12, x + sx * 4, fy + fh * 0.36), fill=(245, 245, 245), width=6)
            dr.ellipse((x + sx * 4 - 6, fy + fh * 0.36 - 6, x + sx * 4 + 6, fy + fh * 0.36 + 6), fill=(230, 230, 230))
        for k in ("front", "back", "left", "right"):
            x0, y0, cw, ch = C[k]
            dr.rectangle((x0, y0 + ch * 0.93, x0 + cw, y0 + ch), fill=shade(base, 0.78))
            for xx in range(int(x0), int(x0 + cw), 10):
                dr.line((xx, y0 + ch * 0.93, xx, y0 + ch), fill=shade(base, 0.68), width=2)
        if logo:
            _text(dr, (cx - fw * 0.18, fy + fh * 0.3), logo, int(fh * 0.07), (248, 248, 248))
    elif style in ("tee", "polo", "scrubs", "jersey"):
        dk = shade(base, 0.68)
        if style == "tee":
            dr.chord((cx - fw * 0.2, fy - fh * 0.1, cx + fw * 0.2, fy + fh * 0.1), 0, 180, fill=shade(base, 0.6))
            dr.arc((cx - fw * 0.2, fy - fh * 0.1, cx + fw * 0.2, fy + fh * 0.1), 0, 180, fill=shade(base, 1.15), width=8)
        if style == "polo":
            dr.polygon([(cx - fw * 0.22, fy), (cx, fy + fh * 0.12), (cx - fw * 0.05, fy + fh * 0.18)], fill=shade(base, 1.12))
            dr.polygon([(cx + fw * 0.22, fy), (cx, fy + fh * 0.12), (cx + fw * 0.05, fy + fh * 0.18)], fill=shade(base, 1.12))
            dr.line((cx, fy + fh * 0.12, cx, fy + fh * 0.3), fill=dk, width=4)
            for k in range(3):
                dr.ellipse((cx - 5, fy + fh * (0.16 + k * 0.05) - 5, cx + 5, fy + fh * (0.16 + k * 0.05) + 5), fill=(240, 240, 240))
            dr.rounded_rectangle((cx - fw * 0.36, fy + fh * 0.22, cx - fw * 0.1, fy + fh * 0.32), 6, fill=(250, 250, 250), outline=(60, 60, 60), width=3)
            if extra:
                _text(dr, (cx - fw * 0.23, fy + fh * 0.27), extra, int(fh * 0.045), (30, 30, 30))
        if style == "scrubs":
            dr.polygon([(cx - fw * 0.2, fy), (cx + fw * 0.2, fy), (cx, fy + fh * 0.26)], fill=srgb((0.96, 0.8, 0.1)) if not extra else srgb(extra))
            dr.line((cx - fw * 0.2, fy, cx, fy + fh * 0.26, cx + fw * 0.2, fy), fill=dk, width=6)
            dr.rectangle((cx + fw * 0.12, fy + fh * 0.42, cx + fw * 0.34, fy + fh * 0.56), outline=dk, width=4)
        if style == "jersey":
            dr.polygon([(cx - fw * 0.18, fy), (cx + fw * 0.18, fy), (cx, fy + fh * 0.14)], fill=tr)
            for k in ("left", "right"):
                x0, y0, cw, ch = C[k]
                dr.rectangle((x0, y0 + ch * 0.05, x0 + cw, y0 + ch * 0.14), fill=tr)
            if number is not None:
                for (x0, y0, cw, ch), sz in ((C["front"], 0.48), (C["back"], 0.56)):
                    _text(dr, (x0 + cw / 2, y0 + ch * 0.55), str(number), int(ch * sz), tr, stroke=8, sfill=shade(base, 0.5))
            dr.rectangle((fx, fy + fh * 0.94, fx + fw, fy + fh), fill=shade(base, 0.8))
        if logo and style != "jersey":
            _text(dr, (cx, fy + fh * 0.48), logo, int(fh * 0.14), (250, 250, 250), stroke=4, sfill=shade(base, 0.5))
    elif style == "suit":
        sh = srgb(extra or (0.95, 0.95, 0.97))
        dr.polygon([(cx - fw * 0.22, fy), (cx + fw * 0.22, fy), (cx, fy + fh * 0.55)], fill=sh)
        dr.polygon([(cx - fw * 0.06, fy + fh * 0.04), (cx + fw * 0.06, fy + fh * 0.04), (cx + fw * 0.04, fy + fh * 0.5), (cx, fy + fh * 0.56), (cx - fw * 0.04, fy + fh * 0.5)], fill=srgb((0.6, 0.08, 0.1)))
        dr.line((cx - fw * 0.22, fy, cx, fy + fh * 0.55, cx + fw * 0.22, fy), fill=shade(base, 0.55), width=8)
        for k in range(2):
            dr.ellipse((cx - 7, fy + fh * (0.66 + k * 0.12) - 7, cx + 7, fy + fh * (0.66 + k * 0.12) + 7), fill=shade(base, 0.5))
    elif style == "priest":
        dr.rectangle((cx - fw * 0.07, fy, cx + fw * 0.07, fy + fh * 0.07), fill=(250, 250, 250))
        dr.line((cx, fy + fh * 0.1, cx, fy + fh), fill=shade(base, 1.6), width=3)
    elif style == "flannel":
        for k in ("front", "back", "left", "right"):
            x0, y0, cw, ch = C[k]
            for xx in range(int(x0), int(x0 + cw), 40):
                dr.rectangle((xx, y0, xx + 12, y0 + ch), fill=shade(base, 0.7))
            for yy in range(int(y0), int(y0 + ch), 40):
                dr.rectangle((x0, yy, x0 + cw, yy + 12), fill=shade(base, 0.7))
        dr.line((cx, fy, cx, fy + fh), fill=shade(base, 0.5), width=4)
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    im.save(fn)
    return fn


def paint_arm(style, color, skin, w=1.0, d=1.0, h=2.0, sleeve="long", cuff=True, seed=0):
    key = _key("arm4b", style, color, skin, w, d, h, sleeve, cuff, seed)
    fn = f"{DIR}/a_{key}.png"
    if os.path.exists(fn):
        return fn
    os.makedirs(DIR, exist_ok=True)
    (IW, IH), C = layout(w, d, h)
    base = srgb(color); sk = srgb(skin)
    im = Image.new("RGB", (IW, IH), base); dr = ImageDraw.Draw(im)
    for k in ("front", "back", "left", "right", "top", "bottom"):
        _fabric(im, C[k], base, seed + len(k) * 5, folds=True)
    cut = {"long": 0.86, "short": 0.38, "none": 0.0}[sleeve]
    for k in ("front", "back", "left", "right"):
        x0, y0, cw, ch = C[k]
        if cut < 1:
            for yy in range(int(y0 + ch * cut), int(y0 + ch)):
                kk = 1.04 - 0.1 * ((yy - y0) / ch)
                dr.line((x0, yy, x0 + cw - 1, yy), fill=shade(sk, kk))
        if cuff and sleeve != "none":
            cy = y0 + ch * cut
            dr.rectangle((x0, cy - ch * 0.06, x0 + cw, cy), fill=shade(base, 0.8))
            dr.line((x0, cy, x0 + cw, cy), fill=shade(base, 0.55), width=4)
    if sleeve == "none":
        x0, y0, cw, ch = C["top"]; dr.rectangle((x0, y0, x0 + cw, y0 + ch), fill=sk)
    x0, y0, cw, ch = C["bottom"]; dr.rectangle((x0, y0, x0 + cw, y0 + ch), fill=shade(sk, 0.95))
    im = im.filter(ImageFilter.GaussianBlur(0.6)); im.save(fn)
    return fn


def paint_leg(style, color, shoes, w=1.0, d=1.0, h=2.0, side=1, seed=0, skin=None):
    key = _key("leg5", style, color, shoes, w, d, h, side, seed, skin)
    fn = f"{DIR}/l_{key}.png"
    if os.path.exists(fn):
        return fn
    os.makedirs(DIR, exist_ok=True)
    (IW, IH), C = layout(w, d, h)
    base = srgb(color)
    im = Image.new("RGB", (IW, IH), base); dr = ImageDraw.Draw(im)
    for k in ("front", "back", "left", "right", "top", "bottom"):
        _fabric(im, C[k], base, seed + len(k) * 3, folds=True, grain=10 if style == "jeans" else 6)
    shoe_h = 0.17
    if style == "shorts":
        sk = srgb(skin or (0.96, 0.8, 0.1))
        for k in ("front", "back", "left", "right"):
            x0, y0, cw, ch = C[k]
            dr.rectangle((x0, y0 + ch * 0.45, x0 + cw, y0 + ch * (1 - shoe_h)), fill=sk)
            dr.rectangle((x0, y0 + ch * 0.62, x0 + cw, y0 + ch * (1 - shoe_h)), fill=(245, 245, 245))   # socks
    for k in ("front", "back", "left", "right"):
        x0, y0, cw, ch = C[k]
        if style == "jeans":   # outer seam + knee crease + front pocket line
            if (k == "right" and side > 0) or (k == "left" and side < 0):
                dr.line((x0 + cw * 0.5, y0, x0 + cw * 0.5, y0 + ch * (1 - shoe_h)), fill=(205, 160, 80), width=3)
            if k == "front":
                dr.arc((x0 - cw * 0.3 if side > 0 else x0 + cw * 0.3, y0 - ch * 0.1, x0 + cw * 0.7 if side > 0 else x0 + cw * 1.3, y0 + ch * 0.18),
                       0, 90 if side > 0 else 180, fill=shade(base, 0.6), width=4)
                dr.line((x0 + cw * 0.2, y0 + ch * 0.52, x0 + cw * 0.8, y0 + ch * 0.5), fill=shade(base, 0.75), width=5)
        # shoes
        sy = y0 + ch * (1 - shoe_h)
        sc = srgb(shoes)
        dr.rectangle((x0, sy, x0 + cw, y0 + ch), fill=sc)
        dr.rectangle((x0, y0 + ch * 0.95, x0 + cw, y0 + ch), fill=shade(sc, 0.72) if sum(sc) < 600 else (60, 60, 64))
        if sum(sc) > 600:     # sneaker: a colour stripe and laces on the front
            dr.line((x0 + cw * 0.1, y0 + ch * 0.9, x0 + cw * 0.9, y0 + ch * 0.86), fill=(220, 50, 50), width=7)
            if k == "front":
                for j in range(3):
                    yy = sy + ch * 0.025 * (j + 1)
                    dr.line((x0 + cw * 0.35, yy, x0 + cw * 0.65, yy), fill=(170, 170, 175), width=4)
        dr.line((x0, sy, x0 + cw, sy), fill=shade(base, 0.5), width=4)
    x0, y0, cw, ch = C["bottom"]
    dr.rectangle((x0, y0, x0 + cw, y0 + ch), fill=srgb(shoes))
    dr.rectangle((x0 + cw * 0.08, y0 + ch * 0.08, x0 + cw * 0.92, y0 + ch * 0.92), fill=(150, 150, 155) if sum(srgb(shoes)) > 300 else (70, 70, 74))
    im = im.filter(ImageFilter.GaussianBlur(0.6)); im.save(fn)
    return fn
