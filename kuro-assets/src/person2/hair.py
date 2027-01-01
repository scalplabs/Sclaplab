"""Short hair grown strand clump by strand clump (thin ribbons with a strand texture), so it has a real hairline and parting instead of a cap."""
import numpy as np
from scipy.spatial import cKDTree
from cloth import normals, quads
def smooth01(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
nz = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
MEN = dict(line=[(0, .066), (25, .064), (45, .052), (60, .040), (74, .030), (86, .004), (95, -.018), (105, -.016), (110, .024), (120, .032), (132, .008), (145, -.030), (180, -.052)],
           top=.070, side=.027, nape=.010, part=.034, part_w=.004, lift=.85, fringe=.55, n_top=3000, n_side=4200, width=.0046)
def strand_texture(path, seed=1, n=6, W=800, H=512):
    from PIL import Image
    r = np.random.default_rng(seed); A = np.zeros((H, W)); Lm = np.full((H, W), .75); y = np.arange(H) / H; cw = (W - 32) // n
    for c in range(n):
        for k in range(26):
            x0 = r.uniform(.08, .92); am = r.uniform(.0, .06); x = c * cw + cw * np.clip(x0 + am * np.sin(y * r.uniform(1, 4) + r.uniform(0, 6)) + (.5 - x0) * .45 * y ** 2, .02, .98); end = r.uniform(.62, 1.); w = r.uniform(1.2, 3.2); l = r.uniform(.45, 1.)
            for j in range(H):
                t = y[j] / end
                if t > 1: break
                ww = w * (1 - t ** 3) + .35; i0 = int(x[j]); xs = np.arange(max(i0 - 5, c * cw), min(i0 + 6, (c + 1) * cw)); a = np.clip(ww / 2 + .5 - np.abs(xs - x[j]), 0, 1); m = a > A[j, xs]; A[j, xs[m]] = a[m]; Lm[j, xs[m]] = l
    A[:, W - 28:W - 4] = 1; Lm[:, W - 28:W - 4] = .8                     # solid strip for single hairs
    v = (Lm * 255).astype('u1'); Image.fromarray(np.dstack([v, v, v, (np.clip(A * 1.15, 0, 1) * 255).astype('u1')])).save(path)
class Head:
    def __init__(s, b, W, names, eye):
        hd = W[:, names.index('head')] > .5; F, _ = quads(b['sizes'], b['fv']); F = F[hd[F].all(1) & b['keep'][F].all(1)]; s.eye = np.array([0, eye[1], 0]); N = normals(b['P'], F)
        T = np.concatenate([F[:, :3], F[:, [0, 2, 3]]]); s.T, s.V, s.N = T, b['P'], N; u = np.unique(T); s.c = b['P'][u].mean(0) * [0, 1, 1] + [0, .0, 0]; s.c[1] = eye[1] + .03
        P = b['P']; area = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1); s.area = area
        r = np.random.default_rng(0); I, w = s.pick(r, 60000); s.sp = (P[T[I]] * w[:, :, None]).sum(1); s.sn = nz((N[T[I]] * w[:, :, None]).sum(1)); s.kd = cKDTree(s.sp)
    def pick(s, r, n): I = r.choice(len(s.T), n, p=s.area / s.area.sum()); a, b = r.random((2, n)); f = a + b > 1; a[f], b[f] = 1 - a[f], 1 - b[f]; return I, np.stack([1 - a - b, a, b], 1)
    def margin(s, P, line):
        """height above the hairline (m)"""
        d = P - s.c; az = np.degrees(np.arctan2(np.abs(d[:, 0]), d[:, 2])); l = np.array(line); return P[:, 1] - s.eye[1] - np.interp(az, l[:, 0], l[:, 1]), az
