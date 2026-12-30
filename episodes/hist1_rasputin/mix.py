"""mix.py out.wav : song edited on the beat grid, effects on the action, narrator on top"""
import subprocess,numpy as np,soundfile as sf,sys,os
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D);import plan
SR=48000;B=plan.B;N=int((plan.END+.02)*SR);mix=np.zeros((N,2));P=D+'/..'
def rd(f,ch=1,af=None):
    r=subprocess.run(['ffmpeg','-v','error','-i',f]+(['-af',af] if af else [])+['-f','f32le','-ac',str(ch),'-ar',str(SR),'-'],capture_output=True).stdout;y=np.frombuffer(r,np.float32).astype(float);return y.reshape(-1,2) if ch==2 else y
def fx(n,trim=True):
    for f in(f'{P}/hist1_sfx/sfx/{n}.mp3',f'{P}/agent_ep1_sfx/sfx/{n}.mp3',f'{P}/agent_ep2_sfx/sfx/{n}.mp3',f'{P}/agent_gag1/sfx/{n}'):
        if os.path.exists(f):y=rd(f);break
    y=y/(abs(y).max()+1e-9)
    if trim:y=y[max(0,np.nonzero(abs(y)>.06)[0][0]-150):]
    return y
def rate(y,k):i=np.arange(0,len(y)-1,k);return np.interp(i,np.arange(len(y)),y)
def put(y,t,g,pan=0.,fo=.02,d=None):
    y=y.copy();y=y[:int(d*SR)] if d else y;n=min(len(y),int(fo*SR));y[-n:]*=np.linspace(1,0,n);i=int(max(0,t)*SR);y=y[:max(0,N-i)];mix[i:i+len(y),0]+=y*g*np.sqrt((1-pan)/2)*1.41;mix[i:i+len(y),1]+=y*g*np.sqrt((1+pan)/2)*1.41
m=rd(P+'/hist1_music/music.mp3',2);m/=abs(m).max()
for v,s,l in plan.SONG:
    a=int(round(s*B*SR));n=int(round(l*B*SR));f=int(.012*SR);seg=m[a-f if a>=f else 0:a+n].copy()
    if a>=f:seg[:f]*=np.linspace(0,1,f)[:,None]
    seg[-f:]*=np.linspace(1,0,f)[:,None];i=int(round(v*B*SR))-(f if a>=f else 0);g=1.55 if v==0 else 1.;j=max(0,i);seg=seg[j-i:][:N-j];mix[j:j+len(seg)]+=seg*.62*g
S=lambda k,b=0:(plan.ST[k]+b)*B
for t0,d,g in((S('s13'),.62,.18),(S('s18'),1.72,.55),(S('s20')+1.02,.45,.40),(S('s7')+.08,.35,.6),(S('s35')+.05,.5,.7)):
    a=int(t0*SR);n=int(d*SR);e=np.full(n,g);k=int(.10*SR);e[-k:]=np.linspace(g,1,k);mix[a:a+n]*=e[:,None]
