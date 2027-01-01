"""Country grandmother: body, aged face sculpt and expressions. Metres, y up, +z front, sole at 0."""
import sys, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'person2'), os.path.join(HERE, '..'), '/home/user/work/act']
WK = os.environ.get('G_WORK', '/home/user/work/g/'); os.makedirs(WK, exist_ok=True)
import mocap_retarget                                                   # the local stand-in, before the other folders are on the path
import mhbody as M, cloth as C, detail as D
from rig2 import Rig2, lbs, inv_lbs, nrm
from scipy.spatial.transform import Rotation as R
s01 = D.smooth01
HEIGHT = 1.535                                                          # stretched out; with the bent back she stands at about 1.48
MACRO = dict(gender='female', height=.25, muscle=.30, weight=.50, race=(('asian', 1.),), age={'old': 1.})
FACE = {'cheek/cheek-volume-decr': .50, 'cheek/cheek-inner-decr': .35, 'cheek/cheek-bones-incr': .60, 'cheek/cheek-trans-down': .2, 'forehead/forehead-temple-decr': .45, 'forehead/forehead-scale-vert-decr': .35, 'head/head-age-incr': .30, 'head/head-oval': .55, 'head/head-fat-decr': .1,
        'eyes/eye-bag-incr': .40, 'eyes/eye-bag-height-incr': .2, 'eyes/eye-eyefold-angle-down': .65, 'eyes/eye-corner2-down': .55, 'eyes/eye-height3-decr': .35, 'eyes/eye-scale-incr': .10, 'eyes/eye-push1-in': .15, 'eyes/eye-epicanthus-in': .4,
        'nose/nose-scale-horiz-incr': .30, 'nose/nose-point-width-incr': .45, 'nose/nose-flaring-incr': .25, 'nose/nose-point-up': .25, 'nose/nose-hump-decr': .35, 'nose/nose-greek-decr': .35, 'nose/nose-width1-incr': .35, 'nose/nose-scale-vert-decr': .35, 'nose/nose-scale-depth-decr': .55, 'nose/nose-volume-decr': .15,
        'mouth/mouth-lowerlip-volume-decr': .65, 'mouth/mouth-upperlip-volume-decr': .80, 'mouth/mouth-upperlip-height-decr': .45, 'mouth/mouth-lowerlip-height-decr': .30, 'mouth/mouth-trans-backward': .50, 'mouth/mouth-philtrum-volume-decr': .5, 'mouth/mouth-laugh-lines-in': .5, 'mouth/mouth-angles-down': .15, 'mouth/mouth-scale-horiz-incr': .10,
        'chin/chin-prominent-incr': .25, 'chin/chin-jaw-drop-incr': .25, 'chin/chin-height-decr': .30, 'chin/chin-width-decr': .25, 'chin/chin-bones-decr': .5, 'eyebrows/eyebrows-trans-up': .35, 'eyebrows/eyebrows-angle-up': .25,
        'ears/ear-scale-decr': .25, 'ears/ear-lobe-incr': .25, 'ears/ear-wing-decr': .5, 'neck/neck-scale-horiz-decr': .45, 'neck/neck-scale-depth-decr': .2, 'neck/neck-double-incr': .15,
        'breast/breast-volume-vert-down': .6, 'breast/breast-trans-down': .7, 'stomach/stomach-pregnant-incr': .18, 'stomach/stomach-tone-decr': .6, 'torso/torso-vshape-decr': .6, 'torso/torso-scale-vert-decr': .25, 'armslegs/hand-fingers-diameter-incr': .25, 'armslegs/upperarm-fat-decr': .3}
def mix_of(d):
    N = M.pack('targets.pack')[0]['targets']; o = {}
    for k, w in d.items():
        if k in N: o[k] = o.get(k, 0) + w; continue
        g, n = k.split('/', 1)
        for s in 'lr': assert f'{g}/{s}-{n}' in N, k; o[f'{g}/{s}-{n}'] = o.get(f'{g}/{s}-{n}', 0) + w
    return o
