"""stadium_demo.py out : 44 s. tease, drop at 0:05, a layer every 4 bars, dead stop, drumline alone, last chorus up three"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../../kit/music');from stadium import *
K=3;GR3='X.-.X.xx.-X.X.zz';s=Stadium(100,136,3);R=lambda q:[(int(a),P(n),float(l)) for a,n,l in(x.split(':') for x in q.split())]
RIFF=[R('0:E3:2 3:G3:2 6:A3:1.5 8:A#3:1.5 10:B3:2.5'),R('0:E3:2 3:G3:2 6:A3:1.5 8:G3:1.5 10:E3:2.5'),R('0:E3:2 3:G3:2 6:A3:1.5 8:A#3:1.5 10:B3:2.5'),R('0:B3:1 2:B3:1 3:D4:3 6:B3:1.5 8:A3:1.5 10:G3:1.5 12:E3:3')]
# the trumpets never play a tune, that is what sounded like a video game. they shout chords in the gaps. (sixteenth, chord, length)
V=dict(Em=('E4','G4','B4','E5'),Am=('E4','A4','C5','E5'),B7=('D#4','A4','B4','D#5'),G=('D4','G4','B4','D5'),A=('E4','A4','C#5','E5'),D=('D4','F#4','A4','D5'));W=lambda q:[(int(a),[P(x) for x in V[c]],float(l)) for a,c,l in(x.split(':') for x in q.split())]
SHOUT=[W('4:Em:1 5:Em:1 12:G:1.2 14:A:2'),W('2:Em:1 4:Em:1 12:Em:1 13:Em:1 14:D:2'),W('4:Am:1 5:Am:1 12:A:1.2 14:G:2'),W('6:B7:1.2 8:B7:6')]
ROOT=[P('E1'),P('E1'),P('A1'),P('B1')];CH=dict(Em=('G4','B4','E5'),Am=('A4','C5','E5'),B7=('A4','B4','D#5'));C=lambda n:[P(x) for x in CH[n]];SEQ=('Em','Em','Am','B7')
GR='..-.X.-x..-.X.xx';GR2='..-.X.xX.xX.Xxzz';TN='0..3..6.0.3.6.73'
def sec(b,bars,k=0,top=0,stabs=0,ten=0,claps=0,hey=0,g=1.,gr=GR,low=1.,dbl=0):
    for i in range(bars):
        q=b+4*i;m=i%4;s.engine(q,ROOT[m]+k,extra=(2.75,3.5) if i%2 else (3.5,),walk={3:(3,7,2,-5)[m]} if m<3 else {2:1,3:3});s.line(q,1,gr if i%4<3 else GR2,g,TN if ten else None)
        if low:s.low(q,RIFF[m],low,k)
        if top:
            for a,ch,d in(SHOUT[m] if m==3 else []):
                for x in ch:s.brass('tp',q+a/4,d/4*.9,x+k,top*.8,3)
                for x in ch[:3]:s.brass('tb',q+a/4,d/4*.9,x+k-12,top*.5,2)
            if m%2:s.brass('fal',q+3.75,1,P('B3')+k,top,2);s.brass('fal',q+3.75,1,P('E3')+k,top,2)
        if dbl:
            for a,n,d in RIFF[m]:s.brass('tp',q+a/4,d/4*.9,n+12+k,dbl,4)
        if stabs and m<3:
            if m%2==0:s.stab(q+3.5,C(SEQ[m]),.3,stabs,k,fall=1)
            else:s.stab(q+3.5,C(SEQ[m]),.3,stabs,k)
        if claps:s.clap(q+1,claps);s.clap(q+3,claps)
        if hey and m%2==0:s.hey(q+3,hey)
# 0 : boom, the riff small in the tubas, sticks. 8 : whistle and roll
s.boom(0,1.);s.crash(0,.5)
for i,m in((0,0),(4,1)):
    for a,n,d in RIFF[m]:s.brass('tus',i+a/4,d/4*.9,n-12,.8,3)
s.line(2,1,'-.--x.--x-x-X.x.',.6);s.line(6,1,'x-x-x.x-',.7);[s.whistle(b,.35) for b in(8,9,10,10.5,11)];s.roll(8,3.45,.12,1.);s.stop(11.5,11.97);s.stab(11,C('B7'),.35,1.,0)
# 12 : drop. low brass, drumline, bass. 28 : trumpets answer, crowd claps. 44 : the trumpets take the tune
s.crash(12,1.3);s.boom(12,.7);s.hey(12,1.2);sec(12,4);s.roll(27,1,.3,.9)
s.crash(28,1.);sec(28,4,stabs=1.,claps=1.,hey=.9,ten=1);s.roll(43,1,.3,1.)
s.crash(44,1.2);s.hey(44,1.);sec(44,3,top=1.,stabs=1.1,claps=1.,hey=1.,ten=1,gr=GR3);s.crash(56,.8);s.stab(56,C('B7'),.5,1.2,0,fall=1);s.boom(56,1.);s.stop(57.1,59.9)
# 60 : drumline alone with the bass drum and feet, people shouting back
for i in range(4):
    q=60+4*i;s.line(q,1,('X.xxX.xxX.X.XXXX','zX.xzX.xXxXxX...','X.xxX.xxX.X.XXXX','XxxXxxXxxXxxzzzz')[i],1.1,('0.3.6.3.0.0.7777','..0...6.36363...','0.3.6.3.0.0.7777','0..3..6..0..3367')[i],n=6);[s.hit(q+x,'bd1',.9,0,2,bus='kick') for x in((0,1,2,2.5,3) if i%2==0 else (0,1.5,2))];[s.sub(q+x,.4,P('E1'),.7) for x in(0,2)]
    if i%2:s.hey(q+3,1.3);s.hey(q+3.5,1.)
s.roll(74,1.9,.3,1.);s.stop(75.55,75.97)
# 76 : everything, up two
s.crash(76,1.5);s.boom(76,.8);s.hey(76,1.4);sec(76,4,k=K,top=1.1,stabs=1.2,claps=1.1,hey=1.,ten=1,gr=GR3);s.crash(84,.8);s.roll(91,1,.4,1.)
s.crash(92,1.2);sec(92,1,k=K,top=1.1,stabs=1.2,claps=1.,ten=1);s.stab(96,[x for x in C('Em')],.9,1.4,K,fall=1);s.boom(96,1.2);s.crash(96,1.4);s.hey(96,1.4)
s.stop(99.5,100)
if __name__=='__main__':s.mix(sys.argv[1],auto=((0,.5),(7.9,.5),(8,.45),(11.9,.75),(12,1.),(43.9,1.),(44,1.04),(59.9,1.04),(60,.74),(75.9,.9),(76,1.06),(100,1.06)))
