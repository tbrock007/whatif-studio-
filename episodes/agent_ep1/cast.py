"""cast.py : shared by every scene of episode 1. Loads the casino (closed room, no table or slots unless asked), the jointed cast, looping runs and rag dolls"""
import os,sys,math
HERE=os.path.dirname(os.path.abspath(__file__)); G1=HERE+'/../agent_gag1'; G2=HERE+'/../agent_gag2'
for p in(HERE,G1,G2): sys.path.insert(0,p)
def load_rig(table='-20,1.27',slots=False,recol=()):
    s=open(G1+'/rig.py').read().replace("os.path.dirname(os.path.abspath(__file__))",repr(os.path.abspath(G1)),1).replace('"cx,cy=2.0,1.27"','"cx,cy=%s"'%table)
    s='BOTTLE=[1]\n'+s; assert 'if not BG and sx==1:' in s; s=s.replace('if not BG and sx==1:','if not BG and sx==1 and BOTTLE[0]:')
    if recol: s=s.replace("exec(compile(_s,'world_rig','exec'))","for _a,_b in %r:\n    assert _a in _s,_a\n    _s=_s.replace(_a,_b)\nexec(compile(_s,'world_rig','exec'))"%(list(recol),))
    if not slots: s=s.replace("exec(compile(_s,'world_rig','exec'))","R_(\"enumerate((('#1F8A8C',1.1),('#E4572E',2.2),('#F0A830',3.3)))\",'[]')\nexec(compile(_s,'world_rig','exec'))")
    return s
def guy2_src():
    s=open(G2+'/gag2.py').read(); return s[s.index("nz=lambda v"):s.index("A,EV=MO.agent()")]
