"""KURO skeleton (same bone names and axes as ka_human_hq) fitted into a MakeHuman body, skin weights, posing."""
import sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy.spatial.transform import Rotation as R
from glbrig import Glb
import mhbody as M
OLD = os.environ.get('KURO_RIG', '/home/user/work/ka/glb/ka_human_hq_suit_v2.glb')
nrm = lambda v: v / np.linalg.norm(v)
def rb(a, b):
    a, b = nrm(a), nrm(b); c = np.cross(a, b); s = np.linalg.norm(c); return R.identity() if s < 1e-9 else R.from_rotvec(c / s * np.arctan2(s, a @ b))
def frame(x, y):                                                      # orthonormal frame from two directions
    y = nrm(y); z = nrm(np.cross(x, y)); return R.from_matrix(np.stack([np.cross(y, z), y, z], 1))
FING = {'thumb': 1, 'index': 2, 'middle': 3, 'ring': 4, 'pinky': 5}
class Rig2:
    def __init__(s, V, floor=0.0):
        """V: morphed body in decimetres; floor: height (dm) of the shoe sole"""
        g = s.old = Glb(OLD); B = g.rest_from_skin(); s.names = [n for n in (g.N[i]['name'] for i in g.order) if n in B and not n.startswith(('fx_', 'grip'))]
        par = {n: g.N[g.par[g.idx[n]]]['name'] for n in s.names}; s.par = {n: (p if p in B else None) for n, p in par.items()}
        R0 = {n: R.from_matrix(B[n][:3, :3]) for n in s.names}; P0 = {n: B[n][:3, 3] for n in s.names}; s.R0, s.P0 = R0, P0
        J = {k: (v - [0, floor, 0]) / 10 for k, v in M.joints(V).items()}; h = lambda b: J[b + '____head']; t = lambda b: J[b + '____tail']
        P = {'hips': (h('upperleg01.L') + h('upperleg01.R')) / 2 + [0, .012, -.004], 'spine': h('spine04'), 'chest': h('spine02'), 'neck': h('neck01'), 'head': h('head'), 'jaw': h('jaw')}
        T = {'hips': h('spine04'), 'spine': h('spine02'), 'chest': h('neck01'), 'neck': h('head'), 'head': t('head'), 'jaw': t('jaw')}
        for d in 'LR':
            P.update({f'eye.{d}': h(f'eye.{d}'), f'lid.{d}': h(f'eye.{d}'), f'shoulder.{d}': h(f'clavicle.{d}'), f'upper_arm.{d}': h(f'upperarm01.{d}'), f'forearm.{d}': h(f'lowerarm01.{d}'), f'hand.{d}': h(f'wrist.{d}'),
                      f'thigh.{d}': h(f'upperleg01.{d}'), f'shin.{d}': h(f'lowerleg01.{d}'), f'foot.{d}': h(f'foot.{d}'), f'toe.{d}': np.mean([h(f'toe{i}-1.{d}') for i in (1, 2, 3, 4)], 0)})
            P['toe.' + d][1] = .012; P['upper_arm.' + d] = P['upper_arm.' + d] + [0, .008, 0]     # hinge close to the top of the shoulder: the cap stays put when the arm hangs
            for f, i in FING.items():
                for k in (1, 2, 3): P[f'f_{f}{k}.{d}'] = h(f'finger{i}-{k}.{d}'); T[f'f_{f}{k}.{d}'] = t(f'finger{i}-{k}.{d}')
            T[f'shoulder.{d}'] = P[f'upper_arm.{d}']; T[f'upper_arm.{d}'] = P[f'forearm.{d}']; T[f'forearm.{d}'] = P[f'hand.{d}']; T[f'thigh.{d}'] = P[f'shin.{d}']; T[f'shin.{d}'] = P[f'foot.{d}']
        s.P, W = P, {}
        for n in s.names:
            b, d = (n.split('.') + [''])[:2]
            if b in ('hips', 'spine', 'chest', 'neck', 'head', 'jaw', 'eye', 'lid', 'shoulder'): W[n] = R0[n]; continue      # keep the KURO axes, so the natural slope of these shoulders stays
            if b == 'hand':
                q = lambda S: frame(S[f'f_index1.{d}'] - S[f'f_pinky1.{d}'], S[f'f_middle1.{d}'] - S[f'hand.{d}']); W[n] = q(P) * q(P0).inv() * R0[n]; continue
            if b in ('foot', 'toe'):                                                    # the sole stays level, only the heading follows
                a, c = P0[f'toe.{d}'] - P0[f'foot.{d}'], P[f'toe.{d}'] - P[f'foot.{d}']; yw = np.arctan2(c[0], c[2]) - np.arctan2(a[0], a[2]); W[n] = R.from_euler('y', yw) * R0[n]; continue
            if b.startswith('f_'):
                D = W[f'hand.{d}'] * R0[f'hand.{d}'].inv(); y0 = D.apply(R0[n].apply([0, 1.0, 0])); W[n] = rb(y0, T[n] - P[n]) * D * R0[n]; continue
            y0 = R0[n].apply([0, 1.0, 0]); W[n] = rb(y0, T[n] - P[n]) * R0[n]
        s.W = W; s.T = T                                                # bind (MakeHuman pose) world frames
        s.off = {n: (W[p].inv().apply(P[n] - P[p]) if p else P[n]) for n, p in s.par.items()}
        s.B = (V - [0, floor, 0]) / 10; s.head_mix = 1.
    # -------- weights
    def weights(s):
        B, Wt, bones = M.weights(); par = {b['name']: b['parent'] for b in bones}; col = {n: i for i, n in enumerate(s.names)}; out = np.zeros((len(Wt), len(s.names)))
        def dest(b):
            d = b[-1] if b[-2:] in ('.L', '.R') else ''; k = b[:-2] if d else b
            if k in ('root', 'pelvis', 'spine05'): return [('hips', 1)]
            if k == 'spine04': return [('spine', 1)]
            if k == 'spine03': return [('spine', 1)]
            if k in ('spine02', 'spine01', 'breast'): return [('chest', 1)]
            if k.startswith('neck'): return [('neck', 1)]
            if k == 'eye': return [('eye.' + d, 1)]
            if k == 'orbicularis03': return [('lid.' + d, 1)]
            if k == 'clavicle': return [('shoulder.' + d, 1)]
            if k == 'shoulder01': return [('shoulder.' + d, .5), ('upper_arm.' + d, .5)]
            if k.startswith('upperarm'): return [('upper_arm.' + d, 1)]
            if k.startswith('lowerarm'): return [('forearm.' + d, 1)]
            if k == 'wrist' or k.startswith('metacarpal'): return [('hand.' + d, 1)]
            if k.startswith('finger'): f, i = k[6:].split('-'); return [(f'f_{[a for a, v in FING.items() if v == int(f)][0]}{i}.{d}', 1)]
            if k.startswith('upperleg'): return [('thigh.' + d, 1)]
            if k.startswith('lowerleg'): return [('shin.' + d, 1)]
            if k == 'foot': return [('foot.' + d, 1)]
            if k.startswith('toe'): return [('toe.' + d, 1)]
            c = b
            while c:
                if c == 'jaw': return [('jaw', 1)]
                c = par[c]
            return [('head', 1)]
        for i, b in enumerate(B):
            for n, w in dest(b): out[:, col[n]] += Wt[:, i] * w
        out /= np.maximum(out.sum(1, keepdims=True), 1e-9)
        for d in 'LR':                                                  # the shoulder cap follows the arm only gradually, so a lowered arm gives a round shoulder and no bump
            a, b = s.P['upper_arm.' + d], s.P['forearm.' + d]; u = (s.B - a) @ nrm(b - a); t = np.clip((u + .030) / .085, 0, 1); f = s.head_mix + (1 - s.head_mix) * t * t * (3 - 2 * t); w = out[:, col['upper_arm.' + d]] * (1 - f)
            out[:, col['upper_arm.' + d]] -= w; out[:, col['shoulder.' + d]] += w
        return out
    # -------- posing
    def pose(s, delta=None, root=(0, 0, 0)):
        """delta {bone: Rotation}: extra WORLD rotation of a bone relative to its parent's motion. -> per-bone 4x4 skin matrices from the bind pose"""
        delta = delta or {}; G = {}; Pw = {}; Mx = np.zeros((len(s.names), 4, 4))
        for i, n in enumerate(s.names):
            p = s.par[n]; g = (G[p] if p else R.identity()); g = delta[n] * g if n in delta else g; G[n] = g
            Pw[n] = (Pw[p] + G[p].apply(s.P[n] - s.P[p])) if p else s.P[n] + np.asarray(root)
            Mx[i, :3, :3] = g.as_matrix(); Mx[i, :3, 3] = Pw[n] - g.apply(s.P[n]); Mx[i, 3, 3] = 1
        return Mx, G, Pw
    def matrices(s, rots, root):
        """skin matrices for one frame of a KURO clip: rots {bone: xyzw local}"""
        W = {}; Pw = {}; Mx = np.zeros((len(s.names), 4, 4))
        for i, n in enumerate(s.names):
            p = s.par[n]; q = R.from_quat(rots[n]); W[n] = W[p] * q if p else q; Pw[n] = Pw[p] + W[p].apply(s.off[n]) if p else np.asarray(root)
            D = W[n] * s.W[n].inv(); Mx[i, :3, :3] = D.as_matrix(); Mx[i, :3, 3] = Pw[n] - D.apply(s.P[n]); Mx[i, 3, 3] = 1
        return Mx
