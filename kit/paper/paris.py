"""paris.py : Paris, 1911. the museum, the lady in the frame (she reacts), a very short thief, a very helpful plumber"""
from molasses import *
from goo import _at
from sea import phone,handset
import people as _P
WALL=(126,46,50);GOLD=(222,172,72);GOLD2=(176,126,48);PARQ=(150,100,62)
SPEC.update({
 'vin':dict(sk=(240,196,160),B=(.60,.38,.72),H=(.50,.45,.54),c=(246,242,230),pc=(74,70,80),hip=.62,hair=(38,30,30),eye=.13,brow=((34,28,28),20),ey=.45,nose='wedge',tache=(40,30,30),cheek=1),
 'gua':dict(sk=(242,198,168),B=(.70,.43,.86),H=(.50,.44,.58),c=(44,58,104),pc=(150,54,54),hip=.84,hair=(150,96,52),eye=.115,brow=((126,78,40),22),ey=.44,nose='wedge',tache=(160,100,52),bags=1),
 'gu2':dict(sk=(236,190,158),B=(.58,.37,.90),H=(.46,.42,.60),c=(44,58,104),pc=(150,54,54),hip=.90,hair=(60,46,40),eye=.12,brow=((50,38,34),16),ey=.43,nose='line'),
 'plu':dict(sk=(244,200,172),B=(.72,.46,.80),H=(.52,.46,.54),c=(70,112,150),pc=(70,112,150),hip=.76,hair=(196,96,52),eye=.125,brow=((166,76,40),18),ey=.45,nose='wedge',cheek=1),
 'art':dict(sk=(246,208,182),B=(.52,.33,.82),H=(.44,.40,.58),c=(96,74,120),pc=(60,56,70),hip=.86,hair=(110,70,44),eye=.13,brow=((86,54,34),13),ey=.43,nose='line'),
 'pic':dict(sk=(232,184,148),B=(.60,.38,.78),H=(.50,.45,.56),c=(236,232,220),pc=(56,54,66),hip=.76,hair=(28,24,28),eye=.145,brow=((26,22,26),20),ey=.45,nose='wedge'),
 'det':dict(sk=(238,196,166),B=(.66,.42,.92),H=(.48,.43,.58),c=(150,122,84),pc=(70,62,58),hip=.86,hair=(80,60,48),eye=.11,brow=((66,48,38),20),ey=.44,nose='wedge',tache=(84,62,48)),
 'dea':dict(sk=(246,210,186),B=(.66,.42,.82),H=(.48,.43,.58),c=(62,92,84),pc=(48,54,58),hip=.80,hair=(186,180,172),eye=.115,brow=((160,154,146),15),ey=.43,nose='line',glass=1)})
