# Pause cuts, set by hand from the level of the separated voice: index of the word before the pause -> tail kept after it.
# Writes edl.json (reel + work) and wave.json for the editing screen.
import json,numpy as np,soundfile as sf
W=json.load(open('work/words.json'))
TAIL={9:.38,10:.42,14:.16,16:.26,21:.22,23:.16,26:.42,29:.22,32:.36,35:.16,40:.56,45:.5,50:.32}
LEAD,GAP,START,TOTAL=.13,.2,.62,40.0   # lead-in kept before a word, breath added between sentences, first word's segment start
segs=[];cur=W[0]['a']-.1;t=START
def push(b):
    global t;segs.append(dict(a=round(cur,3),b=round(b,3),t=round(t,3)));t+=b-cur
for i,k in TAIL.items():
    push(W[i]['b']+k);cur=W[i+1]['a']-LEAD
    if W[i]['s']!=W[i+1]['s']:t+=GAP
push(46.15)
def m(x):
    for s in segs:
        if s['a']-.01<=x<=s['b']+.01:return round(s['t']+x-s['a'],3)
    raise SystemExit(x)
for w in W:w['src']=w['a'];w['a'],w['b']=m(w['a']),m(w['b'])
for s in range(8):g=[w for w in W if w['s']==s];print(s,g[0]['a'],g[-1]['b'],' '.join(f"{w['w']}@{w['a']}" for w in g))
print('voice ends',round(t,2));e=dict(segs=segs,words=W,speech=round(t,3))
for p in('work','reel'):json.dump(e,open(p+'/edl.json','w'),ensure_ascii=False)
v,sr=sf.read('work/voc.wav');v=v.mean(1);o=np.zeros(int(TOTAL*sr))
for s in segs:x=v[int(s['a']*sr):int(s['b']*sr)];p=int(s['t']*sr);o[p:p+len(x)]=x
n=1160;h=len(o)//n;y=np.sqrt((o[:h*n].reshape(n,h)**2).mean(1));json.dump([round(float(k),3) for k in np.minimum(1,y/np.percentile(y,99))],open('reel/wave.json','w'))
