"""Ep2 cast: SGA (Thunder #2), an armless store mannequin, a referee, the Thunder bench."""
from world import *
import world as WD

THU_BLUE = mat("thu_blue", (0.0, 0.24, 0.66), 0.5)
THU_ORANGE = mat("thu_orange", (0.92, 0.12, 0.03), 0.45)
THU_WHITE = mat("thu_white", (0.97, 0.97, 0.97), 0.45)
M_SKIN_S = mat("skinS", (0.47, 0.3, 0.2), 0.6)
M_BLACK = mat("refblack", (0.04, 0.04, 0.05), 0.55)
M_SILVER = mat("silver", (0.85, 0.86, 0.9), 0.2, metal=0.9)
M_MANN = mat("mannequin", (0.92, 0.9, 0.86), 0.25)

WD.FACE.update({
    "flop":  dict(eye_h=0.25, pupil=0.0, pdz=0.0, lid=0, tilt=25, bdz=0.016, mouth="o_big"),
    "stare": dict(eye_h=1.0, pupil=0.9, pdz=0.0, lid=0.4, tilt=-10, bdz=-0.004, mouth="line"),
    "stern": dict(eye_h=1.0, pupil=1.0, pdz=0.0, lid=0.2, tilt=-22, bdz=-0.008, mouth="line"),
})


def striped(name, a=(0.97, 0.97, 0.97), b=(0.03, 0.03, 0.035), period=0.075):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]; p.inputs["Roughness"].default_value = 0.55
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 2 * math.pi / period
    nt.links.new(sep.outputs[0], mul.inputs[0])
    sn = nt.nodes.new("ShaderNodeMath"); sn.operation = "SINE"; nt.links.new(mul.outputs[0], sn.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.0
    nt.links.new(sn.outputs[0], gt.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs[6].default_value = (*b, 1); mix.inputs[7].default_value = (*a, 1)
    nt.links.new(gt.outputs[0], mix.inputs[0]); nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    return m


# --- SGA: 6'6", Thunder blue #2
sga = Person("sga", 1.98, THU_BLUE, M_SKIN_S, M_SHOE, number=2, team="THUNDER", trim=THU_WHITE,
             faces=("determined", "smug", "shocked", "flop", "stare", "hyped"), shoe_color=(0.97, 0.97, 0.97),
             headband=False, hair=(0.03, 0.025, 0.025), beard=(0.03, 0.025, 0.025), belly=0.9)
for side in ("L", "R"):  # orange trim bands at the shorts hem
    cyl(0.205 * sga.s, 0.025 * sga.s, (0, 0, -0.12 * sga.s), THU_ORANGE, sga.hips)
    break

# --- referee: striped shirt, black pants, whistle
REF_SHIRT = striped("refshirt")
ref = Person("ref", 1.82, REF_SHIRT, M_SKIN_K, M_SHOE_K, faces=("neutral", "stern", "stare", "shocked"),
             shoe_color=(0.06, 0.06, 0.07), headband=False, hair=(0.35, 0.33, 0.3), pants=M_BLACK, belly=1.12)
cyl(0.2 * ref.s * 1.12, 0.26 * ref.s, (0, 0, 0.0), M_BLACK, ref.hips)  # black shorts/belt area over shirt hem
_w_chest = cyl(0.022 * ref.s, 0.07 * ref.s, (0, 0.14 * ref.s, 0.47 * ref.s), M_SILVER, ref.torso); _w_chest.rotation_euler = (math.pi / 2, 0, 0)
_w_mouth = cyl(0.02 * ref.s, 0.07 * ref.s, (0, 0.15 * ref.s, 0.1 * ref.s), M_SILVER, ref.neck); _w_mouth.rotation_euler = (math.pi / 2, 0, 0)
_w_mouth.hide_render = True


def whistle(in_mouth):
    _w_chest.hide_render = in_mouth; _w_mouth.hide_render = not in_mouth


# --- armless store mannequin on a round base
class Mannequin:
    def __init__(self, h=1.86):
        s = h / 1.8; self.s = s
        self.root = empty("mann")
        cyl(0.36 * s, 0.035 * s, (0, 0, 0.0175 * s), M_POLE, self.root, verts=40)
        cyl(0.02 * s, 0.9 * s, (0, -0.06 * s, 0.45 * s), M_SILVER, self.root)
        self.body = empty("mann_body", (0, 0, 0), self.root)
        for sx in (-1, 1):
            leg = cyl(0.068 * s, 0.86 * s, (sx * 0.085 * s, 0, 0.47 * s), M_MANN, self.body, verts=20)
            leg.rotation_euler = (0, math.radians(sx * 2.5), 0)
            sphere(0.06 * s, (sx * 0.1 * s, 0.03 * s, 0.07 * s), M_MANN, self.body, seg=16).scale = (0.9, 1.6, 0.6)
        hip = sphere(0.19 * s, (0, 0, 0.93 * s), M_MANN, self.body); hip.scale = (1.0, 0.7, 0.62)
        t = sphere(0.205 * s, (0, 0, 1.24 * s), M_MANN, self.body); t.scale = (1.08, 0.62, 1.32)
        cyl(0.045 * s, 0.12 * s, (0, 0, 1.56 * s), M_MANN, self.body)
        hd = sphere(0.115 * s, (0, 0.01 * s, 1.73 * s), M_MANN, self.body); hd.scale = (0.88, 1.0, 1.15)

    def place(self, x, y, face=0.0, wobble=0.0):
        self.root.location = (x, y, 0); self.root.rotation_euler = (0, 0, math.radians(-face))
        self.body.rotation_euler = (math.radians(wobble), 0, 0)


mann = Mannequin()

# --- Thunder bench (sideline, numbers only)
BENCH = [Person(f"b{i}", 1.96 + 0.05 * (i % 2), THU_BLUE if i % 2 == 0 else THU_WHITE, [M_SKIN_N, M_SKIN_K, M_SKIN_S, M_SKIN_K][i],
                M_SHOE, number=n, team="THUNDER", trim=THU_WHITE if i % 2 == 0 else THU_BLUE,
                faces=("neutral", "hyped", "shocked"), shoe_color=(0.97, 0.97, 0.97), headband=False,
                hair=[(0.03, 0.025, 0.025), (0.3, 0.2, 0.1), None, (0.05, 0.04, 0.03)][i]) for i, n in enumerate((5, 9, 11, 55))]
