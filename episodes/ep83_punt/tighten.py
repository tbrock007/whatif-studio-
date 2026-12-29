"""python3 tighten.py: shortens silences inside voice.wav and moves timing.json to match. Run once, after voice.yml and before words.yml."""
import json, soundfile as sf, numpy as np
v, sr = sf.read("voice.wav"); T = json.load(open("timing.json")); n = int(0.02 * sr)
db = np.array([20 * np.log10(np.sqrt((v[i:i + n] ** 2).mean()) + 1e-6) for i in range(0, len(v) - n, n)])
KEEP = {"02_qb": 0.3, "07_donny": 0.24}; cuts = []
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
for l in T:
    l["start"], l["end"] = round(mv(l["start"]), 3), round(mv(l["end"]), 3); l["pauses"] = []
sf.write("voice.wav", np.concatenate(out), sr, subtype="PCM_16"); json.dump(T, open("timing.json", "w"), indent=1)
print("cut", round(sum(d for _, d in cuts), 2), "s in", len(cuts), "places, ends", T[-1]["end"])
