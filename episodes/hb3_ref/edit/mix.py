"""mix.py silent.mp4 out.mp4"""
import json,subprocess,sys,os
E=os.path.dirname(os.path.abspath(__file__))+'/../..'; TM=json.load(open(E+'/hb3_ref/timing.json')); LS={l['id']:l['start'] for l in TM}; LE={l['id']:l['end'] for l in TM}; end=64.5; S=E+'/hb3_ref_sfx/sfx/'; H1=E+'/hb1_swish_sfx/sfx/'; H3=E+'/hb1_swish_sfx3/sfx/'; MU=E+'/hb3_ref_music/music.mp3'
inp=[];f=[];lab=[]
def add(p,fl,at,n,l=True):
    i=len(inp); inp.append(p); ms=int(max(0,at)*1000); f.append(f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo,{fl},adelay={ms}|{ms}[{n}]'); l and lab.append(n)
V=[]
for k,i in enumerate(LS):
    pa='mic' in i; fl='highpass=f=320,lowpass=f=3600,acompressor=threshold=0.1:ratio=4,volume=2.6,aecho=0.8:0.75:140|290|460:0.42|0.26|0.15' if pa else ('highpass=f=75,equalizer=f=3200:t=q:w=1:g=1.5'+(',lowpass=f=2600,volume=1.1' if i=='x' else ''))
    add(f'{E}/hb3_ref/voice/tight/{i}.wav',fl,LS[i],f'v{k}',False); V.append(f'[v{k}]')
f.append(''.join(V)+f'amix=inputs={len(V)}:normalize=0:duration=longest,loudnorm=I=-15:TP=-1.5:LRA=9,aresample=48000,asplit=2[vo][key]')
def fx(p,g,t0,d,nm,fi=.02,fo=.3,ss=0,ex='',main=True): add(p,f"atrim={ss}:{ss+d},asetpts=PTS-STARTPTS,{ex}volume={g},afade=t=in:d={fi},afade=t=out:st={max(0,d-fo):.2f}:d={fo}",t0,nm,main)
fx(MU,.36,0,3.25,'m1',.01,.12,7.0,'',False); fx(MU,2.0,3.35,5.7,'m2',.1,.4,.2,'',False); fx(MU,.46,9.25,18.7,'m3',.01,.25,6.2,'',False); fx(MU,.42,39.3,19.3,'m4',.02,1.2,40.0,'',False)
f.append('[m1][m2][m3][m4]amix=inputs=4:normalize=0:duration=longest[mm];[mm][key]sidechaincompress=threshold=0.05:ratio=3:attack=10:release=220[mu]'); lab.append('mu')
fx(S+'roar.mp3',.075,0,3.3,'r0',.02,.08); fx(S+'slow.mp3',.07,.9,2.2,'sl',.05,.8); fx(S+'whistle.mp3',.06,0,.9,'wh',.01,.4,.15)
fx(S+'office.mp3',.75,3.25,5.0,'of',.05,.3); fx(S+'office.mp3',.55,8.0,1.22,'of2',.1,.1,1.0)
fx(S+'roar.mp3',.05,9.25,8.0,'r1',.05,1.0,0,'lowpass=f=700,'); fx(S+'roar.mp3',.05,16.8,8.0,'r2',.8,.8,0,'lowpass=f=700,')
add(S+'catch.mp3','volume=0.75',11.62-.22,'ca'); add(S+'step.mp3','volume=26dB',12.78-.09,'st'); add(S+'step.mp3','volume=24dB',13.05-.09,'st2')
for k,t in enumerate((20.5,21.62,23.12,23.98,24.68,25.36,26.66)): add(H3+'whoosh.mp3',f'volume={.16+.02*k:.2f}',t-.16,f'w{k}')
fx(S+'heart.mp3',"'if(lt(t,5.5),0.25+0.13*t,0.95)':eval=frame",23.1,7.9,'he',.3,.6); fx(S+'slow.mp3',.30,28.6,2.4,'s2',.02,1.2)
add(S+'hit.mp3','volume=0.62',31.50-.23,'hi'); fx(S+'roar.mp3',.07,31.5,2.0,'r3',.02,.4)
add(S+'mic.mp3','volume=0.09',33.30-.37+.05,'mi'); fx(S+'boo.mp3',.11,35.45,4.0,'bo',.15,.5); fx(S+'boo.mp3',.075,39.2,8.0,'b2',.3,.6,0,'lowpass=f=1500,'); fx(H3+'rumble.mp3',.25,47.0,6.4,'ru',.6,.8)
fx(S+'heart.mp3',.40,48.6,4.6,'h2',.5,.5); add(S+'mic.mp3','volume=0.11',60.98-.37+.05,'m9'); fx(S+'boo.mp3',.40,63.08,1.42,'b3',.12,.12,.5); pass
f.append('[vo]'+''.join(f'[{l}]' for l in lab)+f'amix=inputs={len(lab)+1}:normalize=0:duration=longest,atrim=0:{end},alimiter=limit=0.89:level=false,loudnorm=I=-14:TP=-1.2:LRA=11,aresample=48000[a]')
r=subprocess.run(['ffmpeg','-y','-v','error']+sum([['-i',p] for p in inp],[])+['-i',sys.argv[1],'-filter_complex',';'.join(f),'-map',f'{len(inp)}:v','-map','[a]','-c:v','copy' if 'copy' in sys.argv else 'libx264']+([] if 'copy' in sys.argv else ['-crf','19','-preset','medium','-maxrate','16M','-bufsize','24M','-pix_fmt','yuv420p'])+['-c:a','aac','-b:a','192k','-t',str(end),'-movflags','+faststart',sys.argv[2]],capture_output=True,text=True); print(r.returncode,r.stderr[-900:])
