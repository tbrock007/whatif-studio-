"""One physically consistent NBA hoop. Metres. Rim centre = origin, court side = -y, behind the glass = +y, z up."""
import bpy, math, sys, os, json, random
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
RIM_R, TUBE, BALL_R = 0.2286+0.0095, 0.0095, 0.1194
GY, GT = 0.381, 0.0127                       # glass front face, thickness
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
# ---------- assembly: everything bolted to one parent so it can only move together
ASM=E_('assembly'); RIM=E_('rimpivot',ASM); RIM.location=(0,GY-.045,0)      # breakaway hinge at the bracket
def R(p): return (p[0],p[1]-(GY-.045),p[2])
tube([R((RIM_R*math.cos(a),RIM_R*math.sin(a),0)) for a in [i*2*math.pi/28 for i in range(28)]],TUBE,M['rim'],RIM,True,True,4)
box(.17,.03,.13,M['rim'],R((0,GY-.03,-.035)),RIM,bev=.004)                   # bracket
box(.13,.10,.008,M['rim'],R((0,GY-.095,-.004)),RIM,bev=.002)
for sx in(-1,1): tube([R((sx*.045,GY-.05,-.075)),R((sx*.10,RIM_R*.80,-.012)),R((sx*.125,RIM_R*.835,-.006))],.0065,M['rim'],RIM,poly=True)
for i in range(12):                                                         # net hooks
    a=(i+.5)*2*math.pi/12; tube([R(((RIM_R-.002)*math.cos(a+d),(RIM_R-.002)*math.sin(a+d),z)) for d,z in((-.05,-.008),(-.03,-.024),(.03,-.024),(.05,-.008))],.0024,M['rim'],RIM,poly=True,res=2)
# glass
GL=E_('glass',ASM); W_,Z0,Z1=1.829,-.15,.917; zc=(Z0+Z1)/2
gm=bpy.data.materials.new('glass'); gm.use_nodes=True; nt=gm.node_tree; nt.nodes.clear(); N,L=nt.nodes,nt.links
tr=N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.93,.96,.95,1); gl=N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.08; lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.25
df=N.new('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value=(.75,.72,.66,1); tc=N.new('ShaderNodeTexCoord'); ns=N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=5; ns.inputs['Detail'].default_value=9
mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,6); L.new(tc.outputs['Object'],mp.inputs[0]); L.new(mp.outputs[0],ns.inputs['Vector'])
rr=N.new('ShaderNodeMapRange'); rr.inputs[1].default_value=.5; rr.inputs[2].default_value=.8; rr.inputs[4].default_value=.022; L.new(ns.outputs['Fac'],rr.inputs[0])
m1=N.new('ShaderNodeMixShader'); m2=N.new('ShaderNodeMixShader'); sclf=N.new('ShaderNodeMath'); sclf.operation='MULTIPLY'; sclf.inputs[1].default_value=.35; L.new(lw.outputs['Fresnel'],sclf.inputs[0])
L.new(sclf.outputs[0],m1.inputs[0]); L.new(tr.outputs[0],m1.inputs[1]); L.new(gl.outputs[0],m1.inputs[2]); L.new(rr.outputs[0],m2.inputs[0]); L.new(m1.outputs[0],m2.inputs[1]); L.new(df.outputs[0],m2.inputs[2])
# travelling ripple: glowing ring(s) at radius RP from the impact point, exactly on the glass
sep=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'],sep.inputs[0])
RIP=N.new('ShaderNodeValue'); RAMP=N.new('ShaderNodeValue'); IX=N.new('ShaderNodeValue'); IZ=N.new('ShaderNodeValue')
def mth(op,a,b=None):
    n=N.new('ShaderNodeMath'); n.operation=op
    for i,v in enumerate((a,b)):
        if v is None: continue
        if isinstance(v,(int,float)): n.inputs[i].default_value=v
        else: L.new(v,n.inputs[i])
    return n.outputs[0]
dx=mth('SUBTRACT',sep.outputs[0],IX.outputs[0]); dz=mth('SUBTRACT',sep.outputs[2],IZ.outputs[0]); dist=mth('SQRT',mth('ADD',mth('MULTIPLY',dx,dx),mth('MULTIPLY',dz,dz)))
tot=None
for k,wt in((0,1.),(.075,.55),(.15,.28)):
    d=mth('DIVIDE',mth('ABSOLUTE',mth('SUBTRACT',dist,mth('SUBTRACT',RIP.outputs[0],k))),.011); g=mth('MULTIPLY',mth('EXPONENT',mth('MULTIPLY',mth('MULTIPLY',d,d),-1.)),wt); tot=g if tot is None else mth('ADD',tot,g)
