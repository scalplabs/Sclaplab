"""The suit man: how each cut piece of the suit is allowed to move."""
from person import *
import cloth as C
def smooth01(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
PARTS = {                                                              # which cut pieces (uv islands) of each garment are what
 'male_elegantsuit01': dict(back=[5], front=[2, 4], slv=[7, 8, 9, 10], trs=[0, 1], fixed=[3, 6, 17, 18, 19, 20], ride=[21, 22], crease=1),
 'male_casualsuit03': dict(back=[2], front=[3, 4], slv=[5, 6, 7, 8], trs=[9, 10], fixed=[0, 1], crease=1),
 'male_casualsuit05': dict(back=[2], front=[0, 1, 3, 9], slv=[6, 12], trs=[19, 20], fixed=[15, 16, 17, 18], patch=[4, 5, 7, 8, 10, 11, 13, 14]),
 'male_casualsuit02': dict(back=[2], front=[3], slv=[4, 5], trs=[0, 1], fixed=[], loose=1),
 'male_casualsuit06': dict(back=[0], front=[1], slv=[2, 3], trs=[4, 5], fixed=[], loose=1),
 'female_elegantsuit01': dict(back=[3], front=[4, 5], slv=[6, 7, 8, 9], trs=[], skirt=[0], fixed=[1, 2])}
def suit(rig, g, b, W, sh, level=1, opt=None):
    """g: garment dict in bind pose. -> adds F, UVc, S-subdivided P, W, leash, gap, grow, cand"""
    ch, on = charts(g); nm = rig.names; ia = nm.index; Wg = g['W'].copy(); P = g['P']; y = P[:, 1]; ax = np.abs(P[:, 0]); hip = rig.P['hips'][1]; sho = rig.P['upper_arm.L']; kn = rig.P['shin.L'][1]
    opt = opt or {}; q_ = {**dict(patch=[], skirt=[], trs=[]), **PARTS[g['name']]}; is_ = lambda k: np.isin(ch, q_[k])
    patch = is_('patch') | np.isin(ch, q_.get('ride', [])) | np.isin(np.arange(len(P)), g.get('patch_v', [])); back = is_('back') & ~patch; fr = is_('front') | patch; tor = back | fr; slv, trs, skt, fixed = (is_(k) & ~patch for k in ('slv', 'trs', 'skirt', 'fixed'))
    for d in 'LR': w = Wg[tor, ia('upper_arm.' + d)] * .25; Wg[tor, ia('upper_arm.' + d)] -= w; Wg[tor, ia('shoulder.' + d)] += w; w = Wg[tor, ia('thigh.' + d)] * (0. if opt.get('long') else .5); Wg[tor, ia('thigh.' + d)] -= w; Wg[tor, ia('hips')] += w
    if opt.get('long'):                                                 # the skirt of a long coat hangs from the hips, a little wider at the hem, and only leans after the legs
        P = P.copy(); m = (tor | patch) & (y < hip + .10); lo_ = y[tor].min(); k = smooth01(hip + .06, hip - .14, y[m]); s_ = 1 / (1 + np.exp(-P[m, 0] / .05)); tgt = np.zeros((m.sum(), len(nm))); tgt[:, ia('hips')] = .62; tgt[:, ia('thigh.L')] = .38 * s_; tgt[:, ia('thigh.R')] = .38 * (1 - s_)
        Wg[m] = Wg[m] * (1 - k[:, None]) + tgt * k[:, None]; c_ = rig.P['hips'] + [0, 0, .005]; f_ = 1 + opt.get('flare', .13) * np.clip((hip + .08 - y[m]) / (hip + .08 - lo_), 0, 1) ** 1.1
        P[m, 0] *= f_; P[m, 2] = c_[2] + (P[m, 2] - c_[2]) * f_; y = P[:, 1]; ax = np.abs(P[:, 0])
    if skt.any():                                                       # one skirt for two legs: soft split between left and right, and below the knee it bends down with the shins
        m = skt & (y < hip - .04); k = smooth01(hip - .04, hip - .22, y[m]); lr = 1 / (1 + np.exp(-P[m, 0] / .055)); f_ = .62 * smooth01(kn + .07, kn - .11, y[m]); tgt = np.zeros((m.sum(), len(nm)))
        tgt[:, ia('hips')] = .10; tgt[:, ia('thigh.L')] = .90 * lr * (1 - f_); tgt[:, ia('thigh.R')] = .90 * (1 - lr) * (1 - f_); tgt[:, ia('shin.L')] = .90 * lr * f_; tgt[:, ia('shin.R')] = .90 * (1 - lr) * f_; Wg[m] = Wg[m] * (1 - k[:, None]) + tgt * k[:, None]
    L = np.full(len(P), .03)
    neck = rig.P['neck'][1]
    L[tor] = .004 + .026 * (1 - smooth01(hip + .12, hip + .40, y[tor])) + .050 * (1 - smooth01(hip - .06, hip + .14, y[tor])) + .012 * (1 - smooth01(neck - .22, neck - .02, y[tor])) * back[tor]
    if q_.get('loose') or opt.get('loose'): L[tor] = .004 + .034 * (1 - smooth01(neck - .20, neck - .04, y[tor]))                  # no lapel to hold it
    else: L[fr] = np.minimum(L[fr], .004 + .10 * np.maximum(ax[fr] - .05, 0) + .070 * (1 - smooth01(hip - .04, hip + .14, y[fr])))      # lapels and button line stay put
    s = np.abs(P[slv, 0]); sx = sho[0]; wr = rig.P['hand.L'][0]; L[slv] = .008 + .032 * smooth01(sx + .00, sx + .10, s) * (1 - .55 * smooth01(wr - .07, wr, s))
    e_ = np.exp(-((s - rig.P['forearm.L'][0] + .03) / .10) ** 2); L[slv] *= 1 - .30 * e_                                              # no bag behind the elbow
    L[trs] = np.where(y[trs] > hip + .06, 0, .004 + .030 * (1 - smooth01(hip - .12, hip + .06, y[trs])))
    short = bool(trs.any() and P[trs, 1].min() > kn + .03)
    hem = np.abs(P[:, 0]) * slv; L[slv] = np.minimum(L[slv], .005 + .16 * np.maximum(rig.P['hand.L'][0] + .012 - np.abs(P[slv, 0]), 0)); lo = P[trs, 1].min() if trs.any() else 0; L[trs] = np.minimum(L[trs], .006 + .075 * np.maximum(y[trs] - lo - .03, 0))
    if short: L[trs] = np.where(y[trs] > hip + .03, 0, .004 + .050 * smooth01(hip + .02, lo + .02, y[trs]))
    if skt.any(): top = y[skt].max(); L[skt] = .10 * smooth01(top - .10, top - .45, y[skt]) + .07 * smooth01(kn + .05, kn - .12, y[skt]); L[skt & (y > top - .10)] = 0
    if opt.get('long'): L[tor] = np.maximum(L[tor], .20 * (1 - smooth01(hip - .22, hip + .02, y[tor])))
    L[fixed] = 0
    grow = np.zeros(len(P)); grow[slv] = .012; grow[trs] = .003 * smooth01(kn - .16, kn - .02, y[trs]) * (1 - smooth01(hip - .15, hip - .05, y[trs])); grow[back & (y < neck - .1)] = .008
    if short: grow[trs] = .03 * smooth01(hip - .02, lo + .03, y[trs])
    if opt.get('slack'): grow[slv] = opt['slack'] * 1.4; grow[tor] = opt['slack'] * (1 - .8 * smooth01(neck - .16, neck - .06, y[tor])); grow[trs] = np.maximum(grow[trs], opt['slack'] * .45)
    P = P.copy()                                                       # pressed crease down the front and back of each trouser leg
    for d in ('LR' if q_.get('crease') and opt.get('crease', 1) else ''):
        sg = 1 if d == 'L' else -1; a, k_, f = rig.P['thigh.' + d], rig.P['shin.' + d], rig.P['foot.' + d]; m = np.where(trs & (P[:, 0] * sg > .02) & (P[:, 1] < hip - .06))[0]; yy = P[m, 1]
        cx = np.where(yy > k_[1], np.interp(yy, [k_[1], a[1]], [k_[0], a[0]]), np.interp(yy, [f[1], k_[1]], [f[0], k_[0]])); cz = np.where(yy > k_[1], np.interp(yy, [k_[1], a[1]], [k_[2], a[2]]), np.interp(yy, [f[1], k_[1]], [f[2], k_[2]])) + .005
        dx, dz = P[m, 0] - cx, P[m, 2] - cz; r = np.hypot(dx, dz) + 1e-6; e = np.exp(-(dx / .016) ** 2) * smooth01(hip - .06, hip - .16, yy); P[m, 2] += np.sign(dz) * .009 * e; P[m, 0] -= dx * .10 * np.clip(np.abs(dz) / r, 0, 1)
    if trs.any() and not short: lo = P[trs, 1].min(); up_ = .016 * smooth01(kn, lo, P[:, 1]) * trs if False else .016 * np.clip((kn - P[:, 1]) / (kn - lo), 0, 1) * trs; P[:, 1] += up_          # hem just touches the shoe
    for d in ('LR' if trs.any() and not short else ''):                                # legs fall straight: the hem keeps the width of the leg above it, a little wider still
        sg = 1 if d == 'L' else -1; k_, f = rig.P['shin.' + d], rig.P['foot.' + d]; m = np.where(trs & (P[:, 0] * sg > 0) & (P[:, 1] < kn + .03))[0]; yy = P[m, 1]; lo_ = yy.min(); cx = np.interp(yy, [f[1], k_[1]], [f[0], k_[0]]); cz = np.interp(yy, [f[1], k_[1]], [f[2], k_[2]]); ymid = (yy > lo_ + .055) & (yy < lo_ + .13); r = np.hypot(P[m, 0] - cx, P[m, 2] - cz); R0 = np.percentile(r[ymid], 60); bins = np.linspace(lo_, lo_ + .10, 9); prof = np.array([np.percentile(r[np.abs(yy - q) < .012], 60) if (np.abs(yy - q) < .012).sum() > 4 else R0 for q in bins]); t_ = np.clip((kn + .02 - yy) / (kn + .02 - lo_), 0, 1); fac = np.where(yy < lo_ + .10, np.maximum(R0 / np.interp(yy, bins, prof), 1.), 1.) * (1 + opt.get('flare', .12) * t_); P[m, 0] = cx + (P[m, 0] - cx) * fac; P[m, 2] = cz + (P[m, 2] - cz) * fac
    F, U = C.quads(g['sizes'], g['fv'], g['fuv']); UV = g['uv'][np.maximum(U, 0)]; n = len(P); X = [P, Wg, L[:, None], grow[:, None], ch[:, None].astype(float)]; seam = np.array([len(o) > 1 for o in on], float)
    if (~trs).any() and trs.any(): ok = ~((trs[F] | (F < 0)).all(1) & (y[F].min(1) > min(hip + .03, y[tor].min() + (.24 if opt.get('long') else .075)))); F, UV = F[ok], UV[ok]                # trouser top hidden by the jacket
    if q_.get('patch') and fixed.any():                                # open jacket over a shirt: drop the shirt where the jacket always hides it, sink the rest a little
        lo_ = [c for c in q_['fixed'] if (ch == c).any() and y[ch == c].min() < neck - .25]; sf = np.isin(ch, lo_); NN = C.normals(P, F); jt = np.where(tor & ~patch)[0]; d_, j_ = C.cKDTree(P[jt]).query(P); up = ((P[jt[j_]] - P) * NN).sum(1); cov = sf & (((np.abs(P[:, 0]) > .085) | (y > neck - .10) & (np.abs(P[:, 0]) > .080)) & (d_ < .06)); ok = ~((cov[F] | (F < 0)).all(1)); F, UV = F[ok], UV[ok]
        P = P - NN * (.006 * sf * smooth01(.045, .075, np.abs(P[:, 0])))[:, None]; X[0] = P
    lab = np.stack([tor, slv, trs, fixed, seam > 0, patch, skt], 1).astype(float)
    for _ in range(level): S, F, UV = C.subdivide(F, n, UV); n = S.shape[0]; X = [S @ x for x in X]; lab = S @ lab
    us = np.unique(F[F >= 0]); rm = np.full(n, -1); rm[us] = np.arange(len(us)); F = np.where(F >= 0, rm[F], -1); X = [x[us] for x in X]; lab = lab[us]
    P, Wg, L, grow, _ = X; Wg = np.maximum(Wg, 0); Wg = np.where(Wg >= np.sort(Wg, 1)[:, -4:-3], Wg, 0); Wg /= Wg.sum(1, keepdims=True); grow = grow[:, 0]; L = L[:, 0]; L[lab[:, 3] > .3] = 0; L[L < 1e-4] = 0
    tor, slv, trs = (lab[:, i] > .5 for i in range(3)); patch, skt = lab[:, 5] > .5, lab[:, 6] > .5
    Fb, _ = C.quads(b['sizes'], b['fv']); use = np.zeros(len(b['P']), bool); use[Fb[b['keep'][Fb].all(1)]] = True; Fb = Fb[b['keep'][Fb].all(1)]
    Fs, _ = C.quads(sh['sizes'], sh['fv']); BP = np.concatenate([b['P'], sh['P']]); BW = np.concatenate([W, sh['W']]); BF = np.concatenate([Fb, np.where(Fs >= 0, Fs + len(b['P']), -1)]); nb_ = len(b['P'])
    dom = np.array(nm)[W.argmax(1)]; arm = np.array([d.split('.')[0] in ('upper_arm', 'forearm', 'hand') or d.startswith('f_') for d in dom]); BN = C.normals(BP, BF)
    z = np.zeros(sh['P'].shape[0], bool); own = np.r_[use, z]; shoe = np.r_[np.zeros(nb_, bool), ~z]; trunk = np.r_[use & ~arm, z]
    cl = C.Cloth(P, F, L, np.zeros(len(P)), grow=grow, tension=.95, compress=.45, shear=.30, bend=.14, fr=.3, damp=.02)
    cl.candidates(P, BP, [(np.ones(len(P), bool), own), (slv & (np.minimum(*(np.linalg.norm(P - rig.P['upper_arm.' + d], axis=1) for d in 'LR')) > .15), trunk & (np.minimum(*(np.linalg.norm(BP - rig.P['upper_arm.' + d], axis=1) for d in 'LR')) > .15)), (trs & (P[:, 1] < P[trs, 1].min() + .035 if trs.any() else trs), shoe)])
    j = cl.cand[:, 0, 0]; h = ((P - BP[j]) * BN[j]).sum(1); cl.gap = np.where(L > 0, np.clip(h * .6, .002, .014), -1.); lowj = tor & (P[:, 1] < hip + .12) & (L > 0); cl.gap[lowj] = np.maximum(cl.gap[lowj], .002 + .016 * (1 - smooth01(hip + .02, hip + .12, P[lowj, 1])))
    if opt.get('long'):                                                # buttoned almost to the hem: both front edges are held together, the last hand's width stays open
        hem_ = P[tor, 1].min(); fr_ = np.where(tor & (np.abs(P[:, 0]) < .045) & (P[:, 2] > rig.P['hips'][2]) & (P[:, 1] < hip + .02) & (P[:, 1] > hem_ + .17))[0]; a_, b_ = fr_[P[fr_, 0] > .0], fr_[P[fr_, 0] <= .0]
        if len(a_) and len(b_): e_, q_j = C.cKDTree(P[b_]).query(P[a_]); k_ = e_ < .03; pr = np.stack([a_[k_], b_[q_j[k_]]], 1); o_, st_ = C.color(pr, len(P)); pr = pr[o_]; cl.sets.append((pr.astype(np.int64), st_.astype(np.int64), np.linalg.norm(P[pr[:, 0]] - P[pr[:, 1]], axis=1), np.full(len(pr), .95), np.full(len(pr), .8)))
    ti = np.where(trs)[0]; ji = np.where(tor & (L > 0) & (P[:, 1] < (P[trs, 1].max() if trs.any() else -9) + .03))[0]
    if len(ti) and len(ji): cl.over = (ji, ti[C.cKDTree(P[ti]).query(P[ji], k=200 if opt.get('long') else 40)[1]], .011 if opt.get('long') else .005)
    if opt.get('long') and len(ti):                                     # legs as round slices, measured on the trousers
        J_ = np.where(tor & (L > 0) & (P[:, 1] < hip + .02))[0]; z0 = rig.P['hips'][2]; rg = []; R_ = []
        for d, sg in (('L', 1), ('R', -1)):
            ys = np.linspace(hip - .06, kn - .16, 11); leg = np.where((b['P'][:, 0] * sg > .0) & np.array([n_.split('.')[0] in ('thigh', 'shin') for n_ in dom]))[0]; tl = ti[P[ti, 0] * sg > 0]; r1 = []; r2 = []
            for y_ in ys: a_ = leg[np.abs(b['P'][leg, 1] - y_) < .022]; c_ = b['P'][a_].mean(0); w_ = tl[np.abs(P[tl, 1] - y_) < .02]; r1.append(a_); r2.append(np.percentile(np.hypot(P[w_, 0] - c_[0], P[w_, 2] - c_[2]), 92))
            rg.append(r1); R_.append(r2)
        R_ = np.array(R_); R_[:, 0] = np.minimum(R_[:, 0], .086); R_[:, 1] = np.minimum(R_[:, 1], .096); cl.caps = dict(rings=rg, R=R_, J=J_, side=np.clip((P[J_, 2] - z0) / .05, -1, 1)); print('leg radii', np.round(R_[0], 3))
    if patch.any(): cl.w[patch] = 0; bi = np.where(tor & ~patch)[0]; cl.ride = (np.where(patch)[0], bi[C.cKDTree(P[bi]).query(P[patch], k=16)[1]])
    def zone(X):                                                       # shoulders + armpits, hips + crotch
        z = np.zeros(len(X))
        for n, r in (('upper_arm.L', .17), ('upper_arm.R', .17), ('thigh.L', .16), ('thigh.R', .16)): z = np.maximum(z, 1 - smooth01(r * .6, r, np.linalg.norm(X - rig.P[n], axis=1)))
        return z
    mT, mB = Mush(P, F, Wg, 36, zone(P) * (lab[:, 3] < .3)), Mush(BP, BF, BW, 14, zone(BP) * own)
    from scipy.sparse import coo_matrix, diags; q = F[:, 3] >= 0; e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[q][:, [2, 3]], F[q][:, [3, 0]]]); e = np.concatenate([e, e[:, ::-1]]); A_ = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(P),) * 2).tocsr(); A_.data[:] = 1; dg = np.maximum(np.asarray(A_.sum(1)).ravel(), 1); Sm = diags(1 / dg) @ A_; low_ = (tor * (1 - smooth01(hip - .10, hip + .06, P[:, 1])) if opt.get('long') else 0 * P[:, 0]) + (skt * .6 if skt.any() else 0)
    return dict(Sm=Sm, low=low_[:, None], mT=mT, mB=mB, P=P, W=Wg, F=F, UV=UV, leash=L, cl=cl, BP=BP, BW=BW, BF=BF, mat=g['mat'], lab=lab)
def frames(s, Mxs):
    for M_ in Mxs:
        B = s['mB'](lbs(s['BP'], s['BW'], M_), M_); yield s['mT'](lbs(s['P'], s['W'], M_), M_), B, C.normals(B, s['BF'])
