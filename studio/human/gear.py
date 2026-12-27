"""Football gear: cloth, helmet, cleats, ball, numbers."""
import bpy,bmesh,math,os,numpy as np
from mathutils import Vector,Matrix
from PIL import Image,ImageDraw,ImageFont
import human as HU
FONT=os.path.join(HU.HERE,'../../kit/fonts/Poppins-Bold.ttf'); TMP=os.environ.get('GEAR_TMP','/tmp/gear'); os.makedirs(TMP,exist_ok=True)
def nt_(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; return m,t.nodes,t.links,t.nodes['Principled BSDF']
def _bump(N,L,b,pairs,normal_in=None):
    last=normal_in
    for h,s,d in pairs:
        bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=s; bp.inputs['Distance'].default_value=d; L.new(h,bp.inputs['Height']); 
        if last: L.new(last,bp.inputs['Normal'])
        last=bp.outputs[0]
    L.new(last,b.inputs['Normal'])
def _noise(N,L,sc,det=5,vec=None,rough=.6): 
    n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=rough
    if vec: L.new(vec,n.inputs['Vector'])
    return n.outputs['Fac']
def _mr(N,L,x,a,b,c=0.,d=1.): m=N.new('ShaderNodeMapRange'); [setattr(m.inputs[i],'default_value',v) for i,v in((1,a),(2,b),(3,c),(4,d))]; L.new(x,m.inputs[0]); return m.outputs[0]
def _mix(N,L,f,a,b,mode='MIX'):
    m=N.new('ShaderNodeMix'); m.data_type='RGBA'; m.blend_type=mode
    if isinstance(f,(int,float)): m.inputs[0].default_value=f
    else: L.new(f,m.inputs[0])
    for i,q in((6,a),(7,b)):
        if isinstance(q,tuple): m.inputs[i].default_value=(*q[:3],1)
        else: L.new(q,m.inputs[i])
    return m.outputs[2]
def _math(N,L,op,a,b=None):
    m=N.new('ShaderNodeMath'); m.operation=op
    for i,q in enumerate((a,b)):
        if q is None: continue
        if isinstance(q,(int,float)): m.inputs[i].default_value=q
        else: L.new(q,m.inputs[i])
    return m.outputs[0]
def uv(N,L,name): u=N.new('ShaderNodeUVMap'); u.uv_map=name; s=N.new('ShaderNodeSeparateXYZ'); L.new(u.outputs[0],s.inputs[0]); return u.outputs[0],s.outputs[0],s.outputs[1]
def weave(N,L,u,scale=420):
    """tiny athletic-mesh holes"""
    v=N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=scale; v.inputs['Randomness'].default_value=.12; L.new(u,v.inputs['Vector']); return v.outputs['Distance']
def cloth(name,base,img=None,stripes=(),rough=.62,sheen=.25,dirt=.45,mesh=260,yoke=None):
    """stripes: (uvlayer 'arm'|'height', lo, hi, colour)"""
    m,N,L,b=nt_(name); fu,fx,fy=uv(N,L,'flat'); au,ax,ay=uv(N,L,'arm'); col=None; b.inputs['Roughness'].default_value=rough; b.inputs['Sheen Weight'].default_value=sheen; b.inputs['Specular IOR Level'].default_value=.35
    c=_mix(N,L,0.,base,base)
    for ch,lo,hi,sc in stripes:
        x=ax if ch=='arm' else ay; f=_math(N,L,'MULTIPLY',_math(N,L,'GREATER_THAN',x,lo),_math(N,L,'LESS_THAN',x,hi)); c=_mix(N,L,f,c,sc)
    num=None
    if img:
        t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img); t.extension='CLIP'; mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/3.,1,1); L.new(fu,mp.inputs[0]); L.new(mp.outputs[0],t.inputs[0]); num=_math(N,L,'MULTIPLY',t.outputs[1],_math(N,L,'LESS_THAN',ax,.10)); c=_mix(N,L,num,c,t.outputs[0])
    tc=N.new('ShaderNodeTexCoord'); big=_noise(N,L,5,6,fu,.65); d=_mr(N,L,big,.50,.78,0.,dirt); c=_mix(N,L,d,c,(.10,.085,.035)); c=_mix(N,L,1.,c,_mix(N,L,_noise(N,L,2.2,3,fu),(.82,.82,.82),(1.08,1.08,1.08)),'MULTIPLY'); L.new(c,b.inputs['Base Color'])
    w=weave(N,L,fu,mesh); ds=N.new('ShaderNodeMapping'); ds.inputs['Scale'].default_value=(5.5,2.2,1); ds.inputs['Rotation'].default_value=(0,0,.5); L.new(fu,ds.inputs[0]); wr=N.new('ShaderNodeTexNoise'); wr.inputs['Scale'].default_value=1.; wr.inputs['Detail'].default_value=3; wr.inputs['Distortion'].default_value=1.6; L.new(ds.outputs[0],wr.inputs['Vector']); rid=_math(N,L,'ABSOLUTE',_math(N,L,'SUBTRACT',wr.outputs[0],.5)); P=[(_mr(N,L,rid,0.,.16,0.,1.),.55,.011),(w,.35,.0008)]
    if num: P.append((num,.6,.0009))
    _bump(N,L,b,P); return m
