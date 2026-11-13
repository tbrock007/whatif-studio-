"""Ep5: What if your commute had boss fights?  Kevin vs the Red Light, the Merge, One Cone and the Prius.
Shots run on the voice timeline (timing.json, before edit.json speeds it up).
python3 scene.py chunk <shot> <f0> <f1> <scale> | multi s:a:b,... <scale> | times t1,t2 <scale> | plan"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="street")
from goof import *
from street import *
import world as WD
TAU = 2 * math.pi

TM = json.load(open(os.path.join(HERE, "timing.json")))
DUR = TM[-1]["end"] + 0.35
build_street()

# ---------------------------------------------------------------- cast
kev = Goof("kevin", 1.75, dict(jersey=(0.96, 0.96, 0.98), sleeves=True, pants=(0.12, 0.14, 0.22), shoes=(0.25, 0.15, 0.08), socks=(0.1, 0.1, 0.12)),
           dict(skin=(0.93, 0.76, 0.62), hair=(0.35, 0.22, 0.12), hair_style="short", glasses=True),
           faces=("scared", "stern", "shocked", "sad", "flop", "neutral", "hyped"))
TIE = smat("tie", (0.75, 0.08, 0.1), "slab")
tie = cube((0.07 * kev.s, 0.03, 0.3 * kev.s), (0, 0.16 * kev.s, 0.12 * kev.s), TIE, kev.torso)
STAINS = [cube((0.07, 0.17 * kev.s, 0.2 * kev.s), (sx * 0.2 * kev.s, 0.03, 0.2 * kev.s), smat("sweat", (0.42, 0.44, 0.38), "slab"), kev.torso) for sx in (-1, 1)]
for _s in STAINS:
    _s.hide_render = True
PHONE = (0.09, 0.025, 0.17)
phone = cube(PHONE, (0, 0, -0.06), smat("phone", (0.05, 0.05, 0.06), "slab"), kev.limbs["R"]["hand"])
phone.scale = (0, 0, 0)
cube((2.4, 0.15, 2.8), (22.0, OFFICE_Y - 3.05, 1.4), smat("door", (0.1, 0.13, 0.18), "slab", gloss=True))
bro = Goof("bro", 1.8, dict(jersey=(0.12, 0.12, 0.14), sleeves=False, shorts=(0.4, 0.42, 0.3)),
           dict(skin=(0.86, 0.62, 0.45), hair=(0.15, 0.1, 0.06), hair_style="buzz", shades=True, beard=(0.15, 0.1, 0.06), beard_style="goatee", build=1.45),
           faces=("smug", "stare"))
gramps = Goof("gramps", 1.4, dict(jersey=(0.55, 0.45, 0.32), sleeves=True, pants=(0.4, 0.38, 0.35)),
              dict(skin=(0.95, 0.8, 0.7), hair=(0.85, 0.85, 0.85), hair_style="short", glasses=True), faces=("bored", "neutral"))

kcar = Car("kcar", "sedan", (0.78, 0.6, 0.3), roof=False); wheel(kcar)
truck = Car("truck", "truck", (0.07, 0.07, 0.08)); wheel(truck)
prius = Car("prius", "hybrid", (0.72, 0.74, 0.77)); wheel(prius)
gogo = Car("gogo", "sedan", (0.15, 0.4, 0.85), tint=True)
POOL = []
TCOL = [(0.75, 0.1, 0.1), (0.9, 0.9, 0.92), (0.2, 0.22, 0.25), (0.15, 0.35, 0.2), (0.55, 0.57, 0.6), (0.85, 0.75, 0.55), (0.1, 0.2, 0.45), (0.95, 0.95, 0.95)]
for i in range(22):
    POOL.append(Car(f"tc{i}", random.choice(["sedan", "sedan", "suv", "suv", "hybrid"]), TCOL[i % len(TCOL)], tint=True))
cone = traffic_cone((4.1, CONE_Y, 0), 1.0)
soul = ghost()
rings = honk_rings("khonk")
weed = sphere(0.45, (0, 0, -50), smat("weed", (0.6, 0.45, 0.25), "slab"), seg=6)
wf = weed.modifiers.new("w", "WIREFRAME"); wf.thickness = 0.05


def traffic(slots):
    """slots: [(x, y, face)] for the background pool; unused cars parked out of sight"""
    for i, c in enumerate(POOL):
        if i < len(slots):
            x, y, f = slots[i]; c.drive(x, y, f)
        else:
            c.drive(0, -400 - i * 8, 0)


def kev_drive(x, y, face=0.0, ex="scared", **kw):
    kcar.drive(x, y, face); seat_driver(kev, kcar, face_ex=ex, **kw)


def side_cars(t, y0, lanes=(-2.3, -5.9, -9.5), n=6, v=-14.0, seed=1):
    """oncoming southbound flow near y0"""
    out = []
    for k in range(n):
        x = lanes[k % len(lanes)]
        y = y0 + 80 - ((t * -v + k * 37 + seed * 11) % 160)
        out.append((x, y, 180))
    return out


def park_far():
    for c, p in ((truck, bro), (prius, gramps), (gogo, None)):
        c.drive(-60, -300 if c is truck else (-320 if c is prius else -340))
        if p:
            seat_driver(p, c)


def hide_soul():
    soul.scale = (0, 0, 0)


def kev_reset():
    for _s in STAINS:
        _s.hide_render = True
    phone.scale = (0, 0, 0); hide_soul(); kcar.brights(False)
    honk(rings, -9, 0, (0, 0, 0))
    weed.location = (0, 0, -50)


# ---------------------------------------------------------------- the intersection (shared by hook + red light)
KY = STOP - 3.0          # Kevin's car, first at the light in the middle lane
CROSS_STOP = 22.8         # cross street goes red ~1.7s before the fast lane's green


def intersection(t, kev_ex="scared", **kw):
    kev_drive(MID, KY, ex=kev_ex, **kw)
    q = [(MID, KY - 6.5, 0), (MID, KY - 13, 0), (MID, KY - 19.5, 0), (SLOW, KY - 0.4, 0), (SLOW, KY - 7, 0), (SLOW, KY - 13.5, 0),
         (FAST, KY - 7, 0), (FAST, KY - 13.5, 0)]
    cross = []
    for k in range(4):   # cross traffic flies through on their green, holds at the stop line while our side goes
        d = 1 if k % 2 else -1
        sflow = lambda tt: -70 + ((tt * 13 + k * 40) % 140)
        sc = sflow(t)
        if t >= CROSS_STOP and sflow(CROSS_STOP) < -14:
            sc = min(sc, -14.0 - 7 * (k // 2)) if sc > sflow(CROSS_STOP) else -14.0 - 7 * (k // 2)
        cross.append((d * sc, 2.2 * d, 90 * d))
    south = [(-2.3, 11.5, 180), (-5.9, 11.0, 180), (-9.5, 12.0, 180), (-2.3, 18.0, 180), (-5.9, 17.5, 180), (-9.5, 18.5, 180)]   # waiting at their red
    traffic(q + cross + south)


# ---------------------------------------------------------------- s01 hook
def s01(t):
    kev_reset(); set_signal("red"); park_far()
    if t < 3.3:     # morning gridlock from above, push in on Kevin
        intersection(t, "scared")
        gogo.drive(FAST, KY - 0.4)
        u = ease(t / 3.3)
        look(vlerp((-6, KY - 34, 22), (2, KY - 12, 7), u), (MID, KY + 1, 0.8), 26)
    elif t < 4.6:   # "every red light"
        intersection(t, "stern"); gogo.drive(FAST, KY - 0.4)
        look((MID + 1.2, KY + 0.5, 1.2), (MID - 0.5, STOP + 1.5, 6.0), 24)
    elif t < 5.7:   # "every merge"
        y = 240 + (t - 4.6) * 7
        kev_drive(SLOW, y, ex="stern"); truck.drive(MID, y + 0.3); seat_driver(bro, truck, face_ex="smug")
        traffic(side_cars(t, y))
        look((SLOW + 1.0, y - 10, 3.2), (MID + 1.8, y + 1, 1.2), 26)
    elif t < 8.9:   # "every dipshit in the left lane"
        y = 520 + (t - 5.7) * 9
        prius.drive(FAST, y); seat_driver(gramps, prius, face_ex="bored"); prius.blink(t)
        kev_drive(FAST, y - 8.5, ex="stern")
        traffic([(MID, y + 10 + (t - 5.7) * 16, 0), (MID, y - 30 + (t - 5.7) * 16, 0)] + side_cars(t, y))
        look((-0.4, y - 5.0, 2.4), (FAST, y - 0.5, 1.1), 28)
    else:           # meet Kevin. already late.
        intersection(t, "scared", armL=(95, 25), elL=110, hands=(70, 10))   # checks his watch
        gogo.drive(FAST, KY - 0.4)
        sx, sy, sz = kcar.seat
        u = ease((t - 8.9) / 2.6)
        look(vlerp((MID - 1.7, KY + 2.6, 1.75), (MID - 1.5, KY + 2.0, 1.65), u), (MID + sx, KY + sy, 1.35), 30)


# ---------------------------------------------------------------- s02 the red light
GREEN_T, RED_AGAIN = 24.5, 27.5


def s02(t):
    kev_reset(); park_far()
    gy = KY - 0.4
    if GREEN_T <= t < RED_AGAIN:
        set_signal("red", (MID, SLOW)); set_signal("green", (FAST,))
    else:
        set_signal("red")
    # the lucky blue car in the fast lane goes on its green
    gv = max(0.0, t - GREEN_T - 0.3)
    gogo.drive(FAST, gy + 6 * gv * gv if gv < 1.5 else gy + 13.5 + 12 * (gv - 1.5))
    ex = "stern"; kw = {}
    if t < 13.5:            # boss intro: crawl up the pole to the red light
        intersection(t, "stern")
        u = ease((t - 11.5) / 2.0)
        look(vlerp((MID + 0.8, STOP - 0.3, 0.6), (MID + 0.4, STOP + 0.2, 2.2), u), (MID, STOP + 1.3, 6.2), 22)
        return
    if t < 15.5:            # "health bar? infinite."  slow orbit on the light
        intersection(t, "stern")
        a = (t - 13.5) * 0.25
        look((MID + 3 * math.sin(a), STOP - 4 + 1.0 * math.cos(a), 4.0), (MID, STOP + 1.3, 6.0), 26)
        return
    if t < 17.5:            # Kevin honks. nothing.
        honking = 15.6 <= t < 16.3
        intersection(t, "stern", armR=(55, -12) if honking else None, elR=15 if honking else 40)
        sx, sy, sz = kcar.seat
        honk(rings, t, 15.65, (MID, KY + 2.6, 1.0), (0, 1, 0.35))
        look((MID + 1.9, KY + 6.4, 1.5), (MID, KY + 0.5, 1.3), 26)
        return
    if t < 20.3:            # flashes his brights. nothing.
        on = (17.75 < t < 18.15) or (18.4 < t < 18.8)
        kcar.brights(on)
        intersection(t, "stern")
        look((MID - 1.6, KY - 5.5, 3.0), (MID + 0.5, STOP + 1, 3.2), 22)
        return
    if t < 24.4:            # standing up in the convertible screaming COME ON
        intersection(t, "stern")
        p = kcar.root.location + Vector(kcar.seat)
        sh = math.sin(t * 22) * 12
        kev.set_face("shocked" if (t * 2) % 1 < 0.5 else "stern")
        kev.pose(p.x, p.y + 0.1, 0, z=p.z, armL=(0, 150 + sh), armR=(0, 150 - sh), elL=15, elR=15, lean=-10 + sh * 0.3, head=-15)
        u = ease((t - 20.3) / 4.1)
        look(vlerp((MID + 0.9, KY + 4.2, 1.3), (MID + 0.5, KY + 3.2, 1.5), u), (p.x, p.y, 1.9), 24)
        return
    if t < RED_AGAIN + 0.2:  # it turns green... for one car.
        intersection(t, "shocked", head=-30)
        look((MID + 4, KY - 9, 5.5), (FAST + 1.0, gy + 7, 1.2), 24)
        return
    # not Kevin.  head on the wheel
    sx, sy, sz = kcar.seat
    intersection(t, "flop", lean=35, head=20, hands=(40, 10))
    look((MID - 2.4, KY + 1.6, 1.5), (MID + sx, KY + sy, 1.2), 30)


# ---------------------------------------------------------------- s03 the merge
def _merge_speed(t):
    if t < 35.8:
        return 7.0
    if t < 38.3:
        return 12.0          # Kevin speeds up. he speeds up.
    if t < 41.0:
        return 2.5           # Kevin slows down. HE SLOWS DOWN.
    if t < 42.0:
        return 7.0
    return max(0.0, 7.0 - (t - 42.0) * 2.6)


_MT = {}
def merge_y(t):
    """Kevin's y in the merge, integrated from the speed profile (cached)"""
    if not _MT:
        y, tt = 170.0, 29.5
        while tt < 46:
            _MT[round(tt, 2)] = y; y += _merge_speed(tt) * 0.01; tt += 0.01
    return _MT[round(min(max(t, 29.5), 45.9), 2)]


