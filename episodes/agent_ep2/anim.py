"""anim.py : painted frames of any episode 2 scene. SCENE=lobby|closet|..  python anim.py chunk i n | prev out frames"""
import sys,os,time,subprocess; ARGS=sys.argv[1:]; H_=os.path.dirname(os.path.abspath(__file__)); E1=H_+'/../agent_ep1'
try: import cv2,OpenEXR,scipy
except ImportError: subprocess.run([sys.executable,'-m','pip','install','-q','opencv-python-headless','OpenEXR','scipy'],check=True)
sys.path.insert(0,os.path.join(H_,os.environ['SCENE'])); sys.argv=['x','none']; from scene import *
s=open(E1+'/slots/anim.py').read(); s=s.replace("os.path.dirname(os.path.abspath(__file__))",repr(E1+'/slots')); a=s.index("import OpenEXR; sys.path")
i=s.index("; d=["); j=s.index("[k]; tgt="); s=s[:i]+"; d=SH[k][5]; tgt="+s[j+len("[k]; tgt="):]
i=s.index("    e=["); j=s.index("*1.05",i); s=s[:i]+"    e=KEYK*float(np.interp(d,[.7,1.1,1.5,2.,2.6,3.8,5.],[45,90,130,225,310,460,520]))"+s[j:]
i=s.index("mid=CUT[k]+"); j=s.index("; pose_all(mid)"); s=s[:i]+"mid=CUT[k]+(CUT[k+1]-CUT[k])*.55"+s[j:]
b="9000,(1,.80,.60)"; assert b in s; s=s.replace(b,"SPOTE,SPOTC"); exec(compile(s[a:],'anim','exec'))
