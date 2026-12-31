"""molasses.py : Boston, 1919. the tank, the wave, the street, the el train and the man who painted over the leak"""
from speakeasy import *
from sea import burst,ocean,boat
import goo
from goo import sheet,drip,blob,edge,strip,floor,_at,goohead,G0,G1,G2,G3
import people as _P
GOO=(52,25,18);GO2=(84,42,24);GO3=(150,84,36);STEEL=(136,142,150);DAY=(160,198,222)
SPEC.update({
 'run':dict(sk=(244,202,170),B=(.56,.36,.82),H=(.48,.43,.58),c=(238,232,214),pc=(92,78,66),hip=.86,hair=(214,164,84),eye=.13,brow=((176,128,58),16),ey=.44,nose='wedge',cheek=1),
 'bos':dict(sk=(246,206,182),B=(.78,.50,.80),H=(.54,.47,.56),c=(58,64,98),pc=(52,54,70),hip=.72,hair=(170,164,160),bald=1,eye=.11,brow=((150,144,140),20),ey=.44,nose='wedge',tache=(170,164,160),cheek=1),
 'wrk':dict(sk=(226,178,146),B=(.62,.40,.80),H=(.48,.43,.54),c=(84,116,156),pc=(84,116,156),hip=.80,hair=(60,44,36),eye=.12,brow=((50,36,30),18),ey=.44,nose='wedge'),
 'lad':dict(sk=(244,204,174),B=(.42,.28,.46),H=(.47,.42,.48),c=(178,74,58),pc=(80,76,84),hip=.42,hair=(120,76,44),eye=.13,brow=((96,60,34),14),ey=.45,nose='line',cheek=1),
 'las':dict(sk=(240,196,164),B=(.42,.28,.46),H=(.47,.42,.48),c=(216,166,70),pc=(230,216,196),hip=.42,hair=(56,40,36),bob=1,skirt=.30,eye=.135,brow=((50,36,32),12),ey=.45,nose='line',cheek=1),
 'fir':dict(sk=(238,194,162),B=(.70,.44,.86),H=(.50,.44,.56),c=(60,62,72),pc=(44,44,54),hip=.82,hair=(150,84,44),eye=.115,brow=((120,66,36),20),ey=.45,nose='wedge',tache=(160,90,46)),
 'sl1':dict(sk=(242,200,170),B=(.58,.36,.80),H=(.46,.42,.56),c=(44,62,104),pc=(40,54,92),hip=.84,hair=(196,150,84),eye=.12,brow=((160,116,60),14),ey=.44,nose='line',tar=1),
 'sl2':dict(sk=(214,160,124),B=(.62,.38,.82),H=(.48,.43,.56),c=(44,62,104),pc=(40,54,92),hip=.84,hair=(48,36,32),eye=.115,brow=((44,32,28),18),ey=.44,nose='wedge',tar=1),
 'jdg':dict(sk=(240,206,184),B=(.80,.48,.90),H=(.52,.46,.60),c=(40,36,46),pc=(40,36,46),hip=.80,hair=(232,230,226),eye=.11,brow=((210,208,204),22),ey=.44,nose='wedge',bags=1),
 'lady':dict(sk=(246,208,180),B=(.52,.34,.72),H=(.46,.42,.54),c=(150,86,110),pc=(150,86,110),hip=.90,hair=(130,72,44),bob=1,skirt=.78,eye=.13,brow=((100,56,36),13),ey=.44,nose='line',cheek=1)})
