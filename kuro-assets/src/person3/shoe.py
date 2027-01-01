"""plain sneakers: paints the stripes, logos and green parts out of the shoe picture"""
import numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter as gf, binary_dilation as bd
def plain(src,out):
    a=np.asarray(Image.open(src).convert('RGB')).astype('f4'); k=1024/900; L=a.mean(2); m=np.zeros(L.shape,bool); bx=lambda x0,x1,y0,y1: (slice(int(y0*k),int(y1*k)),slice(int(x0*k),int(x1*k)))
    for b in (bx(196,342,468,648),bx(526,708,484,640)): m[b]=L[b]<95
    b=bx(340,395,535,645); m[b]|=(L[b]<110); b=bx(480,545,515,650); m[b]|=(L[b]<110); m=bd(m,iterations=5); w=(~m)*(L>130)*1.; f=np.stack([gf(a[...,c]*w,9) for c in range(3)],-1)/np.maximum(gf(w,9),1e-4)[...,None]; r=np.random.default_rng(1); f+=gf(r.normal(0,1,L.shape),1.2)[...,None]*9; s=gf(m.astype('f4'),1.5)[...,None]; a=a*(1-s)+f*s
    g=(a[...,1]>a[...,0]*1.18)&(a[...,1]>a[...,2]*1.12); g=gf(bd(g,iterations=3).astype('f4'),1.)[...,None]; y=np.arange(1024)[:,None,None]<300*k; gr=a.mean(2,keepdims=True); a=a*(1-g)+np.where(y,gr*.45,np.minimum(gr*1.55,205))*np.array([1,.985,.96])*g; b=bx(236,290,132,196); a[b]=np.median(a[b],axis=(0,1))+r.normal(0,2,a[b].shape); Image.fromarray(a.clip(0,255).astype('u1')).save(out,quality=95)
if __name__=='__main__': import sys; plain(sys.argv[1],sys.argv[2])
