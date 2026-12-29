"""lounge : he unplugs a lamp, wins a fight in the dark, and finds one last outlet"""
import sys,os; H_L=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H_L,'..'))
import cast2; HERE_=cast2.HERE_; HOTEL_SRC='FIRE=[]; NIGHT=%r; SETFN=lambda:lounge()\n'%(cast2.H2+'/night.png')+cast2.HOTEL+cast2.WALLS+'''
def lounge():
    GO='#E8A53A'; UP='#3F2A6B'; STR='#4E3680'; WD='#7A3328'; DK='#43182A'
    flat([(-9,-9,-.01),(9,-9,-.01),(9,9,-.01),(-9,9,-.01)],mat('#6A3422'))
    for i in range(-10,11): flat([(i*.55+.01,-6,0),(i*.55+.54,-6,0),(i*.55+.54,5,0),(i*.55+.01,5,0)],mat(['#8A4424','#7E3D22','#944A28'][i%3]))
    for r_,c,z in((1.,'#B3262F',.006),(.88,GO,.009),(.82,'#1F6A6E',.012),(.36,GO,.015),(.30,'#B3262F',.018)): flat([(.2+2.5*r_,-1.7-1.5*r_,z),(.2+2.5*r_,-1.7+1.5*r_,z),(.2-2.5*r_,-1.7+1.5*r_,z),(.2-2.5*r_,-1.7-1.5*r_,z)],mat(c))
    room(4.6,-5.4,1.2,3.9,[[(-2.9,.8,1.6,2.6)],[(-2.4,.95,1.6,2.6),(0.,.95,1.6,2.6),(2.4,.95,1.6,2.6)],[(1.4,.95,1.6,2.6),(-1.2,.95,1.6,2.6)],[(-1.4,.95,1.6,2.6),(1.2,.95,1.6,2.6)]],UP,STR,WD,DK,'#2C1838',PN='#8E4030')
    for y in(-4.,-1.6,.6): box((0,y,3.78),(9.2,.22,.26),mat('#5A2A1E'))
    # sofa and bookshelf at the far end
    x,y=.2,-4.4; loft([(x,y,z,1.15,.46,6) for z in(.12,.46)],mat('#1F7A62'),30,sub=1); loft([(x,y-.40,z,q,.14,6) for z,q in((.2,1.15),(.86,1.12),(1.0,.95))],mat('#17604D'),30,sub=1); [loft([(x+s*1.12,y,z,.15,.46,5) for z in(.12,.66)],mat('#17604D'),18,sub=1) for s in(-1,1)]; [ball((x+s*.75,y-.12,.62),(.20,.10,.20),mat(c),16) for s,c in((-1,GO),(1,'#E4483C'))]
    X=-4.25; box((X,-3.9,1.3),(.5,1.5,2.6),mat('#5A2A1E')); g=random.Random(5)
    for k in range(5):
        yy=-4.55
        while yy<-3.28: w=g.uniform(.05,.10); h=g.uniform(.26,.38); box((X+.16,yy+w/2,.22+.50*k+h/2),(.24,w*.92,h),mat(g.choice(['#B3262F','#1F7A62','#E8A53A','#2B6CC4','#F3DDB0','#7A3FA0']))); yy+=w
    # pictures
    for x,z,w,h,c in((.05,2.35,.62,.80,'#E4572E'),(-1.55,2.2,.5,.5,'#2B6CC4'),(3.6,2.3,.6,.8,'#2FA36B')): box((x,1.15,z),(w+.12,.05,h+.12),mat(GO)); box((x,1.12,z),(w,.03,h),mat(c)); ball((x,1.105,z-.05),(w*.24,.01,h*.26),mat('#F3DDB0'),14); ball((x,1.10,z+h*.20),(w*.13,.012,h*.13),mat('#F3DDB0'),12)
    # console table with the lamp
    box((-.75,.95,.76),(1.1,.38,.05),mat('#5A2A1E')); [box((-.75+a*.50,.95+b*.14,.37),(.05,.05,.74),mat('#5A2A1E')) for a in(-1,1) for b in(-1,1)]
    loft([(-.95,.95,z,q,q,2) for z,q in((.785,.11),(.81,.11),(.84,.04),(.95,.10),(1.06,.07),(1.12,.02),(1.24,.018))],mat('#1F8A8C'),20)
    # pine in a pot next to the last outlet
    X,Y=2.55,.78; loft([(X,Y,z,q,q,2) for z,q in((0,.20),(.38,.27),(.42,.27))],mat('#C9793F'),18); [loft([(X,Y,.46+.36*k,.46-.10*k,.38-.08*k,2),(X,Y,1.0+.36*k,.02,.02,2)],mat(['#1F5A44','#2A7355'][k%2]),14) for k in range(4)]
    for i in range(18): a=i*2.4; k=i/18; ball((X+(.43-.33*k)*math.cos(a),Y+(.35-.27*k)*math.sin(a),.56+1.2*k),.026,mat(['#FFC861','#FF6A4A'][i%2],0,1.2),8,fine=1)
def plate(x,z,y=1.145):
    box((x,y,z),(.13,.022,.20),mat('#FFF6E6'),fine=2)
    for d in(-.045,.045): [box((x+s*.018,y-.012,z+d),(.008,.004,.030),mat('#2A1A2E'),fine=3) for s in(-1,1)]; ball((x,y-.011,z+d-.026),(.007,.003,.007),mat('#2A1A2E'),8,fine=3)
'''
exec(compile(cast2.rig(),'rig2','exec')); exec(cast2.PRE+cast2.guy2_src()+cast2.POST); exec(cast2.KIT2); exec(cast2.KIT3)
OX,OZ=-.10,1.34; PX,PZ=1.55,1.34; plate(OX,OZ); plate(PX,PZ); WY=1.12
LAMPL=light('POINT',(-.95,.80,1.55),(0,0,0),95,(1,.70,.36)); LAMPL.data.shadow_soft_size=.16; L2=light('AREA',(.2,-2.4,3.5),(.2,-1.6,0),230,(1,.72,.46),2.); L3=light('AREA',(1.6,-.4,3.3),(1.5,.6,1.),70,(1,.74,.50),1.); FL=light('AREA',(0,1.0,2.0),(0,.4,1.65),20,(1,.86,.70),.4); LS_=[LAMPL,L2,L3,FL]
SHADE=loft([(-.95,.95,z,q,q,2) for z,q in((1.22,.23),(1.52,.14))],mat('#FFC052',0,1.1),24); SHOFF=loft([(-.95,.95,z,q,q,2) for z,q in((1.22,.23),(1.52,.14))],mat('#B98A4A'),24)
def plug(h,h2):
    e=bpy.data.objects.new('plug',None); COLL.objects.link(e); o=loft([(0,0,0,.030,.024,4),(0,0,.052,.030,.024,4),(0,0,.072,.015,.015,2),(0,0,.092,.012,.012,2)],mat(h),14,fine=2,par=e); o.data.transform(Matrix.Rotation(math.pi/2,4,'X')); [box((s*.012,.012,0),(.005,.030,.016),mat('#D9D3E6'),fine=3,par=e) for s in(-1,1)]; return e
