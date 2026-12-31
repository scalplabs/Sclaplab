import sys; sys.path.insert(0,'/home/user/work/act')
from pose import *
from fist import fist_thumb
S0, C0 = np.sin, np.cos
FIST = {**{f'{f}_1': v for f, v in zip(F4, (78, 82, 84, 84))}, **{f'{f}_2': 98 for f in F4}, **{f'{f}_3': 48 for f in F4}, 'thumb_x': 30, 'thumb_y': 28, 'thumb_z': 0, 'thumb_2': 34, 'thumb_3': 48}
FAN = {**{f'{f}_1': -8 for f in F4}, **{f'{f}_2': 4 for f in F4}, **{f'{f}_3': 2 for f in F4}, 'index_s': 11, 'middle_s': 2, 'ring_s': -7, 'pinky_s': -13, 'thumb_x': -8, 'thumb_y': -14, 'thumb_z': 0, 'thumb_2': -4, 'thumb_3': -4}
REST = {**{f'{f}_1': v for f, v in zip(F4, (18, 22, 26, 28))}, **{f'{f}_2': v for f, v in zip(F4, (24, 30, 34, 36))}, **{f'{f}_3': 14 for f in F4}, 'thumb_x': 12, 'thumb_y': 12, 'thumb_2': 8, 'thumb_3': 14}
def mix(a, b, w): return {k: a.get(k, 0.) * (1 - w) + b.get(k, 0.) * w for k in set(a) | set(b)}
def wave(w, dly, f): return w                                          # placeholder kept simple
def stand(p, T, t0=14.9):
    s = p.base('CMU_040_12', t0, t0 + T).widen(); i = p.old_clip('idle'); m = i.n - 1; j = np.arange(s.n) % (2 * m); j = np.where(j > m, 2 * m - j, j)
    for d in 'LR':
        for b in ('shoulder', 'upper_arm', 'forearm', 'hand'): s.rel[f'{b}.{d}'] = i.rel[f'{b}.{d}'][j]
        s.fk(); s.hand(d, REST)
    return s
def neck_shoulder(p, T=8.4):
    s = stand(p, T); t = s.t; a = keys(t, [(0, 0), (.5, 0), (1.1, 1), (4.1, 1), (4.7, 0)]); ph = 2 * np.pi * keys(t, [(0, 0), (.9, .0), (4.3, 1.0)]); Y = R.from_rotvec(np.outer(np.arctan2(*(s.D['chest'].apply([0, 0, 1.])[:, [0, 2]].T)), [0, 1., 0])); lat, fw = Y.apply([1., 0, 0]), Y.apply([0, 0, 1.])
    pit = np.radians(30) * C0(ph) * np.where(C0(ph) > 0, 1, .62); rol = np.radians(27) * S0(ph); q = R.from_rotvec((lat * pit[:, None] + fw * rol[:, None]) * a[:, None]); C = s.D['chest']; hd = s.D['head']
    s.setD('chest', R.from_rotvec(q.as_rotvec() * .10) * C); s.fk(); s.setD('neck', R.from_rotvec(q.as_rotvec() * .5) * s.D['neck']); s.fk(); s.setD('head', q * hd); s.fk(); s.lidp = .28 * a
    for d in 'LR': s.rel['eye.' + d] = R.from_rotvec(np.outer(.18 * a, [1., 0, 0]))
    b = keys(t, [(0, 0), (4.6, 0), (5.1, 1), (7.8, 1), (8.3, 0)]); w = 2 * np.pi * keys(t, [(0, 0), (4.6, 0), (7.9, 2.)])                                   # both shoulders: up, back, down
    for d, sg in (('L', 1), ('R', -1)):
        up = (9 - 16 * C0(w)) * b; fr = -17 * S0(w) * b; ua = s.D['upper_arm.' + d]; fa = s.D['forearm.' + d]; s.setD('shoulder.' + d, C * (rv([0, 0, sg], up) * rv([0, -sg, 0], fr)) * C.inv() * s.D['shoulder.' + d]); s.fk(); s.setD('upper_arm.' + d, R.from_rotvec(lat * np.radians(fr * .7)[:, None]) * R.from_rotvec(fw * sg * np.radians(4 * b)[:, None]) * ua); s.fk(); s.setD('forearm.' + d, R.from_rotvec(-lat * np.radians(10 * b + 4 * b * S0(w + .6))[:, None]) * s.D['forearm.' + d]); s.fk(); s.hand(d, mix(REST, FIST, .45), b)
    s.fk(); s.sway(.012 * S0(t * .8)); return s.save('warm_neck')
