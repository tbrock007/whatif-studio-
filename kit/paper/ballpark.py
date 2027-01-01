"""ballpark.py : a 1974 night game. two ball clubs with no logos, an umpire, very drunk fans, paper cups, a beer truck"""
import outback as _O                                                    # first : it resets the shirt painter
from berlin import *
import people as _P
GRS=(74,134,78);DRT=(176,116,72);NSK=(30,38,78);SEAT=(196,150,72);CUPW=(250,244,232);CUPR=(206,58,50)
_pl=lambda c,pc,**k:dict(dict(sk=(242,198,168),B=(.64,.40,.82),H=(.48,.43,.56),c=c,pc=pc,hip=.84,hair=(70,48,38),eye=.13,brow=((58,40,32),18),ey=.45,nose='wedge'),**k)
CR=(246,240,224);BL=(74,112,176)
SPEC.update({
 'hm1':_pl(CR,CR,hair=(60,40,34),tache=(66,44,36)),'hm2':_pl(CR,CR,sk=(150,104,78),hair=(36,26,26),brow=((30,22,22),18)),'hm3':_pl(CR,CR,hair=(190,140,76),brow=((160,116,60),15),nose='line',cheek=1),
 'aw1':_pl(BL,(214,218,226),hair=(96,64,44)),'aw2':_pl(BL,(214,218,226),sk=(166,116,86),hair=(34,26,26),tache=(34,26,26),brow=((30,22,22),18)),'aw3':_pl(BL,(214,218,226),hair=(206,150,80),brow=((170,120,60),15),cheek=1),
 'skp':_pl(BL,(214,218,226),B=(.72,.46,.80),hair=(110,96,90),brow=((90,76,70),24),bags=1,tache=(110,96,90)),
 'ump':_pl((40,42,54),(96,98,108),B=(.82,.50,.84),H=(.54,.48,.56),hair=(120,112,108),brow=((96,88,84),24),bags=1,ey=.45),
 'hip':dict(sk=(244,206,178),B=(.54,.35,.78),H=(.46,.42,.56),c=(226,120,70),pc=(90,110,160),hip=.86,hair=(120,80,50),bob=1,eye=.13,brow=((100,66,42),14),ey=.44,nose='line',tache=(120,80,50),band=1),
 'shl':dict(sk=(238,190,158),B=(.70,.44,.80),H=(.50,.45,.55),c=(238,190,158),pc=(86,106,150),hip=.80,hair=(60,42,36),eye=.13,brow=((50,36,30),20),ey=.45,nose='wedge',tache=(60,42,36),cheek=1),
 'afr':dict(sk=(150,104,76),B=(.58,.37,.80),H=(.46,.42,.55),c=(240,190,70),pc=(120,70,60),hip=.86,hair=(38,28,28),afro=1,eye=.13,brow=((32,24,24),16),ey=.45,nose='line'),
 'kid':dict(sk=(246,206,178),B=(.44,.30,.54),H=(.46,.42,.52),c=(206,58,50),pc=(86,106,150),hip=.56,hair=(196,146,80),eye=.14,brow=((160,116,60),13),ey=.46,nose='line',cheek=1),
 'gal':dict(sk=(246,206,178),B=(.52,.34,.72),H=(.46,.42,.55),c=(236,150,190),pc=(250,244,232),hip=.84,hair=(226,180,96),bob=1,eye=.14,brow=((186,140,70),12),ey=.44,nose='line',lips=(206,46,60),lash=1,cheek=1),
 'ven':dict(sk=(244,200,168),B=(.58,.37,.78),H=(.48,.43,.55),c=(250,246,236),pc=(60,60,74),hip=.82,hair=(150,90,50),eye=.14,brow=((120,70,40),15),ey=.45,nose='wedge',cheek=1)})
