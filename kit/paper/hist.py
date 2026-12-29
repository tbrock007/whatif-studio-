"""hist.py : period cast for the paper look. same renderer, same ink, new people"""
from cast import *
SPEC={
 'ras':dict(sk=(226,184,150),B=(.70,.42,.9),H=(.5,.42,.66),c=(46,44,58),pc=(34,32,42),hip=.8,hair=(44,32,28),eye=.13,brow=((40,28,26),34),ey=.36),
 'fel':dict(sk=(244,212,190),B=(.54,.32,.8),H=(.44,.38,.56),c=(120,30,44),pc=(30,30,40),hip=.86,hair=(38,28,30),eye=.12,brow=((46,32,30),13),ey=.42)}
def ftex(who,eyes,gx,gy,brow,mouth,sweat,v,hole=0):
    s=SPEC[who]
    def mk():
        w,h=s['H'][0],s['H'][2];im=paint(w,h,s['sk'],px=FP,lw=14);W,H=im.size;d=ImageDraw.Draw(im)
        L=lambda a,b,w=16,k=3,c=INK:wob(d,(a[0]*W,a[1]*H),(b[0]*W,b[1]*H),w,c,k)
        def poly(P,f,w=14):P=[(x*W,y*H) for x,y in P];d.polygon(P,fill=f);d.line(P+[P[0]],fill=INK,width=w,joint='curve')
        ey=s['ey']
        for ex in(.29,.71):
            r=s['eye']*W*(1.25 if eyes=='wide' else 1);cx,cy=ex*W,ey*H
            if who=='ras':L((ex-.13,ey+.095),(ex+.12,ey+.10),10,2,(150,100,84));d.ellipse([cx-r*1.35,cy-r*1.25,cx+r*1.35,cy+r*1.35],fill=(196,146,120))
            if eyes=='closed':L((ex-.11,ey),(ex+.11,ey+.01),17)
            else:
                P=[(cx+r*1.1*math.cos(t)+random.uniform(-4,4),cy+r*math.sin(t)+random.uniform(-4,4)) for t in np.linspace(0,6.28,18)[:-1]];d.polygon(P,fill=(251,248,240));d.line(P+[P[0]],fill=INK,width=14,joint='curve')
                pr=r*(.24 if eyes=='wide' else .42);px,py=cx+gx*r*.5,cy+gy*r*.5
                if who=='ras':d.ellipse([px-pr*1.7,py-pr*1.7,px+pr*1.7,py+pr*1.7],fill=(120,186,214),outline=INK,width=7)
                d.ellipse([px-pr*.8,py-pr*.8,px+pr*.8,py+pr*.8],fill=INK)
                if eyes=='half':d.pieslice([cx-r*1.14,cy-r*1.04,cx+r*1.14,cy+r*1.04],180,360,fill=tuple(int(q*.86) for q in s['sk']),outline=INK,width=12);L((ex-.13,ey),(ex+.13,ey),16)
        bc,bw=s['brow'];by=ey-.17;o={'flat':(0,0),'worried':(.05,-.045),'angry':(-.035,.045),'up':(-.045,-.045)}[brow]
        for A_,B_ in(((.12,by+o[0]),(.42,by+o[1])),((.58,by+o[1]),(.88,by+o[0]))):L(A_,B_,bw+10,3);L(A_,B_,bw,3,bc)
        if who=='ras':
            poly([(.44,.42),(.56,.42),(.62,.56),(.5,.6),(.38,.56)],(214,160,128));be=(60,42,34)
            poly([(.04,.52),(.2,.58),(.36,.60),(.5,.625),(.64,.60),(.8,.58),(.96,.52),(.97,.99),(.03,.99)],be,16)
            for x in np.linspace(.12,.88,10):L((x,.70+.03*math.sin(x*20)),(x+(x-.5)*.05,.97),9,4,(34,24,22))
            my,mw=.72,.15
        else:
            L((.5,.48),(.55,.60),13);L((.55,.60),(.45,.615),13);my,mw=.77,.14;d.ellipse([.14*W,.58*H,.27*W,.66*H],fill=(240,170,160));d.ellipse([.73*W,.58*H,.86*W,.66*H],fill=(240,170,160))
        def mo(hh,ww=1.):
            P=[(.5+mw*ww*math.cos(t),my+hh*math.sin(t)*(1 if math.sin(t)>0 else .7)) for t in np.linspace(0,6.28,16)[:-1]];poly(P,(96,30,36));d.polygon([((.5-mw*ww*.7)*W,(my-hh*.5)*H),((.5+mw*ww*.7)*W,(my-hh*.5)*H),((.5+mw*ww*.6)*W,(my-hh*.1)*H),((.5-mw*ww*.6)*W,(my-hh*.1)*H)],fill=(250,246,236))
        if mouth=='wob':
            P=[(.5-mw+i*mw/2.5,my+(.018 if i%2 else -.018)) for i in range(6)]
            for a,b in zip(P,P[1:]):L(a,b,17,1)
        elif mouth=='grin':mo(.055,1.5)
        elif mouth=='o':mo(.05,.6)
        else:L((.5-mw,my),(.5+mw,my),18)
        if sweat:
            for x,y in((.93,.27),(.07,.33),(.9,.52),(.1,.55))[:sweat]:poly([(x,y-.07),(x+.04,y),(x,y+.035),(x-.04,y)],(140,200,232),9)
        if hole:d.ellipse([.455*W,.10*H,.545*W,.17*H],fill=(60,16,22),outline=INK,width=10)
        return im
    return tex(('HF',who,eyes,round(gx,1),round(gy,1),brow,mouth,sweat,v,hole),mk)
