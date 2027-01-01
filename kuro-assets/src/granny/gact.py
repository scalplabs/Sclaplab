"""Her eight clips. Sitting clips stand in the scooter's own frame: origin = scooter origin, floor at 0, +z forward, +x her left."""
from gwear import *
import mocap_retarget
from pose import Act, keys, slerp, gf, rv, ease, MR, FP, dot
from hand import *
from person import Clip, relax_hands, Glb
from rig2 import OLD
import pickle
GLBC = '/home/user/work/o/b7.glb'
SEAT = dict(top=.635, x=.25, z0=-.45, z1=-.10, back=-.48, tilt=14., floor=.195)
GRIP = dict(c=(.225, .955, .07), ax=(-.77, .04, .64), r=.017)                 # her left handle: centre and direction from the outer end inwards/forwards (right one mirrored)
FOOTZ, FOOTX = .050, .100
HUNCH = dict(hips=2., spine=8., chest=13., neck=-3., head=-10.)
REST = {**{f'{f}_1': v for f, v in zip(F4, (18, 22, 25, 28))}, **{f'{f}_2': v for f, v in zip(F4, (30, 34, 36, 38))}, **{f'{f}_3': v for f, v in zip(F4, (16, 18, 19, 20))}, 'thumb_x': 12, 'thumb_y': 8, 'thumb_2': 14, 'thumb_3': 18}
FISTA = {**{f'{f}_1': 78 for f in F4}, **{f'{f}_2': 98 for f in F4}, **{f'{f}_3': 52 for f in F4}, 'thumb_x': 40, 'thumb_y': -8, 'thumb_z': -15, 'thumb_2': 42, 'thumb_3': 50}
def cyl_grip(H, r, tilt=12., L=.055, seed=None):
    """closes the hand round a bar of radius r. bar frame: y along the bar towards the thumb side. -> angles, frame X (columns), centre c in hand bind space"""
    root = np.mean([H.P[f'f_{f}1.{H.sd}'] for f in F4], 0); t = np.radians(tilt); y0 = nrm(H.side * np.cos(t) + H.f * np.sin(t)); z0 = nrm(H.palm - (H.palm @ y0) * y0); X0 = np.stack([np.cross(y0, z0), y0, z0], 1); c0 = root + H.palm * (r + .013) - H.f * .004; m = len(KEYS)
    g0 = {**{f'{f}_1': 62 for f in F4}, **{f'{f}_2': 62 for f in F4}, **{f'{f}_3': 38 for f in F4}, 'thumb_x': 42, 'thumb_y': 0, 'thumb_2': 28, 'thumb_3': 34}; r0 = np.array([g0.get(k, 0.) for k in KEYS], float); lo = np.array([lim(LO, k) for k in KEYS] + [-.02] * 3 + [-.35] * 3, float); hi = np.array([lim(HI, k) for k in KEYS] + [.02] * 3 + [.35] * 3, float); sel = np.arange(0, len(H.V), 2); dom = H.dom[sel]
    dec = lambda x: (dict(zip(KEYS, x)), R.from_rotvec(x[m + 3:]).as_matrix() @ X0, c0 + x[m:m + 3]); rd = lambda q: np.hypot(q[..., 0], q[..., 2]) - r
    def res(x):
        a, X, c = dec(x); V = (H.verts(a, sel) - c) @ X; d = rd(V); o = [np.minimum(d, 0) * 650, (x[:m] - r0) * .010, x[m:m + 3] * 15, x[m + 3:] * 2.]; pd = H.pads(a)
        for k, f in enumerate(F4 + ('thumb',)): q = (pd[f][0] - c) @ X; n_ = pd[f][1] @ X; e = nrm(q * [1, 0, 1]); o += [[rd(q) * 700, max(.8 + n_ @ e, 0) * 3]]
        for f in F4:
            for k in (1, 2): j = H.bn.index(f'f_{f}{k}.{H.sd}'); i = dom == j; o.append([np.sort(d[i])[:5].mean() * 260])
        o.append([np.sort(d[dom == 0])[:12].mean() * 350]); o.append([(a[f'{f}_3'] - .55 * a[f'{f}_2']) * .03 for f in F4]); return np.concatenate([np.ravel(v) for v in o])
    s = least_squares(res, np.r_[r0, np.zeros(6)], bounds=(lo, hi), x_scale=np.r_[np.full(m, 20.), np.full(3, .01), np.full(3, .2)], max_nfev=40); a, X, c = dec(s.x); V = (H.verts(a) - c) @ X; print(H.sd, 'grip r', r, 'cost', round(s.cost, 1), 'deepest mm', round(rd(V).min() * 1000, 1), 'pads mm', {f: round(float(rd((v[0] - c) @ X)) * 1000, 1) for f, v in H.pads(a).items()}); return dict(a=a, X=X, c=c)
