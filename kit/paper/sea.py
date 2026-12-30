"""sea.py : paper ocean, liners, lifeboats and things that go wrong at sea"""
from sets import *
SEA=[(34,84,140),(44,104,160),(28,70,122),(54,120,172)];NSEA=[(18,40,84),(24,52,100),(14,32,70),(30,62,112)]
def ocean(S,t,P=SEA,y0=-2.5,y1=16,z=0.,amp=.10,x0=-9,x1=9,step=1.3,sp=1.6,foam=1):
    j=0;y=y0
    while y<y1:
        n=int((x1-x0)/1.1)+1
        for i in range(n):
            x=x0+i*1.1+(.55 if j%2 else 0);w=amp*sn(x*.9+j*1.7+t*sp)+amp*.6*sn(x*1.7-j+t*sp*1.3);S.box((1.14,step*1.15,.5),(x,y,z-.25+w),P[(i*3+j)%4],ry(-amp*90*cs(x*.9+j*1.7+t*sp))@rx(9),lw=7)
            if foam and (i*7+j*3)%5==0:S.box((.42,.03,.05),(x,y-step*.5,z+.03+w),(226,240,250),ry(6*sn(t+i)),lw=4)
        y+=step;j+=1
KIND={'oly':dict(h=(38,36,46),d=(248,246,238),b=(170,52,46),f=(226,164,84),s=(232,190,80)),'tit':dict(h=(38,36,46),d=(248,246,238),b=(170,52,46),f=(226,164,84),s=(232,190,80)),'bri':dict(h=(246,246,242),d=(255,255,252),b=(170,52,46),f=(226,164,84),s=(60,150,96))}
def ship(S,p,s=1.,R=None,kind='oly',name='',lit=1,smoke=0,t=0,hole=0):
    """bow points to -x. origin at the waterline, amidships"""
    R=I3 if R is None else R;p=A(p,float);q=lambda v:p+R@(A(v,float)*s);K=KIND[kind];sz=lambda *a:tuple(k*s for k in a)
    def hull(im,d):
        W,H=im.size;d.rectangle([4,.80*H,W-4,H-4],fill=K['b']);d.rectangle([4,.07*H,W-4,.13*H],fill=K['s']);wob(d,(0,.80*H),(W,.80*H),5)
        for r_ in(.34,.54):
            for i in range(34):x=(i+.5)/34*W;d.ellipse([x-7,r_*H-7,x+7,r_*H+7],fill=(255,214,110) if lit else (120,130,150),outline=INK,width=3)
        if name:f=ImageFont.truetype(FONT,int(.20*H));w=d.textlength(name,font=f);d.rectangle([.045*W-8,.16*H,.045*W+w+8,.40*H],fill=K['h']);d.text((.045*W,.28*H),name,font=f,fill=(250,240,214) if kind!='bri' else INK,anchor='lm')
        if hole:P=[((.42+.055*cs(a)*(1+.3*sn(a*5)))*W,(.56+.30*sn(a)*(1+.25*cs(a*3)))*H) for a in np.linspace(0,6.28,18)[:-1]];d.polygon(P,fill=(16,12,20),outline=INK)
    def deck(im,d):
        W,H=im.size
        for i in range(26):x=(i+.3)/26*W;d.rectangle([x,.3*H,x+W/26*.5,.72*H],fill=(255,206,96) if lit else (90,110,140),outline=INK,width=4)
    k=(kind,name,lit,hole,round(s,2));S.box(sz(6,.9,1.15),q((0,0,.27)),K['h'],R,front=img(('hull',k),*sz(6,1.15),K['h'],hull,7,min(PX,1700/(6*s))),jit=.004)
    for x,e in((-3,1),(3,-1)):S.box(sz(.63,.63,1.15 if e>0 else 1.0),q((x,0,.27)),K['h'],R@rz(45),jit=.004);S.box(sz(.645,.645,.24),q((x,0,-.19)),K['b'],R@rz(45),jit=.004)
    for z,L,d_ in((.99,5.2,.76),(1.27,4.3,.66)):S.box(sz(L,d_,.28),q((.05,0,z)),K['d'],R,front=img(('dk',k,L),*sz(L,.28),K['d'],deck,6,min(PX,1700/(L*s))),jit=.004)
    FR=R@ry(7)
    for i in range(4):
        x=-1.5+i*1.0;S.box(sz(.34,.34,.95),q((x,0,1.85)),K['f'],FR,jit=.004);S.box(sz(.36,.36,.24),q((x+.055,0,2.40)),(34,30,38),FR,jit=.004)
        if smoke:
            for j in range(3):v=(t*.45+j/3+i*.13)%1;S.box(sz(.22+.4*v,.05,.22+.4*v),q((x+.1+1.1*v,.05*i,2.6+.9*v)),(150-20*j,146-20*j,160-20*j),ry(j*40+t*30+i*20),flag=2,lw=5)
    for x in(-2.5,2.45):S.box(sz(.05,.05,2.0),q((x,0,1.7)),(110,70,46),R)
