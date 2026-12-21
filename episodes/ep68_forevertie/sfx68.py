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
for k in range(int((S["02_2041"][0] - S["01_still"][0]) * 1.1)): put(S["01_still"][0] + 0.25 / 1.1 + k / 1.1, env(noise(0.08, 0.35, 40, 6)))
tm = s68.W("married", S["02_2041"][0], S["02_2041"][1] - 1.2)
for k in range(6): put(tm + k * 0.35, env(sine(1318 if k % 2 else 1568, 0.6, 0.04)) * np.exp(-np.arange(int(0.6 * SR)) / SR * 5))
def saw(f0, f1, d, vol, vib=0.04, vr=6.0):
    t = np.arange(int(d * SR)) / SR; fr = np.linspace(f0, f1, len(t)) * (1 + vib * np.sin(2 * np.pi * vr * t))
    ph = np.cumsum(fr) / SR; x = 2 * (ph % 1.0) - 1
    x = np.convolve(x, np.ones(6) / 6, "same"); return x * vol
def wet(d, vol):                                                        # bubbly wet layer
    x = noise(d, 1.0, 0.0, 40) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 9 * np.arange(int(d * SR)) / SR)))
    return x * vol
def mp3(p, vol):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(r, np.float32).copy(); return x / (np.abs(x).max() + 1e-6) * vol
B = os.path.join(px.EP, "..", "ep68_bellow", "sfx")
tn = s68.W("noises", S["04_noises"][0], S["04_noises"][0]) or S["04_noises"][0]
BC = os.environ.get("BRADY_CLIPS")
if BC:                                                                          # user-supplied clips, kept out of the repo
    c1 = mp3(f"{BC}/be683ccb-tom-brady-piss-missile.mp3", 0.95); c2 = mp3(f"{BC}/43df5cf7-tom-brady-oooaaa.mp3", 0.95)
    t1 = S["04_noises"][1] + 0.1; put(t1, c1); put(t1 + len(c1) / SR + 0.15, c2)
else:
    put(S["04_noises"][1] + 0.05, mp3(f"{B}/bellow3.mp3", 0.9))                     # Brady bellow, solo
    put(S["03_booth"][1] - 1.0, mp3(f"{B}/bellow1.mp3", 0.25))
tw2 = s68.W("answered", S["05_mating"][0], S["05_mating"][0] + 3)
put(tw2 + 0.4, mp3(f"{B}/whalecall.mp3", 0.55))                                   # whale answers
# constant chaos
put(0, noise(px.TOTAL, 0.06, 0.0, 30))                                          # crowd roar whole way
for k in range(int(px.TOTAL / 1.1)):
    tp = k * 1.1 + rng.uniform(0, 0.3); put(tp, noise(0.5, 0.12, 14, 3))         # firework pops
for k in range(int(px.TOTAL / 6.0)):
    tp = k * 6.0 + rng.uniform(0, 1.0); put(tp, env(saw(233, 233, 0.5, 0.07, vib=0.0) + saw(311, 311, 0.5, 0.05, vib=0.0), 0.02))  # air horn
s2 = S["02_2041"][0]
for k in range(int((px.TOTAL - s2) / 1.6)):
    put(s2 + k * 1.6, env(sine(600, 0.8, 0.0, 1200) , 0.05)); put(s2 + k * 1.6 + 0.8, env(sine(1200, 0.8, 0.0, 600), 0.05))
put(m0, noise(S["06_whale"][0] - m0, 0.06, 0.0, 200))                                            # underwater
tw = s68.W("humpback", m0, m0 + 2.0)
for k, (f0, f1, d) in enumerate(((260, 620, 1.1), (700, 300, 0.9), (380, 520, 1.0))):
    put(m0 + 0.3 + k * 0.9, env(sine(f0, d, 0.035, f1, vib=0.02), 0.05))
for k, (f0, f1, d) in enumerate(((180, 700, 1.4), (900, 240, 1.2))):
    pass  # (env(sine(f0, d, 0.06, f1, vib=0.03), 0.08))
w0 = S["06_whale"][0]
for k in range(int((px.TOTAL - w0) * 1.5)):
    if k % 2 == 0: put(w0 + 0.2 + k / 1.5, env(sine(420, 0.45, 0.04, 760, vib=0.03), 0.04))
out = np.clip(out, -0.95, 0.95)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", f"{px.EP}/sfx.wav"], input=out.tobytes(), check=True)
print("sfx ok")
