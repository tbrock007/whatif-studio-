import sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "kit")); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="street")
from world import *
import world as WD
from town import build_town
from r6 import R6, r6_walk
NIGHT = os.environ.get("NIGHT") is not None
WD.ball.hide_render = True
for c in WD.ball.children_recursive: c.hide_render = True
build_town(night=NIGHT)
me = R6("me", 1.8, dict(shirt=(0.95, 0.38, 0.05), pants=(0.12, 0.2, 0.45), logo="PH", hood=True), dict(hair=(0.06, 0.05, 0.05), hair_style="messy"), faces=("happy", "sweat"))
big = R6("big", 2.3, dict(shirt=(0.75, 0.08, 0.1), pants=(0.95, 0.95, 0.95), number=72, pads=True, sleeves="short"), dict(build=1.7, belly=True, hair_style="bald"), faces=("angry",))
gma = R6("gma", 1.75, dict(shirt=(0.55, 0.35, 0.65), pants=(0.25, 0.25, 0.3), number=99, pads=True), dict(build=1.6, belly=True, hair=(0.85, 0.85, 0.88), hair_style="bun"), faces=("smug",))
baby = R6("baby", 0.9, dict(shirt=(0.3, 0.6, 0.95), pants=(0.95, 0.95, 0.95), number=1, pads=True), dict(kid=True, build=1.5, belly=True), faces=("freaky",))
me.pose(0.6, 2.0, 200, armR=(-10, 150))
big.pose(-2.2, 4.5, 160, armL=(20, 10), armR=(20, 10))
gma.pose(2.8, 5.5, 210, armL=(70, 0), armR=(70, 0), lean=15)
baby.pose(-0.6, 0.6, 190)
settle()
WD.look((2.5, -6.5, 1.6), (0.3, 3.0, 1.4), 30)
S.render.resolution_x = int(os.environ.get("RX","540")); S.render.resolution_y = int(int(os.environ.get("RX","540"))*16/9)
import toon
eng = os.environ.get("ENGINE")
if eng == "WORKBENCH":
    toon.workbench_colors()
    sh = S.display.shading
    sh.light = "STUDIO"; sh.color_type = os.environ.get("CT", "TEXTURE")
    sh.show_object_outline = False; sh.show_cavity = os.environ.get("CAV") is not None
    sh.cavity_type = "WORLD"
    sh.show_shadows = True; sh.shadow_intensity = 0.45
    sh.studio_light = os.environ.get("SL", "Default")
    print([l.name for l in bpy.context.preferences.studio_lights if l.type == 'STUDIO'])
    S.world.color = (0.45, 0.65, 0.95)
    sh.show_specular_highlight = os.environ.get("SPEC") is not None
    S.display.light_direction = (0.4, -0.5, 0.75)
    if os.environ.get("BOOST"):
        bst = float(os.environ["BOOST"])
        for m in bpy.data.materials:
            c = m.diffuse_color; m.diffuse_color = (min(1, c[0] * bst), min(1, c[1] * bst), min(1, c[2] * bst), 1)
    if os.environ.get("VT"):
        S.view_settings.view_transform = os.environ["VT"]
        S.view_settings.look = os.environ.get("LOOK", "None")
        S.view_settings.exposure = float(os.environ.get("EXPO", "0"))
else:
    S.world.node_tree.nodes["Background"].inputs[0].default_value = (0.45, 0.65, 0.95, 1)
    S.world.node_tree.nodes["Background"].inputs[1].default_value = float(os.environ.get("WSTR","0.55"))
    bpy.ops.object.light_add(type="SUN"); sun = bpy.context.object; sun.data.energy = float(os.environ.get("SUN","2.2")); sun.rotation_euler = (0.8, 0.2, 0.6)
    sun.data.angle = 0.1
S.render.filepath = os.environ.get("OUTF", "/tmp/lt.jpg")
S.render.image_settings.file_format = "JPEG"
for k in range(int(os.environ.get("N","1"))):
    me.pose(0.6 + k * 0.1, 2.0, 200, armR=(-10, 150)); settle()
    t = time.time(); bpy.ops.render.render(write_still=True); print("RENDER", eng, time.time() - t, flush=True)
