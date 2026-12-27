"""Real-proportioned people in football gear or stripes. All skinning is done here in numpy, so a pose is just bone directions."""
import bpy,bmesh,math,os,numpy as np
from mathutils import Vector,Matrix
HERE=os.path.dirname(os.path.abspath(__file__)); Z=np.load(HERE+'/body.npz'); NM=[str(n) for n in Z['names']]; IX={n:i for i,n in enumerate(NM)}; PAR=Z['par']; FACE=Z['F']; FG=Z['FG']; WT=Z['W'].astype(np.float32)
WT/=WT.sum(1,keepdims=True)
nrm=lambda v: v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9); sm=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def rot_between(a,b):
    a,b=nrm(np.array(a,float)),nrm(np.array(b,float)); v=np.cross(a,b); c=float(a@b)
    if c<-.99999: ax=nrm(np.cross(a,[1,0,.1])); return 2*np.outer(ax,ax)-np.eye(3)
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
def axrot(ax,a):
    x,y,z=nrm(np.array(ax,float)); K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]); return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
class Rest:
    """rest-pose garment mesh: verts, faces, weights, per-loop uv"""
    def __init__(s,v,f,w,uv=None): s.v,s.f,s.w,s.uv=v,f,w,uv
def subset(V,mask_f):
    f=FACE[mask_f]; used=np.unique(f[f>=0]); m=-np.ones(len(V)+1,int); m[used]=np.arange(len(used)); return used,[tuple(m[i] for i in q if i>=0) for q in f]
def normals(v,f):
    n=np.zeros_like(v); q=np.array([(*a,a[2])if len(a)==3 else a for a in f]); c=np.cross(v[q[:,2]]-v[q[:,0]],v[q[:,3]]-v[q[:,1]])
    for k in range(4): np.add.at(n,q[:,k],c)
    return nrm(n)
def subdiv(v,f,w,lv=1):
    """catmull-clark through blender, carrying weights as data by position solve: do it on attributes"""
    me=bpy.data.meshes.new('t'); me.from_pydata(v.tolist(),[],f); act=np.where(w.max(0)>0)[0]
    for k in act: a=me.attributes.new(f'w{k}','FLOAT','POINT'); a.data.foreach_set('value',w[:,k].astype(np.float32))
    o=bpy.data.objects.new('t',me); bpy.context.scene.collection.objects.link(o); m=o.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=lv; m.boundary_smooth='PRESERVE_CORNERS'; dg=bpy.context.evaluated_depsgraph_get(); dg.update(); e=o.evaluated_get(dg).data; n=len(e.vertices)
    v2=np.empty(n*3,np.float32); e.vertices.foreach_get('co',v2); w2=np.zeros((n,w.shape[1]),np.float32)
    for k in act: b=np.empty(n,np.float32); e.attributes[f'w{k}'].data.foreach_get('value',b); w2[:,k]=b
    f2=[tuple(p.vertices) for p in e.polygons]; bpy.data.objects.remove(o); return v2.reshape(-1,3),f2,w2/np.maximum(w2.sum(1,keepdims=True),1e-6)
def fbm(p,scale,seed=0,oct=3):
    r=np.random.default_rng(seed); o=np.zeros(len(p))
    for k in range(oct):
        for _ in range(4): d=nrm(r.normal(size=3))*scale*(1.9**k); o+=np.sin(p@d+r.uniform(0,6.28)+1.7*np.sin(p@(np.roll(d,1)*.63)+r.uniform(0,6.28)))/(1.7**k)
    return o/4
def folds(p,dirv,freq,seed):                                    # sharp cloth creases running along dirv
    r=np.random.default_rng(seed); q=p+.045*np.stack([fbm(p,9,seed+i) for i in range(3)],1); s=0
    for k in range(3):
        d=nrm(np.cross(dirv,r.normal(size=3))+.35*r.normal(size=3)); s=s+(1-np.abs(np.sin(q@d*freq*(1+.45*k)+r.uniform(0,6))))**2.2
    return s/3
def snap(v,f,planes):
    if not planes: return v
    from collections import Counter
    E=Counter(tuple(sorted((q[i],q[(i+1)%len(q)]))) for q in f for i in range(len(q))); bd={x for e,n in E.items() if n==1 for x in e}
    for x in bd:
        best=min(((abs((v[x]-c)@a),(v[x]-c)@a,a) for c,a,ok in planes if ok(v[x])),key=lambda t:t[0],default=None)
        if best and best[0]<.075: v[x]=v[x]-best[2]*best[1]
    return v
