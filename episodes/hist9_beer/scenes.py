"""Ten Cent Beer Night : every shot. f(S,t,u) draws the scene at pose time t and returns camera(real u,real t) and light"""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../kit/paper'))
from ballpark import *
BT=60/135.
FLD=dict(light=(-2.0,-4.0,5.6),col=(1.06,1.02,.90),amb=(.42,.44,.52),ext=8.);ROOM=dict(light=(-1.8,-3.6,4.2),col=(1.0,.88,.70),amb=(.42,.39,.42),ext=6.);BARL=dict(light=(-1.6,-3.8,4.8),col=(1.08,.98,.82),amb=(.44,.43,.48),ext=6.);DUG=dict(light=(-1.0,-3.6,4.4),col=(.80,.74,.66),amb=(.26,.27,.36),ext=5.)
def C(a,b,la,lb=None,f=44,f2=None,r=0,r2=None,e=ea):
    lb=la if lb is None else lb;f2=f if f2 is None else f2;r2=r if r2 is None else r2
    return lambda u,t:(mixp(a,b,e(u)),mixp(la,lb,e(u)),lp(f,f2,e(u)),lp(r,r2,e(u)))
SPEC['stk']=dict(SPEC['shl'],pc=SPEC['shl']['sk'],hair=(120,76,46),tache=(120,76,46),brow=((100,64,40),20))
def hop(t,a=.06,b=2.25):return a*abs(sn(math.pi*t*b))
def talk(t,s=8):return 'o' if int(t*s)%2 else 'flat'
def cups(S,t,step,P,s=1.,first=0):
    """cups land on the beat : one more every `step` beats"""
    for i,p in enumerate(P):slam(S,p,t-(i+first)*step*BT,s)
def ball(S,who,pos,yaw,t,i=0,h='r',u=(.25,-.1,1.),**k):
    """a player holding a bat ready"""
    a=.05*sn(t*9+i);r=bloke(S,who,pos,yaw,hr=(.34,-.52,1.34+a) if 'hr' not in k else k.pop('hr'),hl=(.10,-.56,1.20+a) if 'hl' not in k else k.pop('hl'),**k);bat(S,r['R'][0],rz(yaw)@A(u,float));return r
def ringcast(S,t,n=6):
    for i in range(n):
        a=i/n*6.28+.5;w=(AWAY+HOME)[i%6];x,y=.72*cs(a),1.5+.50*sn(a);ball(S,w,(x,y,0),math.degrees(math.atan2(cs(a),-sn(a)))if 0 else (-60*cs(a)*-1 if sn(a)<0 else 180-60*cs(a)),t,i,eyes='wide',gaze=(.6*sn(t*5+i),0),brow='worried',mouth='wob' if i%2 else 'flat',sweat=2)
# ---------------- hook
def h1(S,t,u):
    park(S,t,1.,10,1,1);L=(('hm1',-.56,1.0,18),('aw2',.50,.95,-16),('aw1',-1.16,1.7,34),('hm2',1.14,1.65,-32),('hm3',0.02,1.9,4))
    for i,(w,x,y,a) in enumerate(L):ball(S,w,(x,y,0),a,t,i,eyes='wide' if i%2 else 'open',gaze=(.7*sn(t*4+i),.0),brow='angry' if i%2 else 'worried',mouth='flat' if i%2 else 'wob',sweat=2)
    for i in range(5):v=(t*.9+i*.23)%1;bcup(S,(-1.6+.8*i+.6*v,2.2-3.0*v,2.5+1.2*v-2.2*v*v),.7,0,ry(300*v+i*50)@rx(200*v))
    return C((-.7,-4.0,1.0),(.5,-3.3,1.5),(0,1.2,1.65),(0,1.2,1.68),54,47,-5,3),FLD
def h2(S,t,u):
    park(S,t,1.,11,1,1);z=2.6-1.5*t;fans(S,t,(('shl',0,z),('hip',-.78,z+.7),('afr',.80,z+.6),('mul',-1.35,z+1.7),('tee',1.30,z+1.9),('win',.15,z+2.0),('dad',-.50,z+3.0),('gal',.72,z+3.1)),run=1)
    return C((.5,-3.4,1.1),(-.3,-3.7,1.45),(0,1.2,1.7),(0,.6,1.6),50,52,5,-5),FLD
def h3(S,t,u):
    park(S,t,1.,10,.8,1);ball(S,'hm3',(-.12,.9,0),8,t,eyes='wide',gaze=(.1,-.9) if t>.5 else (0,0),brow='worried',mouth='wob',sweat=3);x=lp(1.7,.36,ea(t*1.15));S.box((.24,.24,.40),(x,.15,.20),CUPW,ry(90+620*(1-ea(t*1.15))),front=img('bcup2',.29,.40,CUPW,lambda im,d:(d.rectangle([0,.30*im.height,im.width,.72*im.height],fill=CUPR,outline=INK,width=7),txt(im,'BEER',.5,.51,int(im.width*.34),CUPW)),7,700))
    return C((.2,-2.5,1.9),(.1,-2.9,1.35),(-.06,.8,1.85),(.05,.7,1.15),44,50,-3,4),FLD
def h4(S,t,u):
    park(S,t,1.,9,.72,1);rail(S,0,1.0);beersign(S,(0,.9,2.42),1.25,ry(3*sn(t*6)));[S.limb((q*.5,.95,1.1),(q*.5,.95,1.9),.07,(160,116,74)) for q in(-1,1)]
    for i,x in enumerate((-.52,.0,.52)):bcup(S,(x,-.10,1.05+.02*abs(sn(t*20+i))*(t<.3)),1.0)
    return C((-.5,-3.5,1.5),(.0,-2.75,1.85),(0,.4,1.7),(0,.4,1.82),50,45,-4,2),dict(FLD,col=(1.1,.98,.80))
