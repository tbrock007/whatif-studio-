"""Ep77: What if Santa had to play in the NFL on Christmas Day? Broncos vs Bills colors, no logos.
python3 scene.py chunk|multi|times|plan ..."""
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
NAVY, SILV, WHT_, BLK = (0.04, 0.09, 0.26), (0.74, 0.76, 0.8), (0.97, 0.97, 0.97), (0.07, 0.07, 0.08)
FRED = (0.72, 0.06, 0.09)
RED_ = (0.8, 0.1, 0.1)
_before = set(bpy.data.objects)
build_field(endzone=(0.98, 0.38, 0.05), crowd_cols=[(0.98, 0.38, 0.05), (0.04, 0.12, 0.3), (0.0, 0.2, 0.6), WHT_, (0.82, 0.08, 0.1), (0.2, 0.2, 0.22)])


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


random.seed(77)
CROWD = field_crowd()
CROWD.visible_shadow = False
_tmpl = set(getattr(WD, "_fan_body", [])) | set(getattr(WD, "_fan_head", []))
merge_static([o for o in bpy.data.objects if o not in _before and o not in _tmpl and o is not CROWD], "field_static")
SC = bpy.context.scene
wn = SC.world.node_tree.nodes["Background"]
SKY = (0.36, 0.5, 0.85)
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
GOLD = (0.98, 0.74, 0.1)
PURP = (0.24, 0.1, 0.45)


def BG(name, h, kit, look, faces=FACES):
    g = Goof(name, h, kit, look, faces=faces)
    blockify(g, kit, look)
    return g


ORNG = (0.98, 0.38, 0.05); DNAVY = (0.04, 0.12, 0.3); BBLUE = (0.0, 0.2, 0.6); BRED = (0.82, 0.08, 0.1)


def PIT(n):
    return dict(football=True, helmet=DNAVY, helmet_stripe=ORNG, jersey=ORNG, trim=DNAVY, shorts=WHT_, socks=ORNG, shoes=WHT_, sleeves=True, number=n)


def BAL(n):
    return dict(football=True, helmet=WHT_, helmet_stripe=BRED, jersey=BBLUE, trim=BRED, shorts=WHT_, socks=BBLUE, shoes=WHT_, sleeves=True, number=n)


PS = [BG(f"pit{k}", 1.85 + 0.04 * (k % 2), PIT((90, 7, 55, 26)[k]), dict(skin=SKINS[(0, 1, 3, 5)[k]], build=1.15 + 0.1 * (k % 3))) for k in range(4)]
BS = [BG(f"bal{k}", 1.85 + 0.04 * (k % 2), BAL((32, 8, 99, 44)[k]), dict(skin=SKINS[(2, 0, 4, 3)[k]], build=1.15 + 0.1 * (k % 3))) for k in range(4)]
KICK = BG("kick", 1.78, PIT(3), dict(skin=SKINS[1], build=1.0))
REF = BG("ref", 1.82, dict(jersey=WHT_, trim=BLK, stripes=True, pants=BLK, shoes=BLK, sleeves=False), dict(skin=SKINS[1], build=1.2, hair_style="bald"))
PLAYERS = [*PS, *BS, KICK]
PEOPLE = [*PLAYERS, REF]
WD.settle()
# beards: cubes on the chin, scaled per shot (brown for the kicker at day 9, grey for year 40)
BEARDB = M("beardb", (0.35, 0.22, 0.12))
BEARDG = M("beardg", (0.85, 0.85, 0.85))
BEARD = {}
for g in PLAYERS:
    b = empty(f"beardE{id(g)}", (0, 0.2 * g.s, -0.05 * g.s), g.neck)
    cube((0.36 * g.s, 0.16 * g.s, 0.6 * g.s), (0, 0, -0.3 * g.s), BEARDG if g is not KICK else BEARDB, b)
    b.scale = (0.001,) * 3
    BEARD[id(g)] = b
WD.settle()

# ================================================================ props
POWM = STR.glow("pow", (1.0, 0.95, 0.4), 5.0, alpha=0.9)
POW = ico("powburst", 0.3, (0, -3000, -500), POWM, None, 1); POW.visible_shadow = False
TEARM = STR.glow("tear", (0.5, 0.8, 1.0), 2.0)
TEARS = [ico(f"tear{k}", 0.035, (0, -3000, -500), TEARM, None, 1) for k in range(8)]
BALL = make_football(); BALL.location = (0, -3000, -500); BALL.scale = tuple(v * 1.9 for v in BALL.scale)
BALL.hide_render = False
for _c in BALL.children_recursive:
    _c.hide_render = False
