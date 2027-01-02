"""sky.py : 1943 in the air. a shot up B-17, a Bf 109 with its pilot in it, clouds that stream past, fields and sea far below, flak, tracers, flight helmets. planes are real size next to people, nose points to -y, x is the wings"""
import outback as _O
from berlin import *
from sea import ocean
import people as _P
SKB=(150,196,222);SKG=(168,182,196);SKD=(250,178,120);OLV=(112,116,78);OLL=(168,176,170);GRG=(118,134,134);GRL=(176,190,190);YEL=(238,190,62);WT=(250,248,238);DK=(44,42,50);CREAM=(244,234,206);GLD=(232,190,80)
_a=lambda c,**k:dict(dict(sk=(242,202,170),B=(.64,.40,.80),H=(.48,.43,.56),c=c,pc=dk_(c,.8),hip=.82,hair=(110,74,46),eye=.125,brow=((84,56,38),17),ey=.44,nose='line'),**k)
SPEC.update({'chr':_a((126,84,54),cheek=1,hair=(150,98,56),brow=((120,78,44),15),helm=(120,78,50),vest=YEL),'fra':_a((52,50,58),nose='wedge',hair=(60,46,40),brow=((54,40,34),21),helm=(74,54,44),scarf2=WT),
 'cw1':_a((120,96,66),nose='wedge',helm=(110,76,50),vest=YEL),'cw2':_a((106,92,70),sk=(226,182,148),hair=(50,38,34),brow=((44,34,30),18),helm=(96,68,48),vest=YEL),'cw3':_a((130,100,70),hair=(196,150,84),brow=((160,118,62),14),cheek=1,helm=(124,86,56),vest=YEL),
 'rod':_a((180,160,116),nose='wedge',hair=(70,56,46),brow=((56,44,38),26),offc=(190,170,124)),'fl1':_a((110,124,112),nose='wedge',tin2=(96,106,98)),'fl2':_a((104,118,110),hair=(190,140,80),brow=((150,106,58),15),tin2=(96,106,98)),
 'chO':_a((92,130,164),hair=(236,234,228),brow=((206,202,196),16),glass=1,bald=1,cheek=1),'frO':_a((150,70,64),nose='wedge',hair=(240,238,232),brow=((214,210,204),22),cheek=1,pc=(90,84,80)),'bro':_a((120,134,150),hair=(120,84,54),brow=((96,66,44),15),cheek=1)})
def air(S,who,pos,yaw=0,gog=1,bare=0,**k):
    """man() in a flight helmet with goggles on the forehead, an officer cap or a steel helmet. bare : no hat"""
    k.setdefault('legs',False);r=man(S,who,pos,yaw,**k);s=SPEC[who];H=s['H'];z=H[2]/2;h,HR,T,TR=r['h'],r['HR'],r['T'],r['TR'];n=who+'.hat';zt=s['hip']+s['B'][2]
    if s.get('helm') and not bare:
        c=s['helm'];S.box((H[0]+.10,H[1]+.08,.24),h((0,.03,z-.03)),c,HR,name=n,top=.84);S.box((H[0]+.06,.16,.50),h((0,H[1]/2-.02,-.02)),c,HR,name=n);[S.box((.10,.30,.40),h((q*(H[0]/2+.03),.03,-.04)),c,HR,name=n) for q in(-1,1)];[S.box((.08,.17,.17),h((q*(H[0]/2+.09),.01,-.02)),dk_(c,.62),HR,name=n) for q in(-1,1)];S.box((.07,.04,.20),h((-H[0]/2-.0,-H[1]/2+.02,-.20)),dk_(c,.8),HR,name=n)
        if gog:S.box((H[0]+.12,.05,.07),h((0,-H[1]/2-.03,z-.03)),DK,HR,name=n);[S.box((.20,.07,.15),h((q*.12,-H[1]/2-.07,z-.02)),(60,58,64),HR,name=n) for q in(-1,1)];[S.box((.15,.02,.10),h((q*.12,-H[1]/2-.11,z-.02)),(170,214,226),HR,name=n) for q in(-1,1)]
    if s.get('offc') and not bare:c=s['offc'];S.box((H[0]+.06,H[1]+.06,.12),h((0,.01,z+.04)),dk_(c,.8),HR,name=n);S.box((H[0]+.22,H[1]+.20,.12),h((0,.02,z+.16)),c,HR@rx(-6),name=n,top=.9);S.box((.42,.20,.04),h((0,-H[1]/2-.11,z-.02)),DK,HR@rx(14),name=n)
    if s.get('tin2') and not bare:c=s['tin2'];S.box((H[0]+.16,H[1]+.16,.24),h((0,.01,z+.06)),c,HR,name=n,top=.72);S.box((H[0]+.24,H[1]+.24,.06),h((0,.01,z-.06)),dk_(c,.9),HR,name=n)
    if s.get('vest'):[S.box((.17,.10,.50),T((q*.16,-s['B'][1]/2-.03,zt-.30)),s['vest'],TR,name=n+'v') for q in(-1,1)];S.box((.50,.12,.14),T((0,.02,zt+.02)),s['vest'],TR,name=n+'v')
    if s.get('scarf2'):S.box((.40,.34,.14),T((0,-.03,zt+.03)),s['scarf2'],TR,name=n+'s');S.box((.16,.06,.26),T((.07,-s['B'][1]/2-.03,zt-.13)),s['scarf2'],TR@ry(8),name=n+'s')
    return r
