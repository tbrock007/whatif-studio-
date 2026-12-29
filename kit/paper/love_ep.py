from cast import *;import json,sys,soundfile as sf
D=json.load(open('love.json'));L={l['id']:(l['start'],l['end']) for l in D['lines']};TOT=D['total']
vo,sr=sf.read('vo.wav');FPS=12
def lev(t):
    a=vo[max(0,int((t-.02)*sr)):int((t+.07)*sr)];return float(np.sqrt((a**2).mean())) if len(a) else 0
def talk(t,ids,rest):
    for i in ids:
        if L[i][0]-.02<=t<=L[i][1]:
            e=lev(t);return 'A3' if e>.13 else 'A2' if e>.07 else 'A1' if e>.025 else rest
    return rest
def ea(x):x=min(1,max(0,x));return x*x*(3-2*x)
def bk(x):x=min(1,max(0,x));return 1+2.7*(x-1)**3+1.7*(x-1)**2
def lp(a,b,x):return a+(b-a)*x
def rnd(k):return random.Random(k).uniform(-1,1)
sn=math.sin
def img(key,w,h,c,fn,lw=8):
    def mk():im=paint(w,h,c,lw=lw);fn(im,ImageDraw.Draw(im));return im
    return tex(('I',key),mk)
def room(S,wall,floor,stripe=None,wy=2.6):
    S.box((8,.1,6),(0,wy,3),wall,ink=False,jit=0);S.box((9,9,.05),(0,0,-.03),floor,ink=False,jit=0)
    if stripe:S.box((8,.06,1.0),(0,wy-.05,.5),stripe,jit=0);S.box((8,.09,.08),(0,wy-.06,1.03),tuple(int(v*.7) for v in stripe),jit=0)
def picture(S,x,z,w,h,c,wy=2.52,key=None,fn=None,r=0):
    S.box((w+.1,.06,h+.1),(x,wy,z),(92,62,44),ry(r));S.box((w,.07,h),(x,wy-.01,z),c,ry(r),front=img(key,w,h,c,fn) if fn else None)
def handset(S,ha,RR,c=(196,60,50)):
    pass
def phone_at(S,p,side,c=(44,46,56)):
    """phone held flat on the ear. p=person return"""
    h,HR=p['h'],p['HR'];x=side*.375;S.box((.045,.13,.4),h((x,-.1,-.05)),c,HR@rx(-14),name='phone.'+str(side))
