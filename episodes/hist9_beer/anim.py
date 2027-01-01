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
        for c_ in(plan.ST['h2']*B,plan.ST['h3']*B,plan.ST['h4']*B,plan.ST['s1']*B):
            if g[0][0]<c_-.05<e:e=c_
        if g[0][0]-.03<=t<e:
            s=' '.join(q[2] for q in g).upper().rstrip('.,');c=plan.HOOKC.get(s,W_);return [(t-g[0][0]+.03,s,c,1.25)]
    return []
def hud(im,b):
    n=plan.beers(b)
    if n is None or plan.ST['s19']<=b<plan.ST['s20'] or b>=plan.ST['s26']:return im
    age=min([b-q*.25 for q in range(int(b*4)+1) if plan.beers(q*.25)!=plan.beers(q*.25-.26)][-1:] or [9]);k=1+.16*math.exp(-age*B*16);p=Image.fromarray(im);d=ImageDraw.Draw(p);s=f'{n:,}';z=118*k*(1.25 if b>=plan.ST['s25']+2 and b<plan.ST['s26'] else 1);w=max(300,d.textlength(s,font=font(z))+90);y=236
    d.rounded_rectangle([540-w/2,y-92,540+w/2,y+104],22,fill=(34,58,50),outline=(250,246,236),width=9);d.text((540,y-52),'BEERS SOLD',font=font(44),fill=(250,246,236),anchor='mm');d.text((540,y+34),s,font=font(z),fill=(255,206,60),stroke_width=5,stroke_fill=(28,22,26),anchor='mm');return np.array(p)
def frame(i):
    t=i/FPS;b=t/B+1e-6;k=next(s for s in reversed(KEYS) if plan.ST[s]<=b);a=plan.ST[k]*B;T=CAPS[k][1]*B;q=t-a;u=min(1,q/T)
    tp=math.floor(q*12+1e-6)/12;S=Scene(boil=int(t*6)%3);cam_,L=globals()[k](S,tp,u);pos,to,f,ro=cam_(u,q);f*=EX.get(k,1.12);f-=2.2*math.exp(-q*9)*(1 if k!=plan.TURN else 0);bb=(b-plan.ST[k])%1*B;beat=int(b-plan.ST[k]);f-=.7*math.exp(-bb*10)*(beat>0 and k[0]=='s' and k!=plan.TURN)
    im=render(S,cam(pos,to,f,W,H,ro),W=W,H=H,**L);im=(im*VIG).clip(0,255).astype('uint8')
    C_=[(q-x*B+.02,s,c,z) for x,s,c,z in CAPS[k][2]]
    if k[0]=='h':C_=hookcaps(t,'n1')
    if k==plan.TURN:C_=hookcaps(t,'n2')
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
