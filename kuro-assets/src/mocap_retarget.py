"""Put recorded human motion (CMU Graphics Lab Motion Capture Database, mocap.cs.cmu.edu) on the KURO human skeleton.

Source file: DeepMind's cleaned HDF5 of the CMU data (dm_control, cmu_2020_dfe3e9e0.h5) + humanoid_CMU_V2020.xml for its rest pose.
Steps: per-bone world-rotation transfer -> scale to the KURO leg length -> find foot contacts -> pin planted feet -> two-bone leg IK
-> relaxed fingers, blinks -> loops are cut on a gait cycle and closed.
All maths in glTF space: y up, the person faces +z, left is +x, metres.
"""
import os, sys, numpy as np, xml.etree.ElementTree as ET
from scipy.spatial.transform import Rotation as R, Slerp
from scipy.interpolate import CubicSpline
from scipy.signal import butter, sosfiltfilt
from scipy.ndimage import gaussian_filter1d, binary_opening, binary_closing
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glbrig import Glb

H5 = os.environ.get('CMU_H5', '/home/user/work/dmc/cmu2020.h5')
XML = os.environ.get('CMU_XML', '/home/user/work/dmc/x/dm_control/locomotion/walkers/assets/humanoid_CMU_V2020.xml')
FPS = 60
A = R.from_euler('x', -90, degrees=True)            # source world (z up) -> glTF (y up)
SOFT = .982
nrm = lambda v: v / np.linalg.norm(v, axis=-1, keepdims=True)
Ry = lambda a: R.from_rotvec(np.outer(np.atleast_1d(a), [0, 1.0, 0]))      # yaw
sm01 = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))

def rot_between(a, b):
    a, b = nrm(np.asarray(a, float)), nrm(np.asarray(b, float)); c = np.cross(a, b); s = np.linalg.norm(c)
    return R.identity() if s < 1e-9 else R.from_rotvec(c / s * np.arctan2(s, a @ b))

def src_rest():
    names, par, W, P = [], [], [], []
    def rec(b, p):
        q = nrm(np.array([float(x) for x in b.get('quat', '1 0 0 0').split()])); o = np.array([float(x) for x in b.get('pos', '0 0 0').split()])
        i = len(names); names.append(b.get('name')); par.append(p)
        W.append(R.identity() if p < 0 else W[p] * R.from_quat(np.r_[q[1:], q[0]])); P.append(np.zeros(3) if p < 0 else P[p] + W[p].apply(o))
        for c in b.findall('body'): rec(c, i)
    for b in ET.parse(XML).getroot().find('worldbody').findall('body'): rec(b, -1)
    return names, W, np.array(P)
SN, SW, SP = src_rest(); SI = {n: i for i, n in enumerate(SN)}

def lowpass(x, fc, fs):
    n = len(x)
    if n < 20: return x
    return sosfiltfilt(butter(2, min(fc / (fs / 2), .95), output='sos'), x, axis=0, padlen=min(n - 1, 18))

def cont(q):
    q = q.copy()
    for i in range(1, len(q)):
        if q[i] @ q[i - 1] < 0: q[i] = -q[i]
    return q

def load(clip, t0=None, t1=None, mirror=False):
    """-> t, {src body: Rotation (n) as world delta from the rest pose, glTF space}, root position (n,3)"""
    import h5py
    f = h5py.File(H5, 'r')[clip]; w = f['walkers/walker_0']; dt = float(f.attrs['dt'])
    pos = w['position'][:].T; n = len(pos); bq = w['body_quaternions'][:].reshape(-1, 4, n).transpose(0, 2, 1); rq = w['quaternion'][:].T
    ts = np.arange(n) * dt; t = np.arange(int(ts[-1] * FPS) + 1) / FPS
    def up(q):                                        # wxyz source samples -> smooth 60 Hz
        q = cont(q[:, [1, 2, 3, 0]]); return R.from_quat(nrm(lowpass(CubicSpline(ts, q)(t), 11, FPS)))
    D = {}
    for nme, i in SI.items():
        q = rq if i == 0 else bq[i - 1 if i <= 16 else i]
        D[nme] = A * up(q) * SW[i].inv()
    p = A.apply(lowpass(CubicSpline(ts, pos)(t), 9, FPS))
    bp = w['body_positions'][:].reshape(-1, 3, n); FT = {}
    for nme in ('lfoot', 'ltoes', 'rfoot', 'rtoes'):              # recorded ankle / ball: height and ground speed decide what is planted
        q = bp[SI[nme] - 1].T; q = CubicSpline(ts, q)(t); FT[nme] = np.stack([q[:, 2], np.linalg.norm(np.gradient(q, axis=0) * FPS, axis=1)], 1)
    a = 0 if t0 is None else int(t0 * FPS); b = len(t) if t1 is None else int(t1 * FPS)
    D = {k: v[a:b] for k, v in D.items()}; p = p[a:b]; FT = {k: v[a:b] for k, v in FT.items()}
    if mirror:
        m = np.array([1, -1, -1, 1]); sw = lambda k: ('r' + k[1:]) if k[0] == 'l' and k[1:] in LR else ('l' + k[1:]) if k[0] == 'r' and k[1:] in LR else k
        D = {sw(k): R.from_quat(v.as_quat() * m) for k, v in D.items()}; p = p * [-1, 1, 1]; FT = {sw(k): v for k, v in FT.items()}
    D['feet'] = FT; return D, p
