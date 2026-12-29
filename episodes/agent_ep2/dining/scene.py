"""dining : the bomb lands in the soup. He has some"""
import sys,os; H_L=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H_L,'..'))
import cast2; HERE_=cast2.HERE_; HOTEL_SRC='FIRE=[]; NIGHT=%r; SETFN=lambda:dining()\n'%(cast2.H2+'/night.png')+cast2.HOTEL+cast2.WALLS+'''
def dining():
    GO='#E8A53A'; UP='#C8502E'; STR='#D96A3A'; WD='#6A2A2E'; DK='#43182A'
    for i in range(-8,9):
        for j in range(-7,8): x,y=i*.9,j*.9; flat([(x-.45,y-.45,0),(x+.45,y-.45,0),(x+.45,y+.45,0),(x-.45,y+.45,0)],mat('#7A2438' if (i+j)%2 else '#8E2C3E')); flat([(x+.13,y,.004),(x,y+.13,.004),(x-.13,y,.004),(x,y-.13,.004)],mat(GO if (i+j)%2 else '#E9C48A'))
    room(5.6,-5.2,4.2,4.6,[[(-3.5,.95,1.6,2.9),(0,1.1,1.6,2.9),(3.5,.95,1.6,2.9)],[(-3.,.95,1.6,2.9),(3.,.95,1.6,2.9)],[],[(1.6,.95,1.6,2.9),(-1.6,.95,1.6,2.9)]],UP,STR,WD,DK,'#5A2036',PN='#8A3A34')
    for y in(-3.4,-.6,2.2): box((0,y,4.45),(11.2,.26,.30),mat('#8A4424'))
    # buffet
    B=.86; box((0,0,B/2),(3.5,.82,B),mat('#FFFAF0')); box((0,0,B+.012),(3.6,.92,.03),mat('#FFFAF0'))
    for k in range(16): x=-1.65+.22*k; loft([(x,-.42,z,.10,.030,2) for z in(.02,B)],mat(['#F1E6D6','#FFFAF0'][k%2]),10)
    P=[(-1.72+.43*i,-.47,B-.02-.13*(i%2)) for i in range(9)]; tube(P,[.035,.035],mat('#2FA36B'),8,k=6,up=(0,1,0)); [ball((x,y-.01,z),(.045,.04,.045),mat('#E4483C'),10) for x,y,z in P[::2]]
    B+=.03
    for x,c in((-1.42,'#D9702E'),(1.45,'#D9702E')): loft([(x,.05,z,q,q,2) for z,q in((B,.20),(B+.02,.23),(B+.03,.22))],mat('#E9EDF2'),22); [ball((x+.10*math.cos(a),.05+.10*math.sin(a),B+.08),(.075,.055,.050),mat(c),12) for a in(0,1.3,2.6,3.9,5.2)]; ball((x,.05,B+.15),(.075,.055,.050),mat('#E88A3E'),12)
    for x in(-.98,1.02):
        loft([(x,.18,z,q,q,2) for z,q in((B,.10),(B+.03,.10),(B+.05,.025),(B+.42,.022))],mat(GO),14)
        for d in(-.13,0,.13): loft([(x+d,.18,z,.018,.018,2) for z in(B+.44,B+.66)],mat('#FFFAF0'),10); ball((x+d,.18,B+.71),(.020,.020,.045),mat('#FFC861',0,1.15),8)
        tube([(x-.13,.18,B+.44),(x,.18,B+.36),(x+.13,.18,B+.44)],[.016,.016],mat(GO),8,up=(0,1,0))
    for i in range(3): loft([(.66+.0*i,-.10,B+.012+.026*i+h,q,q,2) for h,q in((0,.075),(.022,.115))],mat('#E9EDF2'),18)
    # the pot
    loft([(0,0,z,q,q,2) for z,q in((B,.30),(B+.06,.30))],mat('#1F1B30'),24); [ball((.25*math.cos(a),.25*math.sin(a),B+.075),(.035,.035,.05),mat('#4EA6FF',0,1.1),8) for a in [i*math.pi/5 for i in range(10)]]
    Z0=B+.10; V=[];F=[];n=40; R=[(.02,Z0),(.40,Z0),(.45,Z0+.05),(.46,Z0+.40),(.50,Z0+.43),(.50,Z0+.45),(.44,Z0+.45),(.42,Z0+.40),(.42,Z0+.10),(.02,Z0+.10)]
    for q,z in R:
        for i in range(n): a=2*math.pi*i/n; V.append((q*math.cos(a),q*math.sin(a),z))
    for j in range(len(R)-1):
        for i in range(n): F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    new(V,F,mat('#5E86A8')); [tube([(s*.46,-.10,Z0+.30),(s*.58,-.08,Z0+.33),(s*.58,.08,Z0+.33),(s*.46,.10,Z0+.30)],[.024,.024],mat(GO),10) for s in(-1,1)]
    # tables behind
    for x,y in((-3.4,2.3),(3.3,2.5),(-3.6,-3.2),(3.7,-3.1)):
        loft([(x,y,z,q,q,2) for z,q in((.02,.74),(.40,.66),(.74,.70),(.76,.70))],mat('#FFFAF0'),30); loft([(x,y,z,q,q,2) for z,q in((.76,.09),(.92,.05),(.98,.07))],mat('#4E86C6'),14); [ball((x+.05*math.cos(a),y+.05*math.sin(a),1.05+.03*(i%2)),.05,mat(c),10) for i,(a,c) in enumerate(((0,'#E4483C'),(2.1,'#F6B93B'),(4.2,'#FFFAF0')))]
        for a in(.6,2.7,4.4): X,Y=x+.95*math.cos(a),y+.95*math.sin(a); box((X,Y,.46),(.42,.42,.06),mat('#B3262F'),rot=(0,0,a)); box((X+.20*math.cos(a),Y+.20*math.sin(a),.82),(.05,.42,.66),mat('#8A4424'),rot=(0,0,a)); [box((X+u*.17,Y+v*.17,.22),(.04,.04,.44),mat('#8A4424')) for u in(-1,1) for v in(-1,1)]
    # ceiling lamps
    for x,y in((-2.2,.4),(2.2,.4),(0,-2.4)): tube([(x,y,4.6),(x,y,4.0),(x,y,3.5)],[.02,.02],mat(GO),6); loft([(x,y,z,q,q,2) for z,q in((3.16,.34),(3.50,.10))],mat('#FFC052',0,1.05),20)
    # doors on the left wall
    box((-5.52,-.6,2.72),(.18,2.3,.18),mat('#C9793F')); flat([(-5.50,-1.6,0),(-5.50,.4,0),(-5.50,.4,2.62),(-5.50,-1.6,2.62)],mat('#24584A'))
'''
exec(compile(cast2.rig(),'rig2','exec')); exec(cast2.PRE+cast2.guy2_src()+cast2.POST); exec(cast2.KIT2); exec(cast2.KIT3)
light('AREA',(-2.2,.4,3.1),(-1.4,0,.6),240,(1,.74,.40),.7); light('AREA',(2.2,.4,3.1),(1.4,0,.6),240,(1,.74,.40),.7); light('AREA',(0,-2.4,3.1),(0,-.6,.8),260,(1,.78,.46),.8); light('AREA',(0,2.8,3.6),(0,1.,.8),200,(1,.66,.40),2.)
AGL=light('AREA',(1.0,-.35,2.35),(.34,.9,1.65),34,(1,.86,.70),.5); DOORS=[]
for s in(-1,1):
    e=bpy.data.objects.new('door',None); COLL.objects.link(e); e.location=(-5.42,-.6+s*.98,0); DOORS.append((s,e)); box((0,-s*.48,1.3),(.07,.94,2.58),mat('#8A4424'),par=e); box((.02,-s*.48,1.95),(.07,.42,.70),mat('#FFC052',0,.8),par=e); box((.02,-s*.48,.62),(.07,.62,.70),mat('#A3572E'),par=e)
