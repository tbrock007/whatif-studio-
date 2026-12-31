"""nineties.py : America, 1995 to 2001. burger counters, sticker games, an airport men's room, a man in a security jacket, a very fake film crew.
no real logos anywhere: the restaurant is just BURGERS"""
from paris import *
import people as _P
RED=(206,58,50);YEL=(250,200,70);TILE=(196,214,214);PAPER=(250,244,226);TK=(250,206,90)
SPEC.update({
 'jer':dict(sk=(242,200,172),B=(.76,.48,.84),H=(.52,.46,.56),c=(52,66,92),pc=(66,64,72),hip=.76,hair=(176,170,164),bald=1,eye=.115,brow=((150,144,138),18),ey=.44,nose='wedge',tache=(176,168,160),cheek=1),
 'aud':dict(sk=(238,196,166),B=(.52,.34,.76),H=(.45,.41,.54),c=(142,62,84),pc=(56,52,64),hip=.86,hair=(74,46,36),bob=1,eye=.125,brow=((64,40,32),15),ey=.44,nose='line',glass=1),
 'mob':dict(sk=(230,182,148),B=(.80,.50,.84),H=(.54,.47,.54),c=(36,36,46),pc=(36,36,46),hip=.78,hair=(26,22,26),eye=.11,brow=((26,22,26),24),ey=.45,nose='wedge'),
 'win':dict(sk=(246,204,176),B=(.66,.42,.80),H=(.48,.43,.56),c=(90,160,170),pc=(196,176,134),hip=.78,hair=(150,120,84),eye=.13,brow=((128,100,66),16),ey=.44,nose='wedge',cheek=1),
 'dir':dict(sk=(244,204,176),B=(.58,.37,.86),H=(.46,.42,.58),c=(64,64,78),pc=(74,92,130),hip=.88,hair=(84,56,40),eye=.125,brow=((70,46,32),17),ey=.43,nose='line'),
 'cam':dict(sk=(206,152,116),B=(.66,.42,.86),H=(.48,.43,.56),c=(76,92,70),pc=(70,66,62),hip=.86,hair=(40,32,30),eye=.115,brow=((36,28,26),18),ey=.44,nose='wedge'),
 'bea':dict(sk=(226,170,126),B=(.58,.36,.80),H=(.46,.42,.55),c=(226,170,126),pc=(240,110,80),hip=.84,hair=(236,204,120),eye=.13,brow=((196,160,84),15),ey=.44,nose='line'),
 'tee':dict(sk=(248,210,184),B=(.54,.34,.74),H=(.47,.42,.54),c=(236,130,70),pc=(80,104,146),hip=.78,hair=(180,96,50),eye=.14,brow=((150,78,40),14),ey=.45,nose='line',cheek=1),
 'mom':dict(sk=(210,156,120),B=(.56,.36,.76),H=(.46,.42,.54),c=(110,90,160),pc=(66,66,84),hip=.84,hair=(48,34,32),bob=1,eye=.13,brow=((44,30,28),14),ey=.44,nose='line',cheek=1),
 'csh':dict(sk=(240,196,164),B=(.56,.36,.76),H=(.47,.42,.54),c=(206,58,50),pc=(40,40,48),hip=.80,hair=(60,42,36),eye=.125,brow=((50,36,30),15),ey=.44,nose='line'),
 'doc':dict(sk=(236,190,156),B=(.56,.36,.80),H=(.46,.42,.55),c=(238,242,244),pc=(96,150,160),hip=.84,hair=(120,78,48),bob=1,eye=.13,brow=((96,60,36),14),ey=.44,nose='line',cheek=1)})