def warship(S,p,s=1.,R=None):
    R=I3 if R is None else R;p=A(p,float);q=lambda v:p+R@(A(v,float)*s);sz=lambda *a:tuple(k*s for k in a);c=(132,142,152)
    S.box(sz(2.6,.6,.6),q((0,0,.15)),c,R);S.box(sz(.42,.42,.6),q((-1.3,0,.15)),c,R@rz(45));S.box(sz(1.1,.45,.35),q((.1,0,.6)),dk_(c,1.12),R);[S.box(sz(.2,.2,.6),q((x,0,1.0)),dk_(c,.8),R) for x in(-.05,.4)];[S.box(sz(.3,.3,.22),q((x,0,.55)),dk_(c,.7),R) for x in(-.8,1.0)];S.box(sz(.7,.07,.07),q((-1.2,0,.6)),(50,54,62),R@ry(8))
def boat(S,p,R=None,L=2.6,num=None,w=1.0,col=(248,244,232)):
    R=I3 if R is None else R;p=A(p,float);q=lambda v:p+R@A(v,float)
    def f(im,d):
        W,H=im.size;[wob(d,(0,y*H),(W,y*H),6) for y in(.35,.66)]
        if num:d.ellipse([.80*W-H*.40,.5*H-H*.40,.80*W+H*.40,.5*H+H*.40],fill=(250,246,236),outline=INK,width=9);txt(im,num,.80,.5,int(H*.56))
    S.box((L,.09,.62),q((0,-w/2,.31)),col,R@rx(-10),front=img(('bt',num,L,col),L,.62,col,f));S.box((L,.09,.62),q((0,w/2,.31)),dk_(col,.8),R@rx(10));S.box((L,w,.06),q((0,0,.06)),(150,100,66),R)
    for e in(-1,1):S.box((w*.66,w*.66,.60),q((e*L/2,0,.31)),col,R@rz(45))
    S.box((L+.2,.12,.07),q((0,-w/2-.05,.64)),(150,90,58),R)
def toothbrush(S,p,R=None,s=1.):
    R=I3 if R is None else R;p=A(p,float);q=lambda v:p+R@(A(v,float)*s);sz=lambda *a:tuple(k*s for k in a)
    S.box(sz(.62,.07,.05),q((-.12,0,0)),(64,176,170),R);S.box(sz(.10,.075,.055),q((-.44,0,0)),(250,244,226),R);S.box(sz(.26,.08,.05),q((.32,0,0)),(64,176,170),R);[S.box(sz(.045,.07,.11),q((.22+.052*i,0,.075)),(255,252,244),R,lw=5) for i in range(5)]
def bface(op,m):
    def f(im,d):
        W,H=im.size
        for x in(.30,.70):
            if op:d.ellipse([x*W-.13*W,.34*H,x*W+.13*W,.60*H],fill=(255,255,250),outline=INK,width=9);d.ellipse([x*W-.055*W,.42*H,x*W+.055*W,.53*H],fill=INK)
            else:wob(d,((x-.12)*W,.5*H),((x+.12)*W,.5*H),12)
        if m:d.ellipse([.40*W,.68*H,.60*W,.90*H],fill=(110,34,40),outline=INK,width=8)
        else:wob(d,(.42*W,.78*H),(.58*W,.78*H),11)
        [d.ellipse([x*W,.60*H,(x+.14)*W,.70*H],fill=(244,160,150)) for x in(.06,.80)]
    return f
def baby(S,p,R=None,s=1.,op=1,m=0):
    R=I3 if R is None else R;p=A(p,float);q=lambda v:p+R@(A(v,float)*s);sz=lambda *a:tuple(k*s for k in a);c=(196,220,236)
    S.box(sz(.36,.28,.50),q((0,0,-.10)),c,R,top=1.05,name='baby');S.box(sz(.40,.32,.36),q((0,.02,.24)),c,R,name='baby',top=.8);S.box(sz(.27,.10,.25),q((0,-.13,.20)),(248,214,192),R,front=img(('bf',op,m),.27,.25,(248,214,192),bface(op,m),6,900),jit=0);S.box(sz(.38,.30,.05),q((0,-.01,-.12)),(150,186,214),R)
def berg(S,p,k,s=1.):
    x,y,z=p;C=[(226,242,252),(196,224,244),(240,250,255)]
    for i,(dx,dy,w,h,r_,tp) in enumerate(((0,0,2.6,1.5,12,.7),(-.9,.3,1.5,2.4,-14,.42),(.75,.2,1.4,3.1,20,.30),(.05,-.35,1.3,1.9,-8,.45),(1.5,-.1,1.0,1.2,30,.5),(-1.6,-.1,1.0,.9,-22,.5))):
        kk=max(.001,k(i))
        if kk>.02:S.box((w*s,w*.7*s,h*s*kk),(x+dx*s,y+dy*s,z+h*s*kk/2-.1),C[i%3],rz(r_)@ry(rnd(i)*5),top=tp)
