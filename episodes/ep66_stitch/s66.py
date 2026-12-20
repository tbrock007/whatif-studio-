"""ep66: the 109th stitch. 128-bit engine, fast cuts."""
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
w.KINDS["dad"] = dict(skin=(214, 164, 120), shirt=(70, 110, 70), pants=(196, 180, 140), sock=(240, 240, 240), shoe=(245, 245, 245), cap=(40, 50, 90))
w.KINDS["mom2"] = dict(skin=(214, 164, 120), shirt=(230, 150, 60), pants=(60, 70, 112), sock=(214, 164, 120), shoe=(60, 40, 40), hair=(120, 70, 30))
w.KINDS["kid"] = dict(skin=(214, 164, 120), shirt=(60, 140, 220), pants=(60, 70, 112), sock=(240, 240, 240), shoe=(240, 240, 240), hair=(90, 56, 30))
w.KINDS["worker"] = dict(skin=(190, 140, 100), shirt=(70, 90, 130), pants=(60, 60, 70), sock=(40, 40, 40), shoe=(30, 30, 30), cap=(200, 60, 40))

def W(word, after=0.0, dflt=None):
    r = px.wt(word, after); return r[0] if r else dflt
def span(k): return SPANS[k]
def nxt(k):
    i = LINES.index(k); return SPANS[LINES[i + 1]][0] if i + 1 < len(LINES) else TOTAL

# ---------------- baseball ----------------
def seam(n):
    td = np.linspace(0, 2 * math.pi, 4000, endpoint=False); a = 0.78
    Pd = np.stack([a * np.cos(td) + (1 - a) * np.cos(3 * td), a * np.sin(td) - (1 - a) * np.sin(3 * td), 2 * math.sqrt(a * (1 - a)) * np.sin(2 * td)], 1)
    Pd /= np.linalg.norm(Pd, axis=1, keepdims=True)
    seg = np.linalg.norm(np.roll(Pd, -1, 0) - Pd, axis=1); cum = np.concatenate([[0], np.cumsum(seg)[:-1]])
    t = np.interp(np.linspace(0, cum[-1] + seg[-1], n, endpoint=False), cum, td)
    P = np.stack([a * np.cos(t) + (1 - a) * np.cos(3 * t), a * np.sin(t) - (1 - a) * np.sin(3 * t), 2 * math.sqrt(a * (1 - a)) * np.sin(2 * t)], 1)
    P /= np.linalg.norm(P, axis=1, keepdims=True)
    Tg = np.roll(P, -1, 0) - np.roll(P, 1, 0); Tg /= np.linalg.norm(Tg, axis=1, keepdims=True)
    return P, Tg
SEAM, SEAMT = seam(108)

def baseball(m, M, r, lit=None, gap=None):
    w.sph(m, M, r, (240, 236, 226))
    for i in range(108):
        p, tg = SEAM[i], SEAMT[i]
        if gap is not None and i == gap: continue
        nrm = p; side = np.cross(tg, nrm)
        col = (255, 214, 40) if (lit is not None and i < lit) else (200, 30, 36)
        for s in (-1, 1):
            c = (p * 1.012 + side * s * 0.05) * r
            d = (tg * 0.5 + side * s * -0.6); d /= np.linalg.norm(d)
            z = nrm; x = d; y = np.cross(z, x)
            R = np.eye(4, dtype=np.float32); R[:3, 0], R[:3, 1], R[:3, 2] = x, y, z; R[:3, 3] = c
            cuboid(m, M @ R, (0.09 * r, 0.022 * r, 0.02 * r), col, (0, 0, 0), EMIT if col[0] == 255 and col[1] == 214 else 0)

def sc_hook(t, lt_, u):
    cam = Cam((0, -3.0 + 0.4 * u, 0.4), (0, 0, 0), 32)
    return render(cam, lambda m: baseball(m, RZ(t * 2.2) @ RX(0.5), 0.75), world=False, bg=VOID, focus=3.0, dof=0.5)

