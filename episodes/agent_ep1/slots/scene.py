"""scene.py : the tag snags a slot lever. JACKPOT.   scene.py rough out frames | clips [step] | info"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import cast; exec(compile(cast.load_rig(),'rig_ep1','exec')); exec(cast.PRE+cast.guy2_src()+cast.POST); import coins as CN
lin_=lin                                                                # hex -> linear colour, before lin() becomes the sampler
FPS=24; ez=lambda q:q*q*(3-2*q); wrap_all(); ZS,XS=.918,.84
flat([(-9,-8,-.004),(9,-8,-.004),(9,9,-.004),(-9,9,-.004)],mat('#8C1B38'))
for P in([(-17,17),(17,17)],[(17,17),(17,-17)],[(17,-17),(-17,-17)],[(-17,-17),(-17,17)]):                       # plain sky behind every corner
    _b=flat([(*P[0],-3),(*P[1],-3),(*P[1],60),(*P[0],60)],mat('#4C93E4',0,1.0)); _b.visible_shadow=False
for a,_ in AIR: a.matrix_world=Matrix.Translation((0,0,-30))
# ---------------------------------------------------------------- the slot bank
SX=CN.SX; CY=4.05; GOLD='#F2B437'; COLS=['#1F8A8C','#7A3FA0','#D8433B','#2F6FC0','#1E9A6B']
REEL=[];LEV=[];DOOR=[];LAMP=[]; SYM='7CB7SB7C'
def symbol(k,M,par):
    """flat little pictures that ride on the drum"""
    def P(pts,h,e=.0):
        o=flat([M@Vector((x,-e,z)) for x,z in pts],mat(h),fine=2)
        if par: o.parent=par
    R_=lambda cx,cz,r,n=14:[(cx+r*math.cos(2*math.pi*i/n),cz+r*math.sin(2*math.pi*i/n)) for i in range(n)]
    if k=='7': P([(-.062,.062),(-.062,.030),(.022,.030),(-.032,-.066),(.008,-.066),(.064,.036),(.064,.062)],'#D9262E',.004)
    if k=='C': P(R_(-.030,-.026,.032),'#C41F3A',.004); P(R_(.034,-.034,.032),'#C41F3A',.004); P([(-.030,.0),(.020,.064),(.030,.060),(-.020,.0)],'#2C8A4A',.005); P([(.034,.0),(.020,.064),(.030,.064),(.044,.0)],'#2C8A4A',.005)
    if k=='B':
        for a,b in((-.018,.018),(.030,.050),(-.050,-.030)): P([(-.062,a),(.062,a),(.062,b),(-.062,b)],'#1F1B3A',.004)
    if k=='S': P([(math.sin(i*math.pi/5)*(.066 if i%2==0 else .028),math.cos(i*math.pi/5)*(.066 if i%2==0 else .028)) for i in range(10)],'#F0A21E',.004)
for m,(x,c) in enumerate(zip(SX,COLS)):
    f=CY-.42; PART[0]='slot%d'%m
    box((x,CY,.12),(.92,.90,.24),mat('#7A3328'))
    for sx in(-1,1): box((x+sx*.40,CY,.62),(.10,.84,.78),mat(c)); box((x+sx*.41,CY,1.42),(.08,.84,.68),mat(c))
    box((x,CY+.12,.62),(.72,.60,.78),mat('#1C1630')); box((x,CY,1.04),(.90,.88,.10),mat(GOLD))
    d=bpy.data.objects.new('door%d'%m,None); COLL.objects.link(d); d.location=(x,f,.62); DOOR.append(d)
    box((0,0,0),(.70,.05,.74),mat(c),par=d); box((0,-.03,0),(.50,.03,.52),mat(GOLD),par=d); box((0,-.05,0),(.42,.03,.44),mat('#2B2350'),par=d); ball((0,-.07,0),(.15,.02,.15),mat(GOLD),18,par=d)
    box((x,CY,1.72),(.90,.86,.12),mat(c)); box((x,CY,1.13),(.90,.86,.10),mat(c)); box((x,CY+.25,1.42),(.76,.30,.60),mat('#120E22'))
    for z in(1.185,1.665): tube([(x-.36,f-.02,z),(x+.36,f-.02,z)],[.022,.022],mat(GOLD),8,k=2,up=(0,1,0))
    for sx in(-1,1): tube([(x+sx*.36,f-.02,1.185),(x+sx*.36,f-.02,1.665)],[.022,.022],mat(GOLD),8,k=2,up=(0,1,0))
    for j in(-1,0,1):                                                  # three real drums
        e=bpy.data.objects.new('reel',None); COLL.objects.link(e); e.location=(x+j*.225,f+.235,1.425); o=loft([(0,0,-.10,.235,.235,2),(0,0,.10,.235,.235,2)],mat(WH,0,.55),32,smooth=False); o.data.transform(Matrix.Rotation(math.pi/2,4,'Y')); o.parent=e; REEL.append((m,j,e))
        for i,k in enumerate(SYM): symbol(k,Matrix.Rotation(i*2*math.pi/8,4,'X')@Matrix.Translation((0,-.238,0))@Matrix.Scale(1.25,4),e)
    loft([(x,CY,1.78,.40,.36,3.2),(x,CY,2.10,.40,.36,3.2),(x,CY,2.16,.34,.30,3)],mat('#2B2350'),28); box((x,f+.045,1.94),(.62,.03,.22),mat('#FFE08A',0,1.3))
    for q in(-1,0,1): symbol('7',Matrix.Translation((x+q*.18,f+.024,1.94))@Matrix.Scale(1.25,4),None)
    l=mat('#FF5A4%d'%m,0,1.2+m*.001); LAMP.append((m,ball((x,CY,2.27),(.13,.13,.15),l,18),l)); loft([(x,CY,2.14,.17,.17,2),(x,CY,2.20,.17,.17,2)],mat(GOLD),18)
    for q in range(6):                                                 # marquee bulbs
        for z in(1.80,2.09): ball((x-.30+q*.12,f+.02,z),.022,mat('#FFE7A%d'%(q%2),0,1.6),8,fine=2)
    p=bpy.data.objects.new('lev',None); COLL.objects.link(p); p.location=(x+.50,CY-.30,.80); LEV.append(p); loft([(x+.47,CY-.30,.72,.06,.10,2.2),(x+.47,CY-.30,.88,.06,.10,2.2)],mat(GOLD),16)
    tube([(0,0,0),(0,0,.27),(0,0,.50)],[.026,.022],mat('#E9EDF2'),10,par=p,up=(0,1,0)); ball((0,0,.55),.062,mat('#E4312F'),18,par=p)
PART[0]='set'
LP=np.array([SX[2]+.50,CY-.30,.80]); L0,L1=.55,1.36                       # lever lean (rad from upright toward the player): rest, pulled
knob=lambda a:LP+np.array([0,-math.sin(a),math.cos(a)])*.55
light('AREA',(0,1.0,4.6),(0,3.8,1.2),420,(1,.82,.55),3.); light('AREA',(0,-3.2,4.6),(0,0,.6),420,(1,.76,.55),4.)
# ---------------------------------------------------------------- coins: eight golds so the brush keeps their edges
CP,CQ,CB=CN.simulate(); NC=CP.shape[1]; CG=['#F9C63C','#EFA92B','#FFD95E','#D98A22','#F4B632','#E79A28','#FFE07A','#C97A1E']; K_=11; rc=.112; COIN=[]
_a=np.arange(K_)*2*math.pi/K_; _ring=np.stack([np.cos(_a),np.sin(_a)],1)*rc
for g_ in range(8):
    n=len(range(g_,NC,8)); F=[]
    for i in range(n):
        o=i*2*K_; F.append(tuple(o+q for q in range(K_))[::-1]); F.append(tuple(o+K_+q for q in range(K_))); F+=[(o+q,o+(q+1)%K_,o+K_+(q+1)%K_,o+K_+q) for q in range(K_)]
    me=bpy.data.meshes.new('coins'); me.from_pydata([(0,0,-9)]*(n*2*K_),[],F); o=bpy.data.objects.new('coins',me); COLL.objects.link(o); me.materials.append(mat(CG[g_])); IDN[0]+=1; o.pass_index=IDN[0]; o['fine']=1; o['part']='coin'; COIN.append(o)
def coins(t):
    for o in COIN: o.hide_render=t<0
    if t<0: return
    f=np.clip(t*CN.HZC,0,len(CP)-1.001); i=int(f); w=f-i
    p=CP[i]*(1-w)+CP[i+1]*w; p=np.where((CP[i][:,2:]<-1),CP[i+1],p); n=CQ[i]*(1-w)+CQ[i+1]*w; n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; r=np.where(abs(n[:,2:])<.9,[[0,0,1.]],[[1.,0,0]]); u=np.cross(r,n); u/=np.linalg.norm(u,axis=1,keepdims=True); v=np.cross(n,u)
    ring=u[:,None]*_ring[None,:,:1]+v[:,None]*_ring[None,:,1:]; V=np.concatenate([p[:,None]+ring-n[:,None]*.020,p[:,None]+ring+n[:,None]*.020],1)
    for g_,o in enumerate(COIN): o.data.vertices.foreach_set('co',V[g_::8].reshape(-1).astype(np.float32)); o.data.update()
HGT={}
def floor_h(x,y,t):
    f=int(np.clip(t*CN.HZC,0,len(CP)-1))
    if f not in HGT:
        from scipy.ndimage import gaussian_filter as GF,percentile_filter as PF
        p=CP[f]; p=p[p[:,2]>0]; H=np.zeros((46,48)); c=np.zeros((46,48))
        if len(p): i=np.clip(((p[:,0]+4.6)/.2).astype(int),0,45); j=np.clip(((p[:,1]+5)/.2).astype(int),0,47); np.maximum.at(H,(i,j),np.where(p[:,2]<1.5,p[:,2],0)); np.add.at(c,(i,j),1); H=np.where(c>1,H,0)
        HGT[f]=GF(PF(H,35,3),1.)
    return float(HGT[f][int(np.clip((x+4.6)/.2,0,45)),int(np.clip((y+5)/.2,0,47))])
# ---------------------------------------------------------------- the agent: walks, gets caught, tugs, wins, never looks
YA=Rm(z=math.pi/2); BX=.95; AY=2.86
_w=MO.clip('82_09',700,1290); _i=MO.clip('82_09',120,1290,fwd=300); _s=min((MO.dist(_w,i,_i,j),i,j) for i in range(330,480,3) for j in range(0,200,5)); A=MO.smooth(MO.join(_w,_s[1],_i,_s[2],46),2)
_go=560-_s[2]+_s[1]                                                      # where the clip starts walking again
lp=A['pos']; _fx=-lp[:,1]*XS; AX=_fx-_fx[_s[1]+60]+BX
def smp(X,f): f=np.clip(f,0,len(X)-1.01); i=int(f); return X[i]*(1-f+i)+X[i+1]*(f-i)
_q=MO.at(A,_s[1]+160); FT={'L':nz(_q['ftL']),'R':nz(_q['ftR'])}
AG=Guy2('F',('#4A4759','#2C293A','#25223F'))
T0=_s[1]/HZ-1.6; TL_=2.6; TW_=8.4                                          # world zero -> clip second T0; stands from TL_, walks off at TW_
fA=lambda t:(t+T0)*HZ if t<TL_ else ((TL_+T0)*HZ+(t-TL_)/(TW_-TL_)*(_go-(TL_+T0)*HZ) if t<TW_ else _go+(t-TW_)*HZ)
def body(t):
    f=fA(t); r=MO.at(A,f); return r,np.array([smp(AX,f),AY,smp(lp[:,2],f)*ZS])
def _wr(t): r,p=body(t); AG.pose(r,p,yaw=YA,wide=.10,ground=True); return AG.J['wrL']
_t=np.arange(.2,2.4,1/60); _x=np.array([_wr(t)[0] for t in _t]); TS=float(_t[np.nonzero(_x>LP[0]-.10)[0][0]])          # string meets lever
T1,T2=TS+1.55,TS+2.15; TB=T2+1.55; TF=T2+.42                              # small tug, big tug, burst, string comes free
def lever(t):
    a=L0+.10*math.exp(-((t-TS-.12)/.10)**2)+.16*math.exp(-((t-T1)/.09)**2); return a+(L1-L0)*float(sstep(t,T2-.10,T2+.10))*(1-float(sstep(t,TF+.05,TF+.45)))+(.12*math.exp(-(t-TF-.4)*6)*math.sin((t-TF-.4)*22) if t>TF+.4 else 0)
def look(t):
    a=float(sstep(t,TF+.4,TF+.9)); return Rm(z=.72*(1-a)+.16*a,x=.26*(1-a)+.42*a)
def tagrot(t):
    h=float(sstep(t,TS-.05,TS+.04)*(1-sstep(t,TF+.10,TF+.16))); w=.5*math.sin(t*7.)*math.exp(-max(0,t-TF)*.9)*(t>TF)+.22*math.sin(t*6)*(t<TS); d=nz(np.array([w,0,-1.]))
    if h>0: v=knob(lever(t))-AG.J['tag']; d=nz(d*(1-h)+nz(v)*h)
    z=-d; x=np.array([.75,-.65,0]); x=nz(x-(x@z)*z); return np.stack([x,np.cross(z,x),z],1)
def agent(t):
    r,p=body(t); hands={}; tw=lambda c,s:math.exp(-((t-c)/s)**2); hold=float(sstep(t,TS-.10,TS+.06)*(1-sstep(t,TF+.12,TF+.55))); k=float(sstep(t,TS+.25,TS+.75)*(1-sstep(t,TW_-.9,TW_-.3)))
    jerk=tw(TS+.20,.13); r['chest']=r['chest']@Rm(z=.38*jerk+.10*k+.10*tw(T1,.12)-.20*tw(T2,.16),x=-.10*jerk+.16*tw(T2+.02,.17)); r['hips']=r['hips']@Rm(z=.14*jerk); r['head']=tow(r['head'],r['chest']@look(t),k); r['head']=tow(r['head'],r['chest']@Rm(x=.03),.9*float(sstep(t,TW_-.7,TW_-.2)))
    c0=p+YA@r['hips']@np.array([0,0,.15]); Rc=YA@r['chest']; toC=lambda w_:Rc.T@(np.array(w_)-c0)+[0,0,1.08]
    if hold>0: pd=float(np.clip((lever(t)-L0)/(L1-L0),0,1)); hands['L']=(toC(knob(lever(t))+[.13+.05*pd+.02*tw(T1,.1),-.04,-.165+.10*pd]),hold,(.35,.9,-.4))
    pin=float(sstep(t,TF+.35,TF+.95)*(1-sstep(t,TW_-.55,TW_+.1)))           # inspects the tag, deadpan
    if pin>0:
        hands['L']=((.215,-.43,1.36+.012*math.sin(t*5.)),pin,(1.,.3,-.5))
    AG.pose(r,p,yaw=YA,wide=.10 if hold<.5 else .06,hands=hands,ground=True,tag=tagrot(t))
# ---------------------------------------------------------------- six guards
PURP=[('#5B3A86','#3C2560','#3E3A6B'),('#6A3F8E','#432863','#2F2B55'),('#50357C','#352056','#45407A')]; GX=[-2.45,-1.25,-.15,.98,2.80,-3.80]; GD=[.0,1.2,-.1,1.35,.05,1.25]; FC=['C','D','B','E','A','D']
RUN=[loop(MO.clip(n,a,b)) for n,a,b in(('09_01',10,140),('09_05',10,136),('16_45',10,130))]
GS=[1.08,.84,1.0,1.17,.90,1.03]                                         # different sizes, tiny to huge
GU=[Guy2(f,PURP[i%3]) for i,f in enumerate(FC)]; VG=3.5; ARR=1.05            # ARR: where the lead man meets the wave (y)
FR=lambda t:float(CN.front(max(0,t-TB)))
gy=lambda i,t:ARR-GD[i]+VG*(t-(TB+.70))
HIT=[]
for i in range(6):                                                        # solve the moment the wave reaches each runner's shins
    HIT.append(float(next(t for t in np.arange(TB+.2,TB+2,1/240) if gy(i,t)+.10>=FR(t)-.05)))
def run_pose(i,t,rot=0.):
    c=RUN[i%3]; r=cyc(c,t*VG/(c['_v']*XS)+i*.37); r['chest']=r['chest']@Rm(x=.10); r['head']=r['head']@Rm(x=-.12); P=np.array([.9,2.9,0]); return dict(r=r,pos=P+Rm(z=-rot)@(np.array([GX[i]+.06*math.sin(t*2+i),gy(i,t),r['pos'][2]*ZS])-P),yaw=Rm(z=math.pi-rot),wide=.12,ground=True)
SP=[(1.5*math.pi,.9,3.9,-.5),(.5*math.pi,-.5,3.0,.25),(1.5*math.pi,-1.1,4.6,.3),(-.5*math.pi,.7,3.6,.5),(1.5*math.pi,.5,4.2,-.2),(.5*math.pi,1.2,3.4,-.45)]    # flip, twist, launch speed, side drift
def mk(i):
    th=HIT[i]; g=GU[i]; p1=run_pose(i,th); p0=run_pose(i,th-1/60); r0=p1['r']; Y0=p1['yaw']; A_,tw,vz,vx=SP[i]; tw*=.30; vx*=.12; x=p1['pos'].copy(); q0=Y0@r0['hips']; dt=1/240; X=[]; v=np.array([vx*1.6,.9,vz]); land=None; ts=np.arange(th,TB+3.35,dt)
    for t in ts:                                                          # flight, then riding the pile
        h=floor_h(x[0],x[1],t-TB)+.10
        if land is None and v[2]<0 and x[2]<h+.12: land=t
        if land is None: v=v+np.array([0,-3.6,-9.8])*dt; v[1]=max(v[1],-2.6)
        else: fv=(FR(t+.02)-FR(t-.02))/.04; v[1]+=(fv*.92-v[1])*7*dt; v[0]*=1-1.8*dt; v[2]=0; x[2]+=(max(h+.07,.20)-x[2])*min(1,11*dt)
        x=x+v*dt; X.append(x.copy())
    X=np.array(X); TL=land or ts[-1]
    def trunk(t):
        u=(t-th)/(TL-th); p=smp(X,(t-th)/dt); s=min(1,u); a=A_*(s**1.08); w=float(sstep(u,0,.22)); wob=(.13*math.sin((t-TL)*8+i)*math.exp(-(t-TL)*1.1)) if u>1 else 0
        B_=Rm(z=math.pi+tw*s)@Rm(x=a+wob)@Rm(y=.25*math.sin(i*2.1)*s+wob*.8); Hh=tow(q0,B_,w); arch=.34*math.sin(min(1,u)*math.pi)
        return p,Hh,tow(Y0@r0['chest'],Hh@Rm(x=-arch),w),tow(Y0@r0['head'],Hh@Rm(x=-arch*1.6-(.25 if u>1 else 0)),w),u>=1
    return rag(g,p0,p1,Y0,th,TB+3.3,trunk,lambda x_,y_,t:floor_h(x_,y_,t-TB),sweep=(0,-5.5,1.5),seed=i),TL
import pickle,hashlib
_key=hashlib.md5((open(__file__).read().split('# ---- shots')[0]+open(CN.__file__).read()+open(cast.__file__).read()).encode()).hexdigest()[:10]; _pk=f'/tmp/rag_{_key}.pkl'
if os.path.exists(_pk): RG=pickle.load(open(_pk,'rb'))
else:
    RG=[]
    for i in range(6): S,TLi=mk(i); RG.append(([S(t) for t in np.arange(HIT[i],TB+3.28,1/120)],TLi))
    pickle.dump(RG,open(_pk,'wb'))
def size(g,p,k):
    M=Matrix.Translation(p)@Matrix.Scale(k,4)@Matrix.Translation(-Vector(p))
    for o,_,_ in g.O: o.matrix_world=M
def guard(i,t,rot=0.):
    g=GU[i]
    if t<HIT[i]:
        p=run_pose(i,t,rot); vis=p['pos'][1]>-4.62 and p['pos'][0]>-5.9
        for o,_,_ in g.O: o.hide_render=not vis
        if vis: g.pose(**p); size(g,(p['pos'][0],p['pos'][1],0),GS[i])
        return
    for o,_,_ in g.O: o.hide_render=False
    L=RG[i][0]; f=min((t-HIT[i])*120,len(L)-1.01); j=int(f); r=MO.at({k:np.stack([L[j][k],L[j+1][k]]) for k in L[0]},min(f-j,.998)); g.pose(r,r['pos'],yaw=np.eye(3)); w_=float(sstep(t,HIT[i],HIT[i]+.25)); size(g,(r['pos'][0],r['pos'][1],r['pos'][2]*w_),GS[i])
# ---------------------------------------------------------------- machine: reels, lamps, doors
WIN=T2+.08+.62+.52
def machine(t):
    for m,j,e in REEL:
        t0=T2+.08; stop=t0+.62+.26*(j+1); a={-1:4.,0:5.,1:1.}[j]+m
        if m==2 and t>t0: n=8*5; s=min(1,(t-t0)/(stop-t0)); a=a+(n-a)*(1-(1-s)**2.0)+(.16*math.exp(-(t-stop)*13)*math.cos((t-stop)*42) if t>stop else 0)
        elif t>TB-.12 and m!=2: a=0
        e.rotation_euler=(-a*math.pi/4,0,0)
    LEV[2].rotation_euler=(lever(t),0,0)
    for m in(0,1,3,4): LEV[m].rotation_euler=(L0+(.9*math.exp(-(t-TB)*2)*abs(math.sin((t-TB)*8)) if t>TB else 0),0,0)
    for m,o,l in LAMP:
        on=(t>WIN and m==2) or t>TB-.05; e=(5. if math.sin(t*26+m*1.7)>0 else .7) if on else .8; [n for n in l.node_tree.nodes if n.type=='EMISSION'][0].inputs[1].default_value=e; l.diffuse_color=lin_('#FFC04A' if e>2 else '#A8322E')
    for m,d in enumerate(DOOR):
        t0=TB+[.22,.06,0.,.0,.12][m]-.02; x=SX[m]; u=t-t0
        if u<0: s=.012*math.sin(t*90+m)*float(sstep(t,TB-.55,TB)); d.location=(x+s,CY-.42,.62+s*.6); d.rotation_euler=(0,0,0)
        else: T_=min(u,1.6); d.location=(x+(.25 if m>=3 else -.35)*T_*1.6,CY-.42-3.9*T_,max(.1,.62+3.6*T_-4.9*T_*T_)); d.rotation_euler=(-T_*8,T_*2.5,0)
    e,pv=CH[0]; e.matrix_world=Matrix.Translation(pv)@Matrix.Rotation(.04*math.cos(t*2.),4,'Y')
# ---- shots: (seconds on screen, world from, to, speed curve, camera, guards' clock offset)
def mix(a,b,q): return tuple(np.array(a,float)*(1-q)+np.array(b,float)*q)
def bx(t): return body(t)[1][0]
def c1(q,t): h=bx(t); return mix((h+2.15,AY-1.25,1.05),(h+1.75,AY-1.05,1.30),ez(q)),(h-.15,AY+.05,1.28),25,-.02
def c2(q,t): y=gy(0,t+.42); return mix((.55,y+2.0,.42),(-.35,y+1.7,.62),ez(q)),(-.15,y-.6,1.10),21,.06*(1-2*q)
def c3(q,t): k=knob(L0); return mix(tuple(k+[.92,.02,.24]),tuple(k+[.70,.0,.15]),ez(q)),tuple(k+[.04,-.05,-.07]),27,.03
def c4(q,t): return mix((2.45,3.12,1.42),(2.12,3.16,1.56),ez(q)),mix((.55,AY+.0,1.18),(.62,AY+.06,1.33),ez(q)),mix((21,),(23,),ez(q))[0],-.03
def c5(q,t): s=ez(min(1,q/.55)); return mix((SX[2]+.42,2.10,1.12),(SX[2]+.02,2.62,1.44),s),mix((SX[2]+.30,3.6,1.10),(SX[2],3.63,1.44),s),mix((27,),(30,),s)[0]+5*ez(max(0,(q-.75)/.25)),.05*(1-s)
def c6(q,t): return mix((.10,.35,.95),(.35,-1.15,1.75),ez(q)),mix((.62,3.2,1.25),(.55,2.9,1.02),ez(q)),20,-.05+.08*q
def c7(q,t): return mix((4.75,-1.75,.95),(4.05,-3.15,1.50),ez(q)),mix((-.1,.95,1.10),(-.35,-.45,.95),ez(q)),22,.05
def c8(q,t): return mix((-1.0,-3.7,.95),(-.45,-4.45,1.95),ez(q)),mix((-.2,.1,1.25),(-.1,-1.0,.62),ez(q)),20,-.06*(1-q)
def c9(q,t): h=bx(t); return mix((h+1.20,AY+.36,1.62),(h+1.75,AY+.30,1.78),ez(q)),mix((h-.05,AY-.10,1.40),(h-.45,AY-.36,1.12),ez(q)),mix((26,),(21,),ez(q))[0],.03
def c10(q,t): agent(t); w=AG.J['tag']; return mix(tuple(w+[.78,.04,.12]),tuple(w+[.50,.05,.0]),ez(q)),tuple(w+[0,-.02,-.10+.02*q]),32,.04*(1-2*q)
def c11(q,t): return mix((-1.7,-3.95,.98),(-1.2,-4.25,1.55),ez(q)),mix((.75,1.2,1.05),(1.35,1.5,.98),ez(q)),mix((21,),(24,),ez(q))[0],-.03
SH=[(1.10,TS-1.27,TS-.17,None,c1,0.),(1.05,TB-.92,TB+.13,None,c2,.42),(.80,TS-.24,TS+.50,[(0,1.),(.4,.8),(1,1.)],c3,None),(1.45,TS+.82,T2+.02,None,c4,2.5),(1.45,T2-.10,TB+.02,None,c5,None),(1.15,TB-.10,TB+.98,[(0,1.),(.2,1.),(.45,.55),(1,1.)],c6,None),(1.75,TB+.42,TB+1.62,[(0,1.),(.25,.45),(.65,.45),(1,1.2)],c7,0.),(.95,TB+1.15,TB+2.10,None,c8,0.),(2.15,TB+2.05,TB+4.20,None,c9,0.),(1.90,TB+4.20,TB+6.05,None,c10,0.),(2.10,TB+6.05,TB+8.15,None,c11,0.)]
CUT=np.cumsum([0]+[s[0] for s in SH]); END=CUT[-1]; NF=int(round(END*FPS))
def clock(ts):
    k=min(len(SH)-1,int(np.searchsorted(CUT,ts+1e-6)-1)); d,a,b,c=SH[k][:4]; q=np.clip((ts-CUT[k])/d,0,1)
    if c: x=np.linspace(0,1,400); v=np.interp(x,[p[0] for p in c],[p[1] for p in c]); I=np.cumsum(v); I/=I[-1]; w=a+(b-a)*float(np.interp(q,x,I))
    else: w=a+(b-a)*q
    return k,float(q),float(w)
def drift(ts,s): return .010*math.sin(ts*1.9+s*2.1)+.006*math.sin(ts*3.7+s)
def pose_all(ts):
    k,q,w=clock(ts); off=SH[k][5]; agent(w); agent(w); machine(w); coins(w-TB)
    for i in range(6):
        if off is None:
            for o,_,_ in GU[i].O: o.hide_render=True
        else: guard(i,min(w+off,HIT[i]-.01) if k==3 else min(w+off,TB+3.25),.62 if k==3 else 0.)
    l,t,ln,ro=SH[k][4](q,w); cam.lens=ln; sh=.045*math.exp(-max(0,w-TB)*2.6)*(w>TB) if k==5 else 0; setcam(tuple(np.array(l)+[drift(ts,1)+sh*math.sin(ts*91),drift(ts,2),drift(ts,3)+sh*math.sin(ts*77)]),tuple(np.array(t)+[0,drift(ts,4)*.6,drift(ts,5)*.6]),ro+drift(ts,6)*.4); bpy.context.view_layer.update(); return k,q,w
def bvh(G,pred=lambda p:True):
    from mathutils.bvhtree import BVHTree
    V_=[];F_=[]
    for o in G:
        if pred(o['part']) and not o.hide_render: n=len(V_); M=o.matrix_world; V_+=[M@v.co for v in o.data.vertices]; F_+=[[n+i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(V_ or [(0,0,-99),(0,1,-99),(1,0,-99)],F_ or [(0,1,2)])
if __name__=='__main__':
    m=sys.argv[1]; print('snag',round(TS,2),'tugs',round(T1,2),round(T2,2),'burst',round(TB,2),'hits',[round(h-TB,2) for h in HIT],'land',[round(r[1]-TB,2) for r in RG],'frames',NF,'end',END,flush=True)
    if m=='clips':
        A_=[o for o,_,_ in AG.O]
        for q in range(0,NF,int(sys.argv[2])):
            k,_,w=pose_all(q/FPS); G_=[bvh([o for o,_,_ in g.O]) for g in GU]; z=[(i,j,len(G_[i].overlap(G_[j]))) for i in range(6) for j in range(i)]; z=[x for x in z if x[2]]; a=bvh(A_); y=[(i,len(a.overlap(G_[i]))) for i in range(6)]; y=[x for x in y if x[1]]
            if z or y: print('CLIP',q,'shot',k+1,'guards',z,'agent',y,flush=True)
    if m=='rough':
        import time; out=sys.argv[2]; os.makedirs(out,exist_ok=True); r=sc.render; r.engine='BLENDER_WORKBENCH'; r.resolution_x,r.resolution_y=540,960; r.image_settings.file_format='JPEG'; r.image_settings.quality=92; sc.view_settings.view_transform='Standard'
        sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; sh.show_cavity=True; sh.show_shadows=True; sh.shadow_intensity=.3; sc.view_settings.exposure=.9; sc.display.render_aa='5'; t0=time.time()
        for q in (range(NF) if sys.argv[3]=='all' else eval(sys.argv[3])): pose_all(q/FPS); r.filepath=f'{out}/{q:03d}.jpg'; bpy.ops.render.render(write_still=True)
        print('secs',time.time()-t0)
