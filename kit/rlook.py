"""Render look for the blocky game style. Call rbx_look() after the set and cast are built.
EEVEE (default for this style): soft sun shadows, gradient sky the camera sees, flat-ish ambient fill.
WORKBENCH fallback: outdoor studio light + the same sky composited behind (film transparent).
Sky presets: day, sunset, night, interior. Env RLOOK_ENGINE=EEVEE|WORKBENCH overrides."""
import bpy, os, math

S = bpy.context.scene
_REF = {}
SKIES = {   # (zenith, mid, horizon) linear colours, sun (energy, colour, elevation deg, azimuth deg), ambient
    "day":     dict(sky=[(0.12, 0.35, 0.95), (0.35, 0.6, 1.0), (0.75, 0.88, 1.0)], sun=(3.4, (1.0, 0.95, 0.88), 50, -35), amb=(0.5, 0.5, 0.5)),
    "sunset":  dict(sky=[(0.1, 0.18, 0.6), (0.95, 0.45, 0.45), (1.0, 0.55, 0.12)], sun=(3.6, (1.0, 0.78, 0.55), 22, -30), amb=(0.32, 0.28, 0.36)),
    "night":   dict(sky=[(0.004, 0.008, 0.04), (0.01, 0.025, 0.1), (0.03, 0.06, 0.2)], sun=(0.7, (0.55, 0.65, 1.0), 40, 30), amb=(0.22, 0.25, 0.42)),
    "interior": dict(sky=[(0.6, 0.6, 0.6)] * 3, sun=(1.6, (1.0, 0.92, 0.8), 55, 40), amb=(0.6, 0.55, 0.5)),
}


def _world(sky, amb, strength=1.0):
    w = S.world; w.use_nodes = True; nt = w.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_WORLD":
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); cr = ramp.color_ramp; cr.interpolation = "EASE"
    cr.elements[0].position = 0.0; cr.elements[0].color = (*sky[2], 1)
    cr.elements[1].position = 0.45; cr.elements[1].color = (*sky[0], 1)
    e = cr.elements.new(0.16); e.color = (*sky[1], 1)
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.05; mr.inputs["From Max"].default_value = 1.0
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    bg_cam = nt.nodes.new("ShaderNodeBackground"); nt.links.new(ramp.outputs["Color"], bg_cam.inputs["Color"])
    bg_cam.inputs["Strength"].default_value = 1.0
    bg_amb = nt.nodes.new("ShaderNodeBackground"); bg_amb.inputs["Color"].default_value = (*amb, 1); bg_amb.inputs["Strength"].default_value = strength
    lp = nt.nodes.new("ShaderNodeLightPath"); mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
    nt.links.new(bg_amb.outputs[0], mix.inputs[1]); nt.links.new(bg_cam.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    _REF.update(ramp=cr, amb=bg_amb)


def _sky_png(sky, fn="/tmp/r6tex/sky.png", W=270, H=480):
    from PIL import Image
    os.makedirs(os.path.dirname(fn), exist_ok=True)

    def sr(c):
        return tuple(int(255 * ((1.055 * (x ** (1 / 2.4)) - 0.055) if x > 0.0031308 else 12.92 * x)) for x in c)
    z, m, h = sr(sky[0]), sr(sky[1]), sr(sky[2])
    im = Image.new("RGB", (W, H))
    for y in range(H):
        u = y / (H - 1)                                  # 0 top .. 1 bottom
        if u < 0.55:
            a, b, k = z, m, u / 0.55
        else:
            a, b, k = m, h, (u - 0.55) / 0.45
        k = k * k * (3 - 2 * k)
        c = tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))
        for x in range(W):
            im.putpixel((x, y), c)
    im.save(fn); return fn


