"""Hotbox 3 sets: sideline at night, stadium with people in it, giant replay board, insurance cubicle."""
import sys,os; H0=os.path.dirname(os.path.abspath(__file__)); R0=os.path.join(H0,'../..'); sys.path[:0]=[R0+'/studio/human',R0+'/studio',R0+'/episodes/hb2_train']
from kitlite import *; import kitlite as K, human as HU, gear as G, look as LK, numpy as np
from human import Person,curl,ik,axrot,nrm,IX
COL={}
for n in('FIELD','BOWL','PLAY','REF','OFFICE','DENT','MANY','GRS'): COL[n]=bpy.data.collections.new(n); sc.collection.children.link(COL[n])
CUR=[COL['FIELD']]
def link(o,par=None):
    CUR[0].objects.link(o)
    if par: o.parent=par
    return o
K.link=link
rnd=random.Random(4)
# ---------- painted grass: x>0 is out of bounds (white border), yard lines every 5 yd across y
def paint_nodes(N,L):
    g=N.new('ShaderNodeNewGeometry'); s=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],s.inputs[0]); nz=G._noise(N,L,70,4,g.outputs['Position']); wob=G._math(N,L,'MULTIPLY',G._math(N,L,'SUBTRACT',nz,.5),.030)
    x=G._math(N,L,'ADD',s.outputs[0],wob); y=G._math(N,L,'ADD',s.outputs[1],wob); border=G._math(N,L,'MULTIPLY',G._math(N,L,'GREATER_THAN',x,0.),G._math(N,L,'LESS_THAN',x,1.83))
    fr=G._math(N,L,'FRACT',G._math(N,L,'ADD',G._math(N,L,'DIVIDE',G._math(N,L,'ADD',y,2.0),4.572),100)); yl=G._math(N,L,'LESS_THAN',fr,.0222); yl=G._math(N,L,'MULTIPLY',yl,G._math(N,L,'LESS_THAN',x,-.10))
    f1=G._math(N,L,'FRACT',G._math(N,L,'ADD',G._math(N,L,'DIVIDE',G._math(N,L,'ADD',y,2.0),.9144),100)); hs=G._math(N,L,'MULTIPLY',G._math(N,L,'LESS_THAN',f1,.11),G._math(N,L,'MULTIPLY',G._math(N,L,'LESS_THAN',x,-.12),G._math(N,L,'GREATER_THAN',x,-.73)))
    p=G._math(N,L,'MAXIMUM',border,G._math(N,L,'MAXIMUM',yl,hs)); cov=G._mr(N,L,G._noise(N,L,26,6,g.outputs['Position'],.7),.30,.44,.35,1.); st=G._math(N,L,'GREATER_THAN',G._math(N,L,'FRACT',G._math(N,L,'ADD',G._math(N,L,'DIVIDE',G._math(N,L,'ADD',s.outputs[1],2.),9.144),100)),.5)
    return G._math(N,L,'MULTIPLY',p,cov),st,g.outputs['Position']
def grass_mat():
    m=bpy.data.materials.new('blade'); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; N.clear(); p,st,pos=paint_nodes(N,L); tc=N.new('ShaderNodeTexCoord'); s=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'],s.inputs[0]); up=G._mr(N,L,s.outputs[2],0,.036); col=G._mix(N,L,up,(.022,.050,.010),(.145,.300,.040)); col=G._mix(N,L,G._math(N,L,'MULTIPLY',st,.55),col,(.09,.21,.030)); v=G._mr(N,L,G._noise(N,L,55,3,pos),.3,.7,.6,1.45); hs=N.new('ShaderNodeHueSaturation'); L.new(v,hs.inputs['Value']); L.new(col,hs.inputs['Color']); c=G._mix(N,L,G._math(N,L,'MULTIPLY',p,G._mr(N,L,up,.05,.5)),hs.outputs[0],(.80,.81,.78))
    d=N.new('ShaderNodeBsdfDiffuse'); t=N.new('ShaderNodeBsdfTranslucent'); g=N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.32; [L.new(c,q.inputs[0]) for q in(d,t)]; a=N.new('ShaderNodeMixShader'); a.inputs[0].default_value=.38; L.new(d.outputs[0],a.inputs[1]); L.new(t.outputs[0],a.inputs[2]); b=N.new('ShaderNodeMixShader'); b.inputs[0].default_value=.06; L.new(a.outputs[0],b.inputs[1]); L.new(g.outputs[0],b.inputs[2]); o=N.new('ShaderNodeOutputMaterial'); L.new(b.outputs[0],o.inputs[0]); return m