HOME=('hm1','hm2','hm3');AWAY=('aw1','aw2','aw3');BK=HOME+AWAY+('skp','ump','hip','shl','stk','afr','kid','gal','ven');FANS=('hip','shl','afr','mul','gal','tee','dad','win');_t5=_P.ttex
def tt5(who,w,h,v,holes=0):
    if who not in BK:return _t5(who,w,h,v,holes)
    s=SPEC[who]
    def mk():
        im=paint(w,h,s['c']);W,H=im.size;d=ImageDraw.Draw(im);wt=(250,246,236)
        Q=lambda P,f,lw=8:(d.polygon([(x*W,y*H) for x,y in P],fill=f),d.line([(x*W,y*H) for x,y in P+[P[0]]],fill=INK,width=lw,joint='curve'));dot=lambda x,y,r=11,f=wt:d.ellipse([x*W-r,y*H-r,x*W+r,y*H+r],fill=f,outline=INK,width=6)
        if who in HOME+AWAY+('skp',):
            hm=who in HOME;k=(206,58,50) if hm else wt;Q([(.34,0),(.66,0),(.5,.20)],(40,52,96) if hm else (206,58,50));wob(d,(.5*W,.20*H),(.5*W,H),6);txt(im,'HOME' if hm else 'AWAY',.5,.42,int(W*.25),k);[dot(.5,y,9) for y in(.62,.80)];txt(im,dict(hm1='11',hm2='6',hm3='24',aw1='25',aw2='3',aw3='14',skp='1')[who],.76,.68,int(W*.17),k);Q([(0,.91),(1,.91),(1,1),(0,1)],(30,34,54),6)
        elif who=='ump':Q([(.34,0),(.66,0),(.5,.42)],wt);Q([(.46,.03),(.54,.03),(.57,.34),(.5,.41),(.43,.34)],(24,24,30));wob(d,(.5*W,.42*H),(.5*W,H),7);Q([(.16,.30),(.34,.30),(.34,.44),(.16,.44)],dk_(s['c'],1.3),6);txt(im,'UMP',.25,.37,int(W*.08),wt)
        elif who=='hip':
            for i,c in enumerate(((250,206,90),(226,70,90),(120,190,230),(140,200,110),(226,120,70))):r=.52-.10*i;d.ellipse([(.5-r)*W,.5*H-r*W,(.5+r)*W,.5*H+r*W],fill=c,outline=INK,width=6)
            dot(.5,.5,14)
        elif who in('shl','stk'):d.arc([.16*W,.10*H,.48*W,.38*H],20,160,fill=dk_(s['c'],.75),width=9);d.arc([.52*W,.10*H,.84*W,.38*H],20,160,fill=dk_(s['c'],.75),width=9);d.arc([.24*W,.44*H,.76*W,.92*H],30,150,fill=dk_(s['c'],.75),width=8);d.ellipse([.48*W,.78*H,.52*W,.82*H],fill=INK);[d.line([(x*W,y*H),((x+.04)*W,(y+.05)*H)],fill=(90,64,50),width=6) for x in(.42,.48,.54) for y in(.24,.34)]
        elif who=='afr':Q([(.26,0),(.5,.34),(.74,0),(.90,.12),(.5,.56),(.10,.12)],dk_(s['c'],1.12));Q([(.38,0),(.62,0),(.5,.28)],s['sk']);[dot(.5,y,9) for y in(.66,.84)]
        elif who=='kid':txt(im,'7',.5,.48,int(W*.5),wt);Q([(.36,0),(.64,0),(.5,.10)],s['sk'])
        elif who=='gal':Q([(.30,0),(.70,0),(.5,.16)],s['sk']);[dot(x,y,15) for x,y in((.25,.4),(.5,.55),(.75,.4),(.3,.78),(.7,.78))]
        elif who=='ven':[Q([(x,0),(x+.11,0),(x+.11,1),(x,1)],(206,58,50),5) for x in(.05,.28,.61,.84)];Q([(.40,0),(.5,.10),(.60,0),(.60,.12),(.5,.08),(.40,.12)],(40,40,52),6)
        return im
    return tex(('HT',who,v,holes),mk)
