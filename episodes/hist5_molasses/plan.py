"""plan.py : the edit. every shot sits on the beat grid"""
B=60/135.;W_,Y_,R_,G_=(255,250,236),(255,206,60),(255,92,72),(255,170,80)
SH=[('h1',4,[]),('h2',4,[]),('h3',4,[]),
('s1',4,[(0,'BOSTON, 1915.',Y_,1.15),(2,'A GIANT TANK GOES UP.',W_,1.05)]),
('s2',4,[(0,'2.3 MILLION GALLONS',Y_,1.05),(2,'OF MOLASSES.',G_,1.4)]),
('s3',4,[(0,'THE GUY IN CHARGE?',W_,1.),(2,'NOT AN ENGINEER.',R_,1.2)]),
('s4',4,[(0,'DID HE TEST IT?',W_,1.05),(2,'NOPE.',R_,1.8)]),
('s5',4,[(0,'SO IT LEAKS.',G_,1.25),(2,'FROM DAY ONE.',W_,1.15)]),
('s6',4,[(0,'KIDS SHOW UP',W_,1.),(2,'WITH BUCKETS.',Y_,1.35)]),
('s7',4,[(0,'IT GROANS',R_,1.3),(2,'EVERY TIME THEY FILL IT.',W_,1.05)]),
('s8',4,[(0,'PEOPLE COMPLAIN.',W_,1.),(2,'SO HE FIXES IT.',Y_,1.2)]),
('s9',4,[(0,'WITH PAINT.',Y_,1.35),(2,'BROWN PAINT.',G_,1.4)]),
('s10',4,[(0,'NOW YOU CAN\'T',W_,1.),(2,'SEE THE LEAK.',Y_,1.35)]),
('s11',4,[(0,'JANUARY 15, 1919.',Y_,1.1),(2,'LUNCHTIME.',W_,1.35)]),
('s12',4,[(0,'THEY HEAR A RUMBLE.',W_,1.),(2,'MUST BE THE TRAIN.',Y_,1.1)]),
('s13',4,[(0,'IT\'S NOT',W_,1.),(2,'THE TRAIN.',R_,1.5)]),
('s14a',1,[(0,'POP.',Y_,1.9)]),('s14b',1,[(0,'POP.',Y_,1.9)]),('s14c',1,[(0,'POP.',R_,1.9)]),('s14d',1,[(0,'OH NO.',R_,1.9)]),
('s15',4,[(0,'THE WHOLE TANK',W_,1.),(2,'BURSTS.',R_,1.8)]),
('s16',4,[(0,'25 FEET HIGH.',Y_,1.2),(2,'35 MILES AN HOUR.',R_,1.2)]),
('s17',4,[(0,'IT SHOVES A FIREHOUSE',W_,1.),(2,'OFF ITS FOUNDATION.',R_,1.1)]),
('s18',4,[(0,'KNOCKS A TRAIN',W_,1.),(2,'OFF THE TRACKS.',R_,1.25)]),
('s19',4,[(0,'116 SAILORS',Y_,1.15),(2,'WADE IN TO HELP.',W_,1.15)]),
('s20',4,[(0,'21 PEOPLE DIED.',W_,1.1),(2,'150 WERE HURT.',W_,1.1)]),
('s21',4,[(0,'EVERYBODY ASKS THE COMPANY',W_,1.),(2,'WHAT HAPPENED.',Y_,1.3)]),
('s22',6,[]),
('s23',4,[(0,'THEIR STORY? A BOMB.',R_,1.1),(2,'SURE IT WAS.',W_,1.1)]),
('s24',4,[(0,'SO THEY GO TO COURT',W_,1.),(2,'FOR THREE YEARS.',Y_,1.2)]),
('s25',4,[(0,'THE STEEL?',W_,1.1),(2,'WAY TOO THIN.',R_,1.35)]),
('s26',4,[(0,'THE BOMB?',W_,1.1),(2,"THERE WASN'T ONE.",Y_,1.15)]),
('s27',4,[(0,'THE VERDICT?',W_,1.),(2,'IT WAS THE COMPANY.',R_,1.15)]),
('s28',4,[(0,'CLEANUP TAKES WEEKS.',W_,1.),(2,'WITH FIRE HOSES.',(150,214,255),1.15)]),
('s29',4,[(0,'THE HARBOR',W_,1.),(2,'TURNS BROWN.',G_,1.4)]),
('s30',4,[(0,'DECADES LATER',W_,1.),(2,'YOU CAN STILL SMELL IT.',Y_,1.05)]),
('s31',4,[(0,'NOW ENGINEERS',W_,1.),(2,'HAVE TO SIGN THEIR PLANS.',Y_,1.05)]),
('s32',8,[(0,'"SLOW AS MOLASSES?"',W_,1.05),(4,'RUN.',R_,2.2)])]
ST={};t=0
for s,b,_ in SH:ST[s]=t;t+=b
BEATS=t;END=BEATS*B;TURN='s22'
# ages inside cut(): hook "it's syrup" lands on the third shot, "anarchists" after a held breath
GROUPS=dict(n1=(3,3,3,2),n2=(2,1));HOOKC={"COULDN'T OUTRUN THIS":R_,"IT'S SYRUP":G_,'ANARCHISTS':R_,'THE FASTEST MAN':Y_}
VT=dict(n1=0.,n2=ST['s22']*B+.10);TEMPO=dict(n1=1.0,n2=1.0)
MUSIC='hist5_molasses/song.wav';SB=B;PH=0.;HOOKG=.50
SONG=[(0,0,12),(12,12,BEATS-12)]
CUT=dict(n1=[(.03,4.02,-.03),(5.62,6.48,-1.32)],n2=[(.05,1.08,0),(2.34,3.52,-1.04)])
if __name__=='__main__':print(BEATS,END,{k:round(v*B,2) for k,v in ST.items()})
