"""The Boys: matte toy people. Head = superellipsoid, face pieces sit on its surface, everything is a cheap primitive so frames render in seconds."""
import bpy,bmesh,math,numpy as np
from mathutils import Vector,Matrix
S=lambda x:max(0.,min(1.,x)); ease=lambda x:S(x)**2*(3-2*S(x)); lerp=lambda a,b,t:a+(b-a)*t
CUR=[None]
def link(o,par=None):
    CUR[0].objects.link(o)
    if par: o.parent=par
    return o
_M={}
def mat(col,rough=.62,emit=0.,coat=0.,metal=0.,bump=0.,scale=300):
    k=(tuple(col),rough,emit,coat,metal,bump,scale)
    if k in _M: return _M[k]
    m=bpy.data.materials.new('m'); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Coat Weight'].default_value=coat; b.inputs['Metallic'].default_value=metal; b.inputs['Specular IOR Level'].default_value=.35
    if emit: b.inputs['Emission Color'].default_value=(*col,1); b.inputs['Emission Strength'].default_value=emit
    if bump: n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; t=N.new('ShaderNodeTexCoord'); L.new(t.outputs['Object'],n.inputs['Vector']); q=N.new('ShaderNodeBump'); q.inputs['Strength'].default_value=bump; q.inputs['Distance'].default_value=.004; L.new(n.outputs[0],q.inputs['Height']); L.new(q.outputs[0],b.inputs['Normal'])
    _M[k]=m; return m
def E(par=None,loc=(0,0,0)): o=bpy.data.objects.new('e',None); link(o,par); o.location=loc; return o
def mesh(v,f,m,par=None,loc=(0,0,0),rot=(0,0,0),smooth=True):
    me=bpy.data.meshes.new('o'); me.from_pydata([tuple(map(float,p)) for p in v],[],f); me.materials.append(m); me.polygons.foreach_set('use_smooth',[smooth]*len(f)); o=link(bpy.data.objects.new('o',me),par); o.location=loc; o.rotation_euler=rot; return o
def bm_obj(bm,m,par,loc,rot,smooth): me=bpy.data.meshes.new('o'); bm.to_mesh(me); me.materials.append(m); me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons)); o=link(bpy.data.objects.new('o',me),par); o.location=loc; o.rotation_euler=rot; return o
def rbox(sx,sy,sz,m,loc=(0,0,0),par=None,r=.02,rot=(0,0,0),seg=4):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(sx,sy,sz),verts=bm.verts)
    if r: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(r,.49*min(sx,sy,sz)),segments=seg,affect='EDGES',profile=.5)
    o=bm_obj(bm,m,par,loc,rot,True); return o
def cyl(r,h,m,loc=(0,0,0),par=None,rot=(0,0,0),r2=None,seg=32,bev=.0):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=h)
    if bev: bmesh.ops.bevel(bm,geom=[e for e in bm.edges if len(e.link_faces)==2 and any(len(f.verts)>4 for f in e.link_faces)],offset=bev,segments=3,affect='EDGES',profile=.5)
    return bm_obj(bm,m,par,loc,rot,True)
def sphere(r,m,loc=(0,0,0),par=None,sc=(1,1,1),u=32,v=20):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=u,v_segments=v,radius=r); o=bm_obj(bm,m,par,loc,(0,0,0),True); o.scale=sc; return o
def se(a,b,c,n,m,par=None,loc=(0,0,0),zmin=-9,u=56,v=36,grow=0.):
    """superellipsoid; zmin cuts it (used for hair caps)"""
    V=[];F=[]; pw=lambda x,e: math.copysign(abs(x)**e,x)
    for i in range(v+1):
        p=-math.pi/2+math.pi*i/v
        for j in range(u): t=2*math.pi*j/u; V.append(((a+grow)*pw(math.cos(p),2/n)*pw(math.cos(t),2/n),(b+grow)*pw(math.cos(p),2/n)*pw(math.sin(t),2/n),(c+grow)*pw(math.sin(p),2/n)))
    for i in range(v):
        for j in range(u): F.append((i*u+j,i*u+(j+1)%u,(i+1)*u+(j+1)%u,(i+1)*u+j))
    if zmin!=-9: F=[f for f in F if (zmin(np.mean([V[k] for k in f],axis=0)) if callable(zmin) else np.mean([V[k][2] for k in f])>zmin)]
    return mesh(V,F,m,par,loc)
