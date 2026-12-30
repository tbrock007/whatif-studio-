NAME=__import__('sys').argv[1]
C=__import__('importlib').import_module(NAME+'_cap')
import sys,json,re,subprocess,glob,sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;f30=lambda t:round(t*30+1e-6);J=json.load(open(NAME+'.json'));E,Q,DROP,BT,T=(J[k] for k in('E','Q','DROP','BT','T'));DF=f30(DROP);NT=f30(T);X=json.load(open(NAME+'_px.json'))
c=open('cut4.py').read();g={'np':np,'cv2':cv2,'W':W,'H':H,'f30':f30,'Image':Image,'ImageDraw':ImageDraw,'ImageFont':ImageFont};exec(c[c.index("OS='/usr"):c.index("sm=fn(MS")],g);fn,spr,draw,eo,cl,AN,OS=(g[k] for k in('fn','spr','draw','eo','cl','AN','OS'));CR=(255,236,205)
s8=open('v8.py').read();exec(s8[s8.index("G=lambda i"):s8.index("CL=[")]);exec(s8[s8.index("def zoomblur"):s8.index("bp=subprocess")])
s11=open('cap11.py').read();a=s11.index("def spr(");ns={'np':np,'cv2':cv2,'W':W,'H':H,'fn':fn,'AN':AN,'Image':Image,'ImageDraw':ImageDraw};exec(s11[a:s11.index("B='BIGTIMEBOT'")],ns);cs,paste=ns['spr'],ns['paste']
WH,YE=(255,255,255),(255,214,64)
CP=[]
def cap(k,ws,wt,col=WH,z=104,hold=.1):
    a,e=E[k];q=np.cumsum([0]+wt)/sum(wt)
    for i,w in enumerate(ws):CP.append((cs([(w,col)],z),a+(e-a)*q[i],a+(e-a)*q[i+1]+(hold if i==len(ws)-1 else 0),z>120))
RD=(255,92,80);COL=dict(W=WH,Y=YE,R=RD)
LOW=[]
for k_,ws,wt,col,z,hold,y_ in C.CAPS:
    n0=len(CP);cap(k_,ws,wt,COL[col],z,hold);CP[n0:]=[x+(y_,) for x in CP[n0:]]
edges=[DF+f30(k*BT) for k in C.cut]+[NT];CL=C.CL
LEAD=30
it=lambda z:fn('serif-italic.ttf',z)
fz=lambda q,w:next(fn(AN,z) for z in range(560,60,-6) if fn(AN,z).getlength(q)<=w)
ta=DROP+C.cut[-1]*BT+.25;END=[(spr(C.END[0],it(C.END[2]),CR,.45),ta,99,.40),(spr(C.END[1],it(C.END[2]),CR,.45),ta+.42,99,.505)];LN=[]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
# soft darkening behind the line so it reads over bright footage
SH=(1-.42*np.exp(-(((yy-H*.46)/330)**2)))[...,None].astype(np.float32)
bp=subprocess.Popen(['ffmpeg','-v','error','-i',NAME+'_town.mp4','-vf','format=rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)
wr=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-maxrate','20M','-bufsize','28M','-pix_fmt','yuv420p',NAME+'_vis.mp4'],stdin=subprocess.PIPE)
A0=load(*CL[0],edges[1]-DF+LEAD);cur=-1;A=None;rg=np.random.default_rng(2)
for i in range(NT):
    tt=i/30+1e-6
    if i<DF:
        fr=np.frombuffer(bp.stdout.read(W*H*3),np.uint8).reshape(H,W,3).copy()
        fr=C.window(i,tt,fr,globals())
        for s,a,e,big,cy_ in CP:
            if a-.02<=tt<e:
                q=eo((tt-a+.03)/.12);paste(fr,s,W/2,cy_,q,(.72+.28*q)*(1+.03*(tt-a)),0)
    else:
        k=max(q for q in range(len(CL)) if edges[q]<=i)
        if k!=cur:
            if k:A0=None
            cur=k;A=None;A,ix=A0 if k==0 else load(*CL[k],edges[k+1]-edges[k])
        u=(i-edges[k])/30;h=k==0;fr=A[ix[(i-edges[k])+(LEAD if h else 0)]]
        z=1.03+.03*u+(.30 if h else .14)*np.exp(-u*(6 if h else 10));sh=(16 if h else 4)*np.exp(-u*7);fr=zoomblur(zoom(fr,z,rg.normal()*sh,rg.normal()*sh),(.20 if h else .13)*np.exp(-u*(9 if h else 15)))
        r=(edges[k+1]-i)/30
        if r<.10 and k<len(CL)-1:fr=zoomblur(zoom(fr,1+.25*(1-r/.10)**2),.12*(1-r/.10))
        fl=(.28 if h else .14)*np.exp(-u*(11 if h else 16))
        if fl>.02:fr=cv2.addWeighted(fr,1-fl,np.full_like(fr,255),fl,0)
        fr=fr.copy();o=cl((tt-ta)/.5)
        if o>0:fr=np.clip(fr*(1-o+o*SH),0,255).astype(np.uint8)
        for s,a,e,yp in LN+END:
            if a<=tt<e+.18:
                q=eo((tt-a)/.32);x=cl((tt-e)/.18);draw(fr,s,W/2,H*yp+(1-q)*34,q*(1-x),(1.10-.10*q)*(1+.012*(tt-a)),(1-q)*24+x*20,(1-q)*24+x*20)
    if T-tt<.5:fr=(fr*cl((T-tt)/.5)).astype(np.uint8)
    wr.stdin.write(fr.tobytes())
wr.stdin.close();wr.wait()
subprocess.run(['ffmpeg','-y','-v','error','-i',NAME+'_vis.mp4','-i',NAME+'.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',C.OUT],check=True)