P1=plug('#4A2A20',0); P2=plug('#FF7A1A',0); P3=plug('#FFFAF0',0); C1=Cord(6,.0085,'#4A2A20'); C2=Cord(7,.013,'#FF7A1A'); C3=Cord(7,.0065,'#FFFAF0')
BOTTLE[0]=0; AG=Guy2('F',('#4A4759','#2C293A','#25223F')); FA=Act(AG,'F'); BOTTLE[0]=0; PH=Phone(); GN=[Goon('C',0,1,1.),Goon('E',1,0,1.),Goon('A',2,1,1.),Goon('D',0,0,1.)]; CASTN=[('agent',AG)]+[('g%d'%i,g.g) for i,g in enumerate(GN)]
# a very big phone for the close-up
BIGP=bpy.data.objects.new('bigp',None); COLL.objects.link(BIGP); BG_=lambda c,s,h,e=0,f=3:box(c,s,mat(h,0,e),fine=f,par=BIGP)
loft_=loft([(0,0,-.03,.40,.74,9),(0,0,.0,.41,.75,9),(0,0,.03,.40,.74,9)],mat('#17162B'),44,fine=2,par=BIGP); loft_.data.transform(Matrix.Rotation(math.pi/2,4,'X')); BG_((0,-.034,0),(.72,.008,1.36),'#22356E',.95); BG_((0,-.040,.56),(.72,.004,.12),'#17244F',.9); TXT=[]
_t=lambda s,z,sc_,h,e=1.0,x=0:(lambda q:(q.data.transform(Matrix.Translation((x,-.052,z))@Matrix.Rotation(math.pi/2,4,'X')),q)[1])(words(s,sc_,mat(h,0,e),par=BIGP))
_t('HQ',.56,.075,'#FFFAF0'); BUB=[BG_((0,-.042,.10),(.62,.006,.44),'#FFFAF0',1.0),_t('wrong',.18,.155,'#17162B',.02),_t('hotel',.02,.155,'#17162B',.02)]; BG_((.27,-.046,.56),(.085,.003,.040),'#FFFAF0',1.); BAR=BG_((.244,-.049,.56),(.022,.003,.026),'#2FE07A',1.2); BOLT=_t('2%',-.32,.10,'#2FE07A',1.15); BG_((0,-.044,-.32),(.30,.004,.15),'#17244F',.9)
CREEP=[(-1.35,-3.9,.30),(-.35,-4.3,.05),(.55,-4.0,-.15),(1.45,-4.4,-.35)]
def mood(t,x,seed=0): return cyc(WLK,t*.55+seed)
def goon_creep(i,t):
    g=GN[i]; g.hide(False); x,y,a=CREEP[i]; r=cyc(WLK,t*.62/(WLK['_v']*XS)+i*.3); y=y+.70*t+2.05; r['chest']=r['chest']@Rm(x=.30); r['head']=tow(r['head'],r['chest']@Rm(x=-.28,z=.1*math.sin(t*2+i)),.9); p=np.array([x*(1-.10*t),y,r['pos'][2]*ZS]); g.pose(r,p,Rm(z=math.pi+a*.5),dict(open=.0,smile=1.1,brow=-.8,worry=-1.1,wide=.3,gaze=(0,.1)),ground=True,hands={'L':((.30,-.40,1.58),1.,(1.,.3,-.4)),'R':((.30,-.40,1.58),1.,(1.,.3,-.4))})
