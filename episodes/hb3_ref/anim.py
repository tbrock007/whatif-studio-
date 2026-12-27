"""Hotbox 3: you're the ref. 20 shots timed to the voice."""
from sets import *
from look import Shots,aim,render_blur
FPS=24; END=64.5; S_=Shots(); u_=lambda t,a,b: max(0.,min(1.,(t-a)/(b-a))); V3=lambda a,b,u: Vector(a).lerp(Vector(b),u); F=['FIELD','BOWL']
# loose turf kicked up at the toes, one stubborn painted blade at the line
CUR[0]=COL['PLAY']; rub=G.solid('rub',(.02,.02,.021),.8); r5=random.Random(8); PEL=[]
for k in range(110): o=sph(r5.uniform(.0016,.0042),rub if k%3 else GM,(0,0,-3),u=8,v=6); PEL.append((o,Vector((r5.choice((-.10,-.42))+r5.gauss(0,.03),1.22+r5.gauss(0,.05),0)),Vector((r5.gauss(0,.45),-abs(r5.gauss(.35,.4)),r5.uniform(.35,1.35)))))
def pellets(s):
    q=max(0,s-.55)*.5
    for o,p,v in PEL: z=v.z*q*1.6-4.9*q*q*2.2; o.location=(p.x+v.x*q*1.6,p.y+v.y*q*1.6,z) if s>.55 and z>-.01 else (0,0,-3)
hb=[]; HBY=1.195
for k in range(12): f=k/11; w_=.0026*(1-.75*f); x=.014-.036*f**1.4; z=.034*math.sin(f*1.9)/math.sin(1.9)*1.0; hb+=[(x,HBY-w_,z),(x+.0004,HBY+w_,z)]
HERO=G.meshobj('hero',hb,[(2*k,2*k+1,2*k+3,2*k+2) for k in range(11)],G.solid('herob',(.88,.88,.84),.5,bump=0),COL['PLAY'],None,True,1,.0003)
CUR[0]=sc.collection; HEAD=Vector((.60,-1.45,1.70))
def P_(s): play(s); pellets(s)
def tv(k):
    p=f'{H0}/replay/r{k:02d}.jpg'
    if not os.path.exists(p): return
    n=f'r{k:02d}.jpg'; SIMG.image=bpy.data.images.get(n) or bpy.data.images.load(p)
def whip(t,K,w=.16):
    """K: [(time, target, lens)] hold on each, snap between them"""
    i=max([k for k in range(len(K)) if K[k][0]<=t] or [0]); a=K[max(0,i-1)]; b=K[i]; q=ease(u_(t,b[0],b[0]+w)) if i else 1; return V3(a[1],b[1],q),lerp(a[2],b[2],q)
