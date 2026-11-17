"""Ep19: What if Mike Tyson fought a mall Santa?  A mall centre court (Santa's throne, a giant tree, a gingerbread house,
a line of kids, a reindeer petting zoo, a display sleigh, a skylight) and the mall roof.  Clean boxing: guard, cross,
uppercut; Santa through the gingerbread house; six elves; reindeer up through the skylight; the roof uppercut; the goose
ref counts Santa out and steals the sleigh.  python3 scene.py chunk|multi|times|plan ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="street")
from goof import *
import street as STR
from goose import goose_template, hero_goose, waddle
import world as WD
from mathutils import Matrix, Euler
import random as _rnd
TAU = 2 * math.pi

TM = json.load(open(os.path.join(HERE, "timing.json")))
DUR = TM[-1]["end"] + 0.35
B = json.load(open(os.path.join(HERE, "beats.json")))
WD.CAM.data.clip_end = 3000
WD.ball.hide_render = True
ST = "slab"
_R = _rnd.Random(19)
INK = smat("ink", (0.02, 0.02, 0.025), ST)
WHT = smat("white", (0.97, 0.97, 0.97), ST)
REDM = smat("xred", (0.82, 0.08, 0.1), ST)
GRNM = smat("xgreen", (0.08, 0.5, 0.2), ST)
GOLDM = smat("xgold", (0.98, 0.78, 0.2), ST, gloss=True)
WN = bpy.context.scene.world.node_tree.nodes["Background"]
WN.inputs[0].default_value = (0.34, 0.42, 0.68, 1); WN.inputs[1].default_value = 1.0      # winter dusk
bpy.ops.object.light_add(type="SUN", location=(0, 0, 60))
SUN = bpy.context.object; SUN.data.energy = 2.7; SUN.data.angle = math.radians(5); SUN.data.color = (1.0, 0.93, 0.85)
SUN.rotation_euler = (math.radians(38), 0, math.radians(30))

RZ = 11.25                                        # roof height
SKY_X, SKY_Y = (-3.5, 3.5), (6.5, 13.5)          # skylight opening

# ---------------------------------------------------------------- the mall
MB = STR.Batch("mall")
TILE1 = smat("tile1", (0.78, 0.74, 0.7), ST); TILE2 = smat("tile2", (0.62, 0.58, 0.55), ST)
WALLM = smat("mallwall", (0.82, 0.8, 0.76), ST); CEIL = smat("ceiling", (0.7, 0.7, 0.74), ST)
ROOFM = smat("roofgrey", (0.5, 0.52, 0.56), ST); SNOW = smat("snow", (0.97, 0.98, 1.0), ST)
GLASSF = smat("shopglass", (0.55, 0.72, 0.85), ST, gloss=True)
MB.box((400, 400, 0.2), (0, 20, -0.12), smat("lot", (0.32, 0.33, 0.36), ST))           # parking lot outside
for i in range(-4, 4):                                                                   # checker floor
    for j in range(-5, 20):
        MB.box((4.0, 4.0, 0.02), (i * 4 + 2, j * 4 + 2, 0.0), TILE1 if (i + j) % 2 else TILE2)
for sx in (-1, 1):                                                                       # storefront walls
    MB.box((0.6, 84, RZ), (sx * 16.3, 20, RZ / 2), WALLM)
MB.box((33, 0.6, RZ), (0, -22, RZ / 2), WALLM); MB.box((33, 0.6, RZ), (0, 62, RZ / 2), WALLM)
# ceiling / roof slab with the skylight hole cut out (4 slabs around it)
x0, x1 = SKY_X; y0, y1 = SKY_Y
MB.box((33, y0 + 22, 0.5), (0, (y0 - 22) / 2, RZ - 0.25), CEIL)
MB.box((33, 62 - y1, 0.5), (0, (y1 + 62) / 2, RZ - 0.25), CEIL)
MB.box((x0 + 16.5, y1 - y0, 0.5), ((x0 - 16.5) / 2, (y0 + y1) / 2, RZ - 0.25), CEIL)
MB.box((16.5 - x1, y1 - y0, 0.5), ((x1 + 16.5) / 2, (y0 + y1) / 2, RZ - 0.25), CEIL)
for sx in (-1, 1):                                                                       # skylight curb on the roof
    MB.box((0.3, y1 - y0 + 0.6, 0.5), (sx * (x1 + 0.15), (y0 + y1) / 2, RZ + 0.25), ROOFM)
    MB.box((x1 - x0 + 0.6, 0.3, 0.5), (0, (y0 if sx < 0 else y1) + sx * 0.15, RZ + 0.25), ROOFM)
MB.box((33.2, 84.2, 0.05), (0, 20, RZ + 0.01), ROOFM)
for k in range(14):                                                                      # snow drifts on the roof
    MB.box((_R.uniform(2, 6), _R.uniform(2, 6), 0.08), (_R.uniform(-14, 14), _R.uniform(-15, 58), RZ + 0.05), SNOW)
for k, (hx, hy) in enumerate([(7, 33), (-9, 18), (10, 4), (-8, 42), (9, 50)]):          # HVAC units
    MB.box((2.6, 2.0, 1.6), (hx, hy, RZ + 0.8), smat("hvac", (0.7, 0.72, 0.75), ST)); MB.box((2.0, 1.6, 0.1), (hx, hy, RZ + 1.65), INK)
for sx in (-1, 1):                                                                       # roof parapet
    MB.box((0.4, 84.4, 0.7), (sx * 16.6, 20, RZ + 0.35), ROOFM)
MB.box((33.4, 0.4, 0.7), (0, -22.2, RZ + 0.35), ROOFM); MB.box((33.4, 0.4, 0.7), (0, 62.2, RZ + 0.35), ROOFM)
# shops
SHOPS = [("TOYS", (0.85, 0.2, 0.25)), ("PRETZELS", (0.95, 0.65, 0.15)), ("SHOES", (0.2, 0.45, 0.8)),
         ("GAMES", (0.45, 0.25, 0.7)), ("CANDY", (0.95, 0.4, 0.65)), ("BOOKS", (0.2, 0.6, 0.45))]
for sx in (-1, 1):
    for k in range(6):
        y = -14 + k * 9.0
        nm, col = SHOPS[(k + (0 if sx < 0 else 3)) % 6]
        MB.box((0.15, 7.6, 3.6), (sx * 15.95, y, 2.0), GLASSF)
        MB.box((0.3, 8.0, 1.2), (sx * 15.9, y, 4.6), smat("shop" + nm, col, ST))
        STR.sign_text(nm, 0.75, (0.97, 0.97, 0.97), (sx * 15.72, y, 4.25), rz=-sx * math.pi / 2)
MB.done().visible_shadow = False

# ---------------------------------------------------------------- Santa's village
RUG = (0.0, 9.6)
SV = STR.Batch("village")
SV.box((10, 7, 0.06), (RUG[0], RUG[1], 0.03), SNOW)                                      # snowy rug
SV.box((10.4, 0.3, 0.12), (0, RUG[1] - 3.6, 0.06), REDM)
THR = (0.0, 11.4)
SV.box((1.6, 1.0, 0.5), (THR[0], THR[1], 0.25), REDM)                                   # throne seat
SV.box((1.6, 0.25, 2.2), (THR[0], THR[1] + 0.55, 1.1), REDM)                            # throne back
SV.box((1.8, 0.3, 0.3), (THR[0], THR[1] + 0.55, 2.3), GOLDM)
for sx in (-1, 1):
    SV.box((0.2, 1.0, 0.75), (THR[0] + sx * 0.85, THR[1], 0.38), GOLDM)
for cx, cy in [(-4.6, 6.4), (4.6, 6.4), (-4.6, 12.8), (4.6, 12.8)]:                     # candy canes
    for k in range(10):
        SV.box((0.22, 0.22, 0.24), (cx, cy, 0.12 + k * 0.24), REDM if k % 2 else WHT)
    SV.box((0.22, 0.6, 0.22), (cx, cy + 0.2, 2.5), REDM); SV.box((0.22, 0.22, 0.4), (cx, cy + 0.45, 2.3), WHT)
TREE = (0.0, 19.0)                                                                       # giant tree behind
for k, (r, h, z) in enumerate([(4.2, 3.6, 1.2), (3.4, 3.2, 3.6), (2.6, 2.8, 5.6), (1.7, 2.4, 7.4), (0.9, 1.8, 8.9)]):
    SV.cyl(r, h, (TREE[0], TREE[1], z + h / 2), smat("tree", (0.1, 0.42, 0.2), ST), seg=10, r2=r * 0.25)
SV.cyl(0.5, 1.2, (TREE[0], TREE[1], 0.6), smat("trunk", (0.4, 0.25, 0.12), ST), seg=8)
ORN = [REDM, GOLDM, smat("ornblue", (0.2, 0.45, 0.9), ST, gloss=True), WHT]
for k in range(46):
    z = _R.uniform(1.6, 9.0); rr = (10.0 - z) * 0.38 + 0.15; a = _R.uniform(0, TAU)
    SV.ico(0.2, (TREE[0] + rr * math.cos(a), TREE[1] + rr * math.sin(a), z), ORN[k % 4])
SV.ico(0.55, (TREE[0], TREE[1], 10.6), GOLDM)
# velvet rope for the line
for x in (2.0, 4.0, 6.0, 8.0, 10.0):
    SV.cyl(0.05, 1.0, (x, 7.0, 0.5), GOLDM, seg=6); SV.ico(0.09, (x, 7.0, 1.02), GOLDM)
SV.box((8.0, 0.06, 0.06), (6.0, 7.0, 0.85), smat("velvet", (0.55, 0.05, 0.1), ST))
# petting zoo pen (only the back/side rails; the front pickets are their own pieces so they can bust)
PEN = (9.0, 15.5)
SV.box((6.6, 5.4, 0.04), (PEN[0], PEN[1], 0.02), smat("hay", (0.85, 0.72, 0.35), ST))
SV.done()
STR.sign_text("SANTA'S VILLAGE", 0.7, (0.82, 0.08, 0.1), (0, THR[1] + 0.72, 3.2), rz=0)
PSIGN = empty("pensign_root", (PEN[0], PEN[1] - 2.55, 1.5))
psg = STR.Batch("pensign"); psg.box((3.4, 0.08, 0.7), (0, 0, 0), WHT); psg.cyl(0.05, 1.5, (-1.5, 0.05, -0.75), WHT, seg=6); psg.cyl(0.05, 1.5, (1.5, 0.05, -0.75), WHT, seg=6)
_ps = psg.done(); _ps.parent = PSIGN
_pt = STR.sign_text("PETTING ZOO", 0.45, (0.08, 0.5, 0.2), (0, -0.05, 0.05), rz=0); _pt.parent = PSIGN
PICKETS = []
def _fence(home, rz, v):
    pb = STR.Batch(f"picket{len(PICKETS)}"); pb.box((0.14, 0.08, 1.1), (0, 0, 0.55), WHT); pb.box((0.5, 0.06, 0.1), (0.25, 0, 0.85), WHT)
    o = pb.done(); o.rotation_euler = (0, 0, rz)
    PICKETS.append(dict(o=o, home=home, rz=rz, v=v, spin=Vector((_R.uniform(-7, 7), _R.uniform(-7, 7), _R.uniform(-7, 7)))))
for k in range(12):                                                                      # back fence: shoved over
    _fence(Vector((PEN[0] - 3 + k * 0.5, PEN[1] + 2.5, 0)), 0.0, Vector((_R.uniform(-1.5, 1.5), _R.uniform(1.0, 3.0), _R.uniform(1.5, 3.0))))
for sx in (-1, 1):                                                                       # side fences: knocked outward
    for k in range(10):
        _fence(Vector((PEN[0] + sx * 3.1, PEN[1] - 2.3 + k * 0.5, 0)), math.pi / 2, Vector((sx * _R.uniform(1.5, 3.5), _R.uniform(-2, 1), _R.uniform(1.5, 3.5))))
for k in range(13):                                                                      # front fence: busts open
    pb = STR.Batch(f"picket{k}"); pb.box((0.14, 0.08, 1.1), (0, 0, 0.55), WHT)
    if k % 2 == 0:
        pb.box((0.5, 0.06, 0.1), (0.25, 0, 0.85), WHT)
    o = pb.done(); home = Vector((PEN[0] - 3 + k * 0.5, PEN[1] - 2.5, 0))
    PICKETS.append(dict(o=o, home=home, rz=0.0, v=Vector((_R.uniform(-3, 3), _R.uniform(-7, -3), _R.uniform(3, 6))),
                        spin=Vector((_R.uniform(-8, 8), _R.uniform(-8, 8), _R.uniform(-8, 8)))))

# ---------------------------------------------------------------- the gingerbread house: built from tiles so it can explode
GH = Vector((-6.2, 9.8, 0.0))
GB = smat("gingerbread", (0.6, 0.33, 0.14), ST); GB2 = smat("gingerbread2", (0.52, 0.28, 0.12), ST)
ICING = smat("icing", (0.98, 0.98, 0.98), ST)
CANDY = [REDM, GRNM, smat("gumdrop", (0.95, 0.75, 0.15), ST), smat("gumpink", (0.95, 0.45, 0.65), ST)]
GHP = []


def _gh_piece(size, loc, m, deco=None, rx=0.0):
    b_ = STR.Batch(f"gh{len(GHP)}")
    b_.box(size, (0, 0, 0), m, rx=rx)
    if deco is not None:
        b_.ico(0.09, deco[0], deco[1])
    o = b_.done()
    home = GH + Vector(loc)
    o.location = home; o.rotation_euler = (rx, 0, 0) if False else (0, 0, 0)
    GHP.append(dict(o=o, home=home, rx=0.0, v=None, spin=Vector((_R.uniform(-9, 9), _R.uniform(-9, 9), _R.uniform(-9, 9))), hz=size[2] / 2))


W_, D_, H_ = 3.0, 3.0, 2.0
n = 5
for i in range(n):                                       # front/back walls (y) and side walls (x), tiles 0.6
    for j in range(3):
        z = 0.35 + j * 0.66
        for sy in (-1, 1):
            m = GB if (i + j) % 2 else GB2
            deco = ((0, -sy * 0.08, 0.25), CANDY[(i + j) % 4]) if j == 2 else None
            _gh_piece((0.58, 0.16, 0.64), (-W_ / 2 + 0.3 + i * 0.6, sy * D_ / 2, z), m, deco)
        for sx in (-1, 1):
            m = GB2 if (i + j) % 2 else GB
            _gh_piece((0.16, 0.58, 0.64), (sx * W_ / 2, -D_ / 2 + 0.3 + i * 0.6, z), m)
for i in range(n):                                       # roof: two slopes of icing-edged panels
    for sy in (-1, 1):
        _gh_piece((0.6, 1.75, 0.14), (-W_ / 2 + 0.3 + i * 0.6, sy * 0.78, H_ + 0.55), ICING if i % 2 else GB, None)
        GHP[-1]["o"].rotation_euler = (sy * -0.62, 0, 0); GHP[-1]["rx"] = sy * -0.62
_ghd = STR.Batch("ghdoor"); _ghd.box((0.7, 0.05, 1.1), (0, 0, 0), CANDY[0]); GHDOOR = _ghd.done()
GHP.append(dict(o=GHDOOR, home=GH + Vector((0, -D_ / 2 - 0.1, 0.55)), rx=0.0, v=None, spin=Vector((4, 7, 2)), hz=0.55))


def gh_explode(t, t_hit):
    a = t - t_hit
    for p in GHP:
        o, h = p["o"], p["home"]
        if a < 0:
            o.location = h; o.rotation_euler = (p["rx"], 0, 0); continue
        if p["v"] is None:
            d = h - (GH + Vector((1.5, 0, 1.0)))
            d.z = max(0.3, d.z)
            p["v"] = d.normalized() * _R.uniform(4.0, 9.0) + Vector((-3.0, 0, 2.5))
        tl = min(a, 1.6)
        q = h + p["v"] * tl * (1 - 0.3 * tl) + Vector((0, 0, -9.8 * 0.5 * tl * tl))
        if q.z < p["hz"] * 0.3:
            q.z = 0.05
        o.location = q
        k = min(1.0, tl / 0.9)
        o.rotation_euler = (p["rx"] + p["spin"].x * tl * (1 - 0.5 * k), p["spin"].y * tl * (1 - 0.5 * k), p["spin"].z * tl * 0.5)


# ---------------------------------------------------------------- skylight glass (tiles that shatter upward)
GLASS = STR.glow("skyglass", (0.62, 0.8, 0.95), 0.6, alpha=0.4)
SKYG = []
nx_, ny_ = 8, 7
for i in range(nx_):
    for j in range(ny_):
        b_ = STR.Batch(f"sg{i}_{j}"); b_.box(((x1 - x0) / nx_ * 0.97, (y1 - y0) / ny_ * 0.97, 0.05), (0, 0, 0), GLASS)
        o = b_.done(); o.visible_shadow = False
        home = Vector((x0 + (i + 0.5) * (x1 - x0) / nx_, y0 + (j + 0.5) * (y1 - y0) / ny_, RZ - 0.05))
        SKYG.append(dict(o=o, home=home, v=None, spin=Vector((_R.uniform(-9, 9), _R.uniform(-9, 9), _R.uniform(-9, 9)))))
SKYFRAME = STR.Batch("skyframe")
for i in range(nx_ + 1):
    SKYFRAME.box((0.08, y1 - y0, 0.1), (x0 + i * (x1 - x0) / nx_, (y0 + y1) / 2, RZ - 0.05), smat("skyalu", (0.75, 0.77, 0.8), ST))
SKYFRAME = SKYFRAME.done()


def skylight(t, t_hit, cx, cy):
    a = t - t_hit
    for g in SKYG:
        o, h = g["o"], g["home"]
        if a < 0:
            o.location = h; o.rotation_euler = (0, 0, 0); continue
        if g["v"] is None:
            d = Vector((h.x - cx, h.y - cy, 0))
            g["v"] = d * 1.4 + Vector((_R.uniform(-1, 1), _R.uniform(-1, 1), _R.uniform(5, 10)))
        tl = min(a, 3.0)
        q = h + g["v"] * tl + Vector((0, 0, -4.9 * tl * tl))
        if q.z < RZ + 0.05 and (abs(q.x) > x1 + 0.3 or q.y < y0 - 0.3 or q.y > y1 + 0.3):
            q.z = RZ + 0.05                       # landed on the roof
        if q.z < 0.04:
            q.z = 0.04                            # fell inside, on the floor
        o.location = q; o.rotation_euler = tuple(g["spin"] * min(tl, 1.5))
    SKYFRAME.scale = (1, 1, 1) if a < 0 else (0, 0, 0)


# ---------------------------------------------------------------- reindeer (the jointed horse rig + antlers + Rudolph's nose)
HOOF = smat("hoof", (0.15, 0.12, 0.1), ST)


def make_reindeer(name, s, coat, nose_red=False):
    C = smat("coat" + str(coat), coat, ST); LIGHT = smat("rdbelly", tuple(min(1, c * 1.6) for c in coat), ST)
    ANT = smat("antler", (0.85, 0.78, 0.62), ST)
    r = empty(name)
    body = empty(name + "_body", (0, 0, 0), r)
    cube((0.5 * s, 1.5 * s, 0.6 * s), (0, 0, 1.3 * s), C, body)
    cube((0.46 * s, 1.1 * s, 0.1 * s), (0, 0.0, 1.0 * s), LIGHT, body)
    cube((0.56 * s, 0.24 * s, 0.14 * s), (0, 0.45 * s, 1.5 * s), REDM, body)                  # harness collar band
    for sx in (-1, 1):
        ico(name + "bell", 0.05 * s, (sx * 0.29 * s, 0.45 * s, 1.42 * s), GOLDM, body, 1)
    neck = empty(name + "_neck", (0, 0.62 * s, 1.5 * s), body); neck.rotation_euler = (-0.5, 0, 0)
    cube((0.28 * s, 0.32 * s, 0.75 * s), (0, 0, 0.34 * s), C, neck)
    head = empty(name + "_head", (0, 0, 0.72 * s), neck); head.rotation_euler = (1.2, 0, 0)
    cube((0.26 * s, 0.52 * s, 0.3 * s), (0, 0.15 * s, -0.02 * s), C, head)
    ico(name + "_nose", 0.07 * s * (1.6 if nose_red else 1), (0, 0.43 * s, -0.04 * s), STR.glow("rudolph", (1.0, 0.1, 0.08), 3.0) if nose_red else INK, head, 1)
    for sx in (-1, 1):
        cube((0.07 * s, 0.05 * s, 0.14 * s), (sx * 0.12 * s, -0.08 * s, 0.18 * s), C, head)     # ears
        cube((0.02 * s, 0.08 * s, 0.08 * s), (sx * 0.132 * s, 0.1 * s, 0.06 * s), WHT, head)
        cube((0.022 * s, 0.04 * s, 0.045 * s), (sx * 0.138 * s, 0.12 * s, 0.06 * s), INK, head)
        # antlers: a main beam + three tines
        a0 = empty(name + "_ant", (sx * 0.08 * s, -0.12 * s, 0.14 * s), head); a0.rotation_euler = (-0.7, sx * 0.35, 0)
        cube((0.05 * s, 0.05 * s, 0.5 * s), (0, 0, 0.25 * s), ANT, a0)
        for k, (zz, ln) in enumerate([(0.18, 0.2), (0.32, 0.24), (0.46, 0.18)]):
            tn = cube((0.04 * s, 0.04 * s, ln * s), (sx * 0.06 * s, 0.05 * s, zz * s + ln * s * 0.4), ANT, a0); tn.rotation_euler = (0.5, sx * -0.6, 0)
    tail = empty(name + "_tail", (0, -0.75 * s, 1.5 * s), body); tail.rotation_euler = (-0.6, 0, 0)
    cube((0.14 * s, 0.1 * s, 0.22 * s), (0, 0, -0.08 * s), WHT, tail)
    legs = []
    for fy, sx in ((0.55, -1), (0.55, 1), (-0.55, -1), (-0.55, 1)):
        hip = empty(name + "_hip", (sx * 0.17 * s, fy * s, 1.05 * s), body)
        cube((0.15 * s, 0.18 * s, 0.53 * s), (0, 0, -0.24 * s), C, hip)
        knee = empty(name + "_knee", (0, 0, -0.52 * s), hip)
        cube((0.1 * s, 0.1 * s, 0.44 * s), (0, 0, -0.21 * s), C, knee)
        cube((0.13 * s, 0.15 * s, 0.09 * s), (0, 0.01 * s, -0.48 * s), HOOF, knee)
        legs.append((hip, knee))
    return dict(root=r, body=body, neck=neck, head=head, tail=tail, legs=legs, s=s)


PH = [0.0, 0.35, 0.55, 0.9]


def deer_pose(h, loc, rot, t=0.0, gait=0.0, rate=10.0, fly=False):
    s = h["s"]
    r = h["root"]; r.location = loc; r.rotation_euler = rot
    bob = 0.07 * s * gait * abs(math.sin(t * rate))
    h["body"].location = (0, 0, bob)
    for i, (hip, knee) in enumerate(h["legs"]):
        front = i < 2
        a = math.sin(t * rate + PH[i] * TAU)
        sw = gait * 0.75 * a
        kb = gait * max(0.0, math.sin(t * rate + PH[i] * TAU + 1.2)) * 1.2
        if fly:                                   # the flying gallop: legs stretched front and back
            sw = (0.9 if front else -0.9) + 0.35 * a; kb = 0.3 + 0.3 * max(0, a)
        hip.rotation_euler = (sw, 0, 0)
        knee.rotation_euler = ((-kb if front else kb), 0, 0)
    h["neck"].rotation_euler = (-0.5 - 0.2 * gait * math.sin(t * rate), 0, 0)
    h["tail"].rotation_euler = (-0.6 - 0.3 * gait, 0, 0)


DEER = [make_reindeer(f"deer{k}", 0.72, [(0.5, 0.33, 0.2), (0.45, 0.3, 0.18), (0.55, 0.36, 0.22), (0.42, 0.28, 0.17)][k], nose_red=(k == 0)) for k in range(4)]
DEER_HOME = [Vector((PEN[0] - 1.8, PEN[1] + 0.8, 0)), Vector((PEN[0] + 0.2, PEN[1] - 0.6, 0)), Vector((PEN[0] + 1.9, PEN[1] + 0.9, 0)), Vector((PEN[0] - 0.4, PEN[1] + 1.5, 0))]
DEER_FACE = [200, 160, 250, 120]

# ---------------------------------------------------------------- the sleigh (an empty root with the body; faces +y when rot=0)
SL = empty("sleigh")
SLB = STR.Batch("sleighbody")
SLB.box((1.6, 2.6, 0.7), (0, 0, 0.75), REDM)
SLB.box((1.6, 0.12, 1.0), (0, -1.24, 1.2), REDM); SLB.box((1.7, 0.14, 0.14), (0, -1.24, 1.72), GOLDM)
SLB.box((1.66, 2.66, 0.1), (0, 0, 1.12), GOLDM)
SLB.box((1.4, 1.0, 0.14), (0, -0.4, 0.95), smat("sleighseat", (0.12, 0.35, 0.18), ST))
for sx in (-1, 1):
    SLB.box((0.08, 3.4, 0.08), (sx * 0.7, 0.2, 0.06), GOLDM)
    SLB.box((0.08, 0.5, 0.08), (sx * 0.7, 1.95, 0.22), GOLDM, rx=0.8)
    for yy in (-0.8, 0.8):
        SLB.box((0.07, 0.07, 0.42), (sx * 0.7, yy, 0.27), GOLDM)
SLBO = SLB.done(); SLBO.parent = SL; SLBO.visible_shadow = False
SACK = STR.Batch("sack"); SACK.ico(0.45, (0, -0.85, 1.55), smat("sack", (0.6, 0.4, 0.2), ST)); SACK.ico(0.12, (0, -0.85, 2.0), smat("sacktie", (0.4, 0.25, 0.1), ST))
for k in range(3):
    SACK.box((0.22, 0.22, 0.22), (-0.3 + k * 0.28, -0.6, 1.95 + 0.05 * k), [REDM, GRNM, GOLDM][k], rz=0.4 * k)
SACKO = SACK.done(); SACKO.parent = SL; SACKO.visible_shadow = False
SLEIGH_HOME = Vector((-7.6, 15.6, 0.0))           # display spot, facing +x
TEAM = [Vector((-0.75, 3.6, 0)), Vector((0.75, 3.6, 0)), Vector((-0.75, 5.6, 0)), Vector((0.75, 5.6, 0))]   # sleigh-local
REIN = smat("rein", (0.35, 0.2, 0.08), ST)
REINS = []
for k in range(2):
    rb = STR.Batch(f"rein{k}"); rb.box((0.04, 1.0, 0.04), (0, 0.5, 0), REIN); REINS.append(rb.done())

# ---------------------------------------------------------------- people
SKT = (0.36, 0.24, 0.17)
tyson = Goof("tyson", 1.78, dict(jersey=SKT, sleeves=False, shorts=(0.05, 0.05, 0.06), trim=(0.95, 0.95, 0.95), socks=(0.05, 0.05, 0.06), shoes=(0.05, 0.05, 0.06)),
             dict(skin=SKT, hair=(0.04, 0.03, 0.03), hair_style="buzz", build=1.3), faces=("stern", "smug", "hyped", "stare", "determined"))
ts = tyson.s
for k, (dx, dz, rz) in enumerate([(-0.06, 0.4, 0.5), (-0.085, 0.37, -0.3), (-0.05, 0.36, 0.2)]):      # the face tattoo (his left)
    box("tat", (0.035 * ts, 0.006 * ts, 0.01 * ts), (dx * ts, tyson.fy + 0.004 * ts, dz * ts), INK, tyson.neck, rot=(0, rz, 0))
GLOVE = smat("glove", (0.8, 0.06, 0.08), ST, gloss=True)
for side in ("L", "R"):
    hd = tyson.limbs[side]["hand"]
    ico("glove" + side, 0.1 * ts, (0, 0.012 * ts, -0.035 * ts), GLOVE, hd, 1, (1.0, 1.15, 1.25))
    cyl(0.06 * ts, 0.06 * ts, (0, 0, 0.04 * ts), WHT, hd, 10)
santa = Goof("santa", 1.88, dict(jersey=(0.82, 0.08, 0.1), sleeves=True, trim=(0.97, 0.97, 0.97), pants=(0.82, 0.08, 0.1), shoes=(0.05, 0.05, 0.06)),
             dict(skin=(0.96, 0.8, 0.7), hair=(0.97, 0.97, 0.97), beard=(0.97, 0.97, 0.97), beard_style="full", build=1.6, brows=(0.95, 0.95, 0.95)),
             faces=("hyped", "smug", "shocked", "stare", "scared", "sad", "stern"))
sn = santa.s
belt = STR.Batch("santabelt"); belt.box((0.62 * sn, 0.5 * sn, 0.07 * sn), (0, 0, 0), INK); belt.box((0.12 * sn, 0.03 * sn, 0.09 * sn), (0, 0.25 * sn, 0), GOLDM)
BELT = belt.done(); BELT.parent = santa.torso; BELT.location = (0, 0, 0.12 * sn)


def floppy_hat(gf, col, name, tip=0.55):
    s = gf.s
    hb = STR.Batch(name)
    hb.cyl(0.235 * s, 0.09 * s, (0, 0, 0.58 * s), WHT, seg=14)
    hb.cyl(0.215 * s, 0.42 * s, (0, -0.04 * s, 0.82 * s), smat(name + "m", col, ST), seg=12, r2=0.05 * s, rot=(-tip * 0.6, 0, 0))
    hb.ico(0.07 * s, (0, -0.22 * s, 1.0 * s), WHT)
    o = hb.done(); o.parent = gf.neck
    return o


SHAT = floppy_hat(santa, (0.82, 0.08, 0.1), "santahat")
KIDS = []
KCOL = [(0.95, 0.45, 0.2), (0.3, 0.6, 0.9), (0.95, 0.8, 0.2), (0.6, 0.3, 0.75), (0.25, 0.7, 0.4), (0.95, 0.45, 0.65)]
KSK = [(0.95, 0.78, 0.65), (0.55, 0.37, 0.25), (0.85, 0.66, 0.5), (0.36, 0.24, 0.17), (0.92, 0.75, 0.6), (0.7, 0.5, 0.35)]
for k in range(6):
    kd = Goof(f"kid{k}", 1.0 + 0.08 * (k % 3), dict(jersey=KCOL[k], sleeves=True, pants=(0.2, 0.25, 0.4), shoes=(0.9, 0.9, 0.9)),
              dict(skin=KSK[k], hair=[(0.1, 0.07, 0.05), (0.55, 0.35, 0.15), (0.9, 0.75, 0.4)][k % 3], hair_style=["short", "ponytail", "afro"][k % 3]),
              faces=("hyped", "scared", "shocked"))
    KIDS.append(kd)
ELVES = []
for k in range(6):
    e = Goof(f"elf{k}", 1.1, dict(jersey=(0.1, 0.5, 0.22), sleeves=True, trim=(0.82, 0.08, 0.1), pants=(0.1, 0.5, 0.22), shoes=(0.82, 0.08, 0.1)),
             dict(skin=KSK[(k + 2) % 6], hair=(0.5, 0.3, 0.12), build=0.95), faces=("stern", "scared", "shocked", "sad"))
    floppy_hat(e, (0.1, 0.5, 0.22), f"elfhat{k}", tip=0.9)
    ELVES.append(e)
PHOTOG = ELVES[5]                                 # the photo elf is also elf #6

REFT = goose_template("ref_tpl", ref=True)
GOOSE = hero_goose(REFT, "ref_goose")
RINGS = STR.honk_rings("honk", 3)
MOON = ico("moon", 1.0, (0, -3000, -500), STR.glow("moonm", (1.0, 0.96, 0.82), 2.2), None, 3)
MOON.visible_shadow = False

# KO birds (from ep15)
KOB = []
for k in range(3):
    kb = STR.Batch(f"ko{k}")
    YEL = smat("kobird", (1.0, 0.85, 0.1), ST); BEAKM = smat("kobeak", (1.0, 0.45, 0.05), ST)
    kb.ico(0.045, (0, 0, 0), YEL); kb.ico(0.032, (0, 0.04, 0.035), YEL); kb.box((0.02, 0.03, 0.012), (0, 0.075, 0.035), BEAKM)
    kb.box((0.07, 0.025, 0.008), (0.045, -0.005, 0.01), YEL, rz=0.3); kb.box((0.07, 0.025, 0.008), (-0.045, -0.005, 0.01), YEL, rz=-0.3)
    o = kb.done(); KOB.append(o)


def ko_birds(t, t0, head):
    for k, o in enumerate(KOB):
        if t < t0:
            o.location = (0, -3000, -500); continue
        a = (t - t0) * 6.0 + k * TAU / 3
        o.location = (head.x + 0.36 * math.cos(a), head.y + 0.36 * math.sin(a), head.z + 0.38 + 0.05 * math.sin(t * 14 + k)); o.scale = (1.6,) * 3
        o.rotation_euler = (0, 0, a + math.pi)


# impact flash: a little star burst at the contact point
POWM = STR.glow("pow", (1.0, 0.95, 0.6), 5.0, alpha=0.85)
POW = ico("powburst", 0.25, (0, -3000, -500), POWM, None, 1)
POW.visible_shadow = False
POWS = []
for k in range(8):
    pb = STR.Batch(f"powray{k}"); pb.box((0.05, 0.05, 0.5), (0, 0, 0.45), POWM); o = pb.done(); o.visible_shadow = False
    POWS.append(o)


def impact(t, t_hit, p):
    a = t - t_hit
    if not (0 <= a < 0.2) or p is None:
        POW.location = (0, -3000, -500)
        for o in POWS:
            o.location = (0, -3000, -500)
        return
    k = a / 0.2
    POW.location = p; sc = 0.4 + 0.9 * k; POW.scale = (sc * (1 - k * 0.6),) * 3
    for i, o in enumerate(POWS):
        o.location = p; o.rotation_euler = (0, i * TAU / 8, 0); o.scale = (0.7, 0.7, 0.3 + 0.6 * k)
        o.rotation_euler.rotate_axis("X", 0.0)


# ---------------------------------------------------------------- helpers
def park(*os_):
    for o in os_:
        o.location = (0, -3000, -500)


def reset(t):
    for p in [tyson, santa, *KIDS, *ELVES]:
        p.root.location = (0, -3000, -500)
    for h in DEER:
        h["root"].location = (0, -3000, -500)
    park(GOOSE, SL, *REINS, *KOB, MOON)
    for r in RINGS:
        r.location = (0, -3000, -500)
    impact(t, -99, None)
    gh_explode(t, 1e9); skylight(t, 1e9, 0, 0)
    for pk in PICKETS:
        pk["o"].location = pk["home"]; pk["o"].rotation_euler = (0, 0, pk["rz"])
    PSIGN.location = (PEN[0], PEN[1] - 2.55, 1.5); PSIGN.rotation_euler = (0, 0, 0)
    SACKO.parent = SL; SACKO.matrix_parent_inverse.identity(); SACKO.location = (0, 0, 0); SACKO.rotation_euler = (0, 0, 0)
    SHAT.parent = santa.neck; SHAT.location = (0, 0, 0); SHAT.rotation_euler = (0, 0, 0); SHAT.scale = (1, 1, 1)


def cam(pos, tgt, lens, amp=0.0, t=0.0):
    p, q = Vector(pos), Vector(tgt)
    if amp > 0:
        p += Vector((math.sin(t * 17.1), math.sin(t * 13.3 + 1.0), math.sin(t * 19.7 + 2.0))) * amp
        q += Vector((math.sin(t * 11.3 + 0.5), math.sin(t * 15.9 + 1.5), math.sin(t * 9.7 + 2.5))) * amp * 1.5
    look(tuple(p), tuple(q), lens)


def orbit(c, r, a_deg, h, lens):
    a = math.radians(a_deg)
    look(tuple(Vector(c) + Vector((r * math.cos(a), r * math.sin(a), h))), tuple(c), lens)


def head_of(g):
    WD.settle()
    return g.neck.matrix_world.translation + Vector((0, 0, 0.3 * g.s))


def seat_hips(g, x, y, z):
    WD.settle()
    h = g.hips.matrix_world.translation
    g.root.location += Vector((x, y, z)) - h
    g._z = 1.0
    WD.settle()


def sit(g, x, y, face, seat_z, ex=None, lean=0, armL=(25, 15), armR=(25, 15), elL=40, elR=40, legs=-85, kn=85, head=0):
    if ex:
        g.set_face(ex)
    g.pose(x, y, face, z=0.5, legL=legs, legR=legs, knL=kn, knR=kn, lean=lean, armL=armL, armR=armR, elL=elL, elR=elR, head=head)
    seat_hips(g, x, y, seat_z)


def lie(g, x, y, face, z=0.0, ex="sad", arms=(10, 70), legs=(0, 0)):
    """flat on his back: the whole rig rotated so he lies face-up along 'face'"""
    g.set_face(ex)
    g.pose(0, 0, 0, armL=arms, armR=arms, elL=10, elR=10, legL=legs[0], legR=legs[1], knL=10, knR=10)
    g._z = 1.0
    r = g.root
    r.rotation_mode = "XYZ"
    r.rotation_euler = Euler((math.pi / 2 * 0.985, 0, -math.radians(face)), "XYZ")   # on his back, head toward -face
    WD.settle()
    lo = min((ob.matrix_world @ Vector(c)).z for ob in g.root.children_recursive if ob.type == "MESH" for c in ob.bound_box)
    r.location = (x, y, r.location.z - lo + z)
    WD.settle()


# ---------------------------------------------------------------- Tyson's boxing
GUARD = dict(armL=(80, 10), armR=(80, 10), elL=110, elR=110)


def boxer(g, x, y, face, t, punches=(), ex="stern", bounce=True, z=0.0):
    """guard stance with a light bounce; punches = [(t_hit, kind)], kind in cross|jab|upper.
    Wind-up 0.14s before the hit, full extension AT the hit, back to guard 0.3s after."""
    kw = dict(GUARD); lean = 8.0; twist = 0.0; crouch = 0.04; zz = z
    for th, kind in punches:
        a = t - th
        if -0.16 <= a <= 0.32:
            if a < -0.02:                          # load
                u = ease((a + 0.16) / 0.14)
            else:
                u = None
            if kind == "cross":
                if u is not None:
                    kw["armR"] = (lerp(80, 72, u), lerp(10, 22, u)); kw["elR"] = lerp(110, 125, u); twist = lerp(0, -16, u)
                else:
                    k = 1 - clamp((a - 0.06) / 0.26) if a > 0.06 else 1.0
                    kw["armR"] = (lerp(80, 100, k), lerp(10, 3, k)); kw["elR"] = lerp(110, 6, k); twist = lerp(0, 24, k); lean = lerp(8, 18, k)
            elif kind == "jab":
                if u is not None:
                    kw["armL"] = (lerp(80, 74, u), lerp(10, 18, u)); kw["elL"] = lerp(110, 122, u); twist = lerp(0, 10, u)
                else:
                    k = 1 - clamp((a - 0.05) / 0.22) if a > 0.05 else 1.0
                    kw["armL"] = (lerp(80, 98, k), lerp(10, 3, k)); kw["elL"] = lerp(110, 6, k); twist = lerp(0, -18, k); lean = lerp(8, 16, k)
            elif kind == "upper":
                if u is not None:
                    kw["armR"] = (lerp(80, 30, u), lerp(10, 15, u)); kw["elR"] = lerp(110, 105, u); twist = lerp(0, -12, u); crouch = lerp(0.04, 0.16, u); lean = lerp(8, 16, u)
                else:
                    k = 1 - clamp((a - 0.08) / 0.24) if a > 0.08 else 1.0
                    kw["armR"] = (lerp(80, 150, k), lerp(10, 5, k)); kw["elR"] = lerp(110, 38, k); twist = lerp(0, 18, k); lean = lerp(8, -10, k); crouch = 0.0
                    zz = z + 0.08 * k
    g.set_face(ex)
    b = 0.02 * abs(math.sin(t * 7)) if bounce else 0.0
    g.pose(x, y, face, z=zz + b, lean=lean, crouch=crouch, legL=-14, legR=12, knL=20, knR=22, head=-6, **kw)
    g.torso.rotation_euler.z = math.radians(twist)
    if zz + b > 0:
        g._z = 1.0
    WD.settle()


def glove(side="R"):
    WD.settle()
    return tyson.limbs[side]["hand"].matrix_world @ Vector((0, 0.012 * ts, -0.06 * ts))


# ---------------------------------------------------------------- s01: in line for a picture; on Santa's lap; naughty or nice?
LAP_Y = THR[1] - 0.2


def santa_on_throne(t, ex="hyped", lean=0, head=0, armL=(30, 20), armR=(30, 20)):
    sit(santa, THR[0], THR[1] + 0.05, 180, 0.62, ex, lean=lean, armL=armL, armR=armR, elL=50, elR=50, legs=-80, kn=82, head=head)


def kids_in_line(t, scatter_t=None):
    for k, kd in enumerate(KIDS):
        bx, by = 3.0 + k * 1.15, 6.2
        if scatter_t is None or t < scatter_t:
            kd.set_face("hyped")
            kd.pose(bx, by, 270, head=4 * math.sin(t * 2 + k))
        else:
            a = t - scatter_t - 0.06 * k
            if a < 0:
                kd.set_face("shocked"); kd.pose(bx, by, 270, armL=(10, 60), armR=(10, 60), elL=20, elR=20); continue
            ang = math.radians([-20, 20, -60, 60, -100, 100][k] + 90)
            sp = 3.4
            kd.set_face("scared")
            kd.pose(bx + math.cos(ang) * sp * a + 0.0, by + math.sin(ang) * sp * a * 0.6 - 0.8 * a, 90 - math.degrees(ang) + 90 if False else math.degrees(math.atan2(math.cos(ang), math.sin(ang))),
                    armL=(10, 160), armR=(10, 160), elL=10, elR=10, **run_cycle(t + k, 12, 34))


def s01_hook(t):
    reset(t)
    tp, ta = B["picture"], B["asks"]
    gh_explode(t, 1e9)
    for k, e in enumerate(ELVES[:5]):            # elves around the village, waving people through
        ex_, ey_ = [(-4.0, 7.0), (4.0, 12.0), (-3.0, 13.3), (-8.5, 6.0), (11.5, 8.0)][k]
        e.set_face("stern" if k % 2 else "shocked"); e.pose(ex_, ey_, [90, 200, 160, 70, 250][k], armR=(20, 60 + 30 * math.sin(t * 3 + k)), elR=30)
    for k, h in enumerate(DEER):
        deer_pose(h, DEER_HOME[k], (0, 0, -math.radians(DEER_FACE[k])), t, 0.0)
    SL.location = SLEIGH_HOME; SL.rotation_euler = (0, 0, -math.pi / 2)
    PHOTOG.set_face("hyped")
    PHOTOG.pose(2.6, 7.6, 326, armL=(85, -10), armR=(85, -10), elL=80, elR=80)
    if t < tp:                                    # Tyson waiting first in line, gloves on, bouncing
        santa_on_throne(t, "hyped", armR=(30, 20 + 40 * max(0, math.sin(t * 3))))
        kids_in_line(t)
        boxer(tyson, 2.0, 6.2, 270, t, ex="stern")
    else:                                         # on Santa's lap
        u = ease(clamp((t - tp) / 0.45))
        santa_on_throne(t, "hyped" if t < ta else "smug", lean=lerp(0, 10, clamp((t - ta) / 0.4)), head=lerp(0, 12, clamp((t - ta) / 0.4)),
                        armL=(55, 5), armR=(55, -10))
        kids_in_line(t)
        if u < 1:
            tyson.set_face("stern")
            tyson.pose(lerp(2.0, THR[0] + 0.48, u), lerp(6.2, LAP_Y - 0.05, u), lerp(270, 180, u), z=0.35 * math.sin(math.pi * u), armL=(20, 20), armR=(20, 20))
            tyson._z = 1.0
        else:
            sit(tyson, THR[0] + 0.48, LAP_Y - 0.05, 195, 1.0, "smug" if t < ta else "stare", lean=0, armL=(35, 4), armR=(35, 4), elL=35, elR=35,
                legs=-75, kn=78, head=0)
    if t < 1.8:                                   # wide: the mall at Christmas
        u = ease(t / 1.8)
        cam(vlerp((7.5, -7.0, 4.5), (5.5, -3.5, 3.2), u), (0.5, 10.0, 2.4), 22)
    elif t < tp:                                  # Tyson in line with the kids (gloves on)
        cam((3.8, 2.0, 1.5), (2.2, 6.4, 1.2), 26)
    elif t < ta - 0.05:                           # on Santa's lap: the photo
        cam((0.9, 5.2, 1.6), (THR[0], THR[1] - 0.2, 1.55), 28)
    else:                                         # naughty or nice? slow push on the two of them
        u = ease(clamp((t - ta) / (B["s02"] - ta)))
        cam(vlerp((1.6, 7.2, 1.8), (0.9, 8.8, 1.85), u), (THR[0] + 0.05, THR[1] - 0.2, 1.75), 30)


# ---------------------------------------------------------------- s02: naughty. Through the gingerbread house.
SX_, TX_ = -0.35, 0.45                            # Santa / Tyson stand-off spots (in front of the throne)
FY = 9.9
T_HIT = B["punch"] + 0.1
T_HOUSE = T_HIT + 1.05                            # Santa reaches the house wall


def santa_flight(t):
    """from the punch to inside the gingerbread house: a long slow arc, spinning"""
    u = clamp((t - T_HIT) / (T_HOUSE + 0.45 - T_HIT))
    p0 = Vector((SX_, FY, 0.0)); p1 = Vector((GH.x + 0.2, GH.y, 0.0))
    p = p0.lerp(p1, u) + Vector((0, 0, 1.6 * math.sin(math.pi * u)))
    return p, u


def s02_naughty(t):
    reset(t)
    gh_explode(t, T_HOUSE)
    SL.location = SLEIGH_HOME; SL.rotation_euler = (0, 0, -math.pi / 2)
    for k, h in enumerate(DEER):
        deer_pose(h, DEER_HOME[k], (0, 0, -math.radians(DEER_FACE[k])), t, 0.0)
    kids_in_line(t, scatter_t=B["kids"] - 0.3)
    PHOTOG.set_face("shocked" if t > T_HIT else "hyped")
    PHOTOG.pose(2.6, 7.6, 326, armL=(85, -10) if t < T_HIT else (10, 120), armR=(85, -10) if t < T_HIT else (10, 120), elL=80 if t < T_HIT else 10, elR=80 if t < T_HIT else 10)
    ts0 = B["says"]
    # Tyson: hops off the lap, squares up, cross at T_HIT
    if t < ts0 + 0.5:
        u = ease(clamp((t - ts0) / 0.5))
        santa_on_throne(t, "smug", lean=10, head=12, armL=(55, 5), armR=(55, -10))
        if t < ts0:
            sit(tyson, THR[0] + 0.48, LAP_Y - 0.05, 195, 1.0, "stare", armL=(35, 4), armR=(35, 4), elL=35, elR=35, legs=-75, kn=78)
        else:
            tyson.set_face("stern")
            tyson.pose(lerp(THR[0] + 0.48, TX_, u), lerp(LAP_Y - 0.3, FY, u), lerp(180, 270, u), z=0.3 * math.sin(math.pi * u) + 0.3 * (1 - u), **GUARD)
            tyson._z = 1.0
    elif t < T_HIT + 0.6:
        u = ease(clamp((t - (ts0 + 0.5)) / 0.5))   # Santa stands up, steps out, leans in: "...naughty?"
        santa.set_face("shocked" if t > T_HIT - 0.25 else "smug")
        if t < T_HIT:
            santa.pose(lerp(THR[0], SX_, u), lerp(THR[1] - 0.3, FY, u), lerp(180, 90, u), lean=lerp(0, 12, u), armL=(20, 20), armR=(20, 20), elL=30, elR=30)
        boxer(tyson, TX_, FY, 270, t, [(T_HIT, "cross")], ex="stern")
    else:
        boxer(tyson, TX_, FY, 270, t, [(T_HIT, "cross")], ex="smug")
    # Santa: launched
    if t >= T_HIT:
        p, u = santa_flight(t)
        if u < 1:
            santa.set_face("shocked")
            santa.pose(0, 0, 0, armL=(20, 120), armR=(20, 120), elL=20, elR=20, legL=-35, legR=-15, knL=20, knR=20)
            santa._z = 1.0
            tilt = math.pi / 2 * 0.985 * ease(u) + 0.35 * math.sin(math.pi * u)      # tips over backwards, overshoots a touch
            santa.root.rotation_mode = "XYZ"
            santa.root.rotation_euler = Euler((tilt, 0, -math.radians(90)), "XYZ")
            santa.root.location = p + Vector((0, 0, 0.55 * (1 - u)))
        else:                                     # in the rubble, flat on his back
            lie(santa, GH.x + 0.2, GH.y, 90, ex="sad", arms=(10, 75), legs=(-12, -6))
    impact(t, T_HIT, glove("R") if t >= T_HIT else None)
    # cameras
    if t < ts0 + 0.5:                             # "naughty." (Tyson's face)
        hd = head_of(tyson)
        cam(tuple(hd + Vector((0.4, -2.0, 0.0))), tuple(hd), 34)
    elif t < T_HIT - 0.02:                        # squared up: profile, both in frame
        cam((0.1, 5.0, 1.5), (0.05, FY, 1.3), 30)
    elif t < T_HIT + 0.3:                         # the cross lands (tight, a touch of shake)
        cam((0.0, 7.0, 1.35), (0.0, FY, 1.35), 32, amp=0.04, t=t)
    elif t < T_HOUSE + 0.5:                       # Santa flies across the court into the house
        p, u = santa_flight(t)
        cam((p.x + 1.0, p.y - 6.5, 2.0), (p.x - 0.8, p.y, 1.2), 26)
    elif t < B["kids"] - 0.3:                     # boom: the house goes
        cam((GH.x + 4.5, GH.y - 7.5, 2.2), (GH.x - 0.5, GH.y, 1.2), 24, amp=0.03 if t < T_HOUSE + 0.8 else 0.0, t=t)
    elif t < B["ginger"]:                         # kids screaming, scattering
        cam((7.8, 2.6, 1.3), (5.5, 6.6, 0.8), 26)
    else:                                         # gingerbread everywhere
        cam((GH.x - 1.2, GH.y - 5.2, 1.9), (GH.x + 0.1, GH.y + 0.3, 0.45), 24)


# ---------------------------------------------------------------- s03: the elves
TPOS = Vector((0.6, 8.6, 0))
PT = [B["p1"], B["p2"], B["p3"], B["bing"], B["bang"], B["boom"]]
SIDE = [-1, 1, -1, 1, -1, 1]
KIND = ["jab", "cross", "jab", "cross", "jab", "upper"]
REACH = 0.82                                      # elf stands this far from Tyson's centre when the glove lands
LANDS = [Vector((-6.5, 6.4, 0)), Vector((6.8, 10.8, 0)), Vector((-5.0, 12.3, 0)), Vector((7.2, 6.8, 0)), Vector((-7.0, 9.4, 0))]
TREE_STICK = Vector((TREE[0] + 1.5, TREE[1] - 1.6, 5.4))


def elf_state(k, t):
    """(pos, mode, u): run in -> hit -> flight -> down"""
    th = PT[k]; sd = SIDE[k]
    hitp = TPOS + Vector((sd * REACH, 0, 0))
    start = TPOS + Vector((sd * 9.5, -1.0 + 0.5 * k, 0))
    if t < th - 1.4:
        return start, "wait", 0
    if t < th:
        u = (t - (th - 1.4)) / 1.4
        p = start.lerp(hitp, ease(u) if u < 0.75 else u)
        if u > 0.72:                              # the flying leap at the end
            p.z = 0.55 * math.sin(math.pi * clamp((u - 0.72) / 0.28)) + 0.0
        return p, "run", u
    land = TREE_STICK if k == 5 else LANDS[k]
    fl = 0.9
    a = t - th
    if a < fl:
        u = a / fl
        p = hitp.lerp(land, u) + Vector((0, 0, (3.8 if k < 5 else 4.0) * math.sin(math.pi * u) * (1 if k < 5 else 0.5)))
        return p, "fly", u
    return land, "down", 1


def s03_elves(t):
    reset(t)
    gh_explode(t, T_HOUSE)
    lie(santa, GH.x + 0.2, GH.y, 90, ex="sad", arms=(10, 75), legs=(-12, -6))
    SL.location = SLEIGH_HOME; SL.rotation_euler = (0, 0, -math.pi / 2)
    for k, h in enumerate(DEER):
        deer_pose(h, DEER_HOME[k], (0, 0, -math.radians(DEER_FACE[k])), t, 0.0)
    # which way is Tyson facing? at whichever elf is next
    nxt = 0
    for k in range(6):
        if t < PT[k] + 0.25:
            nxt = k; break
    else:
        nxt = 5
    face = 270 if SIDE[nxt] < 0 else 90
    hits = [(PT[k], KIND[k]) for k in range(6)]
    boxer(tyson, TPOS.x, TPOS.y, face, t, hits, ex="stern" if t < PT[5] + 0.4 else "smug")
    for k, e in enumerate(ELVES):
        p, mode, u = elf_state(k, t)
        sd = SIDE[k]
        if mode == "wait":
            e.root.location = (0, -3000, -500); continue
        if mode == "run":
            e.set_face("stern")
            e.pose(p.x, p.y, 90 if sd < 0 else 270, z=p.z, armL=(70, 30), armR=(70, 30), elL=40, elR=40, lean=15, **(run_cycle(t + k, 13, 35) if u < 0.72 else {}))
            if p.z > 0:
                e._z = 1.0
        elif mode == "fly":
            e.set_face("shocked")
            e.pose(0, 0, 90 if sd < 0 else 270, armL=(20, 130), armR=(20, 130), elL=20, elR=20, legL=-30, legR=20)
            e._z = 1.0
            e.root.rotation_mode = "XYZ"
            e.root.rotation_euler = Euler((math.pi / 2 * 0.985 * ease(u) + 0.8 * math.sin(math.pi * u), 0, -math.radians(90 if sd < 0 else 270)), "XYZ")
            e.root.location = p
        else:
            if k == 5:                            # stuck in the tree like an ornament
                e.set_face("sad")
                e.pose(0, 0, 200, armL=(10, 150), armR=(10, 150), elL=10, elR=10, legL=-20, legR=20)
                e._z = 1.0; e.root.location = p; e.root.rotation_euler = (0, 0.3, math.radians(-200))
            else:
                lie(e, p.x, p.y, [30, 150, 80, 200, 300][k], ex="sad", arms=(10, 70), legs=(-40, -10))
    # the punch flashes
    last = None
    for k in range(6):
        if 0 <= t - PT[k] < 0.2:
            last = k
    impact(t, PT[last] if last is not None else -99, glove("R" if KIND[last] != "jab" else "L") if last is not None else None)
    ko_birds(t, T_HOUSE + 2.0, head_of(santa))
    # cameras
    if t < B["six"]:                              # the elves pour in from both sides
        cam((0.6, 4.4, 1.6), (0.6, 8.6, 0.8), 20)
    elif t < PT[5] + 0.3:                         # side-on fight cam that leans toward each side as it comes
        k = nxt
        sx = lerp(-1.2, 1.2, (SIDE[k] + 1) / 2) * 0.6
        cam((TPOS.x + sx, TPOS.y - 3.9, 1.35), (TPOS.x + SIDE[k] * 0.35, TPOS.y, 0.95), 28, amp=0.03 if any(0 <= t - x < 0.15 for x in PT) else 0.0, t=t)
    else:                                         # BOOM: up into the tree
        p, mode, u = elf_state(5, t)
        cam((TREE[0] + 2.5, TREE[1] - 9.0, 3.0), (TREE[0] + 1.0, TREE[1] - 1.6, max(2.0, p.z)), 26)


# ---------------------------------------------------------------- s04: whistle; reindeer bust out; up through the skylight
def sleigh_path(t):
    """display spot -> blast-off arc up through the skylight -> out over the roof heading +y"""
    tb, tsk = B["blast"], B["skylight"]
    if t < tb:
        return SLEIGH_HOME.copy(), Euler((0, 0, -math.pi / 2), "XYZ")
    u = clamp((t - tb) / (tsk + 0.6 - tb))
    p0 = SLEIGH_HOME; p1 = Vector((-0.6, 10.6, 1.2)); p2 = Vector((0.0, 10.0, RZ + 6.0))
    p = (1 - u) ** 2 * p0 + 2 * (1 - u) * u * p1 + u * u * p2
    d = 2 * (1 - u) * (p1 - p0) + 2 * u * (p2 - p1)
    hd = Vector((d.x, d.y))
    yaw = math.atan2(d.y, d.x) - math.pi / 2 if hd.length > 0.3 else math.atan2(p1.y - p0.y, p1.x - p0.x) - math.pi / 2
    pitch = math.atan2(d.z, hd.length)
    return p, Euler((pitch, 0, yaw), "XYZ")


T_SKY = B["skylight"] + 0.1


def place_team(t, fly):
    """reindeer in their harness positions in front of the sleigh"""
    WD.settle()
    M = SL.matrix_world
    for k, h in enumerate(DEER):
        p = M @ TEAM[k]
        deer_pose(h, p, SL.rotation_euler.copy(), t + k * 0.3, gait=1.0, rate=11.0, fly=fly)
        h["root"].rotation_mode = SL.rotation_mode
        h["root"].rotation_euler = SL.rotation_euler
    for k, rn in enumerate(REINS):
        a = M @ Vector(((-0.45, 0.45)[k], 1.0, 1.25)); b = M @ TEAM[k] + Vector((0, 0, 1.4 * DEER[0]["s"]))
        d = b - a
        rn.location = a; rn.rotation_mode = "QUATERNION"; rn.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(d)
        rn.scale = (1, d.length, 1)


def s04_reindeer(t):
    reset(t)
    gh_explode(t, T_HOUSE)
    for k, e in enumerate(ELVES):
        p, mode, u = elf_state(k, 99.0)
        if k == 5:
            e.set_face("sad"); e.pose(0, 0, 200, armL=(10, 150), armR=(10, 150), elL=10, elR=10, legL=-20, legR=20)
            e._z = 1.0; e.root.location = p; e.root.rotation_euler = (0, 0.3, math.radians(-200))
        else:
            lie(e, p.x, p.y, [30, 150, 80, 200, 300][k], ex="sad", arms=(10, 70), legs=(-40, -10))
    tg, tw, tb = B["getsup"], B["whistle"], B["bust"]
    # Santa: up out of the rubble, whistle, run to the sleigh, jump in
    if t < tg:
        lie(santa, GH.x + 0.2, GH.y, 90, ex="sad", arms=(10, 75), legs=(-12, -6))
    elif t < tw + 0.9:
        u = ease(clamp((t - tg) / 0.6))
        whist = t >= tw - 0.1
        santa.set_face("stern")
        santa.pose(GH.x + 0.4, GH.y - 0.4, 160, lean=lerp(60, 0, u), crouch=lerp(0.3, 0, u),
                   armR=(110, 55) if whist else (20, 20), elR=95 if whist else 30, armL=(20, 20), elL=30, head=-10 if whist else 0)
    elif t < B["jumps"] + 0.5:
        u = clamp((t - (tw + 0.9)) / (B["jumps"] - (tw + 0.9)))
        a = Vector((GH.x + 0.4, GH.y - 0.4, 0)); b = SLEIGH_HOME + Vector((0, -2.2, 0))
        p = a.lerp(b, ease(u))
        santa.set_face("hyped")
        if t < B["jumps"]:
            santa.pose(p.x, p.y, math.degrees(math.atan2(b.x - a.x, b.y - a.y)), armL=(40, 10), armR=(-30, 10), elL=40, elR=40, **run_cycle(t, 11, 30))
        else:
            k = clamp((t - B["jumps"]) / 0.5)
            q = b.lerp(SLEIGH_HOME + Vector((0, -0.2, 0)), k)
            santa.pose(q.x, q.y, 90, z=1.0 * math.sin(math.pi * k * 0.9) + 0.6 * k, armL=(10, 140), armR=(10, 140), elL=10, elR=10, legL=-40, legR=-40, knL=60, knR=60)
            santa._z = 1.0
    # sleigh + team
    p, rot = sleigh_path(t)
    SL.location = p; SL.rotation_mode = "XYZ"; SL.rotation_euler = rot
    if t >= B["jumps"] + 0.5:                     # Santa seated in the sleigh, reins up
        WD.settle(); sp = SL.matrix_world @ Vector((0, -0.4, 1.05))
        santa.set_face("hyped" if t < tb else "smug")
        santa.pose(sp.x, sp.y, 0, legL=-85, legR=-85, knL=80, knR=80, armL=(70, 10), armR=(70, 10), elL=30, elR=30)
        santa.root.rotation_mode = "XYZ"; santa.root.rotation_euler = rot
        seat_hips(santa, sp.x, sp.y, sp.z)
    # reindeer: idle -> bust the fence -> gallop to the harness -> fly
    tr = B["reindeer"]
    for pk in PICKETS:
        a = t - tb
        if a > 0:
            tl = min(a, 1.4)
            q = pk["home"] + pk["v"] * tl + Vector((0, 0, -4.9 * tl * tl))
            q.z = max(0.06, q.z); pk["o"].location = q
            sp_ = pk["spin"] * min(tl, 0.9)
            pk["o"].rotation_euler = (sp_.x, sp_.y, pk["rz"] + sp_.z)
    a = t - (tb + 0.05)                            # the sign gets launched too
    if a > 0:
        tl = min(a, 1.5)
        q = Vector((PEN[0], PEN[1] - 2.55, 1.5)) + Vector((1.2, -6.0, 5.0)) * tl + Vector((0, 0, -4.9 * tl * tl))
        q.z = max(0.4, q.z); PSIGN.location = q; PSIGN.rotation_euler = (min(tl, 1.0) * 4.0, min(tl, 1.0) * 1.5, min(tl, 1.0) * 2.5)
    if t < tb - 0.4:
        for k, h in enumerate(DEER):
            deer_pose(h, DEER_HOME[k] + Vector((0, 0, 0.15 * abs(math.sin(t * 6 + k))) if t > tr else (0, 0, 0)), (0, 0, -math.radians(DEER_FACE[k])), t, 0.0)
    elif t < tb + 2.0 and t < B["blast"]:
        WD.settle(); M = Matrix.Translation(SLEIGH_HOME) @ Euler((0, 0, -math.pi / 2)).to_matrix().to_4x4()
        for k, h in enumerate(DEER):
            u = clamp((t - (tb - 0.4)) / 2.2)
            tgt = M @ TEAM[k]
            a = DEER_HOME[k]
            path = Vector((a.x, a.y - 3.8, 0)) if u < 0.35 else None
            pp = a.lerp(Vector((a.x, a.y - 3.8, 0)), u / 0.35) if u < 0.35 else Vector((a.x, a.y - 3.8, 0)).lerp(tgt, (u - 0.35) / 0.65)
            d = (Vector((a.x, a.y - 3.8, 0)) - a) if u < 0.35 else (tgt - Vector((a.x, a.y - 3.8, 0)))
            yaw = math.atan2(d.y, d.x) - math.pi / 2 if u < 0.999 else -math.pi / 2
            deer_pose(h, pp, (0, 0, yaw), t + k * 0.3, gait=1.0 if u < 1 else 0.3, rate=12.0)
    else:
        place_team(t, fly=t >= B["blast"])
    skylight(t, T_SKY - 0.25, 0.0, 10.0)
    # cameras
    if t < tw - 0.15:                             # he gets back up (out of the rubble)
        cam((GH.x + 1.0, GH.y - 5.0, 1.4), (GH.x + 0.3, GH.y, 0.9), 26)
    elif t < tr:                                  # the whistle
        hd = head_of(santa)
        cam(tuple(hd + Vector((1.6, -2.0, 0.1))), tuple(hd), 32)
    elif t < tb + 1.4:                            # reindeer bust out of the petting zoo
        cam((PEN[0] - 3.0, PEN[1] - 10.0, 1.4), (PEN[0] - 0.5, PEN[1] - 1.5, 0.9), 24, amp=0.03 if t > tb else 0.0, t=t)
    elif t < B["blast"]:                          # Santa jumps in the sleigh
        cam((SLEIGH_HOME.x + 5.5, SLEIGH_HOME.y - 8.0, 2.4), (SLEIGH_HOME.x + 2.5, SLEIGH_HOME.y, 1.0), 22)
    elif t < T_SKY - 0.35:                        # blast-off, from the floor looking up
        cam((2.5, 4.0, 0.8), tuple(SL.location + Vector((0, 0, 1.0))), 20)
    else:                                         # up through the skylight (from the roof, glass bursting)
        cam((6.0, 2.0, RZ + 2.0), (0.0, 10.0, RZ + 1.5), 22, amp=0.04, t=t)


# ---------------------------------------------------------------- s05: across the roof. The uppercut.
def roof_sleigh(t):
    """over the roof heading +y, low; slows and settles after the uppercut"""
    t0 = B["s05"]; tu = B["massive"] + 0.55
    if t < tu:
        y = 13.0 + 4.6 * (t - t0)
        z = RZ + 1.6 + 0.15 * math.sin(t * 3)
    else:
        a = t - tu
        y = 13.0 + 4.6 * (tu - t0) + 4.6 * a * max(0.0, 1 - a / 2.0)
        z = RZ + 1.6 * max(0.0, 1 - a / 1.6) + 0.0
    return Vector((0.0, y, z))


T_UP = B["massive"] + 0.55                        # the uppercut lands
T_LEAP = B["leap"]


def tyson_roof(t):
    """out of the skylight, sprint, leap into the back of the sleigh"""
    t0 = B["s05"]
    if t < t0 + 0.6:                              # springs up out of the skylight hole
        u = (t - t0) / 0.6
        return Vector((0.0, 10.0 + 2.0 * u, RZ - 1.6 + 2.2 * math.sin(math.pi * u * 0.75) + 0.2 * u)), "up", u
    if t < T_LEAP:
        u = (t - (t0 + 0.6)) / (T_LEAP - (t0 + 0.6))
        return Vector((0.0, 12.0 + (roof_sleigh(T_LEAP).y - 3.0 - 12.0) * u, RZ)), "run", u
    if t < T_LEAP + 0.55:
        u = (t - T_LEAP) / 0.55
        sp = roof_sleigh(T_LEAP + 0.55) + Vector((0, -0.95, 0.95))
        a = Vector((0.0, roof_sleigh(T_LEAP).y - 3.0, RZ))
        return a.lerp(sp, u) + Vector((0, 0, 1.4 * math.sin(math.pi * u))), "leap", u
    step = ease(clamp((t - (T_UP - 0.45)) / 0.4))     # steps in behind the uppercut
    return roof_sleigh(t) + Vector((0, lerp(-0.95, -0.28, step), 0.95)), "in", 1


def santa_ko_path(t):
    """launched straight up out of the sleigh by the uppercut, flips, lands flat on the roof"""
    a = t - T_UP
    fl = B["cold"] - 0.05 - T_UP
    p0 = roof_sleigh(T_UP) + Vector((0, 0.35, 1.05)); p1 = Vector((1.9, roof_sleigh(T_UP).y - 2.2, RZ + 0.06))
    u = clamp(a / fl)
    return p0.lerp(p1, u) + Vector((0, 0, 4.6 * math.sin(math.pi * u))), u


def bt_roof(t):
    """bullet time through the uppercut"""
    a, b = T_UP - 0.35, T_UP + 0.55
    if t < a:
        return t
    if t < b:
        return a + (t - a) * 0.3
    return a + (b - a) * 0.3 + (t - b)


T_SACK = T_LEAP + 0.5


def sack_off(t):
    """Tyson lands in the back of the sleigh and boots the sack + presents off onto the roof"""
    a = t - T_SACK
    if a < 0:
        return
    base = roof_sleigh(T_SACK)
    tl = min(a, 1.2)
    q = base + Vector((0.9 * tl, -3.0 * tl, 1.55 + 3.0 * tl - 4.9 * tl * tl))
    q.z = max(RZ + 0.45 - 1.55, q.z) if False else q.z
    if q.z < RZ + 0.05:
        q.z = RZ + 0.05
    WD.settle()
    SACKO.parent = None
    SACKO.matrix_world = Matrix.Translation(q) @ Euler((min(tl, 0.8) * 3.0, 0, min(tl, 0.8) * 2.0)).to_matrix().to_4x4() @ Matrix.Translation(-Vector((0, -0.85, 1.55)))


def s05_roof(t):
    reset(t)
    skylight(t, T_SKY - 0.25, 0.0, 10.0)
    tt = bt_roof(t)
    sp = roof_sleigh(tt)
    SL.location = sp; SL.rotation_mode = "XYZ"; SL.rotation_euler = Euler((0.0, 0, 0), "XYZ")
    place_team(tt, fly=tt < T_UP + 1.0)
    if tt >= T_UP + 1.0:                          # team settles on the roof
        for k, h in enumerate(DEER):
            WD.settle(); p = SL.matrix_world @ TEAM[k]
            deer_pose(h, Vector((p.x, p.y, RZ)), (0, 0, 0), tt, 0.0)
    sack_off(tt)
    # Santa
    if tt < T_UP:
        WD.settle(); seat = SL.matrix_world @ Vector((0, -0.4, 1.05))
        santa.set_face("smug" if tt < T_LEAP else "scared")
        santa.pose(seat.x, seat.y, 0 if tt < T_LEAP + 0.2 else 180, legL=-85, legR=-85, knL=80, knR=80,
                   armL=(70, 10), armR=(70, 10) if tt < T_LEAP - 1.0 else (20, 120), elL=30, elR=30 if tt < T_LEAP - 1.0 else 20, head=0)
        seat_hips(santa, seat.x, seat.y, seat.z)
        if T_LEAP + 0.6 <= tt:                    # he stands up in the sleigh to face Tyson
            santa.set_face("scared")
            santa.pose(seat.x, seat.y + 0.75, 180, z=seat.z, armL=(60, 30), armR=(60, 30), elL=60, elR=60)
            santa._z = 1.0
    else:
        p, u = santa_ko_path(tt)
        if u < 1:
            santa.set_face("shocked")
            santa.pose(0, 0, 180, armL=(20, 140), armR=(20, 140), elL=10, elR=10, legL=-20, legR=20)
            santa._z = 1.0
            santa.root.location = p; santa.root.rotation_euler = Euler((-u * TAU, 0, -math.pi), "ZXY")
        else:
            lie(santa, 1.9, roof_sleigh(T_UP).y - 2.2, 180, z=RZ, ex="sad", arms=(10, 75), legs=(-10, 10))
    # Tyson
    p, mode, u = tyson_roof(tt)
    if mode == "up":
        tyson.set_face("stern"); tyson.pose(p.x, p.y, 0, z=p.z, armL=(10, 140), armR=(10, 140), elL=10, elR=10, legL=-30, legR=-30, knL=50, knR=50); tyson._z = 1.0
    elif mode == "run":
        tyson.set_face("stern"); tyson.pose(p.x, p.y, 0, z=RZ, lean=14, armL=(70, 10), armR=(70, 10), elL=100, elR=100, **run_cycle(tt, 13, 38)); tyson._z = 1.0
    elif mode == "leap":
        tyson.set_face("determined"); tyson.pose(p.x, p.y, 0, z=p.z, armL=(80, 10), armR=(80, 10), elL=110, elR=110, legL=-50, legR=20, knL=40, knR=60); tyson._z = 1.0
    else:
        boxer(tyson, p.x, p.y, 0, tt, [(T_UP, "upper")], ex="stern" if tt < T_UP + 0.6 else "smug", bounce=False, z=p.z)
        if tt > B["cold"] + 0.2:                  # hops down onto the roof next to the sleigh
            k = clamp((tt - (B["cold"] + 0.2)) / 0.5)
            q = p.lerp(Vector((-1.6, p.y - 1.5, RZ)), k)
            tyson.set_face("smug"); tyson.pose(q.x, q.y, 160, z=q.z + 0.6 * math.sin(math.pi * k), armL=(10, 40), armR=(10, 40)); tyson._z = 1.0
    impact(t, T_UP if tt >= T_UP else -99, glove("R") if tt >= T_UP else None)
    ko_birds(tt, B["cold"] + 0.15, head_of(santa) + Vector((0, 0, -0.1)))
    # cameras
    if t < B["s05"] + 0.7:                        # out of the skylight
        cam((4.0, 7.0, RZ + 1.2), (0.0, 11.0, RZ + 0.6), 22)
    elif t < T_LEAP - 0.1:                        # the chase: low tracking from the side
        cam((5.5, p.y - 2.0, RZ + 1.0), (0.0, p.y + 4.0, RZ + 1.2), 24)
    elif t < T_UP - 0.35:                         # he leaps into the sleigh
        cam((5.0, sp.y - 4.0, RZ + 2.0), (0.0, sp.y, RZ + 1.6), 24)
    elif t < T_UP + 0.9:                          # BULLET TIME: orbit the uppercut
        u = (t - (T_UP - 0.35)) / 1.25
        orbit((0.0, sp.y - 0.6, RZ + 2.4), 4.2, lerp(-20, 60, ease(u)), 0.3, 28)
    else:                                         # out cold on the roof
        q = Vector((1.9, roof_sleigh(T_UP).y - 2.2, RZ))
        cam((q.x + 3.2, q.y - 3.4, RZ + 1.8), (q.x, q.y, RZ + 0.4), 26)


# ---------------------------------------------------------------- s06: the goose counts him out; steals the sleigh
KO_SPOT = None


def s06_goose(t):
    reset(t)
    skylight(t, T_SKY - 0.25, 0.0, 10.0)
    sack_off(B["s06"])
    ks = Vector((1.9, roof_sleigh(T_UP).y - 2.2, RZ))
    lie(santa, ks.x, ks.y, 180, z=RZ, ex="sad", arms=(10, 75), legs=(-10, 10))
    ko_birds(t, B["cold"] + 0.15, head_of(santa) + Vector((0, 0, -0.1)))
    slp = roof_sleigh(T_UP + 3.0)
    tf = B["flies"]
    # sleigh: parked on the roof until the goose takes it, then up and away
    if t < tf:
        SL.location = slp; SL.rotation_mode = "XYZ"; SL.rotation_euler = Euler((0, 0, 0), "XYZ")
        WD.settle()
        for k, h in enumerate(DEER):
            p = SL.matrix_world @ TEAM[k]
            deer_pose(h, Vector((p.x, p.y, RZ)), (0, 0, 0), t + k, 0.0)
        for k, rn in enumerate(REINS):
            M = SL.matrix_world
            a = M @ Vector(((-0.45, 0.45)[k], 1.0, 1.25)); b = M @ TEAM[k] + Vector((0, 0, 1.4 * DEER[0]["s"]))
            d = b - a; rn.location = a; rn.rotation_mode = "QUATERNION"; rn.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(d); rn.scale = (1, d.length, 1)
    else:
        a = t - tf
        SL.location = slp + Vector((0.6 * a, 9.0 * a, 1.6 * a + 1.4 * a * a)); SL.rotation_mode = "XYZ"; SL.rotation_euler = Euler((math.radians(14), 0, 0), "XYZ")
        place_team(t, fly=True)
    # Tyson: on the roof, gloves on hips, watching
    tyson.set_face("smug" if t < B["steals"] else "stare")
    tyson.pose(-1.6, ks.y + 0.5, 120 if t < B["steals"] else 20, z=RZ, armL=(10, 40), armR=(10, 40), elL=90, elR=90)
    tyson._z = 1.0
    # the goose: waddles out from behind the HVAC, counts, steals the hat + the sleigh
    tw = B["waddles"]
    g0 = Vector((7.0, 31.5, RZ)); gk = Vector((ks.x + 1.8, ks.y + 1.5, RZ))
    counts = [B["eight"], B["nine"], B["ten"]]
    gs = 0.95
    if t < tw:
        park(GOOSE)
    elif t < tw + 1.1:
        u = ease((t - tw) / 1.1)
        p = g0.lerp(gk, u)
        waddle(GOOSE, t, p.x, p.y, math.degrees(math.atan2(gk.x - g0.x, gk.y - g0.y)), 1.0, gs, z=p.z)
    elif t < B["steals"]:
        honk = any(0 <= t - c < 0.35 for c in counts)
        waddle(GOOSE, t, gk.x, gk.y, 230, 0.0, gs, z=gk.z, honk=honk)
        if honk:                                  # a hop on each count
            GOOSE.location.z += 0.25 * math.sin(math.pi * min(1, max((t - c) for c in counts if t >= c) / 0.35))
            c = max(c for c in counts if t >= c)
            STR.honk(RINGS, t, c, GOOSE.matrix_world @ Vector((0, 0.6, 1.2)), (-0.8, -0.5, 0.2))
    elif t < tf:                                  # grabs Santa's hat, waddles to the sleigh, hops in
        u = clamp((t - B["steals"]) / (tf - 0.2 - B["steals"]))
        st = slp + Vector((0, -0.4, 1.0))
        p = gk.lerp(Vector((st.x, st.y, RZ)), ease(u)) + Vector((0, 0, (st.z - RZ) * clamp((u - 0.7) / 0.3) + 0.6 * math.sin(math.pi * clamp((u - 0.7) / 0.3))))
        waddle(GOOSE, t, p.x, p.y, math.degrees(math.atan2(st.x - gk.x, st.y - gk.y)), 1.0 if u < 0.7 else 0.0, gs, z=p.z)
    else:                                         # flying the sleigh, honking Jingle Bells
        WD.settle(); st = SL.matrix_world @ Vector((0, -0.4, 1.0))
        honk = (t - tf) % 0.45 < 0.22
        waddle(GOOSE, t, st.x, st.y, 0, 0.0, gs, z=st.z, honk=honk)
        GOOSE.rotation_mode = "ZXY"; GOOSE.rotation_euler = Euler((math.radians(14), 0, 0), "ZXY")
        if honk:
            STR.honk(RINGS, t, tf + ((t - tf) // 0.45) * 0.45, GOOSE.matrix_world @ Vector((0, 0.6, 1.2)), (0, 1, 0.3))
    # Santa's hat: on Santa until the goose takes it
    if t >= B["steals"] + 0.25 and t >= tw:
        WD.settle()
        SHAT.parent = None
        SHAT.matrix_world = GOOSE.matrix_world @ Matrix.Translation((0, 0.42, 1.12)) @ Matrix.Diagonal((0.55, 0.55, 0.55, 1)) @ Matrix.Translation((0, 0, -0.58 * sn))
    # cameras
    if t < tw + 1.1:                              # here comes the ref
        cam((ks.x - 3.5, ks.y - 4.5, RZ + 1.4), (ks.x + 2.5, ks.y + 2.0, RZ + 0.6), 24)
    elif t < B["done"]:                           # EIGHT. NINE. TEN. (low, goose big in the foreground)
        cam((gk.x + 2.9, gk.y - 1.6, RZ + 1.15), (ks.x + 1.5, ks.y + 0.6, RZ + 0.5), 24)
    elif t < B["steals"]:                         # Santa's done
        hd = head_of(santa)
        cam((hd.x + 1.5, hd.y - 2.4, hd.z + 1.6), tuple(hd), 30)
    elif t < tf + 0.4:                            # the goose takes the hat and the sleigh
        cam((slp.x + 3.6, slp.y - 3.4, RZ + 1.6), (slp.x + 0.6, slp.y - 0.6, RZ + 1.0), 26)
    elif t < B["merry"]:                          # up and away, honking Jingle Bells
        WD.settle(); c = SL.location
        cam((c.x + 4.5, c.y - 7.5, c.z + 1.0), (c.x, c.y + 1.0, c.z + 0.8), 26)
    else:                                         # merry christmas: Tyson on the roof, the sleigh across the moon
        WD.settle(); c = Vector(SL.location)
        cp = Vector((-3.4, ks.y - 2.6, RZ + 0.9))
        d = (c + Vector((0, 0, 1.0)) - cp).normalized()
        MOON.location = cp + d * 420.0 + Vector((0, 0, 6.0)); MOON.scale = (52.0,) * 3
        cam(tuple(cp), tuple(cp + d * 50.0 + Vector((5.0, 0, -9.0))), 24)


SHOTS = [
    ("s01_hook", 0.0, B["s02"], s01_hook, False),
    ("s02_naughty", B["s02"], B["s03"], s02_naughty, False),
    ("s03_elves", B["s03"], B["s04"], s03_elves, False),
    ("s04_reindeer", B["s04"], B["s05"], s04_reindeer, False),
    ("s05_roof", B["s05"], B["s06"], s05_roof, False),
    ("s06_goose", B["s06"], DUR, s06_goose, False),
]

if __name__ == "__main__":
    run(SHOTS, DUR)
