"""sets.py : period places and props for the paper look"""
from people import *
sn=math.sin;cs=math.cos
def ea(x):x=min(1,max(0,x));return x*x*(3-2*x)
def bk(x):x=min(1,max(0,x));return 1+2.7*(x-1)**3+1.7*(x-1)**2
def lp(a,b,x):return a+(b-a)*x
def mixp(a,b,x):return tuple(lp(p,q,x) for p,q in zip(a,b))
def rnd(k):return random.Random(k).uniform(-1,1)
def img(key,w,h,c,fn,lw=8,px=PX):
    def mk():im=paint(w,h,c,lw=lw,px=px);fn(im,ImageDraw.Draw(im));return im
    return tex(('I',key),mk)
def card(S,p,w,h,key,c,fn,R=None,flag=0,d=.03,lw=10,px=PX,edge=None):
    z=1/max(w,h) if max(w,h)<.25 else 1                          # a card that pops in from nothing must not be painted tiny
    S.box((w,d,h),p,edge or c,R,front=img(key,w*z,h*z,c,fn,lw,px),flag=flag,jit=.003)
def poly(d,P,W,H,f,lw=9):P=[(x*W,y*H) for x,y in P];d.polygon(P,fill=f);d.line(P+[P[0]],fill=INK,width=lw,joint='curve')
def skull(im,d,cx=.5,cy=.45,r=.3,c=(250,248,236)):
    W,H=im.size;q=min(W,H);X,Y,r=cx*W,cy*H,r*q;d.rounded_rectangle([X-r*.55,Y+r*.35,X+r*.55,Y+r*1.15],r*.12,fill=c,outline=INK,width=8);d.ellipse([X-r,Y-r,X+r,Y+r*.75],fill=c,outline=INK,width=9);d.rectangle([X-r*.47,Y+r*.42,X+r*.47,Y+r*.72],fill=c)
    for s in(-1,1):d.ellipse([X+s*r*.42-r*.27,Y-r*.30,X+s*r*.42+r*.27,Y+r*.26],fill=INK)
    d.polygon([(X,Y+r*.22),(X-r*.12,Y+r*.46),(X+r*.12,Y+r*.46)],fill=INK)
    for x in(-.25,0,.25):d.line([(X+x*r,Y+r*.75),(X+x*r,Y+r*1.1)],fill=INK,width=7)
def bg(S,c,y=12,flag=1,w=44,h=26):S.box((w,.1,h),(0,y,6),c,ink=False,jit=0,flag=flag)
def cake(S,p,bite=0,s=1.,poison=0,R=None):
    p=A(p,float);R=I3 if R is None else R;q=lambda v:p+R@(A(v)*s)
    S.box((.17*s*(1-.45*bite),.17*s,.09*s),q((-.04*bite,0,0)),(232,150,170),R,top=.96);S.box((.18*s*(1-.45*bite),.18*s,.045*s),q((-.04*bite,0,.065)),(150,206,96) if poison else (255,246,232),R,top=.9)
    if bite<.5:S.box((.05*s,.05*s,.05*s),q((0,0,.11)),(214,40,50),R)
def bottle(S,p,R=None,lab='1899'):
    p=A(p,float);R=I3 if R is None else R;q=lambda v:p+R@A(v);S.box((.17,.17,.36),q((0,0,.18)),(40,92,66),R);S.box((.08,.08,.18),q((0,0,.44)),(40,92,66),R);S.box((.15,.02,.17),q((0,-.09,.17)),(250,244,226),R,front=img('lab',.15,.17,(250,244,226),lambda im,d:txt(im,lab,.5,.5,30),5),jit=0)
def glass(S,p,fill=1.,R=None):
    p=A(p,float);R=I3 if R is None else R;q=lambda v:p+R@A(v);S.box((.12,.12,.02),q((0,0,.01)),(214,226,236),R);S.box((.03,.03,.13),q((0,0,.08)),(214,226,236),R);S.box((.14,.14,.17),q((0,0,.23)),(204,220,232),R,top=1.12)
    if fill>.02:S.box((.145,.145,.15*fill),q((0,0,.15+.075*fill)),(140,24,44),R,top=1.08)
def cellar(S,dark=1.):
    k=lambda c:tuple(int(v*dark) for v in c);S.box((10,.1,5),(0,2.2,2.5),k((126,58,52)),ink=False,jit=0)
    for j in range(8):
        for i in range(10):x=-4.05+i*.9+(.45 if j%2 else 0);S.box((.86,.08,.40),(x,2.12,.25+j*.46),k([(150,70,58),(138,62,54),(160,80,62)][(i*2+j)%3]),lw=6)
    S.box((10,9,.06),(0,-1,-.03),k((96,70,60)),ink=False,jit=0)
    for i in range(-3,4):S.box((1.6,.18,.35),(i*1.6,1.9,3.75),k((176,110,66)))
    S.box((.9,.06,1.1),(0,2.03,2.55),k((232,190,80)));S.box((.74,.05,.94),(0,1.99,2.55),k((60,96,130)));S.box((.30,.05,.34),(0,1.94,2.40),(150,50,60));S.box((.20,.05,.22),(0,1.93,2.66),(236,196,164));S.box((.24,.05,.07),(0,1.92,2.79),(232,190,80));[S.box((.05,.05,.09),(q*.09,1.92,2.85),(232,190,80)) for q in(-1,0,1)]
    for q in(-1,1):S.box((.10,.10,.34),(q*1.35,1.9,2.4),(250,244,226));S.box((.09,.06,.15+.02*sn(S.boil*2+q)),(q*1.35,1.85,2.65),(255,176,50),flag=1);S.box((.30,.12,.07),(q*1.35,1.92,2.2),(232,190,80))
