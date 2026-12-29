"""closet : Dave and Gary locked themselves in"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import cast2; HERE_=cast2.HERE_; HOTEL_SRC='FIRE=[]; NIGHT=%r; SETFN=lambda:closet()\n'%(cast2.H2+'/night.png')+cast2.HOTEL+'''
def closet():
    WD='#8A4424';DK='#5A2A1E'; W=.80; D=.95
    flat([(-W,-1.6,0),(W,-1.6,0),(W,D,0),(-W,D,0)],mat('#7A3E22')); flat([(-W,D,0),(W,D,0),(W,D,2.9),(-W,D,2.9)],mat('#2C6B5A'))
    for s in(-1,1): flat([(s*W,-1.6,0),(s*W,D,0),(s*W,D,2.9),(s*W,-1.6,2.9)],mat('#24584A'))
    flat([(-W,-1.6,2.9),(W,-1.6,2.9),(W,D,2.9),(-W,D,2.9)],mat('#3A2036'))
    for k in range(9): box((-W+.10+k*.20,D-.01,1.4),(.17,.03,2.8),mat(['#2F7361','#2A6757'][k%2]))
    for z in(2.12,2.52):
        box((0,D-.20,z),(2*W,.40,.045),mat('#C9793F'))
    g=random.Random(4); x=-W+.18                                          # towels, paper, bleach
    for c,w,n in(('#F3DDB0',.30,4),('#B3262F',.26,3),('#F3DDB0',.28,4),('#4E86C6',.26,3)):
        for i in range(n): loft([(x,D-.22,2.145+.052*i+h,w/2*q,.15*q,5) for h,q in((0,.96),(.024,1.),(.048,.96))],mat(c),18)
        x+=.38
    for i,(X,c) in enumerate(((-.62,'#FFFAF0'),(-.44,'#FFFAF0'),(.10,'#F6B93B'),(.30,'#E4483C'),(.52,'#FFFAF0'))):
        if c=='#FFFAF0': loft([(X,D-.20,z,.075,.075,2) for z in(2.545,2.70)],mat(c),18); loft([(X,D-.20,z,.022,.022,2) for z in(2.701,2.703)],mat('#5A2A1E'),12)
        else: loft([(X,D-.20,z,q,q,2.6) for z,q in((2.545,.07),(2.70,.07),(2.75,.03),(2.79,.028))],mat(c),16)
    tube([(W-.10,D-.25,.05),(W-.12,D-.18,1.1),(W-.13,D-.10,2.0)],[.018,.018],mat('#D9A65A'),8)
    for i in range(16): a=i*.39; tube([(-W+.12,D-.16,1.98),(-W+.12+.05*math.cos(a),D-.16+.05*math.sin(a),1.86),(-W+.12+.09*math.cos(a),D-.16+.08*math.sin(a),1.60)],[.012,.010],mat(['#EDE3CF','#D6C7AE'][i%2]),6)
    tube([(-W+.12,D-.16,.0),(-W+.12,D-.16,1.0),(-W+.12,D-.16,2.1)],[.016,.016],mat('#D9A65A'),8)
    for k in range(30): z=.10+k*.092; box((0,-1.60,z),(2*W,.02,.040),mat(DK),rot=(.5,0,0))            # louvres: the light comes through in stripes
    e=bpy.data.objects.new('ch',None); COLL.objects.link(e); CH.append((e,Vector((0,0,2.8)))); ball((0,-.2,2.80),(.05,.05,.07),mat('#FFC052',0,1.1),10)
'''
exec(compile(cast2.rig(),'rig2','exec')); exec(cast2.PRE+cast2.guy2_src()+cast2.POST); exec(cast2.KIT2)
light('POINT',(.05,-.55,2.55),(0,0,0),34,(1,.72,.42)).data.shadow_soft_size=.12; light('AREA',(0,-1.45,.9),(0,.2,1.6),16,(.52,.68,1.),1.1)
BOTTLE[0]=0; DA=Guy2('DV',('#5B3A86','#3C2560','#3E3A6B')); FD=Act(DA,'DV'); attach(DA,glasses(FD),2); GA=Guy2('GY',('#5B3A86','#3C2560','#3E3A6B')); FG=Act(GA,'GY'); attach(GA,collar(open_at=math.pi*1.02,gap=1.75),1)
SW=[ball((0,0,0),1.,mat('#BFE6F5'),10,fine=3) for _ in range(4)]                                         # sweat
RD=bpy.data.objects.new('radio',None); COLL.objects.link(RD); box((0,0,0),(.058,.034,.135),mat('#1F1B30'),fine=2,par=RD); box((0,-.018,-.015),(.042,.004,.055),mat('#4A4660'),fine=3,par=RD); tube([(.018,0,.06),(.018,0,.12),(.018,0,.20)],[.006,.005],mat('#1F1B30'),8,par=RD,fine=2); ball((-.016,-.018,.045),.007,mat('#FF3A2A',0,3.),8,par=RD,fine=3)
CASTN=[('dave',DA),('gary',GA)]
def dave(t,**x):
    r=idle(t); p=np.array([-.235,.06,r['pos'][2]*ZS]); Y=Rm(z=.10); r['chest']=r['chest']@Rm(x=.05); r['head']=tow(r['head'],r['chest']@Rm(x=x.get('nod',.0),z=x.get('turn',.0),y=x.get('tilt',.0)),.95); FD.shape(**x)
    dz=DA.pose(r,p,yaw=Y,wide=.0,hands={'L':((.255,-.30,1.36),1.,(1.,.2,-.8)),'R':((.10,-.26,1.30),1.,(.35,.5,-1.))},ground=True); FD.place(r,Y,dz,blink=x.get('blink',0)); Rd=Y@r['head']
    c,d=palm(DA,'L'); RD.matrix_world=Matrix.Translation(Vector(c+[.0,-.02,dz+.045]))@Matrix.Rotation(.35,4,'Z')@Matrix.Rotation(-.15,4,'X')
    for i,(o,q) in enumerate(zip(SW,((-.078,-.098,1.862),(.072,-.105,1.872),(.094,-.070,1.800),(-.098,-.060,1.790)))): o.matrix_world=Matrix.Translation(FD.at(q,Rd,dz))@Matrix(Rd.tolist()).to_4x4()@Matrix.Diagonal((.0065,.0055,.0105+.002*(i%2),1))
def gary(t,**x):
    r=idle(t+2.); p=np.array([.255,.24,r['pos'][2]*ZS]); Y=Rm(z=-.12); r['head']=tow(r['head'],r['chest']@Rm(x=x.get('nod',.0),z=x.get('turn',.0),y=x.get('tilt',.0)),.95); FG.shape(**x); dz=GA.pose(r,p,yaw=Y,hands={'L':((.155,-.33,1.30),1.,(1.,.2,-.8)),'R':((.13,-.34,1.24),1.,(.5,.4,-1.))},ground=True); FG.place(r,Y,dz,blink=x.get('blink',0))
def act(k,q,w):
    dave(w,open=1.55,smile=-.75,brow=1.1,worry=1.25,wide=1.5,gaze=(.8,.1),turn=.34,tilt=-.12,nod=-.16); gary(w,open=0,smile=.55,brow=.7,worry=.9,wide=.25,gaze=(-.9,-.1),turn=-.22,tilt=.16,nod=-.06)
def c1(q,t): return (.06,-.98,2.03),(.01,.16,1.60),24,.05
SH=[(1.,0,1.,None,c1,1.3)]
SPOTE=0; SPOTC=(1,1,1); KEYK=.42
exec(cast2.cast.TAIL)
