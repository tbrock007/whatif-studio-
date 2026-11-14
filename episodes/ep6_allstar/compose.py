"""Ep6 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
import json, os, subprocess, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from overlays import *
import overlays as OV
from PIL import ImageEnhance


def clamp(u):
    return max(0.0, min(1.0, u))


BASE = os.path.dirname(os.path.abspath(__file__))
FR = os.environ.get("FRAMES", f"{BASE}/frames")
TM = json.load(open(f"{BASE}/timing.json"))
B = json.load(open(f"{BASE}/beats.json"))
DUR = TM[-1]["end"] + 0.35
from edl import EDL
E = EDL(BASE, DUR)
SHOTS = [("s01_hook", 0.0), ("s02_luka", B["s02"]), ("s03_wemby", B["s03"]), ("s04_jokic", B["s04"]), ("s05_dual", B["s05"]), ("s06_end", B["s06"])]
OV.CAP["start"] = 3.0
CHUNKS = caption_chunks(TM)
PINK = (235, 120, 110); WEST = (200, 25, 35); GREY = (90, 95, 110)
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
    return ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.1)).enhance(1.12)


def layer():
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); return L, ImageDraw.Draw(L)


def title(img, t):
    if t >= 3.0:
        return
    a = fade(t, -1, 3.0, 0.25)
    L, d = layer()
    rows = [("GARY", PINK, 0.1, 130), ("vs", GOLD, 0.6, 70), ("THE NBA", WHITE, 1.0, 100), ("ALL-STAR GAME", WEST, 1.4, 104)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 300 + i * 130), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    if a < 1:
        L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L)


def hud(img, t):
    if not (B["s02"] <= t < B["s06"]):
        return
    L, d = layer()
    y = 120 + (1 - pop(t, B["s02"], 0.35)) * -80
    rrect(d, (60, y, 1020, y + 140), 24, (10, 12, 26, 235))
    rrect(d, (60, y, 330, y + 140), 24, PINK + (255,)); d.rectangle((300, y, 330, y + 140), fill=PINK + (255,))
    d.text((90, y + 45), "GARY", font=F(40), fill=WHITE, anchor="lm")
    d.text((310, y + 75), "0", font=F(92), fill=WHITE, anchor="rm")
    d.rectangle((330, y, 600, y + 140), fill=WEST + (255,))
    d.text((360, y + 45), "WEST", font=F(40), fill=WHITE, anchor="lm")
    west = "2" if t >= B["jokic_layup"] + 0.9 else "0"
    d.text((580, y + 75), west, font=F(92), fill=WHITE, anchor="rm")
    status = "ALL-STAR GAME" if t < B["s05"] else ("WEST TEAM: AIRBORNE" if t >= B["dual_blow"] else "UH OH")
    d.text((630, y + 45), "LIVE", font=F(40), fill=GOLD, anchor="lm")
    d.text((630, y + 100), status, font=F(26, False), fill=(190, 195, 215), anchor="lm")
    img.alpha_composite(L)


def overlays(img, t):
    title(img, t)
    card(img, t, B["visor"] - 0.2, B["five"], "GARY", PINK, [(B["visor"], "Visor", "Yes"), (B["visor"] + 0.9, "Blower", "200 mph"),
                                                           (B["visor"] + 1.8, "Fucks given", "0")], y=170)
    tag(img, t, B["five"], B["s02"] - 0.1, "5 ALL-STARS  vs  1 GARY", WEST, (W / 2, 420), size=56)
    hud(img, t)
    stamp(img, t, B["luka_blow"] + 0.15, B["luka_blow"] + 1.8, "RETURN TO SENDER", RED, y=760, size=110, rot=-5)
    tag(img, t, B["luka_blow"] + 2.4, B["s03"] - 0.2, "REF: DOESN'T EXIST", GREY, (W / 2, 420))
    tag(img, t, B["s03"] + 0.4, B["wemby_dunk"], "WINGSPAN: 8 FT", WEST, (W / 2, 420))
    stamp(img, t, B["wemby_blow"] + 0.3, B["wemby_blow"] + 2.4, "TUBE MAN MODE", PINK, y=760, size=120, rot=4)
    tag(img, t, B["jokic_in"] + 1.4, B["jokic_layup"] - 0.4, "WIND: NOT REAL TO HIM", GREY, (W / 2, 420))
    stamp(img, t, B["jokic_layup"] + 1.0, B["jokic_layup"] + 2.4, "GARY IS SHOOK", RED, y=760, size=110, rot=-4)
    stamp(img, t, B["dual_pull"] + 0.3, B["dual_blow"] + 0.3, "DUAL WIELD", GOLD, y=760, size=150, rot=-6)
    tag(img, t, B["dual_blow"] + 1.6, B["s06"] - 0.2, "SECTION 300: +5 ALL-STARS", WEST, (W / 2, 420))
    if B["final"] <= t:
        L, d = layer()
        p = pop(t, B["final"] + 0.1, 0.35)
        rrect(d, (120, 230, 960, 470), 30, (10, 12, 26, int(235 * p)))
        d.text((W / 2, 285), "ALL-STAR MVP", font=F(46), fill=(190, 195, 215, int(255 * p)), anchor="mm")
        d.text((W / 2, 385), "GARY", font=F(int(96 * (0.6 + 0.4 * p))), fill=PINK + (int(255 * p),), anchor="mm")
        img.alpha_composite(L)
    stamp(img, t, B["trophy_off"] + 0.2, B["trophy_off"] + 2.0, "TROPHY: YEETED", RED, y=820, size=110, rot=5)


def frame(T):
    t = E.new_to_old(T)
    img = base_frame(t, T).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev6_{float(x):05.1f}.jpg", quality=85)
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
