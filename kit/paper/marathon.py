"""marathon.py : St. Louis, 1904. runners, one well, two dogs, a dusty road, an open car with brass lamps, a stadium, a very helpful bottle"""
import ballpark as _B                                                    # first : it brings outback in, which resets the shirt painter
from sanfran import *
from ballpark import _seats
import people as _P
import outback as _O
BT=60/136.;HAZE=(232,206,150);SKYH=(150,200,222);FIELD=(190,176,96);RD=(206,168,118);BRS=(232,190,74);CARR=(176,50,48)
_r=lambda sk,c,sh,no,**k:dict(dict(sk=sk,B=(.58,.36,.78),H=(.47,.42,.56),c=c,pc=sk,hip=.86,hair=(84,58,42),eye=.125,brow=((70,48,36),17),ey=.45,nose='line',short=sh,no=no),**k)
_s=lambda c,pc,**k:dict(dict(sk=(240,196,164),B=(.64,.40,.82),H=(.48,.43,.56),c=c,pc=pc,hip=.84,hair=(80,56,42),eye=.12,brow=((66,46,34),19),ey=.45,nose='wedge'),**k)
SPEC.update({
 'lor':_r((244,204,172),(246,240,226),(60,110,170),'31',hair=(120,76,44),brow=((96,60,34),17),cheek=1),
 'hic':_r((240,208,186),(206,64,58),(240,236,224),'20',B=(.56,.35,.80),hair=(70,50,40),bags=1),
 'car':_r((206,150,110),(244,238,222),(96,84,76),'3',B=(.50,.33,.66),hip=.74,hair=(36,30,30),brow=((32,26,26),21),tache=(40,32,32),hat='beret3',nose='wedge'),
 'crl':_r((206,150,110),(244,238,222),None,'3',B=(.50,.33,.66),hip=.74,pc=(96,84,76),hair=(36,30,30),brow=((32,26,26),21),tache=(40,32,32),hat='beret3',nose='wedge'),
 'tau':_r((120,78,56),(250,206,90),(70,110,90),'35',hair=(30,26,28),brow=((28,24,26),18)),
 'rn1':_r((238,190,156),(120,170,120),(70,70,90),'9',tache=(90,60,42),nose='wedge',B=(.66,.40,.78)),'rn2':_r((246,210,182),(240,150,80),(60,64,84),'17',hair=(210,160,84),brow=((170,124,60),15)),'rn3':_r((226,176,140),(150,120,180),(240,236,224),'24',goat=(70,50,40)),
 'tra':_s((110,120,140),(70,66,72),vest=1,hat='cab4'),'trb':_s((150,110,76),(74,70,80),vest=1,hat='bowl4',tache=(90,60,42),sk=(232,184,150)),
 'sul':_s((60,64,92),(50,50,66),B=(.84,.52,.84),H=(.54,.47,.57),hip=.78,hair=(150,144,138),brow=((130,124,118),24),tache=(160,154,146),hat='bowl4',tie=(176,50,54)),
 'drv':_s((120,96,70),(70,62,58),hat='gog',tie=(60,60,70)),
 'pho':_s((90,70,80),(60,54,60),hat='cab4',tie=(40,40,50),hair=(160,96,54)),
 'ali':dict(sk=(248,214,192),B=(.54,.34,.78),H=(.46,.41,.55),c=(84,130,190),pc=(70,110,166),hip=.82,hair=(150,96,56),bob=1,skirt=.82,eye=.14,brow=((120,74,40),13),ey=.44,nose='line',cheek=1,lips=(206,70,76),lash=1,hat='bighat')})
