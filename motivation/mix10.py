import json,re,subprocess,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
sr=44100;K=1.08;MP=json.load(open('map.json'));PS,PV=np.array(MP['pts']).T;V=lambda q:np.interp(q,PS,PV);NF=int(PV[-1]*30);T=NF/30;n=int(T*sr);t=np.arange(n)/sr;s=np.interp(t,PV,PS)
rd=lambda f,ch,*x:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,*x,'-ac',str(ch),'-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32)
F=lambda x,f,k:sosfilt(butter(2,f,k,fs=sr,output='sos'),x,axis=0);rng=np.random.default_rng(5)
v=rd('town_vo.mp3',1,'-af','highpass=f=75,equalizer=f=3200:t=q:w=1:g=2,acompressor=threshold=0.08:ratio=3:attack=6:release=110:makeup=1.7,atempo=1.08')
vo,fx,mu=np.zeros(n),np.zeros((n,2)),np.zeros((n,2))
def put(a,at,y,g=1,pan=0,end=None):                        # at, end = scene seconds
    i=max(0,int(V(at)*sr));y=y[:n-i]
    if end:m=max(1,int(V(end)*sr)-i);y=np.array(y[:m]);w=min(len(y),int(.06*sr));y[-w:]*=np.linspace(1,0,w) if y.ndim==1 else np.linspace(1,0,w)[:,None]
    if a.ndim==2 and y.ndim==1:y=np.stack([y*(1-max(0,pan)),y*(1+min(0,pan))],1)
    a[i:i+len(y)]+=y*g
for a,b,at,w in MP['old']:
    y=v[max(0,int((a/K-.03)*sr)):int((b/K+.09)*sr)].copy();q=int(.015*sr);y[:q]*=np.linspace(0,1,q);y[-3*q:]*=np.linspace(1,0,3*q);r=np.sqrt((y**2).mean());put(vo,at-.03,y*min(1.9,.12/r)**.7)
for i,(a,b,d) in enumerate(MP['lines']):
    y,_=sf.read(f'kok/n{i:02}.wav');r=np.sqrt((y[np.abs(y)>.01]**2).mean());put(vo,a,y*(.135/r)**.68*(.85 if i in(5,19) else 1))
E={};h=sr//60                                              # lip sync, in scene time
G=np.arange(66*60)/60
for k in'NMCG':
    m=np.zeros(n)
    for a,b in [(x[0],x[1]) for x in MP['lines']] if k=='N' else [(x[2],x[2]+x[1]-x[0]) for x in MP['old'] if x[3]==k]:m[int(V(a)*sr)-900:int(V(b)*sr)+900]=1
    e=np.sqrt(np.convolve((vo*m)**2,np.ones(1200)/1200,'same'));E[k]=[round(float(min(1,q*4.6)),2) for q in np.interp(V(G),t,e)*(G<65)]
open('town_env.js','w').write('export default '+json.dumps(E));json.dump([round(float(np.interp(i/30,PV,PS))/K,4) for i in range(NF)],open('frames.json','w'))
class P(np.ndarray):                                       # layered sounds of different lengths add up
    def __add__(a,o):
        a=np.asarray(a);o=np.asarray(o)
        if o.ndim==0:return (a+o).view(P)
        m=max(len(a),len(o));return (np.pad(a,(0,m-len(a)))+np.pad(o,(0,m-len(o)))).view(P)
    __radd__=__add__
