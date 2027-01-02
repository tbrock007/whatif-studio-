"""deep.py : DEEP, the channel's own dark slowed house. all our own notes and sounds, so it can go in every file and post by itself (Brock, Jan 2 2027: "I don't want to be involved, it needs to be automated")
it has the FEEL of the slowed house under rescue reels (deep kick, rolling bass, dark chords in a big room, a drop, a break), never anyone's melody, vocal or recording
d=Deep(beats,bpm) ; d.build(a,z) ; d.drop(a,z,hook=0..3) ; d.brk(a,z) ; d.end(b) ; d.save(out,auto)     a and z are beats. 93 to 105 bpm
Deep(beats,bpm,seed,key=2,hooks=[...]) : key moves everything in semitones (-3 to 4), hooks is this video's own list of 8 beat tunes [(beat,note,length),...], at least 2. the HOOK list here belongs to hist13, do not reuse it"""
import numpy as np,soundfile as sf
from pedalboard import Pedalboard as PB,Compressor,Reverb,HighpassFilter,LowpassFilter,LowShelfFilter,HighShelfFilter,Limiter,Delay,LadderFilter,Distortion
SR=48000;f_=lambda n:440*2**((n-69)/12)
def fx(y,*c):return PB(list(c))(np.asarray(y,'f4').T,SR).T.astype(float)
CH=((41,(53,56,60,63)),(41,(53,56,60,65)),(37,(53,56,61,63)),(39,(51,55,58,63)))          # F minor home. root, chord
BASS=((0,0,.42),(.75,0,.2),(1.5,0,.38),(2.25,12,.2),(2.75,10,.2),(3.25,0,.4)),((0,0,.42),(.75,0,.2),(1.5,3,.38),(2.25,0,.2),(2.5,0,.2),(3.,-2,.3),(3.5,7,.3))
HOOK=(((0,72,.6),(1.5,75,.4),(2.5,72,.4),(3.5,68,.9),(5.5,70,.4),(6,72,1.4)),((0,72,.6),(1.5,75,.4),(2.5,77,.9),(4.5,75,.4),(5.5,72,.4),(6,68,1.5)),((.5,68,.4),(1,68,.4),(2,72,.9),(3.5,70,.4),(4.5,68,.4),(5.5,65,1.6)),((0,77,.9),(1.5,75,.4),(2.5,72,.9),(4,75,.4),(4.75,72,.4),(5.5,70,.4),(6.25,68,1.2)))
class Deep:
    def __init__(s,beats,bpm=100.,seed=4,key=0,hooks=None):s.key=key;s.H=tuple(hooks or HOOK);s.B=60/bpm;s.beats=beats;s.N=int(beats*s.B*SR);s.b={k:np.zeros((s.N,2)) for k in('kick','sub','bass','stab','hook','perc','clap','air','hit')};s.r=np.random.default_rng(seed);s.k=[];s.cut=[]
    def put(s,bus,y,b,g=1.,p=0.):
        i=int(round(b*s.B*SR));y=y[max(0,-i):];i=max(0,i);y=y[:max(0,s.N-i)]
        if y.ndim==1:y=np.stack([y*np.sqrt((1-p)/2)*1.41,y*np.sqrt((1+p)/2)*1.41],1)
        s.b[bus][i:i+len(y)]+=y*g
    def env(s,n,a,r):t=np.arange(n)/SR;return np.minimum(1,t/a)*np.clip((n/SR-t)/r,0,1)
    def saw(s,f,n,ph=0.):p=(np.arange(n)*f/SR+ph)%1;d=f/SR;y=2*p-1;a=p<d;y[a]-=-(p[a]/d-1)**2;c=p>1-d;y[c]-=((p[c]-1)/d+1)**2;return y
    def kick(s,b,g=1.):t=np.arange(int(.42*SR))/SR;y=np.sin(2*np.pi*np.cumsum(43+95*np.exp(-t*30)+260*np.exp(-t*170))/SR)*np.exp(-t*6.2)*np.clip((.42-t)/.05,0,1);c=s.r.normal(0,1,len(t))*np.exp(-t*420);s.put('kick',np.tanh(1.9*y)+.16*c,b,g);s.k.append((b,g))
    def clap(s,b,g=1.):
        n=int(.24*SR);t=np.arange(n)/SR;y=np.zeros(n)
        for o in(0,.011,.023):i=int(o*SR);y[i:]+=s.r.normal(0,1,n-i)*np.exp(-t[:n-i]*(70 if o<.02 else 17))
        s.put('clap',fx(np.stack([y,y],1),HighpassFilter(650),LowpassFilter(6500)),b,.30*g)
    def hat(s,b,g=1.,o=0,p=.15):n=int((.19 if o else .045)*SR);t=np.arange(n)/SR;y=np.diff(np.diff(s.r.normal(0,1,n),prepend=0),prepend=0)*np.exp(-t*(15 if o else 75));s.put('perc',y,b,.075*g,p)
    def tom(s,b,f,g=1.,p=0):t=np.arange(int(.2*SR))/SR;s.put('perc',np.sin(2*np.pi*np.cumsum(f*(1+.5*np.exp(-t*50)))/SR)*np.exp(-t*19),b,.30*g,p)
    def bassn(s,b,d,n,g=1.,cut=520):
        m=int(d*s.B*SR);f=f_(n-12+s.key);e=s.env(m,.005,.035);t=np.arange(m)/SR;s.put('sub',np.sin(2*np.pi*f*t)*e,b,.55*g);y=(s.saw(f*2,m)+s.saw(f*2*1.006,m,.3)+.6*np.sign(np.sin(2*np.pi*f*t)))*e;y=fx(np.stack([y,y],1),LowpassFilter(cut),LowpassFilter(cut*1.5),HighpassFilter(70));s.put('bass',np.tanh(1.5*y),b,.24*g)
    def stab(s,b,ch,g=1.,d=.34,cut=1500):
        ch=[n+s.key for n in ch]
        m=int(d*s.B*SR);t=np.arange(m)/SR;e=s.env(m,.004,.09)*np.exp(-t*4.5);o=np.zeros((m,2))
        for j,n in enumerate(ch):
            for q,c in((0,.9965),(1,1.0035)):o[:,q]+=s.saw(f_(n)*c,m,.13*j+.4*q)+.9*np.sin(2*np.pi*f_(n)*c*t)+.5*np.sin(4*np.pi*f_(n)*t)
        s.put('stab',fx(o*e[:,None],LowpassFilter(cut),HighpassFilter(170)),b,.105*g)
    def pad(s,b,d,ch,g=1.,c0=500,c1=1100):
        ch=[n+s.key for n in ch]
        m=int(d*s.B*SR);o=np.zeros((m,2));t=np.arange(m)/SR
        for j,n in enumerate(ch):
            for q,c in((0,.994),(1,1.006)):o[:,q]+=s.saw(f_(n)*c,m,.21*j+.5*q)+s.saw(f_(n-12)*c,m,.4*j)*.5
        n=12;k=m//n+1
        for i in range(n):a=o[i*k:(i+1)*k]*1.
        lo=fx(o,LowpassFilter(c0),LowpassFilter(c0));hi=fx(o,LowpassFilter(c1),LowpassFilter(c1));w=np.linspace(0,1,m)[:,None];s.put('stab',(lo*(1-w)+hi*w)*s.env(m,.25*s.B,.4*s.B)[:,None],b,.055*g)
    def lead(s,b,notes,g=1.,cut=2400):
        for a,n,d in notes:
            m=int((d+.25)*s.B*SR);t=np.arange(m)/SR;f=f_(n-12+s.key);v=1+.0035*np.sin(2*np.pi*5*t)*np.minimum(1,t*3);p=2*np.pi*np.cumsum(f*v)/SR;y=np.sin(p+1.5*np.exp(-t*7)*np.sin(2*p))+.42*np.sin(2*p)+.2*np.sin(3*p+.4*np.sin(p));s.put('hook',fx(np.stack([y,y],1),LowpassFilter(cut))*(s.env(m,.006,.22*s.B)*np.exp(-t*1.6))[:,None],b+a,.20*g,0)
    def riser(s,b,d,g=1.):
        m=int(d*s.B*SR);x=np.arange(m)/m;y=s.r.normal(0,1,(m,2));a=fx(y,LowpassFilter(700));c=fx(y,HighpassFilter(1800),LowpassFilter(7500));s.put('air',(a*(1-x)[:,None]*1.2+c*x[:,None])*(x**2.2)[:,None],b,.20*g)
        for i in range(int(d*4)):q=i/4;(q>=d-4) and s.clap(b+q,.25+.55*(i/(d*4))**2)
    def impact(s,b,g=1.):t=np.arange(int(2.6*SR))/SR;s.put('hit',np.tanh(2*np.sin(2*np.pi*np.cumsum(34+58*np.exp(-t*7))/SR))*np.exp(-t*1.5),b,.62*g);n=s.r.normal(0,1,(len(t),2))*np.exp(-t*3.0)[:,None];s.put('air',fx(n,LowpassFilter(4200),HighpassFilter(250)),b,.24*g)
    # ---- sections
    def build(s,a,z,hook=None,stop=.5):
        L=z-a
        for i in range(int(L//4)):
            b=a+4*i;x=4*i/L;r,c=CH[i%4];s.pad(b,4,c,1.9+.3*x,330+500*x,420+900*x)
            for q in(0,1.5,3):s.stab(b+q,c,.8+.3*x,.3,420+1300*x)
            if x>=.24:[s.kick(b+q,.34+.34*x) for q in((0,2) if x<.5 else (0,1,2,3))]
            if x>=.5:[s.bassn(b+q,d,r+n,.22+.28*x,190+260*x) for q,n,d in BASS[i%2] if n<12]
            [s.hat(b+q+.5,.35+.5*x,1) for q in range(4) if x>=.45];[s.tom(b+q,f,.6,p) for q,f,p in((1.75,150,-.4),(3.25,118,.4))]
        if hook is not None:s.lead(a+8,s.H[hook],.55,900)
        s.riser(z-min(8,L),min(8,L)-stop);s.cut.append((z-stop,z-.03))
    def drop(s,a,z,hook=0,hit=1,cut=1700,at=0):
        if hit:s.impact(a)
        i=0;b=a
        while b<z-.01:
            r,c=CH[(at+i)%4];ok=lambda q:b+q<z-.01
            for q in range(4):
                if ok(q):s.kick(b+q);s.hat(b+q+.5,1.,1);(q%2==1) and s.clap(b+q)
            for q in range(16):ok(q/4) and s.hat(b+q/4+(.035 if q%2 else 0),(.5,.22,.4,.3)[q%4],0,-.25)
            [s.bassn(b+q,d,r+n,1.) for q,n,d in BASS[(at+i)%2] if ok(q)];[s.stab(b+q,c,(1.,.7,.85)[j],.34,cut) for j,q in enumerate((.5,2,3.5)) if ok(q)];[s.tom(b+q,f,.7,p) for q,f,p in((1.75,150,-.45),(2.25,190,.3),(3.25,118,.45)) if ok(q)]
            if hook is not None and i%2==0:h=s.H[(hook+(i//2)%2)%len(s.H)];s.lead(b,[x for x in h if ok(x[0])],1.)
            i+=1;b+=4
    def brk(s,a,z,hook=2,stop=.5):
        L=z-a;[s.pad(a+4*i,min(4,L-4*i),CH[(2+i)%4][1],1.5,500+300*i,900+700*i) for i in range(int(np.ceil(L/4)))];s.lead(a,[x for x in s.H[hook] if x[0]<L-stop],.8,1500);s.impact(a,.35);s.riser(a+L/2,L/2-stop,.9);s.cut.append((z-stop,z-.03))
    def end(s,b):s.impact(b,.9);s.stab(b,CH[0][1],1.3,1.2,1500);s.kick(b)
    def save(s,out,auto=((0,1.),)):
        t=np.arange(s.N)/SR/s.B;duck=np.ones(s.N)
        for b,g in s.k:i=int(b*s.B*SR);n=min(int(.30*SR),s.N-i);duck[i:i+n]=np.minimum(duck[i:i+n],1-.78*g*(1-np.linspace(0,1,n)**.8)) if n>0 else 0
        D=duck[:,None];b=s.b;room=fx(b['stab']+.8*b['hook']+.5*b['clap']+.25*b['perc'],Delay(s.B*.75,.42,1.),Reverb(room_size=.88,damping=.55,wet_level=1.,dry_level=0,width=1.),HighpassFilter(260),LowpassFilter(5200));hk=fx(b['hook'],Delay(s.B*.75,.34,.28))
        m=b['kick']*.95+b['sub']*D*1.45+fx(b['bass'],HighpassFilter(75))*D*1.15+b['stab']*(.35+.65*D)*1.15+hk*(.5+.5*D)*.95+b['perc']*.9+b['clap']*.95+room*(.25+.75*D)*.85+b['air']*.8+b['hit']*.75
        for a,z in s.cut:i,j=int(a*s.B*SR),int(z*s.B*SR);r=int(.03*SR);m[i:i+r]*=np.linspace(1,0,r)[:,None];m[i+r:j]*=0
        m*=np.interp(t,[x for x,_ in auto],[y for _,y in auto])[:,None];m=fx(m*.62,HighpassFilter(28),LowShelfFilter(90,2.5),HighShelfFilter(7000,-1.5),Compressor(-13,2.,22,130),Limiter(-1.5,90));o=int(.02*SR);m[-o:]*=np.linspace(1,0,o)[:,None];sf.write(out,m,SR);return m
