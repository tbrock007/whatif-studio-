"""Roll-out NFL field. SEC = cutaway slab at 1:1 (cut face at y=0, travel = +x). WID = the whole tray leaving the stadium (travel = -y)."""
from kitlite import *; import kitlite as K
SECc=bpy.data.collections.new('SEC'); WIDc=bpy.data.collections.new('WID'); sc.collection.children.link(SECc); sc.collection.children.link(WIDc); CUR=[SECc]
def link(o,par=None):
    CUR[0].objects.link(o)
    if par: o.parent=par
    return o
K.link=link
def dup(o,loc,par=None,rot=None):
    n=o.copy(); n.location=loc; 
    if rot: n.rotation_euler=rot
    return link(n,par or o.parent)
RW,RT=.22,-1.22                                          # wheel radius, rail top
m=lambda *a,**k: mat(*a,**k)
soil=m('soil',(.135,.078,.043),.95,0,1.,38,grime=.8); sand=m('sand',(.40,.31,.20),.95,0,1.,60,grime=.6); conc=m('conc',(.36,.35,.33),.85,0,.6,9,grime=.55); beam=m('beam',(.30,.12,.07),.55,.55,.3,7,grime=.7)
whl=m('whl',(.30,.29,.28),.32,.95,.2,22,grime=.6); shiny=m('shiny',(.62,.60,.57),.18,1,.05,40,grime=.25); raily=m('raily',(.22,.14,.10),.6,.7,.4,12,grime=.7); mot=m('mot',(.07,.13,.20),.45,.3,.1,30,grime=.5); yel=m('yel',(.85,.55,.05),.5,0,0,30,grime=.4)
pvc=m('pvc',(.66,.66,.62),.4,0,.05,30,grime=.35); peb=m('peb',(.42,.36,.29),.8,0,.3,90); root=m('root',(.55,.44,.28),.8,0,0,60); floor=m('floor',(.16,.15,.14),.6,0,.3,1.5,grime=.6)
wat=bpy.data.materials.new('wat'); wat.use_nodes=True; b=wat.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.35,.70,.95,1); b.inputs['Roughness'].default_value=.05; b.inputs['Emission Color'].default_value=(.25,.6,1,1); b.inputs['Emission Strength'].default_value=.55
wat.cycles.emission_sampling='NONE'
# grass blade material: translucent, tip lighter, per-object variation
gr=bpy.data.materials.new('blade'); gr.use_nodes=True; nt=gr.node_tree; N,L=nt.nodes,nt.links; nt.nodes.clear()
tc=N.new('ShaderNodeTexCoord'); sp=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'],sp.inputs[0]); rp=N.new('ShaderNodeValToRGB'); mr=N.new('ShaderNodeMapRange'); mr.inputs[2].default_value=.036; L.new(sp.outputs[2],mr.inputs[0]); L.new(mr.outputs[0],rp.inputs[0])
rp.color_ramp.elements[0].color=(.030,.060,.010,1); rp.color_ramp.elements[1].color=(.17,.34,.045,1); nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=60; L.new(tc.outputs['Object'],nz.inputs['Vector']); hs=N.new('ShaderNodeHueSaturation'); mv=N.new('ShaderNodeMapRange'); mv.inputs[3].default_value=.55; mv.inputs[4].default_value=1.5; L.new(nz.outputs['Fac'],mv.inputs[0]); L.new(mv.outputs[0],hs.inputs['Value']); L.new(rp.outputs[0],hs.inputs['Color'])
df=N.new('ShaderNodeBsdfDiffuse'); tl=N.new('ShaderNodeBsdfTranslucent'); gl=N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.35; L.new(hs.outputs[0],df.inputs[0]); L.new(hs.outputs[0],tl.inputs[0]); m1=N.new('ShaderNodeMixShader'); m1.inputs[0].default_value=.45; L.new(df.outputs[0],m1.inputs[1]); L.new(tl.outputs[0],m1.inputs[2]); m2=N.new('ShaderNodeMixShader'); m2.inputs[0].default_value=.06; L.new(m1.outputs[0],m2.inputs[1]); L.new(gl.outputs[0],m2.inputs[2]); o=N.new('ShaderNodeOutputMaterial'); L.new(m2.outputs[0],o.inputs[0])
turf=m('turf',(.075,.15,.025),.9,0,.8,300,grime=.8)
TR=E_('tray'); rnd=random.Random(7)
def blades(n,sx,sy,h0,h1,w,seed,segs=3):
    r=random.Random(seed); V=[];F=[]
    for i in range(n):
        x,y=r.uniform(0,sx),r.uniform(0,sy); a=r.uniform(0,6.283); h=r.uniform(h0,h1); ln=r.uniform(.1,.55)*h; d=r.uniform(0,6.283); ca,sa=math.cos(a),math.sin(a); wi=w*r.uniform(.7,1.2); b=len(V)
        for k in range(segs):
            f=k/segs; ww=wi*(1-f*.55); ox,oy=ln*f*f*math.cos(d),ln*f*f*math.sin(d); V+=[(x+ox-ca*ww,y+oy-sa*ww,h*f),(x+ox+ca*ww,y+oy+sa*ww,h*f)]
        V.append((x+ln*math.cos(d),y+ln*math.sin(d),h*.97)); 
        for k in range(segs-1): F.append((b+2*k,b+2*k+1,b+2*k+3,b+2*k+2))
        F.append((b+2*segs-2,b+2*segs-1,b+2*segs))
    me=bpy.data.meshes.new('bl'); me.from_pydata(V,[],F); me.materials.append(gr); return me
