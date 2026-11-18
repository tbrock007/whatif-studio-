"""Ep24 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
import json, os, subprocess, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from overlays import *
import overlays as OV
from PIL import ImageEnhance

BASE = os.path.dirname(os.path.abspath(__file__))
FR = os.environ.get("FRAMES", f"{BASE}/frames")
TM = json.load(open(f"{BASE}/timing.json"))
B = json.load(open(f"{BASE}/beats.json"))
DUR = TM[-1]["end"] + 0.6
from edl import EDL
E = EDL(BASE, DUR)
SHOTS = [("s01_text", 0.0), ("s02_ref", B["s02"]), ("s03_replay", B["s03"]), ("s04_linda", B["s04"]), ("s05_step", B["s05"])]
OV.CAP["start"] = 0.0; OV.CAP["y"] = 1250
CHUNKS = caption_chunks(TM, max_words=2)
LAKE = (250, 190, 25); PURP = (120, 40, 160); GSWB = (20, 80, 180); WGOLD = (250, 190, 25); TRED = (200, 20, 30); GGRN = (20, 110, 60); STORMG = (70, 80, 95); PINK = (235, 80, 150); DERBYG = (20, 90, 50); ROSE = (190, 20, 40); GREY = (90, 95, 110); SKY = (120, 200, 255)
_cache = {}


def load(p):
    if p not in _cache:
        if len(_cache) > 40:
            _cache.clear()
        _cache[p] = Image.open(p).convert("RGB")
    return _cache[p]


def base_frame(t, T=None):
    name, a = SHOTS[0]
    for n, s in SHOTS:
        if t >= s:
            name, a = n, s
    T = E.old_to_new(t) if T is None else T
    d = f"{FR}/{name}"
    n = 1 + max(int(f[:4]) for f in os.listdir(d) if f[:4].isdigit())
    i = max(0, min(int(round((T - E.old_to_new(a)) * FPS)), n - 1))
    ext = "jpg" if os.path.exists(f"{d}/0000.jpg") else "png"
    while i > 0 and not os.path.exists(f"{d}/{i:04d}.{ext}"):   # rendered on twos: hold the previous frame
        i -= 1
    im = load(f"{d}/{i:04d}.{ext}").resize((W, H), Image.LANCZOS)
    return ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.15)).enhance(1.15)


def layer():
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); return L, ImageDraw.Draw(L)




GOLDY = (250, 200, 40); XRED = (215, 30, 40); DARK = (10, 12, 26); NAVY = (14, 28, 70); IBLUE = (10, 132, 255); GREY = (233, 233, 235)
EMO = {k: Image.open(f"{BASE}/emoji_{k}.png").convert("RGBA") for k in ("lips", "fire", "eyes")}


def clamp(u):
    return max(0.0, min(1.0, u))


def emoji(img, k, xy, size):
    e = EMO[k].crop(EMO[k].getbbox()); e = e.resize((size, int(size * e.height / e.width)), Image.LANCZOS)
    img.alpha_composite(e, (int(xy[0] - e.width / 2), int(xy[1] - e.height / 2)))


def phone_ui(img, t):
    """the text: a big crisp phone screen over the insert"""
    t1 = B["send"] + 1.2
    if t >= t1:
        return
    a = 1 - clamp((t - (t1 - 0.25)) / 0.25)
    L, d = layer()
    x0, y0, x1, y1 = 170, 260, 910, 1180
    rrect(d, (x0 - 18, y0 - 18, x1 + 18, y1 + 18), 70, (15, 15, 18, 255))
    rrect(d, (x0, y0, x1, y1), 56, (255, 255, 255, 255))
    d.rectangle((x0 + 40, y0 + 10, x1 - 40, y0 + 140), fill=(247, 247, 249, 255))
    d.ellipse((W / 2 - 42, y0 + 22, W / 2 + 42, y0 + 106), fill=(190, 150, 210, 255))
    d.text((W / 2, y0 + 64), "S", font=F(50), fill=WHITE, anchor="mm")
    d.text((W / 2 - 20, y0 + 128), "situationship", font=F(30, False), fill=(20, 20, 25), anchor="mm")
    emoji(img if False else L, "fire", (W / 2 + 120, y0 + 128), 32)
    msg = "Come over. I'm alone."
    typed = clamp((t - (B["come"] - 0.5)) / 1.2)
    shown = msg[:int(len(msg) * typed)]
    sent = t >= B["send"]
    if sent:
        bw = d.textlength(msg, font=F(46)) + 70
        bx1 = x1 - 40; bx0 = bx1 - bw; by0 = y0 + 700; by1 = by0 + 100
        rrect(d, (bx0, by0, bx1, by1), 44, IBLUE + (255,))
        d.text(((bx0 + bx1) / 2, (by0 + by1) / 2), msg, font=F(46), fill=WHITE, anchor="mm")
        d.text((bx1 - 10, by1 + 30), "Delivered", font=F(26, False), fill=(140, 140, 150), anchor="rm")
    rrect(d, (x0 + 30, y1 - 120, x1 - 30, y1 - 40), 40, (255, 255, 255, 255), outline=(200, 200, 205), width=3)
    d.text((x0 + 70, y1 - 80), shown if not sent else "", font=F(40), fill=(20, 20, 25), anchor="lm")
    d.ellipse((x1 - 110, y1 - 112, x1 - 46, y1 - 48), fill=IBLUE + (255,))
    if a < 1:
        L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L)


def bug(img, t, t0, t1, txt, col=XRED):
    """broadcast lower third"""
    if not (t0 <= t < t1):
        return
    p = ease_out_back(clamp((t - t0) / 0.3))
    L, d = layer()
    x = int(-900 + 960 * p)
    d.rectangle((x, 300, x + 900, 400), fill=NAVY + (240,)); d.rectangle((x, 300, x + 20, 400), fill=col + (255,))
    d.text((x + 50, 350), txt, font=F(48), fill=WHITE, anchor="lm")
    img.alpha_composite(L)


def replay_fx(img, t):
    if not (B["jumbo"] <= t < B["tylersays"] or B["elbow"] - 0.1 <= t < B["s04"]):
        return
    L, d = layer()
    for y in range(0, H, 6):
        d.line((0, y, W, y), fill=(0, 0, 0, 26))
    rrect(d, (60, 120, 520, 210), 20, XRED + (235,))
    d.text((290, 165), "INSTANT REPLAY", font=F(44), fill=WHITE, anchor="mm")
    d.text((W - 70, 165), "SLO-MO", font=F(40), fill=GOLDY, anchor="rm")
    t_fr = B["hitsend"] - 0.2 if t < B["tylersays"] else B["elbow"] - 0.1
    fr = t >= t_fr                                         # the freeze + the circle on the elbow
    if fr:
        k = clamp((t - t_fr) / 0.4)
        r = 120
        d.arc((ELBOW_XY[0] - r, ELBOW_XY[1] - r, ELBOW_XY[0] + r, ELBOW_XY[1] + r), -90, -90 + 360 * k, fill=GOLDY + (255,), width=12)
        if k >= 1:
            d.text((ELBOW_XY[0], ELBOW_XY[1] + r + 50), "ELBOW", font=F(54), fill=GOLDY, anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
    img.alpha_composite(L)


ELBOW_XY = (537, 822)


def linda_card(img, t):
    """the ref's phone: BIG LINDA, her photo in the same glasses"""
    if not (B["linda"] - 0.2 <= t < B["headset"]):
        return
    p = ease_out_back(clamp((t - (B["linda"] - 0.2)) / 0.35))
    L, d = layer()
    x0, y0, x1, y1 = 190, int(1700 - 1430 * p), 890, int(1700 - 1430 * p) + 860
    rrect(d, (x0 - 16, y0 - 16, x1 + 16, y1 + 16), 64, (15, 15, 18, 255))
    rrect(d, (x0, y0, x1, y1), 50, (28, 28, 34, 255))
    d.text((W / 2, y0 + 90), "incoming call...", font=F(36, False), fill=(190, 190, 200), anchor="mm")
    cx, cy, cr = W / 2, y0 + 330, 175
    img.alpha_composite(L); L, d = layer()
    if LINDA_PHOTO is not None:
        ph = LINDA_PHOTO.resize((2 * cr, 2 * cr)); m = Image.new("L", ph.size, 0); ImageDraw.Draw(m).ellipse((0, 0, 2 * cr, 2 * cr), fill=255)
        ph.putalpha(m); img.alpha_composite(ph, (int(cx - cr), int(cy - cr)))
    d.text((W / 2 - 40, y0 + 590), "BIG LINDA", font=F(84), fill=WHITE, anchor="mm")
    img.alpha_composite(L)
    emoji(img, "lips", (W / 2 + 225, y0 + 590), 92)
    L, d = layer()
    for i, (cc, lab) in enumerate(((XRED, "decline"), ((40, 200, 90), "accept"))):
        bx = W / 2 + (-170 if i == 0 else 170)
        d.ellipse((bx - 62, y1 - 200, bx + 62, y1 - 76), fill=cc + (255,))
        d.text((bx, y1 - 40), lab, font=F(30, False), fill=(200, 200, 210), anchor="mm")
    img.alpha_composite(L)


