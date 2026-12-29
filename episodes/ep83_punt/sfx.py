import numpy as np, soundfile as sf, json, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
TM = json.load(open(os.path.join(HERE, "timing.json"))); DUR = TM[-1]["end"] + 0.35
LS = {l["id"]: l["start"] for l in TM}
rng = np.random.default_rng(83)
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
# music bed: tailgate stomp with an original tuba line; it drops out for the beer hand-off and comes back at fourth and one
bpm = 112; beat = 60 / bpm; k = 0; tb = 0.05
RIFF = [58.3, 0, 87.3, 0, 77.8, 0, 87.3, 98]
LO, HI = LS["05_beer"], LS["06_fourth"]
while tb < DUR - 0.5:
    f = RIFF[k % 8]; g = 0.0 if LO - 0.1 < tb < HI - 0.05 else (1.25 if tb >= HI else 1.0)
    if g:
        if f:
            tone(tb, f * 2, beat * 0.38, 0.032 * g, "sin"); tone(tb, f * 4, beat * 0.2, 0.006 * g, "saw")
        if k % 2 == 0:
            at(tb, thump(55, 0.08), 0.085 * g)
        if k % 4 == 2:
            for j in range(3):
                noise(tb + j * 0.012, 0.08, 1100, 5200, 0.014 * g, 0.001, 0.03)      # crowd clap
    elif k % 8 == 0:
        tone(tb, 116.6, beat * 3.2, 0.018, "sin"); tone(tb, 138.6, beat * 3.2, 0.012, "sin")
    k += 1; tb += beat * 0.5
crowd(0, DUR, 0.024)


def glug(t0, n=1.0, g=1.0):
    for j, f in enumerate((420, 620)):
        tone(t0 + j * 0.06, f * 2 ** (n / 12), 0.1, 0.05 * g, "sin")
    noise(t0, 0.18, 3000, 9000, 0.02 * g, 0.004, 0.07)


def boot(t0, g=1.0):
    at(t0, thump(135, 0.06), 0.65 * g); at(t0 + 0.01, whoosh(0.5, 400, 2600), 0.2 * g); crowd(t0 + 0.05, 1.0, 0.05 * g)


glug(MK["fan"], 0)
for t0 in (MK["start"] + 0.2 + 0.42 * j for j in range(8)):                            # feet on the ramp
    at(t0, thump(110, 0.03), 0.1)
whistle(T("01_punt") + 0.05, 0.04); boot(MK["p1"])
for land in (MK["land1"], MK["land2"]):                                                # the hurdle
    at(land - 0.62, whoosh(0.6, 300, 2400), 0.2); stomp(land, 0.75); crowd(land - 0.5, 2.0, 0.07)
    for j in range(5):
        at(land + 0.25 + j * 0.26, thump(95, 0.03), 0.16)
glug(MK["land1"], 0); ding(W("02_meet", "beers"), 1300, 0.03)
pop_(W("02_donny", "underwear"), 0.18)
for j in range(3):
    at(MK["flat"] - 0.6 + j * 0.2, thump(90, 0.04), 0.22)
stomp(MK["flat"], 1.0); noise(MK["flat"], 0.2, 200, 2500, 0.16, 0.001, 0.06); at(MK["flat"] + 0.62, thump(70, 0.09), 0.5); crowd(MK["flat"], 1.0, 0.07)
boot(MK["p2"], 0.9); glug(MK["p2"] + 0.45, 1)
for j in range(4):
    noise(T("04_coach") - 0.05 + j * 0.5 + rng.uniform(0, 0.1), 0.07, 2500, 9000, 0.03, 0.001, 0.02)          # nacho crunch
for j in range(9):
    glug(MK["ten"] + 0.1 + 0.13 * j, j, 0.6)
noise(MK["beer"] - 0.05, 0.5, 4000, 11000, 0.02, 0.05, 0.2); clink(MK["beer"], 0.05)
t0 = T("06_fourth")
while t0 < T("07_donny") - 0.2:                                                        # the whole stadium stomping
    at(t0, thump(48, 0.12), 0.2); t0 += beat
crowd(T("06_fourth"), T("07_donny") - T("06_fourth"), 0.055)
boot(MK["p3"]); at(MK["whips"][0] - 0.2, whoosh(0.42, 500, 5000), 0.28)
at(MK["throw"], whoosh(0.7, 400, 2500), 0.24); at(MK["catch"], thump(120, 0.07), 0.55); crowd(MK["catch"], DUR - MK["catch"], 0.13); whistle(MK["catch"] + 0.15, 0.04)
for j in range(6):
    ding(MK["catch"] + 0.1 + j * 0.12, 1040 * 2 ** ((0, 4, 7, 12, 16, 19)[j] / 12), 0.028)
for j in range(2):                                                                     # he's out cold
    m = int(0.75 * SR); tt = np.arange(m) / SR; at(T("10_end") + 0.05 + j * 1.35, lowpass(rng.normal(0, 1, m), 420) * np.sin(np.pi * tt / 0.75) ** 2 * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 27 * tt))), 0.12)
# duck under the quiet "punt it"
t5 = W("07_donny", "punt"); out *= np.interp(np.arange(len(out)) / SR, [t5 - 0.2, t5 - 0.05, t5 + 0.5, t5 + 0.65], [1, 0.35, 0.35, 1])
out = out / max(1.0, np.abs(out).max() / 0.9)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR)
print("sfx", len(out) / SR)
