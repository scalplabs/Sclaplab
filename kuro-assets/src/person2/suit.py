"""The suit man: how each cut piece of the suit is allowed to move."""
from person import *
import cloth as C
def smooth01(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def suit(rig, g, b, W, sh, level=1):
    """g: garment dict in bind pose. -> adds F, UVc, S-subdivided P, W, leash, gap, grow, cand"""
    ch, on = charts(g); nm = rig.names; ia = nm.index; Wg = g['W'].copy(); P = g['P']; y = P[:, 1]; ax = np.abs(P[:, 0]); hip = rig.P['hips'][1]; sho = rig.P['upper_arm.L']; kn = rig.P['shin.L'][1]
    tor = np.isin(ch, [2, 4, 5]); slv = np.isin(ch, [7, 8, 9, 10]); trs = np.isin(ch, [0, 1]); fixed = np.isin(ch, [3, 6, 17, 18, 19, 20])
    for d in 'LR': w = Wg[tor, ia('upper_arm.' + d)] * .25; Wg[tor, ia('upper_arm.' + d)] -= w; Wg[tor, ia('shoulder.' + d)] += w; w = Wg[tor, ia('thigh.' + d)] * .5; Wg[tor, ia('thigh.' + d)] -= w; Wg[tor, ia('hips')] += w
    L = np.full(len(P), .03)
    back = ch == 5; fr = np.isin(ch, [2, 4]); neck = rig.P['neck'][1]
    L[tor] = .004 + .026 * (1 - smooth01(hip + .12, hip + .40, y[tor])) + .050 * (1 - smooth01(hip - .06, hip + .14, y[tor])) + .012 * (1 - smooth01(neck - .22, neck - .02, y[tor])) * back[tor]
    L[fr] = np.minimum(L[fr], .004 + .10 * np.maximum(ax[fr] - .05, 0) + .070 * (1 - smooth01(hip - .04, hip + .14, y[fr])))      # lapels and button line stay put
    s = np.abs(P[slv, 0]); sx = sho[0]; wr = rig.P['hand.L'][0]; L[slv] = .008 + .032 * smooth01(sx + .00, sx + .10, s) * (1 - .55 * smooth01(wr - .07, wr, s))
    L[trs] = np.where(y[trs] > hip + .06, 0, .004 + .030 * (1 - smooth01(hip - .12, hip + .06, y[trs])))
    hem = np.abs(P[:, 0]) * slv; L[slv] = np.minimum(L[slv], .005 + .16 * np.maximum(rig.P['hand.L'][0] + .012 - np.abs(P[slv, 0]), 0)); lo = P[trs, 1].min(); L[trs] = np.minimum(L[trs], .012 + .085 * np.maximum(y[trs] - lo - .02, 0))
    L[fixed] = 0
    grow = np.zeros(len(P)); grow[slv] = .026; grow[trs] = .003 * smooth01(kn - .16, kn - .02, y[trs]) * (1 - smooth01(hip - .15, hip - .05, y[trs])); grow[back & (y < neck - .1)] = .008
    P = P.copy()                                                       # pressed crease down the front and back of each trouser leg
    for d in 'LR':
        sg = 1 if d == 'L' else -1; a, k_, f = rig.P['thigh.' + d], rig.P['shin.' + d], rig.P['foot.' + d]; m = np.where(trs & (P[:, 0] * sg > .02) & (P[:, 1] < hip - .06))[0]; yy = P[m, 1]
        cx = np.where(yy > k_[1], np.interp(yy, [k_[1], a[1]], [k_[0], a[0]]), np.interp(yy, [f[1], k_[1]], [f[0], k_[0]])); cz = np.where(yy > k_[1], np.interp(yy, [k_[1], a[1]], [k_[2], a[2]]), np.interp(yy, [f[1], k_[1]], [f[2], k_[2]])) + .005
        dx, dz = P[m, 0] - cx, P[m, 2] - cz; r = np.hypot(dx, dz) + 1e-6; e = np.exp(-(dx / .016) ** 2) * smooth01(hip - .06, hip - .16, yy); P[m, 2] += np.sign(dz) * .009 * e; P[m, 0] -= dx * .10 * np.clip(np.abs(dz) / r, 0, 1)
    F, U = C.quads(g['sizes'], g['fv'], g['fuv']); UV = g['uv'][np.maximum(U, 0)]; n = len(P); X = [P, Wg, L[:, None], grow[:, None], ch[:, None].astype(float)]; seam = np.array([len(o) > 1 for o in on], float)
    if (~trs).any() and trs.any(): ok = ~((trs[F] | (F < 0)).all(1) & (y[F].min(1) > min(hip + .03, y[tor].min() + .075))); F, UV = F[ok], UV[ok]                # trouser top hidden by the jacket
    lab = np.stack([tor, slv, trs, fixed, seam > 0], 1).astype(float)
    for _ in range(level): S, F, UV = C.subdivide(F, n, UV); n = S.shape[0]; X = [S @ x for x in X]; lab = S @ lab
    us = np.unique(F[F >= 0]); rm = np.full(n, -1); rm[us] = np.arange(len(us)); F = np.where(F >= 0, rm[F], -1); X = [x[us] for x in X]; lab = lab[us]
    P, Wg, L, grow, _ = X; Wg = np.maximum(Wg, 0); Wg /= Wg.sum(1, keepdims=True); grow = grow[:, 0]; L = L[:, 0]; L[lab[:, 3] > .3] = 0; L[L < 1e-4] = 0
    tor, slv, trs = (lab[:, i] > .5 for i in range(3))
    Fb, _ = C.quads(b['sizes'], b['fv']); use = np.zeros(len(b['P']), bool); use[Fb[b['keep'][Fb].all(1)]] = True; Fb = Fb[b['keep'][Fb].all(1)]
    Fs, _ = C.quads(sh['sizes'], sh['fv']); BP = np.concatenate([b['P'], sh['P']]); BW = np.concatenate([W, sh['W']]); BF = np.concatenate([Fb, np.where(Fs >= 0, Fs + len(b['P']), -1)]); nb_ = len(b['P'])
    dom = np.array(nm)[W.argmax(1)]; arm = np.array([d.split('.')[0] in ('upper_arm', 'forearm', 'hand') or d.startswith('f_') for d in dom]); BN = C.normals(BP, BF)
    z = np.zeros(sh['P'].shape[0], bool); own = np.r_[use, z]; shoe = np.r_[np.zeros(nb_, bool), ~z]; trunk = np.r_[use & ~arm, z]
    cl = C.Cloth(P, F, L, np.zeros(len(P)), grow=grow, tension=.95, compress=.45, shear=.30, bend=.14, fr=.3, damp=.02)
    cl.candidates(P, BP, [(np.ones(len(P), bool), own), (slv & (np.minimum(*(np.linalg.norm(P - rig.P['upper_arm.' + d], axis=1) for d in 'LR')) > .15), trunk & (np.minimum(*(np.linalg.norm(BP - rig.P['upper_arm.' + d], axis=1) for d in 'LR')) > .15)), (trs & (P[:, 1] < .3), shoe)])
    j = cl.cand[:, 0, 0]; h = ((P - BP[j]) * BN[j]).sum(1); cl.gap = np.where(L > 0, np.clip(h * .6, .002, .014), -1.); lowj = tor & (P[:, 1] < hip + .12) & (L > 0); cl.gap[lowj] = np.maximum(cl.gap[lowj], .002 + .016 * (1 - smooth01(hip + .02, hip + .12, P[lowj, 1])))
    ti = np.where(trs)[0]; ji = np.where(tor & (L > 0) & (P[:, 1] < P[trs, 1].max() + .03))[0]
    if len(ti) and len(ji): cl.over = (ji, ti[C.cKDTree(P[ti]).query(P[ji], k=40)[1]], .005)
    def zone(X):                                                       # shoulders + armpits, hips + crotch
        z = np.zeros(len(X))
        for n, r in (('upper_arm.L', .17), ('upper_arm.R', .17), ('thigh.L', .16), ('thigh.R', .16)): z = np.maximum(z, 1 - smooth01(r * .6, r, np.linalg.norm(X - rig.P[n], axis=1)))
        return z
    mT, mB = Mush(P, F, Wg, 36, zone(P) * (lab[:, 3] < .3)), Mush(BP, BF, BW, 14, zone(BP) * own)
    return dict(mT=mT, mB=mB, P=P, W=Wg, F=F, UV=UV, leash=L, cl=cl, BP=BP, BW=BW, BF=BF, mat=g['mat'], lab=lab)
def frames(s, Mxs):
    for M_ in Mxs:
        B = s['mB'](lbs(s['BP'], s['BW'], M_), M_); yield s['mT'](lbs(s['P'], s['W'], M_), M_), B, C.normals(B, s['BF'])
