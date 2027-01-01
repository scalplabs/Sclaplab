"""Running crew: shorts cut from long trousers, team print, ankle socks, a pony tail with its own bones that swings in every clip."""
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R
from cloth import normals, quads
import hair as H
smooth01, nz = H.smooth01, H.nz
def shorts(g, ch, parts, rig, cut, flare):
    """trouser legs are widened and cut in a straight line `cut` metres below the hip"""
    hip = rig.P['hips'][1]; yc = hip - cut; P = g['P'] = g['P'].copy(); uv = g['uv'] = g['uv'].copy(); on = np.isin(ch, parts)
    for d, s in (('L', 1), ('R', -1)):
        a, k = rig.P['thigh.' + d], rig.P['shin.' + d]; i = np.where(on & (P[:, 0] * s > 0) & (P[:, 1] < hip + .02))[0]; t = (P[i, 1] - a[1]) / (k[1] - a[1]); cx = a[0] + (k[0] - a[0]) * t; cz = a[2] + (k[2] - a[2]) * t; u = np.clip((hip + .02 - P[i, 1]) / (cut + .02), 0, 1.1); dx, dz = P[i, 0] - cx, P[i, 2] - cz; r = np.hypot(dx, dz) + 1e-6; w = .45 + .55 * smooth01(-.6, .5, dx * s / r); f = 1 + flare * u * w; P[i, 0] = cx + dx * f; P[i, 2] = cz + dz * f
    st = np.r_[0, np.cumsum(g['sizes'])]; S, fv, fuv = [], [], []; low = on & (P[:, 1] < yc); Y = P[:, 1].copy(); done = {}; flat = set(); used = {}
    for a, b in zip(st[:-1], st[1:]):
        f, u = g['fv'][a:b], g['fuv'][a:b]
        if low[f].all(): continue
        S.append(b - a); fv += list(f); fuv += list(u); n = len(f)
        for q in range(n):
            if not low[f[q]]: continue
            flat.add(f[q])
            for o in ((q + 1) % n, (q - 1) % n):
                if not low[f[o]]: done.setdefault(f[q], (f[o], (yc - Y[f[q]]) / (Y[f[o]] - Y[f[q]]))); used.setdefault(u[q], (u[o], (yc - Y[f[q]]) / (Y[f[o]] - Y[f[q]]))); break
    P0, uv0 = P.copy(), uv.copy()
    for v, (o, t) in done.items(): P[v] = P0[v] + (P0[o] - P0[v]) * t
    for v, (o, t) in used.items(): uv[v] = uv0[v] + (uv0[o] - uv0[v]) * t
    for v in flat - set(done): P[v, 1] = yc
    g['sizes'], g['fv'], g['fuv'] = np.array(S), np.array(fv), np.array(fuv); g['P'][low & ~np.isin(np.arange(len(P)), fv), 1] = yc
def prints(g, own, im, items, font, neck):
    """items: (piece, text, centre x, centre y below the neck joint, width m, colour, back?) painted on the garment photo by real position"""
    from PIL import Image, ImageDraw, ImageFont; import fabric as FB; from scipy.ndimage import map_coordinates
    S = im.shape[0]; Pm, ok = FB.raster(g, S)
    for pc, text, cx, cy, wd, col, back in items:
        cy = neck + cy
        f = ImageFont.truetype(font, 220); b = f.getbbox(text); T = Image.new('L', (b[2] - b[0] + 40, b[3] - b[1] + 40), 0); ImageDraw.Draw(T).text((20 - b[0], 20 - b[1]), text, font=f, fill=255); A = np.asarray(T, float) / 255; k = (b[2] - b[0]) / wd
        x = (Pm[..., 0] - cx) * (-1 if back else 1) * k + A.shape[1] / 2; y = (cy - Pm[..., 1]) * k + A.shape[0] / 2; m = np.isin(own, [pc]) & ok & (x > 0) & (y > 0) & (x < A.shape[1] - 1) & (y < A.shape[0] - 1); a = np.zeros((S, S)); a[m] = map_coordinates(A, [y[m], x[m]], order=1); a = a[..., None] * .96; im = im * (1 - a) + np.array(col, float) * a
    return im
