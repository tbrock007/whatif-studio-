"""mix.py out.wav : the whole episode's sound. Scenes: chip, sneeze, slots, martini, lunch"""
import json,numpy as np,soundfile as sf,subprocess,sys,os
D=os.path.dirname(os.path.abspath(__file__)); E1=D+'/..'; H=E1+'/../agent_gag1/sfx/'; X=E1+'/../agent_ep1_sfx/sfx/'; SR=48000; rg=np.random.default_rng(7)
LEN=[250/24,211/24,380/24,329/24,214/24]; T0=np.cumsum([0]+LEN); END=float(T0[-1]); N=int(END*SR); mix=np.zeros((N,2)); tm={s:json.load(open(f'{E1}/{s}/timing.json')) for s in('sneeze','martini','lunch')}
s=open(E1+'/../agent_gag2/mix.py').read(); exec(s[s.index('def load(f)'):s.index("step=load(")]); load_=load
def lx(n):
    r=subprocess.run(['ffmpeg','-v','error','-i',X+n+'.mp3','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout; y=np.frombuffer(r,np.float32).astype(float); y=y/(abs(y).max()+1e-9); i=np.nonzero(abs(y)>.05)[0][0]; return y[max(0,i-200):]
def stereo(f,a,b):
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout; y=np.frombuffer(r,np.float32).astype(float).reshape(-1,2); return y[int(a*SR):int(b*SR)]
def lay(y,t,g=1.): i=int(t*SR); y=y[:N-i]; f=int(.02*SR); y=y.copy(); y[-f:]*=np.linspace(1,0,f)[:,None]; mix[i:i+len(y)]+=y*g
def lp(y,f): F=np.fft.rfft(y); fr=np.fft.rfftfreq(len(y),1/SR); return np.fft.irfft(F/np.sqrt(1+(fr/f)**6),len(y))
def coin(f,d=.16): n=int(d*SR); t=np.arange(n)/SR; return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*q) for k,a,q in((1,1,26),(1.52,.7,34),(2.41,.5,48),(3.9,.3,80)))/2.2
step=load('footstep_leather_shoe_on_carpet.wav'); snap=load('finger_snap.wav'); cloth=load('cloth_fabric_tug.wav')[int(.22*SR):int(.50*SR)]; wh=load('whoosh.mp3'); w2=load('a_whoosh.wav'); wd=load('body_hitting_wood_thud.wav'); cr=load('wooden_table_crash_smash.wav'); clink=load('glass_bottle_clink.wav'); squeak=load('shoe_squeak_slide.wav'); hit=load('hit.mp3')[:int(.6*SR)]
B=.52; NT=[98.,116.54,130.81,138.59,98.,87.31,92.5,98.]
def strut(a,b,g=1.):
    for k in range(int((b-a)/B)): t=a+k*B; put(bass(NT[k%8],B*.98,k),t,.40*g); put(bass(NT[k%8]*[1.122,.944,1.06][k%3],B*.45,k+9),t+B*.5,.22*g); put(snap,t+B*.5,.18*g,.3)
def sting(t,g=1.): put(bass(98.,1.0,2),t,.6*g); put(bass(49.,.9,5),t,.45*g); put(snap,t,.42*g,.2)
def trem(a,b,fs,g):                                                    # nervous strings
    n=int((b-a)*SR); t=np.arange(n)/SR; y=sum(np.sin(2*np.pi*f*t+3*np.sin(2*np.pi*5.5*t)*.15+i)+.4*np.sin(4*np.pi*f*t+i) for i,f in enumerate(fs))/len(fs); y*=(.62+.38*np.sin(2*np.pi*11*t))*np.minimum(1,t*3)*np.minimum(1,(b-a-t)*12); put(y,a,g)
