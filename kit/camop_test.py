"""python3 kit/camop_test.py: numeric checks on the camera moves (no Blender needed)."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import camop as CO
FPS = 24
P, Q = (1.5, -5, 1.7), (0, 0, 1.5)


def aim(op):
    p, q, l = op.solve(); d = [b - a for a, b in zip(p, q)]
    return math.degrees(math.atan2(d[0], d[1])), math.degrees(math.asin(d[2] / math.dist(p, q))), l, math.dist(p, Q)


def series(fn, a=0.0, b=6.0):
    return [aim(fn(CO.Op(P, Q, 30, a + i / FPS, seed=3))) for i in range(int((b - a) * FPS))]


def flips(v):
    d = [y - x for x, y in zip(v, v[1:])]
    return sum(1 for x, y in zip(d, d[1:]) if x * y < 0)


drift = series(lambda c: c)
step = max(abs(b[0] - a[0]) for a, b in zip(drift, drift[1:]))
assert 0 < step < 0.06, step                                  # degrees per frame
assert flips([d[0] for d in drift]) <= 6                      # changes direction about once a second at most
push = series(lambda c: c.push(1, 4, 0.3))
sp = [abs(b[3] - a[3]) for a, b in zip(push, push[1:])]
assert max(sp[24:27]) < 0.25 * max(sp) and max(sp[93:96]) < 0.25 * max(sp)          # eases in and out
base = CO.Op(P, Q, 30, 2.0)
assert CO.Op(P, Q, 30, 2.0).punch(2.0, 1.4).lens == 30 * 1.4 and CO.Op(P, Q, 30, 1.79).punch(2.0, 1.4).lens == 30   # lands on the word
o = CO.Op(P, Q, 30, 9).orbit(0, 1, 90)
assert abs(math.dist(o.pos, Q) - math.dist(P, Q)) < 1e-6      # orbit keeps its distance
assert CO.Op(P, Q, 30, 2.36).jolt(2.0).tilt == 0 and max(abs(CO.Op(P, Q, 30, 2 + i / 100).jolt(2.0).tilt) for i in range(35)) > 0.8
assert aim(CO.Op(P, Q, 30, 3.3, seed=3)) == aim(CO.Op(P, Q, 30, 3.3, seed=3))       # same t, same frame
try:
    for k in range(3):
        CO.Op(P, Q, 30, 1).streamer(k * 5, k * 5 + 1)
    raise SystemExit("streamer limit did not trip")
except ValueError:
    pass
print("camop ok: drift max %.3f deg/frame, %d direction changes in 6 s" % (step, flips([d[0] for d in drift])))
