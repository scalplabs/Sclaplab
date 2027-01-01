"""Teeth, and tears that can be switched off: every tear node is called tears_* (hide them, or leave them: outside the crying clips they are folded away)."""
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R, Slerp
from cloth import normals, quads
import hair as H
smooth01, nz = H.smooth01, H.nz
def trace(P, N, start, down, drift, length, kd, step=.0015):
    """a drop's way over the skin: always down, a little to one side"""
    p = start.copy(); out = [p.copy()]; v = None
    for k in range(int(length / step)):
        d, j = kd.query(p, k=12); w = 1 / (d + 1e-4); n = nz((N[j] * w[:, None]).sum(0)); q = nz(down + drift(k * step)); t = q - n * (q @ n); t = nz(t); v = t if v is None else nz(v * .7 + t * .3); p = p + v * step; d, j = kd.query(p, k=12); w = 1 / (d ** 2 + 1e-7); w /= w.sum(); n = nz((N[j] * w[:, None]).sum(0)); p = p + n * (((P[j] - p) * n).sum(1) @ w); out.append(p.copy())
    return np.array(out)
class Tears:
    def __init__(s, rig, P, F, W, N, mo, lid):
        """P.. : skin of the head; mo: face shapes (d, dn) on those vertices; lid[d]: points of the lower lid rim"""
        s.rig = rig; s.P, s.W, s.N, s.mo = P, W, N, mo; s.kd = cKDTree(P); s.path = []; r = np.random.default_rng(4)
        for d, sg in (('L', 1), ('R', -1)):
            c = rig.P['eye.' + d]; L = lid[d]; L = L[np.argsort(L[:, 0] * sg)]; n = len(L)
            for f, dr, ln, wd in ((.30, (.05, .30), .088, .0042), (.66, (.02, -.10), .098 + .006 * sg, .0050)):
                a = L[int(f * (n - 1))] + np.array([0, -.0012, .0006]); w_ = r.uniform(0, 6); s.path.append((trace(P, N, a, np.array([0, -1., 0]), lambda x, q=dr, w_=w_, sg=sg: np.array([sg * (q[0] + (q[1] - q[0]) * min(x / .05, 1) + .10 * np.sin(x * 260 + w_)), 0, 0]), ln, s.kd), wd, sg))
    def skin(s, X, k=6):
        """weights on the skin for points near it: indices, weights"""
        d, j = s.kd.query(X, k=k); w = 1 / (d ** 2 + 2e-7); return j, w / w.sum(1, keepdims=True)
    def streaks(s):
        """ribbons with a round back -> verts, quads, normals, face shapes, and the folded-away shape"""
        V, Q, Nn, W, D, dry = [], [], [], [], [], []; s.uv = []; b = 0; m = 7
        for X, wd, sg in s.path:
            n = len(X); u = np.linspace(0, 1, n); j, w = s.skin(X); nn = nz((s.N[j] * w[..., None]).sum(1)); t = nz(np.gradient(X, axis=0)); sd = nz(np.cross(t, nn)); wdt = wd * (.55 + .25 * np.sin(u * 9 + sg) ** 2 + .55 * np.exp(-((u - .97) / .035) ** 2)) * smooth01(0, .03, u) * smooth01(1.0, .985, u) ** .5; hgt = .00035 + .0009 * np.exp(-((u - .965) / .03) ** 2); a = np.linspace(-1, 1, m)
            G = X[:, None] + sd[:, None] * (a[None, :, None] * wdt[:, None, None] / 2) + nn[:, None] * ((1 - a ** 2)[None, :, None] * hgt[:, None, None] - .00012); fn = nz(nn[:, None] + sd[:, None] * (a * .9)[None, :, None]); I = np.arange(n * m).reshape(n, m) + b; Q.append(np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4)); V.append(G.reshape(-1, 3)); s.uv.append(np.stack([np.tile(a * .5 + .5, n), np.repeat(u * .8, m)], 1)); Nn.append(fn.reshape(-1, 3)); W.append(np.repeat((s.W[j] * w[..., None]).sum(1), m, 0)); D.append([np.repeat((d[j] * w[..., None]).sum(1), m, 0) for d, _ in s.mo]); dry.append(np.repeat(X[:1] - nn[:1] * .004, n * m, 0) - G.reshape(-1, 3)); b += n * m
        V, Q, Nn, W, dry = (np.concatenate(x) for x in (V, Q, Nn, W, dry)); D = [np.concatenate([x[k] for x in D]) for k in range(len(s.mo))]; return V, Q, Nn, W, [(d, 0 * d) for d in D] + [(dry, 0 * dry)]
    def at(s, k, u, M, we):
        """world position of a bead at part u of path k. M: bone matrices of the frame, we: face shape weights"""
        X = s.path[k][0]; f = np.clip(u, 0, 1) * (len(X) - 1); i = int(f); x = X[i] + (X[min(i + 1, len(X) - 1)] - X[i]) * (f - i); j, w = s.skin(x[None]); j, w = j[0], w[0]; x = x + sum(we[q] * (d[j] * w[:, None]).sum(0) for q, (d, _) in enumerate(s.mo)); n = nz((s.N[j] * w[:, None]).sum(0)); A = ((s.W[j] * w[:, None]).sum(0)[:, None, None] * M).sum(0); return A[:3, :3] @ (x + n * .0006) + A[:3, 3], nz(A[:3, :3] @ n)
