"""split the three long takes into voice/<id>.mp3. Cuts land on the quietest 20 ms near the wanted time"""
import sys, subprocess; sys.path.insert(0, "../../kit"); import align_local as A, numpy as np
C = dict(narrator=[("00_hook", 0, 5.5), ("01_mid", 5.5, 9.75), ("02_gym", 9.75, 12.2), ("03_two", 12.2, 17.3), ("05_rev", 17.3, 19.3), ("06_out", 19.3, 99)],
         ref=[("01_ref", 0, 1.6), ("02_ref", 1.6, 5.9), ("03_ref", 5.9, 7.4), ("03_s", 7.4, 10.95), ("04_ref", 10.95, 12.8), ("05_ref", 12.8, 15.75), ("06_ref", 15.75, 99)],
         greg=[("01_greg", 0, 1.25), ("02_greg", 1.25, 2.5), ("03_greg", 2.5, 3.35), ("04_greg", 3.35, 5.65), ("06_greg", 5.65, 99)])
for who, L in C.items():
    p = f"voice/raw/{who}_all.mp3"; x = A.load(p); q = lambda t: 0.0 if t <= 0 else min(len(x) / 16000, min((t + d for d in np.arange(-.14, .14, .01)), key=lambda u: float(np.square(x[int((u - .01) * 16000):int((u + .01) * 16000)]).sum()) if u < len(x) / 16000 else 0) if t < 90 else 99)
    for i, a, b in L:
        a, b = q(a), q(b); subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", p, "-ss", str(a), "-to", str(b), "-b:a", "192k", f"voice/{i}.mp3"], check=True); print(i, round(a, 2), round(b, 2), " ".join(w for _, w in A.hear(A.load(f"voice/{i}.mp3"))))
