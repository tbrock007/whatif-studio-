"""cast.py : shared by every scene of episode 1. Loads the casino (closed room, no table or slots unless asked), the jointed cast, looping runs and rag dolls"""
import os,sys,math
HERE=os.path.dirname(os.path.abspath(__file__)); G1=HERE+'/../agent_gag1'; G2=HERE+'/../agent_gag2'
for p in(HERE,G1,G2): sys.path.insert(0,p)
def load_rig(table='-20,1.27',slots=False):
    s=open(G1+'/rig.py').read().replace("os.path.dirname(os.path.abspath(__file__))",repr(os.path.abspath(G1)),1).replace('"cx,cy=2.0,1.27"','"cx,cy=%s"'%table)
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