def number_img(num,fill,edge,name,path,back=True):
    """3 tiles wide: front, gap, back"""
    S=1024; im=Image.new('RGBA',(S*3,S),(0,0,0,0)); d=ImageDraw.Draw(im); f=lambda s: ImageFont.truetype(FONT,s)
    def c(t,cx,cy,s,st):
        ff=f(s); a=d.textbbox((0,0),t,font=ff,stroke_width=st); d.text((cx-(a[0]+a[2])/2,cy-(a[1]+a[3])/2),t,font=ff,fill=fill,stroke_width=st,stroke_fill=edge)
    c(num,S/2,690,470,20); c(num,S*2.5,600,560,20); c(name,S*2.5,255,120,0) if name else 0
    im.save(path); return path
def stripe_img(path,num):
    """officials' shirt: vertical stripes, number on the back"""
    S=1024; im=Image.new('RGBA',(S*3,S),(255,255,255,255)); d=ImageDraw.Draw(im); w=62
    for k in range(-1,int(3*S/w)+1):
        if k%2==0: d.rectangle((k*w+16,0,k*w+w+16,S),fill=(9,9,10,255))
    ff=ImageFont.truetype(FONT,250); d.rounded_rectangle((S*2.5-190,330,S*2.5+190,600),18,fill=(9,9,10,255)); a=d.textbbox((0,0),num,font=ff); d.text((S*2.5-(a[0]+a[2])/2,465-(a[1]+a[3])/2),num,font=ff,fill=(255,255,255,255)); im.save(path); return path
def skin(name,col):
    m,N,L,b=nt_(name); tc=N.new('ShaderNodeTexCoord').outputs['Object']; c=_mix(N,L,_noise(N,L,14,6,tc),tuple(x*.72 for x in col),tuple(min(1,x*1.18) for x in col)); L.new(c,b.inputs['Base Color']); L.new(_mr(N,L,_noise(N,L,60,4,tc),.35,.7,.28,.52),b.inputs['Roughness']); b.inputs['Subsurface Weight'].default_value=.12; b.inputs['Subsurface Radius'].default_value=(.012,.004,.002); b.inputs['Coat Weight'].default_value=.15; b.inputs['Coat Roughness'].default_value=.25
    v=N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=520; L.new(tc,v.inputs['Vector']); _bump(N,L,b,[(_noise(N,L,28,6,tc),.25,.003),(v.outputs[0],.20,.0006)]); return m
def solid(name,col,rough=.4,metal=0.,coat=0.,bump=.15,scale=90,scuff=None):
    m,N,L,b=nt_(name); tc=N.new('ShaderNodeTexCoord').outputs['Object']; c=_mix(N,L,_noise(N,L,9,5,tc),tuple(x*.82 for x in col),col)
    if scuff: c=_mix(N,L,_mr(N,L,_noise(N,L,17,10,tc,.75),.60,.66),c,scuff)
    L.new(c,b.inputs['Base Color']); L.new(_mr(N,L,_noise(N,L,24,8,tc,.7),.3,.75,max(.03,rough-.10),rough+.14),b.inputs['Roughness']); b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.06
    if bump: _bump(N,L,b,[(_noise(N,L,scale,6,tc),bump,.0012)])
    return m