BM=Bomb(); ZS_=1.32; SOUP=loft([(0,0,ZS_-.03,.415,.415,2),(0,0,ZS_,.415,.415,2)],mat('#F08A1E'),36); rq=np.random.default_rng(5)
BITS=[(loft([(0,0,-.012,.036,.036,2),(0,0,.012,.036,.036,2)],mat(c),12,fine=2) if i%3 else ball((0,0,0),(.03,.03,.02),mat(c),8,fine=2)) for i,c in enumerate(['#FFB43A','#FF7A1A','#6FBF4A']*5)]
DR=[ball((0,0,0),1.,mat(['#F08A1E','#FFA63A','#E0701A'][i%3]),9,fine=1) for i in range(120)]; DQ=rq.uniform(0,1,(120,6)); SPK=[box((0,0,0),(.008,.008,.07),mat(['#FFF2B0','#FFC52E','#9BE4FF'][i%3],0,2.4),fine=3) for i in range(18)]; SQ=rq.uniform(0,1,(18,5))
PUD=[flat([(1.6+a+ (.5+.10*math.sin(3*t_+a*5))*r_*math.cos(t_),-.62+b+(.34+.07*math.sin(4*t_))*r_*math.sin(t_),.008+.002*i) for t_ in [k*2*math.pi/22 for k in range(22)]],mat('#F08A1E'),fine=1) for i,(a,b,r_) in enumerate(((0,0,1.5),(.9,-.3,1.),(-.6,-.55,.9)))]
BOTTLE[0]=0; AG=Guy2('F',('#4A4759','#2C293A','#25223F')); FA=Act(AG,'F'); PH=Phone(); GN=[Goon('B',0,0,1.),Goon('D',1,1,1.)]; CASTN=[('agent',AG)]+[('g%d'%i,g.g) for i,g in enumerate(GN)]
LD=bpy.data.objects.new('ladle',None); COLL.objects.link(LD); tube([(0,0,0),(0,.0,.12),(0,.02,.30),(0,.05,.34)],[.011,.009],mat('#E9EDF2'),8,par=LD,fine=2); ball((0,0,-.02),(.052,.052,.034),mat('#D3D8E4'),16,par=LD,fine=2); LS=ball((0,0,-.003),(.046,.046,.012),mat('#F08A1E'),14,par=LD,fine=3)
# ---- cart and bomb: world clock 0 = doors burst
TC=.95; TSP=1.62                                                            # cart meets the table, bomb meets the soup
def cart(t):
    x=-6.0+ (t+.10)*3.95 if t<TC else -6.0+(TC+.10)*3.95-.12*(1-math.exp(-(t-TC)*7)); return x,-.60+.62*ss(t,.2,.9)*.9
