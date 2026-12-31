"""speakeasy.py : New York, 1933. Mike Malloy, five bad friends, one bar, one taxi and a lot of drinks"""
from sets import *
import people as _P
NYN=(30,34,66);WOOD=(126,74,46);GRN=(52,92,80);BRICK=(136,70,58)
SPEC.update({
 'mal':dict(sk=(240,184,156),B=(.62,.40,.80),H=(.50,.44,.58),c=(112,128,96),pc=(84,78,70),hip=.80,hair=(206,120,64),eye=.125,brow=((180,100,54),20),ey=.44,nose='wedge',cheek=1,iris=(110,160,190),beard2=(214,150,104)),
 'mar2':dict(sk=(232,186,152),B=(.66,.40,.84),H=(.48,.43,.56),c=(246,240,226),pc=(44,44,54),hip=.82,hair=(34,28,30),eye=.115,brow=((34,28,30),24),ey=.44,nose='wedge',tache=(40,32,32)),
 'pas':dict(sk=(236,206,182),B=(.52,.32,.92),H=(.42,.38,.62),c=(38,38,48),pc=(30,30,40),hip=.88,hair=(26,24,30),eye=.115,brow=((30,26,30),15),ey=.42,nose='line',bags=1),
 'kri':dict(sk=(236,190,158),B=(.76,.46,.78),H=(.54,.46,.52),c=(150,72,62),pc=(70,60,58),hip=.72,hair=(110,76,50),eye=.11,brow=((90,60,40),20),ey=.44,nose='wedge',cheek=1),
 'mur':dict(sk=(244,206,182),B=(.52,.32,.78),H=(.42,.38,.54),c=(96,130,160),pc=(72,70,80),hip=.84,hair=(196,84,44),eye=.13,brow=((160,66,36),14),ey=.44,nose='line'),
 'gre':dict(sk=(226,178,144),B=(.58,.36,.80),H=(.45,.41,.55),c=(206,160,70),pc=(64,58,56),hip=.80,hair=(60,44,38),eye=.12,brow=((50,36,32),18),ey=.44,nose='wedge'),
 'cop':dict(sk=(238,196,166),B=(.70,.42,.86),H=(.50,.44,.56),c=(38,54,98),pc=(32,42,78),hip=.82,hair=(90,62,44),eye=.11,brow=((76,50,36),20),ey=.45,nose='wedge',tache=(110,76,50)),
 'ins':dict(sk=(244,212,190),B=(.54,.33,.84),H=(.44,.40,.60),c=(120,118,132),pc=(90,88,102),hip=.86,hair=(120,96,72),eye=.115,brow=((100,78,58),13),ey=.42,nose='line',glass=1)})