def _star(im,d):
    W,H=im.size;r=.46*min(W,H);X,Y=W/2,H/2;d.ellipse([X-r,Y-r,X+r,Y+r],fill=(44,62,112),outline=INK,width=8);P=[(X+r*.92*sn(a*.628)*(1 if a%2==0 else .40),Y-r*.92*cs(a*.628)*(1 if a%2==0 else .40)) for a in range(10)];d.polygon(P,fill=WT)
def _cross(im,d):
    W,H=im.size;X,Y=W/2,H/2;r=.46*min(W,H)
    for c,w in((WT,.40),(DK,.24)):d.rectangle([X-r,Y-r*w,X+r,Y+r*w],fill=c);d.rectangle([X-r*w,Y-r,X+r*w,Y+r],fill=c)
def prop(S,q,R,r,t,on=1,c=(60,58,62),blades=3,s=1.):
    S.box((.26*s,.30*s,.26*s),q,YEL if blades==2 else dk_(GLD,.8),R,top=.9)
    for i in range(blades):
        a=(t*1500 if on else 20)+i*360/blades;S.box((.15*s,.04*s,r),q+R@ry(a)@A([0,-.06*s,r/2]),c,R@ry(a),lw=5,ink=True)
    if on:[S.box((r*1.5,.01,r*1.5),q+R@A([0,-.08*s,0]),(226,232,236),R@ry(a+t*700),flag=2,ink=False) for a in()]
def puff(S,p,s,c=(70,66,74),t=0,k=0):[S.box((s*(.9-.2*i),s*(.7),s*(.8-.15*i)),A(p,float)+A([s*.35*rnd(k+i),.1*i,s*.3*rnd(k+9+i)]),dk_(c,1+.16*i),ry(45*rnd(k+i)+t*20)@rx(20*rnd(k+3)),flag=0,lw=6) for i in range(3)]
def smoke(S,p,t,n=9,L=7.,s=1.,c=(84,80,90),fire=1,d=(0,1,.12)):
    """streams to +y, the way a moving plane leaves it"""
    d=A(d,float)
    for i in range(n):v=(t*1.5+i/n)%1;z=s*(.22+1.0*v);S.box((z,z,z),A(p,float)+d*L*v+A([.3*v*rnd(i),0,.25*v*rnd(i+20)]),(255,150,50) if fire and v<.10 else dk_(c,1+.5*v),ry(50*i+t*90)@rx(30*i),flag=1 if fire and v<.10 else 0,lw=5)
