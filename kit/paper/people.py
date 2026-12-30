"""people.py : any period character for the paper look. One spec per person, same ink and paper as Kevin."""
from cast import *
SPEC={
 'ras':dict(sk=(226,184,150),B=(.70,.42,.9),H=(.5,.42,.66),c=(46,44,58),pc=(34,32,42),hip=.8,hair=(44,32,28),eye=.13,brow=((40,28,26),34),ey=.36,iris=(120,186,214),bags=1,nose='wedge',beard=(60,42,34),skirt=.5),
 'fel':dict(sk=(244,212,190),B=(.54,.32,.8),H=(.44,.38,.56),c=(120,30,44),pc=(30,30,40),hip=.86,hair=(38,28,30),eye=.12,brow=((46,32,30),13),ey=.42,cheek=1,nose='line'),
 'pur':dict(sk=(236,190,164),B=(.66,.4,.8),H=(.5,.42,.56),c=(70,92,72),pc=(40,44,44),hip=.8,hair=(120,84,52),eye=.105,brow=((110,74,44),22),ey=.38,nose='wedge',tache=(150,98,52),goat=(150,98,52),glass=1,bald=1),
 'dmi':dict(sk=(242,206,180),B=(.56,.34,.84),H=(.42,.38,.58),c=(36,58,104),pc=(30,36,60),hip=.9,hair=(178,130,70),eye=.115,brow=((140,98,56),15),ey=.42,nose='line',tache=(178,130,70)),
 'emp':dict(sk=(248,218,200),B=(.56,.36,.8),H=(.45,.4,.56),c=(226,214,238),pc=(210,196,226),hip=.82,hair=(150,96,58),eye=.13,brow=((120,76,48),11),ey=.42,cheek=1,nose='line',lips=(200,70,80),lash=1,skirt=.82,crown=1),
 'iri':dict(sk=(248,216,196),B=(.5,.32,.78),H=(.44,.39,.56),c=(44,112,104),pc=(36,92,86),hip=.84,hair=(56,34,34),eye=.135,brow=((56,34,34),12),ey=.42,cheek=1,nose='line',lips=(206,46,60),lash=1,skirt=.82,bob=1,pearls=1),
 'vio':dict(sk=(248,216,196),B=(.52,.32,.76),H=(.45,.40,.57),c=(44,42,54),pc=(38,36,46),hip=.8,hair=(168,74,40),eye=.13,brow=((130,56,32),13),ey=.42,iris=(110,170,120),cheek=1,nose='line',lips=(204,80,76),lash=1,skirt=.78,bob=1,maid=1),
 'vin':dict(sk=(248,216,196),B=(.52,.32,.76),H=(.45,.40,.57),c=(112,146,186),pc=(92,124,162),hip=.8,hair=(168,74,40),eye=.13,brow=((130,56,32),13),ey=.42,iris=(110,170,120),cheek=1,nose='line',lips=(204,80,76),lash=1,skirt=.78,bob=1,veil=1),
 'old':dict(sk=(240,206,186),B=(.56,.34,.74),H=(.45,.40,.57),c=(150,96,130),pc=(110,72,98),hip=.76,hair=(176,88,56),eye=.12,brow=((150,110,96),13),ey=.42,iris=(110,170,120),cheek=1,nose='line',lips=(190,90,90),glass=1,skirt=.74,bob=1,wrk=1),
 'off':dict(sk=(236,196,168),B=(.62,.36,.84),H=(.46,.42,.56),c=(30,38,66),pc=(26,30,50),hip=.84,hair=(70,50,40),eye=.115,brow=((60,42,34),20),ey=.44,nose='wedge',tache=(84,58,42),peak=1),
 'mom':dict(sk=(232,190,158),B=(.56,.34,.76),H=(.45,.4,.56),c=(140,70,60),pc=(110,54,48),hip=.8,hair=(36,28,30),eye=.13,brow=((36,28,30),14),ey=.42,cheek=1,nose='line',lash=1,skirt=.78,bob=1,scarf=1),
 'sai':dict(sk=(238,200,172),B=(.58,.34,.8),H=(.44,.4,.54),c=(240,240,236),pc=(48,66,110),hip=.84,hair=(196,150,84),eye=.12,brow=((150,110,60),16),ey=.44,nose='line',tar=1),
 'mar':dict(sk=(240,206,178),B=(.5,.32,.76),H=(.44,.39,.56),c=(70,110,170),pc=(56,90,146),hip=.8,hair=(74,48,34),eye=.13,brow=((60,38,28),14),ey=.42,iris=(120,186,214),cheek=1,nose='line',lash=1,skirt=.8,bob=1),
 'doc':dict(sk=(230,190,160),B=(.62,.38,.86),H=(.48,.42,.58),c=(238,238,232),pc=(70,74,90),hip=.82,hair=(196,196,196),eye=.11,brow=((170,170,170),26),ey=.4,nose='wedge',tache=(206,206,204),glass=1,skirt=.4,bald=1),
 'jud':dict(sk=(234,180,154),B=(.76,.44,.86),H=(.54,.46,.6),c=(150,30,40),pc=(40,30,34),hip=.8,hair=(240,236,224),eye=.10,brow=((230,226,214),28),ey=.38,nose='wedge',wig=1,skirt=.8)}
