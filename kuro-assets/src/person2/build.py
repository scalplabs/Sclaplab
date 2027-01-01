"""python build.py <who> prep|sim|glb   - builds glb for one person (see cast.py)"""
import sys, os, json, pickle, time
from suit import *
import hair as HR, cloth as C
from glbout import Out
from cast import CAST
WK = os.environ.get('P2_WORK', '/home/user/work/p2/'); CLIPS = os.environ.get('KURO_CLIPS', '/home/user/work/o/b7.glb'); TX = M.A + 'textures/'; FPS = 30
os.makedirs(WK, exist_ok=True); me = os.path.dirname(os.path.abspath(__file__))
def close_lips(V, W, rig, fl, k_=1.):
    """brings the inner edges of the lips together (the base mesh leaves a slit)"""
    B = (V - [0, fl, 0]) / 10; e = rig.P['eye.L']; k = W[:, rig.names.index('jaw')]; z = (np.abs(B[:, 0]) < .034) & (B[:, 2] > rig.P['jaw'][2] + .045) & (np.abs(B[:, 1] - (e[1] - .075)) < .03); up = np.where(z & (k < .3))[0]; lo = np.where(z & (k > .5))[0]
    if not len(up) or not len(lo): return V
    y = np.median([B[up[np.abs(B[up, 0]) < .012], 1].min(), B[lo[np.abs(B[lo, 0]) < .012], 1].max()]); w = lambda i: np.exp(-((B[i, 1] - y) / .006) ** 2) * np.clip((B[i, 2] - B[lo, 2].max() + .03) / .01, 0, 1); V = V.copy(); V[lo, 1] += w(lo) * .011 * k_; V[up, 1] -= w(up) * .005 * k_; return V
def lopsided(mix, seed, k):
    """no face is the same on both sides: small random differences, fixed per person"""
    r = np.random.default_rng(seed * 7 + 5); N = M.pack('targets.pack')[0]['targets']
    for a, b, w in (('eyes/{s}-eye-height2-decr', 'eyes/{s}-eye-height2-incr', .22), ('eyes/{s}-eye-corner2-down', 'eyes/{s}-eye-corner2-up', .25), ('eyes/{s}-eye-eyefold-angle-down', 'eyes/{s}-eye-eyefold-angle-up', .3), ('cheek/{s}-cheek-volume-decr', 'cheek/{s}-cheek-volume-incr', .22), ('cheek/{s}-cheek-bones-decr', 'cheek/{s}-cheek-bones-incr', .25), ('ears/{s}-ear-scale-decr', 'ears/{s}-ear-scale-incr', .2), ('ears/{s}-ear-wing-decr', 'ears/{s}-ear-wing-incr', .25), ('mouth/mouth-trans-in', 'mouth/mouth-trans-out', .12), ('nose/nose-trans-in', 'nose/nose-trans-out', .10)):
        s = 'lr'[r.integers(2)]; v = r.uniform(.45, 1) * w * k * r.choice([-1, 1]); n = (a if v < 0 else b).format(s=s)
        if n in N: mix[n] = mix.get(n, 0) + abs(v)
def body(cfg):
    mix = M.macro(**cfg['macro']); mix.update(face_mix(cfg.get('face', {}))); lopsided(mix, cfg.get('skin_detail', {}).get('seed', 1), cfg.get('lopsided', 1.)); V = rescale(M.morph(mix), cfg.get('scale')); shp = M.proxy(find('shoes', cfg['shoes'])['file'], V); fl = shp['P'][:, 1].min(); rig = Rig2(V, fl); G = Glb(CLIPS); relax_hands(rig, Clip(rig, G, 'walk_real'), 0.); W = rig.weights(); rig.gait = cfg.get('gait')
    V = close_lips(V, W, rig, fl, cfg.get('lips', 1.))
    b = M.base_mesh((V - [0, fl, 0]) / 10); b['keep'] = b['regions'] != 255; return V, fl, rig, G, W, b