def eu(ax, a, degrees=True): return R.from_rotvec(np.multiply.outer(np.radians(a), np.eye(3)['xyz'.index(ax)]))
class Gran:
    def __init__(s):
        s.V, s.sc, s.fl, s.rig, s.W = bare(); s.G = Glb(GLBC); s.rig.gait = None; relax_hands(s.rig, Clip(s.rig, s.G, 'walk_real'), 0.); s.old = MR.Rig(Glb(OLD)); s.H = {d: Hand(s.rig.names, s.rig.P, s.rig.T, s.rig.B, s.W, d) for d in 'LR'}; f = WK + 'grips.pkl'; k = (GRIP['r'], .0125, 'v2')
        if os.path.exists(f) and pickle.load(open(f, 'rb'))[0] == k: s.g = pickle.load(open(f, 'rb'))[1]
        else: s.g = {('bar', d): cyl_grip(s.H[d], GRIP['r'], 6.) for d in 'LR'}; s.g['cane', 'R'] = cyl_grip(s.H['R'], .0125, 24.); pickle.dump((k, s.g), open(f, 'wb'))
        b = M.base_mesh(s.rig.B); k = b['regions'] != 255; s.low = np.where(k & (part(s.rig, s.W, lambda n: n in ('hips', 'thigh')) > .8))[0]; s.sh = shoes(s.rig, s.W)
class A(Act):
    def __init__(s, per, clip, T, static=True, n=None):
        s.p, s.rig = per, per.rig; s.T = T; s.n = n or int(round(T * FP)) + 1; s.t = np.linspace(0, T, s.n); c = Clip(per.rig, per.G, clip) if isinstance(clip, str) else clip; src = np.zeros(s.n) if static else s.t / T * c.T; q = {n_: R.from_quat([c.quat(n_, x) for x in src]) for n_ in s.rig.names}; s.root = np.array([c.hips(x) for x in src]); W_ = {}; s.D = {}; s.morph = {}; s.lidp = np.zeros(s.n); s.cane = None
        for n_ in s.rig.names: p = s.rig.par[n_]; W_[n_] = W_[p] * q[n_] if p else q[n_]; s.D[n_] = W_[n_] * s.rig.W[n_].inv()
        s.rel = {n_: (s.D[s.rig.par[n_]].inv() * s.D[n_] if s.rig.par[n_] else s.D[n_]) for n_ in s.rig.names}; s.fk()
    def bend(s, **k):
        """extra forward bend of trunk bones, degrees (world x)"""
        for n, a in k.items(): s.turn(n, R.from_rotvec(np.outer(np.radians(np.broadcast_to(a, s.n)), [1., 0, 0])))
        return s
    def per_(s, f, ph=0.): return np.sin(2 * np.pi * (s.t / s.T * f + ph))
    def jaw(s, deg): return s.turn('jaw', R.from_rotvec(s.D['head'].apply([1., 0, 0]) * np.radians(np.broadcast_to(deg, s.n))[:, None]))
    def lids(s, seed=1, loop=True):
        """blinks; a looping clip has none across its ends"""
        r = np.random.default_rng(seed); o = np.zeros(s.n); x = r.uniform(.8, 1.6)
        while x < s.T - .5: o = np.maximum(o, np.interp(s.t, [x, x + .07, x + .12, x + .26], [0, 1, 1, 0])); x += r.uniform(1.7, 3.4)
        s.blink = o; return s
    def out(s, name, speed=None):
        rg = s.rig; W_ = {n: s.D[n] * rg.W[n] for n in rg.names}; q = {n: (W_[rg.par[n]].inv() * W_[n] if rg.par[n] else W_[n]).as_quat() for n in rg.names}; c0 = Clip(rg, s.p.G, 'idle'); g = s.p.old.g; 
        for d in 'LR':
            full = MR.Glb.clip(g, 'blink')[('lid.' + d, 'rotation')][1]; op = R.from_quat(full[0]); mx = max(((op.inv() * R.from_quat(x)).as_rotvec() for x in full), key=np.linalg.norm); nar = 1 - .45 * sum(s.morph.get(k, 0 * s.t) * w for k, w in (('crying', .9), ('smile', .6), ('flinch', 1.), ('angry', .25))); k = np.maximum(s.blink * .86, np.clip(s.lidp, 0, .5)) * nar; q['lid.' + d] = (R.from_quat(c0.quat('lid.' + d, 0.)) * R.from_rotvec(np.outer(k, mx))).as_quat()
        mo = np.stack([np.clip(s.morph.get(k, 0 * s.t), 0, 1) for k in NAMES], 1); Mx = []
        for i in range(s.n): Mx.append(rg.matrices({n: q[n][i] for n in rg.names}, s.root[i]))
        r = dict(name=name, t=s.t, q=q, root=s.root.copy(), mo=mo, M=np.array(Mx), cane=s.cane, speed=speed); loop = np.abs(r['M'][0] - r['M'][-1]).max(); print(name, 'T', round(s.T, 2), 'n', s.n, 'loop gap', round(float(loop), 4)); pickle.dump(r, open(f'{WK}act_{name}.pkl', 'wb')); return r