BAGS = [cube((0.9, 1.3, 0.4), (0, -3000, -500), M(f"bag{k % 3}", ((0.2, 0.45, 0.25), (0.75, 0.2, 0.15), (0.2, 0.3, 0.6))[k % 3])) for k in range(8)]
COOLER = empty("cooler")
cyl(0.38, 0.75, (0, 0, 0.38), M("coolerm", (0.98, 0.5, 0.05)), COOLER)
cyl(0.4, 0.1, (0, 0, 0.8), M("coolerlid", (0.98, 0.98, 0.98)), COOLER)
BENCH = cube((6, 0.5, 0.5), (0, -3000, -500), M("bench", (0.6, 0.6, 0.62)))
HOLDER_SPOT = None
PROPS = [POW, *TEARS, BALL, *BAGS, COOLER, BENCH]
BASESC = {o.name: tuple(o.scale) for o in PROPS}
WD.settle()


def _reset0(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    park(*PROPS)
    for o in PROPS:
        o.scale = BASESC[o.name]; o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0)
    for b in BEARD.values():
        b.scale = (0.001,) * 3
    CROWD.location = (0, 0, 0)


def beard(g, size):
    BEARD[id(g)].scale = (size,) * 3


def impact(t, t_hit, p, size=1.0, dur=0.25):
    a = t - t_hit
    if not (0 <= a < dur) or p is None:
        return
    k = a / dur
    POW.location = p; sc = (0.5 + 1.2 * k) * size; POW.scale = (sc * (1 - k * 0.5),) * 3


def cry(g, t):
    hd = head_of(g)
    for k, o in enumerate(TEARS):
        u = (t * 1.6 + k * 0.25) % 1
        sx = -1 if k % 2 else 1
        o.location = hd + V(sx * 0.17 + sx * 0.35 * u, -0.15, 0.03 - 0.9 * u * u)


def lineup(t, y=0.0, crouch=0.45, old=False, ex_p="determined", ex_b="determined"):
    """PIT on -y facing +y, BAL on +y facing -y, at line y."""
    for k, g in enumerate(PS):
        g.set_face(ex_p); g.pose(-3 + k * 2, y - 1.0, 0, crouch=crouch, lean=25, armL=(60, 10), armR=(60, -10), elL=20, elR=20)
    for k, g in enumerate(BS):
        g.set_face(ex_b); g.pose(-3 + k * 2, y + 1.0, 180, crouch=crouch, lean=25, armL=(60, 10), armR=(60, -10), elL=20, elR=20)
    if old:
        for g in PS + BS:
            beard(g, 1.0)
    WD.settle()


def lie(g, p, face, ex="flop"):
    g.set_face(ex)
    g.pose(p.x, p.y, face, armL=(10, 10), armR=(10, -10))
    g.root.rotation_euler = (math.radians(-90), 0, math.radians(-face))
    g.root.location.z = 0.3
    WD.settle()



# ================================================================ santa, reindeer, sleigh (from ep19)
ST = "slab"
INK = smat("ink", (0.02, 0.02, 0.025), ST)
WHT = smat("white", (0.97, 0.97, 0.97), ST)
REDM = smat("xred", (0.82, 0.08, 0.1), ST)
GRNM = smat("xgreen", (0.08, 0.5, 0.2), ST)
GOLDM = smat("xgold", (0.98, 0.78, 0.2), ST, gloss=True)
santa = BG("santa", 1.88, dict(jersey=(0.82, 0.08, 0.1), sleeves=True, trim=(0.97, 0.97, 0.97), pants=(0.82, 0.08, 0.1), shoes=(0.05, 0.05, 0.06)),
           dict(skin=(0.96, 0.8, 0.7), hair=(0.97, 0.97, 0.97), beard=(0.97, 0.97, 0.97), beard_style="full", build=1.6, brows=(0.95, 0.95, 0.95)),
           faces=("hyped", "smug", "shocked", "stare", "scared", "sad", "stern", "determined"))
sn = santa.s
belt = STR.Batch("santabelt"); belt.box((0.62 * sn, 0.5 * sn, 0.07 * sn), (0, 0, 0), INK); belt.box((0.12 * sn, 0.03 * sn, 0.09 * sn), (0, 0.25 * sn, 0), GOLDM)
BELT = belt.done(); BELT.parent = santa.torso; BELT.location = (0, 0, 0.12 * sn)


def floppy_hat(gf, col, name, tip=0.55):
    s = gf.s
    hb = STR.Batch(name)
    hb.cyl(0.235 * s, 0.09 * s, (0, 0, 0.58 * s), WHT, seg=14)
    hb.cyl(0.215 * s, 0.42 * s, (0, -0.04 * s, 0.82 * s), smat(name + "m", col, ST), seg=12, r2=0.05 * s, rot=(-tip * 0.6, 0, 0))
    hb.ico(0.07 * s, (0, -0.22 * s, 1.0 * s), WHT)
    o = hb.done(); o.parent = gf.neck
    return o


SHAT = floppy_hat(santa, (0.82, 0.08, 0.1), "santahat")
HOOF = smat("hoof", (0.15, 0.12, 0.1), ST)


