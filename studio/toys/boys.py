"""The cast. kyle = the planner, tyler = five minutes away, marcus = wants $4.17, ben = has to check with Jess."""
from toys import *
import toys as T
def kyle_x(s):   # collar + lanyard energy
    m=mat((.90,.88,.82),.8); 
    for g in(-1,1): o=rbox(.075,.012,.050,m,(g*.040,-.088*1,s.T-.030),s.tor,.008,(.5,g*.35,g*.45))
def hood(col):
    def f(s):
        m=mat(col,.88,bump=.25); a,b,c,n=s.h; bm=bmesh.new(); V=[];F=[];u=28;w=10
        for i in range(u):
            t=2*math.pi*i/u; R=.098; r=.030+.020*max(0,math.sin(t)); cx,cy=math.cos(t)*R*1.12*s.W,math.sin(t)*R*.92
            for j in range(w): q=2*math.pi*j/w; V.append((cx+math.cos(t)*r*math.cos(q),cy+math.sin(t)*r*math.cos(q),s.T-.018+r*math.sin(q)*1.1))
        F=[(i*w+j,((i+1)%u)*w+j,((i+1)%u)*w+(j+1)%w,i*w+(j+1)%w) for i in range(u) for j in range(w)]; mesh(V,F,m,s.tor)
        for g in(-1,1): cyl(.0055,.105,mat((.88,.86,.80),.7),(g*.034,-.134,s.T-.115),s.tor,(-.10,0,0),seg=10)
        rbox(.17*s.W,.016,.085,m,(0,-.128,.115),s.tor,.03)
    return f
def beard(s):
    a,b,c,n=s.h; hr=mat((.030,.020,.014),.85,bump=.5,scale=90)
    se(a,b,c,n,hr,s.head,zmin=lambda p:p[2]<-c*.30-(.0 if abs(p[0])>a*.55 else .0) and p[1]<b*.35 and not(abs(p[0])<a*.42 and -c*.66<p[2]),grow=.010)
CAST=dict(
 kyle=dict(head=(.172,.150,.168,5.5),skin=(.72,.44,.31),shirt=(.045,.22,.36),pants=(.30,.24,.16),hair=(.16,.075,.030),hairkind='swoop',brow=-.32,lid=.10,extra=kyle_x),
 tyler=dict(head=(.140,.140,.225,2.7),skin=(.66,.38,.24),shirt=(.55,.055,.045),pants=(.045,.050,.065),hair=(.50,.30,.10),hairkind='mop',brow=.05,lid=.42,tall=1.12,extra=hood((.55,.055,.045))),
 marcus=dict(head=(.215,.158,.142,3.0),skin=(.175,.075,.038),shirt=(.72,.40,.035),pants=(.06,.07,.10),hair=(.012,.010,.010),hairkind='fade',brow=.10,lid=.48,wide=1.16),
 ben=dict(head=(.190,.175,.190,2.05),skin=(.44,.23,.125),shirt=(.20,.12,.34),pants=(.13,.14,.16),hair=(.030,.020,.014),hairkind='crop',brow=-.12,lid=.28,wide=1.22,extra=lambda s:(hood((.20,.12,.34))(s),beard(s))))
def cast(names=('kyle','tyler','marcus','ben')): return {k:Toy(k,**CAST[k]) for k in names}
