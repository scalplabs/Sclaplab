"""Changes to a ready garment before it is simulated: longer coat or skirt, tie, badges, epaulettes (sewn on, they ride on the cloth)."""
import numpy as np
from scipy.spatial import cKDTree
def smooth01(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def lengthen(g, ch, parts, y0, hem, widen, c):
    """everything of these pieces below y0 is stretched down so that its hem lands at `hem`"""
    m = np.isin(ch, parts) & (g['P'][:, 1] < y0); y = g['P'][m, 1]; k = (y0 - hem) / (y0 - y.min()); t = (y0 - y) / (y0 - y.min()); P = g['P'][m]; f = 1 + widen * t; P[:, 1] = y0 - (y0 - y) * k; P[:, 0] = c[0] + (P[:, 0] - c[0]) * f; P[:, 2] = c[2] + (P[:, 2] - c[2]) * f; old = g['P']; g['P'] = g['P'].copy(); g['P'][m] = P
    for k in np.unique(ch):                                            # buttons move but keep their shape
        i = np.where(ch == k)[0]
        if len(i) < 60 and k not in parts and np.abs(old[i, 0]).max() < .06: j = cKDTree(old[np.where(m)[0]]).query(old[i].mean(0))[1]; d = (g['P'] - old)[np.where(m)[0][j]]; g['P'][i] = old[i] + d
SW = {}
def swatch(k, n=40): return (.004 + .012 * (k % n), .004 + .012 * (k // n))
def sew(g, items, ref):
    """items: (V, F quads, colour); ref: indices of garment vertices to ride on. Colours go to small swatches in a texture corner"""
    kd = cKDTree(g['P'][ref]); g['sw'] = g.get('sw', []); g['patch_v'] = g.get('patch_v', []); n0 = len(g['P'])
    for V, F, col in items:
        n = len(g['P']); u = len(g['uv']); _, j = kd.query(V, k=4); W = g['W'][ref[j]].mean(1); g['P'] = np.concatenate([g['P'], V]); g['W'] = np.concatenate([g['W'], W]); g['sw'].append((0, 0, 0) if isinstance(col, dict) else col); own = isinstance(col, dict); s = cloth_uv(np.array(col['uv']), V, V.mean(0)) if own else [swatch(len(g['sw']) - 1)]; g['uv'] = np.concatenate([g['uv'], s])
        k = np.where(F[:, 3] >= 0, 4, 3); fv = np.concatenate([f[:a] for f, a in zip(F, k)]); g['sizes'] = np.concatenate([g['sizes'], k]).astype(int); g['fv'] = np.concatenate([g['fv'], fv + n]).astype(int); g['fuv'] = np.concatenate([g['fuv'], u + fv if own else np.full(len(fv), u)]).astype(int); g['patch_v'] += list(range(n, n + len(V)))
def front(g, ref, x, y, r=.02, off=.004):
    """point on the outside of the garment front at (x, y)"""
    P = g['P'][ref]; P = P[P[:, 2] > np.median(P[:, 2]) - .02]; d = np.hypot(P[:, 0] - x, P[:, 1] - y); m = d < np.sort(d)[min(12, len(d) - 1)]; q = P[m]; z = (q[:, 2] * np.exp(-(d[m] / r) ** 2)).sum() / np.exp(-(d[m] / r) ** 2).sum(); return np.array([x, y, z + off])
def slab(fr, x, y, w, h, off=.004, bulge=.002, n=5):
    """a small rounded plate lying on the garment front"""
    u = np.linspace(-1, 1, n); tp = (lambda b: 1 - .62 * max(-b, 0) ** 1.6) if h > .03 else (lambda b: 1.); G = np.array([[fr(x + a * w / 2 * tp(b), y + b * h / 2, off + bulge * (1 - a * a) * (1 - b * b)) for a in u] for b in u[::-1]]); I = np.arange(n * n).reshape(n, n); F = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4); ed = np.r_[I[0], I[1:, -1], I[-1, -2::-1], I[-2:0:-1, 0]]; V = G.reshape(-1, 3); B = V[ed] - [0, 0, off + .002]; k = len(ed); E = np.array([[ed[i], ed[(i + 1) % k], n * n + (i + 1) % k, n * n + i] for i in range(k)]); return np.concatenate([V, B]), np.concatenate([F, E])
def tie(fr, ytop, ybot, col_w=(.032, .078), n=26):
    u = np.linspace(-1, 1, 7); rows = []
    for t in np.linspace(0, 1, n):
        y = ytop + (ybot - ytop) * t; w = np.interp(t, [0, .06, .09, .85, 1], [.040, .034, col_w[0] - .006, col_w[1], .004]) / 2; th = np.interp(t, [0, .05, .09, 1], [.011, .012, .007, .007]); rows.append([fr(a * w, y, th - .004 * a * a) if True else None for a in u])
    G = np.array(rows); zc = G[:, :, 2].mean(1); zc = np.convolve(np.r_[[zc[0]] * 3, zc, [zc[-1]] * 3], np.ones(7) / 7, 'valid'); G[:, :, 2] += (zc - G[:, :, 2].mean(1))[:, None]; I = np.arange(n * 7).reshape(n, 7); F = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4); return G.reshape(-1, 3), F

def cloth_uv(uv0, V, o, scale=.55):
    """texture coordinates inside a plain area of the garment's own cloth"""
    return uv0 + np.stack([V[:, 0] - o[0], V[:, 1] - o[1]], 1) * scale
def flap(P, quad, h, off=.0045, n=9, m=5, drop=.0):
    """pocket flap over the four corner points (top outer, top inner, bottom inner, bottom outer), lying on the jacket"""
    kd = cKDTree(P); a, b, c, d = (np.asarray(q, float) for q in quad); u = np.linspace(0, 1, n); v = np.linspace(0, 1, m); G = np.zeros((m, n, 3))
    for i, y in enumerate(v):
        for j, x in enumerate(u):
            r = .12 * (max(abs(2 * x - 1) - .82, 0) / .18) ** 2 * (y > .7); q = (a * (1 - x) + b * x) * (1 - y) + (d * (1 - x) + c * x) * y + (a - d) * r; e, k = kd.query(q, k=6); G[i, j] = np.average(P[k], axis=0, weights=1 / (e + .004)) * [0, 0, 1] + q * [1, 1, 0]
    out = np.gradient(G, axis=1); N = np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0)); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9; N *= np.sign((N * [0, 0, 1]).sum(2, keepdims=True).mean() or 1); G = G + N * (off + .0015 * np.sin(np.linspace(0, np.pi, m)))[:, None, None] if False else G + N * off
    I = np.arange(n * m).reshape(m, n); F = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4); ed = np.r_[I[0], I[1:, -1], I[-1, -2::-1], I[-2:0:-1, 0]]; V = G.reshape(-1, 3); k = len(ed); B = V[ed] - N.reshape(-1, 3)[ed] * (off + .001); E = np.array([[ed[i], ed[(i + 1) % k], n * m + (i + 1) % k, n * m + i] for i in range(k)])
    if ((V[F[0, 1]] - V[F[0, 0]])[None] is not None) and np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])[:, 2].mean() < 0: F = F[:, ::-1]
    return np.concatenate([V, B]), np.concatenate([F, E])
