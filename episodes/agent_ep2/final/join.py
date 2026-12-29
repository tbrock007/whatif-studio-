"""join.py framesdir out.mp4 : scene videos in edit order, with the countdown painted on top. python join.py <dir with scene.mp4> silent.mp4"""
import sys,os,subprocess,math,numpy as np,cv2
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D+'/..'); import plan
W,H=1080,1920; FPS=24; V=sys.argv[1]
def frames(s): p=subprocess.run(['ffprobe','-v','error','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',f'{V}/{s}.mp4'],capture_output=True,text=True).stdout; return int(p.strip().strip(','))
def shot(s,a,b):
    p=subprocess.Popen(['ffmpeg','-v','error','-i',f'{V}/{s}.mp4','-vf',f'trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    while True:
        x=p.stdout.read(W*H*3)
        if len(x)<W*H*3: break
        yield np.frombuffer(x,np.uint8).reshape(H,W,3)
    p.wait()
A={}; cuts={}
SEG={'0':'abcdef','1':'bc','2':'abged','3':'abgcd','4':'fgbc','5':'afgcd','6':'afgedc','7':'abc','8':'abcdefg','9':'abfgcd'}; g_=np.random.default_rng(3); JIT={(i,k):g_.uniform(-1.6,1.6,(6,2)) for i in range(4) for k in 'abcdefg'}
def seg(k,x,y,w,h,t):
    m=y+h/2; P={'a':((x,y),(x+w,y)),'d':((x,y+h),(x+w,y+h)),'g':((x,m),(x+w,m)),'f':((x,y),(x,m)),'b':((x+w,y),(x+w,m)),'e':((x,m),(x,y+h)),'c':((x+w,m),(x+w,y+h))}[k]
    (a,b),(c,d)=P; hz=b==d; q=t/2; e=t*.62
    return np.array([(a+e*.35,b),(a+e,b-q),(c-e,b-q),(c-e*.35,b),(c-e,b+q),(a+e,b+q)] if hz else [(a,b+e*.35),(a+q,b+e),(a+q,d-e),(a,d-e*.35),(a-q,d-e),(a-q,b+e)],float)
def timer(im,g):
    if g>=plan.BOOM: return im
    s_,k_=next((s,k) for s,k,d in plan.ORDER if plan.ST[s,k][0]<=g+1e-6<plan.ST[s,k][0]+d)
    if (s_,k_) in(('lobby',0),('dining',2),('dining',4),('dining',5),('lounge',6)): return im
    v=plan.clock_at(g); n=max(0,math.ceil(v-1e-6)); live=g<plan.PULL or g>=plan.REPLUG+.45; hot=n<=10; txt='%02d%02d'%divmod(n,60); fr=v-math.floor(v) if live else .5; pop=1+(.10 if hot else .05)*max(0,(fr-.75)/.25)*(g<plan.PULL)
    sh=(3.5 if hot else 1.6)*(g>plan.FAST and live); ox=sh*math.sin(g*71); oy=sh*math.sin(g*83+1); cx,cy=540+ox,232+oy; S=2; L=np.zeros((300*S,620*S,3),np.float32); M=np.zeros((300*S,620*S),np.float32); T=lambda P:np.int32(((np.array(P,float)-[540,232])*pop+[310+ox,150+oy])*S*8)
    def rr(x0,y0,x1,y1,r): return [(x+r*math.cos(a+b*math.pi/16),y+r*math.sin(a+b*math.pi/16)) for x,y,a in((x1-r,y0+r,-math.pi/2),(x1-r,y1-r,0),(x0+r,y1-r,math.pi/2),(x0+r,y0+r,math.pi)) for b in range(9)]
    for bx,c,al in((rr(352,148,728,316,30),(38,22,30),.92),(rr(364,160,716,304,20),(20,10,14),.98)): cv2.fillPoly(L,[T(bx)],c,cv2.LINE_AA,3); cv2.fillPoly(M,[T(bx)],al,cv2.LINE_AA,3)
    on=live or int((g-plan.PULL)*2.2)%2==0; X=[392,472,566,646]; col=(52,60,255) if on else (30,26,92); G=np.zeros_like(L)
    for i,c in enumerate(txt):
        for k in 'abcdefg': P=seg(k,X[i],182,44,100,17)+JIT[i,k]; lit=k in SEG[c]; cv2.fillPoly(G if lit else L,[T(P)],col if lit else (30,20,40),cv2.LINE_AA,3)
    for y in(212,252): cv2.fillPoly(G,[T(rr(534,y-8,550,y+8,5))],col,cv2.LINE_AA,3)
    gl=cv2.GaussianBlur(G,(0,0),11*S)*(.85 if on else .2); mk=(G.max(2,keepdims=True)>12); L=np.where(mk,G,L)+gl*(M[...,None]>0)*.8; L=cv2.resize(np.clip(L,0,255),(620,300),interpolation=cv2.INTER_AREA); M=cv2.resize(M,(620,300),interpolation=cv2.INTER_AREA)[...,None]; y0,x0=232-150,540-310; r=im[y0:y0+300,x0:x0+620].astype(np.float32); im=im.copy(); im[y0:y0+300,x0:x0+620]=np.clip(r*(1-M)+L*M,0,255).astype(np.uint8); return im
if __name__=='__main__':
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p',sys.argv[2]],stdin=subprocess.PIPE); n=0; last=None
    for s,k,d in plan.ORDER:
        if s not in A: A[s]=frames(s); c=np.cumsum([0]+plan.DUR(s)); cuts[s]=c; print(s,A[s],'expected',round(c[-1]*FPS))
    for s,k,d in plan.ORDER:
        t,d=plan.ST[s,k]; a=round(cuts[s][k]*FPS); b=round(cuts[s][k+1]*FPS)
        it=shot(s,a,b)
        while n<round((t+d)*FPS): last=next(it,last); p.stdin.write(timer(last,n/FPS).tobytes()); n+=1
        for _x in it: pass
    for _ in range(6): p.stdin.write(last.tobytes()); n+=1
    p.stdin.close(); p.wait(); print('frames',n,n/FPS)
