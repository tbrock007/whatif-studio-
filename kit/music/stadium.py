"""stadium.py : college stadium band over a bouncing bass. real recorded brass and drums (kit/music/band, CC0), no game-style synth instruments
the engine was measured from @bizzarehistory.tv's biggest videos (see REFERENCE_beat_carries.md) : 136 bpm, kick on every beat, the bass note BETWEEN the kicks, a new layer every few bars, drop by 6 s, full stops
everything is in beats. layers : line() drumline, engine() kick + bass, low() trombones tubas horns, tpt() trumpets, stab() chord hits, hey(), clap(), crash(), whistle(), stop()"""
import os,glob,re,numpy as np,soundfile as sf
from pedalboard import Pedalboard as PB,Compressor,Reverb,HighpassFilter,LowpassFilter,LowShelfFilter,HighShelfFilter,PeakFilter,Limiter,Distortion
SR=48000;D=os.path.dirname(os.path.abspath(__file__));NM={n:i for i,n in enumerate('C C# D D# E F F# G G# A A# B'.split())};P=lambda s:NM[s[:-1]]+12*(int(s[-1])+1)
def fx(y,*c):return PB(list(c))(np.asarray(y,'f4').T,SR).T.astype(float)
class Stadium:
    def __init__(s,beats,bpm=136.,seed=1):
        s.B=60/bpm;s.N=int(beats*s.B*SR);s.r=np.random.default_rng(seed);s.bus={k:np.zeros((s.N,2)) for k in('kick','bass','line','tuba','brass','high','crowd','fx')};s.cut=[];s.kicks=[];s.S={};s.D={}
        for f in sorted(glob.glob(D+'/band/*.flac')):
            y,sr=sf.read(f);q=os.path.basename(f)[:-5].split('_');y=np.interp(np.arange(0,len(y)-1,sr/SR),np.arange(len(y)),y)
            if len(q)>1:s.S.setdefault(q[0],{}).setdefault(int(q[1]),[]).append((y/np.sqrt((y[:int(.25*SR)]**2).mean())*.12,int(q[3])))
            else:s.D[q[0]]=y
        s.H=np.load(D+'/heys.npy')
    def put(s,b,y,t,g,pan=0.):
        i=int(round(t*SR));
        if i<0:y=y[-i:];i=0
        y=y[:max(0,s.N-i)];s.bus[b][i:i+len(y),0]+=y*g*np.sqrt((1-pan)/2)*1.41;s.bus[b][i:i+len(y),1]+=y*g*np.sqrt((1+pan)/2)*1.41
    def rs(s,y,k):return np.interp(np.arange(0,len(y)-1,k),np.arange(len(y)),y)
    # ---- drums
    def hit(s,b,k,g,pan=0,n=1,sp=.004,bus='line',tune=1.):
        for j in range(n):s.put(bus,s.rs(s.D[k],tune*(1+s.r.normal(0,.018))),b*s.B+(abs(s.r.normal(0,sp)) if n>1 else 0),g/np.sqrt(n)*s.r.uniform(.85,1.1),np.clip(pan+(s.r.uniform(-.6,.6) if n>1 else 0),-1,1))
    def line(s,b,bars=1,pat='X.xxX.xxXxxxX.xx',g=1.,ten=None,n=5):
        """snare line : X accent, x tap, - ghost, z buzz. ten : tenor line, digits 0-7 pick the drum"""
        for i in range(bars*16):
            c=pat[i%len(pat)];q=b+i/4
            if c=='X':s.hit(q,'sn0',.95*g,0,n);s.hit(q,'sn9',.5*g,0,2)
            elif c=='x':s.hit(q,('sn1','sn2')[i%2],.42*g,0,n)
            elif c=='-':s.hit(q,('sn4','sn5','sn6','sn7')[i%4],.2*g,0,n)
            elif c=='z':[s.hit(q+j/16,'sn2',.34*g,0,n) for j in range(4)]
            if ten:
                c=ten[i%len(ten)]
                if c!='.':s.hit(q,'tn'+c,.62*g,-.35,2,tune=1.12 if int(c)<4 else .92)
    def roll(s,b,n,a=.15,z=.9):m=int(n*8);[s.hit(b+i/8,('sn2','sn1')[i%2],a+(z-a)*(i/m)**1.5,0,4) for i in range(m)]
    def boom(s,b,g=1.):s.hit(b,'bd0',1.1*g,0,2,bus='kick');s.hit(b,'bd2',.8*g,0,2,bus='kick');s.sub(b,1.6,P('E1'),1.1*g,drop=1);s.kicks.append(b)
    def crash(s,b,g=1.,choke=0):
        for k,p in(('cy0',-.4),('cy1',.4)):
            y=s.D[k];y=y[:int(choke*SR)]*np.linspace(1,0,int(choke*SR))**.5 if choke else y;s.put('fx',y,b*s.B+abs(s.r.normal(0,.004)),.5*g,p)
    def clap(s,b,g=1.):
        for _ in range(14):
            n=int(.1*SR);y=s.r.normal(0,1,n)*np.exp(-np.arange(n)/SR*s.r.uniform(50,75));y=np.diff(y,prepend=0);f=np.exp(-s.r.uniform(.25,.5)*np.arange(24));y=np.convolve(y,f,'same');s.put('crowd',y/abs(y).max(),b*s.B+abs(s.r.normal(0,.008)),.20*g,s.r.uniform(-.9,.9))
    def hey(s,b,g=1.,n=34):
        for j in range(n):y=s.H[s.r.integers(len(s.H))];y=s.rs(y,22050/SR*s.r.uniform(.82,1.06));s.put('crowd',y,b*s.B-.035+abs(s.r.normal(0,.014)),.11*g,s.r.uniform(-.95,.95))
    def whistle(s,b,d=.2,g=1.):
        n=int(d*s.B*SR);t=np.arange(n)/SR;e=np.minimum(1,t*120)*np.minimum(1,(n/SR-t)*90);tr=.62+.38*np.sin(2*np.pi*38*t);y=(np.sin(2*np.pi*np.cumsum(2850+70*np.sin(2*np.pi*38*t))/SR)+.5*np.sin(2*np.pi*3190*t)+.25*np.convolve(s.r.normal(0,1,n),[1,-1],'same'))*e*tr;s.put('fx',y,b*s.B,.13*g,.15)
    # ---- the engine
    def sub(s,b,d,n,g,drop=0):
        m=int(d*s.B*SR);t=np.arange(m)/SR;f=440*2**((n-69)/12)*(1+(1.6*np.exp(-t*30) if drop else .25*np.exp(-t*60)));p=2*np.pi*np.cumsum(f)/SR;y=np.sin(p)+.42*np.sin(2*p)+.20*np.sin(3*p)+.1*np.sin(4*p);y=np.tanh(1.1*y)*np.minimum(1,t*120)*np.minimum(1,(m/SR-t)/.03)*np.exp(-t*(2.2 if drop else .8));s.put('bass',y,b*s.B,g*.5)
    def kick(s,b,g=1.):
        t=np.arange(int(.24*SR))/SR;y=np.sin(2*np.pi*np.cumsum(47+120*np.exp(-t*34)+300*np.exp(-t*180))/SR)*np.exp(-t*12)*np.clip((.24-t)/.05,0,1);s.put('kick',np.tanh(1.8*y),b*s.B,.34*g);s.hit(b,'bd3',.75*g,0,3,bus='kick');s.hit(b,'bd0',.55*g,0,2,bus='kick');s.kicks.append(b)
    def engine(s,b,root,beats=4,g=1.,extra=(3.5,),walk=None):
        """kick on the beat, bass between. extra : pickup kicks. walk : semitones for the last bass notes"""
        for q in range(beats):
            s.kick(b+q,g);w=(walk or {}).get(q,0);s.sub(b+q+.5,.46,root+w,g);s.brass('tus',b+q+.5,.4,root+w+(12 if root+w<34 else 0),1.*g,4,bus='tuba')
            if q%2==0:s.sub(b+q+.02,.34,root,.55*g)
        for x in extra:
            if x<beats:s.kick(b+x,.7*g)
    # ---- brass. k : tps tpl tbs tbl tus hns fal
    def brass(s,k,b,d,n,g=1.,players=3,bus=None,sp=.010,pan=None):
        if k in('tp','tb'):k=k+('l' if d*s.B>.30 else 's')
        Z=s.S[k];bus=bus or('high' if k[:2]=='tp' else 'brass')
        for j in range(players):
            c=sorted(Z,key=lambda x:abs(x-n))[min(j%2,len(Z)-1)] if players>2 and j%2 and abs(sorted(Z,key=lambda x:abs(x-n))[1]-n)<4 else min(Z,key=lambda x:abs(x-n));y,ct=Z[c][s.r.integers(len(Z[c]))];y=s.rs(y,2**((n-c-ct/100+s.r.normal(0,.055))/12))
            if k!='fal':
                m=min(len(y),int((d*s.B+.03)*SR));y=y[:m].copy();r=min(m,int(.045*SR));y[-r:]*=np.linspace(1,0,r)
                if k[2]=='l':t=np.arange(len(y))/SR;y*=1+.7*np.exp(-t*14)                # bite on the front of long notes
            t0=-.17 if k=='fal' else 0;s.put(bus,y,b*s.B+t0+s.r.normal(0,sp)*.6,g/np.sqrt(players),(pan if pan is not None else 0)+s.r.uniform(-.55,.55))
    def low(s,b,notes,g=1.,k=0):
        """the riff : trombones, horns and tubas in octaves. notes (sixteenth, midi, length in sixteenths)"""
        for a,n,d in notes:q=b+a/4;s.brass('tb',q,d/4*.9,n+k,1.*g,5);s.brass('tb',q,d/4*.9,n+k-12,.75*g,3);s.brass('hns',q,d/4*.9,n+k,.5*g,3)
    def tpt(s,b,notes,g=1.,k=0,harm=None,oct=0):
        for i,(a,n,d) in enumerate(notes):
            q=b+a/4;s.brass('tp',q,d/4*.92,n+k,1.*g,4)
            if harm:s.brass('tp',q,d/4*.92,harm[i]+k,.75*g,3)
            if oct:s.brass('tp',q,d/4*.92,n+k+12,.35*g,2)
    def stab(s,b,ch,d=.3,g=1.,k=0,fall=0):
        for i,n in enumerate(ch):
            s.brass('tp',b,d,n+k,.8*g,3)
            if i<2:s.brass('tb',b,d,n+k-12,.7*g,2)
        if fall:[s.brass('fal',b+.12,1,n+k-12,.8*g,2,bus='brass') for n in ch[:2]]
    def stop(s,a,b):s.cut.append((a,b))
    # ---- mix
    def mix(s,out,auto=((0,1.),),lv=None,drive=1.):
        L=dict(kick=-15.,bass=-11.5,tuba=-18.5,line=-19.,brass=-12.5,high=-16.,crowd=-23.,fx=-26.,rave=-18.,hoov=-16.,hat=-24.5,donk=-13.5,hook=-15.5,chop=-20.,perc=-25.);L.update(lv or {});N=s.N;t=np.arange(N)/SR;G=np.ones(N);duck=np.ones(N)
        for b in s.kicks:
            i=int(b*s.B*SR);m=min(int(.20*SR),N-i)
            if m>0:duck[i:i+m]=np.minimum(duck[i:i+m],np.linspace(0,1,m)**.7)
        C=dict(kick=[PeakFilter(58,2.5,.9),Compressor(-16,3,4,80)],bass=[LowShelfFilter(55,2.),PeakFilter(160,2,.8),LowpassFilter(1400)],tuba=[PeakFilter(110,3,.8),PeakFilter(700,3,.8),Compressor(-20,3.5,6,90),Distortion(4)],line=[HighpassFilter(120),PeakFilter(210,2,.9),PeakFilter(3800,2,.7),Compressor(-20,4,3,60)],brass=[HighpassFilter(75),PeakFilter(450,-1.5,.8),PeakFilter(1500,3.,.7),Compressor(-20,3.5,5,90),Distortion(3)],high=[HighpassFilter(220),PeakFilter(2400,2.,.7),HighShelfFilter(8000,-2),Compressor(-20,3.5,4,90),Distortion(2)],crowd=[HighpassFilter(200),Compressor(-18,4,3,80)],fx=[HighpassFilter(300)],rave=[HighpassFilter(110),PeakFilter(700,-3,.6),Compressor(-18,3,4,80)],hoov=[HighpassFilter(90),PeakFilter(900,-2.5,.7),HighShelfFilter(4000,2),Compressor(-18,3,5,90)],hat=[HighpassFilter(350)],donk=[PeakFilter(90,2,.8),Compressor(-16,3,4,70)],hook=[HighpassFilter(140),Compressor(-18,2.5,5,90)],chop=[HighpassFilter(300),Compressor(-18,3,3,60)],perc=[HighpassFilter(250)])
        o=np.zeros((N,2));send=np.zeros((N,2))
        for k,y in s.bus.items():
            if not abs(y).max():continue
            y=fx(y,*C[k]);e=np.abs(y).sum(1)>1e-3;y*=10**(L[k]/20)/np.sqrt((y[e]**2).mean()+1e-12)
            if k in('bass','tuba','donk'):y*=(.10+.90*duck)[:,None]
            elif k in('rave','hoov'):y*=(.12+.88*duck**1.5)[:,None]
            elif k in('hook','chop'):y*=(.35+.65*duck)[:,None]
            elif k in('brass','high'):y*=(.70+.30*duck)[:,None]
            o+=y;send+=y*dict(kick=.10,bass=0,tuba=.15,line=.30,brass=.34,high=.40,crowd=.55,fx=.45,rave=.22,hoov=.22,hat=.10,donk=.05,hook=.26,chop=.16,perc=.25)[k]
        o+=fx(send,HighpassFilter(220),Reverb(room_size=.72,damping=.55,wet_level=1.,dry_level=0.,width=1.))*.50                          # the stadium
        a=np.array(auto,float);o*=np.interp(t/s.B,a[:,0],a[:,1])[:,None]
        for a,b in s.cut:i,j=int(a*s.B*SR),min(N,int(b*s.B*SR));k=int(.06*SR);G[i:j]=0;G[max(0,i-k):i]=np.linspace(1,0,k)[-min(k,i):] if i else 1
        o*=G[:,None];o=fx(o,Compressor(-8,1.5,20,90));o*=drive;o=np.where(abs(o)>.6,np.sign(o)*(.6+.35*np.tanh((abs(o)-.6)/.35)),o);o/=max(1,abs(o).max()/.89);sf.write(out,o,SR);return o
