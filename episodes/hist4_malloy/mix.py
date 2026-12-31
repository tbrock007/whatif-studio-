"""mix.py out.wav : song edited on the beat grid, effects on the action, narrator on top, main part louder than the hook"""
import subprocess,numpy as np,soundfile as sf,sys,os,glob,json
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D);import plan
FXG=float(os.environ.get('FXG','.8'));SR=48000;B=plan.B;N=int((plan.END+.02)*SR);mix=np.zeros((N,2));P=D+'/..'
def rd(f,ch=1,af=None):
    r=subprocess.run(['ffmpeg','-v','error','-i',f]+(['-af',af] if af else [])+['-f','f32le','-ac',str(ch),'-ar',str(SR),'-'],capture_output=True).stdout;y=np.frombuffer(r,np.float32).astype(float);return y.reshape(-1,2) if ch==2 else y
def fx(n,trim=True):
    a,b=n.split('/') if '/' in n else ('*',n);f=sorted(glob.glob(f'{P}/{a}/sfx/{b}.*'))[0];y=rd(f);y=y/(abs(y).max()+1e-9)
    if trim:y=y[max(0,np.nonzero(abs(y)>.06)[0][0]-150):]
    return y
def rate(y,k):i=np.arange(0,len(y)-1,k);return np.interp(i,np.arange(len(y)),y)
def put(y,t,g,pan=0.,fo=.02,d=None):
    g*=FXG;y=y.copy();y=y[:int(d*SR)] if d else y;n=min(len(y),int(fo*SR));y[-n:]*=np.linspace(1,0,n);i=int(max(0,t)*SR);y=y[:max(0,N-i)];mix[i:i+len(y),0]+=y*g*np.sqrt((1-pan)/2)*1.41;mix[i:i+len(y),1]+=y*g*np.sqrt((1+pan)/2)*1.41
def loop(y,d):return np.tile(y,int(d*SR/len(y))+1)[:int(d*SR)]
m=rd(P+'/'+plan.MUSIC,2);ml=rd(P+'/'+plan.MUSIC,2,'lowpass=f=420,lowpass=f=900');k=abs(m).max();m/=k;ml/=k
for v,s,l in plan.SONG:
    a=int(round((plan.PH+s*plan.SB)*SR));n=int(round(l*B*SR));f=int(.012*SR);seg=m[a-f if a>=f else 0:a+n].copy()
    if a>=f:seg[:f]*=np.linspace(0,1,f)[:,None]
    seg[-f:]*=np.linspace(1,0,f)[:,None];i=int(round(v*B*SR))-(f if a>=f else 0);j=max(0,i);seg=seg[j-i:][:N-j];mix[j:j+len(seg)]+=seg*.62*(plan.HOOKG if v<plan.ST['s1'] else 1.)
S=lambda k,b=0:(plan.ST[k]+b)*B
# the song steps back for the big hits
for t0,d,g in((S('s8'),.25,.6),(S('s14')+.45,.5,.6),(S('s18')+.84,.5,.35),(S('s19')+1.30,.45,.45),(S('s24')+.8,.6,.75),(S('s31')+.8,.4,.6),(S('s34',2),1.2,.42)):
    a=int(t0*SR);n=int(d*SR);e=np.full(n,g);k=int(.10*SR);e[-k:]=np.linspace(g,1,k);mix[a:a+n]*=e[:,None]
