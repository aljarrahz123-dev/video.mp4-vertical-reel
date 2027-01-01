# scenes + dissolves + captions + light finishing -> work/full/*.jpg.  python3 real/grade.py [frames i,j,k]
import json,sys,os,numpy as np
from PIL import Image,ImageFilter
from multiprocessing import Pool
W=json.load(open('reel/edl.json'))['words'];T=lambda s,i:[w for w in W if w['s']==s][i]['a']
C=[0,T(1,0)-.4,T(2,0)-.5,T(3,0)-.1,18.];OUT='work/full'
END=[int(c*30) for c in C];D=11   # the dissolve ends on the cut, before the next word
sm=lambda x:x*x*(3-2*x)
def im(s,f):return np.asarray(Image.open(f'work/real/{s}/{f:05d}.png').convert('RGB').resize((1080,1920),Image.LANCZOS)).astype(np.float32)/255
def frame(f):
    s=max(i for i in range(4) if f>=END[i]);a=im(s,f);dk=float(s==2)   # dk: share of dark lettering, follows the dissolve
    if s<3 and f>=END[s+1]-D:
        k=sm((f-(END[s+1]-D)+1)/(D+1));dk=dk*(1-k)+(s+1==2)*k;a=(a**2.2*(1-k)+im(s+1,f)**2.2*k)**(1/2.2)
    lo=np.asarray(Image.fromarray((a[::4,::4]*255).astype('uint8')).filter(ImageFilter.GaussianBlur(9)).resize((1080,1920),Image.BICUBIC)).astype(np.float32)/255
    a=1-(1-a)*(1-.10*np.clip(lo-.45,0,1)*1.8)          # gentle bloom
    y,x=np.mgrid[-1:1:1920j,-1:1:1080j];a*=(1-.10*(x*x*.6+y*y*.5))[...,None]
    b=a
    for n,w in(('',1-dk),('d',dk)):
        if w:c=np.asarray(Image.open(f'work/caps/{n}{f:05d}.png')).astype(np.float32)/255;b=b+w*c[...,3:]*(c[...,:3]-a)
    a=b
    g=np.random.default_rng(f).normal(0,.0065,(1920,1080,1)).astype(np.float32);a=np.clip(a+g,0,1)
    Image.fromarray((a*255+.5).astype('uint8')).save(f'{OUT}/{f:05d}.jpg',quality=97,subsampling=0);return f
if __name__=='__main__':
    F=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else range(540);os.makedirs(OUT,exist_ok=True)
    with Pool(4) as p:print('graded',len(p.map(frame,F)))
