"""coins.py : the jackpot wave. 5,750 coins as pushing spheres; runs in seconds, same result everywhere"""
import numpy as np
from scipy.spatial import cKDTree
R=.100; HZC=60; SUB=3
SX=[-3.4,-1.7,0.,1.7,3.4]; SY=3.45                                     # slot mouths (they fire toward -y)
def front(t): c,T0=3.5,1.75; return SY-.05-(c*np.minimum(t,T0)+c*.42*(1-np.exp(-np.maximum(0,t-T0)/.42)))      # the wave never outruns this line
def simulate(T=3.4,n_per=1150,safe=(.93,2.85,.56),delay=(.22,.06,0.,.0,.12),dur=1.7,seed=4):
    """returns pos[f,n,3], nrm[f,n,3], born[n]; time 0 = first machine bursts"""
    g=np.random.default_rng(seed); N=n_per*len(SX); m=np.repeat(np.arange(len(SX)),n_per); q=np.tile(np.arange(n_per)/n_per,len(SX)); born=np.array(delay)[m]+dur*q**1.25
    p=np.zeros((N,3)); p[:,0]=np.array(SX)[m]+g.uniform(-.30,.30,N); p[:,1]=SY+g.uniform(0,.1,N); p[:,2]=g.uniform(.25,1.25,N)
    v=np.zeros((N,3)); sp=6.2*(1-.40*q); v[:,1]=-sp*g.uniform(.8,1.15,N); v[:,0]=g.normal(0,.75,N); v[:,2]=g.uniform(.0,2.0,N)
    n=g.normal(size=(N,3)); n/=np.linalg.norm(n,axis=1,keepdims=True); ax=g.normal(size=(N,3)); ax/=np.linalg.norm(ax,axis=1,keepdims=True); w=g.uniform(7,18,N); rest=g.normal(0,.33,(N,3)); rest[:,2]=1; rest/=np.linalg.norm(rest,axis=1,keepdims=True)
    jit=g.uniform(-.10,.45,N)**2*1.6; lat=np.linspace(0,1,N); dt=1/HZC/SUB; P=[];Q=[]
    for f in range(int(T*HZC)+1):
        P.append(np.where((born<=f/HZC)[:,None],p,[0,0,-9.]).astype(np.float32)); Q.append(n.astype(np.float32))
        for s in range(SUB):
            t=f/HZC+s*dt; a=born<=t; i=np.nonzero(a)[0]
            if not len(i): continue
            v[i,2]-=9.8*dt; v[i,1]-=np.where(p[i,1]>SY-.45,14*dt,0); o=p[i].copy(); x=o+v[i]*dt; con=np.zeros(len(i),bool)
            for _ in range(3):
                pr=cKDTree(x).query_pairs(2*R,output_type='ndarray')
                if len(pr):
                    d=x[pr[:,0]]-x[pr[:,1]]; l=np.maximum(np.linalg.norm(d,axis=1),1e-6); c=d*((2*R-l)/l*.36)[:,None]
                    for k in range(3): x[:,k]+=np.bincount(pr[:,0],c[:,k],len(i))-np.bincount(pr[:,1],c[:,k],len(i))
                    con[pr.ravel()]=True
                sx,sy,sr=safe; d=x[:,:2]-[sx,sy]; d[:,1]*=.75; l=np.linalg.norm(d,axis=1); h=(l<sr)&(x[:,2]<2.0); x[h,0]+=np.sign(d[h,0]+1e-6)*(sr-l[h])*.55; 
                x[:,2]=np.maximum(x[:,2],R*.45); fy=front(t)+.22*np.sin(x[:,0]*1.7+.6)+.12*np.sin(x[:,0]*4.1)-jit[i]; x[:,1]=np.clip(x[:,1],np.maximum(fy,-4.9),SY+.15); x[:,0]=np.clip(x[:,0],-4.3,4.3)
            nv=(x-o)/dt; fl=x[:,2]<R*.6; nv[fl,:2]*=1-2.0*dt; nv[con]*=1-1.1*dt; nv[con,2]=np.minimum(nv[con,2],2.1); s_=np.linalg.norm(nv,axis=1); mx=8.; nv*=np.minimum(1,mx/np.maximum(s_,1e-6))[:,None]; nv[(s_<.35)&con]*=.90; v[i]=nv; p[i]=x
            wi=w[i]*np.clip(s_/4,0,1.2)*np.where(con|fl,.55,1.); k=ax[i]; n_=n[i]; c,z=np.cos(wi*dt)[:,None],np.sin(wi*dt)[:,None]; n_=n_*c+np.cross(k,n_)*z+k*(k*n_).sum(1,keepdims=True)*(1-c)
            lay=np.where(con|fl,np.clip(1.6-s_,0,1)*7*dt,0)[:,None]; tg=rest[i]*np.sign((n_*rest[i]).sum(1,keepdims=True)+1e-9); n_=n_*(1-lay)+tg*lay; n[i]=n_/np.linalg.norm(n_,axis=1,keepdims=True)
    return np.stack(P),np.stack(Q),born
def height(p,x,y,r=.30):
    """top of the coins around x,y"""
    h=(abs(p[:,0]-x)<r)&(abs(p[:,1]-y)<r)&(p[:,2]>-1); return float(np.percentile(p[h,2],88)+R*.5) if h.sum()>5 else 0.
if __name__=='__main__':
    import time; t=time.time(); P,Q,b=simulate(); print('secs',time.time()-t)
    for f in range(0,205,15):
        p=P[f]; a=p[:,2]>-1; print(f/60,a.sum(),'front y',np.percentile(p[a,1],3).round(2) if a.any() else '', 'h@y2',[round(height(p,.85,y),2) for y in(2.95,2.2,1.5,.8,0,-.8,-1.6,-3)],'max',p[a,2].max().round(2) if a.any() else '')
