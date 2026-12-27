"""The Boys 01. Poses change on twos (12 per second), cameras are locked off; slow pushes are added in the edit."""
from sets import *
import wave,numpy as np,time
from sched import ST,EN,END,SPK
FPS=12
def env(i):
    w=wave.open(f'{H0}/voice/tight/{i}.wav'); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768; r=w.getframerate(); n=r//FPS; q=np.array([np.sqrt((a[k:k+n]**2).mean()) for k in range(0,len(a),n)]); return q/max(1e-4,np.percentile(q,92))
EV={i:env(i) for i in ST if SPK[i]!='n'}
def mouth(who,t):
    for i,e in EV.items():
        if SPK[i]==who and ST[i]<=t<EN[i]: k=int((t-ST[i])*FPS); v=float(e[min(k,len(e)-1)]); return S(v*1.05) if v>.16 else 0.
    return 0.
h=lambda k,a=0: math.sin(k*12.9898+a*78.233)*43758.5453%1
def blink(who,t): s={'kyle':1,'tyler':2,'marcus':3,'ben':4}[who]; p=t/(2.1+.5*s)+s*.37; f=(p%1)*(2.1+.5*s); return 1. if f<.10 else 0.
def idle(k,t,look=(0,0,0),e=(0,0),lid=None,br=(0,0),smile=0.,amp=1.,nob=False):
    c=C[k]; q=int(t*1.6+len(k)); w=(h(q,len(k))-.5)*.07*amp; o=mouth(k,t); c.tor.scale=(1+.006*math.sin(t*2.6),1+.010*math.sin(t*2.6),1); c.look(look[0]+w,look[1]+(-.10*o if not nob else 0),look[2]+w*.6); c.eyes(e[0],e[1],lid,0 if nob else blink(k,t)); c.brows(br[0]+.5*o,br[1]); c.talk(o,smile,1+.15*(h(int(t*FPS),3)-.5)*(o>.1))
def props(ph=(),cn=(),ht=()):
    for k,e in PH.items(): vis(e,k in ph)
    for k,e in CAN.items(): vis(e,k in cn)
    for k,e in HAT.items(): vis(e,k in ht)
def only(*ks):
    for k,c in C.items(): c.show(k in ks)
    bare(False,'tyler' in ks); [setattr(o,'hide_render',True) for o in SUDS]
def put(k,x,y,z,yaw=0): C[k].root.location=(x,y,z); C[k].root.rotation_euler=(0,0,yaw); C[k].sit()
def drink(k,u):
    a=ease(u); C[k].limb('arm','l',(lerp(-.45,-1.05,a),.1,lerp(0,-.45,a)),(lerp(-1.10,-1.55,a),0,-.34),(lerp(0,.75,a),0,0))
def confetti(t0,t):
    for o,x,y,p,v in CONF:
        q=t-t0; z=2.6+.5*math.sin(p)-v*1.15*q; o.hide_render=q<0; o.location=(x+.06*math.sin(q*3+p),y,max(.03+.001*p,z)); o.rotation_euler=(q*4+p,q*3,p) if z>.03 else (0,0,p)