MP=('vin','gua','gu2','plu','art','pic','det','dea');_t2=_P.ttex
def ttp(who,w,h,v,holes=0):
    if who not in MP:return _t2(who,w,h,v,holes)
    s=SPEC[who]
    def mk():
        im=paint(w,h,s['c']);W,H=im.size;d=ImageDraw.Draw(im);G=(232,190,80);wt=(250,246,236)
        Q=lambda P,f,lw=8:(d.polygon([(x*W,y*H) for x,y in P],fill=f),d.line([(x*W,y*H) for x,y in P+[P[0]]],fill=INK,width=lw,joint='curve'));dot=lambda x,y,r=11,f=G:d.ellipse([x*W-r,y*H-r,x*W+r,y*H+r],fill=f,outline=INK,width=6)
        if who=='vin':wob(d,(.5*W,.12*H),(.5*W,H),7);Q([(.36,0),(.64,0),(.5,.18)],(170,60,56));[dot(.5,y,10,(120,116,120)) for y in(.34,.56,.78)];Q([(.60,.52),(.86,.52),(.85,.74),(.61,.74)],(232,226,212),7);Q([(.14,.52),(.38,.52),(.37,.74),(.15,.74)],(232,226,212),7);d.line([(.70*W,.44*H),(.70*W,.56*H)],fill=(90,90,100),width=14)
        elif who in('gua','gu2'):wob(d,(.5*W,0),(.5*W,H),8);[(dot(.36,y),dot(.64,y)) for y in(.16,.36,.56)];Q([(0,.74),(1,.74),(1,.86),(0,.86)],(30,28,36),7);Q([(.43,.72),(.57,.72),(.57,.88),(.43,.88)],G,6);Q([(.0,0),(.2,0),(.12,.10),(0,.12)],G,6);Q([(1,0),(.8,0),(.88,.10),(1,.12)],G,6)
        elif who=='plu':Q([(.2,0),(.8,0),(.8,.32),(.2,.32)],(220,120,70));[Q([(x,0),(x+.13,0),(x+.13,.38),(x,.38)],s['c'],7) for x in(.18,.69)];Q([(.22,.34),(.78,.34),(.78,.72),(.22,.72)],dk_(s['c'],1.14));dot(.25,.37);dot(.75,.37);d.line([(.40*W,.44*H),(.40*W,.62*H)],fill=(170,176,186),width=20)
        elif who=='art':Q([(.34,0),(.66,0),(.5,.24)],wt);Q([(.38,.04),(.62,.04),(.70,.22),(.5,.14),(.30,.22)],(210,70,66),7);[Q([(x,y),(x+.12,y+.02),(x+.08,y+.09),(x-.02,y+.07)],c,5) for x,y,c in((.16,.44,(226,180,60)),(.62,.50,(80,150,190)),(.30,.72,(200,80,70)),(.70,.78,(110,170,100)))]
        elif who=='pic':Q([(.3,0),(.7,0),(.5,.3)],s['sk']);[wob(d,(0,y*H),(W,y*H),16,(54,78,130)) for y in(.36,.52,.68,.84)]
        elif who=='det':Q([(.34,0),(.66,0),(.5,.30)],wt);Q([(.46,.03),(.54,.03),(.56,.24),(.44,.24)],(60,60,72));Q([(.34,0),(.5,.34),(.30,.30),(.14,.04)],dk_(s['c'],1.15));Q([(.66,0),(.5,.34),(.70,.30),(.86,.04)],dk_(s['c'],1.15));Q([(0,.66),(1,.66),(1,.76),(0,.76)],dk_(s['c'],.7),7);[(dot(.36,y,10,(80,60,48)),dot(.64,y,10,(80,60,48))) for y in(.44,.86)]
        elif who=='dea':Q([(.34,0),(.66,0),(.5,.42)],wt);Q([(.40,.05),(.60,.05),(.62,.17),(.5,.12),(.38,.17)],(180,60,70),7);Q([(.34,0),(.5,.44),(.36,.38),(.2,.05)],dk_(s['c'],1.3));Q([(.66,0),(.5,.44),(.64,.38),(.8,.05)],dk_(s['c'],1.3));wob(d,(.5*W,.44*H),(.5*W,H),7);dot(.5,.62);dot(.5,.82)
        return im
    return tex(('HT',who,v,holes),mk)
_P.ttex=ttp;_b2=bloke
def bloke(S,who,pos,yaw=0,hat=None,**k):
    H=SPEC[who]['H'];z=H[2]/2;hh=dict(gua='kepi',gu2='kepi',plu='flat',art='beret',det='bowler').get(who) if hat is None else hat
    if who in MP or hh in('kepi','beret'):r=_b2(S,who,pos,yaw,hat=hh if hh in('flat','flat2','bowler','bowler2','fedora') else '',**k)
    else:return _b2(S,who,pos,yaw,hat,**k)
    h,HR=r['h'],r['HR'];n=who+'.hat'
    if hh=='kepi':S.box((H[0]+.07,H[1]+.07,.26),h((0,.02,z+.10)),(40,52,96),HR@rx(-4),name=n,top=.86);S.box((H[0]+.09,H[1]+.09,.07),h((0,.02,z+.02)),(170,52,52),HR,name=n);S.box((.40,.20,.04),h((0,-H[1]/2-.12,z-.01)),(24,24,32),HR@rx(12),name=n);S.box((.12,.04,.12),h((0,-H[1]/2-.05,z+.13)),(232,190,80),HR,name=n)
    elif hh=='beret':S.box((H[0]+.20,H[1]+.16,.12),h((.05,.02,z+.07)),(40,40,52),HR@ry(8),name=n,top=.82);S.box((.05,.05,.09),h((.06,.02,z+.17)),(40,40,52),HR,name=n)
    return r