def grow(head, st, seed=3):
    r = np.random.default_rng(seed); I, w = head.pick(r, 160000); P = (head.V[head.T[I]] * w[:, :, None]).sum(1); N = nz((head.N[head.T[I]] * w[:, :, None]).sum(1)); m, az = head.margin(P, st['line']); jit = r.normal(-.001, .003, len(P)); ear = (np.abs(P[:, 0]) > np.percentile(np.abs(P[:, 0]), 99.) )
    tm = smooth01(36, 50, az) * (1 - smooth01(100, 112, az)); jit = jit - tm * r.exponential(.007, len(P))
    ok = (P[:, 1] < head.eye[1] + st.get('maxy', 9.)) & (m + jit > .0015) & (N[:, 1] > -.55) & ~ear; P, N, m, az = P[ok], N[ok], m[ok], az[ok]
    top = smooth01(.072, .094, P[:, 1] - head.eye[1]) * np.ones(len(P)); is_top = r.random(len(P)) < top; a = np.where(is_top)[0][:st['n_top']]; c = np.where(~is_top)[0][:st['n_side']]; k = np.r_[a, c]; P, N, m, az, tp = P[k], N[k], m[k], az[k], top[k]
    n = len(P); seg = st.get('seg', 6); front = smooth01(.0, .07, P[:, 2] - head.c[2]); sgn = np.where(P[:, 0] + r.normal(0, .010, n) > st['part'], 1., -1.) * smooth01(.0, .02, np.abs(P[:, 0] - st['part'])).clip(.35)      # parting on the person's left
    L = (st['side'] * (1 - tp) + st['top'] * tp) * r.uniform(.75, 1.15, n); L = np.where(P[:, 1] < head.eye[1] + .01, np.minimum(L, st['nape'] + .5 * np.maximum(m, 0)), L); L = np.minimum(L, .008 + 1.6 * np.maximum(m, 0) + tp * .1); fr_ = (az < 40); L = np.where(fr_, np.maximum(L, .020 + .9 * np.maximum(m, 0)), L)
    X = np.array([1., 0, 0]); Z = np.array([0, 0, 1.]); Y = np.array([0, 1., 0])
    side = nz(-Y * 1. - Z * .55 * np.where(az < 34, -1.6, 1.5 - .5 * smooth01(60, 90, az))[:, None] * (az < 120)[:, None] + r.normal(0, .10, (n, 3))); tops = nz(X * sgn[:, None] * 1. + Z * (st['fringe'] - .5 * (1 - front))[:, None] + r.normal(0, .13, (n, 3)))
    comb = nz(side * (1 - tp[:, None]) + tops * tp[:, None]); p = P - N * .001; pts = [p]; lay = r.uniform(.15, 1., n) ** .8; hgt = (.0015 + .004 * (1 - tp) + st['lift'] * .030 * tp * (.55 + .75 * front)) * lay; hgt = np.minimum(hgt, .002 + .35 * np.maximum(m, 0) + .5 * L * tp)
    clump = r.normal(0, .16, (n, 3))
    for i in range(1, seg + 1):
        t = i / seg; d, j = head.kd.query(p); nn = head.sn[j]; want = hgt * np.sin(np.pi * min(t * .72 + .10, 1)) ; tan = nz(comb + clump * t - nn * ((comb + clump * t) * nn).sum(1, keepdims=True)); h = ((p - head.sp[j]) * nn).sum(1); q = p + tan * (L / seg)[:, None]
        d, j = head.kd.query(q); nn = head.sn[j]; h = ((q - head.sp[j]) * nn).sum(1); q = q + nn * (np.maximum(want, .0008 + .0012 * (1 - smooth01(.012, .03, m)) * min(t * 3, 1)) - h)[:, None] * .8; q = p + nz(q - p) * (L / seg)[:, None]; pts.append(q); p = q
    G = np.stack(pts, 1)
    if st.get('curl'):                                                  # perm: every clump winds around its own path
        a = np.linspace(0, 1, seg + 1); ph = r.uniform(0, 6.3, n)[:, None] + a * st.get('turns', 9.); T_ = nz(np.gradient(G, axis=1)); _, j = head.kd.query(G.reshape(-1, 3)); n_ = head.sn[j].reshape(n, seg + 1, 3); b_ = nz(np.cross(T_, n_)); am = (st['curl'] * r.uniform(.6, 1.2, n))[:, None] * np.minimum(a * 3, 1); G = G + b_ * (am * np.cos(ph))[..., None] + n_ * (am * (1 + np.sin(ph)))[..., None]
    d, j = head.kd.query(G.reshape(-1, 3)); nn = head.sn[j].reshape(n, seg + 1, 3); tg = np.gradient(G, axis=1); sd = nz(np.cross(tg, nn)); tilt = r.normal(0, .35, n)[:, None, None]; sd = nz(sd + nn * tilt)
    ww = st['width'] * (.55 + .45 * tp) * r.uniform(.7, 1.2, n) * (.22 + .78 * smooth01(.001, st.get('fade', .012), m + r.normal(0, .002, n))); t = np.linspace(0, 1, seg + 1); taper = (1 - .55 * t ** 2)[None, :, None]; A = G - sd * ww[:, None, None] * taper / 2; B = G + sd * ww[:, None, None] * taper / 2
    V = np.stack([A, B], 2).reshape(-1, 3); Nn = nz(nn + sd * 0 + nz(tg) * .15); NV = np.stack([nz(Nn - sd * .45), nz(Nn + sd * .45)], 2).reshape(-1, 3); cs = 128 / 800; c4 = r.integers(0, 6, n) * cs
    U = np.zeros((n, seg + 1, 2, 2)); U[:, :, 0, 0] = c4[:, None] + .004; U[:, :, 1, 0] = c4[:, None] + cs - .004; U[..., 1] = 1 - t[None, :, None] * .98 - .01
    base = np.arange(n)[:, None] * 2 * (seg + 1) + np.arange(seg)[None] * 2; Q = np.stack([base, base + 1, base + 3, base + 2], -1).reshape(-1, 4); shade = np.repeat(r.uniform(.6, 1.1, n), 2 * (seg + 1)); 
    U = U.reshape(-1, 2); ns = st.get('stray', 420)
    if ns:                                                             # single hairs that left the comb, and baby hairs along the front line
        i = r.choice(n, ns, p=(w0 := (.25 + (m < .012) * 2.2 * (az < 100))) / w0.sum()); g_ = G[i].copy(); a = np.linspace(0, 1, seg + 1)[None, :, None]; _, j = head.kd.query(g_.reshape(-1, 3)); nn = head.sn[j].reshape(ns, seg + 1, 3); g_ += nn * (r.uniform(.0005, .0065, (ns, 1, 1)) * a ** 1.4) + r.normal(0, .006, (ns, 1, 3)) * a ** 1.5; b_ = m[i] < .012; g_[b_] = g_[b_][:, :1] + (g_[b_] - g_[b_][:, :1]) * r.uniform(.25, .7, (b_.sum(), 1, 1)); tg = nz(np.gradient(g_, axis=1)); s_ = nz(np.cross(tg, nn)); w_ = r.uniform(.00016, .00034, ns)[:, None, None] * (1 - .6 * a); A = g_ - s_ * w_; B = g_ + s_ * w_; V2 = np.stack([A, B], 2).reshape(-1, 3); U2 = np.zeros((ns, seg + 1, 2, 2)); U2[:, :, 0, 0] = .972; U2[:, :, 1, 0] = .988; U2[..., 1] = 1 - a * .98 - .01; b2 = len(V) + np.arange(ns)[:, None] * 2 * (seg + 1) + np.arange(seg)[None] * 2; V = np.concatenate([V, V2]); NV = np.concatenate([NV, np.repeat(nn, 2, 1).reshape(-1, 3)]); U = np.concatenate([U, U2.reshape(-1, 2)]); Q = np.concatenate([Q, np.stack([b2, b2 + 1, b2 + 3, b2 + 2], -1).reshape(-1, 4)])
    return V, NV, U, Q, shade
