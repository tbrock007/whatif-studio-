"""painter.py guide.npz out.png : turns cheap 3D guide passes into a painting.
1 light is squeezed into three warm-to-violet tones, 2 strokes are laid coarse to fine from anchors fixed on the surfaces, so they travel with the object instead of flickering"""
import numpy as np,cv2,ctypes,sys,time,os,subprocess
SO='/tmp/brush.so'; C=os.path.dirname(os.path.abspath(__file__))+'/brush.c'
if not os.path.exists(SO): subprocess.run(['gcc','-O3','-march=native','-ffast-math','-shared','-fPIC','-o',SO,C,'-lm'],check=True)
LB=ctypes.CDLL(SO); PF=ctypes.POINTER(ctypes.c_float)
def brushes(n=8,w=128,h=48):
    r=np.random.default_rng(2); o=[]
    for _ in range(n):
        g=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(np.float32),(0,0),sigmaX=26,sigmaY=.9); g/=g.std(); u=np.linspace(-1,1,w)[None]; v=np.linspace(-1,1,h)[:,None]
        e=cv2.GaussianBlur(r.normal(0,1,(h,1)).astype(np.float32),(0,0),1.6); e=e/(abs(e).max()+1e-6)*.16; edge=np.clip((1-np.abs(v)**3*1.02)*5,0,1)*np.clip((.86+e-u)*9,0,1)*np.clip((.93+e[::-1]+u)*12,0,1); o.append(np.clip(edge*(.90+.16*g-.35*np.clip(u-.3,0,1)*np.clip(g,0,2)),0,1))
    return np.stack(o).astype(np.float32)
BR=brushes()
def srgb(a): return np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,1e-6)**(1/2.4)-.055)
def grade(D,up=None):
    L=D['dir']+D['ind']; idn=D['id'].astype(np.int32); alb=D['alb']
    Lb=L.copy()
    for _ in range(2): Lb=cv2.bilateralFilter(Lb,7,.35,3)
    l=Lb@np.array([.25,.6,.15],np.float32); st=lambda a,b:(lambda t:t*t*(3-2*t))(np.clip((l-a)/(b-a),0,1))
    m=st(.12,.26); h=st(.62,.86); x=st(1.35,1.7); hue=Lb/np.maximum(l,1e-3)[...,None]; hue=.55+.45*np.clip(hue,.5,1.6)
    SH=np.array([.27,.23,.50]); MD=np.array([.52,.44,.60]); HI=np.array([1.06,.98,.88]); XX=np.array([1.22,1.14,1.0])
    T=SH*(1-m[...,None])+MD*m[...,None]; T=T*(1-h[...,None])+HI*hue*h[...,None]; T=T*(1-x[...,None])+XX*x[...,None]
    if up: T=cv2.resize(T.astype(np.float32),up,interpolation=cv2.INTER_LINEAR)
    c=alb*T+D['em']; c=srgb(np.clip(c,0,1)); g=c.mean(2,keepdims=True); c=np.clip(g+(c-g)*1.10,0,1); return c.astype(np.float32),l
