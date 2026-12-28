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
casino(); agent()
light('AREA',(-2.6,-3.0,3.8),(0,0,1.3),330,(1,.86,.66),.5); light('AREA',(3.2,-1.5,1.6),(0,0,1.2),55,(.55,.62,1),2.5); L_=light('SPOT',(1.8,10.6,7.4),(-.3,.6,0),16000,(1,.82,.60)); L_.data.spot_size=1.3; L_.data.shadow_soft_size=.05; light('AREA',(0,2.2,5.6),(0,1.8,0),260,(1,.72,.40),2.)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.40,.38,.75,1); w.node_tree.nodes['Background'].inputs[1].default_value=.42
cam=bpy.data.cameras.new('c'); CAM=bpy.data.objects.new('c',cam); COLL.objects.link(CAM); sc.camera=CAM; cam.lens=float(os.environ.get('LENS','21')); cam.clip_end=60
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
    for o in PUP: o.location.x=.017*u; o.location.y=.002*u
    q=min(1,t/3.); q=q*q*(3-2*q); setcam((.40-.06*q,-2.45+.42*q,.36+.10*q),(.27-.10*q,0,1.13+.08*q),.045-.03*q)
