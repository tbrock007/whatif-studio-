"""Dave the ref, his dentist, his cubicle, the 150-play field."""
from cast import *
# ---------- Dave from behind: stripes, white cap, belt pack
blkc=G.cloth('refp',(.018,.018,.021),mesh=200,dirt=.10); MS=dict(jersey=G.cloth('strp',(.82,.82,.80),G.stripe_img(G.TMP+'/strp.png','63'),mesh=230,dirt=.10),pants=blkc,skin=G.skin('sk3',(.52,.30,.22)))
def stripes_everywhere(m):
    """body stripes from the image, sleeves get rings of black"""
    N,L=m.node_tree.nodes,m.node_tree.links; t=[n for n in N if n.type=='TEX_IMAGE'][0]
    b=N['Principled BSDF']; src=b.inputs['Base Color'].links[0].from_socket; u,ax,ay=G.uv(N,L,'arm'); f=G._math(N,L,'GREATER_THAN',G._math(N,L,'FRACT',G._math(N,L,'MULTIPLY',ax,6.5)),.5); f=G._math(N,L,'MULTIPLY',f,G._math(N,L,'GREATER_THAN',ax,.08)); L.new(G._mix(N,L,f,src,(.012,.012,.014)),b.inputs['Base Color'])
stripes_everywhere(MS['jersey'])
DAVE=Person('C',1.02,'ref',mats=MS,seed=9,name='dave',coll=COL['REF']); capw=G.solid('capw',(.80,.79,.75),.8,bump=.4,scale=260); capp=G.solid('capp',(.02,.02,.022),.7); plast=G.solid('plast',(.02,.02,.022),.4)
def cap_on(P,m,coll,brim=True,pipe=None):
    i=IX['head']; hv=P.V[[k for k in range(13380) if HU.WT[k,i]>.9]]; top=hv[:,2].max(); cy=(hv[:,1].min()+hv[:,1].max())/2+.004; e=bpy.data.objects.new('cap',None); coll.objects.link(e); V=[];F=[];n,mm=14,48; rx,ry,rz=.090,.112,.100
    for q in range(n+1):
        b_=math.pi/2*q/n
        for k in range(mm): a=2*math.pi*k/mm; V.append((rx*math.sin(a)*math.cos(b_)**.8,cy-ry*math.cos(a)*math.cos(b_)**.8,top-.078+rz*math.sin(b_)))
    F=[(q*mm+k,q*mm+(k+1)%mm,(q+1)*mm+(k+1)%mm,(q+1)*mm+k) for q in range(n) for k in range(mm)]; G.meshobj('crown',V,F,m,coll,e,True,1,.002)
    for k in range(6): a=k*math.pi/3+.52; G.tube([(rx*1.012*math.sin(a)*math.cos(b_)**.8,cy-ry*1.012*math.cos(a)*math.cos(b_)**.8,top-.078+rz*1.012*math.sin(b_)) for b_ in np.linspace(.02,1.5,9)],.0011,pipe or m,coll,e)
    me=bpy.data.meshes.new('btn'); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=12,v_segments=8,radius=.008); bm.to_mesh(me); me.materials.append(pipe or m); o=G.link(bpy.data.objects.new('btn',me),coll,e); o.location=(0,cy,top-.078+rz)
    if brim:
        V=[]
        for r in range(7):
            for k in range(25): a=-1.05+2.1*k/24; e_=r/6*.075*math.cos(a*1.25)**.8; V.append((rx*math.sin(a),cy-ry*math.cos(a)-e_,top-.076-.10*e_-.35*(math.sin(a)*rx)**2*8*r/6))
        G.meshobj('brim',V,[(r*25+k,r*25+k+1,(r+1)*25+k+1,(r+1)*25+k) for r in range(6) for k in range(24)],m,coll,e,True,1,.003)
    P.attach('head',e,Matrix.Translation(-Vector(P.J[i,0].tolist())),'cap')
