"""Kyle's living room (day + new year's), Marcus's bathroom, Ben's bed, Tyler's bathroom."""
import sys,os; H0=os.path.dirname(os.path.abspath(__file__)); R0=H0+'/../..'; sys.path[:0]=[R0+'/studio/toys']
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
import toys as T, random
from boys import *
COL={}
for n in('GUYS','LIVING','DAY','NYE','BATH','SHOWER','BED','PHONE'): COL[n]=bpy.data.collections.new(n); sc.collection.children.link(COL[n])
FF=bpy.data.fonts.load(R0+'/kit/fonts/Poppins-Bold.ttf'); FM=bpy.data.fonts.load(R0+'/kit/fonts/Poppins-Medium.ttf')
def on(n): T.CUR[0]=COL[n]
def lamp(col_,kind,loc,tgt,e,col,size=.6,ang=70):
    l=bpy.data.lights.new('l',kind); l.energy=e; l.color=col
    if kind=='AREA': l.size=size
    elif kind=='SPOT': l.spot_size=math.radians(ang); l.shadow_soft_size=size; l.spot_blend=.8
    else: l.shadow_soft_size=size
    o=bpy.data.objects.new('l',l); COL[col_].objects.link(o); o.location=loc
    if tgt: o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o
rr=random.Random(5)
on('GUYS'); C=cast(); K_,TY,MA,BE=C['kyle'],C['tyler'],C['marcus'],C['ben']
# phones in right hands (hidden when not used), drinks in left hands
def phone(h): e=E(h,(0,-.040,-.062)); e.rotation_euler=(.10,0,0); rbox(.072,.010,.140,mat((.02,.02,.024),.3,coat=.5),(0,0,0),e,.006); g=rbox(.064,.002,.128,mat((.55,.75,1.),.4,emit=1.2),(0,-.0062,0),e,0); return e
def can(h,c): e=E(h,(0,-.045,.02)); cyl(.030,.105,mat(c,.3,metal=.4),(0,0,0),e,bev=.006); cyl(.026,.004,mat((.6,.6,.6),.3,metal=.9),(0,0,.053),e); cyl(.0305,.030,mat((.9,.88,.82),.5),(0,0,0),e); return e
PH={k:phone(t.arm['r'][2]) for k,t in C.items()}; CAN={k:can(C[k].arm['l'][2],(.10,.30,.16)) for k in('kyle','marcus')}; 
def cone(t,c,tilt=0.):
    e=E(t.head,(0,0,t.h[2]+(.055 if t.n=='marcus' else .030))); e.rotation_euler=(0,tilt,0); cyl(.075,.19,mat(c,.5),(0,0,.09),e,r2=.004); sphere(.022,mat((.95,.93,.88),.8),(0,0,.19),e)
    for k in range(5): a=k*1.9; q=k/5; sphere(.011,mat((.95,.85,.3),.5),(math.cos(a)*.075*(1-q)*.98,math.sin(a)*.075*(1-q)*.98,.02+.17*q),e,u=10,v=8)
    return e
HAT={'kyle':cone(K_,(.75,.10,.25)),'marcus':cone(MA,(.10,.42,.62),.22)}
def vis(e,v):
    e.hide_render=not v
    for c_ in e.children: vis(c_,v)