ASYM = {'eyes/l-eye-height2-decr': .18, 'eyes/r-eye-corner2-down': .2, 'cheek/l-cheek-volume-decr': .2, 'mouth/mouth-trans-in': .10, 'nose/nose-trans-out': .08, 'eyes/r-eye-eyefold-angle-down': .2}
def body():
    """-> V (decimetres, MakeHuman layout), scale factor used"""
    mix = M.macro(**MACRO); mix.update(mix_of(FACE))
    for k, v in ASYM.items(): mix[k] = mix.get(k, 0) + v
    V = M.morph(mix); b = M.base_mesh(V); k = b['regions'] != 255; h = V[k, 1].max() - V[k, 1].min(); sc = HEIGHT * 10 / h; V = V * sc
    J = M.joints(V); B, W, _ = M.weights()                                    # the whole body was shrunk: the head goes back to an adult's size
    i = [n for n, x in enumerate(B) if not x.startswith(('upper', 'lower', 'foot', 'toe', 'wrist', 'finger', 'meta', 'spine', 'clav', 'shoulder', 'root', 'pelvis', 'breast', 'neck'))]; w = W[:, i].sum(1).clip(0, 1)[:, None]; c = J['head____head']; V = V + (V - c) * .045 * w
    return V, sc
# ---------------------------------------------------------------- neutral face coordinates
_n = None
def neutral():
    """every vertex on one neutral head: mm, origin between the eyes (the frame detail.py uses)"""
    global _n
    if _n is None: V = M.morph(M.macro(race=(('asian', .75), ('caucasian', .25)))); e = M.joints(V)['eye.L____head'] / 10; _n = (V / 10 - [0, e[1], e[2]]) * 1000
    return _n
def lines(x, y, z):
    """list of creases: (points, width mm, depth mm, kind). x >= 0 side is mirrored by the caller when kind has 's'"""
    L = []
    for k, (y0, w, dp) in enumerate(((27, 22, .45), (34.5, 33, .8), (42.5, 37, 1.0), (50.5, 36, .9), (58, 30, .6))): L.append(([(-w, y0 - 3.2 + k % 2), (-w * .55, y0 + 1.4), (-w * .12, y0 - .9), (w * .15, y0 - .6), (w * .6, y0 + 1.8 - k % 2), (w, y0 - 3)], 1.5, dp, 'c'))
    L += [([(6.0, 8), (6.8, 17), (5.6, 27)], 1.4, 1.0, 's'), ([(10.5, 15), (11.5, 21), (10.8, 27)], 1.1, .5, 's'), ([(-6, 4.5), (0, 3.2), (6, 4.5)], 1.2, .7, 'c'), ([(-7, -2), (0, -3.4), (7, -2)], 1., .45, 'c')]
    for a, l, dp in ((28, 15, .5), (12, 19, .85), (-4, 21, 1.0), (-20, 20, .95), (-37, 18, .7), (-54, 15, .5)):
        t = np.radians(a); L.append(([(48, a * .13), (48 + l * .5 * np.cos(t), a * .13 + l * .55 * np.sin(t)), (48 + l * np.cos(t), a * .13 + l * 1.15 * np.sin(t) - 1.)], 1.15, dp, 's'))
    L += [([(15, -7), (21, -13.5), (31, -16.5), (41, -14), (47, -8)], 1.5, 1.15, 's'), ([(17, -11), (24, -18), (34, -21.5), (45, -18)], 1.3, .75, 's'), ([(20, -17), (29, -24), (40, -26), (50, -21)], 1.2, .5, 's'), ([(17, 9.5), (25, 13.8), (36, 13.5), (46, 7.5), (52, 1)], 1.3, .8, 's')]
    L += [([(14.5, -27), (20, -34), (26.5, -44), (31, -55), (33.5, -66), (32.5, -76)], 2.1, 2.3, 's'), ([(33, -50), (38, -60), (40.5, -72), (39, -86)], 1.9, 1.05, 's'), ([(42, -47), (46.5, -58), (48, -71), (46, -86)], 1.8, .75, 's'), ([(51, -44), (55, -56), (56, -70), (53, -84)], 1.7, .55, 's'),
          ([(25.5, -71), (28.5, -79), (29, -89), (26, -99)], 1.9, 1.7, 's'), ([(-13, -88.5), (-5, -86), (5, -86), (13, -88.5)], 1.7, 1.0, 'c')]
    for k, (x0, dx) in enumerate(((2.6, .2), (6.2, .8), (10, 1.6), (14, 2.6), (18, 3.8))): L.append(([(x0 + dx * .9, -51.5 - k * .35), (x0 + dx * .3, -57), (x0, -63.5 - k * .2)], .95, .62 - .04 * k, 's'))
    for x0, dx in ((4, .4), (9, 1.2), (14.5, 2.6), (19, 4)): L.append(([(x0, -75.5), (x0 + dx * .6, -80), (x0 + dx, -84)], .95, .42, 's'))
    return L
