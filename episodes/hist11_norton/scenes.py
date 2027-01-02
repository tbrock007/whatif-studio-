"""Emperor Norton : every shot. f(S,t,u) draws the scene at pose time t and returns camera(real u,real t) and light"""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../kit/paper'))
from sanfran import *
DAYL=dict(light=(-2.2,-3.8,5.4),col=(1.04,.98,.84),amb=(.46,.46,.50),ext=8.);HOT=dict(light=(-2.0,-3.8,5.4),col=(1.16,.98,.70),amb=(.44,.40,.40),ext=8.);EVE=dict(light=(-2.0,-3.6,5.0),col=(1.0,.74,.54),amb=(.40,.34,.44),ext=8.);GREY=dict(light=(-2.0,-3.8,5.2),col=(.78,.80,.90),amb=(.38,.40,.48),ext=8.);ROOM=dict(light=(-1.8,-3.6,4.4),col=(1.04,.90,.70),amb=(.40,.37,.40),ext=6.);CNDL=dict(light=(-1.4,-3.2,3.6),col=(.98,.78,.52),amb=(.30,.28,.34),ext=6.)
def C(a,b,la,lb=None,f=44,f2=None,r=0,r2=None,e=ea):
    lb=la if lb is None else lb;f2=f if f2 is None else f2;r2=r if r2 is None else r2
    return lambda u,t:(mixp(a,b,e(u)),mixp(la,lb,e(u)),lp(f,f2,e(u)),lp(r,r2,e(u)))
def talk(t,s=8):return 'o' if int(t*s)%2 else 'flat'
HB=2*BT-.06
def hit(t,b=0):return math.exp(-max(0,(t/BT-b)%1)*5)                       # 1 on the beat, falls away
def pop(t,a,k=6):return max(.01,bk((t-a)*k))
# ---------------- hook
def h1(S,t,u):
    street(S,t,7);folk(S,t,[('tm2',-1.75,2.9),('tw1',-.62,3.1),('tm3',.70,3.0),('tw2',1.80,2.9)],eyes='wide',brow='up',mouth='o',hl=(-.3,-.5,1.1));[salute(S,w,(x,1.05,0),-x*9,1,eyes='wide',brow='up',mouth='flat',gaze=(-x*.5,0)) for w,x in(('pcp',-.96),('pc2',.96))]
    norton(S,(0,.55,0),0,tap=.5*max(0,sn(t*math.pi/BT)),head=(0,-4,0));return C((-.45,-4.1,.75),(.1,-3.6,1.35),(0,.8,1.72),(0,.7,1.82),53,50,-4,2),DAYL
def h2(S,t,u):
    newsroom(S);k=min(1,t*3.2);bloke(S,'edi',(.72,1.2,0),-20,eyes='wide' if t>.35 else 'half',gaze=(-.6,-.2 if t<.9 else .1),brow='up' if t>.35 else 'flat',mouth='o' if t>.35 else 'flat',hl=(-.3,-.5,1.12),hr=(.3,-.5,1.12));table3(S,.45,.35,2.3)
    bloke(S,'nor',(-.72,.72,0),24,eyes='half',gaze=(.7,0),brow='sly',mouth=talk(t,7),hr=('w',(-.16,.16,lp(1.9,1.14,ea(k)))),hl=(-.5,-.3,1.0));R=rz(-6)@rx(-84) if k>=1 else rx(-40);S.box((.52,.02,.66),(.20,.16,lp(1.9,1.09,ea(k))),(250,246,232),R,front=img('dec',.52,.66,(250,246,232),lambda im,d:(txt(im,'I AM EMPEROR',.5,.16,int(im.width*.14)),[d.line([(.12*im.width,(.32+.1*i)*im.height),(.88*im.width,(.32+.1*i)*im.height)],fill=(120,114,110),width=9) for i in range(5)]),7,800))
    return C((.4,-3.5,1.9),(-.1,-3.2,1.8),(-.06,.8,1.68),(-.06,.8,1.74),51,48,4,-2),ROOM
def h3(S,t,u):
    S.box((9,.1,8),(0,2.4,3),(196,64,60),ink=False,jit=0);[S.box((.62,.12,8),(-3.1+1.24*i,2.36,3),(246,240,226),ink=False) for i in range(6)];[S.box((.10,.03,1.6+.5*(i%2)),(1.35*cs(a),1.9,2.1+1.35*sn(a)),GLD,ry(90-math.degrees(a)),top=.3,flag=1) for i,a in enumerate([j*.393+.25*t for j in range(16)])]
    norton(S,(0,.6,0),0,tap=.25*hit(t),eyes='wide' if .2<t%1.0<.5 else 'half',mouth='grin' if t>.9 else 'smirk',hl=(-.80,-.30,2.25+.08*hit(t)) if t>.2 else None,head=(0,-5,0));return C((.2,-2.9,1.35),(-.05,-1.9,1.86),(0,.5,1.95),(0,.5,2.16),48,42,3,-3),HOT
def h4(S,t,u):
    newsroom(S);a=.12;k=pop(t,a,6);bloke(S,'edi',(.62,1.55,0),-10,eyes='wide',gaze=(-.3,-.5),brow='worried',mouth='wob',sweat=2,hl=(-.3,-.5,1.2),hr=(.3,-.5,1.2));bloke(S,'nor',(-.72,1.5,0),10,eyes='half',gaze=(.3,-.4),brow='sly',mouth='grin' if t>.9 else 'smirk',hl=(-.3,-.5,1.1),hr=(.2,-.5,1.1));table3(S,.9,0,3.0,1.0)
    if t>a-.05:news(S,(0,.10,1.02),'EMPEROR|NORTON I','HE SAYS SO HIMSELF',1.02*min(1.06,k),rz(-4*(1-min(1,k)))@ry(-4+30*(1-min(1,k))),pic=1)
    return C((-.2,-3.2,1.95),(.05,-2.8,1.9),(0,.5,1.5),(0,.5,1.5),53,51,-3,2),ROOM
