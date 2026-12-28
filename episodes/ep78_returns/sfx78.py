import os, sys, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px, s78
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

def thud(vol, d=0.35, f0=70): return sine(f0, d, vol, 40) * np.exp(-np.arange(int(d * SR)) / SR * 12)
def whoosh(t0): put(t0 - 0.15, noise(0.3, 0.25, 6, 40) * np.linspace(0, 1, int(0.3 * SR)))
def beep(t0, f=2100, v=0.05): put(t0, env(sine(f, 0.09, v)))
def murmur(d, vol): return env(noise(d, vol, 0.0, 120) * (1 + 0.3 * np.sin(2 * np.pi * 0.7 * np.arange(int(d * SR)) / SR)), 0.3)
for k, f in enumerate((523, 659, 784, 1046)): put(0.15 + k * 0.09, env(sine(f, 0.18, 0.06)))
put(0.3, murmur(S["03_receipt"][0] - 0.3, 0.045))
for k in range(0, int(S["03_receipt"][0] * 1.3)): beep(0.6 + k / 1.3 + rng.uniform(0, 0.3), 2100 + 200 * (k % 2), 0.02)
put(S["00a_open"][0] + 0.05, env(sine(880, 0.25, 0.05) + sine(1100, 0.25, 0.04)))   # PA chime
s1 = S["01_beard"][0]
for k in range(4): put(s1 + 0.4 + k * 0.7, env(sine(180 - k * 20, 0.25, 0.04)))   # clock tick-tock low
s2 = S["02_mom"][0]; put(s2 + 0.2, noise(S["02_mom"][1] - s2, 0.03, 0.0, 15) * (1 + 0.5 * np.sign(np.sin(2 * np.pi * 7 * np.arange(int((S["02_mom"][1] - s2) * SR)) / SR))))  # cart rattle
s3, e3 = S["03_receipt"]; tr = s78.W("receipt", s3 + 1.0, e3 - 1.0); tx = s78.W("explodes", tr, e3 - 0.2)
put(s3, murmur(tr - s3, 0.04)); beep(tr - 0.25, 1600, 0.06)
# record scratch silence then boom
t_ = np.arange(int(0.3 * SR)) / SR; put(tr - 0.05, (noise(0.3, 0.2, 8, 3) * np.sin(2 * np.pi * (300 - 800 * t_) * t_)).astype(np.float32))
put(tx, thud(0.9, 1.6, 55)); put(tx, noise(2.5, 0.5, 1.8, 6)); put(tx + 0.05, noise(1.5, 0.3, 3, 1))
for k in range(12): put(tx + 0.3 + rng.uniform(0, 1.6), env(sine(rng.uniform(500, 1400), 0.12, 0.03, rng.uniform(200, 600))))
for k in range(5): put(tx + 0.4 + k * 0.33, env(noise(0.4, 0.15, 4, 2)))   # screams-ish bursts
s4, e4 = S["04_state"]; tb = s78.W("block", s4 + 0.6, e4 - 1.0); ts = s78.W("state", tb + 0.3, e4 - 0.2)
put(s4, noise(e4 - s4, 0.04, 0.0, 60)); whoosh(tb); whoosh(ts); put(ts, env(sine(392, 0.6, 0.06) + sine(523, 0.6, 0.05)))
s5, e5 = S["05_tie"]; put(s5, boo(e5 - s5 + 1.0, 0.05)); tt_ = s78.W("trying", s5 + 2.0, e5 - 1.0)
put(tt_ - 0.2, env(sine(2800, 0.5, 0.05) * (1 + 0.5 * np.sin(2 * np.pi * 40 * np.arange(int(0.5 * SR)) / SR))))   # whistle
for k, f in enumerate((392, 370, 349, 330)): put(e5 - 1.2 + k * 0.35, env(sine(f, 0.4 if k < 3 else 0.9, 0.06, f * (0.98 if k == 3 else 1))))  # sad trombone
out = np.clip(out, -0.95, 0.95)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", f"{px.EP}/sfx.wav"], input=out.tobytes(), check=True)
