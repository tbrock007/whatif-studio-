"""gag2.py : poker chip gag v2. Real motion capture, loose-limb simulation, nine moving camera setups, 24 fps
gag2.py rough out frames | clips | info"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../agent_gag1'))
from rig import *; import motion as MO
FPS=24; HZ=MO.HZ; YW=-math.pi/2; YR=Rm(z=YW); LN=-.50
nz=lambda v:v/np.linalg.norm(v)
class Guy2(Guy):
    LEGS={s:(np.array([x*.092,0,.93]),np.array([x*.117,-.015,.53]),np.array([x*.145,.01,.09])) for s,x in(('L',1),('R',-1))}
    def pose(s,r,pos,wide=.0,hands={},yaw=YR,ground=None,clampz=None,tag=None):
        """r: rotations + limb directions in character space; pos: hip centre in the world; hands: {side:(target in chest space, weight, elbow hint)}"""
        T=lambda R,rest,at:np.block([[R,(at-R@rest)[:,None]],[np.zeros((1,3)),np.ones((1,1))]]); ap=lambda G,p:G[:3,:3]@p+G[:3,3]; G={}
        Rh,Rc,Rd=yaw@r['hips'],yaw@r['chest'],yaw@r['head']; G['pelvis']=T(Rh,np.array([0,0,.93]),np.array(pos,float)); c0=np.array([0,0,1.08]); G['chest']=T(Rc,c0,ap(G['pelvis'],c0)); n0=np.array([0,.01,1.615]); G['head']=T(Rd,n0,ap(G['chest'],n0)); s.J={}
        for sd,x in(('L',1),('R',-1)):
            n=str(x); h,k,a=s.LEGS[sd]; dt,ds,df=[yaw@r[q+sd] for q in('th','sh','ft')]; R1=al(Rh@nz(k-h),dt)@Rh; G['th'+n]=T(R1,h,ap(G['pelvis'],h)); R2=al(R1@nz(a-k),ds)@R1; G['sh'+n]=T(R2,k,ap(G['th'+n],k)); R3=al(R2@FT[sd],df)@R2; G['ft'+n]=T(R3,a,ap(G['sh'+n],a)); s.J['an'+sd]=ap(G['sh'+n],a); s.J['toe'+sd]=ap(G['ft'+n],np.array([x*.18,-.20,.02]))
            g=np.array([x,1,1]); S,E,Wr=s.S*g,s.E*g,s.W*g; du,dfa=yaw@r['ua'+sd],yaw@r['fa'+sd]
            if wide: du=nz(du+Rc@np.array([x*wide,0,0])); dfa=nz(dfa+Rc@np.array([x*wide*.5,0,0]))
            if sd in hands and hands[sd][1]>0:
                q,w,po=hands[sd]; a_,b_=np.linalg.norm(E-S),np.linalg.norm(Wr-E); d=np.array(q)*g-S; D=min(np.linalg.norm(d),(a_+b_)*.99); d=nz(d); p=np.array(po)*g; p=nz(p-(p@d)*d); ca=np.clip((a_*a_+D*D-b_*b_)/(2*a_*D),-1,1); e=d*a_*ca+p*a_*np.sqrt(1-ca*ca); u2,f2=Rc@nz(e),Rc@nz(d*D-e); du=nz(du*(1-w)+u2*w); dfa=nz(dfa*(1-w)+f2*w)
            R1=al(Rc@nz(E-S),du)@Rc; G['ua'+n]=T(R1,S,ap(G['chest'],S)); R2=al(R1@nz(Wr-E),dfa)@R1; G['fa'+n]=T(R2,E,ap(G['ua'+n],E)); s.J['wr'+sd]=ap(G['fa'+n],Wr); s.J['el'+sd]=ap(G['fa'+n],E); s.J['shd'+sd]=ap(G['ua'+n],S); s.J['hp'+sd]=ap(G['th'+n],h); s.J['kn'+sd]=ap(G['sh'+n],k)
        q=np.array(TAGP); w_=ap(G['fa1'],q); s.J['tag']=w_; s.J['head']=ap(G['head'],np.array([0,-.05,1.80])); G['tag']=T(tag if tag is not None else yaw,q,w_)
        M=np.stack([G[b] for b in s.B]); out=[np.einsum('vb,bij,vj->vi',w,M[:,:3,:],np.c_[c,np.ones(len(c))],optimize=True) for o,c,w in s.O]
        lo=min(v[:,2].min() for (o,_,_),v in zip(s.O,out) if o['part']!='tag'); dz=-lo if ground and lo<.5 else max(0,-lo) if clampz is None else 0
        for (o,c,w),v in zip(s.O,out):
            v=v+[0,0,dz]
            if clampz is not None: v[:,2]=np.maximum(v[:,2],clampz)
            o.data.vertices.foreach_set('co',v.astype(np.float32).ravel()); o.data.update()
        return dz
A,EV=MO.agent(); A=MO.smooth(A,2); V=MO.smooth(MO.villain(1.75),3)
_i={k:MO.at(A,EV['stand']+160)[k] for k in('ftL','ftR')}; FT={'L':nz(_i['ftL']*[1,1,1]),'R':nz(_i['ftR'])}
AG=Guy2('F',('#4A4759','#2C293A','#25223F')); BD=Guy2('G',('#5B3A86','#3C2560','#3E3A6B')); wrap_wall(); _bk=flat([(3,19,-3),(19,3,-3),(19,3,14),(3,19,14)],mat('#4C93E4',0,1.0)); _bk.visible_shadow=False
CHIP=disc((0,0,0),.085,.030,mat('#F6B93B')); CH2=disc((0,0,.0),.055,.034,mat('#D93B36'))
ZS,XS=.918,.84
# ---- where he is: the whole body skids forward while his front foot rides the chip
f_=np.arange(EV['n']); K0,K1=EV['slip']-10,EV['slip']+18; SK=.42*sstep(f_,K0,K1+6); AP=np.zeros((EV['n'],3)); lp=A['pos'].copy(); lp[:,0]-=np.interp(f_,[0,EV['slip'],EV['stand'],EV['n']],[lp[0,0],lp[EV['slip'],0],lp[EV['stand'],0],lp[-1,0]]); AP[:,0]=(lp[:,1]-lp[EV['slip'],1])*XS-SK; AP[:,1]=LN-lp[:,0]*XS; AP[:,2]=lp[:,2]*ZS
AP[:,0]+=.20-AP[EV['slip'],0]+.26*sstep(f_,EV['slip']+40,EV['inv']+12)
fr=lambda t:np.clip(t*HZ,0,EV['n']-1.01)
def lin(X,f): i=int(f); return X[i]*(1-f+i)+X[min(i+1,len(X)-1)]*(f-i)
T_ST,T_CHIP,T_OFF=EV['stand']/HZ,K0/HZ,(K1+2)/HZ; T_LAND=(EV['land']-6)/HZ; TF=T_LAND+1.05                       # TF: hands reach the lapels
class Tag:                                                             # the shop tag hangs and swings on its own
    def __init__(s): s.t=None
def tagrot(p,face): d=nz(p); z=-d; x=np.array(face,float); x=nz(x-(x@z)*z); return np.stack([x,np.cross(z,x),z],1)
def agent(t):
    f=fr(t); r=MO.at(A,f); hands={}; wd=.20
    u=t-TF; up=float(sstep(u,-.45,.0)*(1-sstep(u,1.25,1.80)))
    if up>0:
        tug=lambda c:float(np.exp(-((u-c)/.075)**2)); dip=.055*tug(.30)+.055*tug(.66); lag=.020*tug(.40)+.02*tug(.76)
        for sd,o in(('L',0),('R',.05)): w=float(sstep(u,-.45+o,.02+o)*(1-sstep(u,1.25+o*2,1.85+o))); hands[sd]=((.120+.05*(1-w),-.310-.05*math.sin(w*math.pi),1.315-dip+lag),w,(1.,.35,-.55))
        c=Rm(x=-.05*up+.06*(tug(.30)+tug(.66))); r['chest']=r['chest']@c; r['head']=r['head']@Rm(x=.10*tug(.34)+.10*tug(.70)-.03*up,z=.05*math.sin(u*2.3)*up)
    if t>T_LAND+.5: k=float(sstep(t,T_LAND+.5,T_LAND+1.)); r['head']=r['head']@Rm(x=.10*k)
    if 'TH' in globals():                                              # legs snap straight into the kick
        k=.95*math.exp(-((t-TH-.005)/(.075 if t<TH else .05))**2)
        for sd in 'LR': r['sh'+sd]=nz(r['sh'+sd]*(1-k)+r['th'+sd]*k); r['th'+sd]=nz(r['th'+sd]+np.array([0,.0,.0])*k)
    if t>T_LAND+.35:                                                   # eyes front
        k=float(sstep(t,T_LAND+.35,T_LAND+.9))*.85; r['head']=r['head']@MO.Ro.from_rotvec(MO.Ro.from_matrix(r['head'].T@Rm(x=.04)).as_rotvec()*k).as_matrix(); r['chest']=r['chest']@MO.Ro.from_rotvec(MO.Ro.from_matrix(r['chest'].T@Rm()).as_rotvec()*k*.6).as_matrix()
    g=(t<T_OFF-.02 or t>T_LAND)
    return AG.pose(r,lin(AP,f),wide=wd,hands=hands,ground=g,tag=TAGR(t))
_TR=None
def TAGR(t):
    if _TR is None: return YR
    i=np.clip(t*240,0,len(_TR)-1.01); return tagrot(lin(_TR,i),FACE_TAG)
FACE_TAG=(0,-1,0)
# ---- villain: real cartoon sneak, then limbs go loose
def shoe(t): agent(t); return (AG.J['toeL']+AG.J['toeR'])/2
def reach(t): r=MO.at(A,fr(t)); d=YR@nz(r['thL']+r['thR']); return lin(AP,fr(t))+d*.93
_ts=np.arange(EV['inv']/HZ-.16,T_LAND,1/240); _sh=np.array([reach(t) for t in _ts]); _pk=int(np.argmax(_sh[:,2])); _k=_pk+int(np.argmin(abs(_sh[_pk:,2]-1.52))); TH=float(_ts[_k]); HX=shoe(TH)
GAP=.95; VX=HX[0]+GAP; WX,WY=1.55,1.22; TL=TH+.66
def vil_pre(t):
    q=float(sstep(t,T_CHIP+.05,T_CHIP+.42)); f=(t-.2)*HZ if t<T_CHIP else (T_CHIP-.2+(t-T_CHIP)*(1-.8*min(1,(t-T_CHIP)/.6)))*HZ; r=MO.at(V,max(0,f%(len(V['pos'])-2))); sp=1.02
    L0,L1=TH-.30,TH-.005; swing=float(sstep(t,L0,L1)); x=VX+max(0,(T_CHIP+.05-t))*sp+.92*(1-swing)+.12*(1-float(sstep(t,T_CHIP-.3,T_CHIP+.15))); wind=float(sstep(t,T_CHIP-1.0,T_CHIP-.1)); y=LN-.55*(1-float(sstep(t,T_CHIP-.4,T_CHIP+.2)))
    r['head']=r['head']@Rm(x=-.42-.25*q); r['chest']=r['chest']@Rm(x=.10-.62*q+.42*swing); r['hips']=r['hips']@Rm(x=-.10*q+.08*swing)
    b=.02*math.sin(t*9); return r,(x,y,r['pos'][2]*ZS*.97),{'L':((.33,-.16+.16*wind+.05*q-.38*swing,1.76+.14*wind+b-.10*swing),1.,(1,.35,.1)),'R':((.36,-.34-.06*q,1.24+.10*q),.75,(1,.4,-.4))}
def baddie(t):
    if t<TH: r,p,h=vil_pre(t); BD.pose(r,p,wide=.10,hands=h,ground=True); return
    r,p=SIM(t); BD.pose(r,p,yaw=np.eye(3),clampz=.815 if t>TL-.12 else None)
def trunk(t):
    r0,p0,_=vil_pre(TH); u=(t-TH)/(TL-TH)
    if u<1: s=u; e_=1-(1-s)**2.1; x=np.array([p0[0]+(WX-p0[0])*e_,p0[1]+(WY-p0[1])*e_,p0[2]+(1.43-p0[2])*s+4*1.02*s*(1-s)]); an=2.62*(s**1.2); tw=.9*s+.55*math.sin(s*math.pi)
    else: v=t-TL; x=np.array([WX,WY,1.43-.05*math.exp(-v*7)*math.sin(v*24+.6)]); an=2.62+.12*math.exp(-v*6)*math.sin(v*22); tw=.9+.10*math.exp(-v*5)*math.sin(v*17)
    B_=Rm(z=YW+tw)@Rm(x=-an); bend=(.35*math.sin(min(1,u)*math.pi)+(0 if u<1 else .16*math.exp(-(t-TL)*5)*math.sin((t-TL)*19))); w=float(sstep(u,0,.25)); q0=YR@r0['hips']; from_=lambda a,b,w:a@np.array(Matrix(((a.T@b).tolist())).to_quaternion().slerp(Matrix(((a.T@b).tolist())).to_quaternion(),1).to_matrix()) if w>=1 else a@MO.Ro.from_rotvec(MO.Ro.from_matrix(a.T@b).as_rotvec()*w).as_matrix()
    lean=Rm(z=YW)@Rm(x=-.45); Hh=from_(q0,B_@Rm(x=.52*math.exp(-3*max(0,u))*0),w); v_=t-TH; sn=(1-math.exp(-v_*60))*math.exp(-v_*3.2); return x,Hh,from_(YR@r0['chest'],Hh@Rm(x=-bend),w)@Rm(x=-.38*sn),from_(YR@r0['head'],Hh@Rm(x=-bend*1.7),w)@Rm(x=-1.05*sn,z=.35*sn)
def simulate():
    dt=1/480; N=int((9.6-TH)/dt); agent(TH); BD.pose(*[vil_pre(TH)[i] for i in(0,1)],wide=.10,hands=vil_pre(TH)[2],ground=True); J0={k:v.copy() for k,v in BD.J.items()}; BD.pose(*[vil_pre(TH-.02)[i] for i in(0,1)],wide=.10,hands=vil_pre(TH-.02)[2],ground=True)
    L=[]; P={}
    for s in 'LR': P[s]={k:J0[k+s].copy() for k in('el','wr','kn','an','toe')}
    Q={s:{k:v-0*v for k,v in P[s].items()} for s in P}; Q={s:{k:P[s][k]-np.array([2.6,.9,2.6] if k in('kn','an','toe') else [1.,.3,3.])*dt for k in P[s]} for s in P}
    for i in range(N):
        t=TH+i*dt; x,Rh,Rc,Rd=trunk(t); landed=t>TL; pc=x+Rh@(np.array([0,0,1.08])-[0,0,.93]); rec={}
        for s,sg in(('L',1),('R',-1)):
            sh=pc+Rc@(BD.S*[sg,1,1]-[0,0,1.08]); hp=x+Rh@(Guy2.LEGS[s][0]-[0,0,.93]); p=P[s]; q=Q[s]
            # relaxed targets: splayed in the air, legs up and lazily bent once he is planted in the wheel
            if landed: v=t-TL; kick=.55*math.exp(-max(0,(t-TW))*4)*math.sin(max(0,t-TW)*26)*(t>TW); th=nz(Rh@np.array([sg*.30,-.30-.12*sg,-1.])); sn=nz(Rh@np.array([sg*.05,.75+.25*sg+kick*sg,-1.])); kt=(95,95); dm=9.
            else: lo_=float(sstep((t-TH)/(TL-TH),.12,.55)); th=nz(Rh@np.array([sg*.35,(-.42+.30*sg*math.sin(t*17))*lo_+.25*(1-lo_),-1.])); sn=nz(Rh@np.array([sg*.1,.55-.4*sg*math.sin(t*17+1),-1.])); kt=(38,22); dm=1.6
            tg=dict(kn=hp+th*.401,el=sh+nz(Rc@np.array([sg*(1.5 if not landed else .9),-.1 if not landed else -.2,.45 if not landed else .02]))*.29); tg['an']=p['kn']+sn*.4415; tg['wr']=p['el']+nz(Rc@np.array([sg*.9,-.25,.9] if not landed else [sg*.7,-.7,.0]))*.29; tg['toe']=p['an']+nz(Rh@np.array([sg*.1,-1.,-.35]))*.23
            for k in p:
                a=(tg[k]-p[k])*(kt[0] if k in('kn','el') else kt[1] if k!='toe' else 120)*(1. if not landed else 2.2)+np.array([0,0,-9.8*(.35 if landed else .75)]); vel=(p[k]-q[k])/dt; n=p[k]+(vel*(1-dm*dt)+a*dt)*dt; q[k]=p[k]; p[k]=n
            if t>TL-.03:
                for k in('el','wr'): p[k][2]=max(p[k][2],.955 if k=='el' else .945)
            for _ in range(5):
                for a,b,l in(('sh','el',.292),('el','wr',.286),('hp','kn',.401),('kn','an',.4415),('an','toe',.24)):
                    A_=sh if a=='sh' else hp if a=='hp' else p[a]; d=p[b]-A_; c=d*(1-l/np.linalg.norm(d))
                    if a in('sh','hp'): p[b]=p[b]-c
                    else: p[a]=A_+c*.4; p[b]=p[b]-c*.6
                lat=Rh@np.array([1.,0,0]); 
                for pt,wt in(('wr',1.),('el',.8)):                                           # arms stay outside the body and the thigh
                    for a_,b_,R_0 in((x,pc+Rc@np.array([0,0,.62]),.27),(hp,p['kn'],.19),(p['kn'],p['an'],.16)):
                        for at_ in((p[pt],) if pt=='el' else (p[pt],p['wr']+nz(p['wr']-p['el'])*.13)):
                            ab=b_-a_; h_=np.clip((at_-a_)@ab/(ab@ab),0,1); d_=at_-(a_+ab*h_); l_=np.linalg.norm(d_)
                            if l_<R_0: p[pt]=p[pt]+(d_/max(l_,1e-6)*(R_0-l_)+Rc@np.array([sg*.004,0,0]))*wt
                bk=nz(np.cross(lat,nz(p['kn']-hp))); f0=(p['an']-p['kn'])@bk          # knees only bend one way
                if f0<.03: p['an']=p['an']+bk*(.03-f0)
            rec.update({'th'+s:nz(p['kn']-hp),'sh'+s:nz(p['an']-p['kn']),'ft'+s:nz(p['toe']-p['an']),'ua'+s:nz(p['el']-sh),'fa'+s:nz(p['wr']-p['el'])})
        if i%4==0: rec.update(hips=Rh,chest=Rc,head=Rd,pos=x); L.append(rec)
    return {k:np.stack([l[k] for l in L]) for k in L[0]}
TW=TL+2.55                                                             # one last twitch
_S=simulate(); SIM=lambda t:(lambda r:(r,r['pos']))(MO.at(_S,(t-TH)*120))
_p=[]                                                                  # tag pendulum
def tagsim():
    global _TR
    ts=np.arange(0,9.7,1/240); an=[]; 
    for t in ts[::4]: agent(min(t,9.6)); an.append(AG.J['tag'])
    an=np.array(an); an=np.stack([np.interp(ts,ts[::4],an[:,i]) for i in range(3)],1); p=an[0]+[0,0,-.13]; q=p.copy(); o=[]
    for a in an: n=p+(p-q)*.982+np.array([0,0,-9.8])/240**2; q=p; p=a+nz(n-a)*.13; o.append(nz(p-a))
    _TR=np.array(o)
tagsim()
def footx(t): agent(t); return AG.J['toeL'].copy()
_c0=footx(T_CHIP+.03); _c1=footx(T_OFF)
W0={o:o.matrix_world.copy() for o,_ in AIR}
def props(t):
    if t<T_CHIP+.03: M=Matrix.Translation((_c0[0]+.05,_c0[1],.017))
    elif t<T_OFF: M=Matrix.Translation((footx(t)[0]+.05,_c0[1],.017))
    else: u=t-T_OFF; M=Matrix.Translation((_c1[0]+.05-2.9*u,_c0[1]-.75*u,max(.017,.02+3.3*u-4.9*u*u)))@Matrix.Rotation(u*17,4,'Y')
    CHIP.matrix_world=M; CH2.matrix_world=M; rg=np.random.default_rng(8)
    for i,(o,p) in enumerate(AIR):
        vx,vy,vz=rg.normal(0,.95),rg.normal(-.1,.8),rg.uniform(2.6,5.6); r=rg.uniform(4,11); u=t-TL
        if u<0: o.matrix_world=Matrix.Translation((0,0,-9)); continue
        fl=(vz+math.sqrt(vz*vz+19.2))/9.8; u_=min(u,fl); o.matrix_world=Matrix.Translation((WX+vx*u_,WY+vy*u_,max(.02,1.+vz*u_-4.9*u_*u_)))@Matrix.Rotation(u_*r,4,'XYZ'[i%3])@Matrix.Translation(-Vector(p))@W0[o]
    e,pv=CH[0]; e.matrix_world=Matrix.Translation(pv)@Matrix.Rotation((.05 if t<TL else .05+.17*math.exp(-(t-TL)*.4))*math.cos(t*2.2),4,'Y')
# ---- shots: (seconds on screen, world time from, to, speed shape, camera)
ez=lambda q:q*q*(3-2*q)
def head(t): return lin(AP,fr(t))+np.array([0,0,.78])
def mix(a,b,q): return tuple(np.array(a,float)*(1-q)+np.array(b,float)*q)
def c1(q,t): h=lin(AP,fr(t)); return mix((h[0]-1.75,-1.30,.22),(h[0]-1.45,-1.22,.42),ez(q)),(h[0]+.35,h[1]-.02,1.10),24,-.03
def c2(q,t): h=lin(AP,fr(t)); vx=VX+max(0,(T_CHIP+.25-t))*1.02; return mix((h[0]-1.55,-2.55,.75),(h[0]-.95,-2.45,1.30),ez(q)),mix((h[0]+.55,-.62,1.02),(h[0]+.68,-.66,1.14),ez(q)),mix((24,),(27,),ez(q))[0],.02
def c3(q,t): agent(t); h=AG.J['head']; return mix((h[0]-1.30,h[1]-.02,h[2]-.12),(h[0]-1.05,h[1]+.04,h[2]-.05),ez(q)),(h[0],h[1]-.13,h[2]-.03),mix((33,),(35,),ez(q))[0],.0
def c4(q,t): x=_c0[0]-.42*float(sstep(t,T_CHIP,T_OFF)); return mix((_c0[0]-.70,-1.25,.13),(_c0[0]-.98,-1.18,.20),ez(q)),(x+.10,_c0[1]+.06,.15),32,.05
def c5(q,t): p=lin(AP,fr(t)); a=mix((-2.05,),(-1.42,),ez(q))[0]; r=mix((3.55,),(3.15,),ez(q))[0]; cx=VX-1.0; return (cx+r*math.cos(a),-.45+r*math.sin(a),mix((.75,),(1.05,),ez(q))[0]),(cx+.08,-.45,1.12),23,.04*(1-2*q)
def c6(q,t): return mix((HX[0]-.55,-2.30,.80),(HX[0]+.42,-2.15,.95),ez(q)),mix((HX[0]-.20,-.45,1.18),(HX[0]+.62,-.40,1.50),ez(q)),mix((27,),(29,),q)[0],-.06
def c7(q,t):
    k=.035*math.exp(-max(0,t-TL)*7)*(t>TL); p=lin(AP,fr(T_LAND)); return tuple(np.array(mix((p[0]-1.95,-.72,.30),(p[0]-2.15,-.66,.72),ez(q)))+[0,k*math.sin(t*97),k*math.sin(t*83)]),(p[0]+.90,-.06,mix((.95,),(1.12,),ez(q))[0]),22,-.03
def c8(q,t): return mix((WX-1.15,WY-1.30,1.55),(WX-.72,WY-1.42,1.95),ez(q)),(WX-.02,WY,mix((1.42,),(1.35,),ez(q))[0]),24,.06*(1-q)
def c9(q,t):
    p=lin(AP,fr(t)); z=ez(q); s=ez(min(1,max(0,(q-.76)/.13))); agent(t); w=AG.J['tag']; a=np.array(mix((p[0]-2.45,p[1]-.10,1.18),(p[0]-1.95,p[1]-.06,1.34),z)); b=np.array(mix((p[0]+.60,p[1]+.66,1.16),(p[0]+.60,p[1]+.58,1.28),z)); return tuple(a*(1-s)+(w+[-.50,-.20,-.05])*s),tuple(b*(1-s)+(w+[0,.03,-.12])*s),mix((23.5,),(27,),z)[0]+9*s,0
SH=[(1.35,T_CHIP-2.95,T_CHIP-1.60,None,c1),(1.15,T_CHIP-1.72,T_CHIP-.62,None,c2),(.75,T_CHIP-.78,T_CHIP-.10,None,c3),(.50,T_CHIP-.13,T_OFF+.06,None,c4),(1.45,T_CHIP+.06,TH-.015,[(0,1.0),(.35,.85),(.55,.30),(.80,.28),(1,.75)],c5),(.60,TH-.09,TH+.20,[(0,1.),(.28,.12),(.55,.18),(1,1.1)],c6),(1.30,TH+.12,TH+1.46,None,c7),(.70,TH+1.0,TH+1.70,None,c8),(2.75,TF-.55,TF+2.20,None,c9)]
CUT=np.cumsum([0]+[s[0] for s in SH]); END=CUT[-1]; NF=int(round(END*FPS))
def clock(ts):
    k=min(len(SH)-1,int(np.searchsorted(CUT,ts+1e-6)-1)); d,a,b,c,cf=SH[k]; q=np.clip((ts-CUT[k])/d,0,1)
    if c: x=np.linspace(0,1,400); v=np.interp(x,[p[0] for p in c],[p[1] for p in c]); I=np.cumsum(v); I/=I[-1]; w=a+(b-a)*float(np.interp(q,x,I))
    else: w=a+(b-a)*q
    if ts>END: w=b+(ts-END)                                            # let the tag swing on
    return k,float(q),float(w)
def drift(ts,s): return .010*math.sin(ts*1.9+s*2.1)+.006*math.sin(ts*3.7+s)
def pose_all(ts):
    global FACE_TAG
    k,q,w=clock(ts); l,t,ln,ro=SH[k][4](q,w); cam.lens=ln; FACE_TAG=(-1,-.45,0) if k in(0,2,6,8) else (0,-1,0)
    agent(w); baddie(w); props(w); agent(w); setcam(tuple(np.array(l)+[drift(ts,1),drift(ts,2),drift(ts,3)]),tuple(np.array(t)+[0,drift(ts,4)*.6,drift(ts,5)*.6]),ro+drift(ts,6)*.4); bpy.context.view_layer.update(); return k,q,w
def bvh(G,pred=lambda p:True):
    from mathutils.bvhtree import BVHTree
    V_=[];F_=[]
    for o in G:
        if pred(o['part']): n=len(V_); V_+=[v.co.copy() for v in o.data.vertices]; F_+=[[n+i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(V_,F_)
if __name__=='__main__':
    m=sys.argv[1]; print('chip',round(T_CHIP,2),'off',round(T_OFF,2),'hit',round(TH,2),HX.round(2),'land',round(T_LAND,2),'table',round(TL,2),'VX',round(VX,2),'frames',NF,'end',END)
    if m=='clips':
        A_=[o for o,_,_ in AG.O]; B_=[o for o,_,_ in BD.O]; arm=lambda p:p.startswith('fore'); body=lambda p:p in('torso','head') or p.startswith('leg')
        for q in range(0,NF,int(sys.argv[2]) if len(sys.argv)>2 else 2):
            k,_,w=pose_all(q/FPS); r=(len(bvh(A_).overlap(bvh(B_))),len(bvh(A_,arm).overlap(bvh(A_,body))),len(bvh(B_,arm).overlap(bvh(B_,body))),round(min(min(v.co.z for v in o.data.vertices) for o in A_+B_),3))
            if any(r[:3]) or r[3]<-.005: print(q,'shot',k+1,'w',round(w,2),'agent/villain',r[0],'agent arm/body',r[1],'villain arm/body',r[2],'floor',r[3],flush=True)
    if m=='rough':
        out=sys.argv[2]; os.makedirs(out,exist_ok=True); r=sc.render; r.engine='BLENDER_WORKBENCH'; r.resolution_x,r.resolution_y=540,960; r.image_settings.file_format='JPEG'; r.image_settings.quality=92; sc.view_settings.view_transform='Standard'
        sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; sh.show_cavity=True; sh.show_shadows=True; sh.shadow_intensity=.3; sc.view_settings.exposure=.9; sc.display.render_aa='5'
        for q in (range(NF) if sys.argv[3]=='all' else eval(sys.argv[3])): pose_all(q/FPS); r.filepath=f'{out}/{q:03d}.jpg'; bpy.ops.render.render(write_still=True)
