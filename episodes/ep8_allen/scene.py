"""Ep8: What if Josh Allen had to hurdle everything?  Field set, Goof cast, Jets, a minivan, the goose ref.
Beat times live in beats.json (voice timeline).  python3 scene.py chunk|multi|times|plan ...
Every hurdle runs through Run: obstacles are placed where Allen's jump apex lands, so they always line up."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="field")
from goof import *
from field import *
from goose import goose_template, hero_goose, waddle
import street as STR
import world as WD

TM = json.load(open(os.path.join(HERE, "timing.json")))
DUR = TM[-1]["end"] + 0.35
B = json.load(open(os.path.join(HERE, "beats.json")))
BLUE, RED, WHT, GRN = (0.0, 0.2, 0.58), (0.8, 0.06, 0.12), (0.97, 0.97, 0.97), (0.06, 0.32, 0.17)
build_field(endzone=BLUE, crowd_cols=[BLUE, RED, WHT, BLUE, GRN, BLUE])
LOS = own(25)
YB = GL + EZ                       # end line (goalpost crossbar)
BILLS = dict(football=True, helmet=WHT, helmet_stripe=RED, jersey=BLUE, trim=RED, shorts=WHT, socks=BLUE, shoes=WHT)
JETS = dict(football=True, helmet=GRN, helmet_stripe=WHT, jersey=GRN, trim=WHT, shorts=WHT, socks=GRN, shoes=(0.08, 0.08, 0.08))
SK = [(0.4, 0.27, 0.18), (0.92, 0.75, 0.62), (0.55, 0.37, 0.25), (0.88, 0.7, 0.58), (0.33, 0.22, 0.15)]
FX = ("determined", "shocked", "scared", "hyped", "sad")


def player(name, kit, num, skin, build=1.3):
    return Goof(name, 1.95, dict(kit, number=num), dict(skin=skin, build=build), faces=FX)


allen = Goof("allen", 1.98, dict(BILLS, number=17), dict(skin=(0.93, 0.77, 0.64), build=1.3),
             faces=("determined", "hyped", "smug", "shocked", "stare", "bored"))
OL = [player(f"ol{i}", BILLS, n, SK[i], 1.6) for i, n in enumerate((74, 70, 60, 64, 79))]
DL = [player(f"dl{i}", JETS, n, SK[(i + 2) % 5], 1.6) for i, n in enumerate((95, 91, 97, 99, 92))]
lb = player("lb", JETS, 56, SK[1], 1.35)
TW = [player(f"tw{i}", JETS, n, SK[(i * 2) % 5], 1.35) for i, n in enumerate((51, 44, 9))]
driver = player("driver", JETS, 33, SK[3], 1.3)
make_football()
GX = (0.18, 0.18, 0.04)
flag = cube(GX, (0, 0, -50), smat("flag", (1.0, 0.85, 0.05), "slab"))
TPL = goose_template(); REFT = goose_template("refgoose_tpl", ref=True)
GOOSE = hero_goose(TPL, "side_goose"); REF = hero_goose(REFT, "ref_goose")

# the minivan (an SUV body in beige) with a roof rack, and the driver's tears
van = STR.Car("minivan", "suv", color=(0.25, 0.42, 0.62), roof=True)
STR.wheel(van)
RK = smat("rack", (0.1, 0.1, 0.11), "slab")
for sx in (-1, 1):
    cube((0.06, 2.6, 0.06), (sx * 0.75, -0.35, 2.02), RK, van.root)
for sy in (-1, 1):
    cube((1.6, 0.06, 0.06), (0, -0.35 + sy * 0.9, 2.06), RK, van.root)
TEAR = smat("tear", (0.45, 0.75, 1.0), "slab")
tears = [sphere(0.05, (0, 0, -50), TEAR, None, seg=8) for _ in range(8)]

# sideline props for the hook: Gatorade cooler, tackling dummy
XS = -HW - 2.2
OR = smat("gatorade", (1.0, 0.45, 0.02), "slab")
cooler = empty("cooler")
cyl(0.33, 0.62, (0, 0, 0.31), OR, cooler); cyl(0.35, 0.08, (0, 0, 0.66), smat("lid", WHT, "slab"), cooler)
dummy = empty("dummy")
cyl(0.3, 1.5, (0, 0, 0.75), smat("dummy", RED, "slab"), dummy); cyl(0.31, 0.18, (0, 0, 1.1), smat("dummyband", WHT, "slab"), dummy)
build_crowd_field(rows=10, density=float(os.environ.get("CROWD", "0.55")))


# ---------------------------------------------------------------- the hurdle engine
class Run:
    """Allen runs from P0 along heading `face` (deg) at v m/s from t0.  jumps: [(t_apex, air_time, length, height)].
    stop: distance where he pulls up.  at(t) -> (x, y, z, air_u or None, moving)"""
    def __init__(self, P0, face, t0, v, jumps=(), stop=1e9):
        self.P0 = Vector((P0[0], P0[1], 0)); self.face = face
        self.d = Vector((math.sin(math.radians(face)), math.cos(math.radians(face)), 0))
        self.t0, self.v, self.J, self.stop = t0, v, sorted(jumps), stop

    def s_at(self, t):
        if t <= self.t0:
            return 0.0, 0.0, None
        s, tc = 0.0, self.t0
        for ta, T, J, H in self.J:
            js, je = ta - T / 2, ta + T / 2
            if t <= js:
                break
            s += self.v * (js - tc)
            if t < je:
                u = (t - js) / T
                return min(s + J * u, self.stop), H * 4 * u * (1 - u), u
            s += J; tc = je
        s += self.v * (t - tc)
        return min(s, self.stop), 0.0, None

    def at(self, t):
        s, z, u = self.s_at(t)
        p = self.P0 + self.d * s
        moving = self.t0 < t and s < self.stop - 1e-3
        return p.x, p.y, z, u, moving

    def apex(self, i):
        x, y, _, _, _ = self.at(self.J[i][0]); return x, y


def run_allen(t, R, ex="determined", face=None, carry=True):
    """pose Allen on a Run: run cycle on the ground, hurdle split in the air. returns his position"""
    x, y, z, u, moving = R.at(t)
    f = R.face if face is None else face
    rc = run_cycle(t, 12, 38) if moving else dict(legL=0, legR=0, knL=5, knR=5)
    sw = math.sin(t * 12) if moving else 0
    k = 0.0 if u is None else clamp(min(u, 1 - u) * 6)
    allen.set_face("hyped" if u is not None and 0.2 < u < 0.8 else ex)
    allen.pose(x, y, f, z=z, lean=lerp(12 if moving else 0, 24, k), head=lerp(0, 10, k),
               legL=lerp(rc["legL"], -88, k), knL=lerp(rc["knL"], 4, k), legR=lerp(rc["legR"], 38, k), knR=lerp(rc["knR"], 105, k),
               armL=(lerp(55 * sw if moving else 10, 80, k), lerp(20, 12, k)), elL=lerp(70 if moving else 25, 15, k),
               armR=(25, 15) if carry else (lerp(-55 * sw, -20, k), 20), elR=105 if carry else 60)
    if carry:
        h = allen.hand_world("R"); place_ball((h.x, h.y, h.z + 0.04)); spiral(0, (R.d.x, R.d.y, 0.3))
    return Vector((x, y, z))


def stance(p, x, y, face, ex="determined", lean=30):
    p.set_face(ex)
    p.pose(x, y, face, crouch=0.25, lean=lean, armL=(60, 10), armR=(30, 10), elL=20, elR=20, knL=45, knR=45, legL=-30, legR=-30)


def squared(p, x, y, face, ex="determined", look_up=0.0):
    """linebacker squared up: low, arms out, eyes up at whatever is flying over him"""
    p.set_face(ex)
    p.pose(x, y, face, crouch=0.14, lean=lerp(18, -10, look_up), head=lerp(0, -40, look_up), knL=30, knR=30, legL=-15, legR=-15,
           armL=(lerp(40, 10, look_up), lerp(40, 120, look_up)), armR=(lerp(40, 10, look_up), lerp(40, 120, look_up)), elL=30, elR=30)


def park(*objs):
    for o in objs:
        if isinstance(o, Goof):
            o.root.location = (0, -300, 0)
        elif isinstance(o, STR.Car):
            o.drive(0, -300)
        else:
            o.location = (0, -300, -50)


def reset(t):
    park(allen, lb, driver, *OL, *DL, *TW, GOOSE, REF, van, flag, *tears)
    place_ball((0, 0, -50), False)
    cooler.location = (0, -300, 0); dummy.location = (0, -300, 0)


OLX = [-3.0, -1.7, -0.4, 0.9, 3.4]           # a big hole between #4 and #5 for Allen


def formation(t, engaged=False):
    for i, (o, d) in enumerate(zip(OL, DL)):
        x = OLX[i]
        if engaged:   # blocking: lean into each other
            o.set_face("determined"); d.set_face("determined")
            o.pose(x, LOS - 0.55, 0, crouch=0.15, lean=40, armL=(80, 10), armR=(80, 10), elL=30, elR=30, legL=-20, legR=25, knL=30, knR=20)
            d.pose(x + 0.05, LOS + 0.55, 180, crouch=0.15, lean=40, armL=(80, 10), armR=(80, 10), elL=30, elR=30, legL=-20, legR=25, knL=30, knR=20)
        else:
            stance(o, x, LOS - 0.7, 0); stance(d, x, LOS + 0.7, 180)


# ---------------------------------------------------------------- shots
# hook: Allen jogging the sideline, hurdling everything: cooler, a teammate, the tackling dummy, a goose
HOOK = Run((XS, own(2)), 0, B["side"], 6.5, [(B["hc1"], 0.75, 2.4, 1.3), (B["hc2"], 0.85, 2.7, 1.9),
                                             (B["hc3"], 0.85, 2.7, 1.9), (B["hc4"], 0.85, 2.6, 1.7)])


def s01_hook(t):
    reset(t)
    if t < B["side"] or t >= B["bills"]:       # formation, Jets across the line
        formation(t)
        allen.set_face("determined"); allen.pose(0, LOS - 4.8, 0, armR=(25, 15), elR=105, armL=(15, 15), elL=40)
        h = allen.hand_world("R"); place_ball((h.x, h.y, h.z + 0.04)); spiral(0, (0, 1, 0.3))
        if t < B["side"]:                       # slow crane down onto Allen
            u = ease(t / B["side"])
            look(vlerp((-9, LOS - 18, 13), (-2.5, LOS - 9, 3.0), u), (0, LOS - 1, 1.3), 26)
        else:                                   # Bills ball: behind Allen
            look((0.6, LOS - 11, 2.4), (0, LOS + 3, 1.3), 26)
        return
    P = run_allen(t, HOOK)
    cooler.location = (*HOOK.apex(0), 0)
    x, y = HOOK.apex(1); stance(OL[4], x, y, 90, "shocked" if t > B["hc2"] - 0.3 else "determined", lean=50)
    x, y = HOOK.apex(2); dummy.location = (x, y, 0)
    x, y = HOOK.apex(3)
    waddle(GOOSE, t, x, y, 90, speed=0.4, s=1.0, honk=abs(t - B["hc4"]) < 0.4)
    look((XS + 7.5, P.y - 1.5, 1.7), (XS, P.y + 1.2, 1.1 + 0.5 * P.z), 26)


FIRST = Run((0.0, LOS - 4.8), facing(0, LOS - 4.8, 2.15, LOS), B["snap"] + 0.5, 6.5, [(B["h1"], 1.0, 3.0, 2.2)])


def s02_first(t):
    reset(t)
    rp = B["replay1"]
    T = t if t < rp else B["h1"] - 0.75 + (t - rp) * 0.7          # slow-mo replay of the hurdle
    formation(T, engaged=T > B["snap"])
    P = run_allen(T, FIRST)
    lx, ly = FIRST.apex(0)
    lu = clamp((T - (B["h1"] - 0.6)) / 0.4)
    squared(lb, lx, ly, FIRST.face + 180, "shocked" if lu > 0 else "determined", lu)
    sx, sy = -FIRST.d.y, FIRST.d.x                                    # sideways from his path
    if t < B["snap"] + 0.6:                                           # behind the formation: the snap
        look((0.6, LOS - 11, 2.4), (0, LOS + 3, 1.3), 26)
    elif t < B["squares"]:                                            # tracking him through the hole
        look((P.x - 7.0 * sx - 2.0 * FIRST.d.x, P.y - 7.0 * sy - 2.0 * FIRST.d.y, 3.2), (P.x + 2 * FIRST.d.x, P.y + 2 * FIRST.d.y, 1.0), 26)
    elif t < B["squares"] + 1.2:                                      # the linebacker squares him up
        look((lx - 2.6 * FIRST.d.x + 0.6 * sx, ly - 2.6 * FIRST.d.y + 0.6 * sy, 1.5), (lx, ly, 1.3), 30)
    elif t < rp:                                                      # side-on: the hurdle
        look((P.x + 8 * sx, P.y + 8 * sy, 2.0), (P.x, P.y, 1.6), 26)
    else:                                                             # REPLAY: from the turf, he sails over the helmet
        look((lx - 3.2 * sx - 1.0 * FIRST.d.x, ly - 3.2 * sy - 1.0 * FIRST.d.y, 0.5), (lx + 0.3 * FIRST.d.x, ly + 0.3 * FIRST.d.y, 2.4), 22)


TOWER = Run((0.0, -10.0), 0, B["h2"] - 1.0 - (10.0 - 2.4) / 7.0, 7.0, [(B["h2"], 2.0, 4.8, 6.6)])
_SH = {}


def top_h(p):
    """standing height to the top of the helmet (measured once): the next guy stands ON his head"""
    if p.root.name not in _SH:
        p.pose(0, -300, 0); p.set_face("determined"); WD.settle()
        _SH[p.root.name] = max((o.matrix_world @ Vector(c)).z for o in p.root.children_recursive if o.type == "MESH"
                               and not o.hide_render for c in o.bound_box)
    return _SH[p.root.name]


def s03_tower(t):
    reset(t)
    tx, ty = TOWER.apex(0)
    hs = [top_h(p) for p in TW]
    z = 0.0
    lu = clamp((t - (B["h2"] - 0.7)) / 0.5)
    for i, p in enumerate(TW):
        wob = 4 * math.sin(t * 2.3 + i * 1.7)
        p.set_face("shocked" if lu > 0 else ("scared" if i == 2 else "determined"))
        if i < 2:   # bottom two: hands up holding the guy above
            p.pose(tx, ty, 180, z=z, lean=wob * 0.5, head=lerp(0, -20, lu), armL=(10, 165), armR=(10, 165), elL=5, elR=5)
        else:       # top guy: arms out, balancing
            p.pose(tx, ty, 180, z=z, lean=wob, head=lerp(0, -40, lu), armL=(0, 95 + wob * 3), armR=(0, 95 - wob * 3), elL=10, elR=10)
        z += hs[i] - 0.03
    P = run_allen(t, TOWER, ex="stare" if t < B["run3"] else "determined")
    top = z + 1.0
    if t < B["tilt"]:                     # the Jets get smart: wide, the tower against the sky
        look((5, ty - 11, 2.2), (tx, ty, 3.4), 24)
    elif t < B["tower_wide"]:             # tilt up three dudes
        u = ease((t - B["tilt"]) / (B["tower_wide"] - B["tilt"]))
        look((tx + 1.2, ty - 4.2, 1.2), (tx, ty, lerp(1.0, top, u)), 26)
    elif t < B["run3"]:                   # a tower of dudes vs Allen, side-on
        look((P.x + 1.3, P.y - 4.0, 1.9), (tx, ty, 2.8), 22)
    else:                                 # the hurdle: wide side, low enough to show the height
        look((9.0, P.y - 2.5, 1.8), (0, P.y + 0.5, max(2.6, P.z + 1.6)), 20)


YV = yd(20) - 2.0
VAN = Run((0.0, YV - 13.0), 0, B["h3"] - 0.6 - (13.0 - 1.8) / 7.0, 7.0, [(B["h3"], 1.2, 3.6, 2.5)])
VAN_IN = (B["s04"] + 0.2, B["s04"] + 2.4)


def van_x(t):
    u = clamp((t - VAN_IN[0]) / (VAN_IN[1] - VAN_IN[0]))
    return lerp(-HW - 9, 0, 1 - (1 - u) ** 2)


def s04_van(t):
    reset(t)
    rp, cry = B["replay3"], B["cry"]
    T = t if t < rp or t >= cry else B["h3"] - 0.6 + (t - rp) * 0.55        # slow-mo over the roof rack
    vx = van_x(T)
    van.drive(vx, YV, 90, dist=vx)
    STR.seat_driver(driver, van, T, "sad" if T > B["h3"] + 0.4 else ("scared" if T > B["h3"] - 1.5 else "determined"),
                    head=-25 if abs(T - B["h3"]) < 0.5 else 0)
    if t >= cry:   # tears: two little streams off his eyes
        WD.settle()
        m = driver.neck.matrix_world; s = driver.s
        for i, tr in enumerate(tears):
            ph = ((t * 1.8) + (i // 2) * 0.25) % 1.0; sx = -1 if i % 2 else 1
            tr.location = (m @ Vector((sx * 0.1 * s, driver.fy + 0.03 * s + 0.04 * ph, 0.31 * s - 0.25 * s * ph))).to_tuple()
    P = run_allen(T, VAN, ex="stare" if T < VAN.t0 else "determined")
    if t < B["h3"] - 1.0:                 # a minivan rolls onto the field
        look((9, YV - 15, 4.5), (vx * 0.5, YV - 2, 1.0), 24)
    elif t < rp:                          # three-quarter: he clears the minivan
        look((8.5, YV - 6.5, 2.4), (0, YV, 1.9), 26)
    elif t < cry:                         # replay, low behind the van: he clears the roof rack
        look((-7.5, YV - 0.3, 1.5), (0, YV, 2.6), 26)
    else:                                 # the driver is crying
        s = van.world_seat()
        look((s.x + 1.25, s.y + 0.05, s.z + 1.02), (s.x, s.y, s.z + 0.98), 24)


GY = yd(35)                               # opp 15
GOOSE_RUN = Run((0.0, GY - 7.0), 0, B["h4"] - 0.55 - (7.0 - 1.7) / 7.0, 7.0, [(B["h4"], 1.1, 3.4, 2.3)])


def s05_goose(t):
    reset(t)
    gx, gy = GOOSE_RUN.apex(0)
    P = run_allen(t, GOOSE_RUN, ex="shocked" if B["ohno"] - 0.1 < t < B["call"] else "stare")
    fl = B["flag"]; RX, RY = -3.2, gy + 2.5
    tgt = (P.x - 1.0, P.y + 1.2, 0.03)
    if t < fl + 0.9:                      # the flag sails in
        u = clamp((t - fl) / 0.9)
        flag.location = WD.ball_arc(Vector((RX, RY, 1.4)), Vector(tgt), u, 1.4).to_tuple(); flag.rotation_euler = (u * 12, u * 8, 0)
    else:
        flag.location = tgt; flag.rotation_euler = (0, 0, 0.6)
    # the ref waddles over and plants itself in his way (that's where he hurdles it)
    wu = ease(clamp((t - (B["call"] + 1.5)) / 1.2))
    rx, ry = lerp(RX, gx, wu), lerp(RY, gy, wu)
    up = abs(t - B["h4"]) < 0.55
    honking = B["call"] + 0.2 < t < B["call"] + 1.6 or (B["call"] + 2.0 < t < B["h4"] - 0.7 and (t * 3) % 1 < 0.5)
    waddle(REF, t, rx, ry, facing(rx, ry, P.x, P.y) if not up else 180, speed=0.5 if 0 < wu < 1 else 0.25, s=1.4,
           honk=honking and not up)
    if t < B["ohno"]:                     # flag on the play
        look((4.5, P.y - 5.0, 2.0), (P.x - 0.6, P.y + 0.6, 0.8), 26)
    elif t < B["ref_reveal"]:             # oh no.
        look((P.x + 0.4, P.y + 2.4, 1.85), (P.x, P.y, 1.75), 34)
    elif t < B["call"]:                   # it's the goose ref again: slow push
        u = ease((t - B["ref_reveal"]) / (B["call"] - B["ref_reveal"]))
        look(vlerp((RX + 1.2, RY - 3.8, 1.3), (RX + 0.8, RY - 2.6, 1.35), u), (RX, RY, 1.3), 30)
    elif t < B["h4"] - 1.0:               # the call: ref + Allen two-shot
        look((P.x + 2.2, P.y - 3.0, 1.8), (rx * 0.7 + P.x * 0.3, ry * 0.7 + P.y * 0.3, 1.1), 24)
    else:                                 # he hurdles the goose
        look((7.5, P.y - 1.0, 1.6), (0, P.y + 0.5, 1.4), 26)


POST_X = 1.5
POST = Run((POST_X, GL), 0, 49.1, 9.5, [(B["h5"], 1.5, 4.0, 3.7)], stop=(YB + 3.2) - GL)


def s06_post(t):
    reset(t)
    td = B["td"]; rp = B["replay5"]
    T = t if t < rp or t >= td else B["h5"] - 0.55 + (t - rp) * 0.6
    if T < POST.t0:                       # alone at the goal line, looking around... then up at the goalpost
        look_dir = 0 if t > B["look_post"] else 35 * math.sin((t - B["s06"]) * 3.2)
        run_allen(T, POST, ex="stare" if t > B["look_post"] else "bored", face=look_dir)
    elif t >= td:                         # TOUCHDOWN: turns around, ball up
        x, y, *_ = POST.at(T)
        allen.set_face("hyped")
        allen.pose(x, y, 180, armL=(0, 150), armR=(0, 150), elL=15, elR=15, z=0.25 * abs(math.sin((t - td) * 6)))
        h = allen.hand_world("R"); place_ball((h.x, h.y, h.z + 0.12)); spiral(t * 3, (0, 0, 1))
    else:
        run_allen(T, POST)
    P = allen.root.location
    if t < B["look_post"]:                # nobody left: wide from the end zone, the empty field behind him
        look((POST_X + 2.5, GL + 7.5, 2.0), (POST_X, GL - 6, 1.2), 24)
    elif t < 49.28:                       # behind him: the goalpost
        look((POST_X - 0.6, GL - 4.5, 1.7), (0.5, YB, 3.5), 24)
    elif t < rp:                          # side-on, wide: he goes over the crossbar
        look((8.0, YB - 8.0, 2.4), (POST_X, YB - 0.5, 3.2), 24)
    elif t < td:                          # REPLAY: under the crossbar looking up, ten feet in the air
        look((POST_X + 2.4, YB - 2.2, 0.6), (POST_X, YB, 4.2), 20)
    else:                                 # touchdown Buffalo
        look((POST_X + 0.8, P.y - 6.5, 1.6), (POST_X, P.y, 1.6), 26)


Y0 = YB + 3.2                             # where he landed
HUG = [B["h6"], B["h7"], B["h8"], B["h9"]]
END = Run((POST_X, Y0), 180, B["h6"] - 0.3 - 1.6 / 6.0, 6.0, [(h, 0.6, 2.4, 2.25) for h in HUG])
CAMY = None


def s07_end(t):
    global CAMY
    reset(t)
    tq = B["tranq"]; jump = B["h10"]
    # four teammates (the O-line) run in for the hug and stop in a line where he hurdles them
    for i, o in enumerate(OL[:4]):
        tx, ty = END.apex(i)
        u = clamp((t - B["s07"] - 0.15 * i) / 1.9)
        y = lerp(ty - 14 - 2 * i, ty, 1 - (1 - u) ** 2)
        hurdled = t > HUG[i] - 0.25
        o.set_face("shocked" if hurdled else "hyped")
        o.pose(tx + 0.25 * math.sin(i * 2.1), y, 0, lean=lerp(10, -10, float(hurdled)), head=-35 if abs(t - HUG[i]) < 0.4 else 0,
               armL=(20, 110), armR=(20, 110), elL=20, elR=20, **(run_cycle(t, 10, 30) if u < 1 else {}))
    ex, ey = END.at(B["h9"] + 0.5)[:2]
    if t < max(tq, B["h9"] + 0.5):
        P = run_allen(t, END, ex="hyped")
        if t < B["h6"] - 0.6:     # here they come
            look((POST_X + 5.0, Y0 - 2.0, 2.0), (POST_X, Y0 - 8, 1.2), 24)
        else:                      # side-on: every single one of them
            look((POST_X + 9.5, P.y - 1.0, 2.2), (POST_X, P.y - 0.5, 1.6), 24)
        return
    # "somebody please tranquilize this man": he stops, stares down the camera... and hurdles it
    cy = ey - 7.0
    R2 = Run((ex, ey), 180, jump - 0.45 - (7.0 - 1.4) / 7.0, 7.0, [(jump, 0.9, 2.8, 1.7)])
    P = run_allen(t, R2, ex="stare")
    if t < R2.t0:                  # stare down the lens
        look((ex, cy, 0.7), (ex, ey, 1.6), 34)
    else:                          # he charges... and hurdles the camera: tilt up to follow him over
        look((ex, cy, 0.7), (ex, max(P.y, cy + 0.7), 1.5 + P.z), 22)


SHOTS = [
    ("s01_hook", 0.0, B["s02"], s01_hook, False),
    ("s02_first", B["s02"], B["s03"], s02_first, False),
    ("s03_tower", B["s03"], B["s04"], s03_tower, False),
    ("s04_van", B["s04"], B["s05"], s04_van, False),
    ("s05_goose", B["s05"], B["s06"], s05_goose, False),
    ("s06_post", B["s06"], B["s07"], s06_post, False),
    ("s07_end", B["s07"], DUR, s07_end, False),
]

if __name__ == "__main__":
    run(SHOTS, DUR)
