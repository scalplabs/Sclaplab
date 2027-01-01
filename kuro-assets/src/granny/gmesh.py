"""Bare person: skin pieces, eyes, lashes, brows, teeth, with expression shapes. Every piece: dict(P,F,UV(corner) or uv(vertex),W,mo,mat...)"""
from gskin import *
from build import close_lips
from person import find, CAT
from scipy.spatial import cKDTree
MATS = {}                                                              # name -> dict for glbout.mat
def bare(pose_rig=True):
    V, sc = body(); fl = V[M.pack('base.pack')[1]['regions'] != 255][:, 1].min(); fl -= .085; rig = Rig2(V, fl); W = rig.weights(); V = close_lips(V, W, rig, fl, .8); rig.B = (V - [0, fl, 0]) / 10; return V, sc, fl, rig, W
def covered(V, fl, rig, W):
    """body hidden by the clothes: only head, neck with the open collar, hands and a bit of wrist stay"""
    P = rig.B; col = lambda f: W[:, [i for i, n in enumerate(rig.names) if f(n)]].sum(1); hand = col(lambda n: n.startswith('f_') or n.split('.')[0] == 'hand'); d = np.minimum(np.linalg.norm(P - rig.P['hand.L'], axis=1), np.linalg.norm(P - rig.P['hand.R'], axis=1)); nk = rig.P['neck']
    return ~((col(lambda n: n in ('head', 'jaw', 'neck') or n.startswith(('eye', 'lid'))) > .5) | (hand > .02) | ((d < .085) & (np.abs(P[:, 0]) > .2)) | ((P[:, 1] > nk[1] - .135) & (np.abs(P[:, 0]) < .105)))
def skin(V, sc, fl, rig, W, drop=None):
    b, F, uv, isH = skin_mesh(V, fl, drop); Pn = neutral(); ex = expressions(sc); out = {}; n0 = len(b['P']); hn = HANDS; uc = uv.mean(1); arm = W[:, [i for i, n in enumerate(rig.names) if n.startswith('f_') or n.split('.')[0] in ('hand', 'forearm', 'upper_arm')]].sum(1); isH = isH & (arm[F].mean(1) < .3); isN = ~isH & (uc[:, 1] < 1 - hn[1]) & (uc[:, 0] > hn[0]) & (uc[:, 0] < hn[0] + hn[2]) & (arm[F].mean(1) > .3)
    S1, F1, U1 = C.subdivide(F, n0, uv); S2, F2, U2 = C.subdivide(F1, S1.shape[0], U1); Sh = (S2 @ S1).tocsr(); own = np.repeat(np.where(isH, 0, np.where(isN, 1, 2)), 16)      # one surface, two steps; cut into texture pieces afterwards so no border shows
    P = Sh @ b['P']; Q = Sh @ Pn; Nn = C.normals(P, F2); Wh = Sh @ W; hd = Wh[:, [rig.names.index(n) for n in ('head', 'jaw', 'neck', 'lid.L', 'lid.R')]].sum(1); body_ = s01(-260, -215, Q[:, 1]) * (np.abs(Q[:, 0]) < 150)
    eye = np.minimum(np.linalg.norm(P - rig.P['eye.L'], axis=1), np.linalg.norm(P - rig.P['eye.R'], axis=1)); calm = s01(.0125, .0165, eye) * body_; k = 1e-3 * sc
    face_ = np.zeros(len(P), bool); face_[np.unique(F2[own == 0])] = True; lin = ~face_ & (np.abs(Q[:, 0]) < 42) & (Q[:, 1] > -112) & (Q[:, 1] < -28) & (Q[:, 2] > -40); gapd = np.zeros(len(P)); gapd[lin] = cKDTree(P[face_]).query(P[lin])[0]; bd = np.zeros(len(P), bool); bd[np.intersect1d(np.unique(F2[own == 0]), np.unique(F2[own == 2]))] = True; bd &= (np.abs(Q[:, 0]) < 42) & (Q[:, 1] > -112) & (Q[:, 1] < -28); db = np.zeros(len(P)); db[lin] = cKDTree(P[bd]).query(P[lin])[0] if bd.any() else 1.; print('mouth lining', lin.sum(), bd.sum()); calm = np.where(lin, 0., calm)      # inside of the lips: no wrinkles, and set back so that it never shows through the skin
    P = P - np.outer(lin * s01(.001, .010, db) * .0065, [0, 0, 1.]); h, _ = sculpt(Q); P = P + Nn * (h * calm * k)[:, None]; n2 = C.normals(P, F2); mo = []
    from gwear import smoother
    Sb = smoother(n0, F); rr_ = np.hypot(Pn[:, 0] / 1.35, Pn[:, 1] + 72); zone = s01(19, 27, rr_) * s01(62, 46, rr_) * s01(-60, -30, Pn[:, 2]) * s01(-14, -30, Pn[:, 1])      # cheeks follow an open mouth as one soft sheet, without a hard ring round the lips
    for e in ('angry', 'crying', 'flinch', 'surprised'):
        for _ in range(14): ex[e] = ex[e] + (.8 * zone)[:, None] * (Sb @ ex[e] - ex[e])
    S2_ = smoother(len(P), F2); z2 = np.exp(-((Q[:, 1] + 50) / 10.5) ** 2 - (np.abs(Q[:, 0]) / 25) ** 4) * s01(4, 16, Q[:, 2]) * s01(19, 23, np.hypot(Q[:, 0] / 1.35, Q[:, 1] + 72)) * calm
    def ease(P, d):                                                       # the skin between nose and lip stays one rounded surface
        T = P + d
        for _ in range(60): T = T + (.85 * z2)[:, None] * (S2_ @ T - T)
        return T - P
    for e in NAMES: d = Sh @ (ex[e] / 10); hx = relief(Q + 0, extra_lines(e)) * calm * k; d = d + Nn * hx[:, None]; d = ease(P, d) if e in ('angry', 'crying', 'flinch') else d; mo.append((d, C.normals(P + d, F2) - n2))
    for nm, kx, r, t in (('mh_body', 0, D.HEAD, 'head'), ('mh_hands', 1, HANDS, 'hands'), ('mh_skin', 2, FULL, 'skin')):
        kp = (own == kx) & ~((kx == 2) & lin[F2].any(1)); f = F2[kp]                       # the lining behind the lips is dropped: teeth, gums, tongue and mouth_bag fill the mouth
        if not len(f): continue
        us = np.unique(f); rm = np.full(len(P), -1); rm[us] = np.arange(len(us)); mv = kx != 1; out[nm] = dict(P=P[us], F=rm[f], UV=(U2[kp] - [r[0], 1 - r[1] - r[3]]) / [r[2], r[3]], W=Wh[us], N=n2[us], mo=[(a[us], c[us]) for a, c in mo] if mv else None, tex=t)
    return b, out, ex, Sh
