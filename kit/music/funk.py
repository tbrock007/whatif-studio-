"""funk.py : lean funky beats. Brock Jan 1 2027 : the brass riff was too brassy, not enough stadium rave, "a funky lil beat that people like", mimic bizarre history
measured on top of their drums and bass : one smooth hook, notes on the beats and half beats, dead straight (no swing), few notes, high and simple, everything breathes with the kick. SPACE is the sound. do not stack layers
donk() the rubbery off beat bass, organ() round 90s house organ, pluck() rave pluck, lead() sliding synth voice, slap() funk bass, clav() choppy guitar-like keys, perc() real cowbell tambourine shaker conga (Virtuosity Drums, CC0)"""
from rave import *
class Funk(Rave):
    def __init__(s,*a,**k):
        super().__init__(*a,**k)
        for b in('donk','hook','chop','perc'):s.bus[b]=np.zeros((s.N,2))
    def env(s,m,a=.002,r=.02):t=np.arange(m)/SR;return np.minimum(1,t/a)*np.clip((m/SR-t)/r,0,1)
    def donk(s,b,n,g=1.,d=.42):
        """fm pluck with a hollow knock on the front. this is the bounce"""
        m=int(d*s.B*SR);t=np.arange(m)/SR;f=440*2**((n-69)/12);F=f*(1+.5*np.exp(-t*70));p=2*np.pi*np.cumsum(F)/SR;y=np.sin(p+3.2*np.exp(-t*22)*np.sin(2*p)+1.1*np.exp(-t*60)*np.sin(5*p));y=np.tanh(1.4*y)*np.exp(-t*4.5)*s.env(m);s.put('donk',y,b*s.B,.5*g)
    def organ(s,b,n,d,g=1.,p=0):
        m=int(d*s.B*SR);t=np.arange(m)/SR;f=440*2**((n-69)/12);y=sum(a*np.sin(2*np.pi*f*h*t+h)*np.exp(-t*q) for h,a,q in((.5,.55,2),(1,1.,2.5),(1.5,.35,5),(2,.6,5),(3,.32,9),(4,.34,10),(6,.24,14),(8,.16,18)))+.25*np.exp(-t*160)*s.r.normal(0,1,m);s.put('hook',np.tanh(.8*y)*s.env(m,.003,.03),b*s.B,.30*g,p)
    def pluck(s,b,n,d=.45,g=1.,p=0,cut=3800,q=9):
        m=int(d*s.B*SR*1.5);t=np.arange(m)/SR;f=440*2**((n-69)/12)
        for pp in(-.5,.5):y=sum(s.saw(f,m,c) for c in(-14,-4,6,15))*.5+.5*s.saw(f/2,m,3);y=lp(y,cut,.3)*np.exp(-t*q)+lp(y,cut*.25)*np.exp(-t*q*.4)*.8;s.put('hook',np.tanh(.7*y)*s.env(m),b*s.B,.20*g,p+pp)
    def lead(s,b,notes,g=1.,cut=3800,vib=.006,glide=.035):
        """one voice sliding between notes, a bit like someone humming through a synth. notes (beat, midi, length)"""
        a0=notes[0][0];e0=max(a+d for a,_,d in notes);m=int((e0-a0)*s.B*SR);f=np.zeros(m);e=np.zeros(m);t=np.arange(m)/SR
        for a,n,d in notes:
            i=int((a-a0)*s.B*SR);j=min(m,int((a-a0+d)*s.B*SR));f[i:]=n;k=j-i;u=np.arange(k)/SR;e[i:j]=np.minimum(1,u/.008)*np.minimum(1,(k/SR-u)/.03)*(.72+.28*np.exp(-u*9))
        al=np.exp(-1/(glide*SR/2.5));f=lfilter([1-al],[1,-al],f,zi=[f[0]*al])[0];w=440*2**((f-69)/12)*(1+vib*np.sin(2*np.pi*5.6*t)*np.clip((t%1),0,1))
        y=.6*s.saw(w,m,-5)+.6*s.saw(w,m,6)+.7*np.tanh(3*np.sin(2*np.pi*np.cumsum(w)/SR))+.5*np.sin(np.pi*np.cumsum(w)/SR*1.);y=np.tanh(.8*(.75*lp(y,cut,.5)+.4*lp(y,700,.6)))*e;s.put('hook',y,(b+a0)*s.B,.24*g)
    def slap(s,b,n,g=1.,d=.3,pop=0):
        m=int(d*s.B*SR);t=np.arange(m)/SR;f=440*2**((n-69)/12);y=s.saw(f,m,0)*.6+np.sin(2*np.pi*f*t)+.5*np.sign(s.saw(f,m,4))*.5;c=2600 if pop else 1100;y=lp(y,c,.9)*np.exp(-t*(13 if pop else 7))+.9*np.sin(2*np.pi*f*t)*np.exp(-t*4)*(0 if pop else 1)+.5*np.exp(-t*240)*s.r.normal(0,1,m)*(1.5 if pop else .6);s.put('donk',np.tanh(1.2*y)*s.env(m,.001,.015),b*s.B,.42*g)
    def clav(s,b,ch,g=1.,d=.16,up=0):
        m=int(d*s.B*SR);t=np.arange(m)/SR
        for i,n in enumerate(ch[::-1] if up else ch):
            f=440*2**((n-69)/12);p=(f*t+.3)%1;y=np.where(p<.22,1.,-.28);y=lp(y,1700+2600*(not up),.8)-lp(y,350);s.put('chop',np.tanh(y)*np.exp(-t*12)*s.env(m,.001,.012),b*s.B+i*.006,.2*g,-.25)
    def perc(s,b,k,g=1.,p=0,tune=1.):s.put('perc',s.rs(s.D[k],tune*(1+s.r.normal(0,.01))),b*s.B,.5*g,p)
    def beat(s,b,beats=4,g=1.,clap=1.,hats=1.,hard=0):
        for q in range(beats):
            (s.hard if hard else s.kick)(b+q,g)
            if q%2 and clap:s.clap(b+q,clap);s.hit(b+q,'sn0',.5*clap,0,2)
            if hats:s.ohat(b+q+.5,hats)
FLV=dict(kick=-12.5,bass=-13.,tuba=-60,line=-22.,brass=-20.,high=-22.,crowd=-20.5,fx=-27.,rave=-20.,hoov=-17.,hat=-27.,donk=-13.5,hook=-11.5,chop=-16.5,perc=-23.)
