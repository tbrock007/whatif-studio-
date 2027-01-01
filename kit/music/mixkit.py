"""mixkit.py : the sound effect helpers every history episode uses. new in hist9 : the song already holds the drums, so effects stay under it"""
import subprocess,numpy as np,soundfile as sf,os,glob
SR=48000;P=os.path.dirname(os.path.abspath(__file__))+'/../../episodes';rg=np.random.default_rng(5)
def rd(f,ch=1,af=None):
    r=subprocess.run(['ffmpeg','-v','error','-i',f]+(['-af',af] if af else [])+['-f','f32le','-ac',str(ch),'-ar',str(SR),'-'],capture_output=True).stdout;y=np.frombuffer(r,np.float32).astype(float);return y.reshape(-1,2) if ch==2 else y
def fx(n,trim=True):
    a,b=n.split('/') if '/' in n else ('*',n);f=sorted(glob.glob(f'{P}/{a}/sfx/{b}.*'))[0];y=rd(f);y=y/(abs(y).max()+1e-9)
    return y[max(0,np.nonzero(abs(y)>.06)[0][0]-150):] if trim else y
def rate(y,k):i=np.arange(0,len(y)-1,k);return np.interp(i,np.arange(len(y)),y)
class Mix:
    def __init__(s,plan,song,fxg=.55):
        s.B=plan.B;s.plan=plan;s.N=int((plan.END+.02)*SR);s.mix=np.zeros((s.N,2));m=rd(song,2);n=min(len(m),s.N);s.mix[:n]=m[:n];s.fx=np.zeros((s.N,2));s.fxg=fxg
        F=lambda n:fx(n);s.pap,s.flip,s.sta,s.gav,s.pour=[F('hist1_sfx/'+n) for n in('paper','flip','stamp','gavel','pour')];s.gasp,s.gulp,s.splat,s.sniff,s.latch=[F('agent_ep1_sfx/'+n) for n in('gasp','gulp_a','splash','sniff','latch')]
        s.boom,s.slurp,s.spark=[F('agent_ep2_sfx/'+n) for n in('boom','slurp','spark')];s.wh=F('agent_gag1/whoosh');s.thud=F('body_hitting_wood_thud');s.cr=F('wooden_table_crash_smash');s.step=F('footstep_leather_shoe_on_carpet');s.groan,s.motor,s.steel,s.water,s.morn=[F('hb2_train_sfx/'+n) for n in('groan','motor','steel','water','morning')];s.ding=F('boys01_sfx/ding');s.snore=F('boys01_sfx/snore');s.reg=F('register');s.glass=F('glass')
    def S(s,k,b=0):return (s.plan.ST[k]+b)*s.B
    def put(s,y,t,g,pan=0.,fo=.02,d=None):
        y=y.copy();y=y[:int(d*SR)] if d else y;n=min(len(y),int(fo*SR));y[-n:]*=np.linspace(1,0,n);i=int(max(0,t)*SR);y=y[:max(0,s.N-i)];s.fx[i:i+len(y),0]+=y*g*np.sqrt((1-pan)/2)*1.41;s.fx[i:i+len(y),1]+=y*g*np.sqrt((1+pan)/2)*1.41
    def crowd(s,t,d,g,f=26):y=np.convolve(rg.normal(0,1,int(d*SR)),np.ones(f)/f,'same');x=np.arange(len(y))/SR;y*=.5+.5*np.sin(x*31)*np.sin(x*17+1);s.put(y/abs(y).max(),t,g,fo=.1)
    def cheer(s,t,d,g):s.crowd(t,d,g);[s.put(rate(s.gasp,1.1+.1*(i%4)),t+.1+.23*i,g*.35,(-1)**i*.5) for i in range(int(d/.23))]
    def run(s,t,d,g=.35,r=9,k=1.):[s.put(rate(s.step,k*(1.0+.08*(i%4))),t+i/r,g*(.8+.2*(i%2)),(-1)**i*.35) for i in range(int(d*r))]
    def clank(s,t,g=.5,k=1.,pan=0):x=np.arange(int(.5*SR))/SR;s.put(sum(a*np.sin(2*np.pi*f*k*x)*np.exp(-x*q) for f,a,q in((310,1,9),(733,.8,12),(1187,.6,16),(2210,.4,24),(3340,.25,30))),t,g*.5,pan)
    def tone(s,t,f0,f1,d,g,pan=0):n=int(d*SR);x=np.arange(n)/SR;f=np.linspace(f0,f1,n);y=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-x*3/d);s.put(y,t,g,pan)
    def finish(s,out,dir_,vo=(('n1',.95),('n2',1.)),duck=.45,main=None,hookg=1.,drive=1.):
        """voices on top; the song ducks under them. main: beat where the quiet hook ends"""
        m=s.mix+s.fx*s.fxg
        if main is not None:i=int(main*s.B*SR);r=int(.03*SR);G=np.ones(s.N);G[:i]=hookg;G[i-r:i]=np.linspace(hookg,1,r);m*=G[:,None]
        for id,g in vo:
            f=sorted(glob.glob(f'{dir_}/audition/{id}.*'))[0];y=rd(f,1,'highpass=f=80,acompressor=threshold=-20dB:ratio=4:attack=4:release=120:makeup=6,equalizer=f=2600:t=q:w=1:g=2.5');y/=abs(y).max();t=s.plan.VT[id];k=max(0,int(-t*SR));y=y[k:];i=int(max(0,t)*SR);e=np.ones(s.N);a,b=max(0,i-4000),min(s.N,i+len(y)+4000);e[a:b]=duck;e[a:a+4000]=np.linspace(1 if a else duck,duck,4000);e[b-4000:b]=np.linspace(duck,1,4000);m*=e[:,None];m[i:i+len(y)]+=(y*g)[:s.N-i,None]
        m=np.tanh(m*.8*drive)/.8;m[-int(.05*SR):]*=np.linspace(1,0,int(.05*SR))[:,None];sf.write('/tmp/_raw.wav',m,SR);subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/_raw.wav','-af','alimiter=limit=0.84:attack=3:release=60:level=false','-ar','48000',out])
