# builds <name>_mix.py from idle_mix.py: new take, line list, shot times, sound effects and score
def mix(name,frames,after,take,L,Q,sfx,score,town=None,b=.6325):
    m=open('idle_mix.py').read()
    m=m.replace("DROP=456/30;BT=.6325;T=round((DROP+14.0)*30)/30",f"DROP={frames}/30;BT={b};T=round((DROP+{after})*30)/30")
    i=m.index("TK='lv/k1.mp3'");j=m.index("vo,fx=np.zeros(n)");m=m[:i]+f"TK='{take}'\nL={L}\n"+m[j:]
    i=m.index("TD=15.85;HT=");j=m.index("q=np.sqrt(np.convolve(vo**2");m=m[:i]+Q+"\n"+m[j:]
    m=m.replace("idle_cues.js",name+"_cues.js").replace("NB=456",f"NB={frames}").replace("'idle.json'",f"'{name}.json'").replace("'idle.wav'",f"'{name}.wav'")
    i=m.index("S=lambda a,b");j=m.index("k=int(.1*sr);ev=")
    core="""S=lambda a,b:((t>=a)&(t<b))[:,None]
tick=lambda f:tone(f,.06,90)+nz(.03,2500,9000,140)*.7
foot=lambda:thud(95,.12,34)+nz(.08,600,3000,60)
def steps(a,b,w,g,pan=0):
    x=a
    while x<b:put(x,foot(),g,pan);x+=np.pi/w
def chirp(f):x=X(.09);return np.sin(2*np.pi*np.cumsum(f+1300*np.sin(np.pi*x/.09))/sr)*np.sin(np.pi*x/.09)
def fall(d,f0,f1):x=X(d);return np.sin(2*np.pi*np.cumsum(f0+(f1-f0)*x/d+25*np.sin(2*np.pi*7*x))/sr)*np.minimum(1,x*30)*(1-x/d)**.6
def pop(f=620):x=X(.09);return np.sin(2*np.pi*np.cumsum(f+f*x/.09)/sr)*np.sin(np.pi*x/.09)
def bonk(g=1):return (tone(330,.22,16)+tone(495,.2,18)+thud(70,.3,14)*1.6)*g
song=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
mu=np.zeros((n,2));M=np.zeros((n,2))
"""
    sc={'a':"""
sc=song('/home/claude/ws/episodes/mb2_score_a/music.mp3');mid=sc.mean(1,keepdims=True);sc=mid+(sc-mid)*1.25;sc/=np.sqrt((sc[int(16*sr):int(28*sr)]**2).mean())
a=int((15.85-(DROP-R0)-.012)*sr);z=sc[a:a+n-int(R0*sr)];M[int(R0*sr):int(R0*sr)+len(z)]=z
gs=np.interp(t,[R0,R0+.3,HT[0]-.05,HT[0],DROP-.06,DROP-.05,DROP-.012,DROP-.01,T-1.8,T-.05],[0,.15,.17,.20,.25,.03,.03,.27,.27,0])
""",'b':"""
sc=song('/home/claude/ws/episodes/mb2_score_b/music.mp3');mid=sc.mean(1,keepdims=True);sc=mid+(sc-mid)*1.2;sc/=np.sqrt((sc[int(13*sr):int(28*sr)]**2).mean())
a=int((11.985-(DROP-R0))*sr);z=sc[a:a+n-int(R0*sr)];M[int(R0*sr):int(R0*sr)+len(z)]=z
gs=np.interp(t,[R0,DROP-.62,DROP-.05,DROP-.045,DROP-.008,DROP-.004,T-1.6,T-.05],[0,.12,.20,.02,.02,.25,.25,0])
"""}[score]
    tw=("""
DR=song('/mnt/user-data/uploads/78132515-Roblox_-_In_this_Town_background_Music.mp3')[:n];DR=np.pad(DR,((0,n-len(DR)),(0,0)));DR/=np.sqrt((DR**2).mean());DR=F(DR,70,'high')
ts=%s;mu=DR*.062;i0=int(ts*sr);w_=int(.45*sr);u=np.arange(w_)/w_;ix=np.minimum((i0+np.cumsum(1-u)).astype(int),n-1);sg=DR[ix]*.062*(1-u)[:,None]**.5;mu[i0:]=0;mu[i0:i0+w_]=sg
"""%town) if town else ""
    m=m[:i]+core+sfx+sc+tw+m[j:]
    i=m.index("for nm,s_ in((");m=m[:i]+"for lb,s_ in(('all',ev>.8),('serious',(ev>.8)&(t>R0+.3))):\n    v_=vo[s_]*1.1;print(lb,'voice over rest dB',round(20*np.log10(v_.std()/(y[s_,0]-v_).std()),1))\n"
    m=m.replace("'l.wav'",f"'{name}_l.wav'").replace("'t.wav'",f"'{name}_t.wav'");i=m.index("json.dump([i/30");j=m.index(";json.dump(dict(E=E");m=m[:i]+'pass'+m[j:]
    open(name+'_mix.py','w').write(m)
