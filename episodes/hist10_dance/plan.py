"""plan.py : The Dancing Plague, Strasbourg 1518. feet are the drums. the song only exists when the city hires a band, and stops when they ban it"""
B=60/135.;W_,Y_,R_,G_,B_=(255,250,236),(255,206,60),(255,92,72),(150,226,140),(150,210,255)
SH=[('h1',4,[]),('h2',4,[]),('h3',4,[]),
('s1',4,[(0,'STRASBOURG, 1518.',Y_,1.2),(2,'NO MUSIC ANYWHERE.',W_,1.1)]),
('s2',4,[(0,'A WOMAN WALKS OUT',W_,1.05),(2,'AND STARTS DANCING.',Y_,1.15)]),
('s3',4,[(0,'HER HUSBAND',W_,1.2),(2,'BEGS HER TO STOP.',R_,1.15)]),
('s4',4,[(0,'SHE GOES',W_,1.2),(2,'FOR DAYS.',Y_,1.6)]),
('s5',4,[(0,'THEN THE NEIGHBORS',W_,1.05),(2,'JOIN IN.',Y_,1.6)]),
('s6',4,[(0,'ONE WEEK LATER?',W_,1.15),(2,'30 PEOPLE.',Y_,1.5)]),
('s7',4,[(0,'NOBODY CAN',W_,1.2),(2,'STOP.',R_,1.9)]),
('s8',4,[(0,'ONE MONTH LATER?',W_,1.1),(2,'UP TO 400.',R_,1.55)]),
('s9',4,[(0,'PEOPLE START',W_,1.15),(2,'COLLAPSING.',R_,1.5)]),
('s10',4,[(0,'SO THE CITY',W_,1.15),(2,'ASKS THE DOCTORS.',Y_,1.15)]),
('s11',4,[(0,'THE CURE?',W_,1.35),(2,'MORE DANCING.',R_,1.35)]),
('s12',4,[(0,'THEY BUILD A STAGE.',Y_,1.1)]),
('s13',4,[(0,'THEY HIRE A BAND.',Y_,1.2)]),
('s14',4,[(0,'THEY EVEN PAY',W_,1.15),(2,'BACKUP DANCERS.',Y_,1.2)]),
('s15',4,[(0,'PEOPLE WATCHING',W_,1.1),(2,'JOIN IN TOO.',R_,1.35)]),
('s16',4,[(0,'IT GETS',W_,1.2),(2,'SO MUCH WORSE.',R_,1.25)]),
('s17',4,[(0,'SOME OF THEM',W_,1.15),(2,'DANCE TO DEATH.',R_,1.2)]),
('s18',12,[]),
('s19',4,[(0,'NEW PLAN:',W_,1.35),(2,'BAN ALL MUSIC.',R_,1.3)]),
('s20',4,[(0,'EXCEPT AT WEDDINGS.',W_,1.1),(2,'STRINGS ONLY.',Y_,1.3)]),
('s21',4,[(0,'THEN THEY LOAD',W_,1.1),(2,'DANCERS IN WAGONS.',Y_,1.1)]),
('s22',4,[(0,'THREE DAYS',Y_,1.35),(2,'TO A HOLY SHRINE.',W_,1.15)]),
('s23',4,[(0,'PRIESTS GIVE THEM',W_,1.05),(2,'RED SHOES.',R_,1.6)]),
('s24',4,[(0,'AND IT JUST',W_,1.2),(2,'STOPS.',G_,1.9)]),
('s25',4,[(0,'WHY? NOBODY KNOWS.',W_,1.1),(2,'500 YEARS LATER.',Y_,1.2)]),
('s26',4,[(0,'BEST GUESS?',W_,1.3),(2,'STRESS.',R_,1.8)]),
('s27',4,[(0,'NO FOOD. NEW DISEASES.',W_,1.),(2,'EVERYBODY SNAPPED.',R_,1.15)]),
('s28',4,[(0,'ONE DOCTOR SAID SHE DID IT',W_,1.),(2,'TO ANNOY HER HUSBAND.',Y_,1.05)]),
('s29',8,[(0,'AND EVERY WEDDING STILL HAS',W_,1.),(4,'ONE OF HER.',Y_,1.6)])]
ST={};t=0
for s,b,_ in SH:ST[s]=t;t+=b
BEATS=t;END=BEATS*B;TURN='s18'
GROUPS=dict(n1=(3,3,4),n2=(2,3,2,2));HOOKC={"CAN'T STOP DANCING":R_,'NOT HAVING FUN':Y_,'HIRING A BAND':Y_,'DANCE MORE':R_}
VT=dict(n1=-.22,n2=ST['s18']*B+.50);TEMPO=dict(n1=1.0,n2=1.0);CUT={}
def dancers(b):
    """the number on screen. 1, 30 and 400 are from the records, the steps between them are just counting"""
    if b<ST['s1'] or b>=ST['s24']+3:return None
    for k,v in((14,0),(16,1),(20,1),(24,1)):pass
    if b<ST['s2']+2:return 0 if b<ST['s2']+1 else 1
    if b<ST['s5']:return 1
    if b<ST['s6']:return (1,2,4,7)[int(b-ST['s5'])]
    if b<ST['s6']+2:return (12,19)[int(b-ST['s6'])]
    if b<ST['s8']:return 30
    if b<ST['s8']+2:return 30+int((b-ST['s8'])*4)*44
    if b<ST['s24']+1:return 400
    return max(0,400-int((b-ST['s24']-1)*8+1)*50)
if __name__=='__main__':print(BEATS,END,ST,[dancers(i) for i in range(12,118,2)])
