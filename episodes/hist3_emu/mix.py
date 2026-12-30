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
    a=int(round((plan.PH+s*plan.SB)*SR));n=int(round(l*B*SR));f=int(.012*SR);seg=(ml if v<plan.ST['s1'] else m)[a-f if a>=f else 0:a+n].copy()
    if a>=f:seg[:f]*=np.linspace(0,1,f)[:,None]
    seg[-f:]*=np.linspace(1,0,f)[:,None];i=int(round(v*B*SR))-(f if a>=f else 0);j=max(0,i);seg=seg[j-i:][:N-j];mix[j:j+len(seg)]+=seg*.62*(plan.HOOKG if v<plan.ST['s1'] else 1.)
S=lambda k,b=0:(plan.ST[k]+b)*B
# the song steps back for the big hits
for t0,d,g in((S('s3')+.68,.50,.40),(S('s10'),.55,.55),(S('s13')+.84,.85,.30),(S('s17')+.82,.55,.32),(S('s21',3.4),.6*B,.5),(S('s29',1),.3,.5),(S('s30',1),.3,.5),(S('s31',2),.45,.4)):
    a=int(t0*SR);n=int(d*SR);e=np.full(n,g);k=int(.10*SR);e[-k:]=np.linspace(g,1,k);mix[a:a+n]*=e[:,None]
pap,flip,reg,pro,sta,door,gun=[fx('hist1_sfx/'+n) for n in('paper','flip','register','projector','stamp','door','gun')]
boom=fx('agent_ep2_sfx/boom');spark=fx('agent_ep2_sfx/spark');thud=fx('body_hitting_wood_thud');cr=fx('wooden_table_crash_smash');step=fx('footstep_leather_shoe_on_carpet');gasp=fx('agent_ep1_sfx/gasp');bite=fx('agent_ep1_sfx/bite');gulp=fx('agent_ep1_sfx/gulp_a');latch=fx('agent_ep1_sfx/latch');wh=fx('agent_gag1/whoosh');steel=fx('hb2_train_sfx/steel');motor=fx('hb2_train_sfx/motor');whis=fx('hb3_ref_sfx/whistle');coins=fx('agent_gag1/coins');skid=fx('shoe_squeak_slide');ding=fx('boys01_sfx/ding');water=fx('hb2_train_sfx/water');glass=fx('hb1_swish_sfx3/glass')
def grunt(d=.42,f=62,g=1.):                                       # emu drum: low chest thump
    x=np.arange(int(d*SR))/SR;y=(np.sin(2*np.pi*f*x)+.7*np.sin(2*np.pi*2*f*x+.4)+.35*np.sin(2*np.pi*3*f*x))*np.minimum(1,x*90)*np.exp(-x*7)*(1+.5*np.sin(2*np.pi*27*x));return np.tanh(1.8*y)*g
