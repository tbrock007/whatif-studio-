"""sanfran.py : San Francisco, 1859 to 1880. an emperor nobody elected, steep streets, a newspaper, sleepy senators, polite cops, home made money, a bridge that is not there yet"""
import outback as _O                                                     # first : it resets the shirt painter
from berlin import *
from sea import ocean
import people as _P
BT=60/136.;SKYF=(186,212,222);FOG=(206,214,218);GLD=(236,190,74);NBL=(44,62,116);COB=(168,158,150);CREAM=(244,234,206)
_w=lambda c,**k:dict(dict(sk=(244,206,178),B=(.56,.36,.74),H=(.47,.42,.55),c=c,pc=dk_(c,.8),hip=.82,hair=(110,70,44),bob=1,skirt=.78,eye=.135,brow=((88,56,36),14),ey=.44,nose='line',cheek=1,hat='bonnet'),**k)
_m=lambda c,pc,**k:dict(dict(sk=(238,194,160),B=(.62,.39,.80),H=(.48,.43,.56),c=c,pc=pc,hip=.82,hair=(90,62,44),eye=.125,brow=((74,50,38),18),ey=.45,nose='wedge'),**k)
SPEC.update({
 'nor':_m(NBL,(54,66,104),B=(.72,.45,.84),H=(.52,.46,.60),sk=(240,196,164),hair=(86,58,42),beard=(96,66,46),tache=(96,66,46),eye=.125,brow=((74,48,34),24),ey=.40,hat='beaver',ep=1,bags=0),
 'nob':_m((120,84,62),(92,78,70),B=(.70,.44,.82),H=(.52,.46,.60),sk=(240,196,164),beard=(96,66,46),tache=(96,66,46),brow=((74,48,34),24),ey=.40,hat='top'),
 'edi':_m((90,110,104),(70,70,80),hair=(190,186,180),glass=1,bald=1,brow=((160,154,148),18),hat='visor3'),
 'pcp':_m((38,54,98),(32,42,78),B=(.68,.42,.86),tache=(110,76,50),hat='cop3',star=1),
 'pc2':_m((38,54,98),(32,42,78),B=(.58,.37,.88),hair=(200,150,80),brow=((170,122,60),16),nose='line',hat='cop3',star=1),
 'pc3':_m((38,54,98),(32,42,78),B=(.76,.47,.80),hair=(40,32,32),sk=(222,172,138),tache=(44,34,34),hat='cop3',star=1),
 'chf':_m((30,40,70),(28,34,56),B=(.80,.50,.84),H=(.54,.47,.57),hair=(170,164,158),brow=((150,144,138),24),tache=(184,178,170),bald=1,star=2,hat=''),
 'sn1':_m((44,44,56),(40,40,50),B=(.80,.50,.80),hair=(226,222,214),brow=((200,196,188),24),bald=1,bags=1,hat=''),
 'sn2':_m((70,58,70),(50,46,56),B=(.60,.38,.84),hair=(200,196,190),brow=((176,170,164),20),goat=(206,202,196),glass=1,hat=''),
 'sn3':_m((56,70,66),(46,52,54),hair=(150,110,76),brow=((126,90,60),18),tache=(160,118,80),hat=''),
 'sol':_m((48,66,112),(120,146,180),B=(.70,.44,.84),hair=(150,96,56),brow=((126,80,46),22),tache=(160,104,60),hat='kepi3'),
 'mex':_m((96,44,52),(60,48,56),sk=(214,160,122),B=(.64,.40,.82),hair=(34,28,30),brow=((34,28,30),22),tache=(36,30,32),goat=(36,30,32),hat=''),
 'cen':_m((116,120,96),(80,80,80),B=(.54,.34,.82),hair=(190,130,70),brow=((160,106,56),15),nose='line',glass=1,hat='bowl3'),
 'lnd':_w((110,90,130),hair=(190,186,182),brow=((160,154,150),16),nose='wedge',hat='',bags=1,cheek=0),
 'tm1':_m((130,92,66),(90,84,78),hat='bowl3',tache=(90,62,44)),'tm2':_m((84,112,120),(80,76,84),hair=(196,150,84),brow=((166,120,62),15),nose='line',cheek=1,hat='cab'),'tm3':_m((64,62,76),(56,54,66),hair=(60,46,40),goat=(60,46,40),hat='top'),'tm4':_m((150,120,80),(96,76,60),sk=(168,116,84),hair=(36,30,30),brow=((34,28,28),18),hat='bowl3'),
 'tw1':_w((176,84,84)),'tw2':_w((92,130,120),hair=(206,150,76),brow=((170,118,56),13)),'tw3':_w((196,150,90),sk=(180,126,92),hair=(40,32,32),brow=((38,30,30),14))})
