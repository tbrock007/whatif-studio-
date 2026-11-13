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


def square(freq, dur, d=0.2, duty=0.5):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.where((t * freq) % 1 < duty, 1.0, -1.0)
    return lowpass(s, 5000) * env(n, 0.002, d)


def chip(notes, step=0.11, gain=0.18, at_t=0.0, d=0.15):
    """8-bit jingle: list of freqs (0 = rest)"""
    for k, f in enumerate(notes):
        if f:
            at(at_t + k * step, square(f, step * 1.3, d), gain)


def horn(t0, dur=0.6, gain=0.35):
    """car horn: two detuned buzzy tones"""
    m = int(dur * SR); tt = np.arange(m) / SR
    s = sum(np.sign(np.sin(2 * np.pi * f * tt)) for f in (415, 495)) * 0.5
    s = lowpass(s, 3000) * np.minimum(1, tt / 0.01) * np.minimum(1, (dur - tt) / 0.03)
    at(t0, s, gain)


n = len(out); T = np.arange(n) / SR
# traffic bed: low road rumble + distant cars, quieter at the office
road = lowpass(rng.normal(0, 1, n), 380); road /= np.abs(road).max()
out += road * np.where(T < 76.7, 0.22, 0.08) * (0.85 + 0.15 * np.sin(T * 0.5))
for k in range(18):   # random far-off honks for city texture
    tt = rng.uniform(1, 76)
    horn(tt, rng.uniform(0.15, 0.4), 0.04)

# title: 8-bit start jingle, PRESS START blips
chip([523, 659, 784, 1047, 0, 784, 1047], 0.09, 0.16, 0.2)
for tt in (1.7, 2.1, 2.5):
    at(tt, square(1568, 0.06, 0.04), 0.08)
at(7.6, thump(60, 0.25), 0.9); chip([196, 0, 196, 233], 0.08, 0.15, 7.65)              # BOSS FIGHT
# boss intro stingers
for t0, low in ((11.65, 110), (29.75, 98), (44.7, 147), (55.6, 82)):
    at(t0, thump(low * 0.6, 0.3), 0.9)
    chip([low * 2, low * 2.12, low * 2, low * 1.5], 0.12, 0.14, t0 + 0.05, 0.25)
# red light: honk, brights clicks, the scream, one car leaves
horn(15.65, 0.65, 0.4)
for tt in (17.75, 18.4):
    at(tt, square(2200, 0.03, 0.02), 0.12); at(tt + 0.4, square(1800, 0.03, 0.02), 0.1)
at(19.4, square(220, 0.25, 0.2), 0.1)   # MISS buzz
at(24.8, whoosh(1.4, 300, 2500), 0.3)
at(27.7, square(147, 0.6, 0.5), 0.12); at(28.2, square(139, 0.8, 0.6), 0.12)   # sad bloop
# merge: engines revving up and down in lockstep
m = int(15.0 * SR); tt = np.arange(m) / SR
rpm = np.interp(tt + 29.6, [29.6, 35.8, 36.3, 38.3, 38.8, 41.0, 42.0, 44.5], [70, 70, 115, 115, 45, 45, 70, 35])
ph = np.cumsum(rpm) / SR
eng = lowpass(np.sign(np.sin(2 * np.pi * ph)) * 0.5 + np.sin(4 * np.pi * ph) * 0.4, 1200)
at(29.6, eng * np.minimum(1, tt / 0.3) * np.minimum(1, (15.0 - tt) / 0.5), 0.18)
horn(41.9, 1.8, 0.3)
# cone: dramatic stinger, tumbleweed whistle-wind, 2019 record scratch
at(45.6, tone(880, 0.6, 0.4), 0.12)
at(46.9, whoosh(2.5, 900, 5000), 0.18)
at(50.4, whoosh(0.18, 1500, 7000), 0.35)
# prius: honk, brights, blinker ticking, critical hit, KO, soul leaving
horn(62.8, 0.9, 0.45)
for k in range(5):
    at(65.5 + k * 0.25, square(2000, 0.03, 0.02), 0.1)
for k in range(int((76.6 - 68.2) * 1.6 * 2)):
    tt = 68.2 + k / 3.2
    at(tt, square(1300 if k % 2 == 0 else 1000, 0.025, 0.01), 0.18)
at(72.4, thump(55, 0.35), 1.0); chip([880, 698, 523, 392], 0.06, 0.18, 72.45, 0.08)
at(73.6, thump(45, 0.5), 1.0)
m = int(2.2 * SR); tt = np.arange(m) / SR
at(73.5, np.sin(2 * np.pi * (300 + 500 * tt / 2.2) * tt) * np.sin(np.pi * tt / 2.2) * 0.6, 0.18)   # spooky rising whoo
# office: tire screech, footsteps, phone buzz, game over jingle
at(76.75, bandpass(rng.normal(0, 1, int(1.3 * SR)), 1800, 3500) * env(int(1.3 * SR), 0.05, 0.6), 0.25)
for k in range(9):
    at(78.05 + k * 0.15, thump(160, 0.03), 0.3)
for k in range(3):
    at(80.65 + k * 0.22, lowpass(np.sign(np.sin(2 * np.pi * 180 * np.arange(int(0.15 * SR)) / SR)), 600), 0.2)
chip([392, 370, 349, 330, 0, 262, 0, 196], 0.18, 0.18, 83.3, 0.3)
out = np.clip(out, -1, 1)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR)
print("ok", len(out) / SR)
