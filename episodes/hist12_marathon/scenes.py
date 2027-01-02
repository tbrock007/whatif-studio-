"""The 1904 Olympic marathon : every shot. f(S,t,u) draws the scene at pose time t and returns camera(real u,real t) and light"""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../kit/paper'))
from marathon import *
HOT=dict(light=(-2.0,-3.8,5.4),col=(1.14,1.0,.74),amb=(.46,.43,.42),ext=8.);DAYL=dict(light=(-2.2,-3.8,5.4),col=(1.04,.98,.84),amb=(.46,.46,.50),ext=8.);EVE=dict(light=(-2.0,-3.6,5.0),col=(1.04,.78,.54),amb=(.40,.34,.42),ext=8.);ROOM=dict(light=(-1.8,-3.6,4.4),col=(1.04,.90,.70),amb=(.40,.37,.40),ext=6.);TRIP=dict(light=(-2.0,-3.6,5.0),col=(.80,1.0,.80),amb=(.40,.34,.50),ext=8.)
def C(a,b,la,lb=None,f=44,f2=None,r=0,r2=None,e=ea):
    lb=la if lb is None else lb;f2=f if f2 is None else f2;r2=r if r2 is None else r2
    return lambda u,t:(mixp(a,b,e(u)),mixp(la,lb,e(u)),lp(f,f2,e(u)),lp(r,r2,e(u)))
def talk(t,s=8):return 'o' if int(t*s)%2 else 'flat'
HB=2*BT-.06
def hit(t,b=0):return math.exp(-max(0,(t/BT-b)%1)*5)
def pop(t,a,k=6):return max(.01,bk((t-a)*k))
TIRED=dict(eyes='half',brow='worried',mouth='o',sweat=4);EVESKY=(240,180,120)
def ride(S,p,t,yaw=0,who='lor',s=1.,sp=420,drv=1,arm=1,c=CARR,face=None,**k):
    """the car with a driver and a passenger. both look at the camera"""
    q,R=oldcar(S,p,t,yaw,c=c,s=s,sp=sp,**k);f=dict(eyes='half',brow='sly',mouth='grin',gaze=(0,0));f.update(face or {})
    w=.07*sn(t*14)
    if drv:a=q((.28,-.05,.0));bloke(S,'drv',(a[0],a[1]+.05,a[2]+.28),min(40,-40+yaw*.3),legs=False,eyes='open',gaze=(-.7,0),brow='flat',mouth='flat',hl=(-.24,-.56,1.06),hr=(.20,-.56,1.06))
    a=q((1.05,-.05,.0));z=SPEC[who]['hip']+SPEC[who]['B'][2];return bloke(S,who,(a[0],a[1]-.02,a[2]+.26),-4,legs=False,hr=(.52,-.30,z+.44+w) if arm else (.50,-.10,z-.30),hl=(-.56,-.06,z-.18),**f)
def carry(S,t,y,z=.34,smile=0):
    """two trainers hold him up, his legs keep running"""
    b=.05*abs(sn(math.pi*t/BT));z=z+b;walk=t/BT*.5
    for w,q in(('tra',-1),('trb',1)):bloke(S,w,(q*.68,y+.12,0),q*-4,walk=walk+(.0 if q<0 else .5),amp=30,eyes='open',gaze=(0,0),brow='worried',mouth='o',sweat=2,**{('hr' if q<0 else 'hl'):('w',(q*.30,y-.16,1.36+b))},**{('hl' if q<0 else 'hr'):(q*.3,-.34,1.05)})
    bloke(S,'hic',(0,y,z),0,walk=t/BT*.75,amp=50,eyes='half',gaze=(.4*sn(t*4),.3),brow='worried',mouth='smile' if smile else 'wob',sweat=4,lean=(-4,5*sn(t*3)),head=(0,0,-9*sn(t*3)),hl=('w',(-.62,y-.14,1.80+b)),hr=('w',(.62,y-.14,1.80+b)))
# ---------------- hook
def h1(S,t,u):
    road(S,t,3.2);[runr(S,w,(x,y,0),t,0,1,**TIRED,ph=.3*i) for i,(w,x,y) in enumerate((('rn1',-1.15,4.4),('rn2',-.1,5.2),('rn3',1.05,4.6)))];[dustp(S,(x,2.6,0),t,7,1.0) for x in(-.9,.9)];ride(S,(-.22,1.35,0),t,22,s=1.,sp=520,face=dict(mouth='grin' if t<.9 else 'smirk'));return C((-.5,-4.2,1.5),(.25,-3.7,1.8),(.10,.9,1.55),(.14,.9,1.66),53,50,-4,2),HOT
def h2(S,t,u):
    stadium(S,t,8);gate(S,3.4,'FINISH',3.35);y=lp(2.6,.75,min(1,t/1.1));br=max(0,min(1,(t-.28)*3));tape(S,2.1 if br<=0 else y+.05,1.30,br,2.9,t);runr(S,'lor',(0,y,0),t,0,1.6,arms=0,hl=(-.56,-.24,2.15),hr=(.56,-.24,2.15),eyes='happy' if int(t*4.5)%2 else 'open',brow='up',mouth='grin');[bloke(S,w,(x,1.9,.06*abs(sn(t*9+x))),-x*12,eyes='wide',brow='up',mouth='yell' if (int(t*6)+i)%2 else 'grin',hr=(.4,-.3,2.0),hl=(-.4,-.3,2.0)) for i,(w,x) in enumerate((('trb',-1.55),('tra',1.55)))];return C((.3,-4.0,1.2),(0,-3.5,1.6),(0,1.2,1.7),(0,.9,1.72),54,51,4,-3),HOT
def h3(S,t,u):
    road(S,t*0+.3,0,w=7,fence=0);[tree(S,(((i*2.6+t*5.2)%13)-6.5,6.2,0),1.2) for i in range(5)];x=.10+.06*sn(t*3);ride(S,(x-.15,1.5,0),t,0,sp=620);dustp(S,(1.9,1.3,0),t,10,1.1,1.);dustp(S,(1.0,1.0,0),t+.4,6,.6,1.);return C((-.3,-4.4,1.5),(.15,-3.9,1.75),(.15,1.3,1.35),(.25,1.3,1.5),52,48,-3,3),HOT
