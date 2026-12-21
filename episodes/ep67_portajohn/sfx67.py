import os, sys, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px, s67
SR = 44100; N = int((px.TOTAL + 0.3) * SR); out = np.zeros(N, np.float32); rng = np.random.default_rng(4)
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
def env(x, a=0.005):
    k = int(a * SR); x = x.copy(); x[:k] *= np.linspace(0, 1, k); return x
m = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(px.EP, "..", "ep67_music", "music.mp3"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
mus = np.frombuffer(m, np.float32).copy(); mus = mus / (np.sqrt((mus ** 2).mean()) + 1e-6) * 0.06
mus = np.resize(mus, N); e = np.ones(N, np.float32); e[tt < 0.5] = tt[tt < 0.5] / 0.5
q0 = s67.W("starting", S["08_qb"][0], S["08_qb"][1] - 1.5)
e[(tt >= S["08_qb"][0] - 0.8) & (tt < q0)] = 0.25
e[tt >= q0] = 0.0; out += mus * e
put(0, noise(S["01_since"][0], 0.03, 0.0, 80))                                                   # night air
h0 = S["02_hears"][0]; put(h0, noise(S["03_nachos"][0] - h0, 0.07, 0.0, 120))                  # muffled crowd
n0 = S["03_nachos"][0]
for i in range(10): put(n0 + i * 0.13 + 0.6, env(noise(0.05, 0.25, 60, 2)))                     # crunch
m0 = S["04_mail"][0]
for i in range(8): put(m0 + i * 0.18, noise(0.12, 0.08, 20, 1))                                  # rustle
f0 = s67.W("flush", S["05_flush"][0], S["05_flush"][0] + 1.5)
put(f0, noise(3.0, 0.3, 0.8, 30) * np.minimum(1, np.linspace(0, 6, int(3.0 * SR))))           # flush roar
tc = s67.W("christmas.", S["05_flush"][0], S["05_flush"][1] - 0.6) or S["05_flush"][1] - 0.6
for k in range(14):
    for f in (2093, 2637): put(tc - 0.3 + k * 0.14, env(sine(f, 0.25, 0.03)) * np.exp(-np.arange(int(0.25 * SR)) / SR * 14))
w0 = S["06_wife"][0]
for k in range(4):
    th = w0 + 0.4 + k * 0.8
    for dl, g in ((0, 1), (0.12, 0.5), (0.24, 0.25)): put(th + dl, sine(330, 0.18, 0.04 * g, 260))     # "hey" through pipe
b0 = S["07_baby"][0]; put(b0 + 0.3, sine(900, 0.35, 0.03, 1300)); put(b0 + 0.75, sine(1100, 0.3, 0.025, 800))
put(q0, noise(px.TOTAL - q0, 0.17, 0.0, 30) * np.minimum(1, np.linspace(0, 4, int((px.TOTAL - q0) * SR))))
put(q0 + 0.4, sine(1200, 0.4, 0.05))                                                            # ref whistle-ish
out = np.clip(out, -0.95, 0.95)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", f"{px.EP}/sfx.wav"], input=out.tobytes(), check=True)
print("sfx ok")
