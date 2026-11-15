"""Ep13: What if Mahomes' offensive line was five golden retrievers?  Field set, Goof cast, kit/dog.py, the goose ref.
Beat times live in beats.json (timed to words.json).  python3 scene.py chunk|multi|times|plan ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="field")
from goof import *
from field import *
from goose import goose_template, hero_goose, waddle
from dog import Dog, pee_stream
import world as WD
from mathutils import Matrix
TAU = 2 * math.pi

TM = json.load(open(os.path.join(HERE, "timing.json")))
DUR = TM[-1]["end"] + 0.35
B = json.load(open(os.path.join(HERE, "beats.json")))
RED, GOLD_, WHT, BLUE = (0.8, 0.05, 0.1), (0.98, 0.75, 0.1), (0.97, 0.97, 0.97), (0.0, 0.2, 0.58)
build_field(endzone=(0.75, 0.05, 0.1), crowd_cols=[RED, GOLD_, WHT, RED, BLUE, (0.2, 0.2, 0.22)])
LOS = 0.0
YB = GL + EZ
CHIEFS = dict(football=True, helmet=RED, helmet_stripe=WHT, jersey=RED, trim=GOLD_, shorts=WHT, socks=RED, shoes=WHT)
BILLS = dict(football=True, helmet=WHT, helmet_stripe=RED, jersey=BLUE, trim=RED, shorts=WHT, socks=BLUE, shoes=WHT)
PF = ("determined", "shocked", "scared", "sad", "hyped", "smug", "stern")
mahomes = Goof("mahomes", 1.9, dict(CHIEFS, number=15), dict(skin=(0.72, 0.5, 0.36), build=1.15), faces=PF)
kelce = Goof("kelce", 1.95, dict(CHIEFS, number=87), dict(skin=(0.95, 0.8, 0.68), build=1.3), faces=PF)
kicker = Goof("kicker", 1.85, dict(CHIEFS, number=7), dict(skin=(0.95, 0.8, 0.68), build=1.0), faces=PF)
BD = [Goof(f"bd{i}", 1.95, dict(BILLS, number=n), dict(skin=s, build=1.5), faces=PF)
      for i, (n, s) in enumerate([(91, (0.45, 0.3, 0.2)), (95, (0.9, 0.73, 0.6)), (58, (0.36, 0.24, 0.16)), (23, (0.6, 0.42, 0.3))])]
fan = Goof("fan", 1.8, dict(jersey=RED, trim=GOLD_, number=69, sleeves=True, shorts=(0.25, 0.25, 0.3)),
           dict(skin=(0.93, 0.76, 0.64), build=1.6, hair=(0.4, 0.25, 0.1), beard=(0.4, 0.25, 0.1), beard_style="full"), faces=("hyped", "shocked"))
PEOPLE = [mahomes, kelce, kicker, fan] + BD
COATS = [(0.82, 0.52, 0.18), (0.88, 0.62, 0.28), (0.72, 0.45, 0.15), (0.9, 0.7, 0.38), (0.78, 0.5, 0.22)]
COLLARS = [(0.8, 0.1, 0.12), (0.1, 0.4, 0.85), (0.1, 0.7, 0.3), (0.95, 0.7, 0.1), (0.7, 0.2, 0.8)]
DOGS = [Dog(f"dog{i}", 1.05, COATS[i], COLLARS[i]) for i in range(5)]
make_football()
REFT = goose_template("refgoose_tpl", ref=True)
REF = hero_goose(REFT, "ref_goose")
FLAG = cube((0.16, 0.16, 0.04), (0, 0, -50), smat("flag", (1.0, 0.85, 0.05), "slab"))
PEE = smat("pee", (1.0, 0.86, 0.15), "slab")
drops = [sphere(0.025, (0, 0, -50), PEE, None, seg=6) for _ in range(16)]
DROOL = smat("drool", (0.85, 0.95, 1.0), "slab", gloss=True)
drool = [sphere(0.022, (0, 0, -50), DROOL, None, seg=6) for _ in range(8)]
helmet_prop = sphere(1.0, (0, -300, 0), smat("helmprop", RED, "slab"), None, seg=10); helmet_prop.scale = (0.17, 0.2, 0.15)


# ---------------------------------------------------------------- 500 retrievers: stamped from posed dogs into 4 pack meshes
def build_packs():
    tp = [Dog(f"tpl{i}", 1.0, COATS[i % 5], COLLARS[i % 5]) for i in range(5)]
    for i, d in enumerate(tp):
        d.trot(i * 0.21, 0, 0, 0, 1.0)
    bpy.context.view_layer.update()
    parts = [d.parts_for_merge() for d in tp]
    random.seed(13)
    spots = []
    while len(spots) < 500:
        x = random.uniform(-HW * 0.95, HW * 0.95); y = random.uniform(-36, 30)
        if all((x - a) ** 2 + (y - b) ** 2 > 0.95 ** 2 for a, b in spots[-60:]):
            spots.append((x, y))
    groups = ([], [], [], [])
    for j, (x, y) in enumerate(spots):
        M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(-math.radians(random.uniform(-35, 35)), 4, "Z") @ Matrix.Scale(random.uniform(0.9, 1.1), 4)
        groups[j % 4].extend((o, M @ rel) for o, rel in parts[j % 5])
    packs = [FD.merge_instances(f"pack{k}", g) for k, g in enumerate(groups)]
    for d in tp:
        for o in list(d.root.children_recursive) + [d.root]:
            bpy.data.objects.remove(o)
    for p in packs:
        p.location = (0, 0, -60)
    return packs


import field as FD
PACKS = build_packs()
build_crowd_field(rows=10, density=float(os.environ.get("CROWD", "0.55")))


def packs(t, t0=None):
    """they pour in from the end zone behind and sweep up the field"""
    for k, p in enumerate(PACKS):
        if t0 is None:
            p.location = (0, 0, -60); continue
        u = ease(clamp((t - t0 - 0.25 * k) / 2.8))
        p.location = (0, lerp(-70, 0, u), 0.03 * abs(math.sin(t * 10 + k)))


# ---------------------------------------------------------------- helpers
def park(*objs):
    for o in objs:
        if isinstance(o, Goof):
            o.root.location = (0, -300, 0); o.root.rotation_euler = (0, 0, 0)
        elif isinstance(o, Dog):
            o.root.location = (0, -300, 0)
        else:
            o.location = (0, -300, -50)


def reset(t):
    park(*PEOPLE, *DOGS, REF, FLAG, *drops, *drool, helmet_prop)
    packs(t, None)
    place_ball((0, 0, -50), False)


def stand(p, x, y, face, ex="determined", **kw):
    p.root.rotation_euler = (0, 0, 0)
    p.set_face(ex); p.pose(x, y, face, **kw)


def stance(p, x, y, face, ex="determined"):
    p.set_face(ex)
    p.pose(x, y, face, crouch=0.25, lean=35, armL=(60, 10), armR=(30, 10), elL=20, elR=20, knL=45, knR=45, legL=-30, legR=-30)


def folded(p, x, y, face=0.0, ex="sad"):
    """folded like a lawn chair: flat on his back, legs straight up over him"""
    p.set_face(ex)
    p.pose(0, 0, 0, z=0.0015, armL=(0, 100), armR=(0, 100), elL=20, elR=20, legL=-95, legR=-100, knL=5, knR=5)
    p.root.rotation_euler = (math.pi / 2, 0, -math.radians(face))
    p.root.location = (x, y, 0.16)


DOGX = [-2.4, -1.2, 0.0, 1.2, 2.4]


def oline(t, sitting=True):
    """five good boys in a line where the O-line should be"""
    for i, d in enumerate(DOGS):
        if sitting:
            d.sit(t + i * 0.3, DOGX[i], LOS - 0.7, 0)
        else:
            d.stand(t + i * 0.3, DOGX[i], LOS - 0.7, 0)


def mahomes_throw(t, x, y, rel, aim):
    c = ease(clamp((t - (rel - 0.5)) / 0.32)); w = ease(clamp((t - (rel - 0.16)) / 0.16)); f = ease(clamp((t - rel) / 0.3))
    armR = (lerp(lerp(lerp(40, 90, c), 140, w), 50, f), lerp(lerp(15, 0, c), -30, f))
    elR = lerp(lerp(lerp(60, 100, c), 15, w), 15, f); twR = lerp(lerp(lerp(0, -120, c), -10, w), 0, f)
    armL = (lerp(lerp(40, 95, c), 35, f), lerp(20, 30, f)); elL = lerp(lerp(60, 15, c), 50, f)
    face = lerp(lerp(lerp(0, aim + 45, c), aim, w), aim - 15, f)
    mahomes.set_face("determined")
    mahomes.pose(x, y, face, crouch=0.05, armL=armL, armR=armR, elL=elL, elR=elR, twR=twR, lean=lerp(lerp(0, -8, c), 18, f),
                 legL=-25 * c, knL=12 * c, legR=16 * c)
    return mahomes.hand_world("R")


def mouth_of(d):
    bpy.context.view_layer.update()
    return d.neck.matrix_world @ Vector((0, 0.43 * d.s, 0.06 * d.s))


# ---------------------------------------------------------------- shots
def s01_hook(t):
    reset(t)
    oline(t, sitting=t < B["vibes"] or t > B["chiefs"])
    if B["vibes"] <= t < B["bladder"]:     # just vibes: everybody wagging, tongues out, heads tilting
        for i, d in enumerate(DOGS):
            d.pose(DOGX[i], LOS - 0.7, 0, head=(10, 25 * math.sin(t * 2 + i)), tail=50 * math.sin(t * 15 + i))
    if B["bladder"] <= t < B["chiefs"]:    # zero bladder control: one of them is already sniffing out a spot
        DOGS[2].sniff(t, DOGX[2], LOS - 0.9, 30)
    stand(mahomes, 0, LOS - 4.5, 0, "determined" if t < B["helmets"] else "shocked", armR=(25, 15), elR=100)
    h = mahomes.hand_world("R"); place_ball((h.x, h.y + 0.08, h.z + 0.04)); spiral(0, (0, 1, 0.3))
    stand(kelce, 3.8, LOS - 0.9, 0, "determined", crouch=0.15, lean=20)
    if t >= B["chiefs"]:                   # the defense only shows up for the wide "Chiefs ball" shot
        for i, d in enumerate(BD):
            stance(d, -1.8 + 1.2 * i, LOS + 0.8, 180, "smug")
    if t >= B["helmets"]:
        helmet_prop.location = (DOGX[1] + 0.45, LOS - 0.4, 0.15)
    if t < B["training"]:                  # five golden retrievers on the line: low behind the QB, slow push
        u = ease(t / B["training"])
        look(vlerp((4.2, LOS + 4.2, 1.4), (2.6, LOS + 2.6, 0.9), u), (0, LOS - 1.5, 0.6), 24)
    elif t < B["helmets"]:                 # no training: tongue out
        look((DOGX[3] + 0.5, LOS + 0.9, 0.75), (DOGX[3], LOS - 0.65, 0.7), 30)
    elif t < B["vibes"]:                   # no helmets: the helmet just sitting there
        look((DOGX[1] + 1.4, LOS + 1.4, 0.8), (DOGX[1] + 0.2, LOS - 0.5, 0.45), 28)
    elif t < B["bladder"]:                 # just vibes: dolly along the line from the front
        u = (t - B["vibes"]) / (B["bladder"] - B["vibes"])
        look((lerp(-3.4, 3.4, u), LOS + 1.9, 0.8), (lerp(-3.4, 3.4, u), LOS - 0.7, 0.55), 26)
    elif t < B["chiefs"]:                  # zero bladder control
        look((DOGX[2] - 0.7, LOS - 2.7, 0.8), (DOGX[2], LOS - 0.9, 0.35), 28)
    else:                                  # Chiefs ball
        look((0.6, LOS - 11, 2.4), (0, LOS + 3, 1.0), 26)


def s02_snap(t):
    reset(t)
    sn, nb, sf, df, fo = B["snap"], B["noblock"], B["sniff"], B["defense"], B["folded"]
    # the dogs: line, then turn around, then a butt-sniffing conga circle
    if t < nb:
        oline(t, sitting=False)
    elif t < sf:
        for i, d in enumerate(DOGS):
            d.trot(t, DOGX[i] * lerp(1, 0.6, clamp((t - nb) / 1.5)), LOS - 0.7 - 1.2 * clamp((t - nb) / 1.5), 180, speed=0.5)
    else:
        cx, cy = 0.0, LOS - 2.2
        for i, d in enumerate(DOGS):
            a = (t - sf) * 0.5 + i * TAU / 5
            x, y = cx + 1.05 * math.cos(a), cy + 1.05 * math.sin(a)
            f = math.degrees(math.atan2(-math.sin(a), math.cos(a)))        # tangent: nose to the next one's rear
            d.sniff(t + i, x, y, f + 180 - 90)
    # Mahomes drops back... and the defense strolls right past the circle
    d_ = ease(clamp((t - sn) / 1.0))
    my = LOS - 1.6 - 3.0 * d_
    if t < fo:
        stand(mahomes, 0.3, my, 0, "determined" if t < nb else "scared", crouch=0.05, armR=(25, 15), elR=100)
        h = mahomes.hand_world("R"); place_ball((h.x, h.y + 0.08, h.z + 0.04)); spiral(0, (0, 1, 0.3))
    else:
        folded(mahomes, 0.3, my, 0, "sad")
        place_ball((1.3, my + 0.6, 0.15), True)
    for i, d in enumerate(BD):
        w = clamp((t - df) / (fo - df - 0.2))
        x0 = -1.8 + 1.2 * i
        x = lerp(x0, 0.3 + 0.6 * (i - 1.5), w); y = lerp(LOS + 0.8, my + 0.9, w)
        if t < df:
            stance(d, x0, LOS + 0.8, 180, "determined")
        elif t < fo:
            stand(d, x + 0.9 * (1 if x0 > 0 else -1) * math.sin(math.pi * w), y, 180, "smug", lean=5, **run_cycle(t + i, 5, 18))
        else:
            stand(d, x, y + 0.3, 180, "hyped", armL=(0, 150), armR=(0, 150), elL=10, elR=10)
    if t < nb:                             # snap: behind the line
        look((0.6, LOS - 11, 2.4), (0, LOS + 2, 1.0), 26)
    elif t < sf:                           # the dogs don't block: they turn around
        look((4.0, LOS - 1.2, 1.2), (0, LOS - 1.4, 0.5), 26)
    elif t < df:                           # sniffing each other's asses: low on the circle
        look((2.9, LOS - 0.7, 1.0), (0, LOS - 2.2, 0.4), 26)
    elif t < fo:                           # the whole defense walks right through
        look((5.0, LOS - 1.0, 1.6), (0, LOS - 2.5, 1.0), 24)
    else:                                  # folded like a lawn chair
        look((2.2, my - 2.4, 1.2), (0.3, my, 0.5), 26)


CY = LOS + 28.0                            # where the bomb comes down


def s03_fetch(t):
    reset(t)
    th, ch, ca, bk = B["throw"], B["chase"], B["catch"], B["back"]
    MX, MY = 0.0, LOS - 4.6
    aim = facing(MX, MY, 2.0, CY)
    for i, d in enumerate(BD):
        stand(d, -3 + 2 * i, LOS + 3, 180, "shocked")
    # Kelce runs the go route, loses the race
    ku = clamp((t - (B["s03"] + 0.3)) / (ca - B["s03"] - 0.3))
    kelce.set_face("determined" if t < ca else "shocked")
    kelce.pose(3.0, lerp(LOS, CY - 2.2, ku), 0 if t < ca else 180, lean=15 if ku < 1 else 0,
               **(run_cycle(t, 11, 35) if ku < 1 else {}))
    # the bomb
    if t < th + 0.4:
        h = mahomes_throw(t, MX, MY, th, aim)
        if t < th:
            place_ball((h.x, h.y + 0.08, h.z + 0.05)); spiral(0, (0.3, 1, 0.6))
    else:
        mahomes.set_face("shocked" if t > ca else "determined")
        mahomes.pose(MX, MY, aim, armL=(0, 150) if t > ca else (10, 15), armR=(0, 150) if t > ca else (50, -25), elL=20, elR=20)
    winner = DOGS[3]
    cx = 2.0
    for i, d in enumerate(DOGS):
        if t < ch:                         # still sitting on the line, watching the ball go up
            d.sit(t + i, DOGX[i], LOS - 0.7, 0, head=(35, 0))
            continue
        if t < ca:                         # all five sprint downfield
            u = ease(clamp((t - ch) / (ca - ch)))
            y = lerp(LOS - 0.7, CY - 0.3 - 0.9 * abs(i - 3), u)
            x = lerp(DOGX[i], cx + 0.7 * (i - 3), u)
            if d is winner and t > ca - 0.45:   # leaps
                v = (t - (ca - 0.45)) / 0.45
                d.pose(x, y, 0, z=0.9 * math.sin(math.pi * v), pitch=25, legs=(-60, -60, 40, 40), head=(25, 0), tail=40)
            else:
                d.trot(t + i, x, y, 0, speed=1.8)
            continue
        # caught it: trot it all the way back to Mahomes, the rest bouncing along
        u = ease(clamp((t - ca - 0.3) / (bk + 1.2 - ca)))
        tx, ty = MX + 0.9 + 0.8 * (i - 3), MY + 1.2 + (0.0 if d is winner else 0.9)
        x = lerp(cx + 0.7 * (i - 3), tx, u); y = lerp(CY - 0.3 - 0.9 * abs(i - 3), ty, u)
        if u < 1:
            d.trot(t + i, x, y, 180, speed=1.4, head=(10, 0))
        else:
            d.sit(t + i, tx, ty, 180)
    if t >= ca:                            # the ball, in the winner's mouth, then dropped at Mahomes' feet
        m = mouth_of(winner)
        if t < bk + 1.2:
            place_ball((m.x, m.y, m.z)); spiral(0, (1, 0, 0))
        else:
            place_ball((MX + 0.5, MY + 0.6, 0.15), True)
        for k, dr in enumerate(drool):     # slobber
            ph = ((t * 1.5) + k / len(drool)) % 1.0
            dr.location = (m.x + 0.05 * math.sin(k * 2), m.y + 0.03, m.z - 0.5 * ph) if t < bk + 1.2 else \
                (MX + 0.5 + 0.15 * math.sin(k), MY + 0.6 + 0.12 * math.cos(k), 0.2 + 0.25 * ph)
    elif t >= th:
        p0 = Vector((MX + 0.35, MY + 0.3, 2.25)); p1 = Vector((cx, CY, 1.1))
        p = WD.ball_arc(p0, p1, (t - th) / (ca - th), 9.0); place_ball(p.to_tuple()); spiral(t * 4, p1 - p0)
    if t < th + 0.3:                       # the bomb: in front of Mahomes
        look((MX - 2.4, MY + 2.6, 1.7), (MX + 0.5, MY, 1.5), 28)
    elif t < ca - 0.2:                     # all five dogs chase it: tracking alongside the pack
        u = ease(clamp((t - ch) / (ca - ch)))
        y = lerp(LOS - 0.7, CY - 1.0, u)
        look((9.0, y - 3.5, 2.2), (2.0, y + 2.0, 0.8), 24)
    elif t < bk:                           # they catch it before Kelce
        look((cx - 3.2, CY - 3.0, 1.4), (cx, CY - 0.4, 1.0), 26)
    elif t < B["slobber"]:                 # and bring it right back to Mahomes
        look((MX + 3.5, MY - 2.5, 1.6), (MX + 0.5, MY + 2.5, 0.8), 26)
    else:                                  # covered in slobber
        look((MX + 1.4, MY - 0.5, 0.7), (MX + 0.5, MY + 0.6, 0.25), 30)


def s04_pee(t):
    reset(t)
    wk, lf, pi_, tv, rf = B["walk"], B["lift"], B["piss"], B["tv"], B["refuse"]
    FG = GL - yd(15)                       # field goal from the 15
    for i, d in enumerate(DOGS[:4]):       # the rest of the line, sitting where they should be blocking
        d.sit(t + i, -1.8 + 1.2 * i, FG - 0.7, 0)
    stand(kicker, -0.6, FG - 7.0, 0, "determined" if t < rf else "stern",
          **({} if t < rf else dict(armL=(60, -20), armR=(60, -20), elL=110, elR=110)))
    hx = 0.0
    if t < rf:
        place_ball((hx, FG - 6.2, 0.2), True)
    else:                                  # refuses: ball tucked under his arm, shaking his head
        h = kicker.hand_world("R"); place_ball((h.x, h.y, h.z))
        kicker.neck.rotation_euler = (0, 0, math.radians(25 * math.sin(t * 7)))
    # the one dog: trots off down the end zone to the goalpost and lifts a leg on it
    d = DOGS[4]
    post = Vector((0.0, YB + 1.0, 0))
    spot = (post.x - 0.55, post.y - 0.45)
    if t < wk:
        d.sit(t, 2.4, FG - 0.7, 0)
    elif t < lf:
        u = ease(clamp((t - wk) / (lf - 0.3 - wk)))
        x, y = lerp(2.4, spot[0], u), lerp(FG - 0.7, spot[1], u)
        if u < 1:
            d.trot(t, x, y, facing(2.4, FG - 0.7, spot[0], spot[1]), speed=0.9)
        else:
            d.sniff(t, x, y, 50)
    else:
        d.pee(t, spot[0], spot[1], 50)
        if t > lf + 0.6:
            src = d.stream_from()
            pee_stream(drops, t, (src.x + 0.05, src.y + 0.05, src.z - 0.15), (post.x - 0.1, post.y, 0.35), 0.2)
    if t < wk:                             # field goal time: behind the kicker
        look((0.4, FG - 13.0, 2.0), (0, FG + 4, 1.5), 24)
    elif t < lf:                           # one dog walks over to the goalpost
        look((4.5, YB - 6.0, 2.2), (spot[0], spot[1] - 1.5, 0.8), 24)
    elif t < tv:                           # lifts his leg. pissing on the goalpost.
        look((spot[0] + 1.9, spot[1] - 1.6, 0.85), (spot[0] + 0.2, spot[1] + 0.3, 0.55), 28)
    elif t < rf:                           # on national television: the broadcast angle, high and wide
        look((9.5, YB - 14.0, 7.5), (0, YB - 1.0, 1.5), 24)
    else:                                  # the kicker refuses to go near it
        look((-0.2, FG - 4.6, 1.6), (-0.6, FG - 7.0, 1.6), 30)


def s05_goose(t):
    reset(t)
    gx, gy = 1.2, LOS + 3.0
    u = ease(clamp((t - B["s05"]) / 1.6))
    x, y = lerp(6.5, gx, u), lerp(gy + 3, gy, u)
    humping = t > B["hump"]
    honk = (humping and (t * 2.5) % 1 < 0.4) or (B["fifteen"] < t < B["fifteen"] + 1.0)
    waddle(REF, t, x, y, facing(x, y, 0, LOS - 3) if u < 1 else 200, speed=0.5 if u < 1 else 0.15, s=1.45, honk=honk)
    stand(mahomes, -0.8, LOS - 3.0, 330 if t < B["goose"] else 20, "shocked" if t < B["hump"] else "scared")
    stand(kelce, -2.4, LOS - 1.8, 30, "shocked")
    for i, d in enumerate(DOGS):
        if i == 1 and humping:             # goes for the goose's leg
            f = facing(gx - 0.55, gy - 0.25, gx, gy)
            d.humping(t, gx - 0.6, gy - 0.3, f)
        elif i == 1:
            d.trot(t, lerp(-1.0, gx - 0.6, clamp((t - B["goose"]) / 1.4)), lerp(LOS - 1.0, gy - 0.3, clamp((t - B["goose"]) / 1.4)),
                   facing(-1.0, LOS - 1.0, gx, gy), speed=0.8)
        else:
            d.sit(t + i, -5.6 + 1.1 * i, LOS - 1.0, 40)
    if t > B["flag"]:                      # the flag flies out of nowhere
        v = clamp((t - B["flag"]) / 0.7)
        FLAG.location = WD.ball_arc(Vector((gx + 0.3, gy, 1.3)), Vector((gx - 1.3, gy - 1.6, 0.03)), v, 1.2).to_tuple()
        FLAG.rotation_euler = (v * 12, v * 8, 0)
    if t < B["ohno"]:                      # whistle: wide
        look((6.0, LOS - 6.0, 2.6), (1.0, gy, 1.0), 24)
    elif t < B["goose"]:                   # oh no: Mahomes
        look((0.3, LOS - 1.7, 1.75), (-0.8, LOS - 3.0, 1.65), 30)
    elif t < B["hump"]:                    # the goose ref is back: slow push
        v = ease((t - B["goose"]) / (B["hump"] - B["goose"]))
        look(vlerp((gx + 0.6, gy - 3.8, 1.3), (gx + 0.4, gy - 2.6, 1.3), v), (x, y, 1.2), 28)
    elif t < B["flag"]:                    # one of the dogs is humping its leg
        look((gx - 2.6, gy - 1.6, 1.0), (gx - 0.3, gy - 0.2, 0.8), 26)
    else:                                  # unnecessary humping. fifteen yards.
        look((gx + 3.2, gy - 3.4, 1.5), (gx - 0.6, gy - 0.6, 0.9), 24)


def s06_end(t):
    reset(t)
    tr, fl, cn, gb, nt = B["treat"], B["flood"], B["cancel"], B["goodboy"], B["not"]
    packs(t, fl - 0.4)
    # the idiot in the stands, front row
    FX_, FY_ = HW + 6.2, 2.0
    fan.set_face("hyped")
    fan.pose(FX_, FY_, -90, z=0.5, armL=(110, 15), armR=(110, 15), elL=120, elR=120, lean=10)
    # Mahomes ends up flat under a pile of dogs
    if t < cn:
        stand(mahomes, 0, 0, 0, "shocked" if t > fl else "determined")
    else:
        folded(mahomes, 0, 0, 0, "sad")
    for i, d in enumerate(DOGS):
        a = i * TAU / 5
        if t < cn:
            d.trot(t + i, 1.8 * math.cos(a + t), 1.8 * math.sin(a + t), math.degrees(-a - t), speed=1.2)
        elif t < gb:                       # dogpile on Mahomes
            d.pose(0.5 * math.cos(a), 0.6 + 0.5 * math.sin(a), math.degrees(a), z=0.25 + 0.1 * i, pitch=10, head=(15, 0), tail=40 * math.sin(t * 14 + i))
        else:                              # every dog was a good boy: sitting proud around him
            d.sit(t + i, 1.6 * math.cos(a), 0.4 + 1.6 * math.sin(a), math.degrees(math.atan2(-math.cos(a), -math.sin(a))) + 180)
    place_ball((0.8, -0.6, 0.15), True)
    if t < fl:                             # some idiot in the stands yells TREAT
        look((FX_ - 5.0, FY_ - 1.2, 2.0), (FX_, FY_, 1.9), 30)
    elif t < cn:                           # five hundred golden retrievers flood the field: high and wide
        look((-HW + 3, -46.0, 14.0), (0, -8.0, 0.0), 24)
    elif t < nt:                           # game cancelled. every dog was a good boy.
        look((3.0, -4.5, 1.8), (0, 0.3, 0.6), 24)
    else:                                  # Mahomes was not
        look((0.5, -2.8, 2.5), (0.0, 0.3, 0.3), 30)


SHOTS = [
    ("s01_hook", 0.0, B["s02"], s01_hook, False),
    ("s02_snap", B["s02"], B["s03"], s02_snap, False),
    ("s03_fetch", B["s03"], B["s04"], s03_fetch, False),
    ("s04_pee", B["s04"], B["s05"], s04_pee, False),
    ("s05_goose", B["s05"], B["s06"], s05_goose, False),
    ("s06_end", B["s06"], DUR, s06_end, False),
]

if __name__ == "__main__":
    run(SHOTS, DUR)