def _mona(im,ex='calm'):
    """our own paper version of the 1500s portrait"""
    W,H=im.size;d=ImageDraw.Draw(im);P=lambda q,f,o=1,lw=9:(d.polygon([(x*W,y*H) for x,y in q],fill=f),d.line([(x*W,y*H) for x,y in q+[q[0]]],fill=INK,width=lw,joint='curve') if o else None)
    d.rectangle([0,0,W,H],fill=(132,150,118));d.rectangle([0,0,W,.30*H],fill=(176,184,136))
    P([(0,.34),(.10,.22),(.18,.32),(.28,.18),(.40,.36),(.40,.60),(0,.60)],(104,128,112),1,6);P([(.60,.30),(.72,.20),(.82,.32),(.92,.16),(1,.30),(1,.58),(.60,.58)],(96,120,108),1,6);P([(0,.52),(.4,.48),(.4,.75),(0,.75)],(128,104,66),1,6);P([(.6,.50),(1,.46),(1,.75),(.6,.75)],(120,98,62),1,6)
    d.line([(.02*W,.66*H),(.12*W,.60*H),(.06*W,.55*H),(.20*W,.51*H)],fill=(196,170,112),width=int(.035*W),joint='curve');d.line([(.98*W,.58*H),(.86*W,.55*H),(.92*W,.50*H)],fill=(170,190,180),width=int(.03*W),joint='curve')
    P([(.06,1.0),(.10,.74),(.26,.62),(.40,.58),(.60,.58),(.75,.62),(.91,.74),(.95,1.0)],(62,58,44));P([(.36,.58),(.64,.58),(.62,.72),(.50,.76),(.38,.72)],(236,190,130),1,7)
    P([(.27,.66),(.25,.34),(.31,.16),(.42,.09),(.58,.09),(.69,.16),(.75,.34),(.73,.66),(.63,.62),(.65,.36),(.58,.19),(.42,.19),(.35,.36),(.37,.62)],(58,38,28));P([(.345,.24),(.40,.15),(.60,.15),(.655,.24),(.665,.42),(.62,.54),(.55,.60),(.45,.60),(.38,.54),(.335,.42)],(244,204,146))
    P([(.36,.24),(.42,.14),(.5,.12),(.58,.14),(.64,.24),(.5,.17)],(58,38,28),0)
    ow=dict(calm=.62,side=.62,sidel=.62,wide=1.05,wink=.62,happy=0,flat=.40,sleep=0,smug=.45).get(ex,.62);gx=dict(side=.55,sidel=-.55,flat=.0).get(ex,0);lw=max(5,int(.011*W))
    for i,x in enumerate((.42,.58)):
        cy=.345;rx_,ry_=.062*W,.040*H*max(ow,.01)
        if ow==0 or(ex=='wink' and i==1):d.arc([x*W-rx_,(cy-.03)*H,x*W+rx_,(cy+.03)*H],200 if ex in('happy','wink') else 20,340 if ex in('happy','wink') else 160,fill=INK,width=lw+3)
        else:
            d.ellipse([x*W-rx_,cy*H-ry_,x*W+rx_,cy*H+ry_],fill=(250,246,232),outline=INK,width=lw);px=x*W+gx*rx_*.8;r=.022*W*(1.15 if ex!='wide' else .8);d.ellipse([px-r,cy*H-r,px+r,cy*H+r],fill=(70,44,28))
            if ex in('flat','smug','calm','side','sidel'):d.line([(x*W-rx_*1.1,cy*H-ry_*.95),(x*W+rx_*1.1,cy*H-ry_*.95)],fill=INK,width=lw+3)
        bz=dict(wide=-.030,flat=.008,smug=-.012).get(ex,0);d.line([(x*W-rx_*.9,(.292+bz+(.012 if ex=='smug' and i else 0))*H),(x*W+rx_*.9,(.292+bz-(.012 if ex=='smug' and i else 0))*H)],fill=(120,84,50),width=lw)
        d.ellipse([(x+(-.035 if i==0 else .035))*W-.035*W,.415*H-.016*H,(x+(-.035 if i==0 else .035))*W+.035*W,.415*H+.016*H],fill=(240,176,128))
    d.line([(.505*W,.35*H),(.485*W,.435*H),(.52*W,.44*H)],fill=INK,width=lw,joint='curve');my=.495
    if ex=='wide':d.ellipse([.47*W,(my-.018)*H,.53*W,(my+.024)*H],fill=(130,50,44),outline=INK,width=lw)
    elif ex=='flat':d.line([(.455*W,my*H),(.545*W,my*H)],fill=INK,width=lw+2)
    elif ex in('happy','wink'):d.chord([.435*W,(my-.045)*H,.565*W,(my+.030)*H],10,170,fill=(150,56,48),outline=INK,width=lw)
    elif ex=='sleep':d.ellipse([.485*W,(my-.010)*H,.515*W,(my+.012)*H],fill=(130,50,44),outline=INK,width=lw)
    else:d.arc([.445*W,(my-.034)*H,.555*W,(my+.014)*H],15,165 if ex!='smug' else 120,fill=(140,58,46),width=lw+4)
    P([(.18,.92),(.30,.85),(.52,.85),(.68,.89),(.66,.95),(.44,.955),(.26,.97)],(240,196,140));P([(.40,.88),(.62,.83),(.78,.88),(.74,.935),(.56,.945),(.42,.93)],(246,206,150));[d.line([(.46*W+i*.055*W,.905*H),(.455*W+i*.055*W,.935*H)],fill=INK,width=lw-1) for i in range(4)]