def ttex(who,w,h,v):
    s=SPEC[who]
    def mk():
        im=paint(w,h,s['c']);W,H=im.size;d=ImageDraw.Draw(im)
        Q=lambda P,f,lw=8:(d.polygon([(x*W,y*H) for x,y in P],fill=f),d.line([(x*W,y*H) for x,y in P+[P[0]]],fill=INK,width=lw,joint='curve'))
        if who=='ras':
            wob(d,(.5*W,0),(.5*W,H),7);Q([(.1,.78),(.9,.76),(.9,.86),(.1,.88)],(150,60,44));wob(d,(.3*W,0),(.5*W,.5*H),9,(214,172,72));wob(d,(.7*W,0),(.5*W,.5*H),9,(214,172,72));Q([(.465,.46),(.535,.46),(.535,.53),(.60,.53),(.60,.585),(.535,.585),(.535,.70),(.465,.70),(.465,.585),(.40,.585),(.40,.53),(.465,.53)],(232,190,80),7)
        else:
            Q([(.5,.62),(.28,0),(.72,0)],(250,246,236));Q([(.42,.05),(.58,.05),(.55,.14),(.62,.26),(.5,.22),(.38,.26),(.45,.14)],(30,28,36));Q([(.28,0),(.5,.62),(.34,.5),(.16,.1)],(160,44,58));Q([(.72,0),(.5,.62),(.66,.5),(.84,.1)],(160,44,58));d.ellipse([.47*W,.72*H,.53*W,.76*H],fill=(232,190,80),outline=INK,width=6);Q([(.70,.24),(.84,.24),(.84,.34),(.77,.38),(.70,.34)],(232,190,80),6)
        return im
    return tex(('HT',who,v),mk)
