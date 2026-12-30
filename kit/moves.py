"""Shared acting, prop and checking helpers for the low-poly episodes (were copied from episode to episode before ep86).

    import moves as MV
    MV.stand(g, t, x, y, face, "hyped", hold={"R": MV.CHEER})     MV.lie(g, clip, a, x, y, face)
    MV.hand(g, "R")  MV.mid(g)  MV.carry(prop, g)  MV.weld(prop, g, "R", dir)  MV.arm_to(g, "R", point)
    MV.audit(SHOTS, PEOPLE, WALLS)   MV.faces(SHOTS, LEAD)   MV.clip(SHOTS, t0, t1, out)
Angles: face 0 looks along +y, 90 along +x."""
import math
import bpy
import world as WD
import mocap_ual as MC
import camop as CO
from mathutils import Vector, Quaternion

CHEER = ((0.35, 0.35, 0.85), (0.05, 0.15, 1.0))            # arm up
DRINK = ((0.12, 0.55, -0.82), (-0.1, 0.95, 0.25))          # holding a drink, elbow bent
LOW = ((0.28, 0.1, -0.95), (0.2, 0.3, -0.9))               # hanging, relaxed
POINT = ((0.1, 0.9, 0.1), (0.0, 1.0, 0.12))                # straight out in front
TRAY = {"L": ((0.1, 0.5, -0.85), (0.3, 0.95, 0.08)), "R": ((-0.1, 0.5, -0.85), (-0.3, 0.95, 0.08))}
BALLGRIP = {"R": ((-0.25, 0.7, -0.6), (-0.5, 0.75, 0.5)), "L": ((0.25, 0.7, -0.6), (0.5, 0.75, 0.5))}


def V(x, y, z=0.0):
    return Vector((x, y, z))


def mir(h):
    """the same pose for the other arm"""
    return tuple((-a, b, c) for a, b, c in h)


def mix(p, q, u):
    """blend two (upper arm, forearm) poses"""
    return tuple(tuple(V(*a).lerp(V(*b), u)) for a, b in zip(p, q))


def face_to(a, b):
    return math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))


def fresh():
    WD.settle(); bpy.context.view_layer.update()


def stand(g, t, x, y, face, ex, clip=MC.IDLE, amp=0.6, z=0.0, **k):
    g.set_face(ex); MC.act(g, clip, t, x, y, face, amp=amp, **k); g.root.location.z = z


def lie(g, clip, a, x, y, face, z=0.0):
    """knockdown clip: the whole body, not just the soles, is kept on top of the grass"""
    MC.act(g, clip, a, x, y, face, airborne=True); fresh()
    pts = [(c, r) for c, r, n in MC._pts(g)]
    for ob in (g.hips, g.torso, g.neck):
        m = ob.matrix_world
        td = 0.17 * g.s * g.build ** 1.2 if ob is not g.neck else 0.21 * g.s
        for zz in ((0.0, 0.25, 0.47) if ob is g.torso else (0.1, 0.35, 0.6) if ob is g.neck else (0.0,)):
            pts.append((m @ V(0, 0, zz * g.s), td))
    lo = min(c.z - r for c, r in pts)
    if a > 0.25 or lo < 0:
        g.hips.location.z -= lo
    g.root.location.z = z; g.lying = True


def head(g, dz=0.0):
    """eye-level aim point for someone standing at root height z"""
    return V(g.root.location.x, g.root.location.y, g.root.location.z + 1.38 * g.s + dz)


def spot(p, face, dist, side, z):
    """camera spot: dist in front of someone facing `face`, side metres to their right"""
    a = math.radians(face); q = V(p[0], p[1]) + V(math.sin(a), math.cos(a)) * dist + V(math.cos(a), -math.sin(a)) * side
    return (q.x, q.y, z)


# ---------------------------------------------------------------- hands and props
def hand(g, side="R"):
    fresh(); return g.limbs[side]["hand"].matrix_world.translation.copy()


def mid(g):
    return (hand(g, "L") + hand(g, "R")) / 2


def carry(o, g, side="R", dz=0.05, fwd=0.04, tilt=0.0):
    """prop kept upright in the hand, in world space (cups, bottles, trays)"""
    h = hand(g, side); a = -g.root.rotation_euler[2]
    o.location = h + V(math.sin(a) * fwd, math.cos(a) * fwd, dz); o.rotation_euler = (tilt, 0, -a)


def weld(o, g, side, d, slip=0.0):
    """long prop (built along +z, grip at its origin) held in the fist and pointing along world direction d"""
    d = Vector(d).normalized(); o.rotation_mode = "XYZ"
    o.location = hand(g, side) + d * slip; o.rotation_euler = V(0, 0, 1).rotation_difference(d).to_euler()


def arm_to(g, side, p):
    """pose that points this arm straight at world point p: pass it in hold on the next stand()"""
    fresh(); sh = g.limbs[side]["sh"].matrix_world.translation
    d = Quaternion((0, 0, 1), -g.root.rotation_euler[2]) @ (Vector(p) - sh)
    return tuple(d.normalized())


# ---------------------------------------------------------------- checks
def each(shots, step):
    for n, a, b, f, s in shots:
        t = a + 0.02
        while t < b:
            f(t); bpy.context.view_layer.update(); yield n, t
            t += step


def audit(shots, people, walls=(), step=0.12, cam_ok=None, allow=()):
    """limbs in bodies or walls, under the floor, bodies too close, the lens crowded.
    allow: substrings of problems that are meant (a bite, a hand on a shoulder). Each one is printed so it is never hidden."""
    probs = {}

    def add(k, t):
        probs.setdefault(k, []).append(round(t, 2))
    for n, t in each(shots, step):
        live = [p for p in people if p.root.location.z > -100]
        for pr in MC.check(live, walls, floor=all(abs(p.root.location.z) < 0.01 for p in live)):
            add(f"{n}: {pr}", t)
        for i, p in enumerate(live):
            for q in live[i + 1:]:
                d = (p.hips.matrix_world.translation - q.hips.matrix_world.translation).to_2d().length
                if d < 0.32 * (p.s * p.build + q.s * q.build):
                    add(f"{n}: {p.root.name}/{q.root.name} too close", t)
        for nm in CO.crowding(live, 0.75):
            add(f"{n}: lens crowded by {nm}", t)
        e = WD.CAM.matrix_world.translation
        if e.z < 0.15 or (cam_ok and not cam_ok(n, e)):
            add(f"{n}: camera in the wall or floor", t)
    bad = 0
    for pr, ts in sorted(probs.items(), key=lambda x: -len(x[1])):
        ok = any(s in pr for s in allow); bad += not ok
        print("MEANT" if ok else "CLIP", pr, "x", len(ts), ts[:5], flush=True)
    print("audit done", bad, "problems", flush=True)


def faces(shots, lead, step=0.25):
    bad = {}
    for n, t in each(shots, step):
        for k, v in CO.faces([p for p in lead.get(n, []) if p.root.location.z > -100]).items():
            if v != "ok":
                bad.setdefault((n, k, v), []).append(round(t, 2))
    for k, ts in bad.items():
        print("FACE", *k, "x", len(ts), ts[:8], flush=True)
    print("faces done", len(bad), flush=True)
