"""song.py workdir : the One Problem History theme by a Paris cafe band, cut to the Mona Lisa heist.
the riff is the channel's; part C is this episode's own : tiptoeing pizzicato and bassoon, for the thief"""
import sys,os;D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D+'/../../kit/music');import theme;from theme import *
theme.PROG.setdefault('bone',(57,116,70,18));theme.PROG.setdefault('piano',(3,110,60,14))
Cm=['E4:.5 r:.25 G4:.25 F#4:.5 r:.5 E4:.25 F#4:.25 G4:.5 A#4:.5 B4:.5','A4:.5 r:.25 C5:.25 B4:.5 r:.5 A4:.25 B4:.25 C5:.5 D#5:.5 E5:.5','F#5:.25 F5:.25 F#5:.5 D#5:.5 r:.5 B4:.25 A#4:.25 B4:.5 A4:.5 F#4:.5','G4:.5 F#4:.5 E4:.5 r:.5 B3:.5 r:.5 E4:.5 r:.5'];CC=['Em','Am','B7','Em']
class Band(Song):
    def bar(s,b,i,part='A',k=0,lead=(),**kw):
        if part!='C':return Song.bar(s,b,i,part,k,lead,**kw)
        a,c=theme.A,theme.AC;theme.A,theme.AC=Cm,CC
        try:Song.bar(s,b,i,'A',k,lead,**kw)
        finally:theme.A,theme.AC=a,c
s=Band(sys.argv[1],66.4,seed=23)
L1=('acc','clar','pizz');L2=('acc','fiddle','banjo');SNK=('pizz','bassoon','clarlow');LT=('clar','pizz');BIG=('acc','fiddle','tpt','bone','glock')
def run(b,n,part,lead,k=0,at=0,**kw):
    for i in range(n):s.bar(b+4*i,at+i,part,k,lead,fill=(i==n-1),**kw)
def heys(*B):[s.hey(b,.9) for b in B]
# hook 0-12 : tiptoe. pizz and bassoon trade steps, a stop while she looks at us
for q,(n,l) in enumerate((('E4',40),('G4',43),('F#4',42),('A#4',46),('B4',47),('A#4',46))):s.add('pizz',q,.25,P(n),100);s.add('pizz',q+.5,.2,P(n)+12,78);s.add('bassoon',q,.35,l,96);s.add('upr',q,.4,l,112);s.add('kit',q+.5,.1,70,60);s.add('kit',q,.1,37,58);s.bass.append((q,.6,l,.5))
s.mel('clarlow',6.1,'B4:.25 A#4:.25 B4:.9',84);s.add('bassoon',8,1.,40,84);s.bass.append((8,1.,40,.5));[s.add('pizz',9+.75*i,.2,P(n),86) for i,n in enumerate(('E4','F#4'))];s.roll(11.25,.75,40,112)
# 12 : drop. Paris
s.hit(12);run(12,3,'A',L1);s.bar(24,3,'A',0,L1,n=3);s.hit(27,'B7',0,.9,.4);heys(15.5,19.5,23.5)
# 28 : the exit. sneaky part, dead stops on every locked door
s.hit(28);s.bar(28,0,'C',0,SNK,n=2);s.hit(30,'B7',0,1.1,.25);s.mute.append((30.6,31.95));s.bar(32,1,'C',0,SNK,n=2);s.hit(34,'B7',0,1.1,.25);s.mute.append((34.6,35.95))
s.bar(36,2,'C',0,SNK,n=2);s.hit(38,'B7',0,1.2,.3);s.mute.append((38.6,39.95));s.bar(40,0,'A',0,L1,n=2);s.hit(42,'Em',0,1.2,.6);s.hey(42,1.);s.bar(42,1,'A',0,L1,n=2)
# 44 : a whole day. lazy cafe music
s.bar(44,0,'B',0,LT);s.bar(48,1,'B',0,LT,n=2);s.hit(50,'B7',0,.8,.3);s.mel('clar',50.5,'B4:.5 D#5:.5 F#5:.5',88);s.bar(52,2,'B',0,LT+('acc',));s.bar(56,3,'B',0,('acc','fiddle'),n=3);s.roll(58.5,1.5,40,118)
# 60 : extra, extra
for q,(n,r) in enumerate((('E4',40),('G4',43),('A#4',46),('B4',35))):
    b=60+q;s.kick.append((b,1.2));s.clap.append((b,1.1));s.bass.append((b,.4,r if r<44 else r-12,1.1));[s.add(i,b,.22,P(n)+o,v) for i,o,v in(('brass',0,114),('bone',-12,116),('acc',0,118),('fiddle',12,112))];s.add('kit',b,.3,49 if q==3 else 38,104)
    if q<3:s.mute.append((b+.42,b+.96))
s.roll(63.25,.75,60,122)
# 64 : the whole of France is looking for her
s.hit(64,'Em',0,1.4,.6);s.hey(64,1.2);run(64,3,'A',BIG);s.bar(76,3,'A',0,BIG,n=2);s.hit(78,'B7',0,1.1,.3);s.mute.append((78.6,79.95));heys(67.5,71.5,75.5)
# 80 : his room. creep, then nothing
for q,(n,l) in enumerate((('E4',40),('F#4',42),('G4',43))):s.add('pizz',80+.75*q,.25,P(n),104);s.add('bassoon',80+.75*q,.3,l,98);s.add('upr',80+.75*q,.4,l,116);s.bass.append((80+.75*q,.5,l,.8));s.kick.append((80+.75*q,.6))
s.mute.append((82.4,89.9))
# 90 : slam
K=2;s.hit(90,'Em',K,1.4);s.hey(90,1.2);run(90,2,'A',BIG,K);s.bar(98,2,'A',K,BIG,n=2);s.hit(100,'B7',K,1.1,.4);s.bar(102,0,'C',K,SNK+('acc',),n=2);s.hit(104,'B7',K,1.1,.3);s.mute.append((104.6,105.95))
s.hit(106,'Em',K,1.2);s.bar(106,0,'A',K,BIG);s.bar(110,0,'B',K,L2);s.bar(114,1,'B',K,L2,n=2);s.hit(116,'B7',K,1.,.3);s.bar(118,2,'B',K,L2,n=2);s.hit(120,'B7',K,1.,.3);s.mute.append((120.6,121.95));heys(93.5,97.5,109.5,113.5)
# 122 : before / after / now
s.bar(122,0,'C',K,SNK);s.hit(126,'Em',K,1.4,.6);s.hey(126,1.3);run(126,2,'A',BIG+('whistle',),K);heys(129.5,130,133.5)
# 134 : the best thing that ever happened to her. held breath, then the answer
s.bar(134,0,'C',K,SNK,n=2);s.hit(136,'B7',K,.9,.3);s.mel('acc',136.5,'F#5:.4 r:.1 A5:.4 r:.1 B5:.4',92);s.hit(138,'Em',K,1.5);s.hey(138,1.4);s.bar(138,3,'A',K,BIG,n=2);s.hit(140,'Em',K,1.2,.4);s.mute.append((140.6,141.9))
s.hit(142,'Em',K,1.4);s.bar(142,3,'A',K,SNK+('acc',),n=2);s.hit(144,'Em',K,1.5,.9);s.hey(144,1.4)
s.render(D+'/song.wav',float(os.environ.get('BASS','1.5')),float(os.environ.get('LEADDB','0')))