# ---------------- 1. the first orders
def s1(S,t,u):
    street(S,t,7);y=lp(1.9,.45,u);folk(S,t,[('tm1',-1.15,1.6,24),('tw2',-1.55,2.6,20),('tm3',1.15,1.7,-24),('tw1',1.6,2.7,-20)],eyes='wide',gaze=(0,0),brow='up',mouth='o',hl=(-.3,-.5,1.1));norton(S,(0,y,0),0,tap=.4*max(0,sn(t*math.pi/BT)),walk=t/(2*BT),amp=26,hl=(-.5,-.3,1.25) if t<HB else (-.52,-.44,2.05));return C((.7,-3.9,1.0),(-.3,-3.5,1.5),(0,1.0,1.7),(0,.8,1.75),52,50,5,-3),DAYL
def s2(S,t,u):
    bay(S,t,oc=0);S.box((40,16,.1),(0,2,-.05),(150,112,80),ink=False,jit=0);[S.box((40,.05,.02),(0,-4+.6*i,.01),(112,80,58),ink=False) for i in range(12)];[S.limb((x,7.5,0),(x,7.5,5.4),.16,(110,76,54)) for x in(-2.2,1.6)];[S.box((1.7,.05,1.1),(x,7.4,z),(246,240,226),top=.85) for x in(-2.2,1.6) for z in(3.0,4.3)];S.box((6.5,1.4,1.0),(-.3,7.6,.5),(120,70,56),top=1.1)
    h=t>HB;sack=lambda p,R=None,s=1.:S.box((.72*s,.44*s,.50*s),p,(226,206,164),R,front=img('rice',.72,.50,(226,206,164),lambda im,d:txt(im,'RICE',.5,.55,int(im.width*.30),(150,60,50)),8),top=.9)
    bloke(S,'nob',(0,.75,0),0,eyes='happy' if not h else 'wide',gaze=(0,0 if t<1.3 else .5),brow='up' if not h else 'worried',mouth='grin' if not h else 'wob',sweat=0 if not h else 4,hl=(-.5,-.34,1.6) if not h else (-.3,-.36,1.95),hr=(.5,-.34,1.6) if not h else (.3,-.36,1.95))
    for i in range(3 if not h else 9):
        x,z,y=((-1.15,.26,1.3),(-1.10,.76,1.35),(1.15,.26,1.3),(1.1,.76,1.3),(-1.2,1.26,1.4),(1.15,1.26,1.4),(-.55,.26,.35),(.58,.26,.38),(.0,.20,.05))[i];a=max(0,1-(t-HB-.05*(i-3))*5) if i>2 else 0;sack((x,y,z+3*a),ry(5*rnd(i)+40*a))
    if h:[S.box((.05,.04,.05),(-1.5+3*random.Random(i).random(),.2+.8*random.Random(i+50).random(),3.4-((t-HB)*3.2+random.Random(i+9).random()*3.4)%3.4),(252,250,240),flag=2,lw=3) for i in range(70)]
    k=pop(t,HB if h else 0,7);word(S,(.64,.9,2.98),.80*min(1.08,k),.50*min(1.08,k),'36c' if not h else '3c',CREAM if not h else (206,58,50),INK if not h else (255,246,226),ry(6))
    return C((-.5,-3.5,1.5),(.15,-3.3,1.8),(0,.8,1.6),(.05,.8,1.68),50,50,-4,3),DAYL
def s3(S,t,u):
    street(S,t,7);h=t>HB;folk(S,t,[('tm4',-1.45,2.5),('tw3',1.55,2.6)],eyes='open',brow='up');norton(S,(-.58 if h else 0,.95 if h else .65,0),10 if h else 0,eyes='half',gaze=(.5,0) if h else (0,0),mouth=talk(t,8) if not h else 'smirk',hl=(-.34,-.66,1.44) if not h else (-.3,-.45,1.9),tap=.3*hit(t))
    if not h:S.box((.50,.02,.68),(-.16,-.10,1.42),(250,246,232),rx(-10),front=img('dec2',.50,.68,(250,246,232),lambda im,d:[d.line([(.12*im.width,(.14+.1*i)*im.height),(.88*im.width,(.14+.1*i)*im.height)],fill=(120,114,110),width=9) for i in range(8)],7,700))
    else:k=min(1.06,pop(t,HB,7));S.limb((.50,.42,0),(.50,.42,2.5),.09,(110,76,54));word(S,(.50,.30,1.95),.98*k,.96*k,'CONGRESS:|FIRED',CREAM,(190,46,42),ry(3+6*(1-k)))
    return C((.5,-3.5,1.4),(.05,-3.1,1.75),(0,.8,1.75),(.10,.7,1.82),49,48,4,-2),DAYL
def s4(S,t,u):
    congress(S);h=t>HB;L=(('sn1',-.84,1.0),('sn2',.0,1.3),('sn3',.84,1.0))
    for i,(w,x,y) in enumerate(L):
        g=(0,0) if h and .15<t-HB<.75 else (0,.6);bloke(S,w,(x,y,-.25),-x*8,eyes=('half','open','half')[i],gaze=g,brow='flat',mouth='flat',hl=(-.24,-.52,1.16),hr=(.24,-.52,1.16) if i!=1 or not h else (.10,-.46,1.72));S.box((.80,.62,.08),(x,y-.62,.84),(150,96,64));S.box((.74,.10,.82),(x,y-.86,.42),(118,74,52));(i!=1) and S.box((.34,.02,.44),(x-.06,y-.60,1.02),(250,246,232),rx(-50))
    if h:S.box((.13,.13,.13),(.10,.80,1.50),(250,248,240),top=1.15);S.box((.20,.20,.03),(.10,.80,1.41),(250,248,240))
    f=min(1,t*1.5);S.box((.62,.02,.44),(lp(-1.6,0,f),lp(-.1,.30,f),lp(2.8,1.02,f)),CREAM,rx(-35*f)@ry(50*(1-f)-5),front=img('fired',.62,.44,CREAM,lambda im,d:txt(im,'FIRED',.5,.5,int(im.width*.30),(190,46,42)),7,700));return C((.3,-3.5,1.9),(0,-3.2,1.78),(0,.9,1.48),(0,.9,1.48),52,51,3,0),ROOM
