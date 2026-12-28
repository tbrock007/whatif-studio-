import bpy,math,os,sys,random
import numpy as np
from mathutils import Vector,Matrix
H0=os.path.dirname(os.path.abspath(__file__)); random.seed(3)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; COLL=sc.collection; IDN=[0]; AIR=[]; LEG=[[],[]]; PUP=[]; CH=[]
def lin(h): h=h.lstrip('#'); return tuple((c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in (0,2,4)))+(1,)
MC={}
def mat(h,gl=0.,em=0.):
    k=(h,gl,em)
    if k in MC: return MC[k]
    m=bpy.data.materials.new(h); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; N.clear(); o=N.new('ShaderNodeOutputMaterial')
    if em: s=N.new('ShaderNodeEmission'); s.inputs[0].default_value=lin(h); s.inputs[1].default_value=em
    else: s=N.new('ShaderNodeBsdfDiffuse'); s.inputs[0].default_value=lin(h)
    L.new(s.outputs[0],o.inputs[0]); m['gl']=gl; MC[k]=m; return m
def new(V,F,m,par=None,smooth=True,sub=0,grp=None,fine=0):
    me=bpy.data.meshes.new('m'); me.from_pydata([tuple(v) for v in V],[],F); me.validate(); o=bpy.data.objects.new('o',me); COLL.objects.link(o); me.materials.append(m)
    if smooth: me.shade_smooth()
    if sub: s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=sub
    if par: o.parent=par
    IDN[0]+=1; o.pass_index=IDN[0]; o['fine']=fine; return o
def cap(V,F,n,k):
    F.append(tuple(range(n))[::-1]); F.append(tuple((k-1)*n+i for i in range(n)))
def loft(R,m,n=28,**k):
    """R: (cx,cy,cz,rx,ry,power)"""
    V=[];F=[]
    for cx,cy,cz,rx,ry,p in R:
        for i in range(n):
            a=2*math.pi*i/n; c,s=math.cos(a),math.sin(a); V.append((cx+rx*math.copysign(abs(c)**(2/p),c),cy+ry*math.copysign(abs(s)**(2/p),s),cz))
    for j in range(len(R)-1):
        for i in range(n): F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    cap(V,F,n,len(R)); return new(V,F,m,**k)
def cr(P,n=8):
    P=[Vector(p) for p in P]; Q=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; o=[]
    for i in range(1,len(Q)-2):
        for k in range(n):
            t=k/n; a,b,c,d=Q[i-1:i+3]; o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o+[P[-1]]
def tube(P,R,m,n=14,flat=1.,up=(0,0,1),k=8,**kw):
    C=cr(P,k); T=len(C); V=[];F=[]; up=Vector(up)
    for j,c in enumerate(C):
        d=(C[min(j+1,T-1)]-C[max(j-1,0)]).normalized(); x=d.cross(up); x=x.normalized() if x.length>1e-4 else Vector((1,0,0)); y=x.cross(d)
        u=j/(T-1)*(len(R)-1); i=min(int(u),len(R)-2); r=R[i]+(R[i+1]-R[i])*(u-i)
        for a in range(n): q=2*math.pi*a/n; V.append(c+x*(r*math.cos(q))+y*(r*flat*math.sin(q)))
    for j in range(T-1):
        for i in range(n): F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    cap(V,F,n,T); return new(V,F,m,**kw)
def ball(c,r,m,n=20,**k):
    r=(r,)*3 if isinstance(r,(int,float)) else r
    return loft([(c[0],c[1],c[2]+r[2]*math.sin(a),r[0]*max(.02,math.cos(a)),r[1]*max(.02,math.cos(a)),2) for a in [(-.5+i/11)*math.pi for i in range(12)]],m,n,**k)
def box(c,s,m,rot=(0,0,0),**k):
    M=Matrix.Rotation(rot[2],3,'Z')@Matrix.Rotation(rot[1],3,'Y')@Matrix.Rotation(rot[0],3,'X'); V=[Vector(c)+M@Vector((x*s[0]/2,y*s[1]/2,z*s[2]/2)) for z in(-1,1) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]
    return new(V,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,smooth=False,**k)
def flat(P,m,**k): return new(P,[tuple(range(len(P)))],m,smooth=False,**k)
def disc(c,r,h,m,rot=(0,0),n=28,**k):
    o=loft([(0,0,-h/2,r,r,2),(0,0,h/2,r,r,2)],m,n,smooth=False,**k); o.matrix_world=Matrix.Translation(c)@Matrix.Rotation(rot[0],4,'X')@Matrix.Rotation(rot[1],4,'Y'); return o
# ---------------------------------------------------------------- agent
CREAM='#F6E7CC';INK='#2A2A50';SKIN='#E8834E';SKD='#C95A3C';WH='#FFFAF0';HAIR='#2A2147'
TOR=[(0,.0,.80,.29,.20,2.6),(0,0,.92,.27,.19,2.6),(0,0,1.05,.285,.195,2.6),(0,-.015,1.22,.39,.235,2.6),(0,-.02,1.38,.485,.25,2.7),(0,-.005,1.50,.50,.225,2.7),(0,.01,1.575,.40,.18,2.5),(0,.02,1.63,.20,.14,2.2)]
def torf(x,z,off=.012):
    for a,b in zip(TOR,TOR[1:]):
        if a[2]<=z<=b[2]: u=(z-a[2])/(b[2]-a[2]); u=u; r=[p+(q-p)*u for p,q in zip(a,b)]; break
    else: r=TOR[-1] if z>1 else TOR[0]
    t=min(.999,abs(x)/r[3]); return Vector((x,r[1]-r[4]*(1-t**r[5])**(1/r[5])-off,z))
def patch(A,B,m,off=.012,n=14,k=5,**kw):
    V=[];F=[]
    A=cr([Vector((a[0],0,a[1])) for a in A],n); B=cr([Vector((b[0],0,b[1])) for b in B],n); T=len(A)
    for j in range(T):
        for i in range(k+1): p=A[j].lerp(B[min(j,len(B)-1)],i/k); V.append(torf(p.x,p.z,off))
    for j in range(T-1):
        for i in range(k): a=j*(k+1)+i; F.append((a,a+1,a+k+2,a+k+1))
    o=new(V,F,m,**kw); s=o.modifiers.new('t','SOLIDIFY'); s.thickness=.012; s.offset=0; return o