LINDA_PHOTO = None


def _load_linda():
    """crop Grandma's face out of one of our own rendered frames for her contact photo"""
    global LINDA_PHOTO
    try:
        d = f"{FR}/s01_text"
        fs = sorted(f for f in os.listdir(d) if f[:4].isdigit())
        n = int(5.6 * FPS)
        cand = [f for f in fs if int(f[:4]) <= n]
        im = Image.open(f"{d}/{cand[-1]}").convert("RGB")
        w, h = im.size
        LINDA_PHOTO = im.crop((int(w * 0.46), int(h * 0.29), int(w * 0.82), int(h * 0.29) + int(w * 0.36))).convert("RGBA")
    except Exception as e:
        print("no linda photo", e)


_load_linda()


def flash(img, t, t0, dur=0.2, peak=230, col=(255, 255, 255)):
    if t0 <= t < t0 + dur:
        a = int(peak * (1 - (t - t0) / dur))
        img.alpha_composite(Image.new("RGBA", img.size, col + (a,)))


def blackout(img, t):
    t0 = B["step"] + 1.1
    if t >= t0:
        img.alpha_composite(Image.new("RGBA", img.size, (0, 0, 0, 255 if t >= t0 + 0.05 else 128)))


def overlays(img, t):
    phone_ui(img, t)
    flash(img, t, B["cereal"], 0.15, 160)
    stamp(img, t, B["cereal"], B["s02"], "CHALLENGE!", XRED, y=760, size=180, rot=-6)
    bug(img, t, B["challenging"] - 0.2, B["wall"] - 0.1, "CHALLENGED: \"I'M ALONE\"")
    flash(img, t, B["wall"] + 1.25, 0.15, 160)
    bug(img, t, B["wall"] + 1.4, B["s03"], "UNDER REVIEW", GOLDY)
    replay_fx(img, t)
    bug(img, t, B["bounds"] - 0.3, B["s04"], "RULING: ELBOW IN BOUNDS", GOLDY)
    linda_card(img, t)
    bug(img, t, B["review"] - 0.2, B["s05"], "AFTER FURTHER REVIEW...", GOLDY)
    flash(img, t, B["second"] + 0.95, 0.15, 160)
    stamp(img, t, B["second"] + 0.95, B["sit"], "2ND CHALLENGE", XRED, y=760, size=118, rot=5)
    stamp(img, t, B["step"], B["step"] + 1.1, "STEP-GRANDPA", GOLDY, y=760, size=112, rot=-5)
    blackout(img, t)


def frame(T):
    t = E.new_to_old(T)
    img = base_frame(t, T).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev24_{float(x):05.1f}.jpg", quality=85)
        sys.exit()
    n = int(E.new_dur() * FPS)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-vf", "unsharp=5:5:0.4", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", f"{BASE}/video_silent.mp4"]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i / FPS).tobytes())
        if i % 240 == 0:
            print(i, n, flush=True)
    p.stdin.close(); p.wait()
    print("done")
