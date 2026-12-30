"""outback.py : 1930s Australia. Emus with faces, wheat, red dirt, Lewis guns, a truck that cannot keep up"""
from sets import *
OSKY=(120,186,214);DUSK=(244,158,96);DIRT=(196,96,58);GOLD=(232,184,84);KH=(166,140,92)
def land(S,c=DIRT,sky=OSKY,y=20,hills=1,t=0,sun=None,clouds=1):
    bg(S,sky,y);S.box((60,40,.1),(0,14,-.05),c,ink=False,jit=0)
    for i in range(26):r=random.Random(i+3);S.box((.7+1.6*r.random(),.5,.02),(-7+14*r.random(),-1.5+13*r.random(),.012),dk_(c,.86+.22*(i%2)),rz(20*rnd(i)),lw=4)
    if hills:
        for i,(x,w,h) in enumerate(((-6,5,1.3),(-1.6,4.6,.9),(3.2,5.6,1.6),(7,4,1.0))):S.box((w,.4,h),(x,y-1.2-.2*i,h/2),dk_((190,110,90),1-.08*(i%2)),top=.55)
    if sun:S.box((1.9,.1,1.9),(sun[0],y-.4,sun[1]),(255,232,150),ry(45),flag=1);S.box((1.9,.1,1.9),(sun[0],y-.38,sun[1]),(255,232,150),ry(0),flag=1)
    if clouds:
        for i in range(4):
            x=((i*4.1+.3*t)%16)-8;z=5.6+1.2*(i%3)
            for a,b,w in((0,0,1.8),(.8,.24,1.1),(-.7,.2,1.0)):S.box((w,.1,.5),(x+a,y-1-.5*b,z+b),(250,246,234),flag=2)
def wheat(S,t,x0=-3,x1=3,y0=2,y1=5,step=.55,h=1.0,w=.34,gust=9,skip=None,c=GOLD):
    y=y0;j=0
    while y<=y1:
        n=int((x1-x0)/w)
        for i in range(n+1):
            x=x0+i*w+(w/2 if j%2 else 0)
            if skip and skip(x,y):continue
            R=ry(gust*sn(t*3+x*.9+y)+4*rnd(i*7+j));k=h*(.9+.12*rnd(i+j*31));S.box((.05,.04,k),A([x,y,0])+R@A([0,0,k/2]),dk_(c,.82),R,lw=4);S.box((.15,.07,.34),A([x,y,0])+R@A([0,0,k+.12]),dk_(c,1-.10*((i+j)%3)),R,top=.45,lw=5)
        y+=step;j+=1
def gum(S,p,s=1.):
    x,y,z=p;q=lambda a,b,c:(x+a*s,y+b*s,z+c*s);S.box((.26*s,.26*s,1.9*s),q(0,0,.95),(222,206,186),ry(4));S.limb(q(.05,0,1.5),q(.7,0,2.3),.15*s,(222,206,186));S.limb(q(0,0,1.7),q(-.55,0,2.5),.14*s,(222,206,186))
    for a,c,w in((.8,2.6,1.2),(-.7,2.8,1.3),(.1,3.1,1.5)):S.box((w*s,.7*s,.5*s),q(a,0,c),(104,140,92),ry(8*rnd(int(a*10))),top=.8)
def bush(S,p,s=1.,k=0):
    for i in range(6):S.box((.5*s,.3*s,.6*s),(p[0]+(i-2.5)*.28*s,p[1]+.1*rnd(i+k),p[2]+.25*s+.08*rnd(i+k+9)),dk_((112,146,84),1-.10*(i%3)),ry((i-2.5)*13),top=.5)
