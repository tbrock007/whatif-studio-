"""cast2.py : episode 2. The snowed-in hotel, faces that act, Dave, Gary's table collar, the bomb and its cord"""
import os,sys
H2=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H2+'/../agent_ep1'); import cast; from cast import PRE,POST,guy2_src
HERE_=cast.HERE
HOTEL='''
def night(P):
    im=bpy.data.images.load(NIGHT,check_existing=True); m=mat('#fffffe',0,1.0002); N=m.node_tree.nodes
    if not [n for n in N if n.type=='TEX_IMAGE']: t=N.new('ShaderNodeTexImage'); t.image=im; m.node_tree.links.new(t.outputs[0],[q for q in N if q.type=='EMISSION'][0].inputs[0])
    o=flat(P,m); uv=o.data.uv_layers.new()
    for l,q in zip(uv.data,((0,0),(1,0),(1,1),(0,1))): l.uv=q
    o['sky']=1; o.visible_shadow=False; return o
def arch_window(M,hw,z0,sp,GO,wood):                                    # frame, bars and sill in the wall plane y=0
    n0=len(COLL.objects); n=20; arc=[(hw*math.cos(math.pi*(1-i/n)),0,sp+hw*math.sin(math.pi*(1-i/n))) for i in range(n+1)]
    tube([(-hw,-.05,z0),(-hw,-.05,(z0+sp)/2),(-hw,-.05,sp)]+[(p[0],-.05,p[2]) for p in arc[2:-2:4]]+[(hw,-.05,sp),(hw,-.05,(z0+sp)/2),(hw,-.05,z0)],[.10,.10],mat(wood),10,up=(0,1,0),k=5)
    for x in((-hw/3,hw/3) if hw>1 else (0,)): tube([(x,0,z0),(x,0,sp),(x,0,sp+math.sqrt(hw*hw-x*x))],[.032,.032],mat(GO),8,up=(0,1,0))
    for z in(z0+(sp-z0)*.36,z0+(sp-z0)*.72,sp): tube([(-hw,0,z),(0,0,z),(hw,0,z)],[.03,.03],mat(GO),8)
    box((0,-.10,z0-.06),(2*hw+.3,.34,.12),mat('#F6E7CC')); ball((0,-.10,z0+.02),(hw*.95,.13,.07),mat('#EAF4FF'),16)     # snow on the sill
    for o in list(COLL.objects)[n0:]: o.matrix_world=M@o.matrix_world
def hotel():
    GO='#E8A53A';WD='#8A4424';DK='#5A2A1E';GR='#24584A';CR='#F3DDB0';RU='#B3262F'
    for i in range(-8,9):                                              # marble checkerboard
        for j in range(-8,11):
            x,y=i*.8,j*.8; flat([(x-.4,y-.4,0),(x+.4,y-.4,0),(x+.4,y+.4,0),(x-.4,y+.4,0)],mat(CR if (i+j)%2 else '#2C6B5A'))
    flat([(-9,-9,-.02),(9,-9,-.02),(9,12,-.02),(-9,12,-.02)],mat('#2C6B5A'))
    # grand staircase
    n=14; r,t=.18,.27; y0=2.5; ZL=n*r; YL=y0+n*t; hw=1.55
    for k in range(n):
        z=(k+1)*r; y=y0+k*t; box((0,(y+YL)/2,z-r/2),(2*hw,YL-y,r),mat(WD)); box((0,y+.01,z+.006),(2*hw+.10,.06,.03),mat('#C9793F')); w=.86
        flat([(-w,y-.024,z+.026),(w,y-.024,z+.026),(w,y+t-.02,z+.026),(-w,y+t-.02,z+.026)],mat(RU)); flat([(-w,y-.024,z-r+.03),(w,y-.024,z-r+.03),(w,y-.024,z+.026),(-w,y-.024,z+.026)],mat('#8E1B2A'))
        for s in(-1,1): flat([(s*w,y-.026,z+.030),(s*(w-.09),y-.026,z+.030),(s*(w-.09),y+t-.02,z+.030),(s*w,y+t-.02,z+.030)],mat(GO))
    for s in(-1,1):
        X=s*(hw-.05)
        for k in range(n): y=y0+(k+.5)*t; z=(k+1)*r; loft([(X,y,z+h,q,q,2) for h,q in((0,.045),(.10,.030),(.28,.055),(.50,.028),(.78,.035))],mat(CR),10)
        tube([(X,y0-.10,.98),(X,(y0+YL)/2,.98+ZL/2),(X,YL,.98+ZL)],[.07,.07],mat(DK),10,up=(1,0,0))
        loft([(X,y0-.16,z,q,q,4) for z,q in((0,.17),(.12,.17),(.16,.12),(1.05,.12),(1.10,.17),(1.18,.17))],mat(WD),16); ball((X,y0-.16,1.42),.19,mat('#FFC052',0,1.12),18); loft([(X,y0-.16,z,q,q,2) for z,q in((1.18,.10),(1.26,.07))],mat(GO),14)
    # landing, gallery, railings
    box((0,YL+1.0,ZL-.12),(12.4,2.0,.24),mat(WD)); 
    for s in(-1,1):
        for k in range(15): X=s*(hw+.18+k*.30); loft([(X,YL+.08,ZL+h,q,q,2) for h,q in((0,.045),(.10,.030),(.28,.055),(.50,.028),(.80,.035))],mat(CR),8)
        tube([(s*hw,YL+.08,ZL+.86),(s*3.7,YL+.08,ZL+.86),(s*6.2,YL+.08,ZL+.86)],[.07,.07],mat(DK),10)
        for X in(s*2.6,s*5.2): loft([(X,YL+.15,z,q,q,2) for z,q in((0,.26),(.18,.26),(.22,.17),(2.1,.15),(2.2,.24),(2.32,.26))],mat('#C9793F'),18)
        box((s*3.9,YL+1.9,1.1),(1.1,.10,2.2),mat(DK)); box((s*3.9,YL+1.84,1.1),(.92,.06,2.02),mat(WD)); ball((s*3.9+.34,YL+1.78,1.05),.05,mat(GO),10)       # doors under the gallery
        ball((s*2.6,YL-.02,1.75),(.12,.12,.16),mat('#FFC052',0,1.12),12)
    # walls: wood below, green paper above
    def wall(M,L,wins,doors=()):
        n0=len(COLL.objects); xs=[-L]+[v for a,h_,z_,s_ in wins for v in(a-h_,a+h_)]+[L]
        for a,b in zip(xs[::2],xs[1::2]):
            flat([(a,0,1.5),(b,0,1.5),(b,0,7.2),(a,0,7.2)],mat(GR)); k=a+.3
            while k<b-.05: tube([(k,-.012,1.55),(k,-.012,4),(k,-.012,7.1)],[.028,.028],mat('#2F6E5C'),6,k=2,up=(0,1,0)); k+=.42
        flat([(-L,-.02,0),(L,-.02,0),(L,-.02,1.5),(-L,-.02,1.5)],mat(WD)); box((0,-.06,1.52),(2*L,.12,.10),mat('#C9793F')); box((0,-.05,.10),(2*L,.10,.20),mat(DK)); k=-L+.5
        while k<L: box((k,-.04,.82),(.72,.05,.92),mat('#A3572E')); k+=.95
        for a,h_,z_,s_ in wins:
            if z_>1.5: flat([(a-h_,0,1.5),(a+h_,0,1.5),(a+h_,0,z_),(a-h_,0,z_)],mat(GR))
            n=20; A=[(a+h_*math.cos(math.pi*(1-i/n)),0,s_+h_*math.sin(math.pi*(1-i/n))) for i in range(n+1)]
            for p,q in zip(A,A[1:]): flat([p,q,(q[0],0,7.2),(p[0],0,7.2)],mat(GR))
        for o in list(COLL.objects)[n0:]: o.matrix_world=M@o.matrix_world
        for a,h_,z_,s_ in wins: arch_window(M@Matrix.Translation((a,0,0)),h_,z_,s_,GO,'#C9793F')
    T=Matrix.Translation; Q=lambda a:Matrix.Rotation(a,4,'Z')
    wall(T((0,YL+2.0,0)),6.2,[(-4.2,.85,3.4,4.9),(0,1.45,3.1,5.1),(4.2,.85,3.4,4.9)]); wall(T((-6.2,1.2,0))@Q(math.pi/2),7.2,[(-4.6,1.0,1.6,3.6),(-1.2,1.0,1.6,3.6)]); wall(T((6.2,1.2,0))@Q(-math.pi/2),7.2,[(-3.6,1.0,1.6,3.6),(3.8,1.0,1.6,3.6)])
    wall(T((0,-6,0))@Q(math.pi),6.2,[(-3.6,1.0,1.6,3.6),(3.6,1.0,1.6,3.6)])
    night([(-8.5,YL+6,-.6),(7.5,YL+6,-.6),(7.5,YL+6,10.),(-8.5,YL+6,10.)]); night([(-11,-9,-4),(-11,11,-4),(-11,11,9),(-11,-9,9)]); night([(11,11,-4),(11,-9,-4),(11,-9,9),(11,11,9)]); night([(9,-11,-3.5),(-9,-11,-3.5),(-9,-11,8.5),(9,-11,8.5)])
    flat([(-7,-7,7.2),(-7,9,7.2),(7,9,7.2),(7,-7,7.2)],mat('#3A2036'))
    for y in(-3.4,-.8,1.8,4.4): box((0,y,6.95),(12.4,.34,.42),mat(WD))
    # fireplace on the right
    PX=5.55; PY=1.4; box((PX+.3,PY,3.6),(.7,1.9,7.2),mat('#8D7F8E'))
    for s in(-1,1): box((PX-.02,PY+s*.95,.75),(.75,.42,1.5),mat('#A89AA6'))
    box((PX-.06,PY,1.62),(.95,2.7,.22),mat(DK)); flat([(PX-.06,PY-.74,.05),(PX-.06,PY+.74,.05),(PX-.06,PY+.74,1.5),(PX-.06,PY-.74,1.5)],mat('#1C1220'))
    for i in range(3): tube([(PX-.30+.06*i,PY-.48,.16+.09*(i%2)),(PX-.26,PY,.18+.09*(i%2)),(PX-.30+.06*i,PY+.48,.16+.09*(i%2))],[.075,.075],mat('#5A2E1C'),10)
    for i in range(11):
        a=-.44+.088*i; h=.40+.42*abs(math.sin(i*2.3))*(1-abs(a)*1.1); FIRE.append(loft([(PX-.24,PY+a,.22+h*z,q*.09,q*.10,2) for z,q in((0,.6),(.18,1.),(.45,.8),(.75,.38),(1.,.03))],mat(['#FF8A1E','#FFB52E','#FF5A1E'][i%3],0,1.1),10))
    for k in range(5): loft([(PX-.20,PY-.9+.45*k,z,q,q,2) for z,q in((1.73,.05),(1.98,.045))],mat('#F6E7CC'),8); ball((PX-.20,PY-.9+.45*k,2.05),(.03,.03,.06),mat('#FFC861',0,1.15),8)
    for y,c in((-.35,'#B3262F'),(3.1,'#B3262F')):                        # armchairs by the fire
        x=3.75; loft([(x,y,z,.42,.42,4) for z in(.14,.46)],mat(c),20,sub=1); loft([(x-.36,y,z,.13,q,4) for z,q in((.2,.44),(.9,.42),(1.12,.30))],mat('#8E1B2A'),18,sub=1); [loft([(x,y+s*.42,z,.40,.10,4) for z in(.2,.66)],mat('#8E1B2A'),14,sub=1) for s in(-1,1)]
    # reception on the left
    x=-4.35; box((x,2.9,.55),(.70,3.0,1.10),mat('#A3572E')); box((x,2.9,1.14),(.86,3.2,.08),mat(DK)); 
    for k in range(4): box((x+.36,1.75+.77*k,.56),(.04,.58,.80),mat(WD))
    box((-6.0,2.9,2.5),(.3,2.6,1.6),mat(DK))
    for i in range(6):
        for j in range(4): box((-5.86,1.85+.42*i,1.95+.36*j),(.10,.34,.28),mat('#2B1A24')); (ball((-5.80,1.85+.42*i,1.93+.36*j),(.02,.035,.06),mat(GO),8) if (i*3+j)%4 else None)
    loft([(x+.05,1.75,z,q,q,2) for z,q in((1.18,.13),(1.22,.05),(1.52,.03))],mat(GO),12); loft([(x+.05,1.75,z,q,q,2) for z,q in((1.48,.24),(1.76,.13))],mat('#2FA36B',0,1.4),18); loft([(x+.15,2.6,z,q,q,2) for z,q in((1.18,.08),(1.20,.08),(1.25,.05),(1.27,.012))],mat(GO),14)
    for sx,y in((-1,-3.0),(1,-3.0),(1,4.9)):                              # potted pines
        X=sx*5.2; loft([(X,y,z,q,q,2) for z,q in((0,.24),(.42,.32),(.46,.32))],mat('#C9793F'),18); [loft([(X,y,.5+.42*k,.62-.13*k,.62-.13*k,2),(X,y,1.12+.42*k,.03,.03,2)],mat(['#1F5A44','#2A7355'][k%2]),14) for k in range(4)]
        for i in range(22): a=i*2.4; k=i/22; ball((X+(.58-.42*k)*math.cos(a),y+(.58-.42*k)*math.sin(a),.62+1.45*k),.032,mat(['#FFC861','#FF6A4A'][i%2],0,1.2),8,fine=1)
    # lantern wheel
    piv=Vector((0,.3,6.9)); e=bpy.data.objects.new('ch',None); COLL.objects.link(e); e.matrix_world=Matrix.Translation(piv); CH.append((e,piv)); tube([(0,0,0),(0,0,-.9),(0,0,-1.8)],[.03,.03],mat(GO),8,par=e)
    P=[(1.15*math.cos(a),1.15*math.sin(a),-2.3) for a in [i*2*math.pi/24 for i in range(25)]]; tube(P,[.075,.075],mat(WD),10,k=2,par=e)
    for i in range(8):
        a=i*math.pi/4; X,Y_=1.15*math.cos(a),1.15*math.sin(a); tube([(0,0,-1.75),(X*.5,Y_*.5,-2.0),(X,Y_,-2.28)],[.02,.02],mat(GO),6,k=3,par=e); loft([(X,Y_,z,q,q,4) for z,q in((-2.22,.07),(-2.18,.10),(-1.94,.10),(-1.86,.03))],mat('#FFC052',0,1.12),12,par=e)
def casino(): SETFN()
'''
def rig(setname='hotel',room='hotel'):
    s=cast.load_rig(slots=True); k="exec(compile(_s,'world_rig','exec'))"; assert k in s
    # the casino builder gives way to this episode's set
    return s.replace(k,"_a=_s.index('def casino():'); _b=_s.index('def light(kind'); _s=_s[:_a]+HOTEL_SRC+_s[_b:]\nR_('16000,(1,.82,.60)','4200,(.42,.58,1.)')\n"+k)
