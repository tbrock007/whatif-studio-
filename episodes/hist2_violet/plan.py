"""plan.py : the edit. every shot sits on the beat grid"""
B=60/135.;W_,Y_,R_,G_=(255,250,236),(255,206,60),(255,92,72),(120,226,214)
SH=[('h1',6,[]),('h2',6,[]),('h3',4,[]),
('s1',4,[(0,'1911.',Y_,1.2),(1,'THE BIGGEST SHIP ON EARTH.',W_,.95)]),
('s2',4,[(0,'VIOLET',W_,.9),(2,'SERVES THE TEA.',Y_,1.1)]),
('s3',4,[(0,'THEN IT CRASHES',W_,.9),(2,'INTO A WARSHIP.',R_,1.15)]),
('s4',4,[(0,'SHE JUST',W_,.9),(2,'WALKS AWAY.',Y_,1.25)]),
('s5',4,[(0,'1912.',Y_,1.),(2,'NEW JOB.',W_,1.35)]),
('s6',4,[(0,'NEW SHIP.',W_,1.),(2,'"UNSINKABLE."',Y_,1.2)]),
('s7',2,[(0,'ICEBERG.',G_,1.5)]),('s8',2,[(0,'OF COURSE.',W_,1.2)]),
('s9',4,[(0,"SHE'S IN",W_,.9),(2,'LIFEBOAT 16.',Y_,1.3)]),
('s10',4,[(0,'AN OFFICER YELLS',W_,.85),(2,'"HERE!"',Y_,1.6)]),
('s11',4,[(0,"IT'S A",W_,.9),(2,'BABY.',Y_,1.7)]),
('s12',4,[(0,'OVER 1,500 PEOPLE',W_,.85),(2,'NEVER MADE IT HOME.',W_,.95)]),
('s13',4,[(0,'NEXT MORNING',W_,.85),(2,'A STRANGER GRABS IT.',Y_,1.)]),
('s14',4,[(0,'AND RUNS.',W_,1.1),(2,'NOT ONE WORD.',R_,1.15)]),
('s15',4,[(0,'BUT WHAT DID',W_,.85),(2,'VIOLET MISS?',Y_,1.2)]),
('s16',4,[(0,'HER',W_,.9),(1,'TOOTHBRUSH.',G_,1.4)]),
('s17',4,[(0,'1916.',Y_,1.2),(2,'SISTER SHIP NUMBER 3.',W_,1.)]),
('s18',4,[(0,'IT HITS',W_,.9),(2,'A MINE.',R_,1.6)]),
('s19',4,[(0,'EVERYONE RUNS OUT.',W_,.95),(2,'SHE RUNS IN.',Y_,1.25)]),
('s20',4,[(0,'FOR THE DAMN',W_,.95),(2,'TOOTHBRUSH.',G_,1.45)]),
('s21',4,[(0,'THE PROPELLERS',W_,.9),(2,'SUCK HER BOAT IN.',R_,1.1)]),
('s22',2,[(0,"SHE CAN'T SWIM.",W_,1.1)]),('s23',2,[(0,'SHE JUMPS.',Y_,1.35)]),
('s24',4,[(0,'HER HEAD HITS',W_,.9),(2,'THE SHIP.',R_,1.5)]),
('s25',6,[]),
('s26',4,[(0,'YEARS LATER',W_,.9),(2,'A DOCTOR LOOKS.',Y_,1.1)]),
('s27',4,[(0,'IT WAS A',W_,.9),(1,'FRACTURED SKULL.',R_,1.15)]),
('s28',4,[(0,'SHE HAD',W_,.9),(2,'NO IDEA.',Y_,1.5)]),
('s29',4,[(0,'SO SHE QUIT,',W_,1.),(2,'RIGHT?',Y_,1.5)]),
('s30',2,[(0,'NOPE.',W_,1.9)]),
('s31',4,[(0,'BACK TO WORK.',W_,.95),(2,'ON THE OLYMPIC.',Y_,1.15)]),
('s32',4,[(0,'42 YEARS',Y_,1.3),(2,'AT SEA.',W_,1.2)]),
('s33',4,[(0,'THEN SHE RETIRES.',W_,.9),(2,'THE PHONE RINGS.',Y_,1.1)]),
('s34',4,[(0,'"I WAS',W_,1.1),(2,'THAT BABY."',Y_,1.35)]),
('s35',2,[(0,'CLICK.',R_,1.7)]),
('s36',8,[(1,"WE STILL DON'T KNOW",W_,.9),(3,'WHO CALLED.',Y_,1.4)])]
ST={};t=0
for s,b,_ in SH:ST[s]=t;t+=b
BEATS=t;END=BEATS*B
TURN='s25';DROP='s1'
if __name__=='__main__':print(BEATS,END,{k:round(v*B,2) for k,v in ST.items()})
GROUPS=dict(n1=(2,1,2,3,1,2,3),n2=(2,2));HOOKC={'THE TITANIC':Y_,'SHIP DISASTER':R_,'OR HER LAST':Y_,'A HEADACHE':Y_}
VT=dict(n1=0.,n2=ST['s25']*B+.10);TEMPO=dict(n1=1.0,n2=1.0)
CUT=dict(n1=[(.12,2.35,-.08),(3.42,5.75,-.785),(6.38,7.44,-1.045)],n2=[(0,2.48,0)])   # narrator take b: (from, to, shift)
MUSIC='hist2_violet/music_bass.wav';SB=60/135.04;PH=.450;HOOKG=1.25          # downbeat of the song is beat 1 mod 4
SONG=[(0,1,16),(16,17,88),(110,97,44)]                                  # (video beat, song beat, length); muffled under the narrator, silent for the headache, natural ending on the last shot
