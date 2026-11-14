"""Ep5 compositor: renders + video-game HUD + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
import json, os, subprocess, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from overlays import *
import overlays as OV
from PIL import ImageEnhance


def lerp(a, b, u):
    return a + (b - a) * u


def clamp(u):
    return max(0.0, min(1.0, u))


BASE = os.path.dirname(os.path.abspath(__file__))
FR = os.environ.get("FRAMES", f"{BASE}/frames")
TM = json.load(open(f"{BASE}/timing.json"))
DUR = TM[-1]["end"] + 0.35
from edl import EDL
E = EDL(BASE, DUR)
SHOTS = [("s01_hook", 0.0), ("s02_redlight", 11.5), ("s03_merge", 29.6), ("s04_cone", 44.55), ("s05_prius", 55.45), ("s06_end", 76.7)]
OV.CAP["start"] = 3.0
CHUNKS = caption_chunks(TM)
GREEN = (60, 205, 90); PURPLE = (120, 60, 200); CONE = (255, 110, 20); GREY = (90, 95, 110); DARK = (10, 12, 26)
BOSSES = [(11.5, 29.6, "BOSS 1", "THE RED LIGHT", RED), (29.6, 44.55, "BOSS 2", "THE MERGE", PURPLE),
          (44.55, 55.45, "MINI BOSS", "ONE CONE", CONE), (55.45, 76.7, "FINAL BOSS", "THE PRIUS", (160, 165, 175))]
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
    n = 1 + max(int(f[:4]) for f in os.listdir(d) if f[:4].isdigit())   # highest frame index (works on twos too)
    i = max(0, min(int(round((T - E.old_to_new(a)) * FPS)), n - 1))
    ext = "jpg" if os.path.exists(f"{d}/0000.jpg") else "png"
    while i > 0 and not os.path.exists(f"{d}/{i:04d}.{ext}"):   # rendered on twos: hold the previous frame
        i -= 1
    im = load(f"{d}/{i:04d}.{ext}").resize((W, H), Image.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.2); im = ImageEnhance.Color(im).enhance(1.22)   # EEVEE daylight reads washed out
    return ImageEnhance.Brightness(im).enhance(0.93)


def layer():
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); return L, ImageDraw.Draw(L)


def title(img, t):
    if t >= 3.0:
        return
    a = fade(t, -1, 3.0, 0.25)
    L, d = layer()
    rows = [("WHAT IF YOUR", WHITE, 0.1, 84), ("COMMUTE", WHITE, 0.5, 120), ("HAD", GOLD, 0.9, 70), ("BOSS FIGHTS", RED, 1.3, 128)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 300 + i * 135), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    if (t * 2.5) % 1 < 0.6 and t > 1.6:
        d.text((W / 2, 1000), "PRESS START", font=F(56), fill=WHITE, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
    if a < 1:
        L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L)


def kevin_hp(t):
    """Kevin's patience bar, chipped by each boss, zeroed by the critical hit"""
    keys = [(11.5, 100), (16.6, 92), (19.9, 84), (24.0, 72), (28.0, 60), (34.6, 52), (41.6, 40), (44.0, 32), (49.0, 28),
            (55.0, 20), (63.6, 17), (67.6, 14), (71.6, 11), (72.4, 0)]
    v = 100
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t0 <= t < t1:
            v = a + (b - a) * clamp((t - (t1 - 0.4)) / 0.4)   # drop in the last 0.4s before each key
            break
    else:
        v = keys[-1][1] if t >= keys[-1][0] else 100
    return v


def bar(d, x, y, w, h, frac, col, label, val_txt, right=False):
    rrect(d, (x, y, x + w, y + h + 52), 18, DARK + (225,))
    d.text((x + w - 20 if right else x + 20, y + 26), label, font=F(34), fill=WHITE, anchor="rm" if right else "lm")
    d.text((x + 20 if right else x + w - 20, y + 26), val_txt, font=F(26, False), fill=(200, 205, 220), anchor="lm" if right else "rm")
    bx0, by0, bx1, by1 = x + 18, y + 52, x + w - 18, y + 52 + h - 18
    d.rectangle((bx0, by0, bx1, by1), fill=(40, 40, 50, 255))
    fw = (bx1 - bx0) * clamp(frac)
    if fw > 0:
        if right:
            d.rectangle((bx1 - fw, by0, bx1, by1), fill=col + (255,))
        else:
            d.rectangle((bx0, by0, bx0 + fw, by1), fill=col + (255,))


def hud(img, t):
    if not (11.5 <= t < 76.7):
        return
    L, d = layer()
    hp = kevin_hp(t)
    shake = 8 * math.sin(t * 60) if any(k - 0.4 <= t < k for k in (16.6, 19.9, 24.0, 28.0, 41.6, 72.4)) else 0
    col = GREEN if hp > 50 else (GOLD if hp > 20 else RED)
    bar(d, 40 + shake, 110, 480, 50, hp / 100, col, "KEVIN", f"PATIENCE {int(hp)}")
    for t0, t1, kind, name, c in BOSSES:
        if t0 <= t < t1:
            inf = name == "THE RED LIGHT"
            hpb = 1.0
            bar(d, W - 520, 110, 480, 50, hpb, c, name, "HP: INFINITE" if inf else "HP: FULL", right=True)
    img.alpha_composite(L)


