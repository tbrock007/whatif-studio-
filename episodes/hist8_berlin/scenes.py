"""The night the Berlin Wall fell by accident : every shot. f(S,t,u) draws the scene at pose time t and returns camera(real u,real t) and light."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../kit/paper'))
from berlin import *
NGT=dict(light=(-2.0,-4.0,5.4),col=(1.02,.92,.78),amb=(.36,.38,.52),ext=8.);DAY_=dict(light=(-2.2,-3.8,5.2),col=(.98,.96,.90),amb=(.46,.47,.52),ext=8.);PRS=dict(light=(-1.4,-3.8,4.6),col=(1.08,.98,.80),amb=(.44,.41,.40),ext=5.5);ROOM=dict(light=(-1.8,-3.6,4.2),col=(1.0,.88,.70),amb=(.42,.39,.42));PARTY=dict(light=(-2.0,-3.8,5.0),col=(1.12,.96,.74),amb=(.42,.40,.52),ext=7.);SHOP=dict(light=(-1.8,-3.6,4.8),col=(1.02,1.0,.92),amb=(.48,.48,.50),ext=6.)
def C(a,b,la,lb=None,f=44,f2=None,r=0,r2=None,e=ea):
    lb=la if lb is None else lb;f2=f if f2 is None else f2;r2=r if r2 is None else r2
    return lambda u,t:(mixp(a,b,e(u)),mixp(la,lb,e(u)),lp(f,f2,e(u)),lp(r,r2,e(u)))
def hop(t,a=.06,b=2.25):return a*abs(sn(math.pi*t*b))
def talk(t,s=8):return 'o' if int(t*s)%2 else 'flat'
def crowd(S,t,L,cheer=1,hp=.08,yaw=None,**k):
    for i,(w,x,y) in enumerate(L):bloke(S,w,(x,y,hop(t+i*.19,hp)),(-x*8 if yaw is None else yaw),eyes='happy' if (i+int(t*3))%3 and cheer else 'open',brow='up',mouth='grin' if cheer else talk(t+i*.13),hr=(.42,-.20,2.05+.10*sn(t*13+i)) if cheer and i%2 else k.get('hr'),hl=(-.42,-.20,2.05+.10*sn(t*12+i)) if cheer and i%3!=1 else k.get('hl'))
def confetti(S,t,n=26,y=1.8,z=4.):[S.box((.09,.02,.09),(-1.6+3.2*random.Random(i).random(),y+.8*random.Random(i*5).random(),z-((random.Random(i*3).random()*3+t*1.2)%3.4)),((250,206,90),(226,70,90),(120,190,230),(250,246,236))[i%4],ry(i*40+t*300),flag=2) for i in range(n)]
# ---------------- hook
def h1(S,t,u):
    nightsky(S);blocks(S,13);a=88*ea((t-.30)/.95)**1.6;[slab(S,(-3.6+1.2*i,2.4,0),0,i,1,3.4) for i in(0,1,5,6)];w=3*sn(t*30)*(t<.35)
    for i in range(3):b=88*ea((t-.26-.10*abs(i-1))/.95)**1.6;slab(S,(-1.2+1.2*i,2.4,0),b+w*(b<1),i+2,1,3.4,crack=1)
    if a>20:crowd(S,t,(('mul',-.95,3.3),('pnk',-.30,3.2),('dad',.36,3.3),('trn',1.0,3.4),('tee',-.62,4.1),('gra',.70,4.2)),1)
    dust(S,t-1.02,(-1.7,1.7,-.9,.6),18);return C((.5,-3.8,.9),(0,-4.1,1.7),(0,2.2,2.0),(0,2.2,1.65),56,50,-5,3),NGT
def presser(S,t,**k):pressroom(S);presstable(S,.2,3);return bloke(S,'spk',(0,.95,.14),0,**k)
def h2(S,t,u):
    pressroom(S);presstable(S,.2,2);z=t>.72;bloke(S,'spk',(0,.95,.14),0,eyes='open',gaze=(0,-.8) if t<.75 else (0,0),brow='up' if z else 'flat',mouth='flat' if t<1.2 else 'o',hl=(-.56,-.62,1.16+.12*abs(sn(t*9))),hr=(.56,-.62,1.16+.12*abs(cs(t*9))));[paper(S,(-.62+.42*i+.03*sn(t*14+i),-.02-.05*i,1.10+.015*i+.16*abs(sn(t*9+i*1.7))),.46,rz(20*sn(i*2+t*5))@rx(-72),'note') for i in range(4)]
    [paper(S,((-1)**i*(.62+.12*i)*(1+.2*t),.1,2.2-((t*1.3+i*.31)%1)*1.3),.34,ry(60*sn(t*4+i))@rx(40),'note',flag=2) for i in range(4)];return C((.5,-3.4,1.5),(0,-2.5,1.72),(0,.7,1.55),(0,.7,1.66),52,45,5,-2),PRS
def h3(S,t,u):
    pressroom(S);presstable(S,.2,2);k=ea((t-.55)*3.4);bloke(S,'spk',(-.36,.95,.14),4,eyes='open',gaze=(.6,-.6) if t<.6 else (0,0),brow='worried' if t>.6 else 'flat',mouth='flat' if t<1.0 else 'wob',hr=(.60,-.62,1.50),hl=(-.44,-.62,1.12) if t<.7 else (-.66,-.36,1.60));paper(S,(.46,-.20,1.66),lp(.80,1.02,k),rx(-6)@ry(4+3*sn(t*4)),'note',1 if t>.62 else 0);return C((-.3,-3.1,1.7),(.06,-2.85,1.72),(.05,.4,1.58),(.06,.3,1.58),50,47,-4,2),PRS
# ---------------- how it got here
def s1(S,t,u):
    bg(S,(168,178,196),16);S.box((60,.1,24),(0,16.02,30.9),(168,178,196),ink=False,jit=0,flag=1);S.box((44,34,.1),(0,8,-.05),(150,150,150),ink=False,jit=0);blocks(S,14,(150,150,158),0);watchtower(S,(1.9,8.5,0),t);berlinwall(S,3.6,-4.8,9,0,3.2,d=.96)
    [S.box((.05,.05,1.0),(-4+1.0*i,1.8,.5),(110,112,116)) for i in range(9)];[S.box((9,.03,.03),(0,1.8,z),(110,112,116)) for z in(.5,.95)];bloke(S,'grd',(-.66,1.0,0),lp(-30,20,ea(t-.4)),eyes='open',gaze=(.7*sn(t*3),0),brow='angry',mouth='flat');bloke(S,'gr2',(.80,1.2,0),-10,eyes='open',gaze=(-.6*sn(t*3),0),brow='flat',mouth='flat')
    if t>.80:k=bk((t-.80)*5);[card(S,(x*lp(2.4,1,min(1,k)),3.40,3.86),1.15,.56,('ew',l),c,lambda im,d,l=l:txt(im,l,.5,.54,int(im.width*.32),(250,246,236)),R=ry(r)) for x,l,c,r in((-.62,'EAST',(180,60,54),-5),(.64,'WEST',(60,110,170),5))]
    return C((-1.0,-4.4,3.4),(0,-3.6,1.9),(0,2.4,1.6),(0,2.4,1.85),56,51,-4,2),DAY_
def s2(S,t,u):
    nightsky(S,(26,32,66),0,(120,120,124));watchtower(S,(-1.9,7.2,0),t);watchtower(S,(2.6,10,0),t+1);berlinwall(S,3.4,-4.8,9,0,3.4,d=.80);x=1.3*sn(t*1.6);[S.box((1.7,.02,.70),(x,3.22-.002*i,1.9),(216,220,214),ry(45*i),ink=False,flag=2,jit=0) for i in range(4)]
    [S.limb((-4+.42*i,3.0+.14*sn(i*2.1),.20+.22*cs(i*2.1)),(-3.58+.42*i,3.0+.14*sn((i+1)*2.1),.20+.22*cs((i+1)*2.1)),.03,(150,154,164)) for i in range(19)]
    if t>.70:
        [S.box((.10,.10,1.15),(q,2.0,.57),(236,232,220)) for q in(-.34,.34)] if 0 else None;S.box((.09,.09,1.10),(0,1.2,.55),(244,240,230));S.box((.58,.09,.09),(0,1.2,.80),(244,240,230));[S.limb((-.30+.16*i,1.05,.04),(-.24+.13*i,1.0,.26),.03,(90,130,80)) for i in range(4)];[S.box((.13,.10,.12),(-.24+.13*i,.98,.30),(206,70,80),ry(45)) for i in range(4)]
    return C((.8,-3.6,1.0),(0,-2.6,1.10),(0,3,1.9),(0,1.6,.62),52,48,-3,0),dict(NGT,col=(.70,.74,.92),amb=(.26,.28,.42))
def sign(S,p,s,c=(250,246,236),R=None,w=.95):card(S,p,w,.50,('sg',s),c,lambda im,d:txt(im,s,.5,.54,int(im.width*(1.45/max(5,len(s)))),(180,46,46)),R=R);S.limb((p[0],p[1]+.03,p[2]-.25),(p[0],p[1]+.03,p[2]-1.1),.05,(160,116,74))
def s3(S,t,u):
    nightsky(S,DUSK,0,(110,108,116));blocks(S,9,(110,108,130));h=t>.80;L=(('dad',-.98,.75),('gra',-.34,.55),('mul',.36,.60),('trn',1.0,.80),('rep',-.70,1.5),('pnk',.05,1.45),('wrk',.75,1.6),('tee',-1.2,2.3),('mom',-.40,2.4),('art',.42,2.5),('lady',1.15,2.4))
    for i,(w,x,y) in enumerate(L):bloke(S,w,(x,y,hop(t+i*.17,.07)),-x*7,hat='',eyes='open',brow='angry',mouth='o' if int(t*4.5+i*.3)%2 else 'flat',hr=(.40,-.24,2.0+.10*sn(t*14+i)) if i%2==0 else None)
    for x,y,z,s in((-.60,1.0,2.62,'OUT!'),(.62,1.05,2.72,'LET US GO') ,(0.02,1.9,3.35,'FREEDOM')):sign(S,(x,y,z+.07*sn(t*9+x)),s,R=ry(6*sn(t*7+x*3)))
    return C((-.8,-3.6,2.8),(.1,-3.0,1.75),(0,1,1.6),(0,1,1.85),54,49,5,-3),dict(NGT,col=(1.05,.86,.72))
def s4(S,t,u):
    office(S,(120,88,74));card(S,(0,2.34,3.10),.9,1.0,'emb',(206,176,96),lambda im,d:(d.ellipse([.14*im.width,.14*im.height,.86*im.width,.86*im.height],fill=(180,60,54),outline=INK,width=12),d.polygon([((.5+.24*sn(a*.628)*(1 if a%2==0 else .42))*im.width,(.5-.24*cs(a*.628)*(1 if a%2==0 else .42))*im.height) for a in range(10)],fill=(236,200,100))));S.box((3.4,1.0,.10),(0,.35,1.02),(96,62,46));S.box((3.3,.10,1.0),(0,-.12,.5),(120,80,58));h=t>.80
    for i,(w,x) in enumerate((('spk' if 0 else 'bss',0),('ins',-.86),('dea',.86))):bloke(S,w,(x,1.15+.05*abs(i-1),.12),-x*10,hat='',eyes='open' if i else 'half',gaze=(-x*.6,-.7),brow='angry' if i==0 else 'worried',mouth=talk(t+i*.2,7) if not h else 'flat',hl=(-.36,-.66,1.10),hr=('w',(x+.30 if i else .16+.12*sn(t*22),.10,1.16)))
    paper(S,(-.02,.02,1.42),.78,rx(-18),'note');S.limb((.16+.12*sn(t*22),-.08,1.20),(.26+.12*sn(t*22),-.02,1.56),.035,(40,60,120));return C((-.6,-3.5,2.2),(0,-2.7,1.9),(0,.6,1.55),(0,.5,1.62),52,46,4,-2),ROOM
def s5(S,t,u):
    S.box((9,.1,6),(0,2,3),(96,62,46),ink=False,jit=0);h=t>.80;paper(S,(0,.8,1.92),1.95,ry(-3+2*sn(t*2)),'note',1 if h else 0);x=-.55+1.2*ea((t-.78)*3.2)
    if .66<t<1.5:S.limb((x,.5,1.40),(x+.22,.35,1.0),.10,(250,220,80));S.box((.12,.10,.16),(x,.52,1.46),(240,190,50),ry(20));S.box((.30,.26,.24),(x+.30,.30,.92),SPEC['ins']['sk'],ry(-20));S.limb((x+.36,.25,.85),(x+.75,.0,.2),.26,SPEC['ins']['c'])
    return C((.5,-2.2,2.4),(0,-1.95,1.80),(0,.8,2.0),(0,.8,1.66),47,45,-5,2),ROOM
def s6(S,t,u):
    S.box((9,.1,6),(0,2.4,3),(150,146,130),ink=False,jit=0);S.box((9,.12,1.1),(0,2.36,.55),(116,110,96));S.box((9,8,.06),(0,-1,-.03),(104,96,90),ink=False,jit=0);[S.box((.95,.10,2.2),(x,2.34,1.1),(106,76,56)) for x in(-1.6,1.6)];k=ea((t-.55)*3.2);h=t>.86;w=t*1.5
    bloke(S,'spk',(lp(1.6,.52,ea(t*1.7)),.85,0),lp(-50,-14,ea((t-.4)*3)),walk=w if t<.6 else None,eyes='open',gaze=(-.7,-.2) if not h else (0,-.6),brow='flat',mouth='flat',hl=('w',(.10,.30,1.45)) if t>.62 else None,hr=(.36,-.40,1.0));bloke(S,'bss',(-.62,.90,0),16,eyes='open',gaze=(.8,0),brow='up',mouth='o' if t<.8 else 'smile',hr=('w',(lp(-.25,.02,k),.22,1.42)));paper(S,(lp(-.18,.10,k),.10,1.52),.58,ry(8*sn(t*5)),'note');return C((.6,-3.4,1.5),(0,-2.9,1.72),(0,.8,1.55),(.02,.8,1.62),51,47,-4,2),ROOM
def s7(S,t,u):
    S.box((9,.1,6),(0,3.4,3),(150,146,130),ink=False,jit=0);[S.box((.95,.10,2.2),(-3.4+1.7*i-((t*1.5)%1.7),3.3,1.1),(106,76,56)) for i in range(6)];S.box((9,9,.06),(0,-1,-.03),(104,96,90),ink=False,jit=0);w=t*1.5;h=t>.80;bloke(S,'spk',(.20,.75,0),-10,walk=w,amp=28,eyes='open',gaze=(0,-.5) if not h else (.9,.4),brow='flat' if not h else 'up',mouth='flat' if not h else 'smile',hl=(-.30,-.62,1.24),hr=(.44,-.30,1.0));paper(S,(-.14,.0,1.36+hop(t,.03,3)),.50,rx(-30)@rz(0),'note')
    bloke(S,'ins',(-.88,1.75,0),24,walk=w+.3,amp=30,hat='',eyes='wide',brow='worried',mouth='o',hr=(.46,-.40,2.0+.08*sn(t*18)));k=bk((t-.80)*5)
    if h:card(S,(-.55,1.0,2.75),.96*k,.44*k,'psst',(250,246,236),lambda im,d:txt(im,'UM, SIR?',.5,.52,int(im.width*.21)),flag=2,R=ry(-5));S.box((.12,.03,.20),(-.76,1.0,2.46),(250,246,236),ry(35),flag=2)
    return C((-.5,-3.5,1.2),(.04,-3.1,1.70),(0,.8,1.5),(0,.9,1.78),52,48,5,-3),ROOM
def press_crowd(S,t,arm=None):
    for i,(w,x) in enumerate((('rep',-.86),('art',0.02),('mul',.88))):bloke(S,w,(x,-1.2,-.62),180,hat='',hr=(-.0+.36,-.30,2.25+.05*sn(t*12)) if arm==i else None)
def s8(S,t,u):
    h=t>.80;bloke(S,'spk',(0,.95,.14),0,eyes='open',gaze=(0,-.7),brow='flat',mouth=talk(t,9),hl=(-.30,-.62,1.32),hr=(.30,-.62,1.32));pressroom(S);presstable(S,.2,3);paper(S,(0,.18,1.36),.52,rx(-24),'note');[bloke(S,w,(x,1.10,.12),0,hat='',eyes='half',gaze=(0,0),brow='flat',mouth='flat',hl=(-.3,-.6,1.1),hr=(.3,-.6,1.1)) for w,x in(('bss',-1.12),('dea',1.12))]
    if h:[S.box((a,.10,b),(x,-1.6,z),(44,42,50)) for a,b,x,z in((3.2,.8,0,3.02),(3.2,1.2,0,.24),(.55,3.6,-.98,1.6),(.55,3.6,.98,1.6))];card(S,(-.32,-1.67,2.40),.44,.18,'liv',(206,48,44),lambda im,d:txt(im,'LIVE',.5,.52,int(im.width*.34),(250,246,236)),flag=1)
    return C((.6,-3.3,2.3),(0,-4.1,1.66) if h else (0,-3.5,1.7),(0,.8,1.55),(0,.8,1.60),50,47,-4,1),PRS
def s9(S,t,u):
    S.box((9,.1,6),(0,3.4,3),(110,92,84),ink=False,jit=0);S.box((9,9,.06),(0,-1,-.03),(96,78,70),ink=False,jit=0);[bloke(S,w,(x,y,-.45),-x*8,hat='',eyes='open',gaze=(0,.3),brow='flat',mouth='flat',hr=(.30,-.5,1.1),hl=(-.3,-.5,1.1)) for w,x,y in(('art',-1.0,1.5),('mom',1.0,1.4),('wrk',-.5,2.3),('trn',.6,2.4))];h=t>.80;bloke(S,'rep',(0,.80,0 if t>.25 else -.35),0,eyes='open',gaze=(0,.2),brow='up',mouth='o' if (h and t<1.5) or int(t*8)%2 else 'flat',hr=(.40,-.24,2.12+.05*sn(t*16)),hl=(-.26,-.58,1.28));S.box((.26,.04,.36),(-.22,.10,1.36),(246,240,224),rx(-20));S.limb((.36,.50,2.18+.05*sn(t*16)),(.44,.50,2.46+.05*sn(t*16)),.035,(40,60,120));[S.box((.24,.02,.30),(x,.7,2.7+.05*sn(t*8+x)),(250,246,236),ry(10*sn(t*5+x)),front=img('qm',.30,.40,(250,246,236),lambda im,d:txt(im,'?',.5,.52,int(im.width*.9),(190,50,46)),6),flag=2) for x in(-.62,)] if h else None;return C((.5,-3.3,1.3),(0,-2.35,1.78),(0,.8,1.6),(0,.8,1.72),51,46,-5,2),PRS
def s10(S,t,u):
    pressroom(S);presstable(S,.2,2);bloke(S,'spk',(0,.95,.14),0,eyes='wide',gaze=(.9*sn(t*9),-.8),brow='worried',mouth='wob',sweat=3,hl=(-.50+.2*sn(t*13),-.66,1.24+.22*abs(sn(t*11))),hr=(.50+.2*sn(t*12),-.66,1.24+.22*abs(cs(t*11))),head=(8*sn(t*9),6,0))
    for i in range(11):r=random.Random(i);v=(t*1.25+r.random())%1.;paper(S,((-1)**i*(.42+.9*r.random()*v),-.10+.4*r.random(),1.15+3.6*v-3.4*v*v),.40,ry(rnd(i)*160*v)@rx(70*rnd(i*3)*v),'note',flag=2)
    return C((-.6,-3.1,1.6),(.1,-2.4,1.70),(0,.7,1.6),(0,.7,1.68),50,45,-6,5),PRS
def s11(S,t,u):
    pressroom(S);presstable(S,.2,2);h=t>.80;bloke(S,'spk',(0,.95,.14),0,eyes='open' if not h else 'half',gaze=(.7*sn(t*5),.5) if not h else (0,0),brow='worried' if not h else 'up',mouth='flat' if not h else 'o' if t<1.35 else 'smile',sweat=2*(not h),hl=(-.40,-.62,1.12) if not h else (-.72,-.36,1.62),hr=(.40,-.62,1.12) if not h else (.72,-.36,1.62),head=(0,0,8 if h else 0));[paper(S,(-.9+.45*i,.05+.03*i,1.09+.01*i),.42,rz(17*i-30)@rx(-86),'note') for i in range(5)]
    [bloke(S,w,(x,1.25,.12),-x*18,hat='',eyes='half' if not h else 'wide',gaze=(-x*.8,0),brow='flat' if not h else 'up',mouth='flat' if not h else 'o',hl=(-.3,-.6,1.1),hr=(.3,-.6,1.1)) for w,x in(('bss',-1.16),('dea',1.16))];return C((0,-3.4,1.75),(0,-2.75,1.75),(0,.7,1.60),(0,.7,1.68),50,46,0,-2),PRS
def s12(S,t,u):
    room(S,1.,(170,140,110));S.box((2.2,1.0,.08),(0,.15,1.0),(150,104,68));S.box((1.9,.8,.95),(0,.2,.5),(110,74,52));h=t>.86;S.box((.62,.62,.04),(0,-.05,1.06),(250,248,240));[S.limb((-.18+.12*i,-.16,1.10),(-.06+.10*i,.08,1.14),.10,(190,96,66)) for i in range(3)];S.box((.24,.24,.12),(.16,.04,1.13),(250,226,150),top=.7);c=int(t*7)%2;S.box((.06,.06,.30),(-.75,.1,1.18),(248,242,224));S.box((.05,.04,.10),(-.75,.1,1.38+.01*sn(t*20)),(255,214,110),flag=3);bloke(S,'spk',(0,.80,.10),0,eyes='happy' if h else 'open',gaze=(0,-.6),brow='up',mouth='o' if c else 'grin',hr=(.24,-.58,1.30+.24*c),hl=(-.40,-.60,1.10));S.limb((.24,.20,1.44+.24*c),(.12,.14,1.66+.20*c),.035,(200,206,216));beer(S,(.72,.0,1.05),1.1);return C((.5,-3.1,2.0),(0,-2.6,1.85),(0,.5,1.55),(0,.5,1.62),50,46,-3,2),ROOM
def fam(S,t,L,c,sg,big=0):
    S.box((9,.1,6),(0,2.6,3),c,ink=False,jit=0);[S.box((.05,.03,6),(-3+.6*i,2.54,3),dk_(c,.9),ink=False) for i in range(11)];S.box((9,8,.06),(0,-1,-.03),(110,84,66),ink=False,jit=0);[bloke(S,w,(x,.9+.1*i if w!='lad' else .30,hop(t,.14,4) if big else 0),-x*14,hat='',eyes='wide',gaze=(0,-.2),brow='up',mouth='o' if not big else 'grin',hl=(-.44,-.24,1.95+.1*sn(t*20)) if big else (-.36,-.52,1.2),hr=(.44,-.24,1.95+.1*cs(t*20)) if big else (.36,-.52,1.2)) for i,(w,x) in enumerate(L)];S.box((3,.02,2),(0,-.6,.0),c) if 0 else None;return C((.4*sg,-3.0,1.7),(.1*sg,-2.55,1.70),(0,.8,1.62),None,48,45,-6*sg,-2*sg),dict(ROOM,light=(0,-3.6,2.4),col=(.86,.98,1.14))
def s13a(S,t,u):return fam(S,t,(('gra',0),),(140,110,96),1)
def s13b(S,t,u):return fam(S,t,(('mul',-.40),('pnk',.44)),(96,116,140),-1)
def s13c(S,t,u):return fam(S,t,(('dad',-.56),('mom',.56),('lad',0)),(130,120,90),1)
def s13d(S,t,u):return fam(S,t,(('trn',-.46),('wrk',.46)),(120,90,110),-1,1)
def canteen(S,d=1.):
    k=lambda q:dk_(q,d);S.box((9,.1,6),(0,2.5,3),k((156,166,142)),ink=False,jit=0);S.box((9,.12,1.2),(0,2.46,.6),k((112,126,104)));S.box((9,8,.06),(0,-1,-.03),k((110,104,96)),ink=False,jit=0);S.box((1.0,.5,.06),(.80,2.1,2.05),k((130,96,66)));S.box((3.2,.9,.08),(0,.10,1.0),k((178,168,146)));S.box((3.1,.7,.95),(0,.15,.5),k((140,130,112)))
def s14(S,t,u):
    canteen(S);h=t>.80;c=int(t*6)%2;tv(S,(.80,2.05,2.52),.95,'guy',tvguy);bloke(S,'grd',(-.28,.80,.10),6,eyes='happy' if c else 'open',gaze=(.2,-.5),brow='flat',mouth='o' if c else 'flat',hr=(.16,-.60,1.36+.16*c),hl=(-.38,-.58,1.10));roll_(S,(-.06,.12,1.46+.16*c),1.15,R=ry(-8));S.box((.30,.30,.36),(-.86,-.0,1.22),(230,226,214));S.box((.09,.05,.22),(-.67,-.0,1.24),(230,226,214));return C((-.5,-3.2,1.8),(.10,-2.7,1.90),(.05,.8,1.6),(.12,.9,1.75),51,47,4,-2),ROOM
def s15(S,t,u):
    canteen(S);h=t>.80;tv(S,(.86,2.05,2.52),.95,'guy',tvguy);sh=.03*sn(t*60)*h;bloke(S,'grd',(-.10+sh,.80,.10 if not h else .22),lp(24,0,ea((t-.7)*6)),eyes='open' if not h else 'wide',gaze=(.8,.7) if not h else (0,0),brow='flat' if not h else 'angry',mouth='flat' if not h else 'o',hl=(-.38,-.58,1.10) if not h else (-.52,-.30,2.0+.05*sn(t*22)),hr=(.20,-.60,1.40) if not h else (.52,-.30,2.0-.05*sn(t*22)));roll_(S,(.06,.12,1.50) if not h else (.06+.9*(t-.80),-.3,1.5+3.0*(t-.80)-5*(t-.80)**2),1.15,R=ry(-8+(t-.80)*500*h))
    if h:[S.box((.09+.03*(i%3),.05,.07),(.0+rnd(i)*1.3*(t-.80)*2,-.35-.5*(t-.80),1.95+(.4+1.0*random.Random(i).random())*(t-.80)*2.4-4.0*(t-.80)**2),(214,156,84),ry(i*50+t*300),flag=2) for i in range(12)]
    return C((.4,-3.0,1.7),(0,-2.1 if h else -2.7,1.90),(.05,.8,1.65),(0,.8,1.80),49,46,-3,4),ROOM
def s16(S,t,u):
    checkpoint(S,t,0,.9);h=t>.80;bloke(S,'grd',(-.80,.15,0),lp(20,168,0) if 0 else 22,eyes='half',gaze=(.7,0),brow='flat',mouth='flat',hr=(.34,-.40,1.0));L=(('gra',.10,1.75),('dad',.78,1.85),('tee',.45,2.7))
    for i,(w,x,y) in enumerate(L):v=ea((t-.18*i)*1.4);bloke(S,w,(x,lp(y+2.6,y,v),0),-x*6,hat=None if w=='gra' else '',walk=t*1.7 if v<.98 else None,eyes='happy' if h else 'open',brow='up',mouth='smile',hr=(.36,-.26,1.95+.06*sn(t*13)) if h and i==0 else None)
    return C((-.4,-3.7,1.5),(.02,-3.3,1.75),(0,1.2,1.5),(0,1.2,1.62),53,49,4,-2),NGT
BIG=[(CROWD[(i*7)%10],-2.2+.72*(i%7)+.30*((i//7)%2),1.75+.72*(i//7)) for i in range(28)]
def s17(S,t,u):
    checkpoint(S,t,0,.9);bloke(S,'grd',(-.62,.05,0),10,eyes='wide',gaze=(0,0),brow='worried',mouth='o' if t<.9 else 'wob',sweat=3,hl=(-.34,-.40,1.05),hr=(.34,-.40,1.05))
    for i,(w,x,y) in enumerate(BIG):bloke(S,w,(x,y+(.9 if t<.12 else 0)*0,hop(t+i*.17,.09)),-x*4,hat=None if w=='gra' else '',eyes='open' if i%3 else 'happy',brow='up',mouth='o' if int(t*4.5+i*.3)%2 else 'grin',hr=(.38,-.22,2.0+.10*sn(t*14+i)) if i%2==0 else None)
    [sign(S,(x,y,z+.07*sn(t*9+x)),s,R=ry(6*sn(t*7+x*3))) for x,y,z,s in((-.9,2.3,3.0,'OPEN UP'),(.85,2.4,3.05,'NOW!'))];return C((-.1,-2.6,1.6),(.2,-4.0,3.5),(-.2,1,1.62),(0,2.0,1.72),48,55,-3,3),NGT
def s18(S,t,u):
    office(S,(120,132,116));desk(S,.05);n=min(30,int(t/1.75*31));card(S,(.62,2.30,3.25),.95,.78,('cll',n),(250,244,226),lambda im,d:(txt(im,'CALLS',.5,.20,int(im.width*.18)),txt(im,str(max(1,n)),.5,.62,int(im.width*.44),(190,50,46))));bloke(S,'grd',(-.20,.75,.12),4,eyes='wide',gaze=(.6*sn(t*7),0),brow='worried',mouth='o' if int(t*9)%2 else 'wob',sweat=3,hr=(.40,-.20,1.88),hl=(-.60,-.36,1.5+.18*sn(t*12)));handset(S,(.20,.44,2.08),ry(82));phone(S,(-.70,-.06,1.06),1,0,t);S.limb((-.5,-.05,1.15),(.16,.30,1.78),.02,(30,28,36));[S.box((.9*(.6+.4*random.Random(i).random()),.04,.5),(-2.4+.9*i,2.32,2.1),(40,50,86),flag=1) for i in range(0)];return C((-.6,-3.0,2.0),(.05,-2.6,1.85),(0,.7,1.6),(.05,.8,1.75),50,46,-5,4),ROOM
def s19(S,t,u):
    h=t>.86;[S.box((4.5,.1,6),(x,2.4,3),c,ink=False,jit=0) for x,c in((-2.25,(150,104,70)),(2.25,(110,124,110)))];S.box((.12,1.6,6),(0,1.6,3),(250,246,236));S.box((9,8,.06),(0,-1,-.03),(100,84,72),ink=False,jit=0);bloke(S,'bss',(-.56,.85,0),6,eyes='half',gaze=(.5,0),brow='angry',mouth=talk(t,9) if t<1.4 else 'smirk',hl=(-.44,-.30,1.78),hr=(.30,-.44,1.05));handset(S,(-.96,.52,1.98),ry(-82));bloke(S,'grd',(.58,.85,0),-6,eyes='open' if not h else 'wide',gaze=(-.5,0) if not h else (0,0),brow='worried' if not h else 'angry',mouth='flat' if not h else 'frown',hr=(.40,-.22,1.86));handset(S,(.98,.48,2.04),ry(82));return C((0,-3.6,1.6),(.16,-2.9,1.80),(0,.8,1.60),(.14,.8,1.72),51,46,-3,3),ROOM
def s20(S,t,u):
    o=ea((t-2.10)*1.5);checkpoint(S,t,o,.9);f=t>1.75
    for i,(w,x,y) in enumerate(BIG[:21]):bloke(S,w,(x,y+.25,0),-x*4,hat=None if w=='gra' else '',eyes='open' if t<2.5 else 'wide',brow='flat' if t<2.5 else 'up',mouth='flat' if t<2.5 else 'o')
    bloke(S,'grd',(.30,.05,0),0,eyes='closed' if .75<t<1.55 else 'open',gaze=(0,0) if t>1.5 else (-.5,-.4),brow='worried' if t<1.6 else 'flat',mouth='flat',hr=(.30,-.36,.95) if t<1.72 else (.46,-.30,2.05) if t<2.4 else (.40,-.40,1.05),hl=(-.32,-.36,.95),head=(0,8 if t<1.5 else 0,0));bloke(S,'gr2',(-1.02,.10,0),14,eyes='wide' if t>1.9 else 'open',gaze=(.8,0),brow='up',mouth='o' if t>1.9 else 'flat')
    return lambda u_,q:(mixp((.6,-3.6,1.5),(.22,-2.7,1.78) if q<2.0 else (.0,-3.7,1.9),ea(q/1.9) if q<2.0 else 1) if q<2.0 else mixp((.22,-2.7,1.78),(.0,-3.9,2.0),ea((q-2.0)/1.4)),mixp((.1,1,1.5),(.26,.2,1.72),ea(q/1.9)) if q<2.0 else mixp((.26,.2,1.72),(0,1.4,1.75),ea((q-2.0)/1.4)),lp(50,43,ea(q/1.9)) if q<2.0 else lp(43,52,ea((q-2.0)/1.4)),0),dict(NGT,col=(.94,.88,.82),amb=(.31,.33,.47))
# ---------------- the party
def s21(S,t,u):
    checkpoint(S,t,1,.9);confetti(S,t)
    for i,(w,x,y) in enumerate(BIG):
        yy=y+1.6-t*2.3;yy=yy if yy>-1.6 else yy+5.2;bloke(S,w,(x*.86,yy,hop(t+i*.17,.10,3)),-x*4,hat=None if w=='gra' else '',walk=t*2.2+i*.3,amp=36,eyes='happy' if i%2 else 'wide',brow='up',mouth='grin',hr=(.42,-.22,2.05+.1*sn(t*13+i)) if i%2 else None,hl=(-.42,-.22,2.05+.1*sn(t*12+i)) if i%3==0 else None) if abs(x*.86)>.0 else None
    return C((0,-3.4,1.2),(.3,-4.3,3.6),(0,1,1.7),(0,1.8,1.6),53,54,5,-4),PARTY
def s22(S,t,u):
    nightsky(S,(44,40,86));blocks(S,9,(96,80,110));h=t>.80;confetti(S,t)
    if not h:q=ea(t*2.4);bloke(S,'gra',(lp(-1.2,-.30,q),.75,hop(t,.05)),36*q,eyes='closed' if q>.9 else 'happy',mouth='grin',brow='up',hr=(.60,-.44,1.25),hl=(.10,-.56,1.10));bloke(S,'pnk',(lp(1.2,.30,q),.80,hop(t,.05)),-36*q,eyes='closed' if q>.9 else 'happy',mouth='grin',brow='up',hl=(-.60,-.44,1.25),hr=(-.10,-.56,1.20))
    else:
        S.box((3.2,.7,.10),(0,.05,1.05),(120,76,48));S.box((3.1,.6,1.0),(0,.08,.5),(150,98,62));[bloke(S,w,(x,.80,hop(t+x,.06)),-x*10,hat='',eyes='happy',brow='up',mouth='grin',hr=(.36,-.52,1.55+.10*sn(t*9+x)),hl=(-.40,-.50,1.10)) for w,x in(('mul',-.72),('dad',.02),('trn',.76))];[beer(S,(x+.34,.20,1.55+.10*sn(t*9+x)),1.05) for x in(-.72,.02,.70)];[beer(S,(-1.0+.5*i,-.12,1.10),.9) for i in range(5)]
    return C((-.4,-3.3,1.5),(.03,-2.8,1.75),(0,.8,1.5),(0,.8,1.68),51,47,-4,3),PARTY
def s23(S,t,u):
    nightsky(S,(44,40,86));blocks(S,9,(96,80,110));[trabi(S,(((-2.8+2.1*i-t*(1.7+.3*j)+6)%8.4)-4.2,2.6+1.5*j,0),t,((170,200,206),(236,214,160),(200,120,96),(160,190,150))[(i+j)%4]) for j in range(3) for i in range(4)];x=1.5-1.75*t;trabi(S,(x,.75,0),t,(250,226,170),0,1.12)
    [bloke(S,w,(x+dx,.95,.42+hop(t,.05,4)),-10,hat=None if w=='gra' else '',legs=False,eyes='happy',brow='up',mouth='grin',hr=(.44,-.20,2.05+.1*sn(t*14)) if w!='mul' else None,hl=(-.44,-.20,2.05+.1*cs(t*14)) if w=='mul' else None) for w,dx in(('mul',.05),('gra',.62))];confetti(S,t,20);return C((.7,-4.0,1.0),(-.3,-3.9,1.6),(.3,1,1.15),(-.35,1,1.42),52,49,-5,4),PARTY
def s24(S,t,u):
    office(S,(150,170,186));card(S,(0,2.32,3.05),1.5,.50,'bnk',(60,100,150),lambda im,d:txt(im,'WELCOME',.5,.54,int(im.width*.18),(250,246,236)));S.box((3.4,.7,.10),(0,.55,1.10),(206,196,170));S.box((3.3,.6,1.05),(0,.58,.52),(120,140,160));h=t>.80;bloke(S,'ins',(-.05,1.35,.10),0,hat='',eyes='happy',brow='up',mouth='smile',hr=('w',(.16,.50,1.45+.10*abs(sn(t*9)))),hl=('w',(-.50,.55,1.30+.10*abs(cs(t*9)))));[bloke(S,w,(x,-.55,-.52),180-x*16,hat='' if w!='gra' else None,hr=(.40,-.40,1.75+.10*sn(t*12+x)),hl=(-.40,-.40,1.75+.10*cs(t*12+x))) for w,x in(('dad',-.72),('gra',.10),('mul',.90))];[mark100(S,((-1)**i*(.42+.7*random.Random(i).random()),-.1+.5*random.Random(i*3).random(),1.35+1.5*((t*.9+random.Random(i*7).random())%1)),.62,ry(50*sn(t*4+i))@rx(20)) for i in range(5 if not h else 16)];return C((.6,-3.6,2.5),(0,-3.1,2.25),(0,.8,1.60),(0,.8,1.68),52,48,-3,2),SHOP
def s25(S,t,u):
    S.box((9,.1,6),(0,2.5,3),(214,226,214),ink=False,jit=0);S.box((9,8,.06),(0,-1,-.03),(190,184,172),ink=False,jit=0);h=t>.80
    for j in range(3):S.box((4.4,.5,.08),(0,2.2,1.0+.75*j),(176,140,100));[banana(S,(-1.7+.55*i,2.0,1.36+.75*j),.9,ry(12*rnd(i+j*9))) for i in range(7) if not(h and (i+j)%2)]
    if h:[banana(S,(-1.3+2.6*random.Random(i).random(),1.5+.3*random.Random(i*5).random(),3.9-((t-.8)*2.6+random.Random(i*3).random()*2.2)%3.0),.8,ry(i*50+t*260)) for i in range(9)]
    [bloke(S,w,(x,.70+.1*abs(x),hop(t+x,.06)),-x*12,hat=None if w=='gra' else '',eyes='wide' if not h else 'happy',brow='up',mouth='o' if not h else 'grin',hl=(-.30,-.54,1.28),hr=(.30,-.54,1.28)) for w,x in(('dad',-.56),('gra',.58))];[banana(S,(x,.08+.1*abs(x),1.22+hop(t+x,.06)),1.05,ry(10*sn(t*6+x))) for x in(-.56,.58)];return C((-.5,-3.2,1.6),(0,-2.7,1.72),(0,.8,1.5),(0,.8,1.72),50,47,4,-3),SHOP
def s26(S,t,u):
    nightsky(S,(44,40,86));blocks(S,13,(80,72,110));berlinwall(S,2.2,-4.8,9,1,2.3,k0=2);L=(('pnk',-1.25),('mul',-.62),('gra',.02),('dad',.66),('trn',1.30))
    for i,(w,x) in enumerate(L):q=sn(t*2*math.pi*1.125+i*math.pi);bloke(S,w,(x+.05*q,2.2,2.55+hop(t+i*.22,.20)),16*q,eyes='happy',brow='up',mouth='grin',hr=(.44,-.20,1.95+.22*q),hl=(-.44,-.20,1.95-.22*q),lean=(0,9*q))
    [bloke(S,w,(x,.6,-.62+hop(t+x,.10)),180,hat='',hr=(.40,-.2,2.1+.1*sn(t*12+x)),hl=(-.40,-.2,2.1+.1*cs(t*12+x))) for w,x in(('wrk',-.85),('tee',.0),('mom',.88))];confetti(S,t,30,1.0,5.2);return C((-.9,-4.4,1.3),(.3,-4.2,2.9),(0,2,2.5),(0,2,2.75),54,51,-6,5),PARTY
def s27(S,t,u):
    nightsky(S,(44,40,86));h=t>.80;p=(t*2.25)%1;sw=ea(p*2.2) if p<.5 else 1-ea((p-.5)*2);[slab(S,(-3.6+1.2*i,1.9,0),0,i+4,1,3.3,crack=1 if i==3 and t>.5 else 0) for i in range(7)];a=lp(-75,40,sw);R=ry(0)@rx(0);bloke(S,'mul',(-.55,.75,0),28,eyes='open',gaze=(.6,0),brow='angry',mouth='grin',hr=('w',(lp(-.55,.05,sw),lp(.15,1.05,sw),lp(2.25,1.75,sw))),hl=(-.44,-.40,1.15));hammer(S,(lp(-.62,.22,sw),lp(.10,1.52,sw),lp(2.72,1.86,sw)),ry(lp(-40,60,sw)),1.05)
    if t>.40:
        for i in range(14):r=random.Random(i);v=((t*1.6+r.random())%1);S.box((.10+.14*r.random(),.10,.09+.10*r.random()),(.30+rnd(i)*.9*v,1.6-1.3*v,1.85+1.0*v-2.6*v*v),(196,194,188),ry(i*50+t*300))
    if h:S.box((.62,.08,.70),(.32,1.74,1.80),(20,24,50),ry(20));bloke(S,'gr2',(.32,2.7,.04),0,eyes='open',brow='up',mouth='o');bloke(S,'pnk',(.98,.95,0),-30,eyes='happy',brow='up',mouth='grin',hl=(-.40,-.40,1.9+.1*sn(t*12)),hr=(.40,-.30,1.1))
    return C((.6,-3.2,1.4),(.10,-2.7,1.78),(0,1.2,1.6),(.10,1.2,1.75),52,47,5,-5),PARTY
def s28(S,t,u):
    checkpoint(S,t,1,1.9);h=t>.80;[bloke(S,w,(x,3.4,hop(t+x,.09)),-x*5,hat='',eyes='happy',brow='up',mouth='grin',hr=(.42,-.2,2.05+.1*sn(t*12+x))) for w,x in(('dad',-.5),('trn',.4),('tee',1.2))];bloke(S,'grd',(.0,.75,0),0,eyes='open' if not h else 'closed',gaze=(.8*sn(t*6),0),brow='worried' if not h else 'up',mouth='wob' if not h else 'smile',sweat=3*(not h),hl=(-.34,-.40,1.0) if not h else (-.50,-.26,1.55),hr=(.34,-.40,1.0) if not h else (.50,-.26,1.55));confetti(S,t,18,1.6) if h else None;return C((-.4,-3.3,1.5),(0,-2.55,1.78),(0,.8,1.55),(0,.8,1.72),50,45,-3,2),NGT
def s29(S,t,u):
    bg(S,(180,200,216),16);S.box((60,.1,24),(0,16.02,30.9),(180,200,216),ink=False,jit=0,flag=1);S.box((44,34,.1),(0,8,-.05),(150,160,130),ink=False,jit=0);blocks(S,13,(166,160,160),0);[S.box((.5+.4*random.Random(i).random(),.4,.3+.3*random.Random(i*3).random()),(-3+.75*i,3.4+.5*rnd(i),.15),CONC,rz(i*31)) for i in range(9)];S.box((.30,.34,1.15),(-1.0,1.6,.57),(120,124,130));S.box((.5,.09,.15),(-.70,1.42,1.08),(250,246,236),ry(28));S.box((.24,.10,.155),(-.66,1.41,1.06),(206,58,50),ry(28));h=t>.86
    bloke(S,'grd',(.15,.80,0),0,eyes='open',gaze=(-.9,0) if t<.5 else (.9,0) if not h else (0,0),brow='up' if h else 'flat',mouth='flat',hl=(-.36,-.52,1.05),hr=(.36,-.52,1.05));S.box((.62,.40,.42),(.15,.15,1.10),(196,150,96));S.limb((.02,.12,1.30),(-.04,.10,1.62),.04,(90,130,80));[S.box((.12,.10,.12),(-.04+.09*sn(a),.10,1.62+.09*cs(a)),(120,170,100),ry(math.degrees(a))) for a in(0,2,4)];S.box((.20,.06,.28),(.30,.12,1.42),(250,246,236),ry(10));S.box((.9,.03,.5),(.9,1.9,2.4),(250,246,236),ry(5)) if 0 else None
    [S.box((.30,.10,.05),(1.4-.9*t-.3*i,2.6,3.5+.15*i+.1*sn(t*8+i)),(90,90,100),ry(20*sn(t*16+i)),flag=2) for i in range(3)];return C((.4,-3.4,1.4),(0,-3.0,1.68),(0,.8,1.55),(.02,.8,1.62),51,47,3,-2),DAY_
def s30(S,t,u):
    h=t>.80;[S.box((4.5,.1,6),(x,2.4,3),c,ink=False,jit=0) for x,c in((-2.25,(206,160,120)),(2.25,(120,132,116)))];S.box((.12,1.6,6),(0,1.6,3),(250,246,236));S.box((9,8,.06),(0,-1,-.03),(110,90,76),ink=False,jit=0);S.box((.62,.05,.72),(-1.0,2.32,2.65),(255,226,160),flag=1);bloke(S,'sis',(-.56,.85,0),6,eyes='open' if not h else 'happy',gaze=(.4,0),brow='up',mouth=talk(t,8) if t<1.35 else 'smile',hl=(-.42,-.28,1.74));handset(S,(-.92,.52,1.90),ry(-82));bloke(S,'grd',(.58,.85,0),-6,eyes='open' if not h else 'closed',gaze=(-.4,-.5),brow='worried',mouth='flat' if not h else 'smile',hr=(.40,-.22,1.86),sweat=0);handset(S,(.98,.48,2.04),ry(82))
    if h:v=((t-.80)*1.1)%1;S.box((.07,.03,.11),(.46,.55,1.92-.35*v),(150,206,240),flag=2)
    return C((0,-3.6,1.6),(.10,-2.9,1.78),(0,.8,1.60),(.10,.8,1.70),51,46,3,-2),ROOM
def s31(S,t,u):
    pressroom(S,.80);presstable(S,.2,2);h=t>.80;[paper(S,(-1.0+.5*i,.10+.04*i,1.09+.01*i),.42,rz(23*i-40)@rx(-86),'note') for i in range(5)];k=ea((t-.62)*3.2);paper(S,(lp(.1,0,k),lp(.05,-.75,k),lp(1.12,1.74,k)),lp(.42,1.15,k),rx(lp(-86,-4,k))@ry(4*sn(t*3)),'note',1 if t>.86 else 0);return C((.6,-3.2,2.3),(0,-2.7,1.80),(0,.2,1.25),(0,.0,1.60),50,46,-5,2),PRS
def s32(S,t,u):
    T=4*60/135.;v=t-T
    if t<T:
        room(S,.9,(170,140,110));h=t>.62;S.box((1.7,.26,.95),(0,1.45,.70),(134,94,112));bloke(S,'spk',(0,.80,0),0,eyes='open' if not h else 'wide',gaze=(0,-.7) if not h else (0,0),brow='flat' if not h else 'up',mouth='flat' if not h else 'o' if t<1.2 else 'wob',sweat=3*h,hl=(-.36,-.60,1.30),hr=(.36,-.60,1.30));paper(S,(0,.06,1.22),.62,rx(-20),'note',1);S.box((2,.1,2),(0,-9,0),INK)
    else:
        nightsky(S);blocks(S,13);w=lp(0,4,ea(v/1.6))*sn(v*30);[slab(S,(-3.6+1.2*i,2.4,0),0,i,1,3.4) for i in(0,1,5,6)];[slab(S,(-1.2+1.2*i,2.4,0),w*(1 if i==1 else .6),i+2,1,3.4,crack=1 if v>.5 else 0) for i in range(3)];bloke(S,'gr2',(.55,.9,0),lp(0,-150,ea((v-.35)*2.4)),eyes='open',brow='up',mouth='o')
        [S.box((.12,.10,.10),(rnd(i)*1.2,2.0,3.2-2.6*(((v*1.1)+random.Random(i).random())%1)),(196,194,188),ry(i*40+t*200)) for i in range(8)] if v>.4 else None
    def cam_(u_,q):
        if q<T:return C((.3,-3.1,1.7),(0,-2.3,1.68),(0,.7,1.55),(0,.7,1.62),49,45,3,-2)(q/T,q)
        return C((0,-4.4,1.9),(.5,-3.8,.95),(0,2.2,1.7),(0,2.2,1.98),50,56,2,-5)((q-T)/T,q)
    return cam_,ROOM if t<T else NGT
