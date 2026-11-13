"""Ep4: Could the whole Cowboys roster beat ONE guy with a leaf blower?  Shots timed on timing.json.
python3 scene.py chunk <shot> <f0> <f1> <scale> | times t1,t2 <scale> | plan"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="field")
from goof import *
from field import *
TAU = 2 * math.pi

TM = json.load(open(os.path.join(HERE, "timing.json")))
DUR = TM[-1]["end"] + 0.35
NAVY, SILVER, WHITE_ = (0.0, 0.13, 0.32), (0.62, 0.66, 0.72), (0.97, 0.97, 0.97)
build_field(crowd_cols=[NAVY, SILVER, WHITE_, NAVY, (0.15, 0.2, 0.3), (0.85, 0.3, 0.2)])
FB = dict(football=True, helmet=SILVER, helmet_stripe=NAVY, jersey=WHITE_, trim=NAVY, shorts=SILVER, socks=NAVY, shoes=WHITE_)
SKINS = [(0.5, 0.33, 0.22), (0.93, 0.74, 0.62), (0.36, 0.23, 0.15), (0.8, 0.58, 0.44), (0.62, 0.42, 0.3)]
LOS = own(20)


def player(name, num, skin, build=1.0, faces=("determined", "shocked", "scared", "hyped", "sad"), **look):
    lk = dict(skin=skin, build=build); lk.update(look)
    return Goof(name, 1.9 if build < 1.4 else 1.95, dict(FB, number=num), lk, faces=faces)


dak = player("dak", 4, SKINS[0], 1.1, hair=(0.02, 0.02, 0.02), beard=(0.02, 0.02, 0.02), beard_style="full")
pick = player("pickens", 3, SKINS[2], 0.92, legs=1.1)
rb = player("rb", 20, SKINS[4], 1.15)
te = player("te", 87, SKINS[1], 1.3)
wr2 = player("wr2", 88, SKINS[2], 0.95)
OL = [player(f"ol{i}", n, SKINS[(i + 1) % 5], 1.6, legs=0.9, faces=("stern", "shocked", "scared")) for i, n in enumerate((68, 70, 71, 73, 77))]
kick = player("kicker", 17, SKINS[1], 0.95)
OFF = [dak, pick, rb, te, wr2] + OL
gary = Goof("gary", 1.75, dict(jersey=(0.95, 0.5, 0.45), shorts=(0.62, 0.55, 0.4), sleeves=True, socks=(0.98, 0.98, 0.98), shoes=(0.6, 0.62, 0.66), trim=(0.95, 0.5, 0.45)),
            dict(skin=(0.96, 0.76, 0.64), hair=(0.45, 0.42, 0.4), visor=WHITE_, shades=True, beard=(0.45, 0.42, 0.4), beard_style="goatee", build=1.4),
            faces=("smug", "determined", "hyped", "bored", "stern"))
LB = leaf_blower(gary)
haw = Goof("hawaii", 1.75, dict(jersey=(0.1, 0.75, 0.7), shorts=(0.3, 0.3, 0.35), sleeves=True, trim=(0.98, 0.85, 0.2)),
           dict(skin=(0.95, 0.74, 0.6), hair=(0.25, 0.15, 0.08), build=1.35, beard=(0.25, 0.15, 0.08), beard_style="stubble"), faces=("shocked", "hyped"))
BAGFANS = []
for i in range(4):
    f = Goof(f"bagfan{i}", 1.75, dict(jersey=[NAVY, SILVER, WHITE_, NAVY][i], shorts=(0.25, 0.25, 0.3), sleeves=True, trim=NAVY),
             dict(skin=SKINS[i], build=1.1 + 0.1 * i), faces=("sad",))
    paper_bag(f); BAGFANS.append(f)
make_football(); build_streaks(70)

# stand geometry: row r of the +x sideline stands sits at x = HW + 6 + 0.9 r, seat height 0.5 + 0.5 r
def seat(r):
    return HW + 6 + 0.9 * r, 0.5 + 0.5 * r


HAW_P = (seat(3)[0], LOS + 36.0)
OFFSTAGE = (300, 300)
G_DEF = (0.0, LOS + 11.0)     # Gary's spot on defense


def park(people):
    for p in people:
        p.pose(*OFFSTAGE)


def stance(t, i_off=0):
    """offense lined up at the line of scrimmage (shotgun)"""
    for i, o in enumerate(OL):
        o.set_face("stern")
        o.pose(-2.4 + 1.2 * i, LOS - 0.7, 0, crouch=0.25, lean=35, armL=(60, 10), armR=(30, 10), elL=20, elR=20, knL=45, knR=45, legL=-30, legR=-30)
    dak.set_face("determined"); dak.pose(0.0, LOS - 4.5, 0, crouch=0.06, armL=(30, 15), armR=(30, 15), elL=60, elR=60)
    rb.set_face("determined"); rb.pose(1.3, LOS - 4.6, 0, crouch=0.12, lean=10, armL=(20, 20), armR=(20, 20), elL=60, elR=60, knL=20, knR=20)
    te.set_face("determined"); te.pose(3.8, LOS - 0.9, 0, crouch=0.2, lean=25, knL=35, knR=35, legL=-20, legR=-20, armL=(50, 10), armR=(20, 10), elL=20, elR=20)
    pick.set_face("determined"); pick.pose(-13.0, LOS - 0.8, 0, crouch=0.08, lean=8)
    wr2.set_face("determined"); wr2.pose(13.0, LOS - 0.8, 0, crouch=0.08, lean=8)


def run_to(p, t, t0, t1, a, b, speed=13, amp=40, lean=18, face=None, ex="determined"):
    u = clamp((t - t0) / (t1 - t0))
    x, y = lerp(a[0], b[0], u), lerp(a[1], b[1], u)
    f = face if face is not None else facing(a[0], a[1], b[0], b[1])
    p.set_face(ex)
    if 0 < u < 1:
        p.pose(x, y, f, lean=lean, armL=(60 * math.sin(t * speed), 30), armR=(-60 * math.sin(t * speed), 30), elL=70, elR=70, **run_cycle(t, speed, amp))
    else:
        p.pose(x, y, f)
    return x, y


def gary_blow(t, x, y, face, ex="determined", aim_up=0.0, mode="blow", on=True, wind_len=26.0):
    """Gary braced, tube aimed forward (aim_up tilts it up), with wind streaks"""
    gary.set_face(ex)
    shake = 2.0 * math.sin(t * 60)
    if aim_up <= 20:
        gary.pose(x, y, face, crouch=0.06, lean=-6, armR=(75 + aim_up + shake, 4), elR=5, armL=(60 + aim_up, -28), elL=45, legL=-12, legR=12, knL=10, knR=10)
    else:   # aiming up: tube braced at the hip and angled up with the elbow, so it rises beside him, never across his face
        a = aim_up
        gary.pose(x, y, face, crouch=0.08, lean=-6 - 0.15 * a, armR=(30 + 0.2 * a + shake, 28), elR=45 + 0.95 * a,
                  armL=(45 + 0.4 * a, -18), elL=55, legL=-22, legR=14, knL=18, knR=10, head=-0.2 * a)
    nz, d = nozzle(LB)
    wind(t, nz, d, on=on, length=wind_len, spread=0.08, speed=2.4, suck=(mode == "suck"))
    return nz, d


def gary_idle(t, x, y, face, ex="smug"):
    gary.set_face(ex)
    gary.pose(x, y, face, crouch=0.01 * math.sin(t * 2), armR=(35, 8), elR=40, armL=(-5, 10), elL=20)
    wind(t, (0, 0, -50), (0, 1, 0), on=False)


def crowd_fans(t, ex="sad", bags=False):
    for i, f in enumerate(BAGFANS):
        x, z = seat(0)
        f.set_face(ex)
        f.pose(x + 0.0, LOS + 30 + 1.0 * i, -90, z=0.0, armL=(-10, 10), armR=(-10, 10), elL=30, elR=30)
        f.root.location.z = z


def hawaii(t, mode="watch"):
    x, z = seat(3)
    haw.set_face("shocked" if mode != "cheer" else "hyped")
    if mode == "catch":
        haw.pose(x, HAW_P[1], -90, armL=(150, 10), armR=(150, 10), elL=20, elR=20, head=-15)
    elif mode == "cheer":
        ph = (t * 2.2) % 1
        haw.pose(x, HAW_P[1], -90 + 30 * math.sin(t * 3), z=0.35 * math.sin(math.pi * ph), armL=(165, 30), armR=(120, 10), elL=10, elR=40)
    else:
        haw.pose(x, HAW_P[1], -90)
    haw.root.location.z += z


def everyone_default(t):
    stance(t); park([kick]); crowd_fans(t); hawaii(t)


# ---------------------------------------------------------------- shots
def s01_hook(t):  # 0 - 12.2
    everyone_default(t)
    if t < 3.45:      # 53 grown-ass pros: low hero shot across the line
        gary_idle(t, *OFFSTAGE, 0)
        place_ball((0, LOS, 0.15)); spiral(t, (0, 1, 0))
        u = ease(t / 3.45)
        look(vlerp((-6.0, LOS + 3.5, 0.9), (6.0, LOS + 3.5, 1.0), u), (0, LOS - 1.5, 1.0), 20)
    elif t < 5.0:     # one suburban dad
        gary_idle(t, *G_DEF, 180)
        look(vlerp((0.7, G_DEF[1] - 2.3, 1.65), (0.55, G_DEF[1] - 2.0, 1.6), ease((t - 3.45) / 1.55)), (G_DEF[0], G_DEF[1], 1.45), 34)
    elif t < 6.3:     # with a leaf blower: revs it
        gary_blow(t, *G_DEF, 180, ex="smug", wind_len=8)
        look((1.8, G_DEF[1] - 2.6, 1.0), (G_DEF[0] - 0.3, G_DEF[1] - 0.6, 1.0), 30)
    elif t < 9.2:     # not allowed to touch anybody: hands up, innocent
        gary.set_face("bored"); wind(t, (0, 0, -50), (0, 1, 0), on=False)
        gary.pose(*G_DEF, 180, armL=(160, 30), armR=(160, 30), elL=20, elR=20)
        look((0.6, G_DEF[1] - 3.2, 1.5), (G_DEF[0], G_DEF[1], 1.35), 30)
    else:             # can the Dallas fucking Cowboys still score: high wide, 11 vs 1
        gary_idle(t, *G_DEF, 180, ex="smug")
        place_ball((0, LOS, 0.15))
        u = ease((t - 9.2) / 3.0)
        look(vlerp((-9, LOS - 14, 9), (-7, LOS - 11, 7), u), (0, LOS + 4, 0.5), 24)


def s02_setup(t):  # 12.2 - 22.65
    everyone_default(t)
    place_ball((0, LOS, 0.15))
    if t < 13.2:      # meet Gary: slow walk toward camera
        u = (t - 12.2) / 1.0
        gary.set_face("smug"); wind(t, (0, 0, -50), (0, 1, 0), on=False)
        gary.pose(G_DEF[0], G_DEF[1] + 1.2 - 0.8 * u, 180, armR=(35, 8), elR=40, armL=(-5, 10), elL=20, **run_cycle(t, 5, 18))
        look((0.4, G_DEF[1] - 2.5, 0.8), (G_DEF[0], G_DEF[1] + 0.8, 1.5), 26)
    elif t < 17.4:    # visor, zero fucks: tight portrait, slow push
        gary_idle(t, *G_DEF, 180, ex="bored")
        u = ease((t - 13.2) / 4.2)
        look(vlerp((0.0, G_DEF[1] - 2.2, 1.55), (0.0, G_DEF[1] - 1.6, 1.55), u), (G_DEF[0], G_DEF[1], 1.5), 40)
    elif t < 21.1:    # 200 mph of HOA rage: test blast tearing up the turf
        nz, d = gary_blow(t, *G_DEF, 180, ex="stern", aim_up=-25, wind_len=18)
        look((3.6, G_DEF[1] - 5.0, 1.5), (G_DEF[0] - 0.4, G_DEF[1] - 1.8, 0.9), 26)
    else:             # Cowboys ball at the twenty: overhead
        gary_idle(t, *G_DEF, 180)
        look((0.2, LOS - 6.0, 17), (0, LOS + 4, 0), 24)


SNAP1, THROW1, BLOW1 = 24.0, 27.3, 28.4


def dak_throw(t, back, **legs):
    """drop back with the ball at the chest, cock it behind the ear, whip it over the top, follow through"""
    DX, DY = 0.0, LOS - 4.5 - 3.0 * back
    aim = facing(0.0, LOS - 7.5, -9.0, LOS + 38)
    c = ease(clamp((t - (THROW1 - 0.55)) / 0.35))      # wind-up
    w = ease(clamp((t - (THROW1 - 0.18)) / 0.18))      # whip to release
    f = ease(clamp((t - THROW1) / 0.3))                # follow-through
    armR = (lerp(40, 90, c), lerp(15, 0, c)); elR = lerp(60, 100, c); twR = lerp(0, -120, c)      # cocked: elbow out, ball by the ear
    armR = (lerp(armR[0], 140, w), armR[1]); elR = lerp(elR, 15, w); twR = lerp(twR, -10, w)     # release: up and over the top
    armR = (lerp(armR[0], 50, f), lerp(armR[1], -30, f)); elR = lerp(elR, 15, f); twR = lerp(twR, 0, f)
    armL = (lerp(40, 95, c), lerp(20, 15, c)); elL = lerp(60, 15, c)                              # front arm points at Pickens
    armL = (lerp(armL[0], 35, f), lerp(armL[1], 35, f)); elL = lerp(elL, 50, f)
    face = lerp(0, aim + 45, c); face = lerp(face, aim, w); face = lerp(face, aim - 15, f)
    lean = lerp(0, -8, c); lean = lerp(lean, 10, w); lean = lerp(lean, 22, f)
    step = {} if c == 0 else dict(legL=lerp(0, -28, c), knL=lerp(0, 12, c), legR=lerp(0, 16, c))
    if f > 0:
        step = dict(legL=-28, knL=12, legR=lerp(16, -10, f), knR=lerp(0, 35, f))
    dak.pose(DX, DY, face, crouch=0.05, armL=armL, armR=armR, elL=elL, elR=elR, twR=twR, lean=lean, **(step or legs))


_REL = {}
def release_point():
    """where the ball leaves Dak's hand (posed once at the release instant)"""
    if "p" not in _REL:
        dak_throw(THROW1, 1.0); _REL["p"] = dak.hand_world("R") + Vector((0, 0.08, 0.05))
    return _REL["p"]


