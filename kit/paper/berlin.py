"""berlin.py : Berlin, 1989. the wall (it can fall over), a checkpoint, a press room, tiny plastic cars, bananas and a lot of denim"""
from nineties import *
import people as _P
NIT=(34,42,82);CONC=(186,186,182);DUSK=(70,82,130);CURT=(214,190,146);BEI=(226,214,184)
SPEC.update({
 'spk':dict(sk=(244,206,178),B=(.78,.48,.84),H=(.54,.47,.58),c=(112,116,132),pc=(80,84,98),hip=.78,hair=(150,144,140),eye=.12,brow=((128,122,118),19),ey=.44,nose='wedge',glass=1,bags=1,cheek=1),
 'grd':dict(sk=(240,196,164),B=(.72,.44,.86),H=(.50,.45,.57),c=(112,122,100),pc=(96,104,88),hip=.82,hair=(92,66,48),eye=.125,brow=((78,54,40),20),ey=.44,nose='wedge',tache=(98,70,50),cheek=1),
 'gr2':dict(sk=(236,190,158),B=(.58,.37,.84),H=(.46,.42,.57),c=(112,122,100),pc=(96,104,88),hip=.86,hair=(196,156,92),eye=.12,brow=((168,130,74),15),ey=.44,nose='line'),
 'bss':dict(sk=(238,186,160),B=(.88,.54,.84),H=(.58,.50,.56),c=(126,104,78),pc=(96,80,62),hip=.72,hair=(96,90,90),bald=1,eye=.105,brow=((80,74,74),24),ey=.45,nose='wedge',bags=1),
 'rep':dict(sk=(236,188,154),B=(.58,.37,.82),H=(.47,.42,.57),c=(86,70,110),pc=(60,56,70),hip=.84,hair=(50,38,34),eye=.13,brow=((44,32,30),17),ey=.44,nose='wedge'),
 'pnk':dict(sk=(248,212,190),B=(.52,.33,.74),H=(.45,.41,.54),c=(40,40,50),pc=(90,60,110),hip=.84,hair=(226,70,130),mohawk=1,eye=.14,brow=((60,40,50),12),ey=.44,nose='line'),
 'mul':dict(sk=(242,198,166),B=(.62,.39,.80),H=(.48,.43,.56),c=(96,132,176),pc=(120,150,190),hip=.84,hair=(206,160,84),mullet=1,eye=.125,brow=((176,132,66),16),ey=.44,nose='wedge',tache=(200,154,80)),
 'gra':dict(sk=(244,210,188),B=(.60,.40,.64),H=(.46,.42,.52),c=(150,96,120),pc=(120,80,100),hip=.74,hair=(222,218,216),bob=1,skirt=.56,scarfy=1,eye=.125,brow=((190,184,180),13),ey=.45,nose='wedge',glass=1,cheek=1),
 'dad':dict(sk=(238,192,160),B=(.66,.42,.80),H=(.48,.43,.56),c=(176,90,66),pc=(84,100,140),hip=.80,hair=(70,50,42),eye=.125,brow=((58,42,36),20),ey=.44,nose='wedge',tache=(74,54,44)),
 'trn':dict(sk=(246,208,182),B=(.54,.35,.80),H=(.45,.41,.55),c=(214,184,130),pc=(214,184,130),hip=.88,hair=(120,70,44),bob=1,skirt=.60,eye=.135,brow=((98,56,36),13),ey=.44,nose='line',cheek=1),
 'sis':dict(sk=(240,198,168),B=(.58,.37,.76),H=(.48,.43,.55),c=(110,160,150),pc=(90,110,130),hip=.80,hair=(120,86,62),bob=1,eye=.125,brow=((98,70,50),15),ey=.44,nose='wedge',cheek=1)})
