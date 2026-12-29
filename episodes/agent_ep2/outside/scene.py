"""outside : boom"""
import sys,os; H_L=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H_L,'..'))
import cast2; HERE_=cast2.HERE_; HOTEL_SRC='FIRE=[]; NIGHT=%r; SETFN=lambda:outdoors()\n'%(cast2.H2+'/night.png')+cast2.HOTEL+'''
SX=60.
def pine(x,y,s=1.):
    tube([(x,y,0),(x,y,.4*s),(x,y,.8*s)],[.12*s,.10*s],mat('#5A2A1E'),8)
    for k in range(4): r=(1.15-.24*k)*s; z=(.5+.72*k)*s; loft([(x,y,z,r,r,2),(x,y,z+1.05*s,.03,.03,2)],mat(['#1F4A44','#28605A'][k%2]),12); loft([(x,y,z+.42*s,r*.62,r*.62,2),(x,y,z+1.09*s,.03,.03,2)],mat('#E6EEFA'),12)
def outdoors():
    g=random.Random(3); SN='#DCE6F6'
    flat([(-40,-30,0),(110,-30,0),(110,40,0),(-40,40,0)],mat(SN))
    night([(SX-36,28,-6),(SX+36,28,-6),(SX+36,28,40),(SX-36,28,40)]); flat([(SX-60,28.2,38),(SX+60,28.2,38),(SX+60,28.2,120),(SX-60,28.2,120)],mat('#122260',0,1.)); flat([(SX-90,28.3,-6),(SX+60,28.3,-6),(SX+60,28.3,60),(SX-90,28.3,60)],mat('#122260',0,1.)); night([(-20,24.,-3),(20,24.,-3),(20,24.,24),(-20,24.,24)])
    for i in range(40): x=SX+g.uniform(-14,14); y=g.uniform(-8,15); loft([(x,y,-.10,g.uniform(.5,1.6),g.uniform(.3,.8),2),(x,y,g.uniform(.04,.16),.1,.1,2)],mat(['#EEF4FF','#CBD8EE'][i%2]),14)
    for x,y,s in((-9,9,1.5),(-7.6,12,1.7),(8.8,9.5,1.6),(10.5,12,1.9),(-10.5,5,1.2),(9.5,4,1.1)): pine(SX+x,y,s)
    # path back to the hotel
    for i in range(12): loft([(SX+.10*math.sin(i*2.1),-3.+i*1.1,.006,.55,.40,2),(SX,-3.+i*1.1,.018,.45,.33,2)],mat('#B9C6E2'),14)
    # ---- the wreck, around the origin
    for i in range(16): x=g.uniform(-6,6); y=g.uniform(-3,9); loft([(x,y,-.06,g.uniform(.5,1.4),g.uniform(.4,.9),2),(x,y,g.uniform(.05,.2),.1,.1,2)],mat(['#8E93B0','#EEF4FF','#5E5A74'][i%3]),12)
    W=.98; flat([(-W,-.95,.012),(W,-.95,.012),(W,1.0,.012),(-W,1.0,.012)],mat('#4A2A24'))
    for k in range(10): h=[1.25,.85,1.5,1.1,.55,.75,.42,1.0,1.55,1.9][k]; x=-W+.10+k*.196; box((x,1.0,h/2),(.18,.05,h),mat(['#24584A','#1C4438'][k%2])); box((x,1.0,h),(.17,.06,.10),mat('#17122A'),rot=(0,.5*(-1)**k,0))
    for s in(-1,1): box((s*W,-.95,1.16),(.12,.14,2.32),mat('#5A2A1E'))
    box((0,-.95,2.36),(2.18,.16,.14),mat('#5A2A1E'),rot=(0,.05,0))
    for i in range(46):
        x=g.choice([-1,1])*g.uniform(1.4,6.5); y=g.uniform(-1.5,10); L=g.uniform(.5,1.8); box((x,y,g.uniform(.08,.5)),(L,g.uniform(.10,.24),g.uniform(.06,.14)),mat(g.choice(['#5A2A1E','#2A1A26','#8A4424','#C8502E','#3A2036'])),rot=(g.uniform(-.5,.5),g.uniform(-.7,.7),g.uniform(0,3)))
    for x,y,h in((-3.6,5,2.6),(3.9,6,3.2),(2.2,7.5,1.7),(-2.0,8.,1.9)): box((x,y,h/2),(1.3,.3,h),mat('#6A2A2E')); [box((x-.5+.33*i,y,h+.10*(i%2)),(.30,.28,.4+.3*(i%3)),mat('#43182A')) for i in range(4)]
    e=bpy.data.objects.new('ch',None); COLL.objects.link(e); CH.append((e,Vector((0,0,30))))
'''
exec(compile(cast2.rig(),'rig2','exec')); exec(cast2.PRE+cast2.guy2_src()+cast2.POST); exec(cast2.KIT2); exec(cast2.KIT3); import json
for o in list(COLL.objects):
    if o.type=='MESH' and o.data.materials and o.data.materials[0].name=='#22356E' and len(o.data.vertices)<=4: bpy.data.objects.remove(o)
