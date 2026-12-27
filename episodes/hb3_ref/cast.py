"""The half second: receiver, defender, ball. s = 0..1 is the whole play."""
from world import *
OR,CR,CH=(.76,.19,.022),(.80,.76,.66),(.045,.043,.05); VI,LM=(.095,.040,.21),(.46,.70,.07)
cage=G.solid('cage',CH,.35); vis=G.solid('vis',(.010,.010,.014),.05,metal=.2,coat=1,bump=0); strap=G.solid('strap',(.75,.73,.68),.6); dark=G.solid('sole',(.03,.03,.034),.45); wht=G.solid('upw',CR,.62,bump=.7,scale=620,scuff=(.30,.33,.16))
MR=dict(jersey=G.cloth('wj',CR,G.number_img('84',(200,70,15,255),(25,22,26,255),'',G.TMP+'/n84.png'),[('arm',.30,.36,CH),('arm',.36,.46,OR),('arm',.46,.52,CH)]),pants=G.cloth('wp',OR,mesh=160),sock=G.cloth('ws',CR,stripes=[('h',.26,.29,CH),('h',.29,.35,OR),('h',.35,.38,CH)]),glove=G.solid('wg',OR,.42,bump=.5,scale=300),skin=G.skin('sk1',(.20,.095,.052)))
MD=dict(jersey=G.cloth('dj',VI,G.number_img('55',(205,225,95,255),(12,8,20,255),'',G.TMP+'/n55.png'),[('arm',.34,.46,LM)]),pants=G.cloth('dp',(.60,.60,.62),mesh=160),sock=G.cloth('ds',VI,stripes=[('h',.29,.35,LM)]),glove=G.solid('dg',(.03,.03,.034),.42,bump=.5,scale=300),skin=G.skin('sk2',(.34,.18,.11)))
WR=Person('A',.93,'player',mats=MR,seed=2,name='wr',coll=COL['PLAY']); LB=Person('B',.945,'player',mats=MD,seed=5,name='lb',coll=COL['PLAY'])
G.helmet(WR,G.solid('shw',OR,.16,coat=1.,bump=0,scuff=(.75,.72,.66)),cage,vis,strap,G.solid('stw',CR,.25,coat=.6,bump=0)); G.helmet(LB,G.solid('shl',VI,.16,coat=1.,bump=0,scuff=(.6,.6,.62)),G.solid('cageL',LM,.35),vis,strap,G.solid('stl',LM,.25,coat=.6,bump=0))
SHOE={}
for s in 'lr': SHOE['w'+s]=G.shoe(WR,s,wht,dark,G.solid('acw'+s,OR,.4)); SHOE['l'+s]=G.shoe(LB,s,G.solid('upl'+s,(.05,.045,.06),.4,bump=.3),dark,G.solid('acl'+s,LM,.4))
BALL=G.ball(COL['PLAY'])
# catch happens at the sideline: receiver faces the ref (-y), x is his left. sideline x=0.
def mixp(A,B,t):
    o={}
    for k in {**A,**B}:
        a,b=A.get(k),B.get(k)
        if k=='rootR': o[k]=None; continue
        if a is None or b is None: o[k]=a if b is None else b; continue
        if isinstance(a[0],str): o[k]=a; continue
        o[k]=tuple(lerp(x,y,t) for x,y in zip(a,b)) if k=='root' else tuple(nrm(nrm(np.array(a,float))*(1-t)+nrm(np.array(b,float))*t))
    return o
def keys(KS,s):
    KS=sorted(KS,key=lambda q:q[0])
    if s<=KS[0][0]: A=B=KS[0]; t=0
    elif s>=KS[-1][0]: A=B=KS[-1]; t=0
    else:
        i=max(k for k in range(len(KS)-1) if KS[k][0]<=s); A,B=KS[i],KS[i+1]; t=(s-A[0])/(B[0]-A[0]); t=t*.5+ease(t)*.5
    P=mixp(A[1],B[1],t); e=[lerp(x,y,t) for x,y in zip(A[2],B[2])]; P['rootR']=axrot((0,0,1),e[2])@axrot((1,0,0),e[0])@axrot((0,1,0),e[1]); return P
