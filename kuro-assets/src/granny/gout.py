"""Everything together -> ka_person2_country_grandma.glb (same bones, same layout as the running crew) + hat and cane on their own"""
from gsim import *
from glbout import Out
from person import Clip, Glb
NAME = 'ka_person2_country_grandma'; CLIPN = ['sit_idle', 'sit_drive', 'sit_point_shout', 'sit_cane_swing', 'idle', 'walk', 'point_shout', 'cane_swing']
class Out(Out):
    def sparse(s, a):
        if np.abs(a).max() > 2e-6: return super().sparse(a)
        s.g['accessors'].append({'componentType': 5126, 'count': len(a), 'type': 'VEC3', 'min': [0., 0., 0.], 'max': [0., 0., 0.]}); return len(s.g['accessors']) - 1      # an accessor with no data is all zeros
def wrist_tone():
    """the bit of wrist above the hand gets the tan of the hand"""
    from PIL import ImageDraw, ImageFilter
    b = pickle.load(open(WK + 'bare.pkl', 'rb'))['m']; T = {k: np.asarray(Image.open(f'{WK}{k}_c.jpg').convert('RGB')).astype(float) for k in ('hands', 'skin')}; x = b['mh_skin']; f = x['P'][x['F']].mean(1); H = b['mh_hands']['P']; wy = H[:, 1].max(); on = (np.abs(f[:, 0]) > .2) & (np.abs(f[:, 1] - wy) < .09); h, w = T['skin'].shape[:2]; im = Image.new('L', (w, h)); d = ImageDraw.Draw(im); [d.polygon([(u * w, (1 - v) * h) for u, v in q], fill=255) for q in x['UV'][on]]
    m0 = np.asarray(im) > 0; y = b['mh_hands']; fh = y['P'][y['F']].mean(1); uv = y['UV'][fh[:, 1] > wy - .025].mean(1); hh, hw = T['hands'].shape[:2]; tone = T['hands'][((1 - uv[:, 1]) * hh).astype(int).clip(0, hh - 1), (uv[:, 0] * hw).astype(int).clip(0, hw - 1)].mean(0); k = tone / T['skin'][m0].mean(0); print('wrist', on.sum(), tone.round(), k.round(2)); m = np.asarray(im.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(2))).astype(float)[..., None] / 255; Image.fromarray((T['skin'] * (1 - m + m * k)).clip(0, 255).astype('u1')).save(WK + 'skin2_c.jpg', quality=93)
def materials(o):
    wrist_tone()
    W_ = WK; m = {}
    for k in ('head', 'hands', 'skin'): m[k] = o.mat('skin' if k == 'head' else 'skin_' + k, W_ + (k if k != 'skin' else 'skin2') + '_c.jpg', rough=1., spec=.55, normal=W_ + k + '_n.jpg', nstr=1.3, mr=W_ + k + '_r.jpg')
    m['eye_white'] = o.mat('eye_white', W_ + 'white.jpg', rough=.16, spec=.8); m['iris'] = o.mat('iris', W_ + 'iris.jpg', rough=1., spec=0.); m['cornea'] = o.mat('cornea', None, (.01, .01, .012), .02, 'blend', spec=1.); m['tear'] = o.mat('tear', None, (.75, .62, .58), .04, 'blend', spec=1., two=True); o.g['materials'][m['cornea']]['pbrMetallicRoughness']['baseColorFactor'][3] = .14; o.g['materials'][m['tear']]['pbrMetallicRoughness']['baseColorFactor'][3] = .45
    m['brow_hairs'] = o.mat('brow_hairs', W_ + 'brow_hairs.png', rough=.6, alpha='blend', two=True, spec=.2); m['lashes'] = o.mat('lashes', W_ + 'lashes.png', rough=.6, alpha='blend', two=True, spec=.2); m['teeth'] = o.mat('teeth', W_ + 'teeth_c.jpg', rough=.26, spec=.6); m['tongue'] = o.mat('tongue', W_ + 'tongue_c.jpg', rough=.34, spec=.6); m['mouth_bag'] = o.mat('mouth_inside', None, (.10, .022, .020), .5, two=True)
    m['hair'] = o.mat('hair', W_ + 'strands.png', (1, 1, 1), .62, 'mask', two=True, spec=.25); m['shoes'] = o.mat('shoes', None, (.012, .020, .060), .34, spec=.5, two=True); m['socks'] = o.mat('socks', W_ + 'socks_c.jpg', rough=.95, normal=W_ + 'socks_n.jpg', spec=.2)
    m['blouse'] = o.mat('blouse', W_ + 'blouse_c.jpg', rough=.84, normal=W_ + 'blouse_n.jpg', spec=.3, two=True, sheen=((.05, .045, .055), .5)); m['pants'] = o.mat('mombae', W_ + 'pants_c.jpg', rough=.70, normal=W_ + 'pants_n.jpg', spec=.35, two=True, sheen=((.03, .03, .045), .45)); m['button'] = o.mat('button', None, (.80, .76, .86), .28, spec=.6); props(o, m); return m
