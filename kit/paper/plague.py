"""plague.py : Strasbourg, 1518. crooked timber houses, a stage, a band with drums and pipes, doctors in big hats, people who cannot stop"""
import outback as _O
from berlin import *
import people as _P
BT=60/135.;STN=(176,164,146);WD=(134,90,58);SKYD=(168,204,222);SKN=(40,48,92);BEAM=(84,58,44)
_w=lambda c,**k:dict(dict(sk=(244,206,178),B=(.56,.36,.74),H=(.47,.42,.55),c=c,pc=dk_(c,.8),hip=.82,hair=(130,84,50),bob=1,skirt=.74,eye=.135,brow=((104,66,40),14),ey=.44,nose='line',cheek=1),**k)
_m=lambda c,pc,**k:dict(dict(sk=(238,194,160),B=(.62,.39,.78),H=(.48,.43,.55),c=c,pc=pc,hip=.82,hair=(90,62,44),eye=.13,brow=((74,50,38),18),ey=.45,nose='wedge'),**k)
SPEC.update({
 'fra':_w((196,60,54),hair=(214,150,70),brow=((170,112,50),13),cap=1,eye=.145),
 'hus':_m((96,120,92),(92,76,64),bald=1,tache=(90,62,44),B=(.70,.44,.76)),
 'pe1':_w((96,130,170),cap=1),'pe2':_w((214,160,80),hair=(70,48,38),brow=((56,40,32),15),sk=(232,184,150)),'pe3':_w((120,92,140),hair=(200,196,190),brow=((160,154,148),15),nose='wedge',cap=1,bags=1),
 'pm1':_m((170,110,70),(90,84,78),hat='floppy'),'pm2':_m((90,140,126),(110,86,64),hair=(190,140,76),brow=((160,112,58),15),nose='line',cheek=1,hat='straw'),'pm3':_m((200,176,130),(96,70,56),sk=(226,176,140),tache=(74,50,38),hat='floppy'),'pm4':_m((130,70,66),(70,70,84),hair=(60,44,38),goat=(60,44,38),hat='feather'),
 'dok':_m((46,46,60),(40,40,52),skirt=.78,hair=(190,188,184),brow=((170,166,160),24),glass=1,goat=(200,196,190),hat='doc',B=(.64,.40,.84)),
 'may':_m((130,44,60),(70,40,48),skirt=.50,B=(.84,.50,.82),H=(.54,.48,.55),hair=(150,140,132),brow=((120,110,104),22),bags=1,chain=1,hat='may',cheek=1),
 'prs':_m((240,234,216),(200,190,170),skirt=.80,bald=1,hair=(150,140,130),brow=((120,110,100),20)),
 'brd':_w((250,248,240),hair=(120,76,46),brow=((96,60,36),14),veil2=1)})
