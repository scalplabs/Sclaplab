import numpy as np, numba as nb, gnm as GM
@nb.njit(cache=True)
def rast(uv,tri,S):
    I=-np.ones((S,S),np.int32); B=np.zeros((S,S,3),np.float32)
    for k in range(len(tri)):
        a,b,c=uv[k,0]*S,uv[k,1]*S,uv[k,2]*S
        x0,x1=int(max(min(a[0],b[0],c[0])-1,0)),int(min(max(a[0],b[0],c[0])+2,S)); y0,y1=int(max(min(a[1],b[1],c[1])-1,0)),int(min(max(a[1],b[1],c[1])+2,S)); D=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(D)<1e-9: continue
        for y in range(y0,y1):
            for x in range(x0,x1):
                px,py=x+.5,y+.5; w1=((px-a[0])*(c[1]-a[1])-(c[0]-a[0])*(py-a[1]))/D; w2=((b[0]-a[0])*(py-a[1])-(px-a[0])*(b[1]-a[1]))/D; w0=1-w1-w2; e=-.02
                if w0>=e and w1>=e and w2>=e: I[y,x]=k; B[y,x,0]=w0;B[y,x,1]=w1;B[y,x,2]=w2
    return I,B
ext=GM.G['skin_exterior']>.5; sock=(GM.G['mouth_sock']>.5)
TQ=GM.QF; kq=ext[TQ].all(1); TR=np.concatenate([TQ[kq][:,[0,1,2]],TQ[kq][:,[0,2,3]]]); TU=np.concatenate([GM.QUV[kq][:,[0,1,2]],GM.QUV[kq][:,[0,2,3]]]).copy(); TU[...,1]=1-TU[...,1]
class Map:
    def __init__(s,S): s.S=S; s.I,s.B=rast(TU.astype('f8'),TR,S); s.ok=s.I>=0
    def put(s,v):
        """vertex values -> picture"""
        v=np.asarray(v,'f4'); T=TR[np.maximum(s.I,0)]; r=(v[T]*(s.B if v.ndim==1 else s.B[...,None])).sum(2); r[~s.ok]=0; return r
def fillout(im,ok,n=40):
    from scipy.ndimage import distance_transform_edt
    iy,ix=distance_transform_edt(~ok,return_distances=False,return_indices=True); return im[iy,ix]
