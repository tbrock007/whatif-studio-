// node render.mjs notes.json outdir : plays every stem through the GeneralUser GS bank (free for commercial music). needs npm generaluser + spessasynth_core in cwd
import {SoundBankLoader,SpessaSynthProcessor} from 'spessasynth_core';import fs from 'fs';
const J=JSON.parse(fs.readFileSync(process.argv[2])),out=process.argv[3],SR=48000;const buf=fs.readFileSync('node_modules/generaluser/GeneralUser.sf2');const bank=SoundBankLoader.fromArrayBuffer(buf.buffer.slice(buf.byteOffset,buf.byteOffset+buf.length));
for(const [name,st] of Object.entries(J.stems)){
  const s=new SpessaSynthProcessor(SR,{enableEffects:true});await s.processorInitialized;s.soundBankManager.addSoundBank(bank,'main');
  const ev=[];st.forEach((p,c)=>{const ch=p.drum?9:(c>=9?c+1:c);if(!p.drum)s.programChange?s.programChange(ch,p.prog):s.processMessage([0xC0|ch,p.prog]);s.controllerChange(ch,7,p.vol??110);s.controllerChange(ch,10,p.pan??64);s.controllerChange(ch,91,p.rev??30);
    for(const [t,d,n,v] of p.notes){ev.push([Math.round(t*SR),1,ch,n,v]);ev.push([Math.round((t+d)*SR),0,ch,n,0])}});
  ev.sort((a,b)=>a[0]-b[0]||a[1]-b[1]);const N=Math.round(J.len*SR),L=new Float32Array(N),R=new Float32Array(N);let i=0,o=0;
  while(o<N){while(i<ev.length&&ev[i][0]<=o){const e=ev[i++];e[1]?s.noteOn(e[2],e[3],e[4]):s.noteOff(e[2],e[3])}const k=Math.min(64,N-o);const l=new Float32Array(k),r=new Float32Array(k);s.process(l,r);L.set(l,o);R.set(r,o);o+=k}
  const b=Buffer.alloc(N*8);for(let j=0;j<N;j++){b.writeFloatLE(L[j],j*8);b.writeFloatLE(R[j],j*8+4)}fs.writeFileSync(`${out}/${name}.f32`,b);console.log(name,ev.length/2)}
