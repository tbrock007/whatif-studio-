# Test looks. Each one is extra JS to put in front of a scene's own props. Nothing here changes mkbase.py, townbase.py or any finished scene.
# Use: from mkbase import build; from looks import BIG; build(name, scene, BIG+props, draw)
BIG=r'''
// BIG WORLD CAMERA: a whole game map around the character (island top at y 0, centre BX,BZ), and one shot that dives from above it down to them.
const BX=4000,BZ=0,BW=new T.Group();BW.position.set(BX,0,BZ);S.add(BW);const BWT=[];
{const D=new T.Object3D(),inst=(geo,list)=>{const m=new T.InstancedMesh(geo,new T.MeshLambertMaterial(),list.length);list.forEach((a,i)=>{D.position.set(a[0],a[1],a[2]);D.scale.set(a[3],a[4],a[5]);D.rotation.set(0,a[7]||0,0);D.updateMatrix();m.setMatrixAt(i,D.matrix);m.setColorAt(i,new T.Color(a[6]))});m.castShadow=m.receiveShadow=true;m.frustumCulled=false;BW.add(m);return m};
const cu=[],co=[],cy=[];let sd=7;const q=()=>(sd=(sd*16807)%2147483647)/2147483647;
const sea=new T.Mesh(new T.CircleGeometry(900,48),new T.MeshLambertMaterial({color:0x2fa8e0}));sea.rotation.x=-Math.PI/2;sea.position.y=-9;BW.add(sea);
const isl=(x,z,w,d,top,side=0x9a7650)=>{cu.push([x,-.8,z,w,1.6,d,top],[x,-4.6,z,w*.94,6,d*.94,side],[x,-8.6,z,w*1.14,1.2,d*1.14,0xf0dca0])};
const tree=(x,z,s,c=0x3fae4c)=>{cu.push([x,1.3*s,z,.8*s,2.6*s,.8*s,0x8a5a34]);co.push([x,4.2*s,z,2.6*s,4.4*s,2.6*s,c],[x,6.4*s,z,1.9*s,3.4*s,1.9*s,c])};
const tower=(x,z,w,h,c)=>{cu.push([x,h/2,z,w,h,w,c],[x,h+.4,z,w*1.12,.8,w*1.12,0xffffff]);for(let y=3;y<h-1.5;y+=3.4)cu.push([x,y,z+w*.5,w*.72,1.3,.2,0xbfe9ff],[x+w*.5,y,z,.2,1.3,w*.72,0xbfe9ff])};
isl(0,0,46,40,0x6fce62);for(let k=0;k<15;k++){const a=k/15*6.283+.2;if(Math.sin(a)>.35)continue;tree(Math.cos(a)*19,Math.sin(a)*16,.9+q()*.5)}cu.push([0,.06,12,7,.14,16,0xe8cf95]);
// city, snow, lava, candy, forest and desert islands
isl(-62,-30,50,44,0x9aa7b8,0x6d7686);for(let i=0;i<4;i++)for(let j=0;j<3;j++)tower(-79+i*11.5,-44+j*13,6.4,9+q()*24,[0xff8f3b,0x4f8df7,0xffd23f,0xe2574c,0x9b5de5,0x35c9a5][(i*3+j)%6]);
isl(4,-78,58,42,0xf4fbff,0xa9c8de);for(let k=0;k<5;k++){const x=-16+k*10,h=14+q()*16,z=-84+q()*8;co.push([x,h/2,z,9,h,9,0x8fa6bd],[x,h*.81,z,3.9,h*.42,3.9,0xffffff])}for(let k=0;k<10;k++)tree(-20+q()*48,-64-q()*8,.8+q()*.4,0xdff3ff);
isl(66,-36,46,46,0x4a3b44,0x2f262c);co.push([66,13,-40,18,26,18,0x5a4650]);cy.push([66,26.2,-40,5.2,.8,5.2,0xff7a1c]);for(let k=0;k<6;k++)cu.push([66+Math.cos(k*1.05)*14,.1,-38+Math.sin(k*1.05)*14,5,.3,3,0xff5a1c,k]);
isl(64,32,42,38,0xff9ccf,0xc96a9e);for(let k=0;k<7;k++){const x=50+q()*28,z=20+q()*24,h=5+q()*4;cu.push([x,h/2,z,.6,h,.6,0xffffff]);cy.push([x,h+1.6,z,2.1,.9,2.1,[0xff5fa2,0x7be0ff,0xffe14d][k%3]])}
isl(-64,34,46,40,0x4fb257);for(let k=0;k<22;k++)tree(-82+q()*36,19+q()*30,.9+q()*.9,[0x2f9444,0x3fae4c,0x57c05a][k%3]);
isl(0,78,56,38,0xeccb84,0xb98d52);for(const a of[[-12,82,13],[8,76,18]])for(let y=0;y<6;y++)cu.push([a[0],y*a[2]/9+.9,a[1],a[2]*(1-y/6.4),a[2]/9+.1,a[2]*(1-y/6.4),y%2?0xe0b566:0xd6a750]);
// jump courses between the islands
const path=(x0,z0,x1,z1,n,up,cs)=>{for(let k=1;k<n;k++){const a=k/n;cu.push([x0+(x1-x0)*a+Math.sin(k*2.1)*1.6,.2+Math.sin(a*Math.PI)*up,z0+(z1-z0)*a+Math.cos(k*1.7)*1.6,3.4,.8,3.4,cs[k%cs.length],k*.4])}};
const RB=[0xff4d4d,0xff9f2e,0xffe14d,0x45d17a,0x3d9bff,0x9b5de5];path(-22,-10,-40,-22,5,3,RB);path(2,-20,4,-58,8,9,RB);path(22,-12,46,-26,6,5,RB);path(22,12,46,24,6,4,RB);path(-22,12,-43,24,6,4,RB);path(0,20,0,60,8,6,RB);path(-40,-48,-24,-70,6,8,RB);path(32,-70,50,-54,6,8,RB);
// other players: small, always running laps
for(let k=0;k<34;k++){const g=new T.Group(),c=RB[k%6];box(1.1,1.2,.6,M(c),0,1.7,0,g);box(.7,.7,.7,M(0xffd0a0),0,2.65,0,g);box(.95,1.1,.5,M(0x2c3550),0,.55,0,g);BW.add(g);const h=[[0,0,17],[-62,-8,4],[4,-62,12],[66,-16,8],[64,40,10],[-64,16,5],[0,64,11]][k%7];BWT.push([g,h[0],h[1],h[2]*(.8+q()*.25),k*1.7,(k%2?1:-1)*(.35+q()*.25)])}
inst(new T.BoxGeometry(1,1,1),cu);inst(new T.ConeGeometry(.5,1,6),co);inst(new T.CylinderGeometry(1,1,1,18),cy)}
// marker over their head: keeps the same size on screen so you know who to watch from far away
const PIN=new T.Mesh(new T.ConeGeometry(.5,1,4),new T.MeshBasicMaterial({color:0xffe14d,fog:false,depthTest:false,transparent:true}));PIN.rotation.x=Math.PI;PIN.renderOrder=50;S.add(PIN);
// world(t): call in every shot that should show the map. crowd=false hides the other players (close shots).
const world=(t,crowd=true)=>{BW.visible=true;BWT.forEach(([g,x,z,r,a,s])=>{g.visible=crowd;const b=a+t*s;g.position.set(x+Math.cos(b)*r,Math.abs(Math.sin(t*9+a))*.35,z+Math.sin(b)*r*.8);g.rotation.y=-b+(s>0?0:Math.PI)})};
// dive(t,u,len,who,end,o): who=[x,y,z] to end on, end=[x,y,z,fov] final camera. o: h start height, back start distance, turn radians, hold seconds before it drops, pin height
const dive=(t,u,len,who,end,o={})=>{const {h=150,back=128,turn=-.9,hold=.22,pin=7.6}=o;world(t);const e=cl((u-hold)/(len-hold)),k=e*e*(3-2*e),dx=end[0]-who[0],dy=end[1]-who[1],dz=end[2]-who[2],r1=Math.hypot(dx,dy,dz),a1=Math.atan2(dx,dz),p1=Math.asin(dy/r1),r0=Math.hypot(h,back)-5*u,a0=a1+turn,p0=Math.atan2(h,back),r=Math.exp(lp(Math.log(r0),Math.log(r1),k)),a=lp(a0,a1,k)+.02*Math.min(u,len),p=lp(p0,p1,Math.pow(k,1.5));
cam(who[0]+Math.sin(a)*Math.cos(p)*r,who[1]+Math.sin(p)*r,who[2]+Math.cos(a)*Math.cos(p)*r,who[0],lp(0,who[1],k),who[2],lp(50,end[3]||46,k));
PIN.visible=k<.985;PIN.material.opacity=1-cl((k-.8)/.18);const s=Math.max(1.1,r*.05);PIN.scale.set(s,s*1.25,s);PIN.position.set(who[0],pin+s*(.7+.12*Math.sin(t*9)),who[2]);window.BIGR=r};
// light and haze follow the camera height, so the map stays clear from above and the close shots look like every other video
window.MD=(t,m)=>{if(!BW.visible)return;const r=Math.max(1,(window.BIGR||20)/40);S.fog.near=60*Math.max(1.6,r*1.5);S.fog.far=190*Math.max(1.8,r*1.6);const g=Math.max(40,Math.min(140,(window.BIGR||20)*1.1)),c=key.shadow.camera;c.left=-g;c.right=g;c.top=g;c.bottom=-g;c.far=420;c.updateProjectionMatrix();window.KT=[BX,0,BZ];if(window.BIGR>45){key.position.set(BX-70,150,BZ+80)}window.BIGR=null};
'''