def h4(S,t,u):
    b=t/BT
    if b<3:road(S,t,5.);runr(S,'tau',(0,.9,0),t,0,2,amp=52,hop=.12,eyes='wide',brow='worried',mouth='yell',sweat=3);[dog(S,(x,y,0),t,0,1.15,c,bark=1,i=i) for i,(x,y,c) in enumerate(((-.78,1.9,(150,104,66)),(.80,2.1,(96,84,84))))];dustp(S,(0,1.6,0),t,8,.9);return C((.3,-3.3,1.2),(0,-3.0,1.4),(0,.9,1.4),(0,.9,1.45),51,49,5,-3),HOT
    road(S,t,1.4);carry(S,t,1.0,.42);return C((-.3,-3.4,1.2),(.05,-3.0,1.6),(0,.8,1.60),(0,.8,1.72),51,49,-4,3),HOT
# ---------------- 1. the start
def s1(S,t,u):
    stadium(S,t,8);S.box((6,.10,.02),(0,.35,.02),(250,246,236));L=(('rn1',-1.02,1.2),('hic',-.34,.85),('lor',.36,.85),('rn3',1.04,1.2),('tau',-.72,2.1),('rn2',.0,2.1),('car',.74,2.1),('rn1',-1.4,3.0),('rn3',-.45,3.0),('rn2',.5,3.0),('rn1',1.4,3.0))
    for i,(w,x,y) in enumerate(L):
        if t<HB:bloke(S,w,(x,y,0),0,eyes='open',gaze=(0,0),brow='angry',mouth='flat',lean=(16,0),hl=(-.36,-.52,1.02),hr=(.36,-.10,.92),sweat=1)
        else:runr(S,w,(x,y-min(.5,(t-HB)*.6),0),t,0,2,ph=.17*i,eyes='wide',brow='angry',mouth='o')
    if t>HB:[dustp(S,(x,2.0,0),t,6,.8) for x in(-1,0,1)]
    return C((.6,-4.0,1.0),(-.1,-3.9,2.3),(0,1.1,1.45),(0,1.5,1.5),53,54,5,-3),HOT
def s2(S,t,u):
    h=t>HB;road(S,t,2.6,(250,206,120),1.)
    k=1+.10*hit(t);S.box((2.3*k,.05,2.3*k),(.0,12,7.4),(255,206,70),ry(t*40),flag=1);S.box((2.3*k,.05,2.3*k),(.0,11.95,7.4),(255,206,70),ry(45+t*40),flag=1);S.box((1.9,.05,1.9),(.0,11.9,7.4),(255,240,150),ry(22+t*40),flag=1)
    [runr(S,w,(x,y,0),t,0,1,ph=.2*i,**TIRED) for i,(w,x,y) in enumerate((('rn2',-.74,1.05),('hic',.06,.75),('rn3',.84,1.1),('rn1',-.35,2.2),('lor',.55,2.3)))]
    if h:[dustp(S,(x,y,.1),t-HB+.2,8,.8) for x,y in((-1.0,.6),(.9,.6),(0,1.5))];[S.box(((.26+.12*(i%3))*min(1,(t-HB)*5),.05,(.20+.08*(i%2))*min(1,(t-HB)*5)),(-1.3+.33*i,.1+.06*(i%3),.55+.34*((i*3)%4)+.2*sn(t*3+i)),dk_((226,196,150),1-.05*(i%3)),ry(20*rnd(i)+t*30),flag=2,lw=5) for i in range(9)]
    return C((-.4,-3.6,1.0),(.2,-3.7,1.5),(0,1.0,1.9),(0,1.0,1.75),53,53,-5,4),HOT
def well(S,p):
    x,y,z=p;[S.box((.34,.30,.24),(x+.52*cs(a),y+.42*sn(a),z+.12+.24*j),dk_((170,164,156),1-.08*((i+j)%3)),rz(math.degrees(a)+90)) for j in range(3) for i,a in enumerate([k*.785+.39*(j%2) for k in range(8)])];[S.limb((x+q*.62,y,z),(x+q*.62,y,z+2.0),.10,(128,88,58)) for q in(-1,1)];S.limb((x-.70,y,z+1.72),(x+.70,y,z+1.72),.09,(150,104,70));[S.box((.95,.80,.06),(x+q*.40,y,z+2.14),(176,84,64),ry(q*32)) for q in(-1,1)]
def bkt(S,p,s=1.,w=1):
    p=A(p,float);S.box((.30*s,.28*s,.30*s),p,(160,112,74),top=1.2);S.box((.34*s,.32*s,.05*s),p+A([0,0,.04*s]),(110,110,120));w and S.box((.30*s,.28*s,.03*s),p+A([0,0,.15*s]),(110,170,210))
def s3(S,t,u):
    h=t>HB;road(S,t,0);well(S,(.0,1.9,0));S.limb((0,1.9,1.70),(0,1.9,1.18),.03,(210,190,150));bkt(S,(.0,1.82,1.05+.03*sn(t*4)),1.0)
    for i,(w,x,y) in enumerate((('rn1',-1.0,1.35),('hic',1.0,1.35),('rn3',-1.25,2.5),('rn2',1.25,2.5))):bloke(S,w,(x,y,0),-x*22,eyes='wide' if i<2 else 'half',gaze=(-x*.6,-.2),brow='worried',mouth='o',sweat=4,hl=(-.16,-.62,1.2) if x>0 else (-.3,-.3,1.0),hr=(.16,-.62,1.2) if x<0 else (.3,-.3,1.0))
    if h:k=min(1.05,pop(t,HB,7));word(S,(0,.55,2.62),1.5*k,.56*k,'1 STOP',(70,120,170),(255,250,236),ry(-3));S.limb((0,.6,0),(0,.6,2.4),.0001+.02,(70,120,170)) if 0 else None
    return C((.5,-3.5,1.4),(0,-3.2,1.75),(0,1.2,1.35),(0,1.2,1.55),51,50,4,-2),HOT
