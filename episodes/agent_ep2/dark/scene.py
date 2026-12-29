"""dark : the lights are out. nothing but eyes"""
import sys,os; H_L=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H_L,'..'))
import cast2; HERE_=cast2.HERE_; HOTEL_SRC='FIRE=[]; NIGHT=%r; SETFN=lambda:black()\n'%(cast2.H2+'/night.png')+cast2.HOTEL+'''
def black():
    flat([(-9,3,-4),(9,3,-4),(9,3,8),(-9,3,8)],mat('#120C22',0,1.)); e=bpy.data.objects.new('ch',None); COLL.objects.link(e); CH.append((e,Vector((0,0,4))))
'''
exec(compile(cast2.rig(),'rig2','exec')); exec(cast2.PRE+cast2.guy2_src()+cast2.POST); exec(cast2.KIT2); exec(cast2.KIT3)
BOTTLE[0]=0; AG=Guy2('F',('#4A4759','#2C293A','#25223F')); FA=Act(AG,'F'); CASTN=[]
for o in [o for o,_,_ in AG.O]+[FA.mo,FA.tg,FA.th]+FA.ld+FA.ln: o.hide_render=True
class Eyes:                                                             # a pair of cartoon eyes: white, pupil, upper lid
    def __init__(s,r,h='#FFFDF2'):
        s.e=bpy.data.objects.new('eyes',None); COLL.objects.link(s.e); s.p=[]; s.r=r
        for d in(-1,1):
            w=ball((d*r*1.12,0,0),(r*.92,.02,r),mat(h,0,1.35),30,fine=2,par=s.e); p=ball((0,0,0),(r*.42,.02,r*.46),mat('#17122A',0,1.),20,fine=3,par=s.e); g=ball((0,0,0),(r*.13,.01,r*.13),mat('#FFFFFF',0,1.6),10,fine=3,par=s.e); l=box((0,0,0),(r*2.1,.03,r*2.2),mat('#120C22',0,1.),fine=2,par=s.e); s.p.append((d,p,g,l))
    def set(s,x,z,look=(0,0),lid=0.,tilt=0.,rot=0.,sq=1.,k=1.):
        s.e.matrix_world=Matrix.Translation((x,0,z))@Matrix.Rotation(rot,4,'Y')@Matrix.Diagonal((k*(2-sq),1,k*sq,1)); r=s.r
        for d,p,g,l in s.p:
            p.location=(d*r*1.12+look[0]*r*.42,-.03,look[1]*r*.42); g.location=(d*r*1.12+look[0]*r*.42+r*.14,-.055,look[1]*r*.42+r*.16); l.matrix_local=Matrix.Translation((d*r*1.12,-.08,r*2.15-2.*r*lid*1.05))@Matrix.Rotation(-d*tilt,4,'Y')
GOE=[Eyes(.105,c) for c in('#FFFDF2','#FFF3C8','#FFFDF2','#FFF3C8')]; ME=Eyes(.100,'#E6F2FF')
def star(n,a,b,h,e=1.3,y=-.2):
    P=[((a if i%2==0 else b)*(1+.16*math.sin(i*2.7))*math.cos(math.pi*i/n),0,(a if i%2==0 else b)*(1+.16*math.sin(i*2.7))*math.sin(math.pi*i/n)) for i in range(2*n)]; V=[(0,0,0)]+P; F=[(0,i+1,(i+1)%(2*n)+1) for i in range(2*n)]; o=new(V,F,mat(h,0,e)); o['fine']=1; return o
