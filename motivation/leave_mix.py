import json,re,subprocess,numpy as np,soundfile as sf
src=open('mix10.py').read();DROP=461/30;BT=1.1255;T=round((DROP+14.6)*30)/30;sr=44100;n=int(T*sr);t=np.arange(n)/sr
from scipy.signal import butter,sosfilt,fftconvolve
rng=np.random.default_rng(5);F=lambda x,f,k:sosfilt(butter(2,f,k,fs=sr,output='sos'),x,axis=0)
exec(src[src.index("class P(np.ndarray)"):src.index("# day ambience")])
TK='assets/voice-example.mp3'
# name, start in video, take in, take out, speed
L=[('a1',.10,.16,1.05,1.25),('a2',1.06,1.42,2.72,1.25),('ch',2.28,2.98,3.16,1.25),('b1',2.52,3.26,4.31,1.25),('b2',3.60,4.72,7.26,1.25),('c1',5.92,7.70,8.37,1.25),('c2',6.62,8.66,10.28,1.25),('la',7.95,10.39,10.62,1.25),
('e1',8.25,10.72,11.23,1.25),('e2',8.84,11.23,11.92,1.25),('e3',9.58,11.92,12.36,1.25),('si',10.38,13.36,13.80,1.25),('d1',10.86,14.38,15.50,1.25),('d2',12.02,16.00,17.10,1.25),('w',14.08,18.03,18.74,1.14),('y1',DROP+1.25,19.63,21.24,1.12),('y2',DROP+3.02,21.60,23.60,1.12)]
vo,fx=np.zeros(n),np.zeros((n,2));E={}
for nm,at,a,b,P_ in L:
    subprocess.run(['ffmpeg','-y','-v','error','-ss',str(a),'-t',str(b-a),'-i',TK,'-ac','1','-af',f'aresample=44100,asetrate={int(44100*P_)},aresample=44100:resampler=soxr,highpass=f=80,equalizer=f=3200:t=q:w=1:g=1.5,acompressor=threshold=0.14:ratio=1.8:attack=8:release=140:makeup=1.2','l.wav'],check=True)
    z,_=sf.read('l.wav');w=int((.004 if nm in('e2','e3') else .012)*sr);z[:w]*=np.linspace(0,1,w);z[-2*w:]*=np.linspace(1,0,2*w)
    r=np.sqrt((z[np.abs(z)>.01]**2).mean());z=z*((.135/r)**.68 if nm not in('ch','la','si') else .8);i=int(at*sr);vo[i:i+len(z)]+=z;E[nm]=(at,at+len(z)/sr)
print({k:(round(a,2),round(b,2)) for k,(a,b) in E.items()})
Q=dict(sign=1.03,dave=2.40,dave2=3.55,her=5.82,every=8.22,single=8.81,day=9.55,built=10.24,stop=12.98,look=14.02,end=DROP)
q=np.sqrt(np.convolve(vo**2,np.ones(1200)/1200,'same'));lip=[round(float(min(1,x*4.6)),2) for x in np.interp(np.arange(0,DROP+1,1/60),t,q)]
open('leave_cues.js','w').write('export const Q='+json.dumps(Q)+';export const ENV={N:'+json.dumps(lip)+'};')
NB=461;json.dump([i/30 for i in range(NB)],open('frames.json','w'));json.dump(dict(E=E,Q=Q,DROP=DROP,BT=BT,T=T),open('leave.json','w'))
def put(at,y,g=1,pan=0,end=None):
    i=max(0,int(at*sr));y=np.asarray(y)[:n-i]
    if end:m=max(1,int(end*sr)-i);y=np.array(y[:m]);w=min(len(y),int(.04*sr));y[-w:]*=np.linspace(1,0,w) if y.ndim==1 else np.linspace(1,0,w)[:,None]
    if y.ndim==1:y=np.stack([y*(1-max(0,pan)),y*(1+min(0,pan))],1)
    fx[i:i+len(y)]+=y*g
S=lambda a,b:((t>=a)&(t<b))[:,None]
day=F(rng.normal(size=(n,2)),[150,900],'band')*.012;cr=np.sin(2*np.pi*4300*t)*(np.sin(2*np.pi*31*t)>0)*(np.sin(2*np.pi*1.7*t)>.2)
fx+=day*S(0,DROP-.5)+np.stack([cr*.012,cr*.008],1)*S(Q['day'],Q['built'])
foot=lambda:thud(95,.12,34)+nz(.08,600,3000,60)
def steps(a,b,w,ph,g,pan=0):
    x=(np.pi*np.ceil((ph)/np.pi)-ph)/w+a
    while x<b:put(x,foot(),g,pan);x+=np.pi/w