SP_=('nor','nob','edi','pcp','pc2','pc3','chf','sn1','sn2','sn3','sol','mex','cen','lnd','tm1','tm2','tm3','tm4','tw1','tw2','tw3');TOWN=('tm1','tw1','tm2','tw2','tm3','tw3','tm4');COPS=('pcp','pc2','pc3');_t7=_P.ttex
def tt7(who,w,h,v,holes=0):
    if who not in SP_:return _t7(who,w,h,v,holes)
    s=SPEC[who]
    def mk():
        im=paint(w,h,s['c']);W,H=im.size;d=ImageDraw.Draw(im);wt=(250,246,234);Q=lambda P,f,lw=8:(d.polygon([(x*W,y*H) for x,y in P],fill=f),d.line([(x*W,y*H) for x,y in P+[P[0]]],fill=INK,width=lw,joint='curve'));dot=lambda x,y,r=12,f=GLD:d.ellipse([x*W-r,y*H-r,x*W+r,y*H+r],fill=f,outline=INK,width=6)
        def star(x,y,r,f=GLD):P=[(x*W+r*sn(a*.628)*(1 if a%2==0 else .45),y*H-r*cs(a*.628)*(1 if a%2==0 else .45)) for a in range(10)];d.polygon(P,fill=f);d.line(P+[P[0]],fill=INK,width=6,joint='curve')
        if who=='nor':
            wob(d,(.5*W,.10*H),(.5*W,H),7);Q([(.34,0),(.66,0),(.62,.10),(.38,.10)],(180,50,54),7);[(dot(.36,y,15),dot(.64,y,15),d.line([(.39*W,y*H),(.61*W,y*H)],fill=GLD,width=9)) for y in(.20,.36,.52,.68)];Q([(0,.80),(1,.80),(1,.90),(0,.90)],(150,46,50),7);Q([(.42,.78),(.58,.78),(.58,.92),(.42,.92)],GLD,7)
            star(.17,.30,40);Q([(.78,.20),(.90,.20),(.90,.30),(.78,.30)],(190,60,60),5);dot(.84,.37,22);Q([(.08,.62),(.24,.60),(.25,.72),(.09,.74)],(110,92,80),6);[d.line([((.08+.04*i)*W,.59*H),((.08+.04*i)*W,.63*H)],fill=wt,width=6) for i in range(4)]
        elif s.get('star'):
            wob(d,(.5*W,.12*H),(.5*W,H),7);Q([(.36,0),(.64,0),(.5,.14)],wt);[(dot(.40,y,10),dot(.60,y,10)) for y in(.24,.40,.56)];Q([(0,.76),(1,.76),(1,.87),(0,.87)],(34,30,36),7);Q([(.43,.74),(.57,.74),(.57,.89),(.43,.89)],GLD,6);star(.80,.28,42 if s['star']==2 else 34,(214,218,226) if s['star']==1 else GLD)
            if s['star']==2:Q([(0,0),(.20,0),(.14,.08),(0,.10)],GLD,6);Q([(1,0),(.80,0),(.86,.08),(1,.10)],GLD,6)
        elif who=='sol':wob(d,(.5*W,.12*H),(.5*W,H),7);Q([(.36,0),(.64,0),(.58,.10),(.42,.10)],(30,40,80),6);[(dot(.36,y,12),dot(.64,y,12)) for y in(.20,.36,.52)];Q([(0,.72),(1,.72),(1,.84),(0,.84)],(200,70,60),7);Q([(0,0),(.20,0),(.14,.09),(0,.10)],GLD,6);Q([(1,0),(.80,0),(.86,.09),(1,.10)],GLD,6)
        elif who in('tw1','tw2','tw3','lnd'):
            Q([(.34,0),(.66,0),(.60,.14),(.40,.14)],wt);wob(d,(.5*W,.14*H),(.5*W,H),6);[dot(.5,y,9,wt) for y in(.26,.42,.58,.74)];Q([(0,.84),(1,.82),(1,.92),(0,.94)],dk_(s['c'],.7),7)
            if who=='lnd':Q([(.24,.24),(.76,.24),(.84,1),(.16,1)],wt)
        elif who=='edi':Q([(.30,0),(.70,0),(.5,.5)],wt);Q([(.42,.04),(.58,.04),(.64,.16),(.5,.10),(.36,.16)],(40,40,50),6);wob(d,(.5*W,.5*H),(.5*W,H),7);[dot(x,y,26,(30,28,34)) for x,y in((.2,.5),(.78,.7))]
        elif who=='mex':Q([(.32,0),(.68,0),(.5,.46)],wt);Q([(.44,.03),(.56,.03),(.57,.28),(.43,.28)],(34,34,44),6);Q([(.0,.10),(.14,.0),(.96,.86),(.84,1)],(70,130,90),7);[dot(.5,y,10) for y in(.62,.80)]
        else:
            Q([(.32,0),(.68,0),(.5,.44)],wt);Q([(.40,.04),(.60,.04),(.64,.15),(.5,.10),(.36,.15)],{'sn1':(40,40,50),'nob':(170,60,56)}.get(who,(120,50,60)),6);Q([(.34,0),(.5,.48),(.34,.40),(.18,.06)],dk_(s['c'],.8));Q([(.66,0),(.5,.48),(.66,.40),(.82,.06)],dk_(s['c'],.8));wob(d,(.5*W,.48*H),(.5*W,H),7);[dot(.5,y,10) for y in(.62,.82)];d.arc([.18*W,.56*H,.5*W,.80*H],10,170,fill=GLD,width=8)
        return im
    return tex(('HT',who,v,holes),mk)
