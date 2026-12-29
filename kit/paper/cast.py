from eng import *
A=np.array
SK=dict(kevin=(240,200,166),gary=(232,168,140),cook=(222,176,132))
FP=900
def facetex(who,eyes,gx,gy,brow,mouth,sweat,burn,v):
    def mk():
        w,h=dict(kevin=(.46,.58),gary=(.52,.6),cook=(.5,.62))[who];im=paint(w,h,SK[who],px=FP,lw=14);W,H=im.size;d=ImageDraw.Draw(im);sk=SK[who]
        L=lambda a,b,w=16,k=3,c=INK:wob(d,(a[0]*W,a[1]*H),(b[0]*W,b[1]*H),w,c,k)
        def poly(P,fill,w=14,close=True):
            P=[(x*W,y*H) for x,y in P];d.polygon(P,fill=fill);d.line(P+[P[0]],fill=INK,width=w,joint='curve')
        E=dict(kevin=((.29,.42),(.72,.41),.135),gary=((.29,.40),(.72,.39),.105),cook=((.3,.36),(.72,.345),.12))[who]
        if who=='gary':
            for y in(.13,.17):L((.25,y),(.72,y-.01),7,3,(190,120,98))
            L((.2,.5),(.36,.52),8);L((.64,.51),(.8,.49),8);L((.12,.56),(.2,.74),8);L((.88,.55),(.81,.73),8)
        if who=='cook':L((.2,.475),(.4,.49),9);L((.62,.465),(.82,.45),9)
        if who=='kevin':
            for x,y in((.12,.56),(.17,.59),(.11,.61),(.86,.55),(.9,.59),(.83,.6)):d.ellipse([x*W-5,y*H-5,x*W+5,y*H+5],fill=(206,140,100))
        for (ex,ey) in E[:2]:
            r=E[2]*W*(1.22 if eyes=='wide' else 1);cx,cy=ex*W,ey*H
            if eyes in('closed','happy'):
                s=1 if eyes=='happy' else -1;P=[(cx+r*math.cos(t),cy-s*r*.55*math.sin(t)+s*r*.2) for t in np.linspace(0,math.pi,12)];d.line(P,fill=INK,width=17,joint='curve')
            else:
                P=[(cx+r*1.12*math.cos(t)+random.uniform(-4,4),cy+r*math.sin(t)+random.uniform(-4,4)) for t in np.linspace(0,6.28,18)[:-1]]
                d.polygon(P,fill=(251,248,240));d.line(P+[P[0]],fill=INK,width=14,joint='curve')
                pr=r*(.2 if eyes=='wide' else .3);px,py=cx+gx*r*.55,cy+gy*r*.5+(r*.25 if eyes=='half' else 0);d.ellipse([px-pr,py-pr,px+pr,py+pr],fill=INK)
                if eyes=='half':
                    dk=tuple(int(v*.88) for v in sk);d.pieslice([cx-r*1.14,cy-r*1.04,cx+r*1.14,cy+r*1.04],180,360,fill=dk,outline=INK,width=12);L(((cx-r*1.2)/W,cy/H),((cx+r*1.2)/W,cy/H),16)
            if who=='kevin':
                R=E[2]*W*1.38;d.ellipse([cx-R,cy-R,cx+R,cy+R],outline=(70,46,120),width=17)
        if who=='kevin':L((.29+.19,.41),(.72-.19,.41),16,2,(70,46,120))
        bc,bw=dict(kevin=((92,58,38),20),gary=((168,164,160),34),cook=((40,32,32),36))[who];by=dict(kevin=.2,gary=.24,cook=.23)[who]
        o={'flat':(0,0),'worried':(.045,-.045),'angry':(-.035,.045),'up':(-.045,-.045)}[brow]
        if eyes=='wide':o=(o[0]-.03,o[1]-.03)
        L((.13,by+o[0]),(.42,by+o[1]),bw+(8 if who!='kevin' else 0),4);L((.13,by+o[0]),(.42,by+o[1]),bw,4,bc);L((.6,by+o[1]),(.89,by+o[0]),bw+(8 if who!='kevin' else 0),4);L((.6,by+o[1]),(.89,by+o[0]),bw,4,bc)
        my=dict(kevin=.77,gary=.79,cook=.84)[who];mw=dict(kevin=.17,gary=.2,cook=.15)[who]
        if who=='kevin':L((.5,.5),(.55,.62),13);L((.55,.62),(.45,.63),13)
        if who=='gary':poly([(.42,.5),(.58,.49),(.65,.61),(.52,.66),(.38,.62)],(222,140,116))
        def mo(hh,ww=1.,teeth=True):
            P=[(.5+mw*ww*math.cos(t),my+hh*math.sin(t)*(1 if math.sin(t)>0 else .7)) for t in np.linspace(0,6.28,16)[:-1]];poly(P,(96,30,36))
            if teeth and hh>.035:d.polygon([((.5-mw*ww*.7)*W,(my-hh*.5)*H),((.5+mw*ww*.7)*W,(my-hh*.5)*H),((.5+mw*ww*.6)*W,(my-hh*.12)*H),((.5-mw*ww*.6)*W,(my-hh*.12)*H)],fill=(250,246,236))
            if hh>.06:d.ellipse([(.5-mw*.45)*W,(my+hh*.35)*H,(.5+mw*.45)*W,(my+hh*.85)*H],fill=(206,92,92))
        if mouth=='flat':L((.5-mw,my),(.5+mw,my-.01),18)
        elif mouth=='wob':
            P=[(.5-mw+i*mw/2.5,my+(.018 if i%2 else -.018)) for i in range(6)]
            for a,b in zip(P,P[1:]):L(a,b,17,1)
        elif mouth in('smile','frown'):
            s=1 if mouth=='smile' else -1;P=[((.5+mw*1.15*math.cos(t))*W,(my-s*.03+s*.055*math.sin(t))*H) for t in np.linspace(0,math.pi,12)];d.line(P,fill=INK,width=18,joint='curve')
        elif mouth=='grin':mo(.075,1.35)
        elif mouth=='o':mo(.05,.5,False)
        elif mouth[0]=='A':mo((.022,.045,.075)[int(mouth[1])-1]*(.75 if who=='cook' else 1),(1.05,.95,.9)[int(mouth[1])-1])
        if who=='cook':
            P=[(.5,.6),(.66,.585),(.86,.63),(.97,.73),(.82,.725),(.66,.735),(.5,.705),(.35,.74),(.18,.745),(.04,.76),(.14,.645),(.33,.595)];poly(P,(190,94,44),17)
            for x in(.2,.32,.44,.58,.7,.82):L((x,.63),(x+(x-.5)*.12,.7),10,2)
            d.ellipse([.4*W,.47*H,.66*W,.61*H],fill=(216,130,102),outline=INK,width=15)
        if sweat:
            for x,y in((.93,.3),(.07,.36),(.9,.5))[:sweat]:
                P=[(x,y-.06),(x+.035,y),(x,y+.03),(x-.035,y)];poly(P,(140,200,232),9)
        if burn:
            a=np.array(im).astype('float32');r=np.random.default_rng(5);m=cv2.resize(r.random((9,7)).astype('float32'),(W,H),interpolation=cv2.INTER_CUBIC)
            yy,xx=np.mgrid[0:H,0:W];e=np.minimum(np.minimum(xx/W,1-xx/W),np.minimum(yy/H,1-yy/H));k=np.clip((m*.2+.02-e)/.05,0,1)[...,None];a=a*(1-k)+A((44,30,26))*k;im=Image.fromarray(a.clip(0,255).astype('uint8'))
        return im
    return tex(('F',who,eyes,round(gx,1),round(gy,1),brow,mouth,sweat,burn,v),mk)
