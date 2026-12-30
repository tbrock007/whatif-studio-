"""Violet Jessop : every shot. f(S,t,u) draws the scene at pose time t and returns camera(real u,real t) and light."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../kit/paper'))
from sea import *
W_=(255,250,236);Y_=(255,206,60);R_=(255,92,72);G_=(120,226,214)
WARM=dict(light=(-2.2,-3.2,4.4),col=(.95,.76,.54),amb=(.40,.35,.38));DAY=dict(light=(-2.4,-3.4,4.6),col=(.92,.86,.74),amb=(.46,.45,.45),ext=6.);COLD=dict(light=(-2.6,-3.4,4.6),col=(.62,.70,.95),amb=(.42,.46,.62),ext=6.,bg=(.08,.12,.28));DAWN=dict(light=(-2.4,-3.2,3.8),col=(1.0,.76,.58),amb=(.50,.42,.48),ext=6.);HALL=dict(light=(.5,-3.9,2.7),col=(1.0,.82,.60),amb=(.42,.36,.36));LOW=dict(light=(-1.3,-4.2,2.9),col=(.74,.80,1.0),amb=(.50,.54,.66),ext=6.);DEEP=dict(light=(-.8,-3.2,5.2),col=(.50,.80,.95),amb=(.30,.42,.56),ext=6.);SPOT=dict(light=(-1.2,-3.6,5.),col=(1.05,.90,.66),amb=(.26,.24,.32))
NIGHT=(20,30,70);SKY=(150,200,226);ROSE=(246,176,140);TEAL=(120,176,190)
def C(a,b,la,lb=None,f=44,f2=None,r=0,r2=None,e=ea):
    lb=la if lb is None else lb;f2=f if f2 is None else f2;r2=r if r2 is None else r2
    return lambda u,t:(mixp(a,b,e(u)),mixp(la,lb,e(u)),lp(f,f2,e(u)),lp(r,r2,e(u)))
def stars(S,n=26,y=17.5,z=(3,11),x=6):
    for i in range(n):r=random.Random(i+70);S.box((.07,.02,.07),((r.random()*2-1)*x,y,z[0]+r.random()*(z[1]-z[0])),(255,250,220),ry(45),ink=False,flag=3)
def clouds(S,t,y=15,c=(246,250,252),z=5.2):
    for i in range(5):
        x=((i*3.3+.25*t)%16)-8
        for a,b,w in((0,0,1.7),(.7,.22,1.1),(-.6,.18,1.0)):S.box((w,.1,.55),(x+a,y-.1*b,z+1.1*(i%3)+b),c,flag=2,ry=None) if 0 else S.box((w,.1,.55),(x+a,y-.5*b,z+1.1*(i%3)+b),c,flag=2)
# ---------------- hook: three disasters, one face
def trio(S,t,k):
    b=.05*sn(t*2.1);R=ry(1.6*sn(t*1.7))
    ocean(S,t,NSEA if k==0 else SEA,y0=1.0)
    if k==0:
        bg(S,NIGHT,18);stars(S,z=(4,11));ship(S,(1.0-.15*t,9.5,1.6-.75*t),1.05,ry(-(24+7*t)),'tit','TITANIC')
        for i in range(8):v=(t*.6+i/8)%1;S.box((.2+.3*v,.05,.2+.3*v),(-1.4+.5*rnd(i),8.6,.2+1.6*v),(210,226,240),ry(i*40),flag=2,lw=5)
    elif k==1:
        bg(S,SKY,18);clouds(S,t);h=t>.28;d=max(0,.28-t)*7;j=.10*math.exp(-max(0,t-.28)*5)*sn(t*50)*h;ship(S,(-1.3+j,9.5,.75),1.05,ry(-3*h),'oly','OLYMPIC',lit=0,hole=h);warship(S,(3.0+d-j,7.6,.4),1.5,ry(4*h));burst(S,(1.0,7.0,1.1),t-.28,1.7)
    else:
        bg(S,TEAL,18);clouds(S,t,c=(226,236,236));ship(S,(.4,9.5,.7),1.05,ry(-10*ea((t-.2)*1.2)),'bri','BRITANNIC',lit=0,hole=t>.2);burst(S,(-.2,8.2,1.0),t-.2,2.6,22)
    br=k==2;ph=t*10
    r=man(S,'vin' if br else 'vio',(0,.12,-.42+b),0,eyes='half',gaze=((0,0) if k!=1 else (.5*(t<.5),0)),brow='flat',mouth=('m1' if int(ph)%2 else 'flat') if br else 'flat',legs=False,lean=(0,1.6*sn(t*1.7)),head=(0,0,2*sn(t*1.7)),hl=(-.12,-.42,1.16),hr=(.12,-.42,1.16) if not br else (.55+.05*sn(ph*3),-.46,1.60))
    if br:toothbrush(S,r['R'][0]+A([-.27+.05*sn(ph*3),-.10,.10]),rz(180)@ry(6),.95);[S.box((.05,.04,.05),r['h']((-.10+.05*i,-.24,-.20-.02*(i%2))),(255,255,255),ink=False) for i in range(5)]
    boat(S,(0,0,.12+b),R,2.9,'16' if k==0 else None)
    ocean(S,t+3,NSEA if k==0 else SEA,y0=-2.0,y1=-.6,z=.06)
    L=dict(COLD if k==0 else DAY,ext=4.);return C((.35-.35*k,-4.3,1.75),(.05,-3.5+.2*k,1.95),(0,.6,1.75),(0,.6,1.85),42,40,-2+2*k,1.5-k),L
def h1(S,t,u):return trio(S,t,0)
def h2(S,t,u):return trio(S,t,1)
def h3(S,t,u):return trio(S,t,2)
# ---------------- 1911
def s1(S,t,u):
    bg(S,SKY,19);clouds(S,t);ocean(S,t);k=ea(t*1.6);ship(S,(1.6-1.1*t,5.2,.55),1.35,rz(-26),'oly','OLYMPIC',lit=0,smoke=1,t=t)
    for x in(-1.7,-1.1):
        S.box((.5,.3,.18),(x,1.2,.12+.03*sn(t*3+x)),(160,96,60));S.box((.05,.05,.7),(x,1.2,.5),(110,70,46));S.box((.42,.03,.5),(x+.16,1.2,.55),(250,244,226),top=.2)
    return C((-.6,-4.2,.7),(-.2,-3.4,.9),(.2,5,1.4),(.0,5,2.0),50,46,-5,0),DAY
def corridor(S,til=0,d=1.):
    k=lambda c:dk_(c,d);S.box((.1,14,4),(-1.75,4,2),k((236,226,204)),ink=False,jit=0);S.box((.1,14,4),(1.75,4,2),k((236,226,204)),ink=False,jit=0);S.box((3.6,14,.1),(0,4,-.05),k((150,54,60)),ink=False,jit=0);S.box((3.6,14,.1),(0,4,3.6),k((246,240,224)),ink=False,jit=0);S.box((3.6,.1,4),(0,9.5,2),k((180,140,100)))
    for i in range(5):
        for q in(-1,1):S.box((.06,1.0,2.4),(q*1.68,.8+i*1.8,1.2),k((140,84,56)));S.box((.05,.12,.12),(q*1.62,.45+i*1.8,1.15),(232,190,80));S.box((.12,.18,.3),(q*1.6,1.7+i*1.8,2.35),(255,214,120),flag=1)
        S.box((3.5,.12,.12),(0,1.7+i*1.8,3.5),k((200,170,120)))
def tray(S,p,t,R=None,fly=None):
    p=A(p,float);R=I3 if R is None else R;S.box((.92,.46,.05),p,(210,216,226),R)
    for i,x in enumerate((-.28,.02,.30)):
        o=A([x,0,.10]);RR=R
        if fly is not None:v=fly;r=random.Random(i);o=o+A([(r.random()-.3)*1.6*v,-.5*v*r.random(),(2.6+r.random())*v-4.4*v*v]);RR=R@ry(320*v*(1 if i%2 else -1))
        S.box((.18,.18,.15),p+R@o,(250,246,238),RR,top=1.2);S.box((.15,.15,.02),p+R@o+RR@A([0,0,.08]),(150,90,50),RR)
def s2(S,t,u):
    corridor(S);w=t*1.15;b=.03*abs(sn(t*2*math.pi*1.15));r=man(S,'vio',(0,2.4-1.1*t,0),0,eyes='happy' if .9<t<1.2 else 'open',brow='up',mouth='smile',walk=w,amp=20,hl=(-.36,-.50,1.24),hr=(.36,-.50,1.24),head=(0,0,3*sn(w*6.28)));y=2.4-1.1*t;tray(S,(0,y-.52,1.33+b),t,ry(2*sn(w*6.28)));return C((.3,-2.6,1.9),(-.1,-2.3,1.8),(0,2,1.65),(0,1,1.65),44,42,2,-2),HALL
def s3(S,t,u):
    bg(S,SKY,19);clouds(S,t);ocean(S,t);T=.80;h=t>T;d=max(0,T-t)*2.6;j=.14*math.exp(-max(0,t-T)*5)*sn(t*55)*h;ship(S,(-1.0+j,4.8,.62),1.25,rz(-14)@ry(-3.*h),'oly','OLYMPIC',lit=0,hole=h);warship(S,(2.55+d-j,3.0,.35),1.45,rz(14)@ry(6*h));burst(S,(1.05,2.6,1.0),t-T,1.5,20);splash(S,(1.0,2.4,.1),t-T,1.2)
    for i in range(8 if h else 0):v=t-T;r=random.Random(i);S.box((.3*r.random()+.1,.05,.2),(1.0+(r.random()-.5)*3*v,2.3,1.0+(2.5+2*r.random())*v-4.5*v*v),[(38,36,46),(132,142,152)][i%2],ry(i*50+v*300))
    return C((1.4,-4.0,1.5),(.6,-3.2,1.5),(.7,3.5,1.1),(.35,3.5,1.1),48,42,5,-4),DAY
def dock(S,t):
    bg(S,SKY,19);clouds(S,t);S.box((16,5,.4),(0,1,-.2),(170,140,110),ink=False,jit=0);[S.box((16,.05,.02),(0,-1.4+i*.55,.01),(130,100,78),ink=False) for i in range(10)]
    for x in(-2.0,2.0):S.box((.3,.3,.6),(x,2.4,.3),(60,56,66),top=1.25)
def case(S,p,R=None):S.box((.52,.2,.38),p,(150,92,56),R,name='case');S.box((.16,.05,.05),A(p)+A([0,0,.22]),(90,56,40),R)
def s4(S,t,u):
    dock(S,t);ocean(S,t,y0=4.2);ship(S,(.8,7.2,.75),1.25,ry(-4),'oly','OLYMPIC',lit=0,hole=1);[S.box((.2+.3*v,.05,.2+.3*v),(.4+.2*rnd(i)+.3*v,6.0,1.4+1.8*v),(120,116,130),ry(i*30+t*30),flag=2,lw=5) for i in range(7) for v in[((t*.5+i/7)%1)]]
    w=t*1.3;r=man(S,'vio',(.35-.35*t,1.5-1.0*t,0),0,eyes='half',brow='flat',mouth='flat',walk=w,amp=24);case(S,r['R'][0]+A([.02,-.02,-.28]));return C((-.7,-3.5,1.3),(.2,-2.9,1.6),(.2,2,1.5),(.1,1.2,1.6),46,42,-4,2),DAY
# ---------------- 1912
def s5(S,t,u):
    S.box((9,.1,6),(0,2.2,3),(74,110,104),ink=False,jit=0);[S.box((.12,.06,6),(x,2.12,3),(86,124,118)) for x in np.arange(-3.6,4,.8)];S.box((9,8,.06),(0,-1,-.03),(120,80,60),ink=False,jit=0)
    def cal(im,d):W,H=im.size;d.rectangle([5,5,W-5,.24*H],fill=(206,50,46));txt(im,'1912',.5,.60,int(W*.42))
    k=bk(t*5);card(S,(0,2.02,3.02),1.35*max(.3,k),1.15*max(.3,k),('cal',round(max(.3,k),2)),(250,244,226),cal)
    sh=.05*sn(t*17);j=ea((t-.15)*4);man(S,'off',(.62,.4,0),-26,eyes='happy',brow='up',mouth='grin',hr=(.2,-.35,1.15),hl=('w',(lp(.45,.02,j),-.02,1.28+sh)));man(S,'vio',(-.62,.4,0),26,eyes='open',gaze=(.4,.1),brow='up',mouth='smile',hr=('w',(lp(-.45,-.04,j),-.04,1.27+sh)),hl=(-.2,-.35,1.15));return C((-.8,-3.6,1.7),(.2,-3.0,1.9),(0,.4,1.95),(0,.4,2.0),46,44,-3,3),WARM
def s6(S,t,u):
    bg(S,(34,44,74),6);
    def nm(im,d):
        W,H=im.size
        for y in(.18,.82):d.line([(0,y*H),(W,y*H)],fill=(232,190,80),width=12)
        txt(im,'TITANIC',.5,.5,int(H*.50),(250,240,214))
        for i in range(60):d.ellipse([i/60*W-5,.06*H-5,i/60*W+5,.06*H+5],fill=(80,78,92))
    S.box((13,.3,3.4),(0,2,2),(38,36,46),front=img('nm',13,3.4,(38,36,46),nm,10,138),jit=0);S.box((13,.34,.5),(0,2,.05),(170,52,46));S.box((13,.6,.2),(0,2,3.8),(248,246,238))
    x=lp(-3.3,3.3,ea(t/1.55));S.box((1.5,.5,.08),(x+.4,1.3,.62),(150,100,66));[S.box((.05,.05,3.6),(x+.4+q*.7,1.4,2.4),(222,186,110),ink=False) for q in(-1,1)];r=man(S,'sai',(x+.45,1.35,-.18),-14,eyes='open',gaze=(-.3,.1),brow='up',mouth='smile',hl=(-.50,.02+.0*t,1.75+.16*sn(t*16)),hr=(.3,-.3,1.1));h=r['L'][0];S.box((.10,.06,.3),h+A([0,.04,.16]),(150,92,56));S.box((.16,.08,.14),h+A([0,.05,.36]),(250,240,214))
    return (lambda u,q:((lp(-2.9,2.6,ea(q/1.6)),-3.9,1.9),(lp(-3.0,2.7,ea(q/1.6)),2,1.9),46,lp(-3,3,u))),DAY
def icesea(S,t):bg(S,NIGHT,18);stars(S);ocean(S,t,NSEA)
def s7(S,t,u):
    icesea(S,t);berg(S,(.1,5.0,0),lambda i:bk((t-.05*i)*3.6),1.25);splash(S,(.1,3.6,0),t,1.6);return C((0,-3.6,.8),(0,-2.6,1.0),(0,5,1.5),(0,5,1.9),46,44,-3,2),COLD
def s8(S,t,u):
    icesea(S,t);j=.05*sn(t*46);berg(S,(2.0,2.4,0),lambda i:1,1.15);ship(S,(-2.0-1.3*t,3.6+j*.3,.62),1.25,rz(-8)@ry(2+j*8),'tit','TITANIC')
    for i in range(22):r=random.Random(i);v=(t*1.6+r.random())%1;S.box((.16+.16*r.random(),)*3,(.7+.7*r.random()-1.2*v,2.3-.8*r.random(),2.4*(1-v*v)+.1),[(226,242,252),(196,224,244)][i%2],ry(i*50+v*200)@rx(i*30))
    return C((-.2,-3.4,1.7),(.4,-2.7,1.8),(.4,3,1.5),(.5,3,1.5),46,42,-5,4),COLD
def deckside(S,y=1.6,c=(38,36,46),tilt=0,name=1):
    R=ry(tilt);S.box((13,.3,4.4),(0,y,.2),c,R);[S.box((.34,.06,.34),A([0,y,.2])+R@A([-4.8+i*.96,-.17,-.4]),(255,214,110),R@ry(45),flag=1) for i in range(11)];S.box((13,.5,.14),A([0,y,.2])+R@A([0,0,2.25]),(248,246,238),R);[S.box((.06,.06,.8),A([0,y+.12,.2])+R@A([-6+i*.75,0,2.7]),(248,246,238),R) for i in range(17)];S.box((13,.08,.08),A([0,y+.12,.2])+R@A([0,0,3.1]),(248,246,238),R)
def s9(S,t,u):
    bg(S,NIGHT,14);stars(S,y=13.5);deckside(S,2.2,tilt=-7);z=2.0-.75*t+.03*abs(sn(t*9))
    for q in(-1,1):S.box((.05,.05,4),(q*1.25,.8,z+2.6),(222,186,110),ink=False)
    man(S,'mom',(-.82,.92,z-.5),10,eyes='wide',brow='worried',mouth='wob',legs=False,hl=(-.1,-.35,1.3),hr=(.1,-.35,1.3));man(S,'sai',(.84,.92,z-.55),-10,eyes='wide',brow='worried',mouth='o',legs=False,hl=(-.1,-.4,1.2),hr=(.1,-.4,1.2));man(S,'vio',(0,.72,z-.5),0,eyes='open',gaze=(.6*sn(t*4),0),brow='worried',mouth='flat',legs=False,hl=(-.12,-.38,1.2),hr=(.12,-.38,1.2));boat(S,(0,.72,z),I3,2.9,'16',1.3);return C((.7,-3.7,1.9),(-.1,-3.3,1.8),(0,.8,2.2),(0,.8,1.95),46,43,5,-2),COLD
def s10(S,t,u):
    bg(S,NIGHT,14);stars(S,y=13.5);deckside(S,1.9,tilt=-5);k=ea((t-.25)*2.2);man(S,'off',(.55,2.15,1.52),-6,eyes='wide',gaze=(-.5,.9),brow='worried',mouth='yell' if .75<t<1.15 else 'o',legs=False,lean=(22,-6),head=(0,14,0),hl=('w',(.02,.78,lp(2.7,2.12,k))),hr=('w',(.32,.80,lp(2.7,2.12,k))))
    baby(S,(.17,.66,lp(2.88,2.22,k)),ry(8*sn(t*8)),1.0,1,1);man(S,'vio',(-.15,.35,-.62),0,eyes='wide',gaze=(.2,-.8),brow='up',mouth='o',legs=False,head=(-8,-16,0),hl=(-.12,-.02,2.42),hr=(.48,-.02,2.42),lean=(-4,0));boat(S,(-.1,.3,-.15),I3,3.0,'16',1.2);return C((-1.0,-3.3,1.4),(-.3,-2.8,1.7),(.1,1,2.1),(.1,1,1.95),48,44,-5,3),LOW
def s11(S,t,u):
    bg(S,NIGHT,14);stars(S,y=13.5,z=(1,7));k=ea((t-.55)*5);r=man(S,'vio',(0,.3,-.2),0,eyes='wide' if t>.5 else 'half',gaze=(0,.8*(1-k)),brow='up',mouth='flat',legs=False,head=(0,16*(1-k),0),hl=(-.18,-.40,1.22),hr=(.18,-.40,1.22));baby(S,(0,-.16,1.10+.02*sn(t*8)),rz(0)@rx(-6),1.25,1 if int(t*3)%4 else 0,0);return C((0,-2.7,1.75),(0,-1.9,1.72),(0,.2,1.55),(0,.2,1.58),42,40,-2,2),COLD
def s12(S,t,u):
    bg(S,(14,20,50),18);stars(S,34);ocean(S,t*.6,[(12,26,58),(16,34,72),(10,22,50),(22,46,88)],amp=.05);ship(S,(.6,8.5,1.9-.9*t),1.05,ry(-(48+4*t)),'tit','TITANIC',lit=t<.9)
    for i,(x,y) in enumerate(((-2.0,4.2),(1.7,3.4),(-.6,2.6))):S.box((.8,.3,.2),(x,y,.12+.02*sn(t*2+i)),(222,216,200));[S.box((.12,.12,.2),(x-.25+.17*j,y,.3),(24,22,36)) for j in range(4)];S.box((.07,.07,.1),(x+.36,y,.4),(255,214,120),flag=1)
    return C((0,-3.4,1.5),(0,-4.0,1.7),(.1,6,2.0),(.1,6,2.0),46,46,0,0),dict(COLD,col=(.42,.50,.78),amb=(.34,.38,.56))
def rdeck(S,t):
    bg(S,ROSE,18);S.box((2.0,.1,2.0),(-1.6,17,3.2),(255,226,150),ry(45),flag=1);ocean(S,t,[(200,120,120),(222,146,126),(178,100,116),(236,170,140)],y0=4.4);S.box((14,4.6,.2),(0,1.2,-.1),(186,146,106),ink=False,jit=0);[S.box((14,.04,.02),(0,-1+i*.5,.01),(144,106,78),ink=False) for i in range(9)];[S.box((.06,.06,1.0),(-5+i*.8,3.4,.5),(250,246,236)) for i in range(13)];S.box((11,.08,.08),(0,3.4,1.0),(250,246,236));S.box((11,.06,.06),(0,3.4,.55),(250,246,236))
def s13(S,t,u):
    rdeck(S,t);T=.88;g=t>T;x=2.9-2.35*min(1,t/T) if not g else .55-2.6*(t-T);v=man(S,'vio',(-.25,.5,0),6,eyes='wide' if t>.6 else 'half',gaze=(.7 if not g else -.7,0),brow='up' if g else 'flat',mouth='o' if g else 'flat',hl=(-.16,-.42,1.22),hr=(.18,-.42,1.22))
    m=man(S,'mom',(x,.0,0),-46,eyes='wide',brow='worried',mouth='yell',walk=t*2.6,amp=34,lean=(8,0),hl=('w',(x-.42,-.42,1.34)),hr=('w',(x-.10,-.50,1.34)));baby(S,(-.22,-.02,1.14) if not g else (x-.28,-.56,1.36),I3 if not g else ry(-10),1.1,1,g);return C((.6,-3.6,1.7),(-.1,-3.1,1.75),(.15,.4,1.6),(-.15,.4,1.65),46,44,3,-3),DAWN
def s14(S,t,u):
    rdeck(S,t);x=-.75-.75*t;man(S,'mom',(x,2.0+.9*t,0),-160,eyes='wide',walk=t*2.8,amp=36,lean=(8,0),hl=(-.12,-.4,1.3),hr=(.12,-.4,1.3));k=ea((t-.75)*4);man(S,'vio',(.25,.3,0),0,eyes='half' if t>.7 else 'wide',gaze=(-.7*(1-k),0),brow='flat' if t>.7 else 'up',mouth='flat',hl=(-.24,-.46,1.22),hr=(.24,-.46,1.22),head=(-20*(1-k),0,0));return C((.2,-3.0,1.75),(.22,-2.2,1.85),(.0,.5,1.65),(.22,.4,1.8),46,42,-3,1),DAWN
def s15(S,t,u):
    rdeck(S,t);r=man(S,'vio',(0,.4,0),0,eyes='half' if t<1.1 else 'open',gaze=(.3*sn(t*2.4),-.8 if t>.9 else 0),brow='flat' if t<.9 else 'worried',mouth='flat' if t<.9 else 'frown',hl=(-.12,-.44,1.32),hr=(.10,-.52,1.70) if t>.9 else (.12,-.44,1.32),head=(0,-4*(t>.9),6*(t>.9)));S.box((1.02,.5,.9),(0,.42,1.22),(120,136,120),top=.80);S.box((1.10,.56,.10),(0,.42,.80),(214,200,160));k=ea((t-.9)*5)
    if k>.02:
        for i,(x,z,s) in enumerate(((.42,2.42,.10),(.58,2.56,.16))):S.box((s*k,.04,s*k),(x,.2,z),(255,252,244),ry(12),flag=2)
        S.box((1.0*k,.05,.62*k),(.62,.24,2.98),(255,252,244),flag=2);S.box((.36*k,.04,.05*k),(.60,.18,2.98),(64,176,170),ry(-18)) 
    return C((-.3,-3.2,1.8),(.05,-2.5,2.0),(.1,.4,1.95),(.14,.4,2.08),46,43,3,-1),DAWN
def rays(S,t,c1=(48,40,84),c2=(76,58,120),y=3.,z=1.7,n=10):
    S.box((14,.1,14),(0,y+.3,z),c1,ink=False,jit=0,flag=1)
    for i in range(n):a=i*360/n+t*22;S.box((.9,.04,8),A([0,y,z])+ry(a)@A([0,0,4]),c2,ry(a)@I3,ink=False,flag=1,top=2.2,jit=0)
def s16(S,t,u):
    rays(S,t);S.box((1.5,1.0,.9),(0,.4,.35),(238,232,220),top=.86);S.box((1.6,1.1,.12),(0,.4,.84),(232,190,80));S.box((.98,.6,.14),(0,.4,.98),(160,36,56));k=bk(t*3.2);toothbrush(S,(0,.38,1.72+.07*sn(t*3)),rz(28*sn(t*1.6))@ry(-26),1.5*max(.02,k))
    for i in range(9):r=random.Random(i);v=(t*1.4+r.random())%1;q=.16*math.sin(v*math.pi);S.box((q,.02,q*.28),(1.0*(r.random()*2-1),.0,1.2+1.2*r.random()),(255,252,214),ry(45),flag=3,ink=False);S.box((q*.28,.02,q),(1.0*(r.random()*2-1)*0+(1.0*(random.Random(i).random()*2-1)),.0,1.2+1.2*random.Random(i+50).random()),(255,252,214),flag=3,ink=False)
    return C((.5,-3.2,1.1),(-.1,-2.4,1.7),(0,.4,1.45),(0,.4,1.55),44,42,-4,3),SPOT
# ---------------- 1916
def s17(S,t,u):
    bg(S,TEAL,19);clouds(S,t,c=(232,240,238));ocean(S,t,[(46,130,150),(60,150,166),(36,112,136),(76,166,178)]);ship(S,(1.7-1.1*t,5.0,.6),1.32,rz(-20),'bri','BRITANNIC',lit=0,smoke=1,t=t);return C((.9,-4.0,1.1),(.1,-3.2,1.3),(.2,5,1.5),(.0,5,1.8),50,46,5,-2),DAY
def under(S,t,c=(22,66,104)):
    S.box((30,.1,24),(0,9,2),c,ink=False,jit=0,flag=1)
    for i in range(6):a=-16+7*i;S.box((.7,.05,14),(-4+i*1.7+.2*sn(t+i),8.6,4),(34,90,130),ry(a),ink=False,flag=1,jit=0)
    for i in range(16):r=random.Random(i+5);v=(t*(.18+.2*r.random())+r.random())%1;S.box((.05+.05*r.random(),.02,.05+.05*r.random()),(-3+6*r.random(),r.random()*4,-1+6*v),(160,214,236),ry(45),flag=3,lw=4)
    for i in range(16):S.box((1.2,.4,.4),(-9+i*1.15,4.0,5.6+.10*sn(t*2+i)),[(120,190,214),(90,164,198)][i%2],ry(6*sn(t*2+i)),flag=1)
def s18(S,t,u):
    T=.88;under(S,t);ship(S,(3.4-2.0*min(t,T)-.4*max(0,t-T),5.2,5.3+.12*(t>T)*sn(t*50)*math.exp(-max(0,t-T)*4)),1.5,ry(-3*(t>T)),'bri','',lit=0,hole=t>T)
    if t<T:mine(S,(-.1,2.6,3.0+.06*sn(t*3)),t)
    burst(S,(-.1,2.4,3.1),t-T,2.6,28);
    return (lambda u,q:((.1,-3.2,1.3),(lp(.2,0,u),3,lp(2.7,3.2,ea(q*1.1))),50,lp(-4,3,u)+3*math.exp(-max(0,q-T)*5)*sn(q*48)*(q>T))),DEEP
def s19(S,t,u):
    corridor(S,0,.86)
    for i,(who,x,y,sp) in enumerate((('sai',-.92,4.6,2.6),('off',.98,5.6,2.7),('mom',-.90,7.4,2.7))):yy=y-sp*t;(man(S,who,(x,yy,0),4*x,eyes='wide',brow='worried',mouth='yell',walk=t*2.7+i*.3,amp=36,lean=(8,0),hl=(-.24,-.34,1.95+.12*sn(t*20)),hr=(.24,-.34,1.95-.12*sn(t*20))) if yy>-1.6 else None)
    y=.2+2.1*t;man(S,'vin',(.08,y,0),180,walk=t*2.6,amp=34,lean=(6,0));return (lambda u,q:((lp(-.3,.2,u),-3.0+.6*q,1.75),(0,3,1.6),48,-9+3*sn(q*3))),dict(HALL,col=(1.05,.66,.50))
def cabin(S,d=1.):
    k=lambda c:dk_(c,d);S.box((9,.1,6),(0,2.2,3),k((230,220,196)),ink=False,jit=0);[S.box((.08,.06,6),(x,2.12,3),k((206,194,168))) for x in np.arange(-3.5,4,.7)];S.box((9,8,.06),(0,-1,-.03),k((130,86,62)),ink=False,jit=0);S.box((.9,.08,.9),(-1.0,2.1,2.5),(232,190,80),ry(45));S.box((.66,.09,.66),(-1.0,2.08,2.5),(120,190,206),ry(45),flag=1)
def s20(S,t,u):
    cabin(S,.8);S.box((1.5,.7,.1),(0,.35,1.0),(250,250,246));S.box((1.3,.5,.95),(0,.4,.48),(150,96,66));S.box((.24,.24,.32),(.34,.2,1.2),(236,232,220),name='cup',top=1.1);k=ea((t-.15)*4);j=ea((t-.80)*6);h0=mixp((.75,-.1,1.6),(.32,.12,1.62),k);h1=mixp(h0,(.42,-.05,2.66),j);r=man(S,'vin',(-.10,.95,0),0,eyes='wide' if j<.5 else 'open',gaze=(.6*(1-j),.7*(1-j)),brow='angry' if j>.5 else 'up',mouth='flat' if j<.5 else 'grin',hr=('w',h1),hl=(-.42,-.15,1.15),head=(0,10*(1-j)-6*j,0));toothbrush(S,mixp((.34,.18,1.44),r['R'][0]+A([0,-.12,.22]),ea((t-.62)*30)),ry(-88),1.0)
    if j>.5:
        for i in range(10):a=i*36+t*40;S.box((.10,.03,.5),A([r['R'][0][0],1.7,r['R'][0][2]+.3])+ry(a)@A([0,0,.80+.08*sn(t*14+i)]),(255,226,110),ry(a),flag=3,lw=5)
    return C((.6,-3.0,1.55),(.1,-2.8,1.75),(.1,.5,1.7),(.1,.5,1.95),46,45,-7,4),WARM
def s21(S,t,u):
    bg(S,TEAL,18);ocean(S,t,[(46,130,150),(60,150,166),(36,112,136),(76,166,178)],amp=.16);S.box((9,3,4),(4.6,7.5,2.6),(246,246,242),ry(-12));S.box((9,3.1,.4),(4.6,7.4,1.6),(60,150,96),ry(-12));prop(S,(1.05,2.9,2.55),1.0,t*430);x=-1.25+.55*t;b=.08*sn(t*9);[splash(S,(1.2+.5*rnd(i),3.3,.1),(t*1.3+i*.33)%1,1.0,12) for i in range(3)]
    R=ry(7+3*sn(t*8));man(S,'sai',(x+.70,1.55,-.55+b),20,eyes='wide',brow='worried',mouth='yell',legs=False,hl=(-.5,-.1,1.95),hr=(.5,-.1,1.95));man(S,'vin',(x-.12,1.40,-.5+b),24,eyes='wide',gaze=(.9,-.2),brow='worried',mouth='o',legs=False,hl=(-.2,-.4,1.2),hr=(.25,-.45,1.5));toothbrush(S,(x+.20,.90,1.12+b),ry(-80),.9);boat(S,(x+.05,1.35,-.02+b),R,2.5,None,1.2);return C((-1.3,-3.3,1.6),(-.5,-2.7,1.7),(.1,3,1.5),(.25,3,1.55),50,46,-6,5),DAY
def s22(S,t,u):
    bg(S,TEAL,14);man(S,'vin',(0,.3,0),0,eyes='wide',gaze=(.2*sn(t*20),0),brow='worried',mouth='wob',sweat=3,hr=(.30,-.52,1.52),hl=(-.18,-.42,1.2),head=(0,0,2*sn(t*18)));toothbrush(S,(.28,-.64,1.66),ry(-86),1.0);S.box((.86,.52,.52),(0,.28,1.12),(246,240,220),top=.96);[S.box((.88,.54,.08),(0,.28,z),(206,150,90)) for z in(.95,1.28)];return C((.2,-2.2,1.9),(.0,-1.7,1.95),(0,.3,1.85),(0,.3,1.92),42,40,-3,2),DAY
def s23(S,t,u):
    bg(S,TEAL,16);ocean(S,t,[(46,130,150),(60,150,166),(36,112,136),(76,166,178)]);v=t;z=1.0+2.3*v-2.7*v*v;x=-.75+1.0*v;boat(S,(-1.7,1.9,.1),ry(-8),2.0,None,1.1);RR=ry(4+26*v);r=man(S,'vin',(x,1.0,z-.8),0,eyes='closed',brow='up',mouth='yell',root=RR,hl=(-.72,-.1,1.9),hr=(.72,-.1,2.0),walk=.25,amp=30);toothbrush(S,r['R'][0]+A([.06,-.14,.14]),ry(-70),1.0);splash(S,(x,1.0,0),t-.84,1.2);return C((-.5,-3.6,1.2),(.2,-3.1,1.3),(-.1,1,1.7),(.15,1,1.5),50,46,-6,4),DAY
def s24(S,t,u):
    T=.88;under(S,t);k=ea(t/T);z=lp(.4,2.05,k*k) if t<T else 2.05-1.0*(t-T);S.box((12,4,2.4),(0,2.6,5.62),(170,52,46),ry(-4));S.box((12,.5,.35),(0,1.0,4.42),(140,40,38),ry(-4));h=t>T;r=man(S,'vin',(0,.9,z-1.05 if not h else z-1.05),0,eyes='wide' if not h else 'x',gaze=(0,-1),brow='up',mouth='o' if not h else 'wob',root=ry(5*sn(t*5) if not h else 14*(t-T)),hl=(-.62,-.1,1.9-.5*(t%.44)),hr=(.62,-.1,1.9-.5*(t%.44)),walk=t*1.6,amp=16);toothbrush(S,r['R'][0]+A([.06,-.14,.14]),ry(-70),1.0)
    if h:
        v=t-T
        for i in range(8):a=i*45+20;S.box((.12,.03,.42),A([0,.4,3.45])+ry(a)@A([0,0,.5+1.6*min(v,.25)]),(255,226,110),ry(a),flag=3,lw=6) if v<.4 else None
        for i in range(4):a=t*5+i*1.57;S.box((.17,.04,.17),r['h']((.48*cs(a),.40*sn(a)-.05,.52)),(255,214,90),ry(45),flag=3,lw=5)
    for i in range(9):v=(t*1.1+i/9)%1;S.box((.07+.05*(i%3),.02,.07+.05*(i%3)),(.25*rnd(i),.5,z+1.4+1.8*v),(190,230,244),ry(45),flag=3,lw=4)
    return C((.3,-3.3,1.2),(-.1,-2.9,1.9),(0,1,2.0),(0,1,2.75),50,46,-4,3),DEEP
# ---------------- she had a headache
def s25(S,t,u):
    bg(S,(166,196,198),18);ocean(S,t*.6,[(92,140,150),(110,158,166),(80,124,138),(126,172,178)],amp=.05,y0=1.0);b=.03*sn(t*1.6);blk=(1.0<t<1.1) or (2.2<t<2.3);r=man(S,'vin',(0,.12,-.42+b),0,eyes='closed' if blk else 'half',brow='flat',mouth='flat',legs=False,hl=(-.12,-.42,1.16),hr=(.26,-.46,1.32));S.box((.20,.18,.20),r['h']((.10,-.08,.40)),(240,120,110),rx(0),top=.7,name='bump');S.box((.30,.05,.10),r['h']((.10,-.21,.28)),(250,240,224),ry(28));S.box((.30,.05,.10),r['h']((.10,-.215,.28)),(250,240,224),ry(-28));toothbrush(S,r['R'][0]+A([0,-.10,.12]),ry(-88),1.05);S.box((1.02,.5,.8),(0,.14,.86+b),(150,120,96),top=.82);boat(S,(0,0,.12+b),ry(1.2*sn(t*1.4)),2.9,None);ocean(S,t*.6+3,[(92,140,150),(110,158,166),(80,124,138),(126,172,178)],y0=-2.0,y1=-.6,z=.04,amp=.05);return C((0,-3.9,1.85),(0,-3.2,1.95),(0,.6,1.72),(0,.6,1.85),42,40,0,0,e=lambda x:x),dict(DAY,amb=(.52,.52,.52),ext=4.)
def office(S):
    S.box((9,.1,6),(0,2.4,3),(196,214,206),ink=False,jit=0);S.box((9,.12,1.3),(0,2.36,.65),(150,186,176));S.box((9,8,.06),(0,-1,-.03),(150,120,100),ink=False,jit=0)
def s26(S,t,u):
    office(S)
    def eye(im,d):
        for i,(s,z) in enumerate((('E',190),('F P',130),('T O Z',92),('L P E D',66))):txt(im,s,.5,.17+.215*i,z)
    card(S,(-.1,2.3,2.75),1.0,1.35,'eye',(250,246,236),eye);k=.04*sn(t*9);man(S,'doc',(.72,.55,0),-30,eyes='wide',gaze=(-.5,-.3),brow='up',mouth='o' if t>.9 else 'flat',hl=('w',(-.14,.12,2.02+k)),hr=(.2,-.4,1.2),lean=(4,0));man(S,'vio',(-.55,.35,-.12),10,eyes='half',brow='worried',mouth='frown',hl=(-.36,-.12,2.02),hr=(.1,-.38,1.15));return C((-.8,-3.5,1.7),(.1,-2.9,1.9),(.05,.4,1.85),(.05,.4,1.95),46,43,-3,3),DAY
def skx(n):
    def f(im,d):
        W,H=im.size;c=(170,206,232);d.ellipse([.17*W,.09*H,.83*W,.66*H],fill=c,outline=(236,246,255),width=12);d.rounded_rectangle([.31*W,.52*H,.69*W,.86*H],36,fill=c,outline=(236,246,255),width=12);d.rectangle([.33*W,.50*H,.67*W,.62*H],fill=c)
        for x in(.36,.64):d.ellipse([(x-.10)*W,.36*H,(x+.10)*W,.52*H],fill=(30,48,80))
        d.polygon([(.5*W,.52*H),(.46*W,.60*H),(.54*W,.60*H)],fill=(30,48,80));[d.line([(x*W,.70*H),(x*W,.82*H)],fill=(30,48,80),width=9) for x in np.arange(.36,.66,.07)];d.line([(.34*W,.70*H),(.66*W,.70*H)],fill=(30,48,80),width=8)
        P=[(.60,.09),(.55,.15),(.62,.20),(.54,.26),(.60,.32),(.52,.36)][:n];
        if n>1:d.line([(x*W,y*H) for x,y in P],fill=(240,60,50),width=20,joint='curve')
        if n>=6:d.ellipse([.44*W,.05*H,.74*W,.40*H],outline=(255,214,70),width=14)
    return f
def s27(S,t,u):
    S.box((9,.1,7),(0,2.4,3),(30,38,56),ink=False,jit=0);S.box((9,8,.06),(0,-1,-.03),(40,44,60),ink=False,jit=0);n=max(1,min(6,int((t-.45)*9)+1));card(S,(-.05,1.2,2.15),2.1,2.5,('sk',n),(48,74,112),skx(n),flag=1,px=420,edge=(200,206,214));S.box((2.3,.1,.14),(-.05,1.18,3.46),(200,206,214));man(S,'doc',(1.15,.35,-.35),-28,eyes='wide',gaze=(-.6,-.3),brow='up',mouth='o' if t>.7 else 'flat',hl=('w',(.42,.70,2.45)),hr=(.2,-.4,1.2));return C((-.5,-3.3,1.9),(.0,-2.7,2.15),(.15,1,2.1),(.05,1,2.25),46,43,-4,2),dict(SPOT,amb=(.34,.36,.46))
def s28(S,t,u):
    office(S);k=ea((t-.75)*6);man(S,'vio',(0,.4,0),0,eyes='open',gaze=(.6*(1-k),0),brow='up',mouth='smirk' if k>.5 else 'flat',hl=(-.62,-.32,1.20+.28*k),hr=(.62,-.32,1.20+.28*k),head=(10*(1-k),0,9*k),lean=(0,0));return C((.4,-3.3,1.7),(.0,-2.6,1.9),(0,.4,1.7),(0,.4,1.85),46,43,3,-2),DAY
def s29(S,t,u):
    dock(S,t);ocean(S,t,y0=4.2);k=ea((t-.9)*4)
    def sg(im,d):W,H=im.size;txt(im,'HOME',.42,.5,190);d.polygon([(W*.74,H*.28),(W*.95,H*.5),(W*.74,H*.72)],fill=INK)
    S.box((.14,.14,2.8),(.86,1.5,1.4),(110,70,46));card(S,(.80,1.4,2.72),1.4,.58,'home',(250,240,214),sg,R=ry(-3));r=man(S,'vio',(-.35,.6,0),0,eyes='open',gaze=(.8*(1-k),-.2*(1-k)),brow='up' if k<.5 else 'sly',mouth='flat',head=(18*(1-k),0,0),hl=(-.34,-.2,.95));case(S,r['R'][0]+A([.02,-.02,-.28]));return C((-.5,-3.6,1.5),(-.1,-3.0,1.75),(.2,1,1.75),(.1,1,1.85),48,45,-3,2),DAY
def s30(S,t,u):
    S.box((9,.1,7),(0,2.4,3),(196,60,56),ink=False,jit=0,flag=1);j=math.exp(-t*7);man(S,'vio',(0,.4,0),0,eyes='half',brow='flat',mouth='flat',head=(22*sn(t*9)*math.exp(-t*1.6),0,0),hl=(-.12,-.42,1.2),hr=(.12,-.42,1.2));return C((0,-2.4,1.9),(0,-1.7,1.98),(0,.4,1.85),(0,.4,1.95),42,40,-3,1),WARM
def s31(S,t,u):
    dock(S,t);ocean(S,t,y0=4.2);ship(S,(.7,7.2,.75),1.32,I3,'oly','OLYMPIC',lit=0,smoke=1,t=t);w=t*1.4;r=man(S,'vio',(-.15+.1*t,-.5+1.7*t,0),180,walk=w,amp=24);case(S,r['R'][0]+A([.02,-.02,-.28]));toothbrush(S,r['L'][0]+A([-.04,.0,.12]),ry(-90),1.0);return C((.6,-4.0,1.3),(.0,-3.4,1.6),(.1,3,1.9),(.1,3,2.2),50,46,4,-2),DAY
def s32(S,t,u):
    rays(S,t,(24,60,96),(34,80,120),y=3.6,z=2.0)
    def gl(a):
        def f(im,d):
            W,H=im.size;d.ellipse([.02*W,.02*H,.98*W,.98*H],fill=(70,150,200),outline=INK,width=16);m=Image.new('L',im.size,0);ImageDraw.Draw(m).ellipse([.03*W,.03*H,.97*W,.97*H],fill=255);l=im.copy();e=ImageDraw.Draw(l)
            for bx,by,sc in((.1,.32,1.),(.62,.58,1.1),(1.05,.30,1.2),(1.5,.6,.9)):
                x0=((bx+a)%1.9-.45);P=[(x0+.17*sc*cs(q)*(1+.25*sn(q*3+bx*9)),by+.16*sc*sn(q)*(1+.3*cs(q*2+bx*5))) for q in np.linspace(0,6.28,16)[:-1]];e.polygon([(x*W,y*H) for x,y in P],fill=(120,176,100),outline=INK)
            im.paste(l,(0,0),m);d.ellipse([.02*W,.02*H,.98*W,.98*H],outline=INK,width=16)
        return f
    a=int(t*8)/8*.45;R=1.18
    for k in range(18):q=k*20;S.box((.42,.5,1.25),A([0,1.6,2.0])+ry(q)@A([0,0,.62]),(70,150,200),ry(q),ink=False,jit=0)
    card(S,(0,1.32,2.0),2.3,2.3,('gl',a),(24,60,96),gl(a),d=.01,px=360,lw=1,edge=(24,60,96));w=-30+34*t;ship(S,A([0,1.0,2.0])+ry(w)@A([0,0,1.27]),.20,ry(w)@rz(180),'oly','',lit=0);return C((.3,-3.2,1.7),(-.1,-2.8,1.9),(0,1.4,1.9),(0,1.4,2.05),46,44,-3,3),dict(DAY,amb=(.52,.52,.54))
# ---------------- the call
def cottage(S,d=1.,t=0,ny=NIGHT):
    k=lambda c:dk_(c,d);S.box((9,.1,6),(0,2.2,3),k((172,130,110)),ink=False,jit=0);[S.box((.05,.06,6),(x,2.13,3),k((190,150,126))) for x in np.arange(-3.6,4,.45)];S.box((9,8,.06),(0,-1,-.03),k((110,74,58)),ink=False,jit=0);S.box((1.3,.06,1.4),(-1.0,2.1,2.75),k((110,66,44)));S.box((1.14,.07,1.24),(-1.0,2.09,2.75),ny,flag=1);S.box((.26,.05,.26),(-.75,2.04,3.05),(255,244,200),ry(20),flag=1);[S.box((.06,.08,1.3),(-1.0,2.05,2.75),k((110,66,44)),ry(a)) for a in(0,90)]
    card(S,(.75,2.08,2.85),1.05,.8,'oldship',(214,196,160),lambda im,d_:(poly(d_,[(.1,.6),(.9,.6),(.82,.78),(.18,.78)],im.width,im.height,(60,56,66)),[poly(d_,[(x,.3),(x+.07,.3),(x+.07,.5),(x,.5)],im.width,im.height,(206,150,90)) for x in(.26,.40,.54,.68)],poly(d_,[(.2,.48),(.8,.48),(.8,.6),(.2,.6)],im.width,im.height,(246,240,224))),edge=(232,190,80))
def side(S,x=.95,y=.35):S.box((.8,.7,.08),(x,y,1.12),(140,86,58));S.box((.14,.14,1.1),(x,y,.55),(110,66,44));S.box((.17,.17,.22),(x+.26,y+.12,1.27),(236,232,220),top=1.1);toothbrush(S,(x+.27,y+.12,1.50),ry(-80),.75)
def s33(S,t,u):
    r_=t>.88;cottage(S,1.);S.box((1.05,.3,1.9),(-.25,1.05,1.0),(110,130,96));[S.box((.24,.8,.8),(-.25+q*.58,.75,.6),(110,130,96)) for q in(-1,1)];side(S);phone(S,(.86,.28,1.16),0,r_,t);man(S,'old',(-.25,.62,-.42),0,eyes='half' if not r_ else 'wide',gaze=(0,.8) if not r_ else (.9,.2),brow='flat' if not r_ else 'up',mouth='smile' if not r_ else 'o',legs=False,head=(0,8,0) if not r_ else (22,0,0),hl=(-.22,-.45,1.25),hr=(.22,-.45,1.25))
    [hen(S,(x,y,0),t,yw,i) for i,(x,y,yw) in enumerate(((-.62,-.55,30),(.62,-.75,-40)))]
    if r_:
        for i in range(6):q=(-1)**i;a=q*(25+15*(i//2));S.box((.05,.03,.26),A([.86,.1,1.62])+ry(a)@A([0,0,.35+.05*sn(t*60)]),(255,214,90),ry(a),flag=3,lw=5)
    return C((-.6,-3.6,1.5),(.25,-2.9,1.6),(.1,.6,1.55),(.3,.6,1.6),48,45,-3,3),WARM
def s34(S,t,u):
    cottage(S,.62,ny=(16,22,54));w=t>.8;r=man(S,'old',(-.05,.4,0),0,eyes='wide' if w else 'open',gaze=(0,0) if w else (.5,.3),brow='up' if w else 'flat',mouth='o' if w else 'flat',hr=(.34,-.10,1.86),hl=(-.14,-.42,1.2),head=(-4,0,5));handset(S,r['h']((.33,-.06,-.04)),ry(-82));[S.box((.05,.05,.05),(.36+.03*sn(i*1.3),.2,1.55-.07*i),(30,28,36),ry(i*40),lw=4) for i in range(10)];return C((-.5,-2.7,1.8),(.0,-1.9,1.92),(.05,.4,1.8),(.05,.4,1.9),43,40,-5,2),dict(SPOT,amb=(.32,.30,.40))
def s35(S,t,u):
    cottage(S,.62,ny=(16,22,54));side(S,.0,.3);S.box((2.2,1.0,.1),(0,.3,1.12),(140,86,58));z=.62*(1-ea(t*6));phone(S,(0,.15,1.17),z>.02,0,t)
    if z>.02:handset(S,(0,.15,1.41+z))
    for i in range(5):v=max(0,t-.17);S.box((.05,.03,.2),A([0,.0,1.6])+ry(-60+30*i)@A([0,0,.35+.8*min(v,.2)]),(255,226,110),ry(-60+30*i),flag=3,lw=5) if .17<t<.5 else None
    return C((.4,-2.6,2.0),(.0,-1.9,1.8),(0,.2,1.45),(0,.2,1.42),42,38,6,-2),dict(SPOT,amb=(.32,.30,.40))
def s36(S,t,u):
    bg(S,NIGHT,18);stars(S,z=(4,11));ocean(S,t,NSEA,y0=1.6);ship(S,(1.0,9.5,1.5-.5*t),1.05,ry(-(26+5*t)),'tit','TITANIC');k=ea((t-.4)*4);r=man(S,'old',(0,.12,-.42),0,eyes='half',gaze=(.7*(1-k),0),brow='flat',mouth=('m1' if int(t*10)%2 else 'flat') if t>.9 else 'flat',legs=False,hl=(-.12,-.42,1.16),hr=(.55+.05*sn(t*30),-.46,1.60) if t>.9 else (.12,-.42,1.16),head=(14*(1-k),0,0))
    if t>.9:toothbrush(S,r['R'][0]+A([-.27+.05*sn(t*30),-.10,.10]),rz(180)@ry(6),.95)
    boat(S,(0,0,.12),ry(1.6*sn(t*1.7)),2.9,'16');phone(S,(.92,-.05,.80),0,0,t);ocean(S,t+3,NSEA,y0=-2.0,y1=-.6,z=.06);return C((0,-4.6,2.0),(.05,-3.6,1.95),(0,.6,1.8),(0,.6,1.85),43,40,1,-1.5),dict(COLD,ext=4.)