lay(stereo('/home/claude/out/Agent gag 2.mp4',0,LEN[0]),0,.92); lay(stereo('/tmp/slots.wav',0,LEN[2]),T0[2],1.05)
# ---- sneeze
o=T0[1]; z=tm['sneeze']; strut(o+.02,o+z['cut'][1]+.1)
for k in range(3): put(step,o+.12+k*.52,.42)
for k in(0,1): put(coin([1800,2100][k],.06),o+z['tick']+k*.16,.10)
trem(o+z['cut'][1],o+z['sneeze'],[466.,493.9,698.5],.12)
for i in range(9): put(rate(step,1.2+.1*(i%3)),o+z['cut'][1]+.35+i*.095,.24+.02*i,.6*(-1)**i)
; put(rate(wh,.8),o+z['hit']-.32,.6,-.3); put(lx('punch'),o+z['hit']-.01,1.05,.2); put(hit,o+z['hit'],.6,.2); put(rate(wh,.62),o+z['hit']+.25,.35,.4)
put(rate(wh,.9),o+z['cut'][3],.35,.4); put(rate(wd,.7),o+z['land2'],.95,.3); put(rate(wd,.9),o+z['land2']+.16,.4,.4)
put(rate(wh,1.1),o+z['bonk']-.22,.4); put(rate(wd,1.7),o+z['bonk'],.9); put(hit,o+z['bonk']+.01,.65); put(coin(1244,.5),o+z['bonk']+.02,.12); put(rate(wh,.7),o+z['bonk']+.12,.4,-.4); put(rate(wd,.65),o+z['land1'],.95,-.4)
put(cloth,o+z['wipe']-.35,.4,fo=.1); put(cloth,o+z['wipe'],.3,fo=.1); strut(o+z['cut'][5]+.25,o+LEN[1]-.05,.9)
for t in z['walk']: put(step,o+t,.5)
e=np.ones(N); i0,i1=int((o+z['sneeze']-1.0)*SR),int((o+z['hit']-.03)*SR); e[i0:i1]=.16; r_=int(.12*SR); e[i0-r_:i0]=np.linspace(1,.16,r_); mix*=e[:,None]
sn=lx('sneeze_c'); put(sn,max(0,o+z['sneeze']+.05-abs(sn).argmax()/SR),1.35)
# ---- martini
o=T0[3]; z=tm['martini']
for t in z['steps']: put(step,o+t,.42)
for k in range(12):                                                    # slow poison bass
    t=o+.05+k*B
    if t<o+z['slip']-.1: put(bass([73.42,0,77.78,0][k%4] or 73.42,B*.9,k+3),t,.42 if k%2==0 else .16)
