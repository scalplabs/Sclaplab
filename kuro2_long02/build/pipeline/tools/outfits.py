"""Recolor clothing in RenderPeople texture atlases (skin & hair kept). usage: python3 -I outfits.py skfdir outdir"""
import sys,json,struct,io,numpy as np
from PIL import Image
src,out=sys.argv[1],sys.argv[2]
H=lambda h:np.array([int(h[i:i+2],16) for i in (1,3,5)],np.float32)/255
V={ # model: [(name, dark, mid, light)]  None = keep
 'eric':[('a',None,None,None),('b','#1f2a44','#3a4a6a','#b9cfe8'),('c','#5a4632','#8a6e4e','#efe6d2'),('d','#6b6e73','#8c9096','#e8c4cc'),('e','#3e4630','#66704e','#f2f2ee')],
 'nathan':[('a',None,None,None),('b','#1b1b1d','#2b2b2e','#f4f4f2'),('c','#7a6a4e','#a08c66','#2c3550'),('d','#4a4d52','#6f7378','#d9b54a')],
 'carla':[('a',None,None,None),('b','#1c2338','#2d3a5c','#c9cfdb'),('c','#4a3b2f','#6e5a48','#d8c9b0')],
 'claudia':[('a',None,None,None),('b','#22304f','#3c4c70','#c7dcef'),('c','#3b3b3b','#6a6a6a','#f0d9d2')],
 'sophia':[('a',None,None,None),('b','#2a2a2c','#454548','#9fd1c8'),('c','#6d5a44','#8f7a60','#e9e3d6')],
}
for n,vs in V.items():
    b=open(f'{src}/{n}.glb','rb').read();L=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+L]);bo=20+L+8
    ti=j['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index'];im=j['textures'][ti]['source'];bv=j['bufferViews'][j['images'][im]['bufferView']]
    I=np.asarray(Image.open(io.BytesIO(b[bo+bv.get('byteOffset',0):bo+bv.get('byteOffset',0)+bv['byteLength']])).convert('RGB'),np.float32)/255
    mx,mn=I.max(2),I.min(2);s=np.where(mx>0,(mx-mn)/np.maximum(mx,1e-6),0);r,g,bb=I[...,0],I[...,1],I[...,2]
    hue=np.degrees(np.arctan2(np.sqrt(3)*(g-bb),2*r-g-bb))%360
    skin=((hue<55)|(hue>340))&(s>.16)&(mx>.12)          # skin, lips, warm hair, shoes leather
    Lm=I@np.array([.299,.587,.114],np.float32)
    cls=[(Lm<.28),(Lm>=.28)&(Lm<.52),(Lm>=.52)]
    for name,*cols in vs:
        O=I.copy()
        for k,c in enumerate(cols):
            if c is None:continue
            m=cls[k]&~skin;ref=np.median(Lm[m]) if m.any() else .5
            T=H(c)[None,None,:]*np.clip(Lm/ref,0,2.2)[...,None]
            w=np.clip((s-.16)/.08,0,1);w=np.where(skin,0,1)[...,None]
            O=np.where(m[...,None],np.clip(T,0,1)*w+I*(1-w),O)
        Image.fromarray((O*255).astype(np.uint8)).save(f'{out}/{n}_{name}.jpg',quality=92)
    print(n,len(vs),'skin%',round(skin.mean()*100,1))