def texture(path):
    """water on skin: nearly clear, a little darker than the skin, with a broken bright line; upper part of the picture (v > .82) is for the drops"""
    from PIL import Image
    from scipy.ndimage import gaussian_filter1d
    h, w = 1024, 128; r = np.random.default_rng(3); v = 1 - (np.arange(h)[:, None] + .5) / h; u = ((np.arange(w) + .5) / w)[None]; nz_ = lambda s: (lambda q: (q - q.min()) / (q.max() - q.min()))(gaussian_filter1d(r.normal(0, 1, h), s))[:, None]
    wob = .36 + .10 * (nz_(40) - .5); line = np.exp(-((u - wob) / (.055 + .05 * nz_(25))) ** 2) * smooth01(.30, .62, nz_(14)); rim = .35 * np.exp(-((u - .80) / .05) ** 2) * smooth01(.45, .7, nz_(18)); edge = smooth01(0, .14, u) * smooth01(1, .86, u); tip = np.exp(-((v - .775) / .012) ** 2 - ((u - .42) / .16) ** 2); hi = np.clip(.80 * line + rim + .9 * tip, 0, 1) * edge; base = .20 * edge
    k = (v - .82) / .18; spot = np.exp(-((u - .20) / .05) ** 2 - ((k - .66) / .13) ** 2); low = .55 * np.exp(-((u - .30) / .10) ** 2 - ((k - .22) / .08) ** 2); d = v > .82; hi = np.where(d, np.clip(spot + low, 0, 1), hi); base = np.where(d, .22, base)
    al = hi + base * (1 - hi); c = (np.array([250, 252, 255.])[None, None] * hi[..., None] + np.where(d[..., None], [[[225, 205, 198.]]], [[[176, 112, 90.]]]) * (base * (1 - hi))[..., None]) / np.maximum(al, 1e-4)[..., None]; Image.fromarray(np.dstack([c, al * 255]).clip(0, 255).astype('u1'), 'RGBA').save(path); return path
def bead(r=1., n=16, m=10, tail=.55):
    """a drop, pointed upwards, radius 1"""
    th = np.linspace(0, np.pi, m); a = np.arange(n) * 2 * np.pi / n; y = np.cos(th); rr = np.sin(th) * (1 - tail * smooth01(.0, 1., y)); y = y * (1 + .9 * smooth01(0, 1, y)); V = np.stack([np.outer(rr, np.cos(a)), np.repeat(y[:, None], n, 1), np.outer(rr, np.sin(a))], -1).reshape(-1, 3) * r; V = np.concatenate([V.reshape(m, n, 3), V.reshape(m, n, 3)[:, :1]], 1).reshape(-1, 3); uv = np.stack([np.tile(np.arange(n + 1) / n, m), np.repeat(.99 - .16 * np.linspace(0, 1, m), n + 1)], 1); I = np.arange(m * (n + 1)).reshape(m, n + 1); return V, np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4), uv, nz(V * [1, .6, 1] + [0, 1e-6, 0])
def act_tears(tr, c, tt, wf, gasps=(3.1, 5.2, 9.0, 11.0), start=2.0):
    """for a crying clip: dryness of the streaks, sliding beads, flying drops. -> dry(t), {node: (pos, scale)}"""
    n = len(tt); M = [c.pose(t) for t in tt]; dry = 1 - smooth01(start, start + 1.3, tt); o = {}; r = np.random.default_rng(9); np_ = len(tr.path)
    for b in range(6):
        k = b % np_; T = r.uniform(1.5, 2.3); t0 = start + .9 + b * .47; P = np.zeros((n, 3)); S = np.zeros(n)
        for i, t in enumerate(tt):
            q = (t - t0) / T; cyc = np.floor(q); u = q - cyc; u = u ** 1.5 * (1 + .12 * np.sin(u * 14)) if q > 0 else 0; P[i], _ = tr.at(k, u, M[i], wf[i]); S[i] = .0017 * smooth01(0, .12, u) * smooth01(1.02, .93, u) * (q > 0)
        o[f'tears_bead{b + 1}'] = (P, S)
    for b in range(12):
        g = gasps[b // 3 % len(gasps)] + .10 * (b % 3) + .03; k = b % np_; i0 = int(np.searchsorted(tt, g)); P = np.zeros((n, 3)); S = np.zeros(n)
        if i0 >= n: continue
        p0, nn = tr.at(k, r.uniform(.55, 1.), M[i0], wf[i0]); v = nn * r.uniform(.35, .75) + np.array([r.uniform(-.25, .25), r.uniform(.25, .75), r.uniform(.0, .25)]); d = tt - tt[i0]; P = p0 + v * d[:, None] - np.array([0, 4.9, 0]) * (d ** 2)[:, None]; S = r.uniform(.0016, .0028) * (d >= 0) * (P[:, 1] > .004); P[d < 0] = p0; P[:, 1] = np.maximum(P[:, 1], .004); o[f'tears_drop{b + 1}'] = (P, S)
    return dry, o
