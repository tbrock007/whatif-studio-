"""mix.py out.wav : episode two's whole soundtrack, timed off plan.py"""
import json,numpy as np,soundfile as sf,subprocess,sys,os
D=os.path.dirname(os.path.abspath(__file__)); E2=D+'/..'; E1=E2+'/../agent_ep1'; sys.path.insert(0,E2); import plan
H=E1+'/../agent_gag1/sfx/'; SR=48000; rg=np.random.default_rng(7); END=plan.END+.25; N=int(END*SR); mix=np.zeros((N,2)); g_=globals()
s=open(E1+'/final/mix.py').read(); g2=open(E1+'/../agent_gag2/mix.py').read(); exec(g2[g2.index('def load(f)'):g2.index("step=load(")]); exec(s[s.index('def coin('):s.index("lay(stereo('/home")])
def lx(n):
    for d in('agent_ep2_sfx','agent_ep1_sfx'):
        f=f'{E2}/../{d}/sfx/{n}.mp3'
        if os.path.exists(f): break
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout; y=np.frombuffer(r,np.float32).astype(float); y=y/(abs(y).max()+1e-9); i=np.nonzero(abs(y)>.05)[0][0]; return y[max(0,i-200):]
def lp(y,f): F=np.fft.rfft(y); fr=np.fft.rfftfreq(len(y),1/SR); return np.fft.irfft(F/np.sqrt(1+(fr/f)**6),len(y))
def bp(y,a,b): return lp(y,b)-lp(y,a)
S=lambda sc,k:plan.ST[sc,k][0]
def world(sc,k,t,a,b,c=None):                                            # when a world time shows up in the edit
    d=plan.ST[sc,k][1]; x=np.linspace(0,1,400)
    if c is None: return S(sc,k)+d*(t-a)/(b-a)
    v=np.interp(x,[p[0] for p in c],[p[1] for p in c]); I=np.cumsum(v); I/=I[-1]; return S(sc,k)+d*float(np.interp((t-a)/(b-a),I,x))
def wind(a,b,g):
    n=int((b-a)*SR); t=np.arange(n)/SR; y=bp(rg.normal(0,1,n),220,900); y/=abs(y).max(); y*=(.6+.4*np.sin(2*np.pi*.45*t+1))*np.minimum(1,t*5)*np.minimum(1,(b-a-t)*6); put(y,a,g)
def tone(f,d,a=60,q=9): u=np.arange(int(d*SR))/SR; return (np.sin(2*np.pi*f*u)+.35*np.sin(6*np.pi*f*u)/3)*np.minimum(1,u*400)*np.where(u<d*.7,1,np.maximum(0,1-(u-d*.7)/(d*.3)))
def ding(t,fs,g):
    for i,f in enumerate(fs): u=np.arange(int(.9*SR))/SR; put((np.sin(2*np.pi*f*u)+.3*np.sin(4*np.pi*f*u))*np.exp(-u*7)*np.minimum(1,u*300),t+i*.085,g,(i-.5)*.2)
def slide(t,f0,f1,d,g): u=np.arange(int(d*SR))/SR; put(np.sin(2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-u*5/d))/SR)*np.minimum(1,u*90)*np.minimum(1,(d-u)*20),t,g)
def pad(a,b,fs,g):
    n=int((b-a)*SR); u=np.arange(n)/SR; y=sum(np.sin(2*np.pi*f*(1+d)*u+i*1.7+2*d*900*np.sin(2*np.pi*5*u)*.02)/(1+.4*i) for i,f in enumerate(fs) for d in(-.003,0,.003)); put(y/abs(y).max()*np.minimum(1,u*1.6)*np.minimum(1,(b-a-u)*2.2),a,g)
def click(t,g=.6,k=1.5): put(rate(step,k),t,g,fo=.05); put(coin(1500,.05),t,.10*g)
# ---- the bomb, beeping for as long as it is awake
v=None
for g in np.arange(0,plan.PULL,1/240):
    x=int(np.ceil(plan.clock_at(g)-1e-6))
    if v is not None and x!=v: put(tone(1870 if g<plan.FAST else 2100,.055),g,.13 if g<plan.FAST else .15)
    v=x
