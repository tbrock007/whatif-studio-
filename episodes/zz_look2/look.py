"""look test v2: recreate the reference porch shot and a night bedroom with the textured avatars + sets"""
import sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "kit"))
WORLD_CFG = dict(set="street")
from world import *
import world as WD
import street as STR
from r6b import R6B
from rbxenv import tmat
from rlook import rbx_look, set_sky
WD.ball.hide_render = True
for c in WD.ball.children_recursive: c.hide_render = True
SHOT = os.environ.get("SHOT", "porch")
B = STR.Batch("set")
if SHOT == "porch":
    SID = tmat("siding", (0.42, 0.5, 0.62), 1.2); TRIM = tmat("plaster", (0.95, 0.95, 0.94), 1.0)
    WOOD = tmat("wood", (0.5, 0.33, 0.2), 1.4); GR = tmat("grass", (0.24, 0.5, 0.14), 1.5); CON = tmat("concrete", (0.62, 0.62, 0.62), 1.6)
    DOOR = tmat("wood", (0.55, 0.06, 0.06), 0.8); ROOF = tmat("shingle", (0.22, 0.22, 0.26), 1.0); BR = tmat("brick", (0.55, 0.22, 0.15), 1.0)
    B.box((60, 60, 0.2), (0, 0, -0.1), GR)
    B.box((3, 30, 0.1), (0, -6, 0.0), CON)
    B.box((16, 0.4, 7), (0, 6.2, 3.5), SID)                       # house front
    B.box((1.6, 0.2, 2.6), (0, 5.95, 1.9), DOOR); B.box((2.0, 0.25, 0.22), (0, 5.95, 3.3), TRIM)
    for sx in (-1, 1):
        B.box((0.22, 0.25, 2.8), (sx * 0.9, 5.95, 1.9), TRIM)
        B.box((1.8, 0.2, 1.6), (sx * 4.5, 5.95, 2.6), tmat("plastic", (0.08, 0.1, 0.16))); B.box((2.0, 0.25, 0.15), (sx * 4.5, 5.95, 3.45), TRIM)
        B.box((2.0, 0.25, 0.15), (sx * 4.5, 5.95, 1.75), TRIM); B.box((0.12, 0.25, 1.6), (sx * 4.5, 5.94, 2.6), TRIM)
        B.box((0.45, 0.45, 3.4), (sx * 2.6, 3.4, 2.1), TRIM)
    B.box((6.2, 3.2, 0.6), (0, 4.4, 0.3), WOOD); B.box((3.0, 1.0, 0.3), (0, 2.4, 0.15), CON)
    B.box((6.8, 3.8, 0.35), (0, 4.4, 3.9), TRIM); B.box((7.4, 4.3, 0.3), (0, 4.2, 4.2), ROOF)
    B.box((0.7, 0.5, 0.9), (2.2, 5.9, 2.2), tmat("plastic", (0.9, 0.7, 0.15)))   # mailbox on the wall
    B.box((1.2, 1.0, 1.0), (-5.5, 4.4, 0.5), tmat("plastic", (0.18, 0.38, 0.15)))
    B.done()
    kid = R6B("kid", 1.8, dict(style="hoodie", color=(0.95, 0.33, 0.04), logo="JR", sleeve="long"), dict(style="jeans", color=(0.12, 0.2, 0.45)),
              dict(style="spiky", color=(0.05, 0.04, 0.04)), faces=("happy",))
    girl = R6B("girl", 1.7, dict(style="tee", color=(0.95, 0.35, 0.6), sleeve="short"), dict(style="shorts", color=(0.35, 0.2, 0.6), shoes=(0.96, 0.96, 0.96)),
               dict(style="long", color=(0.35, 0.18, 0.08)), faces=("smile",))
    big = R6B("big", 2.25, dict(style="jersey", color=(0.75, 0.08, 0.1), number=72, sleeve="short"), dict(style="pants", color=(0.95, 0.95, 0.95), shoes=(0.08, 0.08, 0.08)),
              dict(style="bald", color=(0, 0, 0)), acc=("pads", "helmet:0.75,0.08,0.1"), faces=("angry",))
    kid.pose(-0.5, 3.6, 190, z=0.6, armR=(0, 160), armL=(5, 6))
    girl.pose(1.9, 2.0, 250, legL=35, legR=-35, armL=(-40, 6), armR=(40, 6))
    big.pose(-2.2, 0.6, 160, armL=(15, 10), armR=(15, 10))
    settle()
    look((0.9, -0.2, 1.1), (-0.4, 3.6, 1.85), 24)
    SKY = "day"