MPP=('lor','hic','car','crl','tau','rn1','rn2','rn3','tra','trb','sul','drv','pho','ali');RUN=('rn1','rn2','rn3','lor','hic','tau','car');_t8=_P.ttex
def tt8(who,w,h,v,holes=0):
    if who not in MPP:return _t8(who,w,h,v,holes)
    s=SPEC[who]
    def mk():
        im=paint(w,h,s['c']);W,H=im.size;d=ImageDraw.Draw(im);wt=(250,246,234);Q=lambda P,f,lw=8:(d.polygon([(x*W,y*H) for x,y in P],fill=f),d.line([(x*W,y*H) for x,y in P+[P[0]]],fill=INK,width=lw,joint='curve'));dot=lambda x,y,r=11,f=(60,50,50):d.ellipse([x*W-r,y*H-r,x*W+r,y*H+r],fill=f,outline=INK,width=6)
        if s.get('no'):
            Q([(.30,0),(.70,0),(.62,.15),(.38,.15)],s['sk'],7);[wob(d,(x*W,0),(x*W,H),12,dk_(s['c'],.72)) for x in(.10,.90)];Q([(.22,.32),(.78,.30),(.79,.72),(.23,.74)],wt,8);txt(im,s['no'],.505,.52,int(W*.34),(40,36,44));[dot(x,y,7,(150,150,156)) for x,y in((.25,.35),(.75,.33),(.26,.71),(.76,.69))]
        elif s.get('vest'):Q([(0,0),(1,0),(1,1),(0,1)],wt,7);Q([(.10,0),(.34,0),(.5,.34),(.66,0),(.90,0),(.90,1),(.10,1)],s['c'],8);wob(d,(.5*W,.34*H),(.5*W,H),7);[dot(.5,y,10) for y in(.48,.64,.80)];d.arc([.16*W,.50*H,.50*W,.78*H],10,170,fill=BRS,width=8)
        elif who=='ali':Q([(.30,0),(.70,0),(.62,.14),(.38,.14)],wt);[dot(.34+.04*i,.16+.10*math.sin(math.pi*i/8),9,(250,248,240)) for i in range(9)];[wob(d,(x*W,.30*H),(x*W,.84*H),8,(240,240,250)) for x in(.3,.5,.7)];Q([(0,.84),(1,.82),(1,.93),(0,.95)],wt,7)
        else:Q([(.32,0),(.68,0),(.5,.46)],wt);Q([(.44,.03),(.56,.03),(.58,.34),(.5,.42),(.42,.34)],s.get('tie',(120,50,60)),6);Q([(.34,0),(.5,.48),(.34,.40),(.18,.06)],dk_(s['c'],.8));Q([(.66,0),(.5,.48),(.66,.40),(.82,.06)],dk_(s['c'],.8));wob(d,(.5*W,.48*H),(.5*W,H),7);[dot(.5,y,10) for y in(.62,.82)]
        return im
    return tex(('HT',who,v,holes),mk)
