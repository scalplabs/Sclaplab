import sys; sys.path.insert(0,'/home/user/work/act')
from warm import *; import pickle
CUP = dict(h=.046, r0=.0275, r1=.0385)                                 # half height, bottom and top radius of a paper cup
def cupd(p, c=CUP, add=0.):
    """signed distance to a tapered cup standing along y"""
    y = p[..., 1]; r = c['r0'] + (c['r1'] - c['r0']) * np.clip((y + c['h']) / (2 * c['h']), 0, 1); d = np.hypot(p[..., 0], p[..., 2]) - r; e = np.abs(y) - c['h']; return np.minimum(np.maximum(d, e), 0) + np.hypot(np.maximum(d, 0), np.maximum(e, 0)) - add
def cup_grip(H):
    sg = 1 if H.sd == 'R' else -1; m = len(KEYS); up = nrm(H.side + .12 * H.f); z = nrm(H.palm - (H.palm @ up) * up); X0 = np.stack([np.cross(up, z), up, z], 1); root = np.mean([H.P[f'f_{f}1.{H.sd}'] for f in F4], 0); c0 = root + z * .050 + H.f * .008 - up * .006
    g0 = {**{f'{f}_1': v for f, v in zip(F4, (30, 32, 34, 36))}, **{f'{f}_2': 42 for f in F4}, **{f'{f}_3': 24 for f in F4}, 'thumb_x': 40, 'thumb_y': 10, 'thumb_2': 10, 'thumb_3': 12}; r0 = np.array([g0.get(k, 0.) for k in KEYS], float); lo = np.array([lim(LO, k) for k in KEYS] + [-.03] * 3 + [-.4] * 3, float); hi = np.array([lim(HI, k) for k in KEYS] + [.03] * 3 + [.4] * 3, float)
    def dec(x): return dict(zip(KEYS, x)), R.from_rotvec(x[m + 3:]).as_matrix() @ X0, c0 + x[m:m + 3]
    def res(x):
        a, X, c = dec(x); L = lambda p: (p - c) @ X; V = L(H.verts(a)); o = [np.minimum(cupd(V), 0) * 800, (x[:m] - r0) * .012, x[m:m + 3] * 10, x[m + 3:] * 2]; pd = H.pads(a); A, t = H.place(a); o.append(seg(A, t, H) * 500); o.append([(a[f'{f}_3'] - .55 * a[f'{f}_2']) * .03 for f in F4])
        for f, y in zip(F4 + ('thumb',), (.016, .000, -.016, -.030, .012)): q = L(pd[f][0]); n_ = pd[f][1] @ X; rd = nrm(q * [1, 0, 1]); o += [[cupd(q) * 800, (q[1] - y) * 70, max(.75 + n_ @ rd, 0) * 2]]
        o.append([np.sort(cupd(V[H.dom == 0]))[:15].mean() * 400]); return np.concatenate([np.ravel(v) for v in o])
    from grip import seg_pen as seg
    s = least_squares(res, np.r_[r0, np.zeros(6)], bounds=(lo, hi), x_scale=np.r_[np.full(m, 20.), np.full(3, .01), np.full(3, .2)], max_nfev=60); a, X, c = dec(s.x); print('cup cost', round(s.cost, 1), 'inside mm', round(cupd((H.verts(a) - c) @ X).min() * 1000, 1), {f: round(cupd((v[0] - c) @ X) * 1000, 1) for f, v in H.pads(a).items()}); return dict(a=a, X=X, c=c)
def cupmesh(c=CUP, n=40, w=.0012):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False); prof = [(0, -c['h'] + .002), (c['r0'], -c['h'] + .002), (c['r1'], c['h'] - .002), (c['r1'] + .0016, c['h'] - .0005), (c['r1'] + .001, c['h'] + .0012), (c['r1'] - w, c['h']), (c['r1'] * .93, c['h'] - .018), (0, c['h'] - .018)]
    P = np.concatenate([np.stack([r * np.cos(t), np.full(n, y), r * np.sin(t)], 1) for r, y in prof]); F = [[k * n + i, (k + 1) * n + i, (k + 1) * n + (i + 1) % n, k * n + (i + 1) % n] for k in range(len(prof) - 1) for i in range(n)]; return P, np.array(F), np.repeat([0, 0, 0, 0, 0, 1, 1], n)
