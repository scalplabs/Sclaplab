"""textures, hair, face expressions, cloth morph targets -> GLB"""
from build import *
from PIL import Image
FONT = os.environ.get('P2_FONT', '/home/user/work/font/package/dist/public/static/Pretendard-ExtraBold.otf')
FLOOR = ('idle', 'walk_real', 'jog_real', 'run_real', 'sprint_real', 'walk_turn', 'run_turn', 'run_stop_real', 'jump_real', 'pick_up', 'talk', 'wave', 'phone', 'think')      # clips whose soles are kept on, not in, the floor
EXPR = {'smile': [('mouth-corner-puller', .75), ('eye-left-slit', .3), ('eye-right-slit', .3)], 'angry': [('eyebrows-left-down', .9), ('eyebrows-right-down', .9), ('mouth-compression', .5)],
        'sad': [('eyebrows-left-inner-up', .9), ('eyebrows-right-inner-up', .9), ('mouth-depression', .6)], 'surprised': [('eyebrows-left-up', .9), ('eyebrows-right-up', .9), ('mouth-open', .35), ('eye-left-opened-up', .6), ('eye-right-opened-up', .6)]}
EXTRA = {'crying': [('eyebrows-left-inner-up', 1.), ('eyebrows-right-inner-up', 1.), ('eye-left-slit', .75), ('eye-right-slit', .75), ('mouth-depression-retraction', .8), ('mouth-open', .45), ('nose-compression', .5)],
         'flinch': [('eye-left-closure', .8), ('eye-right-closure', .8), ('eyebrows-left-down', .5), ('eyebrows-right-down', .5), ('mouth-retraction', .7), ('nose-compression', .6)]}      # crew only: sobbing face, ducking away from something
