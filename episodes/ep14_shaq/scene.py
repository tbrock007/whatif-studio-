"""Ep14: What if Shaquille O'Neal woke up fifty feet tall?  Street set (downtown) + a plaza and a little arena whose roof comes off.
Giant Goof Shaq, gridlock traffic, a minivan he punts, a Prius he flattens, a city bus he dunks, and the goose ref (also giant).
Beat times live in beats.json (timed to words.json).  python3 scene.py chunk|multi|times|plan ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="street")
from goof import *
import street as STR
from goose import goose_template, hero_goose, waddle
import field as FD
import world as WD
from mathutils import Matrix, Quaternion, Euler
TAU = 2 * math.pi

TM = json.load(open(os.path.join(HERE, "timing.json")))
DUR = TM[-1]["end"] + 0.35
B = json.load(open(os.path.join(HERE, "beats.json")))
import time as _tm
_T = _tm.time()
STR.build_street()
print('[t] street', round(_tm.time() - _T, 1), flush=True)
BLDZ = 0.55                                     # shorter downtown so a 50-foot man towers over it
bpy.data.objects["buildings"].scale.z = BLDZ
WD.CAM.data.clip_end = 5000
ST = "slab"
GLD, PUR, WHT, BLK = (0.98, 0.75, 0.1), (0.33, 0.12, 0.5), (0.97, 0.97, 0.97), (0.06, 0.06, 0.07)
CEL = (0.0, 0.45, 0.22)
FWD = Vector((0, -1, 0))                       # Shaq heads south (face 180) for most of the episode


# ---------------------------------------------------------------- Shaq, fifty feet tall
SF = ("determined", "hyped", "shocked", "smug", "scared", "stare", "sad")
shaq = Goof("shaq", 15.2, dict(jersey=GLD, trim=PUR, number=34, team="LAKERS", shorts=GLD, socks=WHT, shoes=BLK),
            dict(skin=(0.36, 0.24, 0.16), build=1.6, beard=(0.05, 0.04, 0.03), beard_style="goatee"), faces=SF)
s_ = shaq.s
INK = smat("ink", (0.02, 0.02, 0.025), ST)


def seat_lettering(g):
    """the 34 and LAKERS sit flat; on a 1.6-build chest they sink in (34) or float with a shadow (LAKERS). Snug each onto the jersey."""
    g.pose(0, 0, 0); WD.settle()
    T = g.torso; Ti = T.matrix_world.inverted()
    meshes = [o for o in T.children_recursive if o.type == "MESH"] + ([T] if T.type == "MESH" else [])
    for f in [o for o in T.children if o.type == "FONT"]:
        hw_ = 0.5 * f.dimensions.x; hh = 0.5 * f.dimensions.y
        best = -1e9
        for fx in (-1, -0.5, 0, 0.5, 1):
            for fz in (-1, 0, 1):
                lp = Vector((f.location.x + fx * hw_, 50.0, f.location.z + fz * hh))
                for o in meshes:
                    Mi = o.matrix_world.inverted()
                    org = Mi @ (T.matrix_world @ lp); dv = (Mi.to_3x3() @ (T.matrix_world.to_3x3() @ Vector((0, -1, 0)))).normalized()
                    ok, loc, n_, i_ = o.ray_cast(org, dv)
                    if ok:
                        best = max(best, (Ti @ (o.matrix_world @ loc)).y)
        if best > -1e8:
            f.location.y = best + 0.012


seat_lettering(shaq)
for sx in (-1, 1):                              # nostrils, for the money shot
    box("nostril", (0.011 * s_, 0.004 * s_, 0.009 * s_), (sx * 0.009 * s_, shaq.fy + 0.0305 * s_, 0.2225 * s_), INK, shaq.neck, rot=(math.radians(8), 0, 0))
watch = empty("watch", (0, 0, 0), shaq.limbs["L"]["hand"])
box("watchband", (0.075 * s_, 0.075 * s_, 0.035 * s_), (0, 0, 0.045 * s_), INK, watch)
box("watchface", (0.05 * s_, 0.02 * s_, 0.04 * s_), (0, 0.04 * s_, 0.045 * s_), smat("watchgold", GLD, ST, gloss=True), watch)
LEG = 0.5 * s_                                  # thigh + shin
W_STEP = 3.2                                    # walk cycle (rad/s)
AMP = 24.0
V_WALK = 2 * LEG * math.sin(math.radians(AMP)) * W_STEP / math.pi


def walkpose(phi, amp=AMP):
    s, c = math.sin(phi), math.cos(phi)
    return dict(legL=amp * s, legR=-amp * s, knL=max(0.0, -c) * 38 + 4, knR=max(0.0, c) * 38 + 4,
                armL=(0.75 * amp * s, 9), armR=(-0.75 * amp * s, 9), elL=18, elR=18, lean=6)


STAND = dict(legL=0, legR=0, knL=4, knR=4, armL=(4, 9), armR=(4, 9), elL=14, elR=14, lean=0)


def mix(a, b, u):
    out = {}
    for k in set(a) | set(b):
        x, y = a.get(k, STAND.get(k, 0)), b.get(k, STAND.get(k, 0))
        out[k] = tuple(lerp(x[i], y[i], u) for i in range(2)) if isinstance(x, tuple) else lerp(x, y, u)
    return out


def stomp(phi):
    return clamp((abs(math.sin(phi)) - 0.9) * 10)


def P(x, y, face, ex="determined", **kw):
    shaq.root.rotation_euler = (0, 0, 0)
    shaq.set_face(ex); shaq.pose(x, y, face, **kw)


def shoe(side):
    """world bbox (min, max) of Shaq's shoe on that side"""
    WD.settle()
    ms = [o for o in shaq.limbs[side]["kn"].children_recursive if o.type == "MESH" and not o.hide_render]
    best = None
    for o in ms:
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        if best is None or lo.z < best[0].z:
            best = (lo, hi)
    return best


def head_top():
    WD.settle()
    return shaq.neck.matrix_world @ Vector((0, 0, 0.665 * s_))


def nose():
    WD.settle()
    return shaq.neck.matrix_world @ Vector((0, shaq.fy + 0.016 * s_, 0.215 * s_))


# ---------------------------------------------------------------- the city bus (origin = top-rear-centre: where his hand grabs it)
BUSW, BUSL, BUSH = 2.55, 12.0, 3.2


def make_bus(name):
    r = empty(name)
    BODY = smat("busbody", (0.94, 0.94, 0.92), ST); STRP = smat("busstripe", PUR, ST)
    GL = smat("busglass", (0.18, 0.26, 0.34), ST, gloss=True); TI = smat("bustire", (0.05, 0.05, 0.06), ST)
    cube((BUSW, BUSL, 2.7), (0, BUSL / 2, -1.4), BODY, r)
    cube((BUSW - 0.1, BUSL - 0.2, 0.1), (0, BUSL / 2, -0.03), smat("busroof", (0.8, 0.8, 0.82), ST), r)
    cube((BUSW + 0.03, BUSL - 1.6, 0.95), (0, BUSL / 2 + 0.4, -0.95), GL, r)
    cube((BUSW - 0.25, 0.05, 1.25), (0, BUSL + 0.01, -1.0), GL, r)
    cube((BUSW - 0.35, 0.05, 0.8), (0, -0.01, -0.95), GL, r)
    cube((BUSW + 0.04, BUSL + 0.02, 0.32), (0, BUSL / 2, -2.05), STRP, r)
    for sx in (-1, 1):
        for y in (2.4, 9.4):
            w = cyl(0.5, 0.36, (sx * 1.14, y, -2.7), TI, r, verts=12); w.rotation_euler = (0, math.pi / 2, 0)
    text3d("DOWNTOWN", 0.3, STR.glow("busled", (1.0, 0.7, 0.1), 3.0), r, (0, BUSL + 0.04, -0.3), (math.pi / 2, 0, math.pi))
    r.rotation_mode = "QUATERNION"
    return r


def orient(d, roof):
    Y = Vector(d).normalized(); Z = Vector(roof); Z = (Z - Y * Z.dot(Y)).normalized(); X = Y.cross(Z)
    return Matrix((X, Y, Z)).transposed().to_quaternion()