def s5(S,t,u):
    street(S,t,7);h=t>HB;S.limb((1.35,2.4,0),(1.35,2.4,3.6),.08,(110,76,54));[S.box((1.1,.03,.13),(1.92+.03*sn(t*6+i),2.38,3.5-.13*i),(200,60,58) if i%2==0 else (246,240,226)) for i in range(6)];S.box((.44,.05,.40),(1.60,2.36,3.37),(60,80,130));norton(S,(-.62,.85,0),22,gaze=(.7,0),mouth='yell' if int(t*7)%2 else 'o',brow='angry',eyes='open',hl=(-.3,-.4,1.1)) if not h else None
    if h:r=bloke(S,'nor',(-.66,.85,0),24,gaze=(.6,0),mouth='yell' if int(t*7)%2 else 'grin',brow='angry',eyes='open',hr=('w',(.0,.10,2.10)),hl=(-.5,-.2,1.0));a=r['R'][0];cane(S,a-A([.18,0,.05]),a+A([.95,-.10,.42]))
    bloke(S,'sol',(.78,1.05,0),-20,eyes='wide' if h else 'open',gaze=(-.4,.5) if not h else (0,0),brow='worried' if h else 'flat',mouth='flat' if not h else 'wob',hl=(-.12,-.56,1.42),hr=(.22,-.56,1.42),sweat=2 if h else 0);S.box((.44,.02,.56),(.56,.36,1.52),(250,246,232),rz(-20)@rx(-12),back=img('ord',.44,.56,(250,246,232),lambda im,d:[d.line([(.12*im.width,(.14+.12*i)*im.height),(.88*im.width,(.14+.12*i)*im.height)],fill=(120,114,110),width=9) for i in range(7)],7,700))
    return C((-.5,-3.5,1.35),(.1,-3.2,1.75),(0,.8,1.7),(.05,.8,1.78),50,49,-4,3),HOT
def s6(S,t,u):
    S.box((9,.1,6),(0,2.6,3),(150,170,150),ink=False,jit=0);S.box((9,10,.06),(0,0,-.03),(140,100,72),ink=False,jit=0);[S.box((.20,.03,6),(-3.2+.64*i,2.54,3),(136,156,136),ink=False) for i in range(11)];S.box((.9,.06,1.1),(1.3,2.5,2.7),(100,70,52));S.box((.76,.07,.96),(1.3,2.48,2.7),(180,210,224),flag=1);S.box((.52,.05,.62),(-1.4,2.5,2.5),CREAM,front=img('gone',.52,.62,CREAM,lambda im,d:_bst(im,d),7,700))
    h=t>HB;S.box((2.0,.95,.72),(0,.75,.50),(238,238,232),top=1.16);S.box((2.44,1.16,.10),(0,.75,.90),(250,250,246));[S.box((.16,.16,.20),(q*.72,y,.08),GLD) for q in(-1,1) for y in(.45,1.05)];S.limb((1.05,1.1,.9),(1.05,1.1,1.45),.07,GLD);S.limb((1.05,1.1,1.45),(.80,1.0,1.40),.07,GLD)
    bloke(S,'sol',(-.10,.92,-.12),0,legs=False,eyes='closed' if not h else 'half',gaze=(0,0),brow='flat' if not h else 'up',mouth='smile' if not h else 'flat',hl=(-.66,-.16,1.14),hr=(.62,-.22,1.16) if not h else (.42+.10*sn(t*14),-.46,1.62));r=random.Random(2);[S.box((.20+.14*r.random(),)*3,(-.95+1.9*r.random(),.30+.75*r.random(),.95+.06*sn(t*4+i)),(252,252,250),ry(45*r.random()),lw=5) for i in range(26)]
    if h:S.limb((.24+.10*sn(t*14),.34,1.50),(.46+.10*sn(t*14),.40,1.62),.07,(176,120,72));S.box((.24,.12,.10),(.18+.10*sn(t*14),.33,1.44),(240,226,180),ry(-28))
    [S.box((.05+.012*i,.03,.05+.012*i),((-.95,-.72,.66,.84,1.0)[i]+.05*sn(t*3+i),.6,1.1+((t*.5+.37*i)%1)*1.3),(226,240,250),ry(45),flag=2,lw=5) for i in range(5)];return C((.4,-3.3,1.9),(0,-2.7,1.65),(0,.7,1.42),(0,.7,1.48),48,46,3,-2),ROOM
def _bst(im,d):
    from sanfran import _bust;_bust(im,d,.5,.55,.17*im.width)
# ---------------- 2. mexico
def s7(S,t,u):
    S.box((9,.1,6),(0,2.6,3),(120,84,70),ink=False,jit=0);S.box((9,10,.06),(0,0,-.03),(110,76,58),ink=False,jit=0);h=t>HB;S.box((2.5,.12,2.0),(.42,2.35,2.35),(100,66,46));S.box((2.3,.05,1.8),(.42,2.27,2.35),(150,190,206),front=img('mxm',2.3,1.8,(150,190,206),map_mex,9,420),jit=0)
    norton(S,(-.42,.85,0),4 if h else 8,eyes='half',gaze=(0,0) if h else (.4,0),hl=(-.66,-.3,2.0) if h else (-.3,-.5,1.3),sash=(70,130,90) if h else None,mouth='grin' if h else 'smirk',tap=.3*hit(t),head=(0,-4 if h else 0,0))
    if h:k=min(1.06,pop(t,HB,7));word(S,(.16,.02,1.34),1.36*k,.40*k,'PROTECTOR',(70,130,90),(255,246,226),ry(-4))
    return C((-.5,-3.2,1.6),(0,-2.9,1.82),(0,.9,1.85),(0,.9,1.86),49,48,-3,2),ROOM
