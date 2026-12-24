"""Look test on the field set: three shots, 1080p, scanned materials, real smoke."""
import sys,os; sys.path[:0]=[os.path.abspath('../hb2_train'),os.path.abspath('../../studio')]
from field import *; import look as K2; from look import pbr,smoke,Shots,aim,render_blur,bevel_all
FPS=24; V=.0559
pbr(beam,'rust',1.1,metal=(.15,.0),layer='paintmetal',layer_scale=.9,lo=.50,hi=.53,val=.75,rough=(.35,.95),nrm=1.2)
pbr(whl,'steel',2.2,metal=(.95,.25),layer='rust',layer_scale=2.0,lo=.55,hi=.70,val=.80,rough=(.25,.80),nrm=.7)
pbr(shiny,'scratch',2.6,tint=(.66,.64,.60),tintf=.5,metal=.85,val=1.7,rough=(.24,.50),nrm=.3,dirt=False)
tread=mat('tread',(.6,.58,.55)); pbr(tread,'scratch',3.,tint=(.66,.64,.60),tintf=.5,metal=.9,val=1.8,rough=(.20,.42),nrm=.3,dirt=False)
WM.materials.append(tread)
for pl_ in WM.polygons:
    c_=pl_.center; rr_=math.hypot(c_.x,c_.z); pl_.use_smooth=rr_>.155 and abs(pl_.normal.y)<.5
    if rr_>RW-.004 and abs(pl_.normal.y)<.5: pl_.material_index=1
pbr(raily,'rust',1.6,metal=.25,val=.62,rough=(.45,1.),nrm=1.4); pbr(mot,'paintmetal',2.2,tint=(.10,.26,.36),tintf=.85,metal=(.1,.8),layer='steel',layer_scale=2.,lo=.60,hi=.66,val=.75,rough=(.3,.8))
pbr(conc,'concrete',.55,metal=0.,val=.70,rough=(.55,1.),nrm=1.3); pbr(floor,'concfloor',.42,metal=0.,val=.55,rough=(.18,.85),nrm=1.,wet=.25); pbr(soil,'soil',1.5,metal=0.,val=.80,sat=1.25,rough=(.7,1.),nrm=2.2); pbr(sand,'sand',1.5,tint=(.42,.34,.24),tintf=.65,metal=0.,val=.62,rough=(.7,1.),nrm=1.8); pbr(peb,'gravel',5.,tint=(.50,.43,.34),tintf=.5,metal=0.,val=1.5,dirt=False,rough=(.5,1.),nrm=1.); pbr(pvc,'plastic',2.,tint=(.72,.70,.64),tintf=.6,metal=0.,val=.95,rough=(.25,.7),nrm=.5)
# extra build detail on the hero bay: rail clips, bolts, plates, hoses, stencils, dust
CUR[0]=SECc; r7=random.Random(21); bolt=lambda x,y,z,rx,r=.010,h=.012,p=None: cyl(r,h,shiny if r7.random()<.35 else raily,(x,y,z),p,rot=(rx,0,r7.uniform(0,1)),seg=6,smooth=False)
y0=RY[0]
for i in range(18):
    x=-2.4+i*.45
    for s_ in(-1,1): box(.075,.055,.018,raily,(x,y0+s_*.062,RT-.112),None,rot=(s_*.18,0,0),bev=.004); bolt(x,y0+s_*.078,RT-.098,0.,.012,.022); cyl(.017,.004,shiny,(x,y0+s_*.078,RT-.106),seg=14)
    box(.16,.34,.022,raily,(x,y0,RT-.150),bev=.003)
for k,x in enumerate((-1.5,1.5,4.5)):
    for sx in(-1,1):
        for sz in(-1,1): bolt(x+sx*.045,y0-.118-.006,RT+RW+.19+sz*.022,math.pi/2,.0085,.014,TR)
    box(.24,.012,.20,beam,(x+.32,y0-.045,-.62),TR,bev=.003); box(.24,.012,.20,beam,(x-.32,y0-.045,-.62),TR,bev=.003)
    for sx in(-.40,-.32,-.24,.24,.32,.40):
        for sz in(-.07,.07): bolt(x+sx,y0-.055,-.62+sz,math.pi/2,.011,.012,TR)
for zc_,rr_ in((-.80,.011),(-.835,.007)): tube([(-3+.5*i,y0-.13-.02*math.sin(i*1.9),zc_-.025*abs(math.sin(i*1.57+rr_*90))) for i in range(18)],rr_,M['black'],TR)
for i in range(9): box(.03,.05,.07,shiny,(-2.75+i,y0-.115,-.80),TR,bev=.002)
box(.20,.09,.15,pbr(mat('jb',(.4,.4,.38)),'paintmetal',1.6,tint=(.42,.42,.38),tintf=.7,metal=(.1,.7),layer='rust',layer_scale=1.4,lo=.60,hi=.66,val=.8),(2.35,y0-.11,-.64),TR,bev=.008)
for sx in(-.08,.08):
    for sz in(-.055,.055): bolt(2.35+sx,y0-.158,-.64+sz,math.pi/2,.006,.006,TR)
def stencil(txt,x,z,size,mt=None):
    cu=bpy.data.curves.new('st','FONT'); cu.body=txt; cu.size=size; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.materials.append(mt or yel); o_=link(bpy.data.objects.new('st',cu),TR); o_.location=(x,y0-.0125,z); o_.rotation_euler=(math.pi/2,0,0)
