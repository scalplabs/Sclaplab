"""textures, hair, face expressions, cloth morph targets -> GLB"""
from build import *
from PIL import Image
EXPR = {'smile': [('mouth-corner-puller', .75), ('eye-left-slit', .3), ('eye-right-slit', .3)], 'angry': [('eyebrows-left-down', .9), ('eyebrows-right-down', .9), ('mouth-compression', .5)],
        'sad': [('eyebrows-left-inner-up', .9), ('eyebrows-right-inner-up', .9), ('mouth-depression', .6)], 'surprised': [('eyebrows-left-up', .9), ('eyebrows-right-up', .9), ('mouth-open', .35), ('eye-left-opened-up', .6), ('eye-right-opened-up', .6)]}
def weave(path, kind='twill', n=256):
    y, x = np.mgrid[:n, :n]; p = 16                                      # 16 threads per tile
    if kind == 'twill': u = ((x + y * 1.) * p / n) % 1; h = np.sin(np.pi * u) ** .6; v = ((x - y) * p * 2 / n) % 1; h = h * .75 + .25 * np.sin(np.pi * v)
    elif kind == 'plain': a, b = (x * p / n), (y * p / n); c = (np.floor(a) + np.floor(b)) % 2; h = np.where(c > 0, np.sin(np.pi * (a % 1)) ** .5, np.sin(np.pi * (b % 1)) ** .5)
    else: h = np.random.default_rng(1).random((n, n)); h = sum(np.roll(h, (i, j), (0, 1)) for i in range(3) for j in range(3)) / 9 * 1.5       # knit / fleece
    h = h + np.random.default_rng(2).random((n, n)) * .12; dx = np.roll(h, -1, 1) - np.roll(h, 1, 1); dy = np.roll(h, -1, 0) - np.roll(h, 1, 0); N = np.dstack([-dx * 1.2, dy * 1.2, np.ones_like(h)]); N /= np.linalg.norm(N, axis=2, keepdims=True); Image.fromarray(((N * .5 + .5) * 255).astype('u1')).save(path)
def uvmask(g, ch, keep, size):
    from PIL import ImageDraw, ImageFilter
    im = Image.new('L', (size, size), 0); d = ImageDraw.Draw(im); st = np.r_[0, np.cumsum(g['sizes'])]; lu = np.zeros(len(g['uv']), bool)
    for a, b in zip(st[:-1], st[1:]):
        if ch[g['fv'][a:b][0]] in keep: d.polygon([(u * size, (1 - v) * size) for u, v in g['uv'][g['fuv'][a:b]]], fill=255)
    return np.asarray(im.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1.5))).astype(float) / 255