def _far(P): return np.ones(len(P), bool)
def sculpt(Pn, core=False):
    """height (mm) of the aged relief at neutral points Pn (n,3). core=True: only the sharp bottoms of the creases, for the normal map"""
    x, y, z = Pn.T.astype(np.float64); n = len(x); sh = lambda a: a.reshape(-1, 1)
    ok = np.ones((n, 1), bool); q = Pn.astype(np.float32).reshape(n, 1, 3); n1 = D.noise(q, ok, 16., 5)[:, 0]; n2 = D.noise(q, ok, 6., 8)[:, 0]; n3 = D.noise(q, ok, 9., 15)[:, 0]
    fr = s01(-34, -8, z) ; X = x + 1.6 * n1 + .5 * n2; Y = y + 1.5 * n3 + .45 * n2; h = np.zeros(n); cr = np.zeros(n)
    for pts, w, dp, k in lines(x, y, z):
        for sg in ((1, -1) if k == 's' else (1,)):
            p = np.array(pts, float); f = .88 if sg < 0 else 1.; m = D.seg(sh(X * sg), sh(Y), p, w * (.5 if core else 1.25))[:, 0]; f0 = s01(-46, -22, z) if p[:, 0].max() > 44 else fr; h -= f * dp * m * f0 * (.5 if core else 1.); cr = np.maximum(cr, m * f0 * min(dp, 1.4))
            if not core: m2 = D.seg(sh(X * sg), sh(Y), p, w * 3.2)[:, 0]; h += f * dp * .36 * (m2 - m * .6) * f0
    if core: return h, cr
    for sg in (1, -1):
        g = lambda cx, cy, rx, ry, a=0.: np.exp(-(((X * sg - cx) * np.cos(a) + (Y - cy) * np.sin(a)) / rx) ** 2 - ((-(X * sg - cx) * np.sin(a) + (Y - cy) * np.cos(a)) / ry) ** 2)
        h += fr * (1.5 * g(30, -11.5, 13, 4.2) - 1.3 * g(36, -23, 15, 5, -.25) + 1.5 * g(22.5, -44, 5.5, 13, .45) * (X * sg > 0) + 1.9 * g(35, -90, 7, 11, .2) - 1.7 * g(47, -52, 9, 16, .15) + 1.0 * g(37, 9, 13, 3.6, -.28)) + s01(-60, -30, z) * (-1.6 * g(61, 24, 11, 15))      # eye pouch, tear trough, cheek fold, jowl, hollow cheek, heavy lid, temple
    nk = s01(-106, -122, y) * s01(-60, -30, z)                            # neck: two cords, loose rings
    for cx, a in ((9, 2.6), (-10, 2.3), (27, 1.6), (-26, 1.7)): h += nk * a * np.exp(-((X - cx - .10 * (y + 120) * np.sign(cx) * -1) / 4.2) ** 2)
    for k, y0 in enumerate((-124, -133, -143, -154, -166)): h -= nk * (.9 if k % 2 else 1.3) * np.exp(-((Y - y0 - .004 * x * x + 2.5 * n1) / 1.9) ** 2)
    h += fr * .35 * n2 * s01(20, -20, y) * s01(-110, -90, y) + .30 * n3 * fr
    return h, cr
# ---------------------------------------------------------------- expressions
def both(*l): return [(k.replace('*', s), w) for k, w in l for s in ((('left', 'right')) if '*' in k else ('',))]
EXPR = {
 'smile': both(('mouth-corner-puller', 1.05), ('mouth-upward-retraction', .25), ('eye-*-slit', .55), ('nose-*-dilatation', .2)),
 'angry': both(('eyebrows-*-down', 1.45), ('eye-*-slit', .12), ('nose-compression', .6), ('nose-*-elevation', .8), ('nose-*-dilatation', .6), ('mouth-part-later', .42), ('mouth-depression-retraction', .45), ('mouth-depression', .35), ('neck-platysma', .9)),
 'sad': both(('eyebrows-*-inner-up', 1.25), ('mouth-depression', 1.1), ('eye-*-slit', .25)),
 'surprised': both(('eyebrows-*-up', 1.1), ('eyebrows-*-inner-up', .4), ('mouth-open', .42), ('eye-*-opened-up', .9)),
 'crying': both(('eyebrows-*-inner-up', 1.3), ('eye-*-slit', .95), ('mouth-depression-retraction', .75), ('mouth-open', .28), ('nose-compression', .6), ('neck-platysma', .4)),
 'flinch': both(('eye-*-closure', .9), ('eyebrows-*-down', .9), ('mouth-retraction', .8), ('mouth-parling', .3), ('nose-compression', .8), ('neck-platysma', .5))}