def ftex(who,eyes='open',gx=0,gy=0,brow='flat',mouth='flat',sweat=0,v=0,hole=0):
    s=SPEC[who]
    def mk():
        w,h=s['H'][0],s['H'][2];im=paint(w,h,s['sk'],px=FP,lw=14);W,H=im.size;d=ImageDraw.Draw(im)
        L=lambda a,b,w=16,k=3,c=INK:wob(d,(a[0]*W,a[1]*H),(b[0]*W,b[1]*H),w,c,k)
        def poly(P,f,w=14):P=[(x*W,y*H) for x,y in P];d.polygon(P,fill=f);d.line(P+[P[0]],fill=INK,width=w,joint='curve')
        ey=s['ey'];dk=lambda q,k:tuple(int(a*k) for a in q)
        if s.get('bald'):
            for y in(.11,.16):L((.28,y),(.70,y-.01),7,3,dk(s['sk'],.8))
        for ex in(.29,.71):
            r=s['eye']*W*(1.25 if eyes=='wide' else 1);cx,cy=ex*W,ey*H
            if s.get('bags'):L((ex-.13,ey+.095),(ex+.12,ey+.10),10,2,(150,100,84));d.ellipse([cx-r*1.35,cy-r*1.25,cx+r*1.35,cy+r*1.35],fill=(196,146,120))
            if eyes in('closed','happy'):
                q=-1 if eyes=='happy' else 1;P=[(cx+r*math.cos(a),cy+q*r*.5*math.sin(a)-q*r*.2) for a in np.linspace(0,math.pi,12)];d.line(P,fill=INK,width=17,joint='curve')
            elif eyes=='x':L((ex-.09,ey-.07),(ex+.09,ey+.07),17);L((ex+.09,ey-.07),(ex-.09,ey+.07),17)
            else:
                P=[(cx+r*1.1*math.cos(t)+random.uniform(-4,4),cy+r*math.sin(t)+random.uniform(-4,4)) for t in np.linspace(0,6.28,18)[:-1]];d.polygon(P,fill=(251,248,240));d.line(P+[P[0]],fill=INK,width=14,joint='curve')
                pr=r*(.24 if eyes=='wide' else .42);px,py=cx+gx*r*.5,cy+gy*r*.5
                if s.get('iris'):d.ellipse([px-pr*1.7,py-pr*1.7,px+pr*1.7,py+pr*1.7],fill=s['iris'],outline=INK,width=7)
                d.ellipse([px-pr*.8,py-pr*.8,px+pr*.8,py+pr*.8],fill=INK)
                if eyes=='half':d.pieslice([cx-r*1.14,cy-r*1.04,cx+r*1.14,cy+r*1.04],180,360,fill=dk(s['sk'],.86),outline=INK,width=12);L((ex-.13,ey),(ex+.13,ey),16)
            if s.get('lash'):
                q=-1 if ex<.5 else 1
                for a in(.2,.55):L((ex+q*.10*math.cos(a),ey-.10*math.sin(a)-.01),(ex+q*.16*math.cos(a),ey-.19*math.sin(a)-.01),10,1)
            if s.get('glass'):R=s['eye']*W*1.45;d.ellipse([cx-R,cy-R,cx+R,cy+R],outline=(196,156,70),width=14)
        if s.get('glass'):L((.29+.15,ey),(.71-.15,ey),14,2,(196,156,70))
        bc,bw=s['brow'];by=ey-.17-(.03 if s.get('glass') else 0);o={'flat':(0,0),'worried':(.05,-.045),'angry':(-.035,.05),'up':(-.045,-.045),'sly':(-.05,.03)}[brow]
        for i,(A_,B_) in enumerate((((.12,by+o[0]),(.42,by+o[1])),((.58,by+o[1]),(.88,by+o[0])))):
            if brow=='sly' and i==1:A_,B_=(.58,by-.02),(.88,by-.07)
            L(A_,B_,bw+10,3);L(A_,B_,bw,3,bc)
        if s['nose']=='wedge':n=ey+.06;poly([(.44,n),(.56,n),(.62,n+.14),(.5,n+.18),(.38,n+.14)],dk(s['sk'],.93))
        else:L((.5,.48),(.55,.60),13);L((.55,.60),(.45,.615),13)
        my,mw=.79,.14
        if s.get('cheek'):
            for x in(.14,.73):d.ellipse([x*W,.58*H,(x+.13)*W,.66*H],fill=(240,166,158))
        if s.get('beard'):
            be=s['beard'];poly([(.04,.52),(.2,.58),(.36,.60),(.5,.625),(.64,.60),(.8,.58),(.96,.52),(.97,.99),(.03,.99)],be,16);my,mw=.72,.15
            for x in np.linspace(.12,.88,10):L((x,.76+.02*math.sin(x*20)),(x+(x-.5)*.05,.97),9,4,dk(be,.6))
        def mo(hh,ww=1.):
            P=[(.5+mw*ww*math.cos(t),my+hh*math.sin(t)*(1 if math.sin(t)>0 else .7)) for t in np.linspace(0,6.28,16)[:-1]];poly(P,(96,30,36))
            if hh>.028:d.polygon([((.5-mw*ww*.7)*W,(my-hh*.5)*H),((.5+mw*ww*.7)*W,(my-hh*.5)*H),((.5+mw*ww*.6)*W,(my-hh*.1)*H),((.5-mw*ww*.6)*W,(my-hh*.1)*H)],fill=(250,246,236))
            if hh>.065:d.ellipse([(.5-mw*.45)*W,(my+hh*.35)*H,(.5+mw*.45)*W,(my+hh*.85)*H],fill=(206,92,92))
        lc=s.get('lips',INK)
        if mouth=='wob':
            P=[(.5-mw+i*mw/2.5,my+(.018 if i%2 else -.018)) for i in range(6)]
            for a,b in zip(P,P[1:]):L(a,b,17,1,lc)
        elif mouth in('smile','frown','smirk'):
            q=1 if mouth!='frown' else -1;P=[((.5+mw*1.15*math.cos(t))*W,(my-q*.03+q*.055*math.sin(t)-(.03*math.cos(t) if mouth=='smirk' else 0))*H) for t in np.linspace(0,math.pi,12)];d.line(P,fill=lc,width=18,joint='curve')
        elif mouth in('grin','o','yell','m1','m2'):mo(*dict(grin=(.055,1.5),o=(.05,.6),yell=(.09,1.15),m1=(.024,.9),m2=(.045,1.))[mouth])
        else:L((.5-mw,my),(.5+mw,my-.01),18,3,lc)
        if s.get('tache'):
            y0=my-.085;poly([(.5,y0),(.66,y0-.02),(.86,y0+.02),(.94,y0-.035),(.88,y0+.07),(.66,y0+.05),(.5,y0+.035),(.34,y0+.05),(.12,y0+.07),(.06,y0-.035),(.14,y0+.02),(.34,y0-.02)],s['tache'],12)
        if s.get('goat'):poly([(.38,my+.07),(.62,my+.07),(.57,.995),(.43,.995)],s['goat'],12)
        if sweat:
            for x,y in((.93,.27),(.07,.33),(.9,.52),(.1,.55))[:sweat]:poly([(x,y-.07),(x+.04,y),(x,y+.035),(x-.04,y)],(140,200,232),9)
        if hole:d.ellipse([.455*W,.085*H,.545*W,.155*H],fill=(60,16,22),outline=INK,width=10)
        return im
    return tex(('HF',who,eyes,round(gx,1),round(gy,1),brow,mouth,sweat,v,hole),mk)