def paint_scalp(src, out, head, b, line, color=(24, 19, 17), strength=.93, size=2048, tint=(1, 1, 1), soft=.012, lift=0., extra=None):
    """darkens the skin photo under the hair, with a soft, slightly noisy hairline (raster in uv space)"""
    from PIL import Image
    im = np.asarray(Image.open(src).convert('RGB').resize((size, size), Image.LANCZOS)).astype(float); st = np.r_[0, np.cumsum(b['sizes'])][:-1]; F = b['fv'].reshape(-1, 4) if (b['sizes'] == 4).all() else quads(b['sizes'], b['fv'])[0]; U = b['uv'][b['fuv'].reshape(-1, 4)] * [size, -size] + [0, size]
    m, _ = head.margin(b['P'], line); hset = set(np.unique(head.T).tolist()); sel = [i for i, f in enumerate(F) if all(v in hset for v in f) and (m[f] > -.02).any()]; K = np.full((size, size), -9.)
    ear = np.percentile(np.abs(head.V[np.unique(head.T), 0]), 99)
    for i in sel:
        f = F[i]
        for t in ((0, 1, 2), (0, 2, 3)):
            u = U[i][list(t)]; v = m[f[list(t)]] - 9 * (np.abs(b['P'][f[list(t)], 0]) > ear * .985); x0, y0 = np.floor(u.min(0)).astype(int) - 1; x1, y1 = np.ceil(u.max(0)).astype(int) + 1; x0, y0 = max(x0, 0), max(y0, 0); X, Y = np.meshgrid(np.arange(x0, min(x1, size)), np.arange(y0, min(y1, size)))
            d = (u[1, 0] - u[0, 0]) * (u[2, 1] - u[0, 1]) - (u[2, 0] - u[0, 0]) * (u[1, 1] - u[0, 1])
            if abs(d) < 1e-9 or X.size == 0: continue
            a = ((X - u[0, 0]) * (u[2, 1] - u[0, 1]) - (u[2, 0] - u[0, 0]) * (Y - u[0, 1])) / d; c = ((u[1, 0] - u[0, 0]) * (Y - u[0, 1]) - (X - u[0, 0]) * (u[1, 1] - u[0, 1])) / d; ok = (a > -.05) & (c > -.05) & (a + c < 1.05)
            K[Y[ok], X[ok]] = np.maximum(K[Y[ok], X[ok]], (v[0] * (1 - a - c) + v[1] * a + v[2] * c)[ok])
    r = np.random.default_rng(5); nse = np.asarray(Image.fromarray((r.random((size // 3, size // 3)) * 255).astype('u1')).resize((size, size), Image.BICUBIC)) / 255 - .5
    k = (smooth01(-.003, soft * 1.5, K + lift * .8 + nse * .0012) ** 1.3 * strength)[:, :, None]; im = im * np.array(tint); im = im * .78 + im.mean(2, keepdims=True) * np.array([1.03, 1., .96]) * .22; im = im * (1 - k) + np.array(color) * k * (.8 + .5 * nse[:, :, None])
    Image.fromarray(np.clip(im, 0, 255).astype('u1')).save(out, quality=93)
def grow_bob(head, st, seed=3):
    """hair that falls to the jaw: every ribbon leaves the parting, follows the skull, then hangs under its own weight and turns in at the tip"""
    head = type('H', (), dict(head.__dict__, pick=head.pick, margin=head.margin))(); a_ = np.abs(head.sp[:, 0]); e_ = (head.sp * [0, 1, 1] + a_[:, None] * [1, 0, 0]); ec = np.median(e_[a_ > np.percentile(a_, 99)], 0); k_ = (a_ < np.percentile(a_, 96.5)) & (np.hypot(e_[:, 1] - ec[1], e_[:, 2] - ec[2]) > .040); head.sp, head.sn = head.sp[k_], head.sn[k_]; head.kd = cKDTree(head.sp)      # the ears do not part the hair
    r = np.random.default_rng(seed); I, w = head.pick(r, 200000); P = (head.V[head.T[I]] * w[:, :, None]).sum(1); N = nz((head.N[head.T[I]] * w[:, :, None]).sum(1)); m, az = head.margin(P, st['line']); ear = np.abs(P[:, 0]) > np.percentile(np.abs(P[:, 0]), 99.)
    ok = (m + r.normal(-.001, .0025, len(P)) > .001) & (N[:, 1] > -.55) & ~ear; P, N, m, az = P[ok], N[ok], m[ok], az[ok]; ey = head.eye[1]; part = st['part'] + .004 * np.sin(P[:, 2] * 60)
    dp = np.abs(P[:, 0] - part); n = st['n']; pr = .55 + 1.4 * smooth01(.03, .07, P[:, 1] - ey) + 1.2 * np.exp(-(dp / .012) ** 2) * (P[:, 1] > ey + .05) + 1.2 * np.exp(-((az - 78) / 16) ** 2); i = r.choice(len(P), n, replace=False, p=pr / pr.sum()); P, N, m, az, part = P[i], N[i], m[i], az[i], part[i]
    sg = np.where(P[:, 0] > part, 1., -1.); back = smooth01(70, 130, az); lay = r.random(n); top = smooth01(.03, .085, P[:, 1] - ey); wide = np.percentile(np.abs(head.sp[:, 0]), 97)
    lay = np.clip(lay * .55 + .45 * top, 0, 1)                         # hair from the crown lies over the hair from below
    end = ey - st['len'] + st['rise'] * back + r.normal(0, .005, n) + r.exponential(.006, n); loose = r.normal(0, 1, (n, 3)) * [.05, 0, .07]; ph = r.uniform(0, 6.3, n)
    X = np.array([1., 0, 0]); Y = np.array([0, 1., 0]); Z = np.array([0, 0, 1.]); st_ = .006; p = P - N * .001; pts = [p]; vel = nz(X * sg[:, None] * (1 - back * .5)[:, None] + Y * .25 * (top * (1 - back))[:, None] - Z * (st['sweep'] * (1 - back) + 1.1 * back)[:, None] + loose); alive = np.ones(n, bool)
    for k in range(75):
        d, j = head.kd.query(p); nn = head.sn[j]; h = ((p - head.sp[j]) * nn).sum(1); s_ = (k + 1) * st_
        fall = smooth01(ey + .085, ey + .03, p[:, 1])                    # from the widest place of the head on, only down
        want = nz(vel * (1 - fall)[:, None] + (-Y * (.45 + .9 * fall)[:, None])); on = (d < .035) & (h < .03); tan = np.where(on[:, None], want - nn * np.minimum((want * nn).sum(1), 0)[:, None] * 1., want); tan = nz(tan * .5 + (nz(pts[-1] - pts[-2]) if k else tan) * .5); q = p + tan * st_
        d, j = head.kd.query(q); nn = head.sn[j]; h = ((q - head.sp[j]) * nn).sum(1); off = (st['under'] + st['lift'] * lay) * smooth01(0, .045, np.full(n, s_)) * (1 - .35 * smooth01(ey, ey - .08, q[:, 1])); hit = (d < .05) & (h > -.05) & ((h < off) | (q[:, 1] > ey + .02)); q = q + nn * (np.where(hit, (off - h) * .6, 0))[:, None]
        low = smooth01(ey - .03, ey - st['len'], q[:, 1]); q[:, 0] -= np.sign(q[:, 0]) * low * st['tuck'] * st_ * (1 - .6 * lay); q[:, 2] += back * low * st['tuck'] * st_ * 1.3
        x_ = wide + st['under'] * .6 + st['lift'] * lay * .7; side = (1 - back) * smooth01(ey + .03, ey - .01, q[:, 1]) * (1 - low * .5); q[:, 0] += side * np.sign(sg) * np.maximum(x_ * smooth01(-.02, .03, (head.eye[2] + .012) - q[:, 2]).clip(.9) - np.abs(q[:, 0]), 0) * .25      # the curtain hangs beside the cheek, over the ear
        ff = (1 - back) * smooth01(ey + .055, ey + .02, q[:, 1]) * (q[:, 2] > head.c[2] + .02); lim = np.interp(q[:, 2] - head.c[2], [.02, .07, .12], [wide + .002, wide - .006, wide - .010]); q[:, 0] += ff * np.where(np.abs(q[:, 0]) < lim, sg * lim - q[:, 0], 0) * .22; q[:, 2] -= ff * np.maximum(q[:, 2] - head.c[2] - .072, 0) * .15      # never across the face
        q = np.where(alive[:, None], q, p); alive &= q[:, 1] > end; pts.append(q); p = q
        if not alive.any(): break
    G = np.stack(pts, 1); bad = ((G[:, :, 1] < ey + .018) & (np.abs(G[:, :, 0]) < np.interp(G[:, :, 2] - head.c[2], [.03, .06, .09], [.056, .067, .062])) & (G[:, :, 2] > head.c[2] + .03)).any(1); bad |= (G[:, 0, 1] < ey + .030) & (G[:, 0, 2] > head.c[2] + .0); G = G[~bad]; back, lay, ph, m = back[~bad], lay[~bad], ph[~bad], m[~bad]; n = len(G); seg = st['seg']; L = np.r_['1', np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=2), 1)]; u = np.linspace(0, 1, seg + 1); g = np.stack([np.stack([np.interp(u * L[i, -1], L[i], G[i, :, a]) for a in range(3)], 1) for i in range(n)]); G = g
    a = u[None, :, None]; G = G + np.stack([np.sin(ph[:, None] + u * 5), np.zeros((n, seg + 1)), np.cos(ph[:, None] * 1.7 + u * 4)], 2) * .0022 * a
    c = head.c; out = nz((G - c) * [1, .25, 1]); d, j = head.kd.query(G.reshape(-1, 3)); near = smooth01(.03, .012, d).reshape(n, seg + 1, 1); nn = nz(head.sn[j].reshape(n, seg + 1, 3) * near + out * (1 - near)); tg = nz(np.gradient(G, axis=1)); nn = nz(nn - tg * (nn * tg).sum(2, keepdims=True)); sd = nz(np.cross(tg, nn)); sd = nz(sd + nn * r.normal(0, .30, n)[:, None, None])
    ww = st['width'] * r.uniform(.6, 1.2, n) * (.30 + .70 * smooth01(.001, .016, m)); tp = (.55 + .45 * smooth01(0, .25, u)) * (1 - .5 * u ** 4); A = G - sd * (ww[:, None] * tp / 2)[:, :, None]; B = G + sd * (ww[:, None] * tp / 2)[:, :, None]
    def ribbons(A, B, nn, sd, uu, b0):
        k = len(A); V = np.stack([A, B], 2).reshape(-1, 3); NV = np.stack([nz(nn - sd * .45), nz(nn + sd * .45)], 2).reshape(-1, 3); base = b0 + np.arange(k)[:, None] * 2 * (seg + 1) + np.arange(seg)[None] * 2; U = np.zeros((k, seg + 1, 2, 2)); U[:, :, 0, 0] = uu[0][:, None]; U[:, :, 1, 0] = uu[1][:, None]; U[..., 1] = 1 - u[None, :, None] * .98 - .01
        return V, NV, U.reshape(-1, 2), np.stack([base, base + 1, base + 3, base + 2], -1).reshape(-1, 4)
    cs = 128 / 800; c4 = r.integers(0, 6, n) * cs; R1 = ribbons(A, B, nn, sd, (c4 + .004, c4 + cs - .004), 0)
    ns = st.get('stray', 380); i = r.choice(n, ns, replace=False); g_ = G[i] + nn[i] * (r.uniform(.001, .007, (ns, 1, 1)) * a ** 1.2) + r.normal(0, .005, (ns, 1, 3)) * a ** 1.5; w_ = r.uniform(.00016, .00032, ns)[:, None, None] * (1 - .5 * a); R2 = ribbons(g_ - sd[i] * w_, g_ + sd[i] * w_, nn[i], sd[i], (np.full(ns, .972), np.full(ns, .988)), len(R1[0]))
    V, NV, U, Q = (np.concatenate([x, y]) for x, y in zip(R1, R2)); return V, NV, U, Q, None
BOB = dict(line=[(0, .070), (20, .069), (38, .060), (52, .046), (66, .026), (78, .004), (88, -.014), (105, -.014), (112, .020), (122, .026), (134, -.004), (148, -.040), (180, -.060)], n=5200, seg=13, part=.026, len=.128, rise=.016, lift=.016, under=.006, sweep=.45, tuck=.30, width=.0066)
