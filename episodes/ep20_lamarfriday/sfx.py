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


B = json.load(open(os.path.join(HERE, "beats.json")))
n = len(out); T = np.arange(n) / SR


def honk1(t0, pitch=1.0, gain=0.3, dur=0.28):
    """one goose honk: nasal buzzy blip with a downward bend"""
    m = int(dur * SR); tt = np.arange(m) / SR
    f = (520 - 180 * tt / dur) * pitch
    ph = np.cumsum(f) / SR
    s = np.sign(np.sin(2 * np.pi * ph)) * 0.5 + np.sin(4 * np.pi * ph) * 0.4 + np.sin(6 * np.pi * ph) * 0.25
    s = bandpass(s, 400, 2600) * np.minimum(1, tt / 0.015) * np.minimum(1, (dur - tt) / 0.06)
    at(t0, s, gain)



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
    at(t0, thump(70, 0.12), 0.9 * big)
    noise(t0, 0.08, 1500, 6000, 0.25 * big, 0.001, 0.03)


def shatter(t0, gain):
    noise(t0, 0.9, 2500, 12000, gain, 0.001, 0.25)
    at(t0, thump(110, 0.1), gain * 1.5)
    for k in range(24):
        f = rng.uniform(3000, 7500); m = int(0.12 * SR); tt = np.arange(m) / SR
        at(t0 + rng.uniform(0.05, 1.0), np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.03), gain * 0.25)


def bells(t0, dur, gain):
    """sleigh bells: a jingly shimmer of short high pings"""
    k = 0
    while k * 0.07 < dur:
        f = rng.uniform(4200, 7200); m = int(0.09 * SR); tt = np.arange(m) / SR
        at(t0 + k * 0.07 + rng.uniform(0, 0.03), (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 1.5 * tt)) * np.exp(-tt / 0.025), gain)
        k += 1




def beep(t0, gain=0.05):
    tone(t0, 2300, 0.09, gain); tone(t0 + 0.13, 2300, 0.09, gain)


def crowd_roar(t0, dur, gain):
    noise(t0, dur, 300, 2500, gain, 0.3)
    for k in range(int(dur * 6)):
        m = int(0.25 * SR); tt = np.arange(m) / SR; f = rng.uniform(300, 700)
        at(t0 + rng.uniform(0, dur), np.sin(2 * np.pi * f * tt * (1 + 0.3 * tt)) * np.sin(np.pi * tt / 0.25) * 0.5, gain * 0.25)


def kaching(t0, gain=0.12):
    noise(t0, 0.08, 2000, 8000, gain * 0.6, 0.001, 0.03)
    for k, f in enumerate([2093, 2637, 3136, 4186]):
        tone(t0 + 0.08 + 0.05 * k, f, 0.5, gain * 0.35)


# bed: mall muzak murmur, then the crowd
bed = bandpass(rng.normal(0, 1, n), 250, 1600); bed /= np.abs(bed).max()
out += bed * 0.035
for k, f in enumerate([523, 659, 784, 659, 587, 523, 659, 784]):           # a bright mall chime under the hook
    tone(0.4 + 0.42 * k, f, 0.4, 0.035)
noise(B["shoppers"] - 0.4, B["s02"] - B["shoppers"] + 0.8, 250, 1800, 0.12, 0.6)   # crowd at the glass
for k in range(10):                                                       # knocking on the glass
    at(B["shoppers"] + 0.2 + 0.21 * k + rng.uniform(0, 0.05), thump(260, 0.03), 0.2)