def ttex(who,w,h,v,holes=0):
    s=SPEC[who]
    def mk():
        im=paint(w,h,s['c']);W,H=im.size;d=ImageDraw.Draw(im);G=(232,190,80)
        Q=lambda P,f,lw=8:(d.polygon([(x*W,y*H) for x,y in P],fill=f),d.line([(x*W,y*H) for x,y in P+[P[0]]],fill=INK,width=lw,joint='curve'))
        dot=lambda x,y,r=13,f=G:d.ellipse([x*W-r,y*H-r,x*W+r,y*H+r],fill=f,outline=INK,width=6)
        if who=='ras':
            wob(d,(.5*W,0),(.5*W,H),7);Q([(.1,.78),(.9,.76),(.9,.86),(.1,.88)],(150,60,44));wob(d,(.3*W,0),(.5*W,.5*H),9,(214,172,72));wob(d,(.7*W,0),(.5*W,.5*H),9,(214,172,72));Q([(.465,.46),(.535,.46),(.535,.53),(.60,.53),(.60,.585),(.535,.585),(.535,.70),(.465,.70),(.465,.585),(.40,.585),(.40,.53),(.465,.53)],G,7)
        elif who=='fel':
            Q([(.5,.62),(.28,0),(.72,0)],(250,246,236));Q([(.42,.05),(.58,.05),(.55,.14),(.62,.26),(.5,.22),(.38,.26),(.45,.14)],(30,28,36));Q([(.28,0),(.5,.62),(.34,.5),(.16,.1)],(160,44,58));Q([(.72,0),(.5,.62),(.66,.5),(.84,.1)],(160,44,58));dot(.5,.74);Q([(.70,.24),(.84,.24),(.84,.34),(.77,.38),(.70,.34)],G,6)
        elif who=='pur':
            wob(d,(.5*W,0),(.5*W,H),8);Q([(.36,0),(.64,0),(.5,.12)],(250,246,236));[dot(.58,y) for y in(.25,.45,.65,.85)];Q([(.12,.2),(.36,.2),(.36,.34),(.12,.34)],dk_(s['c'],.8));wob(d,(.05*W,.02*H),(.95*W,.8*H),16,(92,58,40))
        elif who=='dmi':
            wob(d,(.5*W,0),(.5*W,H),8);[(dot(.38,y,11),dot(.62,y,11)) for y in(.18,.36,.54,.72)];Q([(0,0),(.24,0),(.2,.08),(0,.1)],G,6);Q([(1,0),(.76,0),(.8,.08),(1,.1)],G,6);[Q([(x,.24),(x+.09,.24),(x+.09,.32),(x,.32)],f,5) for x,f in((.68,(200,50,50)),(.80,(80,150,200)))];Q([(0,.86),(1,.84),(1,.93),(0,.95)],(150,60,44))
        elif who=='emp':
            Q([(.3,0),(.7,0),(.5,.2)],s['sk']);Q([(.08,.02),(.24,0),(.92,.92),(.76,.96)],(90,140,200));dot(.5,.45,22);[dot(.3+.05*i,.05+.12*math.sin(math.pi*i/8),9,(250,250,250)) for i in range(9)]
        elif who=='iri':
            Q([(.3,0),(.7,0),(.5,.24)],s['sk']);[dot(.34+.04*i,.03+.30*math.sin(math.pi*i/8),10,(250,248,240)) for i in range(9)];Q([(.05,.78),(.95,.74),(.95,.84),(.05,.88)],(228,186,84),6)
        elif who in('vio','vin'):
            Q([(.22,0),(.78,0),(.72,.30),(.28,.30)],(250,248,240));Q([(.16,.30),(.84,.30),(.92,1),(.08,1)],(250,248,240));Q([(.36,0),(.64,0),(.56,.12),(.5,.05),(.44,.12)],(255,255,255));wob(d,(.10*W,.52*H),(.90*W,.52*H),9);dot(.5,.18,11,(168,74,40) if who=='vio' else (90,150,200))
        elif who=='old':
            Q([(.36,0),(.64,0),(.5,.24)],(250,240,224));wob(d,(.5*W,.24*H),(.5*W,H),7);[dot(.56,y,10) for y in(.38,.56,.74,.9)];Q([(.14,.6),(.38,.6),(.38,.8),(.14,.8)],dk_(s['c'],.85))
        elif who=='off':
            Q([(.34,0),(.66,0),(.5,.24)],(250,246,236));Q([(.46,.02),(.54,.02),(.55,.2),(.5,.24),(.45,.2)],(24,24,34));wob(d,(.5*W,.24*H),(.5*W,H),7);[(dot(.36,y,12),dot(.64,y,12)) for y in(.36,.56,.76)]
        elif who=='mom':
            Q([(0,0),(1,0),(.62,.5),(.5,.62),(.38,.5)],(206,150,90));[wob(d,(.1*W+i*.09*W,.04*H),(.3*W+i*.045*W,.40*H),6,(150,90,50)) for i in range(9)];Q([(.08,.86),(.92,.84),(.92,.92),(.08,.94)],(222,176,90),6)
        elif who=='sai':
            [wob(d,(0,y*H),(W,y*H),13,(70,100,160)) for y in(.42,.54,.66,.78,.9)];Q([(.1,0),(.9,0),(.74,.3),(.5,.36),(.26,.3)],(60,90,150));Q([(.4,.2),(.6,.2),(.56,.5),(.5,.42),(.44,.5)],(200,60,56))
        elif who=='mar':
            Q([(.28,0),(.72,0),(.5,.24)],(250,246,236));wob(d,(.5*W,.24*H),(.5*W,H),6);Q([(.05,.8),(.95,.78),(.95,.88),(.05,.9)],(250,246,236),6)
        elif who=='doc':
            Q([(.36,0),(.64,0),(.5,.3)],(120,170,200));Q([(.46,.04),(.54,.04),(.56,.26),(.5,.3),(.44,.26)],(40,50,70));wob(d,(.5*W,.3*H),(.5*W,H),7);Q([(.62,.42),(.86,.42),(.86,.6),(.62,.6)],(226,226,220));[dot(.45,y,9,(90,90,100)) for y in(.5,.7,.9)]
        elif who=='jud':
            Q([(.3,0),(.7,0),(.66,.95),(.34,.95)],(250,246,236));Q([(.4,.02),(.6,.02),(.58,.3),(.5,.34),(.42,.3)],(255,255,255));wob(d,(.5*W,.34*H),(.5*W,.95*H),6)
        if holes:
            for x,y in((.70,.30),):d.ellipse([x*W-16,y*H-16,x*W+16,y*H+16],fill=(60,16,22),outline=INK,width=8)
        return im
    return tex(('HT',who,v,holes),mk)
