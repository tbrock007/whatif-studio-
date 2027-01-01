import sys,numpy as np,soundfile as sf
for f in sys.argv[1:]:
    y,sr=sf.read(f);y=y.mean(1);B=60/135;print(f,round(len(y)/sr,1),'peak %.2f'%abs(y).max());l=[20*np.log10(y[int(k*B/4*sr):int((k+1)*B/4*sr)].std()+1e-5) for k in range(int(len(y)/sr/B*4))]
    for a in range(0,len(l),32):q=l[a:a+32];print('beat %2d'%(a//4),' '.join('%.0f'%max(q[i:i+2]) for i in range(0,len(q),2)),'| dip %.1f'%np.median([max(q[i:i+4])-min(q[i:i+4]) for i in range(0,len(q)-3,4)]))
