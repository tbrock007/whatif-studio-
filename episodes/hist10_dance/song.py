"""song.py : the dancing plague. feet are the kit. no tune until the city hires the band (beat 56). when music is banned the song really stops"""
import sys,os,random;D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D+'/../../kit/music');import theme;from jig import *;import action as A,numpy as np
theme.PROG['shawm']=(68,108,56,16);theme.PROG['str']=(44,104,50,18);theme.PROG['organ']=(16,96,50,18)
s=Band('/tmp/song',142*60/135,seed=10);p=s.phrase;B=s.B;H=[];random.seed(4);rgp=lambda:random.uniform(-.6,.6)
r=lambda b,n,part,lead,src=100,**k:[p(b+4*i,i,part,lead,src=src+4*i,**k) for i in range(n)]
G=((0,1.,0),(.75,.6,1),(1.5,.75,0),(2,1.,1),(2.75,.6,0),(3.5,.7,1))
def feet(b0,n,a,c,g,extra=(),beats=4):
    for q in range(n):
        for o,v,k in G:
            if o<beats:H.append((b0+4*q+o,v*g,(a,c)[k],(-.3,.3)[k]))
        for o,v,k in extra:
            if o<beats:H.append((b0+4*q+o,v*g,k,rgp()))
def stop(b,g=1.1,k=0,l=1.35):s.hit(b,'B7',k,g,.3);s.mute.append((b+.6,b+.6+l));H.append((b,1.1,'feet400',0))
TAP=tuple((i*.25,.35,'tap') for i in range(16))
# 0 : hook. the whole crowd, no tune, one uneasy low string
feet(0,3,'feet30','feet3',.66,((1,.6,'tap'),(3,.6,'tap')));s.add('str',0,11.3,P('E3'),62);s.add('str',4,7.3,P('F3'),50);s.bass+=[(i,.6,28,.5) for i in range(11)];H.append((0,.9,'feet400',0));s.mute.append((11.4,13.9))
# 14 : one pair of feet, alone in the street
H+=[(18+o,v*.62,('foot','foot2')[k],(-.3,.3)[k]) for o,v,k in((0,1.,0),(.75,.6,1),(1.5,.75,0))];feet(20,2,'foot','foot2',.62)
# 28 : the neighbours, then thirty
feet(28,1,'feet3','feet3',.66,((1,.5,'tap'),(3,.5,'tap')));feet(32,2,'feet30','feet3',.82,((1,.7,'tap'),(3,.7,'tap'),(2.5,.4,'tap'),(.5,.4,'tap')))
s.bass+=[(28+i,.7,28 if i<8 else (31,31,33,35)[i-8],.35+.04*i) for i in range(12)];s.add('str',32,7.6,P('E3'),58);s.add('str',32,7.6,P('B3'),54)
# 40 : four hundred
feet(40,2,'feet400','feet30',1.05,((1,.9,'feet30'),(3,.9,'feet30'))+TAP);s.bass+=[(40+i*.5,.4,(28,28,40,28,31,31,43,31,33,33,45,33,35,35,47,35)[i],.9) for i in range(16)];s.roll(44,4,24,118);s.clap+=[(40+i,1.2) for i in range(1,8,2)]
# 48 : the doctors. one sad horn, a thinking pizzicato
s.mute.append((48.1,48.9));s.add('bone',49,.8,P('E3'),96);s.add('bone',49.8,.9,P('D#3'),84)
for b,n in((51,'E4'),(51.5,'F4'),(52,'F#4'),(52.5,'G4'),(53,'G#4'),(53.5,'A4')):s.add('pizz',b,.2,P(n),92);s.add('bassoon',b,.3,P(n)-24,84)
s.add('bone',54,.9,P('B3'),110);H+=[(54,1.1,'feet400',0)]+[(55+i*.5,.55+.12*i,'tap',0) for i in range(2)]
# 56 : THE BAND
L=('shawm','fiddle','whistle');TOP=('fiddle','whistle','shawm')
def stomp(a,b,g=.62):
    for q in range(a,b,4):
        for o,v,k in G:
            if q+o<b:H.append((q+o,v*g,('feet30','feet3')[k],(-.25,.25)[k]))
        H.append((q,.7,'feet400',0))