_P.ttex=tt7;_b7=bloke
def beaver(S,h,HR,z,H,n,s=1.,t=0):
    """the tall fur hat, feathers and a rosette"""
    c=(92,70,58);S.box((H[0]+.30,H[1]+.26,.055),h((0,0,z+.03)),c,HR,name=n);S.box((H[0]-.02,H[1]-.02,.36*s),h((0,.02,z+.22*s)),c,HR,name=n,top=1.10);S.box((H[0]+.03,H[1]+.02,.08),h((0,.02,z+.09)),GLD,HR,name=n)
    S.box((.17,.05,.17),h((.17,-H[1]/2-.02,z+.17)),(200,56,54),HR@ry(45),name=n);S.box((.09,.06,.09),h((.17,-H[1]/2-.035,z+.17)),GLD,HR@ry(20),name=n)
    for i,(q,f) in enumerate(((.0,(214,70,60)),(.08,(250,246,234)),(.16,(70,120,170)))):S.box((.10,.04,.46),h((.14+q,-.05+.05*i,z+.56+.02*i)),f,HR@ry(10+13*i+3*sn(t*5+i)),name=n,top=.45)
def bloke(S,who,pos,yaw=0,hat=None,ep=None,sash=None,**k):
    if who not in SP_ and hat not in('beaver','crown3'):return _b7(S,who,pos,yaw,hat,**k)
    s=SPEC[who];hh=s.get('hat','') if hat is None else hat;own=('beaver','top','visor3','cop3','kepi3','bowl3','bonnet','cab','crown3');r=_b7(S,who,pos,yaw,hat='' if hh in own else hh,**k);H=s['H'];z=H[2]/2;h,HR,T,TR=r['h'],r['HR'],r['T'],r['TR'];n=who+'.hat';zt=s['hip']+s['B'][2]
    if s.get('ep') if ep is None else ep:
        for q in(-1,1):
            e=(q*(s['B'][0]/2+.03),0,zt+.0);S.box((.30,.36,.07),T(e),GLD,TR@ry(q*10),name=n+'e');[S.box((.05,.06,.13),T((q*(s['B'][0]/2+.17),-.13+.065*i,zt-.09)),dk_(GLD,.9 if i%2 else 1.06),TR@ry(-q*12),name=n+'e') for i in range(5)]
    if who=='nor' or s.get('beard'):S.box((.36,.10,.26),h((0,-H[1]/2+.02,-z-.07)),s.get('beard') or (96,66,46),HR,top=1.25,name=n+'b')
    if hh=='beaver':beaver(S,h,HR,z,H,n)
    elif hh=='crown3':S.box((H[0]+.06,H[1]+.06,.12),h((0,0,z+.06)),(250,206,70),HR,name=n);[S.box((.13,.05,.18),h((-.20+.13*i,-H[1]/2-.02,z+.19)),(250,206,70),HR@ry(0),name=n,top=.15) for i in range(4)];[S.box((.13,.05,.18),h((-.20+.13*i,H[1]/2+.02,z+.19)),(226,180,54),HR,name=n,top=.15) for i in range(4)]
    elif hh=='top':S.box((H[0]+.26,H[1]+.22,.05),h((0,0,z+.03)),(40,36,46),HR,name=n);S.box((H[0]-.02,H[1]-.02,.38),h((0,.01,z+.23)),(40,36,46),HR,name=n,top=1.04);S.box((H[0]+.01,H[1]+.01,.08),h((0,.01,z+.09)),(120,60,64),HR,name=n)
    elif hh=='bowl3':c=dk_(s['c'],.62);S.box((H[0]+.24,H[1]+.20,.05),h((0,0,z+.03)),c,HR,name=n);S.box((H[0]+.02,H[1]+.02,.21),h((0,.01,z+.14)),c,HR,name=n,top=.72)
    elif hh=='visor3':S.box((H[0]+.06,H[1]+.05,.08),h((0,0,z-.02)),(70,130,100),HR,name=n);S.box((.44,.22,.04),h((0,-H[1]/2-.12,z-.03)),(90,160,120),HR@rx(14),name=n)
    elif hh=='cop3':c=(30,42,80);S.box((H[0]+.07,H[1]+.06,.13),h((0,0,z+.05)),c,HR,name=n);S.box((H[0]+.18,H[1]+.16,.10),h((0,.01,z+.15)),dk_(c,1.25),HR,name=n,top=.94);S.box((.42,.18,.04),h((0,-H[1]/2-.10,z-.01)),(22,22,30),HR@rx(12),name=n);S.box((.13,.04,.13),h((0,-H[1]/2-.05,z+.10)),GLD,HR@ry(45),name=n)
    elif hh=='kepi3':c=(40,56,102);S.box((H[0]+.07,H[1]+.07,.20),h((0,-.01,z+.09)),c,HR@rx(8),name=n,top=.84);S.box((.42,.20,.04),h((0,-H[1]/2-.12,z-.01)),(24,24,32),HR@rx(12),name=n);S.box((.20,.04,.08),h((0,-H[1]/2-.05,z+.10)),GLD,HR,name=n)
    elif hh=='cab':c=dk_(s['c'],.7);S.box((H[0]+.18,H[1]+.18,.13),h((0,0,z+.05)),c,HR@rx(5),name=n,top=.84);S.box((.40,.20,.045),h((0,-H[1]/2-.12,z)),dk_(c,.8),HR@rx(12),name=n)
    elif hh=='bonnet':c=dk_(s['c'],1.15);S.box((H[0]+.20,H[1]+.10,.16),h((0,.04,z+.07)),c,HR,name=n,top=.8);S.box((H[0]+.28,.14,.06),h((0,-H[1]/2,z+.05)),(250,246,234),HR@rx(-20),name=n);S.box((.14,.10,.14),h((.24,-.08,z+.15)),(220,90,90),HR@ry(30),name=n);[S.box((.05,.06,.34),h((q*(H[0]/2+.07),-.06,-.08)),c,HR,name=n) for q in(-1,1)]
    if sash:
        S.box((.26,.03,1.02),T((0,-s['B'][1]/2-.05,s['hip']+.42)),sash,TR@ry(38),name=n+'s')
    return r