def text(t,size,m,par=None,loc=(0,0,0),rot=(math.pi/2,0,0),font=None,ext=.001,ax='CENTER'):
    cu=bpy.data.curves.new('t','FONT'); cu.body=t; cu.size=size; cu.align_x=ax; cu.align_y='CENTER'; cu.extrude=ext; cu.materials.append(m)
    if font: cu.font=font
    o=link(bpy.data.objects.new('t',cu),par); o.location=loc; o.rotation_euler=rot; return o
def limb(r0,r1,L_,m,par):
    """tapered capsule hanging down -z from its own origin"""
    V=[];F=[];u=20;prof=[]
    for k in range(6): a=math.pi/2*k/5; prof.append((r0*math.sin(a),r0*math.cos(a)))
    for k in range(6): a=math.pi/2*k/5; prof.append((r1*math.cos(a),-L_-r1*math.sin(a)))
    for r,z in prof:
        for j in range(u): t=2*math.pi*j/u; V.append((r*math.cos(t),r*math.sin(t),z))
    for i in range(len(prof)-1):
        for j in range(u): F.append((i*u+j,(i+1)*u+j,(i+1)*u+(j+1)%u,i*u+(j+1)%u))
    return mesh(V,F,m,par)
BLK=(.018,.016,.020)
class Toy:
    """head=(a,b,c,n) half sizes; faces -y; origin = hips (seat height when sitting)"""
    def __init__(s,name,head,skin,shirt,pants,hair,hairkind,brow=.0,lid=.35,shoes=(.75,.73,.70),wide=1.,tall=1.,extra=None):
        s.n=name; s.root=E(); a,b,c,n=s.h=head; s.lid0=lid; s.brow0=brow; sk=mat(skin,.55); s.skm=sk; sh=mat(shirt,.85,bump=.25); pt=mat(pants,.85,bump=.2); hr=mat(hair,.75,bump=.3,scale=90); W=wide; s.W=W; T=.40*tall; s.T=T
        s.tor=E(s.root); V=[];F=[];u=36                                                # torso: soft bell
        prof=[(.0,.0),(.115,.0),(.150,.02),(.158,.08),(.150,.20),(.135,T-.10),(.115,T-.04),(.080,T-.005),(.045,T+.005),(0,T+.006)]
        for r,z in prof:
            for j in range(u): t=2*math.pi*j/u; V.append((math.copysign(abs(math.cos(t))**.8,math.cos(t))*r*W*1.12,math.copysign(abs(math.sin(t))**.8,math.sin(t))*r*.86,z))
        F=[(i*u+j,i*u+(j+1)%u,(i+1)*u+(j+1)%u,(i+1)*u+j) for i in range(len(prof)-1) for j in range(u)]; o=mesh(V,F,sh,s.tor); k=o.modifiers.new('s','SUBSURF'); k.levels=k.render_levels=1
        s.neck=E(s.tor,(0,0,T-.01)); cyl(.045,.09,sk,(0,0,.02),s.neck); s.head=E(s.neck,(0,0,.045+c)); se(a,b,c,n,sk,s.head)
        for g in(-1,1): sphere(.034,sk,(g*(a-.004),.01,-.02),s.head,(.55,.9,1.15))
        s.face=E(s.head); ew=mat((.86,.85,.82),.25,coat=.5); bk=mat(BLK,.25,coat=.6); s.eye=[];s.pup=[];s.lid=[];s.brow=[]
        s.ex=ex=a*.40; s.ez=ez=c*.10; er=.046
        for g in(-1,1):
            y=s.surf(g*ex,ez); e=E(s.head,(g*ex,y+.012,ez)); e.rotation_euler=(0,0,g*.20); sphere(er,ew,(0,0,0),e,(1,.55,1.06)); p=sphere(er*.50,bk,(0,-er*.40,0),e,(1,.42,1)); sphere(er*.13,mat((1,1,1),.2,emit=1.),(-.008,-er*.60,.010),p,(1,.5,1)); s.eye.append(e); s.pup.append(p)
            V=[];F=[];q=18                                                              # eyelid: spherical cap that rotates down over the eye
            for i in range(9):
                t=math.pi/2*i/8
                for j in range(q+1): f=math.pi*j/q; V.append((er*1.07*math.cos(f),-er*.63*math.sin(f)*math.cos(t),er*1.12*math.sin(f)*math.sin(t)))
            F=[(i*(q+1)+j,i*(q+1)+j+1,(i+1)*(q+1)+j+1,(i+1)*(q+1)+j) for i in range(8) for j in range(q)]; ld=mesh(V,F,mat(tuple(x*.80 for x in skin),.55),e); s.lid.append(ld)
            br=rbox(.078,.018,.020,hr,(g*ex,s.surf(g*ex,ez+.085)-.004,ez+.085),s.head,.008); s.brow.append(br)
        sphere(.026,mat(tuple(min(1,x*1.02) for x in skin),.5),(0,s.surf(0,-c*.16)-.004,-c*.16),s.head,(1.05,.8,.9))
        s.mz=-c*.47; s.mouth=E(s.head,(0,s.surf(0,s.mz)-.0015,s.mz)); s.mline=rbox(.070,.010,.013,mat(BLK,.5),(0,0,0),s.mouth,.006); s.mo=E(s.mouth); se(.040,.010,.030,2.6,mat((.06,.012,.015),.6),s.mo,u=28,v=16); s.tg=sphere(.020,mat((.60,.16,.15),.5),(0,-.004,-.016),s.mo,(1.1,.45,.6)); s.teeth=rbox(.048,.006,.010,mat((.85,.84,.80),.3),(0,-.008,.020),s.mo,.003)
        s.hair(hairkind,hr); s.arm={};s.leg={}
        for g,k in((-1,'r'),(1,'l')):
            sh0=E(s.tor,(g*.150*W,0,T-.075)); u_=limb(.050,.044,.150,sh,sh0); el=E(sh0,(0,0,-.150)); limb(.044,.040,.105,sh,el); hd=E(el,(0,0,-.150)); sphere(.045,sk,(0,0,-.008),hd,(1,.8,1.1)); sphere(.019,sk,(-g*.036,-.008,.005),hd,(1,1,1.3)); s.arm[k]=(sh0,el,hd)
            hp=E(s.root,(g*.075*W,0,.045)); limb(.066,.056,.185,pt,hp); kn=E(hp,(0,0,-.185)); limb(.056,.050,.150,pt,kn); ft=E(kn,(0,0,-.195)); f_=se(.056,.092,.042,2.8,mat(shoes,.5),ft,(0,-.034,.0),u=28,v=16); s.leg[k]=(hp,kn,ft)
        if extra: extra(s)
    def surf(s,x,z): a,b,c,n=s.h; return -b*max(0.,1-abs(x/a)**n-abs(z/c)**n)**(1/n)
    def hair(s,kind,m):
        a,b,c,n=s.h; g=.014; q0=min(.90,(s.ez+.112)/c); n0=len(CUR[0].objects)
        if kind=='crop': se(a,b,c,n,m,s.head,zmin=lambda p:p[2]>c*q0-.03*(p[1]/b)-(.75*c if p[1]>b*.15 else 0),grow=g)
        if kind=='mop':
            se(a,b,c,n,m,s.head,zmin=lambda p:p[2]>c*q0-(.75*c if p[1]>b*.15 else 0),grow=g+.006); r=np.random.default_rng(3)
            for k in range(34): t=r.uniform(0,6.28); q=r.uniform(0,.95); x,y=math.cos(t)*q*a*.92,math.sin(t)*q*b*.92; z=c*max(0,1-abs(x/a)**n-abs(y/b)**n)**(1/n); sphere(r.uniform(.040,.062),m,(x,y,max(z,c*q0)),s.head,(1,1,.8),16,10)
        if kind=='fade': se(a,b,c,n,m,s.head,zmin=lambda p:p[2]>c*q0-(.45*c if p[1]>b*.1 else 0),grow=.008); rbox(a*1.45,b*1.35,.060,m,(0,.01,c+.012),s.head,.03)
        if kind=='swoop':
            se(a,b,c,n,m,s.head,zmin=lambda p:p[2]>c*q0-(.85*c if p[1]>b*.2 else 0),grow=g)
            for k in range(6): sphere(.062,m,(-a*.70+k*a*.28,-b*.62,c*.99+.020*math.sin(k*.6+.4)),s.head,(1.25,1.05,.70),18,12)
        for o in list(CUR[0].objects)[n0:]:
            if len(o.data.polygons)>700: k=o.modifiers.new('so','SOLIDIFY'); k.thickness=.016; k.offset=-1
    # ------ acting
    def look(s,yaw=0.,pitch=0.,roll=0.): s.head.rotation_euler=(pitch,roll,yaw)
    def eyes(s,x=0.,z=0.,lid=None,blink=0.):
        l=s.lid0 if lid is None else lid; l=lerp(l,1.,blink)
        for e,p,d in zip(s.eye,s.pup,s.lid): p.location=(.016*x,-.046*.40,.016*z); d.rotation_euler=(lerp(-.95,1.52,l),0,0)
    def brows(s,h=0.,ang=0.):
        for g,b in zip((-1,1),s.brow): z=s.ez+.085+.022*h; b.location=(g*s.ex,s.surf(g*s.ex,min(z,s.h[2]*.86))-.006,z); b.rotation_euler=(0,-g*(ang+s.brow0),g*.12)
    def talk(s,o=0.,smile=0.,w=1.):
        """o: how open 0..1"""
        op=o>.10; s.mline.hide_render=op; s.mo.hide_render=not op
        for c_ in s.mo.children: c_.hide_render=not op
        s.mo.scale=(lerp(.70,1.0,o)*w,1,max(.12,o)); s.mline.scale=(w,1,1); s.mline.rotation_euler=(0,smile,0)
    def limb(s,which,k,a,b,c=None):
        A=(s.arm if which=='arm' else s.leg)[k]; A[0].rotation_euler=a; A[1].rotation_euler=b
        if c is not None: A[2].rotation_euler=c
    def sit(s,spread=.10):
        for k,g in(('r',-1),('l',1)): s.limb('leg',k,(-1.50,0,g*spread),(1.42,0,0),(0.05,0,0))
        s.tor.rotation_euler=(-.10,0,0)
    def stand(s):
        for k in 'rl': s.limb('leg',k,(0,0,0),(0,0,0),(0,0,0))
        s.tor.rotation_euler=(0,0,0)
    def phone_hold(s,k='r',up=.0): g=-1 if k=='r' else 1; s.limb('arm',k,(-.55-.35*up,g*-.15,g*-.35),(-1.75,0,g*.25),(0,0,0))
    def rest(s,k): g=-1 if k=='r' else 1; s.limb('arm',k,(-.35,g*-.10,0),(-.85,0,g*-.30))
    def show(s,on): 
        def r(o):
            o.hide_render=not on
            for c_ in o.children: r(c_)
        r(s.root)
