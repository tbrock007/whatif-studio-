"""blocks.py : THE CHANNEL SOUND. Brock, Jan 1 2027, on Beat B (rave) and Beat C (funk): "perfect. use those as the two building blocks for each video's music, exactly what I was looking for"
a song is a list of sections on a beat grid. each section is rave or funk, exactly as in the approved demos, each with the demo's own mix. they never play at the same time : they trade places
  song=Song(beats,bpm=136); song.rave(b,bars,hook=...,k=0,big=0); song.funk(b,bars,hook=...,cow=1); song.tease_rave(b); song.tease_funk(b); song.stop(a,z); song.slam(b,kind); song.end(b,kind); song.save(out,auto)
hooks are strings 'beat:note:length ...' over 8 beats (2 bars). WRITE NEW ONES for every video, few notes, mostly on beats and half beats. rave hooks sit around D5 to A5, funk hooks around E4 to G5, home key E minor
stops go on the punchlines. the narrator gets a tease or a section with level under .6 in auto"""
import os,tempfile;from funk import *
N=lambda q:[(float(a),P(n),float(d)) for a,n,d in(x.split(':') for x in q.split())]
LVR={**FLV,**dict(rave=-14.5,hoov=-18.,bass=-12.5,hook=-15.,line=-25.)};LVF={**FLV,**dict(hook=-14.5,donk=-11.5,chop=-16.5,bass=-15.)}
CHR=('E4','E4','C4','D4');GATE=(0,.75,1.5,2.5,3,3.5)
BL=((0,0,0,.45),(.75,0,0,.2),(1.5,12,1,.2),(1.75,10,1,.2),(2.5,0,0,.4),(3.25,3,0,.2),(3.5,5,0,.25),(3.75,12,1,.2));BL2=((0,0,0,.45),(.75,0,0,.2),(1.5,12,1,.2),(2,7,0,.3),(2.5,5,0,.3),(3,3,0,.3),(3.5,-2,0,.4))
class Song:
    def __init__(s,beats,bpm=136.,seed=1):s.beats=beats;s.r=Funk(beats,bpm,seed);s.f=Funk(beats,bpm,seed+1);s.B=s.r.B
    def _hook(s,q,b,bars,hook,k,g):
        if not hook:return
        H=[hook] if isinstance(hook,str) else list(hook)
        for i in range((bars+1)//2):q.lead(b+8*i,[(a,n+k,d) for a,n,d in N(H[i%len(H)]) if 8*i+a<4*bars-.01],g)
    def rave(s,b,bars,hook=None,k=0,big=0,open=(900,1800),at=0,gate=GATE,chords=CHR,g=1.,hg=1.):
        """big=1 adds the low hoover and a wider synth"""
        q=s.r
        for i in range(bars):
            c=b+4*i;j=(at+i)%4;r=P(chords[j])-36+k;r=r+12 if r<27 else r;lo=r if r<36 else r-12;o=[open[0]*(open[1]/open[0])**((i+x)/bars) for x in(0,1)];q.beat(c,4,1.,1.,1.,hard=1);q.roll16(c,4,lo,o[0],o[1],.9,(0,0,0,12,0,0,0,12));[q.sub(c+x+.5,.32,lo,.9) for x in range(4)];q.hats(c,4,.5)
            [q.rstab(c+x,P(chords[j])+k,g*(1. if x in(0,2.5) else .8),.26,minor=chords[j][0] in 'EAB',echo=0) for x in gate]
            if big and i%1==0:q.hoover(c,1.4,P('E2')+k,.9)
        s._hook(q,b,bars,hook,k,hg)
    def funk(s,b,bars,hook=None,k=0,cow=0,keys=1.,at=0,hg=1.,double=0,lines=(BL,BL2)):
        q=s.f
        for i in range(bars):
            c=b+4*i;t=(0,0,5,0)[(at+i)%4]+k;q.beat(c,4,.95,1.,.9);q.kick(c+2.75,.6)
            for x,n,p,d in lines[i%2]:q.slap(c+x,P('E1')+n+t+12*p,1.,d*1.1,p);(not p) and q.sub(c+x,d*.8,P('E1')+t+(n if n<8 else n-12),.7)
            if keys:[q.clav(c+x,[P(z)+t for z in('G3','D4','E4')],keys*(.6 if u else 1.),.14,u) for x,u in((.5,0),(.75,1),(1.25,0),(2.25,1),(2.5,0),(3.,0),(3.25,1))]
            if cow:[q.perc(c+x,'cow',.55*cow,.4) for x in(0,1,2,2.5,3)]
            [q.perc(c+x/4,'sha',(.2,.1,.32,.14)[x%4],.5) for x in range(16)]
        s._hook(q,b,bars,hook,k,hg)
        if double and hook:[q.pluck(b+a,n+k,d,.45,0,2600) for a,n,d in N(hook if isinstance(hook,str) else hook[0]) if a<4*bars]
    def tease_rave(s,b,bars=2,k=0,rise=1):
        [s.r.rstab(b+4*i+x,P(CHR[i%4])+k,.55*(1. if x in(0,2.5) else .8),.26,echo=0) for i in range(bars) for x in GATE]
        if rise:s.r.rise(b+4*bars-5,4.6,1.);s.r.roll(b+4*bars-3,2.5,.1,.7)
    def tease_funk(s,b,bars=2,k=0,roll=1):
        for i in range(bars):
            [s.f.slap(b+4*i+x,P('E1')+n+12*p+k,.8,d,p) for x,n,p,d in(BL,BL2)[i%2]];[s.f.clap(b+4*i+x,.5) for x in(1,3)]
        if roll:s.f.roll(b+4*bars-1.5,1,.1,.6)
    def q(s,kind):return s.r if kind=='rave' else s.f
    def stop(s,a,z):s.r.stop(a,z);s.f.stop(a,z)
    def slam(s,b,kind='rave',hey=.9):s.q(kind).crash(b,1.);hey and s.q(kind).hey(b,hey)
    def end(s,b,kind='rave',k=0):
        if kind=='rave':s.r.hard(b);s.r.rstab(b,P('E4')+k,1.3,.7);s.r.hoover(b,1.2,P('E2')+k,1.2)
        else:s.f.beat(b,1);s.f.slap(b,P('E1')+k,1.2,.8);s.f.sub(b,.8,P('E1')+k,1.);s.f.clav(b,[P(x)+k for x in('G3','D4','E4','G4')],1.5,.4)
    def save(s,out,auto=((0,1.),)):
        d=tempfile.mkdtemp();a=s.r.mix(d+'/r.wav',auto=auto,lv=LVR,drive=.72);b=s.f.mix(d+'/f.wav',auto=auto,lv=LVF,drive=.72);o=a+b;o/=max(1,abs(o).max()/.89);sf.write(out,o,SR);return o