def hands_to(s, d, kind, Xw, cw, pole, w=None, clav=None):
    g = s.p.g[kind, d]; H = s.p.H[d]; n = s.n; Xw = np.broadcast_to(Xw, (n, 3, 3)); cw = np.broadcast_to(cw, (n, 3)); D = R.from_matrix(Xw @ g['X'].T); wr = cw + D.apply(H.o - g['c']); s.arm(d, wr, D, pole, w=w, clav=clav); return s
def bar_frame(d, roll):
    """bar y axis points to the thumb side; roll turns the hand round the bar"""
    sg = 1 if d == 'L' else -1; y = nrm(np.array(GRIP['ax']) * [sg, 1, 1]); z0 = nrm(np.array([0, -1., 0]) - y * -y[1]); z = R.from_rotvec(y * np.radians(roll) * sg).apply(z0); return np.stack([np.cross(y, z), y, z], 1), np.array(GRIP['c']) * [sg, 1, 1]
ROLL = -28.
def hold(s, d, w=None, cl=(2, 6)):
    X, c = bar_frame(d, ROLL); sg = 1 if d == 'L' else -1; hands_to(s, d, 'bar', X, c, [sg * .8, -.75, -.45], w, cl)
    return s
def fingers(s, d, a, b=None, w=None):
    s.hand(d, a if b is None else {k: a.get(k, 0.) * (1 - w) + b.get(k, 0.) * w for k in KEYS}); return s
def seated(p, T):
    s = A(p, 'idle', T); rg = p.rig
    for d, sg in (('L', 1), ('R', -1)): s.setD('foot.' + d, eu('y', np.full(s.n, sg * 5.), degrees=True) * eu('y', np.full(s.n, -np.degrees(np.arctan2(*(rg.P['toe.' + d] - rg.P['foot.' + d])[[0, 2]]))), degrees=True))
    F = {d: s.D['foot.' + d] for d in 'LR'}; s.setD('hips', eu('x', np.full(s.n, -6.), degrees=True)); s.root = np.broadcast_to(np.array([0., .72, -.345]), (s.n, 3)).copy(); s.fk(); tg = {}
    for d, sg in (('L', 1), ('R', -1)): a = (rg.P['foot.' + d] * [0, 1, 0]); tg[d] = np.broadcast_to(np.array([sg * FOOTX, SEAT['floor'] + a[1], FOOTZ - .055]), (s.n, 3))
    for d in 'LR': s.turn('thigh.' + d, eu('x', np.full(s.n, -80.), degrees=True)); s.turn('shin.' + d, eu('x', np.full(s.n, 70.), degrees=True))
    for _ in range(4):
        s.legs(tg, F); M0 = s.mats(0); lowest = np.sort(lbs(rg.B[p.low], p.W[p.low], M0)[:, 1])[:12].mean(); s.root[:, 1] += SEAT['top'] - .010 - lowest; s.fk()
    s.legs(tg, F); [s.setD('toe.' + d, F[d]) for d in 'LR']; s.fk(); s.tg, s.F = tg, F; s.bend(spine=8., chest=15., neck=-2., head=-10.); return s