BP=('spk','grd','gr2','bss','rep','pnk','mul','gra','dad','trn','sis');_t4=_P.ttex
def ttb(who,w,h,v,holes=0):
    if who not in BP:return _t4(who,w,h,v,holes)
    s=SPEC[who]
    def mk():
        im=paint(w,h,s['c']);W,H=im.size;d=ImageDraw.Draw(im);G=(222,190,90);wt=(250,246,236)
        Q=lambda P,f,lw=8:(d.polygon([(x*W,y*H) for x,y in P],fill=f),d.line([(x*W,y*H) for x,y in P+[P[0]]],fill=INK,width=lw,joint='curve'));dot=lambda x,y,r=11,f=G:d.ellipse([x*W-r,y*H-r,x*W+r,y*H+r],fill=f,outline=INK,width=6)
        lap=lambda q,a:(Q([(.34,0),(.5,.48),(.34,.40),(.18,.06)],dk_(s['c'],q)),Q([(.66,0),(.5,.48),(.66,.40),(.82,.06)],dk_(s['c'],q)),wob(d,(.5*W,.48*H),(.5*W,H),7),[dot(.5,y,11,a) for y in(.62,.82)])
        if who in('spk','bss','rep'):
            Q([(.34,0),(.66,0),(.5,.46)],wt);Q([(.45,.03),(.55,.03),(.58,.36),(.5,.44),(.42,.36)],dict(spk=(120,60,70),bss=(70,80,60),rep=(206,80,60))[who]);lap(1.2,(50,46,50))
            if who!='rep':Q([(.24,.22),(.31,.20),(.32,.27),(.25,.29)],(200,50,46),5)
        elif who in('grd','gr2'):
            wob(d,(.5*W,.14*H),(.5*W,H),7);Q([(.36,0),(.64,0),(.5,.16)],(226,222,206));Q([(.47,.02),(.53,.02),(.54,.13),(.46,.13)],(60,60,60),5);[dot(.5,y,10,(190,190,180)) for y in(.26,.42,.58)];[Q([(x,.26),(x+.22,.26),(x+.22,.42),(x,.42)],dk_(s['c'],.9),7) for x in(.13,.65)];Q([(0,.72),(1,.72),(1,.83),(0,.83)],(58,46,40),7);Q([(.43,.70),(.57,.70),(.57,.85),(.43,.85)],(190,190,180),6);Q([(0,0),(.20,0),(.14,.09),(0,.10)],(90,130,84),6);Q([(1,0),(.80,0),(.86,.09),(1,.10)],(90,130,84),6)
        elif who=='pnk':Q([(.36,0),(.64,0),(.5,.30)],(230,230,226));wob(d,(.5*W,.3*H),(.5*W,H),6);[dot(x,y,8,(200,204,214)) for x in(.12,.88) for y in(.12,.24,.36)];Q([(.62,.52),(.86,.50),(.84,.70),(.64,.72)],(226,70,90),6);d.line([(.12*W,.60*H),(.36*W,.74*H)],fill=(200,204,214),width=9)
        elif who=='mul':Q([(.36,0),(.64,0),(.5,.24)],wt);wob(d,(.5*W,.24*H),(.5*W,H),7);[Q([(x,.26),(x+.22,.26),(x+.21,.44),(x+.11,.48),(x+.01,.44)],dk_(s['c'],1.12),7) for x in(.13,.65)];[dot(.5,y,9,(214,160,90)) for y in(.36,.56,.76)];Q([(0,.92),(1,.92),(1,1),(0,1)],dk_(s['c'],.8),6)
        elif who=='gra':Q([(.3,0),(.7,0),(.5,.24)],wt);[dot(.5,y,12,(230,210,190)) for y in(.36,.58,.80)];[Q([(x,.56),(x+.22,.56),(x+.22,.78),(x,.78)],dk_(s['c'],.85),7) for x in(.10,.68)]
        elif who=='dad':[wob(d,(x*W,0),(x*W,H),9,dk_(s['c'],.68)) for x in(.2,.4,.6,.8)];[wob(d,(0,y*H),(W,y*H),9,dk_(s['c'],.68)) for y in(.2,.45,.7,.92)];Q([(.36,0),(.64,0),(.5,.16)],s['sk']);[dot(.5,y,9,wt) for y in(.30,.55,.80)]
        elif who=='trn':Q([(.34,0),(.66,0),(.5,.34)],(200,70,80));Q([(.34,0),(.5,.40),(.30,.34),(.14,.05)],dk_(s['c'],1.1));Q([(.66,0),(.5,.40),(.70,.34),(.86,.05)],dk_(s['c'],1.1));[dot(x,y,10,(110,84,60)) for x in(.36,.64) for y in(.50,.68)];Q([(0,.82),(1,.82),(1,.92),(0,.92)],dk_(s['c'],.8),7)
        elif who=='sis':Q([(.36,0),(.64,0),(.5,.18)],s['sk']);[d.ellipse([x*W-20,y*H-20,x*W+20,y*H+20],outline=(240,236,220),width=9) for x,y in((.2,.4),(.5,.52),(.8,.40),(.32,.78),(.68,.80))]
        return im
    return tex(('HT',who,v,holes),mk)
