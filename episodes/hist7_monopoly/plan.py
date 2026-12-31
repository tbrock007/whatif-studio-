"""plan.py : the edit. every shot sits on the beat grid"""
B=60/135.;W_,Y_,R_,G_,B_=(255,250,236),(255,206,60),(255,92,72),(150,226,140),(150,210,255)
SH=[('h1',4,[]),('h2',4,[]),('h3',4,[]),
('s1',4,[(0,'THE 1990S.',Y_,1.3),(2,'EVERYBODY PLAYS.',W_,1.2)]),
('s2',4,[(0,'PEEL A STICKER.',W_,1.1),(2,'WIN A MILLION.',G_,1.35)]),
('s3',4,[(0,'ONE GUY GUARDS',W_,1.05),(2,'THE WINNING ONES.',Y_,1.2)]),
('s4',4,[(0,'HE EVEN CHECKS',W_,1.),(2,'EVERYONE\'S SHOES.',Y_,1.2)]),
('s5',4,[(0,'THE WINNERS TRAVEL',W_,1.),(2,'SEALED.',Y_,1.7)]),
('s6',4,[(0,'AN AUDITOR FOLLOWS HIM',W_,1.),(2,'EVERYWHERE.',R_,1.4)]),
('s7',4,[(0,'WELL.',W_,1.4),(2,'ALMOST EVERYWHERE.',Y_,1.15)]),
('s8',4,[(0,'THEN A SUPPLIER MAILS HIM',W_,1.),(2,'EXTRA SEALS.',R_,1.45)]),
('s9',4,[(0,'SO HE TAKES A WINNER.',W_,1.),(2,'PUTS IN A LOSER.',R_,1.25)]),
('s10',4,[(0,'NEW SEAL.',W_,1.4),(2,'NOBODY KNOWS.',G_,1.35)]),
('s11',4,[(0,'HE MAILS ONE',W_,1.05),(2,'TO A KIDS\' HOSPITAL.',B_,1.15)]),
('s12',4,[(0,'THEN HE MEETS A GUY',W_,1.),(2,'WITH MOB TIES.',R_,1.35)]),
('s13a',1,[(0,'WINNER!',Y_,1.7)]),('s13b',1,[(0,'WINNER!',Y_,1.7)]),('s13c',1,[(0,'WINNER!',Y_,1.7)]),('s13d',1,[(0,'SUSPICIOUS!',R_,1.7)]),
('s14',4,[(0,'PEOPLE MORTGAGE HOMES',W_,1.),(2,'JUST TO BUY IN.',Y_,1.25)]),
('s15',4,[(0,'THE MOB GUY WINS A CAR.',W_,1.),(2,'HE\'S IN THE AD.',R_,1.35)]),
('s16',4,[(0,'ALMOST EVERY BIG WINNER',W_,1.),(2,'IS FAKE.',R_,1.7)]),
('s17',4,[(0,'THEN SOMEBODY CALLS',W_,1.),(2,'THE FBI.',B_,1.7)]),
('s18',4,[(0,'A FILM CREW VISITS',W_,1.),(2,'THE NEXT WINNER.',Y_,1.25)]),
('s19',8,[]),
('s20',4,[(0,'HE SAYS HE FOUND IT',W_,1.),(2,'AT THE BEACH.',Y_,1.35)]),
('s21',4,[(0,'SO THE FBI FILMS HIM',W_,1.),(2,'AT THE BEACH.',Y_,1.35)]),
('s22',4,[(0,'THEN A TOTAL STRANGER',W_,1.),(2,'STEALS THE CHECK.',R_,1.25)]),
('s23',4,[(0,'AN FBI AGENT HAS TO',W_,1.),(2,'CHASE HIM DOWN.',R_,1.3)]),
('s24',4,[(0,'AUGUST 2001.',Y_,1.3),(2,'THEY GET THE REAL GUY.',W_,1.)]),
('s25',4,[(0,'MORE THAN 50 PEOPLE',W_,1.),(2,'GO DOWN WITH HIM.',R_,1.2)]),
('s26',4,[(0,'THEY TOOK',W_,1.1),(2,'$24 MILLION.',G_,1.45)]),
('s27',4,[(0,'HE GETS',W_,1.05),(2,'37 MONTHS.',R_,1.5)]),
('s28',4,[(0,'SO WHY DIDN\'T YOU HEAR',W_,1.),(2,'ABOUT THIS?',Y_,1.4)]),
('s29',4,[(0,'THE TRIAL STARTED',W_,1.),(2,'SEPTEMBER 10, 2001.',R_,1.15)]),
('s30',4,[(0,'THE KIDS\' HOSPITAL?',W_,1.),(2,'KEPT THE MILLION.',G_,1.25)]),
('s31',4,[(0,'SO GO AHEAD.',W_,1.2),(2,'PEEL ONE.',Y_,1.6)]),
('s32',8,[(0,'TRY AGAIN.',R_,1.6)])]
ST={};t=0
for s,b,_ in SH:ST[s]=t;t+=b
BEATS=t;END=BEATS*B;TURN='s19'
GROUPS=dict(n1=(4,2,3,4),n2=(3,2,1));HOOKC={'YOU WERE NEVER WINNING':R_,'MCDONALD\'S MONOPOLY':Y_,'KEPT THE GOOD ONES':Y_,'FBI':B_}
VT=dict(n1=0.,n2=ST['s19']*B+.08);TEMPO=dict(n1=1.0,n2=1.0)
CUT=dict(n1=[(.06,2.82,-.04),(3.66,5.86,-.58)],n2=[(.10,1.28,-.08),(2.02,2.90,-.62),(3.06,4.25,-.74)])
MUSIC='hist7_monopoly/song.wav';SB=B;PH=0.;HOOKG=.50
SONG=[(0,0,12),(12,12,BEATS-12)]
if __name__=='__main__':print(BEATS,END,{k:round(v*B,2) for k,v in ST.items()},{k:v for k,v in ST.items()})
