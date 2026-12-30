import json,re,subprocess,numpy as np,soundfile as sf
src=open('mix10.py').read();DROP=456/30;BT=.6325;T=round((DROP+14.0)*30)/30;sr=44100;n=int(T*sr);t=np.arange(n)/sr
from scipy.signal import butter,sosfilt,fftconvolve
rng=np.random.default_rng(5);F=lambda x,f,k:sosfilt(butter(2,f,k,fs=sr,output='sos'),x,axis=0)
exec(src[src.index("class P(np.ndarray)"):src.index("# day ambience")])
TK='assets/voice-idle.mp3'
L=[('a1',.08,.0,3.26,1.25),('a2',2.84,3.50,4.98,1.25),('b1',4.32,5.41,6.60,1.25),('b2',5.55,6.80,8.12,1.25),('la',6.74,8.38,8.57,1.25),('g',6.98,8.61,9.74,1.25),('si',8.28,10.30,10.74,1.25),('t1',8.80,11.31,12.27,1.2),('t2',9.80,12.78,14.64,1.2),('q',12.35,16.28,17.90,1.12)]
vo,fx=np.zeros(n),np.zeros((n,2));E={}
for nm,at,a,b,P_ in L:
    subprocess.run(['ffmpeg','-y','-v','error','-ss',str(a),'-t',str(b-a),'-i',TK,'-ac','1','-af',f'aresample=44100,asetrate={int(44100*P_)},aresample=44100:resampler=soxr,highpass=f=80,equalizer=f=3200:t=q:w=1:g=1.5,acompressor=threshold=0.14:ratio=1.8:attack=8:release=140:makeup=1.2','l.wav'],check=True)
    z,_=sf.read('l.wav');w=int((.004 if 0 else .012)*sr);z[:w]*=np.linspace(0,1,w);z[-2*w:]*=np.linspace(1,0,2*w)
    r=np.sqrt((z[np.abs(z)>.01]**2).mean());z=z*((.135/r)**.68 if nm not in('la','si') else .8);i=int(at*sr);vo[i:i+len(z)]+=z;E[nm]=(at,at+len(z)/sr)
print({k:(round(a,2),round(b,2)) for k,(a,b) in E.items()})
TD=15.85;HT=[DROP-TD+x for x in(14.55,14.87,15.18,15.50)]
Q=dict(k1=3.14,king=4.20,k2=5.24,tower=5.52,k3=6.62,gone=6.94,empty=8.15,room=11.62,back=HT[0],hits=HT,end=DROP)
q=np.sqrt(np.convolve(vo**2,np.ones(1200)/1200,'same'));lip=[round(float(min(1,x*4.6)),2) for x in np.interp(np.arange(0,DROP+1,1/60),t,q)]
open('idle_cues.js','w').write('export const Q='+json.dumps(Q)+';export const ENV={N:'+json.dumps(lip)+'};')
NB=456;json.dump([i/30 for i in range(NB)],open('frames.json','w'));json.dump(dict(E=E,Q=Q,DROP=DROP,BT=BT,T=T),open('idle.json','w'))
def put(at,y,g=1,pan=0,end=None):
    i=max(0,int(at*sr));y=np.asarray(y)[:n-i]
    if end:m=max(1,int(end*sr)-i);y=np.array(y[:m]);w=min(len(y),int(.04*sr));y[-w:]*=np.linspace(1,0,w) if y.ndim==1 else np.linspace(1,0,w)[:,None]
    if y.ndim==1:y=np.stack([y*(1-max(0,pan)),y*(1+min(0,pan))],1)
    fx[i:i+len(y)]+=y*g