_t0=_P.ttex
def ttx(who,w,h,v,holes=0):
    if who not in('mal','mar2','pas','kri','mur','gre','cop','ins'):return _t0(who,w,h,v,holes)
    s=SPEC[who]
    def mk():
        im=paint(w,h,s['c']);W,H=im.size;d=ImageDraw.Draw(im);G=(232,190,80)
        Q=lambda P,f,lw=8:(d.polygon([(x*W,y*H) for x,y in P],fill=f),d.line([(x*W,y*H) for x,y in P+[P[0]]],fill=INK,width=lw,joint='curve'));dot=lambda x,y,r=12,f=G:d.ellipse([x*W-r,y*H-r,x*W+r,y*H+r],fill=f,outline=INK,width=6);wt=(250,246,236)
        if who=='mal':
            Q([(.32,0),(.68,0),(.5,.46)],(226,214,190));Q([(.32,0),(.5,.46),(.36,.40),(.18,.06)],dk_(s['c'],.85));Q([(.68,0),(.5,.46),(.64,.40),(.82,.06)],dk_(s['c'],.85));wob(d,(.5*W,.46*H),(.5*W,H),7);dot(.5,.60,13,(60,50,44));dot(.5,.80,13,(60,50,44));Q([(.64,.56),(.88,.54),(.89,.74),(.65,.76)],(160,120,84),7);[wob(d,((.66+.05*i)*W,.54*H),((.65+.05*i)*W,.58*H),6) for i in range(5)];Q([(.10,.70),(.28,.71),(.27,.88),(.09,.87)],(128,96,110),7)
        elif who=='mar2':
            Q([(.36,0),(.64,0),(.5,.2)],(226,190,160));wob(d,(.5*W,.2*H),(.5*W,H),6);Q([(.42,.10),(.58,.10),(.60,.20),(.5,.16),(.40,.20)],(150,40,46));[Q([(x,0),(x+.10,0),(x+.10,1),(x,1)],(120,60,50),6) for x in(.14,.76)];Q([(0,.80),(1,.80),(1,1),(0,1)],(236,232,220),7)
        elif who in('pas','ins'):
            Q([(.34,0),(.66,0),(.5,.42)],wt);Q([(.46,.03),(.54,.03),(.57,.32),(.5,.40),(.43,.32)],(24,24,32) if who=='pas' else (70,90,140));Q([(.34,0),(.5,.44),(.36,.38),(.2,.05)],dk_(s['c'],1.35));Q([(.66,0),(.5,.44),(.64,.38),(.8,.05)],dk_(s['c'],1.35));wob(d,(.5*W,.44*H),(.5*W,H),7);dot(.5,.6,11,(20,20,28));dot(.5,.8,11,(20,20,28))
            if who=='pas':dot(.75,.26,17,(250,250,246))
        elif who=='kri':Q([(.36,0),(.64,0),(.5,.2)],wt);[wob(d,(x*W,0),(x*W,H),6,dk_(s['c'],.7)) for x in(.12,.28,.72,.88)];wob(d,(.5*W,.2*H),(.5*W,H),7);[dot(.5,y,11) for y in(.36,.56,.76)]
        elif who=='mur':Q([(.36,0),(.64,0),(.5,.2)],wt);wob(d,(.5*W,.2*H),(.5*W,H),7);[dot(.5,y,10) for y in(.36,.56,.76)];Q([(.14,.30),(.38,.30),(.38,.50),(.14,.50)],dk_(s['c'],.85),7)
        elif who=='gre':Q([(.32,0),(.68,0),(.5,.34)],wt);Q([(.46,.03),(.54,.03),(.56,.28),(.44,.28)],(60,80,60));wob(d,(.5*W,.34*H),(.5*W,H),8);[Q([(x,.52),(x+.22,.52),(x+.22,.72),(x,.72)],dk_(s['c'],.85),7) for x in(.12,.66)]
        elif who=='cop':wob(d,(.5*W,0),(.5*W,H),8);[(dot(.38,y),dot(.62,y)) for y in(.16,.34,.52,.70)];Q([(.70,.18),(.86,.18),(.88,.30),(.78,.40),(.68,.30)],G,7);Q([(0,.80),(1,.80),(1,.90),(0,.90)],(30,28,36),7);Q([(.44,.78),(.56,.78),(.56,.92),(.44,.92)],G,6)
        return im
    return tex(('HT',who,v,holes),mk)
