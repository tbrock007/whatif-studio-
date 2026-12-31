"""song.py workdir : the One Problem History theme by a 90s burger joint band, cut to the sticker scam.
the riff is the channel's; part C is this episode's own : a sneaky surf guitar and clarinet, for the man in the men's room"""
import sys,os;D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D+'/../../kit/music');import theme;from theme import *
theme.PROG['surf']=(27,108,40,14);theme.PROG['bsax']=(67,112,54,16);theme.PROG['piano']=(3,110,60,14);theme.PROG['organ']=(18,84,60,18)
Cm=['E4:.25 r:.25 E4:.25 F#4:.25 G4:.5 F#4:.5 E4:.5 r:.5 B3:.5 r:.5','A4:.25 r:.25 A4:.25 B4:.25 C5:.5 B4:.5 A4:.5 r:.5 E4:.5 r:.5','B4:.25 r:.25 B4:.25 C5:.25 D#5:.5 C5:.5 B4:.5 A4:.5 F#4:.5 D#4:.5','E4:.5 G4:.25 F#4:.25 E4:.5 r:.5 A#4:.5 B4:.5 E4:.5 r:.5'];CC=['Em','Am','B7','Em']
class Band(Song):
    def bar(s,b,i,part='A',k=0,lead=(),**kw):
        if part!='C':return Song.bar(s,b,i,part,k,lead,**kw)
        a,c=theme.A,theme.AC;theme.A,theme.AC=Cm,CC
        try:Song.bar(s,b,i,'A',k,lead,**kw)
        finally:theme.A,theme.AC=a,c
s=Band(sys.argv[1],67.4,seed=31)
L1=('bsax','organ','surf');L2=('clar','surf','piano');SNK=('surf','clarlow','pizz');BIG=('bsax','brass','organ','surf','glock')
def run(b,n,part,lead,k=0,at=0,**kw):
    for i in range(n):s.bar(b+4*i,at+i,part,k,lead,fill=(i==n-1),**kw)
def heys(*B):[s.hey(b,.9) for b in B]
def stop(b,g=1.1,k=0):s.hit(b,'B7',k,g,.3);s.mute.append((b+.6,b+1.95))
# hook 0-12 : a sad little organ, then the bathroom tiptoe
for q,n in enumerate(('E4','G4','B4','A#4')):s.add('organ',q,.8,P(n),84);s.add('pizz',q,.25,P(n),92);s.add('upr',q,.4,(40,43,47,46)[q],112);s.bass.append((q,.7,(40,43,47,46)[q],.5));s.add('kit',q+.5,.1,70,58)
for q,(n,l) in enumerate((('E4',40),('F#4',42),('G4',43),('A#4',46))):s.add('surf',4+q,.3,P(n),92);s.add('clarlow',4+q+.5,.25,P(n),80);s.add('upr',4+q,.4,l,112);s.add('kit',4+q,.1,37,58);s.bass.append((4+q,.5,l,.5))
s.add('glock',9.2,.8,P('E6'),76);s.add('glock',9.2,.8,P('B5'),70);s.bass.append((8,1.6,40,.5));s.roll(11.,1.,40,114)
# 12 : drop. everybody plays
s.hit(12);run(12,3,'A',L1);s.bar(24,3,'A',0,L1,n=2);stop(26);heys(15.5,18,19.5,23.5)
s.bar(28,0,'B',0,L2,n=2);s.hit(30,'Em',0,1.1,.3);s.mute.append((30.6,31.95));s.bar(32,1,'A',0,L1)
# 36 : well. almost everywhere
s.hit(36,'B7',0,.9,.3);s.mute.append((36.6,37.95));s.bar(38,1,'C',0,SNK,n=2);s.bar(40,0,'C',0,SNK,n=2);s.hit(42,'B7',0,1.2,.4);s.roll(43,1,40,110)
s.bar(44,1,'C',0,SNK);s.bar(48,2,'C',0,SNK,n=2);stop(50,1.)
s.bar(52,0,'B',0,('organ','glock'));s.bar(56,3,'C',0,SNK+('bsax',),n=2);stop(58,1.2)
# 60 : winner winner winner
for q,(n,r) in enumerate((('E4',40),('G4',43),('A#4',46),('B4',35))):
    b=60+q;s.kick.append((b,1.2));s.clap.append((b,1.1));s.bass.append((b,.4,r if r<44 else r-12,1.1));[s.add(i,b,.22,P(n)+o,v) for i,o,v in(('brass',0,116),('bsax',-12,116),('organ',0,112),('glock',24,104))];s.add('kit',b,.3,49 if q==3 else 38,104)
    if q<3:s.mute.append((b+.42,b+.96))
s.roll(63.25,.75,60,122)
# 64 : the money years
s.hit(64,'Em',0,1.4,.6);s.hey(64,1.2);run(64,3,'A',BIG);heys(67.5,69,71.5,73,75.5);s.bar(76,3,'A',0,BIG,n=2);stop(78,1.2)
# 80 : smile for the camera, then nothing
s.bar(80,0,'B',0,('organ','clar'),n=2);s.hit(82,'Em',0,.9,.4);s.mute.append((82.9,91.9))
# 92 : slam. the beach goes full surf
K=2;s.hit(92,'Em',K,1.4);s.hey(92,1.2);run(92,2,'A',BIG,K);s.bar(100,2,'A',K,BIG,n=2);stop(102,1.2,K)
s.hit(104,'Em',K,1.4);s.hey(104,1.3)
for i in range(16):s.add('surf',104+.25*i,.2,P(('E5','E5','G5','E5','A#5','B5','A5','G5','E5','E5','G5','A5','B5','A#5','B5','D6')[i])+K,104)
s.bar(104,0,'A',K,('bsax','brass'));heys(95.5,97,99.5,106,107.5)
s.bar(108,3,'A',K,BIG,n=2);stop(110,1.1,K);run(112,2,'B',L2+('bsax',),K);s.bar(120,0,'C',K,SNK,n=2);stop(122,1.1,K);heys(113.5,117,119.5)
# 124 : so why didn't you hear about it. the band steps back; one low organ under the date
s.bar(124,0,'C',K,('pizz','clarlow'),n=3,hat=0);s.mute.append((127.4,127.98))
[s.add('organ',128,3.4,P(n),50) for n in('E3','B3','G3')];s.bass+=[(128,1.8,40,.5),(130,1.7,36,.5)]
# 132 : they kept it
s.hit(132,'Em',K,1.3,.6);s.hey(132,1.2);run(132,2,'A',BIG+('whistle',),K);heys(135.5,137,139.5)
s.hit(140,'B7',K,1.2,.4);s.mute.append((140.7,141.95));s.bar(142,3,'A',K,SNK,n=2);s.hit(144,'Em',K,1.4);s.hey(144,1.3);s.bar(144,3,'A',K,BIG,n=2);s.hit(146,'Em',K,1.5,.9);s.hey(146,1.4)
s.render(D+'/song.wav',float(os.environ.get('BASS','1.5')),float(os.environ.get('LEADDB','0')))