def leather(name='pigskin',col=(.215,.070,.026)):
    m,N,L,b=nt_(name); tc=N.new('ShaderNodeTexCoord'); v=N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=430; v.feature='F1'; L.new(tc.outputs['Object'],v.inputs['Vector']); peb=_mr(N,L,v.outputs[0],.15,.62,1.,0.); s=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'],s.inputs[0]); ax=_math(N,L,'ABSOLUTE',s.outputs[0])
    st=_math(N,L,'MULTIPLY',_math(N,L,'GREATER_THAN',ax,.080),_math(N,L,'LESS_THAN',ax,.103)); top=_math(N,L,'GREATER_THAN',s.outputs[2],-.004); c=_mix(N,L,_noise(N,L,22,6,tc.outputs['Object']),tuple(x*.55 for x in col),tuple(x*1.35 for x in col)); c=_mix(N,L,_math(N,L,'MULTIPLY',peb,.35),c,tuple(x*1.9 for x in col)); c=_mix(N,L,_math(N,L,'MULTIPLY',st,top),c,(.80,.77,.70)); L.new(c,b.inputs['Base Color']); b.inputs['Roughness'].default_value=.44; b.inputs['Coat Weight'].default_value=.12; b.inputs['Coat Roughness'].default_value=.3
    ay=_math(N,L,'ABSOLUTE',s.outputs[1]); az=_math(N,L,'ABSOLUTE',s.outputs[2]); seam=_math(N,L,'MINIMUM',_math(N,L,'LESS_THAN',ay,.0011),1.); seam2=_math(N,L,'LESS_THAN',az,.0011); sm_=_math(N,L,'MAXIMUM',seam,seam2); _bump(N,L,b,[(peb,.85,.0011),(sm_,-.0 if False else .9,-.0022)]); return m
def link(o,coll,par=None):
    coll.objects.link(o); o.parent=par; return o
def meshobj(name,v,f,mat,coll,par=None,smooth=True,sub=0,solid_=0):
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.polygons.foreach_set('use_smooth',[smooth]*len(f)); me.materials.append(mat); o=link(bpy.data.objects.new(name,me),coll,par)
    if solid_: k=o.modifiers.new('so','SOLIDIFY'); k.thickness=solid_; k.offset=1
    if sub: k=o.modifiers.new('s','SUBSURF'); k.levels=k.render_levels=sub
    return o
def tube(pts,r,mat,coll,par=None,cyc=False,res=4):
    cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=res; cu.resolution_u=8; s=cu.splines.new('NURBS'); s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts): p.co=(*q,1)
    s.use_cyclic_u=cyc; s.order_u=min(4,len(pts)); s.use_endpoint_u=not cyc; cu.materials.append(mat); return link(bpy.data.objects.new('t',cu),coll,par)
def ball(coll,mat=None,lace=None):
    """regulation size: 28 cm x 17 cm, long axis x, laces +z"""
    A,R=.140,.0855; V=[];F=[];n,m=48,56
    for i in range(n+1):
        x=-math.cos(math.pi*i/n); r=R*max(0,1-abs(x)**1.75)**.72 if abs(x)<1 else 0; V+=[(A*x,r*math.cos(2*math.pi*k/m),r*math.sin(2*math.pi*k/m)) for k in range(m)]
    F=[(i*m+k,i*m+(k+1)%m,(i+1)*m+(k+1)%m,(i+1)*m+k) for i in range(n) for k in range(m)]; e=link(bpy.data.objects.new('ball',None),coll); o=meshobj('ballm',V,F,mat or leather(),coll,e); lm=lace or solid('lace',(.82,.80,.74),.55,bump=.3)
    rz=lambda x: R*max(0,1-abs(x/A)**1.75)**.72
    for y in(-.0052,.0052): tube([(x,y,rz(x)+.0012) for x in np.linspace(-.052,.052,9)],.0021,lm,coll,e)
    for x in np.linspace(-.046,.046,8): tube([(x,y,rz(x)+.0022+.0024*(1-(y/.014)**2)) for y in(-.014,-.008,0,.008,.014)],.0030,lm,coll,e)
    return e
