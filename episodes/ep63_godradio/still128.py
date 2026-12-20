import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s63, r128
r128.install(s63)
from PIL import Image
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
import time
for tt in sys.argv[2].split(","):
    t0 = time.time(); im = s63.frame63(float(tt)); print(tt, round(time.time() - t0, 2))
    Image.fromarray(im).resize((360, 640), Image.LANCZOS).save(f"{out}/s_{float(tt):05.2f}.png")
