# scene = the In This Town street (scene5.html) + new props + new draw(). The street itself always shows; everything else starts hidden each frame.
from mkbase import BASE
def pick(a,b=None):
    i=BASE.index(a);return BASE[i:BASE.index('\n',i)+1]
s9=open('scene9.html').read()
def pick9(a):
    i=s9.index(a);return s9[i:s9.index('\n',i)+1]
HELP=pick9("const lab=(txt")+"const bubs=[];"+pick9("const say=(")+''.join(pick(k) for k in("const lab2=","const tx=","const board2=","const KEYM=","const puff=","const conf=","const circ=","const shake=","const pops="))+r'''
const dusk=()=>{night(0);S.background=new T.Color(0xff9e74);S.fog=new T.Fog(0xffb892,45,140);hemi.color.set(0xffd2b8);hemi.intensity=1.45;key.color.set(0xff9248);key.intensity=2.3;lamp.intensity=25;wins.forEach(([m,o])=>m.emissive.set(o?0xa86a20:0))};
// open top car, nose at +x, driver sits at local x -.6
const car=c=>{const g=new T.Group();S.add(g);const m=M(c),d=M(0x20242e),w=M(0xf4f6fa);box(9,1.15,4.1,m,0,1.45,0,g);box(3.2,.5,3.9,m,2.75,2.2,0,g);box(2.2,.5,3.9,m,-3.35,2.2,0,g);for(const q of[-1.92,1.92])box(3.6,.75,.26,m,-.55,2.3,q,g);box(.16,.9,3.7,new T.MeshLambertMaterial({color:0x9fd4e8,transparent:true,opacity:.45}),1.2,2.85,0,g);box(.2,.12,3.8,d,1.2,3.32,0,g);box(.4,1.5,1.5,d,-1.9,2.7,-.95,g);box(.4,1.5,1.5,d,-1.9,2.7,.95,g);for(const q of[-1.45,1.45])box(.12,.45,.7,M(0xfffbe0,{emissive:0xfff2b0}),4.52,1.6,q,g);box(.14,.4,1.4,d,4.5,1.45,0,g);for(const q of[-1.5,1.5])box(.12,.4,.6,M(0xff3b3b,{emissive:0x7a0c0c}),-4.52,1.7,q,g);const W_=[];for(const x of[-2.9,2.9])for(const z of[-1.85,1.85])W_.push(wheel(x,z,.92,.6,g));const sw=new T.Group();sw.position.set(.75,2.95,.95);g.add(sw);const t=new T.Mesh(new T.TorusGeometry(.5,.08,8,20),d);t.rotation.y=Math.PI/2;t.rotation.x=0;sw.add(t);return{g,W:W_,sw}};
const sit=(p,c,x=-.75,z=.95,s=.8,y=1.0)=>{const g=c.g.position;p.at(g.x+x,g.z+z,Math.PI/2,g.y+y);p.G.scale.setScalar(s);p.L.forEach(l=>l.rotation.x=-1.5);p.A.forEach((a,i)=>{a.rotation.x=-1.15;a.rotation.z=(i?-1:1)*.12});p.up.rotation.x=0};
'''
def build(name,scene,sign,props,draw,nopalm=()):
    s=open('scene5.html').read().replace("import ENV from './town_env.js'",f"import {{ENV,Q}} from './{name}_cues.js'")
    s=s.replace("g.fillText('LEONIDA',512,300)",f"g.fillText('{sign[0]}',512,300)").replace("DAYS WITHOUT BIGTIMEBOT:  0",sign[1])
    cond=''.join(f'&&!(x+9>{a}&&x+9<{b})' for a,b in nopalm);s=s.replace('if(Math.abs(x+4)>9)palm(x+9,3)','if(Math.abs(x+4)>9'+cond+')palm(x+9,3)')
    s=s[:s.index("window.draw=")]+HELP+props+r'''
const ALLP=[...all,...ME],HID=[TK,D,BO,swt,B1,B2,FAR,WS,PCAR,MB,...MINE];LT.forEach(l=>l[0].castShadow=false);let MOOD='day';
window.draw=t=>{HID.forEach(o=>o.visible=false);[...SM,...zz,...bub,...bubs].forEach(o=>o.visible=false);LT.forEach(l=>l[0].visible=false);SM.forEach(o=>o.material.depthTest=false);ALLP.forEach(p=>{p.G.visible=false;p.rest(t,.8)});fire.intensity=torch.intensity=hl.intensity=0;C.up.set(0,1,0);C.near=.1;C.far=260;window.PUP=window.TVR=window.KT=null;MOOD='day';const on=env('N',t);
'''+draw+r'''
if(MOOD=='dusk')dusk();else night(MOOD=='night'?1:0);
key.position.set(C.position.x-14,30,C.position.z+10);key.target.position.set(C.position.x,0,C.position.z-9);if(window.KT){key.position.set(KT[0]-14,30,KT[2]+14);key.target.position.set(...KT)}key.target.updateMatrixWorld();C.updateProjectionMatrix();R.render(S,C);return R.domElement.toDataURL('image/jpeg',.93).slice(23)};window.ready=1;
</script>
'''
    open(scene,'w').write(s)