def helmet(P,shell,cage,visor,strap,stripe=None,coll=None):
    """fitted to the head bone of person P"""
    coll=coll or P.coll; e=link(bpy.data.objects.new(P.name+'helm',None),coll); i=HU.IX['head']; h=P.J[i,0]; hv=P.V[[k for k in range(len(P.V)) if HU.WT[k,i]>.9]]; top=hv[:,2].max(); c=np.array([0,(hv[:,1].min()+hv[:,1].max())/2+.012,top-.105*P.scale/.93]); s=P.scale/.93; rx,ry,rz=.126*s,.150*s,.143*s
    n,m=40,72; V=[];F=[]; keep={}
    def pt(a,b):    # a azimuth (0=front -y), b elevation
        x,y,z=math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b); bulge=1+.035*math.exp(-((b-.1)/.5)**2)*math.cos(a)**8*(y>0); zz=z*rz if z>0 else z*rz*1.16; return (c[0]+x*rx*(1 if z>0 else 1-.12*z*z),c[1]+y*ry*bulge*(1 if z>0 else 1-.10*z*z),c[2]+zz)
    def inside(a,b):   # shell present?
        a=(a+math.pi)%(2*math.pi)-math.pi; aa=abs(a)
        if b<-1.02+.25*(aa>2.2): return False
        if aa<1.02 and b<.36-.10*math.cos(a*1.4): return False
        if aa<1.30 and b<-.58: return False
        return True
    for q in range(n+1):
        b=-1.15+(math.pi/2+1.15)*q/n
        for k in range(m): V.append(pt(2*math.pi*k/m,b))
    for q in range(n):
        for k in range(m):
            a=2*math.pi*(k+.5)/m; b=-1.15+(math.pi/2+1.15)*(q+.5)/n
            if inside(a,b): F.append((q*m+k,q*m+(k+1)%m,(q+1)*m+(k+1)%m,(q+1)*m+k))
    used=sorted({x for f in F for x in f}); mp={x:y for y,x in enumerate(used)}; o=meshobj('shell',[V[x] for x in used],[tuple(mp[x] for x in f) for f in F],shell,coll,e,True,1,.0055)
    if stripe:
        sv=[];sf=[]
        for q in range(30):
            b=.34+(math.pi-.34-.35)*q/29; a0=0 if b<math.pi/2 else math.pi; bb=b if b<math.pi/2 else math.pi-b; p=np.array(pt(a0,bb)); d=HU.nrm(p-c)
            for sx in(-1,1): sv.append(tuple(p+d*.0068+np.array([sx*.020*s,0,-.0008])))
        sf=[(2*q,2*q+1,2*q+3,2*q+2) for q in range(29)]; meshobj('strp',sv,sf,stripe,coll,e)
    # visor, cage, ear holes, chin strap
    vv=[];nx=26
    for q in range(9):
        b=.24-.52*q/8
        for k in range(nx+1): a=-1.02+2.04*k/nx; p=np.array(pt(a,b)); vv.append(tuple(c+(p-c)*np.array([1.0,1.045,1.])+np.array([0,-.004,0])))
    meshobj('visor',vv,[(q*(nx+1)+k,q*(nx+1)+k+1,(q+1)*(nx+1)+k+1,(q+1)*(nx+1)+k) for q in range(8) for k in range(nx)],visor,coll,e,True,0,.002)
    r=.0048*s
    def bar(bz,push,a1=1.12): 
        pts=[]
        for k in range(15): a=-a1+2*a1*k/14; p=np.array(pt(a,bz)); w=math.cos(a/a1*math.pi/2)**.6 if abs(a)<a1-1e-6 else 0; pts.append(tuple(c+(p-c)*np.array([1.03+.02*w,1.05,1])+np.array([0,-push*w*s,0])))
        return tube(pts,r,cage,coll,e)
    bar(-.17,.034); bar(-.50,.050); bar(-.80,.046,1.0); 
    for sx in(-1,1):
        pts=[]
        for bz,a,push in((.36,.26,.012),(.05,.26,.030),(-.17,.25,.036),(-.50,.24,.052),(-.80,.24,.048)): p=np.array(pt(sx*a,bz)); pts.append(tuple(c+(p-c)*np.array([1.,1.06,1])+np.array([0,-push*s,0])))
        tube(pts,r,cage,coll,e)
        p0=np.array(pt(sx*1.12,.12)); pts=[tuple(c+(p0-c)*1.05)]
        for bz in(-.17,-.50,-.80): p=np.array(pt(sx*1.10,bz)); pts.append(tuple(c+(p-c)*np.array([1.05,1.06,1])))
        tube(pts,r,cage,coll,e); q=np.array(pt(sx*1.62,-.22)); d=HU.nrm(q-c); me=bpy.data.meshes.new('ear'); bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=24,radius1=.016*s,radius2=.016*s,depth=.004); bm.to_mesh(me); me.materials.append(strap); ob=link(bpy.data.objects.new('ear',me),coll,e); ob.location=q+d*.006; ob.rotation_euler=Vector(d).to_track_quat('Z','Y').to_euler()
        tube([tuple(np.array(pt(sx*1.35,-.62))*1),tuple(c+np.array([sx*.075*s,-.115*s,-.150*s])),tuple(c+np.array([sx*.02*s,-.142*s,-.158*s])),tuple(c+np.array([0,-.143*s,-.158*s]))],.0065*s,strap,coll,e)
    P.attach('head',e,Matrix.Translation(-Vector(P.J[i,0].tolist()))); return e
