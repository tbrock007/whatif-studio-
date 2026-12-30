s=open('scene6.html').read();s=s.replace("antialias:true,preserveDrawingBuffer:true","antialias:true,preserveDrawingBuffer:true,alpha:true")
i=s.index("window.ready=1;")
s=s[:i]+r'''
window.pic=(m,w,h)=>{draw(.5);R.setSize(w,h);C.aspect=w/h;all.forEach(p=>{p.G.visible=false;p.rest(0,0)});S.background=null;S.fog=null;R.setClearColor(0,0);
 key.color.set(0xffc890);key.intensity=2.3;hemi.color.set(0xffffff);hemi.intensity=1.9;WS.visible=false;
 const keep=new Set([hemi,key,key.target,DV.G,LA.G,B1]);
 if(m=='banner'){const cx=0;S.children.forEach(o=>{if(keep.has(o)||o.isLight)return;const p=o.position;if(p.x==0&&o.geometry?.parameters?.width>=400)return;if(p.x>-13+cx||p.z>6)o.visible=false});
  B1.position.set(-10.5,0,-1.6);DV.at(-10.5,-1.75,0,.17);DV.L.forEach(l=>l.rotation.x=-1.5);DV.A.forEach(a=>a.rotation.x=-.5);DV.face('ok',0);BI.rotation.y=.7;BI.position.y=.55;
  LA.at(10.9,1.2,1.05);LA.run(1.05,.62);LA.up.rotation.x=.04;LA.face('ok',0);LA.hd.rotation.x=-.08;
  C.fov=16;C.near=1;C.far=600;const d=1440/54/2/Math.tan(8*Math.PI/180);C.position.set(0,4.1,d);C.lookAt(0,3.55,0);key.shadow.camera.left=-34;key.shadow.camera.right=34;key.shadow.camera.updateProjectionMatrix();key.position.set(16,26,16);key.target.position.set(0,0,-2)}
 else{S.children.forEach(o=>{if(!(o.isLight||o===key.target||o===DV.G||o===LA.G))o.visible=false});const p=m=='dave'?DV:LA;p.at(0,0,m=='dave'?-.22:-.12);p.face(m=='dave'?'ok':'hero',0);if(m=='dave'){BI.rotation.y=.75;BI.position.y=.55;C.fov=24;C.position.set(.05,5.6,9.4);C.lookAt(.05,5.25,0)}else{LA.hd.rotation.x=-.06;C.fov=24;C.position.set(0,4.1,8.4);C.lookAt(0,4.55,0)}key.position.set(9,16,15);key.target.position.set(0,4,0)}
 key.target.updateMatrixWorld();C.updateProjectionMatrix();R.render(S,C);return R.domElement.toDataURL('image/png').slice(22)};
'''+s[i:]
open('scene7.html','w').write(s)
