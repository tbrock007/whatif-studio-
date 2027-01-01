import os; HERE = os.path.dirname(os.path.abspath(__file__)); SEED = 88
exec(compile(open(os.path.join(HERE, "..", "..", "kit", "sfx_base.py")).read(), "sfx_base.py", "exec"))
music([98.0, 0, 130.8, 98.0, 0, 146.8, 130.8, 110.0], 126, dead=[(T_("06_w") - 0.1, T_("07_coach") - 0.1)], up=[(MK["td"], T_("05_half"))])
room([n for n in SH if n not in ("s_short", "s_doc", "s_29", "s_line", "s_measure")]); room(("s_short", "s_doc", "s_29", "s_line", "s_measure"), 100, 300, 0.02)
for j in range(3): noise(SH["s_short"][0] + 0.25 + 0.3 * j, 0.06, 2500, 7000, 0.03, 0.002, 0.02)              # the seat creaks
at(MK["boo"], thump(190, 0.05), 0.5); click(MK["boo"] + 0.02, 0.1); flip(MK["boo"] + 0.03, False)
a, b = SH["s_snap"]; steps(a, b, 0.11, 0.3); whistle(a, 0.05); tackle(MK["hit"], 0.9); click(W("03_no", "buckled"), 0.16); click(W("03_no", "buckled") + 0.08, 0.1)
tt = T_("03_lb")
while tt < MK["btn"]: click(tt, 0.07); noise(tt + 0.05, 0.1, 300, 1400, 0.03, 0.01, 0.05); tt += 0.23
at(MK["fall"] - 0.05, thump(60, 0.15), 0.55); crowd(MK["td"], 1.4, 0.15); stomp(MK["td"], 0.4); flip(MK["td"], True); a = MK["sip"] + 0.1
for j in range(5): noise(a + 0.09 * j, 0.07, 900, 3200, 0.05, 0.01, 0.04)                                          # slurp
ding(MK["line"], 1200, 0.03); steps(T_("05_half"), T_("05_half") + 2.4, 0.3, 0.12); tone(T_("05_lb") + 0.1, 300, 0.5, 0.012, "saw"); flip(MK["three"], False)
a, b = SH["s_all"][0], SH["s_reach"][1]; tt = a + 0.2
while tt < b - 0.1: noise(tt, 0.08, 400, 1500, 0.03, 0.01, 0.04); tt += 0.27
a, b = SH["s_tues"]; noise(a, b - a, 200, 700, 0.03, 0.3)
for j in range(4): tone(a + 0.3 + 0.55 * j, 3900, 0.07, 0.01, "sin"); tone(a + 0.4 + 0.55 * j, 3900, 0.05, 0.01, "sin")   # crickets
sad(T_("07_qb") - 0.05, (311.1, 293.7), 0.4, 0.02); stomp(MK["half"], 0.5); whistle(LE["07_coach"] + 0.02, 0.05)
save(("06_w", "05_lb", "07_qb"))
