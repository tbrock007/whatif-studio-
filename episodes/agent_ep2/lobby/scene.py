"""lobby : the clock, the entrance, the walk past, and the grand staircase"""
import sys,os; H_L=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H_L,'..'))
import cast2; HERE_=cast2.HERE_; HOTEL_SRC='FIRE=[]; NIGHT=%r; SETFN=lambda:hotel()\n'%(cast2.H2+'/night.png')+cast2.HOTEL
exec(compile(cast2.rig(),'rig2','exec')); exec(cast2.PRE+cast2.guy2_src()+cast2.POST); exec(cast2.KIT2); exec(cast2.KIT3)
light('POINT',(5.0,1.4,.9),(0,0,0),420,(1,.52,.20)).data.shadow_soft_size=.3; light('AREA',(0,.3,4.6),(0,.6,0),520,(1,.74,.42),2.2); light('AREA',(0,6.4,5.6),(0,3.2,1),420,(.62,.72,1.),2.); light('AREA',(-4.6,2.4,3.4),(-3.8,2.4,.6),160,(1,.78,.46),1.); light('AREA',(0,3.6,3.0),(0,6.6,3.6),260,(1,.72,.42),1.4); FACEL=light('AREA',(-1.2,-3.2,2.6),(.6,-1.05,1.3),46,(1,.84,.62),.8)
# front doors
flat([(1.05,-5.93,0),(-1.05,-5.93,0),(-1.05,-5.93,2.75),(1.05,-5.93,2.75)],mat('#2A4A8E',0,.75)); DOORS=[]
box((0,-5.86,2.84),(2.5,.22,.20),mat('#C9793F')); [box((s*1.14,-5.86,1.4),(.18,.22,2.8),mat('#C9793F')) for s in(-1,1)]
for s in(-1,1):
    e=bpy.data.objects.new('door',None); COLL.objects.link(e); e.location=(s*1.04,-5.80,0); DOORS.append((s,e))
    for x,w,z,h in((-.04,.10,1.36,2.70),(-.96,.10,1.36,2.70)): box((s*x,0,z),(w,.07,h),mat('#8A4424'),par=e)
    for z,h in((.40,.80),(1.42,.10),(2.64,.16)): box((s*-.50,0,z),(1.0,.07,h),mat('#8A4424'),par=e)
    box((s*-.50,0,1.7),(.86,.02,1.8),mat('#3E66B4',0,.55),par=e); tube([(s*-.86,.07,.95),(s*-.86,.10,1.15),(s*-.86,.07,1.35)],[.022,.022],mat('#E8A53A'),8,par=e)
FL=[ball((0,0,0),1.,mat('#F4FAFF',0,.5),8,fine=2) for _ in range(70)]; _g=np.random.default_rng(3); FQ=_g.uniform(0,1,(70,6))
BOTTLE[0]=0; AG=Guy2('F',('#4A4759','#2C293A','#25223F')); FA=Act(AG,'F'); BM=Bomb(); PH=Phone(); BOTTLE[0]=1
GN=[Goon(f,i,w,k) for i,(f,w,k) in enumerate((('C',1,1.06),('E',0,1.10),('A',1,.90),('D',0,1.0)))]; CASTN=[('agent',AG)]+[('g%d'%i,g.g) for i,g in enumerate(GN)]
CC=Matrix.Translation((-.33,-2.62,0))@Matrix.Rotation(-.10,4,'Z'); FC1=cordline([(-.40,-2.27,.90),(-.48,-2.05,.55),(-.56,-1.96,.02),(-1.6,-1.35,.017),(-1.1,-.6,.017),(-.2,-.75,.017),(.35,.3,.017),(-.5,1.4,.017),(-2.2,1.2,.017),(-3.4,2.3,.017),(-3.95,3.4,.017)]); DC=Cord(7)
SLP=math.atan2(SR,ST_)
# ---- world clock for the stairs: he climbs from 0, frees his foot at TK, the cart is off
STP=.44; N0=4; TK=4.55; T_TOP=(SN-N0)*STP
def climb(t):
    """feet on real steps"""
    u=min(t/STP,SN-N0+.999); n=int(u); f=u-n; k=N0+n; r=cyc(WLK,t*.9); I=np.eye(3); r['hips']=Rm(z=.10*math.sin(math.pi*u)); r['chest']=Rm(x=.16,z=-.12*math.sin(math.pi*u)); Y=Rm(z=math.pi); s=ez(f)
    top=k>=SN; ank=lambda q:np.array([0,SY0+(min(q,SN+2)-1)*ST_+.12,min(q,SN)*SR+.09]); A_,B_=('L','R') if k%2 else ('R','L'); a=ank(k); b=ank(k-1)*(1-s)+ank(k+1)*s; b[2]+=.15*math.sin(math.pi*f)
    p=np.array([0,SY0+(k-1+s)*ST_+.05,min(k-.55+s,SN)*SR+.845-.02*math.cos(2*math.pi*f)]); off={'L':-.10,'R':.10}
    for S_,q in((A_,a),(B_,b)): leg_ik(r,S_,p,Y,q+[off[S_],0,0],foot=FT[S_] if S_==A_ else FT[S_]+[0,0,-.25*math.sin(math.pi*f)])
    return r,p,Y
