"""Ep20: What if Lamar Jackson had to survive Black Friday?  One long mall concourse running +y: the entrance doors at y=0
(the crowd outside), the last TV on its pedestal, then grandma, a shopping cart, a PS5 fight, a pillow display, the mall cop
on a Segway, the fountain, painted yard lines (40 / 20 / 10) and the checkout counter end zone where the goose ref works
the register.  python3 scene.py chunk|multi|times|plan ..."""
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
_R = _rnd.Random(20)
INK = smat("ink", (0.02, 0.02, 0.025), ST)
WHT = smat("white", (0.97, 0.97, 0.97), ST)
REDM = smat("xred", (0.85, 0.1, 0.12), ST)
YELM = smat("xyel", (0.98, 0.82, 0.12), ST)
PURM = smat("xpurple", (0.3, 0.12, 0.5), ST)
GOLDM = smat("xgold", (0.98, 0.78, 0.2), ST, gloss=True)
STEEL = smat("steel", (0.7, 0.72, 0.76), ST, gloss=True)
WN = bpy.context.scene.world.node_tree.nodes["Background"]
WN.inputs[0].default_value = (0.3, 0.38, 0.62, 1); WN.inputs[1].default_value = 1.0          # 5am, pre-dawn blue
bpy.ops.object.light_add(type="SUN", location=(0, 0, 60))
SUN = bpy.context.object; SUN.data.energy = 2.8; SUN.data.angle = math.radians(5); SUN.data.color = (1.0, 0.95, 0.88)
SUN.rotation_euler = (math.radians(34), 0, math.radians(-25))

HZ = 7.5                                         # ceiling height
HX = 9.0                                         # half width of the concourse
V = 5.5                                          # Lamar's top speed (m/s)
T0R = B["takes"]                                 # the run starts here


def run_y(t):
    """Lamar's distance down the concourse: one continuous sprint from the TV to the dive"""
    a = max(0.0, t - T0R); tau = 0.35
    return 9.6 + V * (a - tau * (1 - math.exp(-a / tau)))


GR_T = B["grandma"] + 0.05; GR_Y = run_y(GR_T) + 0.2
CART_T = B["cart"] + 0.08; CART_Y = run_y(CART_T)
PS_T = B["ps5"] - 0.1; PS_Y = run_y(PS_T)
MOM_T = B["trucked"]; MOM_Y = run_y(MOM_T) + 0.55
SA_T = B["arm"]; SA_Y = run_y(SA_T)                 # the stiff arm lands
YL = [(run_y(B["y40"]), "40"), (run_y(B["y20"]), "20"), (run_y(B["y10"]), "10")]
DIVE_T = B["dives"]; DIVE_Y = run_y(DIVE_T)
CTR_Y = DIVE_Y + 2.0                             # the checkout counter
LAND_T = DIVE_T + 0.85; LAND_Y = CTR_Y + 2.7
SLIDE_T = LAND_T + 0.55; SLIDE_Y = LAND_Y + 1.6
END_Y = CTR_Y + 14.0
FOUNT = Vector((-5.2, SA_Y + 2.2, 0.0))

# ---------------------------------------------------------------- the mall
MB = STR.Batch("mall")
TILE1 = smat("tile1", (0.84, 0.82, 0.78), ST); TILE2 = smat("tile2", (0.7, 0.68, 0.66), ST)
WALLM = smat("mallwall", (0.86, 0.84, 0.8), ST); CEIL = smat("ceiling", (0.72, 0.72, 0.76), ST)
GLASSF = smat("shopglass", (0.55, 0.72, 0.85), ST, gloss=True)
MB.box((400, 400, 0.2), (0, -60, -0.12), smat("lot", (0.26, 0.27, 0.3), ST))             # parking lot outside
for k in range(12):                                                                       # parking stripes
    MB.box((0.12, 5.0, 0.02), (-15 + k * 3.0, -14.0, 0.0), WHT)
for i in range(-3, 3):                                                                    # checker floor
    for j in range(0, int(END_Y / 3) + 2):
        MB.box((3.0, 3.0, 0.02), (i * 3 + 1.5, j * 3 + 1.5, 0.0), TILE1 if (i + j) % 2 else TILE2)
LEN = END_Y + 2
for sx in (-1, 1):                                                                        # storefront walls
    MB.box((0.6, LEN, HZ), (sx * (HX + 0.3), LEN / 2, HZ / 2), WALLM)
MB.box((2 * HX + 1.2, 0.6, HZ), (0, END_Y + 0.3, HZ / 2), WALLM)
MB.box((2 * HX + 1.2, LEN, 0.4), (0, LEN / 2, HZ + 0.2), CEIL)
# entrance wall with the door opening (x in -2.4..2.4), header above
MB.box((HX - 2.4 + 0.6, 0.5, HZ), (-(HX + 2.4 + 0.6) / 2, -0.25, HZ / 2), WALLM)
MB.box((HX - 2.4 + 0.6, 0.5, HZ), ((HX + 2.4 + 0.6) / 2, -0.25, HZ / 2), WALLM)
MB.box((4.8, 0.5, HZ - 3.2), (0, -0.25, 3.2 + (HZ - 3.2) / 2), WALLM)
MB.box((4.9, 0.6, 0.18), (0, -0.25, 3.15), STEEL)
for sx in (-1, 1):
    MB.box((0.16, 0.6, 3.2), (sx * 2.45, -0.25, 1.6), STEEL)
# outside: the mall front facade
FAC = smat("facade", (0.62, 0.6, 0.58), ST)
for sx in (-1, 1):
    MB.box((27.6, 0.4, 9.0), (sx * (2.4 + 13.8), -0.7, 4.5), FAC)
MB.box((4.8, 0.4, 9.0 - 3.25), (0, -0.7, 3.25 + (9.0 - 3.25) / 2), FAC)
MB.box((60, 0.5, 0.6), (0, -0.95, 9.0), smat("facadecap", (0.4, 0.4, 0.44), ST))
# shops down both sides
SHOPS = [("TOYS", (0.85, 0.2, 0.25)), ("PRETZELS", (0.95, 0.65, 0.15)), ("SHOES", (0.2, 0.45, 0.8)),
         ("GAMES", (0.45, 0.25, 0.7)), ("CANDY", (0.95, 0.4, 0.65)), ("PHONES", (0.2, 0.6, 0.45)), ("BEDDING", (0.35, 0.55, 0.85))]
BAN = smat("banner", (0.06, 0.06, 0.07), ST)
for sx in (-1, 1):
    for k in range(int(END_Y / 8.5)):
        y = 6 + k * 8.5
        if y > CTR_Y - 6:
            break
        nm, col = SHOPS[(k * 2 + (0 if sx < 0 else 3)) % 7]
        MB.box((0.15, 6.6, 3.4), (sx * (HX - 0.05), y, 1.9), GLASSF)
        MB.box((0.3, 7.0, 1.1), (sx * (HX - 0.1), y, 4.3), smat("shop" + nm, col, ST))
        STR.sign_text(nm, 0.7, (0.97, 0.97, 0.97), (sx * (HX - 0.28), y, 3.97), rz=-sx * math.pi / 2)
for k in range(int(END_Y / 12)):                                                          # BLACK FRIDAY banners hung across
    y = 14 + k * 12
    if y > CTR_Y - 4:
        break
    MB.box((7.0, 0.08, 1.2), (0, y, HZ - 1.1), BAN)
    MB.box((0.04, 0.04, 0.6), (-3.0, y, HZ - 0.2), STEEL); MB.box((0.04, 0.04, 0.6), (3.0, y, HZ - 0.2), STEEL)
MB.done().visible_shadow = False
for k in range(int(END_Y / 12)):
    y = 14 + k * 12
    if y > CTR_Y - 4:
        break
    STR.sign_text("BLACK FRIDAY", 0.62, (0.98, 0.82, 0.12), (0, y - 0.06, HZ - 1.33), rz=0)
    STR.sign_text("BLACK FRIDAY", 0.62, (0.98, 0.82, 0.12), (0, y + 0.06, HZ - 1.33), rz=math.pi)
STR.sign_text("DOORBUSTER", 0.9, (0.98, 0.82, 0.12), (0, -0.96, 6.0), rz=0)
STR.sign_text("OPENS 5AM", 0.55, (0.97, 0.97, 0.97), (0, -0.96, 5.0), rz=0)

# the doors: two glass panels that slide apart
DOORM = STR.glow("doorglass", (0.6, 0.78, 0.9), 0.3, alpha=0.18)
DOORS = []
for sx in (-1, 1):
    db = STR.Batch(f"door{sx}"); db.box((2.3, 0.08, 3.0), (0, 0, 1.5), DOORM)
    db.box((2.3, 0.1, 0.1), (0, 0, 3.0), STEEL); db.box((2.3, 0.1, 0.1), (0, 0, 0.05), STEEL)
    db.box((0.1, 0.1, 3.0), (-sx * 1.15, 0, 1.5), STEEL); db.box((0.1, 0.1, 3.0), (sx * 1.15, 0, 1.5), STEEL)
    o = db.done(); o.visible_shadow = False; DOORS.append((o, sx))


