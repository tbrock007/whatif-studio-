"""ep65: why does a football have laces. 128-bit engine, fast cuts, recursive zoom."""
import math, os, sys, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px, px16, ps1, r64, r128, world128 as w
from r64 import Cam, T, RX, RY, RZ, cuboid, EMIT, NOCULL, F32, F24, RW, RH, OX, OY, grade, ease
from px import SPANS, LINES, TOTAL, box
r128.install()
render = r128.render
VOID = ((10, 12, 26), (34, 40, 74))
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def W(word, after=0.0, dflt=None):
    r = px.wt(word, after); return r[0] if r else dflt
def span(k): return SPANS[k]
def nxt(k):
    i = LINES.index(k); return SPANS[LINES[i + 1]][0] if i + 1 < len(LINES) else TOTAL

# jumbotron: retired number
def retired_tex():
    im = Image.new("RGB", (1024, 384), (14, 18, 46)); d = ImageDraw.Draw(im)
    d.rectangle([10, 10, 1013, 373], outline=(255, 210, 40), width=10)
    f1 = ImageFont.truetype(FONT, 70); f2 = ImageFont.truetype(FONT, 150)
    d.text((300, 90), "RETIRED", font=f1, fill=(255, 210, 40), anchor="mm"); d.text((300, 245), "#00", font=f2, fill=(255, 255, 255), anchor="mm")
    for cx in (690, 830): d.ellipse([cx - 90, 120, cx + 90, 320], fill=(226, 172, 128), outline=(120, 70, 50), width=6)
    d.line([760, 140, 760, 300], fill=(120, 70, 50), width=8)
    return np.asarray(im)[::-1].copy()
r128.SCR.write(retired_tex().tobytes()); r128.SCR.build_mipmaps()

def ball_in_hand(m, Hd): w.football(m, Hd @ T(0, 0.07, -0.08) @ RX(0.3), 1.0)

def sc_hook(t, lt_, u):
    q = min(1.0, lt_ / max(0.4, (nxt("00_hook") - span("00_hook")[0]) * 0.85))
    cam = Cam((1.6, 27.4, 2.0), (-0.1, 29.7, 1.6), 40)
    rel = q > 0.62
    def act(m):
        w.person(m, "red", 0, 30, math.pi, q, "throw", prop=None if rel else ball_in_hand)
        for xo in (-2.5, 2.5): w.person(m, "red", xo, 31.5, math.pi, 0, "stand")
        if rel:
            f = (q - 0.62) / 0.38; w.football(m, T(0.4 - 0.5 * f, 30 - 9 * f, 2.3 + 1.5 * f) @ RX(1.2) @ RY(t * 40), 1.0)
    return render(cam, act, line=False, flash=10, t=t, focus=2.6, dof=0.8)

def hand(m, M):
    sk = (214, 164, 120)
    w.sph(m, M, (0.42, 0.62, 0.3), sk, (-1.05, 0, 0.55))                                # palm on the side
    for i in range(4):
        y = -0.45 + i * 0.3
        F = M @ T(-0.85, y, 0.98) @ RY(-math.pi / 2)
        w.frus(m, F, 0.11, 0.1, 0.75, sk, caps=True)
        F2 = F @ T(0, 0, -0.75) @ RY(-0.55)
        w.frus(m, F2, 0.1, 0.085, 0.55, sk, caps=True)
        w.sph(m, F2 @ T(0, 0, -0.56), (0.07, 0.085, 0.05), (236, 196, 176), (0, 0, 0))
    w.frus(m, M @ T(-0.9, -0.75, 0.7) @ RX(0.9) @ RY(-0.6), 0.12, 0.1, 0.7, sk, caps=True)

def sc_grip(t, lt_, u):
    cam = Cam((2.4 - 0.5 * u, -3.6, 2.4), (-0.1, 0, 0.6), 36)
    def act(m):
        w.football(m, T(0, 0, 0), 9.0)
        hand(m, T(0, 0, 0))
    return render(cam, act, world=False, bg=VOID, focus=4.6, dof=0.6)

