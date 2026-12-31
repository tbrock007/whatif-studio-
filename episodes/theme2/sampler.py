"""sampler.py : the same hook in four outfits, 8 bars each, with a stop between"""
import sys,os;D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D+'/../../kit/music');import theme;from jig import *
theme.PROG['bsax']=(67,112,54,16);theme.PROG['surf']=(27,108,40,14);theme.PROG['organ']=(18,84,60,18)
s=Band(sys.argv[1],62.,seed=5);b=0
for i,(a,c,dbl) in enumerate(((('acc','fiddle','tpt'),('fiddle','whistle','tpt'),'bone'),(('acc','clar','pizz'),('clar','acc','glock'),'bassoon'),(('surf','bsax','organ'),('surf','brass','organ'),'bsax'),(('fiddle','banjo','whistle'),('whistle','fiddle','acc'),'bone'))):
    s.hit(b);s.groove(b,4,'hook',a,double=dbl);s.groove(b+16,3,'lift',c,double=dbl);s.bar(b+28,3,'lift',0,c,n=10,drums=0,double=dbl);s.bed(b+28,2,132);s.stop(b+30);b+=32
s.hit(b,'Em',0,1.5,.9);s.finish(D+'/sampler.wav')
