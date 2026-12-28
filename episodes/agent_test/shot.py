"""shot.py out.npz : cheap guide passes + brush anchors that live on the surfaces"""
import sys,os,time; from world import *
import OpenEXR
W,H=540,960; sc.render.engine='CYCLES'; cy=sc.cycles; cy.samples=int(os.environ.get('SPP','24')); cy.use_denoising=False; cy.max_bounces=2; cy.diffuse_bounces=1; sc.render.resolution_x,sc.render.resolution_y=W,H; sc.view_settings.view_transform='Standard'; cy.use_adaptive_sampling=False; cy.pixel_filter_type='BOX'; cy.filter_width=1.
v=sc.view_layers[0]; v.use_pass_diffuse_color=v.use_pass_diffuse_direct=v.use_pass_diffuse_indirect=v.use_pass_emit=v.use_pass_normal=v.use_pass_z=v.use_pass_object_index=True
im=sc.render.image_settings
try: im.media_type='MULTI_LAYER_IMAGE'
except Exception: pass
im.file_format='OPEN_EXR_MULTILAYER'; im.color_depth='32'
def guides(ids=False):
    t=time.time(); sc.render.filepath='/tmp/g.exr'; bpy.ops.render.render(write_still=True); print('render s',round(time.time()-t,1))
    f=OpenEXR.File('/tmp/g.exr',separate_channels=True); C=f.parts[0].channels; 
    if len(f.parts)>1:
        C={}
        for p in f.parts: C.update(p.channels)
    K=list(C); 
    def g(*n):
        for k in K:
            if any(k.endswith(x) for x in n): return np.array(C[k].pixels,np.float32)
        raise KeyError((n,K))
    def rgb(n): return np.dstack([g(f'{n}.{c}') for c in 'RGB'])
    names={'alb':('Diffuse Color','DiffCol'),'dir':('Diffuse Direct','DiffDir'),'ind':('Diffuse Indirect','DiffInd'),'em':('Emission','Emit')}; D={}
    for k,ns in names.items():
        for n in ns:
            try: D[k]=rgb(n); break
            except KeyError: pass
        else: print(K); raise SystemExit(k)
    if ids: return dict(id=g('IndexOB.X','Object Index.X','Object Index.V'),alb=D['alb'],em=D['em'])
    D['nor']=np.dstack([g(f'Normal.{c}') for c in 'XYZ']); D['z']=g('Depth.Z','Depth.V','Z.Z'); D['id']=g('IndexOB.X','Object Index.X','Object Index.V'); return D
def anchors(dens=1.):
    from bpy_extras.object_utils import world_to_camera_view
    dg=bpy.context.evaluated_depsgraph_get(); rng=np.random.default_rng(1); O=[]; cp=np.array(CAM.location)
    for o in COLL.objects:
        if o.type!='MESH': continue
        e=o.evaluated_get(dg); me=e.to_mesh(); me.calc_loop_triangles(); n=len(me.vertices); co=np.empty(n*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); M=np.array(e.matrix_world); co=co@M[:3,:3].T+M[:3,3]
        tr=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',tr); T=co[tr.reshape(-1,3)]; e.to_mesh_clear()
        cr_=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ar=np.linalg.norm(cr_,axis=1)/2; d=np.linalg.norm(T.mean(1)-cp,axis=1); w=ar/np.maximum(d,.5)**2; f=o.get('fine',0)
        N=int(min(60000,w.sum()*dens*42000*(1+1.2*f)))+4; i=rng.choice(len(T),N,p=w/w.sum()); a,b=rng.random((2,N,1)); s=np.sqrt(a); P=T[i,0]*(1-s)+T[i,1]*s*(1-b)+T[i,2]*s*b
        Mi=np.linalg.inv(M); P=P@Mi[:3,:3].T+Mi[:3,3]; O.append(np.column_stack([P,np.full(N,o.pass_index),np.full(N,f),np.full(N,o.get('sky',0)),rng.random((N,4))]))
    return np.concatenate(O).astype(np.float32)
def place(A):
    A=A.copy(); I=A[:,3].astype(int)
    for o in COLL.objects:
        if o.type=='MESH': j=I==o.pass_index; M=np.array(o.matrix_world); A[j,:3]=A[j,:3]@M[:3,:3].T+M[:3,3]
    return A
def project(A):
    M=np.array(CAM.matrix_world.inverted()); p=A[:,:3]@M[:3,:3].T+M[:3,3]; z=-p[:,2]; f=cam.lens/36*H
    return W/2+p[:,0]/z*f,H/2-p[:,1]/z*f,np.linalg.norm(p,axis=1),z
sys.path.insert(0,H0+'/../../studio/paint'); import painter
S0=cy.samples
def frame(t,A,out):
    global W,H
    pose(t); bpy.context.view_layer.update(); r=sc.render; r.resolution_x,r.resolution_y=W,H; cy.samples=S0; cy.max_bounces=2; D=guides(); r.resolution_x,r.resolution_y=2*W,2*H; cy.samples=1; cy.max_bounces=0; F=guides(True); D.update(idF=F['id'],albF=F['alb'],emF=F['em'])
    B=place(A); x,y,d,z=project(B); D.update(A=B,x=x,y=y,d=d,zc=z,view=np.array(CAM.matrix_world)[:3,:3]); painter.cv2.imwrite(out,painter.finish(painter.paint(D))[...,::-1],[1,96])
if __name__=='__main__':
    pose(3.); bpy.context.view_layer.update(); A=anchors(); os.makedirs(sys.argv[1],exist_ok=True)
    for q in eval(sys.argv[2]): t0=time.time(); frame(q/12,A,f'{sys.argv[1]}/{q:03d}.jpg'); print('F',q,round(time.time()-t0,1),flush=True)