def make_reindeer(name, s, coat, nose_red=False):
    C = smat("coat" + str(coat), coat, ST); LIGHT = smat("rdbelly", tuple(min(1, c * 1.6) for c in coat), ST)
    ANT = smat("antler", (0.85, 0.78, 0.62), ST)
    r = empty(name)
    body = empty(name + "_body", (0, 0, 0), r)
    cube((0.5 * s, 1.5 * s, 0.6 * s), (0, 0, 1.3 * s), C, body)
    cube((0.46 * s, 1.1 * s, 0.1 * s), (0, 0.0, 1.0 * s), LIGHT, body)
    cube((0.56 * s, 0.24 * s, 0.14 * s), (0, 0.45 * s, 1.5 * s), REDM, body)                  # harness collar band
    for sx in (-1, 1):
        ico(name + "bell", 0.05 * s, (sx * 0.29 * s, 0.45 * s, 1.42 * s), GOLDM, body, 1)
    neck = empty(name + "_neck", (0, 0.62 * s, 1.5 * s), body); neck.rotation_euler = (-0.5, 0, 0)
    cube((0.28 * s, 0.32 * s, 0.75 * s), (0, 0, 0.34 * s), C, neck)
    head = empty(name + "_head", (0, 0, 0.72 * s), neck); head.rotation_euler = (1.2, 0, 0)
    cube((0.26 * s, 0.52 * s, 0.3 * s), (0, 0.15 * s, -0.02 * s), C, head)
    ico(name + "_nose", 0.07 * s * (1.6 if nose_red else 1), (0, 0.43 * s, -0.04 * s), STR.glow("rudolph", (1.0, 0.1, 0.08), 3.0) if nose_red else INK, head, 1)
    for sx in (-1, 1):
        cube((0.07 * s, 0.05 * s, 0.14 * s), (sx * 0.12 * s, -0.08 * s, 0.18 * s), C, head)     # ears
        cube((0.02 * s, 0.08 * s, 0.08 * s), (sx * 0.132 * s, 0.1 * s, 0.06 * s), WHT, head)
        cube((0.022 * s, 0.04 * s, 0.045 * s), (sx * 0.138 * s, 0.12 * s, 0.06 * s), INK, head)
        # antlers: a main beam + three tines
        a0 = empty(name + "_ant", (sx * 0.08 * s, -0.12 * s, 0.14 * s), head); a0.rotation_euler = (-0.7, sx * 0.35, 0)
        cube((0.05 * s, 0.05 * s, 0.5 * s), (0, 0, 0.25 * s), ANT, a0)
        for k, (zz, ln) in enumerate([(0.18, 0.2), (0.32, 0.24), (0.46, 0.18)]):
            tn = cube((0.04 * s, 0.04 * s, ln * s), (sx * 0.06 * s, 0.05 * s, zz * s + ln * s * 0.4), ANT, a0); tn.rotation_euler = (0.5, sx * -0.6, 0)
    tail = empty(name + "_tail", (0, -0.75 * s, 1.5 * s), body); tail.rotation_euler = (-0.6, 0, 0)
    cube((0.14 * s, 0.1 * s, 0.22 * s), (0, 0, -0.08 * s), WHT, tail)
    legs = []
    for fy, sx in ((0.55, -1), (0.55, 1), (-0.55, -1), (-0.55, 1)):
        hip = empty(name + "_hip", (sx * 0.17 * s, fy * s, 1.05 * s), body)
        cube((0.15 * s, 0.18 * s, 0.53 * s), (0, 0, -0.24 * s), C, hip)
        knee = empty(name + "_knee", (0, 0, -0.52 * s), hip)
        cube((0.1 * s, 0.1 * s, 0.44 * s), (0, 0, -0.21 * s), C, knee)
        cube((0.13 * s, 0.15 * s, 0.09 * s), (0, 0.01 * s, -0.48 * s), HOOF, knee)
        legs.append((hip, knee))
    return dict(root=r, body=body, neck=neck, head=head, tail=tail, legs=legs, s=s)


PH = [0.0, 0.35, 0.55, 0.9]


def deer_pose(h, loc, rot, t=0.0, gait=0.0, rate=10.0, fly=False):
    s = h["s"]
    r = h["root"]; r.location = loc; r.rotation_euler = rot
    bob = 0.07 * s * gait * abs(math.sin(t * rate))
    h["body"].location = (0, 0, bob)
    for i, (hip, knee) in enumerate(h["legs"]):
        front = i < 2
        a = math.sin(t * rate + PH[i] * TAU)
        sw = gait * 0.75 * a
        kb = gait * max(0.0, math.sin(t * rate + PH[i] * TAU + 1.2)) * 1.2
        if fly:                                   # the flying gallop: legs stretched front and back
            sw = (0.9 if front else -0.9) + 0.35 * a; kb = 0.3 + 0.3 * max(0, a)
        hip.rotation_euler = (sw, 0, 0)
        knee.rotation_euler = ((-kb if front else kb), 0, 0)
    h["neck"].rotation_euler = (-0.5 - 0.2 * gait * math.sin(t * rate), 0, 0)
    h["tail"].rotation_euler = (-0.6 - 0.3 * gait, 0, 0)



