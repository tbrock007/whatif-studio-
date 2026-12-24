import json,subprocess,cv2,numpy as np,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R='/home/claude/whatif-studio-/episodes/'; EP=R+'hb1_swish_v2/'; SF=R+'hb1_swish_sfx/sfx/'; MU=R+'hb1_swish_music/music.mp3'
TM=json.load(open(EP+'timing.json')); WJ=json.load(open(EP+'words.json'))
FPS=24; W,H=1080,1920; GAP=1.7          # dead silence after "the net's just off"
LATE={'08_love','09_end'}
SH=lambda i: GAP if i in LATE else 0
LS={l['id']:l['start']+SH(l['id']) for l in TM}; LE={l['id']:l['end']+SH(l['id']) for l in TM}
END=LE['09_end']+0.65
SEG=[('hoop3d',0,34.95,None),('slider2',34.95,38.75,[(0,.1),(3.8,3.7)]),('slider',38.75,39.75,[(0,.4),(1,1.3)]),('hoop3d',39.75,40.92,None),('slider',40.92,41.55,[(0,2.1),(.63,3.2)]),
 ('hoop3d',41.55,43.35,None),('slider',43.35,46.12,[(0,3.3),(2.77,6.6)]),('couch',46.12,END+1,[(0,0.25),(END-46.12-0.45,3.28),(END-46.12,3.62)])]
LAB=json.load(open(EP+'labels.json')); FR3=sorted(int(k) for k in LAB); IDX={q:i for i,q in enumerate(FR3)}
def load(n):
    c=cv2.VideoCapture(f'/tmp/hb/{n}.mp4'); out=[]
    while True:
        ok,f=c.read()
        if not ok: break
        out.append(f)
    return out
F=lambda s,w='ExtraBold': ImageFont.truetype('/home/claude/whatif-studio-/kit/fonts/Poppins-Bold.ttf',s)
def cap(lines,size,cy=0.72,hl=()):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); f=F(size); d=ImageDraw.Draw(im); lh=int(size*1.2); y=int(H*cy-lh*len(lines)/2)
    for ln in lines:
        ws=ln.split(' '); tw=d.textlength(ln,font=f); x=(W-tw)/2
        for w in ws:
            col=(255,190,92,255) if w.lower().strip('.,?!') in hl else (255,255,255,255)
            d.text((x,y),w,font=f,fill=col); x+=d.textlength(w+' ',font=f)
        y+=lh
    a=im.split()[3]; sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(a.filter(ImageFilter.GaussianBlur(9)).point(lambda v:min(255,int(v*1.9))))
    sh2=Image.new('RGBA',(W,H),(0,0,0,0)); sh2.paste((0,0,0,255),(3,5),a); im=Image.alpha_composite(Image.alpha_composite(sh,sh2),im)
    bb=im.getbbox(); arr=np.array(im.crop(bb)); al=arr[...,3:4].astype(np.float32)/255
    return bb,(arr[...,:3][...,::-1].astype(np.float32)*al),al
CAPS=[(0,3.1,cap(['How does a swish sound','this fucking good','on TV?'],70,cy=.15,hl={'swish','good'}))]
_o=[l['id'] for l in TM]; NXT={a:LS[b]-.04 for a,b in zip(_o,_o[1:])}; NXT['06_shotgun']=34.93; NXT['07_truck']=41.95
SPL={'01_buried':[4,4,4,3],'02_rim':[5,1,3,5,3,3,3,2],'03_contact':[3,3,3,2,5,2],'04_shake':[3,3,3,3],'05_dunk':[3,2,3,3,1],'06_shotgun':[2,4,2,3,3],'07_truck':[5,3,4,2,4,3],'08_love':[5,2,3,3],'09_end':[1,2]}
HL={'buried','microphones','rim','tiny','thread','glass','feels','hits','shakes','sound','dunk','trembling','sneakers','bounces','closed','opens','waits','beautiful','hear'}
for l in TM[1:]:
    i=l['id']; ws=[(LS[i]+s,LS[i]+e,w) for s,e,w in WJ[i]]; m=[]; q=0
    for n_ in SPL[i]: m.append(ws[q:q+n_]); q+=n_
    assert q==len(ws),(i,q,len(ws))
    for k,c in enumerate(m):
        e=min(c[-1][1]+0.35, m[k+1][0][0]-0.04 if k+1<len(m) else NXT.get(i,1e9))
        CAPS.append((c[0][0]-0.04,e,cap([' '.join(w[2] for w in c)],76 if i!='09_end' else 92,cy=0.14 if 17.6<c[0][0]<34.9 else 0.76,hl=HL)))