def setup(who):
    cfg = CAST[who]; V, fl, rig, G, W, b = body(cfg); g = garment('outfits', cfg['outfit'], V, fl, W); sh = garment('shoes', cfg['shoes'], V, fl, W); tailoring(cfg, g, rig, W); s = suit(rig, g, b, W, sh, cfg.get('level', 1), cfg.get('fit')); return cfg, V, fl, rig, G, W, b, g, sh, s
def TLn(rig, p):
    d = 'L' if p[0] > 0 else 'R'; return nrm(rig.P['hand.' + d] - rig.P['forearm.' + d])
def tailoring(cfg, g, rig, W):
    import tailor as TL
    q = PARTS[g['name']]; ch, _ = charts(g); hip = rig.P['hips'][1]
    if cfg.get('shorts'):
        import runner as RN
        RN.shorts(g, ch, q['trs'], rig, *cfg['shorts']); dl = np.asarray(g['delete']); g['delete'] = dl[rig.B[dl, 1] > hip - .10]
    hip = hip; neck = rig.P['neck'][1]; lo = cfg.get('longer')
    if lo: TL.lengthen(g, ch, q['skirt'] if q.get('skirt') else q['back'] + q['front'], hip + .14, rig.P['shin.L'][1] + lo[0], lo[1], rig.P['hips'])
    if lo and not q.get('skirt'):                                        # a long coat hangs on the thighs, not only on the hips
        from scipy.spatial import cKDTree
        top = hip + .14; i = np.where(np.isin(ch, q['back'] + q['front']) & (g['P'][:, 1] < top))[0]; bi = np.where((rig.B[:, 1] > .25) & (rig.B[:, 1] < top + .05) & (np.abs(rig.B[:, 0]) < .26) & (W[:, [rig.names.index(n) for n in ('hips', 'spine', 'thigh.L', 'thigh.R')]].sum(1) > .8))[0]; d_, j_ = cKDTree(rig.B[bi]).query(g['P'][i], k=60); wt_ = np.exp(-(d_ / .07) ** 2) + 1e-6; Wn = (W[bi[j_]] * wt_[:, :, None]).sum(1) / wt_.sum(1)[:, None]; t_ = np.clip((top - g['P'][i, 1]) / .16, 0, 1)[:, None]; g['W'][i] = g['W'][i] * (1 - t_) + Wn * t_
    if cfg.get('boxy'):                                                # waist filled out: each side runs straight from bust to hem
        P = g['P'] = g['P'].copy(); i = np.where(np.isin(ch, q['back'] + q['front']) | ((np.abs(P[:, 0]) < .06) & (P[:, 2] > 0) & (P[:, 1] < neck - .1) & (P[:, 1] > hip - .02) & ~np.isin(ch, q.get('skirt', [])) & ~np.isin(ch, q['slv'])))[0]; c_ = rig.P['hips'] * [0, 0, 1] + [0, 0, .01]; an = np.arctan2(P[i, 0], P[i, 2] - c_[2]); r_ = np.hypot(P[i, 0], P[i, 2] - c_[2]); cand_ = np.arange(hip + .20, neck - .10, .01); yb = cand_[np.argmax([np.percentile(np.abs(P[i, 0][np.abs(P[i, 1] - q_) < .012]), 97) for q_ in cand_])]; yh = P[i, 1].min() + .02; A_ = np.linspace(-np.pi, np.pi, 33); rad = lambda yq, wd: np.array([np.percentile(r_[(np.abs(P[i, 1] - yq) < wd) & (np.abs(np.angle(np.exp(1j * (an - a)))) < .35)], 85) for a in A_]); rb_, rh_ = np.interp(an, A_, rad(yb, .03)), np.interp(an, A_, rad(yh, .03)); u_ = np.clip((yb - P[i, 1]) / (yb - yh), 0, 1); want = (rb_ * (1 - u_) + rh_ * u_) * cfg['boxy']; k_ = np.where((P[i, 1] < yb), np.clip(want / r_, .95, 9), 1.); P[i, 0] *= k_; P[i, 2] = c_[2] + (P[i, 2] - c_[2]) * k_
    ref = np.where(np.isin(ch, q['back'] + q['front']))[0]; f = lambda x, y, o: TL.front(g, ref, x, y, off=o)
    it = [(*TL.tie(f, neck + p[0], hip + p[1]), c) if k == 'tie' else (*TL.slab(f, p[0], neck + p[1], p[2], p[3], *p[4:]), c) for k, c, p in cfg.get('sew', [])]
    if g['name'] == 'male_elegantsuit01':                                # real collar, pocket flaps, chest pocket
        ch, on = charts(g); P = g['P']; sm = [i for i, o_ in enumerate(on) if o_ & {2, 4, 5} and o_ & {3, 6}]; me_ = dict(uv=(.165, .70)); J_ = P[ref]; h_ = rig.P['hips'][1]; nk = rig.P['neck']
        for c_ in (17, 18, 19, 20):                                       # shirt cuffs stay inside the sleeves
            i = np.where(ch == c_)[0]; o_ = P[i].mean(0); ax_ = TLn(rig, o_); r_ = P[i] - o_; al = r_ @ ax_; g['P'][i] = o_ + np.outer(al, ax_) + (r_ - np.outer(al, ax_)) * (1 - .07 * np.clip((.012 - al) / .012, 0, 1))[:, None]
        u2 = np.zeros(len(g['uv']), int); u2[g['fuv']] = g['fv']; at = lambda x_, y_: P[u2[np.hypot(g['uv'][:, 0] - x_ / 1400, 1 - g['uv'][:, 1] - y_ / 1400).argmin()]]
        it.append((*TL.collar(J_, None, nk, nk[1] - .085, path=P[sm]), me_))
        for a_, b_, sg in ((at(605, 520), at(680, 525), -1), (at(945, 520), at(877, 530), 1)): dn = np.array([0, -.050, 0]); it.append((*TL.flap(J_, (a_, b_, b_ + dn, a_ + dn), 0), me_))
        w_ = np.array([.066, nk[1] - .215, 0]); w_[2] = f(w_[0] + .05, w_[1], 0.)[2]; it.append((*TL.flap(J_, (w_ + [.098, .012, 0], w_, w_ - [0, .024, 0], w_ + [.098, -.012, 0]), 0, off=.0055, m=4), me_))
    if it: TL.sew(g, it, ref)
