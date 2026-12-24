import json,subprocess,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
EP='/home/claude/whatif-studio-/episodes/hb2_train/'; TM=json.load(open(EP+'timing.json')); WJ=json.load(open(EP+'words.json'))
FPS=24; W,H=1080,1920; LS={l['id']:l['start'] for l in TM}; LE={l['id']:l['end'] for l in TM}; COUCH=45.95; END=LE['09_end']+1.05
FB='/home/claude/whatif-studio-/kit/fonts/Poppins-Bold.ttf'; F=lambda s: ImageFont.truetype(FB,s)
def load(p):
    c=cv2.VideoCapture(p); o=[]
    while True:
        ok,f=c.read()
        if not ok: return o
        o.append(f)
def cap(lines,size,cy,hl):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); f=F(size); d=ImageDraw.Draw(im); lh=int(size*1.2); y=int(H*cy-lh*len(lines)/2)
    for ln in lines:
        tw=d.textlength(ln,font=f); assert tw<1000,(ln,tw); x=(W-tw)/2
        for w in ln.split(' '): d.text((x,y),w,font=f,fill=(255,190,92,255) if w.lower().strip(".,?!'") in hl else (255,255,255,255)); x+=d.textlength(w+' ',font=f)
        y+=lh
    a=im.split()[3]; sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(a.filter(ImageFilter.GaussianBlur(9)).point(lambda v:min(255,int(v*1.9)))); s2=Image.new('RGBA',(W,H),(0,0,0,0)); s2.paste((0,0,0,255),(3,5),a)
    im=Image.alpha_composite(Image.alpha_composite(sh,s2),im); bb=im.getbbox(); r=np.array(im.crop(bb)); al=r[...,3:4].astype(np.float32)/255; return bb,(r[...,:3][...,::-1].astype(np.float32)*al),al
HL={'wheels','real','alive','sun','underneath','roots','water','away','concrete','steel','rails','forty','hundred','five','train','lawnmower','stronger','nineteen','million','pounds','baby','hour','fuck','outside','horsepower'}
SPL={'01_alive':[4,2,3,3,3,3],'02_sun':[4,3,3],'03_layers':[3,3,5,5,4,4],'04_wheels':[3,1,1,3,2,1],'05_train':[2,3],'06_motors':[3,2,3,2,2,2],'07_weight':[2,2,3,2,2,3],'08_out':[5,4,3,3],'09_end':[1,3,2]}
ids=[l['id'] for l in TM]; NXT={a:LS[b]-.04 for a,b in zip(ids,ids[1:])}; NXT['08_out']=COUCH-.03
CAPS=[(0,2.62,cap(["Why the fuck does","the Raiders' field","have wheels?"],76,.80,HL))]
for l in TM[1:]:
    i=l['id']; ws=[(LS[i]+a,LS[i]+b,w) for a,b,w in WJ[i]]; m=[];q=0
    for n in SPL[i]: m.append(ws[q:q+n]); q+=n
    assert q==len(ws),(i,q,len(ws)); print(i,[' '.join(w[2] for w in c) for c in m])
    for k,c in enumerate(m):
        t0=c[0][0]-.04; e=min(c[-1][1]+.40, m[k+1][0][0]-.04 if k+1<len(m) else NXT.get(i,1e9)); cy=.80
        if 11.9<t0<24.6: cy=.84
        if t0>44.3 and t0<46: cy=.22
        CAPS.append((t0,e,cap([' '.join(w[2] for w in c)],96 if i=='05_train' else 78,cy,HL)))
LF=F(46)
def tag(f,t,text,t0,t1,x,y,px,py):
    if not t0<=t<t1: return f
    a=min(1,(t-t0)/.25,(t1-t)/.2); im=Image.fromarray(f[...,::-1]).convert('RGBA'); ov=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov); tw=d.textlength(text,font=LF); A=int(255*a)
    d.line([(px,py),(min(max(px,x),x+tw),y+24)],fill=(255,190,92,A),width=4); d.ellipse((px-9,py-9,px+9,py+9),outline=(255,190,92,A),width=4)
    d.rounded_rectangle((x-18,y-8,x+tw+18,y+56),12,fill=(10,8,6,int(205*a))); d.text((x,y),text,font=LF,fill=(255,225,175,A)); return np.array(Image.alpha_composite(im,ov).convert('RGB'))[...,::-1].copy()