trem(o+1.75,o+4.45,[293.7,311.1],.035); trem(o+4.6,o+z['slip'],[587.3,622.3,880.],.05)
for k in range(3): put(step,o+4.62+k*.42,.30,-.5)
put(cloth,o+z['no']-.05,.35,fo=.1); put(coin(2600,.25),o+z['slip']-.02,.30); put(rate(squeak,1.1),o+z['slip'],.8); put(rate(wh,.55),o+z['fly'],.55)
n=int((z['splash']-z['fly'])*SR); u=np.arange(n)/SR; put(np.sin(2*np.pi*np.cumsum(900-430*(u/u[-1])**1.2)/SR)*np.minimum(1,u*8)*(.8+.2*np.sin(2*np.pi*6*u)),o+z['fly'],.13)      # falling slide whistle
for k in range(4): put(rate(wd,.45),o+z['fly']+.18+k*.38,.40)              # slow motion heartbeat
put(rate(wd,.7),o+z['fly']+.92,.75,-.5); put(cr[:int(.8*SR)],o+z['fly']+1.0,.18,-.5); put(lx('gasp'),o+z['splash']-.75,.55); put(lx('splash'),o+z['splash']-.06,1.0); put(clink,o+z['splash']+.35,.4,-.4); gu=np.arange(int(.17*SR))/SR; put(np.sin(2*np.pi*np.cumsum(190+520*(gu/.17)**2.2)/SR)*np.sin(np.pi*gu/.17)**.6,o+z['gulp']-.05,.55); put(lx('gulp_a'),o+z['gulp']-.3,.7)
trem(o+z['shit']-.15,o+z['slam']-.30,[233.1,246.9,349.2],.06); put(rate(wh,.6),o+z['slam']-.42,.5,-.1); put(lx('facetable'),o+z['slam']-.02,1.1,-.1); put(rate(wd,.6),o+z['slam'],.9); put(clink,o+z['slam']+.05,.25)
put(cloth,o+z['grab']-.2,.35,fo=.1); put(rate(step,1.4),o+z['grab'],.4); strut(o+z['slam']+.75,o+LEN[3]-.02,.95)
# ---- lunch
o=T0[4]; z=tm['lunch']; strut(o+.03,o+1.62,.9)
for t in z['steps']: put(step,o+t,.45)
put(rate(wd,1.4),o+z['put'],.5); put(lx('latch'),o+z['open']-.22,.9)
for i,f in enumerate((523.3,659.3,784.,1046.5,1318.5)): n=int(1.5*SR); u=np.arange(n)/SR; put((np.sin(2*np.pi*f*u)+.4*np.sin(4*np.pi*f*u))*np.exp(-u*2.2)*np.minimum(1,u*60),o+z['open']+.18+i*.055,.10,(i-2)*.3)      # heavenly glow, it's lunch
put(cloth,o+z['reach']-.1,.35,fo=.1); put(lx('bite'),o+z['bite']-.10,1.0); strut(o+z['cut'][3]+.3,o+z['cut'][4]+.55,.6)
for k,d in enumerate((.02,.20,.38,.56)): put(rate(cloth,1.1+.1*k),o+z['guys']+d,.35-.05*k,-.2,fo=.05); put(rate(wd,1.5+.1*k),o+z['guys']+d,.18-.03*k,-.2)
sting(END-1.02)
# ---- voices
VO=[]
def voice(id,t,tempo=1.,g=.85,kind='radio'):
    f={'radio':'highpass=f=320,lowpass=f=3900,acompressor=threshold=-20dB:ratio=5:attack=4:release=90:makeup=8,equalizer=f=1900:t=q:w=1:g=5','room':'highpass=f=90,acompressor=threshold=-20dB:ratio=4:attack=4:release=120:makeup=6','stuck':'lowpass=f=650,volume=8dB'}[kind]
    r=subprocess.run(['ffmpeg','-v','error','-i',f'{E1}/voice/tight/{id}.wav','-af',f'atempo={tempo},'+f,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout; y=np.frombuffer(r,np.float32).astype(float); y=y/abs(y).max()
    if kind=='radio': y=np.tanh(y*1.9)/.96; n=int(.07*SR); c=rg.normal(0,1,n)*np.exp(-np.arange(n)/SR*45)*.26; y=np.concatenate([c,y+rg.normal(0,.009,len(y)),c*.8]); t-=.07
    n=len(y); i=int(max(0,t)*SR); f_=int(.10*SR); a0,b0=max(0,i-f_),min(N,i+n+f_); e=np.ones(N); dk=.30 if kind!='stuck' else .5; e[a0:b0]=dk; e[a0:a0+f_]=np.linspace(1,dk,f_); e[b0-f_:b0]=np.linspace(dk,1,f_); mix[:]*=e[:,None]; VO.append((id,max(0,t)+(.07 if kind=='radio' else 0),tempo,y*g,max(0,t)))
voice('d1',.22,1.15); voice('b1',3.02,1.22); voice('d2',6.85,1.02,.95)
o=T0[1]; voice('d3',o+4.32,1.05); voice('b2',o+5.70,1.28); voice('d4',o+7.80,1.12)
o=T0[3]; voice('b4',o+tm['martini']['talk'],1.,.95,'room'); voice('b5',o+tm['martini']['shit'],1.,1.,'room')
o=T0[4]; voice('d7',o+3.05,.95,.95); voice('g1',o+tm['lunch']['guys'],1.,.95,'stuck')
for id,t,tp,y,ts in VO: put(y,ts,1.)
SL=[('d5',7.25,1.04),('b3',9.28,1.12),('d6',11.12,1.20)]; ev=[(id,float(t),tp) for id,t,tp,_,_ in VO]+[(i,float(T0[2]+t+.07),p) for i,t,p in SL]; json.dump(sorted(ev,key=lambda e:e[1]),open(D+'/voices.json','w'))
mix=np.tanh(mix*.9)/.9; mix[-int(.06*SR):]*=np.linspace(1,0,int(.06*SR))[:,None]; sf.write('/tmp/raw.wav',mix,SR)
subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/raw.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=9,volume=1.4dB,alimiter=limit=0.82:level=false','-ar','48000',sys.argv[1]]); print('END',END,[round(float(t),2) for t in T0])
