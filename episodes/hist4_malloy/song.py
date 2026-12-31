"""song.py workdir : the One Problem History theme played by a 1930s speakeasy band, cut to Mike Malloy.
the riff is the channel's; part C is this episode's own (a sneaky walk-down for the plotters)"""
import sys,os;D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D+'/../../kit/music');import theme;from theme import *
theme.PROG['bone']=(57,114,70,18);theme.PROG['piano']=(3,112,60,14)
Cm=['E5:.25 r:.25 E5:.25 r:.25 D#5:.5 D5:.5 C#5:.5 C5:.25 r:.25 B4:.5 r:.5','C5:.25 r:.25 C5:.25 r:.25 E5:.5 G5:.5 F#5:.5 E5:.25 r:.25 C5:.5 r:.5','A4:.25 r:.25 C5:.25 r:.25 E5:.5 A5:.5 G#5:.5 G5:.25 r:.25 E5:.5 r:.5','F#5:.25 G5:.25 F#5:.25 F5:.25 E5:.5 D#5:.5 B4:.5 D#5:.5 F#5:.5 B5:.5'];CC=['Em','C','Am','B7']
class Band(Song):
    def bar(s,b,i,part='A',k=0,lead=(),**kw):
        if part!='C':return Song.bar(s,b,i,part,k,lead,**kw)
        a,c=theme.A,theme.AC;theme.A,theme.AC=Cm,CC
        try:Song.bar(s,b,i,'A',k,lead,**kw)
        finally:theme.A,theme.AC=a,c
s=Band(sys.argv[1],72.6,seed=11)
L1=('clar','piano','pizz','tpt');L2=('tpt','piano','clar');LOW=('bone','bassoon','clarlow');L3=('piano','banjo','clar');BIG=('tpt','clar','piano','bone','glock')
def run(b,n,part,lead,k=0,at=0,**kw):
    for i in range(n):s.bar(b+4*i,at+i,part,k,lead,fill=(i==n-1),**kw)
def heys(*B):[s.hey(b,.9) for b in B]
# hook 0-16 : the plotters tiptoe, bar piano and a low clarinet, bass humming under it, no kick yet
for i in range(4):
    b=4*i;r,v=CH[CC[i]]
    if i:s.mel('piano',b,Cm[i-1 if i<3 else 3],80,-12);s.mel('clarlow',b,Cm[i-1 if i<3 else 3],72,-12)
    for q in range(4):s.add('upr',b+q,.6,r+(12 if q%2 else 0),100);s.add('kit',b+q+.5,.1,70,60);[s.add('chunk',b+q+.5,.2,P(x),60) for x in v]
    s.bass.append((b,3.6,r,.45))
s.roll(15.25,.75,40,112)
# 16 : drop. five guys, the plan, the free drinks
s.hit(16);run(16,3,'A',L1);s.bar(28,3,'A',0,L1);s.bar(32,0,'A',0,L1,n=2);s.hit(34,'Em',0,1.,.3);s.hey(34,1.1);s.hey(35,.9);[s.kick.append((q,.9)) for q in(34.5,35,35.5)];s.add('tpt',34.5,.3,P('B5'),112);s.add('tpt',35,.8,P('E6'),114);s.bass+=[(34.5,.5,40,1.),(35,1.,40,1.)];heys(23.5,31.5)
# 36 : poison. part C, trombone down low, then one hit a bottle
s.hit(36);s.bar(36,0,'C',0,LOW)
for q,(n,r) in enumerate((('E4',40),('D#4',39),('D4',38),('B3',35))):
    b=40+q;s.kick.append((b,1.1));s.clap.append((b,1.));s.bass.append((b,.5,r,1.1));s.add('bone',b,.35,P(n)-12,118);s.add('brass',b,.3,P(n),112);s.add('piano',b,.3,P(n)+12,116);s.add('upr',b,.4,r,124);s.kick.append((b+.5,.7));s.bass.append((b+.5,.4,r+12,.8));s.add('kit',b+.5,.1,54,100)
