import numpy as np,cv2
OUT='starting-monday.mp4';END=('today','counts.',235)
CAPS=[('a1',["IN THIS TOWN..."],[1],'W',104,.15,1430),('a2',["EVERYBODY'S","STARTING MONDAY"],[.6,.65],'W',104,.2,1430),('b1',["RICK'S QUITTING","SMOKING."],[.62,.55],'W',104,.05,1500),('b2',["MONDAY."],[1],'Y',160,.15,1500),('c1',["LINDA'S HITTING","THE GYM."],[.62,.5],'W',104,.05,1560),('c2',["MONDAY."],[1],'Y',160,.15,1600),('d1',["BIG STEVE'S","FINALLY GONNA","TEXT HER BACK."],[.85,.55,.65],'W',104,.05,1770),('d2',["MONDAY!"],[1],'Y',180,.2,1500),
('e1',["THING IS..."],[1],'W',104,.2,1560),('e2',["IN THIS TOWN"],[1],'W',104,.2,1660),('e3',["IT'S ALWAYS","SUNDAY."],[.42,.5],'W',120,.3,1660),('f1',["WHAT'S TODAY"],[1],'W',120,.12,1660),('f2',["WHERE YOU LIVE?"],[1],'W',120,.15,1660)]
cut=[0,3,5,7,9,11];CL=[(4444,1.2,.62,1.5),(51506,14,.5,2.0),(4204,16,.42,2.2),(4149,4,.6,2.2),(4113,5,.42,1.9),(44370,20,.5,1.5)]
def window(i,tt,fr,G):
    W,H=1080,1920
    if tt>=G['Q']['tear']:                                   # the torn page leaves a magenta hole: the clip sits behind it
        p=G['X']['tv'].get(str(i));f_=fr.astype(np.float32);k=np.clip((np.minimum(f_[...,0],f_[...,2])-f_[...,1]-70)/90,0,1);k=cv2.erode(cv2.GaussianBlur(k,(0,0),1.2),np.ones((3,3)))[...,None]
        ft=G['A0'][0][G['A0'][1][i-G['DF']+G['LEAD']]];sc=1.35
        if p:
            x0,y1,x1,y0=p;sc=float(np.clip(max((x1-x0)/W,(y1-y0)/H)*1.02,1.0,1.35))
        M=np.float32([[sc,0,W/2*(1-sc)],[0,sc,H/2*(1-sc)]]);f=cv2.warpAffine(ft,M,(W,H),borderMode=cv2.BORDER_REFLECT);u=tt-G['Q']['tear'];fl=.35*np.exp(-u*9);f=f*(1-fl)+255*fl
        gr=np.minimum(f_,f_[...,1:2]*1.0+60);fr=(np.where(k>0,gr,f_)*(1-k)+f*k).astype(np.uint8)
    if i>G['DF']-7:fr=G['zoomblur'](fr,.12*(i-G['DF']+7)/7)
    return fr
