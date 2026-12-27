# hand made sound effects (no samples): coin, lever, drip, flap, wind, thud, shutter, chime, switch, slide
import numpy as np,wave,os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'fx');os.makedirs(D,exist_ok=True);R=48000;rng=np.random.default_rng(5)
t=lambda d:np.arange(int(R*d))/R
def bp(x,a,b):
    F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/R);F*=1/(1+(a/np.maximum(f,1))**6)*1/(1+(f/b)**6);return np.fft.irfft(F,len(x))
def nz(d,a,b):return bp(rng.standard_normal(int(R*d)),a,b)
def w(n,x,p=.8):
    x=np.asarray(x);x=x/np.abs(x).max()*p;k=int(R*.004);x[-k:]*=np.linspace(1,0,k)
    with wave.open(f'{D}/{n}.wav','w') as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(R);f.writeframes((x*32767).astype('<i2').tobytes())
def modes(d,L):T=t(d);return sum(a*np.sin(2*np.pi*f*T+i)*np.exp(-T*k) for i,(f,a,k) in enumerate(L))
def put(d,L):
    o=np.zeros(int(R*d))
    for s,x,v in L:
        i=int(s*R);n=min(len(x),len(o)-i);o[i:i+n]+=x[:n]*v
    return o
coin=lambda k=1:modes(.7,[(3150*k,1,9),(5230*k,.7,12),(7480*k,.5,16),(9900*k,.3,22)])
w('coin',coin());w('coins',put(1.8,[(rng.uniform(0,1.1),coin(rng.uniform(.85,1.2)),rng.uniform(.3,1)) for _ in range(26)]))
cl=lambda:nz(.05,900,5200)*np.exp(-t(.05)*90)
w('flap',put(.12,[(0,cl(),1),(.028,cl(),.5)]))
w('flaps',put(1.1,[(i*.052+rng.uniform(0,.012),cl(),rng.uniform(.5,1)) for i in range(18)]))
w('lever',put(.5,[(0,modes(.4,[(140,1,16),(233,.7,20),(610,.4,34),(1480,.25,50)]),1),(0,nz(.05,300,3000)*np.exp(-t(.05)*70),.9),(.09,cl(),.4)]))
T=t(.28);w('drip',np.sin(2*np.pi*np.cumsum(620+1500*T/.28*np.exp(-T*4))/R)*np.exp(-T*19))
T=t(.7);w('thud',np.sin(2*np.pi*np.cumsum(46+70*np.exp(-T*26))/R)*np.exp(-T*8)+.18*nz(.7,80,700)*np.exp(-T*24))
T=t(3.2);w('wind',nz(3.2,120,620)*(.55+.45*np.sin(2*np.pi*.4*T+1))*np.minimum(1,np.minimum(T/.7,(3.2-T)/.9)))
w('shutter',put(1.6,[(x,put(.12,[(0,nz(.03,1500,9000)*np.exp(-t(.03)*150),1),(.05,nz(.03,1200,7000)*np.exp(-t(.03)*150),.7)]),v) for x,v in [(0,1),(.14,.6),(.33,.9),(.41,.5),(.66,.8),(.93,.6),(1.2,.7)]]))
w('chime',put(1.6,[(0,modes(1.1,[(740,1,4),(1480,.3,7),(2220,.12,9)]),1),(.32,modes(1.2,[(587,1,3.5),(1174,.3,6),(1761,.1,9)]),1)]))
w('switch',put(.09,[(0,nz(.02,1800,8000)*np.exp(-t(.02)*220),1),(.022,modes(.05,[(980,1,90),(2300,.5,110)]),.5)]))
T=t(.55);w('slide',nz(.55,500,2800)*np.sin(np.pi*T/.55)**1.4)
T=t(2.2);w('bubbles',put(2.2,[(rng.uniform(0,1.9),np.sin(2*np.pi*np.cumsum(rng.uniform(400,900)*(1+3*t(.07)/.07))/R)*np.exp(-t(.07)*40),rng.uniform(.3,1)) for _ in range(18)]))
T=t(3.0);w('tension',(np.sin(2*np.pi*55*T)+.6*np.sin(2*np.pi*58.3*T)+.3*np.sin(2*np.pi*110.4*T))*np.sin(np.pi*T/3))
w('steps',put(2.6,[(i*.21+rng.uniform(0,.05),nz(.09,120,1500)*np.exp(-t(.09)*55),rng.uniform(.4,1)) for i in range(12)]))
w('stamp',put(.4,[(0,modes(.3,[(95,1,20),(180,.6,30)]),1),(0,nz(.06,200,2500)*np.exp(-t(.06)*60),.8)]))

T=t(3.5);w('rain',nz(3.5,1200,9000)*np.minimum(1,np.minimum(T/.5,(3.5-T)/.8)))
w('applause',put(2.6,[(rng.uniform(0,2.3),nz(.03,700,4200)*np.exp(-t(.03)*110),rng.uniform(.2,1)*(1-abs(rng.uniform(0,1)-.5))) for _ in range(420)]))
T=t(.9);w('creak',sum(np.sign(np.sin(2*np.pi*np.cumsum(60+30*np.sin(3*T+i))/R))*.3 for i in range(2))*nz(.9,300,2200)*np.sin(np.pi*T/.9))
for n,f in zip(['p1','p2','p3','p4','p5','p6'],[261.6,293.7,329.6,392.0,440.0,523.3]):w(n,modes(2.4,[(f,1,2.2),(2*f,.45,3.2),(3*f,.2,4.6),(4.02*f,.1,6)])*np.minimum(1,t(2.4)/.004))
T=t(2.2);w('horn',sum(np.sin(2*np.pi*f*T)*a for f,a in [(98,1),(147,.6),(196,.5),(294,.2)])*np.minimum(1,np.minimum(T/.15,(2.2-T)/.7)))
T=t(.5);w('buzz',np.sign(np.sin(2*np.pi*100*T))*nz(.5,800,6000)*(np.sin(2*np.pi*9*T)>.1)*np.exp(-T*3))
T=t(.12);w('beep',np.sin(2*np.pi*1980*T)*np.minimum(1,(.12-T)/.02))
w('bell',put(1.2,[(x,modes(.8,[(2640,1,6),(3990,.6,8),(6100,.3,12)]),v) for x,v in [(0,1),(.12,.8),(.24,.6)]]))
B=[]
for x in [0,.18,.33,1.1,1.25,1.9]:
    T=t(.10);B.append((x,np.sin(2*np.pi*np.cumsum(3300+900*np.sin(2*np.pi*14*T))/R)*np.sin(np.pi*T/.1),rng.uniform(.4,1)))
w('birds',put(2.4,B))
print(sorted(os.listdir(D)))
