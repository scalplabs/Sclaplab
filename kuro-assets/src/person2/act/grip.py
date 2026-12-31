"""Finds how a hand holds a phone, a cup, ... : object pose in the hand + finger angles, no skin inside the object, pads touching."""
import sys; sys.path[:0]=['/home/user/work/act','/home/user/sclaplab/kuro-assets/src/person2']
from hand import *
PH = np.array([.0355, .0730, .0040])                                   # phone half size (71 x 146 x 8 mm)
def seg_pen(A, t, H, rad_=.0078):
    """fingers may not run through each other: distance between neighbouring last two bones"""
    p = lambda n, j: A[j] @ H.P[n] + t[j]; o = []
    for a, b in zip(F4[:-1], F4[1:]):
        for k in (2, 3):
            ja, jb = H.bn.index(f'f_{a}{k}.{H.sd}'), H.bn.index(f'f_{b}{k}.{H.sd}'); pa, pb = p(H.bn[ja], ja), p(H.bn[jb], jb); o.append(max(2 * rad_ - np.linalg.norm(pa - pb), 0))
    return np.array(o)
def solid(V, dom, h=PH, ext=.020):
    """the phone counts as thick towards the side a finger does not belong on, so nothing slips through it"""
    up = np.isin(dom, [14, 15]); z = np.where(up, -ext, ext); H_ = h + np.array([0, 0, ext]); return np.where(dom == 13, box(V, h, .002), box(V - np.stack([z * 0, z * 0, z], 1), H_, .002))
def phone(H, touch=(.002, -.012), n=3, seed=0, verbose=1, x0=None):
    """right or left hand under a phone. Returns object frame (X, c) in hand bind space (columns: right, up, out of the screen) and the angles"""
    sg = 1 if H.sd == 'R' else -1; a_ = rad(66); up = H.f * np.cos(a_) + H.side * np.sin(a_); z = H.palm; rt = np.cross(up, z); X0 = np.stack([rt, up, z], 1); root = np.mean([H.P[f'f_{f}1.{H.sd}'] for f in F4], 0)
    c0 = root + z * .021 + H.f * .036 + H.side * .012; K = [k for k in KEYS]; g0 = {**{f'{f}_1': 8 for f in F4}, **{f'{f}_2': 30 for f in F4}, **{f'{f}_3': 18 for f in F4}, 'thumb_x': 12, 'thumb_y': 10, 'thumb_2': 15, 'thumb_3': 15}
    sel = np.arange(0, len(H.V)); lo = np.array([lim(LO, k) for k in K] + [-.03] * 3 + [-.55] * 3 + [-20, -50, -25, -8, -18], float); hi = np.array([lim(HI, k) for k in K] + [.03] * 3 + [.55] * 3 + [45, 45, 25, 55, 70], float); sc = np.r_[np.full(len(K), 20.), np.full(3, .01), np.full(3, .2), np.full(5, 20.)]; x = np.r_[[g0.get(k, 0.) for k in K], np.zeros(6), 12, 10, 0, 15, 15].astype(float) if x0 is None else x0
    TH = ['thumb_x', 'thumb_y', 'thumb_z', 'thumb_2', 'thumb_3']
    def dec(x): a = dict(zip(K, x)); X = R.from_rotvec(x[len(K) + 3:len(K) + 6]).as_matrix() @ X0; return a, X, c0 + x[len(K):len(K) + 3], {**a, **dict(zip(TH, x[-5:]))}
    def res(x):
        a, X, c, a2 = dec(x); L = lambda p: (p - c) @ X; V = L(H.verts(a)); d = solid(V, H.dom); o = [np.minimum(d, 0) * 900]; p = {k: (L(v[0]), v[1] @ X) for k, v in H.pads(a).items()}; q = {k: (L(v[0]), v[1] @ X) for k, v in H.pads(a2).items()}
        th = np.isin(H.dom, [13, 14, 15]); V2 = L(H.verts(a2, np.where(th)[0])); o.append(np.minimum(solid(V2, H.dom[th]), 0) * 900)
        c_, fl = p['index']; o += [box(c_, PH, .002)[None] * 700, [(c_[0] + sg * .020) * 90, (c_[1] - .030) * 60, (fl[2] - .85) * .8]]      # first finger lies flat on the back
        for f, y in zip(F4[1:], (.006, -.018, -.042)): c_, fl = p[f]; o += [box(c_, PH, .002)[None] * 700, [(c_[1] - y) * 60, (c_[0] + sg * PH[0]) * 500, max(c_[2] - .0015, 0) * 500, max(-.003 - c_[2], 0) * 300, (fl @ [sg, 0, 0] - .8) * .8]]   # the others close on the far long edge
        for (c_, fl), tx, ty in ((p['thumb'], sg * touch[0], touch[1] + .018), (q['thumb'], sg * touch[0] * 0 , touch[1] - .020)): o += [[(c_[0] - tx) * 150, (c_[1] - ty) * 150, (c_[2] - PH[2]) * 700, (fl @ [0, 0, -1] - .8) * .8]]
        ed = np.isin(H.dom, [0, 13]); e = box(V[ed], PH, .002); o.append([np.sort(e)[:12].mean() * 500])            # the near edge rests in the crook of the thumb
        A, t = H.place(a); o.append(seg_pen(A, t, H) * 600); A, t = H.place(a2)
        o.append([(a[f'{f}_3'] - .55 * a[f'{f}_2']) * .012 for f in F4]); o.append([(a[f'{f}_1'] - a[f'{g}_1']) * .012 for f, g in zip(F4[:-1], F4[1:])]); o.append([(a[f'{f}_2'] - a[f'{g}_2']) * .008 for f, g in zip(F4[:-1], F4[1:])]); o.append([a[f'{f}_s'] * .02 for f in F4]); o.append([a['thumb_z'] * .01, a2['thumb_z'] * .01, (a['thumb_x'] - 10) * .006, (a2['thumb_x'] - 10) * .006, (a['thumb_3'] - 20) * .006, (a2['thumb_3'] - 25) * .006]); o.append(x[len(K):len(K) + 3] * 8); o.append([a['thumb_y'] * .012, a2['thumb_y'] * .012])
        return np.concatenate([np.ravel(v) for v in o])
    s = least_squares(res, np.clip(x, lo + 1e-3, hi - 1e-3), bounds=(lo, hi), x_scale=sc, max_nfev=60, loss='linear'); a, X, c, a2 = dec(s.x)
    if verbose:
        V = (H.verts(a) - c) @ X; print('cost', round(s.cost, 2), 'deepest mm', round(box(V, PH, .002).min() * 1000, 2)); print({k: round(v) for k, v in a.items()}); print({f: (np.round((v[0] - c) @ X * 1000, 1)) for f, v in H.pads(a).items()}); print('thumb low', np.round((H.pads(a2)['thumb'][0] - c) @ X * 1000, 1), np.round(s.x[-5:]))
    return dict(X=X, c=c, a=a, a2=a2, x=s.x)
