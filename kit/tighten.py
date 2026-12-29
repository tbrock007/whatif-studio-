"""python3 ../../kit/tighten.py   (run inside the episode folder)
Shortens silences inside voice.wav and moves timing.json and words.json to match.
Run after voice.yml AND words.yml: words.yml aligns the untrimmed takes, so trimming first makes captions drift.
Longer pauses to protect go in tighten.json, e.g. {"02_qb": 0.3}. Safe to run twice: a trimmed file is left alone."""
import hashlib, json, os, sys, soundfile as sf, numpy as np
MARK = "tightened.txt"; md5 = lambda: hashlib.md5(open("voice.wav", "rb").read()).hexdigest()
if not os.path.exists("words.json"):
    sys.exit("no words.json yet: run words.yml first")
if os.path.exists(MARK) and open(MARK).read().strip() == md5():
    sys.exit("already tightened, nothing to do")
v, sr = sf.read("voice.wav"); T = json.load(open("timing.json")); n = int(0.02 * sr)
db = np.array([20 * np.log10(np.sqrt((v[i:i + n] ** 2).mean()) + 1e-6) for i in range(0, len(v) - n, n)])
KEEP = json.load(open("tighten.json")) if os.path.exists("tighten.json") else {}; cuts = []
for l in T:
    k = int(l["start"] / 0.02); e = int(l["end"] / 0.02); run = None
    for i in range(k, e + 1):
        if i < e and db[i] < -42:
            run = i if run is None else run
        elif run is not None:
            d = (i - run) * 0.02; keep = KEEP.get(l["id"], 0.1)
            if d > keep + 0.05 and i < e and run > k:
                cuts.append((run * 0.02 + keep / 2, d - keep))
            run = None
out = []; p = 0; f = int(0.004 * sr); ramp = np.linspace(0, 1, f)
for a, d in cuts:
    out.append(v[p:int(a * sr)].copy()); p = int((a + d) * sr)
out.append(v[p:].copy())
for i, o in enumerate(out):
    if i: o[:f] *= ramp
    if i < len(out) - 1: o[-f:] *= ramp[::-1]
mv = lambda t: t - sum(min(d, max(0, t - a)) for a, d in cuts)
WJ = json.load(open("words.json"))
for l in T:
    o = l["start"]; WJ[l["id"]] = [[round(mv(o + a) - mv(o), 3), round(mv(o + b) - mv(o), 3), w] for a, b, w in WJ.get(l["id"], [])]
    l["start"], l["end"] = round(mv(l["start"]), 3), round(mv(l["end"]), 3); l["pauses"] = []
sf.write("voice.wav", np.concatenate(out), sr, subtype="PCM_16"); json.dump(T, open("timing.json", "w"), indent=1); json.dump(WJ, open("words.json", "w"))
print("cut", round(sum(d for _, d in cuts), 2), "s in", len(cuts), "places, ends", T[-1]["end"])
open(MARK, "w").write(md5())
