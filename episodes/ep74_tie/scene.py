"""Ep74: Steelers and Ravens have to keep playing until somebody wins... and Netflix streams it.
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
NAVY, SILV, WHT_, BLK = (0.04, 0.09, 0.26), (0.74, 0.76, 0.8), (0.97, 0.97, 0.97), (0.07, 0.07, 0.08)
FRED = (0.72, 0.06, 0.09)
RED_ = (0.8, 0.1, 0.1)
_before = set(bpy.data.objects)
build_field(endzone=(0.08, 0.08, 0.09), crowd_cols=[(0.08, 0.08, 0.09), (0.95, 0.75, 0.1), (0.25, 0.12, 0.45), WHT_, (0.08, 0.08, 0.09), (0.2, 0.2, 0.22)])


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


random.seed(74)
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
GOLD = (0.98, 0.74, 0.1)
PURP = (0.24, 0.1, 0.45)


def BG(name, h, kit, look, faces=FACES):
    g = Goof(name, h, kit, look, faces=faces)
    blockify(g, kit, look)
    return g


def PIT(n):
    return dict(football=True, helmet=BLK, helmet_stripe=GOLD, jersey=BLK, trim=GOLD, shorts=GOLD, socks=BLK, shoes=BLK, sleeves=True, number=n)


def BAL(n):
    return dict(football=True, helmet=BLK, helmet_stripe=PURP, jersey=PURP, trim=BLK, shorts=WHT_, socks=PURP, shoes=BLK, sleeves=True, number=n)


PS = [BG(f"pit{k}", 1.85 + 0.04 * (k % 2), PIT((90, 7, 55, 26)[k]), dict(skin=SKINS[(0, 1, 3, 5)[k]], build=1.15 + 0.1 * (k % 3))) for k in range(4)]
BS = [BG(f"bal{k}", 1.85 + 0.04 * (k % 2), BAL((32, 8, 99, 44)[k]), dict(skin=SKINS[(2, 0, 4, 3)[k]], build=1.15 + 0.1 * (k % 3))) for k in range(4)]
KICK = BG("kick", 1.78, PIT(3), dict(skin=SKINS[1], build=1.0))
KID = BG("kid", 1.05, dict(football=False, jersey=GOLD, trim=PURP, shorts=PURP, socks=GOLD, shoes=BLK, sleeves=True, number=13),
         dict(skin=SKINS[5], build=1.0, hair=(0.15, 0.1, 0.07), hair_style="afro"))
T13 = BG("t13", 1.9, dict(football=True, helmet=GOLD, helmet_stripe=PURP, jersey=GOLD, trim=PURP, shorts=PURP, socks=GOLD, shoes=BLK, sleeves=True, number=13),
         dict(skin=SKINS[5], build=1.1))
REF = BG("ref", 1.82, dict(jersey=WHT_, trim=BLK, stripes=True, pants=BLK, shoes=BLK, sleeves=False), dict(skin=SKINS[1], build=1.2, hair_style="bald"))
PLAYERS = [*PS, *BS, KICK]
PEOPLE = [*PLAYERS, KID, T13, REF]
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


def reset(t):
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


# ================================================================ shots
def s00_hook(t):
    reset(t)
    lineup(t)
    stand(REF, V(6, 0), 270, "stern")
    u = ease(clamp(t / 4.0))
    cam(V(lerp(9, 6.5, u), lerp(-1.5, -0.5, u), lerp(2.6, 1.8, u)), V(0, 0, 0.9), 24)


def s01_ot(t):
    reset(t)
    a = t - L("01_ot")
    # punt it back and forth forever
    pp, bp = V(-1, -8), V(1, 8)
    stand(PS[1], pp, 0, "bored", armL=(80, 10), armR=(80, -10))
    stand(BS[1], bp, 180, "bored", armL=(80, 10), armR=(80, -10))
    per = 1.2
    k = int(a / per); u = (a % per) / per
    frm, to = (palm(PS[1], "R"), palm(BS[1], "R")) if k % 2 == 0 else (palm(BS[1], "R"), palm(PS[1], "R"))
    BALL.location = WD.ball_arc(frm, to, u, 7.0); BALL.rotation_euler = (u * 15, 0, 0)
    for j, g in enumerate(PS[2:] + BS[2:]):
        stand(g, V(-6 + 4 * j, -3 + 2 * (j % 2)), 90 if j % 2 else 270, "bored", head=-25)
    stand(REF, V(4, 0), 180, "flop", armL=(0, 45), armR=(0, 45), elL=60, elR=60)
    cam(V(11, -2, 2.6), V(0, 0, 2.6), 18)


def s02_day9(t):
    reset(t)
    tk, tsh = W("02_day9", "kicker"), W("02_day9", "somebody's")
    if t < tk - 0.1:                                                        # sleeping on the fifty
        for k, g in enumerate(PS + BS):
            p = V(-7 + k * 2.0, (-1.3 if k < 4 else 1.3))
            lie(g, p, 0 if k < 4 else 180)
            BAGS[k].location = p + V(0, (0.6 if k < 4 else -0.6), 0.3)
        u = ease(clamp((t - L("02_day9")) / 2.6))
        cam(V(lerp(-2, 2, u), -6, lerp(9, 7, u)), V(0, 0, 0), 26)
        return
    if t < tsh - 0.1:                                                       # kicker beard
        stand(KICK, V(0, -20), 0, "stare")
        beard(KICK, lerp(0.4, 1.15, ease(clamp((t - tk) / 0.8))))
        hd = head_of(KICK)
        cam(hd + V(0.6, 2.6, -0.2), hd + V(0, 0, -0.5), 28)
        return
    # the cooler
    sx = HW + 3.0
    COOLER.location = V(sx, 0, 0)
    BENCH.location = V(sx + 1.6, 0, 0.25)
    g = BS[2]
    g.set_face("determined"); g.pose(sx, 0, 270, z=0.8, crouch=0.95, lean=10, armL=(60, 20), armR=(60, -20), elL=60, elR=60)
    for k, o in enumerate((PS[0], PS[2], BS[0])):
        stand(o, V(sx + 3.0 + k * 1.1, -3 + k * 3), 90 if k != 1 else 0, "shocked" if k == 1 else "flop", head=-10)
    cam(V(sx - 3.6, -3.0, 1.6), V(sx + 0.5, 0, 1.1), 24)


def s03_netflix(t):
    reset(t)
    tno = W("03_netflix", "nobody")
    lineup(t, 0, ex_p="bored", ex_b="bored")
    stand(REF, V(6, 0), 270, "flop")
    if t >= tno - 0.1:
        CROWD.location = (0, 0, -60)                                        # empty stands
        u = ease(clamp((t - tno) / 1.2))
        cam(V(0, -lerp(40, 70, u), lerp(16, 30, u)), V(0, 10, 0), 20)
        return
    cam(V(8, -1.5, 2.2), V(0, 0, 0.9), 22)


def s04_kid(t):
    reset(t)
    tname = W("04_kid", "name")
    a = t - L("04_kid")
    dad, mom = PS[0], BS[3]
    stand(dad, V(-1.2, 0), 90, "hyped", armR=(20, -30), elR=10)
    stand(mom, V(1.2, 0), 270, "hyped", armL=(20, 30), elL=10)
    b = math.sin(a * 9)
    KID.set_face("hyped"); KID.pose(0, -0.4, 180, armL=(0, 150 + 15 * b), armR=(0, 150 - 15 * b), elL=10, elR=10)
    KID.root.location.z += 0.1 * abs(b); WD.settle()
    for k, g in enumerate((PS[1], PS[2], BS[0], BS[1])):
        stand(g, V(-4 + k * 2.6, 2.5), 180, "shocked" if k % 2 else "sad", armL=(10, 10), armR=(10, 10))
    if t < tname - 0.1:
        cam(V(1.5, -7.5, 1.6), V(0, 0, 0.9), 24)
    else:
        hd = head_of(KID)
        cam(hd + V(0.3, -2.2, -0.05), hd + V(0, 0, -0.35), 28)


def s05_cancel(t):
    reset(t)
    lineup(t, 0, ex_p="flop", ex_b="flop")
    a = t - L("05_cancel")
    if a > 1.3:                                                            # the snap goes on
        u = clamp((a - 1.3) / 0.5)
        BALL.location = WD.ball_arc(V(-1, -0.6, 0.3), V(-1, -5, 1.2), u, 0.5)
    CROWD.location = (0, 0, -60)
    cam(V(7, -1.0, 2.0), V(0, 0, 0.8), 22)


KSPOT = V(0, GL - 13 * YD)
LOS = KSPOT.y + 7 * YD


def kick_scene(t, tkick, block=True):
    """year 40: old men on the line, Thirteen kicks."""
    for k, g in enumerate(BS):
        g.set_face("determined"); g.pose(-2.4 + k * 1.6, LOS + 1.0, 180, crouch=0.5, lean=30, armL=(60, 10), armR=(60, -10), elL=20, elR=20)
        beard(g, 1.0)
    for k, g in enumerate(PS):
        g.set_face("bored"); g.pose(-2.4 + k * 1.6, LOS - 1.0, 0, crouch=0.5, lean=30, armL=(60, 10), armR=(60, -10), elL=20, elR=20)
        beard(g, 1.0)
    holder = KICK
    holder.set_face("bored"); holder.pose(KSPOT.x - 0.6, KSPOT.y + 0.6, 90, crouch=0.8, lean=20, armR=(70, -10), elR=20)
    beard(KICK, 1.2)
    a = t - tkick
    run_ = clamp((a + 0.5) / 0.5)
    sw = 0 if a < -0.1 else 75 * clamp((a + 0.1) / 0.15)
    T13.set_face("determined" if a < 0.2 else "shocked")
    T13.pose(KSPOT.x - 0.4, KSPOT.y - 2.0 + 1.6 * run_, 10, legR=sw, legL=-10, armL=(30, 40), armR=(30, -40))
    WD.settle()
    if a < 0:
        BALL.location = KSPOT + V(0, 0, 0.3); BALL.rotation_euler = (math.pi / 2, 0, 0)
        return None
    blk = BS[1]
    hand = palm(blk, "R")
    if block:
        ub = clamp(a / 0.22)
        if ub < 1:
            BALL.location = KSPOT.lerp(hand, ub) + V(0, 0, 0.3 + 1.5 * ub); BALL.rotation_euler = (a * 20, 0, 0)
        else:
            u2 = clamp((a - 0.22) / 0.9)
            BALL.location = WD.ball_arc(hand, hand + V(5, -8, 0), u2, 3.0); BALL.rotation_euler = (a * 25, a * 9, 0)
        return hand
    return None


def s06_year40(t):
    reset(t)
    tk = W("06_year40", "kick")
    kick_scene(t, tk + 10)                                                 # set, not kicked yet
    for g in BS:
        g.set_face("determined")
    u = ease(clamp((t - L("06_year40")) / 3.0))
    hd = head_of(T13)
    cam(KSPOT + V(lerp(1.8, 1.0, u), -lerp(4.5, 3.2, u), lerp(2.0, 1.7, u)), V(0, LOS + 2, 1.1), lerp(22, 26, u))


def s07_block(t):
    reset(t)
    tb = L("07_block") - 0.05
    # the blocker leaps with an arm up at the kick
    hand = kick_scene(t, tb - 0.15)
    blk = BS[1]
    blk.set_face("hyped"); blk.pose(-0.8, LOS + 0.6, 180, armR=(0, 175), elR=0, armL=(0, 150), elL=10)
    blk.root.location.z = 0.5 * math.sin(math.pi * clamp((t - tb + 0.4) / 0.8)); WD.settle()
    if hand is not None:
        impact(t, tb + 0.07, palm(blk, "R"), 1.4, 0.3)
    cam(V(5.5, LOS - 2.5, 1.6), V(-0.5, LOS - 1.2, 1.4), 22, amp=0.06 if 0 < t - tb < 0.35 else 0, t=t)


def s08_end(t):
    reset(t)
    for k, g in enumerate(PS + BS):
        p = V(-7 + k * 2.0, LOS + (-1.5 if k < 4 else 1.5))
        lie(g, p, 0 if k < 4 else 180, "sad")
        beard(g, 1.0)
    T13.set_face("sad"); T13.pose(0.5, KSPOT.y + 1, 180, crouch=0.7, lean=40, head=30, armL=(10, 10), armR=(10, 10))
    cry(T13, t)
    a = t - L("08_end")
    u = ease(clamp(a / 3.4))
    hd = head_of(T13)
    cam(hd + V(lerp(0.6, 4, u), -lerp(2.4, 8, u), lerp(0.0, 7, u)), hd.lerp(V(0, LOS, 0), u) + V(0, 0, -0.3), lerp(28, 22, u))


SHOTS_ = [("s00_hook", None, s00_hook), ("s01_ot", "01_ot", s01_ot), ("s02_day9", "02_day9", s02_day9), ("s03_netflix", "03_netflix", s03_netflix),
          ("s04_kid", "04_kid", s04_kid), ("s05_cancel", "05_cancel", s05_cancel), ("s06_year40", "06_year40", s06_year40),
          ("s07_block", "07_block", s07_block), ("s08_end", "08_end", s08_end)]
_st = [0.0 if l is None else L(l) - 0.12 for n, l, f in SHOTS_]
SHOTS = [(n, _st[i], _st[i + 1] if i + 1 < len(_st) else DUR, f, False) for i, (n, l, f) in enumerate(SHOTS_)]
json.dump([[n, a, b] for n, a, b, f, s in SHOTS], open(os.path.join(HERE, "shots.json"), "w"))
if __name__ == "__main__":
    run(SHOTS, DUR)
