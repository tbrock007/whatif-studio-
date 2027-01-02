"""python3 kit/paper/finish.py episodes/histN_name out.mp4 [fix_folder] : joins the silent parts on the `videos` branch (<episode>_v1.pNN.mp4) with the mix.
fix_folder : frames 00551.jpg ... drawn again after the render, they replace the old ones. then it checks length, loudness, single frame glitches"""
import cv2,subprocess,os,sys,numpy as np
E=os.path.abspath(sys.argv[1]);O=sys.argv[2];X=sys.argv[3] if len(sys.argv)>3 else None;n_=os.path.basename(E);W='/tmp/fin_'+n_;os.makedirs(W,exist_ok=True);R=lambda *a,**k:subprocess.run(a,check=True,**k)
R('git','fetch','-q','--depth=1','--filter=blob:none','origin','videos',cwd=E);L=[l for l in subprocess.run(['git','ls-tree','-r','--name-only','--full-tree','FETCH_HEAD'],cwd=E,capture_output=True,text=True).stdout.split() if l.startswith(f'videos/{n_}_v1.p')]
for l in L:open(f'{W}/{os.path.basename(l)}','wb').write(subprocess.run(['git','show','FETCH_HEAD:'+l],cwd=E,capture_output=True,check=True).stdout)
if not os.path.exists(E+'/song.wav'):R(sys.executable,'song.py','song.wav',cwd=E)
R(sys.executable,'mix.py','mix.wav',cwd=E)
p=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 24 -i - -i {E}/mix.wav -map 0:v -map 1:a -c:v libx264 -preset medium -b:v 10.5M -maxrate 14M -bufsize 20M -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 320k -movflags +faststart'.split()+[O],stdin=subprocess.PIPE);n=0;S=[]
for l in sorted(L):
    c=cv2.VideoCapture(f'{W}/{os.path.basename(l)}')
    while 1:
        o,f=c.read()
        if not o:break
        g=f'{X}/{n:05d}.jpg';f=cv2.imread(g) if X and os.path.exists(g) else f;p.stdin.write(f.tobytes());S.append(cv2.resize(f,(90,160)).astype('f4'));n+=1
p.stdin.close();p.wait();d=lambda a,b:abs(S[a]-S[b]).mean();D=[d(i,i+1) for i in range(n-1)]
print(n,'frames',round(n/24,2),'s',os.path.getsize(O),'bytes. single frame glitches:',[i for i in range(1,n-1) if D[i-1]>5 and D[i]>5 and d(i-1,i+1)<.55*min(D[i-1],D[i])])
print(' '.join(subprocess.run(['ffmpeg','-i',O,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary:')[-1].split()))
