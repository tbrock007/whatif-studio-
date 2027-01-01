# scene = the Kyle world (scene9.html) + new props + new draw(). Everything starts hidden each frame; shots switch on what they need.
BASE=r'''
skins.r=0xb8343c;skins.g=0xd9d9de;
const lab2=(txt,bg,fg,h=1.6)=>{const w=Math.max(230,90+txt.length*62);const s=lab(txt,bg,fg,w);bubs.push(s);return s};
const tx=(w,h,f)=>new T.MeshBasicMaterial({map:tex(w,h,f)});
const board2=(g,t,w,h,x,y,z,bg,fg,fs=.62)=>{box(w+.3,h+.3,.25,M(fg),x,y,z-.14,g);const m=new T.Mesh(new T.PlaneGeometry(w,h),tx(1024,Math.round(1024*h/w),q=>{const H=1024*h/w;q.fillStyle=bg;q.fillRect(0,0,1024,H);q.fillStyle=fg;q.textAlign='center';q.textBaseline='middle';const L=t.split('|');q.font=`900 ${Math.min(H*fs/L.length,1500/Math.max(...L.map(a=>a.length)))}px sans-serif`;L.forEach((a,i)=>q.fillText(a,512,H*((i+.5)/L.length*.86+.09)))}));m.position.set(x,y,z);g.add(m);return m};
const KEYM=new T.MeshBasicMaterial({color:0xff00ff,fog:false,side:T.DoubleSide});
const puff=(i0,n,x,y,z,u,R=2.4,c=0xffffff)=>{if(u<0||u>.55)return;for(let i=0;i<n;i++){const s=SM[(i0+i)%26],a=i/n*6.283+i,k=1-Math.pow(1-u/.55,2);s.visible=true;s.position.set(x+Math.cos(a)*R*k,y+Math.sin(a*1.7)*R*.8*k,z+.6+Math.sin(a)*.6*k);s.scale.setScalar(1.2+2.2*k);s.material.color.set(c);s.material.opacity=.9*(1-u/.55)}};
const conf=(x,y,z,u)=>{LT.forEach(([m,a,b,c,d],i)=>{m.visible=u>0&&u<2.2;if(!m.visible)return;m.material.color.set([0xff5fa2,0xffd23f,0x35d0ff,0x39d98a][i%4]);const k=1-Math.exp(-u*3);m.position.set(x+Math.cos(a)*b*.9*k,y+c*.75*k-u*u*2.4,z+Math.sin(a)*b*.45*k+.8);m.rotation.set(u*b*2,u*c,d);m.scale.setScalar(.6)})};
const circ=(x,y,z,rx,ry,rz)=>{C.updateProjectionMatrix();C.updateMatrixWorld();const c=new T.Vector3(x,y,z).project(C),r=new T.Vector3(x+rx,y+ry,z+rz).project(C);window.PUP=[(c.x+1)*540,(1-c.y)*960,Math.hypot((r.x-c.x)*540,(r.y-c.y)*960)]};
const mood=(m,d=0)=>{look(m=='dusk'?1:d);if(m=='red'){const c=new T.Color(0x7a2338);S.background=c;S.fog=new T.Fog(c.clone(),45,170);hemi.color.set(0xffb0a8);hemi.intensity=1.35;key.color.set(0xff8a5a);key.intensity=2.2;CLD.forEach(g=>g.children.forEach(m=>m.material.color.set(0x59202f)))}};
const shake=(u,a)=>{if(u<0||u>.6)return;const k=a*Math.exp(-u*7);C.position.x+=Math.sin(u*75)*k;C.position.y+=Math.cos(u*91)*k};
AR.children.forEach(o=>{if(Math.abs(o.geometry.parameters.width-2.4)<.01)o.visible=false});
const pops=u=>u<=0?0:u<.16?1.25*u/.16:1+.25*Math.exp(-(u-.16)*14);
'''
def build(name,scene,props,draw):
    s=open('scene9.html').read().replace('./lag_cues.js',f'./{name}_cues.js')
    i=s.index("window.draw=");s=s[:i]+BASE+props+r'''
const TOP=S.children.filter(o=>!o.isLight&&o.visible&&o!==key.target);const GU=[KY,KD,...ME];LT.forEach(l=>l[0].castShadow=false);
window.draw=t=>{TOP.forEach(o=>o.visible=false);SM.forEach(o=>o.visible=false);LT.forEach(l=>l[0].visible=false);GU.forEach(p=>{p.G.visible=false;p.rest(t,.6)});BSW.visible=NO.visible=PR.visible=false;torch.intensity=0;C.up.set(0,1,0);C.near=.1;C.far=400;window.PUP=null;MOOD='day';
'''+draw+r'''
mood(MOOD);if(window.MD)window.MD(t,MOOD);key.position.set(C.position.x-14,C.position.y+26,C.position.z+10);key.target.position.set(C.position.x,0,C.position.z-9);if(window.KT){key.position.set(KT[0]-14,KT[1]+30,KT[2]+16);key.target.position.set(...KT)}key.target.updateMatrixWorld();C.updateProjectionMatrix();R.render(S,C);return R.domElement.toDataURL('image/jpeg',.93).slice(23)};window.ready=1;
</script>
'''
    s=s.replace("window.draw=t=>{TOP","let MOOD='day';window.draw=t=>{window.KT=null;TOP");open(scene,'w').write(s)