NP=('jer','aud','mob','win','dir','cam','bea','tee','mom','csh','doc');_t3=_P.ttex
def ttn(who,w,h,v,holes=0):
    if who not in NP:return _t3(who,w,h,v,holes)
    s=SPEC[who]
    def mk():
        im=paint(w,h,s['c']);W,H=im.size;d=ImageDraw.Draw(im);G=(232,190,80);wt=(250,246,236)
        Q=lambda P,f,lw=8:(d.polygon([(x*W,y*H) for x,y in P],fill=f),d.line([(x*W,y*H) for x,y in P+[P[0]]],fill=INK,width=lw,joint='curve'));dot=lambda x,y,r=11,f=G:d.ellipse([x*W-r,y*H-r,x*W+r,y*H+r],fill=f,outline=INK,width=6)
        lap=lambda q,a:(Q([(.34,0),(.5,.48),(.34,.40),(.18,.06)],dk_(s['c'],q)),Q([(.66,0),(.5,.48),(.66,.40),(.82,.06)],dk_(s['c'],q)),wob(d,(.5*W,.48*H),(.5*W,H),7),[dot(.5,y,11,a) for y in(.62,.82)])
        if who=='jer':
            Q([(.34,0),(.66,0),(.5,.46)],wt);Q([(.45,.03),(.55,.03),(.58,.36),(.5,.44),(.42,.36)],(170,48,54));lap(1.35,(30,34,48));Q([(.60,.56),(.92,.56),(.92,.70),(.60,.70)],YEL,6);txt(im,'SECURITY',.76,.63,int(W*.062))
        elif who=='aud':Q([(.34,0),(.66,0),(.5,.40)],wt);lap(1.25,G)
        elif who=='mob':Q([(.32,0),(.68,0),(.5,.46)],(150,40,46));lap(1.7,(20,20,28));d.arc([.36*W,-.10*H,.64*W,.30*H],20,160,fill=G,width=13);Q([(.70,.22),(.84,.20),(.82,.30),(.72,.31)],(206,58,50),5)
        elif who=='win':
            wob(d,(.5*W,.1*H),(.5*W,H),6);Q([(.34,0),(.5,.16),(.66,0),(.5,.03)],wt,6);[(d.ellipse([x*W-26,y*H-20,x*W+26,y*H+20],fill=c),d.line([(x*W,y*H),(x*W+30,y*H+40)],fill=(60,120,80),width=8)) for x,y,c in((.2,.28,(250,206,90)),(.78,.34,(240,110,90)),(.26,.62,(240,110,90)),(.74,.70,(250,206,90)),(.40,.88,(250,240,220)))]
        elif who=='dir':Q([(.40,0),(.60,0),(.5,.12)],s['sk']);Q([(.22,.24),(.78,.24),(.78,.52),(.22,.52)],(40,40,50),6);txt(im,'DIRECTOR',.5,.38,int(W*.115),wt);Q([(.34,.58),(.66,.58),(.64,.80),(.36,.80)],wt,6);txt(im,'CREW',.5,.69,int(W*.11))
        elif who=='cam':[Q([(x,.06),(x+.12,.06),(x+.12,1),(x,1)],dk_(s['c'],.7),6) for x in(.14,.74)];[Q([(x,.56),(x+.18,.56),(x+.18,.78),(x,.78)],dk_(s['c'],.85),6) for x in(.30,.52)];Q([(.40,0),(.60,0),(.5,.12)],s['sk'])
        elif who=='bea':d.arc([.18*W,.10*H,.48*W,.34*H],20,160,fill=dk_(s['c'],.75),width=9);d.arc([.52*W,.10*H,.82*W,.34*H],20,160,fill=dk_(s['c'],.75),width=9);[d.line([(x*W,y*H),((x+.12)*W,y*H)],fill=dk_(s['c'],.75),width=8) for x in(.34,.54) for y in(.52,.64,.76)];d.ellipse([.48*W,.84*H,.52*W,.88*H],fill=INK)
        elif who=='tee':Q([(.38,0),(.62,0),(.5,.12)],s['sk']);[Q([(0,y),(1,y),(1,y+.10),(0,y+.10)],wt,6) for y in(.34,.58)]
        elif who=='mom':Q([(.34,0),(.66,0),(.5,.22)],s['sk']);[dot(x,y,14,(236,180,220)) for x,y in((.2,.4),(.5,.5),(.8,.38),(.32,.76),(.68,.80))]
        elif who=='csh':Q([(.36,0),(.5,.14),(.64,0),(.5,.03)],YEL,6);Q([(.18,.44),(.82,.44),(.82,1),(.18,1)],YEL,7);Q([(.56,.18),(.88,.18),(.88,.30),(.56,.30)],wt,6);txt(im,'HI',.72,.24,int(W*.10))
        elif who=='doc':Q([(.34,0),(.66,0),(.5,.34)],(120,180,190));wob(d,(.5*W,.34*H),(.5*W,H),7);d.arc([.30*W,-.06*H,.70*W,.44*H],10,170,fill=(60,64,78),width=13);dot(.5,.48,20,(190,196,206));Q([(.62,.56),(.86,.56),(.86,.74),(.62,.74)],dk_(s['c'],.9),6)
        return im
    return tex(('HT',who,v,holes),mk)
