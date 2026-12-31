"""Cloth surface: weave of each fabric, seams, dashed stitching, ribbed knit, buttonholes, small worn creases. Baked per garment into colour, normal and roughness maps."""
import numpy as np, detail as D
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as G_, map_coordinates
from scipy.spatial import cKDTree
from cloth import quads
s01 = D.smooth01
def raster(g, S, extra=None):
    """garment position (metres) for every texel; the sewn-on swatches are left out"""
    F, U = quads(g['sizes'], g['fv'], g['fuv']); pv = np.zeros(len(g['P']), bool); pv[list(g.get('patch_v', []))] = True; ok = ~pv[np.maximum(F, 0)].any(1); F, U = F[ok], U[ok]; q = F[:, 3] >= 0; T = np.concatenate([F[:, :3], F[q][:, [0, 2, 3]]]); Ut = np.concatenate([U[:, :3], U[q][:, [0, 2, 3]]]); X = g['uv'][Ut] * [S, -S] + [0, S]; A = g['P'] if extra is None else np.concatenate([g['P'], extra], 1); o = np.zeros((S, S, A.shape[1]), np.float32); hit = np.zeros((S, S), np.float32); D._raster(X.astype(float), T.astype(np.int64), A.astype(np.float32), o, hit); return o, hit > 0
def dashes(d, off, w, length, gap, mm, Gx, Gy, X, Y):
    """stitches at distance off (mm) from a piece edge: distance field d, its direction (Gx, Gy)"""
    t = (-Gy * X + Gx * Y) * mm; a = np.exp(-((d - off) / (w * .55)) ** 2); p = (t / (length + gap)) % 1; return a * s01(0, .12, p) * s01(length / (length + gap), length / (length + gap) - .12, p)