s.hit(56,'Em',0,1.5,.8);s.hey(56,1.3);r(56,3,'hook',L,src=100,double='bone',claps=.8);p(68,3,'hook',L,2,src=112);stop(70);r(72,2,'lift',TOP,src=116,double='bone',claps=.8);stomp(56,70);stomp(72,80)
for b in(57.5,61.5,65.5,73.5):s.hey(b,.9)
# 80 : everybody realises. the band limps to a halt
s.hit(80,'Em',0,1.1,.3);H.append((80,1.,'feet400',0));s.mute.append((80.8,89.9));[H.append((82+2*i,.34-.04*i,('foot','foot2')[i%2],(-1)**i*.4)) for i in range(4)];s.roll(90,2,24,124);H+=[(90+i*.25,.35+.07*i,'feet3',(-1)**i*.3) for i in range(8)]
# 92 : new plan
K=2;s.hit(92,'Em',K,1.5,.8);s.hey(92,1.4);p(92,0,'hook',L,2,k=K,src=100,double='bone');stomp(92,94);stop(94,1.3,K,1.95)
# 96 : weddings. strings only. tiny
for i in range(2):
    for a,n,d in HOOK[i][:5]:
        if i*2+a/4<4:s.add('pizz',96+i*2+a/8,.2,P(n)-12+K,92)
for i,n in enumerate(('E4','B3','E4','B3')):s.add('pizz',96+i,.25,P(n)-12+K,70)
# 100 : wagons
s.hit(100,'Em',K,1.4,.6);s.hey(100,1.2);r(100,2,'hook',L,src=104,k=K,double='bone',claps=.8);p(108,0,'lift',TOP,k=K,src=116,double='bone',claps=.8);p(112,3,'lift',TOP,2,k=K,src=124);stomp(100,114);stop(114,1.3,K,1.95)
# 116 : why
p(116,0,'sneak',('bassoon','pizz'),k=K,src=4,g=.8,claps=.5);p(120,1,'sneak',('bassoon','pizz','clar'),2,k=K,src=8,g=.85,claps=.5);s.hit(122,'B7',K,1.4,.5);p(122,2,'hook',L,2,k=K,src=108);p(124,0,'lift',TOP,k=K,src=116,double='bone',claps=.8);p(128,2,'sneak',('bassoon','pizz'),2,k=K,src=12,g=.8,claps=.4,ans=0);p(130,3,'hook',L,2,k=K,src=120);stomp(122,128);stomp(130,132)
# 132 : a wedding, now. nobody on the floor. then her
p(132,0,'sneak',('organ',),k=K,src=4,g=.5,claps=.4,ans=0);s.hit(136,'Em',K,1.5,.6);s.hey(136,1.3);p(136,3,'lift',TOP+('organ',),k=K,src=124,double='bone',claps=.9);feet(136,1,'feet30','feet3',.7)
s.finish(D+'/song0.wav',air=.8,drive=-1.5)
if __name__=='__main__':
    N=142*B;b=np.arange(int(N*48000))/48000/B;room=A.murmur(N,.02,60)[:len(b)];e=np.interp(b,[0,11,11.5,28,40,47.9,48.2,56,80,80.5,92,132,142],[1,1,.35,.35,1.2,1.5,.3,.8,.8,.5,.8,.8,.8])
    A.play(D+'/song0.wav',H,B,D+'/song.wav',songg=.95,act=.50,lufs_drive=1.9,duck=.6,room=room*e[:,None],auto=((0,.34),(11.5,.34),(12,0),(27.9,0),(28,.15),(36,.28),(39.9,.36),(40,.45),(48,.8),(48.5,.34),(55.9,.34),(56,1.),(89.9,1.),(90,.8),(92,1.),(95.9,1.),(96,.30),(99.9,.30),(100,1.),(115.9,1.),(116,.55),(121.9,.55),(122,1.),(127.9,1.),(128,.5),(129.9,.5),(130,1.),(131.9,1.),(132,.40),(135.9,.40),(136,1.),(142,1.)))