def s03(t):
    kev_reset(); set_signal("red"); park_far()
    y = merge_y(t)
    ty = y + 0.3 if t < 42.4 else y + 0.3 + 8 * (t - 42.4) ** 1.3       # truck matches him... then leaves him at the taper
    truck.drive(MID, ty)
    seat_driver(bro, truck, face_ex="smug", armR=(60, 30), elR=60, hands=(70, 10))  # arm on the window
    ex = "stern"
    kw = {}
    if 41.7 < t < 44.6:     # LET ME IN: standing, arms out at the truck
        kcar.drive(SLOW, y)
        p = kcar.root.location + Vector(kcar.seat)
        sh = math.sin(t * 18) * 15
        kev.set_face("shocked" if t < 42.6 else "stern")
        kev.pose(p.x, p.y, -40, z=p.z, armL=(20, 105 + sh), armR=(20, 105 - sh), elL=30, elR=30, lean=8, head=-10)
    else:
        kev_drive(SLOW, y, ex="stern" if t > 35.8 else "scared")
    traffic([(FAST, y + 22 + (t - 29) * 3, 0), (FAST, y - 25 + (t - 29) * 2, 0)] + side_cars(t, y))
    if t < 31.8:            # boss intro: low on the truck's grille / big tires
        u = ease((t - 29.6) / 2.2)
        look(vlerp((MID - 1.0, ty + 7.5, 0.5), (MID - 1.6, ty + 6.0, 0.9), u), (MID, ty + 0.5, 1.7), 20)
    elif t < 35.7:          # matching speed. exactly. on purpose. top-down side by side
        look((7.7 + 7, y - 2, 13), ((MID + SLOW) / 2, y + 0.5, 0.5), 24)
    elif t < 41.7:          # speeds up / slows down: low side tracking, both cars locked together
        look((SLOW + 9, y - 1, 4.0), ((MID + SLOW) / 2, y + 0.5, 1.2), 32)
    else:                   # HOSTAGE SITUATION, lane ending under him
        look((SLOW + 1.6, y + 5.0, 1.9), (SLOW - 0.3, y, 1.9), 26)


