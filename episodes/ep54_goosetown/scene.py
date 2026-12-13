"""Ep54 dance shots in the PS2 kit (Cycles): the giant goose does the Macarena, everyone copies it beat for beat.
python3 scene.py times 3,10 <scale>  |  multi s:f0:f1,... <scale>  (frames -> $OUT_DIR/<shot>/NNNN.jpg)"""
import sys, os, json, math, time
KIT = os.environ.get("KIT_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit")
sys.path.insert(0, KIT)
import bpy
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
import ps2 as P
from mathutils import Vector, Euler, Quaternion, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("OUT_DIR", "/tmp/frames")
FPS = 24
TM = json.load(open(f"{HERE}/timing.json")); LS = {r["id"]: r["start"] for r in TM}
WJ = json.load(open(f"{HERE}/words.json"))


def W(lid, word, n=0):
    hits = [LS[lid] + x[0] for x in WJ[lid] if x[2].lower().strip(".,!?") == word]
    return hits[n]


MAC, CHS = "143_35", "103_08"

# ---------------------------------------------------------------- build
P.lights_and_sky(); P.town()
G = P.Goose("goose", 9.0)
DRV = P.Human("driver", 1.83, skin="dark", number=80, hair="bald")
FAV = P.Human("favre", 1.88, skin="light", number=4, hair="short", hair_col=(0.42, 0.38, 0.34), beard=True)
CLAY = P.Human("clay", 1.9, skin="pale", number=52, hair="long_blond", hair_col=(0.85, 0.68, 0.32), build=1.12)
ME = P.Human("me", 1.75, skin="light", hoodie=True, jersey=(0.08, 0.38, 0.18), hair="short", hair_col=(0.3, 0.2, 0.1), shoes=(0.95, 0.95, 0.95))
HEROES = [DRV, FAV, CLAY, ME]
FOLK = P.townsfolk([(-6.0, 2 - i * 2.4, 90) for i in range(7)] + [(6.0, 3 - i * 2.6, 270) for i in range(7)])
FLAKES = P.snowfall(450)
BALL = P.ico("ball", 0.11, (0, 0, -50), P.mat("ball", (0.38, 0.2, 0.1), 0.6), None, sub=2, scale=(1, 1.6, 1))
CAM = P.camera()
KEY = P.key_light((2.5, 5, 3), (0, 0, 1.3), 220)
P.render_setup(int(os.environ.get("RW", 576)), int(os.environ.get("RH", 1024)), int(os.environ.get("SAMPLES", 16)))


def park():
    for h in HEROES:
        h.place(0, 400, 0)
    BALL.location = (0, 0, -50)
    G.root.scale = (9.0,) * 3


def goose_rest(x, y, face=0.0):
    P.rest(G, x, y, face)


def goose_lean(x, y, target, face=0.0):
    """bend the giant goose (hips + neck pitch) so its head lands near a world point"""
    goose_rest(x, y, face)
    best = None
    for a in range(0, 41, 4):
        for b in range(0, 111, 5):
            G.hips.rotation_quaternion = Euler((-math.radians(a), 0, 0)).to_quaternion()
            G.neck.rotation_quaternion = Euler((-math.radians(b), 0, 0)).to_quaternion()
            d = (G.head_world() - Vector(target)).length
            if best is None or d < best[0]:
                best = (d, a, b)
    _, a, b = best
    G.hips.rotation_quaternion = Euler((-math.radians(a), 0, 0)).to_quaternion()
    G.neck.rotation_quaternion = Euler((-math.radians(b), 0, 0)).to_quaternion()
    return a, b


_LEAN = {}


def lean_cached(key, x, y, target, face=0.0):
    if key not in _LEAN:
        _LEAN[key] = goose_lean(x, y, target, face)
    a, b = _LEAN[key]
    goose_rest(x, y, face)
    G.hips.rotation_quaternion = Euler((-math.radians(a), 0, 0)).to_quaternion()
    G.neck.rotation_quaternion = Euler((-math.radians(b), 0, 0)).to_quaternion()


def wing_point(side, target):
    """aim a wing straight at a world point (after the body pose is set)"""
    bpy.context.view_layer.update()
    L = G.limbs[side]
    sh = L["sh"]; pw = sh.parent.matrix_world.to_quaternion()
    d = Vector(target) - sh.matrix_world.translation
    q = Vector((0, 0, -1)).rotation_difference((pw.inverted() @ d).normalized())
    sh.rotation_mode = "QUATERNION"; sh.rotation_quaternion = q
    L["el"].rotation_mode = "QUATERNION"; L["el"].rotation_quaternion = Quaternion()


