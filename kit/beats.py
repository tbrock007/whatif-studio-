"""python3 ../../kit/beats.py   (inside the episode folder, last voice step, after tighten.py)
Adds a silent beat BEFORE chosen lines so a punchline gets its stare. beats.json: {"04_ref": 0.5}. Refuses to run twice."""
import hashlib, json, os, sys, soundfile as sf, numpy as np
md5 = lambda: hashlib.md5(open("voice.wav", "rb").read()).hexdigest()
if os.path.exists("beats.txt") and open("beats.txt").read().strip() == md5(): sys.exit("beats already in")
v, sr = sf.read("voice.wav"); T = json.load(open("timing.json")); B = json.load(open("beats.json")); out = []; p = 0; add = 0.0
for i, l in enumerate(T):
    d = B.get(l["id"], 0)
    if d:
        cut = int((T[i - 1]["end"] - add + d + l["start"]) / 2 * sr); out += [v[p:cut], np.zeros(int(d * sr))]; p = cut; add += d
    l["start"], l["end"] = round(l["start"] + add, 3), round(l["end"] + add, 3)
out.append(v[p:]); sf.write("voice.wav", np.concatenate(out), sr, subtype="PCM_16"); json.dump(T, open("timing.json", "w"), indent=1)
for f in ("beats.txt", "tightened.txt"): open(f, "w").write(md5())
print("added", round(add, 2), "s, ends", T[-1]["end"])