# ---------------------------------------------------------------- s04 one cone
def s04(t):
    kev_reset(); set_signal("red"); park_far()
    q = [(FAST, CONE_Y - 7 - 7 * k, 0) for k in range(9)] + [(MID, CONE_Y - 7 - 7 * k, 0) for k in range(9) if k != 3]
    traffic(q + side_cars(t, CONE_Y, n=5))
    kev_drive(MID, CONE_Y - 7 - 21, ex="flop" if t > 51.9 else "stern")
    if 46.9 < t < 49.4:    # tumbleweed rolls past the empty "work zone"
        u = (t - 46.9) / 2.5
        weed.location = (lerp(14, -6, u), CONE_Y + 9, 0.45 + 0.25 * abs(math.sin(u * 9)))
        weed.rotation_euler = (0, -u * 14, 0)
    if t < 45.6:           # mini boss: eye level with the cone
        u = ease((t - 44.55) / 1.05)
        look(vlerp((4.1, CONE_Y + 6, 0.3), (4.1, CONE_Y + 3.0, 0.35), u), (4.1, CONE_Y, 0.42), 26)
    elif t < 46.8:         # one cone. rise up and back
        u = ease((t - 45.6) / 1.2)
        look(vlerp((5.5, CONE_Y + 4, 1.0), (8, CONE_Y + 12, 4.5), u), (4.1, CONE_Y, 0.3), 24)
    elif t < 49.4:         # nobody's working. no construction.
        look((4.6, CONE_Y - 2.5, 1.8), (4.1, CONE_Y + 40, 0.5), 24)
    elif t < 51.9:         # been there since 2019. slow creep, just the cone
        u = (t - 49.4) / 2.5
        look((4.1 + 0.6, CONE_Y + 2.2 - 0.6 * u, 0.6), (4.1, CONE_Y, 0.4), 34)
    else:                  # closes TWO WHOLE LANES: huge pull-back over the jam
        u = ease((t - 51.9) / 3.5)
        look(vlerp((14, CONE_Y + 14, 8), (24, CONE_Y + 30, 34), u), (4.1, CONE_Y - 25, 0), 24)