def bomb(t):
    x,y=cart(min(t,TC)); e=BM.e; k=1 if t>TC else 0; x2,y2=cart(t); e.matrix_world=Matrix.Translation((x2,y2,.02*abs(math.sin(t*34))*(t<TC)))@Matrix.Rotation(.10*math.exp(-max(0,t-TC)*4)*math.sin(max(0,t-TC)*16)*k,4,'Y')
    if t<TC: BM.b.parent=e; BM.b.matrix_local=Matrix.Translation((0,0,.86)); return
    BM.b.parent=None; T=TSP-TC; u=min(1,(t-TC)/T); p0=np.array([x,y,.86]); p1=np.array([0,0,ZS_-.02]); 
    if u<1: p=p0+(p1-p0)*u+np.array([0,0,1.05*4*u*(1-u)*.62]); BM.b.matrix_world=Matrix.Translation(p)@Matrix.Rotation(-2*math.pi*u,4,'Y')@Matrix.Rotation(.5*math.sin(math.pi*u),4,'X')
    else: s=t-TSP; bob=.085*math.exp(-s*2.2)*math.cos(s*9)+.010*math.sin(t*2.6); BM.b.matrix_world=Matrix.Translation((.0,.03,ZS_-.075+bob))@Matrix.Rotation(.10*math.sin(t*1.9)+.16*math.exp(-s*2)*math.sin(s*8),4,'Y')@Matrix.Rotation(.10+.05*math.sin(t*2.3),4,'X')@Matrix.Scale(.94,4)
def soup(t):
    for i,o in enumerate(BITS): a=i*2.4+.10*t; q=.30+.09*(i%3); bb=.004*math.sin(t*3+i); o.matrix_world=Matrix.Translation((q*math.cos(a),q*math.sin(a),ZS_+.004+bb))@Matrix.Rotation(.3*math.sin(i),4,'X') if t>TSP or True else o.matrix_world
    for o,q in zip(DR,DQ):
        u=t-TSP-q[0]*.10
        if u<0 or u>1.4: o.matrix_world=Matrix.Translation((0,0,-20)); continue
        a=q[1]*2*math.pi; side=q[2]>.45; v=np.array([1.5+2.6*q[3],-.55-1.1*q[4],2.0+2.0*q[5]]) if side else np.array([1.2*math.cos(a),1.2*math.sin(a),2.4+2.2*q[5]]); p=np.array([.36*math.cos(a),.36*math.sin(a),ZS_])+v*u-np.array([0,0,4.9])*u*u; r=(.022+.050*q[4]**2)*(1.15 if side else .9)
        if p[2]<.02 or (abs(p[0])<1.8 and abs(p[1])<.46 and p[2]<.90 and u>.25): o.matrix_world=Matrix.Translation((0,0,-20)); continue
        o.matrix_world=Matrix.Translation(p)@Matrix.Diagonal((r,r,r*(1.3+.4*q[0]),1))
    for i,o in enumerate(PUD): k=ss(t,TSP+.45+.08*i,TSP+.75+.1*i); o.location=(1.6*(1-k),-.62*(1-k),0); o.scale=(max(k,1e-3),max(k,1e-3),1)