TAIL = dict(line=[(0, .0565), (12, .0575), (24, .0570), (38, .051), (52, .040), (66, .027), (78, .014), (88, .002), (100, -.002), (108, .006), (114, .020), (122, .026), (134, .000), (148, -.030), (180, -.048)], n=8600, n_tail=950, seg=10, lift=.0075, width=.0050, tie_y=.050, length=.25, side_locks=26)
def tail_path(head, st):
    ey = head.eye[1]; i = np.where((np.abs(head.sp[:, 0]) < .012) & (np.abs(head.sp[:, 1] - ey - st['tie_y']) < .008) & (head.sp[:, 2] < head.c[2]))[0]; T = head.sp[i].mean(0) * [0, 1, 1]; n = nz(head.sn[i].mean(0) * [0, 1, 1]); T = T + n * .012
    L = st['length']; u = np.linspace(0, 1, 41); d = nz(n * .9 + [0, .35, 0]); p = T.copy(); C = [p]
    if st.get('bun'):                                                    # the tail is wound into a knot
        x = np.array([1., 0, 0]); y = nz(np.cross(n, x)); a = np.linspace(0, 2 * np.pi * 1.9, 41); q = np.interp(u, [0, .15, 1], [.004, .021, .015]); return T, n, T + n * (.006 + .018 * u)[:, None] + (x * np.cos(a)[:, None] + y * np.sin(a)[:, None]) * q[:, None]
    for k in range(40): d = nz(d + np.array([0, -.30, .012]) * (1 if k > 2 else .5)); p = p + d * L / 40; C.append(p)
    return T, n, np.array(C)