def cane(S,top,bot,c=(110,70,44)):S.limb(bot,top,.06,c);S.box((.11,.11,.11),top,GLD);S.box((.08,.08,.07),bot,GLD)
def norton(S,pos,yaw=0,tap=None,**k):
    """the emperor with his cane in the right hand. tap: 0..1, how high the cane is lifted"""
    k.setdefault('hr',(.56,-.40,1.02+(tap or 0)*.5));k.setdefault('hl',(-.62,-.06,.98));k.setdefault('brow','sly');k.setdefault('mouth','smirk');k.setdefault('eyes','half');r=bloke(S,'nor',pos,yaw,**k);a=r['R'][0];R=rz(yaw);cane(S,a+A([0,0,.06]),A(pos)+R@A([.66,-.56,.02+(tap or 0)*.5]));return r
def salute(S,who,pos,yaw=0,on=1,**k):
    s=SPEC[who];z=s['hip']+s['B'][2]+.1+s['H'][2]*.86;e=ea(on);return bloke(S,who,pos,yaw,hl=mixp((-.42,-.12,.86),(-s['H'][0]*.5-.05,-.34,z),e),hr=(.40,-.06,.84),**k)
def rowhouse(S,x,y,z,w,h,c,k=0,d=1.):
    C_=dk_(c,d);tr=dk_(CREAM,d);S.box((w,1.2,h+3),(x,y,z+h/2-1.5),C_);S.box((w*.50,.46,h*.74),(x-w*.18,y-.74,z+h*.48),dk_(C_,1.06));S.box((w*.58,.56,.12),(x-w*.18,y-.74,z+h*.86),tr)
    for a in(.28,.62):
        S.box((w*.34,.05,h*.20),(x-w*.18,y-.99,z+h*a),tr);S.box((w*.27,.06,h*.16),(x-w*.18,y-1.0,z+h*a),dk_((250,222,140) if (k+int(a*10))%3==0 else (96,120,140),d));S.box((w*.20,.05,h*.20),(x+w*.30,y-.62,z+h*(a+.10)),tr);S.box((w*.14,.06,h*.16),(x+w*.30,y-.63,z+h*(a+.10)),dk_((96,120,140),d))
    S.box((w*.24,.08,h*.25),(x+w*.30,y-.63,z+h*.13),dk_((120,60,50),d));S.box((w*1.06,1.34,.14),(x,y-.02,z+h),tr);S.box((w*.96,1.1,w*.52),(x,y,z+h+w*.28),dk_(C_,.82),top=.12);S.box((w*.24,.06,w*.20),(x,y-.50,z+h+w*.22),tr)