def lbs(P, W, Mx): A = (W @ Mx[:, :3].reshape(len(Mx), 12)).reshape(-1, 3, 4); return (A[:, :, :3] @ P[:, :, None])[:, :, 0] + A[:, :, 3]
def inv_lbs(Q, W, Mx):
    A = (W @ Mx[:, :3, :3].reshape(len(Mx), 9)).reshape(-1, 3, 3); return np.linalg.solve(A, (Q - W @ Mx[:, :3, 3])[:, :, None])[:, :, 0]
def blend(rig, Mx, t, sel=None):
    """bind pose -> pose Mx, t in 0..1 (t may be a dict per bone)"""
    g = {n: R.from_matrix(Mx[i, :3, :3]) for i, n in enumerate(rig.names)}; d = {}
    for n in rig.names:
        p = rig.par[n]; q = g[n] * g[p].inv() if p else g[n]; k = t.get(n.split('.')[0], 1.) if isinstance(t, dict) else t; d[n] = R.from_rotvec(q.as_rotvec() * k)
    i = rig.names.index('hips'); root = Mx[i, :3, :3] @ rig.P['hips'] + Mx[i, :3, 3] - rig.P['hips']; tt = t if not isinstance(t, dict) else 1.; return rig.pose(d, root * tt)[0]

class Mush:
    """delta mush: smooths the skinned shape and puts the sewn detail back, so shoulders, armpits and hips keep their volume without bumps"""
    def __init__(s, P, F, W, k, where):
        from scipy.sparse import coo_matrix, diags
        n = len(P); q = F[:, 3] >= 0; e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[q][:, [2, 3]], F[q][:, [3, 0]], F[~q][:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]]); A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)).tocsr(); A.data[:] = 1
        d = np.maximum(np.asarray(A.sum(1)).ravel(), 1); s.M = (diags(np.full(n, .5)) + diags(.5 / d) @ A).tocsr(); s.k = k; s.w = where[:, None]; s.d = P - s.sm(P); s.W = W
    def sm(s, X):
        for _ in range(s.k): X = s.M @ X
        return X
    def __call__(s, X, Mx):
        A = (s.W @ Mx[:, :3, :3].reshape(len(Mx), 9)).reshape(-1, 3, 3); d = (A @ s.d[:, :, None])[:, :, 0]; l = np.linalg.norm(s.d, axis=1) / np.maximum(np.linalg.norm(d, axis=1), 1e-9); return X + s.w * (s.sm(X) + d * l[:, None] - X)
