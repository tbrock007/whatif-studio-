"""Original beat for ep32 (100 BPM, four-on-the-floor kick so every growth lands on a kick). Writes voice.wav (the music bed)."""
import json, os, numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(f"{HERE}/beats.json"))
SR = 48000; BT = 60 / B["bpm"]
DUR = json.load(open(f"{HERE}/timing.json"))[-1]["end"] + 0.6
n = int(DUR * SR); out = np.zeros(n); rng = np.random.default_rng(28)


def at(t, s, g=1.0):
    i = int(t * SR)
    if i >= n:
        return
    m = min(len(s), n - i); out[i:i + m] += s[:m] * g


def env(m, a=0.002, d=0.2):
    tt = np.arange(m) / SR
    return np.minimum(1, tt / a) * np.exp(-tt / d)


def kick():
    m = int(0.45 * SR); tt = np.arange(m) / SR
    f = 45 + 110 * np.exp(-tt * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(m, 0.001, 0.18)


def clap():
    m = int(0.25 * SR); s = rng.normal(0, 1, m)
    s = np.convolve(s, np.ones(6) / 6, "same") - np.convolve(s, np.ones(60) / 60, "same")
    return s * env(m, 0.001, 0.07)


def hat(open_=False):
    m = int((0.18 if open_ else 0.05) * SR); s = rng.normal(0, 1, m)
    s = s - np.convolve(s, np.ones(8) / 8, "same")
    return s * env(m, 0.0005, 0.06 if open_ else 0.012)


def bass(f, d):
    m = int(d * SR); tt = np.arange(m) / SR
    s = np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 2 * f * tt)
    return np.tanh(1.8 * s) * np.minimum(1, tt / 0.005) * np.exp(-tt / 0.9)


def pluck(f, d=0.3):
    m = int(d * SR); tt = np.arange(m) / SR
    s = sum(np.sign(np.sin(2 * np.pi * f * k * tt)) / k for k in (1, 2, 3))
    return s * env(m, 0.002, 0.11)


K, C, H, HO = kick(), clap(), hat(), hat(True)
ROOTS = [49.0, 61.74, 41.2, 55.0]                      # A, F, C, G (808s) -- v2: moving bass line
LEAD = [587.33, 739.99, 880.0, 739.99, 659.25, 587.33, 493.88, 587.33]
t0 = B["t0"]; nb = int((DUR - t0) / BT)
last = B["wins"]
for b in range(-2, nb):
    t = t0 + b * BT
    if t < 0 or b >= last + 2:
        continue
    bar, beat = divmod(b, 4)
    big = b >= 4
    at(t, K, 0.9)
    if beat in (1, 3):
        at(t, C, 0.45 if big else 0.3)
    for s16 in range(4):
        at(t + s16 * BT / 4, H, 0.12 if s16 % 2 == 0 else 0.07)
    if beat == 3:
        at(t + BT / 2, HO, 0.12)
    if bar % 4 == 3 and beat == 3:                                 # v2: hat roll into every 4th bar
        for r in range(6):
            at(t + r * BT / 6, H, 0.1)
    if bar % 2 == 1 and beat == 3:                                 # v2: extra clap on the and-of-4
        at(t + BT / 2, C, 0.25)
    if beat == 0:
        at(t, bass(ROOTS[bar % 4], BT * 3.5), 0.5)
    if big and b >= 0:
        for k in range(2):
            at(t + k * BT / 2, pluck(LEAD[(b * 2 + k) % 8] * (1 if bar % 8 < 4 else 1.5)), 0.07)
# outro: one last kick + sub drop, then silence for the end card
end = t0 + last * BT
at(end, K, 1.0); at(end, bass(41.2, 1.2), 0.6)
for j, f in enumerate([392, 370, 349, 330]):                        # sad trombone for the loss
    m = int(0.5 * SR); tt = np.arange(m) / SR
    at(B["loss"] + 0.2 + 0.5 * j, np.sin(2 * np.pi * f * tt * (1 - 0.03 * tt)) * np.exp(-tt / 0.6) * (1 + 0.3 * np.sin(2 * np.pi * 6 * tt)), 0.12)
out = out / max(1e-6, np.abs(out).max()) * 0.85
sf.write(f"{HERE}/voice.wav", out.astype(np.float32), SR)
print("music", DUR)
