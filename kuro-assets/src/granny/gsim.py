"""Cloth of every clip: trousers, blouse, then the neck cloth of the hat; all free cloth held only at elastic, shoulders and hat band."""
from gwear import *
import pickle, time, numba as nb
SEAT = dict(top=.635, x=.25, z0=-.45, z1=-.10, back=-.48, tilt=14.)
@nb.njit(parallel=True, fastmath=True, cache=True)
def planes(p, w, top, x, z0, z1, b0, slope):
    for i in nb.prange(len(p)):
        if w[i] == 0: continue
        if abs(p[i, 0]) < x and z0 - .04 < p[i, 2] < z1 and p[i, 1] < top and p[i, 1] > top - .07: p[i, 1] = top
        if p[i, 1] > top and p[i, 1] < 1.03:
            zb = b0 - slope * (p[i, 1] - .70) + .003
            if p[i, 2] < zb: p[i, 2] = zb
@nb.njit(parallel=True, fastmath=True, cache=True)
def outside(p, w, J, N, Q, gap, fr, x0, reach):
    """p stays `gap` outside the surface given by its nearest points (J: n x k indices)"""
    for i in nb.prange(len(p)):
        if w[i] == 0 or gap[i] < 0: continue
        best = 1e9; j = -1
        for q in J[i]:
            e = (p[i, 0] - Q[q, 0]) ** 2 + (p[i, 1] - Q[q, 1]) ** 2 + (p[i, 2] - Q[q, 2]) ** 2
            if e < best: best = e; j = q
        h = (p[i, 0] - Q[j, 0]) * N[j, 0] + (p[i, 1] - Q[j, 1]) * N[j, 1] + (p[i, 2] - Q[j, 2]) * N[j, 2]
        if h < gap[i] and h > -reach and best < (reach + .02) ** 2:
            for a in range(3): p[i, a] += (gap[i] - h) * N[j, a]
            for a in range(3): p[i, a] -= fr * (p[i, a] - x0[i, a])
class Sheet:
    def __init__(s, P, F, rest_scale=None, pin=None, leash=.08, comp=.5, shear=.28, bend=.05, tens=.95):
        s.P, s.F, s.n = P, F, len(P); E, Dg, B = C.topo(F); s.w = np.ones(s.n); s.w[pin] = 0.; s.leash = np.broadcast_to(np.asarray(leash, float), (s.n,)).copy(); s.sets = []; g = np.zeros(s.n) if rest_scale is None else rest_scale
        for K, kt, kc in ((E, tens, comp), (Dg, shear, shear * .5), (B, bend, bend)):
            o, st = C.color(K, s.n); K = K[o]; L = np.linalg.norm(P[K[:, 0]] - P[K[:, 1]], axis=1) * (1 + (g[K[:, 0]] + g[K[:, 1]]) / 2); s.sets.append((K.astype(np.int64), st.astype(np.int64), L, np.full(len(K), float(kt)), np.full(len(K), float(kc))))
        s.Sm = smoother(s.n, F); s.x = None
def clamp(p, t, L):
    d = p - t; l = np.linalg.norm(d, axis=1); k = np.minimum(1, L / np.maximum(l, 1e-9)); return t + d * k[:, None]
def run(sh, T, cols, dt, seat=False, sub=8, it=3, damp=.02, g=9.81, post=None):
    """T(f) -> skinned target; cols: list of (points fn(f) -> (Q, N), gap per vertex, k, friction, reach). generator of positions"""
    f = 0
    while True:
        t1 = T(f)
        if t1 is None: return
        if sh.x is None: sh.x = t1.copy(); sh.v = np.zeros_like(t1); sh.t0 = t1; sh.q0 = [c[0](f)[0] for c in cols]
        now = [c[0](f) for c in cols]; near = [(cKDTree(Q).query(.5 * (sh.x + sh.v * dt * .5) + .5 * (sh.x), k=c[2], workers=4)[1]).astype(np.int64) for (Q, N), c in zip(now, cols)]; h = dt / sub
        for k in range(1, sub + 1):
            a = k / sub; t = sh.t0 + (t1 - sh.t0) * a; sh.v[:, 1] -= g * h; sh.v *= 1 - damp; x0 = sh.x; p = x0 + sh.v * h; p[sh.w == 0] = t[sh.w == 0]
            for i_ in range(it):
                for c in sh.sets: C.solve(p, *c, sh.w)
                for (Q, N), q0, J, c in zip(now, sh.q0, near, cols): outside(p, sh.w, J, N, q0 + (Q - q0) * a, c[1], c[3] / it, x0, c[4])
                if seat: planes(p, sh.w, SEAT['top'] + seat - 1e-9, SEAT['x'], SEAT['z0'], SEAT['z1'], SEAT['back'], np.tan(np.radians(SEAT['tilt'])))
                p = clamp(p, t, sh.leash)
            sh.v = np.clip((p - x0) / h, -5, 5); sh.x = p
        sh.t0 = t1; sh.q0 = [n[0] for n in now]; yield sh.x.copy(); f += 1
