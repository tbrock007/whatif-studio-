"""beat_demo.py : the dancing plague. feet are the kit : 1, 30, 400. the riff only shows up when the city hires a band"""
import sys,os;D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D+'/../../kit/music');import theme;from jig import *;import action as A
theme.PROG['shawm']=(68,108,56,16);theme.PROG['str']=(44,104,50,18)
s=Band('/tmp/song',80*60/135,seed=10);p=s.phrase;B=s.B;H=[]
G=((0,1.,0),(.75,.6,1),(1.5,.75,0),(2,1.,1),(2.75,.6,0),(3.5,.7,1))          # left right, long long short : the riff's own rhythm, in feet
def feet(b0,n,a,c,g,extra=()):
    for q in range(n):
        for o,v,k in G:H.append((b0+4*q+o,v*g,(a,c)[k],(-.3,.3)[k]))
        for o,v,k in extra:H.append((b0+4*q+o,v*g,k,rgp()))
import random;random.seed(4);rgp=lambda:random.uniform(-.6,.6)
# 0 : one woman. no music at all
feet(0,3,'foot','foot2',.62)
# 12 : thirty. a low note creeps in under them
feet(12,2,'feet3','feet3',.66,((1,.5,'tap'),(3,.5,'tap')));feet(20,2,'feet30','feet3',.82,((1,.7,'tap'),(3,.7,'tap'),(2.5,.4,'tap'),(.5,.4,'tap')))
s.bass+=[(12+i,.7,28 if i<8 else (28,28,31,31,33,33,35,35)[i-8],.35+.03*i) for i in range(16)];s.add('str',20,7.5,P('E3'),60);s.add('str',20,7.5,P('B3'),56)
# 28 : four hundred
feet(28,2,'feet400','feet30',1.05,((1,.9,'feet30'),(3,.9,'feet30'))+tuple((i*.25,.35,'tap') for i in range(16)))
s.bass+=[(28+i*.5,.4,(28,28,40,28,31,31,43,31,33,33,45,33,35,35,47,35)[i],.9) for i in range(16)];s.roll(32,4,24,118);[s.clap.append((28+i,1.2)) for i in range(1,8,2)]
# 36 : the city has an idea. silence, one cough of a horn, four clicks
s.mute.append((36.1,36.9));s.add('bone',37,.8,P('E3'),96);s.add('bone',37.8,.5,P('D#3'),80);H+=[(39+i*.5,.55+.1*i,'tap',0) for i in range(2)]
# 40 : the band
s.hit(40,'Em',0,1.5,.8);s.hey(40,1.3);L=('shawm','fiddle','whistle')
for i in range(4):p(40+4*i,i,'hook',L,src=100+4*i,double='bone',claps=.8)
for i in range(3):p(56+4*i,i,'lift',('fiddle','whistle','shawm'),src=116+4*i,double='bone',claps=.8)
for q in range(7):
    for o,v,k in G:H.append((40+4*q+o,v*.62,('feet30','feet3')[k],(-.25,.25)[k]))
    H.append((40+4*q,.7,'feet400',0))
# 68 : everything stops. she is still going, slower
s.hit(68,'Em',0,1.3,.4);s.mute.append((68.7,80));H+=[(68,1.1,'feet400',0),(71,.75,'foot',-.3),(72.6,.55,'foot2',.3),(74.6,.45,'foot',-.3),(77,.32,'foot2',.3)]
s.finish(D+'/beat_song.wav',air=.8,drive=-1.5)
import numpy as np;room=A.murmur(80*B,.010,60)
A.play(D+'/beat_song.wav',H,B,D+'/beat_demo.wav',songg=.95,act=.50,lufs_drive=1.9,room=room,duck=.6,
  auto=((0,0),(11.9,0),(12,.15),(20,.25),(27.9,.35),(28,.45),(36,.8),(36.5,.4),(39.9,.4),(40,1.),(80,1.)))