LR = {'hipjoint', 'femur', 'tibia', 'foot', 'toes', 'clavicle', 'humerus', 'radius', 'wrist', 'hand', 'fingers', 'thumb'}

def twist_split(q, axis):
    """q = swing * twist about axis (local)"""
    v = q.as_quat(); d = v[..., :3] @ axis; tw = np.concatenate([d[..., None] * axis, v[..., 3:]], -1)
    tw = tw / np.maximum(np.linalg.norm(tw, axis=-1, keepdims=True), 1e-9); return R.from_quat(tw)

def _up(g, i):
    out = []; i = g.par[i]
    while i >= 0: out.append(i); i = g.par[i]
    return out

class Rig:
    """target skeleton: bind world rotations / positions and parents"""
    def __init__(s, glb):
        s.g = glb; s.B = glb.rest_from_skin(); s.names = [n for n in (glb.N[i]['name'] for i in glb.order) if n in s.B]
        s.R0 = {n: R.from_matrix(s.B[n][:3, :3]) for n in s.names}; s.P0 = {n: s.B[n][:3, 3] for n in s.names}
        s.par = {n: (glb.N[glb.par[glb.idx[n]]]['name'] if glb.N[glb.par[glb.idx[n]]]['name'] in s.B else None) for n in s.names}
        s.off = {n: (s.R0[s.par[n]].inv().apply(s.P0[n] - s.P0[s.par[n]]) if s.par[n] else s.P0[n]) for n in s.names}   # local offsets
        s.base = np.sum([glb.T[i] for i in _up(glb, glb.idx[s.names[0]])], axis=0)                 # the 'rig' node is offset
        s.leg = np.linalg.norm(s.P0['shin.L'] - s.P0['thigh.L']) + np.linalg.norm(s.P0['foot.L'] - s.P0['shin.L'])
    def fk(s, W, root):
        """W: world rotations for some bones (others follow the parent rigidly with their bind-local rotation)"""
        P = {}; WW = {}
        for n in s.names:
            p = s.par[n]
            if p is None: P[n] = root; WW[n] = W[n]; continue
            P[n] = P[p] + WW[p].apply(s.off[n]); WW[n] = W.get(n, WW[p] * (s.R0[p].inv() * s.R0[n]))
        return P, WW

def smooth_mask(m, k):
    """0..1 weight that is 1 on the contact and eases out over k frames on each side"""
    from scipy.ndimage import distance_transform_edt
    if not m.any(): return np.zeros(len(m))
    return sm01(1 - distance_transform_edt(~m) / k)

def runs(m):
    d = np.diff(np.r_[0, m.astype(int), 0]); return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))

def head_dir(D):  return D['root'].apply([0, 0, 1])

