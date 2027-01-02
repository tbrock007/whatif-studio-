"""mix.py out.wav : the blocks carry it. the money stamp is the drum from 68 to 76 (1, 2, 4 a beat), everything else only marks what you can see"""
import sys,os;D=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[D,D+'/../../kit/music'];import plan;from mixkit import *
m=Mix(plan,D+'/song.wav');S,put,cheer,run=m.S,m.put,m.cheer,m.run;r=rate
gasp=lambda t,g=.3,k=1.,pan=0:put(r(m.gasp,k),t,g,pan);cane=lambda t,g=.4:(put(r(m.gav,1.5),t,g),put(r(m.thud,1.8),t,g*.5))
# hook
[put(r(m.step,1.3),S('h1')+.05+.10*i,.35,(-1)**i*.5) for i in range(2)];cane(S('h1',2),.35);put(r(m.pap,1.),S('h2')+.22,.6);gasp(S('h2')+.40,.35,1.1,.4);put(r(m.wh,1.1),S('h3')+.02,.3);put(r(m.wh,1.5),S('h4')+.02,.35);put(m.sta,S('h4')+.14,.7);put(r(m.pap,.9),S('h4')+.16,.5);gasp(S('h4')+1.25,.3,1.2,.4)
# orders
[cane(S('s1',i),.5) for i in range(1,4)];put(m.reg,S('s2')+.02,.3,d=.6);[put(r(m.thud,1.2+.1*i),S('s2',2)+.04+.07*i,.45,(-1)**i*.5) for i in range(6)];hz=np.convolve(rg.normal(0,1,int(.9*SR)),np.ones(5)/5,'same');put(hz/abs(hz).max(),S('s2',2),.20,fo=.3)
put(r(m.pap,1.1),S('s3')+.03,.35);put(r(m.thud,.8),S('s3',2),.8);put(m.sta,S('s3',2)+.02,.7);put(r(m.wh,1.4),S('s4')+.05,.3);put(r(m.pap,1.),S('s4')+.66,.5);put(r(m.glass,1.6),S('s4',2)+.12,.28,d=.3);put(r(m.slurp,1.2),S('s4',2)+.28,.45,d=.5)
put(r(m.wh,1.2),S('s5',2)-.05,.4);gasp(S('s5',2)+.15,.3,.9,.4);put(m.water,S('s6')+.02,.30,d=1.7,fo=.2);[put(r(m.splat,1.5+.1*i),S('s6',2)+.05+.22*i,.22,.3,d=.2) for i in range(3)];put(r(m.pap,1.3),S('s7')+.05,.3);put(r(m.thud,1.),S('s7',2),.6);put(m.sta,S('s7',2)+.02,.45);put(r(m.pap,1.2),S('s8')+.1,.4);put(r(m.flip,.9),S('s8',2)+.02,.35);put(m.sniff,S('s8',2)+.36,.45)
# arrest
run(S('s9'),.7,.5,8);m.clank(S('s9',2),.6,1.6,.3);m.clank(S('s9',2)+.07,.4,2.1,.3);gasp(S('s9',2)+.12,.45,.9,-.3);cheer(S('s10'),1.75,.6);[put(r(m.thud,1.3),S('s10',i),.4,(-1)**i*.3) for i in range(4)];put(r(m.gav,.9),S('s11')+.02,.5);gasp(S('s11',2)+.1,.3,.75,.4);put(r(m.groan,1.6),S('s11',2)+.05,.25,d=.5)
[put(r(m.step,.9+.05*i),S('s12',.5*i),.75,(-1)**i*.5) for i in range(1,5)];[put(r(m.thud,1.7),S('s12',.5*i),.4,(-1)**i*.4) for i in range(1,5)];[put(r(m.pap,2.0),S('s13')+.15+.13*i,.22,.3) for i in range(5)];put(m.sta,S('s13',2)+.10,.9);put(m.ding,S('s13',2)+.02,.3)
# the stamp : 1, 1, 2, 2, then 4 a beat
for b,g in [(0,1.),(1,1.),(2,.9),(2.5,.9),(3,.9),(3.5,.9)]+[(4+.25*i,(.95,.5,.72,.5)[i%4]) for i in range(16)]:put(m.sta,S('s14',b),1.15*g);put(r(m.thud,1.15),S('s14',b),.75*g)
cheer(S('s15',2),.85,.45);[put(r(m.reg,1.4),S('s15',b),.25,d=.4) for b in(0,2)];put(r(m.wh,1.1),S('s16')+.05,.35);[m.tone(S('s16',2)+.055*i,700+90*i,720+90*i,.09,.10,-.6+.09*i) for i in range(13)]
# nobody builds it, one problem
w=np.convolve(rg.normal(0,1,int(7.2*SR)),np.ones(70)/70,'same');w*=.6+.4*np.sin(np.arange(len(w))/SR*1.9);put(w/abs(w).max(),S('s17',1.95),.16,fo=.5);[m.tone(S('s17',2)+.25+.28*i,1500-120*i,1050,.16,.14,.5) for i in range(2)];put(r(m.groan,1.9),S('s18',4.2),.16,d=.6);put(r(m.step,.8),S('s18',9.5),.25)
# the end of him
m.clank(S('s19',2)+.02,.35,2.6,.1);m.clank(S('s19',2)+.10,.22,3.0,.1);rn=rg.normal(0,1,int(1.78*SR));rn=np.convolve(rn,np.ones(3)/3,'same');put(rn/abs(rn).max(),S('s20'),.20,fo=.15);put(r(m.ding,.35),S('s20')+.02,.6);put(r(m.ding,.35),S('s20',2)+.02,.5)
[(m.clank(S('s21',b),.45,2.5+.2*i,(-.4,0,.4,-.2,.2)[i]),m.clank(S('s21',b)+.09,.2,2.9+.2*i,0)) for i,b in enumerate((0,1,2,2.5,3))];[put(r(m.step,.9),S('s22',2)+.05+.24*i,.5,.4) for i in range(3)]
# everybody
cheer(S('s23'),3.4,.50);run(S('s23'),1.7,.35,16,.9);[m.clank(S('s24',b),.25,2.4,(-1)**b*.3) for b in(0,1)];put(r(m.thud,.9),S('s24',2),.5);put(r(m.wh,1.4),S('s25')+.0,.3);put(m.sta,S('s25')+.03,.6);put(r(m.flip,.8),S('s25',2),.5)
[put(r(m.flip,1.7),S('s26')+.70+.05*i,.28) for i in range(4)];[m.tone(S('s26')+.1+.3*i,1500-100*i,1050,.16,.12,-.5) for i in range(2)];put(m.sta,S('s26',2),1.);put(r(m.thud,.7),S('s26',2),.9)
[(put(r(m.thud,.7),S('s27',b),.7),m.clank(S('s27',b),.5,.6)) for b in(0,.5,1)];cheer(S('s27',2),1.7,.45);m.crowd(S('s28'),1.7,.12,50);put(m.sniff,S('s28',2)+.1,.3);cane(S('s28',5),.5);cane(S('s28',6),.5);cheer(S('s28',4),1.2,.35);put(r(m.groan,1.5),S('s28',4)+.5,.2,d=.5)
# Brock, Jan 2 2027 : "the music is good, increase the volume". song up everywhere, most where it was quiet
HG,MG,QG,DR=[float(x) for x in os.environ.get('LV','1.8,1.3,1.7,1.25').split(',')]
bt=np.arange(m.N)/SR/plan.B;m.mix*=np.interp(bt,[0,15.9,16,95.9,96,111.8,112,144],[HG,HG,MG,MG,QG,QG,MG,MG])[:,None]
m.finish(sys.argv[1],D,vo=(('n1',.80),('n2',.86)),main=16,hookg=.95,drive=DR)
subprocess.run(['ffmpeg','-y','-v','error','-i',sys.argv[1],'-af','aresample=192000,alimiter=limit=0.69:attack=3:release=50:level=false,aresample=48000','-ar','48000','/tmp/_lim.wav'],check=True);os.replace('/tmp/_lim.wav',sys.argv[1])
