# desk frames + sharp screen content: the live frame is warped into the monitor and takes over as the push lands
import cv2,numpy as np,json,sys,os
d,o,n=sys.argv[1],sys.argv[2],int(sys.argv[3]);Q=json.load(open(d+'/quads.json'));os.makedirs(o,exist_ok=True)
for i in range(n):
    p=f'{d}/{i:05d}.png'
    if not os.path.exists(p):continue
    a=cv2.resize(cv2.imread(p),(1080,1920),interpolation=cv2.INTER_CUBIC).astype(np.float32);f=cv2.imread(f'work/full/{i:05d}.jpg')
    q=np.float32(Q[str(i)]);M=cv2.getPerspectiveTransform(np.float32([[0,0],[1080,0],[1080,1920],[0,1920]]),q)
    h=np.linalg.norm(q[3]-q[0]);w=np.clip((h-560)/1000,0,1);w=w*w*(3-2*w)
    sc=max(1,1920/h);g=cv2.GaussianBlur(f,(0,0),.42*sc) if sc>1.15 else f
    W=cv2.warpPerspective(g,M,(1080,1920),flags=cv2.INTER_CUBIC).astype(np.float32);m=cv2.warpPerspective(np.ones((1920,1080),np.float32),M,(1080,1920),flags=cv2.INTER_LINEAR)[...,None]*w
    if h>1912:a,m,W=f.astype(np.float32),0,0
    cv2.imwrite(f'{o}/{i:05d}.jpg',np.clip(a*(1-m)+W*m,0,255).astype('uint8'),[1,97]);print(i,round(float(h)),round(float(w),2),end=' | ')
