"""action.py : the action IS the drum. cups, feet or anything else played on the beat grid, louder than the song.
hits are (beat, gain, kind, pan). big hits ring; fast ones are dry so the roll stays clear"""
import numpy as np,glob,os,subprocess,soundfile as sf
from pedalboard import Pedalboard,Reverb,Limiter,Compressor,HighpassFilter,LowpassFilter,PeakFilter
SR=48000;E=os.path.dirname(os.path.abspath(__file__))+'/../../episodes';rg=np.random.default_rng(7)
def rd(n,rate=1.,d=None):
    f=sorted(glob.glob(f'{E}/*/sfx/{n}.*'))[0];y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,'f4').astype(float);y/=abs(y).max()+1e-9
    y=y[max(0,np.nonzero(abs(y)>.08)[0][0]-60):];i=np.arange(0,len(y)-1,rate);y=np.interp(i,np.arange(len(y)),y)
    if d:y=y[:int(d*SR)].copy();n=int(.04*SR);y[-n:]*=np.linspace(1,0,n)
    return y
def modal(fs,d,click=.5,cf=3000):
    t=np.arange(int(d*SR))/SR;y=sum(a*np.sin(2*np.pi*f*t*(1+.25*np.exp(-t*60)))*np.exp(-t*q) for f,a,q in fs);n=rg.normal(0,1,len(t))*np.exp(-t*220);k=np.exp(-np.arange(60)*cf/SR);return y+click*np.convolve(n,k/k.sum(),'same')*3
def lay(*q):
    N=max(len(a) for a,_ in q);o=np.zeros(N)
    for a,g in q:o[:len(a)]+=a*g
    return o/abs(o).max()
def kit():
    wood=lambda k=1.:modal(((92*k,1.,16),(187*k,.8,24),(341*k,.5,34),(628*k,.35,50),(1130*k,.2,70)),.5,.6)
    thud=rd('body_hitting_wood_thud',1.,.5);step=rd('footstep_leather_shoe_on_carpet',1.,.3);sl=rd('splash',1.4,.35)
    K={}
    K['cup']=lay((wood(1.),1.),(rd('body_hitting_wood_thud',1.25,.4),.7),(sl,.22))                          # full cup down on a wooden bar
    K['cup2']=lay((wood(1.22),1.),(rd('body_hitting_wood_thud',1.55,.3),.5),(sl,.14));K['cup3']=lay((wood(1.45),1.),(rd('body_hitting_wood_thud',1.8,.25),.4))
    K['boom']=lay((modal(((46,1.,5),(58,.6,7),(92,.5,12)),1.3,.3),1.),(wood(.8),.8),(thud,.8),(sl,.3))      # the big one
    K['foot']=lay((modal(((78,1.,20),(150,.7,30),(290,.3,45)),.4,.5,1800),1.),(rd('body_hitting_wood_thud',.9,.35),.5),(step,.5))
    K['foot2']=lay((modal(((98,1.,24),(190,.6,34),(380,.3,50)),.3,.6,2400),1.),(step,.7))
    K['tap']=lay((modal(((420,.6,70),(900,.4,90)),.12,1.,5000),1.),(rd('footstep_leather_shoe_on_carpet',1.7,.12),.6))
    def crowd(n,sp=.035):                                                                                    # n people landing almost together
        o=np.zeros(int(.75*SR))
        for i in range(n):
            a=np.interp(np.arange(0,len(K['foot'])-1,rg.uniform(.8,1.3)),np.arange(len(K['foot'])),K['foot']);j=int(abs(rg.normal(0,sp))*SR);o[j:j+len(a)]+=a[:len(o)-j]*rg.uniform(.5,1)
        return o/abs(o).max()
    K['feet3']=crowd(3,.018);K['feet30']=crowd(14,.022);K['feet400']=lay((crowd(40,.028),1.),(K['boom'],.55))
    return K
def play(song,hits,B,out,duck=.45,act=1.,room=None,songg=1.,lufs_drive=2.,auto=((0,1.),)):
    """hits over a finished song. the song leans out of the way of every hit. auto = (beat, song level) points : THIS is what makes the drop feel big"""
    y,_=sf.read(song);N=len(y);bt=np.arange(N)/SR/B;ab=np.array([q[0] for q in auto],float);ag=np.array([q[1] for q in auto],float);y=y*(songg*np.interp(bt,ab,ag))[:,None];K=kit();dry=np.zeros((N,2));wet=np.zeros((N,2));env=np.ones(N)
    for b,g,k,p in hits:
        a=K[k];i=int(b*B*SR);a=a[:max(0,N-i)];
        if not len(a):continue
        v=np.stack([a*np.sqrt((1-p)/2),a*np.sqrt((1+p)/2)],1)*1.41*g;dry[i:i+len(a)]+=v;wet[i:i+len(a)]+=v*(1. if k in('boom','feet400') else .35)
        n=min(int(.16*SR),N-i);e=1-duck*min(1,g)*np.exp(-np.arange(n)/SR*16);env[i:i+n]=np.minimum(env[i:i+n],e)
    w=Pedalboard([HighpassFilter(140),Reverb(room_size=.78,damping=.45,wet_level=1.,dry_level=0.,width=1.)])(wet.T.astype('f4'),SR).T
    o=y*env[:,None]+(dry+w*.42)*act
    if room is not None:n=min(N,len(room));o[:n]+=room[:n]
    o=Pedalboard([Compressor(-7,1.6,12,90),Limiter(-1.2,70)])((o*lufs_drive/2).T.astype('f4'),SR).T;sf.write(out,o,SR);return o
def murmur(d,g,f=40,seed=3):
    r=np.random.default_rng(seed);n=int(d*SR);y=np.convolve(r.normal(0,1,n),np.ones(f)/f,'same');x=np.arange(n)/SR;y*=.7+.3*np.sin(x*7.3)*np.sin(x*4.1+1);y/=abs(y).max();return np.stack([y,np.roll(y,900)],1)*g
