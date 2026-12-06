import numpy as np,json,wave,sys
TL=json.load(open(sys.argv[1]));SR=44100;T=TL['total'];N=int(SR*T);t=np.arange(N)/SR;out=np.zeros(N);rng=np.random.default_rng(7)
def env(a,b,fi=.6,fo=.6):return np.clip(np.minimum((t-a)/fi,(b-t)/fo),0,1)
m=lambda n:440*2**((n-69)/12)
def tone(f,st,d,amp,dec=3,h=(1,.5,.25)):
  s=int(st*SR);n=min(int(d*SR),N-s)
  if n<=0:return
  tt=np.arange(n)/SR;out[s:s+n]+=sum(a*np.sin(2*np.pi*f*(k+1)*tt) for k,a in enumerate(h))*np.exp(-tt*dec)*np.minimum(1,tt/.01)*amp
def noise(st,d,amp,dec):
  s=int(st*SR);n=min(int(d*SR),N-s);tt=np.arange(n)/SR;out[s:s+n]+=rng.uniform(-1,1,n)*np.exp(-tt*dec)*amp
for sc in TL['scenes']:
  a,b,mood=sc['start'],sc['end'],sc['mood'];e=env(a,b)
  if mood not in('intro','warm','happy','freeze'):out+=(np.sin(2*np.pi*m(31)*t)+.4*np.sin(2*np.pi*m(38)*t))*.13*e
  if mood in('tense','angry'):
    x=a;bpm=100 if mood=='tense' else 126
    while x<b:tone(m(31),x,.35,.35,5,(1,.6,.3));x+=60/bpm
  if mood=='angry':out+=np.sin(2*np.pi*m(62)*t)*np.sin(2*np.pi*.5*t)**2*.05*e
  if mood=='night':
    out+=np.sin(2*np.pi*m(50)*t)*.04*e;x=a
    while x<b:tone(m(26),x,1,.3,1.5,(1,.3));x+=2
  if mood=='intro':
    x=a;k=0;bpm=120
    while x<b:
      tone(m(33),x,.3,.4,6,(1,.6,.3)) if k%2==0 else None
      noise(x,.05,.08,60)
      if k%4==2:noise(x,.2,.25,20)
      tone(m([57,60,64,67][k%4]+12),x,.2,.07,8,(1,.2));x+=60/bpm/2;k+=1
  if mood=='warm':
    prog=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]];x=a;k=0
    while x<b:
      for n in prog[k%4]:tone(m(n-12),x,4,.06,.5,(1,.2))
      for j in range(8):tone(m(prog[k%4][j%3]+12),x+j*.5,.4,.04,4,(1,.2))
      x+=4;k+=1
  if mood=='happy':
    x=a;k=0
    while x<b:
      tone(m(45 if (k//8)%2==0 else 43),x,.25,.22,8,(1,.3))
      tone(m([69,72,76,72,74,77,76,72][k%8]),x,.2,.1,10,(1,.2))
      if k%2==0:noise(x,.05,.1,60)
      x+=.25;k+=1
  if mood in('title','outro'):
    for n in(45,52,57):tone(m(n),a+.3,4,.16,.6)
for x,k in TL['sfx']:
  if k=='hit':tone(45,x,1.5,.9,2,(1,.3));noise(x,.3,.3,12)
  elif k=='shutter':
    s=int(x*SR);n=int(2.5*SR);tt=np.arange(n)/SR;out[s:s+n]+=rng.uniform(-1,1,n)*(.5+.5*np.sign(np.sin(2*np.pi*14*tt)))*.18*np.minimum(1,(2.5-tt))
  elif k=='engine':
    s=int(x*SR);n=int(5*SR);tt=np.arange(n)/SR;out[s:s+n]+=((tt*55)%1-.5)*.3*np.minimum(1,(5-tt)/1.5)
  elif k=='scream':
    s=int(x*SR);n=int(1.4*SR);tt=np.arange(n)/SR;f=520-120*tt;ph=np.cumsum(f)/SR;out[s:s+n]+=(np.sin(2*np.pi*ph)+.3*rng.uniform(-1,1,n))*.25*np.minimum(tt/.05,1)*np.exp(-tt*1.2)
  elif k=='slam':tone(60,x,.8,1,6,(1,.5));noise(x,.15,.6,30)
  elif k=='pour':
    s=int(x*SR);n=int(4.5*SR);w=rng.uniform(-1,1,n);w=np.convolve(w,np.ones(30)/30,'same');out[s:s+n]+=w*.6*np.minimum(1,np.arange(n)/SR)*np.minimum(1,(4.5-np.arange(n)/SR))
  elif k=='case':tone(80,x+1.5,.5,.8,10,(1,.4));noise(x+1.5,.1,.4,40)
  elif k=='wind':
    s=int(x*SR);n=int(9*SR);w=np.convolve(rng.uniform(-1,1,n),np.ones(200)/200,'same');out[s:s+n]+=w*1.2*np.sin(np.pi*np.arange(n)/n)
  elif k=='cash':
    for i in range(30):noise(x+rng.uniform(0,2.2),.06,.15,50)
  elif k=='clock':
    for i in range(7):tone(2000,x+i,.05,.08,60,(1,))
  elif k=='door':noise(x,.4,.3,8);tone(90,x+.3,.4,.5,10,(1,))
  elif k=='marker':
    for d in(0,.6):noise(x+d,.5,.12,4)
  elif k=='click':tone(1800,x,.05,.5,80,(1,.5));noise(x,.05,.5,80);tone(900,x+.15,.05,.4,80,(1,))
  elif k=='car':
    s=int(x*SR);n=int(4*SR);tt=np.arange(n)/SR;out[s:s+n]+=(((tt*38)%1-.5)*.35+rng.uniform(-1,1,n)*.05)*np.minimum(1,(4-tt))
  elif k=='clang':tone(880,x,1,.5,4,(1,.7,.5,.3));noise(x,.05,.4,60)
  elif k=='bangs':
    for i in range(10):tone(600+rng.uniform(-100,200),x+i*.35,.3,.3,12,(1,.6,.4))
  elif k=='engines':
    s=int(x*SR);n=min(int(7*SR),N-s);tt=np.arange(n)/SR;out[s:s+n]+=(((tt*52)%1-.5)*.2+((tt*57)%1-.5)*.15)*np.minimum(1,tt/1)*np.minimum(1,(n/SR-tt)/1)
  elif k=='siren':
    s=int(x*SR);n=min(int(5*SR),N-s);tt=np.arange(n)/SR;f=700+250*np.sin(2*np.pi*.8*tt);ph=np.cumsum(f)/SR;out[s:s+n]+=np.sin(2*np.pi*ph)*.07*np.minimum(1,tt/1.5)*np.minimum(1,(n/SR-tt))
  elif k=='skid':
    s=int(x*SR);n=int(1.2*SR);tt=np.arange(n)/SR;out[s:s+n]+=(np.sin(2*np.pi*(1500+300*np.sin(tt*40))*tt)*.15+rng.uniform(-1,1,n)*.1)*np.exp(-tt*1.5)
  elif k=='glass':
    for i in range(12):tone(rng.uniform(2500,5000),x+rng.uniform(0,.3),.2,.12,20,(1,))
    noise(x,.2,.4,25)
  elif k=='gun':tone(55,x,.6,.9,6,(1,.4));noise(x,.6,1,9)
  elif k=='crash':tone(50,x,1.2,1,3,(1,.5));noise(x,1.2,.9,3)
  elif k=='radio':
    s=int(x*SR);n=min(int(5*SR),N-s);out[s:s+n]+=rng.uniform(-1,1,n)*.05*(np.sin(np.arange(n)/SR*30)>0)
  elif k=='cheer':
    for i in range(40):noise(x+rng.uniform(0,1.5),.4,.12,4)
    for i in range(12):tone(rng.uniform(300,700),x+rng.uniform(0,1),.4,.06,4,(1,.5))
  elif k=='laugh':
    for i in range(18):
      st=x+rng.uniform(0,1.6);f=rng.uniform(180,420)
      for j in range(4):tone(f,st+j*.12,.09,.08,12,(1,.6,.3))
  elif k=='boots':
    for i in range(6):tone(70,x+i*.9,.2,.8,18,(1,.5));noise(x+i*.9,.06,.3,50)
  elif k=='needle':
    s=int(x*SR);n=int(.5*SR);tt=np.arange(n)/SR;f=1200*np.exp(-tt*6);ph=np.cumsum(f)/SR;out[s:s+n]+=np.sin(2*np.pi*ph)*.3*np.exp(-tt*3)+rng.uniform(-1,1,n)*.15*np.exp(-tt*8)
    out[s+n:min(N,s+int(5*SR))]*=0.15
  elif k=='sigh':noise(x,1.2,.15,1.5)
  elif k=='tick':tone(1200,x,.1,.12,40,(1,))
out=np.tanh(out*1.1);out*=np.clip(np.minimum(t/.8,(T-t)/2),0,1);out/=np.abs(out).max()*1.15
w=wave.open(sys.argv[2],'w');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((out*32767).astype('<i2').tobytes())
