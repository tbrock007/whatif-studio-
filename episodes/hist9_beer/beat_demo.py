"""beat_demo.py : ten cent beer night. cups are the kit : 1, 2, 4, 8 then the riff"""
import sys,os;D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D+'/../../kit/music');import theme;from jig import *;import action as A
theme.PROG['organ']=(16,96,50,18);theme.PROG['bsax']=(67,112,54,16)
s=Band('/tmp/song',76*60/135,seed=9);p=s.phrase;B=s.B;H=[]
# 0 : ballpark hum, two little organ calls, then nothing
for b,n in((0,'E4'),(.75,'G4'),(1.5,'A4'),(2,'B4')):s.add('organ',b,.3,P(n),78)
# 4-16 : one cup. ring. one cup. ring
H+=[(4,1.5,'boom',0),(8,1.5,'boom',0),(12,1.55,'boom',0)]
for b in(5.5,9.5,13.5):s.add('pizz',b,.2,P('E4'),70);s.add('pizz',b+.75,.2,P('G4'),70)
for b in range(4,16):s.bass.append((b,.35,40,.28))
# 16 : every two beats, the riff starts to tiptoe
def sneak(b,n,lead,g=1.):
    for i in range(n):s.bar(b+4*i,i,'sneak',0,lead,drums=0,ans=0,chop=0,bass=.55*g)
sneak(16,2,('pizz',));H+=[(16+2*i,1.15,'boom' if i%2==0 else 'cup',(-1)**i*.25) for i in range(4)]
# 24 : every beat
sneak(24,2,('pizz','bassoon'),1.2);H+=[(24+i,1.,'cup' if i%2==0 else 'cup2',(-1)**i*.35) for i in range(8)]+[(24,.7,'boom',0),(28,.7,'boom',0)]
# 32 : twice a beat
sneak(32,2,('pizz','bassoon','clar'),1.5);H+=[(32+i*.5,.95 if i%2==0 else .7,('cup','cup3','cup2','cup3')[i%4],(-1)**i*.4) for i in range(16)]+[(32,.7,'boom',0),(36,.7,'boom',0)]
# 40 : four times a beat, climbing, then the floor drops out
H+=[(40+i*.25,.45+.55*i/23,('cup','cup3','cup2','cup3')[i%4],((i%4)-1.5)*.35) for i in range(24)];s.roll(42,4,24,112);s.bass+=[(40+i,.8,40+(0,1,3,5,6,7)[i],.9) for i in range(6)]
s.mute.append((46.1,47.95))
# 48 : the riff. cups keep the 3+3+2 and the backbeat
L=('organ','tpt','fiddle')
s.hit(48,'Em',0,1.5,.8);s.hey(48,1.3)
for i in range(4):p(48+4*i,i,'hook',L,src=100+4*i,double='bone',claps=.8)
for i in range(2):p(64+4*i,i,'lift',('fiddle','whistle','tpt'),src=116+4*i,double='bsax',claps=.8)
for b in range(48,72,2):H+=[(b,.75,'boom' if b%8==0 else 'cup',0),(b+.75,.55,'cup3',-.4),(b+1,.85,'cup2',.3),(b+1.5,.6,'cup3',.4)]
s.hit(72,'Em',0,1.5,.9);H.append((72,1.3,'boom',0))
s.finish(D+'/beat_song.wav',air=.8,drive=-1.5)
import numpy as np;room=A.murmur(76*B,.05);e=np.ones(len(room));e[int(3*B*48000):]=.35;e[int(46*B*48000):int(48*B*48000)]=0;e[int(48*B*48000):]=.8
A.play(D+'/beat_song.wav',H,B,D+'/beat_demo.wav',songg=.95,act=.50,lufs_drive=1.9,room=room*e[:,None],duck=.6,
  auto=((0,.34),(3.9,.34),(4,.10),(15.9,.12),(16,.20),(23.9,.22),(24,.30),(31.9,.34),(32,.42),(39.9,.5),(40,.5),(46,.85),(47.9,.85),(48,1.),(76,1.)))
