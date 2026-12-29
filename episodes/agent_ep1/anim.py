"""anim.py : painted frames of any episode 1 scene. SCENE=sneeze|martini|lunch  python anim.py chunk i n | prev out frames"""
import sys,os,time,subprocess; ARGS=sys.argv[1:]; H_=os.path.dirname(os.path.abspath(__file__))
try: import cv2,OpenEXR,scipy
except ImportError: subprocess.run([sys.executable,'-m','pip','install','-q','opencv-python-headless','OpenEXR','scipy'],check=True)
sys.path.insert(0,os.path.join(H_,os.environ['SCENE'])); sys.argv=['x','none']; from scene import *
s=open(H_+'/slots/anim.py').read(); s=s.replace("os.path.dirname(os.path.abspath(__file__))",repr(H_+'/slots')); a=s.index("import OpenEXR; sys.path"); 
i=s.index("; d=["); j=s.index("[k]; tgt="); s=s[:i]+"; d=SH[k][5]; tgt="+s[j+len("[k]; tgt="):]
i=s.index("    e=["); j=s.index("*1.05",i); s=s[:i]+"    e=float(np.interp(d,[1.1,1.5,2.,2.6,3.8,5.],[90,130,225,310,460,520]))"+s[j:]
i=s.index("mid=CUT[k]+"); j=s.index("; pose_all(mid)"); s=s[:i]+"mid=CUT[k]+(CUT[k+1]-CUT[k])*.55"+s[j:]; exec(compile(s[a:],'anim','exec'))
