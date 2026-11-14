"""Ep7: What if Patrick Mahomes played a full game against 300 Canada geese?  Field set, Goof cast, goose flock.
Beat times live in beats.json (voice timeline).  python3 scene.py chunk|multi|times|plan ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="field")
from goof import *
from field import *
from goose import goose_template, hero_goose, waddle, flock
import street as STR            # honk rings + glow material only (no street set is built)
import world as WD
TAU = 2 * math.pi

TM = json.load(open(os.path.join(HERE, "timing.json")))
DUR = TM[-1]["end"] + 0.35
B = json.load(open(os.path.join(HERE, "beats.json")))
RED, GOLD_, WHT = (0.8, 0.05, 0.1), (0.98, 0.75, 0.1), (0.97, 0.97, 0.97)
build_field(endzone=(0.75, 0.05, 0.1), crowd_cols=[RED, GOLD_, WHT, RED, (0.2, 0.2, 0.22), RED])
LOS = own(25)
FB = dict(football=True, helmet=RED, helmet_stripe=WHT, jersey=RED, trim=GOLD_, shorts=WHT, socks=RED, shoes=WHT)


def chief(name, num, skin, build=1.15, faces=("determined", "shocked", "scared", "flop")):
    return Goof(name, 1.9 if build < 1.4 else 1.95, dict(FB, number=num), dict(skin=skin, build=build), faces=faces)


mahomes = chief("mahomes", 15, (0.72, 0.5, 0.36), 1.15, ("determined", "shocked", "scared", "smug", "sad", "flop"))
kelce = chief("kelce", 87, (0.95, 0.8, 0.68), 1.3)
OL = [chief(f"ol{i}", n, s, 1.6) for i, (n, s) in enumerate([(62, (0.4, 0.27, 0.18)), (65, (0.92, 0.75, 0.62)), (52, (0.5, 0.33, 0.22)),
                                                             (73, (0.9, 0.72, 0.6)), (75, (0.36, 0.24, 0.16))])]
make_football()

# ---------------------------------------------------------------- geese
TPL = goose_template()
REFT = goose_template("refgoose_tpl", ref=True)
random.seed(7)
spots = []
while len(spots) < 300:
    x = random.uniform(-HW * 0.92, HW * 0.92); y = random.uniform(LOS + 1.5, LOS + 34)
    if 2.0 < x < 8.0 and y < LOS + 14:                     # Kelce's route + the hero picker's spot
        continue
    if x * x + y * y < 3.2 ** 2:                           # Mahomes ends up alone at midfield
        continue
    if all((x - a) ** 2 + (y - b) ** 2 > 1.0 for a, b, _, _ in spots[-40:]):
        spots.append((x, y, 180 + random.uniform(-25, 25), random.uniform(0.9, 1.1)))
FLOCK = flock(TPL, spots)
PICK = hero_goose(TPL, "picker")
CHASE = [hero_goose(TPL, f"chaser{i}") for i in range(8)]
REF = hero_goose(REFT, "ref_goose")
RINGS = [STR.honk_rings(f"gh{i}", 2) for i in range(5)]
flag = cube((0.18, 0.18, 0.04), (0, 0, -50), smat("flag", (1.0, 0.85, 0.05), "slab"))
build_crowd_field(rows=10, density=float(os.environ.get("CROWD", "0.55")))


# ---------------------------------------------------------------- helpers
def lay(p, x, y, face=0.0, ex="flop"):
    """flat on his back (passed out), head pointing away from `face`"""
    p.set_face(ex)
    p.pose(0, 0, 0, z=0.0015, armL=(0, 120), armR=(0, 120), elL=20, elR=20, legL=-10, legR=8, knL=15, knR=10)
    p.root.rotation_euler = (math.pi / 2, 0, -math.radians(face))
    p.root.location = (x, y, 0.16)


def upright(p):
    p.root.rotation_euler = (0, 0, p.root.rotation_euler.z)


def line_up(t, faint_t=None):
    """O-line in their stance; after faint_t they keel over backwards one by one"""
    for i, o in enumerate(OL):
        x = -2.4 + 1.2 * i
        if faint_t is not None and t > faint_t + 0.15 * i:
            lay(o, x, LOS - 1.4, 0)
        else:
            upright(o); o.set_face("determined" if faint_t is None or t < faint_t - 2.5 else "scared")
            o.pose(x, LOS - 0.7, 0, crouch=0.25, lean=35, armL=(60, 10), armR=(30, 10), elL=20, elR=20, knL=45, knR=45, legL=-30, legR=-30)


def park(*objs):
    for o in objs:
        o.location = (0, -300, 0); o.scale = (1, 1, 1)


def honk_all(t, t0, dur=2.6):
    """the whole flock honks: ring pulses from across the formation"""
    srcs = [(-14, LOS + 8), (-5, LOS + 14), (4, LOS + 6), (12, LOS + 16), (0, LOS + 24)]
    for k, (rs, (x, y)) in enumerate(zip(RINGS, srcs)):
        if t0 <= t < t0 + dur:
            ph = t0 + ((t - t0 + k * 0.17) // 0.55) * 0.55 - k * 0.17
            STR.honk(rs, t, ph, (x, y, 1.3), (0, -1, 0.15), dur=0.55)
        else:
            STR.honk(rs, -99, 0, (0, 0, 0))


def mahomes_throw(t, x, y, rel, aim):
    """cock (rel-0.5), whip, release at rel, follow through. returns hand position"""
    c = ease(clamp((t - (rel - 0.5)) / 0.32)); w = ease(clamp((t - (rel - 0.16)) / 0.16)); f = ease(clamp((t - rel) / 0.3))
    armR = (lerp(lerp(lerp(40, 90, c), 140, w), 50, f), lerp(lerp(15, 0, c), -30, f))
    elR = lerp(lerp(lerp(60, 100, c), 15, w), 15, f); twR = lerp(lerp(lerp(0, -120, c), -10, w), 0, f)
    armL = (lerp(lerp(40, 95, c), 35, f), lerp(20, 30, f)); elL = lerp(lerp(60, 15, c), 50, f)
    face = lerp(lerp(lerp(0, aim + 45, c), aim, w), aim - 15, f)
    mahomes.set_face("determined")
    mahomes.pose(x, y, face, crouch=0.05, armL=armL, armR=armR, elL=elL, elR=elR, twR=twR, lean=lerp(lerp(0, -8, c), 18, f),
                 legL=-25 * c, knL=12 * c, legR=16 * c)
    return mahomes.hand_world("R")


def ball_at_neck(g):
    """football stuck in a goose's neck (it caught it with its neck)"""
    m = g.matrix_world
    return (m @ Vector((0, 0.36, 0.92))).to_tuple()


