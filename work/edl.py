import json,numpy as np
W=json.load(open('work/words.json'));db=np.load('work/db.npy')
W=[w for w in W if w['s']<=6]
# silence runs (10ms), pauses > KEEP shortened
q=db<-31
for i in range(len(W)-1):      # inside word gaps >0.35s breaths count as pause too
    a,b=W[i]['b'],W[i+1]['a']
    if b-a>.35: q[int(a*100)+14:int(b*100)-4]|=db[int(a*100)+14:int(b*100)-4]<-25.5
# close holes <60ms
z=np.flatnonzero(np.diff(np.r_[0,q,0]))
for y,x in zip(z[1::2],z[2::2]):
    if x-y<8: q[y:x]=True
z=np.flatnonzero(np.diff(np.r_[0,q,0]));runs=[(x/100,y/100) for x,y in zip(z[::2],z[1::2])]
END=45.24
def build(keep):
    segs=[];cur=.22
    for a,b in runs:
        if a<=.3 or a>45: continue
        if b-a>keep+.04:
            segs.append((cur,a+keep*.55));cur=b-keep*.45
    segs.append((cur,END));return segs
for keep in (.1,.12,.14,.16,.18,.2,.24,.28):
    s=build(keep);print(keep,round(sum(b-a for a,b in s),2),len(s))
import sys
keep=float(sys.argv[1]) if len(sys.argv)>1 else .16
S=build(keep);out=[];t=0
for a,b in S: out.append(dict(a=round(a,3),b=round(b,3),t=round(t,3)));t+=b-a
def m(x):
    for o in out:
        if x<=o['b']: return round(o['t']+max(0,x-o['a']),3)
    return round(t,3)
for w in W: w['src']=w['a'];w['a'],w['b']=m(w['a']),m(w['b'])
for s in range(7):
    g=[w for w in W if w['s']==s];print(s,g[0]['a'],g[-1]['b'],' '.join(f"{w['w']}@{w['a']}" for w in g))
json.dump(dict(segs=out,words=W,speech=t),open('work/edl.json','w'),ensure_ascii=False)
print('speech end',round(t,3))