steps(Q['sign'],Q['dave'],8.5,0,.09);steps(Q['her'],Q['every'],8.5,0,.14)
for a,b in((Q['every'],Q['single']),(Q['single'],Q['day']),(Q['day'],Q['built'])):steps(a,b,8.5,.6,.16);put(a,tone(2100,.12,60)+nz(.05,1500,7000,80),.20)
for k in range(5):steps(Q['built'],Q['stop'],7.5,k*.05,.06,(k-2)*.2)
steps(Q['stop'],Q['stop']+.42,7.5,0,.16)
def chirp(f):x=X(.09);return np.sin(2*np.pi*np.cumsum(f+1300*np.sin(np.pi*x/.09))/sr)*np.sin(np.pi*x/.09)
for a in(3.0,3.14,4.35,4.47,4.6,5.55,9.0,11.6):put(a,chirp(3100),.035,.3)
for a in(Q['sign'],Q['dave'],Q['her'],Q['built']):put(a-.12,whoosh(.28),.09)
put(2.45,whoosh(.2),.05)
# everything stops with her: two slow heartbeats, then the pull into her eye
for a in(13.35,14.72):put(a,thud(48,.45,10),.30);put(a+.2,thud(44,.4,11),.20)
put(DROP-.62,whoosh(.66,.92,250,6500),.42);put(DROP,boom(1.9),.42);put(DROP,nz(1.4,1500,9000,3.2),.10)
DR=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','assets/numbers.mp3','-t',str(T),'-af','highpass=f=70,equalizer=f=2600:t=q:w=1:g=-3','-ac','2','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float);DR=np.pad(DR,((0,max(0,n-len(DR))),(0,0)))[:n]
DR/=np.sqrt((DR**2).mean());ts=Q['stop'];mu=DR*.062
# tape stop: the town song winds down as she stops
i0=int(ts*sr);m=int(.38*sr);u=np.arange(m)/m;idx=i0+np.cumsum(1-u)**1.0;idx=np.minimum(idx.astype(int),n-1);seg=DR[idx]*.062*(1-u)[:,None]**.5;mu[i0:]=0;mu[i0:i0+m]=seg
sc=rd=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','assets/score-b.mp3','-ac','2','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
mid=sc.mean(1,keepdims=True);sc=mid+(sc-mid)*1.2;sc/=np.sqrt((sc[int(13*sr):int(28*sr)]**2).mean());ds=11.985
pre=1.15;a=int((ds-pre)*sr);z=sc[a:a+int((T-DROP+pre)*sr)];i1=int((DROP-pre)*sr);z=z[:n-i1];M=np.zeros((n,2));M[i1:i1+len(z)]=z
gs=np.interp(t,[DROP-pre,DROP-.62,DROP-.05,DROP-.045,DROP-.008,DROP-.004,T-1.6,T-.05],[0,.10,.20,.02,.02,.25,.25,0])
k=int(.1*sr);ev=np.clip(np.convolve(np.abs(vo),np.ones(k)/k,'same')/.03,0,1);sm=np.convolve(ev,np.ones(int(.2*sr))/int(.2*sr),'same')
sl=np.convolve(ev,np.ones(int(.55*sr))/int(.55*sr),"same");duckS=1-.70*np.clip(sl*1.6,0,1);duckT=1-.42*sm
y=np.stack([vo*np.where(t>DROP,1.45,1.1)]*2,1)+fx*(1-.2*ev)[:,None]+mu*duckT[:,None]+M*(gs*duckS)[:,None];sf.write('t.wav',y,sr)
Lf=float(re.findall(r'I:\s+(-[\d.]+) LUFS',subprocess.run(['ffmpeg','-nostats','-i','t.wav','-af','ebur128=framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr)[-1])
subprocess.run(['ffmpeg','-y','-v','error','-i','t.wav','-af',f'volume={-13.2-Lf}dB,alimiter=limit=0.82:attack=2:release=80:level=false','-ar','44100','leave.wav'],check=True)
for nm,s_ in(('town',(t<DROP)&(ev>.8)),('nature',(t>DROP)&(ev>.8))):print(nm,'voice over rest dB',round(20*np.log10((vo[s_]*(1.45 if nm=='nature' else 1.1)).std()/(y[s_,0]-vo[s_]*(1.45 if nm=='nature' else 1.1)).std()),1))

q=(ev>.8)&(t<Q['stop']);print('voice over town song dB',round(20*np.log10((vo[q]*1.1).std()/(mu*duckT[:,None])[q].std()),1))