G.eyes(DAVE); cap_on(DAVE,capw,COL['REF'],pipe=G.solid('pipe',(.7,.69,.65),.8))
for s_ in 'lr': G.shoe(DAVE,s_,G.solid('ups'+s_,(.02,.02,.022),.3,coat=.4),dark,G.solid('acs'+s_,(.7,.7,.7),.5))
# hair at the nape, belt, mic pack with cable, penalty flag in the back pocket
def on_hip(P,o,p): i=IX['pelvis']; P.attach('pelvis',o,Matrix.Translation(Vector(p)-Vector(P.J[i,0].tolist())),str(id(o)))
CUR[0]=COL['REF']; zb=DAVE.zw-.005; wv=DAVE.V[[k for k in range(13380) if abs(DAVE.V[k,2]-zb)<.012 and abs(DAVE.V[k,0])<.26]]; wx,wy0,wy1=wv[:,0].max()+.027,wv[:,1].min()-.027,wv[:,1].max()+.029
BE=E_('belt'); V=[];n=64
for z_ in(-.019,.019):
    for k in range(n): a=2*math.pi*k/n; V.append((wx*math.copysign(abs(math.sin(a))**.85,math.sin(a)),(wy0+wy1)/2-(wy1-wy0)/2*math.copysign(abs(math.cos(a))**.9,math.cos(a)),zb+z_))
G.meshobj('beltm',V,[(k,(k+1)%n,n+(k+1)%n,n+k) for k in range(n)],G.solid('beltl',(.016,.014,.013),.35,coat=.3),COL['REF'],BE,True,0,.004); DAVE.attach('pelvis',BE,Matrix.Translation(-Vector(DAVE.J[IX['pelvis'],0].tolist())),'belt')
box(.066,.026,.100,plast,(-.075,wy1+.018,zb-.02),BE,bev=.006); LED=sph(.0035,emis('led',(.2,1,.3),9),(-.095,wy1+.033,zb+.015),BE,u=8,v=6); cyl(.0035,.075,plast,(-.052,wy1+.018,zb+.06),BE); tube([(-.085,wy1+.018,zb+.030),(-.09,wy1+.028,zb+.10),(-.06,wy1+.018,zb+.20)],.0022,plast,BE)
flg=G.cloth('flag',(.90,.62,.02),dirt=.05,mesh=300); fv=[];r_=random.Random(3)
for i in range(9):
    for j in range(7): fv.append((.085+(j-3)*.011+.008*math.sin(i*1.1+j*.8),wy1+.010+.010*math.sin(j*1.9+i*.5)+.004*i,zb-.045-i*.016))
G.meshobj('flagm',fv,[(i*7+j,i*7+j+1,(i+1)*7+j+1,(i+1)*7+j) for i in range(8) for j in range(6)],flg,COL['REF'],BE,True,2,.001)
def dave(t=0,mic=0.,slump=0.,loc=(0,0),yaw=math.pi,sig=0.):
    """facing the crowd (back to camera). mic: right hand to the belt switch. sig: incomplete signal"""
    br=.006*math.sin(t*2.2); P=dict(root=(loc[0],loc[1],.965-.02*slump),rootR=axrot((0,0,1),yaw)); R=P['rootR']; W=lambda x,y,z: tuple(R@np.array([x,y,z],float))
    P['spine_02']=W(.0,-.10-.18*slump+br,1); P['spine_03']=W(0,-.02-.28*slump+br,1); P['neck_01']=W(0,-.22-.5*slump,1); P['head']=W(.03*math.sin(t*.9),-.02-.55*slump,1)
    P['clavicle_l']=W(1,.10,.10-.3*slump+br); P['clavicle_r']=W(-1,.10,.10-.3*slump+br); P['upperarm_l']=W(.24,.05,-1); P['lowerarm_l']=W(.10,-.22,-1)
    a=(.24,.05,-1); b=(.10,-.22,-1); P['upperarm_r']=W(-lerp(.24,.52,mic),lerp(.05,.42,mic),-1); P['lowerarm_r']=W(lerp(-.10,.75,mic),lerp(-.22,-.28,mic),lerp(-1,-.42,mic))
    if sig: 
        for q,g in(('l',1),('r',-1)): P['upperarm_'+q]=W(.62*g,-.65,.05); P['lowerarm_'+q]=W(-.55*g*math.cos(sig),-.8,.12*g)
    P['thigh_l']=W(.10,.0,-1); P['calf_l']=W(.03,.05,-1); P['thigh_r']=W(-.10,-.02,-1); P['calf_r']=W(-.03,.06,-1); P['foot_l']=W(.18,-.80,-.52); P['foot_r']=W(-.18,-.80,-.52); curl(P,'l',.32,DAVE,.2); curl(P,'r',.38,DAVE,.2); DAVE.pose(P)