def grow(head, st, seed=3):
    """hair combed back to the tie. -> V, N, UV, Q, arc length on the tail (-1 on the scalp)"""
    r = np.random.default_rng(seed); ey = head.eye[1]; T, nT, C = tail_path(head, st); I, w = head.pick(r, 160000); P = (head.V[head.T[I]] * w[:, :, None]).sum(1); N = nz((head.N[head.T[I]] * w[:, :, None]).sum(1)); m, az = head.margin(P, st['line']); ear = np.abs(P[:, 0]) > np.percentile(np.abs(P[:, 0]), 99.)
    P_, N_, m_, az_ = P, N, m, az; ear_ = ear
    ok = (m + r.normal(-.0015, .0035, len(P)) - r.exponential(.0045, len(P)) > -.001) & (N[:, 1] > -.6) & ~ear; P, N, m, az = P[ok], N[ok], m[ok], az[ok]; pr = 1 + 3.5 * np.exp(-(m / .012) ** 2); i = r.choice(len(P), st['n'], replace=False, p=pr / pr.sum()); P, N, m, az = P[i], N[i], m[i], az[i]; n = len(P); lay = r.random(n) ** .8; seg = st['seg']
    Lm = np.minimum(r.uniform(.07, .16, n), np.linalg.norm(P - T, axis=1) * 1.25); p = P - N * .001; pts = [p]; wob = r.normal(0, .07, (n, 3)); K = 24
    for k in range(1, K + 1):
        t = k / K; d, j = head.kd.query(p); nn = head.sn[j]; to = T - p; dist = np.linalg.norm(to, axis=1); dr = nz(to) + wob * np.minimum(dist / .05, 1)[:, None]; dr = nz(dr - nn * (dr * nn).sum(1, keepdims=True)); stp = np.minimum(Lm / K, dist * .5); q = p + dr * stp[:, None]; d, j = head.kd.query(q); nn = head.sn[j]; h = ((q - head.sp[j]) * nn).sum(1); near = smooth01(.05, .012, np.linalg.norm(q - T, axis=1)); want = .0012 + st['lift'] * lay * np.sin(np.pi * min(t * .8 + .06, 1)) * (.35 + .65 * smooth01(.0, .05, m)) + .006 * near; q = q + nn * (want - h)[:, None] * .7; pts.append(q); p = q
    res = lambda G, s: (lambda L: np.stack([np.stack([np.interp(np.linspace(0, L[i, -1], s + 1), L[i], G[i, :, a]) for a in range(3)], 1) for i in range(len(G))]))(np.c_[np.zeros(len(G)), np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=2) + 1e-9, 1)])
    G = res(np.stack(pts, 1), seg); u = np.linspace(0, 1, seg + 1); nn = head.sn[head.kd.query(G.reshape(-1, 3))[1]].reshape(n, seg + 1, 3); cs = 128 / 800; out = []; arcs = []
    def rib(G, nn, ww, tp, tilt, u0, u1, arc, flip=None):
        tg = nz(np.gradient(G, axis=1)); sd = nz(np.cross(tg, nn)); sd = nz(sd + nn * tilt[:, None, None]); k, s = len(G), G.shape[1] - 1; A = G - sd * (ww[:, None] * tp / 2)[..., None]; B = G + sd * (ww[:, None] * tp / 2)[..., None]; U = np.zeros((k, s + 1, 2, 2)); U[:, :, 0, 0] = u0[:, None]; U[:, :, 1, 0] = u1[:, None]; U[..., 1] = 1 - np.linspace(0, 1, s + 1)[None, :, None] * .98 - .01
        if flip is not None: U[flip, :, :, 1] = .16 + .82 * np.linspace(0, 1, s + 1)[None, :, None] ** .7
        base = np.arange(k)[:, None] * 2 * (s + 1) + np.arange(s)[None] * 2
        out.append((np.stack([A, B], 2).reshape(-1, 3), np.stack([nz(nn - sd * .45), nz(nn + sd * .45)], 2).reshape(-1, 3), U.reshape(-1, 2), np.stack([base, base + 1, base + 3, base + 2], -1).reshape(-1, 4))); arcs.append(np.repeat(arc, 2, 1).ravel() if arc is not None else np.full(2 * k * (s + 1), -1.))
    c4 = r.integers(0, 6, n) * cs; rib(G, nn, st['width'] * r.uniform(.6, 1.2, n) * (.28 + .72 * smooth01(.000, .022, m)), 1 - .25 * u[None] ** 3, r.normal(0, .25, n), c4 + .004, c4 + cs - .004, None, m < .020)      # along the hairline the fine tips of the texture lie at the root
    ns = 2400; pw = .05 + 2.5 * np.exp(-(m / .007) ** 2); i = r.choice(n, ns, p=pw / pw.sum()); a = u[None, :, None]; g = G[i, :1] + (G[i] - G[i, :1]) * r.uniform(.25, .8, (ns, 1, 1)) + nn[i] * r.uniform(.001, .007, (ns, 1, 1)) * a ** 1.3 + r.normal(0, .006, (ns, 1, 3)) * a ** 1.5; rib(g, nn[i], r.uniform(.00034, .0006, ns), 1 - .6 * u[None], np.zeros(ns), np.full(ns, .972), np.full(ns, .988), None)
    nb = st.get('baby', 2600); pb = smooth01(-.0085, .004, m_) ** 1.6 * (m_ < .007) * (N_[:, 1] > -.6) * ~ear_ * ((np.abs(az_ - 100) > 13)); i = r.choice(len(P_), nb, replace=False, p=pb / pb.sum()); p = P_[i]; n0 = N_[i]; a = u[None, :, None]; dr = nz(T - p); dr = nz(dr + r.normal(0, .28, (nb, 3))); dr = nz(dr - n0 * (dr * n0).sum(1, keepdims=True)); g = p[:, None] + dr[:, None] * (r.uniform(.007, .020, nb)[:, None, None] * a) + nz(np.cross(dr, n0))[:, None] * (r.normal(0, .0025, nb)[:, None, None] * a ** 2); d, j = head.kd.query(g.reshape(-1, 3)); nh = head.sn[j]; q = g.reshape(-1, 3); h_ = ((q - head.sp[j]) * nh).sum(1); g = (q + nh * (np.repeat(r.uniform(.0004, .0016, nb), seg + 1) - h_)[:, None]).reshape(g.shape); rib(g, nh.reshape(g.shape), r.uniform(.00022, .00042, nb), 1 - .75 * u[None], np.zeros(nb), np.full(nb, .972), np.full(nb, .988), None)      # short fine hairs that soften the line
    k = st['side_locks'] * 2                                             # a few loose locks in front of each ear
    if k:
        i = np.where((az > 56) & (az < 74) & (m < .012) & (m > .001))[0]; i = r.choice(i, k); s = np.sign(P[i, 0]); t = np.linspace(0, 1, seg + 1); ln = r.uniform(.035, .085, k); g = P[i][:, None] + np.stack([s[:, None] * (.006 * np.sin(t * 2.4)[None] + r.normal(0, .003, (k, 1)) * t), -ln[:, None] * t, (.006 * np.sin(t * 3)[None] - .004 * t) + r.normal(0, .005, (k, 1)) * t], 2); d, j = head.kd.query(g.reshape(-1, 3)); q = g.reshape(-1, 3); nh = head.sn[j]; h = ((q - head.sp[j]) * nh).sum(1); g = (q + nh * np.maximum(.0022 - h, 0)[:, None]).reshape(g.shape); rib(g, nh.reshape(g.shape), np.full(k, .0026), 1 - .7 * t[None], r.normal(0, .2, k), (c := r.integers(0, 6, k) * cs) + .004, c + cs - .004, None)
    nt = st['n_tail']; s = 16; t = np.linspace(0, 1, s + 1); Ct = np.stack([np.interp(t, np.linspace(0, 1, len(C)), C[:, a]) for a in range(3)], 1); tg = nz(np.gradient(Ct, axis=0)); X = np.array([1., 0, 0]); Yv = nz(np.cross(tg, X)); rad = np.interp(t, [0, .05, .16, .45, .8, 1], [.0085, .0095, .0165, .0215, .015, .0045]) if not st.get('bun') else np.interp(t, [0, .1, .8, 1], [.009, .013, .013, .006]); th = r.uniform(0, 2 * np.pi, nt); q = r.random(nt) ** .5; end = r.uniform(.72, 1.03, nt); wv = r.uniform(0, 6.3, nt)
    tt = t[None] * end[:, None]; at = lambda A: np.stack([np.interp(tt, t, A[:, a]) for a in range(3)], 2); rr = np.interp(tt, t, rad) * q[:, None]; th_ = th[:, None] + .25 * np.sin(tt * 5 + wv[:, None]); o = X * np.cos(th_)[..., None] + at(Yv) * np.sin(th_)[..., None]; G = at(Ct) + o * rr[..., None] + np.stack([np.sin(tt * 7 + wv[:, None]), 0 * tt, np.cos(tt * 6 + wv[:, None])], 2) * (.0022 * tt)[..., None]; c = r.integers(0, 6, nt) * cs; rib(G, nz(o + .15 * at(Yv)), np.full(nt, .0068) * r.uniform(.6, 1.2, nt), .75 + .25 * np.sin(np.pi * t[None]), r.normal(0, .35, nt), c + .004, c + cs - .004, tt * st['length'])
    b0 = np.cumsum([0] + [len(x[0]) for x in out]); return np.concatenate([x[0] for x in out]), np.concatenate([x[1] for x in out]), np.concatenate([x[2] for x in out]), np.concatenate([x[3] + b for x, b in zip(out, b0)]), np.concatenate(arcs)