def agent():
    c=mat(CREAM);k=mat(INK);w=mat(WH);s=mat(SKIN)
    for sx in(-1,1):                                                   # legs, shoes
        tube([(sx*.13,0,.88),(sx*.17,-.01,.48),(sx*.21,.01,.10)],[.150,.105,.080],k)
        tube([(sx*.21,.10,.075),(sx*.23,-.08,.085),(sx*.27,-.30,.06),(sx*.28,-.38,.05)],[.070,.095,.090,.035],mat('#24203C',.5),flat=.75,fine=1)
        tube([(sx*.21,.14,.016),(sx*.23,-.08,.016),(sx*.27,-.30,.014),(sx*.285,-.42,.016)],[.075,.098,.094,.04],mat('#8A5A3C'),flat=.17,fine=1)
    loft(TOR,c,40,sub=1)
    patch([(-.012,1.10),(-.085,1.32),(-.115,1.585)],[(.012,1.10),(.085,1.32),(.115,1.585)],w,.010,fine=1)
    for sx in(-1,1):
        patch([(sx*.012,1.085),(sx*.090,1.32),(sx*.110,1.60)],[(sx*.020,1.075),(sx*.225,1.36),(sx*.190,1.595)],mat('#2A2748'),.026,fine=1)
        patch([(sx*.012,1.075),(sx*.02,.95),(sx*.05,.81)],[(sx*.026,1.075),(sx*.034,.95),(sx*.066,.81)],mat('#D3B793'),.008,fine=1)
        patch([(sx*.15,.965),(sx*.25,.975)],[(sx*.15,.935),(sx*.25,.945)],mat('#D3B793'),.012,fine=1)
    for z in(1.02,.93): p=torf(.045,z,.016); ball(p,(.018,.012,.018),k,10,fine=1)
    for z in(1.20,1.30,1.40): p=torf(0,z,.024); ball(p,(.010,.008,.010),k,8,fine=1)
    p=torf(-.27,1.36,.02); box(p,(.12,.02,.012),mat('#E4483C'),fine=1); new([p+Vector(q) for q in((-.055,-.012,.006),(-.02,-.022,.085),(0,-.012,.05),(.025,-.022,.095),(.055,-.012,.006))],[(0,1,2),(0,2,4),(2,3,4)],mat('#E4483C'),smooth=False,fine=1)
    for sx in(-1,1): new([(0,-.20,1.60),(sx*.125,-.215,1.655),(sx*.135,-.215,1.60),(sx*.125,-.215,1.545)],[(0,1,2),(0,2,3)],k,smooth=False,fine=1).modifiers.new('t','SOLIDIFY').thickness=.05
    ball((0,-.225,1.60),(.030,.03,.032),k,10,fine=1); tube([(0,.02,1.58),(0,.01,1.72)],[.135,.125],s); loft([(0,.0,1.585,.150,.150,2),(0,.0,1.655,.138,.140,2)],w,fine=1)
    HD=[(0,-.045,1.665,.075,.085,2.6),(0,-.040,1.690,.125,.130,3),(0,-.025,1.755,.158,.162,3.2),(0,-.01,1.845,.160,.170,3),(0,0,1.93,.152,.168,2.8),(0,.01,2.00,.142,.160,2.6),(0,.015,2.06,.112,.130,2.4),(0,.02,2.09,.05,.06,2)]
    loft(HD,s,36,sub=1,fine=2)
    for sx in(-1,1):
        ball((sx*.168,.0,1.855),(.026,.045,.058),mat(SKD),fine=2)
        ball((sx*.066,-.160,1.905),(.036,.022,.025),w,16,fine=3); PUP.append(ball((sx*.062,-.181,1.900),(.013,.007,.015),k,12,fine=3))
        tube([(sx*.022,-.176,1.918),(sx*.066,-.190,1.922),(sx*.108,-.166,1.914)],[.012,.016,.010],mat(SKD),8,fine=3)          # heavy lids
        tube([(sx*.014,-.190,1.945),(sx*.07,-.196,1.962),(sx*.132,-.150,1.958)],[.017,.024,.010],mat(HAIR),10,fine=3)              # brows
        tube([(0,-.212,1.800),(sx*.055,-.212,1.792),(sx*.105,-.180,1.765),(sx*.130,-.150,1.735)],[.030,.034,.027,.005],mat(HAIR),12,fine=3)   # moustache
        tube([(sx*.152,-.055,2.0),(sx*.166,-.050,1.93),(sx*.166,-.045,1.86)],[.026,.022,.012],mat(HAIR),10,fine=2)
    loft([(0,-.225,1.815,.040,.040,2.4),(0,-.215,1.850,.036,.036,2.4),(0,-.195,1.90,.021,.022,2.2),(0,-.178,1.945,.017,.012,2)],mat('#EC7446'),16,sub=1,fine=2)
    tube([(-.03,-.168,1.715),(.03,-.168,1.715)],[.006,.006],mat('#8E3B34'),8,fine=3)
    loft([(0,.045,1.90,.158,.135,2.8),(0,.03,1.99,.160,.165,2.7),(0,.02,2.045,.146,.165,2.5),(0,.03,2.085,.10,.125,2.2),(0,.04,2.10,.03,.04,2)],mat(HAIR,.6),30,sub=1,fine=2)
    tube([(.135,-.085,2.0),(.075,-.155,2.055),(-.03,-.165,2.10),(-.12,-.11,2.085),(-.165,-.02,2.02)],[.022,.040,.050,.042,.02],mat(HAIR,.6),14,fine=2)
    for q in(0,1): tube([(.09-q*.03,-.185+q*.02,2.075+q*.025),(-.02,-.195+q*.03,2.125+q*.018),(-.11,-.13+q*.02,2.118+q*.015)],[.004,.009,.004],mat('#6E63B8'),6,fine=3)
    # arms: doing up a cufflink, dead serious
    tube([(-.36,.0,1.475),(-.52,-.03,1.36),(-.62,-.12,1.12),(-.585,-.20,1.03),(-.42,-.34,1.05),(-.20,-.43,1.12)],[.125,.140,.122,.120,.108,.088],c,18,sub=1)
    tube([(-.215,-.427,1.118),(-.165,-.437,1.130)],[.082,.080],w,16,fine=1); ball((-.17,-.522,1.135),.017,mat('#F6B93B',1.),10,fine=2)
    tube([(.36,.0,1.475),(.52,-.03,1.36),(.62,-.12,1.10),(.60,-.22,.99),(.42,-.42,1.01),(.20,-.53,1.09)],[.125,.140,.122,.120,.108,.088],c,18,sub=1)
    tube([(.215,-.527,1.085),(.165,-.537,1.097)],[.080,.078],w,16,fine=1)
    def hand(p,d,up,sx,curl):
        p=Vector(p);d=Vector(d).normalized();u=Vector(up); s_=d.cross(u).normalized()*sx;u=s_.cross(d)*sx
        tube([p-d*.03,p+d*.05,p+d*.13],[.055,.080,.070],s,16,flat=.62,up=u,fine=2)
        for i in range(4):
            q=p+d*.115+s_*(.052-.035*i); tube([q,q+d*.055+u*.012,q+d*(.085-.03*curl)-u*(.05*curl),q+d*(.05-.05*curl)-u*(.085*curl)],[.024,.023,.021,.017],mat(['#EE8C55','#DC7443','#EE8C55','#D96C40'][i]),10,fine=2)
        q=p+d*.03+s_*.055; tube([q,q+s_*.05+d*.03,q+s_*.045+d*.085],[.026,.025,.018],s,10,fine=2)
    hand((-.15,-.44,1.133),(1,-.10,.02),(0,-.35,1),1,.8); hand((.15,-.54,1.10),(-1,.12,.22),(0,-1,.35),-1,1.)
    # shop tag nobody told him about
    tube([(.54,-.30,.90),(.58,-.36,.84),(.585,-.44,.80)],[.003,.003,.003],mat(WH),6,fine=2)
    T=[Vector(q) for q in((.54,-.445,.80),(.635,-.45,.785),(.615,-.46,.63),(.52,-.455,.645))]; flat(T,mat('#F9C23C'),fine=2)
    for a,b in((.30,.38),(.50,.56),(.66,.72)):
        f=lambda u,v:(T[0].lerp(T[1],u)).lerp(T[3].lerp(T[2],u),v)+Vector((0,-.004,0)); flat([f(.2,a),f(.8,a),f(.8,b),f(.2,b)],mat('#D93B36'),fine=2)
