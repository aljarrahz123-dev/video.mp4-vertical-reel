# keep only the speaker's own blob in each cutout (removes stray specks)
import cv2,numpy as np,glob
from multiprocessing import Pool
def f(p):
    x=cv2.imread(p,-1);a=x[...,3];n,l,s,_=cv2.connectedComponentsWithStats((a[:930]>40).astype('uint8'))
    if n<2:return 0
    k=1+s[1:,4].argmax();m=cv2.dilate((l==k).astype('uint8'),np.ones((7,7)))
    b=a.copy();b[:930]*=m;ch=int((b!=a).any())
    if ch:x[...,3]=b;cv2.imwrite(p,x,[1,3] if 0 else [cv2.IMWRITE_PNG_COMPRESSION,3])
    return ch
if __name__=='__main__':
    with Pool(4) as q:print(sum(q.map(f,sorted(glob.glob('work/cut/*.png')),16)),'cleaned')
