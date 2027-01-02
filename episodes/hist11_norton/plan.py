"""plan.py : Emperor Norton, San Francisco 1859 to 1880. rave and funk blocks at 136 bpm, the money stamp is the drum"""
B=60/136.;W_,Y_,R_,G_,B_=(255,250,236),(255,206,60),(255,92,72),(150,226,140),(150,210,255)
SH=[('h1',4,[]),('h2',4,[]),('h3',4,[]),('h4',4,[]),
('s1',4,[(0,'SAN FRANCISCO, 1859.',W_,1.1),(2,'MEET THE EMPEROR.',Y_,1.2)]),
('s2',4,[(0,'HE\'D LOST IT ALL',W_,1.15),(2,'BUYING RICE.',R_,1.45)]),
('s3',4,[(0,'FIRST BIG ORDER?',W_,1.15),(2,'FIRE CONGRESS.',Y_,1.35)]),
('s4',4,[(0,'CONGRESS',W_,1.35),(2,'KEEPS WORKING.',R_,1.3)]),
('s5',4,[(0,'SO HE ORDERS THE ARMY',W_,1.),(2,'TO KICK THEM OUT.',Y_,1.2)]),
('s6',4,[(0,'THE ARMY',W_,1.35),(2,'STAYS HOME.',R_,1.45)]),
('s7',4,[(0,'HE ADDS A TITLE.',W_,1.15),(2,'PROTECTOR OF MEXICO.',Y_,1.1)]),
('s8',4,[(0,'MEXICO',W_,1.5),(2,'DID NOT ASK.',R_,1.4)]),
('s9',4,[(0,'THEN A COP',W_,1.25),(2,'ARRESTS HIM.',R_,1.45)]),
('s10',4,[(0,'THE WHOLE CITY',W_,1.2),(2,'IS FURIOUS.',R_,1.5)]),
('s11',4,[(0,'THE POLICE CHIEF',W_,1.1),(2,'SAYS SORRY.',Y_,1.5)]),
('s12',4,[(0,'NOW EVERY COP',W_,1.2),(2,'SALUTES HIM.',Y_,1.45)]),
('s13',4,[(0,'1870 CENSUS. HIS JOB?',W_,1.05),(2,'EMPEROR.',Y_,1.8)]),
('s14',4,[(0,'HE SELLS HIS OWN MONEY.',W_,1.),(2,'50 CENTS A BILL.',G_,1.2)]),
('s15',4,[(0,'AND PEOPLE',W_,1.3),(2,'BUY IT.',G_,1.9)]),
('s16',4,[(0,'THEN HE ORDERS A BRIDGE',W_,1.),(2,'ACROSS THE WHOLE BAY.',Y_,1.1)]),
('s17',4,[(0,'NOBODY',W_,1.5),(2,'BUILDS IT.',R_,1.6)]),
('s18',12,[]),
('s19',4,[(0,'RENT?',W_,1.5),(2,'50 CENTS A NIGHT.',Y_,1.15)]),
('s20',4,[(0,'JANUARY 8, 1880.',W_,1.15),(2,'HE DIES IN THE STREET.',R_,1.1)]),
('s21',4,[(0,'IN HIS POCKETS?',W_,1.15),(2,'A FEW DOLLARS.',Y_,1.3)]),
('s22',4,[(0,'SO WHO COMES TO SEE',W_,1.),(2,'A FAKE EMPEROR?',R_,1.25)]),
('s23',8,[(0,'10,000 PEOPLE.',Y_,1.35),(4,'IN ONE DAY.',W_,1.5)]),
('s24',4,[(0,'OLD FRIENDS BUY HIM',W_,1.),(2,'A FANCY COFFIN.',Y_,1.25)]),
('s25',4,[(0,'THE HEADLINE?',W_,1.2),(2,'THE KING IS DEAD.',Y_,1.2)]),
('s26',4,[(0,'OH. AND THAT BRIDGE?',W_,1.05),(2,'1936.',Y_,2.0)]),
('s27',4,[(0,'THEY BUILT IT.',G_,1.4),(2,'RIGHT WHERE HE SAID.',W_,1.1)]),
('s28',8,[(0,'EVERY FRIEND GROUP',W_,1.1),(4,'HAS AN EMPEROR.',Y_,1.3)])]
ST={};t=0
for s,b,_ in SH:ST[s]=t;t+=b
BEATS=t;END=BEATS*B;TURN='s18'
GROUPS=dict(n1=(3,3,4,4,4),n2=(2,3,3,2));HOOKC={'A BROKE MAN':Y_,'HE WAS THE EMPEROR':Y_,'OF THE UNITED STATES':Y_,'SO THEY PRINTED IT':R_,'ONE PROBLEM':R_,'RENTED ROOM':Y_}
VT=dict(n1=-.05,n2=ST['s18']*B);TEMPO=dict(n1=1.0,n2=1.0);CUT={}
# the day he is on. 25, 109, 2329, 2683, 3971, 4749 and 7418 are real day counts from Sept 17 1859, the steps between them are just counting
CNT=[('s1',0,1),('s2',0,2),('s3',0,24),('s3',2,25),('s4',0,26),('s4',2,60),('s5',0,108),('s5',2,109),('s6',0,140),('s6',2,300),('s7',0,1800),('s7',2,2329),('s8',0,2330),('s8',2,2500),('s9',0,2683),('s10',0,2683),('s11',0,2684),('s12',0,2685),('s12',2,2700),('s13',0,3800),('s13',2,3971),('s14',0,4040),('s15',0,4200),('s16',0,4700),('s16',2,4749),('s17',0,4750),('s17',2,4900),('s19',0,7200),('s19',3,7416),('s20',0,7418)]
def days(b):
    if b<ST['s1'] or b>=ST['s22'] or ST['s18']<=b<ST['s19'] or ST['s2']<=b<ST['s3']:return None
    L=[(ST[k]+o,v) for k,o,v in CNT]
    if b>=L[-1][0]:return 7418
    for (a,x),(c,y) in zip(L,L[1:]):
        if a<=b<c:st=.5 if y-x>20 else 1;k=(b-a)//st*st/(c-a);return int(x+(y-x)*k)
if __name__=='__main__':print(BEATS,END,ST,[days(i/2) for i in range(32,220)])
