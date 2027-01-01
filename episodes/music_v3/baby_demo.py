"""baby_demo.py out : 50 s. stadium band x 90s rave. filtered tease, drop at 0:05, a layer every 4 bars, dead stop, drumline break while the rave synth opens up, everything back up three"""
import sys,os;D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D+'/../../kit/music');from rave import *
K=3;s=Rave(113,136,5);R=lambda q:[(int(a),P(n),float(l)) for a,n,l in(x.split(':') for x in q.split())]
RIFF=[R('0:E3:2 3:G3:2 6:A3:1.5 8:A#3:1.5 10:B3:2.5'),R('0:E3:2 3:G3:2 6:A3:1.5 8:G3:1.5 10:E3:2.5'),R('0:E3:2 3:G3:2 6:A3:1.5 8:A#3:1.5 10:B3:2.5'),R('0:B3:1 2:B3:1 3:D4:3 6:B3:1.5 8:A3:1.5 10:G3:1.5 12:E3:3')]
ROOT=[P('E1'),P('E1'),P('E1'),P('G1')];CH=[('G4','B4','E5'),('G4','B4','E5'),('G4','B4','E5'),('B4','D5','G5')];C=lambda m:[P(x) for x in CH[m]]
GR='..-.X.-x..-.X.xx';GR2='..-.X.xX.xX.Xxzz';GR3='X.-.X.xx.-X.X.zz';TN='0..3..6.0.3.6.73'
def sec(b,bars,k=0,hv=0,st=0,rs=0,ten=0,cl=0,hy=0,gr=GR,o=(450,450),six=1,low=1.,big=0):
    for i in range(bars):
        q=b+4*i;m=i%4;f=lambda x:o[0]*(o[1]/o[0])**(x/bars);s.party(q,ROOT[m]+k,o0=f(i),o1=f(i+1),extra=(2.75,3.5) if i%2 else (3.5,),six=six,rave=1.);s.line(q,1,gr if m<3 else GR2,1.,TN if ten else None);s.low(q,RIFF[m],low,k)
        if hv:s.rhoover(q,RIFF[m],hv,k-12,cut=min(6000,1500+f(i)*1.6))
        if st:
            s.stab(q+3.5,C(m),.3,st,k,fall=(m%2==0))
            if big and m%2:s.stab(q+1,C(m),.2,st*.9,k);s.stab(q+1.25,C(m),.2,st*.9,k)
        if rs:
            for x in((1.5,2.25) if m%2==0 else (1.5,2.25,2.75)):s.rstab(q+x,P('E4')+(0,0,0,3)[m]+k,rs)
        if cl:s.clap(q+1,cl);s.clap(q+3,cl)
        if hy and m%2==0:s.hey(q+3,hy)
def riff_f(b,m,c,g,k=0):s.rhoover(b,RIFF[m],g,k-12,cut=c)
# 0 : the riff behind a closed door, door opens. one big drum. sticks. whistle
s.boom(0,1.);s.crash(0,.5)
for i in range(3):riff_f(4*i,(0,1,2)[i],(420,800,2000)[i],1.1)
s.roll16(0,11.5,P('E1'),160,1500,.8);s.line(2,1,'-.--x.--x-x-X.x.',.6);s.line(6,1,'x-x-x.x-',.7);s.fweet(8,.55);s.roll(8,3.45,.12,1.);s.rise(6,5.5,1.);s.stop(11.5,11.97)
# 12 : drop. 28 : trumpets, rave stabs, claps. 44 : full
s.crash(12,1.4);s.hey(12,1.3);sec(12,4,hv=.75,o=(420,900),six=0);s.roll(27,1,.3,.9);s.rise(24,4,.6)
s.crash(28,1.1);sec(28,4,hv=.8,st=1.,rs=.8,cl=1.,hy=.9,ten=1,o=(700,1600));s.roll(43,1,.3,1.)
s.crash(44,1.3);s.hey(44,1.1);sec(44,3,hv=1.,st=1.1,rs=1.,cl=1.1,hy=1.,ten=1,gr=GR3,o=(1400,2600),big=1);s.crash(56,.9);s.stab(56,C(0),.5,1.3,0,fall=1);s.rstab(56,P('E4'),1.3,.4,echo=0);s.boom(56,1.);s.stop(57.1,59.9)
# 60 : drumline alone, the crowd whistles, and the synth opens from nothing to wide open
LN=('X..xX..xX.X.X.xx','X..X..X.X.xxX...');TT=('0.3.6.3.0.0.7.7.','..0...6.3.6.3...')
for i in range(6):
    q=60+4*i;s.line(q,1,LN[i%2] if i<5 else 'X.xX.xX.X.X.XXXX',1.,TT[i%2] if i<5 else '0..3..6..0..3367',n=6);[s.hit(q+x,'bd1',.9,0,2,bus='kick') for x in((0,1,2,2.5,3) if i%2==0 else (0,1.5,2))]
    if i>=1:s.roll16(q,4,P('E1'),150*2.1**(i-1),150*2.1**i,.95)
    if i>=3:riff_f(q,i%4 if i<5 else 3,(700,1300,2600)[i-3],.9)
    if i in(1,3):s.hey(q+3,1.2);s.hey(q+3.5,.9);
    if i in(0,2):s.fweet(q+2,.7)
    if i>=4:[s.clap(q+x,.6+.1*i) for x in((0,1,2,3) if i==4 else (0,.5,1,1.5,2,2.25,2.5,2.75,3,3.25))]
s.rise(72,11.5,1.5);s.siren(80,3.5,1.);s.roll(82,1.5,.3,1.);s.stop(83.55,83.97)
# 84 : everything
s.crash(84,1.6);s.boom(84,.7);s.hey(84,1.5);sec(84,4,K,hv=1.15,st=1.2,rs=1.1,cl=1.2,hy=1.1,ten=1,gr=GR3,o=(2000,3600),big=1);s.crash(92,1.);s.roll(99,1,.4,1.)
s.crash(100,1.4);s.hey(100,1.2);sec(100,2,K,hv=1.2,st=1.2,rs=1.1,cl=1.2,ten=1,gr=GR3,o=(3200,4200),big=1);s.fweet(104,.8)
s.stab(108,C(0),.9,1.5,K,fall=1);s.rstab(108,P('E4')+K,1.4,.6,echo=1);s.hoover(108,.9,P('E2')+K,1.3);s.boom(108,1.2);s.crash(108,1.5);s.hey(108,1.5);s.stop(112.5,113)
AUTO=((0,.55),(8,.55),(11.9,.85),(12,1.),(43.9,1.),(44,1.05),(59.9,1.05),(60,.80),(75,.86),(83.9,1.),(84,1.08),(113,1.08))
LV=dict(kick=-13.5,bass=-11,line=-20.5,rave=-18.5,hoov=-17.5,brass=-11.5,high=-15.5)    # the balance that kept the brass on top and the bounce in
if __name__=='__main__':s.mix(sys.argv[1],auto=AUTO,lv=LV,drive=.72)