gun,ice,pap,flip,gav,reg,pro,sta,pour,door=[fx(n) for n in('gun','ice','paper','flip','gavel','register','projector','stamp','pour','door')]
bite,gulp,thud,cr,step=fx('bite'),fx('gulp_a'),fx('body_hitting_wood_thud.wav'),fx('wooden_table_crash_smash.wav'),fx('footstep_leather_shoe_on_carpet.wav');spl=fx('splash');gasp=fx('gasp');wh=fx('whoosh.mp3')
for k in('h2','h3','h4'):put(rate(pap,1.1),S(k)-.10,.30)
for i in range(3):put(rate(flip,1.2+.1*i),S('h2')+.35+.25*i,.35,(-.4,0,.4)[i])
for i in range(12):put(rate(step,1.5+.04*i),S('h3')+.06*i+.12,.34,(i%4-1.5)*.35)
put(bite,S('h4')+.30,.75);[put(rate(bite,1.25),S('h4')+.85+.42*i,.22) for i in range(3)]
put(rate(wh,.6),S('s1')-.55,.5);put(rate(thud,.6),S('s1'),.8)
for i in range(6):put(rate(flip,.8+.08*i),S('s1')+.05+.11*i,.32,(-1)**i*.5)
for k in('s2','s3','s4','s10','s11','s14','s16','s19','s25b','s26','s28','s29','s30'):put(pap,S(k)-.09,.34)
put(door,S('s5')+.02,.6);put(bite,S('s7')+.12,.95);put(pour,S('s8')+.05,.75,d=.85);put(gulp,S('s9')+.02,.9);put(gulp,S('s9')+.42,.7)
put(fx('glass_bottle_clink.wav'),S('s10')+.9,.3,-.4);put(gasp,S('s11')+.35,.5)
put(gun,S('s13'),1.25,fo=.3);put(rate(thud,.65),S('s13')+.50,1.0);put(rate(cr,1.2),S('s13')+.52,.25,d=.5)
for b in(0,.5,1,1.5):put(rate(thud,.42),S('s15',b),.6)
put(rate(wh,.8),S('s15',1.62)-.2,.55);put(rate(sta,.7),S('s15')+.72,.7);put(rate(wh,.9),S('s16')+.05,.4)
for i in range(9):put(rate(step,1.15),S('s17')+.19*i,.6,(-1)**i*.3)
for i in range(4):put(rate(gun,1+.05*(i%2)),S('s18',i),.95,.35,fo=.2,d=.6)
for i in range(3):put(rate(pap,1.5),S('s19',i),.35);put(rate(sta,1.2),S('s19',i)+.03,.45)
put(rate(wh,.55),S('s20')+.12,.6);h=S('s20')+.12+np.sqrt(4.2/4.9);put(spl,h-.04,1.1);put(ice,h-.02,.8)
put(rate(ice,.7),S('s21')+.3,.12);n=int(6*B*SR);rg=np.random.default_rng(2);hum=np.cumsum(rg.normal(0,1,n));hum-=np.linspace(hum[0],hum[-1],n);hum/=abs(hum).max();put(hum*.5+.25*np.sin(2*np.pi*60*np.arange(n)/SR),S('s22'),.05)
put(rate(flip,.9),S('s22')+.55,.3);put(rate(wh,.55),S('s23')-.6,.6);put(sta,S('s23',1),1.2);put(rate(thud,.8),S('s23',1),.7)
for i in range(3):put(rate(sta,1.35),S('s24',i),.55,(.2,-.2,0)[i])
put(rate(thud,.5),S('s25'),.6);put(rate(wh,.5),S('s25',1),.3);put(rate(pap,.8),S('s25b')+.75,.4,-.3)
for i in range(4):put(rate(flip,1+.1*i),S('s26',i),.4,(-.5,.5,-.5,.5)[i])
put(rate(wh,.6),S('s27')+.2,.5);put(rate(thud,.55),S('s27',2),.9);put(reg,S('s28',2),.6);put(pro,S('s29')+.05,.42,fo=.3,d=1.7);put(gasp,S('s30')+.05,.4);put(rate(cr,1.5),S('s30')+.75,.22,d=.4)
gb=gav[:int(.42*SR)];put(gb,S('s31',.5),1.0);put(gb,S('s31',1.5),1.1);put(reg,S('s32'),.8);[put(rate(flip,1.3),S('s32')+.2*i,.2,(-1)**i*.6) for i in range(7)]
put(pro,S('s33'),.3,fo=.4,d=2.6);[put(rate(sta,1.5),S('s34',i),.35) for i in range(4)]
for q in(.10,.55,.95,1.75,2.15):put(rate(bite,1.05+.1*(q>1)),S('s35')+q,.5 if q<1 else .38)
# narrator
def vo(y,id,g):
    f='/tmp/_v.wav';sf.write(f,y,SR);y=rd(f,1,f'atempo={plan.TEMPO[id]},highpass=f=80,acompressor=threshold=-20dB:ratio=4:attack=4:release=120:makeup=6,equalizer=f=2600:t=q:w=1:g=2.5');y=y/abs(y).max();t=plan.VT[id];i=int(t*SR);e=np.ones(N);a=max(0,i-4000);b=min(N,i+len(y)+4000);e[a:b]=.42;e[a:a+4000]=np.linspace(1,.42,4000);e[b-4000:b]=np.linspace(.42,1,4000);mix[:]*=e[:,None];put(y,t,g)
q=lambda y,a,b:(lambda z:z*np.minimum(1,np.minimum(np.arange(len(z))/480,np.arange(len(z))[::-1]/960)))(y[int(a*SR):int(b*SR)])
a=rd(D+'/audition/n1_a.mp3');w=q(a,7.65,9.70);w=w/abs(w).max()*abs(a).max()*.8;vo(np.concatenate([q(a,0,6.05),np.zeros(int(.95*SR)),w]),'n1',.95)
b=rd(D+'/audition/n2_b.mp3');vo(q(b,.12,1.32),'n2',1.0)
# main part louder than the hook: quiet story, then the song hits (Brock, Dec 30)
dr=int(plan.ST['s1']*B*SR);q0=int(plan.ST['s22']*B*SR);q1=int(plan.ST['s23']*B*SR);G=np.full(N,1.6);r=int(.03*SR);G[:dr]=.80;G[dr-r:dr]=np.linspace(.80,1.6,r);G[q0:q1]=1.0;G[q1-r:q1]=np.linspace(1.0,1.6,r);mix*=G[:,None]
mix=np.tanh(mix*.8)/.8;mix[-int(.05*SR):]*=np.linspace(1,0,int(.05*SR))[:,None];sf.write('/tmp/raw3.wav',mix,SR)
subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/raw3.wav','-af','volume=-1.0dB,alimiter=limit=0.79:attack=3:release=60:level=false','-ar','48000',sys.argv[1]]);print('END',plan.END)