class Person:
    def __init__(s,body='A',scale=.93,kit='player',col=None,num='11',name='p',coll=None,seed=1,mats=None):
        V=Z[body]*scale; s.V=V; s.J=Z['J']['ABC'.index(body)]*scale; s.scale=scale; s.name=name; s.coll=coll or bpy.context.scene.collection; s.parts=[]; s.seed=seed; s.kit=kit; s.mats=mats; J=s.J
        s.zf=V[:,2].min(); j=lambda n,e=0: J[IX[n],e]; tn=normals(V,[tuple(i for i in q if i>=0) for q in FACE]); 
        fc=np.array([V[[i for i in q if i>=0]].mean(0) for q in FACE]); fw=np.array([WT[[i for i in q if i>=0]].mean(0) for q in FACE])
        def grpw(*ns): return fw[:,[IX[n] for n in NM if any(n.startswith(a) for a in ns)]].sum(1)
        hand=grpw('hand','index','middle','ring','pinky','thumb'); lower=grpw('lowerarm'); upper=grpw('upperarm'); foot=grpw('foot','ball'); head=grpw('head','neck'); calf=grpw('calf')
        ap=lambda p: np.maximum(*[((p-j('upperarm_'+q))@nrm(j('upperarm_'+q,1)-j('upperarm_'+q)))/np.linalg.norm(j('upperarm_'+q,1)-j('upperarm_'+q))+np.where((p[:,0]>0)==(q=='l'),0,-99) for q in 'lr'])
        s.ap=ap; AW=[IX[n] for n in NM if n.startswith(('upperarm','lowerarm','hand','index','middle','ring','pinky','thumb'))]; s.aw=lambda p,w: np.where(w[:,AW].sum(1)>.45,ap(p),np.minimum(ap(p),-.01)); tight=FG==1; sk=FG==0; zw=j('spine_01')[2]+.035; zk=j('calf_l')[2]; fa=np.where(grpw('upperarm','lowerarm','hand','index','middle','ring','pinky','thumb')>.45,ap(fc),-1); armf=(upper+lower+hand)>.5
        if kit=='player': sleeve=.62
        else: sleeve=9
        cut=lambda m: subset(V,m)
        # --- skin (forearms, neck, face), gloves
        up=np.array([0,0,1.]); zpl=lambda z,ok=lambda p:True: (np.array([0,0,z]),up,ok); arpl=[(j('upperarm_'+q)+(j('upperarm_'+q,1)-j('upperarm_'+q))*sleeve,nrm(j('upperarm_'+q,1)-j('upperarm_'+q)),(lambda p,q=q:(p[0]>0)==(q=='l') and abs(p[0])>.20*scale/.93)) for q in 'lr'] if kit=='player' else []
        def add(tag,used_f,infl,lv,fn=None,mat=None,planes=()):
            u,f=used_f; v=V[u].copy(); v=snap(v,f,planes); n=normals(v,f); v+=n*infl; w=WT[u]
            if lv: v,f,w=subdiv(v,f,w,lv)
            if fn: v=fn(v,normals(v,f),w)
            s.parts.append((tag,Rest(v,f,w),mat))
        if kit=='player':
            add('skin',cut(sk&(((lower+upper>.5)&(fa>.42)&(hand<.75))|((head>.5)))),0,1,None,'skin')
            add('glove',cut(sk&(hand>.42)),.0022,1,None,'glove')
        else: add('skin',cut(sk&((hand>.5)|(head>.5)|((lower>.4)&(fa>1.6)))),0,1,None,'skin')
        # --- jersey
        shl,shr=j('upperarm_l'),j('upperarm_r'); chz=j('spine_03')[2]+.10
        def jersey(v,n,w):
            a=s.aw(v,w); arm=np.clip(sm(.05,.35,a),0,1); tor=1-arm; h=v[:,2]
            if kit=='player':
                for q in(shl,shr):
                    c=q+np.array([math.copysign(.005,q[0]),-.005,.030]); d=np.linalg.norm((v-c)/np.array([.135,.150,.115]),axis=1); v=v+nrm(v-(c-np.array([math.copysign(.03,q[0]),0,.08])))*(.058*np.exp(-(d**2.4)*.75))[:,None]
                cap=np.exp(-((h-chz-.05)/.135)**2)*tor*np.clip(1-np.abs(v[:,0])/.32,0,1)**.4; v=v+np.stack([0*h,np.where(n[:,1]<0,-.062,.050)*cap,.0*h],1)
                loose=.016*np.clip((chz-.10-h)/.12,0,1)*tor*np.clip((h-zw)/.10,0,1); v=v+n*(.007+loose+.016*arm*np.clip(a/.55,0,1))[:,None]
            else: v=v+n*((.011+.010*arm+.012*np.exp(-((h-zw-.09)/.06)**2)*tor)*np.where(arm>.5,1,sm(zw-.01,zw+.05,h)))[:,None]
            dv=np.array([.25,0,1.]); fo=folds(v,dv,24 if kit=='player' else 30,seed); amp=(.0150 if kit=='player' else .0095)*(1-.75*np.exp(-((h-chz-.12)/.13)**2)*(kit=='player'))*(.55+.45*sm(-.3,.6,fbm(v,5,seed+9)))
            return v+n*((fo-.25)*amp*1.6*np.where(arm>.5,1,sm(zw-.01,zw+.05,h)))[:,None]
        add('jersey',cut(tight&(fc[:,2]>zw-.03)&(head<.55)&(fa<sleeve)&((fa<1.93))&~((calf+foot)>.5)&((~armf)|True)&((fc[:,2]>zw-.03)|armf)),.002,2,jersey,'jersey',[zpl(zw-.03,lambda p:p[2]<zw+.06)]+arpl)
        # --- pants, socks
        def pants(v,n,w):
            h=v[:,2]; th=np.zeros(len(v))
            for q in 'lr':
                a,b=j('thigh_'+q),j('calf_'+q); mid=a*.52+b*.48; side=(v[:,0]>0)==(q=='l')
                if kit=='player': th+=side*(.016*sm(.60,.40,np.linalg.norm((v-mid-np.array([0,-.09,0]))/np.array([.17,.17,.26]),axis=1))+.013*sm(.55,.35,np.linalg.norm((v-b-np.array([0,-.06,.01]))/np.array([.14,.16,.17]),axis=1)))*(n[:,1]<.1)
            fo=folds(v,np.array([1.,.2,.15]),34,seed+3); near=np.exp(-((h-zk-.05)/.07)**2)+np.exp(-((h-j('thigh_l')[2])/.08)**2); 
            base=.0035 if kit=='player' else .012+.012*np.clip((j('thigh_l')[2]-h)/.8,0,1)
            hem=.009*np.exp(-((h-zk+.04)/.03)**2) if kit=='player' else 0
            return v+n*(base+hem+th+(fo-.2)*(.0035+.0075*near)*(1-.8*np.exp(-((h-zk+.045)/.03)**2) if kit=='player' else 1.7*(1-.85*np.exp(-((h-zw)/.05)**2))))[:,None]
        legz=zk-.055 if kit=='player' else s.zf+.045
        add('pants',cut(tight&~armf&(fc[:,2]<zw+.015)&(fc[:,2]>legz)&(foot<.6)),.001,2,pants,'pants',[zpl(zw+.012,lambda p:p[2]>zw-.07),zpl(legz,lambda p:p[2]<legz+.08)])
        if kit=='player': add('sock',cut(tight&~armf&(fc[:,2]<zk-.035)&(fc[:,2]>s.zf+.080)&~((fc[:,1]<j('foot_l')[1]-.058)&(fc[:,2]<s.zf+.125))&((calf+foot)>.5)),.002,1,None,'sock',[zpl(s.zf+.078,lambda p:p[2]<s.zf+.12),zpl(zk-.02,lambda p:p[2]>zk-.10)])
        s.objs={}; s.zw,s.zk,s.chz=zw,zk,chz
        for tag,R,mt in s.parts:
            me=bpy.data.meshes.new(name+tag); me.from_pydata(R.v.tolist(),[],R.f); me.polygons.foreach_set('use_smooth',[True]*len(R.f)); o=bpy.data.objects.new(name+tag,me); s.coll.objects.link(o); s.objs[tag]=o; me.materials.append(mats[mt]); s._uv(tag,R,me)
            if tag in('jersey','pants'): k=o.modifiers.new('th','SOLIDIFY'); k.thickness=.0022; k.offset=-1
        s.rig={}; 
    def _uv(s,tag,R,me):
        """uv0 = flat front/back projection of the rest pose (back shifted by +2 in u); uv1 = (arm length param, height)"""
        n=normals(R.v,R.f); li=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',li); fn=np.repeat([n[list(f)].mean(0)[1]>0 for f in R.f],[len(f) for f in R.f]); v=R.v; zc=s.chz
        u0=np.stack([np.where(fn,-v[li,0],v[li,0])/.5+.5+2*fn,(v[li,2]-zc-.115)/.5+.5],1).astype(np.float32); a=s.aw(v,R.w); u1=np.stack([a[li],v[li,2]-s.zf],1).astype(np.float32)
        for nme,u in(('flat',u0),('arm',u1)): l=me.uv_layers.new(name=nme); l.data.foreach_set('uv',u.ravel())
    def solve(s,P):
        """P: {'root':(x,y,z), 'rootR':3x3, bone:(dx,dy,dz) world direction | ('r',3x3 local extra rotation) , 'tw':{bone:angle}}"""
        n=len(NM); G=np.zeros((n,3,3)); H=np.zeros((n,3)); tw=P.get('tw',{})
        for i,b in enumerate(NM):
            p=PAR[i]; h,t=s.J[i]; 
            if p<0: G0=np.array(P.get('rootR',np.eye(3)),float); H[i]=np.array(P.get('root',h),float)
            else: G0=G[p]; H[i]=H[p]+G[p]@(h-s.J[p,0])
            if b in P:
                q=P[b]
                if isinstance(q,tuple) and len(q)==2 and isinstance(q[0],str): G0=G0@q[1]
                else: G0=rot_between(G0@(t-h),np.array(q,float))@G0
            if b in tw: G0=axrot(G0@(t-h),tw[b])@G0
            G[i]=G0
        s.G,s.H=G,H; return G,H
    def tip(s,b): i=IX[b]; return s.H[i]+s.G[i]@(s.J[i,1]-s.J[i,0])
    def frame(s,b): i=IX[b]; return Matrix([(*r,x) for r,x in zip(s.G[i].tolist(),s.H[i].tolist())]+[(0,0,0,1)])
    def pose(s,P):
        G,H=s.solve(P); T=H-np.einsum('bij,bj->bi',G,s.J[:,0])
        for tag,R,mt in s.parts:
            v=np.einsum('vb,bij,vj->vi',R.w,G,R.v,optimize=True)+R.w@T; me=s.objs[tag].data; me.vertices.foreach_set('co',v.astype(np.float32).ravel()); me.update()
        for b,(o,off) in s.rig.items(): o.matrix_world=s.frame(b.split('#')[0])@off
    def attach(s,bone,o,off=None,key=''): s.rig[bone+'#'+key]=(o,off or Matrix())
