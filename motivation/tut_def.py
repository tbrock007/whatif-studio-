from mklib import mix
mix('tut',528,13.6,'assets/voice-tut.mp3',[('a1',.06,.03,.92,1.25),('a2',.92,1.03,4.12,1.25),('b1',3.50,4.35,5.69,1.25),('b2',4.70,6.01,6.70,1.25),('b3',5.40,6.91,8.21,1.25),('c1',6.60,8.89,10.77,1.25),('c2',8.25,11.07,12.52,1.25),('d1',9.90,13.49,14.70,1.25),('d2',10.95,15.10,16.52,1.25),('si',12.60,17.86,18.29,1.25),('e1',13.20,18.96,20.15,1.2),('f1',14.95,21.38,22.83,1.12)],
"""HT=[DROP-1.30,DROP-.98,DROP-.67,DROP-.35];R0=14.0
Q=dict(isle=.92,read=3.44,again=4.64,note=5.34,guide=6.52,fam=8.18,door=9.78,back=10.92,dusk=12.30,face=14.45,run=HT[0],hits=HT,end=DROP)""",
"""
sea=F(rng.normal(size=(n,2)),[150,1400],'band')*.016*(1+.7*np.sin(2*np.pi*.22*t))[:,None];fx+=sea*S(0,DROP-.05)
gull=lambda:np.concatenate([np.sin(2*np.pi*np.cumsum(1500+500*np.sin(np.pi*X(.22)/.22))/sr)*np.sin(np.pi*X(.22)/.22),np.zeros(int(.06*sr)),np.sin(2*np.pi*np.cumsum(1400+400*np.sin(np.pi*X(.2)/.2))/sr)*np.sin(np.pi*X(.2)/.2)])
for a in(1.2,6.7,13.0):put(a,gull(),.016,.5)
put(.05,pop(500),.07);put(.9,whoosh(.3),.08);put(2.5,thud(90,.2,16),.14);put(2.5,pop(700),.06)
put(3.42,whoosh(.2),.07);put(4.62,whoosh(.2),.08);put(4.75,tick(1200),.08)
for a in np.arange(5.42,6.35,.085):put(a,nz(.06,2200,7000,45),.045,rng.uniform(-.2,.2))
put(6.5,whoosh(.2),.07);put(7.3,thud(80,.2,15),.16)
horn_=lambda d,f:F(np.sign(np.sin(2*np.pi*f*X(d)))+np.sign(np.sin(2*np.pi*f*1.5*X(d))),[80,900],'band')*np.minimum(1,X(d)*20)*np.minimum(1,(d-X(d))*10)
put(8.3,horn_(.6,116),.07,.2)
for k,f_ in enumerate((523,659,784,1047)):put(9.85+.06*k,tone(f_,1.3,2.6)+.5*tone(2*f_,1.1,3.4),.045)
put(9.8,nz(.5,200,900,5),.05);put(10.9,whoosh(.3),.08)
wind=F(rng.normal(size=(n,2)),[200,1100],'band')*.014;fx+=wind*S(12.3,DROP-.05)
put(14.0,thud(45,.6,7),.16)
put(HT[0]+.12,thud(110,.2,18),.24);put(HT[0]+.12,nz(.12,600,4000,28),.12);put(HT[0],whoosh(.14),.08)
steps(HT[1],HT[2]+.1,20,.18);put(HT[2],whoosh(.9,.35,250,4500),.24);put(HT[2],thud(50,.35,12),.18)
for k,f_ in enumerate((523,784,1047)):put(HT[2]+.05*k,tone(f_,.9,3),.05)
put(DROP-.4,whoosh(.45,.9,300,6000),.32);put(DROP,boom(1.9),.40);put(DROP,nz(1.3,1500,9000,3.4),.09)
""",'a')