_P.ttex=tt8;_b8=bloke
def bloke(S,who,pos,yaw=0,hat=None,**k):
    if who not in MPP:return _b8(S,who,pos,yaw,hat,**k)
    s=SPEC[who];hh=s.get('hat','') if hat is None else hat;r=_b8(S,who,pos,yaw,hat='',**k);H=s['H'];z=H[2]/2;h,HR,T,TR=r['h'],r['HR'],r['T'],r['TR'];n=who+'.h';hp=s['hip']
    if s.get('short') and k.get('legs',True):[S.box((.31,.40,.36),T((q*.155,0,hp-.10)),s['short'],TR,name=n+'s',top=.94) for q in(-1,1)]
    if hh=='beret3':c=(70,80,120);S.box((H[0]+.16,H[1]+.12,.12),h((.04,.02,z+.07)),c,HR@ry(7),name=n,top=.84);S.box((.05,.05,.09),h((.06,.02,z+.17)),c,HR,name=n)
    elif hh=='cab4':c=dk_(s['c'],.7);S.box((H[0]+.18,H[1]+.18,.13),h((0,0,z+.05)),c,HR@rx(5),name=n,top=.84);S.box((.40,.20,.045),h((0,-H[1]/2-.12,z)),dk_(c,.8),HR@rx(12),name=n)
    elif hh=='bowl4':c=(56,46,46);S.box((H[0]+.24,H[1]+.20,.05),h((0,0,z+.03)),c,HR,name=n);S.box((H[0]+.02,H[1]+.02,.21),h((0,.01,z+.14)),c,HR,name=n,top=.72)
    elif hh=='gog':
        c=(110,80,56);S.box((H[0]+.08,H[1]+.08,.18),h((0,.01,z+.05)),c,HR,name=n,top=.82);[S.box((.20,.06,.16),h((q*.115,-H[1]/2-.03,z-.03)),(190,214,222),HR,name=n) for q in(-1,1)];S.box((H[0]+.05,.05,.05),h((0,-H[1]/2-.015,z-.03)),(60,46,40),HR,name=n)
    elif hh=='bighat':S.box((H[0]+.56,H[1]+.44,.05),h((0,0,z+.05)),(244,236,214),HR@ry(5),name=n);S.box((H[0]+.02,H[1],.20),h((0,.02,z+.16)),(244,236,214),HR@ry(5),name=n,top=.86);[S.box((.16,.12,.15),h((-.22+.14*i,-.16,z+.15+.03*(i%2))),((230,110,120),(250,246,234),(84,130,190))[i%3],HR@ry(30*i),name=n,top=.8) for i in range(4)]
    return r
def runr(S,who,pos,t,yaw=0,rate=1,amp=40,ph=0,arms=1,hop=.07,**k):
    """running on the spot. rate 1 : one foot on every beat"""
    w=t/BT*.5*rate+ph;a=sn(2*math.pi*w);s=SPEC[who];z=s['hip']+s['B'][2]
    if arms:k.setdefault('hr',(.40,-.30-.22*a,z-.42+.16*a));k.setdefault('hl',(-.40,-.30+.22*a,z-.42-.16*a))
    k.setdefault('lean',(5,3*a));return bloke(S,who,(pos[0],pos[1],pos[2]+hop*abs(cs(2*math.pi*w))),yaw,walk=w,amp=amp,**k)
def dustp(S,p,t,n=7,s=.6,dx=0.,c=(226,196,150)):_O.dust(S,p,t,n,s,c,dx)
def tree(S,p,s=1.,c=(120,150,84)):
    x,y,z=p;S.limb((x,y,z),(x,y,z+1.5*s),.20*s,(112,80,56));[S.box((w*s,.7*s,.62*s),(x+a*s,y,z+b*s),dk_(c,1-.07*i),ry(8*i),top=.75) for i,(a,b,w) in enumerate(((0,1.75,1.6),(.3,2.2,1.2),(-.25,2.55,.9)))]
