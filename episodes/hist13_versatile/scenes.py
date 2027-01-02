"""Franz and Charlie : every shot. f(S,t,u) draws the scene at pose time t and returns camera(real u,real t) and light"""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../kit/paper'))
from sky import *
from sky import _cross
from outback import land
from plan import D as BT
HB=2*BT-.04;BGC=(.59,.77,.87)
L_=lambda c,a,l=(-7,-10,15),e=13.,bg_=BGC,at=(0,0,0):dict(light=l,col=c,amb=a,ext=e,bg=bg_,at=at)
DAYB=L_((1.08,1.02,.90),(.52,.53,.58),l=(-7,10,15));DAYL=L_((1.04,.99,.88),(.46,.47,.52));COLD=L_((.92,.95,1.0),(.44,.47,.54),bg_=(.66,.71,.77));SUNS=L_((1.12,.86,.58),(.48,.40,.44),bg_=(.98,.70,.47));ROOM=dict(light=(-1.8,-3.6,4.4),col=(1.04,.88,.66),amb=(.40,.37,.40),ext=6.);HULL=dict(light=(-3.,-3.4,5.),col=(1.22,1.24,1.30),amb=(.62,.64,.70),ext=7.);DSRT=dict(light=(-2.4,-3.8,5.4),col=(1.16,.98,.72),amb=(.46,.42,.40),ext=8.)
def C(a,b,la,lb=None,f=44,f2=None,r=0,r2=None,e=ea):
    lb=la if lb is None else lb;f2=f if f2 is None else f2;r2=r if r2 is None else r2
    return lambda u,t:(mixp(a,b,e(u)),mixp(la,lb,e(u)),lp(f,f2,e(u)),lp(r,r2,e(u)))
def pop(t,a,k=6):return max(.01,bk((t-a)*k))
def talk(t,s=8):return 'o' if int(t*s)%2 else 'flat'
bob=lambda t,k=0,a=.10:a*sn(t*2.1+k)
roll=lambda t,k=0,a=2.5:ry(a*sn(t*1.7+k))
SKY3=lambda S,c=SKB,y=70:bg(S,c,y,w=300,h=160)
DEAD=(1,1,0,1)
def gloves(S,p,c=(86,62,48)):
    p=A(p,float);S.box((.16,.16,.60),p+A([0,0,-.40]),DK);S.box((.20,.20,.34),p,(60,58,64));S.box((.26,.20,.34),p+A([.02,.10,-.02]),c);[S.box((.24,.09,.075),p+A([-.0,-.13,.11-.085*i]),dk_(c,1.05-.05*i)) for i in range(4)];S.box((.11,.20,.10),p+A([.03,-.02,.22]),c,rx(14));S.box((.08,.08,.06),p+A([-.02,-.10,.24]),(206,50,44));S.limb(p+A([.06,.16,-.06]),p+A([.45,1.0,-.75]),.24,(52,50,58))
# ---------------- hook
def h1(S,t,u):
    clouds(S,t,12,16,-70,-24,-9,9,8);b17(S,(.1,-20+1.5*t,1.3+bob(t)),t=t,eng=DEAD,R=roll(t),pil=None,name=0)
    y=3.2;RC=(255,120,70);cz=1.44
    for i in range(20):a=i*.314;S.box((.055,.01,.018),(.0+.17*cs(a),y,cz+.17*sn(a)),RC,ry(90-math.degrees(a)),flag=1,ink=False)
    [S.box(z_,(x,y,cz+k),RC,flag=1,ink=False) for z_,x,k in(((.09,.01,.012),-.13,0),((.09,.01,.012),.13,0),((.012,.01,.09),0,.13),((.012,.01,.09),0,-.13),((.02,.01,.02),0,0))]
    for x in(-.34,.34):S.box((.03,.03,.72),(x,y+.05,1.42),GRG,ry(x*16))
    S.box((.72,.03,.03),(0,y+.05,1.78),GRG);S.box((1.7,.22,.22),(0,y-.05,.96),DK);S.box((.22,.2,.14),(0,y-.05,1.12),DK);p=A([-.17,y+.62,1.05]);S.box((.10,.10,.5),p-A([0,0,.3]),DK);S.box((.13,.13,.26),p,(70,68,76));S.box((.09,.09,.05),p+A([0,0,.155]),(214,50,44))
    c=(150,104,72);S.box((.20,.11,.25),p+A([.02,.10,-.03]),c);[S.box((.05,.19,.055),p+A([-.075,.02,.065-.063*i]),dk_(c,1.05-.05*i)) for i in range(4)];k=ea(t*1.4);S.box((.075,.17,.06),p+A([.0,.05,.25-.05*k]),c,rx(-16*(1-k)));S.limb(p+A([.06,.14,-.10]),p+A([.30,.9,-.62]),.17,(64,62,72));return C((0,5.2,1.40),(0,4.95,1.38),(0,0,1.16),(0,-2,1.14),40,37,-2,1),DAYB
def crew(S,t,ey='wide',look=(0,0),y=0):
    sh=.03*sn(t*26)
    a=air(S,'cw2',(-.86+sh*.4,1.9+y,-.52),10,eyes=ey,gaze=look,brow='worried',mouth='wob',hl=(-.2,-.52,1.15),hr=(.2,-.52,1.15));S.box((.56,.49,.15),a['h']((0,0,.10)),WT,a['HR']);S.box((.14,.03,.09),a['h']((.14,-.25,.10)),(206,64,58),a['HR'])
    b=air(S,'cw1',(.84-sh*.4,2.0+y,-.50),-10,eyes=ey,gaze=look,brow='worried',mouth='flat',hl=(-.24,-.5,1.3),hr=(.42,-.3,.95));air(S,'cw3',(.02,3.2+y,-.22+sh*.3),0,eyes=ey,gaze=look,brow='worried',mouth='o',hl=(-.3,-.44,1.2),hr=(.3,-.44,1.2))
    S.box((1.5,.75,.55),(-.84,1.55+y,.16),(150,116,76));S.box((1.3,.75,.50),(.86,1.6+y,.14),(112,116,78));S.box((1.1,.10,.46),(-.84,1.14+y,.34),(176,70,60),rx(-6));S.limb((.50,1.25+y,.42),(1.25,1.25+y,.40),.20,WT);S.box((.16,.22,.22),(.9,1.24+y,.41),(206,64,58))
