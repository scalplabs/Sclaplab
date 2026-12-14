import numpy as np,wave,os
SR=48000;H=os.path.dirname(os.path.abspath(__file__))
def save(n,x):x=np.clip(x/np.max(np.abs(x))*.9,-1,1);w=wave.open(os.path.join(H,'sfx',n+'.wav'),'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype(np.int16).tobytes());w.close()
r=np.random.default_rng(13)
def hp(x,k=30):return x-np.convolve(x,np.ones(k)/k,'same')
# split-flap rattle: dense plastic clicks thinning out
n=int(SR*2.2);x=np.zeros(n);t=0
while t<2.1:
  m=int(SR*.012);e=np.exp(-np.linspace(0,1,m)*18);c=hp(r.standard_normal(m),4)*e+np.sin(2*np.pi*(2200+r.random()*900)*np.arange(m)/SR)*e*.5
  i=int(t*SR);x[i:i+m]+=c*(1-.35*t/2.1);t+=.012+.05*(t/2.1)**2*r.random()+r.random()*.01
save('flap',x)
# footsteps of a crowd (soft, many)
n=int(SR*12);x=np.zeros(n)
for k in range(260):
  m=int(SR*.08);tt=np.arange(m)/SR;s=(hp(r.standard_normal(m),10)*np.exp(-tt*55)+np.sin(2*np.pi*(90+r.random()*60)*tt)*np.exp(-tt*40)*.8)
  i=int(r.random()*(n-m));x[i:i+m]+=s*(.4+.6*r.random())
save('steps',x)
# watch tick: tiny bright tick every second
n=int(SR*6);x=np.zeros(n)
for k in range(6):
  m=int(SR*.02);tt=np.arange(m)/SR;s=np.sin(2*np.pi*4200*tt)*np.exp(-tt*400)+hp(r.standard_normal(m),3)*np.exp(-tt*600)*.4
  i=int(k*SR);x[i:i+m]+=s
save('wtick',x)
print('ok')
