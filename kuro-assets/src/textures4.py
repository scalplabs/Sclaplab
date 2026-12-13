"""Batch 11 textures: paving slabs, cobblestone, dirt, building facades (day / night / glass), water normals.
run: python3 textures4.py
"""
from textures import fbm, save, normal_from_height, colorize
from textures2 import hexc
import numpy as np

N = 1024
rng = np.random.default_rng(41)

def paving(name='paving', col='#a9a6a0', n_=4, seed=41):
    """n_ x n_ square slabs per tile (tile = 2m -> 50cm slabs)"""
    y, x = np.mgrid[0:N, 0:N] / N
    fx = x * n_ % 1; fy = y * n_ % 1
    ix = np.floor(x * n_).astype(int); iy = np.floor(y * n_).astype(int)
    joint = (fx < .012) | (fy < .012) | (fx > .988) | (fy > .988)
    n = fbm(N, 7, seed, 16); g = np.random.default_rng(seed).random((N, N))
    tint = np.random.default_rng(seed).uniform(-.08, .08, (n_, n_))[iy, ix]
    out = hexc(col)[None, None] * (.86 + tint[..., None] + .2 * n[..., None] + .06 * g[..., None])
    stain = fbm(N, 5, seed + 1, 4)
    out *= (1 - .12 * np.clip((stain - .55) * 4, 0, 1))[..., None]
    out = np.where(joint[..., None], out * .5, out)
    bev = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy)).clip(0, .03) / .03
    save(name + '_col.jpg', out); save(name + '_nrm.jpg', normal_from_height(bev * .6 + n * .25 + g * .05, 2.0))

def cobble(name='cobble', seed=42):
    """voronoi cobbles, ~12cm stones on a 1m tile"""
    pts = np.random.default_rng(seed).random((70, 2))
    pts = np.concatenate([pts + [dx, dy] for dx in (-1, 0, 1) for dy in (-1, 0, 1)])
    M = 512
    y, x = np.mgrid[0:M, 0:M] / M
    d1 = np.full((M, M), 9.0); d2 = np.full((M, M), 9.0); idx = np.zeros((M, M), int)
    for i, (px, py) in enumerate(pts):
        d = np.hypot(x - px, y - py)
        m2 = d < d2; d2 = np.where(m2, d, d2)
        m1 = d < d1
        d2 = np.where(m1, d1, d2); d1 = np.where(m1, d, d1); idx = np.where(m1, i % 70, idx)
    edge = d2 - d1
    stone = np.clip(edge * 22, 0, 1) ** .6
    tint = np.random.default_rng(seed).uniform(-.15, .12, 70)[idx]
    from PIL import Image
    def up(a): return np.array(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((N, N), Image.BICUBIC)) / 255
    stone = up(stone); tint = up(tint + .5) - .5
    n = fbm(N, 7, seed, 16)
    base = colorize(n, [(0, '#6d6862'), (.5, '#8a847b'), (1, '#a39b8e')])
    out = base * (1 + tint[..., None]) * (.35 + .65 * stone[..., None])
    save(name + '_col.jpg', out); save(name + '_nrm.jpg', normal_from_height(stone * .8 + n * .2, 3.0))

def dirt(name='dirt', seed=43):
    n = fbm(N, 7, seed, 8); g = np.random.default_rng(seed).random((N, N)); p = fbm(N, 6, seed + 1, 32)
    out = colorize(n * .6 + p * .3 + g * .1, [(0, '#5b4530'), (.5, '#7a5f42'), (1, '#9a7d5a')])
    pebbles = (p > .72)
    out = np.where(pebbles[..., None], out * 1.25, out)
    save(name + '_col.jpg', out); save(name + '_nrm.jpg', normal_from_height(n * .4 + p * .5 + g * .1, 2.5))

def facade(name, wall, win_day, floors=8, bays=8, night=False, glass=False, seed=44):
    """one tile = floors x bays windows (3m per floor/bay -> 24m tile). night: walls dark, random windows lit."""
    y, x = np.mgrid[0:N, 0:N] / N
    fx = x * bays % 1; fy = y * floors % 1
    ix = np.floor(x * bays).astype(int); iy = np.floor(y * floors).astype(int)
    n = fbm(N, 6, seed, 8)
    r = np.random.default_rng(seed)
    if glass:
        win = (fx > .03) & (fx < .97) & (fy > .06) & (fy < .97)
        spandrel = (fy < .06)
    else:
        win = (fx > .2) & (fx < .8) & (fy > .25) & (fy < .85)
        spandrel = np.zeros_like(win)
    out = hexc(wall)[None, None] * (.9 + .15 * n[..., None])
    if night:
        lit = r.random((floors, bays)) < .45
        warm = r.random((floors, bays)) < .7
        lev = r.uniform(.55, 1.0, (floors, bays))
        wc = np.where(warm[iy, ix][..., None], hexc('#ffd59a')[None, None], hexc('#cfe6ff')[None, None]) * lev[iy, ix][..., None]
        dark = hexc('#0d1420')[None, None] * np.ones_like(out)
        glow = np.where(lit[iy, ix][..., None], wc * (.85 + .15 * np.sin(fx * 6.28)[..., None]), dark)
        out = np.where(win[..., None], glow, out)
    else:
        sky = np.clip(1 - fy * .8, 0, 1)[..., None]
        gl = hexc(win_day)[None, None] * (.75 + .35 * sky + .1 * n[..., None])
        refl = (np.random.default_rng(seed).random((floors, bays)) < .2)[iy, ix][..., None]
        gl = np.where(refl, gl * 1.25, gl)
        out = np.where(win[..., None], gl, out)
        if not glass:
            sill = (fx > .18) & (fx < .82) & (fy > .2) & (fy < .25)
            out = np.where(sill[..., None], out * 1.15, out)
    if glass: out = np.where(spandrel[..., None], hexc(wall)[None, None] * .7 * np.ones_like(out), out)
    save(name + '_col.jpg', out)
    h = np.where(win, 0.0, 1.0); save(name + '_nrm.jpg', normal_from_height(h, 1.0))

def water(name='water', seed=45):
    y, x = np.mgrid[0:N, 0:N] / N
    n = fbm(N, 6, seed, 8)
    h = sum(np.sin((x * np.cos(a) + y * np.sin(a)) * 2 * np.pi * k + n * 4) / k for a, k in ((.3, 6), (1.9, 9), (3.7, 14), (5.0, 22)))
    save(name + '_nrm.jpg', normal_from_height(h * .5 + n, .8))

if __name__ == '__main__':
    paving(); cobble(); dirt(); water()
    facade('facade_day', '#c9c3b8', '#4a5f72', seed=44)
    facade('facade_day2', '#8d7a68', '#3c4b58', seed=46)
    facade('glass_day', '#5d6b78', '#6f93b3', floors=12, bays=6, glass=True, seed=47)
    facade('facade_night', '#151a24', '#000000', night=True, seed=48)
    facade('glass_night', '#10151e', '#000000', floors=12, bays=6, night=True, glass=True, seed=49)
    print('ok')