def retarget(rig, D, pos, arm_ab=(11, 2), arm_fix=None, head_stab=.35, run=False, wrist=.6, verbose=True, face_forward=True, chest_gain=1.0, gaze=-3):
    n = len(pos); g0 = {}; info0 = {}; sg_ = {'L': 1, 'R': -1}; D = dict(D); FT = D.pop('feet')
    # ---- face +z at the start / along the travel direction
    disp = pos[-1] - pos[0]
    if face_forward == 'travel': yaw = np.arctan2(disp[0], disp[2])
    elif face_forward: h = head_dir(D)[:6].mean(0); yaw = np.arctan2(h[0], h[2])
    else: yaw = 0.0
    Y = R.from_euler('y', -yaw); D = {k: Y * v for k, v in D.items()}; pos = Y.apply(pos - [pos[0][0], 0, pos[0][2]])
    # ---- rotations
    W = {}
    W['hips'] = D['root'] * rig.R0['hips']
    lb = D['lowerback'].as_quat(); W['spine'] = D['upperback'] * rig.R0['spine']; W['chest'] = D['thorax'] * rig.R0['chest']
    if chest_gain != 1:
        rel = D['root'].inv() * D['thorax']; W['chest'] = D['root'] * R.from_rotvec(rel.as_rotvec() * chest_gain) * rig.R0['chest']
    chest = W['chest'] * rig.R0['chest'].inv()
    nk = D['upperneck']; hd = D['head']
    # head: keep the recorded glances, take away part of the fast wobble (people hold their gaze steady while they walk)
    hv = hd.as_rotvec(); hq = cont(hd.as_quat()); slow = R.from_quat(nrm(lowpass(hq, 1.2, FPS)))
    hd2 = hd * R.from_rotvec((hd.inv() * slow).as_rotvec() * head_stab)
    if gaze is not None:                                           # the markers put this actor's chin down: bring the average gaze back to `gaze` degrees
        fz = hd2.apply([0, 0, 1]); pit = np.degrees(np.arcsin(np.clip(fz[:, 1], -1, 1)))
        hd2 = hd2 * R.from_rotvec([np.radians(np.clip(np.median(pit) - gaze, -30, 30)), 0, 0]); info0['head_pitch'] = float(np.median(pit))
    W['head'] = hd2 * rig.R0['head']
    W['neck'] = chest * R.from_rotvec((chest.inv() * hd2).as_rotvec() * .5) * rig.R0['neck']
    for sd, s in (('L', 'l'), ('R', 'r')):
        rel = D['thorax'].inv() * D[s + 'clavicle']; W['shoulder.' + sd] = chest * rel * rig.R0['shoulder.' + sd]
        for b, src, a, c in (('upper_arm', 'humerus', 'humerus', 'radius'), ('forearm', 'radius', 'radius', 'wrist')):
            C = rot_between(rig.P0[{'upper_arm': 'forearm', 'forearm': 'hand'}[b] + '.' + sd] - rig.P0[b + '.' + sd], SP[SI[s + c]] - SP[SI[s + a]])
            W[b + '.' + sd] = D[s + src] * C * rig.R0[b + '.' + sd]
        # this data set carries the right arm 15-25 degrees too far out in nearly every clip (a fitting bias, the left one is too close):
        # shift each arm so that its middle position hangs naturally, keep all of its movement
        fw = chest.apply([0, 0, 1.0]); O = R.identity(n)
        for b, nxt, goal, lim in (('upper_arm', 'forearm', arm_ab[0], 16), ('forearm', 'hand', arm_ab[1], 30)):
            v = chest.inv().apply((O * W[b + '.' + sd]).apply(rig.off[nxt + '.' + sd])); dn = np.maximum(-v[:, 1], .02)
            ab = np.degrees(np.arctan2(sg_[sd] * v[:, 0], np.hypot(dn, v[:, 2]))); sh_ = goal - np.median(ab) if arm_fix is None else arm_fix[sd][0 if b == 'upper_arm' else 1]
            sh_ = float(np.clip(sh_, -lim, lim)); info0[f'arm_{b[:2]}{sd}'] = round(sh_, 1)
            O = R.from_rotvec(fw * sg_[sd] * np.radians(sh_)) * O if b == 'upper_arm' else R.from_rotvec(fw * sg_[sd] * np.radians(sh_)) * O
            W[b + '.' + sd] = O * W[b + '.' + sd]
        # hand: recorded wrist, damped; the forearm bone carries half of the roll so the wrist does not wring
        C = rot_between(rig.P0['f_middle1.' + sd] - rig.P0['hand.' + sd], SP[SI[s + 'fingers']] - SP[SI[s + 'hand']])
        fa = W['forearm.' + sd] * rig.R0['forearm.' + sd].inv() * rig.R0['hand.' + sd]
        hw = O * D[s + 'hand'] * C * rig.R0['hand.' + sd]
        rel = fa.inv() * hw; ax = np.array([0, 1.0, 0]); tw = twist_split(rel, ax); sw = rel * tw.inv()
        ta = np.unwrap(2 * np.arctan2(tw.as_quat()[:, 1], tw.as_quat()[:, 3])); ta -= 2 * np.pi * np.round(np.median(ta) / (2 * np.pi))
        g0['roll' + sd] = (float(np.degrees(ta.min())), float(np.degrees(ta.max())))
        ta = 1.35 * np.tanh(ta / 1.35)
        W['forearm.' + sd] = W['forearm.' + sd] * R.from_rotvec(np.outer(ta * .55, ax))
        sv = sw.as_rotvec(); mag = np.linalg.norm(sv, axis=1, keepdims=True); sv = sv * wrist * np.where(mag > 1e-6, np.tanh(mag / .8) * .8 / np.maximum(mag, 1e-6), 1)
        W['hand.' + sd] = fa * R.from_rotvec(sv) * R.from_rotvec(np.outer(ta, ax))
        for b, a, c in (('thigh', 'femur', 'tibia'), ('shin', 'tibia', 'foot')):
            C = rot_between(rig.P0[{'thigh': 'shin', 'shin': 'foot'}[b] + '.' + sd] - rig.P0[b + '.' + sd], SP[SI[s + c]] - SP[SI[s + a]])
            W[b + '.' + sd] = D[s + a] * C * rig.R0[b + '.' + sd]
        Cf = R.from_euler('z', 20 * sg_[sd], degrees=True)
        W['foot.' + sd] = D[s + 'foot'] * Cf * rig.R0['foot.' + sd]; W['toe.' + sd] = D[s + 'toes'] * Cf * rig.R0['toe.' + sd]
    # ---- root: scale by leg length
    sl = np.linalg.norm(SP[SI['ltibia']] - SP[SI['lfemur']]) + np.linalg.norm(SP[SI['lfoot']] - SP[SI['ltibia']])
    k = rig.leg / sl
    hipmid = D['root'].apply((SP[SI['lfemur']] + SP[SI['rfemur']]) / 2) + pos                      # source hip centre
    thm = (rig.P0['thigh.L'] + rig.P0['thigh.R']) / 2 - rig.P0['hips']
    root = hipmid * k - (W['hips'] * rig.R0['hips'].inv()).apply(thm)
    # ---- feet
    P, WW = rig.fk(W, root)
    info = {**info0, 'scale': k, 'roll': g0, 'contacts': {}}
    hs = {}                                                        # sole points in the bind frame of the foot
    for sd in 'LR':
        an = rig.P0['foot.' + sd]; ba = rig.P0['toe.' + sd]
        hs[sd] = dict(heel=np.array([an[0], 0, an[2] - .045]) - an, ball=np.array([ba[0], 0, ba[2]]) - an, tip=np.array([ba[0], 0, ba[2] + .06]) - ba)
    con = {}
    def clean(m, k=4): return binary_opening(binary_closing(np.pad(m, 6, mode='edge'), np.ones(6)), np.ones(k))[6:-6]
    for sd, s in (('L', 'l'), ('R', 'r')):
        an, to = FT[s + 'foot'], FT[s + 'toes']; za, zt = np.percentile(an[:, 0], 6), np.percentile(to[:, 0], 6)
        con[sd] = (clean((an[:, 1] < ((1.0 if run is True else run) if run else .5)) & (an[:, 0] < za + .06)), clean((to[:, 1] < ((1.3 if run is True else run * 1.3) if run else .6)) & (to[:, 0] < zt + .06)))
    # sole calibration: planted feet must be level on average
    def pts(sd, F, an): f = F * rig.R0['foot.' + sd].inv(); return an + f.apply(hs[sd]['heel']), an + f.apply(hs[sd]['ball'])
    F = {}; lift = []
    for sd in 'LR':
        F[sd] = W['foot.' + sd]
        for it in range(3):
            m = con[sd][0] & con[sd][1]
            if m.sum() < 5: break
            f = F[sd] * rig.R0['foot.' + sd].inv(); up = f[m].inv().apply(np.tile([0, 1.0, 0], (m.sum(), 1))).mean(0)
            F[sd] = f * rot_between([0, 1, 0], up) * rig.R0['foot.' + sd]
        W['foot.' + sd] = F[sd]
        h, b = pts(sd, F[sd], P['foot.' + sd]); lo = np.minimum(h[:, 1], b[:, 1]); m = con[sd][0] | con[sd][1]
        lift.append(np.median(lo[m]) if m.any() else None)
    # ground height: each planted sole sits at 0 (the two recorded feet can differ by 2-3 cm)
    lv_ = [x for x in lift if x is not None] or [0.0]; gl = float(np.mean(lv_)); root = root - [0, gl, 0]; P, WW = rig.fk(W, root)
    foot_dy = {sd: (0.0 if x is None else x - gl) for sd, x in zip('LR', lift)}; info['foot_dy'] = foot_dy
    tgt = {}; cw = {}
    for sd in 'LR':
        an = P['foot.' + sd] - [0, foot_dy[sd], 0]; h, b = pts(sd, W['foot.' + sd], an)
        ch, cb = con[sd]
        k1 = 9 if not run else 6
        # level the foot while heel and ball are both down
        both = ch & cb; lv = smooth_mask(both, k1); f = W['foot.' + sd] * rig.R0['foot.' + sd].inv()
        upv = f.apply([0, 1.0, 0]); ax = np.cross(upv, [0, 1.0, 0]); an_ = np.arctan2(np.linalg.norm(ax, axis=1), upv[:, 1]); ax = ax / np.maximum(np.linalg.norm(ax, axis=1, keepdims=True), 1e-9)
        f = R.from_rotvec(ax * (an_ * lv)[:, None]) * f
        # freeze the heading while it is planted
        yawf = np.unwrap(np.arctan2(f.apply([0, 0, 1])[:, 0], f.apply([0, 0, 1])[:, 2])); dy = np.zeros(n); wy = np.zeros(n)
        for a, e in runs(ch | cb):
            w_ = smooth_mask(np.isin(np.arange(n), np.arange(a, e)), k1); c = np.median(yawf[a:e]); dy += w_ * (c - yawf); wy += w_
        f = Ry(dy / np.maximum(wy, 1)) * f
        F[sd] = f * rig.R0['foot.' + sd]; h, b = pts(sd, F[sd], an)
        # pins: each contact holds one spot on the ground; heel and ball of one step share it (ball = heel + foot length while level)
        cor = np.zeros((n, 3)); ww = np.zeros(n)
        steps = [(a, e) for a, e in runs(ch | cb)]
        keys = []                                                    # (frame, correction)
        for a, e in steps:
            ih = [i for i in range(a, e) if ch[i]]; ib = [i for i in range(a, e) if cb[i]]; ibo = [i for i in ih if cb[i]]
            c = np.zeros((e - a, 3)); wt = np.zeros(e - a)
            if ibo or not (ih and ib): refb = np.median(b[ibo or ib], axis=0) if (ibo or ib) else None; refh = np.median(h[ibo or ih], axis=0) if (ibo or ih) else None
            else: refb = np.median(b[ib], axis=0); refh = np.median(h[ih], axis=0)
            if ibo:                                                 # make both pins exactly one rigid foot
                mid = ibo[len(ibo) // 2]; refh = refb + (h[mid] - b[mid])
            wh = smooth_mask(ch[a:e], 5) * ch.any(); wb_ = smooth_mask(cb[a:e], 5)
            if refh is None: wh = wh * 0
            if refb is None: wb_ = wb_ * 0
            s_ = np.maximum(wh + wb_, 1e-6)
            for w_, ref, p in ((wh, refh, h), (wb_, refb, b)):
                if ref is not None: c += w_[:, None] / s_[:, None] * (np.array([ref[0], 0, ref[2]]) - p[a:e])
            cor[a:e] = c; keys.append((a, e))
        # carry the correction smoothly through the swing
        if keys:
            m = np.zeros(n, bool)
            for a, e in keys: m[a:e] = True
            idx = np.where(m)[0]; fr = np.arange(n)
            for (a0, e0), (a1, e1) in zip(keys[:-1], keys[1:]):
                u = sm01((fr[e0:a1] - e0 + 1) / (a1 - e0 + 1))[:, None]; cor[e0:a1] = cor[e0 - 1] * (1 - u) + cor[a1] * u
            cor[:keys[0][0]] = cor[keys[0][0]]; cor[keys[-1][1]:] = cor[keys[-1][1] - 1]
            cor = gaussian_filter1d(cor, 1.2 if run else 1.6, axis=0, mode='nearest')
        tgt[sd] = an + cor
        h, b = h + cor, b + cor; clr = np.zeros(n)                      # swing: keep the sole visibly off the floor
        for a, e in runs(~(ch | cb)):
            u_ = (np.arange(a, e) - a + 1) / (e - a + 1); clr[a:e] = .022 * np.sin(np.pi * np.clip(u_, 0, 1)) ** .7
        pen = np.minimum(0, np.minimum(h[:, 1], b[:, 1]) - clr); tgt[sd][:, 1] -= gaussian_filter1d(pen, 1.5)
        cw[sd] = (ch, cb); info['contacts'][sd] = (ch, cb); info['cor' + sd] = float(np.abs(cor).max())
        # toes: flat on the ground while the ball is down, recorded bend otherwise
        flat = f.apply([0, 0, 1]); yw = np.arctan2(flat[:, 0], flat[:, 2]); Ty = Ry(yw) * rig.R0['toe.' + sd]
        free = f * R.from_euler('x', -np.radians(6)) * rig.R0['toe.' + sd]; wt = smooth_mask(cb, 5)
        W['toe.' + sd] = free * R.from_rotvec((free.inv() * Ty).as_rotvec() * wt[:, None])
    # ---- pelvis: must stay in reach of both feet
    l1 = np.linalg.norm(rig.P0['shin.L'] - rig.P0['thigh.L']); l2 = np.linalg.norm(rig.P0['foot.L'] - rig.P0['shin.L']); reach = (l1 + l2) * .9965
    # push-off: where the planted leg would be over-stretched, roll further over the ball of the foot instead of pulling the pelvis down
    P, _ = rig.fk(W, root)
    for sd in 'LR':
        ch, cb = con[sd]; w_ = smooth_mask(cb, 6) * (1 - smooth_mask(ch, 3) * .999); a_ = np.zeros(n); f0 = F[sd] * rig.R0['foot.' + sd].inv(); bl = tgt[sd] + f0.apply(hs[sd]['ball'])
        lat = f0.apply([1.0, 0, 0])
        def ank_(a): return bl - (R.from_rotvec(lat * a[:, None]) * f0).apply(hs[sd]['ball'])
        for it in range(30):
            ex = np.linalg.norm(ank_(a_) - P['thigh.' + sd], axis=1) - reach; a_ = np.minimum(a_ + np.radians(1.5) * (ex > 0) * w_, .6)
        a_ = gaussian_filter1d(a_, 2.5); tgt[sd] = ank_(a_); F[sd] = R.from_rotvec(lat * a_[:, None]) * F[sd]; info['roll_' + sd] = float(np.degrees(a_.max()))
    drop = np.zeros(n); wc = {sd: smooth_mask(con[sd][0] | con[sd][1], 5) for sd in 'LR'}      # a leg in the air never pulls the pelvis
    for it in range(3):
        P, _ = rig.fk(W, root - np.outer(drop, [0, 1, 0]))
        need = np.zeros(n)
        for sd in 'LR':
            d = tgt[sd] - P['thigh.' + sd]; hz = np.minimum(np.hypot(d[:, 0], d[:, 2]), reach * .999); vmax = np.sqrt(reach ** 2 - hz ** 2)
            need = np.maximum(need, (-d[:, 1] - vmax) * wc[sd])
        if need.max() < 1e-4: break
        nd = drop + need; drop = np.maximum(gaussian_filter1d(nd, 3), gaussian_filter1d(drop, 1)); info['drop'] = float(drop.max())
    root = root - np.outer(drop, [0, 1, 0]); P, _ = rig.fk(W, root)
    # ---- two-bone IK, knee plane from the recording
    for sd in 'LR':
        hip = P['thigh.' + sd]; d = tgt[sd] - hip; L = np.linalg.norm(d, axis=1); ls_ = (l1 + l2) * SOFT; lr_ = (l1 + l2) * .9992 - ls_; Lc = np.where(L > ls_, ls_ + lr_ * (1 - np.exp(-(L - ls_) / lr_)), L);   # soft stop: the knee never snaps straight
        u = d / L[:, None]
        kn0 = P['shin.' + sd] - hip; pole = kn0 - (kn0 * u).sum(1, keepdims=True) * u
        # when the leg is almost straight the recorded knee side is noise: lean on the foot heading
        ff = (F[sd] * rig.R0['foot.' + sd].inv()).apply([0, 0, 1]); ff = ff - (ff * u).sum(1, keepdims=True) * u; ff = nrm(ff)
        a_ = np.clip(np.linalg.norm(pole, axis=1) / .06, 0, 1)[:, None]; pole = nrm(nrm(pole) * a_ + ff * (1.15 - a_))
        ca = np.clip((l1 ** 2 + Lc ** 2 - l2 ** 2) / (2 * l1 * Lc), -1, 1); sa = np.sqrt(1 - ca ** 2)
        knee = hip + l1 * (u * ca[:, None] + pole * sa[:, None]); ank = hip + u * Lc[:, None]
        for b, a_p, b_p, nx in (('thigh', hip, knee, 'shin'), ('shin', knee, ank, 'foot')):
            cur = W[b + '.' + sd].apply(rig.off[nx + '.' + sd]); q = [rot_between(c, x) for c, x in zip(cur, b_p - a_p)]
            W[b + '.' + sd] = R.concatenate(q) * W[b + '.' + sd]
        W['foot.' + sd] = F[sd]; info['gap' + sd] = float((L - Lc).max())
    P, WW = rig.fk(W, root)
    info['tgt'] = tgt
    return W, root, info

def to_local(rig, W, root):
    P, WW = rig.fk(W, root); rots = {}
    for n in rig.names:
        p = rig.par[n]; rots[n] = (WW[n] if p is None else WW[p].inv() * WW[n]).as_quat()
    return rots, root - rig.base

# ================================================================ hands, eyelids
GRIP = {'relax': dict(index=(.28, .5, .3), middle=(.38, .62, .38), ring=(.46, .7, .42), pinky=(.5, .72, .42), thumb=(.1, .22, .25)),
        'run': dict(index=(.85, 1.2, .7), middle=(.95, 1.25, .75), ring=(1.02, 1.25, .75), pinky=(1.05, 1.2, .75), thumb=(.3, .45, .55))}
def fingers(rig, rots, W, grip='relax', t=None, seed=3):
    """relaxed curl that opens and closes a little with the arm swing (fingers trail the hand)"""
    n = len(W['hips']); rng = np.random.default_rng(seed)
    for sd in 'LR':
        sg = 1 if sd == 'L' else -1
        hv = np.gradient(W['hand.' + sd].apply([0, 1.0, 0]), axis=0) * FPS; hv = (hv * W['hand.' + sd].apply([0, 0, 1.0])).sum(1)
        lag = gaussian_filter1d(np.r_[np.full(4, hv[0]), hv[:-4]], 4); lag = np.tanh(lag / 3) * .12
        for f, cur in GRIP[grip].items():
            for i, c in enumerate(cur):
                b = f'f_{f}{i + 1}.{sd}'
                if b not in rig.R0: continue
                loc = rig.R0[rig.par[b]].inv() * rig.R0[b]; e = loc.as_euler('xyz')
                spread = .35 if (i == 0 and f != 'thumb') else 1.0        # the bind pose has splayed fingers: close the fan
                a = c * (1 + lag * (1 if i else .6) + .05 * np.sin(np.arange(n) / FPS * 1.3 + rng.uniform(0, 6)))
                rots[b] = R.from_euler('xyz', np.stack([a if f != 'thumb' else e[0] + a, np.full(n, e[1]), np.full(n, e[2] * spread)], 1)).as_quat()
def blinks(rots, g, n, every=2.7, start=.9, seed=5):
    """natural blinks from the model's own lid travel"""
    c = g.clip('blink'); rng = np.random.default_rng(seed); t = start; w = np.zeros(n); fr = np.arange(n) / FPS
    while t < n / FPS - .3:
        w = np.maximum(w, np.interp(fr, [t, t + .07, t + .11, t + .26], [0, 1, 1, 0])); t += every * rng.uniform(.7, 1.4)
    for sd in 'LR':
        tq, q, _ = c[('lid.' + sd, 'rotation')]; op, cl = R.from_quat(q[0]), R.from_quat(q[np.argmax([(R.from_quat(q[0]).inv() * R.from_quat(x)).magnitude() for x in q])])
        d = (op.inv() * cl).as_rotvec(); rots['lid.' + sd] = (op * R.from_rotvec(np.outer(sm01(w), d))).as_quat()
def bake(rig, W, root, grip='relax', blink=True):
    rots, rt = to_local(rig, W, root); fingers(rig, rots, W, grip)
    if blink: blinks(rots, rig.g, len(rt))
    return rots, rt

# ================================================================ loops
KEYB = ['root', 'thorax', 'head', 'lfemur', 'ltibia', 'lfoot', 'rfemur', 'rtibia', 'rfoot', 'lhumerus', 'lradius', 'rhumerus', 'rradius']
def find_cycle(D, lo, hi):
    """best (a, b) with one full gait cycle: smallest pose + pose-velocity difference"""
    n = len(D['root']); M = np.stack([D[k].as_matrix().reshape(n, 9) for k in KEYB], 1).reshape(n, -1); V = np.gradient(M, axis=0) * 6
    best = None
    for L in range(int(lo * FPS), int(hi * FPS) + 1):
        for a in range(2, n - L - 2):
            e = np.abs(M[a] - M[a + L]).mean() + np.abs(V[a] - V[a + L]).mean()
            if best is None or e < best[0]: best = (e, a, a + L)
    return best
def tile_cycle(D, pos, a, b, reps=5):
    """close the cycle a..b (the small mismatch is spread over the whole cycle) and repeat it"""
    L = b - a; D = dict(D); FT = D.pop('feet'); d = pos[b] - pos[a]; yaw = np.arctan2(d[0], d[2]); Y = R.from_euler('y', -yaw); u = np.arange(L) / L
    out = {}
    for k, v in D.items():
        v = Y * v; e = (v[b].inv() * v[a]).as_rotvec(); q = v[a:b] * R.from_rotvec(np.outer(u - .5, e)); out[k] = R.concatenate([q] * reps)
    p = Y.apply(pos - pos[a]) + [0, pos[a][1], 0]; dist = p[b][2] - p[a][2]
    c = p[a:b] - np.outer(u, [p[b][0] - p[a][0], p[b][1] - p[a][1], 0]); P = np.concatenate([c + [0, 0, dist * r] for r in range(reps)])
    out['feet'] = {k: np.concatenate([v[a:b]] * reps) for k, v in FT.items()}
    return out, P, L, dist

# ================================================================ checks
def quality(rig, rots, rt, contacts=None, speed=0.0, fps=FPS):
    """numbers for the things the eye catches: how far planted soles creep or sink, how jerky the joints are"""
    W = {}; P = {}
    for n in rig.names:
        p = rig.par[n]; q = R.from_quat(rots[n]) if n in rots else None
        if p is None: W[n] = q; P[n] = rt + rig.base
        else: P[n] = P[p] + W[p].apply(rig.off[n]); W[n] = W[p] * (q if q is not None else rig.R0[p].inv() * rig.R0[n])
    adv = np.outer(np.arange(len(rt)) / fps * speed, [0, 0, 1.0]); out = {}
    for sd in 'LR':
        f = W['foot.' + sd] * rig.R0['foot.' + sd].inv(); an, ba = rig.P0['foot.' + sd], rig.P0['toe.' + sd]
        h = P['foot.' + sd] + f.apply([0, -an[1], -.045]) + adv; b = P['toe.' + sd] + f.apply([0, -ba[1], 0]) + adv; slip = []; low = min(h[:, 1].min(), b[:, 1].min())
        for p, on in zip((h, b), contacts[sd]):
            for a, e in runs(on):
                if e - a > 4: slip.append(np.linalg.norm(np.ptp(p[a + 1:e - 1][:, [0, 2]], axis=0)))
        out[sd] = dict(slip_cm=round(100 * max(slip, default=0), 1), sink_cm=round(-100 * low, 1))
    jerk = {b: np.degrees(np.abs(np.diff((W[b][:-1].inv() * W[b][1:]).as_rotvec(), axis=0)).max()) * fps for b in ('hips', 'chest', 'head', 'thigh.L', 'thigh.R', 'shin.L', 'shin.R', 'forearm.L', 'forearm.R')}
    out['max_step_change_deg_s'] = {k: round(v) for k, v in jerk.items()}
    return out