PRE="import motion as MO\nHZ=MO.HZ; YR=Rm(z=-math.pi/2)\n"
POST='''
def wrap_all():                                                        # windows, curtains and sky on all four sides
    W_=[o for o in COLL.objects if o.type=='MESH' and o.get('part')=='wall']
    for M in(Matrix.Translation((1.15,0,0))@Matrix.Rotation(-math.pi/2,4,'Z'),Matrix.Translation((-1.15,0,0))@Matrix.Rotation(math.pi/2,4,'Z'),Matrix.Rotation(math.pi,4,'Z')):
        for o in W_: c=o.copy(); COLL.objects.link(c); c.matrix_world=M@o.matrix_world; IDN[0]+=1; c.pass_index=IDN[0]; c['part']='set'; c.visible_shadow=False
def loop(o):                                                           # one full stride that repeats without a pop
    n=len(o['pos']); b=min(((MO.dist(o,i,o,j)-.002*(j-i),i,j) for i in range(8,n-60,2) for j in range(i+60,min(n-9,i+110),2)))
    _,i,j=b; L=j-i; w=np.clip((np.arange(L)-(L-14))/14,0,1); w=w*w*(3-2*w); r={}
    for k,v in o.items():
        A=v[i:j]; B=v[np.clip(np.arange(i,j)-L,0,n-1)]
        if A.ndim==3: q=MO.Ro.from_matrix(A); r[k]=(q*MO.Ro.from_rotvec((q.inv()*MO.Ro.from_matrix(B)).as_rotvec()*w[:,None])).as_matrix()
        elif k=='pos': r[k]=A.copy(); r[k][:,2]=A[:,2]*(1-w)+B[:,2]*w
        else: x=A*(1-w[:,None])+B*w[:,None]; r[k]=x/np.linalg.norm(x,axis=1,keepdims=True)
    r['_v']=float(np.linalg.norm(o['pos'][j,:2]-o['pos'][i,:2])/L*HZ); print('loop',i,j,'dist',round(b[0],2),'legs/s',round(r['_v'],2)); return r
def cyc(r,t): f=(t*HZ)%len(r['pos']); i=int(f); q={k:np.stack([v[i],v[(i+1)%len(v)]]) for k,v in r.items() if k!='_v'}; q['pos'][1]=q['pos'][0]*[1,1,0]+q['pos'][1]*[0,0,1]; return MO.at(q,min(f-i,.998))
def tow(a,b,w): return a@MO.Ro.from_rotvec(MO.Ro.from_matrix(a.T@b).as_rotvec()*w).as_matrix()
def rag(g,pose0,pose1,yaw,t0,t1,trunk,floor,sweep=(0,0,0),dt=1/360,seed=0):
    """loose limbs hanging off a scripted trunk. pose0/pose1: pose just before and at the hit. trunk(t)->pos,hips,chest,head,landed. floor(x,y,t)->height"""
    g.pose(**pose1); J1={k:v.copy() for k,v in g.J.items()}; g.pose(**pose0); J0={k:v.copy() for k,v in g.J.items()}; h=pose1['t']-pose0['t'] if 't' in pose1 else 1/60
    P={s:{k:J1[k+s].copy() for k in('el','wr','kn','an','toe')} for s in 'LR'}; Q={s:{k:P[s][k]-((J1[k+s]-J0[k+s])/h+(np.array(sweep) if k in('kn','an','toe') else 0)*(1. if k!='kn' else .6))*dt for k in P[s]} for s in P}; L=[]; ph=seed*1.7
    for i in range(int((t1-t0)/dt)+1):
        t=t0+i*dt; x,Rh,Rc,Rd,landed=trunk(t); pc=x+Rh@np.array([0,0,.15]); rec={}
        for s,sg in(('L',1),('R',-1)):
            sh=pc+Rc@(g.S*[sg,1,1]-[0,0,1.08]); hp=x+Rh@(Guy2.LEGS[s][0]-[0,0,.93]); p=P[s]; q=Q[s]
            if landed: th=nz(Rh@np.array([sg*.32,-.22-.18*sg*math.sin(ph),-1.])); sn=nz(Rh@np.array([sg*.1,.35+.3*sg*math.cos(ph),-1.])); kt=(80,70); dm=7.
            else: lo=float(sstep(t-t0,.05,.3)); th=nz(Rh@np.array([sg*.5,(-.45+.55*sg*math.sin((t-t0)*15+ph))*lo,-1.])); sn=nz(Rh@np.array([sg*.15,.6-.5*sg*math.sin((t-t0)*15+ph+1),-1.])); kt=(45,28); dm=1.6
            tg=dict(kn=hp+th*.401,el=sh+nz(Rc@np.array([sg*(1.05 if not landed else .5),-.15,(.5+.4*math.sin(t*13+sg+ph)) if not landed else .25+.3*sg*math.cos(ph)]))*.29); tg['an']=p['kn']+sn*.4415; tg['wr']=p['el']+nz(Rc@np.array([sg*.8,-.35,.9] if not landed else [sg*.25,-.5,.6]))*.29; tg['toe']=p['an']+nz(Rh@np.array([sg*.1,-1.,-.35]))*.23
            for k in p:
                a=(tg[k]-p[k])*(kt[0] if k in('kn','el') else kt[1] if k!='toe' else 120)*(1. if not landed else 2.)+np.array([0,0,-9.8*(.5 if landed else .7)]); v=(p[k]-q[k])/dt; n=p[k]+(v*(1-dm*dt)+a*dt)*dt; q[k]=p[k]; p[k]=n; p[k][2]=max(p[k][2],floor(p[k][0],p[k][1],t)*(.75 if landed else 0)+(.10 if k in('kn','el') else .07))
            for _ in range(5):
                for a,b,l in(('sh','el',.292),('el','wr',.286),('hp','kn',.401),('kn','an',.4415),('an','toe',.24)):
                    A_=sh if a=='sh' else hp if a=='hp' else p[a]; d=p[b]-A_; c=d*(1-l/np.linalg.norm(d))
                    if a in('sh','hp'): p[b]=p[b]-c
                    else: p[a]=A_+c*.4; p[b]=p[b]-c*.6
                lat=Rh@np.array([1.,0,0])
                for pt,wt in(('wr',1.),('el',.8)):
                    for a_,b_,R0 in((x,pc+Rc@np.array([0,0,.62]),.25),(hp,p['kn'],.18),(p['kn'],p['an'],.15)):
                        ab=b_-a_; u_=np.clip((p[pt]-a_)@ab/(ab@ab),0,1); d_=p[pt]-(a_+ab*u_); l_=np.linalg.norm(d_)
                        if l_<R0: p[pt]=p[pt]+(d_/max(l_,1e-6)*(R0-l_)+Rc@np.array([sg*.004,0,0]))*wt
                bk=nz(np.cross(lat,nz(p['kn']-hp))); f0=(p['an']-p['kn'])@bk
                if f0<.03: p['an']=p['an']+bk*(.03-f0)
            rec.update({'th'+s:nz(p['kn']-hp),'sh'+s:nz(p['an']-p['kn']),'ft'+s:nz(p['toe']-p['an']),'ua'+s:nz(p['el']-sh),'fa'+s:nz(p['wr']-p['el'])})
        if i%3==0: rec.update(hips=Rh,chest=Rc,head=Rd,pos=x); L.append(rec)
    S={k:np.stack([l[k] for l in L]) for k in L[0]}; return lambda t:MO.at(S,(t-t0)*120)
'''

