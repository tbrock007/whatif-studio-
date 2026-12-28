"""mix.py out.wav : original walking bass + effects, timed to the gag"""
import numpy as np,soundfile as sf,subprocess,sys,os
H=os.path.dirname(os.path.abspath(__file__))+'/sfx/'; SR=48000; END=70/12; N=int(END*SR); mix=np.zeros((N,2))
TC,F,CUT=1.75,2.17,3.67; TH,TL=F+.46,F+.46+.62; tv=lambda t:t+(1/12 if t>=2.70 else 0)      # one drawing is held on the hit
def load(f): 
    r=subprocess.run(['ffmpeg','-v','error','-i',H+f,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout; y=np.frombuffer(r,np.float32).astype(float); return y/(abs(y).max()+1e-9)
def rate(y,k): i=np.arange(0,len(y)-1,k); return np.interp(i,np.arange(len(y)),y)
def put(y,t,g,pan=0.,fo=.02):
    y=y.copy(); n=min(len(y),int(fo*SR)); y[-n:]*=np.linspace(1,0,n); i=int(max(0,t)*SR); y=y[:max(0,N-i)]; mix[i:i+len(y),0]+=y*g*np.sqrt((1-pan)/2)*1.41; mix[i:i+len(y),1]+=y*g*np.sqrt((1+pan)/2)*1.41
def bass(f,d,seed=0):
    p=int(SR/f); r=np.random.default_rng(seed); b=np.convolve(r.uniform(-1,1,p+24),np.ones(25)/25,'valid')[:p]; b=b/abs(b).max(); n=int(d*SR); y=np.empty(n)
    for i in range(n): y[i]=b[i%p]; b[i%p]=.4985*(b[i%p]+b[(i+1)%p])
    y=y+.5*np.sin(2*np.pi*f*np.arange(n)/SR)*np.exp(-np.arange(n)/SR*3.2); return y/abs(y).max()
step=load('footstep_leather_shoe_on_carpet.wav'); snap=load('finger_snap.wav'); B=.52
for k,(nt) in enumerate([98.0,116.54,130.81]):                         # G, Bb, C ... cut off by the chip
    t=TC-B*(3-k); put(bass(nt,B*.98,k),t,.42); put(bass(nt*[1.122,.944,1.06][k],B*.45,k+9),t+B*.5,.26); put(snap,t+B*.5,.20,.3)
for k in range(1,4): put(step,TC-B*k,.42,-.1*k)
tip=rate(step,1.5)
for k in range(1,7): put(tip,TC-.26*k-.07,.09,.55)
put(load('poker_chips_falling_on_table.wav')[int(.40*SR):],TC,.55); put(step,TC,.35); put(load('shoe_squeak_slide.wav'),TC+.05,.55)
wh=load('whoosh.mp3'); w2=load('a_whoosh.wav'); put(rate(wh,1.15),F-.12,.42); put(w2,TH-.20,.5,.3)
hit=load('hit.mp3'); put(hit[:int(.6*SR)],TH-.01,.95,.25,.2); put(load('body_hitting_wood_thud.wav'),TH,.6,.25); put(load('glass_bottle_clink.wav'),TH+.05,.35,.5); put(rate(wh,.85),tv(TH+.15),.26,.5)
put(step,tv(F+.76),.75); put(rate(step,.8),tv(F+.76),.5)
cr=load('wooden_table_crash_smash.wav'); wd=load('body_hitting_wood_thud.wav')
def soft(y,k=9): return np.convolve(y,np.hanning(k)/np.hanning(k).sum(),'same')
put(soft(rate(cr,.62),25),tv(TL),.85,.4); put(rate(load('bag.wav'),.9),tv(TL),.8,.4); put(soft(rate(wd,.7),15),tv(TL)+.02,.6,.4)
for d,k,g in((.09,.8,.40),(.17,1.0,.30),(.27,.72,.26),(.40,1.1,.16)): put(soft(rate(cr,k),13),tv(TL)+d,g,.5); put(soft(rate(wd,k*1.2),9),tv(TL)+d+.04,g*.8,.3)
put(load('coins.wav'),tv(TL)+.22,.42,.4,.3); put(rate(load('coins.wav'),1.12),tv(TL)+.62,.26,-.1,.3)
ch=load('poker_chips_falling_on_table.wav'); r=np.random.default_rng(3)
for i in range(26):
    vz=r.uniform(2.6,5.2); t=TL+(vz+np.sqrt(vz*vz+16.6))/8.4; a=r.uniform(.40,.46); put(rate(ch[int(a*SR):int((a+.12)*SR)],r.uniform(.85,1.35)),tv(t)+r.uniform(-.03,.03),r.uniform(.12,.30),r.uniform(-.3,.7)); put(rate(ch[int(a*SR):int((a+.10)*SR)],r.uniform(1.1,1.5)),tv(t)+r.uniform(.09,.16),r.uniform(.05,.12),r.uniform(-.3,.7))
cl=load('cloth_fabric_tug.wav')[int(.22*SR):int(.50*SR)]; put(cl,tv(CUT+.50),.42,fo=.1); put(cl,tv(CUT+.78),.42,fo=.1)
z=tv(CUT)+1.52; put(bass(98.,.9,2),z,.60); put(bass(49.,.9,5),z,.45); put(snap,z,.45,.2)                         # button: he has no idea
fir=np.exp(-np.arange(int(.35*SR))/SR*16)*np.random.default_rng(1).normal(0,1,int(.35*SR)); fir/=np.sqrt((fir**2).sum())  # room
L=len(fir)+N; wet=np.stack([np.fft.irfft(np.fft.rfft(mix[:,c],L)*np.fft.rfft(np.roll(fir,c*37),L),L)[:N] for c in(0,1)],1); mix=mix+.14*wet; mix=np.tanh(mix*1.1)/1.1; mix[-int(.08*SR):]*=np.linspace(1,0,int(.08*SR))[:,None]; sf.write('/tmp/raw.wav',mix,SR)
subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/raw.wav','-af','alimiter=limit=0.8:level=false,loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000',sys.argv[1]])