A3=load('/tmp/hb/field3d.mp4'); FIXL=[k for a,b in((679,730),(862,930),(994,1105)) for k in range(a,b+1)]; FX=load('/tmp/hb/fix.mp4'); assert len(FX)==len(FIXL),(len(FX),len(FIXL))
for k,v in zip(FIXL,FX): A3[k]=v
CO=load('/tmp/hb/couch.mp4'); 
for k in(950,970,990): A3[k]=cv2.imread(f'/tmp/hb/f3x/f{k:05d}.jpg')
_s=[cv2.resize(x,(68,120),interpolation=cv2.INTER_AREA).astype(np.float32).mean(2) for x in A3]; CUTS={int(np.ceil(c*FPS)) for c in(24.7,28.3,30.4,35.95,38.75,41.45,44.45)}
bad=[(k,round(float((abs(_s[k]-(_s[k-1]+_s[k+1])/2)>12).mean()),3)) for k in range(1,len(_s)-1) if not({k,k+1}&CUTS) and (abs(_s[k]-(_s[k-1]+_s[k+1])/2)>12).mean()>.02]; print('after first scene switch:',[b for b in bad if b[0]>=593])
print(len(A3),len(CO)); N=int(END*FPS); rng=np.random.default_rng(3)
gr=[cv2.resize(rng.normal(0,4.2,(H//3,W//3)).astype(np.float32),(W,H))[...,None] for _ in range(6)]; gr=[(np.clip(g,0,30).astype(np.uint8).repeat(3,2),np.clip(-g,0,30).astype(np.uint8).repeat(3,2)) for g in gr]
def tv(o):
    """couch clip with the sunrise field playing on his TV (screen corners tracked over the slow pull-back)"""
    st=.30+o*.92; f=CO[min(int(st*FPS),len(CO)-1)].copy(); u=(st-.3)/2.7
    x0,x1,y0,y1=[a+(b-a)*u for a,b in((163,172),(317,310),(185,195),(298,298))]
    k=min(int((42.6+o*.62)*FPS),int(44.40*FPS)); s=A3[k]; h=int(540*(y1-y0)/(x1-x0)); top=int(960*.30); s=s[top:top+h]
    s=cv2.convertScaleAbs(s,alpha=1.12,beta=6); s=cv2.GaussianBlur(s,(3,3),0); s=cv2.resize(s,(int(x1-x0),int(y1-y0)),interpolation=cv2.INTER_AREA); s[::2]=(s[::2]*.90).astype(np.uint8)
    m=np.zeros(s.shape[:2],np.float32); hh,ww=m.shape; cv2.rectangle(m,(6,6),(ww-7,hh-7),1.,-1); m=cv2.GaussianBlur(m,(0,0),3.2)[...,None]; X,Y=int(x0),int(y0); f[Y:Y+hh,X:X+ww]=(f[Y:Y+hh,X:X+ww]*(1-m)+s*m).astype(np.uint8); return f
def zoom(f,z,cx,cy): w,h=W/z,H/z; x=min(max(cx*W-w*cx,0),W-w); y=min(max(cy*H-h*cy,0),H-h); return cv2.warpAffine(f,np.float32([[z,0,-x*z],[0,z,-y*z]]),(W,H),flags=cv2.INTER_CUBIC)
p=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p /tmp/hb/silent3.mp4'.split(),stdin=subprocess.PIPE)
for n in range(N):
    t=n/FPS; c=t>=COUCH; f=tv(t-COUCH) if c else A3[min(n,len(A3)-1)]
    f=cv2.resize(f,(W,int(round(W*f.shape[0]/f.shape[1]))),interpolation=cv2.INTER_LANCZOS4); f=f[max((f.shape[0]-H)//2,0):][:H]; f=cv2.resize(f,(W,H)) if f.shape[0]!=H else f
    if c: f=cv2.convertScaleAbs(zoom(f,1.12+.05*(t-COUCH)/3,.5,.45),alpha=1.7,beta=2)
    ga,gb=gr[n%6]; f=cv2.subtract(cv2.add(f,ga),gb)
    f=tag(f,t,'1 HORSEPOWER',32.2,34.0,560,520,600,1010)
    if t>END-.15: f[:]=0
    for a,b,(bb,rgb,al) in CAPS:
        if a<=t<b: x0,y0,x1,y1=bb; f[y0:y1,x0:x1]=(f[y0:y1,x0:x1]*(1-al)+rgb).astype(np.uint8)
    p.stdin.write(f.tobytes())
p.stdin.close(); p.wait(); json.dump(dict(END=END,LS=LS,LE=LE),open('/tmp/hb/t3.json','w')); print('done',END)
