import json,re,subprocess,glob,numpy as np,cv2,soundfile as sf
from scipy.signal import butter,sosfilt
sr=44100;W,H=1080,1920;f30=lambda t:round(t*30+1e-6)
FF=222;DF=374;FLIP,DROP=FF/30,DF/30;b=.6325;TD=15.85;T=f30(DROP+10.6)/30;NT=f30(T);n=int(T*sr);t=np.arange(n)/sr
BC=[0,4,6,8,10,12]
rd=lambda f,ch,*x:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,*x,'-ac',str(ch),'-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32)
eqv='highpass=f=70,equalizer=f=180:t=q:w=1:g=1.5,equalizer=f=3500:t=q:w=1:g=2,acompressor=threshold=0.08:ratio=2.5:attack=8:release=120:makeup=1.6'
v0=rd('vend_vo.mp3',1,'-af',eqv);vf=rd('vend_vo.mp3',1,'-af',eqv+',atempo=1.1');K=1/1.1;vs=rd('vend_vo.mp3',1,'-af',eqv+',atempo=1.06');J=1/1.06
vo,fx=np.zeros(n),np.zeros((n,2))
def put(a,at,y,g=1):
    i=max(0,int(at*sr));y=y[:n-i]
    if a.ndim==2 and y.ndim==1:y=np.stack([y,y],1)
    a[i:i+len(y)]+=y*g
def seg(x,p,q):
    y=x[max(0,int((p-.05)*sr)):int((q+.12)*sr)].copy();w=int(.02*sr);y[:w]*=np.linspace(0,1,w);y[-3*w:]*=np.linspace(1,0,3*w);return y
E={}
for k,x,p,q,at in(('a',vf,.03*K,2.17*K,.06),('b',vf,2.424*K,4.364*K,2.14),('c',vf,4.657*K,6.203*K,4.03),('p',vf,6.536*K,7.254*K,5.60),('g',vf,7.541*K,8.392*K,6.42),('d',vs,9.643*J,11.84*J,7.44),('e',vs,13.038*J,14.35*J,9.80)):put(vo,at-.05,seg(x,p,q));E[k]=(at,at+q-p)
print(E)
rng=np.random.default_rng(3);F=lambda x,f,k:sosfilt(butter(2,f,k,fs=sr,output='sos'),x,axis=0)
def whoosh(d,pk=.75):
    m=int(d*sr);u=np.arange(m)/m;y=F(rng.normal(size=(m,2)),[350,5200],'band');return y*(np.where(u<pk,(u/pk)**2.4,((1-u)/(1-pk))**1.5))[:,None]
def tone(q,d,dec):x=np.arange(int(d*sr))/sr;return np.sin(2*np.pi*q*x)*np.exp(-x*dec)*np.minimum(1,x*300)
# bait: hallway hum, coil motor, two hits, footsteps, coin, two snacks landing
hum=F(rng.normal(size=(n,2)),[80,300],'band')*.6+(np.sin(2*np.pi*60*t)+.5*np.sin(2*np.pi*120*t))[:,None]*.12;put(fx,0,hum[:int(FLIP*sr)],.09)
def motor(d):x=np.arange(int(d*sr))/sr;return (np.sign(np.sin(2*np.pi*92*x))*.5+np.sin(2*np.pi*184*x))*(.75+.25*np.sin(2*np.pi*19*x))*np.minimum(1,x/.03)*np.minimum(1,(d-x)/.05)
def bang(f0,dec,nz):x=np.arange(int(.6*sr))/sr;return np.tanh(2*np.sin(2*np.pi*np.cumsum(f0+90*np.exp(-x*45))/sr))*np.exp(-x*dec)+nz*F(rng.normal(size=len(x)),[700,4500],'band')*np.exp(-x*38)
def rustle(d):x=np.arange(int(d*sr))/sr;return F(rng.normal(size=len(x)),[2500,9000],'band')*np.exp(-x*16)*(1+np.sin(2*np.pi*37*x))*.5
put(fx,.15,motor(.8),.035);put(fx,.97,rustle(.35),.16)
for h in(2.72,3.05):put(fx,h,bang(75,11,1.0),.34);put(fx,h+.02,tone(410,.35,14)+tone(617,.35,16),.05);put(fx,h+.03,rustle(.3),.10)
for k_ in range(3):put(fx,3.60+k_*.17,bang(110,45,.25),.09)
for k_ in range(5):put(fx,4.08+k_*.2,bang(110,45,.25),.05+.012*k_)
put(fx,5.98,tone(2350,.5,11)+.7*tone(3480,.5,13)+.4*tone(5200,.5,18),.10);put(fx,6.08,tone(880,.25,14),.06);put(fx,6.32,motor(.22),.03)
for h in(6.93,7.09):put(fx,h,bang(120,20,.7),.26);put(fx,h,rustle(.35),.16)
CH=[]
def words(k,ws,wt):
    a,e=E[k];c=np.cumsum([0]+wt)/sum(wt)
    for i,w in enumerate(ws):CH.append([w,a+(e-a)*c[i],None])
