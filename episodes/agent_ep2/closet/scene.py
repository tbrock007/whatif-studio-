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
exec(compile(cast2.rig(),'rig2','exec')); exec(cast2.PRE+cast2.guy2_src()+cast2.POST); exec(cast2.KIT2); exec(cast2.KIT3); import json
light('POINT',(.05,-.55,2.55),(0,0,0),34,(1,.72,.42)).data.shadow_soft_size=.12; light('AREA',(0,-1.45,.9),(0,.2,1.6),16,(.52,.68,1.),1.1)
BOTTLE[0]=0; DA=Guy2('DV',('#5B3A86','#3C2560','#3E3A6B')); FD=Act(DA,'DV'); attach(DA,glasses(FD),2); GA=Guy2('GY',('#5B3A86','#3C2560','#3E3A6B')); FG=Act(GA,'GY'); attach(GA,collar(open_at=math.pi*1.02,gap=1.75),1)
SW=[ball((0,0,0),1.,mat('#BFE6F5'),10,fine=3) for _ in range(4)]                                         # sweat
RD=bpy.data.objects.new('radio',None); COLL.objects.link(RD); box((0,0,0),(.058,.034,.135),mat('#1F1B30'),fine=2,par=RD); box((0,-.018,-.015),(.042,.004,.055),mat('#4A4660'),fine=3,par=RD); tube([(.018,0,.06),(.018,0,.12),(.018,0,.20)],[.006,.005],mat('#1F1B30'),8,par=RD,fine=2); ball((-.016,-.018,.045),.007,mat('#FF3A2A',0,3.),8,par=RD,fine=3)
CASTN=[('dave',DA),('gary',GA)]
TR=[ball((0,0,0),1.,mat('#BFE6F5',0,.35),10,fine=3) for _ in range(10)]; LV=[o for o in COLL.objects if o.type=='MESH' and o.data.materials and o.data.materials[0].name.startswith('#5A2A1E') and min(v.co.y for v in o.data.vertices)<-1.5]
MO_=json.load(open(cast2.H2+'/mouth.json'))
def say(i,g): _,_,_,tp=plan.VO[i]; return float(np.interp((g-plan.VT(i))*tp*30,np.arange(len(MO_[i])),MO_[i],left=0,right=0))
def lerpx(L,t):                                                        # expression keys: [(time, dict)]
    K=['open','smile','brow','worry','wide','gx','gy','turn','tilt','nod','blink','pinch','lean','side','up']; T=[k[0] for k in L]; r={}
    for k in K: V=[k_[1].get(k,0.) for k_ in L]; i=int(np.clip(np.searchsorted(T,t)-1,0,len(T)-1)); j=min(i+1,len(T)-1); u=0 if i==j else float(np.clip((t-T[i])/(T[j]-T[i]),0,1)); u=u*u*(3-2*u); r[k]=V[i]*(1-u)+V[j]*u
    return r
def D(**k): return k
def body(g,F,t,x,talk,p0,yaw,hands,jaw=1.5,seed=0.):
    r=idle(t+seed); p=np.array([p0[0]+x['side'],p0[1]-x['lean'],r['pos'][2]*ZS]); Y=Rm(z=yaw); sh=talk*.05*math.sin(t*31); r['chest']=r['chest']@Rm(x=.05+.9*x['lean'],y=.4*x['side']); r['head']=tow(r['head'],r['chest']@Rm(x=x['nod']-.7*x['lean']-.10*talk+sh*.5,z=x['turn']+sh,y=x['tilt']),.95)
    F.shape(open=max(x['open'],jaw*talk),smile=x['smile'],brow=x['brow']+.25*talk,worry=x['worry'],wide=x['wide']+.25*talk,gaze=(x['gx'],x['gy']),pinch=x['pinch']); dz=g.pose(r,p,yaw=Y,hands=hands,ground=True); bl=max(x['blink'],tw((t+seed)%2.7,1.3,.055)); F.place(r,Y,dz,blink=bl); return r,Y,dz
