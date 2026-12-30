"""mix.py out.wav : song edited on the beat grid, effects on the action, narrator on top, main part louder than the hook"""
import subprocess,numpy as np,soundfile as sf,sys,os,glob,json
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D);import plan
SR=48000;B=plan.B;N=int((plan.END+.02)*SR);mix=np.zeros((N,2));P=D+'/..'
def rd(f,ch=1,af=None):
    r=subprocess.run(['ffmpeg','-v','error','-i',f]+(['-af',af] if af else [])+['-f','f32le','-ac',str(ch),'-ar',str(SR),'-'],capture_output=True).stdout;y=np.frombuffer(r,np.float32).astype(float);return y.reshape(-1,2) if ch==2 else y
def fx(n,trim=True):
    a,b=n.split('/') if '/' in n else ('*',n);f=sorted(glob.glob(f'{P}/{a}/sfx/{b}.*'))[0];y=rd(f);y=y/(abs(y).max()+1e-9)
    if trim:y=y[max(0,np.nonzero(abs(y)>.06)[0][0]-150):]
    return y
def rate(y,k):i=np.arange(0,len(y)-1,k);return np.interp(i,np.arange(len(y)),y)
def put(y,t,g,pan=0.,fo=.02,d=None):
    y=y.copy();y=y[:int(d*SR)] if d else y;n=min(len(y),int(fo*SR));y[-n:]*=np.linspace(1,0,n);i=int(max(0,t)*SR);y=y[:max(0,N-i)];mix[i:i+len(y),0]+=y*g*np.sqrt((1-pan)/2)*1.41;mix[i:i+len(y),1]+=y*g*np.sqrt((1+pan)/2)*1.41
def loop(y,d):return np.tile(y,int(d*SR/len(y))+1)[:int(d*SR)]
m=rd(P+'/'+plan.MUSIC,2);ml=rd(P+'/'+plan.MUSIC,2,'lowpass=f=420,lowpass=f=900');k=abs(m).max();m/=k;ml/=k
for v,s,l in plan.SONG:
    a=int(round((plan.PH+s*plan.SB)*SR));n=int(round(l*B*SR));f=int(.012*SR);seg=(ml if v<plan.ST['s1'] else m)[a-f if a>=f else 0:a+n].copy()
    if a>=f:seg[:f]*=np.linspace(0,1,f)[:,None]
    seg[-f:]*=np.linspace(1,0,f)[:,None];i=int(round(v*B*SR))-(f if a>=f else 0);j=max(0,i);seg=seg[j-i:][:N-j];mix[j:j+len(seg)]+=seg*.62*(plan.HOOKG if v<plan.ST['s1'] else 1.)
S=lambda k,b=0:(plan.ST[k]+b)*B
# the song steps back for the crashes, splashes and the one sad shot
for t0,d,g in((S('s3')+.78,.55,.35),(S('s8'),.75,.40),(S('s12'),4*B,.42),(S('s18')+.86,.60,.28),(S('s23')+.80,.35,.35),(S('s24')+.86,.55,.25),(S('s33')+.86,.85,.45),(S('s35'),2*B,.30)):
    a=int(t0*SR);n=int(d*SR);e=np.full(n,g);k=int(.10*SR);e[-k:]=np.linspace(g,1,k);mix[a:a+n]*=e[:,None]
