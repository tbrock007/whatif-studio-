"""gag.py outdir frames [scale] : the poker chip backflip, 12 drawings a second"""
import sys; from rig import *
from scipy.interpolate import PchipInterpolator as PI
FPS=12; YW=-math.pi/2; LN=-.50                                         # he walks screen left along y=LN
T_CHIP,T_FLIP,T_CUT,END=1.75,2.17,3.67,5.75
AG=Guy('F',('#4A4759','#2C293A','#25223F')); BD=Guy('G',('#5B3A86','#3C2560','#3E3A6B'))
wrap_wall()
CX=.12; CHIP=disc((0,0,0),.085,.030,mat('#F6B93B')); CH2=disc((0,0,.0),.055,.034,mat('#D93B36'))
L=.93; SP=1.42; PER=1.04; D=SP*PER/4                                   # half a step
def leg(u,kn=1.05,L=L,d=D):
    u%=1.
    if u<.5: o=d*(1-4*u); th=-math.asin(o/L); k=.10*math.sin(u*2*math.pi); return th-k*.5,k,-(th+k*.5)+(-.16*(1-sstep(u,0,.07)))+.42*sstep(u,.40,.5)
    v=(u-.5)*2; o=-d+2*d*float(sstep(v,0,1)); th=-math.asin(o/L); k=kn*math.sin(math.pi*v)**1.2*(1-v*.35); return th-k*.55,k,.30*(1-v)-.16*v
def walk(t):
    u=(t-T_CHIP)/PER; a,b,c=leg(u); d,e,f=leg(u+.5); s_=math.cos(2*math.pi*u)
    return dict(pos=(CX+D+.17-SP*(t-T_CHIP),LN,0),yaw=YW,thL=(a,0,0),shL=b,ftL=c,thR=(d,0,0),shR=e,ftR=f,pelvis=(.02,0,.10*s_),chest=(.03,0,-.20*s_),head=(.02,0,.10*s_),hL=(.47,.20*s_-.07,.91),hR=(.47,-.20*s_-.07,.91),tag=(.35*math.sin(2*math.pi*u*2+.6),0,.2))
def sneak(t):
    p=.52; u=(t-T_CHIP)/p; d_=SP*p/4; a,b,c=leg(u+.2,1.5,.86,d_); d,e,f=leg(u+.7,1.5,.86,d_); q=float(sstep(t,.9,1.8))
    return dict(pos=(CX+D+.17+1.05-SP*(t-T_CHIP),LN-.62,0),yaw=YW,thL=(a-.55,0,0),shL=b+.95,ftL=c+.05,thR=(d-.55,0,0),shR=e+.95,ftR=f+.05,pelvis=(.18,0,0),chest=(.22,0,0),head=(-.28,0,.10*math.sin(9*t)),hL=(.36,-.24+.18*q,1.74+.14*q),hR=(.33,-.44,1.30),pL=(1,.3,.0),tag=(0,0,0))
def key(t,K): 
    ts=[k[0] for k in K]; V=np.array([np.ravel(k[1]) for k in K],float); return PI(ts,V,axis=0)(np.clip(t,ts[0],ts[-1]))
F=T_FLIP; XE=CX+D+.17                                                   # where his hips are when he hits the chip
#         t      x         z     flip   thL    shL   ftL   thR   shR  ftR  chest head  hL(x,y,z)        hR
FL=[(T_CHIP,(XE     ,.93, 0.   ,-.40, .05, .30, .38, .15,.30, .03, .02, .47,-.27,.93,  .47,.13,.93)),
 (F-.26,  (XE-.16  ,.90,-.06  ,-.46, .06, .40, .28, .95,.30, .10, .10, .60,-.30,1.10, .60,-.25,1.10)),
 (F-.08,  (XE-.32  ,.86,-.24  ,-.52, .08, .62, .30,1.40,.30, .12, .20, .68,-.30,1.45, .66,-.25,1.40)),
 (F+.08,  (XE-.46  ,1.02,-1.00 ,-.75, .12, .45,-.20, .55,.45, .10, .25, .70,-.15,1.60, .70,-.10,1.55)),
 (F+.24,  (XE-.50  ,1.38,-2.20 ,-.60, .20, .50,-.45, .35,.50, .15, .20, .62,-.10,1.78, .62,-.05,1.80)),
 (F+.38,  (XE-.38  ,1.36,-3.45 ,-.20, .10, .50,-.12, .12,.50, .05,-.05, .66, .05,1.72, .66, .05,1.70)),
 (F+.47,  (XE-.27  ,1.17,-4.22 ,-.05, .05, .45, .02, .05,.45, .00,-.05, .70, .00,1.55, .70, .00,1.55)),
 (F+.60,  (XE-.40  ,1.02,-5.25 ,-.45, .60, .10,-.45, .65,.10, .20,-.20, .72,-.15,1.40, .72,-.15,1.40)),
 (F+.74,  (XE-.54  ,.80,-6.15 ,-.95,1.45,-.40,-.80,1.40,-.40, .45,-.30, .62,-.30,1.15, .62,-.30,1.15)),
 (F+.88,  (XE-.54  ,.78,-6.30 ,-.95,1.50,-.45,-.80,1.40,-.45, .50,-.35, .50,-.20,.98, .50,-.20,.98)),
 (F+1.20, (XE-.54  ,.93,-6.2832,-.06,.06, .0,  .04, .05,.0,  .00, .02, .46,-.05,.90, .46,-.05,.90)),
 (F+1.5,  (XE-.54  ,.93,-6.2832,-.05,.05, .0,  .03, .04,.0,  .00, .02, .46,-.05,.90, .46,-.05,.90))]