W1=lambda i,n: ST[i]+n
CUTS=dict(poll=(ST['01']+1.55,ST['01']+3.62))
def state(t):
    """-> collections, camera (pos,target,lens), world light"""
    s_=lambda i: ST[i]-.10
    for o,*_ in CONF: o.hide_render=True
    if t<s_('01'):
        only('kyle','tyler','marcus','ben'); props(ph=('kyle','tyler','marcus','ben'))
        for k,x in(('kyle',-.78),('tyler',-.28),('marcus',.25),('ben',.80)): put(k,x,.20,SEAT); C[k].phone_hold('r'); C[k].rest('l'); up=t>1.75+.13*['kyle','tyler','marcus','ben'].index(k); idle(k,t,(-.12 if not up else 0,.20 if not up else 0,0),(-.5 if not up else 0,-1 if not up else 0),None if up else .62)
        return ['GUYS','LIVING','DAY'],((.01,-4.7,1.25),(.01,.4,1.00),30)
    if t<s_('02k'):
        a,b=CUTS['poll']
        if a<=t<b: u=ease((t-a-.15)/.45); BAR[0].scale=(max(.01,u),1,1); BAR[0].location.x=-.39*(1-u); SEEN.hide_render=t<a+1.2; return ['PHONE'],((0,-3.2,-19.97),(0,0,-19.97),41)
        only('kyle'); props(ph=('kyle',)); put('kyle',0,.20,SEAT); K_.rest('l'); K_.phone_hold('r')
        if t<a: idle('kyle',t,(-.10,.10,0),(-.6,-.8),.15,(.5,0),0)
        else: idle('kyle',t,(0,0,0),(0,0),.0,(-.2,0)); 
        return ['GUYS','LIVING','DAY'],((.05,-2.55,1.22),(.02,.3,1.02),34)
    if t<s_('03'):
        only('kyle'); props(ph=('kyle',)); put('kyle',0,.20,SEAT); g=mouth('kyle',t); K_.phone_hold('r'); K_.limb('arm','l',(-.9-.35*g,.25,.15),(-1.3,0,-.2)); idle('kyle',t,(0,-.03,.05*math.sin(t*9)),(0,0),.0,(.3,-.15)); return ['GUYS','LIVING','DAY'],((.02,-1.62,1.20),(.0,.3,1.10),38)
    if t<s_('04'):
        only('marcus'); props(ph=('marcus',)); put('marcus',0,.02,.42); MA.rest('l'); MA.phone_hold('r'); lk=t<ST['03']+1.75; idle('marcus',t,(-.10 if lk else 0,.16 if lk else 0,0),(-.5 if lk else 0,-1 if lk else 0),.60 if lk else .42,(0 if lk else .3,0)); 
        if ST['03']+.95<t<ST['03']+1.25: MA.limb('arm','r',(-1.05,.05,-.35),(-1.75,0,-.25))
        return ['GUYS','BATH'],(((-.42,-2.75,1.15),(.05,.1,.92),31) if lk else ((0,-1.55,1.02),(0,0,1.04),38))
    if t<s_('07'):
        only('ben'); props(ph=('ben',)); put('ben',-.40,.50,.50); BE.phone_hold('r'); BE.rest('l'); JS.hide_render=False
        for k,z in enumerate(ZZ.children): q=(t*.55+k*.33)%1; z.location=(.02+.10*k+.04*math.sin(t*2+k),0,.05+.42*q); z.scale=[max(.01,math.sin(q*math.pi))]*3
        z_=.012*math.sin(t*2.0); JS.scale=(1,1,1+z_*3)
        if t<s_('05b'): idle('ben',t,(0,0,0),(0,0),.25,(.2,-.1)); cm=((.15,-2.55,1.75),(.02,.4,.88),30)
        elif t<s_('06'): idle('ben',t,(.10,.06,-.10),(0,0),.05,(.5,-.2)); cm=((-.36,-1.10,1.18),(-.36,.5,1.12),36)
        else: k_=t>ST['06']+.75; idle('ben',t,(.55 if not k_ else 0,.10 if not k_ else 0,0),(.9 if not k_ else 0,-.3 if not k_ else 0),.15,(.1,-.2)); cm=((.15,-2.55,1.75),(.02,.4,.88),30)
        return ['GUYS','BED'],cm
    if t<s_('10'):
        only('tyler'); props(ph=('tyler',)); JS.hide_render=True; put('tyler',-.02,.52,.50); up=mouth('tyler',t); TY.phone_hold('r',.35 if ST['08t']<=t<EN['08t'] else 0); TY.rest('l'); 
        if t<s_('09'): idle('tyler',t,(.05*math.sin(t*7)*(up>0),0,.06*math.sin(t*5)*(up>0)),(0,0),.30 if up else .42,(.6 if up else 0,0),0); cm=((.04,-.95,1.24),(0,.5,1.22),33)
        else: d=ease((t-ST['09']-.55)/.35); idle('tyler',t,(0,.30*d,.12*d),(0,0),lerp(.5,1.,d),(0,0),nob=d>0); TY.tor.rotation_euler=(-.10-.30*d,0,0); cm=((.15,-2.55,1.75),(.02,.4,.95),30)
        return ['GUYS','BED0'],cm
    # ---- new year's eve
    N=['GUYS','LIVING','NYE']
    def trio(ben=True):
        only(*(('kyle','marcus','ben') if ben else ('kyle','marcus'))); put('kyle',-.78,.20,SEAT); put('marcus',.02,.20,SEAT); put('ben',.84,.20,SEAT); K_.rest('r'); K_.rest('l'); MA.rest('r'); MA.rest('l'); BE.rest('l'); BE.rest('r')
        for k,f in enumerate(FW): q=(t*.7+k*.37)%1; f.scale=[.25+.95*ease(q*1.6)]*3; f.hide_render=False; [setattr(c_,'hide_render',t<ST['17'] or q>.75) for c_ in f.children]
    if t<s_('11'):
        trio(); props(cn=('kyle','marcus'),ht=('kyle','marcus')); r=t>ST['10']+2.35; idle('kyle',t,(0,-.03 if r else 0,0),(0,0),.02,(.6 if r else .3,.15),0); idle('marcus',t,(0,0,0),(0,0)); idle('ben',t,(0,.12,0),(0,-.6),.45,(0,0)); K_.limb('arm','r',(-.9 if r else -.35,.1 if not r else -.7,0),(-1.2 if r else -.85,0,.3)); return N,((0,-4.55,1.32),(0,.4,1.06),30)
    if t<s_('13'):
        trio(); d=ST['11']+1.55; props(cn=('kyle','marcus'),ht=('kyle','marcus'),ph=('marcus',) if t>s_('12m') else ())
        if t<s_('12m'): u=min((t-ST['11']-.55)/.35,1) if t<d+.6 else 1-(t-d-.6)/.3; drink('marcus',u); idle('marcus',t,(0,-.22*ease(u),0),(0,0),.55); idle('kyle',t,(.55,.05,0),(.8,-.2),.02,(-.2,0)); cm=((.02,-1.95,1.15),(.02,.3,1.02),34)
        else: MA.phone_hold('r'); idle('marcus',t,(-.18,.03,0),(-.6,0),.45,(.3,0)); idle('kyle',t,(.60,0,0),(.8,0),.0,(-.4,-.1)); cm=((-.30,-1.95,1.18),(-.33,.3,1.02),30)
        return N,cm
    if t<s_('15'):
        trio(); props(cn=('kyle','marcus'),ht=('kyle','marcus'),ph=('ben',)); BE.phone_hold('r'); s14=t>s_('14b'); idle('ben',t,(-.05,.14 if not s14 else 0,.06 if s14 else 0),(-.5 if not s14 else 0,-1 if not s14 else 0),.45 if not s14 else .15,(.1,-.35)); idle('marcus',t,(.5,0,0),(.7,0)); idle('kyle',t,(.3,0,0),(.8,0),.05,(-.2,-.2)); return N,((.84,-1.70,1.14),(.80,.3,1.05),36)
    if t<s_('16t'):
        trio(False); props(cn=('kyle','marcus'),ht=('kyle','marcus')); idle('kyle',t,(-.75 if t<ST['15']+1.2 else 0,0,0),(-.8 if t<ST['15']+1.2 else 0,0),.05,(-.1,-.15)); idle('marcus',t,(0,.10,0),(0,-.5),.62); return N,((0,-4.55,1.32),(0,.4,1.06),30)
    if t<s_('17'):
        only('tyler'); TY.show(True); bare(True); props(ph=('tyler',)); TY.root.location=(.02,.05,.46); TY.root.rotation_euler=(0,0,0); TY.stand(); TY.phone_hold('r',1.); TY.limb('arm','l',(-2.5+.2*math.sin(t*13),0,.35),(-1.55,0,-.7)); idle('tyler',t,(0,0,.05*math.sin(t*6)),(0,0),.25,(.7,0))
        for o,x,y,p in DROP: q=(p+t*1.7)%1; o.location=(.26+x-.18*q,.14+y,1.80-1.3*q)
        return ['GUYS','SHOWER'],((-.05,-2.10,1.46),(.03,0,1.36),34)
    z=EN['17']-.35
    trio(False); props(cn=('kyle','marcus'),ht=('kyle','marcus'))
    if t<s_('18'):
        confetti(z,t); a=t>z; q=t-z; idle('kyle',t,(0,-.08*a,0),(0,.4*a),0.,(.8*a,.1)); idle('marcus',t,(0,0,0),(0,0),.5); 
        if a: K_.limb('arm','r',(-2.95+.12*math.sin(t*12)*(q<1),.0,-.35),(-.08,0,0)); K_.limb('arm','l',(-2.95-.12*math.sin(t*12)*(q<1),0,.35),(-.08,0,0))
        return N,((0,-4.55,1.32),(0,.4,1.06),30)
    if t<s_('19m'):
        confetti(z,t); q=t-ST['18']; k=int(q/.62); P=[((-1.45,-.15,-.55),(-.55,0,0)),((-.2,-.55,0),(-1.6,0,.5)),((-.9,.2,.3),(-2.2,0,.9)),((-.35,-.1,0),(-.85,0,.3))]
        a,b=P[k%4]; K_.limb('arm','r',a,b); a,b=P[(k+2)%4]; MA.limb('arm','r',(a[0]*.9,a[1],a[2]),b); idle('kyle',t,([.35,-.1,.5,0][k%4],.02,0),([.8,-.6,.8,0][k%4],-.2),.05,(-.2,-.2)); idle('marcus',t,([-.3,.2,0,-.2][k%4],.05,0),([-.6,.6,0,-.7][k%4],-.4),.45); return N,((-.38,-2.65,1.20),(-.38,.3,1.00),30)
    if t<s_('20'): confetti(z,t); idle('marcus',t,(.12,.08,0),(.4,-.4),.40,(.4,-.25)); idle('kyle',t,(.4,0,0),(.6,0),0.,(.5,-.2)); return N,((.05,-1.60,1.13),(.02,.3,1.06),38)
    if t<s_('21k'):
        confetti(z,t); u=ease((t-ST['20']-1.0)/1.2); idle('kyle',t,(lerp(.45,-.05,u),lerp(0,-.05,u),.04*u),(lerp(.7,0,u),.3*u),lerp(.05,.22,u),(.5*u,-.15)); K_.mline.scale=(1+.35*u,1,1); K_.mouth.rotation_euler=(0,0,0); SMILE(u); idle('marcus',t,(.1,.1,0),(.3,-.5),.55); return N,((-.62,-1.55,1.20),(-.74,.3,1.12),38)
    SMILE(0); e=t>EN['21k']+.12; confetti(z,t); props(cn=('kyle','marcus'),ht=('kyle','marcus'),ph=('kyle',)); K_.phone_hold('r',.4)
    if not e: idle('kyle',t,(.35,0,0),(.5,0),0.,(.8,.1)); idle('marcus',t,(0,.02,0),(0,0),.45); return N,((-.38,-2.30,1.20),(-.38,.3,1.02),30)
    q=t-EN['21k']-.12; idle('marcus',t,(0,0,0),(0,0),lerp(.42,1.,ease((q-.45)/.35)),(0,.1),nob=True); idle('kyle',t,(.4,0,0),(.8,0),0.,(.8,.1)); return N,((.05,-1.45,1.12),(.02,.3,1.06),40)