S=lambda a,b:((t>=a)&(t<b))[:,None]
day=F(rng.normal(size=(n,2)),[150,900],'band')*.012;fx+=day*S(0,Q['room'])
hum=F(rng.normal(size=(n,2)),[70,240],'band')*.03+(np.sin(2*np.pi*120*t)*.004)[:,None];fx+=hum*S(Q['room'],DROP-.05)
tick=lambda f:tone(f,.06,90)+nz(.03,2500,9000,140)*.7
x,g_=.12,.42
while x<Q['k1']-.32:put(x,tick(2300),.16,(-1)**int(x*9)*.3);x+=max(.05,.42*(1-x/2.5));
for a in np.arange(.3,2.6,.36):put(a,whoosh(.3,.5,500,3500),.035,rng.uniform(-.7,.7))
def chirp(f):x=X(.09);return np.sin(2*np.pi*np.cumsum(f+1300*np.sin(np.pi*x/.09))/sr)*np.sin(np.pi*x/.09)
for a in(1.0,1.12,2.2,3.24,3.31,3.38,8.6,8.72,10.9,11.02):put(a,chirp(3100),.035,.2)
put(Q['k1']-.3,tone(880,.12,20)+tone(1320,.12,20),.05)
for K in(Q['k1'],Q['k2'],Q['k3']):
    put(K-.34,whoosh(.4,.85,250,3500),.26);put(K,thud(58,.45,9),.55);put(K,nz(.18,400,3500,22),.35);put(K+.01,tone(330,.22,16)+tone(495,.2,18),.10)
    x=X(.62);put(K+.05,np.sin(2*np.pi*np.cumsum(520+900*x/.62)/sr)*np.sin(np.pi*x/.62)**.7,.030,.3)
x=X(.8);put(Q['gone'],np.sin(2*np.pi*np.cumsum(1500-750*x/.8+30*np.sin(2*np.pi*7*x))/sr)*(1-x/.8)**.6*np.minimum(1,x*30),.045);put(Q['gone']+.78,tone(2640,.6,7)+.6*tone(3960,.6,9),.11)
put(Q['empty']-.1,whoosh(.3),.05)
put(Q['room'],thud(45,.6,7),.22)
for a in(11.9,12.9):put(a,tick(1500),.07,-.4)
for a in HT:put(a,thud(50,.35,12),.16)
put(HT[1],nz(.10,1500,9000,30),.14)
put(DROP-.4,whoosh(.45,.9,300,6000),.32);put(DROP,boom(1.9),.40);put(DROP,nz(1.3,1500,9000,3.4),.09)
mu=np.zeros((n,2))
sc=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','assets/score-a.mp3','-ac','2','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
mid=sc.mean(1,keepdims=True);sc=mid+(sc-mid)*1.25;sc/=np.sqrt((sc[int(16*sr):int(28*sr)]**2).mean())
R0=Q['room'];a=int((TD-(DROP-R0)-.012)*sr);z=sc[a:a+n-int(R0*sr)];M=np.zeros((n,2));M[int(R0*sr):int(R0*sr)+len(z)]=z
gs=np.interp(t,[R0,R0+.3,HT[0]-.05,HT[0],DROP-.06,DROP-.05,DROP-.012,DROP-.01,T-1.8,T-.05],[0,.15,.17,.20,.25,.03,.03,.27,.27,0])
k=int(.1*sr);ev=np.clip(np.convolve(np.abs(vo),np.ones(k)/k,'same')/.03,0,1);sm=np.convolve(ev,np.ones(int(.2*sr))/int(.2*sr),'same')
sl=np.convolve(ev,np.ones(int(.55*sr))/int(.55*sr),"same");duckS=1-.70*np.clip(sl*1.6,0,1);duckT=1-.42*sm
y=np.stack([vo*np.where(t>DROP,1.45,1.1)]*2,1)+fx*(1-.2*ev)[:,None]+mu*duckT[:,None]+M*(gs*duckS)[:,None];sf.write('t.wav',y,sr)
Lf=float(re.findall(r'I:\s+(-[\d.]+) LUFS',subprocess.run(['ffmpeg','-nostats','-i','t.wav','-af','ebur128=framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr)[-1])
subprocess.run(['ffmpeg','-y','-v','error','-i','t.wav','-af',f'volume={-13.2-Lf}dB,alimiter=limit=0.82:attack=2:release=80:level=false','-ar','44100','idle.wav'],check=True)
for nm,s_ in(('town',(t<DROP)&(ev>.8)),('nature',(t>DROP)&(ev>.8))):print(nm,'voice over rest dB',round(20*np.log10((vo[s_]*(1.45 if nm=='nature' else 1.1)).std()/(y[s_,0]-vo[s_]*(1.45 if nm=='nature' else 1.1)).std()),1))

