from ep import *;import subprocess,re
CC=dict(C=((255,255,255),(255,214,70)),K=((226,206,255),(255,214,70)),G=((255,206,160),(255,214,70)))
TXT=dict(n1="What's the worst way|to end a call|with your *boss?*",n2="Kevin's on the phone",k1="Yep!|I'll send it over",k2="*Love you,* bye!",k3="Oh, *f*ck*",n3="Silence",n4="Then his boss goes",g1="...*love you too?*",n5="Does Kevin say|it was an accident?",n6="*F*ck no!*",n7="He panics and|brings him *flowers!*",n8="The boss panics and|says yes to *dinner!*",n9="Eight months later|they're picking out|*countertops!*",n10="Now they're|at the altar",n11="and Kevin|*finally cracks*",k4="Gary...|I said it|*by accident!*",g2="Oh, *thank God!*",g3="*Me too!*",n12="They still|got married",n13="The deposit was|*non-refundable*",n14="So who's *cooked?*",n15="*Both of 'em!*",n16="Be honest|Have you ever|done this *sh*t?*")
def words(s):
    out=[];hi=False
    for w in s.split():
        st=w.startswith('*');en=w.endswith('*') and len(w)>1
        if st:hi=True;w=w[1:]
        if en:w=w[:-1]
        out.append((w.upper(),hi))
        if en:hi=False
    return out
CAP=[]
for l in D['lines']:
    ch=TXT[l['id']].split('|');st=[b for a,b in l['toks'] if a.startswith(' ')];nw=[len(c.split()) for c in ch];p=0;S0=[]
    for c,n in zip(ch,nw):
        S0.append(l['start']+(st[min(p,len(st)-1)] if len(st)>=sum(nw)-1 else (l['end']-l['start'])*p/sum(nw)));p+=n
    S0[0]=l['start']-.03
    for i,c in enumerate(ch):CAP.append((S0[i]-(.05 if i else 0),S0[i+1]-.05 if i+1<len(ch) else l['end']+.18,words(c),l['who']))
for i in range(len(CAP)-1):CAP[i]=(CAP[i][0],min(CAP[i][1],CAP[i+1][0]),*CAP[i][2:])
CAP.append((L['n16'][1]+.22,TOT,[('YES',False),('OR',False),('NO?',True)],'C'))
FN={}
def cap(im,t):
    for a,b,ws,who in CAP:
        if a<=t<b:
            z=1 if t-a>.09 else .86;big=112
            k=(a,z)
            if k not in FN:
                f=ImageFont.truetype(FONT,big);W=sum(f.getlength(w+' ') for w,_ in ws)-f.getlength(' ')
                if W>930:f=ImageFont.truetype(FONT,int(big*930/W));W=sum(f.getlength(w+' ') for w,_ in ws)-f.getlength(' ')
                lay=Image.new('RGBA',(1080,220),(0,0,0,0));d=ImageDraw.Draw(lay);x=540-W/2
                for w,h in ws:d.text((x,110),w,font=f,fill=CC[who][1 if h else 0],anchor='lm',stroke_width=12,stroke_fill=(30,24,26));x+=f.getlength(w+' ')
                if z<1:q=lay.resize((int(1080*z),int(220*z)),3);lay=Image.new('RGBA',(1080,220),(0,0,0,0));lay.paste(q,((1080-q.width)//2,(220-q.height)//2))
                FN[k]=np.array(lay).astype('float32')
            c=FN[k];y=1330;al=c[...,3:]/255;im=im.copy();im[y:y+220]=(im[y:y+220]*(1-al)+c[...,:3]*al).astype('uint8');return im
    return im
if __name__=='__main__':
    if sys.argv[1]=='caps':
        for c in CAP:print(f'{c[0]:.2f}-{c[1]:.2f}',c[3],' '.join(w for w,_ in c[2]))
        ts=[.6,6.2,8,12.4,15.5,17.2,19.5,22.1,28.2,31,36.4,38.8,40.3,44.2];fr=[cv2.resize(cap(frame(int(t*12),1),t),(306,544),interpolation=cv2.INTER_AREA) for t in ts];Image.fromarray(np.vstack([np.hstack(fr[:7]),np.hstack(fr[7:])])).save('caps.jpg',quality=88);sys.exit()
    a,b=int(sys.argv[1]),min(N,int(sys.argv[2]));o=f'seg_{a:04d}.mp4'
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-','-c:v','libx264','-crf','17','-preset','veryfast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','tmp_'+o],stdin=subprocess.PIPE)
    for i in range(a,b):
        im=frame(i)
        for s in(0,1):p.stdin.write(cap(im,i/12+s/24+1e-4).tobytes())
        if i%40==0:print(i,flush=True)
    p.stdin.close();assert p.wait()==0;os=__import__('os');os.rename('tmp_'+o,o);print('done',o)