"""rig.py : loads the casino, builds jointed characters (skin weights, arm IK). Guy.set(pose) moves the vertices"""
import os,sys,re,bpy
A0=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../agent_test')
_s=open(A0+'/world.py').read()
def R_(a,b):
    global _s; assert a in _s,a[:80]; _s=_s.replace(a,b)
R_("os.path.dirname(os.path.abspath(__file__))",repr(os.path.abspath(A0)))
R_("m['gl']=gl;","m['gl']=gl; m.diffuse_color=lin(h);")
R_("o['fine']=fine; return o","o['fine']=fine; o['part']=PART[0]; return o"); R_("IDN=[0];","IDN=[0]; PART=['set'];")
R_("casino(); (agent2 if os.environ.get('AGENT','2')=='2' else agent)()","casino()")
R_("cx,cy=1.38,1.55","cx,cy=2.0,1.27"); R_("for sx,p in((-1,[(0,0,.95)","for sx,p in []and((-1,[(0,0,.95)")
R_("m=mat('#ffffff',0,1.0001);","m=mat('#ffffff',0,1.0001); m.diffuse_color=lin('#5AA6EE');")
R_("    # back wall with three arches\n","    PART[0]='wall'\n"); R_("    flat([(-9,-5,6.6)","    PART[0]='set'; flat([(-9,-5,6.6)"); R_("    o=flat([(-10,11,-1.5)","    PART[0]='wall'; o=flat([(-10,11,-1.5)"); R_("    o['sky']=1; o.visible_shadow=False","    o['sky']=1; o.visible_shadow=False; PART[0]='set'")
R_("def agent2():","def agent2(CL):")
R_("    N_=Vector((0,-.016,1.636))","    ball((0,.021,2.0890),(.043,.053,.0078),m_ if q['style']=='buzz' else hr,18,fine=3)  # crown\n    N_=Vector((0,-.016,1.636))")
R_("FACES=dict(\n","FACES=dict(\n G=dict(skin='#EBB795',shade='#B9785F',lip='#A55A55',hair='#5A2E2A',hl='#8A4A3C',style='slick',fuzz='mo',w=.88,h=1.10,nose=1.28,brow=1.1,jaw=.5,gaunt=1.8,age=.8),\n")
R_("J='#4A4759' if BG else '#1F7A62';JD='#2C293A' if BG else '#14523F';BL='#25223F'","J,JD,BL=CL")
R_("    for sx in(-1,1):\n        tube([(sx*.092","    for sx in(-1,1):\n        PART[0]='leg%d'%sx; tube([(sx*.092")
R_("        tube([(sx*.145,.075,.060)","        PART[0]='foot%d'%sx; tube([(sx*.145,.075,.060)")
R_("    loft(TOR,c,40,sub=1)\n    zt=","    PART[0]='torso'; loft(TOR,c,40,sub=1)\n    zt=")
R_("    head(FACE)\n    if BG:","    PART[0]='head'; head(FACE); PART[0]='neck'\n    if BG:")
_i=_s.index("    # ---- arms, still the cufflink"); _j=_s.index("    def hand(p,d,u,sx,Fg,th):"); _k=_s.index("    hand((-.090,-.327"); _e=_s.index("# ---------------------------------------------------------------- casino")
_s=_s[:_i]+'''    for sx in(-1,1):
        S,E,W=[Vector((sx*q[0],q[1],q[2])) for q in ARM(BG)]; PART[0]='arm%d'%sx; r0=[.092,.108,.098,.084,.074,.056] if BG else [.074,.082,.070,.062,.055,.046]
        tube([S+Vector((-sx*.075,0,.030)),S+Vector((sx*.045,0,-.035)),S.lerp(E,.55),E,E.lerp(W,.5),W],r0,c,18,sub=1)
        d=(W-E).normalized(); PART[0]='fore%d'%sx; tube([W-d*.004,W+d*.036],[.050,.047],mat('#1B1728') if BG else w,16,fine=2)
        if BG and sx==-1: tube([W+d*.012,W+d*.034],[.055,.055],mat('#E8A53A'),18,fine=2)
'''+'\n'.join('    '+l if l.strip() else l for l in _s[_j:_k].split('\n'))+'''        hand(W+d*.045,d,(sx,0,.2),-sx,[(.95,.75),(1.,.8),(.95,.85),(.8,.9)],(.070,.034,-.020))
        if not BG and sx==1:                                           # his bottle
            h_=W+d*.115; tn=mat('#2E7D4F'); o_=Vector((0,-1,0)); PQ=[(-.10,.018),(-.04,.018),(.02,.022),(.07,.045),(.10,.050),(.30,.050),(.31,.030)]
            V=[];F=[];n=16
            for f_,r_ in PQ:
                for i in range(n): a=2*math.pi*i/n; V.append(h_+o_*f_+Vector((r_*math.cos(a),0,r_*math.sin(a))))
            for j in range(len(PQ)-1):
                for i in range(n): F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
            cap(V,F,n,len(PQ)); new(V,F,tn,fine=1)
        if BG and sx==1:
            PART[0]='tag'; q=TAGP; tube([q,q+Vector((.004,0,-.05)),q+Vector((0,0,-.085))],[.004,.004,.004],mat(WH),6,fine=2); T=[q+Vector((0,y,z)) for y,z in((-.038,-.08),(.038,-.08),(.038,-.21),(-.038,-.21))]
            for off in(-.004,.004):
                T_=[v+Vector((off*.5,0,0)) for v in T]; flat(T_,mat('#F9C23C'),fine=2)
                for a,b in((.30,.38),(.50,.56),(.66,.72)): g_=lambda u,v:(T_[0].lerp(T_[1],u)).lerp(T_[3].lerp(T_[2],u),v)+Vector((off*.6,0,0)); flat([g_(.2,a),g_(.8,a),g_(.8,b),g_(.2,b)],mat('#D93B36'),fine=2)
    PART[0]='set'
'''+_s[_e:]
def ARM(BG): return ((.300,0,1.440),(.440,0,1.165),(.500,-.02,.880)) if BG else ((.235,0,1.455),(.350,0,1.190),(.405,-.02,.910))
from mathutils import Vector as _V
TAGP=_V((.535,.03,.935))
exec(compile(_s,'world_rig','exec'))
def wrap_wall():                                                      # the same windows, curtains and sky on the side the camera faces
    M=Matrix.Translation((1.15,0,0))@Matrix.Rotation(-math.pi/2,4,'Z')
    for o in [o for o in COLL.objects if o.type=='MESH' and o.get('part')=='wall']:
        c=o.copy(); COLL.objects.link(c); c.matrix_world=M@o.matrix_world; IDN[0]+=1; c.pass_index=IDN[0]; c['part']='set'; c.visible_shadow=o.visible_shadow
