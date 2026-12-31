from mklib import mix
mix('back',573,13.6,'assets/voice-back.mp3',[('a1',.06,.04,.95,1.25),('a2',.92,1.05,3.43,1.25),('b1',3.00,3.86,5.32,1.25),('b2',4.30,5.63,7.28,1.25),('c1',5.75,7.51,8.35,1.25),('c2',6.52,8.71,11.29,1.25),('c3',8.70,11.60,13.13,1.25),('d1',10.10,14.11,16.33,1.25),('d2',11.95,16.59,18.68,1.25),('si',14.05,20.07,20.55,1.25),('e1',14.75,21.36,23.10,1.2),('f1',16.66,24.16,25.27,1.12)],
"""HT=[DROP-1.30,DROP-.98,DROP-.67,DROP-.35];R0=15.6
Q=dict(wide=.90,rick=2.92,rm=3.58,linda=4.24,lm=4.92,steve=5.66,sm=7.55,mail=10.00,mh=10.62,cop=10.98,ch=11.42,guy=11.88,g1=12.30,g2=13.15,dusk=13.88,road=14.70,face=16.50,run=HT[0],hits=HT,end=DROP)""",
"""
day=F(rng.normal(size=(n,2)),[150,900],'band')*.012;fx+=day*S(0,DROP-.05)
beep=lambda:tone(1180,.16,3)*np.minimum(1,(.16-X(.16))*60)
for a in np.arange(.15,2.9,.42):put(a,beep(),.022,-.3)
for a in(3.1,3.52,4.34,4.76):put(a,beep(),.018,.2)
rev=lambda d,f:F(np.sign(np.sin(2*np.pi*f*X(d)*(1+.05*np.sin(2*np.pi*3*X(d)))))+rng.normal(size=int(d*sr))*.5,[60,900],'band')*np.sin(np.pi*X(d)/d)**.5
put(.9,rev(2.0,92),.09);skr=lambda d:F(np.sign(np.sin(2*np.pi*(900+90*np.sin(2*np.pi*17*X(d)))*X(d))),[700,2600],'band')*np.sin(np.pi*X(d)/d)
put(1.7,skr(.35),.030,.3)
for a in(Q['rm'],Q['lm']):put(a-.05,whoosh(.2),.09);put(a+.05,tone(1319,.8,4)+tone(1976,.8,5)*.6,.035)
for k,f_ in enumerate((523,659,784,1047,1319,1568)):put(Q['sm']+.08*k,tone(f_,1.9,1.8)+.5*tone(2*f_,1.6,2.4),.040)
put(Q['sm'],F(rng.normal(size=int(2.2*sr)),[600,2400],'band')*np.sin(np.pi*X(2.2)/2.2),.028)
crash=lambda:thud(50,.6,7)*1.2+nz(.4,300,5000,9)+tone(1600,.3,14)*.35+tone(2300,.25,16)*.3
put(Q['mail'],rev(.62,120),.12);put(Q['mh'],crash(),.40);put(Q['mh']+.05,nz(.6,1500,6000,5),.06)
put(Q['cop'],rev(.44,130),.10);put(Q['ch'],bonk(),.17);put(Q['ch'],thud(52,.5,9),.36);put(Q['ch']+.03,fall(.5,700,1900),.045)
put(Q['guy'],rev(.42,130),.10);put(Q['g1'],bonk(),.17);put(Q['g1'],thud(52,.5,9),.34);put(Q['g2']-.36,rev(.36,140),.10);put(Q['g2'],bonk(),.19);put(Q['g2'],thud(48,.6,8),.40);put(Q['g2']+.03,fall(.55,600,2100),.05)
wind=F(rng.normal(size=(n,2)),[200,1100],'band')*.022*(1+.4*np.sin(2*np.pi*.3*t))[:,None];fx+=wind*S(13.9,DROP-.05)
for a in np.arange(14.3,16.6,.62):put(a,beep(),.010)
put(15.6,thud(45,.6,7),.16)
eng=lambda d,f0,f1:F(np.sign(np.sin(2*np.pi*np.cumsum(f0+(f1-f0)*X(d)/d)/sr))+rng.normal(size=int(d*sr))*.4,[50,700],'band')
put(HT[0],tick(400),.22);put(HT[0],thud(60,.35,12),.22);put(HT[1],nz(.10,1500,8000,30),.16);put(HT[1],tone(2100,.4,9)*.5+tone(3150,.35,11)*.4,.08);put(HT[1],thud(70,.25,14),.18);put(HT[2],eng(.66,70,220),.20);put(HT[2],whoosh(.9,.35,250,4500),.24);put(HT[2],skr(.3),.03)
put(DROP-.4,whoosh(.45,.9,300,6000),.32);put(DROP,boom(1.9),.40);put(DROP,nz(1.3,1500,9000,3.4),.09)
""",'a',town="13.75")