X0,X1,Y1=-9.,46.,26.
T3=[blades(5200,.5,.5,.022,.040,.0013,s) for s in(1,2,3)]
for i in range(-8,13):
    for j in range(12):
        ob=bpy.data.objects.new('gt',T3[rnd.randrange(3)]); ob.location=(i*.5,j*.5+.002,-.001); link(ob,TR)
hero=[blades(420,.34,.20,.026,.046,.0017,s,6) for s in(11,12)]
for i,x in enumerate((1.33,)): ob=bpy.data.objects.new('hero',hero[i]); ob.location=(x,.0,0); link(ob,TR)
# layers (the cut face is y=0)
def slab(z0,z1,mt): return box(X1-X0,Y1,z1-z0,mt,((X0+X1)/2,Y1/2,(z0+z1)/2),TR)
slab(-.006,0,turf); slab(-.19,-.006,soil); slab(-.30,-.19,sand); slab(-.46,-.30,conc)
# pebbles, roots on the cut face
bmx=bmesh.new()
for i in range(2600):
    z=rnd.triangular(-.298,-.03,-.28); r=rnd.uniform(.0015,.0045) if z>-.19 else rnd.uniform(.003,.010); mtx=Matrix.Translation((rnd.uniform(-2.6,3.6),rnd.uniform(-.001,.002),z))@Matrix.Diagonal((r*rnd.uniform(.8,1.4),r*.7,r*rnd.uniform(.7,1.1),1)); bmesh.ops.create_icosphere(bmx,subdivisions=1,radius=1,matrix=mtx)
me=bpy.data.meshes.new('peb'); bmx.to_mesh(me); obj(me,peb,'peb',TR,smooth=True)
rc=bpy.data.curves.new('roots','CURVE'); rc.dimensions='3D'; rc.bevel_depth=.00034; rc.materials.append(root)
def rootl(x,z,n,step,rad,dep):
    s_=rc.splines.new('POLY'); P=[]; dx=rnd.uniform(-.5,.5)*step
    for k in range(n+1): P.append((x,-.0006-rnd.uniform(0,.0014),z,rad*(1.25-k/n))); dx=dx*.72+rnd.uniform(-.55,.55)*step; x+=dx; z-=step*rnd.uniform(.35,1.)
    s_.points.add(n)
    for p,(a_,b_,c_,d_) in zip(s_.points,P): p.co=(a_,b_,c_,1); p.radius=d_
    if dep:
        for q in P[2::3]: rootl(q[0],q[2],rnd.randrange(4,9),step*.7,rad*.55,dep-1)