def band(head, st, color=(.02, .02, .025)):
    import acc; T, n, C = tail_path(head, st); a = np.linspace(0, 2 * np.pi, 20, endpoint=False); d = nz(C[2] - C[0]); x = np.array([1., 0, 0]); y = np.cross(d, x); return [acc.tube(C[1] + d * o + (x * np.cos(a)[:, None] + y * np.sin(a)[:, None]) * .0092, .0030, 8, closed=True) for o in (0., .0045)]
class Tail:
    """three bones along the pony tail; a hanging chain follows the head of every clip"""
    def __init__(s, rig, head, st): s.rig, s.st = rig, st; _, _, C = tail_path(head, st); s.k = [0, 13, 26, 40]; s.B = C[s.k]; s.L = np.linalg.norm(np.diff(s.B, axis=0), axis=1); s.hc = head.c; s.h = rig.names.index('head'); s.ch = rig.names.index('chest'); s.nb = rig.P['neck'] + [0, -.03, 0]
    def weights(s, arc, n0):
        """columns appended to the skin weights"""
        W = np.zeros((len(arc), n0 + 3)); a = np.clip(arc / s.st['length'], 0, 1) * 3; on = (arc >= 0) & (not s.st.get('bun')); W[~on, s.h] = 1; k = np.array([0., 1., 2.]); w = np.maximum(1 - np.abs(a[:, None] - .5 - k), 0); w[a < .5] = [1, 0, 0]; w[a > 2.5] = [0, 0, 1]; f = smooth01(0, .25, a)[:, None]; W[on, n0:] = (w * f)[on]; W[on, s.h] = 1 - f[on, 0]; return W
    def nodes(s, o, nid, skin):
        W = s.rig.W['head']; ids = []
        for i in range(3):
            q = {'name': f'ponytail{i + 1}', 'translation': [float(x) for x in (W.inv().apply(s.B[0] - s.rig.P['head']) if not i else s.B[i] - s.B[i - 1])]}
            if not i: q['rotation'] = [float(x) for x in W.inv().as_quat()]
            o.g['nodes'].append(q); ids.append(len(o.g['nodes']) - 1); par = o.g['nodes'][nid['head'] if not i else ids[-2]]; par.setdefault('children', []).append(ids[-1])
        s.ids = ids; ib = []
        for i in range(3): m = np.eye(4); m[:3, 3] = -s.B[i]; ib.append(m.T.reshape(16))
        return ids, np.array(ib, 'f4')
    def clip(s, c, speed=0., loop=False, fps=60):
        """verlet chain -> times and local rotations of the three bones"""
        n = max(int(round(c.T * fps)), 1); ts = np.linspace(0, c.T, n + 1); M = np.array([c.pose(t) for t in ts]); H_, Ch = M[:, s.h], M[:, s.ch]; pre = [0] * 60 if not loop else list(range(n)) * max(int(np.ceil(2. / c.T)), 1); seq = pre + list(range(n + 1)); ap = lambda m, p: p @ m[:3, :3].T + m[:3, 3]; p = ap(H_[seq[0]], s.B); q = p.copy(); dt = 1 / fps; O = []; g = np.array([0, -9.8, -min(speed, 6.) * .9]); nbk = np.array([0, .25, -1.]) / 1.031
        for i, f in enumerate(seq):
            m = H_[f]; rest = ap(m, s.B); jump = i and abs(seq[i] - seq[i - 1]) > 1 and not loop; v = (p - q) * .965; q = p.copy(); p = p + v + g * dt * dt; p = p + (rest - p) * np.array([1, .020, .008, .004])[:, None]; cb = ap(Ch[f], s.nb); nb = Ch[f][:3, :3] @ nbk; hc = ap(m, s.hc)
            for _ in range(6):
                p[0] = rest[0]
                for a in range(3): d = p[a + 1] - p[a]; l = np.linalg.norm(d); e = d * (1 - s.L[a] / l); p[a + 1] -= e * (1. if a == 0 else .6); p[a] += e * (0. if a == 0 else .4)
                for a in (1, 2, 3):
                    d = p[a] - hc; l = np.linalg.norm(d); p[a] += d / l * max(.112 - l, 0); h = (p[a] - cb) @ nb; p[a] += nb * max(.045 - h, 0)
            for a in range(3): d = p[a + 1] - p[a]; p[a + 1] = p[a] + d * s.L[a] / np.linalg.norm(d)
            if i >= len(pre): O.append(p.copy())
        O = np.array(O)
        if loop and n > 12: k = 8; w = np.linspace(0, 1, k + 1)[:, None, None]; O[-k - 1:] += (O[0] - O[-1]) * w
        from rig2 import rb
        out = np.zeros((n + 1, 3, 4)); b = np.diff(s.B, axis=0)
        for f in range(n + 1):
            Rh = R.from_matrix(H_[f][:3, :3]); par = Rh * s.rig.W['head']; G = Rh
            for a in range(3): d = O[f, a + 1] - O[f, a]; G = rb(nz(G.apply(b[a])), nz(d)) * G; out[f, a] = (par.inv() * G).as_quat(); par = G
        k = slice(None, None, 2) if n % 2 == 0 else slice(None); return ts[k], out[k]

