"""Ep6: What if Gary (the leaf blower dad) crashed the NBA All-Star Game?  Arena set, Goof cast.
Every beat time lives in B (voice timeline, before edit.json); shots read from it.
python3 scene.py chunk|multi|times|plan ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="arena", fans=[(0.78, 0.1, 0.14), (0.95, 0.95, 0.95), (0.1, 0.2, 0.5), (0.98, 0.72, 0.1), (0.12, 0.12, 0.14)])
from goof import *
import field as FD
from field import leaf_blower, nozzle, build_streaks, wind
import world as WD
TAU = 2 * math.pi

TM = json.load(open(os.path.join(HERE, "timing.json")))
DUR = TM[-1]["end"] + 0.35
B = json.load(open(os.path.join(HERE, "beats.json")))     # beat times on the voice timeline
goofify_world(bright=True)

# ---------------------------------------------------------------- cast
RED, WHT = (0.78, 0.1, 0.14), (0.97, 0.97, 0.97)
def allstar(name, num, h, skin, build=1.0, faces=("determined", "shocked", "scared", "stern"), **look):
    lk = dict(skin=skin, build=build); lk.update(look)
    return Goof(name, h, dict(jersey=RED, trim=WHT, number=num, team="WEST", shorts=RED, socks=WHT, shoes=(0.95, 0.95, 0.95)), lk, faces=faces)

luka = allstar("luka", 77, 2.0, (0.95, 0.8, 0.68), 1.25, ("determined", "shocked", "stern", "smug"), hair=(0.35, 0.22, 0.12), beard=(0.35, 0.22, 0.12), beard_style="stubble")
wemby = allstar("wemby", 1, 2.25, (0.35, 0.22, 0.14), 0.8, ("determined", "shocked", "scared"), hair=(0.03, 0.03, 0.03), legs=1.15)
jokic = allstar("jokic", 15, 2.1, (0.95, 0.82, 0.72), 1.35, ("bored", "neutral", "smug", "shocked"), hair=(0.3, 0.2, 0.12), beard=(0.3, 0.2, 0.12), beard_style="stubble")
sga = allstar("sga", 2, 1.98, (0.42, 0.27, 0.17), 0.9, ("neutral", "shocked", "scared"), hair=(0.03, 0.03, 0.03))
ant = allstar("ant", 5, 1.93, (0.36, 0.23, 0.15), 1.15, ("neutral", "shocked", "scared"), hair=(0.03, 0.03, 0.03), hair_style="buzz", beard=(0.03, 0.03, 0.03), beard_style="stubble")
STARS = [luka, wemby, jokic, sga, ant]
gary = Goof("gary", 1.75, dict(jersey=(0.95, 0.5, 0.45), shorts=(0.62, 0.55, 0.4), sleeves=True, socks=(0.98, 0.98, 0.98), shoes=(0.6, 0.62, 0.66), trim=(0.95, 0.5, 0.45)),
            dict(skin=(0.96, 0.76, 0.64), hair=(0.45, 0.42, 0.4), visor=WHT, shades=True, beard=(0.45, 0.42, 0.4), beard_style="goatee", build=1.4),
            faces=("smug", "determined", "hyped", "shocked", "stern"))
LB = leaf_blower(gary)
# second blower for dual wielding: a tube on the left hand, hidden until he pulls it out
from brand import loft
OR = smat("blower", (0.95, 0.45, 0.05), "slab")
s_ = gary.s
TUBE2 = loft("gary_tube2", [(0.05 * s_, 0.05 * s_, 0.05 * s_), (-0.75 * s_, 0.045 * s_, 0.045 * s_), (-0.95 * s_, 0.035 * s_, 0.035 * s_)], 8, OR, gary.limbs["L"]["hand"], False)
NOZ2 = empty("gary_nozzle2", (0, 0, -0.95 * s_), gary.limbs["L"]["hand"])
TUBE2.scale = (0, 0, 0)
# trophy
GOLD_M = smat("trophy", (0.95, 0.72, 0.15), "slab", gloss=True)
trophy = empty("trophy")
cyl(0.09, 0.08, (0, 0, 0.04), smat("tbase", (0.1, 0.1, 0.12), "slab"), trophy)
cyl(0.03, 0.35, (0, 0, 0.25), GOLD_M, trophy)
sphere(0.12, (0, 0, 0.5), GOLD_M, trophy, seg=10)
trophy.location = (0, 0, -50)

# two wind streams (one per tube)
build_streaks(50); W1 = list(FD._streaks); FD._streaks.clear()
build_streaks(50); W2 = list(FD._streaks); FD._streaks.clear()


def blow(t, which, origin, direction, on=True, length=22.0):
    FD._streaks[:] = W1 if which == 1 else W2
    wind(t, origin, direction, on=on, length=length, spread=0.09, speed=2.4)
    FD._streaks.clear()


def winds_off(t):
    blow(t, 1, (0, 0, -50), (0, 1, 0), on=False); blow(t, 2, (0, 0, -50), (0, 1, 0), on=False)


# ---------------------------------------------------------------- crowd: build, then merge into ONE mesh (cheap per frame)
build_crowd()
bpy.context.view_layer.update()
fans = [o for o in bpy.data.objects if o.type == "MESH" and (o.name.startswith("fanbody") or o.name.startswith("fanhead")) and o.location.z > -10]
FD.merge_instances("crowd", [(o, o.matrix_world.copy()) for o in fans])
for o in fans:
    bpy.data.objects.remove(o)
print("crowd merged:", len(fans), "objects -> 1", flush=True)


# ---------------------------------------------------------------- pose helpers
def gary_blow(t, x, y, face, ex="determined", aim_up=0.0, on=True, length=22.0, dual=False):
    gary.set_face(ex)
    sh = 2.0 * math.sin(t * 60)
    if dual:   # one tube per hand, both forward
        gary.pose(x, y, face, crouch=0.08, lean=-8, armR=(75 + aim_up + sh, 6), elR=5, armL=(75 + aim_up - sh, 6), elL=5, legL=-14, legR=14, knL=12, knR=12)
    elif aim_up <= 20:
        gary.pose(x, y, face, crouch=0.06, lean=-6, armR=(75 + aim_up + sh, 4), elR=5, armL=(60 + aim_up, -28), elL=45, legL=-12, legR=12, knL=10, knR=10)
    else:      # aiming up: braced at the hip, elbow tilts the tube up beside him (never across his face)
        a = aim_up
        gary.pose(x, y, face, crouch=0.08, lean=-6 - 0.15 * a, armR=(30 + 0.2 * a + sh, 28), elR=45 + 0.95 * a,
                  armL=(45 + 0.4 * a, -18), elL=55, legL=-22, legR=14, knL=18, knR=10, head=-0.2 * a)
    nz, d = nozzle(LB)
    blow(t, 1, nz, d, on=on, length=length)
    if dual:
        m = NOZ2.matrix_world
        blow(t, 2, m.translation.copy(), (m.to_quaternion() @ Vector((0, 0, -1))).normalized(), on=on, length=length)
    else:
        blow(t, 2, (0, 0, -50), (0, 1, 0), on=False)
    return nz, d


def gary_idle(t, x, y, face, ex="smug", walk=False):
    gary.set_face(ex)
    kw = run_cycle(t, 5, 22) if walk else {}
    gary.pose(x, y, face, crouch=0.01 * math.sin(t * 2), armR=(35, 8), elR=40, armL=(-5, 10), elL=20, lean=-4 if walk else 0, **kw)
    winds_off(t)


def stand(p, x, y, face, ex="neutral", **kw):
    p.set_face(ex)
    p.pose(x, y, face, armL=(-6, 12), armR=(-6, 12), elL=25, elR=25, **kw)
    p.root.rotation_euler.x = 0; p.root.rotation_euler.y = 0


def lay(p, x, y, face=0.0, flail=0.0, t=0.0, ex="shocked"):
    """flat on his back, head pointing away from `face`; flail>0 waves the arms and legs (screaming at the ref)"""
    p.set_face(ex)
    w = flail * math.sin(t * 14)
    p.pose(0, 0, 0, z=0.0015, armL=(0, 150 + 20 * w), armR=(0, 150 - 20 * w), elL=20, elR=20, legL=-10 + 25 * w, legR=-10 - 25 * w, knL=20, knR=20)
    p.root.rotation_euler = (math.pi / 2, 0, -math.radians(face))
    p.root.location = (x, y, 0.16)


def tube_man(t, wob=1.0):
    """Wemby blown flat off the rim, flapping like a car-dealership tube man (Gary blows from +x)"""
    w = math.sin(t * 13); w2 = math.sin(t * 9 + 1)
    wemby.set_face("scared")
    wemby.pose(0, 0, 0, z=0.0015, armL=(0, 172), armR=(0, 172), elL=5, elR=5, legL=25 * w * wob, legR=-25 * w * wob,
               knL=20 + 15 * w2 * wob, knR=20 - 15 * w2 * wob, lean=10 * w2 * wob, head=-10)
    wemby.root.location = (0, 0, 0)
    wemby.root.rotation_euler = (math.pi, -math.pi / 2 + math.radians(8 * w2 * wob), 0)
    WD.settle(); bpy.context.view_layer.update()
    hands = (wemby.limbs["L"]["hand"].matrix_world.translation + wemby.limbs["R"]["hand"].matrix_world.translation) / 2
    wemby.root.location = Vector((0.1, RIM.y - 0.2, RIM.z + 0.02)) - hands


def fly(p, t, t0, p0, p1, dur=1.4, spin=1.0, ex="scared"):
    """blown off his feet: ballistic arc p0 -> p1 tumbling, then stays sitting in the seats"""
    u = clamp((t - t0) / dur)
    p.set_face(ex)
    if u <= 0:
        return False
    pos = Vector(p0).lerp(Vector(p1), u); pos.z += 6.0 * math.sin(math.pi * u) * (1 - 0.3 * u)
    p.pose(0, 0, 0, z=0.0015, armL=(0, 150), armR=(0, 150), elL=20, elR=20, legL=-30, legR=10, knL=40, knR=20)
    p.root.rotation_euler = (spin * u * 7.0, spin * u * 2.0, 0)
    if u >= 1:
        p.root.rotation_euler = (0, 0, math.radians(180))
        p.pose(p1[0], p1[1], 180, z=0.0015, armL=(0, 120), armR=(0, 120), elL=30, elR=30, legL=-80, legR=-80, knL=80, knR=80)
        p.root.location.z = p1[2]
        return True
    p.root.location = pos
    return True


def bench(skip=()):
    """unused All-Stars stand along the sideline watching"""
    spots = [(-6.4, 2.0), (-6.4, 3.2), (-6.4, 4.4), (-6.4, 5.6), (-6.4, 6.8)]
    for p, (x, y) in zip(STARS, spots):
        if p in skip:
            continue
        stand(p, x, y, 90, "shocked" if p is not jokic else "bored")


def offstage(*ps):
    for p in ps:
        p.pose(0, -80, 0); p.root.rotation_euler = (0, 0, 0)


def hide_extras():
    TUBE2.scale = (0, 0, 0); trophy.location = (0, 0, -50)


# ---------------------------------------------------------------- shots
GARY_IN = (7.0, -2.0)


def s01_hook(t):
    hide_extras(); place_ball((0, 0, -50), False)
    # the five line up across the logo; Gary walks out from the far sideline
    for i, p in enumerate(STARS):
        stand(p, -3.2 + i * 1.6, 1.5, 135 if i < 2 else 180 - 20 * (i - 2), "shocked" if t > B["gary_in"] else "neutral")
    u = clamp((t - B["gary_in"]) / 3.0)
    gx, gy = lerp(8.0, 2.2, ease(u)), lerp(-6.0, -2.6, ease(u))
    if u < 1:
        gary_idle(t, gx, gy, facing(gx, gy, 0, 1.5), "smug", walk=0 < u < 1)
    else:
        gary_blow(t, gx, gy, facing(gx, gy, 0, 1.5), "hyped", on=False)
    if t < B["gary_in"]:            # All-Star Game crowd, wide
        look(vlerp((6.0, -11, 5.5), (4.5, -9, 4.0), ease(t / B["gary_in"])), (0, 1.5, 1.2), 28)
    elif t < B["visor"]:            # Gary strolls on, blower on his back
        look((gx - 2.0, gy - 4.5, 1.5), (gx, gy, 1.2), 30)
    elif t < B["five"]:             # hero close-up: visor, shades, zero fucks
        look((gx - 1.2, gy + 2.6, 1.6), (gx, gy, 1.45), 32)
    else:                           # five All-Stars. one Gary.
        look((2.0, -9.5, 2.4), (0.5, 0, 1.3), 26)


def s02_luka(t):
    hide_extras(); bench(skip=(luka,))
    LX, LY = 0.0, 0.6
    GX, GY = 1.3, 11.3
    gface = facing(GX, GY, 0.0, 7.0)
    rel = B["luka_shot"]; blw = B["luka_blow"]; hit = blw + 0.8
    top = Vector((0, 6.2, 6.6))
    if t < rel - 0.5:                       # sizing it up at the logo
        luka.set_face("smug")
        ph = (t * 1.6) % 1
        luka.pose(LX, LY, 0, crouch=0.1, knL=18, knR=18, armR=(30, 18), elR=40 + 30 * math.sin(ph * TAU), armL=(15, 22), elL=40)
        h = luka.hand_world("R"); place_ball((h.x, h.y + 0.06, 0.12 + (h.z - 0.12) * abs(math.cos(ph * math.pi)) ** 0.6))
    elif t < rel:                           # step-back and rise
        u = ease((t - (rel - 0.5)) / 0.5)
        luka.set_face("determined")
        luka.pose(LX, LY - 0.7 * u, 0, z=0.25 * u, armL=(lerp(40, 150, u), 15), armR=(lerp(50, 165, u), 8), elL=lerp(60, 30, u), elR=lerp(70, 8, u))
        h = luka.hand_world("R"); place_ball((h.x, h.y + 0.05, h.z + 0.12))
    elif t < hit + 0.25:                    # ball flies... then comes screaming back at his face
        luka.set_face("shocked" if t > blw else "determined")
        luka.pose(LX, LY - 0.7, 0, z=max(0.0, 0.25 - (t - rel) * 0.8), armL=(150, 15), armR=(165, 8), elL=30, elR=8)
        p0 = Vector((LX, LY - 0.5, 2.9))
        if t < blw:
            p = WD.ball_arc(p0, Vector(RIM), (t - rel) / 1.9, 3.8)
        else:
            pb = WD.ball_arc(p0, Vector(RIM), (blw - rel) / 1.9, 3.8)
            p = pb.lerp(Vector((LX, LY - 0.5, 1.85)), ease(clamp((t - blw) / 0.8)) ** 1.6)
        place_ball(p.to_tuple())
    else:                                   # on the floor screaming at a ref who doesn't exist
        lay(luka, LX, LY - 1.0, 0, flail=1.0, t=t, ex="stern" if (t * 2) % 1 < 0.5 else "shocked")
        place_ball((LX + 1.4 + 0.5 * (t - hit), LY - 2.5, 0.12))
    if blw - 0.3 < t < hit + 0.6:
        gary_blow(t, GX, GY, gface, "determined", aim_up=30)
    else:
        gary_idle(t, GX, GY, gface, "smug")
    if t < rel:                             # behind Luka at the logo looking at the rim
        look((LX + 1.2, LY - 3.4, 2.2), (LX, LY + 4, 2.0), 28)
    elif t < hit + 0.3:                     # high behind Luka: ball goes up, Gary under the rim sends it straight back at him
        look((1.6, -4.6, 3.6), (0.5, 6.5, 3.0), 24)
    else:                                   # Luka flat on the floor, close
        look((LX + 2.2, LY - 3.4, 1.4), (LX, LY - 1.6, 0.4), 28)


def s03_wemby(t):
    hide_extras(); bench(skip=(wemby, luka)); lay(luka, -5.5, -4.0, 30, ex="stern")
    GX, GY = 6.2, RIM.y
    dunk = B["wemby_dunk"]; gb = B["wemby_blow"]
    if t < dunk - 0.9:                      # Wemby gathers at the elbow
        wemby.set_face("determined")
        ph = (t * 1.4) % 1
        wemby.pose(1.6, 7.0, -10, crouch=0.08, armR=(30, 18), elR=40 + 30 * math.sin(ph * TAU), armL=(15, 22), elL=40)
        h = wemby.hand_world("R"); place_ball((h.x, h.y + 0.06, 0.12 + (h.z - 0.12) * abs(math.cos(ph * math.pi)) ** 0.6))
    elif t < gb:                            # two steps and he RISES: arms up, hanging on the rim
        u = ease(clamp((t - (dunk - 0.9)) / 0.9))
        wemby.set_face("determined")
        x, y = lerp(1.6, 0.15, u), lerp(7.0, RIM.y - 0.55, u)
        z = 1.1 * math.sin(math.pi * clamp(u * 1.0)) if u < 1 else 0.6
        legs = dict(legL=-20 * u, knL=30 * u) if u > 0.6 else run_cycle(t, 9, 30)
        wemby.pose(x, y, 0, z=z, armL=(0, 170 * u), armR=(0, 170 * u), elL=10, elR=10, **legs)
        place_ball((RIM.x, RIM.y - 0.1, RIM.z - 0.4 - 2.5 * clamp((t - dunk) / 0.4)) if t > dunk else (x, y + 0.2, 1.4 + 2.0 * u))
    else:                                   # full throttle: flapping off the rim like a tube man
        tube_man(t, wob=min(1.0, (t - gb) * 3))
        place_ball((0.6 + 0.2 * (t - gb), RIM.y - 1.5, 0.12))
    if t > gb - 0.2:
        gary_blow(t, GX, GY, -90, "hyped", aim_up=25, length=10)
    else:
        gary_idle(t, GX, GY, -90, "smug")
    if t < dunk - 0.9:
        look((5.5, 3.5, 2.0), (1.0, 8.5, 2.2), 26)
    elif t < gb:
        look((3.0, 7.0, 2.2), (0.2, RIM.y, 2.8), 24)
    else:                                   # side-on: Gary right, Wemby flapping left off the rim
        look((-0.6, RIM.y - 4.2, 3.0), (-1.1, RIM.y, 3.0), 24)


def s04_jokic(t):
    hide_extras(); bench(skip=(jokic, luka, wemby)); lay(luka, -5.5, -4.0, 30, ex="stern")
    stand(wemby, -6.4, 7.5, 90, "scared", lean=10)
    GX, GY = 0.0, 12.75
    w0 = B["jokic_in"]; lay_t = B["jokic_layup"]
    u = clamp((t - w0) / max(0.1, lay_t - w0))
    jx, jy = lerp(0.2, 0.15, u), lerp(1.0, 10.6, u)
    if t < lay_t:                           # strolling straight into 200 mph air, unbothered
        jokic.set_face("bored")
        jokic.pose(jx, jy, 0, lean=8, armR=(30, 15), elR=60, armL=(20, 20), elL=40, head=5, **run_cycle(t, 3.2, 18))
        h = jokic.hand_world("R"); place_ball((h.x, h.y + 0.1, h.z + 0.05))
    else:                                   # lays it in. no jump. barely.
        v = clamp((t - lay_t) / 0.6)
        jokic.set_face("smug" if t > lay_t + 0.8 else "bored")
        jokic.pose(jx, jy, 0, armR=(lerp(90, 165, v), 8), elR=lerp(60, 10, v), armL=(20, 20), elL=40)
        p0 = Vector((jx, jy + 0.3, 2.3))
        bv = clamp((t - lay_t - 0.3) / 0.6)
        p = WD.ball_arc(p0, Vector(RIM), bv, 0.6) if bv < 1 else Vector((RIM.x, RIM.y, RIM.z - 0.3 - 2.6 * clamp((t - lay_t - 0.9) / 0.5)))
        place_ball(p.to_tuple())
    shook = t > lay_t + 0.6
    if not shook:
        gary_blow(t, GX, GY, 180, "determined", aim_up=0, length=12)
    else:
        gary_idle(t, GX + 0.6, GY, 200, "shocked")
    if t < w0 + 1.6:                        # low in front of Jokic: wind howling past, he just walks
        look((jx + 0.4, jy + 3.2, 1.5), (jx, jy, 1.6), 30)
    elif t < lay_t:
        look((5.0, jy - 1.0, 2.0), (0.2, jy + 0.6, 1.6), 26)
    else:
        look((4.2, RIM.y - 5.5, 2.2), (0.3, RIM.y - 1.0, 2.2), 26)


SEATS = [(-5.0, 19.8, 1.6), (-2.0, 21.6, 2.6), (1.0, 23.4, 3.6), (4.0, 22.5, 3.1), (6.5, 24.3, 4.1)]


def s05_dual(t):
    hide_extras(); place_ball((0, 0, -50), False)
    GX, GY = 0.0, 3.0
    pull = B["dual_pull"]; go = B["dual_blow"]
    TUBE2.scale = (1, 1, 1) if t > pull else (0, 0, 0)
    lineup = [(sga, (-2.4, 7.5)), (ant, (-0.8, 7.8)), (luka, (0.8, 7.6)), (wemby, (2.4, 7.9)), (jokic, (0.0, 9.2))]
    for i, (p, (x, y)) in enumerate(lineup):
        t0 = go + 0.25 * i
        if not fly(p, t, t0, (x, y, 0.0), SEATS[i], dur=1.5, spin=1 if i % 2 else -1):
            stand(p, x, y, 180, "scared" if t > pull else "shocked")
    if t < pull:
        gary_idle(t, GX, GY, 0, "stern")
        a = clamp((t - (pull - 1.0)) / 1.0)     # reaching behind his back
        gary.pose(GX, GY, 0, armL=(lerp(-5, -60, a), 20), elL=lerp(20, 60, a), armR=(35, 8), elR=40)
    else:
        gary_blow(t, GX, GY, 0, "hyped", aim_up=12 if t > go else 0, on=t > go, dual=True, length=26)
    if t < pull + 0.6:                          # tight: the second blower comes out
        look((GX + 1.6, GY + 2.2, 1.6), (GX, GY, 1.3), 30)
    elif t < go:                                # low in front: both tubes pointed down the barrel. DUAL WIELDING
        look((GX + 1.1, GY + 3.2, 0.9), (GX, GY, 1.4), 26)
    elif t < go + 2.6:                          # wide from the side: five All-Stars sailing into the upper deck
        look((8.8, 1.5, 5.0), (0, 15, 3.0), 22)
    else:                                       # ...and there they sit, in the cheap seats
        look((3.0, 9.0, 3.2), (0.5, 22.0, 3.0), 26)


def s06_end(t):
    hide_extras(); place_ball((0, 0, -50), False)
    for p, st in zip((sga, ant, luka, wemby, jokic), SEATS):
        fly(p, 999, 0, st, st, dur=1, ex="shocked")
    GX, GY = 0.0, 1.0
    off = B["trophy_off"]
    if t < off:
        gary.set_face("hyped")
        b = 0.1 * abs(math.sin(t * 5))
        gary.pose(GX, GY, 180, z=0.0, armL=(0, 150), elL=10, armR=(35, 8), elR=40, head=-10)
        h = gary.hand_world("L"); trophy.location = (h.x, h.y, h.z - 0.05)
        winds_off(t)
    else:
        gary_blow(t, GX, GY, 0, "smug", aim_up=20, length=14)
        u = clamp((t - off) / 1.6)
        trophy.location = (GX + 0.4 - 1.5 * u, GY + 2.0 + 14 * u, 1.4 + 7 * math.sin(math.pi * u * 0.7))
        trophy.rotation_euler = (u * 9, u * 5, 0)
    if t < off:
        u = ease(clamp((t - B["final"]) / 3.0))
        look(vlerp((0.4, GY - 2.8, 1.5), (0.5, GY - 3.6, 1.7), u), (GX, GY, 1.6), 34)
    else:                                   # from behind Gary: the trophy sails off into the crowd
        look((1.2, GY - 3.2, 2.0), (GX - 0.6, GY + 5.0, 3.0), 26)


SHOTS = [
    ("s01_hook", 0.0, B["s02"], s01_hook, False),
    ("s02_luka", B["s02"], B["s03"], s02_luka, False),
    ("s03_wemby", B["s03"], B["s04"], s03_wemby, False),
    ("s04_jokic", B["s04"], B["s05"], s04_jokic, False),
    ("s05_dual", B["s05"], B["s06"], s05_dual, False),
    ("s06_end", B["s06"], DUR, s06_end, False),
]

if os.environ.get("DBG"):   # DBG=name:angle:dist:height:lens -> orbit camera on one character
    _who, _a, _d, _h, _l = os.environ["DBG"].split(":")
    def _dbg(fn):
        def g(t):
            fn(t); WD.settle()
            c = globals()[_who].root.location; a = math.radians(float(_a))
            look((c.x + float(_d) * math.sin(a), c.y + float(_d) * math.cos(a), float(_h)), (c.x, c.y, max(1.1, c.z + 0.6)), float(_l))
        return g
    SHOTS = [(n, a, b, _dbg(fn), st) for n, a, b, fn, st in SHOTS]

if __name__ == "__main__":
    run(SHOTS, DUR)