def s03_play1(t):  # 22.65 - 35.8
    crowd_fans(t); park([kick])
    if t < SNAP1:
        everyone_default(t); gary_idle(t, *G_DEF, 180, ex="determined"); place_ball((0, LOS, 0.15)); spiral(t)
        look((-1.5, LOS - 9, 2.4), (0, LOS + 2, 1.0), 26); return
    hawaii(t, "catch" if t > 30.3 else ("cheer" if t > 31.2 else "watch"))
    if t > 31.2:
        hawaii(t, "cheer")
    # line holds, Dak drops back, Pickens runs a go route
    for i, o in enumerate(OL):
        o.set_face("stern"); o.pose(-2.4 + 1.2 * i, LOS - 0.9, 0, crouch=0.15, lean=15, armL=(70, 15), armR=(70, 15), elL=60, elR=60, knL=25, knR=25)
    run_to(te, t, SNAP1, SNAP1 + 3, (3.8, LOS - 0.9), (6.0, LOS + 8))
    run_to(wr2, t, SNAP1, SNAP1 + 4, (13.0, LOS - 0.8), (12.0, LOS + 18))
    run_to(rb, t, SNAP1, SNAP1 + 2, (1.3, LOS - 4.6), (2.5, LOS - 3.5), speed=9, amp=25)
    px, py = run_to(pick, t, SNAP1, SNAP1 + 6.5, (-13.0, LOS - 0.8), (-9.0, LOS + 38), speed=14, amp=45)
    DX, DY = 0.0, LOS - 7.5
    aim = facing(DX, DY, -9.0, LOS + 38)
    target = Vector((-9.0, LOS + 38, 1.6)); p0 = release_point()   # before posing: it poses Dak once to measure
    dak.set_face("determined" if t < BLOW1 else "shocked")
    d = clamp((t - SNAP1 - 0.4) / 1.4)
    if t < THROW1 + 0.6:
        dak_throw(t, ease(d), **(run_cycle(t, 10, 25) if 0 < d < 1 else {}))
    else:
        dak.pose(DX, DY, aim, armL=(40, 20), armR=(50, -25), elL=60, elR=10, lean=8)
    if t < SNAP1 + 0.35:   # snap to the shotgun
        u = (t - SNAP1) / 0.35
        place_ball(ball_arc(Vector((0, LOS, 0.15)), Vector((0, LOS - 4.3, 1.1)), u, 0.3).to_tuple()); spiral(t, (0, -1, 0))
    elif t < THROW1:         # in his hand through the wind-up
        place_ball((dak.hand_world("R") + Vector((0, 0.04, 0.05))).to_tuple()); spiral(0, (0.3, 1, 0.6))
    elif t < BLOW1:
        u = (t - THROW1) / 3.0
        p = ball_arc(p0, target, u, 9.0); spiral(t, (target - p0)); place_ball(p.to_tuple())
    if t < THROW1 + 0.45:    # stay on Dak through the throw so you see it leave his hand
        gary_idle(t, *G_DEF, 180, ex="determined")
        if t < THROW1 - 0.8:
            look(vlerp((2.8, LOS - 12, 2.6), (2.6, LOS - 10.5, 2.4), ease((t - SNAP1) / 4)), (0, LOS - 6.5, 1.5), 26)
        else:   # cut in front of him for the throw itself
            look((3.6, DY + 2.6, 1.7), (0.2, DY + 0.3, 1.5), 30)
        return
    if t < BLOW1:
        p = ball_arc(p0, target, (t - THROW1) / 3.0, 9.0)
        gary_blow(t, *G_DEF, 160, ex="determined", aim_up=55, wind_len=26)
        look((p.x + 3, p.y - 7, p.z - 1), (p.x, p.y + 4, p.z), 30)
        return
    # AND GARY BLOWS THAT SHIT INTO THE THIRD ROW
    pb = ball_arc(p0, target, (BLOW1 - THROW1) / 3.0, 9.0)
    catch = Vector((seat(3)[0] - 0.2, HAW_P[1], seat(3)[1] + 1.9))
    v = t - BLOW1
    if v < 1.9:
        p = ball_arc(pb, catch, v / 1.9, 3.5)
        place_ball(p.to_tuple()); spiral(t * 6, (1, 0.3, 0.2))
    else:
        place_ball((haw.hand_world("R") + Vector((-0.1, 0, 0.1))).to_tuple()); spiral(0, (0, 1, 0))
    gary_blow(t, *G_DEF, 120, ex="hyped" if t > 30 else "determined", aim_up=50, wind_len=30, on=t < 30.5)
    if t < 30.3:
        look((-4, G_DEF[1] - 6, 3.0), (6, G_DEF[1] + 4, 6), 24)          # Gary blasting, ball veering into the stands
    else:
        look((seat(0)[0] - 4.5, HAW_P[1] - 3.5, 3.2), (seat(3)[0], HAW_P[1], seat(3)[1] + 1.3), 30)   # Hawaiian shirt guy celebrating