pap,flip,reg,sta,door,pour,ice=[fx('hist1_sfx/'+n) for n in('paper','flip','register','stamp','door','pour','ice')]
boom=fx('agent_ep2_sfx/boom');spark=fx('agent_ep2_sfx/spark');thud=fx('body_hitting_wood_thud');cr=fx('wooden_table_crash_smash');step=fx('footstep_leather_shoe_on_carpet');gasp=fx('agent_ep1_sfx/gasp');bite=fx('agent_ep1_sfx/bite');gulp=fx('agent_ep1_sfx/gulp_a');latch=fx('agent_ep1_sfx/latch');wh=fx('agent_gag1/whoosh');steel=fx('hb2_train_sfx/steel');motor=fx('hb2_train_sfx/motor');coins=fx('agent_gag1/coins');skid=fx('shoe_squeak_slide');ding=fx('boys01_sfx/ding');water=fx('hb2_train_sfx/water');glass=fx('hb1_swish_sfx3/glass')
rg=np.random.default_rng(4)
def clink(t,g=.4,k=1.,pan=0):x=np.arange(int(.35*SR))/SR;put(sum(a*np.sin(2*np.pi*f*k*x)*np.exp(-x*q) for f,a,q in((2650,1,16),(4130,.6,22),(6020,.4,30),(1480,.25,26))),t,g*.45,pan)
def horn(t,d,g=.5,k=1.):x=np.arange(int(d*SR))/SR;y=sum(np.sign(np.sin(2*np.pi*f*k*x))+.6*np.sin(2*np.pi*f*k*x) for f in(392,494));y=np.convolve(y,np.ones(9)/9,'same')*np.minimum(1,x*60)*np.minimum(1,(d-x)*40);put(y/abs(y).max(),t,g*.45)
def hiss(t,d,g):n=int(d*SR);y=np.diff(rg.normal(0,1,n+1));y=np.convolve(y,np.ones(3)/3,'same');put(y/abs(y).max()*np.minimum(1,np.arange(n)/SR*4),t,g,fo=.12)
def run(t,d,g=.35,r=9,k=1.):[put(rate(step,k*(1.0+.08*(i%4))),t+i/r,g*(.8+.2*(i%2)),(-1)**i*.35) for i in range(int(d*r))]
def eng(t,d,g=.35,k=1.):put(loop(rate(motor,k),d),t,g,fo=.12)
def chew(t,d,g=.3,pan=0):[put(rate(bite,1.2+.06*(i%3)),t+i*.21,g*(.8+.2*(i%2)),pan,d=.14) for i in range(int(d/.21))]
def shiver(t,d,g=.3):[clink(t+i*.055,g*(.7+.3*rg.random()),.55+.05*(i%2),.1*(-1)**i) for i in range(int(d/.055))]
put(rate(glass,1.),.05,.10,d=.4);put(gulp,1.75,.5);put(rate(gulp,1.1),2.15,.42);clink(3.0,.3)
put(rate(thud,1.5),S('h2')+.02,.5);clink(S('h2')+.04,.55);run(S('h3'),1.6,.28,5);eng(S('h3'),1.75,.30,.8)
put(rate(wh,.6),S('s1')-.5,.45);put(rate(thud,.6),S('s1'),.8);[put(rate(pap,1.3+.1*i),S('s1',1.7)+.05*i,.30,(i-2)*.3) for i in range(5)]
for k in('s2','s4','s6','s9','s11','s13','s16','s23','s26','s27','s30','s33'):put(pap,S(k)-.09,.34)
[put(rate(flip,1.6+.1*(i%3)),S('s2')+.55+.11*i,.30) for i in range(7)];put(reg,S('s3')+.05,.6);put(rate(thud,.7),S('s3',2),.8)
[(put(rate(step,1.6),S('s4')+.08+i/7,.35),clink(S('s4')+.09+i/7,.45,1+.04*i,(i-3)*.2)) for i in range(7)];put(pour,S('s4')+.9,.4,d=.8)
put(gulp,S('s5')+.10,.7);put(rate(gulp,1.12),S('s5')+.38,.6);clink(S('s5',2),.6);clink(S('s5',2)+.12,.5,1.12)
put(pour,S('s6')+.80,.75,d=.95);[put(rate(glass,1.1+.08*i),S('s7a',i),.28,(-1)**i*.3,d=.3) for i in range(4)];[put(rate(thud,1.0-.08*i),S('s7a',i),.85) for i in range(4)]
put(rate(thud,.75),S('s8')+.02,1.0);clink(S('s8',2)+.02,.8);put(gasp,S('s8',2)+.05,.30,.4)
put(pour,S('s9')+.05,.7,d=1.6);[put(rate(bite,.8),S('s10')+.10+.24*i,.55,d=.16) for i in range(3)];[put(rate(gulp,1.5),S('s10',2)+.05+.35*i,.45,d=.2) for i in range(2)]
[clink(S('s11')+.62+.045*i,.35,1.3+.1*(i%4),(i%3-1)*.4) for i in range(16)];put(rate(thud,1.),S('s11')+1.38,.8);chew(S('s12')+.02,.8,.75);[clink(S('s12')+.10+.2*i,.25,1.5) for i in range(4)];put(ding,S('s12',2),.5)
run(S('s13'),1.7,.45,6.8,.8);w=np.convolve(rg.normal(0,1,int(8*B*SR)),np.ones(140)/140,'same');w*=.6+.4*np.sin(np.arange(len(w))/SR*2.6);put(w/abs(w).max(),S('s13'),.22,fo=.1)
put(water,S('s14')+.45,.9,d=1.1,fo=.3);put(rate(ice,1.),S('s14',2)+.1,.5,d=.7,fo=.2);shiver(S('s15')+.02,.8,.45);put(gasp,S('s15')+.2,.35,-.4);put(rate(ice,1.3),S('s15',2),.45,d=.5,fo=.1)
eng(S('s16'),1.7,.45,.9);horn(S('s16',2),.16,.5);horn(S('s16',2)+.22,.3,.5)
for q in(0,2):eng(S('s17',q)*1.,.8,.55,1.3);horn(S('s17',q)+.05,.35,.55);put(rate(wh,1.05),S('s17',q)+.28,.75,-.3 if q else .3);put(skid,S('s17',q)+.42,.30,d=.35)
eng(S('s18'),.86,.7,1.4);horn(S('s18')+.35,.48,.6);put(rate(boom,1.2),S('s18')+.85,.75,d=.6,fo=.2);put(rate(thud,.6),S('s18')+.85,1.5);put(cr,S('s18')+.86,.7,d=.6,fo=.1);put(rate(wh,.8),S('s18')+1.0,.6)
eng(S('s19'),1.75,.6,1.05);[put(rate(ding,.72),S('s19',i),.30,d=.2) for i in range(3)];put(rate(thud,.7),S('s19')+1.32,1.2);put(rate(thud,.8),S('s19')+1.55,.9);put(rate(steel,1.3),S('s19')+1.32,.35,d=.3)
put(coins,S('s20')+.02,.45,d=.9,fo=.1);[clink(S('s20')+.05+.10*i,.45,1+.06*i,(i-2)*.3) for i in range(5)];[clink(S('s20',2)+.02+.09*i,.45,1.1+.06*i,(i-2)*.3) for i in range(5)]
put(rate(door,.8),S('s21',2),1.15);w=np.convolve(rg.normal(0,1,int(7.9*B*SR)),np.ones(150)/150,'same');w*=.6+.4*np.sin(np.arange(len(w))/SR*2.1);put(w/abs(w).max(),S('s21',2),.13,fo=.2);[put(rate(step,.8),S('s21',2)+.45+.24*i,.35) for i in range(2)];clink(S('s22',5.45),.3)
put(rate(wh,.55),S('s23')-.55,.6);put(rate(boom,1.1),S('s23'),.5,d=.8,fo=.2);[put(rate(thud,.6),S('s23',i),.8) for i in range(4)]
[put(rate(latch,.7+.05*i),S('s24')+.25+.16*i,.5) for i in range(5)];put(rate(skid,.7),S('s24')+.3,.25,d=.5);hiss(S('s24')+.75,2.*B+.2,.24);clink(S('s25')+.05,.25,.8)
run(S('s26'),1.7,.55,13);[put(rate(thud,1.4),S('s26')+.2+.42*i,.4) for i in range(4)];put(rate(wh,.9),S('s26')+.05,.4);put(ding,S('s27')+.05,.5);put(reg,S('s27',2),.75);put(rate(coins,.9),S('s27',2)+.05,.4,d=.6)
put(rate(ding,.7),S('s28',2)+.02,.25);[put(rate(sta,1.8),S('s28',2.7)+.22*i,.22) for i in range(3)];put(gulp,S('s29')+.45,.7)
put(pap,S('s30',2)-.03,.8);put(sta,S('s30',2)+.02,.7);[put(rate(bite,.55),S('s31')+.05+.35*i,.55,(-1)**i*.4,d=.28) for i in range(3)];put(rate(thud,.55),S('s31',2)+.1,1.2);put(rate(cr,1.2),S('s31',2)+.1,.4,d=.4)
put(rate(steel,1.1),S('s32')+.05,.45,d=.6);[clink(S('s32')+.1+.13*i,.22,.6) for i in range(6)];put(rate(latch,.6),S('s32',2),.8)
[put(rate(sta,1.5),S('s33')+.10*i+.02,.45,(-1)**i*.3) for i in range(8)];put(rate(latch,.55),S('s34',2)-.04,1.1);put(rate(boom,1.3),S('s34',2),.5,d=.6,fo=.2);[put(rate(spark,.9+.1*i),S('s34',2)+.02+.26*i,.9,(-1)**i*.4,d=.4,fo=.1) for i in range(4)]
clink(S('s35')+.35,.5);clink(S('s35',4),.35,1.1);clink(S('s35',6),.7);clink(S('s35',6)+.1,.5,1.12)
def vo(y,id,g):
    f='/tmp/_v.wav';sf.write(f,y,SR);y=rd(f,1,f'atempo={plan.TEMPO[id]},highpass=f=80,acompressor=threshold=-20dB:ratio=4:attack=4:release=120:makeup=6,equalizer=f=2600:t=q:w=1:g=2.5');y=y/abs(y).max();t=plan.VT[id];i=int(t*SR);e=np.ones(N);a=max(0,i-4000);b=min(N,i+len(y)+4000);e[a:b]=.42;e[a:a+4000]=np.linspace(1,.42,4000);e[b-4000:b]=np.linspace(.42,1,4000);mix[:]*=e[:,None];put(y,t,g/max(FXG,.01))
