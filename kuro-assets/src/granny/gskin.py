"""Skin maps of the grandmother: weathered colour, age spots, creases, crepe; head 4096, hands 2048, body 1536."""
from gbody import *
import os
from PIL import Image
from scipy.ndimage import gaussian_filter as G_, distance_transform_edt, binary_erosion
TX = M.A + 'textures/'; PHOTO = TX + 'skin_old_asian_female.jpg'
LINE = [(0, .070), (20, .069), (38, .060), (52, .047), (64, .032), (76, .010), (88, -.012), (100, -.014), (110, .018), (120, .026), (132, .004), (145, -.034), (180, -.056)]      # hairline: height over the eyes (m) by angle
HANDS = (.352, .79, .418, .21); FULL = (0., 0., 1., 1.)
def photo(rect, W, H):
    im = Image.open(PHOTO).convert('RGB'); s = im.size[0]; return np.asarray(im.crop((int(rect[0] * s), int(rect[1] * s), int((rect[0] + rect[2]) * s), int((rect[1] + rect[3]) * s))).resize((W, H), Image.BICUBIC)).astype(np.float32)
blur = lambda C, s: np.dstack([G_(C[..., i], s) for i in range(C.shape[2])])
def ridges(P, ok, cell, seed, sharp=5):
    """thin dark lines of a wrinkled surface: 1 in the valley"""
    return (1 - np.abs(D.noise(P.astype(np.float32), ok, cell, seed))) ** sharp
