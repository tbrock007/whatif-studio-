"""mix.py out.wav : original walking bass + effects, timed to the gag"""
import json,numpy as np,soundfile as sf,subprocess,sys,os
H=os.path.dirname(os.path.abspath(__file__))+'/../agent_gag1/sfx/'; SR=48000; T=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/timing.json')); END=267/24; N=int(END*SR); mix=np.zeros((N,2))
TC,TH,TL=T['chip'],T['hit'],T['crash']; tv=lambda t:t
def load(f): 
    r=subprocess.run(['ffmpeg','-v','error','-i',H+f,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout; y=np.frombuffer(r,np.float32).astype(float); return y/(abs(y).max()+1e-9)
def rate(y,k): i=np.arange(0,len(y)-1,k); return np.interp(i,np.arange(len(y)),y)
def put(y,t,g,pan=0.,fo=.02):
    y=y.copy(); n=min(len(y),int(fo*SR)); y[-n:]*=np.linspace(1,0,n); i=int(max(0,t)*SR); y=y[:max(0,N-i)]; mix[i:i+len(y),0]+=y*g*np.sqrt((1-pan)/2)*1.41; mix[i:i+len(y),1]+=y*g*np.sqrt((1+pan)/2)*1.41
def bass(f,d,seed=0):
    p=int(SR/f); r=np.random.default_rng(seed); b=np.convolve(r.uniform(-1,1,p+24),np.ones(25)/25,'valid')[:p]; b=b/abs(b).max(); n=int(d*SR); y=np.empty(n)
    for i in range(n): y[i]=b[i%p]; b[i%p]=.4985*(b[i%p]+b[(i+1)%p])
    y=y+.5*np.sin(2*np.pi*f*np.arange(n)/SR)*np.exp(-np.arange(n)/SR*3.2); return y/abs(y).max()
step=load('footstep_leather_shoe_on_carpet.wav'); snap=load('finger_snap.wav'); B=.52; NT=[98.0,116.54,130.81,138.59,98.0,87.31,92.5]
for k in range(7):
    t=TC-B*(7-k)
    if t<-.3: continue
    put(bass(NT[k],B*.98,k),max(0,t),.42); put(bass(NT[k]*[1.122,.944,1.06][k%3],B*.45,k+9),t+B*.5,.24); put(snap,t+B*.5,.20,.3)
for i,t in enumerate(T['steps']): t<TC-.12 and put(step,t,.40,-.1*(i%2))
for t in T['tips']: t<TC-.1 and put(rate(step,1.5),t,.12,.5)
put(load('poker_chips_falling_on_table.wav')[int(.40*SR):],TC,.6); put(step,TC,.35); put(load('shoe_squeak_slide.wav'),TC+.05,.6)
wh=load('whoosh.mp3'); w2=load('a_whoosh.wav'); put(rate(wh,.62),T['cut'][4]-.05,.40); put(rate(wh,.9),T['swing']-.35,.45,.3); put(w2,TH-.18,.5,.3)
hit=load('hit.mp3'); put(hit[:int(.6*SR)],TH-.01,.95,.15,.2); put(load('body_hitting_wood_thud.wav'),TH,.6,.2); put(load('glass_bottle_clink.wav'),TH+.05,.35,.4); put(rate(wh,.8),TH+.12,.30,.4)
put(step,T['land'],.75); put(rate(step,.8),T['land'],.5); put(rate(step,.9),T['land']+.42,.35)
cr=load('wooden_table_crash_smash.wav'); wd=load('body_hitting_wood_thud.wav')
def soft(y,k=9): return np.convolve(y,np.hanning(k)/np.hanning(k).sum(),'same')
put(soft(rate(cr,.62),25),tv(TL),.85,.4); put(rate(load('bag.wav'),.9),tv(TL),.8,.4); put(soft(rate(wd,.7),15),tv(TL)+.02,.6,.4)
for d,k,g in((.09,.8,.40),(.17,1.0,.30),(.27,.72,.26),(.40,1.1,.16)): put(soft(rate(cr,k),13),tv(TL)+d,g,.5); put(soft(rate(wd,k*1.2),9),tv(TL)+d+.04,g*.8,.3)
put(load('coins.wav'),tv(TL)+.22,.42,.4,.3); put(rate(load('coins.wav'),1.12),tv(TL)+.62,.26,-.1,.3)
ch=load('poker_chips_falling_on_table.wav'); r=np.random.default_rng(3)
for i in range(26):
    vz=r.uniform(2.6,5.6); t=TL+(vz+np.sqrt(vz*vz+19.2))/9.8+(0 if i%2 else .25); a=r.uniform(.40,.46); put(rate(ch[int(a*SR):int((a+.12)*SR)],r.uniform(.85,1.35)),tv(t)+r.uniform(-.03,.03),r.uniform(.12,.30),r.uniform(-.3,.7)); put(rate(ch[int(a*SR):int((a+.10)*SR)],r.uniform(1.1,1.5)),tv(t)+r.uniform(.09,.16),r.uniform(.05,.12),r.uniform(-.3,.7))
cl=load('cloth_fabric_tug.wav')[int(.22*SR):int(.50*SR)]; put(cl,T['tug1']-.04,.45,fo=.1); put(cl,T['tug2']-.04,.45,fo=.1)
z=T['zoom']; put(rate(w2,1.1),z-.02,.40); z+=.30; put(bass(98.,1.0,2),z,.60); put(bass(49.,.9,5),z,.45); put(snap,z,.45,.2)
fir=np.exp(-np.arange(int(.35*SR))/SR*16)*np.random.default_rng(1).normal(0,1,int(.35*SR)); fir/=np.sqrt((fir**2).sum())  # room
L=len(fir)+N; wet=np.stack([np.fft.irfft(np.fft.rfft(mix[:,c],L)*np.fft.rfft(np.roll(fir,c*37),L),L)[:N] for c in(0,1)],1); mix=mix+.14*wet; mix=np.tanh(mix*1.1)/1.1; mix[-int(.08*SR):]*=np.linspace(1,0,int(.08*SR))[:,None]; sf.write('/tmp/raw.wav',mix,SR)
subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/raw.wav','-af','alimiter=limit=0.8:level=false,loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000',sys.argv[1]])
