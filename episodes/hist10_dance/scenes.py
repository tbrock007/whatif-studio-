"""The Dancing Plague : every shot. f(S,t,u) draws the scene at pose time t and returns camera(real u,real t) and light"""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../kit/paper'))
from plague import *
DAYL=dict(light=(-2.2,-3.8,5.4),col=(1.04,.98,.84),amb=(.46,.46,.50),ext=8.);HOT=dict(light=(-2.0,-3.8,5.4),col=(1.16,.98,.70),amb=(.44,.40,.40),ext=8.);EVE=dict(light=(-2.0,-3.6,5.0),col=(1.0,.74,.54),amb=(.40,.34,.44),ext=8.);NGT=dict(light=(-2.0,-3.8,5.2),col=(.74,.78,1.0),amb=(.30,.32,.46),ext=8.);ROOM=dict(light=(-1.8,-3.6,4.4),col=(1.04,.90,.70),amb=(.40,.37,.40),ext=6.)
def C(a,b,la,lb=None,f=44,f2=None,r=0,r2=None,e=ea):
    lb=la if lb is None else lb;f2=f if f2 is None else f2;r2=r if r2 is None else r2
    return lambda u,t:(mixp(a,b,e(u)),mixp(la,lb,e(u)),lp(f,f2,e(u)),lp(r,r2,e(u)))
def talk(t,s=8):return 'o' if int(t*s)%2 else 'flat'
BAD=dict(eyes='wide',brow='worried',mouth='wob',sweat=3);TIRED=dict(eyes='half',brow='worried',mouth='o',sweat=4)
def mob(S,t,L,amp=1.,**k):
    """(who,x,y) everybody on the same beat, every other one mirrored"""
    for i,(w,x,y) in enumerate(L):f=BAD if i%3 else TIRED;dance(S,w,(x,y,k.get('z',0)),t,-x*6,ph=4*(i%2),amp=amp,gaze=(.5*sn(t*3+i),0),**{**f,**k.get('face',{})})
