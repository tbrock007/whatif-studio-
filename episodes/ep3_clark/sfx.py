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


def clink():
    n = int(0.25 * SR); t = np.arange(n) / SR
    fs = rng.uniform(1800, 3200)
    return sum(np.sin(2 * np.pi * fs * k * t) / k for k in (1, 2.76, 5.4)) * env(n, 0.001, 0.05)



n = len(out); T = np.arange(n) / SR
# moon bed: low drone + faint radio hiss (no crowd in space)
drone = (np.sin(2 * np.pi * 55 * T) * 0.5 + np.sin(2 * np.pi * 82.5 * T) * 0.3) * (0.6 + 0.4 * np.sin(T * 0.4))
hiss = bandpass(rng.normal(0, 1, n), 1500, 6000); hiss /= np.abs(hiss).max()
out += drone * 0.035 + hiss * 0.012


def quindar(t0):   # NASA radio beep
    at(t0, tone(2525, 0.25, 0.2), 0.12)


for t0 in (10.75, 21.3, 33.7, 46.85, 56.5, 69.0):
    quindar(t0)


def dribbles(t0, t1, freq):
    k = 0
    while t0 + (k + 0.5) / freq < t1:
        at(t0 + (k + 0.5) / freq, thump(70, 0.12), 0.35); k += 1


dribbles(0.0, 17.3, 1.1); dribbles(21.2, 23.9, 1.1); dribbles(33.6, 38.6, 1.1)
# astronaut drops a ball: slooow landing
at(21.0, thump(60, 0.15), 0.3)
# shot one: release + long whoosh away
at(24.3, whoosh(0.35, 700, 4000), 0.3); at(27.5, whoosh(1.2, 400, 2500), 0.3); at(29.4, whoosh(2.5, 300, 1800), 0.18)
# shot two: chest pass, landing thud, slow moon bounces
at(39.0, whoosh(0.3, 700, 4000), 0.3); at(42.2, thump(45, 0.3), 0.8)
for k, tt in enumerate([44.3, 45.9, 47.2]):
    at(tt, thump(55, 0.2), 0.5 * 0.75 ** k)
# backing up: footsteps
for k in range(14):
    at(47.0 + k * 0.3, thump(110, 0.04), 0.15)
# deep breath + release
at(57.0, bandpass(rng.normal(0, 1, int(1.2 * SR)), 300, 1500) * np.sin(np.linspace(0, np.pi, int(1.2 * SR))) ** 2, 0.15)
at(59.9, whoosh(0.4, 600, 4000), 0.35)
for tt in (60.94, 62.3, 64.4):
    at(tt, tone(1500, 0.06, 0.03), 0.15)
# THE SWISH + astronauts losing it (radio cheers = bandpassed noise swells)
at(65.45, whoosh(0.5, 2500, 9000), 0.55); at(66.2, thump(90, 0.08), 0.35)
m = int(3.5 * SR); ch = bandpass(rng.normal(0, 1, m), 400, 3000); ch /= np.abs(ch).max()
ch *= np.minimum(1, np.arange(m) / (0.2 * SR)) * np.linspace(1, 0, m) ** 1.2 * (0.7 + 0.3 * np.sin(np.arange(m) / SR * 23))
at(65.6, ch, 0.35)
for tt in (65.45, 67.0):
    quindar(tt)
out = np.clip(out, -1, 1)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR)
print("ok", len(out) / SR)
