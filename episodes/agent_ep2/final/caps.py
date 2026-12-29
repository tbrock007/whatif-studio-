"""caps.py out.ass : captions from the aligned words, colour per speaker"""
import json,os,sys; D=os.path.dirname(os.path.abspath(__file__)); V=json.load(open(D+'/voices.json')); WD=json.load(open(D+'/../words.json')); C={'d':'&H0045D6FF','b':'&H00FFFFFF','g':'&H00FF9AD0'}
ts=lambda t:f'{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}'
o=['[Script Info]','PlayResX: 1080','PlayResY: 1920','WrapStyle: 2','','[V4+ Styles]','Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding','Style: C,Anton,128,&H00FFFFFF,&H00FFFFFF,&H00180F16,&H80000000,0,0,0,0,100,100,1,0,1,9,4,5,60,60,0,1','','[Events]','Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text']
for i,(id,t,tp) in enumerate(V):
    w=[(a/tp+t,b/tp+t,x) for a,b,x in WD[id]]; nx=V[i+1][1] if i+1<len(V) else 1e9; G=[];cur=[]
    for x in w:
        cur.append(x)
        if len(cur)==3 or len(' '.join(q[2] for q in cur))>13 or x[2][-1:] in '.,!?': G.append(cur); cur=[]
    if cur: G.append(cur)
    H=[]
    for q in G:
        if H and len(q)==1 and H[-1][-1][2][-1:] not in '.,!?' and len(' '.join(z[2] for z in H[-1]+q))<=18: H[-1]=H[-1]+q
        else: H.append(q)
    G=H
    for j,g in enumerate(G):
        e=G[j+1][0][0] if j+1<len(G) and G[j+1][0][0]-g[-1][1]<.5 else min(g[-1][1]+.35,nx-.02); tx=' '.join(q[2] for q in g).upper().rstrip('.,'); o.append(f"Dialogue: 0,{ts(g[0][0]-.02)},{ts(e)},C,,0,0,0,,{{\\pos(540,1400)\\c{C[id[0]]}\\fscx82\\fscy82\\t(0,90,\\fscx106\\fscy106)\\t(90,150,\\fscx100\\fscy100)}}{tx}")
open(sys.argv[1],'w').write('\n'.join(o)+'\n'); print('\n'.join(l.split(',,0,0,0,,')[0][10:32]+' '+l.split('}')[-1] for l in o if l.startswith('Dialogue')))