_P.ttex=ttb;_b4=bloke
def bloke(S,who,pos,yaw=0,hat=None,**k):
    if who not in BP and hat!='pk':return _b4(S,who,pos,yaw,hat,**k)
    hh=dict(grd='pk',gr2='pk').get(who,'') if hat is None else hat;r=_b4(S,who,pos,yaw,hat='' if hh=='pk' else hh,**k);s=SPEC[who];H=s['H'];z=H[2]/2;h,HR=r['h'],r['HR'];n=who+'.hat'
    if hh=='pk':
        c=(112,122,100);S.box((H[0]+.06,H[1]+.06,.13),h((0,.01,z+.05)),dk_(c,.8),HR,name=n);S.box((H[0]+.24,H[1]+.22,.12),h((0,.02,z+.17)),c,HR@rx(-6),name=n,top=.90);S.box((.42,.20,.04),h((0,-H[1]/2-.11,z-.01)),(28,28,32),HR@rx(14),name=n);S.box((.13,.04,.13),h((0,-H[1]/2-.05,z+.10)),(222,190,90),HR,name=n)
    if s.get('mohawk') and not hh:
        for i in range(6):S.box((.07,.12,.26-.02*abs(i-2)),h((0,-.16+.075*i,z+.20)),s['hair'],HR@rx(8-6*i),top=.4,name=n)
    if s.get('mullet'):S.box((H[0]+.02,.10,.46),h((0,H[1]/2+.04,-.18)),s['hair'],HR,name=n);[S.box((.06,.16,.40),h((q*(H[0]/2+.02),H[1]/2-.06,-.16)),s['hair'],HR,name=n) for q in(-1,1)]
    if s.get('scarfy') and not hh:S.box((H[0]+.16,H[1]+.12,.16),h((0,.03,z+.05)),(206,90,70),HR,top=.84,name=n);[S.box((.08,.30,.40),h((q*(H[0]/2+.07),.03,-.02)),(206,90,70),HR@ry(q*-5),name=n) for q in(-1,1)]
    return r
def _graf(im,k):
    d=ImageDraw.Draw(im);W,H=im.size;r=random.Random(k*7+3);C=((226,70,90),(70,150,206),(250,200,70),(110,180,100),(240,130,60),(170,90,180))
    for i in range(4):
        c=C[r.randrange(6)];x,y=r.uniform(.2,.8)*W,(.25+.18*i)*H;t=(k+i)%5;s=r.uniform(.14,.24)*W
        if t==0:d.ellipse([x-s,y-s,x+s,y+s],fill=c,outline=INK,width=8);[d.ellipse([x+q*s*.4-8,y-s*.3-8,x+q*s*.4+8,y-s*.3+8],fill=INK) for q in(-1,1)];d.arc([x-s*.5,y-s*.3,x+s*.5,y+s*.6],10,170,fill=INK,width=9)
        elif t==1:d.polygon([(x,y+s),(x-s,y-s*.1),(x-s*.5,y-s*.8),(x,y-s*.3),(x+s*.5,y-s*.8),(x+s,y-s*.1)],fill=c);d.line([(x,y+s),(x-s,y-s*.1),(x-s*.5,y-s*.8),(x,y-s*.3),(x+s*.5,y-s*.8),(x+s,y-s*.1),(x,y+s)],fill=INK,width=8)
        elif t==2:d.line([(x-s+2*s*j/7,y+s*.4*(-1)**j) for j in range(8)],fill=c,width=24,joint='curve')
        elif t==3:txt(im,('FREE','PEACE','HI','WHY?','LOVE')[(k*3+i)%5],x/W if .3<x/W<.7 else .5,y/H,int(W*.26),c)
        else:d.polygon([(x+s*sn(a*.628)*(1 if a%2==0 else .42),y-s*cs(a*.628)*(1 if a%2==0 else .42)) for a in range(10)],fill=c,outline=INK)