HAND2, BLOW2 = 38.0, 40.0


def s04_play2(t):  # 35.8 - 51.05
    crowd_fans(t); park([kick]); hawaii(t, "cheer")
    if t < 37.4:
        everyone_default(t); gary_idle(t, *G_DEF, 180, ex="bored"); place_ball((0, LOS, 0.15)); spiral(t)
        look((7, LOS - 6, 2.0), (0, LOS, 1.0), 26); return
    for i, o in enumerate(OL):
        o.set_face("stern"); o.pose(-2.4 + 1.2 * i, LOS + 0.6, 0, crouch=0.15, lean=25, armL=(80, 15), armR=(80, 15), elL=40, elR=40, knL=25, knR=25)
    for p, a in ((te, (3.8, LOS - 0.9)), (wr2, (13, LOS - 0.8)), (pick, (-13, LOS - 0.8))):
        p.pose(a[0], a[1] + 2, 0, crouch=0.1, lean=10)
    # shotgun snap, Dak turns and puts it in the back's gut, back runs through the mesh
    SN = 37.45
    dak.set_face("determined")
    turn = ease(clamp((t - (SN + 0.3)) / 0.25)); give = ease(clamp((t - (HAND2 - 0.2)) / 0.2)); done = ease(clamp((t - (HAND2 + 0.15)) / 0.4))
    dak.pose(0, LOS - 4.5, lerp(0, 60, turn) - 20 * done, crouch=0.06, lean=lerp(0, 15, give) - 10 * done,
             armL=(lerp(50, 75, give) - 30 * done, lerp(10, 5, give)), armR=(lerp(50, 75, give) - 30 * done, lerp(10, 5, give)),
             elL=lerp(60, 15, give) + 30 * done, elR=lerp(60, 15, give) + 30 * done)
    ry0 = LOS - 3.9
    if t < HAND2:
        u = ease(clamp((t - SN) / (HAND2 - SN)))
        rb.set_face("determined")
        rb.pose(lerp(1.3, 0.6, u), lerp(LOS - 4.6, ry0, u), lerp(-20, 0, u), crouch=0.1, lean=lerp(10, 20, u),
                armL=(lerp(20, 95, u), 25), elL=lerp(60, 95, u), armR=(lerp(20, 35, u), 20), elR=lerp(60, 80, u), **run_cycle(t, 11, 30 * u))
        if t < SN:
            place_ball((0, LOS, 0.15)); spiral(0)
        elif t < SN + 0.3:
            place_ball(ball_arc(Vector((0, LOS, 0.15)), Vector((0.05, LOS - 4.2, 1.15)), (t - SN) / 0.3, 0.25).to_tuple()); spiral(t, (0, -1, 0))
        else:
            mid = (dak.hand_world("L") + dak.hand_world("R")) / 2 + Vector((0, 0, 0.05))
            if t > HAND2 - 0.1:   # into the pocket
                mid = mid.lerp(rb.torso.matrix_world @ Vector((0, 0.3 * rb.s, 0.25 * rb.s)), ease((t - (HAND2 - 0.1)) / 0.1))
            place_ball(mid.to_tuple()); spiral(0, (1, 0.4, 0))
    else:
        u = (t - HAND2) / 8.3
        ry = lerp(ry0, GL + 4, clamp(u))
        ex = "determined" if t < 46 else "hyped"
        if t < 46.3:
            rb.set_face(ex)
            rb.pose(0.6, ry, 0, lean=20, armL=(60 * math.sin(t * 14), 30), armR=(50, 10) if t < BLOW2 else (60 * math.sin(t * 14 + 1), 30), elL=70, elR=100 if t < BLOW2 else 70,
                    **run_cycle(t, 14, 42))
        else:  # spiking air in the end zone
            v = t - 46.3
            spike = ease(clamp((v % 1.6) / 0.25))
            rb.set_face("hyped")
            rb.pose(0.6, GL + 4, 0, armR=(lerp(170, 60, spike), 10), elR=5, armL=(40, 40), elL=30, lean=10 * spike)
        if t < BLOW2:
            place_ball((rb.hand_world("R") + Vector((0, 0.08, 0.05))).to_tuple()); spiral(0, (0, 1, 0))
        else:  # the ball just leaves: blown up and back over everyone's heads
            v = t - BLOW2
            hb = Vector((0.6, lerp(ry0, GL + 4, (BLOW2 - HAND2) / 8.3), 1.2))
            p = hb + Vector((-2.0 * v, -9.0 * v, 9.0 * v - 2.0 * v * v))
            p.z = max(0.15, p.z)
            place_ball(p.to_tuple()); spiral(t * 8, (0.3, -1, 0.5))
    gy = G_DEF[1] + 6
    gary_blow(t, 0.0, gy, 180, ex="smug", aim_up=0, wind_len=14, on=39.3 < t < 41.5)
    if t < HAND2 + 0.5:   # the mesh, close
        look((2.2, LOS - 0.6, 3.4), (0.3, LOS - 4.3, 1.0), 30)
    elif t < BLOW2 - 0.7:
        look((6, LOS - 2, 1.6), (0.6, LOS - 2, 1.2), 26)
    elif t < 41.9:   # ball ripped out of his hands
        ry = rb.root.location.y
        look((5.0, ry + 2.5, 1.7), (0.6, ry + 0.5, 1.6), 30)
    elif t < 46.3:   # still running: tracking side shot
        ry = rb.root.location.y
        look((9, ry - 1.5, 1.8), (0.6, ry + 1.5, 1.1), 26)
    else:            # spiking air in the end zone
        look((3.0, GL + 1.0, 1.5), (0.6, GL + 4, 1.2), 30)


