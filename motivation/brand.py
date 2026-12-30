import numpy as np,cv2,subprocess,glob
from PIL import Image,ImageDraw,ImageFont,ImageFilter
c=open('cut4.py').read();g={'np':np,'cv2':cv2,'W':1080,'H':1920,'f30':0,'Image':Image,'ImageDraw':ImageDraw,'ImageFont':ImageFont};exec(c[c.index("OS='/usr"):c.index("sm=fn(MS")],g);fn,AN=g['fn'],g['AN']
def shot(i,ss,w,h,x=.5,y=.5,eq='contrast=1.12:saturation=1.3:gamma=1.05'):
    f=glob.glob(f'clips/*-{i}-full*')[0];subprocess.run(['ffmpeg','-y','-v','error','-ss',str(ss),'-i',f,'-frames:v','1','-vf',f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}:(iw-{w})*{x}:(ih-{h})*{y},eq={eq}",'q.png'],check=True);return Image.open('q.png').convert('RGB')
def grad(w,h,a,b):t=np.linspace(0,1,h)[:,None,None];return Image.fromarray(np.broadcast_to(np.array(a)*(1-t)+np.array(b)*t,(h,w,3)).astype(np.uint8))
def over(bg,fg):bg=bg.convert('RGBA');bg.alpha_composite(fg);return bg.convert('RGB')
S=1600
over(grad(S,S,(120,70,220),(255,95,150)),Image.open('brand/r_dave.png').convert('RGBA')).resize((1080,1080),Image.LANCZOS).save('brand/pfp-dave.png')
over(shot(3133,1,S,S,.5,.42),Image.open('brand/r_her.png').convert('RGBA')).resize((1080,1080),Image.LANCZOS).save('brand/pfp-woke-up.png')
# her eye with the road in it
Z=2160;im=Image.new('RGB',(Z,Z),(233,170,122));d=ImageDraw.Draw(im);cx,cy=Z//2,int(Z*.54);d.ellipse((cx-760,cy-820,cx+760,cy+820),fill=(255,255,255))
r=560;rd=shot(4200,5,2*r,2*r,.5,.6);m=Image.new('L',(2*r,2*r),0);ImageDraw.Draw(m).ellipse((0,0,2*r-1,2*r-1),fill=255);d.ellipse((cx-r-34,cy-r-34,cx+r+34,cy+r+34),fill=(28,28,34));im.paste(rd,(cx-r,cy-r),m)
d.line((cx-640,150,cx+640,60),fill=(138,59,28),width=150);im.resize((1080,1080),Image.LANCZOS).save('brand/pfp-eye.png')
sc=Image.open('brand/r_banner.png').convert('RGBA')
def banner(l1,l2,out):
    bg=shot(4444,1.2,2560,1440,.5,.38,'contrast=1.12:saturation=2.1:gamma=1.12:gamma_r=1.12:gamma_b=.94');im=over(bg,sc);fz=next(z for z in range(320,40,-2) if fn(AN,z).getlength(l1)<=690);f=fn(AN,fz);cy=715
    sh=Image.new('L',im.size,0);ds=ImageDraw.Draw(sh);ds.text((1318,cy),l1,font=f,fill=190,anchor='mm');sh=sh.filter(ImageFilter.GaussianBlur(16));im.paste((40,14,20),(0,8),sh);dr=ImageDraw.Draw(im);dr.text((1318,cy),l1,font=f,fill='white',anchor='mm')
    im.save(out,quality=94)
    im.crop((507,508,2053,931)).save(out.replace('.png','_safe.png'))
banner('LEAVE SPAWN','','brand/banner-leave-spawn.png');banner('GET UP DAVE','','brand/banner-get-up-dave.png')
W=1560;pv=Image.new('RGB',(W,1500),(24,24,28))
for i,n in enumerate(('pfp-dave','pfp-woke-up','pfp-eye')):
    q=Image.open(f'brand/{n}.png');mk=Image.new('L',(480,480),0);ImageDraw.Draw(mk).ellipse((0,0,479,479),fill=255);pv.paste(q.resize((480,480)),(i*520+20,10),mk);k=Image.new('L',(80,80),0);ImageDraw.Draw(k).ellipse((0,0,79,79),fill=255);pv.paste(q.resize((80,80),Image.LANCZOS),(i*520+20,470),k)
pv.paste(Image.open('brand/banner-leave-spawn_safe.png').resize((1546,423)),(7,570));pv.paste(Image.open('brand/banner-get-up-dave.png').resize((880,495)),(7,1000));pv.save('brand/preview.jpg',quality=88)
