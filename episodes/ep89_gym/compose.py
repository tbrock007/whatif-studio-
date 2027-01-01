import os, sys; BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(BASE, "..", "..", "kit"))
exec(compile(open(os.path.join(BASE, "..", "..", "kit", "compose_base.py")).read(), "compose_base.py", "exec"))
TAG = dict(doug=("DOUG", (200, 210, 225)), desk=("FRONT DESK", (255, 120, 190)), fullback=("FULLBACK", (255, 180, 60)), gran=("GRANDMA", (190, 130, 255)))


def overlays(img, t):
    title(img, t, [("WHAT IF YOU HAD TO", WHITE, 0.0, 84), ("BEAT AN NFL DEFENSE", GOLD_, 0.0, 84), ("TO CANCEL THE GYM?!", (235, 60, 60), Wt("00_hook", "cancel") - 0.05, 84)])
    chips(img, t, [[("hit1", "YEARS LEFT: 1", BAD), ("year2", "YEARS LEFT: 2", BAD), ("joined", "YEARS LEFT: 3", BAD), ("years", "YEARS LEFT: 11", BAD), ("td2", "FREE?!", OK_), ("she", "YEARS LEFT: ???", ODD), ("mon", "YEARS LEFT: FOREVER", BAD)]])
    tags(img, t, TAG); stamp(img, t, MK["hit2"], LS["02_doug"] - 0.12, "DENIED", RED_, y=480, size=180, rot=-5); stamp(img, t, MK["td2"], MK["td2"] + 1.1, "TOUCHDOWN", (150, 60, 220), y=480, size=150, rot=-4); stamp(img, t, MK["years"], LE["03_years"] - 2.3, "11 YEARS LATER", (60, 60, 75), y=480, size=110, rot=0)


if __name__ == "__main__": main(overlays)