SM=[]; T.CUR[0]=COL['GUYS']
def _mk():
    V=[];F=[]                                                  # Kyle's little smile, only used once
    for i in range(13):
        x=-.042+.084*i/12; z=.016*(x/.042)**2
        for a in range(8): q=a*math.pi/4; V.append((x,-.004+.0055*math.cos(q),z-.006+.0065*math.sin(q)))
    F=[(i*8+a,i*8+(a+1)%8,(i+1)*8+(a+1)%8,(i+1)*8+a) for i in range(12) for a in range(8)]; return mesh(V,F,mat(BLK,.5),K_.mouth)
SMO=_mk()
def SMILE(u): SMO.hide_render=u<.5; K_.mline.hide_render=K_.mline.hide_render or u>=.5
def pose(t):
    SMO.hide_render=True; on_,cm=state(t)
    if t<ST['20']-.1 or t>=ST['21k']-.1: SMO.hide_render=True
    if 'BED0' in on_:
        on_=['GUYS','BED']; ZZ_=True
    else: ZZ_=False
    for k,c in COL.items(): c.hide_render=k not in on_
    for z in ZZ.children: z.hide_render=ZZ_
    for o in JESS: o.hide_render=ZZ_
    BG.inputs[1].default_value=.38 if 'DAY' in on_ else (.13 if 'NYE' in on_ else .28)
    CAM.location=cm[0]; CAM.rotation_euler=(Vector(cm[1])-Vector(cm[0])).to_track_quat('-Z','Y').to_euler(); cam.lens=cm[2]