SPEC['trn2']=_w((196,60,54),hair=(214,150,70),brow=((170,112,50),13),eye=.145)
PP=('fra','trn2','hus','pe1','pe2','pe3','pm1','pm2','pm3','pm4','dok','may','prs','brd');FOLK=('pe1','pm1','pe2','pm2','pe3','pm3','pm4');_t6=_P.ttex
def tt6(who,w,h,v,holes=0):
    if who not in PP:return _t6(who,w,h,v,holes)
    s=SPEC[who]
    def mk():
        im=paint(w,h,s['c']);W,H=im.size;d=ImageDraw.Draw(im);wt=(250,244,226);Q=lambda P,f,lw=8:(d.polygon([(x*W,y*H) for x,y in P],fill=f),d.line([(x*W,y*H) for x,y in P+[P[0]]],fill=INK,width=lw,joint='curve'));dot=lambda x,y,r=11,f=(222,190,90):d.ellipse([x*W-r,y*H-r,x*W+r,y*H+r],fill=f,outline=INK,width=6)
        if who=='trn2':Q([(.28,0),(.72,0),(.5,.30)],s['sk']);[dot(x,y,12,wt) for x,y in((.2,.4),(.5,.55),(.8,.4),(.3,.78),(.7,.78))]
        elif who in('fra','pe1','pe2','pe3','brd'):
            Q([(.28,0),(.72,0),(.66,.24),(.34,.24)],wt);Q([(.30,.26),(.70,.26),(.62,.92),(.38,.92)],dk_(s['c'],.74) if who!='brd' else (232,226,214));[d.line([(.40*W,(.34+.13*i)*H),(.60*W,(.42+.13*i)*H)],fill=wt,width=7) for i in range(4)];[d.line([(.60*W,(.34+.13*i)*H),(.40*W,(.42+.13*i)*H)],fill=wt,width=7) for i in range(4)]
        elif who in('pm1','pm2','pm3','pm4','hus'):
            Q([(.38,0),(.62,0),(.5,.34)],wt);[d.line([((.44+.02*i)*W,(.06+.08*i)*H),((.56-.02*i)*W,(.06+.08*i)*H)],fill=INK,width=6) for i in range(3)];Q([(0,.72),(1,.70),(1,.80),(0,.82)],(84,58,44),7);Q([(.44,.69),(.56,.69),(.56,.83),(.44,.83)],(222,190,90),6)
            if who in('pm1','hus'):Q([(.12,.34),(.30,.34),(.30,.52),(.12,.52)],dk_(s['c'],1.2),6);[d.line([(x*W,y*H),((x+.03)*W,y*H)],fill=INK,width=5) for x in(.10,.29) for y in(.38,.44,.50)]
        elif who=='dok':Q([(.30,0),(.70,0),(.62,.16),(.38,.16)],wt);wob(d,(.5*W,.16*H),(.5*W,H),7);[dot(.5,y,10) for y in(.30,.48,.66,.84)]
        elif who=='may':Q([(0,0),(.30,0),(.24,H and 1),(0,1)],(236,226,206),7);Q([(1,0),(.70,0),(.76,1),(1,1)],(236,226,206),7);[dot(.5+.20*cs(a),.18+.26*sn(a),13) for a in(.2,.7,1.2,1.57,1.95,2.45,2.95)];dot(.5,.50,26)
        elif who=='prs':Q([(.40,0),(.60,0),(.62,1),(.38,1)],(160,50,60),7);Q([(.47,.22),(.53,.22),(.53,.34),(.59,.34),(.59,.41),(.53,.41),(.53,.62),(.47,.62),(.47,.41),(.41,.41),(.41,.34),(.47,.34)],(222,190,90),6)
        return im
    return tex(('HT',who,v,holes),mk)
_P.ttex=tt6;_b6=bloke
def bloke(S,who,pos,yaw=0,hat=None,red=0,**k):
    if who not in PP:return _b6(S,who,pos,yaw,hat,**k)
    r=_b6(S,who,pos,yaw,hat='',**k);s=SPEC[who];H=s['H'];z=H[2]/2;h,HR=r['h'],r['HR'];n=who+'.hat';hh=s.get('hat') if hat is None else hat
    if s.get('cap') and hat is None:S.box((H[0]+.13,H[1]+.10,.20),h((0,.03,z+.05)),(250,246,234),HR,name=n,top=.8);[S.box((.08,.30,.36),h((q*(H[0]/2+.06),.04,-.02)),(250,246,234),HR@ry(q*-4),name=n) for q in(-1,1)]
    if s.get('veil2'):S.box((H[0]+.16,.10,.90),h((0,H[1]/2+.07,-.15)),(250,250,246),HR,name=n);S.box((H[0]+.10,H[1]+.08,.08),h((0,.02,z+.08)),(250,206,120),HR,name=n)
    if hh=='floppy':S.box((H[0]+.20,H[1]+.18,.12),h((.03,.02,z+.08)),dk_(s['c'],.7),HR@ry(6),name=n,top=.8)
    elif hh=='straw':S.box((H[0]+.42,H[1]+.36,.05),h((0,0,z+.05)),(228,192,104),HR,name=n);S.box((H[0]-.02,H[1],.18),h((0,.02,z+.14)),(228,192,104),HR,name=n,top=.8)
    elif hh=='feather':S.box((H[0]+.10,H[1]+.08,.18),h((0,.02,z+.10)),(70,96,70),HR,name=n,top=.7);S.box((.07,.05,.42),h((.24,.05,z+.30)),(214,70,60),HR@ry(24),name=n,top=.4)
    elif hh=='doc':S.box((H[0]+.06,H[1]+.05,.14),h((0,.02,z+.06)),(36,36,48),HR,name=n);S.box((H[0]+.34,H[1]+.30,.07),h((0,.02,z+.17)),(36,36,48),HR,name=n);S.limb(h((.30,-.15,z+.18)),h((.34,-.17,z-.10)),.035,(222,190,90))
    elif hh=='may':S.box((H[0]+.26,H[1]+.22,.20),h((0,.02,z+.10)),(130,44,60),HR,name=n,top=.86);S.box((.12,.05,.12),h((0,-H[1]/2-.11,z+.10)),(222,190,90),HR@ry(45),name=n)
    return r