def ypose(s, sm=10): return R.from_rotvec(np.outer(gf(np.arctan2(*(s.D['chest'].apply([0, 0, 1.])[:, [0, 2]].T)), sm), [0, 1., 0]))
BF = lambda f_, m_: (lambda q_: np.stack([f_, q_, np.cross(f_, q_)], 1))(nrm(m_ - (m_ @ f_) * f_))
def Dof(H, f, palm): return BF(nrm(np.array(f, float)), nrm(np.array(palm, float))) @ BF(H.f, H.palm).T
def coffee(p, T=9.5):
    """steam, a careful sip, and the cup comes down again"""
    fn = f'/home/user/work/o/cup_{p.who}.pkl'; H = p.H['R']; g = pickle.load(open(fn, 'rb')) if os.path.exists(fn) else cup_grip(H); pickle.dump(g, open(fn, 'wb')); s = stand(p, T); t = s.t; n = s.n; s.sway(keys(t, [(0, -.022), (6.6, -.024), (8.0, .02)])); Y = ypose(s); k = p.rig.P['neck'][1] / 1.45
    lip = (p.rig.P['jaw'] * [0, 0, 0]) + mouth(p); w = keys(t, [(0, 0), (1.0, .0), (2.2, .72), (3.6, .72), (4.4, 1), (5.7, 1), (7.0, 0)]); tlt = keys(t, [(0, 0), (1.2, 0), (2.2, 6), (3.7, 6), (4.6, 34), (5.4, 40), (6.2, 4), (7.0, 0)])
    pit = keys(t, [(0, 0), (.6, 0), (1.6, 9), (3.6, 10), (4.7, -7), (5.5, -8), (6.6, 6), (7.6, 0)]); lat = Y.apply([1., 0, 0]); s.turn('neck', R.from_rotvec(lat * np.radians(pit * .5)[:, None])); s.turn('head', R.from_rotvec(lat * np.radians(pit * .5)[:, None]))
    ml = s.P['head'] + s.D['head'].apply(lip - p.rig.P['head']); up0 = Y.apply(np.array([0, 1., 0])); q = R.from_rotvec(-lat * np.radians(tlt)[:, None]); up = q.apply(up0); fw = q.apply(Y.apply([0, 0, 1.]))
    sp = Y * R.from_rotvec([0, np.radians(52), 0]); Xw = (q * sp).as_matrix(); rim = up * (CUP['h'] + .001) - fw * CUP['r1']; near = ml + s.D['head'].apply([0, -.002, .004]) - rim; low = s.P['chest'] + Y.apply(np.array([-.085, -.03, .285]) * k); cw = low * (1 - w)[:, None] + near * w[:, None] + Y.apply(np.outer(np.sin(np.pi * np.clip(w, 0, 1)), [0, -.012, .035]))
    cw = cw + np.stack([.002 * np.sin(t * 1.7), .002 * np.sin(t * 2.3), 0 * t], 1); D = R.from_matrix(Xw @ g['X'].T); wr = cw + D.apply(H.o - g['c']); s.arm('R', wr, D, Y.apply([-.75, -1., -.1]), clav=(2 + 5 * w, 3 + 3 * w)); print('cup over', round(s.over, 3), 'twist', s.twist.round()); s.hand('R', g['a'])
    s.lidp = np.zeros(n); s.look(cw + up * .05 + Y.apply([0, 0, .05]), keys(t, [(0, .15), (.9, .8), (3.6, .8), (4.2, 0), (6.4, 0), (7.4, 0)]), head=.35); jw = keys(t, [(0, 0), (2.3, 0), (2.5, 1), (3.4, 1), (3.6, 0), (4.2, 0), (4.6, 1.6), (5.4, 1.3), (5.7, 0)]); s.turn('jaw', R.from_rotvec(s.D['head'].apply([1., 0, 0]) * np.radians(2.6 * jw)[:, None])); s.morph['smile'] = keys(t, [(0, 0), (6.4, 0), (7.4, .6), (9.5, .5)]); s.cw, s.Xw, s.g = cw, Xw, g; return s.save('coffee')
def mouth(p):
    """middle of the closed lips, bind pose"""
    B = p.rig.B; e = p.rig.P['eye.L']; z = (np.abs(B[:, 0]) < .008) & (np.abs(B[:, 1] - (e[1] - .075)) < .02); i = np.where(z)[0]; return np.array([0, B[i, 1].mean(), B[i, 2].max()])
