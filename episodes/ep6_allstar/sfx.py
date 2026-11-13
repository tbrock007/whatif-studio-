import numpy as np, soundfile as sf, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
TM = json.load(open(os.path.join(HERE, "timing.json"))); DUR = TM[-1]["end"] + 0.35
rng = np.random.default_rng(3)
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


def tone(freq, dur, d=0.25):
    n = int(dur * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(4 * np.pi * freq * t)) * env(n, 0.003, d)


B = json.load(open(os.path.join(HERE, "beats.json")))
n = len(out); T = np.arange(n) / SR
crowd = bandpass(rng.normal(0, 1, n), 250, 2400); crowd /= np.abs(crowd).max()
e = np.full(n, 0.08)
def swell(t0, amp, rise=0.3, decay=2.0):
    return amp * np.clip((T - t0) / rise, 0, 1) * np.exp(-np.clip(T - t0 - rise, 0, None) / decay)
def ooh(t0, amp, w=0.6):
    return amp * np.exp(-((T - t0) / w) ** 2)
e += ooh(B["gary_in"] + 0.5, 0.3) + swell(B["luka_blow"] + 0.7, 0.5) + swell(B["wemby_blow"] + 0.3, 0.5, 0.3, 3.0) \
     + ooh(B["jokic_layup"] + 0.9, 0.3) + swell(B["dual_blow"], 0.6, 0.3, 3.0) + swell(B["final"] + 0.1, 0.5)
out += crowd * (0.75 + 0.25 * np.sin(T * 0.7)) * e


def blower(t0, t1, gain=0.22):
    m = int((t1 - t0) * SR); tt = np.arange(m) / SR
    f = 110 + 10 * np.sin(tt * 3)
    eng = lowpass(np.sign(np.sin(2 * np.pi * f * tt)) * 0.5 + np.sin(2 * np.pi * 2 * f * tt) * 0.3, 2200)
    air = bandpass(rng.normal(0, 1, m), 600, 7000); air /= np.abs(air).max()
    at(t0, (eng * 0.6 + air * 0.8) * np.minimum(1, tt / 0.15) * np.minimum(1, (t1 - t0 - tt) / 0.2), gain)


# dribbles, swishes, the blowers
for k in range(int((B["luka_shot"] - 0.5 - B["s02"]) * 1.6)):
    at(B["s02"] + k / 1.6, thump(120, 0.05), 0.35)
at(B["luka_shot"], whoosh(0.4, 800, 5000), 0.3)
blower(B["luka_blow"] - 0.3, B["luka_blow"] + 1.4)
at(B["luka_blow"] + 0.8, thump(160, 0.04), 0.9)        # ball to the face
blower(B["wemby_blow"] - 0.2, B["s04"] - 0.1, 0.25)
at(B["wemby_dunk"], thump(90, 0.08), 0.5)
blower(B["jokic_in"], B["jokic_layup"] + 0.6, 0.2)
at(B["jokic_layup"] + 0.9, whoosh(0.25, 2000, 7000), 0.25)
blower(B["dual_blow"], B["s06"] - 0.2, 0.3); blower(B["dual_blow"] + 0.05, B["s06"] - 0.2, 0.2)
for k in range(5):
    at(B["dual_blow"] + 0.25 * k + 1.5, thump(70, 0.15), 0.6)  # landing in the seats
blower(B["trophy_off"], B["trophy_off"] + 1.8, 0.22)
for k, f in enumerate((523, 659, 784, 1047)):                  # MVP fanfare
    at(B["final"] + 0.1 + 0.15 * k, tone(f, 0.4, 0.3), 0.12)
out = np.clip(out, -1, 1)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR)
print("ok", len(out) / SR)