# MOVIE LIGHT: low golden sun, long shadows, soft haze, blurred background. Set FOCUS=[x,y,z] in each shot (what stays sharp).
FILM=r"""
let FOCUS=null;const FILMK={blur:15,near:0};
window.MD=(t,m)=>{if(m=='red')return;const d=m=='dusk';const sky=new T.Color(d?0xff8e6a:0xffc98a);S.background=sky;S.fog=new T.Fog(sky.clone(),34,150);hemi.color.set(d?0xc9a0d8:0xbcd0ff);hemi.groundColor.set(0x8a5f4a);hemi.intensity=d?1.35:1.5;key.color.set(d?0xff7a3c:0xffb469);key.intensity=2.45;const f=FOCUS||[C.position.x,0,C.position.z-10];window.KT=null;let dx=C.position.x-f[0],dz=C.position.z-f[2];const l=Math.hypot(dx,dz)||1;dx/=l;dz/=l;window.FKEY=[f[0]+(dx*.78-dz*.86)*27,17,f[2]+(dz*.78+dx*.86)*27,f[0],1,f[2]]};
const _rt=new T.WebGLRenderTarget(1080,1920,{samples:4,type:T.HalfFloatType});_rt.depthTexture=new T.DepthTexture(1080,1920);
const _rb=new T.WebGLRenderTarget(540,960,{type:T.HalfFloatType,depthBuffer:false});
const _pc=new T.OrthographicCamera(-1,1,1,-1,0,1),_U={c:{value:_rt.texture},d:{value:_rt.depthTexture},e:{value:_rb.texture},n:{value:.1},f:{value:400},z:{value:15},b:{value:15}},_V='varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',
_Z='varying vec2 u;uniform sampler2D c,d,e;uniform float n,f,z,b;float Z(vec2 p){float q=texture2D(d,p).x;return n*f/(f-q*(f-n));}float K(float q){return clamp((q-z*1.14)/(z*1.5),0.,1.)+.8*clamp((z*.62-q)/(z*.4),0.,1.);}';
const _q=f=>{const s=new T.Scene();s.add(new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({uniforms:_U,vertexShader:_V,fragmentShader:_Z+f,depthTest:false,depthWrite:false})));return s};
const _blur=_q(`void main(){float k0=K(Z(u));vec3 s=texture2D(c,u).rgb;float w=1.;if(k0>.02)for(int i=1;i<22;i++){float r=sqrt(float(i)/22.),a=float(i)*2.39996;vec2 o=vec2(cos(a),sin(a))*r*b*k0/vec2(1080.,1920.);float m=smoothstep(.0,.25,K(Z(u+o)));vec3 q=min(texture2D(c,u+o).rgb,vec3(1.6));s+=q*m;w+=m;}gl_FragColor=vec4(s/w,1.);}`);
const _fin=_q(`void main(){float k=smoothstep(.04,.3,K(Z(u)));vec3 s=mix(min(texture2D(c,u).rgb,vec3(1.)),texture2D(e,u).rgb,k*step(.5,b));vec2 v=u-.5;s*=1.-.38*smoothstep(.3,.78,length(v*vec2(.85,1.)));gl_FragColor=vec4(s,1.);
#include <colorspace_fragment>
}`);
window.POST=()=>{bubs.forEach(b=>b.layers.set(window.PUP?0:1));if(window.FKEY&&MOOD!='red'){const k=window.FKEY;key.position.set(k[0],k[1],k[2]);key.target.position.set(k[3],k[4],k[5]);key.target.updateMatrixWorld()}const on=!window.PUP;const f=FOCUS||[C.position.x,0,C.position.z-15];_U.z.value=Math.max(2,C.position.distanceTo(new T.Vector3(...f)));_U.b.value=on?FILMK.blur:0;if(window.PUP){R.render(S,C);FOCUS=null;return R.domElement}R.setRenderTarget(_rt);R.render(S,C);R.setRenderTarget(_rb);R.render(_blur,_pc);R.setRenderTarget(null);R.render(_fin,_pc);{const b=S.background;S.background=null;R.autoClear=false;bubs.forEach(b=>b.layers.set(1));C.layers.set(1);R.render(S,C);C.layers.set(0);R.autoClear=true;S.background=b}FOCUS=null;return R.domElement};
"""
# PLAYER VIEW: game screen over the funny half. In each shot set HUD={hp:0-1, coins:n, obj:'text', chat:[[time,'name','text'],...], a:0-1}. Leave HUD null on the serious line and in the transition.
HUDJS=r"""
let HUD=null;const _hc=document.createElement('canvas');_hc.width=1080;_hc.height=1920;const _h=_hc.getContext('2d');const _HC=['#ffd23f','#7be0ff','#ff9ccf','#8dff9a','#ffb37a'];
// over(x,y,z,ry,back,up,side): camera that sits behind a player like a game does
const over=(x,y,z,ry,back=9,up=6.4,side=1.9,f=54)=>{const s=Math.sin(ry),c=Math.cos(ry);cam(x-s*back+c*side,y+up,z-c*back-s*side,x+s*7,y+3.9,z+c*7,f)};
const _pill=(x,y,w,h,r,c)=>{_h.fillStyle=c;_h.beginPath();_h.roundRect(x,y,w,h,r);_h.fill()};
window.POST=()=>{R.render(S,C);if(!HUD||window.PUP)return R.domElement;const t=window.HT_,q=HUD,F='900 ';_h.globalAlpha=1;_h.drawImage(R.domElement,0,0);_h.globalAlpha=q.a??1;_h.textBaseline='middle';_h.textAlign='left';
const hp=Math.max(0,Math.min(1,q.hp??1));_pill(60,230,470,62,31,'rgba(12,16,28,.62)');if(hp>.02)_pill(68,238,Math.max(46,454*hp),46,23,hp>.5?'#39d98a':hp>.22?'#ffb52a':'#ff4d4d');_h.fillStyle='#fff';_h.font=F+'34px sans-serif';_h.fillText('HP '+Math.round(hp*100),92,263);
if(q.coins!==undefined){const s=String(q.coins),w=120+s.length*27;_pill(60,312,w,62,31,'rgba(12,16,28,.62)');_h.fillStyle='#ffd23f';_h.beginPath();_h.arc(94,343,19,0,7);_h.fill();_h.fillStyle='#c98a12';_h.beginPath();_h.arc(94,343,10,0,7);_h.fill();_h.fillStyle='#fff';_h.font=F+'40px sans-serif';_h.fillText(s,128,345)}
if(q.obj){_h.font=F+'36px sans-serif';const w=_h.measureText(q.obj).width+70;_pill(1020-w,230,w,62,14,'rgba(12,16,28,.62)');_h.fillStyle='#ffe14d';_h.fillText(q.obj,1020-w+35,263)}
const L=(q.chat||[]).filter(a=>t>=a[0]).slice(-4);if(L.length){_h.font=F+'34px sans-serif';L.forEach((a,i)=>{const y=420+i*64,n=a[1]+': ',e=Math.min(1,(t-a[0])/.12),w=_h.measureText(n+a[2]).width+44;_h.globalAlpha=(q.a??1)*e;_pill(60-(1-e)*40,y,w,54,12,'rgba(12,16,28,.5)');const k=[...a[1]].reduce((s,c)=>s+c.charCodeAt(0),0);_h.fillStyle=_HC[k%5];_h.fillText(n,82-(1-e)*40,y+29);const nw=_h.measureText(n).width;_h.fillStyle='#fff';_h.fillText(a[2],82+nw-(1-e)*40,y+29)})}_h.globalAlpha=1;return _hc};
"""
def finish(scene):
    """Call after build() for FILM and HUDJS scenes: sends each frame through POST()."""
    s=open(scene).read();a="R.render(S,C);return R.domElement.toDataURL('image/jpeg',.93).slice(23)"
    assert s.count(a)==1 and 'window.POST=' in s
    s=s.replace(a,"window.HT_=t;return POST().toDataURL('image/jpeg',.93).slice(23)");open(scene,'w').write(s)