def turf_mat():
    m,N,L,b=G.nt_('turf'); p,st,pos=paint_nodes(N,L); c=G._mix(N,L,G._noise(N,L,240,3,pos),(.016,.055,.007),(.045,.120,.014)); c=G._mix(N,L,G._math(N,L,'MULTIPLY',st,.5),c,(.052,.140,.018)); c=G._mix(N,L,G._mr(N,L,G._noise(N,L,.9,7,pos,.7),.55,.75,0,.6),c,(.10,.085,.030)); c=G._mix(N,L,p,c,(.46,.47,.45)); L.new(c,b.inputs['Base Color']); b.inputs['Roughness'].default_value=.85; b.inputs['Specular IOR Level'].default_value=.2; G._bump(N,L,b,[(G._noise(N,L,320,3,pos),.9,.012)]); return m
GM,TM_=grass_mat(),turf_mat()
def blades(n,sx,sy,h0,h1,w,seed,segs=3):
    r=random.Random(seed); V=[];F=[]
    for i in range(n):
        x,y=r.uniform(0,sx),r.uniform(0,sy); a=r.uniform(0,6.283); h=r.uniform(h0,h1); ln=r.uniform(.1,.6)*h; d=r.uniform(0,6.283); ca,sa=math.cos(a),math.sin(a); wi=w*r.uniform(.7,1.2); b=len(V)
        for k in range(segs): f=k/segs; ww=wi*(1-f*.55); ox,oy=ln*f*f*math.cos(d),ln*f*f*math.sin(d); V+=[(x+ox-ca*ww,y+oy-sa*ww,h*f),(x+ox+ca*ww,y+oy+sa*ww,h*f)]
        V.append((x+ln*math.cos(d),y+ln*math.sin(d),h*.97)); F+=[(b+2*k,b+2*k+1,b+2*k+3,b+2*k+2) for k in range(segs-1)]+[(b+2*segs-2,b+2*segs-1,b+2*segs)]
    me=bpy.data.meshes.new('bl'); me.from_pydata(V,[],F); me.materials.append(GM); return me
me=bpy.data.meshes.new('ground'); me.from_pydata([(-70,-70,0),(14,-70,0),(14,70,0),(-70,70,0)],[],[(0,1,2,3)]); GROUND=obj(me,TM_,'ground')
CUR[0]=COL['GRS']; T3=[blades(5200,.5,.5,.022,.038,.0014,s) for s in(1,2,3)]; GRASS=[]
for i in range(-26,8):
    for j in range(-14,44):
        ob=bpy.data.objects.new('gt',T3[rnd.randrange(3)]); ob.location=(i*.5,j*.5,-.001); link(ob); GRASS.append(ob)
CUR[0]=COL['FIELD']
wp=mat('fnum',(.78,.79,.76),.8,0,.4,60,grime=.4)
for y,t in((-2.0,'40'),(7.144,'50'),(16.29,'40'),(25.43,'30')):
    cu=bpy.data.curves.new('n','FONT'); cu.body=t; cu.font=bpy.data.fonts.load(G.FONT) if 'FF' not in globals() else FF; FF=cu.font; cu.size=2.4; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.materials.append(wp); o=link(bpy.data.objects.new('n',cu)); o.location=(-10.8,y+.05,.030); o.rotation_euler=(0,0,-math.pi/2)