FACE=os.environ.get('FACE','F')
FACES=dict(
 E=dict(skin='#C98258',shade='#8E4C36',lip='#9A5245',hair='#231B2C',hl='#574A70',style='crop',fuzz='stub',w=1.05,h=1.03,nose=1.10,brow=1.15,jaw=1.15,gaunt=1.75,age=.6,jw=1.045,hood=.0042,tilt=.13,iris='#7A4E24',big=1),
 F=dict(skin='#A9694A',shade='#6E3C30',lip='#83463C',hair='#E6C274',hl='#F6DD9A',style='buzz',fuzz='stub',w=1.08,h=1.01,nose=1.14,brow=1.05,jaw=1.3,gaunt=1.6,age=.9,jw=1.06,hood=.0046,tilt=.13,iris='#5A3A22',big=1,browc='#1F1721'),
 A=dict(skin='#DE9468',shade='#B5633F',lip='#B4604E',hair='#2E2230',hl='#6C5A86',style='part',fuzz=None,w=.95,h=1.07,nose=1.06,brow=1.0,jaw=1.0,gaunt=1.0,age=.4),
 B=dict(skin='#C9845A',shade='#96543A',lip='#94483E',hair='#1F1A30',hl='#5D6AA0',style='slick',fuzz='mo',w=.90,h=1.09,nose=1.0,brow=.85,jaw=.6,gaunt=1.5,age=.5),
 C=dict(skin='#D9956E',shade='#AB6249',lip='#A55A4C',hair='#8F8CA0',hl='#D6D3E0',style='part',fuzz=None,w=.92,h=1.08,nose=1.12,brow=1.0,jaw=.9,gaunt=1.5,age=1.,browc='#5C566A'),
 D=dict(skin='#8A5236',shade='#5F3428',lip='#74392F',hair='#1D1626',hl='#4B3C66',style='crop',fuzz=None,w=.96,h=1.04,nose=.98,brow=1.05,jaw=1.15,gaunt=.9,age=.1))