def man(S,who,pos,yaw=0,eyes='open',gaze=(0,0),brow='flat',mouth='flat',sweat=0,hl=None,hr=None,lean=(0,0),head=(0,0,0),sit=False,legs=True,hole=0,elb=(0,0)):
    s=SPEC[who];v=S.boil;R=rz(yaw);O=A(pos,float);B,Hd,c,pc,sk,hip,hr_=s['B'],s['H'],s['c'],s['pc'],s['sk'],s['hip'],s['hair'];n=who;TR=R@rx(lean[0])@ry(lean[1]);Hp=O+A([0,0,hip]);T=lambda p:Hp+TR@(A(p,float)-A([0,0,hip]))
    if legs:
        for x in(-.15,.15):S.box((.22,.28,hip),O+R@A([x,0,hip/2+.02]),pc,R,name=n+'.leg');S.box((.24,.4,.12),O+R@A([x,-.06,.06]),(40,30,30),R,name=n+'.foot')
        if who=='ras':S.box((B[0]*1.06,B[1]*1.08,.5),O+R@A([0,0,hip-.16]),c,R,name=n+'.skirt',top=.94)
    S.box(B,T((0,0,hip+B[2]/2)),c,TR,front=ttex(who,B[0],B[2],v),top=.92,name=n+'.body');zt=hip+B[2];S.box((.18,.18,.16),T((0,0,zt+.04)),sk,TR,name=n+'.neck')
    HR=TR@rz(head[0])@rx(head[1])@ry(head[2]);hc=T((0,0,zt+.1))+HR@A([0,-.02,Hd[2]/2]);h=lambda p:hc+HR@A(p,float);z=Hd[2]/2;w=Hd[0]/2
    S.box(Hd,hc,sk,HR,front=ftex(who,eyes,*gaze,brow,mouth,sweat,v,hole),top=1.03,name=n+'.head')
    if who=='ras':
        S.box((.56,.48,.12),h((0,.02,z+.04)),hr_,HR,name=n+'.hair',top=.86)
        for q in(-1,1):S.box((.10,.40,.72),h((q*(w+.045),.05,-.06)),hr_,HR@ry(q*-3),name=n+'.hair');S.box((.17,.05,.14),h((q*.13,-.22,z-.05)),hr_,HR@ry(q*16),name=n+'.hair')
        S.box((.46,.08,.72),h((0,.25,-.06)),hr_,HR,name=n+'.hair');S.box((.36,.12,.34),h((0,-.19,-z-.13)),(60,42,34),HR,top=1.35,name=n+'.beard')
    else:
        S.box((.49,.42,.12),h((0,.02,z+.03)),hr_,HR,name=n+'.hair',top=.9);S.box((.30,.06,.09),h((-.07,-.205,z-.01)),hr_,HR@ry(-9),name=n+'.hair');S.box((.46,.08,.34),h((0,.21,.08)),hr_,HR,name=n+'.hair')
        for q in(-1,1):S.box((.06,.11,.14),h((q*(w+.03),.02,-.02)),sk,HR,name=n+'.ear')
    wd=.17 if who=='ras' else .14;l=.42;ret={'h':h,'HR':HR}
    for q,tg,k in((-1,hl,'L'),(1,hr,'R')):
        sh=T((q*(B[0]/2+wd*.42),0,zt-.1));ha=T((q*(B[0]/2+wd*.5+.03),-.03,zt-.1-l*1.9)) if tg is None else O+R@A(tg,float);e,ha=ik(sh,ha,l,l,R@A([q*(1+elb[0 if q<0 else 1]),.25,-.7]));u=(ha-e)/np.linalg.norm(ha-e)
        S.limb(sh,e,wd,c,name=n+'.arm'+k);S.limb(e,ha-u*.05,wd*.88,c,name=n+'.arm'+k);x=np.cross([0,1,.01],u);x/=np.linalg.norm(x);RR=np.stack([x,np.cross(u,x),u],1);S.box((wd*.86,wd*.86,.13),ha,sk,RR,name=n+'.hand'+k);ret[k]=(ha,RR)
    return ret
def cap(im,lines,y=1330,sz=120):
    p=Image.fromarray(im);d=ImageDraw.Draw(p)
    for i,l in enumerate(lines):
        f=ImageFont.truetype(FONT,int(sz*l[1]));wd=[(w,c) for w,c in l[0]];tw=sum(d.textlength(w+' ',font=f) for w,_ in wd)-d.textlength(' ',font=f);x=540-tw/2
        for w,c in wd:d.text((x,y),w,font=f,fill=c,stroke_width=11,stroke_fill=(28,22,26),anchor='lm');x+=d.textlength(w+' ',font=f)
        y+=sz*l[1]*1.18
    return np.array(p)
W_=(255,250,236);Y_=(255,206,60);R_=(255,92,72)
def cake(S,p,bite=0):
    p=A(p,float);S.box((.17,.17,.09),p,(232,150,170),top=.9);S.box((.18,.18,.045),p+A([0,0,.065]),(255,246,232),top=.86);S.box((.05,.05,.05),p+A([0,0,.11]),(214,40,50))
