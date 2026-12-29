"""Camera operator for the low-poly episodes. One shot = one Op; every move is a pure function of t, so frames can be
rendered in any order on any runner and always match.

    import camop as CO
    def s01(t):
        c = CO.Op((2, -4, 1.7), head, 30, t, seed=1)       # start framing: position, subject, lens
        c.push(a, a + 3, 0.25)                             # eased dolly, 25% closer
        c.orbit(a, a + 3, 20)                              # eased swing round the subject, degrees
        c.punch(W("01_x", "star"), 1.35)                   # zoom lands ON the word
        c.jolt(t_hit)                                      # one knock, settled in 0.35 s
        c.shoot()                                          # adds the handheld drift and aims the camera
    c.whip_out(t_cut, +1)  on the outgoing shot and  c.whip_in(t_cut, +1)  on the incoming one = a whip pan.
    CO.smear(img, t, cuts)  in compose.py adds its motion blur (Workbench has none).
    c.streamer(t0, t1)      the shaky cam. More than MAX_STREAMER windows in one episode raises an error.
    CO.faces(people)        which faces the current camera really sees: out of frame, turned away or blocked.
Only the drift is on by default, so a camera is never frozen and never jittery."""
import math

MAX_STREAMER = 2
_STREAMER = set()


def ease(u):
    """smootherstep: starts and stops with no visible kick"""
    u = max(0.0, min(1.0, u))
    return u * u * u * (u * (6 * u - 15) + 10)


def ramp(t, t0, t1):
    return ease((t - t0) / max(1e-6, t1 - t0))


def _wander(t, seed, speed=1.0):
    """slow unrepeating wander, about -1..1: periods of 3 to 9 seconds, nothing faster"""
    p = seed * 2.399
    return (0.55 * math.sin(0.71 * speed * t + p) + 0.3 * math.sin(1.23 * speed * t + 1.7 * p + 1.0)
            + 0.15 * math.sin(1.97 * speed * t + 2.3 * p + 2.0))


class Op:
    def __init__(self, pos, tgt, lens, t, seed=0, drift=1.0):
        self.pos, self.tgt = [float(v) for v in pos], [float(v) for v in tgt]
        self.lens, self.t, self.seed, self.drift_amt = float(lens), t, seed, drift
        self.pan = self.tilt = 0.0           # aim offsets in degrees, applied last

    # ------------------------------------------------ eased moves
    def push(self, t0, t1, amount):
        """dolly toward the subject by a fraction of the distance (negative = pull back)"""
        k = 1 - amount * ramp(self.t, t0, t1)
        self.pos = [q + (p - q) * k for p, q in zip(self.pos, self.tgt)]
        return self

    def pull(self, t0, t1, amount):
        return self.push(t0, t1, -amount)

    def orbit(self, t0, t1, deg):
        a = math.radians(deg) * ramp(self.t, t0, t1)
        dx, dy = self.pos[0] - self.tgt[0], self.pos[1] - self.tgt[1]
        self.pos[0] = self.tgt[0] + dx * math.cos(a) - dy * math.sin(a)
        self.pos[1] = self.tgt[1] + dx * math.sin(a) + dy * math.cos(a)
        return self

    def crane(self, t0, t1, dz):
        self.pos[2] += dz * ramp(self.t, t0, t1)
        return self

    def refocus(self, t0, t1, tgt, pos=None, lens=None):
        """ease onto a new subject (and optionally a new spot and lens) inside the same shot"""
        k = ramp(self.t, t0, t1)
        self.tgt = [a + (b - a) * k for a, b in zip(self.tgt, tgt)]
        if pos is not None:
            self.pos = [a + (b - a) * k for a, b in zip(self.pos, pos)]
        if lens is not None:
            self.lens += (lens - self.lens) * k
        return self

    # ------------------------------------------------ accents
    def punch(self, t_word, zoom=1.3, rise=0.2, hold=None, release=0.5):
        """fast zoom that is fully in when the word starts. hold=None keeps it in to the end of the shot"""
        k = ramp(self.t, t_word - rise, t_word)
        if hold is not None:
            k *= 1 - ramp(self.t, t_word + hold, t_word + hold + release)
        self.lens *= 1 + (zoom - 1) * k
        return self

    def jolt(self, t_hit, size=1.0, dur=0.35):
        """one knock down and back: a single damped swing, exactly zero again after dur"""
        a = (self.t - t_hit) / dur
        if 0 <= a < 1:
            k = math.sin(2 * math.pi * a) * (1 - a) ** 2 * size
            self.tilt -= 2.2 * k; self.pan += 0.9 * k
        return self

    def whip_out(self, t_cut, side=1, dur=0.2, deg=38):
        u = max(0.0, min(1.0, (self.t - (t_cut - dur)) / dur))
        self.pan += side * deg * u ** 3
        return self

    def whip_in(self, t_cut, side=1, dur=0.28, deg=38):
        u = max(0.0, min(1.0, (self.t - t_cut) / dur))
        self.pan -= side * deg * (1 - u) ** 3
        return self

    def streamer(self, t0, t1, size=1.0):
        """shaky streamer cam, faded in and out. Saved for the biggest moment"""
        _STREAMER.add((round(t0, 2), round(t1, 2)))
        if len(_STREAMER) > MAX_STREAMER:
            raise ValueError(f"streamer cam used {len(_STREAMER)} times, the limit is {MAX_STREAMER}: {sorted(_STREAMER)}")
        k = ramp(self.t, t0, t0 + 0.12) * (1 - ramp(self.t, t1 - 0.25, t1)) * size
        t = self.t
        self.pan += k * (1.3 * math.sin(17.1 * t) + 0.7 * math.sin(26.3 * t + 1))
        self.tilt += k * (1.1 * math.sin(19.7 * t + 2) + 0.6 * math.sin(29.9 * t))
        return self

    # ------------------------------------------------ result
    def solve(self):
        """final (pos, tgt, lens) as tuples"""
        d = [q - p for p, q in zip(self.pos, self.tgt)]
        dist = math.sqrt(sum(v * v for v in d)) or 1e-6
        yaw, pit = math.atan2(d[0], d[1]), math.asin(max(-1, min(1, d[2] / dist)))
        # drift is an angle that shrinks on long lenses, so it looks the same size on screen in every shot
        a = self.drift_amt * 30.0 / max(12.0, self.lens)
        s = self.seed * 7 + 1
        yaw += math.radians(self.pan + 0.55 * a * _wander(self.t, s))
        pit += math.radians(self.tilt + 0.4 * a * _wander(self.t, s + 1))
        sway = 0.006 * dist * self.drift_amt
        pos = [p + sway * _wander(self.t, s + 2 + i, 0.8) for i, p in enumerate(self.pos)]
        tgt = [pos[0] + dist * math.sin(yaw) * math.cos(pit), pos[1] + dist * math.cos(yaw) * math.cos(pit), pos[2] + dist * math.sin(pit)]
        return tuple(pos), tuple(tgt), self.lens

    def shoot(self):
        import world as WD
        p, q, l = self.solve()
        WD.look(p, q, l)
        return p, q, l


