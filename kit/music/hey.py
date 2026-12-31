import sherpa_onnx as s,numpy as np,soundfile as sf,glob
d='/tmp/ear/vits-piper-en_US-libritts_r-medium/';c=s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(vits=s.OfflineTtsVitsModelConfig(model=glob.glob(d+'*.onnx')[0],tokens=d+'tokens.txt',data_dir=d+'espeak-ng-data',noise_scale=.8,noise_scale_w=.6),num_threads=2));t=s.OfflineTts(c);print(t.num_speakers);R=[]
for sid in range(0,t.num_speakers,9):
    a=t.generate('Hey!',sid=sid,speed=1.15);y=np.array(a.samples);e=np.nonzero(abs(y)>.05*abs(y).max())[0];y=y[max(0,e[0]-100):e[-1]];
    x=y[len(y)//4:len(y)//4+int(.12*a.sample_rate)];ac=np.correlate(x,x,'full')[len(x)-1:];lo=int(a.sample_rate/320);hi=int(a.sample_rate/70);f=a.sample_rate/(lo+ac[lo:hi].argmax());R.append((f,sid,len(y)/a.sample_rate,y/abs(y).max()))
R=[r for r in R if 80<r[0]<165 and .18<r[2]<.6];print(len(R),[(round(r[0]),r[1],round(r[2],2)) for r in R][:40]);np.save('/tmp/song/heys.npy',np.array([np.pad(r[3],(0,16000))[:16000] for r in R]));print(a.sample_rate)
