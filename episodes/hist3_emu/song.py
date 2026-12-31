"""song.py workdir : the One Problem History theme played by an outback band, cut to the Emu War"""
import sys,os;D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D+'/../../kit/music');from theme import *
s=Song(sys.argv[1],66.6);V=1
# hook 0-16: the riff tiptoes in on pizzicato and bassoon, no kick yet
for i in range(4):
    b=4*i;c=['Em','Am','Em','B7'][i];r,v=CH[c]
    if i:s.mel('pizz',b,A[i-1 if i<3 else 2],84,-12);s.mel('bassoon',b,A[i-1 if i<3 else 2],70,-24)
    for q in range(4):s.add('tuba',b+q,.35,(r if r>=35 else r+12)+(7 if q%2 else 0),76);s.add('kit',b+q+.5,.1,70,64);[s.add('chunk',b+q+.5,.2,P(x),62) for x in v]
s.roll(15.25,.75,40,112)
L1=('acc','clar','pizz','glock');L2=('fiddle','acc','whistle');L3=('harm','banjo','acc');LOW=('bassoon','bone','clarlow');BIG=('acc','clar','tpt','fiddle','glock')
def run(b,n,part,lead,k=0,at=0,**kw):
    for i in range(n):s.bar(b+4*i,at+i,part,k,lead,fill=(i==n-1),**kw)
s.hit(16);run(16,8,'A',L1);[s.hey(b,.9) for b in(31.5,46.5,47.5)]
s.hit(48);run(48,3,'B',L2);s.bar(60,3,'B',0,L2,n=2);[s.hey(b,.8) for b in(50.5,54.5,58.5)]
s.add('pizz',62.75,.2,P('B2'),74);s.add('pizz',63.25,.2,P('B2'),84);s.add('pizz',63.5,.2,P('D#3'),94);s.add('pizz',63.75,.2,P('F#3'),104)
s.hit(64);run(64,3,'A',L3);s.bar(76,3,'A',0,L3,n=2);s.hit(78,'B7',0,1.,.3);[s.add('pizz',78.75+.5*i,.2,P(x),78+8*i) for i,x in enumerate(('B2','D#3','F#3'))]
s.hit(80);run(80,2,'A',LOW);[s.hey(b,.85) for b in(83.5,87.5)]
for q,n in enumerate(('E3','D3','C3','B2')):s.add('bassoon',88+q,.5,P(n),104);s.add('tuba',88+q,.5,P(n)-0,104);s.add('pizz',88+q,.3,P(n)+12,104);s.kick.append((88+q,.8));s.add('kit',88+q+.5,.1,54,90)
s.roll(92,3.7,30,116);s.hit(95.7,'B7',0,.7,.2);s.mute+=[(95.98,101.9)]
K=2;s.hit(102,'Em',K,1.2);s.hey(102,1.1);run(102,3,'A',BIG,K);s.bar(114,3,'A',K,BIG,n=2);[s.hey(b,.85) for b in(105.5,109.5,113.5)]
for q,(n,d) in enumerate((('G3',.42),('F#3',.42),('F3',.42),('E3',.75))):s.add('bone',116+.5*q,d,P(n)+K,116);s.add('bassoon',116+.5*q,d,P(n)+K-12,104)
s.hit(118,'Em',K);s.bar(118,0,'A',K,L1)
for b,c in((122,'Em'),(124,'B7')):
    for q in(0,.5):s.add('pizz',b+q,.2,P('E3')+K,104);s.add('chunk',b+q,.2,P('E4')+K,96);s.kick.append((b+q,.6))
    s.hit(b+1,c,K,1.,.3);s.hey(b+1,1.)
for q in range(4):s.add('pizz',126+.5*q,.2,P(('E3','G3','A3','A#3')[q])+K,98+6*q);s.add('bassoon',126+.5*q,.2,P(('E3','G3','A3','A#3')[q])+K-12,96+6*q);s.kick.append((126+.5*q,.6))
s.hit(128,'B7',K,1.3,.4);s.hey(128,1.3);s.roll(129,1,60,118)
s.hit(130,'Em',K,1.2);run(130,3,'B',BIG,K);[s.hey(b,.85) for b in(133.5,137.5,141.5)]
s.mel('acc',142,'E5:.5 G5:.5 A5:.5 A#5:.5',112,K);s.mel('clar',142,'E5:.5 G5:.5 A5:.5 A#5:.5',108,K);s.mel('tpt',142,'E5:.5 G5:.5 A5:.5 A#5:.5',108,K);[s.kick.append((142+.5*q,.9)) for q in range(4)];s.hit(144,'Em',K,1.3,.6);s.hey(144,1.3)
s.render(D+'/song.wav',float(os.environ.get('BASS','0')),float(os.environ.get('LEADDB','0')))
