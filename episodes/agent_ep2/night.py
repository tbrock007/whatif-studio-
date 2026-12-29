"""painted night outside the hotel: moon, mountains, pines, fat snowflakes"""
import numpy as np,cv2
W,H=2400,1600; g=np.random.default_rng(6); y=np.linspace(0,1,H)[:,None]
im=np.repeat((np.array([96,34,18.])*(1-y)+np.array([196,120,70.])*y)[:,None,:],W,1).astype(np.float32)
for r,c in((330,(140,74,40)),(230,(168,104,62)),(120,(214,236,250))): cv2.circle(im,(1500,420),r,c,-1,cv2.LINE_AA)
for _ in range(130): cv2.circle(im,(int(g.uniform(0,W)),int(g.uniform(0,700))),int(g.integers(2,5)),(230,220,200),-1,cv2.LINE_AA)
def ridge(b,a,c,snow,s):
    x=np.arange(0,W+1,60); h=b-a*np.abs(np.sin(x/310.+s))-a*.35*g.uniform(0,1,len(x)); P=[(int(u),int(v)) for u,v in zip(x,h)]; cv2.fillPoly(im,[np.array(P+[(W,H),(0,H)])],c,cv2.LINE_AA)
    for i in range(1,len(P)-1):
        if P[i][1]<=min(P[i-1][1],P[i+1][1])+14: u,v=P[i]; cv2.fillPoly(im,[np.array([(u,v),(u+58,v+95),(u+18,v+70),(u-6,v+125),(u-26,v+66),(u-60,v+90)])],snow,cv2.LINE_AA)
ridge(1010,330,(150,84,58),(246,214,190),.4); ridge(1130,210,(118,60,44),(224,180,150),2.1)
cv2.rectangle(im,(0,1180),(W,H),(240,206,176),-1)
for _ in range(46):
    x=int(g.uniform(0,W)); b=int(g.uniform(1170,1420)); s=(b-1000)*.95+60
    for k in range(4): w=s*(.20+.11*k); t=b-s*(1.25-.27*k); cv2.fillPoly(im,[np.array([(x,int(t-s*.34)),(int(x+w),int(t+s*.10)),(int(x-w),int(t+s*.10))])],(74,52,26),cv2.LINE_AA); cv2.fillPoly(im,[np.array([(x,int(t-s*.34)),(int(x+w*.62),int(t-s*.04)),(int(x),int(t-s*.12)),(int(x-w*.55),int(t-s*.05))])],(250,226,206),cv2.LINE_AA)
for _ in range(420): cv2.circle(im,(int(g.uniform(0,W)),int(g.uniform(0,H))),int(g.integers(4,13)),(252,240,230),-1,cv2.LINE_AA)
cv2.imwrite('night.png',np.clip(im,0,255).astype(np.uint8))
