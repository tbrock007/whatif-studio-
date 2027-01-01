"""rave.py : the music baby. the stadium band (stadium.py) crossed with a 90s rave (Brock's inspo Jan 1 2027 : Stadium Rave). our own riff and sounds, never their tune
what was measured from that track : about 125 bpm, one pounding bass note, nearly nonstop 16ths, half the energy under 90 Hz, scooped middle, bright top. the brass goes in that empty middle
layers on top of Stadium : hard() rave kick, roll16() rolling bass synth whose filter opens, hoover() fat detuned synth under the trombones, rstab() minor chord stabs, ohat() open hats between the beats, rise(), siren(), fweet() crowd whistles"""
from stadium import *;from scipy.signal import butter,lfilter,iirpeak
def lp(y,f,q=0):
    b,a=butter(2,min(.95,f/(SR/2)));z=lfilter(b,a,y)
    if q:b,a=iirpeak(min(.9,f/(SR/2)),3.5);z=z+q*lfilter(b,a,y)
    return z
class Rave(Stadium):
    def __init__(s,*a,**k):
        super().__init__(*a,**k)
        for b in('rave','hoov','hat'):s.bus[b]=np.zeros((s.N,2))
    def saw(s,f,n,det=0.,ph=None):
        t=np.arange(n)/SR;p=np.cumsum(np.broadcast_to(f*2**(det/1200),(n,)))/SR+(s.r.random() if ph is None else ph);return 2*(p%1)-1
    def hard(s,b,g=1.):
        """909 style kick pushed until it growls, with the real bass drum on top"""
        t=np.arange(int(.20*SR))/SR;y=np.sin(2*np.pi*np.cumsum(50+150*np.exp(-t*30)+500*np.exp(-t*190))/SR)*np.exp(-t*11)*np.clip((.20-t)/.05,0,1);y=np.tanh(3.4*y)*.8+.25*np.exp(-t*260)*s.r.normal(0,1,len(t));s.put('kick',y,b*s.B,.55*g);s.hit(b,'bd3',.55*g,0,3,bus='kick');s.kicks.append(b)
    def roll16(s,b,beats,root,o0=300,o1=300,g=1.,pat=(0,0,12,0,0,12,0,12,0,0,12,0,0,15,12,10)):
        """16ths on one note. o0 to o1 : how far the filter is open at the start and the end"""
        m=int(s.B/4*SR*.92);e=np.exp(-np.arange(m)/SR*16)
        for i in range(int(beats*4)):
            f=440*2**((root+12+pat[i%len(pat)]-69)/12);y=s.saw(f,m,-7)+s.saw(f,m,7)+.7*np.sign(s.saw(f/2,m));c=o0*(o1/o0)**(i/(beats*4));y=lp(y,c*.6)*(1-e)+lp(y,min(9000,c*2.6),.9)*e;y*=np.minimum(1,np.arange(m)/60)*np.minimum(1,(m-np.arange(m))/300);ac=1. if i%4==2 else .8 if i%4 else .55;s.put('rave',y,(b+i/4)*s.B,.22*g*ac,.25*(-1)**i)
    def hoover(s,b,d,n,g=1.,slide=-5,cut=3200):
        """the big rude rave synth : stacked detuned saws that swoop up into the note"""
        m=int(d*s.B*SR);t=np.arange(m)/SR;f=440*2**((n+slide*np.exp(-t*26)-69)/12)*(1+.004*np.sin(2*np.pi*6.2*t))
        for p in(-.7,.7):
            y=sum(s.saw(f,m,c)*w for c,w in((-24,.8),(-11,1.),(3,1.),(13,1.),(26,.8)))+.9*sum(s.saw(f/2,m,c) for c in(-8,9))+.35*s.saw(f*2,m,5);y=np.tanh(.55*lp(y,cut,.25));y*=np.minimum(1,t*180)*np.minimum(1,(m/SR-t)/.025);s.put('hoov',y,b*s.B,.22*g,p)
    def rhoover(s,b,notes,g=1.,k=0,cut=3200):[s.hoover(b+a/4,d/4*.94,n+k,g,-5 if i in(0,2,4) else -1.5,cut) for i,(a,n,d) in enumerate(notes)]
    def rstab(s,b,n,g=1.,d=.22,minor=1,echo=1):
        """one sampled style chord moved around in one piece, the way old rave records did it"""
        m=int(d*s.B*SR*1.6);t=np.arange(m)/SR;y=0
        for iv in((0,3,7,12,15) if minor else (0,4,7,12,16)):
            f=440*2**((n+iv-69)/12);y=y+s.saw(f,m,-9)+s.saw(f,m,9)
        y=lp(y,900)*.5+lp(y,4200,.3)*np.exp(-t*13);y=np.tanh(.35*y)*np.exp(-t*7)*np.minimum(1,t*600)*np.minimum(1,(m/SR-t)/.02)
        for j in range(1+2*echo):s.put('rave',y,(b+.75*j)*s.B,.55*g*.38**j,(0,.6,-.6)[j])
    def ohat(s,b,g=1.,d=.20):
        n=int(d*SR);y=s.r.normal(0,1,n);bb,a=butter(2,6500/(SR/2),'high');t=np.arange(n)/SR;y=lfilter(bb,a,y)+.3*sum(np.sign(np.sin(2*np.pi*f*t)) for f in(5320,7410,8730));y*=np.exp(-t*(11 if d>.1 else 60))*np.minimum(1,(d-t)/.02);s.put('hat',y,b*s.B,.16*g,.15)
    def hats(s,b,beats,g=1.,six=1):
        for i in range(int(beats*4)):
            if i%4==2:s.ohat(b+i/4,g)
            elif six:s.ohat(b+i/4,g*.38,.05)
    def rise(s,b,d,g=1.):
        n=int(d*s.B*SR);t=np.linspace(0,1,n);z=s.r.normal(0,1,n);o=np.zeros(n);K=24
        for i in range(K):a,e=i*n//K,(i+1)*n//K;bb,c=butter(1,[min(.4,(500*9**(i/K))/(SR/2)),min(.9,(1100*9**(i/K))/(SR/2))],'band');o[a:e]=lfilter(bb,c,z[max(0,a-800):e])[-(e-a):]
        f=180*2**(t*2.2);o=o/abs(o).max()*t**1.6+.25*lp(s.saw(f,n,-8)+s.saw(f,n,8),3500)*t**2;s.put('hat',o,b*s.B,.5*g)
    def siren(s,b,d,g=1.,lo=560,hi=1180,rate=1.):
        n=int(d*s.B*SR);t=np.arange(n)/SR;f=lo+(hi-lo)*(.5-.5*np.cos(2*np.pi*t/(s.B*2)*rate));y=lp(np.tanh(1.5*(s.saw(f,n,-5)+s.saw(f,n,5))),2600)*np.minimum(1,t*20)*np.minimum(1,(n/SR-t)/.08);s.put('rave',y,b*s.B,.20*g,.1)
    def fweet(s,b,g=1.):
        for o,d in((0,.2),(.5,.2),(.75,.2),(1.25,.2),(1.5,.35)):s.whistle(b+o,d,g*.8)
    def party(s,b,root,beats=4,g=1.,o0=500,o1=500,extra=(3.5,),six=1,rave=1.):
        """one bar of the whole engine : hard kick on the beat, deep bass between, rolling synth, hats"""
        for q in range(beats):s.hard(b+q,g);s.sub(b+q+.5,.34,root,1.*g);s.sub(b+q+.04,.26,root,.5*g);s.brass('tus',b+q+.5,.4,root+(12 if root<34 else 0),1.*g,4,bus='tuba')
        for x in extra:
            if x<beats:s.hard(b+x,.6*g)
        if rave:s.roll16(b,beats,root,o0,o1,rave)
        s.hats(b,beats,g,six)