def s4(S,t,u):
    h=t>HB;S.box((9,.1,6),(0,2.6,3),(150,120,96),ink=False,jit=0);S.box((9,10,.06),(0,0,-.03),(110,80,62),ink=False,jit=0);[S.box((1.0,.06,1.3),(x,2.52,2.4),(100,70,52)) for x in(-1.4,1.4)];[S.box((.84,.07,1.14),(x,2.50,2.4),(250,214,130),flag=1) for x in(-1.4,1.4)]
    bloke(S,'sul',(0,1.0,-.04),0,eyes='half',gaze=(0,0) if h else (0,.5),brow='sly' if h else 'flat',mouth='flat',hr=(.16,-.52,1.80) if h else (.42,-.55,1.25),hl=(-.40,-.55,1.20));S.box((2.6,.85,.09),(0,.35,.98),(130,82,54));S.box((2.5,.10,.95),(0,.02,.48),(104,66,46));S.box((.44,.34,.60),(-.52,.35,1.33),(190,220,236),top=.9);S.box((.40,.30,.42),(-.52,.33,1.26),(120,180,214));S.box((.30,.24,.10),(-.52,.35,1.68),(150,110,80));word(S,(-.52,.13,1.30),.38,.18,'MINE',CREAM)
    if h:S.box((.15,.14,.20),(.16,.34,1.83),(180,214,230),top=1.15)
    else:S.box((.15,.14,.20),(.42,.38,1.30),(180,214,230),top=1.15)
    return C((.3,-3.0,1.8),(0,-2.4,1.78),(0,.8,1.66),(0,.8,1.72),48,45,2,0),ROOM
# ---------------- 2. cuba
def s5(S,t,u):
    stadium(S,t,8,full=.9);h=t>HB;[bloke(S,w,(x,1.7,0),-x*16,eyes='half' if not h else 'wide',gaze=(-x*.7,0),brow='flat' if not h else 'up',mouth='flat',hl=(-.3,-.3,.95),hr=(.3,-.3,.95)) for w,x in(('rn1',-1.0),('rn2',1.0))];bloke(S,'crl',(0,.72,0),0,eyes='happy' if t<HB else 'open',gaze=(0,0) if t<HB+.3 else (0,.8),brow='up',mouth='grin' if t<HB else 'smile',hl=(-.50,-.20,1.9) if not h else (-.36,-.26,.78),hr=(.36,-.20,.78),head=(0,6 if h else 0,0))
    return (C((.3,-3.0,1.6),(0,-2.8,1.7),(0,.7,1.55),(0,.7,1.55),49,48,-3,0) if not h else C((-.3,-3.1,1.0),(.1,-2.8,1.05),(0,.7,1.02),(0,.7,1.02),52,50,4,-2)),DAYL
def s6(S,t,u):
    stadium(S,t,8,full=.9);h=t>HB;bloke(S,'crl' if not h else 'car',(0,.9,0),0,eyes='wide' if not h else 'happy',gaze=(.2,.9),brow='worried' if not h else 'up',mouth='wob' if not h else 'grin',hl=(-.40,-.24,1.5) if not h else (-.50,-.24,1.95),hr=(.40,-.24,1.5) if not h else (.50,-.24,1.95),head=(0,8 if not h else 0,0))
    bloke(S,'rn1',(1.02,1.05,-.34),-30,legs=False,eyes='open',gaze=(-.7,.5),brow='angry',mouth='flat',hl=('w',(.52,.52,.66)),hr=('w',(.60,.40,.74)));a=26*abs(sn(t*math.pi/BT))
    for g in(-1,1):R=ry(90+g*a*.55);S.box((.05,.04,.44),A([.36,.38,.62])+R@A([0,0,-.16]),(200,206,216),R,top=.3 if 0 else 1);S.box((.16,.04,.16),A([.36,.38,.62])+R@A([0,0,.16]),(60,60,70),R)
    if h:[S.box((.27,.30,.34),(q*.15+.10*q*min(1,(t-HB)*4),.60-.3*min(1,(t-HB)*4),lp(.5,.17,min(1,(t-HB)*6))),(96,84,76),ry(q*-14*min(1,(t-HB)*4)),name='leg') for q in(-1,1)]
    return C((-.3,-3.2,1.2),(.1,-3.0,1.3),(.15,.8,1.10),(.1,.8,1.18),51,50,-4,3),DAYL
def orchard(S,t,d=1.):
    road(S,0,0,w=.02,fence=0,trees=0,hz=0,d=d);S.box((30,20,.05),(0,6,0),dk_((150,176,96),d),ink=False,jit=0);[(tree(S,(x,y,0),1.35,dk_((112,150,84),d)),[S.box((.17,.14,.17),(x-.7+.36*k,y-.55,2.45+.34*((k*2)%3)),(196,70,54)) for k in range(5)]) for x,y in((-1.75,3.0),(1.75,3.2),(0,5.2),(-3.4,5.5),(3.4,5.5))]