def doors(t):
    u = ease(clamp((t - B["open"]) / 0.5))
    for o, sx in DOORS:
        o.location = (sx * (1.17 + 2.35 * u), -0.3, 0.0)


# the last TV: display pedestal, price sign
TVP = Vector((0.0, 9.6, 0.0))
PB = STR.Batch("pedestal")
PB.box((1.4, 1.0, 0.9), (TVP.x, TVP.y + 0.35, 0.45), REDM); PB.box((1.5, 1.1, 0.06), (TVP.x, TVP.y + 0.35, 0.92), WHT)
PB.box((0.06, 0.06, 2.2), (TVP.x + 0.95, TVP.y + 0.42, 1.1), STEEL)
PB.box((1.3, 0.06, 0.8), (TVP.x + 0.95, TVP.y + 0.35, 2.4), YELM)
PB.done()
STR.sign_text("99% OFF", 0.32, (0.85, 0.1, 0.12), (TVP.x + 0.95, TVP.y + 0.31, 2.5), rz=0)
STR.sign_text("LAST ONE", 0.2, (0.02, 0.02, 0.025), (TVP.x + 0.95, TVP.y + 0.31, 2.18), rz=0)
TVS = STR.glow("tvscreen", (0.25, 0.55, 1.0), 1.6)
TVB = STR.Batch("tv")
TVB.box((0.82, 0.07, 0.5), (0, 0, 0), INK)
TVB.box((0.76, 0.01, 0.44), (0, -0.04, 0), TVS)                  # screen faces -y in TV local
TVB.box((0.76, 0.01, 0.44), (0, 0.04, 0), smat("tvback", (0.12, 0.12, 0.14), ST))
TV = TVB.done(); TV.visible_shadow = False
TV.rotation_mode = "XYZ"
TV_HOME = Matrix.Translation(TVP + Vector((0, 0.35, 1.2)))


def tv_on_display():
    TV.matrix_world = TV_HOME


# yard lines painted on the floor (they face back down the concourse, toward the camera chasing Lamar)
YLB = STR.Batch("yardlines")
for y, n in YL:
    YLB.box((2 * HX - 0.5, 0.2, 0.02), (0, y, 0.012), WHT)
YLB.done()
for y, n in YL:
    for x in (-4.5, 2.6):
        STR.sign_text(n, 1.1, (0.97, 0.97, 0.97), (x, y + 1.0, 0.025), rz=math.pi, rx=0)

# the checkout: one long counter across the concourse, a register on it, the purple end zone behind it
CB = STR.Batch("checkout")
CB.box((7.0, 0.9, 1.0), (0.5, CTR_Y, 0.5), smat("counter", (0.2, 0.2, 0.24), ST))
CB.box((7.1, 1.0, 0.06), (0.5, CTR_Y, 1.03), smat("countertop", (0.86, 0.86, 0.88), ST))
REG = Vector((2.6, CTR_Y, 1.06))
CB.box((0.5, 0.4, 0.14), (REG.x, REG.y + 0.1, REG.z + 0.07), INK)                       # register base
CB.box((0.06, 0.06, 0.3), (REG.x, REG.y + 0.2, REG.z + 0.29), INK)
CB.box((0.5, 0.06, 0.32), (REG.x, REG.y + 0.2, REG.z + 0.56), INK)                       # register screen (faces -y)
CB.box((0.44, 0.01, 0.26), (REG.x, REG.y + 0.165, REG.z + 0.56), smat("regscreen", (0.08, 0.2, 0.12), ST))
CB.box((0.3, 0.16, 0.02), (REG.x - 1.25, REG.y - 0.15, REG.z + 0.01), smat("scanglass", (0.1, 0.1, 0.12), ST, gloss=True))
CB.box((2 * HX - 0.6, END_Y - CTR_Y - 0.9, 0.02), (0, (CTR_Y + 0.45 + END_Y) / 2, 0.022), PURM)   # end zone
CB.box((0.06, 0.06, 2.4), (-6.0, CTR_Y, 1.2), STEEL); CB.box((0.5, 0.06, 0.5), (-6.0, CTR_Y, 2.5), WHT)
CB.done()
STR.sign_text("END ZONE", 1.3, (0.98, 0.82, 0.12), (0, CTR_Y + 5.5, 0.04), rz=0, rx=0)
STR.sign_text("RAVENS", 0.9, (0.97, 0.97, 0.97), (0, CTR_Y + 8.5, 0.04), rz=0, rx=0)
STR.sign_text("CHECKOUT", 0.9, (0.98, 0.82, 0.12), (0, END_Y - 0.05, 4.2), rz=0)
STR.sign_text("1", 0.35, (0.02, 0.02, 0.025), (-6.0, CTR_Y - 0.04, 2.38), rz=0)
REGTXT = STR.sign_text("$0.00", 0.075, (0.4, 1.0, 0.5), (REG.x, REG.y + 0.158, REG.z + 0.53), rz=0)
SCANLASER = STR.glow("laser", (1.0, 0.1, 0.1), 6.0)
LASER = STR.Batch("laser"); LASER.box((0.32, 0.01, 0.01), (0, 0, 0), SCANLASER); LASER = LASER.done(); LASER.visible_shadow = False

# the fountain
FB = STR.Batch("fountain")
STONE = smat("stone", (0.72, 0.7, 0.66), ST)
FB.cyl(2.3, 0.62, (FOUNT.x, FOUNT.y, 0.31), STONE, seg=16)
FB.cyl(2.05, 0.04, (FOUNT.x, FOUNT.y, 0.56), STR.glow("water", (0.35, 0.7, 0.95), 0.6, alpha=0.85), seg=16)
FB.cyl(0.35, 1.6, (FOUNT.x, FOUNT.y, 0.8), STONE, seg=10)
FB.cyl(0.9, 0.15, (FOUNT.x, FOUNT.y, 1.6), STONE, seg=12)
FB.ico(0.18, (FOUNT.x, FOUNT.y, 1.8), STONE)
FO = FB.done(); FO.visible_shadow = False
SPLASHM = STR.glow("splash", (0.8, 0.93, 1.0), 1.4, alpha=0.8)
SPL = []
for k in range(26):
    o = ico(f"spl{k}", 0.07, (0, -3000, -500), SPLASHM, None, 1); o.visible_shadow = False
    SPL.append((o, Vector((_R.uniform(-2.5, 2.5), _R.uniform(-2.5, 2.5), _R.uniform(3.5, 7.0)))))
SPOUT = []
for k in range(10):
    o = ico(f"spout{k}", 0.06, (0, -3000, -500), SPLASHM, None, 1); o.visible_shadow = False; SPOUT.append(o)


def fountain(t, t_hit):
    for k, o in enumerate(SPOUT):                                   # the little spout, always on
        a = ((t * 0.9 + k / 10) % 1.0)
        ang = k * TAU / 10
        o.location = (FOUNT.x + 0.6 * a * math.cos(ang), FOUNT.y + 0.6 * a * math.sin(ang), 1.95 + 0.6 * a - 1.4 * a * a)
    for o, v in SPL:
        a = t - t_hit
        if a < 0 or a > 1.4:
            o.location = (0, -3000, -500); continue
        p = FOUNT + Vector((0, 0, 0.6)) + v * a * 0.5 + Vector((0, 0, -4.9 * a * a))
        if p.z < 0.58:
            o.location = (0, -3000, -500); continue
        o.location = p; o.scale = (1.3,) * 3