_P.ttex=tt5;_b5=bloke
def bloke(S,who,pos,yaw=0,hat=None,**k):
    hh=hat if hat is not None else 'ball' if who in HOME+AWAY+('skp','ump','kid') else 'pap' if who=='ven' else None
    r=_b5(S,who,pos,yaw,hat='' if hh in('ball','pap','foam','none') else hh,**k);s=SPEC[who];H=s['H'];z=H[2]/2;h,HR=r['h'],r['HR'];n=who+'.hat'
    if hh=='ball':
        c=(40,52,96) if who in HOME else (206,58,50) if who in AWAY+('skp','kid') else (28,28,36);S.box((H[0]+.09,H[1]+.09,.22),h((0,.01,z+.09)),c,HR,name=n,top=.82);S.box((.44,.28,.045),h((0,-H[1]/2-.14,z+.0)),dk_(c,.82) if who not in HOME else (206,58,50),HR@rx(12),name=n)
    elif hh=='pap':S.box((H[0]+.06,.26,.16),h((0,0,z+.10)),(250,246,236),HR,top=.6,name=n)
    if s.get('afro'):S.box((H[0]+.26,H[1]+.18,.34),h((0,.03,z+.10)),s['hair'],HR,top=.78,name=n);[S.box((.16,.40,.40),h((q*(H[0]/2+.06),.05,.06)),s['hair'],HR,name=n) for q in(-1,1)]
    if s.get('band') and not hh:S.box((H[0]+.10,H[1]+.10,.07),h((0,.0,z-.09)),(206,58,50),HR,name=n)
    return r
def bcup(S,p,s=1.,fill=1,R=None,lab=1):
    """the paper cup. p is the middle of its foot"""
    R=I3 if R is None else R;p=A(p,float);q=lambda v:p+R@(A(v,float)*s);f_=img('bcup',.29,.40,CUPW,lambda im,d:(d.rectangle([0,.30*im.height,im.width,.72*im.height],fill=CUPR,outline=INK,width=7),txt(im,'BEER',.5,.51,int(im.width*.34),CUPW)),7,700) if lab else None;S.box((.24*s,.24*s,.40*s),q((0,0,.20)),CUPW,R,top=1.22,front=f_,back=f_)
    if fill:S.box((.27*s,.27*s,.07*s),q((0,0,.43)),(255,252,244),R);S.box((.15*s,.15*s,.07*s),q((-.03,0,.48)),(255,252,244),R)
def splash(S,p,a,s=1.,n=9,c=(240,190,80)):
    """a: seconds since the slam"""
    if 0<=a<.42:
        for i in range(n):w=i/n*6.28;v=a*2.4;S.box((.06*s,.04*s,.06*s),(p[0]+cs(w)*(.12+v*.45)*s,p[1]-.05+sn(w)*.10*s,p[2]+(.42+v*(1.0+.4*rnd(i))-3.4*a*a*1.6)*s),c if i%3 else (255,252,244),ry(i*40),flag=2)
def slam(S,p,a,s=1.,lab=1):
    """a cup coming down : a<0 is still in the air (seconds), lands at a=0 with a bounce"""
    if a<-.10:return
    z=max(0,-a)*9*s;k=.05*math.exp(-max(0,a)*14)*abs(sn(a*45)) if a>=0 else 0;bcup(S,(p[0],p[1],p[2]+z+k),s,1,None,lab);splash(S,p,a,s)