def count(p, T=8.2):
    """folds the fingers one after the other while he explains, then opens the whole hand"""
    s = stand(p, T); t = s.t; n = s.n; H = p.H['R']; s.sway(keys(t, [(0, .02), (3.4, .02), (4.4, -.022), (8, -.02)])); Y = ypose(s); k = p.rig.P['neck'][1] / 1.45; w = keys(t, [(0, 0), (.1, 0), (1.0, 1), (7.3, 1), (8.2, .35)]); st = dict(zip(('thumb', 'index', 'middle', 'ring', 'pinky'), 1.45 + .72 * np.arange(5))); f = {q: keys(t, [(0, 0), (x, 0), (x + .30, 1), (5.75 + .06 * i, 1), (6.05 + .06 * i, 0)]) for i, (q, x) in enumerate(st.items())}
    op = mix(REST, FAN, .75); a = {q: op.get(q, 0.) * (1 - f[q.split('_')[0]]) + FIST.get(q, 0.) * f[q.split('_')[0]] for q in KEYS}
    for x, y, c in (('index', 'middle', .22), ('middle', 'ring', .30), ('ring', 'pinky', .42)): a[y + '_1'] = a[y + '_1'] + c * 40 * f[x] * (1 - f[y]); a[y + '_2'] = a[y + '_2'] + c * 40 * f[x] * (1 - f[y])                # neighbours are pulled along a little
    beat = sum(np.exp(-((t - x - .26) / .11) ** 2) for x in st.values()); out = keys(t, [(0, 0), (5.7, 0), (6.15, 1), (7.3, 1), (8.2, 0)])
    c = s.P['chest'] + Y.apply(np.stack([-(.150 + .06 * out) * k, (.060 - .018 * beat - .02 * out) * k + .003 * np.sin(t * 2), (.275 + .05 * out) * k], 1)); D0, D1 = R.from_matrix(Dof(H, (.10, .93, .22), (.42, .05, -1))), R.from_matrix(Dof(H, (-.45, .60, .62), (.35, .75, -.25))); D = Y * slerp(R.from_quat(np.tile(D0.as_quat(), (n, 1))), R.from_quat(np.tile(D1.as_quat(), (n, 1))), out) ; D = R.from_rotvec(Y.apply([1., 0, 0]) * np.radians(9 * beat)[:, None]) * D
    s.arm('R', c, D, Y.apply([-.6, -1., -.2]), w=w, clav=(3, 4)); print('count over', round(s.over, 3), 'twist', s.twist.round()); s.hand('R', a, keys(t, [(0, 0), (.1, 0), (.8, 1), (7.4, 1), (8.2, .4)]))
    hp = s.P['f_middle1.R']; far = s.P['head'] + Y.apply([.25, -.05, 2.]); v = keys(t, [(0, 0), (.9, .0), (1.4, 1), (2.6, 1), (3.0, 0), (3.5, 0), (3.9, 1), (5.2, 1), (5.7, 0)])[:, None]; s.look(far * (1 - v) + hp * v, .95, head=.6); s.turn('head', R.from_rotvec(Y.apply([1., 0, 0]) * np.radians(4.5 * beat)[:, None])); speak(s, [(1.2, 5.2), (5.8, 7.4)], 4); s.morph['smile'] = keys(t, [(0, .1), (5.6, .1), (6.2, .6), (8, .5)]); return s.save('count')
def speak(s, spans, seed):
    r = np.random.default_rng(seed); t = s.t; o = np.zeros(s.n)
    for a, b in spans:
        x = a
        while x < b: d = r.uniform(.13, .22); o += r.uniform(.35, 1.) * np.exp(-((t - x) / (d * .42)) ** 2); x += d * (1.15 if r.random() < .85 else 2.4)
    s.turn('jaw', R.from_rotvec(s.D['head'].apply([1., 0, 0]) * np.radians(np.minimum(o, 1.2) * 6.5)[:, None])); return s
