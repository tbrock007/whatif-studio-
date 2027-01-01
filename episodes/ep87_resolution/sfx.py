import numpy as np, soundfile as sf, json, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
TM = json.load(open(os.path.join(HERE, "timing.json"))); DUR = TM[-1]["end"] + 0.35
LS = {l["id"]: l["start"] for l in TM}
rng = np.random.default_rng(87)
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
# music bed: a drunk little party bounce, original line. Gone for the whispers, slow and sad for the ref, back for the kick
beat = 60 / 132; tb = 0.05; k = 0; RIFF = [98.0, 0, 98.0, 130.8, 0, 146.8, 130.8, 0]
DEAD = [(MK["clock"], T_("03_s") - 0.1), (T_("04_greg") - 0.15, T_("06_out") - 0.12), (MK["land"], DUR)]
while tb < DUR - 0.3:
    if not any(a <= tb < b for a, b in DEAD):
        f = RIFF[k % 8] * (1.0 if k % 16 < 8 else 0.89)
        if f:
            tone(tb, f, beat * 0.4, 0.028, "saw"); tone(tb, f * 2, beat * 0.3, 0.02, "sin")
        if k % 2 == 0: at(tb, thump(58, 0.07), 0.085)
        if k % 4 == 2: noise(tb, 0.1, 1500, 7000, 0.022, 0.001, 0.035)
        if k % 2 == 1: noise(tb, 0.04, 6000, 14000, 0.008, 0.001, 0.015)
    tb += beat * 0.5; k += 1
SH = {n: (a, b) for n, a, b in json.load(open(os.path.join(HERE, "shots.json")))}


def sad(t0, notes, d=0.5, g=0.028):
    for j, f in enumerate(notes):
        tone(t0 + j * d, f, d * 0.95, g, "sin"); tone(t0 + j * d, f * 2, d * 0.9, g * 0.35, "sin")


def boom(t0, g=0.06):                                       # fireworks, heard through a window
    at(t0, thump(70, 0.16), g * 4); noise(t0 + 0.25, 0.5, 2500, 9000, g * 0.35, 0.05, 0.15)


def flagdrop(t0):
    at(t0 - 0.3, whoosh(0.3, 700, 4200), 0.13); at(t0, thump(120, 0.05), 0.5); noise(t0, 0.08, 400, 3000, 0.1, 0.001, 0.025)


def crunch(t0, g=1.0):
    for j in range(3): noise(t0 + 0.05 * j, 0.05, 1200, 8000, 0.085 * g, 0.001, 0.014)


# party room
for a, b in ((0.0, SH["s02_gym"][0]),):
    noise(a, b - a, 300, 1500, 0.018, 0.2); tt = a + 0.25
    while tt < b - 0.6: boom(tt, 0.045); tt += rng.uniform(0.9, 1.7)
