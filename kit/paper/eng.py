import ctypes,numpy as np,math,random,cv2
from PIL import Image,ImageDraw,ImageFont
import os,subprocess
_D=os.path.dirname(os.path.abspath(__file__));_so='/tmp/paper_r.so'
if not os.path.exists(_so) or os.path.getmtime(_so)<os.path.getmtime(_D+'/r.c'):subprocess.run(['gcc','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC',_D+'/r.c','-o',_so,'-lm'],check=True)
lib=ctypes.CDLL(_so); FONT=_D+'/Anton-Regular.ttf'
INK=(34,28,30); PX=500
TX=[];TK={}
fp=lambda a:a.ctypes.data_as(ctypes.POINTER(ctypes.c_float)); ip=lambda a:a.ctypes.data_as(ctypes.POINTER(ctypes.c_int))
def tex(key,fn):
    if key not in TK:
        random.seed(repr(key)); TX.append(np.ascontiguousarray(np.array(fn().convert('RGB')))); TK[key]=len(TX)-1
    return TK[key]
def wob(d,a,b,w=5,c=INK,k=2.0):
    L=math.dist(a,b);N=max(2,int(L/35));p=[]
    for i in range(N+1):
        t=i/N;j=0 if i in(0,N) else k;p.append((a[0]+(b[0]-a[0])*t+random.uniform(-j,j),a[1]+(b[1]-a[1])*t+random.uniform(-j,j)))
    d.line(p,fill=c,width=w,joint='curve')
def paint(w,h,c,ink=True,lw=8,px=PX):
    px=min(px,1800/max(w,h));W=max(20,int(w*px));H=max(20,int(h*px));r=np.random.default_rng(random.randrange(1<<30))
    g=r.normal(128,30,(max(2,H//40+2),max(2,W//10+2))).clip(0,255).astype('uint8');g=cv2.resize(g,(W,H),interpolation=cv2.INTER_CUBIC).astype('float32')-128
    f=cv2.GaussianBlur(r.normal(0,5,(H,W)).astype('float32'),(3,3),0)
    im=Image.fromarray((np.array(c,'float32')[None,None]+(g*.13+f)[...,None]).clip(0,255).astype('uint8'))
    if ink:
        d=ImageDraw.Draw(im);m=2;P=[(m,m),(W-m,m),(W-m,H-m),(m,H-m),(m,m)]
        for i in range(4):wob(d,P[i],P[i+1],lw)
    return im
def txt(im,s,cx,cy,size,c=INK):
    ImageDraw.Draw(im).text((im.width*cx,im.height*cy),s,font=ImageFont.truetype(FONT,size),fill=c,anchor='mm');return im
def rx(a):a=math.radians(a);c,s=math.cos(a),math.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a):a=math.radians(a);c,s=math.cos(a),math.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a):a=math.radians(a);c,s=math.cos(a),math.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]])
I3=np.eye(3)
FI=np.array([(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6),(4,5,7,6),(2,3,1,0)])
SG=np.array([(sx,sy,sz) for sz in(-1,1) for sy in(-1,1) for sx in(-1,1)],float)
JT={}
class Scene:
    def __init__(s,boil=0):s.q=[];s.t=[];s.f=[];s.boil=boil;s.boxes=[];s.crumple=0
    def quad(s,p,t,flag=0):s.q.append(np.asarray(p,'float32').reshape(4,3));s.t.append(t);s.f.append(flag)
    def box(s,size,loc,c,R=None,front=None,top=1.,jit=.008,ink=True,flag=0,name=None,lw=8,crump=0,back=None,topt=None):
        """front: texture id or None"""
        R=I3 if R is None else R; k=(tuple(np.round(size,3)),c,name)
        if k not in JT: random.seed(repr(k)); JT[k]=np.array([[random.uniform(-1,1) for _ in range(3)] for _ in range(8)])
        V=SG*np.array(size)/2; V[4:,:2]*=top; V=V+JT[k]*jit
        if crump: V=V+np.roll(JT[k],3,0)*crump
        V=V@R.T+np.asarray(loc); w,d,h=size; D=[(w,h),(d,h),(w,h),(d,h),(w,d),(w,d)]
        b=s.boil if name else 0
        for i in range(6):
            t=front if(i==0 and front is not None) else back if(i==2 and back is not None) else topt if(i==4 and topt is not None) else tex(('p',tuple(np.round(D[i],2)),c,ink,lw,b),lambda:paint(*D[i],c,ink,lw))
            s.quad(V[FI[i]],t,flag)
        if name: s.boxes.append((name,np.asarray(loc,float),R,np.array(size)/2))
    def limb(s,a,b,t,c,ext=.02,name=None,tw=0,**k):
        a,b=np.asarray(a,float),np.asarray(b,float);d=b-a;L=np.linalg.norm(d);z=d/L;x=np.cross([0,1,0],z)
        if np.linalg.norm(x)<.05:x=np.cross([1,0,0],z)
        x/=np.linalg.norm(x);y=np.cross(z,x);s.box((t,t,L+ext),(a+b)/2,c,np.stack([x,y,z],1),name=name,**k)
def ik(sh,ha,l1,l2,hint):
    sh,ha=np.asarray(sh,float),np.asarray(ha,float);d=ha-sh;L=np.linalg.norm(d);u=d/L
    if L>(l1+l2)*.995: L=(l1+l2)*.995;ha=sh+u*L
    a=(l1*l1-l2*l2+L*L)/(2*L);h=math.sqrt(max(0,l1*l1-a*a));v=np.asarray(hint,float);v=v-u*(v@u);v/=np.linalg.norm(v)+1e-9
    return sh+u*a+v*h,ha
def cam(pos,to,fov,W,H,roll=0):
    pos,to=np.asarray(pos,float),np.asarray(to,float);f=to-pos;f/=np.linalg.norm(f);r=np.cross(f,[0,0,1]);r/=np.linalg.norm(r);u=np.cross(r,f)
    if roll:c,s=math.cos(math.radians(roll)),math.sin(math.radians(roll));r,u=r*c+u*s,u*c-r*s
    return np.concatenate([r,u,f,pos,[H/2/math.tan(math.radians(fov)/2)]]).astype('float32')
def render(S,cm,light=(-2.6,-3.4,4.6),at=(0,.4,1.4),ext=3.6,col=(.86,.80,.70),amb=(.40,.385,.38),fill=.10,bg=(.2,.2,.2),W=1080,H=1920,ss=2):
    n=len(S.q);q=np.ascontiguousarray(np.stack(S.q),'float32');t=np.array(S.t,'int32');fl=np.array(S.f,'int32')
    l=cam(light,at,50,10,10);L=np.concatenate([l[:12],[ext],col]).astype('float32');A=np.array([*amb,fill,*bg],'float32')
    P=(ctypes.POINTER(ctypes.c_ubyte)*len(TX))(*[x.ctypes.data_as(ctypes.POINTER(ctypes.c_ubyte)) for x in TX]);tw=np.array([x.shape[1] for x in TX],'int32');th=np.array([x.shape[0] for x in TX],'int32')
    c=cm.copy();c[12]*=ss; o=np.empty((H*ss,W*ss,3),'uint8')
    lib.render(n,fp(q),ip(t),ip(fl),P,ip(tw),ip(th),fp(c),fp(L),fp(A),W*ss,H*ss,o.ctypes.data_as(ctypes.c_void_p))
    return cv2.resize(o,(W,H),interpolation=cv2.INTER_AREA) if ss>1 else o