DEER = [make_reindeer(f"deer{k}", 0.72, [(0.5, 0.33, 0.2), (0.45, 0.3, 0.18), (0.55, 0.36, 0.22), (0.42, 0.28, 0.17)][k % 4], nose_red=False) for k in range(8)]
SL = empty("sleigh")
SLB = STR.Batch("sleighbody")
SLB.box((1.6, 2.6, 0.7), (0, 0, 0.75), REDM)
SLB.box((1.6, 0.12, 1.0), (0, -1.24, 1.2), REDM); SLB.box((1.7, 0.14, 0.14), (0, -1.24, 1.72), GOLDM)
SLB.box((1.66, 2.66, 0.1), (0, 0, 1.12), GOLDM)
SLB.box((1.4, 1.0, 0.14), (0, -0.4, 0.95), smat("sleighseat", (0.12, 0.35, 0.18), ST))
for sx in (-1, 1):
    SLB.box((0.08, 3.4, 0.08), (sx * 0.7, 0.2, 0.06), GOLDM)
    SLB.box((0.08, 0.5, 0.08), (sx * 0.7, 1.95, 0.22), GOLDM, rx=0.8)
    for yy in (-0.8, 0.8):
        SLB.box((0.07, 0.07, 0.42), (sx * 0.7, yy, 0.27), GOLDM)
SLBO = SLB.done(); SLBO.parent = SL; SLBO.visible_shadow = False
SACK = STR.Batch("sack"); SACK.ico(0.45, (0, -0.85, 1.55), smat("sack", (0.6, 0.4, 0.2), ST)); SACK.ico(0.12, (0, -0.85, 2.0), smat("sacktie", (0.4, 0.25, 0.1), ST))
for k in range(3):
    SACK.box((0.22, 0.22, 0.22), (-0.3 + k * 0.28, -0.6, 1.95 + 0.05 * k), [REDM, GRNM, GOLDM][k], rz=0.4 * k)
SACKO = SACK.done(); SACKO.parent = SL; SACKO.visible_shadow = False
TEAM = [Vector((sx, 3.6 + 2.0 * r, 0)) for r in range(4) for sx in (-0.75, 0.75)]
REIN = smat("rein", (0.35, 0.2, 0.08), ST)
REINS = []
for k in range(2):
    rb = STR.Batch(f"rein{k}"); rb.box((0.04, 1.0, 0.04), (0, 0.5, 0), REIN); REINS.append(rb.done())
# props: a loose toy sack, coal lumps, a flag, the naughty list scroll, lockers
BAG = STR.Batch("toybag"); BAG.ico(0.42, (0, 0, 0), smat("toysack", (0.6, 0.4, 0.2), ST)); BAG.ico(0.11, (0, 0, 0.42), smat("toytie", (0.4, 0.25, 0.1), ST))
for k in range(3):
    BAG.box((0.2, 0.2, 0.2), (-0.25 + k * 0.25, 0.1, 0.38 + 0.05 * k), [REDM, GRNM, GOLDM][k], rz=0.4 * k)
TOYBAG = BAG.done(); TOYBAG.visible_shadow = False
COAL = [ico(f"coal{k}", 0.24, (0, -3000, -500), INK, None, 1) for k in range(10)]
FLAGM = smat("flagm", (1.0, 0.85, 0.05), ST)
FLAGS = [cube((0.22, 0.22, 0.05), (0, -3000, -500), FLAGM) for k in range(8)]
SCROLLM = smat("scroll", (0.97, 0.93, 0.8), ST)
SCROLL = cube((0.9, 1.0, 0.02), (0, -3000, -500), SCROLLM)
LOCKM = smat("locker", (0.55, 0.58, 0.62), ST)
LOCKERS = [cube((1.0, 0.8, 2.2), (0, -3000, -500), LOCKM) for k in range(6)]
XPROPS = [TOYBAG, *COAL, *FLAGS, SCROLL, *LOCKERS, SL, *REINS]
for h in DEER:
    XPROPS.append(h["root"])
XBASE = {o.name: tuple(o.scale) for o in XPROPS}
WD.settle()

# ---------------- The Ref: real stripes, cap, whistle (Workbench ignores texture stripes, so they are geometry)
rs = REF.s
for _m in bpy.data.materials:
    if "stripes" in _m.name:
        _m.diffuse_color = (0.97, 0.97, 0.97, 1.0)
