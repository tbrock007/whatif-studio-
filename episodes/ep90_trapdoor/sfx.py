import os; HERE = os.path.dirname(os.path.abspath(__file__)); SEED = 90
exec(compile(open(os.path.join(HERE, "..", "..", "kit", "sfx_base.py")).read(), "sfx_base.py", "exec"))
music([98.0, 0, 98.0, 116.5, 0, 98.0, 130.8, 123.5], 128, dead=[(T_("03_mascot") + 0.2, MK["best"]), (MK["dent"] + 0.35, MK["dd"]), (T_("06_n") - 0.1, DUR)], up=[(MK["td"], T_("05_hd"))])
room(list(SH), 300, 2200, 0.016)


def hatch(t0, fall=True, g=1.0):
    """latch, two doors swinging down, and a long way to the bottom"""
    click(t0 - 0.05, 0.12 * g); stomp(t0, 0.6 * g); at(t0 + 0.06, thump(75, 0.1), 0.3 * g)
    if not fall: return
    n = 9
    for k in range(n): tone(t0 + 0.14 + k * 0.05, 1150 * 0.9 ** k, 0.055, 0.03)
    at(t0 + 0.95, thump(48, 0.3), 0.32); noise(t0 + 0.95, 0.3, 100, 600, 0.03, 0.01, 0.2)


crowd(0.0, 1.0, 0.06); ding(W("00_hook", "fucked"), 1300, 0.04); hatch(MK["trap"]); steps(MK["close"] - 0.25, MK["close"] + 0.1, 0.12, 0.22); ding(MK["job"], 1760, 0.05)
hatch(MK["d1"] - 0.06, g=0.25); flip(MK["d1"] + 0.15, False); crowd(MK["head"], 1.0, 0.07); hatch(MK["d2"]); ding(MK["pick"], 700, 0.05); noise(SH["s_nothing"][0] + 0.2, 1.7, 2500, 6000, 0.006, 0.3, 0.3)
crowd(MK["best"], 2.2, 0.12); flip(MK["best"] + 0.25, True); at(MK["cart"], whoosh(0.7, 400, 2600), 0.14); hatch(MK["d3"], True)
at(MK["hot"] - 0.32, whoosh(0.3, 900, 4000), 0.1); stomp(MK["hot"], 0.4); ding(MK["hot"] + 0.05, 1500, 0.05); at(MK["td"] - 0.35, whoosh(0.32, 700, 3500), 0.14); at(MK["td"], thump(140, 0.05), 0.35); crowd(MK["td"], 1.5, 0.13); flip(MK["td"] + 0.1, True)
noise(SH["s_again"][0] + 0.12, 0.2, 900, 3800, 0.03, 0.02, 0.15); a, b = SH["s_seventy"]
for k in range(7):
    q = a + 0.22 + 0.36 * k
    if q < b: at(q, thump(140, 0.05), 0.3); ding(q, 900 * 1.1 ** k, 0.03)
crowd(a, b - a, 0.12); ding(MK["dent"], 1568, 0.04); hatch(MK["d4"]); flip(MK["d4"] + 0.15, False)
noise(SH["s_look"][0] + 0.2, 1.6, 200, 900, 0.008, 0.4, 0.4); stomp(SH["s_look"][0] + 0.85, 0.3); at(MK["clo"] + 0.3, thump(50, 0.3), 0.35); at(MK["hs"] - 0.3, whoosh(0.28, 900, 4000), 0.1); stomp(MK["hs"], 0.4); flip(MK["hs"], False)
hatch(MK["d5"])
save(("01_bye", "04_hd2", "04_n", "06_n", "03_mascot"))
