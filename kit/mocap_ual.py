"""Drive the low-poly Goof cast with real motion capture (Quaternius Universal Animation Library 1+2, CC0).
Data: kit/mocap/ual.npz, baked by kit/mocap/bake_ual.py: per frame, unit directions of each body segment in
character space (+x right, +y forward, +z up), the hips orientation and hip height.

    import mocap_ual as MC
    MC.act(g, "Idle_Talking_Loop", t, x, y, face)                  # one clip
    MC.act(g, [("Idle_Loop", t, 0.3), ("OverhandThrow", t - t0, 0.7)], ...)   # blend
    MC.act(g, "Idle_Loop", t, x, y, face, hold={"R": (0, 1, -0.2)})          # right arm aimed forward to hold a prop
Floor contact goes through world.settle(): planted -> soles on the floor, airborne=True -> never below it.
Faces still come from g.set_face()."""
import json, math, os
import numpy as np
from mathutils import Matrix, Vector, Quaternion

_D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mocap")
_NPZ = None
META = json.load(open(os.path.join(_D, "ual.json")))
NAMES = META["names"]
IDX = {n: i for i, n in enumerate(NAMES)}
FPS = 30.0
_HR = Matrix([META["hips_rest"][0:3], META["hips_rest"][3:6], META["hips_rest"][6:9]])
_HRI = _HR.inverted()
REST_H = META["rest_hips"]
CLIPS = sorted(META["clips"])


def _data(name):
    global _NPZ
    if _NPZ is None:
        _NPZ = dict(np.load(os.path.join(_D, "ual.npz")))
    if name not in _NPZ:
        raise KeyError(f"no mocap clip {name}; have: {', '.join(CLIPS)}")
    return _NPZ[name]


def length(name):
    return len(_data(name)) / FPS


def sample(name, t, speed=1.0, loop=None):
    """dict: seg -> Vector dir, 'hips' -> Quaternion (relative to rest), 'hz' -> hip height ratio"""
    a = _data(name)
    n = len(a)
    if loop is None:
        loop = name.endswith("Loop") or "_Loop" in name
    f = max(0.0, t * speed * FPS)
    if loop:
        f = f % (n - 1)
    else:
        f = min(f, n - 1.001)
    i = int(f); w = f - i; j = min(i + 1, n - 1)
    row = a[i] * (1 - w) + a[j] * w
    out = {}
    for k, nm in enumerate(NAMES):
        out[nm] = Vector(row[k * 3:k * 3 + 3]).normalized()
    o = len(NAMES) * 3
    hm = Matrix([row[o:o + 3], row[o + 3:o + 6], row[o + 6:o + 9]])
    out["hips"] = (hm @ _HRI).to_quaternion().normalized()
    hp = row[o + 9:o + 12]
    out["hz"] = float(hp[2]) / REST_H
    return out


def blend(samples):
    """samples: list of (dict, weight)"""
    tot = sum(w for s, w in samples) or 1.0
    out = {}
    for nm in NAMES:
        v = Vector((0, 0, 0))
        for s, w in samples:
            v += s[nm] * (w / tot)
        out[nm] = v.normalized() if v.length > 1e-6 else samples[0][0][nm]
    q = samples[0][0]["hips"].copy(); acc = samples[0][1]
    for s, w in samples[1:]:
        if w <= 0:
            continue
        acc += w; q = q.slerp(s["hips"], w / acc)
    out["hips"] = q
    out["hz"] = sum(s["hz"] * w for s, w in samples) / tot
    return out


def _euler(obj, q):
    obj.rotation_mode = "XYZ"
    obj.rotation_euler = q.to_euler("XYZ")


def _aim(parent_w, rest_axis, d):
    cur = parent_w @ Vector(rest_axis)
    sw = cur.rotation_difference(d)
    child_w = sw @ parent_w
    return child_w, parent_w.inverted() @ child_w


