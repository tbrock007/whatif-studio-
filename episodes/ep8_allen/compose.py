"""Ep8 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
import json, os, subprocess, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from overlays import *
import overlays as OV
from PIL import ImageEnhance

BASE = os.path.dirname(os.path.abspath(__file__))
FR = os.environ.get("FRAMES", f"{BASE}/frames")
TM = json.load(open(f"{BASE}/timing.json"))
B = json.load(open(f"{BASE}/beats.json"))
DUR = TM[-1]["end"] + 0.35
from edl import EDL
E = EDL(BASE, DUR)
SHOTS = [("s01_hook", 0.0), ("s02_first", B["s02"]), ("s03_tower", B["s03"]), ("s04_van", B["s04"]), ("s05_goose", B["s05"]), ("s06_post", B["s06"]), ("s07_end", B["s07"])]
OV.CAP["start"] = 3.0
CHUNKS = caption_chunks(TM)
BILL = (0, 60, 160); BRED = (200, 20, 35); JET = (20, 90, 50); GREY = (90, 95, 110)
HURDLES = sorted([B[k] for k in ("hc1", "hc2", "hc3", "hc4", "h1", "h2", "h3", "h4", "h5", "h6", "h7", "h8", "h9", "h10")])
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


def title(img, t):
    if t >= 3.0:
        return
    a = fade(t, -1, 3.0, 0.25)
    L, d = layer()
    rows = [("JOSH ALLEN", BILL, 0.1, 120), ("vs", GOLD, 0.6, 70), ("EVERYTHING", BRED, 1.0, 120), ("(HURDLES ONLY)", WHITE, 1.4, 70)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 300 + i * 135), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    if a < 1:
        L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L)


def hud(img, t):
    if not (B["s02"] <= t < B["s07"]):
        return
    L, d = layer()
    y = 120 + (1 - pop(t, B["s02"], 0.35)) * -80
    bills = "7" if t >= B["td"] else "0"
    rrect(d, (60, y, 1020, y + 140), 24, (10, 12, 26, 235))
    rrect(d, (60, y, 330, y + 140), 24, BILL + (255,)); d.rectangle((300, y, 330, y + 140), fill=BILL + (255,))
    d.text((90, y + 45), "BILLS", font=F(40), fill=WHITE, anchor="lm"); d.text((310, y + 75), bills, font=F(92), fill=WHITE, anchor="rm")
    d.rectangle((330, y, 600, y + 140), fill=JET + (255,))
    d.text((360, y + 45), "JETS", font=F(40), fill=WHITE, anchor="lm"); d.text((580, y + 75), "0", font=F(92), fill=WHITE, anchor="rm")
    spot = [(B["s02"], "OWN 25"), (B["s03"], "MIDFIELD"), (B["s04"], "OPP 20"), (B["s05"], "OPP 15"), (B["s06"], "GOAL LINE"), (B["td"], "TOUCHDOWN")]
    txt = [s for a, s in spot if t >= a][-1]
    d.text((630, y + 45), "1ST & 10" if t < B["td"] else "FINAL-ISH", font=F(40), fill=GOLD, anchor="lm")
    d.text((630, y + 100), txt, font=F(26, False), fill=(190, 195, 215), anchor="lm")
    img.alpha_composite(L)


def counter(img, t):
    """running hurdle count, bumps on every apex"""
    if t < B["hc1"] - 0.2:
        return
    n = sum(1 for h in HURDLES if t >= h)
    L, d = layer()
    last = max([h for h in HURDLES if t >= h], default=-9)
    p = 1 + 0.35 * max(0.0, 1 - (t - last) / 0.3)
    yb = 300 if B["s02"] <= t < B["s07"] else 120
    rrect(d, (680, yb, 1020, yb + 110), 22, (250, 210, 20, 235))
    d.text((700, yb + 55), "HURDLES", font=F(34), fill=(15, 15, 20), anchor="lm")
    d.text((1000, yb + 55), str(n), font=F(int(64 * p)), fill=(15, 15, 20), anchor="rm")
    img.alpha_composite(L)


def replay(img, t, a, b):
    if a <= t < b and (t * 2) % 1 < 0.75:
        L, d = layer()
        rrect(d, (60, 1300, 330, 1380), 18, (200, 20, 35, 230))
        d.text((195, 1340), "REPLAY", font=F(44), fill=WHITE, anchor="mm")
        img.alpha_composite(L)


def overlays(img, t):
    title(img, t)
    hud(img, t)
    counter(img, t)
    tag(img, t, B["hc1"] - 0.3, B["hc2"] - 0.4, "COOLER", GREY, (W / 2, 470), size=60)
    tag(img, t, B["hc2"] - 0.3, B["hc3"] - 0.4, "TEAMMATE", BILL, (W / 2, 470), size=60)
    tag(img, t, B["hc3"] - 0.3, B["hc4"] - 0.4, "TACKLING DUMMY", BRED, (W / 2, 470), size=60)
    tag(img, t, B["hc4"] - 0.3, B["bills"], "A GOOSE?", GREY, (W / 2, 470), size=60)
    stamp(img, t, B["h1"] - 0.1, B["replay1"] - 0.1, "HURDLED", BRED, y=760, size=150, rot=-6)
    replay(img, t, B["replay1"], B["s03"])
    tag(img, t, B["tilt"] + 0.3, B["tower_wide"], "JETS DEFENSIVE SCHEME: TOWER", JET, (W / 2, 470))
    stamp(img, t, B["h2"] - 0.2, B["s04"] - 0.2, "OVER THE TOWER", GOLD, y=760, size=120, rot=5)
    stamp(img, t, B["h3"] - 0.1, B["replay3"], "CLEARED", BRED, y=760, size=150, rot=-6)
    replay(img, t, B["replay3"], B["cry"])
    tag(img, t, B["cry"] + 0.2, B["s05"], "DRIVER: EMOTIONALLY DESTROYED", GREY, (W / 2, 470))
    tag(img, t, B["ref_reveal"], B["call"], "REF: STILL A GOOSE", GREY, (W / 2, 470))
    if B["call"] <= t < B["h4"] - 0.6:          # the call, ref-mic style
        L, d = layer()
        p = pop(t, B["call"], 0.3)
        rrect(d, (90, 1450, 990, 1640), 26, (250, 210, 20, int(240 * p)))
        d.text((W / 2, 1505), "UNSPORTSMANLIKE HURDLING", font=F(52), fill=(15, 15, 20, int(255 * p)), anchor="mm")
        d.text((W / 2, 1585), "#17, OFFENSE  ·  15 YARDS", font=F(40, False), fill=(15, 15, 20, int(255 * p)), anchor="mm")
        img.alpha_composite(L)
    stamp(img, t, B["h4"] - 0.1, B["s06"] - 0.2, "HURDLED THE REF", BRED, y=760, size=120, rot=-5)
    tag(img, t, B["look_post"] + 0.3, 49.2, "NOTHING LEFT TO HURDLE?", GREY, (W / 2, 470))
    replay(img, t, B["replay5"], B["td"])
    stamp(img, t, B["td"], B["s07"] - 0.1, "TOUCHDOWN", GOLD, y=760, size=150, rot=-5)
    stamp(img, t, B["h9"] - 0.1, B["tranq"] + 0.8, "4 TEAMMATES", BRED, y=760, size=130, rot=6)
    if t >= B["tranq"] + 1.0:
        L, d = layer()
        p = pop(t, B["tranq"] + 1.0, 0.35)
        rrect(d, (120, 230, 960, 470), 30, (10, 12, 26, int(235 * p)))
        d.text((W / 2, 285), "FINAL", font=F(46), fill=(190, 195, 215, int(255 * p)), anchor="mm")
        d.text((W / 2, 385), "BILLS 7  ·  JETS 0", font=F(int(76 * (0.6 + 0.4 * p))), fill=WHITE + (int(255 * p),), anchor="mm")
        img.alpha_composite(L)


def frame(T):
    t = E.new_to_old(T)
    img = base_frame(t, T).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev8_{float(x):05.1f}.jpg", quality=85)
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
