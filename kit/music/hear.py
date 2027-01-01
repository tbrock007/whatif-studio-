"""hear.py file... : what the free sound tagger hears every 4 s, and the electronic score. it cannot judge taste"""
import sherpa_onnx as s,numpy as np,glob,subprocess,sys
c=glob.glob('/tmp/ear/sherpa-onnx-ced*/')[0];g=s.AudioTagging(s.AudioTaggingConfig(model=s.AudioTaggingModelConfig(ced=c+'model.int8.onnx',num_threads=4),labels=c+'class_labels_indices.csv',top_k=40));BAD=('Dubstep','Electronic music','Techno','Electronica','Trap music','House music','Drum and bass','Electronic dance music')
for f in sys.argv[1:]:
    y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,'f4');w=0;G=[];print(f)
    for a in range(0,len(y)//16000-3,4):
        q=g.create_stream();q.accept_waveform(16000,y[a*16000:(a+4)*16000]);r=g.compute(q);G.append(max([e.prob for e in r if e.name=='Video game music']+[0]));w=max([w]+[e.prob for e in r if e.name in BAD]);print('%3d'%a,[(e.name,round(e.prob,2)) for e in r[:6]])
    print('game %.2f (stadium demo about .06, Rasputin 0, rejected demo .18. over .12 sounds like a loading screen)'%np.mean(G))
    print('electronic %.2f (Beer Night is .32, the version 3 demo .08. the approved rave and funk blocks .45 to .55. only a warning for older band songs)'%w)