T_=Matrix.Translation; R_=Matrix.Rotation; OFFM=T_((0,0,-40)); SX=60.; rg=np.random.default_rng(8)
MOON=light('AREA',(SX-2.5,-6,5),(SX,-1,1.2),420,(.80,.88,1.),2.5); FRT=light('AREA',(SX+1.2,-6,2.2),(SX,-2.2,1.5),60,(1,.86,.72),1.2); BL=light('POINT',(SX,8.,3.5),(0,0,0),0,(1,.52,.18)); BL.data.shadow_soft_size=1.6; RIM=light('AREA',(SX+1.5,4.5,4.),(SX,-1.5,1.3),0,(1,.50,.18),2.5)
W1=light('AREA',(-1.6,-3.6,3.0),(0,0,1.5),190,(.90,.92,1.),1.6); W2=light('POINT',(2.4,1.6,1.1),(0,0,0),170,(1,.50,.18)); W2.data.shadow_soft_size=.5; W3=light('POINT',(-2.6,2.6,1.),(0,0,0),150,(1,.46,.16)); W3.data.shadow_soft_size=.5
# ---- the hotel, built out of pieces that can leave
PC=[]; HY=9.
def piece(o,c,v,w): o.location=(0,0,0); PC.append((o,np.array(c,float),np.array(v,float),np.array(w,float)))
for i in range(10):
    for j in range(5):
        x=-4.5+i; z=.55+1.1*j; c='#FFC052' if (i%2==1 and j in(1,3)) else ['#C8502E','#B8462A','#D25A34'][(i+2*j)%3]
        if i in(4,5) and j<2: c='#24584A'
        o=box((0,0,0),(1.01,.35,1.11),mat(c,0,1.15) if c=='#FFC052' else mat(c)); k=(x/5,(z-2.6)/3); piece(o,(SX+x,HY,z),(k[0]*6+rg.normal()*1.2,-3.0-4.0*rg.uniform(),4.+k[1]*4+rg.uniform(0,3)),rg.normal(0,5,3))
        if c=='#FFC052': q=box((0,-.20,0),(.06,.05,1.),mat('#8A4424'),par=o); q=box((0,-.20,0),(.95,.05,.06),mat('#8A4424'),par=o); q=box((0,-.22,-.52),(1.1,.16,.08),mat('#EEF4FF'),par=o)
for i in range(11):                                                       # snowy roof, a big gable
    x=-5.+i; z=8.6-.62*abs(x); o=box((0,0,0),(1.16,2.4,.34),mat('#EEF4FF'),fine=1); q=box((0,0,-.24),(1.14,2.3,.16),mat('#6A2A2E'),par=o); a=0 if i==5 else (.555*np.sign(x)); piece(o,(SX+x,HY+.5,z),(x*1.0+rg.normal(),-2.-3*rg.uniform(),8.5+rg.uniform(0,3)),rg.normal(0,4,3)); PC[-1]=PC[-1]+(a,)
for i in range(9):
    x=-4.+i; h=2.95-.62*abs(x); o=box((0,0,0),(1.01,.30,h),mat(['#B8462A','#C8502E'][i%2])); piece(o,(SX+x,HY+.05,5.5+h/2),(x*1.2,-3-3*rg.uniform(),6+rg.uniform(0,3)),rg.normal(0,5,3))
SG=box((0,0,0),(3.2,.16,.80),mat('#5A2A1E')); _w=words('HOTEL',.70,mat('#FFE08A',0,1.4),par=SG); _w.data.transform(T_((0,-.10,0))@R_(math.pi/2,4,'X')); piece(SG,(SX,HY-.36,3.05),(1.0,-7.2,6.2),(2.2,.8,3.))
for k in range(14):
    o=[lambda:box((0,0,0),(1.2,.10,.14),mat('#8A4424')),lambda:loft([(0,0,-.05,.5,.5,2),(0,0,.05,.5,.5,2)],mat('#FFFAF0'),16),lambda:box((0,0,0),(.5,.5,.10),mat('#B3262F'))][k%3](); a=rg.uniform(0,6.28); piece(o,(SX+rg.uniform(-3,3),HY+.8,rg.uniform(1,4)),(4*math.cos(a),-3-5*rg.uniform(),7+4*rg.uniform()),rg.normal(0,7,3))
