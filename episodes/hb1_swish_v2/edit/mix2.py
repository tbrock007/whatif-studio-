import json,subprocess
E='/home/claude/whatif-studio-/episodes'; T=json.load(open('/tmp/hb/t2.json')); LS=T['LS']; end=T['END']; S1=E+'/hb1_swish_sfx/sfx/'; S2=E+'/hb1_swish_sfx2/sfx/'; S3=E+'/hb1_swish_sfx3/sfx/'
inp=[];f=[];lab=[]
def add(p,fl,at,n,l=True):
    i=len(inp); inp.append(p); ms=int(max(0,at)*1000); f.append(f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo,{fl},adelay={ms}|{ms}[{n}]'); l and lab.append(n)
for k,i in enumerate(LS): add(f'{E}/hb1_swish_v2/voice/tight/{i}.wav','anull',LS[i],f'v{k}',False)
n=len(LS); f.append(''.join(f'[v{k}]' for k in range(n))+f'amix=inputs={n}:normalize=0:duration=longest,loudnorm=I=-15:TP=-1.5:LRA=9,aresample=48000,asplit=2[vo][key]')
env="if(between(t,20.0,21.95),0.35,if(between(t,40.9,43.0),0,if(between(t,43.0,44.5),(t-43)/1.5,1)))"
add(E+'/hb1_swish_music/music.mp3',f"apad,atrim=0:{end:.2f},volume='0.40*{env}':eval=frame,afade=t=out:st={end-1:.2f}:d=1",0,'m0',False)
f.append('[m0][key]sidechaincompress=threshold=0.05:ratio=3:attack=10:release=250[mu]'); lab.append('mu')
sw=S2+'swish2.mp3'; ar=S1+'arena.mp3'
add(ar,"lowpass=f=1800,volume=0.08,atrim=0:3.2",0,'a0')
add(ar,"volume='0.08+0.42*min(1,t/1.3)*if(gt(t,2.7),max(0,1-(t-2.7)/1.6),1)':eval=frame,atrim=0:4.6,afade=t=out:st=3.4:d=1.2",3.2,'a1')   # crowd buries the shot
add(sw,'volume=0.75',.80,'s0'); add(sw,'lowpass=f=1500,volume=0.16',4.95,'s1'); add(sw,'highpass=f=120,volume=0.85',13.1,'s2'); add(sw,'volume=1.0,aecho=0.8:0.5:90|180:0.25|0.12',42.0,'s3')
for k,t in enumerate((3.2,6.4,15.4,30.7)): add(S3+'whoosh.mp3','lowpass=f=900,volume=0.10',t,f'w{k}')
add(S3+'glass.mp3','volume=13dB',21.95,'g0'); add(S2+'thud1.mp3','lowpass=f=900,volume=0.7',21.95,'g1'); add(S3+'rumble.mp3','lowpass=f=260,volume=0.75,afade=t=in:d=0.25,afade=t=out:st=1.6:d=1.2',22.35,'g2')
for k,t in enumerate((27.75,29.80)): add(S2+'thud1.mp3','volume=1.0',t,f'd{k}'); add(S2+'thud2.mp3','volume=0.6',t,f'e{k}'); add(S3+'rumble.mp3','lowpass=f=300,volume=0.6,atrim=0:1.7,afade=t=out:st=0.6:d=1.1',t+.05,f'r{k}')
add(S3+'sneakers.mp3','volume=0.55,atrim=0:3.7,afade=t=in:d=0.3,afade=t=out:st=3.1:d=0.6',31.2,'k0')
add(S1+'fader.mp3','volume=0.9',40.55,'f0'); add(S1+'tv.mp3','volume=0.10,atrim=0:3.6,afade=t=in:d=0.5',46.12,'tv')
f.append('[vo]'+''.join(f'[{l}]' for l in lab)+f'amix=inputs={len(lab)+1}:normalize=0:duration=longest,atrim=0:{end:.3f},alimiter=limit=0.89:level=false[a]')
r=subprocess.run(['ffmpeg','-y','-v','error']+sum([['-i',p] for p in inp],[])+['-i','/tmp/hb/silent2.mp4','-filter_complex',';'.join(f),'-map',f'{len(inp)}:v','-map','[a]','-c:v','libx264','-crf','20','-preset','fast','-maxrate','14M','-bufsize','20M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','/home/claude/out/Hotbox 1 swish.mp4'],capture_output=True,text=True); print(r.returncode,r.stderr[-900:])