def topstand(t):
    r=idle(t); Y=Rm(z=math.pi-.35*ss(t,T_TOP+.1,T_TOP+.5)); p=np.array([0,SY0+SN*ST_+.36,SN*SR+.905]); k=ss(t,TK-.62,TK-.40)*(1-ss(t,TK+.22,TK+.5)); sh=math.sin((t-TK)*30)*k
    r['hips']=Rm(z=.0); r['chest']=Rm(x=.05+.14*k,z=.25*k); a=np.array(p)+Y@np.array([-.12,.16*k-.06*sh,-.82+.20*k+.05*abs(sh)]); leg_ik(r,'R',p,Y,a,foot=FT['R']+[0,0,-.3*k]); leg_ik(r,'L',p,Y,p+Y@np.array([.10,0,-.815])); return r,p,Y
def agent_up(t):
    a=ss(t,T_TOP-.15,T_TOP+.15); r,p,Y=climb(min(t,T_TOP-.01))
    if a>0: r2,p2,Y2=topstand(t); r=mixr(r,r2,a); p=p*(1-a)+p2*a; Y=tow(Y,Y2,a)
    lk=ss(t,TK-.75,TK-.45)*(1-ss(t,TK+.3,TK+.6)); r['head']=tow(r['head'],r['chest']@Rm(x=.34+.18*lk,z=-.10-.55*lk),.9); FA.shape(**SERIOUS,gaze=(-.2-.4*lk,-.8)); dz=AG.pose(r,p,yaw=Y,wide=.10,hands={'R':((.075,-.36,1.33),1.,(1.,.25,-.6))},tag=tagdown(t)); FA.place(r,Y,dz,blink=.15); c=math.atan2(Y[1,0],Y[0,0]); put_phone(PH,AG,dz,c+.10); return p
def cart_y(t):                                                          # tugged one step at a time, then gravity
    if t<TK: u=max(0,(t-.12)/STP); n=int(u); f=ez(min(1,(u-n)*1.7)); return min(SY0+(N0+n+f-6.4)*ST_,SY0+(SN-.9)*ST_+.02)
    return SY0+(SN-.9)*ST_+.02
def cart(t):
    TR=TK+.16
    if t<TR: y=cart_y(t); b=.045*abs(math.sin(math.pi*max(0,(t-.12)/STP)))*(y<SY0+(SN-1.1)*ST_); return np.array([0,y,0]),b,0.
    u=t-TR; s=1.6*u+.5*4.6*u*u; Ls=(SY0+(SN-.9)*ST_-SY0+.5)/math.cos(SLP); y=SY0+(SN-.9)*ST_+.02-s*math.cos(SLP)
    if s<Ls: return np.array([.05*math.sin(u*9),y,0]),.05*abs(math.sin(s/.325*math.pi)),0.
    ue=(-1.6+math.sqrt(1.6**2+2*4.6*Ls))/4.6; w=u-ue; V=5.6; a=min(1.25,w*1.9); return np.array([-2.9*w*w*.9,SY0-.5-V*w*(1-.12*w),0]),.02*abs(math.sin(w*30))*math.exp(-w*2),a
def set_cart(t,g):
    q,b,a=cart(t); z=stair(q[1]); hl=.27; sl=math.atan2(stair(q[1]+hl)-stair(q[1]-hl),2*hl); BM.e.matrix_world=Matrix.Translation((q[0],q[1],(stair(q[1]+hl)+stair(q[1]-hl))/2+b))@Matrix.Rotation(sl,4,'X')@Matrix.Rotation(math.pi-a,4,'Z'); BM.time(plan.clock_at(g)); return q