# ---------- the dentist, row 3
CUR[0]=COL['DENT']; teal=G.cloth('scrub',(.05,.30,.30),mesh=200,dirt=.05); MT=dict(jersey=teal,pants=teal,skin=G.skin('sk4',(.50,.29,.20))); DEN=Person('C',.97,'ref',mats=MT,seed=14,name='den',coll=COL['DENT']); cap_on(DEN,G.solid('scap',(.09,.38,.38),.8,bump=.3),COL['DENT'],False)
i_=IX['head']; hv=DEN.V[[k for k in range(13380) if HU.WT[k,i_]>.9]]; htop=hv[:,2].max(); hf=hv[:,1].min(); DH=E_('dface'); fz=lambda x,z: min([v[1] for v in hv if abs(v[0]-x)<.011 and abs(v[2]-z)<.011] or [hf+.05]); mk=G.solid('mask',(.30,.52,.66),.85,bump=.3,scale=200); mv=[]
for r in range(9):
    z_=htop-.128-.092*r/8
    for k in range(15): x_=-.056+.112*k/14; mv.append((x_*(1-.25*(r/8)**2),min(fz(x_*(1-.25*(r/8)**2),z_)-.006,hf+.052)-.006*math.cos(x_/.056*1.5)*(1+.35*math.sin(r*2.6)),z_))
G.meshobj('maskm',mv,[(r*15+k,r*15+k+1,(r+1)*15+k+1,(r+1)*15+k) for r in range(8) for k in range(14)],mk,COL['DENT'],DH,True,1,.0015)
gl=G.solid('lens',(.05,.09,.11),.03,metal=.9,coat=1,bump=0); ey=htop-.100
for sx in(-1,1):
    cyl(.024,.004,gl,(sx*.033,hf+.012,ey),DH,rot=(math.pi/2,0,0),seg=28); cyl(.0268,.006,plast,(sx*.033,hf+.016,ey),DH,rot=(math.pi/2,0,0),seg=28); cyl(.0125,.042,plast,(sx*.030,hf-.012,ey-.008),DH,rot=(math.pi/2,0,0),seg=20); cyl(.0105,.044,gl,(sx*.030,hf-.0125,ey-.008),DH,rot=(math.pi/2,0,0),seg=20); tube([(sx*.058,hf+.018,ey+.003),(sx*.076,hf+.06,ey+.004),(sx*.078,hf+.115,ey-.002)],.003,plast,DH); tube([(sx*.050,hf+.040,ey-.05),(sx*.070,hf+.07,ey-.03),(sx*.077,hf+.105,ey-.012)],.0013,mk,DH)
cyl(.012,.020,emis('hl',(1,.95,.85),22),(0,hf-.004,ey+.030),DH,rot=(math.pi/2,0,0),seg=16); DEN.attach('head',DH,Matrix.Translation(-Vector(DEN.J[i_,0].tolist())),'face')
SG=E_('sign'); card=G.solid('card',(.80,.78,.70),.8,bump=.2); box(.62,.012,.46,card,(0,0,.0),SG); box(.030,.016,.62,G.solid('stick',(.42,.28,.14),.7),(0,.014,-.42),SG); ink=mat('ink',(.55,.02,.02),.7,0,0,40); ink2=mat('ink2',(.02,.02,.02),.7,0,0,40)
def ttl(t,z,s_,m,par=SG,y=-.0075):
    cu=bpy.data.curves.new('t','FONT'); cu.body=t; cu.font=FF; cu.size=s_; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=.0004; cu.materials.append(m); o=link(bpy.data.objects.new('t',cu),par); o.location=(0,y,z); o.rotation_euler=(math.pi/2,rnd.uniform(-.03,.03) if par is SG else 0,0); return o
ttl('NO MORE',.135,.125,ink2); ttl('NUMBING',.0,.130,ink); ttl('DAVE',-.140,.165,ink2); SEAT=box(6,.5,.44,conc,(0,0,0)); DFAN=[]
for r in range(5):
    for k in range(-5,6):
        if r==0 and k==0: continue
        o=link(bpy.data.objects.new('df',FANS[(r*3+k)%8])); o.location=(k*.60+.1*math.sin(r*5+k),r*.82+(.0),r*.44); o.rotation_euler=(0,0,.3*math.sin(k*3+r)); DFAN.append((o,o.location.z,r+k*1.7))
    box(8,.84,.44,conc,(0,r*.82+.12,r*.44-.22))