MINE=('run','bos','wrk','lad','las','fir','sl1','sl2','jdg','lady');_t1=_P.ttex
def ttm(who,w,h,v,holes=0):
    if who not in MINE:return _t1(who,w,h,v,holes)
    s=SPEC[who]
    def mk():
        im=paint(w,h,s['c']);W,H=im.size;d=ImageDraw.Draw(im);G=(232,190,80);wt=(250,246,236)
        Q=lambda P,f,lw=8:(d.polygon([(x*W,y*H) for x,y in P],fill=f),d.line([(x*W,y*H) for x,y in P+[P[0]]],fill=INK,width=lw,joint='curve'));dot=lambda x,y,r=11,f=G:d.ellipse([x*W-r,y*H-r,x*W+r,y*H+r],fill=f,outline=INK,width=6)
        if who=='run':wob(d,(.5*W,.1*H),(.5*W,H),6);Q([(.38,0),(.62,0),(.5,.16)],s['sk']);[Q([(x,0),(x+.11,0),(x+.11,1),(x,1)],(150,56,48),6) for x in(.14,.75)];[dot(.5,y,9,wt) for y in(.32,.54,.76)]
        elif who=='bos':
            Q([(.34,0),(.66,0),(.5,.46)],wt);Q([(.45,.03),(.55,.03),(.58,.36),(.5,.44),(.42,.36)],(170,48,54));Q([(.34,0),(.5,.48),(.34,.40),(.18,.06)],dk_(s['c'],1.4));Q([(.66,0),(.5,.48),(.66,.40),(.82,.06)],dk_(s['c'],1.4));wob(d,(.5*W,.48*H),(.5*W,H),7);[dot(.5,y,13) for y in(.60,.80)];d.arc([.52*W,.52*H,.86*W,.86*H],10,150,fill=G,width=12)
        elif who=='wrk':Q([(.2,.0),(.8,0),(.8,.30),(.2,.30)],(224,214,190));[Q([(x,0),(x+.13,0),(x+.13,.36),(x,.36)],s['c'],7) for x in(.18,.69)];Q([(.22,.32),(.78,.32),(.78,.70),(.22,.70)],dk_(s['c'],1.12));dot(.25,.35);dot(.75,.35);[Q([(x,y),(x+.12,y+.02),(x+.09,y+.12),(x-.02,y+.10)],GO2,5) for x,y in((.12,.78),(.58,.80),(.34,.40))]
        elif who=='lad':Q([(.36,0),(.64,0),(.5,.2)],wt);[wob(d,(0,y*H),(W,y*H),12,dk_(s['c'],.7)) for y in(.36,.58,.80)]
        elif who=='las':Q([(.2,0),(.8,0),(.66,.22),(.5,.14),(.34,.22)],wt);[dot(.5,y,9,wt) for y in(.42,.66)]
        elif who=='fir':[(Q([(.42,y),(.58,y),(.58,y+.05),(.42,y+.05)],G,6)) for y in(.14,.36,.58,.80)];wob(d,(.5*W,0),(.5*W,H),7);[Q([(0,y),(1,y),(1,y+.05),(0,y+.05)],(226,206,96),6) for y in(.90,)]
        elif who in('sl1','sl2'):Q([(.2,0),(.8,0),(.5,.40)],wt);Q([(.30,0),(.70,0),(.5,.28)],s['sk']);Q([(.44,.30),(.56,.30),(.60,.56),(.5,.50),(.40,.56)],(24,28,44));wob(d,(.2*W,0),(.5*W,.4*H),6);wob(d,(.8*W,0),(.5*W,.4*H),6)
        elif who=='jdg':Q([(.40,0),(.60,0),(.56,.24),(.44,.24)],wt);[wob(d,(x*W,.05*H),(x*W,H),6,(80,74,90)) for x in(.2,.35,.65,.8)]
        elif who=='lady':Q([(.3,0),(.7,0),(.5,.24)],wt);[dot(.5,y,9,wt) for y in(.36,.56,.76)];Q([(0,.86),(1,.86),(1,1),(0,1)],dk_(s['c'],.65),6)
        return im
    return tex(('HT',who,v,holes),mk)
_P.ttex=ttm;_b1=bloke
def bloke(S,who,pos,yaw=0,hat=None,goo=0,**k):
    H=SPEC[who]['H'];z=H[2]/2;hh=dict(run='flat',wrk='flat2',lad='flat',bos='bowler2',fir='helm',lady='brim').get(who,None) if hat is None else hat
    r=_b1(S,who,pos,yaw,hat=(hh if hh in('flat','flat2','cab','fedora','fedora2','bowler','cop') else ('' if hh is not None or who in MINE else None)),**k);h,HR=r['h'],r['HR'];n=who+'.hat'
    if hh=='bowler2':c=(70,58,56);S.box((.74,.68,.05),h((0,0,z+.02)),c,HR,name=n);S.box((H[0]+.02,H[1]+.02,.24),h((0,0,z+.15)),c,HR,name=n,top=.74);S.box((H[0]+.05,H[1]+.05,.06),h((0,0,z+.07)),(170,48,54),HR,name=n)
    elif hh=='helm':c=(176,44,40);S.box((.74,.80,.05),h((0,.05,z-.0)),c,HR@rx(6),name=n);S.box((H[0]+.05,H[1]+.05,.22),h((0,0,z+.12)),c,HR,name=n,top=.7);S.box((.18,.05,.24),h((0,-H[1]/2-.05,z+.14)),(236,196,84),HR,name=n)
    elif hh=='brim':S.box((.76,.70,.05),h((0,0,z+.05)),(236,214,164),HR,name=n);S.box((H[0]+.04,H[1]+.03,.16),h((0,0,z+.14)),(236,214,164),HR,name=n,top=.86);S.box((H[0]+.07,H[1]+.06,.06),h((0,0,z+.09)),(150,60,76),HR,name=n)
    if goo:goohead(S,r,who,H,4 if goo<2 else 5,1. if goo<2 else 1.15)
    return r