def mona(S,p,s=1.,R=None,ex='calm',fr=1,gl=0):
    R=I3 if R is None else R;p=A(p,float);q=lambda v:p+R@(A(v,float)*s)
    if fr:
        S.box((1.08*s,.12*s,1.42*s),q((0,.05,0)),GOLD2,R);S.box((1.00*s,.14*s,1.34*s),q((0,.03,0)),GOLD,R);S.box((.78*s,.15*s,1.10*s),q((0,.015,0)),GOLD2,R);[S.box((.17*s,.18*s,.17*s),q((a*.47,.02,b*.64)),(240,196,96),R@ry(45)) for a in(-1,1) for b in(-1,1)]
    else:S.box((.74*s,.05*s,1.02*s),q((0,.02,0)),(120,84,54),R)
    S.box((.70*s,.03*s,.98*s),q((0,-.075 if fr else -.02,0)),(132,150,118),R,front=img(('mona',ex),.70,.98,(132,150,118),lambda im,d:_mona(im,ex),8,1000),jit=0)
    if gl:S.limb(q((-.28,-.10,.10)),q((-.08,-.10,.40)),.035*s,(236,246,250),ink=False);S.limb(q((-.20,-.10,.0)),q((.06,-.10,.40)),.02*s,(236,246,250),ink=False)
def junk(S,p,w,h,k):
    """other people's paintings"""
    x,y,z=p;S.box((w+.20,.10,h+.20),(x,y,z),GOLD2 if k%2 else GOLD);C_=[(96,120,140),(150,110,80),(110,130,90),(140,90,96)][k%4]
    def f(im,d):
        W,H=im.size;r=random.Random(k)
        if k%3==0:d.polygon([(0,.7*H),(.3*W,.4*H),(.55*W,.65*H),(.8*W,.35*H),(W,.6*H),(W,H),(0,H)],fill=(80,104,70));d.ellipse([.65*W,.12*H,.82*W,.12*H+.17*W],fill=(244,220,130),outline=INK,width=7)
        elif k%3==1:d.rectangle([.28*W,.55*H,.72*W,H],fill=(70,50,60),outline=INK,width=7);d.ellipse([.33*W,.18*H,.67*W,.58*H],fill=(236,196,160),outline=INK,width=8);[d.ellipse([x_*W-7,.36*H-7,x_*W+7,.36*H+7],fill=INK) for x_ in(.43,.57)];d.line([(.43*W,.48*H),(.57*W,.48*H)],fill=INK,width=8)
        else:d.ellipse([.25*W,.45*H,.75*W,.85*H],fill=(196,80,60),outline=INK,width=8);d.ellipse([.5*W,.35*H,.85*W,.7*H],fill=(226,176,70),outline=INK,width=8)
    S.box((w,.06,h),(x,y-.05,z),C_,front=img(('junk',k,round(w,2)),w,h,C_,f,8,500),jit=0)
