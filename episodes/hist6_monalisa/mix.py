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
# the song steps back for the big hits, and nearly leaves for the crashes
for t0,d,g in((S('s4')+.34,.45,.7),(S('s8')+.5,.3,.7),(S('s27'),.35,.6),(S('s24',2),.3,.7)):
    a=int(t0*SR);n=int(d*SR);e=np.full(n,g);k=int(.10*SR);e[-k:]=np.linspace(g,1,k);mix[a:a+n]*=e[:,None]
pap,flip,sta,gav,pour=[fx('hist1_sfx/'+n) for n in('paper','flip','stamp','gavel','pour')]
gasp,gulp,splat,sniff,latch=[fx('agent_ep1_sfx/'+n) for n in('gasp','gulp_a','splash','sniff','latch')]
boom,slurp,spark=[fx('agent_ep2_sfx/'+n) for n in('boom','slurp','spark')];wh=fx('agent_gag1/whoosh');thud=fx('body_hitting_wood_thud');cr=fx('wooden_table_crash_smash');step=fx('footstep_leather_shoe_on_carpet')
groan,motor,steel,water,morn=[fx('hb2_train_sfx/'+n) for n in('groan','motor','steel','water','morning')];rum=fx('hb1_swish_sfx3/rumble');ding=fx('boys01_sfx/ding');snore=fx('boys01_sfx/snore');shower=fx('boys01_sfx/shower')
rg=np.random.default_rng(5)
def low(t,d,g,f0=48,f1=48,up=0):
    n=int(d*SR);x=np.arange(n)/SR;f=np.linspace(f0,f1,n)+3*np.sin(x*7);y=np.sin(2*np.pi*np.cumsum(f)/SR);nz=np.convolve(rg.normal(0,1,n),np.ones(300)/300,'same');nz/=abs(nz).max();y=(.6*y+.8*nz)*np.minimum(1,x*8);y*=np.linspace(.25,1,n) if up else 1;put(y/abs(y).max(),t,g,fo=.12)