# ---------------------------------------------------------------- shots
def reset(t):
    upright(mahomes); upright(kelce)
    for o in OL:
        upright(o)
    park(PICK, REF, *CHASE); FLOCK.location = (0, 0, 0); FLOCK.rotation_euler = (0, 0, 0)
    flag.location = (0, 0, -50); honk_all(t, -99)


def s01_hook(t):
    reset(t); line_up(t)
    mahomes.set_face("determined"); mahomes.pose(0, LOS - 1.4, 0, crouch=0.1, armL=(40, 10), armR=(40, 10), elL=50, elR=50)
    kelce.pose(3.8, LOS - 0.9, 0, crouch=0.2, lean=25, knL=35, knR=35, legL=-20, legR=-20, armL=(50, 10), armR=(20, 10), elL=20, elR=20)
    place_ball((0, LOS - 0.45, 0.15)); spiral(0, (0, 1, 0))
    waddle(PICK, t, 1.5, LOS + 3.0, 180, speed=0.3, s=1.05)
    if t < B["close"]:             # 300 geese across the whole field, slow crane
        u = ease(t / B["close"])
        look(vlerp((-10, LOS - 14, 14), (-6, LOS - 10, 9), u), (0, LOS + 14, 0), 24)
    elif t < B["rows"]:            # one goose. not a person. a goose.
        look((1.5 + 0.2, LOS + 0.9, 1.0), (1.5, LOS + 3.0, 1.0), 34)
    elif t < B["chiefs"]:          # dolly along the rows of hateful little faces
        u = (t - B["rows"]) / (B["chiefs"] - B["rows"])
        look((lerp(-12, 10, u), LOS + 3.5, 1.1), (lerp(-12, 10, u) + 2, LOS + 12, 0.8), 26)
    else:                          # Chiefs ball
        look((-3.5, LOS - 7.5, 2.2), (0, LOS, 1.2), 26)