def face_of(s): return s.D['chest'].apply([0, 0, 1.])
def talk(t, on, seed=3, rate=4.6):
    r = np.random.default_rng(seed); k = np.arange(0, t[-1] + 1, 1 / rate); v = r.uniform(.35, 1., len(k)) * (r.random(len(k)) > .12); c = k + r.normal(0, .03, len(k)); return np.clip(sum(a * np.exp(-((t - x) / .070) ** 2) for a, x in zip(v, c)), 0, 1.1) * on
def eyes_at(s, tgt, w=1., head=.55): s.look(np.broadcast_to(np.asarray(tgt, float), (s.n, 3)) if np.ndim(tgt) == 1 else tgt, w, head=head); return s
def sit_idle(p, T=6.):
    s = seated(p, T); br = s.per_(2); s.bend(chest=.9 * br, neck=-.5 * br, head=.5 * s.per_(1, .2)); s.turn('shoulder.L', R.from_rotvec(np.outer(np.radians(.8 * br), [0, 0, 1.]))); s.turn('shoulder.R', R.from_rotvec(np.outer(np.radians(-.8 * br), [0, 0, 1.])))
    yaw = 7 * np.sin(2 * np.pi * s.t / T) + 3 * s.per_(2, .1); D = s.D['head'] * eu('y', yaw, degrees=True); e = s.P['eye.L'] * .5 + s.P['eye.R'] * .5; s.look(e + eu('y', yaw, degrees=True).apply([0, -.10, 2.]), 1., head=.8, sm=.01); [hold(s, d) for d in 'LR']; [s.hand(d, p.g['bar', d]['a']) for d in 'LR']; m = np.exp(-((s.t - 3.6) / .8) ** 2) * np.sin(s.t * 11) ** 2; s.jaw(1.6 * m); s.morph['sad'] = .10 + 0 * s.t; s.morph['angry'] = 0 * s.t + .05; s.lids(3); return s.out('sit_idle')
def sit_drive(p, T=8.):
    s = seated(p, T); t = s.t; r = np.random.default_rng(5); bump = sum(a * s.per_(f, q) for f, a, q in ((27, .0012, .1), (41, .0009, .5), (62, .0006, .8), (9, .0014, .3))); s.root[:, 1] += bump; s.fk(); s.legs(s.tg, s.F); sw = s.per_(3, .2); s.turn('spine', R.from_rotvec(np.outer(np.radians(1.3 * sw), [0, 0, 1.]))); s.bend(spine=3 + 60 * bump, chest=2 + 120 * bump, neck=-120 * bump)
    side = keys(t, [(0, 0), (1.4, 0), (2.05, 1), (2.9, 1), (3.5, 0), (4.9, 0), (5.5, -1), (6.3, -1), (6.9, 0), (8, 0)]); dip = np.exp(-((t - 4.2) / .4) ** 2); e = (s.P['eye.L'] + s.P['eye.R']) / 2; yw = 52 * side + 2 * s.per_(2, .3); s.turn('chest', R.from_rotvec(np.outer(np.radians(7 * side), [0, 1., 0]))); s.look(e + eu('y', yw, degrees=True).apply([0, -.12, 1.]) * 2 - np.outer(.25 * dip, [0, 1, 0]), 1., head=.78, sm=4); [hold(s, d, cl=(2, 8)) for d in 'LR']; [s.hand(d, p.g['bar', d]['a']) for d in 'LR']
    s.morph['angry'] = .20 + .18 * np.abs(side); s.jaw(.8 * np.abs(s.per_(41, .2)) * (1 - np.abs(side))); s.lids(8); return s.out('sit_drive')
