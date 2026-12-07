"""Drive a blocky R6-style rig (root > hips > torso > neck, limbs[side]['sh'|'hp']) with real dance motion capture.
Data: kit/mocap/<trial>.json from pipeline/cmu_dance.py (CMU Graphics Lab Motion Capture Database, mocap.cs.cmu.edu).
The rotoscoped look comes from the real human timing plus a held-frame step (default 12 fps on a 24 fps render)."""
import json, math, os
from mathutils import Matrix, Vector, Quaternion

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mocap")
_CACHE = {}


def load(tid):
    if tid not in _CACHE:
        d = json.load(open(os.path.join(DIR, f"{tid}.json")))
        J = {n: i for i, n in enumerate(d["joints"])}
        F = d["frames"]
        # normalise: start centred at the origin, average facing toward +y (the rig's front)
        P = lambda f, n: Vector(F[f][J[n]])
        right = Vector((0, 0, 0))
        for f in range(0, len(F), max(1, len(F) // 40)):
            r = P(f, "rhipjoint") - P(f, "lhipjoint"); r.z = 0; right += r.normalized() if r.length > 1e-6 else r
        yaw = math.atan2(right.y, right.x)                         # we want right -> +x
        Rz = Matrix.Rotation(-yaw, 3, "Z")
        c0 = P(0, "root").copy(); c0.z = 0
        leg = sum(((P(f, "lhipjoint") - P(f, "ltibia")).length + (P(f, "lhipjoint") - P(f, "lfemur")).length * 0) for f in range(0, len(F), 10)) / len(range(0, len(F), 10))
        frames = []
        for f in range(len(F)):
            frames.append({n: Rz @ (P(f, n) - c0) for n in J})
        _CACHE[tid] = dict(frames=frames, fps=d.get("fps", 24), desc=d.get("desc", ""), leg=leg, n=len(frames))
    return _CACHE[tid]


def _basis(x_axis, z_axis):
    """rotation whose +x is along x_axis and +z as close to z_axis as possible"""
    z = z_axis.normalized(); x = (x_axis - z * x_axis.dot(z)).normalized(); y = z.cross(x)
    m = Matrix((x, y, z)).transposed()
    return m.to_quaternion()


def _aim(d):
    """rotation taking the rig's limb axis (-z, hanging down) onto direction d, without twist"""
    return Vector((0, 0, -1)).rotation_difference(d.normalized())


def frame_at(tid, t, hold=12, speed=1.0, loop=True):
    m = load(tid)
    tt = t * speed
    if hold:
        tt = math.floor(tt * hold) / hold                           # the held-frame "traced" judder
    i = int(tt * m["fps"])
    i = i % m["n"] if loop else min(i, m["n"] - 1)
    return m["frames"][i], m


def apply(rig, tid, t, pos, face=0.0, hold=12, speed=1.0, travel=0.6, amp=1.0, loop=True, offset=0.0):
    """pose `rig` from take `tid` at time t (seconds into the dance), standing at pos facing `face` degrees.
    travel scales how far the dancer drifts from pos; amp < 1 damps the moves toward a neutral stance."""
    P, m = frame_at(tid, t + offset, hold, speed, loop)
    root = rig.root
    root.rotation_mode = "XYZ"; root.rotation_euler = (0, 0, -math.radians(face))
    s = rig.dims["legL"] / max(0.3, m["leg"])
    drift = P["root"].copy(); drift.z = 0
    rest_hip = m["leg"]
    off = Vector((drift.x * travel * s, drift.y * travel * s, (P["root"].z - rest_hip) * s * 0.9))
    root.location = Vector(pos) + Matrix.Rotation(-math.radians(face), 3, "Z") @ Vector((off.x, off.y, 0))
    rig.hips.location = (0, 0, rig.base_h + off.z)

    ident = Quaternion()
    q_hips = _basis(P["rhipjoint"] - P["lhipjoint"], P["lowerback"] - P["root"])
    q_tor = _basis(P["rclavicle"] - P["lclavicle"], P["lowerneck"] - P["lowerback"])
    q_head = _basis(P["rclavicle"] - P["lclavicle"], P["head"] - P["lowerneck"])
    if amp < 1:
        q_hips = ident.slerp(q_hips, amp); q_tor = ident.slerp(q_tor, amp); q_head = ident.slerp(q_head, amp)
    for o in (rig.hips, rig.torso, rig.neck):
        o.rotation_mode = "QUATERNION"
    rig.hips.rotation_quaternion = q_hips
    rig.torso.rotation_quaternion = q_hips.inverted() @ q_tor
    rig.neck.rotation_quaternion = q_tor.inverted() @ q_head
    for side, js in (("L", ("lclavicle", "lwrist", "lhipjoint", "ltibia")), ("R", ("rclavicle", "rwrist", "rhipjoint", "rtibia"))):
        sh_, wr, hp_, an = js
        arm = _aim(P[wr] - P[sh_]); leg = _aim(P[an] - P[hp_])
        if amp < 1:
            arm = ident.slerp(arm, amp); leg = ident.slerp(leg, amp)
        L = rig.limbs[side]
        L["sh"].rotation_mode = "QUATERNION"; L["hp"].rotation_mode = "QUATERNION"
        L["sh"].rotation_quaternion = q_tor.inverted() @ arm
        L["hp"].rotation_quaternion = q_hips.inverted() @ leg
    return P


def pick(words=(), avoid=()):
    """take ids whose CMU description matches any of `words`"""
    idx = json.load(open(os.path.join(DIR, "index.json")))
    out = [k for k, v in idx.items() if any(w in v["desc"].lower() for w in words) and not any(a in v["desc"].lower() for a in avoid)]
    return sorted(out)
