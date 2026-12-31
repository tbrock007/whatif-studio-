"""plan.py : the edit. every shot sits on the beat grid"""
B=60/135.;W_,Y_,R_,G_,B_=(255,250,236),(255,206,60),(255,92,72),(150,226,140),(150,210,255)
SH=[('h1',4,[]),('h2',4,[]),('h3',4,[]),
('s1',4,[(0,'PARIS, 1911.',Y_,1.2),(2,'THE LOUVRE IS CLOSED.',W_,1.05)]),
('s2',4,[(0,'A HANDYMAN WALKS IN',W_,1.),(2,'DRESSED LIKE STAFF.',Y_,1.15)]),
('s3',4,[(0,'HE HELPED BUILD',W_,1.),(2,'HER GLASS CASE.',B_,1.3)]),
('s4',4,[(0,'SO HE KNOWS HOW',W_,1.),(2,'TO TAKE IT APART.',Y_,1.2)]),
('s5',4,[(0,'HE GETS TO THE EXIT.',W_,1.),(2,'LOCKED.',R_,1.7)]),
('s6',4,[(0,'HE TAKES OFF THE KNOB.',W_,1.),(2,'STILL LOCKED.',R_,1.35)]),
('s7',4,[(0,'A PLUMBER SHOWS UP.',Y_,1.05),(2,'UH OH.',R_,1.8)]),
('s8',4,[(0,'THE PLUMBER',W_,1.05),(2,'LETS HIM OUT.',G_,1.4)]),
('s9',4,[(0,'A WHOLE DAY',W_,1.1),(2,'GOES BY.',Y_,1.5)]),
('s10',4,[(0,'AN ARTIST ASKS',W_,1.),(2,'WHERE SHE WENT.',Y_,1.25)]),
('s11',4,[(0,'THEY FIGURE SHE\'S',W_,1.),(2,'GETTING PHOTOS TAKEN.',B_,1.1)]),
('s12',4,[(0,'SHE IS NOT',W_,1.1),(2,'GETTING PHOTOS TAKEN.',R_,1.1)]),
('s13a',1,[(0,'GONE.',Y_,1.9)]),('s13b',1,[(0,'GONE.',Y_,1.9)]),('s13c',1,[(0,'GONE.',R_,1.9)]),('s13d',1,[(0,'GONE!',R_,2.1)]),
('s14',4,[(0,'POLICE SEARCH',W_,1.05),(2,'EVERYBODY.',R_,1.5)]),
('s15',4,[(0,'THEY EVEN QUESTION',W_,1.),(2,'PICASSO.',Y_,1.7)]),
('s16',4,[(0,'THOUSANDS LINE UP',Y_,1.05),(2,'TO SEE THE EMPTY WALL.',W_,1.05)]),
('s17',4,[(0,'THEY QUESTION THE HANDYMAN.',W_,1.),(2,'TWICE.',R_,1.8)]),
('s18',4,[(0,'THEY SEND A DETECTIVE',W_,1.),(2,'TO HIS ROOM.',Y_,1.35)]),
('s19',6,[]),
('s20',4,[(0,'TWO YEARS.',R_,1.5),(2,'IN A TRUNK.',W_,1.35)]),
('s21',4,[(0,'THEN HE TRIES',W_,1.),(2,'TO SELL HER.',Y_,1.4)]),
('s22',4,[(0,'HE SIGNS THE LETTER',W_,1.),(2,'"LEONARDO."',Y_,1.45)]),
('s23',4,[(0,'THE DEALER',W_,1.05),(2,'CALLS THE COPS.',R_,1.25)]),
('s24',4,[(0,'THE COPS ALREADY HAD',W_,1.),(2,'HIS THUMBPRINT.',R_,1.25)]),
('s25',4,[(0,'HE SAYS HE DID IT',W_,1.),(2,'FOR ITALY.',G_,1.6)]),
('s26',4,[(0,'HE\'D WRITTEN HIS DAD',W_,1.),(2,'ABOUT GETTING RICH.',Y_,1.15)]),
('s27',4,[(0,'HE GETS',W_,1.05),(2,'SEVEN MONTHS.',R_,1.35)]),
('s28',4,[(0,'BEFORE THIS?',W_,1.1),(2,'SHE WASN\'T THAT FAMOUS.',Y_,1.05)]),
('s29',4,[(0,'AFTER?',W_,1.3),(2,'100,000 PEOPLE. 2 DAYS.',R_,1.05)]),
('s30',4,[(0,'NOW?',W_,1.4),(2,'8 MILLION A YEAR.',Y_,1.2)]),
('s31',4,[(0,'THE BEST THING THAT',W_,1.),(2,'EVER HAPPENED TO HER?',Y_,1.1)]),
('s32',8,[(0,'GETTING STOLEN.',R_,1.35)])]
ST={};t=0
for s,b,_ in SH:ST[s]=t;t+=b
BEATS=t;END=BEATS*B;TURN='s19'
GROUPS=dict(n1=(2,3,4,2),n2=(2,2));HOOKC={'SOMEBODY STOLE':R_,'THE MONA LISA':Y_,'TO NOTICE':R_,'IT TOOK THEM A DAY':Y_,'RIGHT THERE':Y_}
GROUPS['n1']=(2,3,5,2)
VT=dict(n1=0.,n2=ST['s19']*B+.12);TEMPO=dict(n1=1.0,n2=1.0)
CUT=dict(n1=[(.05,2.64,-.03),(3.79,5.76,-.50)],n2=[(.10,.96,-.10),(2.04,3.2,-.78)])
MUSIC='hist6_monalisa/song.wav';SB=B;PH=0.;HOOKG=.50
SONG=[(0,0,12),(12,12,BEATS-12)]
if __name__=='__main__':print(BEATS,END,{k:round(v*B,2) for k,v in ST.items()},{k:v for k,v in ST.items()})