def sc_reg(t, lt_, u):
    a = 0.6 + 1.4 * u
    cam = Cam((2.8 * math.sin(a), -2.8 * math.cos(a), 0.9), (0, 0, 0), 32)
    n = min(108, int(ease(min(1, u * 1.15)) * 108))
    img = render(cam, lambda m: baseball(m, RX(0.5), 0.75, lit=n), world=False, bg=VOID, focus=2.9, dof=0.5)
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    d.rounded_rectangle([RW - 330, 30, RW - 30, 150], 12, fill=(6, 8, 14))
    d.text((RW - 180, 44), "STITCHES", font=F24, fill=(160, 170, 200), anchor="ma"); d.text((RW - 180, 86), f"{n:03d}", font=F32, fill=(255, 214, 20), anchor="ma")
    return np.asarray(im)

GAP = 30
def sc_illegal(t, lt_, u):
    p = SEAM[GAP] * 0.75; M = RX(0.5); pw = (M[:3, :3] @ p)
    cam = Cam(tuple((pw * 3.3 + np.array([0.3, 0, 0.1])).tolist()), tuple(pw.tolist()), 30 - 8 * ease(u))
    img = render(cam, lambda m: baseball(m, M, 0.75, gap=GAP), world=False, bg=VOID, focus=float(np.linalg.norm(pw * 2.3)), dof=0.4)
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    uu, vv, _ = cam.proj(np.array([pw * 1.01], np.float32))
    x, y = int(uu[0]), int(vv[0])
    d.ellipse([x - 70, y - 70, x + 70, y + 70], outline=(255, 60, 60), width=10)
    d.text((x, y - 120), "#109", font=F32, fill=(255, 255, 255), anchor="ma")
    tl = W("illegal.", span("02_illegal")[0]) or W("illegal", span("02_illegal")[0], span("02_illegal")[0] + 1.0)
    if t > tl:
        f = ImageFont.truetype(FONT, 110); s = Image.new("RGBA", (720, 180), (0, 0, 0, 0)); sd = ImageDraw.Draw(s)
        sd.rounded_rectangle([6, 6, 714, 174], 16, outline=(220, 30, 30, 255), width=14); sd.text((360, 92), "ILLEGAL", font=f, fill=(220, 30, 30, 255), anchor="mm")
        s = s.rotate(-12, expand=True, resample=Image.BICUBIC); im.paste(s, (RW // 2 - s.width // 2, RH - s.height - 60), s)
    return np.asarray(im)

def needle_prop(m, Hd):
    w.frus(m, Hd, 0.008, 0.003, 0.22, (210, 210, 220), (0, 0.03, 0.02))

def sc_1997(t, lt_, u):
    cam = Cam((1.6 - 0.4 * u, -2.2 + 0.5 * u, 1.75), (0.1, 0.25, 1.0), 40)
    def act(m):
        m.quad([(-6, -6, 0), (6, -6, 0), (6, 6, 0), (-6, 6, 0)], (70, 66, 60), (0, 0, 1))
        m.quad([(-6, 2.2, 0), (6, 2.2, 0), (6, 2.2, 4), (-6, 2.2, 4)], (96, 100, 92), (0, -1, 0))
        cuboid(m, T(0, 0.35, 0), (1.6, 0.8, 0.9), (110, 84, 60), (0, 0, 0.45))
        for k in range(9): baseball(m, T(-0.6 + k * 0.08, 0.6, 0.93), 0.036) if k % 3 == 0 else w.sph(m, T(-0.6 + k * 0.08, 0.6, 0.93), 0.036, (240, 236, 226))
        baseball(m, T(0.05, 0.12, 1.0), 0.07)
        w.person(m, "worker", 0.05, -0.45, 0.0, 0, "reach", bend=0.35, prop=needle_prop)
        w.frus(m, T(0.1, 0.3, 2.6), 0.01, 0.01, 0.9, (30, 30, 30), (0, 0, 0))
        w.sph(m, T(0.1, 0.3, 1.66), (0.22, 0.22, 0.12), (40, 46, 40))
        w.sph(m, T(0.1, 0.3, 1.58), (0.1, 0.1, 0.05), (255, 236, 180), (0, 0, 0), EMIT)
    img = render(cam, act, world=False, bg=(20, 20, 26), focus=2.6, dof=0.6)
    a = img.astype(np.float32); yy, xx = np.mgrid[0:RH, 0:RW]
    a *= np.clip(1.3 - (((xx - RW * 0.5) / 600) ** 2 + ((yy - RH * 0.45) / 620) ** 2), 0.35, 1.25)[..., None]
    a = a * np.array([1.06, 0.98, 0.86])
    return np.clip(a, 0, 255).astype(np.uint8)

def door(m, M, openf):
    cuboid(m, M, (1.0, 0.12, 2.0), (90, 56, 30), (0, 0, 1.0))
    cuboid(m, M, (0.8, 0.13, 1.8), (255, 236, 190), (0, 0.01, 0.95), EMIT)
    H = M @ T(-0.4, -0.02, 0) @ RZ(-openf * 1.6) @ T(0.4, 0, 0)
    cuboid(m, H, (0.8, 0.06, 1.8), (150, 96, 54), (0, -0.04, 0.95))
    for zz in (0.5, 1.4): cuboid(m, H, (0.6, 0.02, 0.6), (130, 82, 46), (0, -0.08, zz))
    w.sph(m, H, 0.05, (230, 190, 60), (0.3, -0.12, 0.95))

def sc_door(t, lt_, u):
    sep = 2.3 * ease(min(1, lt_ / 0.6)); od = ease(min(1, max(0, (lt_ - 0.9) / 0.8)))
    cam = Cam((0.6, -6.2 + 1.6 * ease(u), 1.7), (0, 0, 1.0), 40)
    def act(m):
        for s in (-1, 1): w.hemi(m, T(s * sep, 0, 1.2) @ RY(s * math.pi / 2), 2.4, (240, 236, 226))
        door(m, T(0, 0, 0.1), od)
    img = render(cam, act, world=False, bg=VOID, focus=5.0, dof=0.5)
    if od > 0:
        img = img.astype(np.float32); uu, vv, _ = cam.proj(np.array([[0, 0, 1.05]], np.float32))
        yy, xx = np.mgrid[0:RH, 0:RW]; g = np.exp(-(((xx - uu[0]) / 220) ** 2 + ((yy - vv[0]) / 300) ** 2)) * od
        img = np.clip(img + g[..., None] * np.array([255, 220, 150]) * 0.7, 0, 255).astype(np.uint8)
    return img

def kitchen(m, t, family=False):
    m.quad([(-6, -6, 0), (6, -6, 0), (6, 6, 0), (-6, 6, 0)], (150, 130, 100), (0, 0, 1))
    m.quad([(-6, 2.0, 0), (6, 2.0, 0), (6, 2.0, 3.2), (-6, 2.0, 3.2)], (200, 196, 170), (0, -1, 0))
    m.quad([(-3.0, -6, 0), (-3.0, 6, 0), (-3.0, 6, 3.2), (-3.0, -6, 3.2)], (190, 186, 160), (1, 0, 0))
    cuboid(m, T(-1.6, 1.5, 0), (0.95, 0.85, 2.1), (230, 230, 232), (0, 0, 1.05))
    cuboid(m, T(-1.6, 1.08, 0), (0.85, 0.02, 1.9), (255, 250, 230), (0, 0, 1.05), EMIT)
    D = T(-2.07, 1.07, 0) @ RZ(-1.9); cuboid(m, D, (0.95, 0.06, 2.1), (226, 226, 228), (0.47, 0, 1.05))
    w.person(m, "dad", -1.45, 0.45, math.pi + 0.5, 0, "holdball", prop=lambda mm, Hd: cuboid(mm, Hd @ T(0, 0.05, -0.1), (0.12, 0.12, 0.24), (250, 250, 250), (0, 0, 0)))
    if family:
        cuboid(m, T(1.3, 0.6, 0), (1.6, 1.0, 0.75), (130, 90, 60), (0, 0, 0.37))
        w.person(m, "mom2", 1.3, 1.3, math.pi, 0, "sit", z0=-0.52, bend=0.0)
        for i, xo in enumerate((0.55, 2.05)):
            w.person(m, "kid", xo, 0.6, math.pi / 2 * (1 if i == 0 else -1), 0, "sit" if False else "up", scale=0.6)
        for k in range(3): w.sph(m, T(0.8 + 0.5 * k, 0.6, 0.79), (0.12, 0.12, 0.025), (240, 240, 236))

def sc_dad(t, lt_, u):
    cam = Cam((0.2, -3.4 + 0.5 * ease(u), 1.65), (-1.4, 0.7, 1.35), 40)
    img = render(cam, lambda m: kitchen(m, t), world=False, bg=(40, 36, 30), focus=4.2, dof=0.5)
    return (img.astype(np.float32) * np.array([1.05, 1.0, 0.9])).clip(0, 255).astype(np.uint8)

def sc_family(t, lt_, u):
    p = ease(min(1, u * 1.3))
    cam = Cam((0.2 + 0.6 * p, -3.6, 1.7), (-1.3 + 2.6 * p, 0.8, 1.1), 44)
    img = render(cam, lambda m: kitchen(m, t, True), world=False, bg=(40, 36, 30), focus=4.2, dof=0.5)
    return (img.astype(np.float32) * np.array([1.08, 1.0, 0.88])).clip(0, 255).astype(np.uint8)

SCENES = {"00_hook": sc_hook, "01_reg": sc_reg, "02_illegal": sc_illegal, "03_1997": sc_1997,
          "04_door": sc_door, "05_dad": sc_dad, "06_family": sc_family}

def hud(k, t, lt_, u):
    H = {"00_hook": (["WHY 108", "STITCHES?"], (0, 1)), "01_reg": (["REGULATION"], (0,)), "02_illegal": (["STITCH #109"], (0,)),
         "03_1997": (["1997"], (0,)), "04_door": (["INSIDE", "THE BALL"], (1,)), "05_dad": (["FOUND HIM"], (0,))}
    if k == "06_family":
        e = span("06_family")[1]
        return None, (["HE'S ALMOST", "BACK"] if t > e else ["FAMILY #2"]), (0, 1) if t > e else (0,)
    hd, hl = H[k]; return None, hd, hl

def frame66(t):
    k = px.which(t); s0 = SPANS[k][0]; lt_ = t - s0
    i = LINES.index(k); u = lt_ / max(0.1, nxt(k) - s0)
    sc = SCENES[k](t, lt_, u)
    slow, head, hl = hud(k, t, lt_, u)
    im = px.bg(); d = ImageDraw.Draw(im); d.fontmode = "1"
    box(d, 3, 54, 176, 225, px.INK, px.GREY)
    px.badge(d, slow); px.header(d, head, hl); px.captions(d, t)
    big = cv2.resize(np.asarray(im), (1080, 1920), interpolation=cv2.INTER_NEAREST).copy()
    s = grade(sc, t)
    if lt_ < 0.06 and i > 0: s = cv2.addWeighted(s, 0.45, np.full_like(s, 255), 0.55, 0)
    big[OY:OY + RH, OX:OX + RW] = s
    return big

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for tt in sys.argv[3].split(","):
        Image.fromarray(frame66(float(tt))).resize((360, 640), Image.LANCZOS).save(f"{out}/s_{float(tt):05.2f}.png")
