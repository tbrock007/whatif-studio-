"""mix.py silent.mp4 out.mp4 ; MODE=bed|vo for level checks"""
import subprocess,sys,os
E=os.path.dirname(os.path.abspath(__file__))+'/../..'; sys.path.insert(0,E+'/boys01_nye'); from sched import ST,EN,END,SPK
SF=E+'/boys01_sfx/sfx/'; MU=E+'/boys01_music/music.mp3'; SE=E+'/hb3_ref_sfx/sfx/'; inp=[];f=[];lab=[];V=[]
def add(p,fl,at,n,main=True):
    i=len(inp); inp.append(p); ms=int(max(0,at)*1000); f.append(f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo,{fl},adelay={ms}|{ms}[{n}]'); main and lab.append(n)
def fx(p,g,at,d,n,ss=0,fi=.01,fo=.15,ex='',main=True): add(p,f"atrim={ss}:{ss+d},asetpts=PTS-STARTPTS,{ex}volume={g},afade=t=in:d={fi},afade=t=out:st={max(0,d-fo):.2f}:d={fo}",at,n,main)
for k,i in enumerate(ST):
    room=',aecho=0.8:0.6:28|47:0.28|0.18' if i=='16t' else ''; lv={'05b':1.7,'14b':1.35}.get(i,1.); add(f'{E}/boys01_nye/voice/tight/{i}.wav',f'highpass=f=75,loudnorm=I=-17:TP=-2:LRA=9,aresample=48000,volume={lv}{room}',ST[i],f'v{k}',False); V.append(f'[v{k}]')
f.append(''.join(V)+f'amix=inputs={len(V)}:normalize=0:duration=longest,acompressor=threshold=0.18:ratio=2.5:attack=8:release=120,volume=1.3,asplit=2[vo][key]')
z=EN['17']-.35
fx(MU,.17,0,17.6,'m1',0,.05,.4,'',False); fx(MU,.17,ST['07']-.2,min(9.,ST['10']-ST['07']+1),'m2',8.0,.05,.5,'',False); fx(MU,.17,ST['10']+.6,z-ST['10']-.6,'m3',0,.2,.06,'',False); fx(MU,.19,ST['21k']+.9,END-ST['21k']-.9,'m4',0,.02,.25,'',False)
f.append('[m1][m2][m3][m4]amix=inputs=4:normalize=0:duration=longest[mm];[mm][key]sidechaincompress=threshold=0.06:ratio=3:attack=10:release=250[mu]'); lab.append('mu')
fx(SF+'ding.mp3',.9,.10,.9,'d0'); fx(SF+'ding.mp3',.9,ST['01']+.75,.9,'d1'); fx(SF+'whoosh.mp3',.10,ST['01']+1.50,.6,'w1'); fx(SF+'ding.mp3',.8,ST['03']+1.05,.9,'d2'); fx(SF+'flush.mp3',.20,EN['03']-.55,1.0,'fl',.10,.02,.35)
fx(SF+'snore.mp3',.35,ST['04']+.05,1.6,'s1',.2); fx(SF+'snore.mp3',.40,EN['05b']-.05,1.7,'s2',.2); fx(SF+'can.mp3',.22,ST['11']+.10,.8,'c1'); fx(SF+'ding.mp3',.8,ST['12m']-.05,.9,'d3'); fx(SF+'doorshut.mp3',6.,EN['14b']+.25,1.2,'dr')
fx(SF+'shower.mp3',.42,ST['16t']-.10,ST['17']-ST['16t'],'sh',0,.01,.05); fx(SF+'fireworks.mp3',.20,z+.05,9.0,'fw',0,.05,1.2,'lowpass=f=1400,'); fx(SF+'blower.mp3',.20,z+.62,1.2,'bl'); fx(SF+'fireworks.mp3',.10,z+8.4,max(1.,END-z-8.4),'fw2',1.0,.8,.4,'lowpass=f=1200,'); fx(SF+'ding.mp3',.9,EN['21k']+.10,.9,'d4')
M=os.environ.get('MODE',''); A=''.join(f'[{l}]' for l in lab)
if M=='bed': f.append(f'[vo]volume=0[vx];[vx]{A}amix=inputs={len(lab)+1}:normalize=0:duration=longest,atrim=0:{END}[a]')
elif M=='vo': f.append(f'{A}amix=inputs={len(lab)}:normalize=0,volume=0[bx];[vo][bx]amix=inputs=2:normalize=0,atrim=0:{END}[a]')
else: f.append(f'[vo]{A}amix=inputs={len(lab)+1}:normalize=0:duration=longest,atrim=0:{END},alimiter=limit=0.89:level=false,loudnorm=I=-14:TP=-1.2:LRA=11,aresample=48000[a]')
r=subprocess.run(['ffmpeg','-y','-v','error']+sum([['-i',p] for p in inp],[])+['-i',sys.argv[1],'-filter_complex',';'.join(f),'-map',f'{len(inp)}:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-t',str(END),'-movflags','+faststart',sys.argv[2]],capture_output=True,text=True); print(r.returncode,r.stderr[-700:])
