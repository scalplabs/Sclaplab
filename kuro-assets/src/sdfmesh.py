"""Signed-distance modelling: smooth-blended primitives -> watertight quad mesh (surface nets).
Primitives are evaluated with numpy on a coarse grid, then only near the surface on a fine grid.
  sdf = Field(); sdf.add(rcone(a, b, r1, r2), k=.02); sdf.sub(ellipsoid(c, radii), k=.005); verts, quads = sdf.mesh(h=.0025)
"""
import numpy as np, math

# ---------------------------------------------------------------- primitives: each returns (fn(P)->d, bbox(min,max))
def _rotm(rot):
    if rot is None: return None
    rx, ry, rz = rot
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]); Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rz @ Ry @ Rx      # blender XYZ euler

def ellipsoid(c, r, rot=None):
    c = np.asarray(c, float); r = np.asarray(r, float); R = _rotm(rot)
    def f(P):
        Q = P - c
        if R is not None: Q = Q @ R        # world -> local (R orthonormal: local = R^T q)
        k0 = np.linalg.norm(Q / r, axis=1); k1 = np.linalg.norm(Q / (r * r), axis=1)
        return k0 * (k0 - 1.0) / np.maximum(k1, 1e-9)
    m = r.max(); return f, (c - m, c + m)

def sphere(c, r): return ellipsoid(c, (r, r, r))

def rcone(a, b, r1, r2):
    """round cone (capsule with two radii) from a (r1) to b (r2)"""
    a = np.asarray(a, float); b = np.asarray(b, float)
    ba = b - a; l2 = ba @ ba; rr = r1 - r2; a2 = l2 - rr * rr; il2 = 1.0 / l2
    def f(P):
        pa = P - a
        y = pa @ ba; z = y - l2
        x = pa * l2 - y[:, None] * ba; x2 = np.einsum('ij,ij->i', x, x)
        y2 = y * y * l2; z2 = z * z * l2
        k = np.sign(rr) * rr * rr * x2
        d = (np.sqrt(x2 * a2 * il2) + y * rr) * il2 - r1
        d = np.where(np.sign(z) * a2 * z2 > k, np.sqrt(x2 + z2) * il2 - r2, d)
        d = np.where(np.sign(y) * a2 * y2 < k, np.sqrt(x2 + y2) * il2 - r1, d)
        return d
    m = max(r1, r2); return f, (np.minimum(a, b) - m, np.maximum(a, b) + m)

def chain(pts, radii):
    """list of round cones through points with per-point radii"""
    return [rcone(pts[i], pts[i + 1], radii[i], radii[i + 1]) for i in range(len(pts) - 1)]

def torus(c, R, r, rot=None):
    c = np.asarray(c, float); Rm = _rotm(rot)
    def f(P):
        Q = P - c
        if Rm is not None: Q = Q @ Rm
        q = np.sqrt(Q[:, 0] ** 2 + Q[:, 1] ** 2) - R
        return np.sqrt(q * q + Q[:, 2] ** 2) - r
    m = R + r; return f, (c - m, c + m)

def plane(n, d):
    """half-space n.p < d is inside"""
    n = np.asarray(n, float); n = n / np.linalg.norm(n)
    return (lambda P: P @ n - d), None

# ---------------------------------------------------------------- smooth booleans
def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)

