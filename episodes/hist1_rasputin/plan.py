"""plan.py : the edit. every shot sits on the 135 bpm grid"""
B=60/135.;W_,Y_,R_,G_=(255,250,236),(255,206,60),(255,92,72),(150,226,96)
N=lambda *a:a
# id, beats, captions [(beat it lands on, text, colour, size)]
SH=[('h1',5,[]),('h2',4,[]),('h3',6,[]),('h4',5,[]),
('s1',4,[(0,'PETROGRAD,',W_,.8),(1,'DECEMBER 1916.',Y_,1.1)]),
('s2',4,[(0,'RASPUTIN HAD',W_,.8),(2,"THE EMPRESS'S EAR.",Y_,1.)]),
('s3',4,[(0,'THE NOBLES',W_,.8),(2,'HATED HIM.',R_,1.3)]),
('s4',4,[(0,'SO PRINCE FELIX',W_,.8),(2,'INVITED HIM OVER.',Y_,1.)]),
('s5',4,[(0,'JUST AFTER',W_,.8),(2,'MIDNIGHT.',Y_,1.35)]),
('s6',2,[(0,'POISONED CAKE?',G_,1.1)]),('s7',2,[(0,'HE ATE IT.',W_,1.3)]),
('s8',2,[(0,'POISONED WINE?',G_,1.1)]),('s9',2,[(0,'HE DRANK IT.',W_,1.2)]),
('s10',4,[(0,'2:30 A.M.',W_,.9),(2,'STILL FINE.',Y_,1.35)]),
('s11',4,[(0,'"IT\'S NOT',W_,.95),(1,'WORKING!"',R_,1.4)]),
('s12',2,[(0,'SO FELIX',W_,1.)]),('s13',2,[(0,'SHOT HIM.',R_,1.5)]),
('s14',4,[(0,'HE LOOKED',W_,.9),(2,'DEAD.',R_,1.6)]),
('s15',4,[(2,"HE WASN'T.",Y_,1.5)]),
('s16',4,[(0,'HE GOT',W_,.9),(1,'BACK UP.',R_,1.5)]),
('s17',4,[(0,'HE',W_,.9),(1,'RAN.',Y_,1.7)]),
('s18',4,[(0,'THEY SHOT HIM',W_,.95),(2,'AGAIN.',R_,1.7)]),
('s19',4,[(0,'TIED',Y_,1.1),(1,'HIM',Y_,1.1),(2,'UP.',Y_,1.1)]),
('s20',4,[(0,'THREW HIM IN',W_,.85),(2,'A FROZEN RIVER.',Y_,1.1)]),
('s21',4,[(0,'GREAT STORY.',W_,1.2)]),
('s22',6,[]),
('s23',4,[(0,'THE AUTOPSY FOUND',W_,.85),(1,'NO POISON.',G_,1.45)]),
('s24',4,[(0,'JUST BULLETS.',W_,.9),(2,'THREE OF THEM.',R_,1.15)]),
('s25',4,[(0,'ONE IN',W_,.9),(2,'THE FOREHEAD.',R_,1.2)]),
('s25b',4,[(0,'HIS DAUGHTER SAID',W_,.85),(2,'HE HATED SWEETS.',Y_,1.1)]),
('s26',4,[(0,'SO WHO TOLD US',W_,.9),(2,'ALL THE REST?',Y_,1.15)]),
('s27',4,[(2,'THE KILLER.',R_,1.5)]),
('s28',4,[(0,'HE PUT IT',W_,.9),(2,'IN A BOOK.',Y_,1.4)]),
('s29',4,[(0,'THEN HOLLYWOOD',W_,.9),(2,'MADE THE MOVIE.',Y_,1.1)]),
('s30',4,[(0,'SO HIS WIFE',W_,.9),(2,'SUED.',R_,1.7)]),
('s31',4,[(0,'AND SHE',W_,.9),(2,'WON.',Y_,1.8)]),
('s32',4,[]),
('s33',2,[(0,"THAT'S WHY MOVIES SAY:",W_,.9)]),
('s34',6,[]),
('s35',6,[(2,'STILL EATING.',Y_,1.3)])]
ST={};t=0
for s,b,_ in SH:ST[s]=t;t+=b
BEATS=t;END=BEATS*B
SONG=[(0,12,20),(20,32,32),(52,96,12),(64,112,12),(76,80,16),(98,32,12),(110,96,12),(122,112,32)]   # video beat, song beat, length
VT=dict(n1=.10,n2=(ST['s22']+1.65)*B);TEMPO=dict(n1=1.08,n2=1.0)
if __name__=='__main__':print(BEATS,END,{k:round(v*B,2) for k,v in ST.items()})
