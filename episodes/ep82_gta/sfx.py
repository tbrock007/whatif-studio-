import numpy as np, soundfile as sf, json, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
TM = json.load(open(os.path.join(HERE, "timing.json"))); DUR = TM[-1]["end"] + 0.35
LS = {l["id"]: l["start"] for l in TM}
rng = np.random.default_rng(82)
out = np.zeros(int(DUR * SR))


def at(t, sig, gain=1.0):
    i = int(t * SR)
    n = min(len(sig), len(out) - i)
    if n > 0:
        out[i:i + n] += sig[:n] * gain


def env(n, a=0.005, d=0.1):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)


def lowpass(x, cut):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X[f > cut] *= np.exp(-(f[f > cut] - cut) / (cut * 0.3))
    return np.fft.irfft(X, len(x))


def bandpass(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(x))


def thump(freq=85, d=0.09):
    n = int(0.3 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * freq * t * (1 + 0.6 * np.exp(-t * 40))) * env(n, 0.002, d)
    s += lowpass(rng.normal(0, 1, n), 1500) * env(n, 0.001, 0.015) * 0.5
    return s


def whoosh(dur=0.35, lo=500, hi=4000):
    n = int(dur * SR)
    x = bandpass(rng.normal(0, 1, n), lo, hi)
    e = np.sin(np.pi * np.arange(n) / n) ** 2
    return x / np.abs(x).max() * e


n = len(out); T = np.arange(n) / SR


def whistle(t0, gain=0.13):
    m = int(0.5 * SR); tt = np.arange(m) / SR
    at(t0, np.sin(2 * np.pi * (2900 + 120 * np.sin(2 * np.pi * 35 * tt)) * tt) * np.minimum(1, tt / 0.02) * np.minimum(1, (0.5 - tt) / 0.05), gain)


def noise(t0, dur, lo, hi, gain, a=0.01, d=None):
    m = int(dur * SR); x = bandpass(rng.normal(0, 1, m), lo, hi); x /= np.abs(x).max() + 1e-9
    e = np.minimum(1, np.arange(m) / SR / a) * (np.exp(-np.arange(m) / SR / d) if d else np.minimum(1, (dur - np.arange(m) / SR) / 0.15))
    at(t0, x * e, gain)


def glass(t0, gain=0.2):
    for k in range(6):
        m = int(0.12 * SR)
        at(t0 + rng.uniform(0, 0.25), bandpass(rng.normal(0, 1, m), 3000, 11000) * env(m, 0.001, 0.04), gain * rng.uniform(0.5, 1))
        f = rng.uniform(2500, 6000); tt = np.arange(m) / SR
        at(t0 + rng.uniform(0, 0.3), np.sin(2 * np.pi * f * tt) * env(m, 0.001, 0.05), gain * 0.3)


def stomp(t0, gain=0.9):
    at(t0, thump(42, 0.25), gain); at(t0 + 0.01, thump(70, 0.12), gain * 0.5)
    noise(t0, 0.25, 80, 600, gain * 0.15, 0.002, 0.08)


def carhorn(t0, f=420, dur=0.35, gain=0.04):
    m = int(dur * SR); tt = np.arange(m) / SR
    s = np.sign(np.sin(2 * np.pi * f * tt)) * 0.5 + np.sign(np.sin(2 * np.pi * f * 1.26 * tt)) * 0.5
    at(t0, bandpass(s, 300, 3000) * np.minimum(1, tt / 0.01) * np.minimum(1, (dur - tt) / 0.03), gain)



def bounce(t0, gain=0.25, f=180):
    at(t0, thump(f, 0.07), gain)
    m = int(0.09 * SR); tt = np.arange(m) / SR
    at(t0, np.sin(2 * np.pi * (f * 2.2) * tt) * np.exp(-tt / 0.03), gain * 0.35)


def pop_(t0, gain=0.22):
    at(t0, thump(140, 0.05), gain); noise(t0, 0.12, 800, 4000, gain * 0.25, 0.001, 0.03)




