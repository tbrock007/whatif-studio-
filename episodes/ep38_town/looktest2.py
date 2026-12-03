import sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "kit")); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="street")
from world import *
import world as WD
from town import build_town, ROAD_W
from r6 import R6
from rlook import rbx_look
SKY = os.environ.get("SKY", "sunset")
WD.ball.hide_render = True
for c in WD.ball.children_recursive: c.hide_render = True
build_town(night=SKY == "night")
X = -(ROAD_W / 2 + 1.1)
me = R6("me", 1.8, dict(shirt=(0.95, 0.38, 0.05), pants=(0.12, 0.2, 0.45), logo="PH", hood=True), dict(hair=(0.06, 0.05, 0.05), hair_style="messy"), faces=("sweat",))
big = R6("big", 2.4, dict(shirt=(0.75, 0.08, 0.1), pants=(0.95, 0.95, 0.95), number=72, pads=True), dict(build=1.75, belly=True, hair_style="cap", hat=(0.1, 0.1, 0.12)), faces=("angry",))
gma = R6("gma", 1.8, dict(shirt=(0.55, 0.35, 0.65), pants=(0.25, 0.25, 0.3), number=99, pads=True, trim=(1, 0.85, 0.2)), dict(build=1.65, belly=True, hair=(0.85, 0.85, 0.88), hair_style="bun"), faces=("smug",))
baby = R6("baby", 1.0, dict(shirt=(0.3, 0.6, 0.95), pants=(0.95, 0.95, 0.95), number=0, pads=True), dict(kid=True, build=1.5, belly=True), faces=("angry",))
me.pose(X + 0.2, 3.0, 175, legL=18, legR=-18, armL=(-16, 4), armR=(16, 4))
big.pose(X - 3.6, 6.5, 135, armL=(70, 8), armR=(70, 8))
gma.pose(X - 2.6, 8.6, 150, lean=30, crouch=0.2, legL=30, legR=-25, armR=(45, 12), armL=(45, 12))
baby.pose(X + 0.7, 5.4, 200, armL=(25, 30), armR=(25, 30))
settle()
CAMS = dict(a=((X + 1.0, -1.0, 1.0), (X - 0.9, 6.0, 2.0), 26), b=((X + 7.5, 1.0, 5.5), (X - 2.0, 7.0, 1.0), 22))
WD.look(*CAMS[os.environ.get("CAM", "a")])
RX = int(os.environ.get("RX", "720"))
S.render.resolution_x = RX; S.render.resolution_y = int(RX * 16 / 9)
rbx_look(SKY, os.environ.get("RLOOK_ENGINE", "EEVEE"))
S.render.filepath = os.environ.get("OUTF", "/tmp/lt2.jpg")
S.render.image_settings.file_format = "JPEG"
t = time.time(); bpy.ops.render.render(write_still=True); print("RENDER", time.time() - t, flush=True)
