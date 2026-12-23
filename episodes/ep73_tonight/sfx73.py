import os, sys, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px, s73
SR = 44100; N = int((px.TOTAL + 0.3) * SR); out = np.zeros(N, np.float32); rng = np.random.default_rng(7)
S = px.SPANS; tt = np.arange(N) / SR
def put(t, s):
    i = int(t * SR); j = min(N, i + len(s))
    if 0 <= i < N: out[i:j] += s[: j - i]
def sine(f, d, vol, f1=None):
    t = np.arange(int(d * SR)) / SR; fr = np.full_like(t, f) if f1 is None else np.linspace(f, f1, len(t))
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * vol
def noise(d, vol=0.2, decay=8.0, lp=1):
    n = rng.uniform(-1, 1, int(d * SR))
    if lp > 1: n = np.convolve(n, np.ones(lp) / lp, "same")
    return n * vol * np.exp(-np.arange(len(n)) / SR * decay)
def env(x, a=0.01):
    k = int(a * SR); x = x.copy(); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k); return x
def boo(d, vol, n=12, base=110):                       # crowd boo: many detuned voices sliding down
    t = np.arange(int(d * SR)) / SR; x = np.zeros_like(t)
    for k in range(n):
        f = base * rng.uniform(0.8, 1.6) * (1 - 0.12 * t / d) * (1 + 0.02 * np.sin(2 * np.pi * rng.uniform(4, 7) * t))
        ph = np.cumsum(f) / SR; x += np.sign(np.sin(2 * np.pi * ph)) * 0.3 + np.sin(2 * np.pi * ph)
    x = np.convolve(x, np.ones(40) / 40, "same") + noise(d, 0.6, 0.0, 60)
    return env(x / n * vol, 0.15)
m = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(px.EP, "..", "ep62_music", "music.mp3"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
mus = np.frombuffer(m, np.float32).copy(); mus = mus / (np.sqrt((mus ** 2).mean()) + 1e-6) * 0.045
mus = np.resize(mus, N); e = np.ones(N, np.float32); e[tt < 0.3] = tt[tt < 0.3] / 0.3; out += mus * e
for w in (px.WORDS or []): put(w["start"], sine(1400, 0.02, 0.01))
for k, f in enumerate((523, 659, 784, 1046)): put(0.15 + k * 0.09, env(sine(f, 0.18, 0.06)))
def thud(vol): return sine(70, 0.35, vol, 40) * np.exp(-np.arange(int(0.35 * SR)) / SR * 12)
def whoosh(t0): put(t0 - 0.15, noise(0.3, 0.25, 6, 40) * np.linspace(0, 1, int(0.3 * SR)))
def sting(t0):
    for k, f in enumerate((784, 988, 1175)): put(t0 + k * 0.06, env(sine(f, 0.16, 0.05)))
for k in ("01_giannis", "02_lebron", "03_wemby"): pt = s73.phase(k); whoosh(pt); sting(S[k][0])
pt = s73.phase("04_weather", 0.25, 0.9); whoosh(pt); sting(S["04_weather"][0])
g0 = s73.phase("01_giannis"); put(g0, noise(S["02_lebron"][0] - g0, 0.05, 0.0, 200) + 0.0)
put(g0 + 0.4, env(sine(220, 0.5, 0.06) + sine(277, 0.5, 0.05), 0.02)); put(g0 + 1.1, env(sine(220, 0.7, 0.06) + sine(277, 0.7, 0.05), 0.02))   # horn
l0 = s73.phase("02_lebron")
t_ = np.arange(int(1.0 * SR)) / SR; neigh = np.sin(2 * np.pi * np.cumsum(900 + 500 * np.sin(2 * np.pi * 9 * t_) * np.exp(-t_ * 2) - 300 * t_) / SR) * 0.06 * np.exp(-t_ * 1.5)
put(l0 + 0.3, neigh.astype(np.float32))
ta = s73.W("appealing", S["02_lebron"][0] + 1.5, S["02_lebron"][1] - 0.4); put(ta - 0.1, thud(0.6))           # gavel
w0 = s73.phase("03_wemby")
for k, f in enumerate((262, 330, 392, 330)): put(w0 + 0.2 + k * 0.5, env(sine(f, 0.9, 0.03) * np.exp(-np.arange(int(0.9 * SR)) / SR * 3)))
x0 = pt
for k in range(3): put(x0 + 0.05 + k * 0.3, env(sine(960, 0.2, 0.05)))
put(x0, noise(S["04_weather"][1] - x0 + 0.3, 0.07, 0.0, 300))
s5, e5 = S["05_signoff"]; tb = s73.W("back", s5 + 0.5, s5 + 1.5)
for k, f in enumerate((523, 659, 784, 1046, 784)): put(s5 + 0.1 + k * 0.12, env(sine(f, 0.2, 0.05)))
put(tb, noise(e5 - tb + 0.5, 0.07, 0.0, 30))
out = np.clip(out, -0.95, 0.95)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", f"{px.EP}/sfx.wav"], input=out.tobytes(), check=True)
print("sfx ok")