def sparks(t,on):
    for o,q in zip(SPK,SQ):
        if not on: o.matrix_world=Matrix.Translation((0,0,-20)); continue
        u=((t*2.4+q[0])%1.)*.42; a=q[1]*2*math.pi; v=np.array([1.1*math.cos(a),-.55+.6*math.sin(a),1.2+1.1*q[2]]); p=np.array([.05*math.cos(a),-.14,ZS_+.16])+v*u-np.array([0,0,4.9])*u*u; d=v-np.array([0,0,9.8])*u; o.matrix_world=Matrix.Translation(p)@Vector(d).to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Scale(1-u*1.6,4)
# ---- two men in the way of the soup
G0=[(1.62,-.92,-.55),(2.55,-1.25,-.85)]
def gst(i,t):
    x,y,a=G0[i]; r=idle(t+3*i); s=ss(t,TC-.35,TC+.05); r['chest']=r['chest']@Rm(x=-.12*s,y=0); r['head']=tow(r['head'],r['chest']@Rm(x=-.1,z=.1),.9); return dict(r=r,pos=np.array([x,y,r['pos'][2]*ZS]),yaw=Rm(z=-math.pi/2+a),wide=.14,ground=True,hands={'L':((.26,-.40,1.46),s*.95,(1.,.2,-.5)),'R':((.24,-.42,1.42),s*.95,(1.,.2,-.5))})
GH=[TSP+.34,TSP+.46]; SK=[ko2(GN[0].g,lambda t:gst(0,t),GH[0],GH[0]+2.6,(1.0,-.25,2.7),-.5*math.pi,.25,sweep=(-3.2,0,2.6),seed=1,rest=.19),ko2(GN[1].g,lambda t:gst(1,t),GH[1],GH[1]+2.6,(1.1,.10,3.1),-.5*math.pi,-.3,sweep=(-3.2,0,2.6),seed=5,rest=.19)]
def goon(i,t):
    g=GN[i]
    if t<GH[i]: P=gst(i,t); g.f.shape(**(OUCH if t>TC-.2 else D0)); dz=g.g.pose(**P); g.f.place(P['r'],P['yaw'],dz)
    else: r=SK[i][0](min(t,GH[i]+2.5)); g.pose(r,r['pos'],np.eye(3),OUCH if t<SK[i][1]+.25 else DIZZY)
D0=dict(open=0,brow=-.4,worry=-.5,smile=-.2)
# ---- he arrives behind the table and helps himself. clock w 0 = start of shot 4
def agent(t):
    p=np.array([.34,.98-.0*t,0.]); r=idle(t+1); p[2]=r['pos'][2]*ZS; Y=np.eye(3); sc_=ss(t,.0,.38)*(1-ss(t,.40,.78)); up=ss(t,.42,.86)*(1-ss(t,1.18,1.5)); nod=tw(t,1.62,.10)+tw(t,1.92,.10)
    r['chest']=r['chest']@Rm(x=.16+.22*sc_,z=-.05); r['head']=tow(r['head'],r['chest']@Rm(x=.22*sc_-.02-.10*up+.24*nod,z=-.05),.92)
    FA.shape(open=.55*ss(t,.74,.88)*(1-ss(t,1.04,1.16)),pinch=.5*tw(t,.62,.12),smile=-.35+1.45*ss(t,1.35,1.65),brow=-.3+.9*ss(t,1.30,1.55),worry=-.55+.5*ss(t,1.3,1.55),gaze=(-.1,-.9*(1-ss(t,1.35,1.5))),wide=-.1); W=world_hand(p,Y,r)
    a=np.array([.10,.24,ZS_+.10]); b=np.array([.32,.775,1.61]); c=np.array([.22,.44,ZS_+.24]); s_=ss(t,0,.36); u_=ss(t,.40,.84); d_=ss(t,1.16,1.55); q=(a+[0,0,.22])*(1-s_)+a*s_; q=q*(1-u_)+b*u_; q=q*(1-d_)+c*d_; q=q+np.array([0,0,.06*math.sin(math.pi*u_)])
    an=-.30-.62*u_*(1-.5*d_); RL=np.array((Matrix.Rotation(an,3,'Y')@Matrix.Rotation(.50,3,'X'))); h=q+RL@np.array([0,.03,.27]); dz=AG.pose(r,p,yaw=Y,wide=.12,hands={'R':(W(h-[-.0,-.09,.0],-1),1.,(1.,.4,-.5)),'L':((.17,-.36,1.30),1.,(1.,.25,-.6))},ground=True,tag=tagdown(t,.12)); FA.place(r,Y,dz,blink=.15+.75*tw(t,1.05,.13)); put_phone(PH,AG,dz,0,s='L'); c_,d_1=palm(AG,'R'); c_=np.array(c_)+[0,0,dz]; v_=nz(c_-q); LD.matrix_world=Matrix.Translation(c_-v_*.30)@Vector(v_).to_track_quat('Z','Y').to_matrix().to_4x4(); LS.hide_render=not(.30<t<1.02)