def elbows(s, rig, r, P, n=14):
    """the sleeve runs in one soft curve over the elbow instead of a knob"""
    if np.abs(s['P'][s['lab'][:, 1] > .5, 0]).max() < rig.P['forearm.L'][0] + .03: return r
    w = ((s['lab'][:, 1] > .5) * np.exp(-((np.abs(s['P'][:, 0]) - rig.P['forearm.L'][0]) / .065) ** 2))[:, None]; i = np.where(w[:, 0] > .02)[0]; A = s['Sm'][i]; wi = .6 * w[i]
    for f in range(len(r)):
        X = lbs(s['P'] + r[f], s['W'], P[f]); X0 = X.copy()
        for _ in range(n): X[i] += wi * (A @ X - X[i])
        r[f] = inv_lbs(X, s['W'], P[f]) - s['P']
    return r
def ride(X, X0, i, nb):
    """pockets and flaps turn with the piece of cloth they are sewn to"""
    a = X0[nb]; b = X[nb]; ca, cb = a.mean(1), b.mean(1); H = np.einsum('nki,nkj->nij', a - ca[:, None], b - cb[:, None]); na = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0])
    U, S, Vt = np.linalg.svd(H); dt = np.sign(np.linalg.det(np.einsum('nij,njk->nik', Vt.transpose(0, 2, 1), U.transpose(0, 2, 1)))); Vt = Vt.copy(); Vt[:, 2] *= dt[:, None]; R = np.einsum('nji,nkj->nik', Vt, U)
    X = X.copy(); X[i] = cb + np.einsum('nij,nj->ni', R, X0[i] - ca); return X
