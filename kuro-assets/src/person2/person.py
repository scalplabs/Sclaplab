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
    n, l = cc(coo_matrix((np.ones(len(a)), (a, b)), (len(p['uv']),) * 2), directed=False); p['uvlab'] = l; v = np.full(len(p['P']), -1); v[p['fv']] = l[p['fuv']]
    on = [set() for _ in range(len(p['P']))]
    for x, u in zip(p['fv'], p['fuv']): on[x].add(l[u])
    return v, on                                                       # chart per vertex, charts touching each vertex (2+ = a seam)
class Clip:
    """a KURO clip read once; pose(t) gives the skin matrices for a new person"""
    def __init__(s, rig, glb, name):
        s.rig, s.c = rig, glb.clip(name); s.T = max(v[0][-1] for v in s.c.values()); s.name = name; s.k = rig.P['hips'][1] / rig.P0['hips'][1]
        s.z0 = glb.T[glb.idx['hips']][2]; s.t0 = glb.T[glb.idx['hips']]; s.rot = {n: v for (n, p), v in s.c.items() if p == 'rotation' and n in rig.names}; s.tr = s.c.get(('hips', 'translation')); s.dq = {n: glb.Q[glb.idx[n]] for n in rig.names}; style(s, getattr(rig, 'gait', None))
    def quat(s, n, t):
        if n not in s.rot: return s.dq[n]
        tt, v, _ = s.rot[n]; i = min(max(np.searchsorted(tt, t) - 1, 0), max(len(tt) - 2, 0)); j = min(i + 1, len(tt) - 1); a = 0 if j == i else np.clip((t - tt[i]) / max(tt[j] - tt[i], 1e-9), 0, 1); q = v[j] if v[i] @ v[j] >= 0 else -v[j]; q = v[i] * (1 - a) + q * a; return q / np.linalg.norm(q)
    def hips(s, t):
        r = np.array([np.interp(t, s.tr[0], s.tr[1][:, k]) for k in range(3)]) if s.tr else s.t0; return s.place(r)
    def place(s, r): r = np.asarray(r); return np.stack([r[..., 0] * s.k, r[..., 1] * s.k, s.rig.P['hips'][2] + (r[..., 2] - s.z0) * s.k], -1)
    def pose(s, t): return s.rig.matrices({n: s.quat(n, t) for n in s.rig.names}, s.hips(t))
