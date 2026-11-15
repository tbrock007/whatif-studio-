"""Ep9: What if Wemby played a full game against 100 toddlers?  Arena set, Goof cast, the goose ref returns.
Beat times live in beats.json (voice timeline).  python3 scene.py chunk|multi|times|plan ...
The swarm is 100 posed toddlers merged into two meshes (cheap per frame); 11 hero toddlers are real rigs."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="arena", fans=[(0.1, 0.1, 0.12), (0.75, 0.76, 0.78), (0.95, 0.95, 0.95), (0.02, 0.02, 0.02), (0.55, 0.56, 0.6)])
from goof import *
import field as FD
from goose import goose_template, hero_goose, waddle
import world as WD
TAU = 2 * math.pi

TM = json.load(open(os.path.join(HERE, "timing.json")))
DUR = TM[-1]["end"] + 0.35
B = json.load(open(os.path.join(HERE, "beats.json")))
goofify_world(bright=True)
SILVER, BLACK, WHT = (0.75, 0.76, 0.78), (0.08, 0.08, 0.09), (0.97, 0.97, 0.97)

wemby = Goof("wemby", 2.25, dict(jersey=BLACK, trim=SILVER, number=1, team="SPURS", shorts=BLACK, socks=WHT, shoes=WHT),
             dict(skin=(0.35, 0.22, 0.14), build=0.8, hair=(0.03, 0.03, 0.03), legs=1.15),
             faces=("determined", "shocked", "scared", "sad", "bored", "smug"))
SHIRTS = [(0.95, 0.3, 0.3), (0.98, 0.8, 0.15), (0.25, 0.7, 0.85), (0.95, 0.5, 0.75), (0.4, 0.8, 0.4)]
SKINS = [(0.93, 0.77, 0.64), (0.55, 0.37, 0.25), (0.88, 0.7, 0.58), (0.4, 0.27, 0.18), (0.95, 0.8, 0.68)]
HAIRS = [(0.95, 0.8, 0.4), (0.08, 0.06, 0.05), (0.55, 0.3, 0.12), (0.2, 0.12, 0.06)]
TF = ("hyped", "determined", "smug", "flop", "shocked")


def toddler(name, i):
    look = dict(skin=SKINS[i % 5], build=1.35)
    if i % 3:
        look["hair"] = HAIRS[i % 4]
    return Goof(name, 0.85, dict(jersey=SHIRTS[i % 5], trim=WHT, shorts=(0.98, 0.98, 0.96), socks=WHT, shoes=SHIRTS[(i + 2) % 5]), look, faces=TF)


KIDS = [toddler(f"kid{i}", i) for i in range(10)]
paci = toddler("paci", 7)
PK = smat("paci", (1.0, 0.55, 0.75), "slab")
disc("paci_shield", 0.05 * paci.s, 6, (0, paci.fy + 0.02 * paci.s, 0.12 * paci.s), PK, paci.neck, (1.3, 1.0), 0, depth=0.02 * paci.s)
box("paci_ring", (0.03 * paci.s, 0.03 * paci.s, 0.03 * paci.s), (0, paci.fy + 0.045 * paci.s, 0.12 * paci.s), PK, paci.neck)

REFT = goose_template("refgoose_tpl", ref=True)
REF = hero_goose(REFT, "ref_goose")
ZM = smat("zzz", (0.75, 0.85, 1.0), "slab")
ZS = []
for i in range(3):
    z = text3d("Z", 0.35, ZM, None, (0, 0, -50), (math.pi / 2, 0, 0)); ZS.append(z)


# ---------------------------------------------------------------- the swarm: 100 toddlers, merged
def build_swarm():
    tpls = []
    for i in range(5):
        k = toddler(f"tpl{i}", i); k.set_face("hyped")
        k.pose(0, 0, 0, armL=(0, 150), armR=(0, 140), elL=20, elR=25, lean=-5)
        tpls.append(k)
    WD.settle()
    random.seed(9)
    spots = []
    while len(spots) < 100:
        x = random.uniform(-6.9, 6.9); y = random.uniform(-12.5, 10.5)
        if abs(x) < 2.25 or x * x + y * y < 2.6 ** 2:
            continue
        if all((x - a) ** 2 + (y - b) ** 2 > 0.62 ** 2 for a, b in spots):
            spots.append((x, y))
    parts = [[o for o in k.root.children_recursive if o.type == "MESH" and not o.hide_render] for k in tpls]
    from mathutils import Matrix
    groups = ([], [])
    for j, (x, y) in enumerate(spots):
        f = facing(x, y, 0, 0) + random.uniform(-30, 30)
        M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(-math.radians(f), 4, "Z") @ Matrix.Scale(random.uniform(0.9, 1.1), 4)
        for o in parts[j % 5]:
            groups[j % 2].append((o, M @ o.matrix_world))
    A = FD.merge_instances("swarmA", groups[0]); Bm = FD.merge_instances("swarmB", groups[1])
    # nap time: the same kids flat on their backs, asleep all over the court
    for i, k in enumerate(tpls):
        k.set_face("flop")
        k.pose(0, 0, 0, z=0.0015, armL=(0, 150 - 20 * i), armR=(0, 40 + 15 * i), elL=20, elR=30, legL=-10 + 6 * i, legR=8, knL=15, knR=25)
        k.root.rotation_euler = (math.pi / 2, 0, 0); k.root.location = (0, 0, 0.16 * k.s)
    WD.settle()
    parts = [[o for o in k.root.children_recursive if o.type == "MESH" and not o.hide_render] for k in tpls]
    nap = []
    for j, (x, y) in enumerate(spots + [(random.uniform(-1.9, 1.9), random.uniform(-9, 9)) for _ in range(14)]):
        if x * x + y * y < 2.0 ** 2:
            continue
        M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(random.uniform(0, TAU), 4, "Z")
        for o in parts[j % 5]:
            nap.append((o, M @ o.matrix_world))
    Z = FD.merge_instances("swarmNap", nap); Z.location = (0, 0, -50)
    for k in tpls:
        for o in list(k.root.children_recursive) + [k.root]:
            bpy.data.objects.remove(o)
    return A, Bm, Z


build_crowd()
bpy.context.view_layer.update()
_fans = [o for o in bpy.data.objects if o.type == "MESH" and (o.name.startswith("fanbody") or o.name.startswith("fanhead")) and o.location.z > -10]
FD.merge_instances("crowd", [(o, o.matrix_world.copy()) for o in _fans])
for o in _fans:
    bpy.data.objects.remove(o)
SWA, SWB, SWZ = build_swarm()


def swarm(t, hype=1.0, asleep=False):
    SWZ.location = (0, 0, 0 if asleep else -50)
    if asleep:
        SWA.location = SWB.location = (0, 0, -50); return
    SWA.location = (0, 0, 0.05 * hype * abs(math.sin(t * 7)))
    SWB.location = (0, 0, 0.05 * hype * abs(math.sin(t * 7 + 1.6)))


# ---------------------------------------------------------------- climbing: attach points on Wemby (bone, offset in units of his scale)
ATT = [("L", "kn", (0.02, 0.13, -0.22)), ("R", "kn", (-0.02, 0.13, -0.16)), ("L", "hp", (0.06, 0.15, -0.26)), ("R", "hp", (-0.04, -0.16, -0.3)),
       ("torso", None, (0.0, 0.2, 0.2)), ("torso", None, (0.0, -0.2, 0.32)), ("L", "el", (0.0, 0.0, -0.14)), ("R", "el", (0.0, 0.0, -0.14)),
       ("L", "kn", (0.0, -0.12, -0.3)), ("head", None, (0.0, 0.0, 0.66))]


def att_world(k):
    side, bone, off = ATT[k]
    if side == "torso":
        M = wemby.torso.matrix_world
    elif side == "head":
        M = wemby.neck.matrix_world
    else:
        M = wemby.limbs[side][bone].matrix_world
    return M @ Vector(tuple(v * wemby.s for v in off))


def cling(p, k, t, u=1.0, asleep=False):
    """toddler p climbs from the floor (u=0) to attach point k on Wemby (u=1)"""
    T = att_world(k)
    W = wemby.root.location
    n = Vector((T.x - W.x, T.y - W.y, 0))
    if n.length < 0.05 or ATT[k][0] == "head":
        n = Vector((math.sin(math.radians(-math.degrees(wemby.root.rotation_euler.z))), math.cos(-wemby.root.rotation_euler.z), 0))
    n.normalize()
    u = ease(u)
    on_head = ATT[k][0] == "head"
    out = 0.0 if on_head else 0.17
    x = T.x + n.x * lerp(0.9, out, u); y = T.y + n.y * lerp(0.9, out, u)
    hz = T.z if on_head else T.z - 0.1
    z = lerp(0.0, max(0.0, hz - p.base_h), u)
    f = facing(x, y, W.x, W.y) if not on_head else math.degrees(-wemby.root.rotation_euler.z)
    w = math.sin(t * 9 + k) if 0 < u < 1 and not asleep else 0.0
    p.set_face("flop" if asleep else ("determined" if 0 < u < 1 else "hyped"))
    if on_head and u >= 1:
        p.pose(x, y, f, z=z, armL=(0, 150), armR=(0, 150), elL=15, elR=15)
    else:
        p.pose(x, y, f, z=z, armL=(75 + 20 * w, 25), armR=(75 - 20 * w, 25), elL=55, elR=55, lean=10,
               legL=-55 + 20 * w if u > 0.05 else 0, knL=70 if u > 0.05 else 5, legR=-20 - 20 * w if u > 0.05 else 0, knR=50 if u > 0.05 else 5,
               head=15 if asleep else -10)


def park(*objs):
    for o in objs:
        if isinstance(o, Goof):
            o.root.location = (0, -300, 0); o.root.rotation_euler = (0, 0, 0)
        else:
            o.location = (0, -300, -50)


def reset(t):
    wemby.root.rotation_euler = (0, 0, 0)
    park(*KIDS, paci, REF, *ZS)
    swarm(t)


def wemby_hold(t, x, y, face=0.0, up=1.0, ex="determined"):
    """standing tall, ball held straight up in his right hand where nobody can reach it"""
    wemby.set_face(ex)
    wemby.pose(x, y, face, armR=(0, lerp(10, 172, up)), elR=lerp(30, 4, up), armL=(10, 25), elL=30)
    h = wemby.hand_world("R"); place_ball((h.x, h.y, h.z + 0.14 * up + 0.02))


def ring_kid(p, i, t, r=1.7, ex="hyped"):
    a = math.radians(-160 + 32 * i)
    x, y = r * math.cos(a), r * math.sin(a)
    p.set_face(ex)
    p.pose(x, y, facing(x, y, 0, 0), z=0.12 * abs(math.sin(t * 8 + i)), armL=(0, 140 + 15 * math.sin(t * 9 + i)), armR=(0, 140), elL=20, elR=20, head=-25)


# ---------------------------------------------------------------- shots
def s01_hook(t):
    reset(t)
    wemby.set_face("bored")
    wemby.pose(0, 0, 0, armR=(25, 12), elR=60, armL=(5, 12), elL=20)
    h = wemby.hand_world("R"); place_ball((h.x + 0.05, h.y + 0.1, h.z - 0.05))
    for i, k in enumerate(KIDS):
        ring_kid(k, i, t)
    if t < B["tall_shot"]:               # a hundred toddlers around one giant: slow crane down
        u = ease(t / B["tall_shot"])
        look(vlerp((-6.5, -13.5, 11.5), (-3.2, -7.5, 4.0), u), (0, 0, 1.0), 24)
    elif t < B["diapers"]:               # seven foot four: from the floor up
        look((-0.55, 0.95, 0.3), (0, 0, 2.0), 16)
    elif t < B["tipoff"]:                # tiny psychopaths in diapers: pan across the ring at their eye level
        u = (t - B["diapers"]) / (B["tipoff"] - B["diapers"])
        a = math.radians(lerp(-150, -30, u))
        look((0.0, -0.45, 0.55), (1.8 * math.cos(a), 1.8 * math.sin(a), 0.45), 24)
    else:                                # tip off
        look((5.5, -7.0, 3.4), (0, 0, 1.2), 24)


def s02_tip(t):
    reset(t)
    jb, hold, cl = B["jump"], B["hold"], B["climb"]
    up = ease(clamp((t - (jb + 0.1)) / 0.6))
    if t < jb + 0.75:                    # the ball goes up... and he just reaches up and takes it
        wemby.set_face("bored"); wemby.pose(0, 0, 0, armR=(0, lerp(10, 172, up)), elR=lerp(30, 4, up), armL=(10, 25), elL=30)
        h = wemby.hand_world("R")
        u = clamp((t - jb) / 0.75)
        place_ball(WD.ball_arc(Vector((0, 0.55, 1.0)), Vector((h.x, h.y, h.z + 0.16)), u, 0.9).to_tuple())
    else:
        wemby_hold(t, 0, 0, ex="smug" if t < cl + 1.0 else "scared")
    for i, k in enumerate(KIDS):
        if i == 0 and t < cl:            # the tiny jumper, still jumping for a ball that's gone
            k.set_face("determined")
            k.pose(0, 0.75, 180, z=0.3 * abs(math.sin((t - jb) * 6)) if t > jb else 0, armL=(0, 160), armR=(0, 160), elL=10, elR=10)
            continue
        c0 = cl + 0.22 * i
        if t < c0:
            ring_kid(k, i, t, r=1.3, ex="determined" if t > hold else "hyped")
        else:
            cling(k, i, t, clamp((t - c0) / 1.3))
    if t < hold:                         # jump ball: medium
        look((1.4, 4.2, 1.7), (0, 0, 1.6), 26)
    elif t < cl:                         # holds it up: from the floor, toddlers reaching for nothing
        look((0.35, 0.75, 0.35), (0, 0, 2.6), 16)
    elif t < B["tree"]:                  # they start climbing
        look((2.0, 2.7, 1.2), (0, 0, 1.1), 26)
    else:                                # like a goddamn tree: slow orbit
        a = math.radians(lerp(62, 118, (t - B["tree"]) / (B["s03"] - B["tree"])))
        look((3.2 * math.cos(a), 3.2 * math.sin(a), 2.0), (0, 0, 1.6), 22)


RY = RIM.y - 0.42


_DD = {}
DUNK_POSE = dict(lean=14, armR=(30, 155), elR=5, armL=(0, 150), elL=10, legL=-25, knL=35, legR=10, knR=20)


def dunk_delta():
    """how far (x, y, z) his body has to travel so the dunking hand ends up right on the rim"""
    if "d" not in _DD:
        wemby.pose(0, RY, 0, z=0.6, **DUNK_POSE)
        h = wemby.hand_world("R")
        _DD["d"] = Vector((RIM.x - h.x, RIM.y - 0.1 - h.y, RIM.z + 0.2 - h.z))
    return _DD["d"]


def wemby_dunk(T, t):
    """walk the aisle to the rim with 10 toddlers attached, rise until the hand is at the rim, slam it through"""
    w0, dk = B["walk"], B["dunk"]
    D = dunk_delta()
    if T < dk - 0.55:
        u = clamp((T - w0) / (dk - 0.55 - w0))
        y = lerp(0.0, RY, u)
        wemby.set_face("determined")
        wemby.pose(0, y, 0, lean=8, armR=(0, 172), elR=4, armL=(25 + 20 * math.sin(T * 6), 20), elL=40, **(run_cycle(T, 6, 22) if 0 < u < 1 else {}))
        h = wemby.hand_world("R"); place_ball((h.x, h.y, h.z + 0.16))
    else:
        v = T - (dk - 0.55)                      # 0 takeoff, 0.55 hand at the rim, 1.2 landed
        k = ease(clamp(v / 0.55))
        arc = math.sin(0.5 * math.pi * clamp(v / 0.55)) if v < 0.55 else math.cos(0.5 * math.pi * clamp((v - 0.55) / 0.65))
        wemby.set_face("determined" if v < 0.55 else "smug")
        up = v < 0.85
        wemby.pose(D.x * k, RY + D.y * k, 0, z=(0.6 + D.z) * arc, **(DUNK_POSE if up else dict(lean=4, armR=(20, 30), elR=5, armL=(20, 30), elL=10)))
        h = wemby.hand_world("R")
        if v < 0.5:                              # ball rides up in his hand
            place_ball((h.x, h.y + 0.04, h.z + 0.14))
        elif v < 0.62:                           # hand at the rim: jam it down into the cylinder
            u = (v - 0.5) / 0.12
            place_ball(vlerp((h.x, h.y + 0.04, h.z + 0.14), (RIM.x, RIM.y, RIM.z + 0.02), u))
        else:                                    # through the net to the floor
            d = v - 0.62
            place_ball((RIM.x, RIM.y, max(0.12, RIM.z + 0.02 - 5 * d * d - 1.2 * d)))
    for i, k_ in enumerate(KIDS):
        cling(k_, i, T, 1.0)
    return wemby.root.location


def s03_dunk(t):
    reset(t)
    p = B["poster"]
    T = t if t < p else B["dunk"] - 0.55 + (t - p) * 0.45      # slow-mo replay: posterized a daycare
    W = wemby_dunk(T, t)
    swarm(t, 1.6 if t > B["dunk"] else 1.0)
    if t < B["dunk"] - 0.7:              # walking it in, toddlers on every limb: in front of him
        look((1.9, W.y + 4.3, 1.7), (0, W.y, 1.5), 24)
    elif t < p:                          # the dunk: side
        look((1.7, RY - 3.6, 2.4), (0, RY + 0.2, 2.6), 24)
    else:                                # REPLAY from under the rim
        look((1.3, RY - 3.3, 0.4), (0, RY, 2.6), 19)


WX, WY = 0.0, -5.0


def spread(p, deg):
    """legs apart sideways (the kit only swings legs forward/back)"""
    p.limbs["L"]["hp"].rotation_euler[1] = math.radians(deg)
    p.limbs["R"]["hp"].rotation_euler[1] = math.radians(-deg)


def fallen(t, t0=None, ex="shocked"):
    """flat on his back where he got crossed up (falls backward over 0.45s from t0)"""
    a = 1.0 if t0 is None else ease(clamp((t - t0) / 0.45))
    wemby.set_face(ex)
    wemby.pose(WX, WY, 180, z=0.0015, armL=(0, lerp(80, 150, a)), armR=(0, lerp(80, 150, a)), elL=20, elR=20, legL=-10, legR=8, knL=15, knR=10)
    wemby.root.rotation_euler = (math.radians(88 * a), 0, -math.radians(180))
    wemby.root.location = (WX, WY, 0.16 * a)


def paci_path(t):
    """dribbles up, crossover, between the legs, stops behind him and turns around"""
    keys = [(B["s04"], (0.0, WY - 7.0)), (B["cross"] - 0.7, (0.0, WY - 1.9)), (B["cross"] - 0.3, (-0.55, WY - 1.7)),
            (B["cross"] + 0.1, (0.55, WY - 1.55)), (B["legs"] - 0.6, (WX, WY - 1.3)), (B["legs"] + 0.5, (WX, WY + 1.6)),
            (B["legs"] + 1.0, (WX, WY + 2.6))]
    for (a, pa), (b, pb) in zip(keys, keys[1:]):
        if t <= b:
            u = clamp((t - a) / (b - a)); return Vector((lerp(pa[0], pb[0], u), lerp(pa[1], pb[1], u), 0)), t < keys[-1][0]
    return Vector((*keys[-1][1], 0)), False


def s04_ankles(t):
    reset(t)
    P, moving = paci_path(t)
    lunge = ease(clamp((t - (B["cross"] - 0.1)) / 0.35))
    if t < B["fall"]:
        wemby.set_face("determined" if t < B["cross"] else "shocked")
        wemby.pose(WX, WY, 180, crouch=0.04, lean=lerp(10, 30, lunge), armL=(lerp(15, 60, lunge), 75), armR=(lerp(15, 40, lunge), 75), elL=20, elR=20)
        spread(wemby, 31)
    else:
        fallen(t, B["fall"])
    handed = "R" if t < B["cross"] - 0.3 or t > B["cross"] + 0.1 else "L"
    paci.set_face("smug" if t > B["cross"] else "determined")
    turned = t > B["legs"] + 1.0
    duck = clamp(1 - abs(t - (B["legs"] - 0.05)) / 0.45) if not turned else 0.0      # ducks under the crotch
    rc = run_cycle(t, 14, 30) if moving else {}
    if duck > 0:
        rc = dict(rc, knL=rc.get("knL", 0) + 50 * duck, knR=rc.get("knR", 0) + 50 * duck)
    paci.pose(P.x, P.y, 0, crouch=0.28 * duck, lean=0 if turned else 15 + 30 * duck, armR=(30, 8), elR=50, armL=(30, 8), elL=50, **rc)
    if turned:
        place_ball((P.x + 0.25, P.y + 0.2, 0.12))
    else:
        h = paci.hand_world(handed); place_ball(WD.dribble_ball(h, t, 3.5))
    if t < 30.2:                         # other end: wide
        look((4.5, WY - 13.5, 2.6), (0, WY - 4, 1.2), 24)
    elif t < B["cross"] + 0.3:           # low, in front of the toddler: the giant behind him
        look((P.x + 0.8, P.y - 2.6, 0.55), (P.x, P.y + 2.0, 0.9), 26)
    elif t < B["fall"]:                  # side-on, low: right through the legs
        look((0.25, WY - 4.2, 0.8), (0, WY, 1.1), 24)
    elif t < 36.1:                       # timber
        look((1.2, WY - 3.2, 2.6), (0, WY + 1.2, 0.4), 24)
    else:                                # the smug little bastard, Wemby flat behind him
        look((P.x + 0.35, P.y + 1.7, 0.6), (P.x, P.y, 0.55), 28)


def s05_goose(t):
    reset(t)
    P = Vector((0.0, WY + 2.6, 0))
    paci.set_face("smug"); paci.pose(P.x, P.y, 0, armR=(20, 15), elR=40, armL=(80, 10), elL=120)
    place_ball((P.x + 0.25, P.y + 0.2, 0.12))
    tall = B["tall"]
    gx, gy = 1.5, WY + 1.2
    u = ease(clamp((t - B["s05"]) / 2.2))
    rx, ry = lerp(6.5, gx, u), lerp(WY + 2.5, gy, u)
    honk = B["tech"] <= t < B["tech"] + 1.4 and (t * 3) % 1 < 0.5
    if t < tall:
        fallen(t, ex="sad")
        waddle(REF, t, rx, ry, facing(rx, ry, WX, WY + 1.5), speed=0.5 if u < 1 else 0.25, s=1.4, honk=honk)
    else:                                # he gets up. the goose looks up at him. for being too tall.
        wemby.set_face("sad"); wemby.pose(WX, WY + 1.0, 90, armL=(0, 12), armR=(0, 12), elL=10, elR=10, head=20)
        waddle(REF, t, 2.05, gy, -90, speed=0.25, s=1.3, honk=(t * 2.5) % 1 < 0.4)
    if t < B["reveal"]:                  # whistle... no. no way.
        look((1.2, WY - 4.0, 2.6), (rx, ry, 0.7), 24)
    elif t < B["tech"]:                  # it's the goose ref: push in
        v = ease((t - B["reveal"]) / (B["tech"] - B["reveal"]))
        look(vlerp((1.5, gy - 3.6, 1.2), (1.3, gy - 2.3, 1.25), v), (gx, gy, 1.2), 30)
    elif t < tall:                       # the call, over a fallen Wemby
        look((1.4, WY - 3.8, 2.4), ((gx + WX) / 2, WY + 1.2, 0.6), 24)
    else:                                # too fucking tall: goose up to Wemby
        v = ease(clamp((t - tall) / 1.2))
        look((1.5, gy - 2.6, 0.45), (gx * 0.5, gy, lerp(1.0, 2.4, v)), 20)


def nap_kid(p, i):
    a = math.radians(i * 36 + 10); r = 1.5 + 0.35 * (i % 3)
    x, y = r * math.cos(a), r * math.sin(a)
    p.set_face("flop")
    p.pose(0, 0, 0, z=0.0015, armL=(0, 150), armR=(0, 30 + 10 * i), elL=20, elR=30, legL=-10, legR=8, knL=15, knR=25)
    p.root.rotation_euler = (math.pi / 2, 0, math.radians(i * 71))
    p.root.location = (x, y, 0.16 * p.s)


def s06_end(t):
    reset(t)
    swarm(t, asleep=True)
    for i, k in enumerate(KIDS):
        nap_kid(k, i)
    v = t - B["s06"]
    look_dir = 55 * math.sin(v * 1.3) + 20 * math.sin(v * 3.1)       # turning around: where did everybody go
    wemby.set_face("shocked" if (v * 0.7) % 2 < 1 else "scared")
    wemby.pose(0, 0, 180 + look_dir, head=-5 + 10 * math.sin(v * 2), armL=(15, 35), armR=(15, 35), elL=70, elR=70, lean=-3)
    place_ball((0.6, -1.1, 0.12))
    WD.settle()
    for j, z in enumerate(ZS):          # Z's floating up off the sleepers
        hd = KIDS[j * 3].neck.matrix_world.translation
        ph = ((t * 0.6) + j / 3) % 1.0
        z.location = (hd.x + 0.2 * ph, hd.y - 0.1, hd.z + 0.25 + 0.9 * ph); z.scale = [0.5 + 0.6 * ph] * 3
    if t < B["won"]:                     # final: wide, high, a whole court of sleeping toddlers
        u = ease(v / (B["won"] - B["s06"]))
        look(vlerp((4.5, -10.5, 6.5), (3.0, -8.0, 5.0), u), (0, 0, 0.6), 24)
    elif t < B["nap"]:                   # he won
        look((1.0, -4.2, 1.8), (0, 0, 1.6), 26)
    else:                                # nap time: low across the sleepers, Wemby confused in the middle
        u = ease(clamp((t - B["nap"]) / (DUR - B["nap"])))
        look(vlerp((1.6, -3.4, 0.45), (1.2, -4.6, 0.9), u), (0, 0, 1.3), 22)


SHOTS = [
    ("s01_hook", 0.0, B["s02"], s01_hook, False),
    ("s02_tip", B["s02"], B["s03"], s02_tip, False),
    ("s03_dunk", B["s03"], B["s04"], s03_dunk, False),
    ("s04_ankles", B["s04"], B["s05"], s04_ankles, False),
    ("s05_goose", B["s05"], B["s06"], s05_goose, False),
    ("s06_end", B["s06"], DUR, s06_end, False),
]

if __name__ == "__main__":
    run(SHOTS, DUR)