def table(S,z=1.02,y=-.62,cakes=3,bot=1,w=2.5):
    S.box((w,.8,.08),(0,y,z),(248,240,224));S.box((w-.04,.05,.42),(0,y-.38,z-.24),(236,224,204));[S.box((.12,.12,z),(q*(w/2-.25),y,z/2),(110,66,44)) for q in(-1,1)]
    S.box((.62,.44,.04),(-.05,y-.05,z+.06),(214,222,232),top=1.15)
    for i,(x,yy) in enumerate(((-.24,-.10),(.0,-.14),(.16,.04))[:cakes]):cake(S,(x,y+yy,z+.12))
    if bot:bottle(S,(.72,y+.05,z+.04))
def snow(S,t,n=50,box=(-3,3,-3,5,0,5),seed=0,sp=.7,s=.05):
    x0,x1,y0,y1,z0,z1=box
    for i in range(n):
        r=random.Random(seed*999+i);z=z0+((r.random()*(z1-z0)-sp*(.7+.6*r.random())*t)%(z1-z0));x=x0+r.random()*(x1-x0)+.12*sn(t*2+i);S.box((s,.02,s),(x,y0+r.random()*(y1-y0),z),(255,255,255),ry(t*80*(r.random()-.5)+i*31),ink=False,flag=3)
NIGHT=(28,40,84)
def onion(S,x,y,z,s,c,k=1):
    S.box((.62*s,.62*s,.5*s),(x,y,z+.25*s*k),(244,226,190),top=1);S.box((.9*s,.9*s,.42*s),(x,y,z+.71*s*k),c,top=1.12);S.box((1.0*s,1.0*s,.5*s),(x,y,z+1.17*s*k),c,top=.35);S.box((.34*s,.34*s,.5*s),(x,y,z+1.65*s*k),c,top=.1);S.box((.07*s,.07*s,.4*s),(x,y,z+2.0*s*k),(238,198,84));S.box((.24*s,.07*s,.07*s),(x,y,z+2.05*s*k),(238,198,84))
def city(S,pop=lambda i:1.,y=8.,seed=1,dome=True):
    r=random.Random(seed);C=[(196,96,84),(88,124,168),(222,176,96),(110,96,150),(170,196,176)]
    for i in range(13):
        k=max(.001,pop(i));x=-6.6+i*1.1;hh=(1.5+1.7*r.random())*k;yy=y+.5*(i%2)
        if k<.02:continue
        S.box((1.04,.6,hh),(x,yy,hh/2),dk_(C[i%5],.62),R=rx((1-k)*50));S.box((1.14,.68,.12),(x,yy,hh),(236,244,252))
        for q in(-1,1):
            for zf in(.35,.68):S.box((.22,.04,.28*k),(x+q*.25,yy-.33,hh*zf),(255,204,90),flag=1)
    if dome:
        for x,s,c,i in((-2.6,1.2,(70,150,130),4),(0.2,1.75,(200,70,60),6),(2.9,1.15,(80,110,190),9)):
            k=max(.001,pop(i))
            if k>.02:S.box((1.2*s,.8,2.4*s*k),(x,y-1.1,1.2*s*k),dk_((236,206,160),.72));onion(S,x,y-1.1,2.4*s*k,s*k,dk_(c,.8));S.box((.3*s,.05,.6*s*k),(x,y-1.53,1.3*s*k),(255,204,90),top=.7,flag=1)
def ground(S,c=(206,222,240)):S.box((40,30,.1),(0,6,-.05),c,ink=False,jit=0)
def car(S,p,t,c=(34,60,58)):
    x,y,z=p;b=.02*sn(t*40);q=lambda a:(x+a[0],y+a[1],z+a[2]+b)
    S.box((1.5,.9,.45),q((.2,0,.62)),c);S.box((.8,.86,.4),q((-.95,0,.58)),c);S.box((1.35,.86,.75),q((.35,0,1.2)),c,top=.96);S.box((1.45,.95,.08),q((.35,0,1.6)),(236,244,252))
    for a in(.0,.68):S.box((.5,.03,.42),q((a,-.44,1.26)),(255,214,120),flag=1)
    S.box((.12,.16,.2),q((-1.38,-.3,.66)),(255,232,150),flag=1)
    for a in(-.85,.85):
        w=(x+a,y-.46,z+.34)
        for k in range(3):S.box((.62,.14,.36),w,(40,34,38),ry(k*60+t*500))
        S.box((.18,.2,.18),w,(238,198,84),ry(t*500))
def flash(S,p,s,c=(255,240,170)):
    for k in range(4):S.box((s*(1.6 if k%2 else 1),.02,s*.32),A(p)+A([0,-.02*k,0]),[(255,150,40),c][k%2],ry(k*45+S.boil*20),flag=3,lw=6)
def bills(S,t,n=26,box=(-2,2,-1,2.5),g=1.3,z1=4.6,seed=5):
    for i in range(n):
        r=random.Random(seed*77+i);z=(r.random()*z1-g*(.7+.6*r.random())*t)%z1;S.box((.34,.02,.18),(box[0]+r.random()*(box[1]-box[0])+.15*sn(t*3+i),box[2]+r.random()*(box[3]-box[2]),z),(150,190,140),ry(60*sn(t*4+i))@rx(50*cs(t*3+i*2)),front=img('bill',.34,.18,(170,206,156),lambda im,d:txt(im,'£',.5,.5,60),5))