def s7(S,t,u):
    orchard(S,t);h=t>HB;z=SPEC['car']['hip']+SPEC['car']['B'][2];m=int(t*7)%2
    bloke(S,'car',(0,.85,0),0,eyes='open' if not h else ('closed' if m else 'wide'),gaze=(.5,-.8) if not h else (0,0),brow='up' if not h else 'worried',mouth='smile' if not h else ('o' if m else 'wob'),hr=(.50,-.30,2.05) if not h else (.17,-.44,z+.16),hl=(-.34,-.44,1.05));apple(S,(.50,.50,2.22) if not h else (.14,.28,z+.20),1.25 if not h else 1.15,bite=h,worm=h);[apple(S,(-.30+.13*(i%2),.34,1.12+.12*(i//2)),.8,worm=i==0) for i in range(3)]
    if h:[S.box((.035,.02,.16),(-.32+.22*i,.1,2.25+.05*sn(t*7+i)),(150,190,90),ry(14*sn(t*8+i)),flag=2) for i in range(4)]
    return C((-.3,-2.9,1.5),(.05,-2.4,1.66),(0,.8,1.62),(0,.7,1.60),49,46,-3,2),DAYL
def s8(S,t,u):
    orchard(S,t);h=t>HB
    if not h:z=SPEC['car']['hip'];bloke(S,'car',(0,.85,0),0,eyes='wide' if t<.3 else 'closed',brow='worried',mouth='wob',sweat=4,lean=(20*min(1,t*4),4*sn(t*20)),hl=(-.10,-.46,1.0),hr=(.10,-.46,1.0));[S.box((.05,.03,.30),(q*.62+.05*sn(t*24),.6,1.05+.16*k),(150,190,90),ry(q*50),flag=2) for q in(-1,1) for k in(0,1)];return C((.2,-2.9,1.4),(0,-2.6,1.4),(0,.7,1.38),(0,.7,1.34),48,46,3,0),DAYL
    br=.02*sn(t*3.5);bloke(S,'car',(-.86,.85,.20),0,root=rz(0)@ry(84),eyes='closed',brow='flat',mouth='o' if sn(t*3.5)>0 else 'flat',hl=(-.10,-.50,1.0),hr=(.10,-.50,.96));apple(S,(.10,.20,.10),1.1,1,1);apple(S,(-.55,.15,.10),1.0)
    for i in range(3):a=((t-HB)*.7+i*.33)%1;word(S,(.42+.22*a,.3,1.05+1.3*a),.24+.20*a,.26+.20*a,'Z',(206,226,240),(70,110,160),ry(12*sn(t*2+i)))
    dx=((t-HB)*2.6);runr(S,'rn2',(-2.4+dx*1.7,2.3,0),t,26,2,eyes='wide',gaze=(0,.5),brow='up',mouth='flat');return C((.0,-3.0,1.3),(0,-2.9,1.2),(.1,.7,.98),(.1,.7,.98),51,50,0,0),DAYL
# ---------------- 3. dogs
def s9(S,t,u):
    h=t>HB;road(S,t,4.6);runr(S,'tau',(0,.95,0),t,0,1.2 if not h else 2,amp=40 if not h else 54,hop=.07 if not h else .13,eyes='open' if t<.5 else 'wide',gaze=(0,0) if t<.5 else (.9,-.1),brow='flat' if t<.5 else 'worried',mouth='flat' if t<.5 else ('o' if not h else 'yell'),sweat=1 if not h else 4)
    if t>.35:[dog(S,(x,lp(6.5,y,min(1,(t-.35)*2.4)),0),t,0,1.15,c,bark=1,i=i) for i,(x,y,c) in enumerate(((-.80,1.85,(150,104,66)),(.82,2.1,(96,84,84)),(.1,3.0,(206,170,120))))];dustp(S,(0,1.8,0),t,9,1.)
    return C((.4,-3.4,1.2),(-.1,-3.1,1.45),(0,1.0,1.4),(0,1.0,1.42),51,50,5,-4),HOT
def s10(S,t,u):
    h=t>HB;orchard(S,t);S.box((1.4,30,.03),(-2.6,6,.03),RD,rz(-16),ink=False,jit=0);S.limb((1.05,1.9,0),(1.05,1.9,2.5),.10,(128,88,58));x=lp(.15,-.55,min(1,t/1.3))
    R=ry(0);word(S,(.86,1.8,2.28),1.15,.42,'RACE >',CREAM,(190,46,42),ry(-3));word(S,(.98,1.82,1.80),.95,.36,'< DOGS',(150,104,66),(255,246,226),ry(4)) if h else None
    runr(S,'tau',(x,.95,0),t,-34,2,amp=54,hop=.14,eyes='wide',gaze=(.5,0),brow='worried',mouth='yell',sweat=4);[dog(S,(x+.72+.62*i,1.15+.25*i,0),t,-36,1.05,c,bark=1,i=i) for i,c in enumerate(((150,104,66),(96,84,84)))];dustp(S,(x+.9,.8,0),t,8,.8,1.);return C((.3,-3.6,1.7),(-.05,-3.4,1.55),(.1,1.0,1.38),(.05,1.0,1.38),52,51,-4,4),HOT
# ---------------- 4. the car
def s11(S,t,u):
    h=t>HB;road(S,t if not h else HB,2.4 if not h else 2.4);S.limb((1.12,1.5,0),(1.12,1.5,1.5),.10,(128,88,58));word(S,(1.02,1.42,1.55),.72,.56,'MILE|9',CREAM,(190,46,42))
    if not h:runr(S,'lor',(-.1,.85,0),t,0,1,eyes='open',gaze=(0,0),brow='flat',mouth='o',sweat=3)
    else:k=min(1,(t-HB)*6);bloke(S,'lor',(-.1,.85,0),0,eyes='closed' if int(t*6)%3 else 'wide',gaze=(0,0),brow='worried',mouth='yell' if t<HB+.5 else 'wob',sweat=4,lean=(14*k,-7*k),hl=(-.22,-.10,.74),hr=(.34,-.26,.95))
    return C((.4,-3.3,1.5),(0,-2.8,1.6),(.1,.9,1.5),(.1,.9,1.42),50,48,3,-3),HOT
def s12(S,t,u):
    h=t>HB;road(S,.3,0,w=7,fence=0)
    if not h:oldcar(S,(lp(2.9,.95,ea(t/.55)),2.1,0),t,0,sp=420*(1-min(1,t/.55)));a=lp(2.9,.95,ea(t/.55));bloke(S,'drv',(a+.28,2.05,.28),-16,legs=False,eyes='open',gaze=(-.5,0),brow='up',mouth='smile',hl=(-.24,-.5,1.1),hr=(.3,-.3,1.0));bloke(S,'lor',(-.66,.85,0),24 if t>.3 else 0,eyes='wide' if t>.3 else 'closed',gaze=(.8,0),brow='up' if t>.3 else 'worried',mouth='o' if t>.3 else 'wob',sweat=3,hl=(-.3,-.3,.95),hr=(.34,-.3,1.0));return C((-.3,-3.9,1.6),(0,-3.6,1.7),(.1,1.2,1.4),(.15,1.2,1.45),53,52,-3,0),HOT
    k=min(1,(t-HB)*6);ride(S,(-.35,1.35,0),t,0,sp=0);[S.box((.08,.04,.42),(.72+.95*cs(a),2.6,2.2+1.0*sn(a)),(255,206,60),ry(90-math.degrees(a)),flag=1,top=.3) for a in [j*.628+.2*int(t*8) for j in range(10)]] if k>.6 else None;return C((.2,-4.1,1.7),(.2,-3.7,1.8),(.15,1.2,1.5),(.2,1.2,1.56),53,51,3,-2),HOT
def s13(S,t,u):
    h=t>HB;road(S,.3,0,w=7,fence=0,trees=0);[tree(S,(((i*2.9+t*6.5)%14.5)-7.2,6.2,0),1.25) for i in range(5)];x=-.3+.05*sn(t*3);r=ride(S,(x,1.95,0),t,0,sp=760,face=dict(eyes='happy' if h else 'half'));dustp(S,(1.8,1.8,0),t,10,1.1,1.)
    for i,(w,o) in enumerate((('rn1',0.),('rn3',2.0),('hic',4.0))):X=((o+t*3.3)%6.)-3.;runr(S,w,(X,3.5,.25),t,-26,1,ph=.3*i,eyes='wide',gaze=(.2,.3),brow='worried',mouth='o',sweat=4)
    n=min(11,1+int(t*9));k=1+.1*hit(t);word(S,(0,1.2,2.95),1.55*k,.60*k,f'{n} MI.' if n>1 else '1 MI.',(70,120,170),(255,250,236),ry(-2));return C((-.2,-4.1,1.6),(.15,-3.9,1.8),(.05,1.2,1.6),(.1,1.2,1.68),53,52,-3,3),HOT
def s14(S,t,u):
    road(S,.3,0,w=7,fence=0);h=t>HB;j=(1 if t<.25 else .6 if t<.5 else .3) if not h else 0
    bloke(S,'drv',(-1.02,2.35,0),24,eyes='wide' if h else 'open',gaze=(.5,.3),brow='worried',mouth='o' if h else 'flat',hl=(-.3,-.3,1.9) if h else (-.3,-.4,1.1),hr=(.3,-.3,1.9) if h else (.3,-.4,1.1)) if h else None
    ride(S,(-.15,1.45,0),t if not h else HB,0,drv=not h,sp=200*j,arm=0,face=dict(eyes='wide' if not h else 'half',brow='worried' if not h else 'flat',mouth='o' if not h else 'flat',gaze=(-.6,0) if not h else (0,0)),b=0 if not h else -3,shake=3 if not h else 0)
    for i in range(7 if not h else 13):v=(t*1.1+i/13)%1;S.box((.22+.55*v,.05,.20+.46*v),(-1.45+.25*rnd(i)-.1*v,1.0,1.1+1.9*v),dk_((92,86,92),1+.3*(i%3)),ry(40*i+t*60),flag=2,lw=6)
    if h:a=min(1,(t-HB)*3.2);p=A([lp(-1.15,-1.35,a),lp(1.0,.10,a),.42+.5*math.sin(math.pi*a)*(a<1)]);owheel(S,p,rz(20*a)@rx(70*ea((t-HB-.2)*3.5)),1.,t*(a<1),600)
    return C((.4,-3.9,1.6),(.05,-3.5,1.65),(0,1.2,1.42),(0,1.2,1.42),52,50,4,-3),HOT
# ---------------- 5. first place
def s15(S,t,u):
    h=t>HB;stadium(S,t,9);gate(S,3.2,'FINISH',3.35);y=lp(3.0,.75,min(1,t/1.5));br=max(0,min(1,(t-HB+.05)*4));tape(S,1.75,1.25,0,2.9) if br<=0 else tape(S,y+.05,1.25,br,2.9,t);runr(S,'lor',(0,y,0),t,0,1 if not h else 1.6,arms=not h,**(dict(hl=(-.56,-.24,2.15),hr=(.56,-.24,2.15)) if h else {}),eyes='half' if not h else 'happy',brow='sly' if not h else 'up',mouth='smirk' if not h else 'grin')
    if h:[S.box((.11,.03,.08),(-1.5+3*random.Random(i).random(),1.05+1.3*random.Random(i+40).random(),3.4-((t*1.8+random.Random(i+9).random()*3.4)%3.4)),((206,58,50),(250,206,70),(70,120,170),(250,246,236))[i%4],ry(t*300+i*40),flag=2,lw=4) for i in range(34)]
    return C((-.4,-3.9,1.1),(.1,-3.5,1.6),(0,1.3,1.7),(0,1.0,1.75),54,51,-4,3),HOT
def s16(S,t,u):
    h=t>HB;stadium(S,t,8);fl=HB+.05<t<HB+.22;bloke(S,'ali',(-.50,.95,0),6,eyes='open' if not h else 'happy',gaze=(.4,0) if not h else (0,0),brow='up',mouth='smile',hl=(-.3,-.44,1.1),hr=(.26,-.50,1.25));bloke(S,'lor',(.50,.90,0),-6,eyes='half',gaze=(0,0),brow='sly',mouth='grin',hl=(-.30,-.40,1.0),hr=(.56,-.10,1.02))
    if t>HB and t<HB+.34:flash(S,(.0,-.2,2.75),.5*(1-(t-HB)*2.4),(255,250,220))
    l=dict(DAYL);l['col']=(1.5,1.46,1.34) if fl else DAYL['col'];return C((-.3,-3.2,1.7),(0,-2.9,1.8),(0,.8,1.72),(0,.8,1.78),50,48,-3,2),l
def s17(S,t,u):
    h=t>HB;stadium(S,t,8,jump=0);bloke(S,'lor',(-.05 if h else -.46,.80 if h else 1.2,0),0 if h else 8,eyes='wide' if not h else 'open',gaze=(.9,0) if not h else (0,0),brow='worried' if not h else 'up',mouth='wob' if not h else ('grin' if int(t*6)%2 else 'smile'),sweat=1 if not h else 4,hl=(-.3,-.3,1.0) if not h else (-.58,-.40,1.34),hr=(.3,-.3,1.0) if not h else (.58,-.40,1.34),head=(0,0,0 if not h else 5))
    if not h:bloke(S,'tra',(.55,.85,0),-10,eyes='open',gaze=(0,0) if t<.5 else (-.8,0),brow='angry',mouth=talk(t,9),hl=('w',(-.02,.42,1.62)),hr=(.34,-.4,1.1))
    else:[bloke(S,w,(x,1.9,0),-x*14,eyes='half',gaze=(-x*.6,0),brow='angry',mouth='flat',hl=(-.14,-.48,1.25),hr=(.14,-.48,1.18)) for w,x in(('sul',-1.0),('tra',1.0))]
    return C((.4,-3.0,1.7),(0,-2.6,1.78),(0,.8,1.72),(0,.8,1.72),48,46,3,-1),DAYL
# ---------------- 6. one problem
def s18(S,t,u):
    T1=3.05;road(S,t,.9,EVESKY,.86);q=t>T1;a=sn(t*3.4)*1.35;walk=t/BT*.25
    bloke(S,'hic',(.02+.06*a,.95,0),0,walk=walk,amp=20,eyes='half' if not q else ('wide' if int(t*3)%3 else 'half'),gaze=(0,0) if not q else (.7*sn(t*6),.5*cs(t*5)),brow='worried',mouth='o' if not q else 'wob',sweat=4,lean=(5,6*a),head=(0,0,-8*a),hl=(-.36,-.20,.86),hr=(.36,-.20,.86))
    for w,x,y_ in(('tra',-.96,18),('trb',.96,-18)):bloke(S,w,(x,1.35,0),y_,walk=walk+.3,amp=18,eyes='open',gaze=(-x*.6,0) if not (q and t>T1+1.2) else (0,0),brow='flat',mouth='flat' if x<0 else 'smile',hl=('w',(.44,.62,1.50)) if x>0 and q else None,hr=None)
    if q:poison(S,(.44,.50,1.36),1.35*min(1,max(.05,(t-T1)*5)),tilt=6*sn(t*3))
    def cm(u,t):k=ea((t-T1+.1)/1.5);return mixp((0,-3.8+.9*ea(t/T1),1.5),(.34,-1.9,1.72),k),mixp((0,.9,1.55+.10*ea(t/T1)),(.24,.7,1.62),k),lp(50,42,k),lp(-2,3,k)
    return cm,EVE
def s19(S,t,u):
    h=t>HB;S.box((9,9,.1),(0,1,.95),(150,104,70),ink=False,jit=0);[S.box((9,.03,.02),(0,-1+.34*i,1.005),(120,80,54),ink=False) for i in range(14)];c=(236,232,222)
    for i in range(4):S.box((1.06,1.06*.42,.26),(0,.16,1.14),c,rz(45*i),ink=False,jit=0);S.box((.92,.92*.42,.27),(0,.16,1.145),(214,226,190) if not h else (246,224,130),rz(45*i),ink=False,jit=0)
    k=min(1,t*2.6)
    if not h:poison(S,(.56,.42,1.78),1.5,tilt=-112*k);[S.box((.07,.07,.10),(.05+.05*rnd(i),.20,1.95-((t*2.6+i*.2)%.7)),(110,170,110),ry(20*i)) for i in range(4)] if t>.25 else None
    else:a=min(1,(t-HB)*6);egg(S,(-.30,.22,lp(2.3,1.72,a)),1.5);[S.box((.20,.18,.12),(q*.10-.02,.18,lp(1.66,1.34,min(1,(t-HB-.15)*5))),(255,196,60) if q>0 else (250,246,230),top=.8) for q in(1,)] if t>HB+.15 else None;S.limb((.62,.1,1.75),(.10+.16*cs(t*16),.16+.14*sn(t*16),1.25),.05,(206,210,220))
    return C((.1,-1.45,3.25),(0,-1.3,3.05),(.04,.26,1.20),(.04,.26,1.24),47,45,-4,4),ROOM
def s20(S,t,u):
    road(S,t,.9,EVESKY,.9);h=t>HB;z=SPEC['hic']['hip']+SPEC['hic']['B'][2];bloke(S,'hic',(0,.95,0),0,eyes='closed' if not h else 'wide',gaze=(0,0),brow='worried',mouth='o' if not h else ('yell' if t<HB+.35 else 'wob'),sweat=4,head=(0,-12,0) if not h else (0,0,6*sn(t*24)),hl=(-.34,-.2,.9),hr=(.34,-.2,.9),lean=(0,0))
    bloke(S,'trb',(.98,1.2,0),-22,eyes='half',gaze=(-.6,0),brow='flat',mouth='smile',hl=('w',(.34,.38,z+.42 if not h else 1.55)),hr=(.3,-.4,1.1));bloke(S,'tra',(-.98,1.2,0),22,eyes='open',gaze=(.6,0),brow='up',mouth='flat',hr=('w',(-.34,.38,1.5 if not h else z+.42)),hl=(-.3,-.4,1.1))
    poison(S,(.34,.34,z+.40) if not h else (.40,.34,1.42),1.0,tilt=-100 if not h else 0);p=(-.34,.34,1.34) if not h else (-.36,.34,z+.36);R=ry(0 if not h else 104);S.box((.20,.17,.34),A(p)+R@A([0,0,.17]),(150,84,44),R);S.box((.08,.08,.16),A(p)+R@A([0,0,.42]),(150,84,44),R);S.box((.18,.02,.16),A(p)+R@A([0,-.09,.15]),CREAM,R)
    if h and t<HB+.45:[S.box((.06,.03,.26),(q*.34,.4,z+.52+.16*k),(255,120,60),ry(q*(30+20*k)),flag=1,top=.2) for q in(-1,1) for k in(0,1)]
    return C((-.3,-3.2,1.7),(0,-3.0,1.86),(0,.8,1.72),(0,.8,1.78),50,48,-3,2),EVE
def s21(S,t,u):
    h=t>HB
    if not h:road(S,t,.9,EVESKY,.9)
    else:
        bg(S,(120,90,170),14);S.box((60,.1,30),(0,14.02,30),(120,90,170),ink=False,jit=0,flag=1);S.box((40,30,.1),(0,6,-.05),(90,150,120),ink=False,jit=0);[S.box((.42,.05,3.4),(3.0*cs(a)*.55,8,2.2+3.0*sn(a)*.9),((240,170,80),(110,190,170))[i%2],ry(90-math.degrees(a)),flag=1,top=.3) for i,a in enumerate([j*.393+t*1.1 for j in range(16)])]
        for i in range(5):a=t*1.6+i*1.257;p=(1.15*cs(a),1.5+.3*sn(a),2.05+.85*sn(a));(apple(S,p,1.5,1,1) if i%2 else egg(S,p,1.6))
        dog(S,(-.86,2.0,1.1+.1*sn(t*5)),t,20,.8,(230,120,170),happy=1);oldcar(S,(1.0,3.2,2.3+.1*sn(t*4)),t,0,(110,190,170),.45)
    bloke(S,'hic',(0,.9,0),0,eyes='half' if not h else 'wide',gaze=(0,0) if not h else (.8*sn(t*7),.8*cs(t*7)),brow='worried' if not h else 'up',mouth='wob' if not h else 'grin',sweat=4,lean=(0,7*sn(t*4)),head=(0,0,-9*sn(t*4)),hl=(-.40,-.3,.95 if not h else 1.5+.2*sn(t*6)),hr=(.40,-.3,.95 if not h else 1.5-.2*sn(t*6)));return C((.2,-2.9,1.7),(0,-2.4,1.8),(0,.8,1.72),(0,.8,1.78),49,48,-3,8 if h else 2),(EVE if not h else TRIP)
def s22(S,t,u):
    h=t>HB;road(S,t,1.0,EVESKY,.92);S.limb((.98,2.0,0),(.98,2.0,2.3),.10,(128,88,58));z=2.18;w=1.2+(.06*sn(t*9) if h else 0);word(S,(.72,1.9,z),w,.60,'FINISH|1 MILE' if not h else 'FINISH|20 MILES',CREAM,INK if not h else (190,46,42),ry(-3 if not h else 7*sn(t*6)))
    bloke(S,'hic',(-.45,.95,0),14,walk=t/BT*.25,amp=20,eyes='half' if not h else 'wide',gaze=(.7,-.3),brow='worried',mouth='o' if not h else 'yell',sweat=4,lean=(4,6*sn(t*3.4)),hl=(-.36,-.2,.9) if not h else (-.34,-.36,1.95),hr=(.36,-.2,.9) if not h else (.34,-.36,1.95));return C((-.3,-3.3,1.6),(.05,-3.0,1.8),(.05,1.0,1.62),(.05,1.0,1.75),50,48,-3,3),EVE
# ---------------- 7. carried
def s23(S,t,u):
    stadium(S,t,9.5,(250,206,150));gate(S,4.0,'FINISH',3.5,3.4);y=lp(3.3,.9,min(1,t/3.3));carry(S,t,y,.34,t>2.2)
    if y<1.8:tape(S,y-.25,1.45,min(1,(1.8-y)*3),3.2,t)
    else:tape(S,1.6,1.40,0,3.2)
    [bloke(S,w,(x,1.6+.9*i,.06*abs(sn(t*9+i))),-x*16,eyes='wide',brow='worried' if i else 'up',mouth='o',hl=(-.3,-.4,1.9),hr=(.3,-.4,1.9)) for i,(w,x) in enumerate((('sul',-1.75),('pho',1.75)))]
    return C((.5,-3.9,1.0),(-.1,-4.1,2.3),(0,1.9,1.6),(0,1.2,1.5),54,55,4,-4),HOT
def s24(S,t,u):
    h=t>HB;stadium(S,t,8);S.box((1.5,1.0,.44),(0,1.1,.22),(244,238,222),front=img('pod1',1.5,.44,(244,238,222),lambda im,d:txt(im,'1',.5,.52,int(im.height*.8),(190,46,42)),8),jit=0);a=sn(t*3);bloke(S,'hic',(0,1.0,.44),0,eyes='closed' if h else 'half',gaze=(.4*a,.2),brow='worried',mouth='o' if h else 'smile',sweat=3,lean=(2,6*a),head=(0,10 if h else 0,-8*a),hl=(-.38,-.1,.85),hr=(.38,-.1,.85));S.limb((-.13,.74,1.95),(0,.72,1.58),.035,(200,50,54));S.limb((.13,.74,1.95),(0,.72,1.58),.035,(200,50,54));coin(S,(0,.70,1.50),.13,GLD,rx(84))
    [bloke(S,w,(x,1.35,0),-x*12,eyes='open',gaze=(-x*.6,-.2),brow='worried',mouth='flat',**{('hr' if x<0 else 'hl'):('w',(x*.36,.98,1.60))}) for w,x in(('tra',-1.02),('trb',1.02))]
    return C((-.3,-3.3,1.7),(0,-3.0,1.85),(0,.9,1.80),(0,.9,1.86),50,49,-3,2),HOT
def podium(S,n,x=0,y=1.1,c=(244,238,222)):S.box((1.3,1.0,.36),(x,y,.18),c,front=img(('pod',n),1.3,.36,c,lambda im,d:txt(im,n,.5,.52,int(im.height*.8),(70,120,170)),8),jit=0)
def s25(S,t,u):
    h=t>HB
    if not h:orchard(S,t);bloke(S,'car',(0,.9,0),0,eyes='closed' if t<.35 else 'wide',brow='up',mouth='o',hl=(-.46,-.3,1.8),hr=(.46,-.3,1.8),head=(0,0,8 if t<.35 else 0));apple(S,(-.55,.3,.10),1.1,1);return C((.2,-2.9,1.4),(0,-2.6,1.5),(0,.8,1.38),(0,.8,1.42),49,47,2,0),DAYL
    stadium(S,t,8);podium(S,'4TH');bloke(S,'car',(0,1.0,.36),0,eyes='happy',brow='up',mouth='grin',hr=(.44,-.3,1.95),hl=(-.36,-.2,.85));apple(S,(.44,.66,2.48),1.3,1,1);return C((-.3,-3.2,1.5),(0,-2.8,1.6),(0,.9,1.55),(0,.9,1.56),49,47,-3,2),HOT
def s26(S,t,u):
    h=t>HB
    if not h:road(S,t,4.4);runr(S,'tau',(0,.95,0),t,0,2,amp=52,hop=.12,eyes='wide',gaze=(.9,0),brow='worried',mouth='yell',sweat=4);dog(S,(-.80,1.7,0),t,0,1.15,(150,104,66),bark=1);dog(S,(.84,1.9,0),t,0,1.15,(96,84,84),bark=1,i=1);return C((.3,-3.3,1.2),(0,-3.1,1.4),(0,1.0,1.38),(0,1.0,1.42),51,50,4,-2),HOT
    stadium(S,t,8);podium(S,'9TH');bloke(S,'tau',(0,1.0,.36),0,eyes='half',gaze=(-.4,.4),brow='up',mouth='smile',hl=(-.34,-.2,.95),hr=(.5,-.3,1.95));[dog(S,(x,.72,0),t,-x*14,1.05,c,run=0,sit=1,happy=1,i=i) for i,(x,c) in enumerate(((-.80,(150,104,66)),(.80,(96,84,84))))];return C((-.3,-3.4,1.5),(0,-3.1,1.6),(0,.9,1.48),(0,.9,1.48),50,49,-3,2),HOT
def s27(S,t,u):
    h=t>HB;road(S,.3,0,w=7,fence=0,hz=0);oldcar(S,(.95,2.9,0),0,0,sp=0,shake=0,flat=1,b=-2);bloke(S,'lor',(-.30,.95,0),6,eyes='half',gaze=(0,0) if .3<t<HB+.2 else (.6,0),brow='flat' if not h else 'sly',mouth='flat' if not h else 'smirk',hl=(-.34,-.2,.92),hr=(.34,-.2,.92))
    h and S.limb((.86,1.3,0),(.86,1.3,2.4),.10,(128,88,58))
    if h:k=min(1.05,pop(t,HB,7));word(S,(.66,1.2,2.28),1.12*k,.62*k,'BOSTON|1905',(70,120,170),(255,250,236),ry(-4))
    return C((.3,-3.3,1.6),(0,-3.0,1.7),(.1,1.0,1.55),(.1,1.0,1.62),50,49,2,0),DAYL
def s29(S,t,u):
    h=t>HB;stadium(S,t,9,(176,206,226));gate(S,3.3,'BOSTON',3.35);y=lp(3.0,.72,min(1,t/1.0));br=max(0,min(1,(1.75-y)*3));tape(S,1.75,1.25,0,2.9) if br<=0 else tape(S,y+.05,1.25,br,2.9,t);runr(S,'lor',(0,y,0),t,0,2,amp=50,arms=0,hl=(-.56,-.24,2.15),hr=(.56,-.24,2.15),eyes='happy' if int(t*4.5)%2 else 'wide',brow='up',mouth='yell' if int(t*6)%2 else 'grin',sweat=3);[bloke(S,w,(x,1.7,.08*abs(sn(t*9+x))),-x*12,eyes='wide',gaze=(-x*.5,.7),brow='up',mouth='o',hl=(-.3,-.44,1.3),hr=(.3,-.44,1.3)) for w,x in(('tra',-1.5),('pho',1.5))]
    if h:[S.box((.11,.03,.08),(-1.5+3*random.Random(i).random(),1.05+1.3*random.Random(i+40).random(),3.4-((t*1.8+random.Random(i+9).random()*3.4)%3.4)),((206,58,50),(250,206,70),(70,120,170),(250,246,236))[i%4],ry(t*300+i*40),flag=2,lw=4) for i in range(40)]
    return C((-.5,-3.9,1.0),(.1,-3.6,1.5),(0,1.3,1.6),(0,.9,1.62),54,51,-5,4),HOT
# ---------------- 8. the friend we all have
for w,n in(('mul','12'),('trn','47'),('dad','8')):SPEC['j'+w]={**SPEC[w],'no':n,'c':{'mul':(96,150,190),'trn':(236,130,90),'dad':(150,176,96)}[w],'short':(60,60,76) if w!='trn' else (70,50,90),'pc':SPEC[w]['sk'],'skirt':0,'hat':''};MPP_=w
import marathon as _M;_M.MPP=_M.MPP+('jmul','jtrn','jdad')
def s28(S,t,u):
    T1=4*BT;road(S,t,2.6,(170,210,230),fence=0);L=(('jmul',-.88,1.05),('jtrn',0,1.35),('jdad',.88,1.05))
    if t<T1:
        [runr(S,w,(x,y,0),t,0,1,ph=.25*i,eyes='half',gaze=(0,0),brow='worried',mouth='o',sweat=4) for i,(w,x,y) in enumerate(L)];S.limb((-1.5,4.2,0),(-1.5,4.2,4.1),.10,(240,240,240));S.limb((1.5,4.2,0),(1.5,4.2,4.1),.10,(240,240,240));word(S,(0,4.1,3.92),3.2,.64,'FUN RUN 5K',(70,120,170),(255,250,236));return C((.3,-3.4,1.4),(0,-3.2,1.65),(0,1.0,1.55),(0,1.0,1.6),51,50,3,-1),DAYL
    q=t-T1;x=lp(1.9,-.30,ea(q/.6));[runr(S,w,((-1.05,0.0,1.05)[i],3.0,0),t,0,1,ph=.25*i,eyes='wide' if q>.5 else 'half',gaze=(0,-.2),brow='angry' if q>.5 else 'worried',mouth='flat' if q>.5 else 'o',sweat=4) for i,(w,_,_) in enumerate(L)];qq,_=oldcar(S,(x,1.25,0),t,0,(70,160,170),1.,500,lamp=0);a=qq((1.05,-.05,0));bloke(S,'win',(a[0]-.38,a[1],a[2]+.34),-4,legs=False,eyes='happy' if q>.9 else 'half',gaze=(0,0),brow='sly',mouth='grin',hr=(.52,-.30,2.0+.08*sn(t*14)),hl=(-.38,-.44,1.02));S.box((.17,.16,.28),(a[0]-.76,a[1]-.50,a[2]+1.47),(250,246,236),top=1.15);S.limb((a[0]-.74,a[1]-.50,a[2]+1.61),(a[0]-.69,a[1]-.50,a[2]+1.83),.03,(206,58,50))
    dustp(S,(x+1.9,1.1,0),t,8,.8,1.);return C((-.2,-4.0,1.6),(.15,-3.5,1.75),(.1,1.2,1.52),(.15,1.2,1.62),53,50,-4,2),HOT
