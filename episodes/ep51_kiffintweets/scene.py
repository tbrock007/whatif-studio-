"""Ep51: What if Lane Kiffin called every play on Twitter?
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
_R = _rnd.Random(51)
LPU, LGD = (0.27, 0.11, 0.48), (0.98, 0.76, 0.16)                 # LSU purple, gold
OGR, OGD = (0.1, 0.27, 0.18), (1.0, 0.72, 0.1)                   # Green Bay-ish green, gold
OPP1, OPP2 = (0.15, 0.2, 0.3), (0.9, 0.9, 0.92)
GRN, GLD, WHT_, RED_ = (0.09, 0.3, 0.2), (0.98, 0.74, 0.12), (0.97, 0.97, 0.97), (0.78, 0.08, 0.1)
BLK = (0.07, 0.07, 0.08)
_before = set(bpy.data.objects)
build_field(endzone=LPU, crowd_cols=[LPU, LGD, WHT_, LPU, (0.2, 0.2, 0.22), LGD])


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


random.seed(51)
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
SKINS = [(0.36, 0.23, 0.15), (0.93, 0.77, 0.64), (0.6, 0.42, 0.3), (0.45, 0.3, 0.2), (0.9, 0.73, 0.6), (0.75, 0.55, 0.4)]
ORD, OWH = (0.72, 0.1, 0.12), (0.97, 0.97, 0.97)


def BG(name, h, kit, look, faces=FACES):
    g = Goof(name, h, kit, look, faces=faces)
    blockify(g, kit, look)
    return g


def LK(n):
    return dict(football=True, helmet=LGD, helmet_stripe=LPU, jersey=LPU, trim=LGD, shorts=LGD, socks=LPU, shoes=BLK, sleeves=True, number=n)


def OK_(n):
    return dict(football=True, helmet=ORD, helmet_stripe=OWH, jersey=OWH, trim=ORD, shorts=ORD, socks=ORD, shoes=BLK, sleeves=True, number=n)


KIFF = BG("kiffin", 1.83, dict(jersey=LPU, trim=LGD, pants=(0.72, 0.64, 0.48), shoes=BLK, sleeves=False),
          dict(skin=SKINS[1], build=1.1, hair=(0.55, 0.45, 0.35), hair_style="short", glasses=True), FACES)
QB = BG("qb", 1.9, LK(7), dict(skin=SKINS[3], build=1.15), ("determined", "shocked", "sad", "hyped"))
RB = BG("rb", 1.8, LK(5), dict(skin=SKINS[0], build=1.3), ("determined", "shocked", "flop", "sad"))
DEF = [BG(f"def{k}", 1.9, OK_(n), dict(skin=SKINS[(1, 0, 2, 4, 3, 5)[k]], build=(1.6, 1.3, 1.5, 1.2, 1.4, 1.2)[k]), FACES)
       for k, n in enumerate((44, 21, 52, 9, 33, 2))]
DC = BG("dc", 1.8, dict(jersey=ORD, trim=OWH, pants=(0.2, 0.2, 0.22), shoes=BLK, sleeves=False),
        dict(skin=SKINS[4], build=1.3, hair=(0.3, 0.25, 0.2), hair_style="short", glasses=True), ("smug", "stern", "hyped", "shocked"))
PEOPLE = [KIFF, QB, RB, DC] + DEF
WD.settle()


def head_top(g):
    WD.settle()
    ps = [(o.matrix_world @ Vector(c)) for o in [g.head] + list(g.head.children_recursive) if o.type == "MESH" and not o.hide_render for c in o.bound_box]
    return Vector((sum(q.x for q in ps) / len(ps), sum(q.y for q in ps) / len(ps), max(q.z for q in ps))), max(q.x for q in ps) - min(q.x for q in ps)


def on_head(g, obj, off):
    g.pose(0, 0, 0); WD.settle()
    top, wid = head_top(g)
    obj.location = top + off
    obj.scale = (wid / 0.4 * 1.08,) * 2 + (1.0,)
    WD.settle(); mw = obj.matrix_world.copy(); obj.parent = g.head; obj.matrix_parent_inverse = g.head.matrix_world.inverted(); obj.matrix_world = mw


VISOR = empty("visor")                                                  # Kiffin's visor
_vm = M("visorm", LPU)
cyl(0.2, 0.06, (0, 0, 0), _vm, VISOR, 18)
cube((0.34, 0.2, 0.025), (0, 0.2, -0.02), _vm, VISOR)
on_head(KIFF, VISOR, V(0, 0.03, -0.09))                                 # band round the crown, brim out front
RVIS = empty("rvisor")                                                   # the other team's visor he puts on at the end
cyl(0.2, 0.06, (0, 0, 0), M("rvisorm", ORD), RVIS, 18); cube((0.34, 0.2, 0.025), (0, 0.2, -0.02), M("rvisorm", ORD), RVIS)
RVIS.location = (0, -3000, -500)

TPL = goose_template(); REFT = goose_template("refgoose_tpl", ref=True)
GOOSE = hero_goose(REFT, "goose")
for _o in (TPL, REFT):
    _o.location = (0, -3000, -500)
_bk = M("refstripe", (0.04, 0.04, 0.05))
for k in range(9):
    y_ = -0.36 + k * 0.09
    f = max(0.0, 1 - (y_ / 0.44) ** 2) ** 0.5
    if f <= 0.05:
        continue
    d = cyl(1.0, 0.045, (0, y_, 0.58), _bk, GOOSE, 16); d.rotation_euler = (math.pi / 2, 0, 0); d.scale = (0.262 * f + 0.006, 0.242 * f + 0.006, 1.0)
GOOSE.location = (0, -3000, -500)

# ================================================================ props
BALL = make_football(); BALL.location = (0, -3000, -500)
PHM, SCRM = M("phone", (0.06, 0.06, 0.07)), STR.glow("screen", (0.55, 0.8, 1.0), 2.5)


def phone(name):
    p_ = empty(name)
    cube((0.08, 0.012, 0.16), (0, 0, 0), PHM, p_); cube((0.068, 0.004, 0.14), (0, -0.008, 0), SCRM, p_)
    p_.location = (0, -3000, -500)
    return p_


KPHONE = phone("kphone")
DPHONES = [phone(f"dphone{k}") for k in range(6)]
TEARS = [sphere(0.035, (0, -3000, -500), M("tear", (0.4, 0.7, 1.0)), None) for _ in range(8)]
PROPS = [BALL, POW, *SMOKE, *STARS, *TEARS]
BASESC = {o.name: tuple(o.scale) for o in PROPS}


# ================================================================ helpers
def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    park(*PROPS, GOOSE, KPHONE, RVIS, *DPHONES)
    for o in PROPS:
        o.scale = BASESC[o.name]; o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0)
    for o in [VISOR] + list(VISOR.children):
        o.hide_render = False


def fwd(face):
    return V(math.sin(math.radians(face)), math.cos(math.radians(face)), 0)


def face_to(a, b):
    return math.degrees(math.atan2(b.x - a.x, b.y - a.y))


def head_pos(g):
    return head_of(g)


def palm(g, side="R"):
    WD.settle(); return g.limbs[side]["hand"].matrix_world.translation.copy()


SL = V(HW - 0.6, -2.0)                     # LSU sideline spot (+x side); the field is to his -x
SCRIM = V(0, -6.0)                         # LSU goes +y


_REACH = {}


def reach(g, side, target, key, dab=0.0):
    """aim one arm so its hand lands on `target`: a coarse-to-fine search over shoulder (x, y, z) and elbow angles,
    solved once per (pose, target) and cached; `dab` wiggles it a few degrees around the solution"""
    sh, el = g.limbs[side]["sh"], g.limbs[side]["el"]

    def setp(f, sd, z, e):
        sh.rotation_euler = (math.radians(f), math.radians(sd), math.radians(z)); el.rotation_euler = (math.radians(e), 0, 0)

    if key not in _REACH:
        def ev(p):
            setp(*p); WD.settle()
            return (g.limbs[side]["hand"].matrix_world.translation - target).length
        best = min((ev(p), p) for p in ((f, 0, z, e) for f in range(-20, 181, 20) for z in range(-80, 81, 20) for e in range(0, 151, 25)))
        for step in (10, 4, 2):
            p0 = best[1]
            cands = [(p0[0] + a * step, p0[1] + b * step, p0[2] + c * step, max(0, p0[3] + d * step))
                     for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) for d in (-1, 0, 1)]
            best = min([best] + [(ev(p), p) for p in cands])
        _REACH[key] = best[1]
        if os.environ.get("DBG"):
            print("DBGREACH", key, round(best[0], 3), best[1])
    f, sd, z, e = _REACH[key]
    setp(f + 4 * dab, sd, z + 2 * dab, e + 6 * dab); WD.settle()






def phone_up(g, face, key, phone_obj, dab=0.0, dist=0.32, two=True):
    """hold a phone up in front of the face, screen toward him: both hands on it (or just the right)"""
    WD.settle()
    hd = head_pos(g); f = fwd(face); r = V(f.y, -f.x, 0)
    c = hd + f * dist + V(0, 0, -0.42)
    reach(g, "R", c + r * 0.05, (key, "R"), dab=dab)
    if two:
        reach(g, "L", c - r * 0.05, (key, "L"))
    phone_obj.location = c + V(0, 0, 0.06); phone_obj.rotation_euler = (math.radians(-20), 0, math.radians(-face))


def kiff_phone(t, ex="smug", typing=True, at=None, face=270):
    """Kiffin, phone up in front of his face, thumbs going"""
    p = at or SL
    KIFF.set_face(ex)
    s_ = math.sin(t * 22) if typing else 0
    KIFF.pose(p.x, p.y, face, head=14)
    phone_up(KIFF, face, ("kiff", round(face)), KPHONE, dab=s_)


def def_reading(g, p, face, t, ex="smug", k=0):
    g.set_face(ex)
    g.pose(p.x, p.y, face, armL=(10, 10), head=15)
    phone_up(g, face, (g.root.name, round(face)), DPHONES[k], two=False)


def offense(t):
    stand(QB, SCRIM + V(0, -1.2), 0, "determined", crouch=0.15, armL=(50, 10), armR=(50, -10), elL=40, elR=40)


def kiff_cam(t, back=1.8):
    hd = head_pos(KIFF)
    cam(hd + V(-back, -0.9, 0.0), hd + V(0, 0, -0.3), 28)


# ================================================================ shots
def s00_hook(t):
    reset(t)
    kiff_phone(t)
    u = ease(clamp(t / 3.0))
    hd = head_pos(KIFF)
    cam(hd + V(-lerp(8.0, 2.0, u), -lerp(6.0, 1.2, u), lerp(2.5, 0.0, u)), hd + V(0, 0, -0.35), 26)


def s01_tweet1(t):
    reset(t)
    tread, tstuff = W("01_tweet1", "reads"), W("01_tweet1", "stuffed")
    if t < tread - 0.2:
        kiff_phone(t, "smug"); kiff_cam(t)
        return
    offense(t)
    run_t = tstuff - 0.9
    u = clamp((t - run_t) / 0.9)
    rp = (SCRIM + V(0.2, -3.6)).lerp(SCRIM + V(0.0, 0.2), u)
    for k, g in enumerate(DEF[:4]):                          # the whole defense on their phones, then the run goes straight into them
        dp = SCRIM + V(-1.2 + k * 0.8, 1.2 + (k % 2) * 0.6)
        if t < run_t:
            def_reading(g, dp, 180, t, "smug", k)
        else:
            stand(g, SCRIM + V(-0.6 + k * 0.4, 0.6 + 0.2 * k), 180, "hyped", crouch=0.2, lean=25, armL=(80, 10), armR=(80, -10))
    if t < tstuff:
        if t < run_t:
            stand(RB, SCRIM + V(0.2, -3.6), 0, "determined", crouch=0.2, lean=12, armL=(30, 10), armR=(30, 10))
        else:
            walk(RB, rp, 0, t, "determined", run=True)
        hold(BALL, RB, "R", off=(0, 0.03, -0.05), rot=(math.pi / 2, 0, 0))
    else:
        lie(RB, rp.x, rp.y - 0.4, 0, "flop", arms=(160, 30)); ko_stars(t, head_pos(RB))
        impact(t, tstuff, rp + V(0, 0, 1.0), 1.1)
    cam(V(4.8, SCRIM.y + 4.0, 3.0), V(0, SCRIM.y + 0.2, 1.1), 24, amp=0.04 if t > tstuff else 0.0, t=t)   # facing the defense


def s02_tweet2(t):
    reset(t)
    tsix, tpick = W("02_tweet2", "six"), W("02_tweet2", "picked")
    EZ_ = V(0, GL + 3.5)
    if t < tsix - 0.3:
        kiff_phone(t, "smug"); kiff_cam(t)
        return
    for k, g in enumerate(DEF):                              # six of them already standing in the end zone, phones out
        dp = EZ_ + V(-2.5 + k * 1.0, (k % 2) * 0.8)
        if t < tpick - 1.2:
            def_reading(g, dp, 180, t, "bored", k)
        else:
            stand(g, dp, 180, "hyped" if k == 2 else "smug", armL=(150, 20) if k == 2 else (20, 10), armR=(150, -20) if k == 2 else (20, 10))
    if t > tpick - 1.2:
        u = clamp((t - tpick + 1.2) / 1.0)
        BALL.location = WD.ball_arc(V(0, GL - 20, 2.0), EZ_ + V(-0.5, 0.3, 2.2), u, 5.0); BALL.rotation_euler = (t * 20, 0, 0)
    if t < tpick - 0.2:
        cam(V(4.5, EZ_.y - 8.0, 2.4), EZ_ + V(0, 0, 1.2), 22)
    else:
        cam(V(2.6, EZ_.y - 4.0, 1.8), EZ_ + V(-0.5, 0.3, 1.6), 26)


def s03_subtweet(t):
    reset(t)
    tlb, tcry = W("03_subtweet", "linebacker", 1), W("03_subtweet", "crying")
    if t < tlb - 0.3:
        kiff_phone(t, "smug"); kiff_cam(t)
        return
    lb = DEF[0]; lp = V(-3.0, 0.0)
    if t < tcry - 0.2:
        def_reading(lb, lp, 90, t, "stare", 0)
        hd = head_pos(lb); cam(hd + V(1.6, -1.2, -0.1), hd + V(0, 0, -0.3), 28)
    else:                                                     # on his knees, sobbing
        lb.set_face("sad")
        lb.pose(lp.x, lp.y, 90, knL=90, knR=90, legL=10, legR=10, crouch=0.5, lean=20, armL=(80, 20), armR=(80, -20), elL=120, elR=120)
        hd = head_pos(lb)
        for k, o in enumerate(TEARS):
            a = (t * 1.6 + k / len(TEARS)) % 1.0
            sx = (-1, 1)[k % 2]
            o.location = hd + V(0.18, sx * 0.12 + sx * 0.25 * a, 0.05 + 0.3 * a - 1.2 * a * a)
        cam(hd + V(2.0, -1.6, 0.2), hd + V(0, 0, -0.5), 26)


def s04_ratio(t):
    reset(t)
    tratio = W("04_ratio", "ratioed")
    dcp = V(-HW + 0.6, -2.0)
    if t < tratio - 0.2:                                     # the DC on the far sideline, typing
        DC.set_face("smug")
        DC.pose(dcp.x, dcp.y, 90, head=14)
        phone_up(DC, 90, ("dc", 90), DPHONES[5], dab=math.sin(t * 22))
        hd = head_pos(DC); cam(hd + V(1.8, -0.9, 0.0), hd + V(0, 0, -0.3), 28)
    else:                                                    # Kiffin sees the ratio
        kiff_phone(t, "shocked", typing=False)
        kiff_cam(t, back=1.5)


def s05_leave(t):
    reset(t)
    tthank, tleave = W("05_leave", "thank"), W("05_leave", "leaving")
    if t < tleave - 0.2:
        kiff_phone(t, "sad" if t > tthank - 0.2 else "stare")
        if t < tthank - 0.3:
            cam(V(SL.x - 7.0, SL.y - 5.0, 2.6), V(SL.x, SL.y, 1.2), 22)
        else:
            kiff_cam(t, back=1.4)
        return
    u = clamp((t - tleave + 0.2) / 3.0)                      # walking straight across the field, mid-game
    p = SL.lerp(V(-HW + 1.0, SL.y), u)
    walk(KIFF, p, 270, t, "smug")
    stand(QB, SCRIM + V(0, -1.2), 90, "shocked", armL=(40, 30), armR=(40, -30), elL=60, elR=60)
    cam(V(p.x - 2.6, p.y - 4.2, 1.9), V(p.x, p.y, 1.2), 26)


def s06_end(t):
    reset(t)
    tgoose, tslap = W("06_end", "goose"), W("06_end", "slaps")
    sp = V(-HW + 0.6, -2.0)                                  # the other sideline now, in the other team's visor
    for o in [VISOR] + list(VISOR.children):
        o.hide_render = True
    if t < tslap - 0.1:
        kiff_phone(t, "smug", at=sp, face=90)
    else:
        KIFF.set_face("shocked"); KIFF.pose(sp.x, sp.y, 90, armL=(60, 30), armR=(60, -30), elL=40, elR=40)
    WD.settle()
    top, wid = head_top(KIFF)
    RVIS.location = top + V(0, 0, -0.09); RVIS.rotation_euler = (0, 0, math.radians(-90)); RVIS.scale = (wid / 0.4 * 1.08, wid / 0.4 * 1.08, 1.0)
    DC.set_face("shocked"); DC.pose(sp.x, sp.y + 1.2, 90, armL=(40, 30), armR=(40, -30), elL=60, elR=60)
    if t > tgoose - 0.4:
        u = clamp((t - tgoose + 0.4) / 1.0)
        gp = V(sp.x + 3.5, sp.y - 1.5).lerp(V(sp.x + 0.75, sp.y - 0.15), ease(u))
        slapping = 0 <= t - tslap < 0.35
        waddle(GOOSE, t, gp.x, gp.y, face_to(gp, sp), speed=0.5 if u < 1 else 0.0, s=1.4, honk=slapping or t > tslap + 0.6)
        if slapping:
            GOOSE.rotation_euler.z += math.radians(30) * math.sin((t - tslap) * 20)
    if t > tslap:                                            # the phone goes flying
        a = clamp((t - tslap) / 0.9)
        KPHONE.location = WD.ball_arc(head_pos(KIFF) + V(0.3, 0, -0.3), V(sp.x + 3.0, sp.y + 3.0, 0.05), a, 2.0)
        KPHONE.rotation_euler = (a * 14, a * 9, 0)
        impact(t, tslap, head_pos(KIFF) + V(0.4, 0, -0.3), 0.9)
    if t < tgoose - 0.4:
        cam(V(sp.x + 3.5, sp.y - 2.5, 1.9), V(sp.x, sp.y + 0.5, 1.3), 24)
    else:
        cam(V(sp.x + 3.2, sp.y - 2.2, 1.6), V(sp.x + 0.4, sp.y, 1.1), 24, amp=0.05 if t > tslap else 0.0, t=t)


SHOTS_ = [("s00_hook", None, s00_hook), ("s01_tweet1", "01_tweet1", s01_tweet1), ("s02_tweet2", "02_tweet2", s02_tweet2),
          ("s03_subtweet", "03_subtweet", s03_subtweet), ("s04_ratio", "04_ratio", s04_ratio), ("s05_leave", "05_leave", s05_leave),
          ("s06_end", "06_end", s06_end)]
_st = [0.0 if l is None else L(l) - 0.12 for n, l, f in SHOTS_]
SHOTS = [(n, _st[i], _st[i + 1] if i + 1 < len(_st) else DUR, f, False) for i, (n, l, f) in enumerate(SHOTS_)]
if __name__ == "__main__":
    run(SHOTS, DUR)
