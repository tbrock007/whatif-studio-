"""Ep89: What if you had to beat an NFL defense to cancel your gym membership? One gym, the front desk is the end zone."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit")); sys.path.insert(0, KIT)
WORLD_CFG = dict(set="field"); TAIL = 0.55
exec(compile(open(os.path.join(KIT, "scene_base.py")).read(), "scene_base.py", "exec"))
G = 1500; PNK, TEL, YEL, VIO = M("pnk", (1.0, 0.2, 0.55)), M("tel", (0.05, 0.7, 0.68)), M("yel", (1.0, 0.82, 0.1)), M("vio", (0.5, 0.2, 0.85))
# the gym: open toward +y. The desk sits on image left (+x). Runs go from -x to +x
b = ST.room(G, (0.16, 0.2, 0.36), (1.0, 0.2, 0.55), (0.23, 0.24, 0.3), "gym", w=26)
b.box((26, 0.06, 0.35), (G, -2.47, 2.9), PNK)
for k in range(9):                                          # turf lane with yard lines
    b.box((0.08, 3.0, 0.02), (G - 6.5 + k * 1.1, 0.5, 0.012), WHT)
b.box((9.4, 3.2, 0.012), (G - 2.2, 0.5, 0.004), M("turf", (0.07, 0.42, 0.13))); b.box((1.9, 3.2, 0.02), (G + 3.35, 0.5, 0.008), PNK)
DX, DY = G + 3.9, -1.1                                      # the front desk
b.box((2.6, 0.75, 1.0), (DX, DY, 0.5), WHT); b.box((2.8, 0.9, 0.08), (DX, DY, 1.04), TEL); b.box((2.2, 0.05, 0.5), (DX, DY + 0.38, 0.55), PNK)
b.box((0.5, 0.06, 0.36), (DX - 0.7, DY, 1.32), INK); b.cyl(0.03, 0.12, (DX - 0.7, DY, 1.12), STEEL, seg=6)
for s_ in range(3):                                         # dumbbell rack
    b.box((3.0, 0.5, 0.07), (G - 4.6, -2.15, 0.45 + 0.5 * s_), STEEL)
    for k in range(6):
        x = G - 5.8 + k * 0.5; r = 0.13 - 0.02 * s_
        for e in (-1, 1): b.cyl(r, 0.1, (x, -2.15 + e * 0.13, 0.48 + 0.5 * s_ + r), (PNK, TEL, YEL)[k % 3], seg=6, rot=(math.pi / 2, 0, 0))
        b.cyl(0.03, 0.2, (x, -2.15, 0.48 + 0.5 * s_ + r), STEEL, seg=5, rot=(math.pi / 2, 0, 0))
for x in (G - 1.6, G + 0.2):                                # treadmills against the wall
    b.box((0.8, 1.3, 0.16), (x, -1.75, 0.08), DARK); b.box((0.8, 0.08, 1.15), (x, -2.3, 0.65), STEEL); b.box((0.7, 0.12, 0.34), (x, -2.22, 1.32), INK); b.box((0.5, 0.13, 0.2), (x, -2.21, 1.32), TEL)
b.done(); label("FRONT DESK", 0.3, WHT, None, (DX, DY + 0.42, 0.55)); label("SWEAT CO", 0.95, YEL, None, (G - 1.0, -2.42, 4.0)); label("NO PAIN NO REFUNDS", 0.34, WHT, None, (G + 3.7, -2.42, 3.55))
TAN = 1540                                                  # the tanning room, one wall and a very purple bed stood on end
b = ST.room(TAN, (0.22, 0.08, 0.4), (1.0, 0.5, 0.05), (0.2, 0.12, 0.3), "tan"); b.box((1.5, 0.5, 2.5), (TAN - 0.95, -2.0, 1.25), WHT)
for k in range(7): b.box((0.1, 0.06, 2.2), (TAN - 1.5 + k * 0.18, -1.72, 1.25), M("uv", (0.75, 0.45, 1.0)))
b.done(); label("TANNING", 0.62, YEL, None, (TAN, -2.42, 3.4))

STF = kit((0.05, 0.7, 0.68), WHT_, (0.1, 0.1, 0.14)); GREY = (0.62, 0.64, 0.68)
DK = dict(skin=SK[1], hair=(0.3, 0.15, 0.05), hair_style="short", beard=(0.3, 0.15, 0.05))
DOUG = BG("doug", 1.78, kit(GREY, (0.3, 0.32, 0.36), (0.2, 0.25, 0.45)), dict(DK, build=1.0)); JACK = BG("jacked", 2.0, kit(SK[1], SK[1], (0.2, 0.25, 0.45), sl=False), dict(DK, build=1.55, headband=(1.0, 0.2, 0.55))); ST.muscle(JACK, SK[1])
DESK = BG("desk", 1.64, kit((1.0, 0.2, 0.55), WHT_, (0.1, 0.1, 0.14)), dict(skin=SK[5], hair=(0.95, 0.8, 0.35), hair_style="ponytail", build=0.85, female=True)); ST.longhair(DESK, (0.95, 0.8, 0.35))
FB = BG("fullback", 2.02, kit((0.95, 0.6, 0.1), BLK, WHT_, sl=False), dict(skin=SK[3], hair=(0.05, 0.04, 0.04), hair_style="buzz", build=1.55, beard=(0.05, 0.04, 0.04)))
D1 = BG("trainer1", 1.95, STF, dict(skin=SK[0], hair=(0.05, 0.04, 0.04), hair_style="flat", build=1.4)); D2 = BG("trainer2", 1.9, STF, dict(skin=SK[4], hair=(0.8, 0.6, 0.2), hair_style="short", build=1.3)); D3 = BG("trainer3", 1.98, STF, dict(skin=SK[2], hair=(0.1, 0.06, 0.04), hair_style="buzz", build=1.45))
GRAN = BG("gran", 1.5, kit((0.5, 0.2, 0.85), YEL and (1.0, 0.82, 0.1), (0.5, 0.2, 0.85), SK[4], sl=False), dict(skin=SK[4], hair=(0.92, 0.92, 0.95), hair_style="bun", build=0.95, female=True)); WD.settle()
s = GRAN.s; q = STR.Batch("cap"); CAPM = M("capm", (1.0, 0.35, 0.2)); q.ico(0.27 * s, (0, -0.02, 0.56 * s), CAPM)
for k in range(5): q.ico(0.07, (0.17 * s * math.cos(k * 1.256), 0.02 + 0.13 * s * math.sin(k * 1.256), 0.78 * s), YEL)
for e in (-1, 1): q.box((0.13 * s, 0.04, 0.1 * s), (e * 0.1 * s, 0.225 * s, 0.4 * s), M("gog", (0.3, 0.85, 1.0)))
wear(q.done(), GRAN.neck)
q = STR.Batch("ring")                                       # pool ring at the hip
for k in range(14):
    a_ = k * 2 * math.pi / 14; q.ico(0.115, (0.37 * math.cos(a_), 0.37 * math.sin(a_), 0.02), (CAPM, WHT)[k % 2])
wear(q.done(), GRAN.torso)
q = STR.Batch("form"); q.box((0.42, 0.02, 0.56), (0, 0, 0), WHT); q.box((0.42, 0.024, 0.13), (0, 0.001, 0.2), REDM)
for k in range(3): q.box((0.3, 0.024, 0.03), (0, 0.001, 0.05 - 0.1 * k), INK)
FORM = prop(q); label("CANCEL", 0.1, WHT, FORM, (0, 0.022, 0.2)); CONF = confetti_kit((PNK, TEL, YEL, WHT))

T_carry, T_free, T_get, T_one, T_went, T_sure, T_bl = W("00_hook", "carry"), W("00_hook", "free"), W("00_hook", "get"), W("00_hook", "one"), W("01_doug_n", "went"), L["01_desk"], W("01_desk", "blitz")
T_onem, T_fine, T_full, T_tan, T_jk, T_q = W("02_flat", "one"), W("02_doug", "fine"), W("02_doug", "fullback"), W("02_fb", "tanning"), W("03_years", "jacked"), W("03_years", "he's")
T_fake, T_hand, T_gran, T_mv, T_bitch, T_td, T_truck = W("04_fake", "fakes"), W("04_fake", "hands"), W("04_fake", "grandma"), W("04_gran", "move"), W("04_gran", "bitch"), W("04_td", "touchdown"), W("04_td", "trucked")
T_canc, T_her, T_see, T_mon, T_f = W("05_desk", "cancelled"), W("05_desk2", "her", 1), W("05_desk2", "see"), W("05_desk2", "monday"), W("05_doug2", "fuck")
TUCK = ((0.2, 0.15, -0.95), (-0.45, 0.8, 0.35)); SHOW = ((0.55, 0.3, -0.78), (0.35, 0.85, 0.25)); SET3 = {"R": ((0.3, 0.6, -0.7), (0.0, 0.95, 0.0)), "L": mir(((0.3, 0.6, -0.7), (0.0, 0.95, 0.0)))}


def form(g, side="R", f=0.0, dz=0.1): FORM.location = MV.hand(g, side) + V(0, 0.05, dz); FORM.rotation_euler = (-0.1, 0, math.radians(-f))


def defense(t, ex="determined", x0=1.0):
    for k, g in enumerate((D1, D2, D3)): stand(g, t + k, G + x0 + 0.35 * (k % 2), 1.55 - 1.15 * k, -90, ex, amp=0.5, crouch=0.16, hold=SET3)


def s_hook(t, a, b):
    """a man, a form and the whole staff in a three point stance"""
    stand(DOUG, t, G - 1.15, 0.55, 35, "stare" if t < W("00_hook", "nfl") else "scared", hold={"R": SHOW, "L": mir(LOW)}, amp=0.4); form(DOUG); defense(t, x0=0.75)
    return CO.Op((G - 0.5, 6.1, 1.3), (G - 0.1, 0.3, 1.4), 29, t, 1).push(0, W("00_hook", "defense"), 0.1).punch(W("00_hook", "defense"), 1.1, 0.2).orbit(0, b, -7)


def s_rule(t, a, b):
    """pan to the end zone"""
    stand(DESK, t, DX + 0.15, DY - 0.72, 0, "hyped", hold={"R": CHEER, "L": mir(LOW)}, amp=0.5, z=0.28)
    return CO.Op((G + 1.6, 6.0, 1.5), (G + 1.9, 0, 1.2), 28, t, 2).refocus(a + 0.1, a + 1.0, (DX, DY, 1.3), pos=(DX - 0.35, 3.6, 1.45), lens=29).punch(T_free, 1.08, 0.16)


def s_get(t, a, b):
    u = T_get + 0.45; DOUG.set_face("flop")
    if t < u: stand(DOUG, t, G - 0.6, 0.6, 90, "determined", MC.SPRINT, 1.0); stand(D1, t, G + 0.45 + 2.6 * (u - t) / (u - a), 0.6, -90, "determined", MC.SPRINT, 1.0)
    else: lie(DOUG, "Hit_Knockback", min(0.95, (t - u) * 1.9), G - 0.6 - 0.7 * min(1, (t - u) / 0.3), 0.6, 90); stand(D1, t, G + 0.45, 0.6, -60, "smug", hold=DOWN if t < T_one else {"R": CHEER, "L": mir(LOW)}, amp=0.4)
    return CO.Op((G - 0.2, 5.0, 1.2), (G - 0.35, 0.6, 1.15), 28, t, 3).jolt(u, 1.5).punch(W("00_hook", "fucking"), 1.1, 0.16)


def s_doug(t, a, b):
    stand(DOUG, t, G - 3.6, 0.7, 6, "smug" if t < T_went else "bored", hold={"R": SHOW, "L": mir(LOW)}, amp=0.45); form(DOUG)
    return CO.Op((G - 3.9, 4.0, 1.5), (G - 3.6, 0.7, 1.5), 30, t, 4).push(a, T_went, 0.16).punch(T_went, 1.12, 0.16)


def s_hi(t, a, b):
    stand(DOUG, t, G + 2.15, 0.3, 48, "hyped", hold={"R": SHOW, "L": mir(LOW)}, amp=0.5); form(DOUG, "R", 30); stand(DESK, t, DX + 0.05, DY + 1.05, -40, "hyped", amp=0.4, hold=DOWN)
    return CO.Op((G + 2.5, 4.9, 1.4), (G + 3.0, 0.1, 1.45), 29, t, 5).push(a, b, 0.12)


def s_blitz(t, a, b):
    """customer service"""
    if t < T_bl - 0.05: ex, cl, x = "hyped", MC.IDLE, DX + 0.05; stand(DESK, t, x, DY + 1.05, -12, ex, amp=0.4, hold=DOWN)
    else: stand(DESK, t, DX + 0.05, DY + 1.05, -12, "stern", hold=CHEER2, amp=0.6)
    return CO.Op((DX - 0.15, 3.0, 1.35), (DX + 0.05, 0, 1.35), 33, t, 6).push(a, T_bl, 0.1).punch(T_bl, 1.2, 0.12).streamer(T_bl - 0.05, b, 0.8)


def s_flat(t, a, b):
    u = a + 0.42
    if t < u: stand(DOUG, t, G + 0.6, 0.5, 80, "scared", hold=DOWN, amp=0.3); stand(DESK, t, G + 1.55 + 3.2 * (u - t) / (u - a), 0.5, -90, "determined", MC.SPRINT, 1.0)
    else: DOUG.set_face("flop"); lie(DOUG, "Hit_Knockback", min(0.95, (t - u) * 1.9), G + 0.6 - 1.0 * min(1, (t - u) / 0.3), 0.5, 90); stand(DESK, t, G + 1.45, 0.5, -25, "hyped", hold={"R": mix(LOW, CHEER, CO.ramp(t, T_onem - 0.2, T_onem)), "L": mir(LOW)}, amp=0.5)
    return CO.Op((G + 0.5, 5.4, 1.2), (G + 0.35, 0.5, 1.1), 29, t, 7).jolt(u, 1.6).push(u + 0.3, T_onem, 0.14).punch(T_onem, 1.08, 0.16)


def s_ground(t, a, b):
    """from the floor"""
    DOUG.set_face("flop"); lie(DOUG, "Hit_Knockback", 0.95, G - 0.4, 0.5, 90); return CO.Op((G - 1.6, 2.6, 0.75), (G - 1.0, 0.5, 0.3), 32, t, 8).push(a, b, 0.2)


def s_hired(t, a, b):
    u = CO.ramp(t, T_full - 0.5, T_full); stand(DOUG, t, G - 1.9, 0.7, 0, "determined" if t < T_full else "smug", hold={"R": SHOW, "L": mir(LOW)}, amp=0.4); form(DOUG); stand(FB, t, G - 4.4 + 1.25 * u, 0.15, 20, "determined", MC.WALK if u < 0.95 else MC.ARMS, 1.0)
    return CO.Op((G - 2.2, 5.0, 1.35), (G - 2.35, 0.4, 1.5), 29, t, 9).push(a, T_full, 0.1).punch(T_full, 1.1, 0.16)


def s_tan(t, a, b):
    stand(FB, t, TAN + 0.75, -0.6, -18, "hyped", hold=CHEER2 if t > T_tan - 0.1 else DOWN, amp=0.5); return CO.Op((TAN + 0.3, 4.1, 1.5), (TAN + 0.2, -0.9, 1.75), 29, t, 10).push(a, T_tan, 0.14).punch(T_tan, 1.12, 0.14)


def s_joined(t, a, b):
    """now he works the line"""
    defense(t, "stern", 0.9); D2.root.location = PARK; stand(FB, t, G + 1.25, 0.4, -90, "determined", amp=0.5, crouch=0.16, hold=SET3); stand(DOUG, t, G - 1.0, 0.55, 55, "flop", hold=DOWN, amp=0.3)
    return CO.Op((G - 0.1, 5.9, 1.3), (G + 0.15, 0.4, 1.35), 29, t, 11).push(a, W("02_n", "joined"), 0.14)


def s_years(t, a, b):
    """push-ups would need the floor: he curls"""
    k = 0.5 + 0.5 * math.sin(7 * t); g = DOUG if t < T_q else JACK; c = mix(((0.25, 0.1, -0.95), (0.05, 0.75, -0.6)), ((0.25, 0.1, -0.95), (-0.1, 0.45, 0.9)), k); stand(g, t, G - 3.4, 0.7, 5, "determined", hold={"R": c, "L": mir(mix(((0.25, 0.1, -0.95), (0.05, 0.75, -0.6)), ((0.25, 0.1, -0.95), (-0.1, 0.45, 0.9)), 1 - k))}, amp=0.2)
    for o, sd in ((DB[0], "R"), (DB[1], "L")): o.location = MV.hand(g, sd) + V(0, 0.03, 0); o.rotation_euler = (0, 0, 0)
    return CO.Op((G - 3.8, 4.3, 1.4), (G - 3.4, 0.7, 1.45), 29, t, 12).orbit(a, b, 14).push(a, b, 0.12)


def s_jacked(t, a, b):
    stand(JACK, t, G - 3.4, 0.7, 0, "stern", amp=0.4, hold={"R": ((0.95, 0.1, 0.1), (-0.25, 0.1, 0.95)), "L": mir(((0.95, 0.1, 0.1), (-0.25, 0.1, 0.95)))}); return CO.Op((G - 3.6, 3.9, 0.8), (G - 3.4, 0.7, 1.6), 29, t, 13).crane(a, b, 0.35).punch(T_jk, 1.14, 0.14)


def s_trick(t, a, b):
    stand(JACK, t, G - 2.1, 0.55, -28, "smug", amp=0.3, crouch=0.1, hold={"R": ((0.2, 0.5, -0.8), (-0.4, 0.6, 0.7)), "L": mir(LOW)}); stand(GRAN, t, G - 3.15, 0.75, 35, "determined", amp=0.3, hold=DOWN)
    return CO.Op((G - 2.5, 3.9, 1.35), (G - 2.6, 0.6, 1.35), 31, t, 14).push(a, b, 0.14)


XH = G - 1.1


def s_fake(t, a, b):
    """he sells the run, she takes it on the other side"""
    u = CO.ramp(t, a, T_hand - 0.1); x = G - 3.4 + (XH - G + 3.4) * u; sp = t < T_hand - 0.15; stand(JACK, t, x, -0.15, 84, "determined", MC.SPRINT if sp else MC.IDLE, 1.0 if sp else 0.3, hold=None if sp else {"R": ((0.1, 0.9, -0.4), (0.3, 0.9, -0.1)), "L": mir(LOW)}); defense(t, "determined", 1.35)
    v = CO.ramp(t, T_hand - 0.5, T_gran + 0.1); stand(GRAN, t, G - 4.2 + 3.1 * v, 1.0, 88, "determined", MC.SPRINT if v < 0.97 else MC.IDLE, 1.0 if v < 0.97 else 0.4, hold=None if v < 0.97 else {"R": LOW, "L": TUCK and mir(TUCK)}); h1 = MV.hand(JACK, "R"); w = clamp((t - T_gran) / 0.2); FORM.location = h1.lerp(MV.hand(GRAN, "L"), w) + V(0, 0.06, 0.02); FORM.rotation_euler = (-0.1, 0, 0)
    return CO.Op((G - 1.6, 6.3, 1.5), (G - 1.5, 0.4, 1.3), 28, t, 15).push(a, T_gran, 0.14).punch(T_gran, 1.12, 0.16)


def s_move(t, a, b):
    stand(GRAN, t, G - 0.2 + 1.1 * (t - a), 0.9, 20, "stern", MC.SPRINT, 1.0, hold={"L": mir(TUCK)}); form(GRAN, "L", 20, -0.02); x = GRAN.root.location.x
    return CO.Op((x - 0.2, 3.9, 1.15), (x + 0.02, 0.9, 1.2), 31, t, 16).punch(T_mv, 1.1, 0.12).punch(T_bitch, 1.12, 0.12)


def s_truck(t, a, b):
    """three trainers, one grandmother"""
    v = 4.2; x = G - 1.7 + v * (t - a); hits = [a + (G + k_ * 0.95 - 0.95 - (G - 1.7)) / v for k_ in range(1, 4)]
    for k, g in enumerate((D1, D2, D3)):
        gx = G + (k + 1) * 0.95; gy = 0.76 + (-0.5, 0.55, -0.45)[k]
        if t < hits[k]: stand(g, t + k, gx, gy, -90, "shocked", amp=0.5, hold=SET3)
        else: g.set_face("flop"); w = t - hits[k]; lie(g, "Hit_Knockback", min(0.95, w * 2), gx + (0.3, 0.3, 0.1)[k] * min(1, w / 0.25), gy + math.copysign((0.95, 0.95, 0.38)[k], gy - 0.76) * min(1, w / 0.25), -90)
    stand(GRAN, t, min(x, G + 3.3), 0.76, 90, "determined", MC.SPRINT, 1.0, hold={"L": mir(TUCK)}); form(GRAN, "L", 90, 0.0)
    cx = G - 0.9 + 0.8 * min(x, G + 3.3) - 0.8 * (G - 1.7); c = CO.Op((cx, 5.6, 1.25), (cx, 0.5, 1.05), 29, t, 17)
    for h in hits: c = c.jolt(h, 1.0)
    return c


def s_td(t, a, b):
    CONF(t, a - 2, G + 3.3, 0.2); jmp = 0.16 * abs(math.sin(math.pi * (t - a) / 0.45)); stand(GRAN, t, G + 3.2, 0.9, 0, "hyped", hold=CHEER2, z=jmp, amp=0.5); form(GRAN, "R", 0, 0.2); D1.set_face("flop"); lie(D1, "Death01", 0.95, G + 1.7, -0.1, 90)
    return CO.Op((G + 3.0, 4.6, 0.9), (G + 3.05, 0.4, 1.4), 28, t, 18).push(a, T_truck, 0.14).streamer(a, a + 0.9, 0.8).punch(T_truck, 1.1, 0.14)


DP = V(G + 2.3, 0.55)


def s_congrats(t, a, b):
    stand(DESK, t, DX - 0.1, DY + 1.2, -18, "hyped", amp=0.5, hold={"R": SHOW, "L": mir(LOW)}); form(DESK); stand(JACK, t, DP.x + 0.1, DP.y - 0.35, 30, "hyped", hold=DOWN, amp=0.4)
    return CO.Op((DX - 1.1, 4.9, 1.5), (DX - 0.75, 0, 1.6), 29, t, 19).push(a, T_canc, 0.1)


def s_she(t, a, b):
    """wait"""
    stand(JACK, t * 0.7, DP.x - 0.3, DP.y, 14, "stare" if t < L["05_doug"] else "sad", hold=DOWN, amp=0.25); return CO.Op((DP.x - 0.1, 4.2, 1.6), (DP.x - 0.3, DP.y, 1.72), 32, t, 20).push(a, b, 0.24)


def s_her(t, a, b):
    stand(DESK, t, DX - 0.1, DY + 1.2, -8, "smug", amp=0.45, hold={"R": mix(SHOW, LOW, CO.ramp(t, T_see - 0.3, T_see)), "L": mir(LOW if t < T_see else CHEER)}); stand(GRAN, t, DX - 1.25, DY + 1.35, 14, "smug", MC.ARMS, 1.0)
    if t < T_see - 0.15: form(DESK)
    return CO.Op((DX - 0.7, 4.1, 1.4), (DX - 0.6, 0.1, 1.35), 30, t, 21).push(a, T_see, 0.1).refocus(T_see - 0.1, T_see + 0.3, (DX - 0.1, 0.1, 1.42), lens=35).punch(T_mon, 1.06, 0.16)


def s_fuck(t, a, b):
    """the camera leaves him there"""
    stand(JACK, t, G - 1.0, 0.5, 0, "sad" if t < T_f else "shocked", hold=DOWN if t < T_f - 0.1 else {"R": ((0.5, 0.3, 0.6), (-0.6, 0.1, 0.75)), "L": mir(((0.5, 0.3, 0.6), (-0.6, 0.1, 0.75)))}, amp=0.3)
    return CO.Op((G - 1.1, 3.9, 1.7), (G - 1.0, 0.5, 1.7), 32, t, 22).refocus(T_f + 0.05, b, (G - 0.5, 0, 2.2), pos=(G - 0.6, 11.0, 3.2), lens=27).punch(T_f - 0.05, 1.1, 0.1)


DB = []
for k in range(2):
    q = STR.Batch(f"db{k}"); q.cyl(0.025, 0.34, (0, 0, 0), STEEL, seg=6, rot=(0, math.pi / 2, 0))
    for e in (-1, 1): q.cyl(0.12, 0.1, (e * 0.19, 0, 0), PNK, seg=8, rot=(0, math.pi / 2, 0))
    DB.append(prop(q))
S_ = [("s_hook", 0.0, s_hook), ("s_rule", T_carry - 0.1, s_rule), ("s_get", T_get - 0.1, s_get), ("s_doug", L["01_doug_n"] - E_, s_doug), ("s_hi", L["01_doug"] - E_, s_hi), ("s_blitz", L["01_desk"] - E_, s_blitz), ("s_flat", LE["01_desk"] + 0.02, s_flat), ("s_ground", L["02_doug"] - E_, s_ground), ("s_hired", T_fine - 0.1, s_hired),
      ("s_tan", LE["02_doug"] + 0.15, s_tan), ("s_joined", L["02_n"] - E_, s_joined), ("s_years", L["03_years"] - E_, s_years), ("s_jacked", T_jk - 0.75, s_jacked), ("s_trick", L["03_doug"] - E_, s_trick), ("s_fake", L["04_fake"] - E_, s_fake), ("s_move", LE["04_fake"] + 0.02, s_move), ("s_truck", LE["04_gran"] - 0.25, s_truck), ("s_td", T_td + 0.75, s_td),
      ("s_congrats", L["05_desk"] - E_, s_congrats), ("s_she", LE["05_desk"] + 0.15, s_she), ("s_her", L["05_desk2"] - E_, s_her), ("s_fuck", LE["05_desk2"] + 0.15, s_fuck)]
LEAD = dict(s_hook=[DOUG], s_doug=[DOUG], s_hi=[DOUG], s_blitz=[DESK], s_hired=[DOUG, FB], s_tan=[FB], s_jacked=[JACK], s_move=[GRAN], s_td=[GRAN], s_congrats=[DESK], s_she=[JACK], s_her=[DESK], s_fuck=[JACK])
WALLS = [(V(DX, DY, 0.52), V(1.4, 0.45, 0.55)), (V(G - 4.6, -2.15, 0.8), V(1.5, 0.25, 0.8)), (V(TAN - 0.95, -2.0, 1.25), V(0.75, 0.25, 1.25))]
if __name__ == "__main__":
    finish(S_, dict(carry=T_carry, free=T_free, hit1=T_get + 0.45, went=T_went, blitz=T_bl, hit2=LE["01_desk"] + 0.44, year2=T_onem, full=T_full, tan=T_tan, joined=W("02_n", "joined"), years=L["03_years"], jk=T_jk, hand=T_gran, mv=T_mv, truck=LE["04_gran"] - 0.25, td=T_td, td2=T_td + 0.75, canc=T_canc, she=L["05_doug"], her=T_her, mon=T_mon, f=T_f), LEAD, WALLS)