PAS=((206,120,104),(122,160,170),(232,196,120),(150,170,130),(190,140,170),(224,206,176),(120,136,176))
def street(S,t=0,y=6.5,sky=SKYF,d=1.,hill=.34,n=8,g=COB,fog=1,sun=0):
    bg(S,sky,22);S.box((80,.1,26),(0,22.02,31.9),sky,ink=False,jit=0,flag=1);S.box((50,44,.1),(0,10,-.05),dk_(g,d),ink=False,jit=0);r=random.Random(9)
    for i in range(40):S.box((.50,.30,.03),(-4.2+8.4*r.random(),-1.8+7*r.random(),.012),dk_(g,d*(.86+.22*r.random())),rz(6*rnd(i)),jit=.01,lw=5)
    for i in range(6):S.box((4.6,1,2.2+.9*i%2.4),(-9+3.6*i,17-.4*i,1.0+.24*i),dk_((150,168,170),d*(.92+.03*i)),top=.5)
    for i in range(n):rowhouse(S,-6.3+1.8*i,y+.02*i,hill*i-.4*hill,1.72,2.7+.5*((i*3)%3)/2,PAS[i%7],i,d)
    S.box((40,1.2,.12),(0,y-1.4,.06),dk_((196,188,176),d))
    for x in(-2.5,2.7):S.box((.10,.10,2.6),(x,y-1.5,1.3),dk_((50,54,62),d));S.box((.30,.30,.36),(x,y-1.5,2.75),(255,236,170),top=1.25,flag=1 if d<.8 else 0);S.box((.36,.36,.07),(x,y-1.5,2.97),dk_((50,54,62),d))
    if fog:[S.box((3.2,.05,.34),(((i*3.7+t*.35)%18)-9,13+.5*i,2.3+.55*i),(240,244,244),flag=2,ink=False) for i in range(5)]
def word(S,p,w,h,s,c=CREAM,f=INK,R=None,flag=1,lw=10):
    L=s.split('|');card(S,p,w,h,('wd',s,c,f,w),c,lambda im,d:[txt(im,l,.5,(.5+i)/len(L)+.012,int(min(im.height*.78/len(L),im.width*1.75/max(2,len(l)))),f) for i,l in enumerate(L)],R=R,flag=flag,lw=lw)
def _bust(im,d,cx,cy,r):
    W,H=im.size;X,Y=cx*W,cy*H;d.rectangle([X-r*1.25,Y+r*.85,X+r*1.25,Y+r*1.9],fill=NBL,outline=INK,width=6);[d.rectangle([X+q*r*1.1-r*.35,Y+r*.72,X+q*r*1.1+r*.35,Y+r*1.0],fill=GLD,outline=INK,width=5) for q in(-1,1)];d.rectangle([X-r*.7,Y-r*.8,X+r*.7,Y+r*.9],fill=(240,196,164),outline=INK,width=7);d.polygon([(X-r*.7,Y+r*.25),(X,Y+r*.42),(X+r*.7,Y+r*.25),(X+r*.6,Y+r*1.15),(X-r*.6,Y+r*1.15)],fill=(96,66,46),outline=INK);[d.ellipse([X+q*r*.32-r*.16,Y-r*.28,X+q*r*.32+r*.16,Y+r*.04],fill=(250,248,240),outline=INK,width=5) for q in(-1,1)];[d.ellipse([X+q*r*.32-r*.06,Y-r*.17,X+q*r*.32+r*.06,Y-r*.05],fill=INK) for q in(-1,1)]
    d.rectangle([X-r*1.05,Y-r*.95,X+r*1.05,Y-r*.76],fill=(92,70,58),outline=INK,width=6);d.rectangle([X-r*.72,Y-r*1.8,X+r*.72,Y-r*.90],fill=(92,70,58),outline=INK,width=6);d.polygon([(X+r*.35,Y-r*1.6),(X+r*.5,Y-r*2.5),(X+r*.85,Y-r*2.3),(X+r*.62,Y-r*1.5)],fill=(214,70,60),outline=INK)