KIT2=cast.KIT.replace("'#4C93E4'","'#22356E'").replace("FACES['H']=","""FACES['DV']=dict(skin='#F2B58C',shade='#C4714F',lip='#B5584C',hair='#D9602A',hl='#F59A4A',style='part',fuzz=None,w=.98,h=1.02,nose=1.18,brow=1.05,jaw=.35,gaunt=.75,age=.35,browc='#A8431C',iris='#3E7C8C')
FACES['GY']=dict(skin='#EBB795',shade='#B9785F',lip='#A55A55',hair='#5A2E2A',hl='#8A4A3C',style='slick',fuzz='mo',w=.92,h=1.08,nose=1.28,brow=1.2,jaw=.5,gaunt=1.5,age=.6,browc='#4C2622',iris='#5A4632')
FACES['H']=""")+'''
def attach(g,objs,bone):                                               # hang extra geometry (built in rest pose) on a bone
    dg=bpy.context.evaluated_depsgraph_get(); bpy.context.view_layer.update()
    for o in objs:
        e=o.evaluated_get(dg); me=bpy.data.meshes.new_from_object(e); o.modifiers.clear(); M=np.array(o.matrix_world); o.matrix_world=Matrix.Identity(4); o.data=me; n=len(me.vertices); c=np.empty(n*3,np.float32); me.vertices.foreach_get('co',c); c=c.reshape(-1,3)@M[:3,:3].T+M[:3,3]; W=np.zeros((n,14)); W[:,bone]=1; o['part']='extra'; g.O.append((o,c.astype(float),W))
class Act(Face):
    """a face that can act: jaw, mouth corners, brows, wide eyes and gaze, all done on the sculpted head itself"""
    def __init__(s,g,f):
        Face.__init__(s,g,f); q=FACES[f]; s.q=q; s.h=[]; mz=s.m[2]
        for i,(o,c,w) in enumerate(g.O):
            if o['part']!='head': continue
            m=o.data.materials[0].name.split('.')[0]; ce=c.mean(0); k='skin'; sz=np.ptp(c,0)
            nearest=min(range(2),key=lambda j:abs(ce[0]-s.e[j][0])); E=s.e[nearest]; near=np.linalg.norm(ce[[0,2]]-E[[0,2]])
            if m==q.get('browc',q['hair']) and near<.05 and ce[2]>E[2]: k='brow'
            elif m in(q.get('iris'),'#120C16') and near<.012: k='pupil'
            elif m=='#FFF8EC' and near<.012: k='white'
            elif near<.026 and sz.max()<.075 and ce[2]>E[2]-.002 and m in(q['skin'],'#33202A'): k='lid'
            elif near<.026 and sz.max()<.075 and m==q['skin']: k='lowlid'
            s.h.append((i,o,c.copy(),w,k,nearest))
        n={}; [n.__setitem__(x[4],n.get(x[4],0)+1) for x in s.h]; print('face',f,n); s.th=box((0,0,0),(1,1,1),mat('#FFF8EC'),fine=3)
    def shape(s,open=0.,smile=0.,brow=0.,worry=0.,wide=0.,gaze=(0,0),pinch=0.,**_):
        """brow: up(+)/down(-); worry: inner ends up(+) or angry(-); wide: eyes; pinch: narrower mouth"""
        mz=s.m[2]; S_=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1))
        for i,o,c,w,k,j in s.h:
            v=c.copy(); x,y,z=c.T; E=s.e[j]; sg=np.sign(E[0])
            if k=='brow': t=(abs(x)-abs(E[0]))/.022; v[:,2]+=.011*brow-.0085*worry*t+.0022*abs(worry); v[:,1]-=.002*max(0,brow)
            elif k=='pupil': d=c-E; v=E+d*[1-.20*max(0,wide),1,1-.20*max(0,wide)]+[.0070*gaze[0],-.0022*max(0,wide),.0050*gaze[1]]
            elif k=='white': v=E+(c-E)*[1+.14*max(0,wide),1+.10*max(0,wide),1+.34*wide]
            elif k=='lid': v[:,2]+=.0068*wide; v[:,1]-=.0015*max(0,wide)
            elif k=='lowlid': v[:,2]-=.0040*max(0,wide); v[:,2]+=.003*max(0,smile)
            else:
                fr=S_((-y-.01)/.07); j_=S_((mz+.0015-z)/.009)*fr*np.exp(-(x/.085)**4); v[:,2]-=.034*open*j_; v[:,1]+=.006*open*j_
                for q in(-1,1):
                    g_=np.exp(-((x-q*.030)/.017)**2-((z-mz)/.015)**2)*fr; v[:,2]+=.0105*smile*g_; v[:,0]+=q*(.0050*smile-.006*pinch)*g_; ck=np.exp(-((x-q*.046)/.018)**2-((z-mz-.030)/.016)**2)*fr; v[:,1]-=.0050*max(0,smile)*ck
                bf=np.exp(-((z-s.e[0][2]-.030)/.016)**2)*fr; v[:,2]+=.006*brow*bf
            s.g.O[i]=(o,v,w)
        s.x=dict(open=open,smile=smile,pinch=pinch)
    def place(s,r,Y,dz,blink=0.):                                       # after pose(): dark of the mouth, tongue, teeth, lids
        o_,sm=s.x['open'],s.x['smile']; Face.set(s,r,Y,dz,0.,blink); Rd=Y@r['head']; R4=Matrix(Rd.tolist()).to_4x4(); on=o_>.05; W=.027+.004*sm-.007*s.x['pinch']
        def put(o,p,sc): o.matrix_world=Matrix.Translation(s.at(p,Rd,dz))@R4@Matrix.Diagonal((*sc,1))
        n=(1e-4,)*3; put(s.mo,s.m+[0,.001,-.0165*o_],(W,.0125,.0195*o_) if on else n); put(s.tg,s.m+[0,-.003,-.0270*o_],(W*.62,.0125,.0075*o_) if on else n); put(s.th,s.m+[0,-.0085,-.0050-.002*o_],(W*1.25,.006,.0065*min(1,o_*2)) if o_>.25 else n)
def glasses(F,rim='#2A2238'):
    n0=len(COLL.objects); y=min(e[1] for e in F.e)-.030; R_=.0305
    for e in F.e: tube([(e[0]+R_*math.cos(a),y+.004*abs(math.cos(a)),e[2]-.001+R_*.94*math.sin(a)) for a in [i*2*math.pi/20 for i in range(21)]],[.0032,.0032],mat(rim),7,k=2,fine=3,up=(0,1,0)); sx=np.sign(e[0]); tube([(e[0]+sx*R_,y+.004,e[2]+.003),(sx*.112,.0,e[2]+.006),(sx*.122,.055,e[2]-.006)],[.0032,.0030],mat(rim),7,fine=3)
    a,b=sorted(e[0] for e in F.e); tube([(a+R_,y,F.e[0][2]+.006),(0,y-.004,F.e[0][2]+.012),(b-R_,y,F.e[0][2]+.006)],[.0032,.0032],mat(rim),7,fine=3); return list(COLL.objects)[n0:]
def collar(open_at=math.pi,gap=1.9,z=1.592):
    """the piece of roulette table Gary could not get off"""
    n0=len(COLL.objects); g=np.random.default_rng(8); A=np.linspace(open_at+gap/2,open_at+2*math.pi-gap/2,34); ro=.40+.055*np.repeat(g.uniform(-1,1,17),2); ri=.128
    def slab(r0,r1,z0,z1,m,sel=slice(None)):
        a=A[sel]; r1=np.broadcast_to(r1,A.shape)[sel]; V=[];F=[]
        for q,R1 in zip(a,r1): V+=[(r0*math.cos(q),r0*math.sin(q)+.01,z0),(R1*math.cos(q),R1*math.sin(q)+.01,z0),(R1*math.cos(q),R1*math.sin(q)+.01,z1),(r0*math.cos(q),r0*math.sin(q)+.01,z1)]
        for i in range(len(a)-1): F+=[(4*i+k,4*i+(k+1)%4,4*i+4+(k+1)%4,4*i+4+k) for k in range(4)]
        F+=[(3,2,1,0),tuple(4*(len(a)-1)+k for k in range(4))]; return new(V,F,m,smooth=False,fine=2)
    slab(ri,ro,z,z+.040,mat('#A24E2C')); slab(ri+.004,.215,z+.040,z+.048,mat('#C9793F'))
    for i in range(0,32,2): slab(.222,.318,z+.040,z+.047,mat(['#D93B36','#17162B'][(i//2)%2]),slice(i,i+3))
    slab(.324,ro-.012,z+.040,z+.046,mat('#1E9A6B'))
    q=A[9]; [disc((.36*math.cos(q),.36*math.sin(q),z+.055+.014*k),.040,.013,mat(c),n=14,fine=2) for k,c in enumerate(('#2B6CC4','#FFFAF0','#E4483C'))]
    return list(COLL.objects)[n0:]
SEG={'0':'abcdef','1':'bc','2':'abged','3':'abgcd','4':'fgbc','5':'afgcd','6':'afgedc','7':'abc','8':'abcdefg','9':'abcdfg'}
class Bomb:
    """room service cart, dynamite, a clock that can be set to anything"""
    def __init__(s):
        s.e=bpy.data.objects.new('cart',None); COLL.objects.link(s.e); s.b=bpy.data.objects.new('bomb',None); COLL.objects.link(s.b); e,b=s.e,s.b; GO=mat('#E8A53A'); b.parent=e; b.location=(0,0,.86)
        for x in(-.40,.40):
            for y in(-.24,.24): tube([(x,y,.10),(x,y,.5),(x,y,.80)],[.018,.018],GO,8,par=e); disc((0,0,0),.060,.03,mat('#1F1B30'),(math.pi/2,0),16).parent=e; COLL.objects[-1].matrix_world=Matrix.Translation((x,y,.062))@Matrix.Rotation(math.pi/2,4,'X')
        box((0,0,.82),(.94,.60,.045),GO,par=e); box((0,0,.848),(.90,.56,.02),mat('#FFFAF0'),par=e); box((0,0,.30),(.84,.50,.03),GO,par=e); tube([(.47,-.24,.80),(.58,-.24,.98),(.58,0,1.0),(.58,.24,.98),(.47,.24,.80)],[.018,.018],GO,8,par=e,up=(0,1,0))
        for sx in(-1,1): new([(sx*.451,-.285,.86),(sx*.451,.285,.86),(sx*.456,.285,.55),(sx*.456,.10,.50),(sx*.456,-.10,.56),(sx*.456,-.285,.49)],[(0,1,2,3,4,5)],mat('#F1E6D6'),par=e,smooth=False)
        P=[(-.44,.56),(-.30,.50),(-.12,.57),(.08,.50),(.28,.57),(.44,.51)]; new([(-.45,-.283,.86),(.45,-.283,.86)]+[(x,-.292,z) for x,z in P[::-1]],[tuple(range(8))],mat('#F1E6D6'),par=e,smooth=False)
        for row,n in((0,5),(1,4)):
            for i in range(n):
                y=(i-(n-1)/2)*.094; z=.050+.082*row; o=loft([(0,0,-.27,.046,.046,2),(0,0,.27,.046,.046,2)],mat('#D8302C'),16,fine=1,par=b); o.data.transform(Matrix.Translation((0,y*.86+.06,z))@Matrix.Rotation(math.pi/2,4,'Y'))
                for sx in(-1,1): o=loft([(0,0,-.012,.040,.040,2),(0,0,.012,.040,.040,2)],mat('#F6D9A8'),14,fine=1,par=b); o.data.transform(Matrix.Translation((sx*.275,y*.86+.06,z))@Matrix.Rotation(math.pi/2,4,'Y'))
        for x in(-.16,.16): o=loft([(0,0,-.022,.215,.105,3),(0,0,.022,.215,.105,3)],mat('#1F1B30'),24,fine=1,par=b); o.data.transform(Matrix.Translation((x,.06,.090))@Matrix.Rotation(math.pi/2,4,'Z')@Matrix.Rotation(math.pi/2,4,'X'))
        box((0,-.185,.135),(.40,.085,.200),mat('#2A2540'),rot=(-.16,0,0),fine=1,par=b); box((0,-.231,.146),(.345,.012,.145),mat('#120A14'),rot=(-.16,0,0),fine=2,par=b)
        for i,(c,x) in enumerate((('#F6B93B',-.17),('#2FA36B',-.06),('#2B6CC4',.07),('#E4483C',.18))): tube([(x,-.15,.23),(x*1.25,-.06,.34+.03*(i%2)),(x*1.1,.10,.27),(x*.8,.20,.17)],[.009,.009],mat(c),7,par=b,fine=2)
        tube([(.18,.0,.18),(.22,.02,.40),(.21,.03,.52)],[.007,.004],mat('#D9D3E6'),6,par=b,fine=2); s.led=ball((.215,.03,.535),.020,mat('#FF3A2A',0,4.),10,par=b,fine=2)
        s.seg={}; M=Matrix.Rotation(-.16,4,'X'); w,h,t=.026,.044,.0105
        for d,cx in enumerate((-.122,-.052,.052,.122)):
            for k,(x0,z0,x1,z1) in dict(a=(-w,h,w,h),b=(w,h,w,0),c=(w,0,w,-h),d=(-w,-h,w,-h),e=(-w,0,-w,-h),f=(-w,h,-w,0),g=(-w,0,w,0)).items():
                hz=z0==z1; bx=box(((x0+x1)/2+cx,0,(z0+z1)/2),(abs(x1-x0)-.008 if hz else t,.008,t if hz else abs(z1-z0)-.008),mat('#FF3B24',0,2.6),fine=3,par=b); bx.data.transform(Matrix.Translation((0,-.241,.147))@M); s.seg[d,k]=bx
        for z in(.018,-.018): q=box((0,0,z),(.013,.008,.013),mat('#FF3B24',0,2.6),fine=3,par=b); q.data.transform(Matrix.Translation((0,-.241,.147))@M)
    def time(s,sec):
        sec=max(0,int(math.ceil(sec-1e-6))); t='%02d%02d'%divmod(sec,60)
        for (d,k),o in s.seg.items(): o.scale=(1,1,1) if k in SEG[t[d]] else (1e-4,)*3
def cordline(P,r=.017): return tube(P,[r,r],mat('#FF7A1A'),9,k=8,fine=1)
class Phone:
    def __init__(s):
        s.e=bpy.data.objects.new('phone',None); COLL.objects.link(s.e); box((0,0,0),(.082,.010,.162),mat('#17162B'),fine=2,par=s.e); box((0,-.0062,0),(.072,.002,.148),mat('#2C3E7A',0,1.1),fine=3,par=s.e)
        box((0,-.0078,.010),(.046,.001,.026),mat('#FFFAF0',0,1.3),fine=3,par=s.e); box((0,-.0086,.010),(.040,.001,.020),mat('#17162B',0,.1),fine=3,par=s.e); box((-.0165,-.0094,.010),(.005,.001,.016),mat('#FF3B24',0,2.4),fine=3,par=s.e); box((.0255,-.0078,.010),(.005,.001,.012),mat('#FFFAF0',0,1.3),fine=3,par=s.e)
'''

WALLS=open(H2+'/walls.txt').read(); KIT3=open(H2+'/kit3.txt').read()
