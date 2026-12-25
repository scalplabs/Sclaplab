"""HQ rigged cats 2: the ka_hq_cat_ginger sculpt, rig and 6 clips (idle, walk, sit, tail, stretch, groom) with other coats painted
as vertex colours: black (amber eyes), white (blue eyes), tuxedo (black with white bib, paws and muzzle, green eyes),
calico (white with orange and black patches).  Forward is -y.  run: python3 a_hq_pets3.py [name ...]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import numpy as np
from a_hq_pets import hq_cat
from human_parts2 import set_vcol

def ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
def C(h, g=2.2): return np.array([((h >> 16) & 255) / 255, ((h >> 8) & 255) / 255, (h & 255) / 255]) ** g

def noise3(V, f, seed):
    rr = np.random.RandomState(seed); out = np.zeros(len(V))
    for k in range(6):
        d = rr.normal(size=3); d /= np.linalg.norm(d); ph = rr.uniform(0, 6.3); fr = f * rr.uniform(.7, 1.4)
        out += np.sin(V @ d * fr + ph)
    return out / 6 ** .5

def white_parts(V):
    x, y, z = V[:, 0], V[:, 1], V[:, 2]
    bib = ss(-.07, -.12, y) * ss(.33, .29, z) * ss(.17, .2, z)
    belly = ss(.2, .17, z) * ss(.12, .06, np.abs(y))
    muzzle = ss(-.25, -.27, y) * ss(.355, .345, z) + ss(-.255, -.275, y) * ss(.022, .012, np.abs(x)) * ss(.39, .36, z)
    paws = ss(.06, .035, z)
    return np.clip(bib + belly + muzzle + paws, 0, 1)

def paint(kind):
    def fn(ob):
        V = np.array([v.co[:] for v in ob.data.vertices])
        n = len(V)
        if kind == 'black':
            cols = np.tile(C(0x16151a), (n, 1)) * (1 + .15 * noise3(V, 60, 1)[:, None])
        elif kind == 'white':
            cols = np.tile(C(0xf2f0ea), (n, 1)) * (1 - .04 * ss(.3, .34, V[:, 2]))[:, None]
        elif kind == 'tuxedo':
            w = white_parts(V)
            cols = C(0x141318)[None] * (1 - w[:, None]) + C(0xf0eee8)[None] * w[:, None]
        else:  # calico
            w = np.clip(white_parts(V) * 1.4 + ss(.26, .2, V[:, 2]) * .8, 0, 1)
            nz1 = noise3(V, 38, 7); nz2 = noise3(V + 3, 44, 11)
            orange = ss(.05, .3, nz1) * (1 - w); black = ss(.15, .4, nz2) * (1 - w) * (1 - orange)
            tail = ss(.17, .2, V[:, 1]) * ss(.22, .25, V[:, 2])
            black = np.clip(black + tail * .7 * (1 - orange), 0, 1)
            base = C(0xf2efe8)
            cols = base[None] * (1 - orange - black)[:, None] + C(0xd0782c)[None] * orange[:, None] + C(0x1c1a1c)[None] * black[:, None]
        set_vcol(ob, np.clip(cols, 0, 1))
    return fn

COATS = {'ka_hq_cat_black': dict(name='black', eye=0xd8a020, nose=0x1a1416, rough=.7),
         'ka_hq_cat_white': dict(name='white', eye=0x4a90d8, nose=0xe0a0a0),
         'ka_hq_cat_tuxedo': dict(name='tuxedo', eye=0x8ab030, nose=0x2a2022, rough=.75),
         'ka_hq_cat_calico': dict(name='calico', eye=0xc8a028, nose=0xd89090)}

def make(n):
    cfg = dict(COATS[n]); cfg['paint'] = paint(cfg['name'])
    def fn(rt): hq_cat(rt, cfg)
    fn.keep_origin = False
    return fn

ASSETS = {n: make(n) for n in COATS}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
