"""frames (graded) + eyelids + captions + graphics -> silent.mp4 ; edit.py graded.mp4 out.mp4 [t,t,t -> stills only]"""
import json,subprocess,sys,os,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
H0=os.path.dirname(os.path.abspath(__file__))+'/../'; TM=json.load(open(H0+'timing.json')); WJ=json.load(open(H0+'words.json')); FPS=24; W,H=1080,1920; END=64.5; N=int(END*FPS)
SKIP=lambda t: 29.05<t<31.42
MAP={}; 
for q in range(N):
    if not SKIP(q/FPS): MAP[q]=len(MAP)
FB=H0+'../../kit/fonts/Poppins-Bold.ttf'; F=lambda s: ImageFont.truetype(FB,s); AMB=(255,190,92)
S=lambda x:max(0.,min(1.,x)); ez=lambda x:S(x)**2*(3-2*S(x))
def pack(im):
    bb=im.getbbox(); r=np.array(im.crop(bb)); al=r[...,3:4].astype(np.float32)/255; return bb,(r[...,:3].astype(np.float32)*al),al
def cap(lines,size,cy,hl,col=(255,255,255)):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); f=F(size); d=ImageDraw.Draw(im); lh=int(size*1.16); y=int(H*cy-lh*len(lines)/2)
    for ln in lines:
        tw=d.textlength(ln,font=f); assert tw<960,(ln,tw); x=(W-tw)/2
        for w in ln.split(' '): d.text((x,y),w,font=f,fill=(*(AMB if col[0]==255 and w.lower().strip(".,?!'") in hl else col),255)); x+=d.textlength(w+' ',font=f)
        y+=lh
    a=im.split()[3]; sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(a.filter(ImageFilter.GaussianBlur(10)).point(lambda v:min(255,int(v*2.2)))); s2=Image.new('RGBA',(W,H),(0,0,0,0)); s2.paste((0,0,0,255),(4,6),a); return pack(Image.alpha_composite(Image.alpha_composite(sh,s2),im))
HL={'ref','half','second','fuck','insurance','real','regular-ass','catch','controls','ball','two','feet','football','move','fucking','up','down','eyes','hands','big','shit','blinked','fifth','missed','sixty','thousand','dead','dentist','slow','motion','house','ass','line','blade','hundred','fifty','right','ninety','nobody','ever','my','bad'}
CAPS=[]; ids=[l['id'] for l in TM]; LS={l['id']:l['start'] for l in TM}; LE={l['id']:l['end'] for l in TM}
SOLO={'05_panic'}
for n,i in enumerate(ids):
    ws=[(LS[i]+a,LS[i]+b,w) for a,b,w in WJ[i]]; ch=[]; cur=[]
    for k,w in enumerate(ws):
        cur.append(w); chars=len(' '.join(x[2] for x in cur)); nx=ws[k+1] if k+1<len(ws) else None
        if nx is None or w[2][-1] in '.?!' or (w[2][-1]==',' and len(cur)>1) or len(cur)>=4 or chars+len(nx[2])>17: ch.append(cur); cur=[]
    if len(ch)>1:                                           # no stray single-word leftovers mid sentence
        q=1
        while q<len(ch):
            a,b=ch[q-1],ch[q]
            if len(b)==1 and i not in SOLO and a[-1][2][-1] not in '.?!,' and len(' '.join(x[2] for x in a+b))<=19: ch[q-1]=a+b; ch.pop(q)
            else: q+=1
    for q in range(1,len(ch)):                              # lone last word borrows its neighbour
        a,b=ch[q-1],ch[q]
        if len(b)==1 and i not in SOLO and len(a)>=3 and a[-1][2][-1] not in '.?!,': b.insert(0,a.pop())
        if len(b)<=2 and len(a)>=4 and a[-1][2][-1] not in '.?!,' and a[-1][2] in('a','the','of') : b.insert(0,a.pop())
    for k,c in enumerate(ch):
        t0=c[0][0]-.04; nxt=ch[k+1][0][0]-.04 if k+1<len(ch) else (LS[ids[n+1]]-.04 if n+1<len(ids) else END-.4); e=min(c[-1][1]+.45,nxt); tx=' '.join(x[2] for x in c); mic='mic' in i
        CAPS.append((t0,e,cap([tx.upper() if mic else tx],100 if i in SOLO or len(tx)<9 else 88,.775,HL,(205,235,255) if mic else (255,255,255))))
    print(i,[' '.join(x[2] for x in c) for c in ch])
def layer(fn):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); fn(ImageDraw.Draw(im),im); return np.array(im)
def over(f,a,k=1.):
    al=a[...,3]; ys,xs=np.where(al>0)
    if not len(ys): return f
    y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; q=al[y0:y1,x0:x1,None].astype(np.float32)/255*k; f[y0:y1,x0:x1]=(f[y0:y1,x0:x1]*(1-q)+a[y0:y1,x0:x1,:3]*q).astype(np.uint8); return f