def bake(g, own, lm, cfg, S, mmuv, joints, out, colour):
    """own: cut piece of every texel, lm > 0 inside a piece; joints: neck, hands, elbows, knees (metres). colour: float image S x S x 3 (changed and returned)"""
    f = {**dict(kind='twill', pitch=1.5, depth=.10, crease=.55, seam=1., rough=.84, stitch=[], ribs=[], pill=0., fuzz=.0), **cfg}; mm = mmuv * 1000 / S; Pm, ok = raster(g, S); P = Pm * 1000; y, x = np.mgrid[:S, :S].astype(np.float32); r = np.random.default_rng(7); wn = r.normal(0, 1, (S, S)).astype(np.float32); h = np.zeros((S, S), np.float32)
    u, v = x * mm, y * mm; p = f['pitch']; k = f['kind']; p = max(p, 3.2 * mm)
    if k == 'twill': h += f['depth'] * (np.abs(((u + v) / p) % 1 * 2 - 1) - .5)
    elif k == 'plain': h += f['depth'] * .5 * (np.sin(u / p * 6.2832) * np.sign(np.sin(v / p * 3.1416)) + np.sin(v / p * 6.2832) * np.sign(np.sin(u / p * 3.1416)))
    elif k == 'cord': h += f['depth'] * 2.2 * (np.abs(np.cos(u / p * 3.1416)) ** .6 - .6)
    elif k == 'knit': a = (u / p) % 1; h += f['depth'] * 1.4 * np.abs(np.cos((v / (p * .8) + np.where(a < .5, a, 1 - a) * 1.1) * 3.1416)) * np.abs(np.sin(a * 6.2832)) ** .6
    elif k == 'shell': h += .02 * G_(wn, 1.2)
    n = lambda q, c, s: D.noise((q / c).astype(np.float32), ok, 1., s); h += wn * .018 + G_(wn, 1.5) * .05 * (1 + f['fuzz'])
    # worn creases: narrow curved folds near elbows, knees, waist
    zone = np.zeros((S, S), np.float32)
    for c, rad, w in joints['zones']: zone = np.maximum(zone, w * np.exp(-(np.linalg.norm(Pm - c, axis=2) / rad) ** 2))
    q = P + 14 * np.dstack([n(P, 55., 3), n(P, 55., 4), n(P, 55., 5)]); arm = (np.abs(P[..., 0]) > joints['sho'] * 1000)[..., None]; st = np.where(arm, q * np.array([1 / 17., 1 / 52., 1 / 52.]), q * np.array([1 / 58., 1 / 19., 1 / 58.])); c1 = D.noise(st.astype(np.float32), ok, 1., 11); c2 = D.noise((st * 2.1).astype(np.float32), ok, 1., 12); cr = (1 - np.abs(c1)) ** 5 * .9 + (1 - np.abs(c2)) ** 6 * .35; cw = np.full((S, S), f['crease'], np.float32)
    for pcs, val in f.get('crease_by', []): cw[np.isin(own, pcs)] = val
    h += cw * (zone + .10) * G_(cr.astype(np.float32), 1.6) * 1.5
    # seams and stitching
    big = own.copy(); n_ = np.bincount(own[own >= 0].ravel()); tiny = np.isin(own, np.where(n_ < .0022 * S * S)[0]) | (own < 0); ix = edt(tiny, return_distances=False, return_indices=True); lab = np.where(tiny & (edt(tiny) < 60 * S / 4096), own[ix[0], ix[1]], own); edge = np.zeros((S, S), bool); edge[:, 1:] |= lab[:, 1:] != lab[:, :-1]; edge[1:] |= lab[1:] != lab[:-1]; edge |= (lm == 0) & (edt(lm == 0) > 10 * S / 4096); d = edt(~edge).astype(np.float32); ds = G_(d, 2.); gy, gx = np.gradient(ds); gl = np.hypot(gx, gy) + 1e-6; gx, gy = gx / gl, gy / gl; d *= mm
    h -= f['seam'] * .55 * np.exp(-(d / 1.0) ** 2) - f['seam'] * .22 * np.exp(-((d - 2.6) / 1.4) ** 2); colour *= (1 - .22 * f['seam'] * np.exp(-(d / 1.1) ** 2))[..., None]
    for pcs, offs, col, w in f['stitch']:
        m = np.isin(own, pcs)
        for o_ in offs: s = dashes(d, o_, w, 2.6, 1.1, mm, gx, gy, x, y) * m; h += s * .20 - .16 * np.exp(-((d - o_) / 1.3) ** 2) * m; colour = colour * (1 - .85 * s[..., None]) + np.array(col, np.float32) * (.85 * s)[..., None]
    # ribbed knit bands: (axis point fn)
    for kind, a_, width in f['ribs']:
        if kind == 'hem': dist = (P[..., 1] - a_ * 1000); ph = np.arctan2(P[..., 0], P[..., 2] - joints['hips'][2] * 1000) * 150 / 3.4; m = np.isin(own, joints['torso'])
        elif kind == 'cuff': dist = a_ * 1000 - np.abs(P[..., 0]); hd = joints['hand']; ph = np.arctan2(P[..., 1] - hd[1] * 1000, P[..., 2] - hd[2] * 1000) * 36 / 3.0; m = np.isin(own, joints['sleeve'])
        else: dist = cKDTree(joints['collar']).query(Pm.reshape(-1, 3), workers=4)[0].reshape(S, S) * 1000; ph = np.arctan2(P[..., 0], P[..., 2] - joints['neck'][2] * 1000) * 70 / 3.0; m = np.isin(own, joints['torso'])
        b = m * s01(width * 1000 + .6, width * 1000 - .6, dist); rib = np.cos(ph * 6.2832) if False else (np.abs((ph % 1) * 2 - 1)) ** .8; h = h * (1 - .8 * b) + b * (rib * .75 + .5); line = m * np.exp(-((dist - width * 1000) / .9) ** 2); h -= line * .7; colour *= (1 - .16 * b * (1 - rib) - .22 * line)[..., None]
    for c, w_ in joints.get('holes', []):                                 # buttonhole beside every front button
        dx, dy = (P[..., 0] - c[0] * 1000) * np.sign(w_), P[..., 1] - c[1] * 1000; m = np.isin(own, joints['torso']) * (np.abs(P[..., 2] - c[2] * 1000) < 25); s = m * s01(-1, 0, dx) * s01(17.5, 16.5, dx); a = s * np.exp(-(dy / .45) ** 2); b = s * np.exp(-((np.abs(dy) - 1.15) / .6) ** 2); h += b * .28 - a * .5; colour *= (1 - .55 * a)[..., None]; colour = colour * (1 + .10 * b * (np.sin(dx * 7) * .5 + .5))[..., None]
    if f['pill']: a, _, q2 = D.worley(P.astype(np.float32), ok, 7., 41); h += f['pill'] * np.exp(-(a / .10) ** 2) * (q2 > .72)
    colour *= (1 + .05 * n(P, 90., 21) * f.get('uneven', 1.) - .10 * np.clip(zone * (cr - .35), 0, 1))[..., None]
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * mm); gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * mm); N = np.dstack([-gx, gy, np.ones_like(h)])
    if f.get('photo') is not None:                                       # keep the relief of the garment's own normal photo
        q = np.asarray(Image.open(f['photo']).convert('RGB').resize((S, S), Image.BICUBIC)).astype(np.float32) / 127.5 - 1; q[..., 2] = np.maximum(q[..., 2], .3); N[..., :2] += q[..., :2] / q[..., 2:] * f.get('photo_k', 1.)
    N /= np.linalg.norm(N, axis=2, keepdims=True); N[lm == 0] = (0, 0, 1); N[S - int(S * .02):, :int(S * .49)] = (0, 0, 1); Image.fromarray(((N * .5 + .5) * 255 + .5).astype('u1')).save(out + '_n.jpg', quality=93)
    for pcs, val in f.get('rough_by', []): f['rough'] = np.where(np.isin(own, pcs), val, f['rough'])
    ro = np.clip(f['rough'] + .05 * n(P, 30., 33) - .05 * zone, .1, 1); r8 = (ro * 255).astype('u1'); Image.fromarray(np.dstack([np.full_like(r8, 255), r8, np.zeros_like(r8)])).resize((S // 4, S // 4), Image.BOX).save(out + '_r.jpg', quality=92); return colour
