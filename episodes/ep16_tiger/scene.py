"""Ep16: What if Tiger Woods played golf in a hurricane?  A golf course built from scratch (tee, fairway, green, traps,
trees that bend), sheets of sideways rain and leaves, a globe for the drive that goes around the planet, a caddie who
leaves by umbrella, a flying golf cart and cow, a tornado, and the goose ref blown in backwards.
python3 scene.py chunk|multi|times|plan ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="street")
from goof import *
import street as STR
from goose import goose_template, hero_goose, waddle
import world as WD
import bmesh
from mathutils import Matrix, Euler
TAU = 2 * math.pi

TM = json.load(open(os.path.join(HERE, "timing.json")))
DUR = TM[-1]["end"] + 0.35
B = json.load(open(os.path.join(HERE, "beats.json")))
WD.CAM.data.clip_end = 6000
ST = "slab"
INK = smat("ink", (0.02, 0.02, 0.025), ST)
WIND = Vector((1.0, 0.0, 0.0))                  # it all blows toward +x

# ---------------------------------------------------------------- weather + light
WN = bpy.context.scene.world.node_tree.nodes["Background"]
STORM = (0.3, 0.35, 0.4, 1)
bpy.ops.object.light_add(type="SUN", location=(0, 0, 60))
SUN = bpy.context.object; SUN.data.energy = 2.2; SUN.data.angle = math.radians(12)
SUN.rotation_euler = (math.radians(40), 0, math.radians(-30))
WD.ball.hide_render = True
FLASHES = [2.5, 10.62, 19.3, 30.9, 41.4]


def weather(t, space=False):
    if space:
        WN.inputs[0].default_value = (0.0, 0.0, 0.01, 1); WN.inputs[1].default_value = 1.0
        SUN.data.energy = 3.4
        return
    f = max([max(0.0, 1 - abs(t - ft) / 0.09) for ft in FLASHES] + [0.0])
    WN.inputs[0].default_value = tuple(lerp(c, 0.62, f) for c in STORM[:3]) + (1,)
    WN.inputs[1].default_value = 1.0 + 0.5 * f
    SUN.data.energy = 2.2 + 2.5 * f


# ---------------------------------------------------------------- the course
G1 = smat("rough", (0.16, 0.38, 0.12), ST); G2 = smat("fair1", (0.27, 0.58, 0.18), ST); G3 = smat("fair2", (0.3, 0.63, 0.2), ST)
GRN = smat("greenm", (0.34, 0.7, 0.24), ST); SAND = smat("sand", (0.9, 0.82, 0.6), ST); DIRT = smat("dirt", (0.38, 0.26, 0.16), ST)
WHT = smat("white", (0.96, 0.96, 0.96), ST); RED = smat("redm", (0.85, 0.08, 0.08), ST); YEL = smat("yellowm", (1.0, 0.85, 0.08), ST)
TRUNK = smat("trunk", (0.35, 0.22, 0.12), ST); LEAF = smat("leaf", (0.12, 0.4, 0.15), ST); LEAF2 = smat("leaf2", (0.18, 0.47, 0.12), ST)
g = STR.Batch("course")
g.box((900, 900, 0.2), (0, 100, -0.11), G1)
for k in range(16):                             # mowed stripes down the fairway
    g.box((34, 10.0, 0.02), (0, 10 + k * 10, 0.0), G2 if k % 2 else G3)
g.box((7, 7, 0.3), (0, 0, -0.13), G3)           # tee box (top flush with the turf, so feet and club sit on it)
for x, y, rx, ry in [(-15, 120, 5, 3), (14, 150, 6, 3.5)]:
    for k in range(12):                          # sand traps
        a = TAU * k / 12
        g.box((rx * 0.6, ry * 0.6, 0.03), (x + rx * 0.5 * math.cos(a), y + ry * 0.5 * math.sin(a), 0.005), SAND)
    g.box((rx * 1.4, ry * 1.4, 0.03), (x, y, 0.005), SAND)
GC = Vector((0, 170, 0)); GR_R = 12.0
g.cyl(GR_R - 0.15, 0.05, (GC.x, GC.y, 0.02), DIRT, seg=40)     # under the green: dirt (seen when the green leaves)
g.cyl(1.5, 0.3, (60, -40, 0.4), WHT, seg=8)
g.done()
grb = STR.Batch("green")
grb.cyl(GR_R, 0.08, (0, 0, 0.0), GRN, seg=40)
CUP = Vector((-1.5, 3.5, 0))
grb.cyl(0.11, 0.09, (CUP.x, CUP.y, 0.005), INK, seg=12)
grb.cyl(0.02, 2.4, (CUP.x, CUP.y, 1.2), WHT, seg=6)
FLAGO = grb.done(); FLAGO.location = (GC.x, GC.y, 0.04); FLAGO.visible_shadow = False
CUPW = GC + CUP
fl = STR.Batch("pinflag")
fl.box((0.02, 0.7, 0.45), (0, 0.35, 0), RED)
PINFLAG = fl.done()
# a clubhouse far back, so the course has a place
cb = STR.Batch("clubhouse")
cb.box((26, 14, 7), (-60, -55, 3.5), smat("club", (0.85, 0.82, 0.74), ST))
cb.box((28, 16, 1.0), (-60, -55, 7.5), smat("clubroof", (0.25, 0.3, 0.38), ST))
for k in range(5):
    cb.box((3.0, 0.1, 2.2), (-70 + k * 5, -47.95, 3.5), smat("clubwin", (0.45, 0.6, 0.75), ST, gloss=True))
cb.done()
STR.sign_text("CLUBHOUSE", 1.6, (0.1, 0.25, 0.15), (-60, -47.8, 6.0), rz=math.pi)


# trees: each its own object pivoting at its base, bending with the gusts
def tree(name, x, y, h, r):
    tb = STR.Batch(name)
    tb.cyl(0.35, h * 0.55, (0, 0, h * 0.275), TRUNK, seg=8)
    tb.ico(r, (0, 0, h * 0.62), LEAF)
    tb.ico(r * 0.75, (r * 0.4, 0, h * 0.62 + r * 0.6), LEAF2)
    tb.ico(r * 0.7, (-r * 0.45, 0.2, h * 0.62 + r * 0.3), LEAF2)
    o = tb.done(); o.location = (x, y, 0)
    return o


rt = random.Random(16)
TREES = []
for y in range(-30, 215, 13):
    for sx in (-1, 1):
        x = sx * (27 + rt.uniform(-3, 4))
        TREES.append((tree(f"tree{len(TREES)}", x, y + rt.uniform(-3, 3), rt.uniform(7, 11), rt.uniform(2.4, 3.4)), rt.uniform(0, TAU)))
for x, y in [(-20, -12), (-14, -22), (18, -18), (24, -8), (-34, 182), (-22, 196), (-8, 205), (12, 202)]:
    TREES.append((tree(f"tree{len(TREES)}", x, y, rt.uniform(7, 10), rt.uniform(2.4, 3.2)), rt.uniform(0, TAU)))


def trees(t):
    for o, ph in TREES:
        a = 17 + 7 * math.sin(t * 2.6 + ph) + 3 * math.sin(t * 6.1 + ph * 2)
        o.rotation_euler = (0, math.radians(a), 0)


# ---------------------------------------------------------------- rain + flying leaves: tiles that slide along the wind, wrapped
RAIN_D = Vector((0.78, 0.08, -0.62)).normalized()
RN = Vector((0.62, 0, 0.78)).normalized()
RAINM = STR.glow("rain", (0.82, 0.86, 0.92), 0.7)
LEAFM = [smat("flyleaf", (0.2, 0.45, 0.12), ST), smat("flytwig", (0.4, 0.28, 0.15), ST)]
TILE = 36.0


def rain_tile(name, n, mats, size, along=TILE, seed=1):
    r = random.Random(seed)
    bm = bmesh.new()
    me = bpy.data.meshes.new(name)
    for m in mats:
        me.materials.append(m)
    Rm = Vector((0, 0, 1)).rotation_difference(RAIN_D).to_matrix().to_4x4()
    for i in range(n):
        p = RAIN_D * r.uniform(0, along) + Vector((0, 1, 0)) * r.uniform(-22, 22) + RN * r.uniform(-14, 18)
        if size is None:                         # rain streak along the wind
            M = Matrix.Translation(p) @ Rm @ Matrix.Diagonal((0.018, 0.018, 0.9, 1))
        else:                                    # a leaf / twig, random tumble
            s = r.uniform(*size)
            M = Matrix.Translation(p) @ Euler((r.uniform(0, 6), r.uniform(0, 6), r.uniform(0, 6))).to_matrix().to_4x4() @ Matrix.Diagonal((s, s * 0.6, 0.01, 1))
        res = bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.transform(bm, matrix=M, verts=res["verts"])
        mi = r.randrange(len(mats))
        for f in {f for v in res["verts"] for f in v.link_faces}:
            f.material_index = mi
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    return o


RAIN = [rain_tile(f"rain{k}", 2600, [RAINM], None, seed=k) for k in range(3)]
LEAVES = [rain_tile(f"leaves{k}", 160, LEAFM, (0.12, 0.3), seed=10 + k) for k in range(3)]


def precip(t, anchor, on=True):
    for tiles, v, d in ((RAIN, 34.0, RAIN_D), (LEAVES, 26.0, Vector((1, 0.04, 0.02)).normalized())):
        s = (t * v) % TILE
        for k, o in enumerate(tiles):
            if not on:
                o.location = (0, -3000, -500); continue
            o.location = Vector(anchor) - RAIN_D * (TILE * 1.5) + d * (s + (k - 1) * TILE) + (RAIN_D * TILE if tiles is RAIN else Vector())
            o.rotation_euler = (0, 0, 0)


# ---------------------------------------------------------------- people
FX = ("determined", "shocked", "scared", "smug", "hyped", "stare", "sad")
tiger = Goof("tiger", 1.85, dict(jersey=(0.8, 0.05, 0.08), sleeves=True, pants=(0.05, 0.05, 0.06), shoes=(0.05, 0.05, 0.06)),
             dict(skin=(0.45, 0.3, 0.2), build=1.05), faces=FX)
caddie = Goof("caddie", 1.8, dict(jersey=(0.97, 0.97, 0.97), team="WOODS", pants=(0.72, 0.62, 0.45), shoes=(0.95, 0.95, 0.95)),
              dict(skin=(0.93, 0.76, 0.62), hair=(0.35, 0.22, 0.12), hair_style="short"), faces=FX)


def cap(gf, col, name):
    s = gf.s
    cb_ = STR.Batch(name)
    m = smat(name + "m", col, ST)
    cb_.cyl(0.205 * s, 0.07 * s, (0, 0, 0.63 * s), m, seg=16, r2=0.17 * s)
    cb_.box((0.24 * s, 0.17 * s, 0.014 * s), (0, gf.fy + 0.05 * s, 0.6 * s), m)
    o = cb_.done(); o.parent = gf.neck
    return o


cap(tiger, (0.05, 0.05, 0.06), "tigercap")
cap(caddie, (0.1, 0.35, 0.18), "caddiecap")

# props: driver, branch, bag, umbrella, ball
cl = STR.Batch("driver")
cl.cyl(0.012, 1.05, (0, 0, 0.525), smat("shaft", (0.75, 0.76, 0.8), ST, gloss=True), seg=6)
cl.box((0.09, 0.15, 0.085), (0, 0.035, 1.06), INK)
cl.box((0.092, 0.01, 0.07), (0, 0.11, 1.06), smat("clubface", (0.75, 0.76, 0.8), ST, gloss=True))
cl.cyl(0.017, 0.26, (0, 0, 0.13), smat("grip", (0.05, 0.05, 0.06), ST), seg=6)
DRIVER = cl.done()
brb = STR.Batch("branch")
brb.cyl(0.03, 1.15, (0, 0, 0.575), TRUNK, seg=6)
brb.ico(0.09, (0.05, 0, 0.35), LEAF2); brb.ico(0.07, (-0.05, 0.03, 0.6), LEAF)
brb.box((0.06, 0.16, 0.05), (0, 0.05, 1.12), TRUNK)
BRANCH = brb.done()
bgb = STR.Batch("golfbag")
bgb.cyl(0.13, 0.85, (0, 0, 0.425), smat("bag", (0.08, 0.08, 0.1), ST), seg=10)
bgb.cyl(0.135, 0.12, (0, 0, 0.3), RED, seg=10)
for k in range(5):
    a = TAU * k / 5
    bgb.cyl(0.01, 0.25, (0.06 * math.cos(a), 0.06 * math.sin(a), 0.95), WHT, seg=4)
    bgb.box((0.05, 0.08, 0.04), (0.06 * math.cos(a), 0.06 * math.sin(a) + 0.02, 1.08), INK)
BAG = bgb.done()
UMB_POLE = cyl(0.012, 1.0, (0, 0, -50), INK)
UMB = []
for k in range(8):                              # 8 striped canopy panels, opened by scaling
    ub = STR.Batch(f"umb{k}")
    a0 = TAU * k / 8
    for j in range(6):
        a = a0 + (j + 0.5) * TAU / 48
        r = 0.55
        ub.box((r, 0.08, 0.012), (r / 2 * math.cos(a), r / 2 * math.sin(a), -0.12 * (r / 2) / 0.55), RED if k % 2 else WHT, rz=a)
    UMB.append(ub.done())
gbb = STR.Batch("golfball")
gbb.ico(0.05, (0, 0, 0), WHT)
GBALL = gbb.done()
BIGBALL = STR.Batch("bigball"); BIGBALL.ico(7.5, (0, 0, 0), STR.glow("bigballm", (1, 1, 1), 1.8)); BIGBALL = BIGBALL.done()
TRAIL = []
for k in range(10):
    tb_ = STR.Batch(f"trail{k}"); tb_.ico(6.0 * (1 - k / 11), (0, 0, 0), STR.glow("trailm", (1, 0.75, 0.2), 2.0)); TRAIL.append(tb_.done())

# flying golf cart + cow
ctb = STR.Batch("cart")
ctb.box((1.3, 2.4, 0.6), (0, 0, 0.6), WHT)
ctb.box((1.25, 0.6, 0.5), (0, -0.2, 1.15), smat("seat", (0.15, 0.2, 0.3), ST))
for sx in (-0.6, 0.6):
    for sy in (-0.9, 0.9):
        ctb.cyl(0.03, 1.3, (sx, sy, 1.55), INK, seg=4)
        w_ = ctb.cyl(0.22, 0.16, (sx * 1.08, sy * 0.85, 0.22), INK, seg=10, rot=(0, math.pi / 2, 0))
ctb.box((1.4, 2.6, 0.08), (0, 0, 2.2), smat("cartroof", (0.1, 0.4, 0.2), ST))
CART = ctb.done()
cwb = STR.Batch("cow")
COWW = smat("coww", (0.95, 0.95, 0.93), ST); PINK = smat("cowpink", (0.95, 0.6, 0.65), ST)
cwb.box((0.9, 1.7, 0.85), (0, 0, 1.15), COWW)
for x, y, z in [(0.46, 0.3, 1.2), (-0.46, -0.4, 1.0), (0.46, -0.5, 1.3), (-0.2, 0.5, 1.58)]:
    cwb.box((0.02, 0.5, 0.4), (x, y, z), INK)
cwb.box((0.55, 0.6, 0.55), (0, 1.05, 1.45), COWW)
cwb.box((0.45, 0.25, 0.3), (0, 1.38, 1.32), PINK)
for sx in (-0.2, 0.2):
    cwb.box((0.06, 0.06, 0.2), (sx, 0.95, 1.8), WHT)
    cwb.box((0.08, 0.02, 0.08), (sx * 0.9, 1.36, 1.55), INK)
    for sy in (-0.6, 0.6):
        cwb.box((0.18, 0.18, 0.75), (sx * 1.7, sy, 0.38), COWW)
cwb.box((0.3, 0.3, 0.15), (0, -0.4, 0.68), PINK)
COW = cwb.done()

# the tornado: stacked spinning rings, debris orbiting
TOR = Vector((30.0, 182.0, 0))
torb = []
for k in range(26):
    tb_ = STR.Batch(f"tor{k}")
    r0 = 1.2 + k * 0.85
    for j in range(10):
        a = TAU * j / 10
        tb_.box((0.9 * r0 * 0.6, 0.6, 2.6), (r0 * math.cos(a), r0 * math.sin(a), 0), smat("tor" + str(j % 3), (0.32 + 0.06 * (j % 3), 0.34 + 0.06 * (j % 3), 0.38 + 0.05 * (j % 3)), ST), rz=a + math.pi / 2)
    o = tb_.done(); o["k"] = k; torb.append(o)
TORDEB = []
for k in range(14):
    db = STR.Batch(f"tdeb{k}"); db.box((0.8, 0.2, 0.1) if k % 2 else (0.3, 0.3, 0.3), (0, 0, 0), TRUNK if k % 3 else LEAF); TORDEB.append(db.done())


def tornado(t, base, on=True):
    for o in torb:
        k = o["k"]
        if not on:
            o.location = (0, -3000, -500); continue
        sway = 1.5 * math.sin(t * 0.8 + k * 0.15) * (k / 25)
        o.location = (base.x + sway, base.y, 1.3 + k * 2.3)
        o.rotation_euler = (0, 0, t * (5.0 - k * 0.08) + k * 0.3)
    for k, o in enumerate(TORDEB):
        if not on:
            o.location = (0, -3000, -500); continue
        h = 4 + (k * 4.1 + t * 6) % 55
        r = 1.6 + h * 0.37
        a = t * 4 + k * 1.3
        o.location = (base.x + r * math.cos(a), base.y + r * math.sin(a), h)
        o.rotation_euler = (t * 3 + k, t * 2, a)


# the goose ref, the sign, the globe
REFT = goose_template("refgoose_tpl", ref=True)
GOOSE = hero_goose(REFT, "ref_goose")
FLAGY = STR.Batch("penaltyflag"); FLAGY.box((0.32, 0.32, 0.03), (0, 0, 0), YEL); FLAGY = FLAGY.done()
sgb = STR.Batch("closedsign")
sgb.cyl(0.05, 1.6, (0, 0, 0.8), INK, seg=6)
sgb.box((1.4, 0.06, 0.8), (0, 0, 1.75), YEL)
SIGN = sgb.done()
sgt = STR.sign_text("COURSE", 0.26, (0.05, 0.05, 0.05), (0, -0.04, 1.86), rz=0.0); sgt.parent = SIGN
sgt2 = STR.sign_text("CLOSED", 0.26, (0.05, 0.05, 0.05), (0, -0.04, 1.56), rz=0.0); sgt2.parent = SIGN
SIGN_AT = Vector((-3.2, 4.0, 0))

GL = Vector((0, 4000, 1500)); GLR = 60.0
glb = STR.Batch("globe")
gr = random.Random(5)
for c_ in [(0.5, 0.2, 0.6), (-0.4, 0.4, 0.5), (0.2, -0.6, 0.4), (-0.6, -0.3, 0.3), (0.0, 0.7, -0.3), (0.7, -0.2, -0.2)]:
    cdir = Vector(c_).normalized()
    for j in range(9):
        d = (cdir + Vector((gr.uniform(-0.25, 0.25), gr.uniform(-0.25, 0.25), gr.uniform(-0.25, 0.25)))).normalized()
        glb.ico(gr.uniform(6, 10), tuple(d * (GLR - 4.5)), smat("land", (0.22, 0.55, 0.2), ST))
FL_DIR = Vector((0.15, -0.75, 0.62)).normalized()          # "Florida" on our globe faces the camera; the storm sits on it
for j in range(18):
    a = j * 0.5; r = 1.5 + j * 0.9
    d = (FL_DIR + Vector((math.cos(a), 0, math.sin(a))) * (r / GLR)).normalized()
    glb.ico(2.6, tuple(d * (GLR + 1.5)), STR.glow("storm", (0.95, 0.95, 0.97), 0.8))
GLOBE = glb.done(); GLOBE.location = GL
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=GLR, location=GL)
OCEAN = bpy.context.object; OCEAN.data.materials.append(smat("ocean", (0.08, 0.3, 0.75), ST))
for _p in OCEAN.data.polygons:
    _p.use_smooth = True
stb = STR.Batch("stars")
for j in range(500):
    d = Vector((gr.uniform(-1, 1), gr.uniform(-1, 1), gr.uniform(-1, 1))).normalized()
    stb.ico(gr.uniform(0.6, 1.4), tuple(d * 900), STR.glow("star", (1, 1, 1), 3.0))
STARS = stb.done(); STARS.location = GL
SPECK = STR.Batch("speck"); SPECK.box((2.2, 2.2, 2.2), (0, 0, 0), RED); SPECK = SPECK.done()
SPACE_OBJS = [GLOBE, OCEAN, STARS]


def space_on(on):
    for o in SPACE_OBJS:
        o.location = GL if on else (0, -90000, -90000)


def park(*os_):
    for o in os_:
        o.location = (0, -3000, -500); o.rotation_euler = (0, 0, 0)


# ---------------------------------------------------------------- the swing (torso twist + arms, club along the arm line)
TEE = Vector((0, 0, 0))                          # Tiger's feet; he faces +x, the hole is up +y (to his left)


def swing_pose(th, ex="determined", lean=18, x=None, y=None):
    """th: -1 top of backswing, 0 address/impact, +1 finish"""
    x = TEE.x if x is None else x; y = TEE.y if y is None else y
    lift = max(0.0, abs(th) - 0.25) / 0.75
    arm = (40 + 60 * lift, -39 + 10 * lift)
    tiger.set_face(ex)
    tiger.pose(x, y, 90, armL=arm, armR=arm, elL=5 + 30 * lift * (th < 0), elR=5 + 30 * lift * (th > 0), lean=lean,
               crouch=0.04, knL=12, knR=12)
    tiger.torso.rotation_euler.z += math.radians(95 * th)
    bpy.context.view_layer.update()


def club_from_hands(club, length=1.05, back=0.0):
    WD.settle()
    L, R = tiger.hand_world("L"), tiger.hand_world("R")
    m = (L + R) / 2
    sh = (tiger.limbs["L"]["sh"].matrix_world.translation + tiger.limbs["R"]["sh"].matrix_world.translation) / 2
    el = (tiger.limbs["L"]["el"].matrix_world.translation + tiger.limbs["R"]["el"].matrix_world.translation) / 2
    d = ((m - sh).normalized() * 0.5 + (m - el).normalized() * 0.5).normalized()
    club.location = m - d * 0.11
    club.rotation_mode = "QUATERNION"
    club.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    # never into the turf: if the head would go below the ground, the club is just choked down a touch
    reach = length - 0.11
    if d.z < -0.05 and m.z + d.z * reach < 0.05:
        reach = (m.z - 0.05) / -d.z
    club.scale = (1, 1, (reach + 0.11) / length)
    return m + d * reach


swing_pose(0.0)
_head = club_from_hands(DRIVER)
BALL0 = Vector((_head.x, _head.y + 0.13, 0.085))  # ball on a short tee, just in front of the clubface
TEEPEG = STR.Batch("teepeg"); TEEPEG.cyl(0.012, 0.05, (0, 0, 0.012), WHT, seg=6); TEEPEG = TEEPEG.done(); TEEPEG.location = (BALL0.x, BALL0.y, 0.0)
print(f"[ep16] BALL0={tuple(round(v, 2) for v in BALL0)}", flush=True)


def swing_th(t):
    """address -> backswing -> through impact -> finish"""
    tb, ti = B["back"], B["impact"]
    if t < tb:
        return 0.0
    if t < ti - 0.25:
        return -ease(clamp((t - tb) / (ti - 0.25 - tb - 0.15)))
    if t < ti:
        u = (t - (ti - 0.25)) / 0.25
        return -1 + u * u
    return min(1.0, (t - ti) / 0.3) ** 0.6


# ---------------------------------------------------------------- shared reset
GOLFERS = [tiger, caddie]


def reset(t):
    for p in GOLFERS:
        p.root.location = (0, -3000, -500); p.root.rotation_euler = (0, 0, 0)
    park(DRIVER, BRANCH, BAG, UMB_POLE, GBALL, BIGBALL, CART, COW, GOOSE, FLAGY, SPECK, SIGN, *UMB, *TRAIL)
    DRIVER.rotation_mode = "XYZ"; BRANCH.rotation_mode = "XYZ"
    tornado(t, TOR, False)
    weather(t)
    space_on(False)
    trees(t)
    FLAGO.location = (GC.x, GC.y, 0.04); FLAGO.rotation_euler = (0, 0, 0)
    PINFLAG.location = FLAGO.location + Vector((CUP.x, CUP.y, 2.15)); PINFLAG.rotation_euler = (0, 0, -math.pi / 2 + 0.15 * math.sin(t * 13))


def cam(pos, tgt, lens, amp=0.04, t=0.0, rain=True):
    p, q = Vector(pos), Vector(tgt)
    if amp > 0:                                  # the wind shakes the camera a little, always
        p += Vector((math.sin(t * 17.1), math.sin(t * 13.3 + 1.0), math.sin(t * 19.7 + 2.0))) * amp
        q += Vector((math.sin(t * 11.3 + 0.5), math.sin(t * 15.9 + 1.5), math.sin(t * 9.7 + 2.5))) * amp * 1.5
    look(tuple(p), tuple(q), lens)
    precip(t, p + (q - p).normalized() * 12.0, rain)


def caddie_stand(t, x, y, face, ex="stare"):
    caddie.set_face(ex)
    caddie.pose(x, y, face, lean=-6, armL=(10, 14), elL=20, armR=(15, 14), elR=30)
    WD.settle()
    h = caddie.hand_world("L")
    BAG.location = (h.x, h.y, 0.0); BAG.rotation_euler = (math.radians(12), 0, 0)


CAD = Vector((-1.8, -2.4, 0))                    # caddie behind Tiger on the tee


# ---------------------------------------------------------------- s01: the hook
def s01_hook(t):
    reset(t)
    swing_pose(0.0, "smug" if t > B["refuse"] else "determined", lean=14)
    club_from_hands(DRIVER)
    GBALL.location = BALL0; TEEPEG.location = (BALL0.x, BALL0.y, 0.0)
    caddie_stand(t, CAD.x, CAD.y, 60, "scared")
    if t < B["refuse"] + 0.4:                    # the COURSE CLOSED sign, until the wind takes it
        SIGN.location = SIGN_AT; SIGN.rotation_euler = (0, math.radians(8 * math.sin(t * 9)), 0)
    else:
        u = t - (B["refuse"] + 0.4)
        SIGN.location = SIGN_AT + Vector((14 * u + 6 * u * u, 1.5 * u, 3 * u)); SIGN.rotation_euler = (u * 3, u * 6, u * 2)
    if t < B["wind"]:                            # wide: the course in the storm
        u = ease(t / B["wind"])
        cam(vlerp((6.5, 6.5, 2.8), (5.0, 5.0, 2.2), u), (0.3, 0.0, 1.2), 24, t=t)
    elif t < B["refuse"]:                        # 150 mph
        cam((3.4, 3.2, 1.5), (0.0, 0.2, 1.3), 26, 0.08, t)
    else:                                        # and he refuses to cancel his tee time
        cam((4.2, -1.8, 1.5), (0.0, 0.4, 1.3), 26, t=t)


# ---------------------------------------------------------------- s02: the drive that goes around the planet
def ball_flight(t):
    ti = B["impact"]
    u = t - ti
    # out along +y and up, then the wind grabs it at "grab" and it shoots off to +x and up and away
    p = BALL0 + Vector((0, 58 * u, 22 * u - 2.0 * u * u))
    g_ = max(0.0, t - B["grab"])
    p += Vector((40 * g_ * g_ + 30 * g_, -8 * g_, 25 * g_))
    return p


def back_ball(t):
    """twenty seconds later: it comes in from behind him (-x), at head height"""
    tb = B["bonk"]
    WD.settle()
    hd = tiger.neck.matrix_world @ Vector((0, -0.12 * tiger.s, 0.4 * tiger.s))
    u = tb - t
    return hd + Vector((-30 * u, -3 * u, 4 * u * u))


def s02_drive(t):
    reset(t)
    space = B["planet"] <= t < B["later"]
    weather(t, space)
    space_on(space)
    th = swing_th(t)
    if t < B["later"]:
        swing_pose(th, "hyped" if t > B["impact"] + 0.3 else "determined", lean=18 - 10 * max(0.0, th))
        club_from_hands(DRIVER)
    else:                                        # waiting, then BONK in the back of the head
        tb = B["bonk"]
        if t < tb:
            tiger.set_face("stare")
            tiger.pose(TEE.x, TEE.y, 90, head=-15, armL=(170, 20), elL=95, armR=(10, 15), elR=20)
            club_from_hands(DRIVER) if False else None
            h = tiger.hand_world("R"); DRIVER.rotation_mode = "XYZ"; DRIVER.location = (h.x, h.y, h.z - 1.0); DRIVER.rotation_euler = (0, 0, 0)
        else:
            u = ease(clamp((t - tb) / 0.25))
            tiger.set_face("shocked")
            tiger.pose(TEE.x + 0.35 * u, TEE.y, 90, lean=lerp(0, 32, u) * (1 - 0.5 * clamp((t - tb - 0.4) / 0.4)), head=lerp(0, 30, u), armL=(60, 40), armR=(60, 40),
                       elL=30, elR=30, legL=-20 * u, knL=20 * u)
            h = tiger.hand_world("R"); DRIVER.rotation_mode = "XYZ"; DRIVER.location = (h.x, h.y, h.z - 1.0); DRIVER.rotation_euler = (0, 0, 0)
    caddie_stand(t, CAD.x, CAD.y, 60, "shocked" if t > B["impact"] else "stare")
    TEEPEG.location = (BALL0.x, BALL0.y, 0.0)
    if t < B["impact"]:
        GBALL.location = BALL0
    elif t < B["planet"]:
        GBALL.location = ball_flight(t)
    elif t >= B["later"] and t < B["bonk"] + 0.9:
        if t < B["bonk"]:
            GBALL.location = back_ball(t)
        else:                                    # pops off his head, up and away
            WD.settle()
            u = t - B["bonk"]
            hb = back_ball(B["bonk"] - 1e-4)
            GBALL.location = hb + Vector((-1.5 * u, 0, 4.5 * u - 4.9 * u * u))
    if space:                                    # around the entire planet
        u = (t - B["planet"]) / (B["later"] - B["planet"])
        for k, o in enumerate([BIGBALL] + TRAIL):
            uu = u - k * 0.012
            if uu < 0:
                o.location = (0, -3000, -500); continue
            a = -0.35 + uu * TAU * 1.0
            r = GLR + 30
            o.location = GL + Vector((r * math.cos(a), -18 * math.sin(a) - 10, r * 0.42 * math.sin(a)))
        cam(GL + Vector((0, -300, 50)), GL + Vector((0, 0, 4)), 40, 0.0, t, rain=False)
        return
    if t < B["impact"] + 0.25:                   # first hole: the swing
        cam((BALL0.x + 2.6, TEE.y - 2.4, 1.0), (TEE.x + 0.3, TEE.y + 0.2, 1.0), 24, t=t)
    elif t < B["planet"]:                        # rips it, the wind grabs it
        b = GBALL.location
        u = ease(clamp((t - B["impact"]) / 0.7))
        cam((TEE.x + 1.6, TEE.y - 6.0, 1.6), tuple(vlerp((TEE.x + 1, TEE.y + 8, 3.0), tuple(b), u)), 22, t=t)
    elif t < B["bonk"] - 0.7:                    # twenty seconds later
        cam((TEE.x + 4.6, TEE.y + 1.8, 1.6), (TEE.x, TEE.y, 1.45), 30, t=t)
    else:                                        # in the back of the head (side on, ball comes in from screen left)
        cam((TEE.x + 0.2, TEE.y + 4.4, 1.7), (TEE.x - 0.4, TEE.y, 1.6), 30, t=t)


# ---------------------------------------------------------------- s03: the caddie leaves by umbrella
def umbrella(open_, top, tilt=0.0):
    """open_ 0..1, canopy apex at top"""
    UMB_POLE.location = top - Vector((0, 0, 0.5)); UMB_POLE.rotation_euler = (0, tilt, 0)
    Mt = Matrix.Translation(top) @ Matrix.Rotation(tilt, 4, "Y")
    for k, o in enumerate(UMB):
        a0 = TAU * k / 8
        fold = lerp(math.radians(80), 0.0, open_)
        o.matrix_world = Mt @ Matrix.Rotation(a0, 4, "Z") @ Matrix.Rotation(fold, 4, "Y") @ Matrix.Rotation(-a0, 4, "Z")


def caddie_fly(t):
    tl = B["lift"]
    u = max(0.0, t - tl)
    pos = Vector((CAD.x, CAD.y, 0)) + Vector((10 * u + 4 * u * u, 2.5 * u, 2.5 * u * u + 5 * u))
    return pos


def s03_caddie(t):
    space = t >= B["florida"]
    reset(t)
    weather(t, space)
    space_on(space)
    tiger.set_face("stare" if t < B["lift"] + 0.3 else "shocked")
    tiger.pose(TEE.x, TEE.y, 200 if t > B["lift"] else 120, head=-20 if t > B["lift"] + 0.4 else 0, armL=(10, 15), armR=(10, 15), elL=20, elR=20)
    WD.settle(); h = tiger.hand_world("R"); DRIVER.location = (h.x, h.y, h.z - 1.0)
    p = caddie_fly(t)
    up = ease(clamp((t - B["umb"]) / 0.5))
    fl_ = t > B["lift"]
    caddie.set_face("scared" if fl_ else "determined")
    sw = 10 * math.sin(t * 7) if fl_ else 0.0
    caddie.pose(p.x, p.y, 60, z=p.z, armR=(lerp(15, 10, up), lerp(14, 165, up)), elR=lerp(30, 8, up), armL=(10, 14), elL=20,
                legL=-20 + sw if fl_ else 0, legR=20 - sw if fl_ else 0, knL=30 if fl_ else 0, knR=30 if fl_ else 0)
    WD.settle()
    hR, hL = caddie.hand_world("R"), caddie.hand_world("L")
    umbrella(ease(clamp((t - B["umb"]) / 0.45)), hR + Vector((0, 0, 0.9 * up + 0.25)), math.radians(14) if fl_ else 0.0)
    BAG.location = (hL.x, hL.y, hL.z - 0.75 if fl_ else 0.0); BAG.rotation_euler = (math.radians(12), 0, 0)
    if space:                                    # last seen over Florida
        u = (t - B["florida"]) / (B["s04"] - B["florida"])
        park(caddie.root)
        for o in UMB + [UMB_POLE, BAG]:
            o.location = (0, -3000, -500)
        SPECK.location = GL + FL_DIR * (GLR + 4.0) + Vector((3 * u, 0, 2 * u))
        cam(GL + FL_DIR * (GLR + 120) + Vector((0, -10, -6)), GL + FL_DIR * GLR, 50, 0.0, t, rain=False)
        return
    if t < B["lift"]:                            # opens an umbrella
        cam((CAD.x + 3.6, CAD.y - 4.2, 1.6), (CAD.x, CAD.y, 1.5), 26, t=t)
    elif t < B["gone"] + 0.3:                    # bad idea
        cam((CAD.x + 3.6, CAD.y - 4.2, 1.6), tuple(p + Vector((0, 0, 1.5))), 26, t=t)
    else:                                        # he's gone
        cam((TEE.x - 2.0, TEE.y - 4.0, 1.4), (TEE.x + 6.0, TEE.y + 2.0, 6.0), 22, t=t)


# ---------------------------------------------------------------- s04: the green (branch putter, flying cart + cow, tornado)
TG = GC + Vector((CUP.x + 0.5, CUP.y - 4.6, 0))   # Tiger on the green, facing +x, the cup up +y
PUT_BALL = None


def putt_pose(t, x=None, y=None, stroke=0.0, ex="determined"):
    x = TG.x if x is None else x; y = TG.y if y is None else y
    tiger.set_face(ex)
    tiger.pose(x, y, 90, armL=(32, -36), armR=(32, -36), elL=8, elR=8, lean=28, crouch=0.04, knL=10, knR=10)
    tiger.torso.rotation_euler.z += math.radians(18 * stroke)
    bpy.context.view_layer.update()
    return club_from_hands(BRANCH, 1.15)


_pb = putt_pose(0)
PUT_BALL = Vector((_pb.x, _pb.y + 0.12, 0.13))


def putt_ball(t):
    tp = B["putt"]
    if t < tp:
        return PUT_BALL
    u = t - tp
    tt = B["tornado"] - tp
    if u < tt:                                   # starts toward the cup, the wind bends it hard right
        k = u / tt
        return PUT_BALL + Vector(((TOR.x - 2.5 - PUT_BALL.x) * k ** 1.8, 1.2 * math.sin(math.pi * k * 0.7) + (TOR.y - PUT_BALL.y) * k ** 2.2 * 0.9, 0))
    v = u - tt                                   # into the tornado: spiral up
    a = v * 5
    r = 2.0 + v * 2
    return TOR + Vector((r * math.cos(a), r * math.sin(a), 0.2 + v * 9))


def flyer(o, t, t0, y, z, spin):
    u = t - t0
    if u < 0 or u > 2.0:
        o.location = (0, -3000, -500); return
    o.location = (-22 + 28 * u, y, z + 1.2 * math.sin(u * 3))
    o.rotation_euler = (u * spin[0], u * spin[1], u * spin[2])


def s04_putt(t):
    reset(t)
    tornado(t, TOR)
    st = 0.0
    if t > B["putt"] - 0.5:
        st = -ease(clamp((t - (B["putt"] - 0.5)) / 0.4)) if t < B["putt"] - 0.1 else lerp(-1, 0.8, clamp((t - (B["putt"] - 0.1)) / 0.15))
    ex = "determined" if t < B["putt"] + 0.3 else ("shocked" if t < B["tornado"] else "sad")
    putt_pose(t, stroke=st, ex=ex)
    GBALL.location = putt_ball(t)
    flyer(CART, t, B["cart"] - 0.2, GC.y + 15, 6.5, (4, 1, 2))
    flyer(COW, t, B["cow"] - 0.2, GC.y + 13, 5.0, (2, 5, 1))
    if t < B["cart"] - 0.1:                      # so Tiger putts with a tree branch
        cam((TG.x + 3.4, TG.y - 2.2, 1.3), (TG.x + 0.3, TG.y + 0.2, 0.9), 26, t=t)
    elif t < B["putt"] - 0.6:                    # a golf cart flies by. a cow flies by.
        cam((TG.x + 1.0, TG.y - 5.0, 1.3), (TG.x + 2.0, TG.y + 12.0, 4.8), 22, t=t)
    elif t < B["putt"] + 1.2:                    # the putt
        cam((TG.x + 2.8, TG.y + 1.0, 0.5), (TG.x + 0.6, TG.y, 0.4), 26, t=t)
    else:                                        # sideways... into a tornado
        cam((TG.x - 4.0, TG.y - 10.0, 3.0), (lerp(TG.x + 4, TOR.x, clamp((t - B["putt"] - 1.2) / 1.5)), TG.y + 6, 6.0), 20, t=t)


# ---------------------------------------------------------------- s05: the goose ref, blown in backwards
GS_LAND = GC + Vector((CUP.x - 3.4, CUP.y - 3.0, 0))


def goose_in(t):
    t0, tl = B["goose"], B["backw"] + 0.6
    u = clamp((t - t0) / (tl - t0))
    x = lerp(GS_LAND.x - 22, GS_LAND.x, ease(u))
    z = (1 - ease(u)) * 3.0 + 0.4 * math.sin(math.pi * u) * abs(math.sin(t * 8))
    waddle(GOOSE, t, x, GS_LAND.y, 90, speed=0.0 if u < 1 else 0.0, honk=t > B["penalty"] - 0.2 and t < B["penalty"] + 0.8)
    GOOSE.location.z = z
    GOOSE.rotation_euler.x += math.radians(-14 * (1 - ease(u)))           # nose down into the glide
    GOOSE.rotation_euler.y += math.radians(10 * math.sin(t * 7) * (1 - u))  # buffeted by the gusts


def s05_goose(t):
    reset(t)
    tornado(t, TOR)
    tiger.set_face("shocked" if t < B["penalty"] else "sad")
    tiger.pose(TG.x, TG.y, 270 if t > B["goose"] + 1.0 else 90, armL=(10, 15), armR=(10, 15), elL=20, elR=20, lean=-4)
    club_from_hands(BRANCH, 1.15) if False else None
    WD.settle(); h = tiger.hand_world("R"); BRANCH.location = (h.x, h.y, h.z - 1.12)
    goose_in(t)
    tp = B["penalty"]
    if t > tp:                                   # throws the flag... and the wind takes it
        u = t - tp
        WD.settle()
        bk = GOOSE.matrix_world @ Vector((0, 0.66, 1.1))
        FLAGY.location = bk + Vector((8 * u + 3 * u * u, 0.5 * u, 2.5 * u)); FLAGY.rotation_euler = (u * 7, u * 5, u * 3)
    if t < B["backw"] - 0.4:                     # the goose ref blows in
        cam((GS_LAND.x - 3.0, GS_LAND.y - 7.0, 1.6), (GOOSE.location.x, GS_LAND.y, 1.4), 22, t=t)
    elif t < tp:                                 # flying backwards
        cam((GS_LAND.x + 1.0, GS_LAND.y - 3.8, 0.7), (GOOSE.location.x, GS_LAND.y, 0.8), 28, t=t)
    else:                                        # two stroke penalty
        cam((GS_LAND.x + 2.0, GS_LAND.y - 8.0, 1.2), ((GS_LAND.x + TG.x) / 2, GS_LAND.y - 0.8, 0.9), 24, t=t)


# ---------------------------------------------------------------- s06: finishes anyway; the tornado takes the green
TOR2 = Vector((16.0, 176.0, 0))


def s06_end(t):
    reset(t)
    base = TOR.lerp(TOR2, ease(clamp((t - B["s06"]) / 1.6)))
    tornado(t, base)
    tt = B["tapin"]
    tx, ty = CUPW.x - 0.5, CUPW.y - 0.75
    st = -0.6 + 0.8 * ease(clamp((t - (tt - 0.25)) / 0.2)) if t > tt - 0.25 else 0.0
    bp = putt_pose(t, tx, ty, stroke=st if t < B["rip"] else 0.0, ex="smug" if t < B["rip"] else ("shocked" if t < B["final"] else "stare"))
    # the tap-in
    b0 = Vector((tx + (PUT_BALL.x - TG.x), ty + (PUT_BALL.y - TG.y), 0.13))
    if t < tt:
        GBALL.location = b0
    else:
        u = clamp((t - tt) / 0.35)
        GBALL.location = b0.lerp(Vector((CUPW.x, CUPW.y, 0.13)), u) - Vector((0, 0, 0.18 * clamp((t - tt - 0.35) / 0.1)))
    # the tornado rips the green out from under him (he's left standing on the dirt)
    tr = B["rip"]
    if t > tr:
        u = t - tr
        g0 = Vector((GC.x, GC.y, 0.04))
        if u < 0.35:                             # tablecloth yank: slides out toward the tornado, flat, under his feet
            k = ease(u / 0.35)
            loc = g0 + Vector((15.0 * k, 0, 0.0)); rot = Matrix.Identity(4)
        else:                                    # then it peels up and spirals up the funnel, spinning
            v = u - 0.35
            k = 1 - math.exp(-v * 1.2)
            ang = v * 2.2
            r_ = lerp(15.0, 9.0, k) + v * 1.5
            loc = Vector((base.x, base.y, 0)) + Vector((-r_ * math.cos(ang), -r_ * math.sin(ang) * 0.6, 0.04 + 7.0 * v * v + 2.0 * v))
            loc = Vector((lerp(g0.x + 15.0, loc.x, min(1.0, v * 2.0)), lerp(g0.y, loc.y, min(1.0, v * 2.0)), loc.z))
            tilt = min(1.2, v * 1.6)
            rot = Matrix.Rotation(-tilt, 4, "Y") @ Matrix.Rotation(v * 3.0, 4, "Z")   # near edge peels UP, then it spins
            loc.z = max(loc.z, GR_R * math.sin(tilt) + 0.15)                          # never dips an edge into the ground
        FLAGO.matrix_world = Matrix.Translation(loc) @ rot
        bpy.context.view_layer.update()
        PINFLAG.location = FLAGO.matrix_world @ Vector((CUP.x, CUP.y, 2.15))
        GBALL.location = (0, -3000, -500)
    if t < tr:                                   # Tiger finishes anyway
        cam((tx + 3.0, ty - 2.6, 1.2), (CUPW.x, CUPW.y, 0.4), 26, t=t)
    elif t < B["final"]:                         # ...and the green goes
        cam((GC.x - 14.0, GC.y - 22.0, 6.0), (GC.x + 4.0, GC.y, 5.0), 20, t=t)
    elif t < B["course"]:                        # final score: Tiger, three under
        cam((tx + 3.0, ty - 3.4, 1.5), (tx, ty, 1.3), 26, t=t)
    else:                                        # the golf course? missing.
        u = ease((t - B["course"]) / (DUR - B["course"]))
        cam(vlerp((GC.x - 10.0, GC.y - 40.0, 18.0), (GC.x - 12.0, GC.y - 48.0, 26.0), u), (GC.x + 2.0, GC.y + 4.0, 2.0), 22, t=t)


SHOTS = [
    ("s01_hook", 0.0, B["s02"], s01_hook, False),
    ("s02_drive", B["s02"], B["s03"], s02_drive, False),
    ("s03_caddie", B["s03"], B["s04"], s03_caddie, False),
    ("s04_putt", B["s04"], B["s05"], s04_putt, False),
    ("s05_goose", B["s05"], B["s06"], s05_goose, False),
    ("s06_end", B["s06"], DUR, s06_end, False),
]

if __name__ == "__main__":
    run(SHOTS, DUR)