def h2(S,t,u):hull(S,t);crew(S,t);return C((.25,-3.1,1.75),(0,-1.7,1.55),(0,2,1.12),(0,2,1.16),50,46,-4,1),HULL
def duo(S,t,fx=3.0,fz=1.3,fy=0,fR=None,bk=None,fk=None,bz=-1.3,smk=1):
    """the bomber and the fighter beside it, his wing over theirs. use with duocam"""
    b17(S,(-3.9,6,bz+bob(t)),2.1,roll(t,0,1.5),t=t,eng=DEAD,pk=dict(dict(head=(34,0,0),eyes='wide',brow='up',mouth='o'),**(bk or {})),trail=smk);b109(S,(fx,fy,fz+bob(t,2)),1.9,ry(1.5*sn(t*1.6)) if fR is None else fR,t=t,pk=dict(dict(head=(-26,0,0),gaze=(-.7,0),brow='worried',eyes='open'),**(fk or {})))
def duocam(k=0):return C((8.0,-6.9,6.6),(7.3,-6.4,5.9),(1.0,1.0,.7),(1.05,.9,.9),52,48,4+k,-2+k)
def h3(S,t,u):SKY3(S);fields(S,t,-30,8,x0=-60,n=(14,11));clouds(S,t,13,26,16,62,-12,13,9);k=ea(min(1,t*1.25));duo(S,t,lp(7.2,3.0,k),lp(3.4,1.3,k),lp(-1.0,0,k),ry(20*(1-k)));return duocam(),DAYL
# ---------------- 1. the mission
def s1(S,t,u):
    SKY3(S);fields(S,t,-34,8,x0=-52,y0=-62,n=(15,20));clouds(S,t,10,20,4,60,-14,10,9);[b17(S,(x,y,z+bob(t,i,.14)),1.5,t=t+i*.1,hurt=0,pil=None if i else 'chr',name=i==0,R=roll(t,i,1.5)) for i,(x,y,z) in enumerate(((0,0,0),(-6.6,6,1.6),(6.6,7,2.0),(-1.,13,3.6)))]
    flak(S,t,[(2.6,2,3.6,.25,1.0),(-3.4,1,-1.6,.75,1.1),(3.6,-1,-1.2,1.30,1.2),(-2.6,2,3.9,1.34,1.1),(1.2,6,5.2,1.8,1.3),(-4.2,4,1.9,2.1,1.2)]);return C((3.6,-12.5,-1.2),(-2.2,-10.6,2.4),(0,1,.5),(0,1,1.0),52,52,-7,5),DAYL
def cock(S,t,hurt=1,tilt=0,fire=0):
    """looking in through the windshield at the two seats"""
    S.box((7,.1,5),(0,3.2,1.6),(86,90,72),ink=False,jit=0);[S.box((.14,.12,4.4),(x,3.1,1.8),(112,118,90)) for x in(-1.5,-.5,.5,1.5)];S.box((3.9,.10,.5),(0,3.0,3.1),(112,118,90))
    for x in(-.72,.72):S.box((.78,.16,1.3),(x,1.55,1.0),(96,70,52));S.box((.5,.14,.3),(x,1.55,1.74),(96,70,52))
    S.box((3.9,.55,.62),(0,-.55,.42),(70,74,62));r=random.Random(3)
    for i in range(9):x=-1.5+.375*i;S.box((.26,.04,.26),(x,-.84,.50+.0*i),(34,32,38));S.box((.03,.05,.13),(x,-.87,.53),WT,ry((r.random()*200-100)+(60*sn(t*17+i) if hurt else 12*sn(t*3+i))),flag=1,lw=3)
    [S.box((.10,.10,2.3),(x,-.95,2.15),OLV,ry(x*4)) for x in(-1.72,0,1.72)];S.box((3.9,.12,.14),(0,-.9,3.14),OLV);S.box((3.9,.14,.16),(0,-.95,.84),OLV)
    for e in(-1,1):S.box((.12,2.6,.6),(e*1.95,.4,.9),OLV);S.box((.10,2.6,.12),(e*1.95,.4,3.0),OLV)
    if hurt:
        for x,z in((-.55,2.5),(1.15,2.15),(-1.3,1.7)):
            for a in range(6):b=a*1.047+x;S.limb((x,-1.0,z),(x+.26*cs(b),-1.0,z+.26*sn(b)),.018,(236,244,248),ink=False)
            S.box((.07,.02,.07),(x,-1.02,z),DK,ry(45))
def yoke(S,x,z=1.06,a=0):S.limb((x,-.35,.5),(x,-.30,z),.09,DK);S.box((.66,.08,.09),(x,-.32,z),DK,ry(a));[S.box((.09,.09,.26),A([x,-.33,z])+ry(a)@A([q*.32,0,.10]),DK,ry(a)) for q in(-1,1)]
def s2(S,t,u):
    cock(S,t,0);h=t>HB;yoke(S,.72,1.06,4*sn(t*3));yoke(S,-.72,1.06,4*sn(t*3));air(S,'chr',(.72,1.0,-.02),0 if h else -10,eyes='open' if not h else 'wide',gaze=(0,0) if h else (-.5,-.3),brow='up' if not h else 'worried',mouth='smile' if not h else 'wob',sweat=0 if not h else 3,hl=(-.30,-1.24,1.16),hr=(.30,-1.24,1.16));air(S,'cw3',(-.72,1.05,-.04),8,eyes='half' if not h else 'open',gaze=(.7,0),brow='flat' if not h else 'sly',mouth='flat',hl=(-.30,-1.24,1.16),hr=(.30,-1.24,1.16))
    return C((-.4,-5.0,2.3),(.55,-3.2,1.95),(.1,.8,1.72),(.55,.8,1.74),46,38,4,-2),dict(ROOM,col=(1.02,.98,.90),amb=(.46,.47,.50))