def cloth_tex(src, out, cfg, g, ch, size=2048):
    im = np.asarray(Image.open(src).convert('RGB').resize((size, size), Image.LANCZOS)).astype(float); r = np.random.default_rng(4); n1 = r.normal(0, 1, (size, size)); n2 = np.asarray(Image.fromarray((r.random((size // 2, size // 2)) * 255).astype('u1')).resize((size, size), Image.BICUBIC)) / 127.5 - 1
    k = uvmask(g, ch, cfg.get('dye', [0, 1, 2, 4, 5, 7, 8, 9, 10]), size)[:, :, None] if cfg.get('dye', 1) else 1.; f = np.array(cfg.get('tint', (1, 1, 1))) * cfg.get('gain', 1.); mel = 1 + (n1 * .055 + n2 * .05)[:, :, None]
    Image.fromarray(np.clip(im * (1 - k) + im * f * mel * k, 0, 255).astype('u1')).save(out, quality=92)
def glb(who, only=None):
    cfg, V, fl, rig, G, W, b, g, sh, s = setup(who); o = Out(); N0 = G.N; eye = rig.P['eye.L']
    # nodes: same tree and names, new proportions
    names = [n['name'] for n in N0]; keep = [i for i, n in enumerate(N0) if 'mesh' not in n]; ni = {i: k for k, i in enumerate(keep)}; idle = Clip(rig, G, 'idle')
    for i in keep:
        n = N0[i]; q = {'name': n['name']}; ch = [ni[c] for c in n.get('children', []) if c in ni]
        if ch: q['children'] = ch
        T = G.T[i].copy()
        if n['name'] in rig.names: T = idle.place(G.T[i]) - [0, 0, rig.P['hips'][2] - G.T[i][2]] if n['name'] == 'hips' else rig.off[n['name']]; q['rotation'] = [float(x) for x in idle.dq[n['name']]]
        elif n['name'] == 'rig': T = np.array([0, 0, rig.P['hips'][2] - G.T[G.idx['hips']][2]])
        elif 'rotation' in n: q['rotation'] = n['rotation']
        q['translation'] = [float(x) for x in T]
        if 'scale' in n: q['scale'] = n['scale']
        o.g['nodes'].append(q)
    nid = {n['name']: k for k, n in enumerate(o.g['nodes'])}; o.g['scenes'] = [{'nodes': [ni[i] for i in G.g['scenes'][0]['nodes'] if i in ni]}]
    ibm = []
    for n in rig.names: m = np.eye(4); m[:3, :3] = rig.W[n].as_matrix(); m[:3, 3] = rig.P[n]; ibm.append(np.linalg.inv(m).T)
    o.g['skins'].append({'joints': [nid[n] for n in rig.names], 'inverseBindMatrices': o.acc(np.array(ibm).reshape(-1, 16).astype('f4'), 'MAT4')}); J = np.arange(len(rig.names))
    root = o.g['scenes'][0]['nodes']
    def add(name, mesh): o.g['nodes'].append({'name': name, 'mesh': mesh, 'skin': 0}); root.append(len(o.g['nodes']) - 1); return len(o.g['nodes']) - 1
    X = lambda v: (v - [0, fl, 0]) / 10
    ex = {k: M.morph({f'expression/units/asian/{t}': w for t, w in l}) - M.morph({}) for k, l in EXPR.items()}; en = list(ex)
    # skin
    hd = HR.Head(b, W, rig.names, eye); hs = {**HR.MEN, **cfg['hair']} if cfg['hair'] is not None else None; sk = f'{WK}{who}_skin.jpg'
    if hs: HR.paint_scalp(TX + cfg['skin'] + '.jpg', sk, hd, b, hs['line'], tint=cfg.get('stint', (1, .96, .92)), soft=.018, color=hs.get('scalp', (24, 19, 17)))
    else: Image.open(TX + cfg['skin'] + '.jpg').convert('RGB').resize((2048, 2048)).save(sk, quality=93)
    dele = np.zeros(len(b['P']), bool)
    for p in (g, sh): dele[p['delete']] = True
    F, U = C.quads(b['sizes'], b['fv'], b['fuv']); ok = b['keep'][F].all(1) & ~dele[F].any(1); F, U = F[ok], U[ok]; S, F1, UV1 = C.subdivide(F, len(b['P']), b['uv'][U]); us = np.unique(F1); rm = np.full(S.shape[0], -1); rm[us] = np.arange(len(us)); S = S[us]; F1 = rm[F1]
    P1 = S @ b['P']; W1 = S @ W; n1 = C.normals(P1, F1); mo = []
    for k in en: d = S @ (ex[k] / 10); mo.append((d, C.normals(P1 + d, F1) - n1))
    mb = o.mat('skin', sk, rough=cfg.get('skin_rough', .52), spec=.55); bn = add('mh_body', o.mesh('mh_body', P1, F1, UV1, W1, J, mb, n1, mo, en))
    # eyes, brows, lashes
    e = M.proxy(CAT['eyeMesh'], V); Fe, Ue = C.quads(e['sizes'], e['fv'], e['fuv']); Pe = X(e['P']); We = np.zeros((len(Pe), len(J))); We[Pe[:, 0] > 0, rig.names.index('eye.L')] = 1; We[Pe[:, 0] <= 0, rig.names.index('eye.R')] = 1
    add('eyes', o.mesh('eyes', Pe, Fe, e['uv'][Ue], We, J, o.mat('eye', TX + f"eyes_{cfg.get('eye', 'darkbrown')}.png", rough=.06, alpha='blend'), C.normals(Pe, Fe)))
    from scipy.spatial import cKDTree
    for kind, i_, nm, col in (('eyebrows', cfg['brow'], 'brow_hairs', cfg.get('browc', (.10, .075, .065))), ('eyelashes', cfg['lash'], 'lashes', (.02, .015, .015))):
        c = find(kind, i_); p = M.proxy(c['file'], V); Fp, Up = C.quads(p['sizes'], p['fv'], p['fuv']); Pp = p['P']
        if kind == 'eyelashes': _, j = cKDTree(V).query(Pp); Pp = Pp + (V[j] - Pp) * cfg.get('lash_short', .45)
        Wp = (W[p['refs']] * p['rw'][:, :, None]).sum(1).clip(0); Wp /= Wp.sum(1, keepdims=True); np_ = C.normals(Pp, Fp); mo = [((ex[k][p['refs']] * p['rw'][:, :, None]).sum(1) / 10, np_ * 0) for k in en]
        r_ = add(nm, o.mesh(nm, X(Pp), Fp, p['uv'][Up], Wp, J, o.mat(nm, TX + c['material']['diffuse'], col, .6, 'blend', two=True, spec=.2), np_, mo, en))
        if kind == 'eyebrows': brn = r_
        else: lan = r_
    if hs:
        st = f'{WK}strand.png'; HR.strand_texture(st); hv, hn, hu, hq, _ = HR.grow(hd, hs); Wh = np.zeros((len(hv), len(J))); Wh[:, rig.names.index('head')] = 1; add('hair', o.mesh('hair', hv, hq, hu, Wh, J, o.mat('hair', st, hs.get('color', (.035, .026, .022)), .58, 'mask', two=True, spec=.35), hn, vuv=True))
    # shoes
    Fs, Us = C.quads(sh['sizes'], sh['fv'], sh['fuv']); S, Fs1, UVs = C.subdivide(Fs, len(sh['P']), sh['uv'][np.maximum(Us, 0)]); Ps = S @ sh['P']; add('shoes', o.mesh('shoes', Ps, Fs1, UVs, S @ sh['W'], J, o.mat('shoes', TX + sh['mat']['diffuse'], cfg.get('shoe_tint', (1, 1, 1)), cfg.get('shoe_rough', .38)), C.normals(Ps, Fs1)))
    # cloth: folds of every clip as a few shared shapes
    rs = {a['name']: np.load(f"{WK}{who}_{a['name']}.npz") for a in G.g['animations'] if (not only or a['name'] in only) and os.path.exists(f"{WK}{who}_{a['name']}.npz")}; act = np.where(s['leash'] > 0)[0]
    A = np.concatenate([d['r'][::2 if len(d['r']) < 70 else 4][:, act] for d in rs.values()]).reshape(-1, len(act) * 3).astype('f4'); mean = A.mean(0); A -= mean; K = min(cfg.get('shapes', 28), len(A)); ev, U_ = np.linalg.eigh(A @ A.T); U_ = U_[:, ::-1][:, :K]; B = (U_.T @ A); B /= np.linalg.norm(B, axis=1, keepdims=True); print('cloth shapes', K, 'energy', round(float(ev[::-1][:K].sum() / ev.sum()), 4), 'frames', len(A))
    P = s['P'].copy(); P[act] += mean.reshape(-1, 3); wt = {n: (d['r'][:, act].reshape(len(d['r']), -1) - mean) @ B.T for n, d in rs.items()}; sc = np.maximum(np.max([np.abs(w).max(0) for w in wt.values()], 0), 1e-6)
    err = [np.linalg.norm(((d['r'][len(d['r']) // 2][act].ravel() - mean) - wt[n][len(d['r']) // 2] @ B).reshape(-1, 3), axis=1) for n, d in rs.items()]; print('rebuild error mm: mean', round(float(np.mean([x.mean() for x in err])) * 1000, 2), '99%', round(float(np.max([np.percentile(x, 99) for x in err])) * 1000, 2))
    n0 = C.normals(P, s['F']); mo = []
    for k in range(K): d = np.zeros_like(P); d[act] = (B[k] * sc[k]).reshape(-1, 3); mo.append((d, (C.normals(P + d * .5, s['F']) - n0) * 2))
    ct = f'{WK}{who}_cloth.jpg'; cloth_tex(TX + g['mat']['diffuse'], ct, cfg, g, charts(g)[0]); wv = f"{WK}weave_{cfg.get('weave', 'twill')}.png"; weave(wv, cfg.get('weave', 'twill')); w0 = wt['idle'][0] / sc if 'idle' in wt else None
    gn = add('outfit', o.mesh('outfit', P, s['F'], s['UV'], s['W'], J, o.mat('outfit', ct, rough=cfg.get('cloth_rough', .82), normal=wv, nscale=cfg.get('nscale', 70.), nstr=cfg.get('nstr', .55), spec=cfg.get('cloth_spec', .35), two=True), n0, mo, [f'fold{k:02d}' for k in range(K)], w0))
    # clips
    old_w = G.idx['mh_body']
    for a in G.g['animations']:
        n = a['name']
        if n not in rs: continue
        c = Clip(rig, G, n); L = [(nid[b_], 'rotation', v[0], v[1]) for b_, v in c.rot.items()]
        if c.tr: q = c.place(c.tr[1]); q[:, 2] -= rig.P['hips'][2] - c.z0; L.append((nid['hips'], 'translation', c.tr[0], q))
        w = c.c.get(('mh_body', 'weights'))
        if w is not None and np.abs(w[1]).max() > 1e-4: L += [(x, 'weights', w[0], w[1].reshape(len(w[0]), -1)) for x in (bn, brn, lan)]
        L.append((gn, 'weights', rs[n]['t'], wt[n] / sc)); o.clip(n, L, a.get('extras'))
    o.save(f'{WK}{who}.glb'); print('saved', os.path.getsize(f'{WK}{who}.glb') // 1024, 'KB', 'verts', len(P1), len(P))
