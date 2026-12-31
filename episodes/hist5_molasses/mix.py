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
# the song steps back for the big hits, and nearly leaves for the people who died
for t0,d,g in((S('s15')+.02,.45,.62),(S('s17')+.9,.4,.7),(S('s18')+.80,.5,.6),(S('s20'),4*B,.34),(S('s27')+.80,.35,.55)):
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
low(.0,S('h3')+.2,.55,38,52,1);run(0,S('h3'),.42,8.4);put(rate(cr,.8),.25,.18,-.5,d=.5);put(rate(cr,1.1),1.35,.18,.5,d=.4);put(rate(wh,.6),S('h2')-.12,.4);put(gasp,S('h2')+.95,.28)
goo(S('h3')+.24,.55,.8,d=.3);drop(S('h3')+.27,.6,.8);put(rate(wh,.55),S('s1')-.35,.45)
put(rate(thud,.55),S('s1'),1.);[clank(S('s1')+.10+.17*i,.42,.8+.1*i,(-1)**i*.3) for i in range(6)];put(ding,S('s1',2.6),.25)
put(rate(pour,.7),S('s2')+.02,.75,d=1.7);goo(S('s2')+.3,.30,.5,.2,.9);goo(S('s2')+1.0,.30,.45,-.2,.7);put(rate(water,.6),S('s2'),.25,d=1.7)
for k in('s3','s4','s5','s8','s9','s11','s12','s21','s24','s25','s26','s29','s30','s31'):put(pap,S(k)-.09,.32)
put(rate(flip,1.2),S('s3')+.82,.55);put(rate(gasp,.9),S('s3')+1.1,.12);put(rate(pap,1.5),S('s4')+.72,.5);put(sta,S('s4',2)+.02,.8)
[drop(S('s5')+.08+.23*i,.40,.8+.12*(i%4),(-1)**i*.4) for i in range(7)];goo(S('s5')+.88,.9,.9,d=.4);put(rate(splat,1.2),S('s5')+.88,.30,d=.35)
put(rate(pour,1.2),S('s6')+.02,.5,d=.8);clank(S('s6')+.05,.35,1.7,-.4);clank(S('s6')+.22,.35,1.9,.4);clank(S('s6',2),.4,1.8,-.3);clank(S('s6',2)+.1,.35,2.0,.3)
put(rate(groan,.75),S('s7')+.02,1.1,d=.95,fo=.15);put(rate(groan,.6),S('s7',2),1.2,d=.9,fo=.2);low(S('s7'),1.7,.3,44,50)
crowd(S('s8'),.85,.30);put(ding,S('s8',2)+.02,.45);[put(rate(pap,.7+.08*(i%2)),S('s9')+.06+.23*i,.55,(-.5+.15*i)) for i in range(6)];put(ding,S('s10',2)+.02,.5);[drop(S('s10')+.2+.5*i,.3,.9,.4) for i in range(3)]
put(morn,S('s11'),.30,d=3.4,fo=.4);low(S('s12')+.05,1.7,.75,34,44,1);[clank(S('s12')+.15+.11*i,.10+.02*i,1.4+.1*(i%3),(-1)**i*.5) for i in range(12)]
low(S('s13'),1.78,1.0,40,62,1);put(rate(groan,.55),S('s13')+.05,1.0,d=1.7,fo=.05);put(gulp,S('s13',2)+.2,.45)
for i in range(4):put(rate(thud,1.5-.12*i),S('s14a',i),1.0);clank(S('s14a',i)+.01,.75,1.5-.1*i,(-1)**i*.4);put(rate(wh,1.7),S('s14a',i)+.02,.35,(-1)**i*.4,d=.25);goo(S('s14a',i)+.05,.55,1.1,d=.28)
put(rate(boom,.75),S('s15')-.01,1.2,d=1.6,fo=.4);put(cr,S('s15')+.02,.9,d=1.1,fo=.3);put(rate(cr,.7),S('s15')+.25,.7,d=1.,fo=.3);put(rate(splat,.55),S('s15')+.05,.9,d=1.4,fo=.3);[clank(S('s15')+.2+.19*i,.45,.6+.1*(i%4),(-1)**i*.6) for i in range(7)]
low(S('s15'),6*B+6*B,.55,52,44);put(loop(rate(rum,.9),12*B),S('s16'),.45,fo=.4);put(rate(water,.5),S('s16'),.5,d=1.7);[goo(S('s16')+.35*i,.35,.4,(-1)**i*.4,.6) for i in range(5)]
put(rate(groan,.9),S('s17')+.05,.7,d=.9);put(rate(cr,.8),S('s17')+.88,.9,d=.8,fo=.2);put(rate(thud,.5),S('s17')+.9,1.);[put(rate(ding,1.0),S('s17')+.25*i+.05,.20,.3,d=.22) for i in range(6)]
put(rate(steel,.9),S('s18')+.05,.6,d=.75);put(rate(steel,.6),S('s18')+.80,1.0,d=.9,fo=.2);put(rate(cr,.7),S('s18')+.88,.9,d=.8,fo=.2);put(rate(boom,1.2),S('s18')+.85,.5,d=.5,fo=.2);[put(spark,S('s18')+.88+.18*i,.35,.3,d=.2) for i in range(3)]
[goo(S('s19')+.12+.42*i,.6,.55+.05*i,(-1)**i*.35,.4) for i in range(4)];put(rate(ding,.5),S('s20')+.02,.42,fo=.4);put(rate(ding,.5),S('s20',2)+.02,.36,fo=.4)
crowd(S('s21'),.88,.42);put(sta,S('s21',2)-.02,.3);put(gulp,S('s22')+1.16,.30);[drop(S('s22')+.05+1.2*i,.22,.8,-.4) for i in range(2)];put(rate(ding,1.5),S('s22')+2.50,.10)
hz=np.convolve(rg.normal(0,1,int(1.7*SR)),[1,-1],'same');put(hz/abs(hz).max(),S('s23'),.16,.3,fo=.15);put(rate(thud,.8),S('s23',2),.6);put(gulp,S('s23',2.9),.4)
[(put(flip,S('s24')+.56*i,.55),put(rate(thud,1.3),S('s24')+.56*i+.05,.45,.4)) for i in range(3)];put(snore,S('s24',2.3),.55,d=.75,fo=.15)
clank(S('s25')+.03,.5,1.2);[clank(S('s25',2)+.06*i,.38-.05*i,.9+.05*(i%2)) for i in range(6)];put(rate(wh,1.3),S('s25',2)-.08,.35);put(rate(latch,.8),S('s26',2),.5);put(pap,S('s26',2),.4)
put(gav,S('s27',2)-.02,1.3);put(rate(boom,1.5),S('s27',2),.35,d=.4,fo=.2);put(gav,S('s27',3),.8)
put(shower,S('s28'),.8,d=1.75,fo=.1);put(rate(water,1.2),S('s28'),.5,d=1.75,fo=.1);put(water,S('s29'),.35,d=1.7,fo=.2);put(rate(gasp,1.),S('s29',2),.30);drop(S('s29',2)+.05,.4,.7,.4)
put(sniff,S('s30')+.10,.75);put(rate(sniff,1.1),S('s30')+.95,.6);[put(rate(pap,1.8+.1*(i%2)),S('s31')+.10+.12*i,.35,.2) for i in range(6)];put(ding,S('s31',2)+.1,.5)
low(S('s32'),4*B,.55,38,50,1);put(rate(gulp,.9),S('s32',3),.4);run(S('s32',4),4*B-.2,.5,8.4);low(S('s32',4),4*B,.7,56,46);put(rate(wh,.6),S('s32',4)-.2,.5);put(rate(cr,.8),S('s32',4)+.3,.4,-.4,d=.6);put(rate(cr,1.),S('s32',4)+1.,.35,.4,d=.5);goo(S('s32',4)+.4,.4,.4,.2,.8)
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
mix=np.tanh(mix*.8)/.8;mix[-int(.05*SR):]*=np.linspace(1,0,int(.05*SR))[:,None];sf.write('/tmp/raw5.wav',mix,SR)
subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/raw5.wav','-af','volume=-1.0dB,alimiter=limit=0.74:attack=3:release=60:level=false','-ar','48000',sys.argv[1]]);print('END',plan.END)