pw=lambda f:(lambda *a,**k:np.asarray(f(*a,**k)).view(P))
def X(d):return np.arange(int(d*sr))/sr
@pw
def tone(q,d,dec):x=X(d);return np.sin(2*np.pi*q*x)*np.exp(-x*dec)*np.minimum(1,x*300)
@pw
def nz(d,lo,hi,dec):x=X(d);return F(rng.normal(size=len(x)),[lo,hi],'band')*np.exp(-x*dec)
@pw
def thud(f0=60,d=.5,dec=10,g=1.):x=X(d);return np.tanh(2*np.sin(2*np.pi*np.cumsum(f0+90*np.exp(-x*40))/sr))*np.exp(-x*dec)*g
def whoosh(d,pk=.7,lo=350,hi=5200):x=X(d);u=x/d;return F(rng.normal(size=len(x)),[lo,hi],'band')*np.where(u<pk,(u/pk)**2.2,((1-u)/(1-pk))**1.5)
def boom(d=1.6):x=X(d);return np.tanh(2*np.sin(2*np.pi*np.cumsum(32+80*np.exp(-x*12))/sr))*np.exp(-x*2.8)
def engine(d,f0,f1):x=X(d);f=np.linspace(f0,f1,len(x))*(1+.03*np.sin(2*np.pi*5*x));p=np.cumsum(f)/sr;y=(p%1*2-1)+.7*((p*.5)%1*2-1)+.35*rng.normal(size=len(x));return np.tanh(1.6*F(y,[35,520],'band'))
def fd(y,a,b):m=len(y);w=np.ones(m);i,j=int(a*sr),int(b*sr);w[:i]=np.linspace(0,1,i);w[-j:]*=np.linspace(1,0,j);return y*w
clink=lambda:tone(2900,.35,13)+.7*tone(4350,.35,16)+.4*tone(6100,.35,20)
glass=lambda:nz(.7,2500,14000,7)+sum(.3*np.roll(tone(rng.uniform(2500,7000),.7,14),int(rng.uniform(0,.3)*sr)) for _ in range(9))
def fireb(d):x=X(d);c=np.zeros(len(x));k=rng.integers(0,len(x),int(d*26));c[k]=rng.uniform(.3,1,len(k));return .5*F(rng.normal(size=len(x)),[90,900],'band')*(1+.5*np.sin(2*np.pi*7*x))+3*fftconvolve(c,nz(.03,1500,9000,160))[:len(x)]
# day ambience / night crickets
day=F(rng.normal(size=(n,2)),[150,900],'band')*.012;x=t;cr=np.sin(2*np.pi*4300*x)*(np.sin(2*np.pi*31*x)>0)*(np.sin(2*np.pi*1.7*x)>.2)
nt=((s>24.8)&(s<37.75))|((s>15.7)&(s<18.4));fx+=day*(~nt&(s<48.4)|(s>53.6))[:,None]+np.stack([cr*.010,cr*.007],1)*nt[:,None]
put(fx,3.66,whoosh(.3),.16);put(fx,3.9,thud(50,.5,8),.22)
put(fx,6.45,whoosh(.45),.22);put(fx,6.85,nz(.9,1800,9000,4),.16);put(fx,7.0,nz(.8,2500,9000,5),.10)
for k in range(9):put(fx,7.98+k*.17,thud(95,.12,34)+nz(.08,600,3000,60),.16*(1-k*.09))
for at in(11.05,15.55):put(fx,at,nz(.14,900,3400,14)+tone(1500,.09,30)*.3,.14)
siren=np.sin(2*np.pi*np.cumsum(700+250*np.sin(2*np.pi*.8*X(2.2)))/sr);put(fx,9.3,fd(siren,.2,1.0),.018,end=11.3)
for k in range(2):x=X(1.1);put(fx,16.1+k*1.35,F(np.tanh(3*np.sin(2*np.pi*46*x+3*np.sin(2*np.pi*23*x))),[60,600],'band')*np.sin(np.pi*x/1.1)**2,.07)
put(fx,18.35,whoosh(.85,.85,300,2600),.20);put(fx,19.12,glass(),.34);put(fx,19.14,boom(1.2),.30);put(fx,19.16,whoosh(1.0,.12,120,2500),.42);put(fx,19.3,fd(fireb(1.15),.02,.25),.16,end=20.35)
put(fx,20.4,fd(nz(4.4,3000,9000,.35),.05,.5),.022,end=24.8);put(fx,23.35,whoosh(.25),.10)
for at in(25.35,26.05):put(fx,at,nz(.03,900,6000,90)+nz(.05,600,4000,70)*.7,.5)
for k in range(13):put(fx,27.2+k*.178,thud(100,.12,34)+nz(.07,700,3000,60),.17,(-1)**k*.2)
put(fx,30.42,clink(),.16);put(fx,30.55,whoosh(.4),.2);put(fx,30.87,thud(70,.4,12)+nz(.2,300,2500,18),.42)
put(fx,31.76,nz(.04,1200,7000,80),.4)
dr=np.sin(2*np.pi*55*X(3.9))+.6*np.sin(2*np.pi*58.3*X(3.9))+.3*np.sin(2*np.pi*110.7*X(3.9));put(fx,31.75,fd(dr,.6,.3),.045,end=35.55)
put(fx,35.55,fd(engine(2.05,46,62),.08,.1),.17,end=37.75)
for k in range(9):put(fx,35.65+k*.23,tone(1250+130*(k%3),.12,34)+.5*tone(1870,.1,40),.055,(-1)**k*.5)
put(fx,37.75,fd(engine(2.15,72,38),.1,.05),.27,end=40.1);put(fx,39.85,fd(engine(8.5,34,34),.03,.1),.075,end=48.5);put(fx,39.95,nz(.7,400,5000,6),.16)
put(fx,40.05,boom(.9),.22);put(fx,41.76,whoosh(.2),.10)
for p in range(5):
    for k in range(9):put(fx,43.05+k*.157+p*.031,thud(95,.1,36)+nz(.07,700,3000,60),.085,(-1)**p*.4)
