import os, sys; BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(BASE, "..", "..", "kit"))
exec(compile(open(os.path.join(BASE, "..", "..", "kit", "compose_base.py")).read(), "compose_base.py", "exec"))
TAG = dict(coach=("COACH", (255, 120, 120)), oc=("COORDINATOR", (255, 180, 60)), hotdog=("HOT DOG GUY", (255, 210, 60)), owner=("OWNER", (190, 200, 225)))


def overlays(img, t):
    title(img, t, [("WHAT IF A COACH", WHITE, 0.0, 88), ("GOT FIRED THE SECOND", GOLD_, 0.0, 78), ("HE F*CKED UP?!", (235, 60, 60), Wt("00_hook", "fucked") - 0.05, 88)])
    chips(img, t, [[("c1", "HEAD COACH #1", NEU), ("c2", "HEAD COACH #2", NEU), ("masc", "COACH #3: PICKLE", OK_), ("hot", "COACH #4: HOT DOG GUY", OK_), ("d4", "HEAD COACH: NOBODY", BAD), ("hs", "COACH #5: THE OWNER", ODD), ("d5", "HEAD COACH: NOBODY", BAD)]])
    tags(img, t, TAG); stamp(img, t, MK["d1"] + 0.05, MK["d1"] + 0.85, "FIRED", RED_, y=480, size=200, rot=-5); stamp(img, t, MK["d2"], MK["d2"] + 0.42, "FIRED", RED_, y=480, size=200, rot=4)
    stamp(img, t, MK["best"] + 0.25, LE["03_mascot"] + 0.05, "4-0", (40, 160, 70), y=400, size=190, rot=-4); stamp(img, t, MK["d3"] - 0.02, MK["d3"] + 0.3, "FIRED", RED_, y=480, size=200, rot=-5)
    stamp(img, t, MK["td"], MK["td"] + 1.05, "TOUCHDOWN", (210, 40, 50), y=420, size=150, rot=-4); stamp(img, t, MK["sev"] + 0.1, MK["one"] + 1.2, "70-0", (210, 40, 50), y=420, size=190, rot=3); stamp(img, t, MK["d4"] + 0.05, LS["06_n"] - 0.1, "FIRED", RED_, y=480, size=200, rot=5); stamp(img, t, MK["d5"] + 0.2, 99, "FIRED", RED_, y=480, size=210, rot=-5)


if __name__ == "__main__": main(overlays)
