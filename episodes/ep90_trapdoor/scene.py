"""Ep90: What if a coach got fired the second he fucked up? Bad call, trapdoor, and whoever stands closest gets the job."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit")); sys.path.insert(0, KIT)
WORLD_CFG = dict(set="field"); TAIL = 1.15
exec(compile(open(os.path.join(KIT, "scene_base.py")).read(), "scene_base.py", "exec"))
import bowl
HOM, AWY, NAVY = (0.8, 0.1, 0.16), (0.95, 0.75, 0.15), (0.08, 0.09, 0.2)
bowl.build(home=HOM, trim=WHT_, away=AWY, dark=NAVY, seed=90, wall=(0.28, 0.05, 0.09)); BALL = make_football(); PROPS.append(BALL)
X0, Y0 = HW + 2.4, 0.0                                      # the coach's box, with a door in it
b = STR.Batch("box"); YL = M("yline", (1.0, 0.82, 0.1))
b.box((2.0, 2.0, 0.02), (X0, Y0, 0.012), INK)
for e in (-1, 1): b.box((2.3, 0.14, 0.03), (X0, Y0 + e * 1.07, 0.02), YL); b.box((0.14, 2.3, 0.03), (X0 + e * 1.07, Y0, 0.02), YL)
b.box((7.0, 0.5, 0.5), (X0 + 0.5, -4.6, 0.25), STEEL); b.box((7.0, 0.12, 0.6), (X0 + 0.5, -4.85, 0.75), M("benchr", HOM)); b.done()
DOORS = []
for e in (-1, 1):
    q = STR.Batch(f"door{e}"); q.box((1.0, 2.0, 0.04), (-e * 0.5, 0, 0), M("door", (0.16, 0.46, 0.18)))
    for k in range(3): q.box((0.1, 1.9, 0.045), (-e * (0.2 + 0.3 * k), 0, 0.001), M("doorl", (0.12, 0.38, 0.14)))
    o = q.done(); o.location = (X0 + e * 1.0, Y0, 0.035); DOORS.append((o, e))


def door(u):
    """0 shut, 1 swung down into the hole"""
    for o, e in DOORS: o.rotation_euler = (0, e * math.radians(-88) * u, 0)


RK = kit(HOM, WHT_, (0.75, 0.68, 0.55)); PL_ = kit(HOM, WHT_, WHT_, sl=False)
COA = BG("coach", 1.78, RK, dict(skin=(0.95, 0.68, 0.56), hair=(0.55, 0.52, 0.5), hair_style="buzz", build=1.5, visor=HOM)); ST.headset(COA)
OC = BG("oc", 1.7, RK, dict(skin=SK[2], hair=(0.1, 0.07, 0.05), hair_style="short", build=0.95)); ST.headset(OC)
PIC = BG("pickle", 1.9, kit((0.35, 0.62, 0.12), (0.35, 0.62, 0.12), (0.35, 0.62, 0.12), (1.0, 0.85, 0.1)), dict(skin=(0.35, 0.62, 0.12), hair=(0.35, 0.62, 0.12), hair_style="buzz", build=1.25))
HD = BG("hotdog", 1.82, kit(WHT_, (0.9, 0.15, 0.1), (0.15, 0.15, 0.2)), dict(skin=SK[5], hair=(0.12, 0.08, 0.05), hair_style="short", build=1.2, beard=(0.12, 0.08, 0.05)))
TALL = BG("tall", 2.65, PL_, dict(skin=SK[0], hair=(0.05, 0.04, 0.04), hair_style="flat", build=0.85)); QB = BG("qb", 1.86, PL_, dict(skin=SK[1], hair=(0.5, 0.3, 0.1), hair_style="short", build=1.0))
T1 = BG("t1", 1.92, PL_, dict(skin=SK[3], hair=(0.05, 0.04, 0.04), hair_style="buzz", build=1.35)); D1 = BG("d1", 1.84, kit(AWY, NAVY, NAVY, sl=False), dict(skin=SK[4], hair=(0.7, 0.5, 0.2), hair_style="short", build=1.1)); D2 = BG("d2", 1.86, kit(AWY, NAVY, NAVY, sl=False), dict(skin=SK[0], hair=(0.05, 0.04, 0.04), hair_style="buzz", build=1.1))
OWN = BG("owner", 1.74, kit((0.13, 0.13, 0.18), GOLD, (0.13, 0.13, 0.18), BLK), dict(skin=(0.95, 0.7, 0.6), hair=(0.92, 0.92, 0.9), hair_style="short", build=1.4)); WD.settle()
# pickle suit: one fat body over the torso, bumps, a cap with a stem, and his face in the hole
PG, PD = M("pk", (0.35, 0.62, 0.12)), M("pkd", (0.24, 0.48, 0.07)); s = PIC.s; rr = random.Random(9); q = STR.Batch("suit")
for z, r in ((-0.16, 0.25), (-0.02, 0.33), (0.16, 0.36), (0.34, 0.36), (0.48, 0.32)): q.cyl(r * s, 0.2 * s, (0, 0, z * s), PG, seg=12)
for k in range(26):
    a_ = rr.uniform(0, 6.28); z = rr.uniform(-0.1, 0.48); q.ico(0.045, (0.355 * s * math.cos(a_), 0.355 * s * math.sin(a_), z * s), PD)
wear(q.done(), PIC.torso); q = STR.Batch("pcap"); q.cyl(0.29 * s, 0.2 * s, (0, -0.03, 0.66 * s), PG, seg=12, r2=0.2 * s); q.cyl(0.2 * s, 0.12 * s, (0, -0.03, 0.82 * s), PG, seg=12, r2=0.08 * s); q.cyl(0.03, 0.2, (0.02, -0.03, 0.95 * s), PD, seg=6)
for e in (-1, 1): q.ico(0.05, (e * 0.17 * s, 0.2 * s, 0.62 * s), PD)
wear(q.done(), PIC.neck)
s = HD.s; q = STR.Batch("hhat"); q.box((0.44 * s, 0.34 * s, 0.13 * s), (0, 0, 0.68 * s), WHT); q.box((0.46 * s, 0.36 * s, 0.04 * s), (0, 0, 0.64 * s), REDM); wear(q.done(), HD.neck)
d = 0.14 * s * 1.2 ** 1.2; q = STR.Batch("hstr")
for k in range(4): q.box((0.045 * s, 0.02, 0.44 * s), ((k - 1.5) * 0.1 * s, d + 0.006, 0.25 * s), REDM)
wear(q.done(), HD.torso); HSET = ST.headset(HD)
s = OWN.s; d = 0.14 * s * 1.4 ** 1.2; q = STR.Batch("tux"); q.box((0.16 * s, 0.03, 0.4 * s), (0, d, 0.28 * s), WHT); q.box((0.06 * s, 0.035, 0.34 * s), (0, d + 0.012, 0.27 * s), REDM); wear(q.done(), OWN.torso); OSET = ST.headset(OWN)
q = STR.Batch("tray"); BUN, DOG_ = M("bun", (0.9, 0.62, 0.3)), M("dog", (0.75, 0.22, 0.1)); q.box((0.86, 0.46, 0.06), (0, 0, 0), REDM); q.box((0.86, 0.03, 0.14), (0, 0.22, 0.05), REDM)
for k in range(4): q.box((0.15, 0.34, 0.09), (-0.3 + 0.2 * k, 0, 0.08), BUN); q.cyl(0.045, 0.4, (-0.3 + 0.2 * k, 0, 0.14), DOG_, seg=7, rot=(math.pi / 2, 0, 0)); q.box((0.02, 0.3, 0.02), (-0.3 + 0.2 * k, 0, 0.187), YL)
TRY = prop(q); q = STR.Batch("dogfly"); q.box((0.15, 0.34, 0.09), (0, 0, 0), BUN); q.cyl(0.045, 0.4, (0, 0, 0.06), DOG_, seg=7, rot=(math.pi / 2, 0, 0)); FLYD = prop(q)
q = STR.Batch("hs"); q.box((0.5, 0.05, 0.04), (0, 0, 0.3), INK)
for e in (-1, 1): q.box((0.06, 0.14, 0.16), (e * 0.24, 0, 0), INK); q.box((0.03, 0.05, 0.3), (e * 0.245, 0, 0.16), INK)
HSP = prop(q); CONF = confetti_kit((M("hm", HOM), WHT, GOLDM))

T_bad, T_trap, T_close, T_job = W("00_hook", "bad"), W("00_hook", "trapdoor"), W("00_hook", "closest"), W("00_hook", "job"); T_run = W("01_coach", "run"); T_bye = L["01_bye"]; T_head, T_punt = W("02_oc", "head"), W("02_oc", "punt"); T_down = W("02_n", "down")
T_masc, T_pick, T_says, T_best, T_cart = W("03_mascot", "mascot"), W("03_mascot", "pickle"), W("03_mascot", "says"), W("03_mascot", "best"), W("03_cart", "cartwheel"); T_hot, T_throw, T_tg, T_td = W("04_dog", "hot"), W("04_hd", "throw"), W("04_hd", "tall"), W("04_td", "touchdown")
T_sev, T_one, T_dent, T_dd, T_get, T_out = W("04_n", "seventy"), W("04_n", "one"), W("05_hd", "dental"), W("05_own", "dental"), W("05_own", "get"), W("05_own", "out"); T_but, T_clo, T_uh, T_4, T_r2, T_it = W("06_n", "but"), W("06_n", "closest"), W("06_own", "uh"), W("06_own", "fourth"), W("06_own", "run"), W("06_own", "it")
PHONEY = {"R": LOW, "L": mir(((0.25, 0.3, -0.9), (-0.55, 0.35, 0.75)))}; SERVE = {"R": ((0.2, 0.4, -0.9), (-0.05, 0.98, 0.1)), "L": mir(((0.2, 0.4, -0.9), (-0.05, 0.98, 0.1)))}


def on_reset(t): door(0); HSET.hide_render = OSET.hide_render = True


def drop(g, t, t0, x=X0, y=Y0, f=0, ex="shocked"):
    """the floor goes, he hangs there for a breath, then he goes"""
    u = t - t0; door(CO.ramp(t, t0, t0 + 0.07)); w = max(0.0, u - 0.16); z = -0.5 * 15 * w * w; g.set_face(ex)
    if z > -3.2: MC.act(g, MC.IDLE, t * (1 if u < 0.16 else 4), x, y, f, airborne=True, hold=CHEER2 if u > 0.1 else DOWN, amp=0.3); g.root.location.z = z


def s_hook(t, a, b):
    stand(COA, t, X0, Y0, 0, "stern", hold={"R": POINT, "L": mir(LOW)}, amp=0.5); stand(OC, t + 1, X0 - 1.75, -0.35, 12, "neutral", hold=DOWN, amp=0.4)
    return CO.Op((X0 - 0.2, 5.2, 1.35), (X0 - 0.45, 0, 1.45), 30, t, 1).push(0, W("00_hook", "fired"), 0.14).punch(W("00_hook", "fucked"), 1.12, 0.18)


def s_trap(t, a, b):
    """the rule, demonstrated"""
    ex = "shocked" if t > T_bad + 0.2 else "stern"
    if t < T_trap - 0.05: stand(COA, t, X0, Y0, 0, ex, hold=DOWN, amp=0.4)
    else: drop(COA, t, T_trap - 0.05)
    stand(OC, t + 1, X0 - 1.75, -0.35, 12 if t < T_trap else 40, "neutral" if t < T_trap else "shocked", hold=DOWN, amp=0.4)
    return CO.Op((X0 + 0.5, 4.6, 2.5), (X0 - 0.45, 0, 1.0), 30, t, 2).push(a, T_trap, 0.08).jolt(T_trap, 1.3)


def s_close(t, a, b):
    """everybody takes one step back. He does not"""
    u = CO.ramp(t, T_close - 0.25, T_close + 0.1); door(1); stand(T1, t, X0 + 1.9, -0.9 - 0.8 * u, -20, "scared", hold=DOWN, amp=0.3); stand(QB, t + 1, X0 + 0.2, -1.6 - 0.7 * u, 0, "scared", hold=DOWN, amp=0.3); stand(OC, t, X0 - 1.6, -0.15, 15, "neutral" if t < T_close else ("scared" if t < T_job else "hyped"), hold=DOWN, amp=0.3)
    return CO.Op((X0 - 0.2, 5.6, 1.6), (X0 - 0.1, -0.4, 1.35), 28, t, 3).push(a, T_close, 0.1).refocus(T_close, T_job, (X0 - 1.35, -0.2, 1.4), lens=34)


def s_coach(t, a, b):
    stand(COA, t, X0, Y0, 6, "smug", hold=PHONEY, amp=0.45); return CO.Op((X0 + 0.4, 3.7, 1.35), (X0, Y0, 1.5), 31, t, 4).push(a, T_run, 0.16).punch(T_run, 1.12, 0.14)


def s_bye(t, a, b):
    if t < T_bye: stand(COA, t, X0, Y0, 0, "smug", hold=PHONEY, amp=0.4)
    else: drop(COA, t, T_bye - 0.02)
    stand(OC, t, X0 - 1.75, -0.35, 15, "shocked" if t > T_bye + 0.1 else "neutral", hold=DOWN, amp=0.3); return CO.Op((X0 - 0.3, 5.0, 1.5), (X0 - 0.4, 0, 1.15), 29, t, 5).jolt(T_bye, 1.3)


def s_oc(t, a, b):
    """best day of his life, lasts four seconds"""
    u = CO.ramp(t, T_punt - 0.15, T_punt + 0.05); stand(OC, t, X0, Y0, 0, "hyped", amp=0.55, hold={"R": mix(CHEER, POINT, u), "L": mir(mix(CHEER, LOW, u))}); return CO.Op((X0 + 0.3, 4.2, 1.2), (X0, 0, 1.45), 30, t, 6).push(a, T_head, 0.16).punch(T_punt, 1.14, 0.14)


def s_first(t, a, b):
    if t < T_down + 0.05: stand(OC, t, X0, Y0, 0, "hyped" if t < T_down - 0.35 else "stare", hold={"R": POINT, "L": mir(LOW)} if t < T_down - 0.35 else DOWN, amp=0.3)
    else: drop(OC, t, T_down + 0.05, ex="scared")
    return CO.Op((X0 - 0.2, 4.7, 1.45), (X0, 0, 1.25), 30, t, 7).push(a, T_down, 0.14).jolt(T_down + 0.05, 1.3)


def s_next(t, a, b):
    """reveal from the shoes up"""
    stand(PIC, t, X0, Y0, 0, "stare", hold=DOWN, amp=0.25); return CO.Op((X0 + 0.3, 3.9, 0.55), (X0, 0, 0.3), 31, t, 8).refocus(a + 0.3, T_pick - 0.1, (X0, 0, 1.45), pos=(X0 + 0.2, 4.1, 1.4)).punch(T_pick, 1.14, 0.14)


def s_nothing(t, a, b):
    stand(PIC, t * 0.5, X0, Y0, 0, "stare", hold=DOWN, amp=0.15); stand(QB, t, X0 - 1.6, -0.2, 40, "neutral", hold=DOWN, amp=0.3); stand(T1, t + 1, X0 + 1.65, -0.3, -40, "bored", MC.ARMS, 1.0)
    return CO.Op((X0, 5.9, 1.45), (X0, 0, 1.45), 30, t, 9).push(a, b, 0.24)


def s_best(t, a, b):
    """they carry him. He still has not blinked"""
    CONF(t, a - 2, X0, 0); stand(PIC, t, X0, Y0, 0, "stare", hold=DOWN, amp=0.15); stand(QB, t, X0 - 1.45, -0.3, 12, "hyped", hold=CHEER2, amp=0.5); stand(T1, t + 1, X0 + 1.5, -0.3, -12, "hyped", hold=CHEER2, amp=0.5)
    return CO.Op((X0 + 0.2, 4.9, 0.85), (X0, 0, 1.5), 28, t, 10).push(a, b, 0.16).punch(W("03_mascot", "fucking"), 1.08, 0.16)


def s_cart(t, a, b):
    t1 = T_cart - 0.35; d_ = 0.62; u = clamp((t - t1) / d_)
    if u <= 0: stand(PIC, t, X0 + 1.7, Y0, 0, "stare", amp=0.3, hold=mixh(DOWN, CHEER2, CO.ramp(t, t1 - 0.4, t1 - 0.05)))
    elif u < 1:
        PIC.set_face("stare"); MC.act(PIC, MC.IDLE, 0, X0, Y0, 0, airborne=True, hold=CHEER2, amp=0.0); h = 1.02 * PIC.s; an = -2 * math.pi * CO.ease(u) if hasattr(CO, "ease") else -2 * math.pi * u
        cx = X0 + 1.7 - 1.7 * u; cz = h + 0.12 * math.sin(math.pi * u); PIC.root.location = (cx - h * math.sin(an), Y0, cz - h * math.cos(an)); PIC.root.rotation_mode = "XYZ"; PIC.root.rotation_euler = (0, an, 0)
    else: drop(PIC, t, t1 + d_, ex="stare")
    return CO.Op((X0 + 0.6, 5.6, 1.5), (X0 + 0.55, 0, 1.25), 28, t, 11).push(a, t1, 0.08).jolt(t1 + d_, 1.3)


def mixh(p, q, u): return {k: mix(p[k], q[k], u) for k in p}


def tray(g, dz=0.05): TRY.location = MV.mid(g) + V(0, 0.08, dz); TRY.rotation_euler = (0, 0, g.root.rotation_euler[2])


def s_dog(t, a, b):
    """he only came down here to sell lunch"""
    HSET.hide_render = t < T_hot; stand(HD, t, X0, Y0, 0, "stare" if t < T_hot else "shocked", hold=SERVE, amp=0.35); tray(HD); hp = HD.neck.matrix_world @ V(0, 0, 0.36 * HD.s)
    if t < T_hot: HSP.location = hp + V(0, 0, 2.2 * clamp((T_hot - t) / 0.35)); HSP.hide_render = t < T_hot - 0.35
    return CO.Op((X0 - 0.35, 4.1, 1.4), (X0, 0, 1.55), 30, t, 12).push(a, b, 0.14).punch(T_hot, 1.1, 0.14)


def s_tall(t, a, b):
    HSET.hide_render = False; stand(HD, t, X0, Y0, 10, "bored", hold=SERVE, amp=0.3); tray(HD); return CO.Op((X0 + 0.45, 3.4, 1.5), (X0, 0, 1.58), 32, t, 13).push(a, T_tg, 0.16).punch(T_tg, 1.1, 0.16)


EZY = GL + 4


def s_td(t, a, b):
    """he does not even jump"""
    c0 = a + 0.42; stand(TALL, t, 0, EZY, 0, "bored", hold={"R": mix(LOW, CHEER, CO.ramp(t, a, a + 0.25)), "L": mir(LOW)}, amp=0.3); j = 0.35 * max(0, math.sin(math.pi * clamp((t - a - 0.1) / 0.6))); stand(D1, t, 0.95, EZY + 0.35, -20, "determined", hold=CHEER2, z=j, amp=0.4); stand(D2, t + 1, -0.95, EZY + 0.3, 20, "determined", hold=CHEER2, z=j, amp=0.4); h = MV.hand(TALL, "R") + V(0, 0.05, 0.14)
    u = clamp((t - a) / (c0 - a)); BALL.location = V(4.5, EZY + 5, 4.2).lerp(h, u) + V(0, 0, 1.2 * u * (1 - u)); BALL.rotation_euler = (0.2, 20 * t * (u < 1), 0.7)
    if t > c0: CONF(t, a - 2, 0, EZY)
    return CO.Op((-0.5, EZY + 6.0, 1.0), (0, EZY, 1.75), 28, t, 14).jolt(c0, 0.9).push(c0, b, 0.12)


def s_again(t, a, b):
    HSET.hide_render = False; stand(HD, t, X0, Y0, -8, "bored", amp=0.3, hold={"R": ((0.3, 0.6, -0.5), (-0.5, 0.35, 0.75)), "L": SERVE["L"]}); FLYD.location = MV.hand(HD, "R") + V(-0.02, 0.06, 0.06); FLYD.rotation_euler = (0, 0, 0.3)
    return CO.Op((X0 - 0.5, 3.3, 1.5), (X0, 0, 1.55), 32, t, 15).push(a, b, 0.14).punch(W("04_hd2", "again"), 1.08, 0.16)


def s_seventy(t, a, b):
    """the same play, six more times"""
    p = 0.36; k = int((t - a) / p); u = ((t - a) % p) / p; stand(TALL, t, 0, EZY, 0, "bored", hold={"R": CHEER, "L": mir(LOW)}, amp=0.2); h = MV.hand(TALL, "R") + V(0, 0.05, 0.14); BALL.location = V(4.5 if k % 2 else -4.5, EZY + 5, 4.2).lerp(h, min(1, u * 1.6)); BALL.rotation_euler = (0.2, 20 * t, 0.7)
    D1.set_face("flop"); D2.set_face("flop"); lie(D1, "Death01", 0.95, 1.5, EZY - 0.3, 90); lie(D2, "Hit_Knockback", 0.95, -1.5, EZY - 0.3, -90); CONF(t, a - 2, 0, EZY)
    return CO.Op((0.5, EZY + 5.6, 0.9), (0, EZY, 1.6), 28, t, 16).push(a, b, 0.14).punch(T_one, 1.08, 0.16)


OX = X0 - 1.85


def s_dental(t, a, b):
    HSET.hide_render = False; stand(HD, t, X0, Y0, -48, "hyped", hold=SERVE, amp=0.35); tray(HD); stand(OWN, t + 1, OX, 0.25, 50, "smug", hold=DOWN, amp=0.35); return CO.Op((X0 - 0.75, 4.9, 1.5), (X0 - 0.9, 0.1, 1.5), 29, t, 17).push(a, T_dent, 0.12)


def s_own(t, a, b):
    stand(OWN, t, OX, 0.25, 24, "shocked" if t < T_dd + 0.3 else "stern", hold={"R": mix(LOW, POINT, CO.ramp(t, T_get - 0.15, T_get)), "L": mir(LOW)}, amp=0.5); return CO.Op((OX + 0.5, 3.3, 1.4), (OX, 0.25, 1.52), 32, t, 18).push(a, T_dd, 0.12).punch(T_dd, 1.12, 0.14).punch(T_get, 1.1, 0.14)


def s_out(t, a, b):
    HSET.hide_render = False; t0 = T_out - 0.1
    if t < t0: stand(HD, t, X0, Y0, -20, "sad", hold=SERVE, amp=0.3); tray(HD)
    else: drop(HD, t, t0, f=-10, ex="flop"); u = t - t0; TRY.location = V(X0 + 1.5 * u, 0.5 + 0.5 * u, 1.3 + 1.2 * u - 4.9 * u * u) if u < 0.6 else PARK; TRY.rotation_euler = (1.5 * u, 2.0 * u, 0)
    stand(OWN, t, OX, 0.25, 50, "stern", hold={"R": POINT, "L": mir(LOW)}, amp=0.4); return CO.Op((X0 - 0.7, 5.1, 1.5), (X0 - 0.85, 0, 1.2), 29, t, 19).jolt(t0, 1.4)


def s_look(t, a, b):
    """wide, quiet, one man next to one hole"""
    door(1 - CO.ramp(t, a + 0.5, a + 0.9)); stand(OWN, t, OX, 0.25, 20, "smug" if t < T_clo - 0.1 else "scared", hold=DOWN, amp=0.3)
    for k, (g, x) in enumerate(((T1, X0 + 1.5), (QB, X0 + 0.25), (TALL, X0 - 3.2))): stand(g, t + k, x, -2.6, face_to((x, -2.6), (OX, 0.25)), "stare", hold=DOWN, amp=0.2)
    return CO.Op((X0 - 0.4, 7.2, 1.7), (X0 - 0.9, -0.6, 1.5), 29, t, 20).push(a, T_clo - 0.2, 0.12).refocus(T_clo - 0.25, T_clo + 0.2, (OX, 0.25, 1.5), pos=(OX + 0.3, 3.9, 1.5), lens=31)


def s_uh(t, a, b):
    """the headset finds him"""
    t1 = L["06_own"] - 0.22; OSET.hide_render = t < t1; stand(OWN, t, X0, Y0, 0, "scared" if t < T_4 else "stare", hold=DOWN if t < T_r2 - 0.3 else {"R": mix(LOW, POINT, CO.ramp(t, T_r2 - 0.3, T_r2)), "L": mir(LOW)}, amp=0.35); hp = OWN.neck.matrix_world @ V(0, 0, 0.36 * OWN.s)
    if t < t1: HSP.location = hp + V(0, 0, 2.2 * clamp((t1 - t) / 0.3)); HSP.hide_render = t < t1 - 0.3
    return CO.Op((X0 + 0.15, 4.2, 1.5), (X0, 0, 1.55), 30, t, 21).jolt(t1, 0.6).push(a + 0.4, T_r2, 0.24)


def s_end(t, a, b):
    OSET.hide_render = False; t0 = LE["06_own"] + 0.18
    if t < t0: stand(OWN, t, X0, Y0, 0, "scared", hold={"R": POINT, "L": mir(LOW)}, amp=0.3)
    else: drop(OWN, t, t0)
    for k, (g, x) in enumerate(((T1, X0 + 1.9), (QB, X0 - 1.8))): stand(g, t + k, x, -0.9, -25 if x > X0 else 25, "stare" if t < t0 + 0.5 else "scared", hold=DOWN, amp=0.25)
    return CO.Op((X0, 5.9, 1.6), (X0, -0.2, 1.2), 28, t, 22).push(a, t0, 0.08).jolt(t0, 1.5)


S_ = [("s_hook", 0.0, s_hook), ("s_trap", T_bad - 0.1, s_trap), ("s_close", W("00_hook", "and") - 0.08, s_close), ("s_coach", L["01_coach"] - E_, s_coach), ("s_bye", T_bye - 0.16, s_bye), ("s_oc", L["02_oc"] - E_, s_oc), ("s_first", LE["02_oc"] + 0.1, s_first), ("s_next", L["03_mascot"] - E_ + 0.02, s_next), ("s_nothing", T_says - 0.1, s_nothing), ("s_best", T_best - 0.1, s_best), ("s_cart", LE["03_mascot"] + 0.12, s_cart),
      ("s_dog", L["04_dog"] + 0.02, s_dog), ("s_tall", L["04_hd"] - E_, s_tall), ("s_td", L["04_td"] - E_, s_td), ("s_again", L["04_hd2"] - E_, s_again), ("s_seventy", L["04_n"] - E_, s_seventy), ("s_dental", L["05_hd"] - E_, s_dental), ("s_own", LE["05_hd"] + 0.12, s_own), ("s_out", T_out - 0.35, s_out), ("s_look", L["06_n"] - E_, s_look), ("s_uh", LE["06_n"] + 0.1, s_uh), ("s_end", LE["06_own"] + 0.04, s_end)]
LEAD = dict(s_hook=[COA], s_coach=[COA], s_oc=[OC], s_nothing=[PIC], s_best=[PIC], s_dog=[HD], s_tall=[HD], s_again=[HD], s_own=[OWN], s_dental=[HD, OWN], s_uh=[OWN], s_td=[TALL])
if __name__ == "__main__":
    finish(S_, dict(c1=L["01_coach"] - E_, c2=L["02_oc"] - E_, trap=T_trap - 0.05, close=T_close, job=T_job, d1=T_bye - 0.02, head=T_head, punt=T_punt, d2=T_down + 0.05, masc=T_masc, pick=T_pick, best=T_best, cart=T_cart - 0.35, d3=T_cart + 0.27, hot=T_hot, td=L["04_td"] - E_ + 0.42, sev=T_sev, one=T_one, dent=T_dent, dd=T_dd, d4=T_out - 0.1, but=T_but, clo=T_clo, hs=L["06_own"] - 0.22, r2=T_r2, d5=LE["06_own"] + 0.18), LEAD, on_reset=on_reset, allow=("inside floor", "floor"))
