"""Ep88: What if your quarterback failed the booster seat test? The seat is worn like a backpack, so nobody sits."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit")); sys.path.insert(0, KIT)
WORLD_CFG = dict(set="field"); TAIL = 0.45
exec(compile(open(os.path.join(KIT, "scene_base.py")).read(), "scene_base.py", "exec"))
import bowl
HOM, AWY, NAVY = (0.95, 0.42, 0.08), (0.12, 0.35, 0.85), (0.06, 0.1, 0.25)
bowl.build(home=HOM, trim=WHT_, away=AWY, dark=NAVY, seed=88, wall=(0.1, 0.14, 0.3)); BALL = make_football(); PROPS.append(BALL)
TX = 1500                                                  # the test room
b = ST.room(TX, (0.62, 0.84, 0.86), (0.95, 0.42, 0.08), (0.75, 0.76, 0.8), "exam")
b.box((2.3, 0.1, 3.6), (TX, -2.45, 1.8), WHT); FLO = 0.5
for k in range(8): b.box((0.5 if k % 2 else 0.3, 0.05, 0.03), (TX - 0.85, -2.37, 0.5 + 0.35 * k), INK)
b.box((1.7, 0.9, 0.05), (TX, -1.7, 0.03), REDM); b.box((0.12, 0.3, 2.3), (TX, -2.35, 1.4), STEEL)
b.box((1.0, 0.5, 0.9), (TX + 2.3, -2.0, 0.45), STEEL); b.cyl(0.13, 0.35, (TX + 2.15, -2.0, 1.07), M("jar", (0.7, 0.9, 1.0)), seg=8); b.cyl(0.1, 0.25, (TX + 2.5, -2.0, 1.02), REDM, seg=8); b.done()
label("FEET HERE", 0.24, WHT, None, (TX, -1.24, 0.06), (0, 0, math.pi)); label("BOOSTER SEAT TEST", 0.3, INK, None, (TX, -2.38, 3.25))


def booster(g, col, n):
    """car seat worn on the back: shell, head wings, arm rests, harness, big red buckle"""
    s, bd = g.s, g.build; d = 0.14 * s * bd ** 1.2; w = 0.21 * s * bd; C, C2, K = M(f"seat{n}", col), M(f"seatd{n}", tuple(c * 0.6 for c in col)), M("strap", (0.12, 0.12, 0.14))
    q = STR.Batch(g.root.name + "_seat")
    q.box((2 * w + 0.16, 0.12, 1.02 * s), (0, -d - 0.09, 0.38 * s), C); q.box((2 * w + 0.05, 0.06, 0.9 * s), (0, -d - 0.04, 0.38 * s), C2)
    for e in (-1, 1):
        q.box((0.08, 0.3 * s, 0.3 * s), (e * max(w + 0.04, 0.3 * s), -d + 0.02, 0.78 * s), C)                 # head wings
        q.box((0.1, 2 * d + 0.24, 0.12 * s), (e * (w + 0.1), 0.02, -0.08 * s), C)                              # seat rails at the hip
        q.box((0.055, 0.04, 0.4 * s), (e * 0.1 * s * bd, d + 0.025, 0.28 * s), K, ry=e * -0.16)                  # straps
    q.box((2 * w + 0.16, 0.14, 0.1 * s), (0, d + 0.1, -0.1 * s), C); q.box((0.17 * s, 0.07, 0.14 * s), (0, d + 0.05, 0.13 * s), K); q.box((0.1 * s, 0.05, 0.08 * s), (0, d + 0.09, 0.13 * s), REDM)
    return wear(q.done(), g.torso)


H, A = kit(HOM, WHT_, WHT_, sl=False), kit(AWY, WHT_, NAVY, sl=False); PNK, LIM, YLW, SKYB, RDD, VIO = (1.0, 0.35, 0.62), (0.55, 0.85, 0.15), (1.0, 0.82, 0.1), (0.3, 0.75, 1.0), (0.9, 0.15, 0.15), (0.6, 0.3, 0.9)
QK = dict(skin=SK[1], hair=(0.35, 0.18, 0.06), hair_style="short", build=0.95)
QB = BG("qb", 1.42, H, QK); booster(QB, PNK, 0)
DOC = BG("doc", 1.84, kit(WHT_, (0.5, 0.8, 0.85), (0.2, 0.3, 0.35)), dict(skin=SK[5], hair=(0.5, 0.5, 0.52), hair_style="short", build=1.0, beard=(0.5, 0.5, 0.52)))
LB = BG("lb", 2.02, A, dict(skin=SK[3], hair=(0.05, 0.04, 0.04), hair_style="buzz", build=1.5, beard=(0.05, 0.04, 0.04)))
T1 = BG("t1", 1.96, H, dict(skin=SK[0], hair=(0.05, 0.04, 0.04), hair_style="flat", build=1.4)); T2 = BG("t2", 1.94, H, dict(skin=SK[4], hair=(0.8, 0.6, 0.2), hair_style="short", build=1.35))
D1 = BG("d1", 1.9, A, dict(skin=SK[2], hair=(0.1, 0.06, 0.04), hair_style="short", build=1.2)); D2 = BG("d2", 1.95, A, dict(skin=SK[5], hair=(0.05, 0.04, 0.04), hair_style="flat", build=1.3))
COA = BG("coach", 1.76, kit(HOM, WHT_, (0.7, 0.62, 0.48)), dict(skin=(0.95, 0.68, 0.56), hair=(0.8, 0.8, 0.8), hair_style="buzz", build=1.45, visor=NAVY)); ST.headset(COA)
SB = [BG(f"b{k}", h, H if k < 3 else A, dict(skin=SK[sk], hair=hc, hair_style=hs, build=bd)) for k, (h, sk, hc, hs, bd) in enumerate(((1.95, 0, (0.05, 0.04, 0.04), "flat", 1.3), (1.9, 1, (0.7, 0.3, 0.1), "short", 1.2), (1.98, 3, (0.05, 0.04, 0.04), "buzz", 1.4), (1.92, 4, (0.3, 0.2, 0.1), "short", 1.25), (1.97, 0, (0.05, 0.04, 0.04), "buzz", 1.35), (1.9, 2, (0.1, 0.06, 0.04), "flat", 1.2)))]
for k, g in enumerate(SB): booster(g, (YLW, LIM, SKYB, RDD, VIO, PNK)[k], k + 1)
COB = BG("coachb", 1.76, kit(HOM, WHT_, (0.7, 0.62, 0.48)), dict(skin=(0.95, 0.68, 0.56), hair=(0.8, 0.8, 0.8), hair_style="buzz", build=1.45, visor=NAVY)); ST.headset(COB); booster(COB, LIM, 8)
LBB = BG("lbb", 2.02, A, dict(skin=SK[3], hair=(0.05, 0.04, 0.04), hair_style="buzz", build=1.5, beard=(0.05, 0.04, 0.04))); booster(LBB, PNK, 9); WD.settle()
q = STR.Batch("juice"); q.box((0.17, 0.12, 0.25), (0, 0, 0), M("jbox", (0.55, 0.85, 0.15))); q.box((0.175, 0.125, 0.08), (0, 0, 0.02), REDM); q.cyl(0.012, 0.2, (0.03, 0, 0.2), WHT, seg=5); JUICE = prop(q)
q = STR.Batch("clip"); q.box((0.34, 0.03, 0.46), (0, 0, 0), M("brn", (0.5, 0.3, 0.14))); q.box((0.28, 0.035, 0.36), (0, 0.004, -0.02), WHT); q.box((0.12, 0.05, 0.05), (0, 0, 0.21), STEEL); CLIP = prop(q)
CONF = confetti_kit((M("hm", HOM), WHT, GOLDM))

T_short, T_he, T_feet, T_boo, T_blitz, T_got, T_bcl = W("00_hook", "too"), W("00_hook", "he"), W("01_doc", "feet"), W("01_doc", "booster"), W("02_snap", "here"), W("02_lb", "got"), W("03_no", "he's")
T_btn, T_beat, T_td, T_bitch, T_every, T_again, T_sh = W("03_lb", "button"), W("04_td", "beaten"), W("04_td", "touchdown"), W("04_qb", "bitch"), W("05_half", "everybody"), W("05_lb", "again"), W("05_lb", "i'm")
T_men2, T_nob, T_since, T_gotta, T_half = W("06_all", "twenty-two", 1), W("06_all", "nobody"), W("06_w", "since"), W("07_qb", "i"), W("07_coach", "fucking")
SIDE = {"R": ((0.3, 0.2, -0.92), (0.05, 0.6, -0.78)), "L": mir(((0.3, 0.2, -0.92), (0.05, 0.6, -0.78)))}; REACH = {"R": ((0.05, 0.95, 0.1), (0.0, 1.0, 0.1)), "L": mir(((0.05, 0.95, 0.1), (0.0, 1.0, 0.1)))}
SIP = ((0.25, 0.7, -0.35), (-0.55, 0.35, 0.75))


def s_hook(t, a, b):
    """the fastest way to sell it: two giants and a man in a car seat"""
    stand(QB, t, 0, 0.35, 0, "stern", hold=SIDE, amp=0.4); stand(T1, t + 1, float(os.environ.get("PLANT", 1.0)), -0.3, -8, "bored", MC.ARMS, 1.0); stand(T2, t + 2, -1.0, -0.3, 8, "bored", MC.ARMS, 1.0)
    return CO.Op((0.5, 5.3, 1.1), (0, 0, 1.35), 29, t, 1).push(0, W("00_hook", "seat"), 0.1).orbit(0, b, 8).punch(W("00_hook", "booster"), 1.06, 0.2)


def rig(t, ex):
    stand(QB, t, TX, -1.75, 0, ex, z=FLO, amp=0.15, hold=SIDE)


def s_short(t, a, b):
    """hung on the test wall, toes nowhere near the line"""
    rig(t, "scared"); stand(DOC, t, TX + 1.3, -0.85, -30, "bored", amp=0.35, hold={"R": LOW, "L": mir(((0.2, 0.6, -0.75), (-0.3, 0.9, 0.3)))}); hold_up(CLIP, DOC, "L", 0.1, 0.3, 0.05)
    return CO.Op((TX + 0.2, 4.0, 1.3), (TX + 0.25, -1.2, 1.35), 30, t, 2).push(a, T_he, 0.1).refocus(T_he - 0.1, T_he + 0.45, (TX, -1.5, 0.62), pos=(TX - 0.3, 1.3, 0.75), lens=34)


def s_doc(t, a, b):
    rig(t, "scared" if t < T_boo else "shocked"); stand(DOC, t, TX + 1.05, -0.7, -14, "bored", amp=0.35, hold={"R": LOW, "L": mir(((0.2, 0.6, -0.75), (-0.3, 0.9, 0.3)))}); hold_up(CLIP, DOC, "L", 0.1, 0.3, 0.05)
    return CO.Op((TX + 0.9, 3.4, 1.55), (TX + 0.7, -0.9, 1.55), 31, t, 3).push(a, T_boo, 0.14).punch(T_boo, 1.12, 0.16)


def s_29(t, a, b):
    rig(t, "stern"); return CO.Op((TX - 0.35, 1.6, 1.75), (TX, -1.75, FLO + 1.05), 33, t, 4).push(a, W("01_qb", "twenty-fucking-nine") + 0.3, 0.16).punch(W("01_qb", "twenty-fucking-nine"), 1.14, 0.14)


def s_snap(t, a, b):
    """three big men coming, one small man not worried"""
    stand(QB, t, 0, 1.6, 180, "stare", hold=BALLGRIP, amp=0.3); BALL.location = MV.mid(QB) + V(0, -0.05, 0.02)
    u = clamp((t - a) / (b - a)); 
    for g, x, y0, sp in ((LB, 0.1, -9.5, 6.3), (D1, 1.55, -10.5, 5.6), (D2, -1.5, -10.8, 5.6)): stand(g, t + x, x, y0 + sp * u, 0, "determined", MC.SPRINT, 1.0)
    return CO.Op((0.55, 5.0, 1.5), (0, -1.0, 1.35), 29, t, 5).push(a, b, 0.14).punch(T_blitz, 1.1, 0.2)


def grab(t, qx="bored", lx="determined", sh=1.0):
    """hands on the seat, pulling. He does not move"""
    w = 0.05 * sh * math.sin(17 * t); stand(QB, t, 0, 0.4, 20, qx, hold=SIDE, amp=0.15); stand(LB, t, 1.02, 0.22 + w, -80, lx, amp=0.3, crouch=0.14, hold={"R": ((0.0, 0.85, -0.4), (-0.1, 0.95, -0.25)), "L": ((-0.05, 0.85, -0.45), (0.1, 0.95, -0.3))})


def s_got(t, a, b):
    hit = W("02_lb", "got") - 0.15; u = clamp((t - a) / (hit - a))
    if t < hit:
        stand(QB, t, 0, 0.4, 20, "stare", hold=SIDE, amp=0.2); stand(LB, t, 4.0 - 2.98 * u, 0.22, -85, "determined", MC.SPRINT, 1.0)
    else: grab(t, "bored", "hyped")
    return CO.Op((0.35, 4.7, 1.3), (0.5, 0.3, 1.25), 29, t, 6).jolt(hit, 1.3).punch(W("02_lb", "him"), 1.12, 0.14)


def s_no(t, a, b):
    grab(t, "smug", "determined" if t < T_bcl else "shocked"); return CO.Op((-0.45, 2.9, 1.1), (0.08, 0.4, 1.0), 33, t, 7).push(a, T_bcl, 0.1).punch(W("03_no", "buckled"), 1.16, 0.16)


def s_button(t, a, b):
    """every parent knows this fight"""
    grab(t, "bored", "determined" if t < T_btn else "shocked", 1.0 + 1.6 * (t > T_btn)); c = CO.Op((0.0, 3.5, 1.5), (0.62, 0.3, 1.45), 32, t, 8).push(a, T_btn - 0.1, 0.24)
    return c.streamer(T_btn - 0.1, b, 0.7).punch(T_btn, 1.12, 0.14)


def s_beaten(t, a, b):
    """he gives up. The seat does not"""
    LB.set_face("flop"); lie(LB, "Death01", 0.95, 0.9, -0.35, 90); u = clamp((t - a) / (b - a)); stand(QB, t, -0.6 - 0.25 * u, -0.1 + 1.0 * u, 0, "smug", MC.WALK, 0.8, hold={"R": LOW, "L": mir(((0.25, 0.05, -0.95), (0.1, 0.95, -0.15)))}); BALL.location = MV.hand(QB, "L") + V(-0.05, 0.02, 0.1)
    return CO.Op((-0.3, 5.0, 1.2), (0.0, 0, 1.0), 29, t, 9).push(a, b, 0.14)


EZY = GL + 4


def s_td(t, a, b):
    CONF(t, a - 2, 0, EZY); stand(QB, t, 0, EZY + 0.5, 0, "hyped", hold=CHEER2, amp=0.5); BALL.location = MV.hand(QB, "R") + V(0, 0.03, 0.13); stand(T1, t + 1, 1.35, EZY - 0.5, -10, "hyped", hold=CHEER2); stand(T2, t + 2, -1.35, EZY - 0.5, 10, "hyped", hold=CHEER2)
    return CO.Op((0.3, EZY + 5.0, 0.75), (0, EZY, 1.45), 28, t, 10).push(a, a + 0.9, 0.16)


def s_juice(t, a, b):
    """service"""
    u = CO.ramp(t, a + 0.35, a + 0.65); stand(QB, t, 0, EZY + 0.5, 8, "smug", amp=0.3, hold={"R": mix(((0.5, 0.5, -0.6), (0.3, 0.9, 0.3)), SIP, u), "L": SIDE["L"]}); stand(T1, t, 1.05, EZY + 0.3, -62, "neutral", amp=0.3, crouch=0.1, hold={"R": ((0.0, 0.8, -0.5), (0.0, 1.0, -0.1)), "L": mir(LOW)})
    JUICE.location = MV.hand(T1, "R").lerp(MV.hand(QB, "R"), clamp((t - a - 0.12) / 0.16)) + V(0, 0.05, 0.02); JUICE.scale = (0.72, 0.72, 0.72)
    return CO.Op((-0.25, EZY + 3.5, 1.25), (0.1, EZY + 0.4, 1.15), 32, t, 11).push(a, T_bitch, 0.14).punch(T_bitch, 1.14, 0.14)


LX = TX - 0.6


def s_line(t, a, b):
    """the line for the booster test is out the door"""
    stand(DOC, t, TX + 1.5, -0.3, -50, "shocked", amp=0.3, hold={"R": LOW, "L": mir(((0.2, 0.6, -0.75), (-0.3, 0.9, 0.3)))}); hold_up(CLIP, DOC, "L", 0.1, 0.3, 0.05)
    for k, g in enumerate((LB, T1, D1, D2, T2)): stand(g, t + k, TX + 0.35 - 0.12 * k, -0.35 + 1.15 * k - 1.4, 75, ("hyped", "determined", "hyped", "stare", "hyped")[k], hold=DOWN if k % 2 else {"R": CHEER, "L": mir(LOW)}, amp=0.4)
    return CO.Op((TX + 2.0, 7.4, 2.3), (TX + 0.35, 0.3, 1.25), 29, t, 12).crane(a, b, -0.4).push(a, b, 0.1)


def s_measure(t, a, b):
    """a very large man trying to be small"""
    cr = 0.34 * CO.ramp(t, a, a + 0.5) + 0.1 * CO.ramp(t, T_sh, T_sh + 0.3); stand(LB, t * 0.6, TX - 0.1, -1.35, -6, "sad" if t < T_sh else "scared", amp=0.15, crouch=cr, hold=DOWN); stand(DOC, t, TX + 1.3, -0.95, -42, "bored", amp=0.3, hold={"R": LOW, "L": mir(((0.2, 0.6, -0.75), (-0.3, 0.9, 0.3)))}); hold_up(CLIP, DOC, "L", 0.1, 0.3, 0.05)
    return CO.Op((TX + 0.3, 3.8, 1.35), (TX + 0.5, -1.1, 1.4), 30, t, 13).push(a, T_sh - 0.1, 0.1).refocus(T_sh - 0.15, T_sh + 0.3, (TX - 0.1, -1.3, 1.25), pos=(TX - 0.2, 1.7, 1.35), lens=34)


def lines(t, mood=0):
    """two sides, one yard short of each other"""
    for k, g in enumerate(SB):
        sd = -1 if k < 3 else 1; j = k % 3; ex = (("determined", "stern", "shocked"), ("flop", "bored", "sad"))[mood][j]; r = 0.06 * math.sin(6 * t + 2 * k) if not mood else 0
        stand(g, t + k, sd * 1.02, 1.3 - 1.55 * j, 90 if sd < 0 else -90, ex, amp=0.35, hold=({s_: ((h[0][0], h[0][1], h[0][2] + r), (h[1][0], h[1][1], h[1][2] - r)) for s_, h in REACH.items()} if not mood else DOWN))


def s_all(t, a, b):
    lines(t); return CO.Op((0.0, 6.9, 2.1), (0, 0, 1.2), 30, t, 14).push(a, T_nob, 0.12).orbit(a, b, 6)


def s_reach(t, a, b):
    lines(t); return CO.Op((0.2, 4.9, 1.75), (0, 1.1, 1.45), 30, t, 15).push(a, b, 0.1).punch(W("06_all", "fucking"), 1.1, 0.14)


def s_tues(t, a, b):
    lines(t * 0.5, 1); return CO.Op((0.35, 6.2, 1.3), (0, 0.4, 1.25), 28, t, 16).push(a, b, 0.08)


def s_pee(t, a, b):
    k = 0.05 * math.sin(11 * t) * (t > T_gotta); stand(QB, t, 0, 0.4, 0, "neutral" if t < T_gotta else "scared", amp=0.2, hold={"R": ((0.05, 0.3, -0.95), (-0.45, 0.35, -0.8)), "L": mir(((0.05, 0.3, -0.95), (-0.45, 0.35, -0.8)))}, crouch=0.07 + k * 0.5)
    return CO.Op((0.35, 3.3, 1.0), (0, 0.4, 0.98), 32, t, 17).push(a, T_gotta, 0.12).punch(W("07_qb", "pee"), 1.14, 0.16)


def s_coach(t, a, b):
    """he has one too"""
    stand(COB, t, 0.55, 0.35, -35, "stern", hold={"R": POINT, "L": mir(LOW)}, amp=0.5); stand(QB, t, -0.75, 0.55, 30, "sad", amp=0.2, hold=SIDE)
    return CO.Op((-0.2, 5.0, 1.25), (-0.08, 0.4, 1.3), 30, t, 18).push(a, T_half, 0.08).punch(T_half, 1.08, 0.14).jolt(W("07_coach", "halftime"), 0.9)


S_ = [("s_hook", 0.0, s_hook), ("s_short", T_short - 0.1, s_short), ("s_doc", L["01_doc"] - E_, s_doc), ("s_29", LE["01_doc"] + 0.1, s_29), ("s_snap", L["02_snap"] - E_, s_snap), ("s_got", L["02_lb"] - E_, s_got), ("s_no", L["03_no"] - E_, s_no), ("s_button", L["03_lb"] - E_, s_button),
      ("s_beaten", L["04_td"] - E_, s_beaten), ("s_td", T_td - 0.12, s_td), ("s_juice", L["04_qb"] - E_, s_juice), ("s_line", L["05_half"] - E_, s_line), ("s_measure", L["05_lb"] - E_, s_measure), ("s_all", L["06_all"] - E_, s_all), ("s_reach", T_nob - 0.1, s_reach), ("s_tues", L["06_w"] - E_, s_tues),
      ("s_pee", LE["06_w"] + 0.15, s_pee), ("s_coach", LE["07_qb"] + 0.2, s_coach)]
LEAD = dict(s_hook=[QB], s_doc=[DOC], s_29=[QB], s_got=[QB], s_no=[QB], s_button=[LB], s_td=[QB], s_juice=[QB], s_measure=[LB], s_pee=[QB], s_coach=[COB])
if __name__ == "__main__":
    finish(S_, dict(boo=T_boo, blitz=T_blitz, hit=T_got - 0.15, bcl=T_bcl, btn=T_btn, fall=L["04_td"], td=T_td, juice=L["04_qb"], sip=L["04_qb"] + 0.5, line=L["05_half"] + 0.4, sh=T_sh, men=L["06_all"], nob=T_nob, tues=T_since, pee=T_gotta, half=T_half, three=W("06_all", "twenty-two", 1)), LEAD, allow=("lb/qb too close", "qb/lb too close", "qb: body/lb", "lb: R", "lb: L"))