POINT = {**FISTA, 'index_1': 4, 'index_2': 6, 'index_3': 3, 'index_s': 0, 'thumb_x': 42, 'thumb_2': 44, 'thumb_3': 46}
def pointing(s, sh_bone, jabs, w, up=.02, yaw=-10., pole=(-.6, -1., -.15)):
    """right arm stretched at somebody in front, jabbing"""
    t, rg, H = s.t, s.rig, s.p.H['R']; J = sum(np.exp(-((t - x) / .080) ** 2) for x in jabs); J2 = gf(sum(np.exp(-((t - x - .05) / .11) ** 2) for x in jabs), 1); return J, J2
def aim(s, d, J, w, yaw, up, pole, clav):
    rg, H = s.rig, s.p.H[d]; l = sum(np.linalg.norm(rg.P[a + '.' + d] - rg.P[b + '.' + d]) for a, b in (('forearm', 'upper_arm'), ('hand', 'forearm'))); dr = eu('y', np.broadcast_to(yaw, s.n), degrees=True).apply(nrm(np.stack([0 * s.t, np.broadcast_to(up, s.n), 0 * s.t + 1], 1))); sh = s.P['upper_arm.' + d]; ext = .80 + .15 * J; wr = sh + dr * (l * ext)[:, None] + np.outer(.04 * (1 - J), [0, 1., 0]); fwd = dr + np.outer(-.10 + .16 * J, [0, 1., 0]); palm = np.cross(dr, [0, 1., 0]) * (-1 if d == 'R' else 1) * .55 + np.array([0, -.84, 0]); D = R.from_matrix(np.stack([Dof(H, a, b) for a, b in zip(fwd, palm)])); s.arm(d, wr, D, pole, w=w, clav=clav)
def Dof(H, f, palm):
    B = lambda f_, m_: (lambda q_: np.stack([f_, q_, np.cross(f_, q_)], 1))(nrm(m_ - (m_ @ f_) * f_)); return B(nrm(np.array(f, float)), nrm(np.array(palm, float))) @ B(H.f, H.palm).T
def rage(s, t0, t1, seed, jabs=(), shake=None, base=.08):
    """shouting face: anger, jaw in syllables, head thrown forward with each jab"""
    t = s.t; on = keys(t, [(0, 0), (t0, 0), (t0 + .2, 1), (t1 - .25, 1), (t1, 0), (s.T, 0)]); sp = talk(t, on, seed); L = s.D['chest'].apply([1., 0, 0]); J2 = sum(np.exp(-((t - x - .04) / .12) ** 2) for x in jabs) if len(jabs) else 0 * t; s.turn('neck', R.from_rotvec(L * np.radians(5 * J2 + 1.5 * sp)[:, None])); s.turn('head', R.from_rotvec(L * np.radians(3.5 * J2 - 2.5 * sp)[:, None]))
    if shake: k = keys(t, [(0, 0), (shake[0], 0), (shake[0] + .2, 1), (shake[1] - .2, 1), (shake[1], 0), (s.T, 0)]); s.turn('head', R.from_rotvec(np.outer(np.radians(7 * k * np.sin(t * 13)), [0, 1., 0])))
    s.jaw(2.5 * on + 15 * sp); a = keys(t, [(0, base), (max(t0 - .25, .05), base), (t0 + .15, 1), (t1 + .15, 1), (s.T, base)]); s.morph['angry'] = a * (.90 + .10 * np.clip(sp, 0, 1)); return sp
