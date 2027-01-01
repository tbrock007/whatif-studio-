"""Shared sound kit. In sfx.py: HERE = ...; SEED = 88; exec this file; then music(), effects, save(duck_lines)."""
import numpy as np, soundfile as sf, json, os, math

SR = 48000
TM = json.load(open(os.path.join(HERE, "timing.json"))); DUR = TM[-1]["end"] + json.load(open(os.path.join(HERE, "marks.json"))).get("tail", 0.35)
LS = {l["id"]: l["start"] for l in TM}
rng = np.random.default_rng(SEED)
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
MK = json.load(open(os.path.join(HERE, "marks.json"))); T_ = lambda k: LS[k]

LE = {l["id"]: l["end"] for l in TM}; SH = {n: (a, b) for n, a, b in json.load(open(os.path.join(HERE, "shots.json")))}


def music(riff, bpm, dead=(), up=(), gain=1.0):
    """bouncy bed: an original 8-step bass line, kick, hat. dead = [(a, b)] silences, up = [(a, b)] a fifth higher"""
    beat = 60 / bpm; tb = 0.05; k = 0
    while tb < DUR - 0.2:
        if not any(a <= tb < b for a, b in dead):
            f = riff[k % len(riff)] * (1.5 if any(a <= tb < b for a, b in up) else 1.0)
            if f: tone(tb, f, beat * 0.38, 0.028 * gain, "saw"); tone(tb, f * 2, beat * 0.3, 0.02 * gain, "sin")
            if k % 2 == 0: at(tb, thump(58, 0.07), 0.085 * gain)
            if k % 4 == 2: noise(tb, 0.1, 1500, 7000, 0.022 * gain, 0.001, 0.035)
            noise(tb + beat * 0.25, 0.03, 6000, 14000, 0.007 * gain, 0.001, 0.012)
        tb += beat * 0.5; k += 1


def room(names, lo=250, hi=1800, g=0.022):
    for n in names: a, b = SH[n]; noise(a, b - a, lo, hi, g, 0.04)


def flagdrop(t0):
    at(t0 - 0.28, whoosh(0.28, 700, 4200), 0.14); at(t0, thump(120, 0.05), 0.5); noise(t0, 0.08, 400, 3000, 0.1, 0.001, 0.025)


def flip(t0, good):
    for j, f in enumerate((660, 990) if good else (330, 233)): tone(t0 + 0.07 * j, f, 0.13, 0.035, "sq")
    at(t0, whoosh(0.16, 1500, 9000), 0.08)


def sad(t0, notes, d=0.5, g=0.028):
    for j, f in enumerate(notes): tone(t0 + j * d, f, d * 0.95, g, "sin"); tone(t0 + j * d, f * 2, d * 0.9, g * 0.35, "sin")


def crunch(t0, g=1.0):
    for j in range(3): noise(t0 + 0.05 * j, 0.05, 1200, 8000, 0.085 * g, 0.001, 0.014)


def tackle(t0, g=1.0):
    at(t0 - 0.2, whoosh(0.22, 200, 2500), 0.25 * g); stomp(t0, 0.75 * g); at(t0 + 0.28, thump(75, 0.1), 0.45 * g); noise(t0, 0.15, 300, 3500, 0.13 * g, 0.001, 0.05)


def steps(a, b, every=0.17, g=0.2):
    while a < b: at(a, thump(80, 0.05), g); a += every


def save(duck_lines=(), g=0.45):
    global out
    duck = np.ones(len(out)); ts = np.arange(len(out)) / SR
    for lid in duck_lines: duck = np.minimum(duck, np.interp(ts, [LS[lid] - 0.1, LS[lid] + 0.05, LE[lid], LE[lid] + 0.15], [1, g, g, 1]))
    out *= duck; out = out / max(1.0, np.abs(out).max() / 0.9); sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR); print("sfx", len(out) / SR)