class Wardrobe:
    def __init__(s):
        s.V, s.sc, s.fl, s.rig, s.W = bare(); from person import Clip, relax_hands, Glb; rig, W = s.rig, s.W; s.b, s.g = dress(rig, W, s.V, s.fl); relax_hands(rig, Clip(rig, Glb('/home/user/work/o/b7.glb'), 'walk_real'), 0.)
        F, _ = C.quads(s.b['sizes'], s.b['fv']); F = F[s.b['keep'][F].all(1)]; arm = part(rig, W, lambda n: n in ('upper_arm', 'forearm', 'hand') or n.startswith('f_')); hand = part(rig, W, lambda n: n == 'hand' or n.startswith('f_')); leg = part(rig, W, lambda n: n in ('thigh', 'shin', 'foot', 'toe', 'hips')); hdw = part(rig, W, lambda n: n in ('head', 'jaw', 'neck', 'eye', 'lid')); s.BF = F; used = np.zeros(len(W), bool); used[F] = True; s.iT = np.where(used & (arm < .5) & (hdw < .6))[0]; s.iA = np.where(used & (arm >= .35) & (hand < .8))[0]; s.iL = np.where(used & (leg > .4))[0]; s.iH = np.where(used & (hdw > .3))[0]; s.iAll = np.where(used & (hand < .8))[0]
        bl, pa, cu = s.g['blouse'], s.g['pants'], s.g['curtain']; P = bl['P']; nk = rig.P['neck']; hip = rig.P['hips'][1]
        # blouse
        gr = np.zeros(len(P)); pin = np.zeros(len(P), bool); L = np.full(len(P), .070); sl = bl['lab'] > 0; seam = np.exp(-((np.abs(P[:, 0]) - rig.P['upper_arm.L'][0]) / .03) ** 2) * (P[:, 1] > rig.P['upper_arm.L'][1]); L[sl] = .045; d = np.linalg.norm(P - np.array([0, nk[1] + .01, nk[2]]), axis=1); L = np.minimum(L, .004 + .30 * np.maximum(d - .075, 0)); L = np.where(sl, np.maximum(L, .012), L); top = (P[:, 1] > rig.P['upper_arm.L'][1] + .01) & ~sl; L[top] = np.minimum(L[top], .012); hem = P[:, 1] < hip + .05; L[hem & ~sl] = .12
        for c in bl['cuffs']: L[c.ravel()] = np.array([.006, .003, .004]).repeat(c.shape[1])
        pin[bl['neck']] = True; gr[~sl] = .02; gr[sl] = .035; s.sb = Sheet(P, bl['F'], gr, pin, L, comp=.42, bend=.09, shear=.34)
        # trousers
        Pp = pa['P']; L = np.full(len(Pp), .080); pin = np.zeros(len(Pp), bool); pin[:pa['waist'].max() + 1] = True; yy = Pp[:, 1]; L = np.minimum(L, .008 + .55 * np.maximum(hip + .09 - yy, 0))
        for a, h in zip(pa['ankle'], pa['hem']): L[a.ravel()] = np.array([.006, .003, .004]).repeat(a.shape[1])
        gr = np.full(len(Pp), .03); s.sp = Sheet(Pp, pa['F'], gr, pin, L, comp=.42, bend=.06)
        t = cu['t']; L = .004 + .16 * t ** 1.1; s.sc_ = Sheet(cu['P'], cu['F'], np.full(len(t), .01), t < .02, L, comp=.45, bend=.03)
    def body(s, M_, idx):
        X = lbs(s.rig.B, s.W, M_); N = C.normals(X, s.BF); return X, N
    def clip(s, act, warm=14):
        """-> residuals in bind space for the three sheets, every frame"""
        M_ = act['M']; n = len(M_); loop = n > 2 and np.abs(M_[0] - M_[-1]).max() < .004 and act['name'] in ('walk', 'sit_idle', 'sit_drive', 'idle'); seat = act['name'].startswith('sit'); pre = [M_[0]] * 1; rig = s.rig
        from rig2 import blend
        st = [blend(rig, M_[0], x) for x in np.linspace(0, 1, 30)]; lead = ([M_[(k) % (n - 1)] for k in range(-(18 if n > 60 else 2 * (n - 1)), 0)] if loop else [M_[0]] * 22); seq = st + [M_[0] if not loop else lead[0]] * 12 + lead + list(M_); skip = len(seq) - n
        if loop: seq = [blend(rig, lead[0], x) for x in np.linspace(0, 1, 30)] + [lead[0]] * 12 + lead + list(M_)
        bod = [lbs(rig.B, s.W, m) for m in seq]; nor = [C.normals(x, s.BF) for x in bod]; get = lambda I: (lambda f: (bod[f][I], nor[f][I])); pa, bl, cu = s.g['pants'], s.g['blouse'], s.g['curtain']; out = {}
        tgt = lambda g: (lambda f: lbs(g['P'], g['W'], seq[f]) if f < len(seq) else None)
        def settle(r):
            r = np.array(r)
            if loop: k = min(10, n // 3); e = r[skip] - r[-1]; r[-k - 1:] += s01(0, 1, np.linspace(0, 1, k + 1))[:, None, None] * e
            return r
        s.sp.x = None; gp = np.full(len(pa['P']), .0035); xp = np.array(list(run(s.sp, tgt(pa), [(get(s.iL), gp, 6, .35, .10)], 1 / 30, seat=(.0015 if seat else False)))); xp = settle(xp); nP = [C.normals(x, pa['F']) for x in xp]
        s.sb.x = None; lab = bl['lab']; g1 = np.where(lab == 0, .0040, .0060); g2 = np.where(lab == 0, -1., .0030); hem = (lab == 0) & (bl['P'][:, 1] < rig.P['hips'][1] + .14); g3 = np.where(hem, .0045, -1.); tip = np.minimum(*(np.linalg.norm(bl['P'] - rig.P['upper_arm.' + d], axis=1) for d in 'LR')) < .11; g1 = np.where((lab > 0) & tip, .0015, g1); uq = np.unique(pa['F']); xb = np.array(list(run(s.sb, tgt(bl), [(get(s.iT), g1, 6, .30, .10), (get(s.iA), g2, 6, .25, .07), (lambda f: (xp[f], nP[f]), g3, 5, .15, .08)], 1 / 30, seat=(.006 if seat else False)))); xb = settle(xb); nB = [C.normals(x, bl['F']) for x in xb]
        s.sc_.x = None; ck = np.full(len(cu['P']), .0045); hd = get(s.iH); xc = np.array(list(run(s.sc_, tgt(cu), [(hd, ck + .006, 6, .2, .08), (lambda f: (xb[f], nB[f]), ck, 6, .25, .10)], 1 / 30, damp=.03))); xc = settle(xc)
        for k, x, g, sh in (('pants', xp, pa, s.sp), ('blouse', xb, bl, s.sb), ('curtain', xc, cu, s.sc_)):
            sm_ = lambda X: (lambda Y: Y + .55 * (sh.Sm @ Y - Y))(X + .55 * (sh.Sm @ X - X)); r = np.stack([inv_lbs(sm_(x[i]), g['W'], seq[i]) - g['P'] for i in range(skip, len(seq))]).astype('f4'); out[k] = r
        return out
if __name__ == '__main__':
    w = Wardrobe(); names = sys.argv[1].split(',')
    for nm in names:
        t = time.time(); a = pickle.load(open(f'{WK}act_{nm}.pkl', 'rb')); fr = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else None
        if fr: a = {**a, 'M': a['M'][:max(fr) + 1]}
        o = w.clip(a); np.savez(f'{WK}sim_{nm}.npz', **o); print(nm, {k: round(float(np.linalg.norm(v, axis=2).max()), 3) for k, v in o.items()}, round(time.time() - t, 1), flush=True)