def head(f):
    """sculpted as one surface: sockets, cheekbones and jaw are planes for the brush to catch"""
    q=FACES[f]; s=mat(q['skin']);sh=mat(q['shade']);hr=mat(q['hair']);hl=mat(q['hl']);br=mat(q.get('browc',q['hair'])); n0=len(COLL.objects); g=q['gaunt'];J=q['jaw'];ag=q['age']
    HD=np.array([(-.060,1.655,.045,.055,2.2),(-.062,1.675,.082,.098,2.4),(-.052,1.705,.097,.122,2.5),(-.036,1.750,.119,.145,2.6),(-.018,1.820,.142,.162,2.4),(-.006,1.880,.149,.170,2.4),(.004,1.950,.146,.170,2.3),(.012,2.020,.128,.152,2.2),(.018,2.070,.090,.112,2.1),(.02,2.095,.035,.045,2)])
    HD[:,2]*=np.where(HD[:,1]<1.78,q.get('jw',1.),1.); H_=q.get('hood',0.)
    from scipy.interpolate import PchipInterpolator as PI; I_=[PI(HD[:,1],HD[:,i]) for i in(0,2,3,4)]
    B=[(.33,1.915,.011,.26,.013),(.36,1.884,-.019,.17,.019),(.86,1.846,.012*g,.24,.020),(.72,1.785,-.013*g,.24,.024),(1.18,1.728,.013*J,.24,.024),(1.75,1.93,-.006,.3,.04),(.20,1.822,.004,.12,.03)]
    M_=[(0,1.690,.013*J,.20,.017),(0,1.7665,.0075,.21,.0050),(0,1.7535,.0085,.17,.0055),(0,1.7600,-.004,.25,.0022),(0,1.737,-.006,.24,.007),(0,1.783,-.002,.05,.010),(0,1.918,-.004,.09,.012)]
    def bump(p,z):
        p=abs((p+math.pi)%(2*math.pi)-math.pi); return sum(A*math.exp(-((p-c)/sp)**2-((z-zc)/sz)**2) for c,zc,A,sp,sz in B+M_)
    def hs(p,z,off=0.,b=True):
        a=p-math.pi/2; cy_,rx,ry,pw=[float(k(min(2.094,max(1.656,z)))) for k in I_]; C,S_=math.cos(a),math.sin(a); o=off+(bump(p,z) if b else 0.); return Vector(((rx+o)*math.copysign(abs(C)**(2/pw),C),cy_+(ry+o)*math.copysign(abs(S_)**(2/pw),S_),z))
    def grid(fn,nu,nv,m,fine,wrap=False):
        V=[fn(i/nu,j/nv) for i in range(nu+(0 if wrap else 1)) for j in range(nv+1)]; F=[]
        for i in range(nu):
            for j in range(nv): a=i*(nv+1)+j; b=((i+1)%nu if wrap else i+1)*(nv+1)+j; F.append((a,b,b+1,a+1))
        return new(V,F,m,fine=fine)
    grid(lambda u,v:hs(u*2*math.pi-math.pi,1.655+.44*v),120,110,s,2,True)
    sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a)))); fr=lambda p:max(0.,math.cos(p))
    hi=q['style']=='crop'; rec=.012*ag
    line=lambda p:1.755+.115*sm(fr(p),.0,.22)+.085*sm(fr(p),.28,.52)+(.050+rec)*sm(fr(p),.52,.80)-(.004+rec*1.4)*sm(fr(p),.90,1.)
    th=(lambda p,u:.0016) if q['style']=='shaved' else (lambda p,u:.002+(.004+.013*fr(p))*sm(u,0,.30)*(1 if u<.8 else 1.)) if q.get('big') else (lambda p,u:.004+.013*sm(u,0,.35)) if hi else (lambda p,u:.003+.015*sm(u,0,.45))
    if q['style']=='buzz':                                              # barber line: flat front, square temples, faded sides
        def ln(p):
            p=abs(p); return 1.990-.005*(min(p,.62)/.62)**2-.058*sm(p,.60,.68)-.022*sm(p,.70,1.00)-.072*sm(p,1.02,1.10)+.075*sm(p,1.34,1.46)-.140*sm(p,1.85,2.25)
        hx=lambda c:[int(c[i:i+2],16) for i in(1,3,5)]; mx=lambda t:mat('#%02X%02X%02X'%tuple(int(x*(1-t)+y*t) for x,y in zip(hx(q['skin']),hx(q['hair']))))
        for t,z0,o_ in((.22,0,.0010),(.52,1.878,.0020),(.80,1.910,.0030),(1.,1.940,.0040)):
            lo=lambda p,z0=z0:max(ln(p),z0+.006*math.sin(p*9)) if abs(p)>.66 else ln(p)
            m_=mx(t).copy()                                                # cropped hair: darker roots showing through
            N=m_.node_tree.nodes; L=m_.node_tree.links; no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=95; no.inputs['Detail'].default_value=1.; ra=N.new('ShaderNodeValToRGB'); ra.color_ramp.elements[0].position=.40; ra.color_ramp.elements[1].position=.60
            c1=[x[0]*(1-t)+x[1]*t for x in zip(hx(q['skin']),hx(q['hair']))]; ra.color_ramp.elements[0].color=lin('#%02X%02X%02X'%tuple(int(a*.70+b*.30*.55) for a,b in zip(c1,hx(q['shade'])))); ra.color_ramp.elements[1].color=lin('#%02X%02X%02X'%tuple(int(a) for a in c1))
            L.new(no.outputs[0],ra.inputs[0]); L.new(ra.outputs[0],[n for n in N if n.type=='BSDF_DIFFUSE'][0].inputs[0])
            grid(lambda u,v:(lambda p:hs(p,lo(p)+(2.0945-lo(p))*v,o_*(1 if v>.02 else .3),False))(u*2*math.pi-math.pi),220,18,m_,3,True)
    else: grid(lambda u,v:(lambda p:hs(p,line(p)+(2.0945-line(p))*v,th(p,v),False))(u*2*math.pi-math.pi),72,16,hr,2,True)
    T=lambda P,R,m,n=8,flat=1.,fine=3:tube(P,R,m,n,flat=flat,fine=fine)
    if q['style']=='part':                                             # side part, swept over with some height at the front
        for k in range(8):
            v=k/7; y=-.150+.20*v; T([(.074,y+.020,2.036+.040*math.sin(v*3)),(.034,y-.008*(1-v),2.066+.036*math.sin(v*3)),(-.045,y-.004*(1-v),2.066+.030*math.sin(v*3)),(-.108,y+.03,2.030),(-.143,y+.055,1.975)],[.008,.018,.022,.019,.005],hr,10)
        for k in(0,1,2,4): v=k/7+.05; y=-.158+.20*v; T([(.05,y+.002,2.074+.036*math.sin(v*3)),(-.02,y-.012,2.090+.034*math.sin(v*3)),(-.092,y+.010,2.064+.012*math.sin(v*3))],[.002,.0065,.002],hl,6)
    elif q['style']=='slick':
        for k in range(8): x=-.108+.031*k; T([(x*1.0,-.142+abs(x)*.55,2.008),(x*.95,-.105+abs(x)*.4,2.056),(x*.80,-.01,2.092),(x*.55,.11,2.075)],[.008,.017,.018,.008],hr,10)
        for x in(-.05,.015,.08): T([(x,-.120+abs(x)*.5,2.060),(x*.85,-.03,2.106),(x*.65,.08,2.098)],[.002,.006,.002],hl,6)
    if q['style']=='crop' and q.get('big'):                            # cropped tight, pushed forward and up at the front
        for k in range(9): x=-.092+.023*k; T([(x,-.150+abs(x)*.50,2.024),(x*.97+.004,-.118+abs(x)*.4,2.050),(x*.88+.006,-.06,2.078),(x*.7,.03,2.088)],[.005,.0125,.0130,.005],hr,8)
        for x in(-.055,.0,.05): T([(x,-.112+abs(x)*.4,2.062),(x*.9,-.06,2.092),(x*.8,.0,2.097)],[.001,.0035,.001],hl,6)
    if q['fuzz']=='stub':
        c0=[int(q['skin'][i:i+2],16) for i in(1,3,5)]; c1=[int(q['shade'][i:i+2],16) for i in(1,3,5)]; sb=mat('#%02X%02X%02X'%tuple(int(a*.50+b*.46) for a,b in zip(c0,c1)))
        grid(lambda u,v:(lambda p:hs(p,1.660+(1.7425+.085*(1-sm(fr(p),.15,.85))-1.660)*v,.0008))(-1.75+3.5*u),70,14,sb,2)
    for sx in(-1,1):
        T([hs(sx*1.22,1.93,.008),hs(sx*1.26,1.875,.009),hs(sx*1.28,1.825,.006)],[.014,.013,.005] if not q.get('big') else [.003,.003,.001],hr if q['style']!='buzz' else s,8,.5)
        e=hs(sx*1.62,1.855,.004); ball(e,(.014,.032,.046),s,fine=2); ball(e+Vector((sx*.008,-.010,.004)),(.007,.016,.028),sh,fine=2)
        E=hs(sx*.36,1.8865,.0,False)+Vector((0,.012,0)); ball(E,(.027,.018,.0145),mat('#FFF8EC',0,.60),16,fine=3)
        PUP.append(ball(E+Vector((-sx*.002,-.0145,-.0008)),(.0122,.006,.0125),mat(q.get('iris','#4A2C22')),14,fine=3)); PUP.append(ball(E+Vector((-sx*.002,-.0178,-.0008)),(.0066,.004,.0070),mat('#120C16'),10,fine=3))
        T([E+Vector((-sx*.030,-.008,.001)),E+Vector((-sx*.010,-.0195,.0105-H_)),E+Vector((sx*.012,-.0175,.0110-H_)),E+Vector((sx*.033,-.001,.001-H_*.6))],[.0045,.0075+H_*.5,.0078+H_*.5,.0040],s,8)
        T([E+Vector((-sx*.028,-.0125,.0005)),E+Vector((-sx*.010,-.0245-H_*.3,.0062-H_*1.25)),E+Vector((sx*.012,-.0225-H_*.3,.0068-H_*1.25)),E+Vector((sx*.034,-.006,-.001))],[.0014,.0024,.0026,.0014],mat('#33202A'),6)
        T([E+Vector((-sx*.024,-.010,-.009)),E+Vector((0,-.0185,-.0142)),E+Vector((sx*.028,-.006,-.008))],[.0025,.0040,.0020],s,8)
        if ag>.3: T([hs(sx*.24,1.862,.001),hs(sx*.36,1.855,.002),hs(sx*.52,1.864,.001)],[.0010,.0018,.0010],sh,6); T([hs(sx*.19,1.812,.002),hs(sx*.27,1.788,.002),hs(sx*.33,1.766,.002)],[.0008,.0026*(.6+ag*.5),.0008],sh,6)
        b=q['brow']; T([hs(sx*.115,1.9075-H_*1.1,.005),hs(sx*.30,1.9185-H_*2.0,.008),hs(sx*.52,1.9250-H_*2.3,.007),hs(sx*.70,1.9110-H_*1.2,.003)],[.0060*b,.0088*b,.0070*b,.0022*b],br,8,.8)
    n=q['nose']; N0=hs(0,1.80,0).y; Y=lambda y:N0-y*n
    loft([(0,Y(.002),1.7965,.020*n,.014,2.3),(0,Y(.012),1.806,.0215*n,.026*n,2.2),(0,Y(.015),1.820,.0185*n,.029*n,2.1),(0,Y(.010),1.845,.0130,.024*n,2.1),(0,Y(.004),1.875,.0115,.019,2.1),(0,Y(.000),1.902,.0125,.013,2.1),(0,Y(-.004),1.922,.014,.007,2)],s,20,sub=1,fine=3)
    for sx in(-1,1): ball((sx*.0205*n,Y(.006),1.8085),(.0098,.0135,.0105),s,12,fine=3); ball((sx*.0105*n,Y(.017),1.7985),(.0062,.0085,.0030),sh,10,fine=3)
    T([hs(-.27,1.7590,.0015),hs(-.12,1.7612,.0020),hs(0,1.7602,.0022),hs(.12,1.7612,.0020),hs(.27,1.7575,.0015)],[.0012,.0022,.0020,.0022,.0012],mat('#5B2A2A'),6)
    grid(lambda u,v:hs((u-.5)*.46,1.7625+.0085*v*math.sin(math.pi*min(1,max(0,u))),.0012),18,4,mat(q['lip']),3)
    grid(lambda u,v:hs((u-.5)*.38,1.7585-.0100*v*math.sin(math.pi*min(1,max(0,u))),.0012),18,4,mat(q['lip']),3)
    if q['fuzz']=='mo':
        for sx in(-1,1): T([hs(sx*.025,1.7765,.002),hs(sx*.14,1.7755,.003),hs(sx*.28,1.7690,.003),hs(sx*.40,1.7635,.002)],[.0022,.0036,.0030,.0008],hr,8)
    if ag<.9: T([hs(.555,1.948,.002),hs(.520,1.918,.009),hs(.565,1.868,.003)],[.0008,.0020,.0008],mat('#F0B792' if f!='D' else '#B97E60'),6)
    N_=Vector((0,-.016,1.636)); B_=Vector((0,0,1.655)); K=Vector((.80*q['w'],.80,.80*q['h']))
    tl=q.get('tilt',0.); ct,st_=math.cos(tl),math.sin(tl)
    for o in list(COLL.objects)[n0:]:
        for v in o.data.vertices: d=v.co-B_; x_,y_,z_=d.x*K.x,d.y*K.y,(d.z-.05)*K.z; v.co=N_+Vector((x_,y_*ct-z_*st_,y_*st_+z_*ct+.05*K.z))
