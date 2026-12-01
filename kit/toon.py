"""TOON: the cel-shaded house style (ep25+). Call toonify() once after the set and cast are built.
- every opaque Principled material becomes flat cartoon paint: lighting is quantised into 3 hard bands
  (shadow / mid / lit) times the base colour, emitted so exposure never washes it out
- meshes get auto-smooth (round things read round, boxes keep hard corners)
- a compositor pass draws black ink outlines from depth + normal edges (constant width, no geometry changes)
Env: TOON_LINE (outline px weight, default 1.0), TOON_OFF=1 disables everything."""
import bpy, os, math

S = bpy.context.scene


def _base_socket(p):
    s = p.inputs["Base Color"]
    return (s.links[0].from_socket if s.is_linked else None), tuple(s.default_value)


def _toon_material(m, shadow=0.62, mid=0.86):
    if not m or not m.use_nodes or m.get("_toon"):
        return
    nt = m.node_tree
    p = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if p is None:
        return
    if p.inputs["Alpha"].default_value < 0.999 or p.inputs["Alpha"].is_linked:
        return
    if p.inputs["Emission Strength"].default_value > 0.0:
        return
    out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
    if out is None:
        return
    link, col = _base_socket(p)
    d = nt.nodes.new("ShaderNodeBsdfDiffuse"); d.inputs["Color"].default_value = (1, 1, 1, 1)
    s2r = nt.nodes.new("ShaderNodeShaderToRGB")
    ramp = nt.nodes.new("ShaderNodeValToRGB"); cr = ramp.color_ramp; cr.interpolation = "CONSTANT"
    cr.elements[0].position = 0.0; cr.elements[0].color = (shadow,) * 3 + (1,)
    cr.elements[1].position = 0.12; cr.elements[1].color = (mid,) * 3 + (1,)
    e3 = cr.elements.new(0.42); e3.color = (1.0, 1.0, 1.0, 1)
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    A = [i for i in mix.inputs if i.name == "A" and i.type == "RGBA"][0]
    Bs = [i for i in mix.inputs if i.name == "B" and i.type == "RGBA"][0]
    if link is not None:
        nt.links.new(link, A)
    else:
        A.default_value = col
    nt.links.new(d.outputs[0], s2r.inputs[0]); nt.links.new(s2r.outputs["Color"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], Bs)
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.0
    R = [o for o in mix.outputs if o.type == "RGBA"][0]
    nt.links.new(R, em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    m["_toon"] = 1


def _outline_compositor(weight=1.0):
    vl = S.view_layers[0]
    vl.use_pass_z = True; vl.use_pass_normal = True
    noink = {m for o in bpy.data.objects if o.get("noink") and o.type == "MESH" for m in o.data.materials if m}
    if noink:                                                 # AOV "noink" = 1 on those objects' materials
        if "noink" not in [a.name for a in vl.aovs]:
            a_ = vl.aovs.add(); a_.name = "noink"; a_.type = "VALUE"
        for m in noink:
            if m.use_nodes and not any(n.type == "OUTPUT_AOV" for n in m.node_tree.nodes):
                ao = m.node_tree.nodes.new("ShaderNodeOutputAOV"); ao.aov_name = "noink"; ao.inputs["Value"].default_value = 1.0
    ng = bpy.data.node_groups.new("toon_ink", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    N = ng.nodes; L = ng.links
    rl = N.new("CompositorNodeRLayers")
    go = N.new("NodeGroupOutput")

    def math_(op, a, b=None, v=None):
        n = N.new("ShaderNodeMath"); n.operation = op
        L.new(a, n.inputs[0])
        if b is not None:
            L.new(b, n.inputs[1])
        elif v is not None:
            n.inputs[1].default_value = v
        return n.outputs[0]

    def sobel(sock, kind="Sobel"):
        f = N.new("CompositorNodeFilter"); f.inputs["Type"].default_value = kind
        L.new(sock, f.inputs["Image"]); return f.outputs[0]

    def to_bw(sock):
        n = N.new("CompositorNodeRGBToBW") if hasattr(bpy.types, "CompositorNodeRGBToBW") else None
        if n is None:
            n = N.new("ShaderNodeRGBToBW")
        L.new(sock, n.inputs[0]); return n.outputs[0]

    # depth edges: sobel of log(depth) -> relative jumps, so far and near objects outline the same
    z = rl.outputs["Depth"]
    lz = math_("LOGARITHM", z, v=2.718)
    ez = to_bw(sobel(lz, "Laplace"))      # 2nd derivative: real depth jumps, not the slope of grazing ground
    ez = math_("GREATER_THAN", ez, v=0.12 / weight)
    ez = math_("MULTIPLY", ez, math_("LESS_THAN", z, v=float(os.environ.get("TOON_FAR", "90"))))   # grazing far ground smears
    # crease edges: sobel of the normal pass (catches box corners and limbs crossing the body)
    en = to_bw(sobel(rl.outputs["Normal"]))
    en = math_("GREATER_THAN", en, v=0.9 / weight)
    e = math_("MAXIMUM", ez, en)
    if "noink" in [a.name for a in vl.aovs]:               # small props (golf ball, club shafts): no ink, or they turn to black specks
        sock = [o for o in rl.outputs if o.name == "noink"][0]
        idd = N.new("CompositorNodeDilateErode"); L.new(sock, idd.inputs["Mask"]); idd.inputs["Size"].default_value = 3
        inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
        L.new(idd.outputs[0], inv.inputs[1])
        e = math_("MULTIPLY", e, inv.outputs[0])
    dil = N.new("CompositorNodeDilateErode"); L.new(e, dil.inputs["Mask"])       # thicken to ~2 px per 1080 width
    bl = N.new("CompositorNodeBlur"); L.new(dil.outputs[0], bl.inputs["Image"])   # soften the binary mask (anti-alias)
    e = to_bw(bl.outputs[0])

    def _size(scene, *a):
        w = scene.render.resolution_x * scene.render.resolution_percentage / 100.0
        dil.inputs["Size"].default_value = max(0, int(round(w / 1080.0 * 2.0 * weight)) - 1)
        bs = max(0.6, w / 1080.0 * 1.2); bl.inputs["Size"].default_value = (bs, bs)
    bpy.app.handlers.render_pre.append(_size); _size(S)
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MIX"
    L.new(e, mix.inputs["Factor"])
    A = [i for i in mix.inputs if i.name == "A" and i.type == "RGBA"][0]
    Bs = [i for i in mix.inputs if i.name == "B" and i.type == "RGBA"][0]
    L.new(rl.outputs["Image"], A); Bs.default_value = (0.03, 0.025, 0.04, 1)
    L.new([o for o in mix.outputs if o.type == "RGBA"][0], go.inputs[0])
    S.compositing_node_group = ng
    S.render.use_compositing = True


def toonify(outline=True, smooth_angle=50.0):
    if os.environ.get("TOON_OFF"):
        return
    for m in bpy.data.materials:
        try:
            _toon_material(m)
        except Exception as ex:
            print("toon skip", m.name, ex)
    for o in bpy.data.objects:
        if o.type == "MESH" and o.data.users >= 1 and not o.data.get("_sm"):
            try:
                o.data.set_sharp_from_angle(angle=math.radians(smooth_angle)) if hasattr(o.data, "set_sharp_from_angle") else None
                for poly in o.data.polygons:
                    poly.use_smooth = True
                o.data["_sm"] = 1
            except Exception as ex:
                print("smooth skip", o.name, ex)
    if outline:
        _outline_compositor(float(os.environ.get("TOON_LINE", "1.0")))


def softify(max_size=25.0, bevel_pct=22.0, segments=3):
    """SOFT: the clean toy look (ep25 v5+). No ink. Every small mesh gets rounded edges (bevel by % of edge length, so
    it works at any scale), smooth shading with weighted normals, matte paint, soft sun shadows."""
    if os.environ.get("TOON_OFF"):
        return
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        p = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if p is None or p.inputs["Emission Strength"].default_value > 0:
            continue
        p.inputs["Roughness"].default_value = max(0.45, min(0.7, p.inputs["Roughness"].default_value))
        try:
            p.inputs["Specular IOR Level"].default_value = 0.25
        except Exception:
            pass
    seen = set()
    for o in bpy.data.objects:
        if o.type != "MESH" or o.get("nosoft"):
            continue
        dims = o.dimensions
        if max(dims) > max_size:
            continue
        if o.data.name not in seen:
            seen.add(o.data.name)
            for poly in o.data.polygons:
                poly.use_smooth = True
        if not any(md.type == "BEVEL" for md in o.modifiers):
            bv = o.modifiers.new("soft_bevel", "BEVEL")
            bv.offset_type = "PERCENT"; bv.width_pct = bevel_pct; bv.segments = segments
            bv.limit_method = "ANGLE"; bv.angle_limit = math.radians(35); bv.harden_normals = False
            try:
                bv.use_clamp_overlap = True
            except Exception:
                pass
            wn = o.modifiers.new("soft_wn", "WEIGHTED_NORMAL"); wn.keep_sharp = False
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type == "SUN":
            o.data.angle = math.radians(10)
    S.render.use_compositing = False


def diorama():
    """DIORAMA: the low-poly toy-diorama look (reference: blocky golfers on a faceted course). Flat-shaded facets,
    matte paint, soft warm sun, no ink."""
    if os.environ.get("TOON_OFF"):
        return
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        p = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if p is None or p.inputs["Emission Strength"].default_value > 0:
            continue
        p.inputs["Roughness"].default_value = 0.8
        try:
            p.inputs["Specular IOR Level"].default_value = 0.2
        except Exception:
            pass
    for o in bpy.data.objects:
        if o.type == "MESH" and not o.get("smooth"):
            for poly in o.data.polygons:
                poly.use_smooth = False
    S.render.use_compositing = False


def workbench_colors():
    """Workbench reads material.diffuse_color: copy each node material's base / emission colour into it"""
    for m in bpy.data.materials:
        col = None
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    col = tuple(n.inputs["Base Color"].default_value); break
                if n.type == "EMISSION":
                    col = tuple(n.inputs["Color"].default_value)
                if n.type == "BSDF_TOON" and col is None:
                    col = tuple(n.inputs["Color"].default_value)
        if col:
            m.diffuse_color = (col[0], col[1], col[2], 1.0)
    w = bpy.context.scene.world
    if w and w.use_nodes:
        bg = next((n for n in w.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg is not None:
            c = bg.inputs[0].default_value; w.color = (c[0], c[1], c[2])
