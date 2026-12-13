"""Batch 34: symbolic animals, rigged + animated (Nietzsche's camel/lion, Zhuangzi's butterfly, the frog in the well ...).
Quadrupeds share one skeleton: hips, chest, neck, head, jaw, front_upper/lower.L/R, back_upper/lower.L/R, tail1..3,
so 'idle' and 'walk' from one play on another.  Front = -Y, in-place clips.  run: python3 a_animals.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from rig import armature, Skin, bone_clip, cyc
from mathutils import Vector
from a_buildings import T

def M(name, c, r=.7, m=0, **k): return mat(name, c, m, r, **k)
EYE = lambda: M('AnimalEye', 0x0c0c0e, .15, coat=1)
V = lambda *a: Vector(a)

# ------------------------------------------------------------ generic quadruped
def quad(rt, S, mats, head, extras=None):
    bl, hz, br = S['bl'], S['hz'], S['br']; lx = S.get('lx', br * .55); lr = S['lr']
    nb = V(0, -bl * .85, hz + br * .45); na, nl = S['na'], S['nl']
    nt = nb + V(0, -math.sin(na) * nl, math.cos(na) * nl)
    hd, hl = S.get('hd', -.3), S['hl']
    ht = nt + V(0, -math.cos(hd) * hl, math.sin(hd) * hl)
    knee = S.get('knee', .45) * (hz - br * .5)
    b = [('hips', (0, bl, hz), (0, 0, hz), None), ('chest', (0, 0, hz), (0, -bl, hz), 'hips'),
         ('neck', tuple(nb), tuple(nt), 'chest'), ('head', tuple(nt), tuple(ht), 'neck')]
    jaw0 = nt + (ht - nt) * .25 + V(0, 0, -S.get('jaw_drop', .04))
    b.append(('jaw', tuple(jaw0), tuple(jaw0 + (ht - nt) * .7), 'head'))
    fy, by = -bl * .78, bl * .8
    for side, sx in (('L', 1), ('R', -1)):
        x = lx * sx
        b += [(f'front_upper.{side}', (x, fy, hz - br * .3), (x, fy + .02 * hz, knee), 'chest'),
              (f'front_lower.{side}', (x, fy + .02 * hz, knee), (x, fy, 0), f'front_upper.{side}'),
              (f'back_upper.{side}', (x, by, hz - br * .3), (x, by + .1 * hz, knee), 'hips'),
              (f'back_lower.{side}', (x, by + .1 * hz, knee), (x, by, 0), f'back_upper.{side}')]
    t0 = V(0, bl * 1.02, hz + br * .45); prev = 'hips'; tp = [t0]
    for i, d in enumerate(S['tail']):
        t1 = t0 + V(*d); b.append((f'tail{i + 1}', tuple(t0), tuple(t1), prev)); prev = f'tail{i + 1}'; t0 = t1; tp.append(t1)
    arm = armature('rig', rt, b)
    sk = Skin()
    bk = S.get('belly', 1.0)
    blend = ('chest', lambda c: min(1, max(0, (bl * .35 - c.y) / (bl * .7))))
    sk.capsule((0, bl * .95, hz), (0, -bl * .95, hz), br, br * S.get('chest_k', 1.05), 'hips', 0, seg=24, ring=12, blend=blend)
    sk.sphere((0, -bl * .6, hz - br * .05), br * 1.02, 'chest', 0, (S.get('sw', .95), 1.1, 1.08 * bk))
    sk.sphere((0, bl * .62, hz), br * 1.0, 'hips', 0, (S.get('sw', .95), 1.05, 1.02 * bk))
    sk.capsule(tuple(nb), tuple(nt), S['nr'], S['nr'] * S.get('nk', .8), 'neck', 0, seg=20,
               blend=('head', lambda c: min(1, max(0, ((c - nb).dot((nt - nb).normalized()) - nl * .8) / (nl * .25)))))
    P = dict(nb=nb, nt=nt, ht=ht, hdir=(ht - nt).normalized(), jaw0=jaw0, tail=tp, bl=bl, hz=hz, br=br, lx=lx, fy=fy, by=by, knee=knee)
    for side, sx in (('L', 1), ('R', -1)):
        x = lx * sx
        sk.capsule((x, fy, hz - br * .2), (x, fy + .02 * hz, knee), lr * 1.45, lr * 1.05, f'front_upper.{side}', 0)
        sk.capsule((x, fy + .02 * hz, knee), (x, fy, lr * .9), lr * 1.0, lr * .85, f'front_lower.{side}', S.get('leg_mi', 0))
        sk.capsule((x, by - br * .1, hz - br * .1), (x, by + .1 * hz, knee), lr * 1.9, lr * 1.1, f'back_upper.{side}', 0)
        sk.capsule((x, by + .1 * hz, knee), (x, by, lr * .9), lr * 1.0, lr * .85, f'back_lower.{side}', S.get('leg_mi', 0))
        for (yy, bn) in ((fy, f'front_lower.{side}'), (by, f'back_lower.{side}')):
            if S.get('hoof'):
                sk.lathe([(lr * 1.05, 0), (lr * 1.1, .01), (lr * .95, lr * 1.5)], (x, yy - lr * .1, 0), bn, 3, n=16)
            else:
                sk.sphere((x, yy - lr * .35, lr * .55), lr * 1.15, bn, S.get('paw_mi', 0), (1, 1.45, .62), seg=16, ring=8)
    for i in range(len(tp) - 1):
        r0 = S['tr'] * (1 - .2 * i); sk.capsule(tuple(tp[i]), tuple(tp[i + 1]), r0, r0 * .82, f'tail{i + 1}', 0, seg=12, ring=8)
    head(sk, P)
    if extras: extras(sk, P)
    ob = sk.done('body', mats, arm)
    # clips
    d = S.get('wd', 1.0); a = S.get('wa', .35)
    def leg(v): return cyc(d, [(v, 0, 0), (0, 0, 0), (-v, 0, 0), (0, 0, 0)])
    def kn(ph, v):
        k = [(0, 0, 0), (-v, 0, 0), (0, 0, 0), (0, 0, 0)]; k = k[ph:] + k[:ph]; return cyc(d, k)
    tails = {f'tail{i + 1}': cyc(d, [(0, 0, .12 * (i + 1)), (0, 0, -.12 * (i + 1))]) for i in range(len(tp) - 1)}
    walk = {'front_upper.L': leg(a), 'back_upper.R': leg(a), 'front_upper.R': leg(-a), 'back_upper.L': leg(-a),
            'front_lower.L': kn(0, a * 1.3), 'back_lower.R': kn(0, -a * 1.3), 'front_lower.R': kn(2, a * 1.3), 'back_lower.L': kn(2, -a * 1.3),
            'head': cyc(d / 2, [(.05, 0, 0), (-.04, 0, 0)]), 'neck': cyc(d / 2, [(-.03, 0, 0), (.03, 0, 0)])}
    walk.update(tails)
    bone_clip(arm, 'walk', walk, {'hips': cyc(d / 2, [(0, 0, 0), (0, hz * .012, 0)])}, dur=d)
    idle = {'chest': cyc(3, [(0, 0, 0), (.015, 0, 0)]), 'head': cyc(6, [(0, 0, 0), (0, 0, .3), (0, 0, .3), (.12, 0, -.25), (0, 0, 0)])}
    idle.update({f'tail{i + 1}': cyc(3, [(0, 0, .08 * (i + 1)), (0, 0, -.08 * (i + 1))]) for i in range(len(tp) - 1)})
    bone_clip(arm, 'idle', idle, dur=6)
    return arm, P

def eyes(sk, P, off, r, mi=2, white=None):
    """eyes placed relative to the head start (nt): off=(x, along-head, up)"""
    for sx in (-1, 1):
        c = P['nt'] + P['hdir'] * off[1] + V(sx * off[0], 0, off[2])
        if white is not None: sk.sphere(tuple(c + V(sx * r * .2, 0, 0)), r * 1.25, 'head', white, (1, .8, 1), seg=12, ring=8)
        sk.sphere(tuple(c + V(sx * r * .45, -r * .2, 0)), r, 'head', mi, seg=12, ring=8)
def H(P, along, x=0, up=0): return tuple(P['nt'] + P['hdir'] * along + V(x, 0, up))

# ------------------------------------------------------------ lion: idle / walk / roar
def lion(rt):
    S = dict(bl=.55, hz=.72, br=.26, lr=.065, na=.75, nl=.28, nr=.17, hd=-.15, hl=.32, jaw_drop=.07, tr=.035,
             tail=[(0, .28, -.12), (0, .25, -.2), (0, .18, -.12)], wd=1.1, sw=.9)
    def head(sk, P):
        sk.sphere(H(P, .12, 0, .02), .17, 'head', 0, (1, 1.05, 1))
        sk.sphere(H(P, .26, 0, -.02), .1, 'head', 1, (1.1, 1, .85))            # muzzle
        sk.sphere(H(P, .33, 0, .03), .035, 'head', 3, (1.3, .8, .8))           # nose
        sk.capsule(H(P, .12, 0, -.08), H(P, .28, 0, -.09), .06, .05, 'jaw', 1)  # lower jaw
        for sx in (-1, 1):
            sk.sphere(H(P, .05, sx * .12, .14), .045, 'head', 0, (1, .5, 1))   # ears
        eyes(sk, P, (.065, .2, .07), .02, 2)
        # mane: two rings of puffs + neck ruff
        for ring, (along, R, n, r) in enumerate(((.05, .19, 14, .1), (-.02, .24, 16, .1))):
            for k in range(n):
                a = 2 * math.pi * k / n
                c = V(*H(P, along)) + V(math.cos(a) * R, 0, math.sin(a) * R * 1.05)
                sk.sphere(tuple(c), r, 'head', 4, (1, 1.2, 1), seg=14, ring=8)
        for k in range(10):
            a = 2 * math.pi * k / 10
            c = P['nb'] * .5 + P['nt'] * .5 + V(math.cos(a) * .16, .02, math.sin(a) * .16)
            sk.sphere(tuple(c), .12, 'neck', 4, seg=14, ring=8)
    def ex(sk, P): sk.sphere(tuple(P['tail'][-1]), .06, 'tail3', 4, (1, 1.4, 1), seg=14, ring=8)
    arm, P = quad(rt, S, [M('LionFur', 0xc8974f, .8), M('LionMuzzle', 0xead2a8, .8), EYE(), M('LionNose', 0x3a2420, .5), M('LionMane', 0x7a4a22, .9)], head, ex)
    bone_clip(arm, 'roar', {'head': [(0, (0, 0, 0)), (.3, (-.25, 0, 0)), (.6, (.15, 0, 0)), (1.6, (.15, 0, 0)), (2, (0, 0, 0))],
                            'jaw': [(0, (0, 0, 0)), (.5, (0, 0, 0)), (.65, (.6, 0, 0)), (1.6, (.6, 0, 0)), (2, (0, 0, 0))],
                            'chest': [(0, (0, 0, 0)), (.5, (-.06, 0, 0)), (1.6, (-.06, 0, 0)), (2, (0, 0, 0))]}, dur=2, cyclic=False)

# ------------------------------------------------------------ camel: idle / walk / chew (one hump)
def camel(rt):
    S = dict(bl=.6, hz=1.35, br=.3, lr=.055, na=1.05, nl=.75, nr=.11, nk=.85, hd=-.05, hl=.4, tr=.03, knee=.55,
             tail=[(0, .1, -.2), (0, .05, -.2), (0, .02, -.12)], wd=1.4, wa=.3, hoof=True, sw=.85)
    def head(sk, P):
        sk.capsule(H(P, 0), H(P, .32, 0, -.03), .1, .075, 'head', 0, seg=20)
        sk.capsule(H(P, .18, 0, -.08), H(P, .34, 0, -.09), .055, .045, 'jaw', 0)
        sk.sphere(H(P, .36, 0, -.02), .06, 'head', 1, (1, .8, .9))
        for sx in (-1, 1): sk.sphere(H(P, -.01, sx * .08, .1), .028, 'head', 0, (.6, .6, 1.3))
        eyes(sk, P, (.075, .1, .05), .02, 2)
    def ex(sk, P):
        sk.sphere((0, -.05, P['hz'] + P['br'] * .75), .28, 'chest', 0, (.85, 1.1, .85),
                  blend=('hips', lambda c: min(1, max(0, (c.y + .1) / .4))))
        for sx in (-1, 1): sk.sphere((sx * P['lx'], P['fy'], P['knee']), .07, f'front_lower.{"L" if sx > 0 else "R"}', 1, seg=12, ring=8)
    arm, P = quad(rt, S, [M('CamelFur', 0xc9a36b, .85), M('CamelLight', 0xdfc49a, .85), EYE(), M('Hoof', 0x3b3026, .5)], head, ex)
    bone_clip(arm, 'chew', {'jaw': cyc(.6, [(0, 0, .08), (.12, 0, 0), (0, 0, -.08), (.12, 0, 0)]), 'head': cyc(.6, [(0, 0, .02), (0, 0, -.02)])}, dur=.6)

# ------------------------------------------------------------ horse: idle / walk / gallop
def horse(rt):
    S = dict(bl=.6, hz=1.1, br=.3, lr=.055, na=.55, nl=.55, nr=.14, nk=.7, hd=-1.05, hl=.5, tr=.04, knee=.5,
             tail=[(0, .15, -.15), (0, .1, -.3), (0, .04, -.3)], wd=1.0, hoof=True, sw=.85)
    def head(sk, P):
        sk.capsule(H(P, .02), H(P, .42), .11, .075, 'head', 0, seg=20)
        sk.sphere(H(P, .44), .075, 'head', 1, (1, 1.05, .95))
        sk.capsule(H(P, .2, 0, 0), H(P, .4, 0, 0), .05, .045, 'jaw', 0)
        for sx in (-1, 1):
            sk.lathe([(.03, 0), (.002, .1)], H(P, -.02, sx * .05, .08), 'head', 0, n=8, scale=(1, .6))
            sk.sphere(H(P, .44, sx * .035, -.02), .014, 'head', 3, seg=8, ring=6)
        eyes(sk, P, (.085, .1, .02), .02, 2)
    def ex(sk, P):
        nb, nt = P['nb'], P['nt']
        for k in range(9):
            t = k / 8; c = nb * (1 - t) + nt * t + V(0, .06, .13 - .02 * t)
            sk.sphere(tuple(c), .07, 'neck', 4, (.45, 1.2, 1.3), seg=12, ring=8)
        sk.sphere(H(P, .02, 0, .09), .06, 'head', 4, (.6, 1.4, .8), seg=12, ring=8)
        for i in range(3):
            a, b = P['tail'][i], P['tail'][i + 1]
            sk.capsule(tuple(a), tuple(b), .06 + .01 * i, .07, f'tail{i + 1}', 4, seg=12, ring=8)
        for side, sx in (('L', 1), ('R', -1)):
            for yy, bn in ((P['fy'], f'front_lower.{side}'), (P['by'], f'back_lower.{side}')):
                sk.lathe([(.07, 0), (.07, .02), (.06, .12), (.05, .16)], (sx * P['lx'], yy - .005, .07), bn, 5, n=14)
    arm, P = quad(rt, S, [M('HorseCoat', 0x5a3420, .45, coat=.3), M('HorseMuzzle', 0x2e1c14, .6), EYE(), M('Hoof', 0x22201e, .5),
                          M('HorseMane', 0x1a1412, .8), M('Fetlock', 0xf0ece4, .8)], head, ex)
    d = .55; a = .65
    def leg(v, ph=0):
        k = [(v, 0, 0), (0, 0, 0), (-v, 0, 0), (0, 0, 0)]; k = k[ph:] + k[:ph]; return cyc(d, k)
    def kn(v, ph): k = [(0, 0, 0), (-v, 0, 0), (0, 0, 0), (0, 0, 0)]; k = k[ph:] + k[:ph]; return cyc(d, k)
    bone_clip(arm, 'gallop', {'front_upper.L': leg(a), 'front_upper.R': leg(a, 1), 'back_upper.L': leg(-a, 2), 'back_upper.R': leg(-a, 3),
                              'front_lower.L': kn(.9, 1), 'front_lower.R': kn(.9, 2), 'back_lower.L': kn(-.9, 3), 'back_lower.R': kn(-.9, 0),
                              'chest': cyc(d, [(.06, 0, 0), (-.06, 0, 0)]), 'neck': cyc(d, [(-.15, 0, 0), (.1, 0, 0)]),
                              'tail1': cyc(d, [(-.5, 0, 0), (-.3, 0, 0)]), 'tail2': cyc(d, [(-.3, 0, .1), (-.2, 0, -.1)])},
              {'hips': cyc(d, [(0, 0, 0), (0, .06, 0)])}, dur=d)

# ------------------------------------------------------------ sheep: idle / walk / graze (wool puffs)
def sheep(rt):
    S = dict(bl=.32, hz=.52, br=.24, lr=.03, na=.9, nl=.14, nr=.1, hd=-.6, hl=.2, tr=.04, knee=.45,
             tail=[(0, .06, -.04), (0, .04, -.04), (0, .02, -.03)], wd=.8, hoof=True, leg_mi=1)
    def head(sk, P):
        sk.capsule(H(P, .03), H(P, .2), .075, .055, 'head', 1, seg=18)
        sk.capsule(H(P, .1, 0, -.04), H(P, .19, 0, -.05), .03, .025, 'jaw', 1)
        for sx in (-1, 1): sk.sphere(H(P, .02, sx * .085, .02), .04, 'head', 1, (1.4, .5, .55), seg=12, ring=8)
        eyes(sk, P, (.055, .08, .035), .014, 2)
        for k in range(6):
            a = math.pi * k / 5
            sk.sphere(H(P, .0, math.cos(a) * .05, .06 + math.sin(a) * .03), .045, 'head', 0, seg=12, ring=8)
    def ex(sk, P):
        rnd = random.Random(7)
        for k in range(80):
            u = rnd.uniform(-1, 1); a = rnd.uniform(0, 2 * math.pi)
            y = u * P['bl'] * 1.15; rr = P['br'] * 1.02
            c = V(math.cos(a) * rr * .95, y, P['hz'] + math.sin(a) * rr * 1.05)
            if c.z < P['hz'] - P['br'] * .7: continue
            bn = 'hips' if y > 0 else 'chest'
            sk.sphere(tuple(c), rnd.uniform(.07, .1), bn, 0, seg=12, ring=8)
    arm, P = quad(rt, S, [M('Wool', 0xf2ede2, .95), M('SheepFace', 0x2a2524, .7), EYE(), M('Hoof', 0x1a1716, .5)], head, ex)
    bone_clip(arm, 'graze', {'neck': [(0, (0, 0, 0)), (.6, (.9, 0, 0)), (2.4, (.9, 0, 0)), (3, (0, 0, 0))],
                             'head': [(0, (0, 0, 0)), (.6, (.3, 0, 0)), (1.0, (.35, 0, .1)), (1.4, (.3, 0, -.1)), (1.8, (.35, 0, .1)), (2.4, (.3, 0, 0)), (3, (0, 0, 0))],
                             'jaw': cyc(3, [(0, 0, 0), (.15, 0, 0), (0, 0, 0), (.15, 0, 0), (0, 0, 0), (.15, 0, 0)])}, dur=3)

# ------------------------------------------------------------ deer: idle / walk / alert
def deer(rt):
    S = dict(bl=.42, hz=.85, br=.2, lr=.03, na=.45, nl=.4, nr=.085, hd=-.75, hl=.26, tr=.04, knee=.5,
             tail=[(0, .06, .02), (0, .05, -.03), (0, .02, -.03)], wd=.9, hoof=True, sw=.85)
    def head(sk, P):
        sk.capsule(H(P, .02), H(P, .24), .08, .045, 'head', 0, seg=18)
        sk.sphere(H(P, .25), .035, 'head', 3, (1, 1, .9))
        sk.capsule(H(P, .12, 0, -.03), H(P, .22, 0, -.03), .025, .022, 'jaw', 1)
        for sx in (-1, 1):
            sk.sphere(H(P, -.02, sx * .09, .06), .05, 'head', 0, (.4, .9, 1.4), seg=12, ring=8)
            base = V(*H(P, -.0, sx * .04, .07)); pts = [base, base + V(sx * .08, .02, .18), base + V(sx * .16, .06, .34), base + V(sx * .18, .1, .46)]
            for i in range(3): sk.capsule(tuple(pts[i]), tuple(pts[i + 1]), .015 - .003 * i, .012 - .003 * i, 'head', 4, seg=8, ring=6)
            for i, L in ((1, .14), (2, .1)):
                tip = pts[i] + V(0, -.08, L); sk.capsule(tuple(pts[i]), tuple(tip), .01, .006, 'head', 4, seg=8, ring=6)
        eyes(sk, P, (.065, .06, .02), .018, 2)
    def ex(sk, P):
        sk.sphere((0, P['bl'] * .75, P['hz'] - P['br'] * .1), P['br'] * .85, 'hips', 1, (.9, 1, 1.0), seg=16, ring=10)
        sk.sphere(tuple(P['nb'] * .7 + P['nt'] * .3 + V(0, -.04, -.03)), .07, 'neck', 1, seg=12, ring=8)
    arm, P = quad(rt, S, [M('DeerFur', 0x9c6a3e, .8), M('DeerWhite', 0xece4d6, .85), EYE(), M('DeerNose', 0x1c1614, .4), M('Antler', 0xd8c7a8, .6)], head, ex)
    bone_clip(arm, 'alert', {'neck': [(0, (0, 0, 0)), (.25, (-.3, 0, 0)), (2.5, (-.3, 0, 0)), (3, (0, 0, 0))],
                             'head': [(0, (0, 0, 0)), (.3, (-.1, 0, .5)), (1.2, (-.1, 0, .5)), (1.5, (-.1, 0, -.4)), (2.5, (-.1, 0, -.4)), (3, (0, 0, 0))],
                             'tail1': [(0, (0, 0, 0)), (.25, (-.8, 0, 0)), (2.5, (-.8, 0, 0)), (3, (0, 0, 0))]}, dur=3)

# ------------------------------------------------------------ wolf: idle / walk / howl
def wolf(rt):
    S = dict(bl=.4, hz=.55, br=.17, lr=.035, na=.8, nl=.2, nr=.11, hd=-.25, hl=.3, jaw_drop=.05, tr=.045, knee=.5,
             tail=[(0, .14, -.08), (0, .13, -.12), (0, .1, -.1)], wd=.8, sw=.85)
    def head(sk, P):
        sk.sphere(H(P, .08, 0, .01), .1, 'head', 0, (1, 1.1, .95))
        sk.capsule(H(P, .12, 0, -.01), H(P, .3, 0, -.02), .055, .03, 'head', 0, seg=16)
        sk.sphere(H(P, .31, 0, -.01), .02, 'head', 3, seg=10, ring=6)
        sk.capsule(H(P, .12, 0, -.06), H(P, .28, 0, -.05), .035, .02, 'jaw', 1)
        for sx in (-1, 1):
            sk.lathe([(.04, 0), (.002, .1)], H(P, .02, sx * .06, .07), 'head', 0, n=4, scale=(1, .45))
        eyes(sk, P, (.05, .12, .04), .015, 2)
    def ex(sk, P):
        for k in range(5):
            a = -math.pi * (.25 + .5 * k / 4)
            c = P['nb'] * .5 + P['nt'] * .5 + V(math.cos(a) * .07, -.03, math.sin(a) * .08)
            sk.sphere(tuple(c), .055, 'neck', 1, seg=12, ring=8)
        for i in range(3):
            a, b = P['tail'][i], P['tail'][i + 1]
            sk.capsule(tuple(a), tuple(b), .05 + .015 * i, .06 + .01 * i, f'tail{i + 1}', 0 if i < 2 else 1, seg=12, ring=8)
    arm, P = quad(rt, S, [M('WolfGray', 0x6d6e72, .85), M('WolfLight', 0xcfcac2, .85), EYE(), M('WolfNose', 0x111111, .4)], head, ex)
    bone_clip(arm, 'howl', {'neck': [(0, (0, 0, 0)), (.5, (-.8, 0, 0)), (2.6, (-.8, 0, 0)), (3, (0, 0, 0))],
                            'head': [(0, (0, 0, 0)), (.5, (-.6, 0, 0)), (2.6, (-.6, 0, 0)), (3, (0, 0, 0))],
                            'jaw': [(0, (0, 0, 0)), (.6, (0, 0, 0)), (.8, (.35, 0, 0)), (2.4, (.35, 0, 0)), (2.7, (0, 0, 0))],
                            'chest': [(0, (0, 0, 0)), (.5, (-.15, 0, 0)), (2.6, (-.15, 0, 0)), (3, (0, 0, 0))]}, dur=3, cyclic=False)

# ------------------------------------------------------------ rabbit: idle / hop
def rabbit(rt):
    S = dict(bl=.1, hz=.16, br=.1, lr=.02, na=.3, nl=.06, nr=.06, hd=-.2, hl=.1, tr=.03, knee=.5,
             tail=[(0, .03, .02), (0, .02, 0), (0, .01, 0)], wd=.6, lx=.05, belly=1.1)
    def head(sk, P):
        sk.sphere(H(P, .05, 0, .01), .065, 'head', 0, (1, 1.15, .95))
        sk.sphere(H(P, .11, 0, -.01), .03, 'head', 1, (1.3, .8, .8))
        sk.sphere(H(P, .125, 0, .0), .009, 'head', 3, seg=8, ring=6)
        for sx in (-1, 1):
            sk.capsule(H(P, .02, sx * .025, .05), H(P, -.01, sx * .045, .19), .022, .018, 'head', 0, seg=12, ring=8)
            sk.capsule(H(P, .025, sx * .026, .06), H(P, -.003, sx * .044, .18), .012, .01, 'head', 3 if False else 1, seg=10, ring=6)
        eyes(sk, P, (.045, .07, .02), .011, 2)
    def ex(sk, P):
        sk.sphere(tuple(P['tail'][1]), .035, 'tail1', 1, seg=12, ring=8)
        for sx in (-1, 1): sk.sphere((sx * .06, P['by'], .03), .03, f'back_lower.{"L" if sx > 0 else "R"}', 0, (1, 2.0, .6), seg=12, ring=8)
    arm, P = quad(rt, S, [M('RabbitFur', 0xe8e2d8, .9), M('RabbitPink', 0xf2c2c0, .8), EYE(), M('RabbitNose', 0xd77a84, .5)], head, ex)
    d = .5
    bone_clip(arm, 'hop', {'back_upper.L': cyc(d, [(0, 0, 0), (.8, 0, 0), (0, 0, 0)]), 'back_upper.R': cyc(d, [(0, 0, 0), (.8, 0, 0), (0, 0, 0)]),
                           'front_upper.L': cyc(d, [(0, 0, 0), (-.5, 0, 0), (.4, 0, 0)]), 'front_upper.R': cyc(d, [(0, 0, 0), (-.5, 0, 0), (.4, 0, 0)]),
                           'chest': cyc(d, [(0, 0, 0), (-.2, 0, 0), (.1, 0, 0)])},
              {'hips': [(0, (0, 0, 0)), (d * .33, (0, 0, .09)), (d * .66, (0, 0, .03)), (d, (0, 0, 0))]}, dur=d)

# ------------------------------------------------------------ eagle: glide (default, wings spread) / flap / perch
def eagle(rt):
    b = [('body', (0, .2, .5), (0, -.15, .52), None), ('neck', (0, -.15, .52), (0, -.24, .58), 'body'), ('head', (0, -.24, .58), (0, -.36, .58), 'neck')]
    for side, sx in (('L', 1), ('R', -1)):
        b += [(f'wing.{side}', (sx * .08, -.04, .55), (sx * .55, -.02, .56), 'body'), (f'wingtip.{side}', (sx * .55, -.02, .56), (sx * 1.0, .05, .55), f'wing.{side}')]
    b += [('tail', (0, .2, .5), (0, .45, .5), 'body'), ('legs', (0, -.02, .44), (0, .05, .3), 'body')]
    arm = armature('rig', rt, b)
    sk = Skin()
    sk.sphere((0, .02, .5), .13, 'body', 0, (.9, 1.7, .85))
    sk.sphere((0, -.06, .47), .11, 'body', 1, (.85, 1.3, .8))
    sk.sphere((0, -.27, .59), .08, 'head', 1, (.95, 1.15, .95))
    sk.capsule((0, -.18, .55), (0, -.25, .59), .085, .075, 'neck', 1)
    sk.capsule((0, -.32, .6), (0, -.39, .57), .03, .015, 'head', 2, seg=12, ring=8)
    sk.sphere((0, -.39, .565), .018, 'head', 2, (1, 1, 1.6), seg=10, ring=6)
    for sx in (-1, 1):
        sk.sphere((sx * .045, -.31, .615), .014, 'head', 3, seg=10, ring=6)
        sk.sphere((sx * .05, -.305, .63), .022, 'head', 1, (1, 1.4, .35), seg=10, ring=6)
    for side, sx in (('L', 1), ('R', -1)):
        sk.sphere((sx * .3, .02, .55), .25, f'wing.{side}', 0, (1.0, .5, .1), seg=20, ring=10)
        sk.sphere((sx * .3, .08, .54), .23, f'wing.{side}', 4, (1.0, .45, .08), seg=20, ring=10)
        for k in range(6):
            x = sx * (.66 + k * .065); sk.sphere((x + sx * .02, .12 - k * .01, .552 - k * .002), .1, f'wingtip.{side}', 4, (.3, 1.4, .06), seg=14, ring=8)
        sk.sphere((sx * .7, .05, .555), .18, f'wingtip.{side}', 0, (1.0, .55, .1), seg=18, ring=8)
    for k in range(5):
        a = (k - 2) * .18; sk.capsule((0, .22, .5), (math.sin(a) * .14, .45, .5), .04, .05, 'tail', 5, seg=10, ring=6)
    for sx in (-1, 1):
        sk.capsule((sx * .04, .0, .42), (sx * .04, .05, .32), .035, .025, 'legs', 0, seg=10, ring=6)
        sk.capsule((sx * .04, .05, .32), (sx * .04, .02, .28), .015, .015, 'legs', 2, seg=8, ring=6)
    sk.done('body', [M('EagleBrown', 0x4a3020, .75), M('EagleWhite', 0xf2eee6, .8), M('EagleBeak', 0xe8b53a, .4), EYE(), M('EagleDark', 0x2a1c14, .8), M('EagleTail', 0xeeeae2, .8)], arm)
    bone_clip(arm, 'glide', {'wing.L': cyc(4, [(0, .05, 0), (0, -.05, 0)]), 'wing.R': cyc(4, [(0, -.05, 0), (0, .05, 0)]), 'head': cyc(4, [(0, 0, .2), (0, 0, -.2)])},
              {'body': cyc(4, [(0, 0, 0), (0, .02, 0)])}, dur=4)
    bone_clip(arm, 'flap', {'wing.L': cyc(.7, [(0, .6, 0), (0, -.5, 0)]), 'wing.R': cyc(.7, [(0, -.6, 0), (0, .5, 0)]),
                            'wingtip.L': cyc(.7, [(0, .3, 0), (0, -.4, 0)]), 'wingtip.R': cyc(.7, [(0, -.3, 0), (0, .4, 0)])},
              {'body': cyc(.7, [(0, 0, -.02), (0, 0, .02)])}, dur=.7)
    bone_clip(arm, 'fold', {'wing.L': [(0, (0, 0, 0)), (.8, (0, 0, 1.3))], 'wing.R': [(0, (0, 0, 0)), (.8, (0, 0, -1.3))],
                            'wingtip.L': [(0, (0, 0, 0)), (.8, (0, 0, 2.2))], 'wingtip.R': [(0, (0, 0, 0)), (.8, (0, 0, -2.2))]}, dur=.8, cyclic=False)

# ------------------------------------------------------------ snake: slither / flick (coiled S on the ground)
def snake(rt):
    n = 14; seg = .12
    pts = [V(math.sin(i * .55) * .22, -i * seg * .9 + .8, .04) for i in range(n + 1)]
    b = []
    for i in range(n):
        b.append((f'seg{i}', tuple(pts[i]), tuple(pts[i + 1]), f'seg{i - 1}' if i else None))
    hdir = (pts[n] - pts[n - 1]).normalized(); hdir.z = 0
    b.append(('head', tuple(pts[n]), tuple(pts[n] + V(0, -.1, .0)), f'seg{n - 1}'))
    b.append(('tongue', tuple(pts[n] + V(0, -.1, -.005)), tuple(pts[n] + V(0, -.16, -.005)), 'head'))
    arm = armature('rig', rt, b)
    sk = Skin()
    for i in range(n):
        r0 = .045 * min(1, (i + 1) / 5) + .006; r1 = .045 * min(1, (i + 2) / 5) + .006
        sk.capsule(tuple(pts[i]), tuple(pts[i + 1]), r0, r1, f'seg{i}', 0 if i % 2 else 1, seg=16, ring=8)
    hd = pts[n]
    sk.sphere(tuple(hd + V(0, -.05, .01)), .055, 'head', 0, (1.05, 1.5, .62))
    for sx in (-1, 1): sk.sphere(tuple(hd + V(sx * .03, -.06, .025)), .011, 'head', 2, seg=10, ring=6)
    sk.capsule(tuple(hd + V(0, -.1, -.005)), tuple(hd + V(0, -.15, -.005)), .004, .003, 'tongue', 3, seg=6, ring=4)
    for sx in (-1, 1): sk.capsule(tuple(hd + V(0, -.15, -.005)), tuple(hd + V(sx * .015, -.175, -.005)), .003, .002, 'tongue', 3, seg=6, ring=4)
    sk.done('body', [M('SnakeGreen', 0x2f7a3a, .4, coat=.6), M('SnakeBand', 0xc8b24a, .4, coat=.6), M('SnakeEye', 0xe8c02a, .2, emit=0x5a4a00, emit_s=.5), M('Tongue', 0xc8203a, .4)], arm)
    rot = {f'seg{i}': cyc(1.2, [(0, 0, .18 * math.sin(k * math.pi / 2 + i * .7)) for k in range(4)]) for i in range(n)}
    bone_clip(arm, 'slither', rot, dur=1.2)
    bone_clip(arm, 'flick', {'tongue': [(0, (0, 0, 0)), (.1, (0, 0, 0)), (.15, (0, 0, 0)), (.3, (0, 0, 0))], 'head': cyc(1, [(-.1, 0, 0), (-.15, 0, .1)])},
              {'tongue': [(0, (0, .06, 0)), (.08, (0, 0, 0)), (.18, (0, 0, 0)), (.26, (0, .06, 0)), (1, (0, .06, 0))]}, dur=1)

# ------------------------------------------------------------ butterfly (Zhuangzi): flutter
def butterfly(rt):
    g = bpy.data.objects.new('butterfly', None); link(g, rt); g.location = (0, 0, .25)
    body = M('BflyBody', 0x1a1a22, .5)
    cyl('thorax', .008, .07, (0, .03, 0), body, g, 12, rot=(math.pi / 2, 0, 0))
    sphere('head', .009, (0, -.045, 0), body, g, 12, 8)
    for sx in (-1, 1): tube(f'antenna{sx}', [Vector((sx * .003, -.05, .004)), Vector((sx * .02, -.08, .03)), Vector((sx * .03, -.09, .05))], .0015, body, g, 6)
    for side, sx in (('L', 1), ('R', -1)):
        w = bpy.data.objects.new(f'wing.{side}', None); link(w, g)
        def ell(cx, cy, rx, ry, ang, n=28):
            out = []
            for k in range(n):
                t = 2 * math.pi * k / n; x, y = math.cos(t) * rx, math.sin(t) * ry
                out.append((cx + x * math.cos(ang) - y * math.sin(ang), cy + x * math.sin(ang) + y * math.cos(ang)))
            return out
        wm = mat('BflyWing', 0x2aa0d8, 0, .25, emit=0x0a4a80, emit_s=.6, coat=.8); dk = mat('BflyEdgeDark', 0x101828, 0, .4)
        for nm, (cx, cy, rx, ry, ang), dz in (('fore', (.055, -.035, .062, .036, -.45), 0), ('hind', (.042, .03, .045, .038, .35), -.001)):
            for lay, sc, m_ in (('rim', 1.0, dk), ('fill', .86, wm)):
                pts = [(sx * x, y) for x, y in ell(cx, cy, rx * sc, ry * sc, ang)]
                o = extrude_shape(f'{nm}_{lay}_{side}', pts, .0015, m_, w)
                o.rotation_euler = (-math.pi / 2, 0, 0); o.location = (0, 0, dz + (.0012 if lay == 'fill' else 0))
        for (x, y, r) in ((.085, -.06, .007), (.1, -.05, .005), (.07, -.07, .005)):
            cyl(f'spot_{side}{x}', r, .004, (sx * x, y, .0005), mat('BflySpot', 0xf4f0e8, 0, .4), w, 10)
        clip(w, 'flutter', 'rotation_euler', cyc(.25, [(0, -sx * .7, 0), (0, sx * .35, 0)]))
    clip(g, 'flutter', 'location', cyc(2, [(0, 0, .25), (.03, -.02, .3), (0, 0, .27), (-.03, .02, .31)]))

# ------------------------------------------------------------ frog in the well (우물 안 개구리): croak / jump
def frog_well(rt):
    stone = mat('WellStone', 0xa29d92, 0, .9)
    prof = [(.55, 0), (.55, .55), (.58, .58), (.58, .62), (.42, .62), (.42, .58), (.4, .55), (.4, .02)]
    lathe('well_wall', prof, (0, 0, 0), stone, rt, 40, close_top=False, close_bot=False)
    for k in range(4):
        torus(f'course{k}', .556, .012, (0, 0, .12 + k * .13), mat('WellMortar', 0x77736a, 0, .95), rt, 40, 6)
    cyl('well_floor', .41, .02, (0, 0, 0), mat('WellWater', 0x2a4a48, 0, .05, coat=1), rt, 40)
    for k in range(10):
        a = k * 2 * math.pi / 10
        crumple(f'moss{k}', .06, (math.cos(a) * .565, math.sin(a) * .565, .59), mat('Moss', 0x4a7a32, 0, .9), rt, seed=k, sub=2, amt=.3)
    roof = bpy.data.objects.new('roof', None); link(roof, rt)
    for sx in (-1, 1): box(f'post{sx}', (.06, .06, .9), (sx * .62, 0, 1.05), T('wood_dark'), roof)
    box('beam', (1.4, .07, .07), (0, 0, 1.52), T('wood_dark'), roof)
    cyl('rope', .008, .7, (0, 0, .82), mat('Rope', 0xc8a868, 0, .9), roof, 8)
    bk = cyl('bucket', .07, .1, (0, 0, .75), T('wood_dark'), roof, 16, r2=.08)
    f = bpy.data.objects.new('frog', None); link(f, rt); f.location = (0, .1, .02)
    skin = mat('FrogGreen', 0x5aa83a, 0, .35, coat=.8); belly = mat('FrogBelly', 0xe8e0a8, 0, .6)
    sphere('frog_body', .07, (0, 0, .05), skin, f, 20, 12, (1, 1.2, .7))
    sphere('frog_belly', .06, (0, -.02, .04), belly, f, 16, 10, (.9, 1.1, .6))
    for sx in (-1, 1):
        sphere(f'frog_eye{sx}', .025, (sx * .035, -.06, .095), skin, f, 14, 8)
        sphere(f'frog_pupil{sx}', .014, (sx * .04, -.075, .1), mat('FrogPupil', 0x0c0c0c, 0, .1, coat=1), f, 10, 6)
        sphere(f'frog_thigh{sx}', .035, (sx * .06, .05, .03), skin, f, 14, 8, (.8, 1.4, .6))
        sphere(f'frog_hand{sx}', .015, (sx * .05, -.08, .01), skin, f, 10, 6, (1.4, 1, .5))
    sac = sphere('frog_throat', .03, (0, -.075, .035), belly, f, 14, 8, (1.2, 1, .8))
    clip(sac, 'croak', 'scale', cyc(1.2, [(1, 1, 1), (1, 1, 1), (2.2, 2, 2), (1, 1, 1)]))
    clip(f, 'jump', 'location', [(0, (0, .1, .02)), (.35, (0, -.05, .45)), (.6, (0, -.3, .62)), (1.0, (0, .1, .02))])
    for k in range(6):
        a = k * math.pi / 3; sphere(f'ripple_rock{k}', .03, (math.cos(a) * .3, math.sin(a) * .3, .02), stone, rt, 10, 6, (1, 1, .5))

# ------------------------------------------------------------ whale: swim
def whale(rt):
    b = [('body', (0, -.6, .6), (0, .4, .6), None), ('tail1', (0, .4, .6), (0, 1.0, .62), 'body'), ('tail2', (0, 1.0, .62), (0, 1.5, .65), 'tail1'),
         ('fin.L', (.3, -.3, .45), (.7, -.15, .35), 'body'), ('fin.R', (-.3, -.3, .45), (-.7, -.15, .35), 'body')]
    arm = armature('rig', rt, b)
    sk = Skin()
    bl = ('tail1', lambda c: min(1, max(0, (c.y - .2) / .5)))
    sk.sphere((0, -.2, .6), .45, 'body', 0, (1, 2.0, .85), seg=32, ring=16, blend=bl)
    sk.sphere((0, -.3, .45), .36, 'body', 1, (.95, 1.8, .55), seg=28, ring=12)
    sk.capsule((0, .5, .62), (0, 1.25, .64), .26, .1, 'tail1', 0, seg=24, ring=10, blend=('tail2', lambda c: min(1, max(0, (c.y - 1.0) / .3))))
    sk.sphere((0, 1.45, .65), .35, 'tail2', 0, (1.6, .35, .1), seg=24, ring=10)
    for sx in (-1, 1):
        sk.sphere((sx * .5, -.2, .4), .22, f'fin.{"L" if sx > 0 else "R"}', 0, (1.2, .45, .1), seg=18, ring=8)
        sk.sphere((sx * .3, -.82, .62), .03, 'body', 2, seg=10, ring=6)
    for k in range(7): sk.capsule((-.22 + k * .07, -.95, .43), (-.25 + k * .085, .1, .3), .012, .012, 'body', 3, seg=6, ring=4)
    sk.sphere((0, .4, .97), .09, 'body', 0, (.6, 1.6, .7), seg=14, ring=8)
    sk.done('body', [M('WhaleBlue', 0x2c4a72, .45, coat=.6), M('WhaleBelly', 0xd8dde0, .6), EYE(), M('WhaleGroove', 0xa8b0b8, .6)], arm)
    bone_clip(arm, 'swim', {'body': cyc(3, [(.04, 0, 0), (-.04, 0, 0)]), 'tail1': cyc(3, [(.2, 0, 0), (-.2, 0, 0)]), 'tail2': cyc(3, [(.35, 0, 0), (-.35, 0, 0)]),
                            'fin.L': cyc(3, [(0, .2, 0), (0, -.15, 0)]), 'fin.R': cyc(3, [(0, -.2, 0), (0, .15, 0)])},
              {'body': cyc(3, [(0, .05, 0), (0, -.05, 0)])}, dur=3)

ASSETS = {'ka_lion': lion, 'ka_camel': camel, 'ka_horse': horse, 'ka_sheep': sheep, 'ka_deer': deer, 'ka_wolf': wolf,
          'ka_rabbit': rabbit, 'ka_eagle': eagle, 'ka_snake': snake, 'ka_butterfly': butterfly, 'ka_frog_well': frog_well, 'ka_whale': whale}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
