import os, sys, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px, s71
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
def bells(t0, d, vol=0.03):
    for k in range(int(d * 6)):
        put(t0 + k / 6 + rng.uniform(0, 0.03), env(sine(2600 + rng.uniform(-200, 200), 0.12, vol) * np.exp(-np.arange(int(0.12 * SR)) / SR * 30)))
JB = [(659, 1), (659, 1), (659, 2), (659, 1), (659, 1), (659, 2), (659, 1), (784, 1), (523, 1.5), (587, 0.5), (659, 4)]   # jingle bells (PD)
def musicbox(t0, vol=0.04, beat=0.22):
    tc = t0
    for f, d in JB:
        put(tc, sine(f * 2, 0.5, vol) * np.exp(-np.arange(int(0.5 * SR)) / SR * 6)); tc += d * beat
    return tc
s1, e1 = S["01_signed"]; bells(s1, e1 - s1); musicbox(s1 + 0.2)
ts = s71.W("signed", s1, e1 - 1.5); put(ts, noise(e1 - ts, 0.06, 0.0, 30))
for k in range(4): put(ts + 0.1 + k * 0.12, env(sine(330 + 40 * k, 0.1, 0.05)))                      # signing scribble
s2, e2 = S["02_cut"]; tc = s71.W("cut", s2, s2 + 2.5)
put(s2 + 0.05, noise(0.25, 0.5, 18, 6))                                                                 # calendar slam
put(tc - 0.1, sine(200, 0.6, 0.12, 80))                                                                 # sad slide
bells(tc, e2 - tc + 0.2, 0.02)
s3, e3 = S["03_waivers"]; put(s3, noise(e3 - s3, 0.07, 0.0, 30)); bells(s3, e3 - s3); musicbox(s3 + 0.3, 0.035)
s4, e4 = S["04_reindeer"]; tm = s71.W("missed", s4, e4 - 1.0)
for k in range(int((tm - s4) * 7)): put(s4 + k / 7, noise(0.05, 0.12, 60, 4))                        # hooves
put(tm - 0.2, noise(0.12, 0.6, 30, 3) + 0.0); put(tm - 0.2, sine(90, 0.2, 0.3, 50))                    # kick thud
put(tm + 0.4, noise(1.6, 0.25, 1.5, 60))                                                                # stadium groan
put(tm + 0.4, sine(160, 1.4, 0.06, 110))
out = np.clip(out, -0.95, 0.95)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", f"{px.EP}/sfx.wav"], input=out.tobytes(), check=True)
print("sfx ok")
