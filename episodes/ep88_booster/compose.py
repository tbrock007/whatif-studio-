import os, sys; BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(BASE, "..", "..", "kit"))
exec(compile(open(os.path.join(BASE, "..", "..", "kit", "compose_base.py")).read(), "compose_base.py", "exec"))
TAG = dict(qb=("QB", (255, 150, 60)), doc=("TEAM DOCTOR", (240, 245, 250)), lb=("LINEBACKER", (110, 170, 255)), coach=("COACH", (255, 205, 60)))


def overlays(img, t):
    title(img, t, [("WHAT IF YOUR QB", WHITE, 0.0, 100), ("FAILED THE", GOLD_, 0.0, 110), ("BOOSTER SEAT TEST?!", (235, 60, 60), Wt("00_hook", "booster") - 0.05, 90)])
    chips(img, t, [[("hit", "SACKS: 0", OK_), ("btn", "SACKS: STILL 0", OK_)], [("boo", "BOOSTERS: 1", NEU), ("line", "BOOSTERS: 6", NEU), ("sh", "BOOSTERS: 7", NEU), ("three", "BOOSTERS: 22", BAD), ("half", "BOOSTERS: 23", BAD)]])
    tags(img, t, TAG); stamp(img, t, MK["td"], LS["04_qb"] - 0.12, "TOUCHDOWN", (230, 120, 20), y=470, size=150, rot=-4); stamp(img, t, MK["tues"], LE["06_w"] + 0.15, "0 - 0", (60, 60, 75), y=470, size=170, rot=3); stamp(img, t, MK["boo"] + 0.05, LE["01_doc"] + 0.1, "FAILED", RED_, y=470, size=170, rot=-5)


if __name__ == "__main__": main(overlays)
