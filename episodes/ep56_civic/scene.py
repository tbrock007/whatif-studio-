"""Ep56: Could the Raiders beat a parked 2003 Honda Civic?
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
_R = _rnd.Random(56)
JGR, JWH = (0.07, 0.3, 0.2), (0.97, 0.97, 0.97)                  # Jets green, white
OGR, OGD = (0.1, 0.27, 0.18), (1.0, 0.72, 0.1)                   # Green Bay-ish green, gold
OPP1, OPP2 = (0.15, 0.2, 0.3), (0.9, 0.9, 0.92)
GRN, GLD, WHT_, RED_ = (0.09, 0.3, 0.2), (0.98, 0.74, 0.12), (0.97, 0.97, 0.97), (0.78, 0.08, 0.1)
BLK = (0.07, 0.07, 0.08)
_before = set(bpy.data.objects)
RSIL, RBLK = (0.72, 0.74, 0.77), (0.06, 0.06, 0.07)
build_field(endzone=(0.3, 0.3, 0.33), crowd_cols=[RBLK, RSIL, WHT_, RBLK, (0.2, 0.2, 0.22), RSIL])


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


random.seed(56)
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


def RK(n):
    return dict(football=True, helmet=RSIL, helmet_stripe=RBLK, jersey=RBLK, trim=RSIL, shorts=RSIL, socks=RBLK, shoes=BLK, sleeves=True, number=n)


QB = BG("qb", 1.9, RK(4), dict(skin=SKINS[1], build=1.15), FACES)
RB = BG("rb", 1.8, RK(28), dict(skin=SKINS[0], build=1.3), FACES)
CTR = BG("center", 1.95, RK(61), dict(skin=SKINS[2], build=1.75), FACES)
OL = [BG(f"ol{k}", 1.95, RK(n), dict(skin=SKINS[(4, 3)[k]], build=1.7), FACES) for k, n in enumerate((72, 66))]
LB = BG("lb", 1.92, RK(55), dict(skin=SKINS[3], build=1.45), FACES)
COACH = BG("coach", 1.82, dict(jersey=RBLK, trim=RSIL, pants=(0.2, 0.2, 0.22), shoes=BLK, sleeves=False),
           dict(skin=SKINS[4], build=1.25, hair=(0.5, 0.45, 0.4), hair_style="short", visor=RBLK), FACES)
GM = BG("gm", 1.8, dict(jersey=(0.24, 0.24, 0.27), trim=(0.95, 0.95, 0.95), pants=(0.18, 0.18, 0.2), shoes=BLK, sleeves=True),
        dict(skin=SKINS[1], build=1.2, hair=(0.75, 0.75, 0.75), hair_style="short", shades=(0.05, 0.05, 0.06)), FACES)
PEOPLE = [QB, RB, CTR, *OL, LB, COACH, GM]
WD.settle()

# ---- the goose ref
TPL = goose_template(); REFT = goose_template("refgoose_tpl", ref=True)
GOOSE = hero_goose(REFT, "goose")
for _o in (TPL, REFT):
    _o.location = (0, -3000, -500)
GOOSE.location = (0, -3000, -500)

# ================================================================ the Civic
SCRIM = V(0, own(15))                                              # Raiders drive toward +y
CARY = SCRIM.y + 5.8
CIVIC = STR.Car("civic", "sedan", (0.42, 0.07, 0.09), tint=False)
CIVIC.drive(0, CARY, 180, dist=0.0)                                # nose points at the offense (-y)
CR = CIVIC.root
BEIGE = M("beigedoor", (0.84, 0.76, 0.58)); RUST = M("rust", (0.45, 0.25, 0.1)); SEATM = M("seatm", (0.16, 0.14, 0.13))
cube((0.04, 1.15, 0.52), (-0.965, 0.25, 0.6), BEIGE, CR)            # the mismatched driver door (local -x = world +x)
for _p in ((0.35, 1.7, 0.905), (-0.2, 2.0, 0.905), (0.6, -1.9, 0.905)):
    cube((0.28, 0.22, 0.01), _p, RUST, CR)
for _sx in (-1, 1):                                                # two empty seats so the cabin reads as a car
    cube((0.55, 0.5, 0.18), (_sx * 0.42, -0.2, 0.98), SEATM, CR)
    cube((0.55, 0.14, 0.62), (_sx * 0.42, -0.5, 1.25), SEATM, CR)
_wh = STR.wheel(CIVIC)
CEL = STR.glow("checkengine", (1.0, 0.6, 0.05), 4.0)
_ce = cube((0.26, 0.03, 0.14), (-0.42, 1.36, 0.98), CEL, CR); _ce.rotation_euler = (math.radians(28), 0, 0)
_pl = cube((0.62, 0.03, 0.3), (0, 2.33, 0.45), WHT, CR)            # front plate
_pt = sign_text("ELITE", 0.17, (0.05, 0.05, 0.4), (0, 0, 0)); _pt.parent = CR; _pt.matrix_parent_inverse = Matrix.Identity(4)
_pt.location = (0, 2.36, 0.41); _pt.rotation_euler = (math.pi / 2, 0, math.pi)
AIRBAG = sphere(1.0, (-1.0, 0.05, 1.15), M("airbagm", (0.97, 0.97, 0.95)), CR); AIRBAG.scale = (0, 0, 0)
TICKET = cube((0.34, 0.02, 0.2), (0.35, 1.38, 1.02), M("ticketm", (0.98, 0.98, 0.9)), CR); TICKET.rotation_euler = (math.radians(28), 0, 0)
TICKET_SC = tuple(TICKET.scale); TICKET.scale = (0, 0, 0)
POOPM = M("poop", (0.33, 0.22, 0.1))
POOP = [ico(f"poop{k}", 0.07, (0, -3000, -500), POOPM, None, 1) for k in range(5)]
RINGS = STR.honk_rings("civ")
WD.settle()


def cw(x, y, z):
    """car-local point to world"""
    WD.settle(); return CR.matrix_world @ Vector((x, y, z))


BUMPER_Y = CARY - 2.3
WINDSHIELD = cw(0, 1.25, 1.25)
DOOR = cw(-0.95, 0.25, 0.6)

# ================================================================ props
BALL = make_football(); BALL.location = (0, -3000, -500); BALL.scale = tuple(v * 1.6 for v in BALL.scale)
CARD = cube((0.22, 0.02, 0.14), (0, -3000, -500), M("cardm", (0.98, 0.98, 0.92)))       # ticket / contract in hand
SPOTM = STR.glow("spot", (1.0, 0.95, 0.75), 2.0, alpha=0.22)
SPOT = []
for _k in range(2):
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=1.6, radius2=0.2, depth=16, location=(0, -3000, -500))
    _c = bpy.context.object; _c.data.materials.append(SPOTM); _c.visible_shadow = False; SPOT.append(_c)
CONF = [cube((0.09, 0.09, 0.015), (0, -3000, -500), STR.glow(f"conf{k % 4}", ((1, 0.85, 0.2), (0.85, 0.87, 0.9), (1, 1, 1), (0.95, 0.3, 0.3))[k % 4], 1.5))
        for k in range(60)]
PROPS = [BALL, CARD, POW, *SMOKE, *STARS, *POOP, *SPOT, *CONF]
BASESC = {o.name: tuple(o.scale) for o in PROPS}


# ================================================================ helpers
def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    park(*PROPS, GOOSE)
    for o in PROPS:
        o.scale = BASESC[o.name]; o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0)
    GOOSE.rotation_mode = "XYZ"; GOOSE.rotation_euler = (0, 0, 0); GOOSE.scale = (1, 1, 1)
    AIRBAG.scale = (0, 0, 0); TICKET.scale = (0, 0, 0)
    for r in RINGS:
        r.scale = (0, 0, 0)
    alarm(t, False)
    STR.set_glow(CEL, 4.0 if (t * 2.2) % 1 < 0.6 else 0.6)        # check engine: always blinking


def alarm(t, on, hz=4.0):
    lit = on and (t * hz) % 1 < 0.5
    STR.set_glow(CIVIC.m_head, 7.0 if lit else 1.5)
    STR.set_glow(CIVIC.m_tail, 6.0 if lit else 1.2)
    STR.set_glow(CIVIC.m_blink, 8.0 if lit else 0.1)


def fwd(face):
    return V(math.sin(math.radians(face)), math.cos(math.radians(face)), 0)


def face_to(a, b):
    return math.degrees(math.atan2(b.x - a.x, b.y - a.y))


def palm(g, side="R"):
    WD.settle(); return g.limbs[side]["hand"].matrix_world.translation.copy()


def formation(t, qb=True, rb=True, ex="smug"):
    stand(CTR, SCRIM + V(0, 0.15), 0, "determined", crouch=0.35, lean=30, armL=(45, 5), armR=(45, -5), knL=40, knR=40)
    for k, g in enumerate(OL):
        stand(g, SCRIM + V((-1.3, 1.3)[k], -0.1), 0, "determined", crouch=0.35, lean=28, armL=(40, 10), armR=(40, 10), knL=40, knR=40)
    if qb:
        stand(QB, SCRIM + V(0, -0.95), 0, ex, crouch=0.15, armL=(50, 10), armR=(50, -10), elL=40, elR=40)
    if rb:
        stand(RB, SCRIM + V(0.65, -4.0), 0, ex, crouch=0.15, lean=10, armL=(20, 10), armR=(20, 10))


def ref(t, x, y, face, s=1.3, honk=False, speed=0.0, z=0.0):
    waddle(GOOSE, t, x, y, face, speed=speed, s=s, honk=honk, z=z)


def kneel(g, p, face, ex="sad", **kw):
    g.set_face(ex)
    g.pose(p.x, p.y, face, knL=90, knR=90, legL=10, legR=10, crouch=0.62, lean=10, **kw)


def launch(g, t, t0, a, b, face, dur=0.55, h=1.8, ex="shocked"):
    """thrown from a to b in an arc; afterwards flat on his back with stars"""
    u = (t - t0) / dur
    if u < 1:
        g.set_face(ex)
        p = a.lerp(b, u)
        g.pose(p.x, p.y, face, armL=(160, 40), armR=(160, -40), legL=30, legR=-20, lean=-30)
        WD.settle(); g.root.location.z += h * 4 * u * (1 - u)
        return False
    lie(g, b.x, b.y, face + 180, "flop", arms=(170, 40))
    ko_stars(t, head_of(g))
    return True


def put_card(g, face):
    """a paper (ticket / contract) in the right hand, held up flat toward the camera side"""
    CARD.location = palm(g, "R") + V(0, 0, 0.08); CARD.rotation_mode = "XYZ"; CARD.rotation_euler = (0, 0, -math.radians(face))
    CARD.scale = tuple(v * 1.5 for v in BASESC[CARD.name])


def honk_out(t, t0, origin, d):
    STR.honk(RINGS, t, t0, origin, d)


def wide_cam(t, k=0.0):
    cam(V(7.5 + k, SCRIM.y - 7.0, 4.2), V(0, CARY - 1.0, 1.0), 22)


# ================================================================ shots
def s00_hook(t):
    reset(t)
    formation(t)
    ref(t, 5.5, CARY - 3.5, -60)
    u = ease(clamp(t / 4.2))
    cam(V(lerp(13.0, 6.5, u), SCRIM.y - lerp(16.0, 7.5, u), lerp(10.0, 3.6, u)), V(0, lerp(SCRIM.y + 2, CARY - 0.5, u), 1.0), 22)


def s01_scout(t):
    reset(t)
    tnob, tcheck, tpaper = W("01_scout", "nobody's"), W("01_scout", "check"), W("01_scout", "on", 2)
    c = V(0, CARY, 0.8)
    if t < tnob - 0.1:                                             # slow orbit, beige door side
        a = math.radians(lerp(40, 75, clamp((t - L("01_scout")) / 1.8)))
        cam(c + V(6.2 * math.cos(a), -6.2 * math.sin(a), 1.6), c + V(0, 0, 0.1), 24)
    elif t < tcheck - 0.1:                                         # through the open side: nobody home
        cam(DOOR + V(3.0, -0.6, 0.75), DOOR + V(-1.0, 0.1, 0.45), 26)
    elif t < tpaper - 0.1:                                         # the check engine light
        ce = cw(-0.42, 1.36, 0.98)
        cam(ce + V(1.1, -1.7, 0.45), ce + V(-0.1, 0.2, -0.05), 30)
    else:                                                          # the Raiders, confident
        formation(t, ex="smug")
        ref(t, 5.5, CARY - 3.5, -60)
        u = ease(clamp((t - tpaper) / 2.0))
        cam(V(lerp(-6.0, -4.5, u), SCRIM.y - lerp(6.5, 5.0, u), 2.4), V(0, SCRIM.y + 2.2, 1.1), 22)


def s02_run(t):
    reset(t)
    telite, tsnap, thit, tfold = W("02_run", "elite"), W("02_run", "running"), W("02_run", "hits"), W("02_run", "folds")
    tball, ttd = W("02_run", "ball"), W("02_run", "touchdown")
    formation(t, rb=False)
    start = SCRIM + V(0.65, -4.0); stop = V(0.65, BUMPER_Y - 0.6)
    if t < tsnap - 0.35:
        stand(RB, start, 0, "smug", crouch=0.15, lean=10, armL=(20, 10), armR=(20, 10))
        BALL.location = SCRIM + V(0, 0.35, 0.2); BALL.rotation_euler = (math.pi / 2, 0, 0)
        ref(t, -3.6, BUMPER_Y - 1.0, 90)
        if t < W("02_run", "the", 1) - 0.1:
            cam(V(-4.0, SCRIM.y - 6.0, 2.6), V(0, SCRIM.y + 2.5, 1.0), 22)
        else:                                                      # the run defense: one bumper
            fb = cw(0, 2.3, 0.45)
            cam(fb + V(0.9, -2.6, 0.35), fb + V(0, 0, 0.1), 28)
        return
    if t < thit:
        u = clamp((t - tsnap + 0.35) / (thit - tsnap + 0.35))
        p = start.lerp(stop, u)
        walk(RB, p, 0, t, "hyped", run=True)
        hold(BALL, RB, "R", off=(0, 0.05, -0.05), rot=(math.pi / 2, 0, 0))
        ref(t, -3.6, BUMPER_Y - 1.0, 90)
        cam(V(7.5, BUMPER_Y - 3.8, 2.3), V(0.3, BUMPER_Y - 2.2, 0.9), 22)
        return
    a = t - thit
    impact(t, thit, V(0.65, BUMPER_Y - 0.2, 1.0), 1.3)
    back = V(stop.x, stop.y - 0.9)                                 # bounces off the bumper, away from the car
    if t < tfold:
        u = ease(clamp(a / 0.22))
        p = stop.lerp(back, u)
        RB.set_face("shocked")
        RB.pose(p.x, p.y, 0, lean=-22 * u, armL=(140, 35), armR=(140, -35), elL=20, elR=20, legL=-15 * u, legR=10 * u)
    else:                                                          # folds like a lawn chair: falls on his back, pikes shut
        u = ease(clamp((t - tfold) / 0.35))
        RB.set_face("flop" if u > 0.6 else "shocked")
        RB.pose(0, 0, 0, lean=0, armL=(90 * u + 140 * (1 - u), 10), armR=(90 * u + 140 * (1 - u), -10), elL=10, elR=10,
                legL=-95 * u, legR=-95 * u, knL=5, knR=5)
        r = RB.root; r.rotation_mode = "XYZ"; r.rotation_euler = (math.radians(50) * u, 0, 0)   # torso ends ~50 deg back: a V
        r.location = (back.x, back.y, 0)
        floor_snap(RB)
    if t < tball - 0.05:
        hold(BALL, RB, "R", off=(0, 0.05, -0.05), rot=(math.pi / 2, 0, 0))
    else:                                                          # rolls under the car
        u = clamp((t - tball + 0.05) / 0.9)
        BALL.location = V(0.6, BUMPER_Y - 0.3, 0.16).lerp(V(0.15, CARY - 0.4, 0.16), ease(u)); BALL.rotation_euler = (u * 14, 0, math.pi / 2)
    on = t > tball + 0.5
    alarm(t, on)
    honk_out(t, ttd - 0.1, cw(0, 2.4, 0.6), (0, -1, 0))
    ref(t, -3.6, BUMPER_Y - 1.0, 90 if t < ttd else 150, honk=t > ttd)
    if t < tball - 0.05:
        cam(V(6.0, BUMPER_Y - 3.6, 2.0), V(0.3, BUMPER_Y - 0.3, 0.8), 24, amp=0.05 if a < 0.4 else 0.0, t=t)
    elif t < ttd - 0.15:                                           # ground level: ball under the car
        cam(V(3.2, BUMPER_Y - 2.4, 0.35), V(0.2, CARY - 0.6, 0.25), 24)
    else:
        cam(V(7.0, BUMPER_Y - 2.4, 2.4), V(-0.8, BUMPER_Y - 0.7, 0.8), 22)


def s03_pass(t):
    reset(t)
    tqb, tfire, toff, tzone, tsafe = W("03_pass", "quarterback"), W("03_pass", "fires"), W("03_pass", "off"), W("03_pass", "zone"), W("03_pass", "safety")
    formation(t, qb=False, rb=False)
    qs, qd = SCRIM + V(0, -0.95), SCRIM + V(0, -3.0)
    ez = V(0.6, -GL - 2.5, 0.2)
    if t < tqb:
        stand(QB, qs, 0, "determined", crouch=0.15, armL=(50, 10), armR=(50, -10), elL=40, elR=40)
        BALL.location = SCRIM + V(0, 0.35, 0.2); BALL.rotation_euler = (math.pi / 2, 0, 0)
        ref(t, -3.6, BUMPER_Y - 1.0, 90)
        cam(V(-1.2, SCRIM.y - 6.0, 2.3), V(0, CARY, 1.2), 24)
        return
    if t < tfire:
        u = ease(clamp((t - tqb) / max(0.3, tfire - tqb)))
        p = qs.lerp(qd, u)
        stand(QB, p, 0, "determined", armR=(150, -10), elR=80, armL=(60, 20))
        hold(BALL, QB, "R", off=(0, 0.03, -0.05), rot=(math.pi / 2, 0, 0))
    elif t < tzone + 0.3:
        stand(QB, qd, 0 if t < toff + 0.25 else 180, "shocked" if t > toff else "hyped", armR=(100, 0), elR=10, head=-25 if t > toff + 0.4 else 0)
    else:
        QB.set_face("sad"); QB.pose(qd.x, qd.y, 180, armL=(150, 30), armR=(150, -30), elL=120, elR=120, head=10)
    hp = palm(QB, "R") if t < tfire else qd + V(0.3, 0, 2.0)
    if tfire <= t < toff:
        u = (t - tfire) / (toff - tfire)
        BALL.location = WD.ball_arc(hp, WINDSHIELD, u, 1.2); BALL.rotation_euler = (math.pi / 2, u * 8, 0)
    elif t >= toff:
        u = clamp((t - toff) / (tzone - toff))
        if u < 1:
            BALL.location = WD.ball_arc(WINDSHIELD, ez, u, 5.0); BALL.rotation_euler = (u * 20, 0, u * 6)
        else:
            BALL.location = ez; BALL.rotation_euler = (0, 0, math.pi / 2)
        impact(t, toff, WINDSHIELD, 0.9)
    if t < toff + 0.35:
        ref(t, -3.6, BUMPER_Y - 1.0, 90)
        cam(V(4.0, SCRIM.y - 8.5, 3.3), V(0, SCRIM.y + 1.0, 1.0), 22, amp=0.04 if 0 <= t - toff < 0.3 else 0.0, t=t)
    else:                                                          # reverse angle from the end zone: it's coming home
        ref(t, -0.9, -GL - 0.6, 20, honk=t > tsafe)
        cam(V(2.2, -GL - 7.0, 3.0), V(0, -GL + 6.0, 1.6), 24)


def s04_airbag(t):
    reset(t)
    tlb, tcar, tbag, tout, tsix = W("04_airbag", "linebacker"), W("04_airbag", "car"), W("04_airbag", "airbag"), W("04_airbag", "fuck"), W("04_airbag", "sixteen")
    lb0, lb1 = V(9.0, CARY + 0.2), V(1.7, CARY + 0.2)
    land = V(7.0, CARY + 0.4)
    ref(t, -3.6, CARY - 3.6, 60)
    if t < tbag:
        u = clamp((t - tlb) / max(0.5, tcar - tlb + 0.4))
        if u < 1:
            p = lb0.lerp(lb1, u)
            walk(LB, p, -90, t, "determined", run=True)
        else:                                                      # wraps up the car
            LB.set_face("determined")
            LB.pose(lb1.x, lb1.y, -90, lean=45, armL=(90, 25), armR=(90, -25), elL=50, elR=50, crouch=0.2)
        cam(V(8.5, CARY - 6.5, 2.4), V(2.4, CARY, 1.0), 22)
        return
    a = t - tbag
    k = clamp(a / 0.12)
    AIRBAG.scale = (0.75 * k, 0.95 * k, 0.65 * k)
    impact(t, tbag, cw(-1.3, 0.05, 1.15), 1.4)
    launch(LB, t, tbag + 0.05, lb1, land, -90)
    if t < tout - 0.25:
        cam(V(8.5, CARY - 6.5, 2.6), V(3.5, CARY, 1.2), 22, amp=0.06 if a < 0.4 else 0.0, t=t)
    elif t < tsix - 0.1:                                           # out cold
        hd = head_of(LB)
        cam(hd + V(1.6, -1.6, 1.3), hd + V(0, 0, 0.0), 26)
    else:
        cam(V(9.0, CARY - 7.5, 3.2), V(3.0, CARY, 0.8), 22)


def s05_half(t):
    reset(t)
    tlock, tcoach, tgoose, tscore = W("05_half", "one"), W("05_half", "the", 0), W("05_half", "and"), W("05_half", "thirty")
    lockp = V(DOOR.x + 0.45, DOOR.y)
    ph = math.sin(t * 9)
    OL[0].set_face("sad")                                          # locked out: yanking the handle
    OL[0].pose(lockp.x + 0.06 * ph, lockp.y, -90, armR=(80, -5), elR=10, armL=(30, 20), lean=-8 + 6 * ph)
    show_ticket = t > tcoach + 0.4
    TICKET.scale = TICKET_SC if show_ticket else (0, 0, 0)
    cp = V(1.5, BUMPER_Y - 1.4)
    COACH.set_face("shocked" if show_ticket else "stern")
    COACH.pose(cp.x, cp.y, 195, armR=(70, -10), elR=60, armL=(20, 10))
    if show_ticket:
        put_card(COACH, 195)
    gp = cw(0, 1.8, 0.905)
    squat = t > tgoose + 0.6
    ref(t, gp.x, gp.y, 90, s=1.0, z=gp.z - 0.05 * squat, honk=False)
    if squat:
        GOOSE.scale = (1.0, 1.0, 0.85)
    tail = cw(0.45, 1.8, 0.92)                                     # goose faces +x: tail toward -x
    for k, o in enumerate(POOP):
        if t > tgoose + 0.8 + k * 0.28:
            o.location = V(-0.45 - 0.05 * k, gp.y + 0.06 * math.sin(k * 2.1), 0.94 + 0.05 * (k % 2)); o.scale = (1.0, 1.0, 0.7)
    if t < tcoach - 0.1:
        cam(V(lockp.x + 1.2, lockp.y - 3.4, 1.6), V(lockp.x - 0.4, lockp.y, 1.0), 26)
    elif t < tgoose - 0.1:
        cam(cp + V(0.9, -3.2, 0.8), cp + V(-0.6, 1.4, 1.1), 24)
    elif t < tscore - 0.1:
        cam(gp + V(-2.4, -2.4, 0.9), gp + V(-0.2, 0, 0.35), 26)
    else:
        cam(V(5.5, BUMPER_Y - 5.0, 3.0), V(0.3, CARY - 1.0, 0.9), 22)


def s06_pro(t):
    reset(t)
    tzero, tvote = W("06_pro", "zero"), W("06_pro", "voted")
    c = V(0, CARY, 0.8)
    if t < tvote - 0.1:                                            # the whole game happened around it: nothing moved
        for k, g in enumerate((RB, QB, LB)):
            y = CARY + ((t * 6 + k * 3.3) % 14 - 7)
            walk(g, V((-2.4, 2.6, 3.6)[k], y), 0, t + k, "hyped", run=True)
        a = math.radians(30 + 8 * (t - L("06_pro")))
        cam(c + V(7.0 * math.cos(a), -7.0 * math.sin(a), 2.2), c + V(0, 0, 0.2), 24)
        return
    u = clamp((t - tvote) / 0.3)
    for k, sp in enumerate(SPOT):
        x = (-3.0, 3.0)[k]
        sp.location = (0, -3000, -500)
    for k, o in enumerate(CONF):
        r = _R if False else None
        fx = math.sin(k * 12.9898) * 3.5; fy = math.sin(k * 78.233) * 3.0
        z = 7.0 - ((t - tvote) * 2.2 + (k * 0.37) % 7.0) % 7.0
        o.location = V(fx, CARY + fy, z); o.rotation_euler = (t * 3 + k, t * 2.3 + k * 0.5, k)
    alarm(t, True, hz=2.5)
    honk_out(t, tvote + 0.15, cw(0, 2.4, 0.6), (0, -1, 0.2))
    gp = cw(0, 1.8, 0.905)
    ref(t, gp.x, gp.y, 180, s=1.0, z=gp.z, honk=True)
    cam(V(2.6, BUMPER_Y - 5.6, 0.7), V(0, CARY - 0.5, 1.3), 22)


def s07_end(t):
    reset(t)
    toffer, tno = W("07_end", "offer"), W("07_end", "no")
    tire = cw(-0.874, 1.426, 0.36)
    gp0 = V(tire.x + 1.05, tire.y)
    if t < tno:
        kneel(GM, gp0, -90, "hyped" if t > toffer else "smug", armR=(85, -5), elR=10, armL=(40, 20))
        if t > toffer:
            put_card(GM, -90)
        if t < W("07_end", "the", 1) - 0.1:
            cam(gp0 + V(1.9, -2.4, 0.6), V(tire.x + 0.4, tire.y, 0.7), 26)
        else:                                                      # the Civic considers it
            cam(V(4.0, tire.y - 4.2, 1.4), V(0.4, tire.y + 0.4, 0.8), 24)
        return
    STR.set_glow(CIVIC.m_head, 7.0 if t - tno < 0.3 else 1.5)
    honk_out(t, tno, cw(-1.0, 1.4, 0.7), (1, 0, 0.1))
    launch(GM, t, tno + 0.12, gp0, gp0 + V(3.0, -0.6), -90, dur=0.6, h=1.6)
    cam(V(6.8, tire.y - 6.0, 1.9), V(2.6, tire.y + 0.2, 0.8), 22, amp=0.05 if t - tno < 0.4 else 0.0, t=t)


SHOTS_ = [("s00_hook", None, s00_hook), ("s01_scout", "01_scout", s01_scout), ("s02_run", "02_run", s02_run),
          ("s03_pass", "03_pass", s03_pass), ("s04_airbag", "04_airbag", s04_airbag), ("s05_half", "05_half", s05_half),
          ("s06_pro", "06_pro", s06_pro), ("s07_end", "07_end", s07_end)]
_st = [0.0 if l is None else L(l) - 0.12 for n, l, f in SHOTS_]
SHOTS = [(n, _st[i], _st[i + 1] if i + 1 < len(_st) else DUR, f, False) for i, (n, l, f) in enumerate(SHOTS_)]
if __name__ == "__main__":
    run(SHOTS, DUR)
