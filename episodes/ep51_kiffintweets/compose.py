import math
"""Ep50 compositor: renders + overlays + captions -> video_silent.mp4.  python3 compose.py [preview_times...]"""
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
LE = {ln["id"]: ln["end"] for ln in TM}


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
    end = LS["01_tweet1"] - 0.1
    if t >= end:
        return
    a = fade(t, -1, end, 0.25)
    L_, d = layer()
    rows = [("WHAT IF", WHITE, 0.1, 96), ("LANE KIFFIN", (255, 200, 50), Wt("00_hook", "kiffin"), 104),
            ("CALLED EVERY PLAY", WHITE, Wt("00_hook", "every"), 78), ("ON TWITTER?", (110, 190, 255), Wt("00_hook", "twitter"), 104)]
    for i, (txt, col, t0, sz) in enumerate(rows):
        p = pop(t, t0, 0.3)
        if p > 0:
            d.text((W / 2, 300 + i * 125), txt, font=F(int(sz * (0.4 + 0.6 * p))), fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
    if a < 1:
        L_.putalpha(L_.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L_)


PUR = (110, 40, 170); BLUE = (29, 155, 240)


def tweet(img, t, t0, t1, name, handle, text, col=PUR, stats=None, quote=None):
    if not (t0 <= t < t1):
        return
    p = pop(t, t0, 0.25)
    L_, d = layer()
    x0, x1, y0 = 70, W - 70, 330
    lines = []
    for para in text.split("\n"):
        cur = ""
        for wd in para.split():
            tryl = (cur + " " + wd).strip()
            if d.textlength(tryl, font=F(54)) > x1 - x0 - 80:
                lines.append(cur); cur = wd
            else:
                cur = tryl
        lines.append(cur)
    h = 150 + 70 * len(lines) + (150 if quote else 0) + (70 if stats else 0)
    d.rounded_rectangle((x0, y0, x1, y0 + h), 36, fill=(255, 255, 255, 245), outline=(30, 30, 30, 255), width=5)
    d.ellipse((x0 + 34, y0 + 30, x0 + 124, y0 + 120), fill=col)
    d.text((x0 + 79, y0 + 75), name[0], font=F(56), fill=WHITE, anchor="mm")
    d.text((x0 + 145, y0 + 52), name, font=F(46), fill=(15, 15, 15), anchor="lm")
    d.text((x0 + 145, y0 + 100), handle, font=F(36), fill=(110, 110, 110), anchor="lm")
    y = y0 + 150
    for ln in lines:
        d.text((x0 + 40, y + 30), ln, font=F(54), fill=(15, 15, 15), anchor="lm"); y += 70
    if quote:
        d.rounded_rectangle((x0 + 34, y + 6, x1 - 34, y + 136), 22, outline=(170, 170, 170, 255), width=4)
        d.text((x0 + 64, y + 44), quote[0], font=F(34), fill=(110, 110, 110), anchor="lm")
        d.text((x0 + 64, y + 96), quote[1], font=F(40), fill=(15, 15, 15), anchor="lm")
        y += 150
    if stats:
        d.text((x0 + 40, y + 30), stats, font=F(40), fill=(110, 110, 110), anchor="lm")
    if p < 1:
        L_ = L_.resize((max(1, int(W * (0.6 + 0.4 * p))), max(1, int(H * (0.6 + 0.4 * p)))))
        C = Image.new("RGBA", (W, H), (0, 0, 0, 0)); C.alpha_composite(L_, ((W - L_.width) // 2, int(y0 * (1 - (0.6 + 0.4 * p))) )); L_ = C
    img.alpha_composite(L_)


def hud(img, t):
    if t < Wt("01_tweet1", "stuffed") or t >= LS["03_subtweet"] - 0.1:
        return
    n = sum(1 for s_ in (Wt("01_tweet1", "stuffed"), Wt("02_tweet2", "picked")) if t >= s_)
    L_, d = layer()
    d.rounded_rectangle((W / 2 - 300, 96, W / 2 + 300, 290), 34, fill=(40, 10, 60, 215), outline=(255, 200, 50, 255), width=6)
    d.text((W / 2, 138), "PLAYS LEAKED", font=F(40), fill=(255, 200, 50), anchor="mm")
    d.text((W / 2, 218), f"{n} / {n}", font=F(96), fill=WHITE, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
    img.alpha_composite(L_)


GOLD_ = (245, 190, 40); RED_ = (225, 40, 40); GRN_ = (40, 170, 90)
K = ("Lane Kiffin", "@LaneKiffin")


def overlays(img, t):
    title(img, t)
    hud(img, t)
    tweet(img, t, Wt("01_tweet1", "tweets"), Wt("01_tweet1", "stuffed") - 0.1, *K, "RB up the middle. dont tell anyone", stats="1.2M views")
    tweet(img, t, Wt("02_tweet2", "tweets"), Wt("02_tweet2", "picked") - 0.1, *K, "deep ball. trust me", stats="2.8M views")
    tweet(img, t, Wt("03_subtweet", "subtweeting"), Wt("03_subtweet", "linebacker", 1) + 0.6, *K, "some linebackers cant read lol", stats="4.1M views")
    tweet(img, t, Wt("04_ratio", "quote"), LS["05_leave"] - 0.15, "Def. Coordinator", "@DCthatReads", "thanks for the play call coach",
          col=RED_, quote=("Lane Kiffin @LaneKiffin", "deep ball. trust me"), stats="Coach: 3 likes   DC: 412K likes")
    tweet(img, t, Wt("05_leave", "one"), Wt("05_leave", "leaving") - 0.1, *K, "Thank you LSU.\nOn to the next one", stats="9.9M views")
    stamp(img, t, Wt("01_tweet1", "stuffed"), LS["02_tweet2"] - 0.15, "STUFFED", RED_, y=1000, size=170, rot=-4)
    stamp(img, t, Wt("02_tweet2", "picked"), LS["03_subtweet"] - 0.15, "PICKED", RED_, y=1000, size=170, rot=4)
    stamp(img, t, Wt("03_subtweet", "crying"), LS["04_ratio"] - 0.15, "EMOTIONAL DAMAGE", BLUE, y=1000, size=110, rot=-4)
    stamp(img, t, Wt("04_ratio", "ratioed"), LS["05_leave"] - 0.15, "RATIOED", RED_, y=1180, size=170, rot=4)
    stamp(img, t, Wt("05_leave", "leaving"), LS["06_end"] - 0.15, "MID GAME", GOLD_, y=640, size=150, rot=-4)
    stamp(img, t, Wt("06_end", "slaps"), DUR, "HONK", WHITE, y=640, size=190, rot=4)


def frame(T):
    t = E.new_to_old(T)
    img = base_frame(t, T).convert("RGBA")
    overlays(img, t)
    draw_captions(img, t, CHUNKS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            frame(E.old_to_new(float(x))).resize((540, 960)).save(f"/tmp/prev51_{float(x):05.1f}.jpg", quality=85)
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
