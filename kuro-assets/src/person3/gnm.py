"""Google GNM Head v3 (Apache 2.0): statistical head model made from scans. numpy only."""
import numpy as np, os
D=os.path.dirname(os.path.abspath(__file__)); Z=np.load(f'{D}/gnm_head_v3.npz',allow_pickle=False); S=np.load(f'{D}/identity_decoder_model.npz',allow_pickle=False)
T=Z['template_vertex_positions'].astype('f8'); BI=Z['vertex_identity_basis']; BE=Z['expression_basis']; QF=Z['quads']; QUV=Z['quad_uvs']; GN=[str(x) for x in Z['vertex_group_names']]; G={n:Z['vertex_groups'][i] for i,n in enumerate(GN)}; EN=[str(x) for x in Z['expression_names']]; MI=Z['mirror_indices']
def sample(female,eth,rng,n=1,temp=1.,z=None):
    """female 0..1, eth = weights (middle eastern, asian, white, black)"""
    z=rng.normal(size=(n,64))*temp if z is None else z; c=np.tile(np.r_[female,1-female,eth],(len(z),1)); x=np.concatenate([z,c],1).astype('f4')
    for i,a in enumerate(S['activations']):
        x=x@S[f'kernel_{i}']+S[f'bias_{i}']
        if str(a)=='relu': x=np.maximum(x,0)
    return x
def shape(idn,exp=None):
    V=T+np.tensordot(idn,BI,1); 
    return V if exp is None else V+np.tensordot(exp,BE,1)
def joints(idn): return Z['template_joint_positions']+np.tensordot(idn,Z['joint_identity_basis'],1)
SE=np.load(f'{D}/expression_decoder_model.npz',allow_pickle=False); ECL=['surprise','disgust','suck','compress','stretch','happy','squint','platysma','blow','funneler','smile_wide','corners_down','pucker','wink_left','wink_right','mouth_left','mouth_right','lips_roll_in','snarl','tongue']
def express(name,n=64,seed=0,z=0.):
    """typical expression of a class (mean of many draws)"""
    r=np.random.default_rng(seed); c=np.zeros((n,len(ECL)),'f4'); c[:,ECL.index(name)]=1; x=np.concatenate([r.normal(size=(n,int(SE['latent_dim']))).astype('f4')*.6,c],1)
    for i,a in enumerate(SE['activations']):
        x=x@SE[f'kernel_{i}']+SE[f'bias_{i}']
        if str(a)=='relu': x=np.maximum(x,0)
    return x.mean(0)