NAMES = list(EXPR)
def extra_lines(k):
    """folds that only appear with an expression: deepened creases (points, width, depth, kind)"""
    nl = ([(14.5, -27), (20, -34), (26.5, -44), (31, -55), (33.5, -66), (32.5, -76)], 2.1, 1., 's'); gl = [([(5.2, 6), (6.2, 16), (5.2, 28)], 1.5, 1., 's'), ([(10.5, 11), (11.5, 19), (10.5, 27)], 1.3, .7, 's'), ([(-7, 3), (0, 1.2), (7, 3)], 1.4, 1.1, 'c')]; fh = [([(-34, y), (-12, y + 2), (0, y - 1), (13, y + 2), (34, y)], 1.7, .8, 'c') for y in (31, 39, 47, 55)]; bunny = [([(4, -4), (9, -9), (14, -17)], 1.2, .8, 's'), ([(5, -10), (10, -15), (14, -23)], 1.1, .6, 's')]; crow = [([(48, a * .13), (48 + 10 * np.cos(np.radians(a)), a * .13 + 11 * np.sin(np.radians(a))), (48 + 21 * np.cos(np.radians(a)), a * .13 + 24 * np.sin(np.radians(a)))], 1.3, .8, 's') for a in (25, 8, -8, -26, -44)]; ue = [([(15, -8), (23, -15), (34, -17.5), (46, -11)], 1.5, .8, 's')]; mar = [([(25.5, -71), (29, -79), (30, -89), (27, -99)], 2., .9, 's')]
    sc = lambda L, f: [(p, w, d * f, q) for p, w, d, q in L]
    return dict(smile=sc([nl], 1.3) + sc(crow, 1.1) + sc(ue, 1.1), angry=sc(gl, 2.0) + sc(bunny, 1.5) + sc([(nl[0], 3.2, 1., 's')], 1.0) + sc(ue, .8) + sc([(mar[0][0], 3., .9, 's')], .5), sad=sc(fh[1:3], 1.) + sc(mar, 1.2) + sc([nl], .5), surprised=sc(fh, 1.5), crying=sc(gl, 1.1) + sc(fh[:2], .8) + sc([nl], 1.6) + sc(crow, 1.2) + sc(ue, 1.2) + sc(bunny, 1.), flinch=sc(gl, 1.4) + sc(bunny, 1.3) + sc(crow, 1.5) + sc(ue, 1.3) + sc([nl], .9))[k]
def relief(Pn, L):
    x, y, z = Pn.T.astype(float); h = np.zeros(len(x)); fr = s01(-40, -14, z); sh = lambda a: a.reshape(-1, 1)
    for p, w, d, k in L:
        for sg in ((1, -1) if k == 's' else (1,)): m = D.seg(sh(x * sg), sh(y), p, w * 1.25)[:, 0]; m2 = D.seg(sh(x * sg), sh(y), p, w * 3.4)[:, 0]; h += fr * d * (-m + .5 * (m2 - m * .6))
    return h
def expressions(sc):
    """{name: (base-vertex offsets in decimetres)}"""
    Z = M.morph({}); return {k: (M.morph({f'expression/units/asian/{t}': 0 for t, _ in l} | _sum(l)) - Z) * sc * 1.045 for k, l in EXPR.items()}
def _sum(l):
    o = {}
    for t, w in l: o['expression/units/asian/' + t] = o.get('expression/units/asian/' + t, 0) + w
    return o
class Head:
    pass
def skin_mesh(V, fl, drop=None):
    """head at two subdivision steps with the sculpted relief, hands + rest at one. -> dict piece -> (P, F, UV, W-matrix S on base vertices, morphs)"""
    b = M.base_mesh((V - [0, fl, 0]) / 10); F, U = C.quads(b['sizes'], b['fv'], b['fuv']); keep = b['regions'] != 255
    if drop is not None: keep = keep & ~drop
    ok = keep[F].all(1); F, U = F[ok], U[ok]; uv = b['uv'][U]; hr = D.HEAD; uc = uv.mean(1); isH = (uc[:, 0] > hr[0]) & (1 - uc[:, 1] < hr[1] + hr[3]) & (1 - uc[:, 1] > hr[1]); return b, F, uv, isH
