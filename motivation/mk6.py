s=open('scene5.html').read()
s=s.replace("import ENV from './town_env.js'","import {ENV,Q} from './leave_cues.js'")
s=s.replace("g.fillText('LEONIDA',512,300)","g.font='900 150px sans-serif';g.fillText('SAMETOWN',512,290)").replace("DAYS WITHOUT BIGTIMEBOT:  0","PEOPLE WHO LEFT:  0")
s=s.replace("if(Math.abs(x+4)>9)palm(x+9,3)","if(Math.abs(x+4)>9&&!(x+9<-7&&x+9>-34))palm(x+9,3)")
i=s.index("window.draw=")
new=r'''
const DV=guy({shirt:0xe0c07a,pants:0x6b7a5a,hair:0xb9b9b9}),LA=guy({shirt:0xffc93d,pants:0x2f8f8a,hair:0x8a3b1c}),X=[MM,CO,E1,E2,E3];all.push(DV,LA);
{const h=M(0x8a3b1c);box(1.42,1.75,.32,h,0,.42,-.6,LA.hd);for(const q of[-.66,.66])box(.16,1.5,.8,h,q,.55,-.22,LA.hd)}
// the bird that moved in on Dave, and the ivy
const BD=new T.Group();BD.position.set(.1,1.55,0);DV.hd.add(BD);const nm=M(0x8a6236);box(1.0,.22,.9,nm,0,.08,0,BD);box(1.15,.14,1.05,M(0xa67a48),0,.2,0,BD);const BI=new T.Group();BI.position.y=.55;BD.add(BI);box(.42,.4,.6,M(0x4aa3ff),0,0,0,BI);box(.34,.34,.34,M(0x4aa3ff),0,.3,.2,BI);box(.12,.1,.2,M(0xffb020),0,.28,.45,BI);for(const q of[-.14,.14])box(.05,.08,.06,M(0x111111),q,.36,.38,BI);box(.3,.08,.4,M(0x2f7fd6),0,.05,-.45,BI);
const iv=M(0x3f9a4a),iv2=M(0x57b862);DV.L.forEach((l,j)=>{for(let k=0;k<4;k++)box(.98,.13,.98,k%2?iv:iv2,0,-.55-k*.36,0,l).rotation.z=(k%2?1:-1)*.22;for(let k=0;k<5;k++)box(.26,.26,.1,k%2?iv2:iv,-.3+k*.15,-.4-k*.32,.5,l).rotation.z=k});
B1.position.z=-1.6;for(let k=0;k<7;k++)box(.3,.3,.12,k%2?iv:iv2,-25+k*.12,.25+k*.3,-.35-(k%2)*.1).rotation.z=k;
const dave=(t)=>{DV.at(-22,-1.75,0,.17);DV.L.forEach(l=>l.rotation.x=-1.5);DV.A.forEach(a=>a.rotation.x=-.5);DV.face(t%2.6<.12?'sleep':'ok',0);BI.rotation.y=Math.sin(Math.floor(t*2.2)*2.4)*.9;BI.position.y=.55+(t*2.2%1<.15?.06:0)};
const walk=(p,x,z,ry,ph,a=.55)=>{p.at(x,z,ry);p.run(ph,a);p.up.rotation.x=.03};
const dusk=()=>{night(0);S.background=new T.Color(0xff9e74);S.fog=new T.Fog(0xffb892,45,140);hemi.color.set(0xffd2b8);hemi.intensity=1.45;key.color.set(0xff9248);key.intensity=2.3;lamp.intensity=25;wins.forEach(([m,o])=>m.emissive.set(o?0xa86a20:0))};
const RY=Math.PI/2;
window.draw=t=>{window.PUP=null;C.near=.1;all.forEach(p=>{p.G.visible=false;p.rest(t)});for(const o of[TK,D,BO,swt])o.visible=false;SM.forEach(s=>s.visible=false);zz.forEach(s=>s.visible=false);bub.forEach(s=>s.visible=false);LT.forEach(l=>l[0].visible=false);B1.visible=true;B2.visible=false;fire.intensity=torch.intensity=hl.intensity=0;C.up.set(0,1,0);WS.visible=true;FAR.visible=false;lamp.position.set(9.6,8.8,4.2);let m=0;const on=env('N',t);
 X.forEach((p,i)=>{walk(p,((t*3.2+i*9+22)%45)-26,-3.5,RY,t*7,.5);p.face('ok',0)});
 if(t<Q.sign){N.at(0,1.2,0);N.face('hero',on);const k=ss(0,Q.sign,t),e=1-Math.pow(1-cl(t/Q.sign),2);cam(lp(-3.4,-.9,e),lp(1.5,3.3,e),lp(20,10.2,e),lp(2.6,.7,e),lp(4.6,4.3,e),0,42);N.hd.rotation.y=.12-.12*k;}
 else if(t<Q.dave){const u=t-Q.sign,k=ss(0,Q.dave-Q.sign,u);cam(lp(3.0,4.7,k),lp(2.6,3.6,k),lp(15.5,12.6,k),lp(4.9,5.2,k),lp(4.3,4.9,k),-1,42);walk(LA,lp(-.5,9.5,u/2.4),1.0,RY,u*8.5);LA.face('ok',0)}
 else if(t<Q.dave2){X.forEach(p=>p.G.visible=false);N.at(-27.3,-.2,.28);N.face('hero',on);N.A[1].rotation.z=1.28*ss(.05,.3,t-Q.dave);N.A[1].rotation.x=-.15;N.hd.rotation.y=.45*ss(.1,.35,t-Q.dave)*(1-ss(.85,1.1,t-Q.dave));dave(t);const k=ss(Q.dave,Q.dave2,t);cam(lp(-22.4,-23.6,k),lp(3.4,3.7,k),lp(16.6,15.2,k),lp(-24.6,-24.6,k),lp(3.2,3.4,k),-1,42)}
 else if(t<Q.her){X.forEach(p=>p.G.visible=false);dave(t);const k=ss(Q.dave2,Q.her,t);cam(lp(-18.2,-20.9,k),lp(5.6,4.7,k),lp(8.0,5.0,k),-22,lp(3.6,4.7,k),-1.6,40)}
 else if(t<Q.every){const u=t-Q.her,d=Q.every-Q.her,x=lp(-8.5,4.2,u/d);walk(LA,x,2.4,RY,u*8.5);LA.face('ok',0);LA.hd.rotation.y=0;const k=ss(0,d,u);cam(x+lp(5.5,2.4,k),lp(1.3,3.5,k),lp(11.5,9.4,k),x+.3,lp(3.4,3.5,k),2.4,42)}
 else if(t<Q.built){const c=t<Q.single?0:t<Q.day?1:2,u=t-[Q.every,Q.single,Q.day][c];dave(t);walk(LA,-25.0+u*5.6,2.4,RY,u*8.5+.6);LA.face('ok',0);m=[0,2,1][c];X.forEach(p=>p.G.visible=false);lamp.position.set(-26,9,4.5);cam(-22.4,2.6,17.2-u*.7,-22.4,3.5,0,42)}
 else if(t<Q.stop){m=2;const u=t-Q.built,k=ss(0,Q.stop-Q.built,u);dave(t);X.concat(LA).forEach((p,i)=>{walk(p,-37+i*4.6+u*3.4,2.5,RY,u*7.5);p.face('ok',0)});lamp.position.set(-26,9,4.5);cam(lp(-12.5,-16.5,k),lp(12.5,4.4,k),lp(19,13.5,k),lp(-23,-22,k),lp(1.2,3.1,k),lp(1,0,k),46)}
 else{m=2;const u=t-Q.stop,k=ss(.5,Q.end-Q.stop,u),st=ss(0,.42,u);X.forEach((p,i)=>{walk(p,-13+i*4.8+u*3.4,-.9,RY,u*7.5);p.face('ok',0)});WS.visible=false;
  LA.at(lp(-1.3,0,1-Math.pow(1-cl(u/.42),2)),4.4,RY*(1-ss(.35,.95,u)));LA.run(u*7.5,.55*(1-st));LA.up.rotation.x=0;const up=ss(.5,.85,u)*(1-ss(Q.look-Q.stop-.12,Q.look-Q.stop+.12,u));LA.hd.rotation.x=-.32*up;LA.face(u>.45?'wide':'ok',0,0);const z=cl((t-(Q.end-.5))/.5);let px=lp(1.8,0,ss(0,.9,u)),py=lp(3.5,4.5,k),pz=lp(13.8,9.3,k),lx=0,ly=lp(4,4.62,k),lz=4.4;
  if(z>0){LA.G.updateMatrixWorld(true);const e=LA.hd.localToWorld(new T.Vector3((174-128)/256*1.25,.65+(128-112)/256*1.25,.58)),h=1-Math.pow(1-z,3),d=(pz-e.z)*Math.exp(Math.log(.125/(pz-e.z))*Math.pow(z,1.35));px=lp(px,e.x,h);py=lp(py,e.y,h);pz=e.z+d;lx=lp(lx,e.x,h);ly=lp(ly,e.y,h);lz=e.z-lp(.5,0,h)}
  cam(px,py,pz,lx,ly,lz,lp(42,38,k));if(z>0){C.near=.02;C.updateProjectionMatrix();C.updateMatrixWorld();const c=LA.hd.localToWorld(new T.Vector3((174-128)/256*1.25,.65+(128-112)/256*1.25,.58)),r=c.clone();r.x+=11/256*1.25;c.project(C);r.project(C);window.PUP=[(c.x+1)*540,(1-c.y)*960,Math.abs(r.x-c.x)*540]}}
 if(m==1)night(1);else if(m==2)dusk();else night(0);
 key.position.set(C.position.x-14,30,C.position.z+10);key.target.position.set(C.position.x,0,C.position.z-9);key.target.updateMatrixWorld();C.updateProjectionMatrix();R.render(S,C);return R.domElement.toDataURL('image/jpeg',.93).slice(23)};window.ready=1;
</script>
'''
open('scene6.html','w').write(s[:i]+new)