def collar(P, seam, axis, y_notch, path=None, fall=.040, stand=.006, n=61, m=9, thick=.0035):
    """rolled jacket collar: follows the neckline seam round the back, turns over and lies on the shoulders, ends in the notch above the lapel"""
    Q = path if path is not None else P[seam]; Q = Q[Q[:, 1] > y_notch - .01]; a = np.arctan2(Q[:, 0], -(Q[:, 2] - axis[2])); o = np.argsort(a); Q = Q[o]; Q = Q[np.r_[True, np.linalg.norm(np.diff(Q, axis=0), axis=1) > .002]]
    for _ in range(3): Q[1:-1] = (Q[:-2] + 2 * Q[1:-1] + Q[2:]) / 4
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; t = np.linspace(0, s[-1], n); C = np.stack([np.interp(t, s, Q[:, i]) for i in range(3)], 1); kd = cKDTree(P); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    x = t / s[-1] * 2 - 1; out = np.stack([C[:, 0], 0 * x, C[:, 2] - axis[2]], 1); out /= np.linalg.norm(out, axis=1, keepdims=True) + 1e-9; front = np.clip((np.abs(x) - .45) / .35, 0, 1)[:, None]; side = np.sign(C[:, :1]) * np.array([[1., 0, 0]]); dr = out * (1 - front) + (side * .95 + np.array([[0, .25, 0]])) * front; dr /= np.linalg.norm(dr, axis=1, keepdims=True)
    w = fall * (1 - .10 * front[:, 0]) ; prof = np.linspace(0, 1, m); rows = []
    for k, p in enumerate(prof):
        d = w * max(p - .18, 0) / .82; q = C + dr * d[:, None]; q = q - np.array([[0, 1., 0]]) * (d * .55 * (1 - front[:, 0]))[:, None]; e, j = kd.query(q, k=8); base = (P[j] / (e[..., None] + .004)).sum(1) / (1 / (e[..., None] + .004)).sum(1); lift = stand * np.sin(np.pi * min(p / .36, 1)) + .0042 + .0035 * np.sin(np.pi * p); up = np.array([[0, 1., 0]]) * (1 - .75 * front) + np.array([[0, .15, 1.]]) * front * .9 + out * .25 * p; up /= np.linalg.norm(up, axis=1, keepdims=True); rows.append(base * min(p / .3, 1) + C * (1 - min(p / .3, 1)) + up * lift)
    G = np.array(rows).transpose(1, 0, 2); 
    for k in range(m):
        for _ in range(2 + 2 * k): G[1:-1, k] = (G[:-2, k] + 2 * G[1:-1, k] + G[2:, k]) / 4      # the outer edge is one clean curve
    N = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9
    if (N[n // 2, m // 2] * [0, 1, -.5]).sum() < 0: N = -N
    I = np.arange(n * m).reshape(n, m); F = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4); V = G.reshape(-1, 3); L = (G - N * thick).reshape(-1, 3)
    if (np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]) * N.reshape(-1, 3)[F[:, 0]]).sum(1).mean() < 0: F = F[:, ::-1]
    ed = np.r_[I[0], I[1:, -1], I[-1, -2::-1], I[-2:0:-1, 0]]; k = len(ed); E = np.array([[ed[i], ed[(i + 1) % k], n * m + ed[(i + 1) % k], n * m + ed[i]] for i in range(k)]); return np.concatenate([V, L]), np.concatenate([F, F[:, ::-1] + n * m, E])