# ---------------------------------------------------------------- the agent, v2: lean, dead straight
def agent2():
    global TOR
    TOR=[(0,.0,.865,.218,.150,2.5),(0,0,.97,.198,.136,2.5),(0,0,1.12,.186,.128,2.5),(0,-.012,1.27,.232,.150,2.5),(0,-.016,1.41,.295,.164,2.7),(0,-.004,1.515,.312,.144,2.7),(0,.01,1.575,.225,.115,2.4),(0,.02,1.615,.105,.085,2.1)]
    BG=FACES[FACE].get('big')
    if BG: TOR=[(0,.0,.865,.222,.155,2.5),(0,0,.97,.205,.145,2.5),(0,0,1.12,.215,.150,2.5),(0,-.018,1.27,.292,.186,2.5),(0,-.028,1.41,.365,.205,2.7),(0,-.006,1.515,.372,.170,2.6),(0,.012,1.580,.265,.138,2.3),(0,.02,1.635,.120,.105,2.1)]
    J='#4A4759' if BG else '#1F7A62';JD='#2C293A' if BG else '#14523F';BL='#25223F';c=mat(J);k=mat(BL);w=mat(WH);S1='#BE7046';SD='#94492F';s=mat(S1);HR='#2C2338';SV='#B4AEC6';hr=mat(HR)
    for sx in(-1,1):
        tube([(sx*.092,0,.97),(sx*.115,-.02,.55),(sx*.145,.01,.09)],[.122,.090,.062] if BG else [.104,.076,.058],k,18)
        tube([(sx*.145,.075,.060),(sx*.155,-.05,.066),(sx*.180,-.20,.045),(sx*.188,-.275,.036)],[.046,.062,.054,.020],mat('#1E1A30'),flat=.72,fine=1)
        tube([(sx*.145,.09,.011),(sx*.155,-.05,.011),(sx*.180,-.20,.010),(sx*.190,-.29,.011)],[.048,.064,.056,.022],mat('#8A5A3C'),flat=.16,fine=1)
    loft(TOR,c,40,sub=1)
    zt=1.628 if BG else 1.575; wt=.085 if BG else .078; patch([(-.008,1.17),(-.066,1.40),(-wt,zt)],[(.008,1.17),(.066,1.40),(wt,zt)],mat('#16131F') if BG else w,.008,fine=1)
    for sx in(-1,1):
        patch([(sx*.008,1.155),(sx*.060,1.38),(sx*.084,1.625 if BG else 1.59)],[(sx*.014,1.145),(sx*(.165 if BG else .140),1.415),(sx*(.110 if BG else .120),1.622 if BG else 1.585)],mat('#363346' if BG else '#17142A'),.018,fine=2)
        patch([(sx*.008,1.145),(sx*.012,1.03),(sx*.045,.875)],[(sx*.017,1.145),(sx*.021,1.03),(sx*.055,.875)],mat(JD),.006,fine=1)
        patch([(sx*.105,1.045),(sx*.175,1.055)],[(sx*.105,1.025),(sx*.175,1.035)],mat(JD),.008,fine=1)
        patch([(sx*.150,1.30),(sx*.135,1.18),(sx*.140,1.06)],[(sx*.157,1.30),(sx*.142,1.18),(sx*.147,1.06)],mat(JD),.005,fine=1)
    for z in(1.10,1.02): ball(torf(.026,z,.012),(.012,.008,.012),mat('#17142A'),10,fine=2)
    for z in(() if BG else (1.26,1.33,1.40)): ball(torf(0,z,.016),(.007,.006,.007),k,8,fine=2)
    p=torf(-.175,1.385,.014); new([p+Vector(q) for q in((-.036,0,-.008),(.036,-.002,-.002),(.034,-.008,.022),(.012,-.010,.040),(-.006,-.010,.026),(-.030,-.008,.034))],[(0,1,2,3,4,5)],mat('#F2B53C'),smooth=False,fine=2)
    for sx in(() if BG else (-1,1)): new([(0,-.150,1.585),(sx*.078,-.158,1.618),(sx*.082,-.158,1.585),(sx*.078,-.158,1.552)],[(0,1,2),(0,2,3)],mat('#17142A'),smooth=False,fine=2).modifiers.new('t','SOLIDIFY').thickness=.03
    if not BG: ball((0,-.166,1.585),(.017,.018,.019),mat('#17142A'),10,fine=2)
    s=mat(FACES[FACE]['skin']); S1=FACES[FACE]['skin']; F1=[FACES[FACE]['skin'],FACES[FACE]['shade']]*2
    head(FACE)
    if BG:
        tube([(0,.03,1.55),(0,.012,1.72)],[.112,.100],s,20,fine=1); tn=mat('#1B1728'); loft([(0,.018,1.545,.150,.140,2.1),(0,.012,1.600,.118,.120,2),(0,.008,1.650,.108,.112,2),(0,.008,1.668,.104,.108,2)],tn,28,fine=1); tube([(.110*math.cos(t),.008+.114*math.sin(t),1.664) for t in [i*math.pi/8 for i in range(17)]],[.008,.008],mat('#2B2540'),8,k=2,fine=2)
    else:
        tube([(0,.025,1.55),(0,.012,1.68)],[.080,.074],s,fine=1); loft([(0,.012,1.560,.086,.092,2),(0,.008,1.610,.079,.086,2),(0,.008,1.638,.074,.081,2)],w,fine=1); [new([(sx*.004,-.088,1.622),(sx*.058,-.062,1.640),(sx*.070,-.085,1.588),(sx*.030,-.118,1.578)],[(0,1,2,3)],w,smooth=False,fine=2) for sx in(-1,1)]
    # ---- arms, still the cufflink
    tube([(-.240,.0,1.468),(-.395,-.01,1.395),(-.445,-.06,1.23),(-.425,-.15,1.10),(-.29,-.29,1.085),(-.125,-.315,1.145)] if BG else [(-.215,.0,1.505),(-.320,-.01,1.43),(-.372,-.05,1.25),(-.365,-.13,1.125),(-.26,-.25,1.105),(-.125,-.315,1.145)],[.100,.114,.092,.082,.070,.050] if BG else [.080,.086,.068,.064,.057,.046],c,18,sub=1)
    tube([(.240,.0,1.468),(.395,-.01,1.395),(.445,-.06,1.23),(.425,-.15,1.10),(.29,-.29,1.085),(.125,-.385,1.115)] if BG else [(.215,.0,1.505),(.320,-.01,1.43),(.374,-.05,1.24),(.368,-.14,1.10),(.27,-.29,1.08),(.120,-.385,1.115)],[.100,.114,.092,.082,.070,.050] if BG else [.080,.086,.068,.064,.057,.046],c,18,sub=1)
    tube([(-.140,-.310,1.140),(-.098,-.324,1.154)],[.045,.044],mat('#1B1728') if BG else w,16,fine=2); (tube([(-.150+.0,-.306,1.137),(-.128,-.314,1.144)],[.051,.051],mat('#E8A53A'),18,fine=2),ball((-.142,-.362,1.146),(.024,.008,.024),mat('#FFF3D6'),14,fine=3)) if BG else ball((-.118,-.364,1.158),.0095,mat('#F6B93B'),10,fine=3)
    tube([(.136,-.378,1.111),(.096,-.396,1.122)],[.045,.044],mat('#1B1728') if BG else w,16,fine=2)
    def hand(p,d,u,sx,Fg,th):
        p=Vector(p);d=Vector(d).normalized();u=Vector(u); a=d.cross(u).normalized()*sx; u=a.cross(d)*sx; g=lambda f,x,h:p+d*f+a*x+u*h
        tube([g(-.02,0,0),g(.03,0,0),g(.075,0,.002)],[.030,.043,.038],s,16,flat=.55,up=u,fine=3)
        for i,(l,cu) in enumerate(Fg):
            x=.030-.020*i; tube([g(.068,x,.004),g(.068+.030*l,x,.012-.004*cu),g(.068+.052*l*(1-.35*cu),x,-.026*cu),g(.068+.050*l*(1-.9*cu),x,-.050*cu)],[.0125,.0122,.011,.009],mat(F1[i]),10,fine=3)
        tube([g(.0,.026,0),g(.028,.050,-.004),g(*th)],[.015,.014,.010],s,10,fine=3)
    hand((-.090,-.327,1.157),(1,-.16,.10),(0,-.45,1),1,[(1,.35),(1.05,.45),(1,.55),(.85,.65)],(.060,.052,-.010))
    hand((.086,-.402,1.126),(-1,.20,.17),(.1,-1,.35),-1,[(1.1,.25),(1.05,.75),(.95,.9),(.8,1.)],(.075,.030,-.030))
    # the tag
    tube([(.315,-.235,1.06),(.335,-.262,1.005),(.330,-.268,.965)],[.004,.004,.004],mat(WH),6,fine=2)
    T=[Vector(q) for q in((.292,-.270,.972),(.364,-.274,.962),(.350,-.282,.842),(.278,-.278,.852))]; flat(T,mat('#F9C23C'),fine=2)
    for a,b in((.30,.38),(.50,.56),(.66,.72)):
        f=lambda u,v:(T[0].lerp(T[1],u)).lerp(T[3].lerp(T[2],u),v)+Vector((0,-.004,0)); flat([f(.2,a),f(.8,a),f(.8,b),f(.2,b)],mat('#D93B36'),fine=2)