def news(S,p,head,sub='',s=1.,R=None,flag=0,pic=1,key=''):
    """a newspaper front page"""
    def f(im,d):
        W,H=im.size;txt(im,'EVENING NEWS',.5,.055,int(W*.085),(90,84,80));d.line([(.05*W,.10*H),(.95*W,.10*H)],fill=INK,width=7);L=head.split('|')
        for i,l in enumerate(L):txt(im,l,.5,.19+.155*i,int(min(W*.185,W*1.72/max(3,len(l)))))
        y=.19+.155*len(L)-.06
        if sub:txt(im,sub,.5,y+.03,int(min(W*.085,W*1.5/len(sub))),(150,46,44));y+=.07
        if pic:d.rectangle([.30*W,(y+.02)*H,.70*W,.95*H],fill=(214,206,186),outline=INK,width=7);_bust(im,d,.5,(y+.02+.95)/2+.02,.105*W)
        for q in((.06,.27),(.73,.94)) if pic else((.06,.48),(.52,.94)):[d.line([(q[0]*W,(y+.05+.045*i)*H),(q[1]*W,(y+.05+.045*i)*H)],fill=(150,144,134),width=8) for i in range(int((.90-y)/.045))]
    R=I3 if R is None else R;S.box((1.10*s,.03*s,1.45*s),p,(240,234,216),R,front=img(('news',head,sub,pic),1.10,1.45,(240,234,216),f,9,800),flag=flag,jit=0)
def bill(S,p,s=1.,R=None,flag=0,k=0):
    """his own money. not a copy of a real note, just the idea"""
    def f(im,d):
        W,H=im.size;d.rectangle([.03*W,.06*H,.97*W,.94*H],outline=(60,110,80),width=12);txt(im,'50 CENTS',.64,.40,int(W*.135),(40,90,64));txt(im,'SIGNED: NORTON I',.64,.70,int(W*.055),(40,90,64));_bust(im,d,.21,.56,.085*W)
    S.box((1.0*s,.02*s,.52*s),p,(206,222,184),I3 if R is None else R,front=img(('nbill',),1.0,.52,(206,222,184),f,8,900),flag=flag,jit=0)
def newsroom(S,d=1.):
    k=lambda c:dk_(c,d);S.box((10,.1,6),(0,2.8,3),k((196,176,132)),ink=False,jit=0);S.box((10,.12,1.2),(0,2.74,.6),k((120,84,58)));S.box((10,10,.06),(0,-1,-.03),k((130,96,68)),ink=False,jit=0);S.box((1.5,.9,2.3),(-1.75,2.1,1.15),k((60,64,74)));S.box((1.7,1.0,.18),(-1.75,2.1,2.35),k((80,84,96)));S.limb((-1.75,1.6,2.3),(-1.2,1.3,3.0),.10,k(GLD));S.box((.5,.3,.5),(-1.75,1.55,1.5),k((240,234,216)))
    for j in range(2):
        for i in range(5):S.box((.52,.30,.10),(1.9+.03*rnd(i+j*9),2.2-.5*j,.06+.11*i),k((240,234,216)),rz(6*rnd(i*3+j)))
    [S.box((.40,.02,.52),(x,2.72,3.0+.05*rnd(int(x*9))),k((240,234,216)),ry(5*rnd(int(x*7)))) for x in(-.5,.1,.7,1.3)]
def table3(S,y=.2,x=0,w=2.2,z=1.0,c=(140,92,60)):S.box((w,.85,.09),(x,y,z),c);S.box((w-.1,.10,.95),(x,y-.30,z-.50),dk_(c,.82))
def congress(S,d=1.):
    k=lambda c:dk_(c,d);S.box((12,.1,8),(0,3.6,4),k((222,210,184)),ink=False,jit=0);S.box((12,12,.06),(0,0,-.03),k((120,60,62)),ink=False,jit=0)
    for x in(-2.7,-1.35,1.35,2.7):S.box((.42,.42,4.6),(x,3.1,2.3),k((244,238,222)));S.box((.62,.60,.22),(x,3.1,4.6),k((244,238,222)));S.box((.60,.58,.20),(x,3.1,.1),k((244,238,222)))
    S.box((2.0,.1,2.6),(0,3.4,2.9),k((246,240,226)));[S.box((.20,.12,2.6),(-.80+.40*i,3.38,2.9),k((196,64,60))) for i in range(5)];S.box((.84,.14,.9),(-.58,3.36,3.75),k((60,80,130)));S.box((7,.5,.5),(0,3.1,5.0),k((234,226,206)))
