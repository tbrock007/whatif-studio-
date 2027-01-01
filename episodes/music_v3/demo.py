"""demo.py out : 41 s. tease, drum, build, drop, lift, strip, last chorus, loop"""
import sys,os;D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D+'/../../kit/music');from earworm import *;import action as A
out=sys.argv[1];E=92;s=Ear('/tmp/song',E*60/135,seed=11);B=s.B;p=s.phrase;H=[]
L=('acc','fiddle','tpt');TOP=('fiddle','whistle','tpt')
def stop(b,g=1.1,k=0,l=1.35):s.hit(b,'B7',k,g,.3);s.mute.append((b+.6,b+.6+l));H.append((b,1.2,'boom',0))
def groove(a,b,g=1.):
    for q in range(a,b,2):H.extend([(q,.75*g,'boom' if (q-a)%8==0 else 'cup',0),(q+.75,.55*g,'cup3',-.4),(q+1,.85*g,'cup2',.3),(q+1.5,.6*g,'cup3',.4)])
# 0 : tease
s.tease(0,0);s.tease(4,3);H+=[(0,.55,'boom',0),(3,.4,'cup3',-.3),(3.5,.4,'cup3',.3)]
for q in range(8):s.bass.append((q,.3,40,.35))
s.mute.append((7.4,7.95))
# 8 : the action, 1 2 4 8
H+=[(8,1.5,'boom',0),(12,1.3,'boom',0),(14,1.1,'cup',.2)]+[(16+i,1.,('cup','cup2')[i%2],(-1)**i*.35) for i in range(4)]+[(20+i*.5,.9 if i%2==0 else .7,('cup','cup3')[i%2],(-1)**i*.4) for i in range(4)]+[(22+i*.25,.6+.06*i,('cup','cup3')[i%2],(-1)**i*.4) for i in range(6)]
for i in range(3):s.bar(12+4*i,i,'sneak',0,('pizz','bassoon')[:1+(i>0)],drums=0,ans=0,chop=0,bass=.6+.25*i,n=16 if i<2 else 12)
s.roll(20,3.3,20,118);s.mute.append((23.4,23.96))
# 24 : DROP
s.hit(24,'Em',0,1.5,.8);s.hey(24,1.3)
for i in range(3):p(24+4*i,i,'hook',L,src=100+4*i,double='bone',claps=.8)
p(36,3,'hook',L,2,src=112,double='bone');stop(38);groove(24,38)
for i in range(4):p(40+4*i,i,'lift',TOP,src=116+4*i,double='bsax',claps=.8,ans=(i%2))
groove(40,54);stop(54,1.2,0,1.35)
# 56 : strip it back so the tune sits alone
s.strip(56,4,last=3);H+=[(56+4*i+o,g,k,0) for i in range(4) for o,g,k in((0,.9,'feet30'),(1.5,.5,'foot'),(2,.8,'feet30'),(3,.7,'feet3')) if 4*i+o<15]
s.roll(69,2.3,20,122);s.mute.append((71.4,71.96))
# 72 : last one, up two
K=2;s.hit(72,'Em',K,1.6,.8);s.hey(72,1.4)
for i in range(4):b=72+4*i;p(b,i,'hook',L+('glock',),k=K,src=100+4*i,claps=.9,ans=.6);s.under(b,i,K)
groove(72,86);stop(86,1.3,K,1.35);s.tease(88,0,0);H.append((88,.8,'boom',0))
s.done('/tmp/v3_0.wav');A.play('/tmp/v3_0.wav',H,B,out,songg=.95,act=.50,lufs_drive=1.55,duck=.6,auto=((0,.30),(7.9,.30),(8,.10),(15.9,.18),(16,.26),(19.9,.32),(20,.40),(23.9,.62),(24,1.),(55.9,1.),(56,.72),(67.9,.72),(68,.62),(71.9,.62),(72,1.),(87.9,1.),(88,.30),(92,.30)))