_P.ttex=ttn;_b3=bloke
def bloke(S,who,pos,yaw=0,hat=None,**k):
    if who not in NP and hat not in('cap','visor','fbi','shades'):return _b3(S,who,pos,yaw,hat,**k)
    hh=dict(csh='visor',dir='cap',cam='cap',mob='shades').get(who,'') if hat is None else hat;r=_b3(S,who,pos,yaw,hat='' if hh in('cap','visor','fbi','shades') else hh,**k);H=SPEC[who]['H'];z=H[2]/2;h,HR=r['h'],r['HR'];n=who+'.hat'
    if hh in('cap','fbi','visor'):
        c=(30,40,76) if hh=='fbi' else RED if hh=='visor' else (84,60,120) if who=='dir' else (64,70,58)
        S.box((H[0]+.09,H[1]+.09,.27 if hh!='visor' else .10),h((0,.01,z+(.105 if hh!='visor' else .03))),c,HR,name=n,top=.86);S.box((.46,.28,.045),h((0,-H[1]/2-.15,z-.0)),dk_(c,.85),HR@rx(12),name=n)
        if hh=='fbi':S.box((.30,.03,.15),h((0,-H[1]/2-.06,z+.155)),c,HR,front=img('fbicap',.30,.15,c,lambda im,d:txt(im,'FBI',.5,.52,int(im.width*.42),YEL),5),name=n)
    elif hh=='shades':S.box((H[0]+.03,.05,.13),h((0,-H[1]/2-.035,.05)),(20,20,26),HR,name=n)
    return r
def ticket(S,p,s=1.,R=None,k='win',peel=1.,flag=0):
    """a game piece. peel 0..1 lifts the top layer. k: win / sorry / fry"""
    R=I3 if R is None else R;p=A(p,float);q=lambda v:p+R@(A(v,float)*s)
    def f(im,d):
        W,H=im.size;c=TK if k=='win' else (236,232,220);d.rectangle([.04*W,.06*H,.96*W,.94*H],outline=INK,width=9)
        if k=='win':txt(im,'INSTANT WINNER',.5,.24,int(W*.095),RED);txt(im,'$1,000,000',.5,.58,int(W*.155));[d.polygon([((x+.035*sn(a*.785)*(1 if a%2 else .42))*W,(.86+.035*cs(a*.785)*(1 if a%2 else .42)*W/H)*H) for a in range(8)],fill=RED) for x in(.2,.35,.5,.65,.8)]
        elif k=='sorry':txt(im,'SORRY!',.5,.36,int(W*.20));txt(im,'TRY AGAIN',.5,.70,int(W*.13),(150,60,56))
        else:txt(im,'FREE',.5,.34,int(W*.18),(60,120,80));txt(im,'SMALL FRIES',.5,.68,int(W*.12))
    S.box((1.2*s,.03*s,.72*s),q((0,0,0)),TK if k=='win' else (236,232,220),R,front=img(('tik',k),1.2,.72,TK if k=='win' else (236,232,220),f,8,700),flag=flag,jit=0)
    if peel<1:
        a=peel*150;L=R@rz(-a);h=q((-.60,-.03,0));S.box((1.2*s,.02*s,.72*s),h+L@A([.60*s,0,0]),RED,L,front=img('peel',1.2,.72,RED,lambda im,d:(txt(im,'PEEL',.5,.36,int(im.width*.20),YEL),txt(im,'TO WIN',.5,.70,int(im.width*.13),(250,244,226))),8,700),flag=flag,jit=0)
def fries(S,p,s=1.,R=None,n=9,peel=None,k='sorry'):
    R=I3 if R is None else R;p=A(p,float);q=lambda v:p+R@(A(v,float)*s)
    for i in range(n):r=random.Random(i);S.limb(q((-.24+.06*i,.0+.06*(i%3-1),.10)),q((-.30+.075*i,.06*(i%3-1),.58+.16*r.random())),.055*s,(248,212,110))
    S.box((.62*s,.26*s,.62*s),q((0,0,.10)),RED,R,top=1.12);S.box((.30*s,.03*s,.30*s),q((0,-.15,.14)),YEL,R@ry(45))
    if peel is not None:ticket(S,q((0,-.20,.08)),.62*s,R,k,peel)
def cup(S,p,s=1.,c=RED):
    p=A(p,float);S.box((.30*s,.30*s,.46*s),p+A([0,0,.23*s]),c,top=1.2);S.box((.38*s,.38*s,.05*s),p+A([0,0,.48*s]),(246,244,238));S.limb(p+A([.03*s,0,.48*s]),p+A([.10*s,0,.80*s]),.035*s,YEL);S.box((.20*s,.02*s,.14*s),p+A([0,-.175*s,.26*s]),TK)
