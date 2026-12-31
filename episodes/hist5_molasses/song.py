"""song.py workdir : the One Problem History theme played by a Boston street band, cut to the molasses flood.
the riff is the channel's; part C is this episode's own : a fat sliding trombone that oozes, for the tank"""
import sys,os;D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D+'/../../kit/music');import theme;from theme import *
theme.PROG['bone']=(57,116,70,18);theme.PROG['piano']=(3,110,60,14)
Cm=['E5:.75 D#5:.25 E5:.5 G5:.5 B4:1 r:.5 B4:.25 D5:.25','E5:.75 D#5:.25 E5:.5 A5:.5 C5:1 r:.5 C5:.25 D5:.25','D#5:.75 E5:.25 F#5:.5 A5:.5 B5:.75 A#5:.25 A5:.5 F#5:.5','G5:.5 F#5:.5 F5:.5 E5:.5 D#5:.5 r:.5 B4:.5 r:.5'];CC=['Em','Am','B7','Em']
class Band(Song):
    def bar(s,b,i,part='A',k=0,lead=(),**kw):
        if part!='C':return Song.bar(s,b,i,part,k,lead,**kw)
        a,c=theme.A,theme.AC;theme.A,theme.AC=Cm,CC
        try:Song.bar(s,b,i,'A',k,lead,**kw)
        finally:theme.A,theme.AC=a,c
s=Band(sys.argv[1],66.4,seed=19)
L1=('fiddle','acc','pizz');L2=('whistle','fiddle','banjo');LOW=('bone','bassoon','clarlow');L3=('acc','clar','banjo');BIG=('fiddle','acc','tpt','bone','glock')
def run(b,n,part,lead,k=0,at=0,**kw):
    for i in range(n):s.bar(b+4*i,at+i,part,k,lead,fill=(i==n-1),**kw)
def heys(*B):[s.hey(b,.9) for b in B]
# hook 0-12 : running feet. fast fiddle pulse over a growing low note, everything holds its breath for "it's syrup"
for q in range(8):
    n=('E4','E4','G4','E4','A#4','A4','G4','F#4')[q];s.add('fiddle',q,.2,P(n),84+3*q);s.add('fiddle',q+.5,.2,P(n),76+3*q);s.add('pizz',q,.2,P(n)-12,90);s.add('upr',q,.4,40 if q<4 else 39 if q<6 else 38,112);s.add('kit',q+.5,.1,70,64);s.add('kit',q,.1,37,60);s.bass.append((q,.9,40 if q<4 else 39 if q<6 else 38,.55))
s.mel('bone',9.3,'E3:.4 D#3:.4 E3:.5',84);s.roll(11.25,.75,40,112)
# 12 : drop. the tank goes up and fills
s.hit(12);run(12,3,'A',L1);s.bar(24,3,'A',0,L1,n=2);s.hit(26,'B7',0,1.1,.3);s.mute+=[(26.6,27.95)];heys(15.5,19.5,23.5)
# 28 : leaks. the oozing trombone
s.hit(28);run(28,4,'C',LOW);s.bar(44,0,'C',0,LOW,n=2);s.hit(46,'B7',0,1.,.3);[s.add('pizz',46.75+.5*i,.2,P(x),88+8*i) for i,x in enumerate(('B4','D#5','F#5'))];heys(31.5,35.5)
s.hit(48);s.bar(48,0,'A',0,L1);heys(50,51)
# 52 : a nice lunch. light band
s.bar(52,0,'B',0,('whistle','pizz'));s.bar(56,1,'B',0,('whistle','pizz','clar'),n=2);s.hit(58,'B7',0,.8,.3);s.mel('whistle',58.5,'B4:.5 D#5:.5 F#5:.5',90)
# 60 : it's not the train. the floor drops out, one low note and a heartbeat
for q in range(4):s.bass.append((60+q,.95,(40,40,39,38)[q],1.));s.kick+=[(60+q,.9),(60+q+.25,.5)];s.add('bone',60+q,.9,(40,40,39,38)[q],80+10*q);s.add('bassoon',60+q,.9,(40,40,39,38)[q],84+8*q)
s.roll(62,2,30,100)
# 64 : pop pop pop
for q,(n,r) in enumerate((('E4',40),('G4',43),('A#4',46),('B4',35))):
    b=64+q;s.kick.append((b,1.2));s.clap.append((b,1.1));s.bass.append((b,.4,r if r<44 else r-12,1.1));[s.add(i,b,.22,P(n)+o,v) for i,o,v in(('brass',0,116),('bone',-12,118),('acc',0,116),('fiddle',12,112))];s.add('kit',b,.3,49 if q==3 else 38,104)
    if q<3:s.mute.append((b+.42,b+.96))
s.roll(67.25,.75,60,122)
# 68 : the wave. everybody, full tilt
s.hit(68,'Em',0,1.5,.8);s.hey(68,1.3);run(68,4,'A',BIG);s.bar(84,0,'B',0,('fiddle','whistle','acc'));heys(71.5,75.5,79.5,83.5)
# 88 : twenty one people. one fiddle, no drums
s.mel('fiddle',88,'E5:1.5 D5:.5 B4:1 G4:.9',84);s.bass+=[(88,1.9,40,.55),(90,1.8,36,.55)];s.add('acc',88,1.9,P('E4'),58);s.add('acc',88,1.9,P('B3'),56);s.add('acc',90,1.8,P('E4'),58);s.add('acc',90,1.8,P('C4'),56)
# 92 : so, company? tiptoe, then nothing
for q,n in enumerate(('E4','G4')):s.add('pizz',92+q,.3,P(n),104);s.add('piano',92+q,.3,P(n)-12,96);s.add('upr',92+q,.4,P(n)-24,116);s.bass.append((92+q,.5,P(n)-24,.8));s.kick.append((92+q,.6))
s.mute+=[(93.95,101.9)]
# 102 : slam
K=2;s.hit(102,'Em',K,1.4);s.hey(102,1.2);run(102,3,'A',BIG,K);s.bar(114,3,'A',K,BIG,n=2);s.hit(116,'B7',K,1.1,.3);s.mute+=[(116.6,117.95)];heys(105.5,109.5,113.5)
s.hit(118,'Em',K,1.3);run(118,2,'C',LOW+('fiddle',),K);run(126,2,'B',L2+('acc',),K);s.bar(134,0,'A',K,L3);heys(119,121.5,129.5,133.5)
# 138 : he looks behind him. strut, then run
s.bar(138,0,'A',K,LOW,n=2);[(s.kick.append((140+q,1.)),s.bass.append((140+q,.5,40+K,1.)),s.add('pizz',140+q,.2,P('E5')+K,104)) for q in(0,1)];s.roll(140.5,1.5,40,124)
s.hit(142,'Em',K,1.5);s.hey(142,1.4);s.bar(142,3,'A',K,BIG+('whistle',),n=2);s.hit(144,'Em',K,1.5,.9);s.hey(144,1.4)
s.render(D+'/song.wav',float(os.environ.get('BASS','1.5')),float(os.environ.get('LEADDB','0')))
