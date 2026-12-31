"""Fine detail that the small skin photos do not have: pores, fine lines, lip creases, knuckles, nails, stubble, blotches, freckles
(baked to colour / normal / roughness maps) and eyes built from parts (white, sunken iris, clear cornea, wet lid line).
Everything is placed on one neutral head, whose texture layout all people share."""
import numpy as np, numba as nb, mhbody as M, os
from PIL import Image, ImageFilter
from cloth import quads, normals
from scipy.ndimage import gaussian_filter as G_
HEAD = (.628, .165, .372, .70)                                           # u0, v0, width, height of the head piece in the texture layout
def smooth01(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
@nb.njit(cache=True)
def _raster(U, T, A, out, hit):
    H, W = hit.shape; k = A.shape[1]
    for i in range(len(T)):
        a, b, c = T[i]; x0, y0, x1, y1, x2, y2 = U[i, 0, 0], U[i, 0, 1], U[i, 1, 0], U[i, 1, 1], U[i, 2, 0], U[i, 2, 1]; d = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(d) < 1e-12: continue
        for y in range(max(int(min(y0, y1, y2)) - 2, 0), min(int(max(y0, y1, y2)) + 3, H)):
            for x in range(max(int(min(x0, x1, x2)) - 2, 0), min(int(max(x0, x1, x2)) + 3, W)):
                u = ((x - x0) * (y2 - y0) - (x2 - x0) * (y - y0)) / d; v = ((x1 - x0) * (y - y0) - (x - x0) * (y1 - y0)) / d; m = min(u, v, 1 - u - v)
                if m > -.0005 or (m > -.6 and hit[y, x] < 1 and m > hit[y, x] - 9):
                    for j in range(k): out[y, x, j] = A[a, j] * (1 - u - v) + A[b, j] * u + A[c, j] * v
                    hit[y, x] = 1 if m > -.0005 else 9 + m
                    if hit[y, x] > 1: hit[y, x] = .5
@nb.njit(cache=True)
def _h(i, j, k, s):
    n = (i * 73856093) ^ (j * 19349663) ^ (k * 83492791) ^ (s * 2654435761); n = (n ^ (n >> 13)) * 1274126177 & 0x7fffffffffff; return ((n ^ (n >> 16)) & 0xffffff) / 16777216.
@nb.njit(cache=True, parallel=True)
def worley(P, ok, cell, seed):
    """nearest and second nearest random point (in cells), and a random number of the nearest one"""
    H, W = ok.shape; F1 = np.full((H, W), 9., np.float32); F2 = np.full((H, W), 9., np.float32); R = np.zeros((H, W), np.float32)
    for y in nb.prange(H):
        for x in range(W):
            if not ok[y, x]: continue
            p0, p1, p2 = P[y, x, 0] / cell, P[y, x, 1] / cell, P[y, x, 2] / cell; i0, i1, i2 = int(np.floor(p0)), int(np.floor(p1)), int(np.floor(p2)); a = 9.; b = 9.; r = 0.
            for i in range(i0 - 1, i0 + 2):
                for j in range(i1 - 1, i1 + 2):
                    for k in range(i2 - 1, i2 + 2):
                        d = (i + _h(i, j, k, seed) - p0) ** 2 + (j + _h(i, j, k, seed + 1) - p1) ** 2 + (k + _h(i, j, k, seed + 2) - p2) ** 2
                        if d < a: b = a; a = d; r = _h(i, j, k, seed + 3)
                        elif d < b: b = d
            F1[y, x] = np.sqrt(a); F2[y, x] = np.sqrt(b); R[y, x] = r
    return F1, F2, R
@nb.njit(cache=True, parallel=True)
def noise(P, ok, cell, seed):
    H, W = ok.shape; O = np.zeros((H, W), np.float32)
    for y in nb.prange(H):
        for x in range(W):
            if not ok[y, x]: continue
            p0, p1, p2 = P[y, x, 0] / cell, P[y, x, 1] / cell, P[y, x, 2] / cell; i, j, k = int(np.floor(p0)), int(np.floor(p1)), int(np.floor(p2)); f, g, h = p0 - i, p1 - j, p2 - k; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g); h = h * h * (3 - 2 * h); s = 0.
            for a in range(2):
                for b in range(2):
                    for c in range(2): s += _h(i + a, j + b, k + c, seed) * (f if a else 1 - f) * (g if b else 1 - g) * (h if c else 1 - h)
            O[y, x] = s * 2 - 1
    return O