def sc_ref(t, lt_, u):
    cam = Cam((1.8, 47.0, 1.7), (0, 50, 1.45), 34)
    pull = ease(min(1, lt_ / 1.4))
    def act(m):
        w.person(m, "ref", 0, 50, math.pi, 0, "holdball", prop=ball_in_hand)
        for k in range(int(26 * pull)):
            a = k / 26.0; w.sph(m, T(-0.25 - 0.9 * a, 49.55 - 0.3 * a, 1.35 + 0.35 * math.sin(a * 3) + 0.25 * a), 0.012, (245, 245, 240))
    return render(cam, act, line=False, flash=14, t=t, focus=3.2, dof=0.8)

PODS = 8.0
def pod_scene(openf, inner, cam_t):
    def act(m): w.pod(m, T(0, 0, 0.0), PODS, openf, inner)
    return render(cam_t, act, world=False, bg=VOID, focus=float(np.linalg.norm(cam_t.p - np.array([0, 0, 0.4]))), dof=0.6)

def man_inner(m, rise=1.0, ball=True):
    w.person(m, "dude", 0, 0.1, math.pi, 0, "holdball" if ball else "stand", z0=-1.1 * (1 - rise) - 0.55, prop=ball_in_hand if ball else None, scale=0.62)

def sc_ball(t, lt_, u):
    o = ease(min(1, lt_ / 0.55))
    cam = Cam((0.2, -2.6 + 0.5 * u, 2.6 - 0.4 * u), (0, 0, 0.1), 40)
    return pod_scene(o, lambda m: w.football(m, T(0, 0, -0.35) @ RZ(0.2), 1.6), cam)

def sc_man(t, lt_, u):
    o = ease(min(1, lt_ / 0.5)); rise = ease(min(1, max(0, (lt_ - 0.35) / 0.6)))
    cam = Cam((0.4, -3.2, 1.6), (0, 0, 0.2), 40)
    return pod_scene(o, lambda m: man_inner(m, rise, ball=False), cam)

def held_ball_pos():
    # where the man's held ball sits (approx), for camera push targets
    return np.array([0.0, -0.05, 0.38], np.float32)

def sc_hold(t, lt_, u):
    hb = held_ball_pos(); p = ease(u)
    cam = Cam(tuple((np.array([0.4, -3.2, 1.6]) * (1 - p) + (hb + np.array([0.08, -0.55, 0.12])) * p).tolist()), tuple(hb.tolist()), 40 - 10 * p)
    return pod_scene(1.0, lambda m: man_inner(m, 1.0, ball=True), cam)

def sc_down(t, lt_, u):
    s0 = span("06_down")[0]; total = nxt("06_down") - s0
    # cycles speed up: cumulative time per cycle shrinks
    durs = []; d = 0.9
    while sum(durs) < total + 1: durs.append(d); d = max(0.32, d * 0.78)
    c = 0; acc = 0.0
    while acc + durs[c] < lt_: acc += durs[c]; c += 1
    f = (lt_ - acc) / durs[c]
    hb = held_ball_pos()
    if f < 0.3:
        o = ease(f / 0.3); cam = Cam((0.3, -2.4, 1.9), (0, 0, 0.1), 40)
        return pod_scene(o, lambda m: man_inner(m, 1.0, True), cam)
    p = ease((f - 0.3) / 0.7)
    cam = Cam(tuple((np.array([0.4, -3.0, 1.4]) * (1 - p) + (hb + np.array([0.06, -0.42, 0.09])) * p).tolist()), tuple(hb.tolist()), 40 - 12 * p)
    return pod_scene(1.0, lambda m: man_inner(m, 1.0, True), cam)

def butt(m, M):
    for sx in (-0.13, 0.13): w.sph(m, M, (0.17, 0.14, 0.19), (226, 172, 128), (sx, 0, 0))
    w.sph(m, M, (0.26, 0.12, 0.12), (226, 172, 128), (0, 0.02, 0.17))

