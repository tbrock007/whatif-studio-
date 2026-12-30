import json,subprocess,numpy as np,cv2,sys
from PIL import Image,ImageDraw,ImageFont
MF=json.load(open('frames.json'));W,H,K,NF=1080,1920,1.08,len(MF)
c=open('cut4.py').read();g={'np':np,'cv2':cv2,'W':W,'H':H,'f30':0,'Image':Image,'ImageDraw':ImageDraw,'ImageFont':ImageFont};exec(c[c.index("OS='/usr"):c.index("sm=fn(MS")],g);fn,draw,eo,cl,AN,OS=(g[k] for k in('fn','draw','eo','cl','AN','OS'))
WH,GR,BL,YE,CY,RD=(255,255,255),(57,255,136),(140,200,255),(255,214,64),(150,235,255),(255,92,80)
def spr(parts,z,st=9):                                    # outlined caption, each word can have its own color
    f=fn(AN,z);tot=f.getlength(' '.join(p for p,_ in parts));
    while tot>940:z-=4;f=fn(AN,z);tot=f.getlength(' '.join(p for p,_ in parts))
    im=Image.new('RGBA',(int(tot)+140,int(z*1.7)+60),(0,0,0,0));d=ImageDraw.Draw(im);x=70
    for p,col in parts:d.text((x,im.height/2),p,font=f,fill=col+(255,),anchor='lm',stroke_width=st,stroke_fill=(0,0,0,255));x+=f.getlength(p+' ')
    a=np.asarray(im).astype(np.float32);return a
def paste(fr,s,cx,cy,al=1,sc=1,rot=0):
    h,w=s.shape[:2];M=cv2.getRotationMatrix2D((w/2,h/2),rot,sc);M[0,2]+=cx-w/2;M[1,2]+=cy-h/2
    x0,x1=int(max(0,cx-w*sc/2-30)),int(min(W,cx+w*sc/2+30));y0,y1=int(max(0,cy-h*sc/2-40)),int(min(H,cy+h*sc/2+40));M[0,2]-=x0;M[1,2]-=y0
    if x1<=x0 or y1<=y0:return
    q=cv2.warpAffine(s,M,(x1-x0,y1-y0));a=q[...,3:]/255*al;reg=fr[y0:y1,x0:x1].astype(np.float32);fr[y0:y1,x0:x1]=np.clip(reg*(1-a)+q[...,:3]*a,0,255).astype(np.uint8)
B='BIGTIMEBOT'
CAP=[  # scene start, end, colour, chunks
(.1,3.45,WH,["IN THIS TOWN","EVERYONE IS SCARED","OF BIGTIMEBOT"],[1.49,1.15,1.03]),(3.75,4.75,RD,["EXCEPT ME."],[1]),(4.9,6.4,WH,["THE MAILMAN QUIT."],[1]),
(6.45,9.24,BL,["FUCK THIS, MAN","I'M OUT!","MAIL YOUR","OWN SHIT!"],[.75,.55,.7,.75]),(9.4,11.25,WH,["THE COPS WON'T","EVEN ANSWER THE CALL"],[.8,1.05]),
(11.4,13.45,CY,["UH...","YEAH, DISPATCH?"],[.65,1.35]),(13.6,14.25,CY,["I CAN'T."],[1]),(14.35,15.6,CY,["I GOT A DENTIST","APPOINTMENT"],[.7,.55]),
(15.8,18.6,WH,["MY NEIGHBOR GARY","TOOK A NAP","ON A BENCH ONCE"],[1.53,.75,.9]),(19.5,20.3,WH,["ONCE."],[1]),(20.6,23.3,YE,["I CLOSED MY EYES","FOR ONE SECOND, MAN"],[1.1,1.5]),(23.6,24.7,YE,["ONE SECOND."],[1]),
(24.95,27.1,WH,["WHILE THEY HIDE","I TRAIN."],[1.35,.86]),(27.4,29.45,WH,["HUSS"]*6,[1]*6),(29.6,31.7,RD,["HUSS!"]*6,[1]*6),
(31.9,35.05,WH,["THEY SAY HE","DRIVES AROUND","TALKING TO SOMEONE","NAMED CHAT"],[.6,.7,.9,.9]),(35.8,37.7,WH,["THERE'S NOBODY","IN THE FUCKING TRUCK"],[.75,1.1]),
(38,38.9,WH,["THEN ONE DAY"],[1]),(39.1,40,WH,["HE PULLED UP"],[1]),(40.3,41.7,WH,["THERE WAS A DEER","IN THE BACK"],[.75,.6]),(41.95,43.05,WH,["NOBODY ASKED."],[1]),(43.2,44.4,WH,["EVERYBODY RAN"],[1]),
(44.6,48.42,WH,["I LOOKED HIM","DEAD IN THE EYES","AND SAID","YOU DON'T SCARE ME","BITCH."],[.6,1.0,.56,1.1,.45]),
(53.8,57.2,WH,["IN THIS TOWN","EVERYONE IS SCARED","OF BIGTIMEBOT"],[1.35,1.1,1]),(57.7,59,RD,["ESPECIALLY ME."],[1]),(59.2,60.3,YE,["YOU FELL ASLEEP"],[1]),(60.4,61.2,YE,["DIDN'T YOU."],[1]),(61.5,64.5,WH,["HUSS"]*3,[1]*3)]
CS=[]
CAP=[x for x in CAP if x[2] not in(WH,RD)]
for a_,b_,red,w in json.load(open('map.json'))['caps']:
    big=w.startswith('HUSS') or w in('BITCH!','ONCE.','CHAT?');CS.append((spr([(p,GR if p==B else(RD if red else WH)) for p in w.split(' ')],150 if big else 104),a_,b_,big))
