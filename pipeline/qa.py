"""Free pre-render check: steps through every shot at 8 fps WITHOUT rendering and flags cars that overlap.
python3 pipeline/qa.py episodes/<ep>      (needs the episode's cars registered in scene.CARS or found as street.Car globals)"""
import sys, os, runpy, math
EP = os.path.abspath(sys.argv[1])
sys.argv = [os.path.join(EP, "scene.py"), "plan"]
os.chdir(EP)
g = runpy.run_path(os.path.join(EP, "scene.py"), run_name="qa")
try:
    import street
    cars = [v for v in g.values() if isinstance(v, street.Car)] + list(g.get("POOL", []))
except Exception:
    cars = []
cars = list({id(c): c for c in cars}.values())
from goof import Goof
people = [v for v in g.values() if isinstance(v, Goof)]
bad = {}
def box(c):
    x, y = c.root.location.x, c.root.location.y
    a = c.root.rotation_euler.z
    hx, hy = c.W / 2 * 0.9, c.L / 2 * 0.9
    if abs(math.sin(a)) > 0.7:
        hx, hy = hy, hx
    return x - hx, x + hx, y - hy, y + hy
for name, a, b, fn, st in g["SHOTS"]:
    t = a
    while t < b:
        fn(t)
        for i in range(len(people)):       # two people standing inside each other (walk-throughs)
            for j in range(i + 1, len(people)):
                a_, b_ = people[i].root.location, people[j].root.location
                if abs(a_.z) < 0.05 and abs(b_.z) < 0.05 and a_.y > -50 and b_.y > -50 and (a_.xy - b_.xy).length < 0.5:
                    bad.setdefault((name, people[i].root.name, people[j].root.name), []).append(round(t, 2))
        live = [c for c in cars if c.root.location.y > -250 and abs(c.root.location.x) < 200]
        bx = [box(c) for c in live]
        import bpy
        cam = bpy.context.scene.camera.location
        if g.get("WORLD_CFG", {}).get("set", "arena") == "arena" and (abs(cam.x) > 9.2 or cam.y > 17.0 or cam.z > 14):
            bad.setdefault((name, "CAMERA", "outside the arena floor"), []).append(round(t, 2))
        for c, (x0, x1, y0, y1) in zip(live, bx):
            if x0 - 0.3 < cam.x < x1 + 0.3 and y0 - 0.3 < cam.y < y1 + 0.3 and cam.z < 2.6:
                bad.setdefault((name, "CAMERA", c.root.name), []).append(round(t, 2))
        for i in range(len(live)):
            for j in range(i + 1, len(live)):
                A, B = bx[i], bx[j]
                if A[0] < B[1] and B[0] < A[1] and A[2] < B[3] and B[2] < A[3]:
                    k = (name, live[i].root.name, live[j].root.name)
                    bad.setdefault(k, []).append(round(t, 2))
        t += 1 / 8
if not bad:
    print("QA OK: no overlapping cars")
for (n, p, q), ts in sorted(bad.items()):
    print(f"OVERLAP {n}: {p} x {q} at t={ts[0]}..{ts[-1]} ({len(ts)} samples)")
