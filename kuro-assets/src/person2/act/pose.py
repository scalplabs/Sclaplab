"""Body acting for one KURO person: starts from a recorded clip, then arms, head, eyes and every finger are directed on top of it."""
import sys, os; sys.path[:0]=['/home/user/work/act','/home/user/sclaplab/kuro-assets/src/person2','/home/user/sclaplab/kuro-assets/src']
os.environ.setdefault('P2_WORK','/home/user/work/p9/')
from build import *; import mocap_retarget as MR; from hand import *; from scipy.ndimage import gaussian_filter1d as gf
FP = 30; dot = lambda a, b: (a * b).sum(-1, keepdims=True); rv = lambda ax, d: R.from_rotvec(np.multiply.outer(np.radians(d), np.asarray(ax, float)))
ease = lambda x: (lambda t: t * t * t * (t * (6 * t - 15) + 10))(np.clip(x, 0, 1))
def keys(t, ks):
    """[(time, value)] -> smooth curve that rests on every key"""
    ks = [(a, np.asarray(b, float)) for a, b in ks]; o = np.zeros((len(t),) + ks[0][1].shape) + ks[0][1]
    for (a, x), (b, y) in zip(ks[:-1], ks[1:]): u = ease((t - a) / (b - a)); m = t >= a; o[m] = (x + np.multiply.outer(u, y - x))[m]
    return o
def slerp(a, b, w): return a * R.from_rotvec((a.inv() * b).as_rotvec() * np.asarray(w)[:, None])
def basis(x, y):                                                       # frames from two direction arrays (y kept)
    y = nrm(y); z = nrm(np.cross(x, y)); return np.stack([np.cross(y, z), y, z], -1)
class Person:
    def __init__(s, who):
        s.who = who; s.cfg = CAST[who]; s.V, s.fl, s.rig, s.G, s.W, s.b = body(s.cfg); s.old = MR.Rig(Glb(OLD)); s.H = {d: Hand(s.rig.names, s.rig.P, s.rig.T, s.rig.B, s.W, d) for d in 'LR'}; s.clips = []
    def base(s, clip, t0, t1, mirror=False, **k):
        D, p = MR.load(clip, t0, t1, mirror); W, root, info = MR.retarget(s.old, D, p, verbose=False, **k); rots, rt = MR.bake(s.old, W, root); n = '_base'; t = np.arange(len(rt)) / MR.FPS; s.G.add_clip(n, t, rots, {'hips': rt}); return Act(s, Clip(s.rig, s.G, n), t[-1]).stretch()
    def old_clip(s, name): c = Clip(s.rig, s.G, name); return Act(s, c, c.T)