RINK = smat("refink", (0.03, 0.03, 0.035), ST)
cube((0.62 * rs, 0.54 * rs, 0.5 * rs), (0, 0, 0.3 * rs), WHT, REF.torso)
for k in range(5):
    cube((0.045 * rs, 0.555 * rs, 0.505 * rs), ((-0.24 + 0.12 * k) * rs, 0, 0.3 * rs), RINK, REF.torso)
cyl(0.24 * rs, 0.12 * rs, (0, 0, 0.6 * rs), RINK, REF.neck)
cyl(0.245 * rs, 0.025 * rs, (0, 0, 0.66 * rs), WHT, REF.neck)
cube((0.36 * rs, 0.22 * rs, 0.025 * rs), (0, 0.22 * rs, 0.56 * rs), RINK, REF.neck)
SILV = smat("whistle", (0.85, 0.86, 0.9), ST, gloss=True)
WCHEST = empty("wchest", (0, 0.29 * rs, 0.28 * rs), REF.torso)
cube((0.07 * rs, 0.09 * rs, 0.05 * rs), (0, 0, 0), SILV, WCHEST)
for sx in (-1, 1):
    lc = cube((0.012 * rs, 0.012 * rs, 0.3 * rs), (sx * 0.08 * rs, -0.02 * rs, 0.15 * rs), RINK, WCHEST); lc.rotation_euler = (0, sx * 0.45, 0)
WMOUTH = empty("wmouth", (0, 0.3 * rs, 0.3 * rs), REF.neck)
cube((0.07 * rs, 0.11 * rs, 0.05 * rs), (0, 0, 0), SILV, WMOUTH)
WMOUTH.scale = (0.001,) * 3


def blow(on):
    WCHEST.scale = (0.001,) * 3 if on else (1, 1, 1)
    WMOUTH.scale = (1, 1, 1) if on else (0.001,) * 3


# ---------------- the naughty list scroll: two rollers + paper that drops to the turf and rolls toward camera
WOOD = smat("nlroll77", (0.55, 0.32, 0.12), ST)
PAPER = smat("nlpaper77", (0.98, 0.95, 0.84), ST)
INKL = smat("nlink77", (0.12, 0.1, 0.1), ST)
ROLL_T = empty("rollT"); cyl(0.06, 0.82, (0, 0, 0), WOOD, ROLL_T); ROLL_T.children[0].rotation_euler = (0, math.pi / 2, 0)
ROLL_B = empty("rollB"); cyl(0.08, 0.82, (0, 0, 0), WOOD, ROLL_B); ROLL_B.children[0].rotation_euler = (0, math.pi / 2, 0)
PAPV = cube((0.7, 0.01, 1.0), (0, -3000, -500), PAPER)
PAPH = cube((0.7, 1.0, 0.01), (0, -3000, -500), PAPER)
LINES = [cube((0.45, 0.02, 0.012), (0, -3000, -500), INKL) for k in range(60)]
XPROPS += [ROLL_T, ROLL_B, PAPV, PAPH, *LINES]
XBASE.update({o.name: tuple(o.scale) for o in [ROLL_T, ROLL_B, PAPV, PAPH, *LINES]})
WD.settle()


def reset(t):
    _reset0(t)
    santa.root.location = (0, -3000, -500); santa.root.rotation_mode = "XYZ"; santa.root.rotation_euler = (0, 0, 0)
    for o in XPROPS:
        o.location = (0, -3000, -500); o.scale = XBASE[o.name]; o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0)
    SACKO.parent = SL; SACKO.matrix_parent_inverse.identity(); SACKO.location = (0, 0, 0); SACKO.rotation_euler = (0, 0, 0)
    blow(False)


def place_team(t, fly):
    """reindeer in their harness positions in front of the sleigh"""
    WD.settle()
    M = SL.matrix_world
    for k, h in enumerate(DEER):
        p = M @ TEAM[k]
        deer_pose(h, p, SL.rotation_euler.copy(), t + k * 0.3, gait=1.0, rate=11.0, fly=fly)
        h["root"].rotation_mode = SL.rotation_mode
        h["root"].rotation_euler = SL.rotation_euler
    for k, rn in enumerate(REINS):
        a = M @ Vector(((-0.45, 0.45)[k], 1.0, 1.25)); b = M @ TEAM[k] + Vector((0, 0, 1.4 * DEER[0]["s"]))
        d = b - a
        rn.location = a; rn.rotation_mode = "QUATERNION"; rn.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(d)
        rn.scale = (1, d.length, 1)


def team_idle(t, gait=0.15):
    WD.settle(); M = SL.matrix_world
    for k, h in enumerate(DEER):
        deer_pose(h, M @ TEAM[k], SL.rotation_euler.copy(), t + k * 0.4, gait=gait, rate=6.0)
    for rn in REINS:
        rn.location = (0, -3000, -500)


