import onnxruntime as ort,numpy as np,soundfile as sf,json
D='models/sherpa-onnx-omnilingual-asr-1600-languages-300M-ctc-int8-2025-11-12/'
o=ort.SessionOptions();o.intra_op_num_threads=2
S=ort.InferenceSession(D+'model.int8.onnx',o)
print([(i.name,i.shape,i.type) for i in S.get_inputs()],[(i.name,i.shape) for i in S.get_outputs()],S.get_modelmeta().custom_metadata_map)
tok={}
for l in open(D+'tokens.txt',encoding='utf8'):
    l=l.rstrip('\n'); k=l.rsplit(' ',1); tok[k[0] if k[0] else ' ']=int(k[1])
inv={v:k for k,v in tok.items()}
a,sr=sf.read('work/v16.wav',dtype='float32')
x=(a-a.mean())/np.sqrt(a.var()+1e-7)
outs=[]
W=20*sr
for t in range(0,len(x),W): # 1s context either side
    s=max(0,t-sr);e=min(len(x),t+W+sr)
    y=S.run(None,{S.get_inputs()[0].name:x[None,s:e]})[0][0]
    fr=lambda n:int(round(n/320))
    outs.append(y[fr(t-s):fr(t-s)+fr(min(W,len(x)-t))])
L=np.concatenate(outs);L=L-np.log(np.exp(L-L.max(1,keepdims=True)).sum(1,keepdims=True))-L.max(1,keepdims=True)
np.save('work/logp.npy',L);print(L.shape,[inv[i] for i in range(4)])
g=L.argmax(1);b=int(np.bincount(g).argmax());print('blank',b,repr(inv[b]))
print(''.join(inv[k] for i,k in enumerate(g) if k!=b and(i==0 or g[i-1]!=k)))
json.dump(tok,open('work/tok.json','w'))