def b17(S,p,s=2.1,R=None,t=0,hurt=1,pil='chr',pk=None,name=1,eng=(1,1,1,1),trail=1):
    """hurt 0 : fresh, 1 : shot to pieces. eng : outer left .. outer right as seen from the front (x from - to +)"""
    R=I3 if R is None else R;p=A(p,float);q=lambda *v:p+R@(A(v,float)*s);z=lambda *a:tuple(k*s for k in a);B=S.box
    def side(im,d):
        W,H=im.size
        r=random.Random(5);d.rectangle([0,.72*H,W,H],fill=dk_(OLL,.98));wob(d,(0,.72*H),(W,.72*H),5)
        [wob(d,(x*W,0),(x*W,H),3,dk_(OLV,.8)) for x in(.2,.4,.6,.8)];d.rectangle([.60*W,.24*H,.74*W,.52*H],fill=(50,54,66),outline=INK,width=8)
        if hurt:
            for i in range(26):X,Y=r.random()*W,r.random()*H;k=5+12*r.random();d.ellipse([X-k,Y-k,X+k,Y+k],fill=(28,24,30),outline=(190,186,170),width=3)
            for X,Y,k in((.34,.42,.16),(.86,.40,.13)):P=[((X+k*.55*cs(a)*(1+.35*sn(a*5)))*W,(Y+k*1.9*sn(a)*(1+.3*cs(a*3)))*H) for a in np.linspace(0,6.28,16)[:-1]];d.polygon(P,fill=(26,22,28));d.line(P+[P[0]],fill=(206,200,180),width=8)
    B(z(.95,4.6,.95),q(0,.1,0),OLV,R,top=.94);B(z(.72,1.5,.74),q(0,2.95,.06),OLV,R);B(z(.50,1.4,.54),q(0,4.2,.12),OLV,R);B(z(.90,.8,.86),q(0,-2.5,-.04),OLV,R)
    for e in(-1,1):
        B(z(4.6,.02,.90),q(e*.486,.1,0),OLV,R@rz(90*e),front=img(('b17s',hurt,e),4.6,.90,OLV,side,6),jit=0);B(z(.66,.02,.66),q(e*.50,1.75,.04),OLV,R@rz(90*e),front=img(('b17r'),.66,.66,OLV,_star,4),jit=0)
        if name:B(z(1.15,.02,.30),q(e*.50,-1.55,.0),OLV,R@rz(90*e),front=img('pub',1.15,.30,OLV,lambda im,d:txt(im,'YE OLDE PUB',.5,.5,int(im.width*.155),YEL),4,700),jit=0)
    if not hurt:B(z(.80,.62,.74),q(0,-3.15,-.05),(182,220,232),R,top=.9);[B(z(.04,.66,.76),q(x,-3.15,-.05),OLV,R) for x in(-.2,.2)];B(z(.84,.05,.05),q(0,-3.47,-.05),OLV,R)
    else:
        B(z(.80,.06,.76),q(0,-2.89,-.04),(26,22,28),R)
        for i in range(8):a=i*.785;B(z(.20,.30,.05),q(.38*cs(a),-3.0,-.04+.36*sn(a)),(OLV,(182,220,232))[i%2],R@ry(-math.degrees(a)+20*rnd(i))@rx(20*rnd(i+4)),top=.5)
    # the cockpit : a frame you can see the pilot through
    B(z(.84,.9,.30),q(0,-1.2,.58),OLV,R);B(z(.80,1.15,.07),q(0,-1.62,.98),OLV,R);[B(z(.06,.06,.50),q(x,-2.15,.74),OLV,R) for x in(-.39,0,.39)];[B(z(.06,.06,.50),q(x,-1.66,.74),OLV,R) for x in(-.39,.39)]
    if pil:
        k=dict(eyes='open',brow='worried',mouth='flat');k.update(pk or {});air(S,pil,q(.19,-1.72,.48)-R@A([0,0,1.50]),0,root=R,hl=None,hr=None,**k)
        if not pk or not pk.get('solo'):pass
    # wings
    for e in(-1,1):
        WR=R@ry(-e*4);B(z(4.6,1.45,.20),q(e*2.55,-.35,-.02),OLV,WR,topt=None);B(z(.9,1.1,.16),q(e*4.9,-.30,.17),OLV,WR);B(z(1.0,.9,.03),q(e*3.9,-.30,.23),OLV,WR,topt=img('b17t',1.0,.9,OLV,_star,4),jit=0) if e<0 else None
    for i,x in enumerate((-2.95,-1.55,1.55,2.95)):
        y=-1.25;zc=.04+.07*(abs(x)-1);B(z(.52,1.2,.52),q(x,y,zc),OLV,R);B(z(.56,.18,.56),q(x,y-.62,zc),(74,72,78),R);prop(S,q(x,y-.78,zc),R,.80*s,t,eng[i],s=s*.7)
        if hurt and not eng[i] and trail:smoke(S,q(x,y+.3,zc+.2),t,8,3.6*s,.34*s,d=R@A([0,1,.10]))
    # tail
    if hurt:B(z(1.7,.85,.10),q(-.95,4.35,.18),OLV,R);B(z(.5,.6,.10),q(.42,4.25,.18),OLV,R@rz(18),top=.7)
    else:B(z(3.4,.85,.10),q(0,4.35,.18),OLV,R)
    B(z(.12,1.5,1.0),q(0,3.95,.80),OLV,R,top=.8);B(z(.12,.95,.75),q(0,4.15,1.55),OLV,R@rx(0 if not hurt else 8),top=.6);B(z(.10,.5,1.1 if not hurt else .5),q(0,4.9,1.15 if not hurt else .75),dk_(OLV,.9),R)
    if hurt:[B(z(.10,.20,.28),q(0,4.55+.1*i,1.25+.22*i),dk_(OLV,.8),R@rx(30*rnd(i)),top=.2) for i in range(3)]
    B(z(.52,.52,.24),q(0,-.45,.60),(182,220,232),R,top=.7);[B(z(.05,.7,.05),q(x,-.95,.64),DK,R) for x in(-.08,.08)]
    return q