class Field:
    def __init__(self): self.ops = []
    def add(self, prim, k=.01):
        if isinstance(prim, list):
            for p in prim: self.ops.append(('u', p, k))
        else: self.ops.append(('u', prim, k))
        return self
    def sub(self, prim, k=.004): self.ops.append(('s', prim, k)); return self
    def inter(self, prim, k=.004): self.ops.append(('i', prim, k)); return self
    def bbox(self, pad=.02):
        mn = np.full(3, 1e9); mx = np.full(3, -1e9)
        for (op, (f, bb), k) in self.ops:
            if op == 'u' and bb is not None: mn = np.minimum(mn, bb[0]); mx = np.maximum(mx, bb[1])
        return mn - pad, mx + pad
    def eval(self, P, band=None):
        d = np.full(len(P), 1e3, np.float64)
        for (op, (f, bb), k) in self.ops:
            if bb is not None and op != 'i':
                lo, hi = bb[0] - 3 * k - .01, bb[1] + 3 * k + .01
                sel = np.all((P >= lo) & (P <= hi), axis=1)
                if not sel.any(): continue
                v = f(P[sel]); cur = d[sel]
                if op == 'u': d[sel] = smin(cur, v, k)
                else: d[sel] = smax(cur, -v, k)
            else:
                v = f(P)
                if op == 'u': d = smin(d, v, k)
                elif op == 's': d = smax(d, -v, k)
                else: d = smax(d, v, k)
        return d
    def mesh(self, h=.0025, coarse=.012, bbox=None):
        mn, mx = bbox if bbox else self.bbox()
        # coarse pass
        nc = np.ceil((mx - mn) / coarse).astype(int) + 1
        g = [mn[i] + np.arange(nc[i]) * coarse for i in range(3)]
        C = np.stack(np.meshgrid(*g, indexing='ij'), -1).reshape(-1, 3)
        dc = self.eval(C).reshape(nc)
        # fine grid
        n = np.ceil((mx - mn) / h).astype(int) + 1
        fi = [np.minimum(np.round(np.arange(n[i]) * h / coarse).astype(int), nc[i] - 1) for i in range(3)]
        F = dc[np.ix_(fi[0], fi[1], fi[2])].astype(np.float32)
        near = np.abs(F) < max(coarse * 1.5, .012)
        idx = np.nonzero(near)
        P = np.stack([mn[i] + idx[i] * h for i in range(3)], -1)
        out = np.empty(len(P), np.float32)
        B = 1_500_000
        for s in range(0, len(P), B): out[s:s + B] = self.eval(P[s:s + B])
        F[idx] = out
        return surface_nets(F, mn, h)

# ---------------------------------------------------------------- surface nets (quads)
_CORNERS = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0], [1, 1, 0], [0, 0, 1], [1, 0, 1], [0, 1, 1], [1, 1, 1]])
_EDGES = [(0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3), (4, 6), (5, 7), (0, 4), (1, 5), (2, 6), (3, 7)]

def surface_nets(F, origin, h):
    nx, ny, nz = F.shape
    inside = F < 0
    cnt = np.zeros((nx - 1, ny - 1, nz - 1), np.int8)
    for (a, b, c) in _CORNERS: cnt += inside[a:nx - 1 + a, b:ny - 1 + b, c:nz - 1 + c]
    act = (cnt > 0) & (cnt < 8)
    ci = np.nonzero(act)
    N = len(ci[0])
    vid = np.full(act.shape, -1, np.int64); vid[ci] = np.arange(N)
    vals = np.stack([F[ci[0] + a, ci[1] + b, ci[2] + c] for (a, b, c) in _CORNERS], 1)
    acc = np.zeros((N, 3)); num = np.zeros(N)
    for (e0, e1) in _EDGES:
        v0, v1 = vals[:, e0], vals[:, e1]
        m = (v0 < 0) != (v1 < 0)
        t = np.where(m, v0 / np.where(m, v0 - v1, 1), 0)
        p = _CORNERS[e0][None, :] + t[:, None] * (_CORNERS[e1] - _CORNERS[e0])[None, :]
        acc += p * m[:, None]; num += m
    pos = np.stack(ci, 1) + acc / np.maximum(num, 1)[:, None]
    verts = origin + pos * h
    quads = []
    # x edges: between (i,j,k) and (i+1,j,k); cells (i,j-1,k-1),(i,j,k-1),(i,j,k),(i,j-1,k)
    s0 = inside[:-1, 1:-1, 1:-1]; s1 = inside[1:, 1:-1, 1:-1]; m = s0 != s1
    i, j, k = np.nonzero(m); j += 1; k += 1; flip = s1[m]
    q = np.stack([vid[i, j - 1, k - 1], vid[i, j, k - 1], vid[i, j, k], vid[i, j - 1, k]], 1)
    quads.append(np.where(flip[:, None], q[:, ::-1], q))
    s0 = inside[1:-1, :-1, 1:-1]; s1 = inside[1:-1, 1:, 1:-1]; m = s0 != s1
    i, j, k = np.nonzero(m); i += 1; k += 1; flip = s1[m]
    q = np.stack([vid[i - 1, j, k - 1], vid[i - 1, j, k], vid[i, j, k], vid[i, j, k - 1]], 1)
    quads.append(np.where(flip[:, None], q[:, ::-1], q))
    s0 = inside[1:-1, 1:-1, :-1]; s1 = inside[1:-1, 1:-1, 1:]; m = s0 != s1
    i, j, k = np.nonzero(m); i += 1; j += 1; flip = s1[m]
    q = np.stack([vid[i - 1, j - 1, k], vid[i, j - 1, k], vid[i, j, k], vid[i - 1, j, k]], 1)
    quads.append(np.where(flip[:, None], q[:, ::-1], q))
    Q = np.concatenate(quads)
    Q = Q[np.all(Q >= 0, axis=1)]
    return verts, Q
