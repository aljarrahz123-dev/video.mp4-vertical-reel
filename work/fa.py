import numpy as np,json,soundfile as sf
L=np.load('work/logp.npy');tok=json.load(open('work/tok.json'))
T="""صفقة رابحة تأخذ أقل من عشر ثواني وربحها جنة عرضها السماوات والأرض
قال رسول الله صلى الله عليه وسلم من قرأ آية الكرسي دبر كل صلاة مكتوبة لم يمنعه من دخول الجنة إلا أن يموت
يعني ببساطة بعد كل صلاة وقبل أن تقوم اقرأ آية الكرسي الله لا إله إلا هو الحي القيوم إلى تكملة الآية
ثواني قليلة لكن قد تكون السبب في دخولك الجنة
السؤال ليش نترك شيء سهل يا أخي وأجره عظيم
أجره أنك تدخل الجنة خالدا مخلدا فيها
ابدأ من الصلاة القادمة ولا تقطعها يا أخي
واعلم أنه من دل على خير فله مثل أجر فاعله
فدل على الخير وانشر الفيديو يا أخي
عسى أن يكتب الله لي ولكم الجنة هذا والسلام عليكم ورحمة الله تعالى وبركاته""".split('\n')
W=[(s,w) for s,l in enumerate(T) for w in l.split()]
ids=[];own=[]
for i,(s,w) in enumerate(W):
    if i: ids.append(tok[' ']);own.append(-1)
    for c in w: ids.append(tok[c]);own.append(i)
N=len(ids);st=np.zeros(2*N+1,int);st[1::2]=ids
E=L[:,st];M=2*N+1;D=np.full(M,-1e9);D[0],D[1]=E[0,0],E[0,1];B=np.zeros((len(L),M),np.int8)
skip=np.zeros(M,bool);skip[3::2]=st[3::2]!=st[1:-2:2]
for t in range(1,len(L)):
    c=np.stack([D,np.r_[-1e9,D[:-1]],np.where(skip,np.r_[-1e9,-1e9,D[:-2]],-1e9)])
    k=c.argmax(0);B[t]=k;D=c[k,np.arange(M)]+E[t]
s=M-1 if D[-1]>D[-2] else M-2;P=[]
for t in range(len(L)-1,-1,-1): P.append(s); s-=int(B[t,s])
P=P[::-1];R=[[None,None] for _ in W];sc=[[] for _ in W]
for t,s in enumerate(P):
    if s%2:
        o=own[s//2]
        if o>=0:
            if R[o][0] is None:R[o][0]=t
            R[o][1]=t+1;sc[o].append(np.exp(E[t,s]))
out=[dict(s=W[i][0],w=W[i][1],a=round(R[i][0]*.02,2),b=round(R[i][1]*.02,2),c=round(float(np.mean(sc[i])),2)) for i in range(len(W))]
json.dump(out,open('work/words.json','w'),ensure_ascii=False)
for s in range(len(T)):
    q=[o for o in out if o['s']==s];print(s,q[0]['a'],q[-1]['b'],round(q[-1]['b']-q[0]['a'],2),' '.join(f"{o['w']}[{o['a']}-{o['b']} {o['c']}]" for o in q))
a,sr=sf.read('work/a16.wav');h=160
db=20*np.log10(np.sqrt(np.convolve(a**2,np.ones(400)/400,'same')[::h])+1e-6);np.save('work/db.npy',db)
r=0;q=db<-31
z=np.flatnonzero(np.diff(np.r_[0,q,0]))
print([(round(x/100,2),round(y/100,2)) for x,y in zip(z[::2],z[1::2]) if y-x>=12])
