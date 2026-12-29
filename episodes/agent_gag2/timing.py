import sys,json; sys.argv=['x','none']; from gag2 import *
W_=np.linspace(0,END,2400); K=[clock(t) for t in W_]
def scr(w,shot=None): c=[(abs(k[2]-w),t) for k,t in zip(K,W_) if shot is None or k[0]==shot-1]; return min(c)[1]
def strikes(fn,t0,t1):
    ts=np.arange(t0,t1,1/120); z={'L':[],'R':[]}
    for t in ts:
        J=fn(t)
        for s in 'LR': z[s].append(J['an'+s].copy())
    o=[]
    for s in 'LR':
        p=np.array(z[s]); v=np.linalg.norm(np.diff(p,axis=0),axis=1)*120; d=v<.45; o+=[float(ts[i]) for i in range(1,len(d)) if d[i] and not d[i-1]]
    return sorted(o)
def fa(t): agent(t); return AG.J
def fb(t): baddie(t); return BD.J
out=dict(cut=[float(x) for x in CUT],end=float(END),steps=[],tips=[])
for k in(0,1,2):
    a,b=SH[k][1],SH[k][2]
    out['steps']+=[scr(w,k+1) for w in strikes(fa,a,b)]; out['tips']+=[scr(w,k+1) for w in strikes(fb,a,b)]
out.update(chip=scr(T_CHIP+.03,4),off=scr(T_OFF,4),swing=scr(TH-.18,5),hit=scr(TH,6),land=scr(T_LAND,7),crash=scr(TL,7),tug1=scr(TF+.30,9),tug2=scr(TF+.66,9),zoom=float(CUT[8]+(END-CUT[8])*.76)); json.dump(out,open('timing.json','w')); print(out)