def eface(eyes,gx,gy,brow):
    def f(im,d):
        W,H=im.size
        for i,x in enumerate((.25,.75)):
            r=.205*W*(1.12 if eyes=='wide' else 1);cx,cy=x*W,.42*H
            if eyes=='closed':d.line([(cx-r,cy),(cx+r,cy)],fill=INK,width=20);continue
            d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(255,226,150),outline=INK,width=15);p=r*(.32 if eyes=='wide' else .46);px,py=cx+gx*r*.45,cy+gy*r*.45;d.ellipse([px-p,py-p,px+p,py+p],fill=INK);d.ellipse([px-p*.5,py-p*.6,px-p*.05,py-p*.15],fill=(255,255,255))
            if eyes=='half':d.pieslice([cx-r*1.05,cy-r*1.05,cx+r*1.05,cy+r*1.05],180,360,fill=(104,128,150),outline=INK,width=13);wob(d,(cx-r*1.1,cy),(cx+r*1.1,cy),17)
        b={'flat':(0,0),'angry':(-.05,.07),'up':(-.06,-.06),'sly':(-.05,.05)}[brow]
        for q in(0,1):
            a,e=(b[0],b[1]) if q==0 else ((b[1],b[0]) if brow!='sly' else (-.10,-.12));wob(d,((.06+.52*q)*W,(.17+a)*H),((.42+.52*q)*W,(.17+e)*H),24,(40,30,30),3)
    return f
