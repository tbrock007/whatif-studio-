from mklib import mix
mix('hide',519,13.6,'assets/voice-hide.mp3',[('a1',.06,.10,2.41,1.25),('a2',2.15,2.88,4.14,1.25),('a3',3.28,4.49,5.73,1.25),('b1',4.42,6.31,7.58,1.25),('b2',5.55,7.96,8.95,1.25),('b3',6.42,9.17,10.96,1.25),('c1',8.00,11.34,12.32,1.25),('c2',8.90,12.74,14.30,1.25),('si',11.00,15.07,15.50,1.25),('e1',11.75,16.80,18.26,1.2),('e2',13.20,18.75,19.98,1.2),('f1',15.12,21.05,21.90,1.12)],
"""HT=[DROP-1.30,DROP-.98,DROP-.67,DROP-.35];R0=14.4
Q=dict(slam=1.18,eyes=2.08,clock=3.22,bed=4.36,closet=5.48,nap=6.38,punch=7.92,stage=8.84,aud=9.62,dusk=10.95,peek=13.08,inn=14.85,run=HT[0],hits=HT,end=DROP)""",
"""
hum=F(rng.normal(size=(n,2)),[60,260],'band')*.020;fx+=hum*S(0,8.8)
steps(.05,1.15,15,.13);
grow=lambda d,f:F(np.sign(np.sin(2*np.pi*f*X(d)*(1+.04*np.sin(2*np.pi*5*X(d)))))+rng.normal(size=int(d*sr))*.7,[50,700],'band')*np.sin(np.pi*X(d)/d)**.6
put(.15,grow(.95,62),.13);put(1.30,thud(70,.5,8),.34);put(1.30,nz(.25,900,6000,14),.16);put(1.31,tone(410,.5,8)+tone(633,.4,9)*.7,.06)
for a in np.arange(2.1,3.2,.44):put(a,thud(58,.16,18),.20);put(a+.13,thud(50,.16,18),.13)
for k in range(10):put(3.26+.1*k,tick(1000 if k%2 else 1300),.06)
for k in range(6):put(3.36+.13*k,nz(.09,2500,8000,30),.05,rng.uniform(-.4,.4))
put(4.40,grow(.5,80),.09);put(4.62,F(rng.normal(size=int(.35*sr)),[200,900],'band')*np.sin(np.pi*X(.35)/.35),.08);put(5.20,thud(75,.3,12),.12)
put(5.52,nz(.2,300,2200,12),.10);put(5.56,thud(100,.2,16),.16);put(5.72,grow(.45,95),.07)
snore=lambda d:F(np.sign(np.sin(2*np.pi*48*X(d)))+rng.normal(size=int(d*sr))*.8,[60,520],'band')*np.sin(np.pi*X(d)/d)**1.2
put(6.55,snore(.6),.12);put(7.25,F(rng.normal(size=int(.5*sr)),[800,3000],'band')*np.sin(np.pi*X(.5)/.5)**2,.04)
put(8.18,thud(120,.14,24),.26);put(8.18,nz(.06,1500,6000,60),.16);put(8.30,tone(2093,.6,7),.06)
for k,f_ in enumerate((784,988,1175,1568,1175,988,784,1175,1568,1976)):put(8.90+.14*k,tone(f_,.35,8)+.4*tone(2*f_,.3,10),.035)
clap=F(rng.normal(size=(int(1.2*sr),2)),[700,4500],'band')*(.4+.6*(rng.random((int(1.2*sr),1))>.985))*np.sin(np.pi*X(1.2)/1.2)[:,None];put(9.75,clap,.05)
wind=F(rng.normal(size=(n,2)),[200,900],'band')*.013;fx+=wind*S(10.95,DROP-.05)
for a in np.arange(11.0,14.4,.86):put(a,tick(850),.025)
put(14.4,thud(45,.6,7),.16)
put(HT[0],thud(80,.25,14),.30);put(HT[0],nz(.12,700,4500,24),.10);put(HT[1],thud(72,.28,13),.34);put(HT[1],nz(.14,700,4500,20),.12);put(HT[2],thud(55,.5,8),.40);put(HT[2],nz(.3,600,6000,11),.20);put(HT[2],tone(410,.5,8)+tone(633,.4,9)*.7,.07);put(HT[2],whoosh(.9,.35,250,4500),.22)
put(DROP-.4,whoosh(.45,.9,300,6000),.32);put(DROP,boom(1.9),.40);put(DROP,nz(1.3,1500,9000,3.4),.09)
""",'a')
