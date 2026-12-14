import numpy as np,wave,os
SR=48000;H=os.path.dirname(os.path.abspath(__file__))
def save(n,x):x=np.clip(x/np.max(np.abs(x))*.9,-1,1);w=wave.open(os.path.join(H,'sfx',n+'.wav'),'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype(np.int16).tobytes());w.close()
r=np.random.default_rng(12)
def hp(x,k=30):return x-np.convolve(x,np.ones(k)/k,'same')
# string snaps: plucked twang + click, x5 staggered
n=int(SR*1.4);x=np.zeros(n)
for j in range(5):
  i=int((j*.06+r.random()*.03)*SR);m=int(SR*.9);tt=np.arange(m)/SR;f=420+r.random()*380
  tw=np.sin(2*np.pi*f*tt*(1-.15*tt))*np.exp(-tt*9)+.3*np.sin(2*np.pi*2.01*f*tt)*np.exp(-tt*14)
  ck=np.zeros(m);ck[:200]=r.standard_normal(200)*np.exp(-np.arange(200)/30)*2
  x[i:i+m]+=(tw*.6+ck)
save('snap',x)
# wooden clatter: several knocks
n=int(SR*1.6);x=np.zeros(n)
for k,t0 in enumerate([0,.09,.21,.28,.45,.62,.8]):
  m=int(SR*.25);tt=np.arange(m)/SR;f=280+r.random()*500
  kn=(np.sin(2*np.pi*f*tt)+.5*np.sin(2*np.pi*f*2.7*tt))*np.exp(-tt*(28+r.random()*20))+hp(r.standard_normal(m))*np.exp(-tt*80)*.5
  i=int(t0*SR);x[i:i+m]+=kn*(1-.1*k)
save('clatter',x)
# plank: short swish + wood thud
n=int(SR*1.3);tt=np.arange(n)/SR;x=np.zeros(n)
sw=hp(r.standard_normal(int(SR*.5)),8)*np.sin(np.pi*np.linspace(0,1,int(SR*.5)))**2*.25;x[:len(sw)]+=sw
m=int(SR*.6);t2=np.arange(m)/SR;th=(np.sin(2*np.pi*110*t2)+.6*np.sin(2*np.pi*240*t2))*np.exp(-t2*14)+hp(r.standard_normal(m))*np.exp(-t2*60)*.6
i=int(.55*SR);x[i:i+m]+=th;i=int(.78*SR);x[i:i+int(SR*.4)]+=th[:int(SR*.4)]*.35
save('plank',x)
# pen scratch on paper
n=int(SR*3.2);tt=np.arange(n)/SR;b=hp(r.standard_normal(n),6);env=(.5+.5*np.sin(2*np.pi*3.1*tt+np.sin(2*np.pi*.7*tt)))**2*(r.random(n)>.002)
x=b*env*.5
save('pen',x)
# backspace taps (slower, lower)
x=np.zeros(int(SR*1.3));t=.02
while t<1.2:
  m=int(SR*.03);e=np.exp(-np.linspace(0,1,m)*30);c=np.convolve(r.standard_normal(m)*e,np.ones(8)/8,'same')+np.sin(2*np.pi*1200*np.arange(m)/SR)*e*.4
  i=int(t*SR);x[i:i+m]+=c;t+=.07+r.random()*.02
save('backspace',x)
print('ok')
# low room tone: brown hum + faint fridge buzz
n=int(SR*12);b=np.cumsum(r.standard_normal(n));b-=np.convolve(b,np.ones(6000)/6000,'same');tt=np.arange(n)/SR
save('roomtone',b/np.max(np.abs(b))+.08*np.sin(2*np.pi*60*tt)+.04*np.sin(2*np.pi*120*tt))