for i in range(620): rootl(rnd.uniform(.55,2.45),-.006,rnd.randrange(12,26),.0062,1.,1)
link(bpy.data.objects.new('roots',rc),TR)
# irrigation line (exposed in the cut) + pop-up head; drains run across, open end in the cut
cyl(.024,X1-X0,pvc,((X0+X1)/2,.004,-.125),TR,rot=(0,math.pi/2,0),seg=28)
for x in(-1.4,1.78,4.9): cyl(.033,.07,pvc,(x,.004,-.125),TR,rot=(0,math.pi/2,0),seg=24); cyl(.014,.10,pvc,(x,.004,-.065),TR); cyl(.020,.030,M['black'],(x,.004,-.012),TR); cyl(.024,.006,M['black'],(x,.004,.004),TR)
DR=[-1.45,.05,1.22,2.45,3.65]
for x in DR:
    for r,mt,y in((.052,pvc,-.012),(.043,M['black'],-.0135)): cyl(r,.05,mt,(x,y+.02,-.245),TR,rot=(math.pi/2,0,0),seg=32,smooth=True)
# water: droplets leave the line, sink through the soil, then run into the drain
DROPS=[]
for i in range(150):
    o=sph(rnd.uniform(.0022,.0042),wat,(0,0,-5),TR,u=10,v=8); DROPS.append((o,rnd.uniform(.85,1.95),rnd.random(),rnd.uniform(.8,1.25)))
# steel: long beams over each rail, cross beams between
RY=[.42+5.1*k for k in range(5)]
def ibeam(L_,h,w,mt,loc,rot): 
    a=box(L_,.02,h,mt,loc,TR,rot); box(L_,w,.022,mt,(loc[0],loc[1],loc[2]+h/2),TR,rot); box(L_,w,.022,mt,(loc[0],loc[1],loc[2]-h/2),TR,rot)
for y in RY: ibeam(X1-X0,.30,.20,beam,((X0+X1)/2,y,-.625),(0,0,0))
for i in range(int((X1-X0)/1.5)): x=X0+.4+i*1.5; ibeam(Y1,.20,.13,beam,(x,Y1/2,-.575),(0,0,math.pi/2))
# wheel (spoked, flanged, rolls exactly with travel)
def wheel_mesh():
    objs=[]; bm=bmesh.new()
    def ring(r0,r1,y0,y1,seg=128):
        vs=[]
        for k in range(seg):
            a=2*math.pi*k/seg; c,s=math.cos(a),math.sin(a); vs.append([bm.verts.new((r*c,y,r*s)) for r,y in((r1,y0),(r1,y1),(r0,y1),(r0,y0))])
        for k in range(seg):
            A,B=vs[k],vs[(k+1)%seg]
            for q in range(4): bm.faces.new((A[q],B[q],B[(q+1)%4],A[(q+1)%4]))
    ring(.165,RW,-.05,.05); ring(.165,RW+.028,.05,.068); ring(.030,.070,-.062,.062)
    for k in range(6):
        a=k*math.pi/3; mtx=Matrix.Rotation(-a,4,'Y')@Matrix.Translation((.118,0,0))@Matrix.Diagonal((.115,.040,.042,1)); bmesh.ops.create_cube(bm,size=1,matrix=mtx)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new('wheel'); bm.to_mesh(me); me.materials.append(whl); return me