def diner(S,d=1.,t=0,sign=1,cnt=1):
    k=lambda q:dk_(q,d);S.box((9,.1,6),(0,2.6,3),k((232,214,176)),ink=False,jit=0);[S.box((.52,.02,.52),(-3.9+.52*i,2.54,.26+.52*j),k(RED if (i+j)%2 else (246,240,226)),ink=False) for i in range(16) for j in range(3)];S.box((9,8,.06),(0,-1,-.03),k((178,150,128)),ink=False,jit=0);[S.box((.9,.9,.01),(-3.6+.9*i,-3.4+.9*j,.01),k((206,182,156)),ink=False) for i in range(9) for j in range(7) if (i+j)%2]
    if sign:
        for i,(x,lab) in enumerate(((-1.35,'BURGER'),(0,'FRIES'),(1.35,'SHAKE'))):card(S,(x,2.45,3.05),1.22,.72,('menu',lab),(44,40,48),lambda im,d_,lab=lab,i=i:(txt(im,lab,.5,.26,int(im.width*.17),YEL),txt(im,('$1.90','$0.99','$1.29')[i],.5,.68,int(im.width*.16),(250,244,226))),flag=1)
        S.box((4.4,.14,.42),(0,2.42,3.72),k(RED));card(S,(0,2.33,3.72),2.2,.40,'burg',RED,lambda im,d_:txt(im,'BURGERS',.5,.54,int(im.height*.86),YEL))
    if cnt:S.box((5,.7,.10),(0,1.25,1.06),k((236,226,208)));S.box((4.9,.6,1.0),(0,1.28,.5),k(RED));S.box((4.92,.62,.12),(0,1.27,.82),k(YEL))
def stall(S,d=1.,door=1):
    """inside an airport men's room stall"""
    k=lambda q:dk_(q,d);S.box((9,.1,6),(0,1.9,3),k(TILE),ink=False,jit=0);[S.box((9,.02,.025),(0,1.84,.4*i),k((156,180,182)),ink=False) for i in range(1,14)];[S.box((.025,.02,.4),(-3+.6*i+.3*(j%2),1.84,.2+.4*j),k((156,180,182)),ink=False) for i in range(11) for j in range(13)];S.box((9,8,.06),(0,-1,-.03),k((150,156,162)),ink=False,jit=0)
    if door:[S.box((.08,2.4,2.3),(q*1.32,.7,1.45),k((104,132,150))) for q in(-1,1)];[S.box((.10,.10,.35),(q*1.32,-.45,.17),k((170,176,184))) for q in(-1,1)]
    S.box((.62,.55,.50),(0,1.20,.25),k((250,250,246)),top=1.12);S.box((.72,.62,.08),(0,1.18,.54),k((250,250,246)));S.box((.70,.26,.62),(0,1.66,.85),k((250,250,246)));S.box((.12,.05,.06),(-.22,1.50,1.04),k((190,196,206)));S.box((.30,.20,.26),(1.18,.75,1.15),k((250,250,246)))
def corridor(S,d=1.,lab='MEN',t=0,op=0):
    k=lambda q:dk_(q,d);S.box((9,.1,6),(0,2.0,3),k((198,204,214)),ink=False,jit=0);S.box((9,.12,.5),(0,1.96,.25),k((120,130,150)));S.box((9,8,.06),(0,-1,-.03),k((112,120,142)),ink=False,jit=0);[S.box((.5,.5,.01),(-3+1.*i+.5*(j%2),-3+.5*j,.01),k((126,134,158)),ink=False) for i in range(8) for j in range(9)]
    if lab:
        S.box((1.50,.10,2.60),(.55,1.93,1.30),k((60,60,72)));S.box((1.30,.12,2.44),(.55-.55*op,1.90,1.24),k((110,140,164)));S.box((.10,.10,.40),(1.02-.55*op,1.80,1.25),k((210,214,222)));card(S,(.55,1.80,2.95),.95,.42,('men',lab),(40,64,110),lambda im,d_:txt(im,lab,.5,.54,int(im.height*.86),(250,246,236)))
    card(S,(-1.05,1.90,3.1),1.0,.46,'gate',(40,40,48),lambda im,d_:(txt(im,'GATE 7',.5,.52,int(im.width*.22),YEL)),flag=1)