# ---- fire and smoke: blobs from hot to dark
FB=[]
for i in range(60):
    kind=0 if i<14 else 1 if i<32 else 2 if i<44 else 3; a=rg.uniform(0,6.28); u=rg.uniform(-.25,1); r=math.sqrt(1-u*u); d=np.array([r*math.cos(a),-.55*abs(r*math.sin(a)) if kind<3 else .5*abs(r*math.sin(a)),u]); FB.append((ball((0,0,0),1.,mat(['#FFF3B8','#FFB02E','#F25A22','#4A3350'][kind],0,[1.5,1.35,1.15,.55][kind]),22,fine=1),kind,d,rg.uniform(0,1,4)))
SNO=[ball((0,0,0),1.,mat('#FFFFFF',0,.8),8,fine=1) for _ in range(110)]; SNQ=rg.uniform(0,1,(110,5))
FL=[]
for i,(x,y,s) in enumerate(((-2.7,1.6,.55),(-3.3,2.4,.8),(2.4,2.0,.6),(3.2,3.2,.95),(-1.7,4.5,.8),(1.5,5.2,.9),(4.6,2.0,.6),(-4.8,3.4,.9))):
    for c,k,e in(('#F25A22',1.,1.2),('#FFB02E',.66,1.4),('#FFF3B8',.36,1.6)): o=loft([(0,0,z,q,q*.8,2) for z,q in((0,.40),(.35,.50),(.85,.34),(1.35,.14),(1.7,.02))],mat(c,0,e),14,fine=1); FL.append((o,x,y-.12*(1-k),s,k,i))
SMK=[ball((0,0,0),1.,mat(['#4A3E58','#5E5068'][i%2],0,.35),14,fine=1) for i in range(26)]; SKQ=rg.uniform(0,1,(26,4)); SPL=[ball((0,0,0),1.,mat('#F4F8FF',0,.3),10,fine=1) for _ in range(26)]; SPQ=rg.uniform(0,1,(26,4))
DOOR=bpy.data.objects.new('door',None); COLL.objects.link(DOOR); DOOR.location=(0,-1.0,.03); box((0,0,1.13),(1.84,.07,2.26),mat('#8A4424'),par=DOOR); [box((0,-.045,.22+.105*k),(1.50,.03,.05),mat('#5A2A1E'),rot=(.5,0,0),par=DOOR) for k in range(18)]; ball((.78,-.09,1.05),(.05,.05,.05),mat('#E8A53A'),12,par=DOOR)
_c=open(cast2.H2+'/closet/scene.py').read(); _a=_c.index("BOTTLE[0]=0; DA="); _b=_c.index("PANIC=D("); _s=_c[_a:_b].split('\n'); _s=[l for l in _s if not l.startswith('TR=')]; exec('\n'.join(_s)+'\nTR=[]\n')
def soot(objs,k=.66):                                                    # everything but the eyes turns to charcoal
    for o in objs:
        for i,m in enumerate(o.data.materials):
            n=m.name[:7]
            if not n.startswith('#') or n in('#FFF8EC','#2A0F1A','#B5404A') : continue
            c=np.array([int(n[j:j+2],16) for j in(1,3,5)],float); lum=c.mean()
            if c[2]>c[0]+20 and lum>90: continue
            skin=n in('#F2B58C','#C4714F') or (c[0]>150 and c[0]-c[2]>50 and c[1]>90); d=c*.62+np.array([176,178,192])*.38 if skin else c*(1-k)+np.array([44,40,52])*k; o.data.materials[i]=mat('#%02X%02X%02X'%tuple(int(v) for v in d))
