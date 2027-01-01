"""three_beats.py a|b|c out : three lean directions, about 21 s each. small tease, drop at 0:03.5, hook twice, one stop, hook bigger"""
import sys,os;D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D+'/../../kit/music');from funk import *
N=lambda q:[(float(a),P(n),float(d)) for a,n,d in(x.split(':') for x in q.split())]
def A():
    """bounce : kick, rubber bass in between, round organ hook. closest to bizarre history"""
    s=Funk(48,136,1);H=N('0:E4:.4 .5:E4:.4 1.5:G4:.4 2:E4:.8 3:B4:.4 3.5:A4:.4 4:G4:.4 4.5:G4:.4 5.5:A4:.4 6:G4:.4 6.5:F#4:.4 7:E4:.8');T=N('0:E4:.4 .5:E4:.4 1.5:G4:.4 2:E4:.8 3:B4:.4 3.5:D5:.4 4:C5:.4 4.5:B4:.4 5.5:A4:.4 6:B4:1.3')
    def hook(b,h,g=1.,o=0,up=0):
        for a,n,d in h:
            s.organ(b+a,n+o,d,g);
            if up:s.pluck(b+a,n+12,d,.38*up,0,3000)
    def eng(b,bars,hats=1.,clap=1.,ch=0):
        for i in range(bars):
            q=b+4*i;r=P('E1')+(0,0,0,0,-4,-4,-2,-2)[i%8]*(bars>=8);s.beat(q,4,1.,clap,hats)
            for j in range(4):s.donk(q+j+.5,r+12+(7 if (i%2 and j==3) else 0),1.);s.sub(q+j+.5,.30,r,.9)
            s.perc(q+1.75,'con',.6,-.4);s.perc(q+3.75,'con',.5,-.4,1.2)
            if ch:s.perc(q+.5,'tam',.4,.5);s.perc(q+2.5,'tam',.4,.5);[s.clav(q+x,(P('B3'),P('E4'),P('G4')),.8) for x in(1.5,3.5)]
    hook(0,H[:6],.55);[s.perc(x,'con',.6) for x in(0,1,2,3)];s.boom(0,.7);s.rise(4,3.6,.5);hook(4,H[6:] and [(a-4,n,d) for a,n,d in H[6:]],.7);s.stop(7.6,7.97)
    s.crash(8,.7);eng(8,4,hats=.8);hook(8,H);hook(16,T);eng(24,3,ch=1);hook(24,H,1.,0,1);hook(32,H[:5],1.,0,1);s.stop(34.6,35.96)
    s.crash(36,.9);s.hey(36,.8);eng(36,2,ch=1);hook(36,T,1.1,0,1.2);s.beat(44,1);s.donk(44,P('E2'),1.2);s.organ(44,P('E4'),.9,1.2);s.pluck(44,P('E5'),.9,.6);s.stop(47,48);return s,{}
def B():
    """rave : pounding bass note, big synth stabs in a gated rhythm, sliding synth hook"""
    s=Funk(48,136,2);X=(0,.75,1.5,2.5,3,3.5);CHR=('E4','E4','C4','D4');L=N('0:E5:.7 .75:E5:.7 1.5:G5:.45 2:F#5:.45 2.5:E5:1.4 4:E5:.7 4.75:D5:.7 5.5:B4:.45 6:D5:.45 6.5:E5:1.4');L2=N('0:G5:.7 .75:G5:.7 1.5:A5:.45 2:G5:.45 2.5:E5:1.4 4:F#5:.7 4.75:F#5:.7 5.5:G5:.45 6:F#5:.45 6.5:D5:1.4')
    def stabs(b,bars,g=1.,at=0):
        for i in range(bars):
            n=P(CHR[(at+i)%4]);[s.rstab(b+4*i+x,n,g*(1. if x in(0,2.5) else .8),.26,minor=(at+i)%4<2,echo=0) for x in X]
    def eng(b,bars,at=0,o=(700,700),clap=1.):
        for i in range(bars):
            q=b+4*i;r=P(('E1','E1','C1','D1')[(at+i)%4]);r=r+12 if r<27 else r;s.beat(q,4,1.,clap,1.,hard=1);s.roll16(q,4,r if r<35 else r-12,o[0]*(o[1]/o[0])**(i/bars),o[0]*(o[1]/o[0])**((i+1)/bars),.9,(0,0,0,12,0,0,0,12));[s.sub(q+j+.5,.32,r if r<36 else r-12,.9) for j in range(4)];s.hats(q,4,.5)
    stabs(0,2,.55);s.boom(0,.7);s.rise(3,4.6,1.);s.roll(5,2.5,.1,.7);s.fweet(4,.5);s.stop(7.6,7.97)
    s.crash(8,1.);s.hey(8,.8);eng(8,4,0,(500,1400));stabs(8,4);eng(24,2,0,(1500,2400));stabs(24,3,.8);s.lead(24,L,1.);eng(32,1,2,(2400,2600));s.lead(32,L2[:5],1.);s.siren(32,2.5,.6);s.stop(34.6,35.96)
    s.crash(36,1.2);s.hey(36,1.);eng(36,2,0,(2600,3600));stabs(36,2,.9);s.lead(36,L2,1.15);s.hoover(36,1.4,P('E2'),.9);s.hoover(40,1.4,P('E2'),.9);s.hard(44);s.rstab(44,P('E4'),1.3,.7);s.hoover(44,1.2,P('E2'),1.2);s.stop(47,48);return s,dict(rave=-14.5,hoov=-18.,bass=-12.5,hook=-15.,line=-25.)