def road(S,t=0,v=0,sky=SKYH,d=1.,w=3.6,trees=1,fence=1,sun=1,hz=1):
    """a dirt road to the horizon. v : how fast the sides slide past"""
    bg(S,sky,26);S.box((90,.1,28),(0,26.02,32.6),sky,ink=False,jit=0,flag=1);S.box((70,60,.1),(0,16,-.06),dk_(FIELD,d),ink=False,jit=0);S.box((w,46,.04),(0,16,-.01),dk_(RD,d),ink=False,jit=0);r=random.Random(3);sl=lambda y0,L:-3+((y0+v*t)%L)
    if sun:S.box((1.7,.05,1.7),(-2.4,25.5,10.6),(255,236,140),ry(20+t*20),flag=1);S.box((1.7,.05,1.7),(-2.4,25.45,10.6),(255,236,140),ry(65+t*20),flag=1)
    for i in range(5):S.box((8,1,1.1+.6*(i%3)),(-12+6*i,23-.4*i,.5),dk_((150,160,110),d*(1-.05*(i%2))),top=.6)
    for i in range(34):S.box((.30+.3*r.random(),.22,.05),((r.random()-.5)*w*.92,sl(r.random()*22,22),.02),dk_(RD,d*(.78+.3*r.random())),rz(40*rnd(i)),lw=5)
    if fence:
        for q in(-1,1):
            for i in range(9):y=sl(i*2.4,21.6);S.box((.14,.14,1.05),(q*(w/2+.55),y,.52),dk_((168,128,88),d));S.box((.06,2.5,.12),(q*(w/2+.55),y+1.2,.80),dk_((184,142,98),d));S.box((.06,2.5,.12),(q*(w/2+.55),y+1.2,.46),dk_((184,142,98),d))
    if trees:[tree(S,(q*(w/2+2.0+.8*(i%2)),sl(i*5+2.5*(q>0),20),0),1.05,dk_((120,150,84),d)) for i in range(4) for q in(-1,1)]
    for i in range(26):S.box((.07,.05,.36),((1 if i%2 else -1)*(w/2+.15+.3*r.random()),sl(r.random()*20,20),.18),dk_((206,190,96),d),ry(14*rnd(i)),top=.3,lw=4)
    if hz:[S.box((5,.05,.5),((i*4.3-9+.4*t)%16-8,17-2*i,.6+.5*i),HAZE,flag=2,ink=False) for i in range(3)]
def owheel(S,p,R,s,t,sp):
    c=(50,44,46);q=lambda v:A(p)+R@(A(v,float)*s)
    for k in range(4):S.box((.92*s,.13*s,.38*s),p,c,R@ry(45*k+t*sp),ink=False,jit=0)
    for k in range(4):S.box((.72*s,.15*s,.30*s),p,(214,176,120),R@ry(45*k+t*sp),ink=False,jit=0)
    for k in range(4):S.box((.74*s,.17*s,.055*s),p,(110,60,44),R@ry(45*k+t*sp),lw=4)
    S.box((.17*s,.21*s,.17*s),p,BRS,R@ry(t*sp))
def oldcar(S,p,t=0,yaw=0,c=CARR,s=1.,sp=420,lamp=1,shake=1,flat=0,b=0):
    """open car of 1904, nose to -x. returns q(local) -> world. seats at x .25 (front) and x .95 (back), floor z .78"""
    R=rz(yaw)@ry(b);P=A(p,float)+A([0,0,.025*shake*sn(t*38)]);q=lambda v:P+R@(A(v,float)*s);bx=lambda sz,v,cc,RR=None,**k:S.box(tuple(a*s for a in sz),q(v),cc,R if RR is None else R@RR,**k)
    bx((3.0,.86,.14),(0,0,.58),(60,50,50));bx((.95,.80,.42),(-.98,0,.86),c,top=.94);bx((.06,.70,.36),(-1.48,0,.86),BRS);[bx((.07,.03,.34),(-1.50,y,.86),(120,90,50)) for y in(-.2,0,.2)];bx((.10,.90,.62),(-.42,0,1.02),dk_(c,.85),ry(-14))
    for x,w in((.28,.62),(1.02,.66)):bx((w,.92,.34),(x,0,.82),c);bx((w*.9,.84,.12),(x,0,1.04),(96,60,46));bx((.16,.94,.74),(x+.36,0,1.22),c,ry(10));bx((.08,.84,.58),(x+.27,0,1.26),(96,60,46),ry(10))
    S.limb(q((-.40,-.18,1.10)),q((-.02,-.18,1.52)),.05*s,BRS);[bx((.44,.44*.42,.045),(-.02,-.18,1.54),(60,46,42),ry(40)@rz(45*k)) for k in range(4)]
    for a in(-1.0,1.05):
        for y in(-.50,.50):owheel(S,q((a,y,.42 if not(flat and a<0) else .36)),R,s,t,sp)
        bx((1.05,.20,.07),(a,-.52,.95),dk_(c,.8),ry(0))
    if lamp:[(bx((.20,.20,.22),(-1.42,y,1.16),BRS),bx((.05,.16,.17),(-1.54,y,1.16),(255,246,200),flag=1)) for y in(-.36,.36)]
    return q,R