def shot(t):
    """returns collections, (pos,target,lens,fstop,focus), brim, roll"""
    h=lambda p,k=1.: S_.hand(p,t,k)
    if t<3.25: u=u_(t,0,3.25); P_(lerp(.02,.36,ease(u)*.5+u*.5)); b=BALL.location; T=V3((-.32,1.6,1.62),(-.18,1.4,1.72),u); return F+['PLAY'],(h((.62,-3.1+.75*u,1.70),5),T,lerp(24,29,u),2.8,(-.3,1.5,1.7)),1,.02*math.sin(t*2)
    if t<5.55: u=u_(t,3.25,5.55); office(t); return ['OFFICE'],(h(V3((.20,-1.75,-48.52),(.08,-1.35,-48.62),ease(u)),1),V3((-.03,.3,-48.98),(-.14,.3,-48.96),u),25,5.,(-.1,.2,-49.0)),0,0
    if t<9.25: u=u_(t,5.55,9.25); e=ease(u_(t,6.55,7.6)); office(t,1. if t>6.4 and (t*1.0)%1.5<1.0 else 0.); T=V3((-.44,.18,-48.985),(.36,.18,-49.16),e); return ['OFFICE'],(h(V3((-.24,-.92,-48.80),(.20,-.72,-48.74),e)+Vector((0,.10*u,0)),1.5),T,34,3.2,T),0,0
    if t<11.55: u=u_(t,9.25,11.55); P_(lerp(.36,.43,u)); a=math.radians(lerp(-118,-62,ease(u))); c=Vector((-.28,1.45,1.35)); return F+['PLAY'],(h(c+Vector((3.1*math.cos(a),3.1*math.sin(a),-.75))),c+Vector((0,0,.10)),25,3.5,c),0,-.05
    if t<12.5: u=u_(t,11.55,12.5); P_(lerp(.44,.47,u)); b=BALL.location; return F+['PLAY'],(h((.42-.14*u,.18,2.02)),(b.x,b.y,b.z-.02),42,3.5,(b.x,b.y-.08,b.z)),0,.06
    if t<13.7: u=u_(t,12.5,13.7); P_(lerp(.52,.60,ease(u_(t,12.5,13.2)))); return F+['PLAY'],(h((-.44+.10*u,-.25,.27)),(-.23,1.35,.14),36,4.,(-.2,1.25,.1)),0,-.04
    if t<16.0: u=u_(t,13.7,16.0); P_(lerp(.58,.64,u)); return F+['PLAY'],(h(V3((-.95,-1.35,.62),(-.62,-.72,.95),ease(u))),(-.24,1.4,1.25),24,3.2,(-.2,1.3,1.4)),0,.05
    if t<18.85: u=u_(t,16.0,18.85); P_(lerp(.62,.72,u)); a=math.radians(lerp(-155,-100,ease(u))); c=Vector((-.95,1.7,1.10)); return F+['PLAY'],(h(c+Vector((3.3*math.cos(a),3.3*math.sin(a),-.55))),c+Vector((.25,-.1,.12)),24,3.5,(-.25,1.4,1.3)),0,.03
    if t<23.12: P_(lerp(.40,.55,u_(t,18.85,23.1))); T,l=whip(t,[(18.85,(-.04,1.10,2.06),52),(20.50,(-.22,1.32,.10),50),(21.62,(-.30,1.45,1.18),20)],.24); return F+['PLAY'],(h(HEAD,4),T,l,3.2,T),1,0
    if t<29.0:
        s=lerp(.52,.70,u_(t,23.1,26.0)); s=lerp(s,.83,u_(t,26.0,29.0)); P_(s); lb=Vector(LB.tip('head').tolist()); b=BALL.location; ft=(-.12,1.28,.08); hn=(b.x,b.y,b.z)
        T,l=whip(t,[(23.12,hn,56),(23.98,ft,52),(24.68,hn,58),(25.36,tuple(lb+Vector((.02,0,-.10))),46),(26.66,ft,56),(27.75,(-.4,1.4,1.0),24)],.15)
        if 25.36<t<26.66: l+=26*ease(u_(t,25.75,26.4))
        k=3+9*u_(t,23.1,28.5); return F+['PLAY'],(h(HEAD+Vector((0,.35*u_(t,23.1,26.6),0)),k),T,l,2.8,T),1,.03*math.sin(t*11)*u_(t,23.1,26)
    if t<33.45: u=u_(t,31.4,33.45); P_(lerp(.92,1.16,u)); return F+['PLAY'],(h((.95+.2*u,-2.0-.3*u,1.35),6),(.0+.25*u,1.45,1.12),24,3.2,(0,1.4,1.2)),1,.07*(1-u)
    if t<35.9: u=u_(t,33.45,35.9); dave(t,ease(u_(t,33.4,33.75)),0.,(-4,8),math.pi); return F+['REF'],(h(V3((-4.55,6.45,.88),(-4.30,6.15,1.12),u)),(-3.95,8,1.50),27,2.8,(-4,8,1.4)),0,0
    if t<37.85:
        u=u_(t,35.9,37.85); tv(0)
        for o,z,p,q in CROWD:
            if q>.35 and o.location.y>60: o.location.z=z+.16*abs(math.sin(t*(6+3*q)+p))
        return F,(h(V3((-22,47,2.4),(-19,54.5,4.6),ease(u)),8),V3((-18,66,5.2),(-18,68,6.6),u),26,8,(-18,66,5)),0,.02*math.sin(t*9)
    if t<39.25: u=u_(t,37.85,39.25); dentist(t); return ['DENT'],(h(V3((.40,-3.7,1.45),(.12,-2.35,1.60),ease(u)),4),V3((-.10,0,1.98),(-.06,0,1.86),u),31,2.8,(0,-.1,1.6)),0,.02
    if t<44.2: u=u_(t,39.25,44.2); tv(int(11.99*u_(t,39.6,44.2))); return F,(h(V3((-9,34,3.2),(-16.5,52,17),ease(u)),6),V3((-16,100,24),(-18,104,31),ease(u)),lerp(27,42,ease(u)),11,(-18,104,31)),0,0
    if t<47.05: u=u_(t,44.2,47.05); P_(lerp(.50,.60,u)); r=LB.H[0]; f=Vector((.966,-.258,0)); c=Vector(r.tolist()); side=Vector((.258,.966,0)); q=ease(u_(t,45.2,46.0)); return F+['PLAY'],(h(c-f*lerp(1.25,.92,q)-side*lerp(.62,.05,q)+Vector((0,0,lerp(.30,.02,q))),7),V3((-.25,1.45,1.5),tuple(c+Vector((0,0,-.03))),q),lerp(26,30,q),4.5,V3((-.25,1.45,1.5),tuple(c),q)),1,0
    if t<53.58:
        u=u_(t,47.05,53.3); P_(lerp(.60,.63,u)); T=V3((-.055,1.23,.055),(-.006,HBY,.026),ease(u)); return F+['PLAY'],(h(V3((.30,.74,.20),(.035,.945,.060),ease(u)),.8),T,lerp(42,62,ease(u)),lerp(6,8,u),T),0,0
    if t<58.8: u=u_(t,53.58,58.8); return F+['MANY'],(h(V3((-8,-34,2.4),(-12,-52,17),ease(u)),4),V3((-10,-8,1.2),(-20,6,0),ease(u)),23,9,(-14,0,1)),0,0
    if t<61.0: u=u_(t,58.8,61.0); dave(t,0,.25,(-4,8),0.); [setattr(g,'rotation_euler',(-.10+.0*u,0,0)) for g in DAVE.eye]; return F+['REF'],(h((-4,6.72+.16*u,1.60)),(-4,8,1.60),44,2.4,(-4,7.88,1.64)),0,0
    u=u_(t,61.0,END); m=ease(u_(t,60.95,61.25)); sl=.75*ease(u_(t,62.9,63.6)); dave(t,m*(1-ease(u_(t,63.5,64.0))),sl,(-4,8),math.pi); return F+['REF'],(h(V3((-4.35,6.3,1.35),(-4.7,3.9,1.05),ease(u))),V3((-3.98,8,1.52),(-4,8,1.65),u),26,3.2,(-4,8,1.4)),0,0
