"""plan.py : Ten Cent Beer Night, Cleveland 1974. every shot on the beat grid, cups are the drums"""
B=60/135.;W_,Y_,R_,G_,B_=(255,250,236),(255,206,60),(255,92,72),(150,226,140),(150,210,255)
SH=[('h1',4,[]),('h2',4,[]),('h3',4,[]),('h4',4,[]),
('s1',4,[(0,'CLEVELAND, 1974.',Y_,1.2),(2,'NOBODY SHOWS UP.',W_,1.15)]),
('s2',4,[(0,'SO THE TEAM',W_,1.15),(2,'GETS AN IDEA.',Y_,1.3)]),
('s3',4,[(0,'BEER FOR A DIME.',Y_,1.25),(2,'IT WAS 65 CENTS.',W_,1.1)]),
('s4',4,[(0,'25,000 PEOPLE',Y_,1.3),(2,'SHOW UP.',W_,1.4)]),
('s5',4,[(0,'SIX AT A TIME.',W_,1.2),(2,'GO BACK ANYTIME.',Y_,1.2)]),
('s6',4,[(0,'THE STANDS',W_,1.25),(2,'CAN\'T KEEP UP.',R_,1.3)]),
('s7',4,[(0,'SO THEY POUR IT',W_,1.05),(2,'OFF THE TRUCK.',Y_,1.3)]),
('s8',4,[(0,'A LADY RUNS OUT',W_,1.05),(2,'TO KISS THE UMP.',Y_,1.2)]),
('s9',4,[(0,'A NAKED GUY',Y_,1.3),(2,'SLIDES INTO SECOND.',W_,1.1)]),
('s10',4,[(0,'A FATHER AND SON',W_,1.05),(2,'MOON EVERYBODY.',Y_,1.25)]),
('s11',4,[(0,'FIRECRACKERS!',R_,1.5)]),
('s12',4,[(0,'NINTH INNING.',W_,1.25),(2,'IT\'S A TIE!',Y_,1.6)]),
('s13',4,[(0,'THE HOME TEAM',W_,1.15),(2,'IS ABOUT TO WIN.',G_,1.2)]),
('s14',4,[(0,'THEN A FAN WANTS',W_,1.05),(2,'A PLAYER\'S HAT.',R_,1.3)]),
('s15',4,[(0,'THE PLAYER FALLS.',W_,1.1),(2,'HIS TEAM PANICS.',R_,1.2)]),
('s16',4,[(0,'THEY RUN OUT',W_,1.2),(2,'WITH BATS.',R_,1.6)]),
('s17',4,[(0,'THE FANS RUN OUT',W_,1.05),(2,'WITH CHAIRS.',R_,1.5)]),
('s18',4,[(0,'THEY\'RE',W_,1.2),(1,'SURROUNDED.',R_,1.6)]),
('s19',12,[]),
('s20',4,[(0,'HOME TEAM',Y_,1.35),(2,'VS. THEIR OWN FANS.',R_,1.15)]),
('s21',4,[(0,'THE UMP CATCHES',W_,1.1),(2,'A FLYING SEAT.',R_,1.35)]),
('s22',4,[(0,'HE CALLS IT.',W_,1.3),(2,'HOME TEAM LOSES.',R_,1.2)]),
('s23',4,[(0,'OFFICIAL SCORE?',W_,1.1),(2,'9 TO 0.',Y_,1.9)]),
('s24',4,[(0,'FANS STEAL THE BASES.',Y_,1.1),(2,'LIKE, TAKE THEM HOME.',W_,1.05)]),
('s25',4,[(0,'TOTAL BEERS?',W_,1.25),(2,'ABOUT 60,000.',Y_,1.45)]),
('s26',4,[(0,'THE UMP SAID HE\'D ONLY',W_,1.),(2,'SEEN THAT AT A ZOO.',Y_,1.15)]),
('s27',4,[(0,'TWO WEEKS LATER',W_,1.1),(2,'THEY DID IT AGAIN.',R_,1.2)]),
('s28',4,[(0,'SAME CHEAP BEER.',W_,1.1),(2,'TWO EACH.',Y_,1.7)]),
('s29',4,[(0,'41,000 PEOPLE.',Y_,1.25),(2,'ZERO RIOTS.',G_,1.45)]),
('s30',8,[(0,'AND WE ALL KNOW A GUY',W_,1.05),(4,'WHO\'D STILL HAVE THE BASE.',Y_,1.)])]
ST={};t=0
for s,b,_ in SH:ST[s]=t;t+=b
BEATS=t;END=BEATS*B;TURN='s19'
GROUPS=dict(n1=(3,3,4,3,2),n2=(4,3,2,3));HOOKC={'FIGHT THEIR OWN FANS':R_,'TEN-CENT BEER':Y_,'GRABBED BATS TOO':Y_,'THE OTHER GUYS':R_}
VT=dict(n1=-.36,n2=ST['s19']*B+.30);TEMPO=dict(n1=1.0,n2=1.0);CUT={}
MUSIC='hist9_beer/song.wav';SB=B;PH=0.;HOOKG=.9;SONG=[(0,0,BEATS)]
# beers on the counter at each beat : one cup, one cup, one cup, then it gets away from everybody (the 60,000 total is the real estimate)
CNT=[(16,1),(20,2),(24,3),(28,12),(30,90),(32,400),(34,1100),(36,2400),(40,5200),(44,9000),(48,14000),(52,21000),(56,30000),(60,36000),(88,48000),(100,50000),(120,57000),(122,60000)]
def beers(b):
    if b<16:return None
    if b<28:return 1+int((b-16)//4)
    if b>=122:return 60000
    for (a,x),(c,y) in zip(CNT,CNT[1:]):
        if a<=b<c:st=2 if a<36 else 1 if a<44 else .5 if a<52 else .25;k=(b-a)//st*st/(c-a);return int(x+(y-x)*k)
if __name__=='__main__':print(BEATS,END,ST,[beers(i) for i in range(16,126,4)])
