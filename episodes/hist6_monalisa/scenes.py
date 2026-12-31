"""The Mona Lisa heist : every shot. f(S,t,u) draws the scene at pose time t and returns camera(real u,real t) and light."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../kit/paper'))
from paris import *
MUS=dict(light=(-2.0,-3.6,4.8),col=(1.02,.90,.70),amb=(.44,.40,.40),ext=6.);DIM=dict(light=(-1.4,-3.6,4.2),col=(.84,.66,.50),amb=(.30,.28,.36),ext=5.);SUN=dict(light=(-2.2,-3.6,5.0),col=(1.02,.94,.78),amb=(.46,.46,.50),ext=8.);STAIR=dict(light=(-1.8,-3.6,4.4),col=(.90,.84,.70),amb=(.42,.41,.42),ext=5.);LAMP=dict(light=(-.6,-2.6,5.2),col=(1.10,.94,.66),amb=(.24,.23,.30),ext=4.);ROOM=dict(light=(-1.8,-3.6,4.2),col=(.98,.86,.68),amb=(.44,.40,.40))
def C(a,b,la,lb=None,f=44,f2=None,r=0,r2=None,e=ea):
    lb=la if lb is None else lb;f2=f if f2 is None else f2;r2=r if r2 is None else r2
    return lambda u,t:(mixp(a,b,e(u)),mixp(la,lb,e(u)),lp(f,f2,e(u)),lp(r,r2,e(u)))
def hop(t,a=.06,b=2.25):return a*abs(sn(math.pi*t*b))
def carry(S,x,y,t=0,walk=None,ex='wide',yaw=0,s=.86,z=0,fr=1,side=1,**k):
    """the thief with her under one arm"""
    b=0 if walk is None else .05*abs(sn(2*math.pi*walk));r=bloke(S,'vin',(x,y,z),yaw,walk=walk,hr=(side*.27,-.46,.98) if side>0 else k.pop('hr',None),hl=k.pop('hl',(-.50,-.10,.92)) if side>0 else (-.44,-.46,1.02),**k);mona(S,A([x,y,z])+rz(yaw)@A([side*.60,-.42,1.12+b]),s,rz(yaw)@ry(side*8+3*sn(t*9)),ex,fr);return r
# ---------------- hook
def h1(S,t,u):
    gallery(S,'gap',t=t);w=t*1.25;carry(S,-.30,.9-.75*t,t,w,'wide' if int(t*2.2)%2 else 'side',0,eyes='open',gaze=(.9*(1 if sn(t*5)>0 else -1),0),brow='worried',mouth='flat',amp=24,lean=(10,0),head=(18*sn(t*5),0,0));return C((.4,-3.5,1.0),(-.1,-3.3,1.45),(0,.8,1.45),(0,.6,1.45),52,49,-5,3),MUS
def h2(S,t,u):
    gallery(S,None,d=.8);e='wide' if t<.55 else 'side' if t<1.1 else 'flat';mona(S,(.16,-.30,1.42+hop(t,.05,2.25)),1.15,ry(5*sn(t*7)),e);r=bloke(S,'vin',(-.62,.30,0),10,eyes='open',gaze=(-.8,0),brow='worried',mouth='smirk',hl=(-.3,-.44,1.0),hr=('w',(.62,-.40,1.16)),head=(-14,0,0));S.box((.16,.10,.20),(.72,-.42,1.12),SPEC['vin']['sk']);return C((-.3,-2.8,1.3),(.12,-2.05,1.50),(0,.0,1.45),(.14,-.3,1.52),46,41,5,-3),MUS
def h3(S,t,u):
    gallery(S,'gap');rope(S,1.35,1.35);bloke(S,'gua',(-.62,1.55,0),6,eyes='sleep' if 0 else 'closed' if not 1.0<t<1.35 else 'half',brow='flat',mouth='o' if sn(t*4)>0 else 'flat',head=(0,14+4*sn(t*4),6),hl=(-.30,-.42,1.12),hr=(.24,-.42,1.12))
    for i in range(3):v=((t*.7+i/3)%1);S.box((.14+.10*v,.04,.14+.10*v),(-.42+.35*v,1.1,2.35+.8*v),(250,250,246),ry(14*sn(t*4+i)),front=img(('zz',i),.2,.2,(250,250,246),lambda im,d:txt(im,'Z',.5,.52,int(im.width*.8)),7),flag=2)
    return C((.5,-3.0,1.7),(.10,-2.2,1.85),(.0,1.8,1.75),(.05,2.2,1.95),50,45,-3,2),MUS
# ---------------- the job
def s1(S,t,u):
    louvre(S,t);k=bk((t-.80)*4);S.box((.12,.12,1.5),(.62,1.6,.75),(120,84,56));card(S,(.62,1.5,1.55),1.15,.62,('cls',t>.8),(250,240,214),lambda im,d:(txt(im,'LOUVRE',.5,.32,int(im.width*.20)),txt(im,'CLOSED' if t>.8 else 'MONDAY',.5,.72,int(im.width*.20),(190,50,46))),R=ry(4*sn(t*3)));bloke(S,'gu2',(-.62,1.9,0),8,eyes='closed',brow='flat',mouth='flat',hl=(-.34,-.40,1.15),hr=(.34,-.40,1.15));[S.box((.20,.10,.12),(-1.8+1.1*i+.4*t,3.0,.10+.04*abs(sn(t*9+i))),(150,150,164),top=.6) for i in range(4)];return C((.8,-4.2,1.0),(.1,-4.0,1.6),(0,3,2.6),(0,3,2.0),54,51,-4,2),SUN
def s2(S,t,u):
    gallery(S,None);bloke(S,'gu2',(.92,1.75,0),-24,eyes='open' if t<.9 else 'closed',gaze=(-.8,0),brow='flat',mouth='flat',hr=(.30,-.34,2.22) if t>.82 else None);w=t*1.3;r=bloke(S,'vin',(-.30,1.3-.75*t,0),4,walk=w,amp=26,eyes='happy' if t>.82 else 'open',gaze=(.7,0),brow='up',mouth='smile' if t>.82 else 'flat',hr=(.30,-.30,1.92) if t>.82 else None,hl=(-.46,-.24,.92));b=A(r['L'][0]);bucket(S,b+A([0,-.05,-.62]),1.05,0);S.limb(b+A([-.10,-.10,-.5]),b+A([-.24,.10,1.35]),.05,(176,126,80));[S.box((.07,.10,.30),b+A([-.36+.06*i,.10,1.50]),(236,230,214)) for i in range(5)];return C((.6,-3.6,1.1),(.1,-3.3,1.5),(0,1,1.5),(0,.9,1.5),50,46,-3,3),MUS
def s3(S,t,u):
    office(S,(104,120,110));S.box((2.6,.9,.09),(0,.15,.95),(150,104,68));k=ea((t-.75)*4);mona(S,(.30,.05,1.72),1.05,None,'side' if t<.8 else 'flat');z=lp(.6,0,ea(t*1.8));S.box((.80,.03,1.12),(.30+z,-.16,1.72),(206,232,240),flag=2,ink=True,jit=0) if t<.62 else None
    if t>=.62:mona(S,(.30,.05,1.72),1.05,None,'side' if t<.8 else 'flat',1,1)
    bloke(S,'vin',(-.62,.55,0),16,eyes='open' if t<.8 else 'happy',gaze=(.8,.1),brow='flat' if t<.8 else 'up',mouth='flat' if t<.8 else 'grin',hr=('w',(-.20,-.10,1.62+.03*sn(t*26))),hl=(-.36,-.44,1.72) if t>.8 else (-.32,-.46,1.2));S.limb((-.16,-.16,1.65),(-.06,-.18,1.70),.04,(196,70,60));return C((-.5,-3.2,1.5),(.02,-2.7,1.78),(0,.4,1.6),(.05,.4,1.70),49,45,4,-2),ROOM
def s4(S,t,u):
    gallery(S,None,d=.7);v=max(0,t-.35);e='wide' if t>.35 else 'side';p=A([.30,.30,1.75]);mona(S,p,1.1,None,e,1 if t<.35 else 0)
    if v>0:
        for i,(dx,dz,w,h) in enumerate(((-.48,0,.14,1.45),(.48,0,.14,1.45),(0,.66,1.05,.14),(0,-.66,1.05,.14))):g=v*2.0;S.box((w,.14,h),p+A([dx*(1+g*1.1),-.1-.3*g,dz*(1+g*.8)-.5*g*g]),GOLD,ry((i*2-3)*70*v))
        for i in range(7):r=random.Random(i);S.box((.10+.10*r.random(),.02,.10+.10*r.random()),p+A([rnd(i)*(.4+1.0*v),-.3-.5*v,rnd(i*3)*(.5+.6*v)-1.0*v*v]),(214,236,244),ry(i*50+t*300),flag=2)
        [S.box((.05,.12,.05),p+A([rnd(i*7)*1.0*v,-.4*v,.6+.8*v-2.6*v*v]),(180,184,194),ry(i*60+t*500)) for i in range(5)]
    bloke(S,'vin',(-.66,.62,0),16,eyes='open',gaze=(.8,0),brow='sly',mouth='smirk' if t<.9 else 'grin',hr=('w',(-.12,.10,1.70+.10*sn(t*24)*(t<.4))),hl=(-.40,-.40,1.35));return C((.6,-3.1,1.4),(.02,-2.7,1.75),(0,.4,1.6),(.02,.4,1.70),50,46,-5,2),DIM
def s5(S,t,u):
    exitdoor(S);h=t>.88;sh=.03*sn(t*50)*(.35<t<.85);carry(S,-.36,.85,t,None,'side' if not h else 'flat',0,.80,side=-1,eyes='open' if not h else 'wide',gaze=(.8,.0) if not h else (0,0),brow='flat' if not h else 'worried',mouth='flat' if not h else 'wob',hr=('w',(.62+sh,1.58,1.42)) if not h else (.42,-.40,1.10),sweat=2*h);[S.box((.05,.04,.22),(.72+.24*cs(a),1.5,1.40+.24*sn(a)),(255,230,140),ry(90-math.degrees(a)),flag=2,lw=5) for a in np.arange(0,6.2,1.05)] if .35<t<.85 else None;return C((.3,-3.7,1.3),(-.18,-3.4,1.65),(-.16,1,1.65),(-.18,1,1.65),51,48,-4,2),STAIR
def s6(S,t,u):
    exitdoor(S,0,0);h=t>.88;r=carry(S,-.30,.75,t,None,'flat' if not h else 'sleep',0,.80,side=-1,eyes='open',gaze=(.5,-.4) if not h else (0,0),brow='up' if not h else 'worried',mouth='o' if not h else 'frown',hr=(.52,-.46,1.42),sweat=2);p=r['R'][0]+A([0,-.06,.14]);S.box((.15,.15,.15),p,(232,190,80),rz(45));S.box((.07,.07,.10),p+A([0,0,-.10]),(176,140,60));return C((-.5,-3.4,1.5),(-.16,-3.0,1.75),(-.14,.9,1.65),(-.16,.9,1.70),50,46,4,-2),STAIR
def s7(S,t,u):
    exitdoor(S,0,0);h=t>.86;x=lp(2.0,.70,ea(t*1.4));bloke(S,'plu',(x,1.0,0),-20,walk=t*1.6 if t<.75 else None,eyes='happy' if h else 'open',gaze=(-.8,0),brow='up',mouth='grin' if h else 'smile',hr=(.40,-.42,1.95+.05*sn(t*16)) if h else (.40,-.34,1.25),hl=(-.40,-.3,1.05));S.limb((x+.30,.58,1.22),(x+.30,.52,1.75),.08,(150,156,170)) if not h else None
    bloke(S,'vin',(-.52,.72,0),10,eyes='wide',gaze=(.8,.1),brow='worried',mouth='wob' if h else 'o',sweat=3,hl=(-.30,.36,1.10),hr=(.30,.36,1.10));mona(S,(.06,1.35,1.78+.03*sn(t*20)),.74,ry(6),'wide');return C((-.3,-3.4,1.5),(.02,-3.0,1.75),(.05,1,1.6),(.05,1,1.68),51,47,3,-3),STAIR
def s8(S,t,u):
    k=ea((t-.55)*3);exitdoor(S,k,0,1);bloke(S,'plu',(.86,1.1,0),-14,eyes='happy',brow='up',mouth='grin',hr=(.34,-.30,2.25+.03*sn(t*12)) if t>.85 else (.3,-.4,1.2),hl=('w',(.42,1.40,1.42)) if t<.85 else (-.55,-.30,1.45));w=t*1.35;carry(S,-.36,.7+.35*t,t,w if t>.85 else None,'smug',0,.80,side=-1,eyes='wide' if t<.85 else 'happy',gaze=(.8,.1),brow='up',mouth='o' if t<.85 else 'grin',hr=(.38,-.36,1.95+.06*sn(t*20)) if t>.85 else (.34,-.3,1.05),sweat=2*(t<.85));return C((.3,-3.9,1.4),(-.06,-3.5,1.7),(-.04,1,1.65),(-.04,1,1.68),51,48,-4,2),dict(STAIR,col=(.90+.25*k,.84+.16*k,.70))
def clock(S,p,t,s=1.):
    x,y,z=p;[S.box((.92*s,.10,.38*s),p,(92,62,46),ry(a)) for a in(0,45,90,135)];[S.box((.78*s,.12,.32*s),p,(250,244,226),ry(a),ink=False) for a in(0,45,90,135)];[S.box((.03*s,.13,.09*s),A(p)+A([.34*s*sn(a),0,.34*s*cs(a)]),INK,ry(math.degrees(a)),ink=False) for a in np.arange(0,6.2,math.pi/6)]
    for a,l,w in((t*1500,.32,.035),(t*125,.22,.05)):R=ry(a);S.box((w*s,.14,l*s),A(p)+R@A([0,-.02,l*s/2]),INK,R,ink=False)
def s9(S,t,u):
    n=.5+.5*cs(t*7.1);gallery(S,'gap',d=.55+.45*n);clock(S,(.02,2.35,3.35),t,.95);bloke(S,'gua',(-.74,1.7,0),8,eyes='closed',brow='flat',mouth='o' if sn(t*6)>0 else 'flat',head=(0,14,7+4*sn(t*3)),hl=(-.3,-.42,1.1),hr=(.24,-.42,1.1));bloke(S,'gu2',(.78,1.7,0),-8,eyes='half' if t<.9 else 'closed',brow='flat',mouth='flat' if t<.9 else 'o',head=(0,8,-6));return C((0,-3.4,1.6),(0,-3.0,1.95),(0,1.6,1.9),(0,1.8,2.15),52,49,2,-2),dict(MUS,col=tuple(lp(a,b,n) for a,b in zip((.42,.48,.80),(1.02,.90,.70))),amb=tuple(lp(a,b,n) for a,b in zip((.28,.30,.44),(.44,.40,.40))))
def s10(S,t,u):
    gallery(S,'gap');h=t>.86
    def f(im,d):W,H=im.size;d.ellipse([.34*W,.16*H,.66*W,.50*H],outline=INK,width=12);d.line([(.5*W,.5*H),(.5*W,.86*H)],fill=INK,width=12);[d.line([(.5*W,.62*H),(q*W,.76*H)],fill=INK,width=12) for q in(.24,.76)];[d.ellipse([q*W-8,.30*H-8,q*W+8,.30*H+8],fill=INK) for q in(.44,.56)];d.arc([.42*W,.32*H,.58*W,.44*H],20,160,fill=INK,width=8);txt(im,'?',.82,.20,int(W*.26),(196,60,52)) if h else None
    easel(S,(.62,.55,1.35),('ske',h),f,.78,.98);bloke(S,'art',(-.46,.75,0),10,eyes='open' if not h else 'wide',gaze=(.7,-.1) if not h else (0,0),brow='flat' if not h else 'up',mouth='flat' if not h else 'o',hr=('w',(.22,.35,1.45+.05*sn(t*12))) if not h else (.34,-.10,2.05),hl=(-.40,-.42,1.15),head=(0,0,0 if not h else -8));S.box((.34,.24,.05),(-.86,.28,1.18),(196,140,90),rz(20));[S.box((.08,.08,.04),(-.94+.08*i,.24+.05*(i%2),1.22),c) for i,c in enumerate(((200,70,60),(70,130,180),(230,180,60)))]
    S.limb((.22,.28,1.45+.05*sn(t*12)),(.36,.32,1.56+.05*sn(t*12)),.03,(170,120,80)) if not h else None;return C((-.4,-3.1,1.6),(0,-2.7,1.8),(.02,1,1.75),(.04,1,1.85),50,46,4,-2),MUS
def bubble(S,p,w,h,key,fn,c=(252,250,244)):
    x,y,z=p;card(S,p,w,h,key,c,fn,flag=2);[S.box((s,.04,s),(x+dx,y-.02,z-h/2-dz),c,rz(0)@ry(45),flag=2) for s,dx,dz in((.16,-.10,.14),(.10,-.20,.32))]
def s11(S,t,u):
    gallery(S,'gap',d=.85);h=t>.80
    for w,x,yw in(('gua',-.60,10),('gu2',.60,-10)):bloke(S,w,(x,.8,0),yw,eyes='half' if not h else 'closed',brow='up',mouth='flat' if not h else 'smile',hl=(-.62,-.22,1.45+.04*sn(t*8)) if not h else (-.36,-.4,1.1),hr=(.62,-.22,1.45-.04*sn(t*8)) if not h else (.36,-.4,1.1),head=(0,0,6*(1 if x<0 else -1)))
    k=bk((t-.80)*4)
    if h:S.box((1.55*k,.06,1.30*k),(.0,.75,3.02),(252,250,244),flag=2);mona(S,(.22*k,.62,3.02),.80*k,ry(-4),'happy' if int(t*8)%2 else 'smug',1);S.box((.30*k,.10,.22*k),(-.50*k,.60,2.95),(50,46,56),flag=2);S.box((.14*k,.12,.14*k),(-.42*k,.56,2.95),(170,190,206),flag=2);S.box((.22*k*(int(t*8)%2),.06,.22*k),(-.50*k,.55,3.20),(255,240,170),ry(t*200),flag=3)
    return C((.3,-3.3,1.5),(0,-3.2,2.0),(0,1,1.6),(0,1,2.02),49,51,-2,2),MUS
def s12(S,t,u):
    room(S,.9);S.box((1.9,.95,.08),(.0,.35,1.00),(150,104,68));S.box((1.6,.7,.95),(0,.4,.5),(110,74,52));S.box((.07,.07,.30),(.0,.35,1.20),(248,242,224));S.box((.06,.05,.10),(.0,.35,1.41+.01*sn(t*20)),(255,214,110),flag=3)
    [S.box((.42,.42,.04),(x,.15,1.06),(246,242,232)) for x in(-.52,.52)];[S.limb((x-.16+.05*i,.10+.03*(i%2),1.10),(x+.10-.04*i,.18,1.12+.03*i),.03,(240,206,110)) for x in(-.52,.52) for i in range(6)];mona(S,(.56,.72,1.72),.95,rz(-10)@ry(3*sn(t*3)),'flat' if t<.9 else 'side');c=int(t*8)%2;bloke(S,'vin',(-.55,.90,.10),12,eyes='happy',gaze=(.8,0),brow='up',mouth='o' if c and t<.9 else 'grin',hr=(.14,-.44,1.50+.06*c) if t<.9 else (.42,-.50,1.75),hl=(-.30,-.5,1.12));return C((-.4,-3.0,1.9),(.02,-2.6,1.95),(0,.6,1.55),(.02,.6,1.68),49,45,4,-3),dict(DIM,amb=(.36,.33,.38))
def news(S,t,head,c,sg,sub):
    bgc=c;S.box((14,.1,14),(0,3.0,2),bgc,ink=False,jit=0,flag=1);[S.box((.8,.04,9),A([0,2.9,1.7])+ry(i*36+t*90*sg)@A([0,0,4.5]),dk_(bgc,1.22),ry(i*36+t*90*sg),ink=False,flag=1,top=2.2,jit=0) for i in range(10)];k=bk(t*8)
    def f(im,d):
        W,H=im.size;txt(im,sub,.5,.075,int(W*.085));d.line([(.05*W,.125*H),(.95*W,.125*H)],fill=INK,width=9);txt(im,head,.5,.235,int(W*(.95/max(6,len(head)))*1.75),(180,40,38));d.rectangle([.10*W,.36*H,.55*W,.86*H],fill=(196,186,160),outline=INK,width=9);[d.ellipse([x*W-9,y*H-9,x*W+9,y*H+9],fill=INK) for x in(.20,.45) for y in(.44,.78)];txt(im,'?',.325,.61,int(W*.24));[d.line([(.61*W,(.39+.055*i)*H),((.93-.08*(i%3==2))*W,(.39+.055*i)*H)],fill=(110,104,98),width=9) for i in range(9)]
    card(S,(0,.6,1.85),1.55*(.3+.7*k),2.05*(.3+.7*k),('news',head,sub),(246,238,216),f,R=ry(sg*(6+(1-k)*220)),px=700);return C((.3*sg,-3.0,1.8),(.08*sg,-2.7,1.85),(0,.6,1.72),None,46,43,-5*sg,-1*sg),LAMP
def s13a(S,t,u):return news(S,t,'GONE',(110,60,50),1,'PARIS')
def s13b(S,t,u):return news(S,t,'VOLEE!',(50,74,110),-1,'LE JOURNAL')
def s13c(S,t,u):return news(S,t,'RUBATA!',(60,96,70),1,'ROMA')
def s13d(S,t,u):return news(S,t,'STOLEN!',(130,48,48),-1,'NEW YORK')
def s14(S,t,u):
    louvre(S,t);h=t>.86;k=ea((t-.80)*5)
    for w,x in(('lady',-.78),('run',.0),('dea',.80)):bloke(S,w,(x,1.0,0),-x*8,eyes='wide',brow='worried',mouth='o',gaze=(0,.5*h),hat='',hl=(-.50,-.20,2.25+.03*sn(t*12)),hr=(.50,-.20,2.25-.03*sn(t*12)))
    for x,c in((-.78,(236,214,164)),(0,(120,96,76)),(.80,(60,56,64))):z=2.52+.55*k+.05*sn(t*9+x);S.box((.70,.62,.05),(x,1.0,z),c);S.box((.46,.42,.22),(x,1.0,z+.12),c,top=.82)
    bloke(S,'gu2',(-.40,.05,-.10),-8,eyes='open',gaze=(0,.8),brow='angry',mouth='flat',hr=(.36,-.10,2.30) if h else (.30,-.42,1.3),hl=(-.36,-.4,1.2)) if 0 else None
    p=A([.36+.30*sn(t*4),-.25,1.45+.35*cs(t*3)]);[S.box((.26,.05,.05),p+ry(a)@A([0,0,.30]),(60,56,66),ry(a)) for a in range(0,360,45)];S.limb(p+A([.22,0,-.22]),p+A([.55,-.05,-.62]),.09,(140,82,50));return C((-.4,-3.7,1.5),(.0,-3.3,1.75),(0,1,1.75),(0,1,1.85),51,48,4,-3),SUN
def s15(S,t,u):
    S.box((9,.1,6),(0,2.4,3),(70,78,96),ink=False,jit=0);S.box((9,8,.06),(0,-1,-.03),(70,64,66),ink=False,jit=0);S.box((.02,.02,1.4),(0,.2,4.3),INK);S.box((.7,.7,.26),(0,.2,3.45),(60,110,90),top=.3,flag=1);h=t>.86;bloke(S,'pic',(-.12,.75,0),0,eyes='wide',gaze=(.6*sn(t*6),0) if not h else (0,0),brow='up' if h else 'worried',mouth='flat' if not h else 'smile',sweat=2*(not h),hl=(-.30,-.46,1.10),hr=(.30,-.46,1.10) if not h else ('w',(.38,.25,1.60)))
    if not h:[bloke(S,w,(x,1.45,.05),yw,eyes='open',gaze=(-.8*(1 if x>0 else -1),-.2),brow='angry',mouth='flat',lean=(8,0)) for w,x,yw in(('det',-.98,24),('gu2',.92,-24))]
    else:
        def f(im,d):
            W,H=im.size;Q=lambda P,c:(d.polygon([(x*W,y*H) for x,y in P],fill=c),d.line([(x*W,y*H) for x,y in P+[P[0]]],fill=INK,width=9));Q([(.2,.95),(.3,.6),(.75,.62),(.85,.95)],(60,90,80));Q([(.25,.20),(.55,.08),(.52,.62),(.30,.58)],(240,190,130));Q([(.55,.08),(.80,.26),(.74,.55),(.52,.62)],(220,140,90));Q([(.18,.18),(.5,.02),(.30,.40)],(60,40,34));d.ellipse([.30*W,.24*H,.48*W,.34*H],fill=(250,250,240),outline=INK,width=8);d.ellipse([.60*W,.36*H,.70*W,.50*H],fill=(250,250,240),outline=INK,width=8);[d.ellipse([a*W-9,b*H-9,a*W+9,b*H+9],fill=INK) for a,b in((.40,.29),(.65,.43))];Q([(.52,.30),(.60,.46),(.50,.46)],(240,190,130));d.line([(.40*W,.54*H),(.60*W,.50*H),(.68*W,.56*H)],fill=(170,50,46),width=11)
        easel(S,(.66,.45,1.55),'cub',f,.80,1.02);[bloke(S,w,(x,1.6,.05),yw,eyes='wide',brow='up',mouth='o') for w,x,yw in(('det',-1.02,20),)]
    return C((.4,-3.2,1.5),(.02,-2.8,1.75),(0,.8,1.65),(.05,.8,1.72),49,46,-4,2),LAMP
def s16(S,t,u):
    gallery(S,'gap');rope(S,1.75,1.25);L=(('lady',-1.02,.55),('run',-.34,.70),('dea',.36,.60),('art',1.02,.75),('mur',-.70,-.10),('gre',.02,.05),('ins',.72,-.05))
    for i,(w,x,y) in enumerate(L):bloke(S,w,(x,y,-.62+hop(t+i*.13,.05)),180+x*10,eyes='open',hr=(.40,-.35,2.0+.05*sn(t*14+i)) if i%3==1 and t>.85 else None)
    [S.box((.20,.05,.20),((-1)**i*(.50+.5*random.Random(i+int(t*7)).random()),.0,1.9+.4*random.Random(i*3+int(t*7)).random()),(255,244,190),ry(t*200),flag=3) for i in range(2) if int(t*7)%2];return C((-.6,-3.4,2.7),(0,-2.7,2.45),(0,1.5,1.65),(0,2,1.85),52,46,4,-2),MUS
def s17(S,t,u):
    S.box((9,.1,6),(0,2.4,3),(70,78,96),ink=False,jit=0);S.box((9,8,.06),(0,-1,-.03),(70,64,66),ink=False,jit=0);h=t>.88;S.box((1.9,.7,.08),(0,.0,.98),(120,84,60));S.box((.02,.02,1.4),(0,.2,4.3),INK);S.box((.7,.7,.26),(0,.2,3.5),(60,110,90),top=.3,flag=1);card(S,(-.66,2.3,3.0),1.0,.80,('int',h),(250,244,226),lambda im,d:(txt(im,'INTERVIEW',.5,.24,int(im.width*.17)),txt(im,'2' if h else '1',.5,.66,int(im.width*.42),(190,50,46))));bloke(S,'vin',(-.30,.62,.12),6,eyes='happy' if (t%.89)>.4 else 'open',gaze=(.6,0),brow='up',mouth='smile' if (t%.89)>.4 else 'o',hl=(-.62,-.26,1.30+.04*sn(t*9)),hr=(.62,-.26,1.30-.04*sn(t*9)),head=(0,0,7*sn(t*3)))
    bloke(S,'det',(.90,1.15,0),-22,eyes='half',gaze=(-.7,-.2),brow='flat',mouth='flat',hl=(-.14,-.42,1.38),hr=(.16,-.42,1.50+.03*sn(t*24)));S.box((.28,.05,.36),(.62,.62,1.48),(246,240,224),rz(-22)@rx(-20));return C((-.5,-3.1,1.7),(.02,-2.7,1.9),(0,.7,1.75),(.05,.7,1.90),50,47,4,-2),LAMP
def bedroom(S,t,op=0,ex='wide',peek=0,tx=.62,ty=.35):
    room(S,.85);S.box((1.5,1.1,.35),(-1.55,1.7,.35),(196,186,166));S.box((1.5,.3,.7),(-1.55,2.2,.5),(120,80,56));trunk(S,(tx,ty,0),op,.92)
    if peek>0:mona(S,(tx,ty+.10,.36+.52*peek),.88,rx(4),ex,0)
def s18(S,t,u):
    bedroom(S,t);h=t>.86;bloke(S,'det',(-.62+.10*sn(t*2),.95,0),lp(20,-10,ea((t-.7)*3)),eyes='open',gaze=(.9*sn(t*4.5),.1),brow='angry',mouth='flat',hr=(.36,-.46,1.62),hl=(-.34,-.4,1.1));p=A([-.24,.36,1.80]);[S.box((.13,.04,.045),p+ry(a)@A([0,0,.15]),(60,56,66),ry(a)) for a in range(0,360,45)];bloke(S,'vin',(.80,1.30,0),-14,eyes='wide',gaze=(-.8,0) if t<.9 else (-.2,-.9),brow='worried',mouth='wob',sweat=3,hl=(-.30,-.40,1.02),hr=(.30,-.40,1.02));return C((-.5,-3.4,1.7),(.02,-3.0,1.7),(.05,.9,1.45),(.08,.9,1.45),50,47,4,-2),ROOM
def s19(S,t,u):
    k=ea((t-1.28)*6);bedroom(S,t,40*k+2*sn(t*3)*k,'side' if t<1.9 else 'sidel',.50*k,.10,-.10);bloke(S,'det',(-.55,1.35,0),lp(0,-150,ea(t*1.1)) if t<1 else -160,eyes='open',gaze=(-.6,0),brow='flat',mouth='flat',hr=(.2,-.45,1.35),hl=(-.2,-.45,1.35))
    return lambda u_,q:(mixp((.1,-3.3,1.9),(.10,-2.35,1.25),ea((q-.45)/1.0)),mixp((-.2,1,1.75),(.10,-.1,.82),ea((q-.45)/1.0)),lp(48,42,ea((q-.45)/1.0)),0),dict(DIM,amb=(.36,.34,.40))
# ---------------- the payoff
def s20(S,t,u):
    h=t>.86;S.box((9,.1,6),(0,2.4,3),(66,56,62),ink=False,jit=0);S.box((9,8,.06),(0,-1,-.03),(60,46,42),ink=False,jit=0);trunk(S,(0,.6,.55),62,1.25);S.box((2.2,1.2,.55),(0,.65,.27),(84,60,48));mona(S,(0,.72,1.55),1.15,rx(5),'flat' if not h else 'sleep',0);card(S,(-.86,2.3,3.05),.80,.72,('yr6',h),(250,244,226),lambda im,d:(d.rectangle([0,0,im.width,.26*im.height],fill=(190,56,50)),txt(im,'1913' if h else '1912',.5,.62,int(im.width*.36))));[S.limb((.95+.5*i*.3,2.3,4.2),(1.5,2.3,3.0+.35*i),.012,(220,220,226),ink=False) for i in range(5)];[S.limb((1.0+.12*i,2.28,4.1-.25*i),(1.45,2.28,3.9-.25*i),.012,(220,220,226),ink=False) for i in range(4)];S.box((.10,.06,.10),(1.1,2.2,3.1+.10*sn(t*3)),(30,28,34));[S.box((.03,.03,.03),(-1+2*random.Random(i).random(),-.2,1.0+((t*.18+i*.13)%2)),(230,220,190),flag=3,ink=False) for i in range(16)];return C((.4,-2.9,2.2),(0,-2.3,1.95),(0,.7,1.72),(0,.7,1.80),49,43,-3,2),LAMP
def s21(S,t,u):
    bg(S,(250,206,150),16);S.box((60,.1,24),(0,16.02,30.9),(250,206,150),ink=False,jit=0,flag=1);S.box((40,30,.1),(0,8,-.05),(206,170,120),ink=False,jit=0)
    for i in range(8):h=1.8+.8*(i%3);S.box((1.3,.8,h),(-4.6+1.3*i,9+.3*(i%2),h/2),[(236,190,130),(220,160,104),(244,206,150)][i%3]);S.box((1.45,.95,.22),(-4.6+1.3*i,9+.3*(i%2),h+.05),(186,86,60),top=.7)
    S.box((2.2,1.6,2.8),(1.2,10,1.4),(240,226,200));[S.box((1.9,1.9*.4142,1.3),(1.2,10,3.4),(196,90,62),rz(45*i),top=.45,jit=0) for i in range(4)];S.box((.3,.3,.6),(1.2,10,4.3),(240,226,200),top=.4)
    h=t>.80;bloke(S,'vin',(-.30,.75,0),6,hat='fedora',eyes='open' if not h else 'happy',gaze=(.8*sn(t*6),0),brow='sly',mouth='smirk' if not h else 'grin',hr=(.40,-.52,1.30),hl=(-.42,-.46,1.10));mona(S,(.50,.12,1.45),.92,ry(3*sn(t*5)),'side' if not h else 'wide',0);k=bk((t-.80)*4)
    if h:card(S,(.60,-.08,1.36),.52*k,.32*k,'sale',(250,226,110),lambda im,d:txt(im,'SALE',.5,.52,int(im.width*.36),(190,40,40)),R=ry(-10+5*sn(t*6)))
    return C((.5,-3.5,1.4),(.02,-3.0,1.65),(0,1,1.6),(.05,1,1.68),50,46,-4,2),SUN
def s22(S,t,u):
    room(S,.9);S.box((2.4,1.0,.08),(0,.10,.98),(150,104,68));sg=round(ea((t-.72)*2.0),1)
    def f(im,d):
        W,H=im.size;txt(im,'DEAR ART DEALER,',.5,.12,int(W*.095));[d.line([(.12*W,(.23+.085*i)*H),((.88-.12*(i%2))*W,(.23+.085*i)*H)],fill=(120,114,110),width=9) for i in range(5)]
        if sg>0:
            q=Image.new('RGB',(W,H),(250,244,226));txt(q,'LEONARDO',.5,.78,int(W*.20),(44,60,150));im.paste(q.crop((0,int(.66*H),int(W*(.08+.84*sg)),int(.92*H))),(0,int(.66*H)))
        d.line([(.10*W,.90*H),(.90*W,.90*H)],fill=INK,width=7)
    card(S,(-.34,-.12,1.82),.98,.98,('ltr',sg),(250,244,226),f,R=rx(-8)@ry(-3));bloke(S,'vin',(.52,.55,.40),-14,eyes='open' if t<.9 else 'half',gaze=(-.8,-.3) if t<.9 else (0,0),brow='flat' if t<.9 else 'sly',mouth='flat' if t<.9 else 'smirk',hl=('w',(-.62+.72*sg,-.36,1.50)),hr=(.40,-.5,1.05));S.limb((-.66+.72*sg,-.36,1.50),(-.50+.72*sg,-.40,1.86),.035,(240,240,236));mona(S,(-.95,1.95,2.75),.62,ry(-5),'flat',0);return C((-.4,-3.1,2.1),(-.05,-2.85,2.0),(-.06,.4,1.70),(-.10,.4,1.75),50,48,3,-1),ROOM
def s23(S,t,u):
    office(S,(92,112,104));h=t>.86;junk(S,(-1.15,2.32,2.9),.8,.65,4);junk(S,(1.2,2.32,3.0),.7,.8,5);desk(S,.05);mona(S,(.72,.10,1.60),.88,rz(-8),'smug' if h else 'calm',0);bloke(S,'dea',(-.36,.70,0),8,eyes='open' if not h else 'half',gaze=(.8,.0),brow='flat' if not h else 'sly',mouth='flat' if not h else ('o' if int(t*9)%2 else 'flat'),hr=(.40,-.20,1.82) if h else (.30,-.46,1.2),hl=(-.30,-.5,1.12));phone(S,(-1.02,.05,1.06),1 if h else 0,not h,t)
    if h:handset(S,(.02,.42,1.98),ry(80))
    bloke(S,'vin',(1.20,1.30,0),-20,eyes='happy',brow='up',mouth='grin',gaze=(-.5,0)) if 0 else None;return C((.5,-3.1,1.6),(.0,-2.7,1.85),(0,.7,1.70),(0,.7,1.80),50,47,-4,2),ROOM
def thumb(im,d,cx,cy,r):
    W,H=im.size
    for i in range(6):a=r*(1-.16*i);d.arc([(cx-a*.72)*W,cy*H-a*W,(cx+a*.72)*W,cy*H+a*W],150+i*8,390-i*8,fill=(60,56,80),width=max(5,int(.014*W)));d.arc([(cx-a*.72)*W,cy*H-a*W,(cx+a*.72)*W,cy*H+a*W],40+i*6,130-i*4,fill=(60,56,80),width=max(5,int(.014*W)))
def s24(S,t,u):
    office(S,(74,86,110));h=t>.86;k=ea((t-.35)*3);card(S,(-.52,1.4,2.55),.92,1.20,'fp1',(250,244,226),lambda im,d:(txt(im,'HER GLASS',.5,.12,int(im.width*.16)),thumb(im,d,.5,.58,.30)),R=ry(-3));card(S,(lp(1.8,.52,k),1.4,2.55),.92,1.20,'fp2',(240,214,150),lambda im,d:(txt(im,'OUR FILES',.5,.12,int(im.width*.16)),thumb(im,d,.5,.58,.30)),R=ry(3))
    if h:S.box((1.5,.05,.42),(0,1.25,2.55),(200,48,44),ry(-8),front=img('mat',1.5,.42,(200,48,44),lambda im,d:txt(im,'MATCH',.5,.52,int(im.width*.22),(255,246,226))))
    bloke(S,'det',(.0,.55,-.42),0,eyes='open' if not h else 'closed',gaze=(.6*sn(t*6),.9),brow='flat' if not h else 'worried',mouth='flat' if not h else 'wob',hr=(.12,-.42,2.02) if h else None,sweat=2*h);return C((0,-3.4,1.8),(0,-3.0,2.0),(0,1,1.95),(0,1,2.0),50,46,-3,2),ROOM
def s25(S,t,u):
    bench(S) if 0 else office(S,(112,74,54));S.box((3.0,.8,1.0),(0,1.9,1.0),(130,78,50));bloke(S,'jdg',(.52,2.25,.80),0,eyes='half' if t<.9 else 'flat' if 0 else 'half',brow='flat' if t<.9 else 'up',mouth='flat',head=(0,0,6*(t>.9)),hl=(-.3,-.5,1.0),hr=(.3,-.5,1.0));h=t>.80;S.box((1.5,.5,.95),(-.10,.05,.48),(146,90,58));S.box((1.6,.6,.09),(-.10,.05,.98),(166,106,68));bloke(S,'vin',(-.10,.55,.32),0,hat='',eyes='open' if not h else 'closed',gaze=(.7,.2),brow='worried',mouth='o' if int(t*7)%2 and not h else 'flat' if not h else 'smile',hr=(.10,-.44,1.10),hl=(-.44,-.46,1.0) if not h else (-.62,-.30,1.6))
    if h:
        a=6*sn(t*8);R=ry(-14+a);p=A([-.74,.15,2.05]);S.limb(p+R@A([0,0,-.35]),p+R@A([0,0,.62]),.04,(190,150,90));[S.box((.22,.03,.44),p+R@A([.14+.22*i,-.02*sn(t*9+i),.36]),c,R) for i,c in enumerate(((60,140,84),(248,246,238),(206,60,56)))]
    return C((.4,-3.6,1.6),(-.08,-3.2,1.85),(0,1,1.75),(-.08,1,1.85),51,47,-4,2),ROOM
def s26(S,t,u):
    room(S,.9);h=t>.86;S.box((2.4,1.0,.08),(0,.10,.98),(150,104,68))
    def f(im,d):
        W,H=im.size;txt(im,'DEAR DAD,',.36,.13,int(W*.14));[d.line([(.12*W,(.27+.09*i)*H),((.88-.16*(i%2))*W,(.27+.09*i)*H)],fill=(120,114,110),width=9) for i in range(3)]
        if h:
            d.ellipse([.26*W,.54*H,.74*W,.95*H],fill=(222,180,90),outline=INK,width=11);d.polygon([(.40*W,.57*H),(.34*W,.47*H),(.66*W,.47*H),(.60*W,.57*H)],fill=(222,180,90));d.line([(.40*W,.57*H),(.34*W,.47*H),(.66*W,.47*H),(.60*W,.57*H)],fill=INK,width=10);txt(im,'$',.5,.76,int(W*.24),(90,60,30))
    card(S,(.34,-.12,1.82),.98,1.0,('dad',h),(250,244,226),f,R=rx(-8)@ry(3));bloke(S,'vin',(-.52,.55,.40),14,eyes='open' if not h else 'happy',gaze=(.8,-.3),brow='flat' if not h else 'up',mouth='flat' if not h else 'grin',hl=(-.40,-.5,1.05),hr=('w',(-.10,-.20,1.45)));cash(S,t-.8,16,(-1.3,1.3,-.1,1.4),4.0) if h else None;return C((.4,-3.1,2.1),(.05,-2.85,2.0),(.06,.4,1.70),(.10,.4,1.78),50,48,-3,1),ROOM
def s27(S,t,u):
    S.box((9,.1,6),(0,2.4,3),(96,100,110),ink=False,jit=0);[S.box((1.1,.05,.03),(-3+1.15*i+.5*(j%2),2.34,.5+.55*j),(74,78,88)) for i in range(7) for j in range(8)];S.box((9,8,.06),(0,-1,-.03),(80,80,88),ink=False,jit=0);h=t>.86;bloke(S,'vin',(0,.85,0),0,eyes='half' if not h else 'happy',brow='flat' if not h else 'up',mouth='flat' if not h else 'smile',hl=(-.33,-.62,1.34),hr=(.33,-.62,1.34));n=min(7,max(0,int((t-.80)/.085)+1)) if t>.80 else 0
    for i in range(n):S.box((.045,.04,.42),(-.92+.14*(i if i<5 else i+1.2),2.30,3.15),(250,246,236),ry(3*rnd(i)))
    if n>=5:S.limb((-1.00,2.27,3.02),(-.30,2.27,3.28),.045,(250,246,236))
    [S.box((.09,.09,4.2),(-1.4+.35*i,.10,2.0),(60,62,72)) for i in range(9)];[S.box((4,.12,.14),(0,.10,z),(60,62,72)) for z in(.45,2.72)];return C((-.5,-3.1,1.5),(0,-2.6,1.75),(0,.8,1.65),(-.05,.8,1.85),50,47,4,-2),ROOM
def s28(S,t,u):
    gallery(S,'mona','flat' if t<.9 else 'sidel');bloke(S,'gua',(1.10,1.9,0),-20,eyes='closed',brow='flat',mouth='flat',head=(0,12,0));w=t*1.2;x=1.5-1.6*t;bloke(S,'dea',(x,.75,0),-52,walk=w,amp=28,eyes='open',gaze=(-.4,0),brow='flat',mouth='o' if t>.6 else 'flat',hr=(.12,-.42,1.70) if t>.6 else None);S.box((.09,.07,.02),(-.7,1.0,.02),(200,190,170));return C((-.3,-3.3,1.6),(0,-2.7,1.85),(0,1.8,1.80),(0,2,1.95),50,46,3,-2),MUS
def crowdto(S,t,n=11,ph=0,y0=-.4):
    W=('lady','run','dea','art','mur','gre','ins','wrk','fir','plu','det')
    for i in range(n):x=-1.25+.62*(i%5)+.18*(i//5%2);y=y0+.62*(i//5);bloke(S,W[i%11],(x,y,-.66+hop(t+i*.17,.07)),180+x*8,eyes='open',hr=(.34,-.42,2.15+.05*sn(t*13+i)) if ph and i%2==0 else (.42,-.2,2.15+.08*sn(t*13+i)) if i%3==0 else None)
    return W
def s29(S,t,u):
    gallery(S,'mona','wide' if t<.9 else 'happy');crowdto(S,t,10,0,.10);[S.box((.26,.05,.26),((-1)**i*(.55+.5*random.Random(i+int(t*9)*5).random()),-.0,1.9+.5*random.Random(i*3+int(t*9)).random()),(255,246,196),ry(t*200+i*30),flag=3) for i in range(3)];return C((.5,-3.3,2.7),(0,-2.6,2.5),(0,1.6,1.75),(0,2.2,1.88),53,45,-4,2),MUS
def s30(S,t,u):
    gallery(S,'mona','smug' if t<1.0 else 'wink',c=(70,84,112));S.box((1.5,.04,1.8),(0,2.05,2.05),(200,226,240),flag=2,ink=True,jit=0) if 0 else None;crowdto(S,t,10,1,.10)
    for i in range(0,10,2):x=-1.25+.62*(i%5)+.18*(i//5%2);y=.10+.62*(i//5);S.box((.20,.03,.36),(x-.34,y+.44,1.62+hop(t+i*.17,.07)+.05*sn(t*13+i)),(30,30,38),front=None);S.box((.16,.02,.30),(x-.34,y+.415,1.62+hop(t+i*.17,.07)+.05*sn(t*13+i)),(170,214,240),flag=1)
    return C((-.5,-3.2,2.7),(0,-2.5,2.5),(0,1.6,1.75),(0,2.2,1.90),53,44,4,-2),MUS
def s31(S,t,u):
    gallery(S,'mona','side' if t<.45 else 'sidel' if t<.88 else 'calm');return C((.2,-1.3,1.95),(.0,.15,2.08),(0,2.4,2.02),(0,2.4,2.10),42,40,2,-1,e=lambda x:x),MUS
def s32(S,t,u):
    T=4*60/135.;v=t-T;lift=0 if v<.62 else (v-.62);gallery(S,'gap' if lift>0 else 'mona','wink' if .75<t<1.35 else 'calm' if t<T else 'wide',d=1. if t<T else .62)
    if lift>0:mona(S,(.25*lift,2.30-.9*lift,2.05+.30*lift),1.,ry(5*sn(t*22)),'happy' if lift>.5 else 'wide')
    if v>0:
        k=ea(v*2.6);o=A([.25*lift,-.9*lift,.30*lift])
        for q in(-1,1):p=A([q*lp(1.9,.55,k),2.12,1.75])+o;S.limb(p+A([q*1.6,-1.0,-.5]),p,.24,(246,242,230));S.box((.24,.20,.26),p,SPEC['vin']['sk'])
    def cam_(u_,q):
        if q<T:return C((0,-.9,2.0),(0,-.2,2.08),(0,2.4,2.05),(0,2.4,2.10),42,40,0,0)(q/T,q)
        return C((0,-1.6,1.9),(.2,-2.6,1.7),(0,2.4,2.05),(.1,1.6,1.9),46,50,-3,3)((q-T)/T,q)
    return cam_,MUS if t<T else dict(MUS,col=(.86,.74,.62),amb=(.36,.34,.40))