WM=wheel_mesh(); WHEELS=[]
def bogie(x,y,detail):
    p=E_('bogie',TR); p.location=(x,y,RT+RW); w=bpy.data.objects.new('wheel',WM); link(w,p); WHEELS.append(w)
    cyl(.028,.30,shiny,(0,0,0),p,rot=(math.pi/2,0,0),seg=18)
    for sy in(-1,1): box(.13,.022,.30,beam,(0,sy*.105,.085),p,bev=.004); cyl(.055,.05,mot,(0,sy*.128,0),p,rot=(math.pi/2,0,0),seg=20)
    if detail:
        q=box(.045,.004,.030,yel,(.192,-.052,0),w)               # paint mark: lets you see it turn
        for k in range(6): cyl(.0075,.012,shiny,(.05*math.cos(k*1.047),-.155,.05*math.sin(k*1.047)),p,rot=(math.pi/2,0,0),seg=6,smooth=False)
WX=[-7.5+3*i for i in range(18)]
for y in RY:
    for x in WX: bogie(x,y,y==RY[0])
# gear motor on one wheel in front
MO=E_('motor',TR); MO.location=(4.5,RY[0]-.24,RT+RW)
box(.17,.13,.19,mot,(0,0,.0),MO,bev=.012); cyl(.082,.27,mot,(.215,0,.02),MO,rot=(0,math.pi/2,0),seg=28); cyl(.090,.05,M['black'],(.37,0,.02),MO,rot=(0,math.pi/2,0),seg=28)
for k in range(9): cyl(.088,.006,mot,(.115+k*.024,0,.02),MO,rot=(0,math.pi/2,0),seg=28)
box(.075,.05,.055,mot,(.21,0,.125),MO,bev=.006); box(.06,.001,.035,shiny,(.21,-.0835,.02),MO); tube([(.21,0,.15),(.21,.02,.25),(.12,.10,.33),(-.3,.16,.36),(-2,.16,.36)],.009,M['black'],MO)
FAN=E_('fan',MO); FAN.location=(.398,0,.02)
for k in range(5): box(.003,.022,.066,yel if k==0 else shiny,(0,.0,.0),FAN,rot=(k*2*math.pi/5,0,0))
cyl(.03,.10,shiny,(0,.13,0),MO,rot=(math.pi/2,0,0))
# rails + floor
for y in RY: box(X1-X0+8,.07,.045,shiny,((X0+X1)/2,y,RT-.0225)); box(X1-X0+8,.022,.09,raily,((X0+X1)/2,y,RT-.085)); box(X1-X0+8,.15,.022,raily,((X0+X1)/2,y,RT-.135))
for y in RY[:3]:
    for i in range(70): box(.12,.24,.02,raily,(X0+i*.75,y,RT-.150)) if i%1==0 else 0
box(120,60,.1,floor,(10,10,RT-.205))
# far stadium lights (bokeh)
bok=emis('bok',(1,.70,.40),9.); bok.cycles.emission_sampling='NONE'
BOK=[]
for z_,n_,off in((11,13,0.),(17,17,.03),(25,11,.0)):
    for i in range(n_):
        for q in range(3): a=-1.05+2.1*(i+.5)/n_+off+q*.018; BOK.append(sph(.20,bok,(78*math.sin(a),78*math.cos(a),z_+3*math.cos(a)),u=8,v=6))
