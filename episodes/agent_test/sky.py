"""painted sky: piled clouds, white tops, coral bellies"""
import numpy as np,cv2
W,H=2400,1600; rng=np.random.default_rng(4)
y=np.linspace(0,1,H)[:,None]; top=np.array([196,98,28.]);bot=np.array([232,186,120.])
im=np.repeat((top*(1-y)+bot*y)[:,None,:],W,1).astype(np.float32)
def cloud(cx,cy,s,n):
    P=[(cx+rng.normal(0,.55)*s,cy-abs(rng.normal(0,.42))*s,rng.uniform(.10,.30)*s) for _ in range(n)]; P.sort(key=lambda p:p[1])
    for x,yy,r in P:
        d=(yy-(cy-s))/(s*1.1)
        for k,(ox,oy,c) in enumerate([(0,.16,(178,150,214)),(.0,.0,(150,168,250)),(-.10,-.13,(196,214,252)),(-.16,-.24,(238,244,255))]):
            rr=r*(1-.16*k); 
            if k==1 and d<.45: c=(205,205,250)
            cv2.ellipse(im,(int(x+ox*r),int(yy+oy*r)),(int(rr*1.15),int(rr*.9)),0,0,360,c,-1,cv2.LINE_AA)
    cv2.rectangle(im,(int(cx-s*1.2),int(cy+.06*s)),(int(cx+s*1.2),int(cy+.10*s)),(226,196,170),-1)
for a in [(330,1040,250,40),(1130,1090,330,56),(1820,1050,270,42),(760,700,130,14),(1560,610,190,20),(230,560,130,12),(2150,700,120,12)]: cloud(*a)
sea=int(H*.72); im[sea:]=np.array([150,84,22.])*np.linspace(1.25,.8,H-sea)[:,None,None]
for _ in range(700):
    yy=int(rng.uniform(sea,H)); L=int(10+90*(yy-sea)/(H-sea)); x=int(rng.uniform(0,W)); cv2.line(im,(x,yy),(x+L,yy),[(214,170,96),(120,60,14),(200,190,240)][rng.integers(3)],2+(yy-sea)//90,cv2.LINE_AA)
cv2.imwrite('sky.png',np.clip(im,0,255).astype(np.uint8))
