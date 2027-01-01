import os; HERE = os.path.dirname(os.path.abspath(__file__)); SEED = 91
exec(compile(open(os.path.join(HERE, "..", "..", "kit", "sfx_base.py")).read(), "sfx_base.py", "exec"))
music([130.8, 0, 164.8, 130.8, 0, 196.0, 174.6, 0], 118, dead=[(T_("03_n") - 0.15, T_("04_n") - 0.05), (T_("04_mach") - 0.1, T_("04_n2")), (T_("05_ref") - 0.3, DUR)])
room(list(SH), 120, 900, 0.02)


def beep(t0, g=0.05): tone(t0, 1318, 0.09, g)


def err(t0, n=3):
    for k in range(n): tone(t0 + 0.2 * k, 880, 0.1, 0.03, "sq"); tone(t0 + 0.2 * k + 0.1, 660, 0.1, 0.03, "sq")


def hired(t0): stomp(t0, 0.4); tone(t0 + 0.05, 523, 0.1, 0.03); tone(t0 + 0.15, 392, 0.22, 0.03)


beep(0.35); at(MK["flag"], whoosh(0.25, 900, 5000), 0.14); flagdrop(MK["flag"] + 0.3); err(MK["flag"] + 0.3, 2); hired(MK["work"]); beep(T_("01_mach") - 0.1); err(LE["01_mach"] - 0.05, 2)
whistle(MK["ill"] - 0.3, 0.08); at(MK["ill"] - 0.28, whoosh(0.25, 500, 3000), 0.16); at(MK["throw"], whoosh(0.22, 900, 5000), 0.14); flagdrop(MK["throw"] + 0.3); hired(MK["w1"])
beep(MK["beer"] + 0.2); err(MK["m2"] - 0.25, 1); stomp(MK["dd"], 0.25); whistle(MK["delay"] - 0.16, 0.06); hired(MK["w2"])
steps(SH["s_gran"][0], MK["gran"] - 0.1, 0.24, 0.28); at(MK["gran"], thump(50, 0.35), 0.4)
for k in range(12): beep(MK["tw"] + 0.1 * k, 0.022)
at(MK["card"] - 0.02, thump(180, 0.06), 0.25); tone(MK["ask"] - 0.6, 62, 2.6, 0.03); ding(MK["mo"] + 0.1, 1568, 0.05); at(MK["mo"], thump(55, 0.3), 0.4)
crowd(MK["und"], 2.8, 0.13); flip(MK["und"] + 0.3, True); err(MK["m3"] - 0.3, 1); err(LE["04_mach"], 2); at(MK["uref"], thump(55, 0.3), 0.4); hired(MK["w3"])
sad(T_("05_ref") - 0.55, (293.7, 277.2), 0.28, 0.02); at(MK["all"] - 0.06, whoosh(0.3, 400, 2600), 0.18)
for k in range(6): click(MK["all"] + 0.14 + 0.05 * k, 0.05)
ding(MK["coat"] + 0.25, 1760, 0.05); stomp(LE["05_gran"] + 0.05, 0.55); err(LE["05_gran"] + 0.2, 3)
save(("03_n", "03_gran", "05_gran", "05_ref"))
