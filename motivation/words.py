import sherpa_onnx as s,soundfile as sf,glob,sys
w=glob.glob('sherpa-onnx-whisper*')[0]+'/base.en-'
r=s.OfflineRecognizer.from_whisper(encoder=w+'encoder.int8.onnx',decoder=w+'decoder.int8.onnx',tokens=w+'tokens.txt',num_threads=4)
for f in sys.argv[1:]:
    y,q=sf.read(f,dtype='float32');print('==',f)
    for a in range(0,len(y),12*q):
        t=r.create_stream();t.accept_waveform(q,y[a:a+int(13*q)]);r.decode_stream(t);print(a//q,t.result.text)