# the step : long long short, long long short. the same rhythm as the song
G_=(0,.75,1.5,2,2.75,3.5,4)
def stepq(t,ph=0):
    """which foot (-1..1, eased) and how far through the hop (0..1)"""
    b=t/BT+ph;bar=math.floor(b/4);m=b-4*bar;i=max(j for j in range(6) if G_[j]<=m+1e-6);f=(m-G_[i])/(G_[i+1]-G_[i]);n=bar*6+i;a=1 if n%2 else -1;e=min(1,f*2.6);e=e*e*(3-2*e);return lp(-a,a,e),f
def dance(S,who,pos,t,yaw=0,ph=0,amp=1.,up=1,hop_=.10,hl=None,hr=None,lean=(0,0),**k):
    """a dance, not a flail : both arms swing to the side of the landing foot, on the beat"""
    q,f=stepq(t,ph);z=1.48*(SPEC[who]['hip']+SPEC[who]['B'][2])/1.58
    return bloke(S,who,(pos[0]+.05*q*amp,pos[1],pos[2]+hop_*amp*math.sin(math.pi*f)),yaw+5*q,walk=.25*q,amp=24*amp,lean=(lean[0],lean[1]+7*q*amp),hr=hr or (.46,-.34,z+.42*up*q*amp+.12),hl=hl or (-.46,-.34,z-.42*up*q*amp+.12),**k)
def timber(S,x,y,w=2.2,h=3.4,c=(236,222,190),k=0,d=1.,yaw=0):
    """a crooked half timbered house"""
    R=rz(yaw)@ry((-1)**k*1.6);p=A([x,y,0]);q=lambda a,b,c_:p+R@A([a,b,c_]);B_=dk_(BEAM,d);S.box((w,1.2,h),q(0,0,h/2),dk_(c,d),R);S.box((w+.16,1.3,h*.46),q(0,-.06,h*.74),dk_(c,d),R)
    for zf in(.02,.49,.96):S.box((w+.2,.08,.15),q(0,-.72,h*zf+.06),B_,R)
    for a in(-.5,0,.5):S.box((.13,.08,h*.47),q(a*w,-.72,h*.73),B_,R);S.box((.13,.08,h*.47),q(a*w*.96,-.63,h*.26),B_,R)
    for s_ in(-1,1):S.limb(q(s_*w*.06,-.72,h*.53),q(s_*w*.44,-.72,h*.93),.10,B_);S.box((.42,.06,.52),q(s_*w*.25,-.66,h*.28),dk_((250,214,120),d) if (k+s_)%2 else dk_((110,130,140),d),R)
    S.box((w+.5,1.6,1.3),q(0,0,h+.62),dk_(((170,82,60),(140,80,70),(150,100,66))[k%3],d),R,top=.16)
def town(S,t=0,y=7,sky=SKYD,d=1.,church=1,g=STN):
    bg(S,sky,20);S.box((70,.1,24),(0,20.02,30.9),sky,ink=False,jit=0,flag=1);S.box((46,40,.1),(0,10,-.05),dk_(g,d),ink=False,jit=0);r=random.Random(4)
    for i in range(34):S.box((.62,.40,.03),(-4.2+8.4*r.random(),-1.6+7*r.random(),.012),dk_(g,d*(.86+.2*r.random())),rz(8*rnd(i)),jit=.01,lw=5)
    for i in range(7):timber(S,-7.2+2.4*i,y+.5*(i%2),2.2,2.9+.8*((i*5)%3)/2,((236,222,190),(226,196,150),(240,214,200),(214,220,200))[i%4],i,d)
    if church:S.box((1.5,1.2,7.0),(1.9,y+4,3.5),dk_((196,140,112),d));S.box((1.3,1.1,3.6),(1.9,y+4,8.8),dk_((180,126,100),d),top=.05);S.box((.7,.05,1.5),(1.9,y+3.38,5.2),dk_((70,90,120),d))