def map_mex(im,d):
    W,H=im.size;P=[(.10,.18),(.34,.16),(.46,.30),(.56,.28),(.66,.50),(.68,.66),(.78,.74),(.88,.60),(.96,.62),(.90,.80),(.74,.88),(.54,.78),(.42,.62),(.34,.44),(.20,.30)];d.rectangle([0,0,W,H],fill=(150,190,206));d.polygon([(0,0),(W,0),(W,.24*H),(.70*W,.30*H),(.64*W,.40*H),(.56*W,.28*H),(.46*W,.30*H),(.34*W,.16*H),(.10*W,.18*H),(0,.20*H)],fill=(214,202,166));d.polygon([(x*W,y*H) for x,y in P],fill=(226,160,90));d.line([(x*W,y*H) for x,y in P+[P[0]]],fill=INK,width=10,joint='curve')
    d.polygon([(.07*W,.20*H),(.11*W,.22*H),(.24*W,.58*H),(.20*W,.58*H)],fill=(226,160,90),outline=INK);txt(im,'MEXICO',.50,.545,int(W*.075))
def bay(S,t,sky=(190,214,226),d=1.,oc=1,low=0):
    bg(S,sky,24);S.box((90,.1,28),(0,24.02,32.9),sky,ink=False,jit=0,flag=1)
    for i,(x,w,h) in enumerate(((-7,7,2.4),(-1.5,6,1.7),(4,7.5,2.9),(9,6,2.0))):S.box((w,.5,h),(x,22-.2*i,h/2-.3),dk_((136,156,130),d*(1-.05*(i%2))),top=.5)
    if oc:ocean(S,t,y0=2.2,y1=17,x0=-9,x1=9,step=1.9,amp=.07)
def span(S,y=11,grow=(1,1,1),d=1.,cars=0,t=0):
    """the bridge. grow: tower left, tower right, deck"""
    c=dk_((150,160,176),d);X=(-2.5,2.5);Z=7.4
    for x,g in zip(X,grow):
        if g>.01:z=Z*g;[S.box((.26,.30,z),(x+q*.34,y,z/2-.1),c) for q in(-1,1)];[S.box((.80,.24,.16),(x,y,Z*f),c) for f in(.42,.64,.86,.98) if f<g]
    g=grow[2]
    if g>.01:
        L=9*g;S.box((2*L,.9,.22),(0,y,2.35),dk_(c,.86));S.box((2*L,.1,.16),(0,y-.46,2.52),c);N=14
        P=[(-9,2.6)]+[(-2.5+5*i/N,2.9+4.4*((2*i/N-1)**2)) for i in range(N+1)]+[(9,2.6)]
        for a,b in zip(P,P[1:]):
            if abs(a[0])<=L and abs(b[0])<=L+1:S.limb((a[0],y-.3,a[1]),(b[0],y-.3,b[1]),.09,c)
        for a in P[1:-1]:
            if abs(a[0])<L:S.limb((a[0],y-.3,2.5),(a[0],y-.3,a[1]),.035,c)
        for q in(-1,1):
            for i in range(1,7):
                x=2.5+i*.93
                if x<L:S.limb((q*x,y-.3,2.5),(q*x,y-.3,7.3-i*.67),.035,c)
    if cars:
        for i in range(6):x=((i*3.1+t*2.6)%18)-9;S.box((.62,.34,.22),(x,y-.1,2.62),((206,58,50),(250,206,90),(70,110,150))[i%3]);S.box((.34,.32,.20),(x-.04,y-.1,2.80),(240,236,224))
def gull(S,p,t,s=1.):
    x,y,z=p;a=26*sn(t*9);S.box((.34*s,.14*s,.12*s),p,(250,248,240));[S.box((.42*s,.12*s,.03*s),(x+q*.02,y,z+.06*s),(226,228,230),rz(90)@ry(q*a)) if 0 else S.limb((x,y,z+.03*s),(x+.10*s,y-q*.36*s,z+.16*s+.16*s*sn(t*9)),.08*s,(236,236,234)) for q in(-1,1)];S.box((.10*s,.05*s,.04*s),(x-.20*s,y,z),(240,170,60))
