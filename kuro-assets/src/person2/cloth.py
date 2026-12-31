"""Small XPBD cloth solver for garments that ride on a moving body: stretch + shear + bend, body contact, and a leash
(largest allowed distance to the skinned position) per vertex, so shirts and lapels stay sewn on while sleeves, skirt and trousers fold."""
import numpy as np, numba as nb
from scipy.spatial import cKDTree
def topo(F):
    """F (m,4) quads or tris padded with -1 -> edges, diagonals, bend pairs (vertices across an edge ring)"""
    e = {}; q = F[:, 3] >= 0; E = []; D = np.concatenate([F[q][:, [0, 2]], F[q][:, [1, 3]]]); own = {}
    for f, k in zip(F, np.where(q, 4, 3)):
        for i in range(k): a, b = f[i], f[(i + 1) % k]; own.setdefault((min(a, b), max(a, b)), []).append((f[(i - 1) % k], f[(i + 2) % k], a))
    E = np.array(list(own.keys())); B = []
    for (a, b), l in own.items():                                         # bend: neighbour of a in face 1  <-> neighbour of a in face 2
        if len(l) != 2: continue
        (p1, n1, s1), (p2, n2, s2) = l; f1a, f1b = (p1, n1) if s1 == a else (n1, p1); f2a, f2b = (p2, n2) if s2 == a else (n2, p2); B += [(f1a, f2a), (f1b, f2b)]
    B = np.array(B); B = np.unique(np.sort(B, 1), axis=0); B = B[B[:, 0] != B[:, 1]]; return E, D, B
def color(C, n):
    """greedy colouring so that each batch touches every vertex once"""
    used = [set() for _ in range(n)]; col = np.zeros(len(C), int)
    for i, (a, b) in enumerate(C):
        k = 0
        while k in used[a] or k in used[b]: k += 1
        col[i] = k; used[a].add(k); used[b].add(k)
    o = np.argsort(col, kind='stable'); return o, np.r_[0, np.cumsum(np.bincount(col))]
@nb.njit(parallel=True, fastmath=True, cache=True)
def solve(p, C, st, L, kt, kc, w):
    """distance constraints; kt / kc = fraction corrected per pass when stretched / compressed"""
    for c in range(len(st) - 1):
        for i in nb.prange(st[c], st[c + 1]):
            a = C[i, 0]; b = C[i, 1]; dx = p[b, 0] - p[a, 0]; dy = p[b, 1] - p[a, 1]; dz = p[b, 2] - p[a, 2]; d = (dx * dx + dy * dy + dz * dz) ** .5 + 1e-12; e = d - L[i]; s = w[a] + w[b]
            if s <= 0: continue
            f = e * (kt[i] if e > 0 else kc[i]) / d / s; fa = f * w[a]; fb = f * w[b]
            p[a, 0] += dx * fa; p[a, 1] += dy * fa; p[a, 2] += dz * fa; p[b, 0] -= dx * fb; p[b, 1] -= dy * fb; p[b, 2] -= dz * fb
@nb.njit(parallel=True, fastmath=True, cache=True)
def contact(p, x0, B, N, cand, gap, tgt, leash, fr, vb):
    for i in nb.prange(len(p)):
        dx = p[i, 0] - tgt[i, 0]; dy = p[i, 1] - tgt[i, 1]; dz = p[i, 2] - tgt[i, 2]; d = (dx * dx + dy * dy + dz * dz) ** .5
        if d > leash[i]: k = leash[i] / (d + 1e-12); p[i, 0] = tgt[i, 0] + dx * k; p[i, 1] = tgt[i, 1] + dy * k; p[i, 2] = tgt[i, 2] + dz * k
        if p[i, 1] < tgt[i, 1] - .2 * leash[i] - .002: p[i, 1] = tgt[i, 1] - .2 * leash[i] - .002      # seams carry the weight: cloth does not creep down
        if gap[i] < 0: continue
        for grp in range(cand.shape[1]):
            best = 1e9; j = -1
            for q in range(cand.shape[2]):
                c = cand[i, grp, q]
                if c < 0: break
                e = (p[i, 0] - B[c, 0]) ** 2 + (p[i, 1] - B[c, 1]) ** 2 + (p[i, 2] - B[c, 2]) ** 2
                if e < best: best = e; j = c
            if j < 0: continue
            h = (p[i, 0] - B[j, 0]) * N[j, 0] + (p[i, 1] - B[j, 1]) * N[j, 1] + (p[i, 2] - B[j, 2]) * N[j, 2]
            if h < gap[i] and h > -.12:
                for a in range(3): p[i, a] += (gap[i] - h) * N[j, a]
                m = [0., 0., 0.]; s = 0.
                for a in range(3): m[a] = p[i, a] - x0[i, a] - vb[j, a]; s += m[a] * N[j, a]
                for a in range(3): p[i, a] -= fr * (m[a] - s * N[j, a])