def ease(u):
    u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)


def look(pos, tgt, lens=24, shake=0.0, t=0.0):
    p = Vector(pos)
    if shake:
        p += Vector((math.sin(t * 53) * shake, 0, math.cos(t * 41) * shake))
    P.look(CAM, p, tgt, lens)


def folk(t):
    for i, h in enumerate(FOLK):
        h.hips.location.z = h.base_h + 0.02 * math.sin(t * 3 + i)


# ---------------------------------------------------------------- shots (t = episode time)
GY = -16.0


def s_goose1(t):
    park(); folk(t)
    td = W("00_rule", "dances")
    if t < td - 0.1:
        goose_rest(0, GY, 0)
    else:
        P.dance(G, MAC, t - td, (0, GY, 0), 0, travel=0.06)
    u = ease(t / 8.0)
    look((1.6, 9.0 - 3.0 * u, 0.6), (0, GY, 7.5 + 1.5 * u), 20)
    P.snow_at(FLAKES, t, 0, 2)


def s_goose2(t):
    park(); folk(t)
    P.dance(G, MAC, t - W("00_rule", "dances"), (0, GY, 0), 0, travel=0.06)
    look((-2.5, 4.0, 1.2), (0, GY, 9.0), 22)
    P.snow_at(FLAKES, t, 0, 0)


def s_driver(t):
    park(); folk(t)
    t0 = LS["02_driver"] - 0.12
    P.dance(DRV, MAC, t - t0, (0.6, 0, 0), 0)
    P.dance(G, MAC, t - t0, (GX, GY, 0), 0, travel=0.06)     # the goose dances along: perfect copy
    look((1.3, 3.4, 0.75), (-0.5, -6.0, 5.4), 17)
    P.snow_at(FLAKES, t, 0, 0)


GX = -2.2                                                       # goose stands a bit to the left so the hero is never hidden


def s_favre(t):
    park(); folk(t)
    t0 = LS["03_favre"] - 0.12
    tp, tg = W("03_favre", "pick"), W("03_favre", "gone")
    if t < tg - 0.3:
        P.dance(G, MAC, t - t0, (GX, GY, 0), 0, travel=0.06)
    else:
        goose_rest(GX, GY, 0)
        G.neck.rotation_quaternion = Euler((math.radians(-28), 0, 0)).to_quaternion()
    if t < tg - 0.05:
        P.dance(FAV, MAC, t - t0, (0.6, 0, 0), 0)
        if t > tp - 0.35:                                       # the pick: right arm flings the ball sideways
            a = min(1.0, (t - tp + 0.35) / 0.35)
            L = FAV.limbs["R"]
            L["sh"].rotation_quaternion = Euler((math.radians(-40 * a), math.radians(100 * a), 0)).to_quaternion()
            L["el"].rotation_quaternion = Quaternion()
            if t > tp:
                u = (t - tp) / 0.9
                BALL.location = Vector((1.0 + 7 * u, 0.3, 1.8 + 2.0 * u - 3.0 * u * u))
                BALL.rotation_euler = (u * 20, 0, u * 6)
            else:
                bpy.context.view_layer.update(); BALL.location = L["hand"].matrix_world.translation
    else:                                                        # GONE: sucked up into the beak, spinning
        u = ease((t - tg + 0.05) / 0.55)
        P.rest(FAV, 0.6, 0, 0)
        beak = G.head_world() + Vector((0, 1.6, -0.4))
        FAV.root.location = Vector((0.6, 0, 0)).lerp(beak, u)
        FAV.root.rotation_euler = (u * 6, 0, u * 9)
        FAV.root.scale = (max(0.01, 1 - 0.85 * u),) * 3
    look((1.3, 3.4, 0.75), (-0.5, -6.0, 5.6), 17, 0.04 if tg < t < tg + 0.5 else 0.0, t)
    P.snow_at(FLAKES, t, 0, 0)


