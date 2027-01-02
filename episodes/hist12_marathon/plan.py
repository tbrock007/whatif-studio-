"""plan.py : the 1904 Olympic marathon, St. Louis. funk leads, rave is the chase, the car and the finish. feet are the drum"""
B=60/136.;W_,Y_,R_,G_,B_=(255,250,236),(255,206,60),(255,92,72),(150,226,140),(150,210,255)
SH=[('h1',4,[]),('h2',4,[]),('h3',2,[]),('h4',6,[]),
('s1',4,[(0,'ST. LOUIS, 1904.',W_,1.2),(2,'32 RUNNERS.',Y_,1.5)]),
('s2',4,[(0,'IT\'S OVER 90 DEGREES.',R_,1.05),(2,'THE ROAD IS DUST.',W_,1.15)]),
('s3',4,[(0,'WATER STOPS?',W_,1.25),(2,'ONE.',R_,2.2)]),
('s4',4,[(0,'THE BOSS DID THAT',W_,1.1),(2,'ON PURPOSE.',R_,1.5)]),
('s5',4,[(0,'THE GUY FROM CUBA',W_,1.1),(2,'SHOWS UP IN PANTS.',Y_,1.2)]),
('s6',4,[(0,'SO SOMEBODY',W_,1.25),(2,'CUTS THEM.',Y_,1.6)]),
('s7',4,[(0,'HE GETS HUNGRY.',W_,1.15),(2,'EATS BAD APPLES.',G_,1.25)]),
('s8',4,[(0,'GETS CRAMPS.',W_,1.25),(2,'TAKES A NAP.',Y_,1.45)]),
('s9',4,[(0,'ONE RUNNER GETS',W_,1.15),(2,'CHASED BY DOGS.',R_,1.3)]),
('s10',4,[(0,'A WHOLE MILE',W_,1.3),(2,'THE WRONG WAY.',R_,1.35)]),
('s11',4,[(0,'MILE 9. FRED LORZ',W_,1.1),(2,'GETS A CRAMP.',Y_,1.35)]),
('s12',4,[(0,'SO HE GETS IN',W_,1.2),(2,'A CAR.',Y_,2.1)]),
('s13',4,[(0,'HE RIDES',W_,1.4),(2,'11 MILES.',Y_,1.9)]),
('s14',4,[(0,'THEN THE CAR',W_,1.25),(2,'BREAKS DOWN.',R_,1.4)]),
('s15',4,[(0,'SO HE JOGS IN.',W_,1.2),(2,'FIRST PLACE!',G_,1.6)]),
('s16',4,[(0,'HE POSES WITH THE',W_,1.05),(2,'PRESIDENT\'S DAUGHTER.',Y_,1.05)]),
('s17',4,[(0,'SOMEBODY SNITCHES.',R_,1.15),(2,'HE SAYS IT\'S A JOKE.',W_,1.1)]),
('s18',12,[]),
('s19',4,[(0,'THEY MIX IT',W_,1.3),(2,'WITH RAW EGG.',Y_,1.35)]),
('s20',4,[(0,'THEN MORE POISON.',R_,1.15),(2,'AND BRANDY.',Y_,1.5)]),
('s21',4,[(0,'HE STARTS',W_,1.35),(2,'SEEING THINGS.',G_,1.3)]),
('s22',4,[(0,'HE THINKS THE FINISH IS',W_,1.),(2,'20 MILES AWAY.',R_,1.3)]),
('s23',8,[(0,'SO THEY CARRY HIM.',Y_,1.15),(4,'LEGS STILL RUNNING.',W_,1.1)]),
('s24',4,[(0,'HE WINS GOLD.',Y_,1.35),(2,'SLOWEST WINNER EVER.',W_,1.1)]),
('s25',4,[(0,'THE APPLE GUY?',W_,1.2),(2,'FOURTH.',G_,1.9)]),
('s26',4,[(0,'THE DOG GUY?',W_,1.3),(2,'NINTH.',G_,1.9)]),
('s27',4,[(0,'AND THE CAR GUY?',W_,1.15),(2,'GOES TO BOSTON.',Y_,1.25)]),
('s29',4,[(0,'WINS THAT MARATHON.',G_,1.1),(2,'ON FOOT.',Y_,1.9)]),
('s28',8,[(0,'WE ALL KNOW SOMEBODY',W_,1.05),(4,'WHO\'D TAKE THE CAR.',Y_,1.15)])]
ST={};t=0
for s,b,_ in SH:ST[s]=t;t+=b
BEATS=t;END=BEATS*B;TURN='s18'
GROUPS=dict(n1=(3,2,3,3,4,3),n2=(2,3,2,2));HOOKC={'TOOK A CAR':R_,'THE WEIRD ONE':Y_,'ONE PROBLEM':R_,'RAT POISON':G_}
VT=dict(n1=-.05,n2=ST['s18']*B+.15);TEMPO=dict(n1=1.0,n2=1.0);CUT={}
# runners left. 32 and 14 are real, when each man dropped out is not in the sources, so the steps between are just counting
CNT=[('s1',32),('s2',31),('s3',29),('s4',28),('s6',27),('s8',25),('s9',24),('s11',22),('s13',20),('s14',19),('s15',18),('s17',17),('s19',16),('s21',15),('s22',14)]
def left(b):
    if b<ST['s1'] or b>=ST['s25'] or ST['s18']<=b<ST['s19']:return None
    return [v for k,v in CNT if ST[k]<=b][-1]
if __name__=='__main__':print(BEATS,END,ST,[left(i) for i in range(16,136,4)])
