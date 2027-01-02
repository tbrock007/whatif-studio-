"""plan.py : Franz Stigler and Charlie Brown, Dec 20 1943. cut to the trending sound Fragments of Light by Neodigital (TikTok sound 7583033148331231233), played from its first second
measured : 92 bpm, a hit every 2 beats from 1.04 s, a HUGE hit every 8 beats from 20.62 s to 57.14 s, dead silence 39.9 to 41.4 s. the first shot is short so every later cut sits on those hits"""
B=5.2167/8;LEAD=1.04/B;W_,Y_,R_,G_,B_=(255,250,236),(255,206,60),(255,92,72),(150,226,140),(150,210,255)
SH=[('h1',LEAD,[(0,'ONE PULL OF THIS TRIGGER',W_,1.1)]),('h2',2,[(0,'AND 9 MEN DIE.',R_,1.5)]),('h3',2,[(0,'HE DOES THIS INSTEAD.',Y_,1.2)]),
('s1',4,[(0,'DECEMBER 20, 1943.',W_,1.1),(2,'5 MILES ABOVE GERMANY.',Y_,1.1)]),
('s2',4,[(0,'CHARLIE IS 21.',W_,1.25),(2,'FIRST MISSION IN CHARGE.',Y_,1.1)]),
('s3',4,[(0,'THE NOSE BLOWS OFF.',R_,1.2),(2,'AN ENGINE DIES.',R_,1.3)]),
('s4',4,[(0,'THEN A DOZEN FIGHTERS.',W_,1.05),(2,'FOR 10 MINUTES.',R_,1.35)]),
('s5',4,[(0,'CHARLIE BLACKS OUT.',W_,1.15),(2,'THEY FALL.',R_,1.75)]),
('s6',4,[(0,'HE WAKES UP',W_,1.3),(2,'JUST ABOVE THE TREES.',Y_,1.15)]),
('s7',2,[(0,'THEN HE LOOKS LEFT.',W_,1.15)]),
('s8',4,[(0,'A GERMAN FIGHTER.',R_,1.3),(2,'RIGHT THERE.',W_,1.55)]),
('s9',4,[(0,'HIS NAME IS FRANZ.',W_,1.15),(2,'2 BOMBERS DOWN TODAY.',R_,1.1)]),
('s10',4,[(0,'ONE MORE',W_,1.6),(2,'AND HE GETS THE MEDAL.',Y_,1.1)]),
('s11',4,[(0,'THEN HE SEES INSIDE.',W_,1.15),(2,'THEY CAN\'T FIGHT BACK.',R_,1.1)]),
('s12',4,[(0,'HIS OLD COMMANDER\'S RULE:',W_,1.),(2,'NEVER SHOOT A PARACHUTE.',Y_,1.05)]),
('s13',4,[(0,'TO FRANZ,',W_,1.5),(2,'THIS WAS A PARACHUTE.',Y_,1.1)]),
('s14',4,[(0,'SO HE FLIES BESIDE THEM.',W_,1.),(2,'GERMANY WON\'T SHOOT.',Y_,1.1)]),
('s15',4,[(0,'ALL THE WAY TO THE SEA.',W_,1.),(2,'THEN HE SALUTES.',Y_,1.25)]),
('s16',4,[(0,'AND HE\'S GONE.',W_,1.4),(2,'250 MILES TO ENGLAND.',Y_,1.1)]),
('s17',4,[(0,'THEY MAKE IT.',G_,1.6),(2,'BUT WHO WAS HE?',W_,1.35)]),
('s18',4,[(0,'CHARLIE GROWS OLD',W_,1.15),(2,'STILL WONDERING.',Y_,1.25)]),
('s19',4,[(0,'46 YEARS LATER,',W_,1.3),(2,'A LETTER FROM CANADA.',Y_,1.1)]),
('s20',4,[(0,'IT SAYS:',W_,1.3)]),
('s21',4,[(0,'NOW THEY GO FISHING.',W_,1.1),(2,'BEST FRIENDS.',G_,1.5)]),
('s22',4,[(0,'THE WAR TOOK',W_,1.3),(2,'FRANZ\'S BROTHER.',R_,1.3)]),
('s23',7,[(0,'THEN IT GAVE HIM',W_,1.2),(2,'ANOTHER ONE.',Y_,1.6)])]
ST={};t=0
for s,b,_ in SH:ST[s]=t;t+=b
BEATS=t;END=BEATS*B;TURN='-';BIG=[20.62+5.2167*i for i in range(8)]
# real : 27,300 ft on the bomb run, under 1,000 when he woke up, 2 down that day and 1 to go, about 250 miles of sea, dec 1943 to jan 1990. the steps between are just counting
def _l(b,a,x,c,y):return x+(y-x)*min(1,max(0,(b-a)/(c-a)))
def hudv(b):
    """(label, value, colour) or None"""
    s=ST
    if b<s['s1'] or b>=s['s20']:return None
    if b<s['s8']:
        v=27300 if b<s['s3'] else _l(b,s['s3'],27300,s['s5'],25000) if b<s['s5'] else _l(b,s['s5']+1,25000,s['s6']+1,990)
        return ('ALTITUDE','UNDER 1,000 FT' if v<1000 else f'{int(round(v/100)*100):,} FT',(178,52,46) if b>=s['s5'] else (44,62,112))
    if b<s['s9']:return None
    if b<s['s16']:return ('BOMBERS TO HIS MEDAL','1',(44,40,50))
    if b<s['s17']+2:v=int(round(_l(b,s['s16']+1,250,s['s17'],0)/10)*10);return ('MILES TO ENGLAND',f'{v}',(44,62,112) if v else (58,130,84))
    if b<s['s18']:return None
    return ('YEARS LATER',str(int(_l(b,s['s18'],0,s['s19'],46))),(120,70,52))
if __name__=='__main__':print(BEATS,END,{k:round(v*B,2) for k,v in ST.items()},BIG)