def wrist(p, T=8.6):
    """fists turn in the wrists, then the fingers spring open one after the other"""
    s = stand(p, T); t = s.t; n = s.n; Y = R.from_rotvec(np.outer(gf(np.arctan2(*(s.D['chest'].apply([0, 0, 1.])[:, [0, 2]].T)), 10), [0, 1., 0])); w = keys(t, [(0, 0), (.15, 0), (1.05, 1), (7.8, 1), (8.6, .25)]); ph = 2 * np.pi * keys(t, [(0, 0), (.8, 0), (2.45, 1.5), (2.7, 1.5), (4.35, 0)]); k = p.rig.P['neck'][1] / 1.45; o = {}
    ci = keys(t, [(0, 0), (.7, 0), (1.1, 1), (4.1, 1), (4.5, 0)])
    for d, sg in (('L', 1), ('R', -1)):
        H = p.H[d]; FI = fist_thumb(H, FIST); op = {f: np.zeros(n) for f in F4 + ('thumb',)}
        for c, dl in ((4.75, .055), (5.75, .055), (6.75, .055)):
            for j, f in enumerate(('pinky', 'ring', 'middle', 'index', 'thumb')): x = c + j * dl; op[f] = np.maximum(op[f], keys(t, [(0, 0), (x, 0), (x + .22, 1), (x + .50, 1), (x + .82, 0)]))
        a = {}
        for q in KEYS: f = q.split('_')[0]; a[q] = FI.get(q, 0.) * (1 - op[f]) + FAN.get(q, 0.) * op[f]
        c = s.P['chest'] + Y.apply(np.stack([sg * (.165 + .010 * S0(ph)) * k * np.ones(n), (.055 + .010 * C0(ph) * ci + .012 * op['middle']) * k, (.335 + .02 * op['middle']) * k], 1))
        fd, pd = nrm(np.array([-sg * .30, .62, .72])), nrm(np.array([-sg * .15, -.72, .60])); B = lambda f_, m_: (lambda q_: np.stack([f_, q_, np.cross(f_, q_)], 1))(nrm(m_ - (m_ @ f_) * f_)); D0 = R.from_matrix(B(fd, pd) @ B(H.f, H.palm).T)
        tl = R.from_rotvec(np.stack([np.radians(34) * C0(ph) * ci, np.zeros(n), np.radians(27) * S0(ph) * sg * ci], 1)) * R.from_rotvec(np.outer(np.radians(-14) * op['middle'], [1., 0, 0])); D = Y * tl * D0
        s.arm(d, c, D, Y.apply([sg * .55, -1., -.15]), w=w, clav=(3, 5)); print(d, 'over', round(s.over, 3), 'twist', s.twist.round()); s.hand(d, a, keys(t, [(0, 0), (.1, 0), (.8, 1), (7.9, 1), (8.6, .3)]))
    tg = (s.P['hand.L'] + s.P['hand.R']) / 2 + [0, .05, 0]; s.look(np.stack([gf(tg[:, j], 6) for j in range(3)], 1), keys(t, [(0, .2), (.8, .9), (7.6, .9), (8.4, .3)]), head=.55); s.sway(.016 * S0(t * .75 + 1)); return s.save('warm_wrist')