# ---------- WIDE
CUR[0]=WIDc
GP=bpy.data.materials.new('pitch'); GP.use_nodes=True; nt=GP.node_tree; N,L=nt.nodes,nt.links; b=N['Principled BSDF']; b.inputs['Roughness'].default_value=.8
tc=N.new('ShaderNodeTexCoord'); sp=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'],sp.inputs[0]); fl=N.new('ShaderNodeMath'); fl.operation='DIVIDE'; fl.inputs[1].default_value=9.144; L.new(sp.outputs[1],fl.inputs[0]); fr=N.new('ShaderNodeMath'); fr.operation='FRACT'; ab=N.new('ShaderNodeMath'); ab.operation='ADD'; ab.inputs[1].default_value=100; L.new(fl.outputs[0],ab.inputs[0]); L.new(ab.outputs[0],fr.inputs[0]); gt=N.new('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=.5; L.new(fr.outputs[0],gt.inputs[0])
nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.2; nz.inputs['Detail'].default_value=10; L.new(tc.outputs['Object'],nz.inputs['Vector']); mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(gt.outputs[0],mx.inputs[0]); mx.inputs[6].default_value=(.055,.15,.022,1); mx.inputs[7].default_value=(.085,.21,.032,1); m3=N.new('ShaderNodeMix'); m3.data_type='RGBA'; m3.blend_type='MULTIPLY'; m3.inputs[0].default_value=1; mr=N.new('ShaderNodeMapRange'); mr.inputs[3].default_value=.65; mr.inputs[4].default_value=1.35; L.new(nz.outputs['Fac'],mr.inputs[0]); L.new(mx.outputs[2],m3.inputs[6]); L.new(mr.outputs[0],m3.inputs[7]); L.new(m3.outputs[2],b.inputs['Base Color'])
WT=E_('widetray'); FL,FW=122.,67.; paintw=m('paintw',(.92,.92,.88),.7,0,0,3,grime=.12); fas=m('fas',(.12,.115,.11),.5,.6,.1,.8,grime=.5); apron=m('apron',(.42,.36,.29),.9,0,.2,.06,grime=.35); desert=m('desert',(.50,.33,.20),1,0,.3,.015,grime=.45)
box(FW,FL,.5,GP,(0,0,-.25),WT); box(FW+.5,FL+.5,.55,fas,(0,0,-.70),WT); box(FW+.6,FL+.6,.10,shiny,(0,0,-.10),WT); box(FW-.0,FL-.0,.11,GP,(0,0,-.04),WT)
for i in range(21): box(48.76,.16 if i not in(0,20) else .35,.012,paintw,(0,-45.72+i*4.572,.018),WT)
for sx in(-1,1): box(1.2,109.7,.012,paintw,(sx*25.0,0,.018),WT)
for sy in(-1,1): box(51.2,1.2,.012,paintw,(0,sy*55.4,.018),WT)
for i in range(1,100):
    for x in(-24,-2.82,2.82,24): box(.62,.11,.012,paintw,(x,-45.72+i*.9144,.018),WT)
for i in range(1,10):
    nn=str(10*min(i,10-i))
    for sx in(-1,1):
        cu=bpy.data.curves.new('n','FONT'); cu.body=nn; cu.size=2.9; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=.004; cu.materials.append(paintw); ob=link(bpy.data.objects.new('n',cu),WT); ob.location=(sx*14.5,-45.72+i*9.144,.022); ob.rotation_euler=(0,0,sx*math.pi/2)
WW=[]; dw=cyl(RW,.12,shiny,(0,0,-1),WT,rot=(0,math.pi/2,0),seg=14)
RX=[-30.6+5.1*k for k in range(13)]
for x in RX:
    for i in range(41): dup(dw,(x,-FL/2+1+3*i,-1.0),WT)
    box(.10,330,.10,shiny,(x,-130,RT-.05)); 
box(9000,9000,.2,desert,(0,0,RT-.36)); box(86,330,.12,apron,(0,-150,RT-.21))
for sx in(-1,1):
    for i in range(9): 
        if sx<0 and i<6: continue
        cyl(.16,13,fas,(sx*49,-35-i*24,RT+6.4)); box(2.6,.5,.18,fas,(sx*48,-35-i*24,RT+12.9))
prs=m('prs',(.05,.055,.07),.8,0,0,5); vest=m('vest',(.85,.32,.03),.6,0,0,5); skin=m('skin',(.42,.26,.18),.6,0,0,5); PEOPLE=[]
for x,y in((-36.2,-63.5),(-37.4,-61.8),(36.0,-62.6),(37.0,-30.),(-36.4,-22.),(8.,-65.2),(9.3,-65.6)):
    p=E_('person',WT); p.location=(x,y,RT-.15); LG=[]
    for sx in(-1,1): h=E_('hip',p); h.location=(sx*.10,0,.86); cyl(.075,.86,prs,(0,0,-.43),h,seg=10); LG.append(h)
    cyl(.17,.62,vest,(0,0,1.16),p,r2=.21,seg=12); sph(.115,skin,(0,0,1.62),p,u=12,v=8); sph(.13,vest,(0,0,1.67),p,u=12,v=8,sc_=(1,1,.7))
    for sx in(-1,1): cyl(.05,.60,vest,(sx*.25,0,1.14),p,seg=8)
    PEOPLE.append((p,LG,rnd.uniform(0,6)))
