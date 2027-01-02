"""cinema.py : tense film score for rescue stories, free and our own. made Jan 2 2027 to sit on the same clock as the trending sound Fragments of Light (Neodigital) without copying a note of it
92 bpm. hits every 2 beats, a HUGE hit every 8, a dead stop before the biggest one, a quiet end. only for videos cut to that sound : every other episode stays on the rave and funk blocks
c=Cinema(length_s, lead_s) ; beat 0 is at lead_s. needs /tmp/song/node_modules (kit/music/setup.sh)"""
import numpy as np,json,subprocess,os,soundfile as sf
from pedalboard import Pedalboard as PB,Compressor,Reverb,HighpassFilter,LowpassFilter,LowShelfFilter,HighShelfFilter,Limiter,Distortion
SR=48000;D=os.path.dirname(os.path.abspath(__file__));NM={n:i for i,n in enumerate('C C# D D# E F F# G G# A A# B'.split())};P=lambda s:NM[s[:-1]]+12*(int(s[-1])+1)
I=dict(spic=(48,100,50),spic2=(49,96,78),cello=(42,112,44),trem=(44,92,70),pad=(89,70,64),str=(48,104,64),vln=(40,86,76),choir=(52,104,64),bone=(57,116,56),tuba=(58,118,64),horn=(60,112,52),timp=(47,122,64),piano=(0,108,64),bass=(43,116,64),harp=(46,88,84))
def fx(y,*c):return PB(list(c))(np.asarray(y,'f4').T,SR).T.astype(float)
class Cinema:
    def __init__(s,L,lead,bpm=60/(5.2167/8)):s.B=60/bpm;s.L=L;s.lead=lead;s.N=int(L*SR);s.n={};s.low=np.zeros((s.N,2));s.air=np.zeros((s.N,2));s.r=np.random.default_rng(3);s.mute=[]
    def T(s,b):return s.lead+b*s.B
    def add(s,k,b,d,n,v):
        for x in(n if isinstance(n,(list,tuple)) else [n]):s.n.setdefault(k,[]).append([max(0,s.T(b)+s.r.normal(0,.004)),d*s.B,int(x),int(max(1,min(127,v+s.r.normal(0,3))))])
    def put(s,bus,y,t,g,pan=0):
        i=int(t*SR);y=y[max(0,-i):];i=max(0,i);y=y[:max(0,s.N-i)];bus[i:i+len(y),0]+=y*g*np.sqrt((1-pan)/2)*1.41;bus[i:i+len(y),1]+=y*g*np.sqrt((1+pan)/2)*1.41
    def drum(s,b,g=1.,f=52,d=.5,pan=0):
        t=np.arange(int(d*2.2*SR))/SR;y=np.sin(2*np.pi*np.cumsum(f+f*1.3*np.exp(-t*26))/SR)*np.exp(-t/d*2.3);n=s.r.normal(0,1,len(t));n=np.convolve(n,np.ones(18)/18,'same')*np.exp(-t*34);s.put(s.low,np.tanh(1.7*y+1.6*n),s.T(b),.5*g,pan)
    def huge(s,b,g=1.,root=26,tail=5.):
        """the slam : sub drop, three big drums, low brass, a crack on top"""
        t=np.arange(int(tail*s.B*SR))/SR;f=440*2**((root-69)/12);y=np.sin(2*np.pi*np.cumsum(f*(1+.9*np.exp(-t*9)))/SR);y=np.tanh(2.2*y)*np.exp(-t*1.15)*np.minimum(1,t*300);s.put(s.low,y,s.T(b),.62*g)
        for k,(f,o) in enumerate(((44,0),(58,.006),(74,.013))):s.drum(b+o,1.15*g,f,.75,(-.5,0,.5)[k])
        n=s.r.normal(0,1,int(1.8*SR));t=np.arange(len(n))/SR;s.put(s.air,np.diff(n,prepend=0)*np.exp(-t*4.5)*.10+np.convolve(n,np.ones(9)/9,'same')*np.exp(-t*11)*.5,s.T(b),.55*g)
        for k in('bone','tuba'):s.add(k,b,3.4,[root+12,root+24,root+31] if k=='bone' else [root+12],122*min(1,g))
        s.add('timp',b,2,root+12,124)
    def riser(s,b,d,g=1.):
        n=int(d*s.B*SR);x=np.arange(n)/n;y=s.r.normal(0,1,n);lo=np.convolve(y,np.ones(40)/40,'same')*4;s.put(s.air,(lo*(1-x)+y*.5*x)*x**2.6,s.T(b),.20*g);t=np.arange(n)/SR;s.put(s.air,np.sin(2*np.pi*np.cumsum(180+620*x**2)/SR)*x**3,s.T(b),.05*g)
    def render(s,out,work='/tmp/cinema'):
        os.makedirs(work,exist_ok=True);J=dict(len=s.L,stems={k:[dict(prog=I[k][0],vol=I[k][1],pan=I[k][2],rev=40,notes=v)] for k,v in s.n.items()});json.dump(J,open(work+'/n.json','w'));subprocess.run(['cp',D+'/render.mjs','/tmp/song/render.mjs'],check=True);subprocess.run(['node','render.mjs',work+'/n.json',work],cwd='/tmp/song',check=True,stdout=subprocess.DEVNULL)
        G=dict(spic=1.,spic2=.8,cello=1.1,trem=.9,str=1.15,vln=.9,choir=1.1,bone=1.15,tuba=1.,horn=1.1,timp=.9,piano=1.25,bass=1.,harp=.9,pad=.8);o=np.zeros((s.N,2));lo=np.zeros((s.N,2))
        for k in s.n:
            y=np.fromfile(f'{work}/{k}.f32','f4').reshape(-1,2).astype(float)[:s.N]
            if k in('bone','tuba'):y=fx(y*2.,Distortion(9),LowpassFilter(2600),HighpassFilter(45))*.55
            if k in('bass','tuba','bone','timp'):lo[:len(y)]+=y*G[k]
            else:o[:len(y)]+=y*G[k]
        o=fx(o,HighpassFilter(110),HighShelfFilter(5200,-3.5));wet=fx(o+.5*lo+.35*s.air,Reverb(room_size=.90,damping=.45,wet_level=1.,dry_level=0,width=1.),HighpassFilter(140));m=o*1.25+lo*1.05+.55*wet+fx(s.low,LowpassFilter(5200))*1.30+s.air*.9
        for a,b in s.mute:
            i,j=int(s.T(a)*SR),int(s.T(b)*SR);r=int(.05*SR);m[i:i+r]*=np.linspace(1,0,r)[:,None];m[i+r:j]=0
        m/=np.percentile(abs(m),99.9);m=fx(m*.62,Compressor(-16,2.2,18,140),LowShelfFilter(95,5.),Limiter(-1.5,90));m[-int(1.1*SR):]*=np.linspace(1,0,int(1.1*SR))[:,None]**1.5;sf.write(out,m,SR);return m
