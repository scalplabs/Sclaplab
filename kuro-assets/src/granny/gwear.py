"""Clothes cut for her: blouse, mombae trousers, rubber shoes, socks, sun hat with neck cloth, cane, grey perm. Bind pose, metres."""
from gmesh import *
import hair as HR
nz = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def grid(nr, nc, closed, off=0, flip=False):
    I = np.arange(nr * nc).reshape(nr, nc) + off; J = np.roll(I, -1, 1) if closed else I[:, 1:]; I_ = I if closed else I[:, :-1]; q = np.stack([I_[:-1], J[:-1], J[1:], I_[1:]], -1).reshape(-1, 4); return q[:, ::-1] if flip else q
def orient(P, F, out):
    """faces turned so that normals point along `out` on average"""
    return F if (C.normals(P, F) * out).sum(1).mean() > 0 else F[:, ::-1]
def near_weights(rig, W, P, allow=None, k=24, s=.03, F=None, it=12):
    B = rig.B; b = np.where(allow)[0] if allow is not None else np.arange(len(B)); d, j = cKDTree(B[b]).query(P, k=k); w = np.exp(-((d - d[:, :1]) / s) ** 2) + 1e-9; w /= w.sum(1, keepdims=True); o = (W[b[j]] * w[..., None]).sum(1)
    if F is not None: S = smoother(len(P), F); [None for _ in range(0)]; 
    if F is not None:
        for _ in range(it): o = .5 * o + .5 * (S @ o)
    return o / o.sum(1, keepdims=True)
def smoother(n, F):
    from scipy.sparse import coo_matrix, diags
    e = np.concatenate([F[:, [i, (i + 1) % 4]] for i in range(4)]); e = e[(e >= 0).all(1)]; e = np.concatenate([e, e[:, ::-1]]); A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)).tocsr(); A.data[:] = 1; return diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
part = lambda rig, W, f: W[:, [i for i, n in enumerate(rig.names) if f(n.split('.')[0])]].sum(1)
def hull_radius(pts, c, an):
    """support of a horizontal slice: radius of its convex outline at every angle (0 = front, + = her left)"""
    from scipy.spatial import ConvexHull
    h = pts[ConvexHull(pts).vertices] - c; o = []
    for a in an:
        d = np.array([np.sin(a), np.cos(a)]); best = 0
        for p, q in zip(h, np.roll(h, -1, 0)):
            M_ = np.array([d, p - q]).T
            if abs(np.linalg.det(M_)) < 1e-12: continue
            t, u = np.linalg.solve(M_, p)
            if t > 0 and -1e-6 <= u <= 1 + 1e-6: best = max(best, t)
        o.append(best)
    return np.array(o)
