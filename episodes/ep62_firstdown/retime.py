"""Insert deadpan pauses into voice.wav and shift timing/words to match.
writes voice_rt.wav, timing_rt.json, words_rt.json"""
import json, subprocess, os
import numpy as np
EP = os.path.dirname(os.path.abspath(__file__)); SR = 44100
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{EP}/voice.wav", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout
a = np.frombuffer(raw, np.int16).astype(np.float32)
tim = json.load(open(f"{EP}/timing.json")); wj = json.load(open(f"{EP}/words.json"))
_s0 = {v["id"]: v["start"] for v in tim}
words = [{"word": w_[2], "start": _s0[k] + w_[0], "end": _s0[k] + w_[1]} for k in [v["id"] for v in tim] for w_ in wj.get(k, [])]
# cut points (in original seconds) -> extra silence
cuts = []
st = {v["id"]: v for v in tim}
cuts.append(((st["04_fan"]["end"] + st["05_dick"]["start"]) / 2, 0.55))
rv = [w for w in words if st["06_review"]["start"] - 0.1 <= w["start"] <= st["06_review"]["end"] + 0.1]
he = [w for w in rv if w["word"].lower().strip(".,") == "he"][-1]
prev = rv[rv.index(he) - 1]
cuts.append(((prev["end"] + he["start"]) / 2, 0.75))
def gap_before(lid, g):
    prev_end = st[[v["id"] for v in tim][[v["id"] for v in tim].index(lid) - 1]]["end"]
    cuts.append(((prev_end + st[lid]["start"]) / 2, g))
for lid, g in (("05b_ads", 0.5), ("05c_pile", 0.25), ("07_wife", 0.8)):
    if lid in st: gap_before(lid, g)
cuts.sort()
def sh(t): return t + sum(g for c, g in cuts if t >= c)
out = []; last = 0
for c, g in cuts:
    i = int(c * SR); out.append(a[last:i]); out.append(np.zeros(int(g * SR), np.float32)); last = i
out.append(a[last:]); b = np.concatenate(out)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", f"{EP}/voice_rt.wav"], input=b.astype(np.int16).tobytes(), check=True)
for v in tim: v["start"], v["end"] = sh(v["start"]), sh(v["end"])
for w in words: w["start"], w["end"] = sh(w["start"]), sh(w["end"])
json.dump(tim, open(f"{EP}/timing_rt.json", "w"), indent=1); json.dump(words, open(f"{EP}/words_rt.json", "w"), indent=1)
print("cuts", cuts, "new len", len(b) / SR, "he at", sh(he["start"]))