def bus_at(bus, pos, q):
    bus.location = pos; bus.rotation_quaternion = q


bus = make_bus("bus")          # the hook bus (head comparison, then tossed)
dbus = make_bus("dbus")        # the dunk bus
Q_PARK_S = orient((0, -1, 0), (0, 0, 1))


# ---------------------------------------------------------------- traffic (gridlock in the middle + slow lanes; Shaq walks the fast lanes)
TCOL = [(0.75, 0.1, 0.1), (0.9, 0.9, 0.92), (0.2, 0.22, 0.25), (0.15, 0.35, 0.2), (0.55, 0.57, 0.6), (0.85, 0.75, 0.55), (0.1, 0.2, 0.45),
        (0.95, 0.95, 0.95), (0.95, 0.55, 0.1)]
random.seed(14)
POOL = [STR.Car(f"tc{i}", random.choice(["sedan", "sedan", "suv", "suv", "hybrid", "truck"]), TCOL[i % len(TCOL)], tint=True) for i in range(20)]
van = STR.Car("van", "suv", (0.25, 0.45, 0.75), tint=True)
prius = STR.Car("prius", "hybrid", (0.72, 0.74, 0.77), tint=True)
ped_car = STR.Car("pedcar", "sedan", (0.8, 0.12, 0.12), tint=True)
LANES = [(STR.MID, 0), (STR.SLOW, 0), (-STR.MID, 180), (-STR.SLOW, 180)]


def park_car(c):
    c.root.location = (0, -3000, -200); c.root.scale = (1, 1, 1); c.root.rotation_euler = (0, 0, 0)


def traffic(t, y0, y1, avoid=(), bounce=0.0, seed=1):
    rnd = random.Random(seed); k = 0
    for x, face in LANES:
        y = y0 + rnd.uniform(0, 4)
        while y < y1 and k < len(POOL):
            c = POOL[k]
            ok = not (-13 < y < 13) and all(math.hypot(x - ax, y - ay) > ar for ax, ay, ar in avoid)
            if ok:
                c.drive(x + rnd.uniform(-0.25, 0.25), y, face, dist=0.0)
                if bounce:
                    c.root.location.z = bounce * abs(math.sin(t * 23 + k * 1.7)) * 0.5
                k += 1
            y += c.L + rnd.uniform(2.2, 4.5)
    for c in POOL[k:]:
        park_car(c)


# ---------------------------------------------------------------- plaza + arena (south of downtown)
GRS = smat("grass_s", (0.2, 0.45, 0.14), ST); CON = smat("plaza", (0.72, 0.7, 0.66), ST); CON2 = smat("plaza2", (0.62, 0.6, 0.57), ST)
g = STR.Batch("plaza")
g.box((420, 700, 0.2), (0, -540, -0.12), GRS)
g.box((150, 160, 0.03), (0, -170, 0.0), CON)
for k in range(9):
    g.box((150, 0.3, 0.031), (0, -95 - k * 17, 0.0), CON2)
g.done()
AC = Vector((0, -130, 0)); AR = 24.0; AWH = 8.0
WALL_IN = AC.y + AR - 0.5                        # inner face of the north wall
WALL_OUT = AC.y + AR + 0.5
arena = empty("arena", (0, 0, 0))
WALLM = smat("arena_wall", (0.88, 0.87, 0.9), ST); BANDM = smat("arena_band", PUR, ST); GLDM = smat("arena_gold", GLD, ST)
GLSM = smat("arena_glass", (0.3, 0.42, 0.55), ST, gloss=True); DARKM = smat("arena_door", (0.04, 0.04, 0.05), ST)
wb = STR.Batch("arena_wall")
NW = 72
for i in range(NW):
    a = TAU * i / NW
    x, y = AC.x + AR * math.cos(a), AC.y + AR * math.sin(a)
    seg = TAU * AR / NW * 1.08
    if abs(a - math.pi / 2) < 0.05:            # the (tiny) front door
        wb.box((1.0, seg, AWH - 4.0), (x, y, 4.0 + (AWH - 4.0) / 2), WALLM, rz=a)
    else:
        wb.box((1.0, seg, AWH), (x, y, AWH / 2), WALLM, rz=a)
        wb.box((1.04, seg, 1.4), (x, y, 2.6), GLSM, rz=a)
    wb.box((1.06, seg, 1.3), (x, y, AWH - 1.6), BANDM, rz=a)
    wb.box((1.3, seg, 0.4), (x, y, AWH + 0.2), GLDM, rz=a)
wb.box((2.0, 0.2, 4.0), (0, WALL_OUT - 0.35, 2.0), DARKM)
WALLO = wb.done(); WALLO.parent = arena
sign = STR.sign_text("ARENA", 2.0, GLD, (0, WALL_OUT + 0.15, 5.6), rz=math.pi); sign.parent = arena
rb = STR.Batch("roof")
ROOFM = smat("arena_roof", (0.8, 0.8, 0.84), ST)
rb.cyl(AR + 0.7, 0.6, (0, 0, 0), ROOFM, seg=72)
rb.cyl(AR * 0.96, 2.2, (0, 0, 1.4), ROOFM, seg=72, r2=AR * 0.55)
rb.cyl(AR * 0.55, 0.9, (0, 0, 2.95), GLDM, seg=48, r2=AR * 0.2)
ROOF = rb.done()
ROOF_REST = Vector((AC.x, AC.y, AWH + 0.3))


# ---------------------------------------------------------------- poses solved from geometry (so contacts land exactly)
def solve(fn, lo, hi, target, iters=24):
    """bisection: fn(v) -> value, monotone over [lo, hi]"""
    flo = fn(lo) - target
    for _ in range(iters):
        mid = (lo + hi) / 2; fm = fn(mid) - target
        if (fm > 0) == (flo > 0):
            lo, flo = mid, fm
        else:
            hi = mid
    return (lo + hi) / 2


# roof grab: both hands at the roof's north edge
def rip_pose(a, lift=0.0):
    return dict(STAND, lean=14, armL=(a + lift, 12), armR=(a + lift, 12), elL=12, elR=12)


def hands_mid(pose, y=0.0, face=180):
    P(0, y, face, **pose)
    return (shaq.hand_world("L") + shaq.hand_world("R")) / 2


print('[t] pre-solve', round(_tm.time() - _T, 1), flush=True)
A_RIP = solve(lambda a: hands_mid(rip_pose(a)).z, 20, 100, AWH + 0.3)
Y_RIP = (WALL_OUT + 0.25) - hands_mid(rip_pose(A_RIP)).y

# the dunk: hand just inside the north wall; rim = where the bus nose lands
DUNK = dict(STAND, lean=8, armR=(125, 6), elR=8, armL=(22, 30), elL=30, legL=-6, legR=10, knL=8, knR=12)
P(0, 0, 180, **DUNK)
Y_DUNK = (WALL_OUT + 0.5) - shaq.hand_world("R").y
P(0, Y_DUNK, 180, **DUNK)
WD.settle(); _ty = min((o.matrix_world @ Vector(c)).y for o in shaq.torso.children_recursive if o.type == 'MESH' and (o.matrix_world @ Vector(o.bound_box[0])).z < AWH + 0.5 for c in o.bound_box)
H_DUNK = shaq.hand_world("R")
A_DUNK = math.asin(clamp((H_DUNK.z - 0.25 - 3.05) / BUSL))
D_DUNK = Vector((0, -math.cos(A_DUNK), -math.sin(A_DUNK)))
ROOF_DUNK = Vector((0, math.sin(A_DUNK), -math.cos(A_DUNK)))
Q_K2 = orient(D_DUNK, ROOF_DUNK)
G_DUNK = H_DUNK - ROOF_DUNK * 0.25
RIM = G_DUNK + D_DUNK * BUSL
RIM.z = 3.05
BASE_Y = RIM.y + 1.6                             # court north baseline
CC = Vector((RIM.x, BASE_Y - 14.3, 0))          # centre court

# the pickup: bus parked to his right, hand on its top-rear corner
Y_PICK = Y_DUNK + 6.5


def grab_pose(ln):
    return dict(STAND, lean=ln, armR=(30, 28), elR=8, armL=(10, 24), elL=24, legL=-34, legR=-22, knL=58, knR=50, head=18)