def drum(t,n=2,g=.5,pan=0,gap=.17,f=62):[put(grunt(f=f*(1-.05*i)),t+gap*i,g,pan) for i in range(n)]
def chew(t,d,g=.3,pan=0):[put(rate(bite,1.2+.06*(i%3)),t+i*.105*2,g*(.8+.2*(i%2)),pan,d=.14) for i in range(int(d/.21))]
def mg(t,d,g=.8,pan=0,r=11):[put(rate(gun,1.35+.05*(i%3)),t+i/r,g,pan+.1*(-1)**i,fo=.05,d=.16) for i in range(int(d*r))]
def run(t,d,g=.35,r=9):[put(rate(step,1.0+.08*(i%4)),t+i/r,g*(.8+.2*(i%2)),(-1)**i*.45) for i in range(int(d*r))]
def eng(t,d,g=.35,k=1.):put(loop(rate(motor,k),d),t,g,fo=.12)
chew(.05,3.3,.16);put(rate(latch,.8),1.0,.35);put(rate(pap,1.1),S('h2')-.10,.35);drum(S('h2')+.15,2,.45);chew(S('h2')+.5,1.2,.26);put(rate(pap,1.1),S('h3')-.10,.35);run(S('h3'),1.7,.20,8);put(ding,S('h3')+.06,.18)
put(rate(wh,.6),S('s1')-.5,.5);put(rate(thud,.6),S('s1'),.8)
for i in range(10):put(rate(flip,.8+.07*i),S('s1')+.07*i,.30,(-1)**i*.5)
drum(S('s1',2),3,.55)
for k in('s2','s4','s6','s9','s11','s14','s18','s20','s21','s25','s26','s28','s32'):put(pap,S(k)-.09,.34)
chew(S('s2')+.05,1.6,.42,-.3);put(gasp,S('s2',2),.45,.3);run(S('s3'),1.75,.45,10);put(cr,S('s3')+.70,1.0,d=.9,fo=.2);put(rate(cr,1.4),S('s3')+.78,.5,.3,d=.6);drum(S('s3')+1.3,2,.45)
put(rate(gasp,1.1),S('s4')+.5,.3,-.3);[put(rate(wh,1.1+.1*i),S('s5')+.72+.12*i,.35,(i-1)*.5) for i in range(3)];[put(rate(thud,1.1-.1*i),S('s5')+.88+.12*i,.6,(i-1)*.5) for i in range(3)]
put(rate(steel,1.3),S('s6')+.18,.35,d=.4);put(latch,S('s6')+.2,.7);put(rate(latch,.8),S('s6')+.5,.6);put(coins,S('s7')+.02,.9,d=.85,fo=.1);put(rate(coins,.8),S('s7')+.2,.5,d=.6,fo=.1)
put(pro,S('s8')+.05,.45,fo=.2,d=1.7);put(ding,S('s8',1),.35);drum(S('s9')+.4,2,.5);drum(S('s9')+1.05,2,.4,.4,f=70)
mg(S('s10')+.02,1.65,.85);run(S('s10')+.2,1.5,.45,13);put(rate(wh,.9),S('s10')+.1,.45);drum(S('s10')+1.1,2,.4,-.4)
put(rate(pap,.8),S('s11')+.75,.55);put(rate(flip,.8),S('s11')+.82,.45);put(loop(water,4*B),S('s12'),.14,fo=.1);run(S('s12'),1.7,.45,7);drum(S('s12')+.2,3,.55);drum(S('s12')+1.1,3,.5,.3,f=70)
mg(S('s13')+.02,.80,.9);put(latch,S('s13')+.88,1.2);put(rate(steel,1.5),S('s13')+.88,.6,d=.5);put(spark,S('s13')+.95,.5,d=.6,fo=.1);put(rate(latch,1.2),S('s13')+1.25,.9);put(rate(latch,1.25),S('s13')+1.45,.9)
eng(S('s14'),1.3,.5,.9);put(skid,S('s14')+.55,.3,d=.5);put(rate(thud,.8),S('s14',2)-.02,1.0);put(rate(steel,1.2),S('s14',2),.35,d=.5)
eng(S('s15'),1.78,.6,1.25);run(S('s15')+.5,1.25,.55,14);put(rate(wh,1.),S('s15')+.85,.6,-.2);put(rate(wh,1.1),S('s15')+1.1,.5,-.2)
eng(S('s16'),1.78,.6,1.15)
for i in range(7):put(rate(thud,1.2+.1*(i%3)),S('s16')+.05+.242*i,.65,(-1)**i*.3)
mg(S('s16')+.2,.3,.5);mg(S('s16')+.9,.4,.5);eng(S('s17'),.86,.65,1.35);put(boom,S('s17')+.84,.8,d=.8,fo=.2);put(cr,S('s17')+.84,1.2,d=.95,fo=.1);put(steel,S('s17')+.86,.5,d=.8,fo=.2);drum(S('s17')+1.4,2,.45,.3)
put(rate(wh,.8),S('s18')+.1,.3);put(rate(whis,.8),S('s18',2)-.05,.30,d=.4,fo=.1);drum(S('s18',2)+.2,2,.55)
[put(rate(step,.95),S('s19',i*.8)+.04,.45,(-1)**i*.25) for i in range(5)];[put(coins,S('s19',i)+.05,.16,d=.3) for i in range(4)];put(rate(flip,.8),S('s20')+.1,.4);put(sta,S('s20',2),.8)
[put(rate(sta,1.5),S('s21')+.05+.22*i,.22) for i in range(5)];put(ding,S('s21',2),.5);put(rate(ding,1.5),S('s21',2)+.14,.3)
n=int(6*B*SR);rg=np.random.default_rng(4);w=np.convolve(rg.normal(0,1,n),np.ones(160)/160,'same');w*=.6+.4*np.sin(np.arange(n)/SR*2.1);put(w/abs(w).max(),S('s22'),.10,fo=.2);put(ding,S('s22')+.12,.10)
put(rate(wh,.55),S('s23')-.55,.6);put(rate(boom,1.1),S('s23'),.5,d=.8,fo=.2);[put(rate(thud,.6),S('s23',i),.7) for i in range(4)];put(rate(steel,1.2),S('s23',1),.35,d=.5)
put(ding,S('s24')+.02,.8);put(ding,S('s24')+.22,.7);put(rate(wh,1.),S('s24')+.05,.4);[put(rate(sta,2.),S('s25')+.07*i,.18) for i in range(10)];[put(rate(sta,2.2),S('s25',2)+.07*i,.18) for i in range(9)];put(reg,S('s25',3.3),.4)
put(rate(pap,1.6),S('s26')+.1,.4);put(sta,S('s26',2),.8);put(rate(ding,.7),S('s26',2)+.02,.45);put(rate(skid,.8),S('s27')+.05,.25,d=.4);drum(S('s27')+.35,1,.6)
[chew(S('s28')+.02+.05*i,1.65,.40,(i-1)*.5) for i in range(3)]
for k,b in(('s29',1),('s30',1),('s31',2)):put(rate(pap,1.2),S(k)-.06,.3);put(sta,S(k,b),1.25 if b==1 else 1.5);put(rate(thud,.8 if b==1 else .55),S(k,b),.8 if b==1 else 1.3)
put(door,S('s31',2)+.02,.8);[drum(S('s32',i)+.03,2,.5,(-.5,.5,0,.3)[i],f=56+7*i) for i in range(4)];run(S('s32'),1.6,.2,9)
put(rate(ding,1.9),S('s33')+.02,.6);put(rate(ding,2.3),S('s33')+.16,.35);put(rate(coins,1.2),S('s33')+.5,.4,d=.4);put(sta,S('s33',2),.6);put(reg,S('s33',2),.55)
put(rate(wh,.7),S('s34')-.3,.4);chew(S('s34')+.2,3.0,.30);drum(S('s34',2),2,.55);put(ding,S('s34')+.05,.3)
def vo(y,id,g):
    f='/tmp/_v.wav';sf.write(f,y,SR);y=rd(f,1,f'atempo={plan.TEMPO[id]},highpass=f=80,acompressor=threshold=-20dB:ratio=4:attack=4:release=120:makeup=6,equalizer=f=2600:t=q:w=1:g=2.5');y=y/abs(y).max();t=plan.VT[id];i=int(t*SR);e=np.ones(N);a=max(0,i-4000);b=min(N,i+len(y)+4000);e[a:b]=.42;e[a:a+4000]=np.linspace(1,.42,4000);e[b-4000:b]=np.linspace(.42,1,4000);mix[:]*=e[:,None];put(y,t,g/max(FXG,.01))
