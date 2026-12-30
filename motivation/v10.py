import json,re,subprocess,glob,sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;f30=lambda t:round(t*30+1e-6);J=json.load(open('idle.json'));E,Q,DROP,BT,T=(J[k] for k in('E','Q','DROP','BT','T'));DF=f30(DROP);NT=f30(T);X=json.load(open('idle_px.json'))
c=open('cut4.py').read();g={'np':np,'cv2':cv2,'W':W,'H':H,'f30':f30,'Image':Image,'ImageDraw':ImageDraw,'ImageFont':ImageFont};exec(c[c.index("OS='/usr"):c.index("sm=fn(MS")],g);fn,spr,draw,eo,cl,AN,OS=(g[k] for k in('fn','spr','draw','eo','cl','AN','OS'));CR=(255,236,205)
s8=open('v8.py').read();exec(s8[s8.index("G=lambda i"):s8.index("CL=[")]);exec(s8[s8.index("def zoomblur"):s8.index("bp=subprocess")])
s11=open('cap11.py').read();a=s11.index("def spr(");ns={'np':np,'cv2':cv2,'W':W,'H':H,'fn':fn,'AN':AN,'Image':Image,'ImageDraw':ImageDraw};exec(s11[a:s11.index("B='BIGTIMEBOT'")],ns);cs,paste=ns['spr'],ns['paste']
WH,YE=(255,255,255),(255,214,64)
CP=[]
def cap(k,ws,wt,col=WH,z=104,hold=.1):
    a,e=E[k];q=np.cumsum([0]+wt)/sum(wt)
    for i,w in enumerate(ws):CP.append((cs([(w,col)],z),a+(e-a)*q[i],a+(e-a)*q[i+1]+(hold if i==len(ws)-1 else 0),z>120))
RD=(255,92,80)
cap('a1',["SO IN ROBLOX","IF YOU STAND STILL","FOR 20 MINUTES..."],[.8,.85,.95],hold=.1);cap('a2',["IT KICKS YOU","OUT."],[.8,.35],hold=.15);cap('b1',["DOESN'T MATTER","WHO YOU ARE"],[.5,.42]);cap('b2',["DOESN'T MATTER","WHAT YOU BUILT"],[.5,.5]);cap('g',["YOU'RE GONE."],[1],RD,130,.15);cap('t1',["20 MINUTES."],[1],YE,130,.12);cap('t2',["THAT'S ALL","A KIDS' GAME","WILL PUT UP WITH"],[.45,.5,.6]);cap('q',["HOW LONG HAVE YOU","BEEN STANDING","STILL?"],[.62,.45,.36],hold=.1)
cut=[0,4,8,11,14,17];edges=[DF+f30(k*BT) for k in cut]+[NT]
CL=[(44370,3,.5,2.6),(4113,2,.42,1.9),(51506,6,.5,2.0),(4204,9,.42,2.2),(4051,8,.5,2.4),(26070,2,.12,1.8)]
LEAD=30
it=lambda z:fn('serif-italic.ttf',z)
fz=lambda q,w:next(fn(AN,z) for z in range(560,60,-6) if fn(AN,z).getlength(q)<=w)
ta=DROP+17*BT+.25;END=[(spr('go',it(250),CR,.45),ta,99,.40),(spr('move.',it(250),CR,.45),ta+.42,99,.505)];LN=[]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
# soft darkening behind the line so it reads over bright footage
SH=(1-.42*np.exp(-(((yy-H*.46)/330)**2)))[...,None].astype(np.float32)
bp=subprocess.Popen(['ffmpeg','-v','error','-i','idle_town.mp4','-vf','format=rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)
wr=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-maxrate','20M','-bufsize','28M','-pix_fmt','yuv420p','vis10.mp4'],stdin=subprocess.PIPE)
A0=load(*CL[0],edges[1]-DF+LEAD);cur=-1;A=None;rg=np.random.default_rng(2)
for i in range(NT):
    tt=i/30+1e-6
    if i<DF:
        fr=np.frombuffer(bp.stdout.read(W*H*3),np.uint8).reshape(H,W,3).copy()
        p=X['tv'].get(str(i));q=X['star'].get(str(i))
        if q:                                               # he twinkles out
            u=q[2];k=np.sin(min(1,u/.34)*np.pi)
            if k>.02:
                f=fr.astype(np.float32);dx=np.abs(xx-q[0]);dy=np.abs(yy-q[1]);g_=np.clip(1-(dx/(95*k+1))**.6-(dy/(150*k+1))**.6,0,1)+np.exp(-(dx**2+dy**2)/(26*k+1)**2);fr=np.clip(f+(255*np.clip(g_,0,1))[...,None],0,255).astype(np.uint8)
        if p and tt>=Q['hits'][1]:                          # the tv becomes the window
            x0,y1_,x1,y0=p;w=x1-x0;ft=A0[0][A0[1][i-DF+LEAD]];sc=max(w/W,(y1_-y0)/H*1.0);cx,cy=(x0+x1)/2,(y0+y1_)/2;sc=min(max(sc,.2),1.35) if (y1_-y0)<H*1.2 else 1.35
            M=np.float32([[sc,0,cx-W/2*sc],[0,sc,cy-H/2*sc]]);f=cv2.warpAffine(ft,M,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT)
            m=np.zeros((H,W,1),np.float32);a0,a1,b0,b1=[int(np.clip(v,0,L)) for v,L in((x0,W),(x1,W),(y0,H),(y1_,H))];m[b0:b1,a0:a1]=1;u=tt-Q['hits'][1];fl=.8*np.exp(-u*14);f=np.clip(f*(1.15)*(1-fl)+255*fl,0,255)
            gl=cv2.GaussianBlur(m[...,0],(0,0),70)[...,None];fr=np.clip(fr*(1+.9*gl*(1-m))+np.array([70,60,45])*gl*(1-m)*.5,0,255);fr=(fr*(1-m)+f*m).astype(np.uint8)
            if i>DF-7:fr=zoomblur(fr,.12*(i-DF+7)/7)
        for s,a,e,big in CP:
            if a-.02<=tt<e:
                q=eo((tt-a+.03)/.12);paste(fr,s,W/2,1660 if E['b2'][0]-.05<=a<E['b2'][1] else 1430,q,(.72+.28*q)*(1+.03*(tt-a)),0)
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
subprocess.run(['ffmpeg','-y','-v','error','-i','vis10.mp4','-i','idle.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart','kicked-for-idle.mp4'],check=True)
