"""Ep28: What if the Packers O-line grew 10% on every beat?  Made-up players (no real names/faces), no logos.  python3 scene.py chunk|multi|times|plan ..."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KIT_DIR", os.path.join(HERE, "..", "..", "kit"))); sys.path.insert(0, HERE)
WORLD_CFG = dict(set="field", style=os.environ.get("STYLE_EP", "diorama"))
from goof import *
from field import *
import street as STR
import world as WD
from mathutils import Matrix, Euler
from blocky import blockify
import random as _rnd
TAU = 2 * math.pi

TM = json.load(open(os.path.join(HERE, "timing.json")))
DUR = TM[-1]["end"] + 0.6
B = json.load(open(os.path.join(HERE, "beats.json")))
BT = 60 / B["bpm"]
WD.CAM.data.clip_end = 3000
WD.ball.hide_render = True
for _c in WD.ball.children_recursive:
    _c.hide_render = True
WD.ball.location = (0, -3000, -500)
_R = _rnd.Random(28)
GRN, GLD, WHT_, RED_ = (0.09, 0.3, 0.2), (0.98, 0.74, 0.12), (0.97, 0.97, 0.97), (0.8, 0.08, 0.1)
PUR, BLK = (0.32, 0.12, 0.5), (0.07, 0.07, 0.08)
_before = set(bpy.data.objects)
build_field(endzone=GRN, crowd_cols=[GRN, GLD, WHT_, GRN, GLD, (0.2, 0.2, 0.22)])


def merge_static(objs, name):
    """hundreds of static field pieces (yard lines, hashes, numbers, posts, stands) -> one mesh: the farm's 2-CPU
    containers spend most of each frame syncing objects, not shading them"""
    objs = [o for o in objs if o.name in bpy.data.objects and o.parent is None and o.type in ("MESH", "FONT") and not o.hide_render]
    if len(objs) < 2:
        return
    for o in bpy.data.objects:
        o.select_set(False)
    fonts = [o for o in objs if o.type == "FONT"]
    if fonts:
        with bpy.context.temp_override(selected_objects=fonts, selected_editable_objects=fonts, active_object=fonts[0], object=fonts[0]):
            bpy.ops.object.convert(target="MESH")
    objs = [bpy.data.objects[o.name] for o in objs if o.name in bpy.data.objects]
    with bpy.context.temp_override(selected_objects=objs, selected_editable_objects=objs, active_object=objs[0], object=objs[0]):
        bpy.ops.object.join()
    objs[0].name = name

CROWD = build_crowd_field(rows=int(os.environ.get("CROWD_ROWS", "10")), density=float(os.environ.get("CROWD_DEN", "0.5")))
CROWD.visible_shadow = False                                    # thousands of fans casting shadows = the farm's slowest frame
print("crowd polys", len(CROWD.data.polygons))
_tmpl = set(getattr(WD, "_fan_body", [])) | set(getattr(WD, "_fan_head", []))
merge_static([o for o in bpy.data.objects if o not in _before and o not in _tmpl and o is not CROWD], "field_static")
SC = bpy.context.scene
SC.view_settings.exposure = float(os.environ.get("EXPO", "0.0"))
wn = SC.world.node_tree.nodes["Background"]
wn.inputs[0].default_value = (0.42, 0.68, 0.95, 1); wn.inputs[1].default_value = 0.6
_wt = SC.world.node_tree
_bg2 = _wt.nodes.new("ShaderNodeBackground"); _bg2.inputs[0].default_value = (0.45, 0.72, 1.0, 1); _bg2.inputs[1].default_value = 1.0
_lp = _wt.nodes.new("ShaderNodeLightPath"); _mx = _wt.nodes.new("ShaderNodeMixShader")
_wo = next(n for n in _wt.nodes if n.type == "OUTPUT_WORLD")
_wt.links.new(_lp.outputs["Is Camera Ray"], _mx.inputs[0]); _wt.links.new(wn.outputs[0], _mx.inputs[1]); _wt.links.new(_bg2.outputs[0], _mx.inputs[2])
_wt.links.new(_mx.outputs[0], _wo.inputs["Surface"])
_suns = 0
for o in bpy.data.objects:                                       # one shadow sun only; the kit's 5 shadowed area lights (an
    if o.type == "LIGHT" and o.data.type == "AREA":             # indoor-court rig) made every frame ~8x slower on the farm
        o.hide_render = True; o.data.energy = 0.0
    elif o.type == "LIGHT" and o.data.type == "SUN":
        o.data.energy = 3.0 if _suns == 0 else 0.0; o.data.color = (1.0, 0.94, 0.84); o.data.use_shadow = _suns == 0
        o.hide_render = _suns > 0; _suns += 1
for rz in (150, 60):
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 60))
    f = bpy.context.object; f.data.energy = 1.6; f.data.use_shadow = False; f.rotation_euler = (math.radians(58), 0, math.radians(rz))


def V(x, y, z=0.0):
    return Vector((x, y, z))


def M(name, col, gloss=False):
    return smat(name, col, "slab", gloss=gloss)


INK = M("ink", (0.03, 0.03, 0.035)); WHT = M("white", (0.96, 0.96, 0.96))
STEEL = M("steel", (0.62, 0.64, 0.68), gloss=True)
GOLDM = M("gold", GLD); GREENM = M("green", GRN)




# ================================================================ sky
GROUND = cube((5000, 5000, 0.1), (0, 0, -0.12), M("outfield", (0.18, 0.3, 0.16)))
CLOUDM = STR.glow("cloudm", (0.97, 0.98, 1.0), 1.1)
cl = STR.Batch("clouds")
for k in range(40):
    x, y, z = _R.uniform(-700, 700), _R.uniform(-500, 700), _R.uniform(230, 340)
    for j in range(4):
        cl.ico(_R.uniform(18, 34), (x + _R.uniform(-30, 30), y + _R.uniform(-20, 20), z + _R.uniform(-6, 6)), CLOUDM, sz=(1.5, 1.0, 0.55))
CLOUDS = cl.done(); CLOUDS.visible_shadow = False
FBALL = ico("football", 0.12, (0, -3000, -500), M("pigskin", (0.5, 0.26, 0.12)), None, 1); FBALL.scale = (0.85, 1.4, 0.85)
POWM = STR.glow("pow", (1.0, 0.95, 0.4), 5.0, alpha=0.9)
POW = ico("powburst", 0.3, (0, -3000, -500), POWM, None, 1); POW.visible_shadow = False
SMOKEM = STR.glow("smoke", (0.6, 0.58, 0.55), 0.6, alpha=0.7)
SMOKE = [ico(f"smoke{k}", 0.4, (0, -3000, -500), SMOKEM, None, 1) for k in range(10)]
for o in SMOKE:
    o.visible_shadow = False
STARS = [ico(f"star{k}", 0.06, (0, -3000, -500), STR.glow("starm", (1.0, 0.9, 0.2), 4.0), None, 1) for k in range(3)]

# ================================================================ cast
FACES = ("determined", "shocked", "hyped", "smug", "sad", "scared", "stern", "flop")
SKINS = [(0.45, 0.3, 0.2), (0.93, 0.77, 0.64), (0.6, 0.42, 0.3), (0.36, 0.24, 0.16), (0.9, 0.73, 0.6), (0.75, 0.55, 0.4)]


def BG(name, h, kit, look, faces=FACES):
    g = Goof(name, h, kit, look, faces=faces)
    if WORLD_CFG.get("style") == "diorama":
        blockify(g, kit, look)
    return g


HOME = dict(football=True, helmet=GLD, jersey=GRN, trim=GLD, shorts=GLD, socks=GRN, shoes=WHT_, sleeves=True)
AWAY = dict(football=True, helmet=PUR, jersey=PUR, trim=GLD, shorts=WHT_, socks=PUR, shoes=BLK, sleeves=True)
OL = [BG(f"ol{i}", 1.95, HOME, dict(skin=SKINS[(i * 2) % 6], build=1.6), ("determined", "shocked", "sad")) for i in range(5)]
QB = BG("qb", 1.9, HOME, dict(skin=SKINS[1], build=1.05), ("determined", "scared", "flop"))
DEF = [BG(f"def{i}", 1.9, AWAY, dict(skin=SKINS[(i * 2 + 1) % 6], build=1.25), ("determined", "hyped", "smug")) for i in range(7)]
WD.settle()
PEOPLE = OL + [QB] + DEF


def _letter(g, txt, size, front, z_off):
    WD.settle()
    ms = [o for o in g.torso.children if o.type == "MESH"]
    pts = [o.matrix_world @ Vector(c) for o in ms for c in o.bound_box]
    ymax, ymin = max(p.y for p in pts), min(p.y for p in pts)
    zc = sum(p.z for p in pts) / len(pts); xc = sum(p.x for p in pts) / len(pts)
    o = STR.sign_text(txt, size, WHT_, (xc, ymax + 0.01 if front else ymin - 0.01, zc + z_off), rz=math.pi if front else 0.0)
    o.parent = g.torso; o.matrix_parent_inverse = g.torso.matrix_world.inverted()
    return o


_letter(QB, "10", 0.2, True, -0.02); _letter(QB, "10", 0.2, False, -0.04); _letter(QB, "LOVE", 0.08, False, 0.1)

# ================================================================ helpers
def park(*os_):
    for o in os_:
        o.location = (0, -3000, -500)


def cam(pos, tgt, lens, amp=0.0, t=0.0):
    p, q = Vector(pos), Vector(tgt)
    if amp > 0:
        p += Vector((math.sin(t * 17.1), math.sin(t * 13.3 + 1.0), math.sin(t * 19.7 + 2.0))) * amp
        q += Vector((math.sin(t * 11.3 + 0.5), math.sin(t * 15.9 + 1.5), math.sin(t * 9.7 + 2.5))) * amp * 1.5
    look(tuple(p), tuple(q), lens)


def head_of(g):
    WD.settle()
    return g.neck.matrix_world.translation + Vector((0, 0, 0.3 * g.s))


def stand(g, p, face, ex="smug", z=0.0, **kw):
    g.set_face(ex)
    g.pose(p.x, p.y, face, **kw)
    if z:
        g.root.location.z = z


def seat_hips(g, p):
    WD.settle()
    h = g.hips.matrix_world.translation
    g.root.location += p - h
    g._z = 1.0
    WD.settle()


def sit_at(g, p, face, ex=None, lean=0, armL=(25, 15), armR=(25, 15), elL=40, elR=40, head=0, legs=-85):
    if ex:
        g.set_face(ex)
    g.pose(p.x, p.y, face, z=0.5, legL=legs, legR=legs, knL=85, knR=85, lean=lean, armL=armL, armR=armR, elL=elL, elR=elR, head=head)
    seat_hips(g, p)


def floor_snap(g, z=0.0):
    WD.settle()
    lo = min((ob.matrix_world @ Vector(c)).z for ob in g.root.children_recursive if ob.type == "MESH" and ob.visible_get() for c in ob.bound_box)
    g.root.location.z += z - lo
    WD.settle()


def lie(g, x, y, face, ex="flop", arms=(10, 70), legs=(0, 0), z=0.0):
    g.set_face(ex)
    g.pose(0, 0, 0, armL=arms, armR=arms, elL=10, elR=10, legL=legs[0], legR=legs[1], knL=10, knR=10)
    g._z = 1.0
    r = g.root; r.rotation_mode = "XYZ"
    r.rotation_euler = Euler((-math.pi / 2 * 0.985, 0, -math.radians(face)), "XYZ")
    r.location = (x, y, 0)
    floor_snap(g, z)


def walk(g, p, face, t, ex="smug", speed=7.0, amp=22, run=False):
    s_ = math.sin(t * speed)
    if run:
        amp = 40; s_ = math.sin(t * speed * 1.6)
    g.set_face(ex)
    g.pose(p.x, p.y, face, legL=amp * s_, legR=-amp * s_, knL=max(0, -s_) * 45 + 5, knR=max(0, s_) * 45 + 5,
           armL=(-amp * s_ * 0.9, 8), armR=(amp * s_ * 0.9, 8), elL=30 if run else 15, elR=30 if run else 15, lean=12 if run else 0)


def arms_up(g, p, face, ex="hyped", t=0.0, z=0.0):
    w = 8 * math.sin(t * 11)
    g.set_face(ex)
    g.pose(p.x, p.y, face, armL=(0, 150 + w), armR=(0, 150 - w), elL=15, elR=15, lean=-6, head=-12, legL=-4, legR=4)
    if z:
        g.root.location.z = z; WD.settle()


def tuck(g, p, face, rot=0.0):
    """cannonball: knees to chest, arms hugging them"""
    g.set_face("hyped")
    g.pose(0, 0, 0, legL=-100, legR=-100, knL=120, knR=120, armL=(70, -10), armR=(70, -10), elL=80, elR=80, lean=25)
    g._z = 1.0
    r = g.root; r.rotation_mode = "XYZ"; r.rotation_euler = (rot, 0, -math.radians(face)); r.location = p
    WD.settle()


def hold(o, g, side="R", off=(0, 0, -0.02), rot=(0, 0, 0)):
    WD.settle()
    o.matrix_world = g.limbs[side]["hand"].matrix_world @ Matrix.Translation(off) @ Euler(rot).to_matrix().to_4x4()


def hold2(o, g, fwd=0.32, z=1.2, face=0.0):
    """held in front with both hands (book, calculator, contract)"""
    WD.settle()
    hL = g.limbs["L"]["hand"].matrix_world.translation; hR = g.limbs["R"]["hand"].matrix_world.translation
    o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, -math.radians(face)); o.location = (hL + hR) / 2 + V(0, 0, 0.12)


def impact(t, t_hit, p, size=1.0, dur=0.25):
    a = t - t_hit
    if not (0 <= a < dur) or p is None:
        return
    k = a / dur
    POW.location = p; sc = (0.5 + 1.2 * k) * size; POW.scale = (sc * (1 - k * 0.5),) * 3


def puffs(t, t0, p, n=10, spread=1.5, life=1.4, size=1.0):
    for k, o in enumerate(SMOKE[:n]):
        a = t - t0 - k * 0.02
        if not (0 <= a < life):
            continue
        ang = k / n * TAU
        o.location = p + V(math.cos(ang) * spread * a * 1.5, math.sin(ang) * spread * a * 1.5, 0.3 + 1.2 * a)
        s = size * (0.5 + 1.4 * a) * (1 - a / life); o.scale = (s, s, s)


def splash(parts, t, t0, p, sc=1.0, up=6.0):
    for k, o in enumerate(parts):
        a = t - t0
        if a < 0 or a > 1.1:
            continue
        ang = k / len(parts) * TAU
        q = p + V(math.cos(ang) * 2 * a * sc, math.sin(ang) * 2 * a * sc, (up + (k % 3)) * a * sc - 9.8 * a * a * sc)
        if q.z < p.z - 0.05:
            continue
        o.location = q; o.scale = (sc,) * 3


def ko_stars(t, head, r=0.32):
    for k, o in enumerate(STARS):
        a = t * 6.0 + k * TAU / 3
        o.location = head + V(r * math.cos(a), r * math.sin(a), 0.32 + 0.04 * math.sin(t * 14 + k)); o.scale = (1.4,) * 3


def confetti(t, t0, center):
    for o in CONF:
        a = t - t0
        if a < 0:
            continue
        dx, dy, dz, ph = o["seed"]
        z = 9 + dz - 2.2 * a
        if z < 0.05:
            z = 0.05
        o.location = center + V(dx + 0.4 * math.sin(a * 3 + ph), dy + 0.4 * math.cos(a * 2.6 + ph), z)
        o.rotation_euler = (a * 4 + ph, a * 3, ph)




# ================================================================ timeline
NB = B["plays"] * B["beats_per_play"]
GROW_N = NB - B["grow_from"]


def beat(t):
    return (t - B["t0"]) / BT


def scale_at(t):
    g = beat(t) - B["grow_from"]
    if g < 0:
        return 1.0
    if g >= GROW_N:
        return B["rate"] ** GROW_N
    n, fr = int(g), g - int(g)
    return B["rate"] ** (n + ease(clamp(fr / 0.22)))


def play_of(t):
    b = beat(t)
    k = int(max(0, min(B["plays"] - 1, b // B["beats_per_play"])))
    return k, b - k * B["beats_per_play"]


def play_t(k, lb):
    return B["t0"] + (k * B["beats_per_play"] + lb) * BT


def reset(t):
    for p in PEOPLE:
        p.root.location = (0, -3000, -500); p.root.rotation_mode = "XYZ"; p.root.rotation_euler = (0, 0, 0); p.root.scale = (1, 1, 1)
    park(FBALL, POW, *SMOKE, *STARS)
    CLOUDS.location = (0, 0, 0) if scale_at(t) > 25 else (0, -3000, -500)


SP = 1.25                                                              # lineman spacing, in lineman-heights-ish


def oline(t, s, lb, k):
    snapped = lb >= B["snap"]
    after = lb >= B["sack"] + 0.4
    for i, g in enumerate(OL):
        x = (i - 2) * SP * s
        if after:
            g.set_face("shocked")
            g.pose(x, 0, 180, crouch=0.15, lean=12, armL=(120, 40), armR=(120, 40), elL=40, elR=40, head=35)
        elif snapped:
            g.set_face("determined")
            g.pose(x, 0, 0, crouch=0.28, lean=14, armL=(72, 14), armR=(72, 14), elL=65, elR=65, legL=-12, legR=12)
        else:
            g.set_face("determined")
            g.pose(x, 0, 0, crouch=0.45, lean=38, armL=(55, 12), armR=(55, 12), elL=30, elR=30, legL=-20, legR=20)
        g.root.scale = (s, s, s)
        floor_snap(g)


def play(t, k, lb):
    """one snap: the line is huge, the rusher still gets home"""
    sr = scale_at(play_t(k, B["sack"]))                                # QB / rusher geometry from the size at the sack
    yq = -(0.65 * sr + 3.0)
    yd = 0.75 * sr + 2.0
    under = k >= 2
    xr = 0.0 if under else 2.5 * SP * sr + 1.6
    rush = DEF[k % len(DEF)]
    others = [d for d in DEF if d is not rush]
    lw = 2.5 * SP * sr                                                 # half the width of the giant line
    sacked = lb >= B["sack"] + 0.3
    for j, d in enumerate(others):                                     # the rest of the Vikings, spread across the front
        if j < 4:
            p = V(-lw - 1.5 + j * (2 * lw + 3) / 3, yd)
        else:
            p = V((-1 if j == 4 else 1) * (0.5 * lw + 2.5), yd + 4.5)
        if sacked:
            arms_up(d, p, 180, "hyped", t=t + j)
        elif lb >= B["snap"]:
            walk(d, p + V(0, -0.8 * clamp((t - play_t(k, B["snap"])) / 1.2)), 180, t + j, "determined", run=True)
        else:
            stand(d, p, 180, "determined", crouch=0.4, lean=40, armL=(60, 10), armR=(60, 10))
    ts, tk = play_t(k, B["snap"]), play_t(k, B["sack"])
    sp = V(0.0, yq)
    hit = sp + V(0, 0.55)                                               # where the rusher meets Love
    if lb < B["snap"]:
        stand(rush, V(xr, yd), 180, "smug", crouch=0.4, lean=40, armL=(60, 10), armR=(60, 10))
        stand(QB, V(0, yq + 1.4), 0, "determined", crouch=0.25, lean=20, armL=(60, -10), armR=(60, -10), elL=40, elR=40)
        WD.settle(); hold(FBALL, QB)
        rp = V(xr, yd)
    elif t < tk - 0.22:                                                # the rush
        u = clamp((t - ts) / (tk - 0.22 - ts))
        end = hit + V(0, 1.3)
        if under:
            rp = V(0, lerp(yd, end.y, u))
        else:
            a = u * math.pi / 2
            rp = V(xr * math.cos(a), yd + (end.y - yd) * math.sin(a))
        walk(rush, rp, 180 + (0 if under else -40 * (1 - u)), t, "hyped", run=True)
        qp = V(0, lerp(yq + 1.4, yq, clamp(u * 1.6)))                  # Love drops back, looks downfield, ball cocked
        stand(QB, qp, 0, "determined" if u < 0.75 else "scared", armR=(115, 25), elR=115, armL=(45, -10), elL=40, lean=-4)
        WD.settle(); hold(FBALL, QB)
    else:
        a = t - (tk - 0.22)
        dive = clamp(a / 0.22)                                         # rusher launches...
        fall = clamp((t - tk) / 0.35)                                  # ...and they both go down together
        back = 0.9 * ease(fall)
        # Love: knocked backward, flat on his back
        QB.set_face("scared" if fall < 1 else "flop")
        QB.pose(0, 0, 0, armL=(lerp(60, 150, fall), 20), armR=(lerp(115, 160, fall), 20), elL=20, elR=20, legL=-10 * fall, legR=10 * fall)
        q_ = QB.root; q_.rotation_mode = "XYZ"; q_.rotation_euler = (math.radians(84) * ease(fall), 0, 0)
        q_.location = sp + V(0, -back, 0.0)
        WD.settle()
        lo = min((ob.matrix_world @ Vector(c)).z for ob in QB.root.children_recursive if ob.type == "MESH" and ob.visible_get() for c in ob.bound_box)
        q_.location.z -= lo
        # rusher: dive in, land on top, pop up and flex
        if t < tk + 0.9:
            rush.set_face("hyped")
            rush.pose(0, 0, 0, armL=(100, 15), armR=(100, 15), elL=20, elR=20, legL=25, legR=-15)
            r_ = rush.root; r_.rotation_mode = "XYZ"
            r_.rotation_euler = (-math.radians(lerp(10, 80, max(dive * 0.8, fall))), 0, math.pi)
            r_.location = (hit + V(0, 1.3)).lerp(hit + V(0, 0.4 - back), dive) + V(0, 0, 0.55 * fall + 0.25 * (1 - fall) * dive)
        else:
            arms_up(rush, V(0.9, sp.y + 0.4 - back), 210, "hyped", t=t)   # celebrate over him
        # the ball pops loose
        ba = max(0.0, t - tk)
        bp = hit + V(-1.6 * min(ba, 0.7), -0.4 * min(ba, 0.7), 1.2 + 4.2 * min(ba, 0.7) - 6.0 * min(ba, 0.7) ** 2)
        FBALL.location = bp if bp.z > 0.12 else V(bp.x, bp.y, 0.12)
        FBALL.rotation_euler = (ba * 12, ba * 5, 0)
        impact(t, tk, hit + V(0, 0, 1.0), 1.0, 0.2)
        if t > tk + 0.5:
            WD.settle(); ko_stars(t, head_of(QB) + V(0, 0, -0.2))
        rp = hit
    WD.settle()
    return rp, sp, sr


def shot_cams(t, k, lb, rp, sp, sr, s):
    H = 1.95 * s
    Hr = 1.95 * sr
    if lb < B["snap"]:                                                 # establish: how big are they now
        if k == 0:
            cam(V(-3.6, 5.8, 1.5), V(0, -0.6, 0.9), 24)
        else:
            cam(V(-1.1 * H - 5, 1.9 * H + 8, 0.35 * H + 1.2), V(0, 0, 0.48 * H), 20)
    elif lb >= B["sack"] - 0.5 and lb < B["sack"] + 1.6:              # the sack, side-on so you can read it
        cam(sp + V(4.9, -0.2, 1.25), sp + V(0, -0.25, 1.0), 24, amp=0.06 if B["sack"] <= lb < B["sack"] + 0.4 else 0.0, t=t)
    elif lb < B["sack"]:                                               # chase the rusher in
        if k >= 2:
            if k >= 4:                                                  # QB's view: here he comes, between the legs
                cam(sp + V(1.2, -2.6, 1.0), V(0, 0, 0.22 * Hr), 16)
            else:
                cam(V(-0.32 * Hr - 3.0, -0.08 * Hr - 1.0, 1.0), V(0, 0.1 * Hr, 0.3 * Hr), 16)
        else:
            cam(rp + V(-3.4, 6.4, 2.1), rp + V(0, -6.0, 1.2), 22)
    else:                                                              # look up at them looking down
        if k <= 1:
            cam(sp + V(2.0, -3.2, 1.0), V(0, 0, 1.6 * s), 22)
        else:
            cam(sp + V(1.6, -2.8, 0.5), V(0, 0, 0.85 * Hr), 16)


def make_play(k):
    def f(t):
        reset(t)
        s = scale_at(t)
        _, lb = play_of(t)
        if t < B["t0"]:
            lb = 0.0
        oline(t, s, lb, k)
        rp, sp, sr = play(t, k, lb)
        WD.settle()
        shot_cams(t, k, lb, rp, sp, sr, s)
    return f


def s09_outro(t):
    reset(t)
    s = scale_at(t)
    oline(t, s, 8.0, 7)
    play(t, 7, 7.9)
    WD.settle()
    H = 1.95 * s
    u = ease(clamp((t - play_t(8, 0)) / 3.0))
    cam(vlerp(V(-0.9 * H, -1.0 * H, 0.3 * H), V(-1.5 * H, -2.1 * H, 0.55 * H), u), V(0, 0, 0.45 * H), 20)


SHOTS = [
    ("s01_p0", 0.0, B["e1"], make_play(0), False),
    ("s02_p1", B["e1"], B["e2"], make_play(1), False),
    ("s03_p2", B["e2"], B["e3"], make_play(2), False),
    ("s04_p3", B["e3"], B["e4"], make_play(3), False),
    ("s05_p4", B["e4"], B["e5"], make_play(4), False),
    ("s06_p5", B["e5"], B["e6"], make_play(5), False),
    ("s07_p6", B["e6"], B["e7"], make_play(6), False),
    ("s08_p7", B["e7"], B["e8"], make_play(7), False),
    ("s09_outro", B["e8"], DUR, s09_outro, False),
]
if os.environ.get("CAMOVR"):
    _c = [float(v) for v in os.environ["CAMOVR"].split(",")]
    SHOTS = [(n, a_, b_, (lambda f: (lambda t: (f(t), cam(V(*_c[:3]), V(*_c[3:6]), _c[6]))))(fn), st) for n, a_, b_, fn, st in SHOTS]
if __name__ == "__main__":
    run(SHOTS, DUR)
