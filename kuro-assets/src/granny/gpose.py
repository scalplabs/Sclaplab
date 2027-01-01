"""gpose.py clip@frame,... [nohat] [scooter] -> pickles of posed meshes for gview (abs)"""
from gsim import *
def box(c, h): P = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float) * h + c; return dict(P=P, F=np.array([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]), UV=np.zeros((6, 4, 2)))
def tube(a, b, r, n=16): a, b = np.array(a, float), np.array(b, float); d = nrm(b - a); x = nrm(np.cross(d, [0, 1., .1])); y = np.cross(d, x); t = np.arange(n) * 2 * np.pi / n; c = np.outer(np.cos(t), x) + np.outer(np.sin(t), y); P = np.concatenate([a + c * r, b + c * r]); i = np.arange(n); return dict(P=P, F=np.stack([i, (i + 1) % n, (i + 1) % n + n, i + n], 1), UV=np.zeros((n, 4, 2)))
def scooter():
    from gact import GRIP
    o = {}; g = (.16, .20, .17); o['seat'] = dict(**box([0, .605, -.275], [.25, .030, .175]), color=(.05, .05, .06)); o['deck'] = dict(**box([0, .175, .045], [.20, .018, .15]), color=(.05, .05, .05)); t = np.tan(np.radians(14)); bk = box([0, .86, -.52], [.22, .16, .03]); bk['P'][:, 2] += -(bk['P'][:, 1] - .86) * t - .03 + .022; o['back'] = dict(**bk, color=(.05, .05, .06)); o['rear'] = dict(**box([0, .36, -.36], [.20, .20, .20]), color=(.30, .02, .02)); o['front'] = dict(**box([0, .45, .33], [.10, .30, .05]), color=(.30, .02, .02)); ax = nrm(np.array(GRIP['ax']))
    for d, sg in (('l', 1), ('r', -1)):
        c = np.array(GRIP['c']) * [sg, 1, 1]; a = ax * [sg, 1, 1]; o['grip_' + d] = dict(**tube(c - a * .06, c + a * .06, GRIP['r']), color=(.02, .02, .02)); o['bar_' + d] = dict(**tube(c + a * .06, [sg * .02, .98, .27], .012), color=(.5, .5, .5)); o['arm_' + d] = dict(**box([sg * .32, .82, -.28], [.03, .02, .14]), color=(.05, .05, .05)); o['mir_' + d] = dict(**tube([sg * .30, .97, .16], [sg * .33, 1.10, .17], .005), color=(.5, .5, .5)); o['mirr_' + d] = dict(**tube([sg * .33, 1.10, .165], [sg * .33, 1.10, .18], .055), color=(.3, .3, .32))
    for k in o: o[k]['mat'] = k; o[k]['rough'] = .5
    return o
if __name__ == '__main__':
    import gact; w = Wardrobe(); d = pickle.load(open(WK + 'bare.pkl', 'rb'))['m']; gr = pickle.load(open(WK + 'g.pkl', 'rb')); rig = w.rig; col = dict(blouse=(.55, .42, .66), pants=(.03, .04, .12), hat=(.80, .62, .64), curtain=(.80, .62, .64), shoes=(.012, .020, .06), socks=(.6, .58, .55), cane=(.25, .12, .05)); hat_on = 'nohat' not in sys.argv
    for q, job in enumerate(sys.argv[1].split(',')):
        nm, f = job.split('@'); f = int(f); a = pickle.load(open(f'{WK}act_{nm}.pkl', 'rb')); M_ = a['M'][f]; o = {}; fp = f'{WK}sim_{nm}.npz'; z = np.load(fp) if os.path.exists(fp) else None
        for k, m in d.items():
            m = dict(m); P = m['P'] + (sum(a['mo'][f][i] * m['mo'][i][0] for i in range(6)) if m.get('mo') is not None else 0); m['P'] = lbs(P, m['W'], M_); m['mo'] = None; o[k] = m
        for k, m in w.g.items():
            if k in ('hat', 'curtain') and not hat_on: continue
            if k in ('collar', 'buttons', 'cane'): continue
            m = dict(m); m.pop('hd', None); P = m['P']
            if k == 'hair' and hat_on: P = P + m['flat']
            if k in ('blouse', 'pants', 'curtain') and z is not None and len(z[k]) > f: P = P + z[k][f]
            m['P'] = lbs(P, m['W'], M_); m['color'] = col.get(k, (1, 1, 1)); m['mat'] = k; o[k] = m
            if k == 'hair': W3 = M_[rig.names.index('head')][:3, :3]; m['N'] = m['N'] @ W3.T
        if a['cane']: g = gr['cane', 'R']; c = dict(w.g['cane']); P = c['P'] @ g['X'].T + g['c']; h = M_[rig.names.index('hand.R')]; c['P'] = P @ h[:3, :3].T + h[:3, 3]; c['color'] = col['cane']; o['cane'] = c
        if nm.startswith('sit'): o.update(scooter())
        pickle.dump(dict(m=o, P=rig.P), open(f'{WK}pose{q}.pkl', 'wb'))
