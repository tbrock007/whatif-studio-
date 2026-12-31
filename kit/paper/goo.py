"""goo.py : thick glossy liquid for the paper world. one continuous sheet, not boxes. waves, floors, drips, blobs, pours"""
from sets import *
G0=(52,25,18);G1=(84,42,24);G2=(150,84,36);G3=(236,176,96)
_SH={}
def _sheet(key,cols,nu,nv,sub,px,style):
    """a tiling painting of flowing liquid, cut into nu x nv*sub tiles so it can scroll"""
    k=(key,nu,nv,sub,style)
    if k in _SH:return _SH[k]
    W=nu*px;H=nv*px;r=random.Random(5);im=Image.new('RGB',(W,H),cols[0]);d=ImageDraw.Draw(im)
    def ribbon(x,w,c,amp,ph,brk=None,ink=0):
        L=[];R_=[];n=80
        for i in range(n+1):
            a=i/n*2*math.pi
            if style=='flow':cx=x+amp*(sn(a+ph)+.5*sn(2*a+ph*2));ww=w*(.65+.35*sn(a*(2 if brk is None else 1)+ph*3));y=i/n*H
            else:cx=x+amp*sn(a+ph);ww=w*(.6+.4*sn(2*a+ph));y=i/n*H
            if brk is not None:ww*=max(0,sn(a+brk))**.6
            L.append((cx-ww/2,y));R_.append((cx+ww/2,y))
        for o in(-W,0,W):
            P=[(a+o,b) for a,b in L+R_[::-1]]
            if ink:d.line(P+[P[0]],fill=INK,width=ink*2,joint='curve')
            d.polygon(P,fill=c)
    n=max(4,nu//2)
    for i in range(n):ribbon((i+.5+.25*r.uniform(-1,1))*W/n,W/n*.62,cols[1],W*.022,r.random()*6.28,None,0)
    for i in range(n):ribbon((i+.2*r.uniform(-1,1))*W/n,px*.10,INK,W*.022,r.random()*6.28,r.random()*6.28)
    for i in range(n):ribbon((i+.45+.25*r.uniform(-1,1))*W/n,px*.42,cols[2],W*.02,r.random()*6.28,r.random()*6.28)
    for i in range(n):ribbon((i+.40+.25*r.uniform(-1,1))*W/n,px*.16,cols[3],W*.02,r.random()*6.28,r.random()*6.28)
    a=np.array(im).astype('float32');g=np.random.default_rng(3).normal(0,5,(H,W,1));a=(cv2.GaussianBlur(a,(3,3),0)+g).clip(0,255).astype('uint8');a=np.concatenate([a,a[:px*2]],0);T={}
    for j in range(nv*sub):
        y=int(j*px/sub)
        for i in range(nu):TX.append(np.ascontiguousarray(a[y:y+px,i*px:(i+1)*px].copy()));T[i,j]=len(TX)-1
    _SH[k]=T;return T
GC=(G0,G1,G2,G3)
def sheet(S,fn,nu=20,nv=12,scroll=0.,cols=GC,key='goo',px=56,style='flow',sub=4,flag=0):
    """fn(u,v) -> xyz, u left to right, v bottom to top as the camera sees it. scroll moves the paint downward, in sheet heights"""
    T=_sheet(key,cols,nu,nv,sub,px,style);P=[[A(fn(i/nu,j/nv),float) for i in range(nu+1)] for j in range(nv+1)];o=int(round(scroll*nv*sub))
    for j in range(nv):
        for i in range(nu):S.quad(np.stack([P[j][i],P[j][i+1],P[j+1][i+1],P[j+1][i]]),T[i,((nv-1-j)*sub-o)%(nv*sub)],flag)
    return P
def _plain(c):return tex(('goop',c),lambda:Image.fromarray((np.full((24,24,3),c,float)+np.random.default_rng(1).normal(0,4,(24,24,1))).clip(0,255).astype('uint8')))
def strip(S,q,prof,c,flag=0):
    """flat ribbon facing the camera. prof: [(x,z,halfwidth)] bottom to top, q maps (x,off,z) to the world"""
    t=_plain(c)
    for (x0,z0,w0),(x1,z1,w1) in zip(prof,prof[1:]):S.quad(np.stack([q((x0-w0,0,z0)),q((x0+w0,0,z0)),q((x1+w1,0,z1)),q((x1-w1,0,z1))]),t,flag)
def _at(p):p=A(p,float);return lambda v:p+A(v,float)
def drip(S,q,L,w=.045,c=G0,hl=1,ink=.020,wig=0):
    """hangs down from q((0,0,0)): thin neck, round drop on the end"""
    r=w*1.75;L=max(L,r*1.2);n=7;P=[]
    for i in range(n+1):a=math.pi*(i/n)*.80;P.append((0,-L-r*math.cos(a)*1.05+r*.0,r*math.sin(a)+.002))
    z=P[-1][1]
    for i in range(1,6):f=i/5;P.append((wig*sn(f*3),z*(1-f),w*(.66+.22*f**4)))
    off=lambda d:(lambda v:q((v[0],v[1]+d,v[2])))
    strip(S,off(.012),[(x,zz-(ink if i==0 else 0)+(-ink*.8*math.cos(math.pi*min(1,i/n)) if i<=n else 0),ww+ink) for i,(x,zz,ww) in enumerate(P)],INK);strip(S,q,P,c)
    if hl:strip(S,off(-.008),[(-w*.55,-L-r*.35,.001),(-w*.60,-L+r*.15,w*.20),(-w*.40,-L+r*.9,w*.16),(-w*.25,-L*.55,w*.13),(-w*.25,-L*.25,.001)],G3)
def blob(S,p,r,c=G0,sq=1.,a=0,ink=.022,hl=1):
    q0=_at(p);R=ry(a);q=lambda v:q0(R@A(v,float));n=10;P=[(0,-r*sq*math.cos(math.pi*i/n),r*math.sin(math.pi*i/n)/sq+.001) for i in range(n+1)]
    strip(S,lambda v:q((v[0],v[1]+.012,v[2])),[(x,z*(1+ink/r),w+ink) for x,z,w in P],INK);strip(S,q,P,c)
    if hl:strip(S,lambda v:q((v[0],v[1]-.008,v[2])),[(-r*.36,-r*.05,.001),(-r*.40,r*.25,r*.13),(-r*.22,r*.52,.001)],G3 if c[0]>c[2] else (250,253,255))
def edge(S,pts,w=.045,c=INK):
    for a,b in zip(pts,pts[1:]):S.limb(a,b,w,c,ink=False,jit=0,ext=w*.5)
def _spl(K,v):
    n=len(K)-1;f=min(n-1e-6,max(0,v*n));i=int(f);t=f-i;g=lambda j:A(K[max(0,min(n,j))],float);a,b,c,d=g(i-1),g(i),g(i+1),g(i+2);return .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3)