PILE=[(.05,-1.45,.35,-.5,.19),(.30,-1.60,1.95,-.5,.37),(.10,-1.50,3.7,.5,.55),(.22,-1.42,5.3,-.5,.73)]
_ko=[]
for i,(x,y,a,fl,rs) in enumerate(PILE): _ko.append(ko2(GN[i].g,lambda t,x=x,y=y,a=a:dict(r=idle(t),pos=np.array([x,y,1.0+rs]),yaw=Rm(z=a),wide=.3),0,2.6,(0.,0.,.4),fl*math.pi,.2,seed=i+2,rest=rs,drag=6)[0])
def goon_pile(i,t): g=GN[i]; g.hide(False); r=_ko[i](2.45); r['head']=r['head']@Rm(z=.05*math.sin(t*3+i)); g.pose(r,r['pos'],np.eye(3),DIZZY if i%2 else dict(open=.7,brow=.8,worry=1.,wide=.2,smile=-.6),blink=.5 if i%2 else 1.)
def man(t,x,look,face,hands,yaw=math.pi,cx=.0,y=.42,lean=0.,blink=0.):
    r=idle(t); p=np.array([x,y,r['pos'][2]*ZS]); Y=Rm(z=yaw); r['chest']=r['chest']@Rm(x=.04+lean); r['head']=tow(r['head'],r['chest']@Rm(x=look[1],z=look[0]),.93); FA.shape(**face); W=world_hand(p,Y,r); h={s:((W(q,1 if s=='L' else -1) if wld else q),k,po) for s,(q,k,po,wld) in hands.items()}; dz=AG.pose(r,p,yaw=Y,wide=.12,hands=h,ground=True,tag=tagdown(t,.12)); FA.place(r,Y,dz,blink); return r,Y,dz
def setplug(P,C,x,z,y,rest,off=None):                                   # plug at the wall (y=0 seated) or in a hand
    p=np.array([x,WY-.028-y,z]) if off is None else np.array(off); P.matrix_world=Matrix.Translation(p); a=p+[0,-.09,0]; R=[a,a+[0,-.05,-.03]]+[np.array(q) for q in rest]; C.set(R)
