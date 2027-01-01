"""mix.py out.wav : the song carries it. effects only where you can see them happen, and never on top of a cup"""
import sys,os;D=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[D,D+'/../../kit/music'];import plan;from mixkit import *
m=Mix(plan,D+'/song.wav');S,put,cheer,run=m.S,m.put,m.cheer,m.run;r=rate
cheer(0,1.7,.22);[put(r(m.wh,1.4+.2*i),.15+.4*i,.18,(-1)**i*.5) for i in range(4)];cheer(S('h2'),1.75,.55);run(S('h2'),1.7,.5,13);[put(r(m.thud,2.2),S('h3')+.10+.19*i,.28+.05*(i%2),.5-.12*i) for i in range(6)];put(m.gulp,S('h3')+1.3,.35)
put(m.gulp,S('s1')+.95,.35);put(r(m.sniff,1.),S('s1')+1.3,.3);put(m.ding,S('s2',2),.55);put(r(m.flip,1.),S('s2',2)+.03,.4);put(r(m.flip,1.1),S('s3')+.03,.3);put(m.sta,S('s3',2),.55)
cheer(S('s4')+.1,1.6,.35);put(m.gulp,S('s5')+.5,.3);[put(r(m.pap,1.6+.1*i),S('s6')+.1+.2*i,.25,(-1)**i*.4) for i in range(8)];put(r(m.gasp,1.1),S('s6',2),.3);put(m.pour,S('s7'),.45,d=1.7,fo=.2)
run(S('s8'),.75,.45,9,1.2);put(r(m.slurp,1.3),S('s8',2)+.02,.55,d=.35);run(S('s9'),.7,.4,10,1.3);put(r(m.wh,.9),S('s9',2)-.25,.45);put(r(m.steel,1.6),S('s9',2),.22,d=.5);cheer(S('s9',2),.8,.45);put(r(m.slurp,.6),S('s10',2),.35,d=.5);cheer(S('s10',2),.85,.45)
[put(r(m.boom,2.2+.3*(i%3)),S('s11')+.07+.11*i,.38,(-1)**i*.5,d=.14) for i in range(7)];put(m.gasp,S('s11',2)+.25,.45)
cheer(S('s12'),1.75,.55);put(m.ding,S('s12',2),.4);cheer(S('s13',2),.85,.45);put(r(m.pap,1.4),S('s14',2)-.03,.5);put(r(m.gasp,1.2),S('s14',2)+.15,.45);put(r(m.wh,1.1),S('s15')+.05,.4);put(r(m.thud,.7),S('s15')+.42,.9);cheer(S('s15',2),.5,.35)
run(S('s16'),1.7,.55,14);[m.clank(S('s16')+.2+.4*i,.18,2.2+.2*i,(-1)**i*.4) for i in range(4)];run(S('s17'),1.7,.55,15,.9);cheer(S('s17'),1.7,.6);[m.clank(S('s17')+.25+.4444*i,.35,.9+.1*i,(-1)**i*.4) for i in range(3)];cheer(S('s18'),1.7,.7)
m.crowd(S('s19')+.2,4.2,.10,60);[put(r(m.thud,2.6),S('s19')+1.0+.22*i,.40,(-.4,0,.4)[i]) for i in range(3)];[put(r(m.latch,.9),S('s19')+1.05+.22*i,.25,(-.4,0,.4)[i]) for i in range(3)]
cheer(S('s20'),1.75,.65);[(put(r(m.cr,1.2+.1*i),S('s20')+.1+.4444*i,.4,(-1)**i*.3,d=.35),m.clank(S('s20')+.12+.4444*i,.4,.8+.1*i)) for i in range(4)];put(r(m.wh,.8),S('s21',2)-.5,.45);put(m.cr,S('s21',2),.75,d=.5);m.clank(S('s21',2),.6,.7);[m.tone(S('s21',2)+.1+.13*i,1500+200*(i%2),1700,.12,.12,(-1)**i*.3) for i in range(5)]
put(r(m.thud,.6),S('s22')+.05,.6);put(r(m.gasp,.8),S('s22',2)+.05,.45);m.crowd(S('s22',2),.8,.3);[put(r(m.flip,1.6),S('s23',2)-.16+.05*i,.45) for i in range(3)];put(m.sta,S('s23',2),.7);put(r(m.pap,.8),S('s24')+.03,.4);cheer(S('s24'),1.7,.45);run(S('s24'),1.7,.35,9)
[put(r(m.thud,2.0+.1*i),S('s25')+.10+.11*i,.22,(-1)**i*.3) for i in range(7)];put(m.reg,S('s25',2)-.03,.55,d=.9);put(r(m.sta,1.),S('s26')+.02,.15);cheer(S('s26',2),.8,.6);m.clank(S('s26',2),.5,.6);[put(r(m.flip,2.0),S('s27')+.063*i,.22) for i in range(13)];put(m.ding,S('s27',2),.5)
put(r(m.gav,1.),S('s28',2),.6);m.crowd(S('s29'),.8,.2);put(r(m.groan,1.8),S('s29',2)+.2,.10,d=.4);put(r(m.gulp,.9),S('s30')+.55,.45);put(r(m.slurp,1.2),S('s30')+1.05,.25,d=.3);put(r(m.groan,1.5),S('s30')+1.5,.15,d=.4)
m.finish(sys.argv[1],D,main=16,hookg=.95)
