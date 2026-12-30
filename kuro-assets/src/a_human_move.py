"""Give a KURO human (MakeHuman-based ka_human_hq_*.glb) recorded walking, running and moving clips.
python3 a_human_move.py IN.glb OUT.glb [clip,clip]     meshes, textures and the old clips stay; new clips are added.
Needs numpy, scipy, h5py and the CMU motion file (CMU_H5, CMU_XML; see MOVE_README.md)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mocap_retarget import *
SRC,OUT=sys.argv[1:3]; only=sys.argv[3].split(',') if len(sys.argv)>3 else None
g=Glb(SRC); rig=Rig(g)
def fmt(q): return {k:{a:float(b) for a,b in v.items()} for k,v in q.items()}
def fix_welt(g):
    '''the breast-pocket welt of the suit has one end that shoots 14 cm out of the chest: lay it back on the jacket'''
    if 'breast_welt' not in g.idx: return
    a=g.g['meshes'][g.N[g.idx['breast_welt']]['mesh']]['primitives'][0]['attributes']['POSITION']; ac=g.g['accessors'][a]; bv=g.g['bufferViews'][ac['bufferView']]; P=g.acc(a).copy(); return P,ac,bv
P,ac,bv=fix_welt(g) or (None,)*3
if P is not None:
    m=P[:,2]>.12; c=np.polyfit(P[~m][:,0],P[~m][:,2],2); front=P[m]; P[m,2]=np.minimum(np.polyval(c,np.maximum(P[m,0],.062)),.082)+ (front[:,2]-np.median(front[:,2])); P[m,0]=np.maximum(P[m,0],.058+ (P[m,0]-.043)*.2)
    o=bv.get('byteOffset',0)+ac.get('byteOffset',0); g.bin[o:o+P.size*4]=P.astype(np.float32).tobytes(); ac['min']=[float(x) for x in P.min(0)]; ac['max']=[float(x) for x in P.max(0)]

def fix_skirt(g, gain=.85):
    '''the jacket hung mostly from the hips, so a raised thigh came through it: below the waist let it ride on the trousers'''
    from scipy.spatial import cKDTree
    at=lambda n: g.g['meshes'][g.N[g.idx[n]]['mesh']]['primitives'][0]['attributes']
    if 'jacket_skirt' not in g.idx: return
    nj=len(g.g['skins'][0]['joints'])
    def dense(a):
        J=g.acc(a['JOINTS_0']).astype(int); Wt=g.acc(a['WEIGHTS_0']); D=np.zeros((len(J),nj)); np.add.at(D,(np.arange(len(J))[:,None],J),Wt); return D
    T=at('chinos'); PT=g.acc(T['POSITION']); DT=dense(T); tr=cKDTree(PT)
    for n in g.idx:
        if not (n=='jacket_skirt' or n.startswith(('hip_flap','hip_welt','front_edge','jbutton'))): continue
        a=at(n); P=g.acc(a['POSITION']); D=dense(a); y=P[:,1]
        if n.startswith('jbutton'): y=np.full(len(y),y.mean())
        t=sm01((.985-y)/.13)[:,None]*gain; d,ix=tr.query(P,k=24); w=1/(d+.01)**2; w/=w.sum(1,keepdims=True)
        D=D*(1-t)+t*(DT[ix]*w[:,:,None]).sum(1); o=np.argsort(-D,1)[:,:4]; Wn=np.take_along_axis(D,o,1); Wn/=Wn.sum(1,keepdims=True)
        for key,arr in (('JOINTS_0',o),('WEIGHTS_0',Wn)):
            ac=g.g['accessors'][a[key]]; bv=g.g['bufferViews'][ac['bufferView']]; assert not bv.get('byteStride'); dt={5126:np.float32,5123:np.uint16,5121:np.uint8}[ac['componentType']]
            x=arr.astype(dt).tobytes(); s=bv.get('byteOffset',0)+ac.get('byteOffset',0); g.bin[s:s+len(x)]=x
fix_skirt(g)
def fix_hair(g):
    '''the scalp slid through the hair when the neck bent: let the hair follow the skin under it'''
    from scipy.spatial import cKDTree
    prim=lambda n: g.g['meshes'][g.N[g.idx[n]]['mesh']]['primitives'][0]['attributes']
    def put(i,arr):
        ac=g.g['accessors'][i]; bv=g.g['bufferViews'][ac['bufferView']]; assert not bv.get('byteStride'); dt={5126:np.float32,5123:np.uint16,5121:np.uint8}[ac['componentType']]
        x=np.asarray(arr).astype(dt).tobytes(); s=bv.get('byteOffset',0)+ac.get('byteOffset',0); g.bin[s:s+len(x)]=x
    nj=len(g.g['skins'][0]['joints'])
    def dense(a):
        J=g.acc(a['JOINTS_0']).astype(int); Wt=g.acc(a['WEIGHTS_0']); D=np.zeros((len(J),nj)); np.add.at(D,(np.arange(len(J))[:,None],J),Wt); return D
    if 'hair_cap' in g.idx:
        a=prim('mh_body'); PB=g.acc(a['POSITION']); tr=cKDTree(PB); DB=dense(a)
        for n in ('hair_cap','hair_cards'):
            if n not in g.idx: continue
            h=prim(n); d,ix=tr.query(g.acc(h['POSITION']),k=6); w=1/(d+.003)**2; w/=w.sum(1,keepdims=True); D=(DB[ix]*w[:,:,None]).sum(1)
            o=np.argsort(-D,1)[:,:4]; Wn=np.take_along_axis(D,o,1); Wn/=Wn.sum(1,keepdims=True); put(h['JOINTS_0'],o); put(h['WEIGHTS_0'],Wn)
fix_hair(g)
# name: kind, CMU clip, options
C={'walk_real':('loop','CMU_035_01',(1.0,1.3),dict(wrist=.3)),
   'jog_real':('loop','CMU_035_20',(.6,.85),dict(run=True,wrist=.3)),
   'run_real':('loop','CMU_016_45',(.6,.8),dict(run=1.3,wrist=.3)),
   'sprint_real':('loop','CMU_127_06',(.5,.8),dict(run=1.3,wrist=.3)),
   'walk_turn':('take','CMU_143_32',(None,None),dict(wrist=.3)),
   'run_turn':('take','CMU_143_42',(None,None),dict(run=True,wrist=.3)),
   'run_stop_real':('take','CMU_143_02',(None,None),dict(run=True,wrist=.3)),
   'jump_real':('take','CMU_016_09',(None,None),dict(run=True,wrist=.3)),
   'pick_up':('take','CMU_107_11',(1.35,4.5),dict(wrist=.3))}
for name,(kind,clip,rg,kw) in C.items():
    if only and name not in only: continue
    grip='run' if kw.get('run') and 'jump' not in name else 'relax'
    sl=slice(None)
    if kind=='loop':
        D,p=load(clip); e,a,b=find_cycle(D,*rg); D,p,L,dist=tile_cycle(D,p,a,b); W,root,i=retarget(rig,D,p,face_forward=False,**kw)
        rots,rt=bake(rig,W,root,grip,blink=False); s=2*L; sl=slice(s,s+L+1)
        rots={k:v[sl] for k,v in rots.items()}
        for k in rots: rots[k][-1]=rots[k][0]*np.sign(rots[k][0]@rots[k][-1] or 1)
        sp=(rt[s+L][2]-rt[s][2])/(L/FPS); rt=rt[sl].copy(); err=np.abs(rt[-1]-rt[0]-[0,0,sp*L/FPS]).max(); rt[:,2]-=rt[0][2]+sp*np.arange(L+1)/FPS; rt[:,2]-=rt[:-1,2].mean(); rt[-1]=rt[0]
        ex=dict(loop=True,in_place=True,speed_mps=round(float(sp),3),source=clip); print(name,'seam',round(e,3),'len',round(L/FPS,2),'speed',round(sp,2),'err',round(err,4),end=' ')
    else:
        D,p=load(clip,*rg); W,root,i=retarget(rig,D,p,**kw); rots,rt=bake(rig,W,root,grip); ex=dict(loop=False,in_place=False,source=clip); print(name,'len',round(len(rt)/FPS,2),end=' ')
    print({k:(round(float(v),3) if not isinstance(v,dict) else {a:round(float(b),3) for a,b in v.items()}) for k,v in i.items() if k in('corL','corR','drop','roll_L','roll_R','arm_upL','arm_upR','arm_foL','arm_foR','gapL','gapR','head_pitch','foot_dy')},flush=True)
    print('   ',fmt(quality(rig,rots,rt,{k:[m[sl] for m in v] for k,v in i['contacts'].items()},speed=ex.get('speed_mps',0))))
    g.add_clip(name,np.arange(len(rt))/FPS,rots,{'hips':rt},ex)
g.save(OUT)
