import os, sys, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px, s68
SR = 44100; N = int((px.TOTAL + 0.3) * SR); out = np.zeros(N, np.float32); rng = np.random.default_rng(4)
S = px.SPANS; tt = np.arange(N) / SR
def put(t, s):
    i = int(t * SR); j = min(N, i + len(s))
    if 0 <= i < N: out[i:j] += s[: j - i]
def sine(f, d, vol, f1=None, vib=0.0):
    t = np.arange(int(d * SR)) / SR; fr = np.full_like(t, f) if f1 is None else np.linspace(f, f1, len(t))
    if vib: fr = fr * (1 + vib * np.sin(2 * np.pi * 5.5 * t))
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * vol
def noise(d, vol=0.2, decay=8.0, lp=1):
    n = rng.uniform(-1, 1, int(d * SR))
    if lp > 1: n = np.convolve(n, np.ones(lp) / lp, "same")
    return n * vol * np.exp(-np.arange(len(n)) / SR * decay)
def env(x, a=0.01):
    k = int(a * SR); x = x.copy(); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k); return x
m = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(px.EP, "..", "ep62_music", "music.mp3"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
mus = np.frombuffer(m, np.float32).copy(); mus = mus / (np.sqrt((mus ** 2).mean()) + 1e-6) * 0.045
mus = np.resize(mus, N); e = np.ones(N, np.float32); e[tt < 0.3] = tt[tt < 0.3] / 0.3
m0 = S["05_mating"][0]; e[(tt >= m0) & (tt < S["06_whale"][0])] = 0.0; out += mus * e
for w in (px.WORDS or []): put(w["start"], sine(1400, 0.02, 0.01))
put(0, noise(S["03_booth"][0], 0.08, 0.0, 30))                                                  # crowd bed
for k in range(int((S["02_2041"][0] - S["01_still"][0]) * 1.1)): put(S["01_still"][0] + 0.25 / 1.1 + k / 1.1, env(noise(0.08, 0.35, 40, 6)))
tm = s68.W("married", S["02_2041"][0], S["02_2041"][1] - 1.2)
for k in range(6): put(tm + k * 0.35, env(sine(1318 if k % 2 else 1568, 0.6, 0.04)) * np.exp(-np.arange(int(0.6 * SR)) / SR * 5))
n0, n1 = S["04_noises"][0] - 0.2, S["05_mating"][0]
for k, (f0, f1) in enumerate(((180, 260), (300, 140), (220, 360), (140, 120), (260, 190))):
    put(n0 + k * (n1 - n0) / 5, env(sine(f0, (n1 - n0) / 5 * 0.95, 0.07, f1, vib=0.03), 0.03))      # synth hums, not a voice
put(m0, noise(S["06_whale"][0] - m0, 0.06, 0.0, 200))                                            # underwater
tw = s68.W("humpback", m0, m0 + 2.0)
for k, (f0, f1, d) in enumerate(((260, 620, 1.1), (700, 300, 0.9), (380, 520, 1.0))):
    put(m0 + 0.3 + k * 0.9, env(sine(f0, d, 0.035, f1, vib=0.02), 0.05))
for k, (f0, f1, d) in enumerate(((180, 700, 1.4), (900, 240, 1.2))):
    put(tw + 0.2 + k * 1.2, env(sine(f0, d, 0.06, f1, vib=0.03), 0.08))
w0 = S["06_whale"][0]
for k in range(int((px.TOTAL - w0) * 1.5)):
    if k % 2 == 0: put(w0 + 0.2 + k / 1.5, env(sine(420, 0.45, 0.04, 760, vib=0.03), 0.04))
out = np.clip(out, -0.95, 0.95)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", f"{px.EP}/sfx.wav"], input=out.tobytes(), check=True)
print("sfx ok")
