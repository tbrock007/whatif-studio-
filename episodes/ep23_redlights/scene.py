"""Ep23 (SemiGenius-style explainer): Why do you hit every red light when you are late?  The street kit, a row of
signal gantries over the fast lane, "you" in a sedan, and the goose as the traffic cop.  python3 scene.py chunk|multi|times|plan ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="street")
from goof import *
import street as STR
from goose import goose_template, hero_goose, waddle
import world as WD
from mathutils import Matrix, Euler
import random as _rnd
TAU = 2 * math.pi

TM = json.load(open(os.path.join(HERE, "timing.json")))
DUR = TM[-1]["end"] + 0.35
B = json.load(open(os.path.join(HERE, "beats.json")))
WD.CAM.data.clip_end = 6000
ST = "slab"
_R = _rnd.Random(23)
STR.build_street()
for _o in bpy.data.objects:                         # the street kit's bright morning blows out on the render farm: tone it down
    if _o.type == "LIGHT" and _o.data.type == "SUN":
        _o.data.energy = 2.2
bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.75
WD.ball.hide_render = True
INK = smat("ink", (0.02, 0.02, 0.025), ST)
WHT = smat("white", (0.95, 0.95, 0.95), ST)
REDM = smat("xred", (0.85, 0.1, 0.12), ST)
YELM = smat("xyel", (0.98, 0.82, 0.12), ST)
STEEL = smat("steel", (0.62, 0.64, 0.68), ST, gloss=True)
GLASSM = STR.glow("shard", (0.7, 0.85, 1.0), 0.8, alpha=0.6)


def V(x, y, z=0.0):
    return Vector((x, y, z))


# ================================================================ the car's whole trip (y along the fast lane), keyed off the voice
LX = STR.FAST                                             # the fast lane (left lane)
Y0 = STR.STOP - 2.9                                       # stopped at the first light (car centre)
A_GO, V90, DEC = 20.0, 40.0, 33.0                         # launch accel, 90 mph, panic braking
T_GO = B["floor"] + 0.1
T_STOP1 = B["red"] + 1.15                                 # skids to a stop at light 1


def _launch(t, t0, y0, vmax, acc):
    a = max(0.0, t - t0); ta = vmax / acc
    if a < ta:
        return y0 + 0.5 * acc * a * a, acc * a
    return y0 + 0.5 * acc * ta * ta + vmax * (a - ta), vmax


# light 1: computed so the stop lands exactly at T_STOP1
_tb = T_STOP1 - V90 / DEC
Y_BRAKE = _launch(_tb, T_GO, Y0, V90, A_GO)[0]
Y_STOP1 = Y_BRAKE + V90 * V90 / (2 * DEC)
GANTRY = [Y_STOP1 + 3.2]                                   # the stop line is 0.7 past the bumper, gantry 0.8 past that
MONT = [B["r1"], B["r2"], B["r3"]]                       # the montage: three more lights, three more panic stops
MONT_Y = [Y_STOP1 + 80 * (k + 1) for k in range(3)]
GANTRY += [y + 3.2 for y in MONT_Y]
Y_MONT_END = MONT_Y[-1]
V35 = 15.6
T_GREEN = B["s04"] + 0.9                                 # the light finally goes green; he rolls at 35
T_CRUISE = T_GREEN + 0.2


def cruise_y(t):
    return _launch(t, T_CRUISE, Y_MONT_END, V35, 8.0)


GREEN_Y = [cruise_y(B["g1"])[0] + 1.5, cruise_y(B["g2"])[0] + 1.5, cruise_y(B["smooth"] + 0.3)[0] + 1.5]
GANTRY += GREEN_Y
T_PULL = B["flashing"]
PULL_X = STR.SLOW
T_STOPPED = T_PULL + 1.6


def car_state(t):
    """(x, y, speed, mode) for 'you'"""
    if t < T_GO:
        return LX, Y0, 0.0, "wait"
    if t < _tb:
        y, v = _launch(t, T_GO, Y0, V90, A_GO); return LX, y, v, "go"
    if t < T_STOP1:
        a = t - _tb; return LX, Y_BRAKE + V90 * a - 0.5 * DEC * a * a, V90 - DEC * a, "brake"
    if t < MONT[0] - 0.35:
        return LX, Y_STOP1, 0.0, "stopped"
    for k, tm in enumerate(MONT):                          # skid in: the last 0.35 s of a 90-to-0 stop at each light
        t_end = MONT[k + 1] - 0.35 if k + 1 < len(MONT) else B["s04"] + 0.5
        if tm - 0.35 <= t < t_end:
            a = t - (tm - 0.35)
            if a < 0.35:
                rem = 0.35 - a; v = DEC * rem
                return LX, MONT_Y[k] - 0.5 * DEC * rem * rem, v, "brake"
            return LX, MONT_Y[k], 0.0, "stopped"
    if t < T_CRUISE:
        return LX, Y_MONT_END, 0.0, "stopped"
    y, v = cruise_y(t)
    if t < T_PULL:
        return LX, y, v, "cruise"
    a = t - T_PULL                                           # pull over to the right lane and stop
    u = ease(clamp(a / 1.4))
    yb, _ = cruise_y(T_PULL)
    d = V35 * min(a, T_STOPPED - T_PULL) - 0.5 * (V35 / (T_STOPPED - T_PULL)) * min(a, T_STOPPED - T_PULL) ** 2
    return lerp(LX, PULL_X, u), yb + d, max(0.0, V35 * (1 - a / (T_STOPPED - T_PULL))), "pull"


def light_state(k, t):
    """state of gantry k ('red' | 'yellow' | 'green')"""
    if k == 0:                                             # light 1: green as he approaches... then red
        return "yellow" if B["red"] - 0.6 <= t < B["red"] else ("red" if t >= B["red"] else "green")
    if 1 <= k <= 3:
        tm = MONT[k - 1]
        if t < tm - 0.45:
            return "green"
        if t < tm - 0.15:
            return "yellow"
        if k == 3 and t >= T_GREEN:
            return "green"
        return "red"
    return "green"


# ================================================================ set: signal gantries over the fast lane
POLE = smat("pole", (0.35, 0.37, 0.4), ST); HEADM = smat("sighead", (0.12, 0.12, 0.08), ST)
LAMPS = []
for k, gy in enumerate(GANTRY):
    gb = STR.Batch(f"gantry{k}")
    gb.cyl(0.25, 7.2, (-0.6, gy, 3.6), POLE, seg=8)                     # pole on the median, arm over the fast lane
    gb.box((5.6, 0.25, 0.25), (1.9, gy, 6.9), POLE)
    gb.box((0.75, 0.55, 2.1), (LX, gy, 5.9), HEADM)
    lm = {"red": STR.glow(f"g{k}r", (1.0, 0.08, 0.05), 0.05), "yellow": STR.glow(f"g{k}y", (1.0, 0.65, 0.05), 0.05), "green": STR.glow(f"g{k}g", (0.1, 1.0, 0.35), 0.05)}
    for j, key in enumerate(("red", "yellow", "green")):
        gb.cyl(0.24, 0.12, (LX, gy - 0.3, 6.55 - j * 0.65), lm[key], seg=12, rot=(math.pi / 2, 0, 0))
        gb.box((0.6, 0.35, 0.06), (LX, gy - 0.45, 6.85 - j * 0.65), smat("visor", (0.08, 0.08, 0.08), ST))
    gb.box((11.0, 0.45, 0.01), (5.7, gy - 1.0, 0.014), smat("line_w", (0.92, 0.92, 0.9), ST))   # stop line
    gb.done()
    LAMPS.append(lm)


def lights(t):
    for k, lm in enumerate(LAMPS):
        st = light_state(k, t)
        for key, m in lm.items():
            STR.set_glow(m, 3.0 if key == st else 0.08)
    STR.set_signal("red" if t < B["floor"] - 0.25 else "green")       # the kit's own light at the first stop


# skid marks: dark streaks behind each panic stop
SKM = smat("skid", (0.03, 0.03, 0.035), ST)
SKB = STR.Batch("skids")
for ys in [Y_STOP1] + MONT_Y:
    for sx in (-1, 1):
        SKB.box((0.22, 9.0, 0.006), (LX + sx * 0.82, ys - 1.4 - 4.5, 0.016), SKM)
SKIDS = SKB.done(); SKIDS.location = (0, -3000, 0)
SMOKE = []
for k in range(14):
    o = ico(f"smoke{k}", 0.22, (0, -3000, -500), STR.glow("smokem", (0.85, 0.85, 0.88), 0.6, alpha=0.4), None, 2); o.visible_shadow = False
    SMOKE.append(o)

# ================================================================ cast
CAR = STR.Car("youcar", "sedan", (0.85, 0.2, 0.15), roof=False)
STR.wheel(CAR)
COPCAR = STR.Car("copcar", "sedan", (0.95, 0.95, 0.95))
CB2 = STR.Batch("copdeco"); CB2.box((1.92, 1.6, 0.35), (0, 1.3, 0.63), INK); CB2.box((1.92, 1.0, 0.35), (0, -1.6, 0.63), INK)
LBR = STR.glow("lbred", (1.0, 0.1, 0.1), 4.0); LBB = STR.glow("lbblue", (0.1, 0.3, 1.0), 4.0)
CB2.box((0.5, 0.3, 0.15), (-0.3, -0.15, 1.65), LBR); CB2.box((0.5, 0.3, 0.15), (0.3, -0.15, 1.65), LBB); CB2.box((1.3, 0.35, 0.06), (0, -0.15, 1.56), INK)
CB2.done().parent = COPCAR.root
STR.sign_text("POLICE", 0.3, (0.97, 0.97, 0.97), (0.97, 0.0, 0.62), rz=math.pi / 2).parent = COPCAR.root
you = Goof("you", 1.8, dict(jersey=(0.2, 0.45, 0.85), sleeves=False, pants=(0.75, 0.65, 0.45), shoes=(0.95, 0.95, 0.95)),
           dict(skin=(0.95, 0.8, 0.68), hair=(0.45, 0.28, 0.12), hair_style="short"), faces=("bored", "stern", "smug", "hyped", "shocked", "determined"))
PEOPLE = [you]
REFT = goose_template("ref_tpl", ref=True)
GOOSE = hero_goose(REFT, "ref_goose")
CAPB = STR.Batch("copcap"); CAPB.cyl(0.13, 0.09, (0, 0, 0.04), smat("capm", (0.08, 0.1, 0.22), ST), seg=12)
CAPB.box((0.2, 0.14, 0.02), (0, 0.13, 0.0), INK); CAPB.box((0.06, 0.02, 0.05), (0, 0.13, 0.06), smat("badge", (0.98, 0.78, 0.2), ST, gloss=True))
CAP = CAPB.done()
TKB = STR.Batch("ticket"); TKB.box((0.2, 0.01, 0.28), (0, 0, 0), WHT); TKB.box((0.16, 0.012, 0.03), (0, 0, 0.1), REDM)
for k in range(4):
    TKB.box((0.14, 0.012, 0.012), (0, 0, 0.04 - k * 0.05), INK)
TICKET = TKB.done(); TICKET.visible_shadow = False
RINGS = STR.honk_rings("honk", 3)

KOB = []
POWM = STR.glow("pow", (1.0, 0.95, 0.6), 5.0, alpha=0.85)
POW = ico("powburst", 0.25, (0, -3000, -500), POWM, None, 1)
POWS = []
# ================================================================ helpers
def park(*os_):
    for o in os_:
        o.location = (0, -3000, -500)


def impact(t, t_hit, p, size=1.0):
    a = t - t_hit
    if not (0 <= a < 0.2) or p is None:
        return
    k = a / 0.2
    POW.location = p; sc = (0.4 + 0.9 * k) * size; POW.scale = (sc * (1 - k * 0.6),) * 3
    for i, o in enumerate(POWS):
        o.location = p; o.rotation_euler = (0, i * TAU / 8, 0); o.scale = (0.7 * size, 0.7 * size, (0.3 + 0.6 * k) * size)


def ko_birds(t, t0, head):
    for k, o in enumerate(KOB):
        if t < t0:
            o.location = (0, -3000, -500); continue
        a = (t - t0) * 6.0 + k * TAU / 3
        o.location = (head.x + 0.36 * math.cos(a), head.y + 0.36 * math.sin(a), head.z + 0.38 + 0.05 * math.sin(t * 14 + k)); o.scale = (1.6,) * 3
        o.rotation_euler = (0, 0, a + math.pi)


def cam(pos, tgt, lens, amp=0.0, t=0.0):
    p, q = Vector(pos), Vector(tgt)
    if amp > 0:
        p += Vector((math.sin(t * 17.1), math.sin(t * 13.3 + 1.0), math.sin(t * 19.7 + 2.0))) * amp
        q += Vector((math.sin(t * 11.3 + 0.5), math.sin(t * 15.9 + 1.5), math.sin(t * 9.7 + 2.5))) * amp * 1.5
    look(tuple(p), tuple(q), lens)


def head_of(g):
    WD.settle()
    return g.neck.matrix_world.translation + Vector((0, 0, 0.3 * g.s))


def floor_snap(g, z=0.0):
    WD.settle()
    lo = min((ob.matrix_world @ Vector(c)).z for ob in g.root.children_recursive if ob.type == "MESH" and ob.visible_get() and "bubble" not in ob.name for c in ob.bound_box)
    g.root.location.z += z - lo
    WD.settle()


def lie(g, x, y, face, z=0.0, ex="sad", arms=(10, 70), legs=(0, 0)):
    g.set_face(ex)
    g.pose(0, 0, 0, armL=arms, armR=arms, elL=10, elR=10, legL=legs[0], legR=legs[1], knL=10, knR=10)
    g._z = 1.0
    r = g.root; r.rotation_mode = "XYZ"
    r.rotation_euler = Euler((math.pi / 2 * 0.985, 0, -math.radians(face)), "XYZ")
    r.location = (x, y, 0)
    floor_snap(g, z)


def tip_back(g, face, u, loc, ex="shocked", arms=(20, 120), legs=(-35, -15)):
    g.set_face(ex)
    g.pose(0, 0, 0, armL=arms, armR=arms, elL=20, elR=20, legL=legs[0], legR=legs[1], knL=20, knR=20)
    g._z = 1.0
    g.root.rotation_mode = "XYZ"
    g.root.rotation_euler = Euler((math.pi / 2 * 0.985 * u, 0, -math.radians(face)), "XYZ")
    g.root.location = loc


def heading(dx, dy):
    return math.degrees(math.atan2(dx, dy))


def reset(t):
    you.root.location = (0, -3000, -500)
    park(GOOSE, CAP, TICKET, *SMOKE)
    for r in RINGS:
        r.scale = (0, 0, 0)
    COPCAR.root.location = (0, -3000, 0)
    lights(t)
    SKIDS.location = (0, 0, 0) if t >= B["red"] + 0.4 else (0, -3000, 0)
    STR.set_glow(LBR, 0.5); STR.set_glow(LBB, 0.5)


def place_car(t, ex="bored", hands=True, armL=None, armR=None, elL=40, elR=40, head=0, lean=0.0):
    x, y, v, mode = car_state(t)
    xn, yn, _, _ = car_state(t + 0.05)
    face = heading(xn - x, yn - y) if (abs(xn - x) + abs(yn - y)) > 1e-4 else 0.0
    dist = _launch(t, T_GO, 0, V90, A_GO)[0] + y * 0.0
    CAR.drive(x, y, face, dist=y)
    pitch = 0.0
    if mode == "brake":
        pitch = math.radians(-2.5)                         # nose dives under braking
    elif mode == "go" and v < V90 - 1:
        pitch = math.radians(1.8)                          # squats on launch
    CAR.root.rotation_mode = "XYZ"; CAR.root.rotation_euler = Euler((pitch, 0, -math.radians(face)), "XYZ")
    STR.set_glow(CAR.m_tail, 5.0 if mode in ("brake", "stopped", "wait") else 1.2)
    WD.settle()
    STR.seat_driver(you, CAR, t, face_ex=ex, armL=armL, armR=armR, elL=elL, elR=elR, head=head, lean=lean)
    WD.settle()
    return V(x, y), v, mode


def smoke(t, t0, p):
    for k, o in enumerate(SMOKE):
        a = t - t0 - 0.03 * k
        if a < 0 or a > 1.4:
            o.location = (0, -3000, -500); continue
        side = -1 if k % 2 else 1
        o.location = p + V(side * 0.85 + side * 0.4 * a, -2.0 - 1.5 * a - 0.2 * (k // 2), 0.2 + 0.4 * a); s = 0.5 + 0.9 * a; o.scale = (s, s, s)


def driver_cam(p, dx=-2.3, dy=0.6, dz=1.25, lens=30):
    WD.settle(); hd = head_of(you)
    cam(V(p.x + dx, p.y + dy, dz), hd + V(0, 0, -0.25), lens)


def s01_hook(t):
    reset(t)
    p, v, m = place_car(t, "stern", armL=(70, 10), armR=(70 + 6 * math.sin(t * 9), 10), elL=40, elR=40)     # drumming the wheel
    if t < B["because"]:                           # stuck at a red, late
        driver_cam(p)
    else:                                         # the light: timed for people going 35 (low, up past the hood)
        u = ease(clamp((t - B["because"]) / 4.0))
        cam(vlerp(p + V(-1.5, -3.4, 1.2), p + V(-1.3, -2.6, 1.1), u), V(LX, STR.STOP + 1.5, 4.6), 24)


def s02_floor(t):
    reset(t)
    ex = "bored" if t < B["semi"] else ("smug" if t < B["floor"] else "determined")
    p, v, m = place_car(t, ex, head=-8 if B["think"] <= t < B["floor"] else 0)
    if t < B["floor"] - 0.3:                       # the semi-genius idea (slow push in)
        u = ease(clamp((t - B["s02"]) / (B["floor"] - 0.3 - B["s02"])))
        driver_cam(p, lerp(-2.6, -1.6, u), lerp(1.6, 0.9, u), 1.2, lerp(28, 34, u))
    else:                                         # floors it (low, behind, the light goes green)
        cam(V(LX - 1.2, Y0 - 8.5, 0.6), p + V(0, 3.0, 1.0), 24, amp=0.04 if t > T_GO else 0.0, t=t)


def s03_ninety(t):
    reset(t)
    x, y, v, mode = car_state(t)
    ex = "hyped" if mode == "go" or (mode != "stopped" and t < B["red"]) else ("shocked" if mode == "brake" else "stern")
    angry = t >= B["early"] - 0.3
    p, v, m = place_car(t, ex if not angry else "stern", armL=(70, 10) if not angry else (100, 10), armR=(70, 10) if not angry else (100 + 40 * abs(math.sin(t * 7)), 10),
                        elL=40 if not angry else 10, elR=40 if not angry else 10, lean=12 if angry else 0)
    if mode == "brake":
        tb = _tb if t < T_STOP1 else [tm - 0.35 for tm in MONT if tm - 0.35 <= t < tm + 0.5][0]
        smoke(t, tb, p)
    elif mode == "stopped" and t < B["early"]:
        tb = _tb if t < MONT[0] - 0.35 else max(tm - 0.35 for tm in MONT if tm - 0.35 <= t)
        smoke(t, tb, p)
    if t < B["red"] - 0.6:                        # ninety: a tracking shot alongside
        cam(p + V(-3.4, 2.5, 1.0), p + V(0, 1.0, 0.9), 24)
    elif t < MONT[0] - 0.35:                      # the light turns red right as he gets there (from behind the car)
        cam(V(LX - 1.4, min(p.y, Y_STOP1) - 9.0, 1.9), V(LX, GANTRY[0], 4.6), 26, amp=0.04 if t > _tb else 0.0, t=t)
    elif t < B["early"] - 0.3:                    # RED. RED. RED. (each light, the car skidding in under it)
        k = max(i for i, tm in enumerate(MONT) if tm - 0.35 <= t)
        g = GANTRY[k + 1]
        cam(V(LX + 3.6, g - 10.5 + 2.0 * k, 1.3), V(LX, g - 2.0, 3.0), 22, amp=0.05, t=t)
    else:                                         # early for every single damn one (him, losing it)
        driver_cam(p, -2.0, 0.9, 1.3, 30)


def s04_cruise(t):
    reset(t)
    x, y, v, mode = car_state(t)
    p, v, m = place_car(t, "stern" if t < T_GREEN else ("smug" if t >= B["g1"] else "determined"),
                        armL=(70, 10), armR=(70, 10) if t < B["smooth"] else (20, 60), elL=40, elR=40 if t < B["smooth"] else 120)
    if t < T_CRUISE + 0.6:                        # 35 exactly (the speedo, then he rolls)
        cam(V(LX - 1.0, p.y - 7.5, 1.6), p + V(0, 3.0, 1.0), 26)
    elif t < B["smooth"]:                         # green. green. (from ahead, the gantries sliding overhead)
        cam(V(LX + 2.6, p.y + 14.0, 2.4), p + V(0, 0, 1.3), 26)
    else:                                         # smooth sailing, cracked the code (arm out the window)
        driver_cam(p, -2.4, 0.4, 1.2, 30)


def goose_spot(t):
    """the goose walks from the cop car's driver door up to 'you's window"""
    x, y, _, _ = car_state(T_STOPPED + 1)
    win = V(x - 1.55, y - 0.15)
    door = V(x - 1.4, y - 9.0)
    t0, t1 = B["window"] - 0.2, B["goose"] - 0.15
    u = clamp((t - t0) / (t1 - t0))
    return door.lerp(win, ease(u)), u, win