def s02_snap(t):
    reset(t)
    snap = B["snap"]; hk = B["honk"]; ko = B["faint"]
    line_up(t, ko)
    kelce.set_face("scared" if t > hk else "determined")
    kelce.pose(3.8, LOS - 0.9, 0 if t < hk else 200, crouch=0.2 if t < hk else 0.0, lean=25 if t < hk else -5,
               armL=(50, 10) if t < hk else (0, 160), armR=(20, 10) if t < hk else (0, 160), elL=20, elR=20)
    d = ease(clamp((t - snap - 0.2) / 1.2))
    my = LOS - 1.4 - 3.5 * d
    ex = "determined" if t < snap + 2 else ("scared" if t < hk else "shocked")
    mahomes.set_face(ex)
    mahomes.pose(0, my, 0, crouch=0.05, armL=(40, 15), armR=(40, 15), elL=60, elR=60, **(run_cycle(t, 9, 25) if 0 < d < 1 else {}))
    if t < snap:
        place_ball((0, LOS - 0.45, 0.15)); spiral(0, (0, 1, 0))
    else:
        h = mahomes.hand_world("R"); place_ball((h.x, h.y + 0.1, h.z + 0.05)); spiral(0, (0.3, 1, 0.5))
    honk_all(t, hk)
    FLOCK.scale = (1, 1, 1.12 if hk <= t < hk + 2.6 and (t * 6) % 1 < 0.5 else 1.0)   # the whole flock stretches up to honk
    if t < snap + 1.6:            # behind Mahomes: the drop back
        look((1.5, LOS - 10, 2.3), (0, LOS + 3, 1.2), 26)
    elif t < hk:                  # ...and 300 geese just stare. slow push.
        u = ease((t - snap - 1.6) / (hk - snap - 1.6))
        look(vlerp((0.5, LOS - 2.0, 1.4), (0.5, LOS + 0.5, 1.1), u), (0, LOS + 14, 0.9), 24)
    elif t < ko:                  # HONK: front-on at the flock
        look((6.8, LOS - 1.6, 1.7), (0, LOS + 10, 1.3), 24)
    else:                         # the O-line drops
        look((7.0, LOS - 3.5, 1.8), (0, LOS - 1.2, 0.6), 26)


def s03_pick(t):
    reset(t)
    for i, o in enumerate(OL):
        lay(o, -2.4 + 1.2 * i, LOS - 1.4, 0)
    rel = B["throw"]; catch = B["catch"]; MX, MY = 0.0, LOS - 4.9
    target = Vector((5.5, LOS + 12.5, 1.6)); grab = Vector((4.6, LOS + 10.0, 1.15))
    aim = facing(MX, MY, target.x, target.y)
    # Kelce runs his route
    ku = clamp((t - (B["s03"])) / (catch - B["s03"]))
    kx, ky = lerp(3.8, 5.6, ku), lerp(LOS + 3, LOS + 12.5, ku)
    kelce.set_face("determined" if t < catch else "shocked")
    kelce.pose(kx, ky, 160 if t > catch else 0, lean=15, armL=(60 * math.sin(t * 12), 25), armR=(60 * math.sin(t * 12 + 3), 25), elL=70, elR=70,
               **(run_cycle(t, 11, 35) if t < catch else {}))
    if t < rel + 0.5:
        h = mahomes_throw(t, MX, MY, rel, aim)
        if t < rel:
            place_ball((h.x, h.y + 0.08, h.z + 0.05)); spiral(0, (0.3, 1, 0.6))
    else:
        mahomes.set_face("shocked" if t > catch else "determined")
        mahomes.pose(MX, MY, aim, armL=(0, 150), armR=(0, 150) if t > catch + 0.3 else (50, -25), elL=20, elR=20)
    # the goose: rises up, catches it in its NECK, then waddles it the other way
    gy0 = LOS + 9.6
    if t < catch:
        jump = 0.7 * math.sin(math.pi * clamp((t - (catch - 0.35)) / 0.6)) if t > catch - 0.35 else 0
        waddle(PICK, t, 4.6, gy0, 200, speed=0.2, s=1.1, z=jump, honk=t > catch - 0.35)
        if t >= rel:
            p0 = Vector((MX + 0.35, MY + 0.3, 2.25))
            p = WD.ball_arc(p0, grab, (t - rel) / (catch - rel), 3.4); place_ball(p.to_tuple()); spiral(t * 4, grab - p0)
    else:
        v = t - catch
        run = max(0.0, v - 0.6)
        y = max(own(0) - 4.0, gy0 - 8.5 * run)               # stops in the end zone to celebrate
        waddle(PICK, t, lerp(4.6, 3.0, clamp(run / 3)), y, 180, speed=2.0, s=1.1)
        place_ball(ball_at_neck(PICK)); spiral(0, (1, 0, 0.2))
    if t < rel + 0.2:
        look((MX - 2.6, MY + 2.8, 1.7), (MX + 0.5, MY, 1.5), 28)                    # front of Mahomes: the throw
    elif t < catch + 0.7:
        look((8.6, LOS + 6.4, 1.8), (4.6, gy0, 1.3), 30)                            # the pick
    else:                                                                       # chase-cam on the goose waddling it back
        g = PICK.location
        look((g.x + 2.4, max(g.y - 3.6, own(0) - 7.5), 1.4), (g.x, g.y, 0.8), 28)