else:
    WALL = tmat("plaster", (0.18, 0.3, 0.62), 1.0); FL = tmat("carpet", (0.2, 0.2, 0.24), 1.0); WOOD = tmat("wood", (0.4, 0.24, 0.14), 1.2)
    B.box((8, 8, 0.2), (0, 0, -0.1), FL)
    for sx in (-1, 1):
        B.box((0.3, 8, 4), (sx * 4, 0, 2), WALL)
    B.box((8, 0.3, 4), (0, -4, 2), WALL); B.box((8, 8, 0.3), (0, 0, 4.1), tmat("plaster", (0.85, 0.85, 0.88), 1.0))
    B.box((8, 0.3, 1.0), (0, 4, 0.5), WALL); B.box((8, 0.3, 1.4), (0, 4, 3.3), WALL)
    B.box((2.8, 0.3, 1.6), (-2.6, 4, 1.8), WALL); B.box((2.8, 0.3, 1.6), (2.6, 4, 1.8), WALL)
    TR = tmat("plaster", (0.95, 0.95, 0.95), 1.0)
    for z in (1.0, 2.6):
        B.box((2.6, 0.4, 0.12), (0, 4, z), TR)
    for x in (-1.25, 0, 1.25):
        B.box((0.1, 0.4, 1.7), (x, 4, 1.8), TR)
    B.box((2.4, 1.6, 0.55), (-2.6, 0.5, 0.3), WOOD); B.box((2.3, 1.5, 0.22), (-2.6, 0.5, 0.67), tmat("plastic", (0.9, 0.92, 0.96)))
    B.box((1.5, 1.52, 0.12), (-2.0, 0.5, 0.83), tmat("carpet", (0.15, 0.3, 0.7), 0.6))
    B.box((0.2, 1.6, 1.3), (-3.75, 0.5, 0.65), WOOD)
    B.box((0.8, 0.6, 0.8), (-3.4, 2.1, 0.4), WOOD)
    B.box((0.3, 0.3, 0.4), (-3.4, 2.1, 1.0), STR.glow("lamp", (1.0, 0.75, 0.4), 6.0))
    B.box((3, 2, 0.05), (0.8, -0.5, 0.02), tmat("carpet", (0.45, 0.55, 0.2), 0.5))
    B.box((60, 60, 0.2), (0, 20, -0.15), tmat("grass", (0.05, 0.12, 0.06), 1.5))
    for k in range(3):
        B.box((4, 3, 3), (-8 + k * 8, 18, 1.5), tmat("siding", (0.3, 0.35, 0.5), 1.2))
        B.box((1, 0.1, 0.8), (-8 + k * 8, 16.45, 1.8), STR.glow("win", (1.0, 0.8, 0.45), 3.0))
    B.done()
    bpy.ops.object.light_add(type="POINT", location=(-3.3, 2.0, 1.5)); L_ = bpy.context.object; L_.data.energy = 120; L_.data.color = (1.0, 0.7, 0.4)
    bpy.ops.object.light_add(type="AREA", location=(0, 0, 3.8)); L_ = bpy.context.object; L_.data.energy = 140; L_.data.size = 3; L_.data.color = (0.75, 0.8, 1.0)
    bpy.ops.object.light_add(type="AREA", location=(0, 5.5, 2.0)); L_ = bpy.context.object; L_.data.energy = 60; L_.data.size = 2; L_.data.color = (0.5, 0.6, 1.0); L_.rotation_euler = (math.radians(-90), 0, 0)
    me = R6B("me", 1.8, dict(style="tee", color=(0.2, 0.55, 0.9), sleeve="short", logo="23"), dict(style="pants", color=(0.2, 0.2, 0.24), shoes=(0.96, 0.96, 0.96)),
             dict(style="spiky", color=(0.3, 0.17, 0.07)), faces=("shocked",))
    me.pose(-2.4, 0.5, 0); settle()
    me.root.rotation_euler = (math.radians(-90), 0, math.radians(90)); me.root.location = (-1.4, 0.5, 0.95)
    guys = [R6B(f"w{k}", 2.2, dict(style="jersey", color=c, number=n, sleeve="short"), dict(style="pants", color=(0.9, 0.9, 0.9), shoes=(0.1, 0.1, 0.1)),
                dict(style=hs, color=(0.06, 0.05, 0.05)), acc=("pads",), faces=("huff",))
            for k, (c, n, hs) in enumerate([((0.75, 0.08, 0.1), 72, "bald"), ((0.1, 0.3, 0.7), 64, "curly"), ((0.1, 0.5, 0.2), 55, "spiky")])]
    for k, g in enumerate(guys):
        g.pose(-1.3 + k * 1.3, 5.0, 180, armL=(60, 8), armR=(60, 8), lean=6)
    settle()
    look((2.0, -2.2, 2.1), (-1.0, 2.2, 1.1), 22)
    SKY = "night"
RX = int(os.environ.get("RX", "720"))
S.render.resolution_x = RX; S.render.resolution_y = int(RX * 16 / 9)
rbx_look(SKY)
if SKY == "night":
    set_sky("night", 1.0, 0.8)
S.render.filepath = os.environ.get("OUTF", f"/tmp/l2_{SHOT}.jpg"); S.render.image_settings.file_format = "JPEG"
t = time.time(); bpy.ops.render.render(write_still=True); print("RENDER", time.time() - t, flush=True)