SEAT.hide_render=True; DROOT=Vector((0,0,0)); LD=[lamp('SPOT',(-2.2,-4.2,3.4),(0,0,1.4),620,(1,.80,.58),.5,50,COL['DENT']),lamp('SPOT',(3.2,2.8,3.4),(0,0,1.4),800,(.55,.78,1),.4,50,COL['DENT']),lamp('AREA',(0,-3,1.0),(0,1,1.2),60,(1,.62,.36),2.,60,COL['DENT'])]
def dentist(t):
    sh=.5+.5*math.sin(t*17); P=dict(root=(0,0,.93+.012*abs(math.sin(t*8)))); P['spine_03']=(0,-.16,1); P['neck_01']=(0,-.3,1); P['head']=(0,-.05,1); P['clavicle_r']=(-1,0,.45); P['upperarm_r']=(-.62,-.42,.62); P['lowerarm_r']=(.12,-.18,1.); P['upperarm_l']=(.62,-.55,.10); P['lowerarm_l']=(-.10,-.55+.25*sh,1.); P['thigh_l']=(.1,0,-1); P['thigh_r']=(-.1,0,-1); curl(P,'l',1.25,DEN,0,1.); curl(P,'r',1.15,DEN,0,.9); DEN.pose(P); h=DEN.tip('hand_r'); SG.location=(h[0]+.01,h[1]-.03,h[2]+.60); SG.rotation_euler=(.03,.05*math.sin(t*9),0)
    for o,z,p in DFAN: o.location.z=z+.05*abs(math.sin(t*7+p))
# ---------- the cubicle
CUR[0]=COL['OFFICE']; OO=E_('office'); OO.location=(0,0,-50); fab=G.solid('fab',(.30,.29,.27),.95,bump=1.,scale=420); desk=G.solid('desk',(.42,.34,.24),.45,bump=.05); beige=G.solid('beige',(.56,.52,.42),.5,bump=.1); pap=G.solid('pap',(.80,.79,.74),.85,bump=.05); mtl=G.solid('mtl',(.4,.4,.4),.3,metal=.9)
box(2.6,.05,1.25,fab,(0,.55,1.05),OO); box(.05,1.8,1.25,fab,(-1.15,-.30,1.05),OO); box(.05,1.8,1.25,fab,(1.25,-.30,1.05),OO); box(2.6,.06,.04,mtl,(0,.55,1.69),OO); box(2.4,.80,.035,desk,(0,.12,.735),OO,bev=.006); box(8,8,.05,G.solid('carp',(.10,.11,.13),.95,bump=1.,scale=300),(0,0,-.03),OO); box(8,.1,4,G.solid('bw',(.45,.43,.38),.9),(0,3.4,1.5),OO)
for i in range(4):
    for j in range(3): box(1.15,.55,.02,emis('tl%d%d'%(i,j),(.93,1,.90),5.5),(-2.6+i*1.75,-.6+j*1.7,2.62),OO)
# monitor (old), keyboard, phone, mug, stacks of claims, whistle, shirt on the chair
MO_=E_('mon',OO); MO_.location=(-.52,.24,.76); MO_.rotation_euler=(0,0,.22); box(.42,.36,.36,beige,(0,.10,.26),MO_,bev=.02); box(.36,.02,.28,plast,(0,-.085,.27),MO_,bev=.008); crt=emis('crt',(.03,.22,.20),1.1); box(.325,.004,.245,crt,(0,-.097,.27),MO_); box(.26,.24,.05,beige,(0,.08,.03),MO_,bev=.01)
wtx=emis('wtx',(.85,1,.95),3.); 
for t_,z_,s_ in(('MIDWEST AUTO',.355,.030),('CLAIMS: 214',.305,.026),('Customer says',.255,.020),('deer "came out',.228,.020),('of nowhere"',.201,.020)): o=ttl(t_,z_,s_,wtx,MO_,-.1005)
box(.40,.15,.022,beige,(-.42,-.14,.765),OO,rot=(.05,0,.12),bev=.005)
for i in range(13):
    for j in range(4): o=box(.022,.022,.012,pap,(-.42+math.cos(.12)*(-.165+i*.0275)-math.sin(.12)*(-.045+j*.030),-.14+math.sin(.12)*(-.165+i*.0275)+math.cos(.12)*(-.045+j*.030),.782+.05*(-.045+j*.03)),OO,rot=(.05,0,.12),bev=.003)
