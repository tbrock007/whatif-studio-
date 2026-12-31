from mklib import mix
mix('stat',540,14.4,'assets/voice-stat.mp3',[('a1',.08,.05,.95,1.25),('a2',.95,1.35,3.73,1.25),('b1',3.00,4.23,5.99,1.25),('b2',4.52,6.36,7.68,1.25),('b3',5.68,8.08,9.87,1.25),('c1',7.28,10.47,12.66,1.25),('c2',9.12,13.08,13.41,1.25),('c3',9.44,13.56,14.77,1.25),('c4',10.55,15.30,16.38,1.25),('si',11.95,17.75,18.19,1.25),('e1',12.60,19.12,21.02,1.2),('f1',14.95,22.22,23.78,1.12)],
"""HT=[DROP-1.15,DROP-.62];R0=DROP-1.15
Q=dict(stat=.92,diner=2.94,miami=4.46,den=5.62,wed=7.22,undone=9.06,fall=10.86,dusk=11.72,close=14.55,up=16.42,h0=HT[0],h1=HT[1],end=DROP)""",
"""
day=F(rng.normal(size=(n,2)),[150,900],'band')*.012;fx+=day*S(0,DROP-.05)
steps(.2,.9,7,.05);put(.85,whoosh(.28),.08)
coo=lambda:np.concatenate([np.sin(2*np.pi*np.cumsum(420+60*np.sin(np.pi*X(.16)/.16))/sr)*np.sin(np.pi*X(.16)/.16),np.zeros(int(.05*sr)),np.sin(2*np.pi*np.cumsum(400-70*X(.3)/.3)/sr)*np.sin(np.pi*X(.3)/.3)])
put(1.9,coo(),.05,.3);put(10.3,coo(),.04,-.3);put(13.4,coo(),.03,.3)
put(2.92,whoosh(.22),.08);put(3.7,tone(2100,.10,40)+tone(2900,.08,50)*.6,.04);put(4.05,thud(90,.2,16),.10)
put(4.44,whoosh(.22),.08);put(4.75,F(rng.normal(size=int(1.0*sr)),[50,420],'band')*np.sin(np.pi*X(1.0)),.26,.2);put(4.8,nz(.35,900,5000,9),.05)
put(5.6,whoosh(.22),.08);put(6.55,pop(420),.06)
for k in range(5):put(7.4+.33*k,tone([1047,1319,1568,1319,2093][k],.9,4)+tone([2094,2638,3136,2638,4186][k],.7,6)*.4,.035)
put(7.2,whoosh(.25),.08);put(8.45,tone(3520,.5,8)+tone(4700,.4,10)*.5,.04)
put(9.04,whoosh(.25),.09)
put(Q['fall'],tick(500),.12);put(Q['fall']+.36,thud(50,.55,8)+tone(520,.6,8)*.35+tone(1310,.5,10)*.25,.36);put(Q['fall']+.37,nz(.25,300,3500,14),.16)
wind=F(rng.normal(size=(n,2)),[200,1100],'band')*.024*(1+.4*np.sin(2*np.pi*.3*t))[:,None];fx+=wind*S(11.7,DROP-.05)
for a in(12.2,13.4,14.6,15.8):put(a,tick(900),.05,-.3)
stone_=lambda:thud(62,.4,10)+nz(.22,500,5000,16)*.9+tone(1450,.18,22)*.35
put(HT[0]-.2,whoosh(.2,.85,250,3500),.20);put(HT[0],stone_(),.42)
put(HT[1]-.2,whoosh(.2,.85,250,3500),.22);put(HT[1],stone_(),.52);put(HT[1],thud(45,.8,6),.34);put(HT[1]+.03,nz(.5,300,3000,6),.22)
for k in range(6):put(HT[1]+.12+.06*k,thud(130+20*k,.10,26),.09,rng.uniform(-.6,.6))
put(DROP-.55,whoosh(.6,.92,250,6500),.36);put(DROP,boom(1.9),.42);put(DROP,nz(1.3,1500,9000,3.3),.10)
""",'b',town="11.55",b=1.1255)
