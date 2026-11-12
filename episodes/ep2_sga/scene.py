"""Ep2: Could SGA draw a foul from a mannequin?  Shots are timed on the final voiceover (timing.json).
python3 scene.py chunk <shot> <f0> <f1> <scale> | still <shot> <t> <scale> | plan"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(fans=[(0.0, 0.24, 0.66), (0.92, 0.12, 0.03), (0.97, 0.97, 0.97), (0.0, 0.03, 0.12), (0.98, 0.5, 0.03)],
                 paint=(0.0, 0.2, 0.55), jumbo=(0.0, 0.18, 0.5), led=(0.95, 0.3, 0.05))
from cast import *

TM = json.load(open(os.path.join(HERE, "timing.json")))
DUR = TM[-1]["end"] + 0.35

MX, MY = 0.6, 9.2            # mannequin spot, facing the top of the key
REF = (-4.8, 11.6)           # referee spot
TOP = (0.6, 5.6)             # SGA's starting spot
BENCH_SPOTS = [(-8.7, 2.0), (-8.7, 3.0), (-8.7, 4.0), (-8.7, 5.0)]
mann.place(MX, MY, 180)


def background(t, ref_face="stern", ref_pose=None, bench="idle", bench_face="neutral"):
    """everyone not driving the shot"""
    ref.set_face(ref_face)
    if ref_pose is None:
        b = math.sin(t * 1.7) * 0.01
        ref.pose(*REF, facing(*REF, MX, MY - 1.5), crouch=b, armL=(-12, 8), armR=(-12, 8), elL=25, elR=25)
    else:
        ref.pose(**ref_pose)
    for i, (b, (x, y)) in enumerate(zip(BENCH, BENCH_SPOTS)):
        b.set_face(bench_face)
        if bench == "idle":
            b.pose(x, y, 90, crouch=0.01 * math.sin(t * 2 + i), armL=(0, 6), armR=(0, 6))
        else:  # jumping, arms up, towels optional
            ph = (t * 2.6 + i * 0.37) % 1.0
            z = 0.32 * math.sin(ph * math.pi)
            w = 160 + 15 * math.sin(t * 9 + i)
            b.pose(x + 0.3, y, 90 + 25 * math.sin(t * 3 + i), z=z, armL=(w, 25), armR=(w, 25), elL=20, elR=20,
                   knL=25 * (1 - math.sin(ph * math.pi)), knR=25 * (1 - math.sin(ph * math.pi)), lean=-5)


def sga_dribble(t, x, y, face, freq=2.6, crouch=0.12, lean=10, face_ex="smug"):
    sga.set_face(face_ex)
    b = math.sin(t * freq * 2 * math.pi) * 0.02
    sga.pose(x, y, face, crouch=crouch + b, knL=22, knR=22, legL=-8, legR=-8, armL=(15, 22), armR=(30, 18),
             elL=40, elR=35 + 25 * math.sin(t * freq * 2 * math.pi), lean=lean)
    place_ball(dribble_ball(sga.hand_world("R"), t, freq))


def sga_hold(t, x, y, face, face_ex="determined", **kw):
    sga.set_face(face_ex)
    p = dict(crouch=0.06, armL=(40, 10), armR=(40, 10), elL=55, elR=55); p.update(kw)
    sga.pose(x, y, face, **p)
    hl, hr = sga.hand_world("L"), sga.hand_world("R")
    place_ball(((hl + hr) / 2 + Vector((0, 0, 0.02))).to_tuple())


# ---------------------------------------------------------------- shots
def s01_hook(t):  # 0 - 2.9  "best foul-drawer in the NBA"
    background(t)
    sga_dribble(t, *TOP, 0)
    u = ease(t / 2.9)
    look(vlerp((1.55, 7.0, 1.95), (1.35, 6.75, 1.92), u), (0.6, 5.6, 1.78), 38)


def s02_reveal(t):  # 2.9 - 9.2  "versus an opponent with ZERO arms. cannot move. cannot jump."
    background(t)
    sga_dribble(t, *TOP, 0)
    if t < 6.2:
        u = ease((t - 2.9) / 3.0)
        look(vlerp((1.55, 6.7, 1.92), (1.5, 3.2, 1.95), u), vlerp((0.6, 5.6, 1.78), (MX, MY, 1.35), u), lerp(38, 30, u))
    else:
        u = ease((t - 6.2) / 3.0)
        look(vlerp((1.7, 7.4, 1.65), (1.35, 7.85, 1.6), u), (MX, MY, 1.42), 34)


def s03_standoff(t):  # 9.2 - 11.2  "Can Shai still get to the line?!"
    background(t)
    sga_dribble(t, *TOP, 0, freq=3.2, crouch=0.18, lean=16, face_ex="determined")
    u = ease((t - 9.2) / 2.0)
    look(vlerp((6.2, 7.3, 2.4), (4.6, 7.3, 1.9), u), (0.6, 7.4, 1.1), 26)


def s04_setup(t):  # 11.2 - 20.2
    if t < 13.3:    # one mannequin
        background(t); sga_dribble(t, *TOP, 0)
        a = math.radians(lerp(-35, 25, ease((t - 11.2) / 2.1)))
        look((MX + 2.2 * math.sin(a), MY - 2.2 * math.cos(a), 1.55), (MX, MY, 1.25), 30)
    elif t < 14.7:  # one referee
        background(t, "stern"); sga_dribble(t, *TOP, 0)
        u = ease((t - 13.3) / 1.4)
        look(vlerp((-3.4, 9.6, 1.85), (-3.7, 10.0, 1.8), u), (REF[0], REF[1], 1.65), 32)
    elif t < 15.9:  # a real NBA whistle
        background(t, "stern"); sga_dribble(t, *TOP, 0)
        u = ease((t - 14.7) / 1.2)
        look(vlerp((-4.05, 10.7, 1.42), (-4.25, 10.95, 1.42), u), (REF[0], REF[1], 1.42), 45)
    else:           # unlimited tries ... ONE foul call
        background(t); sga_dribble(t, *TOP, 0, face_ex="smug" if t < 18.4 else "determined")
        u = ease((t - 15.9) / 4.3)
        look(vlerp((2.4, 7.6, 1.7), (1.7, 7.0, 1.75), u), (0.6, 5.6, 1.45), 30)


CONTACT1 = 24.3


def s05_try1(t):  # 20.2 - 29.2  drive, bounce off, no call
    background(t, "stern" if t < 26.0 else "stern",
               ref_pose=None if t < 26.0 else P(x=REF[0], y=REF[1], face=facing(*REF, MX, MY - 1),
                                                   armL=(85, 50 + 40 * math.sin((t - 26) * 9)), armR=(85, 50 + 40 * math.sin((t - 26) * 9 + math.pi)),
                                                   elL=5, elR=5))
    cy = MY - 0.44
    if t < 21.5:
        sga_dribble(t, *TOP, 0, freq=3.0, crouch=0.18, lean=16, face_ex="determined")
    elif t < CONTACT1:
        u = (t - 21.5) / (CONTACT1 - 21.5)
        y = lerp(TOP[1], cy, u ** 1.4)
        rc = run_cycle(t, 11, 32)
        sga.set_face("determined")
        sga.pose(TOP[0], y, 0, crouch=0.1, armL=(25, 18), armR=(30, 15), elL=45, elR=35 + 25 * math.sin(t * 17), lean=20, **rc)
        place_ball(dribble_ball(sga.hand_world("R"), t, 3.4))
    else:
        v = t - CONTACT1
        sga.set_face("shocked")
        back = lerp(0, 1.5, ease(clamp(v / 0.55)))
        y = cy - back
        if v < 0.55:  # knocked back, airborne a touch
            sga.pose(TOP[0], y, 0, z=0.18 * math.sin(math.pi * v / 0.55), lean=lerp(10, -25, v / 0.55),
                     legL=lerp(0, -45, v / 0.55), legR=lerp(0, -55, v / 0.55), knL=20, knR=15,
                     armL=(lerp(30, 95, v / 0.55), 45), armR=(lerp(30, 100, v / 0.55), 45), elL=10, elR=10, head=-15)
        else:          # sitting on the floor
            sga.pose(TOP[0], y, 0, legL=-82, legR=-78, knL=8, knR=14, lean=-18, armL=(-35, 25), armR=(-35, 25), elL=5, elR=5,
                     head=lerp(-10, 8, clamp((v - 0.6) / 1.0)))
        # ball pops loose and rolls away
        p0 = Vector((TOP[0] + 0.1, cy - 0.15, 1.0))
        u = clamp(v / 1.6)
        p = p0 + Vector((2.6 * u, -1.0 * u, 0))
        p.z = 0.12 + (0.9 * max(0, 1 - u * 2.2)) + abs(math.sin(u * 9)) * 0.35 * max(0, 1 - u)
        place_ball(p.to_tuple())
    if t < 26.0:
        look(vlerp((5.2, 7.6, 1.55), (4.6, 7.8, 1.5), ease((t - 20.2) / 5.8)), (0.6, 7.9, 1.05), 26)
    elif t < 27.6:   # ref waves it off
        look((-3.2, 9.7, 1.75), (REF[0], REF[1], 1.5), 30)
    else:            # mannequin did not flinch
        look(vlerp((2.0, 7.1, 1.25), (1.7, 7.35, 1.25), ease((t - 27.6) / 1.6)), (MX, MY, 1.15), 28)


def s06_try2(t):  # 29.2 - 38.2  the pump fake
    background(t)
    x, y = MX, MY - 0.95
    up = K(t, [(29.2, 0.0), (32.15, 0.0), (32.45, 1.0), (35.7, 1.0), (37.2, 0.0)])
    sga.set_face("determined" if t < 34.0 else "stare")
    sga.pose(x, y, 0, crouch=lerp(0.1, 0.0, up), z=0.0, armL=(lerp(40, 165, up), 10), armR=(lerp(40, 165, up), 10),
             elL=lerp(55, 20, up), elR=lerp(55, 20, up), lean=lerp(10, -4, up), head=lerp(0, -12, up),
             knL=lerp(22, 0, up), knR=lerp(22, 0, up))
    hl, hr = sga.hand_world("L"), sga.hand_world("R")
    place_ball(((hl + hr) / 2 + Vector((0, 0, 0.06 * up))).to_tuple())
    if t < 34.1:
        look(vlerp((3.0, 7.9, 1.9), (2.7, 8.0, 2.0), ease((t - 29.2) / 4.9)), (0.6, 8.6, 1.75), 28)
    elif t < 35.8:   # the mannequin does NOT bite
        u = ease((t - 34.1) / 1.7)
        look(vlerp((1.15, 8.45, 1.82), (1.0, 8.6, 1.8), u), (MX, MY, 1.78), 42)
    else:
        look(vlerp((4.2, 8.6, 1.6), (3.8, 8.7, 1.55), ease((t - 35.8) / 2.4)), (0.55, 8.85, 1.3), 28)


C3 = 40.0     # contact on try three
SLIDE0, SLIDE1 = 42.3, 45.0


def s07_try3(t):  # 38.2 - 48.8  the flop
    ex = MX - 0.42
    look_ref = t >= 45.0
    background(t, "stare" if look_ref else "stern",
               ref_pose=P(x=REF[0], y=REF[1], face=facing(*REF, -8.1, MY), armL=(-12, 8), armR=(-12, 8), elL=25, elR=25) if look_ref else None)
    if t < 39.3:
        sga_dribble(t, -3.6, MY, 90, freq=3.0, crouch=0.18, lean=16, face_ex="determined"); x = -3.6
    elif t < C3:
        u = (t - 39.3) / (C3 - 39.3)
        x = lerp(-3.6, ex, u ** 1.3)
        sga.set_face("determined")
        sga.pose(x, MY, 90, crouch=0.1, armL=(25, 18), armR=(30, 15), elL=45, elR=40, lean=20, **run_cycle(t, 12, 30))
        place_ball(dribble_ball(sga.hand_world("R"), t, 3.6))
    elif t < SLIDE0:  # head snap, then the arms, stumbling back
        v = t - C3
        x = ex - 1.3 * ease(clamp(v / (SLIDE0 - C3)))
        sga.set_face("flop")
        snap = ease(clamp(v / 0.18))
        fl = clamp((v - 0.5) / 1.8)
        wl = 70 * math.sin(v * 15) * fl; wr = 70 * math.sin(v * 15 + 2.0) * fl
        sga.pose(x, MY, 90, crouch=0.08, lean=lerp(12, -28, snap), head=lerp(0, -40, snap) + 6 * math.sin(v * 11),
                 legL=-20 * fl * math.sin(v * 8), legR=20 * fl * math.sin(v * 8),
                 armL=(lerp(30, 120, fl) + wl, 40 + 25 * fl), armR=(lerp(30, 130, fl) + wr, 40 + 25 * fl), elL=15, elR=15)
        bp = Vector((ex - 0.1, MY + 0.35, 1.1)) + Vector((0.9 * v, 1.4 * v, 0))
        bp.z = max(0.12, 1.1 + 1.6 * v - 4.9 * v * v)
        place_ball(bp.to_tuple())
    else:           # sliding on his backside ... out of bounds
        v = t - SLIDE0
        u = clamp(v / (SLIDE1 - SLIDE0))
        x = lerp(ex - 1.3, -8.1, 1 - (1 - u) ** 2)
        sga.set_face("flop" if t < 45.3 else "stare")
        fl = 1 - u
        sga.pose(x, MY, 90, legL=-78, legR=-84, knL=10, knR=5, lean=lerp(-40, -15, u), head=lerp(-20, 15, clamp((t - 45.3) / 0.8)),
                 armL=(110 + 40 * math.sin(v * 13) * fl, 60), armR=(120 + 40 * math.sin(v * 13 + 1.7) * fl, 60), elL=15, elR=15)
        bp = Vector((ex + 0.8, MY + 2.3, 0.12)) + Vector((0.3 * v, 0.2 * v, 0))
        place_ball(bp.to_tuple())
    sx = sga.root.location.x
    if t < SLIDE0:
        u = ease(clamp((t - 38.6) / 1.6))
        look(vlerp((-3.0, 4.6, 1.7), (-1.2, 4.9, 1.65), u), vlerp((-3.3, MY, 1.0), (-0.9, MY, 1.0), u), 26)
    elif t < 46.3:
        look((sx + 1.3, MY - 3.4, 1.15), (sx - 0.3, MY, 0.55), 30)
    else:            # and the ref is LOOKING
        u = ease((t - 46.3) / 2.5)
        look(vlerp((-6.3, 10.55, 1.78), (-6.0, 10.75, 1.76), u), (REF[0], REF[1], 1.72), 40)


SGA_OB = (-8.1, MY)


def s08_stare(t):  # 48.8 - 57.0  the stare-down
    background(t, "stare" if t < 54.3 else "shocked")
    rf = facing(*REF, *SGA_OB)
    ref.pose(*REF, rf, armL=(-12, 8), armR=(-12, 8), elL=25, elR=25, head=-4)
    sga.set_face("stare")
    sf = facing(*SGA_OB, *REF)
    up = ease(clamp((t - 48.8) / 1.2))
    sga.pose(*SGA_OB, sf, legL=lerp(-80, 0, up), legR=lerp(-80, 0, up), knL=lerp(10, 0, up), knR=lerp(5, 0, up),
             lean=lerp(-15, 4, up), armL=(lerp(-30, 0, up), 10), armR=(lerp(-30, 0, up), 10), elL=10, elR=10, head=-3)
    place_ball((-1.0, 11.7, 0.12))
    # shot / reverse shot, each one tighter
    hs = Vector((SGA_OB[0], SGA_OB[1], 1.83)); hr = Vector((REF[0], REF[1], 1.68))
    d = (hr - hs).normalized()
    if t < 51.4:
        k, who, lens = 1.9, "s", 40
    elif t < 53.0:
        k, who, lens = 1.7, "r", 45
    elif t < 54.3:
        k, who, lens = 1.25, "s", 55
    elif t < 55.6:
        k, who, lens = 1.1, "r", 62
    else:
        k, who, lens = lerp(3.6, 3.1, ease((t - 55.6) / 1.4)), "both", 30
    side = Vector((-d.y, d.x, 0)) * 0.35
    if who == "s":
        look((hs + d * k + side + Vector((0, 0, 0.02))).to_tuple(), hs.to_tuple(), lens)
    elif who == "r":
        look((hr - d * k - side + Vector((0, 0, 0.05))).to_tuple(), hr.to_tuple(), lens)
    else:
        u = ease((t - 55.6) / 1.4)
        look(vlerp((-3.0, 3.5, 1.9), (-3.3, 4.1, 1.85), u), (-6.4, 10.4, 1.45), 30)


def s09_call(t):  # 57.0 - 61.1  WHISTLE! FOUL! ON THE MANNEQUIN! AND ONE!
    background(t, "stern")
    whistle(t >= 57.1)
    rf = facing(*REF, MX, MY)
    if t < 57.9:      # fist straight up
        u = ease(clamp((t - 57.05) / 0.25))
        rp = P(x=REF[0], y=REF[1], face=rf, armR=(lerp(0, 175, u), 8), elR=lerp(10, 0, u), armL=(-12, 8), elL=25, lean=-3)
    elif t < 58.8:    # FOUL: fist pump
        rp = P(x=REF[0], y=REF[1], face=rf, armR=(175 - 25 * abs(math.sin((t - 57.9) * 7)), 8), elR=10, armL=(-12, 8), elL=25)
    elif t < 59.9:    # point at the mannequin
        u = ease(clamp((t - 58.8) / 0.2))
        rp = P(x=REF[0], y=REF[1], face=rf, armR=(lerp(170, 90, u), 0), elR=0, armL=(-12, 8), elL=25, lean=8)
    else:             # and one: arm chop
        v = t - 59.9
        rp = P(x=REF[0], y=REF[1], face=rf - 20, armR=(lerp(150, 60, ease(clamp(v / 0.25))), 25), elR=10,
               armL=(lerp(-12, 90, ease(clamp(v / 0.25))), 45), elL=30)
    ref.set_face("stern"); ref.pose(**rp)
    sga.set_face("hyped")
    sga.pose(-7.2, MY - 0.6, facing(-7.2, MY - 0.6, *REF), crouch=0.02, armL=(150, 35), armR=(150, 35), elL=15, elR=15,
             z=0.12 * abs(math.sin(t * 6)) if t > 58.0 else 0.0)
    place_ball((-1.0, 11.7, 0.12))
    if t < 58.8 or t >= 59.9:
        u = ease(clamp((t - 57.0) / 4.0))
        look(vlerp((-2.6, 9.6, 1.65), (-2.9, 10.0, 1.7), u), (REF[0], REF[1], 1.85), 28)
    else:
        u = ease((t - 58.8) / 1.1)
        look(vlerp((2.0, 7.7, 1.6), (1.6, 8.0, 1.55), u), (MX, MY, 1.35), 30)


FT = (0.0, 7.77)
REL, SWISH = 61.95, 62.6


def s10_ft(t):  # 61.1 - 66.4  free throw, SPLASH, bench loses it
    bench_hyped = t > 62.7
    background(t, "stern", bench="jump" if bench_hyped else "idle", bench_face="hyped" if bench_hyped else "neutral")
    mann.place(MX + 1.6, MY + 0.4, 200)
    if t < 61.6:
        sga_dribble(t, *FT, 0, freq=1.8, crouch=0.1, lean=6, face_ex="determined")
    elif t < REL:
        u = ease((t - 61.6) / (REL - 61.6))
        sga.set_face("determined")
        sga.pose(*FT, 0, crouch=lerp(0.12, 0.0, u), knL=lerp(25, 0, u), knR=lerp(25, 0, u), z=0.05 * u,
                 armL=(lerp(70, 160, u), 15), armR=(lerp(80, 170, u), 8), elL=lerp(90, 30, u), elR=lerp(100, 5, u), head=-10)
        place_ball((sga.hand_world("R") + Vector((0, 0.05, 0.1))).to_tuple())
    else:
        sga.set_face("smug" if t < 63.2 else "hyped")
        sga.pose(*FT, 0, armL=(150, 15), armR=(170, 8), elL=30, elR=5, head=-10)
        if t < SWISH:
            p0 = Vector((FT[0], FT[1] + 0.35, 2.75))
            place_ball(ball_arc(p0, Vector((RIM.x, RIM.y, RIM.z + 0.12)), (t - REL) / (SWISH - REL), 1.3).to_tuple())
        else:
            v = t - SWISH
            z = max(0.12, RIM.z + 0.1 - 9.8 * v * v / 2 - 0.5 * v)
            if z <= 0.12:
                tb = math.sqrt(2 * (RIM.z) / 9.8)
                z = 0.12 + abs(math.sin((v - tb) * 6)) * 0.5 * max(0, 1 - (v - tb))
            place_ball((RIM.x, RIM.y + 0.25 * clamp(v), z))
    if t < 63.3:
        u = ease((t - 61.1) / 2.2)
        look(vlerp((0.7, 5.0, 2.1), (0.6, 5.4, 2.3), u), (0.0, 11.0, 2.9), 30)
    else:
        u = ease((t - 63.3) / 3.1)
        look(vlerp((-6.0, 2.0, 1.65), (-6.3, 2.4, 1.6), u), (-8.5, 3.6, 1.6), 30)


def s11_end(t):  # 66.4 - end  final stat line
    background(t, "neutral")
    mann.place(MX, MY, 180)
    v = t - 66.4
    sga.set_face("smug" if v < 3.0 else "hyped")
    sh = math.sin(v * 7.5)
    x, y = MX - 0.55, MY - 0.15
    sga.pose(x, y, 200, crouch=0.04 + 0.03 * abs(sh), armL=(15, 80 + 6 * sh), armR=(40 + 25 * sh, 25), elL=70, elR=60 - 20 * sh,
             lean=2, head=4 * sh)
    place_ball((x - 0.5, y - 0.2, 0.12))
    u = ease(v / 8.0)
    look(vlerp((-1.2, 6.3, 1.6), (-0.7, 6.95, 1.55), u), (MX - 0.2, MY, 1.3), 30)


SHOTS = [("s01_hook", 0.0, 2.9, s01_hook, False), ("s02_reveal", 2.9, 9.2, s02_reveal, False),
         ("s03_standoff", 9.2, 11.2, s03_standoff, False), ("s04_setup", 11.2, 20.2, s04_setup, False),
         ("s05_try1", 20.2, 29.2, s05_try1, False), ("s06_try2", 29.2, 38.2, s06_try2, False),
         ("s07_try3", 38.2, 48.8, s07_try3, False), ("s08_stare", 48.8, 57.0, s08_stare, False),
         ("s09_call", 57.0, 61.1, s09_call, False), ("s10_ft", 61.1, 66.4, s10_ft, False),
         ("s11_end", 66.4, DUR, s11_end, False)]

if __name__ == "__main__":
    run(SHOTS, DUR)
