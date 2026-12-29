import re
src=open('/home/claude/short/audio.py').read();src=src[src.index("sr=48000"):src.index("SH=[]")]
import numpy as np, soundfile as sf, scipy.signal as ss, json
src=src.replace("json.load(open(f'short/{NAME}.json'))","json.load(open('love.json'))").replace("sf.read(f'short/{NAME}_vo.wav')","sf.read('vo.wav')");exec(src)
from ep import SHOTS;T0={f.__name__:a for a,f in SHOTS};L={l['id']:(l['start'],l['end']) for l in J['lines']}
def pluck(f,d=.5):t=T(d);return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(5+3*k))/k for k in(1,2,3,4))*np.minimum(1,t/.003)
def organ(f,d):t=T(d);x=sum(a*np.sin(2*np.pi*f*k*t+.3*np.sin(2*np.pi*5.5*t)*.15) for k,a in((.5,.4),(1,1),(2,.6),(3,.3),(4,.25),(6,.1)));return x*np.minimum(1,t/.03)*np.minimum(1,(d-t)/.06)*.5
def viol(f,d):t=T(d);v=.006*np.sin(2*np.pi*5.6*t)*np.minimum(1,t/.25);x=sum(np.sin(2*np.pi*f*k*(t+v/5.6))/k for k in range(1,8));return lp(x,3200)*np.minimum(1,t/.07)*np.minimum(1,(d-t)/.1)*.4
def paper(d=.22,g=1):t=T(d);return bp(nz(d),1800,9000)*(rs.rand(len(t))<.25)*np.exp(-t*9)*2
# music: sneaky pizzicato under the hook and the phone call
def pizz(a,b,bpm,sq,g):
    q=60/bpm/2;t=a;i=0
    while t<b-.03:
        m=sq[i%len(sq)]
        if m:add(mus,t,pluck(mid(m)),g,(.3 if i%2 else -.3))
        if i%4==0:add(mus,t,bass(mid(sq[0]-12),q*2),g*1.3)
        t+=q;i+=1
