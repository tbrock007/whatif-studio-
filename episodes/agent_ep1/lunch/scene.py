"""lunch : he opens the case at the table Gary is still stuck in. It is a sandwich"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import cast; HERE_=cast.HERE; exec(compile(cast.load_rig(table='2.0,1.27'),'rig_e','exec')); exec(cast.PRE+cast.guy2_src()+cast.POST); exec(cast.KIT); GO='#E8A53A'
light('AREA',(2.,-2.4,4.8),(2.,.4,.8),420,(1,.80,.56),4.)
def rig(name): e=bpy.data.objects.new(name,None); COLL.objects.link(e); return e
def case(col='#1C1A2A'):
    e=rig('case'); lid=rig('lid'); box((0,0,.035),(.44,.31,.07),mat(col),par=e); box((0,0,.066),(.445,.315,.012),mat(GO),par=e); lid.parent=e; lid.location=(0,.155,.072); box((0,-.155,.025),(.44,.31,.05),mat(col),par=lid)
    tube([(-.07,-.155,.045),(-.07,-.205,.045),(.07,-.205,.045),(.07,-.155,.045)],[.011,.011],mat(GO),8,k=3,par=e)
    for x in(-.14,.14): box((x,-.160,.06),(.035,.012,.035),mat(GO),par=e)
    return e,lid

CS,LID=case(); TT=.908; CX,CY=2.06,.60; AX=CX-.02; AY=-.10
box((0,0,.074),(.40,.27,.006),mat('#C8324A'),par=CS); box((.10,.02,.079),(.16,.18,.006),mat('#FFF4DC'),rot=(0,0,.3),par=CS)     # red lining, napkin
def prism(P,z0,z1,m,par): n=len(P); o=new([(x,y,z0) for x,y in P]+[(x,y,z1) for x,y in P],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m,smooth=False,fine=2); o.parent=par; return o
def sand(bite):
    e=rig('sand'); w,h=.088,.080; N=[(-w,-h),(w,-h),(w,h)]+([(.050,h),(.044,.042),(.014,.026),(-.018,.028),(-.046,.044),(-.052,h)] if bite else [])+[(-w,h)]; g=lambda k:[(x*k,y*k) for x,y in N]
    for k,a,b,c in((1.,0,.030,'#E2A35A'),(.90,.030,.034,'#FFF0CF'),(1.10,.034,.042,'#5FBF4A'),(1.02,.042,.054,'#F08A8A'),(1.06,.054,.061,'#FFC93A'),(.90,.061,.065,'#FFF0CF'),(1.,.065,.097,'#D9944A')): prism(g(k),a,b,mat(c),e)
    return e
S0,S1=sand(False),sand(True); CR=[ball((0,0,0),1.,mat(c),8) for c in ['#E2A35A','#FFF0CF','#D9944A']*4]; GARY=Gary(); AG=Guy2('F',('#4A4759','#2C293A','#25223F')); FA=Face(AG,'F'); CASTN=[('agent',AG),('gary',GARY.g)]
YA=Rm(z=math.pi); TP,TO,TR,TB,TG=1.35,1.85,4.05,5.05,7.05                 # puts it down, opens, reaches, bites, Gary speaks
g1e=rate_env('g1'); FAR=Matrix.Translation((0,0,-20))
def agent(t):
    f=ss(t,.55,.95); r=mixr(cyc(WLK,t*1.12/(WLK['_v']*XS)),idle(t),f); p=np.array([AX,AY-1.12*max(0,.75-t),r['pos'][2]*ZS]); h={}
    pl=ss(t,.85,TP)*(1-ss(t,TP+.05,TP+.40)); op=ss(t,TO-.30,TO)*(1-ss(t,TO+.55,TO+.95)); lk=ss(t,1.0,1.4)*(1-ss(t,TB-.75,TB-.35)); rc=ss(t,TR-.15,TR+.25); up=ss(t,TR+.40,TB-.10); dn=ss(t,TB+.22,TB+.60); chew=(t>TB+.25)*(1-ss(t,TB+2.6,TB+3.0)); nod=tw(t,TB+1.05,.13)+tw(t,TB+1.42,.13)
    r['chest']=r['chest']@Rm(x=.10*lk+.16*rc*(1-up)+.10*pl); r['head']=tow(r['head'],r['chest']@Rm(x=.04+.38*lk*(1-.55*ss(t,2.5,2.8)*(1-ss(t,3.6,3.9)))+.26*nod+.05*tw(t,TB,.12)+.02*math.sin(t*19)*chew,z=.0),.92); W=world_hand(p,YA,r)
    g_=np.array([CX+.03,CY-.215,TT+.10]); si=np.array([p[0]+.42,p[1]+.05,.86]); cr=1-ss(t,TP+.05,TP+.30)
    if t<TP+.45: q=ss(t,.80,TP); h['R']=(W(si*(1-q)+g_*q,-1),cr*max(.75,1.),(1.,.4,-.3))
    if op>0: a=lid_a(t); e_=np.array([CX,CY+.155,TT+.08])+np.array([0,-.33*math.cos(a),.33*math.sin(a)+.02]); [h.__setitem__(s,(W(e_+[sg*-.16,-.06,0],sg),op,(1.,.3,-.5))) for s,sg in(('L',1),('R',-1))]
    if rc>0: a0=np.array([CX-.02,CY-.16,TT+.17]); b=(.105,-.300,1.60); c=(.10,-.36,1.40); wb=np.array(W(a0,-1)); pt=wb*(1-up)+np.array(b)*up; pt=pt*(1-dn)+np.array(c)*dn; h['R']=(pt,rc,(1.,.25,-.6))
    dz=AG.pose(r,p,yaw=YA,wide=.12,hands=h,ground=True); FA.set(r,YA,dz,open=max(1.25*ss(t,TB-.28,TB-.08)*(1-ss(t,TB+.10,TB+.20)),.20*chew*(.5+.5*math.sin(t*19))),blink=max(tw(t,2.95,.07),tw(t,3.35,.07),.8*chew*nod),wide=1.)
    Mc=Matrix.Translation((CX,CY,TT)); hold=t<TP
    if hold: c_,d=palm(AG,'R'); q=ss(t,.80,TP); CS.matrix_world=Matrix.Translation(Vector(c_+[0,0,dz]))@Matrix.Rotation(-math.pi/2*(1-q),4,'X')@Matrix.Translation((0,.205,-.045)); CS.matrix_world=CS.matrix_world.lerp(Mc,float(ss(t,TP-.12,TP)))
    else: CS.matrix_world=Mc
    LID.rotation_euler=(-lid_a(t),0,0); on=S0 if t<TB+.10 else S1; (S1 if on is S0 else S0).matrix_world=FAR; vis=t>TO+.10
    c_,d=palm(AG,'R'); m=FA.at(FA.m,YA@r['head'],dz); q=ss(t,TR+.22,TR+.36); lay=np.array([CX-.03,CY-.01,TT+.080]); hp=c_+np.array([-.015,.02,dz+.030]); mp=m+np.array([0,.088,-.088]); k=up*(1-dn); w_=lay*(1-q)+(hp*(1-k)+mp*k)*q; on.matrix_world=Matrix.Translation(Vector(w_))@Matrix.Rotation(math.pi*up*(1-.92*dn),4,'Z')@Matrix.Rotation(.15*(1-q),4,'Z')
    if not vis: on.matrix_world=FAR
    for i,o in enumerate(CR): u=t-TB-.08; v=np.array([(i%4-1.5)*.35,.25+.12*(i%3),.5+.2*(i%2)]); o.matrix_world=Matrix.Translation(Vector(m+[0,.03,0]+v*u-np.array([0,0,4.9])*u*u))@Matrix.Scale(.007+.003*(i%3),4) if 0<u<.55 else FAR
    return dz,r,p
def lid_a(t): return 1.92*ss(t,TO,TO+.50)+.10*math.exp(-max(0,t-TO-.5)*7)*math.sin(max(0,t-TO-.5)*22)
def act(k,q,w): agent(w); agent(w); kick=22*math.sin((w-TG)*17)*math.exp(-abs(w-TG-.35)*3.2)*(w>TG-.1); GARY.set(66+7*math.sin(w*1.3)+kick); e,pv=CH[0]; e.matrix_world=Matrix.Translation(pv)@Matrix.Rotation(.05*math.cos(w*2.),4,'Y')
def c1(q,t): return mix((3.75,-1.75,1.05),(3.35,-1.35,1.45),ez(q)),mix((1.90,.45,1.25),(1.92,.55,1.10),ez(q)),mix((21,),(24,),ez(q))[0],-.03
def c2(q,t): return mix((CX+.50,.20,1.80),(CX+.03,.20,1.62),ez(min(1,q*1.5))),(CX,CY+.03,TT+.05),mix((24,),(27,),ez(q))[0],.04*(1-q)
def c3(q,t): return mix((2.52,1.42,1.42),(2.38,1.22,1.60),ez(q)),mix((AX,AY,1.58),(AX,AY,1.68),ez(q)),mix((25,),(30,),ez(q))[0],-.02
def c4(q,t): return mix((2.52,1.30,1.60),(2.36,1.10,1.64),ez(q)),mix((AX,AY+.05,1.58),(AX,AY+.05,1.64),ez(q)),mix((28,),(31,),ez(q))[0],.03
def c5(q,t): s=ez(q); return mix((3.05,3.25,1.35),(2.72,2.75,1.50),s),mix((1.90,.70,1.42),(1.80,.80,1.50),s),mix((21,),(25,),s)[0],-.04*(1-q)
SH=[(1.60,.10,1.70,None,c1,2.7),(1.25,1.72,2.72,[(0,1.),(.5,1.),(1,.6)],c2,1.3),(1.25,2.72,3.97,None,c3,1.6),(2.45,4.00,6.45,None,c4,1.4),(2.35,6.45,8.80,None,c5,2.2)]
exec(cast.TAIL)
if __name__=='__main__': print('frames',NF,'end',END); clips(int(sys.argv[2])) if sys.argv[1]=='clips' else 0