def slab(S,p,a=0,k=0,graf=1,h=3.4,w=1.18,crack=0,d=1.,yaw=0):
    """one piece of the wall. a: degrees tipped towards the camera, hinged at the foot"""
    R=rz(yaw)@rx(a);p=A(p,float);c=dk_(CONC,d);q=lambda v:p+R@A(v,float)
    def f(im,d_):
        W,H=im.size
        if graf:_graf(im,k)
        [d_.line([(0,y*H),(W,y*H)],fill=dk_(c,.85),width=5) for y in(.33,.66)]
        if crack:
            r=random.Random(k);P=[(.5*W,.10*H)]
            for i in range(9):P.append((min(W*.95,max(W*.05,P[-1][0]+r.uniform(-.22,.22)*W)),P[-1][1]+.10*H))
            d_.line(P,fill=INK,width=int(8+10*crack),joint='curve');[d_.line([P[i],(P[i][0]+r.choice((-1,1))*.3*W,P[i][1]+.09*H)],fill=INK,width=8) for i in(2,4,6)]
    S.box((w,.26,h),q((0,0,h/2)),c,R,front=img(('slab',k,graf,crack,d,h),w,h,c,f,8,560),jit=0);S.box((w,.40,.34),q((0,0,h+.10)),dk_(c,.94),R)
def berlinwall(S,y=3.,x0=-4,n=8,graf=1,h=3.4,skip=(),d=1.,k0=0):[slab(S,(x0+1.2*i,y,0),0,i+k0,graf,h,d=d) for i in range(n) if i not in skip]
def nightsky(S,c=NIT,stars=1,g=(96,98,112)):
    bg(S,c,16);S.box((60,.1,24),(0,16.02,30.9),c,ink=False,jit=0,flag=1);S.box((44,34,.1),(0,8,-.05),g,ink=False,jit=0)
    if stars:[S.box((.10,.03,.10),(-9+18*random.Random(i).random(),15.8,6+9*random.Random(i*7).random()),(230,232,250),ry(45),ink=False,flag=1) for i in range(26)]
def blocks(S,y=12,c=(70,76,112),lit=1,n=8):
    for i in range(n):
        h=3.4+1.6*((i*5)%3);x=-9+2.6*i;S.box((2.2,1.2,h),(x,y,h/2),dk_(c,1-.07*(i%3)));[S.box((.30,.04,.42),(x-.65+.65*a,y-.63,.8+.8*b),(250,216,130) if (i*7+a*3+b*5)%3 and lit else dk_(c,.7),flag=1) for a in range(3) for b in range(int(h/.8)-1)]
def watchtower(S,p,t=0,s=1.):
    x,y,z=p;S.box((.7*s,.7*s,4.2*s),(x,y,2.1*s),(166,166,164));S.box((1.6*s,1.4*s,1.0*s),(x,y,4.6*s),(176,176,172));S.box((1.5*s,.1,.42*s),(x,y-.72*s,4.7*s),(250,226,150),flag=1);S.box((1.8*s,1.6*s,.16*s),(x,y,5.2*s),(120,120,122));a=30*sn(t*1.3);[S.box((.30+.35*i,.02,1.0),A([x,y-1.0,4.2*s])+ry(180+a)@A([0,0,.8+1.0*i]),(250,240,190),ry(180+a),ink=False,flag=3) for i in range(0)]
def lampost(S,p,h=3.6):S.box((.10,.10,h),(p[0],p[1],h/2),(76,80,92));S.box((.66,.14,.10),(p[0]+.25,p[1],h),(76,80,92));S.box((.36,.18,.10),(p[0]+.45,p[1]-.02,h-.08),(255,244,196),flag=1)
def barrier(S,p,op=0,w=2.5):
    x,y,z=p;S.box((.30,.34,1.15),(x,y,.57),(120,124,130));R=ry(-82*op);o=A([x,y-.20,1.10]);S.box((w,.09,.15),o+R@A([w/2,0,0]),(250,246,236),R);[S.box((.24,.10,.155),o+R@A([.25+.48*i,0,0]),(206,58,50),R) for i in range(int(w/.48))];S.box((.36,.20,.28),o+R@A([-.22,0,0]),(96,100,108),R)
    if op<.5:S.box((.10,.10,1.0),(x+w-.05,y-.05,.5),(120,124,130))
def checkpoint(S,t=0,op=0,by=2.2,bx=-1.35,d=1.,booth=1):
    nightsky(S);blocks(S,13);[slab(S,(x,by+2.4,0),0,i,0,3.2,d=.86) for i,x in enumerate((-4.2,-3.0,-1.8,1.8,3.0,4.2))];lampost(S,(-1.9,by+1.2),3.9);lampost(S,(2.0,by+1.2),3.9);barrier(S,(bx,by,0),op,2.7)
    if booth:S.box((1.2,1.2,2.5),(2.15,by+.4,1.25),(150,160,140));S.box((.9,.1,.75),(2.15,by-.22,1.65),(250,226,150),flag=1);S.box((1.4,1.4,.14),(2.15,by+.4,2.55),(96,100,96))
