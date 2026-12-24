"""Downloads CC0 scanned materials (ambientCG) at 1K, keeps colour/normal/roughness/displacement as compact JPGs in studio/tex/<name>/"""
import io,os,sys,zipfile,urllib.request
from PIL import Image
WANT=dict(rust=['Rust006','Rust004','Rust003'],paintmetal=['PaintedMetal006','PaintedMetal004','PaintedMetal002'],steel=['Metal046A','Metal038','Metal032'],scratch=['Metal009','Metal012'],concrete=['Concrete034','Concrete033','Concrete024'],concfloor=['Concrete042A','Concrete016','Concrete031'],asphalt=['Asphalt026C','Asphalt025C','Asphalt012'],soil=['Ground048','Ground037','Ground054'],sand=['Ground080','Ground055S','Ground033'],gravel=['Gravel022','Gravel023','Gravel021'],rock=['Rock035','Rock030'],plastic=['Plastic010','Plastic006'],leather=['Leather037','Leather026'],wood=['WoodFloor051','WoodFloor041'],grime=['Imperfections001','SurfaceImperfections003','SurfaceImperfections001'])
ok=0
for name,ids in WANT.items():
    d=f'studio/tex/{name}'
    if os.path.exists(d+'/color.jpg'): ok+=1; continue
    for i in ids:
        try:
            r=urllib.request.Request(f'https://ambientcg.com/get?file={i}_1K-JPG.zip',headers={'User-Agent':'whatif-studio build'}); z=zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(r,timeout=90).read())); os.makedirs(d,exist_ok=True)
            for n in z.namelist():
                for k,o in(('_Color','color'),('_NormalGL','normal'),('_Roughness','rough'),('_Displacement','disp'),('_Metalness','metal'),('_Opacity','opac'),('_var1','color')):
                    if n.endswith('.jpg') and k in n: Image.open(z.open(n)).convert('RGB' if o in('color','normal') else 'L').save(f'{d}/{o}.jpg',quality=86)
            open(d+'/SOURCE.txt','w').write(f'{i} from ambientCG.com, CC0 1.0\n'); print('OK',name,i,sorted(os.listdir(d)),flush=True); ok+=1; break
        except Exception as e: print('miss',name,i,repr(e)[:120],flush=True)
print('total',ok,'/',len(WANT))
