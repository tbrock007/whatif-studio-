"""rough.py episode_folder [every=10] [song.wav] : a fast moving rough cut of the WHOLE video with its sound, before the full render. free, about 5 minutes on 2 cores (run it in the background)
writes rough.mp4 (small, about 2 to 4 frames a second) and rough_sheet.jpg (one picture a second with the time on it) in /tmp/rough/<episode>"""
import sys,os,json,subprocess,glob
from PIL import Image,ImageDraw
ep=os.path.abspath(sys.argv[1]);st=int(sys.argv[2]) if len(sys.argv)>2 else 10;out=f'/tmp/rough/{os.path.basename(ep)}';fr=out+'/f';subprocess.run(['rm','-rf',out]);os.makedirs(fr)
nf=int(subprocess.run([sys.executable,'-c','import anim;print(anim.NF)'],cwd=ep,capture_output=True,text=True).stdout.split()[-1]);F=list(range(0,nf,st));n=os.cpu_count() or 2
P=[subprocess.Popen([sys.executable,'anim.py','prev',fr,json.dumps(F[i::n])],cwd=ep,stdout=subprocess.DEVNULL) for i in range(n)];bad=[p.wait() for p in P]
J=sorted(glob.glob(fr+'/*.jpg'))
if any(bad) or len(J)!=len(F):sys.exit(f'rough cut failed: {len(J)} of {len(F)} frames')
open(out+'/l.txt','w').writelines(f"file '{j}'\nduration {st/24}\n" for j in J)
snd=sys.argv[3] if len(sys.argv)>3 else next((x for x in(ep+'/mix.wav',ep+'/song.wav') if os.path.exists(x)),None)
subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',out+'/l.txt']+(['-i',snd,'-shortest'] if snd else [])+['-vf','scale=360:-2','-r','24','-pix_fmt','yuv420p',out+'/rough.mp4'],check=True)
S=[J[min(len(J)-1,round(t*24/st))] for t in range(int(nf/24))];C=12;w,h=150,267;im=Image.new('RGB',(C*w,-(-len(S)//C)*h))
for i,j in enumerate(S):t=Image.open(j).resize((w,h));ImageDraw.Draw(t).text((5,4),f'0:{i:02d}' if i<60 else f'1:{i-60:02d}',fill=(255,60,60));im.paste(t,(i%C*w,i//C*h))
im.save(out+'/rough_sheet.jpg',quality=88);print(out,len(J),'frames')
