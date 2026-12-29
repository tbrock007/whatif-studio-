"""mix.py out.wav : bass, reels, jackpot bells and about 900 coin clinks, all made here except the shared effects"""
import json,numpy as np,soundfile as sf,subprocess,sys,os
D=os.path.dirname(os.path.abspath(__file__)); H=D+'/../../agent_gag1/sfx/'; SR=48000; T=json.load(open(D+'/timing.json')); END=T['end']; N=int(END*SR); mix=np.zeros((N,2)); rg=np.random.default_rng(5); C=T['cut']
s=open(D+'/../../agent_gag2/mix.py').read(); exec(s[s.index('def load(f)'):s.index("step=load(")])
def coin(f,d=.16): n=int(d*SR); t=np.arange(n)/SR; return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*q) for k,a,q in((1,1,26),(1.52,.7,34),(2.41,.5,48),(3.9,.3,80)))/2.2
def bell(f,d): n=int(d*SR); t=np.arange(n)/SR; am=(np.sin(2*np.pi*17*t)>-.2)*1.; return sum(a*np.sin(2*np.pi*f*k*t) for k,a in((1,1),(2.76,.5),(5.4,.25)))*(.35+.65*am)/1.8*np.minimum(1,t*60)
step=load('footstep_leather_shoe_on_carpet.wav'); snap=load('finger_snap.wav'); cloth=load('cloth_fabric_tug.wav')[int(.22*SR):int(.50*SR)]; wh=load('whoosh.mp3'); w2=load('a_whoosh.wav'); wd=load('body_hitting_wood_thud.wav'); cr=load('wooden_table_crash_smash.wav'); clk=load('poker_chips_falling_on_table.wav'); cs=load('coins.wav')
NT=[98.,116.54,130.81,138.59,98.,87.31,92.5,98.]; B=.52
for k in range(20):
    t=.05+k*B
    if t<T["burst"]-1.5: put(bass(NT[k%8],B*.98,k),t,.40); put(bass(NT[k%8]*[1.122,.944,1.06][k%3],B*.45,k+9),t+B*.5,.22); put(snap,t+B*.5,.18,.3)
for t in T['steps']: put(step,t,.42)
for i in range(13): put(rate(step,1.15+.1*(i%3)),C[1]+.02+i*.078,.34*(.6+.4*i/13),.5*(-1)**i)       # six men running
put(rate(wh,.7),C[1]-.05,.25)
put(cloth,T['snag'],.5,fo=.1); put(bass(196.,.35,3),T['snag']+.02,.35); put(coin(900,.2),T['snag']+.02,.10); put(cloth,T['tug1']-.03,.5,fo=.1); put(coin(700,.12),T['tug1'],.08)
z=T['tug2']; put(cloth,z-.05,.5,fo=.1); put(rate(wd,1.5),z+.05,.55); put(clk[int(.40*SR):int(.52*SR)],z+.03,.5)
t=z+.10; k=0
while t<T['stops'][2]: put(clk[int(.40*SR):int(.46*SR)],t,.20,.2*(-1)**k); t+=.032+.05*((t-z)/(T['stops'][2]-z))**3; k+=1
for i,t in enumerate(T['stops']): put(rate(wd,1.9),t,.45); put(coin([1046,1318,1568][i],.45),t,.42); put(coin([523,659,784][i],.5),t,.3)
b=T['burst']; put(bell(1480,END-b-2.0)*np.linspace(1,.35,int((END-b-2.0)*SR)),b-.12,.16,.2); put(bell(1865,END-b-2.4)*np.linspace(1,.3,int((END-b-2.4)*SR)),b-.05,.10,-.3)
put(rate(cr,.55),b-.01,.75); put(rate(wd,.5),b,.9); put(rate(wh,.55),b,.5)
n=int((END-b)*SR); u=np.arange(n)/SR; roar=rg.normal(0,1,n); F=np.fft.rfft(roar); fr=np.fft.rfftfreq(n,1/SR); roar=np.fft.irfft(F*np.exp(-((np.log(fr+1)-np.log(3200))/.75)**2),n); roar/=abs(roar).max(); env=np.interp(u,[0,.15,1.2,2.6,3.6,4.6,9],[.3,1,1,.8,.18,.03,0]); put(roar*env,b,.55)
put(cs,b+.05,.5,-.3,.3); put(rate(cs,.85),b+.5,.5,.3,.3); put(rate(cs,1.1),b+1.1,.45,-.2,.3); put(cs,b+1.8,.35,.2,.3)
for i in range(900): t=b+rg.beta(1.5,2.6)*5.4; put(coin(rg.uniform(1700,5200),rg.uniform(.05,.15)),t,rg.uniform(.02,.10),rg.uniform(-.9,.9))
for i,t in enumerate(T['hits']): put(rate(wd,rg.uniform(.8,1.3)),t,.45,rg.uniform(-.5,.5)); i%2 or put(rate(wh,rg.uniform(.9,1.2)),t,.25)
for i,t in enumerate(T['lands']): put(rate(wd,rg.uniform(.6,.9)),t,.5,rg.uniform(-.5,.5)); put(clk,t,.3)
z=C[8]
for t,f in((z+.35,2300),(z+.8,3100),(z+1.25,2700)): put(coin(f,.3),t,.16,rg.uniform(-.6,.6))          # last few stragglers
for k in range(20):                                                    # the strut comes back, he never noticed a thing
    t=z+1.1+k*B
    if t<END-1.25: put(bass(NT[k%8],B*.98,k),t,.36); put(bass(NT[k%8]*[1.122,.944,1.06][k%3],B*.45,k+9),t+B*.5,.20); put(snap,t+B*.5,.16,.3); k>1 and put(step,t,.28)
put(bass(98.,1.0,2),END-1.0,.55); put(bass(49.,.9,5),END-1.0,.4); put(snap,END-1.0,.4,.2)
def radio(id,tempo,g):                                                 # guards and boss are heard over the earpiece
    r=subprocess.run(['ffmpeg','-v','error','-i',f'{D}/../voice/tight/{id}.wav','-af',f'atempo={tempo},highpass=f=320,lowpass=f=3900,acompressor=threshold=-20dB:ratio=5:attack=4:release=90:makeup=8,equalizer=f=1900:t=q:w=1:g=5','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout; y=np.frombuffer(r,np.float32).astype(float); y=np.tanh(y/abs(y).max()*1.9)/.96
    n=int(.07*SR); c=rg.normal(0,1,n)*np.exp(-np.arange(n)/SR*45)*.30; h=rg.normal(0,.010,len(y)); return np.concatenate([c,y+h,c*.8])*g
def say(id,t,tempo=1.,g=.80):
    y=radio(id,tempo,g); i=int(t*SR); n=len(y); e=np.ones(N); f=int(.10*SR); a0,b0=max(0,i-f),min(N,i+n+f); e[a0:b0]=.24; e[a0:a0+f]=np.linspace(1,.24,f); e[b0-f:b0]=np.linspace(.24,1,f); mix[:]*=e[:,None]; VO.append((y,t)); print(id,round(t,2),round(t+n/SR,2))
VO=[]; say('d5',7.25,1.04); say('b3',9.28,1.12); say('d6',11.12,1.20)
for y,t in VO: put(y,t,1.)
mix=np.tanh(mix*.9)/.9; mix[-int(.08*SR):]*=np.linspace(1,0,int(.08*SR))[:,None]; sf.write('/tmp/raw.wav',mix,SR)
subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/raw.wav','-af','alimiter=limit=0.8:level=false,loudnorm=I=-14:TP=-1.5:LRA=11,volume=-2dB','-ar','48000',sys.argv[1]])