def walk(g, p, face, t, ex="smug", rate=7.0, amp=30, lean=6, **kw):
    s = math.sin(t * rate)
    g.set_face(ex)
    a = dict(armL=(-amp * s, 12), armR=(amp * s, -12), elL=25, elR=25, lean=lean)
    a.update(WD.run_cycle(t, rate, amp)); a.update(kw)
    g.pose(p.x, p.y, face, **a)


def hype(g, p, face, t, ex="hyped"):
    b = abs(math.sin(t * 5.0))
    g.set_face(ex)
    g.pose(p.x, p.y, face, z=0.12 * b, armL=(10, 120 + 30 * b), armR=(10, 120 + 30 * (1 - b)), elL=20, elR=20, knL=20 * (1 - b), knR=20 * (1 - b), legL=-10 * (1 - b), legR=-10 * (1 - b))


# ================================================================ shots
def s00_hook(t):
    reset(t)
    lineup(t, 0, ex_p="determined", ex_b="determined")
    hype(santa, V(0, -3.2), 15 * math.sin(t * 1.3), t)
    stand(REF, V(6, 0), 270, "shocked")
    u = ease(clamp(t / 4.0))
    cam(V(lerp(7, 3.2, u), lerp(-9, -6.5, u), lerp(3.0, 2.0, u)), V(0, -2.4, 1.2), lerp(24, 30, u))


def s01_signed(t):
    reset(t)
    a = t - L("01_signed"); tf = W("01_signed", "fifty")
    SL.location = V(0, 0, 0); SL.rotation_euler = (0, 0, 0)
    team_idle(t)
    stand(santa, V(-1.6, -1.2), 160 + 10 * math.sin(t * 2), "smug", armR=(20, 150 + 20 * math.sin(t * 7)), elR=20 + 25 * math.sin(t * 7), armL=(15, 10), lean=4 * math.sin(t * 3))
    for k, g in enumerate(PS[:3] + BS[:2]):
        stand(g, V(-6 + 3 * k, -5 - (k % 2)), face_to(V(-6 + 3 * k, -5), V(0, 0)), "shocked")
    stand(REF, V(4.5, -3), face_to(V(4.5, -3), V(0, 1)), "flop", armL=(0, 45), armR=(0, 45), elL=60, elR=60)
    u = ease(clamp(a / 4.5))
    if t < tf - 0.15:
        cam(V(lerp(-9, -6, u), lerp(-10, -9, u), lerp(5.5, 4.0, u)), V(0, 3, 0.8), 24)
    else:
        cam(V(0.5, -12, 14), V(0, 2, 0), 26)


def s02_snap(t):
    reset(t)
    ts = W("02_snap", "sacks"); tsnap = L("02_snap") + 0.45
    hit = ts - 0.05                                    # bag lands right on "Sacks"
    lineup(t, 0, ex_p="determined", ex_b="determined")
    qb = BS[0]; q0 = V(0, 5.0)
    contact = q0 + V(0, -0.85)
    tr0 = max(tsnap + 0.2, hit - 1.6)                  # Santa waits in his stance, then a short hard sprint
    ru = clamp((t - tr0) / max(0.3, hit - 0.25 - tr0))
    sp = V(0, -2.4).lerp(contact, ru * ru * (3 - 2 * ru))
    for k, g in enumerate(BS[1:3]):                    # the guards get bulldozed out of the A gap
        sh = ease(clamp((t - (tr0 + 0.35)) / 0.35)) * (-1.1 if k == 0 else 1.1)
        g.set_face("shocked" if sh else "determined")
        g.pose((-1 if k == 0 else 1) + sh, 1.0, 180 + 25 * sh, crouch=0.35, lean=15 - 10 * abs(sh), armL=(60, 10), armR=(60, -10))
    # QB: drops back, sees Santa, gets flattened (smooth fall, no pop)
    if t < hit:
        dz = clamp((t - tsnap) / 0.6)
        qb.set_face("bored" if t < tsnap else ("scared" if ru > 0.4 else "determined"))
        qb.pose(q0.x, q0.y + 0.6 * dz, 180, armL=(50, 10), armR=(90 + 20 * dz, -20), elL=40, elR=70, lean=-8 * dz)
    else:
        k = ease(clamp((t - hit) / 0.45))
        qb.set_face("shocked" if k < 0.6 else "flop")
        qb.pose(q0.x, q0.y + 0.6 + 1.4 * k, 180, armL=(20, 60 + 60 * k), armR=(20, 60 + 60 * k), legL=30 * k, legR=20 * k)
        qb.root.rotation_euler = (math.radians(-80 * k), 0, math.radians(-180))
        qb.root.location.z = 0.25 * math.sin(math.pi * min(1, k * 1.2)) + 0.28 * k
    # Santa: stance, sprint, one continuous overhead swing of the toy bag, follow-through
    if t < tr0:
        stand(santa, V(0, -2.4), 0, "determined", crouch=0.45, lean=25, armL=(60, 10), armR=(60, -10), elL=20, elR=20)
    elif t < hit - 0.25:
        walk(santa, sp, 0, t, "hyped", rate=15, amp=55, lean=18, armR=(150, -10), elR=40)
    else:
        sw = clamp((t - (hit - 0.25)) / 0.45)          # 150 deg (bag cocked overhead) -> 20 deg (follow-through)
        ang = lerp(160, 10, ease(sw))
        p = contact + V(0, 0.5 * ease(clamp((t - hit) / 0.5)))
        stand(santa, p, 0, "hyped" if sw < 1 else "smug", armR=(ang, -10), elR=lerp(40, 5, sw), armL=(30 + 20 * sw, 25), lean=lerp(10, 28, sw), crouch=0.1 * sw)
    WD.settle()
    TOYBAG.location = palm(santa, "R") + V(0, 0.18, 0.12)
    TOYBAG.rotation_euler = (t * 3.0, 0, 0)
    impact(t, hit, head_of(qb) + V(0, -0.2, -0.2), 1.6, 0.3)
    if t < tr0 + 0.2:
        cam(V(8.0, -6.0, 2.6), V(0, 0.8, 1.0), 24)
    else:
        u = ease(clamp((t - tr0) / 1.2)); u2 = ease(clamp((t - hit) / 0.6))
        cam(V(6.0, lerp(-1.0, 2.6, u) + 1.2 * u2, 1.8), V(0, 3.4 + 1.6 * u2, 1.0), 26, amp=0.06 if 0 < t - hit < 0.35 else 0, t=t)


