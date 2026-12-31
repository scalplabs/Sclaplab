"""python build.py <who> prep|sim|glb   - builds glb for one person (see cast.py)"""
import sys, os, json, pickle, time
from suit import *
import hair as HR, cloth as C
from glbout import Out
from cast import CAST
WK = os.environ.get('P2_WORK', '/home/user/work/p2/'); CLIPS = os.environ.get('KURO_CLIPS', '/home/user/work/o/b7.glb'); TX = M.A + 'textures/'; FPS = 30
os.makedirs(WK, exist_ok=True); me = os.path.dirname(os.path.abspath(__file__))
def body(cfg):
    mix = M.macro(**cfg['macro']); mix.update(face_mix(cfg.get('face', {}))); V = M.morph(mix); shp = M.proxy(find('shoes', cfg['shoes'])['file'], V); fl = shp['P'][:, 1].min(); rig = Rig2(V, fl); G = Glb(CLIPS); relax_hands(rig, Clip(rig, G, 'walk_real'), 0.); W = rig.weights()
    b = M.base_mesh((V - [0, fl, 0]) / 10); b['keep'] = b['regions'] != 255; return V, fl, rig, G, W, b
def setup(who):
    cfg = CAST[who]; V, fl, rig, G, W, b = body(cfg); g = garment('outfits', cfg['outfit'], V, fl, W); sh = garment('shoes', cfg['shoes'], V, fl, W); tailoring(cfg, g, rig); s = suit(rig, g, b, W, sh, cfg.get('level', 1), cfg.get('fit')); return cfg, V, fl, rig, G, W, b, g, sh, s
def tailoring(cfg, g, rig):
    import tailor as TL
    q = PARTS[g['name']]; ch, _ = charts(g); hip = rig.P['hips'][1]; neck = rig.P['neck'][1]; lo = cfg.get('longer')
    if lo: TL.lengthen(g, ch, q['skirt'] if q.get('skirt') else q['back'] + q['front'], hip + .14, rig.P['shin.L'][1] + lo[0], lo[1], rig.P['hips'])
    ref = np.where(np.isin(ch, q['back'] + q['front']))[0]; f = lambda x, y, o: TL.front(g, ref, x, y, off=o)
    it = [(*TL.tie(f, neck + p[0], hip + p[1]), c) if k == 'tie' else (*TL.slab(f, p[0], neck + p[1], p[2], p[3], *p[4:]), c) for k, c, p in cfg.get('sew', [])]
    if it: TL.sew(g, it, ref)
def loops(c): a, b = c.pose(0), c.pose(c.T); return np.abs(a - b).max() < .02
def sim(who, names=None):
    cfg, V, fl, rig, G, W, b, g, sh, s = setup(who); cl = s['cl']; res = {}; t0 = time.time(); idle = Clip(rig, G, 'idle').pose(0.)
    cl.run(frames(s, [blend(rig, idle, t) for t in np.linspace(0, 1, 40)] + [idle] * 25), 1 / 30); x0 = cl.x.copy()
    for a in G.g['animations']:
        n = a['name']
        if names and n not in names: continue
        c = Clip(rig, G, n); m = max(int(round(c.T * FPS)), 1); ts = np.linspace(0, c.T, m + 1); lp = loops(c) and c.T < 3.5; P = [c.pose(t) for t in ts]; cl.x = x0.copy(); cl.v = np.zeros_like(x0)
        pre = [P[0] * a_ + idle * (1 - a_) for a_ in np.linspace(0, 1, 15)] + ([P[0]] * 8 if not lp else P[:-1] * (2 if c.T < 1.5 else 1)); q = cl.run(frames(s, pre + P), 1 / FPS, sub=cfg.get('sub', 6))[len(pre):]
        r = np.stack([inv_lbs(x, s['W'], Mx) - s['P'] for x, Mx in zip(q, P)]).astype('f4')
        if lp: k = min(6, m // 3); e = r[0] - r[-1]; r[-k - 1:] += np.linspace(0, 1, k + 1)[:, None, None] ** 1 * e            # close the loop
        res[n] = (ts, r); print(n, m + 1, lp, round(float(np.linalg.norm(r, axis=2).max()), 3), round(time.time() - t0), flush=True)
    return res
if __name__ == '__main__':
    who, what = sys.argv[1:3]
    if what == 'sim':
        nm = sys.argv[3].split(',') if len(sys.argv) > 3 else None; r = sim(who, nm)
        for n, v in r.items(): np.savez(f'{WK}{who}_{n}.npz', t=v[0], r=v[1])
    else:
        import finish; finish.glb(who, sys.argv[3].split(',') if len(sys.argv) > 3 else None)