_mp = {}
def maps(rect, S):
    """for every texel of a texture rectangle: neutral position (relative to the eyes, metres), normal, millimetres per texel"""
    if (rect, S) in _mp: return _mp[rect, S]
    c = f'/tmp/p2_maps_{rect[0]}_{S}.npz'
    if os.path.exists(c): d = np.load(c); _mp[rect, S] = tuple(d[k] for k in ('P', 'N', 'ok', 'mm')); return _mp[rect, S]
    V = M.morph(M.macro(race=(('asian', .75), ('caucasian', .25)))); b = M.base_mesh(V); J = M.joints(V); e = J['eye.L____head'] / 10; P = V / 10 - [0, e[1], e[2]]; F, U = quads(b['sizes'], b['fv'], b['fuv']); ok = (b['regions'] != 255)[F].all(1); F, U = F[ok], U[ok]; N = normals(P, F)
    H = int(S * rect[3] / rect[2] / 64 + .5) * 64 if rect[3] < rect[2] else S; Wd = S if rect[3] <= rect[2] else int(S * rect[2] / rect[3] / 64 + .5) * 64; uv = b['uv'][U]; X = np.stack([(uv[..., 0] - rect[0]) / rect[2] * Wd, (1 - uv[..., 1] - rect[1]) / rect[3] * H], -1)
    inn = (X[..., 0] > -40).all(1) & (X[..., 0] < Wd + 40).all(1) & (X[..., 1] > -40).all(1) & (X[..., 1] < H + 40).all(1); X, F = X[inn], F[inn]
    T = np.concatenate([F[:, :3], F[:, [0, 2, 3]]]).astype(np.int64); UT = np.concatenate([X[:, :3], X[:, [0, 2, 3]]]); out = np.zeros((H, Wd, 6), np.float32); hit = np.zeros((H, Wd), np.float32); _raster(UT, T, np.concatenate([P, N], 1).astype(np.float32), out, hit)
    a3 = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1); a2 = np.abs((UT[:, 1, 0] - UT[:, 0, 0]) * (UT[:, 2, 1] - UT[:, 0, 1]) - (UT[:, 2, 0] - UT[:, 0, 0]) * (UT[:, 1, 1] - UT[:, 0, 1])); mm = np.array(np.median(np.sqrt(a3 / np.maximum(a2, 1e-9))) * 1000)
    r = (out[..., :3], out[..., 3:], hit > 0, mm); np.savez(c, P=r[0], N=r[1], ok=r[2], mm=mm); _mp[rect, S] = r; return r
@nb.njit(cache=True, parallel=True)
def _seg(X, Y, p, w):
    H, W = X.shape; m = np.zeros((H, W), np.float32); L = len(p) - 1; x0, x1, y0, y1 = p[:, 0].min() - 3.5 * w, p[:, 0].max() + 3.5 * w, p[:, 1].min() - 3.5 * w, p[:, 1].max() + 3.5 * w
    for j in nb.prange(H):
        for k in range(W):
            x, y = X[j, k], Y[j, k]
            if x < x0 or x > x1 or y < y0 or y > y1: continue
            for i in range(L):
                dx, dy = p[i + 1, 0] - p[i, 0], p[i + 1, 1] - p[i, 1]; t = min(max(((x - p[i, 0]) * dx + (y - p[i, 1]) * dy) / (dx * dx + dy * dy), 0.), 1.); q = (x - p[i, 0] - dx * t) ** 2 + (y - p[i, 1] - dy * t) ** 2; v = np.exp(-q / (w * w)) * np.sin(np.pi * ((i + t) / L * .86 + .07)) ** .6
                if v > m[j, k]: m[j, k] = v
    return m
def seg(X, Y, pts, w):
    """soft mask around a polyline, thinner towards its ends (millimetres)"""
    return _seg(X, Y, np.array(pts, float), float(w))
