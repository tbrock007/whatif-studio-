"""sneeze : two guards rush him, he sneezes, they knock each other out"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import cast; HERE_=cast.HERE; exec(compile(cast.load_rig(table='2.0,1.27'),'rig_b','exec')); exec(cast.PRE+cast.guy2_src()+cast.POST); exec(cast.KIT)
light('AREA',(.6,-3.2,4.8),(.6,-1.4,.8),420,(1,.78,.55),4.)
BOTTLE[0]=0; C0=np.array([.6,-1.6,0]); GARY=Gary(); AG=Guy2('F',('#4A4759','#2C293A','#25223F')); FA=Face(AG,'F'); G1=Guy2('E',('#5B3A86','#3C2560','#3E3A6B')); F1=Face(G1,'E'); G2=Guy2('B',('#6A3F8E','#432863','#2F2B55')); F2=Face(G2,'B')
CASTN=[('agent',AG),('g1',G1),('g2',G2)]
TW0=1.45                                                               # he stops here
TI,TS,TH=2.35,3.02,3.20                                                # breath in, sneeze, fist meets face
TU=4.35; TB=4.62                                                       # straightens up, skull meets chin
TG=5.75                                                                # walks off
def agent(t,setit=True):
    p=C0.copy(); Y=np.eye(3)
    r=cyc(WLK,t*1.12/(WLK['_v']*XS)); st=idle(t); s=ss(t,TW0-.35,TW0+.10)*(1-ss(t,TG,TG+.45)); w=mixr(r,st,s); adv=1.12*(min(t,TW0-.12)-(TW0-.12)); p[1]-=adv
    if t>TG: p[1]-=1.12*max(0,t-TG-.12); r=cyc(WLK,(t-TG)*1.12/(WLK['_v']*XS)+.1); w=mixr(st,r,ss(t,TG,TG+.4))
    r=w; z=r['pos'][2]*ZS; hd={}
    inh=ss(t,TI,TS-.05)*(1-ss(t,TS-.04,TS+.07)); ben=ss(t,TS-.03,TS+.15)*(1-ss(t,TU,TU+.34)); snf=.05*math.sin((t-TS)*21)*math.exp(-max(0,t-TS-.15)*4)*(t>TS+.12); tk=tw(t,2.02,.05)+tw(t,2.18,.05)
    r['chest']=r['chest']@Rm(x=-.20*inh+1.32*ben+snf); r['hips']=r['hips']@Rm(x=-.05*inh+.80*ben); r['head']=tow(r['head'],r['chest']@Rm(x=-.42*inh+.30*ben-.10*tk),max(inh,ben,ss(t,TW0,TW0+.4)*(1-ss(t,TG,TG+.4))))
    p[1]+=.30*ben
    for k in 'LR': r['th'+k]=nz(r['th'+k]+np.array([0,-.36,0])*ben); r['sh'+k]=nz(r['sh'+k]+np.array([0,-.33,0])*ben)
    f=ss(t,TI-.05,TS-.12)*(1-ss(t,TU+.10,TU+.55)); wp=ss(t,TU+.42,TU+.72)*(1-ss(t,TG-.25,TG+.12))
    if ben>0: hd['L']=((.30,-.42,1.12),ben*.8,(1.,.3,-.4)); hd['R']=((.30,-.42,1.12),ben*.8,(1.,.3,-.4))
    if wp>0: hd['R']=((.02+.05*math.sin((t-TU)*13)*tw(t,TU+.95,.22),-.30,1.70),wp,(1.,.1,-.7))
    p[2]=z; tgz=nz(np.array([.10*math.sin(t*5),.12*math.sin(t*4)-.5*ben*0,-1.])); T_=np.stack([np.array([1.,0,0]),np.cross(-tgz,[1.,0,0]),-tgz],1)
    dz=AG.pose(r,p,yaw=Y,wide=.12,hands=hd,ground=True,tag=T_); FA.set(r,Y,dz,open=.55*inh+1.15*tw(t,TS+.05,.09),blink=max(.75*inh,1.*ss(t,TS-.08,TS)*(1-ss(t,TS+.45,TS+.6)),tk*.6),wide=.9); return dz,r,p
def stance(t,i):
    """approach at a sprint from the side, plant, act"""
    sg=1 if i==1 else -1; Y=Rm(z=sg*math.pi/2); V=3.7; T0=TS-.42+(.06 if i==2 else 0); stop=C0[0]-sg*(.86 if i==1 else .88); lead=(1-ss(t,T0-.05,T0+.35)); x=stop-sg*V*max(0,T0-t)+sg*(.0 if t<T0 else 0); R=cyc(RUN if i==1 else RUN2,t*V/((RUN if i==1 else RUN2)['_v']*XS)); L=lunge('L'); return sg,Y,x,mixr(R,L,ss(t,T0-.10,T0+.16)),T0
def g1pose(t):
    sg,Y,x,r,T0=stance(t,1); hit=ss(t,TS-.02,TH+.10); aft=ss(t,TH+.10,TH+.45); x+=.24*ss(t,TS-.20,TH)+.05*aft; Y=Rm(z=math.pi/2-.55*aft); p=np.array([x,C0[1]+.52,0]); r['pos'][2]=.93/ZS*(.95)
    wn=ss(t,T0-.15,TS-.02); r['chest']=r['chest']@Rm(z=(-.75*wn*(1-hit)+.62*hit),x=.20*wn+.30*hit+.14*aft); r['hips']=r['hips']@Rm(z=-.30*wn*(1-hit)+.25*hit,x=.10*hit+.10*aft); r['head']=tow(r['head'],Rm(x=.05+.42*aft*(1-ss(t,TB-.12,TB))),ss(t,T0-.1,T0+.2))
    p[2]=r['pos'][2]*ZS; W=world_hand(p,Y,r); a=np.array([x-.48,C0[1]+.02,1.52]); b=np.array(TGT); c=np.array([x+.10,C0[1]-.02,1.66]); q=hit; pt=(1-q)**2*a+2*q*(1-q)*c+q*q*b; pt=pt+np.array([.06,.10,-.10])*aft
    return dict(r=r,pos=p,yaw=Y,wide=.12,ground=True,hands={'R':(W(pt,-1),max(wn,.0),(1.,.5,.1)),'L':((.20,-.36,1.36),wn*.9,(1.,.2,-.6))})
TGT=[C0[0]+.20,C0[1]+.02,1.60]
def g2pose(t):
    sg,Y,x,r,T0=stance(t,2); x-=.30*ss(t,TS-.18,TH); g=ss(t,T0-.10,T0+.22); r['chest']=r['chest']@Rm(x=.34*g); r['head']=tow(r['head'],Rm(x=.02),g); p=np.array([x-.02,C0[1]+.54,.93*.95]); return dict(r=r,pos=p,yaw=Y,wide=.12,ground=True,hands={'L':((.24,-.44,1.44),g,(1.,.2,-.5)),'R':((.24,-.46,1.38),g,(1.,.2,-.5))})
G2.pose(**g2pose(TH)); h2=G2.J['head']; TGT=[float(h2[0]-.23),float(h2[1]-.03),float(h2[2]-.02)]; print('g2 head',h2.round(2))
S2,L2=ko(G2,g2pose,TH,9.4,(2.0,.15,2.9),-1.5*math.pi+math.pi,1.15*2*math.pi*.5,sweep=(1.5,0,2.),seed=2,rest=.17)
S1,L1=ko(G1,g1pose,TB,9.4,(-1.7,.25,3.5),-.5*math.pi,.5,sweep=(-.5,0,1.5),seed=1,rest=.20)
def g1(t):
    if t<TB: P=g1pose(t); dz=G1.pose(**P); F1.set(P['r'],P['yaw'],dz,open=.65*ss(t,TS-.5,TS-.2)*(1-ss(t,TH+.05,TH+.2))+.55*ss(t,TH+.2,TH+.35))
    else: r=S1(t); dz=G1.pose(r,r['pos'],yaw=np.eye(3)); F1.set(r,np.eye(3),dz,open=.9*math.exp(-(t-TB)*1.2)+.2,blink=ss(t,TB,TB+.1))
def g2(t):
    if t<TH: P=g2pose(t); dz=G2.pose(**P); F2.set(P['r'],P['yaw'],dz,open=.65*ss(t,TS-.5,TS-.2))
    else: r=S2(t); dz=G2.pose(r,r['pos'],yaw=np.eye(3)); F2.set(r,np.eye(3),dz,open=1.*math.exp(-(t-TH)*1.2)+.25,blink=ss(t,TH,TH+.1))
def act(k,q,w): agent(w); agent(w); g1(w); g2(w); GARY.set(60+30*math.sin(w*1.4)); e,pv=CH[0]; e.matrix_world=Matrix.Translation(pv)@Matrix.Rotation(.05*math.cos(w*2.),4,'Y')
X,Yc=C0[0],C0[1]
def c1(q,t): return mix((X-.55,Yc-2.45,.62),(X-.30,Yc-2.75,.95),ez(q)),(X+.02,Yc+.30-.5*ez(q)*0,1.12),21,.04*(1-2*q)
def c2(q,t): return mix((X-.30,Yc-1.35,1.66),(X-.16,Yc-1.02,1.70),ez(q)),(X-.01,Yc-.02,mix((1.66,),(1.72,),q)[0]),mix((32,),(37,),ez(q))[0],-.02
def c3(q,t): return mix((X-.85,Yc-2.45,1.25),(X+.55,Yc-2.45,1.45),ez(q)),mix((X-.02,Yc,1.20),(X+.22,Yc,1.20),ez(q)),mix((22,),(24,),ez(q))[0],-.05+.08*q
def c4(q,t): return mix((X+2.65,Yc-1.75,.42),(X+3.00,Yc-1.35,.62),ez(q)),mix((X+.65,Yc,1.15),(X+1.25,Yc+.1,.60),ez(q)),21,.06
def c5(q,t): return mix((X+.95,Yc-2.05,.62),(X+.45,Yc-2.45,.78),ez(q)),mix((X-.10,Yc,1.30),(X-.45,Yc,1.15),ez(q)),mix((22,),(21,),q)[0],-.05
def c6(q,t): a=agent(t)[2]; return mix((X-.35,Yc-2.05,1.42),(X-.55,Yc-3.0,.70),ez(q)),mix((X,Yc-.05,1.50),(X+.05,a[1]-.0,1.15),ez(q)),mix((27,),(20,),ez(q))[0],.02
SH=[(1.45,.45,1.90,None,c1,3.0),(1.10,1.85,2.95,None,c2,1.2),(1.65,2.78,3.62,[(0,1.1),(.25,.9),(.42,.30),(.72,.30),(1,1.1)],c3,2.6),(.85,3.35,4.20,None,c4,2.4),(1.15,4.22,5.20,[(0,1.),(.35,.45),(.6,.45),(1,1.2)],c5,2.5),(2.60,5.05,7.65,None,c6,2.1)]
exec(cast.TAIL)
if __name__=='__main__': print('frames',NF,'end',END,'land',L2,L1); clips(int(sys.argv[2])) if sys.argv[1]=='clips' else 0