# ---------------------------------------------------------------- s05 the prius
PV = 9.0
def s05(t):
    kev_reset(); set_signal("red"); park_far()
    y = 470 + (t - 55.45) * PV
    prius.drive(FAST, y)
    seat_driver(gramps, prius, face_ex="bored", hands=(80, 5), elL=60, elR=60)
    blinking = t > 68.2
    prius.blink(t, blinking)
    ky = y - 8.0
    hon = 62.75 <= t < 63.75; bri = 65.5 <= t < 67.3
    crit = t >= 72.4
    if t >= 73.5:          # soul leaves the body
        u = clamp((t - 73.5) / 3.0)
        p = kcar.root.location + Vector(kcar.seat)
        s_ = 0.9 * ease(clamp(u * 3))
        soul.scale = (s_, s_, s_)
        soul.location = (FAST - 0.4 + 0.3 * math.sin(u * 8), ky - 0.2 + u * 1.0, 1.4 + u * 5.5)
        soul.rotation_euler = (0, 0, math.radians(180))
    kev_drive(FAST, ky, ex="flop" if crit else ("stern" if t > 63 else "scared"),
              armR=(55, -12) if hon else None, elR=15 if hon else 40, lean=-25 if crit else 0, head=-25 if crit else 0)
    if hon:
        honk(rings, t, 62.8, (FAST, ky + 2.6, 1.0), (0, 1, 0.1))
    kcar.brights(bri and (t * 4) % 1 < 0.7)
    passers = [(MID, y - 60 + ((t - 55.45) * 28 + 32 * k) % 160, 0) for k in range(5)]
    traffic(passers + side_cars(t, y, n=6))
    if t < 58.2:           # the final boss: low behind the Prius, creeping up on its bumper
        u = ease((t - 55.45) / 2.75)
        look(vlerp((FAST - 2.6, y - 6.5, 0.9), (FAST - 2.0, y - 4.6, 1.0), u), (FAST, y - 0.5, 1.1), 26)
    elif t < 62.65:        # silver Prius. forty-five. fast lane. side by side with the world passing on the right
        look((-0.5, y - 4, 3.0), (FAST + 1.5, y - 2, 1.0), 22)
    elif t < 64.0:         # Kevin uses HONK
        look((FAST - 1.2, ky + 5.2, 1.8), (FAST, ky + 1.0, 1.3), 24)
    elif t < 65.4:         # not very effective: gramps doesn't flinch
        sx, sy, sz = prius.seat
        look((-0.6, y + sy + 1.8, 1.0), (FAST + sx, y + sy, 1.4), 30)
    elif t < 68.1:         # Kevin uses BRIGHTS
        look((-0.4, ky - 4, 2.6), (FAST, y + 1, 1.0), 22)
    elif t < 72.4:         # the Prius uses... blinker on for six miles
        if t < 70.0:
            look((FAST - 1.6, y - 3.2, 1.0), (FAST - 0.8, y - 2.2, 0.85), 34)
        else:
            look((FAST - 6, y - 14, 4.0), (FAST, y, 1.0), 24)
    elif t < 73.5:         # critical hit: Kevin crumples
        sx, sy, sz = kcar.seat
        look((FAST - 2.6, ky + 1.8, 1.6), (FAST + sx, ky + sy, 1.3), 30)
    else:                  # his soul floats out of the convertible
        look((-0.4, ky + 4.5, 2.4), (FAST - 0.3, ky, 2.8 + 2 * clamp((t - 73.5) / 3.0)), 24)