def sit_point_shout(p, T=5.):
    s = seated(p, T); t = s.t; jabs = (.95, 1.5, 2.05, 3.05, 3.55); w = keys(t, [(0, 0), (.15, 0), (.75, 1), (3.95, 1), (4.7, 0), (5, 0)]); J, J2 = pointing(s, None, jabs, w); s.bend(spine=5 * w + 3 * J2, chest=3 * w + 2.5 * J2); s.turn('chest', R.from_rotvec(np.outer(np.radians(9 * w + 4 * J2), [0, 1., 0]))); e = (s.P['eye.L'] + s.P['eye.R']) / 2; s.look(e + np.array([.10, .12, 2.]), 1., head=.8); sp = rage(s, .6, 4.1, 11, jabs, (2.35, 2.95), .05); hold(s, 'L', cl=(2, 8)); s.hand('L', p.g['bar', 'L']['a']); hold(s, 'R'); aim(s, 'R', J, w, 2. + 5 * np.sin(t * 2), .03, [-.75, -.9, -.2], (4 * w + 2 * J, 6 + 8 * w + 5 * J)); print('reach over', round(s.over, 3)); fw = keys(t, [(0, 0), (.15, 0), (.45, 1), (4.2, 1), (4.62, 0), (5, 0)]); fingers(s, 'R', p.g['bar', 'R']['a'], POINT, fw); s.morph['sad'] = (.10 + 0 * t) * (1 - w); s.lids(21); return s.out('sit_point_shout')
def cane_path(s, T, hits, seat):
    """hand height, and direction of the cane (towards its tip), for threatening swings in front and to her right"""
    t = s.t; ks = [(0, 0.)]; 
    for h in hits: ks += [(h - .55, -.0), (h - .22, -1.), (h, 1.), (h + .22, .82)]
    ks += [(hits[-1] + .9, 0.), (T, 0.)]; u = np.zeros(len(t)); ks = sorted(ks); k_ = np.array(ks); u = np.interp(t, k_[:, 0], k_[:, 1]); u = gf(u, 1.6, mode='nearest'); sh = s.P['chest'] + s.D['chest'].apply([0, .10, 0]); base = np.array([-.20, .13, .20]); up = np.clip(-u, 0, 1)[:, None]; dn = np.clip(u, 0, 1)[:, None]; h = s.P['upper_arm.R']; pos = h + np.array([-.06, .03, .235]) * (1 - up - dn) + np.array([-.085, .215, .055]) * up + np.array([-.045, .055, .330]) * dn
    el = np.interp(u, [-1, 0, 1], [128., 74., 4.]); az = np.interp(u, [-1, 0, 1], [-20., -14., -8.]); rattle = np.exp(-((t - (hits[-1] + 1.35)) / .42) ** 2) * 9 * np.sin(t * 24); el = el + rattle; e, a = np.radians(el), np.radians(az); tip = np.stack([np.sin(a) * np.cos(e) - .10, np.sin(e), np.cos(a) * np.cos(e)], 1); return pos, nrm(tip), u
def cane_hold(s, pos, tip, pole, clav, w=None):
    """fist round the shaft, tip on the thumb side; knuckles lead the swing"""
    lead = nrm(np.stack([0 * s.t - .12, np.full(s.n, -1.), 0 * s.t], 1)); back = nrm(np.cross(tip, np.array([1., 0, .1]))); z = nrm(-(back - dot(back, tip) * tip)); inward = nrm(np.array([1., .0, -.15]) - dot(np.broadcast_to([1., .0, -.15], tip.shape), tip) * tip); z = nrm(.80 * inward + .6 * z * 0 + .45 * nrm(np.cross(inward, tip)) * 0 + 0 * z + .55 * z); X = np.stack([np.cross(tip, z), tip, z], -1); hands_to(s, 'R', 'cane', X, pos, pole, w, clav); s.hand('R', s.p.g['cane', 'R']['a']); s.cane = True
def sit_cane_swing(p, T=4.5):
    s = seated(p, T); hits = (1.05, 2.15); t = s.t; pos, tip, u = cane_path(s, T, hits, True); up, dn = np.clip(-u, 0, 1), np.clip(u, 0, 1); s.bend(spine=3 - 5 * up + 6 * dn, chest=2 - 6 * up + 5 * dn); s.turn('chest', R.from_rotvec(np.outer(np.radians(-10 * up + 9 * dn), [0, 1., 0]))); e = (s.P['eye.L'] + s.P['eye.R']) / 2; s.look(e + np.array([.0, .10, 2.]), 1., head=.8); sp = rage(s, .35, 3.6, 31, hits, base=.55); pos, tip, u = cane_path(s, T, hits, True); cane_hold(s, pos, tip, [-1., -.55, -.15], (6 + 12 * up + 2 * dn, 2 + 8 * dn)); print('cane over', round(s.over, 3), 'twist', s.twist.round()); hold(s, 'L', cl=(2, 8)); s.hand('L', p.g['bar', 'L']['a']); s.lids(5); return s.out('sit_cane_swing')
