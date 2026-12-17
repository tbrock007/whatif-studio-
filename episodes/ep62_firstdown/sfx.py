"""chiptune bed + 8-bit sfx for ep62, synced to px.py timings. writes sfx.wav"""
import os, sys, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import px
SR = 44100; N = int((px.TOTAL + 0.2) * SR); out = np.zeros(N, np.float32)
rng = np.random.default_rng(4)

def sq(f, d, duty=0.5, vol=0.2, slide=None):
    t = np.arange(int(d * SR)) / SR
    fr = np.full_like(t, f) if slide is None else np.linspace(f, slide, len(t))
    ph = np.cumsum(fr) / SR
    w = np.where((ph % 1.0) < duty, 1.0, -1.0) * vol
    env = np.minimum(1, (len(t) - np.arange(len(t))) / (0.01 * SR)); return w * env
def tri(f, d, vol=0.25):
    t = np.arange(int(d * SR)) / SR; ph = (t * f) % 1.0
    return (4 * np.abs(ph - 0.5) - 1) * vol * np.minimum(1, (len(t) - np.arange(len(t))) / (0.01 * SR))
def noise(d, vol=0.2, decay=8.0, lp=1):
    n = rng.uniform(-1, 1, int(d * SR))
    if lp > 1: n = np.convolve(n, np.ones(lp) / lp, "same")
    return n * vol * np.exp(-np.arange(len(n)) / SR * decay)
def put(t, s):
    i = int(t * SR); j = min(N, i + len(s))
    if 0 <= i < N: out[i:j] += s[: j - i]

S = px.SPANS; L = px.LINES
dick0 = S["05_dick"][0]
# --- music bed: bass + arp, 112 bpm, cuts dead at the fan line, back for the end card
beat = 60 / 112 / 2
prog = [(55, [220, 277, 330]), (49, [196, 247, 294]), (41.2, [165, 208, 247]), (46.25, [185, 233, 277])]
t = 0.0; i = 0
while t < px.TOTAL:
    bar = (i // 8) % 4; root, arp = prog[bar]
    live = t < dick0 - 0.15 or t > px.T_SHORT + 0.5
    if live:
        if i % 2 == 0: put(t, tri(root * 2, beat * 0.9, 0.16))
        put(t, sq(arp[i % 3] * 2, beat * 0.45, 0.25, 0.035))
        if i % 4 == 2: put(t, noise(0.05, 0.06, 60))
    t += beat; i += 1

# --- caption blips per word (quiet)
for w in (px.WORDS or []):
    put(w["start"], sq(1400, 0.018, 0.5, 0.025))
# --- 00 line paints on
s0 = S["00_hook"][0]
for k in range(4): put(s0 + 0.6 + k * 0.1, sq(600 + 300 * k, 0.05, 0.25, 0.07))
put(s0 + 1.1, sq(500, 0.22, 0.5, 0.08, 1500))
# --- 01 frame counter ticks
for k in range(int((S["02_green"][0] - S["01_paint"][0]) * 15)):
    put(S["01_paint"][0] + k / 15, sq(2400, 0.008, 0.5, 0.03))
# --- 02 scanner: blip per cell, low buzz on non-green
nx = S["03_body"][0]; full = nx - S["02_green"][0]
for c in range(24):
    tc = S["02_green"][0] + full * c / (1.25 * 24 * 1.0) / 1.0
    nongreen = c % 12 in (7, 8)
    put(tc, sq(180 if nongreen else 900 + 25 * c, 0.06 if nongreen else 0.03, 0.5, 0.07 if nongreen else 0.05))
# --- 03 runner whoosh across the line
put(S["03_body"][0] + 0.25, noise(0.9, 0.12, 3, 40))
put(S["03_body"][0] + 1.4, sq(300, 0.3, 0.5, 0.05, 120))      # slow-mo drop
# --- 04 crowd + whistle
c0 = S["04_fan"][0]; dur4 = dick0 - c0
cr = noise(dur4, 0.16, 0.0, 30) * np.linspace(0.3, 1, int(dur4 * SR)); put(c0, cr)
put(c0 + 0.8, sq(2800, 0.35, 0.5, 0.05) * (1 + 0.3 * np.sin(np.arange(int(0.35 * SR)) / SR * 2 * np.pi * 30)))
put(c0 + 1.3, sq(2800, 0.5, 0.5, 0.05))
# --- 05 freeze + zoom + telestrator
put(dick0, sq(900, 0.35, 0.5, 0.1, 110))                       # freeze-frame drop
put(dick0 + 0.05, noise(0.25, 0.15, 12))
put(px.T_DICK, noise(0.4, 0.07, 2, 3))                          # marker squeak
for k in range(3): put(px.T_DICK + 0.42 + k * 0.08, sq(1800, 0.04, 0.25, 0.05))
# --- 06 review: clock ticks, SHORT buzzer, end sting
r0 = S["06_review"][0]
for k in range(int((px.T_HE - 0.55 - r0) * 8)): put(r0 + k / 8, sq(3000, 0.01, 0.5, 0.04))
put(px.T_SHORT, sq(110, 0.55, 0.5, 0.12) + sq(116, 0.55, 0.5, 0.08))
put(px.T_SHORT + 0.75, sq(440, 0.12, 0.5, 0.07)); put(px.T_SHORT + 0.9, sq(330, 0.12, 0.5, 0.07)); put(px.T_SHORT + 1.05, sq(220, 0.5, 0.5, 0.08, 200))

out = np.clip(out, -0.95, 0.95)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", f"{px.EP}/sfx.wav"], input=out.tobytes(), check=True)
print("sfx ok", px.TOTAL)
