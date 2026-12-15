# extra synthesized SFX for EP14 (stamp thump, shutter click) -- replaces broken library files
import numpy as np,wave,os
H=os.path.dirname(os.path.abspath(__file__));SR=48000;rng=np.random.default_rng(7)
def w(n,x):
    x=np.clip(x/np.abs(x).max()*.9,-1,1);d=(x*32767).astype('<i2')
    with wave.open(os.path.join(H,'sfx',n+'.wav'),'wb') as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(SR);f.writeframes(d.tobytes())
t=np.arange(int(SR*.6))/SR
w('stamp',np.sin(2*np.pi*(70+90*np.exp(-t*30))*t)*np.exp(-t*14)+rng.normal(0,1,t.size)*np.exp(-t*90)*.6)
t=np.arange(int(SR*.25))/SR;n=rng.normal(0,1,t.size)
w('shutter',n*np.exp(-t*160)+np.roll(n,1)*np.where(t>.07,np.exp(-(t-.07)*120),0)*.8)
