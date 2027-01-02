"""python3 finish.py outdir : silent parts on the `videos` branch (hist13_versatile_v1) + the mid-shot frames fixed after that render (redrawn here into outdir/fix, list below) + mix_fx.wav. run mix.py mix_fx.wav fx first"""
import cv2,subprocess,sys,os,glob
D=os.path.dirname(os.path.abspath(__file__));W=sys.argv[1]
if not glob.glob(W+'/p0.mp4'):
    subprocess.run(['git','fetch','-q','--depth=1','--filter=blob:none','origin','videos'],cwd=D,check=True);os.makedirs(W,exist_ok=True)
    for i in range(7):open(f'{W}/p{i}.mp4','wb').write(subprocess.run(['git','show',f'FETCH_HEAD:videos/hist13_versatile_v1.p0{i}.mp4'],cwd=D,capture_output=True,check=True).stdout)
if not os.path.isdir(W+'/fix'):subprocess.run([sys.executable,'anim.py','chunk','0','1'],cwd=D,env={**os.environ,'FRAMES':'82,110,165,220,275,330,385,467,468,522,523,577,578,632,633,687,688,742,743,797,798,866,867,935,990,1045,1100,1168,1169,1237,1292,1374,1375','OUT_DIR':W+'/fix'},check=True)
p=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 24 -i - -i {D}/mix_fx.wav -map 0:v -map 1:a -c:v libx264 -preset medium -b:v 10M -maxrate 14M -bufsize 20M -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 320k -movflags +faststart'.split()+[W+'/Franz and Charlie - for Versatile.mp4'],stdin=subprocess.PIPE);n=0
for i in range(7):
    c=cv2.VideoCapture(f'{W}/p{i}.mp4')
    while 1:
        o,f=c.read()
        if not o:break
        g=f'{W}/fix/{n:05d}.jpg';p.stdin.write((cv2.imread(g) if os.path.exists(g) else f).tobytes());n+=1
p.stdin.close();print(n,'frames',p.wait())