@nb.njit(parallel=True, fastmath=True, cache=True)
def layer(p, J, cand, N, gap):
    """outer cloth (jacket) stays outside inner cloth (trousers)"""
    for q in nb.prange(len(J)):
        i = J[q]; best = 1e9; j = -1
        for c in cand[q]:
            e = (p[i, 0] - p[c, 0]) ** 2 + (p[i, 1] - p[c, 1]) ** 2 + (p[i, 2] - p[c, 2]) ** 2
            if e < best: best = e; j = c
        h = (p[i, 0] - p[j, 0]) * N[j, 0] + (p[i, 1] - p[j, 1]) * N[j, 1] + (p[i, 2] - p[j, 2]) * N[j, 2]
        if h < gap and h > -.08 and best < .0064:
            for a in range(3): p[i, a] += (gap - h) * N[j, a]
@nb.njit(parallel=True, fastmath=True, cache=True)
def legs(p, J, side, c, R, fw, gap):
    """a hanging coat stays outside both legs: each leg is a chain of round slices (centres c[leg, k], radii R[leg, k]); front and back panels slide off to their own side"""
    K = c.shape[1]
    for q in nb.prange(len(J)):
        i = J[q]
        for rep in range(2):
            for l in range(2):
                bd = 1e-9; bx = 0.; by = 0.; bz = 0.
                for k in range(K - 1):
                    ax, ay, az = c[l, k, 0], c[l, k, 1], c[l, k, 2]; ux, uy, uz = c[l, k + 1, 0] - ax, c[l, k + 1, 1] - ay, c[l, k + 1, 2] - az
                    t = ((p[i, 0] - ax) * ux + (p[i, 1] - ay) * uy + (p[i, 2] - az) * uz) / (ux * ux + uy * uy + uz * uz + 1e-12); t = min(max(t, 0.), 1.)
                    dx, dy, dz = p[i, 0] - ax - t * ux, p[i, 1] - ay - t * uy, p[i, 2] - az - t * uz; d = (dx * dx + dy * dy + dz * dz) ** .5 + 1e-9; h = R[l, k] * (1 - t) + R[l, k + 1] * t + gap - d
                    if h > bd:
                        s = side[q] * .55; nx, ny, nz = dx / d + s * fw[0], dy / d + s * fw[1], dz / d + s * fw[2]; m = (nx * nx + ny * ny + nz * nz) ** .5 + 1e-9; bd = h; bx, by, bz = nx / m * h, ny / m * h, nz / m * h
                p[i, 0] += bx; p[i, 1] += by; p[i, 2] += bz
def ring(cp, b):
    c = np.stack([[b[i].mean(0) for i in leg] for leg in cp['rings']]); f = np.cross(c[0, 0] - c[1, 0], [0., 1., 0.]); return c, f / (np.linalg.norm(f) + 1e-9)