# ---------------------------------------------------------------- casino
def casino():
    RED='#A3203A';GO='#E8A53A';WOOD='#7A3328'
    flat([(-9,-5,0),(9,-5,0),(9,7,0),(-9,7,0)],mat('#8C1B38'))
    for i in range(-5,6):
        for j in range(-4,7):
            x,y=i*1.0+(j%2)*.5,j*.72
            for r,c,z in((.40,'#C9402F',.003),(.27,'#2B2350',.005),(.13,GO,.007)): flat([(x+r,y,z),(x,y+r*.72,z),(x-r,y,z),(x,y-r*.72,z)],mat(c))
    # back wall with three arches
    Y=5.2; wall=mat('#5B1F4A'); A=[-3.3,0,3.3]; hw=1.2; sp=4.3
    xs=[-7]+[v for a in A for v in(a-hw,a+hw)]+[7]
    for a,b in zip(xs[::2],xs[1::2]): flat([(a,Y,0),(b,Y,0),(b,Y,8),(a,Y,8)],wall)
    for a in A:
        n=20; arc=[(a+hw*math.cos(math.pi*(1-i/n)),Y,sp+hw*math.sin(math.pi*(1-i/n))) for i in range(n+1)]
        for p,q in zip(arc,arc[1:]): flat([p,q,(q[0],Y,8),(p[0],Y,8)],wall)
        box((a,Y,.30),(2*hw,.3,.6),mat(WOOD))
        tube([(a-hw,Y-.05,.6),(a-hw,Y-.05,2),(a-hw,Y-.05,sp)]+[tuple(Vector(p)-Vector((0,.05,0))) for p in arc[2:-2:4]]+[(a+hw,Y-.05,sp),(a+hw,Y-.05,2),(a+hw,Y-.05,.6)],[.09,.09],mat(GO),10,up=(0,1,0),k=5)
        for x in(a-.02,): tube([(x,Y,.6),(x,Y,2.4),(x,Y,sp+hw)],[.035,.035],mat(GO),8,up=(0,1,0))
        for z in(2.3,sp): tube([(a-hw,Y,z),(a,Y,z),(a+hw,Y,z)],[.03,.03],mat(GO),8)
    for x in(-1.65,1.65,-4.95,4.95):
        loft([(x,Y-.25,z,r,r,2) for z,r in((0,.36),(.25,.36),(.3,.27),(4.9,.23),(5.0,.36),(5.3,.40),(5.35,.44),(5.5,.44))],mat('#D99A54'),24); 
        for s_ in(-1,1):                                                # curtains: real folds, tied back
            V=[];F=[];K=34;Z=[6.3,5.2,4.2,3.2,2.5,2.1,1.7,1.1,.5,.02]; WD=[.62,.60,.54,.44,.32,.22,.27,.34,.38,.40]
            for z,wd in zip(Z,WD):
                for i in range(K): u=i/(K-1); V.append((x+s_*(.20+wd*u),Y-.42-.075*math.sin(u*math.pi*2*4.5+.4*math.sin(z*1.3))*(.5+wd)-.06*math.sin(u*math.pi),z))
            for j in range(len(Z)-1):
                for i in range(K-1): F.append((j*K+i,j*K+i+1,(j+1)*K+i+1,(j+1)*K+i))
            new(V,F,mat(RED)); tube([(x+s_*.16,Y-.5,2.16),(x+s_*.32,Y-.62,2.08),(x+s_*.46,Y-.5,2.13)],[.045,.045],mat(GO),8)
    flat([(-9,-5,6.6),(-9,7,6.6),(9,7,6.6),(9,-5,6.6)],mat('#5A2C72'))
    for y in(0.4,2.6): box((0,y,6.45),(18,.35,.35),mat('#B9702F'))
    # sky outside
    im=bpy.data.images.load(H0+'/sky.png'); m=mat('#ffffff',0,1.0001); N=m.node_tree.nodes; t=N.new('ShaderNodeTexImage'); t.image=im; m.node_tree.links.new(t.outputs[0],[q for q in N if q.type=='EMISSION'][0].inputs[0])
    o=flat([(-10,11,-1.5),(10,11,-1.5),(10,11,11.8),(-10,11,11.8)],m); uv=o.data.uv_layers.new(); 
    for l,q in zip(uv.data,((0,0),(1,0),(1,1),(0,1))): l.uv=q
    o['sky']=1; o.visible_shadow=False
    # slots, left
    for i,(c,y) in enumerate((('#1F8A8C',1.1),('#E4572E',2.2),('#F0A830',3.3))):
        x=-2.35-.12*i; box((x,y,.85),(.85,.85,1.7),mat(c)); box((x+.05,y,1.95),(.75,.85,.5),mat('#2B2350')); ball((x,y,2.32),(.20,.20,.16),mat('#FFE08A',0,2.2))
        box((x+.435,y,1.32),(.03,.66,.42),mat(WH,0,.95)); 
        for k in(-1,0,1): ball((x+.46,y+k*.2,1.32),(.02,.07,.09),mat(['#E4483C','#2FA36B','#F6B93B'][k+1]),12)
        tube([(x+.30,y-.46,1.1),(x+.30,y-.56,1.35),(x+.30,y-.56,1.62)],[.028,.022],mat(GO),8); ball((x+.30,y-.56,1.66),.07,mat('#E4483C'))
    # roulette table, right, with somebody who had a bad night
    cx,cy=1.38,1.55; R=lambda z,a,b:(cx,cy,z,a,b,2.4)
    loft([R(.0,.35,.30),R(.12,.32,.27),R(.2,.18,.16),R(.6,.22,.2),R(.74,.95,.70)],mat(WOOD),30); loft([R(.74,1.12,.86),R(.80,1.20,.94),R(.88,1.20,.94),R(.90,1.12,.86)],mat('#B45A32'),36); loft([R(.895,1.05,.79),R(.906,1.05,.79)],mat('#1E9A6B'),36)
    disc((cx-.50,cy-.05,.95),.42,.10,mat('#B45A32')); disc((cx-.50,cy-.05,1.005),.36,.02,mat('#1F1B3A'))
    for i in range(16): a=i*math.pi/8; q=(cx-.50,cy-.05,1.02); flat([(q[0]+r*math.cos(b),q[1]+r*math.sin(b),q[2]) for r,b in((.20,a),(.33,a),(.33,a+.36),(.20,a+.36))],mat(['#D93B36','#17162B'][i%2]))
    tube([(cx-.50,cy-.05,1.0),(cx-.50,cy-.05,1.12),(cx-.50,cy-.05,1.2)],[.07,.03,.045],mat(GO),12)
    for sx,p in((-1,[(0,0,.95),(-.10,-.08,1.42),(-.02,-.26,1.86)]),(1,[(.26,0,.95),(.42,-.04,1.45),(.62,-.16,1.82)])):
        n0=len(COLL.objects); P=[(cx+.02+a,cy+.05+b,z) for a,b,z in p]; tube(P,[.15,.115,.085],mat('#3E3A6B'),16); e=Vector(P[-1]); tube([tuple(e+Vector((0,.0,-.02))),tuple(e+Vector((sx*.02,.02,.05)))],[.07,.07],mat('#F2C14E'),12); d=Vector((sx*.10,-.18,.06)); tube([tuple(e+Vector((0,.05,.08))),tuple(e+Vector((0,0,.10))+d*.7),tuple(e+Vector((0,0,.09))+d*1.5)],[.07,.092,.04],mat('#17162B'),14); LEG[(sx+1)//2]=(list(COLL.objects)[n0:],Vector(P[0]))
    for x,y,n,c in((.62,-.42,7,'#E4483C'),(.42,-.52,4,'#2B6CC4'),(-.72,-.55,5,'#F6B93B'),(.78,-.2,9,'#2FA36B')):
        for i in range(n): disc((cx+x+random.uniform(-.008,.008),cy+y,.92+i*.028),.072,.025,mat(c if i%2 else WH),n=16)
    for i in range(26):                                                # chips and cards still in the air
        a=random.uniform(0,6.28); r=random.uniform(.3,1.7); p=(cx+.2+r*math.cos(a)*.9,cy-.3+r*math.sin(a)*.6,random.uniform(1.2,3.3))
        AIR.append((disc(p,.075,.024,mat(['#E4483C','#2B6CC4','#F6B93B','#2FA36B'][i%4]),(random.uniform(0,3),random.uniform(0,3)),16,fine=1),p) if i%3 else (flat([Vector(p)+M@Vector(q) for M in [Matrix.Rotation(random.uniform(0,3),3,'X')@Matrix.Rotation(random.uniform(0,3),3,'Z')] for q in((-.075,-.11,0),(.075,-.11,0),(.075,.11,0),(-.075,.11,0))],mat(WH),fine=1),p))
    # chandelier, mid swing
    piv=Vector((-.95,2.6,6.5)); M=Matrix.Translation(piv)@Matrix.Rotation(.30,4,'Y'); e=bpy.data.objects.new('ch',None); COLL.objects.link(e); e.matrix_world=M; CH.append((e,piv))
    tube([(0,0,0),(0,0,-.9),(0,0,-1.9)],[.03,.03],mat(GO),8,par=e); loft([(0,0,z,r,r,2) for z,r in((-2.55,.02),(-2.45,.10),(-2.3,.06),(-2.1,.14),(-1.9,.05))],mat(GO),16,par=e)
    for z,r,n in((-2.25,.85,12),(-1.85,.50,8)):
        P=[(r*math.cos(a),r*math.sin(a),z) for a in [i*2*math.pi/24 for i in range(25)]]; tube(P,[.035,.035],mat(GO),8,k=2,par=e)
        for i in range(n):
            a=i*2*math.pi/n; x,y=r*math.cos(a),r*math.sin(a); ball((x,y,z+.17),(.055,.055,.10),mat('#FFE7A0',0,3.),10,par=e); tube([(x,y,z),(x*.6,y*.6,z-.10),(x*.12,y*.12,z-.03)],[.018,.018],mat(GO),6,k=4,par=e)
            ball((x,y,z-.12),(.03,.03,.07),mat('#9FD8E8'),8,par=e)
def light(kind,loc,to,E,col,size=1.):
    l=bpy.data.lights.new('l',kind); l.energy=E; l.color=col; o=bpy.data.objects.new('l',l); COLL.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if kind=='AREA': l.size=size
    if kind=='SUN': l.angle=.02
    return o
casino(); (agent2 if os.environ.get('AGENT','2')=='2' else agent)()
light('AREA',(-2.6,-3.0,3.8),(0,0,1.3),330,(1,.86,.66),.5); light('AREA',(3.2,-1.5,1.6),(0,0,1.2),55,(.55,.62,1),2.5); L_=light('SPOT',(1.8,10.6,7.4),(-.3,.6,0),16000,(1,.82,.60)); L_.data.spot_size=1.3; L_.data.shadow_soft_size=.05; light('AREA',(0,2.2,5.6),(0,1.8,0),260,(1,.72,.40),2.)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.40,.38,.75,1); w.node_tree.nodes['Background'].inputs[1].default_value=.42
cam=bpy.data.cameras.new('c'); CAM=bpy.data.objects.new('c',cam); COLL.objects.link(CAM); sc.camera=CAM; cam.lens=float(os.environ.get('LENS','23')); cam.clip_end=60
def setcam(l,t,roll=0.): CAM.location=l; CAM.rotation_euler=((Vector(t)-Vector(l)).to_track_quat('-Z','Y')@Matrix.Rotation(roll,3,'Z').to_quaternion()).to_euler()
setcam((.40,-2.45,.36),(.27,0,1.13),.045)

