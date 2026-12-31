"""song.py : the Emu War song, written to the cut. bush band stomp: fiddle, whistle, banjo, accordion, tuba, upright bass, boots and a crowd. No synth lead.
python3 song.py workdir  (needs kit/music/render.mjs set up there, heys.npy for the crowd)"""
import json,sys,os,random,subprocess,numpy as np,soundfile as sf
W=sys.argv[1];SR=48000;B=60/135.;LEN=66.6;random.seed(7);rng=np.random.default_rng(7)
NM={n:i for i,n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
def P(s):return NM[s[:-1]]+12*(int(s[-1])+1)
def L(s):return [(None if a=='r' else P(a),float(d)) for a,d in(x.split(':') for x in s.split())]
A1='B4:.5 E5:.5 E5:.5 F#5:.5 G5:1 E5:1';A2='A4:.5 D5:.5 D5:.5 E5:.5 F#5:1 D5:1';A3='B4:.5 E5:.5 E5:.5 F#5:.5 G5:.5 A5:.5 B5:1';A4='A5:.5 F#5:.5 D5:.5 F#5:.5 E5:1 r:1'
A5='G5:.5 G5:.5 E5:.5 G5:.5 C6:1 B5:1';A6='B5:.5 G5:.5 D5:.5 G5:.5 B5:1 A5:1';A7='A5:.5 F#5:.5 D5:.5 F#5:.5 A5:.5 B5:.5 A5:1';A8='G5:.5 F#5:.5 E5:.5 D5:.5 E5:1 r:1'
MA=[A1,A2,A3,A4,A5,A6,A7,A8];CA=['Em','D','Em','DE','C','G','D','DE']
B1='E5:.25 F#5:.25 G5:.25 F#5:.25 E5:.5 B4:.5 E5:.25 F#5:.25 G5:.25 A5:.25 B5:.5 r:.5';B2='D5:.25 E5:.25 F#5:.25 E5:.25 D5:.5 A4:.5 D5:.25 E5:.25 F#5:.25 G5:.25 A5:.5 r:.5';B3='C5:.25 D5:.25 E5:.25 D5:.25 C5:.5 G4:.5 C5:.25 D5:.25 E5:.25 F#5:.25 G5:.5 r:.5';B4='B4:.25 D5:.25 F#5:.25 A5:.25 B5:.5 A5:.5 G5:.5 F#5:.5 E5:1'
MB=[B1,B2,B3,B4];CB=['Em','D','C','DE']
CH={'Em':(28,('E3','G3','B3','E4')),'D':(26,('D3','F#3','A3','D4')),'C':(24,('C3','E3','G3','C4')),'G':(31,('G3','B3','D4','G4')),'B7':(35,('B2','D#3','A3','B3'))}
T={};heys=[];stomps=[];claps=[];subs=[]
def add(tr,b,d,n,v,h=.006):T.setdefault(tr,[]).append((max(0,b*B+random.gauss(0,h)),max(.04,d*B*.92),int(n),int(max(1,min(127,v+random.gauss(0,5))))))
def mel(tr,b,s,v,tr_=0,leg=1.,acc=8):
    for n,d in L(s):
        if n is not None:add(tr,b,d*leg,n+tr_,v+(acc if b%1<.01 else 0))
        b+=d
def chord(c,b):return 'D' if c=='DE' and b<2 else 'Em' if c=='DE' else c
def bar(b,m,c,k=0,lead=('fiddle','acc2','whistle'),n=4,drums=2,ban=1,acc=1,bass=1,low=0):
    """one bar at beat b, k semitones up. drums 0 none, 1 light, 2 full, 3 four on the floor"""
    for l in lead:
        if m:mel(l,b,m,dict(fiddle=104,whistle=92,harm=100,acc2=104,bone=108,banjo2=104,trumpet=104)[l],k+dict(fiddle=0,whistle=12,harm=0,acc2=0,bone=-12,banjo2=0,trumpet=0)[l],.95)
    for q in range(n):
        r,v=CH[chord(c,q)];nb=b+q
        if bass:
            lo=r+k+(12 if r<28 else 0);f=lo+(7 if q%2 else 0)-(12 if q%2 and lo+7>40 else 0)
            add('tuba',nb,.80,f+12,112);add('upright',nb,.95,f,122);add('upright',nb+.5,.45,lo if q%2==0 else f,92);subs.append((nb,.92,lo+0 if q%2==0 else f,1. if q%2==0 else .85))
        if acc:[add('acc',nb+.5,.34,P(x)+k+12,96+(6 if q%2 else 0)) for x in v[:3]];[add('gtr',nb+.5,.30,P(x)+k,88) for x in v]
        if ban:[add('banjo',nb+.25*i,.24,P(v[j])+k+12,94+(12 if i==0 else 0)-(8 if i%2 else 0)) for i,j in enumerate((0,2,3,1) if q%2==0 else (3,1,2,3))]
        if drums:
            stomps.append((nb,1. if q%2==0 else .72));
            if q%2:claps.append((nb,1.));add('kit',nb,.2,38,96)
            for e in(0,.5):add('kit',nb+e,.1,54,64+(16 if e else 0))
            if drums>=2:add('kit',nb,.2,36,118);add('kit',nb+.5,.1,76 if q%2 else 77,86)
            if drums>=3 and q==3:[add('kit',nb+.25*i,.1,38,72+10*i) for i in range(4)];add('kit',nb+.5,.2,41,112);add('kit',nb+.75,.2,43,112);stomps.append((nb+.5,.6))
def hey(b,g=1.):heys.append((b,g))
def hit(b,c='Em',k=0,g=1.,d=.8):
    r,v=CH[c];lo=r+k+(12 if r<28 else 0);[add(t,b,d,n,120,.002) for t,n in(('tuba',lo+12),('upright',lo),('bone',lo+24),('bone',lo+31))];[add('acc',b,d,P(x)+k+12,118,.002) for x in v];[add('gtr',b,d,P(x)+k,118,.002) for x in v];subs.append((b,d,lo,1.15));stomps.append((b,1.3));claps.append((b,1.1));add('kit',b,.3,36,127);add('kit',b,.3,38,122);add('kit',b,.8,49,100*g)
def roll(b,n,v0=40,v1=112):
    for i in range(int(n*8)):add('kit',b+i/8,.1,38,lp(v0,v1,i/(n*8)),.002)
lp=lambda a,c,x:a+(c-a)*x
# ---- hook 0-16: sneaky banjo, boots far away, snare builds
for i,c in enumerate(('Em','Em','D','Em')):
    b=4*i;r,v=CH[c]
    for q in range(4):add('pizz',b+q,.4,r+24+(7 if q%2 else 0),92);add('upright',b+q,.5,r+12+(7 if q%2 else 0) if r<28 else r+(7 if q%2 else 0),84);[add('banjo2',b+q+.5,.3,P(x)+12,60) for x in v[1:3]] if i>0 else None
    add('kit',b+1,.1,76,70);add('kit',b+3,.1,76,74);add('kit',b+3.5,.1,77,66)
mel('whistle',4,A1,58,12);mel('whistle',8,'A4:.5 D5:.5 D5:.5 E5:.5 F#5:1 D5:1',60,12);roll(13,3,22,100);[add('kit',14.5+.5*i,.2,41+2*(i%2),100) for i in range(3)]
# ---- 16-48 the tune, everybody in
hit(16)
for i in range(8):bar(16+4*i,MA[i],CA[i],drums=3 if i in(3,7) else 2)
for b in(31,47):hey(b);hey(b+.5,.9)
# ---- 48-62 fire: fiddle goes mad, trombones underneath, crowd on the back beat. dead stop on the jam at 62
hit(48)
for i in range(4):bar(48+4*i,MB[i] if i<3 else 'B4:.25 D5:.25 F#5:.25 A5:.25 B5:.5 A5:.5',CB[i],lead=('fiddle','banjo2'),drums=3 if i<3 else 2,n=4 if i<3 else 2,ban=0);[add('bone',48+4*i+x,.42,CH[chord(CB[i],0)][0]+24+n,108) for x,n in((0,0),(.75,0),(1.5,3 if CB[i]=='Em' else 4),(2,5),(3,7)) if i<3 or x<2]
for b in(49.5,51.5,53.5,55.5,57.5,59.5):hey(b,.85)
add('kit',62.0,.1,76,80);add('kit',62.75,.1,77,60);add('pizz',63.25,.3,P('B2'),70);add('pizz',63.5,.3,P('D3'),84);add('pizz',63.75,.3,P('D#3'),98)
# ---- 64-78 truck: harmonica takes it, train beat. stop on the crash at 78
hit(64)
for i in range(4):bar(64+4*i,MA[i] if i<3 else 'A5:.5 F#5:.5 D5:.5 F#5:.5',CA[i],lead=('harm','acc2'),drums=3,n=4 if i<3 else 2)
hit(78,'B7',0,1.,.4);add('kit',78.75,.1,76,70);add('kit',79.25,.1,77,60);[add('kit',79.5+.125*i,.1,38,60+14*i) for i in range(4)]
# ---- 80-92 low and cocky, then only a drumroll for the medal
hit(80)
for i in range(2):bar(80+4*i,None,CB[i],lead=(),drums=2);mel('bone',80+4*i,('E4:.75 E4:.25 G4:.5 A4:.5 B4:1 G4:1','D4:.75 D4:.25 F#4:.5 G4:.5 A4:1 F#4:1')[i],112,-12);mel('whistle',80+4*i+2,'r:1 B5:.25 A5:.25 G5:.5',88,12);hey(83.5+4*i,.9)
for q,n in enumerate(('E3','D3','C3','B2')):add('tuba',88+q,.8,P(n)-12,112);add('upright',88+q,.9,P(n)-12,116);add('bone',88+q,.7,P(n),104);subs.append((88+q,.8,P(n)-12,.6));add('kit',88+q,.1,76,76);claps.append((88+q,.35))
roll(92,3.75,34,118);[add('timp',92+.5*i,.4,P('B2')-12,40+9*i) for i in range(8)];hit(95.75,'B7',0,.8,.2)
# ---- 102-116 slam back, a tone higher
K=2;hit(102,'Em',K,1.3);hey(102,1.1)
for i in range(4):bar(102+4*i,MA[4+i] if i<3 else None,CA[4+i],K,lead=('fiddle','acc2','whistle','trumpet'),drums=3,n=4 if i<3 else 2)
mel('fiddle',114,'G5:.5 F#5:.5 E5:.5 D5:.5',104,K);mel('trumpet',114,'G5:.5 F#5:.5 E5:.5 D5:.5',100,K);hey(105.5);hey(109.5,.9);hey(113.5,.9)
# 116-118 sure, buddy: sad trombone
for q,(n,d) in enumerate((('G3',.5),('F#3',.5),('F3',.5),('E3',.5))):add('bone',116+.5*q,d if q<3 else .7,P(n)+K,112);add('tuba',116+.5*q,d,P(n)+K-12,104)
# ---- 118-130 eating, then the band shouts NOPE with the stamps (123 125 128)
hit(118,'Em',K);bar(118,MB[0],'Em',K,lead=('fiddle','acc2'),drums=3)
for b in(122,124):
    for q in(0,.5):add('banjo',b+q,.3,P('E4')+K,96);add('pizz',b+q,.3,P('E3')+K,96)
    hit(b+1,'Em' if b==122 else 'B7',K,.9,.35);hey(b+1,1.)
for q in range(4):add('banjo',126+.5*q,.3,P(('E4','G4','A4','A#4')[q])+K,96+6*q);add('pizz',126+.5*q,.3,P(('E3','G3','A3','A#3')[q])+K,96+6*q)
hit(128,'B7',K,1.3,.6);hey(128,1.3);roll(129,1,60,118)
# ---- 130-146 victory lap and a proper ending
hit(130,'Em',K,1.3)
for i in range(3):bar(130+4*i,(MA[4],MA[5],MA[6])[i],(CA[4],CA[5],CA[6])[i],K,lead=('fiddle','acc2','whistle','trumpet'),drums=3);hey(131.5+4*i,.9);hey(133.5+4*i,.9)
mel('fiddle',142,'G5:.5 F#5:.5 E5:.5 D5:.5',112,K);mel('trumpet',142,'G5:.5 F#5:.5 E5:.5 D5:.5',108,K);mel('whistle',142,'G5:.5 F#5:.5 E5:.5 D5:.5',96,K+12);[hit(142+q,'D',K,.5,.4) for q in(0,1)];hit(144,'Em',K,1.4,1.2);hey(144,1.4);[add(t,144,1.5,P('E5')+K,116) for t in('fiddle','trumpet','harm')]
PG=dict(fiddle=(110,'lead',100,52,34),whistle=(78,'lead',84,74,40),harm=(22,'lead',104,58,30),acc2=(21,'lead',96,70,26),trumpet=(56,'lead',84,60,36),bone=(57,'low',108,60,30),banjo=(105,'pluck',98,30,18),banjo2=(105,'pluck',112,50,22),gtr=(25,'pluck',84,98,18),acc=(21,'pluck',84,92,20),pizz=(45,'low',116,64,34),timp=(47,'low',116,64,40),tuba=(58,'low',112,64,16),upright=(32,'bass',122,64,4))
ST={}
for k,n in T.items():
    if k=='kit':ST.setdefault('kit',[]).append(dict(drum=1,vol=112,rev=26,notes=n))
    else:p,s,v,pan,r=PG[k];ST.setdefault(s,[]).append(dict(prog=p,vol=v,pan=pan,rev=r,notes=n))
json.dump(dict(len=LEN,stems=ST),open(W+'/notes.json','w'));subprocess.run(['node','render.mjs','notes.json','.'],cwd=W,check=True)
from pedalboard import Pedalboard as PB,Compressor,Reverb,HighpassFilter,LowpassFilter,LowShelfFilter,HighShelfFilter,PeakFilter,Distortion,Limiter,Gain
FL=dict(fiddle='violin',acc2='accordion',acc='accordion',harm='harmonica',trumpet='trumpet',bone='trombone',banjo='banjo',banjo2='banjo',gtr='acoustic_guitar_steel',tuba='tuba',upright='acoustic_bass',pizz='pizzicato_strings',whistle='whistle')
CACHE=W+'/fluid';os.makedirs(CACHE,exist_ok=True);FN='C Db D Eb E F Gb G Ab A Bb B'.split();SM={}
def samp(ins,n):
    if (ins,n) in SM:return SM[ins,n]
    f=f'{CACHE}/{ins}_{n}.mp3'
    if not os.path.exists(f):subprocess.run(['curl','-sf','--retry','3','-o',f,f'https://raw.githubusercontent.com/gleitz/midi-js-soundfonts/gh-pages/FluidR3_GM/{ins}-mp3/{FN[n%12]}{n//12-1}.mp3'])
    y=np.zeros(10)
    if os.path.exists(f):
        r=subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout;y=np.frombuffer(r,'f4').copy()
        if len(y)>1000 and abs(y).max()>0:y=y/abs(y).max();y=y[max(0,np.nonzero(abs(y)>.03)[0][0]-40):]
    SM[ins,n]=y;return y
def fluid(stem):
    M=np.zeros((2,int(LEN*SR)))
    for k,ns in T.items():
        if k not in FL or PG[k][1]!=stem:continue
        vol=(PG[k][2]/110)**2;pan=(PG[k][3]-64)/64
        for t,d,n,v in ns:
            y=samp(FL[k],n);a=min(int(.007*SR),len(y));m=min(len(y),int((d+.09)*SR));
            if m<200:continue
            z=y[:m]*(v/112)**1.6*vol;r_=min(m,int(.09*SR));z[-r_:]*=np.linspace(1,0,r_)**1.5;i=int((t+abs(random.gauss(0,.005)))*SR);z=z[:max(0,M.shape[1]-i)];M[0,i:i+len(z)]+=z*(1-max(0,pan));M[1,i:i+len(z)]+=z*(1+min(0,pan))
    return M
N=int(LEN*SR);rd0=lambda n:np.fromfile(f'{W}/{n}.f32','f4').reshape(-1,2)[:N].T.copy();rd=lambda n:(lambda a,b:a/(a.std()+1e-9)*.10+b/(b.std()+1e-9)*.13)(rd0(n),fluid(n)[:,:N]) if n!='kit' else rd0(n);fxb=lambda y,*c:PB(list(c))(y.astype('f4'),SR)
def norm(y,t=-20):r=np.sqrt((y**2).mean()+1e-12);return y*10**(t/20)/r
lead=fxb(rd('lead'),HighpassFilter(180),PeakFilter(3600,-3,.8),PeakFilter(900,2,.7),Compressor(-20,2.5,8,110),Reverb(.30,.5,.15,.9));pl=fxb(rd('pluck'),HighpassFilter(140),PeakFilter(1800,2,.8),Compressor(-22,4,3,70),Reverb(.2,.6,.09,.95));low=fxb(rd('low'),HighpassFilter(38),LowShelfFilter(120,3),Compressor(-20,3,8,120),Distortion(6),Reverb(.25,.6,.08,.95));bs=fxb(rd('bass'),LowShelfFilter(100,4),Compressor(-22,5,8,110),Distortion(8),LowpassFilter(3200));kit=fxb(rd('kit'),LowShelfFilter(90,3),Compressor(-18,4,3,80),Reverb(.3,.5,.12,.9))
# boots, hands and sub
Pth=os.path.dirname(os.path.abspath(__file__))+'/../'
def wav(f):r=subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout;y=np.frombuffer(r,'f4').copy();y/=abs(y).max();return y[max(0,np.nonzero(abs(y)>.08)[0][0]-60):]
def rate(y,k):i=np.arange(0,len(y)-1,k);return np.interp(i,np.arange(len(y)),y)
def put(M,y,t,g,pan=0):
    i=max(0,int(t*SR));y=y[:max(0,N-i)];M[0,i:i+len(y)]+=y*g*(1-max(0,pan));M[1,i:i+len(y)]+=y*g*(1+min(0,pan))
TH=wav(Pth+'agent_gag1/sfx/body_hitting_wood_thud.wav');CP=wav(Pth+'agent_gag1/sfx/finger_snap.wav');st=np.zeros((2,N));cl=np.zeros((2,N));su=np.zeros((2,N));hy=np.zeros((2,N))
for b,g in stomps:
    [put(st,rate(TH,.62+.10*rng.random())[:int(.30*SR)]*np.exp(-np.arange(int(.30*SR))[:len(rate(TH,.72)[:int(.30*SR)])] if False else 1),b*B+abs(rng.normal(0,.008)),g*.40,rng.uniform(-.6,.6)) for _ in range(4)]
    x=np.arange(int(.22*SR))/SR;put(st,np.sin(2*np.pi*np.cumsum(52+70*np.exp(-x*45))/SR)*np.exp(-x*15),b*B,g*1.15)
nz=lambda d,k:rng.normal(0,1,int(d*SR))*np.exp(-np.arange(int(d*SR))/SR*k)
for b,g in claps:
    for _ in range(7):y=fxb(nz(.11,55+20*rng.random())[None],HighpassFilter(700+500*rng.random()),PeakFilter(1200+900*rng.random(),9,1.2))[0];put(cl,y/abs(y).max(),b*B+abs(rng.normal(0,.009)),g*.22,rng.uniform(-.8,.8))
last=0
for b,d,n,g in sorted(subs):
    f=440*2**((n-69)/12);f=f*2 if f<36 else f;m=int(d*B*SR);x=np.arange(m)/SR;y=np.sin(2*np.pi*np.cumsum(f*(1+.35*np.exp(-x*50)))/SR);y=np.tanh(1.5*y)/np.tanh(1.5)*np.minimum(1,x*250)*np.minimum(1,(m-np.arange(m))/(.03*SR))*np.exp(-x*.9);put(su,y,b*B,g)
H=np.load(W+'/heys.npy')
for b,g in heys:
    for j in range(22):y=H[rng.integers(len(H))];y=np.interp(np.arange(0,len(y),22050/SR*(.80+.22*rng.random())),np.arange(len(y)),y);put(hy,y,b*B-.045+abs(rng.normal(0,.016)),g*.15,rng.uniform(-.9,.9))
hy=fxb(hy,HighpassFilter(140),PeakFilter(700,3,.8),Compressor(-18,5,2,80),Distortion(5),Reverb(.35,.4,.22,.9));st=fxb(st,Compressor(-14,3,6,80),LowpassFilter(5200));cl=fxb(cl,Reverb(.3,.5,.18,.9))
G=lambda y,t:norm(y,t)
sc=np.ones(N)                                                     # everything breathes around the boots
for b,g_ in stomps:
    i=int(b*B*SR);m=min(int(.17*SR),N-i)
    if m>0:sc[i:i+m]=np.minimum(sc[i:i+m],1-.62*min(1,g_)*(1-np.arange(m)/m)**1.3)
mix=(G(lead,-21)+G(pl,-26)+G(low,-23.5))*(1-.45*(1-sc))+(G(bs,-16.5)+G(su,-10.6))*sc+G(kit,-26.5)+G(st,-15)+G(cl,-25.5)+G(hy,-24.5)
hk=np.ones(N);a=int(16*B*SR);hk[:a]=1.5;mix*=hk
mix=fxb(mix,LowShelfFilter(70,1.5),HighShelfFilter(7000,-2.5),PeakFilter(3500,-2.5,.7),Compressor(-10,1.6,30,160),Gain(0),Limiter(-1,60))
g=np.ones(N)                                                    # hard stops
for s,e in((78.62,78.72),(95.98,101.93)):
    i,j=int(s*B*SR),int(e*B*SR);k=int(.05*SR);g[i:j]=0;g[i-k:i]=np.linspace(1,0,k)
for s,e in((62.0,63.95),):i=int(s*B*SR);k=int(.03*SR);z=np.ones(N);
mix*=g;sf.write(os.path.dirname(os.path.abspath(__file__))+'/song.wav',mix.T,SR);print('song',mix.shape[1]/SR)
