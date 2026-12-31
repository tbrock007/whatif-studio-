import subprocess,sys
from PIL import Image
v,o,*T=sys.argv[1:];n=9;S=Image.new('RGB',(n*226,-(-len(T)//n)*402))
for i,t in enumerate(T):
    subprocess.run(['ffmpeg','-y','-v','error','-ss',t,'-i',v,'-frames:v','1','-vf','scale=224:398','q.png']);S.paste(Image.open('q.png'),(i%n*226,i//n*402))
S.save(o)