class Hem:
    """evens out the legs of the shorts after the simulation: no teeth along the hem, no thigh through the front. Changes the skin weights of the shorts (one thigh per leg)"""
    def __init__(s, c, rig, body_n):
        from rig2 import lbs, inv_lbs
        s.lbs, s.inv, s.c = lbs, inv_lbs, c; P = c['P']; hip = rig.P['hips'][1]; nm = rig.names; T = c['lab'][:, 2] > .5; y = P[:, 1]; s.T = np.where(T & (y < hip - .02))[0]; s.hem = y[T].min(); side = (P[:, 0] < 0).astype(int); k = smooth01(hip - .03, hip - .11, y) * T; tgt = np.zeros_like(c['W'])
        lr = 1 / (1 + np.exp(-P[:, 0] / .009)); tgt[:, nm.index('thigh.L')] = lr; tgt[:, nm.index('thigh.R')] = 1 - lr
        s.W0 = c['W'].copy(); c['W'] = s.W = c['W'] * (1 - k[:, None]) + tgt * k[:, None]; s.w = (smooth01(hip - .02, hip - .09, y) * T)[:, None]; BP = c['BP'][:body_n]; leg = [nm.index(n) for n in ('thigh.L', 'thigh.R')]; F = c['BF'][c['BF'].max(1) < body_n]; on = np.unique(F[F >= 0]); ok = on[(BP[on, 1] < hip + .03) & (BP[on, 1] > s.hem - .16)]; s.leg = [ok[(c['BW'][ok][:, leg[q]] > .3) & (np.sign(BP[ok, 0]) == (1 - 2 * q))] for q in (0, 1)]; s.Ts = [s.T[side[s.T] == q] for q in (0, 1)]; s.BP, s.BW, s.BF, s.n = BP, c['BW'][:body_n], F, body_n
    def fix(s, r, M):
        """only the legs of the shorts and the thighs are computed"""
        c = s.c; A = np.where(s.w[:, 0] > 0)[0]; A = np.union1d(A, s.T); pos = np.full(len(c['P']), -1); pos[A] = np.arange(len(A)); S = c['Sm'][A][:, A]; w = s.w[A]; P, W0, W = c['P'][A], s.W0[A], s.W[A]; Ts = [pos[t] for t in s.Ts]
        al = np.unique(np.concatenate(s.leg)); F = s.BF[np.isin(s.BF, al).any(1)]; u = np.unique(F[F >= 0]); q = np.full(s.n, -1); q[u] = np.arange(len(u)); F = np.where(F >= 0, q[F], -1); BP, BW = s.BP[u], s.BW[u]; Ls = [q[l] for l in s.leg]; out = r.copy()
        for f in range(len(r)):
            X0 = s.lbs(P, W, M[f]); D = s.lbs(P + r[f][A], W0, M[f]) - X0; l = np.linalg.norm(D, axis=1, keepdims=True); D *= np.minimum(1, .045 / np.maximum(l, 1e-9)) * w + 1 - w
            for _ in range(14): D += .6 * w * (S @ D - D)
            B = s.lbs(BP, BW, M[f]); N = normals(B, F); kd = [cKDTree(B[L]) for L in Ls]
            for it in range(4):
                E = np.zeros_like(D)
                for T, L, k in zip(Ts, Ls, kd): X = X0[T] + D[T]; d, j = k.query(X, k=3); n = nz(N[L][j].mean(1)); h = ((X - B[L][j].mean(1)) * n).sum(1); E[T] = np.clip(.008 - h, 0, .06)[:, None] * n * (h > -.08)[:, None]
                E0 = E
                for _ in range(3): E = .5 * E + .5 * (S @ E)
                D += w * np.where(np.linalg.norm(E0, axis=1, keepdims=True) > np.linalg.norm(E, axis=1, keepdims=True), E0, E)
            for _ in range(6): D += .6 * w * (S @ D - D)
            out[f][A] = s.inv(X0 + D, W, M[f]) - P
        return out
