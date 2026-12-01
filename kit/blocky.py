"""BLOCKY: Roblox / low-poly-diorama characters (ep25 v8+).
blockify(g, kit, look) keeps a Goof's skeleton (root/hips/torso/neck/limb empties) and its faces, deletes every other
mesh and rebuilds the body from boxes: box head, box torso, box upper/lower limbs, box hands and shoes, a box cap or
hair cap.  Poses, holds and IK keep working because the empties are untouched."""
import bpy, math
from brand import smat
from goof import box


def _m(key, col, st="slab"):
    return smat(key + str(col), col, st)


def blockify(g, kit=None, look=None):
    import os as _os
    if _os.environ.get("NOBLOCK"):
        return
    kit = kit or {}; look = look or {}
    s = g.s; n = g.root.name
    b = look.get("build", 1.0); fem = look.get("female", False); L = look.get("legs", 1.0)
    thigh, shin, foot = 0.25 * s * L, 0.25 * s * L, 0.075 * s
    keep = {o for parts in g.faces.values() for o in parts}
    for o in [o for o in g.root.children_recursive if o.type == "MESH" and o not in keep]:
        bpy.data.objects.remove(o, do_unlink=True)
    J = _m("j", kit.get("jersey", (0.4, 0.6, 0.4)))
    SK = _m("k", look.get("skin", (0.95, 0.8, 0.65)))
    SH = _m("s", kit.get("shorts", kit.get("jersey", (0.2, 0.3, 0.8))))
    PA = _m("p", kit["pants"]) if kit.get("pants") else None
    SHOE = _m("shoe", kit.get("shoes", (0.96, 0.96, 0.96)))
    SOCK = _m("sk", kit.get("socks", (0.97, 0.97, 0.97)))
    TR = _m("t", kit.get("trim", (1, 1, 1)))
    HC = look.get("hair")
    tw = 0.2 * s * b * (0.9 if fem else 1.0); td = 0.13 * s * b ** 1.15
    hw, hd = 0.2 * s, 0.17 * s
    # torso + hips
    box(n + "_btor", (2 * tw, 2 * td, 0.5 * s), (0, 0, 0.25 * s), J, g.torso)
    box(n + "_bcol", (2 * tw * 0.55, 2 * td * 0.9, 0.025 * s), (0, 0, 0.5 * s), TR, g.torso)
    box(n + "_bhip", (2 * tw * 0.98, 2 * td * 0.98, 0.14 * s), (0, 0, -0.04 * s), PA or SH, g.hips)
    if fem and kit.get("skirt"):
        box(n + "_bskirt", (2 * tw * 1.1, 2 * td * 1.15, 0.22 * s), (0, 0, -0.12 * s), _m("skirt", kit["skirt"]), g.hips)
    # head: a box whose front face sits just behind the face features (eyes/brows/mouth at y = g.fy)
    fy = g.fy
    box(n + "_bhead", (2 * hw, 2 * (fy - 0.006 * s), 0.6 * s), (0, -0.0, 0.3 * s), SK, g.neck)
    hs = look.get("hair_style", "short") if HC else "bald"
    if HC and hs != "bald":
        HM = _m("h", HC)
        top = 0.13 * s if hs != "afro" else 0.3 * s
        box(n + "_bhair", (2 * hw * 1.06, 2 * fy * 1.04, top), (0, -0.01 * s, 0.6 * s + top / 2 - 0.03 * s), HM, g.neck)
        box(n + "_bhairb", (2 * hw * 1.06, 0.07 * s, 0.42 * s), (0, -fy - 0.025 * s, 0.4 * s), HM, g.neck)
        for sx in (-1, 1):
            box(n + "_bhairs", (0.04 * s, 2 * fy * 0.55, 0.18 * s), (sx * hw * 1.02, -0.25 * fy, 0.5 * s), HM, g.neck)
        if hs == "ponytail":
            box(n + "_bpony", (0.09 * s, 0.09 * s, 0.32 * s), (0, -fy - 0.1 * s, 0.3 * s), HM, g.neck, rot=(math.radians(-15), 0, 0))
        if hs == "bun":
            box(n + "_bbun", (0.15 * s, 0.13 * s, 0.13 * s), (0, -fy * 0.6, 0.75 * s), HM, g.neck)
    if look.get("visor"):                                   # a proper ball cap like the reference
        VC = _m("visor", look["visor"])
        box(n + "_bcap", (2 * hw * 1.1, 2 * fy * 1.1, 0.16 * s), (0, -0.01 * s, 0.66 * s), VC, g.neck)
        box(n + "_bbrim", (2 * hw * 1.0, 0.2 * s, 0.03 * s), (0, fy + 0.09 * s, 0.6 * s), VC, g.neck, rot=(math.radians(-8), 0, 0))
    if look.get("beard"):
        BM = _m("bd", look["beard"])
        box(n + "_bbeard", (2 * hw * 1.02, 0.05 * s, 0.1 * s), (0, fy - 0.01 * s, 0.05 * s), BM, g.neck)
        for sx in (-1, 1):
            box(n + "_bburn", (0.05 * s, fy * 1.2, 0.26 * s), (sx * hw * 1.0, 0.1 * fy, 0.17 * s), BM, g.neck)
    if kit.get("football"):                                 # helmet shell (top/sides/back, face left open), facemask, pads
        HL = _m("helm", kit.get("helmet", (0.95, 0.75, 0.15)))
        FM = _m("fmask", (0.75, 0.76, 0.8))
        box(n + "_bhelm", (2 * hw * 1.16, 2 * fy * 1.14, 0.2 * s), (0, -0.01 * s, 0.66 * s), HL, g.neck)
        box(n + "_bhelmb", (2 * hw * 1.16, 0.1 * s, 0.5 * s), (0, -fy * 1.08, 0.38 * s), HL, g.neck)
        for sx in (-1, 1):
            box(n + "_bhelms", (0.07 * s, 2 * fy * 1.1, 0.42 * s), (sx * hw * 1.1, 0, 0.42 * s), HL, g.neck)
        for zz in (0.12, 0.24):
            box(n + "_bmask", (2 * hw * 1.05, 0.03 * s, 0.03 * s), (0, fy + 0.06 * s, zz * s), FM, g.neck)
        box(n + "_bmaskv", (0.03 * s, 0.03 * s, 0.2 * s), (0, fy + 0.06 * s, 0.18 * s), FM, g.neck)
        box(n + "_bpads", (2 * tw * 1.35, 2 * td * 1.15, 0.16 * s), (0, 0, 0.44 * s), J, g.torso)
        if kit.get("number") is not None:
            pass
    # arms
    AM = J if kit.get("sleeves") else SK
    for side in ("L", "R"):
        lb = g.limbs[side]
        box(n + "_bua", (0.12 * s * b ** 0.5, 0.12 * s * b ** 0.5, 0.23 * s), (0, 0, -0.09 * s), AM, lb["sh"])
        box(n + "_bfa", (0.1 * s, 0.1 * s, 0.21 * s), (0, 0, -0.1 * s), SK, lb["el"])
        box(n + "_bhand", (0.1 * s, 0.09 * s, 0.1 * s), (0, 0, -0.02 * s), SK, lb["hand"])
        # legs
        box(n + "_bth", (0.15 * s * b ** 0.6, 0.16 * s * b ** 0.6, thigh + 0.04 * s), (0, 0, -thigh / 2 + 0.01 * s), PA or SH, lb["hp"])
        box(n + "_bsh", (0.13 * s, 0.14 * s, shin), (0, 0, -shin / 2), PA or SOCK, lb["kn"])
        if not PA:
            box(n + "_bshin", (0.136 * s, 0.146 * s, shin * 0.55), (0, 0, -shin * 0.22), SK, lb["kn"])
        box(n + "_bshoe", (0.15 * s, 0.27 * s, foot + 0.02 * s), (0, 0.05 * s, -shin - foot / 2), SHOE, lb["kn"])
    for o in g.root.children_recursive:                    # caps/brims/hair would shade the whole face grey
        if any(k in o.name for k in ("_bcap", "_bbrim", "_bhair", "_bhelm")):
            o.visible_shadow = False
    # merge every bone's boxes into one mesh (a character drops from ~35 objects to ~14): fewer objects = faster frames
    import collections
    groups = collections.defaultdict(list)
    for o in g.root.children_recursive:
        if o.type == "MESH" and o.name.startswith(n + "_b") and o not in keep and o.visible_shadow:
            groups[o.parent].append(o)
    for par, objs in groups.items():
        if len(objs) < 2:
            continue
        with bpy.context.temp_override(selected_objects=objs, selected_editable_objects=objs, active_object=objs[0], object=objs[0]):
            bpy.ops.object.join()
