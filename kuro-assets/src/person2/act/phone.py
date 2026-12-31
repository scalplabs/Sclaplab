import sys; sys.path.insert(0,'/home/user/work/act')
from pose import *; import grip as GR, pickle, json
def thumb_track(H, g, path, a0, pads=('thumb',), KK=('thumb_x','thumb_y','thumb_z','thumb_2','thumb_3'), wn=.8, rest=None):
    """angles per frame so that the pads follow path (n, len(pads), 3) in phone space (z above the glass)"""
    X, c = g['X'], g['c']; lo = np.array([lim(LO, k) for k in KK], float); hi = np.array([lim(HI, k) for k in KK], float); r = np.array([(rest or a0)[k] for k in KK]); x = np.clip(np.array([a0[k] for k in KK]), lo + .1, hi - .1); out = []; prev = x.copy(); err = 0
    for i in range(len(path)):
        def f(x):
            p = H.pads({**a0, **dict(zip(KK, x))}); o = [(x - r) * .010, (x - prev) * .02]
            for q, P in zip(pads, path[i]): v = (p[q][0] - c) @ X; o += [(v - [0, 0, GR.PH[2]] - P) * 900, [max(.72 - p[q][1] @ X @ [0, 0, -1], 0) * wn * 3]]
            return np.concatenate([np.ravel(v) for v in o])
        s = least_squares(f, x, bounds=(lo, hi), x_scale=np.full(len(KK), 20.), max_nfev=25); prev = x = np.clip(s.x, lo + .05, hi - .05); out.append(x); p = H.pads({**a0, **dict(zip(KK, x))}); err = max(err, max(np.linalg.norm((p[q][0] - c) @ X - [0, 0, GR.PH[2]] - P) for q, P in zip(pads, path[i])))
    print('pad error mm', round(err * 1000, 1)); return {k: gf(v, .8) for k, v in zip(KK, np.array(out).T)}