# ---- guards on the stairs
GP=[(-.62,-1.9,3.5),(.55,-2.35,3.3),(-.18,-3.0,3.5),(.78,-3.45,3.4)]
def grun(i,t):
    x,y0,V=GP[i]; g=GN[i]; c=g.R; y=min(4.95-.38*i,4.6+y0+V*.62*(t-TK+1.35)); r=cyc(c,t*2.6/(c['_v']*XS)+i*.31); r['chest']=r['chest']@Rm(x=.16); r['head']=r['head']@Rm(x=-.30); return dict(r=r,pos=np.array([x,y,stair(y)+r['pos'][2]*ZS+.03]),yaw=Rm(z=math.pi),wide=.12)
HT=[]
for i in range(4): HT.append(next(t for t in np.arange(TK+.2,TK+4,1/240) if cart(t)[0][1]-.36<=grun(i,t)['pos'][1]))
KV=[((-1.3,-2.2,3.6),-.5*math.pi,.5),((1.5,-2.6,3.9),-2.5*math.pi,-.5),((-.5,-3.0,4.4),-.5*math.pi,2.4),((1.0,-3.2,3.5),-2.5*math.pi,.8)]
def flr(x,y): return stair(y) if abs(x)<1.62 else 0.
import pickle,hashlib
_pk='/tmp/lob_%s.pkl'%hashlib.md5((open(os.path.abspath(H_L+'/scene.py')).read().split('# ---- shots')[0]+open(cast2.__file__).read()).encode()).hexdigest()[:10]
if os.path.exists(_pk): KO=pickle.load(open(_pk,'rb'))
else:
    KO=[]
    for i,(v,fl,tw_) in enumerate(KV): S,L=ko2(GN[i].g,lambda t,i=i:grun(i,t),HT[i],HT[i]+3.2,v,fl,tw_,floor=flr,sweep=(0,-3,2.),seed=i,rest=.19,drag=2.2,slide=5.); T_=np.arange(HT[i],HT[i]+3.15,1/60); KO.append(([S(t) for t in T_],L))
    pickle.dump(KO,open(_pk,'wb'))
def goon(i,t):
    g=GN[i]; g.hide(False)
    if t<HT[i]: P=grun(i,t); g.f.shape(**(YELL if t<HT[i]-.35 else OUCH)); dz=g.g.pose(**P); g.f.place(P['r'],P['yaw'],dz); return
    L=KO[i][0]; f=min((t-HT[i])*60,len(L)-1.01); j=int(f); r=MO.at({k:np.stack([L[j][k],L[j+1][k]]) for k in L[0]},min(f-j,.998)); g.pose(r,r['pos'],np.eye(3),OUCH if t<KO[i][1]+.2 else DIZZY)
def flakes(t,on):
    for o,q in zip(FL,FQ):
        u=t-q[0]*.9
        if not on or u<0: o.matrix_world=Matrix.Translation((0,0,-20)); continue
        x=(q[1]-.5)*1.8+(q[4]-.5)*1.6*u+.12*math.sin(u*5+q[5]*9); y=-5.7+(1.2+2.6*q[2])*(1-math.exp(-u*1.5))*1.3; z=.3+2.2*q[3]-.55*u-.1*math.sin(u*4+q[1]*6); o.matrix_world=Matrix.Translation((x,y,max(.015,z)))@Matrix.Scale(.012+.016*q[5],4)
def walk(p,Y,t,x,nod=.33,turn=-.10):
    r=cyc(WLK,t*1.12/(WLK['_v']*XS)); p[2]=r['pos'][2]*ZS; r['head']=tow(r['head'],r['chest']@Rm(x=nod,z=turn),.9); FA.shape(**x); dz=AG.pose(r,p,yaw=Y,wide=.10,hands={'R':((.075,-.36,1.33),1.,(1.,.25,-.6))},ground=True,tag=tagdown(t)); FA.place(r,Y,dz,blink=.15); put_phone(PH,AG,dz,math.atan2(Y[1,0],Y[0,0])+.10)