def bat(S,h,u,s=1.,c=(206,152,92)):h=A(h,float);u=A(u,float);u/=np.linalg.norm(u);S.limb(h-u*.10*s,h+u*.36*s,.055*s,c);S.limb(h+u*.32*s,h+u*.92*s,.105*s,c);S.box((.09*s,.09*s,.05*s),h-u*.11*s,dk_(c,.85))
def base(S,p,s=1.,R=None):S.box((.56*s,.56*s,.12*s),p,(252,248,238),R,lw=9)
def foldchair(S,p,R=None,s=1.,c=(150,156,166)):
    R=I3 if R is None else R;p=A(p,float);q=lambda v:p+R@(A(v,float)*s);S.box((.52*s,.06*s,.34*s),q((0,.16,.62)),c,R);S.box((.52*s,.40*s,.06*s),q((0,-.06,.30)),c,R);[(S.limb(q((x,.20,.80)),q((x,-.26,-.10)),.045*s,dk_(c,.7)),S.limb(q((x,-.20,.30)),q((x,.22,-.10)),.045*s,dk_(c,.7))) for x in(-.25,.25)]
def _seats(im,k,full):
    d=ImageDraw.Draw(im);W,H=im.size;r=random.Random(k);C=((206,58,50),(70,110,170),(250,206,90),(120,170,110),(240,150,90),(236,150,190),(250,246,236),(90,70,110));N=max(6,int(W/46));M=max(3,int(H/58))
    for j in range(M):
        y=(j+.55)/M*H;d.rectangle([0,y+18,W,y+30],fill=(120,84,48))
        for i in range(N):
            x=(i+.5+.5*(j%2)+r.uniform(-.1,.1))*W/N;yy=y+r.uniform(-4,4)
            if r.random()>full:d.rectangle([x-13,y-6,x+13,y+20],fill=SEAT,outline=INK,width=4);continue
            d.rounded_rectangle([x-17,yy+2,x+17,yy+30],6,fill=C[r.randrange(8)],outline=INK,width=4);d.rounded_rectangle([x-12,yy-20,x+12,yy+4],5,fill=((244,206,178),(232,184,150),(160,112,84))[r.randrange(3)],outline=INK,width=4);d.rectangle([x-12,yy-22,x+12,yy-14],fill=((60,42,36),(196,150,84),(120,80,50))[r.randrange(3)])
def park(S,t=0,full=1.,y=9,d=1.,jump=0,lights=1,dirt=1,low=0,sb=None):
    """the field at night, stands across the back. sb: (away, home) on the scoreboard"""
    k=lambda c:dk_(c,d);bg(S,k(NSK),20);S.box((70,.1,24),(0,20.02,30.9),k(NSK),ink=False,jit=0,flag=1);S.box((46,40,.1),(0,10,-.05),k(GRS),ink=False,jit=0);[S.box((2.0,40,.02),(-9+4*i,10,.01),k(dk_(GRS,1.10)),ink=False,jit=0) for i in range(6)]
    if dirt:S.box((7.5,3.0,.02),(0,1.2,.02),k(DRT),ink=False,jit=0)
    S.box((26,.3,1.1),(0,y-.5,.55),k((60,92,74)));S.box((26,.34,.12),(0,y-.5,1.12),k((250,206,90)))
    for j in range(3):
        for i in range(6):b=.10*abs(sn(t*7+i*1.3+j))*jump;S.box((4.2,.2,1.55),(-10.5+4.2*i,y+.3+1.3*j,1.7+1.45*j+b),k((110,80,56)),rx(-12),front=img(('seat',i%3,j%2,full,round(d,2)),4.2,1.55,k((110,80,56)),lambda im,d_,i=i,j=j:_seats(im,i%3*7+j%2,full),6,240),jit=0,flag=1 if d>.7 else 0)
    S.box((27,.3,.5),(0,y+4.3,5.9),k((70,80,104)))
    if lights:
        for x in(-5.4,5.4):S.limb((x,y+4,4),(x,y+4,9.4),.2,k((90,96,112)));S.box((2.5,.2,1.5),(x,y+3.9,9.9),k((70,76,92)));[S.box((.34,.06,.34),(x-.95+.475*a,y+3.76,9.5+.42*b),(255,250,214),flag=1) for a in range(5) for b in range(3)]
    if sb:
        S.box((5.2,.3,2.2),(0,y+3.8,7.5),(36,62,52));[txtcard(S,(-.95,y+3.6,7.5+q*.48),2.9,.7,s_,(36,62,52),(250,246,236)) for s_,q in(('VISITOR',1),('HOME',-1))];[txtcard(S,(1.75,y+3.58,7.5+q*.48),1.0,.84,str(v),(24,40,36),(250,206,90)) for v,q in((sb[0],1),(sb[1],-1))]
