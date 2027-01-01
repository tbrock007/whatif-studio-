"""Everything an episode's scene.py used to repeat. In scene.py, before anything else:
    import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit")); sys.path.insert(0, KIT)
    WORLD_CFG = dict(set="field"); TAIL = 0.35
    exec(compile(open(os.path.join(KIT, "scene_base.py")).read(), "scene_base.py", "exec"))
Gives: L, LE, W(line, word, nth), M(name, col), BG(name, h, kit(...), look), cast(...), props, PARK, E_, finish(SHOTS_, marks, LEAD, WALLS, allow)."""
import json, math, random, sys
from goof import *
from field import *
import street as STR
import world as WD
from blocky import blockify
import mocap_ual as MC
import camop as CO
import moves as MV
import sets as ST
from sets import ROT, pitch, fly, crown, wear
from moves import V, face_to, stand, lie, mir, mix, CHEER, LOW, DRINK, POINT, TRAY, BALLGRIP

TM = json.load(open(os.path.join(HERE, "timing.json"))); WJ = json.load(open(os.path.join(HERE, "words.json")))
DUR = TM[-1]["end"] + TAIL; L = {ln["id"]: ln["start"] for ln in TM}; LE = {ln["id"]: ln["end"] for ln in TM}; E_ = 0.12


def W(lid, word, nth=0):
    hits = [s for s, e, w in WJ.get(lid, []) if w.lower().strip(".,!?'\"") == word.lower()]
    assert hits, (lid, word, WJ.get(lid)); return L[lid] + hits[min(nth, len(hits) - 1)]


def M(name, col): return smat(name, col, "slab")


WHT_, BLK, GOLD = (0.97, 0.97, 0.97), (0.05, 0.05, 0.06), (1.0, 0.78, 0.15)
INK, WHT, STEEL, DARK, REDM, GOLDM = M("ink", (0.02, 0.02, 0.025)), M("white", WHT_), M("steel", (0.6, 0.62, 0.66)), M("dark", (0.1, 0.1, 0.12)), M("redm", (0.88, 0.1, 0.1)), M("goldm", GOLD)
WD.CAM.data.clip_end = 4000; WD.ball.location = (0, -3000, -500)
for _c in (WD.ball, *WD.ball.children_recursive): _c.hide_render = True
_wn = bpy.context.scene.world.node_tree.nodes["Background"]; _wn.inputs[0].default_value = (0.36, 0.5, 0.85, 1); _wn.inputs[1].default_value = 0.6
FACES = ("neutral", "determined", "shocked", "hyped", "smug", "sad", "scared", "stern", "flop", "bored", "stare")
SK = [(0.36, 0.23, 0.15), (0.93, 0.77, 0.64), (0.6, 0.42, 0.3), (0.45, 0.3, 0.2), (0.9, 0.73, 0.6), (0.75, 0.55, 0.4)]
PEOPLE, PROPS, PARK = [], [], V(0, -3000, -500); CHEER2 = {"R": CHEER, "L": mir(CHEER)}; DOWN = {"R": LOW, "L": mir(LOW)}


def kit(j, t, p, s=WHT_, sl=True): return dict(jersey=j, trim=t, pants=p, shoes=s, sleeves=sl)


def BG(name, h, k, look):
    g = Goof(name, h, k, look, faces=FACES); blockify(g, k, look); g.build = look.get("build", 1.0); PEOPLE.append(g); return g


def prop(b):
    o = b.done() if hasattr(b, "done") else b; PROPS.append(o); return o


def label(txt, size, m, par, loc, rot=ROT):
    o = text3d(txt, size, m, par, loc, rot)
    if par: o.matrix_parent_inverse.identity()
    return o


def confetti_kit(mats, n=40, seed=5):
    r = random.Random(seed); out = []
    for k in range(n):
        q = STR.Batch(f"conf{k}"); q.box((0.07, 0.012, 0.1), (0, 0, 0), mats[k % len(mats)]); out.append((prop(q), r.uniform(-3, 3), r.uniform(-2, 2.2), r.random(), r.uniform(0.5, 0.85)))

    def go(t, t0, x0, y0):
        for o, x, y, p, v in out:
            u = ((t - t0) * v * 0.55 + p) % 1.0; o.location = (x0 + x, y0 + y, 4.6 * (1 - u) + 0.03); o.rotation_euler = (5 * t + 9 * p, 3 * t, 7 * p)
    return go


def hold_up(o, g, side="R", dz=0.1, rx=math.pi / 2, dy=0.03):
    o.location = MV.hand(g, side) + V(0, dy, dz); o.rotation_euler = (rx, 0, 0)


def finish(shots, marks, lead, walls=(), allow=(), on_reset=None):
    def reset(t):
        for p in PEOPLE: p.root.location = PARK; p.root.rotation_euler = (0, 0, 0); p.lying = False
        for o in PROPS: o.location = PARK; o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1)
        if on_reset: on_reset(t)

    def wrap(fn, a, b):
        def f(t): reset(t); c = fn(t, a, b); WD.settle(); c.shoot()
        return f
    st = [s[1] for s in shots]; assert all(y > x for x, y in zip(st, st[1:])), [(s[0], round(s[1], 2)) for s in shots]
    S = []
    for i, (n, a, fn) in enumerate(shots):
        b = st[i + 1] if i + 1 < len(st) else DUR; S.append((n, a, b, wrap(fn, a, b), False))
    json.dump([[n, x, y] for n, x, y, f, q in S], open(os.path.join(HERE, "shots.json"), "w")); json.dump(dict(whips=[], tail=TAIL, **marks), open(os.path.join(HERE, "marks.json"), "w"))
    only = [x for x in os.environ.get("ONLY", "").split(",") if x]; S = [r for r in S if r[0] in only] if only and {"audit", "faces"} & set(sys.argv) else S   # ONLY=s_truck python3 scene.py audit: recheck one shot in seconds
    if "audit" in sys.argv: MV.audit(S, PEOPLE, walls, allow=allow)
    if "faces" in sys.argv: MV.faces(S, lead)
    if not {"audit", "faces"} & set(sys.argv): run(S, DUR)
