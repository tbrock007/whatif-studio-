"""score.py out.wav : our own score for Franz and Charlie, on the clock of the trending sound. D minor, original tune"""
import sys,os;D=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[D,D+'/../../kit/music'];import plan
from cinema import *
c=Cinema(plan.END+.05,1.04);CH=dict(Dm=('D2',('D3','A3','D4','F4')),Bb=('A#1',('D3','A#3','D4','F4')),F=('F2',('C3','A3','C4','F4')),C=('C2',('C3','G3','C4','E4')),Gm=('G1',('D3','G3','A#3','D4')),A=('A1',('C#3','A3','C#4','E4')))
def ost(b,n,ch,v0,v1,sub=2,hi=0):
    """the nervous strings : root, fifth, octave, third, always moving"""
    r,v=CH[ch];t=[P(x) for x in v];pat=(t[1],t[2],t[3],t[2],t[1],t[3],t[2],t[3]) if sub==2 else (t[1],t[2],t[3],t[2],t[1],t[2],t[3]+(2 if ch in('Dm','Gm') else 0),t[2])
    for i in range(int(n*sub)):
        v_=v0+(v1-v0)*i/(n*sub);a=14 if i%sub==0 else 0;c.add('spic',b+i/sub,.8/sub,pat[i%8],v_+a);c.add('cello',b+i/sub,.7/sub,pat[i%8]-12,v_+a-4)
        if hi:c.add('spic2',b+i/sub,.7/sub,pat[i%8]+12,v_-12+a)
def pad(b,d,ch,k,v):r,x=CH[ch];c.add(k,b,d*.98,[P(q)+(12 if k in('vln','trem') else 0) for q in x],v)
def low(b,d,ch,v):c.add('bass',b,d*.96,P(CH[ch][0]),v)
# hook and mission 0 to 30 : a heartbeat that gets worse
c.add('piano',-1.55,3,[P('D2'),P('D3')],112);c.drum(-1.55,.7,50,.5);c.riser(0,4,.5)
c.huge(0,.55);c.drum(2,.8);c.huge(4,.5)
for i,(b,ch) in enumerate(((4,'Dm'),(8,'Dm'),(12,'Bb'),(16,'Gm'),(20,'A'),(24,'Dm'),(28,'A'))):
    n=4 if b<28 else 2;ost(b,n,ch,54+6*i,60+7*i,2 if b<12 else 4,b>=16);low(b,n,ch,80+5*i);pad(b,n,ch,'trem',34+8*i)
    for q in range(0,n,2):c.drum(b+q,.62+.06*i,50,.45);c.drum(b+q+1.5,.30+.05*i,66,.3,.3);b>=12 and c.drum(b+q+.75,.28,74,.25,-.3)
[c.add('piano',b,2.5,P(n)+12,92) for b,n in((4,'D4'),(6,'F4'),(8,'E4'),(10,'A3'),(12,'A#3'),(14,'D4'),(18,'A#3'),(20,'C#4'),(22,'E4'))]
c.huge(12,.6,22);c.huge(20,.65,21);c.riser(24,6,1.2);c.mute.append((29.35,29.96))
# the fighter 30 to 59.5
PR=(('Dm','Bb'),('F','C'),('Gm','Dm'),('Bb','C'))
ML=(((0,'D4',1.5),(1.5,'F4',.5),(2,'A4',2),(4,'A#4',1.5),(5.5,'A4',.5),(6,'F4',2)),((0,'C5',1.5),(1.5,'A4',.5),(2,'F4',2),(4,'G4',2),(6,'E4',2)),((0,'D5',1.5),(1.5,'C5',.5),(2,'A#4',2),(4,'A4',2),(6,'F4',2)),((0,'D5',2),(2,'F5',2),(4,'E5',2),(6,'G5',1.5)))
def full(b,i,v=1.,n=8,mel=('horn',),hi=1,tune=True):
    root=dict(Dm=26,F=29,Gm=31,Bb=22)[PR[i][0]];c.huge(b,1.15*v,root if root<30 else 31-12+0)
    for j,ch in enumerate(PR[i]):
        d=min(4,n-4*j)
        if d<=0:continue
        ost(b+4*j,d,ch,84*v,92*v,4,hi);low(b+4*j,d,ch,112*v);pad(b+4*j,d,ch,'choir',84*v);pad(b+4*j,d,ch,'str',74*v)
    for q,g,f in((1.5,.5,66),(2,.95,50),(2.75,.45,74),(3.5,.5,66),(4,1.05,50),(5.5,.5,66),(6,.95,50),(6.5,.55,66),(6.75,.5,74),(7,.65,66),(7.25,.55,74),(7.5,.7,66),(7.75,.65,58)):
        if q<n:c.drum(b+q,g*v,f,.42,.35*(1 if f>60 else 0)*(-1)**int(q*4))
    if tune:[c.add(k,b+q,d,P(x)+(-0 if k=='horn' else 0 if k=='str' else 12),104*v) for k in mel for q,x,d in ML[i] if q<n]
full(30,0,.92,tune=False);full(38,1,.98);full(46,2,1.);full(54,3,1.,5.55,tune=False);[c.add('horn',54+q,d,P(x),112) for q,x,d in((0,'D5',2),(2,'F5',2),(4,'E5',1.4))]
for b in(36,44,52):c.riser(b,2,.7)
c.riser(56,3.5,1.1);c.mute.append((59.55,61.95))
# he is gone, they make it, the letter 62 to 86
full(62,0,1.06,8,('horn','vln'));full(70,1,.96,8,('horn','vln'));full(78,2,1.02,8,('horn','vln','str'));[c.riser(b,2,.7) for b in(68,76,84)]
# the brother, quiet, 86 to the end
c.huge(86,1.05,22,7)
for b,d,ch in((86,4,'Bb'),(90,4,'F')):pad(b,d,ch,'str',50);low(b,d,ch,58);pad(b,d,ch,'choir',40)
[c.add('piano',b,d,P(n),v) for b,n,d,v in((87,'D5',2,86),(88,'C5',2,80),(89,'A4',2,78),(90,'F4',2,88),(90,'F2',5,74),(91,'A4',2,80),(92,'C5',3,90),(92,'A4',3,70),(93.5,'D5',1,76),(94,'F5',5,92),(94,'A4',5,70),(94,'F3',5,66))]
c.render(sys.argv[1] if len(sys.argv)>1 else D+'/song.wav')
