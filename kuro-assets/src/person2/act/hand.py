"""Hands of a KURO person: every finger joint by angle, and a solver that closes the fingers on an object without going into it."""
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.optimize import least_squares
nrm = lambda v: v / np.linalg.norm(v, axis=-1, keepdims=True)
F4 = ('index', 'middle', 'ring', 'pinky'); rad = np.radians
KEYS = [f'{f}_{a}' for f in F4 for a in ('s', '1', '2', '3')] + ['thumb_x', 'thumb_y', 'thumb_z', 'thumb_2', 'thumb_3']
LO = dict(s=-14, **{'1': -20, '2': 0, '3': -4}, thumb_x=-50, thumb_y=-50, thumb_z=-50, thumb_2=-12, thumb_3=-18); HI = dict(s=14, **{'1': 88, '2': 108, '3': 68}, thumb_x=50, thumb_y=50, thumb_z=50, thumb_2=58, thumb_3=78)
lim = lambda T, k: T[k] if k in T else T[k.split('_')[1]]
class Hand:
    """angles in degrees. fingers: s = spread toward the thumb side, 1/2/3 = bend of each joint measured from a flat hand; thumb: x, y, z = turn of the root joint (away from palm / toward the fingers / roll), 2 and 3 = bends"""
    def __init__(s, names, P, T, B, W, sd):
        s.sd = sd; s.P, s.T = P, T; p = lambda b: P[f'{b}.{sd}']; s.o = p('hand'); s.f = nrm(p('f_middle1') - s.o); sd_ = p('f_index1') - p('f_pinky1'); pal = nrm(np.cross(s.f, sd_)) * (-1 if sd == 'R' else 1); s.palm = pal; s.side = nrm(sd_ - (sd_ @ s.f) * s.f)
        s.ax = {}; s.rest = {}
        for f in F4:
            d = [nrm(p(f'f_{f}2') - p(f'f_{f}1')), nrm(p(f'f_{f}3') - p(f'f_{f}2')), nrm(T[f'f_{f}3.{sd}'] - p(f'f_{f}3'))]; a = nrm(np.cross(nrm(d[0] - (d[0] @ pal) * pal), pal)); el = [np.arctan2(x @ pal, np.linalg.norm(x - (x @ pal) * pal)) for x in d]; s.ax[f] = a; s.rest[f] = np.degrees([el[0], el[1] - el[0], el[2] - el[1]])
        d1, d2, d3 = nrm(p('f_thumb2') - p('f_thumb1')), nrm(p('f_thumb3') - p('f_thumb2')), nrm(T[f'f_thumb3.{sd}'] - p('f_thumb3')); s.ax['thumb'] = nrm(np.cross(d2, d3)); s.rest['thumb'] = np.array([0, np.degrees(np.arccos(np.clip(d1 @ d2, -1, 1))) * 0, np.degrees(np.arccos(d2 @ d3))])
        s.tb = np.stack([nrm(np.cross(d1, pal)), pal, d1])                 # turning axes of the thumb root: lifts to the palm side / sweeps across / rolls
        ix = {n: i for i, n in enumerate(names)}; s.bn = [f'hand.{sd}'] + [f'f_{f}{k}.{sd}' for f in F4 + ('thumb',) for k in (1, 2, 3)]; w = W[:, [ix[n] for n in s.bn]]; t = w.sum(1); s.vi = np.where(t > .5)[0]; s.V = B[s.vi]; s.Wv = w[s.vi] / t[s.vi][:, None]
        s.dom = s.Wv.argmax(1); s.pad = {}
        for f in F4 + ('thumb',):                                           # middle of the finger pad: the fleshy side of the last bone
            j = s.bn.index(f'f_{f}3.{sd}'); i = np.where(s.Wv[:, j] > .8)[0]; a = p(f'f_{f}3'); b = T[f'f_{f}3.{sd}']; d = nrm(b - a); fl = nrm(np.cross(s.ax[f], d)); u = (s.V[i] - a) @ d / np.linalg.norm(b - a); q = (s.V[i] - a) @ fl; m = (u > .45) & (u < .85); k = i[m][np.argsort(-q[m])[:4]]; s.pad[f] = (s.V[k].mean(0), fl, d, j)
    def rel(s, a):
        """angles -> {bone: rotation relative to its parent, in bind axes}; values may be arrays (frames)"""
        g = lambda k: np.asarray(a.get(k, 0.), float); o = {}; sg = 1 if s.sd == 'R' else -1; rv = lambda ax, d: R.from_rotvec(np.multiply.outer(np.radians(d), ax))
        for f in F4:
            r = s.rest[f]; o[f'f_{f}1.{s.sd}'] = rv(s.palm, -sg * g(f + '_s')) * rv(s.ax[f], g(f + '_1') - r[0]); o[f'f_{f}2.{s.sd}'] = rv(s.ax[f], g(f + '_2') - r[1]); o[f'f_{f}3.{s.sd}'] = rv(s.ax[f], g(f + '_3') - r[2])
        q = np.multiply.outer(np.radians(g('thumb_x')), s.tb[0]) * 1. + np.multiply.outer(np.radians(g('thumb_y')) * sg, s.tb[1]) + np.multiply.outer(np.radians(g('thumb_z')) * sg, s.tb[2])
        o[f'f_thumb1.{s.sd}'] = R.from_rotvec(q); o[f'f_thumb2.{s.sd}'] = rv(s.ax['thumb'], g('thumb_2')); o[f'f_thumb3.{s.sd}'] = rv(s.ax['thumb'], g('thumb_3') - s.rest['thumb'][2]); return o
    def place(s, a):
        """matrices of the hand bones in the hand's own bind space (hand itself = identity)"""
        r = s.rel(a); A = np.zeros((16, 3, 3)); t = np.zeros((16, 3)); A[0] = np.eye(3)
        for i, n in enumerate(s.bn[1:], 1):
            p_ = 0 if (i - 1) % 3 == 0 else i - 1; M = r[n].as_matrix(); c = s.P[n]; A[i] = A[p_] @ M; t[i] = A[p_] @ c + t[p_] - A[i] @ c
        return A, t
    def verts(s, a, sel=None):
        A, t = s.place(a); V, W = (s.V, s.Wv) if sel is None else (s.V[sel], s.Wv[sel]); return np.einsum('ij,jkl,il->ik', W, A, V) + W @ t
    def pads(s, a): A, t = s.place(a); return {f: (A[j] @ c + t[j], A[j] @ fl, A[j] @ d) for f, (c, fl, d, j) in s.pad.items()}
def box(p, h, r=0.):
    """signed distance to a rounded box of half size h"""
    q = np.abs(p) - (np.asarray(h) - r); return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
