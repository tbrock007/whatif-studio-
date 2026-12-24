"""Studio look kit: scanned materials, real smoke, lens + motion blur, camera shot library. Import after a scene is built."""
import bpy, math, os, random
from mathutils import Vector, Matrix
ROOT=os.path.dirname(os.path.abspath(__file__)); sc=bpy.context.scene; _IM={}
def img(tex,ch,data):
    p=f'{ROOT}/tex/{tex}/{ch}.jpg'
    if not os.path.exists(p): return None
    k=(tex,ch)
    if k not in _IM: i=bpy.data.images.load(p); i.colorspace_settings.name='Non-Color' if data else 'sRGB'; _IM[k]=i
    return _IM[k]
def _box(N,L,vec,im,blend=.25):
    t=N.new('ShaderNodeTexImage'); t.image=im; t.projection='BOX'; t.projection_blend=blend; L.new(vec,t.inputs[0]); return t.outputs[0]
def pbr(m,tex,scale=1.,tint=None,tintf=0.,metal=None,rough=(0.,1.),nrm=1.,layer=None,layer_scale=1.,lo=.48,hi=.60,val=1.,sat=1.,world=False,bevel=0.,wet=0.,dirt=True):
    """rebuild material m from a scanned set; optional second scan ('layer') shows through in worn patches"""
    m.use_nodes=True; nt=m.node_tree; N,L=nt.nodes,nt.links; N.clear(); b=N.new('ShaderNodeBsdfPrincipled'); o=N.new('ShaderNodeOutputMaterial'); L.new(b.outputs[0],o.inputs[0])
    tc=N.new('ShaderNodeTexCoord'); geo=N.new('ShaderNodeNewGeometry')
    def setof(t,s):
        mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(s,s,s); L.new(geo.outputs['Position'] if world else tc.outputs['Object'],mp.inputs[0]); v=mp.outputs[0]; r=dict(c=_box(N,L,v,img(t,'color',False)))
        for k,ch in(('r','rough'),('n','normal'),('m','metal')):
            i=img(t,ch,True); r[k]=_box(N,L,v,i) if i else None
        return r
    def mix(f,a,b_,fac=None,mode='MIX'):
        x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=mode
        if fac is not None: x.inputs[0].default_value=fac
        else: L.new(f,x.inputs[0])
        for s_,q in((6,a),(7,b_)):
            if isinstance(q,tuple): x.inputs[s_].default_value=(*q,1)
            else: L.new(q,x.inputs[s_])
        return x.outputs[2]
    A=setof(tex,scale); col=A['c']
    if tint: col=mix(None,col,tint,tintf,'MULTIPLY' if tintf<0 else 'COLOR') if tintf>0 else col
    R,Nn,Me=A['r'],A['n'],A['m']
    if layer:
        B=setof(layer,layer_scale); nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=7; nz.inputs['Detail'].default_value=9; nz.inputs['Roughness'].default_value=.68; L.new(geo.outputs['Position'] if world else tc.outputs['Object'],nz.inputs['Vector'])
        mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=lo; mr.inputs[2].default_value=hi; ptn=N.new('ShaderNodeMath'); ptn.operation='ADD'; pc=N.new('ShaderNodeMapRange'); pc.inputs[1].default_value=.50; pc.inputs[2].default_value=.56; pc.inputs[4].default_value=.22; L.new(geo.outputs['Pointiness'],pc.inputs[0]); L.new(nz.outputs['Fac'],ptn.inputs[0]); L.new(pc.outputs[0],ptn.inputs[1]); L.new(ptn.outputs[0],mr.inputs[0]); f=mr.outputs[0]
        col=mix(f,col,B['c']); 
        if R and B['r']: R=mix(f,R,B['r'])
        if Nn and B['n']: Nn=mix(f,Nn,B['n'])
        mm=N.new('ShaderNodeMapRange'); mm.inputs[3].default_value=metal[0]; mm.inputs[4].default_value=metal[1]; L.new(f,mm.inputs[0]); L.new(mm.outputs[0],b.inputs['Metallic'])
    elif metal is not None: b.inputs['Metallic'].default_value=metal
    elif Me: L.new(Me,b.inputs['Metallic'])
    hs=N.new('ShaderNodeHueSaturation'); hs.inputs['Value'].default_value=val; hs.inputs['Saturation'].default_value=sat; L.new(col,hs.inputs['Color'])
    ao=N.new('ShaderNodeAmbientOcclusion'); ao.samples=3; ao.inputs['Distance'].default_value=.10; am=N.new('ShaderNodeMapRange'); am.inputs[1].default_value=.25; am.inputs[2].default_value=.95; am.inputs[3].default_value=.32 if dirt else 1.; L.new(ao.outputs['AO'],am.inputs[0]); L.new(mix(None,hs.outputs[0],am.outputs[0],1.,'MULTIPLY'),b.inputs['Base Color'])     # dirt settles in corners
    if R: rr=N.new('ShaderNodeMapRange'); rr.inputs[3].default_value=rough[0]; rr.inputs[4].default_value=rough[1]; L.new(R,rr.inputs[0]); L.new(rr.outputs[0],b.inputs['Roughness'])
    nb=None
    if bevel: bv=N.new('ShaderNodeBevel'); bv.samples=4; bv.inputs[0].default_value=bevel; nb=bv.outputs[0]
    if Nn:
        nn=N.new('ShaderNodeSeparateColor'); L.new(Nn,nn.inputs[0]); bw=N.new('ShaderNodeRGBToBW'); L.new(col,bw.inputs[0]); hgt=N.new('ShaderNodeMath'); hgt.operation='ADD'; L.new(nn.outputs[0],hgt.inputs[0]); L.new(nn.outputs[1],hgt.inputs[1]); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55*nrm; bp.inputs['Distance'].default_value=.0035; L.new(hgt.outputs[0],bp.inputs['Height'])    # box projection has no tangent frame: use the scan as height
        if nb: L.new(nb,bp.inputs['Normal'])
        L.new(bp.outputs[0],b.inputs['Normal'])
    elif nb: L.new(nb,b.inputs['Normal'])
    if wet: b.inputs['Coat Weight'].default_value=wet; b.inputs['Coat Roughness'].default_value=.08
    return m
