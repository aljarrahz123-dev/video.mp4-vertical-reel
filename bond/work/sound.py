# voice edit + synthesized effects, timed from edl.json. No music.
import numpy as np,json,subprocess,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;N=40*SR;rng=np.random.default_rng(3)
e=json.load(open('reel/edl.json'));T=lambda s,i:[w for w in e['words'] if w['s']==s][i]['a']
subprocess.run('ffmpeg -v error -y -i work/voc.wav -ac 1 -ar 48000 -af highpass=f=85,afftdn=nr=6:nf=-45 work/v48.wav',shell=True,check=True)
a,_=sf.read('work/v48.wav');vo=np.zeros(N);Fi,Fo=int(.03*SR),int(.14*SR)   # short fade in, longer fade out so held notes die away
G=e['segs']
for n,s in enumerate(G):
    room=n+1<len(G) and G[n+1]['t']-(s['t']+s['b']-s['a'])>.15  # let a sentence ring out into the gap after it
    i,j=int(s['a']*SR),int((s['b']+(.13 if room else 0))*SR);x=a[i:j].copy();x[:Fi]*=np.sin(np.linspace(0,np.pi/2,Fi))**2;x[-Fo:]*=np.cos(np.linspace(0,np.pi/2,Fo))**2;p=int(s['t']*SR);vo[p:p+len(x)]+=x[:N-p]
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
# 0 desk, push-in, rings link, books rise
put(tick(1500),.04,.35);put(whoosh(1.5,.72),1.0,.38)
q=T(0,1)-.35;put(slide(1.3,80,600),q,.2);put(ring(660),q+.78,.2,0,.5);put(clack(700,.2),q+1.2,.18)
for i in range(14):put(clack(420-12*(i%5),.14),T(0,7)-.12+i*.055+.3,.13,.75-i*.11,.2)
# 1 the beam: strain, lift, two loads land
put(creak(.7),T(1,0)-.35,.16,-.3);put(slide(1.0,70,500),T(1,0)+.05,.3,.4);put(thud(74,.4,.5),T(1,0)+.72,.38,.3)
put(whoosh(.4,.8),T(1,3)-.3,.16,.5);put(thud(66,.5,.5),T(1,3)+.12,.5,.45);put(whoosh(.4,.8),T(1,4)-.3,.16,-.5);put(thud(58,.55,.6),T(1,4)+.12,.5,-.45)
# 2 compass needle: a tick at each swing, then a clear tone
for i in range(5):put(tick(1900+i*150),T(2,0)+.18+i*.37,.3/(1+i*.45),(-1)**i*.3)
put(ring(990,1.4),T(2,1),.12,0,.5)
# 3 hills and weather
def rain(d):
    x=bp(nz(d),1200,7500)*.5;n=int(d*150)
    for _ in range(n):
        p=int(rng.random()*(len(x)-900));x[p:p+800]+=bp(nz(1),2000,8000)[:800]*np.exp(-np.arange(800)/90)*2.2*rng.random()
    f=int(.22*SR);x[:f]*=np.linspace(0,1,f);x[-f:]*=np.linspace(1,0,f);return norm(x)
put(air(2.6,250,1500),T(3,0)-.2,.13)
a0,a1,b0=T(3,3)-.25,T(3,4)+.2,T(3,6)-.22;put(rain(a1-a0),a0,.15,0,.1);put(thud(42,1.1,.12),a0+.12,.42,0,.6);put(rain(T(4,0)-.35-b0),b0,.08,0,.1);put(thud(38,1.0,.12),b0+.02,.26,0,.4)
for i in range(4):put(tick(2900+rng.random()*900),T(3,4)+.45+i*.19,.07,.5-i*.2,.5)
# 4 two trees, same sound on each side
for w,p in((1,-.55),(4,.55)):
    t0=T(4,w);put(thud(90,.3,.4),t0-.12,.24,p);put(air(.8,900,4500),t0-.1,.15,p)
    for i in range(7):put(clack(900+i*110,.09),t0+.58+i*.05,.08,p,.3)
# 5 the shelter, stones on the roof
put(whoosh(.45,.7),T(5,1)-.42,.2,-.6);put(thud(80,.35,.5),T(5,1)-.02,.34,-.5);put(whoosh(.45,.7),T(5,4)-.42,.2,.6);put(thud(80,.35,.5),T(5,4)-.02,.34,.5)
for n0,w,o,g,s in((15,1,.16,.21,-1),(17,4,.12,.17,1)):
    for i in range(n0):
        t0=T(5,w)+o+i*g
        if t0<T(6,0)-.25:put(clack(300+(i*7%5)*55,.18),t0,.17,s*(.2+.5*(i*.618%1)),.3)
