"""Batch 32: rigged thinkers for philosophy explainers (same 17-bone skeleton + all 27 human clips as ka_person_man).
Stylized, period-costume stand-ins, not portraits: Socrates, Plato, Aristotle, Diogenes, Confucius, Joseon seonbi,
Descartes, Kant, Nietzsche, de Beauvoir.  run: python3 a_thinkers.py [name ...]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from a_people import person, coat, EYES
from a_characters import M, SKIN

def himation(sk, P, s, mi):
    """draped cloak: diagonal sash over the left shoulder + back panel"""
    sk.capsule(P(.16, -.07, 1.45), P(0, -.12, 1.22), .06 * s, .06 * s, 'chest', mi)
    sk.capsule(P(0, -.12, 1.22), P(-.17, -.08, .98), .06 * s, .065 * s, 'spine', mi)
    sk.capsule(P(.16, .05, 1.45), P(-.12, .1, 1.0), .055 * s, .06 * s, 'chest', mi)
    sk.capsule(P(.2, 0, 1.42), P(.23, -.01, 1.1), .06 * s, .055 * s, 'upper_arm.L', mi)

def long_robe(sk, P, s, mi, length=.92, flare=.3):
    coat(sk, P, s, mi, length, flare)

def socrates(rt):
    def ex(sk, P, s):
        himation(sk, P, s, 0)
        for sx in (-1, 1): sk.sphere(P(.085 * sx, .03, 1.69), .045 * s, 'head', 1, (.7, 1.2, 1.0))   # side fringe on a bald head
        sk.sphere(P(0, -.06, 1.575), .085 * s, 'head', 1, (1.05, .85, 1.15))                          # big beard
        sk.sphere(P(0, -.115, 1.645), .022 * s, 'head', 2, (1.2, 1, .9))                              # snub nose
    person(rt, [SKIN(0xd9a37e), M('ChitonCream', 0xe9dfc8, .85), M('ChitonCream', 0xe9dfc8, .85), M('Sandals', 0x6b4a2e, .7), M('HairGray', 0x9a948c, .9), EYES(), M('ChitonCream', 0xe9dfc8, .85)],
           {'tunic': True, 'bare_legs': True, 'short_sleeve': True, 'hair': None}, .95, ex,
           [M('HimationBrown', 0x8a6a4a, .9), M('HairGray', 0x9a948c, .9), SKIN(0xd9a37e)])

def plato(rt):
    def ex(sk, P, s):
        himation(sk, P, s, 0)
        sk.sphere(P(0, -.06, 1.585), .08 * s, 'head', 1, (1.0, .85, 1.1))
    person(rt, [SKIN(0xd6a07a), M('ChitonWhite', 0xf2efe6, .85), M('ChitonWhite', 0xf2efe6, .85), M('Sandals', 0x6b4a2e, .7), M('HairBrownGray', 0x6a5a4a, .9), EYES(), M('ChitonWhite', 0xf2efe6, .85)],
           {'tunic': True, 'bare_legs': True, 'short_sleeve': True}, 1.03, ex, [M('HimationBlue', 0x3a5a8a, .9), M('HairBrownGray', 0x6a5a4a, .9)])

def aristotle(rt):
    def ex(sk, P, s):
        himation(sk, P, s, 0)
        sk.sphere(P(0, -.065, 1.59), .065 * s, 'head', 1, (1.0, .8, .9))
        sk.capsule(P(.22, -.06, .86), P(.27, -.06, .86), .03 * s, .03 * s, 'hand.L', 2)                # scroll in left hand
    person(rt, [SKIN(0xdcaa84), M('ChitonSand', 0xd8c8a0, .85), M('ChitonSand', 0xd8c8a0, .85), M('Sandals', 0x6b4a2e, .7), M('HairDark', 0x3a2a1c, .9), EYES(), M('ChitonSand', 0xd8c8a0, .85)],
           {'tunic': True, 'bare_legs': True, 'short_sleeve': True}, 1.0, ex, [M('HimationRed', 0x8a3a2a, .9), M('HairDark', 0x3a2a1c, .9), M('Papyrus', 0xe8d8a8, .8)])

def diogenes(rt):
    def ex(sk, P, s):
        sk.lathe([(.17, 0), (.2, -.1), (.25, -.36), (.23, -.4)], P(0, 0, .99), 'hips', 0, n=12, scale=(1.1 * s, .85 * s))   # ragged short tunic (faceted)
        sk.sphere(P(0, -.06, 1.575), .085 * s, 'head', 1, (1.1, .85, 1.2))
        sk.capsule(P(-.243, -.03, .8), P(-.243, -.03, .66), .006 * s, .006 * s, 'hand.R', 2, seg=6, ring=4)   # lantern bail
        sk.box(P(-.243, -.03, .6), (.07 * s, .07 * s, .1 * s), 'hand.R', 3)                                      # lantern glass
        sk.box(P(-.243, -.03, .66), (.08 * s, .08 * s, .015 * s), 'hand.R', 2)
        sk.box(P(-.243, -.03, .545), (.08 * s, .08 * s, .015 * s), 'hand.R', 2)
    person(rt, [SKIN(0xc28b66), M('RagTunic', 0x8a7a5a, .95), M('RagTunic', 0x8a7a5a, .95), M('BareFeet', 0xc28b66, .6), M('HairWild', 0x5a5048, .95), EYES()],
           {'bare_legs': True, 'short_sleeve': True}, .97, ex,
           [M('RagTunic', 0x8a7a5a, .95), M('HairWild', 0x5a5048, .95), M('LanternIron', 0x2b2d30, .5), mat('LanternFlame', 0xffd49a, 0, .4, emit=0xffb050, emit_s=6)])

def confucius(rt):
    def ex(sk, P, s):
        long_robe(sk, P, s, 0, .95, .32)
        for sx in (-1, 1): sk.capsule(P(.2 * sx, 0, 1.12), P(.27 * sx, -.02, .86), .07 * s, .09 * s, f'forearm.{"L" if sx > 0 else "R"}', 0)   # wide sleeves
        sk.capsule(P(-.16, -.02, 1.02), P(.16, -.02, 1.02), .03 * s, .03 * s, 'hips', 1)                  # sash
        sk.capsule(P(0, -.07, 1.58), P(0, -.085, 1.36), .05 * s, .02 * s, 'head', 2)                       # long thin beard
        sk.box(P(0, .02, 1.83), (.1 * s, .1 * s, .06 * s), 'head', 3)                                       # scholar's cap
    person(rt, [SKIN(0xe0b48c), M('RobeIvory', 0xe8e0c8, .85), M('RobeIvory', 0xe8e0c8, .85), M('ClothShoes', 0x1b1d21, .7), M('HairGrayBlack', 0x3a3a3a, .8), EYES()],
           {'hair': 'bun'}, 1.0, ex, [M('RobeIvory', 0xe8e0c8, .85), M('SashBlue', 0x2a3a6a, .8), M('HairGrayBlack', 0x3a3a3a, .8), M('CapBlack', 0x111113, .6)])

def seonbi(rt):
    """Joseon scholar: white dopo, gat (wide-brim horsehair hat), sash with tassel"""
    def ex(sk, P, s):
        long_robe(sk, P, s, 0, .98, .3)
        for sx in (-1, 1): sk.capsule(P(.2 * sx, 0, 1.12), P(.26 * sx, -.02, .86), .065 * s, .085 * s, f'forearm.{"L" if sx > 0 else "R"}', 0)
        sk.capsule(P(-.16, -.02, 1.22), P(.16, -.02, 1.22), .015 * s, .015 * s, 'chest', 1)
        sk.capsule(P(.04, -.13, 1.22), P(.05, -.13, .9), .008 * s, .01 * s, 'chest', 1)
        sk.lathe([(.0, .0), (.25, 0), (.25, .006), (.07, .01), (.065, .14), (.0, .145)], P(0, .0, 1.77), 'head', 2, n=40)  # gat
        sk.capsule(P(-.08, -.03, 1.77), P(0, -.1, 1.5), .004 * s, .004 * s, 'head', 3, seg=6, ring=4)       # gat strap
        sk.capsule(P(.08, -.03, 1.77), P(0, -.1, 1.5), .004 * s, .004 * s, 'head', 3, seg=6, ring=4)
    person(rt, [SKIN(0xe2b48e), M('DopoWhite', 0xf4f2ea, .85), M('DopoWhite', 0xf4f2ea, .85), M('Danghye', 0x1b1d21, .6), M('Topknot', 0x15100c, .7), EYES()],
           {'hair': 'bun', 'beard': True}, 1.0, ex, [M('DopoWhite', 0xf4f2ea, .85), M('SashRed', 0x9a2a2a, .7), mat('GatBlack', 0x0b0b0d, 0, .4, alpha=.85), M('BeadStrap', 0x2b2520, .4)])

def descartes(rt):
    def ex(sk, P, s):
        sk.lathe([(.08, 0), (.17, -.02), (.2, -.06), (.0, -.06)], P(0, 0, 1.5), 'chest', 1, n=28, scale=(1.1 * s, .9 * s))   # flat white collar
        sk.capsule(P(-.03, -.11, 1.625), P(.03, -.11, 1.625), .01 * s, .01 * s, 'head', 2, seg=8, ring=6)        # moustache
        sk.sphere(P(0, -.1, 1.595), .015 * s, 'head', 2)                                                       # goatee
        long_robe(sk, P, s, 0, .55, .3)
    person(rt, [SKIN(0xe6bc9c), M('DoubletBlack', 0x1b1d21, .6), M('BreechesBlack', 0x222428, .7), M('BootsBrown', 0x4a3020, .4), M('HairDarkLong', 0x2a1d14, .8), EYES()],
           {'hair': 'long'}, 1.0, ex, [M('DoubletBlack', 0x1b1d21, .6), M('CollarWhite', 0xf6f4ee, .7), M('HairDarkLong', 0x2a1d14, .8)])

def kant(rt):
    def ex(sk, P, s):
        coat(sk, P, s, 0, .5, .28)
        sk.sphere(P(0, -.11, 1.47), .04 * s, 'chest', 1, (1.2, .6, .9))                                       # jabot
        for sx in (-1, 1): sk.capsule(P(.1 * sx, .0, 1.68), P(.11 * sx, .02, 1.62), .03 * s, .03 * s, 'head', 2)   # wig side curls
        sk.sphere(P(0, .11, 1.62), .03 * s, 'head', 3)
        for sx, sd in ((1, 'L'), (-1, 'R')): sk.capsule(P(.09 * sx, 0, .5), P(.09 * sx, .01, .12), .048 * s, .04 * s, f'shin.{sd}', 1)
    person(rt, [SKIN(0xe8c0a2), M('FrockBrown', 0x5a4030, .7), M('BreechesTan', 0x9a8060, .7), M('BuckleShoes', 0x141416, .3), M('WigWhite', 0xe8e6e0, .8), EYES()],
           {}, .9, ex, [M('FrockBrown', 0x5a4030, .7), M('StockingWhite', 0xf2f0ea, .8), M('WigWhite', 0xe8e6e0, .8), M('Ribbon', 0x1c1c1e, .5)])

def nietzsche(rt):
    def ex(sk, P, s):
        coat(sk, P, s, 0, .45, .26)
        sk.sphere(P(0, -.105, 1.615), .04 * s, 'head', 1, (1.7, .8, .75))                                     # huge moustache
        sk.box(P(0, -.12, 1.42), (.12 * s, .01 * s, .05 * s), 'chest', 2)                                    # high collar
        sk.sphere(P(0, .0, 1.765), .09 * s, 'head', 1, (1.1, 1.0, .5))                                       # swept-back hair
    person(rt, [SKIN(0xe4b896), M('SuitBlack', 0x222428, .7), M('SuitBlack', 0x222428, .7), M('Shoes', 0x141416, .4), M('HairBrown', 0x4a3424, .8), EYES()],
           {}, 1.0, ex, [M('SuitBlack', 0x222428, .7), M('HairBrown', 0x4a3424, .8), M('CollarWhite', 0xf6f4ee, .7)])

def beauvoir(rt):
    def ex(sk, P, s):
        sk.lathe([(.16, 0), (.19, -.15), (.22, -.48)], P(0, 0, .98), 'hips', 0, n=24, scale=(1.1 * s, .85 * s))   # mid-length skirt
        sk.lathe([(.0, .12), (.1, .1), (.125, .02), (.12, -.03)], P(0, .0, 1.72), 'head', 1, n=24)               # turban headwrap
        sk.sphere(P(0, -.12, 1.44), .025 * s, 'chest', 2)                                                         # brooch
    person(rt, [SKIN(0xecc4a4), M('CardiganPlum', 0x5a2a4a, .8), M('SkirtGray', 0x4a4e56, .8), M('Pumps', 0x1b1d21, .3), M('Hair', 0x2c1c14, .6), EYES()],
           {'hair': 'bun', 'bare_legs': True}, .95, ex, [M('SkirtGray', 0x4a4e56, .8), M('TurbanTeal', 0x15aba4, .8), M('Gold', 0xc9a24a, .3, .9)])

ASSETS = {'ka_person_socrates': socrates, 'ka_person_plato': plato, 'ka_person_aristotle': aristotle, 'ka_person_diogenes': diogenes,
          'ka_person_confucius': confucius, 'ka_person_seonbi': seonbi, 'ka_person_descartes': descartes, 'ka_person_kant': kant,
          'ka_person_nietzsche': nietzsche, 'ka_person_beauvoir': beauvoir}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