def boss_intro(img, t, t0, kind, name, col, dur=2.0):
    if not (t0 <= t < t0 + dur):
        return
    L, d = layer()
    p = pop(t, t0, 0.22); a = fade(t, t0, t0 + dur, 0.2)
    d.rectangle((0, 470, W, 830), fill=(0, 0, 0, int(170 * a)))
    d.text((W / 2, 545), kind, font=F(int(62 * p)), fill=GOLD + (int(255 * a),), anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
    d.text((W / 2, 680), name, font=F(int(128 * (0.5 + 0.5 * p))), fill=col + (int(255 * a),), anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    img.alpha_composite(L)


def dmg(img, t, t0, txt, xy, col=WHITE, size=90):
    """floating damage number"""
    if not (t0 <= t < t0 + 1.1):
        return
    u = (t - t0) / 1.1
    L, d = layer()
    al = int(255 * (1 - clamp((u - 0.6) / 0.4)))
    d.text((xy[0], xy[1] - 140 * u), txt, font=F(int(size * (0.6 + 0.4 * pop(t, t0, 0.15)))), fill=col + (al,), anchor="mm",
           stroke_width=9, stroke_fill=(0, 0, 0, al))
    img.alpha_composite(L)


def phone_card(img, t, t0, t1):
    if not (t0 <= t < t1):
        return
    L, d = layer()
    p = pop(t, t0, 0.3); y = 330 - (1 - p) * 200
    rrect(d, (90, y, 990, y + 230), 36, (245, 245, 248, 245))
    rrect(d, (125, y + 35, 205, y + 115), 18, (230, 60, 50, 255))
    d.text((165, y + 75), "31", font=F(40), fill=WHITE, anchor="mm")
    d.text((235, y + 55), "CALENDAR  ·  now", font=F(30, False), fill=(110, 110, 120), anchor="lm")
    d.text((235, y + 108), "Meeting canceled", font=F(46), fill=(20, 20, 25), anchor="lm")
    d.text((125, y + 175), "\"this could have been an email\"", font=F(36, False), fill=(60, 60, 70), anchor="lm")
    img.alpha_composite(L)


def game_over(img, t):
    if t < 83.3:
        return
    L, d = layer()
    p = pop(t, 83.3, 0.35)
    d.rectangle((0, 0, W, H), fill=(0, 0, 0, int(120 * p)))
    d.text((W / 2, 560), "GAME OVER", font=F(int(150 * (0.5 + 0.5 * p))), fill=RED, anchor="mm", stroke_width=14, stroke_fill=(0, 0, 0))
    if t > 84.0 and (t * 2) % 1 < 0.65:
        d.text((W / 2, 700), "CONTINUE?  10... 9...", font=F(54), fill=WHITE, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
    img.alpha_composite(L)


def overlays(img, t):
    title(img, t)
    stamp(img, t, 7.6, 8.9, "BOSS FIGHT", RED, y=720, size=170, rot=-6)
    card(img, t, 9.0, 11.4, "KEVIN", GREY, [(9.1, "Time", "8:52 AM"), (9.8, "Meeting", "9:00 AM"), (10.5, "Status", "LATE AS HELL")], y=200)
    hud(img, t)
    for t0, t1, kind, name, c in BOSSES:
        boss_intro(img, t, t0 + 0.15, kind, name, c, 2.2 if kind != "MINI BOSS" else 1.4)
    dmg(img, t, 15.9, "-0", (W / 2 + 120, 560))
    dmg(img, t, 17.8, "-0", (W / 2 + 120, 560))
    dmg(img, t, 19.4, "MISS", (W / 2 - 60, 600), GREY, 80)
    tag(img, t, 25.8, 27.6, "+1 ASSHOLE (NOT KEVIN)", GREEN, (W / 2, 420))
    tag(img, t, 31.9, 35.6, "SPEED: EXACTLY KEVIN'S", PURPLE, (W / 2, 420))
    stamp(img, t, 41.9, 44.3, "LET ME IN!", RED, y=760, size=130, rot=5)
    tag(img, t, 45.7, 46.8, "CONES: 1", CONE, (W / 2, 420), size=64)
    tag(img, t, 46.9, 49.3, "WORKERS: 0", GREY, (W / 2, 420), size=64)
    stamp(img, t, 50.4, 51.8, "EST. 2019", CONE, y=760, size=130, rot=-4)
    tag(img, t, 52.0, 55.3, "LANES CLOSED: 2", RED, (W / 2, 420), size=64)
    tag(img, t, 59.6, 62.5, "45 MPH  ·  FAST LANE", (160, 165, 175), (W / 2, 420))
    dmg(img, t, 62.8, "HONK!", (W / 2, 640), GOLD, 110)
    tag(img, t, 64.0, 65.3, "IT'S NOT VERY EFFECTIVE...", GREY, (W / 2, 420))
    dmg(img, t, 65.5, "BRIGHTS!", (W / 2, 640), GOLD, 110)
    dmg(img, t, 66.9, "-0", (W / 2 + 150, 560))
    tag(img, t, 68.4, 72.2, "BLINKER: ON  ·  6 MILES", CONE, (W / 2, 420))
    stamp(img, t, 72.4, 73.5, "CRITICAL HIT!", RED, y=760, size=140, rot=-7)
    stamp(img, t, 73.6, 76.5, "K.O.", RED, y=760, size=230, rot=4)
    tag(img, t, 79.4, 80.5, "PIT STAINS: CRITICAL", (90, 95, 110), (W / 2, 420))
    phone_card(img, t, 80.6, 83.2)
    game_over(img, t)


def frame(T):
    t = E.new_to_old(T)
    img = base_frame(t, T).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev_{float(x):05.1f}.jpg", quality=85)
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
