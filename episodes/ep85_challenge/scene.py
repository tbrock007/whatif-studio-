"""Ep85: What if a coach could challenge anything? If the ref overturns it, it never happened.
Stadium from kit/bowl.py, rooms, flags and the ref from kit/sets.py, mocap cast, camera operator. Nobody sits.
    python3 scene.py chunk|multi|times|plan|audit|faces ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="field")
from goof import *
from field import *
import street as STR
import world as WD
from blocky import blockify
import mocap_ual as MC
import camop as CO
import moves as MV
import bowl
import sets as ST
from sets import ROT, pitch, fly, crown, wear
from moves import V, face_to, stand, lie, mir, mix, CHEER, LOW, DRINK, POINT, TRAY, BALLGRIP
import random

TM = json.load(open(os.path.join(HERE, "timing.json"))); WJ = json.load(open(os.path.join(HERE, "words.json")))
DUR = TM[-1]["end"] + 0.35
L = {ln["id"]: ln["start"] for ln in TM}; LE = {ln["id"]: ln["end"] for ln in TM}


def W(lid, word, nth=0):
    hits = [s for s, e, w in WJ.get(lid, []) if w.lower().strip(".,!?'\"") == word.lower()]
    assert hits, (lid, word, WJ.get(lid))
    return L[lid] + hits[min(nth, len(hits) - 1)]


def M(name, col):
    return smat(name, col, "slab")


WHT_, BLK, PUR, GOLD, TEA, NAVY = (0.97, 0.97, 0.97), (0.05, 0.05, 0.06), (0.42, 0.14, 0.72), (1.0, 0.78, 0.15), (0.05, 0.65, 0.6), (0.06, 0.12, 0.25)
WD.CAM.data.clip_end = 4000
bowl.build(home=PUR, trim=GOLD, away=TEA, dark=NAVY, seed=85, wall=(0.16, 0.07, 0.34))
BALL = make_football()
WD.ball.location = (0, -3000, -500)
INK, WHT, STEEL, DARK = M("ink", (0.02, 0.02, 0.025)), M("white", WHT_), M("steel", (0.6, 0.62, 0.66)), M("dark", (0.1, 0.1, 0.12))
REDM, WOOD, WOOD2, GRN, GOLDM, TAIL = M("redm", (0.88, 0.1, 0.1)), M("wood", (0.5, 0.28, 0.12)), M("wood2", (0.36, 0.19, 0.08)), M("grn", (0.2, 0.6, 0.2)), M("goldm", GOLD), M("tail", (1.0, 0.25, 0.1))
SX = HW + 1.6                                              # where the coach stands: just outside the sideline
TX, CX, OX = 1500, 1700, 1900                              # truck, court, office
rr = random.Random(85)

# ---------------------------------------------------------------- parking lot
b = STR.Batch("lot"); b.box((60, 40, 0.1), (TX, 6, -0.05), M("asph", (0.17, 0.17, 0.2))); b.box((60, 1.6, 0.16), (TX, -3.6, 0.03), M("walk", (0.62, 0.6, 0.57)))
for k in range(-6, 7): b.box((0.12, 4.2, 0.02), (TX + 1.1 + k * 4.6, 0.2, 0.01), WHT)
for k in range(9):
    h = rr.uniform(5, 13); b.box((rr.uniform(4, 6), 3, h), (TX - 24 + k * 6, -14, h / 2), M(f"bl{k % 3}", ((0.55, 0.42, 0.62), (0.42, 0.4, 0.6), (0.65, 0.48, 0.55))[k % 3]))
    for r in range(int(h / 2)):
        for q in (-1, 0, 1): b.box((0.6, 0.1, 0.8), (TX - 24 + k * 6 + q * 1.3, -12.48, 1.4 + r * 2), M("win", (1.0, 0.85, 0.45)) if rr.random() < 0.4 else M("win2", (0.25, 0.27, 0.42)))
b.done()
# the truck, nose toward +x (image left), side on to the camera. Bed is open so a ref can stand in it
PK, PK2, GLS = M("truck", (0.95, 0.45, 0.08)), M("truck2", (0.7, 0.3, 0.04)), M("glass", (0.55, 0.8, 0.95)); TY = -1.0; b = STR.Batch("truck")
b.box((5.0, 1.8, 0.5), (TX, TY, 0.75), PK); b.box((1.3, 1.8, 0.45), (TX + 1.8, TY, 1.2), PK); b.box((1.5, 1.7, 0.95), (TX + 0.35, TY, 1.47), PK); b.box((1.3, 1.74, 0.5), (TX + 0.35, TY, 1.62), GLS); b.box((1.56, 1.76, 0.1), (TX + 0.35, TY, 1.98), PK2)
b.box((0.12, 1.5, 0.62), (TX + 1.16, TY, 1.62), GLS, ry=-0.35)
for e in (-1, 1): b.box((2.1, 0.1, 0.5), (TX - 1.45, TY + e * 0.86, 1.2), PK)
b.box((0.1, 1.8, 0.5), (TX - 2.45, TY, 1.2), PK2); b.box((2.0, 1.6, 0.04), (TX - 1.45, TY, 1.01), DARK); b.box((0.2, 1.9, 0.25), (TX + 2.5, TY, 0.6), STEEL); b.box((0.2, 1.9, 0.25), (TX - 2.52, TY, 0.6), STEEL)
b.box((0.06, 0.3, 0.2), (TX + 2.47, TY + 0.65, 1.2), M("lamp", (1, 0.95, 0.6)))
for x in (-1.55, 1.65):
    for e in (-1, 1):
        b.cyl(0.46, 0.28, (TX + x, TY + e * 0.82, 0.46), INK, seg=12, rot=(math.pi / 2, 0, 0)); b.cyl(0.2, 0.3, (TX + x, TY + e * 0.83, 0.46), STEEL, seg=8, rot=(math.pi / 2, 0, 0))
b.done()
MX = TX + 3.5; b = STR.Batch("meter"); b.cyl(0.05, 1.15, (MX, -0.5, 0.57), STEEL, seg=8); b.box((0.3, 0.22, 0.42), (MX, -0.5, 1.33), DARK); b.cyl(0.15, 0.22, (MX, -0.5, 1.54), DARK, seg=10, rot=(math.pi / 2, 0, 0)); b.box((0.2, 0.03, 0.12), (MX, -0.38, 1.42), REDM); b.done()
q = STR.Batch("ticket"); q.box((0.62, 0.03, 0.8), (0, 0, 0), M("tkt", (1.0, 0.95, 0.55))); q.box((0.62, 0.035, 0.2), (0, 0.002, 0.3), REDM)
for k in range(3): q.box((0.44, 0.035, 0.05), (0, 0.002, 0.04 - 0.14 * k), INK)
TICKET = q.done(); text3d("TICKET", 0.15, WHT, TICKET, (0, 0.03, 0.3), ROT).matrix_parent_inverse.identity()
TKP = V(TX + 0.75, TY + 0.93, 1.6)

# ---------------------------------------------------------------- divorce court
b = ST.room(CX, (0.5, 0.33, 0.2), (0.3, 0.17, 0.08), (0.55, 0.16, 0.16), "court")
for k in range(-5, 6): b.box((0.14, 0.1, 7), (CX + k * 1.4, -2.47, 3.5), WOOD2)
b.box((2.7, 0.9, 1.25), (CX, -1.3, 0.62), WOOD); b.box((2.9, 1.0, 0.1), (CX, -1.3, 1.29), WOOD2); b.box((2.2, 0.06, 0.8), (CX, -0.83, 0.62), WOOD2)
for e in (-1, 1): b.cyl(0.14, 0.12, (CX + e * 1.15, -1.1, 1.4), GOLDM, seg=8); b.ico(0.16, (CX + e * 1.15, -1.1, 1.58), WHT)
b.box((3.4, 0.06, 0.62), (CX, -2.4, 3.15), M("csign", (0.1, 0.12, 0.3))); b.done(); text3d("DIVORCE COURT", 0.34, GOLDM, None, (CX, -2.34, 3.15), ROT)
# ---------------------------------------------------------------- the owner's office
b = ST.room(OX, (0.12, 0.36, 0.34), (0.95, 0.75, 0.2), (0.4, 0.26, 0.2), "office")
b.box((3.0, 0.9, 0.85), (OX + 1.5, -1.75, 0.43), WOOD); b.box((3.2, 1.05, 0.09), (OX + 1.5, -1.75, 0.9), WOOD2); b.box((0.5, 0.05, 0.16), (OX + 1.5, -1.25, 1.02), GOLDM)
b.box((1.7, 0.08, 1.3), (OX + 1.6, -2.45, 3.0), GOLDM); b.box((1.5, 0.1, 1.1), (OX + 1.6, -2.43, 3.0), M("pic", (0.1, 0.16, 0.34)))
PLX = OX - 0.55; PLY = -1.65; POT = M("pot", (0.8, 0.38, 0.2)); b.cyl(0.52, 0.55, (PLX, PLY, 0.27), POT, seg=10, r2=0.6); b.cyl(0.55, 0.04, (PLX, PLY, 0.55), M("soil", (0.2, 0.12, 0.07)), seg=10); b.done(); text3d("0-14", 0.55, WHT, None, (OX + 1.6, -2.36, 3.0), ROT)
LEAF = M("leafm", (0.12, 0.55, 0.22)); q = STR.Batch("plantfront")
for k in range(9):
    a = k * 2 * math.pi / 9; q.cyl(0.12, 0.95, (0.5 * math.cos(a), 0.5 * math.sin(a), 0.42), LEAF, seg=4, r2=0.0, rot=(-0.45 * math.sin(a), 0.45 * math.cos(a), 0))
o = q.done(); o.location = (PLX, PLY, 0.55)
q = STR.Batch("cbox"); q.box((0.7, 0.5, 0.45), (0, 0, 0.225), M("card", (0.72, 0.52, 0.3))); q.cyl(0.05, 0.4, (0.15, 0, 0.55), GOLDM, seg=6); q.ico(0.1, (0.15, 0, 0.8), GOLDM); q.box((0.2, 0.05, 0.28), (-0.15, 0.05, 0.55), WHT); CBOX = q.done()

# ================================================================ cast
FACES = ("neutral", "determined", "shocked", "hyped", "smug", "sad", "scared", "stern", "flop", "bored", "stare")
SK = [(0.36, 0.23, 0.15), (0.93, 0.77, 0.64), (0.6, 0.42, 0.3), (0.45, 0.3, 0.2), (0.9, 0.73, 0.6), (0.75, 0.55, 0.4)]


def BG(name, h, kit, look):
    g = Goof(name, h, kit, look, faces=FACES); blockify(g, kit, look); g.build = look.get("build", 1.0)
    return g


def kit(j, t, p, s=WHT_, sl=True):
    return dict(jersey=j, trim=t, pants=p, shoes=s, sleeves=sl)


CO_ = BG("coach", 1.78, kit(PUR, GOLD, (0.75, 0.66, 0.5)), dict(skin=(0.95, 0.68, 0.56), hair=(0.55, 0.52, 0.5), hair_style="buzz", build=1.5, visor=PUR)); ST.headset(CO_)
s = CO_.s; q = STR.Batch("stache"); MUS = M("must", (0.45, 0.42, 0.4)); q.box((0.24 * s, 0.05, 0.06 * s), (0, 0.225 * s, 0.165 * s), MUS)
for e in (-1, 1): q.box((0.06 * s, 0.05, 0.1 * s), (e * 0.115 * s, 0.22 * s, 0.125 * s), MUS)
wear(q.done(), CO_.neck)
REF = BG("ref", 1.88, kit(WHT_, BLK, (0.06, 0.06, 0.07), BLK), dict(skin=SK[4], hair=(0.75, 0.73, 0.7), hair_style="buzz", build=1.1, visor=BLK)); ST.stripes(REF)
OPP = BG("opp", 1.92, kit(TEA, WHT_, (0.15, 0.17, 0.22)), dict(skin=SK[2], hair=(0.1, 0.08, 0.07), hair_style="short", build=1.0, visor=TEA, beard=(0.1, 0.08, 0.07))); ST.headset(OPP, (0.9, 0.9, 0.9))
WR = BG("receiver", 1.86, kit(PUR, GOLD, WHT_, sl=False), dict(skin=SK[0], hair=(0.05, 0.04, 0.04), hair_style="flat", build=1.05))
DB = BG("dback", 1.84, kit(TEA, WHT_, NAVY, sl=False), dict(skin=SK[3], hair=(0.05, 0.04, 0.04), hair_style="buzz", build=1.05))
PL = BG("lineman", 1.95, kit(PUR, GOLD, WHT_, sl=False), dict(skin=SK[1], hair=(0.6, 0.35, 0.12), hair_style="short", build=1.5, beard=(0.6, 0.35, 0.12)))
KIK = BG("kicker", 1.76, kit(PUR, GOLD, WHT_), dict(skin=SK[5], hair=(0.95, 0.8, 0.35), hair_style="flat", build=0.92))
WIFE = BG("wife", 1.72, kit((0.95, 0.25, 0.5), WHT_, (0.15, 0.15, 0.22)), dict(skin=SK[1], hair=(0.7, 0.2, 0.1), hair_style="ponytail", build=0.88, female=True))
OWN = BG("owner", 1.74, kit((0.14, 0.14, 0.2), GOLD, (0.14, 0.14, 0.2), BLK), dict(skin=SK[4], hair=(0.92, 0.92, 0.9), hair_style="short", build=1.35))
s = OWN.s; q = STR.Batch("suit"); q.box((0.16 * s, 0.03, 0.4 * s), (0, 0.14 * s * 1.35 ** 1.2 + 0.0, 0.28 * s), WHT); q.box((0.06 * s, 0.035, 0.34 * s), (0, 0.14 * s * 1.35 ** 1.2 + 0.012, 0.27 * s), REDM); wear(q.done(), OWN.torso)
q = STR.Batch("wig"); WG = M("wig", (0.95, 0.94, 0.9))      # judge wig: the ref does divorces too
for z in (0.62, 0.48, 0.34, 0.2, 0.06):
    for e in (-1, 1): q.cyl(0.07 * REF.s, 0.36 * REF.s, (e * 0.27 * REF.s, -0.06, z * REF.s), WG, seg=7, rot=(math.pi / 2, 0, 0))
for k in range(4): q.cyl(0.08 * REF.s, 0.5 * REF.s, (0, (0.06 - 0.12 * k) * REF.s, 0.79 * REF.s), WG, seg=7, rot=(0, math.pi / 2, 0))
WIG = wear(q.done(), REF.neck)
q = STR.Batch("leafhat")
for k in range(7):
    a = k * 2 * math.pi / 7; q.cyl(0.07, 0.5, (0.13 * math.cos(a), 0.13 * math.sin(a), 0.66 * REF.s + 0.13), LEAF, seg=4, r2=0.0, rot=(-0.5 * math.sin(a), 0.5 * math.cos(a), 0))
LEAFHAT = wear(q.done(), REF.neck)
PEOPLE = [CO_, REF, OPP, WR, DB, PL, KIK, WIFE, OWN]; WD.settle()
RF = [ST.flag(f"rf{k}", (0.92, 0.06, 0.08), (0.5, 0.02, 0.03)) for k in range(7)]
q = STR.Batch("gavel"); q.cyl(0.025, 0.4, (0, 0, 0.1), WOOD2, seg=6); q.cyl(0.08, 0.22, (0, 0, 0.32), WOOD2, seg=8, rot=(0, math.pi / 2, 0)); GAVEL = q.done()
q = STR.Batch("decree"); q.box((0.66, 0.03, 0.74), (0, 0, 0), WHT); DEC = q.done(); text3d("DIVORCED", 0.13, REDM, DEC, (0, 0.025, 0.1), ROT).matrix_parent_inverse.identity()
CONF = []
for k in range(40):
    q = STR.Batch(f"conf{k}"); q.box((0.07, 0.012, 0.1), (0, 0, 0), (GOLDM, M("purm", PUR), WHT)[k % 3]); CONF.append((q.done(), rr.uniform(-3, 3), rr.uniform(-2, 2.2), rr.random(), rr.uniform(0.5, 0.85)))
q = STR.Batch("sock"); q.cyl(0.125, 0.3, (0, 0, 0.15), WHT, seg=9); q.cyl(0.13, 0.05, (0, 0, 0.25), M("team", TEA), seg=9); SOCK = q.done()
PROPS = [SOCK, BALL, TICKET, CBOX, GAVEL, DEC, *RF, *(c[0] for c in CONF)]; PARK = V(0, -3000, -500)


def reset(t):
    for p in PEOPLE:
        p.root.location = PARK; p.root.rotation_euler = (0, 0, 0); p.lying = False
    for o in PROPS:
        o.location = PARK; o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1)
    WIG.hide_render = LEAFHAT.hide_render = True


def confetti(t, t0, x0, y0):
    for o, x, y, p, v in CONF:
        u = ((t - t0) * v * 0.55 + p) % 1.0; o.location = (x0 + x, y0 + y, 4.6 * (1 - u) + 0.03); o.rotation_euler = (5 * t + 9 * p, 3 * t, 7 * p)


def throw(t, rel, g, k, target, x, y, f, ex, dur=0.28, top=0.2):
    """g throws challenge flag k at a target"""
    stand(g, t, x, y, f, ex, amp=0.4, hold={"R": pitch(t, rel), "L": mir(LOW)}); h = MV.hand(g, "R") + V(0, 0.05, 0.04); fly(RF[k], t, rel, h, target, dur, top)


# ================================================================ timing marks
E_ = 0.12
T_never = W("00_hook", "never"); T_chal = W("00_hook", "challenge"); T_inc = W("01_catch", "incomplete"); T_c1 = W("01_coach", "challenge"); T_catch = W("01_ref", "catch")
T_truck = W("02_ticket", "then"); T_tkt = W("02_ticket", "parking"); T_shit = W("02_coach", "that"); T_no = W("02_ref", "no")
T_ct = W("03_div", "he") if WJ["03_div"][0][2].lower() != "he" else L["03_div"]; T_div = W("03_div", "divorce"); T_she = W("03_ref", "she"); T_kik = W("03_ref", "kicker"); T_but = W("03_ref", "but"); T_still = W("03_ref", "still"); T_noo = W("03_coach", "no")
T_fires = W("04_fire", "fires"); T_flag = W("04_fire", "flag"); T_sucks = W("04_ref", "sucks"); T_butS = W("04_ref", "but"); T_nf = W("04_ref", "not")
T_sock = W("05_other", "reaches"); T_first = W("05_opp", "first"); T_out = W("05_ref", "out"); T_incq = W("05_ref", "incomplete"); T_none = W("05_ref", "none")
T_back = W("06_undo", "back"); T_fired = W("06_undo", "fired"); T_dv = W("06_undo", "divorced"); T_hes2 = W("06_undo", "he's", 1); T_hes1 = W("06_undo", "he's"); T_im = W("06_coach", "divorced"); T_lets = W("06_coach", "let's"); T_go = W("06_coach", "go")
CP = V(SX, 0.0)


# ================================================================ shots
def s00_hook(t):
    """a coach, a flag and a flattened lineman who is about to have never been hit"""
    rel = T_chal + 0.1; ex = "stern" if t < rel else "smug"; stand(CO_, t, CP.x - 0.2, CP.y, -6, ex, amp=0.4, hold={"R": mix(LOW, CHEER, CO.ramp(t, T_chal - 0.3, T_chal)), "L": mir(LOW)}); MV.fresh(); RF[0].location = MV.hand(CO_, "R") + V(0, 0.03, 0.1); RF[0].rotation_euler = (math.pi / 2, 0, 0)
    PL.set_face("flop"); lie(PL, "Hit_Knockback", 0.95, CP.x - 0.95, CP.y - 1.5, 90)
    return CO.Op((SX - 0.5, 4.5, 1.5), (SX - 0.65, 0, 1.5), 30, t, 1).push(0, W("00_hook", "if", 1), 0.14).punch(W("00_hook", "anything"), 1.12, 0.18)


def s00_never(t):
    """overturned: he was never on the ground"""
    a = W("00_hook", "if", 1) - E_; x, y = CP.x - 1.5, CP.y - 0.4
    if t < T_never + 0.04:
        PL.set_face("flop"); lie(PL, "Hit_Knockback", 0.95, x + 0.3, y, 90)
    else:
        stand(PL, t, x, y, 8, "hyped", hold={"R": CHEER, "L": mir(CHEER)}, amp=0.5)
    stand(REF, t, CP.x + 0.15, CP.y + 0.1, -10, "stern", hold={"R": ((0.95, 0.15, 0.1), (0.98, 0.1, 0.1)), "L": mir(((0.95, 0.15, 0.1), (0.98, 0.1, 0.1)))} if t < T_never else {"R": mix(((0.95, 0.15, 0.1), (0.98, 0.1, 0.1)), POINT, CO.ramp(t, T_never, T_never + 0.15)), "L": mir(LOW)}, amp=0.4)
    return CO.Op((SX - 0.6, 5.3, 1.35), (SX - 0.75, 0, 1.35), 28, t, 2).push(a, T_never, 0.1).punch(T_never, 1.1, 0.14).jolt(T_never + 0.02, 0.8)


WP = V(HW - 0.55, -0.6)                                     # the catch: toe a hair from the white line


def s01_drop(t):
    """through both hands"""
    a = L["01_catch"] - E_; hit = T_inc + 0.12; up = mix(LOW, ((0.2, 0.55, 0.75), (-0.15, 0.45, 0.85)), CO.ramp(t, hit - 0.55, hit - 0.25))
    stand(WR, t, WP.x, WP.y, 0, "determined" if t < hit else "flop", hold={"R": up, "L": mir(up)}, amp=0.4); stand(DB, t + 1, WP.x - 1.5, WP.y - 0.5, 25, "determined" if t < hit else "hyped", amp=0.4, hold={"R": LOW, "L": mir(LOW)} if t < hit + 0.3 else {"R": CHEER, "L": mir(CHEER)})
    tgt = MV.mid(WR) + V(0, 0.1, 0.08)
    if t < hit:
        u = clamp((t - hit + 0.5) / 0.5); BALL.location = V(WP.x - 5.5, WP.y + 5.0, 3.4).lerp(tgt, u) + V(0, 0, 1.0 * u * (1 - u)); BALL.rotation_euler = (0.2, 22 * t, face_to((0, 0), (-5.5, 5)) * -math.pi / 180)
        if t < hit - 0.5: BALL.location = PARK
    else:
        q = t - hit; z = tgt.z + 1.0 * q - 4.9 * q * q; tl = (1.0 + math.sqrt(1 + 19.6 * (tgt.z - 0.1))) / 9.8
        if q > tl: w = q - tl; z = 0.1 + max(0, 1.8 * w - 4.9 * w * w)
        BALL.location = tgt + V(0.25 * min(q, tl + 0.35), 0.75 * min(q, tl + 0.35), z - tgt.z); BALL.rotation_euler = (7 * min(q, tl + 0.35), 0, 0.5)
    return CO.Op((HW - 1.2, 4.9, 1.3), (WP.x - 0.45, WP.y, 1.75), 26, t, 3).push(a, hit, 0.1).jolt(hit, 0.7).refocus(hit + 0.1, hit + 0.45, (WP.x - 0.1, WP.y + 0.3, 1.35))


def s01_coach(t):
    a = L["01_coach"] - E_; rel = T_c1 + 0.12; throw(t, rel, CO_, 0, (CP.x - 1.2, CP.y + 3.6, 0.06), CP.x, CP.y, -12, "smug", 0.4, 0.3)
    return CO.Op((SX - 0.9, 3.7, 1.5), (SX - 0.05, 0, 1.6), 30, t, 4).push(a, rel, 0.14).punch(T_c1, 1.14, 0.16)


def s01_ref(t):
    a = L["01_ref"] - E_; stand(REF, t, 0, 0, 0, "bored", hold={"R": ((0.3, 0.2, -0.9), (-0.35, 0.75, 0.55)), "L": mir(LOW)}, amp=0.35)
    return CO.Op((0.55, 3.6, 1.5), (0, 0, 1.68), 31, t, 5).push(a, T_catch, 0.2)


def s01_catch(t):
    """reality updates"""
    a = T_catch - 0.1; stand(WR, t, WP.x, WP.y, 0, "hyped", hold={"R": CHEER, "L": mir(CHEER)}, amp=0.5); BALL.location = MV.hand(WR, "R") + V(0, 0.03, 0.13); stand(DB, t + 1, WP.x - 1.4, WP.y - 0.4, 15, "shocked", hold={"R": LOW, "L": mir(LOW)}, amp=0.4)
    return CO.Op((HW - 0.9, 4.0, 1.25), (WP.x - 0.4, WP.y, 1.65), 29, t, 6).punch(a + 0.02, 1.12, 0.14)


def s02_win(t):
    a = L["02_ticket"] - E_; confetti(t, a - 2, CP.x, 0); up = {"R": CHEER, "L": mir(CHEER)}
    stand(CO_, t, CP.x, 0.3, 0, "hyped", hold=up); stand(PL, t + 1, CP.x - 1.35, -0.5, 12, "hyped", hold=up); stand(WR, t + 2, CP.x + 1.25, -0.5, -12, "hyped", hold=up)
    return CO.Op((SX + 0.4, 4.7, 1.0), (SX, 0, 1.6), 28, t, 7).push(a, a + 1.2, 0.14)


TP = V(TX + 2.3, 0.95)


def lot(t, ticket=True):
    if ticket: TICKET.location = TKP; TICKET.rotation_euler = (0, 0.06, 0)


def s02_truck(t):
    a = T_truck - 0.1; lot(t); u = CO.ramp(t, a - 0.4, T_tkt - 0.45); x = TX + 5.2 + (TP.x - TX - 5.2) * u
    stand(CO_, t, x, TP.y, -90 if u < 0.97 else -55, "hyped" if u < 0.9 else "shocked", MC.WALK if u < 0.97 else MC.IDLE, 1.0 if u < 0.97 else 0.4, hold=None if u < 0.97 else {"R": LOW, "L": mir(LOW)})
    return CO.Op((TX + 1.6, 7.6, 1.6), (TX + 1.3, 0, 1.35), 27, t, 8).push(a, T_tkt, 0.1).refocus(T_tkt - 0.1, T_tkt + 0.25, (TKP.x + 0.1, TKP.y, 1.5), pos=(TX + 1.1, 4.4, 1.55), lens=36)


def s02_coach(t):
    a = L["02_coach"] - E_; lot(t); rel = T_shit + 0.05; throw(t, rel, CO_, 1, TKP + V(0.1, 0.2, 0.1), TP.x, TP.y, -50, "stern", 0.22, 0.1)
    return CO.Op((TX + 1.15, 4.9, 1.45), (TX + 1.75, 0.4, 1.5), 29, t, 9).push(a, rel, 0.12).punch(T_shit, 1.1, 0.14).jolt(rel + 0.22, 0.9)


def s02_ref(t):
    """he was in the truck bed the whole time"""
    a = L["02_ref"] - E_; lot(t, t < T_no); RF[1].location = V(TKP.x + 0.1, TKP.y + 0.12, 0.08); u = CO.ramp(t, a - 0.05, a + 0.3); stand(REF, t, TX - 1.45, TY, 8, "bored", z=1.03 - 1.3 * (1 - u), amp=0.3, hold={"R": mix(LOW, ((0.95, 0.15, 0.1), (0.98, 0.1, 0.1)), CO.ramp(t, T_no - 0.12, T_no + 0.05)), "L": mir(LOW)})
    stand(CO_, t, TP.x, TP.y, -50, "shocked" if t < T_no else "smug", hold={"R": LOW, "L": mir(LOW)}, amp=0.4)
    return CO.Op((TX - 0.9, 4.9, 1.7), (TX - 0.5, -0.6, 1.9), 29, t, 10).push(a, T_no, 0.1).punch(T_no, 1.08, 0.14)


CQ = V(CX - 1.3, 0.35)


def judge(t, ex="bored", wig=True, **k):
    WIG.hide_render = not wig; h = k.pop("hold", {"R": ((0.25, 0.45, -0.85), (0.0, 0.85, 0.5)), "L": mir(((0.25, 0.45, -0.85), (-0.1, 0.85, 0.5)))}); stand(REF, t, CX, -2.08, 0, ex, amp=0.25, hold=h, z=0.42, **k); GAVEL.location = MV.hand(REF, "R") + V(0, 0.02, 0.0)


def s03_drunk(t):
    a = L["03_div"] - E_; stand(CO_, t, CP.x, 0.2, 0, "smug", hold={"R": CHEER, "L": mir(CHEER)}, amp=0.4)
    for g, k in (("R", 0), ("L", 1)): RF[k].location = MV.hand(CO_, g) + V(0, 0.03, 0.1); RF[k].rotation_euler = (math.pi / 2, 0, 0)
    for k in range(5): an = t * 1.6 + k * 2 * math.pi / 5; RF[2 + k].location = V(CP.x + 1.15 * math.cos(an), 0.2 + 1.15 * math.sin(an), 0.75); RF[2 + k].rotation_euler = (0.5, 0, an)
    return CO.Op((SX - 0.3, 3.9, 0.55), (SX, 0.1, 1.55), 27, t, 11).push(a, T_ct, 0.2)


def couple(t, wx=0.85, kx=1.75, we="smug", ke="smug"):
    stand(WIFE, t + 1, CX + wx, 0.1, -12, we, MC.ARMS, 1.0); stand(KIK, t + 2, CX + kx, -0.1, -18, ke, hold={"R": DRINK, "L": mir(LOW)}, amp=0.4); BALL.location = MV.hand(KIK, "R") + V(0, 0.1, 0.06)


def s03_court(t):
    a = T_ct - 0.1; rel = T_div + 0.02; judge(t); couple(t); throw(t, rel, CO_, 0, (CX - 0.45, -0.95, 1.4), CQ.x, CQ.y, 60, "stern", 0.28, 0.25)
    return CO.Op((CX - 0.1, 7.2, 1.6), (CX + 0.2, -0.3, 1.75), 27, t, 12).push(a, rel, 0.1).jolt(rel + 0.28, 0.8)


def s03_ref(t):
    a = L["03_ref"] - E_; judge(t); RF[0].location = V(CX - 0.45, -0.95, 1.37)
    return CO.Op((CX + 0.35, 2.7, 1.95), (CX, -1.9, 2.1), 34, t, 13).push(a, T_she, 0.14)


def s03_kicker(t):
    """they are not sorry"""
    a = T_kik - 0.75; couple(t, we="smug" if t < T_kik else "stare", ke="smug" if t < T_kik + 0.15 else "scared")
    return CO.Op((CX + 1.1, 3.7, 1.5), (CX + 1.2, 0, 1.5), 32, t, 14).refocus(a + 0.3, T_kik, (CX + 1.5, 0, 1.5)).punch(T_kik, 1.18, 0.14)


def s03_bad(t):
    a = T_but - 0.1; judge(t, hold={"R": mix(((0.25, 0.45, -0.85), (0.0, 0.85, 0.5)), ((0.25, 0.6, -0.5), (0.0, 0.95, -0.25)), CO.ramp(t, W("03_ref", "bad") - 0.1, W("03_ref", "bad"))), "L": mir(((0.25, 0.45, -0.85), (-0.1, 0.85, 0.5)))}); RF[0].location = V(CX - 0.45, -0.95, 1.37)
    return CO.Op((CX - 0.35, 2.5, 1.95), (CX, -1.9, 2.1), 35, t, 15).push(a, T_still - 0.3, 0.16).jolt(W("03_ref", "bad") + 0.02, 0.7)


def still(t, ce):
    stand(CO_, t, CQ.x, CQ.y, 0, ce, hold={"R": LOW, "L": mir(LOW)}, amp=0.35)
    if t > T_still - 0.02: stand(WIFE, t + 1, CQ.x + 1.05, CQ.y - 0.15, -12, "smug", MC.ARMS, 1.0)


def s03_still(t):
    """and there she is"""
    a = W("03_ref", "you're") - 0.08; still(t, "hyped" if t < T_still + 0.1 else "stare")
    return CO.Op((CX - 0.7, 4.3, 1.5), (CQ.x + 0.5, CQ.y, 1.5), 30, t, 16).punch(T_still, 1.1, 0.14)


def s03_no(t):
    a = LE["03_ref"] + 0.1; still(t, "scared")
    return CO.Op((CX - 1.0, 3.7, 1.5), (CQ.x + 0.2, CQ.y, 1.55), 33, t, 17).push(a, LE["03_coach"], 0.3)


OP, OC = V(OX + 0.8, 0.1), V(OX - 1.05, 0.35)


def plantref(t, u=1.0, ex="bored", **k):
    LEAFHAT.hide_render = False; stand(REF, t, PLX, PLY, 0, ex, z=0.56 - 1.5 * (1 - u), amp=0.25, hold=k.get("hold", {"R": LOW, "L": mir(LOW)}))


def s04_fire(t):
    a = L["04_fire"] - E_; CBOX.location = (OC.x - 0.75, OC.y - 0.75, 0); rel = T_flag - 0.02
    stand(OWN, t, OP.x, OP.y, -40, "stern" if t < rel + 0.25 else "shocked", hold={"R": mix(LOW, POINT, CO.ramp(t, T_fires - 0.2, T_fires)), "L": mir(LOW)}, amp=0.4); cr = crown(OWN); throw(t, rel, CO_, 0, cr, OC.x, OC.y, 62, "sad" if t < rel - 0.45 else "stern", 0.27, 0.2)
    return CO.Op((OX - 0.3, 6.2, 1.5), (OX - 0.15, 0, 1.6), 27, t, 18).push(a, rel, 0.1).punch(T_flag, 1.08, 0.14).jolt(rel + 0.27, 0.9)


def s04_ref(t):
    """the plant has a ruling"""
    a = L["04_ref"] - E_; plantref(t, CO.ramp(t, a - 0.05, a + 0.3)); stand(OWN, t, OP.x + 0.1, OP.y - 0.3, -60, "shocked", hold={"R": LOW, "L": mir(LOW)}, amp=0.4); RF[0].location = crown(OWN); RF[0].rotation_euler = (0, 0, 0.4)
    return CO.Op((OX + 0.1, 4.2, 1.7), (OX + 0.0, -0.9, 1.85), 29, t, 19).push(a, T_sucks - 0.15, 0.14)


def s04_sucks(t):
    a = T_sucks - 0.25; stand(CO_, t, OC.x, OC.y, 0, "sad", hold={"R": LOW, "L": mir(LOW)}, amp=0.3); CBOX.location = (OC.x - 0.9, OC.y + 0.1, 0)
    return CO.Op((OX - 0.9, 3.6, 1.5), (OC.x, OC.y, 1.55), 32, t, 20).punch(T_sucks, 1.14, 0.14).push(a, T_butS, 0.1)


def s04_sunday(t):
    a = T_butS - 0.1; plantref(t, hold={"R": mix(LOW, ((0.95, 0.15, 0.1), (0.98, 0.1, 0.1)), CO.ramp(t, T_nf - 0.1, T_nf + 0.06)), "L": mir(LOW)}); u = CO.ramp(t, T_nf, T_nf + 0.1); stand(CO_, t, OC.x - 0.5, OC.y, 12, "sad" if t < T_nf else "smug", hold={"R": mix(LOW, CHEER, u), "L": mir(LOW)}, amp=0.4)
    return CO.Op((OX - 0.6, 4.9, 1.7), (OX - 1.1, -0.6, 1.8), 29, t, 21).push(a, T_nf, 0.12).punch(T_nf, 1.08, 0.14)


OPX = V(-HW - 1.6, 0.0)


def s05_opp(t):
    a = L["05_other"] - E_; stand(OPP, t, OPX.x, OPX.y, 6, "smug", hold={"R": LOW, "L": mir(LOW)}, amp=0.35)
    return CO.Op((OPX.x + 0.6, 3.9, 1.35), (OPX.x, 0, 1.68), 31, t, 22).push(a, T_sock, 0.2)


def s05_sock(t):
    """the emergency flag"""
    a = T_sock - 0.1; w = W("05_other", "sock"); u = CO.ramp(t, w - 0.05, w + 0.3); d = CO.ramp(t, a, w - 0.1)
    stand(OPP, 0.3, OPX.x, OPX.y, 0, "smug", hold={"R": ((0.12, 0.3, -0.95), (-0.05, 0.12, -0.99)), "L": mir(((0.3, 0.2, -0.9), (-0.1, 0.9, 0.2)))}, amp=0.05, crouch=0.5 * d * (1 - 0.8 * u)); MV.fresh()
    P = MC._pts(OPP); lo = [c for c, r, n in P if n == "Rshin"][-1]; hi = [c for c, r, n in P if n == "RlegR"][-1]; ax = (hi - lo).normalized(); h = MV.hand(OPP, "R")
    SOCK.location = lo + ax * 0.03; SOCK.rotation_euler = V(0, 0, 1).rotation_difference(ax).to_euler(); p0 = lo + ax * 0.33 + V(0, 0.13, 0.02)
    RF[0].location = p0.lerp(h + V(0, 0.08, -0.12), CO.ramp(t, w - 0.05, w + 0.08)); RF[0].scale = (0.5 + 0.35 * u,) * 3; RF[0].rotation_euler = (math.pi / 2, 0, 0.2)
    return CO.Op((OPX.x + 0.75, 2.2, 0.45), (lo.x - 0.05, 0, 0.42), 40, t, 23).push(a, w, 0.1).refocus(w, w + 0.3, (h.x - 0.1, 0, 0.75))


def s05_chal(t):
    a = L["05_opp"] - E_; stand(OPP, t, OPX.x, OPX.y, 0, "smug", hold={"R": CHEER, "L": mir(LOW)}, amp=0.35); RF[0].location = MV.hand(OPP, "R") + V(0, 0.03, 0.1); RF[0].rotation_euler = (math.pi / 2, 0, 0)
    return CO.Op((OPX.x - 0.5, 3.8, 1.25), (OPX.x + 0.05, 0, 1.75), 31, t, 24).push(a, T_first, 0.14).punch(T_first, 1.12, 0.16)


def s05_toe(t):
    """replay, tight on the sideline"""
    a = LE["05_opp"] + 0.12; stand(WR, 1.0, WP.x + 0.42, WP.y, 0, "hyped", hold={"R": CHEER, "L": mir(CHEER)}, amp=0.05)
    return CO.Op((HW + 0.55, 1.15, 0.4), (HW - 0.02, WP.y + 0.05, 0.13), 42, t, 25).push(a, T_out, 0.2).punch(T_out, 1.2, 0.14)


def s05_ref(t):
    a = T_incq - 0.1; w = ((0.95, 0.15, -0.1), (0.98, 0.1, 0.0)); x = ((0.45, 0.6, -0.55), (-0.35, 0.9, 0.0)); u = CO.ramp(t, T_incq - 0.05, T_incq + 0.15); h = mix(x, w, u); stand(REF, t, 0, 0, 0, "stern", hold={"R": h, "L": mir(h)}, amp=0.4)
    return CO.Op((-0.5, 4.2, 1.35), (0, 0, 1.6), 29, t, 26).push(a, T_none, 0.12).streamer(T_none - 0.05, LE["05_ref"], 0.8).punch(W("05_ref", "happened"), 1.14, 0.16)


def s06_ticket(t):
    a = L["06_undo"] - E_; lot(t, t > T_back - 0.02); stand(CO_, t, TP.x, TP.y, -55, "smug" if t < T_back else "shocked", hold={"R": LOW, "L": mir(LOW)}, amp=0.4)
    return CO.Op((TX + 1.2, 4.7, 1.5), (TX + 1.55, 0.3, 1.5), 30, t, 27).punch(T_back, 1.12, 0.14).jolt(T_back, 0.8)


def s06_fired(t):
    a = T_hes1 - 0.1; CBOX.location = (OC.x - 0.75, OC.y - 0.75, 0); stand(OWN, t, OP.x, OP.y, -35, "hyped", hold={"R": POINT, "L": mir(LOW)}, amp=0.4); stand(CO_, t, OC.x, OC.y, 15, "sad", hold={"R": LOW, "L": mir(LOW)}, amp=0.3)
    return CO.Op((OX - 0.1, 5.6, 1.45), (OX - 0.15, 0, 1.6), 28, t, 28).punch(T_fired, 1.12, 0.14)


def s06_div(t):
    a = T_hes2 - 0.1; couple(t, we="hyped", ke="hyped"); k = CO.ramp(t, T_dv - 0.1, T_dv + 0.05); stand(CO_, t, CX - 0.35, 0.35, -5, "stare", hold={"R": ((0.05, 0.45, -0.85), (-0.35, 0.9, 0.15)), "L": mir(((0.05, 0.45, -0.85), (-0.35, 0.9, 0.15)))}, amp=0.2); DEC.location = MV.mid(CO_) + V(0, 0.12, -0.08); DEC.rotation_euler = (0.25, 0, 0)
    return CO.Op((CX + 0.4, 5.3, 1.5), (CX + 0.65, 0, 1.5), 29, t, 29).punch(T_dv, 1.1, 0.14)


def s06_im(t):
    """it takes him a second"""
    a = LE["06_undo"] + 0.1; stand(CO_, t, CX - 0.35, 0.35, 0, "stare" if t < T_im else "shocked", hold={"R": LOW, "L": mir(LOW)}, amp=0.25)
    return CO.Op((CX - 0.1, 3.5, 1.5), (CX - 0.35, 0.3, 1.57), 32, t, 30).push(a, T_lets - 0.1, 0.34)


def s06_go(t):
    """best day of his life"""
    a = T_lets - 0.1; confetti(t, a - 2, CP.x, 0); jmp = 0.28 * abs(math.sin(math.pi * (t - a) / 0.5)); up = {"R": CHEER, "L": mir(CHEER)}
    stand(CO_, t, CP.x, 0.5, 0, "hyped", hold=up, z=jmp); j2 = 0.25 * abs(math.sin(math.pi * (t - a + 0.2) / 0.5)); stand(PL, t + 1, CP.x - 1.4, -0.5, 10, "hyped", hold=up, z=j2); stand(WR, t + 2, CP.x + 1.3, -0.5, -10, "hyped", hold=up, z=j2)
    for g, k in (("R", 0), ("L", 1)): RF[k].location = MV.hand(CO_, g) + V(0, 0.03, 0.1); RF[k].rotation_euler = (math.pi / 2, 0, 0)
    c = CO.Op((SX + 0.3, 5.0, 0.9), (SX, 0, 1.75), 27, t, 31).push(a, T_go, 0.16)
    return c.streamer(a + 0.05, DUR, 0.8).punch(W("06_coach", "fucking"), 1.1, 0.14)


SHOTS_ = [("s00_hook", None, s00_hook), ("s00_never", W("00_hook", "if", 1) - E_, s00_never), ("s01_drop", L["01_catch"] - E_, s01_drop), ("s01_coach", L["01_coach"] - E_, s01_coach), ("s01_ref", L["01_ref"] - E_, s01_ref), ("s01_catch", T_catch - 0.1, s01_catch),
          ("s02_win", L["02_ticket"] - E_, s02_win), ("s02_truck", T_truck - 0.1, s02_truck), ("s02_coach", L["02_coach"] - E_, s02_coach), ("s02_ref", L["02_ref"] - E_, s02_ref),
          ("s03_drunk", L["03_div"] - E_, s03_drunk), ("s03_court", T_ct - 0.1, s03_court), ("s03_ref", L["03_ref"] - E_, s03_ref), ("s03_kicker", T_kik - 0.75, s03_kicker), ("s03_bad", T_but - 0.1, s03_bad), ("s03_still", W("03_ref", "you're") - 0.08, s03_still), ("s03_no", LE["03_ref"] + 0.1, s03_no),
          ("s04_fire", L["04_fire"] - E_, s04_fire), ("s04_ref", L["04_ref"] - E_, s04_ref), ("s04_sucks", T_sucks - 0.25, s04_sucks), ("s04_sunday", T_butS - 0.1, s04_sunday),
          ("s05_opp", L["05_other"] - E_, s05_opp), ("s05_sock", T_sock - 0.1, s05_sock), ("s05_chal", L["05_opp"] - E_, s05_chal), ("s05_toe", LE["05_opp"] + 0.12, s05_toe), ("s05_ref", T_incq - 0.1, s05_ref),
          ("s06_ticket", L["06_undo"] - E_, s06_ticket), ("s06_fired", T_hes1 - 0.1, s06_fired), ("s06_div", T_hes2 - 0.1, s06_div), ("s06_im", LE["06_undo"] + 0.1, s06_im), ("s06_go", T_lets - 0.1, s06_go)]


def shot(fn):
    def f(t):
        reset(t); c = fn(t); WD.settle(); c.shoot()
    return f


_st = [0.0 if q is None else q for n, q, f in SHOTS_]
assert all(y > x for x, y in zip(_st, _st[1:])), [(n, round(q, 2)) for (n, _, _), q in zip(SHOTS_, _st)]
SHOTS = [(n, _st[i], _st[i + 1] if i + 1 < len(_st) else DUR, shot(f), False) for i, (n, q, f) in enumerate(SHOTS_)]
json.dump([[n, x, y] for n, x, y, f, q in SHOTS], open(os.path.join(HERE, "shots.json"), "w"))
json.dump(dict(whips=[], title=L["01_catch"] - E_, never=T_never, inc=T_inc + 0.12, c1=T_c1 + 0.12, catch=T_catch, truck=T_truck - 0.1, tkt=T_tkt, hit2=T_shit + 0.27, no=T_no, court=T_ct - 0.1, hit3=T_div + 0.3, she=T_she, kik=T_kik, bad=W("03_ref", "bad"), still=T_still, noo=T_noo, fires=T_fires, hit4=T_flag + 0.25, sucks=T_sucks, nf=T_nf, sock=T_sock, first=T_first, out=T_out, incq=T_incq, none=T_none,
               back=T_back, fired=T_fired, dv=T_dv, im=T_im, lets=T_lets, go=T_go), open(os.path.join(HERE, "marks.json"), "w"))
LEAD = {"s00_hook": [CO_], "s00_never": [REF, PL], "s01_drop": [WR], "s01_coach": [CO_], "s01_ref": [REF], "s01_catch": [WR], "s02_win": [CO_], "s02_coach": [CO_], "s02_ref": [REF], "s03_drunk": [CO_], "s03_ref": [REF], "s03_kicker": [WIFE, KIK], "s03_bad": [REF], "s03_still": [CO_, WIFE], "s03_no": [CO_], "s04_fire": [OWN], "s04_ref": [REF], "s04_sucks": [CO_], "s04_sunday": [REF, CO_],
        "s05_opp": [OPP], "s05_chal": [OPP], "s05_ref": [REF], "s06_ticket": [CO_], "s06_fired": [OWN, CO_], "s06_div": [CO_, WIFE, KIK], "s06_im": [CO_], "s06_go": [CO_]}
WALLS = [(V(TX, TY, 0.75), V(2.5, 0.9, 0.25)), (V(TX + 0.35, TY, 1.5), V(0.75, 0.85, 0.5)), (V(CX, -1.3, 0.65), V(1.35, 0.45, 0.62)), (V(OX + 1.5, -1.75, 0.45), V(1.5, 0.45, 0.44)), (V(MX, -0.5, 0.7), V(0.15, 0.12, 0.7))]

if __name__ == "__main__":
    if "audit" in sys.argv: MV.audit(SHOTS, PEOPLE, WALLS, allow=("s02_ref: ref",))
    if "faces" in sys.argv: MV.faces(SHOTS, LEAD)
    if not {"audit", "faces"} & set(sys.argv): run(SHOTS, DUR)
