"""python3 finish.py outdir : joins the silent parts on the `videos` branch (hist13_franz_v1) with both sound versions. needs kit/music/setup.sh and score.py, mix.py first (mix.wav, mix_fx.wav)"""
import subprocess,sys,os
D=os.path.dirname(os.path.abspath(__file__));W=sys.argv[1];R=lambda *a:subprocess.run(a,check=True,cwd=D)
R('git','fetch','-q','--depth=1','--filter=blob:none','origin','videos');L=[x for x in subprocess.run(['git','ls-tree','-r','--full-tree','--name-only','FETCH_HEAD'],cwd=D,capture_output=True,text=True).stdout.split() if 'hist13_franz_v1.p' in x];L.sort();print(L)
with open(W+'/l.txt','w') as f:
    for i,x in enumerate(L):open(f'{W}/p{i}.mp4','wb').write(subprocess.run(['git','show','FETCH_HEAD:videos/'+os.path.basename(x)],cwd=D,capture_output=True,check=True).stdout);f.write(f"file 'p{i}.mp4'\n")
for n,a in(('our score','mix.wav'),('for the trending sound','mix_fx.wav')):R('ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',W+'/l.txt','-i',D+'/'+a,'-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-b:v','10M','-maxrate','14M','-bufsize','20M','-pix_fmt','yuv420p','-c:a','aac','-b:a','320k','-shortest','-movflags','+faststart',f'{W}/Franz and Charlie - {n}.mp4')
