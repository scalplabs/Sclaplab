import sys; sys.path.insert(0,'/home/user/work/act')
from hand import *
TK=['thumb_x','thumb_y','thumb_z','thumb_2','thumb_3']
def fist_thumb(H, base, on=('index','middle'), mixw=(.25,.75)):
    """thumb laid across the bent fingers"""
    A,t=H.place(base); p=lambda n:(A[H.bn.index(n)]@H.P[n]+t[H.bn.index(n)]); T=0; N=0
    for f,w in zip(on,mixw):
        a,b=p(f'f_{f}2.{H.sd}'),p(f'f_{f}3.{H.sd}'); j=H.bn.index(f'f_{f}2.{H.sd}'); d=nrm(b-a); fl=nrm(np.cross(A[j]@H.ax[f],d)); T=T+w*(a*.0+b*1.); N=N-w*fl
    N=nrm(N); r=np.linalg.norm(H.P[f'f_index2.{H.sd}']-H.P[f'f_index3.{H.sd}'])*.27; lo=np.array([-50,-60,-70,-5,-5.]); hi=np.array([80,80,70,62,82.]); th=np.where(np.isin(H.dom,[14,15]))[0]; fg=np.where(np.isin(H.dom,[2,3,5,6]))[0]; VF=H.verts(base,fg); from scipy.spatial import cKDTree; tr=cKDTree(VF)
    def f(x):
        a={**base,**dict(zip(TK,x))}; c,n,dr=H.pads(a)['thumb']; V=H.verts(a,th); d,_i=tr.query(V); over=np.minimum((V-T)@N-r*.9,0); near=d<.012; return np.r_[(c-T-N*(r+.0015))*480, max(.45+n@N,0)*2, max(.62+dr@H.side,0)*7, over*near*160, (x-[40,0,-15,40,48])*.02]
    s=min((least_squares(f,np.array(z,float),bounds=(lo,hi),x_scale=np.full(5,20.),max_nfev=60) for z in ([38,0,-20,40,50],[45,0,0,45,55],[60,-20,40,40,40],[60,20,-40,50,50],[70,40,50,50,60],[60,-40,-40,40,60])),key=lambda q:q.cost); a={**base,**dict(zip(TK,s.x))}; print('fist thumb',s.x.round(),'cost',round(s.cost,1),'off mm',round(np.linalg.norm(H.pads(a)['thumb'][0]-T-N*(r+.0015))*1000,1)); return a
if __name__=='__main__':
    import pickle, hview; from grip import handF; from PIL import Image
    from warm import FIST
    d=pickle.load(open('/home/user/work/o/hand_ajeossi.pkl','rb')); H=Hand(d['names'],d['P'],d['T'],d['B'],d['Wt'],'R'); a=fist_thumb(H,FIST); F=handF(d,H); c=H.o+H.f*.07; hview.view([(H.verts(a),F,(.8,.55,.42))],[(H.palm,H.f,c,.2),(H.side,H.f,c,.2),(H.f*.6+H.palm,H.side,c,.2),(-H.palm,H.f,c,.2)],'/home/user/work/o/fist.png',330,8)
