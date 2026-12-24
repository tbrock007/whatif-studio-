"""shared modelling helpers (from the hoop episode)"""
import bpy, math, sys, os, json, random
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
S = lambda x: max(0., min(1., x)); ease = lambda x: S(x)**2*(3-2*S(x)); lerp = lambda a,b,t: a+(b-a)*t
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; C = bpy.context
def link(o, par=None):
    sc.collection.objects.link(o)
    if par: o.parent = par
    return o
def mat(name, col, rough=.5, metal=0., bump=0., scale=60, chip=None, coat=0., grime=.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    b = N['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat
    tc = N.new('ShaderNodeTexCoord'); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 6; L.new(tc.outputs['Object'], n.inputs['Vector'])
    r = N.new('ShaderNodeMapRange'); r.inputs[1].default_value=.3; r.inputs[2].default_value=.75; r.inputs[3].default_value = 1.12; r.inputs[4].default_value = 1-grime*.75; L.new(n.outputs['Fac'], r.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value = 1; mx.inputs[6].default_value=(*col,1); L.new(r.outputs[0], mx.inputs[7]); out = mx.outputs[2]
    if chip:
        n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 34; n2.inputs['Detail'].default_value = 5; L.new(tc.outputs['Object'], n2.inputs['Vector'])
        r2 = N.new('ShaderNodeMapRange'); r2.inputs[1].default_value=.60; r2.inputs[2].default_value=.615; L.new(n2.outputs['Fac'], r2.inputs[0])
        m2 = N.new('ShaderNodeMix'); m2.data_type='RGBA'; L.new(r2.outputs[0], m2.inputs[0]); L.new(out, m2.inputs[6]); m2.inputs[7].default_value=(*chip,1); out = m2.outputs[2]
    L.new(out, b.inputs['Base Color'])
    if bump:
        bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value=.002; L.new(n.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    return m
def emis(name, col, s):
    m = bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=s
    o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0],o.inputs[0]); return m
M = dict(rim=mat('rim',(.62,.13,.02),.42,.15,.25,45,chip=(.05,.045,.04),coat=.2), steel=mat('steel',(.16,.155,.15),.45,.8,.2,40), frame=mat('frame',(.42,.41,.39),.4,.85,.15,40,grime=.7),
 net=mat('net',(.78,.72,.60),.9,0,.6,220,grime=.45), ball=None, black=mat('black',(.045,.045,.05),.4,.3,.1,120), mesh=mat('mesh',(.16,.16,.17),.3,.9,.9,900), foam=mat('foam',(.02,.02,.022),1,0,1,420),
 cable=mat('cable',(.02,.02,.022),.5), brass=mat('brass',(.55,.38,.16),.3,1), tape=mat('tape',(.03,.03,.032),.8,0,.4,150), paint=mat('paint',(.75,.73,.68),.6,0,0,30,grime=.35),
 wood=mat('wood',(.30,.16,.07),.28,0,.05,3,coat=.3), wall=mat('wall',(.035,.03,.027),.9,0,.2,2), seat=mat('seat',(.05,.032,.026),.8,0,0,3), pad=mat('pad',(.04,.05,.075),.6,0,.2,30))
def obj(me, m, name='o', par=None, loc=(0,0,0), rot=(0,0,0), smooth=False):
    o = bpy.data.objects.new(name, me); me.materials.append(m); o.location=loc; o.rotation_euler=rot
    if smooth:
        for p in me.polygons: p.use_smooth=True
    return link(o, par)
import bmesh
def box(sx,sy,sz,m,loc,par=None,rot=(0,0,0),bev=0.0):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(sx,sy,sz),verts=bm.verts)
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=2,affect='EDGES')
    me=bpy.data.meshes.new('b'); bm.to_mesh(me); return obj(me,m,'box',par,loc,rot)
def cyl(r,h,m,loc,par=None,rot=(0,0,0),r2=None,seg=20,smooth=True):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=h); me=bpy.data.meshes.new('c'); bm.to_mesh(me); o=obj(me,m,'cyl',par,loc,rot)
    if smooth:
        for p in me.polygons: p.use_smooth = len(p.vertices)==4
    return o
def sph(r,m,loc,par=None,u=28,v=18,sc_=(1,1,1)):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=u,v_segments=v,radius=r); me=bpy.data.meshes.new('s'); bm.to_mesh(me); o=obj(me,m,'sph',par,loc,smooth=True); o.scale=sc_; return o
def tube(pts,r,m,par=None,cyc=False,poly=False,res=3):
    cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=res
    s=cu.splines.new('POLY' if poly else 'NURBS'); s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts): p.co=(*q,1)
    s.use_cyclic_u=cyc
    if not poly: s.order_u=min(4,len(pts)); s.use_endpoint_u=not cyc
    cu.materials.append(m); return link(bpy.data.objects.new('tube',cu),par)
E_=lambda n,p=None: link(bpy.data.objects.new(n,None),p)