def s8(S,t,u):
    S.box((9,.1,6),(0,2.6,3),(236,206,150),ink=False,jit=0);S.box((9,10,.06),(0,0,-.03),(176,104,76),ink=False,jit=0)
    for x in(-1.55,1.55):S.box((.9,.12,2.3),(x,2.5,2.2),(244,236,214));S.box((.66,.14,2.1),(x,2.48,2.2),(150,200,222),flag=1,top=.96);S.box((.5,.3,.5),(x,2.1,.9),(196,110,76));[S.box((.10,.10,.6),(x-.16+.16*i,2.1,1.4),(90,140,84),ry(-14+14*i),top=.4) for i in range(3)]
    h=t>HB;bloke(S,'mex',(0,1.05,-.05),0,eyes='half' if h else 'open',gaze=(0,0) if h else (0,.7),brow='sly' if h else 'flat',mouth='flat',hl=(-.31,-.66,1.30 if h else 1.50),hr=(.31,-.66,1.30 if h else 1.50));S.box((.56,.02,.66),(0,.30,1.36 if h else 1.56),(250,246,232),rx(-16),back=(img('mxl',.56,.66,(250,246,232),lambda im,d:None)),front=img('mxl2',.56,.66,(250,246,232),lambda im,d:(txt(im,'YOU ARE',.5,.28,int(im.width*.20)),txt(im,'PROTECTED',.5,.50,int(im.width*.19),(60,120,84)),txt(im,'NORTON I',.5,.78,int(im.width*.13),(120,114,110))),7,800));S.box((2.2,.8,.09),(0,.45,.96),(130,82,54));S.box((2.1,.10,.95),(0,.12,.48),(104,66,46))
    return C((.3,-3.0,1.75),(0,-2.35,1.75),(0,.8,1.66),(0,.8,1.72),48,44,2,0),DAYL
# ---------------- 3. arrested, then saluted
def s9(S,t,u):
    street(S,t,7);h=t>HB;x=lp(1.5,.60,ea(t/.7));norton(S,(-.40,.75,0),6,eyes='half' if not h else 'wide',gaze=(0,0) if not h else (.8,0),brow='sly' if not h else 'up',mouth='smirk' if not h else 'o',hl=None if not h else (-.5,-.4,1.9))
    bloke(S,'pc2',(x,.95,0),-22 if not h else -16,walk=t*1.5 if t<.7 else None,eyes='open',gaze=(-.7,0),brow='angry',mouth='flat' if not h else talk(t,8),hl=('w',(.10,.52,1.60)) if h else None,hr=(.34,-.45,1.5) if h else None)
    if h:S.box((.20,.05,.20),(x+.28,.40,1.56),(200,206,216),ry(45));S.box((.11,.06,.11),(x+.28,.39,1.56),(60,64,76),ry(45))
    folk(S,t,[('tw1',-1.5,2.4,20),('tm1',1.75,2.7,-20)],eyes='wide' if h else 'open',brow='up',mouth='o' if h else 'flat',hl=(-.2,-.44,1.7) if h else None);return C((.5,-3.6,1.5),(.05,-3.2,1.85),(.1,.8,1.70),(.08,.8,1.82),51,49,4,-3),DAYL
def s10(S,t,u):
    street(S,t,7.5,(226,150,104),.9);h=t>HB;j=lambda i:.10*abs(sn(math.pi*t/BT+i*.5));L=[('tm1',-.84,.8),('tw1',0,.55),('tm4',.84,.8),('tw2',-1.45,1.9),('tm3',-.48,1.8),('tw3',.50,1.8),('tm2',1.45,1.9),('tw1',-1.0,2.9),('tm1',0,2.9),('tm4',1.0,2.9)]
    for i,(w,x,y) in enumerate(L):
        up=1.95+.22*abs(sn(math.pi*t/BT+i));r=bloke(S,w,(x,y,j(i)),-x*6,eyes='wide' if i%2 else 'open',gaze=(0,0),brow='angry',mouth='yell' if (i+int(t*6))%2 else 'o',hr=(.40,-.34,up),hl=(-.36,-.45,1.5))
        if i in(0,2):p=r['R'][0];S.limb(p-A([0,0,.2]),p+A([0,0,.42]),.05,(150,104,70));word(S,p+A([-.42 if i==2 else -.12,-.03,.64 if i==2 else .80]),.72,.50,('FREE|NORTON','','LET HIM|GO','','SHAME!')[i],CREAM,(190,46,42),ry(5*sn(t*9+i)))
    return C((-.5,-3.3,1.2),(.3,-3.2,2.0),(0,1.0,1.7),(0,1.0,1.9),54,55,-6,5,),HOT
def station(S):
    S.box((9,.1,6),(0,2.6,3),(150,160,150),ink=False,jit=0);S.box((9,.12,1.3),(0,2.55,.65),(110,122,116));S.box((9,10,.06),(0,0,-.03),(120,100,86),ink=False,jit=0);[S.box((.07,.07,2.6),(1.25+.20*i,2.3,1.3),(70,74,86)) for i in range(6)];S.box((1.2,.10,.10),(1.75,2.3,2.6),(70,74,86));word(S,(.75,2.5,2.95),1.3,.42,'POLICE',(38,54,98),(255,246,226))
def s11(S,t,u):
    station(S);h=t>HB;k=ea((t-HB)*4);bloke(S,'chf',(.66,.95,0),-24,eyes='open' if not h else 'closed',gaze=(-.7,0),brow='worried',mouth=talk(t,8) if not h else 'frown',lean=(0,0) if not h else (-26*k,0) if 0 else (24*k,0),hl=(-.30,-.52,1.2) if not h else (-.10,-.50,1.16),hr=(.30,-.52,1.2) if not h else (.14,-.50,1.16),sweat=3);norton(S,(-.66,.85,0),16,gaze=(.6,0) if not h else (0,0),eyes='half',mouth='frown' if not h else 'smirk',head=(0,-6,0));bloke(S,'pc2',(.15,2.0,0),0,eyes='wide',gaze=(0,-.3),brow='worried',mouth='wob',sweat=3,hl=(-.16,-.50,1.1),hr=(.16,-.50,1.1))
    return C((-.4,-3.4,1.6),(.1,-3.1,1.78),(0,.9,1.68),(0,.9,1.72),51,50,-3,3),ROOM