CHARGE, VAC = 52.0, 58.6


def s05_play3(t):  # 51.05 - 65.48
    crowd_fans(t); park([kick]); hawaii(t, "cheer")
    gx, gy = 0.0, LOS + 14
    starts = [(o.root.location.x, LOS - 0.8) for o in OFF]
    starts = [(0, LOS - 4.5), (-13, LOS - 0.8), (1.3, LOS - 4.6), (3.8, LOS - 0.9), (13, LOS - 0.8)] + [(-2.4 + 1.2 * i, LOS - 0.7) for i in range(5)]
    for k, (o, a) in enumerate(zip(OFF, starts)):
        if t < CHARGE:
            if k == 0:
                stance(t)
            continue
        # everyone charges Gary
        target = (gx + (k - 5) * 0.55, gy - 1.8)
        x, y = run_to(o, t, CHARGE, CHARGE + 5.2, a, target, speed=14, amp=44, ex="determined" if t < VAC else "scared")
        if t >= VAC:   # vacuum: linemen (and anyone close) get sucked into the bag one by one
            order = [5, 6, 7, 8, 9, 3, 2]
            if k in order:
                t0 = VAC + 0.5 + 0.45 * order.index(k)
                u = clamp((t - t0) / 0.9)
                if u > 0:
                    bag = gary.torso.matrix_world @ Vector((0, -0.3 * gary.s, 0.3 * gary.s))
                    p = Vector((x, y, 0)).lerp(bag, ease(u))
                    o.set_face("scared")
                    o.pose(p.x, p.y, (t * 900) % 360, armL=(160, 40), armR=(160, 40), legL=-40, legR=40, z=p.z)
                    o.root.location.z = p.z
                    sc = max(0.001, 1 - ease(u))
                    o.root.scale = (sc, sc, sc)
                    continue
            elif t > VAC + 3.5:  # get the fuck out of there: the skill guys run away
                run_to(o, t, VAC + 3.5, VAC + 7, (x, y), (x + (6 if x > 0 else -6), y - 14), speed=15, amp=46, face=180, ex="scared")
        o.root.scale = (1, 1, 1)
    place_ball((0, LOS - 4.3, 1.1)) if t < CHARGE else place_ball((0, -60, -5))
    if t < 56.7:
        gary_idle(t, gx, gy, 180, ex="bored")
        if t < CHARGE:
            look((-6, LOS - 8, 2.5), (0, LOS + 2, 1.0), 26)
        else:   # wall of Cowboys charging at camera, Gary's back in the foreground
            look((gx + 1.2, gy + 3.2, 1.6), (gx, gy - 6, 1.2), 26)
    elif t < 58.3:   # flips the switch: close on the blower
        gary.set_face("stern"); wind(t, (0, 0, -50), (0, 1, 0), on=False)
        gary.pose(gx, gy, 180, armR=(40, 10), elR=60, armL=(70, -10), elL=80, head=15)
        look((gx + 0.8, gy - 1.0, 1.4), (gx, gy, 0.95), 40)
    else:            # VACUUM MODE
        gary_blow(t, gx, gy, 180, ex="hyped", aim_up=-5, mode="suck", wind_len=10)
        if t < 62.8:
            look((gx + 6, gy - 7, 2.6), (gx, gy - 3, 1.2), 24)
        else:
            look((gx - 3, gy + 6, 2.2), (gx, gy - 8, 1.0), 24)