KIT='''
FPS=24; ez=lambda q:q*q*(3-2*q); wrap_all(); ZS,XS=.918,.84; smp=lambda X,f:(lambda f:X[int(f)]*(1-f+int(f))+X[min(int(f)+1,len(X)-1)]*(f-int(f)))(min(max(f,0),len(X)-1.001))
for a,_ in AIR: a.matrix_world=Matrix.Translation((0,0,-30))
for P in([(-17,17),(17,17)],[(17,17),(17,-17)],[(17,-17),(-17,-17)],[(-17,-17),(-17,17)]): flat([(*P[0],-3),(*P[1],-3),(*P[1],60),(*P[0],60)],mat('#4C93E4',0,1.0)).visible_shadow=False
FACES['H']=dict(skin='#E0A684',shade='#B06F58',lip='#A2544E',hair='#D69A78',hl='#EFC0A2',style='shaved',fuzz='mo',w=.98,h=1.05,nose=1.22,brow=1.35,jaw=.9,gaunt=1.2,age=.85,browc='#2A1D26')
_w=MO.clip('82_09',700,1290); _i=MO.clip('82_09',120,640,fwd=300); WLK=loop(MO.clip('82_09',760,1200)); RUN=loop(MO.clip('09_01',10,140)); RUN2=loop(MO.clip('16_45',10,130)); IDL=_i
_q=MO.at(_i,200); FT={'L':nz(_q['ftL']),'R':nz(_q['ftR'])}
def idle(t): return MO.at(IDL,20+abs((t*HZ+200)%800-400))                                        # breathing, back and forth
def mixr(a,b,w):
    r={}
    for k in a:
        if k not in b: continue
        x,y=np.array(a[k]),np.array(b[k]); r[k]=tow(x,y,w) if x.ndim==2 else x*(1-w)+y*w if k=='pos' else nz(x*(1-w)+y*w)
    return r
def ss(t,a,b): return float(sstep(t,a,b))
def tw(t,c,s): return math.exp(-((t-c)/s)**2)
def world_hand(p,Y,r,dz=0.):
    c0=np.array(p,float)+Y@r['hips']@np.array([0,0,.15]); Rc=Y@r['chest']; return lambda w_,sg=1:(Rc.T@(np.array(w_,float)-[0,0,dz]-c0)+[0,0,1.08])*[sg,1,1]
def palm(g,s): d=nz(g.J['wr'+s]-g.J['el'+s]); return g.J['wr'+s]+d*.115,d
class Face:
    """opening mouth and eyelids that ride on the head"""
    def __init__(s,g,f):
        q=FACES[f]; c={}; big=g
        for o,v,_ in g.O:
            m=o.data.materials[0].name.split('.')[0]
            if o['part']=='head':
                if m==q['lip']: c.setdefault('lip',[]).append(v)
                if m==q.get('iris','#4A2C22'): c.setdefault('eye',[]).append(v)
        L=np.concatenate(c['lip']); s.m=np.array([0,L[:,1].min()+.010,L[:,2].mean()]); s.e=[e.mean(0) for e in c['eye']]; s.g=g
        s.mo=ball((0,0,0),1.,mat('#2A0F1A'),16,fine=3); s.tg=ball((0,0,0),1.,mat('#B5404A'),12,fine=3); s.ld=[ball((0,0,0),1.,mat(q['skin']),14,fine=3) for _ in s.e]; s.ln=[ball((0,0,0),1.,mat('#33202A'),10,fine=3) for _ in s.e]
    def at(s,p,Rd,dz): return s.g.J['head']+Rd@(np.array(p)-[0,-.05,1.80])+[0,0,dz]
    def set(s,r,Y,dz,open=0.,blink=0.,wide=1.):
        Rd=Y@r['head']; R4=Matrix(Rd.tolist()).to_4x4()
        def put(o,p,sc): o.matrix_world=Matrix.Translation(s.at(p,Rd,dz))@R4@Matrix.Diagonal((*sc,1))
        a=max(1e-4,open); on=open>.03
        put(s.mo,s.m+[0,.004,-.006*a],(.024*wide,.012,.022*a) if on else (1e-4,)*3); put(s.tg,s.m+[0,.0,-.006*a-.011*a],(.015*wide,.012,.008*a) if on else (1e-4,)*3)
        for o,l,e in zip(s.ld,s.ln,s.e): b=blink>.05; put(o,e+[0,.006,.0+.010*(1-blink)],(.026,.0195,.0165*blink) if b else (1e-4,)*3); put(l,e+[0,-.0115,-.006*blink+.004*(1-blink)],(.022,.004,.0022) if blink>.6 else (1e-4,)*3)
def ko(g,f1,th,t1,v,flip,twist,sweep=(0,0,0),seed=0,rest=.20,drag=4.):
    """knocked out: flies off the pose f1(t) had at th, limbs loose, ends on the floor"""
    p1,p0=f1(th),f1(th-1/60); r0=p1['r']; Y0=p1['yaw']; x=np.array(p1['pos'],float); v=np.array(v,float); q0=Y0@r0['hips']; dt=1/240; X=[]; land=None; ts=np.arange(th,t1+.05,dt); yw=math.atan2(Y0[1,0],Y0[0,0])
    for t in ts:
        if land is None and v[2]<0 and x[2]<rest+.03: land=t; v[2]=-v[2]*.22
        v=v+np.array([0,0,-9.8])*dt
        if land: v[:2]*=1-drag*dt
        x=x+v*dt
        if land and x[2]<rest: x[2]=rest; v[2]=abs(v[2])*.2
        X.append(x.copy())
    X=np.array(X); TL=land or ts[-1]
    def trunk(t):
        u=(t-th)/(TL-th); p=smp(X,(t-th)/dt); s=min(1,u); w=float(sstep(u,0,.25)); B_=Rm(z=yw+twist*s)@Rm(x=flip*(s**1.1)); Hh=tow(q0,B_,w); ar=.32*math.sin(min(1,u)*math.pi); return p,Hh,tow(Y0@r0['chest'],Hh@Rm(x=-ar),w),tow(Y0@r0['head'],Hh@Rm(x=-ar*1.5),w),u>=1
    S=rag(g,p0,p1,Y0,th,t1,trunk,lambda a,b,t:0.,sweep=sweep,seed=seed); return S,TL
def lunge(front='L'): b='R' if front=='L' else 'L'; I3=np.eye(3); q=MO.at(IDL,200); q.update({'hips':I3,'chest':I3,'head':I3,'th'+front:nz(np.array([.08,-.62,-1.])),'sh'+front:nz(np.array([0,.10,-1.])),'th'+b:nz(np.array([-.08,.45,-1.])),'sh'+b:nz(np.array([0,.80,-1.]))}); q['ft'+front]=FT[front]; q['ft'+b]=nz(FT[b]+[0,0,-.3]); return q
class Gary:
    def __init__(s): s.g=Guy2('G',('#5B3A86','#3C2560','#3E3A6B')); z=np.load(HERE_+'/gary.npz'); s.z={k:z[k].astype(float) for k in z.files}; s.n=len(s.z['pos'])
    def set(s,f): r=MO.at(s.z,min(max(f,0),s.n-1.01)); s.g.pose(r,r['pos'],yaw=np.eye(3),clampz=.815)
def rate_env(name):                                                     # mouth openness straight from the recorded line
    import json; E_=json.load(open(HERE_+'/mouth.json'))[name]; return lambda t:float(np.interp(t*30,np.arange(len(E_)),E_,left=0,right=0))
def mix(a,b,q): return tuple(np.array(a,float)*(1-q)+np.array(b,float)*q)
def drift(ts,s): return .010*math.sin(ts*1.9+s*2.1)+.006*math.sin(ts*3.7+s)
'''
TAIL='''
CUT=np.cumsum([0]+[s[0] for s in SH]); END=CUT[-1]; NF=int(round(END*FPS))
def clock(ts):
    k=min(len(SH)-1,int(np.searchsorted(CUT,ts+1e-6)-1)); d,a,b,c=SH[k][:4]; q=np.clip((ts-CUT[k])/d,0,1)
    if c: x=np.linspace(0,1,400); v=np.interp(x,[p[0] for p in c],[p[1] for p in c]); I=np.cumsum(v); I/=I[-1]; w=a+(b-a)*float(np.interp(q,x,I))
    else: w=a+(b-a)*q
    return k,float(q),float(w)
def pose_all(ts):
    k,q,w=clock(ts); act(k,q,w); l,t,ln,ro=SH[k][4](q,w); cam.lens=ln; setcam(tuple(np.array(l,float)+[drift(ts,1),drift(ts,2),drift(ts,3)]),tuple(np.array(t,float)+[0,drift(ts,4)*.6,drift(ts,5)*.6]),ro+drift(ts,6)*.4); bpy.context.view_layer.update(); return k,q,w
def bvh(G):
    from mathutils.bvhtree import BVHTree
    V_=[];F_=[]
    for o in G:
        n=len(V_); M=o.matrix_world; V_+=[M@v.co for v in o.data.vertices]; F_+=[[n+i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(V_,F_)
def scr(w,shot): return min((abs(clock(t)[2]-w),t) for t in np.linspace(CUT[shot-1],CUT[shot]-1e-3,300))[1]
def clips(step=3):
    for q in range(0,NF,step):
        pose_all(q/FPS); T=[(n,bvh([o for o,_,_ in g.O if o['part']!='tag'])) for n,g in CASTN]; z=[(a[0],b[0],len(a[1].overlap(b[1]))) for i,a in enumerate(T) for b in T[:i]]; z=[x for x in z if x[2]]
        if z: print('CLIP',q,'shot',clock(q/FPS)[0]+1,z,flush=True)
'''