def stage(S,y=1.2,w=4.4,z=.55):S.box((w,2.2,.12),(0,y,z),(176,120,74));S.box((w,.10,z),(0,y-1.06,z/2),(134,90,58));[S.box((.05,.12,z),(-w/2+.5*i,y-1.08,z/2),(104,70,48),ink=False) for i in range(int(w/.5)+1)];[S.limb((q*(w/2-.15),y+.9,z),(q*(w/2-.15),y+.9,3.5),.10,WD) for q in(-1,1)];[S.box((.32,.04,.40),(-w/2+.35+.42*i,y+.9,3.30+.05*(i%2)),((206,58,50),(250,206,90),(90,140,126))[i%3],top=1.,) for i in range(int(w/.42))];S.limb((-w/2+.15,y+.9,3.5),(w/2-.15,y+.9,3.5),.05,(104,70,48))
def drum(S,p,t,s=1.):p=A(p,float);S.box((.62*s,.50*s,.46*s),p,(206,58,50),top=1.);S.box((.66*s,.54*s,.07*s),p+A([0,0,.23*s]),(250,244,226));S.box((.66*s,.54*s,.07*s),p-A([0,0,.20*s]),(222,190,90))
def player(S,who,p,t,inst,yaw=0,ph=0,**k):
    """one musician. hands stay on the instrument and only move on the beat"""
    b=t/BT+ph;q,f=stepq(t,ph);x,y,z=p;zz=.04*abs(math.sin(math.pi*f));R=rz(yaw);o=A([x,y,z+zz]);w=lambda a:('w',tuple(o+R@A(a)))
    if inst=='drum':h1=.34*(1-min(1,f*3)) if q>0 else .0;h2=.34*(1-min(1,f*3)) if q<=0 else .0;r=bloke(S,who,(x,y,z+zz),yaw,hr=w((.22,-.62,1.34+.30*f*(q<0))),hl=w((-.22,-.62,1.34+.30*f*(q>0))),**k);drum(S,o+R@A([0,-.62,1.02]),t);[S.limb(r[s_][0],r[s_][0]+R@A([0,-.16,-.12]),.035,(240,220,180)) for s_ in('L','R')]
    elif inst=='fiddle':a=.16*sn(b*math.pi);r=bloke(S,who,(x,y,z+zz),yaw,hl=w((-.34,-.60,1.66)),hr=w((.20+a,-.66,1.52)),head=(0,0,-8),**k);S.box((.24,.10,.44),o+R@A([-.10,-.46,1.58]),(170,92,50),R@ry(-62),top=.8);S.limb(o+R@A([-.26,-.50,1.66]),o+R@A([-.58,-.56,1.84]),.05,(104,60,40));S.limb(r['R'][0]+R@A([-.55,-.02,.26]),r['R'][0],.028,(240,226,190))
    elif inst=='pipe':r=bloke(S,who,(x,y,z+zz),yaw,hl=w((-.06,-.58,1.42+.03*q)),hr=w((.06,-.62,1.26-.03*q)),**{**k,'mouth':'o'});S.limb(o+R@A([0,-.36,1.80]),o+R@A([0,-.74,1.10]),.075,(214,170,100))
    else:r=bloke(S,who,(x,y,z+zz),yaw,hl=w((-.10,-.58,1.60)),hr=w((.12,-.60,1.56)),**{**k,'mouth':'o'});S.limb(o+R@A([0,-.36,1.80]),o+R@A([0,-1.0,1.92+.06*q]),.08,(222,190,90));S.box((.34,.24,.34),o+R@A([0,-1.08,1.94+.06*q]),(222,190,90),R)
    return r
def notes(S,t,p,n=4,c=(40,34,50)):
    for i in range(n):v=(t*.9+i/n)%1;x=p[0]+.5*sn(i*2.1+t*2);z=p[2]+1.3*v;S.box((.14,.03,.10),(x,p[1],z),c,ry(-18),flag=2);S.box((.03,.03,.30),(x+.06,p[1],z+.17),c,flag=2)
def wagon(S,p,t,s=1.):
    x,y,z=p;b=.03*abs(sn(t*16));S.box((2.7*s,1.3*s,.12*s),(x,y,z+.62*s+b),WD);S.box((2.7*s,.08*s,.46*s),(x,y-.62*s,z+.88*s+b),dk_(WD,1.15));[S.box((.08*s,.10*s,.46*s),(x-1.3*s+.52*i*s,y-.66*s,z+.88*s+b),dk_(WD,.8)) for i in range(6)]
    for a in(-.85,.85):
        for k in range(4):S.box((.96*s,.10*s,.10*s),(x+a*s,y-.76*s,z+.48*s),(104,70,48),ry(k*45-t*160))
        for k in range(8):S.box((.40*s,.12*s,.10*s),(x+a*s+.48*s*cs(k*.785-t*2.8),y-.76*s,z+.48*s+.48*s*sn(k*.785-t*2.8)),(84,58,44),ry(-(k*45-t*160)+90))
def redshoe(S,p,s=1.,R=None):R=I3 if R is None else R;p=A(p,float);q=lambda v:p+R@(A(v,float)*s);S.box((.26*s,.56*s,.16*s),q((0,0,.08)),(206,44,46),R);S.box((.25*s,.28*s,.18*s),q((0,.14,.22)),(206,44,46),R,top=.9);S.box((.27*s,.58*s,.04*s),q((0,0,.0)),(84,40,40),R);S.box((.14*s,.04*s,.10*s),q((0,-.02,.20)),(222,190,90),R)
def puff(*a,**k):_O.dust(*a,**k)
