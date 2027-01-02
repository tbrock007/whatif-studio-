"""mix.py out.wav : the blocks carry it, running feet are the drum, effects only mark what you can see. louder since Jan 2 2027 (Brock)"""
import sys,os;D=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[D,D+'/../../kit/music'];import plan;from mixkit import *
m=Mix(plan,D+'/song.wav',fxg=.42);S,put,cheer,run=m.S,m.put,m.cheer,m.run;r=rate
gasp=lambda t,g=.3,k=1.,pan=0:put(r(m.gasp,k),t,g,pan)
def feet(k,b0,b1,step=1.,g=.8,pan=.25):
    b=b0;i=0
    while b<b1-.01:put(r(m.step,1.+.06*(i%3)),S(k,b),g,(-1)**i*pan);put(r(m.thud,1.9),S(k,b),g*.45,(-1)**i*pan);b+=step;i+=1
def bark(t,g=.5,k=1.,pan=0):
    n=int(.13*SR);x=np.arange(n)/SR;f=(520-2600*x)*k;y=np.tanh(3*np.sin(2*np.pi*np.cumsum(f)/SR))*np.exp(-x*22)+.5*rg.normal(0,1,n)*np.exp(-x*38);y=np.convolve(y,np.ones(5)/5,'same');put(y/abs(y).max(),t,g,pan)
def motor(t,d,g,a=1.,b=1.):
    n=int(d*SR);x=np.arange(n)/SR;f=np.linspace(13*a,13*b,n);p=np.cumsum(f)/SR;e=np.exp(-((p%1)*5));y=e*(np.sin(2*np.pi*78*x)+.6*np.sin(2*np.pi*141*x)+.5*np.convolve(rg.normal(0,1,n),np.ones(9)/9,'same')*3);put(y/abs(y).max(),t,g,fo=.08)