# ---------- living room: couch along x, camera on -y side
on('LIVING'); wall=mat((.40,.52,.50),.92); floor=mat((.36,.22,.13),.6); rbox(7,.1,3.4,wall,(0,.95,1.7),r=0); rbox(7,5,.1,floor,(0,-1.2,-.05),r=0); rbox(.1,5,3.4,mat((.36,.47,.45),.92),(-2.05,-1.2,1.7),r=0); rbox(.1,5,3.4,mat((.36,.47,.45),.92),(2.05,-1.2,1.7),r=0); rbox(7,.04,.14,mat((.82,.79,.72),.6),(0,.885,.07),r=.01)
rbox(3.1,1.7,.02,mat((.62,.30,.22),.95,bump=.8,scale=500),(0,-.75,.012),r=.008); rbox(2.8,1.4,.02,mat((.74,.60,.42),.95,bump=.8,scale=500),(0,-.75,.018),r=.008)
cs=mat((.30,.17,.12),.8,bump=.35); cs2=mat((.36,.21,.15),.8,bump=.35); rbox(2.5,.72,.24,cs,(0,.34,.22),r=.06); rbox(2.5,.24,.66,cs,(0,.72,.58),r=.10); [rbox(.24,.80,.44,cs,(g*1.26,.32,.36),r=.10) for g in(-1,1)]; [rbox(.79,.62,.15,cs2,(x,.28,.385),r=.06) for x in(-.80,0,.80)]; [rbox(.78,.18,.40,cs2,(x,.60,.62),r=.08,rot=(-.12,0,0)) for x in(-.80,0,.80)]
SEAT=.455
tb=mat((.50,.31,.17),.45,coat=.2); rbox(1.05,.48,.045,tb,(0,-.58,.30),r=.015); [cyl(.020,.28,tb,(sx*.45,-.58+sy*.17,.14)) for sx in(-1,1) for sy in(-1,1)]
def frame(x,z,w,h,c1,c2): rbox(w,.03,h,mat((.80,.72,.55),.5),(x,.88,z),r=.008); rbox(w-.06,.012,h-.06,mat((.88,.85,.78),.7),(x,.866,z),r=0); cyl(w*.20,.006,mat(c1,.7),(x-.03,.858,z+.03),rot=(math.pi/2,0,0)); rbox(w-.08,.008,h*.26,mat(c2,.7),(x,.857,z-h*.27),r=0)
frame(-.62,1.72,.46,.56,(.80,.36,.18),(.16,.30,.34)); frame(-1.16,1.60,.34,.40,(.84,.62,.22),(.52,.20,.16))
wx=.70; rbox(1.0,.06,1.14,mat((.86,.83,.77),.5),(wx,.90,1.62),r=.01)
lp=E(); lp.location=(-1.68,.55,0); cyl(.13,.03,mat((.08,.07,.07),.4),(0,0,.015),lp); cyl(.012,1.32,mat((.08,.07,.07),.4),(0,0,.68),lp); cyl(.17,.24,mat((.95,.80,.55),.8,emit=.9),(0,0,1.42),lp,r2=.11)
pt=E(); pt.location=(1.68,.52,0); cyl(.13,.24,mat((.72,.36,.22),.7),(0,0,.12),pt,r2=.16)
for k in range(13): a=k*2.4; L_=.34+.16*math.sin(k*1.7); V=[(0,0,0),(.05,.04*0+.035,L_*.45),(.16,.0,L_*.95),(.05,-.035,L_*.45)]; mesh(V,[(0,1,2),(0,2,3)],mat((.12,.34,.14),.55),pt,(0,0,.22),(0,-.10-.35*(k%3)/2,a),False)
# window glass: day sky / night city
on('DAY'); rbox(.86,.02,1.0,mat((.42,.66,.90),.6,emit=.8),(wx,.872,1.62),r=0)
for x,z,s_ in((-.18,1.85,.09),(-.06,1.88,.12),(.08,1.85,.08)): cyl(s_,.002,mat((.93,.95,.98),.8,emit=.55),(wx+x,.8585-s_*.03,z),rot=(math.pi/2,0,0))
on('NYE'); rbox(.86,.02,1.0,mat((.025,.035,.10),.6,emit=.5),(wx,.872,1.62),r=0)
for k in range(9):
    w_=.10; h_=rr.uniform(.22,.52); x=wx-.38+k*.095; rbox(w_,.006,h_,mat((.014,.016,.035),.8),(x,.860,1.12+h_/2),r=0)
    for q in range(int(h_/.07)):
        for u in(-.022,.022):
            if rr.random()<.55: rbox(.018,.003,.024,mat((1,.78,.38),.5,emit=2.2),(x+u,.856,1.16+q*.07),r=0)
FW=[]
for c_,x,z in(((1,.45,.25),-.20,1.90),((.45,.75,1),.16,1.98),((1,.85,.4),.02,1.80)):
    e=E(None,(wx+x,.852,z)); 
    for k in range(16): a=k*math.pi/8; r_=.05 if k%2 else .085; o=rbox(.006,.002,r_,mat(c_,.5,emit=7.),(math.sin(a)*r_*.75,0,math.cos(a)*r_*.75),e,0,(0,a,0))
    FW.append(e)
