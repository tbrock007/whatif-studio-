"""song.py workdir : the One Problem History theme by a Berlin street band, cut to the night the wall fell.
the riff is the channel's; part C is this episode's own : a pompous little bassoon march for the government"""
import sys,os;D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D+'/../../kit/music');import theme;from theme import *
theme.PROG['bsax']=(67,112,54,16);theme.PROG['piano']=(3,110,60,14);theme.PROG['str']=(44,104,50,18)
Cm=['E4:.5 E4:.25 E4:.25 G4:.5 E4:.5 B4:.5 B4:.5 A4:.5 r:.5','A4:.5 A4:.25 A4:.25 C5:.5 A4:.5 E5:.5 D5:.5 C5:.5 r:.5','B4:.5 B4:.25 B4:.25 D#5:.5 B4:.5 F#5:.5 E5:.5 D#5:.5 r:.5','E5:.5 B4:.5 G4:.5 F#4:.5 E4:.5 r:.5 E4:.5 r:.5'];CC=['Em','Am','B7','Em']
class Band(Song):
    def bar(s,b,i,part='A',k=0,lead=(),**kw):
        if part!='C':return Song.bar(s,b,i,part,k,lead,**kw)
        a,c=theme.A,theme.AC;theme.A,theme.AC=Cm,CC
        try:Song.bar(s,b,i,'A',k,lead,**kw)
        finally:theme.A,theme.AC=a,c
s=Band(sys.argv[1],67.4,seed=43)
L1=('acc','fiddle','banjo');L2=('fiddle','acc','piano');GOV=('bassoon','pizz','piano');BIG=('acc','tpt','fiddle','banjo','whistle')
def run(b,n,part,lead,k=0,at=0,**kw):
    for i in range(n):s.bar(b+4*i,at+i,part,k,lead,fill=(i==n-1),**kw)
def heys(*B):[s.hey(b,.9) for b in B]
def stop(b,g=1.1,k=0,l=1.35):s.hit(b,'B7',k,g,.3);s.mute.append((b+.6,b+.6+l))
# hook 0-12 : one low swell while the wall tips, a bang when it lands, then a guilty little bassoon
s.mel('bone',0,'E3:.9 F3:.9',90);s.bass+=[(0,1,40,.6),(1,1,41,.6)];s.roll(.4,1.9,40,118);s.kick.append((2.55,1.2));s.bass.append((2.55,1.3,28,1.));s.add('kit',2.55,.8,49,110)
for q,(n,l) in enumerate((('E4',40),('G4',43),('F#4',42),('A#4',46),('B4',47),('A#4',46),('A4',45))):b=4.5+q;s.add('bassoon',b,.35,l,96);s.add('pizz',b+.5,.25,P(n),92);s.add('upr',b,.4,l,112);s.add('kit',b+.5,.1,70,58);s.bass.append((b,.5,l,.5))
s.roll(11.25,.75,40,114)
# 12 : drop
s.hit(12);run(12,3,'A',L1);heys(15.5,19.5,23);s.bar(24,0,'C',0,GOV);s.bar(28,1,'C',0,GOV,n=2);stop(30)
s.bar(32,2,'C',0,GOV+('bone',));s.bar(36,3,'C',0,GOV+('bone',),n=2);stop(38,.9)
# 40 : live on tv. it gets quiet for the question
s.bar(40,0,'A',0,L1);s.bar(44,2,'A',0,('clar','pizz'),n=2);stop(46,1.2)
for q in range(8):s.add('pizz',48+q*.5,.2,P(('E4','F4','E4','F4','F#4','G4','G#4','A4')[q]),84+4*q);s.add('upr',48+q*.5,.2,40+q//2,104);s.add('kit',48+q*.5,.1,37,60+4*q);s.bass.append((48+q*.5,.3,40+q//2,.6))
s.roll(50.5,1.5,40,122);s.hit(52,'Em',0,.9,.3);s.mute.append((52.6,53.95));s.hit(54,'B7',0,1.5,.5);s.hey(54,1.2);s.mute.append((54.9,55.95))
s.bar(56,0,'B',0,('clar','acc','piano'))
# 60 : now? now? now? NOW
for q,(n,r) in enumerate((('E4',40),('G4',43),('A#4',46),('B4',35))):
    b=60+q;s.kick.append((b,1.2));s.clap.append((b,1.1));s.bass.append((b,.4,r if r<44 else r-12,1.1));[s.add(i,b,.22,P(n)+o,v) for i,o,v in(('brass',0,116),('bone',-12,116),('acc',0,116),('fiddle',12,110))];s.add('kit',b,.3,49 if q==3 else 38,104)
    if q<3:s.mute.append((b+.42,b+.96))
s.roll(63.25,.75,60,122)
# 64 : the guard's dinner
s.bar(64,0,'B',0,('clar','pizz','piano'));s.bar(68,1,'B',0,('clar','pizz'),n=2);stop(70,1.4)
s.bar(72,0,'C',0,('pizz','bassoon'),n=4,hat=0);s.hit(76,'Em',0,1.4,.6);s.hey(76,1.2);s.bar(76,0,'A',0,BIG);s.bar(80,1,'A',0,BIG);heys(79.5,81,83.5);s.bar(84,3,'A',0,BIG,n=2);stop(86,1.2)
# 88 : no orders. nothing but the room, then one long note as the gate goes up
s.mute.append((87.9,91.9));[s.add('str',92.7,3.0,P(n),v) for n,v in(('E3',54),('B3',56),('E4',60))];s.bass.append((92.7,3.,40,.55));s.roll(94,2,24,124)
# 96 : slam. the party
K=2;s.hit(96,'Em',K,1.5,.8);s.hey(96,1.4);run(96,2,'A',BIG+('bone',),K);heys(97,98,99.5,101,103,103.5)
s.bar(104,2,'A',K,BIG+('bone',));s.bar(108,3,'A',K,BIG,n=2);stop(110,1.1,K);run(112,2,'B',L2+('whistle','tpt'),K);heys(105.5,107,113.5,115,117.5,119)
s.bar(120,0,'A',K,BIG,n=2);[(s.kick.append((122+.5*q,1.)),s.add('kit',122+.5*q,.2,38,112),s.bass.append((122+.5*q,.4,40+K,1.))) for q in range(4)];s.roll(123,1,60,122)
# 124 : the guard. warm, still bouncing
s.bar(124,0,'B',K,('acc','str'));s.bar(128,0,'C',K,GOV,n=2);stop(130,1.,K);s.bar(132,1,'B',K,('acc','str','glock'))
# 136 : it was in his papers
s.bar(136,2,'C',K,GOV,n=2);stop(138,1.2,K);s.hit(140,'Em',K,1.4);s.hey(140,1.2);s.bar(140,0,'A',K,BIG);s.bar(144,3,'A',K,BIG,n=2);s.roll(144.5,1.5,40,124);s.hit(146,'Em',K,1.5,.9);s.hey(146,1.4)
s.render(D+'/song.wav',float(os.environ.get('BASS','1.5')),float(os.environ.get('LEADDB','0')))
