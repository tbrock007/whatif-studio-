"""Ep12: What if every single person in the arena was LeBron James?  Arena set, LeBron clones everywhere:
two teams, three refs, ~1000 LeBron heads in the crowd (merged), a goose ref with LeBron's head, LeBron on the jumbotron.
Beat times live in beats.json (timed to words.json).  python3 scene.py chunk|multi|times|plan ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
PUR, GLD, WINE = (0.33, 0.12, 0.5), (0.98, 0.75, 0.1), (0.45, 0.08, 0.15)
WORLD_CFG = dict(set="arena", fans=[PUR, GLD, (0.95, 0.95, 0.95), PUR, WINE])
from goof import *
import field as FD
from goose import goose_template, hero_goose, waddle
import world as WD
from mathutils import Matrix
TAU = 2 * math.pi

TM = json.load(open(os.path.join(HERE, "timing.json")))
DUR = TM[-1]["end"] + 0.35
B = json.load(open(os.path.join(HERE, "beats.json")))
goofify_world(bright=True)
WHT = (0.97, 0.97, 0.97)
FX = ("stare", "smug", "hyped", "shocked", "determined", "scared")
LOOK = dict(skin=(0.38, 0.25, 0.17), build=1.35, hair=(0.05, 0.04, 0.03), hair_style="buzz", beard=(0.05, 0.04, 0.03), beard_style="full")


def lebron(name, kit):
    return Goof(name, 2.06, kit, dict(LOOK), faces=FX)


G = [lebron(f"lal{i}", dict(jersey=GLD, trim=PUR, number=23, team="LAKERS", shorts=GLD, socks=WHT, shoes=WHT, headband=WHT)) for i in range(5)]
P = [lebron(f"cle{i}", dict(jersey=WINE, trim=GLD, number=23, team="CAVS", shorts=WINE, socks=WHT, shoes=WHT, headband=WHT)) for i in range(5)]
R = [lebron(f"ref{i}", dict(stripes=True, sleeves=True, pants=(0.06, 0.06, 0.07), shoes=(0.06, 0.06, 0.07), headband=WHT)) for i in range(3)]
ALL = G + P + R

# a LeBron head template to stamp everywhere (crowd, goose, jumbotron): build one, pose it, read its head parts
_tpl = lebron("lbtpl", dict(jersey=GLD, trim=PUR, number=23, headband=WHT))


def head_parts(ex):
    _tpl.set_face(ex); _tpl.pose(0, -300, 0); WD.settle()
    Ni = _tpl.neck.matrix_world.inverted()
    return [(o, Ni @ o.matrix_world) for o in _tpl.neck.children_recursive if o.type == "MESH" and not o.hide_render]


HP_STARE = head_parts("stare")
HP_GRIN = head_parts("hyped")


def stamp_head(name, parts, M):
    """one merged LeBron head at world matrix M (M maps the neck frame)"""
    return FD.merge_instances(name, [(o, M @ rel) for o, rel in parts])


# ---------------------------------------------------------------- the crowd: every fan is LeBron
build_crowd()
bpy.context.view_layer.update()
_heads = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("fanhead") and o.location.z > -10]
_bodies = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("fanbody") and o.location.z > -10]
SEATS = [h.matrix_world.translation.copy() for h in _heads]
EYE = Vector((6.0, 0.5, 2.3))            # where "you" are: the camera that the crowd turns to look at


# every fan gets a jersey torso (no more peg-people bodies poking through the LeBron heads)
TORSO = []
for i, col in enumerate([GLD, PUR, WINE, WHT]):
    o = cube((0.42, 0.27, 0.46), (0, 0, -60), smat(f"fanjersey{i}", col, "slab"), None, bevel=0.04); TORSO.append(o)
random.seed(12)
SEAT_COL = [random.randrange(4) for _ in SEATS]


def crowd_mesh(name, toward=None, away=False):
    items = []
    for p, ci in zip(SEATS, SEAT_COL):
        tx, ty = (toward.x, toward.y) if toward is not None else (0.0, 4.0)
        f = math.atan2(tx - p.x, ty - p.y) + (math.pi if away else 0.0)
        R_ = Matrix.Rotation(-f, 4, "Z")
        M = Matrix.Translation((p.x, p.y, p.z - 0.17)) @ R_ @ Matrix.Scale(0.72, 4)
        items += [(o, M @ rel) for o, rel in HP_STARE]
        Sz = Matrix.Diagonal((0.42, 0.27, 0.46, 1.0))
        items.append((TORSO[ci], Matrix.Translation((p.x, p.y, p.z - 0.17 - 0.21)) @ R_ @ Sz))
    return FD.merge_instances(name, items)


CROWD = crowd_mesh("crowd")
CROWD_EYES = crowd_mesh("crowd_eyes", EYE)          # same crowd, every head turned to the lens
CROWD_AWAY = crowd_mesh("crowd_away", away=True)     # standing with their backs to the court
CROWD_AWAY.location = (0, 0, -60)
for o in _heads + _bodies:
    bpy.data.objects.remove(o)
CROWD_EYES.location = (0, 0, -60)


def crowd(t, look_at_you=False, up=0.0, away=False):
    for m in (CROWD, CROWD_EYES, CROWD_AWAY):
        m.location = (0, 0, -60)
    (CROWD_EYES if look_at_you else (CROWD_AWAY if away else CROWD)).location = (0, 0, up)


# the goose ref, with LeBron's head
REFT = goose_template("refgoose_tpl", ref=True)
REF = hero_goose(REFT, "ref_goose")
GH = stamp_head("goose_lebron", HP_STARE, Matrix.Translation((0, 0.42, 0.98)) @ Matrix.Scale(0.55, 4))
GH.parent = REF
# LeBron on the jumbotron: a giant head poking out of the screen, staring, then smiling
JB = Matrix.Translation((0.0, 2.75, 10.55)) @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Scale(2.1, 4)
JUMBO_STARE = stamp_head("jumbo_stare", HP_STARE, JB)
JUMBO_GRIN = stamp_head("jumbo_grin", HP_GRIN, JB)
JUMBO_GRIN.location = (0, 0, -60)
for o in list(_tpl.root.children_recursive) + [_tpl.root]:
    bpy.data.objects.remove(o)


def jumbo(grin=False):
    JUMBO_STARE.location = (0, 0, -60) if grin else (0, 0, 0)
    JUMBO_GRIN.location = (0, 0, 0) if grin else (0, 0, -60)


# ---------------------------------------------------------------- helpers
def park(*objs):
    for o in objs:
        if isinstance(o, Goof):
            o.root.location = (0, -300, 0); o.root.rotation_euler = (0, 0, 0)
        else:
            o.location = (0, -300, -50)


def reset(t):
    park(*ALL, REF)
    for p in ALL:
        p.root.rotation_euler = (0, 0, 0)
    crowd(t); jumbo(False)
    place_ball((0, 0, -50), False)


def stand(p, x, y, face, ex="stare", **kw):
    p.root.rotation_euler = (0, 0, 0)
    p.set_face(ex); p.pose(x, y, face, **kw)


def ring(t, skip=(), ex="stare", face_to=(0.0, 0.0), r=3.2):
    """everybody else standing around the circle, all doing the same tiny sway in perfect sync (that's the freaky part)"""
    sway = 3 * math.sin(t * 1.3)
    k = 0
    for p in ALL:
        if p in skip:
            continue
        a = math.radians(-90 + k * 32); k += 1
        x, y = r * math.cos(a), r * math.sin(a)
        stand(p, x, y, facing(x, y, *face_to), ex, lean=sway, armL=(5, 12), armR=(5, 12), elL=15, elR=15)


def lay(p, x, y, face=0.0, ex="shocked", z=0.16):
    p.set_face(ex)
    p.pose(0, 0, 0, z=0.0015, armL=(0, 150), armR=(0, 150), elL=20, elR=20, legL=-10, legR=8, knL=15, knR=10)
    p.root.rotation_euler = (math.pi / 2, 0, -math.radians(face))
    p.root.location = (x, y, z)


# ---------------------------------------------------------------- shots
def s01_hook(t):
    reset(t)
    for i, p in enumerate(G):
        stand(p, -3.6 + 1.8 * i, -1.4, 0, "stare", armL=(5, 12), armR=(5, 12), elL=15, elR=15)
    for i, p in enumerate(P):
        stand(p, -3.6 + 1.8 * i, 1.4, 180, "stare", armL=(5, 12), armR=(5, 12), elL=15, elR=15)
    for i, p in enumerate(R):
        x, y = [(-6.0, 0.0), (6.0, 0.0), (0.0, -5.0)][i]
        stand(p, x, y, facing(x, y, 0, 0), "stare", armL=(5, 12), armR=(5, 12), elL=15, elR=15)
    place_ball((0, 0, 1.4))
    if t < B["teams"]:                    # the arena: high, slow descent
        u = ease(t / B["teams"])
        look(vlerp((-7.0, -14.0, 11.0), (-4.5, -10.5, 5.0), u), (0, 2, 1.5), 22)
    elif t < B["refs"]:                   # both teams
        look((7.2, -3.8, 1.8), (0, 0, 1.4), 22)
    elif t < B["fans"]:                   # the refs
        look((5.0, -1.6, 1.85), (6.0, 0.0, 1.8), 28)
    elif t < B["whisper"]:                # all twenty thousand fans: pan the stands
        u = (t - B["fans"]) / (B["whisper"] - B["fans"])
        look((0.0, 0.0, 2.0), (9.5, lerp(-10, 12, u), 3.0), 26)
    else:                                 # LeBron. this is so freaky: creep in on one fan's face
        u = ease((t - B["whisper"]) / (B["s02"] - B["whisper"]))
        s = min((p for p in SEATS if p.x > 10.5 and abs(p.y - 2.0) < 1.0), key=lambda p: p.x)
        look(vlerp((s.x - 3.4, s.y - 0.5, s.z + 0.5), (s.x - 1.1, s.y - 0.15, s.z + 0.15), u), (s.x, s.y, s.z + 0.08), 30)


def s02_tip(t):
    reset(t)
    j, st = B["jump"], B["stand"]
    ring(t, skip=(G[0], P[0]), r=3.4)
    if t < j:                             # face to face at center court
        stand(G[0], 0, -0.5, 0, "determined", crouch=0.12, armL=(20, 20), armR=(20, 20), elL=30, elR=30)
        stand(P[0], 0, 0.5, 180, "determined", crouch=0.12, armL=(20, 20), armR=(20, 20), elL=30, elR=30)
        place_ball((0, 0, 1.8 + 1.5 * clamp((t - (j - 0.6)) / 0.6)))
    elif t < st:                          # they jump... and just HANG there. ball frozen between them.
        u = ease(clamp((t - j) / 0.4))
        stand(G[0], 0, -0.5, 0, "stare", z=0.7 * u, armR=(0, 170), elR=5, armL=(10, 20), elL=20, legL=-25 * u, knL=40 * u)
        stand(P[0], 0, 0.5, 180, "stare", z=0.7 * u, armR=(0, 170), elR=5, armL=(10, 20), elL=20, legL=-25 * u, knL=40 * u)
        place_ball((0, 0, 3.3 + 0.03 * math.sin(t * 2)))
    else:                                 # so they just stand there. staring. nobody blinks.
        stand(G[0], 0, -0.4, 0, "stare", armL=(5, 12), armR=(5, 12), elL=15, elR=15)
        stand(P[0], 0, 0.4, 180, "stare", armL=(5, 12), armR=(5, 12), elL=15, elR=15)
        place_ball((0.6, 0.3, 0.12))
    if t < j:
        look((4.5, -3.0, 1.8), (0, 0, 1.8), 24)
    elif t < B["know"]:                   # the jump: low, looking up
        look((2.4, -2.2, 0.6), (0, 0, 2.7), 22)
    elif t < st:                          # they both know: slow orbit around the frozen jump
        a = math.radians(lerp(-30, 60, (t - B["know"]) / (st - B["know"])))
        look((3.2 * math.cos(a), 3.2 * math.sin(a), 2.6), (0, 0, 2.6), 26)
    elif t < B["blink"]:                  # staring: profile two-shot
        look((2.6, 0.0, 1.85), (0, 0, 1.85), 30)
    else:                                 # nobody blinks: tight on the eyes
        look((0.75, -1.25, 1.95), (0, 0.4, 1.92), 40)


CHAIN = [G[1], P[1], G[2], P[2], G[3], P[3], G[4], P[4]]


def s03_block(t):
    reset(t)
    dv, ch, b2, dn = B["drive"], B["chase"], B["block2"], B["down"]
    rim_y = RIM.y
    for i, p in enumerate((G[0], P[0])):
        stand(p, -4.5 + 9 * i, 3.0, facing(-4.5 + 9 * i, 3.0, 0, 9), "stare")
    for i, p in enumerate(R):
        x, y = [(-6.5, 8.0), (6.5, 8.0), (0.0, 1.0)][i]
        stand(p, x, y, facing(x, y, 0, 10), "stare")
    # the driver (gold) and the chaser (wine)
    u = ease(clamp((t - dv) / (ch - 0.3 - dv)))
    dy = lerp(1.0, rim_y - 1.9, u)
    if t < ch - 0.3:
        stand(CHAIN[0], -0.4, dy, 0, "determined", lean=12, armR=(25, 15), elR=60, **run_cycle(t, 11, 32))
        h = CHAIN[0].hand_world("R"); place_ball(WD.dribble_ball(h, t, 3.0))
    else:                                 # goes up for the layup right under the rim
        z = 0.75 * math.sin(math.pi * clamp((t - (ch - 0.3)) / 1.2))
        stand(CHAIN[0], -0.45, rim_y - 1.45, 0, "determined", z=z, armR=(20, 165), elR=5, armL=(20, 30), elL=30, legL=-30, knL=50)
    # the chain: each LeBron leaps up behind the one before, higher, arm swinging down onto the ball / the guy in front
    starts = [None, ch - 0.35, b2 - 0.3, b2 + 0.55, b2 + 1.1, b2 + 1.6, b2 + 2.1, b2 + 2.6]
    for k in range(1, len(CHAIN)):
        p = CHAIN[k]
        t0 = starts[k]
        y_air = rim_y - 0.95 - 0.95 * (k - 1)        # #1 pins it on the glass; everyone else stacks up behind him
        z_air = 1.15 + 0.62 * (k - 1)
        if t < t0 - 1.2:                  # trailing the play
            stand(p, 0.3 * (-1) ** k, lerp(-2.0, y_air - 1.2, ease(clamp((t - dv) / 2.5))), 0, "determined", lean=10, **run_cycle(t + k, 10, 30))
        else:
            v = clamp((t - (t0 - 0.35)) / 0.35)
            stand(p, 0.35 if k == 1 else 0.3 * (-1) ** k, y_air, 0, "stare", z=z_air * ease(v), lean=lerp(10, 25, v), armR=(lerp(20, 150, v), 20), elR=5,
                  armL=(10, 30), elL=20, legL=-30 * v, knL=50 * v, legR=20 * v, knR=40 * v)
    if t >= ch:                           # pinned against the glass by the first LeBron's hand
        h = CHAIN[1].hand_world("R")
        place_ball((h.x, min(h.y + 0.14, 12.62), h.z + 0.1))
    if t < ch - 0.3:                      # the drive: tracking from the side
        look((5.0, dy - 2.5, 2.0), (-0.4, dy + 1.5, 1.3), 24)
    elif t < b2:                          # CHASE DOWN BLOCK
        look((4.2, rim_y - 3.5, 2.2), (0, rim_y - 1.0, 3.0), 24)
    elif t < dn:                          # then a LeBron blocks the LeBron who blocked LeBron
        look((5.5, rim_y - 5.0, 3.0), (0, rim_y - 3.2, 3.6), 22)
    else:                                 # LeBrons all the way down: along the chain, tilting up
        u = ease((t - dn) / (B["s04"] - dn))
        look((3.8, rim_y - 9.5, 1.2), (0, rim_y - lerp(7.5, 2.0, u), lerp(4.5, 6.0, u)), 20)


def s04_crowd(t):
    reset(t)
    up = 0.3 * ease(clamp((t - B["standup"]) / 0.35))
    turned = t > B["turns"] + 1.6
    crowd(t, look_at_you=turned, up=up, away=t > B["standup"] + 0.2)
    for k, p in enumerate(ALL):
        a = math.radians(k * 27.7); r = 2.2 + 0.9 * (k % 3)
        x, y = r * math.cos(a), 1.5 + r * math.sin(a)
        f = facing(x, y, EYE.x, EYE.y) if turned else facing(x, y, 12, y)
        stand(p, x, y, f, "stare", armL=(5, 12), armR=(5, 12), elL=15, elR=15)
    if t < B["twenty"]:                   # the whole crowd stands up at once... and turns its back on the court
        look((2.0, -4.0, 1.5), (10.5, 4.0, 3.2), 24)
    elif t < B["turns"]:                  # twenty thousand LeBrons: slow pan along the backs of their heads
        u = (t - B["twenty"]) / (B["turns"] - B["twenty"])
        look((3.5, lerp(-6, 6, u), 2.2), (12.0, lerp(-4, 8, u), 3.2), 26)
    elif t < B["look"]:                   # every single one of them turns around
        look((EYE.x, EYE.y, EYE.z), (12.0, 0.5, 3.4), 28)
    else:                                 # ...and looks directly at you: creep in toward the wall of faces
        u = ease((t - B["look"]) / (B["s05"] - B["look"]))
        look(vlerp((EYE.x, EYE.y, EYE.z), (EYE.x + 1.6, EYE.y + 0.1, EYE.z + 0.4), u), (12.0, 0.5, 3.4), lerp(28, 36, u))


def s05_goose(t):
    reset(t)
    crowd(t)
    gx, gy = 1.6, -1.0
    u = ease(clamp((t - B["s05"]) / 2.0))
    x, y = lerp(6.5, gx, u), lerp(-3.0, gy, u)
    waddle(REF, t, x, y, facing(x, y, 0, 0.5) if u < 1 else lerp(facing(x, y, 0, 0.5), 175, ease(clamp((t - B["s05"] - 2.0) / 0.5))),
           speed=0.5 if u < 1 else 0.2, s=1.4, honk=B["tech"] < t < B["tech"] + 1.4 and (t * 3) % 1 < 0.5)
    fl = t > B["flop"]
    if fl:                                # the flop: one LeBron flat on top of another
        lay(G[0], -0.5, 0.6, 30, "shocked", z=0.16)
        lay(P[0], -0.5, 0.75, 30, "smug", z=0.52)
    else:
        stand(G[0], -0.5, 0.6, 210, "shocked")
        stand(P[0], -0.8, 1.7, 200, "stare")
    ring(t, skip=(G[0], P[0]), ex="stare", face_to=(gx, gy), r=4.6)
    if t < B["ohno"]:                     # whistle: wide
        look((5.0, -7.0, 2.6), (2.0, -1.0, 1.0), 24)
    elif t < B["reveal"]:                 # oh no: a LeBron's face
        look((-0.1, -0.9, 1.9), (-0.5, 0.6, 1.85), 30)
    elif t < B["tech"]:                   # the goose has LeBron's face: slow push
        v = ease((t - B["reveal"]) / (B["tech"] - B["reveal"]))
        look(vlerp((gx + 0.5, gy - 3.6, 1.4), (gx + 0.3, gy - 2.3, 1.45), v), (x, y, 1.45), 30)
    elif t < B["flop"]:                   # technical foul
        look((gx + 2.8, gy - 2.8, 1.6), ((gx - 0.5) / 2, (gy + 0.6) / 2, 1.2), 24)
    else:                                 # for flopping. onto LeBron.
        look((-2.6, -1.4, 1.1), (-0.5, 0.7, 0.5), 26)


def s06_end(t):
    reset(t)
    crowd(t)
    jl, jb, sm, ta = B["jumbo_look"], B["jumbo"], B["smile"], B["turn_all"]
    jumbo(grin=t > sm)
    allturn = t > ta
    for k, p in enumerate(ALL):
        a = math.radians(-90 + k * 27.7); r = 2.6 + 1.1 * (k % 3)
        x, y = r * math.cos(a), 1.0 + r * math.sin(a)
        if p is G[0]:
            stand(p, 0, -0.5, 0, "hyped" if allturn else ("shocked" if t > jb else "stare"), head=-30 if jl < t < ta else 0)
            continue
        f = facing(x, y, 0, -6.5) if allturn else facing(x, y, 0, 0)
        stand(p, x, y, f, "hyped" if allturn else "stare", armL=(5, 12), armR=(5, 12), elL=15, elR=15)
    if t < jl:                            # final score: everybody on the court, wide
        look((6.0, -9.0, 4.0), (0, 1.0, 1.5), 24)
    elif t < jb:                          # he looks up at the jumbotron: behind him, low
        look((0.35, -2.4, 1.4), (0, 2.0, 7.5), 22)
    elif t < ta:                          # and it's just LeBron. watching him. smiling.
        u = ease((t - jb) / (ta - jb))
        look(vlerp((0.0, -1.5, 8.0), (0.0, -0.2, 9.4), u), (0, 2.75, 10.9), 30)
    else:                                 # every LeBron on the court turns to camera, grinning
        look((0.0, -6.5, 1.6), (0, 0.5, 1.4), 26)


SHOTS = [
    ("s01_hook", 0.0, B["s02"], s01_hook, False),
    ("s02_tip", B["s02"], B["s03"], s02_tip, False),
    ("s03_block", B["s03"], B["s04"], s03_block, False),
    ("s04_crowd", B["s04"], B["s05"], s04_crowd, False),
    ("s05_goose", B["s05"], B["s06"], s05_goose, False),
    ("s06_end", B["s06"], DUR, s06_end, False),
]

if __name__ == "__main__":
    run(SHOTS, DUR)