def skin(photo, rect, S, out, head, cfg=None):
    """photo: the full-layout skin image (already carries scalp and lips). Writes out_c.jpg, out_n.jpg, out_r.png"""
    q = {**dict(age=.2, beard=.5, pores=1., blush=1., freckles=.12, moles=3, seed=1, lip=(1., 1., 1.), tone=(1., 1., 1.), oil=1., even=.25), **(cfg or {})}; P, N, ok, mm = maps(rect, S); mm = float(mm); H, W = ok.shape; sd = q['seed'] * 101; Pm = P * 1000.; x, y, z = Pm[..., 0], Pm[..., 1], Pm[..., 2]; ax = np.abs(x)
    im = Image.open(photo).convert('RGB'); s = im.size[0]; im = im.crop((int(rect[0] * s), int(rect[1] * s), int((rect[0] + rect[2]) * s), int((rect[1] + rect[3]) * s))).resize((W, H), Image.BICUBIC); C = np.asarray(im).astype(np.float32); hi = C - np.dstack([G_(C[..., i], 6 * S / 4096) for i in range(3)]); C = C + hi * .5; lum0 = C.mean(2)
    n12, n4, n1 = noise(Pm, ok, 14., sd + 1), noise(Pm, ok, 5., sd + 2), noise(Pm, ok, 1.6, sd + 3); f1, f2, rr = worley(Pm, ok, 1.05, sd + 5); g1, g2, _ = worley(Pm + (n1 * .25)[..., None], ok, .72 if head else .95, sd + 9)
    h = -.016 * np.exp(-((g2 - g1) / .16) ** 2) + n1 * .006                    # the net of tiny lines every skin has; millimetres
    if head:
        fr = smooth01(-20, 6, z); nose = np.exp(-(ax / 15) ** 2 - ((y + 32) / 20) ** 2) * fr; cheek = np.exp(-((ax - 33) / 17) ** 2 - ((y + 33) / 17) ** 2) * fr; brow = np.exp(-(ax / 42) ** 2 - ((y - 36) / 20) ** 2) * fr; chin = np.exp(-(ax / 18) ** 2 - ((y + 92) / 12) ** 2) * fr
        rg = C[..., 0] - C[..., 1]; box = smooth01(-54, -58, y) * smooth01(-90, -85, y) * smooth01(29, 24, ax) * smooth01(6, 14, z); lipm = G_(np.clip((rg - np.percentile(rg[(box > .5) & ok], 45)) / 14, 0, 1) * box, 3.); lid = np.exp(-((ax - 30) / 19) ** 2 - ((y - 2) / 12) ** 2) * fr
        pm = np.clip(.95 * nose + .85 * cheek + .55 * brow + .6 * chin + .16, 0, 1) * (1 - lipm) * (1 - .85 * lid); pr = .20 + .14 * rr; pore = np.exp(-(f1 / pr) ** 2) * (rr > .22) * pm * q['pores']; h = h * (1 - lipm * .7) - pore * (.045 + .05 * rr)
        w_ = x + 1.2 * n4 + .35 * n1; cre = np.abs(((w_ / 1.5) % 1) - .5) * 2; h -= lipm * (.055 * smooth01(.62, 1., cre) + .02 * smooth01(.5, 1, np.abs(((w_ / .62) % 1) - .5) * 2)) * (.6 + .4 * n4); h += lipm * .02
        X, Y = x + n12 * 2.2 + n4 * .5, y + n12 * 1.6 + n4 * .6; ag = q['age']; wr = np.zeros((H, W), np.float32)
        for k, y0 in enumerate((30, 38.5, 47, 55)): wr += seg(X, Y, [(-34 + 3 * k, y0 - 3), (-16, y0 + 1.5), (0, y0 - .5), (17, y0 + 1.5), (35 - 3 * k, y0 - 3)], 1.0) * fr * (.25 + ag)
        for sg in (-1, 1):
            Xs = X * sg
            for a_, l_ in ((14, 14), (0, 17), (-14, 15), (-28, 12)): t = np.radians(a_); wr += seg(Xs, Y, [(47, 1 + a_ * .16), (47 + l_ * .5, 1 + a_ * .16 + l_ * .5 * np.sin(t)), (47 + l_, 1 + a_ * .16 + l_ * 1.05 * np.sin(t))], .75) * (ag ** 1.2) * 1.1 * (z > -28)
            for d_, a_ in ((9., .5), (12.5, .8), (16.5, 1.)): wr += seg(Xs, Y, [(16.5, -d_ * .75), (24, -d_ - 1.5), (34, -d_ - .5), (43, -d_ * .55)], .8) * (.16 + ag * a_) * .7
            wr += seg(Xs, Y, [(17, -38), (23, -47), (28, -58), (30, -70)], 1.5) * (.12 + ag) * 1.1; wr += seg(Xs, Y, [(5.5, 13), (6.2, 20), (5, 27)], .9) * ag * .8
        nk = smooth01(-112, -124, y)
        for y0 in (-132, -146): wr += np.exp(-((Y - y0 - .0016 * x * x * .4) / 1.2) ** 2) * nk * fr * (.2 + ag)
        h -= wr * .17 * (1 - lipm)
        ear = smooth01(66, 72, ax) * smooth01(-30, -40, z) * smooth01(-60, -45, y); jaw = (smooth01(-38, -72, y + .35 * np.maximum(ax - 30, 0) + 5 * n12) * smooth01(-118, -100, y) * smooth01(-55, -25, z) + np.exp(-(ax / 24) ** 2 - ((y + 54) / 6) ** 2) * fr).clip(0, 1) * (1 - lipm) * smooth01(-42, -56, y)
        ck_ = (cheek > .75) & (z > 0) & ok; tg_ = np.median(C[ck_], 0); mz = np.exp(-((ax / 27) ** 2 + ((y + 72) / 27) ** 2) ** 1.5) * fr * (1 - G_(lipm, 3)) * q['even']; lo_ = np.dstack([G_(np.where(lipm > .3, tg_[i], C[..., i]), 45 * S / 4096) for i in range(3)]); C = C + (tg_ - lo_) * mz[..., None]
        if q.get('lids'):                                                 # no eye make-up on a child: the skin around the eyes gets the tone of the cheek
            lz = np.clip(np.exp(-((ax - 31) / 21) ** 4 - ((y - 1) / 15) ** 4), 0, 1) * fr * q['lids']; lo2 = np.dstack([G_(C[..., i], 14 * S / 4096) for i in range(3)]); C = C + (np.array([1., .985, .97], np.float32) * tg_ * .97 - lo2) * lz[..., None]
        em = smooth01(60, 68, ax) * smooth01(-36, -46, z); C = C * (1 - .5 * em[..., None]) + np.array([206., 160, 136], np.float32) * (.5 * em * np.clip(lum0 / 150, .55, 1.15))[..., None]
        red = (cheek * .8 + nose * .42 + chin * .4 + ear * .45) * q['blush'] + lid * .18 + mz * .42; b1, b2, br = worley(Pm * [1, .8, 1], ok, .92, sd + 21); stub = np.exp(-(b1 / (.16 + .07 * br)) ** 2) * jaw * q['beard'] * (br > .1)
        C *= (1 - np.array([.05, .16, .15], np.float32) * red[..., None] * (.8 + .4 * n4[..., None])); C *= (1 - np.array([.115, .085, .05], np.float32) * (jaw * q['beard'] * (.8 + .3 * n4))[..., None]); C = C * (1 - .62 * stub[..., None]) + np.array([38., 34, 34], np.float32) * (.62 * stub)[..., None]
        ue = np.exp(-((ax - 27) / 13) ** 2 - ((y + 13) / 6.5) ** 2) * fr; C *= 1 - np.array([.07, .11, .07], np.float32) * (ue * (.5 + q['age']))[..., None]; C = C * (1 - lipm[..., None]) + C * np.array(q['lip'], np.float32) * (1 + .10 * n1 - .10 * smooth01(.7, 1, cre))[..., None] * lipm[..., None]; C *= (1 - .10 * pore - .07 * np.clip(wr, 0, 1.4))[..., None]
        rough = .50 - .10 * q['oil'] * np.clip(nose + brow * .8 + chin * .4, 0, 1) - .17 * lipm + .10 * pore + .04 * n4 + .05 * jaw * q['beard']; hair_ = smooth01(70, 45, lum0) * smooth01(20, 45, y); rough = rough * (1 - hair_) + .75 * hair_; q['lipm'] = lipm
    else:
        V = M.morph(M.macro(race=(('asian', .75), ('caucasian', .25)))); J = {k: (v / 10 - M.joints(V)['eye.L____head'] / 10 * [0, 1, 1]) * 1000 for k, v in M.joints(V).items()}; h -= .012 * np.exp(-((f2 - f1) / .14) ** 2); red = np.zeros((H, W), np.float32); nail = red.copy(); cr = red.copy(); hands = smooth01(560, 600, ax)
        for d, sg in (('L', 1), ('R', -1)):
            sl = np.where((x * sg > 520) & ok); p = Pm[sl]; nn = N[sl]; best = np.full(len(p), 1e9); acc = np.zeros(len(p)); rd = np.zeros(len(p)); nl = np.zeros(len(p))
            for f in range(1, 6):
                a = [J[f'finger{f}-{k}.{d}____head'] for k in (1, 2, 3)] + [J[f'finger{f}-3.{d}____tail']]
                for k in range(3):
                    A, B = a[k], a[k + 1]; L = np.linalg.norm(B - A); u = (B - A) / L; t = (p - A) @ u; r = np.linalg.norm(p - A - t[:, None] * u, axis=1); near = np.exp(-(np.maximum(r - 9, 0) / 3) ** 2); up = smooth01(-.1, .45, nn @ (np.array([0, 1., 0]) - u * u[1])) if f > 1 else smooth01(.1, .5, np.abs(nn[:, 1]))
                    if k: c = sum(np.exp(-((t - o + .5 * n1[sl]) / .42) ** 2) for o in (-3.0, -1.7, -.6, .6, 1.8, 3.1)); acc = np.maximum(acc, c * near * up * (.8 if k == 1 else .5)); acc = np.maximum(acc, sum(np.exp(-((t - o) / .4) ** 2) for o in (-.9, .9)) * near * (1 - up) * .7); rd = np.maximum(rd, np.exp(-(t / 6) ** 2) * near * up)
                    else: rd = np.maximum(rd, np.exp(-(np.linalg.norm(p - A, axis=1) / 11) ** 2) * up)
                    if k == 2: nl = np.maximum(nl, smooth01(L - 9.5, L - 7.5, t) * near * smooth01(.72, .86, nn @ (np.array([0, 1., 0]) - u * u[1])))
            cr[sl] = acc; red[sl] = rd; nail[sl] = nl
        h -= cr * .11 * (.7 + q['age']); h *= 1 - nail; C *= 1 - np.array([.03, .13, .13], np.float32) * (red * q['blush'] * (.9 + .3 * n4))[..., None]; C *= (1 - .10 * np.clip(cr, 0, 1))[..., None]; C = C * (1 - .55 * nail[..., None]) + np.array([228., 184, 172], np.float32) * .55 * nail[..., None]; rough = .56 - .24 * nail + .04 * n4 + .05 * np.clip(cr, 0, 1); fr = 1.
    C *= np.array(q['tone'], np.float32) * (1 + np.array([.018, .03, .038], np.float32) * n12[..., None] + np.array([.012, .024, .03], np.float32) * n4[..., None] + .010 * n1[..., None])
    s1, _, sr = worley(Pm, ok, 5.5, sd + 31); sz = .07 + .10 * ((sr * 37.) % 1); sp = smooth01(sz * 1.5, sz * .5, s1) * (sr < q['freckles']) * (.25 + .4 * ((sr * 91) % 1)); C = C * (1 - sp[..., None] * np.array([.38, .55, .62], np.float32))
    if head:
        r = np.random.default_rng(sd)
        for _ in range(q['moles']):
            c = np.array([r.choice([-1, 1]) * r.uniform(22, 58), r.uniform(-85, -26)]); m = np.exp(-(np.hypot(x - c[0], y - c[1]) / r.uniform(.45, .8)) ** 4) * fr * (1 - lipm); C = C * (1 - .55 * m[..., None]) + np.array([62., 42, 36], np.float32) * .55 * m[..., None]; h = h + .10 * m
    lum = G_(lum0 - G_(lum0, 9 * S / 4096), 1.2); keep_ = (1 - .6 * lipm) * smooth01(70, 105, G_(lum0, 26 * S / 4096)) if head else 1.; h = h + np.clip(lum, -14, 14) * .0045 * keep_        # what the photo itself shows
    h = np.where(ok, h, 0.); gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * mm); gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * mm); Nn = np.dstack([-gx, gy, np.ones_like(h)]); Nn /= np.linalg.norm(Nn, axis=2, keepdims=True); Nn[~ok] = (0, 0, 1)
    from scipy.ndimage import distance_transform_edt, binary_erosion
    core = binary_erosion(ok, iterations=max(3, int(2.6 * S / (max(rect[2:]) * 1024)))); dd, (iy, ix) = distance_transform_edt(~core, return_indices=True); far = dd > 60; iy[far] = np.arange(H)[:, None].repeat(W, 1)[far]; ix[far] = np.arange(W)[None].repeat(H, 0)[far]; C = C[iy, ix]; Nn = Nn[iy, ix]; rough = rough[iy, ix]      # piece edges bleed outwards, so no seam shows
    Image.fromarray(np.clip(C, 0, 255).astype('u1')).save(out + '_c.jpg', quality=93); Image.fromarray(((Nn * .5 + .5) * 255 + .5).astype('u1')).save(out + '_n.jpg', quality=94)
    r8 = (np.clip(rough, .2, 1) * 255).astype('u1'); Image.fromarray(np.dstack([np.full_like(r8, 255), r8, np.zeros_like(r8)])).resize((W // 2, H // 2), Image.BOX).save(out + '_r.jpg', quality=92); return mm
# ---- eyes
def iris_tex(path, color=(62, 36, 22), seed=1, S=1024, pupil=.34):
    """disc: iris fibres, dark rim, pupil"""
    r = np.random.default_rng(seed); y, x = (np.mgrid[:S, :S] + .5) / S * 2 - 1; R = np.hypot(x, y); a = np.arctan2(y, x); f = np.zeros((S, S))
    for k, (n, w) in enumerate(((46, .5), (97, .35), (173, .25), (29, .3))): ph = r.uniform(0, 6.3); f += w * np.sin(a * n + ph + 2.2 * np.sin(a * r.integers(3, 9) + R * 6) + R * r.uniform(-3, 3))
    n = np.asarray(Image.fromarray((r.random((16, 128)) * 255).astype('u1')).resize((S, S), Image.BICUBIC)) / 127.5 - 1; ia = ((a / 6.2832 + .5) * (S - 1)).astype(int); ir = np.clip(R * (S - 1), 0, S - 1).astype(int); f = f * .5 + n[ir, ia] * .5
    lum = 1. + .45 * f + .75 * np.exp(-((R - pupil - .13) / .10) ** 2) - .35 * smooth01(.72, .97, R); col = np.array(color, float) * np.clip(lum, .25, 2.4)[:, :, None]; col[..., 0] *= 1 + .12 * np.exp(-((R - pupil - .1) / .12) ** 2); k = smooth01(pupil + .025, pupil - .015, R + .012 * np.sin(a * 23))[:, :, None]; col = col * (1 - k) + 4 * k; l = smooth01(.93, 1., R)[:, :, None]; col = col * (1 - l) + np.array([26., 20, 18]) * l; Image.fromarray(np.clip(col, 0, 255).astype('u1')).save(path, quality=94)
def sclera_tex(path, seed=1, S=1024, age=.2):
    """front view of the white: veins thicken towards the corners, soft blend into the iris rim"""
    from PIL import ImageDraw
    r = np.random.default_rng(seed); y, x = (np.mgrid[:S, :S] + .5) / S * 2 - 1; R = np.hypot(x, y); v = Image.new('L', (S * 2, S * 2), 0); d = ImageDraw.Draw(v)
    for _ in range(70):
        a = r.choice([0, np.pi]) + r.normal(0, .55); p = np.array([np.cos(a), np.sin(a)]) * r.uniform(.8, 1.); h = a + np.pi + r.normal(0, .3); w = r.uniform(1., 3.4)
        for k in range(r.integers(14, 46)): q = p + .014 * np.array([np.cos(h), np.sin(h)]); d.line([tuple((p + 1) * S), tuple((q + 1) * S)], fill=int(r.uniform(90, 200)), width=max(int(w), 1)); p = q; h += r.normal(0, .35); w *= .975
        if np.hypot(*p) < .5: continue
    v = np.asarray(v.resize((S, S), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.8))).astype(float) / 255 * smooth01(.40, .62, R); C = np.array([226., 217, 210]) * (1 - (.10 + .1 * age) * smooth01(.55, 1., R)[:, :, None] * np.array([.35, 1, 1.05])); C = C * (1 - v[:, :, None] * np.array([.12, .52, .5])); C *= (1 - .30 * smooth01(-.05, -.75, y))[:, :, None]
    l = smooth01(.405, .366, R)[:, :, None]; C = C * (1 - l) + np.array([34., 26, 24]) * l; Image.fromarray(np.clip(C, 0, 255).astype('u1')).save(path, quality=94)
def eyeball(Pe, side, n=48):
    """parts (name, V, F, UV) of one eye fitted to the old eye mesh Pe (vertices of one side)"""
    m0 = (Pe.min(0) + Pe.max(0)) / 2; w0 = (Pe[:, 0].max() - Pe[:, 0].min()) / 2; far = (np.hypot(Pe[:, 0] - m0[0], Pe[:, 1] - m0[1]) > .52 * w0); A = np.c_[2 * Pe, np.ones(len(Pe))]; s = np.linalg.lstsq(A[far], (Pe[far] ** 2).sum(1), rcond=None)[0]; c = s[:3]; Rb = np.sqrt(s[3] + c @ c); top = Pe[:, 2].max() - c[2]; K = .372; ti = np.arcsin(K); an = np.linspace(0, 2 * np.pi, n, endpoint=False)
    def rings(r, z, cap=True): V = np.stack([np.outer(r, np.cos(an)), np.outer(r, np.sin(an)), np.repeat(z[:, None], n, 1)], -1).reshape(-1, 3); m = len(r); i = np.arange(m - 1)[:, None] * n + np.arange(n)[None]; j = np.arange(m - 1)[:, None] * n + (np.arange(n)[None] + 1) % n; return V, np.stack([i, i + n, j + n, j], -1).reshape(-1, 4)
    ri = Rb * K; zi = Rb * np.cos(ti); th = np.linspace(ti * .985, 1.75, 26); Vw, Fw = rings(Rb * np.sin(th), Rb * np.cos(th)); uvw = np.stack([Vw[:, 0], -Vw[:, 1]], 1) / Rb * .5 * np.minimum(1, 1.) + .5; uvw[Vw[:, 2] < 0] = (uvw[Vw[:, 2] < 0] - .5) * 1.0 + .5
    rr = np.linspace(.0, 1.02, 14) ** .9 * ri; Vi, Fi = rings(np.maximum(rr, 1e-6), zi - .0004 - .0007 * (1 - (rr / ri).clip(0, 1) ** 2) ** 1.); uvi = np.stack([Vi[:, 0], -Vi[:, 1]], 1) / (ri * 1.03) * .5 + .5
    bul = np.clip(top - zi, .13 * Rb, .155 * Rb); Rc = (ri ** 2 * 1.06 ** 2 + bul ** 2) / (2 * bul); rc = np.linspace(0, 1.06, 16) * ri; Vc, Fc = rings(np.maximum(rc, 1e-6), zi - .0002 + bul - Rc + np.sqrt(Rc ** 2 - rc ** 2)); uvc = np.zeros((len(Vc), 2))
    return c, Rb, [('eye_white', Vw + c, Fw, uvw), ('iris', Vi + c, Fi, uvi), ('cornea', Vc + c, Fc, uvc)]
def tearline(P, F, c, Rb, w=.00055, n=40):
    """thin wet rim where the lower lid touches the eye. P, F: (subdivided) skin"""
    d = P - c; r = np.linalg.norm(d, axis=1); m = (r < Rb + .0016) & (r > Rb - .0012) & (d[:, 2] > Rb * .35) & (d[:, 1] < .003); q = d[m]
    if len(q) < 12: return None
    xs = np.linspace(q[:, 0].min() + .0012, q[:, 0].max() - .0012, n); Y = np.full(n, np.nan)
    for i, x in enumerate(xs):
        k = np.abs(q[:, 0] - x) < .0014
        if k.any(): Y[i] = q[k, 1].max()
    g = ~np.isnan(Y); Y = np.interp(xs, xs[g], Y[g]); Y = np.convolve(np.pad(Y, 3, 'edge'), np.ones(7) / 7, 'valid'); u = np.linspace(-1, 1, n); th = w * (1 - .6 * u ** 4); rows = []
    for a in np.linspace(-1.0, 1.0, 5): y = Y + a * th; z2 = np.maximum((Rb + .00005 + .00042 * (1 - a * a)) ** 2 - xs ** 2 - y ** 2, 1e-8); rows.append(np.stack([xs, y, np.sqrt(z2)], 1))
    V = np.stack(rows, 0); I = np.arange(5 * n).reshape(5, n); return V.reshape(-1, 3) + c, np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4)

def cached_skin(photo, rect, S, out, head, cfg):
    """skips the bake when neither the photo, the settings nor this file changed"""
    import hashlib
    k = hashlib.md5(open(photo, 'rb').read() + repr((rect, S, head, sorted(cfg.items()))).encode() + open(__file__, 'rb').read()).hexdigest(); f = out + '.key'
    if os.path.exists(f) and open(f).read() == k: return
    skin(photo, rect, S, out, head, cfg); open(f, 'w').write(k)
