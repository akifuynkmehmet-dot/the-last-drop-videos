import numpy as np,json,wave,sys
TL=json.load(open(sys.argv[1]));SR=44100;T=TL['total'];N=int(SR*T);t=np.arange(N)/SR;out=np.zeros(N)
rng=np.random.default_rng(3)
def env(a,b,fi=.5,fo=.5):return np.clip(np.minimum((t-a)/fi,(b-t)/fo),0,1)
m=lambda n:440*2**((n-69)/12)
def tone(f,st,d,amp,dec=3,h=(1,.5,.25)):
  s=int(st*SR);n=int(d*SR);n=min(n,N-s)
  if n<=0:return
  tt=np.arange(n)/SR;w=sum(a*np.sin(2*np.pi*f*(k+1)*tt) for k,a in enumerate(h))
  out[s:s+n]+=w*np.exp(-tt*dec)*np.minimum(1,tt/.01)*amp
for sc in TL['scenes']:
  a,b,mood=sc['start'],sc['end'],sc['mood']
  if mood in('title','calm','build','tense','action','outro'):
    # dark drone
    out+= (np.sin(2*np.pi*m(33)*t)+.5*np.sin(2*np.pi*m(40)*t))*.12*env(a,b,1,1)
  if mood=='radio':
    bpm=120;beat=60/bpm;k=0;x=a
    while x<b:
      tone(m(45 if (k//4)%2==0 else 43),x,.25,.25,8,(1,.3));
      tone(m([69,72,76,72,74,77,76,72][k%8]),x,.2,.12,10,(1,.2));
      if k%2==0: s=int(x*SR);n=int(.05*SR);out[s:s+n]+=rng.uniform(-1,1,n)*.12*np.exp(-np.arange(n)/400)
      x+=beat/2;k+=1
  if mood in('build','tense','action'):
    bpm=140 if mood=='action' else 110;x=a
    while x<b:tone(m(33),x,.3,.35,6,(1,.6,.3));x+=60/bpm
  if mood in('build','action','outro'):
    # engines: noisy low saw
    eng=((t*58)%1-.5)*.18+((t*61)%1-.5)*.15
    out+=eng*env(a,b,1.5,.8)*(.6 if mood!='build' else np.clip((t-a-2)/6,0,1))
  if mood=='title' or mood=='outro':
    for n in(45,52,57):tone(m(n),a+.5,4,.18,.6)
for x,k in TL['sfx']:
  s=int(x*SR)
  if k=='gun':
    n=int(.7*SR);tt=np.arange(n)/SR;out[s:s+n]+=(rng.uniform(-1,1,n)*np.exp(-tt*9)+np.sin(2*np.pi*60*tt)*np.exp(-tt*6))*1.2
  elif k=='hit':
    n=int(1.5*SR);tt=np.arange(n)/SR;out[s:s+n]+=np.sin(2*np.pi*45*tt*(1-tt*.2))*np.exp(-tt*2)*.9+rng.uniform(-1,1,n)*np.exp(-tt*12)*.3
  elif k=='rack':
    for d in(0,.18):
      n=int(.08*SR);out[s+int(d*SR):s+int(d*SR)+n]+=rng.uniform(-1,1,n)*np.exp(-np.arange(n)/300)*.7
  elif k=='knock':
    for d in(0,.5):
      n=int(.15*SR);tt=np.arange(n)/SR;out[s+int(d*SR):s+int(d*SR)+n]+=np.sin(2*np.pi*120*tt)*np.exp(-tt*30)*.7
  elif k in('bikes','rev'):
    n=int(4*SR);tt=np.arange(n)/SR;f=70+60*np.minimum(tt/2,1);ph=np.cumsum(f)/SR
    out[s:s+n]+=((ph%1)-.5)*.5*np.minimum(tt/1.5,1)*np.minimum(1,(4-tt)/1)
out=np.tanh(out*1.1);out*=np.clip(np.minimum(t/1,(T-t)/2.5),0,1);out/=np.abs(out).max()*1.15
w=wave.open(sys.argv[2],'w');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((out*32767).astype('<i2').tobytes())