def gallery(S,mid=None,ex='calm',c=WALL,d=1.,gz=2.05,t=0):
    """mid: 'mona', 'gap' or None"""
    k=lambda q:dk_(q,d);S.box((12,.1,7),(0,2.6,3.4),k(c),ink=False,jit=0);S.box((12,.14,1.0),(0,2.54,.5),k((92,60,44)));S.box((12,.18,.12),(0,2.50,1.02),k(GOLD2));S.box((12,.22,.30),(0,2.50,5.0),k(GOLD));S.box((12,12,.06),(0,-1.5,-.03),k(PARQ),ink=False,jit=0)
    [S.box((12,.03,.02),(0,-5+.55*i,.01),k((112,72,46)),ink=False) for i in range(14)];[S.box((.03,.55,.02),(-4+1.1*i+.55*(j%2),-4.7+.55*j,.01),k((112,72,46)),ink=False) for i in range(8) for j in range(13)]
    for i,(x,z,w,h) in enumerate(((-1.75,2.15,.85,1.05),(1.75,2.05,.95,.75),(-1.70,3.75,1.0,.75),(1.72,3.55,.75,1.0),(0,4.05,1.2,.7),(-3.2,2.6,1.0,1.3),(3.2,2.7,1.0,1.3))):junk(S,(x,2.50,z),w,h,i)
    if mid=='mona':mona(S,(0,2.42,gz),1.,None,ex)
    if mid=='gap':
        S.box((1.00,.02,1.36),(0,2.54,gz),k(tuple(min(255,int(q*1.45)) for q in c)),ink=False);[S.box((.05,.10,.09),(x,2.48,gz+z),(170,150,110)) for x in(-.32,.32) for z in(-.50,.50)]
    if mid:card(S,(0,2.44,1.18),.62,.17,'mlab',(240,214,140),lambda im,d_:txt(im,'MONA LISA',.5,.54,int(im.width*.17)))
def rope(S,y=1.5,x=1.15):
    for q in(-x,x):S.box((.10,.10,.95),(q,y,.48),GOLD);S.box((.18,.18,.10),(q,y,.98),GOLD,rz(45));S.box((.30,.30,.06),(q,y,.03),GOLD2)
    P=[(lp(-x,x,i/8),y,.88-.26*math.sin(math.pi*i/8)) for i in range(9)];[S.limb(a,b,.06,(170,40,48)) for a,b in zip(P,P[1:])]
def louvre(S,t=0,sky=(176,206,226)):
    bg(S,sky,16);S.box((60,.1,24),(0,16.02,30.9),sky,ink=False,jit=0,flag=1);S.box((40,30,.1),(0,8,-.05),(206,190,160),ink=False,jit=0);c=(236,220,184)
    S.box((12,2,3.4),(0,9,1.7),c);S.box((12.3,2.2,.2),(0,9,3.45),dk_(c,.86));S.box((12,1.9,1.0),(0,9,4.0),(110,122,140),top=.92);S.box((2.6,2.4,4.0),(0,8.8,2.0),c);S.box((2.8,2.6,.2),(0,8.8,4.05),dk_(c,.86));S.box((2.6,2.3,1.5),(0,8.8,4.85),(110,122,140),top=.55)
    for i in range(11):
        x=-5+1.*i
        if abs(x)>1.4:[S.box((.42,.06,.8),(x,7.96,z),(90,110,130)) for z in(1.0,2.5)]
    S.box((1.0,.1,1.7),(0,7.56,.85),(110,74,50));[S.box((.42,.06,.8),(x,7.56,2.9),(90,110,130)) for x in(-.8,.8)]
    x,y=-3.0,14.5;[S.limb((x+q*1.0,y,0),(x+q*.32,y,3.6),.18,(120,96,84)) for q in(-1,1)];[S.limb((x+q*.32,y,3.6),(x+q*.06,y,8.4),.14,(120,96,84)) for q in(-1,1)];[S.box((w,.2,.16),(x,y,z),(120,96,84)) for w,z in((1.7,1.7),(.95,3.6),(.4,6.4))];S.box((.16,.16,.8),(x,y,8.7),(120,96,84),top=.3)