def paint(D,W=1080,H=1920,boil=0,lay2=None):
    t0=time.time(); col,l=grade(D); h,w=l.shape; k=W/w; idl=D['id'].astype(np.int32); rg=np.random.default_rng(5); nx,ny=[(lambda n_:n_/n_.std()*.8)(cv2.GaussianBlur(rg.normal(0,1,(H,W)).astype(np.float32),(0,0),7)) for _ in 'xy']; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); wob=lambda im_:cv2.remap(im_,xx+nx,yy+ny,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE); gid=wob(D['idF']).astype(np.int32)
    # smooth stair-steps left by the half-size guide
    flat_=cv2.medianBlur((col*255).astype(np.uint8),5); full=grade(dict(dir=D['dir'],ind=D['ind'],id=D['id'],alb=D['albF'],em=D['emF']),(W,H))[0]; full=wob(full); img=full.copy(); col=flat_.astype(np.float32)/255
    A=D['A']; x,y,d,z=D['x'],D['y'],D['d'],D['zc']; ix=np.floor(x).astype(int); iy=np.floor(y).astype(int); ok=(z>.05)&(ix>=1)&(iy>=1)&(ix<w-1)&(iy<h-1); idx=np.nonzero(ok)[0]; idx=idx[idl[iy[idx],ix[idx]]==A[idx,3].astype(int)]
    zb=D['z'][iy[idx],ix[idx]]; idx=idx[(np.abs(zb-z[idx])<.06*z[idx]+.02)|(np.abs(zb-d[idx])<.06*z[idx]+.02)]
    A=A[idx]; x,y=x[idx],y[idx]; ix,iy=ix[idx],iy[idx]; r=A[:,6:10]; fine=A[:,4]; sky=A[:,5]>0
    gy=cv2.cvtColor(col,cv2.COLOR_RGB2GRAY); gs=cv2.GaussianBlur(gy,(0,0),1.6); gx_,gy_=cv2.Sobel(gs,cv2.CV_32F,1,0),cv2.Sobel(gs,cv2.CV_32F,0,1); mag=np.hypot(gx_,gy_)
    J=[cv2.GaussianBlur(q,(0,0),4) for q in(gx_*gx_,gx_*gy_,gy_*gy_)]; edge=.5*np.arctan2(2*J[1],J[0]-J[2])+np.pi/2; coh=np.sqrt(J[0]+J[2])
    n=D['nor']@D['view']; ang=np.arctan2(-n[...,1],n[...,0])+np.pi/2                      # strokes wrap around the form
    flatn=np.hypot(n[...,0],n[...,1])<.25
    up=np.abs(D['nor'][...,2])>.9; loc=cv2.sqrt(np.maximum(cv2.blur(gy*gy,(9,9))-cv2.blur(gy,(9,9))**2,0))
    cnt=np.bincount(idl.ravel(),minlength=int(idl.max())+2); size=np.sqrt(cnt[A[:,3].astype(int)])
    Q=dict(a=ang[iy,ix],e=edge[iy,ix],c=coh[iy,ix],f=flatn[iy,ix],u=up[iy,ix],v=loc[iy,ix],l=l[iy,ix])
    a0=np.where(Q['u'],.06*(r[:,0]-.5),np.where(Q['f'],-.9+.9*(r[:,3]-.5),Q['a'])); a0=np.where(Q['c']>.10,Q['e'],a0); a0=np.where(sky,np.where(Q['c']>.05,Q['e'],.35*(r[:,3]-.5)),a0); a0=a0+(r[:,1]-.5)*.5
    tot=0
    for (keep,Ls,ws,op,vmax,jit) in LAYERS:
        K=(r[:,2]<keep[0]+keep[1]*fine)&(Q['v']<vmax)
        i=np.nonzero(K)[0]; 
        sc=np.clip(size[i]/90.,.16,1.)*(1-.24*np.minimum(fine[i],2.5)); ln=Ls*sc*(.7+.6*r[i,0]); wd=ws*sc*(.7+.6*r[i,1]); 
        c=full[np.clip((y[i]*k).astype(int),0,H-1),np.clip((x[i]*k).astype(int),0,W-1)].copy(); jl=(r[i,3]-.5)*jit*(1-.27*np.minimum(fine[i],3)); jw=(r[i,0]-.5)*jit*.8*(1-.3*np.minimum(fine[i],3)); c*=(1+jl)[:,None]; c[:,0]+=jw*.22; c[:,2]-=jw*.30
        S=np.zeros((len(i),12),np.float32); S[:,0]=x[i]*k; S[:,1]=y[i]*k; S[:,2]=ln; S[:,3]=wd; S[:,4]=a0[i]; S[:,5:8]=np.clip(c,0,1); S[:,8]=op; S[:,9]=A[i,3]; S[:,10]=(r[i,2]-.5)*.7; S[:,11]=(r[i,0]*997).astype(int); S=S[np.argsort(r[i,1]*7919%1)]; S=np.ascontiguousarray(S)
        im=np.ascontiguousarray(img); LB.lay(im.ctypes.data_as(PF),gid.ctypes.data_as(ctypes.POINTER(ctypes.c_int32)),W,H,len(S),S.ctypes.data_as(PF),BR.ctypes.data_as(PF),BR.shape[2],BR.shape[1],len(BR)); img=im; tot+=len(S)
    print('strokes',tot,'s',round(time.time()-t0,2)); e=(cv2.morphologyEx(gid.astype(np.float32),cv2.MORPH_GRADIENT,np.ones((3,3)))>0).astype(np.float32); e=cv2.GaussianBlur(e,(0,0),.8)[...,None]; img=img*(1-e)+cv2.GaussianBlur(img,(0,0),1.)*e; return np.clip(img,0,1)
#        density      length width opacity maxdetail jitter
LAYERS=[((.10,.0),64,17,.92,.05,.34),((.22,.10),34,9.5,.90,.09,.26),((.40,.4),16,4.6,.88,9.,.13)]
def finish(img):
    f=(img*255).astype(np.uint8); hi=cv2.subtract(cv2.resize(f,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(205,205,205,0)); f=cv2.add(f,cv2.resize(cv2.GaussianBlur(hi,(0,0),9),(f.shape[1],f.shape[0]))); u=cv2.GaussianBlur(f,(0,0),1.3); return cv2.addWeighted(f,1.35,u,-.35,0)
if __name__=='__main__': cv2.imwrite(sys.argv[2],finish(paint(dict(np.load(sys.argv[1]))))[...,::-1])