FG_LOS = GL - yd(22)
FG_SPOT = FG_LOS - yd(7)
KICK, GOOD, BACK = 72.2, 74.8, 76.0
UP_Y = GL + EZ


def fg_ball(t):
    """kick to the far uprights, then Gary blows it the length of the field through the other goalposts"""
    k0 = Vector((0, FG_SPOT, 0.17))
    if t < KICK:
        return k0
    if t < BACK:
        u = (t - KICK) / (GOOD - KICK)
        if u <= 1:
            return ball_arc(k0, Vector((0, UP_Y, 6.2)), u, 6.5)
        p = ball_arc(k0, Vector((0, UP_Y, 6.2)), 1.0, 6.5)
        w = (t - GOOD) / (BACK - GOOD)
        return p + Vector((0, 4.0 * w - 2.5 * w * w, 1.2 * w))
    w = (t - BACK) / 3.4
    p1 = ball_arc(k0, Vector((0, UP_Y, 6.2)), 1.0, 6.5) + Vector((0, 1.5, 1.2))
    return ball_arc(p1, Vector((0.5, -UP_Y - 3, 5.5)), w, 14.0)


def s06_fg(t):  # 65.48 - 81.9
    crowd_fans(t); hawaii(t)
    park([pick, rb, te, wr2] + OL)
    gx, gy = 0.0, UP_Y + 4.0          # Gary in the far end zone, behind the uprights
    # holder: down on his right knee beside the spot, finger on the tip of the upright ball, hand off it as the foot arrives
    dak.set_face("determined")
    off = ease(clamp((t - (KICK - 0.08)) / 0.2))
    dak.pose(0.55, FG_SPOT - 0.1, -25, crouch=0.35, lean=lerp(28, 10, off), legL=-85, knL=85, legR=15, knR=95,
             armL=(lerp(40, 70, off), lerp(28, 45, off)), elL=lerp(25, 60, off), armR=(lerp(20, 30, off), 10), elR=lerp(40, 70, off), head=15)
    kx, ky = -2.4, FG_SPOT - 3.2
    if t < 70.0:     # here comes the kicker: jogs out
        run_to(kick, t, 67.4, 70.0, (-8, FG_SPOT - 10), (kx, ky), speed=10, amp=28)
    elif t < KICK - 0.6:
        kick.set_face("determined"); kick.pose(kx, ky, 35)
    else:            # approach + kick
        u = clamp((t - (KICK - 0.6)) / 0.6)
        kick.set_face("determined" if t < 75.6 else "shocked")
        swing = ease(clamp((t - (KICK - 0.15)) / 0.2))
        kick.pose(lerp(kx, -0.4, u), lerp(ky, FG_SPOT - 0.6, u), 15, lean=5, armL=(30, 40), armR=(30, 40), elL=20, elR=20,
                  legR=lerp(-30, 85, swing), knR=lerp(60, 0, swing), **({} if u < 1 else {}))
    p = fg_ball(t)
    place_ball(p.to_tuple())
    if t < KICK:
        spiral(0, (0, 0.12, 1))   # standing on its tip under the holder's finger
    else:
        spiral(t * 5, (0, 1 if t < BACK else -1, 0.2))
    if t < 75.2:
        gary_idle(t, gx, gy, 180, ex="bored")
    else:
        gary_blow(t, gx, gy, 180, ex="determined", aim_up=40, wind_len=32, on=t < 78)
    if t < 70.2:     # fourth down / kicker jogging out
        look((-14, FG_SPOT - 8, 2.4), (-4, FG_SPOT - 4, 1.0), 26)
    elif t < KICK + 0.6:   # snap... kick: behind the kicker toward the uprights
        look((-1.5, FG_SPOT - 9, 1.8), (0, UP_Y, 3.5), 26)
    elif t < GOOD + 0.4:   # it's up... it's good: from behind the uprights looking back at the ball
        look((3, UP_Y + 9, 2.0), (p.x, p.y, p.z), 30)
    elif t < BACK + 0.15:   # it's... coming back?! side-on so Gary AND the ball are both in frame
        look((gx + 4.0, UP_Y - 5.0, 1.0), (gx + 0.3, UP_Y + 1.5, 4.6), 22)   # low in front: Gary blasting AND the ball overhead
    elif t < 79.6:         # chase cam: ball screaming back down the field
        look((p.x + 6, p.y + 10, p.z + 2), (p.x, p.y - 6, p.z - 1), 30)
    else:                  # through their own goalposts: SAFETY
        look((6, -UP_Y + 8, 3.0), (0, -UP_Y - 2, 4.5), 26)