def exitdoor(S,op=0,knob=1,glow=0):
    c=(150,140,124);[S.box((3.4,.14,6),(q*2.62,2.0,3),c,ink=False,jit=0) for q in(-1,1)];S.box((2.2,.14,3),(0,2.0,4.35),c,ink=False,jit=0);[S.box((.08,.10,.05),(x,1.92,z),dk_(c,.8)) for x,z in((-2,1.2),(-1.6,2.8),(1.7,1.9),(2.1,3.2),(1.5,.7))];S.box((12,8,.06),(0,-1.5,-.03),(120,108,98),ink=False,jit=0)
    [S.box((.18,.26,2.95),(q*.98,1.95,1.47),(104,80,60)) for q in(-1,1)];S.box((2.14,.26,.2),(0,1.95,2.95),(104,80,60));card(S,(0,1.82,3.35),.85,.32,'sortie',(60,110,80),lambda im,d:txt(im,'EXIT',.5,.54,int(im.width*.34),(250,246,226)))
    bg(S,(250,236,180) if glow else (180,206,226),8);S.box((8,6,.05),(0,5,-.02),(226,214,184),ink=False,flag=1,jit=0);a=-100*op;R=rz(a);q=lambda v:A([-.90,1.95,0])+R@A(v,float);S.box((1.80,.12,2.82),q((.90,0,1.43)),(86,112,96),R);[S.box((1.3,.05,.95),q((.90,-.08,z)),(104,132,114),R) for z in(.80,2.05)]
    if knob:S.box((.16,.16,.16),q((1.62,-.14,1.38)),(232,190,80),R)
    else:S.box((.12,.04,.12),q((1.62,-.08,1.38)),(24,22,28),R)
    S.box((.16,.05,.24),q((1.62,-.07,1.12)),(150,150,160),R)
def trunk(S,p,op=0,s=1.,c=(120,78,52)):
    x,y,z=p;S.box((1.5*s,.85*s,.72*s),(x,y,z+.36*s),c);[S.box((.12*s,.90*s,.76*s),(x+q*s,y,z+.37*s),(84,56,40)) for q in(-.55,.55)];S.box((.20*s,.06*s,.22*s),(x,y-.44*s,z+.58*s),(214,178,90));R=rx(-op);h=A([x,y+.42*s,z+.73*s]);S.box((1.54*s,.88*s,.20*s),h+R@A([0,-.42*s,.10*s]),dk_(c,1.12),R);[S.box((.13*s,.92*s,.23*s),h+R@A([q*s,-.42*s,.10*s]),(84,56,40),R) for q in(-.55,.55)]
def room(S,d=1.,c=(150,136,104)):
    k=lambda q:dk_(q,d);S.box((9,.1,6),(0,2.5,3),k(c),ink=False,jit=0);[S.box((.16,.03,6),(-3+.75*i,2.44,3),k(dk_(c,.88)),ink=False) for i in range(9)];S.box((9,8,.06),(0,-1,-.03),k((110,76,54)),ink=False,jit=0);S.box((9,.12,.22),(0,2.43,.11),k((92,62,46)))
    S.box((.95,.08,1.15),(-1.35,2.42,2.75),k((96,66,48)));S.box((.78,.09,.98),(-1.35,2.40,2.75),k((54,70,116)),flag=1);S.box((.05,.10,1.0),(-1.35,2.38,2.75),k((96,66,48)));S.box((.8,.10,.05),(-1.35,2.38,2.75),k((96,66,48)))
def easel(S,p,key,fn,w=.8,h=1.0,c=(248,244,230)):
    x,y,z=p;[S.limb((x+q*.34,y+.05,0),(x+q*.08,y+.12,z+h*.75),.06,(168,116,72)) for q in(-1,1)];S.limb((x,y+.5,0),(x,y+.12,z+h*.7),.06,(150,100,62));S.box((w*1.1,.10,.06),(x,y-.02,z-h/2-.04),(168,116,72));card(S,(x,y,z),w,h,key,c,fn,R=rx(-6))
