import numpy as np, soundfile as sf, json, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
TM = json.load(open(os.path.join(HERE, "timing.json"))); DUR = TM[-1]["end"] + 0.35
LS = {l["id"]: l["start"] for l in TM}
rng = np.random.default_rng(86)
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
# music bed: greasy cookout shuffle, original line. Cuts dead for the sniff and for the last whisper
beat = 60 / 126; tb = 0.05; k = 0; RIFF = [73.4, 73.4, 0, 87.3, 98.0, 0, 110.0, 98.0]
DEAD = [(T_("06_big") - 0.12, T_("08_grill") - 0.12), (MK["where"] - 0.15, DUR)]
while tb < DUR - 0.3:
    if not any(a <= tb < b for a, b in DEAD):
        f = RIFF[k % 8]
        if f:
            tone(tb, f, beat * 0.42, 0.03, "saw"); tone(tb, f * 2, beat * 0.3, 0.022, "sin")
        if k % 2 == 0: at(tb, thump(58, 0.07), 0.085)
        if k % 4 == 2: noise(tb, 0.1, 1500, 7000, 0.022, 0.001, 0.035)
        if k % 2 == 1: noise(tb, 0.04, 6000, 14000, 0.008, 0.001, 0.015)
    tb += beat * (0.56 if k % 2 == 0 else 0.44); k += 1
SH = json.load(open(os.path.join(HERE, "shots.json"))); booth = {n: (a, b) for n, a, b in SH}
for n, a, b in SH:                                         # crowd on the field, muffled in the booth
    noise(a, b - a, 250, 1800 if "ann" not in n and n not in ("s03_a", "s06_a", "s09_end") else 600, 0.02 if n != "s09_end" else 0.006, 0.05)


def sizzle(a, b, g=0.03):
    noise(a, b - a, 4500, 13000, g, 0.05)
    t0 = a
    while t0 < b:
        noise(t0, 0.03, 2500, 9000, g * 2.2, 0.001, 0.008); t0 += rng.uniform(0.05, 0.22)


def chomp(t0, g=1.0):
    noise(t0, 0.09, 700, 5200, 0.16 * g, 0.001, 0.028); at(t0, thump(130, 0.04), 0.45 * g); noise(t0 + 0.07, 0.07, 1500, 7000, 0.09 * g, 0.001, 0.02)


def splat(t0, g=1.0):
    noise(t0, 0.13, 250, 1900, 0.13 * g, 0.002, 0.04); at(t0, thump(95, 0.05), 0.22 * g)


sizzle(0, MK["lunch"] - 0.1, 0.035)
whistle(T_("01_kick") - 0.02, 0.05); crowd(T_("01_kick"), MK["bit"] - T_("01_kick"), 0.05)
for j in range(4): at(MK["bit"] - 0.6 + j * 0.13, thump(100, 0.03), 0.16)
stomp(MK["bit"], 0.45); chomp(MK["bit"] + 0.02, 1.1); chomp(MK["bit2"] + 0.02, 1.0); crowd(MK["bit"], 1.6, 0.07)
a, b = booth["s01_ref"]
for j in range(int((b - a) / 0.55)): chomp(a + 0.3 + j * 0.55, 0.25)
whistle(a + 0.02, 0.05)
for j in range(6): splat(MK["butter"] - 0.35 + 0.28 * j, 0.5)
pop_(MK["bun"], 0.2)
a = T_("03_kicker"); ding(a + 0.15, 900, 0.035); ding(MK["mozz"], 1320, 0.035)
pop_(MK["ranch"] - 0.1, 0.16); noise(MK["ranch"], 0.35, 500, 2600, 0.06, 0.02, 0.12)
t0 = MK["roll"] - 0.7
while t0 < MK["open"] - 0.25:                               # plastic box taking a beating
    at(t0, thump(rng.uniform(75, 120), 0.05), 0.26); noise(t0, 0.06, 300, 1600, 0.05, 0.001, 0.02); t0 += rng.uniform(0.13, 0.24)
splat(MK["roll"] + 0.5, 0.8); splat(MK["gross"] - 0.1 if "gross" in MK else MK["roll"] + 1.1, 0.9)
at(MK["open"] + 0.2, thump(80, 0.09), 0.55); noise(MK["open"], 0.22, 400, 2600, 0.06, 0.02, 0.08); ding(MK["genius"], 1560, 0.035)
a = T_("05_final"); crowd(a, T_("06_big") - a, 0.14)
at(a - 0.05, buzz_ := np.sign(np.sin(2 * np.pi * 220 * np.arange(int(0.8 * SR)) / SR)) * np.minimum(1, (0.8 - np.arange(int(0.8 * SR)) / SR) / 0.05), 0.022)
for j in range(3):                                          # steel on steel
    for f in (2300, 3500, 5100): tone(MK["forks"] - 0.1 + j * 0.13, f * (1 + 0.03 * j), 0.35, 0.016, "sin")
a, b = booth["s05_forks"]
for j in range(int((b - a) / 0.3)): at(a + j * 0.3, thump(48, 0.14), 0.32)
for f, d in ((311, 0.0), (233, 0.22)): tone(MK["nah"] + 0.55 + d, f, 0.3, 0.022, "saw")
a, b = booth["s08_grill"]; at(a + 0.1, whoosh(0.5, 300, 2600), 0.18); at(MK["seas"] - 0.6, thump(110, 0.08), 0.5); sizzle(MK["seas"] - 0.55, b, 0.045); crowd(a, b - a, 0.06)
t0 = MK["seas"] - 0.2
while t0 < b: noise(t0, 0.05, 5000, 12000, 0.03, 0.002, 0.018); t0 += 0.157
ding(MK["where"] + 0.35, 520, 0.03)
# duck under the whisper
t5 = MK["kick"]; out *= np.interp(np.arange(len(out)) / SR, [t5 - 1.0, t5 - 0.8, DUR - 0.05, DUR], [1, 0.4, 0.4, 1])
out = out / max(1.0, np.abs(out).max() / 0.9)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR); print("sfx", len(out) / SR)