def dave(t,x,talk):
    u=x['up']; r,Y,dz=body(DA,FD,t,x,talk,(-.235,.06),.10,{'L':((.255,-.30-.04*u,1.36+.16*u),1.,(1.,.2,-.8)),'R':((.10,-.26,1.30+.10*u),1.,(.35,.5,-1.))}); Rd=Y@r['head']; c,d=palm(DA,'L'); RD.matrix_world=Matrix.Translation(Vector(c+[.0,-.02,dz+.045]))@Matrix.Rotation(.35,4,'Z')@Matrix.Rotation(-.15,4,'X')
    for i,(o,q) in enumerate(zip(SW,((-.078,-.098,1.862),(.072,-.105,1.872),(.094,-.070,1.800),(-.098,-.060,1.790)))): sl=((t*.35+i*.27)%1.)*.05; o.matrix_world=Matrix.Translation(FD.at((q[0],q[1],q[2]-sl),Rd,dz))@Matrix(Rd.tolist()).to_4x4()@Matrix.Diagonal((.0065,.0055,.0105+.002*(i%2),1))
    return Rd,dz
def gary(t,x,talk): body(GA,FG,t,x,talk,(.255,.24),-.12,{'L':((.155,-.33,1.18),1.,(1.,.2,-.8)),'R':((.13,-.34,1.12),1.,(.5,.4,-1.))},jaw=1.15,seed=2.)
PANIC=D(smile=-.6,brow=1.0,worry=1.25,wide=1.1,gx=.8,turn=.34,tilt=-.10,nod=-.12); DOPE=D(smile=.45,brow=.6,worry=.8,wide=.2,gx=-.8,turn=-.22,tilt=.14,nod=-.04)
def V_(b,**k): r=dict(b); r.update(k); return r
# (dave keys, gary keys, dave's line, gary's line)
ACT=[([(0,V_(PANIC,wide=.7,gx=-.6,turn=-.10)),(.30,V_(PANIC,wide=.8,lean=.02)),(1.9,V_(PANIC,wide=1.0,lean=.03))],[(0,V_(DOPE,gx=.5,turn=.2)),(.9,V_(DOPE,gx=.4,turn=.1)),(1.5,V_(DOPE,smile=-.2,gx=-.6))],'d1',None),
 ([(0,PANIC),(1.1,PANIC)],[(0,D(smile=-.35,brow=.9,worry=1.2,wide=.5,gx=-.9,turn=-.20,tilt=.08)),(.25,D(smile=-.2,brow=1.,worry=1.2,wide=.4,gx=.9,gy=.3,turn=.12,tilt=.12)),(.85,D(smile=.1,brow=1.,worry=1.2,wide=.4,gx=.9,turn=.14,tilt=.12)),(1.1,D(smile=.7,pinch=0,brow=1.1,worry=1.1,wide=.5,gx=-.9,turn=-.10,tilt=.16))],None,'g1'),
 ([(0,V_(PANIC,wide=1.4,open=.1)),(.10,V_(PANIC,wide=1.8,open=1.5,up=.6)),(1.35,V_(PANIC,wide=1.9,open=1.5,up=1.,tilt=.06)),(1.5,V_(PANIC,wide=1.6,open=.5,up=1.))],[(0,DOPE),(.15,D(smile=-.7,brow=1.2,worry=1.,wide=1.,blink=.5,gx=-.9,turn=-.3,tilt=.3)),(1.5,D(smile=-.7,brow=1.2,worry=1.,wide=1.,blink=.6,gx=-.9,turn=-.3,tilt=.34))],'d2',None),
 ([(0,D(smile=-.2,brow=.8,worry=1.2,wide=1.1,lean=.10,gx=.1)),(.9,D(smile=.5,brow=1.0,worry=1.2,wide=.8,lean=.12,gx=.0,nod=.04)),(1.5,D(smile=1.2,brow=.9,worry=1.1,wide=.6,lean=.12,blink=0)),(2.3,D(smile=1.3,brow=1.,worry=1.1,wide=.9,lean=.12))],[(0,V_(DOPE,gx=-.3,turn=-.05)),(1.2,V_(DOPE,smile=1.1,brow=1.,gx=0,turn=.0)),(2.3,V_(DOPE,smile=1.2,gx=0,turn=.0))],'d3',None),
 ([(0,D(smile=1.0,brow=.8,worry=1.,wide=.7,lean=.03)),(.45,D(smile=-.2,brow=.7,worry=1.1,wide=1.1,lean=.03)),(1.0,D(smile=-.8,brow=1.1,worry=1.3,wide=1.5,gx=.6,turn=.02)),(1.25,V_(PANIC,open=1.2,wide=1.9,up=.8,turn=-.12,gx=.5)),(2.4,V_(PANIC,open=1.0,wide=1.9,up=1.,turn=-.16,gx=.5)),(2.5,V_(PANIC,open=.6,wide=1.8,up=1.,turn=-.16,gx=.5))],[(0,V_(DOPE,smile=1.1,gx=0,turn=0)),(1.2,V_(DOPE,smile=.9,gx=-.8,turn=-.2)),(2.5,V_(DOPE,smile=.6,brow=1.1,wide=.6))],'d4',None),
 ([(0,V_(PANIC,wide=1.4,gx=0,turn=.05,up=1.)),(1.4,V_(PANIC,wide=1.8,gx=0,turn=.0,up=1.4,open=.5))],[(0,V_(DOPE,smile=.2,wide=.8,gx=0,turn=0)),(.8,V_(DOPE,smile=1.0,wide=1.,gx=0,turn=.05)),(1.4,V_(DOPE,smile=1.1,wide=1.,gx=-.6))],'d5',None),
 ([(0,D(smile=-.6,brow=-.7,worry=-1.2,wide=1.2,open=.4,lean=.05)),(1.15,D(smile=-.9,brow=-.9,worry=-1.3,wide=1.4,open=.6,turn=.10,lean=.05)),(1.35,D(smile=-.7,brow=-.6,worry=-1.,wide=.9,turn=.3,gx=.6)),(1.75,D(smile=-.9,brow=-1.,worry=-1.2,wide=.2,turn=.48,gx=.9)),(2.,D(smile=-.9,brow=-1.,worry=-1.2,wide=.1,turn=.5,gx=.9,blink=.35))],[(0,V_(DOPE,gx=0,turn=0,smile=.1)),(1.1,V_(DOPE,smile=.4,brow=1.,gx=0,gy=.5,turn=.1)),(1.3,V_(DOPE,smile=.7,brow=1.2,wide=.7,gx=-.9,turn=-.2)),(2.,V_(DOPE,smile=.8,brow=1.3,wide=.8,gx=-.9,turn=-.24))],'d6','g2'),
 ([(0,D(smile=-.3,brow=1.1,worry=.8,wide=1.5,open=.25,lean=.12)),(1.2,D(smile=-.1,brow=1.3,worry=.9,wide=1.7,open=.3,lean=.14,turn=.05)),(2.1,D(smile=-.1,brow=1.4,worry=.9,wide=1.9,open=.45,lean=.14))],[(0,V_(DOPE,smile=.2,open=.3,wide=1.2,brow=1.2,gx=0,turn=.0)),(2.1,V_(DOPE,smile=.3,open=.45,wide=1.4,brow=1.3,gx=0,turn=.0))],'d7',None),
 ([(0,D(smile=-.2,brow=1.,worry=1.2,wide=1.2,open=.2)),(.9,D(smile=-.7,brow=1.1,worry=1.4,wide=.8,nod=.05)),(2.3,D(smile=-1.2,brow=1.1,worry=1.5,wide=.3,tilt=-.16,nod=-.1,blink=.35)),(3.6,D(smile=-1.3,brow=1.,worry=1.5,wide=.2,tilt=-.30,turn=.20,side=.05,nod=.10,blink=.5)),(5.,D(smile=-1.4,brow=1.,worry=1.5,wide=.1,tilt=-.42,turn=.25,side=.07,nod=.16,blink=.7))],[(0,V_(DOPE,smile=0.,wide=1.,open=.2,gx=0,turn=0)),(1.6,V_(DOPE,smile=.9,wide=.6,gx=0,turn=0)),(3.2,V_(DOPE,smile=.6,worry=1.2,brow=1.,gx=-.9,turn=-.25,tilt=.2)),(5.,V_(DOPE,smile=.8,worry=1.2,brow=1.,gx=-.9,gy=-.4,turn=-.28,tilt=.26))],'d8',None),
 ([(0,D(smile=1.,brow=.5,worry=.9,wide=.3)),(.22,D(smile=.6,brow=.7,worry=1.,wide=1.2)),(.55,D(smile=-.2,brow=1.2,worry=1.2,wide=1.8)),(1.2,D(smile=-.6,brow=1.3,worry=1.3,wide=2.1,pinch=.6))],[(0,V_(DOPE,smile=1.2,gx=-.5,turn=-.1)),(1.2,V_(DOPE,smile=1.2,gx=-.5,turn=-.1))],'d9',None)]