@nb.njit(fastmath=True, cache=True)
def normals(P, F):
    N = np.zeros_like(P)
    for f in range(len(F)):
        for t in range(2):
            if t == 1 and F[f, 3] < 0: break
            a, b, c = F[f, 0], F[f, 1 + t], F[f, 2 + t]; ux = P[b, 0] - P[a, 0]; uy = P[b, 1] - P[a, 1]; uz = P[b, 2] - P[a, 2]; vx = P[c, 0] - P[a, 0]; vy = P[c, 1] - P[a, 1]; vz = P[c, 2] - P[a, 2]
            n = (uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx)
            for v in (a, b, c):
                for k in range(3): N[v, k] += n[k]
    for i in range(len(N)):
        l = (N[i, 0] ** 2 + N[i, 1] ** 2 + N[i, 2] ** 2) ** .5 + 1e-12
        for k in range(3): N[i, k] /= l
    return N
class Cloth:
    def __init__(s, rest, F, leash, gap, tension=.95, compress=.35, shear=.35, bend=.05, bend_c=None, grow=None, fr=.25, damp=.03, follow=0.):
        s.F = F; n = len(rest); E, D, B = topo(F); s.n = n; s.leash = leash; s.gap = gap; s.w = np.where(leash > 1e-5, 1., 0.); s.fr = fr; s.damp = damp; s.follow = np.broadcast_to(np.asarray(follow, float), (n,)).copy(); s.sets = []
        for C, kt, kc in ((E, tension, compress), (D, shear, shear * .3), (B, bend if bend_c is None else bend_c, bend)):
            o, st = color(C, n); C = C[o]; L = np.linalg.norm(rest[C[:, 0]] - rest[C[:, 1]], axis=1)
            if grow is not None: L = L * (1 + (grow[C[:, 0]] + grow[C[:, 1]]) / 2)
            s.sets.append((C.astype(np.int64), st.astype(np.int64), L, np.full(len(C), float(kt)), np.full(len(C), float(kc))))
        s.x = None; s.over = None; s.ride = None; s.caps = None
    def run(s, frames, dt, sub=8, it=4, keep=None, g=9.81):
        """frames: iterable of (target positions, body points, body normals); returns the state after each frame"""
        out = []; pt = pb = None
        for T, B, N in frames:
            if s.x is None: s.x = T.copy(); s.v = np.zeros_like(T)
            if pt is None: pt, pb = T, B
            h = dt / sub; vb = (B - pb) / sub
            for k in range(1, sub + 1):
                a = k / sub; t = pt + (T - pt) * a; b = pb + (B - pb) * a; s.v[:, 1] -= g * h; s.v *= 1 - s.damp; x0 = s.x; p = x0 + s.v * h; p[s.w == 0] = t[s.w == 0]
                p += (t - p) * s.follow[:, None]
                for _ in range(it):
                    for c in s.sets: solve(p, *c, s.w)
                    contact(p, x0, b, N, s.cand, s.gap, t, s.leash, s.fr / it, vb)
                if s.caps is not None: c_, f_ = ring(s.caps, b); legs(p, s.caps['J'], s.caps['side'], c_, s.caps['R'], f_, .018)
                elif s.over is not None: layer(p, s.over[0], s.over[1], normals(p, s.F), s.over[2])
                s.v = np.clip((p - x0) / h, -8, 8); s.x = p
            if s.ride is not None: i, nb_ = s.ride; s.x[i] = T[i] + (s.x[nb_] - T[nb_]).mean(1)       # sewn-on pockets follow the cloth below
            pt, pb = T, B; out.append(s.x.copy())
        return out
    def candidates(s, P, B, groups, k=14):
        """groups: list of (cloth mask, body mask): each cloth vertex only collides with its own body parts (nearest in the sewn pose)"""
        c = np.full((s.n, len(groups), k), -1, np.int64)
        for g, (cm, bm) in enumerate(groups):
            I = np.where(bm)[0]; _, j = cKDTree(B[I]).query(P[cm], k=k); c[np.where(cm)[0], g] = I[j]
        s.cand = c