def _sky_comp(sky):
    S.render.film_transparent = True
    ng = bpy.data.node_groups.new("rbx_sky", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    N = ng.nodes; L = ng.links
    rl = N.new("CompositorNodeRLayers"); go = N.new("NodeGroupOutput")
    im = N.new("CompositorNodeImage"); im.image = bpy.data.images.load(_sky_png(sky), check_existing=True)
    sc = N.new("CompositorNodeScale")
    try:
        sc.inputs["Type"].default_value = "Render Size"
    except Exception:
        try:
            sc.space = "RENDER_SIZE"
        except Exception:
            pass
    L.new(im.outputs["Image"], sc.inputs[0])
    ao = N.new("CompositorNodeAlphaOver")
    ins = [i for i in ao.inputs if i.type == "RGBA"]
    L.new(sc.outputs[0], ins[0]); L.new(rl.outputs["Image"], ins[1])
    L.new(ao.outputs[0], go.inputs[0])
    S.compositing_node_group = ng; S.render.use_compositing = True


def rbx_look(sky="day", engine=None, taa=None):
    P = SKIES[sky] if isinstance(sky, str) else sky
    engine = engine or os.environ.get("RLOOK_ENGINE", "EEVEE")
    for o in [o for o in bpy.data.objects if o.type == "LIGHT" and o.get("rbx")]:
        bpy.data.objects.remove(o)
    S.view_settings.view_transform = "Standard"; S.view_settings.look = "None"
    if engine == "EEVEE":
        S.render.engine = "BLENDER_EEVEE"
        e = S.eevee
        e.taa_render_samples = int(taa or os.environ.get("TAA", "8"))
        try:
            e.use_raytracing = False
        except Exception:
            pass
        try:
            e.use_shadows = True; e.shadow_resolution_scale = 1.0
        except Exception:
            pass
        try:
            S.render.filter_size = float(os.environ.get("FILTER", "0.9"))   # default 1.5 px blurs edges
        except Exception:
            pass
        try:
            e.shadow_ray_count = 2; e.shadow_step_count = 8
            e.use_fast_gi = os.environ.get("FASTGI", "1") == "1"; e.fast_gi_distance = 2.0
        except Exception:
            pass
        _world(P["sky"], P["amb"], float(os.environ.get("AMB", "0.6")))
        S.view_settings.look = os.environ.get("RLOOK", "High Contrast").replace("_", " ")
        en, col, el, az = P["sun"]
        bpy.ops.object.light_add(type="SUN"); sun = bpy.context.object; sun["rbx"] = 1
        sun.data.energy = en; sun.data.color = col; sun.data.angle = math.radians(float(os.environ.get("SUNANG", "1.2")))
        sun.rotation_euler = (math.radians(90 - el), 0, math.radians(az))
        _REF["sun"] = sun
        if S.camera and float(os.environ.get("FILL", "45")) > 0:   # soft light from the camera: faces never go muddy in shade
            bpy.ops.object.light_add(type="AREA"); fl = bpy.context.object; fl["rbx"] = 1
            fl.data.size = 4.0; fl.data.energy = float(os.environ.get("FILL", "45")); fl.data.color = (1.0, 0.97, 0.92)
            fl.data.use_shadow = False
            fl.parent = S.camera; fl.matrix_parent_inverse.identity(); fl.location = (0, 0.6, 0); fl.rotation_euler = (0, 0, 0)
            _REF["fill"] = fl
        if os.environ.get("BLOOM", "1") == "1":
            _bloom()
    else:
        import toon
        S.render.engine = "BLENDER_WORKBENCH"
        toon.workbench_colors()
        sh = S.display.shading
        sh.light = "STUDIO"; sh.studio_light = "outdoor.sl"; sh.color_type = "TEXTURE"
        sh.show_object_outline = False; sh.show_cavity = False; sh.show_specular_highlight = False
        sh.show_shadows = True; sh.shadow_intensity = 0.4
        S.display.render_aa = "8"; S.display.light_direction = (0.4, -0.5, 0.75)
        _sky_comp(P["sky"])


def set_sky(sky, sun_scale=1.0, amb_scale=1.0):
    """switch the sky / sun / ambient per shot (EEVEE). sky: preset name or dict like SKIES entries"""
    P = SKIES[sky] if isinstance(sky, str) else sky
    if "ramp" not in _REF:
        return
    key = (repr(P), sun_scale, amb_scale)
    if _REF.get("last") == key:      # touching the ramp recompiles the world shader on GPU: only when it changes
        return
    _REF["last"] = key
    cr = _REF["ramp"]
    els = sorted(cr.elements, key=lambda e: e.position)
    els[0].color = (*P["sky"][2], 1); els[1].color = (*P["sky"][1], 1); els[2].color = (*P["sky"][0], 1)
    _REF["amb"].inputs["Color"].default_value = (*P["amb"], 1)
    _REF["amb"].inputs["Strength"].default_value = float(os.environ.get("AMB", "0.6")) * amb_scale
    en, col, el, az = P["sun"]
    sun = _REF["sun"]; sun.data.energy = en * sun_scale; sun.data.color = col
    sun.rotation_euler = (math.radians(90 - el), 0, math.radians(az))


def _bloom():
    """soft glow around lamps, windows and the sun-lit highlights (compositor glare)"""
    ng = bpy.data.node_groups.new("rbx_bloom", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    N = ng.nodes; L = ng.links
    rl = N.new("CompositorNodeRLayers"); go = N.new("NodeGroupOutput")
    g = N.new("CompositorNodeGlare")
    for k, v in (("glare_type", "BLOOM"), ("quality", "HIGH")):
        try:
            setattr(g, k, v)
        except Exception:
            pass
    for nm, v in (("Threshold", 0.85), ("Strength", 0.35), ("Size", 0.6), ("Type", "Bloom"), ("Quality", "High")):
        if nm in g.inputs:
            try:
                g.inputs[nm].default_value = v
            except Exception:
                pass
    L.new(rl.outputs["Image"], g.inputs[0]); L.new(g.outputs[0], go.inputs[0])
    S.compositing_node_group = ng; S.render.use_compositing = True