def street19(S,t=0,sky=DAY,y=10,g=(156,146,138),goo=0,low=1,sun=1):
    bg(S,sky,y+3);S.box((60,.1,24),(0,y+3.02,30.9),sky,ink=False,jit=0,flag=1);S.box((40,30,.1),(0,8,-.05),g if not goo else GOO,ink=False,jit=0)
    if sun:S.box((1.3,.05,1.3),(-1.6,y+2.6,8.0),(255,232,150),ry(20),flag=1);S.box((1.3,.05,1.3),(-1.6,y+2.55,8.0),(255,232,150),ry(65),flag=1)
    for i in range(9):
        r=random.Random(i+3);h=2.6+2.2*r.random();x=-6+1.5*i;c=[(172,86,68),(196,150,106),(150,74,62),(184,120,84)][i%4];S.box((1.46,.8,h),(x,y-.4*(i%2),h/2),c);S.box((1.56,.9,.16),(x,y-.4*(i%2),h),dk_(c,.7))
        for a in range(2):
            for b in range(int(h/.85)):S.box((.32,.04,.46),(x-.33+.66*a,y-.4*(i%2)-.42,.7+.85*b),(90,112,132));S.box((.40,.06,.07),(x-.33+.66*a,y-.4*(i%2)-.43,.45+.85*b),(236,228,210))
    if not goo:S.box((40,1.4,.14),(0,y-1.8,.07),(186,178,168))
    else:floor(S,t)
def tank(S,p,r=2.,h=4.2,c=STEEL,leak=0,t=0,sign=1,bulge=0,shake=0,roof=1,rivets=1,k=1.):
    x,y,z=p;x+=shake*.03*sn(t*70);h*=k;w=2*r*.4142
    for i in range(4):S.box((2*r*(1+.10*bulge*(i%2)),w*1.01,h),(x,y,z+h/2),c,rz(45*i),jit=0)
    for j in range(5):
        for i in range(4):S.box((2*r*1.012,w*1.03,.09),(x,y,z+.12+j*(h-.24)/4),dk_(c,.78),rz(45*i),jit=0)
    f=y-r-.02
    if rivets:
        for j in range(4):
            zz=z+.30+j*(h-.24)/4
            for i in range(7):S.box((.07,.05,.07),(x-w/2+.08+i*(w-.16)/6,f,zz),dk_(c,1.2))
    if roof:[S.box((1.96*r,1.96*r*.4142,.42),(x,y,z+h+.20),dk_(c,.86),rz(45*i),top=.10,jit=0) for i in range(4)]
    if sign and k>.6:card(S,(x,f-.03,z+h*.62),w*.98,h*.17,'molsign',(250,240,214),lambda im,d:txt(im,'MOLASSES',.5,.52,int(im.width*.21)))
    for i in range(int(9*leak)):
        a=random.Random(i*3+1);xx=x-w*.45+w*.9*a.random();zt=z+h*(.14+.38*a.random());L=(.35+.75*a.random())*min(1,.4+leak*.6)*(1+.1*sn(t*3+i));drip(S,_at((xx,f-.10,zt)),L,.04+.02*a.random())
def ring(S,p,r=2.,h=2.,c=STEEL,out=0,t=0,n=8):
    """open tank made of plates. out>0 blows them apart"""
    x,y,z=p;w=2*r*math.tan(math.pi/n)
    for i in range(n):
        a=i*2*math.pi/n+math.pi/n;d=r+out*(2.4+.8*rnd(i));S.box((w*1.02,.10,h),(x+d*sn(a),y-d*cs(a),z+h/2+out*(1.6+1.2*rnd(i*5))-1.2*out*out),dk_(c,.9+.15*(i%2)),rz(math.degrees(a))@rx(out*220*rnd(i+9))@ry(out*150*rnd(i+4)))
wave=goo.wave
def el(S,y=6.5,z=3.2,bend=0):
    for x in(-3.,-1.,1.,3.):S.box((.20,.20,z),(x,y,z/2),(70,98,88),ry(bend*(8 if x<0 else -12)));S.box((.6,.16,.16),(x,y,z-.2),(70,98,88))
    S.box((14,1.3,.22),(0,y,z),(60,86,78),ry(bend*4));[S.box((14,.08,.10),(0,y+q,z+.18),(150,150,160),ry(bend*4)) for q in(-.35,.35)]