def wave(S,t,y,h=3.6,w=7.,curl=1.,deb=1,seed=0,x=0,nu=26,nv=14,foam=1,drips=1):
    """a wall of molasses facing the camera. y is its foot, the lip folds over toward the camera"""
    K=[(-1.05*min(1,h/2),.02),(-.42*min(1,h/2),.13),(-.02,.36),(.16,.66),(.02-.10*curl,.90),(-.42*curl,1.0),(-.92*curl,.93),(-1.14*curl,.76)]
    def H(u):return h*(1+.085*sn(u*8+t*3.2+seed)+.05*sn(u*19-t*4.6+seed*2))
    def fn(u,v):
        yy,z=_spl(K,v);k=1+.30*sn(u*23+t*3+seed)*(v>.8)*(v-.8)*5+.16*sn(u*11+seed)*(v>.75);hh=H(u);z=z*hh
        if v>.9:z-=(v-.9)*10*(.10+.34*max(0,sn(u*31+seed+t*1.5))**2)*min(1,h/3)*curl
        if v<.2:yy-=(.2-v)*(1.2*sn(u*13+t*4+seed)+.8*sn(u*29-t*3))*.8
        return(x-w/2+w*u+.05*sn(v*9+t*5+u*7),y+yy*k+.06*sn(u*14+v*8+t*6),z+.05*sn(u*17+t*7)*(v<.2)+.02)
    S.box((w+1,1.2,h*.72),(x,y+1.1,h*.36),G0,ink=False,jit=0);P=sheet(S,fn,nu,nv,-t*.55)
    edge(S,P[-1],.055);edge(S,P[0],.05)
    if drips:
        for i in range(2,nu-1,3):
            r=random.Random(i+seed);v=(t*.9+r.random())%1;p=P[-1][i];drip(S,_at(p+A([0,-.05,.05])),.14+.40*v*r.random()+.1*h/4,.032+.020*r.random())
            if i%2:blob(S,p+A([.1*rnd(i),-.05,-.35-2.2*v*v]),.055+.03*r.random())
    if foam:
        for i in range(9):r=random.Random(i*3+seed);u=r.random();v=(t*1.3+r.random())%1;blob(S,A([x-w/2+w*u,y-1.2-.5*v,.15+1.1*v*(1-v)*4*r.random()]),.06+.09*r.random())
    if deb:
        for i in range(6):
            r=random.Random(i+50+seed);u=.10+.80*r.random();v=.14+.40*r.random();p=A(fn(u,v),float)+A([0,-.10,0]);S.box((.13,.09,.90),p,(196,150,100),ry(r.random()*180+25*sn(t*3+i))@rx(20))
        for i in range(2):u=.24+.50*i;p=A(fn(u,.36),float)+A([0,-.22,0]);R=ry(35*i+40*t)@rx(15);S.box((.40,.38,.50),p,(176,116,70),R);[S.box((.43,.41,.07),p+R@A([0,0,q]),(110,110,122),R) for q in(-.15,.15)]
def floor(S,t,z=.06,x0=-6,x1=6,y0=-2.5,y1=9,amp=.03,cols=GC,key='goo',nu=20,nv=18,sp=.05):
    return sheet(S,lambda u,v:(x0+(x1-x0)*u,y0+(y1-y0)*v,z+amp*(sn(u*20+t*2.2)+sn(v*26-t*1.7+u*5))),nu,nv,t*sp,cols,key)
def goohead(S,r,who,H,n=4,k=1.):
    """molasses running off a hat brim, kept clear of the eyes"""
    h=r['h'];z=H[2]/2
    for i in range(n):x=(i-(n-1)/2)*H[0]/n*1.15;L=(.05+.10*abs(rnd(i*3+1))+(.16 if i in(0,n-1) else 0))*k;drip(S,lambda v,x=x:h((x+v[0],-H[1]/2-.22+v[1],z+.03+v[2])),L,.026)