# ---- standing
def standing(p, T):
    s = A(p, 'idle', T); rg = p.rig; tg = {d: s.P['foot.' + d].copy() for d in 'LR'}; F = {d: eu('y', np.full(s.n, (11. if d == 'L' else -11.) - np.degrees(np.arctan2(*(rg.P['toe.' + d] - rg.P['foot.' + d])[[0, 2]]))), degrees=True) for d in 'LR'}; 
    for d, sg in (('L', 1), ('R', -1)): tg[d][:] = [sg * .088, rg.P['foot.' + d][1], rg.P['hips'][2] - .012]
    s.root[:] = [0, rg.P['hips'][1] - .030, rg.P['hips'][2] - .012]; s.setD('hips', R.identity(s.n)); s.fk(); s.legs(tg, F); [s.setD('toe.' + d, F[d]) for d in 'LR']; s.fk(); s.bend(hips=3.); s.legs(tg, F); [s.setD('toe.' + d, F[d]) for d in 'LR']; s.fk(); s.tg, s.F = tg, F; s.bend(**{k: v for k, v in HUNCH.items() if k != 'hips'}); return s
def shift(s, x=0., z=0., y=0.): s.root = s.root + np.stack([np.broadcast_to(x, s.n), np.broadcast_to(y, s.n), np.broadcast_to(z, s.n)], 1); s.fk(); s.legs(s.tg, s.F); [s.setD('toe.' + d, s.F[d]) for d in 'LR']; s.fk(); return s
def hang(s, d, a=0., out_=0.):
    """arm hangs from the bent shoulders"""
    sg = 1 if d == 'L' else -1; sh = s.P['upper_arm.' + d]; rg = s.rig; l = sum(np.linalg.norm(rg.P[a_ + '.' + d] - rg.P[b_ + '.' + d]) for a_, b_ in (('forearm', 'upper_arm'), ('hand', 'forearm'))); a = np.broadcast_to(a, s.n); wr = sh + np.stack([0 * s.t + sg * (.075 + out_), -l * .955 * np.cos(np.radians(a)), .035 + l * np.sin(np.radians(a))], 1); H = s.p.H[d]; D = R.from_matrix(np.stack([Dof(H, [-sg * .03, -1, .16 + np.sin(np.radians(x)) * .8], [-sg, 0, -.35]) for x in a])); s.arm(d, wr, D, [sg * .5, -.1, -1.], clav=(0, 5)); s.hand(d, REST); return s
def idle(p, T=6.):
    s = standing(p, T); br = s.per_(2); shift(s, .010 * s.per_(1), .004 * s.per_(1, .3)); s.bend(chest=1. * br, neck=-.5 * br); s.turn('spine', R.from_rotvec(np.outer(np.radians(-1.2 * s.per_(1)), [0, 0, 1.]))); yw = 9 * s.per_(1, .1) + 3 * s.per_(2); e = (s.P['eye.L'] + s.P['eye.R']) / 2; s.look(e + eu('y', yw, degrees=True).apply([0, -.05, 2.]), 1., head=.75, sm=.01); [hang(s, d, 2 * s.per_(1, .2 + .5 * (d == 'L'))) for d in 'LR']; m = np.exp(-((s.t - 2.4) / .7) ** 2) * np.sin(s.t * 10) ** 2; s.jaw(1.6 * m); s.morph['sad'] = .10 + 0 * s.t; s.lids(13); return s.out('idle')
