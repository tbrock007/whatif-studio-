"""Reusable overlay kit: fonts, captions (word-pop), stat cards, stamps, tags."""
import json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 24
CAP = dict(start=0.0, y=1255)
import os as _os
_FD = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "fonts")
BOLD = _os.path.join(_FD, "Poppins-Bold.ttf")
MED = _os.path.join(_FD, "Poppins-Medium.ttf")
_fc = {}


def F(size, bold=True):
    k = (size, bold)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(BOLD if bold else MED, size)
    return _fc[k]




def caption_chunks(timing, max_words=4):
    """timing: [{id,text,start,end}] -> word chunks with per-word times (proportional to length)."""
    words = []
    for ln in timing:
        ws = ln["text"].split()
        tot = sum(len(w) + 2 for w in ws)
        t = ln["start"]; span = ln["end"] - ln["start"]
        for w in ws:
            dd = span * (len(w) + 2) / tot
            words.append(dict(w=w, s=t, e=t + dd, line=ln["id"])); t += dd
    chunks, cur = [], []
    for wd in words:
        if cur and (cur[-1]["line"] != wd["line"] or len(cur) == max_words or cur[-1]["w"][-1] in ".?!,"):
            chunks.append(cur); cur = []
        cur.append(wd)
    chunks.append(cur)
    for i, c in enumerate(chunks):
        c_end = chunks[i + 1][0]["s"] if i + 1 < len(chunks) else c[-1]["e"] + 0.6
        for wd in c:
            wd["chunk_end"] = min(c_end, c[-1]["e"] + 0.5)
    return chunks


def ease_out_back(u):
    u = max(0, min(1, u)); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2


def text_outlined(d, xy, txt, font, fill, stroke=10, anchor="mm", sfill=(0, 0, 0)):
    d.text(xy, txt, font=font, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sfill)


def draw_captions(img, t):
    if warp(t) < 4.3:
        return
    for c in chunks:
        if c[0]["s"] - 0.03 <= t < c[0]["chunk_end"]:
            break
    else:
        return
    age = t - c[0]["s"]
    sc = 0.7 + 0.3 * ease_out_back(age / 0.18)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    txts = [wd["w"].upper() for wd in c]
    size = 84
    while True:
        font = F(int(size * sc))
        widths = [d.textlength(x + " ", font=font) for x in txts]
        total = sum(widths) - d.textlength(" ", font=font)
        if total * (1 / sc) <= 930 or size < 50:
            break
        size -= 4
    x = W / 2 - total / 2
    y = 1255
    for wd, txt, wdt in zip(c, txts, widths):
        active = wd["s"] <= t < wd["e"]
        col = (255, 214, 10) if active else (255, 255, 255)
        text_outlined(d, (x, y), txt, font, col, stroke=int(9 * sc), anchor="lm")
        x += wdt
    shadow = layer.copy().filter(ImageFilter.GaussianBlur(10))
    img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 0)))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(shadow.getchannel("A").point(lambda v: v * 0.5))
    img.alpha_composite(sh, (6, 10)); img.alpha_composite(layer)


# ------------------------------------------------------------------ cards
ORANGE = (242, 76, 12); NAVY = (14, 26, 82); GOLD = (255, 200, 30); WHITE = (255, 255, 255); RED = (230, 30, 40)


def rrect(d, box, r, fill, outline=None, width=0):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)


def pop(t, t0, dur=0.25):
    return ease_out_back((t - t0) / dur) if t >= t0 else 0


def fade(t, t0, t1, f=0.2):
    if t < t0 or t > t1:
        return 0
    return min(1, (t - t0) / f, (t1 - t) / f)


def card(img, t, t0, t1, title, title_col, rows, x=60, y=150, w=960):
    """rows: list of (appear_time, label, value)"""
    a = fade(t, t0, t1)
    if a <= 0:
        return
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    shown = [r for r in rows if t >= r[0]]
    h = 130 + 92 * len(shown)
    sl = (1 - pop(t, t0, 0.3)) * -60
    rrect(d, (x, y + sl, x + w, y + h + sl), 34, (12, 14, 28, 225), outline=title_col + (255,), width=6)
    rrect(d, (x, y + sl, x + w, y + 112 + sl), 34, title_col + (255,))
    d.rectangle((x, y + 80 + sl, x + w, y + 112 + sl), fill=title_col + (255,))
    d.text((x + 44, y + 58 + sl), title, font=F(60), fill=WHITE, anchor="lm")
    for i, (ta, lab, val) in enumerate(shown):
        p = pop(t, ta, 0.25)
        yy = y + 170 + i * 92 + sl
        fs = int(52 * (0.6 + 0.4 * p))
        d.text((x + 44, yy), lab, font=F(40, False), fill=(190, 195, 215), anchor="lm")
        d.text((x + w - 44, yy), val, font=F(fs), fill=GOLD, anchor="rm")
    if a < 1:
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(layer)


def stamp(img, t, t0, t1, txt, col, y=700, size=150, rot=-8):
    a = fade(t, t0, t1, 0.12)
    if a <= 0:
        return
    s = 2.2 - 1.2 * min(1, (t - t0) / 0.15)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    fit = (W - 120) / max(1.0, d.textlength(txt, font=F(size)) + 24)      # settled stamp always fits the frame
    if fit < 1:
        size = int(size * fit)
    font = F(int(size * s))
    d.text((W / 2, y), txt, font=font, fill=col, anchor="mm", stroke_width=int(12 * s), stroke_fill=WHITE)
    layer = layer.rotate(rot, center=(W / 2, y))
    if a < 1:
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(layer)


def tag(img, t, t0, t1, txt, col, xy, size=46):
    a = fade(t, t0, t1, 0.15)
    if a <= 0:
        return
    p = pop(t, t0, 0.25)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    font = F(int(size * (0.5 + 0.5 * p)))
    tw = d.textlength(txt, font=font)
    x, y = xy
    rrect(d, (x - tw / 2 - 30, y - 45, x + tw / 2 + 30, y + 45), 45, col + (240,))
    lum = 0.299 * col[0] + 0.587 * col[1] + 0.114 * col[2]          # light bubble -> dark text, never white on white
    d.text((x, y), txt, font=font, fill=(15, 15, 20) if lum > 170 else WHITE, anchor="mm")
    if a < 1:
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(layer)


def draw_captions(img, t, chunks):
    if t < CAP["start"]:
        return
    for c in chunks:
        if c[0]["s"] - 0.03 <= t < c[0]["chunk_end"]:
            break
    else:
        return
    age = t - c[0]["s"]
    sc = 0.7 + 0.3 * ease_out_back(age / 0.18)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    txts = [wd["w"].upper() for wd in c]
    size = 84
    while True:
        font = F(int(size * sc))
        widths = [d.textlength(x + " ", font=font) for x in txts]
        total = sum(widths) - d.textlength(" ", font=font)
        if total * (1 / sc) <= 930 or size < 50:
            break
        size -= 4
    x = W / 2 - total / 2
    y = CAP["y"]
    for wd, txt, wdt in zip(c, txts, widths):
        active = wd["s"] <= t < wd["e"]
        col = (255, 214, 10) if active else (255, 255, 255)
        text_outlined(d, (x, y), txt, font, col, stroke=int(9 * sc), anchor="lm")
        x += wdt
    shadow = layer.copy().filter(ImageFilter.GaussianBlur(10))
    img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 0)))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(shadow.getchannel("A").point(lambda v: v * 0.5))
    img.alpha_composite(sh, (6, 10)); img.alpha_composite(layer)