def props(o, m): m['hat'] = o.mat('hat', WK + 'hat_c.jpg', rough=.88, normal=WK + 'hat_n.jpg', spec=.25, two=True, sheen=((.05, .045, .045), .5)); m['cane'] = o.mat('cane', WK + 'cane_c.jpg', rough=.46, normal=WK + 'cane_n.jpg', spec=.45)
def pca(r_all, W_, P, regs, K):
    """r_all: {clip: n x V x 3}. Every region gets its own small set of folds"""
    step = {n: max(1, len(r) // 45) for n, r in r_all.items()}; A = np.concatenate([r[::step[n]] for n, r in r_all.items()]).astype('f4'); mean = A.mean(0); A = A - mean; BS = []
    for g in regs: i = np.where(g > 1e-3)[0]; X = (A[:, i] * g[i, None]).reshape(len(A), -1); k = min(K, len(A)); _, U = np.linalg.eigh((X.astype(float) @ X.T.astype(float))); U = U[:, ::-1][:, :k]; B = U.T @ X; B /= np.maximum(np.linalg.norm(B, axis=1, keepdims=True), 1e-9); BS.append((i, g[i, None], B))
    proj = lambda r: np.concatenate([((r - mean)[:, i] * g).reshape(len(r), -1) @ B.T for i, g, B in BS], 1); wt = {n: proj(r) for n, r in r_all.items()}; sc = np.maximum(np.max([np.abs(w).max(0) for w in wt.values()], 0), 1e-6); D_ = []; k = 0
    for i, _, B in BS:
        for v in B: d = np.zeros_like(P); d[i] = (v * sc[k]).reshape(-1, 3); D_.append(d); k += 1
    err = {n: np.linalg.norm((r[::7] - mean) - np.tensordot(wt[n][::7] / sc, np.array(D_), 1), axis=2) for n, r in r_all.items()}; print('folds', len(D_), {n: '%.1f/%.1f mm' % (e.mean() * 1000, np.percentile(e, 99) * 1000) for n, e in err.items()}); return P + mean, D_, {n: w / sc for n, w in wt.items()}
def tuck(g, rig, sims, acts):
    """last check in the posed body: trousers stay under the blouse, the neck cloth stays over the collar"""
    bl, pa, cu = g['blouse'], g['pants'], g['curtain']; hip = rig.P['hips'][1]; C_, Fc = collar(bl)[:2]; d, j = cKDTree(bl['P']).query(C_, k=6); ww = np.exp(-((d - d[:, :1]) / .008) ** 2); ww /= ww.sum(1, keepdims=True); tk = lambda A: (A[j] * ww[..., None]).sum(1); WC = tk(bl['W']); Sp, Sc = smoother(len(pa['P']), pa['F']), smoother(len(cu['P']), cu['F'])
    used = np.zeros(len(bl['P']), bool); used[np.unique(bl['F'])] = True; body = np.where(used & (bl['lab'] == 0) & (bl['P'][:, 1] < hip + .15))[0]; E = np.sort(np.concatenate([bl['F'][:, [a, (a + 1) % bl['F'].shape[1]]] for a in range(bl['F'].shape[1])]), 1); u, c = np.unique(E, axis=0, return_counts=True); rim = np.zeros(len(bl['P']), bool); rim[u[c == 1].ravel()] = True; low = rim & (bl['P'][:, 1] < hip)
    hid = np.ones(len(pa['P']), bool); deep = bl['P'][:, 1] - bl['P'][body][:, 1].min() > .045; Sb = smoother(len(bl['P']), bl['F']); body_ = np.zeros(len(bl['P']), bool); body_[body] = True
    for n, s in sims.items():
        for i in range(len(s['pants'])):
            M = acts[n]['M'][i]; xb = lbs(bl['P'] + s['blouse'][i], bl['W'], M); nb_ = C.normals(xb, bl['F']); xp = lbs(pa['P'] + s['pants'][i], pa['W'], M); x0 = xp.copy(); kb = cKDTree(xb[body])
            if n.startswith('sit'):                                       # on the lap the blouse is lifted off the trousers
                np_ = C.normals(xp, pa['F']); dd, q = cKDTree(xp).query(xb, k=3); h = ((xb[:, None] - xp[q]) * np_[q]).sum(2).min(1); need = np.where(body_ & (dd[:, 0] < .030) & (h > -.025), np.clip(.009 - h, 0, .025), 0.); sm = need
                for _ in range(4): sm = Sb @ sm
                s['blouse'][i][body_] = (inv_lbs(xb + np.maximum(need, sm)[:, None] * np_[q[:, 0]], bl['W'], M) - bl['P'])[body_]
            else:                                   # seated, the cloth already lies right
                dd, q = kb.query(xp, k=4); q = body[q]; h = ((xp[:, None] - xb[q]) * nb_[q]).sum(2).max(1); ok = (dd[:, 0] < .035) & ~low[q[:, 0]] & (h < .05); need = np.where(ok, np.clip(h + .014, 0, .05), 0.); sm = need
                for _ in range(6): sm = Sp @ sm
                xp = xp - np.maximum(need, sm)[:, None] * nb_[q[:, 0]]; s['pants'][i] = inv_lbs(xp, pa['W'], M) - pa['P']
            xc = lbs(cu['P'] + s['curtain'][i], cu['W'], M)
            for _ in range(3): y_ = Sc @ xc; xc = np.where((cu['t'] < .03)[:, None], xc, .4 * xc + .6 * y_)
            x0 = xc.copy(); cl = lbs(C_ + tk(s['blouse'][i]), WC, M); ax = cl.mean(0); rc = np.linalg.norm((cl - ax)[:, [0, 2]], axis=1); dd, q = cKDTree(cl).query(xc, k=10); r = (xc - ax)[:, [0, 2]]; l = np.linalg.norm(r, axis=1); need = np.where(dd[:, 0] < .03, np.maximum(rc[q].max(1) + .019 - l, 0), 0); need = np.maximum(need, Sc @ (Sc @ (Sc @ need))); xc[:, [0, 2]] += r / l[:, None] * np.minimum(need, .035)[:, None]; s['curtain'][i] = inv_lbs(xc, cu['W'], M) - cu['P']
            if i % 4 == 0: dd, q = cKDTree(lbs(bl['P'] + s['blouse'][i], bl['W'], M)[body]).query(lbs(pa['P'] + s['pants'][i], pa['W'], M)); hid &= (dd < .045) & deep[body[q]]
    return hid
def export(path, clips=CLIPN):
    import gact; w = Wardrobe(); rig, W, g = w.rig, w.W, w.g; o = Out(); m = materials(o); G = Glb('/home/user/work/o/b7.glb'); N0 = G.N; keep = [i for i, n in enumerate(N0) if 'mesh' not in n]; ni = {i: k for k, i in enumerate(keep)}; acts = {n: pickle.load(open(f'{WK}act_{n}.pkl', 'rb')) for n in clips}; i0 = acts.get('idle', list(acts.values())[0]); off = np.array([0, 0, rig.P['hips'][2] - G.T[G.idx['hips']][2]])
    for i in keep:
        n = N0[i]; q = {'name': n['name']}; ch = [ni[c] for c in n.get('children', []) if c in ni]; T = G.T[i].copy()
        if ch: q['children'] = ch
        if n['name'] in rig.names: T = i0['root'][0] - off if n['name'] == 'hips' else rig.off[n['name']]; q['rotation'] = [float(x) for x in i0['q'][n['name']][0]]
        elif n['name'] == 'rig': T = off
        elif 'rotation' in n: q['rotation'] = n['rotation']
        q['translation'] = [float(x) for x in T]
        if 'scale' in n: q['scale'] = n['scale']
        o.g['nodes'].append(q)
    nid = {n['name']: k for k, n in enumerate(o.g['nodes'])}; o.g['scenes'] = [{'nodes': [ni[i] for i in G.g['scenes'][0]['nodes'] if i in ni]}]; root = o.g['scenes'][0]['nodes']; ibm = []
    for n in rig.names: q = np.eye(4); q[:3, :3] = rig.W[n].as_matrix(); q[:3, 3] = rig.P[n]; ibm.append(np.linalg.inv(q).T)
    o.g['skins'].append({'joints': [nid[n] for n in rig.names], 'inverseBindMatrices': o.acc(np.array(ibm).reshape(-1, 16).astype('f4'), 'MAT4')}); J = np.arange(len(rig.names))
    def add(name, mesh): o.g['nodes'].append({'name': name, 'mesh': mesh, 'skin': 0}); root.append(len(o.g['nodes']) - 1); return len(o.g['nodes']) - 1
    bare_ = pickle.load(open(WK + 'bare.pkl', 'rb'))['m']; faces = []; 
    for nm in ('mh_hands', 'mh_skin', 'mh_body'):                                                   # the stump inside the sleeve gets thinner
        x = bare_[nm]; x['P'] = x['P'].copy()
        for sd in 'LR': a, e = rig.P['hand.' + sd], rig.P['forearm.' + sd]; u = (e - a) / np.linalg.norm(e - a); cf = g['blouse']['P'][np.concatenate([c.ravel() for c in g['blouse']['cuffs']])]; cf = cf[np.sign(cf[:, 0]) == np.sign(a[0])]; edge = ((cf - a) @ u).min(); q = x['P'] - a; l = q @ u; r = q - l[:, None] * u; on = (np.linalg.norm(r, axis=1) < .06) & (l > edge) & (l < .2); k = on * s01(edge + .004, edge + .028, l) * .5; print('cuff', nm, sd, round(edge, 3), on.sum()); x['P'] -= (r * k[:, None]).astype(x['P'].dtype)
    for k, x in bare_.items():
        vuv = 'uv' in x; mo = x.get('mo'); nd = add(k, o.mesh(k, x['P'], x['F'], x['uv'] if vuv else x['UV'], x['W'], J, m[x.get('tex') or x['mat']], x['N'], mo, NAMES if mo else None, vuv=vuv))
        if mo: faces.append(nd)
    h = g['hair']; zero = np.zeros_like(h['P']); add('hair', o.mesh('hair', h['P'], h['F'], h['uv'], h['W'], J, m['hair'], h['N'], [(h['flat'], zero)], ['under_hat'], [1.], vuv=True))
    for k in ('shoes', 'socks'): x = g[k]; add(k, o.mesh(k, x['P'], x['F'], x['uv'], x['W'], J, m[k], x['N'], vuv=True))
    x = g['hat']; add('hat', o.mesh('hat', x['P'], x['F'], x['UV'], x['W'], J, m['hat'], x['N']))
    sims = {n: {k: v.copy() for k, v in np.load(f'{WK}sim_{n}.npz').items()} for n in clips}; un = np.setdiff1d(np.arange(len(g['blouse']['P'])), np.unique(g['blouse']['F'])); [s['blouse'].__setitem__((slice(None), un), 0.) for s in sims.values()]; hid = tuck(g, rig, sims, acts); print('trousers never seen', hid.mean().round(3)); fold = {}; lab = g['blouse']['lab']; hip = rig.P['hips'][1]
    def regions(k):
        x = g[k]; P = x['P']
        if k == 'curtain': return [np.ones(len(P))], 44
        S = smoother(len(P), x['F']); l = x['lab']; r = [(l == 1) * 1., (l == 2) * 1.]
        if k == 'blouse': lo = 1 / (1 + np.exp((P[:, 1] - hip - .12) / .025)); r += [(l == 0) * lo, (l == 0) * (1 - lo)]
        else: r += [(l == 0) * 1.]
        r = np.array(r)
        for _ in range(8): r = np.array([.5 * a + .5 * (S @ a) for a in r])
        return list(r / r.sum(0)), 24
    for k, nm, mt in (('blouse', 'outfit', 'blouse'), ('pants', 'outfit_mombae', 'pants'), ('curtain', 'hat_neckcloth', 'hat')):
        x = g[k]; reg, K = regions(k); P, D_, wt = pca({n: s[k] for n, s in sims.items()}, x['W'], x['P'], reg, K); F, UV = x['F'], x['UV']
        if k == 'pants': top = (P[F][:, :, 1].min(1) > hip - .005) | hid[F].all(1); F, UV = F[~top], UV[~top]                 # waistband under the blouse is never seen
        us = np.unique(F); rm = np.full(len(P), -1); rm[us] = np.arange(len(us)); N = C.normals(P, x['F']); mo = [(d[us], ((C.normals(P + d * .5, x['F']) - N) * 2)[us]) for d in D_]; fn = [f'fold{q:02d}' for q in range(len(D_))]; nd = [add(nm, o.mesh(nm, P[us], rm[F], UV, x['W'][us], J, m[mt], N[us], mo, fn, wt[list(wt)[0]][0]))]
        if k == 'blouse':                                                 # collar and buttons ride on the cloth below them
            for tn, (V_, Fq, *uvq), mm in (('outfit_collar', collar({**x, 'P': P}), 'blouse'), ('outfit_buttons', buttons({**x, 'P': P}), 'button')):
                kd = cKDTree(P); d, j = kd.query(V_, k=12); ww = np.exp(-((d - d[:, :1]) / .012) ** 2)
                if tn == 'outfit_buttons':
                    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
                    cl = np.round(V_[:, 1] / .03); ys = np.array([V_[cl == c].mean(0) for c in cl]); d, j = kd.query(ys, k=6); ww = np.exp(-(d / .012) ** 2)
                ww /= ww.sum(1, keepdims=True); Sv = smoother(len(V_), Fq) if tn == 'outfit_collar' else None; sm_ = lambda A_: A_ if Sv is None else Sv @ (Sv @ (Sv @ (Sv @ (Sv @ (Sv @ A_))))); tk = lambda A_: sm_((A_[j] * ww[..., None]).sum(1)); Nn = C.normals(V_, Fq); uq = uvq[0] if uvq else np.zeros((len(Fq), 4, 2)); nd.append(add(tn, o.mesh(tn, V_, Fq, uq, tk(x['W']), J, m[mm], Nn, [(tk(a), tk(b)) for a, b in [(d_, n_[1]) for d_, n_ in zip(D_, [(0, (C.normals(P + d * .5, x['F']) - N) * 2) for d in D_])]], fn, wt[list(wt)[0]][0])))
        fold[k] = (nd, wt, len(D_))
    cn = g['cane']; gr = pickle.load(open(WK + 'g.pkl', 'rb'))['cane', 'R']; me = o.mesh('cane', cn['P'], cn['F'], cn['UV'], np.ones((len(cn['P']), 1)), np.array([0]), m['cane'], cn['N']); [o.g['meshes'][me]['primitives'][0]['attributes'].pop(q) for q in ('JOINTS_0', 'WEIGHTS_0')]; Wi = rig.W['hand.R'].inv(); o.g['nodes'].append({'name': 'cane', 'mesh': me, 'translation': [float(x) for x in Wi.apply(gr['c'] - rig.P['hand.R'])], 'rotation': [float(x) for x in (Wi * R.from_matrix(gr['X'])).as_quat()], 'scale': [0., 0., 0.]}); cid = len(o.g['nodes']) - 1; o.g['nodes'][nid['hand.R']].setdefault('children', []).append(cid)
    for n in clips:
        a = acts[n]; t = a['t']; L = [(nid[b_], 'rotation', t, a['q'][b_]) for b_ in rig.names] + [(nid['hips'], 'translation', t, a['root'] - off)] + [(x, 'weights', t, a['mo']) for x in faces]
        for nd, wt, K in fold.values(): L += [(x, 'weights', t, wt[n]) for x in nd]
        L.append((cid, 'scale', t[[0, -1]], np.ones((2, 3)) * (1. if a['cane'] else 0.))); o.clip(n, L, {'speed_mps': float(a['speed'])} if a.get('speed') else None)
    o.clip('_range', [(x, 'weights', np.array([0., .1], 'f4'), np.concatenate([-np.ones((1, K), 'f4'), np.zeros((1, K), 'f4')])) for nd, _, K in fold.values() for x in nd]); o.save(path); print(path, os.path.getsize(path) // 2 ** 20, 'MB'); return w, acts
def single(path, items):
    o = Out(); m = {}; props(o, m); o.g['scenes'] = [{'nodes': []}]
    for nm, x, mt in items: me = o.mesh(nm, x['P'], x['F'], x['UV'], np.ones((len(x['P']), 1)), np.array([0]), m[mt], C.normals(x['P'], x['F'])); [o.g['meshes'][me]['primitives'][0]['attributes'].pop(q) for q in ('JOINTS_0', 'WEIGHTS_0')]; o.g['nodes'].append({'name': nm, 'mesh': me}); o.g['scenes'][0]['nodes'].append(len(o.g['nodes']) - 1)
    o.save(path)
if __name__ == '__main__':
    cl = [a for a in CLIPN if os.path.exists(f'{WK}sim_{a}.npz')]; print(cl); w, acts = export(WK + NAME + '.glb', cl); g = w.g; h = w.rig.P['head']
    single(WK + NAME + '_cane.glb', [('cane', g['cane'], 'cane')]); single(WK + NAME + '_hat.glb', [(n, {**g[k], 'P': g[k]['P'] - h}, 'hat') for n, k in (('hat', 'hat'), ('hat_neckcloth', 'curtain'))])