def check(k,on):
    """the three-part rule, ticked off as he says it"""
    def d_(d,im):
        for i,(a,s) in enumerate((('CONTROL',1),('TWO FEET',1),('FOOTBALL MOVE',0))):
            if i>k: continue
            y=250+i*104; w=d.textlength(a,font=F(50)); d.rounded_rectangle((64,y,64+w+128,y+86),20,fill=(12,9,7,205)); d.text((160,y+9),a,font=F(50),fill=(255,236,205,255))
            if s: d.line([(88,y+46),(105,y+63),(138,y+24)],fill=(120,225,110,255),width=11,joint='curve')
            else: d.text((100,y+1),'?',font=F(62),fill=(*AMB,255))
    return layer(d_)
CK=[check(k,0) for k in range(3)]
def blinkbar(t):
    def d_(d,im):
        x0,x1,y=110,970,820; a=ez((t-29.35)/.3); s="THE PLAY: HALF A SECOND"; d.text(((W-d.textlength(s,font=F(54)))/2,y-120),s,font=F(54),fill=(255,236,205,int(255*a))); d.rounded_rectangle((x0,y,x0+(x1-x0)*a,y+92),18,fill=(70,62,54,int(255*a)))
        b=ez((t-30.15)/.55); 
        if b>0: X=x0+(x1-x0)*.30; d.rectangle((X,y,X+(x1-x0)*.40*b,y+92),fill=(228,72,34,255)); q="YOUR BLINK"; d.text((X+(x1-x0)*.20-d.textlength(q,font=F(46))/2,y+18),q,font=F(46),fill=(255,255,255,int(255*ez((t-30.5)/.25))))
    return layer(d_)
def pill(t1,big,sub):
    def d_(d,im): w=max(d.textlength(big,font=F(150)),d.textlength(sub,font=F(48))); x=(W-w)/2; d.rounded_rectangle((x-46,196,x+w+46,468),30,fill=(12,9,7,215)); d.text(((W-d.textlength(big,font=F(150)))/2+5,205),big,font=F(150),fill=(0,0,0,150)); d.text(((W-d.textlength(big,font=F(150)))/2,200),big,font=F(150),fill=(*AMB,255)); d.text(((W-d.textlength(sub,font=F(48)))/2+3,383),sub,font=F(48),fill=(0,0,0,170)); d.text(((W-d.textlength(sub,font=F(48)))/2,380),sub,font=F(48),fill=(255,240,215,255))
    return layer(d_)
P1,P2=pill(0,'150','PLAYS EVERY GAME'),pill(0,'95%+','RIGHT, SAYS THE LEAGUE')
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); cx=((xx-W/2)/(W/2))**2
def lids(f,o):
    """o: 1 open .. 0 shut, curved lids with a soft wet edge"""
    if o>=1: return f
    top=H*.5-(H*.72)*o*(1-.30*cx)+0; bot=H*.5+(H*.72)*o*(1-.30*cx); m=np.clip(np.minimum((yy-top)/70,(bot-yy)/70),0,1) if o>0 else 0*yy; return (f*m[...,None]).astype(np.uint8)
RING=(560,900)
def comp(n,f):
    t=n/FPS
    if SKIP(t): f=np.zeros((H,W,3),np.uint8); f=over(f,blinkbar(t))
    else:
        f=f.copy()
        if 28.62<=t<=29.05: f=lids(f,1-ez((t-28.62)/.36))
        if 27.78<=t<27.98: f=lids(f,.35+.65*abs((t-27.88)/.10))
        if 31.42<=t<32.0: f=lids(f,ez((t-31.42)/.45))
        if 31.42<=t<31.70: f=over(f,blinkbar(t),1-(t-31.42)/.28)
    if 11.6<=t<16.0: k=0 if t<12.6 else (1 if t<14.8 else 2); f=over(f,CK[k])
    if 54.2<=t<56.0: f=over(f,P1,min(1,(t-54.2)/.15,(56-t)/.15))
    if 57.1<=t<58.8: f=over(f,P2,min(1,(t-57.1)/.15))
    for a,b,(bb,rgb,al) in CAPS:
        if a<=t<b: x0,y0,x1,y1=bb; f[y0:y1,x0:x1]=(f[y0:y1,x0:x1]*(1-al)+rgb).astype(np.uint8)
    if t>END-.12: f[:]=0
    return f
if __name__=='__main__':
    c=cv2.VideoCapture(sys.argv[1]); still=[int(round(float(x)*FPS)) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else None
    p=None if still else subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset medium -crf 15 -pix_fmt yuv420p {sys.argv[2]}'.split(),stdin=subprocess.PIPE)
    last=np.zeros((H,W,3),np.uint8)
    for n in range(N):
        if n in MAP:
            ok,f=c.read(); 
            if ok: last=cv2.cvtColor(f,cv2.COLOR_BGR2RGB); last=last if last.shape[1]==W else cv2.resize(last,(W,H))
        if still: 
            if n in still: cv2.imwrite(f'{sys.argv[2]}/{n/FPS:06.2f}.jpg',cv2.cvtColor(comp(n,last),cv2.COLOR_RGB2BGR))
        else: p.stdin.write(comp(n,last).tobytes())
    if p: p.stdin.close(); p.wait()
    print('ok',N,len(MAP))