em=N.new('ShaderNodeEmission'); em.inputs[0].default_value=(1,.52,.16,1); L.new(mth('MULTIPLY',tot,RAMP.outputs[0]),em.inputs[1]); ad=N.new('ShaderNodeAddShader'); L.new(m2.outputs[0],ad.inputs[0]); L.new(em.outputs[0],ad.inputs[1])
o=N.new('ShaderNodeOutputMaterial'); L.new(ad.outputs[0],o.inputs[0])
me=bpy.data.meshes.new('pane'); me.from_pydata([(-W_/2,0,Z0),(W_/2,0,Z0),(W_/2,0,Z1),(-W_/2,0,Z1)],[],[(0,1,2,3)]); obj(me,gm,'pane',GL,(0,GY+GT/2,0))   # single sheet: no doubled reflections
for sx in(-1,1): box(.035,.035,Z1-Z0+.035,M['frame'],(sx*W_/2,GY+GT/2,zc),GL,bev=.004)
for z in(Z0,Z1): box(W_+.035,.035,.035,M['frame'],(0,GY+GT/2,z),GL,bev=.004)
for(x,z,sx,sz) in((-.28,.228,.05,.405),(.28,.228,.05,.405),(0,.0,.61,.05),(0,.457,.61,.05)): box(sx,.0008,sz,M['paint'],(x,GY-.0006,z),GL)
box(W_-.03,.05,.05,M['pad'],(0,GY+GT/2,Z0-.02),GL,bev=.012)
# steel behind
box(.20,.03,.17,M['steel'],(0,GY+GT+.017,-.045),GL,bev=.004); box(.13,2.6,.13,M['steel'],(0,GY+GT+1.33,-.06),ASM,bev=.01)
box(1.5,.045,.045,M['steel'],(0,GY+GT+.035,Z0+.045),GL,bev=.004)
for sx in(-1,1): box(.05,.02,.10,M['steel'],(sx*.72,GY+GT+.014,Z0+.05),GL,bev=.004); tube([(sx*.05,GY+.85,-.12),(sx*.55,GY+GT+.06,Z0+.045)],.016,M['steel'],ASM,poly=True)
# ---------- mics
LAV_A=math.radians(28); LP=Vector((RIM_R*math.cos(LAV_A),RIM_R*math.sin(LAV_A),0))   # rim mic: hangs outside the ring, below the tube, clear of the ball
LAV=E_('lav',RIM); LAV.location=R((LP.x*1.055,LP.y*1.055,-.022)); LAV.rotation_euler=(math.radians(0),0,LAV_A)
cyl(.0042,.016,M['black'],(0,0,0),LAV,seg=20); cyl(.0044,.0065,M['mesh'],(0,0,-.0105),LAV,seg=20); sph(.0043,M['mesh'],(0,0,-.0137),LAV,sc_=(1,1,.45)); cyl(.0046,.0012,M['brass'],(0,0,-.0066),LAV,seg=20)
box(.011,.010,.007,M['black'],(-.004,0,.004),LAV,bev=.0012)
tube([(-.0128+.0115*math.cos(a),0,.022+.0115*math.sin(a)) for a in [math.radians(x) for x in range(-70,215,19)]],.0016,M['steel'],LAV,poly=True)   # clip hugging the tube
pts=[R((LP.x*1.055,LP.y*1.055,-.014))]+[R(((RIM_R+.013)*math.cos(a),(RIM_R+.013)*math.sin(a),-.010)) for a in [LAV_A+i*(math.radians(66)-LAV_A)/7 for i in range(1,8)]]+[R((.075,GY-.07,-.03)),R((.10,GY-.02,-.06)),R((.12,GY-.01,-.14))]
tube(pts,.0013,M['cable'],RIM)
CP=Vector((.47,GY+GT+.0055,.33)); M['mbody']=mat('mbody',(.62,.60,.57),.42,.55,.15,160,grime=.3); CM=E_('contact',GL); CM.location=CP
box(.030,.0095,.016,M['mbody'],(0,.0,0),CM,bev=.002); box(.034,.0022,.020,M['tape'],(0,-.0048,0),CM,bev=.0006); box(.018,.0008,.0045,M['brass'],(0,.0050,.0),CM); cyl(.0032,.012,M['black'],(.019,0,0),CM,rot=(0,math.pi/2,0))
tube([(.024,0,0),(.045,.004,-.01),(.052,.006,-.06),(.04,.008,-.22),(-.03,.012,-.34),(-.15,.02,-.375),(-.38,.06,-.38)],.0017,M['cable'],CM)
CM2=E_('contact2',GL); CM2.location=(-.47,CP.y,CP.z); box(.030,.0095,.016,M['black'],(0,0,0),CM2,bev=.002); tube([(-.015,0,0),(-.045,.004,-.03),(-.03,.008,-.22),(.12,.02,-.37),(.38,.06,-.38)],.0017,M['cable'],CM2)
SG=E_('shotgun',ASM); SG.location=(0,GY-.10,Z1+.10); SG.rotation_euler=(math.radians(-22),0,0)
cyl(.0095,.25,M['black'],(0,0,0),SG)
for i in range(11): 
    for a in(0,math.pi/2): box(.0194,.0035,.007,M['mesh'],(0,0,-.115+i*.0135),SG,rot=(0,0,a))