def tone(t0, f, dur, gain, kind="sin"):
    m = int(dur * SR); tt = np.arange(m) / SR
    ph = f * tt
    s = (2 * (ph % 1) - 1) if kind == "saw" else (np.sign(np.sin(2 * np.pi * ph)) if kind == "sq" else np.sin(2 * np.pi * ph))
    at(t0, s * np.minimum(1, tt / 0.01) * np.minimum(1, (dur - tt) / 0.04), gain)


def punch(t0, big=1.0):
    at(t0 - 0.12, whoosh(0.16, 600, 3500), 0.25 * big)


def shatter(t0, gain):
    noise(t0, 0.9, 2500, 12000, gain, 0.001, 0.25)
    at(t0, thump(110, 0.1), gain * 1.5)

WJ = json.load(open(os.path.join(HERE, "words.json")))


def W(lid, word, nth=0):
    hits = [s for s, e, w in WJ.get(lid, []) if w.lower().strip(".,!?'\"") == word.lower()]
    return LS[lid] + hits[min(nth, len(hits) - 1)] if hits else LS[lid]


def ding(t0, f=2600, gain=0.08):
    m = int(1.2 * SR); tt = np.arange(m) / SR
    at(t0, (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 2.76 * tt)) * np.exp(-tt / 0.35), gain)


def clink(t0, gain=0.05):
    m = int(0.08 * SR); tt = np.arange(m) / SR
    at(t0, np.sin(2 * np.pi * rng.uniform(3500, 5200) * tt) * np.exp(-tt / 0.02), gain)



def click(t0, gain=0.08):
    noise(t0, 0.05, 2000, 9000, gain, 0.001, 0.012); at(t0 + 0.02, thump(900, 0.01), gain * 0.5)


def crowd(t0, dur, gain):
    noise(t0, dur, 300, 2500, gain, 0.3)


MK = json.load(open(os.path.join(HERE, "marks.json")))
T = lambda lid: LS[lid]
# music bed: low cruising funk, original line, sits under the voices
bpm = 100; beat = 60 / bpm; k = 0; tb = 0.05
RIFF = [55, 0, 55, 65.4, 0, 49, 55, 0]
while tb < DUR - 0.6:
    f = RIFF[k % 8]
    if f:
        tone(tb, f * 2, beat * 0.36, 0.03, "sin"); tone(tb, f * 4, beat * 0.16, 0.007, "saw")
    if k % 2 == 0:
        at(tb, thump(52, 0.07), 0.07)
    if k % 4 == 2:
        noise(tb, 0.1, 1200, 6000, 0.016, 0.001, 0.04)
    noise(tb + beat * 0.25, 0.04, 7000, 12000, 0.006, 0.001, 0.015)
    k += 1; tb += beat * 0.5
crowd(0, DUR, 0.022)


def starup(t0, n, g=1.0):
    for j, f in enumerate((660, 990)):
        tone(t0 + j * 0.07, f * 2 ** (n / 12), 0.16, 0.05 * g, "sin"); tone(t0 + j * 0.07, 2 * f * 2 ** (n / 12), 0.1, 0.012 * g, "sq")


def siren(t0, dur, gain, a=0.05, r=0.25):
    m = int(dur * SR); tt = np.arange(m) / SR
    f = 900 + 380 * np.sin(2 * np.pi * 1.6 * tt); ph = 2 * np.pi * np.cumsum(f) / SR
    at(t0, (np.sin(ph) + 0.3 * np.sin(2 * ph)) * np.minimum(1, tt / a) * np.minimum(1, (dur - tt) / r), gain)


def motor(t0, dur, f, gain, a=0.15, r=0.3):
    m = int(dur * SR); tt = np.arange(m) / SR
    ph = 2 * np.pi * np.cumsum(f * (1 + 0.25 * np.minimum(1, tt / 1.2))) / SR
    s = np.sin(ph) + 0.5 * np.sin(2 * ph + 1) + 0.3 * np.sin(5 * ph) * (0.6 + 0.4 * np.sin(2 * np.pi * 11 * tt))
    at(t0, s * np.minimum(1, tt / a) * np.minimum(1, (dur - tt) / r), gain)


