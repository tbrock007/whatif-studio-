import os; HERE = os.path.dirname(os.path.abspath(__file__)); SEED = 89
exec(compile(open(os.path.join(HERE, "..", "..", "kit", "sfx_base.py")).read(), "sfx_base.py", "exec"))
music([110.0, 110.0, 0, 130.8, 110.0, 0, 98.0, 103.8], 134, dead=[(T_("03_doug") - 0.1, T_("04_fake") - 0.05), (T_("05_doug") - 0.7, DUR)], up=[(MK["td"], T_("05_desk"))])
room(list(SH), 80, 420, 0.022); tt = 0.6
while tt < SH["s_she"][0]:
    if not T_("03_doug") - 0.2 < tt < T_("04_fake"): clink(tt, 0.035); at(tt + 0.05, thump(85, 0.06), 0.09)
    tt += rng.uniform(1.2, 2.1)
ding(MK["free"], 1400, 0.05); steps(SH["s_get"][0], MK["hit1"], 0.13, 0.25); tackle(MK["hit1"]); flip(MK["hit1"] + 0.1, False); ding(T_("01_doug") - 0.08, 2000, 0.06)
whistle(LE["01_desk"] + 0.02, 0.08); stomp(MK["blitz"], 0.16); steps(SH["s_flat"][0], MK["hit2"], 0.1, 0.25); tackle(MK["hit2"], 1.15); flip(MK["year2"], False); at(T_("02_doug") - 0.1, thump(60, 0.1), 0.2)
steps(MK["full"] - 0.7, MK["full"], 0.24, 0.4); a, b = SH["s_tan"]; tone(a, 120, b - a, 0.02, "saw"); tone(a, 240.7, b - a, 0.012, "sq"); ding(MK["tan"], 1760, 0.05); flip(MK["joined"], False)
a, b = SH["s_years"]; tt = a + 0.1
while tt < b: clink(tt, 0.06); noise(tt + 0.1, 0.16, 400, 1600, 0.02, 0.03, 0.06); tt += 0.45
stomp(MK["jk"], 0.5); steps(SH["s_fake"][0], MK["hand"] - 0.4, 0.13, 0.28); at(MK["hand"], whoosh(0.2, 900, 5000), 0.16); steps(MK["hand"], SH["s_td"][0], 0.1, 0.2); stomp(MK["mv"], 0.4)
v = 4.2
for k in range(1, 4): tackle(MK["truck"] + (1.7 + k * 0.95 - 0.95) / v, 0.85)
crowd(MK["td"], 2.6, 0.13); flip(MK["td2"], True); ding(T_("05_desk") - 0.05, 2000, 0.06); flip(MK["she"], False); sad(T_("05_doug") - 0.35, (311.1, 293.7, 261.6), 0.42, 0.022)
ding(MK["mon"], 900, 0.04); flip(MK["mon"], False); at(MK["f"] + 0.03, thump(55, 0.3), 0.6); noise(MK["f"] + 0.25, 0.5, 300, 1800, 0.03, 0.05, 0.2)
save(("01_desk", "03_doug", "05_doug", "05_desk2"))