def act(k,q,w):
    g=gtime('closet',k,q); da,ga,ld,lg=ACT[k]; Rd,dz=dave(g,lerpx(da,w),say(ld,g) if ld else 0.); gary(g,lerpx(ga,w),say(lg,g) if lg else 0.)
    ez_=FD.at(FD.e[0],Rd,dz); cp=SH[k][4](q,w)[0]; f_=(-1.60-cp[1])/(ez_[1]-cp[1]); zc=cp[2]+f_*(ez_[2]-.022-cp[2]); off=(zc-.046-.10)%.092
    for o in LV: zz=sum(v.co.z for v in o.data.vertices)/len(o.data.vertices)+off if o.data.vertices else 0; o.location.z=off; zw=zz+(o.matrix_basis.translation.z-off); o.hide_render=k not in(3,7) or bool(abs(zw-(zc-.046))<.02)
    for i,o in enumerate(TR):
        if k!=8: o.matrix_world=Matrix.Translation((0,0,-20)); continue
        s=i%2; u=((g*.9+i*.19)%1.); e=FD.e[s]; sg=np.sign(e[0]); on=w>1.0+.15*i; p=(e[0]+sg*(.002+.010*u),e[1]-.012+.004*u,e[2]-.018-.060*u); o.matrix_world=(Matrix.Translation(FD.at(p,Rd,dz))@Matrix(Rd.tolist()).to_4x4()@Matrix.Diagonal((.0062,.005,.0125,1))) if on else Matrix.Translation((0,0,-20))