# ---------------------------------------------------------------- compose side (no Blender needed)
def smear(img, t, cuts, out=0.2, into=0.28, px=150):
    """sideways motion blur round each whip-pan cut time, strongest on the cut"""
    for tc in cuts:
        if tc - out <= t < tc + into:
            u = (t - tc + out) / out if t < tc else 1 - (t - tc) / into
            r = int(px * max(0.0, u) ** 2)
            if r > 1:
                import numpy as np
                from PIL import Image
                a = np.asarray(img).astype(np.float32); w = a.shape[1]
                c = np.cumsum(np.pad(a, ((0, 0), (r + 1, r), (0, 0)), mode="edge"), axis=1, dtype=np.float64)
                a = (c[:, 2 * r + 1:2 * r + 1 + w] - c[:, :w]) / (2 * r + 1)
                return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), img.mode)
    return img


# ---------------------------------------------------------------- blocked-camera check
def faces(people, margin=0.03):
    """{name: 'ok' | 'out of frame' | 'turned away' | 'blocked by X'} for the camera as it stands now"""
    import bpy
    from bpy_extras.object_utils import world_to_camera_view as w2c
    from mathutils import Vector
    import world as WD
    WD.settle(); bpy.context.view_layer.update()
    sc, cam = bpy.context.scene, WD.CAM
    dg = bpy.context.evaluated_depsgraph_get(); eye = cam.matrix_world.translation
    res = {}
    for g in people:
        nm = g.root.name
        m = g.neck.matrix_world
        fwd = (m.to_3x3() @ Vector((0, 1, 0))).normalized()
        pts = [m @ Vector((x * g.s, g.fy + 0.05 * g.s, z * g.s)) for x, z in ((0, 0.3), (-0.09, 0.36), (0.09, 0.36), (0, 0.16))]
        v = [w2c(sc, cam, p) for p in pts]
        if any(q.z <= 0 or not (margin < q.x < 1 - margin and margin < q.y < 1 - margin) for q in v):
            res[nm] = "out of frame"; continue
        if fwd.dot((eye - pts[0]).normalized()) < 0.35:
            res[nm] = "turned away"; continue
        hits = []
        for p in pts:
            d = p - eye
            ok, _, _, _, ob, _ = sc.ray_cast(dg, eye, d.normalized(), distance=d.length - 0.03)
            if ok:
                hits.append(ob.name)
        res[nm] = f"blocked by {hits[0]}" if len(hits) >= 2 else "ok"
    return res


def crowding(people, near=0.9):
    """names of people standing close enough to the lens, and in front of it, to fill the edge of the frame"""
    import world as WD
    from mathutils import Vector
    eye = WD.CAM.matrix_world.translation
    ahead = WD.CAM.matrix_world.to_3x3() @ Vector((0, 0, -1))
    out = []
    for g in people:
        d = g.neck.matrix_world.translation + Vector((0, 0, 0.3 * g.s)) - eye
        if d.length < near and d.dot(ahead) > 0:
            out.append(g.root.name)
    return out