def faces(cfg, name, t, T, w):
    """(times, n x 6) smile angry sad surprised crying flinch"""
    tt = np.linspace(0, T, max(int(T * 24), 2) + 1); o = np.zeros((len(tt), 6))
    if w is not None:
        for k in range(4): o[:, k] = np.interp(tt, t, w[:, k])
    s = HR.smooth01
    if name == 'cry': a = o[:, 2].copy(); o[:, 4] = a * (.72 + .28 * np.sin(tt * 2 * np.pi * 1.7) * s(0, 1., tt)); o[:, 2] = a * .25
    if name == 'act_kneel_cry': o[:, 4] = o[:, 2] * .92; o[:, 2] *= .3
    if name == 'shock': a = s(.02, .12, tt) * (1 - s(.30, .55, tt)); o[:, 5] = a; o[:, 3] *= 1 - a
    for k, v in cfg.get('face_clips', {}).get(name, {}).items(): o[:, k] = np.maximum(o[:, k], v * s(0, .35, tt) * (1 - (0 if name == 'kneel' else 1) * s(T - .35, T, tt)))
    return tt, o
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
def cloth_tex(src, out, cfg, g, ch, size=2048, joints=None):
    """dyes: list of (pieces, colour 0-255, how much of the photo's light and dark stays)"""
    import tailor as TL
    im = np.asarray(Image.open(src).convert('RGB').resize((size, size), Image.LANCZOS)).astype(float); r = np.random.default_rng(4); n1 = r.normal(0, 1, (size, size)); n2 = np.asarray(Image.fromarray((r.random((size // 2, size // 2)) * 255).astype('u1')).resize((size, size), Image.BICUBIC)) / 127.5 - 1
    from PIL import ImageDraw; from scipy.ndimage import distance_transform_edt
    lm = Image.new('I', (size, size), 0); d = ImageDraw.Draw(lm); st = np.r_[0, np.cumsum(g['sizes'])]
    pv_ = set(g.get('patch_v', []))
    for a, b_ in zip(st[:-1], st[1:]):
        if g['fv'][a] not in pv_: d.polygon([(u * size, (1 - v) * size) for u, v in g['uv'][g['fuv'][a:b_]]], fill=int(g['uvlab'][g['fuv'][a]]) + 1)
    lm = np.asarray(lm); dist, (iy, ix) = distance_transform_edt(lm == 0, return_indices=True); own = np.where(dist < 14, lm[iy, ix], 0) - 1; deep = distance_transform_edt(own == lm - 1)      # every pixel belongs to its nearest cut piece, with a margin
    if g['name'] == 'male_elegantsuit01':                                # black rim of the photo around shirt and cuffs
        ed = distance_transform_edt(lm > 0); f = np.isin(own, [3, 6, 17, 18, 19, 20]) * np.clip((16 - ed) / 5, 0, 1) * np.clip((150 - im.mean(2)) / 40, 0, 1) * np.clip((22 - (im.max(2) - im.min(2))) / 6, 0, 1); f = f[:, :, None]; im = im * (1 - f) + np.array(cfg['dyes'][0][1]) * .8 * f
    for pc, col, keep in cfg['dyes']:
        k = np.isin(own, pc)[:, :, None].astype(float); l = im.mean(2); m = max((l * k[:, :, 0]).sum() / k.sum(), 4.); mel = 1 + (n1 * .05 + n2 * .05) * cfg.get('melange', 1.)
        new = np.array(col, float) * ((1 - keep) + keep * np.clip(l / m, .2, 2.2))[:, :, None] * mel[:, :, None]; im = im * (1 - k) + new * k
    for i, c in enumerate(g.get('sw', [])): u, v = TL.swatch(i); x, y = int(u * size), int((1 - v) * size); im[max(y - 9, 0):y + 9, max(x - 9, 0):x + 9] = c
    if cfg.get('prints'):
        import runner as RN
        im = RN.prints(g, own, im, cfg['prints'], FONT, joints['neck'][1])
    if joints is not None:
        import fabric as FB
        im = FB.bake(g, own, lm, cfg.get('fabric', {}), size, MMUV[g['name']], joints, out[:-4], im.astype(np.float32))
        for i, c in enumerate(g.get('sw', [])): u, v = TL.swatch(i); x, y = int(u * size), int((1 - v) * size); im[max(y - 9, 0):y + 9, max(x - 9, 0):x + 9] = c
    Image.fromarray(np.clip(im, 0, 255).astype('u1')).save(out, quality=93)
MMUV = {'male_elegantsuit01': 1.92, 'male_casualsuit05': 2.21, 'male_casualsuit02': 1.65, 'female_elegantsuit01': 1.29, 'male_casualsuit06': 1.75}      # metres of cloth per texture width
def cloth_joints(rig, g, ch):
    q = PARTS[g['name']]; J = rig.P; P = g['P']; ed = {}; st = np.r_[0, np.cumsum(g['sizes'])]
    z = [(J['forearm.' + d], .11, 1.) for d in 'LR'] + [(J['shin.' + d], .13, .8) for d in 'LR'] + [(J['thigh.' + d] + [0, -.03, .06], .10, .8) for d in 'LR'] + [(J['upper_arm.' + d] + [0, -.10, 0], .09, .7) for d in 'LR'] + [(J['foot.' + d] + [0, .07, .02], .07, .6) for d in 'LR']
    tor = q['back'] + q['front']; cent = [P[ch == k].mean(0) for k in np.unique(ch) if (ch == k).sum() < 60 and k not in q['fixed'] and k not in q.get('patch', []) and np.abs(P[ch == k][:, 0]).max() < .06]; m = np.isin(ch, tor) & (P[:, 1] > J['neck'][1] - .12)
    for a, b in zip(st[:-1], st[1:]):
        f = g['fv'][a:b]
        for i in range(len(f)): k = (min(f[i], f[(i + 1) % len(f)]), max(f[i], f[(i + 1) % len(f)])); ed[k] = ed.get(k, 0) + 1
    rim = np.array([k for k, c in ed.items() if c == 1]).reshape(-1, 2); rim = rim[(m[rim] & (np.abs(P[rim, 0]) < .12)).all(1)] if len(rim) else rim; u_ = np.linspace(0, 1, 16)[None, :, None]; rim = (P[rim[:, :1]] * (1 - u_) + P[rim[:, 1:]] * u_).reshape(-1, 3)
    return dict(zones=z, sho=J['upper_arm.L'][0] + .03, torso=tor, sleeve=q['slv'], neck=J['neck'], hips=J['hips'], hand=J['hand.L'], collar=rim if len(rim) else P[:1], holes=[(c, 1.) for c in cent])
def glb(who, only=None):
    import runner as RN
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
    ex = {k: (M.morph({f'expression/units/asian/{t}': w for t, w in l}) - M.morph({})) * float(np.mean(cfg.get('scale', {}).get('head', 1.))) for k, l in {**EXPR, **(EXTRA if cfg.get('shorts') else {})}.items()}; en = list(ex)
    # skin
    hd = HR.Head(b, W, rig.names, eye); hs = {**(RN.TAIL if cfg['hair'].get('tail') else HR.BOB if cfg['hair'].get('bob') else HR.MEN), **cfg['hair']} if cfg['hair'] is not None else None; sk = f'{WK}{who}_skin.jpg'
    if hs: HR.paint_scalp(TX + cfg['skin'] + '.jpg', sk, hd, b, hs['line'], tint=cfg.get('stint', (1, .96, .92)), soft=.022 if hs.get('tail') else .018, lift=.009 if hs.get('tail') else 0., color=hs.get('scalp', (24, 19, 17)))
    else: Image.open(TX + cfg['skin'] + '.jpg').convert('RGB').resize((2048, 2048)).save(sk, quality=93)
    im = np.asarray(Image.open(sk)).astype(float); B = b['P']; q_ = (np.abs(B[:, 0]) < .036) & (np.abs(B[:, 1] - eye[1] + .075) < .026) & (B[:, 2] > rig.P['jaw'][2] + .04); fq = b['fv'].reshape(-1, 4); from PIL import ImageDraw, ImageFilter; mk = Image.new('L', (2048, 2048), 0); dm = ImageDraw.Draw(mk)      # the photo's black line between the lips
    for f_ in np.where(q_[fq].all(1))[0]: dm.polygon([(u * 2048, (1 - v) * 2048) for u, v in b['uv'][b['fuv'].reshape(-1, 4)[f_]]], fill=255)
    mk = np.asarray(mk.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2))).astype(float)[:, :, None] / 255; l_ = im.mean(2, keepdims=True); f_ = np.clip((108 - l_) / 45, 0, 1) * mk; im = im * (1 - f_) + np.array([146., 84, 76]) * (.78 + .22 * l_ / 108) * f_; Image.fromarray(im.clip(0, 255).astype('u1')).save(sk, quality=94)
    dele = np.zeros(len(b['P']), bool)
    for p in (g, sh): dele[p['delete']] = True
    if q_sk := PARTS[g['name']].get('skirt'): dele |= (W[:, [rig.names.index(n) for n in ('thigh.L', 'thigh.R', 'hips', 'shin.L', 'shin.R')]].sum(1) > .5) & (b['P'][:, 1] > s['P'][:, 1].min() + .15) & (b['P'][:, 1] < rig.P['hips'][1] + .2)      # legs hidden by the skirt
    for inn_ in cfg.get('inner', []):                                               # plain slip where the clothes leave a gap
        lo_, hi_, col_, out_ = inn_; Fi, Ui = C.quads(b['sizes'], b['fv'], b['fuv']); yb = b['P'][:, 1] - rig.P['hips'][1]; ar = W[:, [i for i, n in enumerate(rig.names) if n.split('.')[0] in ('forearm', 'hand', 'upper_arm') or n.startswith('f_')]].sum(1); iv = b['keep'] & (yb > lo_) & (yb < hi_) & (ar < .3); Fi = Fi[(iv[Fi].all(1)) if out_ < 0 else (iv[Fi].any(1) & (b['keep'] & (ar < .3) & (yb > lo_))[Fi].all(1))]; nb__ = C.normals(b['P'], Fi); Pi = b['P'].copy(); Pi[:, 1] = np.minimum(Pi[:, 1], rig.P['hips'][1] + hi_) if out_ > 0 and hi_ > .3 else Pi[:, 1]
        if out_ > 0 and hi_ > .3: Pi -= nb__ * (.013 * HR.smooth01(rig.P['neck'][2] + .03, rig.P['neck'][2] - .01, Pi[:, 2]) + .006 * HR.smooth01(.05, .08, np.abs(Pi[:, 0])))[:, None]      # the back and the shoulders of the top stay well under the blouse
        dele |= (b['keep'] & (yb > lo_) & (ar < .3) & (yb > .15) & (yb < hi_ - .030)) if out_ > 0 and hi_ > .3 else False; add('slip', o.mesh('slip', Pi + nb__ * (out_ if out_ < 0 else (out_ + .0022 * HR.smooth01(hi_ - .07, hi_ - .01, yb))[:, None]), Fi, np.zeros((len(b['P']), 2)), W, J, o.mat('slip', None, col_, .85), nb__, vuv=True))
    if cfg.get('cull_shoulder'): uw = W[:, [i for i, n in enumerate(rig.names) if n.split('.')[0] in ('chest', 'shoulder', 'upper_arm', 'spine')]].sum(1); dele |= (uw > .6) & (np.abs(b['P'][:, 0]) > cfg['cull_shoulder']) & (b['P'][:, 1] < rig.P['neck'][1] + .02)
    if cfg.get('shorts'): sm_ = np.isin(chs_ := charts(g)[0], PARTS[g['name']]['slv']); xh_ = np.abs(g['P'][sm_, 0]).max(); uw = W[:, [i for i, n in enumerate(rig.names) if n.split('.')[0] in ('chest', 'shoulder', 'upper_arm', 'spine')]].sum(1); dele |= (uw > .6) & (np.abs(b['P'][:, 0]) > .062) & (np.abs(b['P'][:, 0]) < xh_ - .095) & (b['P'][:, 1] < rig.P['neck'][1] + .02); dele &= ~((np.hypot(b['P'][:, 0], (b['P'][:, 2] - rig.P['neck'][2] - .01) * .9) < .100) & (b['P'][:, 1] > rig.P['neck'][1] - .055))
    if cfg.get('open_neck'): Bk = b['P']; nk = rig.P['neck']; dele &= ~((np.abs(Bk[:, 0]) < .055) & (Bk[:, 1] > nk[1] - .24) & (Bk[:, 2] > nk[2] + .02))      # skin in the open collar
    if cfg.get('shorts'):                                              # skin under the collar stays a little below the shirt
        hem_ = s['P'][s['lab'][:, 2] > .5, 1].min(); lg_ = W[:, [rig.names.index('thigh.L'), rig.names.index('thigh.R')]].sum(1); n_all = C.normals(b['P'], C.quads(b['sizes'], b['fv'])[0]); thin_ = (.009 * HR.smooth01(hem_ + .035, hem_ + .09, b['P'][:, 1]) * HR.smooth01(.2, .6, lg_))[:, None]
        rim_ = cloth_joints(rig, g, charts(g)[0])['collar']; i_ = np.where((b['P'][:, 1] > rig.P['neck'][1] - .09) & (np.abs(b['P'][:, 0]) < .13) & b['keep'])[0]; cv_ = HR.smooth01(.002, .014, C.cKDTree(rim_).query(b['P'][i_])[0] - C.cKDTree(g['P']).query(b['P'][i_])[0]); Fn_, _ = C.quads(b['sizes'], b['fv'], b['fuv']); b['P'] = b['P'].copy(); b['P'][i_] -= C.normals(b['P'], Fn_[b['keep'][Fn_].all(1)])[i_] * (.012 * cv_)[:, None]; b['P'] -= n_all * thin_
    F, U = C.quads(b['sizes'], b['fv'], b['fuv']); ok = b['keep'][F].all(1) & ~dele[F].any(1); F, U = F[ok], U[ok]; S, F1, UV1 = C.subdivide(F, len(b['P']), b['uv'][U]); us = np.unique(F1); rm = np.full(S.shape[0], -1); rm[us] = np.arange(len(us)); S = S[us]; F1 = rm[F1]
    P1 = S @ b['P']; W1 = S @ W; n1 = C.normals(P1, F1); mo = []
    for k in en: d = S @ (ex[k] / 10); mo.append((d, C.normals(P1 + d, F1) - n1))
    import detail as D
    uc = UV1.mean(1); hr, hn_ = D.HEAD, (.352, .79, .418, .21); isH = (uc[:, 0] > hr[0]) & (1 - uc[:, 1] < hr[1] + hr[3]) & (1 - uc[:, 1] > hr[1]); isN = ~isH & (uc[:, 1] < 1 - hn_[1]) & (uc[:, 0] > hn_[0]) & (uc[:, 0] < hn_[0] + hn_[2]); isN &= (W1[np.maximum(F1, 0)].mean(1)[:, [i for i, n in enumerate(rig.names) if n.startswith('f_') or n.split('.')[0] in ('hand', 'forearm', 'upper_arm')]].sum(1) > .3) | (not cfg.get('shorts')); dc = {**dict(age=.2, seed=sum(map(ord, who)) % 97), **cfg.get('skin_detail', {})}; bn = None
    for nm, sel, rect, S_, hd_ in (('mh_body', isH, hr, 4096, True), ('mh_hands', isN, hn_, 2048, False), ('mh_skin', ~isH & ~isN, (0., 0., 1., 1.), cfg.get('body_px', 1536), False)):
        if not sel.any(): continue
        px = f'{WK}{who}_{nm}'; D.cached_skin(sk, rect, S_ // (2 if os.environ.get('P2_FAST') else 1), px, hd_, dc); f_ = F1[sel]; u_ = (UV1[sel] - [rect[0], 1 - rect[1] - rect[3]]) / [rect[2], rect[3]]; us = np.unique(f_); rm = np.full(len(P1), -1); rm[us] = np.arange(len(us)); mb = o.mat('skin' if nm == 'mh_body' else 'skin_' + nm[3:], px + '_c.jpg', rough=1., spec=.6, normal=px + '_n.jpg', nstr=cfg.get('skin_nstr', 1.5), mr=px + '_r.jpg')
        q_ = add(nm, o.mesh(nm, P1[us], rm[f_], u_, W1[us], J, mb, n1[us], [(a_[us], b_[us]) for a_, b_ in mo] if hd_ else None, en if hd_ else None)); bn = q_ if hd_ else bn
    # eyes from parts: white, iris, cornea, wet rim of the lower lid; then brows and lashes
    e = M.proxy(CAT['eyeMesh'], V); Pe = X(e['P']); D.iris_tex(f'{WK}{who}_iris.jpg', cfg.get('iris', (46, 26, 16)), dc['seed']); D.sclera_tex(f'{WK}{who}_white.jpg', dc['seed'], age=dc['age']); mm_ = {'eye_white': o.mat('eye_white', f'{WK}{who}_white.jpg', rough=.16, spec=.8), 'iris': o.mat('iris', f'{WK}{who}_iris.jpg', rough=1., spec=0.), 'cornea': o.mat('cornea', None, (.01, .01, .012), .02, 'blend', spec=1.)}; o.g['materials'][mm_['cornea']]['pbrMetallicRoughness']['baseColorFactor'][3] = .14; acc_ = {k: [[], [], [], [], 0] for k in mm_}; tl = []; hb = np.unique(F1[isH])
    for d_, sg in (('L', 1), ('R', -1)):
        c_, Rb, parts_ = D.eyeball(Pe[Pe[:, 0] * sg > 0], sg); jn = rig.names.index('eye.' + d_)
        for k, v_, f_, u_ in parts_: w_ = np.zeros((len(v_), len(J))); w_[:, jn] = 1; a_ = acc_[k]; a_[0].append(v_); a_[1].append(f_ + a_[4]); a_[2].append(u_); a_[3].append(w_); a_[4] += len(v_)
        t_ = D.tearline(P1[hb], None, c_, Rb); tl += [t_] if t_ else []
    for k, a_ in acc_.items(): v_, f_ = np.concatenate(a_[0]), np.concatenate(a_[1]); add({'eye_white': 'eyes'}.get(k, k), o.mesh(k, v_, f_, np.concatenate(a_[2]), np.concatenate(a_[3]), J, mm_[k], C.normals(v_, f_), vuv=True))
    if tl: v_ = np.concatenate([a_ for a_, _ in tl]); f_ = np.concatenate([f_ + k * len(tl[0][0]) for k, (_, f_) in enumerate(tl)]); w_ = np.zeros((len(v_), len(J))); w_[:, rig.names.index('head')] = 1; m_ = o.mat('tear', None, (.75, .62, .58), .04, 'blend', spec=1., two=True); o.g['materials'][m_]['pbrMetallicRoughness']['baseColorFactor'][3] = .45; add('tear_line', o.mesh('tear_line', v_, f_, np.zeros((len(v_), 2)), w_, J, m_, C.normals(v_, f_), vuv=True))
    tears = None
    if cfg.get('teeth'):
        pt = M.proxy(CAT['teeth'][0]['file'], V); Ft, Ut = C.quads(pt['sizes'], pt['fv'], pt['fuv']); Wt = np.maximum((W[pt['refs']] * pt['rw'][:, :, None]).sum(1), 0); Pt = X(pt['P']); jw_ = Wt[:, rig.names.index('jaw')]; up_ = Pt[:, 1] > np.median(Pt[:, 1]); Wt = np.zeros_like(Wt); Wt[up_, rig.names.index('head')] = 1; Wt[~up_, rig.names.index('jaw')] = 1; Pt = Pt + np.where(up_, 1, -1)[:, None] * np.array([0, .0026, 0]) - [0, 0, .0030]; e_ = Pt[up_, 1]; Pt[up_, 1] = e_.max() + .0022 - (e_.max() - e_) * .50; e_ = Pt[~up_, 1]; Pt[~up_, 1] = e_.min() - .0022 + (e_ - e_.min()) * .80; add('teeth', o.mesh('teeth', Pt, Ft, pt['uv'][np.maximum(Ut, 0)], Wt, J, o.mat('teeth', TX + CAT['teeth'][0]['material']['diffuse'], (.74, .69, .61), .30, 'mask', spec=.6), C.normals(Pt, Ft)))
    if cfg.get('tears'):
        import tears as TE
        lid_ = {d_: (lambda v_: v_[v_[:, 1] < np.percentile(v_[:, 1], 70)])(tl[q_][0]) for q_, d_ in enumerate('LR')}; hi_ = np.unique(F1[isH]); tears = TE.Tears(rig, P1[hi_], None, W1[hi_], n1[hi_], [(a_[hi_], b_[hi_]) for a_, b_ in mo], lid_); tv, tq, tn_, tw, tmo = tears.streaks(); mt_ = o.mat('tears', TE.texture(f'{WK}{who}_tears.png'), (1., 1., 1.), .05, 'blend', spec=1.); ten = en + ['dry']; ts_ = add('tears_streaks', o.mesh('tears_streaks', tv, tq, np.concatenate(tears.uv), tw, J, mt_, tn_, tmo, ten, [0.] * len(en) + [1.], vuv=True)); bv, bq, bu, bn_ = TE.bead(); md_ = o.mesh('tears_bead', bv, bq, bu, np.ones((len(bv), 1)), np.array([0]), mt_, bn_, vuv=True); at_ = o.g['meshes'][md_]['primitives'][0]['attributes']; at_.pop('JOINTS_0'); at_.pop('WEIGHTS_0'); tid = {}
        for nm_ in [f'tears_bead{k_ + 1}' for k_ in range(6)] + [f'tears_drop{k_ + 1}' for k_ in range(12)]: o.g['nodes'].append({'name': nm_, 'mesh': md_, 'scale': [0., 0., 0.], 'translation': [0., 1., 0.]}); tid[nm_] = len(o.g['nodes']) - 1; root.append(tid[nm_])
    from scipy.spatial import cKDTree
    for kind, i_, nm, col in (('eyebrows', cfg['brow'], 'brow_hairs', cfg.get('browc', (.10, .075, .065))), ('eyelashes', cfg['lash'], 'lashes', (.02, .015, .015))):
        c = find(kind, i_); p = M.proxy(c['file'], V); Fp, Up = C.quads(p['sizes'], p['fv'], p['fuv']); Pp = p['P']
        if kind == 'eyelashes': _, j = cKDTree(V).query(Pp); Pp = Pp + (V[j] - Pp) * cfg.get('lash_short', .62)
        Wp = (W[p['refs']] * p['rw'][:, :, None]).sum(1).clip(0); Wp /= Wp.sum(1, keepdims=True); np_ = C.normals(Pp, Fp); mo = [((ex[k][p['refs']] * p['rw'][:, :, None]).sum(1) / 10, np_ * 0) for k in en]
        r_ = add(nm, o.mesh(nm, X(Pp), Fp, p['uv'][Up], Wp, J, o.mat(nm, TX + c['material']['diffuse'], col, .6, 'blend', two=True, spec=.2), np_, mo, en))
        if kind == 'eyebrows': brn = r_
        else: lan = r_
    tail = None
    if hs:
        st = f'{WK}strand.png'; os.path.exists(st) and os.path.getmtime(st) > os.path.getmtime(HR.__file__) or HR.strand_texture(st); os.path.exists(st) or HR.strand_texture(st)
        if hs.get('tail'):
            hv, hn, hu, hq, arc = RN.grow(hd, hs); tail = RN.Tail(rig, hd, hs); ids, ib = tail.nodes(o, nid, 0); sk_ = o.g['skins'][0]; sk_['joints'] += ids; sk_['inverseBindMatrices'] = o.acc(np.concatenate([np.array(ibm).reshape(-1, 16).astype('f4'), ib]), 'MAT4'); Wh = tail.weights(arc, len(J)); JH = np.arange(len(J) + 3)
            for v_, f_ in RN.band(hd, hs): w_ = np.zeros((len(v_), len(J))); w_[:, rig.names.index('head')] = 1; add('hair_tie', o.mesh('hair_tie', v_, f_, np.zeros((len(v_), 2)), w_, J, o.mat('hair_tie', None, (.02, .02, .025), .7), C.normals(v_, f_), vuv=True))
        else:
            hv, hn, hu, hq, _ = (HR.grow_bob if hs.get('bob') else HR.grow)(hd, hs); JH = J; Wh = np.zeros((len(hv), len(J))); kn_ = .45 * HR.smooth01(eye[1] - .04, eye[1] - .14, hv[:, 1]) if hs.get('bob') else 0.; Wh[:, rig.names.index('neck')] = kn_; Wh[:, rig.names.index('head')] = 1 - kn_
        add('hair', o.mesh('hair', hv, hq, hu, Wh, JH, o.mat('hair', st, hs.get('color', (.035, .026, .022)), .66 if cfg.get('shorts') else .58, 'mask', two=True, spec=.2 if cfg.get('shorts') else .35), hn, vuv=True))
    import acc
    fit = acc.HeadFit(hd); parts = []; eR = rig.P['eye.R']
    if 'glasses' in cfg: parts += acc.glasses(fit, eye, eR, **cfg['glasses'])
    if 'cap' in cfg: parts += acc.cap(fit, eye[1], **cfg['cap'])
    if 'helmet' in cfg: parts += acc.helmet(fit, eye[1], **cfg['helmet'])
    for nm, v_, f_, m_ in parts:
        Wh = np.zeros((len(v_), len(J))); Wh[:, rig.names.index('head')] = 1; mi = o.mat(nm, None, m_['color'], m_['rough'], 'blend' if 'alpha' in m_ else None, two='alpha' in m_ or m_.get('two', False)); pm = o.g['materials'][mi]['pbrMetallicRoughness']; pm['metallicFactor'] = m_.get('metal', 0.)
        if 'alpha' in m_: pm['baseColorFactor'][3] = m_['alpha']
        add(nm, o.mesh(nm, v_, f_, np.zeros((len(v_), 2)), Wh, J, mi, C.normals(v_, f_), vuv=True))
    # shoes
    Fs, Us = C.quads(sh['sizes'], sh['fv'], sh['fuv'])
    if (s['lab'][:, 2] > .5).any(): ok_ = sh['P'][:, 1][np.maximum(Fs, 0)].min(1) < s['P'][s['lab'][:, 2] > .5, 1].min() + cfg.get('sock', .035); Fs, Us = Fs[ok_], Us[ok_]                # sock hidden in the trouser leg
    S, Fs1, UVs = C.subdivide(Fs, len(sh['P']), sh['uv'][np.maximum(Us, 0)]); Ps = S @ sh['P']; add('shoes', o.mesh('shoes', Ps, Fs1, UVs, S @ sh['W'], J, o.mat('shoes', TX + sh['mat']['diffuse'], cfg.get('shoe_tint', (1, 1, 1)), cfg.get('shoe_rough', .38)), C.normals(Ps, Fs1)))
    # cloth: folds of every clip as a few shared shapes
    rs = {a['name']: np.load(f"{WK}{who}_{a['name']}.npz") for a in G.g['animations'] if (not only or a['name'] in only) and os.path.exists(f"{WK}{who}_{a['name']}.npz")}; act = np.where(s['leash'] > 0)[0]
    if cfg.get('shorts'):
        hm_ = RN.Hem(s, rig, len(b['P'])); rs = {n: dict(t=d['t'], r=hm_.fix(d['r'], [cl_.pose(t_) for t_ in d['t']])) for n, d in rs.items() for cl_ in [Clip(rig, G, n)]}
    A = np.concatenate([d['r'][::1 if len(d['r']) < 40 else 2 if len(d['r']) < 70 else 4][:, act] for d in rs.values()]).astype('f4'); fw = np.concatenate([np.full(len(d['r'][::1 if len(d['r']) < 40 else 2 if len(d['r']) < 70 else 4]), 4. if n in FLOOR else 1.) for n, d in rs.items()]); mean = np.average(A, axis=0, weights=fw); A -= mean
    Pa = s['P'][act]; lb = s['lab'][act]; hip = rig.P['hips'][1]; slv, trs = lb[:, 1].clip(0, 1), np.maximum(lb[:, 2], lb[:, 6]).clip(0, 1); sx = 1 / (1 + np.exp(-Pa[:, 0] / .012)); low = 1 / (1 + np.exp((Pa[:, 1] - hip - .16) / .035)); body_ = 1 - np.maximum(slv, trs)
    reg = [r_ for r_ in (slv * sx, slv * (1 - sx), body_ * low, body_ * (1 - low), trs * sx, trs * (1 - sx)) if r_.max() > .5]; sm_ = sum(reg); reg = [r_ / np.maximum(sm_, 1e-6) for r_ in reg]; KR_ = cfg.get('shapes', 32 if cfg.get('shorts') else 22); BS = []
    for r_ in reg:                                                     # every part of the garment gets its own small set of folds; the parts overlap softly
        i = np.where(r_ > 1e-3)[0]; X = (A[:, i] * r_[i, None] * fw[:, None, None] ** .5).reshape(len(A), -1); k = min(KR_, len(A)); _, U_ = np.linalg.eigh(X @ X.T); U_ = U_[:, ::-1][:, :k]; Bk = U_.T @ X; Bk /= np.maximum(np.linalg.norm(Bk, axis=1, keepdims=True), 1e-9); BS.append((i, r_[i, None], Bk))
    def project(r): x = r - mean; return np.concatenate([(x[:, i] * w).reshape(len(x), -1) @ B.T for i, w, B in BS], 1)
    def rebuild(w):
        x = np.zeros((len(w),) + mean.shape, 'f4'); o_ = 0
        for i, _, B in BS: x[:, i] += (w[:, o_:o_ + len(B)] @ B).reshape(len(w), -1, 3); o_ += len(B)
        return x
    P = s['P'].copy(); P[act] += mean; wt = {n: project(d['r'][:, act]) for n, d in rs.items()}; K = sum(len(B) for _, _, B in BS); sc = np.maximum(np.max([np.abs(w).max(0) for w in wt.values()], 0), 1e-6)
    for n, d in rs.items():
        e_ = np.linalg.norm(d['r'][::3][:, act] - mean - rebuild(wt[n][::3]), axis=2).ravel() * 1000 if n in ('idle', 'walk_real', 'run_real', 'walk_turn', 'pick_up', 'sit_idle', 'kneel') else None
        if n in ('idle', 'walk_real', 'run_real', 'walk_turn', 'pick_up', 'sit_idle', 'kneel'): print(n, 'fold error mm mean %.1f 95%% %.1f max %.1f' % (e_.mean(), np.percentile(e_, 95), e_.max()))
    tr_, to_ = s['lab'][:, 2] > .5, s['lab'][:, 0] > .5                      # trousers under the jacket sit a little closer to the body
    if tr_.any(): hm = np.percentile(s['P'][to_, 1], 1); n0 = C.normals(P, s['F']); P -= n0 * (cfg.get('tuck', .013) * tr_ * HR.smooth01(hm - .015, hm + .03, s['P'][:, 1]))[:, None]
    n0 = C.normals(P, s['F']); mo = []; k = 0
    for i, _, B in BS:
        for v_ in B: d = np.zeros_like(P); d[act[i]] = (v_ * sc[k]).reshape(-1, 3); mo.append((d, (C.normals(P + d * .5, s['F']) - n0) * 2)); k += 1
    print('fold shapes', K)
    ct = f'{WK}{who}_cloth.jpg'; chg = charts(g)[0]; jn_ = cloth_joints(rig, g, chg); fc = dict(cfg.get('fabric', {}))
    if cfg.get('own_normal'): fc['photo'] = M.A + 'textures/' + g['mat']['normal']
    slv_ = np.isin(chg, PARTS[g['name']]['slv']); hemy = g['P'][np.isin(chg, jn_['torso']), 1].min(); cufx = np.abs(g['P'][slv_, 0]).max() if slv_.any() else 0; fc['ribs'] = [(k_, {'hem': hemy, 'cuff': cufx, 'collar': 0}[k_], w_) for k_, w_ in fc.get('ribs', [])]
    cloth_tex(TX + g['mat']['diffuse'], ct, {**cfg, 'fabric': fc}, g, chg, 2048 if os.environ.get('P2_FAST') else 4096, jn_)
    if 1: w0 = wt['idle'][0] / sc if 'idle' in wt else None
    gn = add('outfit', o.mesh('outfit', P, s['F'], s['UV'], s['W'], J, o.mat('outfit', ct, rough=1., normal=ct[:-4] + '_n.jpg', nstr=1., mr=ct[:-4] + '_r.jpg', spec=cfg.get('cloth_spec', .35), sheen=cfg.get('sheen'), two=True), n0, mo, [f'fold{k:02d}' for k in range(K)], w0))
    # clips
    old_w = G.idx['mh_body']
    for a in G.g['animations']:
        n = a['name']
        if n not in rs: continue
        c = Clip(rig, G, n); L = [(nid[b_], 'rotation', v[0], v[1]) for b_, v in c.rot.items()]
        lowest = lambda x: min(lbs(sh['P'], sh['W'], c.pose(x))[:, 1].min(), 0.)
        if cfg.get('shorts') and n == 'kneel' and c.tr:                  # knees and toes rest on the floor
            lg_i = np.where(W[:, [rig.names.index(k_) for k_ in ('shin.L', 'shin.R', 'thigh.L', 'thigh.R')]].sum(1) > .5)[0]; lw_ = np.array([min(lbs(b['P'][lg_i], W[lg_i], c.pose(x))[:, 1].min(), lbs(sh['P'], sh['W'], c.pose(x))[:, 1].min()) for x in c.tr[0]]); v_ = c.tr[1].copy(); v_[:, 1] -= np.convolve(np.pad(lw_, 2, 'edge'), np.ones(5) / 5, 'valid') / c.k; c.tr = (c.tr[0], v_) + tuple(c.tr[2:]); print('kneel lowered', lw_.min().round(3), lw_.max().round(3))
        if c.tr: q = c.place(c.tr[1]); lf = np.array([-lowest(x) if n in FLOOR else 0. for x in c.tr[0]]); lf = np.where(lf < .06, lf, .06); q[:, 1] += np.convolve(np.pad(lf, 3, 'wrap' if n in ('walk_real', 'jog_real', 'run_real', 'sprint_real') else 'edge'), np.ones(7) / 7, 'valid'); q[:, 2] -= rig.P['hips'][2] - c.z0; L.append((nid['hips'], 'translation', c.tr[0], q))
        if tail: ex0 = a.get('extras') or {}; tt_, qq_ = tail.clip(c, ex0.get('speed_mps', 0.) * c.k * c.k_speed, loops(c) and c.T < 3.5); L += [(tail.ids[i_], 'rotation', tt_, qq_[:, i_]) for i_ in range(3)]
        w = c.c.get(('mh_body', 'weights'))
        if cfg.get('shorts'):
            tf, wf = faces(cfg, n, w[0] if w is not None else None, c.T, w[1].reshape(len(w[0]), -1) if w is not None else None); w = None if wf.max() < 1e-4 else (tf, wf)
            if w is None: L += [(x, 'weights', np.array([0., c.T]), np.zeros((2, len(en)))) for x in (bn, brn, lan)]      # calm face written out, or the face of the last clip stays on
        if w is not None and np.abs(w[1]).max() > 1e-4: L += [(x, 'weights', w[0], w[1].reshape(len(w[0]), -1)) for x in (bn, brn, lan)]
        if tears:
            if n == 'act_kneel_cry':
                for k_, e_ in enumerate(L):                                     # eyes already narrowed by the face: lids turn less, or they pass the lower lid
                    if e_[1] == 'rotation' and e_[0] in [nid['lid.' + d_] for d_ in 'LR']:
                        q_ = R.from_quat(e_[3]); rs_ = q_[0]; L[k_] = (e_[0], e_[1], e_[2], (rs_ * R.from_rotvec((rs_.inv() * q_).as_rotvec() * (1 - .78 * np.interp(e_[2], w[0], w[1].reshape(len(w[0]), -1)[:, 4]))[:, None])).as_quat())
                dry_, fx_ = TE.act_tears(tears, c, w[0], w[1].reshape(len(w[0]), -1)); L.append((ts_, 'weights', w[0], np.c_[w[1].reshape(len(w[0]), -1), dry_])); q0_ = rig.P['hips'][2] * 0
                for nm_, (p_, s_) in fx_.items(): L += [(tid[nm_], 'translation', w[0], p_), (tid[nm_], 'scale', w[0], np.repeat(s_[:, None], 3, 1))]
            else: L += [(ts_, 'weights', np.array([0., c.T]), np.repeat([[0.] * len(en) + [1.]], 2, 0))] + [(i_, 'scale', np.array([0., c.T]), np.zeros((2, 3))) for i_ in tid.values()]
        L.append((gn, 'weights', rs[n]['t'], wt[n] / sc)); ex_ = dict(a.get('extras') or {}); ex_.update({k: ex_[k] * c.k * c.k_speed for k in ('speed_mps',) if k in ex_}); o.clip(n, L, ex_ or None)
    o.clip('_range', [(gn, 'weights', np.array([0., .1], 'f4'), np.concatenate([-np.ones((1, K), 'f4'), np.zeros((1, K), 'f4')]))])      # Blender takes the allowed range of every fold from the first key of each clip; without this it cuts off negative folds
    o.save(f'{WK}{who}.glb'); print('saved', os.path.getsize(f'{WK}{who}.glb') // 1024, 'KB', 'verts', len(P1), len(P))