_P.ttex=ttx;_m=_P.man
def band(S,c,h,z,HR,H,n):S.box((H[0]+.07,H[1]+.06,.09),h((0,0,z)),c,HR,name=n)
def bloke(S,who,pos,yaw=0,hat=None,wrap=0,snow=0,**k):
    r=_m(S,who,pos,yaw,**k);H=SPEC[who]['H'];z=H[2]/2;h,HR=r['h'],r['HR'];n=who+'.hat';hat=hat if hat is not None else dict(mal='flat',pas='bowler',kri='fedora',mur='flat2',gre='cab',cop='cop',ins='fedora2').get(who,'')
    if hat in('flat','flat2','cab'):
        c=dict(flat=(120,96,76),flat2=(92,84,100),cab=(60,60,72))[hat];S.box((H[0]+.16,H[1]+.18,.13),h((0,.0,z+.05)),c,HR@rx(5),name=n,top=.82);S.box((.40,.20,.045),h((0,-H[1]/2-.12,z-.0)),dk_(c,.82),HR@rx(12),name=n)
        if hat=='cab':S.box((H[0]+.10,.05,.08),h((0,-H[1]/2-.05,z+.03)),(240,200,80),HR,name=n)
    elif hat in('fedora','fedora2'):c=(96,60,54) if hat=='fedora' else (128,120,130);S.box((.76,.70,.05),h((0,0,z+.03)),c,HR,name=n);S.box((H[0]+.02,H[1]+.02,.24),h((0,0,z+.17)),c,HR,name=n,top=.8);S.box((H[0]+.05,H[1]+.05,.07),h((0,0,z+.09)),(40,34,40),HR,name=n)
    elif hat=='bowler':S.box((.70,.64,.05),h((0,0,z+.02)),(30,28,36),HR,name=n);S.box((H[0]+.04,H[1]+.03,.22),h((0,0,z+.14)),(30,28,36),HR,name=n,top=.72);S.box((H[0]+.06,H[1]+.05,.05),h((0,0,z+.06)),(80,80,92),HR,name=n)
    elif hat=='cop':S.box((H[0]+.16,H[1]+.16,.12),h((0,0,z+.12)),(38,54,98),HR,name=n,top=1.06);S.box((H[0]+.06,H[1]+.05,.10),h((0,0,z+.04)),(30,42,80),HR,name=n);S.box((.42,.18,.04),h((0,-H[1]/2-.09,z-.01)),(22,22,30),HR@rx(12),name=n);S.box((.12,.04,.13),h((0,-H[1]/2-.09,z+.12)),(232,190,80),HR,name=n)
    if wrap:
        S.box((H[0]+.07,H[1]+.06,.11),h((0,0,z-.05)),(250,246,234),HR@ry(6),name=who+'.b');S.box((H[0]+.06,H[1]+.05,.08),h((0,0,z-.13)),(240,234,220),HR@ry(-7),name=who+'.b')
        if wrap>1:S.box((.13,.03,.05),h((.12,-H[1]/2-.03,-.10)),(244,214,170),HR@ry(35),name=who+'.b');S.box((.13,.03,.05),h((.12,-H[1]/2-.035,-.10)),(244,214,170),HR@ry(-35),name=who+'.b')
    if snow:
        for i in range(5):S.box((.12,.10,.08),h(((i-2)*.11,-.02*i,z+.20)),(246,250,255),HR@ry(20*i),name=who+'.s')
        for i in range(3):S.box((.05,.05,.20),h((-.10+.10*i,-H[1]/2-.03,-.10)),(206,232,250),HR,top=.2,name=who+'.s')
    return r
def bar(S,d=1.,sign=1,shelf=1,t=0,door=0):
    k=lambda c:dk_(c,d);S.box((10,.1,6),(0,2.8,3),k((92,48,48)),ink=False,jit=0);[S.box((.07,.06,6),(x,2.73,3),k((112,60,56))) for x in np.arange(-4.2,4.4,.6)];S.box((10,.14,1.2),(0,2.7,.6),k(WOOD));S.box((10,9,.06),(0,-1,-.03),k((84,58,50)),ink=False,jit=0);[S.box((10,.04,.02),(0,-3+i*.7,.01),k((62,42,38)),ink=False) for i in range(8)]
    if shelf:
        for j,z in enumerate((2.0,2.75)):
            S.box((3.4,.34,.08),(0,2.55,z),k((150,96,60)))
            for i in range(9):r=random.Random(i+j*20);c=[(60,120,84),(190,120,50),(150,60,50),(90,130,160)][(i+j)%4];S.box((.19,.17,.34),(-1.45+.36*i,2.50,z+.21),k(c),name=None);S.box((.08,.08,.16),(-1.45+.36*i,2.50,z+.45),k(c))
        S.box((1.7,.07,.60),(0,2.6,3.55),k((60,40,46)));card(S,(0,2.55,3.55),1.6,.50,'spk',(44,34,44),lambda im,d_:txt(im,'NO CREDIT',.5,.52,int(im.width*.17),(255,206,96)),flag=1)
    for x in(-1.9,1.9):S.limb((x,1.4,5.2),(x,1.4,3.6),.03,(40,34,38));S.box((.52,.52,.26),(x,1.4,3.5),(214,150,60),top=.45,flag=1)
