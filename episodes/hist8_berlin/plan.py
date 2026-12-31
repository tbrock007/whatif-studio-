"""plan.py : the edit. every shot sits on the beat grid"""
B=60/135.;W_,Y_,R_,G_,B_=(255,250,236),(255,206,60),(255,92,72),(150,226,140),(150,210,255)
SH=[('h1',4,[]),('h2',4,[]),('h3',4,[]),
('s1',4,[(0,'BERLIN, 1989.',Y_,1.3),(2,'CUT IN HALF.',W_,1.2)]),
('s2',4,[(0,'28 YEARS OF THIS.',W_,1.1),(2,'PEOPLE DIED CROSSING IT.',R_,1.)]),
('s3',4,[(0,'NOW THE WHOLE EAST',W_,1.05),(2,'WANTS OUT.',Y_,1.5)]),
('s4',4,[(0,'SO THE GOVERNMENT WRITES',W_,1.),(2,'A NEW TRAVEL RULE.',Y_,1.15)]),
('s5',4,[(0,'IT STARTS',W_,1.1),(2,'TOMORROW.',R_,1.6)]),
('s6',4,[(0,'THEY HAND IT',W_,1.05),(2,'TO THE PRESS GUY.',Y_,1.25)]),
('s7',4,[(0,'NOBODY TELLS HIM',W_,1.),(2,'ABOUT TOMORROW.',R_,1.25)]),
('s8',4,[(0,'HE READS IT OUT',W_,1.),(2,'ON LIVE TV.',Y_,1.45)]),
('s9',4,[(0,'A REPORTER ASKS',W_,1.),(2,'"WHEN?"',Y_,1.9)]),
('s10',4,[(0,'HE DIGS THROUGH',W_,1.),(2,'HIS PAPERS.',Y_,1.4)]),
('s11',4,[(0,'AND GUESSES.',W_,1.2),(2,'"IMMEDIATELY."',R_,1.45)]),
('s12',4,[(0,'THEN HE GOES HOME',W_,1.),(2,'FOR DINNER.',G_,1.5)]),
('s13a',1,[(0,'NOW?',Y_,1.9)]),('s13b',1,[(0,'NOW?',Y_,1.9)]),('s13c',1,[(0,'NOW?',Y_,1.9)]),('s13d',1,[(0,'NOW!',R_,2.2)]),
('s14',4,[(0,'A BORDER GUARD',W_,1.),(2,'IS EATING DINNER TOO.',Y_,1.1)]),
('s15',4,[(0,'HE YELLS AT THE TV',W_,1.),(2,'"BULLSHIT!"',R_,1.7)]),
('s16',4,[(0,'THEN A FEW PEOPLE',W_,1.),(2,'SHOW UP.',Y_,1.6)]),
('s17',4,[(0,'THEN EVERYBODY',W_,1.15),(2,'SHOWS UP.',R_,1.7)]),
('s18',4,[(0,'HE CALLS HIS BOSSES',W_,1.),(2,'ABOUT 30 TIMES.',Y_,1.25)]),
('s19',4,[(0,'ONE ASKS IF HE\'S',W_,1.),(2,'JUST A COWARD.',R_,1.35)]),
('s20',8,[]),
('s21',4,[(0,'20,000 PEOPLE',Y_,1.3),(2,'WALK RIGHT THROUGH.',W_,1.1)]),
('s22',4,[(0,'STRANGERS HUG.',W_,1.2),(2,'BARS POUR FREE DRINKS.',G_,1.05)]),
('s23',4,[(0,'TINY CARS',W_,1.25),(2,'EVERYWHERE.',Y_,1.45)]),
('s24',4,[(0,'THE WEST HANDS OUT',W_,1.),(2,'100 MARKS EACH.',G_,1.25)]),
('s25',4,[(0,'SO PEOPLE BUY',W_,1.05),(2,'BANANAS.',Y_,1.8)]),
('s26',4,[(0,'THEY DANCE',W_,1.15),(2,'ON THE WALL.',Y_,1.5)]),
('s27',4,[(0,'THEN SOMEBODY',W_,1.05),(2,'BRINGS A HAMMER.',R_,1.25)]),
('s28',4,[(0,'THE GUARD?',W_,1.2),(2,'NEVER PUNISHED.',G_,1.25)]),
('s29',4,[(0,'BUT WITH NO WALL',W_,1.),(2,'HE\'S OUT OF A JOB.',R_,1.2)]),
('s30',4,[(0,'HIS SISTER TOLD HIM',W_,1.),(2,'"YOU DID WELL."',G_,1.3)]),
('s31',4,[(0,'AND THE ANSWER?',W_,1.1),(2,'IT WAS IN HIS PAPERS.',Y_,1.1)]),
('s32',8,[(0,'READ THE NOTES.',R_,1.35)])]
ST={};t=0
for s,b,_ in SH:ST[s]=t;t+=b
BEATS=t;END=BEATS*B;TURN='s20'
GROUPS=dict(n1=(3,2,3,4),n2=(4,2,2));HOOKC={'THE BERLIN WALL':Y_,'CAME DOWN':R_,'DIDN\'T READ HIS NOTES':Y_,'IT ANYWAY':Y_}
VT=dict(n1=0.,n2=ST['s20']*B+.06);TEMPO=dict(n1=1.0,n2=1.0)
CUT=dict(n1=[(.04,2.05,-.02),(2.46,4.72,.40)],n2=[(.02,1.62,-.02),(3.06,4.48,-1.02)])
MUSIC='hist8_berlin/song.wav';SB=B;PH=0.;HOOKG=.50
SONG=[(0,0,12),(12,12,BEATS-12)]
if __name__=='__main__':print(BEATS,END,{k:round(v*B,2) for k,v in ST.items()},{k:v for k,v in ST.items()})
