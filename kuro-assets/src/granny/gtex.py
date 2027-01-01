"""Printed cloth, quilted hat, wood, rubber: colour + normal maps drawn in real centimetres."""
from gwear import *
from PIL import ImageDraw, ImageFilter
def normal(h, mm, path, size=None):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * mm); gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * mm); N = np.dstack([-gx, gy, np.ones_like(h)]); N /= np.linalg.norm(N, axis=2, keepdims=True); im = Image.fromarray(((N * .5 + .5) * 255 + .5).clip(0, 255).astype('u1')); (im.resize((im.width // 2, im.height // 2), Image.LANCZOS) if im.width > 3000 else im).save(path, quality=90)
def save(C_, path): Image.fromarray(C_.clip(0, 255).astype('u1')).save(path, quality=90)
def petals(d, x, y, r, a, n, col, mid, k=.52, ss=1):
    for i in range(n): t = a + i * 2 * np.pi / n; cx, cy = x + np.cos(t) * r * .55, y + np.sin(t) * r * .55; q = np.arange(14) * 2 * np.pi / 14; ex, ey = np.cos(q) * r * .48, np.sin(q) * r * k * .72; d.polygon([(cx + u * np.cos(t) - v * np.sin(t), cy + u * np.sin(t) + v * np.cos(t)) for u, v in zip(ex, ey)], fill=col)
    d.ellipse([x - r * .2, y - r * .2, x + r * .2, y + r * .2], fill=mid)
def leaf(d, x, y, r, a, col):
    q = np.linspace(0, 1, 9); w = np.sin(np.pi * q) * r * .22; u = q * r; p = [(u_, w_) for u_, w_ in zip(u, w)] + [(u_, -w_) for u_, w_ in zip(u[::-1], w[::-1])]; d.polygon([(x + a_ * np.cos(a) - b * np.sin(a), y + a_ * np.sin(a) + b * np.cos(a)) for a_, b in p], fill=col)
def scatter(S, cell, seed, jit=.34):
    r = np.random.default_rng(seed); n = int(S / cell) + 2; return [((i + .5 * (j % 2) + r.uniform(-jit, jit)) * cell, (j + r.uniform(-jit, jit)) * cell * .9, r) for j in range(int(n / .9) + 1) for i in range(n)]
def bloom(S, m, base, kinds, cell, seed, dots=None):
    """S pixels for m metres; kinds: list of (radius cm, petals, colours, centre, leaf colour)"""
    im = Image.new('RGB', (S, S), base); d = ImageDraw.Draw(im); px = S / (m * 100)
    if dots:
        for x, y, r in scatter(S, dots[0] * px, seed + 9): q = dots[1] * px * r.uniform(.7, 1.3); d.ellipse([x - q, y - q, x + q, y + q], fill=dots[2])
    for x, y, r in scatter(S, cell * px, seed):
        R_, n, cols, mid, lf = kinds[r.choice(len(kinds), p=[k[5] for k in kinds])] if len(kinds[0]) > 5 and False else kinds[r.integers(len(kinds))]; a = r.uniform(0, 6.3); R_ = R_ * px * r.uniform(.85, 1.15)
        for k in range(3 if r.random() < .6 else 2): leaf(d, x, y, R_ * 1.9, a + k * 2.1 + .4, lf)
        petals(d, x, y, R_, a, n, cols[r.integers(len(cols))], mid); petals(d, x, y, R_ * .55, a + .5, n, tuple(int(c * .88) for c in cols[0]), mid)
        bx, by = x + np.cos(a + 1.1) * R_ * 2.0, y + np.sin(a + 1.1) * R_ * 2.0; petals(d, bx, by, R_ * .42, a, 5, cols[-1], mid)
    return np.asarray(im.filter(ImageFilter.GaussianBlur(.9))).astype(np.float32)
def weave(S, mm, pitch, depth, seed=2):
    y, x = np.mgrid[:S, :S].astype(np.float32) * mm; p = max(pitch, 3.2 * mm); r = np.random.default_rng(seed); w = r.normal(0, 1, (S, S)).astype(np.float32); return depth * .5 * (np.sin(x / p * 6.283) * np.sign(np.sin(y / p * 3.1416)) + np.sin(y / p * 6.283) * np.sign(np.sin(x / p * 3.1416))) + w * .012 + G_(w, 2.) * .05, w
def crush(S, mm, cell, seed, depth):
    """soft little creases of washed cotton"""
    y, x = np.mgrid[:S, :S].astype(np.float32) * mm; P = np.dstack([x, y, 0 * x]).astype(np.float32); ok = np.ones((S, S), bool); n = D.noise(P, ok, cell * 2.3, seed + 3); q = P + (n * cell * .5)[..., None]; a = (1 - np.abs(D.noise(q * np.array([1, .45, 1], np.float32), ok, cell, seed))) ** 5; b = (1 - np.abs(D.noise(q * np.array([.5, 1, 1], np.float32), ok, cell * 1.4, seed + 1))) ** 6; return -depth * G_(a * .6 + b * .6, 1.5) * (.6 + .6 * n)
def islands(g, S):
    """seam distance (mm) from the cut edges in the texture"""
    im = Image.new('I', (S, S), 0); d = ImageDraw.Draw(im); U = g['UV'] * [S, -S] + [0, S]; pc = g.get('piece')
    for i, u in enumerate(U): d.polygon([tuple(x) for x in u], fill=int(pc[i]) + 1 if pc is not None else 1)
    a = np.asarray(im); return distance_transform_edt(a > 0), a
def line(d, off, w): return np.exp(-((d - off) / w) ** 2)
def dash(t, l=2.6, g=1.2): p = (t / (l + g)) % 1; return s01(0, .1, p) * s01(l / (l + g), l / (l + g) - .1, p)
def blouse_tex(g, S):
    m = g['size']; mm = m * 1000 / S; C0 = bloom(S, m, (172, 152, 200), [(1.02, 5, [(238, 232, 244), (226, 214, 238)], (222, 186, 96), (116, 128, 128)), (.78, 6, [(126, 88, 160), (146, 108, 178)], (232, 214, 150), (132, 142, 146)), (.55, 5, [(214, 150, 186), (236, 232, 244)], (200, 160, 90), (120, 134, 130))], 3.0, 3, (1.1, .07, (206, 194, 224))); e, lab = islands(g, S); e = e * mm; y, x = np.mgrid[:S, :S].astype(np.float32) * mm; y = S * mm - y; h, w = weave(S, mm, 1.1, .05); h += crush(S, mm, 17., 5, .55); ins = lab > 0
    h -= .5 * line(e, 0, 1.1) * ins - .16 * line(e, 3, 1.6) * ins; st = line(e, 6., .45) * dash(x + y) * ins; h += .18 * st - .12 * line(e, 6, 1.4) * ins; C0 *= (1 - .22 * line(e, 0, 1.6) * ins)[..., None]; cx = .64 * 1000      # placket on the front of the body pieces
    fr = np.isin(lab, (1, 2)) & (np.abs(x - cx) < 60)
    for o, s in ((16, 1), (-16, 1)): h += fr * (.28 * s01(-.8, .8, (x - cx + 16) ) * s01(.8, -.8, x - cx - 16) * (o > 0)); h += fr * (.15 * line(x - cx, o * .8, .45) * dash(y) - .10 * line(x - cx, o * .8, 1.3)); C0 *= (1 - .16 * fr * line(x - cx, o + np.sign(o) * .6, 1.2))[..., None]
    for px0 in (cx - 118, cx + 118):                                      # two patch pockets low on the front
        bx = np.maximum(np.abs(x - px0) - 52, np.abs(y - 105) - 58); f_ = lab == 1; h += f_ * .45 * s01(.8, -.8, bx); h += f_ * (.15 * line(bx, -4, .45) * dash(x + y) - .1 * line(bx, -4, 1.3)); C0 *= (1 - f_ * .22 * line(bx, .8, 1.3))[..., None]; hm = f_ * (bx < 0); h += hm * (.2 * line(y, 105 + 58 - 18, .5) * dash(x) - .12 * line(y, 145, 1.3))
    for k, (v0) in ((4, .90), (5, .90)): sl = lab == k; v = y - (v0 * 1000); L = y[sl].max() if sl.any() else 0; c = L - y; el = sl * s01(30, 24, c) * s01(4, 8, c); h += el * .30 * np.abs(np.sin(c * .55)); C0 *= (1 - .12 * el * (np.sin(c * .55) ** 2))[..., None]
    C0 *= (1 + .030 * G_(w, 1.) + .03 * D.noise(np.dstack([x, y, 0 * x]).astype(np.float32), ins, 60., 3))[..., None]; save(C0, WK + 'blouse_c.jpg'); normal(h, mm, WK + 'blouse_n.jpg')
def pants_tex(g, S):
    m = g['size']; mm = m * 1000 / S; C0 = bloom(S, m, (27, 33, 66), [(1.0, 5, [(206, 126, 142), (222, 160, 170)], (236, 206, 120), (64, 104, 108)), (.85, 5, [(206, 206, 214), (176, 184, 206)], (220, 180, 90), (70, 108, 104)), (.62, 6, [(112, 134, 192), (150, 166, 210)], (226, 196, 120), (58, 92, 104))], 3.1, 7, (.95, .05, (86, 100, 146))); e, lab = islands(g, S); e = e * mm; y, x = np.mgrid[:S, :S].astype(np.float32) * mm; h, w = weave(S, mm, 1.0, .035); h += crush(S, mm, 21., 15, .50); ins = lab > 0; h -= .4 * line(e, 0, 1.1) * ins; C0 *= (1 - .3 * line(e, 0, 1.6) * ins)[..., None]; Y = S * mm - y; lo = (1.03 + .22 - (.828 - .125 - .091 - .03 )) * 1000
    yy = Y[ins].min(); c = Y - yy; el = ins * s01(34, 27, c) * s01(5, 9, c); h += el * .30 * np.abs(np.sin(c * .5)); C0 *= (1 + .03 * G_(w, 1.))[..., None]; save(C0, WK + 'pants_c.jpg'); normal(h, mm, WK + 'pants_n.jpg')
def hat_tex(S):
    m = 1.0; mm = m * 1000 / S; y, x = np.mgrid[:S, :S].astype(np.float32) * mm; Y = S * mm - y; im = bloom(S, m, (232, 206, 208), [(.42, 5, [(214, 142, 158), (226, 166, 178)], (236, 214, 150), (160, 182, 160)), (.36, 5, [(250, 244, 244), (246, 236, 238)], (226, 190, 120), (168, 188, 168))], 2.5, 11, (1.25, .05, (244, 228, 230))); plain = np.ones_like(im) * np.array([236., 216, 217]); un = ((Y > 343) & (Y < 455))[..., None]; C0 = np.where(un, plain, im); h, w = weave(S, mm, .9, .045); h += crush(S, mm, 15., 25, .30); br = (Y > 219) & (Y < 455)
    for b0 in (220, 345):
        v = Y - b0; r = (v > 4) & (v < 106); p = (v / 9.) % 1; h += r * (-.30 * np.exp(-((p - .5) / .09) ** 2) + .20 * np.exp(-((p - .5) / .05) ** 2) * dash(x, 2.2, 1.)); C0 *= (1 - .14 * r * np.exp(-((p - .5) / .09) ** 2))[..., None]; ed = s01(95, 97, v) * s01(107, 105, v); C0 = C0 * (1 - ed[..., None]) + np.array([206., 142, 156]) * ed[..., None]; h += ed * .35 - .3 * line(v, 96, .8)
    cr = Y < 172; u = (x / 620 * 6) % 1; du = np.minimum(u, 1 - u) * 620 / 6 * np.cos(np.clip(Y / 170, 0, 1) * 1.35); h += cr * (-.45 * line(du, 0, .9) + .2 * line(du, 2.2, 1.) + .14 * line(du, 4.4, .45) * dash(Y)); C0 *= (1 - cr * .18 * line(du, 0, 1.2))[..., None]; bd = (Y < 17); C0 = np.where(bd[..., None], np.array([206., 142, 156]) * (1 - .1 * line(Y, 17, 1.))[..., None], C0); h += bd * .3
    cu = Y > 515; q = Y - 520; C0 *= (1 + .0 * q)[..., None]; C0 *= (1 + .025 * G_(w, 1.))[..., None]; save(C0, WK + 'hat_c.jpg'); normal(h, mm, WK + 'hat_n.jpg')
def wood(S=1024):
    """u round the stick, v along it (bottom = rubber foot)"""
    H, W = S * 2, S // 2; y, x = np.mgrid[:H, :W].astype(np.float32); th = x / W * 2 * np.pi; v = 1 - y / H; P = np.dstack([np.cos(th) * 12, np.sin(th) * 12, v * 900 * .05]).astype(np.float32); ok = np.ones((H, W), bool); n1 = D.noise(P, ok, 3., 1); n2 = D.noise(P * np.array([1, 1, .5], np.float32), ok, .9, 2); n3 = D.noise(np.dstack([P[..., 0], P[..., 1], v * 900]).astype(np.float32), ok, 24., 3); g = .5 + .5 * np.sin(n1 * 7 + n2 * 2.); C0 = np.array([124., 74, 40]) * (1 + .22 * (g - .5) * 2 + .16 * n2 + .10 * n3)[..., None]; h = .05 * n2 + .05 * g
    r = np.random.default_rng(4)
    for vk in (.22, .33, .47, .60, .70): uk = r.uniform(0, 2 * np.pi); d = np.hypot(((th - uk + np.pi) % (2 * np.pi) - np.pi) * 12, (v - vk) * 900 * .9); k = np.exp(-(d / 4.2) ** 2); C0 *= (1 - .55 * k)[..., None]; h += .35 * np.exp(-(d / 6) ** 2) - .2 * np.exp(-(d / 2) ** 2)
    wear = s01(.80, .90, v); C0 *= (1 + .18 * wear)[..., None]; rb = v < .036; C0 = np.where(rb[..., None], np.array([34., 33, 33]) * (1 + .08 * n2)[..., None], C0); save(C0, WK + 'cane_c.jpg'); normal(h * 1., .15, WK + 'cane_n.jpg')
def sock(S=512): y, x = np.mgrid[:S, :S]; h = .25 * np.abs(np.sin(x / S * np.pi * 90)) + .1 * np.sin(y / S * np.pi * 160); C0 = np.array([206., 200, 190]) * (.92 + .08 * np.abs(np.sin(x / S * np.pi * 90)))[..., None]; save(C0, WK + 'socks_c.jpg'); normal(h, .6, WK + 'socks_n.jpg')
if __name__ == '__main__':
    V, sc, fl, rig, W = bare(); S = 4096 if 'fast' not in sys.argv else 2048; blouse_tex(blouse(rig, W), S); pants_tex(pants(rig, W), S); hat_tex(S); wood(); sock()
