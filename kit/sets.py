"""Shared bits that used to be copied between episodes: indoor room, referee stripes, headset, thrown flags, rubble-free props.
    import sets as ST          (after `from field import *`)
Rooms are open toward +y, the camera looks toward -y. Image right is -x."""
import math
from goof import *
import street as STR
import moves as MV
import camop as CO
from moves import V, mix, LOW

ROT = (math.pi / 2, 0, math.pi)                             # text that faces the camera in a room
COCK = ((0.6, -0.1, 0.5), (0.25, -0.35, 0.9)); THROWN = ((0.3, 0.85, -0.25), (0.1, 0.98, -0.25))


def room(x0, wall, stripe, floor, name, w=15.0, h=12, y=-2.6):
    b = STR.Batch(name); m = lambda n, c: smat(name + n, c, "slab")
    b.box((w, 14, 0.1), (x0, 4.2, -0.05), m("f", floor)); b.box((w, 0.2, h), (x0, y, h / 2), m("w", wall)); b.box((w, 0.06, 0.22), (x0, y + 0.13, 0.11), m("s", stripe))
    return b


def stripes(g):
    """referee stripes as geometry: workbench ignores textures"""
    ink = smat("ink", (0.02, 0.02, 0.025), "slab"); s, bd = g.s, g.build
    tw, td = 0.205 * s * bd, 0.14 * s * bd ** 1.2; cc, qq = math.cos(math.pi / 8), math.sin(math.pi / 8)
    for i in range(0, 7, 2):
        x = (i - 3) * (2 * tw * 0.98 / 7); ax = min(abs(x) + tw * 0.06, tw * cc)
        d = td * cc if ax <= tw * qq else td * (cc - (cc - qq) * (ax - tw * qq) / (tw * (cc - qq)))
        box("ref_str", (tw * 0.15, 2 * d * 1.08, 0.47 * s), (x, 0, 0.245 * s), ink, g.torso)


def wear(o, par, loc=(0, 0, 0)):
    o.parent = par; o.matrix_parent_inverse.identity(); o.location = loc
    return o


def headset(g, col=(0.05, 0.05, 0.06)):
    s = g.s; m = smat("hset", col, "slab"); q = STR.Batch(g.root.name + "_hs")
    for e in (-1, 1):
        q.box((0.06, 0.14 * s, 0.16 * s), (e * 0.235 * s, 0, 0.36 * s), m)
    q.box((0.48 * s, 0.05, 0.035), (0, -0.02, 0.655 * s), m)
    for e in (-1, 1): q.box((0.03, 0.05, 0.28 * s), (e * 0.235 * s, -0.02, 0.52 * s), m)
    q.box((0.025, 0.24 * s, 0.025), (0.24 * s, 0.14 * s, 0.24 * s), m); q.ico(0.035, (0.19 * s, 0.26 * s, 0.22 * s), m)
    return wear(q.done(), g.neck)


def flag(name, col=(1.0, 0.82, 0.05), knot=(1.0, 0.5, 0.05)):
    c, k = smat(name + "c", col, "slab"), smat(name + "k", knot, "slab"); q = STR.Batch(name)
    q.box((0.36, 0.34, 0.025), (0, 0, 0), c); q.box((0.3, 0.025, 0.2), (-0.02, 0.19, -0.085), c, rx=0.3, ry=0.12); q.box((0.025, 0.28, 0.16), (0.195, 0, -0.07), c, rz=0.1, ry=-0.3); q.ico(0.05, (0.12, 0.22, -0.18), k)
    return q.done()


def pitch(t, t0):
    """arm pose for a throw that lets go at t0: wind up, snap, done"""
    return mix(COCK, THROWN, CO.ramp(t, t0 - 0.12, t0 + 0.05)) if t > t0 - 0.3 else mix(LOW, COCK, CO.ramp(t, t0 - 0.5, t0 - 0.3))


def fly(o, t, t0, p0, p1, dur=0.3, top=0.25, spin=9.0):
    """flag from the hand (p0) to the target (p1) at full speed, then it stays there"""
    u = max(0.0, min(1.0, (t - t0) / dur)); o.location = V(*p0).lerp(V(*p1), u) + V(0, 0, 4 * top * u * (1 - u)); w = spin * (1 - u) * (u > 0); o.rotation_euler = (w, 0.5 * w, 0.4)


def crown(g, dz=0.0):
    MV.fresh(); return g.neck.matrix_world @ V(0, 0, 0.76 * g.s + dz)


def longhair(g, col):
    """blockify's long styles read as bald from the front: side curtains, fringe and a back panel"""
    s = g.s; m = smat(g.root.name + "lh", col, "slab"); q = STR.Batch(g.root.name + "_lh")
    for e in (-1, 1): q.box((0.07 * s, 0.3 * s, 0.56 * s), (e * 0.235 * s, -0.03 * s, 0.4 * s), m); q.box((0.17 * s, 0.05 * s, 0.1 * s), (e * 0.1 * s, 0.2 * s, 0.6 * s), m, ry=e * 0.35)
    q.box((0.5 * s, 0.1 * s, 0.66 * s), (0, -0.21 * s, 0.34 * s), m)
    return wear(q.done(), g.neck)


def muscle(g, skin):
    """shirtless and jacked: pecs, abs and traps as geometry. Use with a skin-coloured jersey"""
    s, bd = g.s, g.build; d = 0.14 * s * bd ** 1.2; hi = smat("mus", tuple(min(1, c * 1.08) for c in skin), "slab"); lo = smat("musd", tuple(c * 0.72 for c in skin), "slab"); q = STR.Batch(g.root.name + "_mus")
    for e in (-1, 1):
        q.box((0.15 * s * bd, 0.07, 0.15 * s), (e * 0.085 * s * bd, d + 0.01, 0.36 * s), hi); q.box((0.15 * s * bd, 0.075, 0.018), (e * 0.085 * s * bd, d + 0.012, 0.28 * s), lo)
        for k in range(3): q.box((0.062 * s * bd, 0.06, 0.055 * s), (e * 0.038 * s * bd, d, (0.22 - 0.075 * k) * s), hi)
        q.box((0.05 * s * bd, 0.05, 0.03), (e * 0.11 * s * bd, d - 0.01, 0.12 * s), lo, ry=e * 0.6)
    q.box((0.014, 0.075, 0.36 * s), (0, d + 0.004, 0.22 * s), lo)
    return wear(q.done(), g.torso)