def emu(S,p,yaw=0,s=1.,eyes='half',gaze=(0,0),brow='flat',beak=0,walk=None,neck=0,nyaw=0,tilt=0,duck=0,hat=None,medal=0,chew=0,lod=0,amp=38,root=None,c=(112,84,64),i=0,lift=0,bino=0):
    """origin at the feet, faces -y at yaw 0. neck: pitch forward in degrees, duck: 0..1 lowers the head"""
    R=(I3 if root is None else root)@rz(yaw);b=0 if walk is None else .07*abs(sn(2*math.pi*walk));P=A(p,float)+A([0,0,b*s+lift]);q=lambda v:P+R@(A(v,float)*s);sz=lambda *a:tuple(k*s for k in a);n='emu%d'%(i%3) if lod==0 else None;hz=.92
    for g in(-1,1):
        a=0 if walk is None else amp*sn(2*math.pi*walk+(0 if g<0 else math.pi));LR=R@rx(a);h0=q((g*.16,.02,hz));kn=h0+LR@(A([0,.16,-.44])*s);ft=kn+LR@rx(0 if walk is None else -18*max(0,sn(2*math.pi*walk+(0 if g<0 else math.pi)+.9)))@(A([0,-.16,-.45])*s)
        if lod:S.limb(h0,ft,.09*s,(78,70,72))
        else:S.limb(h0,kn,.12*s,(92,74,62),name=n+'.leg');S.limb(kn,ft,.085*s,(82,78,84),name=n+'.leg');[S.box(sz(.06,.24,.05),ft+R@rz(o)@(A([0,-.10,.0])*s),(64,60,66),R@rz(o),name=n+'.toe') for o in(-24,0,24)]
    BR=R@rx(0 if walk is None else 7)
    S.box(sz(.66,.95,.60),q((0,.12,hz+.24)),c,BR,top=.82,name=n and n+'.body')
    if not lod:
        for k in range(9):x=(-.30+.30*(k%3));y=(-.28,.12,.50)[k//3];S.box(sz(.26,.34,.10),q((x,y,hz+.53+.02*(k%2))),dk_(c,1.12-.14*(k%3)),BR@rx(-12)@ry(x*40),name=n+'.fluff')
        for g in(-1,1):
            for k in range(3):S.box(sz(.08,.30,.42),q((g*.345,-.16+.29*k,hz+.14)),dk_(c,.92+.10*(k%2)),BR@ry(g*7)@rx(10),name=n+'.fluff',top=1.1)
        for k in range(3):S.box(sz(.20,.12,.44),q(((k-1)*.18,.64,hz+.08)),dk_(c,.85),BR@rx(24)@ry((k-1)*-12),name=n+'.tail')
        for k in range(3):S.box(sz(.20,.10,.34),q(((k-1)*.20,-.38,hz+.12)),dk_(c,1.05-.1*(k%2)),BR@ry((k-1)*10),name=n+'.fluff')
    NR=R@rz(nyaw*.4)@rx(-8+neck+70*duck);nb=q((0,-.28,hz+.42));L=.72;S.box(sz(.24,.24,.34),nb+NR@(A([0,0,.10])*s),dk_(c,1.05),NR,name=n and n+'.neck',top=.75);S.box(sz(.155,.155,L),nb+NR@(A([0,0,L/2])*s),(122,150,176),NR,name=n and n+'.neck')
    HR=R@rz(nyaw)@rx(neck*.35+48*duck+(6*sn(chew*30) if chew else 0))@ry(tilt);hc=nb+NR@(A([0,0,L])*s)+HR@(A([0,-.04,.10])*s);h=lambda v:hc+HR@(A(v,float)*s);sk=(132,158,182)
    S.box(sz(.40,.34,.34),h((0,0,0)),sk,HR,front=img(('ef',eyes,round(gaze[0],1),round(gaze[1],1),brow),.40,.34,sk,eface(eyes,*gaze,brow),12,1000),top=1.02,name=n and n+'.head')
    o=beak*22+(9*abs(sn(chew*30)) if chew else 0);S.box(sz(.20,.30,.075),h((0,-.28,-.085)),(64,58,62),HR@rx(-3),top=.7,name=n and n+'.beak');S.box(sz(.17,.26,.055),h((0,-.255,-.145))+HR@(A([0,0,-.05*o/22])*s),(84,74,76),HR@rx(o),top=.8,name=n and n+'.beak')
    if not lod and not hat:
        for k in range(5):S.box(sz(.05,.05,.20),h(((k-2)*.075,.02,.23)),(44,34,32),HR@ry((k-2)*15),name=n+'.tuft')
    if hat=='tin':S.box(sz(.62,.56,.05),h((0,.0,.17)),(110,118,86),HR,name=n and n+'.hat');S.box(sz(.40,.38,.17),h((0,.0,.26)),(120,128,94),HR,top=.62,name=n and n+'.hat')
    if hat=='slouch':slouch(S,h,HR,s,n and n+'.hat',.20)
    if bino:
        for g in(-1,1):S.box(sz(.15,.26,.15),h((g*.10,-.28,.03)),(40,40,48),HR,top=1.1,name=n+'.bino')
    if medal:
        m=nb+NR@(A([0,-.24,.16])*s);S.box(sz(.14,.03,.20),m,(200,50,54),NR,name=n+'.medal');S.box(sz(.22,.04,.22),m+NR@(A([0,-.02,-.17])*s),(238,198,84),NR@ry(45),name=n+'.medal');S.box(sz(.11,.045,.11),m+NR@(A([0,-.03,-.17])*s),(255,232,150),NR,name=n+'.medal')
    if chew:
        for g in(-1,1):R2=HR@ry(90+g*14);S.box(sz(.04,.04,.42),h((g*.20,-.36,-.10)),(214,170,80),R2,lw=5);S.box(sz(.10,.05,.20),h((g*.46,-.36,-.10+.05*-1)),GOLD,R2,top=.5,lw=5)
    return dict(h=h,HR=HR,q=q)
def slouch(S,h,HR,s=1.,n=None,z=.30):
    sz=lambda *a:tuple(k*s for k in a);c=(150,120,78);S.box(sz(.80,.70,.05),h((.03,0,z)),c,HR,name=n);S.box(sz(.44,.40,.24),h((0,.0,z+.13)),c,HR,top=.82,name=n);S.box(sz(.46,.42,.07),h((0,0,z+.055)),(96,70,48),HR,name=n);S.box(sz(.05,.56,.26),h((-.30,0,z+.15)),dk_(c,1.08),HR@ry(8),name=n)
def straw(S,h,HR,s=1.,n=None,z=.30):
    c=(236,204,120);S.box((.86,.76,.05),h((0,0,z)),c,HR,name=n);S.box((.44,.42,.20),h((0,0,z+.11)),c,HR,top=.85,name=n);S.box((.46,.44,.06),h((0,0,z+.05)),(180,60,50),HR,name=n)
def tin(S,h,HR,n=None,z=.26):
    c=(120,128,94);S.box((.78,.70,.05),h((0,0,z)),dk_(c,.92),HR,name=n);S.box((.50,.46,.18),h((0,0,z+.10)),c,HR,top=.65,name=n)
SPEC.update({
 'maj':dict(sk=(236,186,156),B=(.66,.38,.84),H=(.48,.42,.58),c=KH,pc=(130,108,72),hip=.82,hair=(110,76,48),eye=.115,brow=((120,80,48),22),ey=.45,nose='wedge',tache=(170,112,60),army=1),
 'gun':dict(sk=(240,200,170),B=(.56,.34,.80),H=(.44,.40,.54),c=(150,136,96),pc=(124,110,76),hip=.84,hair=(80,56,40),eye=.125,brow=((70,48,34),16),ey=.46,nose='line',army=2),
 'gu2':dict(sk=(222,172,138),B=(.62,.36,.76),H=(.48,.42,.52),c=(150,136,96),pc=(124,110,76),hip=.76,hair=(200,150,80),eye=.12,brow=((160,110,56),20),ey=.46,nose='wedge',army=2),
 'far':dict(sk=(226,164,130),B=(.62,.38,.80),H=(.47,.42,.58),c=(224,96,76),pc=(66,96,140),hip=.82,hair=(150,110,70),eye=.12,brow=((130,90,56),20),ey=.45,nose='wedge',wrk=1,goat=(170,124,80)),
 'pol':dict(sk=(240,196,170),B=(.70,.42,.84),H=(.50,.44,.58),c=(52,60,84),pc=(44,50,70),hip=.80,hair=(196,196,196),eye=.105,brow=((180,180,180),22),ey=.42,nose='wedge',bald=1),
 'cam':dict(sk=(240,206,178),B=(.52,.32,.80),H=(.44,.40,.54),c=(110,70,80),pc=(70,64,72),hip=.86,hair=(60,44,38),eye=.125,brow=((56,40,34),14),ey=.44,nose='line',tache=(70,50,42))})
_tt=ttex
def ttex2(who,w,h,v,holes=0):
    if who not in('maj','gun','gu2','far','pol','cam'):return _tt(who,w,h,v,holes)
    s=SPEC[who]
    def mk():
        im=paint(w,h,s['c']);W,H=im.size;d=ImageDraw.Draw(im);G=(232,190,80)
        Q=lambda P,f,lw=8:(d.polygon([(x*W,y*H) for x,y in P],fill=f),d.line([(x*W,y*H) for x,y in P+[P[0]]],fill=INK,width=lw,joint='curve'));dot=lambda x,y,r=12,f=G:d.ellipse([x*W-r,y*H-r,x*W+r,y*H+r],fill=f,outline=INK,width=6)
        if s.get('army'):
            Q([(.36,0),(.64,0),(.5,.16)],dk_(s['c'],.8));wob(d,(.5*W,.16*H),(.5*W,H),7);[dot(.5,y,11) for y in(.28,.46,.64)]
            for x in(.12,.62):Q([(x,.30),(x+.26,.30),(x+.26,.50),(x,.50)],dk_(s['c'],.92),7);Q([(x,.30),(x+.26,.30),(x+.13,.38)],dk_(s['c'],.84),6)
            Q([(0,.78),(1,.78),(1,.89),(0,.89)],(110,72,44),7);Q([(.43,.76),(.57,.76),(.57,.91),(.43,.91)],G,7)
            if who=='maj':wob(d,(.10*W,.0),(.86*W,.78*H),22,(110,72,44));[Q([(.66+.09*i,.21),(.73+.09*i,.21),(.73+.09*i,.27),(.66+.09*i,.27)],f,4) for i,f in enumerate(((200,60,60),(80,130,190),(90,160,90)))]
        elif who=='far':
            Q([(.18,.42),(.82,.42),(.86,1),(.14,1)],(74,108,156));[wob(d,(x*W,0),(x2*W,.44*H),24,(74,108,156)) for x,x2 in((.2,.27),(.8,.73))];dot(.27,.46);dot(.73,.46);Q([(.36,.56),(.64,.56),(.64,.78),(.36,.78)],(60,90,134),7)
        elif who=='pol':
            Q([(.34,0),(.66,0),(.5,.40)],(250,246,236));Q([(.46,.03),(.54,.03),(.57,.30),(.5,.38),(.43,.30)],(180,50,54));Q([(.34,0),(.5,.42),(.36,.36),(.2,.05)],dk_(s['c'],1.25));Q([(.66,0),(.5,.42),(.64,.36),(.8,.05)],dk_(s['c'],1.25));wob(d,(.5*W,.42*H),(.5*W,H),7);dot(.5,.6);dot(.5,.8)
        else:
            Q([(.36,0),(.64,0),(.5,.3)],(250,246,236));[wob(d,(x*W,.02*H),(x*W,H),7,(70,40,50)) for x in(.18,.82)];wob(d,(.5*W,.3*H),(.5*W,H),7);[dot(.5,y,10) for y in(.45,.65,.85)]
        return im
    return tex(('HT',who,v,holes),mk)
import people as _P
_P.ttex=ttex2;_man=man
def bloke(S,who,pos,yaw=0,hat=None,**k):
    """man() plus the right hat"""
    r=_man(S,who,pos,yaw,**k);H=SPEC[who]['H'];z=H[2]/2+.07
    hat=hat if hat is not None else dict(maj='slouch',gun='slouch',gu2='slouch',far='straw',cam='cap').get(who,'')
    if hat=='slouch':slouch(S,r['h'],r['HR'],1.05,who+'.hat',z/1.05)
    elif hat=='straw':straw(S,r['h'],r['HR'],1,who+'.hat',z)
    elif hat=='tin':tin(S,r['h'],r['HR'],who+'.hat',z-.02)
    elif hat=='bush':
        slouch(S,r['h'],r['HR'],1.05,who+'.hat',z/1.05)
        for i in range(5):S.box((.22,.12,.46),r['h'](((i-2)*.17,-.1,z+.32)),dk_((112,146,84),1-.1*(i%2)),r['HR']@ry((i-2)*16),top=.4,name=who+'.leaf')
    elif hat=='cap':S.box((H[0]+.10,H[1]+.12,.12),r['h']((0,.02,z)),(120,100,84),r['HR'],name=who+'.hat',top=.85);S.box((.36,.18,.04),r['h']((0,-H[1]/2-.10,z-.05)),(100,82,70),r['HR'],name=who+'.hat')
    return r
def lewis(S,p,R=None,s=1.,fire=0,smoke=0,t=0,legs=1):
    """barrel points to -y at R=I"""
    R=I3 if R is None else R;p=A(p,float);q=lambda v:p+R@(A(v,float)*s);sz=lambda *a:tuple(k*s for k in a);M=(70,74,86)
    S.box(sz(.17,.95,.17),q((0,-.42,.0)),M,R,name='gunb');S.box(sz(.10,.22,.10),q((0,-.98,0)),dk_(M,.8),R);S.box(sz(.15,.42,.19),q((0,.24,-.01)),dk_(M,.9),R)
    for a in(0,45):S.box(sz(.40,.40,.10),q((0,.12,.15)),(54,56,66),R@rz(a))
    S.box(sz(.16,.16,.04),q((0,.12,.22)),(150,150,160),R);S.box(sz(.10,.50,.18),q((0,.66,-.06)),(140,88,54),R,top=.9);S.box(sz(.07,.10,.20),q((0,.34,-.18)),(140,88,54),R)
    if legs:[S.limb(q((0,-.62,-.05)),q((g*.26,-.70,-.52)),.05*s,dk_(M,.75)) for g in(-1,1)]
    if fire:flash(S,q((0,-1.22,0)),.42*s)
    for i in range(smoke):v=(t*.9+i/max(1,smoke))%1;S.box(sz(.16+.34*v,.05,.16+.34*v),q((.12*sn(i*2+t*3),.1-.1*i,.25+1.1*v)),(120-10*(i%3),116,124),ry(i*40+t*60),flag=2,lw=5)
def truck(S,p,t,yaw=0,b=0,c=(92,112,84)):
    """side on, nose to -x"""
    R=rz(yaw)@ry(b*5*sn(t*17));p=A(p,float)+A([0,0,b*.10*abs(sn(t*19))]);q=lambda v:p+R@A(v,float)
    S.box((1.0,.95,.50),q((-1.25,0,.86)),c,R);S.box((.12,.80,.42),q((-1.80,0,.84)),(150,154,150),R);S.box((.95,1.0,.95),q((-.42,0,1.05)),c,R,top=.95);S.box((.60,.06,.40),q((-.44,-.50,1.24)),(190,220,230),R);S.box((1.05,1.08,.08),q((-.42,0,1.56)),dk_(c,.85),R)
    S.box((2.0,1.05,.10),q((1.08,0,.72)),(150,104,68),R);[S.box((2.0,.06,.30),q((1.08,g*.50,.90)),(160,112,74),R) for g in(-1,1)];S.box((.06,1.0,.30),q((2.06,0,.90)),(160,112,74),R);S.box((.16,.18,.18),q((-1.80,-.32,.98)),(255,232,150),R,flag=1);S.box((3.6,.7,.14),q((.1,0,.55)),(60,52,50),R)
    for x in(-1.2,1.25):
        w=q((x,-.50,.38))
        for k in range(3):S.box((.70,.17,.40),w,(44,38,42),R@ry(k*60-t*520))
        S.box((.22,.22,.22),w,(214,178,110),R@ry(-t*520))
    return q,R
def moviecam(S,p,t,roll=1):
    x,y,z=p;[S.limb((x,y,z+1.25),(x+.45*cs(a),y+.45*sn(a),z),.06,(140,88,54)) for a in(1.2,3.3,5.2)];S.box((.34,.52,.40),(x,y,z+1.48),(50,48,58),name='mcam');S.box((.16,.20,.16),(x,y-.34,z+1.48),(90,90,104));S.box((.20,.04,.20),(x,y-.46,z+1.48),(150,200,220),ry(20),flag=1)
    for g in(-.18,.20):
        for k in(0,45):S.box((.09,.36,.36),(x,y+g,z+1.86),(50,48,58),rx(k+t*200*roll))
    S.box((.04,.05,.22),(x+.21,y+.05,z+1.48),(200,160,90),rx(t*500*roll))
def dust(S,p,t,n=8,s=1.,c=(226,150,108),dx=1.):
    for i in range(n):v=(t*1.5+i/n)%1;S.box(((.18+.55*v)*s,.05,(.18+.45*v)*s),(p[0]+dx*1.6*v*s+.2*rnd(i),p[1]-.1-.03*i,p[2]+(.12+.7*v*(.5+.5*abs(rnd(i+7))))*s),dk_(c,1-.07*(i%3)),ry(i*41+t*90),flag=2,lw=5)
def bullets(S,p,n,seed=3,box=(1.4,.8,.7)):
    for i in range(n):r=random.Random(seed+i);R=rz(r.random()*360)@ry(90 if i%4 else 20);S.box((.07,.07,.26),(p[0]+(r.random()-.5)*box[0]*(1-.5*r.random()),p[1]+(r.random()-.5)*box[1],p[2]+r.random()**1.5*box[2]),(222,176,80),R,lw=5);
def mob(S,t,n=40,y0=4,y1=11,x=5,walk=0,seed=1,pop=lambda i:1,skip=None,**k):
    """a crowd of simple emus, back rows bigger spread"""
    for i in range(n):
        r=random.Random(seed*101+i);y=lp(y0,y1,(i/n)**.8);w=x*(.35+.65*(y-2)/(y1-2)+.0);X=(r.random()*2-1)*w
        if skip and skip(X,y):continue
        a=pop(i)
        if a<.03:continue
        g=round(sn(t*2+i*1.7));emu(S,(X,y,-1.9*(1-a)),18*rnd(i+4),.92+.18*r.random(),eyes='half' if i%4 else 'open',lod=1,nyaw=20*rnd(i+9),walk=(t*1.6*walk+i*.37) if walk else None,tilt=7*sn(t*2+i),neck=-4+8*rnd(i),i=i,**k)