CORD1=[(-.18,1.02,1.10),(-.45,1.0,.85),(-.75,.98,.80),(-.90,.95,.82)]; CORD2=[(PX+.05,.98,1.0),(PX+.10,1.02,.4),(PX-.2,.85,.02),(PX-1.2,.45,.02),(.2,.55,.02)]
OFF=lambda e:setattr(e,'matrix_world',Matrix.Translation((0,0,-20)))
HOLDP=((.17,-.36,1.30),1.,(1.,.25,-.6),False)
def act(k,q,w):
    g=gtime('lounge',k,q); on=True
    for n in GN: n.hide(k not in(0,2))
    OFF(BIGP); OFF(P3); C3.set([(i*.01,0,-20) for i in range(7)]); BOLT.hide_render=k!=6
    if k!=1 or w<.40: setplug(P1,C1,OX,OZ+.045,0,CORD1)
    setplug(P2,C2,PX,PZ+.045,0,CORD2)
    R=lambda x,y,z,k_=1.:((x,y,z),k_,(1.,.35,-.5),True)
    if k==0:                                                           # an outlet, finally
        rc=ss(w,.55,1.15); r,Y,dz=man(w,.12,(.10,.10+.10*rc),dict(brow=-.2+.8*tw(w,.45,.2),worry=-.4,smile=-.35+.3*ss(w,.3,.6),gaze=(.35,.0)),{'R':HOLDP,'L':R(OX+.02,WY-.30+.02*(1-rc),OZ-.02-.35*(1-rc),1.)}); put_phone(PH,AG,dz,math.pi+.1); [goon_creep(i,w) for i in range(4)]
    if k==1:
        pu=ss(w,.36,.46); hx=np.array([OX,WY-.028-.16*pu,OZ+.045-.05*pu]); r,Y,dz=man(w,.12,(.10,.20),dict(SERIOUS,gaze=(.3,0)),{'R':HOLDP,'L':R(OX+.015,hx[1]-.185,hx[2]-.03)}); c,d=palm(AG,'L'); setplug(P1,C1,0,0,0,CORD1,off=hx); put_phone(PH,AG,dz,math.pi+.1); on=w<.42
    if k==2:                                                           # light back on: one calm man, one pile
        sw=ss(w,.55,.95); r,Y,dz=man(w,.12,(.10+.0*sw,.20-.12*sw),dict(brow=-.3+.5*sw,worry=-.4,smile=-.4,gaze=(.3*(1-sw),.0)),{'R':HOLDP,'L':R(OX+.015+.10*sw,WY-.215-.10*sw,OZ+.015-.12*sw,1-.6*sw)},yaw=math.pi+.35*ss(w,.9,1.6)); put_phone(PH,AG,dz,math.pi+.1); [goon_pile(i,w) for i in range(4)]
    if k==3:                                                           # wait. another one
        s=ss(w,.10,1.05); r,Y,dz=man(w,.75+.42*s,(-.35*(1-s)-.10,.10),dict(brow=.9*ss(w,.5,.8),worry=.3,wide=.35*ss(w,.5,.8),smile=.45*ss(w,.7,1.1)-.2,gaze=(-.5,.0)),{'R':R(PX-.03,WY-.34,PZ-.10,ss(w,.95,1.5)),'L':HOLDP},y=.40); put_phone(PH,AG,dz,math.pi-.1,s='L')
    if k==4:
        pu=ss(w,.66,.76); hx=np.array([PX,WY-.028-.17*pu,PZ+.045-.04*pu+.004*math.sin(w*40)*(w<.62)]); r,Y,dz=man(w,1.17,(-.15,.16),dict(SERIOUS,gaze=(-.3,0)),{'R':R(PX-.015,hx[1]-.185,hx[2]-.03),'L':HOLDP},y=.40); setplug(P2,C2,0,0,0,CORD2,off=hx); put_phone(PH,AG,dz,math.pi-.1,s='L')
    if k==5:                                                           # the best moment of his whole day
        i_=ss(w,.10,.42); b=ss(w,.55,1.0); r,Y,dz=man(w,1.17,(-.05-.10*b,.16+.16*b+.10*tw(w,1.30,.10)),dict(brow=-.2+.7*b,worry=.2*b,smile=-.3+1.1*ss(w,.7,1.1),gaze=(.2,-.7*b)),{'R':R(PX-.015-.10*b,WY-.22-.13*(1-i_)-.14*b,PZ+.015-.14*b,1-.7*b),'L':((.15,-.40,1.36),1.,(1.,.25,-.6),False)},y=.40,blink=.8*tw(w,1.3,.10)); put_phone(PH,AG,dz,math.pi-.1,s='L')
        setplug(P2,C2,0,0,0,[(PX+.16,.92,.5),(PX+.16,.90,.10),(PX-.2,.80,.02),(PX-1.2,.45,.02),(.2,.55,.02)],off=(PX+.17,.90,.75)); ph=np.array(PH.e.matrix_world.translation); y3=.16*(1-i_); setplug(P3,C3,PX,PZ+.045,y3,[(PX-.02,.86,1.02),(PX-.15,.72,.98),((PX+ph[0])/2,.62,1.02),(ph[0],ph[1]+.02,ph[2]-.10),(ph[0],ph[1],ph[2]-.08)])
    if k==6:
        AG.pose(idle(0),np.array([3.6,-4.8,.93]),yaw=np.eye(3)); FA.shape(); FA.place(idle(0),np.eye(3),0); OFF(PH.e); BIGP.matrix_world=Matrix.Translation((.9,-1.2,1.55))@Matrix.Rotation(.05*math.sin(w*1.4),4,'Z')@Matrix.Rotation(-.04+.02*math.sin(w*1.1),4,'X'); pop=ss(w,.32,.40)+.10*math.exp(-max(0,w-.40)*9)*math.sin(max(0,w-.40)*34)
        for o in BUB: o.scale=(max(pop,1e-3),)*3 if w>.30 else (1e-3,)*3
    if k==7:                                                           # good manners
        rd=1-ss(w,.55,.80); u1=ss(w,.62,.82); u2=ss(w,1.05,1.42); u3=ss(w,1.60,1.74); r,Y,dz=man(w,1.17,(-.10-.10*(1-rd),.14+.22*rd),dict(brow=-.1+.8*tw(w,.35,.22),worry=.1,smile=-.35,gaze=(-.2+.3*rd,-.7*rd)),{'L':((.15,-.40,1.36),1.,(1.,.25,-.6),False),'R':R(*( np.array([PX-.015,WY-.215-.17*ss(w,.80,.98)*(1-u3),PZ+.015-.03*ss(w,.80,.98)*(1-u3)])),ss(w,.40,.68))},y=.40); put_phone(PH,AG,dz,math.pi-.1,s='L')
        ph=np.array(PH.e.matrix_world.translation); pull=ss(w,.80,.95)
        if w<1.02: setplug(P3,C3,PX,PZ+.045,.17*pull,[(PX-.02,.80,1.02),(PX-.15,.70,.98),((PX+ph[0])/2,.62,1.02),(ph[0],ph[1]+.02,ph[2]-.10),(ph[0],ph[1],ph[2]-.08)]); setplug(P2,C2,0,0,0,[(PX+.16,.92,.5),(PX+.16,.90,.10),(PX-.2,.80,.02),(PX-1.2,.45,.02),(.2,.55,.02)],off=(PX+.17,.90,.75))
        else: setplug(P2,C2,PX,PZ+.045,.17*(1-u3),CORD2)
    FL.location.x=.12 if k<3 else 1.45
    for l,e in zip(LS_,(95,230,70,20)): l.data.energy=e if on else 0
    SHADE.hide_render=not on; SHOFF.hide_render=on; global DARK; DARK=not on