def counter(S,y=0,z=1.05,w=5.0,d=1.):
    k=lambda c:dk_(c,d);S.box((w,.72,.10),(0,y,z),k((168,104,64)));S.box((w-.1,.55,z-.05),(0,y+.02,(z-.05)/2),k((116,68,46)));[S.box((.62,.05,.60),(-w/2+.55+i*.8,y-.28,.52),k((136,82,54))) for i in range(int(w/.8))]
    S.box((w,.06,.06),(0,y-.42,.22),k((214,170,84)))
def shot(S,p,c=(206,140,60),fill=1.,s=1.,R=None):
    """a tumbler: tinted glass, a dark inside at the top and the drink showing through"""
    R=I3 if R is None else R;p=A(p,float);f=round(max(0,min(1,fill))*8)/8;w,h=.16*s,.21*s
    def face(im,d):
        W,H=im.size
        if f>0:d.rectangle([.07*W,(.90-.62*f)*H,.93*W,.90*H],fill=c);d.rectangle([.07*W,(.90-.62*f)*H,.93*W,(.95-.62*f)*H],fill=dk_(c,1.3) if max(c)<196 else tuple(min(255,int(q*1.2)) for q in c))
        d.rectangle([.0,.90*H,W,H],fill=(150,186,200));d.line([(.20*W,.16*H),(.20*W,.80*H)],fill=(250,253,255),width=int(W*.07));d.line([(.33*W,.16*H),(.33*W,.42*H)],fill=(250,253,255),width=int(W*.04))
    S.box((w,w,h),p+R@A([0,0,h/2]),(150,190,206) if f<.1 else tuple(int(.45*a+.55*b) for a,b in zip((150,190,206),c)),R,front=img(('sh',f,c),w,h,(172,208,220),face,8,900),top=1.18);S.box((w*.92,w*.92,.012*s),p+R@A([0,0,h+.004]),(92,120,134) if f<.9 else c,R,top=1.)
def cash(S,t,n=26,box=(-1.6,1.6,-.6,1.6),z1=4.2,g=1.4,seed=5):
    for i in range(n):
        r=random.Random(seed+i);x=box[0]+(box[1]-box[0])*r.random();y=box[2]+(box[3]-box[2])*r.random();z=z1-((g*t+r.random()*3.4)%3.4);S.box((.34,.02,.17),(x+.1*sn(t*5+i),y,z),(150,196,132),ry(35*sn(t*4+i))@rz(40*rnd(i)),front=img('usd',.34,.17,(170,212,148),lambda im,d:txt(im,'$',.5,.52,int(im.height*.8),(40,90,56)),7),lw=6)
def bot(S,p,c,lab,R=None,s=1.,sk=0):
    R=I3 if R is None else R;p=A(p,float);q=lambda v:p+R@(A(v,float)*s);S.box((.30*s,.28*s,.52*s),q((0,0,.26)),c,R);S.box((.12*s,.12*s,.22*s),q((0,0,.62)),c,R);S.box((.14*s,.14*s,.07*s),q((0,0,.75)),(60,44,40),R)
    def f(im,d):
        if sk:skull(im,d,.5,.34,.30);txt(im,lab,.5,.84,int(im.width*(.92/max(4,len(lab)))*1.95))
        else:txt(im,lab,.5,.5,int(im.width*(.95/max(4,len(lab)))*2.0))
    S.box((.28*s,.02,.36*s),q((0,-.15,.25)),(250,240,214),R,front=img(('bl',lab,s,sk),.28*s,.36*s,(250,240,214),f,6,900),jit=0)