cyl(.0102,.004,M['brass'],(0,0,.045),SG)
for z in(.055,.095):
    tube([(.030*math.cos(a),.030*math.sin(a),z) for a in[i*math.pi/10 for i in range(20)]],.0024,M['steel'],SG,True,True)
    for a in(.785,2.356,3.927,5.498): tube([(.0095*math.cos(a),.0095*math.sin(a),z),(.030*math.cos(a),.030*math.sin(a),z)],.0013,M['cable'],SG,poly=True)
tube([(0,GY+GT/2,Z1+.01),(0,GY+GT/2+.01,Z1+.15),(0,GY-.045,Z1+.185)],.007,M['steel'],ASM)
tube([(0,.0,.125),(0,.02,.17),(.01,.12,.15),(.03,.16,.03),(.05,.17,-.15)],.003,M['cable'],SG)
# ---------- net: 24 crossing cords, 12 loops, knots shared by construction
ROWS,SUB,NL=8,3,.44; NP=(ROWS*SUB)+1
nc=bpy.data.curves.new('net','CURVE'); nc.dimensions='3D'; nc.bevel_depth=.0036; nc.bevel_resolution=2; nc.materials.append(M['net']); NET=link(bpy.data.objects.new('net',nc),RIM); NET.location=R((0,0,0))
for i in range(24): s=nc.splines.new('POLY'); s.points.add(NP-1)
KM=[]
kme=bpy.data.meshes.new('knots'); bm=bmesh.new()
for k in range(1,ROWS+1):
    for i in range(12): bmesh.ops.create_icosphere(bm,subdivisions=1,radius=.0054)
