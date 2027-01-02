"""mix.py out.wav [fx] : with our own score, or `fx` for the effects alone, to post with the real trending sound added in the app"""
import sys,os;D=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[D,D+'/../../kit/music'];import plan;from mixkit import *
FX=len(sys.argv)>2
if FX:sf.write('/tmp/_sil.wav',np.zeros((int(plan.END*SR),2)),SR)
m=Mix(plan,'/tmp/_sil.wav' if FX else D+'/song.wav',fxg=.50);S,put=(lambda k,b=0:(plan.ST[k]+plan.unwarp(k,b))*plan.B),m.put;r=rate
def lowp(y,n):return np.convolve(y,np.ones(n)/n,'same')
def engine(t,d,g=.2,f=86,rough=0,fo=.12):
    x=np.arange(int(d*SR))/SR;y=sum(a*np.sin(2*np.pi*f*k*x*(1+.004*np.sin(x*5.1))+k) for k,a in((1,.8),(1.012,.6),(2,.5),(3,.34),(4.02,.2)));y*=.72+.28*np.sin(2*np.pi*f/4*x);n=lowp(rg.normal(0,1,len(x)),14);y=y/3+n*.9
    if rough:y*=.45+.55*(np.sin(2*np.pi*6.3*x)*np.sin(2*np.pi*2.1*x+1)>-.35)
    y/=abs(y).max();i=int(.05*SR);y[:i]*=np.linspace(0,1,i);put(y,t,g,fo=fo)
def wind(t,d,g=.15,n=30,fo=.3):x=np.arange(int(d*SR))/SR;y=lowp(rg.normal(0,1,len(x)),n)*(.6+.4*np.sin(x*2.3)*np.sin(x*.9+1));y/=abs(y).max();i=int(.08*SR);y[:i]*=np.linspace(0,1,i);put(y,t,g,fo=fo)
def boom(t,g=.5,k=1.,pan=0):put(r(m.boom,k),t,g,pan)
def burst(t,n,g=.3,rt=13,pan=0):
    for i in range(n):x=np.arange(int(.09*SR))/SR;y=(rg.normal(0,1,len(x))*np.exp(-x*60)+1.3*np.sin(2*np.pi*95*x)*np.exp(-x*38));put(y/abs(y).max(),t+i/rt,g*(.85+.15*(i%2)),pan)
def passby(t,d,g,pan0=-.8,pan1=.8,f0=170,f1=95):
    x=np.arange(int(d*SR))/SR;k=1/(1+np.exp((x-d*.5)*18/d));f=f1+(f0-f1)*k;p=2*np.pi*np.cumsum(f)/SR;y=(np.sin(p)+.6*np.sin(2*p)+.4*np.sin(3*p)+lowp(rg.normal(0,1,len(x)),8)*1.6)*np.exp(-((x-d*.5)/(d*.22))**2);y/=abs(y).max();h=len(y)//8
    for i in range(8):q=np.zeros_like(y);q[i*h:(i+1)*h]=y[i*h:(i+1)*h];put(q[i*h:(i+1)*h],t+i*h/SR,g,pan0+(pan1-pan0)*i/7,fo=.0005)