# ---------- stadium bowl with people
CUR[0]=COL['BOWL']; conc=mat('stand',(.085,.082,.080),.85,0,.3,2,grime=.4); wallm=mat('wallm',(.030,.032,.040),.5,.1,.1,3)
def crowd_mat():
    m,N,L,b=G.nt_('fan'); oi=N.new('ShaderNodeObjectInfo'); r=N.new('ShaderNodeValToRGB'); r.color_ramp.interpolation='CONSTANT'; e=r.color_ramp.elements; cols=[(.62,.20,.03),(.55,.52,.46),(.05,.05,.06),(.58,.17,.02),(.13,.09,.24),(.30,.30,.32),(.60,.22,.05),(.10,.13,.20)]
    while len(e)<len(cols): e.new(.5)
    for k,c in enumerate(cols): e[k].position=k/len(cols); e[k].color=(*c,1)
    L.new(oi.outputs['Random'],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.8; return m
fan=crowd_mat(); fskin=mat('fskin',(.38,.22,.15),.6,0,0,9); fpant=mat('fpant',(.04,.05,.08),.8,0,0,9)
def fan_mesh(k):
    """low-poly real body, one mesh, arms up / shouting / pointing"""
    P=Person('A' if k%3 else 'C',.90,'ref',mats=dict(jersey=fan,pants=fpant,skin=fskin),name=f'fan{k}',coll=COL['BOWL'],seed=k); r=random.Random(k); po=dict(root=(0,0,.90))
    up=lambda s,a,b: po.update({f'upperarm_{s}':a,f'lowerarm_{s}':b}); 
    ps=[((.5,-.3,.8),(.1,-.2,1)),((.6,-.7,.2),(.0,-.9,.6)),((.35,-.2,-1),(-.1,-.9,.1)),((.8,-.2,.5),(-.3,-.1,1))]
    for s,g in(('l',1),('r',-1)): a,b=ps[(k+(s=='r')*r.randrange(3))%4]; up(s,(a[0]*g,a[1],a[2]),(b[0]*g,b[1],b[2]))
    P.pose(po); objs=[P.objs[t] for t in('jersey','pants','skin')]; dg=bpy.context.evaluated_depsgraph_get(); bm=bmesh.new(); mats=[fan,fpant,fskin]
    for i,o in enumerate(objs):
        o.modifiers.clear(); d=o.modifiers.new('d','DECIMATE'); d.ratio=.05 if i<2 else .16; dg.update(); m2=o.evaluated_get(dg).to_mesh(); n0=len(bm.faces); bm.from_mesh(m2); bm.faces.ensure_lookup_table()
        for f in bm.faces[n0:]: f.material_index=i; f.smooth=True
    # hair or cap so heads read as heads
    hd=P.tip('head'); mt=Matrix.Translation(Vector(hd.tolist())+Vector((0,0,-.065)))@Matrix.Diagonal((.088,.105,.080,1)); n0=len(bm.faces); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1,matrix=mt); bm.faces.ensure_lookup_table()
    for f in bm.faces[n0:]: f.material_index=0 if k%2 else 1; f.smooth=True
    me=bpy.data.meshes.new('fanm'); bm.to_mesh(me); [me.materials.append(m) for m in mats]; [bpy.data.objects.remove(o) for o in objs]; return me
FANS=[fan_mesh(k) for k in range(8)]; CROWD=[]
def stand(p0,ax,out,n_rows,width,z0,rise=.44,run=.82,step=.56,row0=0,dens=.95):
    """rows of steps along ax, climbing towards out"""
    ax,out=Vector(ax),Vector(out); ang=math.atan2(-out.x,out.y)
    for r in range(n_rows):
        c=Vector(p0)+out*(r*run); z=z0+r*rise; b=box(width,run*1.02,.44,conc,(c.x,c.y,z-.22)); b.rotation_euler=(0,0,math.atan2(ax.y,ax.x)); n=int(width/step)
        for i in range(n):
            if rnd.random()>dens or (i%26)==0: continue
            q=c+ax*(-width/2+(i+.5)*step+rnd.uniform(-.08,.08))-out*.12; o=bpy.data.objects.new('f',FANS[rnd.randrange(8)]); o.location=(q.x,q.y,z-.02); o.rotation_euler=(rnd.uniform(-.06,.10),0,ang+math.pi+rnd.uniform(-.35,.35)+math.pi); s_=rnd.uniform(.92,1.06); o.scale=(s_,s_,s_*rnd.uniform(.94,1.04)); link(o); CROWD.append((o,o.location.z,rnd.uniform(0,6.28),rnd.random()))
# end stand beyond the far end line, home stand behind our sideline, far-side stand
stand((-18,62,0),(1,0,0),(0,1,0),30,92,1.6); stand((-18,90,0),(1,0,0),(0,1,0),20,100,17.5)
stand((13.5,14,0),(0,1,0),(1,0,0),26,110,1.6); stand((-64,14,0),(0,1,0),(-1,0,0),26,110,1.6); stand((-92,14,0),(0,1,0),(-1,0,0),16,110,16.5)
box(96,.4,1.7,wallm,(-18,61.3,.85)); box(.4,112,1.7,wallm,(12.8,14,.85)); box(.4,112,1.7,wallm,(-63.3,14,.85))
ribm=emis('rib',(1,.42,.08),1.6); ribm.cycles.emission_sampling='NONE'
for loc,rot,w_ in(((-18,88.6,16.6),0,96),((-89.8,14,15.7),math.pi/2,108)): b=box(w_,.3,1.1,ribm,loc); b.rotation_euler=(0,0,rot)
def sign(t,loc,rot,size,m):
    cu=bpy.data.curves.new('s','FONT'); cu.body=t; cu.font=FF; cu.size=size; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=.02; cu.materials.append(m); o=link(bpy.data.objects.new('s',cu)); o.location=loc; o.rotation_euler=rot; return o
