"""Ep73: What if every time you jerked off, a ref threw a flag? (visuals PG: blanket + laptop)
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
random.seed(73)
SC = bpy.context.scene
wn = SC.world.node_tree.nodes["Background"]
SKY = (0.55, 0.6, 0.7)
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


def BG(name, h, kit, look, faces=FACES):
    g = Goof(name, h, kit, look, faces=faces)
    blockify(g, kit, look)
    return g


YOU = BG("you", 1.78, dict(jersey=(0.35, 0.45, 0.32), trim=(0.2, 0.25, 0.18), pants=(0.25, 0.27, 0.32), shoes=(0.85, 0.85, 0.85), sleeves=True),
         dict(skin=(0.9, 0.73, 0.6), build=1.1, hair=(0.35, 0.24, 0.13), hair_style="short", beard=(0.35, 0.24, 0.13), beard_style="stubble"))
REFK = dict(jersey=WHT_, trim=BLK, stripes=True, pants=BLK, shoes=BLK, sleeves=False)
REFS = [BG(f"ref{k}", 1.82, REFK, dict(skin=((0.93, 0.77, 0.64), (0.45, 0.3, 0.2), (0.75, 0.55, 0.4))[k], build=1.15 + 0.1 * k, hair_style="bald")) for k in range(3)]
MOM = BG("mom", 1.65, dict(jersey=(0.85, 0.55, 0.65), trim=WHT_, pants=(0.3, 0.32, 0.45), shoes=WHT_, sleeves=True),
         dict(skin=(0.93, 0.77, 0.64), build=1.15, hair=(0.55, 0.42, 0.3), hair_style="bun", female=True))
PEOPLE = [YOU, *REFS, MOM]
WD.settle()
CAPM = M("refcap", BLK)
for g in REFS:
    cube((0.46 * g.s, 0.44 * g.s, 0.1 * g.s), (0, 0, 0.45 * g.s), CAPM, g.neck)
    cube((0.3 * g.s, 0.2 * g.s, 0.03 * g.s), (0, 0.3 * g.s, 0.41 * g.s), CAPM, g.neck)
WD.settle()

# ================================================================ the bedroom
BR = V(500, 0)
RW_, RD_, RH_ = 7.0, 6.4, 3.0
WALLM, FLOORM = M("bwall", (0.62, 0.7, 0.8)), M("bfloor", (0.55, 0.4, 0.28))
cube((RW_ + 0.4, RD_ + 0.4, 0.2), (BR.x, BR.y, -0.1), FLOORM)
_CX0, _CX1 = BR.x - 2.2 - 0.75, BR.x - 2.2 + 0.75                                     # closet opening in the back wall
_L0, _R1 = BR.x - RW_ / 2 - 0.2, BR.x + RW_ / 2 + 0.2
cube((_CX0 - _L0, 0.2, RH_), ((_L0 + _CX0) / 2, BR.y + RD_ / 2, RH_ / 2), WALLM)
cube((_R1 - _CX1, 0.2, RH_), ((_CX1 + _R1) / 2, BR.y + RD_ / 2, RH_ / 2), WALLM)
cube((_CX1 - _CX0, 0.2, RH_ - 2.3), ((_CX0 + _CX1) / 2, BR.y + RD_ / 2, 2.3 + (RH_ - 2.3) / 2), WALLM)
cube((0.2, RD_, RH_), (BR.x - RW_ / 2, BR.y, RH_ / 2), WALLM)                          # left
# right wall with a doorway
DX = BR.x + RW_ / 2
cube((0.2, RD_ / 2 - 0.2, RH_), (DX, BR.y + RD_ / 4 + 0.6, RH_ / 2), WALLM)
cube((0.2, RD_ / 2 - 1.6, RH_), (DX, BR.y - RD_ / 4 - 0.1, RH_ / 2), WALLM)
cube((0.2, 1.2, 0.8), (DX, BR.y - 0.3, RH_ - 0.4), WALLM)
cube((6, 6, 0.2), (DX + 3, BR.y, -0.1), M("hall", (0.75, 0.7, 0.6)))
cube((0.2, 6, RH_), (DX + 2.6, BR.y, RH_ / 2), M("hallwall", (0.8, 0.78, 0.7)))
DOOR = empty("door", (DX, BR.y + 0.3, 0))                                              # hinge
cube((0.06, 1.15, 2.15), (0, -0.58, 1.08), M("doorm", (0.95, 0.95, 0.92)), DOOR)
sphere(0.05, (-0.06, -1.0, 1.0), M("knob", (0.85, 0.7, 0.2), True), DOOR, seg=8)
# closet on the back wall (left side): dark recess + a door that swings open
CX = BR.x - 2.2
_CIN = M("closetin", (0.35, 0.3, 0.28))
cube((1.7, 0.1, 2.3), (CX, BR.y + RD_ / 2 + 1.1, 1.15), _CIN)
cube((0.1, 1.0, 2.3), (CX - 0.8, BR.y + RD_ / 2 + 0.6, 1.15), _CIN); cube((0.1, 1.0, 2.3), (CX + 0.8, BR.y + RD_ / 2 + 0.6, 1.15), _CIN)
cube((1.7, 1.0, 0.1), (CX, BR.y + RD_ / 2 + 0.6, 2.35), _CIN)
cube((1.5, 0.04, 0.04), (CX, BR.y + RD_ / 2 + 0.85, 1.95), M("rod", (0.7, 0.7, 0.72), True))
for k in range(6):
    cube((0.05, 0.4, 0.9), (CX - 0.6 + k * 0.24, BR.y + RD_ / 2 + 0.88, 1.5), M(f"cloth{k%3}", ((0.6, 0.2, 0.2), (0.2, 0.3, 0.6), (0.85, 0.85, 0.8))[k % 3]))
CDOOR = empty("cdoor", (CX - 0.75, BR.y + RD_ / 2 - 0.08, 0))
cube((1.5, 0.06, 2.3), (0.75, 0, 1.15), M("cdoorm", (0.9, 0.88, 0.82)), CDOOR)
# window + poster
cube((1.4, 0.05, 1.1), (BR.x + 1.6, BR.y + RD_ / 2 - 0.1, 1.8), STR.glow("window", (0.55, 0.78, 1.0), 1.4))
cube((0.8, 0.04, 1.1), (BR.x - 3.45 + 0.02, BR.y + 0.5, 1.7), M("poster", (0.9, 0.2, 0.15))).rotation_euler = (0, 0, math.pi / 2)
# bed against the back wall
BX, BY = BR.x + 0.2, BR.y + 1.9
cube((2.3, 2.0, 0.35), (BX, BY, 0.2), M("bedframe", (0.45, 0.3, 0.2)))
cube((2.2, 1.9, 0.22), (BX, BY, 0.47), M("mattress", (0.95, 0.95, 0.95)))
cube((0.8, 0.45, 0.16), (BX, BY + 0.7, 0.66), M("pillow", (0.95, 0.95, 1.0)))
cube((2.3, 0.15, 1.0), (BX, BY + 1.0, 0.6), M("headboard", (0.45, 0.3, 0.2)))
BLANKET = cube((1.0, 0.75, 0.22), (0, -3000, -500), M("blanket", (0.25, 0.4, 0.7)))
# laptop
LAP = empty("laptop")
cube((0.42, 0.3, 0.025), (0, 0, 0), M("lapbase", (0.25, 0.25, 0.28)), LAP)
LSCR = empty("lapscr", (0, 0.15, 0), LAP)
cube((0.42, 0.02, 0.28), (0, 0, 0.14), M("lapback", (0.25, 0.25, 0.28)), LSCR)
cube((0.38, 0.005, 0.24), (0, -0.012, 0.14), STR.glow("lapglow", (0.6, 0.8, 1.0), 2.5), LSCR)
LAPLIGHT = cube((0.9, 0.02, 0.9), (0, -3000, -500), STR.glow("faceglow", (0.6, 0.8, 1.0), 0.6, alpha=0.25))
# desk
cube((1.2, 0.6, 0.06), (BR.x - 2.9, BR.y - 0.8, 0.75), M("desk", (0.5, 0.35, 0.22)))
cube((1.1, 0.5, 0.7), (BR.x - 2.9, BR.y - 0.8, 0.37), M("desk2", (0.45, 0.3, 0.2)))
# flags, phone, basket
FLAGM = M("flag", (1.0, 0.85, 0.05))
FLAGS = [cube((0.28, 0.28, 0.04), (0, -3000, -500), FLAGM) for k in range(9)]
PHONE = cube((0.08, 0.02, 0.15), (0, -3000, -500), STR.glow("phonescr", (0.9, 0.95, 1.0), 2.0))
REDDOT = ico("rec", 0.02, (0, -3000, -500), STR.glow("recdot", (1, 0.1, 0.1), 4.0), None, 1)
BASKET = empty("basket")
cube((0.55, 0.38, 0.32), (0, 0, 0), M("basketm", (0.9, 0.9, 0.9)), BASKET)
for k in range(3):
    cube((0.2, 0.15, 0.1), (-0.15 + k * 0.15, 0, 0.18), M(f"laund{k}", ((0.6, 0.2, 0.2), (0.2, 0.3, 0.6), (0.9, 0.9, 0.5))[k]), BASKET)
MIC = cube((0.04, 0.04, 0.12), (0, -3000, -500), M("mic", BLK))
POWM = STR.glow("pow", (1.0, 0.95, 0.4), 5.0, alpha=0.9)
POW = ico("powburst", 0.3, (0, -3000, -500), POWM, None, 1); POW.visible_shadow = False
PROPS = [POW, BLANKET, LAP, LAPLIGHT, *FLAGS, PHONE, REDDOT, BASKET, MIC]
BASESC = {o.name: tuple(o.scale) for o in PROPS}
WD.settle()


def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    park(*PROPS)
    for o in PROPS:
        o.scale = BASESC[o.name]; o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0)
    DOOR.rotation_euler = (0, 0, 0); CDOOR.rotation_euler = (0, 0, 0)
    LSCR.rotation_euler = (math.radians(-15), 0, 0)


def impact(t, t_hit, p, size=1.0, dur=0.25):
    a = t - t_hit
    if not (0 <= a < dur) or p is None:
        return
    k = a / dur
    POW.location = p; sc = (0.5 + 1.2 * k) * size; POW.scale = (sc * (1 - k * 0.5),) * 3


SEAT = V(BX, BY - 0.75, 0.62)


def you_on_bed(t, ex="smug", laptop=True, lean=0, head=0, open_=True):
    sit_at(YOU, SEAT, 180, ex, armL=(55, 12), armR=(55, -12), elL=55, elR=55, lean=lean, head=head)
    WD.settle()
    hips = YOU.hips.matrix_world.translation
    BLANKET.location = hips + V(0, -0.33, 0.12)
    if laptop:
        LAP.location = hips + V(0, -0.5, 0.26); LAP.rotation_euler = (0, 0, math.pi)
        LSCR.rotation_euler = (math.radians(-15 if open_ else -95), 0, 0)
        if open_:
            pass


def throw_flag(t, t0, frm, to, k=0, h=1.2, dur=0.45):
    a = (t - t0) / dur
    f = FLAGS[k]
    if a < 0:
        return False
    if a >= 1:
        f.location = to; f.rotation_euler = (0, 0, k * 0.7)
        return True
    f.location = WD.ball_arc(frm, to, a, h); f.rotation_euler = (a * 9, a * 5, k)
    return False


def ref_signal(g, kind, t=0.0):
    if kind == "hands":                                                 # grab the wrist
        return dict(armL=(70, 5), armR=(70, -5), elL=80, elR=80, twL=40, twR=-40)
    if kind == "unsport":                                               # arms straight out
        return dict(armL=(0, 90), armR=(0, 90))
    if kind == "delay":                                                 # folded arms, tapping
        w = 6 * math.sin(t * 12)
        return dict(armL=(75, -25), armR=(75 + w, 25), elL=115, elR=115)
    if kind == "personal":                                              # chop the wrist overhead
        w = 10 * math.sin(t * 10)
        return dict(armL=(0, 150), armR=(0, 140 + w), elL=40, elR=40)
    if kind == "mic":
        return dict(armR=(45, -10), elR=110, armL=(10, 10))
    if kind == "point":
        return dict(armR=(90, -5), elR=5, armL=(10, 10))
    return {}


IN_CLOSET = V(CX, BR.y + RD_ / 2 + 0.3)
FOOT_L, FOOT_R = V(BX - 1.2, BY - 2.1), V(BX + 1.0, BY - 2.3)


# ================================================================ shots
def s00_hook(t):
    reset(t)
    you_on_bed(t, "smug" if t < 2.0 else "shocked")
    hd = head_of(YOU)
    u = ease(clamp(t / 3.5))
    cam(hd + V(lerp(1.6, 0.5, u), -lerp(4.6, 2.4, u), lerp(0.4, 0.0, u)), hd + V(0, 0, -0.35), 28)


def s01_day1(t):
    reset(t)
    tlock, topen, tflag = W("01_day1", "lock"), W("01_day1", "open"), W("01_day1", "flag")
    if t < topen - 0.1:                                                 # locking the door
        stand(YOU, V(DX - 0.5, BR.y - 0.2), 90, "determined", armR=(80, -5), elR=10, armL=(10, 10))
        cam(V(DX - 2.8, BR.y - 1.8, 1.5), V(DX, BR.y - 0.1, 1.1), 26)
        return
    you_on_bed(t, "smug" if t < tflag - 0.05 else "shocked", open_=t >= topen - 0.05)
    hd = head_of(YOU)
    hit = throw_flag(t, tflag - 0.35, IN_CLOSET + V(0, -0.5, 1.6), hd + V(0, -0.22, 0.0), 0, 0.4, 0.35)
    if hit:
        FLAGS[0].rotation_euler = (math.pi / 2, 0, 0.2)
    impact(t, tflag, hd + V(0, -0.25, 0), 0.5, 0.2)
    cam(hd + V(0.9, -2.6, 0.1), hd + V(0, 0, -0.3), 28, amp=0.03 if t > tflag and t < tflag + 0.3 else 0.0, t=t)


def s02_closet(t):
    reset(t)
    thands = W("02_closet", "illegal")
    CDOOR.rotation_euler = (0, 0, math.radians(-100))
    you_on_bed(t, "scared", head=-10)
    FLAGS[0].location = head_of(YOU) + V(0, -0.22, 0); FLAGS[0].rotation_euler = (math.pi / 2, 0, 0.2)
    stand(REFS[0], IN_CLOSET, 180, "stern", **(ref_signal(REFS[0], "hands") if t >= thands - 0.1 else ref_signal(REFS[0], "point")))
    if t < thands - 0.1:
        cam(V(BR.x + 1.2, BR.y - 2.2, 1.7), V(CX + 0.9, BR.y + 2.6, 1.1), 22)
    else:
        hd = head_of(REFS[0])
        cam(hd + V(0.6, -2.6, -0.1), hd + V(0, 0, -0.4), 28)


def s03_day2(t):
    reset(t)
    tuns, tfilm = W("03_day2", "unsportsmanlike"), W("03_day2", "filming")
    you_on_bed(t, "scared")
    stand(REFS[0], FOOT_L, face_to(FOOT_L, SEAT), "stern", **(ref_signal(REFS[0], "unsport") if t >= tuns - 0.1 else {}))
    stand(REFS[1], FOOT_R, face_to(FOOT_R, SEAT), "smug", armR=(80, -10), elR=60, armL=(10, 10))
    if t >= tuns - 0.1:
        throw_flag(t, tuns - 0.2, palm(REFS[0], "R"), SEAT + V(0.4, -0.6, -0.05), 1, 0.8)
    if t >= tfilm - 0.4:
        PHONE.location = palm(REFS[1], "R") + V(0, 0.05, 0.12); PHONE.rotation_euler = (0, 0, math.radians(face_to(FOOT_R, SEAT)) * -1)
        REDDOT.location = PHONE.location + V(0, -0.02, 0.06)
        hd = head_of(REFS[1])
        cam(hd + V(1.4, -1.6, 0.0), PHONE.location, 28)
    else:
        cam(V(BX, BY - 4.6, 1.9), V(BX, BY - 1.2, 0.9), 24)


def s04_day3(t):
    reset(t)
    tdelay, tforty, tnoth = W("04_day3", "delay"), W("04_day3", "forty"), W("04_day3", "nothing's")
    you_on_bed(t, "flop" if t > tnoth - 0.1 else "determined", lean=8)
    for k, (g, p) in enumerate(((REFS[0], V(BX - 1.3, BY - 1.0)), (REFS[1], V(BX + 1.3, BY - 0.8)), (REFS[2], V(BX - 0.9, BY - 2.0)))):
        stand(g, p, face_to(p, SEAT), "bored", **ref_signal(g, "delay", t + k))
    for k in range(2):
        FLAGS[1 + k].location = SEAT + V(-0.6 + 1.0 * k, -0.9, -0.55); FLAGS[1 + k].rotation_euler = (0, 0, k)
    if t >= tdelay:
        throw_flag(t, tdelay, palm(REFS[2], "R"), SEAT + V(0.1, -0.5, -0.05), 3, 0.7)
    if t < tforty - 0.1:
        cam(V(BX, BY - 4.6, 1.8), V(BX, BY - 1.0, 1.0), 24)
    else:
        hd = head_of(YOU)
        cam(hd + V(0.4, -2.0, -0.1), hd + V(0, 0, -0.3), 28)


def s05_mom(t):
    reset(t)
    tw = W("05_mom", "walks")
    you_on_bed(t, "scared")
    for k, (g, p) in enumerate(((REFS[0], FOOT_L), (REFS[1], FOOT_R), (REFS[2], V(BX - 0.1, BY - 2.8)))):
        stand(g, p, 90, "shocked", armL=(10, 10), armR=(10, 10))
    u = ease(clamp((t - tw + 0.2) / 0.5))
    DOOR.rotation_euler = (0, 0, math.radians(95 * u))
    mp = V(DX - 0.45, BR.y - 0.3)
    stand(MOM, mp, 270, "shocked" if u > 0.6 else "bored", armL=(60, 10), armR=(60, -10), elL=40, elR=40)
    BASKET.location = (palm(MOM, "L") + palm(MOM, "R")) / 2 + V(-0.15, 0, 0.05); BASKET.rotation_euler = (0, 0, math.pi / 2)
    hd = head_of(MOM)
    cam(hd + V(-3.0, -1.2, 0.0), hd + V(0, 0, -0.4), 26)


def s06_mic(t):
    reset(t)
    tpers = W("06_mic", "personal")
    DOOR.rotation_euler = (0, 0, math.radians(95))
    you_on_bed(t, "flop", head=20)
    mp = V(DX - 0.45, BR.y - 0.3)
    stand(MOM, mp, 270, "shocked", armL=(60, 10), armR=(60, -10), elL=40, elR=40)
    BASKET.location = (palm(MOM, "L") + palm(MOM, "R")) / 2 + V(-0.15, 0, 0.05); BASKET.rotation_euler = (0, 0, math.pi / 2)
    rp = V(BR.x - 0.6, BR.y - 1.4)
    if t < tpers - 0.1:
        stand(REFS[0], rp, 180, "stern", **ref_signal(REFS[0], "mic"))
        MIC.location = palm(REFS[0], "R") + V(0, -0.03, 0.05)
        hd = head_of(REFS[0])
        cam(hd + V(0.3, -2.4, -0.2), hd + V(0, 0, -0.4), 26)
        return
    stand(REFS[0], rp, 180, "stern", **ref_signal(REFS[0], "personal", t))
    throw_flag(t, tpers, palm(REFS[0], "R"), V(BX + 0.6, BY - 1.3, 0.62), 4, 1.0)
    cam(V(BR.x - 0.3, BR.y - 4.6, 1.6), V(BR.x + 0.2, BR.y - 0.2, 1.2), 22)


def s07_yards(t):
    reset(t)
    DOOR.rotation_euler = (0, 0, math.radians(95))
    you_on_bed(t, "sad", laptop=False, lean=15, head=25)
    a = t - L("07_yards")
    u = clamp(a / 2.2)
    rp = V(lerp(BR.x - 0.8, DX + 1.4, u), lerp(BR.y - 1.2, BR.y - 0.3, u))
    sw = 25 * math.sin(a * 11)
    stand(REFS[0], rp, 90, "stern", legL=sw, legR=-sw, armL=(sw, 5), armR=(-sw, -5))
    for k in range(5):
        FLAGS[k].location = V(BX - 0.9 + 0.45 * k, BY - 1.5 - 0.2 * (k % 2), 0.03); FLAGS[k].rotation_euler = (0, 0, k)
    cam(V(BR.x - 2.6, BR.y - 3.4, 1.4), rp + V(0, 0, 1.0), 26)


def s08_up(t):
    reset(t)
    DOOR.rotation_euler = (0, 0, math.radians(95))
    you_on_bed(t, "sad", laptop=True, open_=False, lean=20, head=30)
    for k in range(5):
        FLAGS[k].location = V(BX - 0.9 + 0.45 * k, BY - 1.5 - 0.2 * (k % 2), 0.03); FLAGS[k].rotation_euler = (0, 0, k)
    a = t - L("08_up")
    hd = head_of(YOU)
    cam(hd + V(0.3, lerp(-3.6, -2.4, ease(clamp(a / 2.0))), 0.1), hd + V(0, 0, -0.4), 28)


SHOTS_ = [("s00_hook", None, s00_hook), ("s01_day1", "01_day1", s01_day1), ("s02_closet", "02_closet", s02_closet), ("s03_day2", "03_day2", s03_day2),
          ("s04_day3", "04_day3", s04_day3), ("s05_mom", "05_mom", s05_mom), ("s06_mic", "06_mic", s06_mic), ("s07_yards", "07_yards", s07_yards),
          ("s08_up", "08_up", s08_up)]
_st = [0.0 if l is None else L(l) - 0.12 for n, l, f in SHOTS_]
SHOTS = [(n, _st[i], _st[i + 1] if i + 1 < len(_st) else DUR, f, False) for i, (n, l, f) in enumerate(SHOTS_)]
json.dump([[n, a, b] for n, a, b, f, s in SHOTS], open(os.path.join(HERE, "shots.json"), "w"))
if __name__ == "__main__":
    run(SHOTS, DUR)