def cut(f,id):
    y=rd(f);o=np.zeros(int(8*SR))
    for a,b,d in plan.CUT[id]:
        z=y[int(a*SR):int(b*SR)];z=z*np.minimum(1,np.minimum(np.arange(len(z))/480,np.arange(len(z))[::-1]/960));i=int((a+d)*SR);o[i:i+len(z)]+=z
    return o[:np.nonzero(o)[0][-1]]
vo(cut(D+'/audition/n1_a.mp3','n1'),'n1',.95);vo(cut(D+'/audition/n2_b.mp3','n2'),'n2',1.0)
dr=int(S('s1')*SR);q0=int(S('s22')*SR);q1=int(S('s23')*SR);G=np.full(N,1.12);r=int(.03*SR);G[:dr]=.95;G[dr-r:dr]=np.linspace(.95,1.12,r);G[q0:q1]=1.0;G[q1-r:q1]=np.linspace(1.0,1.12,r);mix*=G[:,None]
mix=np.tanh(mix*.8)/.8;mix[-int(.05*SR):]*=np.linspace(1,0,int(.05*SR))[:,None];sf.write('/tmp/raw3.wav',mix,SR)
subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/raw3.wav','-af','volume=-1.0dB,alimiter=limit=0.79:attack=3:release=60:level=false','-ar','48000',sys.argv[1]]);print('END',plan.END)