def cut(f,id):
    y=rd(f);o=np.zeros(int(8*SR))
    for a,b,d in plan.CUT[id]:
        z=y[int(a*SR):int(b*SR)];z=z*np.minimum(1,np.minimum(np.arange(len(z))/480,np.arange(len(z))[::-1]/960));i=int((a+d)*SR);o[i:i+len(z)]+=z
    return o[:np.nonzero(o)[0][-1]]
for id,g in(('n1',.95),('n2',1.)):
    f=sorted(glob.glob(f'{D}/audition/{id}.*'))
    if f:vo(cut(f[0],id) if plan.CUT.get(id) else rd(f[0]),id,g)
dr=int(S('s1')*SR);q0=int(S('s21',2)*SR);q1=int(S('s23')*SR);G=np.full(N,1.10);r=int(.03*SR);G[:dr]=.95;G[dr-r:dr]=np.linspace(.95,1.10,r);G[q0:q1]=1.0;G[q1-r:q1]=np.linspace(1.0,1.10,r);mix*=G[:,None]
mix=np.tanh(mix*.8)/.8;mix[-int(.05*SR):]*=np.linspace(1,0,int(.05*SR))[:,None];sf.write('/tmp/raw4.wav',mix,SR)
subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/raw4.wav','-af','volume=-1.0dB,alimiter=limit=0.74:attack=3:release=60:level=false','-ar','48000',sys.argv[1]]);print('END',plan.END)
