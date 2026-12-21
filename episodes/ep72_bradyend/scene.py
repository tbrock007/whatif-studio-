"""Ep72: down 28-3 with prime Brady... except you are the Falcons.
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
build_field(endzone=FRED, crowd_cols=[FRED, BLK, WHT_, NAVY, FRED, (0.2, 0.2, 0.22)])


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


random.seed(71)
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


def US(n):
    return dict(football=True, helmet=SILV, helmet_stripe=FRED, jersey=NAVY, trim=FRED, shorts=SILV, socks=NAVY, shoes=BLK, sleeves=True, number=n)


def THEM(n):
    return dict(football=True, helmet=BLK, helmet_stripe=FRED, jersey=FRED, trim=BLK, shorts=WHT_, socks=BLK, shoes=BLK, sleeves=True, number=n)


BRADY = BG("brady", 1.93, US(12), dict(skin=(0.93, 0.76, 0.63), build=1.1))
WR = BG("wr", 1.8, US(11), dict(skin=(0.93, 0.77, 0.64), build=1.05))
FAL = [BG(f"fal{k}", 1.85 + 0.05 * (k % 2), THEM((55, 21, 97, 44)[k]), dict(skin=SKINS[(0, 2, 3, 5)[k]], build=1.2 + 0.1 * (k % 3))) for k in range(4)]
KICK = BG("kick", 1.78, THEM(3), dict(skin=SKINS[1], build=1.0))
PRINTER_GUY = BG("printguy", 1.8, dict(jersey=BLK, trim=FRED, pants=(0.25, 0.25, 0.3), shoes=BLK, sleeves=True),
                 dict(skin=SKINS[4], build=1.4, hair=(0.3, 0.2, 0.1), hair_style="short", beard=(0.3, 0.2, 0.1), beard_style="goatee"))
PEOPLE = [BRADY, WR, *FAL, KICK, PRINTER_GUY]
WD.settle()

# ================================================================ props
POWM = STR.glow("pow", (1.0, 0.95, 0.4), 5.0, alpha=0.9)
POW = ico("powburst", 0.3, (0, -3000, -500), POWM, None, 1); POW.visible_shadow = False
TEARM = STR.glow("tear", (0.5, 0.8, 1.0), 2.0)
TEARS = [ico(f"tear{k}", 0.035, (0, -3000, -500), TEARM, None, 1) for k in range(8)]
CONF = [ico(f"conf{k}", 0.06, (0, -3000, -500), STR.glow(f"confm{k % 4}", ((1, 0.85, 0.2), (0.9, 0.15, 0.15), (0.2, 0.4, 0.95), (1, 1, 1))[k % 4], 2.5), None, 1)
        for k in range(60)]
BALL = make_football(); BALL.location = (0, -3000, -500); BALL.scale = tuple(v * 1.9 for v in BALL.scale)
BALL.hide_render = False
for _c in BALL.children_recursive:
    _c.hide_render = False
# t-shirt printer: a table, a machine, shirts that fly out reading 28-3
SIDE = HW + 2.5
PRN = empty("printer", (SIDE, 2.0, 0))
cube((1.6, 0.8, 0.08), (0, 0, 0.9), M("table", (0.75, 0.75, 0.78)), PRN)
for sx in (-1, 1):
    for sy in (-1, 1):
        cube((0.06, 0.06, 0.9), (sx * 0.7, sy * 0.33, 0.45), M("leg", (0.3, 0.3, 0.32)), PRN)
cube((0.7, 0.5, 0.45), (-0.35, 0, 1.17), M("machine", (0.18, 0.18, 0.2)), PRN)
cube((0.5, 0.02, 0.1), (-0.35, -0.26, 1.25), STR.glow("ready", (0.2, 1.0, 0.3), 3.0), PRN)
SHIRTS = []
for k in range(6):
    sh = empty(f"shirt{k}")
    cube((0.5, 0.04, 0.55), (0, 0, 0), M("shirtm", FRED), sh)
    for sx in (-1, 1):
        cube((0.18, 0.04, 0.18), (sx * 0.32, 0, 0.17), M("shirtm", FRED), sh)
    tx = STR.sign_text("28-3", 0.16, (1, 1, 1), (0, 0, 0)); tx.parent = sh; tx.matrix_parent_inverse = Matrix.Identity(4); tx.location = (-0.17, -0.03, -0.05)
    SHIRTS.append(sh)
FOLD = M("fold", FRED)
HELD = [cube((0.42, 0.34, 0.06), (0, -3000, -500), FOLD) for k in range(6)]
random.seed(72)
PILE = []
for k in range(110):
    o = cube((0.5, 0.42, 0.07), (0, -3000, -500), FOLD)
    o["ang"] = random.uniform(0, TAU); o["rad"] = random.uniform(0.0, 1.0); o["rot"] = random.uniform(-0.6, 0.6); o["tilt"] = random.uniform(-0.4, 0.4)
    PILE.append(o)
PROPS = [POW, *TEARS, *CONF, BALL, *SHIRTS, *HELD, *PILE]
BASESC = {o.name: tuple(o.scale) for o in PROPS}
WD.settle()


def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    park(*PROPS)
    for o in PROPS:
        o.scale = BASESC[o.name]; o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0)


def impact(t, t_hit, p, size=1.0, dur=0.25):
    a = t - t_hit
    if not (0 <= a < dur) or p is None:
        return
    k = a / dur
    POW.location = p; sc = (0.5 + 1.2 * k) * size; POW.scale = (sc * (1 - k * 0.5),) * 3


def wave(t, k=0):
    w = 12 * math.sin(t * 9 + k)
    return dict(armL=(0, 150 + w), armR=(0, 150 - w), elL=15, elR=15)


def dance(g, p, face, t, k=0, ex="hyped"):
    g.set_face(ex)
    b = math.sin(t * 8 + k)
    g.pose(p.x, p.y, face, armL=(20 + 60 * max(0, b), 40), armR=(20 + 60 * max(0, -b), -40), elL=70, elR=70, lean=6 * b, legL=10 * b, legR=-10 * b)
    g.root.location.z += 0.08 * abs(b); WD.settle()


def cry(g, t):
    hd = head_of(g)
    for k, o in enumerate(TEARS):
        u = (t * 1.6 + k * 0.25) % 1
        sx = -1 if k % 2 else 1
        o.location = hd + V(sx * 0.17 + sx * 0.35 * u, -0.15, 0.03 - 0.9 * u * u)


def confetti(t, t0, c, spread=6.0):
    a = t - t0
    if a < 0:
        return
    for k, o in enumerate(CONF):
        x = math.sin(k * 12.9898) * spread; y = math.sin(k * 78.233) * spread
        z = 9 - ((a * (1.4 + (k % 5) * 0.2) + k * 0.13) % 9)
        o.location = c + V(x + 0.3 * math.sin(a * 3 + k), y, z); o.rotation_euler = (a * 4 + k, a * 3, 0)


QB = V(0, -10)
EZ_Y = GL + EZ / 2


# ================================================================ shots
def s00_hook(t):
    reset(t)
    p = V(0, 0)
    stand(BRADY, p, 180, "smug" if t < 2.4 else "determined", armR=(60, -10), elR=80, armL=(20, 10))
    BALL.location = palm(BRADY, "R") + V(0, -0.1, 0.12); BALL.rotation_euler = (math.pi / 2, 0, 0)
    u = ease(clamp(t / 4.4))
    hd = head_of(BRADY)
    cam(hd + V(lerp(2.0, 0.5, u), -lerp(7.0, 2.4, u), lerp(1.2, -0.1, u)), hd + V(0, 0, -0.3), 26)


def s01_falcons(t):
    reset(t)
    tcel, tsome, tprint = W("01_falcons", "celebrating"), W("01_falcons", "somebody's"), W("01_falcons", "printing")
    base = V(SIDE - 1.2, -2.0) if t < tsome - 0.1 else V(SIDE - 3.5, -7.0)
    for k, g in enumerate(FAL):
        q = base + V((k % 2) * -1.3, k * 1.3)
        dance(g, q, -90 + 20 * math.sin(k), t, k * 1.7, "hyped")
    if t < tsome - 0.1:
        cam(base + V(-7.5, -1.5, 2.2), base + V(0, 2.0, 1.2), 26)
        return
    gp = PRN.location + V(0.2, -0.9, 0)
    stand(PRINTER_GUY, gp, 0, "hyped", armR=(70, -10), elR=40, armL=(70, 10), elL=40)
    for k, sh in enumerate(SHIRTS):
        a = t - tprint + 0.2 - k * 0.22
        if a < 0:
            continue
        u = min(1.0, a / 0.6)
        sh.location = PRN.location + V(-0.35 + u * 0.6, -0.3 - u * 0.6, 1.3 + 1.6 * u - 2.4 * u * u + 0.02 * k); sh.rotation_euler = (0, 0, 0.3 * k)
        if u >= 1:
            sh.location = PRN.location + V(0.25 + 0.1 * k, -0.9 - 0.05 * k, 0.95 + 0.02 * k); sh.rotation_euler = (math.pi / 2, 0, 0.4 * k)
    cam(PRN.location + V(-2.4, -3.6, 1.8), PRN.location + V(0, -0.4, 1.2), 26)


def s02_tds(t):
    reset(t)
    t1, t2, tk = W("02_tds", "touchdown"), W("02_tds", "touchdown", 1), W("02_tds", "kicker")
    if t < tk - 0.1:
        n = 0 if t < t2 - 0.6 else 1
        tc = (t1, t2)[n]
        tthrow = tc - 1.0
        rp = V((-4, 4)[n], EZ_Y - 1.0)
        thr = t > tthrow
        stand(BRADY, QB, 0, "determined", armR=(150 if not thr else 95, -10), elR=60 if not thr else 10, armL=(50, 15))
        u = clamp((t - tthrow) / 0.9)
        if u < 1:
            BALL.location = WD.ball_arc(palm(BRADY, "R") + V(0, 0, 0.1), rp + V(0, 0, 1.6), u, 6.0); BALL.rotation_euler = (math.pi / 2, u * 12, 0)
            stand(WR, rp, 180, "determined", armL=(85, 12), armR=(85, -12), elL=10, elR=10)
            if u < 0.45:
                cam(QB + V(2.4, -4.0, 2.2), QB + V(0, 6, 1.6), 24)
            else:
                cam(rp + V(3.5, -6.0, 2.2), rp + V(0, 0, 1.5), 26)
        else:
            stand(WR, rp, 180, "hyped", **wave(t))
            BALL.location = palm(WR, "R") + V(0, 0, 0.15)
            impact(t, tc - 0.05, rp + V(0, 0, 2.2), 1.2)
            cam(rp + V(2.6, -5.0, 1.6), rp + V(0, 0, 1.4), 24, amp=0.04 if t < tc + 0.3 else 0.0, t=t)
        return
    kp = V(SIDE - 2.0, 1.0)
    stand(KICK, kp, -90, "sad", armL=(80, -15), armR=(80, 15), elL=120, elR=120, head=8)
    cry(KICK, t)
    hd = head_of(KICK)
    cam(hd + V(-2.4, -0.4, -0.1), hd + V(0, 0, -0.2), 28)


def s03_ot(t):
    reset(t)
    twins, tfuck = W("03_ot", "wins"), W("03_ot", "fucking")
    p = V(0, 4)
    for k, g in enumerate(FAL):
        q = p + V(-3 + k * 2, 5.5 + (k % 2))
        g.set_face("sad"); g.pose(q.x, q.y, 180, crouch=0.5, lean=30, head=20, armL=(10, 10), armR=(10, 10))
    if t < twins - 0.05:
        stand(BRADY, p, 180, "determined", armR=(60, -10), elR=80)
        BALL.location = palm(BRADY, "R") + V(0, -0.1, 0.12)
        cam(p + V(1.5, -7, 1.6), p + V(0, 2, 1.3), 26)
        return
    stand(BRADY, p, 180, "smug" if t > tfuck - 0.1 else "hyped", **wave(t))
    confetti(t, twins - 0.3, p + V(0, 1))
    hd = head_of(BRADY)
    if t < tfuck - 0.1:
        cam(p + V(2.0, -6.5, 1.2), p + V(0, 1.5, 1.6), 24)
    else:
        cam(hd + V(0.5, -2.3, -0.3), hd + V(0, 0, -0.2), 26)


KP = PRN.location + V(0.4, -1.4)


def printer_spit(t, t0):
    for k, sh in enumerate(SHIRTS):
        a = (t - t0 + k * 0.18) % 1.08
        u = min(1.0, a / 0.6)
        sh.location = PRN.location + V(-0.35 + u * 0.6, -0.3 - u * 0.6, 1.3 + 1.6 * u - 2.4 * u * u); sh.rotation_euler = (u * 2, 0, 0.3 * k)


def pile(t, t0, dur, n_max=110, cx=None):
    c = cx or KP
    n = int(n_max * clamp((t - t0) / dur))
    for k, o in enumerate(PILE[:n]):
        layer = k / n_max
        r = (1.4 - 1.0 * layer) * math.sqrt(o["rad"]) + 0.3
        h = 1.25 * layer + 0.04
        o.location = c + V(r * math.cos(o["ang"]), r * math.sin(o["ang"]), h); o.rotation_euler = (o["tilt"], 0, o["rot"] + o["ang"])


def s04_except(t):
    reset(t)
    p = V(0, 4)
    stand(BRADY, p, 180, "smug", **wave(t))
    confetti(t, L("04_except") - 1.0, p + V(0, 1))
    hd = head_of(BRADY)
    tw = W("05_you", "you're") - 0.35
    u = ease(clamp((t - tw) / 0.3))                                     # whip pan toward the sideline
    cam(hd + V(0.6, -2.6, -0.3), hd + V(lerp(0, 9, u), lerp(0, -2, u), -0.2), 26)


def s05_you(t):
    reset(t)
    for k, g in enumerate(FAL[:3]):
        q = KP + V(1.6 + k * 0.9, 1.0 + (k % 2) * 0.8)
        g.set_face("sad"); g.pose(q.x, q.y, -90, crouch=0.3, lean=25, head=20, armL=(10, 10), armR=(10, 10))
    stand(KICK, KP, -90, "sad", armL=(80, -15), armR=(80, 15), elL=120, elR=120, head=8)
    cry(KICK, t)
    hd = head_of(KICK)
    a = t - L("05_you") + 0.12
    k = ease(clamp(a / 0.35))
    cam(hd + V(lerp(-6, -2.4, k), -0.6, 0.2), hd + V(0, 0, -0.2), 28, amp=0.05 if a < 0.4 else 0.0, t=t)


def s06_shirts(t):
    reset(t)
    stand(KICK, KP, -90, "sad", armL=(70, 15), armR=(70, -15), elL=30, elR=30, head=10)
    cry(KICK, t)
    mid = (palm(KICK, "L") + palm(KICK, "R")) / 2
    for k, o in enumerate(HELD):
        o.location = mid + V(-0.1, 0, 0.02 + k * 0.075); o.rotation_euler = (0, 0, math.pi / 2 + 0.08 * math.sin(k * 3))
    t0 = L("06_shirts")
    printer_spit(t, t0)
    pile(t, t0, 4.0, 70)
    u = ease(clamp((t - t0) / 3.5))
    cam(KP + V(lerp(-4.5, -6.5, u), -3.2, lerp(1.6, 2.6, u)), KP + V(0.3, 0.2, 1.1), 26)


def s07_course(t):
    reset(t)
    stand(KICK, KP, -90, "sad", armL=(10, 10), armR=(10, 10), head=4)
    cry(KICK, t)
    t0 = L("06_shirts")
    printer_spit(t, t0)
    pile(t, t0, 5.0, 110)
    hd = head_of(KICK)
    a = t - L("07_course")
    cam(hd + V(lerp(-4.2, -3.0, ease(clamp(a / 2.0))), -0.8, 0.6), hd + V(0, 0, -0.45), 28)


SHOTS_ = [("s00_hook", None, s00_hook), ("s01_falcons", "01_falcons", s01_falcons), ("s02_tds", "02_tds", s02_tds), ("s03_ot", "03_ot", s03_ot),
          ("s04_except", "04_except", s04_except), ("s05_you", "05_you", s05_you), ("s06_shirts", "06_shirts", s06_shirts), ("s07_course", "07_course", s07_course)]
_st = [0.0 if l is None else L(l) - 0.12 for n, l, f in SHOTS_]
SHOTS = [(n, _st[i], _st[i + 1] if i + 1 < len(_st) else DUR, f, False) for i, (n, l, f) in enumerate(SHOTS_)]
json.dump([[n, a, b] for n, a, b, f, s in SHOTS], open(os.path.join(HERE, "shots.json"), "w"))
if __name__ == "__main__":
    run(SHOTS, DUR)
