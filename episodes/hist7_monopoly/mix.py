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
for t0,d,g in((S('s10',2),.8,.75),(S('s23'),1.7,.8),(S('s27'),.35,.6),(S('s29')-.02,4*B,.30)):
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
reg=fx('*/register');siz=fx('hist1_sfx/pour');sq=fx('*/shoe_squeak_slide');flu=fx('*/flush')
def peel(t,g=.5,k=1.3,pan=0):put(rate(pap,k),t,g,pan,d=.45,fo=.1);n=int(.28*SR);x=np.arange(n)/SR;put(np.convolve(rg.normal(0,1,n),[1,-1],'same')*np.linspace(.2,1,n)**2*(.5+.5*np.sign(np.sin(x*420))),t,g*.16,pan)
peel(.10,.55);peel(.28,.4,1.6);put(rate(ding,.45),S('h1')+1.0,.30);put(rate(wh,.6),S('h2')-.12,.35);creak(S('h2')+.05,.22,1.1,.5,-.4);[drop(S('h2')+.25+.45*i,.16,.7,.5) for i in range(3)]
put(rate(wh,.9),S('h3')+.48,.5);put(rate(flip,.8),S('h3')+.52,.45);[put(rate(ding,1.5+.12*i),S('h3')+.80+.09*i,.14,(-1)**i*.4) for i in range(4)];put(rate(wh,.55),S('s1')-.35,.45)
put(rate(thud,.55),S('s1'),1.);crowd(S('s1'),1.75,.30);put(reg,S('s1',2)-.05,.42,.3,d=1.);[peel(S('s1')+.2+.4*i,.28,1.5,(-1)**i*.5) for i in range(4)]
for k in('s2','s3','s4','s6','s8','s11','s12','s14','s16','s17','s18','s20','s21','s25','s26','s28','s30','s31'):put(pap,S(k)-.09,.32)
peel(S('s2')+.14,.75,1.1);put(ding,S('s2',2),.6);put(rate(ding,1.33),S('s2',2)+.12,.4);put(coin,S('s2',2)+.1,.45,d=.7)
put(rate(shut,.55),S('s3')+.02,.7,.3,d=.8,fo=.2);clank(S('s3')+.05,.45,.6,.3);[put(rate(latch,1.2),S('s3')+.35+.12*i,.3,.4) for i in range(4)];put(rate(thud,.6),S('s3',2),.8)
put(rate(sq,1.1),S('s4')+.10,.40,d=.6);put(sniff,S('s4')+.45,.55,-.3);put(rate(gasp,.8),S('s4',2)+.10,.35,-.3);put(rate(sq,.8),S('s4',2)+.35,.2,.3,d=.4)
put(rate(wh,1.),S('s5')-.05,.4);put(rate(wh,1.5),S('s5')+.66,.4);put(sta,S('s5',2)-.02,1.1);put(rate(thud,.7),S('s5',2),1.)
[put(rate(step,.85+.12*(i%2)),S('s6')+.05+.185*i,.5,(-1)**i*.35) for i in range(9)];put(rate(ding,.8),S('s6')+.25,.22,-.5);put(rate(ding,.64),S('s6')+.50,.22,-.5)
[put(rate(step,.9),S('s7')+.02+.17*i,.4,.3) for i in range(3)];put(shut,S('s7')+.50,.75,.3,d=.6,fo=.15);put(rate(latch,.9),S('s7')+.72,.55,.3);put(rate(ding,.55),S('s7',2)+.02,.30)
put(rate(thud,.8),S('s8')+.02,.75);put(rate(cr,1.5),S('s8')+.45,.25,d=.3);[clank(S('s8')+.84+.055*i,.20,1.8+.1*(i%5),(-1)**i*.5) for i in range(14)]
peel(S('s9')+.10,.6,1.0,-.3);put(rate(wh,1.4),S('s9')+.12,.3,-.3);peel(S('s9')+.86,.5,1.4,.3);put(rate(pap,.9),S('s9',2)+.10,.6,.2);drop(S('s9')+.5,.16,.7,.5)
put(sta,S('s10')+.26,1.);put(rate(thud,.8),S('s10')+.27,.8);put(flu,S('s10',2)-.05,.70,d=.95,fo=.3)
put(rate(flip,1.),S('s11')+.05,.5);peel(S('s11')+.45,.5,1.1);put(gasp,S('s11',2),.5,-.2);put(rate(ding,1.5),S('s11',2)+.12,.35)
low(S('s12'),1.7,.45,38,42);[put(rate(step,.7),S('s12')+.05+.25*i,.45,.4) for i in range(3)];put(rate(pap,1.6),S('s12',2),.5);put(rate(thud,.6),S('s12',2),.9)
for i,k in enumerate(('s13a','s13b','s13c','s13d')):put(rate(thud,1.3-.12*i),S(k),1.);put(flip,S(k),.6,(-1)**i*.4);put(reg,S(k)-.02,.45,(-1)**i*.4,d=.40);put(rate(ding,1.+.12*i if i<3 else .5),S(k),.4)
crowd(S('s13a'),1.7,.25)
creak(S('s14')+.10,.4,.8,.5,-.3);put(rate(sq,.6),S('s14')+.12,.25,d=.7);put(gulp,S('s14')+.62,.45,-.4);put(rate(ding,1.4),S('s14',2),.3)
crowd(S('s15'),.88,.32);put(motor,S('s15')+.02,.45,.2,d=.85,fo=.2);[clank(S('s15')+.12+.17*i,.25,1.7,.1) for i in range(4)];put(rate(latch,.7),S('s15',2)-.02,.8);n_=int(.8*SR);put(rg.normal(0,1,n_)*np.exp(-np.arange(n_)/SR*7)*.3,S('s15',2),.35)
[put(rate(pap,1.3+.06*i),S('s16')+.04+.05*i,.32,(-1)**i*.4) for i in range(8)];[put(rate(sta,1.+.05*(i%3)),S('s16')+.88+.05*i,.55,(-1)**i*.4) for i in range(9) if i!=4];put(rate(ding,1.6),S('s16')+1.45,.25)
[put(rate(ding,1.9+.1*(i%2)),S('s17')+.04+.055*i,.26,-.4,d=.09) for i in range(14)];clank(S('s17')+.82,.4,1.6,-.3);put(rate(pap,1.2),S('s17',2)+.02,.7,-.3);put(gasp,S('s17',2)+.10,.3)
put(rate(ding,1.),S('s18')+.02,.4);put(rate(ding,.8),S('s18')+.24,.4);put(door,S('s18')+.35,.4,d=.5,fo=.1);put(rate(gasp,1.1),S('s18')+.45,.35);crowd(S('s18',2),.6,.28)
[put(rate(latch,2.1),S('s19')+.18*i,.10,.4) for i in range(7)];low(S('s19'),3.4,.24,38,40);creak(S('s19')+.62,.18,1.2,.4);put(rate(wh,.8),S('s19')+1.50,.30);put(rate(flip,.7),S('s19')+1.60,.45);put(rate(thud,.55),S('s19')+1.62,.7);clank(S('s19')+1.64,.35,1.5,.2)
hz=np.convolve(rg.normal(0,1,int(7.1*SR)),np.ones(9)/9,'same');hx=np.arange(len(hz))/SR;hz*=.45+.55*np.sin(hx*1.7)**2;put(hz/abs(hz).max(),S('s20'),.16,fo=.2)
put(rate(splat,1.1),S('s20')+.02,.55,.3,d=.6);[drop(S('s20')+.3+.22*i,.25,1.1,.4) for i in range(6)];put(gulp,S('s20',2)+.45,.4)
put(rate(latch,.9),S('s21')+.02,.6,.4);[put(rate(latch,2.),S('s21')+.2+.11*i,.14,.5) for i in range(12)];put(rate(ding,1.2),S('s21',2),.25);put(rate(pap,.9),S('s21',2),.35)
run(S('s22'),.7,.45,10,1.05);put(rate(wh,1.2),S('s22')+.62,.6,.2);put(rate(pap,.7),S('s22')+.76,.9);put(rate(thud,1.),S('s22')+.76,.7);put(gasp,S('s22')+.95,.45,-.4);run(S('s22')+1.32,.45,.5,11,1.1)
run(S('s23'),1.75,.50,11,1.05);run(S('s23')+.05,1.7,.45,9.5,.85);[put(rate(pap,1.2),S('s23')+.1+.19*i,.3,.4) for i in range(8)];[put(rate(wh,1.4),S('s23')+.3+.6*i,.25,(-1)**i*.5) for i in range(3)]
x_=np.arange(int(1.75*SR))/SR;put(np.sign(np.sin(2*np.pi*np.cumsum(620+260*np.sin(2*np.pi*x_*1.1))/SR)),S('s24'),.045,-.4,fo=.2);clank(S('s24')+.04,.7,1.8);clank(S('s24')+.16,.6,2.0);put(rate(thud,.55),S('s24',2),1.);put(rate(groan,1.8),S('s24',2)+.35,.22,d=.4)
[put(rate(spark,1.5),S('s25')+.06+.333*i,.40,(-1)**i*.4,d=.16) for i in range(5)];[put(rate(latch,1.3),S('s25')+.04+.333*i,.55,(-1)**i*.4) for i in range(5)];put(rate(sta,.8),S('s25',2),.6)
[put(rate(thud,1.5-.05*i),S('s26')+.05+.062*i,.42,(-1)**i*.3) for i in range(11)];put(reg,S('s26',2)-.05,.75,d=1.);put(coin,S('s26',2),.5,d=.8)
put(rate(shut,.8),S('s27')+.01,1.,d=.9,fo=.2);clank(S('s27')+.02,.8,.6);put(sta,S('s27',2),.9);put(rate(slurp,1.2),S('s27',2)+.30,.30,-.4,d=.4)
put(rate(slurp,1.),S('s28')+.10,.30,d=.5);[put(rate(ding,.7),S('s28',2)+.27*i,.2,(.4,-.4)[i]) for i in range(2)]
[put(rate(latch,1.6),S('s29')+.4444*i,.34) for i in range(4)];low(S('s29'),1.75,.35,36,36)
put(rate(thud,.6),S('s30'),.8);put(ding,S('s30',2),.5);put(rate(ding,1.26),S('s30',2)+.10,.4);crowd(S('s30',2),.85,.38)
put(reg,S('s31')-.03,.3,-.4,d=.8);put(rate(ding,1.2),S('s31',2),.35)
peel(S('s32')+.02,.8,1.1);put(rate(ding,.45),S('s32')+.40,.42);put(rate(thud,.55),S('s32')+.38,.9);put(rate(wh,.9),S('s32')+.92,.4,.4);put(rate(ding,1.6),S('s32')+1.12,.25,.4)
put(rate(wh,.8),S('s32',4)-.12,.5);put(rate(thud,.8),S('s32',4),.6);crowd(S('s32',4),1.7,.22);peel(S('s32',4)+1.35,.5,1.2)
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
dr=int(S('s1')*SR);q0=int(S('s18',2.9)*SR);q1=int(S('s20')*SR);G=np.full(N,1.10);r=int(.03*SR);G[:dr]=1.08;G[dr-r:dr]=np.linspace(1.08,1.10,r);G[q0:q1]=.80;G[q1-r:q1]=np.linspace(.80,1.10,r);mix*=G[:,None]
mix=np.tanh(mix*.8)/.8;mix[-int(.05*SR):]*=np.linspace(1,0,int(.05*SR))[:,None];sf.write('/tmp/raw7.wav',mix,SR)
subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/raw7.wav','-af','volume=-1.0dB,alimiter=limit=0.74:attack=3:release=60:level=false','-ar','48000',sys.argv[1]]);print('END',plan.END)