OUT=dict(kevin=dict(work=((178,160,214),(66,70,104)),home=((74,150,146),(84,72,64)),tux=((150,196,226),(150,196,226))),gary=dict(work=(( 138,98,66),(96,70,52)),home=((74,150,146),(70,70,84)),tux=((150,196,226),(150,196,226))),cook=dict(work=((240,236,224),(60,60,70)),robe=((70,58,86),(70,58,86))))
def torso(who,o,w,h,v):
    def mk():
        c=OUT[who][o][0];im=paint(w,h,c);d=ImageDraw.Draw(im);W,H=im.size
        Q=lambda P,f,lw=7:(d.polygon([(x*W,y*H) for x,y in P],fill=f),d.line([(x*W,y*H) for x,y in P+[P[0]]],fill=INK,width=lw,joint='curve'))
        if who=='cook' and o=='work':
            wob(d,(.5*W,0),(.5*W,H),8)
            for y in(.25,.48,.71):
                for x in(.36,.64):d.ellipse([x*W-13,y*H-13,x*W+13,y*H+13],fill=INK)
            d.polygon([(.7*W,.8*H),(.86*W,.76*H),(.88*W,.9*H),(.74*W,.93*H)],fill=(196,84,44))
        elif who=='cook':Q([(.36,0),(.64,0),(.6,H and 1),(.4,1)],(236,226,196));Q([(.44,.1),(.56,.1),(.56,.22),(.44,.22)],(250,248,240))
        elif o=='work' and who=='kevin':
            Q([(.5,.14),(.3,0),(.7,0)],(250,248,244));Q([(.45,.06),(.55,.06),(.6,.62),(.5,.74),(.4,.62)],(240,196,70));Q([(.66,.28),(.88,.28),(.88,.48),(.66,.48)],(196,180,226));wob(d,(.72*W,.2*H),(.72*W,.3*H),9,(60,80,170));wob(d,(.79*W,.2*H),(.79*W,.3*H),9,(190,50,44))
        elif o=='work':
            Q([(.5,.7),(.26,0),(.74,0)],(250,246,236));Q([(.45,.06),(.55,.06),(.58,.5),(.5,.62),(.42,.5)],(60,122,86));Q([(.26,0),(.5,.7),(.36,.55),(.18,.1)],(120,84,56));Q([(.74,0),(.5,.7),(.64,.55),(.82,.1)],(120,84,56));wob(d,(.5*W,.7*H),(.5*W,H),8)
        elif o=='home':
            for y in(.35,.55):
                P=[(x,y+(.07 if i%2 else 0)) for i,x in enumerate(np.linspace(.04,.96,13))];d.line([(x*W,yy*H) for x,yy in P],fill=(248,240,220),width=16,joint='curve')
            Q([(.36,0),(.64,0),(.5,.1)],SK[who])
        else:
            Q([(.5,.7),(.26,0),(.74,0)],(252,250,246))
            for x in(.4,.47,.53,.6):wob(d,(x*W,.02*H),((.5+(x-.5)*.3)*W,.5*H),5,(170,190,206))
            Q([(.5,.1),(.32,.03),(.32,.19)],(250,150,176));Q([(.5,.1),(.68,.03),(.68,.19)],(250,150,176));Q([(.26,0),(.5,.7),(.36,.55),(.18,.1)],(120,170,206));Q([(.74,0),(.5,.7),(.64,.55),(.82,.1)],(120,170,206));d.ellipse([.76*W,.2*H,.86*W,.28*H],fill=(236,70,80),outline=INK,width=6)
        return im
    return tex(('T',who,o,v),mk)