def s03_reindeer(t):
    reset(t)
    th = W("03_reindeer", "holding")
    for k, h in enumerate(DEER):
        p = V(-5.25 + k * 1.5, -1.0, 0)
        deer_pose(h, p, (0, 0, 0), t + k * 0.3, gait=0.35 if t > th else 0.1, rate=9.0)
    for k, g in enumerate(BS):
        g.set_face("shocked" if t > th else "determined"); g.pose(-4.5 + k * 3, 1.2, 180, crouch=0.4, lean=20, armL=(60, 10), armR=(60, -10))
    stand(santa, V(0, -5.5), 0, "smug", armL=(10, 10), armR=(10, -10))
    blowing = th - 0.1 < t < th + 1.6
    stand(REF, V(6.5, -2.5), 270, "stern", armR=(0, 150 + 25 * math.sin(t * 9)) if t > th else (10, -10), armL=(15, 10))
    blow(blowing)
    for k, f in enumerate(FLAGS):
        tk = th + k * 0.18
        if t < tk:
            continue
        u = clamp((t - tk) / 0.6)
        frm = V(6.5, -2.5, 2.3); to = V(-5.25 + k * 1.5, -1.0, 1.6)
        f.location = WD.ball_arc(frm, to, u, 3.0); f.rotation_euler = (u * 9, u * 7, 0)
        if u >= 1:
            f.location = V(to.x, to.y - 0.4, 0.03)
    u = ease(clamp((t - L("03_reindeer")) / 4.0))
    cam(V(lerp(-2, 2, u), -11, 4.2), V(0, -0.5, 1.0), 28)


def s04_list(t):
    reset(t)
    tl0 = W("04_list", "naughty"); te = W("04_list", "everybody's"); tr = W("04_list", "ref", 1)
    stand(REF, V(0, 0), 180, "stern" if t < tr else "shocked", armL=(75, 14), armR=(75, -14), elL=35, elR=35, head=-12 if t < tr else 5)
    WD.settle()
    hl, hr = palm(REF, "L"), palm(REF, "R")
    top = (hl + hr) * 0.5 + V(0, -0.08, 0)
    ROLL_T.location = top
    drop = top.z - 0.04                               # paper hanging from the hands to the turf
    unv = ease(clamp((t - tl0) / 0.5))                # first: the paper drops from the top roller
    vlen = max(0.15, drop * unv)
    PAPV.location = V(top.x, top.y - 0.03, top.z - vlen / 2); PAPV.scale = (XBASE[PAPV.name][0], XBASE[PAPV.name][1], vlen)
    run_ = 0.0 if t < te else 13.0 * ease(clamp((t - te) / 1.3))   # then it rolls out along the field toward the camera
    if unv >= 1 and run_ > 0.05:
        y0 = top.y - 0.03
        PAPH.location = V(top.x, y0 - run_ / 2, 0.02); PAPH.scale = (XBASE[PAPH.name][0], run_, XBASE[PAPH.name][2])
        ROLL_B.location = V(top.x, y0 - run_, 0.09); ROLL_B.rotation_euler = (-run_ / 0.09, 0, 0)
    else:
        ROLL_B.location = V(top.x, top.y - 0.03, top.z - vlen - 0.02); ROLL_B.rotation_euler = (t * 2, 0, 0)
    n = 0
    for k in range(int(vlen / 0.12)):                 # writing on the hanging part
        if n >= len(LINES): break
        LINES[n].location = V(top.x + (0.08 if k % 3 == 0 else 0), top.y - 0.045, top.z - 0.1 - k * 0.12); LINES[n].scale = (0.45 * (0.7 if k % 4 else 1.0), 0.02, 0.012); n += 1
    for k in range(int(run_ / 0.25)):                 # writing on the part on the ground
        if n >= len(LINES): break
        LINES[n].location = V(top.x + (0.1 if k % 3 == 0 else -0.05), top.y - 0.25 - k * 0.25, 0.035)
        LINES[n].scale = (0.45 * (1.0 if k % 4 else 0.6), 0.06, 0.012); n += 1
    for k, g in enumerate(PS[:2] + BS[:2]):
        x = -3 + 2 * k if k < 2 else -3 + 2 * k + 1
        stand(g, V(x, -4.5 - (k % 2)), face_to(V(x, -4.5), V(0, 0)) + 180 if t > te else face_to(V(x, -4.5), V(0, 0)), "scared" if t > te else "bored")
    if t < te - 0.1:
        hd = head_of(REF); cam(hd + V(2.4, -2.8, -0.3), (hd + top) * 0.5 + V(0, 0, -0.2), 30)
    elif t < tr - 0.1:
        u = ease(clamp((t - te) / 1.4))
        cam(V(lerp(1.5, 3.0, u), lerp(-4, -9.5, u), lerp(1.8, 4.2, u)), V(0, lerp(-0.5, -4.5, u), 0.6), 28)
    else:
        hd = head_of(REF); cam(hd + V(0.7, -2.1, 0.35), hd + V(0, 0, 0.05), 30)