# stadium: smooth dark glass bowl with light bands, plus the field door
blk=bpy.data.materials.new('blk'); blk.use_nodes=True; b=blk.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.012,.012,.014,1); b.inputs['Roughness'].default_value=.14; b.inputs['Metallic'].default_value=.3; b.inputs['Coat Weight'].default_value=.6
roofm=m('roofm',(.55,.55,.56),.45,.1,0,.05,grime=.2); band=emis('band',(1,.80,.55),2.2); band.cycles.emission_sampling='NONE'
def ell(prof,mt,seg=96,cap=False):
    V=[];F=[]
    for r,z in prof:
        for k in range(seg): a=2*math.pi*k/seg; c,s=math.cos(a),math.sin(a); q=(abs(c)**2.6+abs(s)**2.6)**(-1/2.6); V.append((r*1.00*q*c,150+r*1.12*q*s,z))
    for j in range(len(prof)-1):
        for k in range(seg): F.append((j*seg+k,j*seg+(k+1)%seg,(j+1)*seg+(k+1)%seg,(j+1)*seg+k))
    if cap: F.append(tuple((len(prof)-1)*seg+k for k in range(seg)))
    me=bpy.data.meshes.new('ell'); me.from_pydata(V,[],F); return obj(me,mt,'ell',smooth=True)
ell([(104,-1.4),(109,9),(116,24),(121,38),(118,47),(108,52)],blk); ell([(108,52),(92,57),(60,61),(20,63)],roofm,cap=True)
for r,z in((110.4,11.5),(117.2,27),(121.3,40)): ell([(r+.35,z),(r+.35,z+.45)],band)
DOOR=-0.; DY=20.
box(92,26,13,blk,(0,DY+13,RT+6.4)); box(78,.5,6.2,emis('hole',(.0,.0,.0),0),(0,DY-.1,RT+2.9)); 
for z in(6.1,): box(80,.8,.5,fas,(0,DY-.4,RT+z))
for sx in(-1,1): box(.8,.8,6.2,fas,(sx*39.6,DY-.4,RT+3))
box(74,.3,.12,band,(0,DY-.5,RT+5.75))
# mountains
def ridge(y,h,seed,col,x0=-4500,x1=4500,n=520):
    r=random.Random(seed); ph=[(r.uniform(0,6.28),r.uniform(.6,1.4)) for _ in range(9)]; V=[];F=[]
    for i in range(n+1):
        x=x0+(x1-x0)*i/n; z=h*(.55+sum(math.sin(x*.0032*(k+1)*w+p)/(k+1.6) for k,(p,w) in enumerate(ph))*.30); V+=[(x,y,-30),(x,y,max(6,z))]
    for i in range(n): F.append((2*i,2*i+2,2*i+3,2*i+1))
    me=bpy.data.meshes.new('ridge'); me.from_pydata(V,[],F); mm=emis('rg%d'%seed,col,1.); mm.cycles.emission_sampling='NONE'; RID.append(mm.node_tree.nodes['Emission']); return obj(me,mm,'ridge')
