"""Nature clip library. python3 clips_db.py 6            -> suggests 6 clips, least used first, all different looks
                        python3 clips_db.py use NAME 526 4040 ...  -> logs clips a finished video used
Each entry: crop position 0-1 for the vertical frame, seconds available, look, videos it is in. Files live in clips/ as nature-<id>-full.mp4 or mixkit-*-<id>-full-hd.mp4."""
import json,sys,os,random
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'clips.json')
def suggest(n,db):
    ids=[i for i in db if not db[i].get('skip')];random.shuffle(ids);ids.sort(key=lambda i:len(db[i]['used']));out=[];looks=set()
    for strict in(1,0):
        for i in ids:
            if len(out)<n and i not in out and (not strict or db[i]['look'] not in looks):out.append(i);looks.add(db[i]['look'])
    return out
if __name__=='__main__':
    db=json.load(open(P))
    if sys.argv[1]=='use':
        for i in sys.argv[3:]:
            if sys.argv[2] not in db[i]['used']:db[i]['used'].append(sys.argv[2])
        json.dump(db,open(P,'w'),indent=0)
    else:
        for i in suggest(int(sys.argv[1]),db):print(i,db[i])
