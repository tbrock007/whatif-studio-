import numpy as np, soundfile as sf, json, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
TM = json.load(open(os.path.join(HERE, "timing.json"))); DUR = TM[-1]["end"] + 0.6
LS = {l["id"]: l["start"] for l in TM}
rng = np.random.default_rng(70)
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


T = lambda lid: LS[lid]
E = {l["id"]: l["end"] for l in TM}
# music bed: bouncy bass + hats, quieter under dialogue
bpm = 112; beat = 60 / bpm; prog = [98, 98, 131, 117]
k = 0; tb = 0.1
while tb < DUR - 0.5:
    f = prog[(k // 4) % 4]
    tone(tb, f, beat * 0.42, 0.03, "sin"); tone(tb, f * 2, beat * 0.18, 0.01, "sq")
    if k % 2 == 1:
        noise(tb, 0.05, 6000, 11000, 0.01, 0.001, 0.02)
    k += 1; tb += beat
# press room: room tone + camera shutters
for a, b in ((0, T("03_sunday")), (T("05_rep"), T("06_end"))):
    noise(a, b - a, 200, 1200, 0.012)
    x = a + 0.3
    while x < b:
        click(x + rng.uniform(0, 0.3), 0.06); x += rng.uniform(0.35, 0.9)
noise(T("01_presser"), E["01_presser"] - T("01_presser"), 400, 3000, 0.05, 0.2)      # reporters shouting over each other
# chicken reveal: ding
ding(W("01_gm", "four") - 0.05, 2600, 0.06)
# field: crowd, snap, sack, gasp, eating
crowd(T("03_sunday"), T("05_rep") - T("03_sunday"), 0.05)
ts = W("03_sunday", "first"); at(ts + 0.2, thump(160, 0.04), 0.4)
tk = W("03_sunday", "sack"); stomp(tk, 0.9); noise(tk, 1.2, 300, 3000, 0.12, 0.02, 0.5)
te = W("03_sunday", "eats")
for kk_ in range(8):
    noise(te + kk_ * 0.22, 0.1, 1500, 6000, 0.06, 0.002, 0.05); at(te + kk_ * 0.22, thump(110, 0.04), 0.15)
noise(T("03_s"), 1.4, 300, 2500, 0.12, 0.05, 0.6)
# backup chicken: plastic crinkle
tp = W("04_backup", "plastic")
for kk_ in range(10):
    noise(tp + kk_ * 0.07 + rng.uniform(0, 0.03), 0.04, 3000, 10000, 0.05, 0.001, 0.015)
# chair: whoosh then clang
tt = W("05_chair", "throws"); rel = tt + 0.55; hit = rel + 0.45
at(rel, whoosh(0.45, 400, 3000), 0.3)
m_ = int(0.8 * SR); tt_ = np.arange(m_) / SR
at(hit, (np.sin(2 * np.pi * 520 * tt_) + 0.6 * np.sin(2 * np.pi * 1380 * tt_)) * np.exp(-tt_ / 0.18), 0.12); stomp(hit, 0.6)
# store: hum + scanner beeps, happy chime
noise(T("06_end"), DUR - T("06_end"), 80, 400, 0.02)
for kk_ in range(5):
    tone(T("06_end") + 0.6 + kk_ * 1.1, 2400, 0.08, 0.025)
for kk_, f in enumerate((523, 659, 784, 1046)):
    tone(W("06_end", "happiest") + kk_ * 0.12, f, 0.3, 0.04)
out = out / max(1.0, np.abs(out).max() / 0.9)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR)
print("sfx", len(out) / SR)