def state(t):
    on,sh,br,ro=shot(t); 
    for k,c in COL.items(): c.hide_render=k not in on and not(k=='GRS' and 'FIELD' in on and 'MANY' not in on)
    BRM.hide_render=not br; CAM.data.clip_end=600; aim(CAM,sh,ro); sc.view_settings.exposure=.45 if 'OFFICE' in on else (.75 if 'DENT' in on else .5)
SKIP=lambda t: 29.05<t<31.42
sc.render.resolution_x,sc.render.resolution_y=1080,1920; sc.render.resolution_percentage=int(os.environ.get('PCT','100'))
def rend(t,p,blur=True):
    if blur: render_blur(state,t,FPS,[CAM],p,.5)
    else: state(t); sc.render.use_motion_blur=False; sc.render.filepath=p; bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    import time
    if sys.argv[1]=='replay':
        os.makedirs(H0+'/replay',exist_ok=True); sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=576,324,100
        for k in range(12):
            P_(lerp(.46,.62,k/11))
            for q,c in COL.items(): c.hide_render=q not in F+['PLAY','GRS']
            BRM.hide_render=True; BRD.location.z=300; u=k/11; aim(CAM,(V3((.75,.10,.42),(.34,.62,.15),ease(u)),V3((-.16,1.36,.62),(-.05,1.22,.07),ease(u)),30+6*u,5,(-.05,1.25,.1+.5*(1-u)))); sc.render.filepath=f'{H0}/replay/r{k:02d}.jpg'; bpy.ops.render.render(write_still=True)
        sys.exit()
    build_many() if sys.argv[1]!='prev' or any(53.5<float(x)<58.9 for x in sys.argv[2].split(',')) else 0; play(.3); tv(0)
    if sys.argv[1]=='prev':
        os.makedirs('/tmp/ref/pv',exist_ok=True)
        for x in sys.argv[2].split(','): t0=time.time(); rend(float(x),f'/tmp/ref/pv/{float(x):06.2f}.jpg'); print('P',x,round(time.time()-t0,1),flush=True)
    else:
        i,n=int(sys.argv[2]),int(sys.argv[3]); out=os.environ['OUT_DIR']; os.makedirs(out,exist_ok=True); ALL=[q for q in range(int(END*FPS)) if not SKIP(q/FPS)]; fr=os.environ.get('FRAMES','').strip()
        if fr: ok=[q for p in fr.split(',') for q in range(int(p.split('-')[0]),int(p.split('-')[-1])+1)]; ALL=[q for q in ALL if q in set(ok)]
        for q in ALL[i::n]: t0=time.time(); rend(q/FPS,f'{out}/f{q:05d}.jpg'); print(q,round(time.time()-t0,1),flush=True)
