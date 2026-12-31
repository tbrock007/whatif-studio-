"""song.py workdir : the channel hook (kit/music/jig.py) over the real backing band, in Berlin clothes, cut to the night the wall fell"""
import sys,os;D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D+'/../../kit/music');import theme;from jig import *
theme.PROG['bsax']=(67,112,54,16);theme.PROG['piano']=(3,110,60,14);theme.PROG['str']=(44,104,50,18)
s=Band(sys.argv[1],67.4,seed=43)
L1=('acc','fiddle');GOV=('bassoon','pizz');BIG=('acc','tpt','fiddle');TOP=('fiddle','whistle','tpt')
def heys(*B):[s.hey(b,.9) for b in B]
p=s.phrase
def stop(b,g=1.1,k=0,l=1.35):s.hit(b,'B7',k,g,.3);s.mute.append((b+.6,b+.6+l))
# hook 0-12 : one low swell while the wall tips, a bang when it lands, then a guilty little bassoon
s.mel('bone',0,'E3:.9 F3:.9',90);s.bass+=[(0,1,40,.6),(1,1,41,.6)];s.roll(.4,1.9,40,118);s.kick.append((2.55,1.2));s.bass.append((2.55,1.3,28,1.));s.add('kit',2.55,.8,49,110)
for q,(n,l) in enumerate((('E4',40),('G4',43),('F#4',42),('A#4',46),('B4',47),('A#4',46),('A4',45))):b=4.5+q;s.add('bassoon',b,.35,l,96);s.add('pizz',b+.5,.25,P(n),92);s.add('upr',b,.4,l,112);s.add('kit',b+.5,.1,70,58);s.bass.append((b,.5,l,.5))
s.roll(11.25,.75,40,114)
# 12 : drop. the hook twice so it sticks
s.hit(12);p(12,0,'hook',L1,src=100);p(16,1,'hook',L1,src=104);p(20,3,'hook',L1,src=108,double='bone',fill=1)
# the government tiptoes
p(24,0,'sneak',GOV,src=4,g=.85,claps=.6);p(28,1,'sneak',GOV,2,src=8,g=.85,claps=.6);stop(30)
p(32,2,'sneak',GOV+('bone',),src=12,g=.9);p(36,3,'sneak',GOV+('bone',),2,src=16,g=.9);stop(38,.9)
# 40 : live on tv. it gets quiet for the question
p(40,0,'hook',L1,src=116);p(44,2,'hook',('clar','pizz'),2,src=120);stop(46,1.2)
for q in range(8):s.add('pizz',48+q*.5,.2,P(('E4','F4','E4','F4','F#4','G4','G#4','A4')[q]),84+4*q);s.add('upr',48+q*.5,.2,40+q//2,104);s.add('kit',48+q*.5,.1,37,60+4*q);s.bass.append((48+q*.5,.3,40+q//2,.6))
s.roll(50.5,1.5,40,122);s.hit(52,'Em',0,.9,.3);s.mute.append((52.6,53.95));s.hit(54,'B7',0,1.5,.5);s.hey(54,1.2);s.mute.append((54.9,55.95))
p(56,3,'hook',('clar','acc'),src=124)
# 60 : now? now? now? NOW
for q,(n,r) in enumerate((('E4',40),('G4',43),('A#4',46),('B4',35))):
    b=60+q;s.kick.append((b,1.2));s.clap.append((b,1.1));s.bass.append((b,.4,r if r<44 else r-12,1.1));[s.add(i,b,.22,P(n)+o,v) for i,o,v in(('brass',0,116),('bone',-12,116),('acc',0,116),('fiddle',12,110))];s.add('kit',b,.3,49 if q==3 else 38,104)
    if q<3:s.mute.append((b+.42,b+.96))
s.roll(63.25,.75,60,122)
# 64 : the guard's dinner
p(64,0,'lift',('clar','pizz'),src=100,g=.9);p(68,1,'lift',('clar','pizz'),2,src=104,g=.9);stop(70,1.4)
p(72,0,'sneak',('pizz','bassoon'),src=4,g=.85,claps=.6);s.hit(76,'Em',0,1.4,.6);p(76,0,'hook',BIG,src=108,double='bone');p(80,1,'hook',BIG,src=112,double='bone');p(84,3,'hook',BIG,2,src=116);stop(86,1.2)
# 88 : no orders. nothing but the room, then one long note as the gate goes up
s.mute.append((87.9,91.9));[s.add('str',92.7,3.0,P(n),v) for n,v in(('E3',54),('B3',56),('E4',60))];s.bass.append((92.7,3.,40,.55));s.roll(94,2,24,124)
# 96 : slam. the party. everything up two notches
K=2;s.hit(96,'Em',K,1.5,.8);s.hey(96,1.4)
for i,b in enumerate((96,100,104)):p(b,i,'lift',TOP,k=K,src=100+4*i,double='bone')
p(108,3,'lift',TOP,2,k=K,src=112);stop(110,1.1,K);p(112,0,'hook',BIG,k=K,src=116,double='bone');p(116,3,'hook',BIG,k=K,src=120,double='bone',fill=1);heys(97.5,105.5)
p(120,0,'lift',TOP,2,k=K,src=124);[(s.kick.append((122+.5*q,1.)),s.add('kit',122+.5*q,.2,38,112),s.bass.append((122+.5*q,.4,40+K,1.))) for q in range(4)];s.roll(123,1,60,122)
# 124 : the guard. warm, still bouncing
p(124,0,'hook',('acc','str'),k=K,src=100,g=.9);p(128,0,'sneak',GOV,2,k=K,src=4,g=.85);stop(130,1.,K);p(132,3,'hook',('acc','str','glock'),k=K,src=104,g=.9)
# 136 : it was in his papers
p(136,2,'sneak',GOV,2,k=K,src=8,g=.85);stop(138,1.2,K);s.hit(140,'Em',K,1.4);p(140,0,'hook',BIG+('whistle',),k=K,src=108,double='bone');p(144,3,'hook',BIG,2,k=K,src=112);s.roll(144.5,1.5,40,124);s.hit(146,'Em',K,1.5,.9);s.hey(146,1.4)
s.finish(D+'/song.wav',float(os.environ.get('TUNE','1')),float(os.environ.get('BAND','1')))