def burst(S,p,t,s=1.,n=16,cols=((255,238,150),(255,170,50),(236,84,40),(96,72,96))):
    p=A(p,float)
    if t<0:return
    for i in range(n):
        r=random.Random(i*13+5);a=r.random()*6.283;k=i%4;R_=(.25+.75*r.random())*(1-math.exp(-t*(7-k)))*s*(1+.35*k);z=.55*sn(a)*R_+(.4+.5*k)*t*s*.6;sz=(.55-.05*k)*s*min(1,t*12)*max(0,1-max(0,t-.5-.35*k)/(.7+.3*k))
        if sz>.02:S.box((sz,.05,sz),p+A([cs(a)*R_,-.05*(3-k)-.02*i,z+.1*s]),cols[k],ry(i*37+t*90),flag=3 if k<3 else 2,lw=6)
def splash(S,p,t,s=1.,n=26):
    if t<0 or t>1.1:return
    for i in range(n):
        r=random.Random(i*7+1);a=i*2.4;v=(1.6+2.2*r.random())*s;z=v*t-3.4*s*t*t;R_=(.25+1.1*r.random())*t*1.5*s
        if z>-.1:S.box((.13*s,.12*s,.15*s),A(p,float)+A([cs(a)*R_,sn(a)*R_*.6,z]),[(150,200,236),(236,246,254),(96,156,206)][i%3],ry(i*40+t*220),lw=5)
def prop(S,p,s,a,c=(206,150,70)):
    p=A(p,float)
    for k in range(3):RR=ry(a+k*120)@rz(24);S.box((.62*s,.10*s,1.5*s),p+ry(a+k*120)@A([0,0,.80*s]),c,RR,top=1.35)
    S.box((.5*s,.7*s,.5*s),p,dk_(c,.8),ry(a));S.box((.3*s,.4*s,.3*s),p+A([0,-.42*s,0]),dk_(c,1.1),ry(a))
def mine(S,p,t):
    p=A(p,float);[S.box((.95,.95,.95),p,(52,54,66),R) for R in(ry(0),ry(45),rx(45))]
    for i in range(10):
        u=A([cs(i*2.4)*cs(-1+.2*i),sn(i*2.4)*cs(-1+.2*i)-.2,sn(-1+.2*i)]);u/=np.linalg.norm(u);S.limb(p+u*.55,p+u*.92,.10,(150,56,52))
    for i in range(12):S.box((.16,.06,.22),p+A([.05*sn(t*2+i*.6),0,-.85-.24*i]),(120,124,134),rz(90*(i%2)),lw=5)
def phone(S,p,up=0,ring=0,t=0):
    p=A(p,float);j=.02*sn(t*90)*ring;S.box((.46,.40,.16),p+A([j,0,.08]),(30,28,36),top=.8);S.box((.24,.05,.24),p+A([j,-.18,.16]),(240,236,226),rx(-35),front=img('dial',.24,.24,(240,236,226),lambda im,d:[d.ellipse([im.width*(.5+.32*cs(i*.63))-9,im.height*(.5+.32*sn(i*.63))-9,im.width*(.5+.32*cs(i*.63))+9,im.height*(.5+.32*sn(i*.63))+9],fill=INK) for i in range(10)],5),jit=0)
    if not up:handset(S,p+A([j*2,0,.24+abs(j)*2]))
def handset(S,p,R=None):
    R=I3 if R is None else R;p=A(p,float);S.box((.56,.09,.08),p+R@A([0,0,.04]),(30,28,36),R);[S.box((.15,.15,.13),p+R@A([q*.25,0,-.02]),(30,28,36),R) for q in(-1,1)]
def hen(S,p,t,yaw=0,i=0):
    R=rz(yaw);p=A(p,float);pk=max(0,sn(t*5+i*2))**3*26;q=lambda v:p+R@A(v,float);S.box((.30,.46,.30),q((0,0,.28)),(250,244,232),R,top=.8);S.box((.12,.2,.26),q((0,.26,.44)),(236,226,206),R@rx(-28));HR=R@rx(pk);h=q((0,-.18,.36))+HR@A([0,-.08,.20]);S.box((.17,.17,.24),h,(250,244,232),HR);S.box((.05,.14,.09),h+HR@A([0,0,.15]),(214,50,50),HR);S.box((.07,.10,.05),h+HR@A([0,-.12,.0]),(240,170,50),HR);[S.box((.03,.02,.03),h+HR@A([s*.06,-.09,.05]),INK,HR,ink=False) for s in(-1,1)];[S.box((.03,.03,.16),q((s*.07,0,.07)),(240,170,50),R) for s in(-1,1)]