def dog(S,p,t,yaw=0,s=1.,c=(150,104,66),run=1,bark=0,sit=0,i=0,happy=0):
    """faces -y at yaw 0"""
    R=rz(yaw);w=t/BT+i*.37;b=.10*abs(sn(math.pi*w*2))*run;P=A(p,float)+A([0,0,b*s]);TR=R@rx((9*sn(2*math.pi*w) if run else 0)-(34 if sit else 0));q=lambda v:P+TR@(A(v,float)*s);n='dog%d'%i
    if sit:P=P+A([0,0,-.06*s])
    S.box((.34*s,.80*s,.36*s),q((0,.10,.58)),c,TR,name=n,top=.92);S.box((.28*s,.22*s,.24*s),q((0,-.26,.56)),(244,230,204),TR,name=n)
    for g in(-1,1):
        for e,y in((0,-.22),(1,.42)):
            a=46*sn(2*math.pi*w+(0 if e else math.pi)+.3*g)*run;h0=q((g*.12,y,.48));f=h0+R@rx(a)@(A([0,0,-.48])*s) if not sit else A([h0[0],h0[1],.02])+R@(A([g*.04,-.12 if e else 0,0])*s);S.limb(h0,f,.11*s,dk_(c,.9),name=n)
    S.limb(q((0,.48,.70)),q((.10*sn(t*22),.74,.98)),.08*s,c,name=n);HR=R@rx(-6 if not sit else 4);hc=q((0,-.44,.88)) if not sit else P+R@(A([0,-.36,1.02])*s);h=lambda v:hc+HR@(A(v,float)*s)
    def f(im,d):
        W,H=im.size
        for x in(.26,.74):
            r=.15*W
            if happy:d.arc([x*W-r,.30*H,x*W+r,.30*H+2*r],200,340,fill=INK,width=16)
            else:d.ellipse([x*W-r,.36*H-r,x*W+r,.36*H+r],fill=(252,248,236),outline=INK,width=11);d.ellipse([x*W-r*.35,.38*H-r*.35,x*W+r*.35,.38*H+r*.35],fill=INK);d.line([((x-.16)*W,(.16 if x<.5 else .27)*H),((x+.16)*W,(.27 if x<.5 else .16)*H)],fill=INK,width=19)
    S.box((.42*s,.34*s,.38*s),hc,c,HR,front=img(('dgf',c,happy),.42,.38,c,f,10,1000),top=.96,name=n+'h');[S.box((.11*s,.10*s,.26*s),h((g*.21,.04,.14)),dk_(c,.68),HR@ry(g*-24),name=n+'e',top=.6) for g in(-1,1)]
    S.box((.24*s,.24*s,.15*s),h((0,-.26,-.06)),(244,230,204),HR,name=n+'m');S.box((.11*s,.06*s,.08*s),h((0,-.39,.01)),(40,34,36),HR);o=(.05+.07*abs(sn(t*15))) if bark else .03;S.box((.20*s,.20*s,.06*s),h((0,-.24,-.14-o)),(206,92,92) if bark or happy else (244,230,204),HR@rx(bark*14),name=n+'j')
    if bark:[S.box((.035*s,.03,.06*s),h((x,-.37,-.12-.02)),(255,255,250),HR,top=.2) for x in(-.07,0,.07)]
