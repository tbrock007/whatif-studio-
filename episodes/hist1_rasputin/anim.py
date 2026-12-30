"""python anim.py chunk i n  (OUT_DIR, FRAMES like 0-51,90-99) | prev outdir [frames]"""
import sys,os
try:import cv2,numpy,PIL
except ImportError:
    import subprocess;subprocess.run([sys.executable,'-m','pip','install','-q','opencv-python-headless','numpy','pillow'],check=True)
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D);import plan,json;from scenes import *
EX=dict(s1=1.45,s2=1.38,s3=1.42,s4=1.5,s5=1.4,s10=1.4,s11=1.42,s15=1.15,s16=1.42,s17=1.3,s19=1.42,s22=1.18,s24=1.42,s25=1.05,s25b=1.45,s26=1.5,s29=1.3,s33=1.45,s34=1.32,h4=1.3,h2=1.3);FPS=24;W,H=1080,1920;NF=round(plan.END*FPS);B=plan.B;KEYS=[s[0] for s in plan.SH];CAPS={s[0]:s for s in plan.SH};WORDS=json.load(open(D+'/words.json')) if os.path.exists(D+'/words.json') else {}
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
    w=[(a/plan.TEMPO[id]+plan.VT[id],b/plan.TEMPO[id]+plan.VT[id],x) for a,b,x in w];G=[];cur=[]
    for x in w:
        cur.append(x)
        if len(' '.join(q[2] for q in cur))>11 or x[2][-1:] in '.,!?':G.append(cur);cur=[]
    if cur:G.append(cur)
    for i,g in enumerate(G):
        e=G[i+1][0][0] if i+1<len(G) and G[i+1][0][0]-g[-1][1]<.6 else g[-1][1]+.5
        if g[0][0]-.03<=t<e:
            s=' '.join(q[2] for q in g).upper().rstrip('.,');c=G_ if 'POISON' in s else Y_ if i>=len(G)-2 or id=='n2' else W_;return [(t-g[0][0]+.03,s,c,1.25)]
    return []
def frame(i):
    t=i/FPS;b=t/B+1e-6;k=next(s for s in reversed(KEYS) if plan.ST[s]<=b);a=plan.ST[k]*B;T=CAPS[k][1]*B;q=t-a;u=min(1,q/T)
    tp=math.floor(q*12+1e-6)/12;S=Scene(boil=int(t*6)%3);cam_,L=globals()[k](S,tp,u);pos,to,f,ro=cam_(u,q);f*=EX.get(k,1.24);f-=2.2*math.exp(-q*9)*(1 if k!='s22' else 0);bb=(b-plan.ST[k])%1*B;beat=int(b-plan.ST[k]);f-=.7*math.exp(-bb*10)*(beat>0 and k[0]=='s' and k not in('s21','s22','s35'))
    im=render(S,cam(pos,to,f,W,H,ro),W=W,H=H,**L);im=(im*VIG).clip(0,255).astype('uint8')
    if k=='s13' and tp<.04:im=cv2.addWeighted(im,.35,np.full_like(im,(255,246,214)),.65,0)
    C_=[(q-x*B+.02,s,c,z) for x,s,c,z in CAPS[k][2]]
    if k[0]=='h':C_=hookcaps(t,'n1')
    if k=='s22':C_=hookcaps(t,'n2')
    y=1400 if len(C_)>1 else 1440
    if k=='s33':y=1380
    return caps(im,C_,y)
if __name__=='__main__':
    m=sys.argv[1]
    if m=='chunk':
        i,n=int(sys.argv[2]),int(sys.argv[3]);out=os.environ.get('OUT_DIR','out');R=os.environ.get('FRAMES','').strip();F=list(range(NF))
        if R:F=[x for q in R.split(',') for x in range(int(q.split('-')[0]),int(q.split('-')[-1])+1)]
        F=F[len(F)*i//n:len(F)*(i+1)//n]
    else:out=sys.argv[2];F=json.loads(sys.argv[3])
    os.makedirs(out,exist_ok=True)
    for x in F:Image.fromarray(frame(x)).save(f'{out}/{x:05d}.jpg',quality=96)
