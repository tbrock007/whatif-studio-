"""Edit decision list: tighten an episode after the voice is recorded, without re-recording or re-animating.
edit.json in the episode folder: {"speed": 1.2, "cut": [[a, b], ...]}  (times on the original voice timeline)
new_to_old(T) maps final-video time -> original time; old_to_new(t) the reverse; new_dur(DUR) the final length."""
import json, os


class EDL:
    def __init__(self, ep_dir, dur):
        p = os.path.join(ep_dir, "edit.json")
        cfg = json.load(open(p)) if os.path.exists(p) else {}
        self.speed = float(cfg.get("speed", 1.0))
        cuts = sorted(cfg.get("cut", []))
        self.keep = []; t = 0.0
        for a, b in cuts:
            if a > t:
                self.keep.append((t, a))
            t = max(t, b)
        if t < dur:
            self.keep.append((t, dur))
        self.dur_old = dur
        self.active = self.speed != 1.0 or bool(cuts)

    def new_dur(self):
        return sum(b - a for a, b in self.keep) / self.speed

    def new_to_old(self, T):
        acc = 0.0
        for a, b in self.keep:
            L = (b - a) / self.speed
            if T <= acc + L:
                return a + (T - acc) * self.speed
            acc += L
        return self.keep[-1][1]

    def old_to_new(self, t):
        acc = 0.0
        for a, b in self.keep:
            if t < a:
                return acc
            if t <= b:
                return acc + (t - a) / self.speed
            acc += (b - a) / self.speed
        return acc

    def ffmpeg_filter(self, label_in="0:a", label_out="aout"):
        parts = []
        for i, (a, b) in enumerate(self.keep):
            parts.append(f"[{label_in}]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS[s{i}]")
        cat = "".join(f"[s{i}]" for i in range(len(self.keep)))
        parts.append(f"{cat}concat=n={len(self.keep)}:v=0:a=1[c]")
        parts.append(f"[c]atempo={self.speed:.4f}[{label_out}]")
        return ";".join(parts)
