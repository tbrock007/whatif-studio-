"""one clock for picture, captions and sound: line starts with comic pauses added"""
import json,os
H=os.path.dirname(os.path.abspath(__file__)); TM=json.load(open(H+'/timing.json')); GAP={'01':.10,'05b':.25,'06':.10,'09':.35,'12m':.15,'14b':.30,'16t':.10,'17':1.55,'18':.75,'19m':.35,'20':.15}
ST={};EN={};o=0.
for x in TM: ST[x['id']]=round(x['start']+o,3); EN[x['id']]=round(x['end']+o,3); o+=GAP.get(x['id'],0)
END=round(EN['21k']+1.5,2); SPK={r[0]:r[2] for r in json.load(open(H+'/lines.json'))}
if __name__=='__main__': [print(k,ST[k],EN[k]) for k in ST]; print(END)
