"""martini : the boss's private room. He turns down the poison, the waiter slips on a coin, the boss gets it"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import cast; HERE_=cast.HERE; RECOL=[("RED='#A3203A'","RED='#0E6E62'"),("mat('#8C1B38')","mat('#143B57')"),("(.40,'#C9402F',.003)","(.40,'#1F7F86',.003)"),("wall=mat('#5B1F4A')","wall=mat('#12404F')"),("mat('#5A2C72')","mat('#1C2F5E')")]
exec(compile(cast.load_rig(recol=RECOL),'rig_d','exec')); exec(cast.PRE+cast.guy2_src()+cast.POST); exec(cast.KIT.replace('#8C1B38','#143B57'))
light('AREA',(0,-1.8,4.8),(0,0,.8),380,(1,.80,.58),4.); GO='#E8A53A'
# table, briefcase, glass
loft([(0,0,z,r,r,2) for z,r in((0,.34),(.06,.32),(.10,.12),(.55,.10),(.70,.30),(.74,.66))],mat('#7A3328'),32); loft([(0,0,.74,.72,.72,2),(0,0,.80,.72,.72,2)],mat(GO),40); loft([(0,0,.795,.66,.66,2),(0,0,.812,.66,.66,2)],mat('#1E9A6B'),40); TT=.812
def rig(name): e=bpy.data.objects.new(name,None); COLL.objects.link(e); return e
def case(col='#1C1A2A'):
    e=rig('case'); lid=rig('lid'); box((0,0,.035),(.44,.31,.07),mat(col),par=e); box((0,0,.066),(.445,.315,.012),mat(GO),par=e); lid.parent=e; lid.location=(0,.155,.072); box((0,-.155,.025),(.44,.31,.05),mat(col),par=lid)
    tube([(-.07,-.155,.045),(-.07,-.205,.045),(.07,-.205,.045),(.07,-.155,.045)],[.011,.011],mat(GO),8,k=3,par=e)
    for x in(-.14,.14): box((x,-.160,.06),(.035,.012,.035),mat(GO),par=e)
    return e,lid
CS,LID=case(); CP0=Matrix.Translation((.16,-.42,TT))@Matrix.Rotation(-.12,4,'Z')
GL=rig('glass'); ga=mat('#CFE9F2'); loft([(0,0,0,.040,.040,2),(0,0,.006,.038,.038,2),(0,0,.010,.006,.006,2),(0,0,.085,.006,.006,2),(0,0,.092,.012,.012,2),(0,0,.165,.080,.080,2)],ga,20,par=GL); LQ=loft([(0,0,.112,.036,.036,2),(0,0,.156,.079,.079,2)],mat('#5BD65A',0,.9),18,par=GL); OL=ball((.03,0,.165),.017,mat('#7A9A2A'),10,par=GL)
TR=rig('tray'); loft([(0,0,0,.19,.19,2),(0,0,.010,.205,.205,2),(0,0,.018,.205,.205,2)],mat('#E9EDF2'),28,par=TR)
DR=[ball((0,0,0),1.,mat(c,0,.9),10) for c in ['#5BD65A','#7BE86A','#49C24E']*8]; COINS=[disc((0,0,0),.10,.03,mat('#F9C63C'),n=18) for _ in range(5)]
BOTTLE[0]=0; AG=Guy2('F',('#4A4759','#2C293A','#25223F')); FA=Face(AG,'F'); BO=Guy2('H',('#F1E8D8','#C9A24A','#2A2540')); FB=Face(BO,'H'); WA=Guy2('A',('#B3283A','#1F1B30','#241F38')); FW=Face(WA,'A'); CASTN=[('agent',AG),('boss',BO),('waiter',WA)]
AP_=np.array([.02,-1.36,0]); BP_=np.array([0,1.06,0]); YB=np.eye(3); YA=Rm(z=math.pi)
b4,b5=rate_env('b4'),rate_env('b5'); T4=2.10                              # boss talks (world time)
SL=7.05; T_T=SL+.10; MO_T=SL+1.42; WX0=-1.02; T5=10.0; TD=11.75; TK=12.75       # slip, glass leaves, lands in the mouth, "oh shit", face down, grabs the case
def boss(t):
    r=idle(t+3); p=BP_.copy(); d=ss(t,TD,TD+.42); dd=d*d; sw=ss(t,TD-.75,TD-.05)*(1-d); lookw=ss(t,4.6,5.0)*(1-ss(t,SL-.1,SL+.1)); up=ss(t,SL+.30,SL+.62)*(1-ss(t,MO_T+.36,MO_T+.60)); gul=tw(t,MO_T+.70,.09); talk=b4(t-T4)+b5(t-T5)
    r['head']=tow(r['head'],r['chest']@Rm(x=.02-.50*up-.12*gul+.05*math.sin(t*9)*talk+.10*sw,z=-.45*lookw),.9); r['chest']=r['chest']@Rm(x=-.10*up+.05*math.sin(t*3)*sw)
    r['hips']=r['hips']@Rm(x=1.1*dd,y=.10*math.sin(t*5)*sw); r['chest']=r['chest']@Rm(x=1.52*dd); r['head']=tow(r['head'],r['chest']@Rm(x=-.05,z=.30),dd); bo=.035*math.exp(-max(0,t-TD-.42)*9)*abs(math.sin((t-TD-.42)*16))*(t>TD+.42)
    p[2]=r['pos'][2]*ZS+.035*dd+bo; p[1]+=.05*dd; W=world_hand(p,YB,r); ste=ss(t,1.7,2.1)*(1-ss(t,SL-.05,SL+.15)); h={}
    if ste>0: a=.012*math.sin(t*3); h={'L':((.045,-.34-a,1.30),ste,(1.,.3,-.6)),'R':((.045,-.34-a,1.30),ste,(1.,.3,-.6))}       # fingertips together, very evil
    th_=ss(t,MO_T+.35,MO_T+.7)*(1-ss(t,TD-.1,TD+.2))
    if th_>0: h['R']=((.05,-.24,1.50),th_,(1.,.3,-.6)); h['L']=((.24,-.30,1.10),th_*.9,(1.,.3,-.5))
    if dd>0: h={s:(W(np.array([sg*.42,.38,TT+.07]),sg),max(dd,0),(1.,.2,.4)) for s,sg in(('L',1),('R',-1))}
    for k in 'LR': r['th'+k]=nz(r['th'+k]+np.array([0,-.10,0])*dd)
    dz=BO.pose(r,p,yaw=YB,wide=.12,hands=h,ground=True); gasp=ss(t,SL+.34,SL+.60)*(1-ss(t,MO_T+.27,MO_T+.36)); FB.set(r,YB,dz,open=max(1.55*gasp,.95*talk),blink=max(ss(t,MO_T+.32,MO_T+.38)*(1-ss(t,MO_T+.80,MO_T+.95)),ss(t,TD-.25,TD+.05)),wide=1.0-.12*gasp); return dz,r,p
def mouth(t): dz,r,p=boss(t); return FB.at(FB.m,YB@r['head'],dz)
def agent(t):
    f=ss(t,.95,1.35); r=mixr(cyc(WLK,t*1.12/(WLK['_v']*XS)),idle(t),f); p=AP_.copy(); p[1]-=1.12*max(0,1.10-t)
    no=ss(t,5.55,5.85)*(1-ss(t,6.75,7.10)); lk=ss(t,5.1,5.45)*(1-ss(t,6.9,7.3)); gr=ss(t,TK,TK+.40); go=ss(t,TK+.62,TK+1.0); hold=ss(t,TK+.36,TK+.42)
    r['head']=tow(r['head'],r['chest']@Rm(x=.05+.30*gr*(1-go),z=.95*lk+.10*math.sin((t-5.6)*9)*no*0),.9); r['chest']=r['chest']@Rm(z=.16*lk,x=.62*gr*(1-go)); p[2]=r['pos'][2]*ZS; W=world_hand(p,YA,r); h={}
    if no>0: h['L']=((.20,-.50,1.42),no,(1.,.2,-.8))                       # palm up: no thanks
    if gr>0: q=ss(t,TK+.44,TK+.95); g_=np.array(CP0.translation)+np.array([.02,-.24,.12]); h['R']=(W(g_*(1-q)+np.array([p[0]+.42,p[1]+.05,.86])*q,-1),gr,(1.,.4,-.3))
    dz=AG.pose(r,p,yaw=YA,wide=.12,hands=h,ground=True); FA.set(r,YA,dz,blink=tw(t,6.2,.07)); 
    if hold>0:
        c,d=palm(AG,'R'); q=ss(t,TK+.44,TK+.95); M1=Matrix.Translation(Vector(c+[0,0,dz])-Vector((0,0,.0)))@Matrix.Rotation(math.pi,4,'Z')@Matrix.Rotation(-math.pi/2*q,4,'X')@Matrix.Translation((0,.205,-.045)); CS.matrix_world=CP0.lerp(M1,float(ss(t,TK+.36,TK+.56)))
    else: CS.matrix_world=CP0
    return dz,r,p
def wpose(t):
    T0=5.25; st=ss(t,T0-.35,T0+.05); r=mixr(cyc(WLK,t*1.25/(WLK['_v']*XS)+.2),idle(t),st); V=1.25; x=-1.30-V*max(0,T0-.12-t)
    go=ss(t,SL-.55,SL-.30); r=mixr(r,cyc(WLK,(t-SL+.6)*1.25/(WLK['_v']*XS)),go) if go>0 else r; x+=.62*max(0,t-SL+.50); p=np.array([x,-.70,r['pos'][2]*ZS]); r['head']=tow(r['head'],Rm(x=.05,z=-.55*st*(1-go)),.8)
    return dict(r=r,pos=p,yaw=Rm(z=math.pi/2),wide=.12,ground=True,hands={'R':((.30,-.42,1.38),1.,(1.,.4,-.6))})
SW,LW=ko(WA,wpose,SL,16.,(-.40,.0,2.6),-.5*math.pi,-.35,sweep=(4.2,0,3.2),seed=4,rest=.19)
WA.pose(**wpose(SL-.005)); _c,_d=palm(WA,'R'); TRP=_c+[0,0,.05]; MT=mouth(MO_T)
def fly(p0,p1,T,u): g=9.8; v=(np.array(p1)-p0)/T+np.array([0,0,.5*g*T]); return p0+v*u-np.array([0,0,.5*g])*u*u
rg=np.random.default_rng(3); DO=rg.normal(0,1,(24,3))
def waiter(t):
    if t<SL: P=wpose(t); dz=WA.pose(**P); FW.set(P['r'],P['yaw'],dz); c,d=palm(WA,'R'); T_=Matrix.Translation(Vector(c+[0,0,dz+.05])); TR.matrix_world=T_; GL.matrix_world=T_@Matrix.Translation((0,0,.018))
    else:
        r=SW(t); dz=WA.pose(r,r['pos'],yaw=np.eye(3)); FW.set(r,np.eye(3),dz,open=1.2*math.exp(-(t-SL)*.7),blink=ss(t,LW,LW+.05)); u=t-SL
        q=fly(TRP,TRP+[.55,-.95,-1.36],.95,min(u,.95)); TR.matrix_world=Matrix.Translation(q)@Matrix.Rotation(min(u,.95)*9.92,4,'Y')
        G0=TRP+[0,0,.02]; E_=MT+[-.35,-.55,.25]; q=fly(G0,E_,MO_T-SL,u); q[2]=max(q[2],.02 if abs(q[0])>.7 or abs(q[1])>.7 else TT+.05); s_=min(u,1.9); GL.matrix_world=Matrix.Translation(q)@Matrix.Rotation(s_*7.,4,'Y')@Matrix.Rotation(s_*4.,4,'X')
    LQ.hide_render=t>SL+.12; OL.hide_render=t>SL+.12
    for i,o in enumerate(DR):                                              # the poison: a stretchy green rope of drops, all ending in his mouth
        lag=.011*i; u=t-SL-.10-lag*1.0; T=MO_T-SL-.10
        if u<0 or u>T: o.matrix_world=Matrix.Translation((0,0,-20)); continue
        s_=u/T; q=fly(TRP+[0,0,.16],MT+[0,-.01,0],T,u)+DO[i]*.055*math.sin(s_*math.pi)**.8*(1.3-.7*s_); k=.034+.012*(i%3)-.010*s_; o.matrix_world=Matrix.Translation(q)@Matrix.Diagonal((k,k,k*1.1,1))
_F=[(-.62,-.60),(-.35,-1.7),(-1.9,-1.5),(.95,-1.45),(1.5,-.4)]
def coins_(t):
    for i,(o,(x,y)) in enumerate(zip(COINS,_F)):
        if i==0:                                                          # the one that does it
            WAx=WX_; u=t-SL; o.matrix_world=Matrix.Translation((WAx,y,.017)) if u<0 else Matrix.Translation((WAx+3.*min(u,1.2),y-.3*min(u,1.2),max(.017,.02+2.4*u-4.9*u*u)))@Matrix.Rotation(min(u,1.2)*14,4,'Y')
        else: o.matrix_world=Matrix.Translation((x,y,.017))
_p=wpose(SL); WA.pose(**_p); _t=max(WA.J['toeL'],WA.J['toeR'],key=lambda v:v[0]); WX_=float(_t[0])-.02; _F[0]=(WX_,float(_t[1])); print('slip toe',_t.round(2),'mouth',MT.round(2),'tray',TRP.round(2),'land',round(LW,2))
def act(k,q,w): boss(w); agent(w); waiter(w); coins_(w); e,pv=CH[0]; e.matrix_world=Matrix.Translation(pv+Vector((.9,0,0)))@Matrix.Rotation(.04*math.cos(w*2.),4,'Y')
def c1(q,t): return mix((-.95,-3.55,1.15),(-.62,-2.75,1.52),ez(q)),mix((.05,0,1.12),(.03,.4,1.30),ez(q)),22,.03*(1-q)
def c2(q,t): return mix((-.42,-.62,1.42),(-.20,-.12,1.58),ez(q)),(0,1.02,mix((1.50,),(1.64,),ez(q))[0]),mix((27,),(31,),ez(q))[0],-.02
def c3(q,t): return mix((.95,.40,1.48),(.62,.46,1.55),ez(q)),mix((-.32,-1.18,1.32),(-.28,-1.18,1.40),ez(q)),mix((21,),(23,),ez(q))[0],.03
def c4(q,t): return mix((WX_-.42,_F[0][1]-.98,.16),(WX_-.25,_F[0][1]-.88,.22),ez(q)),(WX_+.02,_F[0][1],.14),30,.05
def c5(q,t): u=min(1,(t-SL)/(MO_T-SL)); g_=fly(TRP+[0,0,.16],MT,MO_T-SL-.1,max(0,min(t-SL-.1,MO_T-SL-.1))); m=np.array([1.25,-1.05,1.05])*(1-q)+np.array([.95,-.55,1.35])*q; return tuple(m),tuple(g_*.62+np.array([-.1,.45,1.35])*.38),mix((17,),(23,),q)[0],.08*(1-2*q)
def c6(q,t): return mix((.10,.16,1.86),(.05,.34,1.72),ez(q)),(0,1.0,mix((1.68,),(1.63,),ez(q))[0]),mix((30,),(33,),ez(q))[0],.03
def c7(q,t): return mix((-1.75,-2.05,1.10),(-1.30,-2.55,1.28),ez(q)),mix((.0,.45,1.12),(.18,-.2,1.05),ez(q)),mix((25,),(21,),ez(q))[0],-.03
SH=[(1.75,.25,2.00,None,c1,2.8),(2.80,2.00,4.80,None,c2,1.5),(1.75,5.00,6.75,None,c3,1.7),(.70,SL-.42,SL+.24,[(0,1.1),(.6,.8),(1,.6)],c4,1.1),(1.60,SL+.05,MO_T+.02,[(0,.9),(.3,.5),(.7,.5),(1,1.)],c5,2.0),(1.00,MO_T-.16,MO_T+.84,None,c6,1.1),(1.75,T5-.15,T5+1.58,None,c6,1.1),(2.35,TD-.12,TK+1.42,None,c7,2.9)]
exec(cast.TAIL)
if __name__=='__main__': print('frames',NF,'end',END); clips(int(sys.argv[2])) if sys.argv[1]=='clips' else 0