def boxmesh(X, c, h): P = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]) * h @ X.T + c; return P, np.array([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])
def handF(d, H):
    import mhbody as M, cloth as C
    b = M.base_mesh(d['B']); F, _ = C.quads(b['sizes'], b['fv'], b['fuv']); F = F[d['keep'][F].all(1)]; rm = np.full(len(d['B']), -1); rm[H.vi] = np.arange(len(H.vi)); return rm[F[(rm[F] >= 0).all(1)]]
if __name__ == '__main__':
    import pickle, time; who = sys.argv[1]; d = pickle.load(open(f'/home/user/work/o/hand_{who}.pkl', 'rb')); H = Hand(d['names'], d['P'], d['T'], d['B'], d['Wt'], 'R'); t = time.time(); g = phone(H); print(time.time() - t); FH = handF(d, H); import hview; from PIL import Image; L = []
    pickle.dump(g, open(f'/home/user/work/o/grip_{who}.pkl', 'wb'))
    for k, a in enumerate((g['a'], g['a2'])):
        X, c = g['X'], g['c']; hview.view([(H.verts(a), FH, (.8, .55, .42)), (*boxmesh(X, c, PH), (.05, .05, .07))], [(X[:, 2], X[:, 1], c, .22), (X[:, 2] * .5 - X[:, 0], X[:, 1], c, .22), (-X[:, 2], X[:, 1], c, .22), (X[:, 2] * .4 + X[:, 0], X[:, 1], c, .22)], f'/tmp/g{k}.png', 420, 8); L.append(Image.open(f'/tmp/g{k}.png'))
    s = Image.new('RGB', (1680, 840)); [s.paste(x, (0, 420 * k)) for k, x in enumerate(L)]; s.save('/home/user/work/o/grip.png')