def eyes(V, fl, rig, hp):
    X = lambda v: (v - [0, fl, 0]) / 10; Pe = X(M.proxy(CAT['eyeMesh'], V)['P']); o = {k: [[], [], [], [], 0] for k in ('eye_white', 'iris', 'cornea')}; tl = []; D.iris_tex(WK + 'iris.jpg', (50, 32, 22), 7); D.sclera_tex(WK + 'white.jpg', 7, age=1.)
    im = np.asarray(Image.open(WK + 'iris.jpg')).astype(float); S = im.shape[0]; y, x = (np.mgrid[:S, :S] + .5) / S * 2 - 1; r = np.hypot(x, y); k = (s01(.80, .92, r) * .55)[..., None]; im = im * (1 - k) + np.array([132., 130, 128]) * k; Image.fromarray(im.astype('u1')).save(WK + 'iris.jpg', quality=94)      # pale ring of old age
    im = np.asarray(Image.open(WK + 'white.jpg')).astype(float) * [.93, .86, .76]; Image.fromarray(im.clip(0, 255).astype('u1')).save(WK + 'white.jpg', quality=94); C0 = {}
    for d_, sg in (('L', 1), ('R', -1)):
        c_, Rb, parts = D.eyeball(Pe[Pe[:, 0] * sg > 0], sg); C0[d_] = (c_, Rb); j = rig.names.index('eye.' + d_)
        for k, v, f, u in parts: w = np.zeros((len(v), len(rig.names))); w[:, j] = 1; a = o[k]; a[0].append(v); a[1].append(f + a[4]); a[2].append(u); a[3].append(w); a[4] += len(v)
        t = D.tearline(hp, None, c_, Rb); tl += [t] if t else []
    r = {}
    for k, a in o.items(): v, f = np.concatenate(a[0]), np.concatenate(a[1]); r[{'eye_white': 'eyes'}.get(k, k)] = dict(P=v, F=f, uv=np.concatenate(a[2]), W=np.concatenate(a[3]), N=C.normals(v, f), mat=k)
    if tl: v = np.concatenate([a for a, _ in tl]); f = np.concatenate([f + k * len(tl[0][0]) for k, (_, f) in enumerate(tl)]); w = np.zeros((len(v), len(rig.names))); w[:, rig.names.index('head')] = 1; r['tear_line'] = dict(P=v, F=f, uv=np.zeros((len(v), 2)), W=w, N=C.normals(v, f), mat='tear')
    return r, tl
