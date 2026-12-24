"""state(t): the whole 3D timeline as one continuous camera path around one hoop. t = final video seconds."""
from hoop import *
FPS=24
def cr(keys,t):                                         # Catmull-Rom through (t, *values)
    if t<=keys[0][0]: return keys[0][1:]
    if t>=keys[-1][0]: return keys[-1][1:]
    i=max(k for k in range(len(keys)-1) if keys[k][0]<=t); a,b=keys[i],keys[i+1]; p=keys[max(0,i-1)]; n=keys[min(len(keys)-1,i+2)]; h=b[0]-a[0]; u=(t-a[0])/h
    out=[]
    for j in range(1,len(a)):
        d1=(b[j]-a[j])/h; d0=(a[j]-p[j])/(a[0]-p[0]) if p is not a else d1; d2=(n[j]-b[j])/(n[0]-b[0]) if n is not b else d1
        m0=0 if d0*d1<=0 else 2*d0*d1/(d0+d1); m1=0 if d1*d2<=0 else 2*d1*d2/(d1+d2)     # monotone: no overshoot
        out.append((2*u**3-3*u*u+1)*a[j]+(u**3-2*u*u+u)*h*m0+(-2*u**3+3*u*u)*b[j]+(u**3-u*u)*h*m1)
    return out
LV=(.2506,.1332,-.032); CC=tuple(CP)
#      t     px    py    pz      tx    ty    tz    lens  fstop
MAIN=[(0.0,  .05,-1.95,-.40,   0,.03,.14,   34,5),
 (1.5,  .10,-1.42,-.44,   0,.02,-.03,  34,5),
 (3.1,  .22,-1.50,-.42,   0,.03,-.02,  34,5),
 (5.0,  1.5,-4.6,-1.1,    0,.1,.12,    33,6),
 (6.2,  1.75,-5.0,-1.2,   0,.1,.12,    33,6),
 (8.3,  .352,.005,-.052,  LV[0]-.022,LV[1]-.012,LV[2]-.016, 29,13),
 (11.8, .338,.030,-.054,  LV[0]-.020,LV[1]-.012,LV[2]-.018, 29,13),
 (13.1, .400,-.030,-.060, .205,.112,-.060, 23,9),
 (15.1, .350,.000,-.062,  LV[0]-.026,LV[1]-.014,LV[2]-.022, 28,13),
 (16.3, 1.0,-.32,.08,     .30,.25,.08,  29,8),
 (17.4, 1.45,.36,.30,     .42,.39,.28,  29,8),
 (18.6, 1.10,.95,.42,     CC[0],CC[1],CC[2], 31,8),
 (19.8, .64,.60,.375,     CC[0]-.003,CC[1],CC[2]-.004, 33,10),
 (21.0, .63,.59,.37,      CC[0]-.006,CC[1],CC[2]-.004, 33,10),
 (21.75,.95,1.10,.42,     .27,.36,.31,  25,7),
 (24.2, .92,1.04,.41,     .275,.37,.31, 25,7),
 (25.6, .68,.72,.385,     CC[0]-.02,CC[1],CC[2], 31,9),
 (26.9, .92,1.12,.46,     .19,.30,.17,  25,7),
 (30.3, .88,1.04,.45,     .19,.30,.17,  25,7),
 (31.7, .62,.98,1.22,     .02,.30,.95,  28,7),
 (32.7, .25,.56,1.34,     .03,.20,.90,   26,9),
 (34.95,.21,.51,1.37,     .03,.17,.86,   26,9)]
SW=[(.80,.34,3.6),(4.95,.62,3.6),(13.1,.26,3.6)]        # (video time ball crosses the rim, slow-mo, speed)
DK=[(27.75,.50,8.5),(29.80,.50,8.5)]
BK=21.95; BSL=.34
def ripple(t,t0,dist,dur,ix,iz,amp):
    u=(t-t0)/dur
    if 0<=u<2.3: RIP.outputs[0].default_value=dist*u; RAMP.outputs[0].default_value=amp*math.exp(-u*1.5); IX.outputs[0].default_value=ix; IZ.outputs[0].default_value=iz