def s07_end(t):  # 81.9 - end
    park([pick, rb, te, wr2, kick] + OL)
    place_ball((0, -UP_Y - 3, 0.15))
    hawaii(t, "cheer")
    if t < 85.95:    # final score: Gary victory pose at midfield, Dak sad
        gary.set_face("hyped"); wind(t, (0, 0, -50), (0, 1, 0), on=False)
        ph = (t * 1.3) % 1
        gary.pose(0, 0, 180, z=0.25 * math.sin(math.pi * ph), armL=(165, 30), armR=(120, 10), elL=10, elR=30)
        dak.set_face("sad"); dak.pose(3.5, 3.0, 230, armL=(-5, 10), armR=(-5, 10), head=30, lean=12)
        crowd_fans(t)
        u = ease((t - 81.9) / 4.0)
        look(vlerp((-0.6, -4.5, 1.2), (-0.5, -3.5, 1.4), u), (0.6, 0.5, 1.4), 26)
    elif t < 88.7:   # fans putting bags on their heads
        for i, f in enumerate(BAGFANS):
            x, z = seat(0)
            f.set_face("sad"); f.pose(x, LOS + 30 + 1.0 * i, -90, armL=(-10, 10), armR=(-10, 10), elL=30, elR=30, head=10)
            f.root.location.z = z
        gary_idle(t, *OFFSTAGE, 0); dak.pose(*OFFSTAGE)
        look((seat(0)[0] - 3.6, LOS + 31.5, 1.6), (seat(0)[0], LOS + 31.5, 1.4), 26)
    elif t < 90.6:   # Gary edging the sidelines at halftime
        crowd_fans(t); dak.pose(*OFFSTAGE)
        u = (t - 88.7) / 1.9
        gx, gy = HW - 0.6, lerp(-4, 2, u)
        gary.set_face("bored")
        gary.pose(gx, gy, 0, crouch=0.05, lean=10, armR=(55, 0), elR=5, armL=(45, -25), elL=40, **run_cycle(t, 6, 16))
        nz, d = nozzle(LB)
        wind(t, nz, d, on=True, length=4, spread=0.25, speed=2.0)
        look((gx - 4, gy + 3, 1.3), (gx, gy, 0.6), 26)
    else:            # Dallas, man. Dallas.
        crowd_fans(t); gary_idle(t, *OFFSTAGE, 0)
        dak.set_face("sad")
        dak.pose(-HW - 1.5, 0, 90, crouch=0.3, armL=(70, 10), armR=(70, 10), elL=110, elR=110, head=35, lean=25, legL=-70, legR=-70, knL=80, knR=80)
        u = ease((t - 90.6) / 2.6)
        look(vlerp((-HW + 2.2, -0.6, 1.0), (-HW + 1.6, -0.4, 1.0), u), (-HW - 1.5, 0, 0.9), 34)


SHOTS = [("s01_hook", 0.0, 12.2, s01_hook, False), ("s02_setup", 12.2, 22.65, s02_setup, False),
         ("s03_play1", 22.65, 35.8, s03_play1, False), ("s04_play2", 35.8, 51.05, s04_play2, False),
         ("s05_play3", 51.05, 65.48, s05_play3, False), ("s06_fg", 65.48, 81.9, s06_fg, False),
         ("s07_end", 81.9, DUR, s07_end, False)]

if os.environ.get("DBG"):   # DBG=gary:angle:dist:height:lens -> orbit camera on one character (pose checks)
    _who, _a, _d, _h, _l = os.environ["DBG"].split(":")
    def _dbg(fn):
        def g(t):
            fn(t); WD.settle()
            c = globals()[_who].root.location; a = math.radians(float(_a))
            look((c.x + float(_d) * math.sin(a), c.y + float(_d) * math.cos(a), float(_h)), (c.x, c.y, 1.1), float(_l))
        return g
    SHOTS = [(n, a, b, _dbg(fn), st) for n, a, b, fn, st in SHOTS]

if __name__ == "__main__":
    build_crowd_field(rows=12, density=float(os.environ.get("CROWD", "0.7")))
    run(SHOTS, DUR)
