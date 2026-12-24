import json,subprocess,sys
E='/home/claude/whatif-studio-/episodes'; T=json.load(open('/tmp/hb/t3.json')); LS=T['LS']; end=T['END']; S=E+'/hb2_train_sfx/sfx/'; H1=E+'/hb1_swish_sfx/sfx/'; H3=E+'/hb1_swish_sfx3/sfx/'
inp=[];f=[];lab=[]
def add(p,fl,at,n,l=True):
    i=len(inp); inp.append(p); ms=int(max(0,at)*1000); f.append(f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo,{fl},adelay={ms}|{ms}[{n}]'); l and lab.append(n)
for k,i in enumerate(LS): add(f'{E}/hb2_train/voice/tight/{i}.wav','anull',LS[i],f'v{k}',False)
n=len(LS); f.append(''.join(f'[v{k}]' for k in range(n))+f'amix=inputs={n}:normalize=0:duration=longest,loudnorm=I=-15:TP=-1.5:LRA=9,aresample=48000,asplit=2[vo][key]')
env="if(lt(t,2.7),0.8,if(between(t,28.0,29.2),0.15,if(between(t,29.2,30.4),0.15+(t-29.2)*0.7,if(between(t,41.4,45.9),1.35,if(gt(t,45.9),0.45,0.8)))))"
add(E+'/hb2_train_music2/music.mp3',f"apad,atrim=0:{end:.2f},volume='0.42*{env}':eval=frame,afade=t=out:st={end-.8:.2f}:d=0.8",0,'m0',False); f.append('[m0][key]sidechaincompress=threshold=0.05:ratio=3:attack=10:release=250[mu]'); lab.append('mu')
def fx(p,g,t0,d,nm,fi=.3,fo=.5,ss=0,ex=''): add(p,f"atrim={ss}:{ss+d},asetpts=PTS-STARTPTS,{ex}volume={g},afade=t=in:d={fi},afade=t=out:st={d-fo:.2f}:d={fo}",t0,nm)
fx(S+'steel.mp3',.9,0,3.2,'s0',.02,1.); fx(S+'room.mp3',.10,3.4,9.0-.9,'r0',1.,1.2,0,'lowpass=f=1200,'); fx(S+'room.mp3',.08,11.2,3.0,'r1',.5,.8,0,'lowpass=f=1200,')
fx(S+'water.mp3','18dB',16.3,5.6,'w0',.4,.8); fx(S+'steel.mp3',.55,22.6,2.2,'s1',.3,.4,3)
fx(S+'groan.mp3',.42,22.9,3.0,'g0',.05,1.4)
for k,t in enumerate((25.1,25.6,26.1,26.6,27.1,27.6)): add(H1+'fader.mp3',f'volume={.35+.08*k:.2f}',t-.76,f'c{k}')
fx(S+'groan.mp3',.75,28.3,3.4,'g1',.03,1.6); fx(S+'motor.mp3',.24,30.4,5.4,'mo',.25,.4); fx(S+'steel.mp3',.8,35.95,5.4,'s2',.2,.5,2)
fx(S+'morning.mp3','26dB',41.6,4.4,'b0',.8,.4); add(H3+'whoosh.mp3','lowpass=f=900,volume=0.12',41.3,'wh'); fx(H1+'tv.mp3',.09,45.95,end-45.95,'tv',.1,.3)
f.append('[vo]'+''.join(f'[{l}]' for l in lab)+f'amix=inputs={len(lab)+1}:normalize=0:duration=longest,atrim=0:{end:.3f},alimiter=limit=0.89:level=false[a]')
r=subprocess.run(['ffmpeg','-y','-v','error']+sum([['-i',p] for p in inp],[])+['-i','/tmp/hb/silent3.mp4','-filter_complex',';'.join(f),'-map',f'{len(inp)}:v','-map','[a]','-c:v','libx264','-crf','20','-preset','fast','-maxrate','14M','-bufsize','20M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','/home/claude/out/Hotbox 2 field train.mp4'],capture_output=True,text=True); print(r.returncode,r.stderr[-900:])