def tv(S,p,s=1.,k='x',fn=None,R=None,c=(130,90,60)):
    R=I3 if R is None else R;p=A(p,float);q=lambda v:p+R@(A(v,float)*s);S.box((1.10*s,.70*s,.86*s),q((0,0,0)),c,R);S.box((.82*s,.06*s,.66*s),q((-.10,-.35,.0)),(30,30,36),R);S.box((.74*s,.05*s,.58*s),q((-.10,-.37,.0)),(150,190,210),R,front=img(('tv',k),.74,.58,(150,190,210),fn or (lambda im,d:None),7,560),flag=1,jit=0);[S.box((.08*s,.05*s,.08*s),q((.43,-.36,z)),(230,220,200),R@ry(30)) for z in(.22,.05)];S.box((.12*s,.04*s,.20*s),q((.43,-.36,-.22)),(60,50,46),R);[S.limb(q((0,0,.43)),q((x,0,.85)),.025*s,(190,194,204)) for x in(-.3,.3)]
def tvguy(im,d):
    W,H=im.size;d.rectangle([0,0,W,H],fill=CURT);d.rectangle([.10*W,.62*H,.90*W,H],fill=(120,112,120),outline=INK,width=8);d.rectangle([.34*W,.14*H,.66*W,.66*H],fill=(244,206,178),outline=INK,width=9);d.rectangle([.33*W,.10*H,.67*W,.20*H],fill=(150,144,140),outline=INK,width=8);[d.ellipse([x*W-.055*W,.33*H,x*W+.055*W,.33*H+.11*W],fill=(250,248,240),outline=(200,170,90),width=8) for x in(.43,.57)];[d.ellipse([x*W-8,.385*H,x*W+8,.385*H+16],fill=INK) for x in(.43,.57)];d.line([(.44*W,.56*H),(.56*W,.56*H)],fill=INK,width=10)
def pressroom(S,d=1.):
    k=lambda q:dk_(q,d);S.box((9,.1,6),(0,2.4,3),k(CURT),ink=False,jit=0);[S.box((.30,.08,6),(-3.6+.6*i,2.34,3),k(dk_(CURT,.90 if i%2 else 1.05)),ink=False) for i in range(13)];S.box((9,8,.06),(0,-1,-.03),k((106,84,72)),ink=False,jit=0)
def presstable(S,y=.2,mics=3):
    S.box((3.6,.8,.10),(0,y,1.02),(96,66,50));S.box((3.6,.10,1.0),(0,y-.36,.50),(118,82,60))
    for i in range(mics):x=-.62+.62*i if mics==3 else -.3+.6*i;S.limb((x,y-.20,1.07),(x+.04,y-.10,1.34),.025,(50,50,58));S.box((.09,.10,.15),(x+.05,y-.08,1.40),(40,40,48),rx(-20))
def paper(S,p,s=1.,R=None,k='note',mark=0,flag=0):
    """the note. mark: the line he should have read"""
    R=I3 if R is None else R
    def f(im,d):
        W,H=im.size;txt(im,'TRAVEL RULES',.5,.11,int(W*.12));[d.line([(.12*W,(.22+.075*i)*H),((.88-.13*(i%3==2))*W,(.22+.075*i)*H)],fill=(130,124,118),width=10) for i in range(5)]
        if mark:d.rectangle([.07*W,.60*H,.93*W,.80*H],fill=(255,228,110));d.rectangle([.07*W,.60*H,.93*W,.80*H],outline=(206,58,50),width=9);txt(im,'STARTS TOMORROW',.5,.70,int(W*.115),(180,40,40))
        else:txt(im,'STARTS TOMORROW',.5,.70,int(W*.058),(90,84,80))
        d.line([(.12*W,.88*H),(.6*W,.88*H)],fill=(130,124,118),width=10)
    S.box((.80*s,.02*s,1.08*s),p,(250,246,234),R,front=img(('pap',k,mark),.80,1.08,(250,246,234),f,8,800),flag=flag,jit=0)
