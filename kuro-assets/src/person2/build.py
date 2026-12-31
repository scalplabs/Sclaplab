"""python build.py <who> prep|sim|glb   - builds glb for one person (see cast.py)"""
import sys, os, json, pickle, time
from suit import *
import hair as HR, cloth as C
from glbout import Out
from cast import CAST
WK = os.environ.get('P2_WORK', '/home/user/work/p2/'); CLIPS = os.environ.get('KURO_CLIPS', '/home/user/work/o/b7.glb'); TX = M.A + 'textures/'; FPS = 30
os.makedirs(WK, exist_ok=True); me = os.path.dirname(os.path.abspath(__file__))
def close_lips(V, W, rig, fl, k_=1.):
    """brings the inner edges of the lips together (the base mesh leaves a slit)"""
    B = (V - [0, fl, 0]) / 10; e = rig.P['eye.L']; k = W[:, rig.names.index('jaw')]; z = (np.abs(B[:, 0]) < .034) & (B[:, 2] > rig.P['jaw'][2] + .045) & (np.abs(B[:, 1] - (e[1] - .075)) < .03); up = np.where(z & (k < .3))[0]; lo = np.where(z & (k > .5))[0]
    if not len(up) or not len(lo): return V
    y = np.median([B[up[np.abs(B[up, 0]) < .012], 1].min(), B[lo[np.abs(B[lo, 0]) < .012], 1].max()]); w = lambda i: np.exp(-((B[i, 1] - y) / .006) ** 2) * np.clip((B[i, 2] - B[lo, 2].max() + .03) / .01, 0, 1); V = V.copy(); V[lo, 1] += w(lo) * .011 * k_; V[up, 1] -= w(up) * .005 * k_; return V
def body(cfg):
    mix = M.macro(**cfg['macro']); mix.update(face_mix(cfg.get('face', {}))); V = rescale(M.morph(mix), cfg.get('scale')); shp = M.proxy(find('shoes', cfg['shoes'])['file'], V); fl = shp['P'][:, 1].min(); rig = Rig2(V, fl); G = Glb(CLIPS); relax_hands(rig, Clip(rig, G, 'walk_real'), 0.); W = rig.weights(); rig.gait = cfg.get('gait')
    V = close_lips(V, W, rig, fl, cfg.get('lips', 1.))
    b = M.base_mesh((V - [0, fl, 0]) / 10); b['keep'] = b['regions'] != 255; return V, fl, rig, G, W, b
def setup(who):
    cfg = CAST[who]; V, fl, rig, G, W, b = body(cfg); g = garment('outfits', cfg['outfit'], V, fl, W); sh = garment('shoes', cfg['shoes'], V, fl, W); tailoring(cfg, g, rig, W); s = suit(rig, g, b, W, sh, cfg.get('level', 1), cfg.get('fit')); return cfg, V, fl, rig, G, W, b, g, sh, s
def TLn(rig, p):
    d = 'L' if p[0] > 0 else 'R'; return nrm(rig.P['hand.' + d] - rig.P['forearm.' + d])
