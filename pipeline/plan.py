"""Chunks an episode's SHOTS into 40-frame render jobs -> plan.json.   python pipeline/plan.py episodes/<ep> [shot ...]"""
import json, re, sys
EP = sys.argv[1]; ONLY = sys.argv[2:]
src = open(f"{EP}/scene.py").read()
TM = json.load(open(f"{EP}/timing.json")); DUR = TM[-1]["end"] + 0.35
shots = re.findall(r'\("(s\d\d\w*)", ([\d.]+), (DUR|[\d.]+)', src)
plan = []
for n, a, b in shots:
    if ONLY and n not in ONLY:
        continue
    a = float(a); b = DUR if b == "DUR" else float(b)
    nf = int(round((b - a) * 24))
    for f0 in range(0, nf, 40):
        plan.append([n, f0, min(nf, f0 + 40)])
json.dump(plan, open(f"{EP}/plan.json", "w"))
print(len(plan), "jobs,", sum(p[2] - p[1] for p in plan), "frames")
