"""plan.py : the edit. every shot, where it sits in the episode, and what the bomb reads at any moment"""
ORDER=[('lobby',0,1.0),('closet',0,1.9),('closet',1,1.1),('closet',2,1.5),('lobby',1,1.7),('closet',3,2.3),('lobby',2,1.7),('closet',4,2.5),('lobby',3,1.9),('lobby',4,1.6),('lobby',5,1.9),('lobby',6,1.5),('closet',5,1.4),
 ('dining',0,1.2),('dining',1,1.4),('dining',2,1.2),('dining',3,2.2),('closet',6,2.0),('lounge',0,1.7),('lounge',1,.6),('dark',0,2.3),('lounge',2,2.1),('closet',7,2.1),('lounge',3,1.6),('lounge',4,1.0),('dining',4,.8),('lounge',5,1.7),
 ('closet',8,5.0),('lounge',6,1.6),('lounge',7,2.1),('dining',5,.5),('closet',9,1.2),('outside',0,2.9),('outside',1,2.2)]
def starts():
    t=0; o={}
    for s,k,d in ORDER: o[s,k]=(t,d); t=round(t+d,3)
    return o,t
ST,END=starts(); DUR=lambda s:[d for a,k,d in sorted((x for x in ORDER if x[0]==s),key=lambda x:x[1])]
FAST=ST['dining',2][0]+.35; PULL=ST['lounge',4][0]+.72; REPLUG=ST['lounge',7][0]+1.75; BOOM=ST['outside',0][0]+.45
def clock_at(g):
    v0=60-FAST
    if g<FAST: return 60-g
    if g<PULL: return v0-(v0-1.)*(g-FAST)/(PULL-FAST)
    if g<REPLUG+.45: return 1.
    return 0. if g>REPLUG+.45 else 1.
if __name__=='__main__':
    for (s,k),(t,d) in ST.items(): print(f'{t:6.2f} {d:4.2f} {s}{k}  clock {clock_at(t):.1f}')
    print(END,'fast',FAST,'pull',PULL,'replug',REPLUG,'boom',BOOM)
