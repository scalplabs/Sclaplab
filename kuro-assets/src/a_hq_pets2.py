"""HQ rigged dogs 2: more breeds on the same rig and clip set as ka_hq_dog_jindo (idle, walk, sit, wag, bark, lie),
built from one parametric dog: size, leg length, body length, fluff, ear type (pricked / drop) and tail type
(curl / straight / stub).  Breeds: Maltese, golden retriever, Shiba, Welsh corgi.  Forward is -y.
run: python3 a_hq_pets2.py [name ...]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from a_hero2 import E, B
from a_human_hq3 import make_armature
from rig import bone_clip, cyc
from a_hq_pets import skin, rigid
import numpy as np
from human_parts2 import use_vcol, set_vcol, lin

BREEDS = {
    'ka_hq_dog_maltese': dict(S=.5, LK=.62, LY=.95, F=1.22, HEAD=1.3, ears='drop', tail='curl', fur=0xf2eee6, nose=0x101010, ntex='fabric_gray_nrm.jpg', nstr=2.4, rough=.95),
    'ka_hq_dog_retriever': dict(S=1.12, LK=1.0, LY=1.08, F=1.06, HEAD=1.0, ears='drop', tail='straight', fur=0xb87a34, cream=0xcc9450, mark='light', nose=0x2a1a14, ntex='fabric_gray_nrm.jpg', nstr=1.8, rough=.8),
    'ka_hq_dog_shiba': dict(S=.78, LK=.95, LY=.92, F=1.04, HEAD=1.05, ears='prick', tail='curl', fur=0xb85e24, cream=0xf0e2cc, mark='shiba', nose=0x141414, ntex='fabric_gray_nrm.jpg', nstr=1.4, rough=.85),
    'ka_hq_dog_corgi': dict(S=.72, LK=.5, LY=1.22, F=1.08, HEAD=1.08, ears='bigprick', tail='stub', fur=0xc4742e, cream=0xf4efe6, mark='corgi', nose=0x141414, ntex='fabric_gray_nrm.jpg', nstr=1.5, rough=.85),
}
ZB = .45

def make_dog(P):
    S, LK, LY, F, HD = P['S'], P['LK'], P['LY'], P['F'], P['HEAD']
    def T(v):
        x, y, z = v
        zz = LK * min(z, ZB) + max(z - ZB, 0)
        return (x * S * (1 + (F - 1) * .6), y * S * LY, zz * S)
    def Th(v):                                  # head points: keep size around the skull centre, scaled by HEAD
        c = (0, -.31, .65); return T(tuple(c[k] + (v[k] - c[k]) * HD for k in range(3)))
    def chainT(a, b, r0, r1, n, f=1.0):
        out = []
        for i in range(n + 1):
            t = i / n; out.append(B(T(tuple(a[k] + (b[k] - a[k]) * t for k in range(3))), (r0 + (r1 - r0) * t) * S * f))
        return out
    def fn(rt):
        up = (0, 0, 1); fw = (0, -1, 0)
        ears = P['ears']; tail = P['tail']
        Bn = [('root', T((0, 0, 0)), T((0, 0, .12)), None, fw),
              ('hips', T((0, .2, .47)), T((0, .06, .49)), 'root', up),
              ('spine', T((0, .06, .49)), T((0, -.1, .51)), 'hips', up),
              ('chest', T((0, -.1, .51)), T((0, -.2, .53)), 'spine', up),
              ('neck', T((0, -.19, .55)), T((0, -.25, .64)), 'chest', up),
              ('head', T((0, -.25, .64)), Th((0, -.4, .64)), 'neck', up)]
        if ears == 'drop':
            Bn += [('ear.L', Th((.06, -.28, .71)), Th((.085, -.28, .6)), 'head', fw), ('ear.R', Th((-.06, -.28, .71)), Th((-.085, -.28, .6)), 'head', fw)]
        else:
            k = 1.35 if ears == 'bigprick' else 1.0
            Bn += [('ear.L', Th((.05, -.27, .72)), Th((.06 * k, -.26, .72 + .08 * k)), 'head', fw), ('ear.R', Th((-.05, -.27, .72)), Th((-.06 * k, -.26, .72 + .08 * k)), 'head', fw)]
        if tail == 'curl':
            tp = [(0, .24, .52), (0, .3, .6), (0, .26, .69), (0, .17, .67)]
        elif tail == 'straight':
            tp = [(0, .24, .5), (0, .33, .45), (0, .39, .37), (0, .42, .28)]
        else:
            tp = [(0, .24, .5), (0, .265, .5), (0, .285, .495), (0, .3, .49)]
        Bn += [('tail1', T(tp[0]), T(tp[1]), 'hips', fw), ('tail2', T(tp[1]), T(tp[2]), 'tail1', fw), ('tail3', T(tp[2]), T(tp[3]), 'tail2', fw)]
        for sd, sx in (('L', 1), ('R', -1)):
            x = .07 * sx
            Bn += [(f'f_upper.{sd}', T((x, -.17, .44)), T((x, -.19, .27)), 'chest', fw), (f'f_lower.{sd}', T((x, -.19, .27)), T((x, -.18, .07)), f'f_upper.{sd}', fw),
                   (f'f_paw.{sd}', T((x, -.18, .07)), T((x, -.23, .02)), f'f_lower.{sd}', up),
                   (f'b_thigh.{sd}', T((x, .19, .45)), T((x, .13, .28)), 'hips', fw), (f'b_shin.{sd}', T((x, .13, .28)), T((x, .21, .12)), f'b_thigh.{sd}', fw),
                   (f'b_paw.{sd}', T((x, .21, .12)), T((x, .17, .02)), f'b_shin.{sd}', up)]
        arm = make_armature(rt, Bn)
        r = lambda v: v * S * F
        el = [E(T((0, .04, .49)), r(.15), (.95, 1.45 * LY, .92)), E(T((0, -.13, .5)), r(.14), (1.0, .9, 1.05)), E(T((0, -.18, .45)), r(.11), (.95, .8, .9)),
              E(T((0, .18, .49)), r(.12), (1.0, .9, .9)), E(T((0, -.03, .41)), r(.1), (.95, 1.5 * LY, .55)), E(T((0, -.21, .54)), r(.1), (1.1, .8, 1.0))]
        el += chainT((0, -.18, .56), (0, -.24, .63), .095, .085, 4, F)
        rh = lambda v: v * S * HD * (1 + (F - 1) * .7)
        el += [E(Th((0, -.29, .66)), rh(.085), (1.0, 1.0, .92)), E(Th((0, -.33, .63)), rh(.07), (1.15, .9, .8)),
               E(Th((0, -.39 + (.02 if P['S'] < .6 else 0), .625)), rh(.046), (.95, 1.3 if P['S'] >= .6 else .8, .8)),
               E(Th((0, -.37, .6)), rh(.04), (1.0, 1.2, .6))]
        for sx in (1, -1):
            if ears == 'drop':
                el += [E(Th((sx * .075, -.285, .655)), rh(.04), (.42, .85, 1.45)), E(Th((sx * .065, -.28, .7)), rh(.035), (.6, .8, .7))]
            else:
                k = 1.35 if ears == 'bigprick' else 1.0
                el += [E(Th((sx * .05 * k, -.27, .72 + .04 * k)), rh(.033 * k), (.6, .35, 1.2)), E(Th((sx * .048, -.275, .72)), rh(.038), (.75, .45, .75))]
            x = .072 * sx; lf = F * (1.08 if LK < .7 else 1.0)
            el += chainT((x, -.15, .46), (x, -.19, .28), .055, .045, 5, lf) + chainT((x, -.19, .28), (x, -.18, .08), .036, .032, 5, lf)
            el += [E(T((x, -.205, .035)), r(.036), (.95, 1.3, .6))]
            el += chainT((x, .18, .47), (x, .13, .29), .078, .055, 5, lf) + chainT((x, .13, .29), (x, .21, .13), .042, .034, 5, lf) + chainT((x, .21, .13), (x, .19, .05), .032, .031, 3, lf)
            el += [E(T((x, .175, .035)), r(.036), (.95, 1.3, .6))]
        tr = {'curl': (.05, .052, .05, .04), 'straight': (.045, .04, .034, .024), 'stub': (.045, .04, .035, .03)}[tail]
        tf = F * (1.25 if tail == 'straight' else 1.0)
        el += chainT(tp[0], tp[1], tr[0], tr[1], 4, tf) + chainT(tp[1], tp[2], tr[1], tr[2], 4, tf) + chainT(tp[2], tp[3], tr[2], tr[3], 4, tf)
        fur = use_vcol(mat('PET_Fur_' + P['name'], 0xffffff, 0, P['rough'], ntex=P['ntex'], nstr=P['nstr']))
        deform = [b[0] for b in Bn if b[0] != 'root']
        body = skin(rt, 'dog_body', el, fur, arm, deform, max(.006, .011 * S))
        markings(body, P)
        face = []
        eye_y = -.35 if S >= .6 else -.36
        for sx in (1, -1):
            er = .013 * S * (1.35 if S < .6 else 1.0) * HD
            face.append(sphere(f'dog_eye{sx}', er, Th((sx * .036, eye_y - .004 * (F - 1) * 10, .68)), mat('PET_Eye', 0x1a120c, 0, .05, coat=1), rt, 16, 10))
        nose_y = -.425 if S < .6 else -.445
        face.append(sphere('dog_nose', .018 * S * HD * (1.2 if S < .6 else 1), Th((0, nose_y - .006 * (F - 1) * 10, .625)), mat('PET_Nose', P['nose'], 0, .2, coat=.6), rt, 16, 10, (1.2, .9, .8)))
        face.append(sphere('dog_mouth', .012 * S * HD, Th((0, nose_y + .02, .595)), mat('PET_Mouth', 0x2a1a18, 0, .5), rt, 10, 6, (2.0, .8, .4)))
        for o in face: rigid(o, arm, 'head')
        clips(arm, S, LK)
    fn.keep_origin = False
    return fn

def ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)

def markings(ob, P):
    S, LK, LY = P['S'], P['LK'], P['LY']
    V = np.array([v.co[:] for v in ob.data.vertices]); x0 = V[:, 0] / S; y0 = V[:, 1] / (S * LY); zc = V[:, 2] / S
    z0 = np.where(zc < ZB * LK, zc / LK, zc - ZB * LK + ZB)
    base = lin(hexrgb(P['fur'])); cream = lin(hexrgb(P.get('cream', P['fur'])))
    m = np.zeros(len(V))
    if P.get('mark'):
        chest = ss(-.14, -.2, y0) * ss(.66, .58, z0) * ss(.3, .36, z0)
        belly = ss(.44, .39, z0) * ss(.26, .32, z0) * ss(.24, .18, np.abs(y0 - .02))
        muzzle = ss(-.33, -.37, y0) * ss(.66, .62, z0)
        cheek = ss(-.3, -.34, y0) * ss(.035, .06, np.abs(x0)) * ss(.66, .62, z0)
        legs = ss(.26, .14, z0) if P['mark'] == 'corgi' else np.maximum(ss(.32, .16, z0) * ss(-.02, .02, .06 - np.abs(x0)), ss(.12, .06, z0))
        inner = ss(.4, .3, z0) * ss(.075, .06, np.abs(x0)) * (P['mark'] == 'corgi')
        m = np.clip(chest + belly + muzzle + cheek + legs + inner, 0, 1)
        if P['mark'] == 'corgi':
            m = np.clip(m + ss(.012, .004, np.abs(x0)) * ss(-.27, -.3, y0) * ss(.64, .68, z0), 0, 1)
    shade = 1 - .12 * ss(.5, .62, z0) * ss(-.15, .15, y0)            # slightly darker saddle along the back
    cols = (base[None] * (1 - m[:, None]) + cream[None] * m[:, None]) * shade[:, None]
    set_vcol(ob, cols)

def hexrgb(h): return ((h >> 16) & 255) / 255, ((h >> 8) & 255) / 255, (h & 255) / 255

def clips(arm, S, LK):
    d = 4.0
    bone_clip(arm, 'idle', {'chest': cyc(d, [(0, 0, 0), (.025, 0, 0)]), 'head': cyc(d, [(0, 0, 0), (.05, .25, 0), (0, 0, 0), (.03, -.3, 0)]),
                            'tail1': cyc(d, [(0, .15, 0), (0, -.15, 0), (0, .15, 0), (0, -.15, 0)]), 'ear.L': cyc(d, [(0, 0, 0), (.08, 0, 0)])}, dur=d)
    d = .8 * (.75 if LK < .7 else 1.0); th = .38
    walk = {'f_upper.L': cyc(d, [(th, 0, 0), (0, 0, 0), (-th, 0, 0), (0, 0, 0)]), 'f_upper.R': cyc(d, [(-th, 0, 0), (0, 0, 0), (th, 0, 0), (0, 0, 0)]),
            'f_lower.L': cyc(d, [(0, 0, 0), (-.5, 0, 0), (0, 0, 0), (0, 0, 0)]), 'f_lower.R': cyc(d, [(0, 0, 0), (0, 0, 0), (0, 0, 0), (-.5, 0, 0)]),
            'b_thigh.L': cyc(d, [(-th, 0, 0), (0, 0, 0), (th, 0, 0), (0, 0, 0)]), 'b_thigh.R': cyc(d, [(th, 0, 0), (0, 0, 0), (-th, 0, 0), (0, 0, 0)]),
            'b_shin.L': cyc(d, [(0, 0, 0), (0, 0, 0), (.5, 0, 0), (0, 0, 0)]), 'b_shin.R': cyc(d, [(.5, 0, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0)]),
            'head': cyc(d, [(.04, 0, 0), (0, 0, 0), (.04, 0, 0), (0, 0, 0)]), 'tail1': cyc(d, [(0, .2, 0), (0, -.2, 0)]), 'spine': cyc(d, [(0, 0, .03), (0, 0, -.03)])}
    bone_clip(arm, 'walk', walk, {'hips': cyc(d, [(0, 0, 0), (0, .01 * S, 0), (0, 0, 0), (0, .01 * S, 0)])}, dur=d)
    d = 2.0
    SIT = {'hips': (.6, 0, 0), 'spine': (.08, 0, 0), 'f_upper.L': (-.5, 0, 0), 'f_upper.R': (-.5, 0, 0),
           'b_thigh.L': (1.7, 0, 0), 'b_thigh.R': (1.7, 0, 0), 'b_shin.L': (-2.1, 0, 0), 'b_shin.R': (-2.1, 0, 0),
           'b_paw.L': (.4, 0, 0), 'b_paw.R': (.4, 0, 0), 'neck': (-.25, 0, 0), 'head': (-.1, 0, 0)}
    dz = -.3 * S * (.75 + .25 * LK)
    bone_clip(arm, 'sit', {k: [(0, (0, 0, 0)), (.8, v), (d, v)] for k, v in SIT.items()}, {'hips': [(0, (0, 0, 0)), (.8, (0, .06 * S, dz)), (d, (0, .06 * S, dz))]}, dur=d, cyclic=False)
    d = 1.0
    bone_clip(arm, 'wag', {'tail1': cyc(d, [(0, .5, 0), (0, -.5, 0)] * 3), 'tail2': cyc(d, [(0, .3, 0), (0, -.3, 0)] * 3),
                           'hips': cyc(d, [(0, 0, .05), (0, 0, -.05)] * 3)}, dur=d)
    d = 1.2
    bone_clip(arm, 'bark', {'head': [(0, (0, 0, 0)), (.15, (-.2, 0, 0)), (.3, (.1, 0, 0)), (.55, (-.2, 0, 0)), (.7, (.1, 0, 0)), (d, (0, 0, 0))],
                            'neck': [(0, (0, 0, 0)), (.15, (.12, 0, 0)), (.3, (0, 0, 0)), (.55, (.12, 0, 0)), (.7, (0, 0, 0)), (d, (0, 0, 0))],
                            'ear.L': [(0, (0, 0, 0)), (.2, (-.15, 0, 0)), (d, (0, 0, 0))], 'ear.R': [(0, (0, 0, 0)), (.2, (-.15, 0, 0)), (d, (0, 0, 0))]}, dur=d)
    d = 2.5
    lie = {'f_upper.L': (1.35, 0, 0), 'f_upper.R': (1.35, 0, 0), 'f_lower.L': (-.1, 0, 0), 'f_lower.R': (-.1, 0, 0), 'f_paw.L': (-.2, 0, 0), 'f_paw.R': (-.2, 0, 0),
           'b_thigh.L': (1.35, 0, 0), 'b_thigh.R': (1.35, 0, 0), 'b_shin.L': (-2.3, 0, 0), 'b_shin.R': (-2.3, 0, 0), 'neck': (-.15, 0, 0), 'head': (.1, 0, 0)}
    dz = -.36 * S * (.7 + .3 * LK)
    bone_clip(arm, 'lie', {k: [(0, (0, 0, 0)), (1.2, v), (d, v)] for k, v in lie.items()}, {'hips': [(0, (0, 0, 0)), (1.2, (0, 0, dz)), (d, (0, 0, dz))]}, dur=d, cyclic=False)

ASSETS = {n: make_dog(dict(P, name=n.split('_')[-1])) for n, P in BREEDS.items()}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