def grab_hand(ln):
    P(0, Y_PICK, 180, **grab_pose(ln))
    return shaq.hand_world("R")


L_GRAB = solve(lambda v: -grab_hand(v).z, 10, 88, -(BUSH + 0.25))
H_GRAB = grab_hand(L_GRAB)
Q_K0 = orient((-1, 0, 0), (0, 0, 1))
Q_K1 = orient((0, 0, 1), (1, 0, 0))
OVER = dict(STAND, lean=4, armR=(0, 150), elR=14, armL=(8, 40), elL=30)
print(f"[ep14] torso front y at dunk={_ty:.2f} wall out={WALL_OUT}")
print(f"[ep14] V_WALK={V_WALK:.2f} Y_RIP={Y_RIP:.2f} A_RIP={A_RIP:.1f} Y_DUNK={Y_DUNK:.2f} A_DUNK={math.degrees(A_DUNK):.1f} RIM={tuple(round(v, 2) for v in RIM)} "
      f"Y_PICK={Y_PICK:.2f} L_GRAB={L_GRAB:.1f} H_GRAB={tuple(round(v, 2) for v in H_GRAB)}", flush=True)


print('[t] solved', round(_tm.time() - _T, 1), flush=True)
# ---------------------------------------------------------------- inside the arena: court, stands, tiny crowd, hoop
WOOD = smat("court", (0.86, 0.62, 0.36), ST); LINEM = smat("courtline", WHT, ST); PAINT = smat("paint", PUR, ST)
cb = STR.Batch("court")
cb.box((2 * AR - 1, 2 * AR - 1, 0.05), (AC.x, AC.y, 0.02), smat("arenafloor", (0.2, 0.2, 0.24), ST))
cb.box((15.2, 28.6, 0.05), (CC.x, CC.y, 0.05), WOOD)
for yy in (BASE_Y, BASE_Y - 28.6):
    cb.box((15.2, 0.08, 0.052), (CC.x, yy, 0.052), LINEM)
for xx in (-7.6, 7.6):
    cb.box((0.08, 28.6, 0.052), (CC.x + xx, CC.y, 0.052), LINEM)
cb.box((15.2, 0.08, 0.052), (CC.x, CC.y, 0.052), LINEM)
cb.cyl(1.8, 0.052, (CC.x, CC.y, 0.052), PAINT, seg=24)
for yy, sgn in ((BASE_Y, -1), (BASE_Y - 28.6, 1)):
    cb.box((4.9, 5.8, 0.053), (CC.x, yy + sgn * 2.9, 0.053), PAINT)
COURT = cb.done(); COURT.parent = arena
STANDM = [smat("stand0", (0.25, 0.25, 0.3), ST), smat("stand1", (0.3, 0.3, 0.36), ST)]
SEATS = []
sb = STR.Batch("stands")


def near_court(x, y, pad=1.3):
    return abs(x - CC.x) < 7.6 + pad and abs(y - CC.y) < 14.3 + pad


for k in range(6):
    r = 17.6 + k * 1.0; h = 0.45 + k * 0.5
    n = int(TAU * r / 1.0)
    for i in range(n):
        a = TAU * i / n
        x, y = AC.x + r * math.cos(a), AC.y + r * math.sin(a)
        if near_court(x, y) or (abs(a - math.pi / 2) < 0.07 and k < 6):   # aisle at the door
            continue
        sb.box((1.0, TAU * r / n * 1.05, h), (x, y, h / 2), STANDM[k % 2], rz=a)
        if (i + k) % 7 != 3:
            SEATS.append((x, y, h))
STANDS = sb.done(); STANDS.parent = arena

FAN_T = []
SKN = [(0.95, 0.8, 0.68), (0.55, 0.37, 0.25), (0.88, 0.7, 0.58), (0.36, 0.24, 0.16), (0.72, 0.52, 0.38)]
for ci, col in enumerate([GLD, PUR, WHT, GLD, CEL]):
    bd = loft("fanb", [(0.0, 0.2, 0.15), (0.32, 0.21, 0.155), (0.44, 0.17, 0.13)], 8, smat("fb" + str(col), col, ST), None, False)
    hd = loft("fanh", [(0.0, 0.15, 0.13), (0.22, 0.155, 0.135), (0.3, 0.12, 0.105), (0.35, 0.05, 0.045)], 8, smat("fh" + str(ci), SKN[ci], ST), None, False)
    for sx in (-1, 1):
        e = disc("fe", 0.03, 6, (sx * 0.05, 0.128, 0.17), INK, None, (1, 1.15), math.pi / 6); e.parent = hd
    bpy.ops.object.select_all(action="DESELECT")
    for ch in list(hd.children):
        ch.select_set(True)
    hd.select_set(True); bpy.context.view_layer.objects.active = hd; bpy.ops.object.join()
    bd.location = (0, 0, -80); hd.location = (0, 0, -80)
    FAN_T.append((bd, hd))


def crowd_mesh(name, look_up=None):
    rnd = random.Random(3); items = []
    for x, y, h in SEATS:
        bd, hd = FAN_T[rnd.randrange(len(FAN_T))]
        tx, ty, tz = (CC.x, CC.y, 1.5) if look_up is None else look_up
        f = math.atan2(tx - x, ty - y)
        Rz = Matrix.Rotation(-f, 4, "Z")
        pitch = 0.0 if look_up is None else math.atan2(tz - (h + 0.8), math.hypot(tx - x, ty - y))
        items.append((bd, Matrix.Translation((x, y, h)) @ Rz))
        items.append((hd, Matrix.Translation((x, y, h + 0.44)) @ Rz @ Matrix.Rotation(pitch, 4, "X")))
    o = FD.merge_instances(name, items); o.parent = arena
    return o


CROWD = crowd_mesh("crowd")
CROWD_UP = crowd_mesh("crowd_up", (0, Y_RIP - 7, 11.0))
for bd, hd in FAN_T:
    bpy.data.objects.remove(bd); bpy.data.objects.remove(hd)


def crowd(up=False):
    CROWD.location = (0, 0, -80) if up else (0, 0, 0)
    CROWD_UP.location = (0, 0, 0) if up else (0, 0, -80)


# hoop: pole + arm behind the baseline, backboard, rim, net. The rim/board/net are debris after the dunk.
POLEM = smat("hooppole", (0.15, 0.15, 0.18), ST)
hb = STR.Batch("hoopbase")
hb.box((1.2, 1.6, 0.9), (RIM.x, BASE_Y + 1.6, 0.45), POLEM)
hb.cyl(0.16, 3.6, (RIM.x, BASE_Y + 1.6, 2.6), POLEM, seg=10)
hb.box((0.22, 1.7, 0.22), (RIM.x, BASE_Y + 0.7, 4.3), POLEM)
HOOPBASE = hb.done(); HOOPBASE.parent = arena
bb = STR.Batch("board")
bb.box((1.83, 0.06, 1.07), (0, 0, 0), smat("boardglass", (0.85, 0.92, 1.0), ST, gloss=True))
bb.box((0.6, 0.065, 0.45), (0, 0, -0.18), smat("boardsq", WHT, ST))
BOARD = bb.done()
B_REST = Vector((RIM.x, RIM.y + 0.38, 3.5))
rimb = STR.Batch("rim")
ORM = smat("rimorange", (0.95, 0.35, 0.05), ST)
for i in range(16):
    a = TAU * i / 16
    rimb.box((0.05, 0.1, 0.03), (0.23 * math.cos(a), 0.23 * math.sin(a), 0), ORM, rz=a)
for i in range(10):
    a = TAU * i / 10
    rimb.box((0.012, 0.012, 0.42), (0.2 * math.cos(a), 0.2 * math.sin(a), -0.21), smat("net", WHT, ST), rz=a)
RIMO = rimb.done()
R_REST = Vector(RIM)
DEBRIS = [  # obj, rest, v, spin(deg/s xyz), floor height
    (RIMO, R_REST, Vector((6.0, -6.0, 6.0)), (300, 520, 120), 0.04),
    (BOARD, B_REST, Vector((-5.0, -5.0, 4.0)), (-240, 60, 200), 0.04),
]