# through the wall
b0 = MK["burst"]; stomp(b0, 0.8); noise(b0, 0.45, 150, 2600, 0.24, 0.001, 0.14)
for j in range(9): at(b0 + 0.25 + rng.uniform(0, 0.7), thump(rng.uniform(130, 260), 0.035), 0.16)
whistle(b0 + 0.18, 0.07)
for t0 in (MK["three"], MK["three"] + 0.34, W("00_hook", "and")): pop_(t0, 0.18)
a, b = SH["s01_toast"]; crowd(a, b - a, 0.07)
for j, f in enumerate((1900, 2500)): tone(a + 0.05 + 0.18 * j, f * 0.28, 0.3, 0.02, "saw")
ding(MK["t1204"] - 0.05, 880, 0.04)
a, b = SH["s01_snack"]; tt = a + 0.25
while tt < b - 0.1: crunch(tt, 0.9); tt += 0.33
whistle(SH["s01_ref"][0] - 0.02, 0.09); flagdrop(MK["f1"])
# gym
a, b = SH["s02_gym"][0], SH["s02_greg"][1]; noise(a, b - a, 90, 420, 0.03, 0.2); tt = a + 0.5
while tt < b - 0.4: clink(tt, 0.045); at(tt + 0.05, thump(85, 0.06), 0.14); tt += rng.uniform(0.9, 1.6)
whistle(SH["s02_ref"][0] - 0.02, 0.08); tone(MK["forty"] + 0.5, 110, 0.9, 0.022, "saw"); tone(MK["forty"] + 0.5, 116.5, 0.9, 0.018, "saw"); flagdrop(MK["f2"])
# 2 a.m.: a clock and a fridge somewhere
a, b = SH["s03_clock"][0], SH["s03_s"][0]; noise(a, b - a, 60, 260, 0.02, 0.1); tt = a + 0.1
while tt < b - 0.1: click(tt, 0.035); tt += 0.5
a = SH["s03_ref"][0]; m = int(0.55 * SR); q = np.arange(m) / SR      # closet hinge
at(a - 0.05, bandpass(np.sign(np.sin(2 * np.pi * np.cumsum(330 + 190 * np.sin(2 * np.pi * 1.1 * q) + 25 * np.sin(2 * np.pi * 23 * q)) / SR)), 400, 3500) * np.sin(np.pi * q / 0.55), 0.03)
tone(MK["up"] + 0.1, 620, 0.1, 0.05); tone(MK["up"] + 0.2, 930, 0.16, 0.05)   # sent
a = SH["s03_s"][0]; stomp(a + 0.02, 0.5); whistle(a, 0.09)
for j in range(4): at(a + 0.08 + 0.11 * j, thump(75, 0.06), 0.32)
flagdrop(MK["f3"]); punch(MK["outta"]); stomp(MK["outta"], 0.5); crowd(MK["outta"], 0.9, 0.05)
# the quiet part
sad(SH["s04_ref"][0], (392.0, 349.2, 311.1, 293.7), 0.55); at(SH["s05_rev"][0] + 0.05, thump(160, 0.04), 0.25)
for j in range(5): click(SH["s05_rev"][0] + 0.3 + 0.19 * j, 0.03)
sad(SH["s05_ref"][0], (311.1, 293.7, 261.6, 246.9, 261.6), 0.52)
for q in ("r1", "r2", "r3"): flagdrop(MK[q])
# evicted
a = SH["s06_kick"][0]; noise(a, MK["kick"] - a, 200, 900, 0.03, 0.1); at(MK["kick"] - 0.4, whoosh(0.42, 120, 1500), 0.4); stomp(MK["kick"], 1.0)
b = SH["s06_land"][0]; m = int((b - MK["kick"]) * SR); q = np.arange(m) / SR
at(MK["kick"] + 0.03, np.sin(2 * np.pi * np.cumsum(700 + 900 * q) / SR) * np.minimum(1, q / 0.05) * np.linspace(1, 0.3, m), 0.035)
for t0 in (MK["land"], MK["land"] + 0.13):                   # two bodies, one dumpster
    at(t0, thump(65, 0.2), 0.75); noise(t0, 0.5, 200, 1800, 0.16, 0.001, 0.13)
    for f in (233, 371, 618): tone(t0, f, 0.45, 0.02, "sin")
a = SH["s06_land"][0]; noise(a, DUR - a, 700, 5000, 0.016, 0.1); tt = a
while tt < DUR - 0.1: noise(tt, 0.03, 1500, 7000, rng.uniform(0.02, 0.05), 0.001, 0.008); tt += rng.uniform(0.06, 0.25)
sad(SH["s06_greg"][0] + 0.1, (261.6, 311.1), 0.5, 0.018); crunch(DUR - 0.34, 0.8)
# whispers and the quiet confessions stay on top
duck = np.ones(len(out)); ts = np.arange(len(out)) / SR
for lid in ("03_two", "03_ref", "03_greg", "04_ref", "05_ref", "06_greg", "06_ref"):
    e = {l["id"]: l["end"] for l in TM}[lid]; duck = np.minimum(duck, np.interp(ts, [LS[lid] - 0.15, LS[lid], e, e + 0.15], [1, 0.6, 0.6, 1]))
out *= duck
out = out / max(1.0, np.abs(out).max() / 0.9)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR); print("sfx", len(out) / SR)