def state(t):
    rest(); CMAP.inputs['Location'].default_value=(t*.03,.01*t,-t*.05)
    if t>=41: return inserts(t)
    if 39.7<=t<41: return inserts(t)
    p=cr(MAIN,t); foc=None; look(p[0:3],p[3:6],p[6],foc,p[7])
    for t0,sl,vz in SW:
        s=(t-t0)*sl
        if -.44<s<.85: set_swish_(s,vz)
    for t0,sl,vz in DK:
        s=(t-t0)*sl
        if -.12<s<.40: set_swish_(s,vz)
        k=t-t0
        if 0<=k<2.0:
            RIM.rotation_euler=(math.radians(9)*math.exp(-k*3.2)*math.cos(k*17)*min(1,k*14),0,0); shake(k,.011,5.5,1.9); ripple(t,t0,.57,.45,0,0,1.5)
    if BK-1.0<t<26.0:
        s=(t-BK)*(BSL if t<BK else .24); 
        if s<.62: set_bank(s)
        k=t-BK
        if k>=0: shake(k,.0045,4.2,1.1); ripple(t,BK,.372,1.0,.10,.36,1.6)
    if 31.0<t<35: 
        h=abs(math.sin((t-31.0)*math.pi/.78))*(1.0); BALL.location=(-.62,-1.05,-3.05+BALL_R+h); BALL.rotation_euler=(t*3,0,.4)
def set_swish_(s,vz):
    global VZ; p=swish_ball(s,vz); BALL.location=p; BALL.rotation_euler=(-s*9,.35,.25); sx=EX[vz]
    net_state(p.z,p.y,s-sx if s>=sx else None,-.04<s<sx+.03); LAV.rotation_euler=(.05*math.sin(max(0,s)*70)*math.exp(-max(0,s)*9)*(s>0),0,LAV_A)
def ex(vz):
    s=0
    while swish_ball(s,vz).z>-(NL+.024+BALL_R*.55): s+=.001
    return s
EX={3.6:ex(3.6),8.5:ex(8.5)}
def inserts(t):
    if t<41:                                            # "the shot goes up"
        s=lerp(-.86,-.13,(t-39.75)/1.2); BALL.location=(0,1.9*s,-2.6*s-4.9*s*s); BALL.rotation_euler=(s*11,.3,.2); look((2.75,-1.25,-.65),(0,-.42,.02),25,fst=8)
    else:                                               # the swish itself, from under the net
        s=(t-42.0)*.24
        look((.30-.03*(t-41.5),-.72,-.80),(0,.0,-.10),33,fst=6); set_swish_(s,3.6)
def frames3d(): return [n for n in range(int(43.35*FPS)) if n/FPS<34.95 or 39.75<=n/FPS<40.92 or 41.55<=n/FPS<43.35]
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='prev':
        sc.render.resolution_percentage=int(os.environ.get('PCT','30')); 
        for x in sys.argv[2].split(','):
            state(float(x)); sc.render.filepath=f'/tmp/hb/pv/{float(x):06.2f}.jpg'; bpy.ops.render.render(write_still=True); print('P',x,flush=True)
    elif mode=='chunk':
        i,n=int(sys.argv[2]),int(sys.argv[3]); out=os.environ['OUT_DIR']; os.makedirs(out,exist_ok=True); import time
        for q in frames3d()[i::n]:
            t0=time.time(); state(q/FPS); sc.render.filepath=f'{out}/f{q:05d}.jpg'; bpy.ops.render.render(write_still=True); print(q,round(time.time()-t0,1),flush=True)
    elif mode=='labels':
        J={}
        for q in frames3d():
            state(q/FPS); C.view_layer.update(); J[q]={n:[*world_to_camera_view(sc,CAM,o.matrix_world.translation)][:3] for n,o in(('lav',LAV),('contact',CM),('shotgun',SG))}
        json.dump(J,open('labels.json','w'))
