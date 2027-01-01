"""earworm.py : version 3 of the channel sound. same riff, same band, same bounce. built so the tune sticks
 1 TEASE   the riff is in the first second, small, so the big version later is already familiar
 2 SOONER  first drop around 0:10 to 0:15, not 0:25, unless the story needs the wait
 3 STRIP   after the second part everything drops to riff, claps and feet for 4 bars, so people find the tune
 4 LAST ONE BIGGER  up two notes with a second tune under it, then the tease again so the video loops
tried and dropped Jan 1 2027 : a crowd singing the riff from free voices. the checker heard meows and trumpets, not people
never run a finished song through a second Limiter. it took the dip from 3.6 to 1.6 dB"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from jig import *;import theme
theme.PROG['organ']=(16,96,50,18);theme.PROG['bsax']=(67,112,54,16)
class Ear(Band):
    def tease(s,b,i=0,k=0,lead=('acc','pizz'),g=1.,beats=4):
        for l in lead:[s.add(l,s.at(b,a),d/4*.8,P(n)+k+OCT.get(l,0),int((92 if l=='acc' else 104)*g)) for a,n,d in HOOK[i%4] if a<beats*4]
    def strip(s,b,bars=4,lead=('pizz','bassoon'),k=0,g=.42,last=4):
        """riff, claps, light band. call it after the lift"""
        for i in range(bars):n=last if i==bars-1 else 4;s.phrase(b+4*i,i,'hook',lead,n,k=k,src=4+4*(i%4),g=g,claps=1.1,ans=1 if n==4 else 0)
    def under(s,b,i,k=0,lead='bone'):
        """the second tune : long notes that move while the riff holds still"""
        L=(('G4',0,1.5),('E4',1.5,1.),('F#4',2.5,1.4)),(('G4',0,1.5),('B4',1.5,2.3)),(('C5',0,1.5),('A4',1.5,1.),('G4',2.5,1.4)),(('F#4',0,1.5),('D#4',1.5,1.),('E4',2.5,1.4))
        for n,o,d in L[i%4]:s.add(lead,b+o,d*.95,P(n)-12+k,112);s.add('bsax',b+o,d*.9,P(n)-12+k,92)
    def done(s,out,**k):return s.finish(out,air=.8,drive=-1.5,**k)