Dx=lambda **k: k
# (time, pose, (pitch, side lean, yaw)). pitch>0 leans back (away from ref) ; side lean>0 tips toward out of bounds (+x)
def arms(P,s,tgt_l,tgt_r,pole_l,pole_r,off=.085):
    """hands reach world targets (wrist sits 'off' behind the palm)"""
    G_,H_=s.solve(P)
    for sd,t,pl in(('l',tgt_l,pole_l),('r',tgt_r,pole_r)):
        a=H_[IX['upperarm_'+sd]]; l1=np.linalg.norm(s.J[IX['upperarm_'+sd],1]-s.J[IX['upperarm_'+sd],0]); l2=np.linalg.norm(s.J[IX['lowerarm_'+sd],1]-s.J[IX['lowerarm_'+sd],0]); d1,d2=ik(a,l1,l2,t,pl); P['upperarm_'+sd]=tuple(d1); P['lowerarm_'+sd]=tuple(d2)
    return P
def legs(P,s,tl,tr,pl=(0,-1,.1),pr=(0,-1,.1)):
    G_,H_=s.solve(P)
    for sd,t,pp in(('l',tl,pl),('r',tr,pr)):
        a=H_[IX['thigh_'+sd]]; l1=np.linalg.norm(s.J[IX['thigh_'+sd],1]-s.J[IX['thigh_'+sd],0]); l2=np.linalg.norm(s.J[IX['calf_'+sd],1]-s.J[IX['calf_'+sd],0]); d1,d2=ik(a,l1,l2,t,pp); P['thigh_'+sd]=tuple(d1); P['calf_'+sd]=tuple(d2)
    return P
L3=lambda K_,s: tuple(np.interp(s,[k[0] for k in K_],[k[1][i] for k in K_]) for i in range(3))
def hand_on(P,s,side,bx,by,normal_to,fwd):
    """orient a hand: fingers along fwd, palm facing normal_to (world)"""
    G_,H_=s.solve(P); i=IX['hand_'+side]; g=G_[IX['lowerarm_'+side]]; hd=nrm(s.J[i,1]-s.J[i,0]); pal=s.palm(side); pal=nrm(pal-hd*(pal@hd)); f=nrm(np.array(fwd,float)); n=np.array(normal_to,float); n=nrm(n-f*(n@f)); A=np.stack([hd,pal,np.cross(hd,pal)],1); B=np.stack([f,n,np.cross(f,n)],1); P['hand_'+side]=('r',g.T@(B@A.T)); return P
