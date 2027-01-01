"""score.py a.mp3 b.wav ... : numbers for what makes these songs work. compares to the ones Brock loves. it cannot judge taste
 dip    : dB between the top and bottom inside a beat (bounce). Rasputin 3.4
 low    : share of energy under 150 Hz
 punch  : how hard the 50-150 Hz band jumps on a beat compared with just before it, dB
 swing  : loudest 2 s minus quietest 2 s after the first 12 s, dB (how big the drop can feel)
 drop   : biggest jump between one bar and the next, dB, and when
 repeat : how much of the song comes back later (0-1), melody band only. a hook needs to come back
 beat   : how strongly the whole mix pulses at the beat rate"""
import sys,subprocess,numpy as np
SR=24000
def load(f):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,'f4').astype(float)
def score(f,bpm=135.):
    y=load(f);y=y/(np.sqrt((y**2).mean())+1e-9);H=480;n=2048;w=np.hanning(n);F=np.array([abs(np.fft.rfft(y[i:i+n]*w))**2 for i in range(0,len(y)-n,H)]);fr=np.fft.rfftfreq(n,1/SR);fps=SR/H
    db=lambda x:10*np.log10(x+1e-9);tot=F.sum(1);lowb=F[:,(fr>=30)&(fr<150)].sum(1);B=60/bpm;k=B*fps
    e=np.convolve(tot,np.ones(3)/3,'same');nb=int(len(e)/k);dip=[];on=e>np.percentile(e,40)
    for b in range(nb):
        q=e[int(b*k):int((b+1)*k)]
        if on[int(b*k):int((b+1)*k)].mean()>.6:dip.append(db(np.percentile(q,90))-db(np.percentile(q,15)))
    L=np.log(np.convolve(lowb,np.ones(3)/3,'same')+1e-3);d=np.maximum(0,L[3:]-L[:-3]);pk=np.sort(d)[-max(1,nb):]
    s2=np.convolve(tot,np.ones(int(2*fps))/int(2*fps),'valid')[int(12*fps):];bar=[tot[int(i*4*k):int((i+1)*4*k)].mean() for i in range(nb//4)];j=int(np.argmax(np.diff(db(np.array(bar)))))+1
    ed=np.geomspace(300,2800,40);C=np.stack([F[:,(fr>=a)&(fr<b)].sum(1) for a,b in zip(ed,ed[1:])],1);C=np.log1p(C);R=np.array([C[int(i*2*k):int(i*2*k)+int(2*k)].mean(0)*0+0 for i in range(1)])
    T=[];m=int(k/2)
    for i in range(nb//4):q=C[int(i*4*k):int(i*4*k)+8*m];T.append(q[:8*m].reshape(8,m,-1).mean(1).ravel()) if len(q)==8*m else None
    T=np.array(T);T=T.reshape(len(T),8,-1);T=(T-T.mean((0,1)));T=T.reshape(len(T),-1);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9;S=T@T.T;np.fill_diagonal(S,-1);rep=np.median(S.max(1))
    o=np.maximum(0,np.diff(np.log(F[:,::4]+1e-3),axis=0)).mean(1);o-=o.mean();a=np.correlate(o,o,'full')[len(o)-1:];beat=max(a[int(k)-1:int(k)+3])/a[0]
    return dict(len=len(y)/SR,dip=np.median(dip),low=lowb.sum()/tot.sum(),punch=4.34*pk.mean(),swing=db(s2.max())-db(s2.min()),drop=np.diff(db(np.array(bar))).max(),at=j*4*B,repeat=rep,beat=beat)
if __name__=='__main__':
    for f in sys.argv[1:]:
        bpm=135.;
        if ':' in f:f,bpm=f.rsplit(':',1)
        print('%-38s'%f[-38:],' '.join('%s %.2f'%(a,b) for a,b in score(f,float(bpm)).items()))