bm.to_mesh(kme); bm.free(); KN=obj(kme,M['net'],'knots',NET,smooth=True); KB=[v.co.copy() for v in kme.vertices]; KV=len(KB)//(ROWS*12)
def prof(f): return lerp(RIM_R-.004,.128,ease(min(1,f/.72)))+ (.004*max(0,f-.72)/.28)
def net_state(bz,by,flick,inside):
    """bz: ball height (None = no ball). flick: seconds since the ball left the bottom."""
    def pt(f,ang):
        r=prof(f); z=-.024-f*NL; yo=0.
        if bz is not None and inside:
            w=math.exp(-((z-bz)/.16)**2); z-=.030*w*f
            h=(BALL_R+.0055)**2-(z-bz)**2; rb=math.sqrt(h) if h>0 else 0; soft=math.exp(-max(0,abs(z-bz)-BALL_R)/.05); r=max(r,rb,lerp(r,BALL_R*.93,soft*.6) if z<bz else r); yo=by*S(1-abs(z-bz)/.25)*S(f*3)
        if flick is not None and flick>=0:
            e=math.exp(-flick*3.2); w=f**2.2; z+=.17*w*e*math.sin(min(flick*13,math.pi*.96)) if flick*13<math.pi*.96 else .022*w*e*math.sin(flick*13); r*=1-.20*w*e*math.cos(flick*15-.4)
            yo+=.02*w*e*math.sin(flick*8)
        return r*math.cos(ang),r*math.sin(ang)+yo,z
    st=math.pi/12
    for i in range(24):
        d=1 if i%2==0 else -1; a0=(i//2+.5)*2*st; sp=nc.splines[i]
        for j in range(NP):
            f=j/(NP-1); x,y,z=pt(f,a0+d*f*ROWS*st*.5*1.0); sp.points[j].co=(x,y,z,1)
    q=0
    for k in range(1,ROWS+1):
        for i in range(12):
            f=k/ROWS; a=(i+.5)*2*st+ k*st*.5
            # crossings of +d and -d cords happen every full loop step: d*k*st/2 difference
            x,y,z=pt(f,a); 
            for v in range(KV): kme.vertices[q+v].co=KB[q+v]*.0+KB[v]*1.0+Vector((x,y,z))
            q+=KV
    kme.update()
# ---------- ball
bmst=bpy.data.materials.new('ball'); bmst.use_nodes=True; nt=bmst.node_tree; N,L=nt.nodes,nt.links; b=N['Principled BSDF']; b.inputs['Roughness'].default_value=.62
tc=N.new('ShaderNodeTexCoord'); sep=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'],sep.inputs[0]); X,Y,Z=[mth('DIVIDE',sep.outputs[i],BALL_R) for i in range(3)]
w=.028
l1=mth('LESS_THAN',mth('ABSOLUTE',Z),w); l2=mth('LESS_THAN',mth('ABSOLUTE',X),w)
cy=mth('SUBTRACT',mth('ABSOLUTE',Y),.0); l3=mth('LESS_THAN',mth('ABSOLUTE',mth('SUBTRACT',mth('SQRT',mth('ADD',mth('POWER',mth('ABSOLUTE',Z),2.),mth('POWER',mth('SUBTRACT',mth('ABSOLUTE',X),1.25),2.))),.78)),w)
ln=mth('MAXIMUM',mth('MAXIMUM',l1,l2),l3); vo=N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=330; L.new(tc.outputs['Object'],vo.inputs['Vector']); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=.001; bp.invert=True; L.new(vo.outputs['Distance'],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(ln,mx.inputs[0]); mx.inputs[6].default_value=(.46,.145,.035,1); mx.inputs[7].default_value=(.02,.015,.012,1); L.new(mx.outputs[2],b.inputs['Base Color'])
BALL=sph(BALL_R,bmst,(0,0,5),u=36,v=22); BALL.rotation_mode='XYZ'
# ---------- arena
box(40,40,.1,M['wood'],(0,-6,-3.10)); box(60,.2,30,M['wall'],(0,16,6)); box(60,.2,30,M['wall'],(0,-22,6)); 
for(x,y,sx,sy) in((-2.44,-3.6,.05,5.8),(2.44,-3.6,.05,5.8),(0,-4.19,4.88,.05),(0,1.6,15,.05)): box(sx,sy,.004,M['paint'],(x,y,-3.048))
random.seed(4)
for side,y0,dy in((1,6,.9),(-1,-11,-.9)):
    for r in range(8): box(34,.5,.45,M['seat'],(0,y0+r*dy,-2.7+r*.5))
bok=emis('bok',(1,.62,.3),5.)
for i in range(70): sph(.035,bok,(random.uniform(-15,15),15.7 if i%2 else -21.7,random.uniform(1,11)),u=8,v=6)
sph(.16,emis('lamp',(1,.72,.42),14.),(0,-.35,4.1),u=16,v=10)
def spot(loc,tgt,e,size,blend,col,rad=.12):
    l=bpy.data.lights.new('s','SPOT'); l.energy=e; l.spot_size=math.radians(size); l.spot_blend=blend; l.color=col; l.shadow_soft_size=rad; o=link(bpy.data.objects.new('s',l)); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def area(loc,tgt,e,sz,col):
    l=bpy.data.lights.new('a','AREA'); l.energy=e; l.size=sz; l.color=col; o=link(bpy.data.objects.new('a',l)); o.visible_glossy=False; o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
spot((0,-.35,3.9),(0,.1,0),620,50,.7,(1,.70,.40)); area((-2.6,-2.4,1.2),(0,0,0),26,1.2,(1,.66,.38)); area((1.7,1.9,1.3),(.2,.4,.1),44,.7,(1,.72,.45)); area((.95,.95,.85),tuple(CP),5,.25,(1,.80,.58)); area((.75,-.25,.25),(.25,.13,-.03),3.2,.2,(1,.78,.55)); area((.7,.7,1.7),(0,.28,1.0),7,.3,(1,.76,.52)); area((-2.2,2.8,.4),(0,.4,.2),12,1.2,(.45,.62,.8))
# smoky light cone
cm=bpy.data.materials.new('cone'); cm.use_nodes=True; nt=cm.node_tree; nt.nodes.clear(); N,L=nt.nodes,nt.links
tc=N.new('ShaderNodeTexCoord'); CMAP=N.new('ShaderNodeMapping'); CMAP.inputs['Scale'].default_value=(1.1,1.1,.6); ns=N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=1.6; ns.inputs['Detail'].default_value=5; L.new(tc.outputs['Object'],CMAP.inputs[0]); L.new(CMAP.outputs[0],ns.inputs['Vector'])
lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; fac=mth('POWER',mth('SUBTRACT',1.,lw.outputs['Facing']),2.2); sp_=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'],sp_.inputs[0]); fall=mth('MAXIMUM',0.,mth('ADD',.42,mth('MULTIPLY',sp_.outputs[2],.22)))
ndm=mth('MAXIMUM',0.,mth('SUBTRACT',mth('MULTIPLY',ns.outputs['Fac'],2.2),.55)); em=N.new('ShaderNodeEmission'); em.inputs[0].default_value=(1,.62,.32,1); L.new(mth('MULTIPLY',mth('MULTIPLY',mth('MULTIPLY',fac,fall),ndm),.16),em.inputs[1])
tr=N.new('ShaderNodeBsdfTransparent'); ad=N.new('ShaderNodeAddShader'); L.new(tr.outputs[0],ad.inputs[0]); L.new(em.outputs[0],ad.inputs[1]); o=N.new('ShaderNodeOutputMaterial'); L.new(ad.outputs[0],o.inputs[0])
CONE=cyl(1.75,5.2,cm,(0,-.35,1.4),r2=.12,seg=48); CONE.visible_shadow=False; CONE.visible_diffuse=False; CONE.visible_glossy=False
for m_ in(bok,cm,gm): m_.cycles.emission_sampling='NONE'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.10,.085,.07,1); w.node_tree.nodes['Background'].inputs[1].default_value=.10
cam=bpy.data.cameras.new('cam'); CAM=link(bpy.data.objects.new('cam',cam)); sc.camera=CAM; cam.clip_start=.004; cam.clip_end=80; cam.sensor_fit='VERTICAL'; cam.sensor_height=24; cam.dof.use_dof=True
def look(p,t,lens,f=None,fst=4.,roll=0):
    p,t=Vector(p),Vector(t); CAM.location=p; CAM.rotation_euler=((t-p).to_track_quat('-Z','Y').to_matrix().to_4x4()@Matrix.Rotation(roll,4,'Z')).to_euler(); cam.lens=lens; cam.dof.focus_distance=f if f else (t-p).length; cam.dof.aperture_fstop=fst
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=int(os.environ.get('SPP','40')); cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.max_bounces=5; cy.transparent_max_bounces=12; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.04; cy.sample_clamp_indirect=3
sc.render.resolution_x,sc.render.resolution_y=540,960; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.85; sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=95
sc.render.use_persistent_data=True
# ---------- ball + impact physics, s = real seconds from the key event
def swish_ball(s,vz=3.6):
    if s<0: return Vector((0,1.15*s,-vz*s-4.9*s*s*1.0 if s>-.35 else vz*.35-.6))
    z=-(vz*s-4.2*s*s) if s<.12 else -(vz*.12-4.2*.0144)-(vz-8.4*.12)*(s-.12)-4.9*(s-.12)**2
    return Vector((0,.0,z))
def exit_s():
    s=0
    while swish_ball(s).z>-(NL+.024+BALL_R*.55): s+=.001
    return s
SX=exit_s()
def set_swish(s):
    p=swish_ball(s); BALL.location=p; BALL.rotation_euler=(-s*9,.35,.25); ins=-BALL_R<-p.z<NL+.024+BALL_R
    net_state(p.z,p.y,s-SX if s>=SX else None, s>-.04 and s<SX+.03)
def bank_ball(s):                                       # s=0: ball touches the glass, then banks in
    P0=Vector((.10,GY-BALL_R,.36)); T=.194
    if s<0: return P0+Vector((0,5.0*s,-1.2*s-4.9*s*s))
    if s<T: return P0+Vector((-.10/T*s,-(GY-BALL_R)/T*s,-.90*s-4.9*s*s))
    return Vector((0,0,.36-.9*T-4.9*T*T-2.8*(s-T)-2*(s-T)**2))
def set_bank(s):
    p=bank_ball(s); BALL.location=p; BALL.rotation_euler=(-s*7,.2,.5); net_state(p.z,p.y,None,p.z<.05 and p.z>-.75)
def rest(): BALL.location=(0,-.5,40); net_state(None,0,None,False); ASM.location=(0,0,0); GL.location=(0,0,0); GL.rotation_euler=(0,0,0); RIM.rotation_euler=(0,0,0); RAMP.outputs[0].default_value=0; CM.location=CP
def shake(s,amp,fr=17,dec=5):
    if s<0: return
    e=amp*math.exp(-s*dec); GL.location=(0,e*math.sin(s*fr*6.283),0); GL.rotation_euler=(e*.7*math.sin(s*fr*6.283+.8),0,e*.25*math.sin(s*fr*4.1)); CM.location=CP+Vector((0,0,0))