def sw(t0, g=0.28):
    at(t0 - 0.2, whoosh(0.42, 500, 5000), g)


starup(W("00_hook", "star"), 0)
for j in range(5):
    starup(W("00_hook", "five") + 0.09 * j, j * 2)
tone(W("00_hook", "big"), 48, 1.0, 0.08)
for j, t0 in enumerate((W("01_ref", "one"), W("02_ref", "two"), MK["three"], W("03_ref", "four"), W("05_qb", "five"))):
    starup(t0 + (0.3 if j == 4 else 0), j * 2, 0.6 if j == 4 else 1.0)
whistle(T("01_pick") + 0.05, 0.05)
at(MK["rel"], whoosh(0.5, 400, 2500), 0.22); at(MK["cat"], thump(120, 0.07), 0.6); crowd(MK["cat"], 1.3, 0.08)
for w in MK["whips"]:
    sw(w)
t0 = T("03_cart")
while t0 < MK["hit"] - 0.6:                                  # running feet
    at(t0, thump(95, 0.03), 0.14); t0 += 0.28
stomp(MK["hit"], 0.55); at(MK["hit"], whoosh(0.4, 300, 2500), 0.25); at(MK["hit"] + 0.6, thump(75, 0.08), 0.5)
motor(MK["hit"] + 0.3, T("03_ref") - MK["hit"] - 0.3, 70, 0.035)
motor(T("03_ref"), T("04_qb") - T("03_ref") - 0.1, 78, 0.03, 0.6, 0.5)
motor(T("04_qb") - 0.12, MK["bonk"] - T("04_qb") + 0.12, 88, 0.04, 0.05, 0.05)
noise(MK["bonk"] - 0.2, 0.25, 1800, 3800, 0.05, 0.02)
stomp(MK["bonk"], 0.95); at(MK["bonk"] + 0.62, thump(70, 0.1), 0.55); crowd(MK["bonk"], 1.3, 0.07)
for j in range(9):
    noise(MK["bonk"] + 0.1 + j * 0.09, 0.06, 2500, 9000, 0.03, 0.002, 0.02)
siren(T("05_qb") + 0.7, T("05_big") - T("05_qb") - 0.7, 0.003, 0.6, 0.1)     # barely there: the whispered "that's five" has to land
noise(MK["burst"], 0.5, 1500, 9000, 0.22, 0.002, 0.14); stomp(MK["burst"], 0.8); crowd(MK["burst"], 1.8, 0.08)
siren(MK["burst"], T("06_nar") - MK["burst"] - 0.12, 0.03); motor(MK["burst"], T("06_nar") - MK["burst"] - 0.12, 80, 0.045, 0.02, 0.1)
noise(MK["poof"] - 0.35, 0.3, 2000, 8000, 0.05, 0.02, 0.1); pop_(MK["poof"], 0.35); at(MK["poof"] - 0.05, whoosh(0.3, 700, 5000), 0.2)
for j in range(5):
    pop_(MK["dis"] + 0.14 * j, 0.2); tone(MK["dis"] + 0.14 * j, 880 * 2 ** (-j * 2 / 12), 0.12, 0.04)
ding(W("08_ref", "completion"), 1560, 0.09); crowd(W("08_ref", "completion"), DUR - W("08_ref", "completion"), 0.09)
# duck everything under the whispered "five"
t5 = W("05_qb", "that's"); out *= np.interp(np.arange(len(out)) / SR, [t5 - 0.15, t5, t5 + 0.5, t5 + 0.65], [1, 0.25, 0.25, 1])
out = out / max(1.0, np.abs(out).max() / 0.9)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR)
print("sfx", len(out) / SR)