def tailoring(cfg, g, rig, W):
    import tailor as TL
    q = PARTS[g['name']]; ch, _ = charts(g); hip = rig.P['hips'][1]; neck = rig.P['neck'][1]; lo = cfg.get('longer')
    if lo: TL.lengthen(g, ch, q['skirt'] if q.get('skirt') else q['back'] + q['front'], hip + .14, rig.P['shin.L'][1] + lo[0], lo[1], rig.P['hips'])
    if lo and not q.get('skirt'):                                        # a long coat hangs on the thighs, not only on the hips
        from scipy.spatial import cKDTree
        top = hip + .14; i = np.where(np.isin(ch, q['back'] + q['front']) & (g['P'][:, 1] < top))[0]; bi = np.where((rig.B[:, 1] > .25) & (rig.B[:, 1] < top + .05) & (np.abs(rig.B[:, 0]) < .26) & (W[:, [rig.names.index(n) for n in ('hips', 'spine', 'thigh.L', 'thigh.R')]].sum(1) > .8))[0]; d_, j_ = cKDTree(rig.B[bi]).query(g['P'][i], k=60); wt_ = np.exp(-(d_ / .07) ** 2) + 1e-6; Wn = (W[bi[j_]] * wt_[:, :, None]).sum(1) / wt_.sum(1)[:, None]; t_ = np.clip((top - g['P'][i, 1]) / .16, 0, 1)[:, None]; g['W'][i] = g['W'][i] * (1 - t_) + Wn * t_
    if cfg.get('boxy'):                                                # waist filled out: each side runs straight from bust to hem
        P = g['P'] = g['P'].copy(); i = np.where(np.isin(ch, q['back'] + q['front']) | ((np.abs(P[:, 0]) < .06) & (P[:, 2] > 0) & (P[:, 1] < neck - .1) & (P[:, 1] > hip - .02) & ~np.isin(ch, q.get('skirt', [])) & ~np.isin(ch, q['slv'])))[0]; c_ = rig.P['hips'] * [0, 0, 1] + [0, 0, .01]; an = np.arctan2(P[i, 0], P[i, 2] - c_[2]); r_ = np.hypot(P[i, 0], P[i, 2] - c_[2]); cand_ = np.arange(hip + .20, neck - .10, .01); yb = cand_[np.argmax([np.percentile(np.abs(P[i, 0][np.abs(P[i, 1] - q_) < .012]), 97) for q_ in cand_])]; yh = P[i, 1].min() + .02; A_ = np.linspace(-np.pi, np.pi, 33); rad = lambda yq, wd: np.array([np.percentile(r_[(np.abs(P[i, 1] - yq) < wd) & (np.abs(np.angle(np.exp(1j * (an - a)))) < .35)], 85) for a in A_]); rb_, rh_ = np.interp(an, A_, rad(yb, .03)), np.interp(an, A_, rad(yh, .03)); u_ = np.clip((yb - P[i, 1]) / (yb - yh), 0, 1); want = (rb_ * (1 - u_) + rh_ * u_) * cfg['boxy']; k_ = np.where((P[i, 1] < yb), np.clip(want / r_, .95, 9), 1.); P[i, 0] *= k_; P[i, 2] = c_[2] + (P[i, 2] - c_[2]) * k_
    ref = np.where(np.isin(ch, q['back'] + q['front']))[0]; f = lambda x, y, o: TL.front(g, ref, x, y, off=o)
    it = [(*TL.tie(f, neck + p[0], hip + p[1]), c) if k == 'tie' else (*TL.slab(f, p[0], neck + p[1], p[2], p[3], *p[4:]), c) for k, c, p in cfg.get('sew', [])]
    if g['name'] == 'male_elegantsuit01':                                # real collar, pocket flaps, chest pocket
        ch, on = charts(g); P = g['P']; sm = [i for i, o_ in enumerate(on) if o_ & {2, 4, 5} and o_ & {3, 6}]; me_ = dict(uv=(.165, .70)); J_ = P[ref]; h_ = rig.P['hips'][1]; nk = rig.P['neck']
        for c_ in (17, 18, 19, 20):                                       # shirt cuffs stay inside the sleeves
            i = np.where(ch == c_)[0]; o_ = P[i].mean(0); ax_ = TLn(rig, o_); r_ = P[i] - o_; al = r_ @ ax_; g['P'][i] = o_ + np.outer(al, ax_) + (r_ - np.outer(al, ax_)) * (1 - .07 * np.clip((.012 - al) / .012, 0, 1))[:, None]
        u2 = np.zeros(len(g['uv']), int); u2[g['fuv']] = g['fv']; at = lambda x_, y_: P[u2[np.hypot(g['uv'][:, 0] - x_ / 1400, 1 - g['uv'][:, 1] - y_ / 1400).argmin()]]
        it.append((*TL.collar(J_, None, nk, nk[1] - .085, path=P[sm]), me_))
        for a_, b_, sg in ((at(605, 520), at(680, 525), -1), (at(945, 520), at(877, 530), 1)): dn = np.array([0, -.050, 0]); it.append((*TL.flap(J_, (a_, b_, b_ + dn, a_ + dn), 0), me_))
        w_ = np.array([.066, nk[1] - .215, 0]); w_[2] = f(w_[0] + .05, w_[1], 0.)[2]; it.append((*TL.flap(J_, (w_ + [.098, .012, 0], w_, w_ - [0, .024, 0], w_ + [.098, -.012, 0]), 0, off=.0055, m=4), me_))
    if it: TL.sew(g, it, ref)
