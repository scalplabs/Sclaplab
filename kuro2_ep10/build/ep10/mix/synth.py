import numpy as np,wave,os
SR=48000;H=os.path.dirname(os.path.abspath(__file__))
def save(n,x):x=np.clip(x/np.max(np.abs(x))*.9,-1,1);w=wave.open(os.path.join(H,'sfx',n+'.wav'),'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype(np.int16).tobytes());w.close()
r=np.random.default_rng(3)
# phone keyboard taps ~9/s
x=np.zeros(int(SR*3.2));t=0.05
while t<3.1:
  n=int(SR*.035);e=np.exp(-np.linspace(0,1,n)*30);c=r.standard_normal(n)*e;c=np.convolve(c,np.ones(6)/6,'same')+np.sin(2*np.pi*(1800+r.random()*500)*np.arange(n)/SR)*e*.4
  i=int(t*SR);x[i:i+n]+=c*(.6+.4*r.random());t+=.085+r.random()*.06
save('typing',x)
# campfire crackle: brown-ish roar + random pops
n=int(SR*14);b=np.cumsum(r.standard_normal(n));b-=np.convolve(b,np.ones(4000)/4000,'same');b/=np.max(np.abs(b));x=b*.25
for _ in range(260):
  i=r.integers(0,n-3000);m=r.integers(200,1600);e=np.exp(-np.linspace(0,1,m)*(8+r.random()*20));x[i:i+m]+=r.standard_normal(m)*e*(.2+r.random()*.8)
save('crackle',x)
# brass scale clink + creak
n=int(SR*2.2);tt=np.arange(n)/SR;x=sum(a*np.sin(2*np.pi*f*tt)*np.exp(-tt*d) for f,a,d in [(2350,1,3),(3910,.6,4),(5480,.35,6),(1210,.4,2.5)])
cr=np.sin(2*np.pi*(90+40*np.sin(2*np.pi*3*tt))*tt)*np.exp(-((tt-.6)/.35)**2)*.25*(1+.5*r.standard_normal(n))
save('clink',x+cr)
print('ok')