def write(out, Cc, h, rough, ok, mm, S, big):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * mm); gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * mm); N = np.dstack([-gx, gy, np.ones_like(h)]); N /= np.linalg.norm(N, axis=2, keepdims=True); N[~ok] = (0, 0, 1)
    core = binary_erosion(ok, iterations=3); dd, (iy, ix) = distance_transform_edt(~core, return_indices=True); Cc, N, rough = Cc[iy, ix], N[iy, ix], rough[iy, ix]
    Image.fromarray(np.clip(Cc, 0, 255).astype('u1')).save(out + '_c.jpg', quality=93); Image.fromarray(((N * .5 + .5) * 255 + .5).clip(0, 255).astype('u1')).save(out + '_n.jpg', quality=94); r8 = (np.clip(rough, .2, 1) * 255).astype('u1'); Image.fromarray(np.dstack([np.full_like(r8, 255), r8, np.zeros_like(r8)])).resize((r8.shape[1] // 2, r8.shape[0] // 2), Image.BOX).save(out + '_r.jpg', quality=92)
TAN = np.array([176., 126, 93], np.float32)
def spots(Pm, ok, C, where, seed, cell, amount, col=(.60, .47, .38), size=.30):
    f, _, r = D.worley(Pm.astype(np.float32), ok, cell, seed); n = D.noise(Pm.astype(np.float32), ok, cell * .22, seed + 7); sz = size * (.35 + .9 * ((r * 53.) % 1) ** 2); m = s01(sz * 1.25, sz * .75, f + .07 * n) * (r < amount) * (.35 + .65 * ((r * 91.) % 1)) * where; return C * (1 - m[..., None] * (1 - np.array(col, np.float32)))
def head(S=4096, out=WK + 'head'):
    P, N, ok, mm = D.maps(D.HEAD, S); mm = float(mm); H, W = ok.shape; Pm = (P * 1000).astype(np.float32); x, y, z = Pm[..., 0], Pm[..., 1], Pm[..., 2]; ax = np.abs(x); k_ = S / 4096
    n30, n12, n5, n16 = (D.noise(Pm, ok, c, 31 + i) for i, c in enumerate((30., 12., 5., 1.6))); fr = s01(-30, -4, z)
    i = np.where(ok); hh, cr = sculpt(Pm[i], core=True); h = np.zeros((H, W)); h[i] = hh; crease = np.zeros((H, W)); crease[i] = cr
    # regions
    nose = np.exp(-(ax / 15) ** 2 - ((y + 32) / 20) ** 2) * fr; cheek = np.exp(-((ax - 38) / 19) ** 2 - ((y + 36) / 20) ** 2) * s01(-50, -20, z); side = s01(34, 50, ax) * s01(10, -5, y) * s01(-112, -95, y); mouth = np.exp(-(ax / 30) ** 2 - ((y + 72) / 17) ** 2) * fr; fore = s01(18, 30, y) * s01(-40, -10, z); under = np.exp(-((ax - 32) / 20) ** 2 - ((y + 14) / 11) ** 2) * fr; neck = s01(-100, -116, y); ear = s01(66, 72, ax) * s01(-30, -40, z) * s01(-62, -48, y)
    C = photo(D.HEAD, W, H); rg = C[..., 0] - C[..., 1]; box = s01(-56, -60, y) * s01(-88, -83, y) * s01(29, 24, ax) * s01(6, 14, z); lip = G_(np.clip((rg - np.percentile(rg[(box > .5) & ok], 52)) / 14, 0, 1) * box, 4.)
    # colour: only the broad tones of the photo, the small marks are made here
    lum = C.mean(2); d = y / 1000. ; az = np.degrees(np.arctan2(ax, (P[..., 2] + .085) * 1000)); l = np.array(LINE); marg = P[..., 1] - np.interp(az, l[:, 0], l[:, 1]); scalp = s01(-.006, .012, marg + .003 * n5)
    lo = blur(C, 14 * k_); mid = blur(C, 3 * k_) - lo; ck = (cheek > .7) & ok; ref = np.median(lo[ck], 0); stub = s01(42, 58, ax) * s01(-35, -60, z) + s01(-75, -95, z); keep = ((1 - scalp) * (1 - stub.clip(0, 1))); T = lo / ref; T = np.clip(T, .62, 1.25); T = 1 + (T - 1) * (.50 * keep)[..., None]; C = TAN * T + np.clip(mid, -25, 25) * (.9 * keep)[..., None]
    red = (.55 * nose + .8 * cheek * (.8 + .5 * n12) + .35 * ear + .30 * np.exp(-(ax / 18) ** 2 - ((y + 100) / 12) ** 2)).clip(0, 1.2); C *= 1 - np.array([.03, .16, .15], np.float32) * red[..., None]; C *= 1 - np.array([.10, .13, .10], np.float32) * (under * .45)[..., None]
    C *= 1 + np.array([.035, .05, .06], np.float32) * n30[..., None] + np.array([.03, .045, .05], np.float32) * n12[..., None] + np.array([.02, .032, .036], np.float32) * n5[..., None]
    C = C * (1 - lip[..., None] * .8) + np.array([150., 92, 80], np.float32) * (1 + .12 * n5 + .1 * n16)[..., None] * lip[..., None] * .8
    sp = (1 - lip) * (1 - .8 * np.exp(-((ax - 31) / 15) ** 2 - ((y - 1) / 9) ** 2)); C = spots(Pm, ok, C, sp * (.35 + .65 * s01(20, 45, ax)), 51, 13., .30, (.66, .53, .44), .32); C = spots(Pm, ok, C, sp, 61, 5.5, .22, (.70, .58, .49), .22); C = spots(Pm, ok, C, sp * s01(28, 50, ax), 71, 24., .22, (.70, .57, .47), .30); C = spots(Pm, ok, C, sp, 81, 2.7, .10, (.68, .55, .48), .20)
    v1, _, _ = D.worley((Pm * [1, .6, 1] + 2.2 * np.dstack([n5, n12, n5])).astype(np.float32), ok, 4.2, 91); v2 = D.worley((Pm + 1.2 * np.dstack([n16, n5, n16])).astype(np.float32), ok, 3.1, 95); vein = np.exp(-((v2[1] - v2[0]) / .05) ** 2) * (cheek * .8 + nose * .7) * (n12 > -.1); C *= 1 - np.array([.03, .16, .14], np.float32) * (vein * .55)[..., None]      # thread veins
    # relief of the small scale
    q = Pm + 2.0 * np.dstack([n5, n12, n5]); g1, g2, _ = D.worley((Pm + (n16 * .25)[..., None]).astype(np.float32), ok, .85, 9); net = np.exp(-((g2 - g1) / .15) ** 2)
    f1, _, rr = D.worley(Pm, ok, 1.1, 15); pore = np.exp(-(f1 / (.20 + .14 * rr)) ** 2) * (rr > .25) * np.clip(nose * .95 + cheek * .55 + .18, 0, 1) * (1 - lip)
    a1 = ridges(q * [1 / 2.6, 1 / 15., 1 / 2.6], ok, 1., 21, 6); a2 = ridges(q * [1 / 13., 1 / 2.7, 1 / 13.], ok, 1., 22, 6); dg = ridges(np.dstack([(q[..., 0] + q[..., 1]) / 2.9, (q[..., 0] - q[..., 1]) / 12., q[..., 2] / 7.]), ok, 1., 23, 6); dh = ridges(np.dstack([(q[..., 0] - q[..., 1]) / 2.9, (q[..., 0] + q[..., 1]) / 12., q[..., 2] / 7.]), ok, 1., 24, 6)
    sg = np.sign(x); fan = np.where(sg > 0, dh, dg); fan2 = np.where(sg > 0, dg, dh); eyeR = np.exp(-((ax - 46) / 22) ** 2 - ((y + 8) / 24) ** 2) * s01(-60, -30, z)
    small = a1 * (.95 * side + 1.0 * mouth * (1 - lip) + .25 * fore * .4 + .5 * neck) + a2 * (.55 * fore + .55 * neck + .25 * side + .45 * eyeR) + fan * (.55 * side + .75 * under + .3 * neck) + fan2 * (.35 * side + .45 * under + .35 * neck)
    small *= (1 - lip) * (1 - scalp) * (1 - ear); small *= .75 + .5 * n12
    lc = ridges(np.dstack([q[..., 0] / 1.5, q[..., 1] / 14., q[..., 2] / 9.]), ok, 1., 27, 5) * lip
    h += -.13 * small - .020 * net * (1 - lip) + .010 * n16 - pore * (.07 + .05 * rr) - .22 * lc; C *= (1 - np.array([.15, .19, .20], np.float32) * np.clip(small, 0, 1)[..., None] * .8); C *= (1 - np.array([.20, .30, .32], np.float32) * np.clip(crease, 0, 1.4)[..., None] * .62); C *= 1 - .13 * pore[..., None]; C *= 1 - .22 * lc[..., None]
    # scalp under the grey perm
    sc_ = np.array([172., 138, 112], np.float32) * (1 + .05 * n5 + .04 * n12)[..., None]; C = C * (1 - .85 * scalp[..., None]) + sc_ * .85 * scalp[..., None]
    rough = .56 - .07 * nose - .05 * fore - .10 * lip + .07 * pore + .05 * n5 + .09 * np.clip(small, 0, 1) + .12 * scalp; write(out, C, np.where(ok, h, 0), rough, ok, mm, S, True); return lip
def limbs(rect, S, out, hands):
    P, N, ok, mm = D.maps(rect, S); mm = float(mm); H, W = ok.shape; Pm = (P * 1000).astype(np.float32); x, y, z = Pm[..., 0], Pm[..., 1], Pm[..., 2]; C = photo(rect, W, H); lo = blur(C, 10 * S / 2048); mid = blur(C, 2 * S / 2048) - lo; n12, n5, n16 = (D.noise(Pm, ok, c, 131 + i) for i, c in enumerate((12., 5., 1.6))); ref = np.median(lo[ok], 0); h = np.zeros((H, W)); T = np.clip(lo / ref, .6, 1.2)
    if not hands: C = TAN + (np.array([196., 152, 121], np.float32) - TAN) * s01(-185, -290, y)[..., None]; n30 = D.noise(Pm, ok, 30., 31); n12, n5, n16 = (D.noise(Pm, ok, c, 32 + i) for i, c in enumerate((12., 5., 1.6))); C *= 1 + np.array([.035, .05, .06], np.float32) * n30[..., None] + np.array([.03, .045, .05], np.float32) * n12[..., None] + np.array([.02, .032, .036], np.float32) * n5[..., None]; C = spots(Pm, ok, C, np.ones((H, W)), 61, 5.5, .22, (.70, .58, .49), .22); q = Pm + 2.0 * np.dstack([n5, n12, n5]); a1 = ridges(q * [1 / 2.6, 1 / 15., 1 / 2.6], ok, 1., 21, 6); a2 = ridges(q * [1 / 13., 1 / 2.7, 1 / 13.], ok, 1., 22, 6); small = (.5 * a1 + .55 * a2) * (.75 + .5 * n12); h -= .13 * small; C *= (1 - np.array([.15, .19, .20], np.float32) * np.clip(small, 0, 1)[..., None] * .8); write(out, C, h, np.full((H, W), .60), ok, mm, S, False); return
    V = M.morph(M.macro(race=(('asian', .75), ('caucasian', .25)))); e0 = M.joints(V)['eye.L____head'] / 10 * [0, 1, 1]; J = {k: (v / 10 - e0) * 1000 for k, v in M.joints(V).items()}
    top = s01(.10, .55, N[..., 1]); palm = s01(.05, -.45, N[..., 1]); nail = np.zeros((H, W)); knk = np.zeros((H, W)); bone = np.zeros((H, W)); vein = np.zeros((H, W)); joint = np.zeros((H, W)); fing = np.zeros((H, W))
    for d, sg in (('L', 1), ('R', -1)):
        sl = np.where((x * sg > 440) & ok); p = Pm[sl]; nn = N[sl]; wr = J[f'wrist.{d}____head']; nl = np.zeros(len(p)); kk = nl.copy(); bo = nl.copy(); jo = nl.copy(); fi = nl.copy(); sd = []
        for f in range(1, 6):
            a = [J[f'finger{f}-{k}.{d}____head'] for k in (1, 2, 3)] + [J[f'finger{f}-3.{d}____tail']]
            for k in range(3):
                A, B = a[k], a[k + 1]; L = np.linalg.norm(B - A); u = (B - A) / L; t = (p - A) @ u; r = np.linalg.norm(p - A - t[:, None] * u, axis=1); near = np.exp(-(np.maximum(r - 9, 0) / 3) ** 2); upv = np.array([0, 1., 0]) - u * u[1]; up = s01(-.1, .45, nn @ upv) if f > 1 else s01(.1, .5, np.abs(nn[:, 1])); fi = np.maximum(fi, near * s01(-4, 4, t) * s01(L + 6, L, t))
                if k: c = sum(np.exp(-((t - o + .6 * n16[sl] + .5 * n5[sl]) / .55) ** 2) for o in (-5.2, -3.6, -2.1, -.7, .8, 2.3, 3.9, 5.4)); kk = np.maximum(kk, c * near * up * (1. if k == 1 else .8)); jo = np.maximum(jo, np.exp(-(t / 7) ** 2) * near * up); kk = np.maximum(kk, sum(np.exp(-((t - o) / .5) ** 2) for o in (-1., 1.)) * near * (1 - up) * .8)
                else: jo = np.maximum(jo, np.exp(-(np.linalg.norm(p - A, axis=1) / 10) ** 2) * up)
                if k == 2: nl = np.maximum(nl, s01(L - 9.5, L - 7.8, t) * near * s01(.72, .86, nn @ upv))
            A = a[0]; u = (A - wr); L = np.linalg.norm(u); u /= L; t = (p - wr) @ u; r = np.linalg.norm((p - wr - t[:, None] * u) * [1, 0, 1], axis=1)
            if f > 1: bo = np.maximum(bo, np.exp(-(r / 2.6) ** 2) * s01(.25 * L, .5 * L, t) * s01(L, .92 * L, t) * s01(.2, .6, nn[:, 1])); sd.append((A, wr))
        for (A1, _), (A2, _), wob in ((sd[0], sd[1], 5.), (sd[1], sd[2], -4.), (sd[2], sd[3], 4.)):      # veins on the back of the hand run between the cords
            a_, b_ = (A1 + A2) / 2, wr * .55 + (A1 + A2) / 2 * .45; c_ = wr + (b_ - wr) * -.5; u = (c_ - a_) / np.linalg.norm(c_ - a_); t = (p - a_) @ u; s_ = np.cross(u, [0, 1., 0]); off = (p - a_) @ s_ - wob * np.sin(t / 15.) - 1.5 * n12[sl]; vein[sl] = np.maximum(vein[sl], np.exp(-(off / 1.7) ** 2) * s01(-2, 8, t) * s01(85, 60, t) * s01(.25, .6, nn[:, 1]))
        nail[sl] = nl; knk[sl] = kk; bone[sl] = bo; joint[sl] = jo; fing[sl] = fi
    col = np.array([166., 117, 86], np.float32) * (1 - palm[..., None]) + np.array([186., 134, 106], np.float32) * palm[..., None]; C = col * (1 + (T - 1) * .45) + np.clip(mid, -16, 16) * .6; C *= 1 + np.array([.03, .05, .055], np.float32) * n12[..., None] + np.array([.02, .03, .03], np.float32) * n5[..., None]; C *= 1 - np.array([.06, .16, .14], np.float32) * joint[..., None]; C *= 1 - np.array([.16, .09, .03], np.float32) * (vein * .75)[..., None]
    w = top * (1 - nail); C = spots(Pm, ok, C, w, 151, 11., .42, (.63, .50, .41), .30); C = spots(Pm, ok, C, w, 161, 5., .30, (.68, .55, .46), .24)
    q = Pm + 1.6 * np.dstack([n5, n12, n5]); al = ridges(q * [1 / 9., 1 / 2.2, 1 / 2.2], ok, 1., 41, 6); ac = ridges(q * [1 / 2.0, 1 / 7., 1 / 9.], ok, 1., 42, 6); g1, g2, _ = D.worley(Pm, ok, 1.5, 43); net = np.exp(-((g2 - g1) / .16) ** 2); cre = (al * .7 + ac * 1.0) * (.35 + .65 * top) * (1 - nail)
    h += -.15 * cre - .035 * net * (1 - nail) - .24 * knk * (1 - nail) + .75 * bone * (1 - fing) + .85 * vein * (1 - fing * .7); C *= (1 - np.array([.16, .21, .22], np.float32) * np.clip(cre, 0, 1)[..., None] * .7); C *= (1 - np.array([.16, .22, .24], np.float32) * np.clip(knk, 0, 1)[..., None] * .8)
    C = C * (1 - .7 * nail[..., None]) + np.array([196., 156, 132], np.float32) * (1 + .05 * n16)[..., None] * .7 * nail[..., None]; h += nail * .05 * np.sin(z * 5.5); rough = .60 - .20 * nail + .04 * n5; write(out, C, h, rough, ok, mm, S, True)
if __name__ == '__main__':
    import time; t = time.time(); f = 2 if 'fast' in sys.argv else 1; head(4096 // f); print('head', time.time() - t); limbs(HANDS, 2048 // f, WK + 'hands', True); limbs(FULL, 1536 // f, WK + 'skin', False); print(time.time() - t)
