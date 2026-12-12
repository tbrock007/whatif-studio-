"""Ep52: What if Ray Lewis hit the goose ref so hard it broke the graphics?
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
from goose import goose_template, hero_goose, waddle
from street import sign_text
import random as _rnd
import random
TAU = 2 * math.pi

TM = json.load(open(os.path.join(HERE, "timing.json"))) if os.path.exists(os.path.join(HERE, "timing.json")) else [dict(end=40.0)]
DUR = TM[-1]["end"] + 0.8
WD.CAM.data.clip_end = 3000
WD.ball.hide_render = True
for _c in WD.ball.children_recursive:
    _c.hide_render = True
WD.ball.location = (0, -3000, -500)
_R = _rnd.Random(52)
JGR, JWH = (0.07, 0.3, 0.2), (0.97, 0.97, 0.97)                  # Jets green, white
OGR, OGD = (0.1, 0.27, 0.18), (1.0, 0.72, 0.1)                   # Green Bay-ish green, gold
OPP1, OPP2 = (0.15, 0.2, 0.3), (0.9, 0.9, 0.92)
GRN, GLD, WHT_, RED_ = (0.09, 0.3, 0.2), (0.98, 0.74, 0.12), (0.97, 0.97, 0.97), (0.78, 0.08, 0.1)
BLK = (0.07, 0.07, 0.08)
_before = set(bpy.data.objects)
RPU = (0.2, 0.09, 0.42)
build_field(endzone=RPU, crowd_cols=[RPU, BLK, WHT_, RPU, (0.2, 0.2, 0.22), RPU])


def merge_static(objs, name):
    objs = [o for o in objs if o.name in bpy.data.objects and o.parent is None and o.type in ("MESH", "FONT") and not o.hide_render]
    if len(objs) < 2:
        return
    for o in bpy.data.objects:
        o.select_set(False)
    fonts = [o for o in objs if o.type == "FONT"]
    if fonts:
        with bpy.context.temp_override(selected_objects=fonts, selected_editable_objects=fonts, active_object=fonts[0], object=fonts[0]):
            bpy.ops.object.convert(target="MESH")
    objs = [bpy.data.objects[o.name] for o in objs if o.name in bpy.data.objects]
    with bpy.context.temp_override(selected_objects=objs, selected_editable_objects=objs, active_object=objs[0], object=objs[0]):
        bpy.ops.object.join()
    objs[0].name = name


def crowd_with_hole(rows=10, density=0.5):
    items = []

    def fan(x, y, z):
        rz = -math.atan2(0 - x, 0 - y)
        R = Matrix.Rotation(rz, 4, "Z")
        items.append((random.choice(WD._fan_body), Matrix.Translation((x, y, z)) @ R))
        items.append((random.choice(WD._fan_head), Matrix.Translation((x, y, z + 0.44 + random.uniform(-0.02, 0.04))) @ R))
    for sgn in (-1, 1):
        for r in range(rows):
            x = sgn * (HW + 6 + r * 0.9)
            y = -(GL + EZ) - 4
            while y < GL + EZ + 4:
                if random.random() < density:
                    fan(x + random.uniform(-0.1, 0.1), y + random.uniform(-0.1, 0.1), 0.5 + r * 0.5)
                y += 0.8
    for sgn in (-1, 1):
        for r in range(rows):
            y = sgn * (GL + EZ + 7 + r * 0.9)
            x = -HW - 12
            while x < HW + 12:
                if random.random() < density :
                    fan(x + random.uniform(-0.1, 0.1), y, 0.5 + r * 0.5)
                x += 0.8
    return merge_instances("crowd", items)


random.seed(50)
CROWD = crowd_with_hole(rows=10, density=0.5)
CROWD.visible_shadow = False
_tmpl = set(getattr(WD, "_fan_body", [])) | set(getattr(WD, "_fan_head", []))
merge_static([o for o in bpy.data.objects if o not in _before and o not in _tmpl and o is not CROWD], "field_static")
SC = bpy.context.scene
wn = SC.world.node_tree.nodes["Background"]
wn.inputs[0].default_value = (0.42, 0.68, 0.95, 1); wn.inputs[1].default_value = 0.6
for o in bpy.data.objects:
    if o.type == "LIGHT" and o.data.type == "AREA":
        o.hide_render = True; o.data.energy = 0.0


def V(x, y, z=0.0):
    return Vector((x, y, z))


def M(name, col, gloss=False):
    return smat(name, col, "slab", gloss=gloss)


INK = M("ink", (0.03, 0.03, 0.035)); WHT = M("white", (0.96, 0.96, 0.96))
STEEL = M("steel", (0.62, 0.64, 0.68), gloss=True)

# ================================================================ props
POWM = STR.glow("pow", (1.0, 0.95, 0.4), 5.0, alpha=0.9)
POW = ico("powburst", 0.3, (0, -3000, -500), POWM, None, 1); POW.visible_shadow = False
SMOKEM = STR.glow("smoke", (0.72, 0.62, 0.48), 0.8, alpha=0.75)
SMOKE = [ico(f"smoke{k}", 0.4, (0, -3000, -500), SMOKEM, None, 1) for k in range(12)]
for o in SMOKE:
    o.visible_shadow = False
STARS = [ico(f"star{k}", 0.06, (0, -3000, -500), STR.glow("starm", (1.0, 0.9, 0.2), 4.0), None, 1) for k in range(3)]

# ================================================================ helpers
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


def stand(g, p, face, ex="smug", z=0.0, **kw):
    g.set_face(ex)
    g.pose(p.x, p.y, face, **kw)
    if z:
        g.root.location.z = z


def seat_hips(g, p):
    WD.settle()
    h = g.hips.matrix_world.translation
    g.root.location += p - h
    g._z = 1.0
    WD.settle()


def sit_at(g, p, face, ex=None, lean=0, armL=(25, 15), armR=(25, 15), elL=40, elR=40, head=0, legs=-85, **kw):
    if ex:
        g.set_face(ex)
    g.pose(p.x, p.y, face, z=0.5, legL=legs, legR=legs, knL=85, knR=85, lean=lean, armL=armL, armR=armR, elL=elL, elR=elR, head=head, **kw)
    seat_hips(g, p)


def floor_snap(g, z=0.0):
    WD.settle()
    lo = min((ob.matrix_world @ Vector(c)).z for ob in g.root.children_recursive if ob.type == "MESH" and ob.visible_get() for c in ob.bound_box)
    g.root.location.z += z - lo
    WD.settle()


def lie(g, x, y, face, ex="flop", arms=(10, 70), legs=(0, 0), z=0.0):
    g.set_face(ex)
    g.pose(0, 0, 0, armL=arms, armR=arms, elL=10, elR=10, legL=legs[0], legR=legs[1], knL=10, knR=10)
    g._z = 1.0
    r = g.root; r.rotation_mode = "XYZ"
    r.rotation_euler = Euler((-math.pi / 2 * 0.985, 0, -math.radians(face)), "XYZ")
    r.location = (x, y, 0)
    floor_snap(g, z)


def walk(g, p, face, t, ex="smug", speed=7.0, amp=22, run=False):
    s_ = math.sin(t * speed)
    if run:
        amp = 40; s_ = math.sin(t * speed * 1.6)
    g.set_face(ex)
    g.pose(p.x, p.y, face, legL=amp * s_, legR=-amp * s_, knL=max(0, -s_) * 45 + 5, knR=max(0, s_) * 45 + 5,
           armL=(-amp * s_ * 0.9, 8), armR=(amp * s_ * 0.9, 8), elL=30 if run else 15, elR=30 if run else 15, lean=12 if run else 0)


def arms_up(g, p, face, ex="hyped", t=0.0, z=0.0):
    w = 8 * math.sin(t * 11)
    g.set_face(ex)
    g.pose(p.x, p.y, face, armL=(0, 150 + w), armR=(0, 150 - w), elL=15, elR=15, lean=-6, head=-12, legL=-4, legR=4)
    if z:
        g.root.location.z = z; WD.settle()


def tuck(g, p, face, rot=0.0):
    """cannonball: knees to chest, arms hugging them"""
    g.set_face("hyped")
    g.pose(0, 0, 0, legL=-100, legR=-100, knL=120, knR=120, armL=(70, -10), armR=(70, -10), elL=80, elR=80, lean=25)
    g._z = 1.0
    r = g.root; r.rotation_mode = "XYZ"; r.rotation_euler = (rot, 0, -math.radians(face)); r.location = p
    WD.settle()


def hold(o, g, side="R", off=(0, 0, -0.02), rot=(0, 0, 0)):
    WD.settle()
    o.matrix_world = g.limbs[side]["hand"].matrix_world @ Matrix.Translation(off) @ Euler(rot).to_matrix().to_4x4()


def hold2(o, g, fwd=0.32, z=1.2, face=0.0):
    """held in front with both hands (book, calculator, contract)"""
    WD.settle()
    hL = g.limbs["L"]["hand"].matrix_world.translation; hR = g.limbs["R"]["hand"].matrix_world.translation
    o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, -math.radians(face)); o.location = (hL + hR) / 2 + V(0, 0, 0.12)


def impact(t, t_hit, p, size=1.0, dur=0.25):
    a = t - t_hit
    if not (0 <= a < dur) or p is None:
        return
    k = a / dur
    POW.location = p; sc = (0.5 + 1.2 * k) * size; POW.scale = (sc * (1 - k * 0.5),) * 3


def puffs(t, t0, p, n=10, spread=1.5, life=1.4, size=1.0):
    for k, o in enumerate(SMOKE[:n]):
        a = t - t0 - k * 0.02


def ko_stars(t, head, r=0.32):
    for k, o in enumerate(STARS):
        a = t * 6.0 + k * TAU / 3
        o.location = head + V(r * math.cos(a), r * math.sin(a), 0.32 + 0.04 * math.sin(t * 14 + k)); o.scale = (1.4,) * 3


# ================================================================ timing straight from the aligned words
WJ = json.load(open(os.path.join(HERE, "words.json"))) if os.path.exists(os.path.join(HERE, "words.json")) else {}
LS = {ln["id"]: ln["start"] for ln in TM if "id" in ln}


def W(lid, word, nth=0):
    """global start time of the nth word in a line containing `word` (case-insensitive)"""
    hits = [s for s, e, w in WJ.get(lid, []) if word.lower() in w.lower()]
    return LS[lid] + hits[min(nth, len(hits) - 1)] if hits else LS.get(lid, 0.0)


def L(lid):
    return LS[lid]


# ================================================================ cast
FACES = ("determined", "shocked", "hyped", "smug", "sad", "scared", "stern", "flop", "bored", "stare")
SKINS = [(0.36, 0.23, 0.15), (0.93, 0.77, 0.64), (0.6, 0.42, 0.3), (0.45, 0.3, 0.2)]


def BG(name, h, kit, look, faces=FACES):
    g = Goof(name, h, kit, look, faces=faces)
    blockify(g, kit, look)
    return g


def RK(n):
    return dict(football=True, helmet=BLK, helmet_stripe=RPU, jersey=RPU, trim=WHT_, shorts=BLK, socks=RPU, shoes=BLK, sleeves=True, number=n)


def WK(n):
    return dict(football=True, helmet=(0.85, 0.85, 0.88), helmet_stripe=(0.75, 0.1, 0.1), jersey=WHT_, trim=(0.75, 0.1, 0.1), shorts=(0.85, 0.85, 0.88), socks=WHT_, shoes=BLK, sleeves=True, number=n)


RAY = BG("ray", 1.95, RK(52), dict(skin=SKINS[0], build=1.75), FACES)
RB = BG("rb", 1.8, WK(28), dict(skin=SKINS[3], build=1.2), ("determined", "shocked", "scared", "flop"))
TM8 = [BG(f"tm{k}", 1.9, RK(n), dict(skin=SKINS[(2, 1, 3)[k]], build=1.5), FACES) for k, n in enumerate((92, 20, 55))]
PEOPLE = [RAY, RB] + TM8
WD.settle()

REFT = goose_template("refgoose_tpl", ref=True)
GOOSE = hero_goose(REFT, "goose")
REFT.location = (0, -3000, -500)
_bk = M("refstripe", (0.04, 0.04, 0.05))
for k in range(9):
    y_ = -0.36 + k * 0.09
    f = max(0.0, 1 - (y_ / 0.44) ** 2) ** 0.5
    if f <= 0.05:
        continue
    d = cyl(1.0, 0.045, (0, y_, 0.58), _bk, GOOSE, 16); d.rotation_euler = (math.pi / 2, 0, 0); d.scale = (0.262 * f + 0.006, 0.242 * f + 0.006, 1.0)
GOOSE.location = (0, -3000, -500)

FLAGM = M("flag", (1.0, 0.82, 0.05))
FLAG = cube((0.16, 0.16, 0.03), (0, -3000, -500), FLAGM, None)
FEATH = [cube((0.03, 0.12, 0.006), (0, -3000, -500), M("feather", (0.55, 0.5, 0.45)), None) for _ in range(10)]
PROPS = [POW, *SMOKE, *STARS, FLAG, *FEATH]
BASESC = {o.name: tuple(o.scale) for o in PROPS}


# ================================================================ helpers
def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    park(*PROPS, GOOSE)
    GOOSE.rotation_mode = "XYZ"; GOOSE.rotation_euler = (0, 0, 0)
    for o in PROPS:
        o.scale = BASESC[o.name]; o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0)


def head_pos(g):
    return head_of(g)


GP = V(0.0, 0.0)            # goose spot (faces -y toward Ray)
RP = V(0.0, -2.3)           # Ray spot (faces +y toward goose)


def goose_head():
    WD.settle()
    return GOOSE.matrix_world @ V(0, 0.43, 1.16)


def goose_at(t, p, face, honk=False, speed=0.0, s=1.4, shake=0.0):
    waddle(GOOSE, t, p.x, p.y, face, speed=speed, s=s, honk=honk)
    if shake:
        GOOSE.location.x += shake * math.sin(t * 70)


def ray_stare(t, ex="stern"):
    stand(RAY, RP, 0, ex, crouch=0.12, armL=(25, 20), armR=(25, -20), elL=60, elR=60)


def teammates(t, ex="hyped"):
    for k, g in enumerate(TM8):
        stand(g, RP + V(-2.6 + k * 2.6 + (0.9 if k == 1 else 0), -2.4 - (k % 2) * 0.6), 0, ex,
              armL=(150, 20) if ex == "hyped" else (20, 10), armR=(150, -20) if ex == "hyped" else (20, 10))


def two_cam(t, push=0.0):
    c = (RP + GP) / 2
    cam(V(4.6 - push, c.y + 0.5, 1.6), V(c.x, c.y, 1.0), 24)


# ================================================================ shots
def s00_hook(t):
    reset(t)
    ray_stare(t, "stern"); teammates(t, "stern")
    goose_at(t, GP, 180, shake=0.02)
    u = ease(clamp(t / 4.5))
    c = (RP + GP) / 2
    cam(V(lerp(9.0, 4.6, u), c.y + lerp(3.0, 0.5, u), lerp(3.5, 1.6, u)), V(c.x, c.y, 1.0), 24)


def s01_flag(t):
    reset(t)
    tflag, tscary = W("01_flag", "flag"), W("01_flag", "scary")
    teammates(t, "shocked" if t > tflag else "stern")
    goose_at(t, GP, 180, honk=abs(t - tflag) < 0.4)
    ray_stare(t, "shocked" if t > tscary - 0.2 else "stern")
    if t > tflag - 0.3:                                              # flag tossed, lands at Ray's feet
        u = clamp((t - tflag + 0.3) / 0.7)
        FLAG.location = WD.ball_arc(goose_head() + V(0, -0.2, -0.3), RP + V(0.2, 0.55, 0.02), u, 1.4)
        FLAG.rotation_euler = (u * 9, u * 5, 0) if u < 1 else (0, 0, 0.4)
    if t < tscary - 0.3:
        two_cam(t)
    else:                                                            # close on Ray: too scary
        hd = head_pos(RAY); cam(hd + V(1.4, 1.9, 0.0), hd + V(0, 0, -0.15), 30, amp=0.02, t=t)


def ray_dance(t, t0):
    """big shimmy: alternating knees, arms pumping, hips low"""
    a = (t - t0) * 9.0
    sw = math.sin(a); sw2 = math.sin(a * 2)
    RAY.set_face("hyped")
    RAY.pose(RP.x + 0.08 * sw, RP.y, 0 + 18 * sw, crouch=0.35 + 0.1 * sw2, lean=15,
             legL=25 + 20 * sw, legR=25 - 20 * sw, knL=50 + 30 * max(0, sw), knR=50 + 30 * max(0, -sw),
             armL=(70 + 40 * sw, 40), armR=(70 - 40 * sw, -40), elL=90, elR=90, head=10 * sw2)


def s02_dance(t):
    reset(t)
    tdance, tran = W("02_dance", "dance"), W("02_dance", "ran")
    FLAG.location = RP + V(0.2, 0.55, 0.02); FLAG.rotation_euler = (0, 0, 0.4)
    teammates(t, "hyped" if t > tdance else "stern")
    if t < tdance - 0.2:
        ray_stare(t, "smug")
    else:
        ray_dance(t, tdance)
    goose_at(t, GP, 180, shake=0.05 if t > tdance else 0.0)
    if t < tran - 0.3:
        c = (RP + GP) / 2
        cam(V(2.4, RP.y + 2.4, 1.5), V(RP.x, RP.y, 1.0), 26, amp=0.03 if t > tdance else 0.0, t=t)
    else:                                                            # the goose should've ran
        hp = goose_head(); cam(hp + V(-1.4, -1.9, 0.1), hp + V(0, 0, -0.15), 28, amp=0.03, t=t)


def s03_hit(t):
    reset(t)
    thard, tcrack = W("03_hit", "hard"), W("03_hit", "cracks")
    thit = thard
    start = RP + V(0, -1.5)
    teammates(t, "stern")
    if t < thit - 0.8:                                               # Ray in his stance, goose oblivious
        stand(RAY, start, 0, "determined", crouch=0.45, lean=35, armL=(60, 15), armR=(60, -15), elL=30, elR=30)
        goose_at(t, GP, 90)
    elif t < thit:                                                   # charge
        u = (t - thit + 0.8) / 0.8
        walk(RAY, start.lerp(GP + V(0, -0.7), u), 0, t, "determined", run=True)
        goose_at(t, GP, 90)
    else:                                                            # contact: goose launched
        a = clamp((t - thit) / 1.4)
        stand(RAY, GP + V(0, -0.5), 0, "hyped", crouch=0.3, lean=30, armL=(90, 10), armR=(90, -10), elL=20, elR=20)
        gp = GP.lerp(GP + V(0.5, 9.0), a)
        goose_at(t, gp, 180)
        GOOSE.location.z = 3.2 * math.sin(math.pi * a)
        GOOSE.rotation_euler = (a * 16, a * 4, 0)
        impact(t, thit, GP + V(0, 0, 1.0), 1.4)
        for k, o in enumerate(FEATH):                                # feathers everywhere
            b = clamp((t - thit) / 2.0)
            ang = k * 2.4
            o.location = GP + V(math.cos(ang) * 2.2 * b, math.sin(ang) * 2.2 * b + 1.0 * b, 1.0 + 1.6 * b - 1.4 * b * b)
            o.rotation_euler = (t * 4 + k, t * 3, k)
    if t < thit:                                                     # behind the goose: Ray charging straight at us
        cam(V(1.9, 2.4, 1.25), V(-0.5, -2.6, 1.0), 24, amp=0.02 if t > thit - 0.8 else 0.0, t=t)
    else:
        WD.settle()
        g = GOOSE.matrix_world.translation if t > thit else GP
        cam(V(3.6, -0.8, 1.4), V(g.x * 0.6, g.y * 0.6, 1.0 + 0.6 * g.z), 20, amp=0.08 if t > thit else 0.0, t=t)


SHOTS_ = [("s00_hook", None, s00_hook), ("s01_flag", "01_flag", s01_flag), ("s02_dance", "02_dance", s02_dance), ("s03_hit", "03_hit", s03_hit)]
_st = [0.0 if l is None else L(l) - 0.12 for n, l, f in SHOTS_]
BLOCKY_END = L("04_real") - 0.12
SHOTS = [(n, _st[i], _st[i + 1] if i + 1 < len(_st) else BLOCKY_END, f, False) for i, (n, l, f) in enumerate(SHOTS_)]
if __name__ == "__main__":
    run(SHOTS, BLOCKY_END)