def blouse(rig, W):
    B = rig.B; arm = part(rig, W, lambda n: n in ('upper_arm', 'forearm', 'hand') or n.startswith('f_')); tor = arm < .35; leg = part(rig, W, lambda n: n in ('shin', 'foot', 'toe')); tor &= leg < .1; hip, nk, sh = rig.P['hips'], rig.P['neck'], rig.P['upper_arm.L']
    c = np.array([0, hip[2] + .012]); nq = 34; K = 15                         # columns per quarter, rows of the armhole
    yu = sh[1] - .105; yh = hip[1] - .135; rows = 42; ys = np.linspace(yh, yu, rows); M_ = nq * 4; an = np.arange(M_) * 2 * np.pi / M_
    R_ = []
    for y in ys: p = B[tor & (np.abs(B[:, 1] - y) < .014)][:, [0, 2]]; R_.append(hull_radius(p, c, an))
    R_ = np.array(R_); top = R_[-1].copy()
    for i in range(rows - 2, -1, -1): R_[i] = np.maximum(R_[i], R_[i + 1] * .985)                     # falls straight from bust and shoulder blades
    u = np.linspace(1, 0, rows)[:, None]; R_ = R_ + .012 + .022 * u; R_ = np.apply_along_axis(lambda v: np.convolve(np.pad(v, 3, 'wrap'), np.ones(7) / 7, 'valid'), 1, R_)
    P = [np.stack([np.sin(an)[None] * R_, np.repeat(ys[:, None], M_, 1), c[1] + np.cos(an)[None] * R_], -1).reshape(-1, 3)]; F = [grid(rows, M_, True)]; lab = [np.zeros(rows * M_, int)]; U = [np.stack([np.broadcast_to(((an + np.pi) % (2 * np.pi) - np.pi)[None] * .195, (rows, M_)), ys[:, None] - yh + 0 * an[None]], -1).reshape(-1, 2)]
    topr = np.arange(M_) + (rows - 1) * M_; off = rows * M_
    # upper front and back: columns between the armholes, rows up to shoulder seam / neckline
    nside = 7; m = 2 * (nq - nside) + 1; body_zone = B[tor & (B[:, 1] > yu - .04) & (B[:, 1] < nk[1] + .05)]; rb_ = B[(part(rig, W, lambda n: n in ('chest', 'shoulder', 'upper_arm')) > .55) & (B[:, 1] < nk[1] + .045)]; nkx = .062; sx = sh[0] + .010
    def ridge_y(x): q = np.abs(np.abs(rb_[:, 0]) - x) < .011; i = np.argmax(rb_[q, 1]); return rb_[q][i, 1], rb_[q][i, 2]
    xr = np.linspace(nkx, sx, 7); yr, zr_ = np.array([ridge_y(x) for x in xr]).T; print('shoulder line', np.round(yr, 3)); yr = np.minimum.accumulate(yr) + .006; yr = np.convolve(np.pad(yr, 1, 'edge'), [.25, .5, .25], 'valid'); zr_ = np.convolve(np.pad(zr_, 1, 'edge'), [.25, .5, .25], 'valid'); sy, nky = yr[-1], yr[0]; body_zone = B[tor & (B[:, 1] > yu - .04) & (B[:, 1] < nky + .03)]; pan = {}
    for side, ctr in (('f', 0), ('b', M_ // 2)):
        cols = np.array([(ctr + k) % M_ for k in range(-(nq - nside), nq - nside + 1)]); base = P[0][topr[cols]]; s = np.linspace(-1, 1, m); xb = base[:, 0]; xe = np.abs(xb).max(); xt = np.sign(xb) * np.abs(xb) / xe * sx
        zs = -1 if side == 'b' else 1; ridge = lambda x: np.interp(np.abs(x), xr, zr_); G = np.zeros((K + 1, m, 3)); drop = .060 if side == 'f' else .022
        ytop = np.where(np.abs(xt) > nkx, np.interp(np.abs(xt), xr, yr), nky - drop * np.sqrt(np.clip(1 - (xt / nkx) ** 2, 0, 1)))
        kd = cKDTree(body_zone[:, :2]); 
        for r in range(K + 1):
            t = r / K; narrow = 1 - .10 * np.sin(np.pi * t) * (np.abs(xb) / xe) ** 2; x = (xb * (1 - t) + xt * t) * narrow; y = yu * (1 - t) + ytop * t
            z = np.array([ (lambda q: (body_zone[q, 2].max() if zs > 0 else body_zone[q, 2].min()) if len(q) else np.nan)(kd.query_ball_point((a, b), .022)) for a, b in zip(x, y)]); z = np.where(np.isnan(z), ridge(x), z); z = z + zs * (.011 - (.006 * s01(.75, 1, t) if zs < 0 else 0))
            tt = np.clip((t - .62) / .38, 0, 1) ** 2 * (np.abs(xt) > nkx * .999); z = z * (1 - tt) + (ridge(x) ) * tt; G[r] = np.stack([x, y, z], 1)
        G[0] = base; 
        for _ in range(6): G[1:-1, 1:-1] = .5 * G[1:-1, 1:-1] + .125 * (G[:-2, 1:-1] + G[2:, 1:-1] + G[1:-1, :-2] + G[1:-1, 2:])
        pan[side] = (cols, G, xt)
    idx = {}; 
    for side in 'fb':
        cols, G, xt = pan[side]; I = np.full((K + 1, m), -1); I[0] = topr[cols]; I[1:] = np.arange(K * m).reshape(K, m) + off; 
        if side == 'b':                                                   # shoulder seam: the back's top row outside the neck is the front's
            fI, fxt = idx['f'], pan['f'][2]; s_ = np.abs(xt) > nkx * .999; mirror = m - 1 - np.arange(m); I[-1, s_] = fI[-1, mirror[s_]]
        idx[side] = I; P.append(G[1:].reshape(-1, 3)); lab.append(np.zeros(K * m, int)); off += K * m; q = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); F.append(q); u0 = (pan[side][1][..., 0] * (1 if side == 'f' else -1)) * 1.05; U.append(np.stack([u0[1:] + (0 if side == 'f' else .61), G[1:, :, 1] - yh], -1).reshape(-1, 2))
    # sleeves
    cuffs = []
    for d, sg in (('L', 1), ('R', -1)):
        e = -1 if sg > 0 else 0; fe = idx['f'][:, e]; be = idx['b'][:, 0 if sg > 0 else -1]; und = [topr[(nq - nside + 1 + k) % M_] for k in range(2 * nside - 1)] if sg > 0 else [topr[(M_ - (nq - nside) - 1 - k) % M_] for k in range(2 * nside - 1)]
        ring = list(fe[::-1]) + und + list(be[:-1]); n = len(ring); allP = np.concatenate(P); A0 = allP[ring]; sh_, el, wr = (rig.P[f'{k}.{d}'] for k in ('upper_arm', 'forearm', 'hand')); ax = nrm(el - sh_); path_ = lambda s: (sh_ + ax * s if s < np.linalg.norm(el - sh_) else el + nrm(wr - el) * (s - np.linalg.norm(el - sh_))); L1, L2 = np.linalg.norm(el - sh_), np.linalg.norm(wr - el); Lt = L1 + L2 + .004; nr = 50; s0 = .035
        c0 = A0.mean(0); rel = A0 - c0; rel = rel - np.outer(rel @ ax, ax); e1 = nrm(np.array([0, 1., 0]) - ax * ax[1]); e2 = np.cross(ax, e1); ph = np.unwrap(np.arctan2(rel @ e2, rel @ e1)); dir_ = np.sign(ph[-1] - ph[0]); sl_ = np.linalg.norm(np.roll(A0, -1, 0) - A0, axis=1); uni = ph[0] + dir_ * np.r_[0, np.cumsum(sl_)[:-1]] / sl_.sum() * 2 * np.pi; uni += np.mean(ph - uni); uni = .5 * uni + .5 * (uni.mean() + dir_ * (np.arange(n) - (n - 1) / 2) * 2 * np.pi / n); ph = uni; rowsP = []; cum = []; c_off = (c0 - path_(s0)); c_off = c_off - ax * (c_off @ ax)
        for r in range(1, nr + 1):
            s = s0 + (Lt - s0) * r / nr; w_ = s01(L1 - .05, L1 + .05, s); a = nrm(ax * (1 - w_) + nrm(wr - el) * w_); cn = path_(s) + c_off * (1 - s01(0., .42, s / Lt)); e1_ = nrm(e1 - a * (e1 @ a)); e2_ = np.cross(a, e1_); f = s / Lt; rad_ = np.interp(f, [0, .25, .5, .75, .90, .955, .975, 1.], [.074, .069, .064, .060, .058, .042, .0325, .041]); rr = rad_ * (1 + .0 * ph); pk = .0032 * np.sin(ph * 17 + .6 * np.sin(ph * 3)) * np.exp(-((f - .962) / .035) ** 2); rr = rr + pk + .007 * (-np.cos(ph)) * s01(.05, .3, f) * (f < .9); X = cn + np.outer(np.cos(ph) * rr, e1_) + np.outer(np.sin(ph) * rr, e2_); b_ = s01(0, .24, r / nr); X0 = A0 + np.outer(np.ones(n), ax) * (s - s0); rowsP.append(X0 * (1 - b_) + X * b_); cum.append(s)
        G = np.stack(rowsP); st = off; off += nr * n; P.append(G.reshape(-1, 3)); lab.append(np.full(nr * n, 1 if sg > 0 else 2)); I = np.vstack([np.array(ring)[None], np.arange(nr * n).reshape(nr, n) + st]); J = np.roll(I, -1, 1); q = np.stack([I[:-1], J[:-1], J[1:], I[1:]], -1).reshape(-1, 4); F.append(q); U.append(np.stack([1.32 + np.broadcast_to(np.arange(n) / n * .46, (nr, n)), np.repeat(np.array(cum)[:, None], n, 1) + (.02 if sg > 0 else .58)], -1).reshape(-1, 2)); cuffs.append(I[-4:-1])
    P = np.concatenate(P); F = np.concatenate(F); lab = np.concatenate(lab); U = np.concatenate(U); cen = np.array([0, 0, c[1]]); torso = np.unique(F[:(rows - 1) * M_])
    def fix(f): return f if ((C.normals(P, f)[np.unique(f)] * nz(P[np.unique(f)] - P[np.unique(f)].mean(0))).sum(1).mean() > 0) else f[:, ::-1]
    nT, nP = (rows - 1) * M_, K * (m - 1); cut = np.cumsum([0, nT, nP, nP, nr * n, nr * n]); pc = [F[a:b] for a, b in zip(cut[:-1], cut[1:])]; cent = [np.array([0, 0, c[1]])] * 3; f0 = orient(P, pc[0], nz((P - cen) * [1, 0, 1])); ff = [f0]
    for k in (1, 2): z_ = np.zeros_like(P); z_[:, 2] = 1 if k == 1 else -1; us = np.unique(pc[k]); z_[np.setdiff1d(np.arange(len(P)), us)] = 0; ff.append(pc[k] if (C.normals(P, pc[k]) * z_).sum() > 0 else pc[k][:, ::-1])
    for k, d in ((3, 'L'), (4, 'R')): us = np.unique(pc[k]); t_ = np.clip((P - rig.P['upper_arm.' + d]) @ nrm(rig.P['hand.' + d] - rig.P['upper_arm.' + d]), 0, 1); q = np.zeros_like(P); q[us] = (P - rig.P['upper_arm.' + d] - np.outer(t_, nrm(rig.P['hand.' + d] - rig.P['upper_arm.' + d])))[us]; ff.append(pc[k] if (C.normals(P, pc[k]) * q).sum() > 0 else pc[k][:, ::-1])
    F = np.concatenate(ff); uvc = U[F]
    # seam corners: each face takes uv in its own piece
    for k in range(5):
        a, b = cut[k], cut[k + 1]; f = F[a:b]; u = uvc[a:b]
        if k == 0: w_ = (u[..., 0].max(1) - u[..., 0].min(1)) > .6; u[w_] = np.where(u[w_][..., :1] < 0, u[w_] + [2 * np.pi * .195, 0], u[w_])
        elif k in (1, 2): G_u = pan['f' if k == 1 else 'b'][1]; arcv = np.r_[np.zeros((1, m)), np.cumsum(np.linalg.norm(np.diff(G_u, axis=0), axis=2), 0)] + yu - yh; I_u = idx['f' if k == 1 else 'b']; vq = np.zeros(len(P)); vq[I_u.ravel()] = arcv.ravel(); uq_ = np.zeros(len(P)); arcu = np.cumsum(np.c_[np.zeros(K + 1), np.linalg.norm(np.diff(G_u, axis=1), axis=2)], 1); uq_[I_u.ravel()] = (arcu - arcu[:, m // 2][:, None]).ravel(); u[..., 0] = uq_[f] + (0 if k == 1 else .61); u[..., 1] = vq[f]
        else:
            rg = {v: i for i, v in enumerate(np.array([int(x) for x in (pc[k][:n].min(), )]))}; col = np.repeat(np.tile(np.arange(n), nr)[:, None], 4, 1); o = pc[k]; c4 = np.stack([col[:, 0], col[:, 0] + 1, col[:, 0] + 1, col[:, 0]], 1); r4 = np.repeat(np.arange(nr), n)[:, None] + np.array([0, 0, 1, 1]); uu = np.stack([1.32 + c4 / n * .46, (s0 + (Lt - s0) * r4 / nr) + (.02 if k == 3 else .58)], -1)
            if (F[a:b] == o[:, ::-1]).all(): uu = uu[:, ::-1]
            u = uu
        uvc[a:b] = u
    uvc[..., 0] += .64; piece = np.concatenate([np.full(len(x), k) for k, x in enumerate(ff)])
    Wc = near_weights(rig, W, P, tor & (part(rig, W, lambda n: n in ('head', 'jaw', 'eye', 'lid')) < .2) | (arm >= .35), F=F, it=10); sl = lab > 0; ix = rig.names.index; th_ = [ix('thigh.L'), ix('thigh.R')]; Wc[:, ix('hips')] += Wc[:, th_].sum(1); Wc[:, th_] = 0
    neckline = list(idx['f'][-1][np.abs(pan['f'][2]) <= nkx * 1.02]) ; nb = list(idx['b'][-1][np.abs(pan['b'][2]) <= nkx * 1.02]); neckl = neckline + [v for v in nb if v not in neckline]
    SZ = 1.30                                                             # pack the pieces tightly: three times sharper print; sleeves get their true width so the flowers keep their shape
    for k, x0 in ((2, .02), (3, .59), (4, .95)):
        o = piece == k; u = uvc[o]
        if k == 2: u += np.array([x0, .90]) - u.reshape(-1, 2).min(0)
        else:
            u -= u.reshape(-1, 2).min(0); f = F[o]; key = np.round(u[..., 1] * 1e4).astype(int); W_ = {}
            for a in range(4):
                b = (a + 1) % 4; q = key[:, a] == key[:, b]; l = np.linalg.norm(P[f[q, a]] - P[f[q, b]], axis=1)
                for kk in np.unique(key[q, a]): W_.setdefault(kk, []).append(l[key[q, a] == kk].sum())
            ks = np.array(sorted(W_)); wd = np.array([np.mean(W_[i]) for i in ks]); wd = gauss(wd, 2) if len(wd) > 9 else wd; wd = np.minimum(wd, .345); u[..., 0] = .175 + (u[..., 0] / .46 - .5) * np.interp(key, ks, wd); print('sleeve cloth width', wd[::10].round(3)); u += [x0, .90]
        uvc[o] = u
    return dict(P=P, F=F, UV=uvc / SZ, W=Wc, lab=lab, hem=np.arange(M_), cuffs=cuffs, neck=np.array(neckl), yh=yh, yu=yu, M=M_, rows=rows, size=SZ, front=idx['f'], back=idx['b'], piece=piece, K=K, m=m)
def pants(rig, W):
    B = rig.B; arm = part(rig, W, lambda n: n in ('upper_arm', 'forearm', 'hand') or n.startswith('f_')); hip = rig.P['hips']; No, Ni = 44, 22; cy = hip[1] - .125; yw = hip[1] + .125; c = np.array([0, hip[2] - .002]); nt = 24; an = np.linspace(0, np.pi, No + 1); rings = []      # an: front centre -> side -> back centre
    for y in np.linspace(yw, cy, nt):
        p = B[(arm < .3) & (np.abs(B[:, 1] - min(max(y, hip[1] - .07), yw)) < .014)][:, [0, 2]]; r = hull_radius(p, c, np.r_[an, -an[1:-1][::-1]]); t = (yw - y) / (yw - cy); e = .002 + .034 * s01(0, .30, t); rings.append(np.convolve(np.pad(r, 3, 'wrap'), np.ones(7) / 7, 'valid') + e)
    R_ = np.array(rings); 
    for i in range(1, nt): R_[i] = np.maximum(R_[i], R_[i - 1] * .99)
    full = np.r_[an, 2 * np.pi - an[1:-1][::-1]]; M_ = len(full); ys = np.linspace(yw, cy, nt); pk = .0035 * np.sin(full * 26)[None] * np.exp(-((np.arange(nt)[:, None] - 2.6) / 2.2) ** 2); R_ = R_ + pk
    P = [np.stack([np.sin(full)[None] * R_, np.repeat(ys[:, None], M_, 1), c[1] + np.cos(full)[None] * R_], -1).reshape(-1, 3)]; F = [grid(nt, M_, True)]; U = []; last = np.arange(M_) + (nt - 1) * M_; f0, b0 = last[0], last[No]; off = nt * M_; Pf, Pb = P[0][f0], P[0][b0]; w = np.linspace(0, 1, Ni + 2)[1:-1]; cr = Pf * (1 - w[:, None]) + Pb * w[:, None]; cr[:, 1] -= .030 * np.sin(np.pi * w) ; cr[:, 0] = 0; crI = np.arange(Ni) + off; P.append(cr); off += Ni; legs = []; nl = 62
    for d, sg in (('L', 1), ('R', -1)):
        outer = last[:No + 1] if sg > 0 else last[[0] + list(range(M_ - 1, No - 1, -1))]; ring = np.r_[outer, crI[::-1]]; n = len(ring); allP = np.concatenate(P); A0 = allP[ring]; hp, kn, ft = (rig.P[f'{k}.{d}'] for k in ('thigh', 'shin', 'foot')); ax1, ax2 = nrm(kn - hp), nrm(ft - kn); c0 = A0.mean(0); rel = (A0 - c0) * [1, 0, 1]; ph = np.unwrap(np.arctan2(rel[:, 0] * sg, rel[:, 2])); uni = np.arange(n) / n * 2 * np.pi * np.sign(ph[-1] - ph[0]); uni += np.mean(ph - uni); ph = .2 * ph + .8 * uni; yend = ft[1] + .030; rowsP = []
        cent = lambda y: (hp + (kn - hp) * (hp[1] - y) / (hp[1] - kn[1]) if y > kn[1] else kn + (ft - kn) * (kn[1] - y) / (kn[1] - ft[1]))
        for r in range(1, nl + 1):
            t = r / nl; y = cy - .012 - (cy - .012 - yend) * t; cn = cent(y) + np.array([sg * .012 * (1 - t), 0, .004]); rad_ = np.interp(t, [0, .3, .55, .80, .91, .955, .975, 1.], [.112, .102, .096, .092, .084, .060, .0455, .056]); q = rad_ * (1 + .06 * np.cos(ph * 2)) + .0045 * np.sin(ph * 15 + .8 * np.sin(ph * 2)) * np.exp(-((t - .955) / .04) ** 2); X = cn + np.stack([np.sin(ph) * q * sg, 0 * ph, np.cos(ph) * q], 1); b_ = s01(0, .34, t); X0 = A0.copy(); X0[:, 1] = y + (A0[:, 1] - cy) * (1 - b_); X0[:, 0] += sg * .02 * t; rowsP.append(X0 * (1 - b_) + X * b_)
        G = np.stack(rowsP); I = np.vstack([ring[None], np.arange(nl * n).reshape(nl, n) + off]); J = np.roll(I, -1, 1); F.append(np.stack([I[:-1], J[:-1], J[1:], I[1:]], -1).reshape(-1, 4)); P.append(G.reshape(-1, 3)); off += nl * n; legs.append(I)
    P = np.concatenate(P); q0 = nz((P - [0, 0, c[1]]) * [1, 0, 1]); F[0] = orient(P, F[0], q0)
    for k, d in ((1, 'L'), (2, 'R')): ax = nrm(rig.P['foot.' + d] - rig.P['thigh.' + d]); t_ = (P - rig.P['thigh.' + d]) @ ax; q = P - rig.P['thigh.' + d] - np.outer(t_, ax); us = np.unique(F[k]); z = np.zeros_like(P); z[us] = q[us]; F[k] = F[k] if (C.normals(P, F[k]) * z).sum() > 0 else F[k][:, ::-1]
    # uv: hips as one strip, legs below it, metres
    def strip(Iq, nr, nc, u0, v0, wd, ht, like):
        col = np.tile(np.arange(nc), nr)[:, None]; row = np.repeat(np.arange(nr), nc)[:, None]; a = np.stack([col + [[0, 1, 1, 0]], row + [[0, 0, 1, 1]]], -1).astype(float); a = a / [nc, nr] * [wd, -ht] + [u0, v0]; return a if like else a[:, ::-1]
    g0 = grid(nt, M_, True); uv = [strip(None, nt - 1, M_, .0, 1.30, 1.16, .25, (F[0] == g0).all())]
    for k, I in enumerate(legs): J = np.roll(I, -1, 1); g = np.stack([I[:-1], J[:-1], J[1:], I[1:]], -1).reshape(-1, 4); uv.append(strip(None, nl, n, .64 * k, 1.03, .62, yend * 0 + (cy - yend), (F[k + 1] == g).all()))
    F = np.concatenate(F); uv = np.concatenate(uv) + [.01, .22]; lg = part(rig, W, lambda n: n in ('hips', 'thigh', 'shin', 'foot', 'spine')) > .6; Wc = near_weights(rig, W, P, lg, F=F, it=14); ft_ = [rig.names.index(x) for x in ('foot.L', 'foot.R', 'toe.L', 'toe.R')]; w_ = Wc[:, ft_]; 
    for k, s in ((0, 'shin.L'), (1, 'shin.R'), (2, 'shin.L'), (3, 'shin.R')): Wc[:, rig.names.index(s)] += w_[:, k] * .75; Wc[:, ft_[k]] -= w_[:, k] * .75
    return dict(P=P, F=F, UV=uv / 1.6, W=Wc, waist=np.arange(M_ * 3), ankle=[I[-4:-1] for I in legs], hem=[I[-1] for I in legs], size=1.6, crotch=crI, lab=np.r_[np.zeros(nt * M_ + Ni, int), np.repeat([1, 2], nl * n)])
# ---------------------------------------------------------------- collar, buttons
def ordered_loop(bl):
    """neckline vertices in order, from her right front edge round the back to the left front edge"""
    P = bl['P'][bl['neck']]; c = P.mean(0); a = np.arctan2(P[:, 0] - c[0], P[:, 2] - c[2]); a = np.where(a < 0, a + 2 * np.pi, a); o = np.argsort(a); return bl['neck'][o], a[o], c
def collar(bl, n=84):
    L, a, c = ordered_loop(bl); P, N = bl['P'], C.normals(bl['P'], bl['F']); u = np.linspace(.045, 2 * np.pi - .045, n); X = np.stack([np.interp(u, np.r_[a[-1] - 2 * np.pi, a, a[0] + 2 * np.pi], np.r_[P[L[-1], k], P[L, k], P[L[0], k]]) for k in range(3)], 1); X = np.stack([gauss(X[:, k]) for k in range(3)], 1); out = nz((X - c) * [1, 0, 1]); kd = cKDTree(P); fr = np.minimum(u, 2 * np.pi - u); w = .050 + .012 * np.exp(-(fr / .5) ** 2); w = w * s01(-.02, .13, fr) ** .5; rows = [X - out * .0015 - [0, .003, 0]]; rows.append(X + out * .0005 + [0, .010, 0]); rows.append(X + out * .0035 + np.array([0, .0155, 0])); rows.append(X + out * .0075 + [0, .0125, 0]); nr = 9; tang = nz(np.gradient(X, axis=0))
    for k in range(1, nr + 1):
        t = k / nr; q = X + out * (.0075 + (w * t)[:, None]) + tang * (np.sign(u - np.pi) * np.exp(-(fr / .30) ** 2) * .014 * t)[:, None] * 1.; d, j = kd.query(q, k=8); wj = 1 / (d + .002); wj /= wj.sum(1, keepdims=True); pj = (P[j] * wj[..., None]).sum(1); nj = nz((N[j] * wj[..., None]).sum(1)); nj[:, 1] = np.maximum(nj[:, 1], .05); h = ((q - pj) * nj).sum(1, keepdims=True); q = q - nj * (h - (.0042 + .0035 * (1 - t) ** 2)); rows.append(q)
    G = np.stack(rows)
    for _ in range(10): G[3:, 1:-1] = .5 * G[3:, 1:-1] + .25 * (G[3:, :-2] + G[3:, 2:])
    for _ in range(3): G[4:-1] = .5 * G[4:-1] + .25 * (G[3:-2] + G[5:])
    top = G.reshape(-1, 3); nr_ = len(rows); F = grid(nr_, n, False); F = orient(top, F, np.tile(out, (nr_, 1)) + [0, .5, 0]); m = len(top); Nn = C.normals(top, F); P2 = np.concatenate([top, top - Nn * .0014]); rim = [I for I in (np.arange(n) + (nr_ - 1) * n, np.arange(nr_) * n, np.arange(nr_) * n + n - 1)]; Fe = [np.stack([r[:-1], r[1:], r[1:] + m, r[:-1] + m], 1) for r in rim]; F2 = np.concatenate([F, F[:, ::-1] + m] + Fe + [f[:, ::-1] for f in Fe[:0]]); arc = np.cumsum(np.r_[0, np.linalg.norm(np.diff(X, axis=0), axis=1)]); hh = np.r_[0, .012, .018, .023, .023 + np.arange(1, nr + 1) / nr * .055]; uv = np.stack([np.tile(arc, nr_), np.repeat(hh, n)], 1) + [.03, 1.195]; uv = np.concatenate([uv, uv]) / bl['size']; return P2, F2, uv[F2]
def gauss(x, s=2.2):
    from scipy.ndimage import gaussian_filter1d
    return gaussian_filter1d(x, s, mode='nearest')
def buttons(bl, ys=6, r=.0068):
    """four-hole buttons down the placket"""
    P, N = bl['P'], C.normals(bl['P'], bl['F']); ctr = np.r_[np.arange(bl['rows']) * bl['M'], bl['front'][1:, bl['m'] // 2]]; Y = P[ctr, 1]; th = np.arange(18) * 2 * np.pi / 18; V, F, W_ = [], [], []; o = 0; prof = [(1., .0), (1.02, .0012), (.92, .0026), (.74, .0024), (.62, .0016), (.0, .0016)]
    for y in np.linspace(Y.min() + .055, Y.max() - .022, ys):
        i = ctr[np.argmin(np.abs(Y - y))]; n = N[i]; n = nrm(n * [.2, 1, 1]); x = nrm(np.cross([0, 1., 0], n)); yy = np.cross(n, x); G = np.concatenate([P[i] + n * (.0018 + h) + r * k * (np.outer(np.cos(th), x) + np.outer(np.sin(th), yy)) for k, h in prof]); V.append(G); f = grid(len(prof), 18, True) + o; F.append(f); o += len(G)
        for a in range(4): q = np.pi / 4 + a * np.pi / 2; c = P[i] + n * .0036 + r * .26 * (np.cos(q) * x + np.sin(q) * yy); t2 = np.arange(6) * np.pi / 3; G = np.concatenate([c + .0008 * (np.outer(np.cos(t2), x) + np.outer(np.sin(t2), yy)), c[None] + n * .0]); V.append(G[:6]); F.append(np.array([[0, 1, 2, 3], [0, 3, 4, 5]]) + o); o += 6
        W_.append(i)
    V = np.concatenate(V); F = np.concatenate(F); F = F if (C.normals(V, F) * [0, 0, 1]).sum() > 0 else F[:, ::-1]; return V, F
# ---------------------------------------------------------------- hat and cane
def hat(b, rig, W, hd, hair):
    """soft crown over the perm, wide stitched brim, cloth curtain round the sides and back of the neck. -> rigid part, curtain grid"""
    eye = rig.P['eye.L']; flat = hair['P'] + hair['flat']; pts = np.concatenate([hd.sp, flat[::3]]); c = np.array([0, eye[1] + .045, hd.c[2] + .004]); rel = pts - c; rn = np.linalg.norm(rel, axis=1); dr = rel / rn[:, None]; n = 120; an = np.arange(n) * 2 * np.pi / n; kd = cKDTree(dr)
    def radius(D):                                                       # smooth outer shell of head and pressed hair
        o = np.zeros(len(D))
        for i, j in enumerate(kd.query_ball_point(D, .30)): q = rel[j] @ D[i]; o[i] = np.percentile(q, 99.) if len(q) else .1
        return o
    a_ = np.degrees(np.minimum(an, 2 * np.pi - an)); yb = np.interp(a_, [0, 30, 60, 95, 130, 180], [.073, .068, .049, .022, .000, -.012]) + eye[1]; rows = []; nrc = 15
    ring = np.stack([np.sin(an), 0 * an, np.cos(an)], 1); el0 = np.arctan2(yb - c[1], .098)
    for k in range(nrc):
        t = k / (nrc - 1); el = el0 + (np.pi / 2 - el0) * t * .985; D = ring * np.cos(el)[:, None] + np.outer(np.sin(el), [0, 1., 0]); r = radius(D); r = np.real(np.fft.ifft(np.fft.fft(r) * np.exp(-(np.fft.fftfreq(n, 1 / n) / 7.) ** 2))); rows.append(c + D * (r + .006 + .009 * np.sin(np.pi * min(t * 1.1, 1)) + .0012 * np.cos(an * 6) * s01(.05, .5, t))[:, None])
    Cw = np.stack(rows); tl = R.from_euler('x', -9, degrees=True); base = Cw[0]; band = [base + ring * .0015 + [0, -.002, 0]]; proj = np.interp(a_, [0, 25, 50, 75, 100, 125, 150, 180], [.100, .099, .092, .080, .066, .052, .042, .038]); droop = np.interp(a_, [0, 30, 60, 90, 130, 180], [.02, .08, .32, .58, .85, 1.0]); nb = 13; br = []
    for k in range(nb + 1): t = k / nb; br.append(base + ring * (.002 + proj * t)[:, None] + np.outer(-proj * (droop * t + .22 * t * t) + .0016 * np.sin(an * 9 + 1.) * t * t, [0, 1., 0]))
    piv = c + [0, -.03, 0]; tp_ = lambda X: tl.apply((X - piv).reshape(-1, 3)).reshape(X.shape) + piv + [0, .004, .002]; Cw = tp_(Cw); base = Cw[0]; Br = tp_(np.stack(br)); V = [Cw.reshape(-1, 3)]; F = [grid(nrc, n, True)]; F[0] = orient(V[0], F[0], V[0] - c); tip = len(V[0]); V.append(Cw[-1].mean(0)[None] + [[0, .0006, 0]]); last = np.arange(n) + (nrc - 1) * n; cap = np.stack([last, np.roll(last, -1), np.full(n, tip), np.full(n, -1)], 1); o = tip + 1; uvC = np.stack([np.tile(an / (2 * np.pi) * .62, nrc), np.repeat(np.arange(nrc) / (nrc - 1) * .17, n)], 1); uv = [uvC, [[.31, .17]]]
    cap = cap if (C.normals(np.concatenate(V), cap)[last, 1]).mean() > 0 else cap[:, [1, 0, 2, 3]]; F.append(cap); Bp = Br.reshape(-1, 3); fb = grid(nb + 1, n, True); fb = orient(Bp, fb, np.tile([0, 1., 0], (len(Bp), 1))); Nb = C.normals(Bp, fb); th = .0016; up_, dn_ = Bp + Nb * th, Bp - Nb * th; V += [up_, dn_]; F += [fb + o, fb[:, ::-1] + o + len(Bp)]; ou = np.arange(n) + nb * n; e = np.stack([ou, np.roll(ou, -1), np.roll(ou, -1) + len(Bp), ou + len(Bp)], 1) + o; Va = np.concatenate(V); e = e if (C.normals(Va, e)[ou + o] * ring).sum() > 0 else e[:, ::-1]; F.append(e); uvB = np.stack([np.tile(an / (2 * np.pi) * .9, nb + 1), .22 + np.repeat(np.arange(nb + 1) / nb * .105, n)], 1); uv += [uvB, uvB + [0, .125]]; o += 2 * len(Bp)
    tht = np.linspace(0, np.pi, 7); rb = np.stack([np.outer(np.sin(tht), np.cos(np.arange(14) * 2 * np.pi / 14)) * .009, np.repeat(np.cos(tht)[:, None], 14, 1) * .006, np.outer(np.sin(tht), np.sin(np.arange(14) * 2 * np.pi / 14)) * .009], -1).reshape(-1, 3) + Cw[-1].mean(0) + [0, .003, 0]; fq = grid(7, 14, True) + o; V.append(rb); uv.append(np.full((len(rb), 2), .02)); Va = np.concatenate(V); fq = fq if (C.normals(Va, fq)[o:] * (rb - rb.mean(0))).sum() > 0 else fq[:, ::-1]; F.append(fq); V = np.concatenate(V); F = np.concatenate(F); uv = np.concatenate(uv); w = np.zeros((len(V), len(rig.names))); w[:, rig.names.index('head')] = 1
    U4 = uv[np.maximum(F, 0)]; seam = (U4[..., 0].max(1) - U4[..., 0].min(1)) > .3; per = np.where(F.max(1)[:, None] < tip + 1, .62, .9); U4[..., 0] = np.where(seam[:, None] & (U4[..., 0] < .25), U4[..., 0] + per, U4[..., 0]); rigid = dict(P=V, F=F, UV=U4 / 1.0, W=w, N=C.normals(V, F), mat='hat')
    # curtain: from the band, 52 degrees on one side round the back to the other
    a0 = np.radians(70); m = 150; a = np.linspace(a0, 2 * np.pi - a0, m); top = np.stack([np.interp(a, np.r_[an, 2 * np.pi], np.r_[base[:, k], base[0, k]]) for k in range(3)], 1); rd = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); nr = 34; Ln = np.interp(np.abs(a - np.pi), [0, 1.3, np.pi - a0], [.245, .255, .262]); G = []
    for k in range(nr): t = k / (nr - 1); G.append(top + rd * (.0015 + .006 * t + .050 * t ** 1.2 * (.55 + .45 * np.cos(a - np.pi) ** 2) + .007 * np.sin(a * 21) * s01(0, .5, t))[:, None] - np.outer(Ln * t, [0, 1., 0]))
    G = np.stack(G); Pc = G.reshape(-1, 3); Fc = orient(Pc, grid(nr, m, False), np.tile(rd, (nr, 1))); arc = np.cumsum(np.r_[0, np.linalg.norm(np.diff(G[nr // 2], axis=0), axis=1)]); uvc = np.stack([np.tile(arc, nr) , np.concatenate([Ln * k / (nr - 1) for k in range(nr)])], 1) + [0.02, .52]; wc = np.zeros((len(Pc), len(rig.names))); t = np.repeat(np.linspace(0, 1, nr), m); k = .75 * s01(.25, 1., t); wc[:, rig.names.index('head')] = 1 - k; wc[:, rig.names.index('neck')] = k * .45; wc[:, rig.names.index('chest')] = k * .55
    return rigid, dict(P=Pc, F=Fc, UV=uvc[Fc], W=wc, t=t, m=m, nr=nr, size=1.)
def cane():
    """crook cane. origin = middle of the grip under the crook, +y towards the tip (that is the thumb side of the fist)"""
    L = .735; r0 = .0125; s = np.linspace(0, 1, 90); cen = []; rad = []; y = np.linspace(L, -.055, 64); wob = lambda q: np.stack([.0022 * np.sin(q * 9) + .0012 * np.sin(q * 23), q, .0020 * np.sin(q * 7 + 1)], 1); cen = wob(y); rr = r0 * np.interp(y, [-.055, .1, L], [1.08, 1., .76]) * (1 + .05 * np.exp(-((y - .25) / .012) ** 2) + .06 * np.exp(-((y - .46) / .010) ** 2) + .05 * np.exp(-((y - .60) / .012) ** 2)); R_ = .042; th = np.linspace(0, np.pi * 1.06, 30)[1:]; crook = np.stack([0 * th, -.055 - R_ * np.sin(th), -R_ + R_ * np.cos(th)], 1) + cen[-1] * [1, 0, 1]; cen = np.concatenate([cen, crook]); rr = np.r_[rr, r0 * np.interp(th, [0, np.pi], [1.08, .98])]; n = 24; a = np.arange(n) * 2 * np.pi / n; tg = nz(np.gradient(cen, axis=0)); e1 = np.tile([1., 0, 0], (len(cen), 1)); e1 = nz(e1 - tg * (e1 * tg).sum(1, keepdims=True)); e2 = np.cross(tg, e1); ecc = 1 + .025 * np.sin(a * 2)[None] + .018 * np.sin(a * 3 + 2)[None]; G = cen[:, None] + (e1[:, None] * np.cos(a)[None, :, None] + e2[:, None] * np.sin(a)[None, :, None]) * (rr[:, None] * ecc)[..., None]; end = [cen[-1] + (G[-1] - cen[-1]) * k + tg[-1] * h for k, h in ((.85, .0035), (.5, .0062), (.02, .007))]; beg = [cen[0] + (G[0] - cen[0]) * k - tg[0] * h for k, h in ((.02, .006), (1.15, .006), (1.42, .003), (1.42, -.022), (1.12, -.026), (1.02, -.026))]; G = np.concatenate([np.stack(beg), G, np.stack(end)]); P = G.reshape(-1, 3); F = grid(len(G), n, True); i = np.arange(20 * n, 40 * n); F = F if (C.normals(P, F)[i] * (P[i] - np.repeat(G.mean(1), n, 0)[i])).sum() > 0 else F[:, ::-1]; arc = np.cumsum(np.r_[0, np.linalg.norm(np.diff(G.mean(1), axis=0), axis=1)]); uv = np.stack([np.tile(a / (2 * np.pi), len(G)), np.repeat(arc / arc[-1], n)], 1); Uq = uv[F]; z = (Uq[..., 0].max(1) - Uq[..., 0].min(1)) > .5; Uq[..., 0] = np.where(z[:, None] & (Uq[..., 0] < .5), Uq[..., 0] + 1, Uq[..., 0]); return dict(P=P, F=F, UV=Uq, N=C.normals(P, F), mat='cane', rubber=5 * n)
# ---------------------------------------------------------------- shoes and socks
def shoes(rig, W):
    out = []; B = rig.B
    for d, sg in (('L', 1), ('R', -1)):
        ft = part(rig, W, lambda n: n in ('foot', 'toe')) * (B[:, 0] * sg > 0) > .5; p = B[ft & (B[:, 1] < .07)]; v = rig.P['toe.' + d] - rig.P['foot.' + d]; f = nrm(v * [1, 0, 1]); s = np.array([f[2], 0, -f[0]]); z = p @ f; x = p @ s; L0, L1 = z.min(), z.max(); mid = lambda q: np.interp(q, *np.array([(a, (x[np.abs(z - a) < .012].min() + x[np.abs(z - a) < .012].max()) / 2) for a in np.linspace(L0 + .012, L1 - .016, 9)]).T); hw = lambda q: np.interp(q, *np.array([(a, (x[np.abs(z - a) < .012].max() - x[np.abs(z - a) < .012].min()) / 2) for a in np.linspace(L0 + .012, L1 - .016, 9)]).T); n = 64; th = np.arange(n) * 2 * np.pi / n      # 0 = toe, going outwards
        za, zb = L0 - .007, L1 + .012; zc = (za + zb) / 2; hl = (zb - za) / 2; zo = zc + hl * np.cos(th); q = np.clip(zo, L0 + .012, L1 - .016); wd = (hw(q) + .0065); sq = np.abs(np.sin(th)) ** np.where(np.cos(th) > 0, .78, .70); O = np.stack([mid(q) * s01(1.05, .55, np.cos(th)) + (mid(L1 - .03)) * (1 - s01(1.05, .55, np.cos(th))) + np.sign(np.sin(th)) * sq * wd, zo], 1)
        t_ = np.clip(np.cos(th), -1, 1); ztoe = L0 + (L1 - L0) * .60; zr = np.where(t_ > 0, (za + .010 + ztoe) / 2 + (ztoe - za - .010) / 2 * t_, (za + .010 + ztoe) / 2 + (ztoe - za - .010) / 2 * t_); qr = np.clip(zr, L0 + .012, L1 - .016); wr = hw(qr) * np.interp(t_, [-1, -.5, .2, 1], [.80, .93, .92, .80]); Rr = np.stack([mid(qr) + np.sign(np.sin(th)) * np.abs(np.sin(th)) ** .8 * wr, zr], 1); hr = np.interp(t_, [-1, -.7, 0, .7, 1], [.052, .047, .036, .046, .054]); up = .010 * s01(.55, 1, t_) 
        V = []; prof = [(0, .0), (.0, .0015), (.0, .006), (-.06, .0095), (-.045, .014), (-.03, .022)]; rows = []
        cen = np.array([mid(zc), zc])
        rows.append(np.c_[O * .0 + cen + (O - cen) * .02, np.full(n, .0005)]); rows.append(np.c_[cen + (O - cen) * .55, np.full(n, .0003)]); rows.append(np.c_[cen + (O - cen) * .955, np.full(n, .0006) + up * .55]); rows.append(np.c_[cen + (O - cen) * .99, .0022 + up * .8]); rows.append(np.c_[cen + (O - cen) * 1., .0060 + up * .9]); rows.append(np.c_[cen + (O - cen) * .992, .0088 + up]); rows.append(np.c_[cen + (O - cen) * .975, .0098 + up])
        D_ = Rr - O; 
        for a in (.0, .06, .16, .30, .48, .68, .86, .97, 1.): g = a; h_ = .0115 + up + (hr - .0115 - up) * np.sin(g * np.pi / 2) ** np.interp(t_, [-1, .2, 1], [1.15, 1.0, .80]); e = 1 - np.cos(g * np.pi / 2) ** np.interp(t_, [-1, .2, 1], [1., 1.1, 1.25]) ; X = O * .982 + cen * .018 + (Rr - O * .982 - cen * .018) * e[:, None]; rows.append(np.c_[X, h_])
        Ri = np.c_[Rr, hr]; inw = nz(np.c_[cen + [0, 0] - Rr]) ; rows += [np.c_[Rr + inw * .0012, hr + .0011], np.c_[Rr + inw * .0026, hr + .0002], np.c_[Rr + inw * .0027 , hr - .004], np.c_[Rr - inw * .001, hr - .016], np.c_[Rr - inw * .004, hr * .35]]
        G = np.stack(rows); X = G[..., 0:1] * s + G[..., 1:2] * f + G[..., 2:3] * np.array([0, 1., 0]); nr = len(rows); F = grid(nr, n, True); Pq = X.reshape(-1, 3); w = np.zeros((len(Pq), len(rig.names))); zq = G[..., 1].ravel(); tz = rig.P['toe.' + d] @ f; k = s01(tz - .018, tz + .018, zq); w[:, rig.names.index('toe.' + d)] = k; w[:, rig.names.index('foot.' + d)] = 1 - k; c3 = X[8:13].mean((0, 1)); I_ = np.unique(F[6 * n:14 * n]); ok = (C.normals(Pq, F)[I_] * (Pq[I_] - c3)).sum() > 0; F = F if ok else F[:, ::-1]; arc = np.cumsum(np.r_[0, np.linalg.norm(np.diff(X, axis=0), axis=2).mean(1)]); uv = np.stack([np.tile(np.arange(n) / n, nr), np.repeat(arc / arc[-1], n)], 1); out.append((Pq, F, uv, w))
    P = np.concatenate([a[0] for a in out]); F = np.concatenate([out[0][1], out[1][1] + len(out[0][0])]); return dict(P=P, F=F, uv=np.concatenate([a[2] for a in out]), W=np.concatenate([a[3] for a in out]), N=C.normals(P, F), mat='shoes')
def socks(b, rig, W):
    F, U = C.quads(b['sizes'], b['fv'], b['fuv']); k = b['regions'] != 255; lg = part(rig, W, lambda n: n in ('foot', 'toe', 'shin')) > .9; ok = (k & lg & (b['P'][:, 1] < rig.P['foot.L'][1] + .17))[F].all(1); F = F[ok]; us = np.unique(F); rm = np.full(len(k), -1); rm[us] = np.arange(len(us)); F = rm[F]; P = b['P'][us].copy(); S = smoother(len(us), F); P0 = P.copy(); w = s01(.10, .06, P[:, 1])[:, None]
    for _ in range(26): P = P + w * .6 * (S @ P - P)
    N = C.normals(P, F); P = P + N * .0035; P[:, 1] = np.maximum(P[:, 1], .0095); S1, F1, _ = C.subdivide(F, len(us)); Wk = W[us]; P = S1 @ P; h = P[:, 1]; rib = .0010 * np.sin(h * 1500) * s01(.085, .10, h); N = C.normals(P, F1); P = P + N * rib[:, None]; an = np.arctan2(P[:, 0] - np.sign(P[:, 0]) * rig.P['foot.L'][0], P[:, 2]); return dict(P=P, F=F1, uv=np.stack([an / 6.28 + .5, h * 4], 1), W=S1 @ Wk, N=C.normals(P, F1), mat='socks')
# ---------------------------------------------------------------- perm
def strands(path, n=8, W_=1024, H=512):
    r = np.random.default_rng(6); im = np.zeros((H, W_, 4)); cw = W_ // n; y = np.arange(H) / H; tint = np.array([(226, 223, 216), (208, 204, 197), (188, 184, 177), (166, 161, 155), (138, 132, 126), (110, 104, 99), (218, 214, 207), (178, 173, 166)], float)
    for c in range(n):
        for k in range(30):
            x0 = r.uniform(.08, .92); x = c * cw + cw * np.clip(x0 + r.uniform(0, .05) * np.sin(y * r.uniform(2, 7) + r.uniform(0, 6)) + (.5 - x0) * .35 * y ** 2, .03, .97); end = r.uniform(.7, 1.); w = r.uniform(.9, 2.1); col = tint[c] * r.uniform(.70, 1.08) if r.random() > .15 else tint[r.integers(n)]
            for j in range(H):
                t = y[j] / end
                if t > 1: break
                ww = w * (1 - t ** 3) + .4; i0 = int(x[j]); xs = np.arange(max(i0 - 5, c * cw), min(i0 + 6, (c + 1) * cw)); a = np.clip(ww / 2 + .5 - np.abs(xs - x[j]), 0, 1); m = a >= im[j, xs, 3]; im[j, xs[m], :3] = col; im[j, xs[m], 3] = a[m]
    for c in range(n): a = im[:, c * cw:(c + 1) * cw]; z = a[..., 3] < .02; a[z, :3] = tint[c] * .8
    im[..., 3] = np.clip(im[..., 3] * 1.2, 0, 1) * 255; Image.fromarray(im.clip(0, 255).astype('u1'), 'RGBA').save(path)
def perm(b, W, rig, n1=6400, n2=2200):
    """n1 wound curls on top of n2 short wavy locks; returns ribbons and the shape they take under a hat"""
    eye = rig.P['eye.L']; hd = HR.Head(b, W, rig.names, eye); r = np.random.default_rng(12); strands(WK + 'strands.png'); I, w = hd.pick(r, 160000); P = (hd.V[hd.T[I]] * w[:, :, None]).sum(1); N = nz((hd.N[hd.T[I]] * w[:, :, None]).sum(1)); m, az = hd.margin(P, LINE); ear = np.abs(P[:, 0]) > np.percentile(np.abs(P[:, 0]), 99.); ok = (m + r.normal(0, .003, len(P)) > .002) & (N[:, 1] > -.6) & ~ear; P, N, m, az = P[ok], N[ok], m[ok], az[ok]; parts = []
    def ribbons(G, wd, nn, tc):
        n, sg = G.shape[:2]; tg = nz(np.gradient(G, axis=1)); sd = nz(np.cross(tg, nn)); u = np.linspace(0, 1, sg); tp = (.45 + .55 * s01(0, .15, u)) * (1 - .75 * u ** 3); a = G - sd * (wd[:, None] * tp / 2)[..., None]; c = G + sd * (wd[:, None] * tp / 2)[..., None]; V = np.stack([a, c], 2).reshape(-1, 3); uv = np.zeros((n, sg, 2, 2)); uv[:, :, 0, 0] = (tc[:, None] + .03) / 8; uv[:, :, 1, 0] = (tc[:, None] + .97) / 8; uv[..., 1] = 1 - u[None, :, None] * .97 - .015; b0 = np.arange(n)[:, None] * 2 * sg + np.arange(sg - 1)[None] * 2; out_ = nz(G - (hd.c + [0, .0, 0])); nq = nz(nn * .35 + out_ * .8); return V, np.stack([nz(nq - sd * .5), nz(nq + sd * .5)], 2).reshape(-1, 3), uv.reshape(-1, 2), np.stack([b0, b0 + 1, b0 + 3, b0 + 2], -1).reshape(-1, 4)
    def tint(k, n): return r.choice(8, n, p=[.17, .15, .15, .14, .10, .05, .14, .10])
    # wound curls, evenly spread
    from scipy.spatial import cKDTree as KD
    pr = np.random.default_rng(3).permutation(len(P)); sel = []; tr = None; kd = KD(P); free = np.ones(len(P), bool)
    for i in pr:
        if free[i]: sel.append(i); free[kd.query_ball_point(P[i], .0060)] = False
    i = np.array(sel); reps = int(np.ceil(n1 / len(i))); i = np.concatenate([i] * reps)[:n1] if reps > 1 else i[:n1]; n = len(i); p, nn, mm = P[i], N[i], m[i]; layer = np.arange(n) // max(len(sel), 1); edge = s01(.002, .032, mm)
    t1 = nz(np.cross(nn, nz(r.normal(0, 1, (n, 3)) + [1.2, 0, 0]))); t2 = np.cross(nn, t1); rad = (.0058 + .0026 * r.random(n)) * (.6 + .4 * edge); lift = (.006 + .017 * edge * r.uniform(.55, 1.15, n)); turns = r.uniform(1.5, 2.1, n); sg = 19; u = np.linspace(0, 1, sg); ph0 = r.uniform(0, 6.28, n); ph = ph0[:, None] + u[None] * turns[:, None] * 2 * np.pi * r.choice([-1, 1], n)[:, None]; rise = s01(0, .30, u)[None]; R0 = rad[:, None] * s01(0, .35, u)[None] * (1 - .35 * u[None]); drift = (u[None] - .4) * (r.choice([-1, 1], n) * r.uniform(.006, .012, n))[:, None]
    G = p[:, None] + nn[:, None] * ((lift[:, None] * rise + R0 * np.sin(ph)) )[..., None] + t1[:, None] * (R0 * np.cos(ph))[..., None] + t2[:, None] * drift[..., None]; G[..., 1] -= (.008 * u ** 2)[None] * edge[:, None]
    parts.append(ribbons(G, r.uniform(.0024, .0038, n), nz(np.cross(np.gradient(G, axis=1), t2[:, None] + 0 * G) + nn[:, None] * .3), tint(0, n)))
    # short wavy locks below and at the edge
    i = r.choice(len(P), n2, replace=False, p=(lambda q: q / q.sum())(1 + 2.5 * np.exp(-(m / .012) ** 2))); n = n2; p, nn, mm = P[i], N[i], m[i]; edge = s01(.0, .03, mm); d_ = nz(r.normal(0, 1, (n, 3)) + np.array([0, .25, 0]) - p * 0); d_ = nz(d_ - nn * (d_ * nn).sum(1, keepdims=True)); s_ = np.cross(nn, d_); L = .012 + .018 * edge; sg = 9; u = np.linspace(0, 1, sg); a = r.uniform(0, 6.28, n)[:, None] + u[None] * r.uniform(5, 9, n)[:, None]; am = .0032 * np.minimum(u * 3, 1)[None]; G = p[:, None] - nn[:, None] * .001 + d_[:, None] * (L[:, None] * u[None])[..., None] + s_[:, None] * (am * np.cos(a))[..., None] + nn[:, None] * (.0015 + .006 * edge[:, None] * np.sin(np.pi * u * .8)[None] + am * (1 + np.sin(a)) * .8)[..., None]; parts.append(ribbons(G, r.uniform(.0022, .0042, n) * (.5 + .5 * edge), np.repeat(nn[:, None], sg, 1) + 0., tint(1, n)))
    o = 0; V, Nn, U, Q = [], [], [], []
    for v, nq, uv, q in parts: V.append(v); Nn.append(nq); U.append(uv); Q.append(q + o); o += len(v)
    V, Nn, U, Q = (np.concatenate(x) for x in (V, Nn, U, Q)); d, j = hd.kd.query(V); sn = hd.sn[j]; h = ((V - hd.sp[j]) * sn).sum(1); mg, _ = hd.margin(hd.sp[j], LINE); new = np.minimum(h, .0015 + .22 * h); flat = -sn * np.maximum(h - new, 0)[:, None]; w = np.zeros((len(V), len(rig.names))); w[:, rig.names.index('head')] = 1
    return dict(P=V, F=Q, uv=U, W=w, N=Nn, mat='hair', file=WK + 'strands.png', alpha=True, rough=.62, spec=.25, usen=True, color=(1, 1, 1), flat=flat, margin=mg), hd
def dress(rig, W, V, fl):
    b = M.base_mesh((V - [0, fl, 0]) / 10); b['keep'] = b['regions'] != 255; bl, pa = blouse(rig, W), pants(rig, W); hr, hd = perm(b, W, rig); hr['hd'] = hd; ht, cu = hat(b, rig, W, hd, hr); return b, dict(blouse=bl, pants=pa, shoes=shoes(rig, W), socks=socks(b, rig, W), hair=hr, hat=ht, curtain=cu, cane=cane(), collar=collar(bl), buttons=buttons(bl))
if __name__ == '__main__':
    import pickle, time; t = time.time(); V, sc, fl, rig, W = bare(); d = pickle.load(open(WK + 'bare.pkl', 'rb')); b, g = dress(rig, W, V, fl); print({k: len(v['P']) for k, v in g.items() if isinstance(v, dict)}, time.time() - t); m = d['m']
    col = dict(blouse=(.55, .42, .66), pants=(.03, .04, .12), hat=(.80, .62, .64), curtain=(.80, .62, .64), shoes=(.012, .020, .06), socks=(.6, .58, .55), cane=(.25, .12, .05))
    if 'hat' in sys.argv: g['hair']['P'] = g['hair']['P'] + g['hair']['flat']
    for k, v in g.items():
        if k in ('collar', 'buttons'): q = dict(P=v[0], F=v[1], UV=v[2] if len(v) > 2 else np.zeros((len(v[1]), 4, 2)), color=(.6, .48, .70) if k == 'collar' else (.75, .7, .8), mat=k)
        else: q = dict(v); q['color'] = col.get(k, (1, 1, 1)); q['mat'] = k; q.pop('hd', None)
        if k in ('hat', 'curtain') and 'hat' not in sys.argv: continue
        if k == 'cane': q['P'] = q['P'] * [1, -1, 1] + [.75, .8, 0]; q['F'] = q['F'][:, ::-1]
        m[k] = q
    pickle.dump(d, open(WK + 'wear.pkl', 'wb'))