def shoe(P,side,upper,sole,accent,coll=None,cleat=True):
    """lofted low-top, sized to the foot; parented to the foot bone"""
    coll=coll or P.coll; i=HU.IX['foot_'+side]; ank=P.J[i,0]; bl=P.J[HU.IX['ball_'+side]]; fv=P.V[[k for k in range(len(P.V)) if HU.WT[k,i]+HU.WT[k,HU.IX['ball_'+side]]>.8]]; gz=fv[:,2].min(); d=bl[1]-ank; d[2]=0; d=HU.nrm(d); sd=np.array([d[1],-d[0],0]); t=(fv-ank)@d; a0,a1=t.min()-.008,t.max()+.012; L_=a1-a0; e=link(bpy.data.objects.new('shoe',None),coll)
    secs=[(0.,.020,.050,.0),(.03,.030,.078,0),(.10,.037,.092,0),(.20,.039,.100,0),(.30,.038,.096,0),(.40,.038,.082,0),(.52,.043,.070,0),(.65,.049,.059,0),(.78,.049,.050,.001),(.89,.041,.043,.003),(.96,.026,.034,.007),(1.,.010,.022,.011)]
    V=[];F=[];m=24; k_=P.scale/.93; so=.014
    for u,w,h,up in secs:
        c=ank+d*(a0+L_*u); 
        for q in range(m):
            an=2*math.pi*q/m; x=math.cos(an); y=math.sin(an); xx=math.copysign(abs(x)**.75,x)*w*k_; zz=(y*.5+.5); zz=zz**.85 if y>0 else zz*1.0; nar=1-.42*max(0,y)**2; V.append(tuple(np.array([c[0],c[1],gz+so*.2+up])+sd*xx*nar+np.array([0,0,(so+(h*k_-so)*zz)])))
    n=len(secs); F=[(r*m+q,r*m+(q+1)%m,(r+1)*m+(q+1)%m,(r+1)*m+q) for r in range(n-1) for q in range(m)]+[tuple(range(m))[::-1],tuple((n-1)*m+q for q in range(m))]
    meshobj('shoe',V,F,upper,coll,e,True,2)
    # sole plate + studs
    V=[];n2=len(secs)
    for u,w,h,up in secs:
        c=ank+d*(a0+L_*u)
        for sx,z in((-1,0),(1,0),(1,so),(-1,so)): V.append(tuple(np.array([c[0],c[1],gz+z+up])+sd*sx*(w*1.07+.0015)*k_))
    meshobj('sole',V,[(r*4+q,r*4+(q+1)%4,(r+1)*4+(q+1)%4,(r+1)*4+q) for r in range(n2-1) for q in range(4)]+[(3,2,1,0),tuple((n2-1)*4+q for q in range(4))],sole,coll,e,False,0)
    if cleat:
        for u,wx in((.08,.6),(.17,.72),(.56,.85),(.68,.9),(.80,.85),(.91,.55)):
            for sx in(-1,1):
                w=np.interp(u,[s[0] for s in secs],[s[1] for s in secs]); p=ank+d*(a0+L_*u)+sd*sx*w*wx*k_; me=bpy.data.meshes.new('stud'); bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=10,radius1=.0040,radius2=.0068,depth=.013); bm.to_mesh(me); me.materials.append(sole); o=link(bpy.data.objects.new('stud',me),coll,e); o.location=(p[0],p[1],gz-.0055)
    # laces, side slashes
    for q in range(5):
        u=.40+.055*q; h=np.interp(u,[s[0] for s in secs],[s[2] for s in secs])*k_; c=ank+d*(a0+L_*u); tube([tuple(np.array([c[0],c[1],gz+h+.0045-.010*(sx/.02)**2])+sd*sx) for sx in(-.021,-.012,0,.012,.021)],.0024,accent,coll,e)
    for sx in(-1,1):
        for q in range(3):
            pts=[]
            for z_,du in((.018,0),(.034,.03),(.050,.055)): u=.36+q*.065+du; w=np.interp(u,[s[0] for s in secs],[s[1] for s in secs])*k_; c=ank+d*(a0+L_*u); hh=np.interp(u,[s[0] for s in secs],[s[2] for s in secs])*k_; f_=min(1,z_/hh); pts.append(tuple(np.array([c[0],c[1],gz+z_+.004])+sd*sx*(w*(1.0-.20*max(0,f_*2-1)**2)+.0015)))
            tube(pts,.0028,accent,coll,e)
    P.attach('foot_'+side,e,Matrix.Translation(-Vector(P.J[i,0].tolist())),'shoe'); return e
