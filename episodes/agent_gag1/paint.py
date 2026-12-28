"""paint.py outdir frames : the gag, painted. Brush anchors are tied to mesh triangles, so strokes bend with the bodies"""
import sys,time; ARGS=sys.argv[1:]; sys.argv=['x','none','[]']
from gag import *
import OpenEXR
sys.path.insert(0,A0+'/../../studio/paint'); import painter
W,H=540,960
src=open(A0+'/shot.py').read(); a=src.index("W,H=540,960"); b=src.index("def anchors("); exec(src[a:b])          # same guide passes as the mock art
S0=int(os.environ.get('SPP','14'))
OB=[o for o in COLL.objects if o.type=='MESH']; TOPO={}
def coords(o):
    me=TOPO[o.name][1]; n=len(me.vertices); c=np.empty(n*3,np.float32); me.vertices.foreach_get('co',c); M=np.array(o.matrix_world); return c.reshape(-1,3)@M[:3,:3].T+M[:3,3]
dg=bpy.context.evaluated_depsgraph_get()
for o in OB:
    me=o.data
    if o.modifiers: me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
    me.calc_loop_triangles(); t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',t); TOPO[o.name]=(t.reshape(-1,3).copy(),me)
def anchors(dens=1.):
    rng=np.random.default_rng(1); cp=np.array(CAM.location); fw=np.array(CAM.matrix_world)[:3,2]*-1; L_=[]
    for k,o in enumerate(OB):
        T=TOPO[o.name][0]; X=coords(o)[T]; ar=np.linalg.norm(np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]),axis=1)/2; c=X.mean(1)-cp; d=np.linalg.norm(c,axis=1); fr=(c@fw)/np.maximum(d,1e-6); w=ar/np.maximum(d,.5)**2*np.where(fr>.25,1.,.05); f=o.get('fine',0)
        if w.sum()<=0: continue
        zoom=(cam.lens/23)**2; N=int(min(90000,w.sum()*dens*42000*zoom*(1+1.2*f)))+4; i=rng.choice(len(T),N,p=w/w.sum()); a,b=rng.random((2,N)); s=np.sqrt(a); L_.append((o,i,np.stack([1-s,s*(1-b),s*b],1).astype(np.float32),np.column_stack([np.full(N,o.pass_index),np.full(N,f),np.full(N,o.get('sky',0)),rng.random((N,4))]).astype(np.float32)))
    return L_
def place(L_): return np.concatenate([np.column_stack([(coords(o)[TOPO[o.name][0]][i]*b[...,None]).sum(1),e]) for o,i,b,e in L_]).astype(np.float32)
def project(A):
    M=np.array(CAM.matrix_world.inverted()); p=A[:,:3]@M[:3,:3].T+M[:3,3]; z=-p[:,2]; f=cam.lens/36*H; zz=np.where(abs(z)<1e-3,1e-3,z); return W/2+p[:,0]/zz*f,H/2-p[:,1]/zz*f,np.linalg.norm(p,axis=1),z
CUTS=[0,T_CHIP,F,T_CUT,END]; REF=[1.45,2.0,2.95,4.3]
def shot(t): return max(i for i in range(4) if t>=CUTS[i]-1e-6)
def lights(k):                                                         # each angle gets its own warm key, like the mock art
    K=[((-2.4,-2.6,2.9),(.7,-.5,1.1),300),((-1.6,-2.8,2.4),(-.1,-.6,.3),230),((-1.2,-4.2,4.0),(.6,-.3,1.3),420),((-2.7,-2.4,2.9),(-.1,-.5,1.3),230)][k]
    KEY.location=K[0]; KEY.rotation_euler=(Vector(K[1])-Vector(K[0])).to_track_quat('-Z','Y').to_euler(); KEY.data.energy=K[2]
KEY=[o for o in COLL.objects if o.type=='LIGHT'][0]
light('SPOT',(11,1.2,7.2),(.4,-.3,0),9000,(1,.80,.60)).data.spot_size=1.2
if __name__=='__main__':
    out=ARGS[0]; os.makedirs(out,exist_ok=True); r=sc.render; r.engine='CYCLES'; cur=None
    for q in (range(int(END*FPS)) if ARGS[1]=='all' else eval(ARGS[1])):
        t=q/FPS; k=shot(t); t0=time.time()
        if os.path.exists(f'{out}/{q:03d}.jpg'): continue
        if k!=cur: pose_all(REF[k]); lights(k); AN=anchors(); cur=k; print('anchors',sum(len(x[1]) for x in AN),flush=True)
        pose_all(t); r.resolution_x,r.resolution_y=W,H; cy.samples=S0; cy.max_bounces=2; D=guides(); r.resolution_x,r.resolution_y=2*W,2*H; cy.samples=1; cy.max_bounces=0; Fm=guides(True); D.update(idF=Fm['id'],albF=Fm['alb'],emF=Fm['em'])
        A=place(AN); x,y,d,z=project(A); D.update(A=A,x=x,y=y,d=d,zc=z,view=np.array(CAM.matrix_world)[:3,:3]); painter.cv2.imwrite(f'{out}/{q:03d}.jpg',painter.finish(painter.paint(D))[...,::-1],[1,96]); print('P',q,round(time.time()-t0,1),flush=True)