def debris(t):
    T0 = B["impact"]
    for o, p0, v, w, fl in DEBRIS:
        o.rotation_mode = "XYZ"
        if t < T0:
            o.location = p0; o.rotation_euler = (0, 0, 0); continue
        disc_ = v.z ** 2 + 2 * 9.8 * (p0.z - fl)
        tl = (v.z + math.sqrt(disc_)) / 9.8
        tau = min(t - T0, tl)
        o.location = (p0.x + v.x * tau, p0.y + v.y * tau, max(fl, p0.z + v.z * tau - 4.9 * tau * tau))
        if t - T0 < tl:
            o.rotation_euler = tuple(math.radians(wi * tau) for wi in w)
        else:                                   # landed: lying flat
            o.rotation_euler = (math.pi / 2 if o is BOARD else 0.0, 0, math.radians(w[2] * tl))



print('[t] arena', round(_tm.time() - _T, 1), flush=True)
# ---------------------------------------------------------------- tiny players + ref + a pedestrian
PF = ("determined", "shocked", "scared")
TL = [Goof(f"tl{i}", 1.95, dict(jersey=GLD, trim=PUR, number=n, team="LAKERS", shorts=GLD, socks=WHT, shoes=WHT),
           dict(skin=sk, build=1.2), faces=PF) for i, (n, sk) in enumerate([(6, (0.4, 0.27, 0.18)), (3, (0.55, 0.37, 0.25)), (15, (0.92, 0.75, 0.62)), (23, (0.36, 0.24, 0.16))])]
TCE = [Goof(f"tc{i}", 1.95, dict(jersey=CEL, trim=WHT, number=n, team="CELTICS", shorts=CEL, socks=WHT, shoes=WHT),
            dict(skin=sk, build=1.2), faces=PF) for i, (n, sk) in enumerate([(0, (0.93, 0.77, 0.64)), (7, (0.45, 0.3, 0.2)), (9, (0.6, 0.42, 0.3)),
                                                                                (42, (0.95, 0.8, 0.68)), (8, (0.5, 0.33, 0.22))])]
REFP = Goof("refp", 1.85, dict(stripes=True, sleeves=True, pants=BLK, shoes=BLK), dict(skin=(0.9, 0.72, 0.6), hair=(0.3, 0.2, 0.1)), faces=PF)
TINY = TL + TCE + [REFP]
for _p in TL + TCE:
    seat_lettering(_p)
ped = Goof("ped", 1.75, dict(jersey=(0.96, 0.96, 0.98), sleeves=True, pants=(0.12, 0.14, 0.22), shoes=(0.25, 0.15, 0.08)),
           dict(skin=(0.93, 0.76, 0.62), hair=(0.35, 0.22, 0.12), hair_style="short", glasses=True), faces=("scared", "shocked"))
TIP_SPOTS = [(-3.4, -1.8), (3.2, -2.2), (-4.6, 2.4), (4.2, 2.8), (0.0, -4.2), (-1.8, 4.4), (2.0, 4.6), (-5.2, -0.2), (5.4, 0.4)]


def tiny_court(t, mode="tip"):
    j0, j1 = TL[0], TCE[0]
    others = TL[1:] + TCE[1:]
    if mode == "tip":
        tj = B["s04"] + 0.55
        z = 0.7 * math.sin(math.pi * clamp((t - tj) / 0.55))
        for p, sgn in ((j0, 1), (j1, -1)):
            p.set_face("determined")
            p.pose(CC.x, CC.y + sgn * 0.55, 180 if sgn > 0 else 0, z=z, crouch=0.1 if t < tj else 0.0, armR=(0, 160) if t > tj - 0.1 else (20, 20),
                   elR=5, armL=(10, 25), elL=25, legL=-20 * (z > 0.05), knL=35 * (z > 0.05))
        u = clamp((t - B["s04"] - 0.1) / 0.5)
        place_ball((CC.x, CC.y, 1.6 + 3.2 * math.sin(math.pi * 0.5 * u) + max(0.0, 0.4 * (t - tj))))
        REFP.set_face("determined"); REFP.pose(CC.x + 1.1, CC.y + 0.0, -90, armR=(0, 150 if t > B["s04"] + 0.2 else 60), elR=10)
        for p, (dx, dy) in zip(others, TIP_SPOTS):
            p.set_face("determined"); p.pose(CC.x + dx, CC.y + dy, facing(dx, dy, 0, 0), crouch=0.08, armL=(15, 20), armR=(15, 20), elL=30, elR=30)
    else:                                       # after the dunk: everyone frozen, staring at the bus in the floor
        for p, (dx, dy) in zip([j0, j1, REFP] + others, [(0.6, -0.6), (-0.6, 0.6), (1.6, 0.2)] + TIP_SPOTS):
            x, y = CC.x + dx, CC.y + dy
            p.set_face("shocked"); p.pose(x, y, facing(x, y, RIM.x, RIM.y), armL=(10, 40), armR=(10, 40), elL=40, elR=40, lean=-6)
        place_ball((CC.x + 2.5, CC.y + 1.0, 0.12))


def park(*ps):
    for p in ps:
        p.root.location = (0, -3000, -200); p.root.rotation_euler = (0, 0, 0)


# ---------------------------------------------------------------- the goose ref, also fifty feet tall
GS = 12.0
REFT = goose_template("refgoose_tpl", ref=True)
GOOSE = hero_goose(REFT, "giant_goose")
RINGS = STR.honk_rings("ghonk", 4)
fb = STR.Batch("flag")
fb.box((2.6, 2.6, 0.12), (0, 0, 0), smat("flag", (1.0, 0.85, 0.05), ST))
FLAG = fb.done(); FLAG.location = (0, -3000, -200)


def goose_at(t, x, y, face, speed=0.6, honk=False):
    waddle(GOOSE, t, x, y, face, speed=speed, s=GS, honk=honk)
    GOOSE.location.z += 0.35 * abs(math.sin(t * 9 * speed))


def beak(face):
    f = math.radians(face)
    return GOOSE.location + Vector((0.66 * GS * math.sin(f), 0.66 * GS * math.cos(f), 1.13 * GS))


def honk_big(t, t0, origin, direction, dur=1.1, k=5.0):
    d = Vector(direction).normalized(); rot = d.to_track_quat("Z", "Y").to_euler()
    for i, r in enumerate(RINGS):
        a = t - t0 - i * 0.18
        u = (a / dur) % 1.0 if a > 0 else -1
        if 0 <= u <= 1:
            sc = k * (0.25 + 1.3 * u)
            r.location = Vector(origin) + d * k * (0.4 + 4 * u); r.rotation_euler = rot; r.scale = (sc, sc, sc * (1 - u) + 0.05 * k)
        else:
            r.scale = (0, 0, 0)