def main(who='suit', T=12.):
    p = Person(who); HR_, HL = p.H['R'], p.H['L']; fn = f'/home/user/work/o/grip_{who}.pkl'
    g = pickle.load(open(fn, 'rb')) if os.path.exists(fn) else GR.phone(HR_); pickle.dump(g, open(fn, 'wb'))
    s = p.base('CMU_040_12', 14.9, 14.9 + T).widen(); n, t = s.n, s.t; mm = 1e-3; s.sway(keys(t, [(0, .022), (3.7, .024), (4.7, -.030), (8.9, -.026), (10.0, .020), (12, .024)]), yaw=keys(t, [(0, 2), (3.7, 2), (4.7, -4), (8.9, -3), (10, 2)]))
    # ---- thumb on the glass: (time, x, y, lift)
    K = [(0, 10, -8, 11), (.55, 7, -29, 9)]
    def swipe(a, d=.26, y0=-29, y1=0): return [(a, 6, y0, 0), (a + .07, 6, y0, 0), (a + .07 + d, 10, y1, 0), (a + .19 + d, 11, y1 + 2, 10), (a + .62 + d, 7, y0, 9)]
    K += swipe(.75) + swipe(1.85, .22) + swipe(2.95, .55, -27, -4) + [(4.6, 8, -14, 9), (4.95, 5, -17, 0), (5.03, 5, -17, 0), (5.2, 5, -16, 9), (5.33, 5, -17, 0), (5.41, 5, -17, 0), (5.65, 9, -12, 11), (6.6, 18, -20, 13), (10.2, 18, -20, 13), (10.7, 7, -29, 8)] + swipe(10.85, .3)
    k = np.array(K); from scipy.interpolate import PchipInterpolator as PI; pth = np.stack([PI(k[:, 0], k[:, j])(np.clip(t, 0, k[-1, 0])) for j in (1, 2, 3)], 1) * mm; pth[:, 2] = np.maximum(pth[:, 2], 0)
    th = thumb_track(HR_, g, pth[:, None], {**g['a']}, rest={**g['a'], 'thumb_x': 35, 'thumb_z': -25, 'thumb_2': 28, 'thumb_3': 14}); br = 1.2 * np.sin(t * 1.3) + .8 * np.sin(t * 2.9 + 1); s.hand('R', {**{q: v + (0 if q[0] == 't' else br * .35) for q, v in g['a'].items()}, **th})
    # ---- screen: the page follows the thumb while it touches, then rolls out
    on = pth[:, 2] < 1.2e-3; vy = np.gradient(pth[:, 1]) * FP; off = np.zeros(n); v = 0.
    for i in range(1, n):
        if on[i] and (t[i] < 4.4 or t[i] > 10.8): v = vy[i]
        else: v *= .93
        off[i] = off[i - 1] + v / FP
    like = 5.36
    # ---- the phone stands in front of the chest, the glass faces the eyes; the body underneath keeps shifting its weight
    ch = s.D['chest']; yaw = gf(np.unwrap(np.arctan2(ch.apply([0, 0, 1.])[:, 0], ch.apply([0, 0, 1.])[:, 2])), 12); Y = R.from_rotvec(np.outer(yaw, [0, 1., 0])); nk = np.stack([gf(s.P['neck'][:, j], 4) for j in range(3)], 1); eye = np.stack([gf(((s.P['eye.L'] + s.P['eye.R']) / 2)[:, j], 8) for j in range(3)], 1); H_ = s.rig.P['neck'][1] / 1.45
    lift = keys(t, [(0, 0), (3.6, 0), (4.6, .012), (6.2, .02), (10.2, .02), (11.2, .0)]); cw = nk + Y.apply(np.stack([-.045 + .006 * np.sin(t * .9), (-.235 * H_ + lift + .003 * np.sin(t * 2.1 + .5)), .300 * H_ + .006 * np.sin(t * .7 + 2)], 1))
    tz = np.stack([gf(pth[:, 2], 2), gf(pth[:, 1], 2)], 1); z = nrm(nrm(eye - cw) + Y.apply([-.0, 0, -.45])); up = nrm(np.array([0, 1., 0]) - dot(np.array([[0, 1., 0]]), z) * z); up = R.from_rotvec(z * np.radians(-4 + 1.5 * np.sin(t * 1.1))[:, None]).apply(up); up = R.from_rotvec(np.cross(up, z) * (gf(np.gradient(pth[:, 1]) * FP, 1.5) * .10)[:, None]).apply(up); up = nrm(up - dot(up, z) * z); Xw = np.stack([np.cross(up, z), up, z], -1)
    s.turn('chest', R.from_rotvec(Y.apply([1., 0, 0]) * np.radians(5))); wr, Dh = [], []
    D = R.from_matrix(np.einsum('nij,kj->nik', Xw, g['X'])); wr = cw + D.apply(HR_.o - g['c']); s.arm('R', wr, D, Y.apply([-.55, -1., -.25]), clav=(1.5, 2)); print('R over', round(s.over, 3), 'twist', s.twist.round())
    # ---- left hand: comes up, opens a picture with thumb and first finger, goes down again
    fp = f'/home/user/work/o/pinch_{who}.pkl'; gl = pickle.load(open(fp, 'rb')) if os.path.exists(fp) else pinch(HL); pickle.dump(gl, open(fp, 'wb')); w = keys(t, [(0, 0), (5.7, 0), (6.7, 1), (9.6, 1), (10.7, 0)]); gap = keys(t, [(0, 0), (6.95, 0), (7.6, 1), (7.75, 1), (8.0, 1), (8.45, 0), (8.6, 0), (9.2, .8), (12, .8)]); up_ = keys(t, [(0, 22), (6.75, 14), (6.95, 0), (7.6, 0), (7.72, 0), (7.86, 9), (8.3, 9), (8.55, 0), (9.2, 0), (9.45, 16), (12, 25)]) * mm
    
    hc = gl['h0'] * (1 - gap)[:, None] + gl['h1'] * gap[:, None]; Xo = R.from_rotvec(hc[:, 3:]); co = hc[:, :3] + up_[:, None] * [0, 0, 1.]     # left hand frame relative to the phone
    ang = {q: gl['a0'][q] * (1 - gap) + gl['a1'][q] * gap for q in gl['a0']}
    Dl = R.from_matrix(Xw) * Xo; wl = cw + np.einsum('nij,nj->ni', Xw, co); pre = np.outer(1 - keys(t, [(0, 0), (6.0, 0), (6.85, 1), (9.3, 1), (10.1, 0)]), [-.05, -.06, .05]); wl = wl + np.einsum('nij,nj->ni', Xw, pre); s.arm('L', wl, Dl, Y.apply([.7, -1., -.1]), w=w, clav=(2, 4)); print('L over', round(s.over, 3), 'twist', s.twist.round()); s.hand('L', ang, keys(t, [(0, 0), (5.8, 0), (6.6, 1), (9.7, 1), (10.8, 0)]))
    # ---- eyes read along with the page, a short look up, a smile at the picture
    rd = cw + np.einsum('nij,nj->ni', Xw, np.stack([.016 * np.sin(t * 5.2), .02 * np.sin(t * 1.7) + .01, np.zeros(n)], 1)); s.look(rd, 1., head=.66)
    s.morph['smile'] = keys(t, [(0, 0), (4.4, 0), (5.2, .55), (6.6, .35), (7.6, .7), (9.6, .6), (11, .1)]); s.save('phone'); s.info = dict(X=g['X'], c=g['c'], off=off, like=like, zoom=1 + .9 * gap * (t > 6.9) * (t < 9.25) + (t >= 9.25) * .72); s.cw, s.Xw = cw, Xw
    json.dump(dict(off=(off / (2 * GR.PH[1])).tolist(), like=like, zoom=s.info['zoom'].tolist(), hand='hand.R', X=g['X'].tolist(), c=g['c'].tolist()), open(f'/home/user/work/o/phone_{who}.json', 'w')); return p, s