def tuck(s, cl, r, P, gap=.014):
    """trousers that poke out through the long coat go back under it (every frame, before the folds are packed)"""
    from scipy.spatial import cKDTree
    J, c = cl.over[0], np.asarray(cl.over[1]); T = np.where(s['lab'][:, 2] > .5)[0]; Sm = s['Sm']; mx = 0
    Jl = J[s['low'][J, 0] > .3]; lw = s['low'][Jl, 0]
    for f in range(len(r)):
        X = lbs(s['P'] + r[f], s['W'], P[f]); D = np.zeros_like(X)
        for it in range(5 if cl.caps else 0):                            # smoothing let the coat sink into the legs again
            Y = X + D; Z = Y.copy(); c_, f_ = C.ring(cl.caps, lbs(s['BP'], s['BW'], P[f])); C.legs(Z, cl.caps['J'], cl.caps['side'], c_, cl.caps['R'], f_, .017); D += Z - Y
            for _ in range(2): D[Jl] = (.5 * D + .5 * (Sm @ D))[Jl]
        for it in range(0 if cl.caps else 4):                            # first the coat hem comes out from inside the thigh
            Y = X + D; N = C.normals(Y, s['F']); d, i = cKDTree(Y[T]).query(Y[Jl], k=4); n = N[T][i].mean(1); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; h = ((Y[Jl] - Y[T][i].mean(1)) * n).sum(1)
            on = (h < .010) & (h > -.05) & (d[:, 0] < .055) & ((n * N[Jl]).sum(1) > .15); D[Jl] += (np.clip(.010 - h, 0, .02) * on * lw)[:, None] * n
            for _ in range(3): D[Jl] = (.5 * D + .5 * (Sm @ D))[Jl]
        if cl.caps:                                                      # trousers swinging wider than the leg slices are drawn in where the coat covers them
            c_, _ = C.ring(cl.caps, lbs(s['BP'], s['BW'], P[f])); R = cl.caps['R']; Y = X + D; dc = cKDTree(Y[J]).query(Y[T])[0]; cov = np.clip((.10 - dc) / .05, 0, 1)
            for l, sg in ((0, 1), (1, -1)):
                m = np.where(s['P'][T, 0] * sg > 0)[0]; A = c_[l, :-1]; B_ = c_[l, 1:] - A; q = Y[T[m]][:, None] - A[None]; tt = (q * B_).sum(2) / (B_ ** 2).sum(1); tc = np.clip(tt, 0, 1); e = q - tc[..., None] * B_; dd = np.linalg.norm(e, axis=2); ex = dd - R[l, :-1] * (1 - tc) - R[l, 1:] * tc; k = ex.argmin(1); a_ = np.arange(len(m)); ok = (tt[a_, k] > 0) & (tt[a_, k] < 1) | ((k > 0) & (k < len(A) - 1)); w = np.maximum(ex[a_, k] - .002, 0) * ok * cov[m]; mx = max(mx, w.max()); D[T[m]] -= (w / dd[a_, k])[:, None] * e[a_, k]
        for it in range(3):
            Y = X + D; N = C.normals(Y, s['F']); d, i = cKDTree(Y[J]).query(Y[T], k=3); e = Y[T][:, None] - Y[J][i]; n = N[J][i]
            h = (e * n).sum(2); lat = np.sqrt(np.maximum(d ** 2 - h ** 2, 0)); w = 1 / (d ** 2 + 1e-6); w /= w.sum(1, keepdims=True)
            near = np.clip((.040 - lat.min(1)) / .018, 0, 1) * (np.abs(h[:, 0]) < .08); over = np.maximum((h * w).sum(1) + gap, 0) * near; mx = max(mx, over.max() if not it else 0)
            step = np.zeros_like(X); step[T] = -over[:, None] * (n * w[..., None]).sum(1); D += step
        for _ in range(2): D[T] = (.5 * D + .5 * (Sm @ D))[T]
        X = X + D
        if cl.ride is not None: X = ride(X, lbs(s['P'], s['W'], P[f]), *cl.ride); D = 0
        r[f] = inv_lbs(X + D, s['W'], P[f]) - s['P']
    return mx