def s05_cop(t):
    reset(t)
    x, y, v, mode = car_state(t)
    p, v, m = place_car(t, "smug" if t < B["cop"] + 0.4 else ("shocked" if t < B["window"] else ("stare" if False else "shocked")),
                        head=8 if t >= B["goose"] else 0)
    # the cop car: 12 m back, lights going from 'cop', follows him over and stops behind
    cx = lerp(LX, PULL_X, ease(clamp((t - T_PULL - 0.2) / 1.4)))
    cy = min(p.y - 11.0, car_state(T_STOPPED + 1)[1] - 9.5)
    COPCAR.drive(cx, cy, 0, dist=cy)
    if t >= B["cop"]:
        f = (t * 5) % 1
        STR.set_glow(LBR, 7.0 if f < 0.5 else 0.3); STR.set_glow(LBB, 0.3 if f < 0.5 else 7.0)
    # the goose
    if t >= B["window"] - 0.2:
        gp, u, win = goose_spot(t)
        waddle(GOOSE, t, gp.x, gp.y, 0 if u < 1 else 90, 1.0 if u < 1 else 0.0, 0.85, z=0.0)
        WD.settle()
        CAP.matrix_world = GOOSE.matrix_world @ Matrix.Translation((0, 0.42, 1.26)) @ Matrix.Diagonal((1.2, 1.2, 1.2, 1))
        if t >= B["ticket"] - 0.1:                # the ticket in his beak, pushed through the window
            k = ease(clamp((t - (B["ticket"] - 0.1)) / 0.5))
            TICKET.matrix_world = GOOSE.matrix_world @ Matrix.Translation((0, 0.68 + 0.25 * k, 1.05)) @ Euler((0, 0, 0)).to_matrix().to_4x4()
    if t < B["flashing"]:                         # the cop behind him (low behind the cop car looking up at both)
        cam(V(cx - 1.6, cy - 6.0, 1.3), p + V(0, 0, 1.0), 24)
    elif t < B["window"] - 0.2:                   # pulled over (wide, side)
        cam(V(p.x - 9.0, p.y + 2.0, 2.2), V(p.x, p.y - 4.5, 0.9), 22)
    elif t < B["goose"] - 0.1:                    # window down... (over his shoulder, out the window)
        WD.settle(); hd = head_of(you)
        cam(hd + V(0.95, 0.9, 0.3), hd + V(-2.5, -1.4, -0.6), 26)
    elif t < B["ticket"] - 0.1:                   # it's the goose (the goose at the window, from inside)
        WD.settle(); hd = head_of(you)
        gp, _, _ = goose_spot(t)
        cam(hd + V(1.15, 0.5, 0.05), V(gp.x, gp.y, 1.1), 30)
    else:                                         # the ticket: two-shot from outside, his face + the goose
        WD.settle(); hd = head_of(you)
        cam(V(p.x - 2.7, p.y + 1.0, 1.25), V(p.x - 1.2, p.y - 0.2, 1.15), 28)


SHOTS = [
    ("s01_hook", 0.0, B["s02"], s01_hook, False),
    ("s02_floor", B["s02"], B["s03"], s02_floor, False),
    ("s03_ninety", B["s03"], B["s04"], s03_ninety, False),
    ("s04_cruise", B["s04"], B["s05"], s04_cruise, False),
    ("s05_cop", B["s05"], DUR, s05_cop, False),
]

if __name__ == "__main__":
    run(SHOTS, DUR)
