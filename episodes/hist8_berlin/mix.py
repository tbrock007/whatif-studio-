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
for t0,d,g in((S('s2'),4*B,.55),(S('s15',2),.4,.6),(S('s17'),1.7,.85),(S('s27')+.15,1.6,.85),(S('s30'),4*B,.8)):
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
reg=fx('*/register');glass=fx('*/glass');shut=fx('*/doorshut')
def murmur(t,d,g):y=np.convolve(rg.normal(0,1,int(d*SR)),np.ones(60)/60,'same');x=np.arange(len(y))/SR;y*=.6+.4*np.sin(x*9)*np.sin(x*5+1);put(y/abs(y).max(),t,g,fo=.12)
def cheer(t,d,g):crowd(t,d,g);[put(rate(gasp,1.1+.1*(i%4)),t+.1+.23*i,g*.35,(-1)**i*.5) for i in range(int(d/.23))]
def shuffle(t,d,g=.35,r=9):[put(rate(pap,1.3+.15*(i%4)),t+i/r,g,(-1)**i*.35) for i in range(int(d*r))]
low(0,1.15,.7,36,58,1);creak(.05,.55,.5,.9);put(rate(cr,.8),.32,.35,d=.6);put(rate(boom,.7),1.10,1.1,d=1.0,fo=.5);put(rate(thud,.45),1.12,1.2);put(rate(cr,.7),1.16,.7,d=.9,fo=.4);cheer(1.2,.58,.35)
shuffle(S('h2')+.05,1.5,.40);drop(S('h2')+.75,.22,.8);shuffle(S('h3')+.02,.45,.3);put(rate(flip,1.1),S('h3')+.60,.5);put(rate(ding,.6),S('h3')+.64,.28);put(rate(wh,.55),S('s1')-.35,.45)
put(rate(thud,.55),S('s1'),1.);[put(rate(step,.7),S('s1')+.1+.4*i,.5,(-1)**i*.4) for i in range(4)];put(rate(shut,.7),S('s1',2)-.02,.7,d=.7);clank(S('s1',2),.35,.7)
for k in('s3','s4','s6','s7','s8','s9','s11','s12','s14','s16','s18','s19','s22','s24','s28','s29','s30','s31'):put(pap,S(k)-.09,.32)
low(S('s2'),1.75,.55,36,34);put(rate(latch,.7),S('s2')+.03,.4,-.4);[put(rate(step,.6),S('s2')+.25+.5*i,.25,.4) for i in range(3)]
cheer(S('s3'),1.75,.45);[put(rate(thud,1.2),S('s3')+.4444*i,.5) for i in range(4)]
[put(rate(pap,2.2),S('s4')+.1+.11*i,.30,.1) for i in range(12)];put(sta,S('s4',2),.7);put(rate(wh,1.2),S('s5')-.05,.35);put(rate(pap,.5),S('s5')+.72,.6,d=.7);put(rate(ding,.7),S('s5',2),.4);put(rate(thud,.6),S('s5',2),.9)
[put(rate(step,.85),S('s6')+.05+.2*i,.45,.4) for i in range(3)];put(rate(pap,.9),S('s6')+.68,.7);[put(rate(step,.85+.1*(i%2)),S('s7')+.05+.21*i,.45,(-1)**i*.3) for i in range(8)];put(gasp,S('s7',2),.40,-.4);run(S('s7')+.1,.7,.25,9,1.1)
murmur(S('s8'),1.75,.30);[put(rate(spark,1.5),S('s8')+.15+.4*i,.26,(-1)**i*.5,d=.14) for i in range(4)];put(rate(latch,.7),S('s8',2)-.02,.8);put(rate(ding,1.),S('s8',2),.35)
put(rate(wh,1.3),S('s9')+.05,.35);murmur(S('s9'),.85,.22);[put(rate(spark,1.5),S('s9')+.10+.3*i,.22,(-1)**i*.5,d=.14) for i in range(2)];put(rate(ding,1.5),S('s9',2),.45)
shuffle(S('s10')+.02,1.7,.55,13);put(gulp,S('s10')+.6,.35);put(gulp,S('s11')+.42,.6);put(rate(thud,.5),S('s11',2),1.1);put(rate(boom,1.1),S('s11',2),.45,d=.7,fo=.4);put(gasp,S('s11',2)+.45,.4);run(S('s11',2)+.40,.48,.4,11,1.1)
[put(rate(glass,1.5+.1*(i%3)),S('s12')+.15+.29*i,.22,(-1)**i*.3,d=.22) for i in range(6)];put(rate(slurp,1.),S('s12')+.5,.35,d=.4);put(gulp,S('s12',2)+.5,.35);[put(rate(latch,1.9),S('s12')+.4444*i,.18,-.5) for i in range(4)]
for i,k in enumerate(('s13a','s13b','s13c','s13d')):put(rate(thud,1.3-.12*i),S(k),1.);put(rate(latch,.8),S(k)-.02,.6,(-1)**i*.4);put(rate(gasp,.95+.08*i),S(k)+.04,.5,(-1)**i*.3)
cheer(S('s13d'),.44,.45)
[put(rate(slurp,.9+.1*i),S('s14')+.15+.5*i,.32,d=.3) for i in range(3)];murmur(S('s14'),1.75,.16);put(rate(glass,.8),S('s14')+.75,.25,-.4,d=.3)
murmur(S('s15'),.80,.16);put(rate(thud,.6),S('s15',2),1.2);put(rate(splat,1.2),S('s15',2)+.02,.8,d=.4);put(rate(cr,1.2),S('s15',2)+.05,.45,d=.5);put(rate(groan,2.2),S('s15',2)+.04,.35,d=.35)
[put(rate(step,.8+.1*(i%3)),S('s16')+.05+.17*i,.38,(-1)**i*.4) for i in range(8)];low(S('s16'),1.7,.25,38,38);drop(S('s16',2),.35,.9)
cheer(S('s17'),1.76,.70);run(S('s17'),1.7,.55,14,.9);low(S('s17'),1.76,.7,38,54,1);[put(rate(thud,1.1),S('s17')+.4444*i,.7) for i in range(4)]
[put(rate(ding,1.9+.1*(i%2)),S('s18')+.03+.057*i,.22,-.4,d=.09) for i in range(30)];[clank(S('s18')+.15+.35*i,.30,1.6+.1*i,-.4) for i in range(5)]
clank(S('s19')+.04,.4,1.5,-.4);[put(rate(groan,1.5+.1*(i%3)),S('s19')+.08+.16*i,.20,-.4,d=.13) for i in range(5)];put(rate(thud,.55),S('s19',2),1.);put(rate(latch,.7),S('s19',3)+.1,.7,.4)
murmur(S('s20'),2.05,.10);[put(rate(thud,.75),S('s20')+.35+.75*i+j*.18,.34-.12*j) for i in range(3) for j in(0,1)];put(rate(latch,.6),S('s20')+2.08,.7);creak(S('s20')+2.12,.7,.7,.9,-.3);put(rate(gasp,.8),S('s20')+2.70,.35);low(S('s20')+2.1,1.45,.4,36,60,1)
cheer(S('s21'),1.76,.80);run(S('s21'),1.7,.65,15,.95);put(rate(boom,1.),S('s21'),.6,d=.8,fo=.5)
cheer(S('s22'),1.76,.38);put(rate(thud,1.1),S('s22')+.40,.6);put(gasp,S('s22')+.42,.35);[put(rate(glass,1.2+.1*i),S('s22',2)+.03+.21*i,.45,(-1)**i*.4,d=.3) for i in range(4)];put(rate(water,1.6),S('s22',2),.3,d=.7)
horn=lambda t,f,g,pan:put(sum(np.sign(np.sin(2*np.pi*f*q*np.arange(int(.16*SR))/SR)) for q in(1,1.26)),t,g*.10,pan)
put(motor,S('s23'),.6,d=1.7,fo=.2);put(rate(motor,1.5),S('s23'),.4,.4,d=1.7,fo=.2);[horn(S('s23')+x,f,1.,p) for x,f,p in((.12,430,-.4),(.32,430,-.4),(.62,520,.4),(.90,390,.1),(1.08,390,.1),(1.40,480,-.3))];cheer(S('s23'),1.7,.30)
put(reg,S('s24')-.03,.5,d=1.);[put(rate(pap,1.6+.1*(i%3)),S('s24')+.1+.13*i,.40,(-1)**i*.3) for i in range(12)];put(rate(reg,1.2),S('s24',2),.45,d=.8);cheer(S('s24',2),.85,.28)
put(gasp,S('s25')+.05,.45);put(ding,S('s25',2),.55);[put(rate(splat,1.5+.1*(i%3)),S('s25')+.95+.12*i,.35,(-1)**i*.5,d=.2) for i in range(7)];cheer(S('s25',2),.85,.35)
cheer(S('s26'),1.76,.60);[put(rate(step,.9),S('s26')+.2222*i,.6,(-1)**i*.4) for i in range(8)];[put(rate(thud,1.5),S('s26')+.4444*i,.5) for i in range(4)]
[(put(rate(thud,.8),S('s27')+.20+.4444*i,1.),clank(S('s27')+.20+.4444*i,.6,.8+.05*i),put(rate(cr,1.3),S('s27')+.21+.4444*i,.40,d=.35)) for i in range(4)];cheer(S('s27',2),.85,.45)
low(S('s28'),.85,.35,38,38);put(gulp,S('s28')+.35,.45);put(rate(ding,1.2),S('s28',2),.45);cheer(S('s28',2),.85,.35)
hz=np.convolve(rg.normal(0,1,int(1.7*SR)),np.ones(12)/12,'same');put(hz/abs(hz).max(),S('s29'),.13,fo=.2);put(rate(thud,.9),S('s29')+.03,.6);[put(rate(spark,2.4),S('s29')+.35+.16*i,.10,.5,d=.06) for i in range(5)];put(rate(ding,.5),S('s29',2),.32)
clank(S('s30')+.04,.35,1.5,-.4);put(rate(ding,1.33),S('s30',2),.30);put(sniff,S('s30',2)+.40,.45,.4)
shuffle(S('s31')+.05,.6,.35);put(rate(flip,.8),S('s31')+.62,.6);put(sta,S('s31',2)-.02,.95);put(rate(thud,.6),S('s31',2),.8)
put(rate(pap,1.1),S('s32')+.05,.45);put(rate(thud,.55),S('s32')+.62,1.);put(rate(gasp,.85),S('s32')+.66,.5);put(gulp,S('s32')+1.25,.45)
put(rate(wh,.6),S('s32',4)-.12,.4);creak(S('s32',4)+.25,.5,.5,.9);[put(rate(cr,1.+.15*i),S('s32',4)+.35+.38*i,.35+.08*i,(-1)**i*.4,d=.4) for i in range(4)];low(S('s32',4),1.75,.6,36,58,1)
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
dr=int(S('s1')*SR);q0=int(S('s19',3.9)*SR);q1=int(S('s21')*SR);G=np.full(N,1.10);r=int(.03*SR);G[:dr]=.88;G[dr-r:dr]=np.linspace(.88,1.10,r);G[q0:q1]=.80;G[q1-r:q1]=np.linspace(.80,1.10,r);mix*=G[:,None]
mix=np.tanh(mix*.8)/.8;mix[-int(.05*SR):]*=np.linspace(1,0,int(.05*SR))[:,None];sf.write('/tmp/raw8.wav',mix,SR)
subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/raw8.wav','-af','volume=-1.0dB,alimiter=limit=0.74:attack=3:release=60:level=false','-ar','48000',sys.argv[1]]);print('END',plan.END)
