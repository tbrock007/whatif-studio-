"""state(t) for the roll-out field, final video seconds."""
from field import *
FPS=24; V=.0559                                         # real tray speed: 11 ft/min
def cr(keys,t):
    if t<=keys[0][0]: return keys[0][1:]
    if t>=keys[-1][0]: return keys[-1][1:]
    i=max(k for k in range(len(keys)-1) if keys[k][0]<=t); a,b=keys[i],keys[i+1]; p=keys[max(0,i-1)]; n=keys[min(len(keys)-1,i+2)]; h=b[0]-a[0]; u=(t-a[0])/h; out=[]
    for j in range(1,len(a)):
        d1=(b[j]-a[j])/h; d0=(a[j]-p[j])/(a[0]-p[0]) if p is not a else d1; d2=(n[j]-b[j])/(n[0]-b[0]) if n is not b else d1
        m0=0 if d0*d1<=0 else 2*d0*d1/(d0+d1); m1=0 if d1*d2<=0 else 2*d1*d2/(d1+d2); out.append((2*u**3-3*u*u+1)*a[j]+(u**3-2*u*u+u)*h*m0+(-2*u**3+3*u*u)*b[j]+(u**3-u*u)*h*m1)
    return out
#   t     px   py   pz     tx   ty   tz    lens fst
MAIN=[(0.0, 1.66,-2.10,-.62, 1.52,.2,-.60, 24,6),
 (2.3, 1.60,-1.85,-.60,  1.51,.2,-.58, 24,6),
 (3.9, 1.52,-.40,.16,    1.50,.04,.02, 26,6),
 (5.0, 1.515,-.150,.040, 1.50,.05,.022, 28,8),
 (7.7, 1.485,-.140,.036, 1.495,.05,.024, 28,8),
 (9.2, 1.485,-.170,.030, 1.50,.05,.060, 24,8),
 (11.7,1.49,-.185,.030,  1.50,.05,.058, 24,8),
 (13.2,1.50,-.52,-.05,   1.50,0,-.055, 28,8),
 (15.6,1.51,-.48,-.075,  1.505,0,-.085, 28,8),
 (17.4,1.50,-.50,-.135,  1.50,0,-.155, 28,8),
 (19.3,1.30,-.50,-.225,  1.275,0,-.235, 28,8),
 (21.4,1.42,-.95,-.36,   1.46,0,-.40, 27,8),
 (22.9,1.60,-1.45,-.70,  1.60,.2,-.80, 27,8),
 (24.0,2.35,-.95,-.98,   1.95,.42,-1.10, 26,9),
 (24.75,2.10,-.80,-1.04,  1.72,.42,-1.16, 27,9)]
def ride(p,d): look((p[0]+d,p[1],p[2]),(p[3]+d,p[4],p[5]),p[6],p[7])
def state(t):
    if 24.7<=t<28.3:                                    # all 540, lit row by row as he says the number
        mode('grid'); p=cr([(24.7,-6.6,-61.2,-.55,-5.0,-52,-1.0,24,8),(25.9,-7.6,-63.5,1.2,-3.6,-46,-1.0,24,11),(28.3,-9.5,-77,15.5,-1.0,-26,-1.0,24,16)],t); look(p[0:3],p[3:6],p[6],p[7]); fr_=-60+126*ease((t-24.75)/2.75)
        for ob in GW: dy=fr_-ob.location.y; e=S(dy/3.)*(1.1+3.2*math.exp(-max(0,dy)/9.)); ob.color=(1,1,1,e*.42)
    elif t<28.3:
        mode('night'); d=V*t; roll(d); water(t,1 if 13.5<t<22.5 else 0); ride(cr(MAIN,t),d)
        k=1-.62*ease((t-9.6)/1.8)*(1-ease((t-12.6)/1.2)); KEY.data.energy*=k; RIML.data.energy*=k      # "can't get enough sun"
        k2=1-.75*ease((t-3.2)/1.2)*(1-ease((t-20.5)/1.2)); FILL.data.energy*=k2
    elif t<30.4:                                        # the field is a train: low, in front of it, first light
        u=(t-28.3)/2.1; mode('wide',.26+.05*u); WT.location=(0,24-3.*u,0); look((-62+3*u,-104+2*u,17+1.5*u),(3,-14,3),25,16)
    elif t<35.95:
        mode('night'); d=V*(t-30.4)+.05; roll(d); water(0,0); p=cr([(30.4,5.35,-1.55,-.62,4.62,.1,-.92,30,8),(33.4,5.05,-1.15,-.78,4.66,.1,-.96,31,8),(35.95,4.95,-1.02,-.84,4.68,.1,-.97,32,8)],t); ride(p,d)
    elif t<38.75:                                       # nineteen million pounds: the edge slides past overhead
        u=(t-35.95)/2.8; mode('wide',.50+.07*u); people(t); WT.location=(0,6-3.2*u,0); look((-6+2*u,-62,128-5*u),(-6+2*u,-34,0),24,16)
    elif t<41.45:                                       # steel on steel, camera fixed to the ground
        mode('night'); d=V*(t-38.75)+.0; roll(d); water(0,0); look((1.95-.03*(t-38.75),-.62,-1.09),(1.60,.38,-1.115),34,9)
    elif t<44.45:                                       # an hour in three seconds
        u=(t-41.45)/3.0; people(t); k=lerp(.10,.86,ease(u)*.55+u*.45); mode('wide',k); WT.location=(0,lerp(52,-48,ease(u)*.5+u*.5),0); look((lerp(-46,-36,u),lerp(-196,-222,u),lerp(50,72,u)),(2,-22,1),23,16)
    else:
        u=(t-44.45)/1.7; mode('day',lerp(.62,.80,u)); roll(0); water(0,0); SUN.rotation_euler=(-Vector((-.30,.93,.24))).to_track_quat('-Z','Y').to_euler(); SUN.data.energy=15; look((1.50+.025*u,-.085-.01*u,.024),(1.485,.10,.046),22,8)
def frames3d(): return list(range(int(46.1*FPS)))
if __name__=='__main__':
    if sys.argv[1]=='prev':
        sc.render.resolution_percentage=int(os.environ.get('PCT','35')); os.makedirs('/tmp/hb/pv',exist_ok=True)
        for x in sys.argv[2].split(','): state(float(x)); sc.render.filepath=f'/tmp/hb/pv/{float(x):06.2f}.jpg'; bpy.ops.render.render(write_still=True)
    else:
        import time; i,n=int(sys.argv[2]),int(sys.argv[3]); out=os.environ['OUT_DIR']; os.makedirs(out,exist_ok=True)
        fl=os.environ.get('FRAMES','').strip(); todo=frames3d()
        if fl: todo=[k for r_ in fl.split(',') for k in range(int(r_.split('-')[0]),int(r_.split('-')[-1])+1)]; sc.render.use_persistent_data=False   # redo list: fully rebuilt every frame
        for q in todo[i::n]: t0=time.time(); state(q/FPS); sc.render.filepath=f'{out}/f{q:05d}.jpg'; bpy.ops.render.render(write_still=True); print(q,round(time.time()-t0,1),flush=True)