horn=lambda t,g=.4:[m.tone(t+d,f,f*.98,.16,g,0) for d,f in((0,392),(0,494),(.2,392),(.2,494))]
# hook
motor(0,1.75,.34);horn(.28,.30);cheer(S('h2'),1.7,.42);put(r(m.wh,1.3),S('h2')+.25,.3);motor(S('h3'),.88,.34);[bark(S('h4')+.05+.24*i,.34,1.+.15*(i%2),(-1)**i*.5) for i in range(5)];feet('h4',0,6,.5,.45)
# start
put(r(m.boom,1.7),S('s1',2),.75,d=.35);feet('s1',2,4,.25,.55,.5);cheer(S('s1')+.1,1.6,.30);feet('s2',0,4,1,.75);[put(r(m.wh,.8+.1*i),S('s2',2)+.06*i,.28,(-1)**i*.5) for i in range(3)];gasp(S('s2',2)+.35,.3,.85)
put(r(m.groan,1.7),S('s3')+.05,.2,d=.5);m.clank(S('s3')+.1,.25,1.2);put(m.sta,S('s3',2),.9);put(r(m.thud,.8),S('s3',2),.6);put(r(m.glass,1.6),S('s4')+.2,.25,d=.3);put(m.gulp,S('s4',2)+.10,.6);put(r(m.gulp,1.1),S('s4',2)+.42,.5)
# cuba
cheer(S('s5'),.8,.25);put(r(m.flip,.9),S('s5',2),.4);[m.clank(S('s6',.5*i),.34,3.0+.3*(i%2),.2) for i in range(5)];put(r(m.pap,.7),S('s6',2)+.02,.7);put(r(m.thud,1.4),S('s6',2)+.16,.4);cheer(S('s6',2),.8,.28);put(r(m.pap,1.8),S('s7')+.3,.3)
bt_=rd(P+'/agent_ep1_sfx/sfx/bite.mp3');bt_=bt_/abs(bt_).max();put(bt_[:int(.5*SR)],S('s7',2)+.02,.6);gasp(S('s7',3),.35,.8);put(r(m.groan,2.2),S('s8')+.05,.35,d=.7);put(r(m.thud,.8),S('s8',2)+.0,.8);put(m.snore,S('s8',2)+.18,.55,d=.68,fo=.1);[put(r(m.step,1.3),S('s8',2)+.25+.16*i,.22,-.5+.25*i) for i in range(4)]
# dogs
feet('s9',0,2,1,.6);feet('s9',2,4,.5,.75);feet('s10',0,4,.5,.75);[bark(S('s9',.9)+.17*i+.03*(i%3),.55,(1.,1.25,.85)[i%3],(-.5,.5,.1)[i%3]) for i in range(8)];[bark(S('s10')+.2*i+.02*(i%2),.50,(1.,.85)[i%2],.5) for i in range(8)];gasp(S('s9',2)+.05,.4,1.3);put(r(m.thud,1.),S('s10',2),.4)
# the car
feet('s11',0,2,1,.8);gasp(S('s11',2)+.02,.5,.9);put(r(m.groan,1.8),S('s11',2)+.05,.25,d=.5);motor(S('s12')-.1,.9,.40,1.5,.7);horn(S('s12',1),.35);put(r(m.latch,.9),S('s12',2)-.05,.6);put(r(m.thud,1.2),S('s12',2),.6);motor(S('s12',2),.9,.42,.8,1.5);motor(S('s13'),1.78,.42,1.5,1.7);[put(r(m.ding,1.+.04*i),S('s13')+.111*i,.16) for i in range(11)];horn(S('s13',2),.35)
motor(S('s14'),.84,.55,1.4,.35);[put(r(m.boom,2.6+.3*i),S('s14')+a,.45,(-1)**i*.3,d=.16) for i,a in enumerate((.12,.38,.62))];m.clank(S('s14',2),.7,.7);put(m.cr,S('s14',2)+.02,.6,d=.5);[m.clank(S('s14',2)+.35+.13*i,.35-.06*i,1.1,.2) for i in range(4)]
# first place
feet('s15',0,2,1,.8);feet('s15',2,4,.5,.6);cheer(S('s15',2),.95,.65);put(r(m.wh,1.2),S('s15',2)-.05,.35);cheer(S('s16'),1.7,.28);put(r(m.sta,1.5),S('s16',2),.8);put(r(m.wh,1.8),S('s16',2)+.02,.3);gasp(S('s17')+.35,.45,1.1,.4);put(r(m.flip,.9),S('s17',2)+.02,.3);put(m.sniff,S('s17',2)+.45,.45)
w=np.convolve(rg.normal(0,1,int(6.2*SR)),np.ones(70)/70,'same');w*=.6+.4*np.sin(np.arange(len(w))/SR*1.9);put(w/abs(w).max(),S('s17',2),.15,fo=.5);feet('s18',0,5,1,.35);put(r(m.glass,1.2),S('s18')+3.05,.35,d=.4)
# poison
put(m.pour,S('s19')+.25,.5,d=.6,fo=.1);put(r(m.pap,2.4),S('s19',2)+.05,.5);put(r(m.splat,1.4),S('s19',2)+.16,.45,d=.3);[m.clank(S('s19',2)+.35+.13*i,.16,2.8) for i in range(4)];put(m.gulp,S('s20')+.10,.6);put(r(m.gulp,1.05),S('s20')+.45,.5);put(r(m.gulp,.9),S('s20',2)+.02,.65);gasp(S('s20',2)+.35,.5,1.3)
feet('s21',0,2,1,.5);[m.tone(S('s21',2)+.07*i,500+140*((i*5)%7),640+140*((i*3)%7),.22,.13,(-1)**i*.5) for i in range(12)];feet('s22',0,4,1,.5);put(r(m.flip,.8),S('s22',2),.45);gasp(S('s22',2)+.08,.45,1.15)
# carried
cheer(S('s23'),3.4,.62);feet('s23',0,8,.5,.55);put(r(m.wh,1.1),S('s23',4.6),.35);put(m.sta,S('s24'),.6);m.clank(S('s24')+.03,.35,2.5);cheer(S('s24'),.85,.35);put(r(m.thud,.9),S('s24',2),.4);put(r(m.gasp,.8),S('s25')+.02,.35);cheer(S('s25',2),.85,.5);put(bt_[:int(.3*SR)],S('s25',2)+.3,.4);[bark(S('s26')+.2*i,.5,1.+.2*(i%2),(-1)**i*.5) for i in range(4)];feet('s26',0,2,.5,.5);cheer(S('s26',2),.85,.45);bark(S('s26',3.2),.35,1.3,-.4)
[m.tone(S('s27')+.15+.3*i,1500-100*i,1050,.16,.12,.5) for i in range(2)];m.clank(S('s27',1),.15,.9,.5);put(r(m.flip,.9),S('s27',2),.6);put(m.sta,S('s27',2)+.02,.6);put(r(m.step,1.),S('s27',3),.6);put(r(m.step,1.1),S('s27',3.5),.7)
feet('s29',0,4,.5,.7);cheer(S('s29',.8),1.4,.60);feet('s28',0,4,1,.7);gasp(S('s28',1)+.1,.3,.9);horn(S('s28',4)+.05,.45);motor(S('s28',4),1.5,.40,1.3,1.5)
HG,MG,QG,DR=[float(x) for x in os.environ.get('LV','1.8,1.3,1.7,1.25').split(',')]
bt=np.arange(m.N)/SR/plan.B;m.mix*=np.interp(bt,[0,15.9,16,95.9,96,111.8,112,148],[HG,HG,MG,MG,QG,QG,MG,MG])[:,None]
m.finish(sys.argv[1],D,vo=(('n1',.80),('n2',.86)),main=16,hookg=.95,drive=DR)
subprocess.run(['ffmpeg','-y','-v','error','-i',sys.argv[1],'-af','aresample=192000,alimiter=limit=0.69:attack=3:release=50:level=false,aresample=48000','-ar','48000','/tmp/_lim.wav'],check=True);os.replace('/tmp/_lim.wav',sys.argv[1])