def s3(S,t,u):
    h=t>HB;SKY3(S);clouds(S,t,9,18,6,50,-10,10,10);b17(S,(0,0,0+bob(t)),t=t,hurt=t>.10,eng=(1,1,0 if h else 1,1),R=ry(-9*math.exp(-t*2)*sn(t*12)-4*h),pk=dict(eyes='wide',mouth='yell',brow='worried'))
    if t<.34:
        for i in range(11):g=random.Random(i+40);z=(.95-2.2*t)*(.5+.7*g.random());S.box((z,z,z),A([0,-6.9,.1])+A([g.uniform(-1,1),g.uniform(-.6,.4),g.uniform(-1,1)])*(.35+3.2*t),((255,190,70),(255,240,190),(255,130,50))[i%3],ry(33*i)@rx(25*i),flag=1,lw=5)
    for i in range(16):r=random.Random(i);v=A([r.uniform(-3,3),r.uniform(-4,1),r.uniform(-2.,3.6)]);S.box((.3*r.random()+.1,.05,.3*r.random()+.1),A([0,-6.7,0])+v*(t*1.9+.15)-A([0,0,2.4*t*t]),((182,220,232),OLV,WT)[i%3],ry(300*t+40*i)@rx(200*t),lw=5) if t<1.5 else None
    if h:smoke(S,(3.25,-3.4,.6),t,14,13,1.0,(58,54,62))
    a=C((-3.2,-12.2,.6),(-1.6,-11.,1.2),(0,-3,.5),(.2,-3,.5),50,48,-5,-2);b=C((8.2,-10.4,2.9),(6.6,-9.3,2.2),(2.4,-1.8,.4),(2.2,-1.8,.4),50,46,6,3);return (lambda u,q:(b((u-.5)*2,q) if q>=2*BT-1e-3 else a(u*2,q))),DAYL