def teeth_old(t, V, X, rig, r, ex, k_=None):
    """80 years of use: worn, crooked, yellowed, one gone below and one above; gums and a tongue"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    P, F, U = t['P'].copy(), t['F'], t['UV']; e = np.concatenate([F[:, [a, a + 1]] for a in range(3)]); e = e[(e >= 0).all(1)]; n, l = cc(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(P),) * 2)); rn = np.random.default_rng(8); im = np.asarray(Image.open(TX + CAT['teeth'][0]['material']['diffuse']).convert('RGB')).astype(float); H, W_ = im.shape[:2]; gum = im[..., 0] > im[..., 1] * 1.35; v = im.mean(2) / 255
    out = np.array([188., 104, 98]) * (.55 + .75 * np.clip(im[..., 0] / 190, 0, 1))[..., None]; out = np.where(gum[..., None], out, 0); base = np.array([226., 206, 172]) * (.62 + .42 * np.clip(v / .8, 0, 1) ** .7)[..., None]; gone = []; lower = np.zeros(len(P), bool); sz = np.bincount(l); big = sz.argmax(); gy = np.median(P[l == big][:, 1])
    for i in range(n):
        if i == big: continue
        o = l == i; c = P[o].mean(0); low = c[1] < gy + .0015; fo = o[F[:, 0]]; uv = U[fo].reshape(-1, 2); a, b = uv.min(0), uv.max(0); x0, x1, y0, y1 = int(a[0] * W_), int(np.ceil(b[0] * W_)), int((1 - b[1]) * H), int(np.ceil((1 - a[1]) * H)); tn = np.array([1., rn.uniform(.93, .98), rn.uniform(.80, .94)]) * rn.uniform(.84, 1.0); out[y0:y1, x0:x1] = np.where(gum[y0:y1, x0:x1, None], out[y0:y1, x0:x1], base[y0:y1, x0:x1] * tn)
        root = P[o][:, 1].min() if low else P[o][:, 1].max(); q = P[o] - c; q = R.from_euler('zyx', rn.normal(0, [5.5, 9., 4.]), degrees=True).apply(q) * [rn.uniform(.86, .98), 1, 1]; q = q + c; ht = rn.uniform(.60, .72) if not low else rn.uniform(.80, 1.02); q[:, 1] = root + (q[:, 1] - root) * ht; q[:, 2] += rn.normal(0, .0006); P[o] = q
    for xg, low in ((.0095, True), (-.0231, False)):
        cs = np.array([P[l == i].mean(0) if i != big else [9, 9, 9] for i in range(n)]); k = np.argmin(np.abs(cs[:, 0] - xg) + 9 * ((cs[:, 1] < gy + .0015) != low)); gone.append(k)
    im2 = Image.fromarray(np.where(out > 0, out, [150, 120, 96]).clip(0, 255).astype('u1')).resize((1024, 1024), Image.LANCZOS); im2.save(WK + 'teeth_c.jpg', quality=92); kf = ~np.isin(l[F[:, 0]], gone); t.update(P=P, F=F[kf], UV=U[kf], N=C.normals(P, F))
    g = CAT['tongue']; p = M.proxy(g['file'], V); Fp, Up = C.quads(p['sizes'], p['fv'], p['fuv']); Q = X(p['P']) - [0, .0035, .003]; j = rig.names.index('jaw'); w = np.zeros((len(Q), len(rig.names))); w[:, j] = 1; r['tongue'] = dict(P=Q, F=Fp, UV=p['uv'][np.maximum(Up, 0)], W=w, N=C.normals(Q, Fp), mat='tongue', mo=[(np.tile(a[a.any(1)].mean(0) if a.any() else np.zeros(3), (len(Q), 1)), 0 * Q) for a, _ in t['mo']]); Image.fromarray((np.asarray(Image.open(TX + g['material']['diffuse']).convert('RGB').resize((512, 512))).astype(float) * [.86, .74, .74]).clip(0, 255).astype('u1')).save(WK + 'tongue_c.jpg', quality=92)
def proxies(V, fl, W, ex, rig):
    r = {}; X = lambda v: (v - [0, fl, 0]) / 10
    for kind, i, nm in (('eyebrows', 'eyebrow005', 'brow_hairs'), ('eyelashes', 'eyelashes01', 'lashes')):
        c = find(kind, i); p = M.proxy(c['file'], V); Fp, Up = C.quads(p['sizes'], p['fv'], p['fuv']); Pp = p['P']
        if kind == 'eyelashes': _, j = cKDTree(V).query(Pp); Pp = Pp + (V[j] - Pp) * .78
        Wp = (W[p['refs']] * p['rw'][:, :, None]).sum(1).clip(0); Wp /= Wp.sum(1, keepdims=True); mo = [((ex[k][p['refs']] * p['rw'][:, :, None]).sum(1) / 10, 0 * Pp) for k in NAMES]; P = X(Pp); N = C.normals(P, Fp); r[nm] = dict(P=P + (N * 0), F=Fp, UV=p['uv'][Up], W=Wp, N=N, mo=mo, mat=nm, file=TX + c['material']['diffuse'])
    for nm, c_, al in (('brow_hairs', (168, 158, 148), .62), ('lashes', (70, 60, 54), .6)):
        im = np.asarray(Image.open(r[nm]['file']).convert('RGBA')).astype(float); l = im[..., :3].mean(2, keepdims=True); l = .75 + .5 * l / max(np.percentile(l[im[..., 3] > 40], 90), 1); Image.fromarray(np.dstack([np.array(c_) * l, im[..., 3] * al]).clip(0, 255).astype('u1'), 'RGBA').save(WK + nm + '.png'); r[nm]['file'] = WK + nm + '.png'
    pt = M.proxy(CAT['teeth'][0]['file'], V); Ft, Ut = C.quads(pt['sizes'], pt['fv'], pt['fuv']); Wt = np.maximum((W[pt['refs']] * pt['rw'][:, :, None]).sum(1), 0); Pt = X(pt['P']); up = Pt[:, 1] > np.median(Pt[:, 1]); Wt = np.zeros_like(Wt); Wt[up, rig.names.index('head')] = 1; Wt[~up, rig.names.index('jaw')] = 1; Pt = Pt - [0, 0, .003]; Pt[up, 1] += .002; Pt[~up, 1] -= .003; r['teeth'] = dict(P=Pt, F=Ft, UV=pt['uv'][np.maximum(Ut, 0)], W=Wt, N=C.normals(Pt, Ft), mat='teeth', file=TX + CAT['teeth'][0]['material']['diffuse'])
    ji = np.where((W[:, rig.names.index('jaw')] > .9) & (rig.B[:, 2] > rig.P['jaw'][2] + .05))[0]; r['teeth']['mo'] = [(np.outer(~up, np.median(ex[k][ji] / 10, 0) * [0, 1, 1]), 0 * Pt) for k in NAMES]
    teeth_old(r['teeth'], V, X, rig, r, ex, k_=None); c = Pt.mean(0) + [0, 0, -.006]; th = np.linspace(0, np.pi * .62, 9); ph = np.linspace(0, 2 * np.pi, 21)[:-1]; G = np.stack([np.outer(np.sin(th), np.cos(ph)) * .027, np.outer(np.sin(th), np.sin(ph)) * .030, np.repeat(-np.cos(th)[:, None], 20, 1) * .030], -1).reshape(-1, 3) + c; I = np.arange(180).reshape(9, 20); Fq = np.stack([I[:-1], np.roll(I[:-1], -1, 1), np.roll(I[1:], -1, 1), I[1:]], -1).reshape(-1, 4); w = np.zeros((180, len(rig.names))); t = s01(.004, -.010, G[:, 1] - c[1]); w[:, rig.names.index('jaw')] = t; w[:, rig.names.index('head')] = 1 - t; r['mouth_bag'] = dict(P=G, F=Fq, uv=np.zeros((180, 2)), W=w, N=-C.normals(G, Fq), mat='mouth_bag', color=(.10, .022, .020), rough=.5, mo=[(np.outer(t, np.median(ex[k][ji] / 10, 0) * [0, 1, 1]), 0 * G) for k in NAMES])
    return r
if __name__ == '__main__':
    import pickle, time; t = time.time(); V, sc, fl, rig, W = bare(); b, sk, ex, Sh = skin(V, sc, fl, rig, W, covered(V, fl, rig, W) if 'full' not in sys.argv else None); ey, tl = eyes(V, fl, rig, sk['mh_body']['P']); pr = proxies(V, fl, W, ex, rig); pickle.dump(dict(m={**sk, **ey, **pr}, P=rig.P), open(WK + 'bare.pkl', 'wb')); k = b['regions'] != 255; B = b['P'][k]; print(time.time() - t, {n: (len(m['P']), len(m['F'])) for n, m in sk.items()}, 'height', B[:, 1].max(), 'scale', sc); hd = B[W[k][:, rig.names.index('head')] > .8]; print('head', hd.max(0) - hd.min(0)); print({n: np.round(rig.P[n], 3) for n in ('hips', 'chest', 'neck', 'head', 'eye.L', 'shin.L', 'foot.L', 'upper_arm.L', 'forearm.L', 'hand.L')})
