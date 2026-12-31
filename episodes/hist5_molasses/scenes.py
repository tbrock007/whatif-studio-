"""The Great Molasses Flood : every shot. f(S,t,u) draws the scene at pose time t and returns camera(real u,real t) and light."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../kit/paper'))
from molasses import *
from goo import _at
SUN=dict(light=(-2.2,-3.6,5.0),col=(1.02,.94,.78),amb=(.46,.46,.50),ext=8.);SHADE=dict(light=(-2,-3.6,4.4),col=(.86,.76,.64),amb=(.40,.38,.42),ext=7.);ROOM=dict(light=(-1.8,-3.6,4.2),col=(.98,.86,.68),amb=(.44,.40,.40));DUSK=dict(light=(-2.2,-3.6,4.4),col=(.78,.72,.78),amb=(.42,.42,.52),ext=7.);SPOT=dict(light=(-1.2,-3.6,5.),col=(1.05,.90,.66),amb=(.30,.28,.34))
SKIN=lambda w:SPEC[w]['sk']
def C(a,b,la,lb=None,f=44,f2=None,r=0,r2=None,e=ea):
    lb=la if lb is None else lb;f2=f if f2 is None else f2;r2=r if r2 is None else r2
    return lambda u,t:(mixp(a,b,e(u)),mixp(la,lb,e(u)),lp(f,f2,e(u)),lp(r,r2,e(u)))
def side(S,y=2.4,x=2.3,n=3):
    """house fronts down both sides of the street"""
    for q in(-1,1):
        for i in range(n):
            c=[(172,86,68),(196,150,106),(150,74,62)][(i+(q>0))%3];h=4.4+.6*(i%2);S.box((1.2,1.5,h),(q*(x+.6),y+1.55*i,h/2),c)
            for b in range(4):S.box((.05,.5,.6),(q*(x-.01),y+1.55*i,.9+1.05*b),(90,112,132));S.box((.09,.6,.08),(q*(x-.02),y+1.55*i,.56+1.05*b),(236,228,210))
def runner(S,t,y,mouth='o',eyes='wide',yaw=0,gz=(0,0),x=0,hd=0,sp=2.1,**k):
    a=sn(2*math.pi*t*sp);return bloke(S,'run',(x,y,0),yaw,eyes=eyes,brow='worried',mouth=mouth,gaze=gz,walk=t*sp,amp=48,lean=(-14,0),hl=(-.42,-.34-.22*a,1.22+.26*a),hr=(.42,-.34+.22*a,1.22-.26*a),sweat=2,head=(hd,0,3*a),**k)
# ---------------- hook
def h1(S,t,u):
    street19(S,t,sun=0);side(S,1.6);wave(S,t,4.6-1.0*t,4.6,5.6,1.);runner(S,t+.1,.75-.2*t);return C((.5,-3.6,.75),(-.1,-3.3,1.1),(0,1,1.6),(0,1,1.9),54,52,-5,3),SUN
def h2(S,t,u):
    street19(S,t,sun=0);side(S,1.6);wave(S,t+2,2.55-.55*t,3.9,5.,1.1,seed=4);runner(S,t,.2,yaw=-14,hd=20 if t<.9 else -10,gz=(.9,.2) if t<.9 else (0,0),mouth='yell' if t>.9 else 'wob');return C((-.6,-2.8,1.5),(.1,-2.3,1.95),(0,.6,1.75),(0,.6,2.0),50,46,6,-4),SUN
def h3(S,t,u):
    street19(S,t,sun=0);side(S,1.6);wave(S,.5+t*.15,1.75,3.7,5.,1.25,seed=8,deb=0,foam=0);k=ea((t-.25)*5);l=ea((t-.55)*6);v=min(1,t/.28);r=bloke(S,'run',(0,.05,0),0,eyes='wide' if t<.95 else 'happy',brow='worried' if t<.95 else 'up',mouth='o' if t<.95 else 'smile',gaze=(0,.8*(1-k)),head=(0,-10*(1-l),0),hl=(-.5,-.25,1.0),hr=mixp((.45,-.3,1.2),(.10,-.44,1.76),l))
    if v<1:blob(S,(.02,-.42,3.3-1.05*v),.10)
    else:drip(S,lambda q:r['h']((.05+q[0],-.30+q[1],.10+q[2])),.05+.05*min(1,(t-.28)*2),.032)
    return C((.3,-2.7,1.6),(0,-2.05,1.95),(0,.4,1.95),(0,.4,2.0),48,42,-3,2),SUN
# ---------------- the tank
def s1(S,t,u):
    street19(S,t);k=bk(t*1.5);tank(S,(.0,4.4,0),1.75,4.9*max(.05,k),sign=t>.7,k=1. if t>.66 else .5,roof=t>.6);bloke(S,'bos',(-.72,.6,0),10,eyes='happy',brow='up',mouth='grin',hl=(-.75,-.25,1.5+.03*sn(t*14)),hr=(.80,-.2,1.75+.03*sn(t*14)));[S.box((.14+.4*v,.05,.14+.4*v),(q*(1.6+.5*v),2.6,.2+.7*v),(206,196,180),ry(q*30*v+i*40),flag=2,lw=5) for i in range(4) for q in(-1,1) for v in[min(1,max(0,t*1.4-.1*i))] if v<1];return C((.7,-4.0,.7),(.2,-3.8,1.5),(0,2,2.6),(0,2,2.05),58,56,-5,3),SUN
def s2(S,t,u):
    S.box((30,30,.1),(0,4,-.1),(156,146,138),ink=False,jit=0);ring(S,(0,1.6,0),1.55,2.4,n=10);z=.5+1.55*ea(t/1.6)
    sheet(S,lambda a,b:(1.52*(2*b-1.)*cs(math.pi*0)*0+(1.50*(2*a-1))*math.sqrt(max(0.,1-(2*b-1)**2)),1.6+1.50*(2*b-1),z+.04*sn(a*9+t*5)+.05*sn(b*11-t*4)),16,14,t*.10,key='pool',style='pool')
    S.limb((-2.6,3.4,3.3),(-.35,2.0,3.3),.34,(110,118,126));S.limb((-.35,2.0,3.3),(-.35,2.0,3.05),.40,(90,98,108))
    q=lambda v:A([-.35,1.78,0])+A([v[0],v[1],v[2]]);w=lambda f:.13+.03*sn(f*9+t*14)+.10*(1-f)**4;PR=[(.02*sn(f*6+t*9),z+.05+(3.0-z)*f,w(f)) for f in np.linspace(0,1,12)];strip(S,lambda v:q((v[0],.02,v[2])),[(a,b,c+.03) for a,b,c in PR],INK);strip(S,q,PR,G1);strip(S,lambda v:q((v[0],-.02,v[2])),[(a-.05,b,c*.22) for a,b,c in PR],G3)
    for i in range(3):v=(t*1.4+i/3)%1;[S.limb(A([-.35+(.25+.7*v)*cs(a),1.95+(.25+.7*v)*sn(a),z+.10]),A([-.35+(.25+.7*v)*cs(a+.5),1.95+(.25+.7*v)*sn(a+.5),z+.10]),.035*(1-v)+.01,G3,ink=False) for a in np.arange(0,6.2,.52)]
    for i,(w_,x) in enumerate((('wrk',-1.05),('gre',1.1))):bloke(S,w_,(x,3.35,.95),-x*10,eyes='open',gaze=(-.5*x,-.7),brow='up',mouth='o' if t>.9 else 'smile')
    return C((.8,-2.2,5.2),(-.1,-1.9,4.6),(0,1.7,1.3),(0,1.8,1.5),50,46,8,-5),SUN
def desk19(S,y=.2):desk(S,y)
def s3(S,t,u):
    office(S,(126,150,132));card(S,(-.72,2.3,2.95),.95,.66,'dip',(250,240,214),lambda im,d:(txt(im,'DIPLOMA',.5,.26,int(im.width*.17)),txt(im,'IN MONEY',.5,.62,int(im.width*.20),(60,120,70))));desk19(S,.0);k=ea((t-.8)*5);R=rx(-14)@ry(180*k)
    def bp(im,d):W,H=im.size;d.rectangle([.32*W,.30*H,.68*W,.78*H],outline=(240,246,255),width=10);d.line([(.32*W,.30*H),(.5*W,.16*H),(.68*W,.30*H)],fill=(240,246,255),width=10);txt(im,'TANK',.5,.90,int(W*.14),(240,246,255));d.line([(.12*W,.80*H),(.88*W,.80*H)],fill=(240,246,255),width=8)
    bloke(S,'bos',(0,.70,0),0,eyes='open' if t<.8 else 'half',gaze=(0,-.7) if t<.8 else (0,0),brow='up',mouth='flat' if t<.8 else 'smirk',hl=(-.44,-.66,1.32),hr=(.44,-.66,1.32),head=(0,0,12*k));card(S,(0,-.10,1.42),.86,.62,'bpr',(52,92,150),bp,R=R,edge=(60,100,156));return C((-.4,-3.2,1.6),(0,-2.5,1.85),(0,.5,1.75),(0,.5,1.86),48,43,4,-2),ROOM
def s4(S,t,u):
    office(S,(126,150,132));h=t>.86;k=ea((t-.72)*7);card(S,(.34,1.5,2.35),1.56,1.75,('chk',h),(250,244,226),lambda im,d:[txt(im,'TO DO',.5,.13,int(im.width*.17))]+[(txt(im,s,.58,.34+.17*i,int(im.width*.115)),d.rectangle([.10*im.width,(.29+.17*i)*im.height,.20*im.width,(.39+.17*i)*im.height],outline=INK,width=9)) for i,s in enumerate(('BUILD TANK','FILL TANK','TEST TANK'))]+[d.line([(.09*im.width,(.36+.17*i)*im.height),(.14*im.width,(.39+.17*i)*im.height),(.23*im.width,(.26+.17*i)*im.height)],fill=(60,140,70),width=16) for i in(0,1)]+([d.line([(.26*im.width,.685*im.height),(.92*im.width,.665*im.height)],fill=(206,44,40),width=20)] if h else []))
    bloke(S,'bos',(-.78,.75,0),16,eyes='open' if not h else 'happy',gaze=(.8,.3),brow='flat' if not h else 'up',mouth='flat' if not h else 'grin',hr=('w',mixp((-.02,.70,1.75),(.70,1.05,2.05),k)),hl=None);S.limb(mixp((-.02,.62,1.80),(.70,.97,2.10),k),mixp((.13,.60,2.0),(.84,1.0,2.28),k),.05,(200,50,46));return C((.5,-3.2,1.7),(.05,-2.7,2.05),(-.04,1,1.95),(-.06,1,2.15),50,47,-4,2),ROOM
def drips(S,t,x0,x1,z0,y,n=10,L=1.2,seed=1):
    for i in range(n):
        r=random.Random(i*5+seed);x=lp(x0,x1,(i+.5)/n)+.05*rnd(i);z=z0+.9*r.random();l=L*(.3+.7*r.random())*min(1,.15+t*.75);drip(S,_at((x,y-.10,z)),l,.05+.025*r.random())
        if i%3==0:v=(t*.9+r.random())%1;blob(S,(x,y-.12,z-l-.12-2.2*v*v),.07)
def wall(S,c=STEEL,y=2.0,sg=0):
    S.box((9,.12,7),(0,y,3.2),c,ink=False,jit=0)
    for z in(.9,2.35,3.8,5.2):S.box((9,.10,.20),(0,y-.08,z),dk_(c,.80));[S.box((.10,.08,.10),(-3.1+.34*i,y-.16,z),dk_(c,1.22)) for i in range(19)]
    for x in(-1.7,1.5):S.box((.18,.10,7),(x,y-.07,3.2),dk_(c,.84))
    S.box((14,12,.1),(0,0,-.05),(156,146,138),ink=False,jit=0)
def s5(S,t,u):
    wall(S);drips(S,t,-1.5,1.5,2.4,1.86,12,1.5);d=t>.88;bloke(S,'wrk',(0,.75,0),0,eyes='open' if not d else 'closed',gaze=(0,1.),brow='worried',mouth='flat' if not d else 'frown',head=(0,-14 if not d else 0,0),goo=1 if d else 0,hl=(-.5,-.2,1.0),hr=(.5,-.2,1.0))
    if t<.90:blob(S,(0,.42,2.6+2.2*(1-(t/.9)**2)),.13,sq=1.15)
    return C((.5,-3.0,1.2),(0,-2.6,1.8),(0,1,2.0),(0,1,1.85),52,46,-5,2),SHADE
def s6(S,t,u):
    wall(S);drips(S,t+1.5,-1.3,1.3,2.3,1.86,11,1.2,3)
    for i,(w,x) in enumerate((('lad',-.42),('las',.44))):
        b=hop(t+i*.18,.10);r=bloke(S,w,(x,.55,b),-x*16,eyes='happy' if t>.8 else 'wide',gaze=(0,.7),brow='up',mouth='grin',hl=(-.24,-.44,.66 if t<.8 else .74),hr=(.24,-.44,.66 if t<.8 else .74));bucket(S,(x+.02*x,.02,.36+b+(.10 if t>.8 else 0)),.95,1)
        strip(S,_at((x,.02,0)),[(0,.72+b,.05),(0,1.0+b,.03),(0,2.6,.04)],G1) if t<.8 else None
    return C((-.5,-2.7,.8),(0,-2.2,1.05),(0,.6,1.05),(0,.6,1.10),51,48,4,-3),SHADE
def hop(t,a=.06,b=2.25):return a*abs(sn(math.pi*t*b))
def s7(S,t,u):
    street19(S,t);j=(.6+.8*(t>.8));tank(S,(.1,3.9,0),1.7,4.6,leak=1.,t=t,shake=2*j,bulge=.5*abs(sn(t*9)))
    for i in range(3):
        v=(t*1.4+i/3)%1
        for q in(-1,1):S.box((.10,.05,.7+.5*v),(q*(1.0+.9*v)+.1,1.9,2.7),(255,240,190),ry(q*18),flag=2,lw=6)
    for w,x,yw in(('wrk',-.72,18),('gre',.70,-18)):bloke(S,w,(x-.12*x*0,.5,0),yw,eyes='wide',gaze=(-x,.7),brow='worried',mouth='wob' if t>.8 else 'o',lean=(6,x*8),hl=(-.32,-.35,1.55) if t>.8 else None,hr=(.32,-.35,1.55) if t>.8 else None)
    return C((-.5,-3.9,1.0),(.1,-3.5,1.4),(0,1.5,2.3),(0,1.5,2.0),56,52,6,-5),SUN
def s8(S,t,u):
    street19(S,t);tank(S,(1.3,5.6,0),1.9,5.2,leak=1.,t=t)
    if t<.88:
        for i,(w,x) in enumerate((('lady',-.72),('mur',0),('gre',.74))):bloke(S,w,(x,.85+.25*(i%2),0),-x*10,eyes='open',brow='angry',mouth='yell' if int(t*8+i)%2 else 'frown',hr=(.42,-.42,1.95+.08*sn(t*18+i)),hl=(-.42,-.3,1.2))
        return C((.3,-3.4,1.5),(0,-3.0,1.7),(0,1,1.7),None,50,47,-4,0),SUN
    v=t-.88;r=bloke(S,'bos',(0,.55,0),0,eyes='happy',brow='up',mouth='grin',hr=(.36,-.52,2.02+.03*sn(t*20)),hl=(-.34,-.52,1.05));S.box((.05,.05,.22),r['R'][0]+A([0,0,.14]),SKIN('bos'));return C((0,-2.8,1.7),(0,-2.5,1.8),(0,.8,1.72),None,46,43,0,3),SUN
def s9(S,t,u):
    wall(S);k=ea((t-.05)/1.45);sw=sn(t*9)
    for i in range(7):
        v=min(1,max(0,k*7-i));x=-1.45+.42*i
        if v>0:S.box((.46,.06,2.9*v),(x,1.80,3.55-1.45*v),(112,64,38) if i%2 else (104,58,34),ry(1.5*rnd(i)))
    x=min(.80,-1.30+2.5*k);drips(S,2,-1.5,1.5,2.4,1.72,9,1.1,3) if k>.98 else None;w=bloke(S,'wrk',(max(-.60,min(.36,x-.42)),.95,0),6,eyes='open',gaze=(.6,.5),brow='flat',mouth='flat',hr=('w',(x,1.42,2.25+.40*sw)),hl=(-.30,-.46,1.12));S.limb((x,1.40,2.15+.40*sw),(x,1.52,2.55+.40*sw),.05,(196,150,96));S.box((.34,.12,.24),(x,1.62,2.68+.40*sw),(112,64,38));bucket(S,(.62,-.05,.0),1.7,1,'PAINT');return C((-.5,-3.0,1.4),(.1,-2.7,1.7),(-.1,1,1.75),(.05,1,1.8),50,47,5,-3),SHADE
def s10(S,t,u):
    street19(S,t);tank(S,(.25,3.4,0),1.75,4.9,c=(98,54,32),leak=1.3,t=t+2);h=t>.86;r=bloke(S,'bos',(-.28,.35,0),4,eyes='half' if not h else 'happy',brow='sly',mouth='smirk' if not h else 'grin',hr=(.46,-.50,1.72) if h else (.2,-.44,1.1),hl=(-.30,-.40,1.1))
    if h:S.box((.07,.08,.24),r['R'][0]+A([0,0,.15]),SKIN('bos'))
    if h:
        for i in range(3):a=t*3+i*2.1;S.box((.10,.04,.34),(.95+.1*cs(a),1.3,3.2-.6*i),(255,246,200),ry(45*i+t*80),flag=2,lw=5)
    return C((.5,-3.4,1.2),(.0,-2.9,1.75),(0,1,2.2),(0,1,1.9),52,46,-4,3),SUN
# ---------------- the day
def lunch(S,p,R=None):
    p=A(p,float);S.box((.30,.20,.05),p,(226,180,112),R);S.box((.28,.18,.05),p+A([0,0,.05]),(120,170,80),R);S.box((.30,.20,.06),p+A([0,0,.10]),(232,188,120),R)
def s11(S,t,u):
    street19(S,t);el(S,7.2,3.3);tank(S,(1.6,6.0,0),1.6,4.8,c=(98,54,32),leak=.6,t=t);c=int(t*6)%2
    for i,(w,x) in enumerate((('run',-.62),('lady',.05),('wrk',.74))):r=bloke(S,w,(x,.85+.25*(i%2),0),-x*8,eyes='happy' if (i+int(t*1.2))%2 else 'open',gaze=(-.5*x,0),brow='up',mouth=('o' if (c+i)%2 else 'smile'),hl=(-.12,-.46,1.45+.03*sn(t*9+i)),hr=(.14,-.46,1.45+.03*sn(t*9+i)));lunch(S,A([x,.85+.25*(i%2)-.50,1.52+.03*sn(t*9+i)]))
    return C((-.6,-3.8,2.3),(.05,-3.2,1.75),(.1,1.2,2.0),(.05,1,1.75),53,49,4,-2),SUN
def s12(S,t,u):
    street19(S,t);el(S,7.2,3.3);j=.03*sn(t*60);h=t>.86;tank(S,(1.6,6.0,0),1.6,4.8,c=(98,54,32),leak=1,t=t,shake=1.5)
    for i,(w,x) in enumerate((('run',-.46),('lady',.50))):
        r=bloke(S,w,(x,.55,abs(j)),-x*14,eyes='open' if not h else 'closed',gaze=(-.9 if i==0 else -.6,.3),brow='up' if not h else 'flat',mouth='flat' if not h else 'smile',hl=(-.42,-.12,1.98) if not h else (-.60,-.22,1.55),hr=(.14,-.46,1.42) if not h else (.60,-.22,1.55),head=(-12 if not h else 0,0,8 if h else -6))
    [S.box((.06,.05,.06),(-1+2*random.Random(i).random(),.2,.05+.5*abs(sn(t*14+i))),(120,110,100)) for i in range(16)];return C((.3,-3.0,1.6),(0,-2.5,1.85),(0,.6,1.75),(0,.6,1.85),47,43,-3,3),SUN
def s13(S,t,u):
    street19(S,t,sky=(140,160,176),sun=0);k=ea((t-.3)*1.0);tank(S,(.0,3.2,0),1.8+.25*k,5.2,c=(98,54,32),leak=1.6,t=t+1,shake=2+3*k,bulge=1.2*k,roof=1)
    for i,(w,x) in enumerate((('run',-.60),('lady',.62))):bloke(S,w,(x,.35,0),-x*10,eyes='happy' if t<.88 else 'wide',brow='up' if t<.88 else 'worried',mouth='smile' if t<.88 else 'wob',gaze=(-.6*x,.8) if t>.88 else (0,0),hl=None)
    return C((0,-3.6,.65),(0,-3.4,.95),(0,1.5,2.2),(0,1.5,2.5),58,60,-3,4),SHADE
def riv(S,t,sg,z=2.0,x=0,n=1):
    c=(98,54,32);S.box((7,.12,7),(0,2.0,2.),c,ink=False,jit=0);S.box((7,.10,.55),(0,1.90,z),dk_(c,.80));S.box((.5,.10,7),(sg*.9,1.92,2.),dk_(c,.86))
    for i in range(7):
        xx=-1.5+.5*i;out=abs(xx-x)<.05
        if out:v=t*4.2;S.box((.34,.20,.34),(x+sg*.25*v,1.8-1.9*v,z+.35*v-.4*v*v),(196,190,186),ry(t*900)@rx(t*700));S.box((.24,.06,.24),(x,1.82,z),(30,16,12))
        else:S.box((.30,.14,.30),(xx,1.80,z),(150,104,76),ry(8*rnd(i)));S.box((.16,.10,.16),(xx,1.72,z),(180,132,100))
    k=min(1,t*6);[blob(S,(x+rnd(i)*.60*k,1.62-1.5*k*r.random(),z+(.10+rnd(i*3)*.60)*k-.6*t),.05+.09*r.random(),(G0,G1)[i%2]) for i in range(18) for r in[random.Random(i)]];drip(S,_at((x,1.60,z)),.25+1.2*t,.10)
    return C((x+.5*sg,-2.0,z+.1),(x+.1*sg,-1.7,z),(x*.6,1.8,z),None,44,40,10*sg,3*sg),SPOT
def s14a(S,t,u):return riv(S,t,1,2.0,0.)
def s14b(S,t,u):return riv(S,t+.02,-1,2.2,-.5)
def s14c(S,t,u):return riv(S,t+.02,1,1.9,.5)
def s14d(S,t,u):
    street19(S,t,sun=0);tank(S,(0,3.0,0),2.,5.,c=(98,54,32),leak=2.2,t=t+2,shake=6,bulge=1.4,sign=0);bloke(S,'run',(0,.3,0),0,eyes='wide',brow='worried',mouth='wob',sweat=3);return C((0,-2.2,1.7),(0,-1.8,1.9),(0,.5,1.88),None,46,41,-4,0),SHADE
def s15(S,t,u):
    street19(S,t,sun=0);v=t*1.05;ring(S,(0,4.6,0),1.8,4.9,c=(110,62,38),out=.10+2.0*v,t=t,n=11)
    H=4.6*(1-.45*min(1,t*.7))
    def dome(a,b):th=math.pi*(1+a);g=1-b;rr=1.60+(2.6*v*g**1.6)+.12*sn(a*19+t*7)+.10*sn(b*9-t*8);return(rr*cs(th)*1.05,4.6+rr*sn(th)*.95-.6*v,max(.03,H*(b**.8)*(1+.10*sn(a*14+t*5))))
    P=sheet(S,dome,26,13,-t*.7);edge(S,P[-1],.05);edge(S,P[0],.05)
    [blob(S,(rnd(i)*3.0*v+rnd(i*7)*.5,3-3.6*v*random.Random(i).random(),2.6+rnd(i*3)*2.0*v+2.4*v-2.0*v*v),.08+.16*random.Random(i*5).random(),a=30*rnd(i)) for i in range(34)]
    return C((.5,-4.8,1.1),(0,-5.1,1.7),(0,2,2.4),(0,2,2.5),60,62,-6,6),SUN
def s16(S,t,u):
    street19(S,t,sun=0);side(S,1.0,2.5,4);S.box((.12,.12,4.6),(1.15,.6,2.3),(236,228,210));[S.box((.34,.13,.07),(1.05,.56,.5+.7*i),(196,50,46)) for i in range(6)];card(S,(.98,.48,3.9),.80,.34,'25f',(250,240,214),lambda im,d:txt(im,'25 FT',.5,.52,int(im.width*.32)));wave(S,t*1.2,6.0-3.0*t,4.7,5.8,1.15,seed=3);[S.limb((rnd(i)*2.0,5-((t*9+i*1.3)%7),.4+3.2*random.Random(i).random()),(rnd(i)*2.0,6-((t*9+i*1.3)%7),.4+3.2*random.Random(i).random()),.03,(255,246,220),flag=2) for i in range(0)];return C((-.7,-3.4,.55),(.1,-3.6,1.3),(.1,2,2.0),(.1,2,2.35),60,57,8,-5),SUN
def s17(S,t,u):
    street19(S,t,sun=0);k=ea(t/1.6);x=-.9+1.5*k;R=rz(6)@ry(9*k+1.5*sn(t*11));firehouse(S,(x,2.6,.25*k),R)
    wave(S,t*1.2,1.75,1.05,8.,.55,deb=1,seed=6,foam=1);[blob(S,(x-1.75-.5*rnd(i)*v,1.4,.9+1.5*random.Random(i).random()*v*(2-v)),.08+.09*random.Random(i*3).random()) for i in range(12) for v in[(t*1.1+i/12)%1]]
    bloke(S,'fir',(x+1.0,2.3,2.98+.25*k),0,eyes='wide',brow='worried',mouth='yell',hl=(-.7,-.1,1.9+.1*sn(t*20)),hr=(.7,-.1,1.9-.1*sn(t*20)),root=R) if 0 else None
    w=S;bloke(S,'fir',(x+.95,1.35,2.22),0,eyes='wide',brow='worried',mouth='o' if int(t*7)%2 else 'yell',legs=False,hl=(-.5,-.3,1.5+.2*sn(t*18)),hr=(.5,-.3,1.5-.2*sn(t*18))) if 0 else None
    return C((.8,-4.3,1.2),(.1,-4.4,1.6),(-.2,2,1.6),(.2,2,1.7),56,56,-5,6),SUN
def s18(S,t,u):
    street19(S,t,sun=0,y=11);k=ea((t-.75)*2.2);el(S,3.6,2.9,bend=k);R=ry(-3-18*k)@rx(14*k);tram(S,(-.55+.5*min(t,.9),3.45,3.0-.75*k),R,.95)
    wave(S,t*1.2,2.6-.5*ea(t),1.0+1.5*ea(t*1.1),8.,.7,deb=1,seed=9)
    [S.box((.10,.04,.10+.2*(i%2)),(.6+rnd(i)*1.6,3.0,3.0+rnd(i*3)*.8),(255,230,120),ry(i*50+t*300),flag=3,lw=5) for i in range(int(9*(.85<t<1.4)))];return C((-.6,-4.2,1.0),(.1,-4.3,1.7),(0,2,2.4),(.1,2,2.4),58,56,7,-6),SUN
def goofloor(S,t,z=.55):floor(S,t,z,amp=.05)
def s19(S,t,u):
    street19(S,t,sky=(176,186,196),sun=0,goo=1);goofloor(S,t);p=.5+.5*sn(t*7);d=.10*p
    bloke(S,'run',(0,.55,-.62+.22*ea(t*.7)+.06*p),0,goo=2,eyes='open' if t<.8 else 'happy',brow='worried' if t<.8 else 'up',mouth='wob' if t<.8 else 'smile',hl=('w',(-.52,.45,1.35+d)),hr=('w',(.52,.45,1.35+d)))
    for w,q in(('sl1',-1),('sl2',1)):bloke(S,w,(q*(1.02+d*.5),.80,-.40),q*-22,eyes='open',gaze=(-q*.7,-.2),brow='angry',mouth='flat',lean=(-4,q*(6+8*p)),hl=('w',(q*.66,.42,1.33+d)),hr=('w',(q*.58,.40,1.42+d)))
    for i in range(3):bloke(S,('sl1','sl2','sl1')[i],(-1.4+1.3*i,3.6+.4*(i%2),-.3),0,eyes='open',brow='worried',mouth='flat',walk=t*.8+i*.3,amp=16)
    return C((.4,-3.6,2.0),(0,-3.0,1.85),(0,.8,1.35),(0,.8,1.45),56,53,-3,2),dict(DUSK,col=(.90,.84,.80))
def s20(S,t,u):
    street19(S,t,sky=(120,126,150),sun=0,goo=1);H=(('flat',(150,60,52)),('b',(60,56,64)),('brim',(236,214,164)),('flat',(92,84,100)),('b',(70,58,56)))
    for i in range(5):
        x=-1.0+.5*i;y=1.2+.35*(i%2);S.box((.06,.06,1.0),(x,y,.5),(150,104,68));k,c=H[i]
        if k=='flat':S.box((.42,.40,.11),(x,y,1.05),c,rz(12*rnd(i)),top=.82);S.box((.30,.14,.04),(x,y-.24,1.02),dk_(c,.8),rx(10))
        elif k=='b':S.box((.50,.46,.05),(x,y,1.02),c);S.box((.32,.30,.20),(x,y,1.13),c,top=.75)
        else:S.box((.54,.50,.05),(x,y,1.02),c);S.box((.32,.30,.14),(x,y,1.10),c);S.box((.34,.32,.05),(x,y,1.06),(150,60,76))
        for j in range(3):S.box((.10,.08,.10),(x-.12+.12*j,y-.32,.10+.04*(j%2)),(248,246,240) if (i+j)%2 else (226,120,120),ry(45));S.limb((x-.12+.12*j,y-.30,.08),(x,y-.2,.02),.02,(80,120,70))
        S.box((.09,.09,.16),(x+.22,y-.42,.08),(250,240,220));S.box((.05,.05,.08),(x+.22,y-.42,.21+.01*sn(t*13+i)),(255,214,110),flag=3)
    return C((0,-3.5,1.6),(0,-3.0,1.45),(0,1.3,.95),(0,1.3,.95),48,45,0,0,e=lambda x:x),DUSK
def s21(S,t,u):
    office(S,(150,130,104))
    for i,(w,x) in enumerate((('cop',-1.12),('lady',-.56),('fir',.0),('mur',.58),('gre',1.14))):bloke(S,w,(x,.95+.30*(i%2),0),-x*10,eyes='open',brow='angry',mouth=('yell','o','frown')[(i+int(t*6))%3] if t<.88 else 'flat',hr=(.36,-.50,1.85+.06*sn(t*16+i)) if t<.88 and i%2==0 else None,lean=(5,0))
    return C((0,-3.9,1.7),(0,-2.9,1.8),(0,1,1.65),(0,1,1.80),50,46,-2,2),ROOM
def s22(S,t,u):
    office(S,(126,150,132));desk(S,-.15);g=.8*sn(t*2.2);sh=t>1.45;r=bloke(S,'bos',(0,.60,0),0,eyes='open' if not (1.05<t<1.13) else 'closed',gaze=((-.9 if t<.7 else .9) if t<1.3 else 0,0),brow='worried' if not sh else 'up',mouth='flat' if t<.35 else ('o' if t<.9 else 'wob') if not sh else 'grin',sweat=3,hl=(-.40,-.62,1.18),hr=(.40,-.62,1.18) if not sh else (.38,-.50,1.95),goo=1)
    if sh:S.box((.07,.07,.24),r['R'][0]+A([0,-.02,.15]),SKIN('bos'))
    return C((0,-2.9,1.75),(0,-1.9,1.88),(0,.6,1.72),(0,.6,1.86),46,41,0,0,e=lambda x:x),SPOT
# ---------------- the takedown
def s23(S,t,u):
    office(S,(86,72,92));h=t>.88;S.box((.9,.7,.95),(.30,.75,.48),(150,150,164));S.box((1.05,.85,.10),(.30,.75,.98),(176,176,190));bomb(S,(.30,.75,1.42),1.0,t);bloke(S,'bos',(-.70,1.0,0),18,eyes='wide' if not h else 'open',gaze=(.8,-.2) if not h else (0,0),brow='up' if not h else 'worried',mouth='yell' if not h else 'wob',hr=('w',(-.18,.60,1.50)),hl=(-.40,-.40,1.75) if not h else None,sweat=2*h);card(S,(.62,2.25,3.12),1.0,1.15,'wnt',(236,220,180),lambda im,d:(txt(im,'WANTED',.5,.13,int(im.width*.22)),txt(im,'?',.5,.50,int(im.width*.62),(60,54,66)),txt(im,'SOMEBODY ELSE',.5,.90,int(im.width*.125),(180,50,46))),R=ry(3));return C((.6,-3.3,1.5),(0,-2.9,1.8),(-.1,1,1.6),(-.08,1,1.82),50,46,-6,3),SPOT
def bench(S):office(S,(112,74,54));S.box((3.2,.8,1.35),(0,.7,.68),(130,78,50));S.box((3.4,.95,.12),(0,.7,1.40),(160,100,64));[S.box((.7,.05,.8),(-1.05+1.05*i,.27,.66),(146,90,58)) for i in range(3)]
def s24(S,t,u):
    bench(S);n=min(3,1+int(t/.56));z=n==3;bloke(S,'jdg',(-.30,1.35,.45),4,eyes=('open','half','closed')[n-1],brow='flat',mouth=('flat','frown','o')[n-1],head=(0,16*(n==3),8*(n>1)),hl=(-.34,-.52,1.02),hr=(.34,-.52,1.02));h=.10*(4*n);[S.box((.56,.40,.09),(.92+.03*rnd(i),.62,1.50+.10*i),(246,240,224) if i%2 else (226,214,186),rz(8*rnd(i*3))) for i in range(4*n+2)]
    card(S,(.66,2.2,3.25),.92,.78,('yr',n),(250,244,226),lambda im,d:(d.rectangle([0,0,im.width,.26*im.height],fill=(190,56,50)),txt(im,'YEAR',.5,.40,int(im.width*.20)),txt(im,str(n),.5,.74,int(im.width*.42))));
    if z:[S.box((.16+.06*i,.04,.16+.06*i),(-.02+.18*i,.6,2.75+.24*i+.05*sn(t*6)),(250,250,246),front=img('zz',.2,.2,(250,250,246),lambda im,d:txt(im,'Z',.5,.52,int(im.width*.8)),7),flag=2) for i in range(3)]
    return C((-.5,-3.2,1.9),(0,-2.8,2.15),(0,1,2.05),(.02,1,2.25),50,47,4,-2),ROOM
def s25(S,t,u):
    office(S,(74,92,120));k=ea((t-.75)*4);f=sn(t*12)*k;bloke(S,'ins',(0,.75,0),0,eyes='open' if t<.85 else 'wide',gaze=(0,-.5) if t<.85 else (0,0),brow='flat' if t<.85 else 'up',mouth='flat' if t<.85 else 'o',hl=(-.52,-.55,1.42),hr=(.52,-.55,1.42))
    for i in range(7):x=-.54+.18*i;S.box((.19,.62,.03),(x,.16,1.50-.16*k*(1-((x)/.54)**2)+.05*f*sn(x*5)),STEEL,ry(-math.degrees(.55*k*x)))
    S.box((.06,.08,.62),(-.98,.2,1.52),(236,206,130));[S.box((.12,.09,.02),(-.96,.17,1.26+.09*i),INK) for i in range(6)]
    card(S,(0,2.25,3.42),1.75,.80,('thk',t>.85),(250,244,226),lambda im,d:(d.rectangle([.08*im.width,.20*im.height,.46*im.width,.42*im.height],fill=(120,128,140),outline=INK,width=8),txt(im,'NEEDED',.72,.31,int(im.width*.105)))+((d.rectangle([.08*im.width,.66*im.height,.46*im.width,.75*im.height],fill=(196,60,52),outline=INK,width=8),txt(im,'BUILT',.72,.71,int(im.width*.105),(190,50,46))) if t>.85 else ()));return C((.5,-3.1,1.9),(0,-2.7,2.0),(0,.9,1.88),(0,.9,1.92),53,50,-4,2),ROOM
def s26(S,t,u):
    office(S,(74,92,120));h=t>.88;S.box((.9,.7,.75),(.40,.75,.38),(150,150,164));S.box((1.05,.85,.10),(.40,.75,.78),(176,176,190));bloke(S,'cop',(-.62,.95,0),20,eyes='open' if not h else 'half',gaze=(.8,-.5) if not h else (0,0),brow='angry' if not h else 'flat',mouth='flat',hr=('w',(.05,.38,1.50)) if not h else (.55,-.28,1.50),hl=None if not h else (-.55,-.28,1.50))
    if not h:c=A([.32,.33,1.62+.04*sn(t*8)]);S.limb(c+A([-.27,.05,-.12]),c+A([-.12,0,-.05]),.05,(140,82,50));[S.box((.34,.04,.05),c+rz(0)@ry(a)@A([0,0,.17]),(60,56,66),ry(a)) for a in range(0,360,45)];S.box((.30,.02,.30),c+A([0,.01,0]),(196,226,236),flag=2,ink=False)
    S.box((.16,.05,.05),(.42,.62,.86),(150,140,130)) if 0 else None;[S.box((.03,.03,.03),(.1+.6*random.Random(i).random(),.4,.9+((t*.4+i*.2)%1.)),(230,226,214),flag=1,ink=False) for i in range(9)];card(S,(.40,2.25,2.65),1.15,.80,('bmb',h),(250,240,214),lambda im,d:(txt(im,'BOMB',.5,.30,int(im.width*.24)),txt(im,'0' if h else '?',.5,.72,int(im.width*.32),(190,50,46))));return C((.5,-3.2,1.5),(0,-2.8,1.75),(-.05,1,1.55),(-.05,1,1.80),49,46,-4,3),ROOM
def s27(S,t,u):
    bench(S);d=.82;k=ea((t-.60)*6) if t<d else 1;a=-70*(1-k);bloke(S,'jdg',(-.28,1.35,.45),0,eyes='open',brow='angry',mouth='flat' if t<d else 'yell',hl=(-.34,-.52,1.02),hr=mixp((.62,-.30,1.85),(.62,-.62,1.22),k));GR=rx(-30+125*k);gavel(S,A(mixp((.34,1.02,2.30),(.34,.70,1.67),k))+GR@A([0,0,.62]),GR,.9)
    if t>d:burst(S,(.34,-.05,1.50),(t-d)*1.8,.24,7,((255,250,220),(255,226,130),(255,250,220),(255,240,180)))
    if t>d:bloke(S,'bos',(.62,-.75,-.30),-14,eyes='wide',brow='worried',mouth='wob',sweat=3) if 0 else None;card(S,(-.02,2.25,3.45),2.0,.72,'glt',(196,50,46),lambda im,dd:txt(im,'YOUR FAULT',.5,.52,int(im.width*.185),(255,246,226)),R=ry(-4))
    return C((.5,-3.3,1.6),(.05,-2.7,2.15),(0,1,1.95),(.02,1,2.35),50,47,-5,3),ROOM
def s28(S,t,u):
    street19(S,t,sun=0,goo=1);goofloor(S,t,.25);a=.35*sn(t*4)
    for i,(w,x) in enumerate((('fir',-.55),('sl2',.62))):bloke(S,w,(x,.75+.3*i,.0),-x*26,eyes='open',gaze=(-x*.4,-.2),brow='angry',mouth='flat',lean=(-6,0),hl=('w',(x-.05-.25*x,.15+.3*i,1.25)),hr=('w',(x+.10-.25*x,.10+.3*i,1.38)))
    p=A([-.38,-.05,1.32]);S.limb(p+A([-.25,.8,-.5]),p,.15,(196,170,120));S.limb(p,p+A([.10,-.35,.02]),.11,(226,186,80))
    for i in range(30):v=((t*2.2+i/30)%1);r=random.Random(i);blob(S,p+A([.10+a*v+.22*rnd(i)*v,-.4-1.5*v,.05+.5*v-1.7*v*v]),.05+.09*v,[(150,205,236),(214,236,250),(110,176,216)][i%3])
    S.box((.30,.08,.46),(1.12,.15,1.0),(150,156,170),ry(10)) if 0 else None;return C((.6,-3.9,1.9),(.1,-3.5,1.7),(0,.6,1.35),(0,.6,1.5),51,48,-4,3),SUN
def s29(S,t,u):
    bg(S,(196,206,212),14);k=ea((t-.3)*1.5);k=round(k*6)/6;P0=((38,92,142),(52,116,164),(98,164,200),(226,242,248));cc=tuple(tuple(int(lp(a,b,k)) for a,b in zip(p,q)) for p,q in zip(P0,goo.GC));floor(S,t,.0,-9,9,-2.8,12,.09,cc,('har',k),20,18,.12);[S.box((1.0,.6,1.4+.8*(i%3)),(-4+1.1*i,12,.8),dk_((172,96,76),.9)) for i in range(8)];b=.06*sn(t*3);boat(S,(0,1.5,.10+b),ry(3*sn(t*2.4)),2.4);bloke(S,'mur',(.0,1.5,.12+b),0,eyes='open' if t<.88 else 'wide',gaze=(.3,-.9) if t<.88 else (0,0),brow='up',mouth='flat' if t<.88 else 'frown',hr=(.40,-.52,1.32),hl=(-.40,-.30,1.0));S.limb((.40,.98,1.40+b),(1.0,-.2,2.35+b),.045,(150,104,68));S.limb((1.0,-.2,2.35+b),(1.0,-.25,.35),.015,(240,236,226))
    if t>.88:blob(S,(1.0,-.27,.85),.15,sq=1.2);drip(S,_at((1.0,-.28,.75)),.22,.05)
    return C((-.5,-3.6,2.0),(.1,-3.2,1.7),(.1,1.2,1.35),(.15,1.2,1.5),52,48,5,-3),dict(SUN,col=(.94,.88,.80))
def s30(S,t,u):
    street19(S,t,sky=(250,206,140));el(S,8.0,3.4) if 0 else None;S.box((1.0,.16,1.1),(.78,1.35,.75),(150,156,170));card(S,(.78,1.25,.85),.80,.62,'plq',(120,104,72),lambda im,d:(txt(im,'1919',.5,.34,int(im.width*.30),(250,236,190)),txt(im,'STICKY',.5,.72,int(im.width*.20),(250,236,190))));n=.03*sn(t*12);h=t>.9;bloke(S,'gre',(-.40,.45,0),8,hat='',eyes='closed' if not h else 'wide',brow='up',mouth='smile' if not h else 'flat',head=(0,-12*(not h)+n*60,0),hl=(-.44,-.2,1.0),hr=(.44,-.2,1.0) if not h else (.10,-.46,1.78))
    for i in range(3):
        PR=[(.34+.30*i-.75*f*(.6+.2*i)+.10*sn(f*9-t*5+i*2),.55+1.7*f*(.9+.1*i),.045*sn(math.pi*f)+.002) for f in np.linspace(0,1,14)];strip(S,lambda v,i=i:A([v[0],.18-.1*i+v[1],v[2]]),[(a,b,c+.018) for a,b,c in PR],INK,2);strip(S,lambda v,i=i:A([v[0],.165-.1*i,v[2]]),PR,(206,140,74),2)
    return C((.5,-3.2,1.4),(-.05,-2.6,1.8),(0,.7,1.5),(-.1,.7,1.78),49,44,-4,2),dict(SUN,col=(1.08,.88,.62))
def s31(S,t,u):
    office(S,(126,150,132));desk(S,.05);sg=round(ea((t-.15)*1.3),1);h=t>.95
    def f(im,d):
        W,H=im.size;d.rectangle([.12*W,.12*H,.46*W,.62*H],outline=(240,246,255),width=10);[d.line([(.56*W,(.18+.12*i)*H),(.90*W,(.18+.12*i)*H)],fill=(200,220,246),width=8) for i in range(4)];d.line([(.12*W,.86*H),(.88*W,.86*H)],fill=(240,246,255),width=6)
        if sg>0:P=[(.14+.70*sg*i/16,.80+.05*sn(i*1.7)*(1-.02*i)) for i in range(17)];d.line([(x*W,y*H) for x,y in P],fill=(255,226,120),width=13,joint='curve')
    card(S,(0,-.28,1.60),1.10,.74,('sgn',sg),(52,92,150),f,R=rx(-28),edge=(60,100,156));bloke(S,'ins',(0,.70,0),0,eyes='open' if not h else 'happy',gaze=(.1,-.8) if not h else (0,0),brow='flat' if not h else 'up',mouth='flat' if not h else 'smile',hl=(-.52,-.70,1.22),hr=('w',(-.36+.74*sg,-.34,1.56)) if not h else (.42,-.50,1.95));S.box((.04,.04,.30),(-.36+.74*sg,-.44,1.60),(230,190,70),ry(22)@rx(18)) if not h else None;return C((-.5,-3.0,2.2),(0,-2.6,2.05),(0,.3,1.65),(0,.4,1.80),48,45,4,-2),ROOM
def s32(S,t,u):
    street19(S,t,sun=0);side(S,1.6);T=4*60/135.
    if t<T:
        wave(S,.5+t*.5,6.6-.6*t,4.4,5.,1.,seed=2);s=t>.95;bloke(S,'run',(0,.4,0),0,eyes='half' if not s else 'open',brow='flat' if not s else 'up',mouth='smirk' if not s else 'flat',hl=(-.60,-.22,1.45) if t<.95 else None,hr=(.60,-.22,1.45) if t<.95 else None,gaze=(0,0) if t<.95 else (.9,.2),head=(0,0,0) if t<.95 else (16,0,0))
    else:v=t-T;wave(S,t,4.0-1.15*v,4.6,5.,1.1,seed=2);runner(S,v+.1,.75-.75*v,mouth='yell')
    def cam_(u_,q):
        if q<T:return C((.3,-3.0,1.5),(0,-2.6,1.7),(0,.8,1.75),(0,.8,1.85),48,45,0,2)(q/T,q)
        return C((-.5,-3.5,.8),(.4,-4.0,1.1),(0,1,1.8),(0,1,1.8),54,54,6,-5)((q-T)/T,q)
    return cam_,SUN
