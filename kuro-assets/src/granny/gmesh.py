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
    b, F, uv, isH = skin_mesh(V, fl, drop); Pn = neutral(); ex = expressions(sc); out = {}; n0 = len(b['P']); hn = HANDS; uc = uv.mean(1); arm = W[:, [i for i, n in enumerate(rig.names) if n.startswith('f_') or n.split('.')[0] in ('hand', 'forearm', 'upper_arm')]].sum(1); isN = ~isH & (uc[:, 1] < 1 - hn[1]) & (uc[:, 0] > hn[0]) & (uc[:, 0] < hn[0] + hn[2]) & (arm[F].mean(1) > .3)
    S1, F1, U1 = C.subdivide(F, n0, uv); S2, F2, U2 = C.subdivide(F1, S1.shape[0], U1); Sh = (S2 @ S1).tocsr(); own = np.repeat(np.where(isH, 0, np.where(isN, 1, 2)), 16)      # one surface, two steps; cut into texture pieces afterwards so no border shows
    P = Sh @ b['P']; Q = Sh @ Pn; Nn = C.normals(P, F2); Wh = Sh @ W; hd = Wh[:, [rig.names.index(n) for n in ('head', 'jaw', 'neck', 'lid.L', 'lid.R')]].sum(1); body_ = s01(-260, -215, Q[:, 1]) * (np.abs(Q[:, 0]) < 150)
    eye = np.minimum(np.linalg.norm(P - rig.P['eye.L'], axis=1), np.linalg.norm(P - rig.P['eye.R'], axis=1)); calm = s01(.0125, .0165, eye) * body_; k = 1e-3 * sc; h, _ = sculpt(Q); P = P + Nn * (h * calm * k)[:, None]; n2 = C.normals(P, F2); mo = []
    for e in NAMES: d = Sh @ (ex[e] / 10); hx = relief(Q + 0, extra_lines(e)) * calm * k; d = d + Nn * hx[:, None]; mo.append((d, C.normals(P + d, F2) - n2))
    for nm, kx, r, t in (('mh_body', 0, D.HEAD, 'head'), ('mh_hands', 1, HANDS, 'hands'), ('mh_skin', 2, FULL, 'skin')):
        f = F2[own == kx]
        if not len(f): continue
        us = np.unique(f); rm = np.full(len(P), -1); rm[us] = np.arange(len(us)); mv = kx != 1; out[nm] = dict(P=P[us], F=rm[f], UV=(U2[own == kx] - [r[0], 1 - r[1] - r[3]]) / [r[2], r[3]], W=Wh[us], N=n2[us], mo=[(a[us], c[us]) for a, c in mo] if mv else None, tex=t)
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
    c = Pt.mean(0) + [0, 0, -.006]; th = np.linspace(0, np.pi * .62, 9); ph = np.linspace(0, 2 * np.pi, 21)[:-1]; G = np.stack([np.outer(np.sin(th), np.cos(ph)) * .027, np.outer(np.sin(th), np.sin(ph)) * .030, np.repeat(-np.cos(th)[:, None], 20, 1) * .030], -1).reshape(-1, 3) + c; I = np.arange(180).reshape(9, 20); Fq = np.stack([I[:-1], np.roll(I[:-1], -1, 1), np.roll(I[1:], -1, 1), I[1:]], -1).reshape(-1, 4); w = np.zeros((180, len(rig.names))); t = s01(.004, -.010, G[:, 1] - c[1]); w[:, rig.names.index('jaw')] = t; w[:, rig.names.index('head')] = 1 - t; r['mouth_bag'] = dict(P=G, F=Fq, uv=np.zeros((180, 2)), W=w, N=-C.normals(G, Fq), mat='mouth_bag', color=(.10, .022, .020), rough=.5, mo=[(np.outer(t, np.median(ex[k][ji] / 10, 0) * [0, 1, 1]), 0 * G) for k in NAMES])
    return r
if __name__ == '__main__':
    import pickle, time; t = time.time(); V, sc, fl, rig, W = bare(); b, sk, ex, Sh = skin(V, sc, fl, rig, W, covered(V, fl, rig, W) if 'full' not in sys.argv else None); ey, tl = eyes(V, fl, rig, sk['mh_body']['P']); pr = proxies(V, fl, W, ex, rig); pickle.dump(dict(m={**sk, **ey, **pr}, P=rig.P), open(WK + 'bare.pkl', 'wb')); k = b['regions'] != 255; B = b['P'][k]; print(time.time() - t, {n: (len(m['P']), len(m['F'])) for n, m in sk.items()}, 'height', B[:, 1].max(), 'scale', sc); hd = B[W[k][:, rig.names.index('head')] > .8]; print('head', hd.max(0) - hd.min(0)); print({n: np.round(rig.P[n], 3) for n in ('hips', 'chest', 'neck', 'head', 'eye.L', 'shin.L', 'foot.L', 'upper_arm.L', 'forearm.L', 'hand.L')})
