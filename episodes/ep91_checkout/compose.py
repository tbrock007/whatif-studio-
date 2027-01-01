import os, sys; BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(BASE, "..", "..", "kit"))
exec(compile(open(os.path.join(BASE, "..", "..", "kit", "compose_base.py")).read(), "compose_base.py", "exec"))
TAG = dict(machine=("SELF CHECKOUT", (90, 220, 215)), ref=("REF", (245, 220, 60)), guy=("AVOCADO GUY", (255, 170, 80)), dad=("DAD", (150, 195, 245)), gran=("GRANDMA", (205, 140, 240)))


def overlays(img, t):
    title(img, t, [("WHAT IF", WHITE, 0.0, 92), ("SELF-CHECKOUT", GOLD_, Wt("00_hook", "self-checkout") - 0.05, 92), ("HAD A REF?!", (235, 60, 60), Wt("00_hook", "ref") - 0.05, 92)])
    chips(img, t, [[("m1", "EMPLOYEES: 0", NEU), ("w1", "EMPLOYEES: 1", BAD), ("w2", "EMPLOYEES: 2", BAD), ("w3", "EMPLOYEES: 3", BAD), ("coat", "STOLEN STEAKS: 24", ODD)]])
    tags(img, t, TAG); stamp(img, t, MK["ill"], MK["ill"] + 1.2, "ILLEGAL", (240, 170, 20), y=430, size=170, rot=-5); stamp(img, t, MK["w1"], MK["w1"] + 0.95, "HIRED", (30, 140, 90), y=430, size=190, rot=5); stamp(img, t, MK["delay"], MK["w2"] - 0.2, "FLAG", (240, 170, 20), y=430, size=190, rot=-4)
    stamp(img, t, MK["w2"], MK["w2"] + 0.62, "HIRED", (30, 140, 90), y=430, size=190, rot=4); stamp(img, t, MK["und"] + 0.3, MK["m3"] - 0.2, "39-0", (150, 60, 190), y=430, size=200, rot=-4); stamp(img, t, MK["w3"], MK["w3"] + 1.1, "HIRED", (30, 140, 90), y=430, size=190, rot=-5)


if __name__ == "__main__": main(overlays)