def s_clay(t):
    park(); folk(t)
    t0 = LS["04_clay"] - 0.12
    tw, ts, tp = W("04_clay", "whipped"), W("04_clay", "slapped"), W("04_clay", "perfect")
    CLAY.root.scale = (1, 1, 1)
    P.dance(G, MAC, t - t0, (GX, GY, 0), 0, travel=0.06, amp=0.3 if tw < t < tp else 1.0)
    if ts < t < ts + 0.7:                                       # slapped: the giant head snaps sideways
        a = math.sin((t - ts) / 0.7 * math.pi)
        G.neck.rotation_quaternion = G.neck.rotation_quaternion @ Euler((math.radians(20 * a), 0, math.radians(55 * a)), "XYZ").to_quaternion()
    if t > tp - 0.2:                                            # approving nod
        a = math.sin((t - tp + 0.2) * 9) * max(0, 1 - (t - tp) / 1.2)
        G.neck.rotation_quaternion = G.neck.rotation_quaternion @ Euler((math.radians(14 * a), 0, 0)).to_quaternion()
    P.dance(CLAY, MAC, t - t0, (0.6, 0, 0), 0, amp=0.5 if tw < t < ts + 0.5 else 1.0)
    CLAY.mane.rotation_mode = "XYZ"
    if tw < t < ts + 0.5:                                       # the hair whip: it grows and lashes up at the goose
        ph = (t - tw) * 12
        CLAY.neck.rotation_quaternion = CLAY.neck.rotation_quaternion @ Euler((0, 0, math.radians(60 * math.sin(ph))), "XYZ").to_quaternion()
        grow = ease((t - (ts - 0.45)) / 0.4) * (1 - ease((t - ts - 0.15) / 0.35))
        CLAY.mane.rotation_euler = (math.radians(-40 - 130 * grow - 25 * math.sin(ph + 1.2)), 0, math.radians(35 * math.sin(ph + 0.6) * (1 - grow)))
        CLAY.mane.scale = (1 + 0.6 * grow, 1 + 0.6 * grow, 1 + 34 * grow)
    else:
        CLAY.mane.rotation_euler = (math.radians(-6), 0, 0); CLAY.mane.scale = (1, 1, 1)
    look((1.3, 3.4, 0.75), (-0.5, -6.0, 5.6), 17, 0.05 if ts < t < ts + 0.4 else 0.0, t)
    P.snow_at(FLAKES, t, 0, 0)


def s_me(t):
    park(); folk(t)
    t0 = LS["06_me"] - 0.12
    tpnt = W("06_me", "pointed")
    if tpnt - 0.2 < t < tpnt + 1.8:
        goose_rest(GX, GY, 0)
        G.neck.rotation_quaternion = Euler((math.radians(-30), 0, 0)).to_quaternion()
        wing_point("R", (0.6, 0, 1.3))
    else:
        P.dance(G, CHS, t - t0, (GX, GY, 0), 0, travel=0.05, amp=0.6)
    P.dance(ME, CHS, t - t0, (0.6, 0, 0), 0, travel=0.35)
    look((1.3, 3.4, 0.75), (-0.5, -6.0, 5.4), 17)
    P.snow_at(FLAKES, t, 0, 0)


def s_goose3(t):
    park(); folk(t)
    tt = W("07_rodgers", "turned")
    u = ease((t - tt) / 1.3)
    goose_rest(0, GY, 180 * u)
    G.neck.rotation_quaternion = Euler((math.radians(-12), 0, 0)).to_quaternion()
    look((-1.5, 7.0, 0.8), (0, GY, 8.5), 20)
    P.snow_at(FLAKES, t, 0, 2)


SH = {n: (a, b) for n, a, b in json.load(open(f"{HERE}/shots.json"))}
FN = dict(b_goose1=s_goose1, b_goose2=s_goose2, b_driver=s_driver, b_favre=s_favre, b_clay=s_clay, b_me=s_me, b_goose3=s_goose3)


def shot_at(t):
    for n, (a, b) in SH.items():
        if a <= t < b:
            return n


def render(path):
    bpy.context.view_layer.update()
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    mode = args[0]
    if mode == "times":
        os.makedirs(f"{OUT}/times", exist_ok=True)
        for tt in [float(v) for v in args[1].split(",")]:
            n = shot_at(tt)
            if n:
                FN[n](tt); render(f"{OUT}/times/t{tt:06.2f}.jpg")
    elif mode == "multi":
        for seg in args[1].split(","):
            n, f0, f1 = seg.split(":")
            d = f"{OUT}/{n}"; os.makedirs(d, exist_ok=True)
            for f in range(int(f0), int(f1)):
                tf = time.time()
                FN[n](SH[n][0] + f / FPS); render(f"{d}/{f:04d}.jpg")
                print("FRAME", n, f, round(time.time() - tf, 1), flush=True)