BU=[]
for i,(a,b) in enumerate((('#FF7A1A','#FFE34A'),('#E4382E','#FFD23A'),('#FF4FA0','#FFF3B0'),('#FF7A1A','#FFE34A'),('#2FA3FF','#EAFBFF'),('#E4382E','#FFD23A'))): BU.append((star(9,.62,.36,a),star(9,.42,.22,b,1.5)))
LINES=[box((0,0,0),(.020,.02,.26),mat(c,0,1.5),fine=2) for c in ['#FFE34A','#FFFDF2']*18]; TH=[ball((0,0,0),(.035,.02,.035),mat('#FFE34A',0,1.5),10,fine=2) for _ in range(12)]
# time, x, z of each hit, and which guard takes it (None: a guard hits another guard's fist, whatever)
HIT=[(.78,-.50,1.72,0),(.98,.52,1.46,2),(1.14,-.12,2.02,1),(1.32,.66,1.98,3),(1.50,-.62,1.20,0),(1.66,.20,1.20,2)]
G=[(-.62,1.86),(-.08,2.16),(.60,1.60),(.50,2.12)]
def act(k,q,w):
    for i,e in enumerate(GOE):
        x,z=G[i]; h=[a for a in HIT if a[3]==i]; t0=h[0][0]; cr_=ss(w,.10,.70); X=x*(1-.25*cr_); Z=z-.10*cr_+.016*abs(math.sin(w*9+i*1.7))*cr_; toward=(np.array([0,1.42])-[X,Z]); toward=toward/np.linalg.norm(toward); bl=tw(w,.30+.09*i,.055)
        if w<t0: e.set(X,Z,look=(toward[0]*.9,toward[1]*.9),lid=.30-.30*ss(w,t0-.10,t0-.02)+bl,tilt=.38*(1-ss(w,t0-.10,t0-.02)))
        else:
            u=w-t0; vx=1.9*np.sign(x if abs(x)>.1 else -1)*(1 if i!=3 else .8); X2=X+vx*u*(1-.3*u); Z2=Z+1.7*u-4.6*u*u; e.set(X2,Z2,look=(.5*math.cos(w*22+i),.5*math.sin(w*22+i)),lid=0,rot=(7.5 if i%2 else -7.)*u,sq=1+.5*math.exp(-u*12)*math.cos(u*40),k=1.12)
    b=max(tw(w,.52,.06),tw(w,1.02,.06),0,tw(w,1.92,.05)); a=ss(w,.80,.95); sway=.05*math.sin(w*6)*a
    ME.set(.0+sway,1.42-.05*tw(w,1.12,.12),look=(.75*math.sin(w*3.)*(1-ss(w,1.5,1.8)),-.15*(w<.7)),lid=.36+.75*b,tilt=.10)
    for i,(o,o2) in enumerate(BU):
        t,x,z,_=HIT[i]; u=w-t; on=0<=u<.13; s=(1.25-.9*abs(u/.13-.35)) if on else 0
        for j,p in enumerate((o,o2)): p.matrix_world=Matrix.Translation((x,-.30-.05*j-.12*i,z))@Matrix.Rotation(i*.8+u*2,4,'Y')@Matrix.Scale(max(s,1e-4),4) if on else Matrix.Translation((0,0,-30))
        for j in range(6):
            l=LINES[i*6+j]; a=i*.5+j*math.pi/3; v=0<=u<.19
            l.matrix_world=Matrix.Translation((x+(.55+2.6*u)*math.cos(a),-.3-.12*i,z+(.55+2.6*u)*math.sin(a)))@Matrix.Rotation(math.pi/2-a,4,'Y')@Matrix.Diagonal((1,1,max(1-u*4.6,.05),1)) if v else Matrix.Translation((0,0,-30))
        for j in(0,1):
            o=TH[i*2+j]; v=.04<u<.6; o.matrix_world=Matrix.Translation((x+(1.2 if j else -1.1)*u,-.4,z+1.6*u-4.9*u*u)) if v else Matrix.Translation((0,0,-30))
def c1(q,t):
    k=sum(math.exp(-(t-h[0])*16)*math.sin((t-h[0])*70) for h in HIT if t>=h[0]); z=ss(t,1.68,2.0); return (.03*k,-3.35+.95*z,1.70+.03*k-.26*z),(.02*k,0,1.70-.27*z),30,.03*k
D_=plan.DUR('dark'); SH=[(D_[0],0,D_[0],None,c1,3.7)]
SPOTE=0; SPOTC=(1,1,1); KEYK=.01
exec(cast2.cast.TAIL); print('frames',NF)
