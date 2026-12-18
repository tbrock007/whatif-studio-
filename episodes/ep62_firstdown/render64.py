import subprocess, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r64, px
n = int(px.TOTAL * px.FPS)
p = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r",str(px.FPS),"-i","-",
  "-c:v","libx264","-preset","veryfast","-crf","17","-pix_fmt","yuv420p",f"{px.EP}/video64_silent.mp4"], stdin=subprocess.PIPE)
for i in range(n): p.stdin.write(r64.frame64(i / px.FPS).tobytes())
p.stdin.close(); p.wait(); print("frames", n)