def act(g, clips, t=0.0, x=0.0, y=0.0, face=0.0, speed=1.0, hold=None, airborne=False, crouch=0.0, amp=1.0, look=None):
    """pose Goof g from mocap. clips: name, or list of (name, local_t, weight).
    hold: {"R"|"L": dir} aims that whole arm (straight-ish) in character space, for props.
    amp < 1 eases the take toward a neutral stand (calmer acting). look: (yaw_deg, pitch_deg) head turn."""
    if isinstance(clips, str):
        s = sample(clips, t, speed)
    else:
        s = blend([(sample(nm, lt, speed), w) for nm, lt, w in clips])
    if amp < 1.0:
        neutral = sample("Idle_Loop", t * 0.5)
        s = blend([(s, amp), (neutral, 1 - amp)])
    hold = hold or {}
    for side, d in hold.items():
        sd = side.upper()
        if hasattr(d[0], "__len__"):          # (upper_arm dir, forearm dir)
            u, f = Vector(d[0]).normalized(), Vector(d[1]).normalized()
        else:
            u = Vector(d).normalized(); f = (u + Vector((0, 0.15, 0.1))).normalized()
        s[f"upper_arm.{sd}"] = u; s[f"forearm.{sd}"] = f; s[f"hand.{sd}"] = f
    R = Quaternion((0, 0, 1), -math.radians(face))
    g.root.location = (x, y, 0); g.root.rotation_mode = "XYZ"; g.root.rotation_euler = (0, 0, -math.radians(face))
    W = lambda nm: R @ s[nm]
    hips_w = R @ s["hips"]
    _euler(g.hips, s["hips"])
    g.hips.location = (0, 0, g.base_h * min(1.2, s["hz"]) - crouch * g.s)
    torso_w, l = _aim(hips_w, (0, 0, 1), W("spine")); _euler(g.torso, l)
    neck_w, l = _aim(torso_w, (0, 0, 1), W("neck"))
    if look:
        l = l @ Quaternion((0, 0, 1), -math.radians(look[0])) @ Quaternion((1, 0, 0), math.radians(look[1]))
    _euler(g.neck, l)
    for sd in ("L", "R"):
        lb = g.limbs[sd]
        sh_w, l = _aim(torso_w, (0, 0, -1), W(f"upper_arm.{sd}")); _euler(lb["sh"], l)
        el_w, l = _aim(sh_w, (0, 0, -1), W(f"forearm.{sd}")); _euler(lb["el"], l)
        _, l = _aim(el_w, (0, 0, -1), W(f"hand.{sd}")); _euler(lb["hand"], l)
        hp_w, l = _aim(hips_w, (0, 0, -1), W(f"thigh.{sd}")); _euler(lb["hp"], l)
        _, l = _aim(hp_w, (0, 0, -1), W(f"shin.{sd}")); _euler(lb["kn"], l)
    import world as WD
    g._z = 1.0 if airborne else 0.0
    WD._PENDING[id(g)] = g
    return s


# ---------------------------------------------------------------- clip names worth knowing
TALK = "Idle_Talking_Loop"; IDLE = "Idle_Loop"; ARMS = "Idle_FoldArms_Loop"; NO = "Idle_No_Loop"; YES = "Yes"
WALK = "Walk_Loop"; JOG = "Jog_Fwd_Loop"; SPRINT = "Sprint_Loop"; THROW = "OverhandThrow"; EAT = "Consume"
HIT = "Hit_Knockback"; HITC = "Hit_Chest"; HITH = "Hit_Head"; DEATH = "Death01"; JAB = "Punch_Jab"; CROSS = "Punch_Cross"
PICK = "PickUp_Table"; INTERACT = "Interact"; DANCE = "Dance_Loop"; CROUCH = "Crouch_Idle_Loop"; CARRY = "Walk_Carry_Loop"
PHONE = "Idle_TalkingPhone_Loop"; LAYUP = "LayToIdle"; PUSH = "Push_Loop"


# ---------------------------------------------------------------- collision check
def _pts(g):
    """sample points along every segment of g (world), with a radius"""
    out = []
    s = g.s
    for sd in ("L", "R"):
        lb = g.limbs[sd]
        for a, b, r in ((lb["sh"], lb["el"], 0.06), (lb["el"], lb["hand"], 0.05), (lb["hp"], lb["kn"], 0.07)):
            pa, pb = a.matrix_world.translation, b.matrix_world.translation
            for k in (0.25, 0.5, 0.75, 1.0):
                out.append((pa.lerp(pb, k), r * s, sd + a.name[-4:]))
        kn = lb["kn"]
        fo = getattr(g, "foot_off", (0.03, -0.43))
        for k in (0.3, 0.6, 0.85):
            out.append(((kn.matrix_world @ Vector((0, 0, fo[1] * s * k))), 0.05 * s, sd + "shin"))
    return out


def _body(g):
    """torso capsule: hips -> neck, radius"""
    return g.hips.matrix_world.translation, g.neck.matrix_world.translation, 0.2 * g.s


def _seg_dist(p, a, b):
    ab = b - a; t = max(0.0, min(1.0, (p - a).dot(ab) / max(1e-9, ab.dot(ab))))
    return (a + ab * t - p).length


def check(people, boxes=(), tol=0.02, floor=True):
    """returns a list of problems: limbs inside another person's torso, inside a box, or below the floor.
    boxes: list of (center, half_size) axis-aligned furniture boxes in world space."""
    import world as WD
    WD.settle()
    bad = []
    bodies = [(p, _body(p)) for p in people]
    for p in people:
        pts = _pts(p)
        for q, (a, b, r) in bodies:
            if q is p:
                continue
            for c, rr, nm in pts:
                if _seg_dist(c, a, b) < r + rr - tol:
                    bad.append(f"{p.root.name}.{nm} inside {q.root.name}"); break
        for c, rr, nm in pts:
            if floor and c.z < -tol:
                bad.append(f"{p.root.name}.{nm} below floor ({c.z:.2f})")
            for (bc, hs) in boxes:
                if all(abs(c[i] - bc[i]) < hs[i] + rr * 0.6 - tol for i in range(3)):
                    bad.append(f"{p.root.name}.{nm} inside box at {tuple(round(v, 1) for v in bc)}"); break
    return sorted(set(bad))
