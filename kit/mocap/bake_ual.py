"""Bake Quaternius UAL clips to per-frame segment directions in character space (+Y forward, +Z up).
python3 bake_ual.py out.npz file1.glb file2.glb"""
import bpy, sys, numpy as np, json
from mathutils import Matrix, Vector
out = sys.argv[1]; files = sys.argv[2:]
SEG = {  # name: (from bone head, to: ("head"|"tail", bone))
    "spine": ("DEF-hips", ("head", "DEF-neck")),
    "neck": ("DEF-neck", ("tail", "DEF-head")),
    "upper_arm.L": ("DEF-upper_arm.L", ("head", "DEF-forearm.L")), "forearm.L": ("DEF-forearm.L", ("head", "DEF-hand.L")),
    "hand.L": ("DEF-hand.L", ("head", "DEF-f_middle.01.L")),
    "upper_arm.R": ("DEF-upper_arm.R", ("head", "DEF-forearm.R")), "forearm.R": ("DEF-forearm.R", ("head", "DEF-hand.R")),
    "hand.R": ("DEF-hand.R", ("head", "DEF-f_middle.01.R")),
    "thigh.L": ("DEF-thigh.L", ("head", "DEF-shin.L")), "shin.L": ("DEF-shin.L", ("head", "DEF-foot.L")),
    "thigh.R": ("DEF-thigh.R", ("head", "DEF-shin.R")), "shin.R": ("DEF-shin.R", ("head", "DEF-foot.R")),
    "foot.L": ("DEF-foot.L", ("head", "DEF-toe.L")), "foot.R": ("DEF-foot.R", ("head", "DEF-toe.R")),
}
NAMES = list(SEG)
bpy.ops.wm.read_factory_settings(use_empty=True)
clips = {}; meta = {}
for f in files:
    before = set(bpy.data.actions); objs = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f)
    acts = [a for a in bpy.data.actions if a not in before]
    arm = [o for o in bpy.data.objects if o.type == "ARMATURE" and o not in objs][0]
    if arm.animation_data is None:
        arm.animation_data_create()
    S = bpy.context.scene
    UE = "pelvis" in arm.pose.bones
    def mapn(n):
        if not UE:
            return n
        m = {"DEF-hips": "pelvis", "DEF-neck": "neck_01", "DEF-head": "Head"}
        if n in m:
            return m[n]
        base, side = n[4:].rsplit(".", 1); sd = side.lower()
        mm = {"upper_arm": "upperarm", "forearm": "lowerarm", "hand": "hand", "f_middle.01": "middle_01", "thigh": "thigh", "shin": "calf", "foot": "foot", "toe": "ball"}
        return f"{mm[base]}_{sd}"
    def P(name, which="head"):
        pb = arm.pose.bones[mapn(name)]
        return arm.matrix_world @ (pb.head if which == "head" else pb.tail)
    # find character frame from the T-pose: forward = toe dir, right = R hand side
    tp = [a for a in acts if "TPose" in a.name][0]
    arm.animation_data.action = tp
    if hasattr(arm.animation_data, "action_slot") and tp.slots:
        arm.animation_data.action_slot = tp.slots[0]
    S.frame_set(int(tp.frame_range[0]))
    fwd = (P("DEF-toe.L") - P("DEF-foot.L")); fwd.z = 0; fwd.normalize()
    right = (P("DEF-hand.R") - P("DEF-hand.L")); right.z = 0; right.normalize()
    up = Vector((0, 0, 1))
    # char space: x = right, y = forward, z = up
    C = Matrix((right, fwd, up))   # rows -> world to char
    rest_h = P("DEF-hips").z - min(P("DEF-foot.L").z, P("DEF-foot.R").z)
    meta["rest_hips"] = rest_h
    for a in acts:
        arm.animation_data.action = a
        if hasattr(arm.animation_data, "action_slot") and a.slots:
            arm.animation_data.action_slot = a.slots[0]
        f0, f1 = int(a.frame_range[0]), int(a.frame_range[1])
        frames = []
        for fr in range(f0, f1 + 1):
            S.frame_set(fr)
            row = []
            for n in NAMES:
                b0, (w, b1) = SEG[n]
                d = C @ (P(b1, w) - P(b0, "head")); d.normalize(); row += list(d)
            hm = C @ (arm.matrix_world.to_3x3() @ arm.pose.bones[mapn("DEF-hips")].matrix.to_3x3())
            row += [v for r in hm for v in r]
            hp = C @ P("DEF-hips"); row += list(hp)
            fl = C @ P("DEF-foot.L"); fr_ = C @ P("DEF-foot.R"); row += list(fl) + list(fr_)
            frames.append(row)
        clips[a.name.replace(".001", "")] = np.array(frames, np.float32)
    # rest hips orientation (T-pose) to make hips rotation relative
    arm.animation_data.action = tp
    if hasattr(arm.animation_data, "action_slot") and tp.slots:
        arm.animation_data.action_slot = tp.slots[0]
    S.frame_set(int(tp.frame_range[0]))
    meta["hips_rest"] = [v for r in (C @ (arm.matrix_world.to_3x3() @ arm.pose.bones[mapn("DEF-hips")].matrix.to_3x3())) for v in r]
    for o in list(bpy.data.objects):
        if o not in objs:
            bpy.data.objects.remove(o, do_unlink=True)
np.savez_compressed(out, **clips)
json.dump(dict(meta, names=NAMES, fps=30, clips={k: len(v) for k, v in clips.items()}), open(out.replace(".npz", ".json"), "w"))
print("baked", len(clips))
