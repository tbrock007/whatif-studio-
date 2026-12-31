import sys
from PIL import Image
T=sys.argv[2:];n=9;S=Image.new('RGB',(n*226,-(-len(T)//n)*404))
for i,t in enumerate(T):S.paste(Image.open(f'f_{t}.jpg').resize((224,398)),(i%n*226,i//n*404))
S.save(sys.argv[1])
