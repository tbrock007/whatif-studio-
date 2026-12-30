import numpy as np,cv2
OUT='it-was-never-the-lag.mp4';END=('make','the jump.',235)
CAPS=[('a1',["THIS IS KYLE"],[1],'W',104,.1,1430),('a2',["EVERY TIME","KYLE DIES..."],[.62,.8],'W',104,.05,1560),('a3',["IT'S LAG."],[1],'Y',130,.2,1560),('b1',["WALKS STRAIGHT","INTO LAVA?"],[.6,.52],'W',104,.05,1560),('b2',["LAG."],[1],'Y',150,.1,1620),('c1',["GETS HIS ASS BEAT","BY A NINE YEAR OLD?"],[.72,.95],'W',104,.05,1560),('c2',["LAG!"],[1],'Y',170,.15,1560),
('d1',["THEN ONE DAY"],[1],'W',104,.1,1620),('d2',["HE ACTUALLY","CHECKED HIS PING"],[.45,.72],'W',104,.15,1620),('e1',["TWELVE."],[1],'R',170,.2,300),('e2',["BEST CONNECTION","IN THE WHOLE","DAMN SERVER"],[.75,.45,.6],'W',104,.12,1560),('f',["IT WAS NEVER","THE LAG."],[.6,.45],'W',120,.12,1430)]
cut=[0,4,8,11,14,17];CL=[(3133,.2,.5,1.4),(4282,1,.43,2.4),(28339,20,.12,2.4),(4200,12,.5,2.4),(4038,.5,.72,1.8),(51492,11,.14,1.4)]
def window(i,tt,fr,G):
    p=G['X']['pup'].get(str(i));h=G['Q']['hits'];W,H=1080,1920
    if p and tt>=h[3]+.08:
        x,y,r=p;q=min(1,(tt-h[3]-.08)/.1);ft=G['A0'][0][G['A0'][1][i-G['DF']+G['LEAD']]];sc=max(.3,min(1.35,r*2.4/W*1.2));M=np.float32([[sc,0,x-W*.5*sc],[0,sc,y-H*.47*sc]]);f=cv2.warpAffine(ft,M,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT)
        m=np.zeros((H,W),np.float32);cv2.circle(m,(int(x),int(y)),int(r),1.,-1,cv2.LINE_AA);m=cv2.GaussianBlur(m,(0,0),1.5+r*.03)[...,None]*q;fr=(fr*(1-m)+f*m).astype(np.uint8)
    if i>G['DF']-8:fr=G['zoomblur'](fr,.13*(i-G['DF']+8)/8)
    return fr