def rps(p, T=7.2):
    """scissors, rock, paper: the fist swings back and is thrown, the fingers open on the beat"""
    s = stand(p, T); t = s.t; n = s.n; H = p.H['R']; Y = ypose(s); k = p.rig.P['neck'][1] / 1.45; SC = mix(FIST, FAN, 0); SC.update(index_1=6, index_2=6, index_3=3, index_s=11, middle_1=4, middle_2=6, middle_3=3, middle_s=-9, thumb_x=42, thumb_y=30, thumb_2=44, thumb_3=40); FI = fist_thumb(H, FIST); SC = fist_thumb(H, SC, ('ring', 'middle'), (.9, .1)); PA = mix(FAN, REST, .15); PA.update(index_s=4, middle_s=1, ring_s=-3, pinky_s=-6)
    hit = (1.55, 3.15, 4.75); a = {q: np.full(n, float(FI.get(q, 0.))) for q in KEYS}
    for x, P_ in zip(hit, (SC, FI, PA)): w_ = keys(t, [(0, 0), (x - .16, 0), (x + .02, 1), (x + .85, 1), (x + 1.08, 0)] if x < 4 else [(0, 0), (x - .16, 0), (x + .02, 1), (T, 1)]); a = {q: a[q] * (1 - w_) + P_.get(q, 0.) * w_ for q in KEYS}
    u = keys(t, [(0, 0), (.45, 0)] + [y for x in hit for y in ((x - .30, 1), (x, -.12), (x + .12, 0), (x + .80, 0))]); w = keys(t, [(0, 0), (.6, 1), (T, 1)]); kd = 1 + .0 * u; c = s.P['chest'] + Y.apply(np.stack([-(.135 + .05 * u) * k, (-.02 + .235 * u) * k, (.335 - .235 * np.clip(u, 0, 1)) * k], 1)); D0, D1 = R.from_matrix(Dof(H, (.12, .18, 1.), (1., -.30, -.05))), R.from_matrix(Dof(H, (.05, .98, -.12), (.9, .0, -.35))); D1b = R.from_matrix(Dof(H, (.12, .10, 1.), (.25, -1., .1))); fl = lambda q: R.from_quat(np.tile(q.as_quat(), (n, 1)))
    dn = slerp(fl(D0), fl(D1b), keys(t, [(0, 0), (4.55, 0), (4.8, 1), (T, 1)])); D = Y * slerp(dn, fl(D1), np.clip(u, 0, 1)); s.sway(.018 * np.sin(t * 2 * np.pi / 3.2)); by = -.030 * k * np.clip(gf(-np.gradient(u) * 8, 2), 0, 1) ; ft = {d: s.P['foot.' + d].copy() for d in 'LR'}; F_ = {d: s.D['foot.' + d] for d in 'LR'}; s.root = s.root + np.outer(by, [0, 1, 0]); s.fk(); s.legs(ft, F_); s.turn('chest', R.from_rotvec(Y.apply([0, 1., 0]) * np.radians(-9 * u)[:, None])); c = c + np.outer(by, [0, 1, 0])
    s.arm('R', c, D, Y.apply([-.7, -1., -.35]), w=w, clav=(3 + 6 * np.clip(u, 0, 1), 4 - 6 * np.clip(u, 0, 1))); print('rps over', round(s.over, 3), 'twist', s.twist.round()); s.hand('R', a, keys(t, [(0, 0), (.4, 1), (T, 1)])); s.hand('L', FIST, keys(t, [(0, 0), (.4, .75), (T, .75)]))
    s.look(s.P['head'] + Y.apply([.02, -.12, 1.2]), .9, head=.7); s.turn('head', R.from_rotvec(Y.apply([1., 0, 0]) * np.radians(6 * np.clip(-np.gradient(u) * 8, 0, 1))[:, None])); s.morph['smile'] = keys(t, [(0, .35), (4.6, .35), (5.0, 1), (T, .9)]); s.morph['surprised'] = keys(t, [(0, 0), (4.6, 0), (4.9, .5), (5.6, 0)]); speak(s, [(1.2, 1.55), (2.8, 3.15), (4.45, 4.8)], 2); return s.save('rps')
WHO = dict(security_guard=coffee, science_teacher=count, kid_boy=rps)
if __name__ == '__main__':
    from PIL import Image; L = []
    for who in sys.argv[1:]:
        p = Person(who); s = WHO[who](p); store(p, f'/home/user/work/o/act_{who}.glb')
        if os.environ.get('NOSHOW'): continue
        ts = np.linspace(.12, .9, 6) * s.t[-1]; pr = ()
        if who == 'security_guard': P_, F_, _ = cupmesh(); pr = (lambda i: [(P_ @ s.Xw[i].T + s.cw[i], F_, (.95, .95, .95))],); ts = np.array([.5, 2.6, 4.2, 5.2, 6.4, 8.5]); pickle.dump(dict(X=s.g['X'], c=s.g['c']), open('/home/user/work/o/cup_at.pkl', 'wb'))
        if who == 'science_teacher': ts = np.array([1.3, 2.0, 2.7, 3.5, 4.9, 6.6])
        if who == 'kid_boy': ts = np.array([.3, 1.25, 1.7, 2.85, 3.3, 5.0])
        k = p.rig.P['neck'][1] / 1.45; show(s, ts, [((.25, .05, 1), 'hips', (0, -.02, 0), 2.0 * k), ((.5, .2, 1), 'chest', (0, .1 * k, .15 * k), .75 * k), ((-1, .15, .35), 'chest', (0, .1 * k, .1 * k), .85 * k)], '/tmp/m.png', pr, 260, 6); b = Image.open('/tmp/m.png'); q = Image.new('RGB', (780 * 2, 780)); [q.paste(b.crop((0, 260 * i, 780, 260 * i + 260)), (780 * (i // 3), 260 * (i % 3))) for i in range(6)]; q.save(f'/home/user/work/o/m_{who}.png'); print(who, 'done')