def txtcard(S,p,w,h,s,c,f=INK,R=None,z=None,flag=1,lw=8):card(S,p,w,h,('tc',s,c,f,w),c,lambda im,d:txt(im,s,.5,.52,z or int(min(im.height*.78,im.width*1.75/max(2,len(s)))),f),R=R,flag=flag,lw=lw)
def rail(S,y=-.5,z=1.02,c=(176,120,74),w=6):S.box((w,.55,.10),(0,y,z),c);S.box((w,.12,.95),(0,y-.20,z-.52),dk_(c,.8));[S.box((.05,.13,.90),(-w/2+.45*i,y-.21,z-.52),dk_(c,.66),ink=False) for i in range(int(w/.45)+1)]
def beersign(S,p,s=1.,R=None,cross=0,flag=1):
    def f(im,d):
        W,H=im.size;txt(im,'BEER',.5,.24,int(W*.34),(250,246,236));d.ellipse([.20*W,.40*H,.80*W,.94*H],fill=YEL,outline=INK,width=12);txt(im,'10c',.5,.67,int(W*.30),(190,46,42))
    card(S,p,1.25*s,1.35*s,('bsign',),CUPR,f,R=R,flag=flag,lw=12)
def beertruck(S,p,s=1.,t=0):
    x,y,z=p;q=lambda a,b,c:(x+a*s,y+b*s,z+c*s);S.box((3.6*s,1.5*s,1.9*s),q(.3,0,1.55),(240,232,212),front=img('btrk',3.6,1.9,(240,232,212),lambda im,d:(d.rectangle([0,.62*im.height,im.width,.78*im.height],fill=CUPR,outline=INK,width=8),txt(im,'COLD BEER',.5,.34,int(im.width*.18),CUPR)),9,360),jit=0);S.box((1.1*s,1.4*s,1.3*s),q(-2.05,0,1.15),CUPR);S.box((.7*s,1.42*s,.5*s),q(-2.15,0,1.45),(170,200,214))
    for a in(-1.9,1.2):[S.box((.72*s,.2*s,.42*s),q(a,-.72,.36),(36,34,42),ry(k*60)) for k in range(3)];S.box((.24*s,.24*s,.24*s),q(a,-.76,.36),(206,210,216))
    for i in range(3):S.box((.10*s,.22*s,.12*s),q(-.5+.7*i,-.82,1.0),(200,206,214));S.limb(q(-.5+.7*i,-.92,1.0),q(-.5+.7*i,-.92,.82),.05*s,(200,206,214))
def fans(S,t,L,cheer=1,run=0,hp=.10,cup_=1,**k):
    """(who,x,y[,yaw]) each. run: sprinting at the camera"""
    for i,q in enumerate(L):
        w,x,y=q[:3];yaw=q[3] if len(q)>3 else -x*7;up=1.95+.14*sn(t*14.1+i*1.3);e='happy' if (i+int(t*4.5))%3==0 else 'wide' if i%2 else 'open'
        r=bloke(S,w,(x,y,0 if run else hp*abs(sn(math.pi*t*2.25+i*.9))),yaw,eyes=e,gaze=(0,0),brow='up' if not run else 'angry',mouth='yell' if (i+int(t*6))%2 else 'grin',hr=(.44,-.26,up),hl=(-.44,-.24,up-.1) if (i%2 or run) else None,walk=(t*2.25+i*.37) if run else None,amp=34)
        if cup_ and i%3!=1:bcup(S,r['R'][0]+A([0,-.06,.02]),.62,1,ry(14*sn(t*9+i)))
def puff(*a,**k):_O.dust(*a,**k)