def shk(t,a): return np.array([math.sin(t*47),0,math.sin(t*61+1)])*a
def c1(q,t): return mix((.02,-1.10,2.02),(.05,-.92,1.98),ez(q)),(.01,.16,1.60),24,.04
def c2(q,t): return mix((.10,-.62,1.90),(.14,-.50,1.86),ez(q)),mix((.26,.20,1.655),(.255,.20,1.68),q),mix((30,),(33,),q)[0],-.03
def c3(q,t): z=ez(min(1,q/.18)); return tuple(np.array(mix((-.04,-.95,1.72),(-.15,-.56,1.66),z))+shk(t,.006)),mix((-.05,.06,1.66),(-.21,.04,1.70),z),mix((26,),(31,),z)[0],.10*z
def c4(q,t): return mix((.06,-2.55,1.64),(.0,-2.40,1.66),ez(q)),mix((.0,.05,1.655),(-.05,.05,1.655),ez(q)),mix((58,),(66,),ez(q))[0],0.
def c5(q,t): z=ez(np.clip((t-1.0)/.22,0,1)); return tuple(np.array(mix((-.55,-.80,1.80),(-.36,-.55,1.70),z))+shk(t,.006*z)),mix((-.05,.10,1.66),(-.19,.05,1.69),z),mix((26,),(29,),z)[0],-.08*z
def c6(q,t): return tuple(np.array(mix((.02,-.86,1.40),(-.02,-.72,1.44),ez(q)))+shk(t,.005)),(.0,.12,1.68),25,-.05
def c7(q,t): z=ez(np.clip((t-1.08)/.20,0,1)); return mix((-.18,-.68,1.74),(.12,-.72,1.80),z),mix((-.21,.05,1.68),(.06,.14,1.66),z),mix((30,),(28,),z)[0],.03
def c8(q,t): return mix((-.04,-2.55,1.65),(.0,-2.40,1.66),ez(q)),(.0,.05,1.655),mix((56,),(64,),ez(q))[0],0.
def c9(q,t): return mix((.05,-1.02,1.86),(-.06,-.66,1.76),ez(q)),mix((.01,.14,1.62),(-.10,.08,1.655),ez(q)),mix((25,),(28,),ez(q))[0],.05*(1-q)
def c10(q,t): return mix((-.16,-.80,1.68),(-.19,-.47,1.69),ez(q)),(-.215,.04,1.69),mix((29,),(33,),ez(q))[0],0.
D_=plan.DUR('closet'); SH=[(d,0,d,None,c,e) for d,c,e in zip(D_,(c1,c2,c3,c4,c5,c6,c7,c8,c9,c10),(1.25,.85,.7,2.3,.8,1.,.85,2.2,1.05,.7))]
SPOTE=0; SPOTC=(1,1,1); KEYK=.42
exec(cast2.cast.TAIL); print('frames',NF)