LOCO = ('walk_real', 'jog_real', 'run_real', 'sprint_real', 'walk'); LOW = ('lie_back', 'sit_down', 'sit_idle', 'stand_up', 'kneel', 'type', 'pick_up', 'bow')
def style(c, st):
    """gives a clip the bearing of one person: stride, arm swing, turning of the trunk, posture, turned-out feet, tempo. In-place walks keep the sole on the floor and get their new speed"""
    st = st or {}; rig = c.rig; c.k_speed = 1.
    if not st or c.name in LOW or c.name.startswith('act_'): return c
    base = lambda n: n.split('.')[0]; loco = c.name in LOCO; run = 'run' in c.name or 'jog' in c.name or 'sprint' in c.name; mv = loco or c.name in ('walk_turn', 'run_turn', 'run_stop_real')
    feet = [np.array([rig.P[f'foot.{d}'][0], 0., rig.P[f'foot.{d}'][2] - .055]) for d in 'LR'] + [np.array([rig.P[f'toe.{d}'][0], 0., rig.P[f'toe.{d}'][2] + .055]) for d in 'LR']; fw = [rig.names.index(f'{b}.{d}') for b, d in (('foot', 'L'), ('foot', 'R'), ('toe', 'L'), ('toe', 'R'))]
    def soles(ts): return np.array([[(m := c.pose(t)[i])[:3, :3] @ p + m[:3, 3] for i, p in zip(fw, feet)] for t in ts])
    tt = c.tr[0] if c.tr else None; ref = soles(tt) if loco and c.tr else None
    amp = {'thigh': st.get('legs', 1.), 'shin': st.get('legs', 1.) ** .7, 'foot': st.get('legs', 1.), 'upper_arm': st.get('arms', 1.), 'forearm': st.get('arms', 1.) ** .5, 'spine': st.get('trunk', 1.), 'chest': st.get('trunk', 1.), 'shoulder': st.get('trunk', 1.)}
    ln = np.array(st.get('lean', (0, 0, 0)), float) + (np.array([st.get('run_lean', 0), 0, -st.get('run_lean', 0) * .5]) if run else 0); wr = {n: rig.W[rig.par[n]] if rig.par[n] else R.identity() for n in rig.names}
    ex = {'spine': R.from_euler('x', ln[0], degrees=True), 'chest': R.from_euler('x', ln[1], degrees=True), 'neck': R.from_euler('x', ln[2] * .6, degrees=True), 'head': R.from_euler('x', ln[2] * .4, degrees=True)}
    for d, s in (('L', 1), ('R', -1)):
        ex['upper_arm.' + d] = R.from_euler('z', s * st.get('elbows', 0), degrees=True); ex['thigh.' + d] = R.from_euler('y', s * st.get('toe_out', 0), degrees=True)
        if st.get('knees'): ex['thigh.' + d] = R.from_euler('x', -st['knees'], degrees=True) * ex['thigh.' + d]; ex['shin.' + d] = R.from_euler('x', 2 * st['knees'], degrees=True); ex['foot.' + d] = R.from_euler('x', -st['knees'], degrees=True)
    if st.get('sway') and mv and 'hips' in c.rot:                      # the pelvis rolls and turns more, legs and chest keep their own line
        th, vh = c.rot['hips'][:2]; H = R.from_quat(vh); m = H.mean(); H2 = m * R.from_rotvec((m.inv() * H).as_rotvec() * st['sway']); D = H2.inv() * H; c.rot['hips'] = (th, H2.as_quat()) + tuple(c.rot['hips'][2:])
        for n in ('thigh.L', 'thigh.R', 'spine'):
            if n not in c.rot: continue
            tn, vn = c.rot[n][:2]; d_ = D[np.abs(np.asarray(tn)[:, None] - np.asarray(th)[None]).argmin(1)]; c.rot[n] = (tn, (d_ * R.from_quat(vn)).as_quat()) + tuple(c.rot[n][2:])
    for d, s in (('L', 1), ('R', -1)):
        if st.get('narrow'): ex['thigh.' + d] = R.from_euler('z', -s * st['narrow'], degrees=True) * ex['thigh.' + d]; ex['foot.' + d] = R.from_euler('z', s * st['narrow'], degrees=True)
    for n in rig.names:
        ts, v, i_ = c.rot.get(n, (np.array([0.]), np.array([c.dq[n]]), 'LINEAR')); q = R.from_quat(v)
        if mv and base(n) in amp and len(ts) > 2 and (loco or base(n) not in ('thigh', 'shin', 'foot')): m = q.mean(); q = m * R.from_rotvec((m.inv() * q).as_rotvec() * amp[base(n)])
        if n in ex: q = (wr[n].inv() * ex[n] * wr[n]) * q
        if n in c.rot or n in ex: c.rot[n] = (ts if n in c.rot else np.array([0., c.T]), q.as_quat() if n in c.rot else np.repeat(q.as_quat(), 2, 0), i_)
    if ref is not None:
        r = c.tr[1].copy(); y0 = r[:, 1].mean(); r[:, 1] = y0 + (r[:, 1] - y0) * (st.get('bounce', 1.) if run or st.get('bounce', 1) > 1 else st.get('legs', 1.)); c.tr = (tt, r) + tuple(c.tr[2:]); new = soles(tt); dy = ref[:, :, 1].min(1) - new[:, :, 1].min(1); dy = np.convolve(np.pad(dy, 2, 'wrap'), [.1, .2, .4, .2, .1], 'valid'); r[:, 1] += dy / c.k; new[:, :, 1] += dy[:, None]
        def sp(X):                                                     # how fast the planted foot travels backwards
            v = -np.diff(X[..., 2], axis=0) / np.diff(tt)[:, None]; y = (X[1:, :, 1] + X[:-1, :, 1]) / 2; k = (y < y.min(0) + .014) & (v > 0); return np.median(v[k])
        c.k_speed = sp(new) / sp(ref)
    rt = st.get('rate', 1.) if mv else 1.
    if rt != 1: c.c = {k: ((v[0] / rt,) + tuple(v[1:])) for k, v in c.c.items()}; c.rot = {k: ((v[0] / rt,) + tuple(v[1:])) for k, v in c.rot.items()}; c.tr = (c.tr[0] / rt,) + tuple(c.tr[1:]) if c.tr else None; c.T /= rt; c.k_speed *= rt
    return c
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

def rescale(V, spec):
    """childlike or stocky proportions that the face and body sliders cannot reach: {'head': 1.12, 'hands': 1.05} scaled about the joint, softly blended"""
    B, W, _ = M.weights(); J = M.joints(V); V = V.copy()
    for k, f in (spec or {}).items():
        names = {'head': lambda b: b in ('head',) or not (b.startswith(('upper', 'lower', 'foot', 'toe', 'wrist', 'finger', 'meta', 'spine', 'clav', 'shoulder', 'root', 'pelvis', 'breast', 'neck'))), 'hands': lambda b: b.startswith(('wrist', 'finger', 'meta'))}[k]
        for d in (('L', 'R') if k == 'hands' else ('',)):
            i = [n for n, b in enumerate(B) if names(b) and (not d or b.endswith('.' + d))]; w = W[:, i].sum(1).clip(0, 1)[:, None]; c = J['head____head'] if k == 'head' else J[f'wrist.{d}____head']; V = V + (V - c) * (np.asarray(f) - 1) * w
    return V