def scramble_path(t):
    """Mahomes' scramble: a loop through the backfield"""
    u = clamp((t - B["s04"]) / (B["bite"] - B["s04"]))
    a = u * 1.6 * math.pi
    return Vector((6 * math.sin(a), LOS - 7 + 3.0 * math.sin(a * 0.5) - 2 * u, 0)), a


def s04_bite(t):
    reset(t)
    for i, o in enumerate(OL):
        lay(o, -2.4 + 1.2 * i, LOS - 1.4, 0)
    kelce.set_face("shocked"); kelce.pose(7.5, LOS + 2.0, 220)
    bite = B["bite"]; wiz = B["wizard"]
    P, a = scramble_path(min(t, bite))
    P2, _ = scramble_path(min(t, bite) + 0.05)
    face = facing(P.x, P.y, P2.x, P2.y) if (P2 - P).length > 1e-4 else 0
    if t < bite:
        wizard = wiz <= t < bite - 0.3
        mahomes.set_face("scared" if not wizard else "smug")
        mahomes.pose(P.x, P.y, face, lean=12, armR=(20, 95) if wizard else (60 * math.sin(t * 13), 25), elR=15 if wizard else 70,
                     armL=(60 * math.sin(t * 13 + 3), 25), elL=70, head=0, **run_cycle(t, 12, 38))
        h = mahomes.hand_world("R"); place_ball((h.x, h.y, h.z + 0.05)); spiral(0, (1, 0.2, 0))
    else:                      # CHOMP: straight up in the air, both hands on his ass
        v = t - bite
        z = 0.9 * math.sin(math.pi * clamp(v / 0.7))
        mahomes.set_face("shocked")
        mahomes.pose(P.x, P.y, face, z=z, armL=(-55, 25), armR=(-55, 25), elL=40, elR=40, legL=-25, legR=10, knL=40, knR=30, head=-15)
        place_ball((P.x + 1.2 + 2 * v, P.y + 0.5, max(0.15, 1.3 - 2.5 * v)))
    # 8 geese chasing in a line behind him; the first one goes for the ass
    for i, g in enumerate(CHASE):
        lag = 0.45 + 0.35 * i
        Q, _ = scramble_path(min(t, bite) - lag)
        Q2, _ = scramble_path(min(t, bite) - lag + 0.05)
        f = facing(Q.x, Q.y, Q2.x, Q2.y) if (Q2 - Q).length > 1e-4 else 0
        if i == 0 and t > bite - 0.25:
            back = P - Vector((math.sin(math.radians(face)), math.cos(math.radians(face)), 0)) * 1.0   # beak at his butt, not inside him
            waddle(g, t, back.x, back.y, face, speed=2.5, s=1.1, honk=True)
        else:
            waddle(g, t, Q.x + 0.6 * math.sin(i), Q.y, f, speed=2.2, s=1.0, honk=(i % 3 == 0))
    if t < wiz:                    # wide: the scramble with the geese in tow
        look((P.x + 1.5, P.y - 8.5, 4.0), (P.x, P.y + 1, 0.8), 26)
    elif t < bite - 0.2:           # tight on the wizard shit
        look((P.x + 3.2, P.y + 3.0, 1.6), (P.x, P.y, 1.4), 30)
    else:                          # side-on for the bite
        look((P.x + 4.5, P.y - 1.0, 1.4), (P.x, P.y, 1.2), 28)