def quads(sizes, fv, extra=None):
    st = np.r_[0, np.cumsum(sizes)][:-1]; F = np.full((len(sizes), 4), -1, np.int64); U = F.copy()
    for k in range(4): m = np.asarray(sizes) > k; F[m, k] = fv[st[m] + k]; U[m, k] = extra[st[m] + k] if extra is not None else 0
    return F, U
def subdivide(F, n, UV=None, smooth=True):
    """Catmull-Clark as a sparse matrix S (new points = S @ old points), new quads, new corner uvs"""
    from scipy.sparse import coo_matrix, vstack, diags
    k = np.where(F[:, 3] >= 0, 4, 3); m = len(F); r = []; c = []; v = []
    corn = [(np.where(k > i)[0], i) for i in range(4)]
    fr = np.concatenate([f for f, i in corn]); fc = np.concatenate([F[f, i] for f, i in corn]); FP = coo_matrix((1 / k[fr], (fr, fc)), (m, n)).tocsr()
    nx = lambda f, i: F[f, (i + 1) % k[f]]; a = fc; b = np.concatenate([nx(f, i) for f, i in corn]); lo, hi = np.minimum(a, b), np.maximum(a, b); key = lo * n + hi; uq, inv = np.unique(key, return_inverse=True); ne = len(uq); E = np.stack([uq // n, uq % n], 1)
    cnt = np.bincount(inv, minlength=ne); EM = coo_matrix((np.full(2 * ne, .5), (np.r_[:ne, :ne], np.r_[E[:, 0], E[:, 1]])), (ne, n)).tocsr(); EF = coo_matrix((1 / cnt[inv], (inv, fr)), (ne, m)).tocsr(); inn = cnt == 2
    EP = diags(np.where(inn, .5, 1.)) @ EM + diags(np.where(inn, .5, 0.)) @ (EF @ FP) if smooth else EM
    I = coo_matrix((np.ones(n), (range(n), range(n))), (n, n)).tocsr()
    if smooth:
        val = np.bincount(E.ravel(), minlength=n).astype(float); bd = np.zeros(n, bool); bd[E[~inn].ravel()] = True; VE = coo_matrix((np.ones(2 * ne), (np.r_[E[:, 0], E[:, 1]], np.r_[:ne, :ne])), (n, ne)).tocsr(); nf = np.maximum(np.bincount(fc, minlength=n), 1); VF = coo_matrix((1 / nf[fc], (fc, fr)), (n, m)).tocsr(); q = np.maximum(val, 1)
        A = diags(1 / q) @ (VF @ FP) + diags(2 / q) @ (diags(1 / q) @ VE @ EM) + diags((q - 3) / q) @ I
        be = coo_matrix((np.where(~inn, 1., 0.), (range(ne), range(ne))), (ne, ne)).tocsr(); bc = np.maximum(np.asarray((VE @ be).sum(1)).ravel(), 1); Bd = .5 * I + diags(.5 / bc) @ (VE @ be @ EM)
        VP = diags(np.where(bd, 0., 1.)) @ A + diags(np.where(bd, 1., 0.)) @ Bd
    else: VP = I
    S = vstack([VP, EP, FP]).tocsr(); eid = np.full((m, 4), -1); p = 0
    for f, i in corn: eid[f, i] = inv[p:p + len(f)]; p += len(f)
    NF = []; NU = []
    for f, i in corn:
        pv = (i - 1) % k[f]; NF.append(np.stack([F[f, i], n + eid[f, i], n + ne + f, n + eid[f, pv]], 1))
        if UV is not None: u = UV[f, i]; u1 = UV[f, (i + 1) % k[f]]; u0 = UV[f, pv]; um = np.stack([UV[f, j % k[f]] for j in range(4)], 0) if False else np.array([UV[g, :k[g]].mean(0) for g in f]); NU.append(np.stack([u, (u + u1) / 2, um, (u + u0) / 2], 1))
    o = np.argsort(np.concatenate([f * 4 + i for f, i in corn])); return S, np.concatenate(NF)[o], np.concatenate(NU)[o] if UV is not None else None