def b109(S,p,s=1.9,R=None,t=0,pk=None,guns=0,pil=True,kills=0,noprop=0):
    """Franz sits in it. guns 1 : firing. noprop : for close ups, or the blades cross his face. returns the pilot pose and q()"""
    R=I3 if R is None else R;p=A(p,float);q=lambda *v:p+R@(A(v,float)*s);z=lambda *a:tuple(k*s for k in a);B=S.box
    B(z(.56,1.5,.62),q(0,-1.15,-.02),GRG,R,top=.8);B(z(.50,.5,.54),q(0,-1.95,-.04),YEL,R,top=.84);B(z(.56,1.15,.50),q(0,.10,-.10),GRG,R);B(z(.46,1.3,.62),q(0,1.25,.02),GRG,R,top=.8);B(z(.30,1.2,.42),q(0,2.35,.06),GRG,R)
    if not noprop:prop(S,q(0,-2.25,-.04),R,.86*s,t,1,c=(54,62,58),s=s*.8)
    B(z(.20,.24,.20),q(0,-2.42,-.04),WT,R,top=.6)
    for e in(-1,1):
        WR=R@ry(-e*7);B(z(2.35,.95,.10),q(e*1.42,-.45,-.16),GRG,WR);B(z(.5,.7,.08),q(e*2.75,-.40,.0),GRG,WR);B(z(.74,.74,.02),q(e*1.95,-.45,-.035),GRG,WR,topt=img('xw',.74,.74,GRG,_cross,4),jit=0);B(z(.46,.02,.46),q(e*.235,1.15,.05),GRG,R@rz(90*e),front=img('xs',.46,.46,GRG,_cross,4),jit=0);B(z(.05,.5,.05),q(e*.9,-1.05,-.12),DK,R)
        if guns:[B(z(.16,.16,.16),q(e*x,-1.5,-.05),(255,214,90),R@ry(45),flag=1) for x in(.14,.9)]
        B(z(.34,.02,.20),q(e*.285,-1.15,.0),GRG,R@rz(90*e),front=img('exh',.34,.20,GRG,lambda im,d:[d.rectangle([(.1+.22*i)*im.width,.3*im.height,(.22+.22*i)*im.width,.7*im.height],fill=DK) for i in range(4)],4),jit=0)
    B(z(1.6,.5,.07),q(0,2.75,.28),GRG,R);B(z(.08,.75,.85),q(0,2.75,.55),YEL,R,top=.66)
    if kills:B(z(.50,.02,.24),q(.05,2.72,.62),YEL,R@rz(90),front=img('kl',.5,.24,YEL,lambda im,d:txt(im,'II',.5,.5,int(im.height*.7)),4),jit=0)
    r=None
    if pil:k=dict(eyes='half',brow='flat',mouth='flat');k.update(pk or {});r=air(S,'fra',q(0,.12,.10)-R@A([0,0,1.34]),0,root=R,**k)
    f=GRG;[B(z(.035,.035,.50),q(x,-.33,.35),f,R@rx(-24)) for x in(-.25,.25)];[B(z(.035,.035,.46),q(x,y,.37),f,R) for x in(-.25,.25) for y in(-.22,.55)];[B(z(.035,.80,.035),q(x,.16,.60),f,R) for x in(-.25,.25)];[B(z(.53,.035,.035),q(0,y,.60),f,R) for y in(-.22,.55)];B(z(.50,.40,.44),q(0,.78,.32),GRG,R,top=.55)
    return q,r