BX=1.36; TH=F+.46                                                               # shoe meets chin
def agent(t):
    if t<T_CHIP: AG.set(walk(t),ground=0.); return
    if t<T_CUT:
        x,z,fl,a,b,c,d,e,f,ch,hd,*h=key(t,FL); P=dict(pos=(x,LN,z-.95),yaw=YW,flip=fl,thL=(a,0,0),shL=b,ftL=c,thR=(d,0,0),shR=e,ftR=f,chest=(ch,0,0),head=(hd,0,0),hL=h[:3],hR=h[3:],tag=(-.9*math.sin((t-F)*9)*math.exp(-max(0,t-F-.7)*3),0,0))
        AG.set(P,ground=0. if t>F+.72 else (.03 if t<F-.03 else None)); return
    u=t-T_CUT; q=lambda a,b:float(sstep(u,a,b)); tug=.030*math.sin(max(0,min(1,(u-.50)/.16))*math.pi)+.035*math.sin(max(0,min(1,(u-.78)/.16))*math.pi)
    up=q(.12,.42)*(1-q(1.05,1.35)); lx=lambda r,g:tuple(a+(b-a)*up for a,b in zip(r,g))
    AG.set(dict(pos=(XE-.54,LN,0),yaw=YW-.10,thL=(-.05,0,.10),shL=.05,ftL=0,thR=(.03,0,-.10),shR=.04,ftR=0,chest=(-.05*up,0,0),head=(.15,.05*math.sin(min(1,max(0,(u-.86)/.22))*math.pi*2),0),hL=lx((.46,-.05,.90),(.135,-.300,1.30-tug)),hR=lx((.46,-.05,.90),(.135,-.300,1.30-tug)),pL=(1.,.25,-.5),pR=(1.,.25,-.5),tag=(.8*math.exp(-u*1.6)*math.sin(7*u+.5),0,1.25)),ground=0.)
WX,WY=1.50,1.22; TL=TH+.62                                              # the roulette wheel, and when he gets there
def baddie(t):
    if t<TH: 
        P=sneak(min(t,T_CHIP+.12)); q=float(sstep(t,F-.05,F+.40)); P['pos']=(XE-.42+BX,LN,0) if t>T_CHIP+.12 else P['pos']
        if t>T_CHIP+.12: P['head']=(-.28-.28*q,0,0); P['chest']=(.22-.42*q,0,0); P['hL']=(.27+.1*q,-.06+.10*q,1.88)
        BD.set(P,ground=.0); return
    u=(t-TH)/(TL-TH); x0=XE-.42+BX
    if u<1:
        z=.75+(1.42-.75)*u+4*1.15*u*(1-u); s_=u**.8; w=math.sin(t*30)*.3
        BD.set(dict(pos=(x0+(WX-x0)*u,LN+(WY-LN)*u,z-.95),yaw=YW+.9*u,flip=-(.35+2.79*s_),thL=(-.7+w*.6,0,.25),shL=.9-w,ftL=.5,thR=(-.2-w*.6,0,-.25),shR=.6+w,ftR=.5,chest=(-.35,0,0),head=(-.45,0,0),hL=(.62,-.1+w*.3,1.6),hR=(.62,-.1-w*.3,1.6)),clampz=.80 if u>.75 else None); return
    v=t-TL; b=math.exp(-v*5)*math.sin(v*26)*.35; k=.5*math.exp(-max(0,(t-(T_CUT+1.25))*5))*math.sin(max(0,t-(T_CUT+1.25))*30) if t>T_CUT+1.25 else 0
    BD.set(dict(pos=(WX,WY,1.40-.95-.03*math.exp(-v*6)*math.cos(v*26)),yaw=YW+.9,flip=-3.14,thL=(-.30+b,.34,0),shL=.75+b+k*.4,ftL=.55+k,thR=(-.16-b,-.36,0),shR=.35-b,ftR=.45,hL=(.5,-.1,1.2),hR=(.5,-.1,1.2)),clampz=.80)
def footx():
    o=[o for o,_,_ in AG.O if o['part']=='foot1'][0]; return float(np.mean([v.co.x for v in o.data.vertices]))
