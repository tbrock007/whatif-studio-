"""Ep81: What if an NFL GM traded his franchise QB for a Costco membership? Mocap-driven low-poly cast (kit/mocap_ual.py).
Made-up teams, generic warehouse store, no logos.   python3 scene.py chunk|multi|times|plan|audit ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="field")
from goof import *
from field import *
import street as STR
import world as WD
from mathutils import Matrix, Euler, Vector, Quaternion
from blocky import blockify
import mocap_ual as MC
import random
TAU = 2 * math.pi

TM = json.load(open(os.path.join(HERE, "timing.json"))) if os.path.exists(os.path.join(HERE, "timing.json")) else [dict(end=60.0)]
DUR = TM[-1]["end"] + 0.8
WD.CAM.data.clip_end = 4000
WD.ball.hide_render = True
for _c in WD.ball.children_recursive:
    _c.hide_render = True
WD.ball.location = (0, -3000, -500)
WHT_, BLK = (0.97, 0.97, 0.97), (0.07, 0.07, 0.08)
BURG, GOLD = (0.42, 0.04, 0.09), (0.95, 0.72, 0.15)
DBLK, DSIL = (0.08, 0.08, 0.09), (0.72, 0.74, 0.78)
_before = set(bpy.data.objects)
build_field(endzone=BURG, crowd_cols=[BURG, GOLD, DBLK, DSIL, WHT_, (0.3, 0.3, 0.32)])


def merge_static(objs, name):
    objs = [o for o in objs if o.name in bpy.data.objects and o.parent is None and o.type in ("MESH", "FONT") and not o.hide_render]
    if len(objs) < 2:
        return
    for o in bpy.data.objects:
        o.select_set(False)
    with bpy.context.temp_override(selected_objects=objs, selected_editable_objects=objs, active_object=objs[0], object=objs[0]):
        bpy.ops.object.join()
    objs[0].name = name


def field_crowd(rows=8, density=0.5):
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
    return merge_instances("crowd", items)


random.seed(81)
CROWD = field_crowd(); CROWD.visible_shadow = False
_tmpl = set(getattr(WD, "_fan_body", [])) | set(getattr(WD, "_fan_head", []))
merge_static([o for o in bpy.data.objects if o not in _before and o not in _tmpl and o is not CROWD], "field_static")
SC = bpy.context.scene
wn = SC.world.node_tree.nodes["Background"]
wn.inputs[0].default_value = (0.36, 0.5, 0.85, 1); wn.inputs[1].default_value = 0.6
for o in bpy.data.objects:
    if o.type == "LIGHT" and o.data.type == "AREA":
        o.hide_render = True; o.data.energy = 0.0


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


def face_to(a, b):
    return math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))


# ================================================================ timing
WJ = json.load(open(os.path.join(HERE, "words.json"))) if os.path.exists(os.path.join(HERE, "words.json")) else {}
LS = {ln["id"]: ln["start"] for ln in TM if "id" in ln}


def W(lid, word, nth=0):
    hits = [s for s, e, w in WJ.get(lid, []) if w.lower().strip(".,!?'\"") == word.lower()]
    return LS[lid] + hits[min(nth, len(hits) - 1)] if hits else LS.get(lid, 0.0)


def L(lid):
    return LS.get(lid, 0.0)


# ================================================================ materials
INK = M("ink", (0.02, 0.02, 0.025)); WHT = M("white", (0.97, 0.97, 0.97))
WOOD = M("wood", (0.42, 0.26, 0.14)); WOODD = M("woodd", (0.3, 0.18, 0.1))
CARPET = M("carpet", (0.22, 0.24, 0.3)); WALLP = M("wallp", (0.82, 0.8, 0.76))
BURGM = M("burg", BURG); GOLDM = M("gold", GOLD)
STEEL = M("steel", (0.55, 0.57, 0.6), gloss=True); CHAIRM = M("chairm", (0.25, 0.26, 0.28))
CONC = M("conc", (0.62, 0.62, 0.6)); RACKO = M("racko", (0.92, 0.45, 0.08)); RACKB = M("rackb", (0.1, 0.25, 0.55))
CARD = M("card", (0.75, 0.6, 0.4)); CLOTH = M("cloth", (0.8, 0.08, 0.1)); CUP = M("cup", (0.97, 0.97, 0.95))
SKINC = M("chick", (0.72, 0.42, 0.14)); SKINCD = M("chickd", (0.55, 0.3, 0.1))
FLASH = STR.glow("flash", (1.0, 1.0, 0.95), 6.0, alpha=0.9)
DOME = STR.glow("dome", (0.85, 0.93, 1.0), 0.8, alpha=0.35)
LIGHTM = STR.glow("lightm", (1.0, 0.98, 0.9), 2.0)

# ================================================================ press room (x = 200)
PX = 200.0
P = STR.Batch("pressroom")
P.box((14, 14, 0.04), (PX, 0, -0.02), CARPET)
P.box((14, 0.2, 4), (PX, 3.2, 2), WALLP)
for i in range(-4, 5):                    # step-and-repeat backdrop: plain team-colour tiles, no logos
    for j in range(0, 4):
        P.box((0.98, 0.04, 0.68), (PX + i * 1.0, 3.08, 0.4 + j * 0.7), BURGM if (i + j) % 2 else GOLDM)
P.box((0.9, 0.55, 0.95), (PX, 1.9, 0.475), WOOD)                 # podium
P.box((1.0, 0.6, 0.06), (PX, 1.9, 0.98), WOODD)
P.box((0.55, 0.02, 0.35), (PX, 1.6, 0.62), GOLDM)
P.cyl(0.012, 0.3, (PX + 0.32, 1.75, 1.13), INK, seg=6, rot=(0.6, 0, 0.4))
P.ico(0.03, (PX + 0.27, 1.64, 1.25), INK)
P.box((0.2, 14, 4.2), (PX - 6.5, -3.5, 2.1), WALLP); P.box((0.2, 14, 4.2), (PX + 6.5, -3.5, 2.1), WALLP)
P.box((14, 0.2, 4.2), (PX, -9.5, 2.1), WALLP); P.box((14, 14, 0.1), (PX, -3.5, 4.2), M("ceil", (0.9, 0.9, 0.88)))
for x in (-3, 0, 3):
    for y in (-6, -3, 0):
        P.box((1.2, 0.6, 0.04), (PX + x, y, 4.14), LIGHTM)
for x in (-5, -2.5, 2.5, 5):
    P.box((0.5, 0.06, 0.3), (PX + x, 3.05, 3.5), LIGHTM)
PRESS = P.done()
PODIUM_BOX = (V(PX, 1.9, 0.5), V(0.5, 0.3, 0.52))

# ================================================================ warehouse store (x = -200)
CX = -200.0
C = STR.Batch("store")
C.box((24, 24, 0.04), (CX, 0, -0.02), CONC)
rr_ = random.Random(5)
for sx in (-1, 1):
    for k in range(5):
        y = -8 + k * 4.0; x = CX + sx * 4.2
        for px_ in (-0.9, 0.9):
            for py_ in (-1.8, 1.8):
                C.box((0.1, 0.1, 6), (x + px_, y + py_, 3), RACKB)
        for z in (0.1, 2.1, 4.1):
            C.box((2.0, 3.8, 0.1), (x, y, z), RACKO)
            for b in range(4):
                h = rr_.uniform(0.6, 1.4)
                C.box((1.6, 0.8, h), (x, y - 1.4 + b * 0.95, z + 0.05 + h / 2), CARD)
C.box((24, 0.2, 7), (CX, 9.5, 3.5), WALLP)
for k in range(-3, 4):
    C.box((0.3, 2.4, 0.06), (CX + k * 2.5, 0, 6.8), LIGHTM)
C.box((2.0, 0.8, 0.06), (CX, 1.2, 0.9), CLOTH)                    # sample table
C.box((2.0, 0.02, 0.85), (CX, 0.81, 0.45), CLOTH)
for k in range(9):
    C.cyl(0.035, 0.05, (CX - 0.8 + k * 0.2, 1.0, 0.955), CUP, seg=8)
STORE = C.done()
SAMP = text3d("FREE SAMPLES", 0.22, GOLDM, None, (CX, 1.62, 1.35), (math.pi / 2, 0, math.pi)); SAMP.rotation_euler = (math.pi / 2, 0, 0)
SIGN = STR.Batch("sampsign"); SIGN.box((2.2, 0.04, 0.4), (CX, 2.6, 2.35), INK); SIGN.box((0.04, 0.04, 2.2), (CX - 1.0, 2.6, 1.1), STEEL); SIGN.box((0.04, 0.04, 2.2), (CX + 1.0, 2.6, 1.1), STEEL)
SIGN = SIGN.done()
SAMP.location = (CX, 2.57, 2.3)
TABLE_BOX = (V(CX, 1.2, 0.45), V(1.0, 0.4, 0.47))


# ================================================================ props
def chicken(name, dome=False):
    b = STR.Batch(name)
    b.ico(0.16, (0, 0, 0.13), SKINC)
    for sx in (-1, 1):
        b.cyl(0.035, 0.16, (sx * 0.09, 0.12, 0.12), SKINCD, seg=6, rot=(math.radians(-60), sx * 0.3, 0))
        b.ico(0.045, (sx * 0.11, 0.2, 0.18), SKINCD)
        b.cyl(0.03, 0.12, (sx * 0.15, -0.02, 0.16), SKINCD, seg=6, rot=(0, sx * 1.2, 0))
    o = b.done()
    o.scale = (1.0, 1.25, 0.85)
    if dome:
        d = STR.Batch(name + "dome"); d.cyl(0.26, 0.03, (0, 0, 0.015), M("domeb", (0.1, 0.1, 0.1)), seg=14)
        d.ico(0.25, (0, 0, 0.05), DOME); dd = d.done(); dd.scale = (1.0, 1.2, 0.85)
        dd.parent = o; dd.matrix_parent_inverse.identity(); dd.scale = (1.0, 1.0, 1.0)
    return o


QBCHK = chicken("qbchick")
BACKUP = chicken("backup", dome=True)
GMCHK = chicken("gmchick")
CH = STR.Batch("chair")
CH.box((0.42, 0.42, 0.03), (0, 0, 0.45), CHAIRM); CH.box((0.42, 0.03, 0.4), (0, 0.2, 0.68), CHAIRM)
for sx in (-1, 1):
    for sy in (-1, 1):
        CH.box((0.025, 0.025, 0.47), (sx * 0.19, sy * 0.19, 0.23), STEEL)
CHAIR = CH.done()
FLASHES = [ico(f"fl{k}", 0.09, (0, -3000, -500), FLASH, None, 1) for k in range(6)]
POWM = STR.glow("pow", (1.0, 0.95, 0.4), 5.0, alpha=0.9)
POW = ico("powburst", 0.3, (0, -3000, -500), POWM, None, 1); POW.visible_shadow = False
TOOTH = STR.Batch("tray"); TOOTH.cyl(0.14, 0.015, (0, 0, 0), WHT, seg=12)
for k in range(5):
    TOOTH.cyl(0.02, 0.03, (0.07 * math.cos(k * 1.25), 0.07 * math.sin(k * 1.25), 0.02), SKINC, seg=6)
TRAY = TOOTH.done()
PROPS = [QBCHK, BACKUP, GMCHK, CHAIR, *FLASHES, POW, TRAY]
BASESC = {o.name: tuple(o.scale) for o in PROPS}

# ================================================================ cast
FACES = ("neutral", "determined", "shocked", "hyped", "smug", "sad", "scared", "stern", "flop", "bored", "stare")
SK = [(0.36, 0.23, 0.15), (0.93, 0.77, 0.64), (0.6, 0.42, 0.3), (0.45, 0.3, 0.2), (0.9, 0.73, 0.6), (0.75, 0.55, 0.4)]


def BG(name, h, kit, look):
    g = Goof(name, h, kit, look, faces=FACES)
    blockify(g, kit, look)
    return g


def suit(col, pants=(0.2, 0.2, 0.24)):
    return dict(jersey=col, trim=WHT_, sleeves=True, pants=pants, shoes=BLK)


def team(n, j, t, s):
    return dict(jersey=j, trim=t, shorts=s, socks=j, shoes=WHT_, sleeves=True, number=n)


GM = BG("gm", 1.82, suit((0.1, 0.12, 0.2)), dict(skin=SK[4], hair=(0.75, 0.72, 0.68), hair_style="short", build=1.35, glasses=True))
R1 = BG("rep1", 1.78, suit((0.55, 0.15, 0.12), (0.3, 0.3, 0.32)), dict(skin=SK[0], hair=(0.08, 0.06, 0.05), hair_style="buzz", build=1.0, beard=(0.08, 0.06, 0.05)))
R2 = BG("rep2", 1.84, suit((0.2, 0.35, 0.25)), dict(skin=SK[1], hair=(0.5, 0.32, 0.15), hair_style="short", build=1.15))
R3 = BG("rep3", 1.7, suit((0.35, 0.3, 0.45)), dict(skin=SK[2], hair=(0.15, 0.1, 0.06), hair_style="bun", female=True, build=1.0))
QB = BG("qb", 1.88, team(12, BURG, GOLD, GOLD), dict(skin=SK[1], hair=(0.55, 0.38, 0.18), hair_style="short", build=1.0))
OL = [BG(f"ol{k}", 1.95, team((63, 70, 75)[k], BURG, GOLD, GOLD), dict(skin=SK[(3, 0, 5)[k]], build=1.7, hair=(0.08, 0.06, 0.05), hair_style="buzz")) for k in range(3)]
DF = [BG(f"df{k}", 1.9, team((90, 97, 55)[k], DBLK, DSIL, DSIL), dict(skin=SK[(0, 2, 4)[k]], build=1.45 + 0.1 * k, hair=(0.08, 0.06, 0.05), hair_style=("afro", "buzz", "short")[k])) for k in range(3)]
LB = BG("lb", 1.98, team(54, DBLK, DSIL, DSIL), dict(skin=SK[3], build=1.75, hair=(0.08, 0.06, 0.05), hair_style="buzz", beard=(0.08, 0.06, 0.05)))
SHOP = [BG(f"shop{k}", 1.72 + 0.08 * k, suit(((0.85, 0.6, 0.2), (0.3, 0.5, 0.7))[k], ((0.25, 0.3, 0.5), (0.4, 0.35, 0.3))[k]),
           dict(skin=SK[(5, 2)[k]], hair=(0.3, 0.2, 0.1), hair_style=("short", "bun")[k], female=bool(k), build=1.1)) for k in range(2)]
PEOPLE = [GM, R1, R2, R3, QB, *OL, *DF, LB, *SHOP]
WD.settle()
AP = STR.Batch("apron"); AP.box((0.4 * QB.s, 0.04, 0.55 * QB.s), (0, 0.17 * QB.s, 0.02 * QB.s), M("apronm", (0.8, 0.08, 0.1)))
APRON = AP.done(); APRON.parent = QB.torso; APRON.matrix_parent_inverse.identity()
HAND_PROPS = [QBCHK, GMCHK, CHAIR, TRAY]


def attach(o, g, side="R", off=(0, 0, 0), rot=(0, 0, 0)):
    h = g.limbs[side]["hand"]
    o.parent = h; o.matrix_parent_inverse.identity(); o.location = off; o.rotation_euler = rot


def detach(o):
    o.parent = None; o.matrix_parent_inverse.identity()


def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    for o in HAND_PROPS:
        detach(o)
    park(*PROPS)
    for o in PROPS:
        o.scale = BASESC[o.name]; o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0)
    APRON.hide_render = True


def impact(t, t_hit, p, size=1.0, dur=0.25):
    a = t - t_hit
    if not (0 <= a < dur) or p is None:
        return
    k = a / dur
    POW.location = p; sc = (0.5 + 1.2 * k) * size; POW.scale = (sc * (1 - k * 0.5),) * 3


def flashes(t, n=6, rate=2.5):
    for k, o in enumerate(FLASHES[:n]):
        ph = (t * rate + k * 0.37) % 1
        if ph < 0.12:
            o.location = V(PX - 2.5 + k * 1.0, -1.6 - (k % 2) * 0.6, 1.5 + (k % 3) * 0.2)
            o.scale = (1 + 4 * ph,) * 3


# ---------------------------------------------------------------- press room staging
GMP = V(PX, 2.5); R1P = V(PX - 0.6, -0.4); R2P = V(PX + 0.9, -0.7); R3P = V(PX - 1.7, -1.0)
MIC_HOLD = ((0.0, 0.75, -0.65), (0.0, 0.55, 0.85))      # upper arm forward-down, forearm up: a held mic


def press(t, gm=("TALK", "smug"), r1=("TALK", "stern"), r2=("TALK", "neutral"), r3=("TALK", "neutral"), gm_hold=None, r1_amp=1.0):
    def clip(c):
        return getattr(MC, c) if hasattr(MC, c) else c
    GM.set_face(gm[1]); MC.act(GM, clip(gm[0]), t, GMP.x, GMP.y, 180, amp=0.7, hold=gm_hold)
    R1.set_face(r1[1]); MC.act(R1, clip(r1[0]), t + 0.3, R1P.x, R1P.y, face_to(R1P, GMP), hold={"L": MIC_HOLD}, amp=r1_amp)
    R2.set_face(r2[1]); MC.act(R2, clip(r2[0]), t + 0.9, R2P.x, R2P.y, face_to(R2P, GMP), amp=0.8)
    R3.set_face(r3[1]); MC.act(R3, clip(r3[0]), t + 1.7, R3P.x, R3P.y, face_to(R3P, GMP), amp=0.8)
    CHAIR.location = V(R2P.x + 0.55, R2P.y - 0.2, 0); CHAIR.rotation_euler = (0, 0, 0.3)


# ================================================================ shots
def s00_hook(t):
    reset(t)
    a = t - L("00_hook")
    press(t, gm=("TALK", "smug"), r1=("IDLE", "neutral"), r2=("IDLE", "neutral"), r3=("IDLE", "neutral"))
    flashes(t)
    u = clamp(a / 4.0)
    cam(V(PX - lerp(1.6, 0.9, u), -2.3, 1.75), V(PX, 2.2, 1.45), lerp(26, 32, u))


def s01_presser(t):
    reset(t)
    press(t, gm=("TALK", "smug"), r1=("YES", "shocked"), r2=("NO", "stern"), r3=("TALK", "shocked"))
    flashes(t, rate=5)
    cam(V(PX - 3.2, -3.0, 2.0), V(PX + 0.2, 1.0, 1.3), 22, amp=0.015, t=t)


def s01_rep(t):
    reset(t)
    press(t, gm=("TALK", "smug"), r1=("NO", "shocked"), r2=("IDLE", "neutral"), r3=("IDLE", "neutral"))
    cam(V(PX - 0.3, 1.0, 1.65), V(R1P.x, R1P.y, 1.55), 34, amp=0.012, t=t)       # from the podium onto the yeller


def s01_gm(t):
    reset(t)
    tf = W("01_gm", "four")
    hold = {"R": ((0.25, 0.85, 0.45), (0.1, 0.4, 0.9))} if t >= tf - 0.3 else None
    press(t, gm=("TALK" if t < tf else "IDLE", "smug"), r1=("IDLE", "stare"), gm_hold=hold)
    if hold:
        attach(GMCHK, GM, "R", (0, 0, 0.05), rot=(math.pi / 2, 0, 0))
    u = clamp((t - L("01_gm")) / 3.0)
    cam(V(PX - 0.7, lerp(-0.2, 0.2, u), 1.75), V(PX, GMP.y, 1.62), 32 + 6 * u)


def s02_rep(t):
    reset(t)
    press(t, gm=("ARMS", "smug"), r1=("NO", "shocked"))
    cam(V(PX - 0.1, 1.0, 1.6), V(R1P.x, R1P.y, 1.55), 30, amp=0.012, t=t)


def s02_gm(t):
    reset(t)
    press(t, gm=("TALK", "smug"), r1=("IDLE", "stare"))
    cam(V(PX - 0.8, 0.3, 1.75), V(PX, GMP.y, 1.62), 34)


def s02_rep2(t):
    reset(t)
    press(t, gm=("ARMS", "smug"), r1=("NO", "shocked"), r2=("NO", "shocked"))
    a = t - L("02_rep2")
    cam(V(PX + 0.2, 0.9, 1.6), V(R1P.x, R1P.y, 1.6), lerp(30, 42, clamp(a / 0.8)), amp=0.025, t=t)


def s02_gm2(t):
    reset(t)
    press(t, gm=("ARMS", "bored"), r1=("IDLE", "stare"))
    u = clamp((t - L("02_gm2")) / 2.5)
    cam(V(PX - 0.5, 0.7 + 0.2 * u, 1.72), V(PX, GMP.y, 1.65), 40 + 6 * u)          # held, slow push: dead eyes


# ---------------------------------------------------------------- the field
LOS = own(30)


def lineup(t, ex="determined"):
    for k, g in enumerate(OL):
        g.set_face(ex); MC.act(g, MC.CROUCH, t + k * 0.4, (k - 1) * 1.05, LOS - 0.6, 0)


def s03_sunday(t):
    reset(t)
    a = t - L("03_sunday")
    tf = W("03_sunday", "first"); tsk = W("03_sunday", "sack"); ts = W("03_sunday", "second"); tp = W("03_sunday", "picks"); te = W("03_sunday", "eats")
    qb = V(0, LOS - 2.2)
    lineup(t if t < tf else t * 0.5)
    if t < ts:
        # three defenders: set, then sprint around the line and stop on contact around the chicken
        for k, g in enumerate(DF):
            start = V((k - 1) * 1.4 + (k - 1) * 0.6, LOS + 0.9)
            ang = math.radians(90 + (k - 1) * 85)
            end = qb + V(1.0 * math.cos(ang), 1.0 * math.sin(ang))
            if t < tf:
                g.set_face("stern"); MC.act(g, MC.CROUCH, t + k, start.x, start.y, 180)
            else:
                wide = V(math.copysign(3.4, start.x if abs(start.x) > 0.1 else 1.0) + start.x, LOS - 0.4)
                u = clamp((t - tf) / 0.9); p = start.lerp(wide, clamp(u * 2)) if u < 0.5 else wide.lerp(end, (u - 0.5) * 2)
                if u < 1:
                    g.set_face("hyped"); MC.act(g, MC.SPRINT, t, p.x, p.y, face_to(p, qb))
                else:
                    g.set_face("hyped"); MC.act(g, MC.CROUCH, t, end.x, end.y, face_to(end, qb))
        if t < tsk - 0.1:
            QBCHK.location = V(qb.x, qb.y, 0.05)
        else:
            k_ = clamp((t - tsk) / 0.5)
            QBCHK.location = V(qb.x + 0.3 * k_, qb.y - 0.2 * k_, 0.05 + 0.5 * math.sin(k_ * math.pi)); QBCHK.rotation_euler = (k_ * 6, k_ * 3, 0)
            impact(t, tsk, V(qb.x, qb.y, 0.4), 0.8)
        if t < tf:
            cam(V(-4.5, LOS - 6.5, 2.2), V(0, LOS - 0.5, 0.6), 26)
        else:
            cam(V(-3.0, LOS - 5.0, 1.8), V(qb.x, qb.y, 0.5), 30, amp=0.02 if abs(t - tsk) < 0.6 else 0.0, t=t)
    else:
        # second snap: the linebacker walks up, picks it up off the turf, eats it
        cp = V(0.3, LOS - 2.4)
        lbp = V(2.9, LOS - 0.6)
        if t < tp:
            u = clamp((t - ts) / max(0.4, tp - ts)); p = lbp.lerp(cp + V(0, 0.55), u)
            LB.set_face("stare"); MC.act(LB, MC.WALK, t, p.x, p.y, face_to(p, cp))
            QBCHK.location = V(cp.x, cp.y, 0.05)
        elif t < te:
            LB.set_face("smug"); MC.act(LB, MC.PICK, t - tp, cp.x, cp.y + 0.55, 180)
            lift = clamp((t - tp) / 0.6)
            if lift < 0.5:
                QBCHK.location = V(cp.x, cp.y, 0.05)
            else:
                attach(QBCHK, LB, "R", (0, 0, -0.05))
        else:
            LB.set_face("hyped"); MC.act(LB, MC.EAT, t - te, cp.x, cp.y + 0.55, 180)
            attach(QBCHK, LB, "R", (0, 0, -0.05))
            bite = clamp((t - te) / 1.6); QBCHK.scale = tuple(v * (1 - 0.6 * bite) for v in BASESC[QBCHK.name])
        cam(V(cp.x - 1.6, cp.y - 2.6, 1.7), V(cp.x, cp.y + 0.55, 1.2), 32)


def s03_s(t):
    reset(t)
    cp = V(0.3, LOS - 2.4)
    LB.set_face("hyped"); MC.act(LB, MC.EAT, t - L("03_s") + 1.0, cp.x, cp.y + 0.55, 180)
    attach(QBCHK, LB, "R", (0, 0, -0.05)); QBCHK.scale = tuple(v * 0.35 for v in BASESC[QBCHK.name])
    for k, g in enumerate(OL):
        p = V(-1.4 + k * 1.2, LOS - 1.2 + (k % 2) * 0.3)
        g.set_face("shocked"); MC.act(g, MC.NO, t + k * 0.5, p.x, p.y, face_to(p, cp + V(0, 0.55)))
    a = t - L("03_s")
    cam(V(-0.6, LOS - 4.2, 1.6), V(-0.2, LOS - 1.4, 1.5), lerp(28, 38, clamp(a / 0.8)), amp=0.03, t=t)


def s04_backup(t):
    reset(t)
    a = t - L("04_backup")
    tp = W("04_backup", "plastic")
    lineup(t, "stare")
    BACKUP.location = V(0, LOS - 2.2, 0.03)
    if t < tp - 0.2:
        cam(V(2.5, LOS - 4.8, 1.5), V(0, LOS - 1.4, 0.7), 26)
    else:                                     # low and tight on the domed backup
        u = clamp((t - tp) / 2.0)
        cam(V(0.35, LOS - 3.2 + 0.2 * u, 0.45), V(0, LOS - 2.2, 0.25), 34 + 6 * u)


def s05_rep(t):
    reset(t)
    press(t, gm=("ARMS", "smug"), r1=("NO", "flop"), r2=("IDLE", "stern"), r3=("IDLE", "sad"), r1_amp=0.8)
    cam(V(PX - 0.2, 1.0, 1.6), V(R1P.x, R1P.y, 1.5), 30)


def s05_gm(t):
    reset(t)
    press(t, gm=("IDLE", "smug"), r1=("IDLE", "flop"))
    u = clamp((t - L("05_gm")) / 2.0)
    cam(V(PX - 0.5, 0.6, 1.72), V(PX, GMP.y, 1.65), 42 + 4 * u)


def s05_chair(t):
    reset(t)
    a = t - L("05_chair")
    tt = W("05_chair", "throws"); rel = tt + 0.55          # release ~ mid throw
    hit = rel + 0.45
    GM.set_face("smug" if t < hit else "scared")
    if t < hit:
        MC.act(GM, MC.IDLE, t, GMP.x, GMP.y, 180, amp=0.7)
    else:
        MC.act(GM, MC.HITH, t - hit, GMP.x, GMP.y, 180)
    R1.set_face("shocked"); MC.act(R1, MC.IDLE, t, R1P.x - 0.5, R1P.y - 0.3, face_to(R1P, R2P), hold={"L": MIC_HOLD})
    R3.set_face("shocked"); MC.act(R3, MC.IDLE, t, R3P.x, R3P.y, face_to(R3P, R2P))
    R2.set_face("stern")
    if t < tt:
        MC.act(R2, MC.IDLE, t, R2P.x, R2P.y, face_to(R2P, GMP), hold={"L": ((-0.2, 0.3, 0.9), (0, 0.2, 1)), "R": ((0.2, 0.3, 0.9), (0, 0.2, 1))})
        attach(CHAIR, R2, "R", (0, 0, 0.1), rot=(math.pi, 0, 0))
    else:
        MC.act(R2, MC.THROW, t - tt, R2P.x, R2P.y, face_to(R2P, GMP), amp=0.85)
        if t < rel:
            attach(CHAIR, R2, "R", (0, 0, 0.1), rot=(math.pi, 0, 0))
        else:
            k = clamp((t - rel) / (hit - rel))
            p0 = V(R2P.x, R2P.y + 0.3, 2.1); p1 = V(GMP.x, GMP.y - 0.2, 1.7)
            if t < hit:
                CHAIR.location = p0.lerp(p1, k) + V(0, 0, 0.6 * math.sin(k * math.pi)); CHAIR.rotation_euler = (k * 7, k * 3, 0)
            else:
                k2 = clamp((t - hit) / 0.6)
                CHAIR.location = p1 + V(0.3 * k2, 0.4 * k2, 0) - V(0, 0, (p1.z - 0.05) * k2 * k2); CHAIR.rotation_euler = (7 + k2 * 4, 3, 0)
            impact(t, hit, V(GMP.x, GMP.y - 0.1, 1.75), 0.9)
    flashes(t, rate=6) if t > hit else None
    if t < tt:
        cam(V(PX + 2.6, -2.4, 1.7), V(R2P.x, R2P.y, 1.6), 30)
    else:
        cam(V(PX + 3.0, -1.2, 1.9), V(PX + 0.4, 1.0, 1.5), 24, amp=0.03 if t > hit else 0.0, t=t)


def s06_end(t):
    reset(t)
    a = t - L("06_end")
    th = W("06_end", "happiest")
    APRON.hide_render = False
    QB.set_face("hyped")
    qp = V(CX, 1.85)
    if t < th:
        MC.act(QB, MC.INTERACT, (t - L("06_end")) % 1.6, qp.x, qp.y, 180, hold={"L": ((-0.1, 0.8, -0.55), (0, 0.9, 0.3))})
    else:
        MC.act(QB, MC.YES, t - th, qp.x, qp.y, 180, hold={"L": ((-0.1, 0.8, -0.55), (0, 0.9, 0.3))})
    attach(TRAY, QB, "L", (0, 0, -0.05), rot=(math.pi / 2, 0, 0))
    for k, g in enumerate(SHOP):
        p = V(CX - 1.5 + 3.0 * k, 0.35)
        g.set_face("hyped" if k == 0 else "smug"); MC.act(g, MC.TALK if k else MC.YES, t + k, p.x, p.y, face_to(p, qp), amp=0.8)
    u = clamp(a / 4.0)
    if t < th:
        cam(V(CX + 0.6, -1.9, 1.75), V(CX, 1.7, 1.35), 26 + 4 * u)
    else:
        u2 = clamp((t - th) / 2.0)
        cam(V(CX + 0.4, lerp(-0.2, 0.3, u2), 1.7), V(CX, qp.y, 1.65), 36 + 6 * u2)


SHOTS_ = [("s00_hook", None, s00_hook), ("s01_presser", "01_presser", s01_presser), ("s01_rep", "01_rep", s01_rep), ("s01_gm", "01_gm", s01_gm),
          ("s02_rep", "02_rep", s02_rep), ("s02_gm", "02_gm", s02_gm), ("s02_rep2", "02_rep2", s02_rep2), ("s02_gm2", "02_gm2", s02_gm2),
          ("s03_sunday", "03_sunday", s03_sunday), ("s03_s", "03_s", s03_s), ("s04_backup", "04_backup", s04_backup),
          ("s05_rep", "05_rep", s05_rep), ("s05_gm", "05_gm", s05_gm), ("s05_chair", "05_chair", s05_chair), ("s06_end", "06_end", s06_end)]
_st = [0.0 if l is None else L(l) - 0.12 for n, l, f in SHOTS_]
SHOTS = [(n, _st[i], _st[i + 1] if i + 1 < len(_st) else DUR, f, False) for i, (n, l, f) in enumerate(SHOTS_)]
json.dump([[n, a, b] for n, a, b, f, s in SHOTS], open(os.path.join(HERE, "shots.json"), "w"))


def audit(step=0.25):
    """collision check over the whole cut: limbs in bodies, in furniture or under the floor"""
    boxes = [PODIUM_BOX, TABLE_BOX]
    probs = {}
    t = 0.05
    while t < DUR:
        for n, a, b, f, s in SHOTS:
            if a <= t < b:
                f(t); WD.settle()
                live = [p for p in PEOPLE if p.root.location.z > -100]
                for pr in MC.check(live, boxes):
                    probs.setdefault(pr, []).append(round(t, 2))
        t += step
    for pr, ts in sorted(probs.items(), key=lambda x: -len(x[1])):
        print("CLIP", pr, "x", len(ts), ts[:6])
    print("audit done", len(probs), "problems")


if __name__ == "__main__":
    if "audit" in sys.argv:
        audit()
    else:
        run(SHOTS, DUR)