CL=[(0,0,0,1.),(.9,.1,-.10,.72),(-.85,.1,-.12,.76),(.3,0,.30,.6)]
def cloud(S,p,s=1.,c=(250,250,246),k=0):[S.box((1.5*s*w,.6*s*w,.62*s*w),A(p,float)+A([x*s,y*s,z*s]),dk_(c,1-.03*i),ry(5*rnd(k+i)),lw=7) for i,(x,y,z,w) in enumerate(CL)]
def clouds(S,t,n=9,x=14,y0=4,y1=34,z0=-8,z1=7,sp=6,c=(250,250,246),s=1.8,seed=0,gap=3.2):
    for i in range(n):
        r=random.Random(i*31+seed);X=(-1 if i%2 else 1)*(gap+(x-gap)*r.random());y=y0+((r.random()*(y1-y0)+sp*t)%(y1-y0));cloud(S,(X,y,z0+(z1-z0)*r.random()),s*(.6+.8*r.random()),c,i)
def fields(S,t,z=-26,sp=7,c=((150,166,104),(176,170,110),(128,150,98),(196,184,130)),w=7,n=(9,11),x0=-30,y0=-6,snow=0):
    """patchwork land that slides to +y"""
    o=(sp*t)%(w*4)
    for j in range(n[1]):
        for i in range(n[0]):S.box((w*.99,w*.99,.3),(x0+i*w,y0+j*w+o-w*4,z),c[(i*3+j*5)%4],lw=5,jit=.0)
def flak(S,t,L):
    for i,(x,y,z,a,s) in enumerate(L):
        v=t-a
        if v<0:continue
        if v<.10:[S.box((s*.55,)*3,(x+.3*s*rnd(j+i),y,z+.3*s*rnd(j+i+9)),((255,196,80),(255,236,180))[j%2],ry(45+30*j)@rx(30*j),flag=1,lw=5) for j in range(4)]
        else:puff(S,(x,y+1.2*v,z),s*(.7+.5*min(1,v*2)),(66,62,70),v,i*7)
def tracer(S,a,b,t,n=4,sp=3.,c=(255,222,110)):
    a,b=A(a,float),A(b,float)
    for i in range(n):v=(t*sp+i/n)%1;m=a+(b-a)*v;S.limb(m,m+(b-a)/np.linalg.norm(b-a)*.9,.07,c,flag=1)