PH=E_('ph',OO); PH.location=(.42,.20,.755); PH.rotation_euler=(0,0,-.3); box(.20,.22,.05,beige,(0,0,.03),PH,rot=(.18,0,0),bev=.012); HS_=E_('hs',PH); HS_.location=(-.065,0,.085); box(.045,.20,.026,beige,(0,0,.012),HS_,bev=.010); [box(.052,.050,.036,beige,(0,sy*.080,-.004),HS_,bev=.012) for sy in(-1,1)]
for i in range(3):
    for j in range(4): box(.020,.016,.010,pap,(.015+i*.028,.045-j*.026,.062-.0047*j+.008),PH,rot=(.18,0,0),bev=.002)
RL=emis('rl',(1,.10,.04),14); box(.03,.012,.008,RL,(.043,.080,.079),PH,rot=(.18,0,0)); tube([(-.065+.012*math.sin(i*1.9),-.11-.012*i*.8,.03+.008*math.cos(i*1.9)) for i in range(26)],.003,beige,PH)
cyl(.040,.095,G.solid('mug',(.70,.68,.62),.25,coat=.6,bump=0),(.12,.28,.80),OO,seg=36); cyl(.034,.002,G.solid('cof',(.05,.022,.010),.08,bump=0),(.12,.28,.842),OO,seg=30); tube([(.16,.28,.825),(.185,.28,.82),(.185,.28,.785),(.16,.28,.775)],.006,G.solid('mg2',(.70,.68,.62),.25,coat=.6,bump=0),OO); o=ttl('#1 REF',0,.021,ink2,OO); o.location=(.12,.2394,.80); o.rotation_euler=(math.pi/2,0,0)
for x,y,n_ in((.86,.10,26),(.80,.36,40),(-1.0,-.1,30)):
    for k in range(n_): box(.216,.279,.0030,pap,(x+rnd.uniform(-.008,.008),y+rnd.uniform(-.008,.008),.755+k*.0033),OO,rot=(0,0,rnd.uniform(-.06,.06)))
CAL=E_('cal',OO); CAL.location=(.18,.520,1.33); box(.46,.004,.36,pap,(0,0,0),CAL); ttl('DECEMBER',.145,.040,ink,CAL,-.003)
for i in range(7):
    for j in range(5):
        n_=1+j*7+i-2
        if 1<=n_<=31: o=ttl(str(n_),.085-j*.052,.024,ink2,CAL,-.003); o.location.x=-.186+i*.062
c_=bpy.data.curves.new('ci','CURVE'); c_.dimensions='3D'; c_.bevel_depth=.0022; c_.materials.append(ink); s_=c_.splines.new('POLY'); s_.points.add(40)
for k,p_ in enumerate(s_.points): a=k*.32; p_.co=(-.186+(.027+.0004*k)*math.cos(a),-.004,-.019+(.022+.0003*k)*math.sin(a),1)
link(bpy.data.objects.new('ci',c_),CAL); o=ttl('DO NOT FUCK UP',-.163,.022,ink,CAL,-.003)
WH=E_('whistle',OO); WH.location=(.06,-.03,.768); blackp=G.solid('whp',(.015,.015,.017),.18,coat=1.,bump=0); cyl(.013,.019,blackp,(0,0,.0),WH,rot=(0,math.pi/2,0),seg=30); box(.019,.034,.010,blackp,(0,-.022,.008),WH,bev=.002); box(.010,.007,.003,plast,(0,-.006,.0137),WH); WH.scale=(1.9,1.9,1.9); LNY=tube([(0,.013,.0),(.03,.05,-.008),(.10,.07,-.010),(.17,.03,-.010),(.20,-.05,-.010),(.14,-.12,-.010),(.05,-.13,-.010),(-.03,-.10,-.010),(-.04,-.03,-.010),(-.012,.012,-.004)],.0024,blackp,WH)
fl2=[(.30+.016*i+.006*math.sin(j*1.3),-.10+.016*j+.006*math.sin(i*1.1),.757+.010+.008*math.sin(i*1.4+j*.9)) for i in range(12) for j in range(10)]; G.meshobj('fl2',fl2,[(i*10+j,i*10+j+1,(i+1)*10+j+1,(i+1)*10+j) for i in range(11) for j in range(9)],flg,COL['OFFICE'],OO,True,2,.001)
LO=[lamp('AREA',(-.2,-.5,-47.5),(0,.1,-49.2),24,(.92,1,.88),1.3,60,COL['OFFICE']),lamp('AREA',(1.0,-.7,-48.6),(-.1,.1,-49.2),15,(1,.62,.30),.6,60,COL['OFFICE'])]
def office(t,ring=0.):
    j=ring*math.sin(t*95)*.004; HS_.location=(-.065+j,0,.085+abs(j)*1.5); HS_.rotation_euler=(0,j*6,0); RL.node_tree.nodes['Emission'].inputs[1].default_value=(18 if ring and math.sin(t*14)>0 else .4)