def ankle(p, T=6.2):
    s = stand(p, T); t = s.t; n = s.n; rg = p.rig; w = keys(t, [(0, 0), (.1, 0), (.9, 1), (5.4, 1), (6.2, 0)]); ph = 2 * np.pi * keys(t, [(0, 0), (.9, 0), (3.1, 2), (3.4, 2), (5.3, .2)]); s.sway(.045 * w, drop=.25); Y = R.from_rotvec(np.outer(np.arctan2(*(s.D['hips'].apply([0, 0, 1.])[:, [0, 2]].T)), [0, 1., 0])); D0 = s.D['foot.R']; A0 = s.P['foot.R']; T0 = s.P['toe.R']
    ci = keys(t, [(0, 0), (.8, 0), (1.3, 1), (5.0, 1), (5.4, 0)]); tip0 = rg.P['toe.R'] + [0, -rg.P['toe.R'][1] + .008, .045]; q = R.from_rotvec(Y.apply([1., 0, 0]) * np.radians(44 * w)[:, None]); q = R.from_rotvec(Y.apply(np.stack([np.radians(13) * C0(ph) * ci, np.radians(20) * S0(ph) * ci, np.radians(17) * S0(ph) * ci], 1))) * q; Dn = q * D0
    pin = A0 + D0.apply(tip0 - rg.P['foot.R']); pin = pin + Y.apply(np.outer(w, [-.085, 0, .05])); A = pin - Dn.apply(tip0 - rg.P['foot.R']); s.D['toe.R'] = slerp(s.D['toe.R'], q * s.D['toe.R'], w); F = {'L': s.D['foot.L'], 'R': Dn}; tR = s.D['toe.R']; s.legs({'L': s.P['foot.L'].copy(), 'R': A}, F); s.setD('toe.R', tR); s.fk()
    k = rg.P['neck'][1] / 1.45                                           # hands on the hips
    for d, sg in (('L', 1), ('R', -1)): s.turn('upper_arm.' + d, R.from_rotvec(Y.apply([0, 0, sg * 1.]) * np.radians(9 * w)[:, None])); s.turn('forearm.' + d, R.from_rotvec(Y.apply([-1., 0, 0]) * np.radians(14 * w)[:, None])); s.hand(d, REST)
    s.look(A + Y.apply([0, -.05, .25]), keys(t, [(0, 0), (.6, .85), (5.2, .85), (6.0, 0)]), head=.6); return s.save('warm_ankle')
def moc(p, name, clip, t0, t1, **k):
    s = p.base(clip, t0, t1, **k); [s.hand(d, REST) for d in 'LR']; return s.save(name)
ALL = dict(neck=neck_shoulder, wrist=wrist, ankle=ankle, arms=lambda p: moc(p, 'warm_arms', 'CMU_014_20', 31.2, 37.0), side=lambda p: moc(p, 'warm_side', 'CMU_014_06', 18.8, 25.8), twist=lambda p: moc(p, 'warm_twist', 'CMU_014_06', 27.0, 34.6), squat=lambda p: moc(p, 'warm_squat', 'CMU_014_06', 8.6, 13.2))
if __name__ == '__main__':
    who = sys.argv[1]; w = sys.argv[2].split(',') if len(sys.argv) > 2 else list(ALL); p = Person(who); from PIL import Image
    for k in w:
        s = ALL[k](p); ts = np.linspace(.12, .9, 6) * s.t[-1]; show(s, ts, [((.35, .05, 1), 'hips', (0, 0, 0), 2.35), ((1, .1, .3), 'hips', (0, 0, 0), 2.35)], '/tmp/w.png', (), 230, 4); b = Image.open('/tmp/w.png'); q = Image.new('RGB', (460 * 6, 230)); [q.paste(b.crop((0, 230 * i, 460, 230 * i + 230)), (460 * i, 0)) for i in range(6)]; q.save(f'/home/user/work/o/w_{k}.png')
    if len(w) == len(ALL): store(p, f'/home/user/work/o/act_{who}.glb')
    L = [Image.open(f'/home/user/work/o/w_{k}.png') for k in w]; im = Image.new('RGB', (L[0].width, 230 * len(L))); [im.paste(x, (0, 230 * i)) for i, x in enumerate(L)]; im.save('/home/user/work/o/warm.png')
