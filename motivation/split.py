import soundfile as sf,numpy as np,sherpa_onnx as s,glob,sys,subprocess
w=glob.glob('sherpa-onnx-whisper*')[0]+'/base.en-'
r=s.OfflineRecognizer.from_whisper(encoder=w+'encoder.int8.onnx',decoder=w+'decoder.int8.onnx',tokens=w+'tokens.txt',num_threads=2)
for f in sys.argv[1:]:
    subprocess.run(['ffmpeg','-y','-v','error','-i',f,'-ac','1','-ar','16000','sp.wav']);y,q=sf.read('sp.wav',dtype='float32');e=np.array([np.sqrt((y[i:i+320]**2).mean()) for i in range(0,len(y)-320,160)]);on=e>.012;i=0;print(f,len(y)/q)
    while i<len(on):
        if not on[i]:i+=1;continue
        j=i;g=0
        while j<len(on) and g<13:g=0 if on[j] else g+1;j+=1
        a,b=i*.01,(j-g)*.01+.02;i=j
        if b-a<.08:continue
        z=np.concatenate([np.zeros(3200,'f'),y[max(0,int((a-.03)*q)):int((b+.05)*q)],np.zeros(4800,'f')]);t=r.create_stream();t.accept_waveform(q,z);r.decode_stream(t);print(f'  {a:.2f}-{b:.2f} {20*np.log10(y[int(a*q):int(b*q)].std()+1e-6):.0f}dB',t.result.text)