JESS=[JS]+[o for o in COL['BED'].objects if o.type=='MESH' and o.data.materials and abs(o.location.x-.40)<.12 and o.location.z>.60 and o.location.y<.60]
sc.render.resolution_x,sc.render.resolution_y=1080,1920; sc.render.resolution_percentage=int(os.environ.get('PCT','100'))
def rend(t,p): pose(t); sc.render.filepath=p; bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    if sys.argv[1]=='prev':
        os.makedirs('/tmp/pv',exist_ok=True)
        for x in sys.argv[2].split(','): t0=time.time(); rend(float(x),f'/tmp/pv/{float(x):06.2f}.jpg'); print('P',x,round(time.time()-t0,1),flush=True)
    else:
        i,n=int(sys.argv[2]),int(sys.argv[3]); out=os.environ['OUT_DIR']; os.makedirs(out,exist_ok=True); ALL=list(range(int(END*FPS))); fr=os.environ.get('FRAMES','').strip()
        if fr: ok={q for p in fr.split(',') for q in range(int(p.split('-')[0]),int(p.split('-')[-1])+1)}; ALL=[q for q in ALL if q in ok]
        for q in ALL[i::n]: t0=time.time(); rend((q+.5)/FPS,f'{out}/f{q:05d}.jpg'); print(q,round(time.time()-t0,1),flush=True)