words('d',["STOP","LEAVING","YOUR SHIT","FOR THE","NEXT GUY"],[.17,.21,.24,.14,.24]);words('e',["YOU ALREADY","PAID","FOR IT"],[.44,.28,.28])
HIT=[DROP-TD+q for q in(14.55,14.87,15.18,15.50)]
for i in range(len(CH)-1):CH[i][2]=CH[i+1][1]
CH[4][2]=E['d'][1]+.14;CH[-1][2]=HIT[0]
x=np.arange(int(1.9*sr))/sr;sub=np.tanh(2.2*np.sin(2*np.pi*np.cumsum(33+95*np.exp(-x*13))/sr))*np.exp(-x*2.6);put(fx,DROP,sub,.40);put(fx,DROP-.34,whoosh(.42,.8),.22)
for k in BC[1:]:put(fx,DROP+k*b-.18,whoosh(.28),.045)
# score: its own hit lands on the flip, its own drum run leads into its own drop
mu=rd('../episodes/mb2_score_a/music.mp3',2).reshape(-1,2).copy();mid=mu.mean(1,keepdims=True);mu=mid+(mu-mid)*1.25;mu/=np.sqrt((mu[int(16*sr):int(28*sr)]**2).mean())
i0=int((TD-(DROP-FLIP)-.012)*sr);mu=np.concatenate([mu[:int((TD-.012)*sr)],mu[int((TD+8*b-.012)*sr):]]);z=mu[i0:i0+n-int(FLIP*sr)];M_=np.zeros((n,2));M_[int(FLIP*sr):int(FLIP*sr)+len(z)]=z
k=int(.1*sr);ev=np.clip(np.convolve(np.abs(vo),np.ones(k)/k,'same')/.03,0,1);duck=1-.45*np.convolve(ev,np.ones(int(.2*sr))/int(.2*sr),'same')
g=np.interp(t,[FLIP,HIT[0]-.05,HIT[0],DROP-.06,DROP-.05,DROP-.012,DROP-.01],[.17,.17,.20,.25,.03,.03,.27])*np.where(t<HIT[0]-.05,duck,1)*np.clip((T-t)/.5,0,1)
y=np.stack([vo*.8]*2,1)+fx+M_*g[:,None];sf.write('t.wav',y,sr)
L=float(re.findall(r'I:\s+(-[\d.]+) LUFS',subprocess.run(['ffmpeg','-nostats','-i','t.wav','-af','ebur128=framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr)[-1])
subprocess.run(['ffmpeg','-y','-v','error','-i','t.wav','-af',f'volume={-12.3-L}dB,alimiter=limit=0.84:attack=2:release=80:level=false','-ar','44100','m8.wav'],check=True)
s_=(ev>.8)&(t>FLIP);print('voice over music dB',20*np.log10((vo[s_]*.8).std()/(M_*g[:,None])[s_].std()))
# ---------- picture ----------
c=open('cut4.py').read();g={'np':np,'cv2':cv2,'W':W,'H':H,'f30':f30};from PIL import Image,ImageDraw,ImageFont;g.update(Image=Image,ImageDraw=ImageDraw,ImageFont=ImageFont)
exec(c[c.index("OS='/usr"):c.index("sm=fn(MS")],g);fn,spr,draw,eo,cl,AN,OS=(g[k] for k in('fn','spr','draw','eo','cl','AN','OS'));bg=lambda z:fn('serif-italic.ttf',z);CR=(255,236,205)
fz=lambda q,w:next(fn(AN,z) for z in range(560,60,-6) if fn(AN,z).getlength(q)<=w)
G=lambda i:(glob.glob(f'clips/{i}.mp4')+glob.glob(f'clips/*-{i}-full*'))[0]
rich=("scale=-2:1920:flags=lanczos,crop=1080:1920:(iw-1080)*{x}:0,eq=contrast=1.14:saturation=1.22:gamma=1.02,colorbalance=rs=.02:bs=-.01:rh=.05:bh=-.05,vignette=PI/6,format=rgb24")
def load(id_,ss,x,sp,N):                                  # speed ramp: rips in, then settles
    uu=np.arange(N)/30;src=sp*uu+.55*sp*(1-np.exp(-uu*6))/1.5;M=int(src[-1]*30)+3
    raw=subprocess.run(['ffmpeg','-v','error','-ss',str(ss),'-i',G(id_),'-vf','fps=30,'+(rich.format(x=x) if id_!=4444 else rich.format(x=x).replace('contrast=1.14:saturation=1.22:gamma=1.02','contrast=1.42:saturation=1.6:gamma=.86').replace('rh=.05:bh=-.05','rm=.06:bm=-.05:rh=.07:bh=-.09')),'-frames:v',str(M),'-f','rawvideo','-'],capture_output=True).stdout
    A=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3);assert len(A)>=M-3,(id_,len(A),M);ix=np.minimum(np.round(src*30).astype(int),len(A)-1);A=A[ix];del raw;return A,np.arange(N)
CL=[(3133,.2,.5,1.5),(4204,4,.50,2.2),(4113,8,.30,2.0),(4051,2,.50,2.4),(4038,.3,.75,1.9),(44370,14,.5,1.5)]
def zoomblur(fr,amt):
    if amt<.006:return fr
    s_=cv2.resize(fr,(W//2,H//2),interpolation=cv2.INTER_AREA).astype(np.float32);o=np.zeros_like(s_)
    for k in range(9):
        z=1+amt*k/8;M=np.float32([[z,0,W/4*(1-z)],[0,z,H/4*(1-z)]]);o+=cv2.warpAffine(s_,M,(W//2,H//2),borderMode=cv2.BORDER_REFLECT)
    o=cv2.resize(o/9,(W,H));k=min(1,amt/.05);return np.clip(fr*(1-k)+o*k,0,255).astype(np.uint8)
def zoom(fr,z,dx=0,dy=0):return cv2.warpAffine(fr,np.float32([[z,0,W/2*(1-z)+dx],[0,z,H/2*(1-z)+dy]]),(W,H),borderMode=cv2.BORDER_REFLECT)
bp=subprocess.Popen(['ffmpeg','-v','error','-i','bait_vend.mp4','-vf','format=rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)
bf=fn(OS,64,[700,100]);BX=[]
CB=[]
for k_,ws in(('a',["When a snack","gets stuck in a","vending machine"]),('b',["most people","hit it twice","and walk away"]),('c',["Then the next guy","walks up"]),('p',["pays once"]),('g',["and gets two"])):
    a,e=E[k_];c_=np.cumsum([0]+[len(w) for w in ws]);CB+=[(w,a+(e-a)*c_[i]/c_[-1],a+(e-a)*c_[i+1]/c_[-1]) for i,w in enumerate(ws)]
for q,a,e in CB:
    w=int(bf.getlength(q))+44;im=Image.new('RGB',(w,96));ImageDraw.Draw(im).text((22,46),q,font=bf,fill='white',anchor='lm');BX.append((np.asarray(im),a,e))
SP=[spr(w,fz(w,820 if len(w)>5 else 700),pad=120) for w,_,_ in CH]
# FINISH becomes a window: camera flies through the middle I into the footage
MK=[]
for w_,z_ in(("GO",620),("GET",760),("IT",520),("IT",620)):
    ff=fz(w_,z_);big=fn(AN,ff.size*4);x0,y0,x1,y1=big.getbbox(w_);MW,MH=x1-x0+80,y1-y0+80;m0=Image.new('L',(MW,MH));ImageDraw.Draw(m0).text((40-x0,40-y0),w_,font=big,fill=255);MK.append(np.asarray(m0))
mk=MK[3];MH,MW=mk.shape;ax=40-x0+big.getlength("I")/2;ay=MH/2
FLY=DROP-.33
NEW=[spr(q,bg(z),CR,.45) for q,z in(("it's still",230),('yours.',250))]
GL=[load(*CL[j][:4],14) for j in(3,4,2,1)]
wr=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-maxrate','20M','-bufsize','28M','-pix_fmt','yuv420p','vis8.mp4'],stdin=subprocess.PIPE)
edges=[f30(DROP+k*b) for k in BC]+[NT];lead=DF-f30(FLY);cur=-1;A=None;A0=load(*CL[0][:4],edges[1]-DF+lead) ;rg=np.random.default_rng(2)
for i in range(NT):
    tt=i/30+1e-6
    if i<FF:
        fr=np.frombuffer(bp.stdout.read(W*H*3),np.uint8).reshape(H,W,3).copy()
        z=eo((tt-(FLIP-.14))/.14) if tt>FLIP-.14 else 0
        if z:fr=zoomblur(zoom(fr,1+.5*z**2),.16*z)
        for im,a,e in BX:
            if a<=tt<e:h,w=im.shape[:2];x=(W-w)//2;yy=1452;fr[yy:yy+h,x:x+w]=cv2.addWeighted(fr[yy:yy+h,x:x+w],.2,im,.8,0)|im//1*(im>120)
    elif i<DF:
        if i==FF:bp.kill()
        fr=np.zeros((H,W,3),np.uint8)
        for k,(w,a,e) in enumerate(CH):                    # endless push-in: every word comes from deep and flies past the lens
            last=k==len(CH)-1
            if last and tt>=FLY:continue
            if a-.02<=tt<(e if last else e+.10):
                q=eo((tt-a+.03)/.15);ex=0 if last else cl((tt-(e-.05))/.15);sc=(.35+.65*q)*(1+.10*(tt-a))*(1+4.5*ex**2);bl=(1-q)*22+ex*46;draw(fr,SP[k],W/2,H/2,q*(1-ex**1.5),sc,bl,bl)
        if HIT[0]<=tt<FLY:                                  # every drum hit punches the word bigger and shows another place through it
            j=max(q for q in range(4) if HIT[q]<=tt);u=tt-HIT[j];sc=1+.14*np.exp(-u*14)+.10*u;s4=sc/4;mj=MK[j];px=W/2-mj.shape[1]/2*s4
            m_=cv2.warpAffine(mj,np.float32([[s4,0,px],[0,s4,H/2-mj.shape[0]/2*s4]]),(W,H),flags=cv2.INTER_AREA).astype(np.float32)[...,None]/255
            A_,x_=GL[j];ft=A_[x_[min(13,int(u*30)+1)]];wh=.75*np.exp(-u*16);fr=np.clip((np.minimum(255,ft*1.35)*(1-wh)+255*wh)*m_,0,255).astype(np.uint8)
        if tt>=FLY:
            p=(tt-FLY)/(DROP-FLY);sc=1.03*np.exp(np.log(15)*p**1.8);s4=sc/4;px=W/2+(ax-MW/2)/4*1.03*(1-p)**2;M=np.float32([[s4,0,px-ax*s4],[0,s4,H/2-ay*s4]])
            m_=cv2.warpAffine(mk,M,(W,H),flags=cv2.INTER_AREA if s4<1 else cv2.INTER_LINEAR)
            if p>.25:m_=cv2.GaussianBlur(m_,(0,0),1+9*p)
            foot=A0[0][A0[1][i-f30(FLY)]];foot=zoomblur(zoom(foot,1.5-.3*p),.10);wh=0;foot=foot*(1-wh)+255*wh;m_=m_.astype(np.float32)[...,None]/255;fr=np.clip(foot*m_,0,255).astype(np.uint8)
    else:
        k=max(q for q in range(len(CL)) if edges[q]<=i)
        if k!=cur:
            if k:A0=None
            cur=k;A=None;A,ix=A0 if k==0 else load(*CL[k],edges[k+1]-edges[k])
        u=(i-edges[k])/30;fr=A[ix[(i-edges[k])+(lead if k==0 else 0)]];h=k==0
        z=1.03+.035*u+(.22 if h else .16)*np.exp(-u*(6 if h else 10));sh=(16 if h else 5)*np.exp(-u*7);fr=zoomblur(zoom(fr,z,rg.normal()*sh,rg.normal()*sh),(.20 if h else .15)*np.exp(-u*(9 if h else 15)))
        r=(edges[k+1]-i)/30
        if r<.10:fr=zoomblur(zoom(fr,1+.25*(1-r/.10)**2),.12*(1-r/.10))
        fl=(.28 if h else .16)*np.exp(-u*(11 if h else 16))
        if fl>.02:fr=cv2.addWeighted(fr,1-fl,np.full_like(fr,255),fl,0)
        fr=fr.copy()
    ta=DROP+12*b+.35
    if tt>=ta:
        for j,s_ in enumerate(NEW):
            u=tt-ta-j*.42;q=eo(u/.6)
            if u>0:draw(fr,s_,W/2,H*.72+(j-.5)*215+(1-q)*30,q,1+.012*u,(1-q)*24,(1-q)*24)
    if T-tt<.4:fr=(fr*cl((T-tt)/.4)).astype(np.uint8)
    wr.stdin.write(fr.tobytes())
wr.stdin.close();wr.wait()
subprocess.run(['ffmpeg','-y','-v','error','-i','vis8.mp4','-i','m8.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart','vending-machine.mp4'],check=True)
print('FLIP',FLIP,'DROP',DROP,'T',T,'hits',HIT)