def s05_coal(t):
    reset(t)
    a = t - L("05_coal"); tl = W("05_coal", "leaves")
    lx = HW + 4.0
    for k, o in enumerate(LOCKERS):
        o.location = V(lx + 1.2, -5 + 2 * k, 1.1)
    guys = PS[:3] + BS[:3]
    for k, g in enumerate(guys):
        stand(g, V(lx, -5 + 2 * k), 270, "shocked" if t > tl else "bored")
    if t < tl - 0.1:
        stand(REF, V(lx - 2.2, -2.0), face_to(V(lx - 2.2, -2.0), V(lx - 1.2, -8)), "stern", armR=(0, 90), elR=0)
        blow(True)
    p = V(lx - 1.2, lerp(-8.0, 7.0, clamp((t - tl + 0.3) / (L("06_end") - tl))))
    walk(santa, p, 0, t, "smug", rate=7, amp=28, lean=4, armR=(40 + 20 * math.sin(t * 7), -25), elR=60)
    for k, c in enumerate(COAL[:6]):
        ty = -5 + 2 * k
        if p.y > ty:
            c.location = V(lx - 0.55, ty + 0.15 * math.sin(k), 0.12)
    cam(V(lx - 5.0, p.y - 3.5, 1.6), V(lx - 0.6, p.y + 1.0, 0.7), 26)


def s06_end(t):
    reset(t)
    a = t - L("06_end"); tn = W("06_end", "nobody")
    for k, g in enumerate(PS):
        lie(g, V(-4.5 + k * 3, -1.5), 0, "sad")
    for k, g in enumerate(BS[:2]):
        stand(g, V(-1.5 + 3 * k, -4.0), 180, "stare" if t > tn else "bored")
    u = ease(clamp(a / 4.5))
    SL.location = V(lerp(0, 6, u), lerp(8, 40, u), lerp(1.0, 22, u)); SL.rotation_euler = (math.radians(-12 * u), 0, 0)
    place_team(t, fly=u > 0.05)
    WD.settle()
    sit_at(santa, SL.matrix_world @ V(0, -0.4, 1.05), 0, "hyped", armR=(20, 160), elR=10)
    if t < tn - 0.1:
        cam(V(2.0, -9.0, 1.2), V(lerp(0, 4, u), lerp(6, 30, u), lerp(1.5, 14, u)), 24)
    else:
        cam(V(0, -9.5, 1.7), V(0, -4.0, 1.6), 30)


SHOTS_ = [("s00_hook", None, s00_hook), ("s01_signed", "01_signed", s01_signed), ("s02_snap", "02_snap", s02_snap),
          ("s03_reindeer", "03_reindeer", s03_reindeer), ("s04_list", "04_list", s04_list), ("s05_coal", "05_coal", s05_coal), ("s06_end", "06_end", s06_end)]
_st = [0.0 if l is None else L(l) - 0.12 for n, l, f in SHOTS_]
SHOTS = [(n, _st[i], _st[i + 1] if i + 1 < len(_st) else DUR, f, False) for i, (n, l, f) in enumerate(SHOTS_)]
json.dump([[n, a, b] for n, a, b, f, s in SHOTS], open(os.path.join(HERE, "shots.json"), "w"))
if __name__ == "__main__":
    run(SHOTS, DUR)