dk_=lambda q,k:tuple(int(a*k) for a in q)
def man(S,who,pos,yaw=0,eyes='open',gaze=(0,0),brow='flat',mouth='flat',sweat=0,hl=None,hr=None,lean=(0,0),head=(0,0,0),legs=True,hole=0,elb=(0,0),root=None,walk=None,amp=34,holes=0,gun=None,coat=None):
    """hands: local (x,y,z), or ('w',(x,y,z)) in the world. root: extra 3x3 for falls, applied at the feet. walk: phase in turns"""
    s=SPEC[who];v=S.boil;R=rz(yaw) if root is None else root@rz(yaw);O=A(pos,float);B,Hd,c,pc,sk,hip,hr_=s['B'],s['H'],s['c'],s['pc'],s['sk'],s['hip'],s['hair'];n=who
    bobz=0 if walk is None else .05*abs(math.sin(2*math.pi*walk));O2=O+R@A([0,0,bobz]);TR=R@rx(lean[0])@ry(lean[1]);Hp=O2+R@A([0,0,hip]);T=lambda p:Hp+TR@(A(p,float)-A([0,0,hip]))
    if legs:
        for q in(-1,1):
            a=0 if walk is None else amp*math.sin(2*math.pi*walk+(0 if q<0 else math.pi));LR=R@rx(a);h0=O2+R@A([q*.15,0,hip])
            S.box((.22,.28,hip),h0+LR@A([0,0,-hip/2+.02]),pc,LR,name=n+'.leg');S.box((.24,.4,.12),h0+LR@A([0,-.06,-hip+.06]),(40,30,30),LR,name=n+'.foot')
        if s.get('skirt'):
            k=s['skirt'];SR=R@rx(lean[0]*.5+(0 if walk is None else 7*math.sin(4*math.pi*walk)));S.box((B[0]*1.08,B[1]*1.1,k),Hp+SR@A([0,0,.08-k/2]),c,SR,name=n+'.skirt',top=.88)
    S.box(B,T((0,0,hip+B[2]/2)),c,TR,front=ttex(who,B[0],B[2],v,holes),top=.92,name=n+'.body');zt=hip+B[2];S.box((.18,.18,.16),T((0,0,zt+.04)),sk,TR,name=n+'.neck')
    HR=TR@rz(head[0])@rx(head[1])@ry(head[2]);hc=T((0,0,zt+.1))+HR@A([0,-.02,Hd[2]/2]);h=lambda p:hc+HR@A(p,float);z=Hd[2]/2;w=Hd[0]/2;D=Hd[1]/2
    S.box(Hd,hc,sk,HR,front=ftex(who,eyes,*gaze,brow,mouth,sweat,v,hole),top=1.03,name=n+'.head')
    if who!='ras':
        for q in(-1,1):S.box((.06,.11,.14),h((q*(w+.03),.02,-.02)),sk,HR,name=n+'.ear')
    if who=='ras':
        S.box((.56,.48,.12),h((0,.02,z+.04)),hr_,HR,name=n+'.hair',top=.86)
        for q in(-1,1):S.box((.10,.40,.72),h((q*(w+.045),.05,-.06)),hr_,HR@ry(q*-3),name=n+'.hair');S.box((.17,.05,.14),h((q*.13,-.22,z-.05)),hr_,HR@ry(q*16),name=n+'.hair')
        S.box((.46,.08,.72),h((0,.25,-.06)),hr_,HR,name=n+'.hair');S.box((.36,.12,.34),h((0,-.19,-z-.13)),s['beard'],HR,top=1.35,name=n+'.beard')
    elif s.get('wig'):
        S.box((Hd[0]+.10,Hd[1]+.06,.16),h((0,.03,z+.03)),hr_,HR,name=n+'.hair',top=.8);S.box((Hd[0],.1,.6),h((0,D+.03,-.02)),hr_,HR,name=n+'.hair')
        for q in(-1,1):
            for k in range(4):S.box((.13,.34,.17),h((q*(w+.06),.02,z-.10-k*.17)),hr_,HR,name=n+'.hair')
    elif s.get('bald'):
        for q in(-1,1):S.box((.07,.28,.2),h((q*(w+.03),.09,.08)),hr_,HR,name=n+'.hair')
        S.box((Hd[0]+.04,.08,.26),h((0,D+.03,.04)),hr_,HR,name=n+'.hair')
    elif s.get('bob') or s.get('crown'):
        S.box((Hd[0]+.08,Hd[1]+.06,.14),h((0,.02,z+.03)),hr_,HR,name=n+'.hair',top=.88);S.box((Hd[0]+.04,.09,.5),h((0,D+.03,-.0)),hr_,HR,name=n+'.hair')
        for q in(-1,1):S.box((.09,.34,.46 if s.get('bob') else .24),h((q*(w+.05),.05,-.02 if s.get('bob') else .10)),hr_,HR@ry(q*-4),name=n+'.hair');S.box((Hd[0]*.5,.05,.12),h((q*Hd[0]*.23,-D-.02,z-.03)),hr_,HR@ry(q*18),name=n+'.hair')
        if s.get('maid'):
            for i in range(5):S.box((.13,.09,.15),h((-.22+.11*i,-D*.55,z+.12+.03*(2-abs(i-2)))),(252,250,244),HR@ry((i-2)*9),name=n+'.cap')
            S.box((Hd[0]+.12,.12,.07),h((0,-D*.5,z+.05)),(252,250,244),HR,name=n+'.cap')
        if s.get('veil'):
            S.box((Hd[0]+.14,Hd[1]+.12,.12),h((0,.03,z+.08)),(252,250,244),HR,name=n+'.cap',top=.9);S.box((Hd[0]+.16,.10,.62),h((0,D+.08,-.10)),(244,242,236),HR,name=n+'.cap',top=.85)
        if s.get('scarf'):
            S.box((Hd[0]+.16,Hd[1]+.12,.18),h((0,.03,z+.06)),(196,84,60),HR,name=n+'.cap',top=.84);[S.box((.09,.3,.4),h((q*(w+.08),.03,-.02)),(196,84,60),HR@ry(q*-5),name=n+'.cap') for q in(-1,1)]
        if s.get('crown'):
            S.box((.26,.24,.18),h((0,.02,z+.17)),hr_,HR,name=n+'.bun')
            for i,q in enumerate((-.16,-.08,0,.08,.16)):S.box((.07,.05,.12+.05*(2-abs(i-2))),h((q,-D*.6,z+.13)),(238,198,84),HR,top=.4,name=n+'.crown')
    else:
        S.box((Hd[0]+.05,Hd[1]+.04,.12),h((0,.02,z+.03)),hr_,HR,name=n+'.hair',top=.9);S.box((.30,.06,.09),h((-.07,-D-.015,z-.01)),hr_,HR@ry(-9),name=n+'.hair');S.box((Hd[0]+.02,.08,.34),h((0,D+.02,.08)),hr_,HR,name=n+'.hair')
    if s.get('peak'):
        S.box((Hd[0]+.10,Hd[1]+.08,.13),h((0,.02,z+.03)),(30,38,66),HR,name=n+'.cap');S.box((Hd[0]+.22,Hd[1]+.18,.10),h((0,.02,z+.14)),(250,248,240),HR,name=n+'.cap',top=.94);S.box((Hd[0]+.04,.18,.04),h((0,-D-.08,z-.03)),(24,24,34),HR@rx(14),name=n+'.cap');S.box((.12,.04,.10),h((0,-D-.05,z+.04)),(232,190,80),HR,name=n+'.cap')
    if s.get('tar'):S.box((Hd[0]+.12,Hd[1]+.10,.10),h((0,.02,z+.10)),(250,250,246),HR@rx(6),name=n+'.cap',top=.9);S.box((Hd[0]+.04,Hd[1]+.02,.08),h((0,.02,z+.03)),(48,66,110),HR,name=n+'.cap')
    wd={'ras':.17,'pur':.17,'jud':.18}.get(who,.14);l=.42;ret={'h':h,'HR':HR,'T':T,'TR':TR}
    for q,tg,k in((-1,hl,'L'),(1,hr,'R')):
        sh=T((q*(B[0]/2+wd*.42),0,zt-.1))
        if tg is None:
            sw=0 if walk is None else amp*.9*math.sin(2*math.pi*walk+(math.pi if q<0 else 0));ha=sh+TR@rx(sw)@A([q*.05,-.05 if walk is None else -.16,-l*1.86 if walk is None else -l*1.7])
        elif isinstance(tg[0],str):ha=A(tg[1],float)
        else:ha=O2+R@A(tg,float)
        e,ha=ik(sh,ha,l,l,R@A([q*(1+elb[0 if q<0 else 1]),.25,-.7]));u=(ha-e)/np.linalg.norm(ha-e)
        S.limb(sh,e,wd,c,name=n+'.arm'+k);S.limb(e,ha-u*.05,wd*.88,c,name=n+'.arm'+k);x=np.cross([0,1,.01],u);x/=np.linalg.norm(x);RR=np.stack([x,np.cross(u,x),u],1);S.box((wd*.86,wd*.86,.13),ha,sk,RR,name=n+'.hand'+k);ret[k]=(ha,RR)
        if gun==k:
            g=ha+u*.10;up=A([0,0,1.])-u*u[2];up/=np.linalg.norm(up)+1e-6;G=np.stack([np.cross(up,-u),-u,up],1);S.box((.06,.40,.09),g+u*.10+up*.06,(52,54,64),G,name='gun');S.box((.08,.12,.12),g+up*.05,(74,76,88),G,name='gun');S.box((.055,.09,.17),g-up*.06-u*.05,(110,70,46),G,name='gun');ret['muz']=g+u*.34+up*.06;ret['u']=u
    return ret