def walk(p):
    rg = p.rig; rg.gait = dict(legs=.56, arms=.50, trunk=.8, rate=.80, toe_out=9, elbows=5, lean=(10, 14, -16), knees=9, narrow=1., sway=1.25, bounce=.8); c = Clip(rg, p.G, 'walk_real'); an = [a for a in p.G.g['animations'] if a['name'] == 'walk_real'][0]; n = int(round(c.T * FP)) + 1; s = A(p, c, c.T, static=False, n=n); sp = an['extras']['speed_mps'] * c.k * c.k_speed; rg.gait = None
    sh = p.sh; lo = np.array([lbs(sh['P'], sh['W'], s.mats(i))[:, 1].min() for i in range(n)]); lo = np.convolve(np.pad(lo[:-1], 3, 'wrap'), np.ones(7) / 7, 'valid'); lo = np.r_[lo, lo[0]]; s.root[:, 1] -= lo; s.fk(); [s.hand(d, REST) for d in 'LR']; s.morph['sad'] = .12 + 0 * s.t; s.lids(2); print('walk speed', round(sp, 3), 'period', round(c.T, 2)); return s.out('walk', sp)
def point_shout(p, T=5.):
    s = standing(p, T); t = s.t; jabs = (.95, 1.5, 2.05, 3.05, 3.55); w = keys(t, [(0, 0), (.15, 0), (.75, 1), (3.95, 1), (4.75, 0), (5, 0)]); J, J2 = pointing(s, None, jabs, w); shift(s, .008 * w, .022 * w + .012 * J2, -.006 * J2); s.bend(spine=4 * w + 3 * J2, chest=-2 * w + 3 * J2); s.turn('chest', R.from_rotvec(np.outer(np.radians(10 * w + 5 * J2), [0, 1., 0]))); e = (s.P['eye.L'] + s.P['eye.R']) / 2; s.look(e + np.array([.05, .12, 2.]), 1., head=.8); rage(s, .6, 4.1, 17, jabs, (2.35, 2.95), .05); hang(s, 'L', 9 * w + 5 * J2, .03 * 1); fingers(s, 'L', REST, FISTA, .9 * w); hang(s, 'R'); aim(s, 'R', J, w, 2. + 5 * np.sin(t * 2), .06, [-.75, -.9, -.2], (4 * w + 2 * J, 5 + 8 * w + 5 * J)); print('reach over', round(s.over, 3)); fingers(s, 'R', REST, POINT, keys(t, [(0, 0), (.15, 0), (.5, 1), (4.1, 1), (4.7, 0), (5, 0)])); s.morph['sad'] = .10 * (1 - w); s.lids(22); return s.out('point_shout')
def cane_swing(p, T=4.5):
    s = standing(p, T); hits = (1.05, 2.15); t = s.t; _, _, u = cane_path(s, T, hits, False); up, dn = np.clip(-u, 0, 1), np.clip(u, 0, 1); shift(s, 0., -.008 * up + .035 * dn, -.008 * dn); s.bend(spine=-4 * up + 7 * dn, chest=-6 * up + 5 * dn); s.turn('chest', R.from_rotvec(np.outer(np.radians(-12 * up + 11 * dn), [0, 1., 0]))); e = (s.P['eye.L'] + s.P['eye.R']) / 2; s.look(e + np.array([.0, .10, 2.]), 1., head=.8); rage(s, .35, 3.6, 41, hits, base=.55); pos, tip, u = cane_path(s, T, hits, False); cane_hold(s, pos, tip, [-1., -.55, -.15], (6 + 12 * up + 2 * dn, 2 + 8 * dn)); print('cane over', round(s.over, 3)); hang(s, 'L', -6 * up + 14 * dn + 4, .03); fingers(s, 'L', REST, FISTA, .8 + 0 * t); s.lids(6); return s.out('cane_swing')
ALL = dict(sit_idle=sit_idle, sit_drive=sit_drive, sit_point_shout=sit_point_shout, sit_cane_swing=sit_cane_swing, idle=idle, walk=walk, point_shout=point_shout, cane_swing=cane_swing)
if __name__ == '__main__':
    p = Gran(); pickle.dump(p.g, open(WK + 'g.pkl', 'wb'))
    for n in (sys.argv[1].split(',') if len(sys.argv) > 1 else ALL): ALL[n](p)