def oyster(S,p,i=0,s=1.):
    x,y,z=p;R=rz(i*50)@rx(12);S.box((.26*s,.20*s,.06*s),p,(128,120,130),R,top=1.25);S.box((.18*s,.13*s,.05*s),(x,y,z+.045*s),(230,226,214),R);S.box((.07*s,.06*s,.04*s),(x+.02,y,z+.08*s),(176,190,180),R)
def sandwich(S,p,s=1.,R=None,bite=0):
    R=I3 if R is None else R;p=A(p,float);q=lambda v:p+R@(A(v,float)*s);w=.62*(1-.4*bite);dx=-.62*.2*bite;S.box((w*s,.44*s,.11*s),q((dx,0,0)),(222,172,104),R);S.box((w*s,.44*s,.13*s),q((dx,0,.30)),(228,180,112),R,top=.88)
    for i in range(4):
        if bite and i>2:continue
        S.box((.38*s,.09*s,.07*s),q((-.10+.02*i,-.17+.11*i,.10)),(140,158,176),R@rz(8*i-12));S.box((.10*s,.10*s,.08*s),q((-.31,-.17+.11*i,.10)),(120,138,158),R,top=.4)
    [S.box((.035*s,.05*s,.20*s),q((-.20+.13*i,-.20,.18)),(206,212,222),R@ry(-40+37*i),top=.3,lw=5) for i in range(4) if not(bite and i>2)]
def street(S,t=0,sky=NYN,y=11,snowy=0,lamp=1,road=(62,62,76)):
    bg(S,sky,y+2);S.box((40,30,.1),(0,8,-.05),road if not snowy else (214,226,244),ink=False,jit=0)
    for i in range(9):
        r=random.Random(i+5);h=3.0+3.2*r.random();x=-6+1.5*i;S.box((1.46,.8,h),(x,y-.5*(i%2),h/2),dk_([BRICK,(96,84,100),(120,96,80)][i%3],.72))
        for a in range(2):
            for b in range(int(h/.8)):S.box((.30,.04,.42),(x-.33+.66*a,y-.5*(i%2)-.42,.7+.8*b),(255,206,96) if r.random()>.45 else (44,48,76),flag=1)
    S.box((40,1.6,.16),(0,y-2.0,.08),(120,116,128) if not snowy else (232,240,252))
    if lamp:
        for x in(-2.6,2.6):S.box((.12,.12,2.9),(x,y-3.2,1.45),(40,44,56));S.box((.34,.34,.40),(x,y-3.2,3.0),(255,226,140),top=1.2,flag=1);S.box((.42,.42,.08),(x,y-3.2,3.26),(40,44,56))
def taxi(S,p,t,yaw=0,sp=1,b=0,face=1):
    """nose to -y at yaw 0"""
    R=rz(yaw)@rx(b);p=A(p,float)+A([0,0,.02*sn(t*40)]);q=lambda v:p+R@A(v,float);c=(240,188,52)
    S.box((1.25,1.0,.50),q((0,-1.05,.72)),c,R);S.box((1.35,1.7,.55),q((0,.35,.72)),c,R);S.box((1.22,1.35,.72),q((0,.35,1.32)),c,R,top=.92);S.box((1.30,1.45,.08),q((0,.35,1.72)),(40,38,48),R);S.box((.98,.05,.44),q((0,-.34,1.34)),(150,190,206),R);S.box((.72,.10,.42),q((0,-1.58,.72)),(206,210,214),R);[S.box((.05,.03,.38),q((-.27+.135*i,-1.64,.72)),(90,92,104),R) for i in range(5)];S.box((1.5,.12,.12),q((0,-1.68,.42)),(206,210,214),R)
    for g in(-1,1):
        S.box((.30,.24,.30),q((g*.50,-1.52,1.0)),(255,240,170),R,flag=1);S.box((.30,.85,.14),q((g*.74,-1.0,.62)),(40,38,48),R)
        for y in(-1.05,.85):
            w=q((g*.70,y,.36))
            for k in range(3):S.box((.20,.68,.38),w,(38,34,40),R@rx(k*60+t*520*sp))
    for g in(-1,1):S.box((.20,.05,.26),q((g*.50,1.22,.80)),(236,60,50),R,flag=1)
    S.box((.86,.05,.40),q((0,1.05,1.34)),(120,160,180),R);S.box((1.45,.12,.12),q((0,1.27,.46)),(206,210,214),R);S.box((.44,.04,.20),q((0,1.24,.66)),(250,240,214),R)
    S.box((.52,.16,.24),q((0,.0,1.90)),(250,244,214),R,front=img('taxi',.52,.24,(250,244,214),lambda im,d:txt(im,'TAXI',.5,.52,int(im.width*.36)),6),flag=1)
    for i in range(5):S.box((.13,.04,.12),q((-.50+.25*i,-.55,.98)),(30,28,34) if i%2==0 else (250,244,230),R)
