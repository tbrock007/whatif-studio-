import numpy as np,re
def load(p):
    T=open(p).read(); h,m=T.split('MOTION'); L=h.split('\n'); st=[];J=[];cur=None
    for l in L:
        w=l.split()
        if not w: continue
        if w[0] in('ROOT','JOINT'): J.append(dict(n=w[1],p=st[-1] if st else -1,off=None,ch=[])); cur=len(J)-1
        elif w[0]=='End': J.append(dict(n=J[cur]['n']+'_end',p=cur,off=None,ch=[])); cur=len(J)-1
        elif w[0]=='{': st.append(cur)
        elif w[0]=='}': st.pop(); cur=st[-1] if st else None
        elif w[0]=='OFFSET': J[cur]['off']=np.array(list(map(float,w[1:4])))
        elif w[0]=='CHANNELS': J[cur]['ch']=w[2:]
    X=[l for l in m.strip().split('\n')]; D=np.array([list(map(float,l.split())) for l in X[2:] if l.strip()]); n=len(D); k=0; R={};P={}
    for i,j in enumerate(J):
        M=np.tile(np.eye(3),(n,1,1)); t=np.tile(j['off'],(n,1)).astype(float)
        for c in j['ch']:
            v=D[:,k]; k+=1; a='XYZ'.index(c[0])
            if 'pos' in c: t[:,a]=(v if j['p']<0 else j['off'][a]+0*v)
            else:
                r=np.radians(v); C,S=np.cos(r),np.sin(r); Q=np.tile(np.eye(3),(n,1,1)); b,d=[(1,2),(2,0),(0,1)][a]; Q[:,b,b]=C;Q[:,d,d]=C;Q[:,b,d]=-S;Q[:,d,b]=S; M=M@Q
        if j['p']<0: R[i]=M;P[i]=t
        else: R[i]=R[j['p']]@M; P[i]=P[j['p']]+np.einsum('nij,nj->ni',R[j['p']],t)
    U=np.array([[1,0,0],[0,0,-1],[0,1,0]],float)*.0254/.45*1.0                 # y up -> z up, metres
    return {j['n']:P[i]@U.T for i,j in enumerate(J)},{j['n']:R[i] for i,j in enumerate(J)}
if __name__=='__main__':
    import glob
    for f in sorted(glob.glob('*.bvh')):
        P,R=load(f); z=P['Hips'][:,2]; h=P['Head'][:,2]-z; inv=np.nonzero(h<-.2)[0]; lo=np.minimum.reduce([P[k][:,2] for k in P]); fl=np.percentile(lo,5); print(f,len(z),'inv',(inv[0],inv[-1],len(inv)) if len(inv) else None,'hip',z.min().round(2),z.max().round(2),'max clearance',(lo-fl).max().round(2))
        if len(inv):
            air=np.nonzero(lo-fl>.12)[0]; s=np.split(air,np.nonzero(np.diff(air)>1)[0]+1); s=max(s,key=len); 
            if len(s)>8: c=np.polyfit(np.arange(len(s)),z[s],2)[0]; print('   air',s[0],s[-1],'fps from gravity',np.sqrt(9.81/2/max(1e-9,-c)).round(0))