stencil('WHEEL 217',.62,-.62,.075); stencil('RAIL 1',3.35,-.62,.075); stencil('9,500 TONS',2.95,-.40,.0)if 0 else None
bmx=bmesh.new()
for i in range(3200):                                       # grit along the rail foot and floor
    a_=r7.gauss(0,.085); mtx=Matrix.Translation((r7.uniform(-1.6,3.8),y0+(.11 if r7.random()<.5 else -.12)+a_*.6,RT-.153+r7.uniform(0,.002)))@Matrix.Rotation(r7.uniform(0,6),4,'Z')@Matrix.Diagonal((*[r7.uniform(.0012,.0055)*q for q in(1.3,.9,.7)],1)); bmesh.ops.create_icosphere(bmx,subdivisions=1,radius=1,matrix=mtx)
me=bpy.data.meshes.new('grit'); bmx.to_mesh(me); obj(me,peb,'grit')
CUR[0]=sc.collection
bevel_all(SECc)
mode('night')
for o,l_,e in RIG: o.data.energy=0
for o in BOK: o.hide_render=True
BG.default_value=.035
SMK,SMAP=smoke((14,7.4,3.4),(2,4.35,-.2),.10,.9,.62)
def L_(kind,loc,tgt,e,col,size,ang=50): o=lamp(kind,loc,tgt,e,col,size,ang); return o
B1=L_('SPOT',(4.6,5.2,-.72),(1.35,.2,-1.02),900,(1,.62,.28),.10,46); B2=L_('SPOT',(-2.6,4.6,-.70),(1.5,.3,-1.0),300,(1,.70,.40),.10,44); TOPB=L_('SPOT',(.4,1.6,3.0),(1.6,-.1,-.1),380,(1,.80,.55),.16,42)
TEAL=L_('AREA',(-1.2,-2.4,.2),(1.5,.2,-.9),34,(.30,.62,.78),1.4); KICK=L_('AREA',(3.3,-1.5,-.72),(1.6,.3,-1.0),26,(1,.66,.36),.5); MAC=L_('AREA',(2.25,-.10,-.93),(1.72,.40,-1.2),3.2,(1,.72,.42),.16); FACE=L_('SPOT',(3.4,-3.0,1.5),(1.5,0,-.35),150,(1,.78,.52),.18,48); GLN=L_('AREA',(3.2,2.4,-.55),(1.6,.4,-1.2),30,(1,.74,.46),.8); GLN.visible_glossy=True; GLN.visible_camera=False; GTOP=L_('AREA',(1.6,1.7,.9),(1.6,0,.0),26,(1,.86,.62),.8)
S_=Shots(); DUR=[2.6,2.6,3.0]; CUTT=[0,2.6,5.2,8.2]; WC=Vector((1.5,y0,RT+RW))
def state(t):
    d=V*t*1.6; TR.location=(d,0,0)
    for w_ in WHEELS: w_.rotation_euler=(0,d/RW,0)
    SMAP.inputs['Location'].default_value=(t*.10,t*.03,-t*.07); wx=WC.x+d
    if t<CUTT[1]:                                           # 1. rack focus: rail bolt -> the wheel biting the rail
        u=t/2.6; p=S_.hand((2.24-.10*u,-.20,RT+.075),t); sh=S_.rack(p,(1.98,y0-.080,RT-.080),(wx+.10,y0-.02,RT+.105),u,34,1.8,.42,.30)
    elif t<CUTT[2]:                                         # 2. low dolly past the wheel, light raking through the spokes
        u=(t-CUTT[1])/2.6; sh=S_.dolly(S_.hand((.62+.62*u,-.98+.10*u,-1.10),t,2),S_.hand((.66+.62*u,-.98+.1*u,-1.10),t,2),(wx,y0,-.93+.02*u),u,30,2.2)
    else:                                                   # 3. crane: wheel -> steel -> soil -> grass
        u=(t-CUTT[2])/3.0; sh=S_.crane((1.95,-1.55,-.98),(1.78,-.62,.17),(wx,y0,-.92),(1.58,.06,.015),u,29,3.2)
    aim(CAM,sh)
MOV=[CAM,TR]+WHEELS[:6]
sc.render.resolution_x,sc.render.resolution_y=1080,1920; sc.cycles.samples=int(os.environ.get('SPP','32')); sc.view_settings.exposure=.55; sc.cycles.adaptive_threshold=.03
if __name__=='__main__':
    import time
    if sys.argv[1]=='prev':
        sc.render.resolution_percentage=int(os.environ.get('PCT','40')); os.makedirs('/tmp/hb/pv',exist_ok=True)
        for x in sys.argv[2].split(','): t0=time.time(); render_blur(state,float(x),FPS,MOV,f'/tmp/hb/pv/{float(x):06.2f}.jpg'); print('P',x,round(time.time()-t0,1),flush=True)
    else:
        i,n=int(sys.argv[2]),int(sys.argv[3]); out=os.environ['OUT_DIR']; os.makedirs(out,exist_ok=True)
        for q in list(range(int(8.2*FPS)))[i::n]: t0=time.time(); render_blur(state,q/FPS,FPS,MOV,f'{out}/f{q:05d}.jpg'); print(q,round(time.time()-t0,1),flush=True)