E0=lambda k,b0,b1,g=.16,**a:engine(S(k,b0),S(k,b1)-S(k,b0),g,**a)
# hook
E0('h1',0,1.595,.20,f=112);put(r(m.latch,1.2),S('h1')+.25,.5,.3);wind(S('h2'),1.3,.34,12);put(r(m.groan,1.7),S('h2')+.3,.22,d=.6);passby(S('h3')-.15,1.1,.42,.9,.3);E0('h3',.4,2,.18,f=100)
# the mission
E0('s1',0,4,.20,f=78);[boom(S('s1')+a,g,1.5+.1*i,p) for i,(a,g,p) in enumerate(((.25,.30,.5),(.75,.34,-.6),(1.3,.42,.6),(1.34,.3,-.4),(1.8,.36,.1),(2.1,.34,-.6)))]
E0('s2',0,4,.11,f=78);put(r(m.gulp,1.),S('s2',2)+.25,.5);boom(S('s2',3),.16,1.8,-.5);boom(S("s3")+.0,.8,1.);put(r(m.glass,.9),S('s3')+.05,.75);wind(S('s3')+.1,2.4,.42,10);E0('s3',0,2,.18,f=78);engine(S('s3',2),.9,.34,f=70,rough=1,fo=.7);put(r(m.steel,.8),S('s3',2)+.25,.28,d=.9)
E0('s4',0,4,.16,f=72,rough=0);[burst(S('s4')+a,n,.34,13+i%3,p) for i,(a,n,p) in enumerate(((.05,5,-.6),(.62,4,.6),(1.1,6,-.3),(1.7,5,.5),(2.15,5,-.6)))];[passby(S('s4')+a,.8,.34,p,-p,190+10*i,100) for i,(a,p) in enumerate(((0,-.9),(.6,.9),(1.2,-.9),(1.75,.9)))];[m.clank(S('s4')+.1+.27*i,.22,1.6+.3*(i%3),(-1)**i*.5) for i in range(9)]
wind(S('s5'),1.3,.24,18);put(r(m.groan,1.2),S('s5')+.25,.30,d=.9);x=np.arange(int(2.1*SR))/SR;f=420-190*(x/2.1);y=(np.sin(2*np.pi*np.cumsum(f)/SR)+.4*np.sin(4*np.pi*np.cumsum(f)/SR))*np.linspace(.15,1,len(x))+lowp(rg.normal(0,1,len(x)),10)*1.5*np.linspace(.3,1,len(x));put(y/abs(y).max(),S('s5',2),.46,fo=.05)
put(r(m.gasp,.9),S('s6')+.10,.9);put(r(m.gasp,1.1),S('s6')+.42,.6,-.4);engine(S('s6',1.6),1.6,.34,f=88,fo=.3);wind(S('s6',2),1.3,.30,10);[put(r(m.wh,1.5+.1*i),S('s6',2)+.1+.22*i,.22,(-1)**i*.7) for i in range(5)];wind(S('s7'),1.3,.14,30);put(r(m.gasp,1.2),S('s7')+.78,.45)
# franz
E0('s8',0,4,.20,f=104);put(r(m.wh,.7),S('s8'),.5);E0('s9',0,4,.13,f=104);[(put(m.sta,S('s9',2)+.06+.22*i,.85),put(r(m.thud,1.2),S('s9',2)+.06+.22*i,.5)) for i in(0,1)];E0('s10',0,4,.13,f=104);put(r(m.latch,.9),S('s10',1)+.2,.5,.2);m.clank(S('s10',2)+.05,.6,2.4);m.clank(S('s10',2)+.16,.3,2.9,.2)
E0('s11',0,2,.11,f=104);put(r(m.gasp,1.0),S('s11')+.5,.35);wind(S('s11',2),1.3,.34,12);put(r(m.groan,1.5),S('s11',2)+.35,.2,d=.7);put(r(m.gav,.9),S('s12')+.05,.6);put(r(m.gav,1.),S('s12',1),.5);put(r(m.flip,.6),S('s12',2)+.02,.8);put(r(m.pap,.6),S('s12',2)+.05,.6);wind(S('s12',2),1.3,.20,40)
E0('s13',0,2,.09,f=104);put(r(m.flip,.5),S('s13',2)+.02,.8);put(r(m.pap,.55),S('s13',2)+.05,.6);wind(S('s13',2),1.3,.20,40);E0('s14',0,2,.20,f=92);E0('s14',2,4,.11,f=70);put(r(m.gasp,1.1),S('s14',2)+.15,.35,-.3);put(r(m.steel,1.5),S('s14',2)+.1,.14,d=.5)
E0('s15',0,2,.19,f=92,fo=.5);wind(S('s15',2)-.1,1.45,.20,44,.3);put(r(m.pap,1.5),S('s15',2)+.34,.24)
# home
passby(S('s16')-.05,1.5,.55,.3,.95,200,90);E0('s16',0,2,.15,f=76);engine(S('s16',2),1.35,.20,f=70,rough=1);put(m.water,S('s16',2),.20,d=1.3,fo=.2);put(r(m.steel,1.3),S('s17')+.38,.34,-.3,d=.35);put(r(m.steel,1.4),S('s17')+.44,.30,.3,d=.35);put(r(m.thud,.7),S('s17')+.38,.9);engine(S('s17'),1.3,.20,f=64,rough=1,fo=.5);m.cheer(S('s17')+.55,1.0,.45);put(r(m.groan,1.5),S('s17',2)+.4,.14,d=.5)
put(r(m.flip,.9),S('s18')+.38,.6);[put(r(m.flip,1.5),S('s18')+.60+.17*i,.18,(-1)**i*.4) for i in range(10)];put(r(m.latch,.8),S('s19',1)+.2,.7,-.3);put(r(m.pap,1.),S('s19',2)+.03,.9);put(r(m.gasp,1.1),S('s19',2)+.3,.35);put(r(m.pap,1.2),S('s20')+.35,.4);put(r(m.pap,.8),S('s20',2)+.02,.7);put(m.sniff,S('s20',3)+.1,.45)
put(m.water,S('s21'),.28,d=2.5,fo=.3);put(r(m.splat,1.),S('s21',2)+.02,.55,.1);[put(r(m.splat,1.9),S('s21',2)+.3+.16*i,.14,.1,d=.12) for i in range(5)];m.cheer(S('s21',2)+.1,.7,.18);put(m.sniff,S('s22',2)+.3,.25);put(m.water,S('s23'),.15,d=3.5,fo=1.);engine(S('s23',2.6),2.7,.11,f=80,fo=1.3)
if not FX:bt=np.arange(m.N)/SR;m.mix*=np.interp(bt,[0,1.0,1.1,3.6,20.55,20.6,39,41.4,57,64],[.8,.8,.72,.55,.66,1.12,1.0,1.2,1.1,1.1])[:,None]
if FX:
    y=m.fx*.8;y=np.tanh(y*1.1)/1.1;y*=.62/abs(y).max();n=int(.4*SR);y[-n:]*=np.linspace(1,0,n)[:,None];sf.write(sys.argv[1],y,SR)
else:
    m.finish(sys.argv[1],D,vo=(),drive=1.4)
    subprocess.run(['ffmpeg','-y','-v','error','-i',sys.argv[1],'-af','aresample=192000,volume=-1.7dB,alimiter=limit=0.80:attack=3:release=70:level=false,aresample=48000','-ar','48000','/tmp/_lim.wav'],check=True);os.replace('/tmp/_lim.wav',sys.argv[1])