def goo(t,g=.4,k=.6,pan=0,d=.5):put(rate(slurp,k),t,g,pan,d=d,fo=.1)
def drop(t,g=.4,k=1.,pan=0):n=int(.13*SR);x=np.arange(n)/SR;put(np.sin(2*np.pi*(260*k*x+1500*k*x*x))*np.exp(-x*26),t,g*.6,pan)
def clank(t,g=.5,k=1.,pan=0):x=np.arange(int(.5*SR))/SR;put(sum(a*np.sin(2*np.pi*f*k*x)*np.exp(-x*q) for f,a,q in((310,1,9),(733,.8,12),(1187,.6,16),(2210,.4,24),(3340,.25,30))),t,g*.5,pan)
def run(t,d,g=.35,r=9,k=1.):[put(rate(step,k*(1.0+.08*(i%4))),t+i/r,g*(.8+.2*(i%2)),(-1)**i*.35) for i in range(int(d*r))]
def crowd(t,d,g):y=np.convolve(rg.normal(0,1,int(d*SR)),np.ones(26)/26,'same');x=np.arange(len(y))/SR;y*=.5+.5*np.sin(x*31)*np.sin(x*17+1);put(y/abs(y).max(),t,g,fo=.1)
def creak(t,g=.4,k=1.,d=.6,pan=0):put(rate(groan,1.6*k),t,g,pan,d=d,fo=.1)
sq=fx('*/shoe_squeak_slide');coin=fx('*/coins');door=fx('*/door');shut=fx('*/doorshut');glass=fx('hist1_sfx/glass') if glob.glob(P+'/hist1_sfx/sfx/glass.*') else fx('*/glass')
[put(rate(step,.9+.06*(i%3)),.05+.40*i,.22,(-1)**i*.3) for i in range(5)];creak(.75,.22,1.1,.5);put(rate(wh,.6),S('h2')-.12,.4);put(gasp,S('h2')+.05,.22);drop(S('h2')+.60,.35,1.2);put(rate(ding,1.3),S('h2')+1.15,.18)
put(snore,S('h3')+.02,.16,d=1.6,fo=.2);put(rate(wh,.55),S('s1')-.35,.45)
put(rate(thud,.55),S('s1'),1.);put(sta,S('s1')+.80,.75);[drop(S('s1')+.2+.35*i,.12,1.6,.4) for i in range(3)]
[put(rate(step,.95),S('s2')+.05+.385*i,.45,-.2) for i in range(4)];clank(S('s2')+.12,.28,1.3,-.3);clank(S('s2')+.9,.22,1.4,-.2);put(rate(gulp,1.3),S('s2')+.85,.15)
for k in('s3','s4','s7','s10','s11','s12','s14','s15','s16','s17','s18','s21','s22','s23','s24','s26','s28','s29','s30','s31'):put(pap,S(k)-.09,.32)
[put(rate(latch,1.4+.1*i),S('s3')+.08+.13*i,.35,-.1) for i in range(4)];clank(S('s3')+.60,.4,1.6,.2);put(rate(ding,1.6),S('s3')+.88,.35)
[put(rate(latch,1.5),S('s4')+.06+.13*i,.35) for i in range(3)];put(cr,S('s4')+.36,.65,d=.9,fo=.2);put(glass,S('s4')+.36,.7,d=.9,fo=.2);[clank(S('s4')+.8+.16*i,.25,1.5+.15*i,(-1)**i*.4) for i in range(4)]
[put(rate(latch,.8+.05*(i%2)),S('s5')+.36+.11*i,.6,.4) for i in range(5)];put(rate(thud,.7),S('s5',2),1.);creak(S('s5')+.02,.18,1.3,.4)
clank(S('s6')+.04,.5,1.2,.3);put(rate(sq,1.2),S('s6')+.15,.22,d=.5);put(rate(thud,.7),S('s6',2),1.);clank(S('s6',2)+.12,.35,.9)
[put(rate(step,.8),S('s7')+.04+.2*i,.5,.5-.1*i) for i in range(4)];put(rate(thud,.6),S('s7',2),1.);put(gulp,S('s7',2)+.42,.45,-.2)
put(latch,S('s8')+.25,.6,.4);put(door,S('s8')+.52,.75,d=1.,fo=.2);put(ding,S('s8',2)+.02,.5);[put(rate(step,1.),S('s8')+.95+.2*i,.3,-.2) for i in range(4)]
[put(rate(latch,2.2 if i%2 else 1.8),S('s9')+.111*i,.24) for i in range(15)];put(snore,S('s9')+.1,.55,d=1.5,fo=.2);put(rate(ding,.55),S('s9',2)+.02,.35)
[put(rate(pap,1.6+.1*(i%2)),S('s10')+.10+.18*i,.32,.3) for i in range(4)];drop(S('s10',2),.6,.7);put(gasp,S('s10',2)+.05,.35)
put(sniff,S('s11')+.15,.4);[put(rate(latch,1.2),S('s11',2)+.02+.25*i,.6,-.2) for i in range(3)];[put(rate(spark,1.4),S('s11',2)+.05+.25*i,.25,-.2,d=.15) for i in range(3)]
[put(rate(glass,1.3+.1*i),S('s12')+.12+.31*i,.22,(-1)**i*.4,d=.25) for i in range(5)];put(rate(slurp,1.),S('s12')+.35,.35,d=.4);put(gulp,S('s12')+1.2,.3)
for i,k in enumerate(('s13a','s13b','s13c','s13d')):put(rate(thud,1.3-.12*i),S(k),1.);put(flip,S(k),.7,(-1)**i*.4);put(rate(wh,1.8),S(k)-.06,.35,(-1)**i*.4,d=.25);put(sta,S(k)+.03,.45)
put(rate(gasp,1.05),S('s14')+.05,.4);[put(rate(pap,.9),S('s14')+.15+.18*i,.45,(-1)**i*.4) for i in range(4)];put(rate(wh,1.4),S('s14',2)-.05,.45);[drop(S('s14',2)+.05+.06*i,.35,1.2+.3*i,(i-1)*.5) for i in range(3)]
low(S('s15'),.85,.4,46,50);put(rate(thud,.8),S('s15')+.02,.7);put(ding,S('s15',2)+.02,.5);put(rate(pap,1.4),S('s15',2)+.02,.5,.4)
crowd(S('s16'),1.75,.34);[put(rate(spark,1.5),S('s16')+.2+.33*i,.22,(-1)**i*.5,d=.14) for i in range(4)];put(rate(gasp,.95),S('s16',2),.3)
put(sta,S('s17')+.03,.6);put(sta,S('s17',2),.85);put(rate(thud,.8),S('s17',2),.7);[put(rate(pap,2.),S('s17')+.25+.12*i,.2,.4) for i in range(4)]
[put(rate(step,.8),S('s18')+.05+.375*i,.6,-.3) for i in range(3)];creak(S('s18')+.5,.35,.9,.5,.3);put(gulp,S('s18')+1.28,.5,.4)
low(S('s19')-.35,1.6,.30,38,42);put(rate(step,.75),S('s19')+.95,.35,-.4);creak(S('s19')+1.22,.75,1.0,.55);drop(S('s19')+1.45,.45,1.1,.05);put(rate(ding,1.8),S('s19')+2.30,.14)
put(rate(thud,.5),S('s20'),1.1);[put(rate(latch,2.),S('s20')+.222*i,.16,.4) for i in range(8)];put(rate(flip,.9),S('s20',2)-.02,.65);put(sniff,S('s20',2)+.35,.18)
[put(rate(step,1.05),S('s21')+.05+.3*i,.3,-.2) for i in range(3)];put(coin,S('s21',2),.6,.2,d=.6);put(ding,S('s21',2),.35)
[put(rate(pap,1.7+.12*(i%3)),S('s22')+.70+.11*i,.42,-.4+.08*i) for i in range(7)];put(rate(ding,1.5),S('s22')+1.5,.2)
[put(rate(ding,1.9+.1*(i%2)),S('s23')+.06+.06*i,.22,-.4,d=.09) for i in range(10)];clank(S('s23')+.80,.35,1.6,-.3);[put(rate(latch,1.6),S('s23',2)+.15+.13*i,.3,-.4) for i in range(4)]
put(rate(wh,1.2),S('s24')+.30,.45);put(sta,S('s24',2),1.);put(rate(thud,.9),S('s24',2),.7);put(rate(groan,1.8),S('s24',2)+.35,.22,d=.4)
put(gav,S('s25')+.02,1.1);[put(rate(wh,1.1+.1*(i%2)),S('s25',2)+.02+.21*i,.30,-.4,d=.2) for i in range(4)];crowd(S('s25',2),.85,.20)
[put(rate(pap,1.8),S('s26')+.08+.12*i,.35,.2) for i in range(6)];put(coin,S('s26',2),.75,d=.85);[put(rate(pap,1.2),S('s26',2)+.1+.17*i,.3,(-1)**i*.5) for i in range(4)]
put(rate(shut,.8),S('s27')+.01,1.,d=.9,fo=.2);clank(S('s27')+.02,.8,.6);[put(rate(latch,1.7),S('s27')+.80+.085*i,.45,-.3) for i in range(7)]
[put(rate(step,1.),S('s28')+.05+.417*i,.45,.4-.25*i) for i in range(4)];put(snore,S('s28',2)+.05,.35,.4,d=.8,fo=.2)
crowd(S('s29'),1.75,.45);put(rate(gasp,1.),S('s29')+.05,.35);[put(rate(spark,1.5),S('s29')+.12+.19*i,.28,(-1)**i*.5,d=.14) for i in range(9)];run(S('s29'),.9,.35,10)
crowd(S('s30'),1.75,.42);[put(rate(latch,1.5+.1*(i%3)),S('s30')+.06+.13*i,.36,(-1)**i*.5) for i in range(13)];put(rate(ding,1.4),S('s30')+1.02,.3)
drop(S('s31')+.45,.25,1.2);drop(S('s31',2),.3,1.);put(rate(thud,.55),S('s32'),1.1);put(sta,S('s32'),.6);put(rate(ding,1.6),S('s32')+.76,.45)
put(rate(wh,.8),S('s32',4)-.12,.5);put(rate(thud,1.),S('s32',4)+.38,.7);put(gasp,S('s32',4)+.10,.35);creak(S('s32',4)+.60,.4,1.2,.5);put(rate(wh,.6),S('s32',4)+.9,.5);[put(rate(step,.95),S('s32',4)+.95+.2*i,.5,(-1)**i*.3) for i in range(4)]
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
dr=int(S('s1')*SR);q0=int(S('s18',2.4)*SR);q1=int(S('s20')*SR);G=np.full(N,1.10);r=int(.03*SR);G[:dr]=.98;G[dr-r:dr]=np.linspace(.98,1.10,r);G[q0:q1]=.80;G[q1-r:q1]=np.linspace(.80,1.10,r);mix*=G[:,None]
mix=np.tanh(mix*.8)/.8;mix[-int(.05*SR):]*=np.linspace(1,0,int(.05*SR))[:,None];sf.write('/tmp/raw6.wav',mix,SR)
subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/raw6.wav','-af','volume=-1.0dB,alimiter=limit=0.74:attack=3:release=60:level=false','-ar','48000',sys.argv[1]]);print('END',plan.END)
