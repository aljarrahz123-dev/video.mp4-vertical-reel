# usage: matte.py start end ; 30fps, gray+alpha PNG, warm-up 15 frames
import onnxruntime as ort,numpy as np,cv2,sys,subprocess,os
s,e=int(sys.argv[1]),int(sys.argv[2]);os.makedirs('work/cut',exist_ok=True)
o=ort.SessionOptions();o.intra_op_num_threads=2
S=ort.InferenceSession('models/rvm_mobilenetv3_fp32.onnx',o)
w0=max(0,s-15)
p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(w0/30),'-i','src/video.mp4','-vf','fps=30','-frames:v',str(e-w0),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
r=[np.zeros((1,1,1,1),np.float32)]*4
for i in range(w0,e):
    b=p.stdout.read(720*1280*3)
    if len(b)<720*1280*3:break
    f=np.frombuffer(b,np.uint8).reshape(1280,720,3)
    x=f.transpose(2,0,1)[None].astype(np.float32)/255
    fg,a,*r=S.run(None,{'src':x,'r1i':r[0],'r2i':r[1],'r3i':r[2],'r4i':r[3],'downsample_ratio':np.array([.4],np.float32)})
    if i<s: continue
    g=(fg[0]*np.array([.36,.5,.14],np.float32)[:,None,None]).sum(0)
    A=np.clip((a[0,0]-.04)/.92,0,1)
    cv2.imwrite(f'work/cut/{i:05d}.png',cv2.merge([(g*255).clip(0,255).astype(np.uint8)]*3+[(A*255).astype(np.uint8)]),[cv2.IMWRITE_PNG_COMPRESSION,3])
