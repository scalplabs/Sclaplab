"""broad, thick build of a man in his twenties who lifts; the joints stay on the KURO bones"""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h+'/../person2',_h+'/../person3',_h]
import dress as DR; from dress import *
MIX={'torso/torso-muscle-dorsi-incr':.15,'torso/torso-muscle-pectoral-incr':.35,'torso/torso-vshape-incr':.30,'stomach/stomach-tone-incr':.35,'neck/neck-scale-horiz-incr':.10,'neck/neck-scale-vert-incr':.10,'buttocks/buttocks-volume-decr':.25}
for s_ in 'lr': MIX.update({f'armslegs/{s_}-upperarm-shoulder-muscle-incr':.15,f'armslegs/{s_}-upperarm-scale-vert-incr':.80,f'armslegs/{s_}-hand-scale-decr':.20,f'armslegs/{s_}-lowerarm-muscle-incr':.12,f'armslegs/{s_}-lowerarm-scale-horiz-incr':.32,f'armslegs/{s_}-lowerarm-scale-depth-incr':.30,f'armslegs/{s_}-upperarm-muscle-decr':.38,f'armslegs/{s_}-upperarm-fat-decr':.25})
CFG=dict(macro=dict(height=.585,muscle=.80,weight=.62,race=(('asian',1.),)),mix=MIX,scale=dict(sh=(.020,.007),arm=1.115,waist=.0),shoes='shoes05',gait=dict(legs=.99,arms=.90,trunk=1.05,rate=.97,toe_out=7,elbows=2,leg=1,lean=(-1,0,1)))
_B=DR._B
def make(cf=CFG):
    fm=_B.face_mix; _B.face_mix=lambda f: dict(cf['mix'])
    try: return body(dict(cf,scale=cf['scale']))
    finally: _B.face_mix=fm
_E=lambda *a: R.from_euler('xyz',a,degrees=True)
POST={'spine':_E(0,0,0),'chest':_E(-1,0,0),'neck':_E(-1,0,0),'head':_E(4,0,0),'shoulder.L':_E(0,-5,1.5),'shoulder.R':_E(0,5,-1.5),'upper_arm.L':_E(3,0,0),'upper_arm.R':_E(3,0,0)}
_Clip3=DR.Clip
class Clip(_Clip3):
    """chest open, shoulders down, arms clear of the broad back"""
    def __init__(c,rig,G,name):
        super().__init__(rig,G,name); wr={n: rig.W[rig.par[n]] if rig.par[n] else R.identity() for n in rig.names}
        for n,e in POST.items(): ts,v,i_=c.rot.get(n,(np.array([0.,c.T]),np.repeat(np.array([c.dq[n]]),2,0),'LINEAR')); c.rot[n]=(ts,((wr[n].inv()*e*wr[n])*R.from_quat(v)).as_quat(),i_)
        if name=='arms_crossed' and not os.environ.get('NOARMS') and os.path.exists(_h+'/arms.npz'):
            q=np.load(_h+'/arms.npz'); ts=np.linspace(0,c.T,int(round(c.T*30))+1); brk=.006*np.sin(2*np.pi*ts/c.T)            # open hands, one on the other arm and one tucked under it (arms.py)
            for n,m,f in zip(q['names'],q['mid'],q['fin']):
                n=str(n); a=c.quat(n,0.); K=[x if x@a>=0 else -x for x in (a,m,f)]; d=.05 if n.endswith('.R') else 0.; u=sm(0,.50+d,ts)[:,None]; v=sm(.34+d,.98+d,ts)[:,None]; A=R.from_quat(K[0]); B=R.from_quat(K[1]); Z=R.from_quat(K[2]); ab=(A.inv()*B).as_rotvec(); x=A*R.from_rotvec(ab*u); bz=(x.inv()*Z).as_rotvec(); x=x*R.from_rotvec(bz*v); c.rot[n]=(ts,x.as_quat(),'LINEAR')