RID=[]; ridge(1500,190,3,(.40,.24,.26)); ridge(1150,120,8,(.27,.15,.17))
# ---------- GRID: the running gear alone, exactly 540 wheels on 13 rails
GRDc=bpy.data.collections.new('GRD'); sc.collection.children.link(GRDc); CUR[0]=GRDc
gm=mat('gwheel',(.34,.32,.30),.35,.9,.1,22,grime=.4); nt=gm.node_tree; N,L=nt.nodes,nt.links; b=N['Principled BSDF']; oi=N.new('ShaderNodeObjectInfo'); L.new(oi.outputs['Alpha'],b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value=(1,.30,.045,1); gm.cycles.emission_sampling='NONE'
GWM=WM.copy(); GWM.materials.clear(); GWM.materials.append(gm); GW=[]
for i in range(42):
    for k,x in enumerate(RX):
        if i==41 and k not in(0,2,4,6,8,10,12): continue
        ob=bpy.data.objects.new('gw',GWM); link(ob); ob.location=(x,-60.+2.93*i,RT+RW); ob.rotation_euler=(0,0,math.pi/2); ob.color=(1,1,1,0); GW.append(ob)
assert len(GW)==540
for x in RX: box(.075,150,.05,shiny,(x,0,RT-.025)); box(.16,150,.02,raily,(x,0,RT-.12)); box(.03,150,.08,raily,(x,0,RT-.075))
box(160,220,.1,m('gfloor',(.10,.095,.09),.35,.1,.2,.8,grime=.5),(0,0,RT-.18))
CUR[0]=sc.collection
# ---------- light rigs
def lamp(kind,loc,tgt,e,col,size=1.,ang=60):
    l=bpy.data.lights.new('l',kind); l.energy=e; l.color=col
    if kind=='SPOT': l.spot_size=math.radians(ang); l.spot_blend=.8; l.shadow_soft_size=size
    elif kind=='AREA': l.size=size
    else: l.angle=math.radians(size)
    o=link(bpy.data.objects.new('l',l)); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_glossy=(kind!='AREA'); return o
KEY=lamp('SPOT',(-.4,-3.0,3.2),(1.5,0,-.3),760,(1,.72,.42),.25,60); FILL=lamp('AREA',(3.4,-2.6,-.55),(1.6,.3,-1.0),105,(1,.66,.38),.9); RIML=lamp('AREA',(1.8,2.4,1.5),(1.5,0,0),46,(1,.82,.58),.9)
U1=lamp('AREA',(1.6,2.4,-.60),(1.6,.3,-1.1),30,(1,.70,.42),.7); U2=lamp('AREA',(9,2.9,-.50),(9,1.5,-1.25),150,(1,.66,.36),1.3); U3=lamp('AREA',(21,2.9,-.50),(21,1.5,-1.25),260,(1,.72,.44),1.8); U4=lamp('AREA',(36,2.9,-.50),(36,1.5,-1.25),500,(1,.80,.55),2.5); MOTL=lamp('AREA',(4.2,-1.7,-.35),(4.6,0,-1.0),26,(1,.80,.56),.6)
WL=[lamp('AREA',(6+6*i,2.9,-.78),(6+6*i,.42,-1.02),34,(1,.70,.40),.55) for i in range(7)]+[lamp('AREA',(9+6*i,3.0,-.78),(9+6*i,5.52,-1.02),30,(1,.66,.36),.55) for i in range(6)]
RIG=[(o,Vector(o.location),o.data.energy) for o in(KEY,FILL,RIML,U1,U2,U3,U4,MOTL,*WL)]
GK=lamp('AREA',(-30,-75,16),(0,-20,0),2600,(1,.66,.38),16)
SUN=lamp('SUN',(0,0,50),(0,0,0),0,(1,.72,.45),.6)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; N,L=nt.nodes,nt.links; bg=N['Background']; g=N.new('ShaderNodeTexCoord'); sp=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Generated'],sp.inputs[0]); mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-.02; mr.inputs[2].default_value=.55; L.new(sp.outputs[2],mr.inputs[0]); SKY=N.new('ShaderNodeValToRGB'); L.new(mr.outputs[0],SKY.inputs[0]); L.new(SKY.outputs[0],bg.inputs[0]); cr_=SKY.color_ramp; cr_.elements.new(.18); cr_.elements.new(.5)
BG=bg.inputs[1]
cam=bpy.data.cameras.new('cam'); CAM=bpy.data.objects.new('cam',cam); sc.collection.objects.link(CAM); sc.camera=CAM; cam.clip_start=.004; cam.clip_end=4000; cam.sensor_fit='VERTICAL'; cam.sensor_height=24; cam.dof.use_dof=True
def look(p,t,lens,fst=5.,foc=None,roll=0):
    p,t=Vector(p),Vector(t); CAM.location=p; CAM.rotation_euler=((t-p).to_track_quat('-Z','Y').to_matrix().to_4x4()@Matrix.Rotation(roll,4,'Z')).to_euler(); cam.lens=lens; cam.dof.focus_distance=foc or (t-p).length; cam.dof.aperture_fstop=fst
def mode(kind,k=0.):
    """night: dark stadium, amber rig. day: k 0..1 = first light .. sun up"""
    n=kind in('night','grid')
    for o in BOK: o.hide_render=not n or kind=='grid'
    SECc.hide_render=kind=='wide'; WIDc.hide_render=kind!='wide'; GRDc.hide_render=kind!='grid'
    if kind=='grid': SECc.hide_render=True; n=True
    for o,l_,e in RIG: o.data.energy=e if n and kind!='grid' else 0
    GK.data.energy=6500 if kind=='grid' else 0
    E3=SKY.color_ramp.elements; mixc=lambda a,b: tuple(lerp(x,y,k) for x,y in zip(a,b))+(1,)
    if n:
        for e in E3: e.color=(.10,.080,.062,1)
        BG.default_value=.12; SUN.data.energy=0
    else:
        E3[0].color=mixc((.85,.30,.12),(1.0,.62,.34)); E3[1].color=mixc((.42,.16,.17),(.86,.60,.46)); E3[2].color=mixc((.10,.075,.15),(.42,.50,.62)); E3[3].color=mixc((.018,.022,.060),(.16,.28,.50))
        BG.default_value=lerp(.30,.85,k); el=math.radians(lerp(1.,15,k)); az=math.radians(lerp(-22,-34,k)); d=Vector((math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),math.sin(el))); SUN.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); SUN.data.energy=lerp(.05,6.2,min(1,k*1.5)); SUN.data.color=mixc((1,.36,.12),(1,.66,.36))[:3]
        for r_,c0,c1 in((RID[0],(.20,.10,.14),(.62,.42,.38)),(RID[1],(.09,.045,.07),(.42,.25,.22))): r_.inputs[0].default_value=mixc(c0,c1); r_.inputs[1].default_value=lerp(.5,.95,k)