def pinch(H, up=(-.62, -.25, .75), tg=((( .000, .033), (-.010, .012)), ((.010, .054), (-.020, -.012)))):
    """left hand over the glass, thumb and first finger closed (0) and opened (1) with one and the same place of the palm"""
    K = list(KEYS); base = {'index_1': 45, 'index_2': 35, 'index_3': 18, 'middle_1': 50, 'middle_2': 60, 'middle_3': 32, 'ring_1': 54, 'ring_2': 72, 'ring_3': 38, 'pinky_1': 54, 'pinky_2': 76, 'pinky_3': 38, 'thumb_x': 34, 'thumb_y': 14, 'thumb_z': 0, 'thumb_2': 12, 'thumb_3': 16}; m = len(K); wr_ = np.array([.05 if k[:2] in ('in', 'th') else .02 for k in K])
    g_ = GR.PH[2]; pd = H.pads(base); pi, pt = pd['index'][0], pd['thumb'][0]; mI, mT = (np.array([*(np.array(tg[0][j]) + tg[1][j]) / 2, g_]) for j in (0, 1)); fr = lambda l, u: (lambda a, q: np.stack([a, q, np.cross(a, q)], 1))(nrm(l), nrm(u - (u @ nrm(l)) * nrm(l))); R0 = fr(mI - mT, np.array(up)) @ fr(pi - pt, H.o - (pi + pt) / 2).T; w0 = (mI + mT) / 2 + R0 @ (H.o - (pi + pt) / 2); print('start wrist', w0.round(3), 'fingers', (R0 @ H.f).round(2)); r0 = np.array([base.get(k, 0.) for k in K], float)
    lo = np.array([lim(LO, k) for k in K] * 2 + [-.06] * 3 + [-.7] * 3, float); hi = np.array([lim(HI, k) for k in K] * 2 + [.06] * 3 + [.7] * 3, float); glass = GR.PH[2]
    def dec(v): return dict(zip(K, v[:m])), dict(zip(K, v[m:2 * m])), w0 + v[2 * m:2 * m + 3], R.from_rotvec(v[2 * m + 3:]).as_matrix() @ R0
    def res(v):
        a0, a1, c, Q = dec(v); L = lambda p: (p - H.o) @ Q.T + c; r = [(v[:m] - r0) * wr_, (v[m:2 * m] - r0) * wr_, (v[m:2 * m] - v[:m]) * .010, v[2 * m:2 * m + 3] * 30, v[2 * m + 3:] * 1.5, [(a[f'{f}_3'] - .5 * a[f'{f}_2']) * .04 for f in F4 for a in (a0, a1)], [min(a['index_1'] - 25, 0) * .03 for a in (a0, a1)]]
        for a, (I, Tm) in ((a0, tg[0]), (a1, tg[1])):
            pd = H.pads(a); r += [(L(pd['index'][0]) - [*I, glass]) * 900, (L(pd['thumb'][0]) - [*Tm, glass]) * 900, [max(.6 + (Q @ pd['index'][1])[2], 0) * 3, max(.45 + (Q @ pd['thumb'][1])[2], 0) * 3], np.minimum(box(L(H.verts(a)) + [0, 0, .030], GR.PH + np.array([0, 0, .030]), .002), 0) * 500, [min(L(pd[f][0])[2] - glass - .006, 0) * 150 for f in F4[1:]]]
        return np.concatenate([np.ravel(z_) for z_ in r])
    s = least_squares(res, np.r_[r0, r0, np.zeros(6)], bounds=(lo, hi), x_scale=np.r_[np.full(2 * m, 20.), np.full(3, .02), np.full(3, .3)], max_nfev=80); a0, a1, c, Q = dec(s.x); h = np.r_[c, R.from_matrix(Q).as_rotvec()]
    for a in (a0, a1): print('pinch cost', round(s.cost, 2), 'inside mm', round(box((H.verts(a) - H.o) @ Q.T + c + [0, 0, .030], GR.PH + np.array([0, 0, .030]), .002).min() * 1000, 1), {k: round(v) for k, v in a.items() if k[:2] in ('in', 'th')})
    print('moved', s.x[-6:].round(2)); return dict(a0=a0, a1=a1, h0=h, h1=h, p0=tg[0], p1=tg[1], Q=Q, c=c)
if __name__ == '__main__':
    who = sys.argv[1] if len(sys.argv) > 1 else 'suit'; p, s = main(who); store(p, f'/home/user/work/o/act_{who}.glb')
    pr = lambda i: [(*GR.boxmesh(s.Xw[i], s.cw[i], GR.PH), (.04, .04, .06))]
    import sys as _s; _s.exit()
    show(s, (.3, 3., 5.5, 7.6, 9.8, 11.5), [((0, .05, 1), 'hips', (0, .05, 0), 1.9), ((1, .1, .4), 'hips', (0, .35, .1), 1.2), ((0, .75, -.55), (0, 0, 0), (0, 0, 0), .01)][:2] , '/home/user/work/o/ph_body.png', (pr,), 260)
