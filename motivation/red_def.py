from mklib import mix
mix('red',597,13.6,'assets/voice-red.mp3',[('a1',.08,.0,.86,1.25),('a2',.95,1.09,3.66,1.25),('b1',3.10,4.02,6.28,1.25),('b2',5.00,6.60,8.06,1.25),('la',6.18,8.25,8.36,1.25),('c1',6.35,8.61,10.51,1.25),('c2',7.95,10.78,12.0,1.25),('d1',9.10,12.45,13.37,1.25),('d2',9.95,13.80,16.04,1.25),('si',12.15,17.67,18.08,1.25),('e1',12.65,18.81,19.50,1.2),('e2',13.60,20.14,21.07,1.2),('e3',15.00,22.45,23.43,1.2),('f1',16.50,24.59,25.65,1.12),('f2',17.55,25.83,26.84,1.12)],
"""HT=[DROP-1.30,DROP-.98,DROP-.67,DROP-.35];R0=16.30
Q=dict(light=.92,gary=3.04,beard=5.25,linda=6.24,baby=6.95,kid=7.98,steve=9.02,rent=10.75,dusk=11.90,road=13.42,wide=14.72,face=16.22,run=HT[0],hits=HT,end=DROP)""",
"""
day=F(rng.normal(size=(n,2)),[150,900],'band')*.012;fx+=day*S(0,DROP-.05)
for a in(.4,.52,3.4,3.52,9.3,9.42):put(a,chirp(3100),.03,.3)
horn=lambda d,f:(np.sign(np.sin(2*np.pi*f*X(d)))+np.sign(np.sin(2*np.pi*f*1.26*X(d))))*np.minimum(1,X(d)*60)*np.minimum(1,(d-X(d))*40)
for a,f in((1.25,392),(2.25,330)):put(a,F(horn(.28,f),[200,2600],'band'),.022,-.4)
put(.85,whoosh(.25),.08);put(1.0,tick(600),.10)
idl=F(rng.normal(size=(n,2)),[45,160],'band')*(1+.5*np.sin(2*np.pi*11*t))[:,None]*.05;fx+=idl*S(3.0,11.8)
put(Q['beard'],whoosh(.6,.5,200,1800),.12)
for k in range(5):put(Q['beard']+.09*k,pop(300+60*k),.05)
put(Q['baby'],pop(760),.10);x=X(.55);put(Q['baby']+.12,np.sin(2*np.pi*np.cumsum(620+160*np.sin(2*np.pi*4.2*x))/sr)*np.sin(np.pi*x/.55)*(1+.5*np.sin(2*np.pi*28*x)),.030,.2)
put(Q['kid'],pop(520),.10);put(Q['kid']+.02,whoosh(.22),.08)
put(Q['rent'],tone(1760,.12,20)+tone(2640,.5,9),.09);put(Q['rent'],tick(2000),.10)
wind=F(rng.normal(size=(n,2)),[200,1100],'band')*.024*(1+.4*np.sin(2*np.pi*.3*t))[:,None];fx+=wind*S(11.9,DROP-.05)
for a in(12.4,13.5,14.6,15.7):put(a,tick(900),.05,-.3)
for a in np.arange(13.5,14.7,.24):put(a,nz(.10,400,2600,30),.045,.4)
eng=lambda d,f0,f1:F(np.sign(np.sin(2*np.pi*np.cumsum(f0+(f1-f0)*X(d)/d)/sr))+rng.normal(size=int(d*sr))*.4,[50,700],'band')
put(HT[0],eng(1.3,55,150),.16);put(HT[0],thud(50,.35,12),.18);put(HT[1],tick(500),.18);put(HT[1],thud(60,.3,12),.16);put(HT[2],tone(1175,.5,7)+tone(1760,.6,7)*.7,.09);put(HT[2],tick(900),.16);put(HT[2],whoosh(.9,.35,250,4000),.22)
put(DROP-.4,whoosh(.45,.9,300,6000),.32);put(DROP,boom(1.9),.40);put(DROP,nz(1.3,1500,9000,3.4),.09)
""",'a',town="11.75")