whe=emis('whe',(1,.93,.8),2.4); whe.cycles.emission_sampling='NONE'; blk=mat('blk',(.012,.012,.014),.5,0,.0,3)
# light towers: a bright grid that goes to bokeh, real light comes from big spots
bulb=emis('bulb',(1,.90,.74),42.); bulb.cycles.emission_sampling='NONE'; TOW=[(-52,86,33),(20,86,33),(28,-24,33),(-78,-24,33),(-86,54,33),(28,46,33)]
for x,y,z in TOW:
    e=E_('tw'); e.location=(x,y,z); d=(Vector((-10,14,0))-Vector((x,y,z))); e.rotation_euler=d.to_track_quat('-Y','Z').to_euler(); cyl(.5,z*2,blk,(0,.8,-z),e,seg=10); box(9,.3,4.6,blk,(0,.3,0),e)
    for i in range(8):
        for j in range(4): cyl(.40,.12,bulb,(-3.85+i*1.1,.05,-1.65+j*1.1),e,rot=(math.pi/2,0,0),seg=14)
# ---------- replay board
BRD=E_('board'); BRD.location=(-18,104,31); SW,SH=30.,16.9; box(SW+2.4,1.4,SH+2.4,blk,(0,.8,0),BRD)
scm=bpy.data.materials.new('screen'); scm.use_nodes=True; N,L=scm.node_tree.nodes,scm.node_tree.links; N.clear(); SIMG=N.new('ShaderNodeTexImage'); SIMG.extension='EXTEND'; em=N.new('ShaderNodeEmission'); em.inputs[1].default_value=2.2; o_=N.new('ShaderNodeOutputMaterial'); L.new(SIMG.outputs[0],em.inputs[0]); L.new(em.outputs[0],o_.inputs[0]); scm.cycles.emission_sampling='NONE'
me=bpy.data.meshes.new('scr'); me.from_pydata([(-SW/2,0,-SH/2),(SW/2,0,-SH/2),(SW/2,0,SH/2),(-SW/2,0,SH/2)],[],[(0,1,2,3)]); u=me.uv_layers.new(name='u'); u.data.foreach_set('uv',[0,0,1,0,1,1,0,1]); SCR=obj(me,scm,'scr',BRD)
sign('REPLAY',(-18,103.1,41.2),(math.pi/2,0,0),2.0,whe); [box(1.0,1.0,24,blk,(-18+sx*11,104.8,12)) for sx in(-1,1)]
# haze
CUR[0]=sc.collection
# ---------- light rig
def lamp(kind,loc,tgt,e,col,size=1.,ang=60,coll=None):
    l=bpy.data.lights.new('l',kind); l.energy=e; l.color=col
    if kind=='SPOT': l.spot_size=math.radians(ang); l.spot_blend=.7; l.shadow_soft_size=size
    elif kind=='AREA': l.size=size
    o=bpy.data.objects.new('l',l); (coll or sc.collection).objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
FL_=[lamp('SPOT',(-34,48,30),(0,2,.5),105000,(1,.80,.58),1.6,40,COL['FIELD']),lamp('SPOT',(24,34,26),(0,2,.5),52000,(.62,.80,1),1.6,46,COL['FIELD']),lamp('SPOT',(-30,-30,28),(-1,3,.5),42000,(1,.72,.48),2.,44,COL['FIELD'])]
WASH=[lamp('AREA',(-18,40,42),(-18,72,8),30000,(1,.78,.56),24,60,COL['BOWL']),lamp('AREA',(-6,14,38),(26,14,8),22000,(1,.80,.60),24,60,COL['BOWL']),lamp('AREA',(-44,14,38),(-76,14,8),24000,(.75,.82,1),24,60,COL['BOWL']),lamp('AREA',(-26,16,46),(-26,14,0),16000,(1,.86,.70),34,60,COL['BOWL'])]
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; BG=w.node_tree.nodes['Background']; BG.inputs[0].default_value=(.030,.026,.050,1); BG.inputs[1].default_value=.8
cam=bpy.data.cameras.new('cam'); CAM=bpy.data.objects.new('cam',cam); sc.collection.objects.link(CAM); sc.camera=CAM; cam.clip_start=.004; cam.clip_end=600; cam.sensor_fit='VERTICAL'; cam.sensor_height=24
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=int(os.environ.get('SPP','24')); cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.max_bounces=4; cy.diffuse_bounces=2; cy.glossy_bounces=2; cy.transparent_max_bounces=6; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.04; cy.sample_clamp_indirect=3
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.35; sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=95; sc.render.use_persistent_data=False