def loops(c): a, b = c.pose(0), c.pose(c.T); return np.abs(a - b).max() < .02
LIGHT = ('smile', 'angry', 'sad', 'surprised', 'blink', 'eyes_closed', 'nod', 'turn_head', 'shout')      # only the face or head moves: standing folds are kept
def sim(who, names=None):
    cfg, V, fl, rig, G, W, b, g, sh, s = setup(who); cl = s['cl']; res = {}; t0 = time.time(); idle = Clip(rig, G, 'idle').pose(0.)
    cl.run(frames(s, [blend(rig, idle, t) for t in np.linspace(0, 1, 40)] + [idle] * 25), 1 / 30); x0 = cl.x.copy()
    if names == ['quick']: r = np.stack([inv_lbs(x0, s['W'], idle) - s['P']] * 2).astype('f4'); r = elbows(s, rig, r, [idle, idle]); np.savez(f'{WK}{who}_idle.npz', t=np.array([0., Clip(rig, G, 'idle').T]), r=r); return res
    for a in G.g['animations']:
        n = a['name']
        if names and n not in names: continue
        if n in LIGHT and 'idle' in res: r0 = np.load(f'{WK}{who}_idle.npz')['r'][0]; np.savez(f'{WK}{who}_{n}.npz', t=np.array([0., Clip(rig, G, n).T]), r=np.stack([r0, r0])); continue
        c = Clip(rig, G, n); m = max(int(round(c.T * FPS)), 1); ts = np.linspace(0, c.T, m + 1); lp = loops(c) and c.T < 3.5; P = [c.pose(t) for t in ts]; cl.x = x0.copy(); cl.v = np.zeros_like(x0)
        pre = [P[0] * a_ + idle * (1 - a_) for a_ in np.linspace(0, 1, 15)] + ([P[0]] * 8 if not lp else P[:-1] * (2 if c.T < 1.5 else 1)); q = cl.run(frames(s, pre + P), 1 / FPS, sub=cfg.get('sub', 6))[len(pre):]
        r = np.stack([inv_lbs(x, s['W'], Mx) - s['P'] for x, Mx in zip(q, P)]).astype('f4')
        for k_ in range(10 if s['low'].any() else 0): r = r + (.5 * s['low'] * np.stack([s['Sm'] @ z_ - z_ for z_ in r])).astype('f4')      # no saw teeth along the coat front
        r = elbows(s, rig, r, P)
        if s['low'].any() and cl.over is not None and cl.caps is None:                       # smoothing may have pushed the coat into the trousers again: lift it back out
            for f_ in range(len(r)):
                X_ = lbs(s['P'] + r[f_], s['W'], P[f_])
                for _ in range(3): X0_ = X_.copy(); C.layer(X_, cl.over[0], cl.over[1], C.normals(X_, s['F']), .010); d_ = X_ - X0_; X_ = X0_ + d_ + .5 * s['low'] * (s['Sm'] @ d_ - d_).clip(-.01, .01)
                r[f_] = inv_lbs(X_, s['W'], P[f_]) - s['P']
        if s['low'].any() and cl.over is not None: print('tuck', round(tuck(s, cl, r, P), 4))
        if lp: k = min(6, m // 3); e = r[0] - r[-1]; r[-k - 1:] += np.linspace(0, 1, k + 1)[:, None, None] ** 1 * e            # close the loop
        res[n] = 1; np.savez(f'{WK}{who}_{n}.npz', t=ts, r=r); print(n, m + 1, lp, round(float(np.linalg.norm(r, axis=2).max()), 3), round(time.time() - t0), flush=True)
    return res
if __name__ == '__main__':
    who, what = sys.argv[1:3]
    if what == 'sim':
        nm = sys.argv[3].split(',') if len(sys.argv) > 3 else None; sim(who, nm)
    else:
        import finish; finish.glb(who, sys.argv[3].split(',') if len(sys.argv) > 3 else None)