# ---------- sets
def tiles(im,d):
    W,H=im.size;q=95
    for i in range(W//q+1):
        for j in range(H//q+1):
            if(i+j)%2:d.rectangle([i*q,j*q,(i+1)*q,(j+1)*q],fill=tuple(int(v+random.uniform(-6,6)) for v in(206,72,58)))
    for i in range(W//q+1):wob(d,(i*q,0),(i*q,H),5)
    for j in range(H//q+1):wob(d,(0,j*q),(W,j*q),5)
def diner(S,sign=True):
    room(S,(236,178,84),(206,196,180));S.box((6,.06,.75),(0,2.53,1.28),(240,232,214),front=img('tile',6,.75,(243,236,220),tiles),jit=0)
    if sign:
        S.box((2.0,.1,.56),(0,2.3,3.55),(70,44,36),ry(2),front=img('sign',2.0,.56,(44,58,66),lambda im,d:txt(im,"WHO'S COOKED?",.5,.5,165,(255,226,120)),14))
        for x in(-.75,.75):S.limb((x,2.35,3.8),(x,2.35,6),.03,(40,36,36))
    S.box((2.9,.34,.07),(0,2.35,2.62),(150,96,60))
    for x,c,h in((-1.15,(94,140,120),.3),(-.82,(196,80,60),.2),(.84,(222,206,170),.32),(1.15,(86,118,150),.22)):S.box((.26,.24,h),(x,2.32,2.66+h/2),c,rz(x*9),top=.9)
def counter(S,y=.62):
    def fr(im,d):
        for i in range(18):wob(d,(i*150,0),(i*150,im.height),7)
    S.box((5,.62,1.05),(0,y,.525),(190,58,50),front=img('cf',5,1.05,(190,58,50),fr),jit=0,name='counter');S.box((5.1,.78,.08),(0,y-.02,1.09),(238,230,212),jit=.004,name='counter.top')
    for x,c in((-.95,(232,184,60)),(-.8,(200,52,44))):S.box((.1,.1,.2),(x,y,1.23),c,top=.8);S.box((.05,.05,.06),(x,y,1.36),(240,230,210))
def bell(S,x=.62,y=.45,sq=0):
    S.box((.2,.2,.03),(x,y,1.145),(90,60,46));S.box((.17,.17,.09-sq*.04),(x,y,1.2-sq*.02),(238,198,84),top=.55);S.box((.04,.04,.05),(x,y,1.27-sq*.05),(238,198,84))
def desk(S,who):
    c=(176,120,76) if who=='kevin' else (110,62,48);w=1.7 if who=='kevin' else 2.0;S.box((w,.7,.08),(0,-.62,.98),c,name='desk');S.box((w-.1,.06,.9),(0,-.9,.49),c,name='desk')
    for x in(-w/2+.08,w/2-.08):S.box((.08,.6,.94),(x,-.62,.47),c)
def kevset(S):
    room(S,(150,190,186),(170,160,150),(120,158,156))
    def cal(im,d):
        W,H=im.size;d.rectangle([0,0,W,H*.24],fill=(200,64,54))
        for i in range(5):
            for j in range(4):d.rectangle([W*(.1+i*.17),H*(.33+j*.16),W*(.21+i*.17),H*(.43+j*.16)],outline=INK,width=5)
        txt(im,'MONDAY',.5,.12,46,(250,246,236))
    picture(S,-1.0,2.5,.6,.7,(250,246,232),key='cal',fn=cal,r=-3)
    picture(S,.95,2.6,.62,.5,(150,200,226),key='cat',fn=lambda im,d:(d.polygon([(90,190),(90,90),(130,130),(180,130),(220,90),(220,190)],fill=(230,160,80),outline=INK),d.ellipse([120,140,136,156],fill=INK),d.ellipse([172,140,188,156],fill=INK),txt(im,'HANG IN THERE',.5,.86,30)),r=4)
    S.box((.5,.4,1.1),(1.25,2.1,.55),(130,134,140));S.box((.3,.02,.04),(1.25,1.89,.8),(60,60,66));S.box((.3,.02,.04),(1.25,1.89,.45),(60,60,66))
    for k,(a,b) in enumerate(((-.12,.5),(.1,.6),(0,.72))):S.limb((1.25,2.1,1.2),(1.25+a,2.1,1.1+b),.08,(80,150,96))
    S.box((.24,.24,.22),(1.25,2.1,1.2),(196,104,66))
    desk(S,'kevin')
    S.box((.62,.42,.03),(-.36,-.62,1.035),(60,64,72),name='laptop');S.box((.62,.03,.4),(-.36,-.86,1.24),(60,64,72),rx(12),name='laptop',back=None)
    S.box((.14,.14,.17),(.58,-.72,1.105),(244,240,228),name='mug',top=1.05);S.box((.03,.05,.1),(.67,-.72,1.1),(244,240,228))
    S.box((.62,.12,1.0),(0,.42,1.2),(60,66,84));S.box((.1,.1,.6),(0,.36,.5),(60,60,66))
def garset(S):
    room(S,(116,70,62),(120,90,72),(84,52,48))
    picture(S,-.95,2.65,.7,.55,(246,238,214),key='dip',fn=lambda im,d:(txt(im,'BEST BOSS',.5,.35,58),txt(im,'(self awarded)',.5,.68,30)),r=2)
    picture(S,1.0,2.6,.6,.7,(96,140,170),key='fish',fn=lambda im,d:(d.polygon([(60,180),(130,130),(210,170),(250,130),(250,220),(210,185),(130,225)],fill=(236,150,90),outline=INK),d.ellipse([90,165,104,179],fill=INK)),r=-3)
    for x in(-1.45,1.55):S.box((.35,.35,2.2),(x,2.2,1.1),(96,58,44))
    desk(S,'gary');S.box((.9,.16,1.5),(0,.5,1.35),(70,42,40));S.box((.1,.1,.6),(0,.4,.4),(50,40,40))
    S.box((.56,.07,.15),(-.42,-.9,1.1),(214,176,84),rx(12),front=img('np',.56,.15,(214,176,84),lambda im,d:txt(im,'GARY   BOSS',.5,.5,46)),name='plate')
    S.box((.12,.12,.2),(.62,-.7,1.12),(60,70,110),name='cup');S.limb((.62,-.7,1.2),(.66,-.72,1.38),.03,(240,200,70))
def petal(S,p,k,c):S.box((.07,.05,.012),p,c,rz(k*57)@rx(40*sn(k)),flag=0)
FC=[(236,84,92),(250,196,80),(240,140,180),(250,246,236)]
def flowers(S,p,R=I3,name='flowers'):
    p=A(p,float);S.box((.2,.16,.34),p,(236,226,196),R,top=1.5,name=name)
    for i in range(7):
        q=p+R@A([rnd(i)*.14,rnd(i+20)*.08,.26+.07*rnd(i+40)]);S.box((.13,.1,.13),q,FC[i%4],R@ry(rnd(i)*40),jit=.02,name=name);S.box((.05,.12,.05),q,(250,214,90),R@ry(rnd(i)*40),ink=False)
def arch(S,y=1.6):
    room(S,(168,206,214),(150,186,130),wy=4.2)
    for x,z in((-1.6,3.4),(1.3,3.9),(.3,4.5)):
        for dx,dz,w in((0,0,.7),(-.3,-.08,.5),(.32,-.06,.5)):S.box((w,.05,.3),(x+dx,4.05-abs(dx)*.2,z+dz),(250,248,244),jit=.03)
    for x in(-1.05,1.05):S.box((.14,.14,2.6),(x,y,1.3),(248,244,236),jit=.004)
    S.box((2.3,.16,.14),(0,y,2.62),(248,244,236),jit=.004)
    for i in range(26):
        u=i/25;x,z=(-1.05,.5+u*3*2.1) if u<.33 else (-1.05+(u-.33)/.34*2.1,2.66) if u<.67 else (1.05,2.6-(u-.67)/.33*2.1)
        S.box((.19,.13,.19),(x+rnd(i)*.05,y-.1,z+rnd(i+9)*.05),FC[i%4],ry(rnd(i)*45),jit=.02);S.box((.07,.15,.07),(x+rnd(i)*.05,y-.1,z+rnd(i+9)*.05),(250,214,90),ry(rnd(i)*45),ink=False)
    for x in(-1.2,1.2):S.box((1.1,9,.02),(x*1.35,0,.0),(136,174,118),ink=False)
    S.box((.95,6,.015),(0,-1.3,.01),(236,96,96),ink=False,jit=0)
GU=[((240,200,166),(60,44,40)),((150,100,70),(30,26,28)),((222,176,132),(176,120,60)),((236,190,160),(150,146,146)),((120,80,58),(28,24,26)),((232,180,150),(150,70,40))]
def guests(S,turn=0,gasp=0,y=-1.6):
    for i,x in enumerate((-1.02,-.52,.52,1.02)):
        sk,h=GU[i];c=[(196,120,140),(90,130,170),(230,180,90),(110,150,110)][i];R=rz(180+turn*(-1 if x<0 else 1)*0);zz=.92+rnd(i)*.05
        S.box((.46,.3,.5),(x,y,zz-.2),c,name=f'g{i}');S.box((.36,.32,.42),(x,y,zz+.3),sk,rz(turn*(-28 if x<0 else 28)));S.box((.4,.36,.14),(x,y,zz+.53),h,rz(turn*(-28 if x<0 else 28)));S.box((.4,.1,.36),(x,y-.17,zz+.36),h,rz(turn*(-28 if x<0 else 28)))
        S.box((.62,.08,.7),(x,y-.32,.4),(248,244,236))
def confetti(S,t,t0,n=90,W=1.5,y0=-.8,y1=1.2):
    for i in range(n):
        d=t-t0-abs(rnd(i+500))*.8
        if d<0:continue
        z=3.6-d*(.95+.4*abs(rnd(i)));
        if z<.03:z=.02
        S.box((.075,.055,.008),(rnd(i+100)*W+.12*sn(d*3+i),lp(y0,y1,.5+.5*rnd(i+200)),z),FC[i%4] if i%5 else (110,180,210),rz(i*40+d*160)@rx(d*260*rnd(i+300)),ink=False,jit=0,flag=2)
def flames(S,t,x0,x1,y,z,n=9,h=.55,s=0):
    for i in range(n):
        x=lp(x0,x1,(i+.5)/n);k=int(t*8);hh=h*(.7+.3*rnd(i*31+k+s));w=(x1-x0)/n*.95
        for m,c in((1,(226,74,40)),(.68,(246,144,48)),(.38,(252,214,90))):
            W_,H_=w*(.55+.45*m),hh*m;lean=.09*rnd(i*7+k+s);yy=y-.012*(1-m)*3
            t_=tex(('p',.3,c,True,8 if m==1 else 0,0),lambda:paint(.3,.5,c,m==1,8))
            S.quad([(x-W_,yy,z),(x+W_,yy,z),(x+lean+.012,yy,z+H_),(x+lean-.012,yy,z+H_)],t_,1)
# ---------- shots
B=lambda t:int(t*3)%2
def blink(t,k=0):return ((t+k)%2.7)<.13
def s_hook(t,u,S):
    diner(S);counter(S);bell(S)
    m=talk(t,['n1'],'flat');k=ea((u-.1)/.35)
    p=person(S,'cook',(0,1.28,.3),0,eyes='closed' if blink(t,1) else 'half',brow='angry' if u<1.3 else 'up',mouth=m,hl=(-.34,-.44,.92),hr=(.42,-lp(.1,.5,k),lp(1.1,1.42,k)),lean=(lp(0,7,k),0),head=(0,0,3*sn(u*2)-3))
    ha,_=p['R'];S.limb(ha+A([0,0,-.02]),ha+A([.02,-.1,.4]),.035,(70,50,44));S.box((.22,.03,.28),ha+A([.02,-.125,.52]),(150,154,160),rx(-12)@ry(4),name='spat')
    return cam((.05,lp(-3.6,-2.9,ea(u/2.5)),2.15),(.02,.8,2.0),lp(44,40,ea(u/2.5)),1080,1920)
def kev_desk(S,t,u,**k):
    kevset(S);a=dict(o='work',legs=False);a.update(k);hh=.235+.375-.375
    p=person(S,'kevin',(0,.02,.02),0,hr=(.36,-.12,1.83),hl=k.pop('hl',(-.3,-.62,1.13)),elb=(0,.4),**{q:v for q,v in a.items() if q!='hl'});return p
def phone_r(S,p,c=(44,46,56)):
    ha,_=p['R'];h,HR=p['h'],p['HR'];S.box((.05,.13,.42),h((.34,-.06,-.06)),c,HR@rx(-10),name='phone')
def s_call(t,u,S):
    m=talk(t,['k1','k2'],'smile');sw=t>L['k2'][0]-.05
    p=kev_desk(S,t,u,eyes='happy' if sw else 'closed' if blink(t) else 'open',gaze=(-.4,.2),brow='up' if sw else 'flat',mouth=m,head=(4*sn(u*1.6),0,-9 if sw else -4),lean=(0,-3 if sw else 0));phone_r(S,p)
    if sw:
        for i in range(4):
            d=t-L['k2'][0]-i*.18
            if d>0:heart(S,(-.45-.13*i+.05*sn(d*5+i),-.5,2.1+d*.55+i*.1),.09+.02*(i%2))
    return cam((.1,-4.6,1.95),(.02,0,lp(1.72,1.78,ea(u/4))),lp(36,31,ea(u/4.4)),1080,1920)
def heart(S,p,s,c=(236,84,110)):
    p=A(p,float)
    for a in(-1,1):S.box((s,.03,s*1.55),p+A([a*s*.42,0,0]),c,ry(-a*40),jit=.004,flag=2)
def s_fuck(t,u,S):
    c=ea((u-.05)/.3);kevset(S)
    p=person(S,'kevin',(0,.02,.02),0,legs=False,eyes='wide',brow='worried',mouth='A2' if L['k3'][0]<=t<=L['k3'][1] and lev(t)>.03 else 'wob',sweat=int(min(3,u*4)),hr=(.36,-.12,1.83),hl=(-.3,-.62,1.13),elb=(0,.4),crump=.035*c,gaze=(0,0));phone_r(S,p)
    j=.012*c;return cam((.05+j*rnd(int(t*12)),lp(-3.6,-2.55,bk(u/.28)),1.95+j*rnd(int(t*12)+7)),(.02,0,1.85),lp(34,30,c),1080,1920,roll=-5*c)
def gar(S,t,u,**k):
    garset(S);a=dict(legs=False);a.update(k);p=person(S,'gary',(0,-.02,.02),0,hr=(.44,-.14,1.86),hl=(-.36,-.66,1.13),elb=(0,.4),**a)
    h,HR=p['h'],p['HR'];S.box((.05,.13,.42),h((.375,-.06,-.06)),(196,60,50),HR@rx(-10),name='phone');return p
def s_sil(t,u,S):
    bl=any(abs(u-x)<.07 for x in(.5,.72,1.9));p=gar(S,t,u,eyes='closed' if bl else 'wide' if u>1.3 else 'open',mouth='flat',brow='up' if u>1.3 else 'flat',gaze=(0 if u<1.3 else .3*(-1)**int(u*2.2),0))
    return cam((0,lp(-5.2,-4.3,ea(u/3)),2.0),(0,0,1.78),36,1080,1920)
def s_too(t,u,S):
    p=gar(S,t,u,eyes='open',mouth=talk(t,['g1'],'wob'),brow='worried',sweat=2,gaze=(.7*(1 if u<.7 else -1),0),head=(0,0,5));return cam((-.1,-3.3,1.98),(0,0,1.92),lp(34,31,ea(u/1.3)),1080,1920,roll=3)
def s_no(t,u,S):
    no=t>L['n6'][0]-.06;v=t-L['n6'][0]
    sh=22*sn(v*17)*math.exp(-v*2.2) if no else 0
    p=kev_desk(S,t,u,eyes='wide' if no else 'open',gaze=(0,0) if no else (.7*(-1)**int(u*2.4),.1),brow='worried',mouth='wob' if not no else 'frown',sweat=3,head=(sh,0,0));phone_r(S,p)
    return cam((.1,lp(-4.5,-3.0,bk(v/.2)) if no else -4.5,1.95),(.02,0,1.8),32,1080,1920)
def s_flow(t,u,S):
    room(S,(116,70,62),(120,90,72),(84,52,48))
    picture(S,.1,2.75,.7,.55,(246,238,214),key='dip',fn=lambda im,d:0,r=2);S.box((.35,.35,2.2),(1.5,2.2,1.1),(96,58,44))
    k=bk((u-.15)/.3);sh=.012*sn(u*50)
    p=person(S,'kevin',(lp(-1.7,-.66,ea(u/.35)),0,0),62,eyes='closed' if u>.5 else 'wide',brow='worried',mouth='grin',sweat=3,hl=(-.1,-lp(.4,.62,k),1.32),hr=(.1,-lp(.4,.62,k),1.32),bob=.03*abs(sn(u*14)) if u<.4 else 0,lean=(6,0))
    flowers(S,(p['L'][0]+p['R'][0])/2+A([.1+sh,.02,.12]),rz(62))
    g=person(S,'gary',(.74,.05,0),-52,eyes='wide',brow='up',mouth='o' if u>.35 else 'flat',gaze=(-.5,.2),lean=(-7*ea((u-.3)/.2),0),sweat=1)
    for i in range(10):
        d=u-.4-.05*i
        if d>0:petal(S,(-.05+rnd(i)*.4+d*rnd(i+5)*.5,-.35+rnd(i+3)*.2,max(.02,1.8+.5*d-1.6*d*d)),i+d*6,FC[i%4])
    return cam((-.05,-4.6,1.8),(-.02,0,1.42),lp(40,37,ea(u/2)),1080,1920)
def s_din(t,u,S):
    room(S,(96,34,48),(70,40,44),(70,24,38))
    for x in(-1.1,1.1):S.box((.5,.05,2.6),(x,2.45,2.5),(150,40,56),jit=.02);S.box((.12,.1,.3),(x*.55,2.45,2.35),(250,220,130))
    yes=t>L['n8'][0]+.75;n=11*sn((u-.75)*20) if yes else 0
    for w,x,y in(('kevin',-.72,58),('gary',.76,-58)):
        ga=w=='gary';person(S,w,(x,.1,0),y,sit=True,eyes='wide' if ga else 'open',brow='up' if ga else 'worried',mouth=('grin' if yes else 'wob') if ga else 'smile',sweat=2,head=(0,n if ga else 0,0),hl=(-.17,-.42,1.12),hr=(.17,-.42,1.12));S.box((.5,.5,.1),(x*1.05,.1,.57),(90,56,44));S.box((.5,.08,1.0),(x*1.42,.24,1.1),(90,56,44),rz(y))
    S.box((.72,.72,.05),(0,-.12,.93),(250,246,238),name='table');S.box((.7,.7,.34),(0,-.12,.74),(246,240,230),top=1.04);S.box((.12,.12,.6),(0,-.12,.3),(80,50,44))
    S.box((.07,.07,.26),(0,-.1,1.09),(250,244,226));f=.02*rnd(int(t*8));S.quad([(-.05,-.14,1.23),(.05,-.14,1.23),(.01+f,-.14,1.42),(f-.01,-.14,1.42)],tex(('p',.3,(250,180,60),False,0,0),lambda:paint(.3,.5,(250,180,60),False)),1)
    for x in(-.22,.22):S.box((.09,.09,.02),(x,-.36,.97),(210,230,240));S.box((.02,.02,.1),(x,-.36,1.02),(210,230,240));S.box((.09,.09,.12),(x,-.36,1.12),(170,40,60),top=1.2)
    return cam((0,-4.7,1.95),(0,0,1.45),lp(42,37,ea(u/2)),1080,1920)
def s_top(t,u,S):
    room(S,(226,214,190),(176,170,164))
    S.box((2.1,.08,.5),(0,2.45,3.15),(60,90,110),front=img('ct',2.1,.5,(60,90,110),lambda im,d:txt(im,'COUNTERTOPS',.5,.5,170,(250,244,226)),12))
    for i,(x,c) in enumerate(((-1.05,(190,186,182)),(-.35,(70,74,80)),(.35,(230,206,170)),(1.05,(150,96,84)))):
        def sp(im,d,c=c):
            for _ in range(160):
                a,b=random.uniform(0,im.width),random.uniform(0,im.height);r=random.uniform(2,8);q=random.uniform(.6,1.3);d.ellipse([a-r,b-r,a+r,b+r],fill=tuple(int(min(255,v*q)) for v in c))
        S.box((.6,.07,.8),(x,2.4,2.2),c,front=img('sl%d'%i,.6,.8,c,sp))
    def gr(im,d):
        for _ in range(500):
            a,b=random.uniform(0,im.width),random.uniform(0,im.height);r=random.uniform(2,9);d.ellipse([a-r,b-r,a+r,b+r],fill=random.choice([(250,248,244),(130,126,124),(214,190,160)]))
    nod=ea((u-1.1)/.3);R=8*sn(u*9)*(1-nod)
    person(S,'kevin',(-.5,.42,0),16,o='home',eyes='half' if u<1.2 else 'open',gaze=(.5,.5) if u<1.2 else (.8,0),brow='worried',mouth='wob',sweat=1,hr=(.16,-.52,1.13),head=(-10,8*(1-nod),0))
    person(S,'gary',(.52,.42,0),-16,o='home',eyes='half' if u<1.2 else 'open',gaze=(-.5,.5) if u<1.2 else (-.8,0),brow='up',mouth='wob',sweat=1,hl=(-.16,-.52,1.13),head=(10,8*(1-nod),0))
    S.box((2.5,.62,.09),(0,-.32,1.0),(200,196,192),topt=img('gt',2.5,.62,(200,196,192),gr),front=img('gf',2.5,.09,(200,196,192),gr),name='slab');S.box((2.3,.5,.95),(0,-.3,.48),(246,242,232),name='base')
    S.box((.34,.02,.22),(.78,-.64,.8),(250,214,90),ry(-5),front=img('pr',.34,.22,(250,214,90),lambda im,d:(txt(im,'$4,200',.5,.36,46),txt(im,'NO RETURNS',.5,.74,24,(190,50,44)))))
    return cam((0,-4.7,2.0),(0,.3,lp(1.62,1.68,ea(u/2))),lp(44,38,ea(u/2.4)),1080,1920)
def altar(S,t,u,k={},g={},c={},turn=0,gst=True):
    arch(S);a=dict(o='tux',eyes='open',hr=(.12,-.5,1.22),hl=(-.12,-.5,1.22));kk={**a,**k};gg={**a,**g}
    p=person(S,'kevin',(-.62,.35,0),66,**kk);q=person(S,'gary',(.66,.35,0),-66,**gg)
    S.box((.7,.5,.16),(0,1.25,.08),(236,226,206));r=person(S,'cook',(0,1.25,.16),0,**{**dict(o='robe',eyes='half',brow='flat',hl=(-.17,-.42,1.24),hr=(.17,-.42,1.24)),**c})
    m=(r['L'][0]+r['R'][0])/2+A([0,-.1,.03]);S.box((.36,.05,.26),m,(120,40,46),rx(-28),name='book')
    if gst:guests(S,turn)
    return p,q,r
def s_alt(t,u,S):
    cr=t>L['n11'][0]+.2;q=ea((t-L['n11'][0])/1.6)
    altar(S,t,u,dict(eyes='closed' if blink(t) else 'wide' if cr else 'open',brow='worried',mouth='wob',sweat=int(3*q),gaze=(.4,0),crump=.025*q),dict(mouth='wob',brow='worried',sweat=1,eyes='closed' if blink(t,.9) else 'open',gaze=(-.4,0)),dict(mouth='flat'))
    k=ea((t-L['n11'][0]+.1)/1.7);return cam((lp(0,.62,k),lp(-6.6,-3.0,k),lp(2.3,2.05,k)),(lp(0,-.42,k),lp(.6,.3,k),lp(1.55,1.86,k)),lp(38,32,k),1080,1920)
def s_acc(t,u,S):
    m=talk(t,['k4'],'wob');d=t>L['k4'][0]+.75
    altar(S,t,u,dict(eyes='closed' if d and u<2.1 else 'wide',brow='worried',mouth=m,sweat=3,gaze=(.5,0),head=(0,-6 if d else 0,4*sn(u*7) if d else 0)),dict(mouth='flat',eyes='open',gaze=(-.4,0)),gst=False)
    return cam((.95,-2.35,2.0),(-.5,.3,1.88),lp(33,30,ea(u/2.3)),1080,1920)
def s_pau(t,u,S):
    altar(S,t,u,dict(eyes='wide',brow='worried',mouth='wob',sweat=3,gaze=(.5,0)),dict(mouth='flat',eyes='closed' if .5<u<.64 or .8<u<.92 else 'wide',brow='flat',gaze=(-.5,0)),dict(eyes='open',gaze=(.6 if u>.6 else -.6,0),brow='up',mouth='o'),turn=ea((u-.15)/.2))
    petal(S,(.05+.1*sn(u*4),-.6,2.3-u*.7),u*4,FC[2]);return cam((0,-6.3,2.25),(0,.6,1.55),37,1080,1920)
def s_god(t,u,S):
    m=talk(t,['g2','g3'],'grin');v=ea(u/.4);me=t>L['g3'][0]-.05
    altar(S,t,u,dict(eyes='open',mouth='o',brow='up',gaze=(.4,0)),dict(eyes='happy' if me else 'closed',brow='worried' if not me else 'up',mouth=m,sweat=2,lean=(-8*v if not me else 4,0),head=(0,-12*v if not me else 6,0),hl=(-.12,-.5,1.22) if not me else (-.26,-.5,1.45),hr=(.12,-.5,1.22) if not me else (.26,-.5,1.45),bob=.03*abs(sn(u*9)) if me else 0),gst=False)
    return cam((-.95,-2.5,2.0),(.52,.3,1.88),lp(36,33,ea(u/2.3)),1080,1920)
def s_mar(t,u,S):
    altar(S,t,u,dict(eyes='half',mouth='flat',gaze=(-.9,0),head=(-34,0,0)),dict(eyes='half',mouth='flat',gaze=(.9,0),head=(34,0,0)),dict(eyes='closed' if u>.4 else 'half',brow='up',mouth='flat',head=(0,0,8)));confetti(S,t,L['n12'][0]-.1)
    return cam((0,lp(-6.2,-5.6,ea(u/2)),2.25),(0,.6,1.58),36,1080,1920)
def s_dep(t,u,S):
    room(S,(150,190,186),(120,78,54));S.box((4,4,.1),(0,0,.9),(150,98,64),topt=img('wood',4,4,(150,98,64),lambda im,d:[wob(d,(0,y),(im.width,y),6,(110,70,46),4) for y in range(0,im.height,260)],0),jit=0)
    def bill(im,d):
        txt(im,'WEDDING BILL',.5,.1,120)
        for i,(a,b) in enumerate((('VENUE','$6,000'),('FLOWERS','$900'),('COUNTERTOP','$4,200'))):
            y=.25+i*.11;f=ImageFont.truetype(FONT,68);W,H=im.size;d.text((W*.1,H*y),a,font=f,fill=INK,anchor='lm');d.text((W*.9,H*y),b,font=f,fill=INK,anchor='rm');wob(d,(W*.1,H*(y+.05)),(W*.9,H*(y+.05)),5,(150,140,130))
        txt(im,'DEPOSIT PAID',.5,.6,84)
    S.box((1.35,1.75,.012),(0,0,.96),(250,246,232),rz(-4),topt=img('bill',1.35,1.75,(250,246,232),bill,12))
    ts=L['n13'][0]+1.0;v=(t-ts)/.12
    if v>=0:
        z=.975;S.box((1.2,.34,.012),(0,-.42,z),(250,246,232),rz(9),topt=img('st',1.2,.34,(250,240,226),lambda im,d:(d.rectangle([14,14,im.width-14,im.height-14],outline=(200,40,40),width=14),txt(im,'NON-REFUNDABLE',.5,.5,96,(200,40,40))),0),ink=False)
    if v<4:
        z=lp(2.4,1.12,ea(v+1)) if v<0 else lp(1.12,3.4,ea((v-.6)/3));S.box((1.2,.36,.2),(0,-.42,z),(130,60,48),rz(9));S.box((.18,.18,.3),(0,-.42,z+.24),(90,50,44))
        S.limb((0,-.42,z+.36),(.5,-1.7,z+.8),.2,(138,98,66));S.box((.22,.24,.2),(0,-.42,z+.34),SK['gary'],rz(20))
    j=.03*math.exp(-max(0,t-ts)*9) if t>ts else 0;return cam((j*rnd(int(t*12)),-1.5,4.1),(0,-.06,.95),lp(34,32,ea(u/2.3)),1080,1920)
def s_who(t,u,S):
    diner(S);counter(S);tb=L['n14'][1]+.18;h=ea((t-tb+.22)/.16);hit=t>tb;bell(S,.3,.5,1 if hit and t<tb+.12 else 0)
    zh=lp(1.62,1.05,h) if not hit else 1.05+.35*ea((t-tb-.05)/.3)
    person(S,'cook',(0,1.28,.3),0,mouth=talk(t,['n14'],'flat'),eyes='half',brow='angry' if hit else 'up',gaze=(.7*sn(u*4),0) if not hit else (0,0),hl=(-.36,-.42,.95),hr=(.31,-.74,zh),lean=(5,0),head=(8*sn(u*2.4),0,0))
    person(S,'kevin',(-.82,-.35,0),150,o='tux',hl=None);person(S,'gary',(.84,-.35,0),-150,o='tux')
    return cam((0,-5.0,2.25),(0,.7,1.78),lp(40,37,ea(u/2)),1080,1920)
def s_both(t,u,S):
    room(S,(214,130,62),(90,60,50),wy=1.6);S.box((6,.06,.5),(0,1.5,2.9),(120,124,130),jit=0);dr=1-bk(u/.3);z=.25+1.6*max(0,dr);b=.02*sn(u*26)
    flames(S,t,-1.35,1.35,.62,.95,8,1.15,5)
    for w,x,y in(('kevin',-.42,10),('gary',.44,-10)):person(S,w,(x,.12,z-.35+b*(1 if w=='kevin' else -1)),y,o='tux',legs=False,eyes='wide' if u<.7 else 'half',mouth='o' if u<.5 else 'flat',brow='worried' if u<.7 else 'flat',burn=u>.45,gaze=(0,0) if u<1.1 else (.8 if w=='kevin' else -.8,0),hl=(-.3,-.42,1.42),hr=(.3,-.42,1.42))
    zb=z+.62
    for i in range(12):x=-1.02+i*.186;S.box((.022,.022,.52),(x,-.44,zb+.12),(120,124,130),name='wire')
    for zz in(0,.13,.26,.39):S.box((2.12,.022,.022),(0,-.45,zb-.12+zz),(120,124,130))
    S.box((2.2,.06,.06),(0,-.44,zb+.4),(90,94,100));S.limb((0,-.46,zb+.38),(0,-1.5,zb+.18),.07,(60,60,66))
    S.box((2.9,.1,1.0),(0,-.62,.42),(150,154,160),name='vat');S.box((2.9,.9,.03),(0,-.1,.72),(236,176,60),ink=False)
    flames(S,t,-1.35,1.35,-.7,.86,9,.42,0)
    sh=.03*math.exp(-u*6);return cam((sh*rnd(int(t*12)),-4.9,2.0),(0,0,1.62),lp(40,36,ea(u/1.6)),1080,1920)
def s_end(t,u,S):
    diner(S);counter(S);bell(S);q=t>L['n16'][0]+.72;k=ea((t-L['n16'][0]-.7)/.25);end=t>L['n16'][1]
    p=person(S,'cook',(0,1.28,.3),0,eyes='closed' if blink(t,.4) else 'half' if not end else 'open',brow='up' if q else 'angry',mouth=talk(t,['n16'],'flat'),hl=(-.34,-.44,.92),hr=(.34,-lp(.44,.6,k),lp(.92,1.36,k)),lean=(lp(3,9,k),0),head=(0,0,lp(0,-6,k)))
    if k>.02:
        ha,_=p['R'];S.limb(ha+A([-.02,-.05,.02]),ha+A([-.03,-.2,.03]),.05,SK['cook'])
    return cam((.02,lp(-3.4,-2.7,ea(u/2.6)),2.15),(.0,.8,2.0),40,1080,1920)
g=lambda i,o=-.12:L[i][0]+o
SHOTS=[(0,s_hook),(g('n2'),s_call),(g('k3',-.2),s_fuck),(g('n3',-.18),s_sil),(g('g1',-.3),s_too),(g('n5'),s_no),(g('n7',-.06),s_flow),(g('n8',-.04),s_din),(g('n9',-.05),s_top),(g('n10',-.2),s_alt),(g('k4',-.1),s_acc),(L['k4'][1]+.08,s_pau),(g('g2',-.08),s_god),(g('n12',-.14),s_mar),(g('n13',-.1),s_dep),(g('n14',-.18),s_who),(g('n15',-.12),s_both),(g('n16',-.2),s_end)]
LT={'s_din':dict(col=(.74,.6,.5),amb=(.36,.3,.32)),'s_dep':dict(light=(-2.2,-2,6),at=(0,0,.9))}
def frame(i,ss=2,W=1080,H=1920,insp=False):
    t=i/FPS;k=max(j for j,(a,_) in enumerate(SHOTS) if a<=t+1e-6);a,f=SHOTS[k];S=Scene(boil=(i//4)%2);c=f(t,t-a,S)
    if insp:return S,f.__name__,t
    if (W,H)!=(1080,1920):c[12]*=H/1920
    kw=dict(col=(1.0,.93,.82),amb=(.47,.45,.445),fill=.12);kw.update(LT.get(f.__name__,{}));return render(S,c,W=W,H=H,ss=ss,**kw)
N=int(TOT*FPS)
if __name__=='__main__' and sys.argv[1]=='sheet':
    fr=[]
    for k,(a,f) in enumerate(SHOTS):
        b=SHOTS[k+1][0] if k+1<len(SHOTS) else TOT
        i=int(lp(a,b,float(sys.argv[2]))*FPS)+(1 if float(sys.argv[2])<.2 else 0);fr.append(cv2.resize(frame(i,1,540,960),(360,640),interpolation=cv2.INTER_AREA))
    for p in range(2):Image.fromarray(np.vstack([np.hstack(fr[p*9+r*5:p*9+r*5+5]+[np.zeros((640,360,3),'uint8')]*(5-len(fr[p*9+r*5:min(p*9+9,p*9+r*5+5)]))) if r==0 else np.hstack(fr[p*9+5:p*9+9]+[np.zeros((640,360,3),'uint8')]) for r in range(2)])).save(f'sh{p}.jpg',quality=88)