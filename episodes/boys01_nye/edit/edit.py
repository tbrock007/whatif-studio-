"""12 fps frames -> 24 fps with slow pushes, captions in each guy's colour. edit.py raw.mp4 out.mp4 | edit.py raw.mp4 dir t,t,t"""
import json,subprocess,sys,os,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
H0=os.path.dirname(os.path.abspath(__file__))+'/../'; sys.path.insert(0,H0); from sched import ST,EN,END,SPK
WJ=json.load(open(H0+'words.json')); W,H=1080,1920; N=int(END*24); FB=H0+'../../kit/fonts/Poppins-Bold.ttf'
COL=dict(n=(255,255,255),kyle=(92,208,245),tyler=(255,112,98),marcus=(255,206,64),ben=(196,150,255))
def pack(im): bb=im.getbbox(); r=np.array(im.crop(bb)); a=r[...,3:4].astype(np.float32)/255; return bb,r[...,:3].astype(np.float32)*a,a
def cap(tx,col,big,y=1400):
    f=ImageFont.truetype(FB,118 if big else 100); im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); w=d.textlength(tx,font=f)
    if w>930: f=ImageFont.truetype(FB,int(f.size*930/w)); w=d.textlength(tx,font=f)
    d.text(((W-w)/2,y-f.size*.6),tx,font=f,fill=(*col,255),stroke_width=11,stroke_fill=(14,12,14,255)); return pack(im)
CAPS=[]; ids=list(ST)
for n,i in enumerate(ids):
    ws=[(ST[i]+a,ST[i]+b,w) for a,b,w in WJ[i]]; ch=[];cur=[]
    for k,w in enumerate(ws):
        cur.append(w); nx=ws[k+1] if k+1<len(ws) else None
        if nx is None or w[2][-1] in '.,?!' or len(cur)>=3 or len(' '.join(x[2] for x in cur)+nx[2])>14: ch.append(cur);cur=[]
    WK={'a','the','and','to','of','one','for','his','has','is','with','it','not','at','you','are','did','they','no','do','in','but','been','any','new','had'}
    for k in range(len(ch)-1):                          # never end a caption on a weak word
        while len(ch[k])>1 and ch[k][-1][2].lower() in WK and len(' '.join(x[2] for x in [ch[k][-1]]+ch[k+1]))<=18: ch[k+1].insert(0,ch[k].pop())
    for k,c in enumerate(ch):
        nxt=ch[k+1][0][0] if k+1<len(ch) else (ST[ids[n+1]] if n+1<len(ids) else END); CAPS.append((c[0][0]-.03,min(c[-1][1]+.35,nxt-.03),cap(' '.join(x[2] for x in c).upper().rstrip('.,'),COL[SPK[i]],len(ch)==1 or SPK[i]!='n',1590 if i=='01' and 1.5<c[0][0]-ST[i]<3.6 else 1400)))
s=lambda i:ST[i]-.10
CUT=[0,s('01'),ST['01']+1.55,ST['01']+3.62,s('02k'),s('03'),ST['03']+1.75,s('04'),s('05b'),s('06'),s('07'),s('09'),s('10'),s('11'),s('12m'),s('13'),s('15'),s('16t'),s('17'),s('18'),s('19m'),s('20'),s('21k'),EN['21k']+.12,END]
RATE={0:.030,1:.012,4:.03,6:.05,8:.03,12:.012,15:.028,16:.012,18:.02,19:.0,20:.025,21:.022,23:.10}
LUT=np.array([min(255,max(0,255*(1.10*(v/255)**.92-.035+.02*np.sin((v/255-.5)*np.pi)))) for v in range(256)],np.uint8); q=1.20; Y=np.array([.299,.587,.114]); SAT=(np.eye(3)*q+(1-q)*np.tile(Y,(3,1))).astype(np.float32)
def comp(n,f):
    f=cv2.LUT(cv2.transform(f,SAT),LUT); t=n/24; k=max(j for j in range(len(CUT)-1) if CUT[j]<=t+1e-6); z=1+RATE.get(k,.015)*(t-CUT[k])
    if z>1.0005: cx,cy=W/2,H*(.52 if k in(0,12,16,18) else .47); M=np.float32([[z,0,cx-z*cx],[0,z,cy-z*cy]]); f=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    else: f=f.copy()
    for a,b,(bb,rgb,al) in CAPS:
        if a<=t<b: x0,y0,x1,y1=bb; f[y0:y1,x0:x1]=(f[y0:y1,x0:x1]*(1-al)+rgb).astype(np.uint8)
    return f
if __name__=='__main__':
    c=cv2.VideoCapture(sys.argv[1]); print([' '.join(x) for x in CT]) if 0 else None; still={int(round(float(x)*24)) for x in sys.argv[3].split(',')} if len(sys.argv)>3 else None
    p=None if still else subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 24 -i - -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p {sys.argv[2]}'.split(),stdin=subprocess.PIPE); last=np.zeros((H,W,3),np.uint8); got=0
    for n in range(N):
        if n%2==0:
            ok,f=c.read()
            if ok: last=cv2.cvtColor(f,cv2.COLOR_BGR2RGB); got+=1
        if still:
            if n in still: cv2.imwrite(f'{sys.argv[2]}/{n/24:06.2f}.jpg',cv2.cvtColor(comp(n,last),cv2.COLOR_RGB2BGR))
        else: p.stdin.write(comp(n,last).tobytes())
    if p: p.stdin.close();p.wait()
    print('frames read',got,'of',(N+1)//2)