def envelope(S,p,s=1.,R=None,seal=1,op=0):
    R=I3 if R is None else R;p=A(p,float);q=lambda v:p+R@(A(v,float)*s)
    S.box((1.3*s,.05*s,.86*s),q((0,0,0)),(226,196,146),R,front=img('envp',1.3,.86,(226,196,146),lambda im,d:(d.line([(0,0),(.5*im.width,.5*im.height),(im.width,0)],fill=INK,width=9),txt(im,'WINNERS',.5,.80,int(im.width*.12),(150,50,46))),8,700),jit=0)
    if op:S.box((1.28*s,.03*s,.40*s),q((0,.02,.62)),(206,176,126),R,top=.2)
    if seal:sealdot(S,q((0,-.05,.02)),s,R)
def sealdot(S,p,s=1.,R=None):
    R=I3 if R is None else R;S.box((.34*s,.03*s,.34*s),p,(170,180,196),R,jit=0);S.box((.34*s,.031*s,.34*s),p,(170,180,196),R@ry(45),front=None,jit=0);S.box((.26*s,.036*s,.26*s),p,(214,222,234),R,front=img('sealx',.26,.26,(214,222,234),lambda im,d:txt(im,'SEAL',.5,.52,int(im.width*.36),(150,50,46)),5),jit=0)
def bigcheck(S,p,s=1.,R=None,amt='$1,000,000'):
    R=I3 if R is None else R
    def f(im,d):W,H=im.size;d.rectangle([.02*W,.04*H,.98*W,.96*H],outline=(60,120,80),width=14);txt(im,'PAY TO: WINNER',.33,.20,int(W*.055));txt(im,amt,.5,.54,int(W*.155),(30,80,50));d.line([(.55*W,.86*H),(.92*W,.86*H)],fill=INK,width=6);d.line([(.60*W,.82*H),(.66*W,.74*H),(.70*W,.84*H),(.76*W,.75*H),(.86*W,.82*H)],fill=(50,60,140),width=8)
    S.box((1.9*s,.04*s,.86*s),p,(214,236,208),R,front=img(('chk',amt),1.9,.86,(214,236,208),f,9,900),jit=0)
def beach(S,t=0):
    bg(S,(150,206,232),18);S.box((60,.1,24),(0,18.02,30),(150,206,232),ink=False,jit=0,flag=1);S.box((44,12,.05),(0,13,.02),(70,150,176),ink=False,jit=0);S.box((44,14,.1),(0,1,-.05),(240,214,160),ink=False,jit=0)
    for i in range(3):[S.box((1.5,.10,.05),(-7+1.7*j+.5*sn(t*2+i)+.6*(i%2),7.6+1.4*i,.10),(236,248,250),rz(4*sn(j+t*3)),ink=False) for j in range(9)]
    S.box((.06,.06,2.3),(-1.55,3.6,1.15),(236,232,220));[S.box((.46,1.5,.05),(-1.55,3.6,2.3),(RED if i%2 else (250,246,236)),rz(i*30),top=.6) for i in range(6)];None
    [S.box((.14,.10,.05),(-2.6+.7*i,1.2+.6*(i%3),.02),(226,196,140)) for i in range(8)]
def rig(S,p,t=0,yaw=0,rec=1,s=1.):
    """a movie camera, lens towards +y unless yawed"""
    R=rz(yaw);p=A(p,float);q=lambda v:p+R@(A(v,float)*s);S.box((.34*s,.62*s,.36*s),q((0,0,0)),(48,48,58),R);S.box((.22*s,.26*s,.22*s),q((0,.42,0)),(70,70,84),R);S.box((.30*s,.06*s,.30*s),q((0,.57,0)),(30,30,38),R);[S.box((.09*s,.30*s,.30*s),q((0,y,.30)),(62,62,74),R@rx(45)) for y in(-.15,.16)];S.box((.16*s,.08*s,.12*s),q((-.06,-.34,.08)),(30,30,38),R)
    if rec and int(t*4)%2==0:S.box((.07*s,.03*s,.07*s),q((.10,-.33,.10)),(255,70,60),R,flag=1)