# ---------------------------------------------------------------- s06 made it. meeting cancelled.
PARK = (22.0, OFFICE_Y - 18.0)
DOOR = (22.0, OFFICE_Y - 3.6)


def s06(t):
    kev_reset(); set_signal("red"); park_far()
    traffic([(FAST, 700 + (t - 76) * 12, 0), (MID, 680 + (t - 76) * 15, 0)] + side_cars(t, OFFICE_Y, n=4))
    if t < 78.0:           # screech into the lot
        u = ease((t - 76.7) / 1.3)
        x = lerp(MID, PARK[0], u); y = lerp(OFFICE_Y - 40, PARK[1], u)
        kev_drive(x, y, lerp(0, 50, math.sin(u * math.pi)), ex="scared")
        look((14, OFFICE_Y - 10, 6.0), (x, y, 1.0), 26)
        return
    kcar.drive(*PARK, 0)
    for _s in STAINS:
        _s.hide_render = t < 79.3
    if t < 79.4:           # jumps out and sprints for the door
        u = clamp((t - 78.0) / 1.4)
        x = lerp(PARK[0] - 1.6, DOOR[0], u); y = lerp(PARK[1] + 1, DOOR[1], u)
        kev.set_face("scared")
        kev.pose(x, y, 0, lean=18, armL=(60 * math.sin(t * 15), 25), armR=(60 * math.sin(t * 15 + 3), 25), elL=80, elR=80, **run_cycle(t, 15, 40))
        look((DOOR[0] - 5.5, DOOR[1] - 11, 2.4), (x, y + 2.5, 1.4), 26)
        return
    if t < 80.5:           # pit stains: hands on his head, panting, both pits soaked
        kev.set_face("scared")
        b = 4 * math.sin(t * 9)
        kev.pose(DOOR[0], DOOR[1], 180, armL=(0, 155), armR=(0, 155), elL=75, elR=75, lean=b, head=-8)
        look((DOOR[0] + 0.5, DOOR[1] - 2.6, 1.6), (DOOR[0], DOOR[1], 1.4), 30)
        return
    if t < 82.0:           # meeting cancelled
        phone.scale = PHONE
        kev.set_face("shocked")
        kev.pose(DOOR[0], DOOR[1], 180, armR=(150, 10), elR=110, armL=(10, 15), elL=20)
        look((DOOR[0] + 0.6, DOOR[1] - 2.3, 1.7), (DOOR[0], DOOR[1], 1.45), 30)
        return
    # it was an email.  to his knees
    phone.scale = PHONE
    u = ease(clamp((t - 82.0) / 0.6))
    kev.set_face("sad" if t < 83.6 else "flop")
    kev.pose(DOOR[0], DOOR[1], 180, crouch=0.42 * u, legL=lerp(0, -80, u), knL=lerp(0, 85, u), legR=lerp(0, 15, u), knR=lerp(0, 100, u),
             armR=(lerp(150, 20, u), 10), elR=lerp(110, 10, u), armL=(10, 15), lean=lerp(0, 30, u), head=lerp(0, 25, u))
    z = ease(clamp((t - 82.0) / 4.0))
    look((DOOR[0] + 1.2 + 1.5 * z, DOOR[1] - 3.2 - 2.5 * z, 1.3 + 1.0 * z), (DOOR[0], DOOR[1], 0.8), 28)


# ---------------------------------------------------------------- shots on the voice timeline
SHOTS = [
    ("s01_hook", 0.0, 11.5, s01, False),
    ("s02_redlight", 11.5, 29.6, s02, False),
    ("s03_merge", 29.6, 44.55, s03, False),
    ("s04_cone", 44.55, 55.45, s04, False),
    ("s05_prius", 55.45, 76.7, s05, False),
    ("s06_end", 76.7, DUR, s06, False),
]

if os.environ.get("DBG"):   # DBG=kev:angle:dist:height:lens -> orbit camera on one character (pose checks)
    _who, _a, _d, _h, _l = os.environ["DBG"].split(":")
    def _dbg(fn):
        def g(t):
            fn(t); WD.settle()
            c = globals()[_who].root.location; a = math.radians(float(_a))
            look((c.x + float(_d) * math.sin(a), c.y + float(_d) * math.cos(a), float(_h)), (c.x, c.y, c.z + 1.1), float(_l))
        return g
    SHOTS = [(n, a, b, _dbg(fn), st) for n, a, b, fn, st in SHOTS]

if __name__ == "__main__":
    run(SHOTS, DUR)
