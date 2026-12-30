"""The Emu War : every shot. f(S,t,u) draws the scene at pose time t and returns camera(real u,real t) and light."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../kit/paper'))
from outback import *
DAY=dict(light=(-2.4,-3.6,4.6),col=(.98,.88,.72),amb=(.46,.44,.44),ext=6.);HOT=dict(light=(-2.2,-3.6,3.8),col=(1.05,.80,.56),amb=(.46,.40,.42),ext=6.);ROOM=dict(light=(-1.8,-3.6,4.2),col=(.98,.82,.62),amb=(.42,.38,.38));SPOT=dict(light=(-1.2,-3.6,5.),col=(1.05,.90,.66),amb=(.30,.28,.34));WIDE=dict(DAY,ext=9.)
TIN=(92,150,160);RED=(196,60,56)
def C(a,b,la,lb=None,f=44,f2=None,r=0,r2=None,e=ea):
    lb=la if lb is None else lb;f2=f if f2 is None else f2;r2=r if r2 is None else r2
    return lambda u,t:(mixp(a,b,e(u)),mixp(la,lb,e(u)),lp(f,f2,e(u)),lp(r,r2,e(u)))
def crouch(S,who,p,yaw=0,**k):return bloke(S,who,(p[0],p[1],p[2]-.52),yaw,legs=False,**k)
def nest(S,t,fire=0,smoke=0,y=.3,jam=0):
    """sandbags with one Lewis gun on top"""
    for j in range(2):
        for i in range(5-j):S.box((.50,.34,.24),(-1.0+.5*i+.25*j,y,.12+.22*j),dk_((206,176,124),1-.08*((i+j)%2)),rz(6*rnd(i+j*7)),top=.86)
    lewis(S,(0,y-.05+.06*fire,.78),rz(3*sn(t*50)*fire)@rx(2*fire),1.05,fire,smoke,t)
# ---------------- hook
def h1(S,t,u):
    land(S,sky=DUSK,sun=(.0,3.1),clouds=0);nest(S,t);k=ea((t-1.9)*2.5)
    crouch(S,'maj',(-.74,.92,.1),8,eyes='open',gaze=(0,0),brow='angry',mouth='flat',hl=(-.15,-.42,1.2),hr=('w',(-.22,.55,.98)));crouch(S,'gun',(.76,.92,.0),-8,eyes='open',brow='angry',mouth='flat',hr=(.15,-.42,1.2),hl=('w',(.20,.55,.98)))
    emu(S,(.02,2.5,-.12+.12*k),0,1.22,eyes='half',gaze=(0,0),neck=-4,tilt=5*sn(t*1.3),chew=t);return C((.5,-3.6,1.2),(-.1,-3.0,2.1),(0,1,1.55),(0,1,1.8),48,45,-4,2),HOT
def h2(S,t,u):
    land(S,sky=OSKY,t=t);wheat(S,t,-2.4,2.4,2.4,4.2);k=bk((t-.05)*4);emu(S,(0,1.1,-.5*(1-k)),0,1.15,eyes='open' if .8<t<1.0 else 'half',gaze=(0,0),nyaw=0,tilt=10*ea((t-1.05)*6),chew=t);return C((0,-3.0,2.0),(0,-1.6,2.55),(0,1,1.75),(0,1,2.25),46,42,-2,1),DAY
def h3(S,t,u):
    land(S,sky=DUSK,sun=(-1.0,3.2),clouds=0);emu(S,(-.1,1.0,0),0,1.12,eyes='half',hat='slouch',medal=1,brow='flat',tilt=3*sn(t*2),chew=t)
    for i,(w,x) in enumerate((('maj',1.05),('gun',.45),('gu2',1.7))):bloke(S,w,(x+.5*t,3.6+1.9*t+.7*i,0),176,walk=t*2.7+i*.3,amp=38,hl=(-.3,-.1,2.15+.1*sn(t*20+i)),hr=(.3,-.1,2.15-.1*sn(t*20+i)),hat='none' if w=='maj' else None)
    dust(S,(1.0,3.4,0),t,7,.8);S.box((.05,.05,1.0),(-1.1,1.6,.5),(150,104,68),ry(-14));lewis(S,(-1.1,.8,.12),rz(70)@ry(80),.8,0,4,t,legs=0);return C((.6,-3.3,1.8),(.0,-2.5,2.4),(.1,1.5,1.55),(0,1.5,1.90),48,44,4,-2),HOT
# ---------------- they arrive
def s1(S,t,u):
    land(S,t=t,sky=OSKY);mob(S,t,46,4.2,13,6.2,pop=lambda i:bk((t-.02*(i%23))*3.2),seed=2);wheat(S,t,-2.4,2.4,1.9,3.1);dust(S,(-2.4,5,0),t,6,1.4,dx=1.5);return C((-.8,-2.4,.7),(.3,-3.2,1.9),(0,4,1.0),(0,5,1.55),50,46,-5,2),WIDE
def s2(S,t,u):
    land(S,t=t);wheat(S,t,-2.2,2.2,1.9,3.6);wheat(S,t,-1.4,-.7,.2,.6);w=t>.80;emu(S,(-.42,.9,0),14,1.05,eyes='half',gaze=(.5*w,0),chew=t,nyaw=0);bloke(S,'far',(.62,1.35,0),-10,eyes='wide',gaze=(-.7,0),brow='worried',mouth='yell' if w else 'o',hl=(-.32,-.12,2.02+.03*sn(t*22)),hr=(.32,-.12,2.02-.03*sn(t*22)));return C((.6,-3.2,1.7),(.0,-2.6,1.9),(.05,1,1.75),(.05,1,1.9),46,43,4,-2),DAY
def s3(S,t,u):
    land(S,t=t);T=.72
    for i in range(7):
        x=-2.1+.7*i;d=max(0,t-T-.03*abs(i-3));fall=min(88,d*420) if abs(i-3)<3 else 0;S.box((.11,.11,1.15),(x,1.6-.57*sn(math.radians(fall)),.57*cs(math.radians(fall))+.05),(150,108,72),rx(fall))
        if i<6 and not(abs(i-2.5)<2.6 and t>T):[S.box((.70,.03,.03),(x+.35,1.55,z),(90,90,100)) for z in(.45,.75,1.02)]
    for i in range(12 if t>T else 0):r=random.Random(i);v=t-T;S.box((.06,.05,.36),(-1.2+2.4*r.random(),1.2-1.2*v,.6+(2.2+2*r.random())*v-4.4*v*v),(150,108,72),ry(i*50+v*500),lw=5)
    for i,x in enumerate((0,-.95,.95)):y=5.2+.5*(i>0)-3.2*min(t,1.5)*(1-.12*(i>0));emu(S,(x,y,0),0,1.0,eyes='half',walk=t*2.3+i*.33,neck=8,i=i)
    dust(S,(0,3.4-2*t,0),t,8,1.0,dx=0);return C((.7,-3.6,1.0),(.1,-3.3,1.6),(0,2,1.3),(0,1,1.6),50,46,-6,3),DAY
def office(S,c=(176,150,104)):
    S.box((9,.1,6),(0,2.4,3),c,ink=False,jit=0);S.box((9,.12,1.3),(0,2.36,.65),dk_(c,.74));S.box((9,8,.06),(0,-1,-.03),(120,84,60),ink=False,jit=0)
def oz(S,x=.75,z=2.75,w=1.35):
    def f(im,d):W,H=im.size;poly(d,[(.10,.45),(.22,.30),(.36,.22),(.44,.14),(.56,.16),(.60,.30),(.68,.30),(.72,.10),(.80,.32),(.92,.50),(.90,.68),(.76,.84),(.64,.78),(.52,.66),(.34,.70),(.18,.78),(.10,.62)],W,H,(214,150,84),10);d.ellipse([.17*W,.52*H,.25*W,.64*H],fill=(210,40,40),outline=INK,width=8)
    S.box((w+.1,.06,w*.8+.1),(x,2.30,z),(110,70,46));card(S,(x,2.26,z),w,w*.8,('oz',w),(150,196,206),f)
def s4(S,t,u):
    office(S);oz(S,.55,2.95);S.box((1.6,.7,.08),(.55,.95,1.02),(130,82,54));S.box((1.5,.6,1.0),(.55,1.0,.50),(112,70,48));bloke(S,'maj',(.62,1.62,0),-6,eyes='half',gaze=(-.5,.3),brow='flat',mouth='flat',hl=(-.24,-.44,1.25),hr=(.24,-.44,1.25));sh=.03*sn(t*24);bloke(S,'far',(-.62,.35,-.55),20,eyes='wide',gaze=(.6,-.4),brow='worried',mouth='yell' if int(t*6)%2 else 'wob',sweat=2,hl=('w',(-.52+sh,-.12,1.02)),hr=('w',(-.42+sh,-.12,1.02)),legs=False,hat='none');return C((-.9,-3.3,1.4),(-.1,-2.8,1.75),(.05,.8,1.6),(.05,.8,1.75),47,44,-4,2),ROOM
def s5(S,t,u):
    land(S,t=t);k=[bk((t-.80-.12*i)*6) for i in range(3)]
    for i,(w,x) in enumerate((('gun',-.80),('maj',0),('gu2',.80))):
        if t>.02 and k[i]>0:bloke(S,w,(x,1.1-.2*(i==1),-2.4*(1-k[i])),-x*6,eyes='open',brow='angry' if i==1 else 'flat',mouth='flat',hr=(.36,-.22,1.95) if t>1.25 else None)
    if t<.95:
        for i in range(3):S.box((.05,.05,.5),(-.8+.8*i,1.1,.25),(150,104,68));[S.box((.05,.04,.34),(-.8+.8*i,1.05,.5),RED,ry(a)) for a in(45,-45)]
    return C((0,-3.4,1.0),(0,-3.0,1.6),(0,1,1.5),(0,1,1.72),50,47,3,-1),DAY
def s6(S,t,u):
    land(S,t=t,clouds=0);k=bk(t*4);[lewis(S,(x,.4,.62+.9*(1-k)),rz(q)@rx(-3),1.15,0) for x,q in((-.48,14),(.48,-14))];S.box((2.2,.9,.12),(0,.55,.06),(150,104,68));return C((.4,-2.8,1.0),(0,-2.3,1.2),(0,.3,.85),(0,.3,.9),44,42,-5,2),DAY
def s7(S,t,u):
    land(S,t=t,clouds=0);bullets(S,(0,.6,.1),70,box=(2.2,1.1,1.0));
    for i in range(26):r=random.Random(i);z=2.9-((t*2.6+r.random()*2)%2.2);S.box((.08,.08,.28),(-1+2*r.random(),.1+.8*r.random(),z+.6),(222,176,80),ry(i*40+t*300),lw=5)
    bloke(S,'gu2',(0,2.0,.15),0,eyes='wide',gaze=(0,.6),brow='up',mouth='grin',hl=(-.55,-.2,1.95),hr=(.55,-.2,1.95));return C((-.3,-2.8,1.2),(0,-2.4,1.7),(0,1,1.4),(0,1,1.65),46,43,4,-2),DAY
def s8(S,t,u):
    land(S,t=t);moviecam(S,(-.38,.35,0),t);k=ea((t-.45)*4);bloke(S,'cam',(.42,.95,0),-8,eyes='closed' if t<.45 else 'happy',brow='up',mouth='flat' if t<.45 else 'grin',hl=('w',(-.10,.45,1.62)),hr=(.42,-.25,lp(1.2,2.05,k)),lean=(6*(1-k),0));emu(S,(1.35,3.6,0),-14,1.0,eyes='half',tilt=8*sn(t*2));return C((-.9,-3.0,1.5),(.0,-2.6,1.75),(.1,1,1.6),(.1,1,1.78),46,43,-4,2),DAY
# ---------------- day one
def s9(S,t,u):
    land(S,t=t);mob(S,t,17,4.4,8.5,3.2,seed=5);nest(S,t,y=.6);crouch(S,'gun',(.55,1.15,.12),176,eyes='open',hl=('w',(.12,.85,.98)));crouch(S,'maj',(-.62,1.05,.18),172,hr=('w',(-.25,1.35,1.95)) if t>.85 else None);return C((-.5,-3.1,2.9),(.05,-2.7,2.7),(0,4,.7),(0,4,.85),48,44,-4,1),WIDE
def s10(S,t,u):
    land(S,t=t);f=int(t*12)%2
    for i in range(8):
        a=i*45+22;d=.6+3.0*ea(t*.8);x=cs(math.radians(a))*d*.62;y=3.4+sn(math.radians(a))*d*.8;emu(S,(x,y,0),a+90,1.0,eyes='wide' if i%2 else 'half',beak=1*(i%2),walk=t*2.8+i*.23,neck=10,i=i,lod=0 if i in(4,5,6,7) else 1)
    for i in range(12):r=random.Random(i+int(t*12)*7);x=-1.6+3.2*r.random();y=1.6+3*r.random();S.box((.03,.75,.03),(x,y,.8+.8*r.random()),(255,236,130),rz((r.random()-.5)*20),flag=3,ink=False);S.box((.18,.05,.24),(x*1.2,y+1,.1),(226,150,108),ry(45),flag=2,lw=5)
    lewis(S,(0,-.55,.74),rz(180+10*sn(t*7)),1.0,f,0,t);j=.03*sn(t*70);return (lambda u,q:((lp(.5,-.1,u)+.02*sn(q*47),-3.0,lp(1.7,2.3,ea(u))),(0,3,1.15),50,lp(4,-3,u)+.7*sn(q*41))),WIDE
# ---------------- ambush
def dam(S,t,y=3.2):
    S.box((5.2,2.6,.04),(0,y,.03),(84,150,176),lw=10);[S.box((.6,.04,.02),(-1.8+.8*i+.1*sn(t*2+i),y-.8+.4*(i%4),.06),(190,226,236),lw=4) for i in range(6)]
def s11(S,t,u):
    land(S,t=t);[gum(S,(x,5.5,0),1.1) for x in(-2.4,2.3)];k=bk((t-.80)*4)
    for i,(w,x) in enumerate((('gun',-.74),('maj',0),('gu2',.74))):z=-1.35+1.0*k*(1 if i==1 else .9);bloke(S,w,(x,1.3+.15*(i!=1),z-.32),-x*8,hat='bush',eyes='open',gaze=(.8*sn(t*5+i),0),brow='sly',mouth='smirk',legs=False)
    for i in range(3):bush(S,(-1.05+1.05*i,.55,.05),1.45,i)
    return C((.4,-3.0,1.0),(0,-2.5,1.35),(0,1,1.15),(0,1,1.45),46,43,-3,2),DAY
def s12(S,t,u):
    land(S,t=t);dam(S,t,2.6);w=min(t,1.5);mob(S,t,40,5.2-1.1*w,12-1.1*w,6.4,seed=8,walk=1);[emu(S,(x,4.4-1.1*w+.3*abs(x),0),0,1.05,eyes='half',walk=t*1.3+i*.4,i=i,hat='tin' if i==1 else None) for i,x in enumerate((-.95,0,.95))]
    for i in range(2):bush(S,(-1.15+2.3*i,-.4,-.05),1.2,i)
    return C((.0,-3.4,1.0),(0,-2.7,1.6),(0,3,1.35),(0,3,1.5),48,44,3,-2),WIDE
def s13(S,t,u):
    land(S,t=t);T=.86;j=t>T;f=(not j) and int(t*12)%2;emu(S,(-.62,1.25,0),16,1.12,eyes='half',gaze=(.5,.7),neck=16 if j else 0,nyaw=0,tilt=10*j);emu(S,(1.55,3.4,0),-14,1.0,eyes='half',lod=1)
    crouch(S,'gun',(.52,.95,.12),-14,eyes='open' if not j else 'wide',gaze=(-.5,.5),brow='angry' if not j else 'worried',mouth='yell' if not j else 'wob',sweat=3*j,hl=('w',(.0,.50,1.02)),hr=('w',(.22,.62,1.04)))
    for i in range(3):S.box((.50,.34,.24),(-.5+.5*i,.15,.12),(206,176,124),rz(6*rnd(i)),top=.86)
    lewis(S,(.0,.10,.74),rz(4)@rx(-7*j),1.15,f,0,t);[S.box((.10+.15*v,.04,.10+.15*v),(.02+.10*sn(i*2+t*3),.0,1.02+.9*v),(130,126,134),ry(i*40+t*60),flag=2,lw=5) for i in range(5*j) for v in[((t*.9+i/5)%1)]]
    if j:
        for i in range(5):v=t-T;r=random.Random(i);S.box((.07,.07,.12),(.05+(r.random()-.5)*2.4*v,.0,.9+2.6*v*r.random()+1.2*v-4*v*v),(120,124,136),ry(i*70+v*500),lw=5)
    return C((.4,-2.9,1.3),(-.05,-2.4,1.55),(0,1,1.35),(0,1,1.55),46,42,-5,3),DAY
# ---------------- the truck
def s14(S,t,u):
    land(S,t=t);k=bk((t-.75)*4);x=1.9-1.7*ea(t*1.4);q,R=truck(S,(x,1.7,0),t*(t<.75),0,.4)
    lewis(S,q((.95,-.1,1.42+1.0*(1-k))),rz(-90),1.1);crouch(S,'gu2',(x+1.25,1.80,1.0),-20,eyes='open',brow='angry',mouth='grin',hr=(.36,-.22,1.9) if t>1.1 else None);bloke(S,'maj',(-.80,.6,0),14,eyes='happy' if t>1. else 'open',brow='up',mouth='smile',hl=(-.36,-.28,1.9) if t>1. else None);dust(S,(x+1.9,1.2,0),t,5,.7);return C((-.5,-4.2,1.3),(.15,-3.8,1.6),(.25,1,1.4),(.25,1,1.5),52,50,4,-2),DAY
def run(S,t,sp=5.):
    """ground streaming past"""
    land(S,t=t)
    for i in range(9):x=((i*1.9+sp*t)%17)-8.5;bush(S,(x,5.4+.5*(i%3),0),.7,i)
    for i in range(10):x=((i*1.7+sp*1.5*t)%17)-8.5;S.box((.7,.08,.03),(x,.2+.1*(i%3),.03),dk_(DIRT,.8),lw=4)
def s15(S,t,u):
    run(S,t);k=ea((t-.55)*1.1);q,R=truck(S,(.75+.9*k,2.5,0),t,0,1.);crouch(S,'gu2',(2.1+.9*k,2.55,1.0+.05*sn(t*18)),-24,eyes='wide',brow='angry',mouth='yell',hl=(-.5,-.2,1.9));lewis(S,q((.75,-.1,1.42)),rz(-90)@rx(6*sn(t*16)),.95)
    for i,(x,y) in enumerate(((1.3-2.0*k,1.0),(2.5-2.2*k,1.35))):emu(S,(x,y,0),-90,1.0,eyes='half',walk=t*3.1+i*.4,nyaw=84,neck=6,i=i,amp=46)
    dust(S,(2.6,1.0,0),t,9,1.2,dx=1.4);return C((-.3,-3.6,1.3),(.0,-3.3,1.6),(.0,1,1.45),(-.05,1,1.6),50,48,-5,3),WIDE
def s16(S,t,u):
    run(S,t,6);b=abs(sn(t*13));q,R=truck(S,(-.35,1.7,0),t,0,1.6);z=1.0+.42*b;crouch(S,'gu2',(.62,1.72,z),0,eyes='wide',gaze=(0,sn(t*13)),brow='worried',mouth='yell',sweat=2,root=None,hl=(-.5,-.1,1.7+.4*b),hr=(.5,-.1,2.1-.4*b),head=(0,0,14*sn(t*13)));lewis(S,q((1.75,-.15,1.55+.35*abs(sn(t*13+1)))),rz(-90+30*sn(t*9))@rx(30*sn(t*13)),1.0,int(t*12)%3==0)
    dust(S,(1.4,1.0,0),t,8,1.0);return (lambda u,q_:((.45+.04*sn(q_*31),-2.9,1.6+.05*sn(q_*37)),(.45,1,lp(1.65,1.8,u)),46,lp(-3,3,u)+1.6*sn(q_*29))),DAY
def s17(S,t,u):
    T=.84;h=t>T;land(S,t=t);gum(S,(-1.05,2.1,0),1.15);x=2.6-2.05*min(1,t/T);d=max(0,t-T);R0=11*math.exp(-d*3)*h;q,R=truck(S,(x+.12*h,1.9,.12*h),t*(not h),0,1-h,c=(150,80,66));
    if h:
        [S.box(((.12+.2*v),.05,(.12+.2*v)),(-1.15+.2*rnd(i),1.3,1.1+1.0*v),(214,214,220),ry(i*40+t*60),flag=2,lw=5) for i in range(7) for v in[((t*.9+i/7)%1)]]
        for i in range(12):r=random.Random(i);S.box((.24,.05,.16),(-1.7+1.8*r.random(),1.4,max(.05,3.4-2.6*d-1.0*r.random()+.1*sn(t*5+i))),(104,140,92),ry(i*40+t*120),lw=5)
        S.limb((-.3,1.15,.38),(-.3,1.15,.38+.01),.7,(44,38,42)) if 0 else None
    emu(S,(.80,.55,0),-14 if not h else 6,1.05,eyes='wide' if t<T else 'half',gaze=(-.8 if t<1.2 else 0,0),nyaw=-24*(t<1.2),neck=4);return C((.6,-3.9,1.4),(.05,-3.5,1.8),(.0,1,1.45),(.0,1,1.6),50,48,5,-3),DAY
def s18(S,t,u):
    land(S,sky=DUSK,sun=(1.2,3.4),clouds=0);S.box((3.4,2.2,.9),(-.1,2.0,.30),(176,88,58),rz(6),top=.6);S.box((1.8,1.2,.3),(-.1,2.0,.82),(190,100,66),top=.8);n=t>.85;emu(S,(-.05,1.95,.95),0,.95,eyes='half',hat='tin',bino=1 if not n else 0,nyaw=34*sn(t*2.6) if not n else 0);mob(S,t,9,4.8,7,3.0,seed=11);[emu(S,(x,.55,0),180-x*10,.8,hat='tin',lod=1,nyaw=170,i=i) for i,x in enumerate((-1.0,1.05))];return C((-.5,-3.6,1.1),(0,-2.7,2.1),(0,2,2.0),(0,2,2.55),48,44,-4,2),HOT
def s19(S,t,u):
    land(S,sky=DUSK,sun=(-1.1,2.9),clouds=0);bullets(S,(.1,.35,.03),46,box=(2.6,1.0,.16),seed=30)
    for i,(w,x) in enumerate((('maj',-.62),('gun',.12),('gu2',.82))):bloke(S,w,(x,2.2+1.05*t+.3*i,0),180,walk=t*1.2+i*.3,amp=18,lean=(12,0),head=(0,14,0))
    [emu(S,(q*1.45,2.4+.5*k,0),-q*62,1.0,eyes='half',nyaw=-q*(4),lod=k,i=k) for q in(-1,1) for k in(0,1)];return C((.2,-3.0,1.0),(0,-2.7,1.7),(0,2.5,1.35),(0,2.5,1.5),48,46,3,-1),HOT
def s20(S,t,u):
    office(S,(150,166,150));k=ea((t-.85)*5)
    def f(im,d):
        W,H=im.size;txt(im,'ARMY REPORT',.5,.12,int(W*.12));[d.line([(.1*W,y*H),(.9*W,y*H)],fill=INK,width=5) for y in(.20,)];txt(im,'DEAD: 0',.5,.36,int(W*.19));txt(im,'HURT: 0',.5,.60,int(W*.19))
    def g(im,d):f(im,d);txt(im,'DIGNITY: 1',.5,.84,int(im.width*.17),(200,40,40))
    card(S,(-.05,.25,1.78),1.45,1.30,('rep',t>.88),(250,244,226),g if t>.88 else f,R=ry(-3+1.5*sn(t*3)));r=bloke(S,'maj',(-.05,.85,.92),0,eyes='open' if t<.88 else 'closed',gaze=(0,.4),brow='worried',mouth='flat' if t<.88 else 'wob',hl=('w',(-.76,.18,1.75)),hr=('w',(.68,.18,1.75)),sweat=2*(t>.88));return C((.4,-3.5,1.9),(0,-2.9,2.2),(0,.5,2.10),(0,.5,2.16),46,44,-3,2),ROOM
def s21(S,t,u):
    office(S,(120,70,64));[S.box((.9,.08,3.4),(x,2.25,2.7),(150,40,48),top=.96) for x in(-1.5,1.5)];oz(S,0,3.35,1.0);S.box((1.3,.6,1.15),(0,.35,.57),(130,82,54),top=1.05);S.box((1.5,.75,.09),(0,.33,1.18),(150,98,64));r=bloke(S,'pol',(0,1.0,.12),0,eyes='open',gaze=(.9*sn(t*4),0),brow='up',mouth='m2' if int(t*8)%2 else 'flat',hl=(-.30,-.52,1.32),hr=(.52,-.36,2.02))
    p=r['R'][0]+A([0,-.10,-.24]);a=ry(12*sn(t*5));S.box((.14,.03,.30),p,(200,50,54),a);S.box((.30,.05,.30),p+a@A([0,-.02,-.28]),(238,198,84),a@ry(45));S.box((.15,.055,.15),p+a@A([0,-.03,-.28]),(255,232,150),a);return C((-.6,-3.2,1.6),(.05,-2.6,1.95),(.08,.6,1.8),(.1,.6,1.98),46,43,4,-2),SPOT
# ---------------- the emus
def s22(S,t,u):
    land(S,sky=(196,206,196),c=(190,120,86),clouds=0);emu(S,(0,1.0,0),0,1.15,eyes='closed' if 1.75<t<1.86 or .5<t<.6 else 'half',medal=1);S.box((.05,.04,.5),(1.35,3,.25),(150,120,80));S.box((.30,.30,.30),(-2.2+1.4*t,3.4,.18+.05*abs(sn(t*6))),(176,140,90),ry(t*200),top=.9);return C((0,-3.2,2.1),(0,-2.1,2.45),(0,1,1.72),(0,1,2.05),46,43,0,0,e=lambda x:x),dict(DAY,amb=(.54,.53,.52))
# ---------------- round two
def s23(S,t,u):
    land(S,sky=(226,110,80),sun=(0,3.0),clouds=0);k=ea(t*1.2)
    for i,(w,x) in enumerate((('gun',-.80),('maj',0),('gu2',.80))):r=bloke(S,w,(x,4.2-2.6*k+.25*(i!=1),0),-x*5,eyes='open',brow='angry',mouth='flat' if i!=1 else 'grin',walk=t*1.35+i*.5,amp=24,hl=(-.16,-.44,1.15),hr=(.20,-.40,1.15));lewis(S,(x+.02,3.62-2.6*k+.25*(i!=1),1.12),rz(-x*5-20)@rx(16),.85,legs=0)
    dust(S,(-1.6,3.6-2.4*k,0),t,8,1.2,dx=1.6);return C((0,-3.0,.5),(0,-2.7,.9),(0,1.5,1.5),(0,1.5,1.7),50,46,-4,3),HOT
def s24(S,t,u):
    S.box((14,.1,14),(0,3.4,2),RED,ink=False,jit=0,flag=1);[S.box((.9,.04,9),A([0,3.3,1.9])+ry(i*36+t*30)@A([0,0,4.5]),(226,120,60),ry(i*36+t*30),ink=False,flag=1,top=2.2,jit=0) for i in range(10)];S.box((14,8,.06),(0,0,-.03),(120,50,46),ink=False,jit=0);k=ea(t*3);bloke(S,'maj',(-1.25+.62*k,.9,0),24,eyes='open',gaze=(.8,-.2),brow='angry',mouth='flat');emu(S,(1.30-.60*k,.9,0),-24,1.05,eyes='half',gaze=(-.8,0),hat='tin');return C((0,-3.4,1.6),(0,-2.7,1.85),(0,.8,1.75),(0,.8,1.92),46,43,-3,2),SPOT
def board(S,key,fn,x=0,z=2.15,w=2.3,h=2.1):S.box((w+.16,.08,h+.16),(x,1.75,z),(140,92,58));card(S,(x,1.69,z),w,h,key,(46,78,66),fn,edge=(46,78,66));[S.box((.09,.09,z),(x+q*(w/2-.1),1.8,z/2),(120,78,50)) for q in(-1,1)]
CH=(244,244,232)
def s25(S,t,u):
    office(S,(196,180,140));n=int(min(1,t/.7)*9860);m=int(min(1,max(0,t-.88)/.6)*986)
    def f(im,d):
        W=im.width;txt(im,f'{n:,}',.60,.22,int(W*.27),CH);txt(im,'BULLETS',.60,.41,int(W*.11),CH)
        if t>.88:txt(im,str(m),.60,.64,int(W*.27),(255,214,90));txt(im,'BIRDS',.60,.83,int(W*.11),(255,214,90))
    board(S,('b25',n,m),f,.12,2.45);bloke(S,'maj',(-.70,.75,0),16,eyes='happy' if t>1.2 else 'open',gaze=(.5,-.2),brow='up',mouth='grin',hr=('w',(-.12,1.35,1.95)),hl=None);return C((.5,-3.7,1.8),(.05,-3.3,2.0),(.0,1,2.0),(.0,1,2.1),48,46,3,-2),ROOM
def s26(S,t,u):
    office(S,(196,180,140))
    def f(im,d):
        W=im.width;txt(im,'9,860',.60,.15,int(W*.19),CH);txt(im,'\u00f7 986',.60,.36,int(W*.19),(255,214,90));d.line([(.32*im.width,.50*im.height),(.90*im.width,.50*im.height)],fill=CH,width=10)
        if t>.85:txt(im,'10.00',.62,.69,int(W*.25),CH);d.ellipse([.30*im.width,.53*im.height,.95*im.width,.86*im.height],outline=(255,92,72),width=14)
    board(S,('b26',t>.85),f,.12,2.45);k=ea((t-.85)*5);bloke(S,'maj',(-.70,.75,0),14,eyes='open',gaze=(-.9*k+.4*(1-k),0),brow='worried' if k>.5 else 'up',mouth='wob' if k>.5 else 'smile',sweat=int(3*k),hr=(.14,-.42,1.25),hl=(-.14,-.42,1.25));return C((-.3,-3.6,1.9),(.05,-3.2,2.05),(0,1,2.02),(0,1,2.1),47,45,-3,2),ROOM
def s27(S,t,u):
    land(S,t=t);emu(S,(0,.9,0),-6,1.15,eyes='half',gaze=(-.9,0),brow='sly',tilt=9);return C((0,-2.0,2.05),(0,-1.3,2.15),(0,1,2.12),(0,1,2.18),42,40,4,-2),DAY
def s28(S,t,u):
    land(S,t=t);mob(S,t,34,4.6,12,6,seed=14);[emu(S,(x,1.25+.35*abs(x),0),-x*8,1.0,eyes='half',chew=t+i*.13,duck=0,i=i) for i,x in enumerate((-.92,0,.92))];wheat(S,t,-2.2,2.2,2.6,3.6);S.box((.10,.10,1.5),(1.45,.55,.75),(150,104,68));card(S,(1.30,.48,1.42),.9,.46,'keep',(250,240,214),lambda im,d:(txt(im,'NO',.5,.28,88),txt(im,'EMUS',.5,.70,88)),R=ry(7)) if 0 else None;return C((-.9,-3.0,1.4),(.2,-2.9,1.75),(0,2,1.45),(0,2,1.65),48,46,-4,3),WIDE
def nope(S,t,yr,hit,big=0):
    office(S,((150,166,150),(166,150,170),(176,150,104))[yr%3])
    def cal(im,d):W,H=im.size;d.rectangle([5,5,W-5,.24*H],fill=(206,50,46));txt(im,str(yr),.5,.62,int(W*.42))
    card(S,(-.42,2.28,3.12),1.15,.95,('cal',yr),(250,244,226),cal);j=t>hit;S.box((1.9,.8,.09),(.25,.75,1.02),(130,82,54));S.box((1.8,.7,1.0),(.25,.8,.5),(112,70,48));bloke(S,'maj' if not big else 'maj',(.58,1.45,0),-10,eyes='half' if not big else ('half' if not j else 'open'),gaze=(-.4,.2),brow='flat' if not (big and j) else 'angry',mouth='flat' if not j else ('yell' if big else 'flat'),head=(14*sn(t*16)*j,0,0),hl=(-.24,-.46,1.28),hr=(.24,-.46,1.28) if not big else (.42,-.34,1.95 if not j else 1.35))
    bloke(S,'far',(-.62,.30,-.05),22,eyes='wide' if not j else 'closed',gaze=(.7,0),brow='worried',mouth='o' if not j else 'frown',hl=(-.12,-.44,1.3),hr=(.16,-.44,1.3),hat=None)
    if j:S.box((1.25,.04,.50),(.36,.22,1.62),RED,ry(-9),front=img(('np',big),1.25,.50,RED,lambda im,d:txt(im,'NOPE' if not big else 'HELL NO',.5,.52,120 if not big else 104,(255,246,226)),10),jit=0)
def s29(S,t,u):nope(S,t,1934,.42);return C((-.5,-3.2,1.7),(0,-2.9,1.85),(0,.8,1.85),(0,.8,1.92),46,44,-3,0),ROOM
def s30(S,t,u):nope(S,t,1943,.42);return C((.6,-3.1,1.8),(.1,-2.8,1.9),(0,.8,1.85),(0,.8,1.92),45,43,3,0),ROOM
def s31(S,t,u):nope(S,t,1948,.86,1);return C((-.3,-3.1,1.7),(.2,-2.3,2.0),(0,.8,1.85),(.2,.8,2.05),46,42,-3,3),ROOM
# ---------------- today
def s32(S,t,u):
    land(S,t=t);mob(S,t,64,2.6,15,8,seed=21);[emu(S,(x,1.2+.3*abs(x),0),-x*7,1.05,eyes='half',chew=t+i*.2 if i==1 else 0,i=i) for i,x in enumerate((-.85,.1,1.0))];return C((0,-2.2,1.8),(0,-3.8,3.4),(0,2,1.9),(0,4,1.35),44,52,-3,2),WIDE
def coin(S,p,s,yaw,t):
    p=A(p,float);R=rz(yaw);G=(206,210,220);D=(120,124,140)
    for i in range(18):S.box((.40*s,.20*s,1.12*s),p+R@ry(i*20)@A([0,0,.49*s]),(182,186,198),R@ry(i*20),ink=False,jit=0)
    for f in(-1,1):
        for i in range(18):S.box((.38*s,.02,1.05*s),p+R@(A([0,f*.115*s,0])+ry(i*20+10)@A([0,0,.46*s])),G,R@ry(i*20+10),ink=False,jit=0)
        for i in range(36):
            for q,w,c in((1.03,.045,INK),(.90,.02,D)):S.box((.185*s*q,.012,w*s),p+R@(A([0,f*.132*s,0])+ry(i*10)@A([0,0,q*s])),c,R@ry(i*10),ink=False,jit=0)
        L=[(c,a,.755) for c,a in zip('AUSTRALIA' if f<0 else 'AILARTSUA',np.linspace(-62,62,9))]
        for k,(c,a,q) in enumerate(L):S.box((.20*s,.012,.23*s),p+R@(A([0,f*.136*s,0])+ry(a)@A([0,0,q*s])),G,R@ry(a),front=img(('ct',c),.20*s,.23*s,G,lambda im,d:txt(im,c,.5,.5,int(im.height*.86),(64,66,80)),0),ink=False,jit=0)
    S.box((.40*s,.012,.24*s),p+R@A([0,-.136*s,-.74*s]),G,R,front=img(('ct','50'),.40*s,.24*s,G,lambda im,d:txt(im,'50',.5,.5,int(im.height*.9),(64,66,80)),0),ink=False,jit=0)
def rays(S,t,c1=(48,96,104),c2=(66,124,128),y=4.2,z=1.9,n=10):
    S.box((16,.1,16),(0,y+.3,z),c1,ink=False,jit=0,flag=1);[S.box((.9,.04,9),A([0,y,z])+ry(i*360/n+t*22)@A([0,0,4.5]),c2,ry(i*360/n+t*22),ink=False,flag=1,top=2.2,jit=0) for i in range(n)]
def s33(S,t,u):
    rays(S,t);k=ea(t*1.15);y=-540*(1-k);coin(S,(0,1.6,1.95+.5*sn(math.pi*min(1,t*1.1))),1.08,y,t)
    if t>.86:kk=bk((t-.86)*5);emu(S,(0,1.22,1.05),0,.76*max(.05,kk),eyes='half',neck=-2)
    return C((-.5,-3.6,1.9),(0,-3.0,2.5),(0,1.4,1.85),(0,1.4,1.95),48,46,-4,2),SPOT
def s34(S,t,u):
    rays(S,t,(150,84,40),(186,112,52));coin(S,(0,1.6,1.95),1.08,3*sn(t*1.2),t);emu(S,(0,1.22,1.05),0,.76,eyes='closed' if 1.5<t<1.6 or 2.9<t<3.0 else 'half',medal=1,hat='slouch',chew=t);return C((0,-3.3,2.3),(0,-1.5,2.85),(0,1.4,1.9),(0,1.3,2.42),47,44,-1,1),SPOT
