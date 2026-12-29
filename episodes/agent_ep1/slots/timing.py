import sys,json; sys.argv=['x','none']; from scene import *
W_=np.linspace(0,END,3000); K=[clock(t) for t in W_]
def scr(w,shot): return min((abs(k[2]-w),t) for k,t in zip(K,W_) if k[0]==shot-1)[1]
def strikes(shot):
    a,b=SH[shot-1][1:3]; o=[]
    for s in 'LR':
        z=[]
        for t in np.arange(a,b,1/60): agent(t); z.append(AG.J['an'+s].copy())
        v=np.linalg.norm(np.diff(np.array(z),axis=0),axis=1)*60; d=v<.5; o+=[scr(a+i/60,shot) for i in range(1,len(d)) if d[i] and not d[i-1]]
    return sorted(o)
json.dump(dict(cut=[float(x) for x in CUT],end=float(END),steps=strikes(1),snag=scr(TS,3),tug1=scr(T1,4),tug2=scr(T2,5),stops=[scr(T2+.70+.26*j,5) for j in range(3)],burst=scr(TB,6),hits=[scr(HIT[i],7) for i in range(6)],lands=[scr(RG[i][1],7) for i in range(6)]),open('timing.json','w')); print(open('timing.json').read())