def C():
    """funk : slap bass with pops, choppy keys, cowbell, a cheeky sliding hook"""
    s=Funk(48,136,3);BL=((0,0,0,.45),(.75,0,0,.2),(1.5,12,1,.2),(1.75,10,1,.2),(2.5,0,0,.4),(3.25,3,0,.2),(3.5,5,0,.25),(3.75,12,1,.2));BL2=((0,0,0,.45),(.75,0,0,.2),(1.5,12,1,.2),(2,7,0,.3),(2.5,5,0,.3),(3,3,0,.3),(3.5,-2,0,.4))
    L=N('.5:B4:.4 1:D5:.4 1.5:E5:.9 3:D5:.4 3.5:B4:.4 4.5:A4:.4 5:B4:.4 5.5:G4:.4 6:E4:1.2');L2=N('.5:B4:.4 1:D5:.4 1.5:E5:.9 3:G5:.4 3.5:E5:.4 4.5:D5:.4 5:E5:.4 5.5:D5:.4 6:B4:.4 6.5:A4:.4 7:G4:.7')
    def eng(b,bars,clap=1.,cow=0,keys=1.,at=0):
        for i in range(bars):
            q=b+4*i;k=(0,0,5,0)[(at+i)%4];s.beat(q,4,.95,clap,.9);s.kick(q+2.75,.6)
            for x,n,p,d in(BL if i%2==0 else BL2):s.slap(q+x,P('E1')+12*(p==0)*0+n+k+12*p,1.,d*1.1,p);(not p) and s.sub(q+x,d*.8,P('E1')+k+(n if n<8 else n-12),.7)
            if keys:
                for x,u in((.5,0),(.75,1),(1.25,0),(2.25,1),(2.5,0),(3.,0),(3.25,1)):s.clav(q+x,[P(z)+k for z in('G3','D4','E4')],keys*(.6 if u else 1.),.14,u)
            if cow:[s.perc(q+x,'cow',.55*cow,.4) for x in(0,1,2,2.5,3)]
            [s.perc(q+j/4,'sha',(.2,.1,.32,.14)[j%4],.5) for j in range(16)]
    for i in(0,4):
        for x,n,p,d in(BL if i==0 else BL2):s.slap(i+x,P('E1')+n+12*p,.8,d,p)
    [s.clap(x,.5) for x in(1,3,5,7)];s.roll(6.5,1,.1,.6);s.stop(7.6,7.97)
    s.crash(8,.7);eng(8,4);s.lead(8,L,.9);s.lead(16,L2,.9);eng(24,3,cow=1);s.lead(24,L,1.);s.lead(32,L2[:3],1.);s.stop(34.6,35.96)
    s.crash(36,.9);s.hey(36,.8);eng(36,2,cow=1.1);s.lead(36,L2,1.1);[s.pluck(36+a,n,d,.45,0,2600) for a,n,d in L2];s.beat(44,1);s.slap(44,P('E1'),1.2,.8);s.sub(44,.8,P('E1'),1.);s.clav(44,[P('G3'),P('D4'),P('E4'),P('G4')],1.5,.4);s.stop(47,48);return s,dict(hook=-14.5,donk=-11.5,chop=-16.5,bass=-15.)
if __name__=='__main__':s,v=dict(a=A,b=B,c=C)[sys.argv[1]]();s.mix(sys.argv[2],auto=((0,.55),(7.9,.7),(8,1.),(35.9,1.),(36,1.07),(48,1.07)),lv={**FLV,**v},drive=.72)
