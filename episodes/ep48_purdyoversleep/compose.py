import math
"""Ep48 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
import json, os, subprocess, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from overlays import *
import overlays as OV
from PIL import ImageEnhance

BASE = os.path.dirname(os.path.abspath(__file__))
FR = os.environ.get("FRAMES", f"{BASE}/frames")
TM = json.load(open(f"{BASE}/timing.json"))
WJ = json.load(open(f"{BASE}/words.json"))
LS = {ln["id"]: ln["start"] for ln in TM}


def Wt(lid, word, nth=0):
    hits = [s for s, e, w in WJ.get(lid, []) if word.lower() in w.lower()]
    return LS[lid] + hits[min(nth, len(hits) - 1)] if hits else LS[lid]


DUR = TM[-1]["end"] + 0.6
from edl import EDL
E = EDL(BASE, DUR)
SHOTS = [(n, a_) for n, a_, b_ in json.load(open(f"{BASE}/shots.json"))]
SHOUT = ("_nothing_",)
OV.CAP["start"] = 2.6; OV.CAP["y"] = 1400


def word_chunks(max_words=2):
    """captions from the real word timestamps; the FUCKING BRILLIANT shouts are left to the stamp"""
    words = []
    for ln in TM:
        if ln["id"].endswith(SHOUT):
            continue
        for s, e, w in WJ[ln["id"]]:
            s, e = ln["start"] + s, ln["start"] + e
            words.append(dict(w=w.lstrip("-"), s=s, e=e, line=ln["id"]))
    chunks, cur = [], []
    for wd in words:
        if cur and (cur[-1]["line"] != wd["line"] or len(cur) == max_words or cur[-1]["w"][-1] in ".?!,"):
            chunks.append(cur); cur = []
        cur.append(wd)
    chunks.append(cur)
    for i, c in enumerate(chunks):
        c_end = chunks[i + 1][0]["s"] if i + 1 < len(chunks) else c[-1]["e"] + 0.6
        for wd in c:
            wd["chunk_end"] = min(c_end, c[-1]["e"] + 0.45)
    return chunks


CHUNKS = word_chunks()
GOLDY = (250, 200, 40); XRED = (215, 30, 40); DARK = (10, 12, 26); GRN = (40, 190, 80); WHITE_ = (245, 245, 245); PINK = (240, 90, 160)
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
    while i > 0 and not os.path.exists(f"{d}/{i:04d}.{ext}"):
        i -= 1
    return pixelate(load(f"{d}/{i:04d}.{ext}"))


PIX_W, PIX_COLORS = int(os.environ.get("PIX_W", "0")), int(os.environ.get("PIX_COLORS", "64"))


def pixelate(im):
    """retro pixel-art look: punch the colours, shrink to ~160 px wide, snap to a 64-colour palette, blow back up with
    hard pixel edges"""
    if not PIX_W:
        return ImageEnhance.Color(ImageEnhance.Contrast(im.resize((W, H), Image.LANCZOS)).enhance(1.12)).enhance(1.35)
    im = ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.15)).enhance(1.35)
    sm = im.resize((PIX_W, int(PIX_W * 16 / 9)), Image.BOX)
    sm = sm.quantize(colors=PIX_COLORS, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    return sm.resize((W, H), Image.NEAREST)


def layer():
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); return L, ImageDraw.Draw(L)


def clamp(u):
    return max(0.0, min(1.0, u))


def title(img, t):
    end = Wt("00_hook", "kickoff") - 0.1
    if t >= end:
        return
    a = fade(t, -1, end, 0.25)
    L_, d = layer()
    rows = [("WHAT IF", WHITE, 0.1, 96), ("BROCK PURDY", (230, 60, 60), Wt("00_hook", "brock"), 100),
            ("OVERSLEPT ON", WHITE, Wt("00_hook", "overslept"), 86), ("SUPER BOWL SUNDAY?", (240, 200, 90), Wt("00_hook", "super"), 80)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 300 + i * 125), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    if a < 1:
        L_.putalpha(L_.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L_)


def remaining(t):
    """seconds to kickoff, as the HUD shows it (the clock runs a lot faster than real time)"""
    keys = [(Wt("00_hook", "kickoff"), 1800), (LS["01_wake"], 1795), (LS["02_uber"], 1720), (LS["03_greenbay"] - 0.2, 1180),
            (LS["03_greenbay"], 862), (LS["04_plow"], 790), (LS["05_goose"] - 0.2, 260), (LS["05_goose"], 195),
            (LS["06_tunnel"] - 0.2, 62), (Wt("06_tunnel", "kickoff"), 0)]
    if t <= keys[0][0]:
        return 1800
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * clamp((t - t0) / max(1e-3, t1 - t0))
    return 0


def hud(img, t):
    if t < Wt("00_hook", "kickoff") - 0.1:
        return
    r = remaining(t)
    if t > Wt("07_end", "touchdown"):
        v, col = "TOUCHDOWN", (255, 215, 80)
    elif r <= 0:
        v, col = "KICKOFF!", (255, 80, 80)
    else:
        v, col = f"{int(r) // 60}:{int(r) % 60:02d}", ((255, 80, 80) if r < 300 else WHITE)
    L_, d = layer()
    d.rounded_rectangle((W / 2 - 290, 96, W / 2 + 290, 290), 34, fill=(30, 10, 12, 215), outline=(230, 60, 60, 255), width=6)
    d.text((W / 2, 138), "KICKOFF IN", font=F(44), fill=(240, 200, 90), anchor="mm")
    shake = 4 * math.sin(t * 50) if 0 < r < 300 else 0
    d.text((W / 2 + shake, 218), v, font=F(92 if len(v) < 8 else 74), fill=col, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
    img.alpha_composite(L_)


RED_ = (225, 40, 40); GOLD_ = (230, 170, 40); BLU_ = (60, 110, 230)


def overlays(img, t):
    title(img, t)
    hud(img, t)
    stamp(img, t, Wt("01_wake", "fuck"), Wt("01_wake", "falls") - 0.1, "OH F*CK", RED_, y=640, size=160, rot=-4)
    stamp(img, t, Wt("02_uber", "raccoon"), Wt("02_uber", "and") - 0.1, "DRIVER: RACCOON", (90, 90, 100), y=640, size=110, rot=4)
    stamp(img, t, Wt("02_uber", "wrong"), LS["03_greenbay"] - 0.15, "WRONG STADIUM", RED_, y=640, size=120, rot=-4)
    stamp(img, t, Wt("03_greenbay", "state"), LS["04_plow"] - 0.15, "WRONG STATE", RED_, y=640, size=130, rot=4)
    stamp(img, t, Wt("04_plow", "ninety"), Wt("04_plow", "snow", 1) - 0.1, "90 MPH", GOLD_, y=640, size=170, rot=-4)
    stamp(img, t, Wt("04_plow", "billboard"), LS["05_goose"] - 0.15, "BILLBOARD DOWN", GOLD_, y=640, size=115, rot=4)
    stamp(img, t, Wt("05_goose", "cop"), Wt("05_goose", "ticket") - 0.1, "OFFICER GOOSE", BLU_, y=640, size=125, rot=-4)
    stamp(img, t, Wt("05_goose", "ticket"), LS["06_tunnel"] - 0.15, "TICKET: $9,000", BLU_, y=640, size=115, rot=4)
    stamp(img, t, Wt("06_tunnel", "crocs"), LS["07_end"] - 0.15, "CROCS", (90, 200, 60), y=640, size=180, rot=-5)
    stamp(img, t, Wt("07_end", "touchdown"), Wt("07_end", "then") - 0.1, "TOUCHDOWN", (60, 200, 90), y=640, size=150, rot=4)
    stamp(img, t, Wt("07_end", "sleep"), DUR, "ZZZ", BLU_, y=640, size=180, rot=-4)


def frame(T):
    t = E.new_to_old(T)
    img = base_frame(t, T).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev48_{float(x):05.1f}.jpg", quality=85)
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