def act(k,q,w):
    g=gtime('dining',k,q); late=k>=2; t=w if not late else TSP+.35+(w if k==2 else 1.2+w)
    bomb(t); BM.b.matrix_world=Matrix.Translation((0,0,.065))@BM.b.matrix_world if k>=4 else BM.b.matrix_world; soup(t); sparks(g,k==2 or(k==3 and w<.5) or(k==4 and q<.45)); [goon(i,t if k<2 else TSP+2.2) for i in(0,1)]
    v=plan.clock_at(g); fl=k==2 and .25<w<.55; BM.time(88-int(w*40)%60 if fl else v); BM.led.scale=(1,1,1) if (k!=4 or q<.4) and int(g*(8 if g>plan.FAST else 2))%2 else (.6,)*3
    for o in BM.seg.values():
        if k==4 and q>.42 and int(g*30)%7==0: o.scale=(1e-4,)*3
    for s,e in DOORS: a=1.5*ss(t,-.02,.16); e.rotation_euler=(0,0,s*a)
    if k==3: agent(w); agent(w)
    else: AG.pose(idle(0),np.array([3.5,3.4,.93]),yaw=np.eye(3)); LD.matrix_world=Matrix.Translation((0,0,-20)); PH.e.matrix_world=Matrix.Translation((0,0,-20)); FA.shape(); FA.place(idle(0),np.eye(3),0)
def c1(q,t): return mix((.72,-1.75,1.05),(.55,-1.50,1.28),ez(q)),mix((-4.4,-.50,1.10),(-2.2,-.2,1.05),ez(q)),mix((26,),(22,),ez(q))[0],-.05
def c2(q,t): return mix((.20,-3.10,1.10),(.95,-3.75,1.30),ez(q)),mix((-.75,0,1.35),(1.25,-.3,1.10),ez(np.clip((q-.12)/.5,0,1))),mix((23,),(20,),q)[0],.05-.09*q
def c3(q,t): return mix((-.10,-1.02,2.12),(.02,-.66,1.78),ez(q)),(0,-.03,ZS_+.05),mix((27,),(31,),ez(q))[0],.10*math.sin(t*3)
def c4(q,t): return mix((.98,-.80,1.98),(.84,-.52,1.80),ez(q)),mix((.18,.60,1.50),(.27,.86,1.62),ez(q)),mix((25,),(33,),ez(q))[0],-.02
def c5(q,t): return mix((.02,-1.08,1.98),(.0,-.92,1.90),ez(q)),(0,-.10,ZS_+.03),37,0.
def c6(q,t): return mix((.03,-1.0,1.92),(.0,-.80,1.84),q),(0,-.10,ZS_+.03),39,0.
D_=plan.DUR('dining'); SH=[(D_[0],-.15,TC+.08,None,c1,3.),(D_[1],TC-.10,TC+1.65,[(0,.9),(.22,.7),(.42,.55),(.7,.7),(1,1.3)],c2,3.4),(D_[2],0,D_[2],None,c3,1.1),(D_[3],0,D_[3],None,c4,1.6),(D_[4],0,D_[4],None,c5,1.),(D_[5],0,D_[5],None,c6,.95)]
SPOTE=1200; SPOTC=(1,.80,.58); KEYK=.95
exec(cast2.cast.TAIL); print('frames',NF)