# doors + stampede
at(B["open"], whoosh(0.6, 400, 3500), 0.35); tone(B["open"] - 0.1, 880, 0.15, 0.04); tone(B["open"] + 0.05, 660, 0.25, 0.04)
crowd_roar(B["open"] + 0.2, B["s03"] - B["open"], 0.12)
rumble = lowpass(rng.normal(0, 1, n), 140); rumble /= np.abs(rumble).max()
w = np.clip((T - B["open"] - 0.3) / 0.8, 0, 1) * np.clip((B["s04"] + 1.5 - T) / 1.5, 0, 1)
out += rumble * w * 0.35
for k in range(70):                                                       # footsteps on tile
    at(B["open"] + 0.4 + k * 0.11 + rng.uniform(0, 0.04), thump(rng.uniform(150, 220), 0.03), 0.12)
# grab + tuck
pop_(B["grabs"], 0.2); at(B["tucks"], thump(120, 0.06), 0.4)
# the run: quick footsteps under everything
tt0 = B["takes"]
k = 0
while tt0 + k * 0.2 < B["dives"]:
    at(tt0 + k * 0.2, thump(190, 0.03), 0.18); k += 1
# juke, hurdle, spin, truck
at(B["grandma"] - 0.1, whoosh(0.3, 800, 4000), 0.35); at(B["grandma"] + 0.55, thump(70, 0.15), 0.6)
at(B["cart"] - 0.4, whoosh(0.5, 400, 3000), 0.35); at(B["cart"] + 0.42, thump(110, 0.06), 0.5)
noise(B["cart"] + 0.0, 0.25, 1500, 5000, 0.05, 0.005, 0.1)               # cart rattle
for k in range(3):
    at(B["ps5"] - 0.3 + 0.12 * k, whoosh(0.18, 1000, 5000), 0.25)
punch(B["trucked"], 1.4)
noise(B["pillows"] - 0.15, 0.6, 200, 1500, 0.4, 0.005, 0.2)              # pillow poof
# segway whine, the stiff arm, the splash
m = int((B["arm"] - B["segway"] + 0.2) * SR); tt = np.arange(m) / SR
at(B["segway"] - 0.2, np.sin(2 * np.pi * np.cumsum(380 + 160 * tt) / SR) * np.minimum(1, tt / 0.3) * 0.5 + bandpass(rng.normal(0, 1, m), 1500, 3000) * 0.1, 0.12)
punch(B["arm"], 1.5)
at(B["fountain"] - 0.35, thump(60, 0.2), 0.8); noise(B["fountain"] - 0.35, 1.3, 400, 7000, 0.45, 0.002, 0.45)
# yard lines: a crowd swell + a stadium horn
crowd_roar(B["y40"] - 0.2, B["s05"] - B["y40"] + 0.3, 0.1)
for k in ("y40", "y20", "y10"):
    tone(B[k], 440 if k != "y10" else 554, 0.2, 0.04, "saw")
# the dive, touchdown, spike
at(B["dives"], whoosh(0.9, 300, 3000), 0.4)
at(B["dives"] + 0.85, thump(80, 0.12), 0.7); noise(B["dives"] + 0.85, 0.55, 300, 3000, 0.15, 0.01)    # belly slide
crowd_roar(B["touchdown"] - 0.1, 2.6, 0.22)
for k, f in enumerate([523, 659, 784, 1047]):                              # touchdown fanfare
    tone(B["touchdown"] + 0.12 * k, f, 0.35 if k < 3 else 0.9, 0.05, "saw")
pop_(B["spikes"] + 0.1, 0.35)
# the register: beeps, the honk, the flag whistle, the price
beep(B["scans"] + 0.02)
honk1(B["gref"] + 0.3, 1.0, 0.18, 0.18)
honk1(B["honk"] + 0.02, 1.0, 0.36)
whistle(B["expired"] + 0.25, 0.12)
tone(B["full"] + 0.05, 300, 0.6, 0.06, "sq"); tone(B["full"] + 0.65, 220, 0.9, 0.06, "sq")   # wah-wah
kaching(B["price"] - 0.05)
honk1(B["price"] + 0.05, 0.9, 0.25)
out = np.clip(out, -1, 1)
sf.write(os.path.join(HERE, "sfx.wav"), out.astype(np.float32), SR)
print("ok", len(out) / SR)