pap,flip,ice,reg,pro,sta,pour,door=[fx('hist1_sfx/'+n) for n in('paper','flip','ice','register','projector','stamp','pour','door')]
boom=fx('agent_ep2_sfx/boom');thud=fx('body_hitting_wood_thud');cr=fx('wooden_table_crash_smash');step=fx('footstep_leather_shoe_on_carpet');spl=fx('agent_ep1_sfx/splash');gasp=fx('agent_ep1_sfx/gasp');wh=fx('agent_gag1/whoosh');steel=fx('hb2_train_sfx/steel');water=fx('hb2_train_sfx/water');groan=fx('hb2_train_sfx/groan');whis=fx('hb3_ref_sfx/whistle');rum=fx('hb1_swish_sfx3/rumble');clink=fx('glass_bottle_clink');ding=fx('boys01_sfx/ding');glass=fx('hb1_swish_sfx3/glass')
put(loop(water,S('s1')),0,.16,fo=.2);put(rate(groan,.7),.2,.22,d=2.2,fo=.3)
for k in('h2','h3'):put(rate(pap,1.1),S(k)-.10,.35)
put(boom,S('h2')+.26,.40,.3,d=1.2,fo=.3);put(boom,S('h3')+.18,.50,d=1.4,fo=.3)
for i in range(7):put(rate(sta,2.0),S('h3')+.35+.16*i,.10,.3)
put(rate(wh,.6),S('s1')-.5,.5);put(rate(thud,.6),S('s1'),.8);put(rate(whis,.55),S('s1')+.12,.30,d=1.2,fo=.2)
for k in('s2','s4','s5','s9','s13','s15','s17','s20','s22','s26','s27','s28','s29','s31','s32','s33','s34'):put(pap,S(k)-.09,.34)
for i in range(4):put(rate(step,1.4),S('s2',i)+.02,.40,(-1)**i*.3);put(rate(clink,1.3+.1*i),S('s2',i)+.12,.16)
put(boom,S('s3')+.79,1.0,.2,d=1.0,fo=.3);put(cr,S('s3')+.82,.6,.3,d=1.);put(steel,S('s3')+.8,.4,d=.8,fo=.2)
for i in range(5):put(rate(step,1.2),S('s4',i*.75)+.03,.5,(-1)**i*.3)
put(sta,S('s5')+.05,.7);put(rate(sta,1.3),S('s5',2),.5);put(rate(wh,.6),S('s6')+.05,.45);put(ding,S('s6',2),.35);put(rate(wh,.9),S('s7')+.02,.5)
for i in range(4):put(rate(ice,.6+.08*i),S('s7')+.05+.12*i,.5)
put(spl,S('s7')+.05,.55);put(rate(cr,.8),S('s8'),.7,d=.9,fo=.2);put(ice,S('s8')+.05,.7);put(rate(ice,.7),S('s8')+.35,.6);put(steel,S('s8'),.5,d=.85,fo=.2)
put(rate(groan,.9),S('s9')+.1,.35,d=1.4,fo=.3);put(gasp,S('s10')+.6,.4);put(rate(thud,1.3),S('s10',2)+.05,.6);put(rate(ding,1.2),S('s11',2),.30)
put(rate(groan,.6),S('s12'),.5,d=1.7,fo=.4);put(loop(water,4*B),S('s12'),.25,fo=.2)
for i in range(6):put(rate(step,1.5),S('s13')+.14*i,.35+.05*i,.6-.1*i)
put(rate(wh,1.2),S('s13')+.80,.7,-.2);[put(rate(step,1.5),S('s14')+.14*i,.42-.05*i,-.3-.08*i) for i in range(7)];put(rate(flip,.8),S('s14',1.6),.4)
put(rate(pap,1.4),S('s15',2)+.05,.45);put(ding,S('s16',1),.55);put(rate(ding,1.5),S('s16',1)+.16,.35);put(rate(ding,2),S('s16',1)+.32,.25);put(reg,S('s16',1),.35)
put(rate(whis,.45),S('s17')+.05,.35,d=1.3,fo=.2);put(rate(rum,.8),S('s18')+.05,.4,d=.8);put(boom,S('s18')+.87,1.25,d=.95,fo=.2);put(rate(boom,.7),S('s18')+.88,.7,d=.9,fo=.2)
for i in range(11):put(rate(step,1.3+.03*(i%3)),S('s19')+.15*i,.45,(-1)**i*.4)
put(gasp,S('s19')+.3,.35,-.4);put(rate(wh,1.),S('s20')+.55,.5);put(ding,S('s20',2),.55);put(rate(ding,1.5),S('s20',2)+.14,.35)
for i in range(9):put(rate(wh,1.5),S('s21')+.19*i,.32+.03*i,.3)
put(loop(water,4*B),S('s21'),.4,fo=.1);put(gasp,S('s21')+.7,.35);put(rate(wh,.8),S('s23')+.05,.55);put(spl,S('s23')+.82,1.2)
put(rate(loop(water,3),.5),S('s24'),.3,d=1.7,fo=.1);put(rate(thud,.75),S('s24')+.86,1.35);put(steel,S('s24')+.87,.75,d=.9,fo=.3);put(rate(ding,.8),S('s24')+1.0,.25)
put(loop(water,6*B),S('s25'),.09,fo=.2);put(rate(wh,.55),S('s26')-.55,.55);put(rate(thud,.55),S('s26'),.8)
put(sta,S('s27',1),.8);put(rate(steel,1.3),S('s27',1),.25,d=.5);put(rate(flip,.9),S('s28',2),.4);put(rate(ding,1.4),S('s29',2),.25);put(rate(sta,.6),S('s30'),1.0);put(rate(thud,.6),S('s30'),.9);put(rate(wh,1.3),S('s30')+.1,.3);put(rate(wh,1.3),S('s30')+.4,.3)
for i in range(5):put(rate(step,1.2),S('s31',i*.75)+.03,.45,(-1)**i*.3)
put(rate(whis,.55),S('s31',2),.35,d=.9,fo=.2);[put(rate(flip,1.1+.06*i),S('s32')+.16*i,.26,(-1)**i*.5) for i in range(11)]
n=int(.80*SR);x=np.arange(n)/SR;ring=(np.sin(2*np.pi*1480*x)+.8*np.sin(2*np.pi*1865*x)+.4*np.sin(2*np.pi*3720*x))*(.55+.45*np.sign(np.sin(2*np.pi*21*x)))*np.minimum(1,x*60)*np.exp(-x*1.1);put(ring/abs(ring).max(),S('s33',2),.50,.4,fo=.15)
put(rate(sta,1.6),S('s34')+.02,.4);put(gasp,S('s34',2),.4);put(sta,S('s35')+.17,1.1);put(rate(thud,1.5),S('s35')+.17,.6)
put(loop(water,8*B),S('s36'),.14,fo=.4);put(rate(groan,.7),S('s36')+.2,.25,d=2.2,fo=.3)
for i in range(12):put(rate(sta,2.0),S('s36')+1.1+.16*i,.10,.3)
def vo(y,id,g):
    f='/tmp/_v.wav';sf.write(f,y,SR);y=rd(f,1,f'atempo={plan.TEMPO[id]},highpass=f=80,acompressor=threshold=-20dB:ratio=4:attack=4:release=120:makeup=6,equalizer=f=2600:t=q:w=1:g=2.5');y=y/abs(y).max();t=plan.VT[id];i=int(t*SR);e=np.ones(N);a=max(0,i-4000);b=min(N,i+len(y)+4000);e[a:b]=.42;e[a:a+4000]=np.linspace(1,.42,4000);e[b-4000:b]=np.linspace(.42,1,4000);mix[:]*=e[:,None];put(y,t,g)
