# The recitation is kept whole: one segment, no pause cuts. It stops before the app sound that starts at 13.0 s in the source.
import json,numpy as np,soundfile as sf
LEAD,CUT,TOTAL=1.5,12.93,18.0
W=json.load(open('work/words.json'))
for w in W:w['src']=w['a'];w['a']=round(w['a']+LEAD,3);w['b']=round(w['b']+LEAD,3)
for s in range(4):print(s,' '.join(f"{w['w']}@{w['a']}" for w in W if w['s']==s))
e=dict(segs=[dict(a=0,b=CUT,t=LEAD)],words=W,speech=LEAD+CUT,total=TOTAL)
v,sr=sf.read('work/a44.wav');v=v.mean(1)[:int(CUT*sr)];o=np.zeros(int(TOTAL*sr));p=int(LEAD*sr);o[p:p+len(v)]=v
n=1120;h=len(o)//n;y=np.sqrt((o[:h*n].reshape(n,h)**2).mean(1));json.dump([round(float(k),3) for k in np.minimum(1,y/np.percentile(y,99))],open('reel/wave.json','w'))
for p in('work','reel'):json.dump(e,open(p+'/edl.json','w'),ensure_ascii=False)