class Act:
    def __init__(s, per, c, T):
        s.p, s.rig = per, per.rig; s.n = int(T * FP) + 1; s.t = np.arange(s.n) / FP; q = {n: R.from_quat([c.quat(n, x) for x in s.t]) for n in s.rig.names}; s.root = np.array([c.hips(x) for x in s.t]); W = {}; s.D = {}; s.morph = {}
        for n in s.rig.names: p = s.rig.par[n]; W[n] = W[p] * q[n] if p else q[n]; s.D[n] = W[n] * s.rig.W[n].inv()
        s.rel = {n: (s.D[s.rig.par[n]].inv() * s.D[n] if s.rig.par[n] else s.D[n]) for n in s.rig.names}; s.fk()
    def fk(s):
        s.D, s.P = {}, {}
        for n in s.rig.names:
            p = s.rig.par[n]; s.D[n] = s.D[p] * s.rel[n] if p else s.rel[n]; s.P[n] = s.P[p] + s.D[p].apply(s.rig.P[n] - s.rig.P[p]) if p else s.root.copy()
        return s
    def setD(s, n, D): s.rel[n] = s.D[s.rig.par[n]].inv() * D if s.rig.par[n] else D
    def turn(s, n, r, w=None):
        """extra turn of a bone in world axes (on top of what it does)"""
        r = r if w is None else R.from_rotvec(r.as_rotvec() * np.asarray(w)[:, None]); s.setD(n, r * s.D[n]); return s.fk()
    def hand(s, sd, a, w=None):
        for n, r in s.p.H[sd].rel(a).items(): r = r if len(np.shape(r.as_quat())) == 2 else R.from_quat(np.tile(r.as_quat(), (s.n, 1))); s.rel[n] = r if w is None else slerp(s.rel[n], r, w)
        return s.fk()
    def legs(s, tgt, F=None):
        """keeps the ankles at tgt[sd] (n,3) and the feet as they were when the hips move"""
        for d in 'LR':
            f = 'foot.' + d; Df = s.D[f] if F is None else F[d]; Dt = s.D['toe.' + d]; a = s.P['thigh.' + d]; rg = s.rig; l1 = np.linalg.norm(rg.P['shin.' + d] - rg.P['thigh.' + d]); l2 = np.linalg.norm(rg.P[f] - rg.P['shin.' + d]); v = tgt[d] - a; L = np.linalg.norm(v, axis=1, keepdims=True); Lc = np.minimum(L, (l1 + l2) * .9985); u = v / L
            kn = s.P['shin.' + d] - a; po = kn - dot(kn, u) * u; ff = Df.apply([0, 0, 1.]); ff = ff - dot(ff, u) * u; k = np.clip(np.linalg.norm(po, axis=1, keepdims=True) / .05, 0, 1); po = nrm(nrm(po) * k + nrm(ff) * (1.1 - k)); ca = np.clip((l1 ** 2 + Lc ** 2 - l2 ** 2) / (2 * l1 * Lc), -1, 1); K = a + l1 * (u * ca + po * np.sqrt(1 - ca ** 2)); A = a + u * Lc
            for n, q, x in (('thigh.' + d, 'shin.' + d, K - a), ('shin.' + d, f, A - K)): c = s.D[n].apply(rg.P[q] - rg.P[n]); s.setD(n, R.concatenate([MR.rot_between(i, j) for i, j in zip(c, x)]) * s.D[n]); s.fk()
            s.setD(f, Df); s.fk(); s.setD('toe.' + d, Dt); s.fk()
        return s
    def stretch(s, k=.9975):
        """the recorded legs are a little shorter than these: raise the hips until the standing knee is as straight as the actor's"""
        rg = s.rig; tg = {d: s.P['foot.' + d].copy() for d in 'LR'}; F = {d: s.D['foot.' + d] for d in 'LR'}; av = []
        for d in 'LR': l = np.linalg.norm(rg.P['shin.' + d] - rg.P['thigh.' + d]) + np.linalg.norm(rg.P['foot.' + d] - rg.P['shin.' + d]); v = s.P['thigh.' + d] - tg[d]; hz = np.hypot(v[:, 0], v[:, 2]); av.append(np.where(tg[d][:, 1] < tg[d][:, 1].min() + .04, np.sqrt(np.maximum((k * l) ** 2 - hz ** 2, 0)) - v[:, 1], 9))
        a = float(np.clip(np.percentile(np.min(av, 0), 8), 0, .08)); print('hips up mm', round(a * 1000)); s.root = s.root + [0, a, 0]; s.fk(); return s.legs(tg, F)
    def widen(s, w=.032, out=6):
        """feet a little apart and turned out"""
        f = s.D['hips'].apply([0, 0, 1.]).mean(0); f[1] = 0; f = nrm(f); l = np.array([f[2], 0, -f[0]]); tg = {}; F = {}; To = {}
        for d, sg in (('L', 1), ('R', -1)): q = R.from_rotvec([0, sg * np.radians(out), 0]); tg[d] = s.P['foot.' + d] + l * sg * w; F[d] = q * s.D['foot.' + d]; To[d] = q * s.D['toe.' + d]
        s.root = s.root - [0, w * .12, 0]; s.fk(); s.legs(tg, F)
        for d in 'LR': s.setD('toe.' + d, To[d]); s.fk()
        return s
    def sway(s, x, z=0., yaw=0., drop=.18):
        """weight goes onto one leg: x > 0 = to the person's left (metres). The free knee softens, the pelvis tips, the trunk stays over it"""
        tg = {d: s.P['foot.' + d].copy() for d in 'LR'}; F = {d: s.D['foot.' + d] for d in 'LR'}; To = {d: s.D['toe.' + d] for d in 'LR'}; f = s.D['hips'].apply([0, 0, 1.]); f[:, 1] = 0; f = nrm(f); l = np.stack([f[:, 2], f[:, 1] * 0, -f[:, 0]], 1); x = np.broadcast_to(np.asarray(x, float), (s.n,)); z = np.broadcast_to(np.asarray(z, float), (s.n,)); yaw = np.broadcast_to(np.asarray(yaw, float), (s.n,))
        th = s.D['chest']; hd = s.D['head']; nk = s.D['neck']; s.root = s.root + l * x[:, None] + f * z[:, None] - np.outer(np.abs(x) * drop, [0, 1, 0]); tip = R.from_rotvec(f * np.radians(x * 130)[:, None]); s.setD('hips', R.from_rotvec(np.outer(np.radians(yaw), [0, 1., 0])) * tip * s.D['hips']); s.fk()
        s.setD('spine', slerp(s.D['spine'], th * R.from_rotvec((th.inv() * s.D['spine']).as_rotvec()), np.full(s.n, .5))); s.fk(); s.setD('chest', R.from_rotvec(-f * np.radians(x * 45)[:, None]) * th); s.fk(); s.setD('neck', nk); s.fk(); s.setD('head', hd); s.fk(); return s.legs(tg, F)
    def arm(s, sd, wrist, Dh, pole, w=None, clav=None, roll=.55):
        """hand to a place and direction; the elbow points along pole, the forearm carries part of the roll, the shoulder blade helps"""
        rg = s.rig; ua, fa, h, sh = (x + '.' + sd for x in ('upper_arm', 'forearm', 'hand', 'shoulder')); old = {n: s.D[n] for n in (sh, ua, fa, h)}; sg = 1 if sd == 'L' else -1
        if clav is not None: up, fwd = clav; C = s.D['chest']; s.setD(sh, C * (rv([0, 0, sg], np.broadcast_to(up, s.n)) * rv([0, -sg, 0], np.broadcast_to(fwd, s.n)))); s.fk()
        a = s.P[ua]; u0, f0 = rg.P[fa] - rg.P[ua], rg.P[h] - rg.P[fa]; l1, l2 = np.linalg.norm(u0), np.linalg.norm(f0); v = wrist - a; L = np.linalg.norm(v, axis=1, keepdims=True); m = (l1 + l2) * .995; s.over = float((L - m).max()); L = np.minimum(L, m); u = nrm(v); po = np.broadcast_to(np.asarray(pole, float), (s.n, 3)); po = nrm(po - dot(po, u) * u)
        ca = np.clip((l1 ** 2 + L ** 2 - l2 ** 2) / (2 * l1 * L), -1, 1); E = a + l1 * (u * ca + po * np.sqrt(1 - ca ** 2)); Wr = a + u * L; x, y = nrm(E - a), nrm(Wr - E); hb = nrm(np.cross(u0, f0)); hp = np.cross(x, y); q = np.linalg.norm(hp, axis=1, keepdims=True); hp = nrm(np.where(q > 1e-3, hp, np.cross(po, u)))
        fr = lambda d, hh: np.stack([hh, d, np.cross(hh, d)], -1); B1, B2 = fr(nrm(u0), hb), fr(nrm(f0), hb); D1 = R.from_matrix(fr(x, hp) @ B1.T); D2 = R.from_matrix(fr(y, hp) @ B2.T); r = (D2.inv() * Dh); tw = r.as_quat(); ax = nrm(f0); an = 2 * np.arctan2(tw[:, :3] @ ax, tw[:, 3]); an = np.unwrap((an + np.pi) % (2 * np.pi) - np.pi); s.twist = np.degrees([an.min(), an.max()]); D2 = D2 * R.from_rotvec(np.outer(an * roll, ax))
        new = {sh: s.D[sh], ua: D1, fa: D2, h: Dh}
        if w is None: s.setD(ua, D1); s.fk(); s.setD(fa, D2); s.fk(); s.setD(h, Dh)
        else:                                                             # blend joint by joint from the motion below
            par = {sh: 'chest', ua: sh, fa: ua, h: fa}
            for n in (sh, ua, fa, h): s.rel[n] = slerp((s.D['chest'] if n == sh else old[par[n]]).inv() * old[n], (s.D['chest'] if n == sh else new[par[n]]).inv() * new[n], w)
        return s.fk()
    def look(s, tgt, w=1., head=.62, sm=5, tilt=0.):
        """eyes on a point, the head turns most of the way (a little later than the eyes)"""
        w = np.broadcast_to(np.asarray(w, float), (s.n,)); e = (s.P['eye.L'] + s.P['eye.R']) / 2; C = s.D['chest']; f = nrm(C.inv().apply(tgt - e)); yaw, pit = np.arctan2(f[:, 0], f[:, 2]), np.arcsin(-f[:, 1]); yw, pt = gf(yaw, sm, mode='nearest') * head, gf(pit, sm, mode='nearest') * head
        hd = C * R.from_euler('YXZ', np.stack([yw, pt, np.broadcast_to(np.radians(tilt), s.n)], 1)); res = R.from_rotvec((R.identity(s.n) * C.inv() * s.D['head']).as_rotvec() * 0); D0 = slerp(s.D['head'], hd, w); rel = C.inv() * D0; s.setD('neck', C * R.from_rotvec(rel.as_rotvec() * .5)); s.fk(); s.setD('head', D0); s.fk()
        for d in 'LR': g = nrm(s.D['head'].inv().apply(tgt - s.P['eye.' + d])); y, p = np.arctan2(g[:, 0], g[:, 2]), np.arcsin(-g[:, 1]); s.rel['eye.' + d] = R.from_rotvec(R.from_euler('YX', np.stack([np.clip(y, -.55, .55), np.clip(p, -.4, .5)], 1)).as_rotvec() * w[:, None]); s.lidp = np.clip(p, 0, .5) * w
        return s.fk()
    def grab(s, sd, X, c, Xw, cw):
        """where the wrist must be so that an object held at (X, c) in the hand's bind space stands at (Xw, cw) in the world"""
        D = R.from_matrix(Xw @ X.T); return cw + D.apply(s.p.H[sd].o - c), D
    def mats(s, i):
        M_ = np.zeros((len(s.rig.names), 4, 4)); M_[:, 3, 3] = 1
        for k, n in enumerate(s.rig.names): A = s.D[n][i].as_matrix(); M_[k, :3, :3] = A; M_[k, :3, 3] = s.P[n][i] - A @ s.rig.P[n]
        return M_
    def save(s, name, extras=None):
        """back to a KURO clip (local rotations), eyelids and face included"""
        rg = s.rig; W = {n: s.D[n] * rg.W[n] for n in rg.names}; q = {n: (W[rg.par[n]].inv() * W[n] if rg.par[n] else W[n]).as_quat() for n in rg.names}; G = s.p.G; c0 = Clip(rg, G, 'idle'); lid = getattr(s, 'blinks', None); MR.blinks.__defaults__; Q = {}; MR.FPS, f = FP, MR.FPS; MR.blinks(Q, s.p.old.g, s.n, seed=len(name)); MR.FPS = f
        for d in 'LR':
            op = R.from_quat(MR.Glb.clip(s.p.old.g, 'blink')[('lid.' + d, 'rotation')][1][0]); b = R.from_quat(Q['lid.' + d]); dv = (op.inv() * b).as_rotvec()
            cl = getattr(s, 'lidp', np.zeros(s.n)); full = MR.Glb.clip(s.p.old.g, 'blink')[('lid.' + d, 'rotation')][1]; mx = max(((op.inv() * R.from_quat(x)).as_rotvec() for x in full), key=np.linalg.norm); k = np.maximum(np.linalg.norm(dv, axis=1) / np.linalg.norm(mx), np.clip(cl / .5, 0, 1) * .40); q['lid.' + d] = (R.from_quat(c0.quat('lid.' + d, 0.)) * R.from_rotvec(np.outer(k, mx))).as_quat()
        k = c0.k; rt = np.stack([s.root[:, 0] / k, s.root[:, 1] / k, (s.root[:, 2] - rg.P['hips'][2]) / k + c0.z0], 1); name = 'act_' + name; G.add_clip(name, s.t, q, {'hips': rt}, extras); s.p.clips = [n for n in s.p.clips if n != name] + [name]
        if s.morph:
            nm = [m for m in G.g['meshes'] if m['name'] == 'mh_body'][0]['extras']['targetNames']; w = np.zeros((s.n, len(nm)))
            for a, v in s.morph.items(): w[:, nm.index(a)] = v
            an = G.g['animations'][-1]; an['samplers'].append({'input': an['samplers'][0]['input'] if False else G._add(s.t.reshape(-1, 1), 'SCALAR'), 'output': G._add(w.reshape(-1, 1), 'SCALAR'), 'interpolation': 'LINEAR'}); an['channels'].append({'sampler': len(an['samplers']) - 1, 'target': {'node': G.idx['mh_body'], 'path': 'weights'}})
        c = Clip(rg, G, name); e = max(np.abs((c.pose(s.t[i]) - s.mats(i))[[k_ for k_, n_ in enumerate(rg.names) if 'lid' not in n_]]).max() for i in (0, s.n // 2, s.n - 1)); print(name, s.n, 'frames, round trip error', round(e, 5)); return s
def store(p, path): p.G.g['animations'] = [a for a in p.G.g['animations'] if a['name'] in ('idle', 'walk_real') or a['name'].startswith('act_')]; p.G.save(path)
def show(s, ts, cams, out, props=(), size=360, smp=6, cloth=None):
    """sheet: body only, at a few times. cams: (dir, centre bone or point, offset, width). props: fn(i) -> list of meshes"""
    import hview; from PIL import Image; import cloth as C
    b = s.p.b; F, _ = C.quads(b['sizes'], b['fv'], b['fuv']); F = F[b['keep'][F].all(1)]; rows = []
    for t in ts:
        i = min(int(t * FP), s.n - 1); V = lbs(s.rig.B, s.p.W, s.mats(i)); cs = [(d, (0, 1, .001), (s.P[c][i] if isinstance(c, str) else np.array(c)) + np.array(o), wd) for d, c, o, wd in cams]; hview.view([(V, F, (.8, .55, .42))] + [m for f in props for m in f(i)], cs, '/tmp/row.png', size, smp); rows.append(Image.open('/tmp/row.png').copy())
    im = Image.new('RGB', (rows[0].width, size * len(rows))); [im.paste(r, (0, size * k)) for k, r in enumerate(rows)]; im.save(out)
