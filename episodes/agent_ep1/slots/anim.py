"""anim.py chunk i n  (render machines) | anim.py prev out frames : painted frames of the slot scene"""
import sys,os,time,subprocess; ARGS=sys.argv[1:]
try: import cv2,OpenEXR,scipy
except ImportError: subprocess.run([sys.executable,'-m','pip','install','-q','opencv-python-headless','OpenEXR','scipy'],check=True)
sys.argv=['x','none']; from scene import *
import OpenEXR; sys.path.insert(0,A0+'/../../studio/paint'); import painter
_g=open(os.path.dirname(os.path.abspath(__file__))+'/../../agent_gag1/paint.py').read(); W,H=540,960; S0=int(os.environ.get('SPP','14'))
src=open(A0+'/shot.py').read(); a=src.index("W,H=540,960"); b=src.index("def anchors("); sys.argv=['x','none']; exec(src[a:b])
a=_g.index("OB=[o for o in COLL"); b=_g.index("CUTS="); exec(_g[a:b])
KEY=[o for o in COLL.objects if o.type=='LIGHT'][0]; light('SPOT',(11,1.2,7.2),(.4,-.3,0),9000,(1,.80,.60)).data.spot_size=1.2
FILL=light('AREA',(0,0,3),(0,0,1),60,(1,.86,.72),1.2)
def lights(ts):                                                        # key rides with the camera, always over its left shoulder
    k,q,w=clock(ts); c=np.array(CAM.location); M=np.array(CAM.matrix_world)[:3,:3]; d=[2.0,2.6,1.2,1.9,1.5,3.6,3.8,4.0,1.7,1.1,5.0][k]; tgt=c-M[:,2]*d; tgt[2]=max(.5,min(1.5,tgt[2])); L_=tgt+M[:,2]*d*.75-M[:,0]*d*.55; L_[2]=min(4.6,tgt[2]+d*.62)
    e=[230,330,90,200,110,420,470,480,190,95,520][k]*1.05
    for o,p,E_ in((KEY,L_,e),(FILL,c+M[:,0]*.5+[0,0,.5],e*.13)): o.location=p; o.rotation_euler=(Vector(tgt)-Vector(p)).to_track_quat('-Z','Y').to_euler(); o.data.energy=E_
def paint_frame(q,path,cur=[None,None]):
    ts=q/FPS; k=clock(ts)[0]; r=sc.render; r.engine='CYCLES'
    if cur[0]!=k: mid=CUT[k]+(CUT[k+1]-CUT[k])*[.5,.7,.5,.5,.6,.75,.6,.6,.4,.5,.5][k]; pose_all(mid); cur[1]=anchors(); cur[0]=k
    pose_all(ts); lights(ts); bpy.context.view_layer.update(); r.resolution_x,r.resolution_y=W,H; cy.samples=S0; cy.max_bounces=2; D=guides(); r.resolution_x,r.resolution_y=2*W,2*H; cy.samples=1; cy.max_bounces=0; Fm=guides(True); D.update(idF=Fm['id'],albF=Fm['alb'],emF=Fm['em'])
    A_=place(cur[1]); x,y,d,z=project(A_); D.update(A=A_,x=x,y=y,d=d,zc=z,view=np.array(CAM.matrix_world)[:3,:3]); painter.cv2.imwrite(path,painter.finish(painter.paint(D))[...,::-1],[1,96])
if __name__=='__main__':
    if ARGS[0]=='prev': out=ARGS[1]; fr=eval(ARGS[2]); nm='{:03d}.jpg'
    else:
        i,n=int(ARGS[1]),int(ARGS[2]); out=os.environ['OUT_DIR']; fr=list(range(NF)); nm='f{:05d}.jpg'; f=os.environ.get('FRAMES','').strip()
        if f: ok={q for p in f.split(',') for q in range(int(p.split('-')[0]),int(p.split('-')[-1])+1)}; fr=[q for q in fr if q in ok]
        fr=[fr[j] for j in np.array_split(np.arange(len(fr)),n)[i]]
    os.makedirs(out,exist_ok=True)
    for q in fr: t0=time.time(); paint_frame(q,os.path.join(out,nm.format(q))); print('P',q,round(time.time()-t0,1),flush=True)
