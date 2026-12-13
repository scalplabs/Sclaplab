import numpy as np,wave,os
SR=48000;H=os.path.dirname(os.path.abspath(__file__))
def save(n,x):x=np.clip(x/np.max(np.abs(x))*.9,-1,1);w=wave.open(os.path.join(H,'sfx',n+'.wav'),'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype(np.int16).tobytes());w.close()
r=np.random.default_rng(11)
def hp(x,k=30):return x-np.convolve(x,np.ones(k)/k,'same')
# paper crack: short dry snaps
n=int(SR*.7);x=np.zeros(n)
for j,t0 in enumerate([0,.05,.11,.2]):
  m=int(SR*(.03+.02*r.random()));i=int(t0*SR);e=np.exp(-np.linspace(0,1,m)*12);x[i:i+m]+=hp(r.standard_normal(m))*e*(1-.18*j)
save('crack',x)
# sticker peel / paper tear: rising crackly noise burst
n=int(SR*.9);tt=np.arange(n)/SR;env=np.sin(np.pi*np.clip(tt/.75,0,1))**.6;g=(r.random(n)<.08)*r.standard_normal(n)
x=hp(r.standard_normal(n)*.35+np.convolve(g,np.ones(20)/4,'same'),12)*env
save('peel',x)
# bird chirps: FM sweeps in phrases
n=int(SR*9);x=np.zeros(n)
t=.2
while t<8.6:
  for k in range(r.integers(2,5)):
    d=.05+.05*r.random();m=int(SR*d);ts=np.arange(m)/SR;f0=3200+1800*r.random();sw=(r.random()-.3)*3000
    ph=2*np.pi*np.cumsum(f0+sw*ts/d+400*np.sin(2*np.pi*35*ts))/SR;e=np.sin(np.pi*ts/d)**2
    i=int((t+k*.09)*SR);
    if i+m<n:x[i:i+m]+=np.sin(ph)*e*(.4+.6*r.random())
  t+=.5+r.random()*1.1
save('birds',x)
# soft wind for winter
n=int(SR*6);b=np.cumsum(r.standard_normal(n));b-=np.convolve(b,np.ones(8000)/8000,'same');tt=np.arange(n)/SR
save('wind',b*(0.6+.4*np.sin(2*np.pi*.25*tt)))
print('ok')
