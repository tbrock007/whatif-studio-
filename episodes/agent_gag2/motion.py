"""motion.py : stitches real CMU motion capture into continuous takes (120 samples a second). mocap.cs.cmu.edu, free for any use"""
import os,numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
from bv import load
H=os.path.dirname(os.path.abspath(__file__))+'/mocap/'; HZ=120; U=np.array([[1,0,0],[0,0,-1],[0,1,0]],float)
SEG=[('ua','Arm','ForeArm'),('fa','ForeArm','Hand'),('th','UpLeg','Leg'),('sh','Leg','Foot'),('ft','Foot','ToeBase')]; KEYS=[a+s for a,_,_ in SEG for s in 'LR']
def clip(n,a,b,fps=120,fwd=None):
    """dense dict facing -Y: hips/chest/head rotations, limb directions, hip position in leg lengths"""
    P,R=load(H+n+'.bvh'); Rt=lambda j:np.einsum('ij,njk,lk->nil',U,R[j],U); hp,ch,hd=Rt('Hips'),Rt('Spine1'),Rt('Head'); leg=np.median(np.linalg.norm(P['LeftUpLeg']-P['LeftLeg'],axis=1)+np.linalg.norm(P['LeftLeg']-P['LeftFoot'],axis=1)); g=np.percentile(np.minimum(P['LeftToeBase'][a:b,2],P['RightToeBase'][a:b,2]),3)
    c=(P['LeftUpLeg']+P['RightUpLeg'])/2
    if fwd is None: d=c[b-1]-c[a]
    else: d=hp[fwd]@np.array([0,-1.,0])
    yaw=np.arctan2(d[1],d[0])+np.pi/2; Z=Ro.from_euler('z',-yaw).as_matrix(); o={}
    o['hips'],o['chest'],o['head']=[np.einsum('ij,njk->nik',Z,m[a:b]) for m in(hp,ch,hd)]
    for k,p,q in SEG:
        for s,S in(('L','Left'),('R','Right')): v=(P[S+q]-P[S+p])[a:b]@Z.T; o[k+s]=v/np.linalg.norm(v,axis=1,keepdims=True)
    o['pos']=((c-[0,0,g])[a:b]@Z.T)/leg; o['pos'][:,:2]-=o['pos'][0,:2]
    k=HZ/fps
    if k!=1: o=resample(o,np.arange(0,(b-a-1),1/k))
    return o
def at(o,f):                                                           # sample at fractional index
    n=len(o['pos']); f=np.clip(f,0,n-1.001); i=int(f); w=f-i; r={}
    for k,v in o.items():
        if v.ndim==3: r[k]=Slerp([0,1],Ro.from_matrix(v[[i,i+1]]))(w).as_matrix()
        elif v.ndim==1: r[k]=v[i]*(1-w)+v[i+1]*w
        else: x=v[i]*(1-w)+v[i+1]*w; r[k]=x if k=='pos' else x/np.linalg.norm(x)
    return r