def act(k,q,w):
    g=gtime('lobby',k,q); st=k>=3; FC1.hide_render=st; DC.o.hide_render=k not in(3,4); FACEL.data.energy=46 if k==2 else 0
    for s,e in DOORS: a=1.75*ss(w,.05,.42) if k==1 else 0; e.rotation_euler=(0,0,-s*a+ (s*.10*math.exp(-max(0,w-.42)*4)*math.sin(max(0,w-.42)*14) if k==1 else 0))
    flakes(w,k==1)
    for n in GN: n.hide(k<4)
    if k<3:
        BM.e.matrix_world=CC if k!=1 else Matrix.Translation((0,0,-20)); BM.time(plan.clock_at(g))
        if k==0: walk(np.array([3.,9.,0.]),Rm(z=0),0,SERIOUS)
        if k==1: walk(np.array([.0,-5.55+1.12*max(0,w-.10),0.]),Rm(z=math.pi),w,dict(SERIOUS,gaze=(-.2,-.8)))
        if k==2: walk(np.array([.62+.02*w,-.30-1.12*w,0.]),Rm(z=-.06),w,dict(SERIOUS,gaze=(-.25,-.8)))
    else:
        agent_up(w); agent_up(w); c=set_cart(w,g)
        if k in(3,4):
            an=AG.J['anR']; h=np.array(BM.e.matrix_world@Vector((0,-.30,.70))); fr=ss(w,TK+.10,TK+.40); a=np.array(an)*(1-fr)+(h+[.1,.35,-.2])*fr; sag=.10+.10*fr; P=[h+(a-h)*u+np.array([.05*math.sin(u*6),0,-sag*math.sin(math.pi*u)]) for u in np.linspace(0,1,7)]
            for p_ in P[1:-1]: p_[2]=max(p_[2],stair(p_[1])+.03)
            DC.set(P)
        if k>=4: [goon(i,w) for i in range(4)]
    e,pv=CH[0]; e.matrix_world=Matrix.Translation(pv)@Matrix.Rotation(.03*math.sin(w*1.7),4,'Y')
# ---- shots
def c1(q,t): return mix((-.50,-3.95,1.22),(-.40,-3.52,1.10),ez(q)),(-.33,-2.7,1.03),31,.02
def c2(q,t): return mix((.55,-1.85,.62),(.30,-2.35,1.10),ez(q)),mix((0,-5.4,1.25),(0,-4.5,1.38),ez(q)),mix((22,),(27,),ez(q))[0],.04*(1-q)
def c3(q,t): return mix((-.12,-4.50,1.26),(.10,-4.42,1.36),ez(q)),mix((.03,-1.0,1.36),(.16,-1.9,1.36),ez(q)),mix((22,),(24,),ez(q))[0],-.02
def c4(q,t): y=climb(min(t,T_TOP-.01))[1]; z=ez(np.clip((q-.42)/.40,0,1)); return mix((1.22,y[1]+.10,y[2]-.38),(.80,y[1]+1.88,y[2]+.96),z),mix((-.10,y[1]-.42,y[2]-.78),(-.02,y[1]-.50,y[2]+.02),z),mix((21,),(20,),z)[0],-.04
def c5(q,t): return mix((-1.95,7.95,3.75),(-1.75,7.90,4.25),ez(q)),mix((.02,6.45,3.55),(.10,5.7,3.05),ez(q)),mix((23,),(20,),ez(q))[0],.05
def c6(q,t): return mix((.62,.55,.75),(.40,.05,1.05),ez(q)),mix((.0,5.2,2.35),(.0,3.4,1.55),ez(q)),mix((23,),(20,),q)[0],-.05+.10*q
def c7(q,t): return mix((2.55,-1.75,.55),(2.05,-2.55,.80),ez(q)),mix((-.2,2.6,1.05),(-1.0,.2,.60),ez(q)),20,.05
D_=plan.DUR('lobby'); T6=min(HT)-.42
SH=[(D_[0],0,1.,None,c1,.8),(D_[1],0,D_[1],None,c2,2.6),(D_[2],0,D_[2],None,c3,2.2),(D_[3],1.6,1.6+D_[3],None,c4,2.2),(D_[4],TK-1.05,TK+.52,None,c5,2.2),(D_[5],T6,T6+1.35,[(0,1.2),(.25,.8),(.45,.45),(.75,.5),(1,1.2)],c6,3.2),(D_[6],T6+1.05,T6+1.05+D_[6],None,c7,3.0)]
SPOTE=1500; SPOTC=(.62,.74,1.); KEYK=1.25
exec(cast2.cast.TAIL); print('top',T_TOP,'free',TK,'hits',[round(h,2) for h in HT],'land',[round(k[1],2) for k in KO],'frames',NF)
