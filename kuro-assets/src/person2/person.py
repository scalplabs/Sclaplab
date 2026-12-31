"""One person = morph mix + skin photo + garments. Everything here is numpy, y up, metres, sole at 0."""
from rig2 import *
import json
CAT = json.load(open(M.A + 'catalog.json')); find = lambda k, i: [c for c in CAT[k] if c['id'] == i][0]
def garment(kind, id_, V, floor, W):
    c = find(kind, id_); p = M.proxy(c['file'], V); p['P'] = (p['P'] - [0, floor, 0]) / 10; p['mat'] = c['material']; p['kind'] = kind
    p['W'] = (W[p['refs']] * p['rw'][:, :, None]).sum(1); p['W'] = np.maximum(p['W'], 0); p['W'] /= p['W'].sum(1, keepdims=True); return p
def relaxed(arm=33, leg=8.5, elbow=0, curl=.35):
    """natural standing pose, as extra rotations from the MakeHuman pose: arms down, legs under the hips, soft fingers"""
    d = {}
    for sd, s in (('L', 1), ('R', -1)):
        d['shoulder.' + sd] = R.from_euler('z', -s * 4, degrees=True); d['upper_arm.' + sd] = R.from_euler('z', -s * (arm - 4), degrees=True)
        d['thigh.' + sd] = R.from_euler('z', -s * leg, degrees=True); d['foot.' + sd] = R.from_euler('z', s * leg, degrees=True)
    return d
def charts(p):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    st = np.r_[0, np.cumsum(p['sizes'])]; a = []; b = []
    for s, e in zip(st[:-1], st[1:]): f = p['fuv'][s:e]; a += list(f); b += list(np.roll(f, 1))
    n, l = cc(coo_matrix((np.ones(len(a)), (a, b)), (len(p['uv']),) * 2), directed=False); v = np.zeros(len(p['P']), int); v[p['fv']] = l[p['fuv']]
    on = [set() for _ in range(len(p['P']))]
    for x, u in zip(p['fv'], p['fuv']): on[x].add(l[u])
    return v, on                                                       # chart per vertex, charts touching each vertex (2+ = a seam)
class Clip:
    """a KURO clip read once; pose(t) gives the skin matrices for a new person"""
    def __init__(s, rig, glb, name):
        s.rig, s.c = rig, glb.clip(name); s.T = max(v[0][-1] for v in s.c.values()); s.name = name; s.k = rig.P['hips'][1] / rig.P0['hips'][1]
        s.z0 = glb.T[glb.idx['hips']][2]; s.t0 = glb.T[glb.idx['hips']]; s.rot = {n: v for (n, p), v in s.c.items() if p == 'rotation' and n in rig.names}; s.tr = s.c.get(('hips', 'translation')); s.dq = {n: glb.Q[glb.idx[n]] for n in rig.names}
    def quat(s, n, t):
        if n not in s.rot: return s.dq[n]
        tt, v, _ = s.rot[n]; i = min(max(np.searchsorted(tt, t) - 1, 0), max(len(tt) - 2, 0)); j = min(i + 1, len(tt) - 1); a = 0 if j == i else np.clip((t - tt[i]) / max(tt[j] - tt[i], 1e-9), 0, 1); q = v[j] if v[i] @ v[j] >= 0 else -v[j]; q = v[i] * (1 - a) + q * a; return q / np.linalg.norm(q)
    def hips(s, t):
        r = np.array([np.interp(t, s.tr[0], s.tr[1][:, k]) for k in range(3)]) if s.tr else s.t0; return s.place(r)
    def place(s, r): r = np.asarray(r); return np.stack([r[..., 0] * s.k, r[..., 1] * s.k, s.rig.P['hips'][2] + (r[..., 2] - s.z0) * s.k], -1)
    def pose(s, t): return s.rig.matrices({n: s.quat(n, t) for n in s.rig.names}, s.hips(t))
def relax_hands(rig, clip, t=0.):
    """rebinds the finger frames so that the clip's resting hand becomes a natural hanging hand: soft curl, fingers together, thumb beside the palm"""
    for d, sg in (('L', 1), ('R', -1)):
        P = rig.P; h = 'hand.' + d; palm = nrm(np.cross(P[f'f_index1.{d}'] - P[h], P[f'f_pinky1.{d}'] - P[h])) * sg; fwd = nrm(P[f'f_middle1.{d}'] - P[h]); wid = nrm(np.cross(palm, fwd))      # palm: out of the palm or the back, sign checked below
        thumb = P[f'f_thumb3.{d}'] - P[h]; palm = palm if thumb @ palm > 0 else -palm; ax = nrm(np.cross(fwd, palm))                                # turning about ax bends the fingers into the palm
        hq = lambda n: R.from_quat(clip.quat(n, t)); Wc = {h: rig.W[h]}
        for f, (a, b, c, sp) in dict(index=(16, 24, 14, .55), middle=(22, 30, 18, .3), ring=(28, 34, 20, .55), pinky=(30, 36, 22, .75)).items():
            y = nrm(P[f'f_{f}2.{d}'] - P[f'f_{f}1.{d}']); y0 = nrm(y - palm * (y @ palm)); flat = rb(y0, nrm(y0 * (1 - sp) + fwd * sp)); D = R.identity()
            for k, an in ((1, a), (2, b), (3, c)):
                n = f'f_{f}{k}.{d}'; axk = nrm(np.cross(nrm(y0 * (1 - sp) + fwd * sp), palm)); D = R.from_rotvec(axk * np.radians(an)) * (flat if k == 1 else R.identity()) * D if k == 1 else R.from_rotvec(axk * np.radians(an)) * D; p = rig.par[n]; Wc[n] = Wc[p] * hq(n); rig.W[n] = D.inv() * Wc[n]
        y = nrm(P[f'f_thumb3.{d}'] - P[f'f_thumb1.{d}']); want = nrm(fwd * .86 + palm * .42 + nrm(P[f'f_index1.{d}'] - P[f'f_pinky1.{d}']) * .30); D = rb(y, want)
        for k, an in ((1, 0), (2, 6), (3, 12)):
            n = f'f_thumb{k}.{d}'; D = R.from_rotvec(nrm(np.cross(want, -nrm(P[f'f_index1.{d}'] - P[f'f_pinky1.{d}']) + palm * .4)) * np.radians(an)) * D; Wc[n] = Wc[rig.par[n]] * hq(n); rig.W[n] = D.inv() * Wc[n]
    rig.off = {n: (rig.W[p].inv().apply(rig.P[n] - rig.P[p]) if p else rig.P[n]) for n, p in rig.par.items()}
def face_mix(d):
    """{'eyes/eye-scale-incr': .3} -> both sides where the target is per side"""
    N = M.pack('targets.pack')[0]['targets']; o = {}
    for k, w in d.items():
        if k in N: o[k] = w; continue
        g, n = k.split('/', 1)
        for s in 'lr':
            assert f'{g}/{s}-{n}' in N, k; o[f'{g}/{s}-{n}'] = w
    return o
