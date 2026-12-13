"""Batch 48: more rigged animals: elephant, bear, panda, fox, pig, giraffe, cow (shared quadruped skeleton from a_animals:
'idle' + 'walk' + one signature clip each), penguin, duck, chicken (own small rigs), octopus & bee (object-animated).
Front = -Y, in-place clips.  run: python3 a_animals2.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from rig import armature, Skin, bone_clip, cyc
from mathutils import Vector
from a_animals import quad, eyes, H, M, EYE, V

# ------------------------------------------------------------ elephant: idle / walk / trumpet (trunk rides head+jaw bones)
def elephant(rt):
    S = dict(bl=.85, hz=1.55, br=.62, lr=.17, na=.6, nl=.3, nr=.42, nk=.9, hd=-.45, hl=.5, jaw_drop=.15, tr=.04, knee=.5,
             tail=[(0, .1, -.25), (0, .03, -.3), (0, .02, -.2)], wd=1.6, wa=.22, hoof=True, sw=.95, lx=.38)
    def head(sk, P):
        sk.sphere(H(P, .05, 0, .12), .48, 'head', 0, (1, .95, 1.05))
        b0 = V(*H(P, .38, 0, -.05)); pts = [b0, b0 + V(0, -.15, -.3), b0 + V(0, -.17, -.7), b0 + V(0, -.12, -1.05), b0 + V(0, -.22, -1.2)]
        for i in range(4):
            sk.capsule(tuple(pts[i]), tuple(pts[i + 1]), .16 - i * .03, .13 - i * .03, 'jaw' if i >= 1 else 'head', 0, seg=18, ring=8)
        for i in range(10):
            p = pts[1] + (pts[3] - pts[1]) * (i / 9)
            sk.sphere(tuple(p + V(0, -.1, 0)), .1 - i * .004, 'jaw', 1, (1.15, .3, .18), seg=10, ring=6)
        for sx in (-1, 1):
            sk.sphere(H(P, -.05, sx * .45, .05), .42, 'head', 0, (.15, .85, 1.1))
            sk.sphere(H(P, -.02, sx * .46, .05), .36, 'head', 3, (.12, .75, 1.0))
            sk.capsule(tuple(b0 + V(sx * .16, .05, -.1)), tuple(b0 + V(sx * .24, -.3, -.4)), .055, .03, 'head', 4, seg=12, ring=6)
        eyes(sk, P, (.27, .22, .15), .035, 2)
    def ex(sk, P):
        for side, sx in (('L', 1), ('R', -1)):
            for yy, bn in ((P['fy'], f'front_lower.{side}'), (P['by'], f'back_lower.{side}')):
                for k in range(3): sk.sphere((P['lx'] * sx + (k - 1) * .07, yy - .17, .05), .045, bn, 4, (1, .7, .8), seg=10, ring=6)
    arm, P = quad(rt, S, [M('ElephantGray', 0x8a8c90, .85), M('TrunkRidge', 0x7a7c80, .85), EYE(), M('EarPink', 0xb79a9a, .8), M('Ivory', 0xf1ead8, .4)], head, ex)
    bone_clip(arm, 'trumpet', {'neck': [(0, (0, 0, 0)), (.4, (-.25, 0, 0)), (2.2, (-.25, 0, 0)), (2.6, (0, 0, 0))],
                               'head': [(0, (0, 0, 0)), (.4, (-.2, 0, 0)), (2.2, (-.2, 0, 0)), (2.6, (0, 0, 0))],
                               'jaw': [(0, (0, 0, 0)), (.5, (-1.4, 0, 0)), (1.2, (-1.5, 0, .2)), (1.8, (-1.5, 0, -.2)), (2.2, (-1.4, 0, 0)), (2.6, (0, 0, 0))],
                               'front_upper.L': [(0, (0, 0, 0)), (.5, (-.6, 0, 0)), (2.0, (-.6, 0, 0)), (2.6, (0, 0, 0))],
                               'front_lower.L': [(0, (0, 0, 0)), (.5, (.9, 0, 0)), (2.0, (.9, 0, 0)), (2.6, (0, 0, 0))]}, dur=2.6, cyclic=False)

# ------------------------------------------------------------ bear: idle / walk / stand (rears up on hind legs)
def bear_head(mfur, mmuzzle):
    def head(sk, P):
        sk.sphere(H(P, .1, 0, .02), .2, 'head', 0, (1.05, 1, .95))
        sk.capsule(H(P, .18, 0, -.03), H(P, .32, 0, -.05), .09, .07, 'head', 1, seg=18)
        sk.sphere(H(P, .34, 0, -.02), .035, 'head', 3, (1.3, .9, .8))
        sk.capsule(H(P, .16, 0, -.1), H(P, .3, 0, -.11), .05, .04, 'jaw', 1)
        for sx in (-1, 1): sk.sphere(H(P, .02, sx * .15, .17), .055, 'head', 0, (1, .5, 1))
        eyes(sk, P, (.08, .2, .07), .022, 2)
    return head
def bear_stand(arm):
    bone_clip(arm, 'stand', {'hips': [(0, (0, 0, 0)), (.8, (-1.1, 0, 0)), (2.6, (-1.1, 0, 0)), (3.2, (0, 0, 0))],
                             'back_upper.L': [(0, (0, 0, 0)), (.8, (1.1, 0, 0)), (2.6, (1.1, 0, 0)), (3.2, (0, 0, 0))],
                             'back_upper.R': [(0, (0, 0, 0)), (.8, (1.1, 0, 0)), (2.6, (1.1, 0, 0)), (3.2, (0, 0, 0))],
                             'front_upper.L': [(0, (0, 0, 0)), (.8, (-.4, 0, .3)), (1.4, (-.9, 0, .3)), (2.0, (-.4, 0, .3)), (2.6, (-.4, 0, .3)), (3.2, (0, 0, 0))],
                             'front_upper.R': [(0, (0, 0, 0)), (.8, (-.4, 0, -.3)), (1.4, (-.9, 0, -.3)), (2.0, (-.4, 0, -.3)), (2.6, (-.4, 0, -.3)), (3.2, (0, 0, 0))],
                             'neck': [(0, (0, 0, 0)), (.8, (.9, 0, 0)), (2.6, (.9, 0, 0)), (3.2, (0, 0, 0))],
                             'jaw': [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (1.2, (.4, 0, 0)), (2.0, (.4, 0, 0)), (2.2, (0, 0, 0))]}, dur=3.2, cyclic=False)
def bear(rt):
    S = dict(bl=.5, hz=.8, br=.38, lr=.085, na=1.0, nl=.3, nr=.2, hd=-.25, hl=.35, jaw_drop=.06, tr=.06, knee=.5,
             tail=[(0, .06, -.02), (0, .03, -.03), (0, .02, -.02)], wd=1.2, wa=.28, sw=.95)
    arm, P = quad(rt, S, [M('BearBrown', 0x5b3b25, .9), M('BearMuzzle', 0xa07a55, .85), EYE(), M('BearNose', 0x141010, .4)], bear_head(0, 1))
    bear_stand(arm)

# ------------------------------------------------------------ panda: idle / walk / munch (bamboo in paw)
def panda(rt):
    S = dict(bl=.45, hz=.72, br=.34, lr=.08, na=.75, nl=.42, nr=.19, hd=-.2, hl=.3, jaw_drop=.06, tr=.05, knee=.5,
             tail=[(0, .05, -.02), (0, .02, -.02), (0, .01, -.01)], wd=1.2, wa=.25, sw=.97, leg_mi=4, paw_mi=4)
    def head(sk, P):
        sk.sphere(H(P, .1, 0, .02), .21, 'head', 1, (1.08, 1, .95))
        sk.capsule(H(P, .2, 0, -.04), H(P, .3, 0, -.05), .085, .07, 'head', 1, seg=18)
        sk.sphere(H(P, .32, 0, -.02), .03, 'head', 3, (1.3, .9, .8))
        sk.capsule(H(P, .18, 0, -.1), H(P, .28, 0, -.1), .045, .04, 'jaw', 1)
        for sx in (-1, 1):
            sk.sphere(H(P, .0, sx * .15, .17), .06, 'head', 4, (1, .5, 1))
            sk.sphere(H(P, .275, sx * .075, .055), .05, 'head', 4, (.85, .5, 1.25))
        eyes(sk, P, (.075, .3, .06), .015, 2)
    def ex(sk, P):
        sk.sphere((0, P['fy'] + .1, P['hz'] + .0), P['br'] * 1.12, 'chest', 4, (1.0, .42, 1.12), seg=24, ring=12)
        sk.capsule(tuple(P['nb'] + V(0, .02, -.02)), tuple(P['nb'] * .5 + P['nt'] * .5), .2, .17, 'neck', 4, seg=20, ring=8)
        bam = [V(P['lx'], P['fy'] - .25, .3), V(P['lx'] - .05, P['fy'] - .35, .9)]
        sk.capsule(tuple(bam[0]), tuple(bam[1]), .025, .02, 'front_lower.L', 5, seg=10, ring=6)
        for k in range(3): sk.sphere(tuple(bam[1] + V(.04 * (k - 1), -.02, -.05 * k)), .05, 'front_lower.L', 6, (.4, .1, 1.2), seg=10, ring=6)
    arm, P = quad(rt, S, [M('PandaWhite', 0xf2f0ea, .9), M('PandaWhite', 0xf2f0ea, .9), EYE(), M('PandaNose', 0x141010, .4), M('PandaBlack', 0x1b1b1d, .9),
                         M('Bamboo', 0x6aa84f, .5), M('BambooLeaf', 0x4f8f3a, .6)], head, ex)
    bone_clip(arm, 'munch', {'front_upper.L': cyc(1.2, [(-.9, 0, .2), (-1.1, 0, .2)]), 'front_lower.L': cyc(1.2, [(1.2, 0, 0), (1.4, 0, 0)]),
                             'jaw': cyc(.4, [(0, 0, 0), (.25, 0, 0)]), 'head': cyc(1.2, [(.1, 0, .1), (.15, 0, -.05)])}, dur=1.2)

# ------------------------------------------------------------ fox: idle / walk / pounce
def fox(rt):
    S = dict(bl=.26, hz=.38, br=.12, lr=.022, na=.8, nl=.13, nr=.075, hd=-.3, hl=.2, jaw_drop=.03, tr=.06, knee=.5,
             tail=[(0, .14, -.06), (0, .14, -.05), (0, .12, .0)], wd=.7, sw=.85)
    def head(sk, P):
        sk.sphere(H(P, .05, 0, .01), .075, 'head', 0, (1.1, 1, .9))
        sk.capsule(H(P, .08, 0, -.01), H(P, .2, 0, -.03), .04, .015, 'head', 1, seg=14)
        sk.sphere(H(P, .205, 0, -.025), .014, 'head', 3, seg=10, ring=6)
        sk.capsule(H(P, .08, 0, -.04), H(P, .18, 0, -.045), .022, .012, 'jaw', 1)
        for sx in (-1, 1):
            sk.lathe([(.035, 0), (.002, .09)], H(P, .0, sx * .045, .05), 'head', 0, n=4, scale=(1, .45))
            sk.lathe([(.022, 0), (.002, .06)], H(P, -.003, sx * .045, .055), 'head', 4, n=4, scale=(1, .3))
        eyes(sk, P, (.04, .09, .025), .011, 2)
    def ex(sk, P):
        for i in range(3):
            a, b = P['tail'][i], P['tail'][i + 1]
            sk.capsule(tuple(a), tuple(b), .04 + .025 * i, .06 + .02 * i, f'tail{i + 1}', 0 if i < 2 else 1, seg=14, ring=8)
        sk.sphere(tuple(P['nb'] * .4 + P['nt'] * .6 + V(0, -.03, -.03)), .06, 'neck', 1, seg=12, ring=8)
        for side, sx in (('L', 1), ('R', -1)):
            for yy, bn in ((P['fy'], f'front_lower.{side}'), (P['by'], f'back_lower.{side}')):
                sk.capsule((P['lx'] * sx, yy, .08), (P['lx'] * sx, yy, .015), .02, .02, bn, 4, seg=10, ring=6)
    arm, P = quad(rt, S, [M('FoxOrange', 0xd4682a, .8), M('FoxWhite', 0xf4ede2, .85), EYE(), M('FoxNose', 0x141010, .4), M('FoxDark', 0x2a1a14, .85)], head, ex)
    bone_clip(arm, 'pounce', {'hips': [(0, (0, 0, 0)), (.5, (.25, 0, 0)), (.8, (-.4, 0, 0)), (1.1, (.2, 0, 0)), (1.6, (0, 0, 0))],
                              'back_upper.L': [(0, (0, 0, 0)), (.5, (-.5, 0, 0)), (.8, (.8, 0, 0)), (1.6, (0, 0, 0))],
                              'back_upper.R': [(0, (0, 0, 0)), (.5, (-.5, 0, 0)), (.8, (.8, 0, 0)), (1.6, (0, 0, 0))],
                              'front_upper.L': [(0, (0, 0, 0)), (.8, (-1.0, 0, 0)), (1.1, (.3, 0, 0)), (1.6, (0, 0, 0))],
                              'front_upper.R': [(0, (0, 0, 0)), (.8, (-1.0, 0, 0)), (1.1, (.3, 0, 0)), (1.6, (0, 0, 0))],
                              'neck': [(0, (0, 0, 0)), (.8, (.5, 0, 0)), (1.1, (.7, 0, 0)), (1.6, (0, 0, 0))]},
              {'hips': [(0, (0, 0, 0)), (.5, (0, 0, -.06)), (.85, (0, -.05, .2)), (1.1, (0, -.06, 0)), (1.6, (0, 0, 0))]}, dur=1.6, cyclic=False)

# ------------------------------------------------------------ pig: idle / walk / sniff (snout wiggle, curly tail)
def pig(rt):
    S = dict(bl=.36, hz=.42, br=.22, lr=.04, na=.5, nl=.06, nr=.14, hd=-.15, hl=.22, jaw_drop=.04, tr=.012, knee=.5,
             tail=[(0, .03, .03), (.03, .01, .02), (0, -.02, .02)], wd=.7, hoof=True, sw=1.0, belly=1.05)
    def head(sk, P):
        sk.sphere(H(P, .06, 0, 0), .14, 'head', 0, (1, 1, .95))
        sk.capsule(H(P, .12, 0, -.02), H(P, .2, 0, -.03), .06, .065, 'head', 0, seg=16)
        sk.sphere(H(P, .215, 0, -.03), .065, 'head', 1, (1, .25, .85))
        for sx in (-1, 1):
            sk.sphere(H(P, .232, sx * .022, -.03), .012, 'head', 3, (1, .4, 1.4), seg=8, ring=6)
            sk.lathe([(.06, 0), (.002, .1)], H(P, .02, sx * .08, .08), 'head', 0, n=4, scale=(1, .4))
        sk.capsule(H(P, .1, 0, -.08), H(P, .18, 0, -.08), .03, .025, 'jaw', 0)
        eyes(sk, P, (.06, .12, .05), .013, 2)
    arm, P = quad(rt, S, [M('PigPink', 0xf2a7a8, .6), M('Snout', 0xe68f92, .55), EYE(), M('Nostril', 0x6a2a2c, .5)], head)
    bone_clip(arm, 'sniff', {'neck': [(0, (0, 0, 0)), (.4, (.5, 0, 0)), (2.0, (.5, 0, 0)), (2.4, (0, 0, 0))],
                             'head': cyc(.3, [(.05, 0, .1), (.1, 0, -.1)]),
                             'tail1': cyc(.3, [(0, 0, .5), (0, 0, -.5)])}, dur=2.4)

# ------------------------------------------------------------ giraffe: idle / walk / browse (long neck reaches up, chews)
def giraffe(rt):
    S = dict(bl=.55, hz=1.6, br=.32, lr=.05, na=.35, nl=1.6, nr=.12, nk=.55, hd=-1.15, hl=.42, jaw_drop=.04, tr=.025, knee=.55,
             tail=[(0, .06, -.25), (0, .02, -.3), (0, .01, -.2)], wd=1.4, wa=.25, hoof=True, sw=.8)
    def head(sk, P):
        sk.capsule(H(P, .0), H(P, .38, 0, -.02), .085, .055, 'head', 0, seg=18)
        sk.capsule(H(P, .2, 0, -.06), H(P, .36, 0, -.07), .035, .03, 'jaw', 1)
        for sx in (-1, 1):
            sk.capsule(H(P, .0, sx * .04, .06), H(P, -.04, sx * .05, .2), .015, .012, 'head', 3, seg=8, ring=6)
            sk.sphere(H(P, -.04, sx * .05, .21), .025, 'head', 3, seg=10, ring=6)
            sk.sphere(H(P, .04, sx * .11, .06), .04, 'head', 0, (.4, .9, 1.4), seg=10, ring=6)
        eyes(sk, P, (.075, .1, .04), .02, 2)
    def ex(sk, P):
        rnd = random.Random(11)
        for k in range(70):
            u = rnd.uniform(-1, 1); a = rnd.uniform(.2, math.pi - .2); s = rnd.choice((-1, 1))
            c = V(s * math.sin(a) * P['br'] * .99, u * P['bl'] * 1.1, P['hz'] + math.cos(a) * P['br'] * 1.0)
            sk.sphere(tuple(c), rnd.uniform(.06, .09), 'hips' if u > 0 else 'chest', 4, (.2 if abs(c.x) > .2 else 1, 1, .2 if abs(c.x) <= .2 else 1), seg=8, ring=6)
        for k in range(16):
            t = k / 15; c = P['nb'] + (P['nt'] - P['nb']) * t
            for sx in (-1, 1): sk.sphere(tuple(c + V(sx * .12 * (1 - .45 * t) * .95, rnd.uniform(-.02, .02), 0)), .045, 'neck', 4, (.2, 1, 1), seg=8, ring=6)
        for k in range(10):
            t = k / 9; c = P['nb'] + (P['nt'] - P['nb']) * t
            sk.sphere(tuple(c + V(0, .07, .0)), .03, 'neck', 1, (.5, 1, 1.4), seg=8, ring=6)
    arm, P = quad(rt, S, [M('GiraffeTan', 0xe0b56a, .8), M('GiraffeMane', 0x6b4321, .9), EYE(), M('Ossicone', 0x3a2a1c, .6), M('GiraffeSpot', 0x8a4f22, .85)], head, ex)
    bone_clip(arm, 'browse', {'neck': [(0, (0, 0, 0)), (.8, (-.35, 0, 0)), (3.2, (-.35, 0, 0)), (4, (0, 0, 0))],
                              'head': [(0, (0, 0, 0)), (.8, (-.5, 0, 0)), (1.6, (-.4, 0, .15)), (2.4, (-.5, 0, -.1)), (3.2, (-.5, 0, 0)), (4, (0, 0, 0))],
                              'jaw': cyc(4, [(0, 0, 0), (.15, 0, 0)] * 4)}, dur=4)

# ------------------------------------------------------------ cow: idle / walk / moo (Holstein patches, bell)
def cow(rt):
    S = dict(bl=.6, hz=.95, br=.33, lr=.055, na=.6, nl=.25, nr=.17, hd=-.7, hl=.4, jaw_drop=.06, tr=.03, knee=.5,
             tail=[(0, .05, -.2), (0, .02, -.3), (0, .01, -.25)], wd=1.2, hoof=True, sw=.9)
    def head(sk, P):
        sk.capsule(H(P, .0), H(P, .3), .13, .1, 'head', 0, seg=18)
        sk.sphere(H(P, .34, 0, -.01), .1, 'head', 1, (1.15, .8, .85))
        for sx in (-1, 1):
            sk.sphere(H(P, .4, sx * .04, .0), .015, 'head', 3, seg=8, ring=6)
            sk.sphere(H(P, .04, sx * .16, .06), .06, 'head', 0, (1.2, .5, .5))
            sk.capsule(H(P, .0, sx * .07, .12), H(P, -.04, sx * .2, .2), .025, .012, 'head', 5, seg=10, ring=6)
        sk.capsule(H(P, .16, 0, -.1), H(P, .32, 0, -.1), .055, .045, 'jaw', 0)
        eyes(sk, P, (.1, .12, .06), .02, 2)
        sk.sphere(H(P, .05, .08, .12), .07, 'head', 4, (1, 1, .4), seg=10, ring=6)
    def ex(sk, P):
        rnd = random.Random(3)
        for k in range(14):
            u = rnd.uniform(-.9, .9); a = rnd.uniform(.2, math.pi - .2); s = rnd.choice((-1, 1))
            c = V(s * math.sin(a) * P['br'] * 1.0, u * P['bl'], P['hz'] + math.cos(a) * P['br'])
            sk.sphere(tuple(c), rnd.uniform(.11, .17), 'hips' if u > 0 else 'chest', 4, (.15 if abs(c.x) > .15 else 1, 1.2, .15 if abs(c.x) <= .15 else .9), seg=12, ring=6)
        sk.sphere((0, P['by'] - .15, P['hz'] - P['br'] * .9), .1, 'hips', 1, (1, 1.2, .7))
        bc = P['nb'] * .6 + P['nt'] * .4 + V(0, -.12, -.16)
        sk.capsule(tuple(bc + V(-.1, .05, .1)), tuple(bc + V(.1, .05, .1)), .015, .015, 'neck', 6, seg=8, ring=4)
        sk.lathe([(.03, 0), (.055, -.03), (.06, -.09), (.0, -.09)], tuple(bc + V(0, 0, .06)), 'neck', 6, n=16)
    arm, P = quad(rt, S, [M('CowWhite', 0xf3f0ea, .85), M('CowMuzzle', 0xe6a7a4, .6), EYE(), M('Nostril', 0x5a2a2a, .5), M('CowBlack', 0x1d1c1c, .85),
                         M('Horn', 0xe8dcc0, .5), M('BellBrass', 0xd6a83a, .3, .8)], head, ex)
    bone_clip(arm, 'moo', {'neck': [(0, (0, 0, 0)), (.4, (-.25, 0, 0)), (1.8, (-.25, 0, 0)), (2.2, (0, 0, 0))],
                           'head': [(0, (0, 0, 0)), (.4, (-.35, 0, 0)), (1.8, (-.35, 0, 0)), (2.2, (0, 0, 0))],
                           'jaw': [(0, (0, 0, 0)), (.5, (.35, 0, 0)), (1.7, (.3, 0, 0)), (2.0, (0, 0, 0))]}, dur=2.2, cyclic=False)

# ------------------------------------------------------------ penguin: idle / waddle / flap
def penguin(rt):
    b = [('body', (0, 0, .05), (0, 0, .45), None), ('head', (0, 0, .45), (0, 0, .62), 'body')]
    for side, sx in (('L', 1), ('R', -1)):
        b += [(f'flipper.{side}', (sx * .13, 0, .4), (sx * .17, 0, .15), 'body'), (f'foot.{side}', (sx * .06, 0, .05), (sx * .06, -.08, 0), 'body')]
    arm = armature('rig', rt, b)
    sk = Skin()
    sk.sphere((0, 0, .27), .17, 'body', 0, (1, .95, 1.5))
    sk.sphere((0, -.07, .26), .145, 'body', 1, (1, .75, 1.5))
    sk.sphere((0, 0, .53), .11, 'head', 0, (1, 1, 1))
    for sx in (-1, 1):
        sk.sphere((sx * .045, -.08, .55), .035, 'head', 1, (1, .6, 1.1), seg=10, ring=6)
        sk.sphere((sx * .045, -.1, .56), .013, 'head', 3, seg=8, ring=6)
        sk.sphere((sx * .07, -.06, .48), .04, 'head', 4, (1, .6, .6), seg=10, ring=6)
        sk.capsule((sx * .13, 0, .4), (sx * .17, -.01, .16), .03, .015, f'flipper.{sx > 0 and "L" or "R"}', 0, seg=10, ring=6)
        sk.sphere((sx * .06, -.05, .015), .045, f'foot.{sx > 0 and "L" or "R"}', 2, (1, 1.5, .3), seg=10, ring=6)
    sk.capsule((0, -.1, .52), (0, -.18, .5), .025, .008, 'head', 2, seg=10, ring=6)
    sk.done('body', [M('PengBlack', 0x1d1f24, .5), M('PengWhite', 0xf4f4f0, .6), M('PengOrange', 0xf09a24, .5), EYE(), M('PengBlush', 0xf6c045, .5)], arm)
    bone_clip(arm, 'idle', {'head': cyc(4, [(0, 0, 0), (0, 0, .4), (0, 0, .4), (0, 0, -.3)]), 'flipper.L': cyc(4, [(0, 0, 0), (0, .05, 0)]), 'flipper.R': cyc(4, [(0, 0, 0), (0, -.05, 0)])}, dur=4)
    d = .5
    bone_clip(arm, 'waddle', {'body': cyc(d, [(0, .15, 0), (0, -.15, 0)]), 'head': cyc(d, [(0, -.1, 0), (0, .1, 0)]),
                              'foot.L': cyc(d, [(-.4, 0, 0), (0, 0, 0)]), 'foot.R': cyc(d, [(0, 0, 0), (-.4, 0, 0)]),
                              'flipper.L': cyc(d, [(0, .3, 0), (0, .15, 0)]), 'flipper.R': cyc(d, [(0, -.15, 0), (0, -.3, 0)])}, dur=d)
    bone_clip(arm, 'flap', {'flipper.L': cyc(.3, [(0, .2, 0), (0, 1.0, 0)]), 'flipper.R': cyc(.3, [(0, -.2, 0), (0, -1.0, 0)]), 'head': cyc(.6, [(-.2, 0, 0), (-.3, 0, 0)])},
              {'body': cyc(.3, [(0, 0, 0), (0, .02, 0)])}, dur=.6)

# ------------------------------------------------------------ duck: swim (paddle + bob) / dabble (tail-up dive) / quack
def duck(rt):
    b = [('body', (0, .1, .1), (0, -.1, .12), None), ('neck', (0, -.1, .12), (0, -.12, .24), 'body'), ('head', (0, -.12, .24), (0, -.2, .26), 'neck'),
         ('bill', (0, -.2, .25), (0, -.27, .24), 'head'), ('tail', (0, .1, .1), (0, .18, .15), 'body')]
    for side, sx in (('L', 1), ('R', -1)):
        b += [(f'wing.{side}', (sx * .07, -.05, .15), (sx * .08, .12, .15), 'body'), (f'foot.{side}', (sx * .04, .03, .04), (sx * .04, .06, -.04), 'body')]
    arm = armature('rig', rt, b)
    sk = Skin()
    sk.sphere((0, 0, .11), .11, 'body', 0, (.85, 1.5, .75))
    sk.sphere((0, -.07, .1), .085, 'body', 1, (.85, .9, .8))
    sk.capsule((0, -.1, .13), (0, -.12, .23), .045, .04, 'neck', 2, seg=12, ring=6)
    sk.sphere((0, -.14, .26), .055, 'head', 2, (.9, 1.1, .95))
    torus_ring = [sk.sphere((sx * .03, -.1, .2), .02, 'neck', 5, (1.6, 1, .4), seg=8, ring=4) for sx in (-1, 1)]
    sk.capsule((0, -.19, .25), (0, -.26, .24), .022, .015, 'bill', 3, seg=10, ring=6)
    sk.sphere((0, -.26, .243), .02, 'bill', 3, (1, 1, .35), seg=10, ring=6)
    for sx in (-1, 1):
        sk.sphere((sx * .035, -.17, .275), .01, 'head', 4, seg=8, ring=6)
        sk.sphere((sx * .07, .03, .14), .07, f'wing.{"L" if sx > 0 else "R"}', 6, (.35, 1.3, .55), seg=12, ring=8)
        sk.sphere((sx * .04, .06, -.035), .03, f'foot.{"L" if sx > 0 else "R"}', 3, (1, 1.4, .25), seg=8, ring=6)
    sk.sphere((0, .16, .14), .04, 'tail', 1, (1, 1.2, .6), seg=10, ring=6)
    sk.done('body', [M('DuckBrown', 0x8a6a4a, .7), M('DuckChest', 0x6a3a2a, .7), M('MallardGreen', 0x1f6a4a, .3, coat=.6), M('DuckYellow', 0xf0b830, .5), EYE(),
                     M('NeckRing', 0xf4f4f0, .6), M('DuckWing', 0x9a8a78, .7)], arm)
    bone_clip(arm, 'swim', {'foot.L': cyc(.8, [(.6, 0, 0), (-.4, 0, 0)]), 'foot.R': cyc(.8, [(-.4, 0, 0), (.6, 0, 0)]), 'head': cyc(1.6, [(0, 0, .15), (0, 0, -.15)]),
                            'tail': cyc(.8, [(0, 0, .15), (0, 0, -.15)])}, {'body': cyc(1.6, [(0, 0, 0), (0, .01, 0)])}, dur=1.6)
    bone_clip(arm, 'dabble', {'body': [(0, (0, 0, 0)), (.4, (1.3, 0, 0)), (1.6, (1.3, 0, 0)), (2.0, (0, 0, 0))],
                              'foot.L': cyc(2, [(.8, 0, 0), (-.6, 0, 0)] * 3), 'foot.R': cyc(2, [(-.6, 0, 0), (.8, 0, 0)] * 3)}, dur=2.0)
    bone_clip(arm, 'quack', {'bill': cyc(.3, [(0, 0, 0), (-.3, 0, 0)]), 'neck': cyc(.6, [(-.1, 0, 0), (.1, 0, 0)])}, dur=.6)

# ------------------------------------------------------------ chicken: idle / peck / walk (comb, wattle)
def chicken(rt):
    b = [('body', (0, .1, .22), (0, -.08, .25), None), ('neck', (0, -.08, .25), (0, -.11, .38), 'body'), ('head', (0, -.11, .38), (0, -.17, .4), 'neck'),
         ('tail', (0, .1, .25), (0, .16, .38), 'body')]
    for side, sx in (('L', 1), ('R', -1)):
        b += [(f'leg.{side}', (sx * .05, 0, .17), (sx * .05, .0, .02), 'body'), (f'wing.{side}', (sx * .09, -.05, .27), (sx * .1, .1, .23), 'body')]
    arm = armature('rig', rt, b)
    sk = Skin()
    sk.sphere((0, .01, .24), .12, 'body', 0, (.85, 1.25, .95))
    sk.capsule((0, -.08, .27), (0, -.11, .37), .055, .045, 'neck', 0, seg=12, ring=6)
    sk.sphere((0, -.12, .4), .05, 'head', 0, (.9, 1.1, 1))
    for k in range(4): sk.sphere((0, -.14 + k * .022, .45 + (1.5 - abs(k - 1.5)) * .008), .018, 'head', 1, (.4, 1, 1.2), seg=8, ring=6)
    sk.sphere((0, -.17, .36), .016, 'head', 1, (.6, .8, 1.4), seg=8, ring=6)
    sk.capsule((0, -.16, .4), (0, -.2, .39), .015, .006, 'head', 2, seg=8, ring=6)
    for sx in (-1, 1):
        sk.sphere((sx * .035, -.14, .41), .009, 'head', 3, seg=8, ring=6)
        sk.sphere((sx * .09, .02, .25), .08, f'wing.{"L" if sx > 0 else "R"}', 0, (.3, 1.2, .7), seg=12, ring=8)
        sk.capsule((sx * .05, .0, .14), (sx * .05, .0, .02), .012, .01, f'leg.{"L" if sx > 0 else "R"}', 2, seg=8, ring=4)
        for a in (-.5, 0, .5): sk.capsule((sx * .05, 0, .01), (sx * .05 + math.sin(a) * .05, -math.cos(a) * .05, .005), .006, .004, f'leg.{"L" if sx > 0 else "R"}', 2, seg=6, ring=4)
    for k in range(5):
        a = (k - 2) * .25; sk.capsule((0, .11, .27), (math.sin(a) * .06, .17, .42 - abs(a) * .1), .03, .015, 'tail', 4, seg=8, ring=6)
    sk.done('body', [M('HenWhite', 0xf3efe6, .8), M('Comb', 0xd62a2a, .5), M('HenYellow', 0xf0b030, .5), EYE(), M('TailDark', 0x3a3530, .6, coat=.4)], arm)
    bone_clip(arm, 'idle', {'head': cyc(3, [(0, 0, 0), (0, 0, .6), (0, 0, .6), (0, 0, -.5), (0, 0, -.5)]), 'tail': cyc(3, [(0, 0, 0), (.05, 0, 0)])}, dur=3)
    bone_clip(arm, 'peck', {'body': [(0, (0, 0, 0)), (.2, (.5, 0, 0)), (.3, (.6, 0, 0)), (.4, (.5, 0, 0)), (.5, (.6, 0, 0)), (.8, (0, 0, 0)), (1.4, (0, 0, 0))],
                            'neck': [(0, (0, 0, 0)), (.2, (.6, 0, 0)), (.3, (.8, 0, 0)), (.4, (.6, 0, 0)), (.5, (.8, 0, 0)), (.8, (0, 0, 0)), (1.4, (0, 0, 0))],
                            'leg.L': [(0, (0, 0, 0)), (.2, (-.5, 0, 0)), (.8, (-.5, 0, 0)), (1.0, (0, 0, 0)), (1.4, (0, 0, 0))],
                            'leg.R': [(0, (0, 0, 0)), (.2, (-.5, 0, 0)), (.8, (-.5, 0, 0)), (1.0, (0, 0, 0)), (1.4, (0, 0, 0))]}, dur=1.4)
    d = .6
    bone_clip(arm, 'walk', {'leg.L': cyc(d, [(.5, 0, 0), (-.4, 0, 0)]), 'leg.R': cyc(d, [(-.4, 0, 0), (.5, 0, 0)]), 'neck': cyc(d / 2, [(.25, 0, 0), (-.15, 0, 0)])},
              {'body': cyc(d / 2, [(0, 0, 0), (0, .01, 0)])}, dur=d)

# ------------------------------------------------------------ octopus: 8 tentacle chains curl and wave ('swim', 'wave')
def octopus(rt):
    sk_m = mat('OctoRed', 0xc8483a, 0, .35, coat=.5); su = mat('Sucker', 0xf2c0a8, 0, .5)
    g = bpy.data.objects.new('octopus', None); link(g, rt); g.location = (0, 0, .35)
    lathe('mantle', [(0, -.05), (.15, -.04), (.2, .1), (.17, .3), (.08, .42), (0, .44)], (0, 0, 0), sk_m, g, 32)
    for sx in (-1, 1):
        sphere(f'eye_white{sx}', .05, (sx * .12, -.11, .05), mat('OctoEyeW', 0xfff6e0, 0, .3), g, 12, 8)
        sphere(f'eye_pupil{sx}', .025, (sx * .13, -.15, .05), mat('OctoPupil', 0x111111, 0, .3), g, 10, 6, (1, .6, 1.4))
    for t in range(8):
        a = t * 2 * math.pi / 8 + math.pi / 8
        prev = bpy.data.objects.new(f'tent{t}_0', None); link(prev, g); prev.location = (math.cos(a) * .12, math.sin(a) * .12, -.04)
        prev.rotation_euler = (0, 0, a)
        root = prev
        for s in range(6):
            r0 = .045 * (1 - s / 7)
            seg = cyl(f'tent_seg{t}_{s}', r0, .1, (0, 0, 0), sk_m, prev, 12, r2=r0 * .85, rot=(0, math.pi / 2, 0))
            sphere(f'sucker{t}_{s}', r0 * .5, (.05, 0, -r0 * .8), su, prev, 8, 4, (1, 1, .4))
            nxt = bpy.data.objects.new(f'tent{t}_{s + 1}', None); link(nxt, prev); nxt.location = (.1, 0, 0)
            ph = t * .8 + s * .5
            clip(prev, 'swim', 'rotation_euler', cyck(2.0, [(0, .25 + .15 * math.sin(ph), 0), (0, .05 + .15 * math.sin(ph + 1), 0)]) if s else cyck(2.0, [(0, .5, a), (0, .1, a)]))
            clip(prev, 'wave', 'rotation_euler', cyck(1.5, [(.3 * math.sin(ph + k), .25, 0) for k in range(3)]) if s else cyck(1.5, [(0, .3, a + .1), (0, .3, a - .1)]))
            prev = nxt
    clip(g, 'swim', 'location', cyck(2.0, [(0, 0, .35), (0, 0, .45)]))
    clip(g, 'swim', 'scale', cyck(2.0, [(1, 1, 1), (.92, .92, 1.1)]))
    rest(0)

def cyck(dur, vals):
    n = len(vals); return [(dur * i / n, vals[i]) for i in range(n)] + [(dur, vals[0])]

# ------------------------------------------------------------ bee: buzzing flight loop around a flower ('buzz')
def bee(rt):
    lathe('flower_stem', [(0, 0), (.012, 0), (.012, .6), (0, .6)], (0, 0, 0), mat('Stem', 0x4f8f3a, 0, .6), rt, 8)
    for k in range(8):
        a = k * math.pi / 4
        sphere(f'petal{k}', .07, (math.cos(a) * .08, math.sin(a) * .08, .6), mat('PetalYellow', 0xffd23f, 0, .6), rt, 10, 6, (1.4, .7, .25)).rotation_euler = (0, 0, a)
    sphere('flower_center', .045, (0, 0, .61), mat('FlowerCenter', 0x6b3a1a, 0, .8), rt, 12, 6, (1, 1, .5))
    path = bpy.data.objects.new('flight', None); link(path, rt); path.location = (0, 0, .7)
    b = bpy.data.objects.new('bee', None); link(b, path); b.location = (.35, 0, 0)
    for k in range(5):
        c = 0x1b1b1b if k % 2 else 0xffc21a
        sphere(f'bee_band{k}', .05 - abs(k - 2) * .007, (0, -.04 + k * .025, 0), mat(f'BeeBand{k % 2}', c, 0, .5), b, 16, 8, (1, .45, 1))
    sphere('bee_head', .035, (0, -.08, .005), mat('BeeBand1', 0x1b1b1b, 0, .5), b, 12, 8)
    for sx in (-1, 1):
        sphere(f'bee_eye{sx}', .012, (sx * .02, -.105, .01), mat('BeeEye', 0x111111, 0, .2), b, 8, 6)
        stick_pts = [(sx * .01, -.1, .03), (sx * .025, -.13, .06)]
        tube(f'antenna{sx}', stick_pts, .003, mat('BeeBand1', 0x1b1b1b, 0, .5), b, 4)
        w = bpy.data.objects.new(f'wing{sx}', None); link(w, b); w.location = (sx * .02, 0, .04)
        sphere(f'wing_mem{sx}', .05, (sx * .04, 0, .01), mat('BeeWing', 0xe8f4ff, 0, .05, alpha=.4, double=True), w, 12, 6, (1, .55, .05))
        clip(w, 'buzz', 'rotation_euler', cyck(.08, [(0, sx * .6, 0), (0, -sx * .4, 0)]))
    stinger = sphere('stinger', .008, (0, .08, -.005), mat('BeeBand1', 0x1b1b1b, 0, .5), b, 6, 4, (1, 2, 1))
    clip(path, 'buzz', 'rotation_euler', [(0, (0, 0, 0)), (4, (0, 0, 2 * math.pi))], linear=True)
    clip(b, 'buzz', 'location', cyck(4, [(.35, 0, 0), (.3, 0, .08), (.38, 0, -.04), (.32, 0, .05)]))
    rest(0)

ASSETS = {'ka_elephant': elephant, 'ka_bear': bear, 'ka_panda': panda, 'ka_fox': fox, 'ka_pig': pig, 'ka_giraffe': giraffe, 'ka_cow': cow,
          'ka_penguin': penguin, 'ka_duck': duck, 'ka_chicken': chicken, 'ka_octopus': octopus, 'ka_bee': bee}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