def stadium(S,t=0,y=8,sky=SKYH,d=1.,jump=1,full=1.,track=1):
    bg(S,sky,24);S.box((90,.1,26),(0,24.02,31.6),sky,ink=False,jit=0,flag=1);S.box((50,46,.1),(0,10,-.05),dk_((206,150,104) if track else (150,176,96),d),ink=False,jit=0)
    if track:[S.box((.06,40,.02),(x,10,.012),dk_((250,244,230),d),ink=False) for x in(-3.0,-1.0,1.0,3.0)]
    S.box((26,.3,1.0),(0,y-.5,.5),dk_((96,120,150),d))
    for j in range(3):
        for i in range(6):b=.10*abs(sn(t*7+i*1.3+j))*jump;S.box((4.2,.2,1.55),(-10.5+4.2*i,y+.3+1.3*j,1.6+1.45*j+b),dk_((120,90,64),d),rx(-12),front=img(('std',i%3,j%2,full),4.2,1.55,(120,90,64),lambda im,d_,i=i,j=j:_seats(im,i%3*7+j%2,full),6,240),jit=0,flag=1 if d>.7 else 0)
    for i in range(9):x=-8+2*i;S.limb((x,y+4.2,5.4),(x,y+4.2,7.2),.07,(150,110,76));S.box((.9,.04,.46),(x+.48+.03*sn(t*5+i),y+4.2,6.9),((206,58,50),(250,246,236),(60,110,170))[i%3],ry(5*sn(t*6+i)))
def gate(S,y=3.2,s_='FINISH',z=3.1,w=3.0):
    for q in(-1,1):S.limb((q*w/2,y,0),(q*w/2,y,z+.3),.15,(244,238,222))
    word(S,(0,y-.05,z),w+.2,.66,s_,CARR,(255,246,226))
def tape(S,y,z=1.35,br=0,w=3.0,t=0):
    if br<=0:S.box((w,.03,.09),(0,y,z),(250,246,236));return
    for q in(-1,1):
        P=[(q*(w/2-(w/2-.35)*k),y-.55*br*k-.1*k,z-.10*k*br+.10*sn(t*16+5*k)*k) for k in(0,.25,.5,.75,1)];[S.limb(a,b,.05,(250,246,236)) for a,b in zip(P,P[1:])]
def poison(S,p,s=1.,R=None,tilt=0):
    R=(I3 if R is None else R)@ry(tilt);p=A(p,float);q=lambda v:p+R@(A(v,float)*s);c=(70,120,80);S.box((.30*s,.24*s,.42*s),q((0,0,.21)),c,R);S.box((.12*s,.12*s,.14*s),q((0,0,.48)),c,R);S.box((.14*s,.14*s,.08*s),q((0,0,.58)),(150,104,70),R);S.box((.28*s,.02*s,.30*s),q((0,-.125,.20)),CREAM,R,front=img('psn',.28,.30,CREAM,lambda im,d:(skull(im,d,.5,.36,.25),txt(im,'RATS',.5,.86,int(im.width*.26),(190,46,42))),7,1100),jit=0)
def egg(S,p,s=1.,c=(250,240,222)):S.box((.16*s,.15*s,.10*s),A(p,float)+A([0,0,-.03*s]),c,top=1.);S.box((.15*s,.14*s,.12*s),A(p,float)+A([0,0,.06*s]),c,top=.45)
def apple(S,p,s=1.,bite=0,worm=0):
    p=A(p,float);S.box((.20*s,.19*s,.18*s),p,(176,70,54),top=1.12);S.box((.025*s,.025*s,.09*s),p+A([0,0,.13*s]),(90,64,44),ry(12));S.box((.09*s,.03*s,.05*s),p+A([.05*s,0,.14*s]),(110,150,80),ry(-20));S.box((.05*s,.02*s,.05*s),p+A([-.05*s,-.10*s,.02*s]),(96,60,40))
    if bite:S.box((.09*s,.05*s,.10*s),p+A([.06*s,-.085*s,.02*s]),(244,226,180),rz(20))
    if worm:[S.box((.045*s,.045*s,.05*s),p+A([-.04*s,-.12*s-.02*s*i,.05*s+.035*s*i]),(150,190,90)) for i in range(3)]
