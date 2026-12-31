"""demo2.py in.glb out.glb : tiled walk/run (A,B) and moving clips with cloth shapes"""
import sys; sys.path.insert(0,'/home/user/sclaplab/kuro-assets/src')
from glbrig import Glb; import numpy as np
from demo import dense
g=Glb(sys.argv[1]); fps=30
def make(src,dst,T,speed=0,loop=True,t0=0):
    c=g.clip(src); L=max(v[0][-1] for v in c.values()); n=int(T*fps)+1; tt=np.arange(n)/fps+t0; tq=tt%L if loop else np.minimum(tt,L); ch=[]; sm=[]; ti=g._add((np.arange(n)/fps).reshape(-1,1),'SCALAR')
    for (b,p),(ts,v,_) in c.items():
        if p=='weights': K=len(v)//len(ts); v=v.reshape(len(ts),K)
        v=v.copy()
        if p=='rotation':
            for i in range(1,len(v)):
                if v[i]@v[i-1]<0: v[i]=-v[i]
        x=np.stack([np.interp(tq,ts,v[:,i]) for i in range(v.shape[1])],1)
        if p=='rotation': x/=np.linalg.norm(x,axis=1,keepdims=True)
        if b=='hips' and p=='translation': x[:,2]+=np.arange(n)/fps*speed
        sm.append({'input':ti,'output':g._add(x.reshape(-1,1) if p=='weights' else x,{'rotation':'VEC4','weights':'SCALAR'}.get(p,'VEC3')),'interpolation':'LINEAR'}); ch.append({'sampler':len(sm)-1,'target':{'node':g.idx[b],'path':p}})
    g.g['animations'].append({'name':dst,'samplers':sm,'channels':ch})
sp={a['name']:a.get('extras',{}).get('speed_mps',0) for a in g.g['animations']}; have=set(sp)
for d,s,T,t0,lp in (('A','walk_real',4.5,0,1),('B','run_real',3,0,1),('D','walk_turn',6.4,0,0),('E','run_turn',4.35,.35,0),('F','jump_real',2.6,1.1,0),('G','pick_up',3.1,0,0)):
    if s in have: make(s,d,T,sp[s] if lp else 0,bool(lp),t0)
g.g['animations']=[a for a in g.g['animations'] if len(a['name'])==1 or a['name']=='_range']; g.save(sys.argv[2])