def play(s):
    """ball: in the air until .30, secured by .45; toes down at .55; hit lands at .86"""
    fall=np.interp(s,[0,.30,.55,.8,1.,1.25],[1.30,1.225,1.045,1.02,1.10,1.02]); x=np.interp(s,[0,.55,.86,1.,1.25],[-.42,-.30,-.18,.22,.75]); y=np.interp(s,[0,.86,1.25],[1.5,1.5,1.75])
    lean=np.interp(s,[0,.55,.86,1.,1.25],[.10,.20,.30,.75,1.15]); pit=np.interp(s,[0,.55,1.25],[.14,.02,.25]); yaw=np.interp(s,[0,.86,1.25],[.10,.0,.5])
    P=dict(root=(x,y,fall),rootR=axrot((0,0,1),yaw)@axrot((0,1,0),lean)@axrot((1,0,0),-pit)); 
    b=L3([(0,(.05,.66,2.62)),(.18,(-.02,.96,2.42)),(.30,(-.05,1.08,2.27)),(.45,(-.04,1.10,2.12)),(.62,(-.02,1.12,1.90)),(.86,(.03,1.18,1.52)),(1.,(.42,1.05,1.62)),(1.25,(1.05,.95,1.40))],s); b=np.array(b); BALL.location=b; BALL.rotation_euler=(np.interp(s,[0,.30,.5],[-1.2,.05,.25])*1.,np.interp(s,[0,.3,1,1.25],[-.35,-.12,.1,.9]),np.interp(s,[0,.3,1.25],[.55,.16,.5]))
    open_=np.interp(s,[0,.22,.34],[1,1,0]); back=np.array([0,.055+.05*open_,-.02]); sp=.150+.05*open_
    P['neck_01']=(0.02,-.10,1.); hl=b+back+np.array([sp*.80,.02,-.085]); hr=b+back+np.array([-sp*.80,.02,-.085])
    P=arms(P,WR,hl,hr,(1.,.35,-.5),(-1.,.35,-.5)); P=hand_on(P,WR,'l',0,0,(-.80,-.55,.05),(-.16,-.10,1.)); P=hand_on(P,WR,'r',0,0,(.80,-.55,.05),(.16,-.10,1.)); curl(P,'l',.20+.12*(1-open_),WR,.8,.25); curl(P,'r',.20+.12*(1-open_),WR,.8,.25)
    # toes: right foot lands clean in bounds, left toe lands on the paint
    tz=np.interp(s,[0,.55],[.34,0.]); z1=.150+tz; lz=.158+tz*1.1
    tl=(-.060+max(0,s-.86)*1.1,1.36-.10*tz,lz+max(0,s-.86)*.8); tr=(-.40+max(0,s-.86)*.9,1.52+.2*tz,z1+max(0,s-.86)*.5); P=legs(P,WR,tl,tr,(.25,-1,.2),(-.15,-1,.2)); P['foot_l']=(.10,-.78,-.62+.10*tz); P['foot_r']=(-.12,-.80,-.58+.1*tz)
    WR.pose(P)
    # defender: full sprint from the left (in bounds), arrives at .86
    d=max(0,.86-s)/.86; hx=-.86-4.3*d+max(0,s-.86)*1.9; hy=1.62+1.15*d; ph=s*9.5+1.4; yawd=math.pi/2-.28*d*1.; dirx=np.array([math.cos(-.26*(d>0)),math.sin(-.26),0]); hz=1.0-.12*(1-d)+.03*math.sin(2*ph)
    fw=nrm(np.array([4.3,-1.15,0])); sd_=np.array([-fw[1],fw[0],0]); R=rotto(fw); ln=.42+.42*(1-d)
    Q=dict(root=(hx,hy,hz),rootR=R@axrot((1,0,0),ln)); W=lambda f_,u_,s_=0: tuple(fw*f_+np.array([0,0,1.])*u_+sd_*s_)
    if s<.72: 
        a=math.sin(ph); 
        for q,g in(('l',1),('r',-1)): a_=a*g; Q['thigh_'+q]=W(.75*a_+.18,-1); Q['calf_'+q]=W(-.55+.65*max(0,a_)-.55*max(0,-a_)*.3,-1+.55*max(0,-math.cos(ph)*g)); Q['foot_'+q]=W(.85,-.45); Q['upperarm_'+q]=W(-.75*a_-.05,-.85,.30*g); Q['lowerarm_'+q]=W(.80-.25*a_,.25-.35*a_,-.10*g)
        run=dict(Q)
    if s>=.50:
        T=dict(Q); T['thigh_l']=W(.55,-1); T['calf_l']=W(-.25,-1); T['foot_l']=W(.9,-.4); T['thigh_r']=W(-.75,-1); T['calf_r']=W(-.85,-.6); T['foot_r']=W(.4,-.9); T['upperarm_l']=W(.95,-.05,.55); T['lowerarm_l']=W(1.,.15,-.45); T['upperarm_r']=W(.95,.05,-.55); T['lowerarm_r']=W(1.,.15,.45); Q=mixp(Q,T,ease((s-.50)/.22)) if s<.72 else T; Q['rootR']=R@axrot((1,0,0),ln)
    Q['neck_01']=W(.25,1.); Q['head']=W(-.10,1.); curl(Q,'l',.45,LB,.5); curl(Q,'r',.45,LB,.5); LB.pose(Q)
def rotto(f):    # rest pose faces -y
    a=math.atan2(f[1],f[0])+math.pi/2; return axrot((0,0,1),a)