agent(T_CHIP); CH0=footx(); agent(F-.03); CH1=footx()
W0={o:o.matrix_world.copy() for o,_ in AIR}
def props(t):
    x=footx() if T_CHIP<=t<F-.02 else CH0
    if t<F-.02: M=Matrix.Translation((x,LN-.150,.017))
    else: u=t-F+.02; M=Matrix.Translation((CH1-2.6*u,LN-.150-.6*u,max(.017,.02+3.4*u-4.9*u*u)))@Matrix.Rotation(u*17,4,'Y')
    CHIP.matrix_world=M; CH2.matrix_world=M
    rg=np.random.default_rng(8)
    for i,(o,p) in enumerate(AIR):
        vx,vy,vz=rg.normal(0,.95),rg.normal(-.1,.8),rg.uniform(2.6,5.2); r=rg.uniform(4,11); u=t-TL
        if u<0: o.matrix_world=Matrix.Translation((0,0,-9)); continue
        z=1.0+vz*u-4.2*u*u; f=(vz+math.sqrt(vz*vz+16.6))/8.4; u_=min(u,f); o.matrix_world=Matrix.Translation((WX+vx*u_,WY+vy*u_,max(.02,1.+vz*u_-4.2*u_*u_)))@Matrix.Rotation(u_*r,4,'XYZ'[i%3])@Matrix.Translation(-Vector(p))@W0[o]
    e,pv=CH[0]; e.matrix_world=Matrix.Translation(pv)@Matrix.Rotation((.05 if t<TL else .05+.16*math.exp(-(t-TL)*.4))*math.cos(t*2.2),4,'Y')
def camera(t):
    if t<T_CHIP: q=t/T_CHIP; cam.lens=24; setcam((-1.10+.06*q,-1.12,.20),(1.15-.45*q,-.52,1.08-.10*q),-.03)
    elif t<F: q=(t-T_CHIP)/(F-T_CHIP); cam.lens=34; setcam((-.70-.25*q,-1.55,.24),(CH0-.05-.34*q,-.60,.20),.03)
    elif t<T_CUT:
        k=.05*math.exp(-abs(t-TH)*14)*math.sin(t*90)+.05*math.exp(-max(0,t-TL)*9)*(t>TL)*math.sin(t*80); q=float(sstep(t,TH,TL)); cam.lens=21.5; setcam((.68+.12*q,-3.70,1.05),(.68+.16*q,.2,1.36+k+.12*q),.02)
    else: q=(t-T_CUT)/(END-T_CUT); cam.lens=27; setcam((-2.0+.16*q,-1.02,1.22),(1.0,-.06,1.13+.03*q),0)
def pose_all(t): agent(t); baddie(t); props(t); camera(t); bpy.context.view_layer.update()
def bvh(G,pred=lambda p:True):
    from mathutils.bvhtree import BVHTree
    V=[];F=[]; 
    for o in G:
        if pred(o['part']): n=len(V); M=o.matrix_world; V+=[M@v.co for v in o.data.vertices]; F+=[[n+i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(V,F)
def clips():
    A_=[o for o,_,_ in AG.O]; B_=[o for o,_,_ in BD.O]; TB=[o for o in COLL.objects if o.type=='MESH' and o.get('part')=='set' and .7<(o.matrix_world@Vector(o.bound_box[0])).x and max((o.matrix_world@Vector(b)).x for b in o.bound_box)<3.4 and max((o.matrix_world@Vector(b)).z for b in o.bound_box)<1.3 and .02<max((o.matrix_world@Vector(b)).z for b in o.bound_box)]
    for q in range(int(END*FPS)):
        pose_all(q/FPS); a,b,t=bvh(A_),bvh(B_),bvh(TB); arm=lambda p:p.startswith('fore'); body=lambda p:p in('torso',) or p.startswith('leg')
        print(q,'agent/villain',len(a.overlap(b)),'agent/table',len(a.overlap(t)),'villain/table',len(b.overlap(t)),'hands/body',len(bvh(A_,arm).overlap(bvh(A_,body))),len(bvh(B_,arm).overlap(bvh(B_,body))),'floor',round(min(min(v.co.z for v in o.data.vertices) for o in A_+B_),3),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='clips': clips(); sys.exit()
    out=sys.argv[1]; os.makedirs(out,exist_ok=True); r=sc.render; r.engine='BLENDER_WORKBENCH'; r.resolution_x,r.resolution_y=540,960; r.image_settings.file_format='JPEG'; r.image_settings.quality=92; sc.view_settings.view_transform='Standard'
    sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; sh.show_cavity=True; sh.show_shadows=True; sh.shadow_intensity=.3; sc.view_settings.exposure=.9; sc.display.render_aa='5'
    fr=range(int(END*FPS)) if sys.argv[2]=='all' else eval(sys.argv[2])
    for q in fr: pose_all(q/FPS); r.filepath=f'{out}/{q:03d}.jpg'; bpy.ops.render.render(write_still=True); print('F',q,flush=True)
