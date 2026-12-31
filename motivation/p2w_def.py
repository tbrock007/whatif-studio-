from mklib import mix
mix('p2w',624,12.6,'assets/voice-p2w.mp3',[('a1',.06,.0,.98,1.25),('la',.86,1.07,1.40,1.25),('a2',1.15,1.55,3.43,1.25),('b1',2.75,3.79,4.97,1.25),('b2',3.76,5.05,5.96,1.25),('b3',4.55,6.19,7.63,1.25),('b4',5.74,7.69,9.86,1.25),('c1',7.58,10.23,11.26,1.25),('c2',8.46,11.43,12.67,1.25),('si',9.72,13.10,13.60,1.25),('d1',10.16,13.70,14.53,1.2),('d2',10.95,14.85,15.66,1.2),('e1',12.10,16.48,17.19,1.2),('e2',12.76,17.40,19.76,1.22),('e3',14.86,20.52,22.09,1.22),('f1',16.62,22.76,24.24,1.12),('f2',18.08,24.71,26.17,1.12)],
"""HT=[DROP-1.30,DROP-.98,DROP-.67,DROP-.35];R0=16.35
Q=dict(buy=1.10,cr=[1.45,1.62,1.80,2.02,2.18,2.34],axe=2.72,grab=2.98,jet=3.72,heli=4.50,wide=5.72,tap=6.66,lvl=7.52,hund=8.36,alone=9.62,kid=12.02,chop=[12.35,13.05,13.75,14.45],grin=14.80,watch=16.35,drop=17.30,both=18.02,two=[18.30,18.72,19.14],run=HT[0],hits=HT,end=DROP)""",
"""
birds=F(rng.normal(size=(n,2)),[150,900],'band')*.012;fx+=birds*S(0,DROP-.05)
for a in(.4,.52,12.2,12.32,14.2,14.95,15.07):put(a,chirp(3100),.03,.3)
put(.05,pop(500),.07);put(1.05,whoosh(.25),.08)
for i,a in enumerate(Q['cr']):put(a,thud(70+6*i,.3,12),.26,(-1)**i*.3);put(a,tone(1320+110*i,.10,20)+tone(1980+165*i,.3,12),.04)
put(2.85,whoosh(.15),.09);put(Q['grab'],tone(1760,.9,5)+.6*tone(2640,.9,6)+.3*tone(3520,.8,7),.09);put(Q['grab'],thud(90,.2,16),.2)
jet_=lambda d:nz(d,300,5000,.6)+F(rng.normal(size=int(d*sr)),[60,260],'band');put(3.80,jet_(.75),.13)
hel=F(rng.normal(size=int(1.35*sr)),[60,500],'band')*(1+np.sign(np.sin(2*np.pi*13*X(1.35))))*.5*np.minimum(1,X(1.35)*2);put(4.50,hel,.30);hel2=F(rng.normal(size=int(1.75*sr)),[60,500],'band')*(1+np.sign(np.sin(2*np.pi*13*X(1.75))))*.5;put(5.74,hel2,.16)
put(Q['tap'],tick(700),.14);put(Q['tap'],thud(110,.15,20),.14);put(Q['tap']+.55,thud(62,.35,11),.24)
for i,a in enumerate(np.linspace(7.6,8.3,14)):put(a,pop(420+60*i),.05)
for a in np.arange(7.75,8.4,.16):put(a,thud(66,.3,12),.12,rng.uniform(-.5,.5))
for k,f_ in enumerate((784,988,1175,1568)):put(Q['hund']+.07*k,tone(f_,.6,6)+.5*tone(2*f_,.5,8),.06)
put(9.62,whoosh(.5,.4,150,1500),.08);wind=F(rng.normal(size=(n,2)),[200,1100],'band')*.022;fx+=wind*S(9.65,12.0)
wood=lambda:thud(150,.16,20)+nz(.05,600,4200,60)*.8+tone(420,.1,30)*.5
for a in Q['chop']:put(a-.15,whoosh(.16,.7,400,3000),.05);put(a,wood(),.22)
for a in(15.3,15.95):put(a,wood(),.10)
put(Q['drop']+.30,tone(1480,.5,9)+tone(2230,.4,11)*.7+nz(.05,2000,9000,60),.07);put(Q['drop']+.30,thud(80,.2,14),.16)
for a in Q['two']:put(a,wood(),.13)
for a in HT[:3]:put(a-.12,whoosh(.13,.7,400,3000),.10);put(a,wood(),.34);put(a,thud(50,.35,12),.18)
put(HT[2]+.02,nz(.7,300,3500,5)*(1+.7*np.sign(np.sin(2*np.pi*31*X(.7)))),.13);put(HT[2],whoosh(.9,.35,250,4000),.22)
put(DROP-.4,whoosh(.45,.9,300,6000),.32);put(DROP,boom(1.9),.40);put(DROP,nz(1.3,1500,9000,3.4),.09)
""",'a')
