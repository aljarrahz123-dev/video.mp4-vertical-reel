# full recitation, untouched apart from level, with soft effects timed from edl.json. No added music.
import numpy as np,json,subprocess,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;N=18*SR;rng=np.random.default_rng(3)
e=json.load(open('reel/edl.json'));T=lambda s,i:[w for w in e['words'] if w['s']==s][i]['a'];LEAD=e['segs'][0]['t'];CUT=e['segs'][0]['b']
subprocess.run(f'ffmpeg -v error -y -i src/video.mp4 -ac 2 -ar 48000 -af "atrim=0:{CUT},afade=t=out:st={CUT-.15:.2f}:d=0.15" -c:a pcm_f32le work/v48.wav',shell=True,check=True)
a,_=sf.read('work/v48.wav');vs=np.zeros((N,2));p=int(LEAD*SR);vs[p:p+len(a)]=a;vo=vs.mean(1)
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
def ring(f,d=1.6):
    t=ln(d);return norm(sum(k*np.sin(2*np.pi*f*m*t)*np.exp(-t*q) for m,k,q in((1,1,3),(2.76,.45,5),(5.4,.2,9),(8.9,.08,14))))
def creak(d):
    t=ln(d);p=np.cumsum(38+26*np.sin(2*np.pi*1.3*t)+rng.standard_normal(len(t)).cumsum()*.002)/SR;x=(np.mod(p,1)<.06)*1.;return norm(bp(x,250,2600)*np.sin(np.pi*t/d)**.6)
def ring(f,d=1.6):
    t=ln(d);return norm(sum(k*np.sin(2*np.pi*f*m*t)*np.exp(-t*q) for m,k,q in((1,1,3),(2.76,.45,5),(5.4,.2,9),(8.9,.08,14))))
def creak(d):
    t=ln(d);p=np.cumsum(38+26*np.sin(2*np.pi*1.3*t)+rng.standard_normal(len(t)).cumsum()*.002)/SR;x=(np.mod(p,1)<.06)*1.;return norm(bp(x,250,2600)*np.sin(np.pi*t/d)**.6)
# desk and push-in
put(tick(1500),.04,.35);put(whoosh(1.5,.72),1.0,.34)
# window: a breath of night air, crickets while the stars are out
put(air(2.2,250,1300),2.3,.1);x=np.zeros(int(1.3*SR))
for c in range(6):
    p=int(c*.2*SR)
    for r in range(3):
        t=ln(.03);q=p+int(r*.042*SR);x[q:q+len(t)]+=np.sin(2*np.pi*4300*t)*np.sin(np.pi*t/.03)**2
put(x,2.85,.045,.5,.4)
# longing: the lamp swings; one heartbeat a second, matching the arches
s1=T(1,0)-.4
for i in range(4):put(thud(48,.3,.03),s1+i,.22);put(thud(44,.3,.03),s1+i+.24,.14)
for i in range(4):   # zero crossings of cos(3.35x+.2)
    c=(np.pi/2-.2+i*np.pi)/3.35
    if s1+c<T(2,0)-.5:put(whoosh(.5,.5,200,1200),s1+c-.25,.11,(-1)**i*-.2);put(creak(.22),s1+c+.35,.05,(-1)**i*-.45)
# dome: dawn air, light, wings
put(air(2.6,300,1700),T(2,0)-.45,.12);put(ring(396,2.6),T(2,0)-.02,.1,0,.8);put(ring(594,2.6),T(2,0)+.1,.06,0,.8)
for i in range(26):
    t0=T(2,2)+.1+i*.062;t=ln(.06);put(norm(bp(nz(.06),350,1900)*np.sin(np.pi*t/.06)**2),t0,.13*np.sin(np.pi*(i+1)/27),-.7+i*.035,.15)
# souls: small glass notes spreading outwards, then sparks rising after the last word
sc=[523.25,587.33,659.25,783.99,880,1046.5,1174.66]
for i in range(22):put(ring(sc[int(rng.random()*7)],.9),T(3,0)+.1+i*.085,.05,rng.random()*1.4-.7,.6)
put(whoosh(1.4,.5,400,2800),T(3,4)+.05,.08)
for i in range(30):put(ring(sc[int(rng.random()*7)]*2,.8),T(3,4)+.55+i*.105+rng.random()*.05,.045*(1-i/42),rng.random()*1.6-.8,.8)
put(ring(261.6,3.2),15.25,.11,0,.9);put(ring(392,3.0),15.35,.07,0,.9)
ir=nz(1.3)*np.exp(-ln(1.3)*5.5);ir=np.stack([bp(ir,200,5000),bp(rng.permutation(ir[:1])*0+nz(1.3)*np.exp(-ln(1.3)*5.5),200,5000)],1);ir/=np.sqrt((ir**2).sum(0))
fx+=np.stack([fftconvolve(wet[:,c],ir[:,c])[:N] for c in(0,1)],1)
lv=np.sqrt(fftconvolve(vo**2,np.ones(int(.12*SR))/int(.12*SR),'same').clip(0));lv=fftconvolve(np.minimum(1,lv/np.percentile(lv[lv>.02],50)),np.hanning(int(.16*SR))/np.hanning(int(.16*SR)).sum(),'same');fx*=(1-.2*lv)[:,None]
fade=np.ones(N);k=int(.8*SR);fade[-k:]=np.linspace(1,0,k);r=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
fx=fx*.55*fade[:,None]
sf.write('work/pre.wav',(vs*.84+fx)*1.27,SR,subtype='FLOAT')   # level matched to the other reels; no compression
subprocess.run('ffmpeg -v error -y -i work/pre.wav -af alimiter=limit=0.85:level=disabled:attack=2:release=60 -ar 48000 -c:a pcm_s24le work/mix.wav',shell=True,check=True)
for s in range(4):q=slice(int((T(s,0) if s else 0)*SR),int((T(s+1,0) if s<3 else 18)*SR));print(s,'voice',round(r(vs[q]*.84),1),'fx',round(r(fx[q]),1))