run(44,1,'C',LOW,at=3);s.mute+=[(46.55,47.95)] ;s.hit(46,'B7',0,1.,.3)
s.hit(48);run(48,3,'C',LOW);s.bar(60,3,'C',0,LOW,n=2);s.hit(62,'B7',0,1.,.3);[s.add('piano',62.75+.5*i,.2,P(x),86+8*i) for i,x in enumerate(('B4','D#5','F#5'))];heys(51.5,55.5,59.5)
# 64 : snow. B with muted trumpet, stop for the shiver
s.hit(64);run(64,2,'B',L2);s.bar(72,2,'B',0,L2,n=2);s.hit(74,'B7',0,1.,.25);[s.add('glock',74.5+.25*i,.12,P('B5')+(i%2),92) for i in range(5)];s.quiet+=[]
# 76 : taxi. back to the riff, faster feel, dead stop on the hit
s.hit(76);run(76,2,'A',L3);s.bar(84,2,'A',0,L3,n=2);[s.add('kit',84+.25*i,.1,38,60+6*i) for i in range(8)];heys(80,82,83.5);s.hit(86,'Em',0,1.3,.5);s.hey(86,1.2);s.mute+=[(86.75,87.95)]
s.hit(88,'B7');s.bar(88,3,'C',0,LOW);s.hit(92);s.bar(92,0,'B',0,BIG);heys(93.5,95.5)
for q,n in enumerate(('E4','D4')):s.add('bone',96+q,.5,P(n)-12,100);s.add('piano',96+q,.4,P(n),96);s.add('upr',96+q,.5,P(n)-24,116);s.bass.append((96+q,.5,P(n)-24,.8));s.kick.append((96+q,.6))
s.mute+=[(97.95,105.9)]
# 106 : slam
K=2;s.hit(106,'Em',K,1.3);s.hey(106,1.2);run(106,2,'A',BIG,K);heys(109.5,113.5)
# 114 : he dies. half a breath, clarinet alone over the bass
s.mel('clar',114,'B4:1 G4:.5 F#4:.5 E4:1.6',96,K);s.bass+=[(114,1.8,40+K,.8),(116,1.6,33+K,.8)];s.add('upr',114,1.5,40+K,110);s.add('upr',116,1.5,33+K,110);s.kick+=[(114,.7),(116,.7)];s.roll(117.25,.75,40,116)
s.hit(118,'Em',K,1.2);run(118,2,'A',L3+('tpt',),K,at=0);s.bar(126,2,'A',K,L3,n=2);s.hit(128,'B7',K,1.1,.3);s.mute+=[(128.6,129.95)]
for i,x in enumerate(('B4','A#4','A4','G#4')):s.add('bone',130+.5*i,.4,P(x)+K-12,112);s.add('bassoon',130+.5*i,.4,P(x)+K-24,104);s.kick.append((130+.5*i,.5))
s.hit(132,'Em',K,1.2);run(132,3,'B',BIG,K);heys(135.5,139.5,143.5)
# 144 : eight crosses, then the switch
s.hit(144,'Em',K,1.2);s.bar(144,0,'A',K,BIG);s.bar(148,1,'A',K,LOW,n=2);s.roll(149,1,60,120);s.hit(150,'B7',K,1.4,1.6);s.hey(150,1.3);[s.kick.append((150+.5*i,1.)) for i in range(4)];s.bass+=[(151,.9,35+K,1.1)]
s.hit(152,'Em',K,1.3);s.bar(152,0,'A',K,BIG+('whistle',));s.bar(156,3,'A',K,BIG+('whistle',),n=2);heys(153.5,155.5);s.hit(158,'Em',K,1.4,.8);s.hey(158,1.4)
s.render(D+'/song.wav',float(os.environ.get('BASS','1.5')),float(os.environ.get('LEADDB','0')))
