"""python3 ../../kit/align_local.py   (inside the episode folder)   -> words.json, without GitHub
Same output as words.yml: {line id: [[start, end, word], ...]} in seconds from the start of each voice/tight line.
Needs: pip install sherpa-onnx soundfile numpy num2words, and the model folder (PARAKEET, default /tmp/ear/...parakeet...):
https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8.tar.bz2"""
import difflib, glob, json, os, re, subprocess
import numpy as np, sherpa_onnx as S
from num2words import num2words
D = os.environ.get("PARAKEET") or glob.glob("/tmp/ear/sherpa-onnx-nemo-parakeet*")[0]
R = S.OfflineRecognizer.from_transducer(f"{D}/encoder.int8.onnx", f"{D}/decoder.int8.onnx", f"{D}/joiner.int8.onnx", f"{D}/tokens.txt", num_threads=2, model_type="nemo_transducer")
key = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())


def load(p, sr=16000):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"], capture_output=True).stdout, np.int16).astype(np.float32) / 32768


def hear(x, sr=16000, pad=0.4):
    x = np.concatenate([np.zeros(int(pad * sr), np.float32), x, np.zeros(int(pad * sr), np.float32)]); s = R.create_stream(); s.accept_waveform(sr, x); R.decode_stream(s)
    out = []
    for tok, t in zip(s.result.tokens, s.result.timestamps):
        if tok.startswith(" ") or not out: out.append([t - pad, tok.strip()])
        else: out[-1][1] += tok
    res = []                                        # 48 -> forty eight, so numbers line up with the script
    for t, w in out:
        k = key(w); ws = re.split(r"[ -]", num2words(int(k))) if k.isdigit() else [w]
        res += [[t + 0.25 * i, q] for i, q in enumerate(ws)]
    return res


if __name__ == "__main__":
    W = {}
    for row in json.load(open("lines.json")):
        x = load(f"voice/tight/{row[0]}.wav"); dur = len(x) / 16000; h = hear(x); words = re.sub(r"\[.*?\]", "", row[1]).split()
        env = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, "same")); on = np.flatnonzero(env > 0.02); a0, b0 = (on[0] / 16000, on[-1] / 16000) if len(on) else (0, dur)
        st = [None] * len(words)
        for m in difflib.SequenceMatcher(None, [key(w) for w in words], [key(w) for _, w in h], autojunk=False).get_matching_blocks():
            for i in range(m.size): st[m.a + i] = max(0.0, h[m.b + i][0])
        hit = sum(s is not None for s in st)
        if st[0] is None: st[0] = a0
        k = 0
        while k < len(st):                          # words it misheard share the gap between good neighbours, by length
            if st[k] is None:
                j = k
                while j < len(st) and st[j] is None: j += 1
                lo = st[k - 1]; hi = st[j] if j < len(st) else b0; ln = [len(words[q]) + 1 for q in range(k - 1, j)]
                for q in range(k, j): st[q] = lo + (hi - lo) * sum(ln[:q - k + 1]) / sum(ln)
                k = j
            k += 1
        W[row[0]] = [[round(s, 3), round(min(max(s + 0.08, (st[i + 1] if i + 1 < len(st) else b0) - 0.02), s + 1.1), 3), w] for i, (s, w) in enumerate(zip(st, words))]
        print(f"{row[0]:12s} {hit}/{len(words)} heard: {' '.join(w for _, w in h)}")
    json.dump(W, open("words.json", "w"))