ROWS=lambda n,x0,y0,dx=.78,dy=.85,w=4,seed=0:[(FOLK[(i*3+seed)%7],x0+dx*(i%w)+(.38 if (i//w)%2 else 0),y0+dy*(i//w)) for i in range(n)]
# ---------------- hook
def h1(S,t,u):
    town(S,t,8,EVESKY);mob(S,t,[('pm1',-.86,1.25),('pe2',.88,1.2),('pe3',-.42,2.1),('pm2',.48,2.15),('pm3',-1.35,2.4),('pe1',1.4,2.45)]);dance(S,'fra',(0,.55,0),t,0,gaze=(0,0),**BAD);return C((-.5,-3.9,.9),(.3,-3.1,1.5),(0,.9,1.5),(0,.7,1.66),54,47,-5,3),EVE
EVESKY=(226,150,104)
def h2(S,t,u):
    town(S,t,8,EVESKY);q=t-.0
    if t<.86:
        bloke(S,'pm2',(0,.5,0),0,eyes='wide',gaze=(0,0),brow='worried',mouth='wob',sweat=4,hl=(-.46,-.34,1.5),hr=(.46,-.34,1.5),lean=(0,7*stepq(t)[0]));mob(S,t,[('pe1',-1.0,1.6),('pm3',1.0,1.6),('pe3',.0,2.5)]);return C((.3,-2.1,1.9),(-.1,-1.7,1.86),(0,.4,1.80),(0,.4,1.88),44,40,5,-4),EVE
    mob(S,t,[('fra',0,.6),('pm1',-.9,1.1),('pe2',.9,1.1)]);return C((.2,-3.1,.42),(-.2,-2.5,.34),(0,.6,.52),(0,.6,.40),48,46,-4,4),EVE
def h3(S,t,u):
    town(S,t,13,EVESKY);L=ROWS(22,-2.0,.9,1.0,.92,5);mob(S,t,L);return C((0,-2.9,1.7),(0,-4.0,5.2),(0,1.2,1.6),(0,2.6,.9),48,54,0,-6),EVE
# ---------------- 1. one pair of feet
def s1(S,t,u):
    town(S,t,6.5);S.limb((-4,1.6,2.9),(4,1.6,2.7),.03,(104,70,48));[S.box((.5,.03,.55),(-1.5+.9*i,1.6,2.5-.03*i),((250,246,234),(206,120,90),(150,180,200),(250,246,234))[i],ry(4*sn(t*2+i))) for i in range(4)];S.box((.95,.5,.36),(-1.15,1.9,.2),WD);b=int(t*1.5)
    for i,(x,y) in enumerate(((.55,1.3),(1.05,2.1),(-.2,2.5))):w=.05*abs(sn(t*9+i));S.box((.30,.20,.22),(x,y,.24+w),(246,240,226),rz(20*i));S.box((.13,.13,.16),(x-.17,y-.05,.42+w),(246,240,226));S.box((.05,.05,.07),(x-.19,y-.06,.53+w),(206,50,46));S.box((.07,.05,.04),(x-.26,y-.07,.41+w),(240,170,60));S.box((.04,.04,.14),(x,y,.07),(240,170,60))
    return C((1.0,-4.0,3.0),(.3,-3.4,1.7),(0,3,1.8),(.2,3,.95),56,48,5,-2),DAYL
def s2(S,t,u):
    town(S,t,5.6,church=0);h=t>.86;x=.0
    if not h:S.box((1.0,.12,2.2),(0,2.3,1.1),(96,62,46));bloke(S,'fra',(x,lp(1.9,.75,ea(t*1.3)),0),0,walk=t*1.6,eyes='half',gaze=(0,0),brow='flat',mouth='flat')
    else:dance(S,'fra',(x,.75,0),t,0,eyes='wide',gaze=(0,-.6) if t<1.3 else (0,0),brow='up',mouth='o')
    bloke(S,'pe3',(-1.15,1.9,0),26,eyes='half' if not h else 'wide',gaze=(.8,0),brow='flat' if not h else 'up',mouth='flat',hl=(-.3,-.5,1.1),hr=(.2,-.55,1.15));return C((.6,-3.4,1.9),(0,-3.0,1.35),(0,.8,1.5),(0,.75,1.42),50,48,4,-3),DAYL
def s3(S,t,u):
    town(S,t,7);h=t>.86;dance(S,'fra',(.42,.95,0),t,-6,gaze=(-.5,-.2),**BAD);bloke(S,'hus',(-.58,.70,-.34 if h else 0),34,legs=not h,eyes='wide' if h else 'open',gaze=(.8,.2),brow='worried',mouth='yell' if h and int(t*7)%2 else 'o',sweat=2,hl=(-.02,-.56,1.50+.06*sn(t*16)) if h else (-.3,-.4,1.3),hr=(.12,-.56,1.50+.06*sn(t*16)) if h else (.44,-.5,1.6))
    if h:S.box((.34,.62,.26),(-.58,.78,.13),SPEC['hus']['pc'])
    return C((-.7,-3.4,1.4),(.1,-3.0,1.72),(0,.8,1.5),(0,.8,1.52),49,46,-4,3),DAYL
def s4(S,t,u):
    d=int(t/(BT*.5));night=d%2==1;sk=SKN if night else SKYD;town(S,t,7,sk,.62 if night else 1.);a=(t/(BT*.5))%1;S.box((.7,.05,.7),(-1.6+3.2*a,11,6.2+.8*math.sin(math.pi*a)),(244,240,214) if night else (255,214,90),ry(45+t*60),flag=1);dance(S,'fra',(0,.75,0),t,0,gaze=(0,0),**(BAD if t<.9 else TIRED));[S.box((.06,.05,.34),(-1.10+.10*i,.9,2.95),(250,246,234),flag=2) for i in range(min(6,d+1)) if 0]
    k=min(6,1+int(t/(BT*.5)));txt_(S,(0,1.5,2.90),1.15,.42,f'DAY {k}');return C((0,-3.6,1.5),(0,-3.1,1.72),(0,.8,1.68),(0,.8,1.78),49,46,0,0),(dict(NGT) if night else DAYL)
def txt_(S,p,w,h,s,c=(240,226,192),f=INK,R=None):card(S,p,w,h,('tp',s,c,f),c,lambda im,d:txt(im,s,.5,.53,int(min(im.height*.74,im.width*1.7/max(2,len(s)))),f),R=R,flag=1)
# ---------------- 2. it spreads
def s5(S,t,u):
    town(S,t,7);dance(S,'fra',(0,1.5,0),t,0,gaze=(0,0),**TIRED);n=int(t/BT)
    for i,(w,x,y) in enumerate((('pm2',-.84,.95),('pe1',.86,.95),('pm1',-1.35,1.95))):
        if n>i:dance(S,w,(x,y,0),t,-x*6,ph=4*(i%2),eyes='wide',gaze=(0,-.7),brow='up',mouth='o')
        else:bloke(S,w,(x,y,0),-x*16,eyes='open',gaze=(-x*.7,0),brow='up',mouth='flat',hl=(-.2,-.52,1.15),hr=(.2,-.52,1.15))
    return C((-.5,-3.6,1.3),(.2,-3.5,1.6),(0,1.0,1.5),(0,1.0,1.56),50,51,-4,3),DAYL
def s6(S,t,u):
    town(S,t,9);n=7 if t<.44 else 11 if t<.88 else 16;L=ROWS(n,-1.35,.75,.86,.85,4);mob(S,t,L);return C((.3,-3.2,1.5),(0,-3.9,3.2),(0,1.2,1.6),(0,1.9,1.25),48,53,4,-3),DAYL
def s7(S,t,u):
    town(S,t,8);h=t>.86;dance(S,'pm1',(0,.75,0),t,0,hl=(-.16,-.60,.92),hr=(.16,-.60,.92),**{**BAD,'gaze':(0,-1),'eyes':'wide'});[S.limb((q*.16,.15,.92),(q*.17,.40,.55),.05,(214,190,140)) for q in(-1,1)]
    for i,(w,x,y) in enumerate((('pe2',-1.0,1.5),('pm3',1.0,1.5),('pe3',0.0,2.4))):dance(S,w,(x,y,0),t,-x*6,ph=4*(i%2),gaze=(0,-.6),**BAD)
    return (C((.4,-2.9,1.9),(0,-2.6,1.85),(0,.6,1.75),(0,.6,1.78),45,44,-3,0) if not h else C((-.1,-2.3,.62),(.1,-1.9,.50),(0,.7,.55),(0,.7,.46),48,46,3,-4)),DAYL
def s8(S,t,u):
    town(S,t,17,EVESKY);L=ROWS(40,-2.5,.9,.92,.88,6);L=[q for i,q in enumerate(L) if i<8+int(t*26)];mob(S,t,L);return C((0,-3.2,2.2),(.3,-4.6,7.2),(0,1.5,1.5),(0,3.6,.5),48,56,0,-8),EVE
def s9(S,t,u):
    town(S,t,8,EVESKY);a=82*ea((t-.66)*2.8);mob(S,t,[('pe1',-1.05,1.5),('pm3',1.15,1.5),('pe3',.1,2.3),('pm4',-.7,2.9)]);bloke(S,'pm2',(-1.05,.72,.16*ea((t-.6)*3)),6,root=ry(a),eyes='half' if t<.75 else 'x',gaze=(0,.4),brow='worried',mouth='o',sweat=4,hl=(-.5,-.3,1.3),hr=(.5,-.3,1.3),lean=(0,6*stepq(t)[0]*(t<.7)))
    if t>.98:puff(S,(-1.0,.35,.0),t-.98,5,.45,(206,186,150),-1.)
    return C((.4,-3.8,1.7),(.1,-3.6,1.3),(0,.9,1.5),(.1,.8,1.0),51,49,4,-3),EVE
# ---------------- the cure
def study(S,d=1.):
    S.box((9,.1,6),(0,2.5,3),dk_((130,110,92),d),ink=False,jit=0);S.box((9,9,.06),(0,0,-.03),dk_((104,80,64),d),ink=False,jit=0);[S.box((.16,.10,6),(x,2.42,3),dk_(BEAM,d)) for x in(-2.0,2.0)];S.box((2.3,.3,.08),(0,2.2,2.75),WD);[S.box((.12+.04*(i%3),.2,.38+.08*(i%2)),(-1.0+.19*i,2.2,2.99),((130,60,54),(70,96,110),(150,120,70),(90,70,100))[i%4]) for i in range(11)];S.box((.95,.05,1.2),(-1.25,2.4,1.7),(150,190,210),flag=1);S.box((.06,.08,1.2),(-1.25,2.36,1.7),BEAM);S.box((.95,.08,.06),(-1.25,2.36,1.7),BEAM)
def s10(S,t,u):
    study(S);h=t>.86;bloke(S,'may',(-.60,.95,0),18,eyes='wide',gaze=(.7,0),brow='worried',mouth=talk(t,7) if not h else 'flat',sweat=3,hl=(-.4,-.5,1.5),hr=(.34,-.62,1.6))
    for i,(x,y) in enumerate(((.62,1.0),(1.25,1.6))):bloke(S,'dok',(x,y,0),-18,eyes='half' if not h else 'open',gaze=(-.6,0) if not h else (0,.6),brow='flat' if not h else 'up',mouth='flat',hr=(.20,-.58,1.60) if h else (.3,-.5,1.1),hl=(-.25,-.55,1.15))
    return C((-.5,-3.2,1.7),(.35,-2.9,1.85),(0,.8,1.6),(.15,.8,1.75),50,46,-3,2),ROOM
def s11(S,t,u):
    study(S);h=t>.86;bloke(S,'dok',(0,.85,0),0,eyes='half' if not h else 'wide',gaze=(0,0),brow='flat' if not h else 'up',mouth='flat' if not h else 'grin',hl=(-.3,-.5,1.1) if not h else (-.60,-.60,1.30),hr=(.18,-.66,1.72) if not h else (.60,-.60,1.30));bloke(S,'may',(-1.2,1.7,0),24,eyes='open' if not h else 'wide',gaze=(.8,0),brow='worried',mouth='flat' if not h else 'o')
    if h:k=max(.01,bk((t-.88)*6));txt_(S,(.02,.1,1.32),1.30*k,.46*k,'DANCE IT OUT',(240,226,192),(190,46,42),ry(-3))
    return C((.4,-2.9,1.6),(0,-2.6,1.82),(0,.7,1.75),(0,.7,1.72),45,48,3,-1),ROOM
# ---------------- 3. the band
BND=(('pm3','drum',-1.05,1.55),('pe2','fiddle',-.10,1.25),('pm4','pipe',.72,1.5),('pm1','horn',1.45,1.9))
def band(S,t,z=.61,L=BND,face=None,**k):
    for i,(w,inst,x,y) in enumerate(L):player(S,w,(x,y,z),t,inst,-x*8,ph=0,eyes='happy' if int(t*2.25+i)%2 else 'open',brow='up',mouth='grin',**k)
def s12(S,t,u):
    town(S,t,8);k=min(1,t/.55)
    stage(S,1.5,4.0,.55)
    for i in range(6):a=bk((t-.09*i)*3.2);z=lp(3.4,.64,min(1,a)) if t<.09*i+.34 else .62;S.box((.60,2.0,.07),(-1.65+.66*i,1.45,z),dk_((196,140,90),1-.05*(i%2)))
    for i,(w,x,y) in enumerate((('hus',-.84,.1),('pm2',.84,.1))):q,f=stepq(t,0);bloke(S,w,(x,y,0),-x*16,eyes='open',gaze=(0,-.4),brow='angry',mouth='flat',hr=('w',(x*.62+.1,-.42,lp(1.0,1.75,min(1,f*1.6)))),hl=(-.3,-.5,1.1));S.box((.30,.13,.14),(x*.62+.1,-.50,lp(1.02,1.90,min(1,f*1.6))),(120,126,138))
    return C((.9,-4.0,2.6),(-.2,-3.9,1.9),(0,1.0,1.3),(0,1.1,1.55),54,50,5,-3),DAYL
def s13(S,t,u):
    town(S,t,8);stage(S,1.5,4.2,.55);band(S,t);notes(S,t,(.0,.9,3.0),4);return C((-.9,-3.4,1.1),(.3,-3.3,1.9),(.1,1.2,1.9),(.1,1.2,2.05),55,50,-6,4),HOT
def s14(S,t,u):
    town(S,t,8);stage(S,1.3,4.2,.55);h=t>.86
    for i,(w,x,y) in enumerate((('pm4',-.95,1.1),('pe2',0,.85),('pm2',.95,1.1))):dance(S,w,(x,y,.61),t,0,ph=0,amp=1.25,eyes='happy' if (i+int(t*2.25))%2 else 'open',gaze=(0,0),brow='up',mouth='grin')
    if h:[S.box((.13,.05,.13),(-1.0+.4*i,.2,3.2-((t-.86)*2.2+i*.21)%2.2),(236,196,84),ry(t*300+i*40),flag=2) for i in range(6)]
    return C((.7,-3.7,1.2),(-.2,-3.3,1.8),(0,1.0,1.85),(0,1.0,1.98),53,48,5,-4),HOT
def s15(S,t,u):
    town(S,t,8);n=int(t/BT);L=(('pe1',-.90,.75),('pm1',.0,.6),('pe3',.90,.75),('hus',-.45,1.6),('may',.5,1.65))
    for i,(w,x,y) in enumerate(L):
        if n>=(2,1,3,2,3)[i]:dance(S,w,(x,y,0),t,0,ph=4*(i%2),eyes='wide',gaze=(0,-.8) if t<1.5 else (0,0),brow='worried',mouth='wob' if i%2 else 'yell',sweat=1)
        else:k=abs(sn(math.pi*t*2.25));bloke(S,w,(x,y,0),0,eyes='happy',brow='up',mouth='grin',hl=(-.10-.14*k,-.58,1.42),hr=(.10+.14*k,-.58,1.42),head=(0,0,5*sn(t*7)))
    return C((-.4,-3.3,1.9),(.2,-3.6,1.55),(0,.9,1.6),(0,.9,1.55),50,51,-4,4),HOT
def s16(S,t,u):
    town(S,t,16,EVESKY);stage(S,5.0,4.6,.9);band(S,t,.96,[(w,i,x,y+3.5) for w,i,x,y in BND]);L=[q for q in ROWS(24,-2.1,.7,.95,.86,5)];mob(S,t,L,1.25);return C((.6,-3.6,1.6),(-.3,-4.6,4.6),(0,1.5,1.6),(0,3.0,1.3),50,56,6,-6),HOT
def s17(S,t,u):
    town(S,t,8,(150,96,104),.72);h=t>.86
    for i,(w,x,y) in enumerate((('pe3',-.98,1.9),('pm3',1.0,1.9),('pe1',0,2.6))):dance(S,w,(x,y,0),t,0,ph=4*(i%2),amp=.8,gaze=(0,-.5),**TIRED)
    for i,x in enumerate((-.72,0,.72)):
        S.box((.24,.40,.16),(x-.14,.45,.08),(96,66,50),rz(6));S.box((.24,.40,.16),(x+.14,.45,.08),(96,66,50),rz(-8))
        if h:S.box((.08,.08,.34),(x,.72,.17),(250,246,230));S.box((.08,.05,.16),(x,.72,.43+.02*sn(t*20+i)),(255,206,90),flag=3)
    bloke(S,'hus',(-.0,1.35,0),0,eyes='closed' if h else 'half',gaze=(0,-.8),brow='worried',mouth='frown',hl=(-.14,-.56,1.15),hr=(.14,-.56,1.15));return C((.3,-3.3,1.9),(0,-2.9,1.25),(0,.8,1.4),(0,.8,.84),49,50,3,0),EVE
# ---------------- 4. the turn
def s18(S,t,u):
    T1=2.55;town(S,t,9,EVESKY,.8);stage(S,3.6,4.4,.55);band(S,t*.0+.05 if t>T1 else t,.61,[(w,i,x,y+2.1) for w,i,x,y in BND]);sl=max(0,1-t/2.2)
    for i,(w,x,y) in enumerate((('may',-.50,.75),('dok',.50,.75))):bloke(S,w,(x,y,0),-x*6,eyes='half' if t<T1 or i==0 else 'open',gaze=(0,0) if t<.9 or t>T1+.5 else (-x*1.5,0) ,brow='flat' if i==0 or t<T1 else 'worried',mouth='flat' if t<T1+1.0 else ('flat','wob')[i],hl=(-.28,-.48,1.05),hr=(.28,-.48,1.05),head=(0,0,0))
    [dance(S,w,(x,2.2,0),t,0,ph=4*(i%2),**TIRED) for i,(w,x) in enumerate((('pe2',-1.35),('pm2',1.4)))]
    return (lambda u,t:(mixp((0,-3.8,1.7),(0,-3.1,1.78),ea(t/T1)) if t<T1 else mixp((.30,-2.3,1.9),(.44,-1.75,1.96),ea((t-T1)/2.7)),(0,.8,1.72) if t<T1 else (.46,.7,1.97),lp(49,46,ea(t/T1)) if t<T1 else 40,0)),EVE
# ---------------- 5. new plan
def s19(S,t,u):
    town(S,t,8);h=t>.86;stage(S,2.2,4.2,.55);band(S,t if not h else .86,.61,[(w,i,x,y+.7) for w,i,x,y in BND],) if not h else [bloke(S,w,(x,y+.7,.61),-x*8,eyes='wide',gaze=(0,-.3),brow='up',mouth='o',hl=(-.3,-.4,1.9),hr=(.3,-.4,1.9)) for w,i,x,y in BND]
    bloke(S,'may',(0,.35,0),0,eyes='open',brow='angry',mouth='yell' if h and t<1.5 else 'flat',hr=(.30,-.68,1.72) if h else (.40,-.3,1.9),hl=(-.30,-.5,1.1))
    if h:k=max(.01,bk((t-.86)*7));txt_(S,(.02,.0 if 0 else -.45,1.30),1.25*k,.62*k,'NO MUSIC',(240,226,192),(190,46,42),ry(-4))
    return C((.5,-3.7,1.3),(0,-3.3,1.72),(0,.8,1.75),(0,.6,1.82),52,47,4,-2),DAYL
def s20(S,t,u):
    S.box((9,.1,6),(0,2.8,3),(214,196,160),ink=False,jit=0);[S.box((.16,.10,6),(x,2.72,3),BEAM) for x in(-1.9,0,1.9)];S.box((9,9,.06),(0,0,-.03),(150,110,80),ink=False,jit=0);[S.box((.34,.04,.42),(-1.9+.42*i,2.3,3.15-.10*sn(i/9*math.pi)),((250,246,234),(236,150,170),(250,206,90))[i%3],ry(4*sn(t*3+i))) for i in range(10)]
    [bloke(S,w,(x,1.1,0),-x*10,eyes='half',gaze=(x*2.0,0) if t<1.2 else (0,0),brow='flat',mouth='flat',hl=(-.14,-.56,1.15),hr=(.14,-.56,1.15)) for w,x in(('brd',-.42),('pm2',.42))];a=int(t/BT)%2;player(S,'pe3',(1.28,1.7,0),t,'fiddle',-16,eyes='half',brow='flat',mouth='flat');[bloke(S,w,(x,1.9,0),14,eyes='half',gaze=(.6,0),brow='flat',mouth='flat') for w,x in(('dok',-1.3),)]
    return C((-.4,-3.2,1.7),(.1,-3.0,1.72),(0,.9,1.6),(.05,.9,1.66),49,48,-2,1),ROOM
def s21(S,t,u):
    town(S,t,9);x=lp(1.0,-.3,ea(t*.6));wagon(S,(x,1.3,0),t*(.3 if t<.9 else 1),1.15);[dance(S,w,(x-.95+.95*i,1.45,.76),t,0,ph=4*(i%2),amp=.9,gaze=(0,0),**(BAD if i%2 else TIRED)) for i,w in enumerate(('pe1','pm1','pe2'))];bloke(S,'hus',(x-1.9 if 0 else -1.35,.55,0),30,eyes='half',gaze=(.6,0),brow='angry',mouth='flat',hl=(-.2,-.6,1.3),hr=(.3,-.6,1.4)) if t<.9 else None
    return C((.6,-4.3,1.4),(-.2,-4.0,1.9),(0,1.2,1.5),(0,1.2,1.72),54,52,4,-4),DAYL
def s22(S,t,u):
    h=t>.86;bg(S,(180,214,224),20);S.box((70,.1,24),(0,20.02,30.9),(180,214,224),ink=False,jit=0,flag=1);S.box((46,40,.1),(0,10,-.05),(124,160,92),ink=False,jit=0);S.box((16,1.6,.03),(0,1.2,.02),(190,160,116),ink=False,jit=0);[S.box((5+i,1.0,2.0+.5*i),(-6+4.5*i,13+i,.8),dk_((104,146,92),1-.06*i),top=.35) for i in range(4)];x=(t*2.4)%2.6
    [(S.limb((-5.2+2.6*i+x,4.0,0),(-5.2+2.6*i+x,4.0,1.5),.22,(110,76,54)),S.box((1.2,.9,1.3),(-5.2+2.6*i+x,4.0,2.2),(92,140,84),top=.5)) for i in range(5)];wagon(S,(.62,1.3,0),t,1.0);[dance(S,w,(-.22+.84*i,1.45,.66+.05*abs(sn(t*16))),t,0,ph=4*(i%2),amp=.9,gaze=(0,0),**TIRED) for i,w in enumerate(('pm3','fra','pe3'))]
    for i,(c) in enumerate(((150,104,70),)):S.box((1.0,.42,.52),(-1.42,1.3,.98+.03*sn(t*14)),c);S.box((.30,.26,.52),(-1.89,1.3,1.42),c,ry(-28));S.box((.40,.24,.24),(-2.13,1.3,1.62),c,ry(14));[S.limb((-1.42+q,1.15,.8),(-1.42+q+.22*sn(t*14+k),1.15,.05),.11,dk_(c,.85)) for k,q in enumerate((-.38,-.28,.30,.40))]
    return C((-1.4,-4.9,1.3),(-.4,-5.1,1.9),(-.22,1.2,1.45),(-.16,1.2,1.5),55,55,-4,3),DAYL
def shrine(S,d=1.):
    S.box((9,.1,8),(0,3.2,4),dk_((150,140,130),d),ink=False,jit=0);S.box((9,9,.06),(0,0,-.03),dk_((120,108,98),d),ink=False,jit=0);S.box((1.7,.1,2.9),(0,3.1,2.9),dk_((240,206,120),d),top=.7,flag=1);S.box((.12,.12,2.9),(0,3.0,2.9),dk_((90,80,76),d));[S.box((1.5,.12,.12),(0,3.0,z),dk_((90,80,76),d)) for z in(2.2,3.4)];[S.box((.5,.5,6),(q*1.9,2.7,3),dk_((176,166,152),d)) for q in(-1,1)];S.box((2.0,.8,.95),(0,2.3,.47),dk_((196,184,166),d))
    for i in range(6):S.box((.09,.09,.28+.07*(i%2)),(-.8+.32*i,2.15,1.08),(250,246,230));S.box((.08,.05,.15),(-.8+.32*i,2.12,1.32+.04*(i%2)),(255,206,90),flag=3)
def s23(S,t,u):
    shrine(S);h=t>.86
    if not h:bloke(S,'prs',(.52,1.0,0),-20,eyes='half',gaze=(-.5,-.3),brow='up',mouth=talk(t,5),hl=(-.28,-.66,1.42),hr=(.14,-.66,1.42));S.box((.50,.34,.24),(.22,.34,1.44),WD);dance(S,'pe2',(-.62,1.0,0),t,16,amp=.7,gaze=(.5,0),**TIRED);return C((-.5,-3.2,1.7),(.1,-2.9,1.75),(0,.9,1.55),(0,.9,1.6),49,46,-3,2),ROOM
    k=bk((t-.86)*5);[redshoe(S,(q*.30,.62,.64+.07*abs(sn(t*5))),1.75*max(.01,min(1.05,k)),rz(q*10)) for q in(-1,1)];S.box((1.7,1.0,.60),(0,.7,.30),(196,184,166));return C((.5,-2.7,1.7),(0,-2.35,1.40),(0,.7,1.05),(0,.7,.98),47,44,4,-2),ROOM
def s24(S,t,u):
    shrine(S,1. if t<.9 else 1.06);h=t>.86;P_=(('pe2',-.92,1.2),('fra',0,.85),('pm1',.92,1.2))
    for i,(w,x,y) in enumerate(P_):
        if not h:r=dance(S,w,(x,y,0),t,0,ph=4*(i%2),amp=1-.6*t,gaze=(0,-.6),**TIRED)
        else:bloke(S,w,(x,y,0),0,eyes='wide' if t<1.35 else 'closed',gaze=(0,-.9) if t<1.1 else (0,0),brow='up',mouth='o' if t<1.35 else 'smile',hl=(-.3,-.4,1.0),hr=(.3,-.4,1.0))
        if h:[redshoe(S,(x+q*.15,y-.10,.02),.92) for q in(-1,1)]
    return C((0,-3.9,1.4),(0,-3.5,1.5),(0,1.0,1.4),(0,1.0,1.38),50,49,0,0),ROOM
# ---------------- 6. why
def s25(S,t,u):
    bg(S,(70,84,110),5);S.box((9,9,.06),(0,0,-.03),(90,80,84),ink=False,jit=0);h=t>.86
    S.box((3.2,.14,2.5),(0,2.6,2.55),WD);S.box((3.0,.1,2.3),(0,2.52,2.55),(54,84,74));[txt_2(S,(x,2.45,z),s_) for x,z,s_ in((-.90,3.02,'1518'),(.90,3.02,'400'),(0,2.0,'???'))]
    for i,(w,x) in enumerate((('dea',-.72),('doc',.72))):bloke(S,w,(x,.95,0),-x*10,hat='',eyes='half' if not h else 'wide',gaze=(0,.6) if not h else (0,0),brow='worried',mouth='flat',hr=(.20,-.60,1.74) if i==0 else (.62,-.4,1.55),hl=(-.25,-.5,1.1) if i==0 else (-.62,-.4,1.55))
    return C((.5,-3.1,1.7),(0,-2.9,1.85),(0,.9,1.8),(0,.9,1.98),50,50,4,-2),ROOM
def txt_2(S,p,s):card(S,p,.9,.52,('chk',s),(54,84,74),lambda im,d:txt(im,s,.5,.52,int(im.width*(.36 if len(s)>3 else .44)),(240,240,226)),flag=1,lw=2)
def s26(S,t,u):
    town(S,t,8,(120,120,136),.7);h=t>.86;k=math.exp(-max(0,t-.88)*3);bloke(S,'fra',(0,.8,0),0,eyes='half' if not h else 'wide',gaze=(0,0),brow='flat' if not h else 'worried',mouth='flat' if not h else 'wob',sweat=0 if not h else 4,hl=(-.3,-.4,1.0) if not h else (-.30,-.34,1.98),hr=(.3,-.4,1.0) if not h else (.30,-.34,1.98),head=(0,0,0 if not h else 5*sn(t*26)))
    if h:[S.box((.10,.04,.55+.2*(i%2)),(1.0*cs(a),1.0,2.05+.78*sn(a)),(255,92,72),ry(90-math.degrees(a)),flag=1,top=.3) for i,a in enumerate([j*.52+.05*int(t*12) for j in range(12)])]
    return C((.2,-3.2,1.7),(0,-2.2,1.95),(0,.8,1.6),(0,.7,1.92),48,42,-2,4),(DAYL if not h else HOT)
def s27(S,t,u):
    town(S,t,8,(150,140,140),.8);h=t>.86
    if not h:bloke(S,'pm3',(-.55,.9,0),12,eyes='half',gaze=(.4,-.9),brow='worried',mouth='frown',hl=(-.16,-.62,1.2),hr=(.3,-.62,1.2));S.box((.62,.50,.16),(-.50,.28,1.22),(176,130,90),top=1.2);S.box((.12,.10,.08),(-.46,.24,1.32),(214,170,110));bloke(S,'pe3',(.62,1.0,0),-14,eyes='half',gaze=(0,0),brow='worried',mouth='wob',hl=(-.2,-.5,1.1),hr=(.10,-.50,1.66))
    else:mob(S,t,[('pe2',-.92,1.1),('pm3',0,.75),('pe3',.92,1.1),('pm1',-.5,2.0),('pe1',.5,2.0)],1.3,face=dict(eyes='wide',mouth='yell',brow='worried'))
    return C((-.4,-3.3,1.5),(.1,-3.2,1.7),(0,.9,1.5),(0,.9,1.6),49,49,-3,3),DAYL
def s28(S,t,u):
    h=t>.86
    if not h:study(S);bloke(S,'dok',(0,.85,0),0,eyes='half',gaze=(0,0),brow='up',mouth=talk(t,8),hr=(.16,-.66,1.75),hl=(-.3,-.5,1.1));return C((.3,-2.8,1.7),(0,-2.5,1.85),(0,.7,1.78),(0,.7,1.90),45,43,-2,1),ROOM
    town(S,t,7);dance(S,'fra',(.45,.85,0),t,-4,amp=1.2,eyes='half' if t<1.3 else 'happy',gaze=(-.9,0),brow='sly',mouth='smirk' if t<1.3 else 'grin');bloke(S,'hus',(-.72,1.0,0),16,eyes='half',gaze=(.7,0),brow='angry',mouth='frown',hl=(.10,-.48,1.22),hr=(-.06,-.52,1.16));return C((-.3,-3.2,1.6),(0,-3.0,1.7),(0,.9,1.55),(0,.9,1.6),48,46,3,-2),DAYL
def s29(S,t,u):
    T1=4*BT;S.box((9,.1,6),(0,4.2,3),(96,70,110),ink=False,jit=0);S.box((9,12,.06),(0,0,-.03),(120,84,64),ink=False,jit=0);[S.box((.62,.62,.03),(-1.55+.62*(i%6),.2+.62*(i//6),.02),((250,206,120),(206,90,110),(120,150,190))[(i+i//6+int(t*2.25))%3],flag=1) for i in range(30)];[S.box((.10,.06,.10),(-2.6+.44*i,4.0,3.6-.24*math.sin(math.pi*((i*.44)%1.3)/1.3)),(255,240,190),flag=1) for i in range(13)]
    for i,(w,x,y) in enumerate((('dad',-1.35,2.7),('gra',-.52,3.1),('sis',.52,3.1),('mul',1.35,2.7))):bloke(S,w,(x,y,-.30),-x*10,eyes='half' if t<T1 else 'wide',gaze=(-x*.5,-.2),brow='flat' if t<T1 else 'up',mouth='flat',hl=(-.24,-.5,1.1),hr=(.24,-.5,1.1));S.box((.9,.7,.06),(x*1.02,y-.55,.78),(250,246,236));S.box((.84,.62,.75),(x*1.02,y-.55,.38),(240,232,220))
    if t>=T1-.3:dance(S,'trn2',(0,.8,0),t,0,amp=1.35,eyes='happy' if int(t*2.25)%2 else 'closed',brow='up',mouth='grin')
    else:S.box((.0001,.0001,.0001),(0,0,-5),INK)
    return (lambda u,t:(mixp((.6,-4.0,2.6),(.0,-3.9,2.1),ea(t/T1)) if t<T1 else mixp((-.3,-3.5,1.2),(.1,-3.0,1.6),ea((t-T1)/1.7)),(0,2.0,1.3) if t<T1 else (0,.8,1.5),52 if t<T1 else 50,lp(4,-1,ea(t/T1)) if t<T1 else lp(-4,2,ea((t-T1)/1.7)))),dict(light=(-2.0,-3.8,5.2),col=(1.08,.90,.84),amb=(.42,.38,.48),ext=7.)