def sc_ass(t, lt_, u):
    s0, e0 = span("07_ass"); tr = W("retired", s0, e0 - 1.2)
    if t < tr:
        cam = Cam((0.35 * math.sin(lt_ * 0.5), -2.6 + 0.6 * ease(u * 1.4), 0.75), (0, 0, 0.55), 34)
        def act(m):
            butt(m, T(0, 0, 0.55) @ RZ(math.pi))
            cuboid(m, T(0, 0, 0), (1.4, 1.4, 0.3), (30, 32, 40), (0, 0, 0.15))
        img = render(cam, act, world=False, bg=((2, 2, 4), (10, 10, 18)), focus=2.4, dof=0.5)
        img = img.astype(np.float32)
        yy, xx = np.mgrid[0:RH, 0:RW]
        spot = np.clip(1.25 - (((xx - RW / 2) / 420) ** 2 + ((yy - RH * 0.55) / 520) ** 2), 0.18, 1.2)[..., None]
        img = np.clip(img * spot, 0, 255).astype(np.uint8)
        tn = W("nobody", s0, tr)
        if tn and t > tn:
            im = Image.fromarray(img); d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, 120)
            for i, (x, y) in enumerate(((250, 260), (760, 300), (520, 170))):
                if t > tn + 0.15 * i: d.text((x, y), "?", font=f, fill=(255, 214, 20), anchor="mm")
            img = np.asarray(im)
        return img
    p = ease(min(1, (t - tr) / 2.5))
    cam = Cam((0, 90 + 5 * p, 3.0), (0, 120.25, 28.5), 74 - 10 * p)
    return render(cam, None, line=False, flash=60, t=t, focus=29, dof=0.4)

SCENES = {"00_hook": sc_hook, "01_grip": sc_grip, "02_ref": sc_ref, "03_ball": sc_ball, "04_man": sc_man,
          "05_hold": sc_hold, "06_down": sc_down, "07_ass": sc_ass}

def hud(k, t, lt_, u):
    if k == "00_hook": return None, ["WHY DO FOOTBALLS", "HAVE LACES?"], (1,), True
    if k == "01_grip": return None, ["FOR GRIP"], (0,), False
    if k == "02_ref": return None, ["2008"], (0,), True
    if k == "03_ball": return None, ["LAYER 2"], (0,), False
    if k == "04_man": return None, ["LAYER 3"], (0,), False
    if k == "05_hold": return None, ["LAYER 4"], (0,), False
    if k == "06_down":
        n = int(5 * (1.9 ** (lt_ * 4))); return None, ["LAYER", f"{n:,}"], (1,), False
    s0, e0 = span("07_ass"); tr = W("retired", s0, e0 - 1.2)
    return None, (["NUMBER", "RETIRED"] if t > tr else ["THE BOTTOM"]), (1,) if t > tr else (0,), t > tr

def frame65(t):
    k = px.which(t); s0 = SPANS[k][0]; lt_ = t - s0
    i = LINES.index(k); u = lt_ / max(0.1, nxt(k) - s0)
    sc = SCENES[k](t, lt_, u)
    slow, head, hl, live = hud(k, t, lt_, u)
    im = px.bg(); d = ImageDraw.Draw(im); d.fontmode = "1"
    box(d, 3, 54, 176, 225, px.INK, px.GREY)
    px.badge(d, slow); px.header(d, head, hl); px.captions(d, t)
    big = cv2.resize(np.asarray(im), (1080, 1920), interpolation=cv2.INTER_NEAREST).copy()
    s = grade(sc, t)
    if lt_ < 0.06 and i > 0: s = cv2.addWeighted(s, 0.45, np.full_like(s, 255), 0.55, 0)
    big[OY:OY + RH, OX:OX + RW] = s
    if live:
        ov = Image.new("RGBA", (180, 320), (0, 0, 0, 0)); od = ImageDraw.Draw(ov); od.fontmode = "1"
        px.rect(od, 7, 57, 41, 66, (6, 8, 18, 200))
        if int(t * 2) % 2: od.ellipse([9, 59, 13, 63], fill=px.RED)
        px.txt(od, (16, 58), "LIVE", px.WHITE)
        ovb = cv2.resize(np.asarray(ov), (1080, 1920), interpolation=cv2.INTER_NEAREST); al = ovb[..., 3:4].astype(np.float32) / 255
        big = (big * (1 - al) + ovb[..., :3] * al).astype(np.uint8)
    return big

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for tt in sys.argv[3].split(","):
        Image.fromarray(frame65(float(tt))).resize((360, 640), Image.LANCZOS).save(f"{out}/s_{float(tt):05.2f}.png")