DARK=False
def c1(q,t): return mix((-.62,1.02,1.60),(-.72,1.00,1.72),ez(q)),mix((.08,.10,1.62),(.02,-.10,1.56),ez(q)),mix((24,),(20,),ez(q))[0],.04
def c2(q,t): return mix((OX-.50,.55,1.48),(OX-.44,.60,1.45),q),(OX+.0,WY-.12,OZ+.02),mix((27,),(31,),ez(q))[0],-.05
def c3(q,t): return mix((-.95,.92,1.72),(-1.05,.98,1.95),ez(q)),mix((.10,.25,1.60),(.12,-.42,1.08),ez(np.clip((q-.15)/.6,0,1))),mix((25,),(17.5,),ez(q))[0],.03
def c4(q,t): return mix((1.98,1.00,1.62),(2.02,.98,1.60),ez(q)),mix((.72,.35,1.66),(1.24,.42,1.62),ez(q)),mix((25,),(27,),ez(q))[0],-.03
def c5(q,t): return mix((PX+.46,.60,1.50),(PX+.36,.66,1.46),ez(q)),(PX-.0,WY-.12,PZ+.03),mix((26,),(33,),ez(q))[0],.05*(1-q)
def c6(q,t): return mix((2.05,.98,1.56),(1.86,1.00,1.66),ez(q)),mix((1.38,.62,1.42),(1.18,.40,1.60),ez(np.clip((q-.2)/.5,0,1))),mix((23,),(28,),ez(q))[0],-.02
def c7(q,t): return mix((.86,-3.15,1.60),(.90,-2.75,1.57),ez(q)),(.90,-1.2,1.56),mix((29,),(32,),ez(q))[0],.03*(1-q)
def c8(q,t): z=ez(np.clip((t-.75)/.35,0,1)); return mix((1.92,1.0,1.66),(PX+.52,.48,1.58),z),mix((1.18,.40,1.62),(PX-.02,WY-.12,PZ+.02),z),mix((28,),(26,),z)[0],-.02
D_=plan.DUR('lounge'); SH=[(d,0,d,None,c,e) for d,c,e in zip(D_,(c1,c2,c3,c4,c5,c6,c7,c8),(1.4,.75,1.9,1.2,.7,1.2,1.9,1.1))]
SPOTE=700; SPOTC=(1,.74,.56); KEYK=.75
exec(cast2.cast.TAIL); print('frames',NF)
