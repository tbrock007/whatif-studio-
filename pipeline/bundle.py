"""Split an episode's plan.json into N balanced bundles for parallel CPU runners.
   python pipeline/bundle.py episodes/<ep> <N>  -> JSON list of {"i": k, "spec": "shot:f0:f1,..."}"""
import json, sys

ep, n = sys.argv[1], int(sys.argv[2])
plan = json.load(open(f"{ep}/plan.json"))
total = sum(b - a for _, a, b in plan)
bundles, cur, acc = [], [], 0
for c in plan:
    cur.append(c); acc += c[2] - c[1]
    if acc >= total / n and len(bundles) < n - 1:
        bundles.append(cur); cur, acc = [], 0
if cur:
    bundles.append(cur)
print(json.dumps([{"i": k, "spec": ",".join(f"{s}:{a}:{b}" for s, a, b in bb)} for k, bb in enumerate(bundles)]))