def ik(a,l1,l2,target,pole):
    """two-bone solve: directions of upper and lower bone"""
    a,t,p=[np.array(x,float) for x in(a,target,pole)]; d=t-a; L=min(np.linalg.norm(d),(l1+l2)*.9995); u=nrm(d); x=(l1*l1-l2*l2+L*L)/(2*L); h=math.sqrt(max(0,l1*l1-x*x)); q=p-u*(p@u); k=a+u*x+nrm(q)*h; return k-a,(a+u*L)-k
FINGERS=('index','middle','ring','pinky')
def curl(P,side,amt,s,spread=0.,thumb=.35):
    """bend fingers about the knuckle axis; amt radians per joint"""
    i=IX['hand_'+side]; ax=nrm(s.J[IX['index_01_'+side],0]-s.J[IX['pinky_01_'+side],0]); sg=1 if side=='l' else 1
    hd=nrm(s.J[i,1]-s.J[i,0]); pal=nrm(np.cross(ax,hd)); pal=pal if pal[2]<0 or True else -pal
    dn=np.array([0,0,-1.]); s_=1 if (np.cross(ax,hd)@s.palm(side))>0 else -1
    for k,f in enumerate(FINGERS):
        for q in(1,2,3): P[f'{f}_0{q}_{side}']=('r',axrot(ax,s_*amt*(1.15 if q==2 else .8))@(axrot(s.palm(side),spread*(1.5-k)*(.10)) if q==1 else np.eye(3)))
    for q in(1,2,3): P[f'thumb_0{q}_{side}']=('r',axrot(hd,s_*thumb*(.4 if q>1 else .7))) 
    return P
def palm(s,side):
    if side=="r": q=palm(s,"l"); return np.array([-q[0],q[1],q[2]])
    h=s.J[IX['hand_'+side],0]; i=s.J[IX['index_01_'+side],0]; p=s.J[IX['pinky_01_'+side],0]; n=nrm(np.cross(i-h,p-h)); th=s.J[IX['thumb_03_'+side],1]; return n if n@(th-(i+p+h)/3)>0 else -n
Person.palm=palm