def s12(S,t,u):
    street(S,t,8);b=t/BT;L=[('pcp',-.98,.75),('pc3',.98,.75),('pc2',-1.08,1.75),('pcp',1.08,1.75),('pc3',-1.18,2.75),('pc2',1.18,2.75),('pcp',-1.28,3.8),('pc3',1.28,3.8)]
    for i,(w,x,y) in enumerate(L):o=min(1,max(0,(b-(3-i//2)*.5-.0)*4));salute(S,w,(x,y,.05*hit(t) if o>.9 else 0),-x*18,o,eyes='wide' if o>.5 else 'half',gaze=(-x*.6,0),brow='up' if o>.5 else 'flat',mouth='flat')
    norton(S,(0,lp(3.4,1.0,u),0),0,walk=t/(2*BT),amp=26,tap=.4*max(0,sn(t*math.pi/BT)),hl=(-.46,-.44,2.0) if t>HB else (-.5,-.3,1.2),mouth='grin' if t>HB else 'smirk');return C((0,-3.8,1.2),(0,-3.5,1.75),(0,1.5,1.7),(0,1.2,1.75),52,51,-3,0),DAYL
# ---------------- 4. a job, some money
def s13(S,t,u):
    h=t>HB
    if not h:street(S,t,6,d=.95);bloke(S,'cen',(.66,.9,0),-20,eyes='open',gaze=(-.6,.3),brow='flat',mouth=talk(t,8),hl=(-.16,-.56,1.44),hr=(.16,-.60,1.56+.05*sn(t*22)));S.box((.46,.05,.60),(.42,.24,1.42),(150,100,66),rz(-20)@rx(-20));norton(S,(-.60,.85,0),18,gaze=(.5,0));return C((.4,-3.3,1.6),(0,-3.0,1.75),(0,.8,1.7),(0,.8,1.78),49,48,3,0),DAYL
    S.box((9,.1,8),(0,2.0,3),(120,84,62),ink=False,jit=0);k=pop(t,HB+.02,7);g=max(0,min(1,(t-HB-.10)*6));F_=(250,244,226)
    def f(im,d):
        W,H=im.size;txt(im,'CENSUS 1870',.5,.10,int(W*.13));d.line([(.06*W,.19*H),(.94*W,.19*H)],fill=INK,width=9)
        for i,(a,b) in enumerate((('NAME','NORTON'),('AGE','50'),('JOB','EMPEROR'))):
            y=.32+.235*i;txt(im,a,.17,y,int(W*.085),(130,122,114));
            if i<2 or g>.3:txt(im,b,.62,y,int(W*(.125 if i<2 else .165)),INK if i<2 else (190,46,42))
            d.line([(.32*W,(y+.085)*H),(.94*W,(y+.085)*H)],fill=(150,144,134),width=7)
    S.box((1.5*min(1.04,k),.04,1.56*min(1.04,k)),(0,.5,1.78),F_,ry(-2),front=img(('cens',g>.3),1.5,1.56,F_,f,10,700),jit=0);return C((.2,-2.9,1.9),(0,-2.6,1.66),(0,.5,1.60),(0,.5,1.60),51,48,3,-2),ROOM
def shoproom(S):
    S.box((9,.1,6),(0,2.7,3),(110,140,130),ink=False,jit=0);S.box((9,.12,1.2),(0,2.64,.6),(84,104,98));S.box((9,10,.06),(0,0,-.03),(130,96,70),ink=False,jit=0);[S.box((.9,.06,1.1),(x,2.64,2.5),(96,66,48)) for x in(-1.5,1.5)];[S.box((.76,.08,.96),(x,2.62,2.5),(190,214,220),flag=1) for x in(-1.5,1.5)]
def stmp(S,p,z):x,y=p;S.box((.34,.26,.10),(x,y,z+.05),(70,60,60));S.limb((x,y,z+.08),(x,y,z+.34),.10,(150,90,56));S.box((.16,.16,.14),(x,y,z+.40),(150,90,56))
def s14(S,t,u):
    shoproom(S);b=t/BT;r=1 if b<2 else 2;f=(b*r)%1;z=1.10+.52*math.sin(math.pi*min(1,f))**.8*(1 if f<1 else 0);n=int(b) if b<2 else 2+int((b-2)*2);a=bloke(S,'nor',(0,1.0,-.05),0,eyes='open' if t<HB else 'half',gaze=(.2,.7) if t<HB else (0,0),brow='angry' if t<HB else 'sly',mouth='flat' if t<HB else 'grin',hr=('w',(.40,.36,z+.42)),hl=(-.42,-.55,1.18));table3(S,.30,0,2.6,1.0);stmp(S,(.40,.24),z-.02)
    bill(S,(.36,.16,1.07),.72,rz(4)@rx(-86));[bill(S,(-.78+.02*rnd(i),.20,1.07+.035*i),.72,rz(8*rnd(i))@rx(-90)) for i in range(n+1)]
    if t>HB:k=min(1.05,pop(t,HB,7));bill(S,(.0,-.30,1.42),1.10*k,ry(-5))
    return C((-.4,-3.1,2.1),(.12,-2.9,1.85),(0,.6,1.60),(.14,.5,1.72),49,48,-3,2),ROOM
def s15(S,t,u):
    shoproom(S);b=t/BT;f=(b*4)%1;z=1.10+.26*math.sin(math.pi*f);h=t>HB;bloke(S,'nor',(0,1.35,0),0,eyes='happy' if h else 'open',gaze=(0,0),brow='up',mouth='grin',hr=('w',(.22,.72,z+.42)),hl=(-.30,-.55,1.2));table3(S,.60,0,2.9,1.0);stmp(S,(.22,.40),z-.02);bill(S,(.20,.34,1.07),.6,rx(-86))
    for i,(w,x,y) in enumerate((('tm1',-.92,.75),('tw2',.92,.75),('tm3',-1.02,1.9),('tw3',1.02,1.9))):
        if i<2 or h:r=bloke(S,w,(x,y,.04*hit(t)),-x*24,eyes='happy' if (i+int(b))%2 else 'wide',gaze=(-x*.5,0),brow='up',mouth='grin',**{('hr' if x<0 else 'hl'):('w',(x*.60,y-.45,1.45 if i<2 else 2.3))});bill(S,(x*.58,y-.56,1.58 if i<2 else 2.44),.44,ry(6*sn(t*9+i)))
    for i in range(24 if h else 8):q=random.Random(i+4);S.box((.30,.02,.16),((-1)**i*(.5+1.0*q.random()),2.1+.3*q.random(),4.0-((t*1.6+q.random()*2.5)%2.5)),(206,222,184),ry(50*sn(t*4+i))@rx(50*cs(t*3+i)),flag=2,lw=4)
    return C((.5,-3.5,2.3),(0,-3.3,1.8),(0,.8,1.62),(0,.8,1.62),52,52,4,-3),ROOM
# ---------------- 5. the bridge
def shore(S,d=1.):S.box((9,3.2,.5),(0,.3,-.25),dk_((176,150,110),d));[S.box((.5+.3*(i%3),.4,.26),(-2.6+.62*i,1.75,-.02),dk_((140,134,128),d),rz(12*rnd(i)),top=.8) for i in range(9)]
def s16(S,t,u):
    bay(S,t);shore(S);h=t>HB;r=bloke(S,'nor',(-.62,.75,0),26 if not h else 20,eyes='open',gaze=(.5,-.3),brow='angry' if not h else 'up',mouth='yell' if int(t*7)%2 else 'grin',hr=('w',(.05,.12,2.10)),hl=(-.5,-.2,1.0));a=r['R'][0];cane(S,a-A([.18,0,.05]),a+A([.90,-.05,.50]))
    if h:n=int((t-HB)*26);[S.box((.40,.05,.18),(-3.3+.6*i,9,2.5+1.5*max(0,1-abs(-3.3+.6*i-.9)/3.0)),(255,206,60),flag=1) for i in range(min(15,n))];[S.box((.18,.05,.40),(x,9,.5+.62*j),(255,206,60),flag=1) for x in(-.7,2.5) for j in range(min(6,max(0,(n-5)//2)))]
    gull(S,(1.5-.3*t,3.5,3.3),t,1.2);return C((-.6,-3.6,1.7),(.25,-3.7,2.0),(0,1.4,1.75),(.2,1.6,1.95),51,53,-4,2),DAYL
def s17(S,t,u):
    h=t>HB;bay(S,t*.6,(226,206,190));shore(S);norton(S,(-.45,.75,0),8,eyes='half',gaze=(.6,0) if t<HB+.35 else (0,0),brow='flat' if h else 'up',mouth='flat',tap=.0);gull(S,(1.0,.80,.34),0 if h else t,1.3);[S.limb((1.0+q,.80,0),(1.0+q,.80,.30),.03,(240,170,60)) for q in(-.05,.05)];S.limb((1.0,.80,.66),(1.22,.80,.66),.0001+.03,(240,170,60)) if 0 else None
    return C((.3,-3.7,1.8),(0,-3.3,1.78),(0,1.0,1.62),(0,1.0,1.68),51,48,0,0),EVE
# ---------------- 6. one problem
def s18(S,t,u):
    bg(S,(26,24,34),14);S.box((60,.1,30),(0,14.02,30),(26,24,34),ink=False,jit=0,flag=1);S.box((40,30,.1),(0,6,-1.2),(26,24,34),ink=False,jit=0);smallroom(S);T1=1.7;q=t>T1;bloke(S,'nor',(.10,.95,0),0,eyes='half' if not q else 'open',gaze=(0,0) if t<T1+1.0 else (.5*sn(t*1.6),.2),brow='sly' if not q else 'worried',mouth='smirk' if not q else 'flat',hl=(-.5,-.3,1.0),hr=(.5,-.3,1.0),head=(0,-5 if not q else 3,0))
    def cm(u,t):
        k=ea((t-1.2)/2.6);return mixp((0,-1.55,2.0),(1.5,-6.6,3.5),k),mixp((.1,.8,2.10),(0,.5,1.30),k),lp(44,42,k),lp(0,-3,k)
    return cm,CNDL
def s19(S,t,u):
    smallroom(S);h=t>HB;S.box((20,.1,12),(0,4,3),(70,62,66),ink=False,jit=0);bloke(S,'lnd',(.80,.35,0),-26,eyes='half',gaze=(-.7,0),brow='angry',mouth='flat' if h else talk(t,7),hl=('w',(.16,-.10,1.42)),hr=(.42,-.1,1.1));bloke(S,'nor',(-.55,.45,0),22,eyes='open' if not h else 'closed',gaze=(.6,.4),brow='worried' if h else 'flat',mouth='flat',hr=('w',(-.10,-.12,1.66 if not h else 1.58)),hl=(-.5,-.2,1.0));z=1.60 if t<HB else lp(1.60,1.50,min(1,(t-HB)*9));coin(S,(.04,-.20,z+.02),.075,(206,210,220),rx(80));return C((-.4,-3.4,1.85),(.05,-3.0,1.85),(.06,.4,1.84),(.08,.4,1.84),50,48,-2,1),CNDL
def rain(S,t,n=70,seed=1):
    for i in range(n):r=random.Random(seed*31+i);z=4.4-((t*7+r.random()*4.4)%4.4);S.box((.02,.02,.34),(-2.4+4.8*r.random(),.2+3.6*r.random(),z),(190,206,224),ry(6),flag=2,ink=False)
def s20(S,t,u):
    street(S,t,7,(120,128,146),.62,g=(132,130,136));h=t>HB
    for i,(w,x,y) in enumerate((('tm1',-.85,2.3),('tw1',.0,2.7),('tm2',.88,2.3))):bloke(S,w,(x,y,0),-x*8,hat='',eyes='half' if not h else 'closed',gaze=(0,-.9),brow='worried',mouth='frown' if h else 'flat',hl=(-.13,-.52,1.16),hr=(.13,-.52,1.16));S.box((.50,.36,.10),(x,y-.60,1.22),dk_(SPEC[w]['c'],.6))
    S.box((1.9,1.0,.02),(0,.55,.02),(96,104,124),rz(4),top=.9,flag=0);h_=lambda v:A([-.28,.62,.24])+ry(8)@rz(14)@(A(v)*1.25);H=(.52,.46,.60);HR=ry(8)@rz(14);c=(92,70,58);S.box((1.02,.90,.07),h_((0,0,-.16)),c,HR);S.box((.62,.55,.44),h_((0,0,.04)),c,HR,top=1.10);S.box((.68,.60,.10),h_((0,0,-.10)),GLD,HR);S.box((.20,.05,.20),h_((.17,-.25,-.02)),(200,56,54),HR@ry(45));[S.box((.13,.05,.54),h_((.20+.07*i,-.05,.40)),f,HR@ry(16+16*i),top=.45) for i,f in enumerate(((214,70,60),(250,246,234),(70,120,170)))]
    cane(S,A([1.05,.15,.08]),A([.10,.02,.08]));rain(S,t);return C((.3,-3.3,2.3),(0,-2.9,1.6),(0,.9,.80),(0,.9,.74),52,50,2,0),GREY
def s21(S,t,u):
    S.box((9,9,.1),(0,1,.95),(104,70,52),ink=False,jit=0);[S.box((9,.03,.02),(0,-1+.34*i,1.005),(80,54,42),ink=False) for i in range(14)];b=t/BT;L=((-.36,.30,0),(.02,.46,1),(.38,.28,2),(-.16,.08,2.5),(.20,.04,3))
    for i,(x,y,a) in enumerate(L):
        if b>=a-.25:f=min(1,(b-a+.25)*4);coin(S,(x,y,lp(2.2,1.03,f*f)),.13 if i!=1 else .16,(206,210,220) if i!=1 else GLD,rx(40*(1-f))@rz(20*i),.05)
    bill(S,(-.30,.84,1.02),.62,rz(12)@rx(-90));bill(S,(.34,.86,1.03),.62,rz(-9)@rx(-90));return C((0,-1.35,3.0),(0,-1.0,2.72),(0,.28,1.0),(0,.28,1.0),44,41,-4,3),GREY
def s22(S,t,u):
    street(S,t,7,(150,160,176),.72,g=(150,148,152));h=t>HB;S.box((2.5,1.6,.16),(0,2.6,.08),(150,150,156));casket(S,(0,2.5,.16),.85)
    if h:bloke(S,'tm1',(lp(1.9,.80,ea((t-HB)*1.8)),1.2,0),-26,hat='',walk=t*1.2 if t<HB+.6 else None,eyes='half',gaze=(-.6,0),brow='worried',mouth='flat',hl=(-.13,-.52,1.16),hr=(.13,-.52,1.16))
    [S.box((3.6,.05,.5),(((i*2.9+t*.5)%9)-4.5,1.6+1.4*i,.5+.3*i),(206,212,222),flag=2,ink=False) for i in range(0)];return C((0,-3.4,1.9),(0,-3.0,1.7),(0,2.0,1.35),(0,2.0,1.35),50,50,0,0),GREY
# ---------------- 7. everybody
def s23(S,t,u):
    street(S,t,15,(250,206,150),1.,hill=.3,fog=0);S.box((2.5,1.6,.16),(0,1.4,.08),(190,186,180));casket(S,(0,1.35,.16),.85);[S.box((.15,.15,.15),(-.95+.21*i,.72+.05*rnd(i),.42+.06*(i%2)),((220,90,90),(250,246,234),GLD)[i%3],ry(45)) for i in range(10)];n=min(240,int(30+t*260));crowdlod(S,t,240,-4.6,4.6,2.5,13.2,on=lambda m:m<n)
    [bloke(S,w,(x,1.5,0),-x*16,hat='',eyes='half',gaze=(-x*.6,-.5),brow='worried',mouth='flat',hl=(-.13,-.52,1.16),hr=(.13,-.52,1.16)) for w,x in(('pcp',-1.42),('chf',1.45))]
    def cm(u,t):k=ea(t/3.2);return mixp((0,-3.9,1.6),(.5,-6.2,9.2),k),mixp((0,2.0,1.6),(0,5.2,.2),k),lp(50,54,k),lp(-3,4,k)
    return cm,HOT
def s24(S,t,u):
    S.box((9,.1,6),(0,2.9,3),(120,60,66),ink=False,jit=0);S.box((9,10,.06),(0,0,-.03),(90,64,54),ink=False,jit=0);[S.box((.5,.14,6),(x,2.8,3),(150,76,80)) for x in(-2.2,-1.1,0,1.1,2.2)];h=t>HB
    for i,(w,x,y) in enumerate((('tm3',-.95,1.75),('sn1',0,1.95),('sn3',.95,1.75))):r=bloke(S,w,(x,y,0),-x*8,hat='',eyes='half' if h else 'open',gaze=(-x*.4,.5),brow='worried' if h else 'flat',mouth='flat' if h else 'smile',hl=(-.13,-.52,1.16),**({'hr':(.13,-.52,1.16)} if h else {'hr':(.26,-.56,1.50)}));not h and coin(S,r['R'][0]+A([0,-.08,.12]),.09,GLD,rx(80))
    k=1 if h else 0;casket(S,(0,.95,.34-.0),.92);S.box((2.5,1.0,.34),(0,.95,.17),(60,44,48))
    if h:[S.box((.17,.17,.15),(-.62+.25*i,.95+.06*rnd(i),1.06+lp(1.6,0,max(0,min(1,(t-HB)*6-.17*(i%3))))),((220,90,90),(250,246,234),GLD)[i%3],rz(45)@rx(12),top=.7) for i in range(6)]
    return C((.5,-3.2,1.9),(-.1,-2.9,1.6),(0,1.0,1.35),(0,1.0,1.28),50,49,3,-3),ROOM
def s25(S,t,u):
    street(S,t,7,(226,196,170),.95);h=t>HB;folk(S,t,[('tw3',-1.1,2.0),('tm2',1.1,2.0),('tm4',0,2.5)],eyes='half',gaze=(0,-.4),brow='worried',mouth='flat');bloke(S,'tw1',(-.95,1.2,0),14,eyes='wide',gaze=(.6,0),brow='worried',mouth='o',hl=(-.2,-.44,1.7));bloke(S,'tm1',(.98,1.2,0),-14,hat='',eyes='half',gaze=(-.6,0),brow='worried',mouth='frown',hl=(-.13,-.52,1.3),hr=(.13,-.52,1.3))
    k=min(1.05,pop(t,0,6));news(S,(0,.15,1.56),'LE ROI|EST MORT' if not h else 'THE KING|IS DEAD','JANUARY 1880',1.16*k,ry(-3 if not h else 3),pic=1);return C((-.3,-3.2,1.9),(.1,-2.8,1.72),(0,.4,1.56),(0,.4,1.54),49,47,-3,3),EVE
def s26(S,t,u):
    h=t>HB;bay(S,t*.6,(190,214,226));shore(S);gull(S,(-.9,1.0,.34),0,1.2);[S.limb((-.9+q,1.0,0),(-.9+q,1.0,.30),.03,(240,170,60)) for q in(-.05,.05)];yr=1872 if t<.7 else min(1936,1872+int((t-.7)/(HB-.7)*64)) if not h else 1936;k=1+.14*math.exp(-max(0,t-HB)*12)*(1 if h else 0);S.limb((-.5,.9,0),(-.5,.9,2.2),.08,(110,76,54));S.limb((.5,.9,0),(.5,.9,2.2),.08,(110,76,54));word(S,(0,.78,2.0),1.7*k,.86*k,str(yr),CREAM,(190,46,42) if h else INK);return C((.3,-3.7,1.9),(0,-3.2,1.9),(0,1.0,1.75),(0,1.0,1.85),50,48,0,0),DAYL
def s27(S,t,u):
    b=t/BT;bay(S,t,(250,196,140));span(S,11,(min(1,ea(b*2.2)),min(1,ea((b-.5)*2.2)),min(1,ea((b-1)*1.3))),1.06,cars=b>2,t=t);shore(S)
    if b>=2:
        k=min(1.05,pop(t,HB,5));x,z=.0,3.15-1.0*(1-k)
        for a,c,w in((0,0,1.5),(.62,.10,.9),(-.62,.08,.95),(.1,-.12,1.2)):S.box((w*k,.4,.40*k),(x+a*k,1.5+.02*a,z+c-.15),(252,250,246))
        bloke(S,'nor',(x,1.9,z-.62),0,legs=False,eyes='half',gaze=(0,0) if b<3 else (.0,.6),brow='sly',mouth='grin',hl=(-.5,-.40,1.25),hr=(.52,-.46,1.95));S.box((.62,.10,.05),(x,1.9,z+2.55),(255,226,120),flag=1) if 0 else None
    return C((.8,-4.2,1.2),(0,-4.6,1.7),(0,4,2.9),(0,4,3.0),56,58,-4,0),HOT
# ---------------- 8. the friend we all have
def diner3(S,t,sg=1):
    S.box((9,.1,6),(0,3.2,3),(64,92,104),ink=False,jit=0);S.box((9,10,.06),(0,0,-.03),(96,70,62),ink=False,jit=0);[S.box((.9,.06,.06),(-2.4+1.6*i,3.0,3.5),(255,210,120),flag=1) for i in range(4)];sg and word(S,(0,3.1,2.9),2.0,.52,'PIZZA NIGHT',(206,58,50),(255,246,226));[S.box((.10,.06,.10),(-2.6+.44*i,3.0,4.0-.20*math.sin(math.pi*((i*.44)%1.3)/1.3)),(255,240,190),flag=1) for i in range(13)]
def s28(S,t,u):
    T1=4*BT;diner3(S,t,t<T1)
    if t<T1:
        for i,(w,x,y) in enumerate((('mul',-.92,1.3),('trn',0,1.6),('dad',.92,1.3))):bloke(S,w,(x,y,-.18),-x*9,eyes='half',gaze=(0,0) if .8<t<1.35 else (.1,-.9) if t>=1.35 else (.7-.7*i,0),brow='flat',mouth='flat',hl=(-.24,-.52,1.12),hr=(.24,-.52,1.12))
        S.box((3.0,1.0,.09),(0,.75,.92),(214,160,110));S.box((2.9,.12,.9),(0,.34,.45),(170,120,84));[(S.box((.62,.50,.05),(x,.72,.99),(236,180,90)),[S.box((.10,.10,.03),(x+.18*cs(a),.72+.14*sn(a),1.02),(200,60,50)) for a in(.3,1.7,3.,4.6)]) for x in(-.8,.15,1.0)]
        return C((.3,-3.3,1.9),(0,-2.9,1.72),(0,.9,1.52),(0,.9,1.5),50,48,2,0),ROOM
    q=t-T1;[salute(S,w,(x,1.05,0),-x*9,min(1,q*5),eyes='half',gaze=(0,0),brow='flat',mouth='flat',hat='') for w,x in(('mul',-.96),('dad',.96))];bloke(S,'trn',(0,2.3,0),0,eyes='half',gaze=(0,0),brow='flat',mouth='flat')
    r=bloke(S,'win',(0,.55,0),0,hat='crown3',ep=1,eyes='half' if q<.9 else 'happy',gaze=(0,0),brow='sly',mouth='smirk' if q<.9 else 'grin',hr=(.56,-.40,1.02+.25*max(0,sn(t*math.pi/BT))),hl=(-.62,-.06,.98),head=(0,-4,0),sash=(190,56,54));a=r['R'][0];S.limb(a-A([0,.05,.95]),a+A([0,0,.10]),.05,(206,206,214));S.box((.26,.05,.30),a+A([0,0,.24]),(206,206,214));return C((-.45,-4.1,.95),(.1,-3.6,1.4),(0,.8,1.6),(0,.7,1.66),53,50,-4,0),ROOM