# pillow display (a pile of pillows that bursts when mom lands in it)
PILE = Vector((4.6, MOM_Y + 1.6, 0.0))
PCOL = [smat(f"pil{k}", c, ST) for k, c in enumerate([(0.95, 0.95, 0.95), (0.95, 0.6, 0.7), (0.55, 0.75, 0.95), (0.98, 0.85, 0.4), (0.7, 0.9, 0.7)])]
PILLOWS = []
for k in range(34):
    lay = k // 9; i = k % 9
    home = PILE + Vector(((i % 3 - 1) * 0.75 + _R.uniform(-0.08, 0.08), (i // 3 - 1) * 0.55 + _R.uniform(-0.08, 0.08), 0.12 + lay * 0.22))
    pb = STR.Batch(f"pillow{k}"); pb.box((0.68, 0.48, 0.2), (0, 0, 0), PCOL[k % 5], rz=_R.uniform(-0.2, 0.2)); o = pb.done()
    PILLOWS.append(dict(o=o, home=home, v=Vector((_R.uniform(-3, 3), _R.uniform(-2.5, 2.5), _R.uniform(3, 6))),
                        spin=Vector((_R.uniform(-6, 6), _R.uniform(-6, 6), _R.uniform(-6, 6)))))
PSB = STR.Batch("pillowsign"); PSB.box((0.05, 0.05, 2.0), (PILE.x - 1.4, PILE.y - 1.0, 1.0), STEEL); PSB.box((1.4, 0.05, 0.5), (PILE.x - 1.4, PILE.y - 1.0, 2.1), WHT); PSB.done()
STR.sign_text("PILLOWS", 0.26, (0.3, 0.12, 0.5), (PILE.x - 1.4, PILE.y - 1.04, 2.02), rz=0)


def pillows(t, t_hit):
    for k, p in enumerate(PILLOWS):
        a = t - t_hit
        o = p["o"]
        if a < 0 or k >= 24:
            o.location = p["home"]; o.rotation_euler = (0, 0, 0)
            if a >= 0 and k >= 24:                                     # the top layers fly
                pass
            else:
                continue
        a = max(0.0, a)
        pos = p["home"] + p["v"] * a + Vector((0, 0, -9.8 * a * a / 2))
        if pos.z < 0.1:                                                # settle on the floor
            tl = (p["v"].z + math.sqrt(p["v"].z ** 2 + 2 * 9.8 * (p["home"].z - 0.1))) / 9.8
            pos = p["home"] + p["v"] * tl + Vector((0, 0, -9.8 * tl * tl / 2)); pos.z = 0.1
            o.rotation_euler = tuple(p["spin"] * tl)
            o.rotation_euler.x = 0.0; o.rotation_euler.y = 0.0
        else:
            o.rotation_euler = tuple(p["spin"] * a)
        o.location = pos


# the shopping cart
CART_P = Vector((0.05, CART_Y, 0.0))
CTB = STR.Batch("cart")
WIRE = smat("wire", (0.75, 0.77, 0.8), ST, gloss=True)
for z in (0.42, 0.95):
    CTB.box((0.62, 0.04, 0.04), (0, -0.48, z), WIRE); CTB.box((0.62, 0.04, 0.04), (0, 0.48, z), WIRE)
    CTB.box((0.04, 1.0, 0.04), (-0.31, 0, z), WIRE); CTB.box((0.04, 1.0, 0.04), (0.31, 0, z), WIRE)
for x in (-0.31, -0.1, 0.1, 0.31):
    CTB.box((0.025, 0.025, 0.55), (x, -0.48, 0.68), WIRE); CTB.box((0.025, 0.025, 0.55), (x, 0.48, 0.68), WIRE)
for y in (-0.48, -0.16, 0.16, 0.48):
    CTB.box((0.025, 0.025, 0.55), (-0.31, y, 0.68), WIRE); CTB.box((0.025, 0.025, 0.55), (0.31, y, 0.68), WIRE)
CTB.box((0.62, 1.0, 0.03), (0, 0, 0.42), WIRE)
CTB.box((0.64, 0.05, 0.05), (0, -0.62, 1.05), REDM); CTB.box((0.03, 0.17, 0.03), (-0.31, -0.55, 1.0), WIRE); CTB.box((0.03, 0.17, 0.03), (0.31, -0.55, 1.0), WIRE)
for x in (-0.27, 0.27):
    for y in (-0.42, 0.42):
        CTB.cyl(0.07, 0.04, (x, y, 0.07), INK, seg=8, rot=(0, math.pi / 2, 0)); CTB.box((0.02, 0.02, 0.33), (x, y, 0.25), WIRE)
CTB.box((0.4, 0.3, 0.3), (0.05, 0.1, 0.6), smat("cartbox", (0.85, 0.6, 0.3), ST))
CART = CTB.done(); CART.location = CART_P; CART.rotation_euler = (0, 0, math.radians(90))

# the PS5 box the two shoppers are fighting over
PSB2 = STR.Batch("ps5"); PSB2.box((0.5, 0.2, 0.62), (0, 0, 0), WHT); PSB2.box((0.5, 0.21, 0.14), (0, 0, -0.2), smat("ps5blue", (0.1, 0.25, 0.8), ST))
PS5 = PSB2.done(); PS5.visible_shadow = False
STR.sign_text("PS5", 0.14, (0.02, 0.02, 0.025), (0, -0.106, 0.12), rz=0).parent = PS5
STR.sign_text("PS5", 0.14, (0.02, 0.02, 0.025), (0, 0.106, 0.12), rz=math.pi).parent = PS5

# Segway
SEGW = STR.Batch("segway")
SEGW.box((0.55, 0.32, 0.07), (0, 0, 0.2), INK)
for sx in (-1, 1):
    SEGW.cyl(0.22, 0.09, (sx * 0.34, 0, 0.22), INK, seg=14, rot=(0, math.pi / 2, 0))
    SEGW.cyl(0.13, 0.1, (sx * 0.34, 0, 0.22), STEEL, seg=10, rot=(0, math.pi / 2, 0))
SEGW.box((0.06, 0.06, 0.95), (0, 0.12, 0.7), STEEL)
SEGW.box((0.6, 0.05, 0.05), (0, 0.12, 1.17), INK)
SEGW.box((0.16, 0.1, 0.12), (0, 0.13, 1.1), STR.glow("seglight", (1.0, 0.3, 0.2), 3.0))
SEG = SEGW.done(); SEG.rotation_mode = "XYZ"

# receipt + coupon + ref flag
RCP = STR.Batch("receipt")
for k in range(6):
    RCP.box((0.09, 0.006, 0.12), (0, 0.004 * math.sin(k), -k * 0.11), WHT, rx=0.15 * (k % 2) - 0.07)
RECEIPT = RCP.done(); RECEIPT.visible_shadow = False
CPB = STR.Batch("coupon"); CPB.box((0.26, 0.005, 0.14), (0, 0, 0), smat("coupony", (0.98, 0.9, 0.35), ST))
CPB.box((0.24, 0.006, 0.02), (0, 0, 0.045), REDM)
COUPON = CPB.done(); COUPON.visible_shadow = False
STR.sign_text("50% OFF", 0.04, (0.85, 0.1, 0.12), (0, -0.005, -0.03), rz=0).parent = COUPON
FLB = STR.Batch("flag"); FLB.ico(0.11, (0, 0, 0), YELM, sz=(1.2, 1.0, 0.6)); FLAG = FLB.done()

# ---------------------------------------------------------------- crowd: a few full shoppers up front, cheap blobs behind
SKS = [(0.95, 0.78, 0.65), (0.55, 0.37, 0.25), (0.85, 0.66, 0.5), (0.36, 0.24, 0.17), (0.92, 0.75, 0.6), (0.7, 0.5, 0.35)]
COATS = [(0.85, 0.2, 0.25), (0.2, 0.45, 0.8), (0.95, 0.65, 0.15), (0.25, 0.6, 0.4), (0.55, 0.3, 0.7), (0.9, 0.9, 0.9), (0.3, 0.3, 0.35), (0.95, 0.45, 0.6)]
HAIR = [(0.1, 0.07, 0.05), (0.55, 0.35, 0.15), (0.9, 0.75, 0.4), (0.05, 0.05, 0.05)]
FRONT = []
for k in range(10):
    g = Goof(f"shopper{k}", 1.6 + 0.2 * _R.random(), dict(jersey=COATS[k % 8], sleeves=True, pants=[(0.2, 0.25, 0.4), (0.15, 0.15, 0.18), (0.45, 0.35, 0.25)][k % 3],
             shoes=(0.9, 0.9, 0.9)), dict(skin=SKS[k % 6], hair=HAIR[k % 4], hair_style=["short", "ponytail", "afro", "bun", "buzz"][k % 5],
             female=(k % 2 == 1), build=1.0 + 0.25 * (k % 3 == 2)), faces=("hyped", "shocked", "stern", "scared"))
    FRONT.append(g)
BLOBS = []
for k in range(46):
    bb = STR.Batch(f"blob{k}")
    h = _R.uniform(1.5, 1.85); sk = smat("bsk" + str(k % 6), SKS[k % 6], ST); cm = smat("bct" + str(k % 8), COATS[(k + 3) % 8], ST)
    bb.cyl(0.07, 0.75, (-0.1, 0, 0.375), smat("bpant", (0.2, 0.22, 0.3), ST), seg=6); bb.cyl(0.07, 0.75, (0.1, 0, 0.375), smat("bpant", (0.2, 0.22, 0.3), ST), seg=6)
    bb.cyl(0.24, h - 1.1, (0, 0, 0.75 + (h - 1.1) / 2), cm, seg=8, r2=0.2)
    bb.ico(0.2, (0, 0.0, h - 0.15), sk, sz=(1.0, 0.95, 1.15)); bb.ico(0.205, (0, -0.03, h - 0.08), smat("bhair" + str(k % 4), HAIR[k % 4], ST), sz=(1.0, 0.95, 0.7))
    for sx in (-1, 1):
        bb.box((0.1, 0.1, 0.5), (sx * 0.28, 0.12, h - 0.42), cm, rx=-0.9)
    bb.box((0.14, 0.02, 0.05), (0.0, 0.19, h - 0.15), INK)
    o = bb.done(); BLOBS.append(o)
BLOB_HOME = [Vector((_R.uniform(-7.5, 7.5), -2.2 - _R.uniform(0, 8.0), 0)) for _ in BLOBS]
BLOB_SPD = [_R.uniform(3.6, 5.0) for _ in BLOBS]
BLOB_LANE = [(-1 if _R.random() < 0.5 else 1) * _R.uniform(3.0, 7.5) for _ in BLOBS]
BLOB_STOP = [_R.uniform(2.5, 8.5) for _ in BLOBS]
FRONT_HOME = [Vector((-3.6 + 0.85 * k + _R.uniform(-0.1, 0.1), -1.3 - 0.75 * (k % 2), 0)) for k in range(10)]

# ---------------------------------------------------------------- people
SKL = (0.36, 0.24, 0.16)
RAVP = (0.2, 0.08, 0.36)
lamar = Goof("lamar", 1.88, dict(jersey=RAVP, sleeves=False, trim=(0.98, 0.98, 0.98), number=8, shorts=(0.97, 0.97, 0.97), socks=RAVP, shoes=(0.05, 0.05, 0.06),
             football=True, helmet=(0.12, 0.05, 0.22), helmet_stripe=(0.98, 0.98, 0.98), facemask=(0.05, 0.05, 0.06)),
             dict(skin=SKL, hair=(0.04, 0.03, 0.03), hair_style="buzz", build=0.95), faces=("hyped", "determined", "smug", "shocked", "stare"))
ls = lamar.s
granny = Goof("granny", 1.55, dict(jersey=(0.75, 0.55, 0.7), sleeves=True, trim=(0.95, 0.95, 0.95), pants=(0.4, 0.38, 0.5), shoes=(0.9, 0.9, 0.9)),
              dict(skin=(0.95, 0.82, 0.72), hair=(0.92, 0.92, 0.95), hair_style="bun", glasses=True, female=True, build=1.05),
              faces=("stern", "shocked", "sad", "scared"))
gamerA = Goof("gamerA", 1.75, dict(jersey=(0.3, 0.32, 0.36), sleeves=True, pants=(0.15, 0.2, 0.35), shoes=(0.9, 0.9, 0.9)),
              dict(skin=(0.92, 0.75, 0.6), hair=(0.55, 0.35, 0.15), hair_style="short", build=1.25), faces=("stern", "shocked"))
gamerB = Goof("gamerB", 1.72, dict(jersey=(0.85, 0.2, 0.25), sleeves=True, pants=(0.2, 0.2, 0.22), shoes=(0.05, 0.05, 0.06)),
              dict(skin=(0.55, 0.37, 0.25), hair=(0.05, 0.05, 0.05), hair_style="afro", build=1.0), faces=("stern", "shocked"))
mom = Goof("mom", 1.68, dict(jersey=(0.95, 0.45, 0.6), sleeves=True, pants=(0.2, 0.25, 0.4), shoes=(0.95, 0.95, 0.95)),
           dict(skin=(0.93, 0.78, 0.66), hair=(0.9, 0.75, 0.4), hair_style="ponytail", female=True), faces=("stern", "shocked", "scared", "sad"))
cop = Goof("cop", 1.8, dict(jersey=(0.15, 0.2, 0.38), sleeves=True, trim=(0.98, 0.82, 0.12), pants=(0.12, 0.14, 0.25), shoes=(0.05, 0.05, 0.06)),
           dict(skin=(0.95, 0.8, 0.7), hair=(0.4, 0.28, 0.15), hair_style="short", build=1.35, beard=(0.4, 0.28, 0.15), beard_style="goatee",
                visor=(0.12, 0.14, 0.25), shades=True), faces=("stern", "shocked", "sad", "hyped"))
box("badge", (0.06 * cop.s, 0.01, 0.07 * cop.s), (-0.11 * cop.s, cop.fy * 0 + 0.205 * cop.s * 1.35 * 0.7, 0.38 * cop.s), GOLDM, cop.torso)
PEOPLE = [lamar, granny, gamerA, gamerB, mom, cop, *FRONT]
REFT = goose_template("ref_tpl", ref=True)
GOOSE = hero_goose(REFT, "ref_goose")
RINGS = STR.honk_rings("honk", 3)

# impact flash (from ep19)
POWM = STR.glow("pow", (1.0, 0.95, 0.6), 5.0, alpha=0.85)
POW = ico("powburst", 0.25, (0, -3000, -500), POWM, None, 1); POW.visible_shadow = False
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


# ---------------------------------------------------------------- helpers
def park(*os_):
    for o in os_:
        o.location = (0, -3000, -500)


def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0)
    for o in BLOBS:
        o.location = (0, -3000, -500)
    park(GOOSE, SEG, RECEIPT, COUPON, FLAG, LASER)
    for r in RINGS:
        r.scale = (0, 0, 0)
    impact(t, -99, None)
    doors(t)
    tv_on_display()
    fountain(t, 1e9); pillows(t, 1e9)
    PS5.location = (0, -3000, -500)
    REGTXT.data.body = "$0.00"


def cam(pos, tgt, lens, amp=0.0, t=0.0):
    p, q = Vector(pos), Vector(tgt)
    if amp > 0:
        p += Vector((math.sin(t * 17.1), math.sin(t * 13.3 + 1.0), math.sin(t * 19.7 + 2.0))) * amp
        q += Vector((math.sin(t * 11.3 + 0.5), math.sin(t * 15.9 + 1.5), math.sin(t * 9.7 + 2.5))) * amp * 1.5
    look(tuple(p), tuple(q), lens)


def head_of(g):
    WD.settle()
    return g.neck.matrix_world.translation + Vector((0, 0, 0.3 * g.s))


def floor_snap(g, z=0.0):
    WD.settle()
    lo = min((ob.matrix_world @ Vector(c)).z for ob in g.root.children_recursive if ob.type == "MESH" for c in ob.bound_box)
    g.root.location.z += z - lo
    WD.settle()


def lie(g, x, y, face, z=0.0, ex="sad", arms=(10, 70), legs=(0, 0)):
    """flat on the back, head toward -face"""
    g.set_face(ex)
    g.pose(0, 0, 0, armL=arms, armR=arms, elL=10, elR=10, legL=legs[0], legR=legs[1], knL=10, knR=10)
    g._z = 1.0
    r = g.root
    r.rotation_mode = "XYZ"
    r.rotation_euler = Euler((math.pi / 2 * 0.985, 0, -math.radians(face)), "XYZ")
    r.location = (x, y, 0)
    floor_snap(g, z)


def tip_back(g, face, u, loc, ex="shocked", arms=(20, 120), legs=(-35, -15)):
    """mid-air, tipping over backwards: u 0 upright -> 1 flat on the back (head toward -face)"""
    g.set_face(ex)
    g.pose(0, 0, 0, armL=arms, armR=arms, elL=20, elR=20, legL=legs[0], legR=legs[1], knL=20, knR=20)
    g._z = 1.0
    g.root.rotation_mode = "XYZ"
    g.root.rotation_euler = Euler((math.pi / 2 * 0.985 * u, 0, -math.radians(face)), "XYZ")
    g.root.location = loc


def heading(dx, dy):
    return math.degrees(math.atan2(dx, dy))


# ---------------------------------------------------------------- Lamar: where he is and what he's doing at any t
def lamar_xy(t):
    """the route after he takes off with the TV"""
    y = run_y(t)
    x = -1.25 * (1 - ease(clamp((y - 11.0) / 3.0)))          # round the TV display, then back to the middle
    # juke: fake right, cut hard left around grandma, drift back
    a = t - (GR_T - 0.45)
    if 0 <= a < 1.6:
        x = 0.55 * math.sin(math.pi * clamp(a / 0.35)) * (a < 0.35) - 1.35 * math.sin(math.pi * clamp((a - 0.3) / 1.3))
    # spin: slide left of the fight
    a = t - (PS_T - 0.7)
    if 0 <= a < 1.6:
        x = -0.75 * math.sin(math.pi * clamp(a / 1.6))
    # set up the stiff arm: line up just left of the cop
    a = t - (SA_T - 1.4)
    if 0 <= a < 2.6:
        x = 0.35 * math.sin(math.pi * clamp(a / 2.6))
    return x, y


def tuck_tv(g=None):
    """the TV tucked under the right arm like a football, long side forward"""
    g = g or lamar
    WD.settle()
    T = g.torso.matrix_world
    TV.matrix_world = T @ Matrix.Translation((0.255 * ls, 0.06 * ls, 0.29 * ls)) @ Euler((0, 0, math.radians(90)), "XYZ").to_matrix().to_4x4() @ Matrix.Diagonal((0.85, 0.85, 0.85, 1))


TUCK = dict(armR=(22, 44), elR=96)


def lamar_run(t, x, y, face, ex="determined", lean=14, rate=15.0, amp=40, z=0.0, armL=None, elL=None, twist=0.0, tv=True):
    rc = run_cycle(t, rate, amp)
    s = math.sin(t * rate)
    lamar.set_face(ex)
    kw = dict(armL=armL if armL else (-40 * s, 12), elL=elL if elL is not None else 85, **TUCK)
    lamar.pose(x, y, face, z=z + 0.05 * abs(math.cos(t * rate)), lean=lean, **rc, **kw)
    lamar.torso.rotation_euler.z = math.radians(twist)
    lamar._z = 1.0 if z > 0 else 0.0
    WD.settle()
    if tv:
        tuck_tv()


def lamar_route(t):
    """Lamar from 'takes off' to the dive. Returns his position"""
    x, y = lamar_xy(t)
    x2, y2 = lamar_xy(t + 0.05)
    face = heading(x2 - x, y2 - y) if t > T0R + 0.05 else 0.0
    ex = "determined"
    if abs(t - GR_T) < 0.5 or abs(t - PS_T) < 0.6:
        ex = "smug"
    # hurdle the cart
    a = t - (CART_T - 0.42)
    if 0 <= a < 0.84:
        u = a / 0.84
        lamar.set_face("hyped")
        lamar.pose(x, y, face, z=1.05 * math.sin(math.pi * u), lean=22, legL=lerp(85, 60, u), legR=lerp(-60, -40, u), knL=lerp(5, 30, u), knR=lerp(80, 60, u),
                   armL=(lerp(60, 20, u), 35), elL=30, **TUCK)
        lamar._z = 1.0
        WD.settle(); tuck_tv()
        return Vector((x, y, 0))
    # the spin move: a full 360 while he slides past
    a = t - (PS_T - 0.25)
    if 0 <= a < 0.55:
        spin = 360 * ease(a / 0.55)
        lamar_run(t, x, y, face - spin, ex="smug", lean=6, rate=18)
        return Vector((x, y, 0))
    # trucking mom: shoulder down
    a = t - (MOM_T - 0.3)
    if 0 <= a < 0.6:
        lamar_run(t, x, y, face, ex="stare", lean=lerp(14, 30, math.sin(math.pi * a / 0.6)), rate=15)
        return Vector((x, y, 0))
    # the stiff arm: left arm locks straight out at the cop's face
    a = t - (SA_T - 0.45)
    if 0 <= a < 1.1:
        k = clamp(a / 0.4) if a < 0.75 else 1 - clamp((a - 0.75) / 0.35)
        lamar_run(t, x, y, face, ex="stare", lean=10, armL=(lerp(-20, 78, ease(k)), lerp(12, 38, k)), elL=lerp(85, 0, ease(k)), twist=lerp(0, 22, k))
        return Vector((x, y, 0))
    lamar_run(t, x, y, face, ex=ex)
    return Vector((x, y, 0))


def lamar_dive(t):
    """from the dive: up and over the counter, belly-slide into the end zone, pop up"""
    a = t - DIVE_T
    if t < LAND_T:                                # airborne superman
        u = clamp(a / (LAND_T - DIVE_T))
        y = lerp(DIVE_Y, LAND_Y, u)
        z = 0.95 + 1.05 * math.sin(math.pi * u) - 0.65 * u      # hip height: clears the counter by ~0.6 m
        pitch = -lerp(20, 82, ease(clamp(u * 1.6)))
        lamar.set_face("hyped")
        lamar.pose(0, 0, 0, armL=(170, 8), elL=10, legL=-12, legR=-22, knL=12, knR=25, **TUCK)
        lamar._z = 1.0
        lamar.root.rotation_mode = "XYZ"
        lamar.root.rotation_euler = Euler((math.radians(pitch), 0, 0), "XYZ")
        lamar.root.location = (0.0, y, 0.0)
        WD.settle()
        lamar.root.location += Vector((0.0, y, z)) - lamar.hips.matrix_world.translation     # pivot on the hips
        WD.settle(); tuck_tv()
        return Vector((0.0, y, z))
    if t < SLIDE_T:                               # belly slide
        u = ease(clamp((t - LAND_T) / (SLIDE_T - LAND_T)))
        y = lerp(LAND_Y, SLIDE_Y, u)
        lamar.set_face("hyped")
        lamar.pose(0, 0, 0, armL=(170, 8), elL=10, legL=-8, legR=-14, knL=10, knR=20, **TUCK)
        lamar._z = 1.0
        lamar.root.rotation_mode = "XYZ"; lamar.root.rotation_euler = Euler((math.radians(-82), 0, 0), "XYZ")
        lamar.root.location = (0.0, y, 0)
        floor_snap(lamar, 0.0); tuck_tv()
        return Vector((0.0, y, 0))
    tu = B["touchdown"]; tsp = B["spikes"]
    if t < tu - 0.1:                              # pops up
        u = ease(clamp((t - SLIDE_T) / max(0.2, tu - 0.1 - SLIDE_T)))
        lamar.set_face("hyped")
        lamar.pose(0, SLIDE_Y + 0.3 * u, 0, crouch=lerp(0.35, 0.0, u), lean=lerp(60, 5, u), legL=lerp(60, 0, u), legR=lerp(-10, 0, u), knL=lerp(100, 5, u), knR=lerp(90, 5, u),
                   armL=(lerp(60, 10, u), 20), elL=30, **TUCK)
        WD.settle(); tuck_tv()
        return Vector((0.0, SLIDE_Y, 0))
    # touchdown: TV held up overhead with both hands, then the receipt spike with the left
    p = Vector((0.0, SLIDE_Y + 0.3, 0))
    lamar.set_face("hyped")
    if t < tsp - 0.55:
        hop = 0.25 * abs(math.sin((t - tu) * 7))
        lamar.pose(p.x, p.y, 180, z=hop, armL=(0, 165), armR=(0, 165), elL=10, elR=10, lean=-6, head=-12)
        lamar._z = 1.0
        WD.settle()
        hl, hr = lamar.hand_world("L"), lamar.hand_world("R")
        c = (hl + hr) / 2 + Vector((0, 0, 0.2))
        TV.matrix_world = Matrix.Translation(c) @ Euler((0, 0, math.pi), "XYZ").to_matrix().to_4x4() @ Matrix.Diagonal((0.62, 0.62, 0.62, 1))
        return p
    # spike: TV back under the arm, receipt up in the left hand then slammed down
    a = t - tsp
    if a < 0:
        k = ease(clamp((a + 0.55) / 0.4))
        lamar.pose(p.x, p.y, 180, armL=(lerp(10, 0, k), lerp(20, 160, k)), elL=lerp(30, 10, k), lean=lerp(0, -8, k), **TUCK)
    else:
        k = clamp(a / 0.12)
        lamar.pose(p.x, p.y, 180, armL=(lerp(0, 60, k), lerp(160, 20, k)), elL=lerp(10, 20, k), lean=lerp(-8, 24, k), crouch=0.08 * k, **TUCK)
    WD.settle(); tuck_tv()
    hd = lamar.hand_world("L")
    if a < 0.1:
        RECEIPT.location = hd + Vector((0, 0, 0.02)); RECEIPT.rotation_euler = (0, 0, math.pi)
    else:
        b = a - 0.1
        z = max(0.0, 0.6 - 7.0 * b) if b < 0.1 else 0.18 * abs(math.sin((b - 0.1) * 9)) * math.exp(-(b - 0.1) * 3)
        RECEIPT.location = (hd.x + 0.2 * min(b, 0.3), hd.y - 0.4 * min(b, 0.3), z + 0.02); RECEIPT.rotation_euler = (math.radians(80), 0, math.pi)
    return p


# ---------------------------------------------------------------- the crowd
def crowd(t, mode):
    """mode: 'wait' pressed against the doors, 'rush' stampeding in after the doors open"""
    t_open = B["open"] + 0.25
    for k, o in enumerate(BLOBS):
        h = BLOB_HOME[k]
        if mode == "wait" or t < t_open:
            o.location = h + Vector((0.05 * math.sin(t * 5 + k), 0, 0.04 * abs(math.sin(t * 6 + k)))); o.rotation_euler = (0, 0, math.radians(6 * math.sin(t * 2 + k)))
            continue
        a = t - t_open - 0.05 * (-h.y)
        if a < 0:
            o.location = h; o.rotation_euler = (0, 0, 0); continue
        # funnel through the 4.8 m door gap, then fan out down the concourse
        y = min(h.y + BLOB_SPD[k] * a, BLOB_STOP[k])
        if y < 0.6:
            x = h.x * clamp((-y) / 4.0) + clamp(1 - (-y) / 4.0) * max(-1.9, min(1.9, h.x))
        else:
            x = lerp(max(-1.9, min(1.9, h.x)), BLOB_LANE[k], ease(clamp((y - 0.6) / (BLOB_STOP[k] - 0.6 + 1e-3))))
        if y >= BLOB_STOP[k]:                     # pulled up: jostling on the spot
            o.location = (x, y, 0.05 * abs(math.sin(t * 8 + k))); o.rotation_euler = (0, math.radians(5 * math.sin(t * 7 + k)), math.radians(15 * math.sin(t * 1.3 + k)))
            continue
        o.location = (x, y, 0.08 * abs(math.sin(t * 13 + k)))
        o.rotation_euler = (math.radians(-12), math.radians(6 * math.sin(t * 13 + k)), 0)
    for k, g in enumerate(FRONT):
        h = FRONT_HOME[k]
        if mode == "wait" or t < t_open:
            g.set_face("hyped" if k % 3 else "stern")
            g.pose(h.x, h.y, 0, armL=(70, 20 + 6 * math.sin(t * 4 + k)), armR=(70, 20), elL=30, elR=30, lean=6, head=4 * math.sin(t * 3 + k))
            continue
        a = t - t_open - 0.12 * (k % 3)
        if a < 0:
            g.set_face("hyped"); g.pose(h.x, h.y, 0, armL=(70, 20), armR=(70, 20), elL=30, elR=30, lean=6); continue
        ang = math.radians((-178 + 7 * (k // 2)) if k % 2 == 0 else (-2 - 7 * (k // 2)))   # two clusters, either side of the pedestal
        rr = 3.1 + 0.45 * (k % 3)
        dst = Vector((TVP.x + rr * math.cos(ang), TVP.y + 0.35 + rr * math.sin(ang), 0))
        src = Vector((h.x * 0.45, 0.6, 0))
        if h.y + 4.0 * a < 0.6:
            g.set_face("hyped"); g.pose(h.x * 0.45, h.y + 4.0 * a, 0, lean=16, armL=(40, 40), armR=(40, 40), elL=20, elR=20, **run_cycle(t + k, 13, 36)); continue
        a2 = a - (0.6 - h.y) / 4.0
        L_ = (dst - src).length
        u = clamp(4.0 * a2 / L_)
        q = src.lerp(dst, u)
        tgt = TVP + Vector((0, 0.35, 0))
        if u < 1:
            g.set_face("hyped" if k % 2 else "stern")
            g.pose(q.x, q.y, heading(dst.x - src.x, dst.y - src.y), lean=16, armL=(40, 40), armR=(40, 40), elL=20, elR=20, **run_cycle(t + k, 13, 36))
        else:                                    # too late: reaching for the TV, then shocked
            g.set_face("shocked" if t > B["grabs"] + 0.4 else "stern")
            g.pose(q.x, q.y, heading(tgt.x - q.x, tgt.y - q.y), lean=10, armL=(85, 15 + 8 * math.sin(t * 6 + k)), armR=(85, 15), elL=10, elR=10)


def chasers(t, lead_y, n=18, gap=6.0):
    """part of the stampede still chasing Lamar down the concourse"""
    for k, o in enumerate(BLOBS[:n]):
        y = lead_y - gap - (k % 6) * 1.1 - (k // 6) * 1.6
        x = BLOB_LANE[k] * 0.4
        o.location = (x, y, 0.08 * abs(math.sin(t * 13 + k)))
        o.rotation_euler = (math.radians(-12), math.radians(6 * math.sin(t * 13 + k)), 0)


# ---------------------------------------------------------------- s01: the last TV, the crowd at the doors
def s01_hook(t):
    reset(t)
    crowd(t, "wait")
    lamar.set_face("determined")
    lamar.pose(LX0, -1.15, 0, crouch=0.12, lean=24, legL=-30, legR=20, knL=40, knR=30, armL=(30, 20), armR=(30, 20), elL=60, elR=60, head=-10)
    if t < B["tv"] - 0.2:                         # the empty mall, before dawn
        u = ease(t / (B["tv"] - 0.2))
        cam(vlerp((6.5, 34.0, 3.6), (3.0, 20.0, 2.6), u), (0.0, 9.0, 1.4), 22)
    elif t < B["shoppers"] - 0.1:                 # ONE TV LEFT. 99% OFF
        u = ease(clamp((t - B["tv"]) / 3.2))
        cam(vlerp((-2.2, 5.0, 1.6), (-1.2, 6.6, 1.55), u), (0.35, 9.9, 1.55), 30)
    else:                                         # 500 shoppers pressed on the glass
        u = ease(clamp((t - B["shoppers"]) / (B["s02"] - B["shoppers"])))
        cam(vlerp((-0.2, 4.0, 1.5), (-0.5, 2.6, 1.4), u), (LX0, -1.6, 1.2), 24)


# ---------------------------------------------------------------- s02: doors open, the stampede, he grabs the TV
T_GRAB = B["grabs"]
LX0 = -0.75                                      # Lamar's spot at the doors (clear of the centre mullion)
SIDE_X = -1.25                                   # he side-steps here after the tuck, so the run goes round the display
GRAB_P = Vector((0.0, TVP.y - 0.35, 0))


def s02_doors(t):
    reset(t)
    crowd(t, "rush")
    to = B["open"] + 0.15
    # Lamar: explodes out of his stance, sprints to the TV, grabs it, tucks it, looks around, goes
    if t < to:
        lamar.set_face("determined")
        lamar.pose(LX0, -1.15, 0, crouch=0.12, lean=24, legL=-30, legR=20, knL=40, knR=30, armL=(30, 20), armR=(30, 20), elL=60, elR=60, head=-10)
    elif t < T_GRAB - 0.35:
        u = clamp((t - to) / (T_GRAB - 0.35 - to))
        y = lerp(-1.15, GRAB_P.y, 1 - (1 - u) ** 1.6)
        lamar.set_face("determined")
        s = math.sin(t * 16)
        lamar.pose(LX0 * (1 - ease(clamp(u * 2))), y, 0, z=0.05 * abs(math.cos(t * 16)), lean=lerp(22, 12, u), armL=(-45 * s, 12), armR=(45 * s, 12), elL=85, elR=85, **run_cycle(t, 16, 42))
    elif t < T_GRAB + 0.15:                       # reach with both hands
        u = ease(clamp((t - (T_GRAB - 0.35)) / 0.5))
        lamar.set_face("hyped")
        lamar.pose(0.0, GRAB_P.y, 0, lean=lerp(12, 22, u), armL=(lerp(20, 72, u), 12), armR=(lerp(20, 72, u), 12), elL=lerp(60, 18, u), elR=lerp(60, 18, u))
    elif t < B["tucks"]:                          # lifts it off the stand, holds it up to look at it
        u = ease(clamp((t - (T_GRAB + 0.15)) / 0.6))
        lamar.set_face("hyped")
        lamar.pose(0.0, GRAB_P.y - 0.15 * u, 0, lean=lerp(22, 2, u), armL=(lerp(72, 62, u), 12), armR=(lerp(72, 62, u), 12), elL=lerp(18, 40, u), elR=lerp(18, 40, u), head=-6 * u)
    elif t < T0R:                                 # tucks it, side-steps clear of the display, checks over his shoulder
        u = ease(clamp((t - B["tucks"]) / 0.35))
        lamar.set_face("smug")
        look_back = clamp((t - (B["tucks"] + 0.5)) / 0.3) * (1 - clamp((t - (T0R - 0.25)) / 0.25))
        lamar.pose(SIDE_X * ease(clamp((t - B["tucks"] - 0.2) / 0.6)), GRAB_P.y - 0.15, lerp(0, -40, look_back), lean=lerp(2, 10, u), armL=(lerp(62, 20, u), 15), elL=lerp(40, 60, u), armR=(lerp(62, 18, u), lerp(12, 34, u)), elR=88)
        WD.settle(); tuck_tv()
    else:
        p = lamar_route(t)
    if T_GRAB + 0.15 > t >= T_GRAB - 0.35 + 0.35:   # hands on it
        WD.settle(); hl, hr = lamar.hand_world("L"), lamar.hand_world("R")
        c = (hl + hr) / 2
        TV.matrix_world = Matrix.Translation(Vector((c.x, max(c.y + 0.12, TVP.y + 0.0), max(c.z, 1.2)))) @ Matrix.Diagonal((0.62, 0.62, 0.62, 1)) @ Matrix.Diagonal((1 / 0.62, 1, 1, 1)) if False else TV_HOME
    elif T_GRAB + 0.15 <= t < B["tucks"]:
        WD.settle(); hl, hr = lamar.hand_world("L"), lamar.hand_world("R")
        c = (hl + hr) / 2 + Vector((0, 0.05, 0.0))
        k = clamp((t - (T_GRAB + 0.15)) / 0.15)
        TV.matrix_world = Matrix.Translation(TV_HOME.translation.lerp(c, k))
    # cameras
    if t < B["open"] + 0.6:                       # doors slide open
        cam((0.6, 7.5, 1.5), (0.0, -1.0, 1.5), 24)
    elif t < B["stampede"] - 0.2:                 # here they come (low, wide)
        cam((3.6, 6.5, 0.6), (-0.5, -1.5, 1.4), 18)
    elif t < T_GRAB - 0.9:                        # STAMPEDE: high, looking back at the door
        u = ease(clamp((t - (B["stampede"] - 0.2)) / 2.2))
        cam(vlerp((6.0, 13.5, 5.2), (5.0, 12.5, 4.6), u), (0.0, 2.0, 0.8), 20, amp=0.03, t=t)
    elif t < B["tucks"]:                          # grabs the last TV (from behind the display, the mob arriving behind him)
        cam((-0.7, 12.2, 1.75), (0.0, 9.1, 1.35), 26)
    elif t < T0R:                                 # tucks it like a football (TV side, from above the mob)
        cam((1.3, 11.4, 1.7), (-0.7, 9.0, 1.15), 28)
    else:                                         # takes off (camera leads him)
        WD.settle(); r = lamar.root.location
        cam((r.x + 1.8, r.y + 5.0, 1.5), (r.x, r.y, 1.1), 22)


# ---------------------------------------------------------------- s03: juke, hurdle, spin, truck
def granny_act(t):
    a = t - GR_T
    gp = Vector((0.25, GR_Y, 0))
    if a < -0.6:
        granny.set_face("stern")
        granny.pose(gp.x, gp.y, 180, armL=(20, 10), armR=(20, 10), elL=40, elR=40)
    elif a < -0.05:                               # lunges at him
        u = ease(clamp((a + 0.6) / 0.5))
        granny.set_face("stern")
        granny.pose(gp.x + 0.25 * u, gp.y - 0.2 * u, 180 - 20 * u, lean=lerp(0, 28, u), armL=(lerp(20, 80, u), 25), armR=(lerp(20, 80, u), 5), elL=20, elR=20, legL=25 * u, legR=-10 * u)
    elif a < 0.55:                                # grabs air, spins around and goes over backwards
        u = clamp(a / 0.6)
        tip_back(granny, 180 + 270 * ease(u), u ** 1.5, Vector((gp.x + 0.45 * u, gp.y - 0.2 + 0.15 * u, 0)), ex="shocked", arms=(30, 110), legs=(-25, 5))
        floor_snap(granny)
    else:
        lie(granny, gp.x + 0.45, gp.y - 0.05, 90, ex="sad", arms=(15, 80), legs=(-20, 10))      # 180 + 270 = facing 90


def gamers_act(t):
    a = t - PS_T
    c = Vector((1.05, PS_Y + 0.3, 0))
    tug = 0.12 * math.sin(t * 9)
    if a < -0.35:
        for g, sd in ((gamerA, -1), (gamerB, 1)):
            g.set_face("stern")
            g.pose(c.x + sd * 0.62 + tug, c.y, 90 if sd < 0 else 270, lean=-14, armL=(78, -8), armR=(78, 8), elL=10, elR=10, legL=25, legR=-10)
        PS5.location = (c.x + tug, c.y, 1.2); PS5.rotation_euler = (0, 0, math.radians(90))
    else:                                         # gamerB lets go to lunge at Lamar, gamerA falls backward with the box
        u = clamp((a + 0.35) / 0.4)
        gamerB.set_face("shocked")
        gamerB.pose(c.x + 0.62 - 0.6 * ease(u), c.y - 0.25 * ease(u), lerp(270, 245, u), lean=lerp(-14, 30, u), armL=(lerp(78, 85, u), 20), armR=(lerp(78, 85, u), 10), elL=10, elR=10, legL=30 * u, legR=-15 * u)
        v = clamp((a + 0.35) / 0.9)
        if v < 1:
            tip_back(gamerA, 90, ease(v), Vector((c.x - 0.62 - 0.9 * v, c.y, 0)), ex="shocked", arms=(70, 40), legs=(-30, 10))
            floor_snap(gamerA)
            WD.settle(); hl, hr = gamerA.hand_world("L"), gamerA.hand_world("R")
            PS5.location = (hl + hr) / 2 + Vector((0, 0, 0.1)); PS5.rotation_euler = (math.radians(70 * v), 0, math.radians(90))
        else:
            lie(gamerA, c.x - 1.52, c.y, 90, ex="sad", arms=(80, 30), legs=(-25, 10))
            PS5.location = (c.x - 1.52 + 0.15, c.y, 0.68); PS5.rotation_euler = (math.radians(90), 0, math.radians(90))


MOM_LAND = PILE + Vector((0.0, 0.0, 0.0))


def mom_act(t):
    a = t - MOM_T
    mp = Vector((0.05, MOM_Y, 0))
    if a < -0.25:
        mom.set_face("stern")
        mom.pose(mp.x, mp.y, 160 + 10 * math.sin(t * 2), armL=(15, 15), armR=(40, 20), elL=30, elR=70, head=-6)   # on her phone
        pillows(t, 1e9)
    elif a < 0:
        mom.set_face("shocked")
        mom.pose(mp.x, mp.y, 180, armL=(30, 60), armR=(30, 60), elL=20, elR=20, lean=-10)
        pillows(t, 1e9)
    else:
        fl = B["pillows"] - MOM_T - 0.15
        u = clamp(a / fl)
        if u < 1:
            p = mp.lerp(MOM_LAND, ease(u)) + Vector((0, 0, 2.0 * math.sin(math.pi * u) + 0.5 * (1 - u) + 0.65 * u))
            tip_back(mom, 270, ease(u), p, ex="shocked", arms=(20, 130), legs=(-40, 0))
        else:
            lie(mom, MOM_LAND.x, MOM_LAND.y, 270, z=0.42, ex="sad", arms=(15, 100), legs=(-30, 10))
        pillows(t, MOM_T + fl)


def s03_juke(t):
    reset(t)
    p = lamar_route(t)
    granny_act(t)
    gamers_act(t)
    mom_act(t)
    if t < MOM_T + 0.45:
        chasers(t, p.y)
    impact(t, MOM_T, p + Vector((0.0, 0.45, 1.25)) if abs(t - MOM_T) < 0.2 else None)
    gy = GR_T; cy = CART_T; py = PS_T
    if t < gy + 0.65:                             # the juke: three-quarter, grandma and Lamar side by side
        cam((-4.0, GR_Y + 2.2, 1.4), (0.0, GR_Y - 0.5, 0.9), 26)
    elif t < cy + 0.6:                            # the hurdle: side-on, the cart in the middle
        cam((-5.2, CART_Y + 0.2, 1.1), (0.0, CART_Y, 1.0), 26)
    elif t < py + 0.55:                           # the PS5 fight: high three-quarter so you see him spin past
        cam((-3.4, PS_Y + 3.6, 2.3), (0.2, PS_Y, 0.9), 26)
    elif t < MOM_T - 0.55:                        # running at us, the stampede still on his heels
        cam((p.x + 1.4, p.y + 5.0, 0.9), (p.x, p.y - 1.5, 1.2), 24)
    elif t < MOM_T + 0.45:                        # mom on her phone, here he comes
        cam((-3.4, MOM_Y + 2.0, 1.4), (0.2, MOM_Y - 0.5, 1.1), 26, amp=0.04 if t > MOM_T else 0.0, t=t)
    else:                                         # into the pillows
        cam((MOM_LAND.x - 3.0, MOM_LAND.y - 3.8, 2.6), (MOM_LAND.x - 0.2, MOM_LAND.y, 0.6), 26)


# ---------------------------------------------------------------- s04: the mall cop on the Segway; stiff arm; the fountain
SEG_V = 4.2


def cop_in_fountain():
    lie(cop, FOUNT.x + 0.2, FOUNT.y - 0.2, 110, z=0.6, ex="sad", arms=(15, 100), legs=(-55, -30))


def cop_act(t):
    """the cop rides south at the Segway's top speed; the stiff arm sends him into the fountain"""
    lx, ly = lamar_xy(SA_T)
    hit = Vector((lx - 0.8, ly + 0.85, 0))      # where the cop's feet are when Lamar's hand lands
    if t < SA_T:
        y = hit.y + SEG_V * (SA_T - t)
        wob = math.radians(4 * math.sin(t * 5))
        SEG.location = (hit.x, y, 0); SEG.rotation_euler = Euler((math.radians(-8), wob * 0.3, math.pi), "XYZ")
        cop.set_face("stern" if t < SA_T - 0.6 else "shocked")
        cop.pose(hit.x, y - 0.02, 180, z=0.24, lean=-8, armL=(58, 12), armR=(58, 12), elL=30, elR=30, legL=-4, legR=4)
        cop._z = 1.0
        if t > B["segway"] + 0.3 and t < SA_T - 0.4:   # the 'stop' hand
            cop.pose(hit.x, y - 0.02, 180, z=0.24, lean=-8, armL=(58, 12), armR=(95, 20), elL=30, elR=0, legL=-4, legR=4); cop._z = 1.0
        return hit
    a = t - SA_T
    fl = 1.25
    if a < fl:                                    # head snaps back, he flies off sideways into the fountain
        u = a / fl
        land = FOUNT + Vector((0.2, -0.2, 0.0))
        p = hit.lerp(land, ease(u * 0.9 + 0.1 * u)) + Vector((0, 0, 0.24 + 2.2 * math.sin(math.pi * u) + (0.6 - 0.24) * u))
        tip_back(cop, 180 - 70 * u, ease(clamp(u * 1.3)), p, ex="shocked", arms=(30, 120), legs=(-40, -5))
    else:
        cop_in_fountain()
    # the riderless Segway keeps going, then tips over
    sp = hit + Vector((-1.6 * min(a, 1.0), -SEG_V * 0.6 * min(a, 1.0) - 1.0 * max(0.0, a - 1.0) * (1 - min(1, (a - 1.0) / 2)), 0))
    tilt = clamp((a - 0.6) / 0.5) * math.radians(84)
    SEG.location = sp; SEG.rotation_euler = Euler((0, -tilt, math.pi - 0.3 * clamp(a / 1.0)), "XYZ")
    return hit


def s04_cop(t):
    reset(t)
    p = lamar_route(t)
    hit = cop_act(t)
    fountain(t, SA_T + 1.25)
    if not (SA_T + 0.45 <= t < B["fountain"] + 0.5):
        chasers(t, p.y, gap=7.5)
    # the PILLOW pile and grandma etc are far behind; mom stays in the pillows
    lie(mom, MOM_LAND.x, MOM_LAND.y, 270, z=0.42, ex="sad", arms=(15, 100), legs=(-30, 10)); pillows(t, B["pillows"] - 0.15)
    WD.settle()
    impact(t, SA_T, lamar.hand_world("L") + Vector((0, 0.12, 0)) if t >= SA_T else None)
    if t < B["segway"] - 0.1:                     # running at us, the stampede behind
        cam((p.x + 1.4, p.y + 5.0, 0.9), (p.x, p.y - 1.5, 1.2), 24)
    elif t < SA_T - 0.5:                          # here comes the cop, hot
        cy = hit.y + SEG_V * (SA_T - t)
        cam((hit.x + 1.6, cy - 3.0, 1.0), (hit.x, cy, 1.25), 26)
    elif t < SA_T + 0.45:                         # STIFF ARM: side-on, both of them
        my = (p.y + hit.y) / 2 if t < SA_T else hit.y - 0.4
        cam((-4.6, my - 0.5, 1.6), (-0.2, my, 1.3), 28, amp=0.04 if t > SA_T else 0.0, t=t)
    elif t < B["fountain"] + 0.5:                 # into the fountain
        cam((FOUNT.x + 4.6, FOUNT.y - 3.2, 2.4), (FOUNT.x + 0.3, FOUNT.y, 0.8), 26)
    else:                                         # the 40, the 20, the 10: a low camera past each line, the number in front
        k = 0 if t < (B["y40"] + B["y20"]) / 2 else (1 if t < (B["y20"] + B["y10"]) / 2 else 2)
        yk = YL[k][0]
        cam((3.6, yk + 3.4, 0.7), (0.2, yk - 1.2, 0.8), 22)


# ---------------------------------------------------------------- s05: the dive over the checkout counter
def s05_dive(t):
    reset(t)
    cop_in_fountain()
    fountain(t, 1e9)
    if t < DIVE_T:
        p = lamar_route(t)
    else:
        p = lamar_dive(t)
    chasers(t, min(run_y(t), DIVE_Y + 0.5), gap=5.0)
    waddle(GOOSE, t, REG.x + 0.55, REG.y + 0.15, 205, 0.0, 0.6, z=1.06)
    if t < DIVE_T + 0.05:                         # last steps, the counter coming up
        cam((-1.6, CTR_Y + 3.4, 1.9), (0.0, run_y(t), 1.0), 28)
    elif t < LAND_T + 0.1:                        # the dive: slow side-on over the counter
        cam((-6.6, CTR_Y + 0.4, 1.5), (0.0, CTR_Y + 0.5, 1.25), 24)
    elif t < B["touchdown"] - 0.05:               # sliding into the end zone
        cam((-2.4, SLIDE_Y - 2.0, 1.0), (0.0, SLIDE_Y - 0.6, 0.3), 26)
    elif t < B["spikes"] - 0.6:                   # TOUCHDOWN: TV up
        cam((0.5, SLIDE_Y - 2.7, 1.3), (0.0, SLIDE_Y + 0.3, 1.7), 26)
    else:                                         # spikes the receipt
        cam((1.8, SLIDE_Y - 2.6, 0.9), (0.0, SLIDE_Y + 0.3, 0.9), 24)


# ---------------------------------------------------------------- s06: the goose ref rings him up
LP = Vector((REG.x - 0.4, REG.y - 0.85, 0))      # Lamar at the register (customer side)


def s06_goose(t):
    reset(t)
    cop_in_fountain()
    RECEIPT.location = (0.2, SLIDE_Y + 0.0, 0.02); RECEIPT.rotation_euler = (math.radians(80), 0, math.pi)
    tsc, tc, th, tf, tp = B["scans"], B["coupon"], B["honk"], B["full"], B["price"]
    # the goose: on the counter by the register, in his stripes
    gpos = Vector((REG.x + 0.55, REG.y + 0.15, 1.06))
    gs = 0.6
    honk = (th <= t < th + 0.45) or (tp <= t < tp + 0.35)
    gface = 205
    if tc - 0.2 <= t < th:                        # leans in to read the coupon
        gface = 222
    waddle(GOOSE, t, gpos.x, gpos.y, gface, 0.0, gs, z=gpos.z, honk=honk)
    if tc - 0.2 <= t < th:
        GOOSE.rotation_euler.x = math.radians(18)
    if honk:
        t0 = th if t < th + 1 else tp
        STR.honk(RINGS, t, t0, GOOSE.matrix_world @ Vector((0, 0.5, 1.0)), (-0.3, -1.0, 0.2))
    # Lamar: sets the TV on the scanner, holds out the coupon, then the price
    lamar.set_face("smug" if t < th else ("shocked" if t < tf else "stare"))
    if t < tsc + 0.25:
        lamar.pose(LP.x, LP.y, 0, armL=(20, 15), elL=40, **TUCK)
        WD.settle(); tuck_tv()
    elif t < tc - 0.3:                            # TV on the counter over the scanner
        lamar.pose(LP.x, LP.y, 0, armL=(55, 10), armR=(55, 10), elL=40, elR=40, lean=8)
        TV.matrix_world = Matrix.Translation(Vector((REG.x - 1.25, REG.y - 0.15, REG.z + 0.18))) @ Matrix.Diagonal((0.62, 0.62, 0.62, 1))
    else:                                         # coupon out in the left hand
        sh = (th + 0.1 <= t < th + 0.4)
        lamar.pose(LP.x, LP.y, 0, armL=(80, 5), elL=12, armR=(10, 15) if t < tf else (35, 40), elR=30 if t < tf else 100, lean=4 - (10 if sh else 0), head=(-8 if sh else 0))
        TV.matrix_world = Matrix.Translation(Vector((REG.x - 1.25, REG.y - 0.15, REG.z + 0.18))) @ Matrix.Diagonal((0.62, 0.62, 0.62, 1))
        WD.settle()
        hd = lamar.hand_world("L")
        COUPON.location = hd + Vector((0, 0.06, 0.08)); COUPON.rotation_euler = (0, 0, 0)
    # the scanner beep: a red laser across the TV
    if tsc <= t < tsc + 0.5 and (t - tsc) % 0.25 < 0.15:
        LASER.location = (REG.x - 1.25, REG.y - 0.15, REG.z + 0.03)
    # the register total
    if t >= tp - 0.1:
        REGTXT.data.body = "$9,000.00"
    elif t >= tsc + 0.3:
        REGTXT.data.body = "$9.00"
    # the flag: thrown at the coupon on the honk
    a = t - (B["expired"] - 0.1)
    if a >= 0:
        st = GOOSE.matrix_world @ Vector((0, 0.3, 0.9)); en = Vector((LP.x + 0.1, LP.y + 0.35, 1.1))
        u = clamp(a / 0.45)
        fp = st.lerp(en, u) + Vector((0, 0, 0.5 * math.sin(math.pi * u)))
        if u >= 1:
            fp = en.lerp(Vector((en.x, en.y + 0.1, 0.08)), clamp((a - 0.45) / 0.35))
        FLAG.location = fp; FLAG.rotation_euler = (a * 6, 0, a * 3)
    # cameras
    if t < B["gref"] - 0.3:                       # over Lamar's shoulder onto the register: beep
        cam((LP.x - 1.9, LP.y - 1.7, 1.9), (REG.x - 0.55, REG.y + 0.1, 1.3), 26)
    elif t < tc - 0.2:                            # ...it's the goose ref (reveal, low on the counter)
        u = ease(clamp((t - (B["gref"] - 0.3)) / 1.0))
        cam(vlerp((REG.x + 1.6, REG.y - 1.9, 1.4), (REG.x + 1.1, REG.y - 1.4, 1.45), u), (gpos.x, gpos.y, 1.65), 28)
    elif t < th - 0.05:                           # he looks at the coupon
        cam((LP.x + 1.4, LP.y - 0.6, 1.9), (LP.x + 0.3, LP.y + 0.45, 1.6), 30)
    elif t < tf - 0.1:                            # HONK! COUPON EXPIRED
        cam((REG.x + 1.3, REG.y - 1.7, 1.7), (gpos.x - 0.3, gpos.y - 0.4, 1.6), 24, amp=0.04 if t < th + 0.5 else 0.0, t=t)
    elif t < tp - 0.15:                           # full price, Lamar (on Lamar)
        hd = head_of(lamar)
        cam((hd.x - 0.2, hd.y + 1.9, hd.z + 0.3), (hd.x, hd.y, hd.z - 0.2), 28)
    else:                                         # $9,000 on the register screen, Lamar shook
        cam((REG.x + 0.9, REG.y - 1.7, 1.6), (REG.x - 0.1, REG.y + 0.1, 1.5), 26)


SHOTS = [
    ("s01_hook", 0.0, B["s02"], s01_hook, False),
    ("s02_doors", B["s02"], B["s03"], s02_doors, False),
    ("s03_juke", B["s03"], B["s04"], s03_juke, False),
    ("s04_cop", B["s04"], B["s05"], s04_cop, False),
    ("s05_dive", B["s05"], B["s06"], s05_dive, False),
    ("s06_goose", B["s06"], DUR, s06_goose, False),
]

if os.environ.get("DBG_CAM"):                    # QA: override the camera, "dx,dy,dz,lens" relative to Lamar's chest
    _dc = [float(v) for v in os.environ["DBG_CAM"].split(",")]

    def _wrap(fn):
        def f(t):
            fn(t); WD.settle(); c = lamar.torso.matrix_world.translation + Vector((0, 0, 0.3))
            look(tuple(c + Vector(_dc[:3])), tuple(c), _dc[3])
        return f
    SHOTS = [(n, a, b, _wrap(fn), st) for n, a, b, fn, st in SHOTS]

if __name__ == "__main__":
    run(SHOTS, DUR)