# ---------------------------------------------------------------- every window downtown: dark when broken + shard clouds
WINM = bpy.data.materials.get("slab_window")
_bld = bpy.data.objects["buildings"]
SHARDS = []
SHM = STR.glow("shard", (0.75, 0.9, 1.0), 1.6)
_rnd = random.Random(55)
_groups = {}
for poly in _bld.data.polygons:
    if _bld.data.materials[poly.material_index] != WINM or abs(poly.normal.x) < 0.9:
        continue
    c = poly.center.copy(); c.z *= BLDZ
    if c.x * poly.normal.x > 0:                    # back faces of the window bands
        continue
    side = 1 if c.x > 0 else -1
    vs = [_bld.data.vertices[i].co for i in poly.vertices]
    wy = max(v.y for v in vs) - min(v.y for v in vs)
    key = (side, int((c.y + 200) // 25))
    for _ in range(max(1, int(wy / 1.8))):
        _groups.setdefault(key, []).append((c.y + _rnd.uniform(-wy / 2, wy / 2), c.z + _rnd.uniform(-0.3, 0.3), _rnd.uniform(0.05, 0.55)))
for (side, kk), pts in _groups.items():
    ox = side * 15.48; oy = sum(p[0] for p in pts) / len(pts)
    bins = [STR.Batch(f"shards_{side}_{kk}_{bi}") for bi in range(5)]
    used = set()
    for y, z, out in pts:
        bi = _rnd.randrange(5); used.add(bi)
        sz = _rnd.uniform(0.45, 0.9)
        bins[bi].box((sz, sz * 0.8, 0.05), (-side * out * 3, y - oy + _rnd.uniform(-0.6, 0.6), z), SHM, rz=_rnd.uniform(0, 6), rx=_rnd.uniform(0, 6))
    for bi in sorted(used):
        o = bins[bi].done()
        o["home"] = (ox, oy, side, 6.0 + 4.0 * bi, 0.25 + 0.12 * bi); o.location = (0, -3000, -200)
        SHARDS.append(o)
_WIN_P = WINM.node_tree.nodes["Principled BSDF"]


def windows(t):
    broke = t >= B["windows"]
    _WIN_P.inputs["Base Color"].default_value = (0.03, 0.035, 0.05, 1) if broke else (0.45, 0.62, 0.78, 1)
    _WIN_P.inputs["Coat Weight"].default_value = 0.0 if broke else 0.6
    u = t - B["windows"]
    for o in SHARDS:
        if u < 0:
            o.location = (0, -3000, -200); continue
        ox, oy, side, v, gk = o["home"]
        o.location = (ox - side * v * (1 - math.exp(-u * 1.8)) / 1.8, oy, -9.8 * gk * u * u)


print('[t] shards', round(_tm.time() - _T, 1), flush=True)
# ---------------------------------------------------------------- world state + helpers
def reset(t):
    park(*TINY, ped)
    for c in POOL + [van, prius, ped_car]:
        park_car(c)
    GOOSE.location = (0, -3000, -200); GOOSE.scale = (GS, GS, GS)
    for r in RINGS:
        r.scale = (0, 0, 0)
    FLAG.location = (0, -3000, -200)
    place_ball((0, 0, -50), False)
    bus.location = (0, -3000, -200)
    arena.location = (0, 0, 0)
    crowd(False)
    windows(t)
    debris(t)
    # roof: on until he rips it (s03), gone after
    if t < B["rip"]:
        ROOF.location = ROOF_REST; ROOF.rotation_euler = (0, 0, 0)
    else:
        ROOF.location = (0, -3000, -200)
    dunk_bus_state(t)
    # the Prius he flattened stays flat
    if t >= B["prius"] + 0.05:
        prius.drive(PRIUS_AT.x, PRIUS_AT.y, 180, dist=0.0)
        prius.root.scale = (1.25, 1.06, 0.07)
    # the flag stays on his head once it lands
    shaq.root.rotation_euler = (0, 0, 0)


def flag_on_head():
    WD.settle()
    M = shaq.neck.matrix_world @ Matrix.Translation((0.05 * s_, -0.03 * s_, 0.668 * s_)) @ Matrix.Rotation(math.radians(6), 4, "X") @ Matrix.Rotation(0.4, 4, "Z")
    FLAG.matrix_world = M


def shake(pos, tgt, amp, t):
    if amp <= 0:
        return pos, tgt
    o1 = Vector((math.sin(t * 37.1), math.sin(t * 29.3 + 1.0), math.sin(t * 43.7 + 2.0))) * amp
    o2 = Vector((math.sin(t * 31.3 + 0.5), math.sin(t * 41.9 + 1.5), math.sin(t * 27.7 + 2.5))) * amp * 1.6
    return Vector(pos) + o1, Vector(tgt) + o2


def cam(pos, tgt, lens, amp=0.0, t=0.0):
    p, q = shake(pos, tgt, amp, t)
    look(tuple(p), tuple(q), lens)


def bus_on_hand(b, q, side="R"):
    h = shaq.hand_world(side)
    roof = q @ Vector((0, 0, 1))
    bus_at(b, h - roof * 0.25, q)


# ---------------------------------------------------------------- s01: the hook (Shaq downtown at the intersection's north edge)
HX, HY = 0.0, 40.0
BUS_PARK = Vector((-4.0, 47.0, BUSH))           # hook bus, parked beside his right shoe


def s01_pose(t):
    if t < 2.4:                                 # waking up: big stretch
        u = ease(clamp((t - 0.2) / 1.0)) * (1 - ease(clamp((t - 1.7) / 0.7)))
        P(HX, HY, 180, "shocked" if 0.4 < t < 1.6 else "stare", **mix(STAND, dict(STAND, armL=(0, 150), armR=(0, 150), elL=20, elR=20, lean=-8, head=-14), u))
    elif t < B["head"]:
        P(HX, HY, 180, "smug" if t > B["shoes"] else "hyped", **STAND)
    elif t < B["late"]:                         # holding the bus beside his head
        P(HX, HY, 180, "hyped", **dict(STAND, armR=(0, 158), elR=48, armL=(4, 12)))
    else:                                       # checks the watch -> late -> tosses the bus over his shoulder
        u = ease(clamp((t - B["late"]) / 0.4))
        w = ease(clamp((t - B["toss"]) / 0.35))
        armR = (lerp(0, -38, w), lerp(158, 40, w)); elR = lerp(48, 10, w)
        P(HX, HY, 180, "shocked" if t > B["late"] + 0.5 else "stare",
          **dict(STAND, armR=armR, elR=elR, armL=(lerp(4, 74, u), lerp(12, 22, u)), elL=lerp(14, 100, u), head=lerp(0, 24, u) * (1 - w)))


def s01_hook(t):
    reset(t)
    s01_pose(t)
    traffic(t, 10, 100, avoid=[(4.5, 20, 6), (-5.0, 40, 10), (5.0, 30, 6), (8.5, 20, 5)], seed=2)
    # the hook bus: parked by his shoe, then in his hand by his head, then tossed
    if t < B["head"]:
        bus_at(bus, BUS_PARK, Q_PARK_S)
    elif t < B["toss"] + 0.3:
        bus_on_hand(bus, Q_PARK_S); bus.location.z += BUSH + 0.25
    else:
        u = t - (B["toss"] + 0.3)
        bus_on_hand(bus, Q_PARK_S); bus.location.z += BUSH + 0.25
        p0 = Vector(bus.location)
        bus.location = p0 + Vector((-4, 24, 16)) * u + Vector((0, 0, -4.9 * u * u))
        bus.rotation_quaternion = Q_PARK_S @ Quaternion((1, 0, 0), u * 4.0)
    if B["shoes"] - 0.2 < t < B["head"]:        # a guy who got out of his car to look up
        rb = shoe("R")
        ped.set_face("scared"); ped.pose(rb[0].x + 0.6, rb[0].y - 2.6, 0, head=-25, lean=-10, armL=(10, 30), armR=(10, 30), elL=40, elR=40)
    if t < B["tall"]:                           # street level: tilt up from his shoes to his face
        u = ease(clamp(t / 2.0))
        cam((4.0, 18.0, 1.3), (0, HY, lerp(1.0, 13.0, u)), 18)
    elif t < B["shoes"]:                        # fifty feet: high and wide over the cross street
        u = ease((t - B["tall"]) / (B["shoes"] - B["tall"]))
        cam(vlerp((9.0, -14.0, 21.0), (8.0, -8.0, 19.0), u), (0, HY, 7.5), 22)
    elif t < B["head"]:                         # size four thousand shoes
        rb = shoe("R")
        cam((3.6, rb[0].y - 9.5, 1.0), ((rb[0].x + rb[1].x) / 2, (rb[0].y + rb[1].y) / 2 - 1.5, 1.3), 22)
    elif t < B["late"]:                         # a head the size of a bus
        u = ease((t - B["head"]) / (B["late"] - B["head"]))
        cam(vlerp((-1.5, 20.0, 12.0), (-1.8, 22.5, 12.0), u), (-2.6, HY, 11.6), 30)
    else:                                       # and he's late for tip off
        cam((12.0, 16.0, 8.0), (-1.0, HY, 10.0), 24)


# ---------------------------------------------------------------- s02: rush hour (walking south, punt the van, flatten the Prius)
TS2 = B["s02"]; TP = B["kick"]; TPR = B["prius"]
_j = round(((TPR - TP) * W_STEP / math.pi) - 0.5 - 1.2 * W_STEP / math.pi)
PAUSE = (TPR - TP) - (_j + 0.5) * math.pi / W_STEP
PHI0 = -math.pi / 2 - W_STEP * (TPR - TS2 - PAUSE)
Y2 = 64.0
TC = TP + 0.6                                     # boot meets van


def tau2(t):
    return (t - TS2) - max(0.0, min(PAUSE, t - TP))


def kickpose(u):
    """u = seconds into the pause"""
    base = mix(walkpose(PHI0 + W_STEP * (TP - TS2)), STAND, ease(clamp(u / 0.2)))
    if u > PAUSE - 0.25:
        base = mix(STAND, walkpose(PHI0 + W_STEP * (TP - TS2)), ease(clamp((u - (PAUSE - 0.25)) / 0.25)))
    lr, kr = 0.0, 4.0
    if 0.15 < u <= 0.5:
        v = ease((u - 0.15) / 0.35); lr, kr = 35 * v, 4 + 56 * v
    elif 0.5 < u <= 0.68:
        v = (u - 0.5) / 0.18; lr, kr = lerp(35, -75, v), lerp(60, 5, v)
    elif 0.68 < u <= 1.05:
        v = ease((u - 0.68) / 0.37); lr, kr = lerp(-75, 0, v), lerp(5, 4, v)
    k = clamp(min(u / 0.15, (PAUSE - 0.2 - u) / 0.2))
    base["legR"] = lerp(base["legR"], lr, k); base["knR"] = lerp(base["knR"], kr, k)
    base["lean"] = lerp(base["lean"], -8 if 0.45 < u < 0.9 else 2, k)
    base["armL"] = (lerp(base["armL"][0], -20, k), lerp(base["armL"][1], 35, k))
    base["armR"] = (lerp(base["armR"][0], 30, k), lerp(base["armR"][1], 28, k))
    return base


def s02_pose(t):
    tau = tau2(t); phi = PHI0 + W_STEP * tau
    y = Y2 - V_WALK * tau
    if TP <= t < TP + PAUSE:
        P(0, y, 180, "hyped", **kickpose(t - TP))
    else:
        wp = walkpose(phi)
        if TPR - 0.95 < t < TPR:                # high step: lift the left boot over the Prius, then stomp straight down on the roof
            u = (t - (TPR - 0.95)) / 0.95
            h = math.sin(math.pi * min(1.0, u / 0.72)) if u < 0.72 else 0.0
            d = 1 - ease(clamp((u - 0.72) / 0.28)) if u >= 0.72 else 1.0
            lift = h if u < 0.36 else (1.0 if u < 0.72 else d)
            wp["knL"] += 85 * lift; wp["legL"] -= 58 * lift
        P(0, y, 180, "smug" if t > B["notice"] else "determined", **wp)
    return y, phi


# where the van sits (rear bumper exactly at the boot at contact) and where the Prius sits (under his left shoe at the plant)
s02_pose(TC); _rb = shoe("R")
VAN_AT = Vector(((_rb[0].x + _rb[1].x) / 2, _rb[0].y - van.L / 2 - 0.05, 0))
VAN_V = Vector((-2.0, -30.0, 24.0))
s02_pose(TPR); _lb = shoe("L")
PRIUS_AT = Vector(((_lb[0].x + _lb[1].x) / 2, (_lb[0].y + _lb[1].y) / 2, 0))
print(f"[ep14] PAUSE={PAUSE:.2f} VAN_AT={tuple(round(v, 2) for v in VAN_AT)} PRIUS_AT={tuple(round(v, 2) for v in PRIUS_AT)}", flush=True)


def s02_city(t):
    reset(t)
    y, phi = s02_pose(t)
    traffic(t, 14, 110, avoid=[(PRIUS_AT.x + 3.0, PRIUS_AT.y - 9.0, 4.5), (PRIUS_AT.x + 2.0, PRIUS_AT.y + 6.0, 4.0)], seed=5)
    # the van: parked in his path, then punted into the sky
    if t < TC:
        van.drive(VAN_AT.x, VAN_AT.y, 180, dist=0.0)
    elif t < TC + 2.6:
        u = t - TC
        van.drive(VAN_AT.x, VAN_AT.y, 180, dist=0.0)
        van.root.location = VAN_AT + VAN_V * u + Vector((0, 0, 1.0))
        van.root.rotation_euler = (math.radians(-760 * u), math.radians(200 * u), math.pi)
    # the Prius: squashed by his left shoe as it comes down, flat after
    if t < TPR + 0.05:
        prius.drive(PRIUS_AT.x, PRIUS_AT.y, 180, dist=0.0)
        if t > TPR - 0.6:
            lb = shoe("L")
            over = lb[0].x - 0.3 < PRIUS_AT.x + 0.93 and lb[1].x + 0.3 > PRIUS_AT.x - 0.93 and lb[0].y < PRIUS_AT.y + 2.25 and lb[1].y > PRIUS_AT.y - 2.25
            k = clamp(lb[0].z / 1.52) if over else 1.0
            k = max(0.07, k)
            prius.root.scale = (1 + 0.25 * (1 - k), 1 + 0.06 * (1 - k), k)
    amp = 0.06 * stomp(phi) if not (TP <= t < TP + PAUSE) else 0.0
    if t < TP:                                  # stomping through downtown at rush hour
        cam((-12.4, 34.0, 1.7), (0, y, 8.0), 22, amp, t)
    elif t < 15.4:                              # the punt: side-on, then follow the van up
        u = ease(clamp((t - TC) / 1.2))
        tgt = vlerp((VAN_AT.x, VAN_AT.y + 3.0, 2.5), tuple(van.root.location), u) if t > TC else (VAN_AT.x, VAN_AT.y + 3.0, 2.5)
        cam((-12.4, VAN_AT.y + 1.0, 2.0), tgt, lerp(20, 16, u), 0.08 if TC < t < TC + 0.25 else 0.0, t)
    elif t < B["notice"]:                       # he steps on a Prius
        cam((4.4, PRIUS_AT.y - 9.0, 0.9), (PRIUS_AT.x, PRIUS_AT.y, 2.4), 22, amp, t)
    elif t < B["pancake"]:                      # ...and doesn't even notice: walking with him, on his face
        cam((7.0, y - 16.0, 12.8), (0, y, 12.6), 30)
    else:                                       # the pancake, Shaq strolling off
        cam((3.4, PRIUS_AT.y + 6.0, 0.7), (PRIUS_AT.x, PRIUS_AT.y - 3.0, 1.2), 20)


# ---------------------------------------------------------------- s03: the arena (doesn't fit, rips the roof off, the nostril)
TS3 = B["s03"]
Y3A = Y_RIP + V_WALK * (B["fit"] - 0.25 - TS3)


def roof_state(t, hz):
    """roof hinged on its south edge, north edge riding his hands; then flung west, spinning"""
    D = 2 * (AR + 0.7)
    hinge = Vector((AC.x, AC.y - AR - 0.7, ROOF_REST.z))
    th = math.asin(clamp((hz - ROOF_REST.z) / D))
    M = Matrix.Translation(hinge) @ Matrix.Rotation(th, 4, "X") @ Matrix.Translation(ROOF_REST - hinge)
    tf = B["fling"]
    if t > tf:
        u = t - tf
        M = Matrix.Translation(Vector((-32, 10, 26)) * u + Vector((0, 0, 3)) * u * u) @ M
        c = M.translation.copy()
        M = Matrix.Translation(c) @ Matrix.Rotation(math.radians(-260 * u), 4, "Y") @ Matrix.Rotation(math.radians(90 * u), 4, "Z") @ Matrix.Translation(-c) @ M
    ROOF.matrix_world = M


def lean_pose(a, el=12):
    return dict(STAND, z=1.0, lean=24, head=40, armL=(a, 26), armR=(a, 26), elL=el, elR=el, legL=-4, legR=12, knL=6, knR=16)


Y_LEAN = Y_RIP - 1.4                            # far enough in that his face clears the wall
_best = None
for _el in range(0, 130, 4):                    # bend the elbows until the palms land on the wall top (not through it)
    _a = solve(lambda a: hands_mid(lean_pose(a, _el), Y_LEAN).z, 40, 160, AWH + 0.95)
    _h = hands_mid(lean_pose(_a, _el), Y_LEAN)
    _e = shaq.limbs["L"]["el"].matrix_world.translation
    _clip = max(0.0, (WALL_OUT + 0.5) - _e.y) * max(0.0, (AWH + 0.85) - _e.z)     # elbow/forearm through the wall
    _err = abs(_h.y - (WALL_IN - 0.15)) + 3 * abs(_h.z - (AWH + 0.95)) + 20 * _clip
    if _best is None or _err < _best[0]:
        _best = (_err, _a, _el)
A_LEAN, EL_LEAN = _best[1], _best[2]
LEANIN = lean_pose(A_LEAN, EL_LEAN)
print(f"[ep14] A_LEAN={A_LEAN:.1f} EL={EL_LEAN} Y_LEAN={Y_LEAN:.2f} hands={tuple(round(v, 2) for v in hands_mid(LEANIN, Y_LEAN))}", flush=True)


def s03_arena(t):
    reset(t)
    traffic(t, -80, -20, seed=7)
    tf, tr = B["fit"], B["rip"]
    if t < tf - 0.25:                           # walks up the plaza
        tau = t - TS3
        P(0, Y3A - V_WALK * tau, 180, "determined", **walkpose(W_STEP * tau))
    elif t < tr:                                # doesn't fit: peers down at the tiny door
        u = ease(clamp((t - (tf - 0.25)) / 0.5))
        P(0, Y_RIP, 180, "sad" if t > tf + 0.8 else "shocked", **mix(STAND, dict(STAND, head=30, crouch=0.05, lean=10, armL=(8, 18), armR=(8, 18)), u))
    elif t < B["inside"]:                       # rips the roof off
        u = ease(clamp((t - tr) / 0.25))         # reach
        lift = 48 * ease(clamp((t - (tr + 0.3)) / 0.5))
        thr = ease(clamp((t - B["fling"]) / 0.35))
        pose = mix(dict(STAND, lean=10, head=20), rip_pose(A_RIP, lift), u)
        if thr > 0:
            pose = mix(pose, dict(STAND, lean=-4, armL=(10, 150), armR=(10, 150), elL=10, elR=10), thr)
        P(0, Y_RIP, 180, "hyped" if t > B["fling"] else "determined", **pose)
        hz = (shaq.hand_world("L").z + shaq.hand_world("R").z) / 2 if t < B["fling"] + 0.02 else None
        if t < tr + 0.25:
            ROOF.location = ROOF_REST; ROOF.rotation_euler = (0, 0, 0)
        else:
            if hz is None:
                P(0, Y_RIP, 180, "hyped", **mix(dict(STAND, lean=10, head=20), rip_pose(A_RIP, 48), 1.0))
                hz = (shaq.hand_world("L").z + shaq.hand_world("R").z) / 2
                P(0, Y_RIP, 180, "hyped", **pose)
            roof_state(t, max(ROOF_REST.z, hz))
    else:                                       # leans in over the open arena and stares down
        u = ease(clamp((t - B["inside"]) / 0.8))
        P(0, lerp(Y_RIP, Y_LEAN, u), 180, "stare", **mix(STAND, LEANIN, u))
    crowd(up=t > B["inside"] - 0.1)
    if t < tf:                                  # he gets to the arena
        cam((22.0, -88.0, 16.0), (0, -108.0, 7.0), 22)
    elif t < tr:                                # and he doesn't fit
        cam((9.0, WALL_OUT + 6.5, 1.3), (0, WALL_OUT, 3.5), 16)
    elif t < B["inside"]:                       # so he rips the roof off
        cam((28.0, -96.0, 9.0), (-4.0, -110.0, 13.0), 20, 0.05 if B["fling"] < t < B["fling"] + 0.4 else 0.0, t)
    elif t < B["nostril"]:                      # twenty thousand fans staring up
        cam((CC.x + 7.0, CC.y - 6.0, 1.7), (0, WALL_IN, 10.5), 18)
    else:                                       # at a giant nostril
        u = ease((t - B["nostril"]) / (B["s04"] - B["nostril"]))
        n_ = nose()
        cam((n_.x + 0.4, n_.y - 3.4, max(n_.z - 0.5, AWH + 0.75)), (n_.x, n_.y + 0.4, n_.z + 1.2), lerp(19, 27, u))


# ---------------------------------------------------------------- s04: the dunk
TSL, TI = B["slam"], B["impact"]
TSTEP0, TSTEP1 = TSL - 0.15, TSL + 0.65
TS_SW = TSTEP1 + 0.05                           # the swing starts


def s04_pose(t):
    if t < B["pick"]:                           # watching the tip from outside the wall
        P(0, Y_PICK, 180, "determined", **dict(STAND, head=22, lean=6))
        return
    if t < B["pick"] + 0.5:                     # reach down
        u = ease((t - B["pick"]) / 0.5)
        P(0, Y_PICK, 180, "determined", **mix(dict(STAND, head=22, lean=6), grab_pose(L_GRAB), u))
        return
    if t < TSTEP0:                              # lift it overhead
        u = ease(clamp((t - (B["pick"] + 0.55)) / 0.75))
        P(0, Y_PICK, 180, "hyped", **mix(grab_pose(L_GRAB), OVER, u))
        return
    if t < TSTEP1:                              # one big step up to the wall, bus over his head
        u = (t - TSTEP0) / (TSTEP1 - TSTEP0)
        P(0, lerp(Y_PICK, Y_DUNK, ease(u)), 180, "hyped", **dict(OVER, **{k: v for k, v in walkpose(math.pi * u, 20).items() if k.startswith(("leg", "kn"))}))
        return
    if t < TI:                                  # the swing
        u = ease((t - TS_SW) / (TI - TS_SW)) if t > TS_SW else 0.0
        P(0, Y_DUNK, 180, "hyped", **mix(OVER, DUNK, u))
        return
    u = ease(clamp((t - (TI + 0.5)) / 0.6))     # let go, stand up, celebrate
    v = ease(clamp((t - B["shake"]) / 0.4))
    end = dict(STAND, armL=(0, 150), armR=(0, 150), elL=15, elR=15, lean=-6) if v > 0 else dict(STAND, lean=4)
    P(0, Y_DUNK, 180, "hyped", **mix(DUNK, mix(dict(STAND, lean=4), end, v), u))


def dunk_bus_state(t):
    """dunk bus: parked on the plaza until he grabs it, rides his hand, ends nose-down through the rim into the floor"""
    tg = B["pick"] + 0.5
    if t < B["s04"] - 0.5:
        if t >= TI + 0.25:
            bus_at(dbus, G_DUNK + D_DUNK * (3.05 / math.sin(A_DUNK)), Q_K2)
        else:
            bus_at(dbus, H_GRAB - Vector((0, 0, 0.25)), Q_K0)
        return
    if t < tg:
        bus_at(dbus, H_GRAB - Vector((0, 0, 0.25)), Q_K0); return
    if t < TI:
        return "hand"
    u = ease(clamp((t - TI) / 0.25))
    bus_at(dbus, G_DUNK + D_DUNK * (3.05 / math.sin(A_DUNK)) * u, Q_K2)


def s04_bus(t):
    tg = B["pick"] + 0.5
    if not (tg <= t < TI):
        return
    if t < B["pick"] + 0.55 + 0.75:
        q = Q_K0.slerp(Q_K1, ease(clamp((t - (B["pick"] + 0.55)) / 0.75)))
    elif t < TS_SW:
        q = Q_K1
    else:
        q = Q_K1.slerp(Q_K2, ease((t - TS_SW) / (TI - TS_SW)))
    bus_on_hand(dbus, q)


def s04_dunk(t):
    reset(t)
    traffic(t, -80, -20, seed=7)
    s04_pose(t)
    s04_bus(t)
    crowd(up=False)
    if t < B["slam"] + 1.0:
        tiny_court(t, "tip")
    else:
        tiny_court(t, "after")
    shk = 0.0
    if TI < t < TI + 0.6:
        shk = 0.12 * (1 - (t - TI) / 0.6)
    if t > B["shake"]:
        shk = 0.16
        arena.location = (0.25 * math.sin(t * 47), 0.2 * math.sin(t * 39 + 1), 0.05 * math.sin(t * 53))
    if t < B["pick"]:                           # tip off (inside, Shaq looming over the north wall)
        cam((CC.x + 4.0, CC.y - 10.5, 1.6), (CC.x, CC.y + 4.0, 3.0), 22)
    elif t < B["slam"]:                         # Shaq picks up a city bus
        cam((-28.0, -86.0, 6.0), (-5.0, Y_PICK - 1.0, 6.5), 21)
    elif t < B["rim"]:                          # and dunks the whole goddamn bus
        cam((CC.x + 9.0, BASE_Y - 13.0, 19.0), (RIM.x, RIM.y + 4.0, 6.5), 20, shk, t)
    elif t < B["shake"]:                        # the rim is gone, the backboard is gone
        cam((CC.x + 1.5, CC.y - 7.5, 1.3), (RIM.x, RIM.y, 2.6), 22, shk, t)
    else:                                       # the building is shaking
        cam((20.0, -95.0, 6.0), (-1.0, -110.0, 9.0), 18, shk, t)


# ---------------------------------------------------------------- s05: the goose
SY5 = -62.0


def goose_y5(t):
    return max(-20.0, 92.0 - 30.0 * (t - B["reveal"]))


def s05_goose(t):
    reset(t)
    traffic(t, -86, 120, avoid=[(7.7, -40, 5.5)], bounce=0.25 if t < B["reveal"] + 3 else 0.12, seed=9)
    gy = goose_y5(t); walking = gy > -24.0
    goose_at(t, 0.0, gy, 180, speed=0.6 if walking else 0.15, honk=B["flagrant"] - 0.3 < t < B["flagrant"] + 0.4)
    # Shaq: looks around (rumbling), sees it, scared
    yaw = 18 * math.sin((t - B["s05"]) * 2.4) * (1 - ease(clamp((t - B["ohno"]) / 0.3)))
    ex = "stare" if t < B["ohno"] else ("shocked" if t < B["flagrant"] + 1.2 else "sad")
    P(0, SY5, yaw, ex, **dict(STAND, lean=-5 if t > B["reveal"] else 0, armL=(10, 26), armR=(10, 26), elL=30, elR=30))
    tf = B["flagrant"]
    if t >= tf + 0.95:
        flag_on_head()
    elif t > tf:
        u = (t - tf) / 0.95
        a, b = beak(180), head_top()
        FLAG.location = Vector(vlerp(tuple(a), tuple(b), u)) + Vector((0, 0, 9 * math.sin(math.pi * u)))
        FLAG.rotation_euler = (u * 7, u * 3, u * 5)
    ph = t * 9 * 0.6
    amp = (0.12 * clamp((abs(math.sin(ph)) - 0.85) * 7) if walking else 0.0) + (0.05 if t < B["reveal"] else 0.0)
    if t < B["ohno"]:                           # the ground starts rumbling
        cam((7.7, -40.0, 1.3), (0, SY5, 7.0), 20, amp, t)
    elif t < B["reveal"]:                       # oh no
        cam((3.2, SY5 + 13.0, 12.8), (0, SY5, 12.6), 40, amp * 0.5, t)
    elif t < B["closeg"]:                       # the goose ref is fifty feet tall too
        cam((2.6, SY5 - 10.0, 2.0), (0, gy, 8.0), 34, amp, t)
    elif t < tf:
        hd = GOOSE.location + Vector((0, -0.43 * GS, 1.16 * GS))
        cam((7.5, hd.y - 15.0, 13.5), tuple(hd), 30, amp * 0.6, t)
    elif t < B["destroy"]:                      # flagrant foul on Shaq
        cam((16.0, SY5 - 38.0, 30.0), (0, (SY5 + GOOSE.location.y) / 2, 8.0), 24)
    else:                                       # for destroying the city
        cam((14.0, 70.0, 42.0), (0, -95.0, 2.0), 22)


# ---------------------------------------------------------------- s06: Shaq vs the goose
SY6 = 6.0
GY6 = 0.0                                       # filled below: goose spot so its head meets the swat


def swat_pose(t):
    tw, th = B["swat"], B["hit"]
    guard = dict(STAND, lean=4, armL=(30, 30), armR=(30, 30), elL=60, elR=60, legL=-8, legR=8)
    if t < tw:
        return "determined", guard
    if t < th - 0.21:                           # wind up
        u = ease((t - tw) / (th - 0.21 - tw))
        return "determined", mix(guard, dict(guard, armR=(0, 92), elR=6, twR=-55, lean=-4), u)
    if t < th + 0.03:                           # SWAT (palm meets goose chest at th)
        u = (t - (th - 0.21)) / 0.24
        return "hyped", dict(guard, armR=(0, 92), elR=6, twR=lerp(-55, 110, u), lean=lerp(-4, 10, u))
    if t < B["honk"]:
        u = ease(clamp((t - (th + 0.03)) / 0.6))
        return "hyped", mix(dict(guard, armR=(0, 92), elR=6, twR=110, lean=10), dict(guard, armR=(-10, 60), elR=20), u)
    u = ease(clamp((t - B["honk"]) / 0.3))     # blown back by the honk
    return "shocked", mix(guard, dict(STAND, lean=-20, armL=(20, 125), armR=(20, 125), elL=70, elR=70, legL=-14, legR=12), u)


P(0, SY6, 0, "hyped", **swat_pose(B["hit"])[1])
_hh = shaq.hand_world("R")
GY6 = SY6 + 9.0
print(f"[ep14] swat hand={tuple(round(v, 2) for v in _hh)} GY6={GY6:.2f}", flush=True)


def goose6(t):
    th = B["hit"]
    if t < th:
        return 0.0, GY6, 180.0, False
    u = ease(clamp((t - th) / 0.85))
    return 2.0 * u, GY6 + 6.0 * u, 180.0 + 360.0 * u, t > B["honk"]


def s06_end(t):
    reset(t)
    traffic(t, -40, 118, avoid=[(7.7, 40, 3.0)], seed=11)
    ex, pose = swat_pose(t)
    lunge = 1.2 * ease(clamp((t - (B["hit"] - 0.25)) / 0.25)) * (1 - ease(clamp((t - B["honk"]) / 0.5)))
    P(0, SY6 + lunge, 0, ex, **pose)
    flag_on_head()
    gx, gy, gf, hk = goose6(t)
    goose_at(t, gx, gy, gf, speed=0.15, honk=hk and t < B["windows"] + 1.2)
    if B["hit"] < t < B["hit"] + 0.85:
        GOOSE.rotation_euler.x += math.radians(18 * math.sin(math.pi * (t - B["hit"]) / 0.85))
    if hk:
        honk_big(t, B["honk"] + 0.1, beak(gf), (0, -1, -0.1))
    amp = 0.0
    if B["hit"] < t < B["hit"] + 0.3:
        amp = 0.08
    if B["honk"] < t < B["final"]:
        amp = 0.1
    if t < B["swat"]:                           # Shaq versus the giant goose: over the shoulder
        cam((8.5, SY6 - 10.0, 8.0), (-0.5, GY6, 10.5), 20)
    elif t < B["honk"]:                         # he swats it
        cam((26.0, (SY6 + GY6) / 2 - 2.0, 34.0), (0, (SY6 + GY6) / 2 + 1.0, 10.0), 24, amp, t)
    elif t < B["windows"]:                      # it honks so hard...
        cam((5.0, SY6 - 10.0, 3.0), (0, GY6 + 3.0, 12.0), 22, amp, t)
    elif t < B["aerial"]:                       # every window downtown explodes
        cam((0.0, 40.0, 5.0), (0, 100.0, 8.0), 20, amp, t)
    elif t < B["final"]:
        cam((3.0, 62.0, 72.0), (0, 22.0, 0.0), 24, amp * 0.5, t)
    else:                                       # final score? the city lost.
        u = ease((t - B["final"]) / (DUR - B["final"]))
        cam(vlerp((32.0, -196.0, 58.0), (30.0, -205.0, 66.0), u), (0, -45.0, 2.0), 22)


SHOTS = [
    ("s01_hook", 0.0, B["s02"], s01_hook, False),
    ("s02_city", B["s02"], B["s03"], s02_city, False),
    ("s03_arena", B["s03"], B["s04"], s03_arena, False),
    ("s04_dunk", B["s04"], B["s05"], s04_dunk, False),
    ("s05_goose", B["s05"], B["s06"], s05_goose, False),
    ("s06_end", B["s06"], DUR, s06_end, False),
]

if __name__ == "__main__":
    run(SHOTS, DUR)
