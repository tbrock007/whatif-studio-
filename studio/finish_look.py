"""Film finish: bloom, soft highlight roll-off, lens fringe, vignette, grain. usage: finish_look.py in.mp4 out.mp4"""
import cv2,numpy as np,subprocess,sys,os
GAIN=[(int(a.split('-')[0]),int(a.split('-')[1]),float(g)) for a,g in(q.split(':') for q in os.environ.get('GAIN','').split(',') if q)]   # GAIN="78-221:.75": pull hot shots down before the bloom
c=cv2.VideoCapture(sys.argv[1]); W,H=1080,1920; fps=24; rng=np.random.default_rng(1)
p=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {fps} -i - -c:v libx264 -preset medium -crf 15 -pix_fmt yuv420p {sys.argv[2]}'.split(),stdin=subprocess.PIPE)
y,x=np.mgrid[0:H,0:W].astype(np.float32); r=np.sqrt(((x-W/2)/(W*.80))**2+((y-H/2)/(H*.62))**2); vig=np.clip(1-.42*np.clip(r-.35,0,1)**1.6,0,1); vig8=(vig*255).astype(np.uint8)[...,None].repeat(3,2)
gr=[cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),.8) for _ in range(5)]; gr=[(g/g.std()*3.0) for g in gr]; gp=[(np.clip(g,0,20).astype(np.uint8)[...,None].repeat(3,2),np.clip(-g,0,20).astype(np.uint8)[...,None].repeat(3,2)) for g in gr]
def sc_(ch,k): M=np.float32([[k,0,W/2*(1-k)],[0,k,H/2*(1-k)]]); return cv2.warpAffine(ch,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
lut=np.clip(255*((np.arange(256)/255.)**.96*1.03-.012),0,255).astype(np.uint8); n=0
while True:
    ok,f=c.read()
    if not ok: break
    for a_,b_,g_ in GAIN:
        if a_<=n<=b_: f=cv2.convertScaleAbs(f,alpha=g_)
    if f.shape[1]!=W: f=cv2.resize(f,(W,H),interpolation=cv2.INTER_LANCZOS4)
    s=cv2.resize(f,(W//4,H//4),interpolation=cv2.INTER_AREA); hi=cv2.subtract(s,(150,150,150,0)); b1=cv2.GaussianBlur(hi,(0,0),6); b2=cv2.GaussianBlur(hi,(0,0),26); bl=cv2.resize(cv2.addWeighted(b1,.55,b2,.75,0),(W,H)); f=cv2.add(f,bl)
    B,G,R=cv2.split(f); f=cv2.merge([sc_(B,.9990),G,sc_(R,1.0010)]); u=cv2.GaussianBlur(f,(0,0),1.6); f=cv2.addWeighted(f,1.28,u,-.28,0); f=cv2.LUT(f,lut); f=cv2.multiply(f,vig8,scale=1/255.); a,b=gp[n%5]; f=cv2.subtract(cv2.add(f,a),b); p.stdin.write(f.tobytes()); n+=1
p.stdin.close(); p.wait(); print('frames',n)