# ---------------- 1. one cup at a time
def s1(S,t,u):
    park(S,t,.03,7,1,0,1,0);rail(S,-.3,1.0);slam(S,(.46,-.34,1.05),t,1.5);bloke(S,'dad',(-.42,.55,0),14,eyes='half',gaze=(.5,-.3) if t<.9 else (-.7*sn(t*3),.1),brow='flat',mouth='flat',hr=(.52,-.62,1.16) if t<.35 else (.30,-.55,1.10),hl=(-.30,-.56,1.10))
    return C((.9,-3.0,1.7),(.2,-4.1,2.3),(.1,.2,1.5),(0,1.6,1.9),44,54,4,-3),FLD
def s2(S,t,u):
    office(S,(150,120,92));desk(S,.35);h=t>.80;card(S,(-.95,2.3,2.5),1.0,.8,('graph',),PAPER,lambda im,d:(d.line([(.12*im.width,.2*im.height),(.4*im.width,.35*im.height),(.6*im.width,.62*im.height),(.9*im.width,.88*im.height)],fill=(200,50,46),width=22,joint='curve'),txt(im,'FANS',.72,.22,int(im.width*.15))))
    bloke(S,'bss',(0,1.15,.05),0,hat='',eyes='open' if h else 'half',gaze=(.5,-.6) if not h else (0,.3),brow='up' if h else 'flat',mouth='grin' if h else 'flat',hr=(.50,-.72,1.16) if not h else (.40,-.40,2.12),hl=(-.40,-.70,1.12));slam(S,(.48,.10,1.07),t,1.25)
    if h:k=bk((t-.80)*6);beersign(S,(-.62,.55,2.62),.62*k,ry(-7))
    return C((.5,-3.2,1.5),(-.1,-2.75,1.78),(.15,.6,1.45),(-.05,.7,1.82),46,48,-4,2),ROOM
def s3(S,t,u):
    park(S,t,.35,8,.66,0);rail(S,0,1.0);slam(S,(0,-.10,1.05),t,1.75);h=t>.80
    k=bk((t)*6);card(S,(-.02,.85,2.42),1.45*max(.01,k),.58*max(.01,k),('p10',),YEL,lambda im,d:txt(im,'10 CENTS',.5,.52,int(im.width*.22),(190,46,42)),R=ry(-3))
    if h:
        q=bk((t-.80)*6);card(S,(.56,-.20,1.62),.62*q,.34*q,('p65',),PAPER,lambda im,d:(txt(im,'65c',.5,.52,int(im.width*.34)),d.line([(.10*im.width,.85*im.height),(.90*im.width,.15*im.height)],fill=(206,58,50),width=24)),R=ry(8),flag=1)
    return C((-.6,-3.3,1.4),(.1,-2.9,1.75),(0,.2,1.72),(0,.3,1.84),47,47,-5,2),BARL
