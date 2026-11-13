"""Ep3: Could Caitlin Clark hit a logo three on the Moon?  Shots timed on timing.json (voice timeline).
python3 scene.py chunk <shot> <f0> <f1> <scale> | times t1,t2 <scale> | plan"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="moon")
from goof import *
from moon import *
TAU = 2 * math.pi

TM = json.load(open(os.path.join(HERE, "timing.json")))
DUR = TM[-1]["end"] + 0.35
G = MOON_G
CR_NEAR = (8, 112, 10, 2.5)        # where shot two lands
CR_FAR = (0, -395, 16, 3.0)        # the quarter-mile crater
CR = build_moon([CR_NEAR, CR_FAR])
LOGO = (0.0, 3.0)
FAR = (0.0, -378.6)                # standing on the far crater's rim
FARZ = terrain_z(*FAR, CR)
A1 = (5.2, 7.0); A2 = (-4.8, 9.0)

cc = Goof("clark", 1.83, dict(jersey=(0.02, 0.05, 0.2), trim=(0.98, 0.62, 0.08), number=22, team="FEVER"),
          dict(skin=(0.95, 0.75, 0.62), hair=(0.4, 0.25, 0.12), hair_style="ponytail", female=True, build=0.88),
          faces=("determined", "smug", "shocked", "hyped", "stare", "bored"))
bubble(cc)
a1 = astronaut("astro1", 1.8, faces=("neutral", "shocked", "hyped", "bored"))
a2 = astronaut("astro2", 1.75, faces=("neutral", "shocked", "hyped", "bored"), skin=(0.55, 0.36, 0.24))


def clark_dribble(t, x, y, face=0.0, freq=1.1, ex="determined", z0=0.0):
    """moon dribble: slow and floaty"""
    cc.set_face(ex)
    ph = (t * freq) % 1.0
    cc.pose(x, y, face, crouch=0.1 + 0.02 * math.sin(ph * TAU), knL=20, knR=20, legL=-6, legR=-6, armL=(15, 22), armR=(30, 18),
            elL=40, elR=35 + 25 * math.sin(ph * TAU))
    cc.root.location.z = z0
    h = cc.hand_world("R")
    zb = z0 + 0.12 + (h.z - z0 - 0.12) * abs(math.cos(ph * math.pi)) ** 0.6
    place_ball((h.x, h.y + 0.06, zb))


def clark_shot(t, t0, x, y, face=0.0, z0=0.0, ex="determined"):
    """jumper: load (t0-0.35 .. t0), release at t0. returns release point"""
    v = t - (t0 - 0.35)
    up = ease(clamp(v / 0.35))
    jump = 0.5 * math.sin(math.pi * clamp((v - 0.2) / 1.2)) if v > 0.2 else 0.0   # low gravity hang
    cc.set_face(ex)
    cc.pose(x, y, face, z=jump, crouch=0.12 * (1 - up), knL=25 * (1 - up), knR=25 * (1 - up), armL=(lerp(60, 150, up), 15), armR=(lerp(70, 168, up), 8),
            elL=lerp(60, 30, up), elR=lerp(70, 6, up), head=-10)
    cc.root.location.z = z0
    return cc.hand_world("R") + Vector((0, 0.05, 0.12))


def astros(t, ex="neutral", mode="watch", look_at=None):
    for i, (a, (x, y)) in enumerate(((a1, A1), (a2, A2))):
        a.set_face(ex)
        lx, ly = look_at or LOGO
        f = facing(x, y, lx, ly)
        if mode == "watch":       # watching, slight sway
            a.pose(x, y, f, crouch=0.01 * math.sin(t * 1.3 + i), armL=(-8, 10), armR=(-8, 10), elL=20, elR=20)
        elif mode == "clock":     # checking their wristwatch
            a.pose(x, y, f, armL=(80, 0), armR=(-5, 10), elL=105, elR=20, head=22)
        elif mode == "jump":      # floaty low-gravity celebration
            ph = ((t + i * 0.5) / 1.7) % 1.0
            a.pose(x, y, f + 25 * math.sin(t + i), z=1.3 * math.sin(math.pi * ph), armL=(160, 30), armR=(160, 30), elL=15, elR=15,
                   knL=30 * (1 - math.sin(math.pi * ph)), knR=30 * (1 - math.sin(math.pi * ph)))


def flight(p0, v, tau):
    return Vector((p0[0] + v[0] * tau, p0[1] + v[1] * tau, p0[2] + v[2] * tau - 0.5 * G * tau * tau))


# ---------------------------------------------------------------- shots
def s01_hook(t):  # 0 - 10.6
    astros(t)
    if t < 3.4:          # logo threes for fun: Clark close, dribbling at the logo
        clark_dribble(t, *LOGO, 0, ex="smug")
        look(vlerp((1.3, 5.0, 1.8), (1.1, 4.6, 1.75), ease(t / 3.4)), (LOGO[0], LOGO[1], 1.5), 38)
    elif t < 9.2:        # gravity is one-sixth: pull way up and out to reveal the court sitting on the Moon
        clark_dribble(t, *LOGO, 0, ex="determined")
        u = ease((t - 3.4) / 5.8)
        look(vlerp((1.2, 4.0, 1.9), (-26, -24, 16), u), vlerp((0, 3.2, 1.4), (0, 8, 0.5), u), lerp(36, 22, u))
    else:                # on the MOON?
        clark_dribble(t, *LOGO, 0, ex="hyped")
        u = ease((t - 9.2) / 1.4)
        look(vlerp((0.9, 4.9, 1.7), (0.75, 4.6, 1.72), u), (LOGO[0], LOGO[1], 1.62), 45)


def s02_setup(t):  # 10.6 - 21.2
    if t < 13.6:         # court on the lunar surface: low wide with Earth up top
        astros(t); clark_dribble(t, *LOGO, 0)
        u = ease((t - 10.6) / 3.0)
        look(vlerp((9, -6, 1.2), (7, -5, 1.3), u), (0, 8, 3.2), 22)
    elif t < 17.3:       # same ball, same ten-foot rim
        astros(t); clark_dribble(t, *LOGO, 0)
        u = ease((t - 13.6) / 3.7)
        look(vlerp((1.6, 9.6, 2.9), (1.2, 10.2, 3.0), u), (RIM.x, RIM.y, RIM.z), 34)
    else:                # no air, almost no gravity: an astronaut lets go of a ball and it just drifts down
        astros(t)
        a1.set_face("bored")
        a1.pose(*A1, facing(*A1, *LOGO), armR=(80, 5), elR=10, armL=(-8, 10), elL=20)
        cc.pose(*LOGO, 0, armL=(-5, 10), armR=(-5, 10)); cc.set_face("stare")
        h = a1.hand_world("R")
        v = t - 17.6
        z = h.z - (0.5 * G * 0.25 * v * v if v > 0 else 0)   # extra slow for comedy
        place_ball((h.x, h.y + 0.15, max(0.12, z)))
        look(vlerp((A1[0] - 2.2, A1[1] - 2.6, 1.6), (A1[0] - 2.0, A1[1] - 2.4, 1.5), ease((t - 17.3) / 3.8)), (A1[0], A1[1], 1.2), 32)


REL1 = 24.3
P1V = (0.0, 2.75, 6.1)


def s03_shot1(t):  # 21.2 - 33.6
    astros(t, "shocked" if t > 27.5 else "neutral")
    if t < REL1 - 0.35:
        clark_dribble(t, *LOGO, 0, ex="determined")
        look(vlerp((-2.2, -1.6, 1.6), (-1.8, -1.0, 1.6), ease((t - 21.2) / 3.0)), (0, 8, 2.6), 26)
        return
    rel = clark_shot(t, REL1, *LOGO, ex="determined" if t < 27.5 else "shocked")
    if t < REL1:
        place_ball(rel.to_tuple())
        look((-1.8, -1.0, 1.6), (0, 8, 2.6), 26)
        return
    if not hasattr(s03_shot1, "p0"):          # deterministic release point, whatever frame a chunk starts on
        s03_shot1.p0 = Vector(clark_shot(REL1, REL1, *LOGO)); clark_shot(t, REL1, *LOGO, ex="determined" if t < 27.5 else "shocked")
    tau = t - REL1
    if t < 29.4:       # on line... on line... OVER THE BACKBOARD
        p = flight(s03_shot1.p0, P1V, tau)
        place_ball(p.to_tuple())
        if t < 27.4:   # chase cam rides behind the ball
            look((p.x + 1.2, p.y - 3.2, p.z - 0.2), (RIM.x, RIM.y, lerp(p.z, RIM.z + 2, 0.4)), 30)
        else:          # wide from the side: ball sails over the glass
            look((8.0, 5.5, 5.0), (0, 12.8, 8.0), 26)
    else:              # it is not coming back: in orbit (it keeps climbing)
        cc.set_face("shocked")
        cc.pose(*LOGO, 0, armL=(110, 20), armR=(150, 10), elL=10, elR=10, head=-35)
        v = t - 29.4
        p = flight(s03_shot1.p0, P1V, 29.4 - REL1) + Vector((0, 4 * v + 2 * v * v, 3 * v + 4 * v * v))
        place_ball(p.to_tuple())
        if t < 31.4:
            look((1.2, 1.4, 1.0), (0.2, 5.0, 3.6), 30)          # low behind her, looking up into the sky
        else:
            look((-6, -12, 3), (-140, 380, 120), 30)             # out past the Earth: tiny dot leaving
            place_ball((-120 + 6 * (t - 31.4), 360, 130 + 4 * (t - 31.4)))


REL2 = 39.0


def s04_shot2(t):  # 33.6 - 46.75
    astros(t, "neutral" if t < 41 else "shocked", look_at=(8, 112) if t > 40 else None)
    if t < REL2 - 0.35:
        clark_dribble(t, *LOGO, 0, ex="stare" if t < 37.3 else "determined")
        look(vlerp((1.4, 5.3, 1.7), (1.2, 5.0, 1.7), ease((t - 33.6) / 3.0)), (LOGO[0], LOGO[1], 1.4), 36)
        return
    # chest pass shot: low and flat
    v = t - (REL2 - 0.35)
    u = ease(clamp(v / 0.35))
    cc.set_face("determined")
    cc.pose(*LOGO, 0, crouch=0.06, armL=(lerp(40, 85, u), 12), armR=(lerp(40, 85, u), 12), elL=lerp(90, 5, u), elR=lerp(90, 5, u), lean=lerp(5, 12, u))
    p0 = Vector((LOGO[0], LOGO[1] + 0.5, 1.25))
    if t < REL2:
        place_ball(p0.to_tuple()); look((-1.6, -0.6, 1.2), (0, 6, 1.6), 28); return
    tau = t - REL2
    zland = terrain_z(8, 112, CR) + 0.12
    T = 3.2
    vel = ((8 - p0.x) / T, (112 - p0.y) / T, (zland - p0.z + 0.5 * G * T * T) / T)
    if tau < T:
        p = flight(p0, vel, tau)
        place_ball(p.to_tuple())
        if t < 40.6:
            look((p.x - 1.5, p.y - 5.0, p.z + 1.2), (p.x, p.y + 6, p.z), 34)       # chase
        else:
            look((22, 96, terrain_z(22, 96, CR) + 4.5), p.to_tuple(), 34)       # crater cam tracks the ball in
    else:  # bounces, bounces again, still bouncing (slow moon bounces drifting along)
        b = tau - T
        hops = [1.8, 1.25, 0.9, 0.6, 0.4]
        x, y = 8 + 0.9 * b, 112 + 2.4 * b
        tt = b; z = 0
        for h in hops:
            d = 2 * math.sqrt(2 * h / G)
            if tt < d:
                z = (math.sqrt(2 * G * h)) * tt - 0.5 * G * tt * tt; break
            tt -= d
        place_ball((x, y, terrain_z(x, y, CR) + 0.12 + z))
        look((22, 96, terrain_z(22, 96, CR) + 4.5), (x, y, terrain_z(x, y, CR) + 0.4 + 0.4 * z), 34)


def s05_shot3(t):  # 46.75 - 56.42
    astros(t, "bored" if t < 54 else "shocked", look_at=FAR if t > 52 else None)
    if t < 51.2:     # backs up... to half court... past half court
        u = (t - 46.75) / 4.45
        y = lerp(LOGO[1], -9.0, u)
        cc.set_face("determined")
        rc = run_cycle(t, 7, 22); rc = dict(legL=-rc["legL"], legR=-rc["legR"], knL=rc["knL"] * 0.6, knR=rc["knR"] * 0.6)
        cc.pose(0, y, 0, armL=(10, 15), armR=(25, 12), elL=30, elR=70, **rc)
        h = cc.hand_world("R"); place_ball((h.x, h.y + 0.08, h.z + 0.1))
        look(vlerp((0.8, 9.5, 1.9), (0.8, 4.0, 1.9), clamp(u)), (0, y, 1.3), 26)
    elif t < 54.0:   # to the next crater over: tiny Clark on the far rim, court way off in the distance
        cc.set_face("determined")
        cc.pose(*FAR, 0, armL=(15, 22), armR=(30, 18), elL=40, elR=70); cc.root.location.z = FARZ
        h = cc.hand_world("R"); place_ball((h.x, h.y + 0.08, h.z + 0.1))
        u = ease((t - 51.2) / 2.8)
        look(vlerp((2.4, FAR[1] - 6.5, FARZ + 2.4), (1.8, FAR[1] - 5.2, FARZ + 2.2), u), (0, FAR[1] + 40, FARZ + 1.2), 30)
    else:            # a quarter mile from the rim: from the hoop, max zoom, she's a speck
        cc.set_face("determined")
        cc.pose(*FAR, 0, armL=(15, 22), armR=(30, 18), elL=40, elR=70); cc.root.location.z = FARZ
        h = cc.hand_world("R"); place_ball((h.x, h.y + 0.08, h.z + 0.1))
        u = ease((t - 54.0) / 2.4)
        look((0.3, 11.6, 3.0), (0, FAR[1], FARZ + 1.0), lerp(120, 600, u))


REL3, SWISH = 59.9, 65.45
APEX = 180.0


def final_ball(t):
    p0 = Vector((FAR[0], FAR[1] + 0.4, FARZ + 2.5))
    p1 = Vector((RIM.x, RIM.y, RIM.z + 0.12))
    return ball_arc(p0, p1, (t - REL3) / (SWISH - REL3), APEX)


def s06_final(t):  # 56.42 - 65.29
    astros(t, "neutral", mode="clock" if 63.0 < t < 64.5 else "watch", look_at=FAR)
    if t < REL3 - 0.35:   # deep breath
        cc.set_face("stare")
        br = math.sin(clamp((t - 56.5) / 2.2) * math.pi)
        cc.pose(*FAR, 0, crouch=0.04, armL=(40, 12), armR=(40, 12), elL=60, elR=60, head=-4 - 6 * br, lean=-4 * br); cc.root.location.z = FARZ
        hl, hr = cc.hand_world("L"), cc.hand_world("R"); place_ball(((hl + hr) / 2).to_tuple())
        look(vlerp((0.9, FAR[1] + 1.9, FARZ + 1.75), (0.75, FAR[1] + 1.55, FARZ + 1.72), ease((t - 56.4) / 3.0)), (0, FAR[1], FARZ + 1.6), 40)
        return
    rel = clark_shot(t, REL3, *FAR, z0=FARZ, ex="determined")
    if t < REL3:
        place_ball(rel.to_tuple()); look((1.6, FAR[1] - 2.8, FARZ + 1.0), (0, FAR[1] + 4, FARZ + 3.2), 26); return
    p = final_ball(t)
    place_ball(p.to_tuple())
    if t < 61.0:      # the release, ball climbing out of frame
        look((1.6, FAR[1] - 2.8, FARZ + 1.0), (0, FAR[1] + 6, FARZ + 4.5), 26)
    elif t < 63.0:    # ten seconds, twenty seconds: ball crossing the stars, Earth in the shot
        look((p.x + 2.2, p.y - 5.5, p.z - 1.2), (p.x, p.y, p.z), 30)
    elif t < 64.5:    # astronauts checking their watches
        look(vlerp((A1[0] - 1.9, A1[1] - 2.0, 1.75), (A1[0] - 1.6, A1[1] - 1.7, 1.7), ease((t - 63.0) / 1.5)), (A1[0], A1[1], 1.25), 32)
    else:             # thirty seconds... dropping in from the top of frame
        look((1.4, 7.2, 1.4), (RIM.x, RIM.y, RIM.z + 2.4), 30)


def s07_swish(t):  # 65.29 - 68.88
    astros(t, "hyped", mode="jump" if t > 65.7 else "watch", look_at=(RIM.x, RIM.y))
    if t < SWISH:
        place_ball(final_ball(t).to_tuple())
    else:
        v = t - SWISH
        z = max(0.12, RIM.z + 0.1 - 0.5 * G * v * v - 2.0 * v)
        place_ball((RIM.x, RIM.y + 0.1 * clamp(v), z))
    cc.set_face("hyped"); cc.pose(*FAR, 0); cc.root.location.z = FARZ
    if t < 67.0:
        look(vlerp((1.4, 7.4, 1.3), (1.2, 7.9, 1.5), ease((t - 65.29) / 1.7)), (RIM.x, RIM.y, RIM.z - 0.2), 30)
    else:             # wide: astronauts bouncing in slow motion
        look((9, -2, 2.4), (0, 8, 1.6), 24)


def s08_end(t):  # 68.88 - end: Clark's slow, floaty victory leap with Earth behind her
    astros(t, "hyped", mode="jump", look_at=FAR)
    v = t - 68.88
    ph = (v / 2.6) % 1.0
    cc.set_face("hyped" if v < 5 else "smug")
    cc.pose(*FAR, 180 + 20 * math.sin(v * 0.6), z=1.6 * math.sin(math.pi * ph), armL=(165, 25 + 10 * math.sin(v * 3)), armR=(165, 25 + 10 * math.sin(v * 3 + 1)),
            elL=15, elR=15, knL=35 * (1 - math.sin(math.pi * ph)), knR=20 * (1 - math.sin(math.pi * ph)))
    cc.root.location.z = FARZ
    place_ball((FAR[0] + 1.5, FAR[1] + 1.0, FARZ + 0.12))
    a = math.radians(lerp(-25, 10, ease(v / 9.7)))
    cx, cy = FAR[0] + 4.6 * math.sin(a), FAR[1] - 4.6 * math.cos(a)
    look((cx, cy, max(FARZ, terrain_z(cx, cy, CR)) + 1.0), (FAR[0] - 3, FAR[1] + 12, FARZ + 3.8), 24)


SHOTS = [("s01_hook", 0.0, 10.6, s01_hook, False), ("s02_setup", 10.6, 21.2, s02_setup, False),
         ("s03_shot1", 21.2, 33.6, s03_shot1, False), ("s04_shot2", 33.6, 46.75, s04_shot2, False),
         ("s05_shot3", 46.75, 56.42, s05_shot3, False), ("s06_final", 56.42, 65.29, s06_final, False),
         ("s07_swish", 65.29, 68.88, s07_swish, False), ("s08_end", 68.88, DUR, s08_end, False)]

if __name__ == "__main__":
    run(SHOTS, DUR)
