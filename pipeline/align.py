"""Force-align the script to each tight voice line -> words.json [[start, end, word], ...] per line.
Uses torchaudio MMS_FA (CTC forced alignment), so caption words are exactly the script words and
timings come from the audio itself. Laughs and other tags become wildcard tokens that soak up the
non-word audio. Then prints a sync report against voice.wav energy.   python pipeline/align.py episodes/epXX"""
import json, re, subprocess, sys
import numpy as np, torch, torchaudio
from num2words import num2words

EP = sys.argv[1]
TM = json.load(open(f"{EP}/timing.json"))
RAW = {r[0]: r[1] for r in json.load(open(f"{EP}/lines.json"))}
B = torchaudio.pipelines.MMS_FA
model = B.get_model(with_star=True).eval()
DICT = B.get_dict(star="*")
SR = B.sample_rate


def pcm(f):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def spoken(word):
    """what the narrator actually says for a display word, letters only"""
    w = word.lower().replace("$", "")
    def num(m):
        n = m.group(0).replace(",", "")
        try:
            return " " + num2words(int(n)) + " "
        except Exception:
            return " "
    w = re.sub(r"[0-9][0-9,]*", num, w)
    w = w.replace("-", " ")
    return "".join(c for c in w if c in DICT or c == " ").split()


def tokens(text):
    """display words and the char groups to align; a tag becomes a '*' wildcard"""
    disp, groups, after_noise = [], [], set()
    noise = False
    for part in re.split(r"(\[[a-z ]+\])", text):
        if part.startswith("["):
            noise = noise or any(k in part for k in ("laugh", "sigh", "gasp", "cough", "breath", "scream"))
            groups.append(("*", None)); continue
        for w in part.split():
            sp = spoken(w)
            if not sp:
                if disp: disp[-1] += " " + w
                continue
            disp.append(w); groups.append(("".join(sp), len(disp) - 1))
            if noise:
                after_noise.add(len(disp) - 1); noise = False
            # stars between words also absorb breaths and ad-libs
            groups.append(("*", None))
    return disp, groups, after_noise


out = {}
for ln in TM:
    lid = ln["id"]
    wav = torch.from_numpy(pcm(f"{EP}/voice/tight/{lid}.wav"))[None]
    disp, groups, after_noise = tokens(RAW[lid])
    with torch.inference_mode():
        em, _ = model(wav)
    em = torch.log_softmax(em, -1)
    tgt = []
    spans_of = []
    for g, di in groups:
        ids = [DICT[c] for c in g]
        spans_of.append((len(tgt), len(tgt) + len(ids), di)); tgt += ids
    ali, sc = torchaudio.functional.forced_align(em, torch.tensor([tgt], dtype=torch.int32), blank=0)
    ali = ali[0].tolist()
    # token index -> frames (merge_tokens style walk)
    tok_frames, ti, prev = [[] for _ in tgt], -1, 0
    for f, a in enumerate(ali):
        if a == 0:
            prev = 0; continue
        if a != prev or ti < 0:
            ti += 1
        if ti < len(tgt):
            tok_frames[ti].append(f)
        prev = a
    sec = wav.shape[1] / em.shape[1] / SR
    words = []
    for a, b, di in spans_of:
        if di is None:
            continue
        fr = [f for k in range(a, b) for f in tok_frames[k]]
        s, e = (min(fr) * sec, (max(fr) + 1) * sec) if fr else (None, None)
        words.append([s, e, disp[di]])
    for i, w in enumerate(words):          # fill any gap from neighbours
        if w[0] is None:
            w[0] = words[i - 1][1] if i else 0.0
            w[1] = words[i + 1][0] if i + 1 < len(words) and words[i + 1][0] else w[0] + 0.2
    # CTC puts a word on its vowel; pull each start back to where its sound begins (a fricative or a shouted
    # onset after a pause), but never into a laugh or other non-word noise the script tagged
    x = wav[0].numpy()
    ldb = 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(320) / 320, "same")[::160] + 1e-12))   # 10 ms frames
    for i, w in enumerate(words):
        if i in after_noise:
            continue
        lo = max(words[i - 1][1] if i else 0.0, w[0] - 0.4)
        a, b = int(lo * 100), int(w[0] * 100)
        on = None
        for f in range(b, a, -1):
            if ldb[f] > -40 and ldb[f - 1] <= -40 and all(ldb[max(0, f - 6):f] <= -40):
                on = f / 100; break
        if on is not None and on < w[0]:
            w[0] = on
            if i:
                words[i - 1][1] = min(words[i - 1][1], on)
    out[lid] = [[round(s, 3), round(e, 3), w] for s, e, w in words]
    print(lid, " ".join(f"{w}@{s:.2f}" for s, e, w in out[lid]))
json.dump(out, open(f"{EP}/words.json", "w"), indent=0)

# sync report: every audible restart after a pause vs the caption word that starts there
raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f"{EP}/voice.wav", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
a = np.frombuffer(raw, np.float32)
db = 20 * np.log10(np.sqrt(np.convolve(a ** 2, np.ones(320) / 320, "same")[::160] + 1e-12))
diffs = []
for ln in TM:
    i0, i1 = int(ln["start"] * 100), int(ln["end"] * 100); loud = db[i0:i1] > -38
    starts = [ln["start"] + w[0] for w in out[ln["id"]]]
    noisy = [ln["start"] + out[ln["id"]][k][0] for k in tokens(RAW[ln["id"]])[2]]
    k = 0
    while k < len(loud):
        if loud[k]: k += 1; continue
        j = k
        while j < len(loud) and not loud[j]: j += 1
        if (j - k >= 12 or k == 0) and j < len(loud):
            t = (i0 + j) / 100; n = min(starts, key=lambda s: abs(s - t))
            if any(0 < q - t < 1.5 for q in noisy) and n - t > 0.15:
                print(f"  skip {ln['id']:12s} {t:6.2f}: tagged laugh/noise before the next word"); k = j; continue
            diffs.append(n - t)
            print(f"  sync {ln['id']:12s} speech {t:6.2f}  caption {n:6.2f}  {n - t:+.2f}")
        k = j
d = np.array(diffs)
print(f"SYNC median {np.median(d):+.3f}s  worst {d.min():+.2f}/{d.max():+.2f}s  n={len(d)}")
