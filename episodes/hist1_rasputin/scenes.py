"""Rasputin : every shot. f(S,t,u) draws the scene at pose time t and returns camera(real u,real t) and light."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../kit/paper'))
from sets import *
W_=(255,250,236);Y_=(255,206,60);R_=(255,92,72);G_=(150,226,96)
WARM=dict(light=(-2.2,-3.2,4.4),col=(.95,.74,.50),amb=(.36,.30,.36));COLD=dict(light=(-2.6,-3.4,4.6),col=(.66,.74,.95),amb=(.42,.46,.60),bg=(.11,.16,.33));DAY=dict(light=(-2.4,-3.4,4.6),col=(.92,.84,.72),amb=(.42,.40,.40));RIGHT=dict(light=(2.4,-3.6,4.2),col=(.95,.76,.54),amb=(.40,.34,.38));SPOT=dict(light=(-1.2,-3.6,5.),col=(1.05,.88,.62),amb=(.20,.18,.26))
def C(a,b,la,lb=None,f=36,f2=None,r=0,r2=None,e=ea):
    lb=la if lb is None else lb;f2=f if f2 is None else f2;r2=r if r2 is None else r2
    return lambda u,t:(mixp(a,b,e(u)),mixp(la,lb,e(u)),lp(f,f2,e(u)),lp(r,r2,e(u)))
chew=lambda t:('m1','flat','m2','flat')[int(t*7)%4]
def crumbs(S,p,t,c=(232,150,170)):
    for i in range(7):
        u=(t*1.3+i/7)%1;S.box((.03,.03,.03),A(p)+A([.18*rnd(i)*u*2,-.05-.1*u,-.9*u*u+.05]),[c,(255,246,232)][i%2],ry(i*40),ink=False)
# ---------------- hook
def h1(S,t,u):
    cellar(S);k=ea((t-.15)*2.2);r=man(S,'ras',(0,.2,0),0,eyes='wide' if t>.35 else 'open',gaze=(.45*k,.55*k),brow='up' if t>.35 else 'flat',mouth='flat' if t<1.5 else 'grin',hr=(.30,-.55,lp(1.15,1.62,k)),head=(0,3*k,0));h=r['R'][0];cake(S,h+A([-.02,-.08,.12]),s=1.7,poison=1)
    for i in range(6):v=(t*.6+i/6)%1;S.box((.035*(1-v)+.01,.01,.035*(1-v)+.01),h+A([-.02+.07*sn(t*3+i*2),-.1,.36+.34*v]),(150,230,96),ry(45),flag=3,ink=False)
    return C((.35,-2.9,1.95),(.05,-1.95,2.05),(.05,.2,1.85),(.08,.2,2.0),36,34,-2,1.5),WARM
def h2(S,t,u):
    cellar(S);z=1.02;S.box((2.5,.8,.08),(0,-.62,z),(248,240,224));S.box((.8,.5,.04),(0,-.62,z+.06),(214,222,232),top=1.1)
    for i,x in enumerate((-.24,0,.24)):cake(S,(x,-.64,z+.12),poison=t>.35+.25*i)
    k=sn(t*14)*.04;r=man(S,'fel',(0,.35,0),0,eyes='half',gaze=(0,.9),brow='sly',mouth='smirk',head=(0,14,4),hr=(.10+.18*sn(t*2.2),-.86,1.72+k),hl=(-.42,-.62,1.24));h,RR=r['R'];JR=rx(150)
    S.box((.15,.15,.22),h+A([0,-.03,-.02]),(120,160,110),JR,front=None);card(S,h+A([0,-.13,0]),.16,.16,'jar',(250,244,226),lambda im,d:skull(im,d),R=ry(180+8*sn(t*9)),d=.01)
    for i in range(22):v=(t*1.7+i/22)%1;S.box((.022,.022,.022),h+A([.12*rnd(i)*v,-.06,-.16-.42*v]),(140,230,90),ink=False,flag=1)
    return C((.5,-2.7,2.05),(.15,-2.05,1.95),(0,-.2,1.62),(0,-.3,1.56),36,34,2,-1),WARM
def h3(S,t,u):
    S.box((6,5,.1),(0,0,-.05),(248,240,224),ink=False,jit=0);S.box((6,.1,6),(0,2.4,2),(120,52,50),ink=False,jit=0);S.box((2.0,1.5,.05),(0,.0,.03),(214,222,232),top=1.05)
    n=0
    for j in range(3):
        for i in range(4):
            k=bk((t-.06*n)*5);n+=1
            if k>.02:cake(S,(-.66+i*.44,-.46+j*.44,.10+.6*(1-k)),s=2.1,poison=1);S.box((.13,.13,.02),(-.66+i*.44,-.46+j*.44-.02,.33+.6*(1-k)),(250,248,236),rz(rnd(i+j*7)*20),topt=img('sk',.13,.13,(150,206,96),lambda im,d:skull(im,d,.5,.42,.36),4))
    return C((.9,-2.9,2.3),(-.5,-2.3,2.0),(0,.05,.1),(0,0,.15),34,32,6,-3),WARM
def h4(S,t,u):
    cellar(S);b=ea((t-.3)*3) if t<1 else 1;up=1-ea((t-.45)*4);r=man(S,'ras',(0,.2,0),0,eyes='open' if t<1.9 else 'half',gaze=(0,.4*up),brow='up' if t>1.9 else 'flat',mouth='grin' if t<.42 else chew(t),hr=(.16+.2*(1-up),-.52,1.98 if up>.3 else 1.75),head=(3*sn(t*7),2*sn(t*14),0));h=r['R'][0];cake(S,h+A([-.02,-.10,.08]),bite=b,s=1.3,poison=1)
    if t>.45:crumbs(S,r['h']((0,-.24,-.24)),t,(150,206,96))
    return C((.25,-2.2,2.10),(.0,-1.35,2.08),(0,.2,1.98),(0,.2,2.06),36,32,2,-2),WARM
# ---------------- the story
def s1(S,t,u):
    bg(S,NIGHT);ground(S);S.box((1.5,.05,1.5),(3.6,11.5,7.2),(250,240,200),ry(20),flag=1);city(S,lambda i:bk((t-.05*abs(i-6))*3.2));snow(S,t,60,(-5,5,-2,7,0,8));return C((0,-6.5,1.1),(0,-3.4,2.0),(0,7,3.0),(0,7,3.7),44,42,-2,1),COLD
def s2(S,t,u):
    S.box((9,.1,6),(0,2.2,3),(52,92,120),ink=False,jit=0);[S.box((.14,.06,6),(x,2.12,3),(66,112,142)) for x in(-3,-2,-1,0,1,2,3)];S.box((9,7,.06),(0,-1,-.03),(150,54,60),ink=False,jit=0);S.box((1.2,.3,3.3),(.55,1.3,1.65),(150,44,54));S.box((1.36,.24,.2),(.55,1.3,3.35),(238,198,84));[S.box((.16,.3,.34),(.55+q*.66,1.3,3.4),(238,198,84),top=.2) for q in(-1,1)]
    k=ea(t*3);man(S,'emp',(.55,.7,0),-6,eyes='wide',gaze=(-.6*k,0),brow='up',mouth='o' if t>.7 else 'smile',head=(-10*k,0,-4*k),hl=(-.1,-.38,1.3),hr=(.1,-.38,1.3));man(S,'ras',(-.62+.10*k,.42,0),38,eyes='half',gaze=(.6,0),brow='sly',mouth=chew(t*1.4),lean=(8,0),head=(0,4,0),hr=(.25,-.52,1.95),hl=(-.12,-.60,1.9))
    return C((-.5,-3.3,2.1),(.05,-2.5,2.15),(.0,.6,1.85),(.0,.6,2.0),36,34,-2,2),RIGHT
def s3(S,t,u):
    cellar(S,.8);b=.03*abs(sn(t*2*math.pi/.4412))
    for who,x,y,yw in(('pur',-.95,.35,14),('fel',0,.0,0),('dmi',.95,.4,-14)):man(S,who,(x,y,0),yw,eyes='half',brow='angry',mouth='frown',lean=(5,0),hl=(-.02,-.36,1.32+b),hr=(.06,-.40,1.24+b),head=(0,6,0))
    return C((1.5,-3.2,1.35),(-1.2,-3.0,1.55),(0,.2,1.75),(0,.2,1.8),38,36,5,-4),SPOT
def s4(S,t,u):
    bg(S,NIGHT);ground(S)
    for i in range(16):x=((i*1.6-3.2*t)%22)-11;S.box((1.2,.6,2.6+rnd(i)*.9),(x,6,1.3),[(84,70,120),(60,82,130),(110,76,96)][i%3]);[S.box((.24,.04,.32),(x+q*.28,5.66,1.7),(255,204,90),flag=1) for q in(-1,1)];S.box((1.3,.7,.12),(x,6,2.66+rnd(i)*.45),(236,244,252))
    for i in range(6):x=((i*3.4-6*t)%20)-10;S.box((.1,.1,2.3),(x,2.2,1.15),(40,40,52));S.box((.3,.3,.36),(x,2.2,2.4),(255,214,120),flag=1)
    car(S,(.1+.15*sn(t*2),.3,0),t);[S.box((.1+.1*rnd(i),.1,.1),(1.2+((t*3+i*.21)%1.6),.0+.3*rnd(i+9),.1+.35*((t*3+i*.21)%1.6)*(1+rnd(i))),(255,255,255),ry(i*30),ink=False) for i in range(12)]
    snow(S,t*2,60,(-4,4,-2,5,0,5));return C((-1.9,-4.4,1.0),(-.9,-3.7,1.15),(0,.3,1.05),(0,.3,1.05),42,40,-4,3),COLD
def s5(S,t,u):
    cellar(S,.7);S.box((2.4,.3,3.4),(0,1.6,1.7),(110,62,48));S.box((1.5,.2,2.9),(0,1.5,1.45),(24,34,74),flag=1);a=ea(t*2.2)*96;P=rz(a);S.box((1.46,.1,2.84),A([-.73,1.38,1.43])+P@A([.73,0,0]),(150,86,56),P);k=ea((t-.25)*2)
    man(S,'ras',(0,1.55-.75*k,0),0,eyes='wide',brow='flat',mouth='flat',walk=k*1.0,amp=20);r_=S.boil
    def clk(im,d):
        W,H=im.size;d.ellipse([.06*W,.06*H,.94*W,.94*H],fill=(250,244,226),outline=INK,width=14)
        for i in range(12):x,y=.5+.36*sn(i*math.pi/6),.5-.36*cs(i*math.pi/6);d.ellipse([x*W-9,y*H-9,x*W+9,y*H+9],fill=INK)
        wob(d,(.5*W,.5*H),(.5*W,.24*H),16);wob(d,(.5*W,.5*H),(.53*W,.16*H),10)
    card(S,(1.08,1.40,2.55),.62,.62,'clk',(110,66,44),clk);snow(S,t,16,(-.6,.6,1.0,1.7,.2,2.9),3);return C((.9,-3.4,1.5),(.35,-2.3,1.7),(.35,1.2,1.7),(.12,1.0,1.85),40,38,3,-2),dict(WARM,light=(-2.4,-3.2,4.4))
def s6(S,t,u):
    cellar(S);table(S,cakes=3);k=ea((t-.05)*3.4);j=ea((t-.42)*3);r=man(S,'ras',(0,.55,0),0,eyes='wide',gaze=(0,1),brow='up',mouth='grin',lean=(10,0),hr=('w',mixp((.6,-.35,1.75),(.02,-.70,1.36),k) if j<=0 else mixp((.02,-.70,1.36),(.12,-.55,1.8),j)),hl=(-.4,-.5,1.22));cake(S,r['R'][0]+A([-.02,-.02,-.16+.24*j]),poison=1) if k>.9 else None
    return C((-.7,-2.3,1.95),(-.35,-1.7,1.75),(0,-.35,1.45),(.02,-.2,1.62),40,38,-5,0),WARM
def s7(S,t,u):
    cellar(S);b=ea((t-.12)*8);r=man(S,'ras',(0,.2,0),0,eyes='closed' if t>.2 else 'open',brow='up',mouth='yell' if t<.18 else chew(t),hr=(.15,-.5,1.98),head=(0,-3+5*sn(t*13),0));cake(S,r['R'][0]+A([-.03,-.1,.07]),bite=b,s=1.3,poison=1)
    if t>.15:crumbs(S,r['h']((0,-.24,-.2)),t,(150,206,96))
    return C((.35,-1.7,2.2),(.1,-1.25,2.12),(0,.2,2.02),(0,.2,2.05),36,34,5,0),WARM
def s8(S,t,u):
    cellar(S,.8);S.box((2.5,.8,.08),(0,-.4,1.02),(248,240,224));f=ea(t*1.7);glass(S,(.0,-.45,1.06),f*.95);B=A([.44,-.45,1.62+.02*sn(t*20)]);R=ry(-112);bottle(S,B,R);m=B+R@A([0,0,.53]);
    if t>.05:S.box((.035,.035,max(.05,m[2]-1.3)),(m[0]+.01,m[1],(m[2]+1.26)/2),(140,24,44),ink=False)
    for i in range(12):v=(t*1.8+i/12)%1;S.box((.022,.022,.022),(.12*rnd(i),-.46,1.9-.6*v),(140,230,90),ink=False,flag=1)
    return C((-.5,-2.0,1.75),(-.15,-1.45,1.55),(.06,-.4,1.42),(.03,-.4,1.38),34,32,-6,2),WARM
def s9(S,t,u):
    cellar(S);k=ea(t*4);r=man(S,'ras',(0,.2,0),0,eyes='closed',brow='up',mouth='o',hr=(.10,-.50,1.98),head=(0,-24*k,0));h=r['R'][0];glass(S,h+A([-.02,-.1,-.08]),max(.02,.95-1.4*t),rx(35*k)@ry(-30*k))
    return C((-.4,-1.9,1.75),(-.1,-1.5,1.8),(0,.2,1.95),(0,.2,2.0),36,34,-3,3),WARM
def s10(S,t,u):
    cellar(S);table(S,cakes=1);man(S,'ras',(-.62,.15,0),14,eyes='happy',brow='up',mouth='grin' if int(t*5)%2 else 'smile',hr=(.42,-.4,1.6+.1*sn(t*8)),hl=(-.32,-.62,1.2),head=(6*sn(t*8),0,5*sn(t*8)))
    man(S,'fel',(.74,.35,0),-10,eyes='wide',gaze=(-.9,0),brow='worried',mouth='wob',sweat=1+int(t*2.4)%4,hr=(.12,-.42,1.42),hl=(-.12,-.44,1.38),head=(2*sn(t*30),0,0))
    return C((.1,-4.6,2.0),(.55,-2.6,2.0),(.05,.3,1.62),(.62,.35,1.85),36,34,-1,2),WARM
def s11(S,t,u):
    S.box((9,.1,6),(0,2.2,3),(60,84,74),ink=False,jit=0);[S.box((.12,.06,6),(x,2.12,3),(72,100,88)) for x in np.arange(-3.6,4,.8)];S.box((9,7,.06),(0,-1,-.03),(120,80,60),ink=False,jit=0);S.box((1.0,.06,.8),(-.1,2.1,2.75),(232,190,80));S.box((.84,.07,.64),(-.1,2.09,2.75),(130,160,190))
    for who,x,y,yw in(('pur',-.85,1.0,16),('dmi',.05,1.2,0)):man(S,who,(x,y,0),yw,eyes='wide',gaze=(.5,0),brow='up' if t>.35 else 'flat',mouth='o' if t>.35 else 'flat')
    k=ea(t*3);man(S,'fel',(1.5-.62*k,.1,0),-38,eyes='wide',brow='worried',mouth='yell' if int(t*8)%3 else 'o',sweat=4,hl=(-.36,-.4,1.85+.08*sn(t*26)),hr=(.36,-.4,1.85-.08*sn(t*26)),walk=None if k>.98 else k*1.0,head=(0,-4,0))
    return C((-.6,-3.4,1.8),(.2,-2.5,1.95),(.1,.6,1.75),(.4,.4,1.9),40,36,-4,3),WARM
def s12(S,t,u):
    cellar(S,.8);r=man(S,'fel',(0,.6,0),0,eyes='wide',brow='worried',mouth='wob',sweat=4,hr=(.05+.02*sn(t*50),-.70,1.66+.015*sn(t*61)),hl=(-.10,-.54,1.58),gun='R',elb=(.2,.2));return C((.55,-2.2,1.85),(.28,-1.7,1.9),(.02,.3,1.9),(.02,.3,1.92),36,32,-4,2),SPOT
def s13(S,t,u):
    cellar(S);k=ea((t-.10)*2.6);R=rx(-80*k);man(S,'ras',(0,.2,0),0,eyes='wide' if t<.4 else 'x',brow='up',mouth='o',root=R,holes=1,hl=(-.75,-.2,1.9),hr=(.75,-.2,1.9))
    if t<.17:flash(S,(-.05,-1.0,1.7),.8)
    return C((0,-3.0,1.9),(.2,-2.3,2.5),(0,.2,1.6),(0,1.1,.35),40,40,0,5),WARM
def s14(S,t,u):
    S.box((12,.1,8),(0,5,3),(92,46,44),ink=False,jit=0)
    S.box((9,9,.06),(0,1,-.03),(96,70,60),ink=False,jit=0);[S.box((8,.02,.02),(0,-2+i*.7,.005),(74,52,46),ink=False) for i in range(10)];S.box((2.6,3.4,.03),(0,1.2,.01),(140,44,50));S.box((2.2,3.0,.03),(0,1.2,.02),(196,150,80));S.box((2.0,2.8,.03),(0,1.2,.03),(130,40,50))
    man(S,'ras',(0,.1,.28),0,eyes='closed',brow='flat',mouth='flat',root=rx(-90),holes=1,hl=(-.7,-.05,1.35),hr=(.7,-.05,1.35));k=ea(t*1.6);r=man(S,'fel',(1.0,2.35,0),-28,eyes='wide',gaze=(-.3,1),brow='worried',mouth='wob',lean=(14*k,0),head=(0,20*k,0),hr=(.15,-.62,1.25),hl=(-.18,-.4,1.3))
    return C((-.7,-2.6,3.3),(-.3,-1.7,3.0),(.2,1.2,.6),(.25,1.6,.9),36,34,-5,3),WARM
def s15(S,t,u):
    S.box((6,6,.06),(0,1,-.03),(130,40,50),ink=False,jit=0);o=t>.72;man(S,'ras',(0,.0,.28),0,eyes='wide' if o else 'closed',brow='angry' if o else 'flat',mouth='flat',root=rx(-90),hl=(-.7,-.05,1.2),hr=(.7,-.05,1.2));j=0 if not o else math.exp(-(t-.72)*6)
    return (lambda u,q:((0,1.75-.0*u,lp(2.5,2.0,ea(u))-.35*ea((q-.72)*9)),(0,2.02,.3),34,lp(-5,2,u)+5*j*sn(q*50))),dict(WARM,light=(-2.,-1.2,4.4),at=(0,2,.3))
def s16(S,t,u):
    cellar(S);k=ea(t*4);sh=.03*sn(t*42);r=man(S,'ras',(-.66,.35,0),40,eyes='wide',gaze=(.5,0),brow='angry',mouth='yell',holes=1,lean=(8,0),hr=('w',(lp(.0,.34,k)+sh,.16,1.72)),hl=('w',(lp(-.1,.34,k)+sh,.52,1.74)))
    man(S,'fel',(.66,.35,.10*k),-40,eyes='wide',brow='up',mouth='yell',sweat=4,head=(4*sn(t*40),-12,0),hl=(-.55,-.1,2.0+.15*sn(t*22)),hr=(.6,-.1,2.05-.15*sn(t*22)));return C((-.6,-3.3,1.7),(.2,-2.2,1.95),(0,.3,1.75),(.02,.3,1.95),38,34,-7,5),RIGHT
def court(S):
    bg(S,NIGHT);ground(S);S.box((16,.4,3.0),(0,6,1.5),(196,150,70));S.box((16.2,.6,.16),(0,6,3.05),(236,244,252))
    for i in range(9):S.box((.9,.06,1.5),(-6.4+i*1.6,5.77,1.2),(110,80,50));S.box((.7,.07,1.2),(-6.4+i*1.6,5.75,1.2),(255,204,90) if i%3==0 else (50,60,100),flag=1)
def s17(S,t,u):
    court(S);x=2.6-2.9*t;man(S,'ras',(x,1.4,0),-50,eyes='wide',gaze=(-.5,0),brow='up',mouth='yell',walk=t*2.6,amp=44,lean=(14,0),holes=1)
    for i in range(9):
        q=t-i*.19
        if q>0:S.box((.22,.32,.02),(2.6-2.9*(i*.19)+.1,1.4+(.13 if i%2 else -.13),.01),(150,170,206),ink=False)
    for i in range(10):v=(t*3+i*.1)%1;S.box((.07,.07,.07),(x+.2+.7*v,1.3+.3*rnd(i),.05+.5*v*(1-v)*2),(255,255,255),ry(i*40),ink=False)
    snow(S,t,60,(-4,4,-2,5,0,5));return (lambda u,q:((lp(1.6,-1.7,u),-3.3,1.0),(2.6-2.9*q-.2,1.4,1.35),40,lp(4,-4,u))),COLD
def s18(S,t,u):
    court(S);B=.4412;q=t%B;n=int(t/B);r=man(S,'pur',(-.25,1.2,0),16,eyes='half' if q>.1 else 'closed',brow='angry',mouth='yell' if q<.2 else 'frown',hr=(.72,-.62,1.66+.14*math.exp(-q*14)),hl=(.50,-.62,1.58),gun='R',elb=(.2,.2),lean=(4-7*math.exp(-q*12),0))
    if q<.09 and n in(0,1,2,3):flash(S,r['muz']+A([.08,-.06,0]),.22)
    if q>.05:[S.box((.07+.1*q,.02,.07+.1*q),r['muz']+A([.05*rnd(i)+.05*q,-.02*i,.1+q*(.5+.3*i)]),(200,206,220),ry(i*30+t*60),ink=False) for i in range(4)]
    snow(S,t,50,(-3,3,-2,5,0,5));return C((1.0,-1.9,1.55),(.5,-1.6,1.75),(.25,.8,1.75),(.22,.7,1.8),38,36,6,-2),COLD
def bundle(S,p,R=I3,ropes=3):
    q=lambda v:A(p,float)+R@A(v);S.box((1.75,.56,.5),q((0,0,0)),(96,112,150),R,name='bundle');S.box((.34,.40,.36),q((-1.0,0,-.02)),(44,32,28),R,name='bh');[S.box((.30,.17,.22),q((1.0,s*.14,.02)),(110,66,44),R) for s in(-1,1)]
    for i in range(ropes):S.box((.09,.62,.56),q((-.5+.5*i,0,0)),(222,186,110),R)
def s19(S,t,u):
    court(S);n=min(3,int(t/.4412)+1);k=(t%.4412)/.4412;bundle(S,(0,.7,.3+.05*math.exp(-k*6)*(t<1.35)),ropes=n)
    for who,x,y,yw in(('dmi',-.95,1.75,10),('fel',.0,1.95,0),('pur',.95,1.75,-10)):man(S,who,(x,y,0),yw,eyes='open',gaze=(0,1),brow='worried' if who=='fel' else 'flat',mouth='frown',lean=(14,0),head=(0,14,0),hl=(-.18,-.5,1.05+.12*k),hr=(.18,-.5,1.05+.12*k),sweat=2 if who=='fel' else 0)
    snow(S,t,40,(-3,3,-1,5,0,5));return C((-1.1,-3.0,2.5),(.5,-2.5,2.2),(0,1.1,.9),(0,1.1,1.0),40,38,-4,4),COLD
def hole(S,z=0):
    ground(S);S.box((2.5,2.0,.07),(0,.2,.0),(20,34,66),jit=.05)
    for a in range(10):q=a*.63;S.box((.7,.44,.14),(1.5*cs(q),.2+1.2*sn(q),.07),(236,244,252),rz(q*57+90)@rx(8),jit=.06)
def s20(S,t,u):
    bg(S,NIGHT);hole(S);S.box((14,1.2,.35),(0,3.2,3.9),(96,84,110));[S.box((.14,.14,.9),(x,2.75,4.5),(60,54,76)) for x in np.arange(-5,5.2,.6)];S.box((14,.2,.14),(0,2.75,4.98),(60,54,76));[S.box((1.0,1.0,4),(q*4.2,3.3,2),(110,98,124)) for q in(-1,1)]
    for who,x in(('dmi',-1.),('fel',0),('pur',1.)):man(S,who,(x,3.35,3.7),0,eyes='open',gaze=(0,1),head=(0,22,0),lean=(10,0),legs=False,hl=(-.3,-.45,1.5),hr=(.3,-.45,1.5))
    q=max(0,t-.12);z=4.3-4.9*q*q;hit=.12+math.sqrt(4.2/4.9)
    if t<hit:bundle(S,(0,.55+1.4*max(0,1-q*1.4),z),ry(-30-70*q)@rx(30*q))
    else:
        v=t-hit
        for i in range(34):
            a=i*2.4;r=random.Random(i);sp=.5+1.0*r.random();zz=(2.6+2.8*r.random())*v-4.9*v*v
            if zz>-.1:S.box((.13,.13,.16),(sp*cs(a)*v*1.8,.3+sp*sn(a)*v*1.6,zz+.1),[(120,170,220),(230,242,252)][i%2],ry(i*40+v*200),lw=5)
    snow(S,t,50,(-4,4,-2,5,0,6));return (lambda u,q_:((lp(-.6,.2,u),-4.6,lp(.8,1.3,u)),(0,1.0,lp(3.1,1.0,ea((q_-.15)*1.3))),44,lp(-5,3,u))),COLD
def s21(S,t,u):
    bg(S,NIGHT);hole(S);city(S,y=11,dome=False);S.box((.2,.36,.13),(.95,-.95,.16),(110,66,44),rz(50));S.box((.2,.18,.34),(1.02,-.88,.34),(110,66,44),rz(50));k=2.2*t
    for i in range(3):v=(t*.7+i/3)%1;S.box((.10*v+.03,.02,.10*v+.03),(.12*rnd(i+4),.2,.06+.12*v),(180,214,240),ry(45),ink=False)
    snow(S,t*.6,70,(-4,4,-2,7,0,6));return C((.3,-3.6,1.7),(.1,-3.0,1.35),(.15,.6,.7),(.15,.6,.75),40,38,0,0),COLD
# ---------------- one problem
def morgue(S):
    S.box((9,.1,6),(0,2.6,3),(150,196,190),ink=False,jit=0)
    for j in range(7):
        for i in range(9):S.box((.84,.05,.52),(-3.5+i*.88,2.53,.3+j*.56),(168,212,206) if (i+j)%2 else (156,202,196),lw=5)
    S.box((9,8,.06),(0,-1,-.03),(120,140,146),ink=False,jit=0);S.box((.05,.05,2),(0,1.0,4.6),(60,60,70));S.box((1.0,.6,.3),(0,1.0,3.62),(60,90,84),top=.5);S.box((.7,.4,.05),(0,1.0,3.45),(255,240,190),flag=1)
def slab(S,y=-.1):S.box((2.7,.95,.12),(0,y,.92),(176,186,196));[S.box((.14,.14,.9),(q*1.1,y,.45),(110,120,130)) for q in(-1,1)]
def s22(S,t,u):
    morgue(S);slab(S);S.box((2.2,.7,.34),(.0,-.1,1.15),(244,246,244),name='sheet',top=.9);[S.box((.16,.14,.3),(1.2,-.1+q*.12,1.2),(226,184,150),ry(12)) for q in(-1,1)];S.box((.02,.2,.26),(1.32,-.3,1.12),(250,236,190))
    k=ea((t-.55)*5);man(S,'doc',(-.1,.75,0),0,eyes='open' if k<.5 else 'half',gaze=(0,.9*(1-k)),brow='flat' if k<.5 else 'up',mouth='m2' if .75<t<.95 or 1.05<t<1.25 else 'flat',head=(0,20*(1-k),0),lean=(8*(1-k),0),hl=(-.32,-.5,1.32),hr=(.32,-.5,1.32));return C((.0,-3.4,2.75),(.0,-2.9,2.5),(0,.4,1.45),(0,.5,1.65),36,34,0,0,e=lambda x:x),dict(DAY,amb=(.44,.46,.46))
def rep(im,d):
    txt(im,'AUTOPSY',.5,.09,150);W,H=im.size;wob(d,(.12*W,.165*H),(.88*W,.165*H),9)
    for y,s in((.26,'STABBED'),(.36,'DROWNED'),(.46,'POISON')):d.text((.12*W,y*H),s,font=ImageFont.truetype(FONT,86),fill=INK,anchor='lm');wob(d,(.62*W,(y+.03)*H),(.88*W,(y+.03)*H),6)
    for y in(.60,.66,.72,.78,.84,.90):wob(d,(.12*W,y*H),((.86-.2*(y>.88))*W,y*H),6,(150,140,136))
def s23(S,t,u):
    S.box((8,8,.1),(0,0,-.05),(92,60,46),ink=False,jit=0);[S.box((8,.03,.02),(0,-3+i*.8,.01),(70,44,36),ink=False) for i in range(9)]
    def r2(im,d):txt(im,'AUTOPSY',.5,.10,150);W,H=im.size;wob(d,(.12*W,.18*H),(.88*W,.18*H),9);d.text((.12*W,.30*H),'POISON:',font=ImageFont.truetype(FONT,150),fill=INK,anchor='lm');[wob(d,(.12*W,y*H),((.86-.2*(y>.88))*W,y*H),6,(150,140,136)) for y in(.62,.68,.74,.80,.86,.92)]
    S.box((1.9,2.5,.03),(0,.1,.02),(250,244,226),rz(-4),topt=img('rep',1.9,2.5,(250,244,226),r2));B=.4412;k=ea(t/ (B*1.0));z=lp(1.6,.10,k**3) if t<B*1.0 else .10+1.5*ea((t-B*1.35)*2.2)
    if t>=B:S.box((1.05,.42,.012),(.16,.18,.045),(250,244,226),rz(8),topt=img('none',1.05,.42,(250,244,226),lambda im,d:(d.rectangle([14,14,im.width-14,im.height-14],outline=(206,40,44),width=16),txt(im,'NONE',.5,.5,165,(206,40,44)))),ink=False)
    H=A([.16,.18,z]);S.box((1.0,.4,.16),H+A([0,0,.08]),(120,70,46),rz(8));S.box((.2,.2,.5),H+A([0,0,.4]),(150,40,44),rz(8),top=.8);S.box((.26,.26,.18),H+A([0,0,.7]),(150,40,44),rz(8))
    j=math.exp(-max(0,t-B)*9)*(t>=B);return (lambda u,q:((lp(-.5,.1,u),lp(-1.9,-1.5,u),lp(3.4,3.0,u)+.06*j),(0,.18,.0),38,lp(-7,1,u))),DAY
def body(im,d,n):
    W,H=im.size;c=(150,190,220);d.rounded_rectangle([.41*W,.05*H,.59*W,.22*H],40,fill=c,outline=(230,244,255),width=10);d.polygon([(x*W,y*H) for x,y in((.30,.25),(.70,.25),(.86,.56),(.78,.59),(.66,.38),(.64,.60),(.68,.97),(.53,.97),(.50,.66),(.47,.97),(.32,.97),(.36,.60),(.34,.38),(.22,.59),(.14,.56))],fill=c);
    for i,(x,y) in enumerate(((.59,.33),(.43,.45),(.5,.10))[:n]):d.ellipse([x*W-30,y*H-30,x*W+30,y*H+30],outline=(240,70,60),width=12);d.ellipse([x*W-13,y*H-13,x*W+13,y*H+13],fill=(240,70,60))
def s24(S,t,u):
    B=.4412;n=min(3,1+int(t/B));S.box((9,.1,7),(0,2.4,3),(30,38,56),ink=False,jit=0);S.box((9,8,.06),(0,-1,-.03),(40,44,60),ink=False,jit=0);card(S,(0,1.2,1.75),2.0,3.0,('xr',n),(48,74,112),lambda im,d:body(im,d,n),flag=1,px=420,edge=(200,206,214));S.box((2.2,.1,.14),(0,1.18,3.32),(200,206,214))
    man(S,'doc',(1.35,.45,0),-34,eyes='open',gaze=(-.6,-.2),brow='up',mouth='flat',hl=('w',(.72,.55,1.95+.25*(n-2))),hr=(.2,-.4,1.2));return C((-.5,-3.7,1.7),(.2,-3.3,1.9),(.42,.9,1.75),(.42,.9,1.85),40,38,-3,2),dict(SPOT,amb=(.30,.32,.42))
def s25(S,t,u):
    morgue(S);man(S,'ras',(0,.2,0),0,eyes='closed',brow='flat',mouth='flat',hole=1,holes=1);return C((.2,-1.6,2.1),(.0,-.75,2.26),(0,.2,2.05),(0,.2,2.25),34,30,-4,3),dict(DAY,amb=(.46,.48,.50))
def s25b(S,t,u):
    S.box((9,.1,6),(0,2.2,3),(214,160,92),ink=False,jit=0);S.box((9,8,.06),(0,-1,-.03),(150,104,72),ink=False,jit=0);S.box((1.3,.06,1.1),(-.2,2.1,2.75),(110,66,44));S.box((1.14,.07,.94),(-.2,2.09,2.75),(150,196,220),flag=1);[S.box((.06,.08,1.1),(-.2,2.07,2.75),(110,66,44),ry(a)) for a in(0,90)];table(S,cakes=0,bot=0)
    k=ea((t-.45)*3);r=man(S,'ras',(.62,.3,0),-6,eyes='closed',brow='worried',mouth='frown',head=(26*k+4*sn(t*16)*k,-6*k,-8*k),hr=(.3,-.4,1.3),hl=(-.30-.20*k,-.78,1.36));cake(S,(.12-.42*k,-.62,1.16),s=1.5);man(S,'mar',(-.85,.35,0),16,eyes='half',gaze=(.5,0),brow='flat',mouth='m1' if int(t*7)%2 else 'flat',hr=(.30,-.42,1.62),hl=(-.05,-.36,1.2),head=(0,0,-6))
    return C((-.6,-4.2,1.95),(.35,-3.3,1.95),(-.1,.2,1.6),(.1,.2,1.65),36,35,-3,2),DAY
def s26(S,t,u):
    S.box((9,.1,6),(0,2.0,2.5),(110,70,50),ink=False,jit=0);S.box((3.6,.08,3.3),(0,1.9,2.0),(204,160,104));S.box((3.8,.06,3.5),(0,1.94,2.0),(110,66,44));B=.4412
    I=[(-1.05,2.95,'cake'),(1.05,2.95,'wine'),(-1.05,1.15,'gun'),(1.05,1.15,'ice')]
    def dr(k):
        def f(im,d):
            W,H=im.size;P=lambda q,c,lw=10:poly(d,q,W,H,c,lw)
            if k=='cake':P([(.2,.75),(.2,.5),(.8,.5),(.8,.75)],(232,150,170));P([(.17,.52),(.17,.36),(.83,.36),(.83,.52)],(150,206,96));d.ellipse([.43*W,.2*H,.57*W,.36*H],fill=(214,40,50),outline=INK,width=9)
            if k=='wine':P([(.28,.2),(.72,.2),(.62,.55),(.38,.55)],(140,24,44));wob(d,(.5*W,.55*H),(.5*W,.8*H),14);wob(d,(.32*W,.8*H),(.68*W,.8*H),16)
            if k=='gun':P([(.12,.3),(.86,.3),(.86,.46),(.42,.46),(.36,.8),(.16,.8),(.22,.46),(.12,.46)],(70,74,86))
            if k=='ice':P([(.1,.6),(.3,.4),(.7,.38),(.9,.62),(.66,.8),(.3,.8)],(30,60,110));wob(d,(.3*W,.2*H),(.4*W,.4*H),10);wob(d,(.72*W,.18*H),(.62*W,.38*H),10)
        return f
    for x,z,k in I:
        L=np.linalg.norm([x,z-2.05]);a=math.degrees(math.atan2(-x,2.05-z)) ;S.box((.03,.02,L),(x/2,1.80,(z+2.05)/2),(206,40,44),ry(-a),ink=False);card(S,(x,1.82,z),.95,.95,k,(250,244,226),dr(k),R=ry(rnd(k)*7));S.box((.08,.08,.08),(x,1.76,z+.4),(214,40,50))
    k=1+.12*math.exp(-(t%B)*8);card(S,(0,1.74,2.05),1.0*k,1.2*k,'q',(255,206,60),lambda im,d:txt(im,'?',.5,.5,430,(206,40,44)),R=ry(5*sn(t*5)));return C((-1.7,-2.2,2.7),(1.0,-1.5,2.1),(-.3,1.8,2.2),(.1,1.8,2.05),40,36,-8,5),DAY
def s27(S,t,u):
    S.box((12,.1,8),(0,3,3),(26,20,34),ink=False,jit=0);S.box((12,9,.06),(0,-1,-.03),(44,34,48),ink=False,jit=0);S.box((2.4,1.7,.02),(0,.5,.01),(236,214,150),ink=False);B=.4412;k=ea((t-.15)*3.2);man(S,'fel',(0,.5,0),180*(1-k),eyes='half',brow='sly',mouth='smirk' if t>.8 else 'flat',hr=(.34,-.42,1.25),hl=(-.05,-.34,1.86) if t>.9 else (-.34,-.2,1.1));return C((-.9,-3.6,1.5),(.0,-2.0,1.95),(0,.5,1.5),(0,.5,1.88),36,33,4,0),SPOT
def book(S,p,R=I3,s=1.):
    def f(im,d):
        W,H=im.size;d.rectangle([.07*W,.05*H,.93*W,.95*H],outline=(238,198,84),width=8);txt(im,'HOW I',.5,.14,int(72*s),(250,240,214));txt(im,'KILLED',.5,.30,int(92*s),(255,206,60));txt(im,'RASPUTIN',.5,.46,int(80*s),(250,240,214));skull(im,d,.5,.68,.13);txt(im,'BY FELIX',.5,.90,int(50*s),(238,198,84))
    S.box((.72*s,.11*s,.98*s),p,(120,26,36),R,front=img(('bk',s),.72*s,.98*s,(120,26,36),f))
def s28(S,t,u):
    S.box((9,.1,6),(0,2.2,3),(120,60,70),ink=False,jit=0)
    for j in range(4):
        S.box((6.4,.4,.08),(0,1.95,.9+j*.85),(110,66,44))
        for i in range(26):r=random.Random(i+j*50);S.box((.18,.3,.52+.18*r.random()),(-3.1+i*.245,1.9,1.24+j*.85),[(196,70,60),(70,110,150),(222,176,90),(90,130,100),(120,26,36)][r.randrange(5)],ry(4*rnd(i+j)),lw=5)
    S.box((9,8,.06),(0,-1,-.03),(110,76,60),ink=False,jit=0);b=.05*abs(sn(t*math.pi/.4412));r=man(S,'fel',(0,.4,b),0,eyes='happy',brow='up',mouth='grin',hr=(.30,-.55,1.42),hl=(-.30,-.55,1.42),head=(0,-4,5*sn(t*7)));book(S,(0,-.30,1.38+b),ry(3*sn(t*7)),s=.84);bills(S,t,34,(-2.2,2.2,.9,1.7));return C((.8,-3.2,1.55),(.0,-2.5,1.6),(0,.2,1.5),(0,.2,1.42),38,36,4,-3),WARM
def screen(S,key,fn,c=(236,226,196),w=4.4,h=3.0,y=4.4,z=2.75):S.box((w+.4,.2,h+.4),(0,y+.12,z),(120,30,40));card(S,(0,y,z),w,h,key,c,fn,flag=1,px=300)
def seats(S,rows,y0=.9):
    for j in range(rows):
        for i in range(-4,5):S.box((.62,.16,.95),(i*.7+(.35 if j%2 else 0),y0+j*.8,.55+.06*j),(150,36,48),rx(-6),top=.9)
def heads(S,j,y,skip=(),t=0):
    for i in range(-4,5):
        if i in skip:continue
        r=random.Random(i*7+j);x=i*.7+(.35 if j%2 else 0);S.box((.36,.32,.42),(x,y,1.32+.05*r.random()+.015*sn(t*9+i)),(30,24,40));S.box((.44,.36,.12),(x,y,1.55+.05*r.random()),(24,18,34))
def hall(S):S.box((14,.1,8),(0,5,3.5),(38,24,42),ink=False,jit=0);S.box((14,14,.06),(0,0,-.03),(46,30,44),ink=False,jit=0);[S.box((.7,.3,6),(q*2.9,4.3,3),(140,34,46)) for q in(-1,1)];[S.box((.12,.34,6),(q*(2.75+.28*k),4.24,3),(110,24,36)) for q in(-1,1) for k in(0,1)]
def s29(S,t,u):
    hall(S)
    def f(im,d):
        W,H=im.size;txt(im,'RASPUTIN',.5,.30,215,(40,30,34));txt(im,'THE MOVIE',.5,.57,120,(196,50,46));txt(im,'1932',.5,.80,110,(40,30,34));[d.rectangle([x*W,0,x*W+36,H],fill=(40,30,34)) for x in(0,.96)];[d.rectangle([x*W+7,y*H,x*W+29,y*H+26],fill=(236,226,196)) for x in(0,.976) for y in np.arange(.03,1,.09)]
    screen(S,'mv',f,w=2.9,h=2.9);seats(S,3,.6);heads(S,0,1.0,t=t);heads(S,1,1.8,t=t);heads(S,2,2.6,t=t)
    return C((-.9,-3.4,2.1),(.2,-1.6,2.2),(0,4,2.5),(0,4,2.7),44,40,-3,2),dict(light=(0,3.6,4.2),at=(0,0,1.),col=(.75,.70,.58),amb=(.34,.30,.40))
def s30(S,t,u):
    hall(S);S.box((14,.1,8),(0,3.4,3.5),(50,30,50),ink=False,jit=0);seats(S,2,1.1);heads(S,0,1.5,(0,),t);k=ea((t-.75)*5);S.box((.62,.16,.95),(0,.95,.55),(150,36,48),rx(-6),top=.9)
    man(S,'iri',(0,.45,-.55+.55*k),0,eyes='wide',brow='flat' if t<.4 else 'angry',mouth='o' if t<.4 else 'yell' if k>.4 else 'frown',legs=k>.2,hr=(.32,-.5,1.95) if k>.3 else (.25,-.4,1.35),hl=(-.25,-.35,1.3),head=(0,-3,0));q=max(0,t-.8)
    for i in range(18 if t>.8 else 0):r=random.Random(i);S.box((.08,.08,.08),(.45*(1 if i%2 else -1)+(1 if i%2 else -1)*r.random()*1.6*q,.1-.2*q*r.random(),1.2+(2.2+1.6*r.random())*q-4.9*q*q),(250,236,190),ry(i*50+q*300),lw=5)
    if t<=.8:S.box((.3,.26,.4),(-.02,.0,.80),(206,60,56),top=1.2);[S.box((.09,.09,.09),(-.08+.07*(i%3),-.03,1.03+.03*(i//3)),(250,236,190),ry(i*30),lw=5) for i in range(6)]
    return C((.5,-2.8,1.35),(.0,-1.8,1.75),(0,.45,1.35),(0,.45,1.75),38,36,4,-4),dict(WARM,amb=(.36,.32,.42))
def courtrm(S):
    S.box((9,.1,6),(0,2.4,3),(110,70,52),ink=False,jit=0);[S.box((.9,.08,2.4),(-3.6+i*1.2,2.3,1.9),(134,86,62)) for i in range(7)];S.box((9,8,.06),(0,-1,-.03),(90,60,50),ink=False,jit=0);S.box((3.4,.9,1.25),(0,.2,.62),(134,82,56));S.box((3.6,1.1,.12),(0,.2,1.28),(160,100,66));S.box((.8,.06,.8),(0,2.25,3.5),(238,198,84),ry(45))
def s31(S,t,u):
    courtrm(S);B=.4412;q=t%B;h=lp(.75,0,min(1,q/(B*.85))**2) if q<B*.85 else 0;h=.75*abs(cs(math.pi*t/B))**.6 if t<B*2.2 else 0;r=man(S,'jud',(0,.95,.25),0,eyes='half',brow='angry',mouth='yell' if t<.5 else 'frown',hr=(.42,-.62,1.32+h),hl=(-.4,-.6,1.2),legs=False,head=(0,4,0));p=r['R'][0]+A([-.02,-.16,.02]);S.box((.06,.5,.06),p+A([0,-.10,0]),(120,70,46),rx(-50*h));S.box((.24,.2,.2),p+rx(-50*h)@A([0,-.34,0]),(150,90,58),rx(-50*h));S.box((.36,.36,.06),(.40,-.02,1.37),(120,70,46))
    return C((-.5,-3.0,1.7),(.0,-2.3,2.0),(0,.6,1.9),(.05,.6,2.05),38,36,-4,3),DAY
def s32(S,t,u):
    courtrm(S);b=.08*abs(sn(t*math.pi/.4412));man(S,'iri',(0,-.7,b),0,eyes='happy',brow='up',mouth='grin',hr=(.62,-.15,2.15),hl=(-.62,-.15,2.15),head=(0,-5,6*sn(t*7)));bills(S,t+3,44,(-2.2,2.2,-1.7,.6),g=2.0);S.box((1.2,.03,.4),(0,-1.25,1.12),(150,200,140),ry(-3+4*sn(t*6)),front=img('25k',1.2,.4,(214,236,196),lambda im,d:txt(im,'£25,000',.5,.5,150,(40,96,60))));return C((.3,-4.6,1.4),(.0,-4.1,1.6),(0,-.7,1.5),(0,-.7,1.6),38,36,-3,3),DAY
def s33(S,t,u):
    hall(S)
    def f(im,d):
        W,H=im.size;txt(im,'THE END',.5,.5,250,(250,240,214))
    screen(S,'end',f,(34,26,40),w=2.9,h=2.9);seats(S,3,.6);heads(S,0,1.0,t=t);heads(S,1,1.8,t=t);heads(S,2,2.6,t=t);return C((1.0,-3.0,2.0),(.1,-.6,2.4),(0,4,2.6),(0,4,2.75),44,38,4,0),dict(light=(0,3.6,4.2),at=(0,0,1.),col=(.55,.5,.6),amb=(.34,.30,.40))
TXT_=['ANY RESEMBLANCE','TO REAL PEOPLE','IS PURELY','COINCIDENTAL.']
def s34(S,t,u):
    S.box((12,.1,10),(0,4.6,2.7),(20,16,26),ink=False,jit=0);B=.4412;n=min(4,1+int(t/B))
    def f(im,d):
        W,H=im.size
        for i,s in enumerate(TXT_[:n]):txt(im,s,.5,.17+.22*i,106 if i<3 else 132,(255,206,60) if i==3 else (250,240,214))
    screen(S,('dis',n),f,(34,26,40),w=2.7,h=2.7,y=4.4,z=2.75);return C((-.3,-2.4,2.4),(.0,-1.4,2.7),(0,4,2.6),(0,4,2.65),38,38,-1.5,.5),dict(light=(0,-3.6,4.2),at=(0,2,2),col=(.6,.6,.6),amb=(.5,.5,.5))
def s35(S,t,u):
    hall(S);S.box((14,.1,8),(0,3.4,3.5),(50,30,50),ink=False,jit=0);seats(S,2,1.1);heads(S,0,1.5,(0,),t);S.box((.62,.16,.95),(0,.95,.55),(150,36,48),rx(-6),top=.9);k=ea((t-.55)*5);r=man(S,'ras',(0,.45,-.55),0,eyes='wide',gaze=(.8*(1-k),-.3*(1-k)),brow='flat',mouth=chew(t) if t<1.25 or t>1.6 else 'flat',legs=False,hr=(.22,-.46,1.62),hl=(-.3,-.45,1.2),head=(16*(1-k),0,0));cake(S,r['R'][0]+A([-.02,-.1,.08]),bite=1,s=1.3,poison=1);crumbs(S,r['h']((0,-.24,-.24)),t,(150,206,96));return C((.0,-3.2,1.55),(.0,-1.35,1.62),(0,.45,1.4),(0,.45,1.52),38,33,-2,0),dict(WARM,amb=(.36,.32,.42))