def tram(S,p,R=None,s=1.):
    R=I3 if R is None else R;p=A(p,float);q=lambda v:p+R@(A(v,float)*s);S.box((3.6*s,1.1*s,1.15*s),q((0,0,.75)),(150,52,46),R);S.box((3.7*s,1.2*s,.16*s),q((0,0,1.40)),(60,50,54),R);S.box((3.62*s,1.12*s,.12*s),q((0,0,.48)),(236,206,130),R);[S.box((.42*s,.05*s,.46*s),q((-1.5+.60*i,-.56,.98)),(250,230,160) if i%2 else (150,190,206),R) for i in range(6)];[S.box((.42*s,.30*s,.34*s),q((x,-.35,.12)),(50,46,54),R) for x in(-1.2,-.6,.6,1.2)]
def firehouse(S,p,R=None):
    R=I3 if R is None else R;p=A(p,float);q=lambda v:p+R@A(v,float);S.box((3.0,2.0,2.7),q((0,0,1.35)),(184,70,58),R);S.box((3.2,2.2,.2),q((0,0,2.76)),(110,44,40),R);S.box((1.3,.06,1.5),q((0,-1.02,.76)),(60,90,80),R);[S.box((.05,.04,1.5),q((x,-1.06,.76)),(40,60,54),R) for x in(-.32,0,.32)];S.box((1.9,.06,.42),q((0,-1.04,1.90)),(250,240,214),R,front=img('eng31',1.9,.42,(250,240,214),lambda im,d:txt(im,'ENGINE 31',.5,.52,int(im.width*.14),(160,40,38))),jit=0);[S.box((.42,.05,.5),q((x,-1.02,2.36)),(150,190,206),R) for x in(-1.0,0,1.0)];S.box((.5,.5,.7),q((.9,.3,3.1)),(150,60,52),R)
def bucket(S,p,s=1.,fill=1,lab=None,R=None):
    R=I3 if R is None else R;p=A(p,float);S.box((.34*s,.34*s,.34*s),p+R@A([0,0,.17*s]),(150,156,166),R,top=1.22);S.box((.37*s,.37*s,.03*s),p+R@A([0,0,.35*s]),GOO if fill else (90,94,104),R);[S.limb(p+R@A([q*.20*s,0,.34*s]),p+R@A([q*.10*s,0,.56*s]),.025*s,(90,90,98)) for q in(-1,1)];S.limb(p+R@A([-.10*s,0,.56*s]),p+R@A([.10*s,0,.56*s]),.03*s,(90,90,98))
    if lab:card(S,p+R@A([0,-.21*s,.17*s]),.34*s,.20*s,('bk',lab),(250,240,214),lambda im,d:txt(im,lab,.5,.52,int(im.width*.95/max(4,len(lab))*1.7)),R=R@rx(-8))
def bomb(S,p,s=1.,t=0):
    x,y,z=p;[S.box((.62*s,.62*s,.62*s),p,(34,34,44),q) for q in(I3,rz(45),rx(45),ry(45))];S.box((.20*s,.20*s,.16*s),(x,y,z+.42*s),(60,60,72));S.limb((x,y,z+.48*s),(x+.18*s,y,z+.72*s),.05*s,(214,184,130));f=.9+.25*sn(t*40);S.box((.16*s*f,.06,.16*s*f),(x+.20*s,y-.02,z+.76*s),(255,220,90),ry(t*300),flag=3);S.box((.10*s,.04,.10*s),(x-.12*s,y-.42*s,z+.14*s),(200,206,220),flag=1)
def gavel(S,p,R,s=1.):p=A(p,float);S.box((.52*s,.26*s,.26*s),p,(140,82,50),R);S.box((.08*s,.30*s,.30*s),p,(232,190,80),R);S.limb(p,p+R@A([0,0,-.75*s]),.07*s,(168,108,66))
def office(S,c=(176,150,104)):
    S.box((9,.1,6),(0,2.4,3),c,ink=False,jit=0);S.box((9,.12,1.3),(0,2.36,.65),dk_(c,.74));S.box((9,8,.06),(0,-1,-.03),(120,84,60),ink=False,jit=0)
def desk(S,y=.4,x=0):S.box((2.3,.8,.09),(x,y,1.02),(130,82,54));S.box((2.2,.7,1.0),(x,y+.02,.5),(112,70,48))