on('LIVING'); [rbox(.03,.03,1.0,mat((.86,.83,.77),.5),(wx,.846,1.62),r=.004),rbox(.86,.03,.03,mat((.86,.83,.77),.5),(wx,.846,1.62),r=.004)]
on('NYE')
wr=[(-2.0+4.0*k/60,.86,2.30-.16*abs(math.sin(k/60*math.pi*4))) for k in range(61)]
for k in range(0,61,2): sphere(.020,mat([(1,.35,.2),(1,.8,.35),(.35,.7,1),(.5,1,.5)][(k//2)%4],.4,emit=4.5),wr[k],u=12,v=8)
cu=bpy.data.curves.new('w','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.005; s_=cu.splines.new('POLY'); s_.points.add(60); [setattr(p,'co',(*q,1)) for p,q in zip(s_.points,wr)]; cu.materials.append(mat((.05,.10,.06),.6)); T.link(bpy.data.objects.new('w',cu))
ban=E(None,(-.0,.845,2.03)); 
for k,ch in enumerate('HAPPY NEW YEER'):
    if ch==' ': continue
    x=-1.06+k*.150-(0 if k<10 else 0); z=-.05*(1-((x)/1.1)**2)*1.6; rbox(.135,.006,.165,mat([(.80,.16,.22),(.90,.66,.20),(.14,.42,.50)][k%3],.7),(x-.52,0,z),ban,.006,(0,0,0)); text(ch,.13,mat((.95,.93,.86),.6),ban,(x-.52,-.0045,z),font=FF)
ban.scale=(.80,1,.80); ban.location=(.42,.825,1.98)
for x,y,c_ in((-.36,-.52,(.10,.30,.16)),(.02,-.68,(.10,.30,.16)),(.14,-.50,(.10,.30,.16))): cyl(.030,.105,mat(c_,.3,metal=.4),(x,y,.375),bev=.006); cyl(.0305,.030,mat((.9,.88,.82),.5),(x,y,.375))
cyl(.115,.055,mat((.80,.30,.16),.4,coat=.3),(.34,-.58,.35),r2=.135); [rbox(.050,.040,.007,mat((.88,.62,.20),.7),(.34+rr.uniform(-.08,.08),-.58+rr.uniform(-.08,.08),.385+k*.0035),r=.002,rot=(rr.uniform(-.7,.7),rr.uniform(-.7,.7),rr.uniform(0,3))) for k in range(22)]
CONF=[]
for k in range(70): o=rbox(.020,.013,.0015,mat([(.9,.2,.25),(.95,.75,.2),(.2,.6,.8),(.4,.8,.4)][k%4],.6),(0,0,0),r=0); CONF.append((o,rr.uniform(-1.4,1.4),rr.uniform(-.7,.5),rr.uniform(0,6.3),rr.uniform(.6,1.3)))
BLOW=E(MA.head); T.CUR[0]=COL['GUYS']
# ---------- Marcus's bathroom / Tyler's shower share a tile kit
def tiles(w,h,n,m1,m2,loc,rot=(0,0,0)):
    e=E(None,loc); e.rotation_euler=rot; rbox(w,.03,h,m2,(0,.02,0),e,0); nx=int(w/n)
    for i in range(nx):
        for j in range(int(h/n)): rbox(n*.94,.02,n*.94,m1,(-w/2+(i+.5)*n,0,-h/2+(j+.5)*n),e,.006,seg=2)
    return e
on('BATH'); tiles(2.4,2.4,.20,mat((.62,.72,.66),.25,coat=.5),mat((.80,.78,.72),.8),(0,.62,1.2)); rbox(3,3,.1,mat((.30,.32,.34),.5),(0,-.6,-.05),r=0); wc=mat((.88,.87,.84),.18,coat=.8)
se(.21,.28,.045,3,wc,None,(0,.05,.40)); cyl(.12,.38,wc,(0,.12,.19),r2=.19); rbox(.44,.18,.38,wc,(0,.46,.62),r=.05); rbox(.46,.20,.04,wc,(0,.46,.83),r=.015); cyl(.055,.10,mat((.93,.92,.90),.9),(.62,.55,.72),rot=(0,math.pi/2,0)); rbox(.10,.004,.16,mat((.93,.92,.90),.9),(.62,.495,.64),r=0); rbox(.7,.5,.02,mat((.72,.40,.035),.95,bump=.8),(0,-.45,.012),r=.008)
rbox(.36,.03,.26,mat((.80,.72,.55),.5),(.52,.60,1.55),r=.006); text('PLEASE\nAIM',.078,mat((.10,.10,.12),.7),None,(.52,.580,1.55),font=FF)
on('SHOWER'); tiles(2.4,2.6,.20,mat((.50,.66,.80),.25,coat=.5),mat((.82,.82,.80),.8),(0,.55,1.3)); tub=mat((.90,.89,.87),.18,coat=.8); rbox(1.9,.10,.56,tub,(0,-.32,.28),r=.045); rbox(2.4,2,.1,mat((.6,.6,.6),.5),(0,0,-.05),r=0)
cyl(.014,.34,mat((.7,.7,.72),.2,metal=1.),(.52,.42,1.92),rot=(1.2,0,0)); cyl(.10,.03,mat((.7,.7,.72),.2,metal=1.),(.40,.18,1.86),r2=.05,rot=(math.pi+.3,.35,0)); cyl(.012,2.4,mat((.7,.7,.72),.2,metal=1.),(0,-.36,2.12),rot=(0,math.pi/2,0))
V=[];F=[]
for i in range(41):
    x=-1.05+.62*i/40
    for z in(.18,2.10): V.append((x,-.38+.035*math.sin(i*1.25),z))
F=[(2*i,2*i+2,2*i+3,2*i+1) for i in range(40)]; o=mesh(V,F,mat((.86,.52,.40),.7)); k=o.modifiers.new('s','SOLIDIFY'); k.thickness=.004
DROP=[]; wm=mat((.75,.88,1.),.15,emit=.5)
for k in range(46): o=cyl(.0032,.075,wm,(0,0,0),seg=6); DROP.append((o,rr.uniform(-.13,.13),rr.uniform(-.10,.10),rr.random()))
SUDS=[sphere(rr.uniform(.030,.055),mat((.95,.96,.98),.5),(rr.uniform(-.11,.11),rr.uniform(-.09,.09),TY.h[2]*.86+rr.uniform(-.02,.05)),TY.head,u=16,v=10) for k in range(18)]
SK=mat(CAST['tyler']['skin'],.45,coat=.3); _sh=mat(CAST['tyler']['shirt'],.85,bump=.25); BODY=[o for o in [*TY.tor.children]+[c_ for k in TY.arm for q in TY.arm[k] for c_ in q.children] if o.type=='MESH' and o.data.materials[0]==_sh]; HOODP=[o for o in TY.tor.children if o.type=='MESH' and o not in BODY]
def bare(b,seen=True):
    for o in BODY: o.data.materials[0]=SK if b else _sh
    for o in HOODP: o.hide_render=b or not seen
    for o in SUDS: o.hide_render=not b
# ---------- Ben and Jess in bed, camera above the foot of the bed
on('BED'); rbox(5,.1,3,mat((.42,.34,.46),.92),(0,1.02,1.5),r=0); rbox(5,4,.1,floor,(0,-1,-.05),r=0); rbox(1.75,.10,.80,mat((.36,.21,.12),.5),(0,.92,.62),r=.05); rbox(1.6,1.9,.30,mat((.86,.83,.78),.9),(0,0,.30),r=.08); [rbox(.66,.20,.40,mat((.90,.88,.84),.9,bump=.2),(g*.40,.76,.64),r=.10,rot=(-.35,0,0)) for g in(-1,1)]
bl=mat((.20,.34,.42),.92,bump=.5); rbox(1.70,1.30,.16,bl,(0,-.32,.50),r=.075); JS=se(.30,.52,.17,2.4,bl,None,(.40,-.08,.60)); se(.150,.130,.120,2.3,mat((.20,.07,.04),.8,bump=.4),None,(.40,.52,.68)); [sphere(.058,mat((.20,.07,.04),.8,bump=.4),(.40+x,.44+y,.70+z),None,(1.4,1,.8),16,10) for x,y,z in((-.10,.02,-.02),(.09,0,-.01),(0,-.05,.03),(.0,.06,.09))]
rbox(.36,.30,.42,mat((.36,.21,.12),.5),(-1.08,.74,.21),r=.02); cyl(.055,.12,mat((.80,.62,.40),.5),(-1.08,.74,.48)); cyl(.12,.17,mat((.95,.80,.55),.8,emit=.6),(-1.08,.74,.62),r2=.08); frame(.75,1.72,.44,.50,(.70,.30,.36),(.18,.26,.40)); frame(-.70,1.72,.34,.44,(.84,.62,.22),(.16,.32,.30)); 
ZZ=E(None,(.40,.40,.95)); [text('Z',.07+.03*k,mat((.92,.92,1.),.5,emit=.8),ZZ,(.03+.08*k,0,.12*k),font=FF,ext=.006) for k in range(3)]
# ---------- the poll, filling the frame
on('PHONE'); PX=(0,0,-20); pe=E(None,PX); rbox(1.02,.03,1.90,mat((.955,.95,.94),.9,emit=.55),(0,.05,0),pe,.05)
gr=mat((.12,.12,.14),.8); text('the boys',.092,gr,pe,(0,.030,.80),font=FF); text('4 members',.046,mat((.30,.30,.34),.8),pe,(0,.030,.735),font=FM); rbox(.94,.012,.004,mat((.8,.8,.8),.8),(0,.028,.69),pe,0)
rbox(.90,.016,1.02,mat((.82,.90,.96),.9,emit=.35),(0,.030,.10),pe,.045); text("NEW YEAR'S????",.088,gr,pe,(-.39,.016,.51),font=FF,ax='LEFT'); BAR=[]
for k,t_ in enumerate(('Rooftop bar','House party',"Dinner (nice)","My place again")):
    z=.35-k*.20; text(t_,.066,gr,pe,(-.39,.016,z+.030),font=FM,ax='LEFT'); rbox(.78,.010,.036,mat((.93,.93,.94),.8),(0,.018,z-.040),pe,.017); text('1' if k==0 else '0',.066,gr,pe,(.38,.016,z+.030),font=FF)
b_=rbox(.78,.012,.036,mat((.06,.46,.86),.6,emit=.4),(0,.014,.300),pe,.017); BAR.append(b_); text('Kyle voted',.050,mat((.30,.30,.34),.8),pe,(-.39,.016,-.375),font=FM,ax='LEFT')
SEEN=text('Seen by everyone',.056,mat((.30,.30,.34),.8),pe,(.44,.030,-.47),font=FM,ax='RIGHT')
# ---------- lights
for c_,L_ in dict(DAY=[('AREA',(-1.7,-2.6,2.7),(0,.3,.9),78,(1,.93,.84),1.3),('AREA',(1.9,-2.2,1.7),(0,.3,.8),26,(.80,.88,1),1.2),('AREA',(.7,.55,1.8),(.2,-.6,.6),14,(.85,.93,1),.8)],
 NYE=[('AREA',(-1.7,-2.4,2.6),(0,.3,.9),62,(1,.74,.48),1.1),('AREA',(1.9,-2.2,1.7),(0,.3,.8),24,(.52,.62,1),1.2),('POINT',(-1.68,.45,1.35),None,16,(1,.66,.34),.12),('AREA',(0,.6,2.35),(0,-.4,.6),16,(1,.55,.38),1.6)],
 BATH=[('AREA',(-.8,-1.9,2.5),(0,0,.8),52,(.95,1,.92),.9),('AREA',(1.3,-1.4,1.4),(0,0,.8),16,(1,.85,.7),.8)],
 SHOWER=[('AREA',(-.9,-1.9,2.5),(0,0,1.2),56,(1,.95,.90),.9),('AREA',(1.3,-1.2,1.6),(0,0,1.2),18,(.7,.85,1),.8)],
 BED=[('AREA',(1.6,-2.2,2.8),(0,.2,.6),40,(.72,.78,1),1.2),('POINT',(-1.0,.60,.78),None,13,(1,.66,.36),.10),('AREA',(-1.4,-1.6,2.0),(0,.2,.6),24,(1,.80,.62),1.)],
 PHONE=[('AREA',(-1,-2,-18.6),(0,0,-20),42,(1,.98,.95),1.4)]).items():
    for q in L_: lamp(c_,*q)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; BG=w.node_tree.nodes['Background']; BG.inputs[0].default_value=(.60,.56,.58,1)
cam=bpy.data.cameras.new('cam'); CAM=bpy.data.objects.new('cam',cam); sc.collection.objects.link(CAM); sc.camera=CAM; cam.sensor_fit='VERTICAL'; cam.sensor_height=24; cam.clip_start=.02
sc.render.engine='CYCLES'; cy=sc.cycles; cy.samples=int(os.environ.get('SPP','20')); cy.use_denoising=True; cy.denoising_prefilter='FAST'; cy.max_bounces=3; cy.diffuse_bounces=2; cy.glossy_bounces=1; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.05; cy.sample_clamp_indirect=2; cy.caustics_reflective=cy.caustics_refractive=False
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.45; sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=95; sc.render.use_persistent_data=False