for G_ in(DA,GA): attach(G_,[ball((x,y,z),(a,.016,b),mat('#4A4754'),12,fine=2) for x,y,z,a,b in((-.050,-.118,1.872,.036,.013),(.074,-.112,1.800,.024,.019),(-.090,-.094,1.775,.026,.015),(.034,-.112,1.722,.024,.012))],2)
for G_,F_ in((DA,FD),(GA,FG)): soot([o for o,_,_ in G_.O]+F_.ld+F_.ln)
BOTTLE[0]=0; AG=Guy2('F',('#4A4759','#2C293A','#25223F')); FA=Act(AG,'F'); PH=Phone(); GN=[Goon('C',0,0,1.),Goon('E',1,0,1.)]; CASTN=[('agent',AG)]
TB=plan.BOOM-plan.ST['outside',0][0]
FLY=[ko2(GN[0].g,lambda t:dict(r=idle(t),pos=np.array([SX-1.5,HY-1.,3.]),yaw=np.eye(3)),TB+.05,TB+3,(-1.6,-2.6,8.6),2.2*math.pi,1.,seed=2,drag=0)[0],ko2(GN[1].g,lambda t:dict(r=idle(t),pos=np.array([SX+1.8,HY-1.,3.]),yaw=np.eye(3)),TB+.10,TB+3,(1.5,-3.2,9.6),-2.6*math.pi,-1.,seed=4,drag=0)[0]]
WV=1.30
def walk(t,x0,y0,yaw,s=1.,face=SERIOUS):
    Y=Rm(z=yaw); f=Y@np.array([0,-1.,0]); r=cyc(WLK,t*WV/(WLK['_v']*XS)); p=np.array([x0,y0,0.])+f*WV*t; p[2]=r['pos'][2]*ZS; r['head']=tow(r['head'],r['chest']@Rm(x=.02),.9); FA.shape(**face); dz=AG.pose(r,p,yaw=Y,wide=.10,hands={'R':((.075,-.36,1.30),1.,(1.,.25,-.6))},ground=True,tag=tagdown(t)); FA.place(r,Y,dz,blink=.12+.8*tw(t,1.75,.09)); put_phone(PH,AG,dz,yaw+.1); return p
