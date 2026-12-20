import os, sys, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px, s65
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
m = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(px.EP, "..", "ep62_music", "music.mp3"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
mus = np.frombuffer(m, np.float32).copy(); mus = mus / (np.sqrt((mus ** 2).mean()) + 1e-6) * 0.045
mus = np.resize(mus, N); e = np.ones(N, np.float32); e[tt < 0.3] = tt[tt < 0.3] / 0.3
a0 = S["07_ass"][0]; tr = s65.W("retired", a0, S["07_ass"][1] - 1.2)
e[(tt >= a0 - 0.6) & (tt < tr)] = 0.0; out += mus * e
for w in (px.WORDS or []): put(w["start"], sine(1400, 0.02, 0.01))
put(S["00_hook"][0] + 0.9, noise(0.4, 0.12, 6, 16))                                    # throw whoosh
put(S["01_grip"][0], env(noise(0.25, 0.06, 10, 3)))                                    # leather squeak
put(S["02_ref"][0] + 0.2, noise(1.3, 0.06, 1.0, 2) * np.linspace(0.4, 1, int(1.3 * SR)))   # lace zip
for k in ("03_ball", "04_man"):
    put(S[k][0], sine(90, 0.5, 0.12, 50) * np.linspace(1, 0, int(0.5 * SR))); put(S[k][0] + 0.45, env(noise(0.08, 0.3, 40)))
put(S["04_man"][0] + 0.4, sine(300, 0.3, 0.05, 700))                                    # man rises
d0, d1 = S["06_down"][0], a0
tq = d0; dd = 0.9
while tq < d1 - 0.5:
    put(tq, noise(0.3, 0.09, 8, 10)); put(tq + 0.05, sine(120, 0.2, 0.08, 60)); tq += dd; dd = max(0.32, dd * 0.78)
put(a0 - 0.55, sine(55, 1.2, 0.18, 40) * np.linspace(1, 0, int(1.2 * SR)))              # drop to the bottom
tn = s65.W("nobody", a0, tr)
if tn:
    for i in range(3): put(tn + 0.15 * i, sine(880 + 220 * i, 0.12, 0.05))
put(tr, noise(px.TOTAL - tr, 0.16, 0.0, 30) * np.minimum(1, np.linspace(0, 3, int((px.TOTAL - tr) * SR))))
for f in (262, 330, 392): put(tr + 0.1, sine(f, 1.6, 0.04) * np.linspace(1, 0.2, int(1.6 * SR)))
out = np.clip(out, -0.95, 0.95)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", f"{px.EP}/sfx.wav"], input=out.tobytes(), check=True)
print("sfx ok")