# ---------------- 2. every two beats, then every beat
GR=[(-.95,-.10),(.40,-.16),(-.30,-.12),(1.02,-.08),(-.62,.10),(.12,.10),(.72,.12),(-1.22,.12)]
def s4(S,t,u):
    park(S,t,lp(.1,1,ea(t*1.2)),11,1,1);k=ea(t*1.3);L=[(FANS[i%8],(-1.05+.7*(i%4))+(.35 if i//4%2 else 0),1.0+.85*(i//4)+2.6*(1-min(1,k*1.5-.08*i)) if k*1.5-.08*i<1 else 1.0+.85*(i//4)) for i in range(12)]
    fans(S,t,L,cup_=0);rail(S,-.4,1.0);cups(S,t,2,[(-.5,-.42,1.05),(.5,-.42,1.05)],1.35);return C((0,-3.2,2.0),(0,-4.1,2.7),(0,.9,1.6),(0,2.0,1.85),48,55,-3,2),FLD
def s5(S,t,u):
    park(S,t,1.,9,.8,.6);h=t>.80;r=bloke(S,'shl',(-.05,.75,hop(t,.05)),0,eyes='happy' if h else 'wide',gaze=(0,-.5),brow='up',mouth='grin',hl=(-.40,-.60,1.02),hr=(.40,-.60,1.02),head=(0,0,5*sn(t*7)))
    w=.03*sn(t*9);[bcup(S,(-.30+.30*(i%3)+w*(1+i//3),.02-.02*(i//3),1.02+.34*(i//3)*1.02),.76) for i in range(6)];S.box((1.0,.34,.05),(0,.04,1.0),(150,110,76))
    bloke(S,'mul',(-1.25,1.7,0),18,eyes='wide',gaze=(.7,0),brow='up',mouth='o');bloke(S,'gal',(1.22,1.75,0),-18,eyes='open',gaze=(-.7,0),brow='flat',mouth='flat');rail(S,-.9,.52);cups(S,t,2,[(-.80,-.92,.57),(.80,-.92,.57)],1.25);return C((.6,-3.7,1.3),(0,-3.1,1.75),(0,.4,1.5),(0,.4,1.68),50,47,5,-2),FLD
def s6(S,t,u):
    bg(S,(120,84,62),4);S.box((9,8,.06),(0,0,-.03),(96,84,80),ink=False,jit=0);S.box((6,.3,.5),(0,2.0,3.35),CUPR);txtcard(S,(0,1.8,3.35),2.2,.42,' ',CUPR,(250,246,236));[bcup(S,(-1.8+.42*i,1.9,1.3+.56*j),1.1) for i in range(10) for j in range(3)];[S.box((5,.4,.06),(0,1.9,1.27+.56*j),(160,110,70)) for j in range(3)]
    bloke(S,'ven',(-.10+.10*sn(t*6),.75,0),8*sn(t*6),eyes='wide',gaze=(.8*sn(t*9),-.3),brow='worried',mouth='wob' if t<.8 else 'yell',sweat=4,hl=(-.52,-.62,1.28+.16*sn(t*14.1)),hr=(.52,-.62,1.28-.16*sn(t*14.1)));rail(S,-.25,1.0);cups(S,t,1,[(-.95,-.3,1.05),(.95,-.3,1.05),(-.55,-.34,1.05),(.55,-.34,1.05)],1.2)
    [(S.limb((x,-2.0,.9),(x+.05*sn(t*9+i),-1.2,1.52+.10*sn(t*14+i)),.17,SPEC[w]['c']),S.box((.16,.16,.16),(x+.05*sn(t*9+i),-1.15,1.58+.10*sn(t*14+i)),SPEC[w]['sk']),S.box((.15,.02,.09),(x+.05*sn(t*9+i),-1.2,1.74+.10*sn(t*14+i)),(150,190,140))) for i,(x,w) in enumerate(((-.9,'hip'),(-.3,'mul'),(.34,'tee'),(.92,'afr')))]
    return C((-.5,-3.3,2.1),(.1,-3.0,1.85),(0,.4,1.55),(0,.5,1.72),50,47,-5,4),BARL
def s7(S,t,u):
    park(S,t,1.,13,.8,.5,1,0);beertruck(S,(.25,2.2,0),1.05,t);L=(('hip',-1.0,.55,14),('mul',-.10,.45,0),('afr',.85,.55,-14))
    for i,(w,x,y,a) in enumerate(L):
        r=bloke(S,w,(x,y,hop(t+i*.1,.04)),a,eyes='happy' if i==1 else 'wide',gaze=(0,.5),brow='up',mouth='grin' if i%2 else 'o',hr=(.30,-.30,2.02),hl=(-.30,-.5,1.1));bcup(S,r['R'][0]+A([0,0,.06]),.85,1)
    for i,x in enumerate((-.27,.46,1.2)):S.limb((x,1.28,1.86 if 0 else 1.9),(x,1.24,1.0),.07,(240,190,80))
    cups(S,t,1,[(-.75,-.5,.0),(.35,-.6,.0),(-.25,-.7,.0),(.85,-.5,.0)],1.5);return C((1.3,-3.9,1.6),(-.2,-3.6,1.5),(.1,1.0,1.35),(0,.9,1.45),52,50,4,-4),FLD
# ---------------- 3. twice a beat, then faster
def s8(S,t,u):
    park(S,t,1.,10,1,1);h=t>.80;x=lp(1.5,.34,ea(t*1.15));bloke(S,'ump',(-.36,.9,0),lp(0,-16,ea((t-.6)*4)) if 0 else 0,eyes='wide' if t>.5 else 'flat' and 'half',gaze=(.9,0) if t>.35 else (0,0),brow='up' if t>.5 else 'flat',mouth='wob' if h else 'flat',lean=(0,-9*ea((t-.7)*4)),sweat=3 if h else 0,hl=(-.5,-.4,1.5) if h else None,hr=(.1,-.6,1.5) if h else None)
    bloke(S,'gal',(x,.82,hop(t,.08,4.5)),lp(-60,-38,ea(t*1.2)),walk=t*2.25 if t<.85 else None,eyes='closed' if h else 'happy',brow='up',mouth='o' if h else 'grin',hl=('w',(x-.52,.42,1.62)) if h else (-.3,-.4,1.9),hr=('w',(x-.30,.40,1.45)) if h else (.3,-.4,1.9))
    if h:[S.box((.13,.04,.13),(.05+.22*i,.2,2.45+.5*((t*.9+i*.3)%1)),(226,70,110),ry(45),flag=2) for i in range(3)]
    rail(S,-1.0,.62);cups(S,t,.5,[(-1.0+.29*i,-1.02-.02*(i%2),.67) for i in range(8)],.85);return C((.7,-3.8,1.3),(.05,-3.1,1.7),(.1,.7,1.45),(-.02,.7,1.68),52,46,5,-3),FLD
def s9(S,t,u):
    park(S,t,1.,11,1,1);base(S,(-.62,1.0,.08),1.25);h=t>.80;k=ea(t*1.15);x=lp(2.6,.05,k)
    if not h:bloke(S,'stk',(x,1.0,hop(t,.07,4.5)),-62,walk=t*2.6,eyes='happy',mouth='yell',brow='up',hl=(-.4,-.3,2.0),hr=(.4,-.3,2.0));beersign(S,(x-.12,.44,.98),.56)
    else:
        R=ry(70);r=bloke(S,'stk',(-.62,.9,.18),14,root=R,eyes='happy',mouth='grin',brow='up',hl=(-.5,-.2,1.9),hr=(.5,-.2,1.9));beersign(S,(.28,.42,.50),.58,ry(14));puff(S,(-.75,.5,.05),t,7,.8,(206,150,100),-1.)
    for i,(w,q) in enumerate((('aw1',-1.45),('aw3',1.5))):bloke(S,w,(q,2.3,0),-q*8,eyes='wide',gaze=(-q*.5,-.2),brow='up',mouth='o')
    (rail(S,-1.2,.50),cups(S,t,.5,[(-1.0+.29*i,-1.22,.55) for i in range(4)],.8)) if not h else [slam(S,(-1.0+.55*i,-.6,.0),t-(4+i)*.5*BT,.9) for i in range(4)];return C((-.5,-4.2,1.5),(.35,-3.9,1.35),(.3,1.0,1.3),(.32,.9,.82),53,50,-4,3),FLD
def s10(S,t,u):
    park(S,t,1.,9,1,1);h=t>.80
    for i,(w,x,y) in enumerate((('dad',-.48,.9),('mul',.50,.85))):
        s=SPEC[w];hp=s['hip'];o=hop(t+.05*i,.05,9)
        if not h:bloke(S,w,(x,y,o),0,eyes='happy',brow='up',mouth='grin',hr=(.4,-.3,1.4+hp*.7),hl=(-.4,-.3,1.4+hp*.7))
        else:
            bloke(S,w,(x,y+.05,o),180,lean=(34,0),hl=(-.25,-.2,.62),hr=(.25,-.2,.62));q=s['B'][0];S.box((q*.98,.34,.42),(x,y-.30,hp-.02+o),(250,246,236),front=img(('bxr',i),q*.98,.42,(250,246,236),lambda im,d:[d.ellipse([(.08+.17*a_+.08*(b_%2))*im.width-20,(.18+.3*b_)*im.height-20,(.08+.17*a_+.08*(b_%2))*im.width+20,(.18+.3*b_)*im.height+20],fill=(206,58,80),outline=INK,width=6) for a_ in range(6) for b_ in range(3)],8,600),name=w+'.bx');S.box((q*.95,.3,.12),(x,y-.32,hp-.26+o),s['pc'])
    if h:[card(S,(-.02,1.9,2.55),1.9,.44,('bth',),PAPER,lambda im,d:txt(im,'LIKE FATHER LIKE SON',.5,.52,int(im.width*.098)),R=ry(-3),flag=1)]
    rail(S,-1.1,.44);cups(S,t,.25,[(-1.05+.14*i,-1.12-.10*(i%2),.49) for i in range(16)],.62);return C((.6,-3.9,1.7),(0,-3.2,1.35),(0,.7,1.35),(0,.6,1.20),50,46,4,-2),FLD
def s11(S,t,u):
    d=1. if t<.92 else .34;park(S,t,1.,9,d,1,1);fans(S,t,(('hip',-.95,1.3),('afr',.0,1.1),('tee',.92,1.35),('mul',-.48,2.1),('win',.5,2.2)),cup_=0)
    if t<.90:[flash(S,(-1.2+2.4*random.Random(i*3+int(t*9)).random(),.3+.6*random.Random(i).random(),.5+2.4*random.Random(i*7+int(t*9)).random()),.38+.3*random.Random(i+int(t*9)).random()) for i in range(6)]
    else:[S.box((.5+.2*i,.2,.4),(-1.2+.5*i,.2,.3+.5*(t-.9)+.3*(i%3)),(150,150,164),ry(i*40+t*20),flag=2) for i in range(6)]
    return C((-.6,-3.5,1.5),(.3,-3.0,1.7),(0,.9,1.6),(0,.9,1.72),50,46,-6,5),dict(FLD,col=(1.2,1.0,.76)) if t<.90 else dict(FLD,col=(.42,.44,.60),amb=(.20,.21,.30))
# ---------------- 4. the riff
def s12(S,t,u):
    h=t>.80;park(S,t,1.,9,1,2,sb=(5,5 if h else 4));fans(S,t,(('mul',-.95,.9),('shl',.02,.75),('afr',.95,.9),('hip',-.5,1.7),('dad',.55,1.7),('gal',-1.35,2.3),('win',1.35,2.3)),hp=.16)
    return C((-.4,-3.5,1.2),(.2,-4.6,1.5),(0,1.0,1.7),(.3,4,3.4),50,58,-5,3),FLD
def s13(S,t,u):
    park(S,t,1.,11,1,1);base(S,(0,.75,.08),1.2);h=t>.80;bloke(S,'hm2',(0,.95,hop(t,.05)),0,eyes='happy' if h else 'open',gaze=(-.8,0),brow='up' if h else 'angry',mouth='grin' if h else 'flat',hr=(.52,-.40,1.0) if not h else (.42,-.24,2.06),hl=(-.52,-.40,1.0) if not h else (-.42,-.24,2.06),lean=(10 if not h else 0,0))
    for i,(w,q) in enumerate((('aw1',-1.15),('aw2',1.15))):bloke(S,w,(q,1.9,0),-q*10,eyes='open',gaze=(-q*.6,0),brow='worried',mouth='flat' if i else 'wob',sweat=2)
    confetti(S,t) if h else None;return C((.5,-3.5,1.0),(0,-2.9,1.6),(0,.8,1.35),(0,.8,1.62),51,46,4,-2),FLD
def confetti(S,t,n=26,y=1.0,z=4.):[S.box((.09,.02,.09),(-1.6+3.2*random.Random(i).random(),y+.8*random.Random(i*5).random(),z-((random.Random(i*3).random()*3+t*1.2)%3.4)),((250,206,90),(226,70,90),(120,190,230),(250,246,236))[i%4],ry(i*40+t*300),flag=2) for i in range(n)]
def capo(S,p,R=None,s=1.):R=I3 if R is None else R;p=A(p,float);S.box((.57*s,.52*s,.22*s),p,CUPR,R,top=.82);S.box((.44*s,.28*s,.045*s),p+R@A([0,-.38*s,-.09*s]),dk_(CUPR,.82),R)
def s14(S,t,u):
    park(S,t,1.,9,1,1);h=t>.80;k=ea((t-.72)*4);bloke(S,'aw1',(.18,.80,0),-6,hat='none' if k>.15 else None,eyes='half' if t<.9 else 'wide',gaze=(.5,0) if t<.8 else (-.9,.5),brow='flat' if t<.9 else 'up',mouth='flat' if t<.95 else 'o',hr=(.30,-.5,1.05),hl=(-.30,-.5,1.05));x=lp(-1.5,-.62,ea(t*1.4));bloke(S,'hip',(x,1.28,hop(t,.05,4.5) if t<.7 else 0),30,eyes='open' if not h else 'happy',gaze=(.8,.2),brow='sly',mouth='smirk' if not h else 'grin',hr=('w',(lp(x+.35,.08,ea((t-.45)*3.4)),.72,lp(1.5,2.52,ea((t-.45)*3.4))+.30*k)),hl=(-.3,-.4,1.2))
    if k>.15:capo(S,(.10,.66,2.58+.30*k),ry(-14))
    return C((-.5,-3.3,1.6),(.0,-2.6,1.9),(-.15,.8,1.6),(0,.8,1.90),48,44,-4,3),FLD
def s15(S,t,u):
    h=t>.80
    if not h:
        park(S,t,1.,10,1,1);a=-84*ea((t-.10)*3.0);bloke(S,'aw1',(1.05,.85,.14*ea(t*3)),0,hat='none',root=ry(a),eyes='wide' if t<.45 else 'x',mouth='yell' if t<.45 else 'o',brow='up',hl=(-.55,-.3,1.9),hr=(.55,-.3,1.9));bloke(S,'hip',(-.15+.9*t,2.1,hop(t,.06,4.5)),24,walk=t*2.2,eyes='happy',mouth='grin',brow='up',hl=(-.3,-.3,2.1));puff(S,(.3,.4,.0),max(0,t-.38),6,.55,(206,150,100),-1.) if t>.38 else None
        return C((.2,-3.9,1.5),(-.1,-3.9,1.3),(0,.9,1.35),(-.1,.9,.95),53,52,4,-4),FLD
    S.box((9,.1,6),(0,2.2,3),(70,92,80),ink=False,jit=0);S.box((9,.5,.3),(0,1.8,3.35),(50,66,58));S.box((9,8,.06),(0,0,-.03),(120,104,92),ink=False,jit=0);S.box((6,.5,.5),(0,1.6,.25),(150,110,76))
    for i,(w,x,y) in enumerate((('skp',0,.7),('aw2',-.92,1.15),('aw3',.92,1.15))):bloke(S,w,(x,y,hop(t+i*.1,.05,4.5)),-x*9,eyes='wide',gaze=(0,.1),brow='angry' if i==0 else 'worried',mouth='yell' if (i+int(t*9))%2 else 'o',hr=(.20,-.72,1.86+.05*sn(t*20)) if i==0 else (.42,-.3,2.0),hl=(-.42,-.3,1.3) if i==0 else (-.42,-.3,2.0))
    return C((0,-2.9,1.75),(0,-2.5,1.8),(0,.6,1.68),(0,.6,1.76),48,44,-3,3),ROOM
def s16(S,t,u):
    park(S,t,1.,11,1,1);z=2.3-1.25*t
    for i,(w,x,y) in enumerate((('skp',0,0),('aw2',-.82,.6),('aw3',.84,.55),('aw1',-1.35,1.6),('aw2',1.32,1.7),('aw3',.1,1.8))):
        r=bloke(S,w,(x,z+y,0),-x*6,walk=t*2.25+i*.31,eyes='open',brow='angry',mouth='yell' if (i+int(t*6))%2 else 'grin',hr=(.44,-.22,1.95+.14*sn(t*14+i)),hl=(-.42,-.4,1.2));bat(S,r['R'][0],(.3+.2*sn(t*9+i),-.1,1.))
    return C((-.6,-3.6,.9),(.3,-3.7,1.3),(0,1.0,1.65),(0,.7,1.6),54,52,-6,4),FLD
def s17(S,t,u):
    park(S,t,1.,11,1,2);z=2.4-1.3*t;L=(('shl',0,0),('mul',-.86,.6),('afr',.86,.5),('win',-1.38,1.6),('hip',1.36,1.6),('dad',-.2,1.7),('tee',.6,2.5),('gal',-.8,2.7))
    for i,(w,x,y) in enumerate(L):
        r=bloke(S,w,(x,z+y,0),-x*6,walk=t*2.25+i*.37,eyes='wide',brow='angry',mouth='yell' if (i+int(t*6))%2 else 'grin',hr=(.34,-.22,2.0+.10*sn(t*14+i)),hl=(-.34,-.22,2.0+.10*sn(t*14+i)) if i%3==0 else (-.4,-.4,1.3));p=(r['R'][0]+r['L'][0])/2 if i%3==0 else r['R'][0]
        foldchair(S,p+A([0,0,.10]),ry(90*(i%2)+12*sn(t*9+i)),.95,((150,156,166),(206,150,80),(120,150,190))[i%3]) if i%4!=3 else bcup(S,p,.7)
    return C((.6,-3.6,.9),(-.3,-3.7,1.35),(0,1.0,1.7),(0,.7,1.68),54,52,6,-4),FLD
def s18(S,t,u):
    S.box((30,30,.1),(0,2,-.05),GRS,ink=False,jit=0);S.box((6,6,.02),(0,1.6,.02),DRT,ink=False,jit=0);k=lp(1.35,1.,ea(t*.9))
    for i in range(6):a=i/6*6.283+.3+.15*t;w=AWAY[i%3];ball(S,w,(.62*cs(a),1.6+.62*sn(a),0),math.degrees(a)+90,t,i,eyes='wide',brow='worried',mouth='o')
    for j,(n,r_) in enumerate(((13,2.05),(18,3.0),(24,3.95))):
        for i in range(n):a=(i+.5*j)/n*6.283-.1*t*(1 if j%2 else -1);bloke(S,FANS[(i*3+j)%8],(r_*k*cs(a),1.6+r_*k*sn(a),hop(t+i*.13,.12)),math.degrees(a)-90,eyes='wide',brow='angry',mouth='yell',hr=(.44,-.3,2.0+.1*sn(t*14+i)),hl=(-.44,-.3,2.0) if i%2 else None)
    return C((.0,-3.2,3.6),(.0,-2.4,6.6),(0,1.4,1.3),(0,1.5,.5),54,54,-8,12),dict(FLD,light=(-3,-3,8),at=(0,1.6,0))
# ---------------- 5. the turn
def dugout(S):
    S.box((9,.1,6),(0,2.6,3),(54,62,84),ink=False,jit=0);S.box((9,8,.06),(0,0,-.03),(84,76,74),ink=False,jit=0);S.box((9,.7,.35),(0,1.5,3.45),(40,46,64));S.box((6.4,.55,.10),(0,2.0,.62),(140,100,68));[S.box((.12,.5,.6),(x,2.0,.3),(110,78,54)) for x in(-2,0,2)];S.box((1.5,.16,.9),(1.55,2.45,1.5),(120,84,56));[S.limb((1.0+.22*i,2.3,1.1),(1.0+.22*i,2.35,2.1),.10,(206,152,92)) for i in range(6)];[S.box((.30,.12,.05),(-1.6+.7*i,2.5,2.2),(210,170,90)) for i in range(3)]
def s19(S,t,u):
    dugout(S);T1=2.70;L=(('hm1',-.86,1.0,10),('hm3',.0,.8,0),('hm2',.88,1.0,-10))
    for i,(w,x,y,a) in enumerate(L):
        g=ea((t-.85-.22*i)*2.6);r=bloke(S,w,(x,y,0),a,eyes='half' if t<.6 else 'open',gaze=(0,-.1) if t<T1 else ((.5,0),(0,0),(-.5,0))[i],brow='flat' if t<T1+.4 else ('worried','flat','up')[i],mouth='flat',hr=(lp(.42,.34,g),lp(-.2,-.54,g),lp(.9,1.30,g)),hl=(lp(-.42,.08,g),lp(-.2,-.58,g),lp(.9,1.16,g)))
        if g>.35:bat(S,r['R'][0],rz(a)@A([.02,-.22,1.]))
    return (lambda u,t:(mixp((0,-3.9,1.5),(0,-3.2,1.62),ea(t/2.6)) if t<T1 else mixp((-.35,-2.5,1.75),(.05,-2.05,1.86),ea((t-T1)/2.5)),(0,.9,1.6) if t<T1 else (0,.8,1.90),lp(50,47,ea(t/2.6)) if t<T1 else 40,0)),DUG
# ---------------- 6. slam
def s20(S,t,u):
    park(S,t,1.,11,1,2);k=ea(t*1.1);q=.12*sn(t*14.1)
    for i,(w,x,y,a) in enumerate((('hm1',-.72,.9,42),('hm3',-1.22,1.7,40),('hm2',-.62,2.5,40))):r=bloke(S,w,(x-.25*(1-k)+q*.3,y,hop(t+i*.1,.05)),a,eyes='open',brow='angry',mouth='yell' if (i+int(t*6))%2 else 'flat',hr=(.40,-.28,1.90+q),hl=(-.1,-.6,1.5));bat(S,r['R'][0],(.5+q,-.1,1.))
    for i,(w,x,y,a) in enumerate((('shl',.74,.9,-42),('afr',1.24,1.7,-40),('mul',.64,2.5,-40))):r=bloke(S,w,(x+.25*(1-k)+q*.3,y,hop(t+.2+i*.1,.05)),a,eyes='wide',brow='angry',mouth='yell' if (i+int(t*6))%2==0 else 'grin',hr=(.1,-.4,1.95-q),hl=(-.40,-.3,1.9));foldchair(S,r['R'][0]+A([-.12,.1,.34]),ry(-30+80*q),.80) if i%2==0 else bcup(S,r['R'][0],.7)
    [bcup(S,(-.9+1.8*((t*1.1+i*.37)%1),.6+.3*i,2.1+.9*math.sin(math.pi*((t*1.1+i*.37)%1))),.6,0,ry(t*500+i*90)) for i in range(4)];return C((0,-4.0,1.0),(.0,-3.2,1.5),(0,1.1,1.6),(0,1.1,1.68),54,48,7,-6),FLD
def s21(S,t,u):
    park(S,t,1.,10,1,2);h=t>.80;q=(t-.80);bloke(S,'ump',(0,.85,0),0,hat='none' if h else None,eyes='open' if t<.55 else 'wide' if not h else 'x',gaze=(.9,.5) if t>.4 else (-.6,0),brow='angry' if t<.55 else 'up',mouth='yell' if t<.5 else 'o',lean=(0,0 if not h else 13*math.exp(-q*3)*cs(q*14)),hr=(.2,-.72,1.8) if t<.5 else (.5,-.3,1.9),hl=(-.5,-.3,1.3) if t<.5 else (-.5,-.3,1.9));v=min(1,t/.80);p=(lp(2.2,.16,v),lp(-.2,.55,v),2.1+1.2*math.sin(math.pi*v)*.6+.25*v) if not h else (.16-.9*q,.45,2.45+.7*q-2.4*q*q);S.box((.62,.44,.10),p,(206,150,80),ry(-500*t));S.box((.62,.08,.50),A(p)+ry(-500*t)@A([0,.2,.28]),(206,150,80),ry(-500*t))
    if h:k=max(.01,1-q*1.6);flash(S,(.12,.25,2.35),.75*k) if q<.3 else None;[S.box((.12,.03,.12),(.55*cs(t*7+i*1.57),.75+.3*sn(t*7+i*1.57),2.95),YEL,ry(45),flag=2) for i in range(4)];capo2=(.3+.9*q,.8,2.6+1.0*q-3*q*q);S.box((.62,.56,.22),capo2,(28,28,36),ry(200*q))
    return C((.5,-3.3,1.5),(0,-2.55,1.9),(0,.7,1.65),(0,.7,1.92),48,44,-4,5),FLD
def s22(S,t,u):
    park(S,t,1.,10,.8,0);h=t>.80;bloke(S,'ump',(0,.85,0),0,hat='none',eyes='half',gaze=(0,0),brow='angry',mouth='yell' if t<.7 else 'flat',hr=(lp(.2,.92,ea(t*4)),-.24,1.72),hl=(lp(-.2,-.92,ea(t*4)),-.24,1.72))
    if h:[bloke(S,w,(x,1.9,0),-x*8,eyes='open',gaze=(-x*.5,0),brow='worried',mouth='frown',hr=(.34,-.3,2.3),hl=(-.34,-.3,2.3)) for w,x in(('hm1',-1.0),('hm2',1.0))]
    return C((0,-2.9,1.3),(0,-3.5,1.6),(0,.8,1.75),(0,.9,1.7),46,50,0,-3),FLD
def s23(S,t,u):
    h=t>.80;bg(S,NSK,9);S.box((60,.1,24),(0,9.02,20),NSK,ink=False,jit=0,flag=1);S.box((4.2,.4,2.9),(0,2.0,2.35),(36,62,52));S.box((4.5,.3,.2),(0,1.95,3.9),(250,206,90));[S.limb((q*1.3,2.1,0),(q*1.3,2.1,1),.2,(90,96,112)) for q in(-1,1)];txtcard(S,(0,1.76,3.42),1.5,.40,'FINAL',(36,62,52),(250,246,236))
    for lab,z,a,b in(('AWAY',2.62,'5','9'),('HOME',1.72,'5','0')):
        txtcard(S,(-.52,1.76,z),1.25,.64,lab,(36,62,52),(250,246,236));v=min(1,max(0,(t-.62)/.18));R=rx(90*abs(sn(math.pi*v)));txtcard(S,(.72,1.74,z),.74,.76,b if v>.5 else a,(20,34,30),(250,206,90),R=R)
    [S.box((.16,.1,.16),(-1.95+.39*i,1.72,y),(255,246,190) if (i+int(t*4.5))%2 else (200,150,70),ry(45),flag=1) for i in range(11) for y in(4.12,)];return C((-.5,-2.9,1.6),(.1,-2.3,2.25),(0,1.8,2.3),(.04,1.8,2.28),50,47,-5,3),dict(FLD,ext=6.)
def s24(S,t,u):
    park(S,t,.4,11,.9,.5);h=t>.80;z=1.5-.45*t
    for i,(w,x,y) in enumerate((('shl',0,0),('hip',-.90,.7),('afr',.90,.7))):r=bloke(S,w,(x,z+y,hop(t+i*.1,.05,4.5)),-x*10 if not h else 0,walk=t*2.25+i*.4,amp=28,eyes='happy' if (i+int(t*3))%2 else 'wide',brow='up',mouth='grin',hl=(-.24,-.26 if 1 else 0,2.34),hr=(.24,-.26,2.34));base(S,(r['L'][0]+r['R'][0])/2+A([0,.05,.12]),1.35,ry(5*sn(t*9+i)))
    [bloke(S,'aw1' if i else 'hm3',(1.5*(-1)**i,3.4,0),0,eyes='open',gaze=(0,0),brow='flat',mouth='flat') for i in range(2)];return C((.5,-3.5,1.2),(-.1,-3.9,1.55),(0,.9,1.65),(0,.6,1.7),52,52,4,-3),FLD
def s25(S,t,u):
    park(S,t,0.02,12,.62,0);h=t>.80;k=ea(t*1.25)
    for j in range(7):
        n=7-j
        for i in range(n):
            a=min(1,max(0,k*1.5-j*.10))
            if a>0:bcup(S,((i-(n-1)/2)*.345,1.3+.02*(i%2),.43*j*1.02+2.5*(1-a)),1.0,0,None,1)
    for i in range(26):r=random.Random(i);S.box((.26,.26,.40),(-2.4+4.8*r.random(),.35+2.6*r.random(),.13),CUPW,rz(r.random()*360)@ry(90),top=1.2)
    bloke(S,'ven',(1.1,.55,0),-24,eyes='half',gaze=(-.5,.8),brow='worried',mouth='flat',hr=(.3,-.4,.95),hl=(-.3,-.4,.95));S.limb((.72,.3,.05),(.95,.25,1.55),.05,(160,116,74));S.box((.44,.12,.20),(.70,.3,.10),(226,190,110));return C((.3,-3.0,1.0),(0,-4.1,1.9),(.1,1.0,1.1),(0,1.3,1.9),48,54,4,-2),dict(FLD,col=(.90,.88,.92))
def ape(S,p,t,i=0):bloke(S,FANS[i%8],p,-p[0]*8,eyes='wide',gaze=(.6*sn(t*6+i),.2),brow='up',mouth='yell' if (i+int(t*9))%2 else 'o',hl=(-.66,-.34,1.30+.16*sn(t*18+i)),hr=(.66,-.34,1.30-.16*sn(t*18+i)),head=(0,0,12*sn(t*9+i)))
def s26(S,t,u):
    h=t>.80
    if not h:
        S.box((9,.1,6),(0,2.2,3),(120,104,92),ink=False,jit=0);S.box((9,8,.06),(0,0,-.03),(84,76,74),ink=False,jit=0);bloke(S,'ump',(0,.9,0),0,hat='none',eyes='half',gaze=(0,0),brow='flat',mouth=talk(t,9),hr=(.34,-.5,1.1),hl=(-.34,-.5,1.1));S.box((.62,.5,.14),(0,.88,2.52),(250,246,236));S.box((.16,.04,.14),(.16,.60,2.52),(206,70,64));[(S.limb((q*1.1,-.6,1.0),(q*.34,.20,1.38),.05,(50,50,58)),S.box((.14,.22,.14),(q*.32,.24,1.42),(40,40,48),rz(q*-30))) for q in(-1,1)];return C((.3,-3.0,1.7),(0,-2.4,1.86),(0,.7,1.72),(0,.7,1.90),46,43,-3,1),ROOM
    bg(S,(96,140,104),6);S.box((9,8,.06),(0,0,-.03),(150,120,84),ink=False,jit=0);[ape(S,(x,y,hop(t+i*.1,.10,4.5)),t,i) for i,(x,y) in enumerate(((-.75,1.4),(.15,1.2),(.98,1.5),(-.25,2.4)))];[S.limb((-1.9+.38*i,-.1,0),(-1.9+.38*i,-.1,3.5),.08,(70,76,88)) for i in range(11)];[S.box((5,.14,.14),(0,-.1,z),(70,76,88)) for z in(.35,3.1)];txtcard(S,(0,-.26,2.92),1.3,.42,'FANS',(250,246,236));return C((-.3,-3.9,1.6),(.1,-3.3,1.7),(0,.8,1.6),(0,.8,1.7),50,47,3,-3),FLD
def s27(S,t,u):
    office(S,(150,120,92));desk(S,.35);h=t>.80;n=4+min(14,int(t/.063));cal(S,(-.78,1.9,2.72),'JUNE',str(n),'1974',.95,1.15);bloke(S,'bss',(0,1.15,.05),0,hat='',eyes='half' if not h else 'happy',gaze=(0,0),brow='flat' if not h else 'up',mouth='flat' if not h else 'grin',hr=(.45,-.70,1.14) if not h else (.42,-.66,1.30),hl=(-.45,-.70,1.14) if not h else (-.42,-.66,1.30))
    if h:k=bk((t-.8)*6);beersign(S,(0,.25,1.40),.46*max(.01,k),ry(3*sn(t*9)))
    return C((.4,-3.0,2.0),(0,-2.6,1.75),(0,.8,1.95),(0,.6,1.80),50,46,-3,2),ROOM
def s28(S,t,u):
    park(S,t,1.,9,.75,.3);h=t>.80;bloke(S,'shl',(-.30,.85,0),10,eyes='wide' if not h else 'half',gaze=(.5,-.5),brow='up' if not h else 'worried',mouth='grin' if not h else 'frown',hl=(-.35,-.6,1.24),hr=(.20,-.64,1.24));rail(S,-.2,1.0);[bcup(S,(-.42+.36*i,-.28,1.05),1.15) for i in range(2)]
    if h:bloke(S,'cop',(.88,1.05,0),-22,eyes='open',gaze=(-.8,-.1),brow='angry',mouth='flat',hl=('w',(.42,.05,1.55)),hr=(.34,-.3,1.0));k=bk((t-.8)*6);txtcard(S,(.02,1.3,2.86),1.2*max(.01,k),.5*max(.01,k),'MAX 2',(250,246,236),(190,46,42),R=ry(-4))
    return C((-.5,-3.1,1.5),(.15,-3.7,1.78),(-.1,.5,1.55),(.20,.5,1.82),47,50,-4,2),BARL
def s29(S,t,u):
    h=t>.80;park(S,t,1.,8,1,.2,1,1);L=(('shl',-.92,.95),('gal',.0,.8),('hip',.92,.95),('dad',-.48,1.75),('afr',.48,1.75),('kid',1.38,1.9),('mul',-1.38,1.9));[bloke(S,w,(x,y,0),-x*5,eyes='half' if (i%2 or h) else 'open',gaze=(0,0),brow='flat',mouth='flat' if not h else 'smile',hr=(.10,-.52,1.20 if w!='kid' else .9),hl=(-.10,-.52,1.20 if w!='kid' else .9)) for i,(w,x,y) in enumerate(L)]
    return C((0,-3.2,1.6),(0,-4.4,2.0),(0,1.0,1.6),(0,2.5,2.3),48,56,0,0),FLD
def s30(S,t,u):
    S.box((9,.1,6),(0,2.5,3),(150,110,84),ink=False,jit=0);[S.box((.05,.03,6),(-3+.5*i,2.44,3),(130,92,70),ink=False) for i in range(13)];S.box((9,9,.06),(0,0,-.03),(120,84,64),ink=False,jit=0);h=t>4*BT;S.box((2.3,.8,.55),(-.05,1.35,.36),(110,126,84));S.box((2.3,.25,1.2),(-.05,1.75,.75),(100,116,76));[S.box((.3,.85,.85),(-.05+q*1.2,1.35,.45),(94,110,70)) for q in(-1,1)]
    S.box((1.35,.08,1.35),(.42,2.40,2.95),(110,72,46));S.box((1.20,.06,1.20),(.42,2.36,2.95),(206,180,140));base(S,(.42,2.30,2.95),1.5,rx(90)@rz(0));txtcard(S,(.42,2.28,2.10),1.15,.26,'2ND BASE, 1974',(232,190,80))
    c=int(t*2.25)%4==3;r=bloke(S,'shl',(-.50,.95,0),6,eyes='happy' if h else 'half',gaze=(0,0),brow='sly' if not h else 'up',mouth='smirk' if not h else 'grin',hl=(-.36,-.52,1.35),hr=('w',(lp(-.1,.10,ea((t-1.6)*2.2)),lp(.5,.80,ea((t-1.6)*2.2)),lp(1.0,1.90,ea((t-1.6)*2.2)))));bcup(S,r['L'][0]+A([0,-.03,.0]),.85);S.box((1.5,.7,.08),(0,-.15,.72),(130,88,58));[S.box((.1,.1,.7),(q*.6,-.15,.35),(100,68,46)) for q in(-1,1)]
    for i in range(4):slam(S,(-.50+.33*i,-.2,.76),t-(4+i)*BT,.85)
    return (lambda u,t:(mixp((.6,-3.4,1.4),(.0,-3.5,1.9),ea(t/1.7)) if t<4*BT else mixp((-.2,-3.2,2.0),(0,-2.75,2.15),ea((t-1.78)/1.7)),mixp((0,.9,1.45),(0,1.1,1.9),ea(t/1.7)) if t<4*BT else (-.03,1.1,2.0),50 if t<4*BT else 52,lp(-4,1,ea(t/1.7)))),ROOM