def medal(S,p,s=1.,R=None):
    """a plain black cross on a ribbon. no symbol on it"""
    R=I3 if R is None else R;p=A(p,float);q=lambda *v:p+R@(A(v,float)*s)
    def f(im,d):
        W,H=im.size;d.rectangle([0,0,W,H],fill=(255,206,60))
        for k,c in((.48,(222,226,232)),(.40,(40,38,46))):
            for a in(0,90,180,270):
                P=[(.10,.06),(.34*k/.48,k),(-.34*k/.48,k),(-.10,.06)];a_=math.radians(a);d.polygon([((.5+x*cs(a_)-y*sn(a_))*W,(.5+x*sn(a_)+y*cs(a_))*H) for x,y in P],fill=c)
    for a in(0,90,180,270):
        for k,c,y in((1.,(222,226,232),0),(.80,(40,38,46),-.035)):S.box((.46*s*k,.07*s,.40*s*k),q(0,y,0)+R@ry(a)@A([0,0,.24*s]),c,R@ry(a+180),top=.42)
    S.box((.16*s,.10*s,.16*s),q(0,-.02,0),(40,38,46),R);S.box((.13*s,.03*s,.95*s),q(0,.02,.95),(190,52,50),R);[S.box((.035*s,.035*s,.95*s),q(x,.015,.95),c,R) for x,c in((-.05,DK),(.05,WT))]
def chute(S,p,t,s=1.,c=(246,242,226),L=2.6,hang=None):
    """canopy of paper gores over p. hang : x half width of the ropes at the bottom"""
    p=A(p,float)
    for i in range(7):a=(i-3)*.40;S.box((.95*s,1.5*s,.16*s),p+A([2.3*s*sn(a),0,2.3*s*cs(a)-1.1*s]),c if i%2==0 else dk_(c,.90),ry(math.degrees(a)),top=.9)
    for i in range(8):a=(i-3.5)*.40;S.limb(p+A([2.3*s*sn(a),-.6*s,2.3*s*cs(a)-1.15*s]),p+A([(hang or .2)*(i-3.5)/3.5,-.1,-L*s]),.045*s,(206,200,184))
def hull(S,t=0,holes=1,sky=SKG):
    """inside the bomber, looking to the back. ribs, daylight through the holes"""
    bg(S,(56,60,56),9);r=random.Random(4)
    S.box((3.9,9,.10),(0,2,-.05),(112,104,84),ink=False,jit=0)
    for e in(-1,1):S.box((.10,9,3.2),(e*1.95,2,1.6),(118,124,96),jit=0);S.box((.9,9,.10),(e*1.60,2,3.05),(112,118,92),ry(e*40),jit=0)
    S.box((2.8,9,.10),(0,2,3.3),(118,124,96),jit=0);S.box((3.9,.10,3.4),(0,6.4,1.6),(96,102,80))
    for j in range(6):
        y=-1.2+1.35*j;[S.box((.14,.16,3.1),(e*1.84,y,1.5),(150,156,120)) for e in(-1,1)];S.box((3.5,.16,.14),(0,y,3.16),(150,156,120));[S.box((.14,.16,.8),(e*1.55,y,2.95),(150,156,120),ry(-e*40)) for e in(-1,1)]
    if holes:
        S.box((1.3,.13,1.0),(-.95,6.33,2.35),sky,ry(14),flag=1);[S.box((.34,.16,.16),(-.95+.66*cs(a),6.26,2.35+.52*sn(a)),(190,196,170),ry(-math.degrees(a)+30),top=.4) for a in np.linspace(0,5.6,8)]
        for e,y,z,k in((-1,2.9,2.0,.95),(1,3.6,1.75,1.1),(1,1.4,2.3,.6),(-1,4.9,1.7,.7)):S.box((.13,k,k*.8),(e*1.89,y,z),sky,rx(20*rnd(k)),flag=1);[S.box((.16,.26,.12),(e*1.84,y+k*.5*cs(a),z+k*.42*sn(a)),(190,196,170),rx(math.degrees(a)+20),top=.4) for a in np.linspace(0,5.6,7)]
        for i in range(24):S.box((.06,.05+.06*r.random(),.03),(-1.7+3.4*r.random(),4-((t*3.4+4*r.random())%5),.4+2.5*r.random()),WT,ry(40*i),flag=2,lw=3)
def word(S,p,w,h,s,c=CREAM,f=INK,R=None,flag=1,lw=10):card(S,p,w,h,('wd',s,c,f,round(w/h,1)),c,lambda im,d:[txt(im,q,.5,(i+.5)/len(s.split('|')),int(min(im.height/len(s.split('|'))*.74,im.width*.9/max(1,max(len(x) for x in s.split('|')))*2.05)),f) for i,q in enumerate(s.split('|'))],R,flag,lw=lw)
