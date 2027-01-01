"""jig.py : the channel hook, version 2. built from what the songs Brock loves have in common and what groove studies found:
 1 one short riff that climbs then falls, repeated, with one odd note (Bb) and one big jump
 2 medium syncopation: the riff lands 3+3+2 against a steady beat
 3 HOLES. nothing plays on the last beat of the riff, so a shout or a stomp answers it
 4 loud backbeat, bass that bounces instead of droning
 5 swing on the in-between notes
everything is one bar at a time, so an episode can restack it, stop it and change the band"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import theme;from theme import *
# (sixteenth, note, length in sixteenths)
R=lambda s:[(int(a),n,float(l)) for a,n,l in(x.split(':') for x in s.split())]
HOOK=[R('0:E5:2 3:G5:2 6:A5:1.5 8:A#5:1.5 10:B5:2'),R('0:E5:2 3:G5:2 6:A5:1.5 8:G5:1.5 10:E5:2'),R('0:E5:2 3:G5:2 6:A5:1.5 8:A#5:1.5 10:B5:2'),R('0:B5:1 2:B5:1 3:D6:3 6:B5:1.5 8:A5:1.5 10:G5:1.5 12:E5:2')]
LIFT=[R('0:E5:1.5 2:E6:3 6:D6:1.5 8:B5:1.5 10:D6:2'),R('0:A5:1 2:A5:1 3:B5:2 6:A5:1.5 8:G5:1.5 10:E5:2'),R('0:E5:1.5 2:E6:3 6:D6:1.5 8:B5:1.5 10:D6:1 11:E6:2'),R('0:D6:2 3:B5:2 6:A#5:1.5 8:A5:1.5 10:G5:1.5 12:E5:2')]
SNEAK=[R('0:E4:1 3:G4:1 6:A4:1 8:A#4:1 10:B4:1'),R('0:E4:1 3:G4:1 6:A4:1 8:G4:1 10:E4:1'),R('0:E4:1 3:G4:1 6:A4:1 8:A#4:1 10:B4:1'),R('0:B4:1 3:A#4:1 6:A4:1 8:G4:1 10:F#4:1 12:E4:1')]
CHD=dict(hook=('Em','Em','Am','B7'),lift=('Em','Am','Em','B7'),sneak=('Em','Em','Am','B7'));TUNE=dict(hook=HOOK,lift=LIFT,sneak=SNEAK)
BASS=((0,0,2.6,1.),(3,0,1.4,.9),(6,12,1.2,.85),(10,0,1.6,.72),(14,7,1.4,.85))     # sixteenth, semitones above the root, length, level
OCT=dict(glock=12,bassoon=-24,bone=-24,clarlow=-12,brass=-12,whistle=12,pizz=-12,marimba=-12,bsax=-12,harm=0)
class Jig(Song):
    swing=.075
    def at(s,b,i):return b+i/4+(s.swing if i%2 else 0)
    def bar(s,b,i,part='hook',k=0,lead=('acc','fiddle'),ans=1,n=16,drums=1,chop=1,bass=1,double=0,fill=0):
        m=TUNE[part][i%4];r,v=CH[CHD[part][i%4]]
        for l in lead:
            for a,nn,d in m:
                if a<n:s.add(l,s.at(b,a),d/4*.86,P(nn)+OCT.get(l,0)+k,114+(8 if a in(0,3,10) else 0));
        if double:[s.add(double,s.at(b,a),d/4*.8,P(nn)-12+k,108) for a,nn,d in m if a<n]
        if bass:
            for a,o,d,g in BASS:
                if a<n:s.bass.append((s.at(b,a),d/4,r+o+k,g*bass));s.add('upr',s.at(b,a),d/4,r+o+k,124);s.add('tuba',s.at(b,a),d/4*.8,(r if r>=35 else r+12)+(o if o<12 else 0)+k,100 if a in(0,6,10) else 78)
        if drums:
            for a,g in((0,1.25),(4,1.),(8,1.15),(12,1.)):
                if a<n:s.kick.append((s.at(b,a),g*drums))
            for a in(4,12):
                if a<n:s.clap.append((b+a/4,1.45*drums));s.add('kit',b+a/4,.2,38,int(112*drums))
            for a,g in((2,96),(3,46),(6,104),(7,50),(10,84),(14,100),(15,56)):
                if a<n:s.add('kit',s.at(b,a),.1,70,int(g*drums));(a in(2,6,14)) and s.add('kit',s.at(b,a),.1,69,int(g*.9*drums))
        if chop:
            for a,g in((2,86),(6,112),(14,104)):
                if a<n:[(s.add('stab',s.at(b,a),.20,P(x)+k,g),s.add('chunk',s.at(b,a),.18,P(x)+k,g-6)) for x in v]
        if ans and n>12:                                           # the answer in the hole: a shout one time, horns the next
            if i%2==0:s.hey(b+3,1.15*ans);s.hey(b+3.5,.8*ans)
            else:[s.add('brass',b+q,.22,P(x)+k,116) for q in(3,3.5) for x in v[:2]]
        if fill:[s.add('kit',b+3+j/4,.1,x,100+6*j) for j,x in enumerate((38,45,43,41))]
    def run(s,b,n,part='hook',lead=('acc','fiddle'),k=0,at=0,**kw):
        for i in range(n):s.bar(b+4*i,at+i,part,k,lead,fill=(i==n-1),**kw)
    def stop(s,b,g=1.2,k=0,hold=1.35,c='B7'):s.hit(b,c,k,g,.3);s.mute.append((b+.6,b+.6+hold))
# ---- the real backing band. one paid take, reused for every episode. episodes/theme2/bed.mp3 : 135.10 bpm, first beat at .066 s
BASS=((0,0,2.4,1.),(3,0,2.2,.95),(6,12,1.4,.85),(8,0,2.4,1.),(11,0,2.2,.95),(14,7,1.5,.85))      # same 3+3+2 as the band
BED=os.path.dirname(os.path.abspath(__file__))+'/../../episodes/theme2/bed.mp3';BP,BB=.066,60/135.10
class Band(Jig):
    """a song = the real band under our hook. bed() lays the band, bar(drums=0) plays the tune, stop() cuts everything"""
    def __init__(s,*a,**k):super().__init__(*a,**k);s.beds=[]
    def bed(s,b,n,src=100,g=1.,lo=1.,k=0):s.beds.append((b,n,src,g,lo,k))          # src: 4-28 drums only, 100-150 with the chord chops
    def groove(s,b,n,part='hook',lead=('acc','fiddle'),k=0,at=0,src=100,g=1.,lo=1.,**kw):
        """n bars of band and tune together"""
        kw.setdefault('drums',0);cl=kw.pop('claps',1);s.run(b,n,part,lead,k,at,**kw)
        for q in range(n*4):                                       # our own stomp clap on two and four; the band has none
            if q%2 and cl:s.clap.append((b+q,1.3*cl));s.add('kit',b+q,.2,38,int(100*cl));s.add('kit',b+q,.2,39,int(96*cl))
        for i in range(0,n,2):s.bed(b+4*i,min(8,4*(n-i)),src+(8*((i//2)%5) if src>=96 else 8*((i//2)%3)),g,lo,k)
    def phrase(s,b,i,part='hook',lead=('acc','fiddle'),beats=4,k=0,src=100,g=1.,lo=1.,claps=1,ans=1,**kw):
        """one bar (or the first beats of one) of band and tune"""
        s.bar(b,i,part,k,lead,n=beats*4,drums=0,ans=ans,**kw);s.bed(b,beats,src,g,lo,k)
        for q in range(beats):
            if q%2 and claps:s.clap.append((b+q,1.3*claps));s.add('kit',b+q,.2,38,int(100*claps));s.add('kit',b+q,.2,39,int(96*claps))
    def finish(s,out,tune=1.,band=1.,bass_db=1.,air=0.,drive=3.5):
        s.render(out,bass_db,0.);y,_=sf.read(out);N=len(y);X=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',BED,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,'f4').reshape(-1,2).astype(float);z=np.zeros((N,2));f=int(.006*SR)
        from pedalboard import PitchShift
        V={}                                                       # the band moves key with the tune
        for k in {q[5] for q in s.beds}:x=PB([PitchShift(k)])(X.T.astype('f4'),SR).T.astype(float) if k else X;V[k]=(x,PB([LowpassFilter(170),LowpassFilter(170)])(x.T.astype('f4'),SR).T)
        for b,n,c,g,lo,k in s.beds:
            X,L=V[k]
            m=int(n*s.B*SR);i=int(b*s.B*SR);src=(BP+c*BB)*SR+np.arange(-f,m)*BB/s.B;src=np.clip(src,0,len(X)-2);q=src.astype(int);w=(src-q)[:,None];v=X[q]*(1-w)+X[q+1]*w;v=(v+(lo-1)*L[q])*g;v[:f]*=np.linspace(0,1,f)[:,None];v[-f:]*=np.linspace(1,0,f)[:,None];a=max(0,i-f);v=v[a-(i-f):][:max(0,N-a)];z[a:a+len(v)]+=v
        G=np.ones(N)
        for a,b in s.mute:i,j=int(a*s.B*SR),int(b*s.B*SR);k=int(.035*SR);G[i:j]=0;G[max(0,i-k):i]=np.linspace(1,0,k)[-min(k,i):] if i else 1
        rms=lambda q:np.sqrt((q[np.abs(q).sum(1)>1e-4]**2).mean()+1e-12);y=y/rms(y)*.125*tune;z=z/rms(z)*.150*band if len(s.beds) else z
        # the band breathes under the tune
        e=np.abs(y).mean(1);e=np.convolve(e,np.ones(2400)/2400,'same');z*=(1-.18*np.clip(e/(e.max()+1e-9)*2,0,1))[:,None]
        if air:                                                    # air : the band ducks out before every half beat, so the next hit has room
            x=(np.arange(N)/SR/s.B*2)%1;gp=1-air*np.clip((x-.42)/.30,0,1)*np.clip((1-x)/.05,0,1);z*=gp[:,None];y*=(1-.55*air*np.clip((x-.5)/.3,0,1)*np.clip((1-x)/.05,0,1))[:,None]
        o=PB([PeakFilter(65,2.0,.9),PeakFilter(2600,1.2,.7),HighShelfFilter(7500,-1.5),Compressor(-12,2.4,10,100),Gain(drive),Limiter(-1,60)])((y+z).T.astype('f4'),SR).T;sf.write(out,o*G[:,None],SR);return out