def resample(o,fs): L=[at(o,f) for f in fs]; return {k:np.stack([l[k] for l in L]) for k in L[0]}
def dist(a,i,b,j): return sum(np.linalg.norm(a[k][i]-b[k][j]) for k in KEYS if k[:2] in('th','sh','ua'))+1.5*np.linalg.norm(a['hips'][i]-b['hips'][j])
def best(a,ra,b,rb): return min((dist(a,i,b,j),i,j) for i in ra for j in rb)
def join(a,i,b,j,n):
    """cut out of a at sample i into b at sample j, cross-fading n samples; horizontal position follows blended velocity"""
    m=i+1+(len(b['pos'])-j-1); o={}; w=np.clip((np.arange(m)-(i-n//2))/n,0,1); w=w*w*(3-2*w); ia=np.clip(np.arange(m),0,len(a['pos'])-1); ib=np.clip(np.arange(m)-i+j,0,len(b['pos'])-1)
    for k in a:
        A,B=a[k][ia],b[k][ib]
        if A.ndim==3: q=Ro.from_matrix(A); d=(q.inv()*Ro.from_matrix(B)).as_rotvec(); o[k]=(q*Ro.from_rotvec(d*w[:,None])).as_matrix()
        elif k=='pos':
            va,vb=np.diff(a[k][:,:2],axis=0,append=a[k][-1:,:2]),np.diff(b[k][:,:2],axis=0,append=b[k][-1:,:2]); va,vb=va[ia]*(np.arange(m)<len(a[k])-1)[:,None],vb[ib]; v=va*(1-w[:,None])+vb*w[:,None]; p=np.zeros((m,3)); p[:,:2]=a[k][0,:2]+np.vstack([[0,0],np.cumsum(v,0)[:-1]]); p[:,2]=A[:,2]*(1-w)+B[:,2]*w; o[k]=p
        else: x=A*(1-w[:,None])+B*w[:,None]; o[k]=x/np.linalg.norm(x,axis=1,keepdims=True)
    return o
def agent():
    wk=clip('82_09',700,1290); sl=clip('90_17',250,440); fl=clip('87_03',95,248,60,fwd=95); idl=clip('82_09',120,640,fwd=300)
    d1,i1,j1=best(wk,range(300,560,3),sl,range(12,70,3)); a=join(wk,i1,sl,j1,30); off=i1-j1
    J=range(108,146,2); d2,i2,j2=best(a,[off+q for q in range(140,170,3)],fl,[x for x in J]); b=join(a,i2,fl,j2,18); off2=i2-j2
    d3,i3,j3=best(b,range(off2+250,off2+300,4),idl,range(0,260,5)); c=join(b,i3,idl,j3,60)
    ev=dict(slip=off+110,skid0=off+104,skid1=off+116,inv=off2+2*71,land=off2+2*88,stand=i3,n=len(c['pos'])); print('joins',[round(x,2) for x in(d1,d2,d3)],(i1,j1),(i2,j2),(i3,j3),ev); return c,ev
def villain(speed=1.55):
    s=clip('120_10',230,1130); return resample(s,np.arange(0,898,speed))
def smooth(o,s=3):
    from scipy.ndimage import gaussian_filter1d as G
    for k in KEYS: x=G(o[k],s,axis=0); o[k]=x/np.linalg.norm(x,axis=1,keepdims=True)
    o['pos']=G(o['pos'],s,axis=0); return o
if __name__=='__main__':
    import cv2; a,ev=agent(); v=villain(); rows=[]
    for o,fr in((a,np.linspace(ev['slip']-260,ev['slip']-20,13)),(a,np.arange(ev['slip']-20,ev['slip']+97,9)),(a,np.arange(ev['slip']+97,ev['slip']+97+13*16,16)),(v,np.linspace(0,400,13))):
        row=[]
        for f in fr:
            r=at(o,f); im=np.full((230,140,3),255,np.uint8); hip=np.array([0,0,r['pos'][2]]); L_=lambda p,d,l:p+d*l
            def ln(p,q,c): s=lambda z:(int(70-z[1]*85),int(205-z[2]*85)); cv2.line(im,s(p),s(q),c,3,cv2.LINE_AA)
            ch=hip+r['hips']@[0,0,.3]; nk=ch+r['chest']@[0,0,.35]; ln(hip,ch,(0,0,0)); ln(ch,nk,(0,0,0)); ln(nk,nk+r['head']@[0,0,.3],(0,0,0))
            for s_,c,x in(('L',(200,60,0),1),('R',(0,0,220),-1)):
                h=hip+r['hips']@[x*.1,0,0]; k=h+r['th'+s_]*.5; n_=k+r['sh'+s_]*.5; ln(h,k,c); ln(k,n_,c); ln(n_,n_+r['ft'+s_]*.17,c); q=nk+r['chest']@[x*.2,0,-.05]; e=q+r['ua'+s_]*.36; ln(q,e,c); ln(e,e+r['fa'+s_]*.34,c)
            cv2.line(im,(0,205),(140,205),(180,180,180),1); cv2.putText(im,str(int(f)),(2,12),0,.4,(0,120,0),1); row.append(im)
        rows.append(np.hstack(row))
    cv2.imwrite('/tmp/st.jpg',np.vstack(rows)); p=a['pos']; print('walk speed (legs/s)',np.linalg.norm(p[200,:2]-p[80,:2]),'total',p[-1],'x drift',p[ev['slip']],p[ev['land']])