def stamp(S,p,s,c,k,R=None,w=1.3):S.box((w,.04,.46),p,c,ry(-9) if R is None else R,front=img(('stp',s),w,.46,c,lambda im,d:txt(im,s,.5,.52,int(im.width*.95/max(4,len(s))*1.4),(255,246,226)),10),jit=0)
def coffin(S,p,R=None,s=1.,lid=1):
    R=I3 if R is None else R;p=A(p,float);q=lambda v:p+R@(A(v,float)*s);S.box((2.1*s,.80*s,.55*s),q((0,0,.28)),(110,66,44),R,top=1.08)
    if lid:S.box((2.3*s,.92*s,.10*s),q((0,0,.60)),(134,82,54),R);S.box((.7*s,.10*s,.04*s),q((-.35,0,.67)),(232,190,80),R);S.box((.10*s,.46*s,.04*s),q((-.45,0,.67)),(232,190,80),R)
    [S.box((.05*s,.07*s,.14*s),q((x,-.45,.32)),(232,190,80),R) for x in(-.7,0,.7)]
def grave(S,p,lab,s=1.,tilt=0):
    x,y,z=p;S.box((.95*s,.20*s,1.05*s),(x,y,z+.52*s),(150,156,170),ry(tilt),front=img(('gr',lab),.95*s,1.05*s,(150,156,170),lambda im,d:[txt(im,l,.5,.24+.26*i,int(im.width*(.20 if len(l)>5 else .27))) for i,l in enumerate(lab.split('|'))]),top=.86);S.box((1.15*s,.36*s,.14*s),(x,y,z+.06*s),(120,126,140))
def chair(S,p,s=1.,zap=0,t=0):
    x,y,z=p;W=(132,84,54);q=lambda a,b,c:(x+a*s,y+b*s,z+c*s);S.box((.95*s,.14*s,2.1*s),q(0,.42,1.25),W);S.box((.95*s,.85*s,.13*s),q(0,0,.78),W);[S.box((.13*s,.13*s,.78*s),q(a,b,.39),dk_(W,.85)) for a in(-.40,.40) for b in(-.34,.36)];[S.box((.14*s,.80*s,.10*s),q(a,-.02,1.16),dk_(W,1.1)) for a in(-.44,.44)];[S.box((.17*s,.12*s,.12*s),q(a,-.22,1.23),(90,60,50)) for a in(-.44,.44)];S.box((.36*s,.30*s,.16*s),q(0,.22,2.42),(170,174,186),top=.7);S.limb(q(0,.22,2.5),q(.5,.4,3.6),.05*s,(40,38,46))
def bolt(S,p,s,a,c=(255,236,120)):
    P0=[(0,0),(.16,-.30),(-.02,-.30),(.16,-.70)];p=A(p,float)
    for u,v in zip(P0,P0[1:]):S.limb(p+ry(a)@A([u[0]*s,0,u[1]*s]),p+ry(a)@A([v[0]*s,0,v[1]*s]),.09*s,c,flag=3)
