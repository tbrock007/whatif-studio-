"""Chunks an episode's SHOTS into 40-frame render jobs -> plan.json.   python pipeline/plan.py episodes/<ep> [shot ...]"""
import json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kit"))
from edl import EDL
EP = sys.argv[1]; ONLY = sys.argv[2:]
src = open(f"{EP}/scene.py").read()
TM = json.load(open(f"{EP}/timing.json")); DUR = TM[-1]["end"] + 0.35
E = EDL(EP, DUR)
BEATS = json.load(open(f"{EP}/beats.json")) if os.path.exists(f"{EP}/beats.json") else {}
num = r'(DUR|[\d.]+|B\["\w+"\])'
shots = re.findall(r'\("(s\d\d\w*)", ' + num + ', ' + num, src)
def val(v):
    return v if v == "DUR" else (BEATS[v[3:-2]] if v.startswith("B[") else float(v))
shots = [(n, val(a), val(b)) for n, a, b in shots]
if not shots and os.path.exists(f"{EP}/shots.json"):      # scenes that time their shots from words.json export them here
    shots = [(n, a, "DUR" if b is None else b) for n, a, b in json.load(open(f"{EP}/shots.json"))]
plan = []
for n, a, b in shots:
    if ONLY and n not in ONLY:
        continue
    b = DUR if b == "DUR" else b
    nf = int(round((E.old_to_new(b) - E.old_to_new(a)) * 24))
    for f0 in range(0, nf, 40):
        plan.append([n, f0, min(nf, f0 + 40)])
json.dump(plan, open(f"{EP}/plan.json", "w"))
print(len(plan), "jobs,", sum(p[2] - p[1] for p in plan), "frames")