def s05_flag(t):
    reset(t); kelce.set_face("shocked"); kelce.pose(HW + 3.0, 2.0, -90)      # off on the sideline
    for i, o in enumerate(OL):
        lay(o, -2.4 + 1.2 * i, LOS - 1.4, 0)
    P, _ = scramble_path(B["bite"])
    mahomes.set_face("sad" if t > B["ref_reveal"] + 2 else "shocked")
    mahomes.pose(P.x, P.y, 160, armL=(-40, 25), armR=(-40, 25), elL=40, elR=40, head=10)
    place_ball((P.x + 3.0, P.y + 1.5, 0.15), True)
    R = (P.x - 3.0, P.y + 2.2)
    fl = B["flag"]
    if t < fl + 0.9:              # the flag sails in
        u = clamp((t - fl) / 0.9)
        flag.location = WD.ball_arc(Vector((R[0], R[1], 1.4)), Vector((P.x - 0.8, P.y + 0.8, 0.03)), u, 1.4).to_tuple()
        flag.rotation_euler = (u * 12, u * 8, 0)
    else:
        flag.location = (P.x - 0.8, P.y + 0.8, 0.03); flag.rotation_euler = (0, 0, 0.6)
    waddle(REF, t, R[0], R[1], facing(R[0], R[1], P.x, P.y), speed=0.3, s=1.45, honk=t > B["ref_reveal"] + 3.0 and (t * 3) % 1 < 0.5)
    for i, g in enumerate(CHASE[:4]):
        waddle(g, t, P.x + 1.5 + i * 0.9, P.y - 1.5 - 0.5 * i, 300, speed=0.4)
    if t < B["ref_reveal"]:       # flag on the play: on the flag
        look((P.x + 2.2, P.y - 3.6, 1.4), (P.x - 0.6, P.y + 0.8, 0.5), 28)
    elif t < B["ref_reveal"] + 2.0:   # reveal: the ref is a goose. slow push.
        u = ease((t - B["ref_reveal"]) / 2.0)
        look(vlerp((R[0] + 1.2, R[1] - 3.8, 1.3), (R[0] + 0.8, R[1] - 2.6, 1.35), u), (R[0], R[1], 1.3), 30)
    else:                         # ref + Mahomes two-shot for the call
        look(((R[0] + P.x) / 2 + 0.5, (R[1] + P.y) / 2 - 5.2, 1.5), ((R[0] + P.x) / 2, (R[1] + P.y) / 2, 1.1), 20)


def s06_end(t):
    reset(t); kelce.set_face("shocked"); kelce.pose(HW + 3.0, 2.0, -90)
    for i, o in enumerate(OL):
        lay(o, -2.4 + 1.2 * i, LOS - 1.4, 0)
    fly = B["fly"]
    if t > fly:                   # the whole flock lifts off and heads south
        u = clamp((t - fly) / 4.0)
        FLOCK.location = (0, 30 * u * u, 22 * ease(u)); FLOCK.rotation_euler = (math.radians(-8 * u), 0, 0)
    # Mahomes hopping around midfield with one goose still clamped on
    MX, MY = 0.0, 0.0
    hop = abs(math.sin(t * 5))
    mahomes.set_face("shocked" if t > B["still_bit"] else "sad")
    if t > B["still_bit"]:      # running laps around midfield, a goose one step behind with its beak on his ass
        v = t - B["still_bit"]; R_ = 1.8
        def on_circle(a):
            p = Vector((R_ * math.sin(a), R_ * math.cos(a), 0)); tg = Vector((math.cos(a), -math.sin(a), 0))
            return p, facing(p.x, p.y, p.x + tg.x, p.y + tg.y)
        am = v * 2.6
        P, fm = on_circle(am)
        mahomes.pose(P.x, P.y, fm, z=0.35 * hop, lean=15, armL=(-55, 25), armR=(-55, 25), elL=40, elR=40, **run_cycle(t, 12, 35))
        G, fg = on_circle(am - 1.0 / R_)
        waddle(CHASE[0], t, G.x, G.y, fg, speed=2.4, s=1.1, honk=True)
    else:
        mahomes.pose(MX, MY, 180, armL=(-8, 12), armR=(-8, 12), elL=25, elR=25, head=10)
    place_ball((0, 0, -50), False)
    if t < fly:                   # final: Mahomes alone at midfield
        look((1.2, MY - 4.0, 2.6), (MX, MY, 1.2), 28)
    elif t < B["still_bit"]:      # 300 geese lift off together, flying south
        look((-6, LOS + 2, 2.0), (0, LOS + 20, 8.0), 22)
    else:                         # ...still getting bit
        look((3.2, -5.2, 2.2), (0, 0, 0.9), 26)


SHOTS = [
    ("s01_hook", 0.0, B["s02"], s01_hook, False),
    ("s02_snap", B["s02"], B["s03"], s02_snap, False),
    ("s03_pick", B["s03"], B["s04"], s03_pick, False),
    ("s04_bite", B["s04"], B["s05"], s04_bite, False),
    ("s05_flag", B["s05"], B["s06"], s05_flag, False),
    ("s06_end", B["s06"], DUR, s06_end, False),
]

if __name__ == "__main__":
    run(SHOTS, DUR)