def s4(S,t,u):
    SKY3(S,(140,184,212));clouds(S,t,9,20,6,50,-14,10,10);b17(S,(0,0,bob(t,0,.2)),1.5,t=t,eng=DEAD,R=ry(7*sn(t*3)),pk=dict(eyes='wide',mouth='yell'))
    for i in range(7):
        v=(t*.52+i*.143)%1;s=(-1)**i;p=A([s*lp(9,-9,v)+1.2*rnd(i),lp(13,-9,v),lp(6.5,-4.5,v)*(-1)**(i//2)+1.2*rnd(i+4)]);d=A([-s*18,-22,-11.*(-1)**(i//2)]);d=d/np.linalg.norm(d);b109(S,p,1.05,rz(math.degrees(math.atan2(d[0],-d[1])))@rx(math.degrees(math.asin(d[2]))*-1)@ry(s*40),t=t+i*.2,pil=False,guns=int(t*12+i)%2)
        if v<.55:tracer(S,p+d*2.4,(.5*rnd(i),-1+2*rnd(i+2),.3),t+i*.3,3,2.6)
    flash_=int(t*9);r=random.Random(flash_);[S.box((.34,)*3,(r.uniform(-.9,.9),r.uniform(-4,4),r.uniform(-.3,.9)),(255,214,110),ry(45),flag=1) for _ in range(4)];return C((5.4,-13.6,4.4),(-3.4,-11.4,1.0),(0,-.5,.4),(0,-.5,.4),54,52,10,-8,),DAYL
def s5(S,t,u):
    if t<=HB:
        cock(S,t,1);k=ea(t*1.5);yoke(S,.72,1.06,20*k);yoke(S,-.72,1.06,20*k);air(S,'chr',(.72,1.0,-.02),0,lean=(16*k,0),head=(0,20*k,10*k),eyes='half' if t<.35 else 'closed',brow='worried' if t<.35 else 'flat',mouth='o',hl=(-.40,-.5,.95),hr=(.40,-.5,.95),sweat=2);air(S,'cw3',(-.72,1.05,-.04),20,eyes='wide',gaze=(.8,0),brow='worried',mouth='yell',hr=('w',(.40,.45,1.35)),hl=(-.30,-1.24,1.16));c=C((.1,-4.0,2.1),(.6,-3.1,2.0),(.4,.8,1.66),(.62,.8,1.60),44,42,-3,-13);return (lambda u,q:c(min(1,u*2),q)),HULL
    v=t-HB;fields(S,0,-40,0,x0=-60,y0=-20,n=(18,15));[cloud(S,(4.5*rnd(i)+(8 if i%2 else -8),6+6*rnd(i+9),((v*30+i*5.5)%40)-24),1.7,k=i) for i in range(9)];R=rz(-30+50*v)@rx(70);o=A([0,0,1.2-1.2*v]);b17(S,o,1.15,R,t=t,eng=(1,1,0,1),pk=dict(eyes='closed',mouth='o'),trail=0);b=o+R@A([1.55*1.15,-1.2,.3])
    [S.box((.35+.16*j,)*3,b+A([.25*rnd(j),.5+.25*rnd(j+5),.75*j+((t*9)%.75)]),dk_((70,66,74),1+.05*j),ry(40*j+t*80),lw=6) for j in range(11)]
    c=C((5.0,-15.0,5.6),(2.4,-14.6,6.6),(.2,0,.9),(0,0,.6),52,48,7,-9);return (lambda u,q:c((u-.5)*2,q)),DAYL
def trees(S,t,z=-4.6,sp=15):
    o=(sp*t)%4.5
    for j in range(13):
        for i in range(9):
            r=random.Random(i*17+j);x=-22+5.4*i+2.6*r.random()
            if r.random()<.72:S.box((.3,.3,.9),(x,-8+4.5*j+o,z+.45),(96,66,48));[S.box((1.9-.5*k,1.9-.5*k,1.0),(x,-8+4.5*j+o,z+1.1+.75*k),((70,104,80),(88,122,88),(222,232,236))[(i+j+k)%2 if k<2 else 2],top=.5) for k in range(3)]
def s6(S,t,u):
    if t<=HB:cock(S,t,1);k=ea(t*3.2);yoke(S,.72,1.06,14*(1-k));yoke(S,-.72,1.06,14*(1-k));air(S,'chr',(.72,1.0,-.02),0,lean=(16*(1-k),0),head=(0,20*(1-k)-6*k,10*(1-k)),eyes='closed' if t<.16 else 'wide',brow='up',mouth='yell' if t>.2 else 'o',hl=(-.30,-1.24,1.16),hr=(.30,-1.24,1.16),sweat=4);air(S,'cw3',(-.72,1.05,-.04),10,eyes='wide',brow='worried',mouth='yell',hl=(-.30,-1.24,1.16),hr=(.30,-1.24,1.16));c=C((.9,-3.4,1.95),(.66,-2.5,1.85),(.62,.8,1.66),(.66,.8,1.76),44,40,12,-2);return (lambda u,q:c(min(1,u*2),q)),HULL
    v=t-HB;SKY3(S,(196,206,214));S.box((120,160,.2),(0,40,-4.7),(206,212,206),ink=False,jit=0);trees(S,t);b17(S,(0,0,lp(-1.5,.3,ea(v))),1.8,rx(-7*(1-v)),t=t,eng=DEAD,pk=dict(eyes='wide',mouth='yell',sweat=3));c=C((-5.6,-11.4,-.9),(-3.0,-10.6,-2.2),(0,0,-.3),(0,0,.0),54,54,-7,2);return (lambda u,q:c((u-.5)*2,q)),COLD
def s7(S,t,u):
    cock(S,t,1);k=ea((t-.25)*3.2);yoke(S,.72);yoke(S,-.72);air(S,'chr',(.72,1.0,-.02),26*k,head=(18*k,0,0),eyes='open' if t<.3 else 'wide',gaze=(.0+.9*k,0),brow='worried' if t<.6 else 'up',mouth='flat' if t<.7 else 'o',hl=(-.30,-1.2,1.16),hr=(.36,-1.1,1.16),sweat=3);S.box((2.6*k+.01,.02,5),(1.5,-1.3,2),(70,80,90),flag=2) if 0 else None;return C((.2,-3.5,1.9),(.42,-2.3,1.8),(.70,.8,1.74),(.76,.8,1.78),42,38,-3,3),HULL
# ---------------- 2. franz
def s8(S,t,u):
    SKY3(S,(176,200,216));clouds(S,t,10,20,8,60,-11,11,9);k=1-.0*t;b109(S,(.55,.2+.10*sn(t*1.3),-.05+bob(t,1,.06)),2.0,ry(-5+2*sn(t*1.4))@rz(-14),t=t,noprop=1,pk=dict(head=(10,0,0),gaze=(-.10,0),eyes='open' if t<HB else 'half',brow='flat' if t<HB else 'sly',mouth='flat'))
    [S.box((.16,.16,7),(x,-5.0,1),OLV,ry(x*3)) for x in(-1.42,1.42)];S.box((5,.16,.2),(0,-5.0,3.05),OLV);S.box((5,.2,.5),(0,-5.05,-1.30),OLV);[S.limb((.55,-5.0,-.55),(.55+.34*cs(a),-5.0,-.55+.34*sn(a)),.016,(240,246,250),ink=False) for a in np.linspace(.2,6.,7)]
    c=C((.1,-8.0,1.2),(.35,-5.6,1.15),(.40,0,.72),(.46,0,.95),44,40,-4,2);return c,COLD
def s9(S,t,u):
    SKY3(S);clouds(S,t,10,20,8,60,-11,11,9);h=t>HB
    b109(S,(0,0,bob(t,1,.05)),2.0,ry(3*sn(t*1.4)),t=t,kills=1,noprop=1,pk=dict(head=(0,0,0) if not h else (-16,0,0),eyes='half',brow='sly' if not h else 'angry',mouth='smirk' if not h else 'flat',gaze=(0,0)))
    if h:
        for i in range(2):
            a=HB+.06+.22*i;g=min(1.05,pop(t,a,8))
            if t>a:card(S,(-.41+.82*i,-.9,1.90),.74*g,.46*g,('bk',i),CREAM,lambda im,d:_bomb(im,d),ry(-5+10*i),1)
    return C((-.7,-6.2,1.0),(.1,-4.9,1.35),(0,0,.95),(0,0,1.15),42,42,5,-3),DAYL
def _bomb(im,d):
    W,H=im.size;c=(60,58,64);R_=lambda x,y,w,h:d.rectangle([(x-w/2)*W,(y-h/2)*H,(x+w/2)*W,(y+h/2)*H],fill=c);R_(.5,.5,.10,.72);R_(.5,.40,.86,.13);R_(.5,.82,.34,.09);[R_(x,.36,.05,.24) for x in(.2,.35,.65,.8)];[d.line([(.14*W,a*H),(.86*W,(1-a)*H)],fill=(206,50,44),width=int(.055*W)) for a in(.14,.86)]
def s10(S,t,u):
    SKY3(S,(150,186,206));clouds(S,t,8,20,10,60,-11,11,9);h=t>HB
    if not h:
        b17(S,(0,-13,1.6+bob(t)),1.9,roll(t),t=t,eng=DEAD,pil=None,trail=1);b109(S,(.0,0,0),1.9,roll(t,1,1.5),t=t,noprop=1,pk=dict(head=(0,4,0)));c=C((1.9,6.6,3.0),(.9,5.6,2.4),(0,-6,1.2),(0,-6,1.3),48,44,-5,-1);return (lambda u,q:c(u*2,q)),DAYB
    v=t-HB;b109(S,(0,1.6,-1.0),2.0,I3,t=t,noprop=1,pk=dict(head=(0,-2,0),eyes='open',gaze=(.0,.15),brow='up',mouth='smirk'));medal(S,(.0,-1.9,1.62+.02*sn(t*5)),.82*min(1.06,pop(t,HB,6)),ry(9*sn(v*4))@rz(20*sn(v*3)));c=C((.5,-6.0,1.0),(.0,-5.2,1.15),(0,0,.66),(0,0,.74),46,44,3,-2);return (lambda u,q:c((u-.5)*2,q)),DAYL
def s11(S,t,u):
    if t<=HB:SKY3(S);clouds(S,t,9,20,8,60,-11,11,9);k=ea(t*2);b109(S,(0,0,bob(t,1,.05)),2.0,ry(5*k),t=t,noprop=1,pk=dict(head=(-26*k,6*k,0),gaze=(-.6*k,.2),eyes='half' if t<.5 else 'wide',brow='flat' if t<.5 else 'worried',mouth='flat' if t<.7 else 'o'));c=C((-1.3,-4.9,1.5),(-.8,-3.7,1.45),(0,0,1.06),(0,0,1.16),42,38,-3,2);return (lambda u,q:c(u*2,q)),DAYL
    v=t-HB;hull(S,t);crew(S,t,'open' if v%1>.12 else 'closed',(-.1,-.1));c=C((-.5,-2.9,2.0),(-.1,-1.6,1.55),(-.1,2,1.1),(-.05,2,1.18),50,46,5,-1);return (lambda u,q:c((u-.5)*2,q)),HULL
def s12(S,t,u):
    h=t>HB;SKY3(S,(240,206,150),40);land(S,(222,184,122),(240,206,150),22,1,t,(3.6,9.),0)
    if not h:
        S.box((2.5,.9,.10),(0,.15,.98),(150,104,70));[S.box((.12,.12,.95),(x,.0,.47),(120,80,54)) for x in(-1.1,1.1)];S.box((1.0,.6,.03),(.2,.05,1.05),CREAM);b109(S,(-4.6,9.5,1.0),1.8,rz(30),t=0,pil=False)
        j=.10*abs(sn(t*9));air(S,'rod',(0,1.05,0),0,legs=True,eyes='open',brow='angry',mouth=talk(t,9) if t<1 else 'yell',hr=(.34,-.86,1.50+j),hl=(-.55,-.35,1.12),lean=(7,0));c=C((-.5,-3.6,1.6),(.0,-2.6,1.75),(0,.9,1.62),(0,.9,1.72),46,40,-4,2);return (lambda u,q:c(u*2,q)),DSRT
    v=t-HB;z=4.0-.75*v;r=ry(7*sn(v*2.6));air(S,'cw3',(0,2.0,z-1.2),0,legs=True,root=r,eyes='wide',brow='worried',mouth='o',hl=(-.30,-.05,2.25),hr=(.30,-.05,2.25));chute(S,(0,2.0,z+2.9),t,1.,hang=.35,L=1.95)
    k=min(1.04,pop(t,HB+.18,7));S.box((.20,.05,2.5*k),(-1.55,.9,3.9),(206,50,44),ry(45),flag=1) if 0 else None;c=C((-1.3,-7.4,1.2),(.5,-6.8,2.0),(0,2,4.9),(0,2,4.5),58,56,-4,3);return (lambda u,q:c((u-.5)*2,q)),DSRT
def s13(S,t,u):
    SKY3(S,(186,206,220));clouds(S,t,9,22,10,60,-12,10,4);h=t>HB;k=1.0 if not h else 1
    if not h:b109(S,(0,0,bob(t,1,.05)),2.0,ry(4),t=t,noprop=1,pk=dict(head=(-20,2,0),gaze=(-.4,.1),eyes='half',brow='worried',mouth='frown'));c=C((.9,-4.7,1.3),(.3,-3.6,1.35),(0,0,1.08),(0,0,1.16),40,37,3,-1);return (lambda u,q:c(u*2,q)),COLD
    v=t-HB;r=ry(5*sn(v*2.4));p=A([0,0,-1.6-.35*v]);b17(S,p,1.25,r,t=t*.2,eng=(1,1,0,1),pk=dict(eyes='wide',brow='worried',mouth='o'),trail=0);g=min(1.03,pop(t,HB,4));chute(S,p+A([0,0,6.6]),t,1.75*g,L=3.0,hang=1.5);c=C((-2.6,-15.2,-1.8),(1.8,-14.2,.4),(0,0,1.9),(0,0,1.5),56,54,-4,3);return (lambda u,q:c((u-.5)*2,q)),COLD
def s14(S,t,u):
    h=t>HB
    if not h:
        SKY3(S);fields(S,t,-15,9,x0=-50,n=(12,11));clouds(S,t,7,24,16,60,-9,11,9);k=ea(t*1.6);duo(S,t,lp(4.6,3.0,k),1.3,fk=dict(head=(0,0,0),gaze=(0,0),brow='flat'));c=duocam(2);return (lambda u,q:c(u*2,q)),DAYL
    v=t-HB;SKY3(S,(176,196,208),40);S.box((60,60,.1),(0,20,-.05),(196,202,190),ink=False,jit=0);[S.box((3,1.2,1.4),(-9+4*i,26,.6),(120,140,122),top=.6) for i in range(6)]
    b17(S,(-3.2+.6*v,21-3.0*v,11.2),.62,rx(0),t=t,eng=DEAD,pil=None,name=0,trail=0);b109(S,(1.1+.6*v,20-3.0*v,11.4),.66,t=t,pil=False)
    [S.box((.62-.04*i,.34,.22),(1.05*cs(a),1.5+.5*sn(a),.16),(190,172,130),rz(math.degrees(a)+90)) for i,a in enumerate(np.linspace(-2.9,-.25,7))]
    S.box((.5,.5,.9),(0,2.2,.45),(96,106,98));S.limb((0,2.2,.95),(.0,1.0,2.9),.18,(70,78,74));S.limb((0,1.05,2.82),(.0,.9,3.06),.25,(60,66,64));air(S,'fl1',(-.82,1.9,0),16,legs=True,eyes='wide',gaze=(.1,-.9),brow='up',mouth='o',head=(0,-14,0),hl=(-.3,-.4,1.1),hr=(.44,-.25,1.35));air(S,'fl2',(.84,1.9,0),-16,legs=True,eyes='wide',gaze=(-.1,-.9),brow='worried',mouth=talk(t),head=(0,-14,0),hl=(-.34,-.46,1.9),hr=(.36,-.46,1.9))
    c=C((.5,-4.0,.75),(-.2,-3.5,.85),(0,3,2.55),(0,3,2.75),62,62,3,-3);return (lambda u,q:c((u-.5)*2,q)),COLD
def s15(S,t,u):
    h=t>HB
    if not h:SKY3(S,(206,208,206));ocean(S,t,y0=-6,y1=60,z=-6.5,x0=-40,x1=16,step=3.6,amp=.28,sp=2);duo(S,t,fk=dict(head=(-10,0,0),gaze=(-.2,0),brow='flat'));c=duocam(-2);return (lambda u,q:c(u*2,q)),COLD
    v=t-HB;SKY3(S,(214,212,204));clouds(S,t*.5,7,20,10,60,-10,9,3);k=ea((v-.10)*3.2);b109(S,(0,0,bob(t,1,.03)),2.0,ry(3),t=t,noprop=1,pk=dict(head=(-12,-3*k,0),gaze=(-.2,0),eyes='open',brow='worried' if v<.3 else 'flat',mouth='flat' if v<.7 else 'smile',hl=('w',mixp((-.55,-.42,.45),(-.33,-.22,1.00),k))));c=C((-.9,-5.0,1.15),(-.5,-3.9,1.2),(-.08,0,.92),(-.10,0,.96),40,37,-2,0);return (lambda u,q:c((u-.5)*2,q)),COLD
# ---------------- 3. home
def s16(S,t,u):
    h=t>HB
    if not h:SKY3(S,(206,208,206));ocean(S,t,y0=-6,y1=60,z=-6.5,x0=-40,x1=16,step=3.6,amp=.28,sp=2);k=t/HB;duo(S,t,3.0+5*k**2,1.3+3.4*k**1.5,-1.0*k,ry(min(1,k*1.3)*75)@rx(-8*k));c=C((7.6,-6.6,5.0),(6.4,-7.4,3.6),(.35,1.4,.9),(.9,1.4,1.9),54,54,2,6);return (lambda u,q:c(u*2,q)),COLD
    SKY3(S,(222,206,192));ocean(S,t,y0=-16,y1=70,z=-3.4,x0=-32,x1=32,step=3.8,amp=.34,sp=2.2);b17(S,(0,0,bob(t,0,.16)),1.35,ry(4*sn(t*2)),t=t,eng=(1,1,0,1),pk=dict(eyes='half',brow='worried',sweat=3));c=C((6.4,-13.4,3.8),(2.8,-15.4,5.0),(0,0,-.6),(0,0,-.6),50,54,4,-2);return (lambda u,q:c((u-.5)*2,q)),COLD
def s17(S,t,u):
    h=t>HB;SKY3(S,(188,206,216),60);S.box((120,120,.1),(0,40,-.05),(134,162,104),ink=False,jit=0);S.box((8,120,.02),(0,40,.02),(150,148,146),ink=False,jit=0)
    if not h:
        o=(t*9)%6;[S.box((.35,2.6,.02),(0,-8+6*i+o,.05),WT) for i in range(12)];z=max(.0,.55*(1-t*2.6))+.06*abs(sn(t*11))*(t>.4);b17(S,(0,0,2.1+z),1.8,rx(3*math.exp(-t*3)),t=t,eng=DEAD,pk=dict(eyes='wide',mouth='grin',brow='up'),trail=1);[S.limb((x,-2.2,2.0+z),(x,-2.4,.5+z),.16,DK) for x in(-2.8,2.8)];[S.box((.3,.95,.95),(x,-2.4,.48+z),(50,46,52),rx(45*i)) for x in(-2.8,2.8) for i in(0,1)]
        if t>.35:[S.box((.4+.5*j/6,)*3,(x+.3*rnd(j),-1.6+.9*j,.3+.10*j),(206,204,198),ry(40*j+90*t),flag=2,lw=6) for x in(-2.8,2.8) for j in range(6)]
        c=C((-4.4,-12.6,.9),(-2.0,-11.0,1.3),(0,0,2.2),(0,0,2.3),54,52,-7,0);return (lambda u,q:c(u*2,q)),DAYL
    b17(S,(-3.4,11.5,2.1),1.8,rz(-40),t=0,eng=(0,0,0,0),pil=None,trail=0);[S.box((.3,.95,.95),(x,10,.48),(50,46,52),rx(45*i)) for x in(-5.2,-1.0) for i in(0,1)];air(S,'chr',(0,.7,0),0,legs=True,eyes='half' if t-HB<.5 else 'open',gaze=(0,0) if t-HB<.5 else (.2,-.7),brow='worried',mouth='flat',hl=(-.50,-.14,.95),hr=(.12,-.44,1.16),head=(0,0 if t-HB<.5 else -7,0));c=C((.6,-3.9,1.2),(.0,-3.0,1.6),(0,.8,1.72),(0,.8,1.84),48,42,4,-1);return (lambda u,q:c((u-.5)*2,q)),DAYL
def room(S,c=(146,108,86),win=1):
    S.box((9,.1,6),(0,2.6,3),c,ink=False,jit=0);S.box((9,10,.06),(0,0,-.03),(112,78,58),ink=False,jit=0);S.box((9,.14,.24),(0,2.5,.12),WT)
def sketch(im,d):
    W,H=im.size;d.rectangle([.1*W,.10*H,.9*W,.68*H],fill=(206,214,214),outline=INK,width=7);d.ellipse([.33*W,.18*H,.67*W,.60*H],fill=(236,206,178),outline=INK,width=8);d.rectangle([.33*W,.16*H,.67*W,.28*H],fill=(96,74,60),outline=INK,width=7);txt(im,'?',.5,.44,int(H*.24),(190,46,42));txt(im,'WHO?',.5,.84,int(H*.17))
def s18(S,t,u):
    room(S);h=t>HB;S.box((3.0,.08,2.0),(0,2.45,2.45),(190,150,104));S.box((.82,.04,1.0),(.0,2.38,2.55),CREAM,ry(-3),front=img('sk',.82,1.0,CREAM,sketch,7,800));r=random.Random(2)
    for i,(x,z) in enumerate(((-1.05,2.9),(-1.0,2.05),(1.05,2.85),(1.02,2.0))):S.box((.56,.03,.44),(x,2.38,z),(WT,(226,214,186))[i%2],ry(8*rnd(i)),front=img(('nt',i),.56,.44,WT,lambda im,d:([d.line([(.12*im.width,(.2+.16*j)*im.height),(.86*im.width,(.2+.16*j)*im.height)],fill=(120,114,110),width=8) for j in range(5)] if i%2 else (_cross(im,d))),6,700));S.limb((x,2.33,z+.1),(0,2.33,2.95),.018,(200,50,46),ink=False)
    a=ea(t/HB)
    if t<.40:air(S,'chr',(0,.95,0),0,eyes='open',gaze=(0,-.2),brow='worried',mouth='flat',hl=(-.3,-.5,1.1),hr=(.3,-.5,1.1),bare=1)
    else:bloke(S,'chO',(0,.95,0),0 if not h else 8,hat='',legs=False,eyes='half',gaze=(0,0) if not h else (.3,-.6),brow='worried',mouth='flat',hl=(-.3,-.5,1.1),hr=(.10,-.42,1.50) if h else (.3,-.5,1.1),head=(0,0 if not h else -6,0))
    if .30<t<.52:S.box((4,.02,4),(0,-.9,1.6),(255,246,220),flag=1) if abs(t-.41)<.05 else None
    S.box((2.6,.9,.10),(0,.1,.96),(130,82,56));S.limb((-.95,.15,1.0),(-.95,.15,1.5),.07,GLD);S.box((.52,.52,.34),(-.95,.15,1.62),(96,140,112),top=.6);return C((.5,-3.5,1.9),(-.1,-2.6,1.8),(0,1.2,1.75),(0,1.2,1.85),48,42,-3,2),ROOM
def s19(S,t,u):
    h=t>HB;bg(S,(170,210,226),24);S.box((60,44,.1),(0,10,-.05),(136,176,104),ink=False,jit=0);S.box((1.5,30,.02),(1.5,6,.02),(206,196,180),ink=False,jit=0);S.box((6,2.5,3.0),(.4,10,1.5),(246,214,170));S.box((6.8,3.2,1.5),(.4,10,3.6),(176,92,72),top=.3);[S.box((.9,.1,1.0),(x,8.7,1.7),(120,170,190)) for x in(-1.2,2.0)]
    for x in(-3.4,4.6):S.limb((x,8,0),(x+.3,8,4.2),.24,(150,112,78));[S.box((1.9,.34,.10),(x+.3+.8*cs(a),8+.3*sn(a),4.2-.25*abs(cs(a))),(92,150,88),rz(math.degrees(a))@ry(24)) for a in np.linspace(0,5.5,6)]
    S.box((.16,.16,1.15),(-.62,.5,.57),WT);S.box((.50,.85,.46),(-.62,.45,1.34),(70,106,160));S.box((.52,.05,.44),(-.62,.0,1.34),(50,78,126),rx(0) if not h else rx(80));S.box((.05,.30,.20),(-.34,.45,1.64),(206,50,44))
    bloke(S,'chO',(.42,.95,0),-10 if not h else 0,hat='',eyes='half' if not h else 'wide',gaze=(-.7,.3) if not h else (-.1,.6),brow='flat' if not h else 'up',mouth='flat' if not h else 'o',hl=(-.56,-.52,1.34) if not h else (-.34,-.62,1.26),hr=(.44,-.1,.95) if not h else (.30,-.62,1.26))
    if h:k=min(1.05,pop(t,HB,7));card(S,(.40,.12,1.30),1.02*k,.66*k,'env',CREAM,env,rx(-14)@ry(-4),1)
    return C((-.9,-3.9,1.7),(.2,-2.7,1.72),(-.1,.8,1.52),(.30,.8,1.60),47,43,-3,2),DAYL
def env(im,d):
    W,H=im.size;[d.line([((.08+.06*i)*W,y*H),((.11+.06*i)*W,y*H)],fill=((200,50,46),(50,80,150))[i%2],width=14) for i in range(15) for y in(.05,.95)];d.rectangle([.70*W,.12*H,.92*W,.50*H],fill=(206,50,44),outline=INK,width=6);P=[(.81,.16),(.835,.24),(.88,.22),(.865,.32),(.89,.36),(.82,.40),(.82,.46),(.80,.46),(.80,.40),(.73,.36),(.755,.32),(.74,.22),(.785,.24)];d.polygon([(x*W,y*H) for x,y in P],fill=WT);txt(im,'CANADA',.33,.22,int(H*.17),(60,70,90));txt(im,'CHARLIE BROWN',.42,.62,int(H*.15))
def lett(im,d):
    W,H=im.size;txt(im,'DEAR CHARLES,',.34,.13,int(H*.085));[d.line([(.10*W,y*H),((.9-.1*(i%3))*W,y*H)],fill=(130,122,116),width=9) for i,y in enumerate((.24,.31,.38))];txt(im,'I WAS THE ONE.',.5,.56,int(W*.145),(178,46,42));d.line([(.12*W,.66*H),(.88*W,.64*H)],fill=(178,46,42),width=12);txt(im,'FRANZ',.72,.84,int(H*.10))
def s20(S,t,u):
    room(S,(132,104,92));h=t>HB;bloke(S,'chO',(0,1.45 if h else 1.0,.0 if not h else .46),0,hat='',legs=False,eyes='open' if not h else ('closed' if t>HB+.9 else 'wide'),gaze=(0,.7),brow='worried' if not h else 'up',mouth='flat' if not h else 'wob' if t<HB+.9 else 'smile',sweat=0,hl=(-.40,-.62,1.18),hr=(.40,-.62,1.18))
    if not h:S.box((.94,.02,.80),(0,.30,1.10),CREAM,rx(-22),front=img('bk2',.94,.80,CREAM,lambda im,d:None,6,500));c=C((.5,-3.2,2.1),(.1,-2.5,2.0),(0,.9,1.60),(0,.9,1.62),44,40,3,0);return (lambda u,q:c(u*2,q)),ROOM
    k=min(1.03,pop(t,HB,5));S.box((1.50*k,.02,1.30*k),(0,.05,1.50),CREAM,rx(-8)@ry(-2),front=img('let',1.5,1.3,CREAM,lett,7,900));[S.box((.17,.10,.24),(x*.72,-.02,1.30),(242,202,170)) for x in(-1,1)]
    for x in(-.10,.17):
        if t>HB+.35:S.box((.05,.03,.08),(x-.02,1.17,2.24-.5*((t*.9+x)%.5)),(140,200,232),top=.5) if 0 else None
    c=C((-.25,-3.3,1.9),(.0,-2.5,1.78),(0,.5,1.55),(0,.5,1.55),52,50,-3,1);return (lambda u,q:c((u-.5)*2,q)),ROOM
def lake(S,t,c=(250,190,130)):
    SKY3(S,c,60);[S.box((9,1,2.6+1.2*(i%3)),(-26+7.5*i,52,.6),((120,120,150),(140,132,156))[i%2],top=.35) for i in range(8)];ocean(S,t,[(70,120,160),(84,138,172),(62,108,148),(98,152,180)],y0=-4,y1=44,z=-.25,x0=-22,x1=22,step=2.6,amp=.07,sp=1.3)
def s21(S,t,u):
    h=t>HB;lake(S,t,(168,212,226));z=.05*sn(t*2.4);R=ry(2*sn(t*2.1));S.box((3.5,.10,.62),(0,.15,.28+z),(176,70,58),R);S.box((3.3,.10,.5),(0,1.75,.30+z),(150,58,48),R);S.box((3.3,1.6,.06),(0,.95,.14+z),(150,100,66),R);[S.box((.12,1.6,.6),(x,.95,.28+z),(176,70,58),R) for x in(-1.72,1.72)];S.box((3.6,.16,.08),(0,.10,.61+z),WT,R)
    k=ea((t-HB)*3);bloke(S,'chO',(-.80,1.05,-.35+z),10,hat='straw',legs=False,eyes='happy' if h else 'open',gaze=(.6,0),brow='up',mouth='grin' if h else 'smile',hl=(-.35,-.55,1.25),hr=('w',mixp((-.35,.50,.95),(.50,1.32,1.20),k)) if h else (.25,-.6,1.20));r=bloke(S,'frO',(.80,1.05,-.35+z),-10,hat='straw',legs=False,eyes='happy' if h else 'half',gaze=(-.6,0),brow='up',mouth='grin' if h else 'smirk',hr=(.44,-.5,1.45),hl=(-.25,-.55,1.20))
    a=r['R'][0];S.limb(a-A([0,0,.2]),a+A([.75,-.5,1.35]),.05,(120,80,50));tip=a+A([.75,-.5,1.35])
    if not h:S.limb(tip,(2.1,-.9,.0),.014,WT,ink=False)
    else:f=A([.06,-.35,2.02+.06*sn(t*20)]);S.limb(tip,f+A([0,0,.25]),.014,WT,ink=False);S.box((.20,.12,.50),f,(150,176,190),ry(14*sn(t*18)),top=.7);S.box((.30,.06,.18),f-A([0,0,.32]),(120,150,170),ry(14*sn(t*18)),top=.5);S.box((.05,.02,.05),f+A([-.03,-.07,.14]),INK)
    return C((-1.2,-4.9,1.1),(.3,-4.1,1.6),(0,.9,1.05),(0,.9,1.18),50,47,-4,2),DAYL
def s22(S,t,u):
    room(S,(108,92,98));h=t>HB;S.box((2.9,.8,.10),(0,.75,1.02),(120,76,54));S.box((2.8,.10,1.0),(0,.42,.52),(98,62,46));S.box((.86,.08,1.04),(-.50,.72,1.62),GLD,rz(10)@rx(-5));R=rz(10)@rx(-5)
    S.box((.70,.05,.88),A([-.50,.72,1.62])+R@A([0,-.05,0]),(170,186,194),R,front=img('brp',.84,1.04,(170,186,194),brop,7,800),jit=0)
    for x in(-1.18,):S.box((.13,.13,.34),(x,.55,1.24),WT);S.box((.09,.05,.17+.03*sn(t*13)),(x,.52,1.51),(255,186,70),flag=1)
    bloke(S,'frO',(.58,1.30,-.02),16 if not h else 14,hat='',legs=False,eyes='half' if t<HB+.7 else 'closed',gaze=(-.8,.3),brow='worried',mouth='flat' if not h else 'frown',hl=(-.50,-.60,1.38),hr=(.35,-.2,.95),head=(0,6,0));return C((.5,-3.5,1.75),(.0,-2.9,1.76),(.08,.9,1.56),(.05,.9,1.60),50,46,2,-1),dict(ROOM,col=(.92,.74,.54),amb=(.36,.34,.42))
def brop(im,d):
    W,H=im.size;d.polygon([(.12*W,H),(.20*W,.74*H),(.8*W,.74*H),(.88*W,H)],fill=(112,126,142),outline=INK);d.rectangle([.28*W,.24*H,.72*W,.72*H],fill=(242,202,170),outline=INK,width=9);d.rectangle([.26*W,.16*H,.74*W,.32*H],fill=(120,84,54),outline=INK,width=9);[d.ellipse([(x-.06)*W,.42*H,(x+.06)*W,.52*H],fill=(250,248,240),outline=INK,width=7) for x in(.39,.61)];[d.ellipse([(x-.02)*W,.45*H,(x+.02)*W,.49*H],fill=INK) for x in(.39,.61)];d.arc([.40*W,.52*H,.60*W,.64*H],15,165,fill=INK,width=10);wob(d,(.5*W,.76*H),(.5*W,H),7)
def s23(S,t,u):
    lake(S,t);[S.box((7.5,.1,7.5),(0,58-.02*i,9),(255,232,160),ry(22.5*i),flag=1,ink=False) for i in range(4)];S.box((5,5,5),(0,57,7),(255,222,140),flag=1,ink=False) if 0 else None;[S.box((3.4,.44,.12),(0,-1.8+.47*i,.30),((168,122,84),(150,106,72))[i%2]) for i in range(9)];[S.box((.2,.2,1.2),(x,2.0,.1),(120,84,58)) for x in(-1.7,1.7)]
    v=t-HB;k=ea((t-HB+.1)*2.6);L=dict(hat='',legs=True,eyes='half' if t<HB else 'happy',mouth='smile' if t<HB else 'grin',brow='up')
    up=ea((t-2.6)*1.2);g=(0,-.8*up) ;L['eyes']='open' if up>.4 else L['eyes'];H=(0,-10*up,0)
    bloke(S,'chO',(-.42,1.1,.36),6,gaze=g,head=H,hr=('w',mixp((-.05,.75,1.25),(.66,1.42,1.62),k)),hl=(-.46,-.12,.95),**L);bloke(S,'frO',(.44,1.1,.36),-6,gaze=g,head=H,hl=('w',mixp((.05,.75,1.25),(-.66,1.46,1.58),k)),hr=(.46,-.12,.95),**L)
    f=ea((t-1.9)/2.6);y=lp(34,15,f);x=lp(-9,-.9,f);b17(S,(x,y,lp(9.5,8.0,f)),.52,rz(16)@ry(3*sn(t)),t=t,hurt=0,pil=None,name=0);b109(S,(x+3.6,y-2.6,lp(9.6,7.7,f)),.56,rz(16)@ry(-3*sn(t)),t=t,pil=False);return C((.0,-3.0,1.75),(0,-5.4,1.5),(0,1.1,2.02),(0,1.1,2.85),42,54,1,0),SUNS
