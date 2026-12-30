import json,re,subprocess,glob,sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;f30=lambda t:round(t*30+1e-6);J=json.load(open('leave.json'));E,Q,DROP,BT,T=(J[k] for k in('E','Q','DROP','BT','T'));DF=f30(DROP);NT=f30(T);PUP=json.load(open('pup.json'))
c=open('cut4.py').read();g={'np':np,'cv2':cv2,'W':W,'H':H,'f30':f30,'Image':Image,'ImageDraw':ImageDraw,'ImageFont':ImageFont};exec(c[c.index("OS='/usr"):c.index("sm=fn(MS")],g);fn,spr,draw,eo,cl,AN,OS=(g[k] for k in('fn','spr','draw','eo','cl','AN','OS'));CR=(255,236,205)
s8=open('v8.py').read();exec(s8[s8.index("G=lambda i"):s8.index("CL=[")]);exec(s8[s8.index("def zoomblur"):s8.index("bp=subprocess")])
s11=open('cap11.py').read();a=s11.index("def spr(");ns={'np':np,'cv2':cv2,'W':W,'H':H,'fn':fn,'AN':AN,'Image':Image,'ImageDraw':ImageDraw};exec(s11[a:s11.index("B='BIGTIMEBOT'")],ns);cs,paste=ns['spr'],ns['paste']
WH,YE=(255,255,255),(255,214,64)
CP=[]
def cap(k,ws,wt,col=WH,z=104,hold=.1):
    a,e=E[k];q=np.cumsum([0]+wt)/sum(wt)
    for i,w in enumerate(ws):CP.append((cs([(w,col)],z),a+(e-a)*q[i],a+(e-a)*q[i+1]+(hold if i==len(ws)-1 else 0),z>120))
cap('a1',["IN THIS TOWN..."],[1],hold=.2);cap('a2',["NOBODY","EVER LEAVES"],[.45,.6],hold=.15);cap('b1',["THAT'S DAVE."],[1]);cap('b2',["DAVE'S BEEN","ON THAT BENCH","SINCE THE DAY","I GOT HERE"],[.5,.62,.5,.42]);cap('c1',["AND HER?"],[1]);cap('c2',["SHE WALKS","THAT SAME LOOP"],[.5,.76])
cap('e1',["EVERY."],[1],YE,170,.14);cap('e2',["SINGLE."],[1],YE,170,.14);cap('e3',["DAY."],[1],YE,170,.28);cap('d1',["THEY'RE NOT","LAZY, MAN"],[.45,.4]);cap('d2',["THEY WERE","BUILT THAT WAY"],[.32,.55]);cap('w',["YOU WEREN'T."],[1],WH,128,.12)
cut=[0,3,5,7,9,11];edges=[DF+f30(k*BT) for k in cut]+[NT]
CL=[(4200,5,.45,2.4),(4282,3,.43,2.6),(28339,12,.12,2.4),(51492,4,.12,1.9),(4149,1,.6,2.2),(1704,1,.5,1.5)]
LEAD=18
it=lambda z:fn('serif-italic.ttf',z)
fz=lambda q,w:next(fn(AN,z) for z in range(560,60,-6) if fn(AN,z).getlength(q)<=w)
y1,y2=E['y1'],E['y2'];d1=y1[1]-y1[0];d2=y2[1]-y2[0]
# (sprite, start, end, y)
LN=[(spr("so why does your",it(118),CR,.45),y1[0],y2[0]-.10,.40),(spr("TODAY",fz("TODAY",860),(255,255,255),pad=120),y1[0]+d1*.62,y2[0]-.10,.525),
 (spr("look exactly like your",it(108),CR,.45),y2[0],y2[1]+.75,.40),(spr("YESTERDAY?",fz("YESTERDAY?",960),(255,255,255),pad=120),y2[0]+d2*.60,y2[1]+.75,.512)]
ta=DROP+11*BT+.15;END=[(spr("leave",it(250),CR,.45),ta,99,.40),(spr("town.",it(250),CR,.45),ta+.38,99,.505)]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
# soft darkening behind the line so it reads over bright footage
SH=(1-.42*np.exp(-(((yy-H*.46)/330)**2)))[...,None].astype(np.float32)
bp=subprocess.Popen(['ffmpeg','-v','error','-i','leave_town.mp4','-vf','format=rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)
wr=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-maxrate','20M','-bufsize','28M','-pix_fmt','yuv420p','vis9.mp4'],stdin=subprocess.PIPE)
A0=load(*CL[0],edges[1]-DF+LEAD);cur=-1;A=None;rg=np.random.default_rng(2)
for i in range(NT):
    tt=i/30+1e-6
    if i<DF:
        fr=np.frombuffer(bp.stdout.read(W*H*3),np.uint8).reshape(H,W,3).copy()
        p=PUP.get(str(i))
        if p and i>=DF-LEAD+1:                              # her pupil is a window onto the road
            x,y,r=p;ft=A0[0][A0[1][i-DF+LEAD]];q=cl((i-(DF-14))/13);sc=max(.12,min(1.35,r*2.3/W*1.35)) if r<800 else 1.35
            M=np.float32([[sc,0,x-W/2*sc],[0,sc,y-H/2*sc]]);f=cv2.warpAffine(ft,M,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT);m=np.zeros((H,W),np.float32);cv2.circle(m,(int(x),int(y)),int(r*1.05+1),1.,-1,cv2.LINE_AA)
            m=cv2.GaussianBlur(m,(0,0),1+r*.02)[...,None]*cl(q*1.8);fr=(fr*(1-m)+f*m).astype(np.uint8)
            if i>DF-9:fr=zoomblur(fr,.12*(i-DF+9)/9)
        if abs(tt-Q['sign'])<.001:pass
        for s,a,e,big in CP:
            if a-.02<=tt<e:
                q=eo((tt-a+.03)/.12);paste(fr,s,W/2,1430,q,(.72+.28*q)*(1+.03*(tt-a)),0)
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
        fr=fr.copy();o=max(cl((tt-y1[0])/.3)*(1-cl((tt-y2[1]-.6)/.3)),cl((tt-ta)/.5))
        if o>0:fr=np.clip(fr*(1-o+o*SH),0,255).astype(np.uint8)
        for s,a,e,yp in LN+END:
            if a<=tt<e+.18:
                q=eo((tt-a)/.32);x=cl((tt-e)/.18);draw(fr,s,W/2,H*yp+(1-q)*34,q*(1-x),(1.10-.10*q)*(1+.012*(tt-a)),(1-q)*24+x*20,(1-q)*24+x*20)
    if T-tt<.5:fr=(fr*cl((T-tt)/.5)).astype(np.uint8)
    wr.stdin.write(fr.tobytes())
wr.stdin.close();wr.wait()
subprocess.run(['ffmpeg','-y','-v','error','-i','vis9.mp4','-i','leave.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart','nobody-ever-leaves.mp4'],check=True)