def cut(f,id):
    y=rd(f);o=np.zeros(int(8*SR))
    for a,b,d in plan.CUT[id]:
        z=y[int(a*SR):int(b*SR)];z=z*np.minimum(1,np.minimum(np.arange(len(z))/480,np.arange(len(z))[::-1]/960));i=int((a+d)*SR);o[i:i+len(z)]+=z
    return o[:np.nonzero(o)[0][-1]]
vo(cut(D+'/audition/n1_b.mp3','n1'),'n1',.95);vo(cut(D+'/audition/n2_a.mp3','n2'),'n2',1.0)
dr=int(S('s1')*SR);q0=int(S('s25')*SR);q1=int(S('s26')*SR);G=np.full(N,1.42);r=int(.03*SR);G[:dr]=.80;G[dr-r:dr]=np.linspace(.80,1.42,r);G[q0:q1]=1.0;G[q1-r:q1]=np.linspace(1.0,1.42,r);mix*=G[:,None]
mix=np.tanh(mix*.8)/.8;mix[-int(.05*SR):]*=np.linspace(1,0,int(.05*SR))[:,None];sf.write('/tmp/raw3.wav',mix,SR)
subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/raw3.wav','-af','volume=-1.0dB,alimiter=limit=0.79:attack=3:release=60:level=false','-ar','48000',sys.argv[1]]);print('END',plan.END)