def tripod(S,p,z=1.35):[S.limb((p[0]+.34*cs(a),p[1]+.34*sn(a),0),(p[0],p[1],z),.05,(60,60,70)) for a in(.5,2.6,4.7)]
def light(S,p,z=2.7,f=1):S.limb((p[0],p[1],0),(p[0],p[1],z),.05,(60,60,70));S.box((.50,.30,.40),(p[0],p[1],z),(48,48,58));S.box((.42,.03,.32),(p[0],p[1]-.17*f,z),(255,246,200),flag=1)
def boom(S,a,b):S.limb(a,b,.035,(60,60,70));S.box((.16,.40,.16),b,(110,104,100),rz(20))
def badge(S,p,s=1.,R=None):
    R=I3 if R is None else R;p=A(p,float);S.box((.56*s,.06*s,.76*s),p,(44,32,30),R);S.box((.40*s,.03*s,.50*s),p+R@A([0,-.05*s,.06*s]),(232,190,80),R,top=1.1,front=img('bdg',.40,.50,(232,190,80),lambda im,d:txt(im,'FBI',.5,.50,int(im.width*.46),(40,50,96)),7),jit=0)
def sporty(S,p,t=0,c=(206,58,50),yaw=0,s=1.):
    R=rz(yaw);p=A(p,float);q=lambda v:p+R@(A(v,float)*s);S.box((2.3*s,1.0*s,.34*s),q((0,0,.42)),c,R);S.box((.9*s,.96*s,.10*s),q((-.68,0,.62)),dk_(c,1.15),R,top=.92);S.box((1.0*s,.86*s,.34*s),q((.28,0,.76)),(60,70,90),R,top=.70);S.box((.62*s,.70*s,.05*s),q((.30,0,.95)),c,R);S.box((.10*s,1.0*s,.12*s),q((1.10,0,.68)),dk_(c,.8),R)
    [S.box((.16*s,.03*s,.35*s),q((x,-.505,.42)),(250,246,236),R) for x in(-.18,.06)];[S.box((.05*s,.20*s,.12*s),q((-1.16,y,.48)),(255,246,200),R,flag=1) for y in(-.34,.34)]
    for a in(-.72,.72):
        for k in range(3):S.box((.50*s,.12*s,.29*s),q((a,-.48,.27)),(36,34,42),R@ry(k*60+t*400))
        S.box((.18*s,.16*s,.18*s),q((a,-.50,.27)),(200,206,216),R@ry(t*400))
def key(S,p,s=1.,R=None):
    R=I3 if R is None else R;p=A(p,float);q=lambda v:p+R@(A(v,float)*s);[S.box((.56*s,.08*s,.24*s),q((-.52,0,0)),TK,R@ry(a)) for a in(0,45,90,135)];S.box((.20*s,.10*s,.20*s),q((-.52,-.01,0)),(90,70,40),R);S.box((1.0*s,.08*s,.14*s),q((.22,0,0)),TK,R);[S.box((.12*s,.08*s,.22*s),q((x,0,-.14)),TK,R) for x in(.45,.65)]
def house(S,p,s=1.,R=None):
    R=I3 if R is None else R;p=A(p,float);q=lambda v:p+R@(A(v,float)*s);S.box((.60*s,.46*s,.42*s),q((0,0,.21)),(238,226,196),R);S.box((.72*s,.58*s,.30*s),q((0,0,.57)),RED,R,top=.12);S.box((.14*s,.02*s,.24*s),q((0,-.24,.12)),(110,74,50),R);[S.box((.12*s,.02*s,.12*s),q((x,-.24,.26)),(120,170,200),R) for x in(-.2,.2)];S.box((.09*s,.09*s,.22*s),q((.18,.05,.68)),(150,80,60),R)
def shoe(S,p,s=1.,R=None,c=(70,110,150)):
    R=I3 if R is None else R;p=A(p,float);q=lambda v:p+R@(A(v,float)*s);S.box((.74*s,.28*s,.10*s),q((0,0,0)),(246,244,238),R);S.box((.40*s,.27*s,.30*s),q((.15,0,.18)),c,R);S.box((.36*s,.27*s,.18*s),q((-.17,0,.12)),c,R,top=.85);[S.box((.05*s,.20*s,.03*s),q((-.02-.09*i,0,.24-.03*i)),(250,246,236),R) for i in range(3)]
def cal(S,p,mon,day,yr='2001',w=1.25,h=1.5,R=None):card(S,p,w,h,('cal',mon,day),PAPER,lambda im,d:(d.rectangle([0,0,im.width,.26*im.height],fill=(190,56,50)),txt(im,mon,.5,.135,int(im.width*(.17 if len(mon)>6 else .21)),(255,246,226)),txt(im,day,.5,.56,int(im.width*.55)),txt(im,yr,.5,.88,int(im.width*.15),(120,110,104))),R=R)