def zoom(f,z,cx,cy,dx,dy):
    w,h=W/z,H/z; x=min(max(cx*W-w*cx+dx/z,0),W-w); y=min(max(cy*H-h*cy+dy/z,0),H-h)
    return cv2.warpAffine(f,np.float32([[z,0,-x*z],[0,z,-y*z]]),(W,H),flags=cv2.INTER_CUBIC)
LF=F(46)
def label(f,t,key,text,t0,t1,ox,oy):
    if not t0<=t<t1: return f
    q=min(FR3,key=lambda k:abs(k-t*FPS)); x,y,_=LAB[str(q)][key]; px,py=int(x*W),int((1-y)*H); a=min(1,(t-t0)/.3,(t1-t)/.25)
    im=Image.fromarray(f[...,::-1]).convert('RGBA'); ov=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov); tw=d.textlength(text,font=LF); tx=min(max(px+ox-tw/2,50),W-tw-50); ty=py+oy; A=int(255*a)
    ex=min(max(px,tx),tx+tw); ey=ty+58 if oy<-80 else ty+24
    d.line([(px,py),(ex,ey)],fill=(255,190,92,A),width=4); d.ellipse((px-9,py-9,px+9,py+9),outline=(255,190,92,A),width=4)
    d.rounded_rectangle((tx-18,ty-8,tx+tw+18,ty+56),12,fill=(10,8,6,int(200*a))); d.text((tx,ty),text,font=LF,fill=(255,225,175,A))
    return np.array(Image.alpha_composite(im,ov).convert('RGB'))[...,::-1].copy()
N=int(END*FPS); rng=np.random.default_rng(3)
gr=[cv2.resize(rng.normal(0,5,(H//3,W//3)).astype(np.float32),(W,H))[...,None] for _ in range(6)]
gr=[(np.clip(g,0,30).astype(np.uint8).repeat(3,2),np.clip(-g,0,30).astype(np.uint8).repeat(3,2)) for g in gr]
p=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p /tmp/hb/silent2.mp4'.split(),stdin=subprocess.PIPE)
cn=None; ALL={}
for n in range(N):
    t=n/FPS; s=[q for q in SEG if q[1]<=t+1e-6][-1]; o=t-s[1]
    if s[0]!=cn:
        cn=s[0]; print(cn,round(t,2),flush=True)
        if cn not in ALL: ALL[cn]=load(cn)
        fr=ALL[cn]
    if cn=='hoop3d': f=fr[min(IDX.get(n,IDX[min(FR3,key=lambda k:abs(k-n))]),len(fr)-1)]
    else:
        st=np.interp(o,[a for a,_ in s[3]],[b for _,b in s[3]])*FPS; a=min(int(st),len(fr)-1); b=min(a+1,len(fr)-1); u=st-int(st); f=fr[a] if u<.05 else cv2.addWeighted(fr[a],1-u,fr[b],u,0)
    f=cv2.resize(f,(W,int(round(W*f.shape[0]/f.shape[1]))),interpolation=cv2.INTER_LANCZOS4); o=(f.shape[0]-H)//2; f=f[max(o,0):max(o,0)+H]
    if f.shape[0]!=H: f=cv2.resize(f,(W,H))
    if s[0]=='couch': f=zoom(f,1.12+0.05*o/3,0.5,0.45,0,0)
    f=cv2.convertScaleAbs(f,alpha=dict(couch=1.7,slider=1.45,slider2=1.25).get(s[0],1.0),beta=2)
    f=label(f,t,'lav','CLIP-ON MIC',9.1,12.0,250,-260); f=label(f,t,'contact','CONTACT MIC',18.9,21.2,120,-200); f=label(f,t,'shotgun','SHOTGUN MIC',32.5,34.6,-420,-24)
    ga,gb=gr[n%6]; f=cv2.subtract(cv2.add(f,ga),gb)
    if t>END-0.17: f[:]=0
    for c0,c1,(bb,rgb,al) in CAPS:
        if c0<=t<c1:
            x0,y0,x1,y1=bb; f[y0:y1,x0:x1]=(f[y0:y1,x0:x1]*(1-al)+rgb).astype(np.uint8)
    p.stdin.write(f.tobytes())
p.stdin.close(); p.wait()
json.dump(dict(END=END,LS=LS,LE=LE),open('/tmp/hb/t2.json','w')); print('done',END)
