"""bass.py : make music_bass.wav, the song with the low end lifted, the top softened and a tuned 808 filling the holes (free, Brock Dec 30: bassy like Rasputin)"""
import subprocess,numpy as np,soundfile as sf
SR=48000;B=60/135.04;PH=.450
rd=lambda af:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','../hist2_music/music.mp3','-af',af,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
y=rd('bass=g=3:f=75:w=.8,equalizer=f=1800:t=q:w=.8:g=-2,treble=g=-4:f=5000');raw=rd('anull').mean(1);n=len(y);sub=np.zeros(n)
S=[41.2,43.65,55.,61.74,65.41]
def note(f,d):
    t=np.arange(int(d*SR))/SR;g=f*(1+1.6*np.exp(-t*38));x=np.sin(2*np.pi*np.cumsum(g)/SR);x=np.tanh(2.3*x)/np.tanh(2.3);e=np.minimum(1,t*400)*np.exp(-t*1.6)*np.clip((d-t)/.05,0,1);return x*e
for h in range(66):
    b=1+2*h
    if b>=132:break
    w=raw[int((PH+b*B)*SR):int((PH+(b+2)*B)*SR)];X=abs(np.fft.rfft(w*np.hanning(len(w)),1<<18));f=np.fft.rfftfreq(1<<18,1/SR);k=(f>35)&(f<72);p=f[k][X[k].argmax()];p=min(S,key=lambda q:abs(np.log(q/p)))
    for o,d in(((0,1.45),(1.5,.45)) if h%2==0 else ((0,1.2),(1.25,.7))):z=note(p,d*B);i=int((PH+(b+o)*B)*SR);sub[i:i+len(z)]+=z[:n-i]*(1 if o==0 else .8)
sub/=abs(sub).max();y/=abs(y).max();lv=float(__import__('os').environ.get('SUB','.28'));y=y+lv*sub[:,None];y=np.tanh(y*1.15);sf.write('music_bass.wav',y/abs(y).max(),SR)
