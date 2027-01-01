"""band_pack.py vsco_dir : makes kit/music/band/ once. real recordings from VSCO 2 CE (Versilian Studios, CC0 public domain, github.com/sgossner/VSCO-2-CE)"""
import sys,glob,re,os,numpy as np,soundfile as sf
V=sys.argv[1];O=os.path.dirname(os.path.abspath(__file__))+'/band/'
def save(name,f,d,pre=.004,th=.06):
    y,sr=sf.read(f);y=y.mean(1) if y.ndim>1 else y;p=abs(y).max();i=max(0,np.nonzero(abs(y)>th*p)[0][0]-int(pre*sr));y=y[i:i+int(d*sr)].copy();n=int(min(.06,d*.3)*sr);y[-n:]*=np.linspace(1,0,n);sf.write(O+name+'.flac',y/p*.95,sr,subtype='PCM_16');return y/p,sr
def hz(y,sr,lo,hi):
    s=y[int(.08*sr):int(.08*sr)+8192];s=s*np.hanning(len(s));a=np.fft.irfft(abs(np.fft.rfft(s,32768))**2);i,j=int(sr/hi),int(sr/lo);k=i+a[i:j].argmax();b=(a[k-1]-a[k+1])/(2*(a[k-1]-2*a[k]+a[k+1]));return sr/(k+b)
NM={n:i for i,n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
def pitched(tag,pat,d,off):
    for f in sorted(glob.glob(V+pat)):
        m=re.search(r'_([A-G]#?)(\d)_',os.path.basename(f));n=NM[m[1]]+12*(int(m[2])+1)+off;y,sr=sf.read(f);y=y.mean(1) if y.ndim>1 else y;i=np.nonzero(abs(y)>.1*abs(y).max())[0][0];c=440*2**((n-69)/12);h=hz(y[i:],sr,c*.8,c*1.25);cents=1200*np.log2(h/c);rr=re.search(r'rr?(\d)',os.path.basename(f));rr=rr[1] if rr else '1'
        if abs(cents)>70:print('skip',os.path.basename(f),n,round(h),round(cents));continue
        save(f'{tag}_{n}_{rr}_{round(cents)}',f,d)
pitched('tps','/Brass/Trumpet/stac/*_v3_*.wav',.7,12);pitched('tpl','/Brass/Trumpet/sus/*_v3_*.wav',2.2,12)
pitched('tbs','/Brass/Tenor Trombone/stac/*_v4_*.wav',.6,12);pitched('tbl','/Brass/Tenor Trombone/sus/*_v3_*.wav',2.2,12)
pitched('tus','/Brass/Tuba/stac/*_v2_rr[12]*.wav',.7,12);pitched('hns','/Brass/F Horn/stac/*_v3_*.wav',.6,12)
for f in sorted(glob.glob(V+'/Brass/OldTrombone/Fall/*.wav')):
    y,sr=sf.read(f);y=y.mean(1) if y.ndim>1 else y;i=np.nonzero(abs(y)>.3*abs(y).max())[0][0];h=hz(y[i:]*1.,sr,90,370);n=round(69+12*np.log2(h/440));save(f'fal_{n}_{os.path.basename(f)[-5]}_0',f,.95)
P=V+'/VSCO 1 Percussion/'
for i,f in enumerate(['bdrum3_fff_1','bdrum_fff_1','bdrum_fff_2','bdrum_muted_fff_1','bdrum_muted_fff_2']):save(f'bd{i}',P+f'drums/bass/{f}.wav',.9 if i<3 else .5,.002,.1)
for i,f in enumerate(['snare3_fff_1','snare3_f_1','snare3_f_2','snare3_mp_1','snare3_p_1','snare3_p_2','snare3_p_3','snare3_p_4','snare3_rimshot_f_1','snare3_rimshot_ff_1','snare3_click_1']):save(f'sn{i}',P+f'drums/snare/drum3_marching/{f}.wav',.35,.002,.1)
for i,f in enumerate(sorted(glob.glob(P+'drums/tenor/*/*_fff_*.wav'))):save(f'tn{i}',f,.5,.002,.1)
for i,f in enumerate(['crash_hit_fff_loose','crash_hit_fff_loose_2','crash_hit_ff_loose','crash_hit_ff_verytight']):save(f'cy{i}',P+f'varMetal/Cymbals/clash/{f}.wav',2.4 if i<3 else .6,.004,.1)
