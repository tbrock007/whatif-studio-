"""song.py : ten cent beer night. the cups are the drum kit : one, one, one, then twice, four, eight a second, silence, THE RIFF"""
import sys,os;D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D+'/../../kit/music');import theme;from jig import *;import action as A,numpy as np
theme.PROG['organ']=(16,96,50,18);theme.PROG['bsax']=(67,112,54,16)
s=Band('/tmp/song',150*60/135,seed=9);p=s.phrase;B=s.B;H=[];r=lambda b,n,part,lead,**k:[p(b+4*i,i,part,lead,src=k.get('src',100)+4*i,**{x:y for x,y in k.items() if x!='src'}) for i in range(n)]
def stop(b,g=1.1,k=0,l=1.35):s.hit(b,'B7',k,g,.3);s.mute.append((b+.6,b+.6+l));H.append((b,1.2,'boom',0))
# 0 : hook. a low pulse, nervous organ, one cup on the sign
for b in range(0,12):s.bass.append((b,.4,40 if b%4<3 else 41,.55));s.add('kit',b+.5,.1,70,50)
for b,n in((0,'E4'),(.75,'G4'),(1.5,'A4'),(2,'A#4'),(4,'B4'),(4.75,'A#4'),(5.5,'A4'),(6,'G4'),(8,'E4'),(8.75,'F4'),(9.5,'E4')):s.add('organ',b,.35,P(n),84);s.add('pizz',b,.25,P(n),80)
s.roll(10.5,1.5,40,110);H+=[(0,.9,'boom',0),(4,.7,'boom',0),(12,1.35,'boom',0)];s.mute.append((12.7,15.95))
# 16 20 24 : one cup. let it ring
H+=[(16,1.5,'boom',0),(20,1.5,'boom',0),(24,1.55,'boom',0)]
for b in(17.5,21.5,25.5):s.add('pizz',b,.2,P('E4'),70);s.add('pizz',b+.75,.2,P('G4'),70)
for b in range(16,28):s.bass.append((b,.35,40,.28))
def sneak(b,n,lead,g=1.):
    for i in range(n):s.bar(b+4*i,i,'sneak',0,lead,drums=0,ans=0,chop=0,bass=.55*g)
sneak(28,2,('pizz',));H+=[(28+2*i,1.2,'boom' if i%2==0 else 'cup',(-1)**i*.25) for i in range(4)]
sneak(36,2,('pizz','bassoon'),1.2);H+=[(36+i,1.,'cup' if i%2==0 else 'cup2',(-1)**i*.35) for i in range(8)]+[(36,.7,'boom',0),(40,.7,'boom',0)]
sneak(44,2,('pizz','bassoon','clar'),1.5);H+=[(44+i*.5,.95 if i%2==0 else .7,('cup','cup3','cup2','cup3')[i%4],(-1)**i*.4) for i in range(16)]+[(44,.7,'boom',0),(48,.7,'boom',0)]
H+=[(52+i*.25,.45+.55*i/23,('cup','cup3','cup2','cup3')[i%4],((i%4)-1.5)*.35) for i in range(24)];s.roll(54,4,24,112);s.bass+=[(52+i,.8,40+(0,1,3,5,6,7)[i],.9) for i in range(6)];s.mute.append((58.1,59.95))
# 60 : the riff
L=('organ','tpt','fiddle');TOP=('fiddle','whistle','tpt')
def groove(a,b):
    for q in range(a,b,2):H.extend([(q,.75,'boom' if (q-a)%8==0 else 'cup',0),(q+.75,.55,'cup3',-.4),(q+1,.85,'cup2',.3),(q+1.5,.6,'cup3',.4)])
s.hit(60,'Em',0,1.5,.8);s.hey(60,1.3);r(60,2,'hook',L,double='bone',claps=.8);p(68,2,'hook',('clar','pizz'),2,src=108);stop(70);p(72,3,'hook',L,2,src=112,double='bone');stop(74)
r(76,2,'lift',TOP,src=116,double='bsax',claps=.8);p(84,3,'lift',TOP,src=124,double='bone',claps=.8);groove(60,70);groove(72,74);groove(76,88);s.hit(88,'Em',0,1.1,.2);H.append((88,1.3,'boom',0))
# 88 : the dugout. nothing. then the roll
s.mute.append((88.7,97.9));s.roll(98,2,24,126);H+=[(98+i*.25,.4+.07*i,('cup3','cup2')[i%2],(-1)**i*.3) for i in range(8)]
# 100 : slam, two notches up
K=2;s.hit(100,'Em',K,1.5,.8);s.hey(100,1.4);p(100,0,'lift',TOP,k=K,src=100,double='bone');p(104,1,'lift',TOP,2,k=K,src=104,double='bone');stop(106,1.1,K);p(108,2,'hook',L,k=K,src=108,double='bone');p(112,3,'hook',('clar','pizz'),2,k=K,src=112);stop(114,1.2,K)
r(116,2,'hook',L,k=K,src=116,double='bone',claps=.8);p(124,2,'hook',('bassoon','pizz'),2,k=K,src=100);stop(126,1.,K);p(128,0,'lift',TOP,k=K,src=104,double='bsax',claps=.8);p(132,1,'lift',TOP,2,k=K,src=108);stop(134,1.,K);p(136,3,'lift',TOP,k=K,src=124,double='bone',claps=.8)
for a,b in((100,106),(108,114),(116,126),(128,134),(136,140)):groove(a,b)
# 140 : he still has the base. tiptoe, then four cups on his table
s.hit(140,'Em',K,1.1,.3);p(140,0,'sneak',('bassoon','pizz'),k=K,src=4,g=.55,claps=0,ans=0);p(144,3,'sneak',('bassoon','pizz','clar'),k=K,src=8,g=.6,claps=0,ans=0);H+=[(140,.9,'boom',0),(144,1.1,'cup',-.3),(145,1.15,'cup2',-.1),(146,1.2,'cup',.1),(147,1.45,'boom',0)]
s.finish(D+'/song0.wav',air=.8,drive=-1.5)
if __name__=='__main__':
    N=150*B;room=A.murmur(N,.05);b=np.arange(len(room))/48000/B;e=np.interp(b,[0,12,12.5,16,28,46,57.9,58,60,60.2,87.9,88.3,97,100,126,140,140.5,150],[.9,.9,.3,.25,.5,.8,1.,0,0,.8,.8,.12,.12,.9,.7,.5,.08,.08])
    A.play(D+'/song0.wav',H,B,D+'/song.wav',songg=.95,act=.50,lufs_drive=1.9,duck=.6,room=room*e[:,None],auto=((0,.42),(11.9,.5),(12,.5),(16,.10),(27.9,.12),(28,.20),(35.9,.22),(36,.30),(43.9,.34),(44,.42),(51.9,.5),(52,.5),(58,.85),(59.9,.85),(60,1.),(139.9,1.),(140,.5),(150,.5)))