def trabi(S,p,t=0,c=(170,200,206),yaw=0,s=1.,who=None):
    """the tiny plastic car, side on, driving to -x"""
    R=rz(yaw);p=A(p,float)+A([0,0,.02*sn(t*34)]);q=lambda v:p+R@(A(v,float)*s);S.box((2.0*s,.92*s,.46*s),q((0,0,.56)),c,R);S.box((1.05*s,.84*s,.46*s),q((.12,0,1.0)),dk_(c,1.08),R,top=.82);S.box((.98*s,.86*s,.30*s),q((.12,0,1.0)),(90,110,130),R,top=.88);S.box((.92*s,.80*s,.07*s),q((.12,0,1.25)),(250,246,236),R);S.box((2.06*s,.94*s,.07*s),q((0,0,.52)),(250,246,236),R)
    [S.box((.05*s,.18*s,.18*s),q((-1.02,y,.62)),(255,246,200),R@rx(45),flag=1) for y in(-.32,.32)];S.box((.10*s,1.0*s,.10*s),q((-1.02,0,.38)),(200,204,210),R);S.limb(q((.50,-.47,.70)),q((.66,-.47,.70)),.04*s,(200,204,210))
    for a in(-.62,.66):
        for k in range(3):S.box((.46*s,.12*s,.27*s),q((a,-.44,.24)),(36,34,42),R@ry(k*60+t*500))
        S.box((.16*s,.16*s,.16*s),q((a,-.46,.24)),(206,210,216),R@ry(t*500))
    [S.box(((.10+.05*i)*s,.05*s,(.10+.05*i)*s),q((1.12+.16*i+.1*((t*3)%1),.1,.34+.10*i)),(206,204,206),ry(40*i),flag=2) for i in range(4)]
def banana(S,p,s=1.,R=None,n=4):
    R=I3 if R is None else R;p=A(p,float);q=lambda v:p+R@(A(v,float)*s)
    for i in range(n):
        x=(i-(n-1)/2)*.13;P=[(x*.3,0,.30),(x*.9,-.06,.16),(x*1.3,-.10,-.02),(x*1.3,-.08,-.18)];[S.limb(q(a),q(b),.105*s,(250,214,74) if j<2 else (236,192,60)) for j,(a,b) in enumerate(zip(P,P[1:]))]
    S.box((.12*s,.10*s,.12*s),q((0,0,.34)),(110,84,50),R)
def dust(S,t,box=(-2.4,2.4,-1.2,1.2),n=16,c=(206,202,196)):
    for i in range(n):r=random.Random(i);g=min(1,t*3);S.box(((.25+.5*r.random())*g,.10,(.22+.4*r.random())*g),(lp(box[0],box[1],r.random())*(1+.5*t),lp(box[2],box[3],r.random()),(.1+1.1*r.random())*min(1.4,t*1.8)),c,ry(r.random()*90+t*40),flag=2) if t>0 else None
def mark100(S,p,s=1.,R=None):S.box((.62*s,.02*s,.32*s),p,(150,180,214),R,front=img('dm',.62,.32,(150,180,214),lambda im,d:(txt(im,'100',.34,.5,int(im.width*.28)),d.ellipse([.62*im.width,.18*im.height,.92*im.width,.82*im.height],fill=(200,214,230),outline=INK,width=8)),7),flag=2,jit=0)
def beer(S,p,s=1.):p=A(p,float);S.box((.22*s,.22*s,.32*s),p+A([0,0,.16*s]),(236,176,60));S.box((.25*s,.25*s,.10*s),p+A([0,0,.35*s]),(252,250,244));S.box((.06*s,.06*s,.20*s),p+A([.15*s,0,.16*s]),(236,176,60))
def roll_(S,p,s=1.,bite=0,R=None):
    R=I3 if R is None else R;p=A(p,float);S.box((.42*s,.28*s,.12*s),p+R@A([0,0,.10*s]),(214,156,84),R,top=.8);S.box((.44*s,.29*s,.05*s),p+R@A([0,0,.02*s]),(226,120,110),R);S.box((.42*s,.28*s,.09*s),p+R@A([0,0,-.05*s]),(214,156,84),R)
def hammer(S,p,R,s=1.):p=A(p,float);S.box((.42*s,.18*s,.20*s),p,(110,116,128),R);S.limb(p,p+R@A([0,0,-.70*s]),.065*s,(176,120,70))
CROWD=('pnk','mul','gra','dad','trn','wrk','tee','mom','rep','art')
