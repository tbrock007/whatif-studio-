"""Ep91: What if self-checkout had a ref? Get flagged and you work here now. Nobody has ever flagged Grandma."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit")); sys.path.insert(0, KIT)
WORLD_CFG = dict(set="field"); TAIL = 1.0
exec(compile(open(os.path.join(KIT, "scene_base.py")).read(), "scene_base.py", "exec"))
SX = 1500; rr = random.Random(91)
GRNC, LIME, TEAL = (0.1, 0.5, 0.32), (0.55, 0.85, 0.25), (0.1, 0.75, 0.75)
GM, LM, TL, SCR, YL, OR = M("gm", GRNC), M("lm", LIME), M("tl", TEAL), M("scr", (0.07, 0.12, 0.3)), M("yl", (1.0, 0.82, 0.1)), M("orr", (1.0, 0.5, 0.1))
b = ST.room(SX, (0.97, 0.88, 0.66), GRNC, (0.82, 0.84, 0.86), "store", w=18)
b.box((18, 0.08, 0.5), (SX, -2.46, 3.35), GM)
for k in range(-6, 7): b.box((0.03, 14, 0.012), (SX + k * 1.3, 4.2, 0.004), M("til", (0.7, 0.72, 0.75)))
COLS = [M(f"pk{k}", c) for k, c in enumerate(((0.9, 0.2, 0.2), (1.0, 0.75, 0.1), (0.2, 0.55, 0.9), (0.95, 0.45, 0.7), (0.4, 0.75, 0.3)))]
for x0 in (SX - 4.6, SX + 4.4):                               # shelves of made-up groceries
    for z in (0.35, 1.0, 1.65, 2.3):
        b.box((3.4, 0.5, 0.06), (x0, -2.2, z), STEEL)
        for k in range(11):
            h = rr.uniform(0.25, 0.48); b.box((0.24, 0.3, h), (x0 - 1.5 + 0.3 * k, -2.15, z + 0.03 + h / 2), rr.choice(COLS))
    for e in (-1, 1): b.box((0.06, 0.5, 2.6), (x0 + e * 1.72, -2.2, 1.3), STEEL)
KX = SX + 0.95                                               # the machine: screen pole on its left, bagging scale on its right
b.box((1.0, 0.85, 0.9), (KX, 0.0, 0.45), WHT); b.box((1.02, 0.87, 0.14), (KX, 0.0, 0.1), GM); b.box((0.6, 0.5, 0.02), (KX, 0.05, 0.91), INK)
b.box((0.16, 0.16, 0.5), (KX + 0.05, -0.34, 1.15), STEEL); b.box((0.86, 0.12, 0.62), (KX + 0.05, -0.34, 1.62), INK); b.box((0.07, 0.07, 1.5), (KX + 0.44, -0.4, 1.65), STEEL)
BAGX = KX - 1.05; b.box((0.95, 0.85, 0.62), (BAGX, 0.0, 0.31), STEEL); b.box((0.85, 0.75, 0.03), (BAGX, 0.0, 0.64), INK); b.done()
label("SELF CHECKOUT", 0.34, WHT, None, (SX, -2.38, 3.35)); label("DAYS SINCE LAST THEFT: 0", 0.17, REDM, None, (SX, -2.44, 2.85))
SL = (KX + 0.05, -0.27, 1.62)


def screen(name, rows, m):
    q = STR.Batch(name); q.box((0.78, 0.02, 0.54), (0, 0, 0), m); o = prop(q)
    for txt, z, sz in rows: label(txt, sz, WHT, o, (0, 0.02, z))
    return o


SCO = [screen("s_ok", (("WELCOME", 0.02, 0.13), ("THIEF", -0.17, 0.09)), TL), screen("s_err", (("UNEXPECTED", 0.06, 0.1), ("ITEM", -0.1, 0.15)), REDM), screen("s_wait", (("PLEASE", 0.05, 0.13), ("WAIT", -0.13, 0.15)), OR), screen("s_ref", (("UNEXPECTED", 0.06, 0.1), ("REF", -0.12, 0.17)), REDM), screen("s_dot", (("...", 0.0, 0.25),), SCR)]
q = STR.Batch("lampg"); q.cyl(0.11, 0.24, (0, 0, 0), M("lg", (0.2, 0.9, 0.3)), seg=10); LG = prop(q); q = STR.Batch("lampr"); q.cyl(0.13, 0.28, (0, 0, 0), M("lr", (1.0, 0.1, 0.1)), seg=10); LR = prop(q)

VEST = lambda: kit((0.1, 0.5, 0.32), LIME, (0.15, 0.15, 0.2))
GUYL = dict(skin=SK[1], hair=(0.3, 0.18, 0.08), hair_style="short", build=0.9); DADL = dict(skin=SK[4], hair=(0.4, 0.3, 0.22), hair_style="buzz", build=1.45, beard=(0.4, 0.3, 0.22)); REFL = dict(skin=SK[2], hair=BLK, hair_style="short", build=1.05, visor=BLK)
GUY = BG("guy", 1.76, kit((0.95, 0.5, 0.15), WHT_, (0.3, 0.36, 0.5)), GUYL); DAD = BG("dad", 1.84, kit((0.35, 0.55, 0.85), WHT_, (0.72, 0.64, 0.45)), DADL); REF = BG("ref", 1.82, kit(WHT_, WHT_, BLK, BLK), REFL); ST.stripes(REF)
GUYV, DADV, REFV = BG("guyv", 1.76, VEST(), GUYL), BG("dadv", 1.84, VEST(), DADL), BG("refv", 1.82, kit(WHT_, WHT_, BLK, BLK), REFL); ST.stripes(REFV)
GK = kit((0.55, 0.25, 0.6), (0.9, 0.75, 0.9), (0.55, 0.25, 0.6), (0.9, 0.9, 0.9)); GRAN = BG("gran", 1.56, GK, dict(skin=(0.96, 0.8, 0.72), hair=(0.88, 0.88, 0.92), hair_style="short", build=1.1, shades=None) if False else dict(skin=(0.96, 0.8, 0.72), hair=(0.88, 0.88, 0.92), hair_style="short", build=1.1))
WD.settle(); HATM = M("hairg", (0.88, 0.88, 0.92)); s = GRAN.s
q = STR.Batch("bun"); q.ico(0.13 * s, (0, -0.06, 0.74 * s), HATM); q.box((0.5 * s, 0.1, 0.34 * s), (0, -0.19 * s, 0.42 * s), HATM); wear(q.done(), GRAN.neck)
q = STR.Batch("specs")
for e in (-1, 1): q.box((0.15 * s, 0.02, 0.018), (e * 0.1 * s, 0.215 * s, 0.45 * s), INK); q.box((0.15 * s, 0.02, 0.018), (e * 0.1 * s, 0.215 * s, 0.33 * s), INK); q.box((0.014, 0.02, 0.13 * s), (e * 0.175 * s, 0.215 * s, 0.39 * s), INK); q.box((0.014, 0.02, 0.13 * s), (e * 0.03 * s, 0.215 * s, 0.39 * s), INK)
wear(q.done(), GRAN.neck)
CT, CTD, LIN = M("coat", (0.62, 0.3, 0.68)), M("coatd", (0.42, 0.17, 0.48)), M("lining", (0.95, 0.8, 0.35))
tw, td = 0.205 * s * 1.1, 0.14 * s * 1.1 ** 1.2
q = STR.Batch("coatb"); q.box((2 * tw + 0.1, 0.06, 0.95 * s), (0, -td - 0.05, 0.02 * s), CT); q.box((2 * tw + 0.12, 0.1, 0.1), (0, -td - 0.04, 0.5 * s), CTD)
for e in (-1, 1): q.box((0.05, 2 * td + 0.06, 0.62 * s), (e * (tw + 0.035), 0, -0.14 * s), CT)
wear(q.done(), GRAN.torso)
q = STR.Batch("coatf"); q.box((2 * tw + 0.1, 0.05, 0.93 * s), (0, td + 0.05, 0.01 * s), CT); q.box((0.03, 0.055, 0.9 * s), (0, td + 0.053, 0.01 * s), CTD)
for k in range(4): q.ico(0.035, (0.06, td + 0.085, (0.34 - 0.2 * k) * s), YL)
SHUTC = wear(q.done(), GRAN.torso)
STK, FAT, BONE = M("stk", (0.72, 0.1, 0.13)), M("fat", (0.98, 0.85, 0.8)), M("bone", (0.97, 0.95, 0.88))


def steak(q, x, y, z, k=1.0): q.box((0.2 * k, 0.05, 0.15 * k), (x, y, z), STK); q.box((0.22 * k, 0.04, 0.035), (x, y, z + 0.085 * k), FAT); q.box((0.03, 0.06, 0.1 * k), (x, y + 0.005, z), BONE)


OPENC = []                                                   # the coat held open: two lined panels full of steak
for e in (-1, 1):
    q = STR.Batch(f"coato{e}"); q.box((0.62, 0.04, 1.0 * s), (e * 0.31, -0.03, 0), CT); q.box((0.56, 0.03, 0.94 * s), (e * 0.31, 0.0, 0), LIN)
    for r in range(3):
        for c in range(2): steak(q, e * (0.17 + 0.27 * c), 0.035, (0.31 - 0.3 * r) * s, 1.0)
    OPENC.append((wear(q.done(), GRAN.torso, (e * (tw + 0.02), td + 0.02, 0.0)), e))
# hand props
AV = prop((lambda q: (q.ico(0.075, (0, 0, 0), M("avo", (0.16, 0.33, 0.1))), q.ico(0.055, (0, 0, 0.07), M("avo", (0.16, 0.33, 0.1))), q)[-1])(STR.Batch("avo")))
BEER = prop((lambda q: (q.cyl(0.055, 0.2, (0, 0, 0), M("beer", (0.85, 0.65, 0.1)), seg=9), q.cyl(0.057, 0.06, (0, 0, 0), WHT, seg=9), q.cyl(0.045, 0.02, (0, 0, 0.11), STEEL, seg=9), q)[-1])(STR.Batch("beer")))
q = STR.Batch("pile")
for k in range(12): steak(q, -0.26 + 0.17 * (k % 4), 0.02 * (k % 2), 0.1 + 0.15 * (k // 4), 1.0)
PILE = prop(q); q = STR.Batch("card"); q.box((0.46, 0.02, 0.56), (0, 0, 0), M("card", (1.0, 0.55, 0.75))); CARD = prop(q); label("HAPPY", 0.11, WHT, CARD, (0, 0.02, 0.1)); label("BIRTHDAY", 0.08, WHT, CARD, (0, 0.02, -0.04)); label("<3", 0.1, YL, CARD, (0, 0.02, -0.18))
FL = [ST.flag(f"fl{k}") for k in range(3)]; PROPS += FL
q = STR.Batch("dust")
for k in range(5): q.box((0.02, 0.02, 0.3), (0, 0, 0), INK)
PROPS.append(q.done())
q = STR.Batch("bagp"); q.box((0.3, 0.2, 0.42), (0, 0, 0), M("paper", (0.72, 0.52, 0.3))); BAGP = prop(q); q = STR.Batch("bagw"); q.box((0.3, 0.2, 0.36), (0, 0, 0), WHT); q.box((0.3, 0.03, 0.12), (0, 0.06, 0.22), WHT); BAGW = prop(q)
TAGS = {}
for g, nm in ((GUYV, "HI I'M"), (DADV, "HI I'M"), (REFV, "HI I'M")):
    d = 0.14 * g.s * g.build ** 1.2; q = STR.Batch(g.root.name + "tag"); q.box((0.2, 0.015, 0.13), (-0.1 * g.s * g.build, d + 0.01, 0.34 * g.s), REDM); q.box((0.18, 0.018, 0.07), (-0.1 * g.s * g.build, d + 0.012, 0.325 * g.s), WHT)
    if g is REFV:                                            # a green vest over the stripes, open at the front
        w_ = 0.205 * g.s * g.build; q.box((2 * w_ + 0.05, 0.04, 0.5 * g.s), (0, -d - 0.02, 0.24 * g.s), GM)
        for e in (-1, 1): q.box((0.4 * w_ + 0.03, 0.035, 0.5 * g.s), (e * (w_ * 0.84), d + 0.015, 0.24 * g.s), GM); q.box((0.04, 2 * d + 0.06, 0.3 * g.s), (e * (w_ + 0.025), 0, 0.12 * g.s), GM)
    else:
        for e in (-1, 1): q.box((0.05, 0.02, 0.44 * g.s), (e * 0.12 * g.s * g.build, d + 0.004, 0.25 * g.s), LM) if False else None
    wear(q.done(), g.torso)

T_flag, T_work = W("00_hook", "flagged"), W("00_hook", "work"); T_ill, T_rang, T_on = L["01_ref"], W("01_ref", "rang"), W("01_ref", "onion"); T_w1 = W("01_n", "works"); T_beer = W("02_n", "beer"); T_dd = L["02_dad"] + 0.3; T_del = L["02_ref"]; T_w2 = L["02_n2"]
T_gr, T_tw, T_bc, T_wh, T_ca, T_yr, T_mo = W("03_n", "grandma"), W("03_n", "twelve"), W("03_n", "birthday"), W("03_ref", "what's"), W("03_ref", "card"), W("03_gran", "your"), W("03_gran", "mother"); T_und, T_87, T_uref = L["04_n"], W("04_n", "eighty-seven"), W("04_mach", "ref"); T_oh, T_w3 = L["04_n2"], W("04_n2", "works"); T_pap, T_pl, T_ne, T_all, T_coat, T_dumb = L["05_ref"], W("05_ref", "plastic"), W("05_gran", "neither"), W("05_gran", "all"), W("05_gran", "coat"), W("05_gran", "dumbass")
CX = SX - 0.1; CY = 1.1                                     # where shoppers stand: beside the bagging scale, face open to camera
SHOPX = SX - 1.05; REFX = SX + 2.25
HOLDP = {"R": ((0.2, 0.55, -0.75), (-0.05, 0.9, 0.45)), "L": mir(LOW)}; WIDE = {"R": ((0.85, 0.3, -0.25), (0.75, 0.45, 0.3)), "L": mir(((0.85, 0.3, -0.25), (0.75, 0.45, 0.3)))}; HIPS = {"R": ((0.7, -0.2, -0.65), (-0.6, 0.35, -0.5)), "L": mir(((0.7, -0.2, -0.65), (-0.6, 0.35, -0.5)))}; BAGS = {"R": ((0.3, 0.45, -0.8), (0.05, 0.95, 0.3)), "L": mir(((0.3, 0.45, -0.8), (0.05, 0.95, 0.3)))}


def machine(k, red=False, t=0.0):
    SCO[k].location = V(*SL); on = red and (int(t * 7) % 2 == 0); (LR if on else LG).location = V(KX + 0.44, -0.4, 2.5)


def on_reset(t):
    SHUTC.hide_render = False
    for o, e in OPENC: o.hide_render = True


def holdprop(o, g, side="R", dz=0.04): o.location = MV.hand(g, side) + V(0, 0.05, dz)


def staff(t, n, back=True):
    """everybody who got flagged, lined up at the back wall in a vest"""
    for k, g in enumerate((GUYV, DADV)[:n]): stand(g, t + k, SX - 1.35 - 1.0 * k, -1.35, -8, "sad" if k else "stare", hold=DOWN, amp=0.2)


def s_hook(t, a, b):
    machine(0, t=t); stand(GUY, t, SHOPX, 0.75, 20, "neutral", hold=HOLDP, amp=0.4); holdprop(AV, GUY); u = CO.ramp(t, 0.5, 1.0)
    stand(REF, t + 1, KX - 1.02, -0.85, -8, "stern", amp=0.35, hold=DOWN); return CO.Op((SX + 0.1, 5.3, 1.5), (SX + 0.0, 0.2, 1.4), 31, t, 1).push(0, W("00_hook", "ref"), 0.12).refocus(W("00_hook", "ref") - 0.15, W("00_hook", "ref") + 0.2, (KX - 0.95, -0.8, 1.5), lens=36)


def s_flag(t, a, b):
    t0 = T_flag + 0.1; stand(GUY, t, SX - 0.9, 0.9, 12, "neutral" if t < t0 + 0.25 else "shocked", hold=DOWN, amp=0.35); ST.fly(FL[0], t, t0, (SX + 1.6, 2.2, 1.6), (SX - 0.9, 1.5, 0.05), dur=0.3); FL[0].hide_render = t < t0
    machine(1, t > t0, t); return CO.Op((SX - 0.3, 4.9, 1.45), (SX - 0.55, 0.8, 1.35), 30, t, 2).push(a, b, 0.1).jolt(t0 + 0.3, 0.8)


def s_work(t, a, b):
    """same man, new vest"""
    machine(0, t=t); stand(GUYV, t, SX - 0.9, 0.9, -4, "stare", hold=DOWN, amp=0.2); return CO.Op((SX - 0.6, 4.0, 1.4), (SX - 0.85, 0.9, 1.45), 31, t, 3).push(a, b, 0.14).punch(T_work, 1.12, 0.12)


def s_scan(t, a, b):
    machine(1, t > W("01_mach", "unexpected"), t); stand(GUY, t, SHOPX, 0.75, 25, "neutral" if t < W("01_mach", "item") else "scared", hold=HOLDP, amp=0.35); holdprop(AV, GUY); return CO.Op((SX - 0.1, 5.2, 1.5), (SX - 0.15, 0.3, 1.4), 30, t, 4).refocus(W("01_mach", "unexpected") - 0.1, W("01_mach", "unexpected") + 0.25, (KX - 0.1, -0.2, 1.62), pos=(KX - 0.3, 3.3, 1.6), lens=30).refocus(W("01_mach", "bagging") - 0.1, W("01_mach", "bagging") + 0.25, (SHOPX + 0.15, 0.75, 1.45), pos=(SHOPX + 0.4, 4.3, 1.45), lens=31)


def s_ref(t, a, b):
    """up from behind the machine, like he lives there"""
    u = CO.ramp(t, T_ill - 0.3, T_ill - 0.05); machine(1, True, t); REF_z = -1.5 * (1 - u); stand(REF, t, KX - 1.02, -0.85, 0, "shocked" if t < T_rang - 0.2 else "stern", z=REF_z, amp=0.6, hold={"R": mix(CHEER, POINT, CO.ramp(t, T_rang - 0.3, T_rang)), "L": mir(LOW)}); REF.root.location.z = REF_z
    return CO.Op((KX - 0.85, 3.7, 1.5), (KX - 0.8, -0.8, 1.5), 30, t, 5).push(a, T_rang, 0.12).jolt(T_ill, 1.0)


def s_onion(t, a, b):
    machine(1, True, t); t0 = T_on - 0.05; stand(REF, t, SX + 0.0, -0.95, 0, "stern", amp=0.6, hold={"R": ST.pitch(t, t0), "L": mir(LOW)}); return CO.Op((SX + 0.2, 2.9, 1.5), (SX, -0.95, 1.55), 32, t, 6).punch(W("01_ref", "fucking"), 1.1, 0.14)


def s_guy(t, a, b):
    machine(1, True, t); stand(GUY, t, SHOPX, 0.9, -5, "scared", amp=0.5, hold={"R": ((0.2, 0.6, -0.4), (0.0, 0.6, 0.8)), "L": mir(((0.5, 0.4, -0.6), (0.5, 0.7, 0.4)))}); AV.location = MV.hand(GUY, "R") + V(0, 0.05, 0.08); FL[0].location = V(SHOPX + 0.75, 1.5, 0.06); FL[0].hide_render = False
    return CO.Op((SHOPX + 0.3, 4.1, 1.45), (SHOPX, 0.9, 1.45), 32, t, 7).push(a, b, 0.14)


def s_here1(t, a, b):
    machine(0, t=t); stand(GUYV, t, SX - 0.55, 0.9, 0, "stare", hold=DOWN, amp=0.15); return CO.Op((SX - 0.3, 4.3, 1.4), (SX - 0.5, 0.9, 1.4), 30, t, 8).punch(T_w1, 1.14, 0.12)


def s_dad(t, a, b):
    machine(0 if t < T_beer + 0.3 else 2, t=t); staff(t, 1); stand(DAD, t, SHOPX + 0.15, 0.85, 14, "hyped" if t < T_beer else "smug", hold=HOLDP, amp=0.4); holdprop(BEER, DAD, dz=0.07); return CO.Op((SX - 0.3, 5.0, 1.5), (SX - 0.45, 0.4, 1.4), 30, t, 9).push(a, b, 0.1).refocus(T_beer - 0.15, T_beer + 0.1, (SHOPX + 0.1, 0.9, 1.45), pos=(SHOPX + 0.3, 4.0, 1.4), lens=32)


def s_wait(t, a, b):
    machine(2, True, t); stand(DAD, t, SHOPX - 0.05, 0.8, 40, "neutral" if t < a + 0.7 else "stern", hold=HOLDP, amp=0.3); holdprop(BEER, DAD, dz=0.07); return CO.Op((SX - 0.25, 5.3, 1.5), (SX - 0.25, 0.2, 1.45), 31, t, 10).push(a, b, 0.14)


def s_53(t, a, b):
    machine(2, True, t); stand(DAD, t, SHOPX + 0.2, 0.9, -5, "shocked" if t < T_dd + 0.35 else "stern", amp=0.6, hold=WIDE); BEER.location = MV.hand(DAD, "R") + V(0, 0.05, 0.1); return CO.Op((SHOPX + 0.5, 4.0, 1.35), (SHOPX + 0.2, 0.9, 1.5), 32, t, 11).push(a, T_dd, 0.12).punch(T_dd, 1.12, 0.14)


DGAME = {"R": ((0.75, 0.35, 0.1), (-0.95, 0.25, 0.1)), "L": mir(((0.75, 0.35, -0.05), (-0.95, 0.25, -0.05)))}


def s_delay(t, a, b):
    machine(2, True, t); stand(REF, t, SX - 0.3, 0.85, 0, "stern", hold=DGAME, amp=0.35); return CO.Op((SX + 0.0, 3.9, 1.45), (SX - 0.25, 0.85, 1.45), 31, t, 12).jolt(T_del, 0.8).push(a, b, 0.14)


def s_here2(t, a, b):
    machine(0, t=t)
    for g, x, e in ((GUYV, SX - 1.25, "stare"), (DADV, SX - 0.1, "sad")): stand(g, t + x, x, 0.9, 0, e, hold=DOWN, amp=0.15)
    return CO.Op((SX - 0.5, 4.7, 1.4), (SX - 0.65, 0.9, 1.4), 30, t, 13).punch(T_w2, 1.1, 0.12)


def s_gran(t, a, b):
    """the store goes quiet"""
    machine(4, t=t); staff(t, 2); u = clamp((t - a) / (T_gr - 0.15 - a)); x = SX - 2.9 + 2.0 * u
    stand(GRAN, t * (1.0 if u < 1 else 0.6), x, 1.1, 90 - 85 * CO.ramp(t, T_gr - 0.2, T_gr), "smug", MC.WALK if u < 1 else MC.IDLE, 0.8 if u < 1 else 0.25, hold=DOWN); return CO.Op((SX - 0.5, 4.9, 0.9), (SX - 1.0, 0.9, 1.15), 30, t, 14).push(a, T_gr, 0.1).punch(T_gr, 1.14, 0.14)


def s_steaks(t, a, b):
    """twelve steaks, and a card that is doing a lot of work"""
    machine(4, t=t); n = T_bc; PILE.location = V(BAGX, 0.02, 0.66); PILE.scale = (1.15, 1.6, 1.15); u = CO.ramp(t, T_bc - 0.25, T_bc); CARD.scale = (1.5, 1, 1.05); CARD.location = V(BAGX, 0.45, 0.98 + 1.1 * (1 - u)) if t > T_bc - 0.27 else PARK; CARD.rotation_euler = (-0.1, 0, 0)
    stand(GRAN, t, SX - 1.05, 0.7, 12, "smug", hold=DOWN, amp=0.2); return CO.Op((BAGX - 0.25, 4.1, 1.35), (BAGX - 0.35, 0.3, 1.1), 31, t, 15).push(a, b, 0.14)


def pile(): PILE.location = V(BAGX, 0.02, 0.66); PILE.scale = (1.15, 1.6, 1.15); CARD.scale = (1.5, 1, 1.05); CARD.location = V(BAGX, 0.45, 0.98); CARD.rotation_euler = (-0.1, 0, 0)


def s_ask(t, a, b):
    machine(4, t=t); pile(); stand(REF, t, SX + 0.95, 1.15, -28, "stern", hold={"L": mir(LOW), "R": mix(LOW, ((0.1, 0.85, -0.35), (0.2, 0.9, -0.3)), CO.ramp(t, T_wh - 0.1, T_wh + 0.15))}, amp=0.35); stand(GRAN, t, SX - 1.05, 0.75, 35, "smug", hold=DOWN, amp=0.15)
    return CO.Op((SX - 0.15, 5.9, 1.45), (SX - 0.15, 0.5, 1.35), 30, t, 16).refocus(T_wh - 0.2, T_wh + 0.15, (SX + 0.8, 1.1, 1.5), pos=(SX + 0.5, 4.3, 1.45), lens=32).push(T_wh + 0.2, b, 0.1)


def s_mother(t, a, b):
    machine(4, t=t); stand(GRAN, t, SX - 1.05, 0.9, -6, "hyped" if t < T_yr + 0.1 else ("smug" if t < T_mo else "stare"), hold=DOWN, amp=0.2); return CO.Op((SX - 0.95, 3.5, 1.25), (SX - 1.05, 0.9, 1.25), 32, t, 17).push(a, T_mo, 0.24).punch(T_mo, 1.1, 0.14)


def s_undef(t, a, b):
    """they know who she is"""
    machine(3 if t > T_87 + 0.4 else 4, t=t); CONF(t, a - 2, SX - 0.6, 0.7); stand(GRAN, t, SX - 0.6, 1.25, 0, "smug", hold=CHEER2, amp=0.5); stand(GUYV, t, SX - 1.75, 0.55, -12, "hyped", hold=CHEER2, amp=0.5); stand(DADV, t + 1, SX + 0.55, 0.95, 12, "hyped", hold=CHEER2, amp=0.5)
    return CO.Op((SX - 0.7, 5.6, 1.0), (SX - 0.6, 1.0, 1.4), 29, t, 18).push(a, b, 0.05).punch(T_87, 1.08, 0.16)


def s_uref(t, a, b):
    """he is standing on the scale"""
    machine(3, t > T_uref - 0.6, t); ex = "stern" if t < W("04_mach", "ref") else "shocked"; stand(REF, t, BAGX, 0.0, 0, ex, z=0.66, hold=DOWN, amp=0.3); REF.root.location.z += 0
    return CO.Op((SX + 0.55, 5.2, 1.9), (SX + 0.4, 0, 1.75), 30, t, 19).push(a, T_uref, 0.1).refocus(T_uref - 0.1, T_uref + 0.15, (BAGX, 0, 2.05), pos=(BAGX + 0.2, 3.8, 1.9), lens=32)


def s_oh(t, a, b):
    """three in a row now"""
    machine(0, t=t)
    for g, x, e in ((GUYV, SX - 1.55, "smug"), (REFV, SX - 0.5, "sad"), (DADV, SX + 0.6, "smug")): stand(g, t + x, x, 0.95, 0, e, hold=DOWN, amp=0.15)
    return CO.Op((SX - 0.4, 5.5, 1.35), (SX - 0.5, 0.95, 1.4), 30, t, 20).push(a, T_w3, 0.1).refocus(W("04_n2", "he") - 0.1, W("04_n2", "he") + 0.15, (SX - 0.5, 0.95, 1.5), pos=(SX - 0.4, 4.0, 1.4), lens=33)


def s_paper(t, a, b):
    machine(0, t=t); pile(); stand(REFV, t, SX + 0.0, 0.95, -22, "sad", hold=BAGS, amp=0.2); BAGP.location = MV.hand(REFV, "R") + V(0, 0.06, -0.2); BAGW.location = MV.hand(REFV, "L") + V(0, 0.06, -0.24); stand(GRAN, t, SX - 1.2, 1.15, 28, "smug", hold=DOWN, amp=0.15)
    PILE.location = CARD.location = PARK; return CO.Op((SX - 0.45, 4.7, 1.4), (SX - 0.5, 1.0, 1.35), 31, t, 21).push(a, b, 0.14)


OPENH = {"R": ((0.85, 0.3, -0.35), (0.35, 0.3, 0.55)), "L": mir(((0.85, 0.3, -0.35), (0.35, 0.3, 0.55)))}


def s_neither(t, a, b):
    """twelve more"""
    machine(0, t=t); u = CO.ramp(t, T_all - 0.1, T_all + 0.15); op = u > 0.35; SHUTC.hide_render = op
    for o, e in OPENC: o.hide_render = not op; o.rotation_euler = (0, 0, e * 0.9 * (1 - CO.ramp(t, T_all, T_all + 0.2)))
    stand(GRAN, t, SX - 1.0, 1.2, 0, "smug" if t < T_dumb else "hyped", hold=mix2(DOWN, OPENH, u), amp=0.15);
    return CO.Op((SX - 0.8, 4.9, 1.2), (SX - 1.0, 1.1, 0.98), 30, t, 22).push(a, T_all, 0.08).punch(T_coat, 1.07, 0.16).pull(T_dumb, DUR, 0.1)


def mix2(p, q, u): return {k: mix(p[k], q[k], u) for k in p}


CONF = confetti_kit((GM, LM, GOLDM))
S_ = [("s_hook", 0.0, s_hook), ("s_flag", W("00_hook", "get") - 0.1, s_flag), ("s_work", W("00_hook", "and") - 0.05, s_work), ("s_scan", L["01_mach"] - E_, s_scan), ("s_ref", T_ill - 0.35, s_ref), ("s_onion", W("01_ref", "as") - 0.05, s_onion), ("s_guy", L["01_guy"] - E_, s_guy), ("s_here1", L["01_n"] - E_, s_here1), ("s_dad", L["02_n"] - E_, s_dad), ("s_wait", L["02_mach"] - E_, s_wait), ("s_53", L["02_dad"] - E_, s_53), ("s_delay", T_del - E_, s_delay), ("s_here2", T_w2 - E_, s_here2),
      ("s_gran", L["03_n"] - 0.02, s_gran), ("s_steaks", T_tw - 0.1, s_steaks), ("s_ask", L["03_ref"] - E_, s_ask), ("s_mother", LE["03_ref"] + 0.15, s_mother), ("s_undef", T_und - E_, s_undef), ("s_uref", L["04_mach"] - E_, s_uref), ("s_oh", T_oh - E_, s_oh), ("s_paper", T_pap - E_, s_paper), ("s_neither", L["05_gran"] - E_, s_neither)]
LEAD = dict(s_ref=[REF], s_onion=[REF], s_guy=[GUY], s_53=[DAD], s_mother=[GRAN], s_undef=[GRAN], s_delay=[REF], s_neither=[GRAN], s_paper=[REFV], s_here1=[GUYV], s_oh=[REFV])
WALLS = [(V(KX, 0.0, 0.45), V(0.5, 0.42, 0.45)), (V(KX + 0.05, -0.34, 1.62), V(0.43, 0.06, 0.31)), (V(SX - 4.6, -2.2, 1.3), V(1.7, 0.25, 1.3)), (V(SX + 4.4, -2.2, 1.3), V(1.7, 0.25, 1.3))]
if __name__ == "__main__":
    finish(S_, dict(flag=T_flag + 0.1, work=T_work, m1=W("01_mach", "unexpected"), ill=T_ill, throw=T_on - 0.05, w1=T_w1, beer=T_beer, m2=L["02_mach"], dd=T_dd, delay=T_del, w2=T_w2, gran=T_gr, tw=T_tw, card=T_bc, ask=T_wh, mo=T_mo, und=T_und, m3=L["04_mach"], uref=T_uref, oh=T_oh, w3=T_w3, pap=T_pap, all=T_all, coat=T_coat, dumb=T_dumb), LEAD, WALLS, on_reset=on_reset)
