const FR=JSON.parse(require('fs').readFileSync('frames.json'));const PT=+(process.env.PT||8123),{chromium}=require('/opt/npm-tools/node_modules/playwright'),http=require('http'),fs=require('fs'),{spawn}=require('child_process');
(async()=>{const srv=http.createServer((q,r)=>{const f='.'+q.url;r.setHeader('content-type',f.endsWith('js')?'text/javascript':'text/html');fs.existsSync(f)?r.end(fs.readFileSync(f)):(r.statusCode=404,r.end())}).listen(PT);
const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage({viewport:{width:1080,height:1920}});
p.on('console',m=>console.log(m.text()));p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('http://localhost:'+PT+'/'+(process.env.PG||'scene.html')+'');await p.waitForFunction('window.ready');
const a=process.argv.slice(2);if(a[0]!=='full'){for(const t of a){const s=Date.now();fs.writeFileSync(`f_${t}.jpg`,Buffer.from(await p.evaluate(t=>draw(t),+t),'base64'));console.log(t,Date.now()-s,'ms')}}
else{const n=Math.round(+a[1]*30),ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-c:v','mjpeg','-r','30','-i','-','-c:v','libx264','-crf','17','-preset','veryfast','-pix_fmt','yuv420p',''+(process.env.OUT||'bait')+'_tmp.mp4'],{stdio:['pipe','inherit','inherit']});
for(let i=+process.env.A;i<+process.env.B;i++){if(!ff.stdin.write(Buffer.from(await p.evaluate(t=>draw(t),FR[i]),'base64')))await new Promise(r=>ff.stdin.once('drain',r))}
ff.stdin.end();await new Promise(r=>ff.on('close',c=>{if(!c)fs.renameSync(''+(process.env.OUT||'bait')+'_tmp.mp4',(process.env.OUT||'bait')+'.mp4');r()}))}
await b.close();srv.close()})();