put(tone(1870,.055),.02,.16); put(tone(1870,.16),plan.REPLUG+.45,.42)
t=S('closet',9)+.02; dt=.20
while t<plan.BOOM-.03: put(tone(1870+420*(t-S('closet',9)),.045),t,.20); t+=dt; dt=max(.045,dt*.88)
# ---- music
trem(0,S('lobby',1),[233.1,246.9,349.2],.045); sting(.0,.55)
strut(S('lobby',1)+.02,S('lobby',4)+.15,.80); wind(S('lobby',1),S('closet',3)+.1,.30); wind(S('closet',4),S('closet',4)+.02,.0)
trem(S('lobby',5),S('lobby',5)+1.6,[392.,415.3,587.3],.05); trem(S('dining',2),S('dining',3),[587.3,622.3,880.],.05); strut(S('dining',3)+.02,S('closet',6)-.02,.85); trem(S('closet',6),S('lounge',0),[293.7,311.1,440.],.03)
for k in range(4): put(bass([73.42,0,77.78,69.3][k] or 73.42,.5,k+3),S('lounge',0)+k*.40,.42)
trem(S('lounge',0)+.2,S('lounge',1)+.38,[293.7,311.1,466.2],.045)
strut(S('lounge',2)+.12,S('closet',7)-.02,.95); trem(S('closet',7),plan.PULL,[349.2,370.,523.3],.035); trem(S('lounge',4),plan.PULL,[698.5,740.],.05)
pad(S('lounge',5)+.55,S('closet',8)+2.6,[174.6,261.6,349.2,440.,523.3],.10); pad(S('closet',8)+2.4,S('lounge',6)+.2,[196.,293.7,392.,493.9,587.3],.10); strut(S('lounge',7)+.05,plan.REPLUG-.1,.75)
strut(plan.BOOM+1.25,S('outside',1)+.25,1.0); sting(plan.VT('g3')+.74,.95)
# ---- lobby and stairs
for k in(0,1): put(step,S('lobby',1)+.50+.52*k,.45)
put(rate(wd,1.1),S('lobby',1)+.40,.55,-.2)
for k in range(3): put(step,S('lobby',2)+.15+.52*k,.5)
def st(t): return world('lobby',3,t,1.6,3.5) if t<3.5 else world('lobby',4,t,3.5,5.07)
for k in range(4,11): t=st(k*.44); put(step,t,.42) if t>S('lobby',3) else 0; t+=.12; (put(rate(wd,1.5),t,.38,.2),put(rate(clink,.8),t+.03,.16,.2)) if S('lobby',3)<t<S('lobby',4)+.5 else 0
for k in range(3): put(cloth,st(4.55)-.40+k*.13,.35,fo=.05)
put(rate(squeak,1.2),st(4.55)-.05,.35); T6=4.659; C6=[(0,1.2),(.25,.8),(.45,.45),(.75,.5),(1,1.2)]; put(lx('stairs'),st(4.72),.85,.0,fo=.5)
hits=[5.079,5.208,5.317,5.417]
for i,h in enumerate(hits): t=world('lobby',5,h,T6,T6+1.35,C6); put(rate(wh,.9),t-.10,.22,(-1)**i*.4); put(lx('punch'),t-.01,.75,(-1)**i*.35); put(rate(hit,.9+.08*i),t,.5,(-1)**i*.3)
for i,h in enumerate((6.25,6.396,6.467,6.55)): t=S('lobby',6)+h-T6-1.05; put(rate(wd,.62+.09*i),t,.85,(-1)**i*.4)
put(rate(clink,.6),S('lobby',6)+1.15,.3,.5); put(cr[:int(.7*SR)],S('lobby',6)+1.05,.25,.5)
# ---- the soup
o=S('dining',0); put(rate(cr,1.1)[:int(.7*SR)],o+.12,.40,-.5); put(rate(wd,.7),o+.12,.8,-.4); n=int(.9*SR); y=bp(rg.normal(0,1,n),90,420); put(y/abs(y).max()*(.6+.4*np.sign(np.sin(2*np.pi*17*np.arange(n)/SR))),o+.2,.30)
C1=[(0,.9),(.22,.7),(.42,.55),(.7,.7),(1,1.3)]; W=lambda t:world('dining',1,t,.85,2.6,C1); put(rate(wd,.8),W(.95),.9,-.3); put(clink,W(.96),.4); put(rate(wh,.55),W(1.0),.5); slide(W(1.02),500,1150,W(1.60)-W(1.02),.07); put(lx('splash'),W(1.62)-.05,1.05)
for i,t in enumerate((1.96,2.08)): put(rate(hit,.8),W(t),.45,.4); put(rate(wd,.7+.1*i),min(W(t+.50),S('dining',2)-.05),.8,.5)
put(lx('spark'),S('dining',2)+.02,.75); put(rate(lx('spark'),1.2),S('dining',2)+.75,.35,.3); o=S('dining',3); put(rate(lx('splash'),1.7)[:int(.35*SR)],o+.30,.22); put(lx('slurp'),o+.68,.6); put(lx('gulp_a'),o+.95,.6); put(clink,o+1.75,.16)
# ---- lights
o=S('lounge',0)
for i in range(4): [put(rate(step,1.05+.05*i),o+.12+.44*k+.09*i,.16+.05*k,(-1)**i*.5) for k in range(4)]
u=plan.ST['lounge',1][0]+.40; click(u,.9); slide(u,420,60,.35,.16); o=S('dark',0); PH=[(.78,-.4),(.98,.4),(1.14,0),(1.32,.5),(1.50,-.5),(1.66,.2)]
for i,(t,p) in enumerate(PH): put(rate(wh,1.1),o+t-.16,.35,-p); put(rate(lx('punch'),.86+.07*i),o+t-.01,1.05,p); put(hit,o+t,.55,p); put(rate(wd,.6+.08*i),o+t+.30,.55,p)
put(clink,o+1.36,.3,.5); put(cr[:int(.6*SR)],o+1.72,.35,.2); o=S('lounge',2); click(o+.01,.9); slide(o+.01,120,440,.2,.08); put(rate(wd,.55),o+.32,.6,.3)
for k in range(2): put(step,S('lounge',3)+.25+.45*k,.45)
click(plan.PULL,1.0); slide(plan.PULL+.01,1900,70,.75,.22); o=S('lounge',5); click(o+.42,.7); ding(o+.62,(784.,1174.7),.20); ding(S('lounge',6)+.33,(1318.5,1046.5),.24); o=S('lounge',7); click(o+.88,.6); put(cloth,o+1.1,.25,fo=.05); click(plan.REPLUG,1.0)
# ---- boom
i0,i1=int((plan.BOOM-.10)*SR),int(plan.BOOM*SR); mix[i0:i1]*=.05
bm=lx('boom'); put(bm,plan.BOOM-.01,1.25,fo=.8); put(rate(bm,.6),plan.BOOM,.7,fo=1.); put(cr,plan.BOOM+.35,.35,.4)
for i,(t,p) in enumerate(((.9,-.5),(1.25,.6),(1.6,-.2),(2.0,.4))): put(rate(wd,.6+.13*i),plan.BOOM+t,.35,p)
for k in range(5): put(step,S('outside',0)+.2+.5*k,.4)
fi=lx('fire'); put(fi,S('outside',0)+1.3,.35,fo=.4); put(fi,S('outside',1),.45,fo=.3); wind(S('outside',0),S('outside',0)+.5,.25); wind(S('outside',1),END,.22); o=S('outside',1); slide(o+.42,190,330,.38,.05); put(rate(wd,.6),o+.84,1.0); put(rate(cr,.9)[:int(.4*SR)],o+.85,.22); put(rate(wd,1.1),o+1.02,.35)
# ---- voices
F={'radio':'highpass=f=320,lowpass=f=3900,acompressor=threshold=-20dB:ratio=5:attack=4:release=90:makeup=8,equalizer=f=1900:t=q:w=1:g=5','room':'highpass=f=100,acompressor=threshold=-20dB:ratio=4:attack=4:release=120:makeup=6','door':'highpass=f=140,lowpass=f=5200,acompressor=threshold=-20dB:ratio=4:attack=4:release=120:makeup=6,equalizer=f=420:t=q:w=1:g=3'}
VO=[]
for id,(sc,k,off,tp) in plan.VO.items():
    kind='radio' if id=='b1' else 'door' if id in('d3','d7') else 'room'; t=plan.VT(id); r=subprocess.run(['ffmpeg','-v','error','-i',f'{E2}/voice/tight/{id}.wav','-af',f'atempo={tp},'+F[kind],'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout; y=np.frombuffer(r,np.float32).astype(float); y=y/abs(y).max(); pre=0
    if kind=='radio': y=np.tanh(y*1.9)/.96; n=int(.07*SR); c=rg.normal(0,1,n)*np.exp(-np.arange(n)/SR*45)*.26; y=np.concatenate([c,y+rg.normal(0,.009,len(y)),c*.8]); pre=.07
    if id=='d9': m=int((plan.BOOM-t)*SR); y=y[:m]
    n=len(y); i=int((t-pre)*SR); f_=int(.09*SR); a0,b0=max(0,i-f_),min(N,i+n+f_); e=np.ones(N); dk=.34 if id not in('d1','d6') else .25; e[a0:b0]=dk; e[a0:a0+f_]=np.linspace(1,dk,f_); e[b0-f_:b0]=np.linspace(dk,1,f_)
    if id=='d9': e[int(plan.BOOM*SR)-200:]=1
    mix*=e[:,None]; VO.append((y*{'d1':.72,'d6':.72,'g3':.95}.get(id,.92),t-pre))
for y,t in VO: put(y,t,1.)
json.dump(sorted([(i,plan.VT(i),plan.VO[i][3]) for i in plan.VO],key=lambda e:e[1]),open(D+'/voices.json','w'))
mix=np.tanh(mix*.9)/.9; mix[-int(.12*SR):]*=np.linspace(1,0,int(.12*SR))[:,None]; sf.write('/tmp/raw2.wav',mix,SR)
subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/raw2.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11,volume=0.2dB,alimiter=limit=0.82:level=false','-ar','48000',sys.argv[1]]); print('END',END)