sstep=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def Rm(x=0,y=0,z=0): return np.array(Matrix.Rotation(z,3,'Z')@Matrix.Rotation(y,3,'Y')@Matrix.Rotation(x,3,'X'))
def al(a,b):                                                           # shortest rotation a -> b
    return np.array(Vector(a).rotation_difference(Vector(b)).to_matrix())
class Guy:
    def __init__(s,face,CL):
        global FACE; FACE=face; s.BG=bool(FACES[face].get('big')); n0=set(COLL.objects); p0=len(PUP); agent2(CL); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); s.O=[]
        s.S,s.E,s.W=[np.array(q) for q in ARM(s.BG)]
        for o in [o for o in COLL.objects if o not in n0]:             # bake modifiers, keep topology fixed
            e=o.evaluated_get(dg); me=bpy.data.meshes.new_from_object(e); o.modifiers.clear(); o.data=me; n=len(me.vertices); c=np.empty(n*3,np.float32); me.vertices.foreach_get('co',c); c=c.reshape(-1,3); s.O.append((o,c.astype(float),s.weights(o['part'],c)))
        del PUP[p0:]
    B=['pelvis','chest','head','ua-1','fa-1','ua1','fa1','th-1','sh-1','ft-1','th1','sh1','ft1','tag']
    def weights(s,p,c):
        W=np.zeros((len(c),14)); I=s.B.index; x,y,z=c.T
        if p in('torso','neck'):
            ch=sstep(z,.98,1.22); hd=sstep(z,1.585,1.665) if p=='neck' else 0*z; W[:,1]=ch*(1-hd); W[:,2]=hd; r=1-ch; t=(1-sstep(z,.86,.96))*.75; L=sstep(x,-.07,.07); W[:,0]=r*(1-t); W[:,I('th1')]=r*t*L; W[:,I('th-1')]=r*t*(1-L)
        elif p=='head': W[:,2]=1
        elif p=='tag': W[:,13]=1
        else:
            k=p[-2:] if p[-2]=='-' else p[-1]
            if p.startswith('leg'): a=sstep(z,.86,.97); b=1-sstep(z,.46,.60); W[:,0]=a; W[:,I('th'+k)]=(1-a)*(1-b); W[:,I('sh'+k)]=(1-a)*b
            elif p.startswith('foot'): W[:,I('ft'+k)]=1
            elif p.startswith('fore'): W[:,I('fa'+k)]=1
            else:
                g=np.array([int(k),1,1]); S,E,Q=s.S*g,s.E*g,s.W*g; u=(E-S)/np.linalg.norm(E-S); f=(Q-E)/np.linalg.norm(Q-E); a=1-sstep((c-S)@u,-.07,.07); m=(u+f)/np.linalg.norm(u+f); b=sstep((c-E)@m,-.06,.06); W[:,1]=a; W[:,I('ua'+k)]=(1-a)*(1-b); W[:,I('fa'+k)]=(1-a)*b
        return W
    def set(s,P,ground=None,clampz=None):
        """P: pos, yaw, flip, roll, pelvis/chest/head (x,y,z), thL shL ftL.., hands hL hR (rest-space targets), tag"""
        def T(R,h): G=np.eye(4); G[:3,:3]=R; h=np.array(h,float); G[:3,3]=h-R@h; return G
        PV=(0,0,.95); G={}; g0=np.eye(4); 
        root=T(Rm(z=P.get('yaw',0)),(0,0,0))@T(Rm(x=P.get('flip',0),y=P.get('roll',0)),(0,0,P.get('fc',1.0)))
        G['pelvis']=root@T(Rm(*P.get('pelvis',(0,0,0))),PV); G['chest']=G['pelvis']@T(Rm(*P.get('chest',(0,0,0))),(0,0,1.08)); G['head']=G['chest']@T(Rm(*P.get('head',(0,0,0))),(0,.01,1.615))
        for k,sx in(('L',1),('R',-1)):
            n=str(sx); t=P.get('th'+k,(0,0,0)); G['th'+n]=G['pelvis']@T(Rm(*t),(sx*.092,0,.93)); G['sh'+n]=G['th'+n]@T(Rm(x=P.get('sh'+k,0)),(sx*.117,-.015,.53)); G['ft'+n]=G['sh'+n]@T(Rm(x=P.get('ft'+k,0)),(sx*.145,.01,.09))
            g=np.array([sx,1,1]); S,E,W=s.S*g,s.E*g,s.W*g; q=np.array(P['h'+k],float)*g; a,b=np.linalg.norm(E-S),np.linalg.norm(W-E); d=q-S; D=np.linalg.norm(d); D_=min(D,(a+b)*.995); d/=D; po=np.array(P.get('p'+k,(.8,.55,-.45)))*g; po=po-(po@d)*d; po/=np.linalg.norm(po); ca=(a*a+D_*D_-b*b)/(2*a*D_); ca=np.clip(ca,-1,1); E2=S+d*a*ca+po*a*np.sqrt(1-ca*ca); W2=S+d*D_
            Ru=al(E-S,E2-S); Rf=al(Ru@(W-E),W2-E2)@Ru; G['ua'+n]=G['chest']@T(Ru,S); H=np.eye(4); H[:3,:3]=Rf; H[:3,3]=E2-Rf@E; G['fa'+n]=G['chest']@H
        q=np.append(np.array(TAGP),1); w=(G['fa1']@q)[:3]; H=np.eye(4); H[:3,:3]=Rm(z=P.get('yaw',0))@Rm(*P.get('tag',(0,0,0))); H[:3,3]=w-H[:3,:3]@q[:3]; G['tag']=H
        M=np.stack([G[b] for b in s.B]); out=[]
        for o,c,w in s.O: h=np.c_[c,np.ones(len(c))]; out.append(np.einsum('vb,bij,vj->vi',w,M[:,:3,:],h,optimize=True))
        off=np.array(P['pos'],float)
        if ground is not None: off[2]=ground-min(v[:,2].min() for (o,_,_),v in zip(s.O,out) if o['part'].startswith('foot'))
        lo=min(v[:,2].min() for v in out)+off[2]
        if ground is None and clampz is None and lo<0: off[2]-=lo
        for (o,c,w),v in zip(s.O,out):
            v=v+off
            if clampz is not None: v[:,2]=np.maximum(v[:,2],clampz)
            o.data.vertices.foreach_set('co',v.astype(np.float32).ravel()); o.data.update()
        return off