SQ=[57,0,64,0,60,64,57,0,56,0,62,0,59,62,56,0]
pizz(.02,L['k3'][0]-.28,132,SQ,.13)
t=L['k3'][0]-.3;d=.28;x=nz(d)*0;tt=T(.5);add(fx,t,np.sin(2*np.pi*(700*tt-560*tt*tt))*np.exp(-tt*5),.12) # tape stop
add(fx,L['k3'][0]-.12,boom(1.2,40),.55);add(fx,L['k3'][0]-.02,paper(.5),.22);add(fx,L['k3'][0]+.05,paper(.4),.16)
for k in range(5):add(fx,T0['s_sil']+.1+k*.62,click(),.13 if k%2 else .18)
add(fx,T0['s_too']+.05,pluck(mid(45),.9),.3)
pizz(T0['s_no'],L['n6'][0]-.05,132,SQ,.12);add(fx,L['n6'][0]-.06,whoosh(.25,300,5000),.22);add(fx,L['n6'][0]+.02,boom(.5,60),.4)
# montage waltz, speeding up
a,b=T0['s_flow'],T0['s_alt'];t=a;n=0;CH=[(48,(60,64,67)),(43,(59,62,67)),(45,(60,64,69)),(41,(60,65,69)),(48,(60,64,67)),(43,(59,62,65))];ME=[76,79,84,83,79,74,76,81,84,81,77,81,79,76,72,74,79,83]
while t<b-.1:
    q=.27-.05*(t-a)/(b-a);r,c=CH[(n//3)%6]
    if n%3==0:add(mus,t,bass(mid(r),q*1.4),.3)
    else:
        for i,m in enumerate(c):add(mus,t,pluck(mid(m),.3),.07,-.3+.3*i)
    add(mus,t,viol(mid(ME[n%18]),min(q*1.1,b-t)),.075,.15);t+=q;n+=1
add(fx,a+.1,whoosh(.3,400,4000),.2);add(fx,a+.42,paper(.3),.2);add(fx,a+.42,pop(),.2)
add(fx,T0['s_din']-.04,whoosh(.22,500,4500),.16);add(fx,T0['s_din']+.12,bell(2300,.5,9),.09)
for k in range(5):add(fx,L['n8'][0]+.85+k*.16,pop(260),.08)
add(fx,T0['s_top']-.04,whoosh(.22,500,4500),.16);ck=T0['s_top']+1.7;add(fx,ck,bell(1900,.4,10),.1);add(fx,ck+.09,bell(2500,.6,8),.1)
# altar organ, public domain bridal chorus (Wagner, 1850)
a=T0['s_alt'];q=.36;t=a+.05
for m,l in((60,1),(65,.75),(65,.25),(65,2),(60,1),(67,.75),(64,.25),(65,2)):
    e=min(l*q*1.5,.99*(L['k4'][0]-t));
    if e>.08:
        add(mus,t,organ(mid(m+12),e),.07);add(mus,t,organ(mid(m),e),.05)
        if l>=1:add(mus,t,organ(mid(41 if m!=67 else 36),e),.07)
    t+=l*q*1.35
g_=T0['s_pau'];w=T(.45);add(fx,L['k4'][0]-.2,organ(mid(61),.35)+organ(mid(62),.35),.08) # wrong chord
add(fx,g_+.15,fade(crowdn(.55,300,2200),.06,.35),.13)
for k in range(3):
    tt=T(.16);add(fx,g_+.62+k*.27,np.sin(2*np.pi*4300*tt)*(np.sin(2*np.pi*38*tt)>0)*np.sin(np.pi*tt/.16),.035,.4)
# relief
a=T0['s_mar'];add(fx,a+.02,boom(.4,90),.3);add(fx,a+.02,bp(nz(.25),1500,8000)*np.exp(-T(.25)*16),.3)
for i,(m,l) in enumerate(((72,.3),(76,.3),(79,.3),(84,.8))):add(mus,a+.1+i*.16,organ(mid(m),l),.06);add(mus,a+.1+i*.16,organ(mid(m-12),l),.05)
for k in range(26):add(fx,a+.25+k*.06+rs.rand()*.03,bp(nz(.05),900,5000)*np.exp(-T(.05)*70),.13*(1-k/32),rs.uniform(-.6,.6))
ts=L['n13'][0]+1.0;add(fx,ts,boom(.7,52),.75);add(fx,ts,click(),.5);add(fx,ts+.3,bell(1568,.8,6),.1);add(fx,ts+.02,paper(.25),.2)
a=T0['s_who'];pizz(a,L['n14'][1]+.1,132,SQ,.12);tb=L['n14'][1]+.18;add(fx,tb,bell(2093,1.6,3.2),.36);add(fx,tb,bell(4186,.8,6),.12)
a=T0['s_both'];e=T0['s_end'];add(fx,a-.02,whoosh(.32,3000,300,False),.3);add(fx,a+.26,boom(.6,58),.5);S_=hp(nz(e-a-.2),2600)*(.55+.45*rs.rand(int((e-a-.2)*sr)));add(fx,a+.24,fade(S_/abs(S_).max(),.04,.25),.17);add(fx,a+.24,fade(fire(e-a-.2),.05,.25),.2)
pizz(e,TOT-.75,132,SQ,.12);add(fx,L['n16'][1]+.25,bell(2093,1.2,4),.2)
# duck and mix
env=np.sqrt(ss.sosfilt(ss.butter(1,6/(sr/2),output='sos'),vo**2).clip(0));dk=1-.55*np.clip(env/.05,0,1)
v=np.stack([vo,vo],1)*1.0;m=mus*dk[:,None]*.62;f=fx*(1-.3*np.clip(env/.05,0,1))[:,None]*.8
mix=v+m+f;F=int(.35*sr);mix[-F:]*=np.linspace(1,0,F)[:,None]
sp=env>.02;R=lambda x:20*np.log10(np.sqrt((x[sp]**2).mean())+1e-9);print('voice over music',round(R(v)-R(m),1),'dB, over fx',round(R(v)-R(f),1))
sf.write('mix_raw.wav',(mix/abs(mix).max()*.95).astype('float32'),sr)