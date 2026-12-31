"""Mike Malloy : every shot. f(S,t,u) draws the scene at pose time t and returns camera(real u,real t) and light."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../kit/paper'))
from speakeasy import *
from sea import burst
BARL=dict(light=(-1.8,-3.6,4.4),col=(1.0,.82,.60),amb=(.44,.38,.40),ext=5.);DARK=dict(light=(-1.4,-3.6,4.2),col=(.86,.62,.44),amb=(.30,.26,.34),ext=5.);NIGHT=dict(light=(-2.2,-3.6,4.4),col=(.74,.74,.90),amb=(.42,.42,.56),ext=7.);SNOWL=dict(light=(-2.2,-3.6,4.4),col=(.72,.80,1.0),amb=(.46,.50,.64),ext=7.);ROOM=dict(light=(-1.8,-3.6,4.2),col=(.98,.86,.68),amb=(.44,.40,.40));GREY=dict(light=(-2,-3.6,4.4),col=(.80,.80,.84),amb=(.48,.48,.54),ext=7.);SPOT=dict(light=(-1.2,-3.6,5.),col=(1.05,.90,.66),amb=(.30,.28,.34))
RED=(196,60,56);AMB=(206,140,60);ICE=(130,190,225);GANG=(('mar2',-1.30),('pas',-.66),('kri',0),('mur',.64),('gre',1.26))
def C(a,b,la,lb=None,f=44,f2=None,r=0,r2=None,e=ea):
    lb=la if lb is None else lb;f2=f if f2 is None else f2;r2=r if r2 is None else r2
    return lambda u,t:(mixp(a,b,e(u)),mixp(la,lb,e(u)),lp(f,f2,e(u)),lp(r,r2,e(u)))
def gang(S,y=1.6,sp=1.,z=0,who=GANG,dy=.28,yaw=8,f=None,**k):
    for i,(w,x) in enumerate(who):kk=dict(k);kk.update(f(i,w) if f else {});bloke(S,w,(x*sp,y+dy*(i%2),z),kk.pop('yaw',-x*yaw),**kk)
def drink(S,r,k='R',c=AMB,f=1.,s=1.15,tip=0):h,_=r[k];shot(S,h+A([0,-.10,-.06]),c,f,s,rx(-tip))
def hop(t,a=.06,b=2.25):return a*abs(sn(math.pi*t*b))
SIP=(.12,-.46,1.66)
# ---------------- hook
def h1(S,t,u):
    bar(S);counter(S,1.15);gang(S,1.72,.92,.08,dy=.22,yaw=14,f=lambda i,w:dict(eyes='open',brow='angry',mouth='flat',gaze=(-.2*(i-2),-.4)));k=ea((t-1.4)*3)-ea((t-2.6)*3)
    counter(S,-.45,.98);bot(S,(.52,-.42,1.03),(60,130,90),'POISON',sk=1,s=.92)
    r=bloke(S,'mal',(-.10,.25,0),4,eyes='closed' if k>.6 else 'happy',mouth='grin' if k<.4 else 'o',brow='up',head=(0,-12*k,0),hr=mixp((.42,-.58,1.42),(.12,-.44,1.72),k),hl=(-.42,-.52,1.12));drink(S,r,'R',(150,220,110),1-.9*ea((t-1.7)*1.6),1.2,50*k);return C((.35,-3.7,1.75),(-.05,-2.9,1.9),(0,.6,1.75),(0,.6,1.86),48,44,-3,2),BARL
def h2(S,t,u):
    bar(S);counter(S,-.45,.98);k=bk(t*4);r=bloke(S,'mal',(0,.25,0),0,eyes='wide' if t<.9 else 'happy',brow='up',mouth='grin',hl=(-.42,-.52,1.12),hr=(.32,-.86*k,1.44+.03*sn(t*22)),head=(0,0,7*sn(t*5)));drink(S,r,'R',AMB,0,1.5);return C((-.4,-3.1,1.7),(.05,-2.6,1.85),(0,.3,1.72),(.02,.3,1.80),46,42,3,-2),BARL
def h3(S,t,u):
    street(S,t);taxi(S,(.35,6.2-1.6*t,0),t);r=bloke(S,'mal',(-.42,1.2-.55*t,0),4,eyes='happy',brow='up',mouth='smile',walk=t*1.15,amp=26,head=(0,0,6*sn(t*7)));S.box((.02,5,.02),(.9,3,.02),(255,236,150),flag=1) if 0 else None;return C((.4,-3.2,.9),(.1,-3.0,1.5),(0,1.4,1.35),(-.05,1.4,1.55),50,44,-5,3),NIGHT
# ---------------- the plan
def s1(S,t,u):
    street(S,t);gang(S,1.4,1.,0,yaw=8,f=lambda i,w:dict(eyes='half' if i!=2 else 'open',brow='worried',mouth='frown',hl=(-.62,-.10,.98+.02*sn(t*9+i)) if t>.7 else None,hr=(.62,-.10,.98+.02*sn(t*9+i)) if t>.7 else None))
    if t>.75:
        for i,(w,x) in enumerate(GANG):
            for q in(-1,1):S.box((.13,.05,.22),(x+q*.34,1.08+.28*(i%2),.74),(244,238,222),ry(q*14),top=.8)
        for i in range(3):v=(t-.75);S.box((.16,.03,.10),(-.5+.5*i+.2*sn(t*6+i),.8,1.8-.9*v+.1*i),(90,70,60),ry(20*sn(t*20+i)))
    return C((-.4,-4.6,3.2),(.0,-4.0,1.6),(0,2,2.4),(0,1.4,1.5),52,48,-3,2),NIGHT
def paper_(key,ti,rows,sg=None):
    def f(im,d):
        W,H=im.size;txt(im,ti,.5,.13,int(W*.13));d.line([(.08*W,.23*H),(.92*W,.23*H)],fill=INK,width=8)
        for i,(s,c,z) in enumerate(rows):txt(im,s,.5,.36+.19*i,int(W*z),c)
        if sg:wob(d,(.15*W,.88*H),(.15*W+.7*W*sg,.86*H),9,(40,60,150))
    return f
def s2(S,t,u):
    bar(S);counter(S,-.30,.98);sg=round(ea((t-.5)*1.4),1);card(S,(.02,-.60,1.52),.84,.66,('ins',sg),(250,244,226),paper_('i','LIFE INSURANCE',[('MIKE MALLOY',(190,50,46),.15),('SIGN HERE',INK,.09)],sg),R=rx(-24));bloke(S,'mal',(-.36,.55,0),-6,eyes='happy',brow='up',mouth='grin',gaze=(.4,-.6),hl=('w',(-.50,-.45,1.35)),hr=('w',(-.10+.4*sg,-.70,1.42+.02*sn(t*30))));S.box((.03,.03,.26),(-.06+.4*sg,-.76,1.50),(230,190,70),ry(24)@rx(20))
    bloke(S,'pas',(.64,.85,0),-10,eyes='open',gaze=(-.7,-.3),brow='sly',mouth='smirk',hl=('w',(.20,.62,1.72)));return C((.5,-3.2,2.3),(.05,-2.7,2.15),(0,.3,1.62),(.05,.3,1.68),46,43,4,-2),BARL
def s3(S,t,u):
    bar(S,.85,shelf=0);S.box((.02,.02,1.6),(0,-.2,4.4),INK);S.box((.8,.8,.3),(0,-.1,3.45),(60,110,90),top=.3,flag=1);S.box((2.6,1.1,.08),(0,.15,.98),(70,120,90));k=ea((t-.8)*4);bills(S,t,10,(-1.1,1.1,-.2,.5),1.3,3.2) if t<.0 else None
    for i in range(16):r=random.Random(i);S.box((.30,.16,.05),(-.9+1.8*r.random(),-.05+.5*r.random(),1.05+.05*(i%4)),(120,170,110),rz(r.random()*90))
    gang(S,.95,.86,.0,dy=.26,yaw=16,f=lambda i,w:dict(eyes='open',brow='sly' if t<.85 else 'angry',mouth='smirk',lean=(8+8*k,0),gaze=(0,0) if t>.85 else(-.3*(i-2),-.6),hl=(-.22,-.5,1.12),hr=(.22,-.5,1.12)));return C((0,-3.8,2.5),(0,-3.1,1.75),(0,.8,1.6),(0,.8,1.72),48,42,-2,2),dict(DARK,col=(1.0,.80,.58),amb=(.38,.34,.40))
def s4(S,t,u):
    bar(S);n=min(7,int(t*7));bloke(S,'mar2',(.30,1.25,.08),-4,eyes='half',brow='sly',mouth='smirk',hl=('w',(-.15,.35,1.26)),hr=('w',(.70,.40,1.50)));counter(S,.25)
    for i in range(n):x=-.95+.30*i;v=max(0,1-(t-i/7)*6);shot(S,(x+1.4*v*v,-.02+.10*(i%2),1.10),AMB,1,1.25)
    bot(S,(.72,.18,1.42),(150,84,44),'WHISKEY',ry(-100) if t<1. else ry(-20),.9);S.limb((.42,.18,1.42),(.34,.12,1.2),.03,AMB) if t<1. else None;return C((-.8,-2.7,1.5),(.25,-2.5,1.8),(0,.5,1.40),(0,.5,1.62),46,44,-4,2),BARL
def tower(S,x,y,n,z=1.10,s=1.1):
    for j in range(n):
        for i in range(n-j):shot(S,(x+(i-(n-j-1)/2)*.20*s,y,z+.21*s*j),AMB,0,s)
def s5(S,t,u):
    bar(S);counter(S,-.20);r=bloke(S,'mal',(0,.55,.05),0,eyes='closed' if t<.45 else 'happy',brow='up',mouth='o' if t<.45 else 'grin',cheek=1) if 0 else bloke(S,'mal',(0,.55,.05),0,eyes='closed' if t<.6 else 'happy',brow='up',mouth='o' if t<.6 else 'grin',head=(0,-14*(t<.6),8*sn(t*10)*(t>.8)),hr=(.14,-.44,1.72) if t<.6 else (.52,-.25,2.18+.05*sn(t*14)),hl=(-.52,-.25,2.18-.05*sn(t*14)) if t>.8 else (-.3,-.6,1.2));drink(S,r,'R',AMB,.8*(t<.4),1.3,50*(t<.6));tower(S,-.68,-.28,3);tower(S,.70,-.28,4 if t>.4 else 3);[tower(S,x,.02,3) for x in(-1.35,1.5)]
    bloke(S,'mar2',(-.95,1.55,.05),18,eyes='wide',gaze=(.7,0),brow='worried',mouth='flat',sweat=2*(t>.8));return C((.4,-3.1,1.5),(0,-2.6,1.75),(0,.4,1.62),(0,.4,1.78),48,44,4,-2),BARL
# ---------------- poison
def s6(S,t,u):
    bar(S,.8);counter(S,.0);k=ea((t-.5)*3);bloke(S,'mar2',(-.35,.95,.08),10,eyes='open',gaze=(.8,-.3) if t<.8 else (0,0),brow='sly',mouth='smirk',hl=(-.3,-.62,1.15),hr=('w',(.42,.08,1.68)));R=ry(-118*k);bot(S,(.42+.1*k,-.02,1.62+.18*k),(70,150,90),'POISON',R,1.0,sk=1);shot(S,(-.05,-.10,1.10),(150,220,110),min(1,.1+1.1*max(0,t-.8)),1.7)
    if k>.8:S.limb((-.02,-.08,1.60),(-.05,-.10,1.2),.05,(150,220,110));[S.box((.09+.12*v,.03,.09+.12*v),(-.05+.14*sn(i*2+t*4),-.12,1.55+.7*v),(150,190,120),ry(i*40+t*60),flag=2,lw=5) for i in range(4) for v in[((t*.9+i/4)%1)]]
    return C((.6,-2.8,1.4),(.0,-2.3,1.65),(.05,.4,1.5),(.05,.4,1.72),45,42,-4,3),DARK
def pois(S,t,c,lab,bgc,sg,sk=0):
    S.box((14,.1,14),(0,3.0,2),bgc,ink=False,jit=0,flag=1);[S.box((.8,.04,9),A([0,2.9,1.7])+ry(i*36+t*90*sg)@A([0,0,4.5]),dk_(bgc,1.22),ry(i*36+t*90*sg),ink=False,flag=1,top=2.2,jit=0) for i in range(10)];k=bk(t*9)
    S.box((6,1.6,.1),(0,.6,.80),(120,74,50));bot(S,(.30*sg,.35,.85),c,lab,ry(sg*(1-k)*50)@rz(6*sg),1.95,sk);shot(S,(-.55*sg,.0,.85),(150,220,110),1,2.1);return C((.35*sg,-2.7,1.6),(.1*sg,-2.4,1.65),(0,.4,1.52),None,44,42,-6*sg,-2*sg),SPOT
def s7a(S,t,u):return pois(S,t,(70,140,190),'ANTIFREEZE',(40,70,96),1)
def s7b(S,t,u):return pois(S,t,(200,130,60),'TURPENTINE',(110,64,40),-1)
def s7c(S,t,u):return pois(S,t,(170,56,56),'RATS',(84,40,50),1,1)
def s7d(S,t,u):return pois(S,t,(70,150,90),'WOOD ALCOHOL',(40,80,56),-1,1)
def s8(S,t,u):
    bar(S);gang(S,1.95,.92,.12,dy=.15,yaw=14,f=lambda i,w:dict(eyes='wide',brow='worried',mouth='o' if i%2 else 'flat',gaze=(-.25*(i-2),-.3)));up=ea((t-.62)*6);counter(S,-.35)
    r=bloke(S,'mal',(0,.40,-.0-.42*(1-up)),0,eyes='closed' if up<.5 else 'happy',brow='up',mouth='flat' if up<.5 else 'grin',lean=(38*(1-up),0),head=(0,20*(1-up),0),hl=(-.5,-.66,1.15+.4*(1-up)),hr=(.40,-.60,1.90+.05*sn(t*16)) if up>.5 else (.5,-.66,1.55));drink(S,r,'R',AMB,0,1.4) if up>.5 else shot(S,(.60,-.55,1.10),AMB,0,1.3);return C((-.4,-3.1,1.5),(0,-2.7,1.8),(0,.6,1.45),(0,.6,1.82),48,44,-3,2),BARL
# ---------------- oysters, sandwich
def plate(S,p,s=1.):S.box((1.25*s,.70*s,.05),p,(244,240,230));S.box((1.0*s,.52*s,.02),(p[0],p[1],p[2]+.03),(224,220,212))
def s9(S,t,u):
    bar(S);counter(S,.1);plate(S,(-.1,-.02,1.13),1.25)
    for i in range(8):x=-.62+.34*(i%4);y=-.20+.32*(i//4);oyster(S,(x,y,1.19),i,1.25)
    bot(S,(.40,.15,1.95+.03*sn(t*9)),(70,150,90),'WOOD ALCOHOL',ry(-125),1.05,1);x=-.62+1.0*min(1,t/1.5);S.limb((.0,.05,1.55),(-.05,-.02,1.25),.05,(150,220,110));[S.box((.07,.07,.07),(-.05+.6*rnd(i+int(t*12)),-.05+.2*rnd(i*3),1.32+.2*abs(rnd(i*7+int(t*12)))),(150,220,110)) for i in range(6)]
    bloke(S,'kri',(.30,1.15,.08),-6,eyes='open',gaze=(-.4,-.6),brow='sly',mouth='grin',hr=('w',(.74,.42,1.85)),hl=(-.44,-.60,1.12));return C((-.5,-2.7,2.7),(.0,-2.2,2.15),(0,.3,1.4),(0,.3,1.58),46,43,4,-2),DARK
def s10(S,t,u):
    bar(S);counter(S,-.25);plate(S,(0,-.35,.0+1.08),1.);[S.box((.24,.18,.05),(-.40+.27*i,-.38+.06*(i%2),1.15),(128,120,130),rz(i*50),top=1.25) for i in range(4)];l=t>.82;f=sn(t*9);r=bloke(S,'mal',(0,.45,.0),0,eyes='closed' if l else 'wide',brow='up',mouth='o' if l and f>0 else 'grin',cheek=1) if 0 else bloke(S,'mal',(0,.45,0),0,eyes='closed' if l else 'happy',brow='up',mouth='o' if (l and f>0) or (not l and int(t*7)%2) else 'grin',hr=(.13,-.40,1.70+.04*f) if l else (.12,-.50,1.62),hl=(-.13,-.42,1.64-.04*f) if l else (-.36,-.60,1.2),head=(0,0,5*f))
    if not l:oyster(S,tuple(r['R'][0]+A([-.02,-.10,.06])),1,1.1)
    bloke(S,'kri',(.98,1.65,.05),-22,eyes='wide',gaze=(-.8,0),brow='worried',mouth='o');bloke(S,'pas',(-.98,1.65,.05),22,eyes='wide',gaze=(.8,0),brow='worried',mouth='flat');return C((.4,-2.9,1.6),(0,-2.3,1.85),(0,.4,1.65),(0,.4,1.88),46,42,-4,2),BARL
def s11(S,t,u):
    S.box((14,.1,14),(0,3.0,2),(96,56,50),ink=False,jit=0);S.box((6,3.0,.1),(0,.6,.80),(150,92,58));plate(S,(0,.25,.88),1.25);z=.55*(1-ea((t-1.25)*6));sandwich(S,(0,.25,.95),1.55,rz(6))
    for i in range(16):
        r=random.Random(i);v=t-.55-.035*i
        if v>0:S.box((.05,.06,.24),(-.45+.9*r.random(),-.10+.4*r.random(),max(1.02+.5*r.random(),3.4-5*v)),(210,216,226),ry(i*47)@rx(r.random()*60),top=.25,lw=5)
    [S.limb((-.9+.55*i+.06*sn(t*5+i),.2,1.75+.1*i),(-.85+.55*i-.06*sn(t*5+i),.2,2.25+.1*i),.04,(140,180,90),flag=2) for i in range(4)];[S.box((.07,.05,.05),(.75*sn(t*5+i*2),.1+.3*cs(t*4+i),1.95+.2*sn(t*7+i)),(40,40,50)) for i in range(4)];return C((.6,-2.7,2.6),(-.1,-2.3,1.95),(0,.3,1.12),(0,.3,1.22),48,45,-7,3),DARK
def s12(S,t,u):
    bar(S);counter(S,-.25);plate(S,(0,-.42,1.08),1.);l=t>.84;c=int(t*8)%2;r=bloke(S,'mal',(0,.45,0),0,eyes='happy',brow='up',mouth=('o' if c else 'flat') if not l else 'grin',hl=(-.24,-.52,1.55) if not l else (-.42,-.6,1.15),hr=(.24,-.52,1.55) if not l else (.34,-.62,2.02+.03*sn(t*20)),head=(0,0,4*sn(t*12)))
    if not l:sandwich(S,(0,-.12,1.62),.95,I3,1)
    else:h=r['R'][0];S.box((.05,.05,.24),h+A([0,-.0,.14]),SPEC['mal']['sk'])
    [S.box((.05,.05,.05),(-.3+.6*random.Random(i).random(),-.2,1.6-((t*2+i*.21)%.5)),(222,172,104)) for i in range(6*(not l))];gang(S,1.9,.95,.1,who=(('mar2',-1.0),('gre',1.0)),yaw=20,eyes='wide',brow='worried',mouth='o');return C((-.4,-2.9,1.55),(0,-2.4,1.85),(0,.4,1.62),(0,.4,1.85),46,42,3,-2),BARL
# ---------------- ice
def lying(S,p,yaw=-50,**k):return bloke(S,'mal',p,0,root=rz(yaw)@ry(88),**k)
def s13(S,t,u):
    street(S,t,snowy=1);y=1.6-.9*min(t,1.7);b=hop(t,.05,3.);bloke(S,'gre',(-.80,y+.9,0),14,walk=t*1.7,amp=24,eyes='open',brow='angry',mouth='flat',hl=(-.1,-.5,1.35),hr=(.26,-.5,1.35));bloke(S,'pas',(.86,y+.9,0),-14,walk=t*1.7+.5,amp=24,eyes='open',brow='angry',mouth='flat',hl=(-.26,-.5,1.35),hr=(.1,-.5,1.35));lying(S,(-1.18,y+.25,1.36+b),-3,eyes='closed',mouth='smile',hl=(-.2,.1,1.0),hr=(.2,.1,1.0),hat='');snow(S,t,60,(-2.4,2.4,-2,6,0,4.5),sp=1.2,s=.06);return C((.5,-4.2,1.1),(0,-3.9,1.6),(0,1,1.45),(0,1,1.6),53,51,-4,2),SNOWL
def s14(S,t,u):
    street(S,t,snowy=1,lamp=0);S.box((3.4,2.4,.30),(0,1.1,.10),(236,244,254),top=.8);lying(S,(-1.10,1.55,.52),-34,eyes='closed',mouth='smile',hl=(-.2,-.2,1.0),hr=(.2,-.2,1.0));k=ea((t-.2)*4);bloke(S,'mur',(.62,2.3,.0),-10,eyes='open',gaze=(-.4,-.6),brow='sly',mouth='smirk',hl=(-.46,-.55,1.55),hr=(.10,-.55,1.62));R=ry(-105*k);S.box((.46,.42,.44),(.40,1.62,1.62),(150,156,170),R,top=1.2);S.box((.36,.32,.03),A([.40,1.62,1.62])+R@A([0,0,.21]),ICE,R)
    if k>.8:
        for i in range(26):v=((t*1.8+i/26)%1);r=random.Random(i);S.box((.12,.10,.16),(.12-.50*v+.18*rnd(i),1.45-.4*v+.12*rnd(i*3),1.58-1.1*v*v),ICE,ry(i*40+t*200),lw=5)
    snow(S,t,70,(-2.4,2.4,-2,5,0,4.5),sp=1.2,s=.06);return C((-.7,-3.5,2.1),(.0,-3.2,1.9),(.0,1.4,1.0),(0,1.4,1.15),50,47,4,-2),SNOWL
def s15(S,t,u):
    bar(S);j=.025*sn(t*60);r=bloke(S,'mal',(.0+j,.55,0),0,eyes='wide' if t<.8 else 'happy',brow='up',mouth='wob' if t<.85 else 'grin',snow=1,hl=(-.26,-.42,1.42+j),hr=(.26,-.42,1.42-j));[S.box((.05,.05,.22),(-.28+.14*i+j,.20,1.50-.03*(i%2)),(206,232,250),top=.2) for i in range(5)];[S.box((.07,.03,.16),(-.6+1.2*(i%2)+.1*sn(t*7+i),.3,1.3+.35*(i//2)+.2*((t+i*.2)%1)),(200,226,246),ry(30*i),flag=2,lw=5) for i in range(4)];gang(S,1.85,1.,.05,who=(('mar2',-.95),('mur',.95)),yaw=22,eyes='wide',brow='worried',mouth='yell' if t>.4 else 'o');return C((.3,-2.9,1.5),(0,-2.2,1.85),(0,.5,1.62),(0,.5,1.88),47,42,-4,2),dict(BARL,col=(.86,.84,.84))
# ---------------- taxi
def s16(S,t,u):
    street(S,t);k=ea((t-.75)*5);taxi(S,(.05,1.55-.25*k,0),t,8,.2);S.box((.98*.9,.03,.36),(.04,.96,1.36),(40,38,48)) if 0 else None;bloke(S,'gre',(-1.02,.75,0),16,eyes='open',brow='sly',mouth='grin' if t>.8 else 'smirk',hr=(.45,-.30,1.72),hl=(-.12,-.44,1.25));[S.box((.05+.05*(i%2),.04,.05),(.5*sn(i*2),-.2,.4+.2*i),(255,240,160),flag=1) for i in range(0)];return C((.9,-3.9,.8),(.1,-3.5,1.4),(-.1,1.2,1.15),(-.15,1,1.45),50,46,6,-3),NIGHT
def s17(S,t,u):
    street(S,t,lamp=0);q=0 if t<.86 else 1;v=t-(.86 if q else 0);sg=1 if q==0 else -1;taxi(S,(.35*sg,6.2-9.5*v,0),t,0,1.) if v<.78 else None;k=ea((v-.18)*6);x=(.35-1.05*k)*sg;z=.75*sn(math.pi*min(1,max(0,(v-.16)*2.6)));bloke(S,'mal',(x,1.5,z),0,eyes='wide' if v<.5 else 'happy',brow='up',mouth='o' if v<.5 else 'grin',root=ry(-24*sg*sn(math.pi*min(1,max(0,(v-.16)*2.6)))),hl=(-.7,-.1,1.8) if z>.05 else None,hr=(.7,-.1,1.8) if z>.05 else None);return C((.0,-3.6,1.3),(0,-3.4,1.6),(-.1,1.5,1.5),(.1,1.5,1.6),55,53,5,-5),NIGHT
def s18(S,t,u):
    T=.86;street(S,t,lamp=0);h=t>T;v=max(0,t-T);taxi(S,(0,(7.2-6.6*t/T) if not h else max(-.2,.6-1.2*v),0),t,0,1-.8*h);
    if not h:bloke(S,'mal',(0,-.05,0),0,eyes='open' if t<.45 else 'wide',brow='up',mouth='smile' if t<.45 else 'o',hr=(.40,-.30,1.95) if t<.45 else None)
    else:
        z=2.05+1.5*v-.5*v*v;R0=ry(-60+v*300);bloke(S,'mal',tuple(A([.05,-.25,z+.35])-R0@A([0,0,1.35])),0,root=R0,eyes='wide',brow='worried',mouth='o',hl=(-.8,-.1,1.7),hr=(.8,-.1,1.7),hat='');S.box((.5,.5,.14),(-.65,-.1,2.3+.9*v),(120,96,76),ry(v*400));burst(S,(0,-.55,1.25),v,.9,14) if v<.4 else None
    return C((-.5,-4.3,1.2),(0,-4.1,1.9),(0,1,1.45),(0,1,2.0),52,50,-4,4),NIGHT
def s19(S,t,u):
    street(S,t,lamp=0);y=4.6-3.9*ea(t*.75);b=.10*(1.30<t<1.62)
    taxi(S,(.0,y,b),t,180,-1,-b*30);S.box((.62,.55,.14),(.05,-.75,.10),(120,96,76),rz(20)@ry(8),top=.8);S.box((.40,.20,.05),(.12,-1.07,.08),(98,78,62),rz(20))
    [S.box((.14+.3*w,.05,.14+.3*w),(-.7+1.4*(i%2)+.2*rnd(i),y-.9,.25+.8*w),(150,146,160),ry(i*40+t*60),flag=2,lw=5) for i in range(6) for w in[((t*1.2+i/6)%1)]];return C((.7,-4.2,.8),(.1,-4.0,1.4),(.1,1,1.0),(.05,1,1.25),52,49,6,-3),NIGHT
def s20(S,t,u):
    bar(S);counter(S,-.20);cash(S,t)
    for i,(w,x) in enumerate(GANG):r=bloke(S,w,(x*.92,.6+.28*(i%2),hop(t+i*.09,.09)),-x*8,eyes='happy',brow='up',mouth='grin',hr=(.30,-.42,2.05+.04*sn(t*14+i)),hl=(-.24,-.5,1.2));drink(S,r,'R',AMB,1,1.25)
    return C((-.6,-3.5,1.5),(.1,-3.1,1.9),(0,.7,1.6),(0,.7,1.85),50,47,-5,3),BARL
def doorway(S,k,d=1.):
    kk=lambda c:dk_(c,d);S.box((3.4,.12,6),(-2.55,2.0,3),kk((92,48,48)),ink=False,jit=0);S.box((3.4,.12,6),(2.55,2.0,3),kk((92,48,48)),ink=False,jit=0);S.box((2.2,.12,3),(0,2.0,4.25),kk((92,48,48)),ink=False,jit=0);[S.box((.16,.24,2.8),(q*.92,1.95,1.4),kk((150,96,60))) for q in(-1,1)];S.box((2.0,.24,.18),(0,1.95,2.82),kk((150,96,60)));S.box((10,5,.06),(0,-.6,-.03),kk((84,58,50)),ink=False,jit=0);bg(S,(120,150,190),8);S.box((8,6,.05),(0,5.0,-.02),(200,212,236),ink=False,flag=1,jit=0)
    a=-105*k;S.box((1.68,.10,2.68),A([-.84,1.92,1.36])+rz(a)@A([.84,0,0]),kk((132,82,54)),rz(a));S.box((.12,.16,.12),A([-.84,1.90,1.30])+rz(a)@A([1.5,-.06,0]),(232,190,80),rz(a))
def s21(S,t,u):
    k=ea((t-.88)*2.2);doorway(S,k,.8)
    for i,(w,x,yw) in enumerate((('mar2',-.88,168),('pas',.88,-168))):bloke(S,w,(x,-.35,0),yw+(0 if t<.8 else 0),eyes='wide')
    if k>.05:bloke(S,'mal',(0,3.3,0),0,wrap=2,eyes='happy',mouth='grin')
    return C((0,-3.6,1.5),(0,-3.1,1.65),(0,1.5,1.45),(0,1.5,1.55),46,42,0,0),DARK
def s22(S,t,u):
    doorway(S,1,.72);r=bloke(S,'mal',(0,1.0+.0*t,0),0,wrap=2,eyes='closed' if 1.2<t<1.3 or .5<t<.6 else 'happy',brow='up',mouth='smile' if t<1.66 else 'grin',hl=(-.30,-.40,1.10),hr=(.34,-.50,1.62) if t>1.66 else None,head=(0,0,3*sn(t*1.4)));S.box((.14,.12,.90),(-.42,.62,.62),(150,108,72)) if 0 else None
    if t>1.66:drink(S,r,'R',AMB,0,1.5)
    h,Rh=r['L'];S.limb(h+Rh@A([0,0,-.06]),h+Rh@A([0,0,-.40]),.19,(248,244,232));S.limb(A([-.24,.78,1.60]),h+A([.02,.02,.06]),.05,(236,228,208));return C((0,-3.0,1.75),(0,-1.9,1.92),(0,1,1.62),(0,1,1.90),46,42,0,0,e=lambda x:x),dict(BARL,col=(.96,.82,.66))
# ---------------- the last try
def s23(S,t,u):
    street(S,t);k=ea(t*1.0);gang(S,4.0-2.5*k,.98,0,f=lambda i,w:dict(eyes='open',brow='angry',mouth='flat' if i%2 else 'frown',walk=t*1.35+i*.5,amp=24));return C((0,-3.3,.6),(0,-3.1,1.0),(0,1.5,1.4),(0,1.5,1.6),50,47,-4,3),NIGHT
def valve(S,p,a,t,s=1.):
    x,y,z=p;S.box((.16*s,.16*s,1.9*s),(x,y+.05,z-.7*s),(170,130,70));S.box((.34*s,.26*s,.26*s),p,(196,150,80));S.box((.9*s,.13*s,.13*s),(x+.45*s,y,z),(196,150,80));R=ry(a);c=A([x,y-.22*s,z]);S.box((.10*s,.30*s,.10*s),(x,y-.1*s,z),(120,90,60));[S.box((.80*s,.07*s,.11*s),c,RED,R@ry(q)) for q in(0,60,120)];S.box((.18*s,.10*s,.18*s),c+A([0,-.03,0]),(232,190,80),R)
def s24(S,t,u):
    S.box((9,.1,6),(0,2.2,3),(86,104,92),ink=False,jit=0);[S.box((.05,.05,6),(x,2.14,3),(70,86,78)) for x in np.arange(-3,3.2,.5)];S.box((9,6,.06),(0,0,-.03),(80,60,54),ink=False,jit=0);a=-150*ea((t-.25)*1.2);valve(S,(-.12,.9,1.55),a,t,1.15);g=ea((t-.75)*3)
    bloke(S,'kri',(.86,1.25,0),-20,eyes='open',gaze=(-.8,-.1),brow='angry',mouth='flat',hr=None,hl=('w',(.30,.58,1.72)))
    for i in range(int(16*g)):v=((t*.8+i/16)%1);S.box((.16+.40*v,.05,.16+.40*v),(-.55-.3*v+.25*rnd(i),.35-.3*v,1.45+1.3*v*(.5+.5*random.Random(i).random())),(176,196,120),ry(i*40+t*50),flag=2,lw=5)
    return C((.6,-3.0,1.4),(.05,-2.5,1.7),(.1,.8,1.6),(.12,.8,1.7),46,43,4,-3),DARK
def s25(S,t,u):
    bar(S,.6);counter(S,.2);S.box((.54,.52,.13),(0,.02,1.17),(120,96,76),rz(14),top=.82);S.box((.40,.20,.045),(-.08,-.30,1.13),(98,78,62),rz(14)@rx(6));shot(S,(.52,-.02,1.10),AMB,0,1.4);S.box((.5,.5,.10),(0,-.95,.72),(150,60,56));S.box((.14,.14,.7),(0,-.95,.35),(60,54,60));S.box((.40,.40,.06),(0,-.95,.03),(60,54,60));[S.box((.02,.02,.02),(-1+2*random.Random(i).random(),.0,1.2+((t*.15+i*.13)%1.8)),(255,230,170),flag=1,ink=False) for i in range(20)];return C((0,-3.4,1.9),(0,-2.5,1.7),(0,.3,1.38),(0,.3,1.36),46,40,0,0,e=lambda x:x),SPOT
def yard(S,t=0,sk=(120,130,150)):
    bg(S,sk);S.box((40,30,.1),(0,8,-.05),(92,110,88),ink=False,jit=0);[S.box((1.2+.6*(i%2),.5,2.4+.8*(i%3)),(-4.2+1.4*i,9.5,1.2),(84,92,110),top=.7) for i in range(7)]
    for i in range(6):grave(S,(-2.2+.95*i+.3*rnd(i),4.6+.9*(i%2),0),'RIP',.75,5*rnd(i*3))
def s26(S,t,u):
    yard(S);v=min(1.7,t);x=1.25-1.45*ea(t*.62);b=hop(t,.08,4.5);R=ry(4*sn(t*22));coffin(S,(x-.1,1.4,1.12+b),R,.95);S.box((.9,.02,.3),(x-.1,.93,1.40+b),(250,244,226),R,front=img('mm',.9,.3,(250,244,226),lambda im,d:txt(im,'MIKE',.5,.52,int(im.width*.28)),8));[bloke(S,w,(x+dx,1.6+dy,0),-62,walk=t*3.4+i*.5,amp=42,eyes='wide',gaze=(-.3,0),brow='worried',mouth='o' if i else 'yell',hl=('w',(x+dx-.12,1.25,1.25+b)),hr=('w',(x+dx-.12,1.85,1.25+b)),head=(34,0,0)) for i,(w,dx,dy) in enumerate((('mar2',-.62,.30),('gre',.72,.30)))]
    grave(S,(-1.5,2.8,0),'MIKE',.95);return C((-.2,-3.9,1.5),(-.1,-3.6,1.7),(-.0,1.4,1.35),(-.1,1.4,1.5),50,48,4,-4),GREY
def office(S,c=(176,150,104)):
    S.box((9,.1,6),(0,2.4,3),c,ink=False,jit=0);S.box((9,.12,1.3),(0,2.36,.65),dk_(c,.74));S.box((9,8,.06),(0,-1,-.03),(120,84,60),ink=False,jit=0)
def desk(S,y=.4,x=0):S.box((2.3,.8,.09),(x,y,1.02),(130,82,54));S.box((2.2,.7,1.0),(x,y+.02,.5),(112,70,48))
def sign(S,z=3.05,x=0):card(S,(x,2.28,z+.28),1.9,.52,'insco',(44,70,96),lambda im,d:txt(im,'LIFE INSURANCE',.5,.52,int(im.width*.125),(255,226,150)))
def s27(S,t,u):
    office(S);sign(S,3.0);desk(S,.55);p=ea((t-.8)*5);bloke(S,'ins',(0,1.45,0),0,eyes='half',gaze=(0,-.4),brow='flat',mouth='flat',hl=(-.22,-.46,1.25),hr=(.22,-.46,1.25))
    for i,(w,x) in enumerate((('mar2',-.62),('pas',.0),('mur',.62))):bloke(S,w,(x*1.35,-.55 if i!=1 else -.95,-.75 if i==1 else -.42),(-150,176,150)[i]*-1,eyes='happy',hr=(.20,-.62,1.62+.03*sn(t*18)),hl=None) if 0 else None
    for q in(-1,1):bloke(S,'mar2' if q<0 else 'pas',(q*.86,.05,-.02),q*-38,eyes='happy',brow='up',mouth='grin',gaze=(q*-.3,0),hl=(-.10,-.62,1.32+.02*sn(t*20)) if q<0 else (-.30,-.60,1.30+.02*sn(t*20)),hr=(.30,-.60,1.32+.02*sn(t*20)) if q<0 else (.10,-.62,1.30+.02*sn(t*20)))
    return C((0,-3.8,2.0),(0,-3.3,1.85),(0,.6,1.75),(0,.6,1.85),50,47,-3,2),ROOM
def s28(S,t,u):
    office(S);sign(S,3.0,-.1);desk(S,.35);k=ea((t-.78)*5);sheet=card(S,(0,.05,1.50-.5*k),.56,.42,'cl',(250,244,226),paper_('c','CLAIM',[('$3,576',(60,130,70),.24)]),R=rx(-18));bloke(S,'ins',(0,1.10,0),0,eyes='half' if t<.8 else 'open',gaze=(0,-.6*(1-k)),brow='flat' if t<.8 else 'up',mouth='flat' if t<.8 else ('o' if int(t*8)%2 else 'm2'),hl=(-.34,-.62,1.26),hr=(.34,-.62,1.26) if t<.8 else (.36,-.46,1.80),lean=(6*k,0));return C((.3,-3.0,1.8),(0,-1.9,1.95),(0,.8,1.85),(0,.8,1.95),45,40,2,-1),ROOM
def s29(S,t,u):
    office(S,(150,70,64));gang(S,.95,.88,0,dy=.24,yaw=6,f=lambda i,w:dict(eyes='wide',brow='worried',mouth=('wob','flat','o','wob','frown')[i],sweat=3,gaze=((.9,-.9,0,.8,-.8)[i],0)));return C((0,-3.2,1.75),(0,-2.7,1.8),(0,.9,1.7),None,46,41,0,0),ROOM
def s30(S,t,u):
    office(S,(74,92,120));k=bk((t-.80)*4)
    def f(im,d):W,H=im.size;txt(im,'WANTED?',.5,.11,int(W*.17));txt(im,'MIKE',.5,.42,int(W*.34),(180,50,46));txt(im,'THE DURABLE',.5,.72,int(W*.155))
    if k>0:card(S,(.50,1.6,2.42+1.0*(1-k)),1.25,1.35,'dur',(250,240,214),lambda im,d:(txt(im,'POISON: NO',.5,.16,int(im.width*.145)),txt(im,'ICE: NO',.5,.40,int(im.width*.145)),txt(im,'TAXI: NO',.5,.64,int(im.width*.145)),txt(im,'HOW??',.5,.88,int(im.width*.17),(190,50,46))),R=ry(4))
    bloke(S,'cop',(-.42,.75,0),14,eyes='half' if t<.8 else 'wide',gaze=(.7,.2) if t>.8 else (-.4,0),brow='flat' if t<.8 else 'up',mouth='flat' if t<.8 else 'o',hl=(-.2,-.42,1.45),hr=(.14,-.46,1.74) if t<.8 else (.40,-.40,1.32));return C((-.6,-3.2,1.6),(.08,-2.9,1.9),(0,.9,1.75),(.06,.9,1.96),48,46,-4,2),ROOM
def s31(S,t,u):
    yard(S,t,(56,64,96));grave(S,(0,3.0,0),'MIKE|1933',1.35);S.box((2.5,1.3,.10),(0,1.4,.02),(70,50,44));k=bk((t-.80)*3.2);coffin(S,(0,1.35,-.75+.95*k),ry(3*sn(t*9)),.95);[S.box((.9,.8,.5),(q*1.75,1.6,.2),(110,78,58),top=.4) for q in(-1,1)]
    for q in(-1,1):a=sn(t*9+q);bloke(S,'cop',(q*1.02,2.35,0),q*-28,eyes='open',gaze=(q*-.4,-.6),brow='angry' if t<.9 else 'up',mouth='flat' if t<.9 else 'o',hl=('w',(q*.66,1.82,1.10+.12*a)),hr=('w',(q*.84,1.72,1.35+.12*a)));S.limb((q*.95,1.75,1.65+.12*a),(q*.40,1.65,.55+.12*a),.06,(150,108,72));S.box((.28,.06,.34),(q*.36,1.62,.42+.12*a),(150,156,170),ry(q*20))
    for i in range(14 if t<1. else 0):r=random.Random(i);v=((t*1.6+i/14)%1);S.box((.11,.10,.09),((r.random()-.5)*2.6,1.0+.4*r.random(),.2+2.2*v-2.2*v*v),(110,78,58),ry(i*50))
    return C((.5,-3.8,2.4),(.0,-3.3,1.9),(0,1.6,1.05),(0,1.6,1.25),50,46,4,-2),NIGHT
def cell(S,c=(84,96,104)):S.box((9,.1,6),(0,2.4,3),c,ink=False,jit=0);[S.box((1.1,.05,.03),(-3+1.15*i+.5*(j%2),2.34,.5+.55*j),dk_(c,.75)) for i in range(7) for j in range(8)];S.box((9,8,.06),(0,-1,-.03),(70,72,82),ink=False,jit=0)
def s32(S,t,u):
    cell(S);k=ea((t-.75)*4);S.box((1.6,1.3,.42),(0,1.6,.21),(96,100,112));chair(S,(0,1.60,.42),1.05,0,t);w4=(('mar2',-1.12),('pas',-.68),('kri',.68),('mur',1.16))
    for i,(w,x) in enumerate(w4):bloke(S,w,(x*1.02,.45+.45*(abs(x)<.6)-.0,-.0),-x*14,eyes='wide',brow='worried',mouth=('wob','frown','o','wob')[i],sweat=2,gaze=(-.9*(1 if x>0 else -1),.2) if t>.8 else (0,0),hl=(-.10,-.46,1.10),hr=(.10,-.46,1.10));S.box((.42,.12,.12),(x*1.02,-.03+.45*(abs(x)<.6),1.08),(150,156,170))
    return C((0,-3.2,1.7),(0,-3.7,2.2),(0,.9,1.65),(0,1.2,1.70),55,56,-2,2),SPOT
def s33(S,t,u):
    office(S,(96,70,64));L=('BOOZE','POISON','OYSTERS','TACKS','ICE','TAXI','TAXI','TAXI');n=min(8,int(t/.10))
    def f(im,d):
        W,H=im.size
        for i,s in enumerate(L):
            y=.075+.121*i;txt(im,s,.52,y,int(W*.125))
            if i<n:x=.86*W;yy=y*H;r=.045*W;[d.line([(x-r,yy-a*r),(x+r,yy+a*r)],fill=(206,44,40),width=int(W*.022)) for a in(-1,1)]
    S.box((1.60,.08,2.36),(.26,1.72,2.38),(110,70,46));card(S,(.26,1.66,2.38),1.48,2.22,('lst',n),(250,244,226),f);bloke(S,'mal',(-.72,.75,0),14,wrap=1,eyes='happy',brow='sly',mouth='smirk' if t<.85 else 'grin',hr=(.24,-.40,1.12),hl=None);return C((.5,-3.7,1.7),(.05,-3.4,1.95),(.0,1,1.92),(.02,1,2.05),48,45,3,-2),ROOM
def s34(S,t,u):
    z=(t>.86)*(int(t*14)%2);cell(S,(84,96,104) if not z else (190,190,130));chair(S,(0,1.0,0),1.25,1,t);h=t>.86;S.box((.55,.10,.9),(-1.18,2.2,1.9),(70,74,86));S.limb((-1.18,2.1,1.9),(-1.18,1.85,2.3-.75*h),.08,RED);S.box((.16,.16,.16),(-1.18,1.8,2.35-.85*h),(30,28,34))
    if h:
        for i in range(6):r=random.Random(i+int(t*12)*9);bolt(S,(-.9+1.8*r.random(),.6,1.5+1.7*r.random()),.8+.5*r.random(),r.random()*360)
        [S.box((.12+.2*v,.05,.12+.2*v),(.5*rnd(i),.7,2.6+.9*v),(214,214,220),ry(i*40),flag=2,lw=5) for i in range(6) for v in[((t+i/6)%1)]]
    else:[S.box((.30,.16,.15),(q*.30,-.6,.08),(40,30,30)) for q in()]
    return C((.6,-3.4,1.2),(.0,-3.0,1.7),(0,1,1.5),(0,1,1.65),48,45,-5,4),dict(SPOT,amb=(.30+.3*z,.30+.3*z,.34+.2*z))
def s35(S,t,u):
    bar(S);counter(S,1.15);counter(S,-.45,.98);k=ea((t-.2)*3);S.box((.02,.02,1.2),(0,.9,4.9),INK);r=bloke(S,'mal',(0,.25,0),0,eyes='closed' if 1.5<t<1.6 or 2.9<t<3.0 else 'happy',brow='up',mouth='grin',hl=(-.42,-.52,1.12),hr=mixp((.42,-.58,1.42),(.40,-.56,2.02),k),head=(0,0,3*sn(t*2)));drink(S,r,'R',AMB,1,1.6);bot(S,(-.62,-.42,1.03),(60,130,90),'POISON',sk=1,s=1.05)
    [S.box((.03,.03,.03),(-1.2+2.4*random.Random(i).random(),-.1,1.2+((t*.22+i*.13)%2)),(255,230,170),flag=1,ink=False) for i in range(26)];return C((0,-2.5,1.95),(.15,-3.5,1.80),(0,.4,1.88),(0,.6,1.76),42,47,1,-2),BARL