def loops(c): a, b = c.pose(0), c.pose(c.T); return np.abs(a - b).max() < .02
LIGHT = ('smile', 'angry', 'sad', 'surprised', 'blink', 'eyes_closed', 'nod', 'turn_head', 'shout')      # only the face or head moves: standing folds are kept
def sim(who, names=None):
    cfg, V, fl, rig, G, W, b, g, sh, s = setup(who); cl = s['cl']; res = {}; t0 = time.time(); idle = Clip(rig, G, 'idle').pose(0.)
    cl.run(frames(s, [blend(rig, idle, t) for t in np.linspace(0, 1, 40)] + [idle] * 25), 1 / 30); x0 = cl.x.copy()
    if names == ['quick']: r = np.stack([inv_lbs(x0, s['W'], idle) - s['P']] * 2).astype('f4'); np.savez(f'{WK}{who}_idle.npz', t=np.array([0., Clip(rig, G, 'idle').T]), r=r); return res
    for a in G.g['animations']:
        n = a['name']
        if names and n not in names: continue
        if n in LIGHT and 'idle' in res: r0 = np.load(f'{WK}{who}_idle.npz')['r'][0]; np.savez(f'{WK}{who}_{n}.npz', t=np.array([0., Clip(rig, G, n).T]), r=np.stack([r0, r0])); continue
        c = Clip(rig, G, n); m = max(int(round(c.T * FPS)), 1); ts = np.linspace(0, c.T, m + 1); lp = loops(c) and c.T < 3.5; P = [c.pose(t) for t in ts]; cl.x = x0.copy(); cl.v = np.zeros_like(x0)
        pre = [P[0] * a_ + idle * (1 - a_) for a_ in np.linspace(0, 1, 15)] + ([P[0]] * 8 if not lp else P[:-1] * (2 if c.T < 1.5 else 1)); q = cl.run(frames(s, pre + P), 1 / FPS, sub=cfg.get('sub', 6))[len(pre):]
        r = np.stack([inv_lbs(x, s['W'], Mx) - s['P'] for x, Mx in zip(q, P)]).astype('f4')
        for k_ in range(10 if s['low'].any() else 0): r = r + (.5 * s['low'] * np.stack([s['Sm'] @ z_ - z_ for z_ in r])).astype('f4')      # no saw teeth along the coat front
        if lp: k = min(6, m // 3); e = r[0] - r[-1]; r[-k - 1:] += np.linspace(0, 1, k + 1)[:, None, None] ** 1 * e            # close the loop
        res[n] = 1; np.savez(f'{WK}{who}_{n}.npz', t=ts, r=r); print(n, m + 1, lp, round(float(np.linalg.norm(r, axis=2).max()), 3), round(time.time() - t0), flush=True)
    return res
if __name__ == '__main__':
    who, what = sys.argv[1:3]
    if what == 'sim':
        nm = sys.argv[3].split(',') if len(sys.argv) > 3 else None; sim(who, nm)
    else:
        import finish; finish.glb(who, sys.argv[3].split(',') if len(sys.argv) > 3 else None)
