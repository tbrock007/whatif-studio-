"""Ep10: What if Steph Curry played against 50 inflatable tube men?  Arena set, Goof Steph, kit/tubeman.py, the goose ref.
Beat times live in beats.json (voice timeline, timed to words.json).  python3 scene.py chunk|multi|times|plan ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="arena", fans=[(0.05, 0.3, 0.7), (0.98, 0.75, 0.1), (0.95, 0.95, 0.95), (0.05, 0.3, 0.7), (0.12, 0.12, 0.14)])
from goof import *
import field as FD
from goose import goose_template, hero_goose, waddle
from tubeman import TubeMan
import world as WD
TAU = 2 * math.pi

TM = json.load(open(os.path.join(HERE, "timing.json")))
DUR = TM[-1]["end"] + 0.35
B = json.load(open(os.path.join(HERE, "beats.json")))
goofify_world(bright=True)
BLUE, GOLD_, WHT = (0.05, 0.3, 0.7), (0.98, 0.75, 0.1), (0.97, 0.97, 0.97)
steph = Goof("steph", 1.88, dict(jersey=BLUE, trim=GOLD_, number=30, team="GSW", shorts=BLUE, socks=WHT, shoes=WHT),
             dict(skin=(0.62, 0.43, 0.31), build=0.95, hair=(0.06, 0.04, 0.03), beard=(0.06, 0.04, 0.03), beard_style="stubble"),
             faces=("determined", "shocked", "scared", "smug", "hyped", "stare"))
REFT = goose_template("refgoose_tpl", ref=True)
REF = hero_goose(REFT, "ref_goose")

# power strip at the sideline (he unplugs all fifty) and the plug he yanks
STRIP = cube((0.5, 1.4, 0.12), (-8.3, 0.0, 0.06), smat("strip", (0.92, 0.92, 0.9), "slab"))
PLUG = cube((0.12, 0.2, 0.12), (-8.3, 0.4, 0.15), smat("plug", (0.1, 0.1, 0.1), "slab"))
CORD = cube((0.04, 1.0, 0.04), (-7.8, 0.4, 0.02), smat("cord", (0.1, 0.1, 0.1), "slab"))

# ---------------------------------------------------------------- 50 tube men: the press
COLS = [(0.95, 0.15, 0.15), (0.98, 0.8, 0.1), (0.15, 0.45, 0.95), (0.2, 0.8, 0.35), (1.0, 0.45, 0.05), (0.65, 0.25, 0.9)]
random.seed(10)
SPOTS = []
while len(SPOTS) < 50:
    x = random.uniform(-6.9, 6.9); y = random.uniform(-9.5, 11.5)
    if abs(x) < 1.25 and y < 1.5:                 # Steph's lane up the middle
        continue
    if x * x + y * y < 2.3 ** 2:                  # the logo stays open for the pull-up
        continue
    if all((x - a) ** 2 + (y - b) ** 2 > 1.45 ** 2 for a, b in SPOTS):
        SPOTS.append((x, y))
TUBES = [TubeMan(f"tm{i}", COLS[i % 6]) for i in range(50)]
# the special ones: the blocker (by the logo), the python (wraps Steph), the flyer (jumbotron), the goose's bull
WRAP, FLY, BULL, BLOCK = 0, 1, 2, 3
SPOTS[WRAP] = (1.9, 1.4); SPOTS[FLY] = (-2.6, 3.2); SPOTS[BULL] = (2.6, 4.6); SPOTS[BLOCK] = (-1.6, 2.0)
build_crowd()
bpy.context.view_layer.update()
_fans = [o for o in bpy.data.objects if o.type == "MESH" and (o.name.startswith("fanbody") or o.name.startswith("fanhead")) and o.location.z > -10]
FD.merge_instances("crowd", [(o, o.matrix_world.copy()) for o in _fans])
for o in _fans:
    bpy.data.objects.remove(o)


def face_to_steph(i, sx=0.0, sy=0.0):
    x, y = SPOTS[i]
    return facing(x, y, sx, sy)


def size_at(t):
    """somebody cranks the air: they grow to twenty feet"""
    return lerp(1.0, 1.8, ease(clamp((t - (B["crank"] + 0.3)) / 2.3)))


def wild_at(t):
    if t < B["flail"]:
        return 0.6
    if t < B["feral"]:
        return 1.4
    return lerp(1.4, 3.0, ease(clamp((t - B["feral"]) / 1.2)))


def droop_at(i, t):
    """unplugged: they deflate in a wave from the power strip"""
    if i == BULL:
        return 0.0
    x, y = SPOTS[i]
    d = math.hypot(x + 8.3, y)
    return ease(clamp((t - (B["unplug"] + 0.15 + 0.07 * d)) / 0.9))


HIDE = set()


def clear_view(t, cams, tgt, keep=()):
    """tubes whose base sits between a camera and what it's looking at get parked for that camera setup.
    Bases never move, so the set is the same on every frame of the setup (no popping between chunks)."""
    rad = 1.0 + 0.95 * size_at(t)
    T = Vector((tgt[0], tgt[1]))
    HIDE.clear()
    for c in cams:
        C = Vector((c[0], c[1])); d = T - C; L2 = max(d.length_squared, 1e-6)
        for i, (x, y) in enumerate(SPOTS):
            if i in keep:
                continue
            u = clamp((Vector((x, y)) - C).dot(d) / L2)
            if u > 0.9:
                continue
            if (C + d * u - Vector((x, y))).length < rad or (Vector((x, y)) - C).length < rad + 0.4:
                HIDE.add(i)
    for i in HIDE:
        TUBES[i].hide()


def lookc(t, cam, tgt, lens, keep=(), also=(), ctgt=None):
    """look() that first clears the tubes out of the shot (ctgt: fixed point to clear toward when tgt moves)"""
    clear_view(t, (cam,) + tuple(also), ctgt or tgt, keep)
    look(cam, tgt, lens)


def tubes(t, sx=0.0, sy=0.0, skip=()):
    sz, wd = size_at(t), wild_at(t)
    for i, tm in enumerate(TUBES):
        if i in skip or i in HIDE:
            continue
        tm.flail(t, SPOTS[i], size=sz, wild=wd, droop=droop_at(i, t), yaw=face_to_steph(i, sx, sy))


def stand(p, x, y, face, ex="determined", **kw):
    p.set_face(ex); p.pose(x, y, face, **kw)


def dribble(t, x, y, face, ex="determined", run=False):
    steph.set_face(ex)
    steph.pose(x, y, face, crouch=0.05, lean=10, armR=(30, 15), elR=60, armL=(25, 30), elL=40, **(run_cycle(t, 11, 30) if run else {}))
    h = steph.hand_world("R"); place_ball(WD.dribble_ball(h, t, 3.0))


def reset(t):
    HIDE.clear()
    REF.location = (0, -300, -50); REF.rotation_euler = (0, 0, 0); REF.scale = (1, 1, 1)
    steph.root.rotation_euler = (0, 0, 0)
    PLUG.location = (-8.3, 0.4, 0.15)


# ---------------------------------------------------------------- shots
def s01_hook(t):
    reset(t)
    tubes(t, 0, -11)
    dribble(t, 0, -11.5, 0, "stare" if t < B["weird"] else "scared")
    if t < B["flailers"]:                 # 50 tube men across the court: slow crane down from the corner
        u = ease(t / B["flailers"])
        look(vlerp((-7.5, -15.5, 12.5), (-5.5, -13.0, 5.5), u), (0, 1, 1.5), 24)
    elif t < B["fifty"]:                  # the flailing car dealership guys: faces
        u = (t - B["flailers"]) / (B["fifty"] - B["flailers"])
        x, y = SPOTS[5]
        lookc(t, (lerp(-3, 3, u), -8.0, 2.6), (lerp(-3, 3, u), -4.0, 2.6), 24, also=((-3, -8.0), (3, -8.0)), ctgt=(0, -4.0))
    elif t < B["press"]:                  # fifty of them: sweep
        u = ease((t - B["fifty"]) / (B["press"] - B["fifty"]))
        look((lerp(8.5, 4.0, u), -12.0, 4.5), (0, 2, 1.5), 22)
    elif t < B["weird"]:                  # full court press: low behind Steph, a wall of tubes
        look((0.5, -14.5, 0.9), (0, -4, 1.6), 22)
    else:                                 # this is about to get so fucking weird
        lookc(t, (0.4, -9.6, 1.6), (0, -11.5, 1.5), 28)


def steph_up(t):
    """dribbles up the lane, then gets lost in the arms"""
    u = clamp((t - (B["s02"] + 0.1)) / (B["cantsee"] - B["s02"] - 0.1))
    return lerp(-11.5, -4.0, ease(u))


def s02_press(t):
    reset(t)
    y = steph_up(t)
    lost = t > B["cantsee"]
    look_dir = 50 * math.sin((t - B["cantsee"]) * 3.5) if lost else 0
    dribble(t, 0, y, look_dir, "scared" if lost else "determined", run=not lost)
    tubes(t, 0, y)
    if t < B["flail"]:                    # bringing it up: behind him, the press ahead
        look((0.6, y - 4.5, 1.8), (0, y + 6, 1.6), 24)
    elif t < B["cantsee"]:                # they start flailing: side, tubes in the foreground
        lookc(t, (1.1, y + 2.2, 1.6), (0, y, 1.4), 22, also=((1.1, steph_up(B["flail"]) + 2.2), (1.1, steph_up(B["cantsee"]) + 2.2)), ctgt=(0, steph_up(B["cantsee"])))
    elif t < B["arms"]:                   # can't see shit: over his shoulder, nothing but arms
        look((0.35, y - 1.7, 2.15), (0, y + 4, 1.9), 22)
    else:                                 # arms everywhere: slow spin around him
        a = math.radians(lerp(-90, 30, (t - B["arms"]) / (B["s03"] - B["arms"])))
        lookc(t, (2.0 * math.cos(a), y + 2.0 * math.sin(a), 1.5), (0, y, 1.5), 22,
              also=tuple((2.0 * math.cos(math.radians(d)), y + 2.0 * math.sin(math.radians(d))) for d in (-90, -50, -10, 30)))


SX, SY = 0.0, 0.0                         # the logo


def pullup(t):
    """pull-up from the logo, swatted by a tube arm"""
    p, rel, blk = B["pull"], B["pull"] + 0.55, B["blocked"]
    j = math.sin(math.pi * clamp((t - p) / 0.9)) * 0.5
    up = ease(clamp((t - p) / 0.4))
    steph.set_face("determined" if t < blk else "shocked")
    steph.pose(SX, SY, 0, z=j, armR=(lerp(30, 160, up), 10), elR=lerp(60, 30, up), armL=(lerp(25, 140, up), 15), elL=lerp(40, 40, up),
               legL=-15 * up if j > 0.05 else 0, knL=25 * up if j > 0.05 else 0)
    h = steph.hand_world("R")
    if t < rel:
        place_ball((h.x, h.y + 0.05, h.z + 0.12))
    else:
        hd = TUBES[BLOCK].flail(blk, SPOTS[BLOCK], size=size_at(blk), wild=wild_at(blk), yaw=face_to_steph(BLOCK))[-1]
        tgt = Vector((hd.x, hd.y, hd.z + 0.35))
        if t < blk:                       # on its way... right into a tube's face
            u = (t - rel) / (blk - rel)
            place_ball(WD.ball_arc(Vector((h.x, h.y + 0.05, 2.7)), tgt, u, 0.8).to_tuple())
        else:                             # swatted into the crowd
            v = t - blk
            place_ball((tgt.x - 6.0 * v, tgt.y + 1.0 * v, max(0.12, tgt.z + 3.0 * v - 7.0 * v * v)))


def blocker_reach(t, i, sz):
    """the blocker lunges its arm at the ball"""
    TUBES[i].flail(t, SPOTS[i], size=sz, wild=1.4, yaw=facing(SPOTS[i][0], SPOTS[i][1], -0.4, 3.0))


def s03_tall(t):
    reset(t)
    pullup(t)
    tubes(t, SX, SY)
    sz = size_at(t)
    if t < B["blocked"]:                  # pull-up from the logo
        lookc(t, (1.8, -4.5, 1.6), (0, 1.5, 2.2), 24, keep=(BLOCK,))
    elif t < B["bytube"]:                 # blocked: the swat
        lookc(t, (1.4, -1.5, 3.0), (-0.6, 2.8, 3.6), 24, keep=(BLOCK,))
    elif t < B["crank"]:                  # by a tube: its stupid face
        x, y = SPOTS[BLOCK]
        P = TUBES[BLOCK].pts[-1]
        lookc(t, (x + 0.6, y - 2.6, 2.8), (P.x, P.y, P.z), 30, keep=(BLOCK,), ctgt=(x, y))
    elif t < B["forest"]:                 # they grow to twenty feet: wide, slow tilt up
        u = ease((t - B["crank"]) / (B["forest"] - B["crank"]))
        lookc(t, (5.5, -9.0, 2.0), (0, 2, lerp(2.0, 5.0, u)), 22, ctgt=(0, -1.0))
    else:                                 # a forest of noodles: from Steph's feet straight up
        look((1.2, -1.0, 0.3), (0.2, 2.5, 5.5), 16)


def helix(t, u):
    """the python: body leaves its base, coils up around Steph (u 0->1 wraps in)"""
    bx, by = SPOTS[WRAP]
    sz = size_at(t)
    flailP = TUBES[WRAP].flail(t, (bx, by), size=sz, wild=3.0, yaw=facing(bx, by, SX, SY))
    P = [Vector((bx, by, 0))]
    n = len(flailP) - 1
    for k in range(1, n + 1):
        if k <= 2:
            q = Vector((lerp(bx, SX + 0.45, k / 2), lerp(by, SY + 0.2, k / 2), 0.25 * k))
        else:
            a = (k - 2) * 1.9 + t * 1.5
            q = Vector((SX + 0.46 * math.cos(a), SY + 0.46 * math.sin(a), 0.35 + (k - 2) * 0.17))
        P.append(flailP[k].lerp(q, u))
    side = Vector((1, 0, 0)); front = Vector((SX, SY - 1, 0)) - Vector((SX, SY, 0))
    aw = lambda s, i: lerp(0.9, 0.35, u) * math.sin(9 * t + i + s * 2) - 0.5 * u
    TUBES[WRAP].solve(P, side, front.normalized(), 0.17 * lerp(sz, 1.2, u) * 0.85, aw, t, base=(bx, by))


def flyer(t):
    """rips off its fan, flies up and gets stuck in the jumbotron, hanging upside down, still flailing"""
    f0 = B["fly"]; bx, by = SPOTS[FLY]
    sz = size_at(t)
    if t < f0:
        return TUBES[FLY].flail(t, (bx, by), size=sz, wild=3.0)
    u = ease(clamp((t - f0) / 1.1))
    top = Vector((0.0, 4.0, 11.4))
    if u < 1:                             # tumbling up
        c = Vector((bx, by, 0)).lerp(top, u); c.z += 3.0 * math.sin(math.pi * u)
        P = TUBES[FLY].flail(t, (0, 0), size=sz * 0.8, wild=3.0)
        Q = [c + (p - P[0]) * 0.8 for p in P]
        ang = u * 3.0
        R = Matrix.Rotation(ang, 3, "X")
        Q = [c + R @ (q - c) for q in Q]
    else:                                 # stuck: head inside the jumbotron, body hanging down flailing
        P = TUBES[FLY].flail(t, (0, 0), size=sz * 0.8, wild=3.0)
        Q = [Vector((top.x + p.x, top.y - 1.3 + p.y * 0.3, top.z - p.z)) for p in reversed(P)]
        Q = list(reversed(Q))
    side = Vector((1, 0, 0)); front = Vector((0, -1, 0))
    aw = lambda s, i: 1.2 * math.sin(11 * t + i + s * 2)
    TUBES[FLY].solve(Q, side, front, 0.17 * sz * 0.8, aw, t, show_fan=False)
    TUBES[FLY].fan.location = (bx, by, 0.18 * sz); TUBES[FLY].fan.scale = (0.7 * sz, 0.7 * sz, 0.36 * sz)


def s04_feral(t):
    reset(t)
    wrapped = t > B["wrap"]
    u = ease(clamp((t - B["wrap"]) / 0.8))
    steph.set_face("scared" if not wrapped else "shocked")
    w = math.sin(t * 9) * 4 * u
    steph.pose(SX, SY, 0, lean=w, armL=(lerp(30, 0, u), lerp(40, 8, u)), armR=(lerp(30, 0, u), lerp(40, 8, u)), elL=lerp(50, 5, u), elR=lerp(50, 5, u),
               head=-10 * u)
    place_ball((0.6, 1.2, 0.12))
    tubes(t, SX, SY, skip=(WRAP, FLY))
    helix(t, u)
    flyer(t)
    if t < B["wrap"]:                     # feral: wide, everything going off
        a = math.radians(lerp(-120, -60, (t - B["s04"]) / (B["wrap"] - B["s04"])))
        look((8.8 * math.cos(a), 8.8 * math.sin(a), 8.0), (0, 1.5, 2.5), 22)
    elif t < B["fly"]:                    # like a goddamn python
        lookc(t, (-1.2, 4.3, 1.9), (0.0, 0.0, 1.3), 30, keep=(WRAP,))
    else:                                 # another one flies off into the jumbotron
        u2 = ease(clamp((t - B["fly"]) / 1.2))
        lookc(t, (3.5, -6.5, 2.0), (lerp(-1.5, 0, u2), lerp(2.5, 3.5, u2), lerp(4.0, 10.0, u2)), 22, keep=(FLY, WRAP), ctgt=(-1.0, 3.0))


def ride(t):
    """the goose ref rodeo-rides the top of the bull tube"""
    P = TUBES[BULL].pts
    if not P:
        return
    top = P[-1]; up = (P[-1] - P[-2]).normalized()
    REF.location = top + up * 0.32
    q = Vector((0, 0, 1)).rotation_difference(up).to_euler()
    REF.rotation_euler = (q.x + math.radians(15 * math.sin(t * 7)), q.y, q.z + math.radians(30 * math.sin(t * 2.3)))
    REF.scale = (0.9, 0.9, 0.9 * (1.2 if (t * 3) % 1 < 0.4 else 1.0))


def s05_goose(t):
    reset(t)
    steph.set_face("shocked" if t < B["flagrant"] else "scared")
    steph.pose(SX, SY, 25, armL=(0, 20), armR=(0, 20), elL=10, elR=10, head=-15)
    place_ball((0.6, 1.2, 0.12))
    tubes(t, SX, SY, skip=(FLY,))
    TUBES[BULL].flail(t, SPOTS[BULL], size=size_at(t), wild=3.0, yaw=200)
    flyer(t)
    ride(t)
    hd = TUBES[BULL].pts[-1]
    if t < B["omg"]:                      # whistle: wide
        lookc(t, (6.0, -5.5, 3.0), (1.5, 3.0, 3.5), 22, keep=(BULL, FLY))
    elif t < B["ride"]:                   # oh my god: Steph
        lookc(t, (0.7, 1.8, 1.7), (0, 0, 1.55), 28)
    elif t < B["flagrant"]:               # the goose ref is riding a tube man like a bull
        lookc(t, (4.3, -0.6, 3.6), (hd.x, hd.y, hd.z), 26, keep=(BULL,), ctgt=SPOTS[BULL])
    else:                                 # flagrant on Steph: two-shot, goose up top
        lookc(t, (-1.5, -6.0, 3.0), (1.3, 2.2, 3.6), 22, keep=(BULL,))


def s06_end(t):
    reset(t)
    wk, un, hc, rel, sw = B["walk"], B["unplug"], B["halfcourt"], B["release"], B["swish"]
    if t < un:                            # walks over to the power strip
        u = ease(clamp((t - wk) / (un - 0.3 - wk)))
        x = lerp(SX, -7.75, u)
        steph.set_face("stare")
        steph.pose(x, SY + 0.4 * u, -90 if 0 < u < 1 else (0 if u == 0 else -90), armL=(10, 15), armR=(10, 15), elL=20, elR=20,
                   **(run_cycle(t, 8, 25) if 0 < u < 1 else {}))
        place_ball((0.6, 1.2, 0.12))
    elif t < hc:                          # yanks the plug
        v = t - un
        steph.set_face("smug")
        steph.pose(-7.75, SY + 0.4, -90, lean=-10 if v > 0.15 else 15, armR=(lerp(60, 120, clamp(v / 0.25)), 10), elR=10, armL=(10, 15), elL=20,
                   crouch=0.15 if v < 0.15 else 0.0)
        h = steph.hand_world("R")
        PLUG.location = (h.x, h.y, h.z) if v > 0.1 else (-8.3, 0.4, 0.15)
        place_ball((0.6, 1.2, 0.12))
    else:                                 # half court... over a pile of deflated noodles
        steph.set_face("determined" if t < sw else "smug")
        aim = facing(-7.6, 0.0, RIM.x, RIM.y)
        up = ease(clamp((t - (rel - 0.5)) / 0.4)); f = ease(clamp((t - rel) / 0.3))
        steph.pose(-7.6, 0.0, aim, z=0.25 * math.sin(math.pi * clamp((t - (rel - 0.2)) / 0.6)),
                   armR=(lerp(lerp(30, 150, up), 120, f), 10), elR=lerp(lerp(60, 40, up), 5, f), armL=(lerp(25, 120, up), 15), elL=40)
        h = steph.hand_world("R")
        if t < rel:
            place_ball((h.x, h.y, h.z + 0.12))
        elif t < sw:
            place_ball(WD.ball_arc(Vector((-7.5, 0.25, 2.6)), Vector((RIM.x, RIM.y, RIM.z + 0.12)), (t - rel) / (sw - rel), 6.0).to_tuple())
        else:
            d = t - sw; place_ball((RIM.x, RIM.y, max(0.12, RIM.z + 0.12 - 5 * d * d - d)))
    tubes(t, -7.6, 0.0, skip=(FLY, BULL))
    TUBES[BULL].flail(t, SPOTS[BULL], size=size_at(t), wild=3.0 if t < B["still"] else 1.6, yaw=200)
    flyer(t)
    ride(t)
    if t < un - 0.1:                      # walks over to the power strip
        W_ = steph.root.location
        lookc(t, (-2.5, -6.0, 2.2), (W_.x, W_.y, 1.1), 24, ctgt=(-4.0, 0.2), also=((-2.5, -6.0),))
    elif t < hc:                          # yank: all fifty go down in a wave
        look((-8.6, -9.5, 7.0), (-1.0, 2.5, 1.0), 22)
    elif t < sw - 0.4:                    # from half court
        lookc(t, (-8.6, -3.2, 1.6), (-5.5, 4.0, 2.4), 24, keep=(BULL,))
    elif t < B["pile"]:                   # swish
        lookc(t, (1.6, 7.5, 2.4), (0, RIM.y, 3.0), 26, keep=(BULL,))
    elif t < B["still"]:                  # the pile of deflated noodles
        look((6.5, -8.5, 6.0), (0, 2.5, 0.5), 22)
    else:                                 # the goose is still riding one
        hd = TUBES[BULL].pts[-1]
        lookc(t, (1.4, -1.2, 3.0), (hd.x, hd.y, hd.z), 24, keep=(BULL,), ctgt=SPOTS[BULL])


SHOTS = [
    ("s01_hook", 0.0, B["s02"], s01_hook, False),
    ("s02_press", B["s02"], B["s03"], s02_press, False),
    ("s03_tall", B["s03"], B["s04"], s03_tall, False),
    ("s04_feral", B["s04"], B["s05"], s04_feral, False),
    ("s05_goose", B["s05"], B["s06"], s05_goose, False),
    ("s06_end", B["s06"], DUR, s06_end, False),
]

if __name__ == "__main__":
    run(SHOTS, DUR)
