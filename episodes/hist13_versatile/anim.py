"""python anim.py chunk i n  (OUT_DIR, FRAMES like 0-51,90-99) | prev outdir [frames]"""
import sys,os
try:import cv2,numpy,PIL
except ImportError:
    import subprocess;subprocess.run([sys.executable,'-m','pip','install','-q','opencv-python-headless','numpy','pillow'],check=True)
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D);import plan,json;from scenes import *
EX={};W_=plan.W_;FPS=24;W,H=1080,1920;NF=round(plan.END*FPS);B=plan.B;KEYS=[s[0] for s in plan.SH];CAPS={s[0]:s for s in plan.SH};WORDS=json.load(open(D+'/words.json')) if os.path.exists(D+'/words.json') else {}
yy,xx=np.mgrid[0:H,0:W];VIG=(1-.40*np.clip(((xx/W-.5)**2*1.5+(yy/H-.46)**2*1.25)*1.7,0,1))[...,None].astype('float32');FC={}
def font(z):
    z=int(z)
    if z not in FC:FC[z]=ImageFont.truetype(FONT,z)
    return FC[z]
def line(d,s,y,z,c):
    z=min(z,980/max(1,d.textlength(s,font=font(100)))*100);d.text((540,y),s,font=font(z),fill=c,stroke_width=int(6+z*.05),stroke_fill=(28,22,26),anchor='mm');return z
def caps(im,L,y0=1400):                                               # [(age, text, colour, size)]
    if not L:return im
    p=Image.fromarray(im);d=ImageDraw.Draw(p);y=y0
    for a,s,c,k in L:
        z=min(132*k,980/max(1,d.textlength(s,font=font(100)))*100)
        if a>=0:line(d,s,y+z*.5,z*(.72+.28*bk(a/.13) if a<.13 else 1),c)
        y+=z*1.16
    return np.array(p)
def hookcaps(t,id):
    w=WORDS.get(id)
    if not w:return []
    w=[(a/plan.TEMPO[id]+plan.VT[id],b/plan.TEMPO[id]+plan.VT[id],x) for a,b,x in w];G=[];j=0
    for n in plan.GROUPS[id]:G.append(w[j:j+n]);j+=n
    for i,g in enumerate(G):
        e=G[i+1][0][0] if i+1<len(G) and G[i+1][0][0]-g[-1][1]<.5 else g[-1][1]+.5
        for c_ in(plan.ST['s1']*B,):
            if g[0][0]<c_-.05<e:e=c_
        if g[0][0]-.03<=t<e:
            s=' '.join(q[2] for q in g).upper().rstrip('.,');c=plan.HOOKC.get(s,W_);return [(t-g[0][0]+.03,s,c,1.25)]
    return []
def hud(im,b):
    n=plan.hudv(b)
    if n is None:return im
    l,v,c=n;B4=lambda x:plan.hudv(x) or ('','',0);age=next((j*.125 for j in range(9) if B4(b-j*.125-.125)[1]!=v),9);k=1+.16*math.exp(-age*B*14);p=Image.fromarray(im);d=ImageDraw.Draw(p);w=max(430,d.textlength(v,font=font(100))+96,d.textlength(l,font=font(40))+80);y=226
    d.rounded_rectangle([540-w/2,y-90,540+w/2,y+88],22,fill=c,outline=(232,190,80),width=10);d.text((540,y-50),l,font=font(40),fill=(250,246,234),anchor='mm');d.text((540,y+26),v,font=font(100*k),fill=(255,206,60),stroke_width=4,stroke_fill=(28,22,26),anchor='mm');return np.array(p)
def frame(i):
    t=i/FPS;b=t/B+1e-3;k=next(s for s in reversed(KEYS) if plan.ST[s]<=b);a=plan.ST[k]*B;T=CAPS[k][1]*B;q=t-a;qd=max(0,plan.warp(k,q/B)*plan.D);u=min(1,qd/(plan.DES[k]*plan.D))
    tp=math.floor(qd*12+1e-6)/12;tp=max(tp,2*plan.D-.03) if qd>=2*plan.D-.03 else min(tp,2*plan.D-.05);S=Scene(boil=int(t*6)%3);cam_,L=globals()[k](S,tp,u);pos,to,f,ro=cam_(u,qd);f*=EX.get(k,1.);f-=(4.5 if any(abs(a-x)<.1 for x in plan.BIG) else 1.8)*math.exp(-q*8)*(k!='s23');bb=(b-plan.ST[k])%1*B;beat=int(b-plan.ST[k]);f-=(1.3 if beat==round(plan.unwarp(k,2)) else .0)*math.exp(-bb*9)*(k not in('s22','s23'))
    im=render(S,cam(pos,to,f,W,H,ro),W=W,H=H,**L);im=(im*VIG).clip(0,255).astype('uint8')
    C_=[(q-plan.unwarp(k,x)*B+.02,s,c,z) for x,s,c,z in CAPS[k][2]]
    if k=='s20' and q>=plan.unwarp(k,2)*B-.02:C_=[]
    y=1540 if k==plan.TURN else 1400 if len(C_)>1 else 1440
    return hud(caps(im,C_,y),b)
if __name__=='__main__':
    m=sys.argv[1]
    if m=='chunk':
        i,n=int(sys.argv[2]),int(sys.argv[3]);out=os.environ.get('OUT_DIR','out');R=os.environ.get('FRAMES','').strip();F=list(range(NF))
        if R:F=[x for q in R.split(',') for x in range(int(q.split('-')[0]),int(q.split('-')[-1])+1)]
        F=F[len(F)*i//n:len(F)*(i+1)//n]
    else:out=sys.argv[2];F=json.loads(sys.argv[3])
    os.makedirs(out,exist_ok=True)
    for x in F:Image.fromarray(frame(x)).save(f'{out}/{x:05d}.jpg',quality=96)