WLL=(150,140,110)
def smallroom(S,d=1.,lid=0):
    """nine feet by six, seen like a dollhouse"""
    k=lambda c:dk_(c,d);S.box((2.9,.10,2.7),(0,1.55,1.35),k(WLL));[S.box((.05,.02,2.6),(-1.3+.325*i,1.49,1.35),k(dk_(WLL,.88)),ink=False) for i in range(9)];[S.box((.10,2.3,2.7),(q*1.45,.45,1.35),k(dk_(WLL,.9))) for q in(-1,1)];S.box((2.9,2.3,.10),(0,.45,-.05),k((120,82,58)));[S.box((.04,2.3,.02),(-1.2+.4*i,.45,.01),k((92,62,44)),ink=False) for i in range(7)]
    S.box((1.0,1.9,.34),(-.88,.55,.28),k((110,74,50)));S.box((.96,1.84,.20),(-.88,.55,.50),k((222,214,196)));S.box((.98,1.1,.06),(-.88,.22,.62),k((130,90,96)));S.box((.62,.34,.16),(-.88,1.24,.66),k((246,242,230)))
    S.box((.62,.06,.80),(.72,1.49,1.85),k((96,66,48)));S.box((.50,.07,.68),(.72,1.48,1.85),k((50,64,110)),flag=1)
    for i,(x,z) in enumerate(((-1.10,2.2),(-.42,2.25),(.16,2.2))):S.box((.05,.10,.05),(x,1.47,z+.10),k((60,50,46)));S.box((.44,.10,.05),(x,1.42,z-.08),k(((92,70,58),(60,66,90),(150,120,80))[i]));S.box((.28,.12,.22),(x,1.42,z+.05),k(((92,70,58),(60,66,90),(150,120,80))[i]))
    for i in range(4):S.limb((1.16+.05*i,1.36,0),(1.24+.04*i,1.46,1.15-.06*i),.045,k(((110,70,44),(150,100,60),(70,54,48),(130,84,56))[i]))
    S.box((.5,.42,.06),(.80,1.15,.74),k((130,86,58)));[S.box((.05,.05,.72),(.80+q*.20,1.0,.36),k((110,72,48))) for q in(-1,1)];S.box((.10,.10,.18),(.72,1.1,.86),k((250,246,230)));S.box((.07,.05,.12),(.72,1.08,1.0),(255,206,90),flag=3)
def casket(S,p,s=1.,R=None,c=(122,56,46)):
    """plain rosewood and silver"""
    R=I3 if R is None else R;p=A(p,float);q=lambda v:p+R@(A(v,float)*s);SL=(214,218,226);S.box((2.3*s,.84*s,.52*s),q((0,0,.28)),c,R,top=1.07);S.box((2.5*s,.96*s,.10*s),q((0,0,.60)),dk_(c,1.15),R);S.box((1.9*s,.56*s,.10*s),q((0,0,.69)),dk_(c,1.05),R,top=.9);[S.box((.24*s,.07*s,.08*s),q((x,-.46,.32)),SL,R) for x in(-.8,0,.8)];S.box((.50*s,.05*s,.20*s),q((0,-.50,.58)),SL,R)
def folk(S,t,L,**k):
    for i,q in enumerate(L):bloke(S,q[0],(q[1],q[2],0),q[3] if len(q)>3 else -q[1]*10,**k)
def crowdlod(S,t,n,x0,x1,y0,y1,seed=3,hats=1,skip=None,sway=.03,on=lambda i:1):
    """hundreds of very simple people, four boxes each"""
    C_=((130,92,66),(84,112,120),(64,62,76),(176,84,84),(92,130,120),(196,150,90),(110,90,130),(90,84,78));K=((244,206,178),(222,172,138),(168,116,84),(238,194,160));nx=max(1,int(math.sqrt(n*(x1-x0)/(y1-y0))));ny=int(n/nx)+1
    for j in range(ny):
        for i in range(nx):
            m=j*nx+i;r=random.Random(seed*997+m);x=lp(x0,x1,(i+.5+.5*(j%2))/(nx+.5))+.14*rnd(m);y=lp(y0,y1,j/max(1,ny-1))+.14*rnd(m+5)
            if skip and skip(x,y) or not on(m):continue
            h=1.30+.16*r.random();z=sway*abs(sn(t*7+m));c=C_[r.randrange(8)];S.box((.50,.34,h),(x,y,h/2+z),c,top=.8,lw=6);S.box((.36,.32,.40),(x,y-.02,h+.20+z),K[r.randrange(4)],front=img(('lf',m%5),.36,.40,K[m%4],lambda im,d:([d.ellipse([a*im.width-16,.42*im.height-16,a*im.width+16,.42*im.height+16],fill=INK) for a in(.3,.7)],d.line([(.36*im.width,.74*im.height),(.64*im.width,.74*im.height)],fill=INK,width=12)),8,400))
            if m%3:S.box((.52,.46,.05),(x,y,h+.42+z),dk_(c,.6),lw=5);S.box((.36,.32,.20 if m%2 else .32),(x,y,h+.53+z),dk_(c,.6),lw=5)
            else:S.box((.40,.38,.14),(x,y,h+.44+z),(250,246,234) if m%2 else (90,62,44),lw=5)
def coin(S,p,r=.13,c=(206,210,220),R=None,h=.05):
    """eight sided, lying flat"""
    R=I3 if R is None else R
    for i in range(4):S.box((2*r,2*r*.42,h),p,c,R@rz(45*i),ink=False,jit=0)
    for i in range(4):S.box((1.4*r,1.4*r*.42,h*1.25),p,dk_(c,.86),R@rz(45*i+22),ink=False,jit=0)
