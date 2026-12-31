"""Changes to a ready garment before it is simulated: longer coat or skirt, tie, badges, epaulettes (sewn on, they ride on the cloth)."""
import numpy as np
from scipy.spatial import cKDTree
def smooth01(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def lengthen(g, ch, parts, y0, hem, widen, c):
    """everything of these pieces below y0 is stretched down so that its hem lands at `hem`"""
    m = np.isin(ch, parts) & (g['P'][:, 1] < y0); y = g['P'][m, 1]; k = (y0 - hem) / (y0 - y.min()); t = (y0 - y) / (y0 - y.min()); P = g['P'][m]; f = 1 + widen * t; P[:, 1] = y0 - (y0 - y) * k; P[:, 0] = c[0] + (P[:, 0] - c[0]) * f; P[:, 2] = c[2] + (P[:, 2] - c[2]) * f; old = g['P']; g['P'] = g['P'].copy(); g['P'][m] = P
    for k in np.unique(ch):                                            # buttons move but keep their shape
        i = np.where(ch == k)[0]
        if len(i) < 60 and k not in parts: j = cKDTree(old[np.where(m)[0]]).query(old[i].mean(0))[1]; d = (g['P'] - old)[np.where(m)[0][j]]; g['P'][i] = old[i] + d
SW = {}
def swatch(k, n=40): return (.004 + .012 * (k % n), .004 + .012 * (k // n))
def sew(g, items, ref):
    """items: (V, F quads, colour); ref: indices of garment vertices to ride on. Colours go to small swatches in a texture corner"""
    kd = cKDTree(g['P'][ref]); g['sw'] = g.get('sw', []); g['patch_v'] = g.get('patch_v', []); n0 = len(g['P'])
    for V, F, col in items:
        n = len(g['P']); u = len(g['uv']); _, j = kd.query(V, k=4); W = g['W'][ref[j]].mean(1); g['P'] = np.concatenate([g['P'], V]); g['W'] = np.concatenate([g['W'], W]); g['sw'].append(col); s = swatch(len(g['sw']) - 1); g['uv'] = np.concatenate([g['uv'], [s]])
        k = np.where(F[:, 3] >= 0, 4, 3); fv = np.concatenate([f[:a] for f, a in zip(F, k)]); g['sizes'] = np.concatenate([g['sizes'], k]).astype(int); g['fv'] = np.concatenate([g['fv'], fv + n]).astype(int); g['fuv'] = np.concatenate([g['fuv'], np.full(len(fv), u)]).astype(int); g['patch_v'] += list(range(n, n + len(V)))
def front(g, ref, x, y, r=.02, off=.004):
    """point on the outside of the garment front at (x, y)"""
    P = g['P'][ref]; P = P[P[:, 2] > np.median(P[:, 2]) - .02]; d = np.hypot(P[:, 0] - x, P[:, 1] - y); m = d < np.sort(d)[min(12, len(d) - 1)]; q = P[m]; z = (q[:, 2] * np.exp(-(d[m] / r) ** 2)).sum() / np.exp(-(d[m] / r) ** 2).sum(); return np.array([x, y, z + off])
def slab(fr, x, y, w, h, off=.004, bulge=.002, n=5):
    """a small rounded plate lying on the garment front"""
    u = np.linspace(-1, 1, n); G = np.array([[fr(x + a * w / 2, y + b * h / 2, off + bulge * (1 - a * a) * (1 - b * b)) for a in u] for b in u[::-1]]); I = np.arange(n * n).reshape(n, n); F = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4); ed = np.r_[I[0], I[1:, -1], I[-1, -2::-1], I[-2:0:-1, 0]]; V = G.reshape(-1, 3); B = V[ed] - [0, 0, off + .002]; k = len(ed); E = np.array([[ed[i], ed[(i + 1) % k], n * n + (i + 1) % k, n * n + i] for i in range(k)]); return np.concatenate([V, B]), np.concatenate([F, E])
def tie(fr, ytop, ybot, col_w=(.032, .078), n=26):
    u = np.linspace(-1, 1, 7); rows = []
    for t in np.linspace(0, 1, n):
        y = ytop + (ybot - ytop) * t; w = np.interp(t, [0, .06, .09, .85, 1], [.040, .034, col_w[0] - .006, col_w[1], .004]) / 2; th = np.interp(t, [0, .05, .09, 1], [.011, .012, .007, .007]); rows.append([fr(a * w, y, th - .004 * a * a) if True else None for a in u])
    G = np.array(rows); zc = G[:, :, 2].mean(1); zc = np.convolve(np.r_[[zc[0]] * 3, zc, [zc[-1]] * 3], np.ones(7) / 7, 'valid'); G[:, :, 2] += (zc - G[:, :, 2].mean(1))[:, None]; I = np.arange(n * 7).reshape(n, 7); F = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4); return G.reshape(-1, 3), F
