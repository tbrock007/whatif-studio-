"""mix.py out.wav : feet and song do the work, effects only mark what you can see"""
import sys,os;D=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[D,D+'/../../kit/music'];import plan;from mixkit import *
m=Mix(plan,D+'/song.wav');S,put,cheer,run=m.S,m.put,m.cheer,m.run;r=rate
def cluck(t,g=.25,k=1.,pan=0):
    for i,(a,b,d) in enumerate(((520,420,.06),(560,430,.06),(700,980,.16))):m.tone(t+.12*i,a*k,b*k,d,g,pan)
def gasp(t,g=.3,k=1.,pan=0):put(r(m.gasp,k),t,g,pan)
[gasp(.2+.55*i,.30,.9+.1*(i%3),(-1)**i*.4) for i in range(8)]
hz=np.convolve(rg.normal(0,1,int(2.6*SR)),np.ones(40)/40,'same');put(hz/abs(hz).max(),S('s1'),.14,fo=.4);cluck(S('s1')+.25,.34,1.,.3);cluck(S('s1')+.95,.26,1.2,-.3);cluck(S('s1')+1.5,.3,.95,.1)
put(r(m.groan,1.5),S('s2')+.05,.30,d=.6);[put(r(m.step,1.),S('s2')+.25+.28*i,.5,(-1)**i*.2) for i in range(2)];gasp(S('s2',2)+.4,.3,1.3,-.5)
[gasp(S('s3',2)+.1+.3*i,.35,.8,-.4) for i in range(2)];put(r(m.thud,1.1),S('s3',2)+.02,.55,-.4);[put(r(m.flip,1.5),S('s4')+.222*i,.35) for i in range(6)]
gasp(S('s5')+.05,.35,1.1);[put(r(m.wh,1.6),S('s5')+.4444*i-.05,.25,(-.4,.4,-.2)[i]) for i in range(3)];[gasp(S('s7')+.2+.5*i,.3,.9+.1*i,(-1)**i*.4) for i in range(3)];cheer(S('s8')+.2,1.5,.35);put(r(m.thud,.6),S('s9')+1.0,1.0,.3);gasp(S('s9')+1.08,.45,1.1)
put(r(m.pap,1.),S('s10')+.05,.25);gasp(S('s10')+.35,.3,.8);put(m.sniff,S('s10',2)+.3,.4,.3);put(m.ding,S('s11',2),.45);put(r(m.pap,.9),S('s11',2)+.02,.45)
[put(r(m.gav,1.1+.1*(i%2)),S('s12')+.02+(.333*(i%2)+.889*(i//2)),.55,(-1)**i*.4) for i in range(4)];put(r(m.cr,1.6),S('s12')+.02,.3,d=.3);cheer(S('s13'),1.7,.30);cheer(S('s14',2),.85,.30);[put(r(m.reg,1.5),S('s14',2)+.02,.3,d=.5)]
cheer(S('s15'),.85,.30);gasp(S('s15',2)+.05,.45,1.1);cheer(S('s16'),1.7,.5);put(r(m.ding,.35),S('s17'),.5);put(r(m.ding,.35),S('s17',2),.5);[gasp(S('s18')+5.35-.5,.25,.8,.2)];put(m.gulp,S('s18')+4.35,.45,.2)
put(m.sta,S('s19',2),.8);put(r(m.pap,.8),S('s19',2)+.02,.5);[gasp(S('s19',2)+.35+.1*i,.25,1.+.15*i,(-1)**i*.4) for i in range(3)];put(m.sniff,S('s20',2)+.3,.35,-.4);put(r(m.gulp,1.2),S('s20')+.9,.2,.3)
[put(r(m.groan,1.7+.2*(i%2)),S('s21')+.1+.4*i,.22,d=.3) for i in range(4)];[put(r(m.step,1.5),S('s22')+.15*i,.5,-.4) for i in range(11)];put(r(m.groan,1.5),S('s22')+.6,.2,d=.5);put(r(m.pap,.9),S('s23')+.3,.3);[m.tone(S('s23',2)+.06*i,1200+250*i,1300+250*i,.5,.14,(-1)**i*.3) for i in range(4)];put(r(m.ding,1.2),S('s23',2),.35)
[gasp(S('s24',2)+.45+.35*i,.35,.75,(-1)**i*.3) for i in range(3)];put(r(m.sta,1.3),S('s25')+.02,.2);[put(r(m.pap,2.2),S('s25')+.3+.12*i,.2,.3) for i in range(4)];m.clank(S('s26',2),.35,1.6);gasp(S('s26',2)+.1,.4,1.2);put(r(m.pap,1.2),S('s27')+.1,.25);cheer(S('s27',2),.85,.5)
put(m.sniff,S('s28')+.45,.35);put(r(m.slurp,1.4),S('s28',2)+.3,.2,d=.3);m.crowd(S('s29'),1.7,.10,50);put(r(m.glass,1.3),S('s29')+.6,.2,-.4,d=.3);put(r(m.glass,1.5),S('s29')+1.2,.18,.4,d=.3);cheer(S('s29',4),1.5,.30)
m.finish(sys.argv[1],D,main=14,hookg=.95)
