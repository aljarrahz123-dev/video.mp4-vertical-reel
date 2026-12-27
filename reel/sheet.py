import cv2,glob,numpy as np,sys
f=[cv2.resize(cv2.imread(x),(450,800),interpolation=3) for x in sorted(glob.glob(sys.argv[1]+'/*.png'),key=lambda s:float(s.split('/t')[-1][:-4]))]
c=int(sys.argv[3]);f+=[f[0]*0]*(-len(f)%c)
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(f[i:i+c]) for i in range(0,len(f),c)]))
