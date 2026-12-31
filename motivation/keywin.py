import numpy as np,cv2
W,H=1080,1920
def make(cue,lead=.98,wide=False):
    # wide=True for doors, windshields and any opening that is not a circle: fills every magenta pixel instead of a disc
    # the scene paints a magenta disc; the first nature clip plays inside it and grows until it is the whole frame
    def window(i,tt,fr,G):
        p=G['X']['pup'].get(str(i));j=i-G['DF']+G['LEAD']
        f_=fr.astype(np.float32);k=np.clip((np.minimum(f_[...,0],f_[...,2])-f_[...,1]-70)/90,0,1)
        if p and k.max()>.3:
            x,y,r=p;yy,xx=np.mgrid[0:H,0:W];near=cv2.dilate(((np.minimum(f_[...,0],f_[...,2])-f_[...,1])>150).astype(np.uint8),np.ones((9,9))) if wide else ((xx-x)**2+(yy-y)**2<(r*1.35+14)**2);k=k*near
            k=cv2.erode(cv2.GaussianBlur(k.astype(np.float32),(0,0),1.2),np.ones((3,3)))[...,None]
            ft=G['A0'][0][G['A0'][1][max(0,j)]];z=3.3 if wide else 2.5;sc=float(np.clip(r*z/W,.34,1.0));q=min(1,max(0,(r*z/W-.34)/.66));cx=x*(1-q)+W/2*q;cy=y*(1-q)+H/2*q
            M=np.float32([[sc,0,cx-W/2*sc],[0,sc,cy-H/2*sc]]);f=cv2.warpAffine(ft,M,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT)
            gr=np.minimum(f_,f_[...,1:2]+60);fr=(np.where(k>0,gr,f_)*(1-k)+f*k).astype(np.uint8)
        if i>G['DF']-7:fr=G['zoomblur'](fr,.12*(i-G['DF']+7)/7)
        return fr
    return window