def person(S,who,pos,yaw=0,o='work',eyes='open',gaze=(0,0),brow='flat',mouth='flat',sweat=0,hl=None,hr=None,lean=(0,0),head=(0,0,0),sit=False,crump=0,burn=0,elb=(0,0),bob=0,legs=True,hold=None):
    """hl/hr: hand targets, local (x,y,z); None = arms at the sides. local -y = forward"""
    v=S.boil;R=rz(yaw);O=A(pos,float)+A([0,0,bob]);n=who
    B=dict(kevin=(.56,.32,.74),gary=(.72,.42,.8),cook=(.74,.42,.86))[who];H=dict(kevin=(.46,.4,.58),gary=(.52,.44,.6),cook=(.5,.42,.62))[who];c,pc=OUT[who][o];sk=SK[who]
    hip=.8;TR=R@rx(lean[0])@ry(lean[1]);Hp=O+A([0,0,hip]);T=lambda p:Hp+TR@(A(p,float)-A([0,0,hip]))
    if legs:
        if sit: 
            for x in(-.15,.15):S.box((.2,.5,.2),O+R@A([x,-.24,.72]),pc,R,name=n+'.leg')
        else:
            for x in(-.15,.15):S.box((.23,.28,.8),O+R@A([x,0,.42])-A([0,0,bob]),pc,R,name=n+'.leg');S.box((.24,.4,.12),O+R@A([x,-.06,.06])-A([0,0,bob]),(58,46,44),R,name=n+'.foot')
    S.box(B,T((0,0,hip+B[2]/2)),c,TR,front=torso(who,o,B[0],B[2],v),top=.94,name=n+'.body',crump=crump)
    zt=hip+B[2];S.box((.18,.18,.16),T((0,0,zt+.04)),sk,TR,name=n+'.neck')
    if who=='cook' and o=='work':S.box((.48,.32,.11),T((0,-.01,zt)),(200,60,50),TR,name=n+'.scarf')
    HR=TR@rz(head[0])@rx(head[1])@ry(head[2]);hc=T((0,0,zt+.1))+HR@A([0,-.02,H[2]/2]);h=lambda p:hc+HR@A(p,float)
    S.box(H,hc,sk,HR,front=facetex(who,eyes,gaze[0],gaze[1],brow,mouth,sweat,burn,v),top=1.04,name=n+'.head',crump=crump)
    for s in(-1,1):S.box((.07,.11,.15),h((s*(H[0]/2+.035),.02,-.02)),sk,HR,name=n+'.ear')
    z=H[2]/2
    if who=='kevin':
        hr_=(104,66,42);S.box((.52,.45,.12),h((0,.015,z+.04)),hr_,HR,name=n+'.hair',top=.92,crump=crump);S.box((.5,.1,.4),h((0,.22,.06)),hr_,HR,name=n+'.hair');S.box((.17,.06,.1),h((-.14,-.215,z-.03)),hr_,HR@ry(10),name=n+'.hair');S.box((.09,.09,.13),h((.12,.02,z+.14)),hr_,HR@ry(24),name=n+'.hair')
    if who=='gary':
        g=(176,172,168)
        for s in(-1,1):S.box((.07,.3,.2),h((s*(H[0]/2+.03),.09,.1)),g,HR,name=n+'.hair')
        S.box((.54,.08,.24),h((0,.24,.04)),g,HR,name=n+'.hair')
    if who=='cook':
        W=(242,238,228)
        if o=='work':S.box((.58,.5,.14),h((.02,0,z+.05)),W,HR,name=n+'.hat');S.box((.62,.52,.28),h((.05,0,z+.24)),W,HR@ry(-4),top=1.14,name=n+'.hat')
        else:S.box((.58,.5,.14),h((.02,0,z+.05)),W,HR,name=n+'.hat');S.box((.62,.52,.28),h((.05,0,z+.24)),W,HR@ry(-4),top=1.14,name=n+'.hat')
    w=.17 if who!='kevin' else .145;l=.36 if who=='kevin' else .4;ret={}
    for s,tg,k in((-1,hl,'L'),(1,hr,'R')):
        sh=T((s*(B[0]/2+w*.42),0,zt-.1))
        ha=T((s*(B[0]/2+w*.5+.03),-.03,zt-.1-l*1.9)) if tg is None else O+R@A(tg,float)
        e,ha=ik(sh,ha,l,l,R@A([s*(1+elb[0 if s<0 else 1]),.25,-.7]));u=(ha-e)/np.linalg.norm(ha-e)
        S.limb(sh,e,w,c,name=n+'.arm'+k);S.limb(e,ha-u*.05,w*.88,c,name=n+'.arm'+k);x=np.cross([0,1,.01],u);x/=np.linalg.norm(x);RR=np.stack([x,np.cross(u,x),u],1)
        S.box((w*.86,w*.86,.13),ha,sk,RR,name=n+'.hand'+k);ret[k]=(ha,RR)
    ret['h']=h;ret['HR']=HR;return ret