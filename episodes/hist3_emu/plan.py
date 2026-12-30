"""plan.py : the edit. every shot sits on the beat grid"""
B=60/135.;W_,Y_,R_,G_=(255,250,236),(255,206,60),(255,92,72),(120,226,214)
SH=[('h1',8,[]),('h2',4,[]),('h3',4,[]),
('s1',4,[(0,'20,000 EMUS',Y_,1.2),(2,'SHOW UP.',W_,1.2)]),
('s2',4,[(0,'THEY WANT',W_,.95),(2,'THE WHEAT.',Y_,1.25)]),
('s3',4,[(0,'AND FENCES?',W_,1.),(2,'WHAT FENCES?',Y_,1.15)]),
('s4',4,[(0,'FARMERS BEG',W_,.95),(2,'THE ARMY FOR HELP.',Y_,1.05)]),
('s5',4,[(0,'THE ARMY SENDS',W_,.95),(2,'3 GUYS.',Y_,1.5)]),
('s6',2,[(0,'2 MACHINE GUNS.',W_,1.1)]),('s7',2,[(0,'10,000 BULLETS.',R_,1.15)]),
('s8',4,[(0,'AND A',W_,.9),(1,'CAMERA GUY.',Y_,1.3)]),
('s9',4,[(0,'DAY ONE.',Y_,1.15),(2,'50 EMUS.',W_,1.25)]),
('s10',4,[(0,'FIRE!',R_,1.5),(2,'THEY SCATTER.',W_,1.1)]),
('s11',4,[(0,'NEW PLAN.',W_,1.),(2,'AMBUSH.',Y_,1.5)]),
('s12',4,[(0,'1,000 EMUS',Y_,1.15),(2,'WALK RIGHT UP.',W_,1.1)]),
('s13',4,[(0,'THE GUN',W_,1.),(2,'JAMS.',R_,1.7)]),
('s14',4,[(0,'NEW PLAN.',W_,1.),(2,'GUN ON A TRUCK.',Y_,1.15)]),
('s15',4,[(0,'THE TRUCK',W_,.95),(2,"CAN'T CATCH THEM.",R_,1.1)]),
('s16',4,[(0,"IT'S TOO BUMPY",W_,.95),(2,'TO SHOOT.',Y_,1.3)]),
('s17',4,[(0,'ANOTHER TRUCK',W_,.95),(2,'JUST CRASHES.',R_,1.15)]),
('s18',4,[(0,'THE BIRDS HAVE',W_,.95),(2,'LOOKOUTS NOW.',Y_,1.15)]),
('s19',4,[(0,'2,500 BULLETS LATER',W_,.9),(2,'THE ARMY GOES HOME.',Y_,1.)]),
('s20',4,[(0,'ARMY CASUALTIES?',W_,.95),(2,'JUST THEIR DIGNITY.',Y_,1.)]),
('s21',4,[(0,'SO WHO GETS',W_,.95),(2,'THE MEDAL?',Y_,1.35)]),
('s22',6,[]),
('s23',4,[(0,'THE ARMY',W_,1.),(1,'COMES BACK.',R_,1.3)]),
('s24',2,[(0,'ROUND TWO.',Y_,1.4)]),
('s25',4,[(0,'9,860 BULLETS.',W_,1.1),(2,'986 BIRDS.',Y_,1.3)]),
('s26',4,[(0,'SO EXACTLY',W_,.95),(2,'10 BULLETS A BIRD.',Y_,1.05)]),
('s27',2,[(0,'SURE, BUDDY.',W_,1.35)]),
('s28',4,[(0,'THE REST',W_,1.),(2,'ARE STILL EATING.',Y_,1.1)]),
('s29',2,[(0,'1934. HELP?',W_,1.),(1,'NOPE.',R_,1.6)]),
('s30',2,[(0,'1943. HELP?',W_,1.),(1,'NOPE.',R_,1.6)]),
('s31',4,[(0,'1948. HELP?',W_,1.),(2,'HELL NO.',R_,1.6)]),
('s32',4,[(0,'TODAY THERE ARE',W_,.95),(2,'OVER 600,000 EMUS.',Y_,1.05)]),
('s33',4,[(0,'AND AUSTRALIA',W_,.95),(2,'PUT ONE ON ITS MONEY.',Y_,1.)]),
('s34',8,[(2,'THE BIRDS WON.',Y_,1.2)])]
ST={};t=0
for s,b,_ in SH:ST[s]=t;t+=b
BEATS=t;END=BEATS*B
TURN='s22'
GROUPS=dict(n1=(2,1,3,2,3),n2=(2,));HOOKC={'AUSTRALIA':Y_,'WITH BIRDS':Y_,'THE BIRDS WON':R_,'THE EMUS':Y_}
VT=dict(n1=0.,n2=ST['s22']*B+.95);TEMPO=dict(n1=1.0,n2=1.0)
if __name__=='__main__':print(BEATS,END,{k:round(v*B,2) for k,v in ST.items()})
CUT=dict(n1=[(.04,1.68,0),(1.74,3.62,-.14),(5.04,6.56,-1.46),(7.94,9.36,-2.54)],n2=[(0,1.45,0)])
MUSIC='hist3_emu/music_bass.wav';SB=60/134.98;PH=0.;HOOKG=1.25
SONG=[(0,0,16),(16,16,80),(102,88,44)]     # (video beat, song beat, length): muffled hook, main, silence for the medal, straight through to the song's own ending