B0={}
def pose(t):
    e,pv=CH[0]; e.matrix_world=Matrix.Translation(pv)@Matrix.Rotation(.30*math.cos(t*2.2),4,'Y')
    for i,(o,p) in enumerate(AIR):
        if o not in B0: B0[o]=o.matrix_world.copy()
        P=Matrix.Translation(p); o.matrix_world=Matrix.Translation((0,0,-t*(.22+.03*(i%5))))@P@Matrix.Rotation(t*(1.2+.3*(i%4)),4,'XYZ'[i%3])@P.inverted()@B0[o]
    for k,(os_,p) in enumerate(LEG):
        a=(.10*max(0,math.sin((t-1.2)*11)) if k and 1.2<t<1.9 else 0.); P=Matrix.Translation(p); 
        for o in os_: o.matrix_world=P@Matrix.Rotation(a,4,'Y')@P.inverted()
    u=min(1,max(0,(t-1.45)/.10))*(1-min(1,max(0,(t-2.35)/.10)))
    for o in PUP: o.location.x=.0085*u; o.location.y=.002*u
    q=min(1,t/3.); q=q*q*(3-2*q); setcam((.32-.05*q,-1.92+.42*q,(1.02 if FACES[FACE].get('big') else .66)+.16*q),(.21-.09*q,0,1.13+.16*q),.045-.03*q)
    if os.environ.get('FACECAM'): cam.lens=46; setcam((.26,-1.60,1.76),(.03,0,1.70),0)