def smoke(size,loc,density=.05,scale=.55,aniso=.55,col=(1,.96,.9)):
    """real scattering smoke in a box; lights carve visible beams through it"""
    me=bpy.data.meshes.new('smk'); x,y,z=[v/2 for v in size]; me.from_pydata([(a*x,b*y,c*z) for a in(-1,1) for b in(-1,1) for c in(-1,1)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); o=bpy.data.objects.new('smoke',me); o.location=loc; sc.collection.objects.link(o)
    m=bpy.data.materials.new('smoke'); m.use_nodes=True; nt=m.node_tree; N,L=nt.nodes,nt.links; N.clear(); vs=N.new('ShaderNodeVolumeScatter'); vs.inputs['Anisotropy'].default_value=aniso; vs.inputs['Color'].default_value=(*col,1); out=N.new('ShaderNodeOutputMaterial'); L.new(vs.outputs[0],out.inputs['Volume'])
    tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); L.new(tc.outputs['Object'],mp.inputs[0]); nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=scale*2; nz.inputs['Detail'].default_value=4; nz.inputs['Distortion'].default_value=1.2; L.new(mp.outputs[0],nz.inputs['Vector']); mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.36; mr.inputs[2].default_value=.72; mr.inputs[3].default_value=density*.25; mr.inputs[4].default_value=density*2.; L.new(nz.outputs['Fac'],mr.inputs[0]); L.new(mr.outputs[0],vs.inputs['Density'])
    me.materials.append(m); o['map']=1; sc.cycles.volume_step_rate=4; sc.cycles.volume_max_steps=64; sc.cycles.volume_bounces=0; o.visible_shadow=False; return o,mp
def hdri(name,strength=.4,rot=0.,tint=None):
    w=sc.world; nt=w.node_tree; N,L=nt.nodes,nt.links; bg=N['Background']; e=N.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(f'{ROOT}/hdri/{name}.exr'); tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,rot); L.new(tc.outputs['Generated'],mp.inputs[0]); L.new(mp.outputs[0],e.inputs[0]); L.new(e.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=strength; return bg
def bevel_all(coll,w=.0025):
    for o in coll.objects:
        if o.type=='MESH' and o.name.startswith('box') and len(o.data.vertices)==8 and max(o.dimensions)<200: k=o.modifiers.new('bv','BEVEL'); k.width=min(w,min(o.dimensions)*.25); k.segments=2; k.limit_method='NONE'
# ---- motion blur: pose the scene twice and let Cycles smear the difference
def render_blur(state,t,fps,movers,path,shutter=.5):
    dt=1/fps
    for f,tt in((1,t),(2,t+dt)):
        state(tt); 
        for o in movers: o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
    for o in movers:
        ac=o.animation_data.action
        for lay in ac.layers:
            for st in lay.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        for k in fc.keyframe_points: k.interpolation='LINEAR'
    sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=shutter; sc.render.motion_blur_position='START'; sc.frame_set(1); sc.render.filepath=path; bpy.ops.render.render(write_still=True)
    for o in movers: o.animation_data_clear()
# ---- shot library: each returns (pos, target, lens, fstop, focus point)
E3=lambda u: u*u*(3-2*u); LP=lambda a,b,u: Vector(a).lerp(Vector(b),u)
class Shots:
    def __init__(s): s.r=random.Random(5); s.ph=[s.r.uniform(0,6.28) for _ in range(6)]
    def hand(s,p,t,k=1.):                                   # operator breathing, never perfectly still
        return Vector(p)+Vector((math.sin(t*1.3+s.ph[0])+.5*math.sin(t*2.9+s.ph[1]),math.sin(t*1.1+s.ph[2]),math.sin(t*1.7+s.ph[3])+.4*math.sin(t*3.3+s.ph[4])))*.0016*k
    def rack(s,p,near,far,u,lens=70,f=2.0,mid=.5,w=.16): x=E3(max(0,min(1,(u-mid)/w+.5))); foc=LP(near,far,x); return p,LP(near,far,.35+.3*x),lens,f,foc
    def dolly(s,a,b,tgt,u,lens=28,f=2.8): return LP(a,b,u),Vector(tgt),lens,f,Vector(tgt)
    def crane(s,a,b,ta,tb,u,lens=26,f=3.5): e=E3(u); return LP(a,b,e),LP(ta,tb,e),lens,f,LP(ta,tb,e)
    def orbit(s,c,r,z,a0,a1,u,lens=30,f=3.): a=a0+(a1-a0)*u; c=Vector(c); return c+Vector((r*math.cos(a),r*math.sin(a),z)),c,lens,f,c
def aim(cam_obj,shot,roll=0.):
    p,t,lens,f,foc=shot; p,t=Vector(p),Vector(t); d=(t-p); cam_obj.location=p; cam_obj.rotation_euler=(d.to_track_quat('-Z','Y').to_matrix().to_4x4()@Matrix.Rotation(roll,4,'Z')).to_euler(); c=cam_obj.data; c.lens=lens; c.dof.use_dof=True; c.dof.focus_distance=max(.02,(Vector(foc)-p).dot(d.normalized())); c.dof.aperture_fstop=f; c.dof.aperture_blades=7
