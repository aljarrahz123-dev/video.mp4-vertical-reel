# voice edit + synthesized effects, timed from edl.json. No music; silence under the verse.
import numpy as np,json,subprocess,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;N=40*SR;rng=np.random.default_rng(3)
e=json.load(open('reel/edl.json'));T=lambda s,i:[w for w in e['words'] if w['s']==s][i]['a']
subprocess.run('ffmpeg -v error -y -i src/video.mp4 -ac 1 -ar 48000 -af highpass=f=75,afftdn=nr=8:nf=-42 work/v48.wav',shell=True,check=True)
a,_=sf.read('work/v48.wav');vo=np.zeros(N);F=int(.008*SR);r=np.sin(np.linspace(0,np.pi/2,F))**2
PRE={2.162:.112,33.812:.05}  # lead-in restored into the pause: keeps the opening consonant without moving the picture
e['segs'][0].update(a=e['segs'][0]['a']+.07,b=e['segs'][0]['b'],t=0)  # first two words 70 ms early, making room for the next consonant
for s in e['segs']:
    pre=PRE.get(s['a'],0);i,j=int((s['a']-pre)*SR),int(s['b']*SR);x=a[max(0,i-F//2):j+F//2].copy();x[:F]*=r;x[-F:]*=r[::-1];p=max(0,int((s['t']-pre)*SR)-F//2);n=min(len(x),N-p)
    vo[p:p+n]+=x[:n]
fx=np.zeros((N,2));wet=np.zeros((N,2))
def bp(x,lo,hi,o=2):return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def put(x,t,g=1,pan=0,rv=.25):
    p=int(t*SR);n=min(len(x),N-p)
    if n<=0:return
    y=x[:n,None]*np.array([np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)])*g*1.41;fx[p:p+n]+=y;wet[p:p+n]+=y*rv
ln=lambda d:np.arange(int(d*SR))/SR;nz=lambda d:rng.standard_normal(int(d*SR))
def norm(x):return x/np.abs(x).max()
def whoosh(d,pk=.6,lo=250,hi=2200):
    t=ln(d)/d;env=np.where(t<pk,(t/pk)**2.2,((1-t)/(1-pk))**1.6);x=nz(d);A=bp(x,lo,lo*3);B=bp(x,hi*.4,hi);return norm((A*(1-env*.6)+B*env)*env)
def tick(f=2600):
    t=ln(.05);return norm(np.sin(2*np.pi*f*t)*np.exp(-t*190)+.5*bp(nz(.05),2500,8000)*np.exp(-t*420))
def thud(f=62,d=.5,click=.2):
    t=ln(d);return norm(np.sin(2*np.pi*(f*t+f*.05*(1-np.exp(-t*30))))*np.exp(-t*9)+click*bp(nz(d),300,1800)*np.exp(-t*60))
def clack(f,d=.16):
    t=ln(d);x=sum(k*np.sin(2*np.pi*f*m*t)*np.exp(-t*q) for m,k,q in((1,1,38),(2.41,.5,70),(3.9,.3,110)));return norm(x+.6*bp(nz(d),600,5000)*np.exp(-t*160))
def slide(d,lo=90,hi=900):
    t=ln(d)/d;x=bp(nz(d),lo,hi)*(1+.5*np.sin(2*np.pi*23*ln(d)+2*np.sin(2*np.pi*3*ln(d))));return norm(x*np.sin(np.pi*t)**.7)
def link(f):
    t=ln(.45);return norm(sum(k*np.sin(2*np.pi*f*m*t)*np.exp(-t*q) for m,k,q in((1,.7,16),(2.76,.6,24),(5.4,.35,38),(8.9,.2,60)))+.3*bp(nz(.45),2000,9000)*np.exp(-t*200))
def air(d,lo,hi):
    t=ln(d)/d;return norm(bp(nz(d),lo,hi)*np.sin(np.pi*t)**.8)
# 0 desk → push-in → timer → wall
put(tick(1500),.04,.35);put(whoosh(1.5,.72),1.0,.42)
q0,q1=T(0,2),T(0,6)+.35
for i in range(10):put(tick(2500 if i<9 else 3100),q0+(i+1)*(q1-q0)/10,.26,.15,.2)
put(whoosh(.6,.5,400,3500),T(0,7)-.05,.3);put(slide(1.5),T(0,7)+.25,.42);put(thud(48,.6,.1),T(0,7)+.3,.4);put(slide(1.5,70,700),T(0,9),.34);put(air(2.0,300,1400),T(0,8)+.2,.15)
# 1 five doors, right to left
for i in range(5):t=T(1,11)+i*.36;put(slide(.5,180,1300),t,.2,.6-i*.3);put(thud(95,.3,.5),t+.48,.24,.6-i*.3)
put(air(1.6,500,3000),T(1,18)-.1,.12,0,.6)
# 2 mat, then the slab settles before the verse starts; nothing under the verse
put(whoosh(.45),T(2,0)-.3,.2);put(air(1.45,900,5200)*(1+.4*np.sin(2*np.pi*9*ln(1.45))),T(2,2)-.45,.17);put(whoosh(.55,.6),T(2,11)-.8,.22);put(thud(55,.35,.35),T(2,11)-.3,.36,0,.12)
# 3 dominoes: same timing formula as reel.js
s=T(3,1)
for i in range(8):
    d=.17+i*.028;h=1.36**i
    put(clack(1500/h**.62) if i<7 else thud(44,.9,.5),s+d*.97,.2+.035*i if i<7 else .85,.75-i*.19,.25 if i<7 else .6);s+=d*.92
# 4 scale
put(whoosh(.35),T(4,0)-.25,.16);put(clack(1150),T(4,1)+.2,.3,.5);put(slide(.7,250,900),T(4,7)-.05,.22);put(thud(70,.5,.3),T(4,7)+.28,.42,.4);put(clack(480,.2),T(4,7)+.62,.12,-.4)
# 5 garden: air and water
put(air(3.9,250,1100),T(5,0)-.15,.13);x=np.zeros(int(3.7*SR))
for k in range(150):
    p=int(rng.random()*3.5*SR);t=ln(.06);f=700+rng.random()*1300;x[p:p+len(t)]+=np.sin(2*np.pi*(f*t+f*3*t*t))*np.exp(-t*75)*rng.random()
put(norm(x)*np.sin(np.pi*ln(3.7)/3.7)**.6,T(5,0)-.05,.10,0,.4)
# 6 chain
put(link(620),T(6,0)+.1,.26,.3,.3)
for i in range(1,8):put(link(620*(1+.035*(i%3))),T(6,4)+(i-1)*.2,.24-.018*i,.2-i*.12,.3)
put(whoosh(.7,.4),38.42,.24);put(thud(46,.9,.05),39.05,.34,0,.4)
ir=nz(1.3)*np.exp(-ln(1.3)*5.5);ir=np.stack([bp(ir,200,5000),bp(rng.permutation(ir[:1])*0+nz(1.3)*np.exp(-ln(1.3)*5.5),200,5000)],1);ir/=np.sqrt((ir**2).sum(0))
fx+=np.stack([fftconvolve(wet[:,c],ir[:,c])[:N] for c in(0,1)],1)
v0,v1=int((T(2,11)-.02)*SR),int(T(2,18)*SR);g=np.ones(N);f=int(.12*SR);g[v0:v1]=0;g[v0-f:v0]=np.linspace(1,0,f);fx*=g[:,None]
fade=np.ones(N);k=int(.25*SR);fade[-k:]=np.linspace(1,0,k)
rms=np.sqrt((vo[vo!=0]**2).mean());sf.write('work/vo.wav',vo/rms*.1,SR,subtype='FLOAT');sf.write('work/fx.wav',fx*.36*fade[:,None],SR,subtype='FLOAT')
subprocess.run("""ffmpeg -v error -y -i work/vo.wav -i work/fx.wav -filter_complex "[0]acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=1.6,aformat=channel_layouts=stereo[v];[v][1]amix=inputs=2:normalize=0,atrim=0:40[m]" -map "[m]" -ar 48000 -c:a pcm_f32le work/premix.wav""",shell=True,check=True)
o=subprocess.run("ffmpeg -hide_banner -i work/premix.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null -",shell=True,capture_output=True,text=True).stderr;m=json.loads(o[o.rindex('{'):])
gain=-14-float(m['input_i']);subprocess.run(f"ffmpeg -v error -y -i work/premix.wav -af volume={gain}dB,alimiter=limit=0.8:level=disabled:attack=2:release=60 -ar 48000 -c:a pcm_s24le work/mix.wav",shell=True,check=True)
print(m['input_i'],m['input_tp'],'gain',round(gain,1));w=slice(v0+f,v1);print('fx peak under verse',np.abs(fx[w]).max())
db=lambda x:round(20*np.log10(np.sqrt((x**2).mean())+1e-9),1);print('voice',db(vo/rms*.1),[(s,db(fx[int(max(0,T(s,0)-.1)*SR):int((T(s+1,0) if s<6 else 40)*SR)]*.36)) for s in range(7)])