# 6 lantern: chain, sway, light
put(slide(.8,90,600),T(6,2)+.1,.16,-.6);put(thud(100,.25,.2),T(6,2)+1.1,.16,-.6)
for i in range(6):put(link(1500+70*(i%3)),T(6,4)+.42+i*.13,.07,0,.3)
put(whoosh(.35,.7,500,3500),T(6,7)-.22,.16);put(ring(528,2.6),T(6,7)-.02,.17,0,.7);put(ring(792,2.6),T(6,8)-.02,.09,0,.7)
# 7 footsteps, latch, doors, garden
for i in range(4):put(thud(120,.14,.6),T(7,1)+.55+i*.36,.15,-.4+i*.12,.2)
put(clack(1300,.12),T(7,5)-.12,.26);put(creak(.8),T(7,5)-.05,.13);put(slide(.9,80,700),T(7,5)-.05,.28);put(thud(54,.6,.3),T(7,5)+.72,.3,0,.4)
put(ring(660,2.4),T(7,6),.13,0,.7);put(ring(990,2.4),T(7,6)+.12,.08,0,.7)
put(air(5.0,300,1500),T(7,5)+.2,.13);x=np.zeros(int(4.4*SR))
for c in range(9):   # birds
    p=int((.3+c*.42+rng.random()*.15)*SR);f=2600+rng.random()*900
    for r in range(2+c%3):
        t=ln(.07);q=p+int(r*.1*SR);x[q:q+len(t)]+=np.sin(2*np.pi*(f*t+(2600 if r%2 else -1900)*t*t))*np.sin(np.pi*t/.07)**2
put(x/np.abs(x).max(),T(7,6)+.1,.055,.4,.6)
for i in range(7):put(thud(130,.12,.5),T(7,6)+1.0+i*.42,.075/(1+i*.2),-.05,.3)
ir=nz(1.3)*np.exp(-ln(1.3)*5.5);ir=np.stack([bp(ir,200,5000),bp(rng.permutation(ir[:1])*0+nz(1.3)*np.exp(-ln(1.3)*5.5),200,5000)],1);ir/=np.sqrt((ir**2).sum(0))
fx+=np.stack([fftconvolve(wet[:,c],ir[:,c])[:N] for c in(0,1)],1)
lv=np.sqrt(fftconvolve(vo**2,np.ones(int(.12*SR))/int(.12*SR),'same').clip(0));lv=fftconvolve(np.minimum(1,lv/np.percentile(lv,70)),np.hanning(int(.16*SR))/np.hanning(int(.16*SR)).sum(),'same');fx*=(1-.45*lv)[:,None]  # effects dip under the voice
fade=np.ones(N);k=int(.6*SR);fade[-k:]=np.linspace(1,0,k)
rms=np.sqrt((vo[vo!=0]**2).mean());sf.write('work/vo.wav',vo/rms*.1,SR,subtype='FLOAT');sf.write('work/fx.wav',fx*.36*fade[:,None],SR,subtype='FLOAT')
subprocess.run("""ffmpeg -v error -y -i work/vo.wav -i work/fx.wav -filter_complex "[0]acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=1.6,aformat=channel_layouts=stereo[v];[v][1]amix=inputs=2:normalize=0,atrim=0:40[m]" -map "[m]" -ar 48000 -c:a pcm_f32le work/premix.wav""",shell=True,check=True)
o=subprocess.run("ffmpeg -hide_banner -i work/premix.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null -",shell=True,capture_output=True,text=True).stderr;m=json.loads(o[o.rindex('{'):])
gain=-14-float(m['input_i']);subprocess.run(f"ffmpeg -v error -y -i work/premix.wav -af volume={gain}dB,alimiter=limit=0.8:level=disabled:attack=2:release=60 -ar 48000 -c:a pcm_s24le work/mix.wav",shell=True,check=True)
print(m['input_i'],m['input_tp'],'gain',round(gain,1))
db=lambda x:round(20*np.log10(np.sqrt((x**2).mean())+1e-9),1);print('voice',db(vo/rms*.1),[(s,db(fx[int(max(0,T(s,0)-.1)*SR):int((T(s+1,0) if s<7 else 40)*SR)]*.36)) for s in range(8)])
