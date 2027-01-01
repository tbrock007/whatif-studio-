import json,subprocess,glob,re,sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
P=json.load(open('p4.json'));C=P['C'];DROP,PAY,T,FL,b0=P['D2'],P['PAY'],P['T'],P['D1'],P['b'];B=2*b0;W,H=1080,1920;f30=lambda t:round(t*30);NT=f30(T)
G=lambda i:(glob.glob(f'clips/{i}.mp4')+glob.glob(f'clips/*-{i}-full*'))[0]
soft=eval('('+re.search(r'G=\((.*?)\)\nenc',open('final.py').read(),re.S).group(1)+')')
rich=("scale=-2:1920:flags=lanczos,crop=1080:1920:(iw-1080)*{x}:0,eq=contrast=1.12:saturation=1.18:gamma=1.03,colorbalance=rs=.02:bs=-.01:rh=.05:bh=-.05,vignette=PI/6,noise=alls=3:allf=t,format=yuv420p,setsar=1")
enc=['-c:v','libx264','-crf','15','-preset','veryfast','-r','30','-pix_fmt','yuv420p','-an'];run=lambda c:subprocess.run(c,check=True)
K0=C['k0'][1]-.06
qb=lambda k:FL+k*b0
S=[(4423,.3,.5,FL,rich,1.3),(18312,2,.35,qb(8),soft,1.3),(4305,.6,.16,qb(12),soft,1),(1704,2,.85,qb(20),rich,1.6),('black',0,0,K0,'',1),
(4113,1.5,.38,DROP,rich,1.6),(4200,5,.42,DROP+2*B,rich,1.9),(51506,2.6,.5,DROP+4*B,rich,1.6),(4038,1.0,.72,DROP+6*B,rich,1.5),(44370,1,.5,DROP+8*B,rich,1.6)]
st=[f30(s[3]) for s in S]+[f30(PAY)];L=[]
run(['ffmpeg','-y','-v','error','-i','bait3.mp4','-frames:v',str(f30(FL)),'-vf','setsar=1']+enc+['w0.mp4']);L=['w0.mp4']
for i,(id_,ss,x,at,gr,sp) in enumerate(S):
    n=st[i+1]-st[i];o=f'w{i+1}.mp4'
    if id_=='black':run(['ffmpeg','-y','-v','error','-f','lavfi','-i','color=black:s=1080x1920:r=30','-frames:v',str(n)]+enc+[o])
    else:
        pre='crop=iw*0.62:ih*0.62:iw*0.12:ih*0.30,' if id_==4305 else ''
        run(['ffmpeg','-y','-v','error','-ss',str(ss),'-i',G(id_),'-frames:v',str(n),'-vf',f'setpts=PTS/{sp},fps=30,'+pre+gr.format(x=x)]+enc+[o])
    c=int(subprocess.run(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',o],capture_output=True,text=True).stdout.strip().strip(','));assert c==n,(o,c,n);L.append(o)
run(['ffmpeg','-y','-v','error','-ss',str(FL),'-i','bait3.mp4','-frames:v',str(NT-f30(PAY)),'-vf','setsar=1']+enc+['w99.mp4']);L.append('w99.mp4')
open('l3.txt','w').write(''.join(f"file '{x}'\n" for x in L));run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i','l3.txt','-c','copy','body4.mp4'])
# ---------- type ----------
OS='/usr/share/fonts/truetype/google-fonts/ofl/opensans/OpenSans[wdth,wght].ttf';MS='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf';AN='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
def fn(p,s,ax=None):
    f=ImageFont.truetype(p,s)
    if ax:f.set_variation_by_axes(ax)
    return f
def spr(txt,f,col=(255,255,255),glow=0,pad=70,shadow=.55):
    x0,y0,x1,y1=f.getbbox(txt);w,h=x1-x0+2*pad,y1-y0+2*pad;m=Image.new('L',(w,h));ImageDraw.Draw(m).text((pad-x0,pad-y0),txt,font=f,fill=255);a=np.asarray(m)
    sh=cv2.GaussianBlur(a,(0,0),16);return a,sh,col,glow,shadow
def draw(fr,s,cx,cy,op=1,sc=1,bx=0,by=0,rot=0):
    a,sh,col,glow,shadow=s
    if op<=.01:return
    h,w=a.shape;nw,nh=max(2,int(w*sc)),max(2,int(h*sc))
    if sc!=1:a=cv2.resize(a,(nw,nh),interpolation=cv2.INTER_AREA if sc<1 else cv2.INTER_LINEAR);sh=cv2.resize(sh,(nw,nh))
    if bx>.6 or by>.6:a=cv2.GaussianBlur(a,(0,0),sigmaX=max(bx,.3),sigmaY=max(by,.3))
    x,y=int(cx-nw/2),int(cy-nh/2);X0,Y0,X1,Y1=max(0,x),max(0,y),min(W,x+nw),min(H,y+nh)
    if X1<=X0 or Y1<=Y0:return
    A=a[Y0-y:Y1-y,X0-x:X1-x].astype(np.float32)/255*op;SH=sh[Y0-y:Y1-y,X0-x:X1-x].astype(np.float32)/255*op*shadow
    r=fr[Y0:Y1,X0:X1].astype(np.float32);r*=(1-SH)[...,None]
    if glow:r+=sh[Y0-y:Y1-y,X0-x:X1-x].astype(np.float32)[...,None]*op*glow*np.array(col,np.float32)/255
    r=r*(1-A)[...,None]+A[...,None]*np.array(col,np.float32);fr[Y0:Y1,X0:X1]=np.clip(r,0,255).astype(np.uint8)
eo=lambda x:1-(1-min(1,max(0,x)))**3;cl=lambda x:min(1,max(0,x))
sm=fn(MS,64,[600]);bg=lambda s:fn('serif-italic.ttf',s);CR=(255,236,205)
Q=[('g0',[("you've",0),("done that.",210)]),('g1',[("the",0),("gym.",270)]),('g2',[("the",0),("business.",250)]),('g3',[("that thing",230),("you don't talk about",0),("anymore.",0)]),
('g4',[("you didn't",0),("fail.",300)]),('g5',[("you got",0),("tired",300),("of looking at it.",0)]),('g6',[("it was still",0),("loading.",260)]),('g7',[("so",0),("don't touch it.",190)])]
ph=[]
for i,(k,rows) in enumerate(Q):
    a,b=C[k][1],C[k][2];e=C[Q[i+1][0]][1]-.12 if i+1<len(Q) else K0
    hs=[92 if not z else int(z*1.1) for _,z in rows];tot=sum(hs);y=(300 if k in('g3','g4') else 930)-tot/2;n=sum(len(r[0]) for r in rows);t=a;R=[]
    for (tx,z),h in zip(rows,hs):
        ws=tx.split();fo=bg(z) if z else sm;sp=fo.getlength(' ')*(1.0 if z else 1.05);ww=[fo.getlength(w) for w in ws];x=W/2-(sum(ww)+sp*(len(ws)-1))/2
        for w,l in zip(ws,ww):
            # common baseline: draw every word on its row's full line box
            x0,y0,x1,y1=fo.getbbox(w);R.append((spr(w,fo,CR if z else (255,255,255),.35 if z else 0),x+(x0+x1)/2,y+h*.80-fo.getmetrics()[0]+(y0+y1)/2,t,bool(z)));x+=l+sp;t+=(b-a)*len(w)/n
        y+=h
    ph.append((a,e,R))
fz=lambda t,w:next(fn(AN,s) for s in range(620,60,-6) if fn(AN,s).getlength(t)<=w)
LET,FIN=spr("LET IT",fz("LET IT",900),pad=120),spr("FINISH",fz("FINISH",960),pad=120)
BIG=[("GO TO WORK",0,2,'z'),("GO HOME",2,4,'l'),("DO IT",4,5,'z'),("AGAIN",5,6,'z'),("TOMORROW",6,8,'t')]
BS=[(spr(t,fz(t,880),pad=130,shadow=.45),a,b,m) for t,a,b,m in BIG]
TM=[(c,fn(AN,250)) for c in "TOMORROW"];TS=[spr(c,f,pad=60,shadow=.45) for c,f in TM];TW=[f.getlength(c) for c,f in TM]
AOD=[(spr(w,bg(230),CR,.45),w) for w in("and","one","day...")]
bf=fn(OS,64,[700,100]);BX=[]
for s,a,b in P['cb']:
    w=int(bf.getlength(s))+44;im=Image.new('RGB',(w,96),(0,0,0));ImageDraw.Draw(im).text((22,46),s,font=bf,fill='white',anchor='lm');BX.append((np.asarray(im),a,b))
DONE=spr("done.",bg(260),CR,.5)
rd=subprocess.Popen(['ffmpeg','-v','error','-i','body4.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
wr=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','19','-preset','veryfast','-maxrate','18M','-bufsize','26M','-pix_fmt','yuv420p','vis4.mp4'],stdin=subprocess.PIPE)
rng=np.random.default_rng(1);cuts=[DROP+k*B for k in(0,2,4,5,6,8)];hits=[FL,DROP];pre=[qb(k) for k in(0,2,4,8,10,12,14,17,20,22,24,26,28,30)]
N99=spr('99%',fz('99%',900),pad=120,shadow=.45)
for i in range(NT):
    buf=rd.stdout.read(W*H*3)
    if len(buf)<W*H*3:print('short',i);break
    fr=np.frombuffer(buf,np.uint8).reshape(H,W,3).copy();t=i/30+1e-6
    if FL<=t<K0:                          # first drop: hard punch, then a hit on every phrase and snare
        c=max(x for x in pre if x<=t+.001);u=t-c;h=c==FL;z=1.02+.02*u+(.20 if h else .06)*np.exp(-u*9);sh=(20 if h else 5)*np.exp(-u*7)
        M=np.float32([[z,0,W/2*(1-z)+rng.normal()*sh],[0,z,H/2*(1-z)+rng.normal()*sh]]);fr=cv2.warpAffine(fr,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        fl=(.95 if h else .30 if c in(qb(8),qb(12),qb(20)) else 0)*np.exp(-u*(9 if h else 14))
        if fl>.02:fr=cv2.addWeighted(fr,1-fl,np.full_like(fr,255),fl,0)
        if t<qb(3.7):u=t-FL;k=eo((u+.02)/.16);e=cl((t-qb(3.35))/(.35*b0));draw(fr,N99,W/2,H*.5,1-e,1.9-.9*k+.06*u+e*.8,(1-k)*34+e*30,(1-k)*34+e*30)
    if DROP<=t<PAY:                       # camera punch on every beat cut, flash on the drop
        c=max(x for x in cuts if x<=t+.001);u=t-c;z=1.02+.03*(t-c)/B+(.16 if c==DROP else .07)*np.exp(-u*9);sh=(16 if c==DROP else 6)*np.exp(-u*7)
        M=np.float32([[z,0,W/2*(1-z)+rng.normal()*sh],[0,z,H/2*(1-z)+rng.normal()*sh]]);fr=cv2.warpAffine(fr,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        fl=(.95 if c==DROP else .28)*np.exp(-u*(8 if c==DROP else 14))
        if fl>.02:fr=cv2.addWeighted(fr,1-fl,np.full_like(fr,255),fl,0)
    for im,a,b in BX:
        if a<=t<b:
            h,w=im.shape[:2];x=(W-w)//2;y=1452;fr[y:y+h,x:x+w]=cv2.addWeighted(fr[y:y+h,x:x+w],.2,im,.8,0)|im//1*(im>120)
    for a,e,R in ph:
        if a-.1<=t<e:
            o=cl((e-t)/.12)
            for s,x,y,ta,z in R:
                q=(t-ta+.06)/(.42 if z else .3);k=eo(q)
                if q>0:draw(fr,s,x,y+(1-k)*(46 if z else 24)-(1-o)*20,k*o,(1.12-.12*k if z else 1)*(1+.012*(t-a)),(1-k)*18,(1-k)*18)
    if K0<=t<DROP:
        a1,a2=C['k0'][1],C['k1'][1]
        if t<a2:
            u=t-a1
            if u>-.03:k=eo((u+.03)/.16);draw(fr,LET,W/2,H/2,cl(k*1.5),2.3-1.3*k-.05*u,(1-k)*40,(1-k)*40)
        else:
            u=t-a2;k=eo((u+.03)/.16);v=cl((t-(DROP-.28))/.28);draw(fr,FIN,W/2,H/2,cl(k*1.5)*(1-cl((v-.75)/.25)),2.6-1.6*k+.06*u+v**3*2.2,(1-k)*46+v**2*40,(1-k)*46+v**2*40)
    for s,a,b,m in BS:
        ta,tb=DROP+a*B,DROP+b*B
        if m!='t' and ta<=t<tb:
            u=t-ta;k=eo(u/.26);o=cl((tb-t)/.1)
            if m in'rl':
                d=1 if m=='r' else -1;ex=cl((t-(tb-.16))/.16);x=W/2+d*((1-k)*1300-34*u-ex**2*1200);draw(fr,s,x,H*.5,1,1,(1-k)*70+ex*60,0)
            else:draw(fr,s,W/2,H*.5,1,1.9-.9*k+.05*u,(1-k)*34,(1-k)*34)
        if m=='t' and ta<=t<tb:
            u=t-ta;tr=16*eo(u/1.4);tot=sum(TW)+tr*7;sc=min(1,1010/tot) if tot>1010 else 1;f0=900/(sum(TW)+16*7);x=W/2-tot*f0/2
            for j,(s2,w) in enumerate(zip(TS,TW)):
                k=eo((u-j*.045)/.3);draw(fr,s2,x+w*f0/2,H*.5+(1-k)*120*(1 if j%2 else -1),k*cl((tb-t)/.1),f0,0,(1-k)*30);x+=(w+tr)*f0
    ta=DROP+8*B
    if ta<=t<PAY:
        for j,(s,w) in enumerate(AOD):
            u=t-ta-.12-j*b0;k=eo(u/.4);o=cl((PAY-t)/.12)
            if u>0:draw(fr,s,W/2,H*.5+(j-1)*215+(1-k)*30,k*o,1+.015*u,(1-k)*22,(1-k)*22)
    if t>PAY+.3:
        u=t-PAY-.3;k=eo(u/.4);draw(fr,DONE,W/2,1640,k,1.25-.25*k,(1-k)*20,(1-k)*20)
    wr.stdin.write(fr.tobytes())
wr.stdin.close();wr.wait()
for a,o in(('m_anthem.wav','stuck-at-99-synth.mp4'),('m_phonk.wav','stuck-at-99-phonk.mp4'),('m_rock.wav','stuck-at-99-rock.mp4'),('m_none.wav','stuck-at-99-add-your-song.mp4')):run(['ffmpeg','-y','-v','error','-i','vis4.mp4','-i',a,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',o])
