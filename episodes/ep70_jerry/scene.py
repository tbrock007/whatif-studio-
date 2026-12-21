"""Ep70: What if every time the Cowboys lost, Jerry Jones built a bigger stadium?
No logos.  python3 scene.py chunk|multi|times|plan ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="field")
from goof import *
from field import *
import street as STR
import world as WD
from mathutils import Matrix, Euler, Vector
from blocky import blockify
import random
TAU = 2 * math.pi

TM = json.load(open(os.path.join(HERE, "timing.json"))) if os.path.exists(os.path.join(HERE, "timing.json")) else [dict(end=50.0)]
DUR = TM[-1]["end"] + 0.8
WD.CAM.data.clip_end = 4000
WD.ball.hide_render = True
for _c in WD.ball.children_recursive:
    _c.hide_render = True
WD.ball.location = (0, -3000, -500)
NAVY, SILV, WHT_, BLK = (0.04, 0.09, 0.24), (0.72, 0.75, 0.8), (0.97, 0.97, 0.97), (0.07, 0.07, 0.08)
RED_ = (0.8, 0.1, 0.1)
_before = set(bpy.data.objects)
build_field(endzone=NAVY, crowd_cols=[NAVY, SILV, WHT_, NAVY, SILV, (0.2, 0.2, 0.22)])


def merge_static(objs, name):
    objs = [o for o in objs if o.name in bpy.data.objects and o.parent is None and o.type in ("MESH", "FONT") and not o.hide_render]
    if len(objs) < 2:
        return
    for o in bpy.data.objects:
        o.select_set(False)
    with bpy.context.temp_override(selected_objects=objs, selected_editable_objects=objs, active_object=objs[0], object=objs[0]):
        bpy.ops.object.join()
    objs[0].name = name


def field_crowd(rows=10, density=0.5):
    items = []

    def fan(x, y, z):
        R = Matrix.Rotation(-math.atan2(-x, -y), 4, "Z")
        items.append((random.choice(WD._fan_body), Matrix.Translation((x, y, z)) @ R))
        items.append((random.choice(WD._fan_head), Matrix.Translation((x, y, z + 0.44)) @ R))
    for sgn in (-1, 1):
        for r in range(rows):
            x = sgn * (HW + 6 + r * 0.9); y = -(GL + EZ) - 4
            while y < GL + EZ + 4:
                if random.random() < density:
                    fan(x, y, 0.5 + r * 0.5)
                y += 0.8
    for sgn in (-1, 1):
        for r in range(rows):
            y = sgn * (GL + EZ + 7 + r * 0.9); x = -HW - 12
            while x < HW + 12:
                if random.random() < density:
                    fan(x, y, 0.5 + r * 0.5)
                x += 0.8
    return merge_instances("crowd", items)


random.seed(70)
CROWD = field_crowd()
CROWD.visible_shadow = False
_tmpl = set(getattr(WD, "_fan_body", [])) | set(getattr(WD, "_fan_head", []))
merge_static([o for o in bpy.data.objects if o not in _before and o not in _tmpl and o is not CROWD], "field_static")
SC = bpy.context.scene
wn = SC.world.node_tree.nodes["Background"]
SKY = (0.42, 0.68, 0.95)
wn.inputs[0].default_value = (*SKY, 1); wn.inputs[1].default_value = 0.6
for o in bpy.data.objects:
    if o.type == "LIGHT" and o.data.type == "AREA":
        o.hide_render = True; o.data.energy = 0.0


def sky(col):
    wn.inputs[0].default_value = (*col, 1)
    SC.world.color = col


def V(x, y, z=0.0):
    return Vector((x, y, z))


def M(name, col, gloss=False):
    return smat(name, col, "slab", gloss=gloss)


def park(*os_):
    for o in os_:
        o.location = (0, -3000, -500)


def cam(pos, tgt, lens, amp=0.0, t=0.0):
    p, q = Vector(pos), Vector(tgt)
    if amp > 0:
        p += Vector((math.sin(t * 17.1), math.sin(t * 13.3 + 1.0), math.sin(t * 19.7 + 2.0))) * amp
        q += Vector((math.sin(t * 11.3 + 0.5), math.sin(t * 15.9 + 1.5), math.sin(t * 9.7 + 2.5))) * amp * 1.5
    look(tuple(p), tuple(q), lens)


def head_of(g):
    WD.settle()
    return g.neck.matrix_world.translation + Vector((0, 0, 0.3 * g.s))


def palm(g, side="R"):
    WD.settle(); return g.limbs[side]["hand"].matrix_world.translation.copy()


def stand(g, p, face, ex="smug", z=0.0, **kw):
    g.set_face(ex)
    g.pose(p.x, p.y, face, **kw)
    if z:
        g.root.location.z = z
        WD.settle()


def face_to(a, b):
    return math.degrees(math.atan2(b.x - a.x, b.y - a.y))


def seat_hips(g, p):
    WD.settle()
    h = g.hips.matrix_world.translation
    g.root.location += p - h
    g._z = 1.0
    WD.settle()


def sit_at(g, p, face, ex=None, **kw):
    if ex:
        g.set_face(ex)
    base = dict(legL=-85, legR=-85, knL=85, knR=85)
    base.update(kw)
    g.pose(p.x, p.y, face, z=0.5, **base)
    seat_hips(g, p)


# ================================================================ timing
WJ = json.load(open(os.path.join(HERE, "words.json"))) if os.path.exists(os.path.join(HERE, "words.json")) else {}
LS = {ln["id"]: ln["start"] for ln in TM if "id" in ln}


def W(lid, word, nth=0):
    hits = [s for s, e, w in WJ.get(lid, []) if w.lower().strip(".,!?'\"") == word.lower()]
    return LS[lid] + hits[min(nth, len(hits) - 1)] if hits else LS.get(lid, 0.0)


def L(lid):
    return LS[lid]


# ================================================================ cast
FACES = ("determined", "shocked", "hyped", "smug", "sad", "scared", "stern", "flop", "bored", "stare")
SKINS = [(0.36, 0.23, 0.15), (0.93, 0.77, 0.64), (0.6, 0.42, 0.3), (0.45, 0.3, 0.2), (0.9, 0.73, 0.6), (0.75, 0.55, 0.4)]


def BG(name, h, kit, look, faces=FACES):
    g = Goof(name, h, kit, look, faces=faces)
    blockify(g, kit, look)
    return g


SUIT = dict(jersey=NAVY, trim=WHT_, pants=NAVY, shoes=BLK, sleeves=True)
JERRY = BG("jerry", 1.8, SUIT, dict(skin=(0.95, 0.74, 0.62), build=1.1, hair=(0.86, 0.86, 0.88), hair_style="flat"))
DAK = BG("dak", 1.9, dict(football=True, helmet=SILV, helmet_stripe=NAVY, jersey=NAVY, trim=WHT_, shorts=SILV, socks=NAVY, shoes=BLK,
                         sleeves=True, number=4), dict(skin=SKINS[2], build=1.15))
DEF = BG("def", 1.85, dict(football=True, helmet=(0.03, 0.1, 0.25), helmet_stripe=RED_, jersey=WHT_, trim=RED_, shorts=WHT_, socks=RED_, shoes=BLK,
                          sleeves=True, number=24), dict(skin=SKINS[3], build=1.2))
GUY = BG("guy", 1.8, dict(jersey=(0.85, 0.55, 0.2), trim=WHT_, pants=(0.3, 0.4, 0.6), shoes=WHT_, sleeves=False),
         dict(skin=SKINS[4], build=1.45, hair=(0.4, 0.28, 0.15), hair_style="short", beard=(0.4, 0.28, 0.15), beard_style="full"))
MARS = [BG(f"martian{k}", 1.5, dict(jersey=(0.55, 0.15, 0.6), trim=(0.9, 0.9, 0.2), pants=(0.55, 0.15, 0.6), shoes=BLK, sleeves=True),
           dict(skin=(0.35, 0.85, 0.35), build=1.3, hair_style="bald")) for k in range(2)]
PEOPLE = [JERRY, DAK, DEF, GUY, *MARS]
WD.settle()
TIEM = M("tie", SILV, True)
cube((0.07, 0.03, 0.32), (0, JERRY.hd * 1.15, 0.34 * JERRY.s), TIEM, JERRY.torso)
GM = STR.glow("antball", (0.95, 0.95, 0.3), 3.0)
for g in MARS:
    for sx in (-1, 1):
        cube((0.03, 0.03, 0.32), (sx * 0.12 * g.s, 0, 0.62 * g.s), M("ant", (0.3, 0.75, 0.3)), g.neck)
        ico(f"antb{g.root.name}{sx}", 0.06, (0, 0, 0), GM, g.neck, 1).location = (sx * 0.12 * g.s, 0, 0.8 * g.s)
WD.settle()

# ================================================================ effects
POWM = STR.glow("pow", (1.0, 0.95, 0.4), 5.0, alpha=0.9)
POW = ico("powburst", 0.3, (0, -3000, -500), POWM, None, 1); POW.visible_shadow = False
DUSTM = STR.glow("dust", (0.78, 0.68, 0.52), 0.8, alpha=0.8)
DUST = [ico(f"dust{k}", 1.0, (0, -3000, -500), DUSTM, None, 1) for k in range(16)]
for o in DUST:
    o.visible_shadow = False


def impact(t, t_hit, p, size=1.0, dur=0.25):
    a = t - t_hit
    if not (0 <= a < dur) or p is None:
        return
    k = a / dur
    POW.location = p; sc = (0.5 + 1.2 * k) * size; POW.scale = (sc * (1 - k * 0.5),) * 3


def dust(t, t0, center, radius, size=3.0, life=1.6):
    a = t - t0
    if not (0 <= a < life):
        return
    k = a / life
    for i, o in enumerate(DUST):
        ang = i / len(DUST) * TAU
        r = radius * (1 + 0.35 * k)
        o.location = center + V(r * math.cos(ang), r * math.sin(ang), size * (0.4 + k))
        o.scale = (size * (0.6 + k) * (1 - k * 0.6),) * 3


# ================================================================ stage 1: the stadium exterior (Arlington)
EX = V(500, 0)
cube((900, 900, 0.2), (EX.x, EX.y, -0.12), M("lot", (0.33, 0.36, 0.34)))
for k in range(-6, 7):                                                  # parking stripes
    cube((0.4, 70, 0.01), (EX.x - 60 + k * 6, EX.y - 70, -0.01), M("stripe", (0.9, 0.9, 0.85)))
STAD = empty("stadium", (EX.x, EX.y, 0))
R0, H0, NSEG = 30.0, 12.0, 40
WALL, BAND, GLASS = M("wall", SILV, True), M("band", NAVY), M("glass", (0.35, 0.55, 0.75), True)
for k in range(NSEG):
    a = k / NSEG * TAU
    seg = TAU * R0 / NSEG * 1.04
    for (sz, z, m) in (((seg, 3.0, H0 * 0.62), H0 * 0.31, WALL), ((seg, 3.05, H0 * 0.2), H0 * 0.72, GLASS), ((seg, 3.1, H0 * 0.18), H0 * 0.91, BAND)):
        c = cube(sz, (R0 * math.cos(a), R0 * math.sin(a), z), m, STAD)
        c.rotation_euler = (0, 0, a + math.pi / 2)
cube((34, 50, 0.1), (0, 0, 0.06), M("inturf", (0.06, 0.4, 0.1)), STAD)
for k in range(11):
    cube((34, 0.3, 0.02), (0, -22 + k * 4.4, 0.13), M("inline", WHT_), STAD)
for sgn in (-1, 1):
    cube((34, 4, 0.11), (0, sgn * 23, 0.08), M("inez", NAVY), STAD)
# the Chili's wing: brick box + a big red pepper on the roof
WING = empty("wing", (0, 0, 0), STAD); WING.rotation_euler = (0, 0, math.pi / 2)
cube((14, 12, 9), (0, -R0 - 5.5, 4.5), M("brick", (0.55, 0.22, 0.14)), WING)
cube((14.2, 12.2, 1.0), (0, -R0 - 5.5, 9.0), M("awning", (0.1, 0.45, 0.15)), WING)
for k in range(3):
    cube((2.5, 0.2, 2.5), (-4 + k * 4, -R0 - 11.6, 4.0), GLASS, WING)
PEP = sphere(1.0, (0, -R0 - 5.5, 13.0), M("pepper", (0.88, 0.08, 0.06), True), WING, seg=12)
PEP.scale = (4.5, 1.6, 1.6); PEP.rotation_euler = (0, math.radians(-12), 0)
cube((0.6, 0.6, 2.0), (4.6, -R0 - 5.5, 14.6), M("stem", (0.15, 0.6, 0.15)), WING)
# Arlington: little houses all around
HOUSES = []
random.seed(9)
HM = [M(f"house{k}", c) for k, c in enumerate([(0.95, 0.9, 0.78), (0.7, 0.82, 0.9), (0.95, 0.8, 0.7), (0.8, 0.9, 0.75)])]
RM = [M("roof1", (0.45, 0.2, 0.15)), M("roof2", (0.3, 0.3, 0.35))]
for ix in range(-13, 14):
    for iy in range(-13, 14):
        x, y = ix * 11.0 + random.uniform(-1, 1), iy * 11.0 + random.uniform(-1, 1)
        r = math.hypot(x, y)
        if r < 52 or r > 150 or (abs(x) < 9 and y < 0):                 # keep the front lot clear
            continue
        h = empty(f"h{ix}_{iy}", (EX.x + x, EX.y + y, 0))
        cube((5, 5, 3.4), (0, 0, 1.7), random.choice(HM), h)
        rf = cyl(4.2, 2.4, (0, 0, 4.6), random.choice(RM), h, verts=4); rf.rotation_euler = (0, 0, math.pi / 4); rf.scale = (1, 1, 1)
        cube((1.2, 0.2, 2.2), (0, -2.55, 1.1), M("door", (0.4, 0.25, 0.12)), h)
        HOUSES.append((h, r))
# the guy who does not notice: his house + lawn chair just in front of the stadium's path
GUYP = V(EX.x + 24, EX.y - 68)
GUYH = empty("guyhouse", (GUYP.x + 5, GUYP.y + 6, 0))
cube((6, 6, 3.6), (0, 0, 1.8), HM[1], GUYH)
_gr = cyl(5.0, 2.6, (0, 0, 4.9), RM[0], GUYH, verts=4); _gr.rotation_euler = (0, 0, math.pi / 4)
CHAIR = empty("chair")
cube((0.7, 0.6, 0.08), (0, 0, 0.45), M("chairm", (0.2, 0.55, 0.85)), CHAIR)
_cb = cube((0.7, 0.08, 0.7), (0, 0.32, 0.8), M("chairm", (0.2, 0.55, 0.85)), CHAIR); _cb.rotation_euler = (math.radians(-15), 0, 0)
for sx in (-1, 1):
    for sy in (-1, 1):
        cube((0.05, 0.05, 0.45), (sx * 0.3, sy * 0.25, 0.22), M("alu", (0.75, 0.75, 0.78), True), CHAIR)
PAPER = cube((0.55, 0.02, 0.4), (0, -3000, -500), M("paper", (0.92, 0.92, 0.88)))
# the plane
PLANE = empty("plane")
PW = M("planew", (0.96, 0.96, 0.97), True)
_fu = cyl(1.6, 16, (0, 0, 0), PW, PLANE, verts=12); _fu.rotation_euler = (math.pi / 2, 0, 0)
_no = sphere(1.6, (0, 8.0, 0), PW, PLANE, seg=12); _no.scale = (1, 1.2, 1)
cube((18, 2.4, 0.3), (0, 0.5, -0.4), PW, PLANE)
cube((6, 1.6, 0.25), (0, -7.0, 0.2), PW, PLANE)
cube((0.3, 2.0, 3.4), (0, -7.2, 1.8), M("tail", (0.15, 0.3, 0.7)), PLANE)
for k in range(8):
    cube((0.05, 0.5, 0.4), (1.6, -5 + k * 1.3, 0.4), M("win", (0.2, 0.3, 0.45)), PLANE)
cube((16.1, 0.01, 0.4), (0, 0, 0), M("planestripe", (0.15, 0.3, 0.7)), PLANE).rotation_euler = (0, 0, math.pi / 2)
TICKET = cube((0.5, 0.03, 0.25), (0, -3000, -500), M("ticket", (1.0, 0.85, 0.1)))

# ================================================================ stage 2: inside (the field) + jumbotrons
SCRM = [STR.glow(f"scr{k}", c, 2.2) for k, c in enumerate([(0.1, 0.35, 0.85), (0.95, 0.95, 0.98), (0.1, 0.35, 0.85), (0.95, 0.95, 0.98), (0.1, 0.35, 0.85)])]


def jumbotron(name, w, h, nest):
    j = empty(name)
    cube((w + 1.2, 1.6, h + 1.2), (0, 0, 0), M("jframe", (0.08, 0.08, 0.1)), j)
    for side in (-1, 1):
        for k in range(nest):
            f = 1 - k * 0.19
            cube((w * f, 0.05, h * f), (0, side * (0.83 + 0.02 * k), 0), SCRM[k % len(SCRM)], j)
    for sx in (-1, 1):
        cube((0.15, 0.15, 30), (sx * w * 0.35, 0, h / 2 + 15), M("cable", (0.15, 0.15, 0.17)), j)
    return j


JUMBO1 = jumbotron("jumbo1", 16, 7, 1)
JUMBO2 = jumbotron("jumbo2", 30, 13, 5)

# ================================================================ stage 3: the moon
MO = V(-2600, 700)
MOON = sphere(80, (MO.x, MO.y, -80), M("moonm", (0.62, 0.62, 0.64)), None, seg=48)
random.seed(3)
for k in range(30):
    a, rr = random.uniform(0, TAU), random.uniform(5, 60)
    c = cyl(random.uniform(1.5, 5), 0.6, (MO.x + rr * math.cos(a), MO.y + rr * math.sin(a), 0.0), M("crater", (0.5, 0.5, 0.53)), None, verts=16)
    c.location.z = -(rr * rr) / 160 + 0.05
EARTH = sphere(14, (MO.x - 60, MO.y + 260, 70), M("earth", (0.15, 0.4, 0.85)), None, seg=32)
for k in range(5):
    blob = sphere(5, (0, 0, 0), M("land", (0.2, 0.65, 0.25)), EARTH, seg=12)
    a = k * 1.3
    blob.location = (13 * math.cos(a) * 0.6, -10, 13 * math.sin(a) * 0.6); blob.scale = (1.0, 0.5, 0.6)
STARM = STR.glow("star", (1, 1, 1), 4.0)
random.seed(4)
STARS = []
for k in range(70):
    a, el = random.uniform(-0.9, 0.9) + math.pi / 2, random.uniform(0.05, 0.8)
    STARS.append((a, el))
STAROBJ = []
for k, (a, el) in enumerate(STARS):
    o = ico(f"st{k}", 0.6, (0, -3000, -500), STARM, None, 1); o.visible_shadow = False; STAROBJ.append(o)


def stars_around(c, r=380):
    for o, (a, el) in zip(STAROBJ, STARS):
        o.location = c + V(r * math.cos(a) * math.cos(el), r * math.sin(a) * math.cos(el), r * math.sin(el))


def stars_off():
    park(*STAROBJ)


# moon jumbotron with Jerry's face built from blocks
MJ = empty("moonjumbo", (MO.x, MO.y + 8, 0))
cube((22, 1.6, 13), (0, 0, 14), M("jframe2", (0.08, 0.08, 0.1)), MJ)
cube((20.5, 0.05, 11.5), (0, -0.83, 14), STR.glow("mscr", (0.1, 0.3, 0.8), 1.6), MJ)
for sx in (-1, 1):
    cube((0.8, 0.8, 8), (sx * 7, 0, 4), M("post", (0.3, 0.3, 0.33)), MJ)
FACEM = STR.glow("facem", (0.98, 0.76, 0.62), 1.4); HAIRM = STR.glow("hairm", (0.95, 0.95, 0.97), 1.6)
INKM = STR.glow("inkm", (0.02, 0.02, 0.03), 0.2); TEETH = STR.glow("teeth", (1, 1, 1), 2.0)
fz = 13.6
cube((7.5, 0.05, 8.5), (0, -0.9, fz), FACEM, MJ)
cube((8.3, 0.05, 2.4), (0, -0.93, fz + 4.4), HAIRM, MJ)
for sx in (-1, 1):
    cube((1.1, 0.05, 1.2), (sx * 1.8, -0.95, fz + 1.4), INKM, MJ)
    cube((1.6, 0.05, 0.35), (sx * 1.8, -0.95, fz + 2.6), INKM, MJ)
cube((5.0, 0.05, 1.6), (0, -0.95, fz - 2.2), INKM, MJ)
cube((4.4, 0.05, 0.8), (0, -0.97, fz - 1.9), TEETH, MJ)

# ================================================================ stage 4: Texas is the stadium
TX = V(-500, -500)
TXS = 1.25
TXPTS = [(-35, 100), (5, 100), (5, 55), (45, 47), (75, 45), (90, 42), (95, 20), (98, -5), (90, -25), (75, -35), (55, -50), (35, -70),
         (25, -95), (10, -85), (-5, -60), (-25, -35), (-40, -25), (-55, -10), (-85, 25), (-35, 25)]
TXPTS = [(x * TXS, y * TXS) for x, y in TXPTS]
_me = bpy.data.meshes.new("texas")
_me.from_pydata([(x, y, 0) for x, y in TXPTS], [], [list(range(len(TXPTS)))])
TEXAS = bpy.data.objects.new("texas", _me); bpy.context.scene.collection.objects.link(TEXAS)
TEXAS.location = (TX.x, TX.y, 0.2); _me.materials.append(M("txturf", (0.06, 0.42, 0.1)))
cube((700, 700, 0.2), (TX.x, TX.y, -0.12), M("ocean", (0.1, 0.35, 0.65)))
def _ycuts(x):
    ys = []
    for i in range(len(TXPTS)):
        (x0, y0), (x1, y1) = TXPTS[i], TXPTS[(i + 1) % len(TXPTS)]
        if (x0 <= x < x1) or (x1 <= x < x0):
            ys.append(y0 + (y1 - y0) * (x - x0) / (x1 - x0))
    ys.sort(); return list(zip(ys[0::2], ys[1::2]))
for k in range(-11, 13):                                               # yard lines, clipped to the state
    x = k * 9 * TXS
    for ya, yb in _ycuts(x):
        if yb - ya > 3:
            cube((0.9, yb - ya - 3, 0.02), (TX.x + x, TX.y + (ya + yb) / 2, 0.23), M("txline", WHT_))
for i in range(len(TXPTS)):                                            # the stadium wall is the border
    (x0, y0), (x1, y1) = TXPTS[i], TXPTS[(i + 1) % len(TXPTS)]
    ln = math.hypot(x1 - x0, y1 - y0)
    c = cube((ln + 2, 3.0, 9), (TX.x + (x0 + x1) / 2, TX.y + (y0 + y1) / 2, 4.5), WALL)
    c.rotation_euler = (0, 0, math.atan2(y1 - y0, x1 - x0))
    c2 = cube((ln + 2, 3.1, 2), (TX.x + (x0 + x1) / 2, TX.y + (y0 + y1) / 2, 9.5), BAND)
    c2.rotation_euler = (0, 0, math.atan2(y1 - y0, x1 - x0))
TXJ = jumbotron("txjumbo", 60, 26, 3)
TXJ.location = (TX.x + 5, TX.y + 10, 60)
ELPASO = TX + V(-80 * TXS, 23 * TXS)
HOUSTON = TX + V(72 * TXS, -30 * TXS)
TRAILM = STR.glow("trail", (1.0, 0.9, 0.3), 4.0)
TRAIL = [ico(f"trail{k}", 1.4, (0, -3000, -500), TRAILM, None, 1) for k in range(26)]
BALL = make_football(); BALL.location = (0, -3000, -500)
BIGBALL = make_football(); BIGBALL.location = (0, -3000, -500); BIGBALL.scale = tuple(v * 10 for v in BIGBALL.scale)
for _b in (BALL, BIGBALL):
    _b.hide_render = False
    for _c in _b.children_recursive:
        _c.hide_render = False

# ================================================================ stage 5: Mars
MA = V(2600, 700)
cube((700, 700, 0.2), (MA.x, MA.y, -0.12), M("marsground", (0.72, 0.3, 0.16)))
random.seed(11)
for k in range(60):
    x, y = random.uniform(-120, 120), random.uniform(-20, 220)
    if abs(x) < 6 and y < 12:
        continue
    r_ = sphere(random.uniform(0.6, 4.0), (MA.x + x, MA.y + y, 0), M("marsrock", (0.5, 0.2, 0.1)), None, seg=8)
    r_.scale = (1, 1, 0.55)
for k in range(5):
    sphere(40, (MA.x - 160 + k * 80, MA.y + 380, -10), M("marshill", (0.62, 0.25, 0.13)), None, seg=16).scale = (1.4, 1, 0.5)
MEARTH = sphere(9, (MA.x + 30, MA.y + 300, 95), M("earth2", (0.15, 0.4, 0.85)), None, seg=32)
MSTAD = cyl(4.5, 1.2, (0, -8.6, 1.5), M("earthstad", (0.85, 0.87, 0.9), True), MEARTH, verts=24)
MSTAD.rotation_euler = (math.pi / 2, 0, 0)
SCOPE = empty("scope")
_tb = cyl(0.22, 1.6, (0, 0, 0), M("scopem", (0.9, 0.9, 0.95), True), SCOPE, verts=12); _tb.rotation_euler = (math.radians(65), 0, 0)
for k in range(3):
    a = k * TAU / 3
    lg = cube((0.06, 0.06, 1.4), (0.35 * math.cos(a), 0.35 * math.sin(a) - 0.2, -0.75), M("tripod", (0.2, 0.2, 0.22)), SCOPE)

PROPS = [POW, *DUST, PAPER, PLANE, TICKET, JUMBO1, JUMBO2, BALL, BIGBALL, *TRAIL, SCOPE, CHAIR]
BASESC = {o.name: tuple(o.scale) for o in PROPS}
WD.settle()


def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    park(*PROPS)
    for o in PROPS:
        o.scale = BASESC[o.name]; o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0)
    sky(SKY); stars_off()
    stad(1.0, 1.0, wing=False)
    for h, r in HOUSES:
        h.scale = (1, 1, 1)
    GUYH.scale = (1, 1, 1)


def stad(s, sz=1.0, wing=True, wing_u=1.0):
    STAD.scale = (s, s, sz)
    WING.scale = (1, 1, max(0.02, wing_u))
    WING.location = (0, 0, 0) if (wing and wing_u > 0.02) else (0, 0, -500)
    eat = R0 * s + 3
    for h, r in HOUSES:
        h.scale = (0.001,) * 3 if r < eat else (1, 1, 1)
    GUYH.scale = (0.001,) * 3 if (GUYP - EX).length < eat else (1, 1, 1)


ARMS_UP = dict(armL=(0, 150), armR=(0, 150), elL=15, elR=15)
PRESENT = dict(armL=(40, 60), armR=(40, -60), elL=20, elR=20)


def jerry_wave(t):
    w = 10 * math.sin(t * 9)
    return dict(armL=(0, 150 + w), armR=(0, 150 - w), elL=15, elR=15)


# ================================================================ shots
def s00_hook(t):
    reset(t)
    p = EX + V(0, -R0 - 14)
    stand(JERRY, p, 180, "smug" if t < 2.0 else "hyped", **(PRESENT if t < 2.0 else jerry_wave(t)))
    u = ease(clamp(t / 4.2))
    cam(p + V(lerp(4, 1.0, u), -lerp(22, 5.5, u), lerp(9, 2.0, u)), p + V(0, lerp(14, 0, u), lerp(6, 1.3, u)), 30)


def s01_chilis(t):
    reset(t)
    tlose, twing, tchili = W("01_chilis", "lose"), W("01_chilis", "wing"), W("01_chilis", "chili's")
    wp = EX + V(R0 + 5.5, 0)
    p = EX + V(R0 + 17, -24)
    grow = ease(clamp((t - twing + 0.1) / 0.6))
    stad(1.0, 1.0, wing=True, wing_u=grow if t >= twing - 0.1 else 0.0)
    if t < twing - 0.1:
        stand(JERRY, p, face_to(p, wp), "sad", armL=(10, 10), armR=(10, 10), head=12)
        cam(p + V(3.0, -6.0, 1.8), wp + V(0, 0, 5), 22)
        return
    stand(JERRY, p, face_to(p, wp) + 160, "hyped", **jerry_wave(t))
    dust(t, twing - 0.1, wp, 7, 2.0)
    cam(p + V(12, -24, 6), wp + V(-4, -10, 5), 26, amp=0.15 if t < twing + 0.6 else 0.0, t=t)


def s02_jumbo(t):
    reset(t)
    tsecond, tshows = W("02_jumbo", "second"), W("02_jumbo", "shows")
    JUMBO1.location = (0, 0, 22)
    p = V(2.0, -30)
    if t < tsecond - 0.1:
        stand(JERRY, p, 0, "smug", armR=(150, -10), elR=5, armL=(10, 10), head=-15)
        cam(p + V(2.5, -9, 1.0), V(0, 0, 18), 22)
        return
    u = ease(clamp((t - tsecond + 0.1) / 1.4))
    JUMBO2.location = (0, 0, lerp(90, 42, u))
    stand(JERRY, p, 0, "hyped", **jerry_wave(t))
    if t < tshows - 0.1:
        cam(p + V(3, -12, 1.0), V(0, 0, 32), 20)
    else:                                                               # the second screen just shows the first one
        cam(V(0, -44, 40), V(0, 0, 42), 26)


def s03_arlington(t):
    reset(t)
    teats, tnob = W("03_arlington", "eats"), W("03_arlington", "nobody")
    g0 = 1.0
    u = ease(clamp((t - teats + 0.1) / 1.6))
    s = lerp(g0, 4.8, u)
    stad(s, lerp(1.0, 2.2, u), wing=True)
    tremble = 0.4 * math.sin(t * 40) if 0 < t - teats + 0.1 < 1.6 else 0
    if t < tnob - 0.15:
        dust(t, teats - 0.1, EX, R0 * s, 6.0, 1.8)
        cam(EX + V(30 + tremble, -210, 190), EX + V(0, 10, 0), 30)
        return
    # the guy in the lawn chair, now inside the stadium on the turf, still reading
    gp = GUYP + V(0, 0, 0)
    CHAIR.location = (gp.x, gp.y, 0); CHAIR.rotation_euler = (0, 0, math.pi)
    sit_at(GUY, gp + V(0, 0.05, 0.55), 180, "bored", armL=(70, 10), armR=(70, -10), elL=70, elR=70, head=10)
    WD.settle()
    PAPER.location = (palm(GUY, "L") + palm(GUY, "R")) / 2 + V(0, -0.12, 0.12)
    hd = head_of(GUY)
    cam(hd + V(2.6, -3.6, 0.6), hd + V(0, 0, -0.6), 26)


def s04_plane(t):
    reset(t)
    troof, tplane, tcharges = W("04_plane", "roof"), W("04_plane", "plane"), W("04_plane", "charges")
    s, sz = 5.2, 9.0
    stad(s, sz, wing=False)
    top = H0 * sz
    wall = EX + V(0, -R0 * s - 1.5 * s)
    thit = tplane + 0.1
    if t < thit:
        u = clamp((t - troof + 0.3) / max(0.5, thit - troof + 0.3))
        PLANE.location = wall + V(0, lerp(-190, -8.5, u), top - 4)
        cam(wall + V(-120, -190, top + 25), wall + V(0, -30, top - 10), 30)
        return
    a = t - thit
    PLANE.location = wall + V(0, -8.5, top - 4 - min(2, a * 5)); PLANE.rotation_euler = (math.radians(-10), math.radians(8), 0)
    impact(t, thit, wall + V(0, 0, top - 4), 6.0, 0.35)
    dust(t, thit, wall + V(0, -2, top - 6), 3, 1.8, 1.2)
    jp = wall + V(7, 3.0, 0)
    pl = wall + V(0, -6, top - 3)
    if t < tcharges - 0.1:
        stand(JERRY, jp, face_to(jp, pl), "shocked", z=top + 0.2, armL=(40, 60), armR=(40, -60))
        cam(wall + V(15, -13, top + 4.5), wall + V(3, -3, top - 0.5), 26, amp=0.3 if a < 0.4 else 0.0, t=t)
        return
    stand(JERRY, jp, face_to(jp, pl), "smug", z=top + 0.2, armR=(90, -5), elR=5, armL=(10, 10))
    TICKET.location = palm(JERRY, "R") + V(0, -0.1, 0.1); TICKET.rotation_euler = (0, 0, 0)
    hd = head_of(JERRY)
    d = (pl - jp); d.z = 0; d.normalize(); perp = V(-d.y, d.x, 0)
    cam(hd + d * 2.4 + perp * 2.2 + V(0, 0, 0.3), hd + V(0, 0, -0.4) + d * 0.6, 24)


def s05_moon(t):
    reset(t)
    sky((0.0, 0.0, 0.01)); stars_around(MO + V(0, 0, 0))
    tmoon, tonly = W("05_moon", "moon"), W("05_moon", "only")
    if t < tonly - 0.1:
        u = ease(clamp((t - L("05_moon")) / 3.0))
        cam(MO + V(lerp(40, 18, u), lerp(-60, -34, u), lerp(10, 6, u)), MO + V(0, 8, 12), 22)
    else:
        cam(MO + V(0, -18, 14), MO + V(0, 8, 14), 30)


def s06_texas(t):
    reset(t)
    tdak, tpick, tlands, thou = W("06_texas", "dak"), W("06_texas", "pick"), W("06_texas", "lands"), W("06_texas", "houston")
    if t < tdak - 0.1:                                                  # the whole state is a stadium
        u = ease(clamp((t - L("06_texas")) / 2.6))
        cam(TX + V(lerp(30, 0, u), lerp(-260, -230, u), lerp(170, 230, u)), TX + V(0, 0, 0), 26)
        return
    if t < tlands - 0.1:                                                # Dak in El Paso, lets it fly
        p = ELPASO + V(34, -2, 0)
        thr = t > tpick - 0.3
        stand(DAK, p, 110, "determined", z=0.2, armR=(150 if not thr else 95, -10), elR=60 if not thr else 10, armL=(40, 15))
        if not thr:
            BALL.location = palm(DAK, "R") + V(0, 0, 0.1)
        else:
            a = t - tpick + 0.3
            BALL.location = palm(DAK, "R") + V(a * 30, -a * 12, a * 16); BALL.rotation_euler = (math.pi / 2, a * 10, 0)
        hd = head_of(DAK)
        cam(hd + V(-2.6, -3.0, 0.1), hd + V(1.2, 0, -0.3), 24)
        return
    # the arc across Texas, a defender catches it in Houston
    u = clamp((t - tlands + 0.1) / max(0.6, thou - tlands + 0.4))
    p0, p1 = ELPASO + V(0, 0, 3), HOUSTON + V(0, 0, 3)
    for k, o in enumerate(TRAIL):
        uk = u - k * 0.02
        if uk > 0:
            o.location = WD.ball_arc(p0, p1, uk, 110)
    if u < 1:
        BIGBALL.location = WD.ball_arc(p0, p1, u, 110); BIGBALL.rotation_euler = (math.pi / 2, u * 30, 0)
        cam(TX + V(0, -240, 140), TX + V(0, 0, 40), 26)
        return
    dp = HOUSTON + V(-12, 4)
    stand(DEF, dp, 270, "hyped", z=0.2, armL=(0, 150), armR=(0, 150), elL=15, elR=15)
    BALL.location = (palm(DEF, "L") + palm(DEF, "R")) / 2 + V(0, 0, 0.12); BALL.rotation_euler = (math.pi / 2, 0, 0)
    hd = head_of(DEF)
    cam(hd + V(2.4, -2.8, 0.0), hd + V(0, 0, 0.2), 24)


def s07_mars(t):
    reset(t)
    sky((0.02, 0.0, 0.0)); stars_around(MA + V(0, 0, 0))
    thate, ttoo = W("07_mars", "hate"), W("07_mars", "too")
    p0, p1 = MA + V(-1.0, 0), MA + V(1.0, 0.2)
    SCOPE.location = MA + V(0, 1.2, 1.1)
    if t < thate - 0.1:
        stand(MARS[0], p0, 15, "shocked", armR=(80, -20), elR=40, armL=(10, 10))
        stand(MARS[1], p1, -15, "stare", head=-10)
        if t < W("07_mars", "mars") + 0.3:
            cam(MA + V(0, -12, 2.2), MA + V(10, 300, 90), 22)              # earth with a silver dot on it
        else:
            cam(MA + V(3.5, -5.5, 2.2), MA + V(0, 2, 1.6), 24)
        return
    for k, (g, p) in enumerate(((MARS[0], p0), (MARS[1], p1))):
        stand(g, p, 180, "stern", armL=(70, 25), armR=(70, -25), elL=10, elR=10, lean=8 + 6 * math.sin(t * 7 + k))
    cam(MA + V(0.4, -6.5, 1.8), MA + V(0, 0.4, 1.5), 26)


def s08_close(t):
    reset(t)
    tclose = W("08_close", "we're")
    p = V(0, 2)
    if t < tclose - 0.1:
        stand(JERRY, p, 180, "smug", **PRESENT)
        cam(p + V(1.0, -7, 1.6), p + V(0, 0, 1.5), 26)
        return
    stand(JERRY, p, 180, "hyped", **jerry_wave(t))
    hd = head_of(JERRY)
    cam(hd + V(0.4, -2.6, -0.5), hd + V(0, 0, -0.3), 24, amp=0.02, t=t)


SHOTS_ = [("s00_hook", None, s00_hook), ("s01_chilis", "01_chilis", s01_chilis), ("s02_jumbo", "02_jumbo", s02_jumbo),
          ("s03_arlington", "03_arlington", s03_arlington), ("s04_plane", "04_plane", s04_plane), ("s05_moon", "05_moon", s05_moon),
          ("s06_texas", "06_texas", s06_texas), ("s07_mars", "07_mars", s07_mars), ("s08_close", "08_close", s08_close)]
_st = [0.0 if l is None else L(l) - 0.12 for n, l, f in SHOTS_]
SHOTS = [(n, _st[i], _st[i + 1] if i + 1 < len(_st) else DUR, f, False) for i, (n, l, f) in enumerate(SHOTS_)]
json.dump([[n, a, b] for n, a, b, f, s in SHOTS], open(os.path.join(HERE, "shots.json"), "w"))
if __name__ == "__main__":
    run(SHOTS, DUR)