def act(k,q,w):
    g=gtime('outside',k,q); u=w-TB
    for i,(o,n) in enumerate(zip(SNO,SNQ)): zz=(n[2]*5-1.1*g*(.7+.5*n[3]))%5.; cx=(SX if k==0 else 0); cy=(-1.4-WV*w if k==0 else 0); o.matrix_world=T_((cx+(n[0]-.5)*8+.25*math.sin(g*1.5+i),cy-2.2+n[1]*9,zz))@Matrix.Scale(.012+.016*n[4],4)
    fl=1+.18*math.sin(g*23)+.12*math.sin(g*37+1)
    if k==0:
        for pc in PC:
            o,c,v,sp=pc[:4]; a=pc[4] if len(pc)>4 else 0
            if u<=0: o.matrix_world=T_(c)@R_(a,4,'Y'); continue
            p=c+v*u*1.15-np.array([0,0,4.4])*u*u; o.matrix_world=T_(p)@R_(a+sp[1]*u,4,'Y')@R_(sp[0]*u,4,'X')@R_(sp[2]*u,4,'Z') if p[2]>-1 else OFFM
        for o,kd,d,n in FB:
            v=u-.05*n[0]-(.0,.03,.06,.22)[kd]
            if v<=0: o.matrix_world=OFFM; continue
            R=(3.0,4.4,5.0,5.6)[kd]*(1-math.exp(-v*4.2))*(.55+.6*n[1]); s=(1.25,1.55,1.5,2.0)[kd]*(1-math.exp(-v*6))*(.7+.6*n[2]); s*=(1-.75*ss(v,.7,2.0)) if kd<2 else 1+.18*v; p=np.array([SX,HY+(.6,.9,1.6,3.0)[kd],2.6+(.5,.8,1.2,2.4)[kd]*v])+d*R+np.array([0,0,(.3,.9,1.5,2.0)[kd]*v*(.5+n[3])]); o.matrix_world=T_(p)@Matrix.Diagonal((s*(1+.12*math.sin(v*9+n[0]*9)),s,s*(1+.12*math.cos(v*8+n[1]*9)),1))
        fx=0 if u<0 else (1-math.exp(-u*30))*(.42+.58*math.exp(-u*2.4))*fl; BL.data.energy=9000*fx; RIM.data.energy=850*fx
        for i,(G_,f_) in enumerate(zip(GN,FLY)):
            t0=TB+.05+.05*i
            if w<t0: G_.pose(idle(0),np.array([SX+(-1.5,1.8)[i],HY+3.,.95]),np.eye(3))
            else: r=f_(min(w,TB+2.9)); G_.pose(r,r['pos'],np.eye(3),OUCH)
        walk(w,SX+.05,-1.4,0.)
        for o in SMK+SPL+[f[0] for f in FL]: o.matrix_world=OFFM
        dave(0,lerpx([(0,{})],0),0); gary(0,lerpx([(0,{})],0),0); return
    for o in [p[0] for p in PC]+[f[0] for f in FB]: o.matrix_world=OFFM
    for i in(0,1): GN[i].pose(idle(0),np.array([30.+i,30,.95]),np.eye(3))
    BL.data.energy=RIM.data.energy=0; W2.data.energy=170*fl; W3.data.energy=150*(2-fl)
    walk(w,-.02,8.2,math.pi+.03)
    for o,x,y,s,kk,i in FL: f=1+.16*math.sin(g*(13+i)+i*2+kk*3); o.matrix_world=T_((x+.03*math.sin(g*17+i),y,0))@Matrix.Diagonal((s*kk*(2-f),s*kk*(2-f),s*(.45+.55*kk)*f,1))
    F0=.42; a=ss(w,F0,F0+.42)**2*math.pi/2; bz=w-(F0+.42); a-=.07*abs(math.sin(bz*15))*math.exp(-bz*9) if bz>0 else 0; DOOR.rotation_euler=(a*.985,0,0)
    for o,n in zip(SPL,SPQ):
        v=w-F0-.38-.05*n[0]
        if v<0 or v>.8: o.matrix_world=OFFM; continue
        sd=-1 if n[1]<.5 else 1; p=np.array([sd*(.95+1.6*n[2]*v),-1.2-2.0*n[3]-.6*v,.05+1.7*n[0]*v-2.4*v*v]); o.matrix_world=T_(p)@Matrix.Scale((.05+.13*n[2])*math.sin(min(1,v/.8)*math.pi)**.5+1e-4,4)
    for i,(o,n) in enumerate(zip(SMK,SKQ)):
        v=(g*.55+n[0])%1.
        if i<12: hx=(-.235,.06) if i%2 else (.255,.24); o.matrix_world=T_((hx[0]+.05*math.sin(v*7+i),hx[1]+.05,1.97+.42*v))@Matrix.Scale(.012+.045*math.sin(v*math.pi),4)
        else: x,y=FL[(i%8)*3][1:3]; o.matrix_world=T_((x+.5*(n[1]-.5)+.3*v,y+.6,1.0+4.2*v))@Matrix.Scale(.12+.55*v,4)
    da=[(0,D(wide=1.5,brow=.2,smile=-.3)),(.85,D(wide=1.6,brow=.2,smile=-.3,gx=0)),(1.05,D(wide=1.3,brow=.1,smile=-.35,blink=0)),(1.5,D(wide=1.,brow=-.1,worry=-.2,smile=-.5,gx=.3,turn=.05)),(1.9,D(wide=.2,brow=-.6,worry=-.8,smile=-.8,gx=.9,turn=.32)),(2.2,D(wide=.1,brow=-.7,worry=-.9,smile=-.8,gx=.9,turn=.36))]; ga=[(0,D(wide=1.,smile=.1)),(.8,D(wide=1.1,smile=.1,gy=-.5)),(1.12,D(wide=.6,smile=.7,brow=1.,worry=.8,gx=-.2)),(1.7,D(wide=.4,smile=1.3,brow=1.1,worry=.9,gx=-.8,turn=-.12)),(2.2,D(wide=.3,smile=1.4,brow=1.1,worry=.9,gx=-.9,turn=-.2))]
    dave(g,lerpx(da,w),0.); gary(g,lerpx(ga,w),say('g3',g))
    for o in SW: o.matrix_world=OFFM
def D(**k): return k
def c1(q,t): y=-1.4-WV*t; k=math.exp(-max(0,t-TB)*5)*(t>TB); return mix((SX+.55,y-2.15,1.02),(SX+.30,y-1.95,1.10),ez(q))+np.array([math.sin(t*61),0,math.cos(t*53)])*.035*k if False else tuple(np.array(mix((SX+.60,y-2.35,.95),(SX+.30,y-1.85,1.12),ez(q)))+np.array([math.sin(t*61),0,math.cos(t*53)])*.035*k),mix((SX+.02,y,1.72),(SX+.0,y,1.62),ez(q)),mix((21,),(24,),ez(q))[0],-.03
def c2(q,t): z=ez(np.clip((t-.70)/.75,0,1)); return mix((.10,-4.7,1.55),(.03,-1.75,1.80),z),mix((.0,-.2,1.22),(.02,.14,1.62),z),mix((25,),(27,),z)[0],.02*z
D_=plan.DUR('outside'); SH=[(D_[0],0,D_[0],None,c1,2.2),(D_[1],0,D_[1],None,c2,2.6)]
SPOTE=0; SPOTC=(1,1,1); KEYK=.30
exec(cast2.cast.TAIL); print('frames',NF)