for a,b,col,ws,wt in CAP:
    if col in(WH,RD) and a not in(.1,53.8,15.8,44.6,24.95):wt=[len(w)+1 for w in ws]
    q=np.cumsum([0]+wt)/sum(wt)
    for i,w in enumerate(ws):
        big=w.startswith('HUSS') or w in('BITCH.','ONCE.');parts=[(p,GR if p==B else col) for p in w.split(' ')];CS.append((spr(parts,150 if big else 104),a+(b-a)*q[i],a+(b-a)*q[i+1],big))
CH1,CH2=spr([("CHAT...",GR)],190,11),spr([("SHOULD I?",GR)],190,11)
NMS=[('gator_dad','#ff5fa2'),('xX_garyfan_Xx','#ffd640'),('deer_in_the_back','#8cc8ff'),('mod_kevin','#39ff88'),('leonida_lou','#b7a3f0'),('napless_gary','#ff8f6b'),('tacoguy77','#7fd9d0')];TX=['DO IT','DO IT','do it','DO ITTTT','YES','DO IT DO IT','do it bro']
ff,fb=fn(OS,40,[700,100]),fn(OS,40,[800,100]);MSG=[]
for i in range(26):
    n,co=NMS[i*3%7];tx=TX[i*5%7];im=Image.new('RGBA',(900,62),(0,0,0,0));d=ImageDraw.Draw(im);w1=fb.getlength(n+': ');w=w1+fb.getlength(tx)+44;d.rounded_rectangle((0,2,w,60),18,fill=(12,14,20,205));d.text((20,30),n+': ',font=ff,fill=co,anchor='lm');d.text((20+w1,30),tx,font=fb,fill='white',anchor='lm');MSG.append((np.asarray(im).astype(np.float32),51.0+1.7*(i/26)**.7))
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);R1=np.sqrt(((xx-W/2)/900)**2+((yy-H*1.02)/1500)**2);OR=np.array([255,120,20],np.float32);SPK=np.exp(-(((xx-W/2)**2+(yy-H*.55)**2)/90**2))[...,None]
open('seg6/list.txt','w').write(''.join(f"file 's{j:02}.mp4'\n" for j in range(16)))
rd=subprocess.Popen(['ffmpeg','-v','error','-f','concat','-i','seg6/list.txt','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
wr=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i','m10.wav','-c:v','libx264','-crf','18','-preset','veryfast','-maxrate','14M','-bufsize','20M','-pix_fmt','yuv420p','-c:a','aac','-b:a','224k','-shortest','-movflags','+faststart','town_new.mp4'],stdin=subprocess.PIPE)
for i in range(NF):
    b=rd.stdout.read(W*H*3)
    if len(b)<W*H*3:print('short at',i);break
    fr=np.frombuffer(b,np.uint8).reshape(H,W,3).copy();t=MF[i]*K+1e-4
    if 19.1<t<19.62:
        k=cl((t-19.1)/.05)*(1-cl((t-19.2)/.4));fr=np.clip(fr*(1-k)+np.array([255,196,110])*k,0,255).astype(np.uint8)
    if 48.45<t<52.66:
        for s,a,sg in((CH1,49.75,0),(CH2,50.4,1)):
            if t>=a:q=eo((t-a)/.18);paste(fr,s,W/2,300+sg*190,q,1.25-.25*q)
        k=sum(1 for _,a in MSG if a<=t)
        for r in range(min(k,7)):paste(fr,MSG[k-1-r][0],60+450,1735-r*68-(0),1 if r<6 else .4)
    if 52.66<=t<53.62:
        f=np.zeros((H,W,3),np.float32)
        for a in(52.78,52.95):
            if a<=t<a+.09:f+=SPK*np.array([255,210,140])
        if t>53.18:k=cl((t-53.18)/.3);f+=(np.clip(1.25*k-R1+.12*np.sin(xx/90+t*30)*np.sin(yy/140-t*22),0,1)*1.6)[...,None]*OR+max(0,k-.6)*np.array([90,90,40])
        fr=np.clip(f,0,255).astype(np.uint8)
    for s,a,e,big in CS:
        if a-.02<=t<e:
            q=eo((t-a+.03)/.12);sh=np.sin(t*70)*(5 if big else 0);paste(fr,s,W/2+sh,1430,q,(.72+.28*q)*(1+.03*(t-a)),np.sin(a*7)*(4 if big else 0))
    wr.stdin.write(fr.tobytes())
wr.stdin.close();wr.wait()
