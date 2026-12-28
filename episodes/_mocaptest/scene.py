import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "kit")); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="field")
from goof import *
import street as STR
import world as WD
from blocky import blockify
import mocap_ual as MC
WD.ball.hide_render = True
for _c in WD.ball.children_recursive: _c.hide_render = True
SC = bpy.context.scene
fl = cube((20, 20, 0.04), (0, 0, -0.02), smat("fl", (0.85, 0.85, 0.82), "slab"))
TEAL = (0.02, 0.45, 0.5); WHT = (0.97, 0.97, 0.97)
def BG(n, h, kit, look):
    g = Goof(n, h, kit, look, faces=("neutral", "shocked", "hyped", "smug"))
    blockify(g, kit, look); return g
CL = os.environ.get("CLIPS", "Idle_Talking_Loop,Walk_Loop,OverhandThrow,Consume").split(",")
G = [BG(f"g{k}", 1.85, dict(jersey=TEAL, trim=WHT, shorts=(0.8,0.8,0.85), socks=TEAL, shoes=WHT, sleeves=True, number=10+k),
        dict(skin=(0.6, 0.42, 0.3), hair=(0.1, 0.07, 0.05), hair_style="short", build=1.0 + 0.3 * (k % 2))) for k in range(len(CL))]
def shot(t):
    for k, (g, c) in enumerate(zip(G, CL)):
        g.set_face("hyped" if k % 2 else "neutral")
        MC.act(g, c, t, x=k * 3.0, y=0, face=0)
    fx = float(os.environ.get("FX", "0")); look((fx + 1.2, 4.2, 1.4), (fx, 0, 0.95), 35)
SHOTS = [("test", 0.0, 4.0, shot, False)]
if __name__ == "__main__":
    run(SHOTS, 4.0)
