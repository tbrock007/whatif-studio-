"""plan.py : the edit. every shot sits on the beat grid"""
B=60/135.;W_,Y_,R_,G_=(255,250,236),(255,206,60),(255,92,72),(150,232,110)
SH=[('h1',8,[]),('h2',4,[]),('h3',4,[]),
('s1',4,[(0,'NEW YORK, 1932.',Y_,1.1),(2,'FIVE GUYS NEED CASH.',W_,1.)]),
('s2',4,[(0,'THE PLAN?',W_,1.),(2,'INSURE MIKE MALLOY.',Y_,1.05)]),
('s3',4,[(0,'THEY GET $3,576',Y_,1.05),(2,'IF HE DIES.',R_,1.35)]),
('s4',4,[(0,'STEP ONE.',W_,1.),(2,'FREE DRINKS. FOREVER.',Y_,1.05)]),
('s5',4,[(0,'HE SHOULD DROP DEAD.',W_,.95),(2,'HE LOVES IT.',Y_,1.35)]),
('s6',4,[(0,'STEP TWO.',W_,1.),(2,'POISON.',G_,1.7)]),
('s7a',1,[(0,'ANTIFREEZE.',G_,1.4)]),('s7b',1,[(0,'TURPENTINE.',G_,1.4)]),('s7c',1,[(0,'RAT POISON.',G_,1.4)]),('s7d',1,[(0,'WOOD ALCOHOL.',G_,1.4)]),
('s8',4,[(0,'STILL ALIVE.',W_,1.1),(2,'STILL THIRSTY.',Y_,1.3)]),
('s9',4,[(0,'OYSTERS SOAKED',W_,.95),(2,'IN WOOD ALCOHOL.',G_,1.1)]),
('s10',4,[(0,'HE LICKS',W_,1.),(2,'HIS FINGERS.',Y_,1.35)]),
('s11',4,[(0,'ROTTEN SARDINES',G_,1.05),(2,'AND CARPET TACKS.',R_,1.1)]),
('s12',4,[(0,'HE EATS IT.',W_,1.1),(2,'AND ASKS FOR ANOTHER.',Y_,1.05)]),
('s13',4,[(0,'OK. FINE.',W_,1.),(2,'FREEZE HIM.',(150,214,255),1.45)]),
('s14',4,[(0,'THEY SOAK HIM',W_,.95),(2,'AND LEAVE HIM IN SNOW.',(150,214,255),1.05)]),
('s15',4,[(0,'NEXT DAY?',W_,1.),(2,"HE'S A BIT CHILLY.",(150,214,255),1.1)]),
('s16',4,[(0,'NEW PLAN.',W_,1.),(2,'HIT HIM WITH A TAXI.',R_,1.1)]),
('s17',4,[(0,'HE DODGES IT.',W_,1.1),(2,'TWICE.',Y_,1.7)]),
('s18',4,[(0,'THIRD TRY?',W_,1.),(2,'GOT HIM.',R_,1.6)]),
('s19',4,[(0,'THEN THEY',W_,.95),(2,'BACK OVER HIM.',R_,1.25)]),
('s20',4,[(0,'FINALLY.',Y_,1.3),(2,'TIME TO GET PAID.',W_,1.1)]),
('s21',4,[(0,'THEN',W_,1.),(2,'THE DOOR OPENS.',Y_,1.2)]),
('s22',6,[]),
('s23',4,[(0,'FEBRUARY 1933.',W_,1.),(2,'NO MORE GAMES.',R_,1.25)]),
('s24',4,[(0,'THIS TIME',W_,.95),(2,'THEY USE GAS.',R_,1.3)]),
('s25',4,[(0,'AND MIKE MALLOY',W_,.95),(2,'FINALLY DIES.',W_,1.15)]),
('s26',4,[(0,'THEY BURY HIM',W_,1.),(2,'FAST.',Y_,1.7)]),
('s27',4,[(0,'THEN GO COLLECT',W_,.95),(2,'THE MONEY.',Y_,1.5)]),
('s28',4,[(0,'"WHEN CAN I',W_,1.),(2,'SEE THE BODY?"',Y_,1.4)]),
('s29',2,[(0,'UH...',W_,1.6)]),
('s30',4,[(0,'COPS HEAR ABOUT',W_,.95),(2,'"MIKE THE DURABLE."',Y_,1.15)]),
('s31',4,[(0,'SO THEY',W_,1.),(2,'DIG HIM UP.',Y_,1.45)]),
('s32',4,[(0,'FOUR OF THE FIVE GET',W_,.95),(2,'THE ELECTRIC CHAIR.',R_,1.1)]),
('s33',4,[(0,'KILLING MIKE',W_,1.),(2,'TOOK MONTHS.',Y_,1.35)]),
('s34',4,[(0,'THE CHAIR?',W_,1.),(2,'ONE TRY EACH.',R_,1.35)]),
('s35',8,[(2,'TO MIKE THE DURABLE.',Y_,1.1)])]
ST={};t=0
for s,b,_ in SH:ST[s]=t;t+=b
BEATS=t;END=BEATS*B
TURN='s22'
GROUPS=dict(n1=(2,2,1,2,4,4),n2=(2,1));HOOKC={'MURDER':R_,'THEIR FRIEND':R_,'HE ASKED FOR SECONDS':Y_,'SO THEY TRIED AGAIN':R_,'THIRSTY':Y_}
VT=dict(n1=0.,n2=ST['s22']*B+.40);TEMPO=dict(n1=1.0,n2=1.0);CUT=dict(n1=[(.20,2.95,-.12),(4.20,5.80,-.60),(6.50,8.16,-1.22)],n2=[(0,.86,0),(1.78,2.40,-.50)])
MUSIC='hist4_malloy/song.wav';SB=B;PH=0.;HOOKG=.50
SONG=[(0,0,16),(16,16,BEATS-16)]
if __name__=='__main__':print(BEATS,END,{k:round(v*B,2) for k,v in ST.items()})
