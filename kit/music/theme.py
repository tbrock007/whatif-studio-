"""theme.py : the One Problem History sound. one original quirky riff, pumping bass, kick on every beat, real instruments on top.
an episode lists its sections and picks the lead instruments; the stops go where the jokes are. costs nothing.
needs a work folder with npm generaluser + spessasynth_core, render.mjs and heys.npy (see hey.py)"""
import json,os,random,subprocess,numpy as np,soundfile as sf
from pedalboard import Pedalboard as PB,Compressor,Reverb,HighpassFilter,LowpassFilter,LowShelfFilter,HighShelfFilter,PeakFilter,Distortion,Limiter,Gain
SR=48000;NM={n:i for i,n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
P=lambda s:NM[s[:-1]]+12*(int(s[-1])+1);LS=lambda s:[(None if a=='r' else P(a),float(d)) for a,d in(x.split(':') for x in s.split())]
# ---- the tune (original). A is the earworm, B opens it up
A=['E5:.5 r:.25 E5:.25 G5:.5 E5:.5 B5:.5 r:.25 A#5:.25 B5:.5 r:.5','A5:.5 r:.25 A5:.25 C6:.5 A5:.5 B5:.5 G5:.5 E5:.5 r:.5','E5:.5 r:.25 E5:.25 G5:.5 E5:.5 B5:.5 r:.25 A#5:.25 B5:.5 r:.5','A5:.25 G5:.25 F#5:.5 D#5:.5 F#5:.5 E5:.5 r:.5 E5:.5 r:.5'];AC=['Em','Am','Em','B7E']
Bm=['G5:.75 F#5:.25 E5:.5 D#5:.5 E5:.5 B4:.5 r:.5 B4:.5','A5:.75 G5:.25 F#5:.5 E5:.5 F#5:.5 B4:.5 r:.5 B4:.5','C6:.75 B5:.25 A5:.5 G5:.5 A5:.5 E5:.5 G5:.5 A5:.5','B5:.25 C6:.25 B5:.25 A#5:.25 B5:.5 F#5:.5 D#5:.5 F#5:.5 B4:.5 r:.5'];BC=['Em','B7','Am','B7']
CH={'Em':(40,('E4','G4','B4')),'Am':(33,('E4','A4','C5')),'B7':(35,('D#4','A4','B4')),'C':(36,('E4','G4','C5')),'D':(38,('F#4','A4','D5'))}
PROG=dict(acc=(21,106,62,16),clar=(71,100,48,18),pizz=(45,120,72,22),glock=(9,74,84,26),bassoon=(70,114,58,16),tpt=(59,100,56,18),bone=(57,110,70,18),brass=(61,96,64,18),whistle=(78,74,76,30),banjo=(105,108,34,12),stab=(21,96,96,12),chunk=(105,96,30,10),fiddle=(110,96,44,20),upr=(32,122,64,4),upr2=(32,118,64,4),tuba=(58,112,64,10),harm=(22,98,56,18),piano=(3,104,60,14),gtr=(25,96,36,12),clarlow=(71,100,52,16),marimba=(12,110,80,16))
FL=dict(acc='accordion',stab='accordion',clar='clarinet',clarlow='clarinet',pizz='pizzicato_strings',bassoon='bassoon',bone='trombone',banjo='banjo',chunk='banjo',fiddle='violin',tuba='tuba',upr='acoustic_bass',harm='harmonica',tpt='muted_trumpet',gtr='acoustic_guitar_steel',piano='honkytonk_piano')
LEAD='acc clar pizz glock bassoon tpt bone brass whistle banjo fiddle harm piano clarlow marimba'.split()
class Song:
    def __init__(s,work,length,bpm=135.,seed=7):s.W=work;s.B=60/bpm;s.LEN=length;s.T={};s.kick=[];s.clap=[];s.bass=[];s.heys=[];s.mute=[];s.quiet=[];random.seed(seed);s.rg=np.random.default_rng(seed)
    def add(s,tr,b,d,n,v,h=.004):s.T.setdefault(tr,[]).append((max(0,b*s.B+random.gauss(0,h)),max(.04,d*s.B),int(n),int(max(1,min(127,v+random.gauss(0,4))))))
    def mel(s,tr,b,m,v,k=0,st=.62,upto=99):
        b0=b
        for n,d in LS(m):
            if n is not None and b-b0<upto-.01:s.add(tr,b,d*(st if d<=.5 else .8),n+k,v+(9 if (b*2)%1<.01 else -4))
            b+=d
    def bar(s,b,i,part='A',k=0,lead=('acc','clar','pizz'),n=4,chunk=1,hat=1,fill=0,octs=None,bv=1.):
        m,c=((A,AC) if part=='A' else (Bm,BC));m=m[i%4];c=c[i%4]
        for j,l in enumerate(lead):s.mel(l,b,m,108,k+(octs or {}).get(l,dict(glock=12,bassoon=-24,bone=-24,clarlow=-12,brass=-12,piano=0,whistle=12,banjo=0,fiddle=0,pizz=-12,marimba=-12).get(l,0)),upto=n)
        for q in range(n):
            cc=c if c in CH else ('B7' if q<2 else 'Em');r,v=CH[cc];nb=b+q;s.kick.append((nb,1.));s.bass.append((nb,1.,r+k,bv));s.add('upr',nb+.06,.40,r+k,120);s.add('upr',nb+.5,.42,r+k+(12 if q%2 else 0),124)
            if q%2:s.clap.append((nb,1.));s.add('kit',nb,.2,38,84)
            if chunk:
                for x in v:s.add('stab',nb+.5,.22,P(x)+k,100);s.add('chunk',nb+.5,.2,P(x)+k,92)
                s.add('tuba',nb,.42,(r if r>=35 else r+12)+k+(0 if q%2==0 else 7 if r<38 else -5),104)
            if hat:s.add('kit',nb+.5,.12,70,118);s.add('kit',nb+.5,.12,69,100);s.add('kit',nb+.5,.1,37,70);s.add('kit',nb+.25,.06,70,66);s.add('kit',nb+.75,.06,70,74)
            if fill and q==n-1:[s.add('kit',nb+.25*j,.1,x,100+6*j) for j,x in enumerate((38,45,43,41))]
    def hit(s,b,c='Em',k=0,g=1.,d=.5):
        r,v=CH[c];s.kick.append((b,1.2));s.clap.append((b,1.2));s.bass.append((b,d,r+k,1.05));s.add('upr',b,d,r+k,126,.001)
        for x in v:s.add('stab',b,d,P(x)+k,122,.001);s.add('brass',b,d,P(x)+k,int(112*min(1,g)),.001)
        s.add('tuba',b,d,(r if r>=35 else r+12)+k,122,.001);s.add('kit',b,.7,49,int(96*g));s.add('kit',b,.2,38,118)
    def roll(s,b,n,a=40,z=112):[s.add('kit',b+i/8,.1,38,a+(z-a)*i/(n*8),.001) for i in range(int(n*8))]
    def hey(s,b,g=1.):s.heys.append((b,g))
    def _samp(s,ins,n,C={}):
        if (ins,n) in C:return C[ins,n]
        os.makedirs(s.W+'/fluid',exist_ok=True);f=f'{s.W}/fluid/{ins}_{n}.mp3';FN='C Db D Eb E F Gb G Ab A Bb B'.split()
        if not os.path.exists(f):subprocess.run(['curl','-sf','--retry','3','-o',f,f'https://raw.githubusercontent.com/gleitz/midi-js-soundfonts/gh-pages/FluidR3_GM/{ins}-mp3/{FN[n%12]}{n//12-1}.mp3'])
        y=np.zeros(10)
        if os.path.exists(f):
            y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,'f4').copy()
            if len(y)>1000 and abs(y).max()>0:y/=abs(y).max();y=y[max(0,np.nonzero(abs(y)>.03)[0][0]-40):]
        C[ins,n]=y;return y
    def render(s,out,bass_db=0.,lead_db=0.):
        N=int(s.LEN*SR);rg=s.rg;stem=lambda k:'lead' if k in LEAD else 'kit' if k=='kit' else 'upright' if k=='upr' else 'low' if k=='tuba' else 'chunk';ST={}
        for k,n in s.T.items():p=dict(drum=1,vol=112,rev=14,notes=n) if k=='kit' else dict(prog=PROG[k][0],vol=PROG[k][1],pan=PROG[k][2],rev=PROG[k][3],notes=n);ST.setdefault(stem(k) if k not in('brass',) else 'lead',[]).append(p)
        # each stem has room for 15 parts
        json.dump(dict(len=s.LEN,stems=ST),open(s.W+'/notes.json','w'));subprocess.run(['node','render.mjs','notes.json','.'],cwd=s.W,check=True,stdout=subprocess.DEVNULL)
        rd=lambda n:np.fromfile(f'{s.W}/{n}.f32','f4').reshape(-1,2)[:N].T.astype(float)
        def fluid(st):
            M=np.zeros((2,N))
            for k,ns in s.T.items():
                if k not in FL or stem(k)!=st:continue
                vol=(PROG[k][1]/110)**2;pan=(PROG[k][2]-64)/64
                for t,d,n,v in ns:
                    y=s._samp(FL[k],n);m=min(len(y),int((d+.06)*SR));i=int((t+abs(random.gauss(0,.004)))*SR)
                    if m<200 or i>=N:continue
                    z=y[:m]*(v/112)**1.5*vol;r=min(m,int(.06*SR));z[-r:]*=np.linspace(1,0,r)**1.5;z=z[:N-i];M[0,i:i+len(z)]+=z*(1-max(0,pan));M[1,i:i+len(z)]+=z*(1+min(0,pan))
            return M
        fx=lambda y,*c:PB(list(c))(np.asarray(y,'f4'),SR).astype(float);nm=lambda y,db:y/(np.sqrt((y**2).mean())+1e-9)*10**(db/20)
        two=lambda n:nm(rd(n),-20)+nm(fluid(n),-19) if fluid(n).any() else nm(rd(n),-17)
        lead=fx(two('lead'),HighpassFilter(170),PeakFilter(1100,2.5,.7),PeakFilter(3400,1.5,.8),Compressor(-24,4,3,70),Reverb(.16,.6,.10,.95));ch=fx(two('chunk'),HighpassFilter(230),PeakFilter(900,2,.8),Compressor(-24,4,2,50),Reverb(.12,.7,.07,.97));low=fx(two('low'),HighpassFilter(45),Compressor(-22,3,5,90),Distortion(5)) if 'low' in ST else 0;up=fx(two('upright'),LowShelfFilter(90,3),PeakFilter(900,3,.8),Compressor(-24,5,4,70),Distortion(4),LowpassFilter(4200));kit=fx(rd('kit'),HighpassFilter(180),Compressor(-20,3,2,60),Reverb(.12,.7,.07,.97))
        def put(M,y,t,g,pan=0):
            i=max(0,int(t*SR));y=y[:max(0,N-i)];M[0,i:i+len(y)]+=y*g*(1-max(0,pan));M[1,i:i+len(y)]+=y*g*(1+min(0,pan))
        kk=np.zeros((2,N));bs=np.zeros((2,N));cl=np.zeros((2,N));hy=np.zeros((2,N));duck=np.ones(N);nz=lambda d,q:rg.normal(0,1,int(d*SR))*np.exp(-np.arange(int(d*SR))/SR*q)
        x=np.arange(int(.20*SR))/SR;K=np.sin(2*np.pi*np.cumsum(50+150*np.exp(-x*38)+260*np.exp(-x*190))/SR)*np.exp(-x*17)*np.clip((.20-x)/.03,0,1);K[:len(nz(.012,300))]+=.35*nz(.012,300);K=np.tanh(1.6*K)
        TH=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',os.path.dirname(os.path.abspath(__file__))+'/../../episodes/agent_gag1/sfx/body_hitting_wood_thud.wav','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,'f4').copy();TH/=abs(TH).max();TH=TH[max(0,np.nonzero(abs(TH)>.08)[0][0]-60):]
        for b,g in s.kick:
            for _ in range(4):q=.62+.14*rg.random();y=np.interp(np.arange(0,len(TH)-1,q),np.arange(len(TH)),TH)[:int(.24*SR)];put(kk,y*np.linspace(1,0,len(y))**.6,b*s.B+abs(rg.normal(0,.005)),g*.30,rg.uniform(-.5,.5))
            put(kk,K,b*s.B,g*.8);i=int(b*s.B*SR);m=min(int(.62*s.B*SR),N-i)
            if m>0:u=np.arange(m)/(s.B*SR);duck[i:i+m]=np.minimum(duck[i:i+m],np.clip((u-.045)/.20,0,1)**1.2)
        for b,d,n,g in s.bass:
            f=440*2**((n-69)/12);m=int(d*s.B*SR);x=np.arange(m)/SR;ph=2*np.pi*f*x;y=(1.0*np.sin(ph/2)+1.*np.sin(ph) if f>58 else 1.25*np.sin(ph))+.55*np.sin(2*ph+.3)+.22*np.sin(3*ph)+.10*np.sin(4*ph);y=np.tanh(.9*y)*np.minimum(1,x*350)*np.minimum(1,(m-np.arange(m))/(.012*SR));put(bs,y,b*s.B,g)
        for b,g in s.clap:
            for _ in range(8):y=fx(nz(.13,48+20*rg.random())[None],HighpassFilter(650+500*rg.random()),PeakFilter(1300+800*rg.random(),9,1.2))[0];put(cl,y/abs(y).max(),b*s.B+abs(rg.normal(0,.007)),g*.22,rg.uniform(-.8,.8))
        H=np.load(s.W+'/heys.npy')
        for b,g in s.heys:
            for j in range(24):y=H[rg.integers(len(H))];y=np.interp(np.arange(0,len(y),22050/SR*(.80+.22*rg.random())),np.arange(len(y)),y);put(hy,y,b*s.B-.04+abs(rg.normal(0,.014)),g*.15,rg.uniform(-.9,.9))
        cl=fx(cl,Reverb(.2,.6,.12,.95));hy=fx(hy,HighpassFilter(160),PeakFilter(700,3,.8),Compressor(-18,5,2,80),Distortion(5),Reverb(.22,.5,.16,.95)) if s.heys else hy;bs=fx(bs,LowShelfFilter(60,2.5),LowpassFilter(900))
        soft=.66+.34*duck
        mix=nm(bs,-14.2+bass_db)*duck+nm(up,-15.8)*(.25+.75*duck)+nm(kk,-15.6)+(nm(lead,-15.6+lead_db)+nm(ch,-20.5))*soft+nm(low,-23)*duck+nm(kit,-27)+nm(cl,-24)+nm(hy,-26)
        for a,z,g in s.quiet:i,j=int(a*s.B*SR),int(z*s.B*SR);mix[:,i:j]*=g
        mix=fx(mix,PeakFilter(90,1.5,.8),HighShelfFilter(6500,-2),Compressor(-13,2.2,12,110),Gain(3),Limiter(-1,60));g=np.ones(N)
        for a,z in s.mute:i,j=int(a*s.B*SR),int(z*s.B*SR);k=int(.035*SR);g[i:j]=0;g[i-k:i]=np.linspace(1,0,k)
        sf.write(out,(mix*g).T,SR);return out
