"""python3 finish.py out.mp4 : rebuilds the finished video from the silent parts on the `videos` branch (hist11_norton_v1), the fixed protest shot and the mix. about 4 minutes. needs setup.sh first
the protest shot (frames 551-592) was fixed after the full render, so it is drawn again here"""
import cv2,subprocess,os,sys
D=os.path.dirname(os.path.abspath(__file__));W='/tmp/norton';os.makedirs(W+'/fix',exist_ok=True);R=lambda *a,**k:subprocess.run(a,check=True,**k)
R('git','fetch','-q','--depth=1','--filter=blob:none','origin','videos',cwd=D)
for i in range(7):open(f'{W}/p{i}.mp4','wb').write(subprocess.run(['git','show',f'FETCH_HEAD:videos/hist11_norton_v1.p0{i}.mp4'],cwd=D,capture_output=True,check=True).stdout)
if not os.path.exists(D+'/song.wav'):R(sys.executable,'song.py','song.wav',cwd=D)
R(sys.executable,'mix.py','mix.wav',cwd=D);R(sys.executable,'anim.py','chunk','0','1',cwd=D,env={**os.environ,'FRAMES':'551-592','OUT_DIR':W+'/fix'})
p=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 24 -i - -i {D}/mix.wav -map 0:v -map 1:a -c:v libx264 -preset medium -b:v 10.5M -maxrate 14M -bufsize 20M -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 320k -movflags +faststart'.split()+[sys.argv[1]],stdin=subprocess.PIPE);n=0
for i in range(7):
    c=cv2.VideoCapture(f'{W}/p{i}.mp4')
    while 1:
        o,f=c.read()
        if not o:break
        g=f'{W}/fix/{n:05d}.jpg';p.stdin.write((cv2.imread(g) if os.path.exists(g) else f).tobytes());n+=1
p.stdin.close();sys.exit(p.wait() or (n!=1524 and f'{n} frames, expected 1524'))