# ---------- 153 plays at once: instanced frozen catches over the whole field
CUR[0]=COL['MANY']; MANY=[]
def build_many():
    CUR[0]=COL['MANY']; play(.50); dg=bpy.context.evaluated_depsgraph_get(); dg.update(); src=[o for o in COL['PLAY'].objects if o.type in('MESH','CURVE')]; bm=bmesh.new(); ms=[]
    for o in src:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); 
        if len(me.polygons)>6000: q=bpy.data.objects.new('q',me); COL['MANY'].objects.link(q); d=q.modifiers.new('d','DECIMATE'); d.ratio=2500/len(me.polygons); dg.update(); me=bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(q)
        me.transform(Matrix.Translation((.3,-1.5,0))@o.matrix_world); n0=len(bm.faces); bm.from_mesh(me); bm.faces.ensure_lookup_table(); mt=o.data.materials[0]
        if mt not in ms: ms.append(mt)
        for f in bm.faces[n0:]: f.material_index=ms.index(mt)
    me=bpy.data.meshes.new('many'); bm.to_mesh(me); [me.materials.append(m) for m in ms]; k=0
    for i in range(9):
        for j in range(17): o=bpy.data.objects.new('m',me); o.location=(-3.2-i*4.6+rnd.uniform(-.5,.5),-32+j*5.2+rnd.uniform(-.6,.6),0); o.rotation_euler=(0,0,rnd.uniform(-.5,.5)); link(o); MANY.append(o); k+=1
    assert k==153; CUR[0]=sc.collection
CUR[0]=sc.collection
# hat brim in the point of view shots, eyelids for the blink
BR=E_('brimcam'); BR.parent=CAM; bv=[]
for r in range(8):
    for k in range(33): a=-1.15+2.3*k/32; bv.append((.21*math.sin(a)*1.0,.118-.020*math.cos(a*1.3)**2*(r/7)+.03*(1-math.cos(a)),-.055-.075*r/7*math.cos(a)))
BRM=G.meshobj('brimm',bv,[(r*33+k,r*33+k+1,(r+1)*33+k+1,(r+1)*33+k) for r in range(7) for k in range(32)],G.solid('brimu',(.10,.085,.06),.9),sc.collection,BR,True,1,.003)
# haze cards: warm air in front of the stands
for y_,a_ in((30,.05),(52,.09)):
    m=bpy.data.materials.new('hz'); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; N.clear(); tc=N.new('ShaderNodeTexCoord').outputs['Object']; nz=G._noise(N,L,.045,5,tc); em=N.new('ShaderNodeEmission'); em.inputs[0].default_value=(1,.62,.34,1); em.inputs[1].default_value=.35; tr=N.new('ShaderNodeBsdfTransparent'); mx=N.new('ShaderNodeMixShader'); L.new(G._mr(N,L,nz,.3,.75,a_*.2,a_*1.3),mx.inputs[0]); L.new(tr.outputs[0],mx.inputs[1]); L.new(em.outputs[0],mx.inputs[2]); o_=N.new('ShaderNodeOutputMaterial'); L.new(mx.outputs[0],o_.inputs[0]); m.cycles.emission_sampling='NONE'
    me=bpy.data.meshes.new('hz'); me.from_pydata([(-120,0,0),(60,0,0),(60,0,70),(-120,0,70)],[],[(0,1,2,3)]); CUR[0]=COL['BOWL']; h=obj(me,m,'haze',None,(0,y_,0)); h.visible_shadow=False; h.visible_diffuse=False; h.visible_glossy=False
CUR[0]=sc.collection