def roll(d):
    """tray has moved d metres along +x; wheels roll without slipping"""
    TR.location=(d,0,0)
    for w_ in WHEELS: w_.rotation_euler=(0,d/RW,0)
    FAN.rotation_euler=(d*60,0,0)
    for o,l_,e in RIG: o.location=l_+Vector((d,0,0))
def water(t,on=1.,t0=16.3):
    for o,x,ph,sp_ in DROPS:
        v=(t-t0)*.30*sp_-ph; dx=min(DR,key=lambda q:abs(q-x))
        if on<=0 or v<0: o.location=(0,0,-5); continue
        u=v%1.; z=lerp(-.152,-.235,min(1,u/.62)); xx=x+.012*math.sin(u*14+ph*9)
        if u>.62: v=(u-.62)/.38; s=ease(v); xx=lerp(xx,dx+(.03 if x>dx else -.03),s); z=lerp(-.235,-.272,s*s)
        o.location=(xx,-.004,z); o.scale=(1,1,1.35) if u<.62 else (1.4,1,.8)
def people(t):
    for p,LG,ph in PEOPLE:
        for k,h in enumerate(LG): h.rotation_euler=((.10 if k else -.10)*math.sin(t*2.2+ph),0,0)
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=int(os.environ.get('SPP','28')); cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.max_bounces=5; cy.transparent_max_bounces=6; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.05; cy.sample_clamp_indirect=3
sc.render.resolution_x,sc.render.resolution_y=540,960; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.7; sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=95; sc.render.use_persistent_data=False   # True left black materials after collection switches on some runners