x=X(1.3);put(fx,43.08,fd(sum(np.sin(2*np.pi*np.cumsum(f*(1+.05*np.sin(2*np.pi*(5+i)*x))*(1+.12*x))/sr) for i,f in enumerate((640,820,1040)))/3+0,.05,.7),.035)
put(fx,47.55,whoosh(.25),.16);put(fx,47.75,thud(45,.7,6),.30)
put(fx,48.8,fd(F(np.sign(np.sin(2*np.pi*118*X(1.0))),[200,1800],'band'),.05,.1),.035)
for k in range(26):put(fx,51.0+1.7*(k/26)**.7,tone(1150+90*(k%5),.1,38)+.5*tone(1720,.08,44),.05,((k%3)-1)*.5)
for at in(52.78,52.95):put(fx,at,nz(.05,1800,9000,70)+tone(2300,.05,60)*.4,.55)
put(fx,53.18,whoosh(.42,.3,100,2200),.5);put(fx,53.2,glass(),.16);put(fx,53.2,boom(.6),.3)
put(fx,53.6,fd(engine(11.6,50,50),.05,.6),.075);put(fx,61.25,tone(82,.9,3)+tone(123,.9,3)*.5,.0)
# one dreamy bed the whole way like the trend, cut dead for the face-off and the lighter
import dream,sys
DR=dream.make(T);DR/=np.sqrt((DR**2).mean());g=np.interp(s,[0,19.08,19.12,20.6,21.2,48.4,48.46,53.55,54.2,65.3],[1,1,0,0,1,1,0,0,1,1]);mu=DR*.052*g[:,None]
k=int(.09*sr);ev=np.clip(np.convolve(np.abs(vo),np.ones(k)/k,'same')/.03,0,1);duck=1-.42*np.convolve(ev,np.ones(int(.15*sr))/int(.15*sr),'same')
for name,mg in(('m10.wav',1),('m10_nomusic.wav',0)):
    y=np.stack([vo*1.15]*2,1)+fx*(1-.25*ev)[:,None]+mg*mu*duck[:,None];y*=np.clip((T-t)/.25,0,1)[:,None];sf.write('t.wav',y,sr)
    L=float(re.findall(r'I:\s+(-[\d.]+) LUFS',subprocess.run(['ffmpeg','-nostats','-i','t.wav','-af','ebur128=framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr)[-1])
    subprocess.run(['ffmpeg','-y','-v','error','-i','t.wav','-af',f'volume={-13.4-L}dB,alimiter=limit=0.82:attack=2:release=80:level=false','-ar','44100',name],check=True)
print('length',T,NF)
for a,b,name in((24.8,31.7,'train'),(44.6,48.3,'hero'),(54.9,60.9,'end'),(5,15.5,'gossip')):
    q=(s>a)&(s<b)&(ev>.8);print(name,'voice over rest dB',round(20*np.log10((vo[q]*1.15).std()/((fx*(1-.25*ev)[:,None]+mu*duck[:,None])[q].std())),1))
