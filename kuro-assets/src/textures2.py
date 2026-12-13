"""More procedural textures (numpy only): brick, roof tiles, stucco, stone, asphalt, grass, floor tiles, carpet.
run: python3 textures2.py
"""
from textures import fbm, save, normal_from_height, colorize, OUT
import numpy as np

N = 1024

def hexc(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])

def brick(name, base='#9c4a32', mortar='#c9c2b5', rows=16, cols=8, seed=11):
    """rows x cols bricks per tile (running bond); 1 tile ~ 1.0m x 1.0m (brick ~.25 x .065 incl. mortar)"""
    y, x = np.mgrid[0:N, 0:N] / N
    r = np.floor(y * rows).astype(int)
    xs = x * cols + (r % 2) * .5
    c = np.floor(xs).astype(int) % cols
    fx = xs - np.floor(xs); fy = y * rows - np.floor(y * rows)
    m = .045
    mort = (fx < m * 2.0) | (fy < m * 4)
    rng = np.random.default_rng(seed)
    tint = rng.uniform(-.12, .12, (rows, cols + 1))[r, c]
    n = fbm(N, 6, seed, 8)
    col = hexc(base)[None, None] * (1 + tint[..., None] + (n[..., None] - .5) * .35)
    mc = hexc(mortar)[None, None] * (.9 + .2 * n[..., None])
    out = np.where(mort[..., None], mc, col)
    h = np.where(mort, 0, .6 + .4 * n)
    save(name + '_col.jpg', out); save(name + '_nrm.jpg', normal_from_height(h, 2.0))

def roof_tiles(name, base='#3b3f46', rows=14, seed=12, scallop=False):
    y, x = np.mgrid[0:N, 0:N] / N
    cols = 10
    r = np.floor(y * rows).astype(int); fy = y * rows - r
    xs = x * cols + (r % 2) * .5; fx = xs - np.floor(xs)
    if scallop:
        h = np.clip(1 - ((fx - .5) * 2) ** 2 * .5 - fy * .6, 0, 1)
    else:
        h = (1 - fy) * .8 + .2 * np.sin(fx * np.pi)
    edge = (fx < .03) | (fx > .97)
    h = np.where(edge, h * .3, h)
    n = fbm(N, 5, seed, 8)
    rng = np.random.default_rng(seed)
    tint = rng.uniform(-.1, .1, (rows, cols + 1))[r, np.floor(xs).astype(int) % cols]
    col = hexc(base)[None, None] * (.65 + .45 * h[..., None] + tint[..., None] + (n[..., None] - .5) * .2)
    save(name + '_col.jpg', col); save(name + '_nrm.jpg', normal_from_height(h * .8 + n * .2, 3))

def giwa(name='giwa', seed=13):
    """Korean hanok roof: vertical rows of curved tiles (columns of ridges)"""
    y, x = np.mgrid[0:N, 0:N] / N
    cols = 12
    fx = x * cols - np.floor(x * cols)
    h = np.abs(np.sin(fx * np.pi)) ** .6
    seg = (y * 18) % 1
    h = h * (.85 + .15 * seg)
    n = fbm(N, 5, seed, 8)
    col = hexc('#45484d')[None, None] * (.55 + .55 * h[..., None] + (n[..., None] - .5) * .2)
    save(name + '_col.jpg', col); save(name + '_nrm.jpg', normal_from_height(h, 3.5))

def stucco(name, col='#e8e2d6', seed=14, amt=.12):
    n = fbm(N, 7, seed, 16); n2 = fbm(N, 4, seed + 1, 4)
    out = hexc(col)[None, None] * (1 - amt + amt * 2 * (n[..., None] * .5 + n2[..., None] * .5))
    save(name + '_col.jpg', out); save(name + '_nrm.jpg', normal_from_height(n, 1.2))

def stone_blocks(name, col='#b9a98a', rows=8, cols=4, seed=15):
    y, x = np.mgrid[0:N, 0:N] / N
    r = np.floor(y * rows).astype(int)
    rng = np.random.default_rng(seed)
    off = rng.uniform(0, 1, rows)[r]
    xs = x * cols + off; fx = xs - np.floor(xs); fy = y * rows - r
    c = np.floor(xs).astype(int) % cols
    joint = (fx < .02) | (fx > .98) | (fy < .03) | (fy > .97)
    n = fbm(N, 7, seed, 8)
    tint = rng.uniform(-.1, .1, (rows, cols + 1))[r, c]
    bev = np.minimum(np.minimum(fx, 1 - fx) * 8, np.minimum(fy, 1 - fy) * 4).clip(0, 1)
    out = hexc(col)[None, None] * (.8 + tint[..., None] + .35 * n[..., None]) * (.75 + .25 * bev[..., None])
    out = np.where(joint[..., None], out * .55, out)
    save(name + '_col.jpg', out); save(name + '_nrm.jpg', normal_from_height(bev * .7 + n * .3, 2.5))

def asphalt(name='asphalt', seed=16):
    n = fbm(N, 7, seed, 32); g = np.random.default_rng(seed).random((N, N))
    v = .16 + .08 * n + .06 * (g > .93)
    save(name + '_col.jpg', np.stack([v, v, v * 1.02], -1)); save(name + '_nrm.jpg', normal_from_height(n * .5 + g * .1, 1.5))

def grass(name='grass', seed=17):
    n = fbm(N, 7, seed, 16); g = np.random.default_rng(seed).random((N, N))
    out = colorize(n * .7 + g * .3, [(0, '#3e5f25'), (.5, '#5f8a35'), (1, '#8fae4a')])
    save(name + '_col.jpg', out); save(name + '_nrm.jpg', normal_from_height(g * .6 + n * .4, 2))

def floor_tiles(name, a='#e9e7e3', b='#d8d5cf', n_=8, seed=18, checker=False):
    y, x = np.mgrid[0:N, 0:N] / N
    fx = x * n_ % 1; fy = y * n_ % 1
    joint = (fx < .012) | (fy < .012)
    n = fbm(N, 5, seed, 8)
    cb = ((np.floor(x * n_) + np.floor(y * n_)) % 2 == 1) if checker else np.zeros((N, N), bool)
    out = np.where(cb[..., None], hexc(b)[None, None], hexc(a)[None, None]) * (.94 + .1 * n[..., None])
    out = np.where(joint[..., None], hexc('#9a978f')[None, None], out)
    save(name + '_col.jpg', out); save(name + '_nrm.jpg', normal_from_height(np.where(joint, 0, 1.0), 1.0))

def carpet(name, col='#5a6270', seed=19):
    g = np.random.default_rng(seed).random((N, N)); n = fbm(N, 5, seed, 16)
    out = hexc(col)[None, None] * (.8 + .25 * g[..., None] * .6 + .2 * n[..., None])
    save(name + '_col.jpg', out); save(name + '_nrm.jpg', normal_from_height(g * .5 + n * .5, 1.2))

def sand(name='sand', seed=20):
    n = fbm(N, 7, seed, 8); g = np.random.default_rng(seed).random((N, N))
    y, x = np.mgrid[0:N, 0:N] / N
    rip = np.sin((y + .05 * n) * 70) * .5 + .5
    out = colorize(n * .6 + g * .2 + rip * .2, [(0, '#b8946a'), (.6, '#d4b483'), (1, '#e6cfa0')])
    save(name + '_col.jpg', out); save(name + '_nrm.jpg', normal_from_height(rip * .5 + n * .3 + g * .2, 1.5))

if __name__ == '__main__':
    brick('brick_red'); brick('brick_white', '#d9d4ca', '#9d978c', seed=21)
    roof_tiles('roof_slate'); roof_tiles('roof_terracotta', '#b0563a', seed=22, scallop=True)
    giwa()
    stucco('stucco_white'); stucco('stucco_sand', '#d8c39a', seed=23, amt=.18)
    stone_blocks('stone_sand'); stone_blocks('stone_gray', '#9a9a96', seed=24)
    asphalt(); grass(); sand()
    floor_tiles('tile_white'); floor_tiles('tile_checker', '#eeeeea', '#2a2b2e', seed=25, checker=True)
    carpet('carpet_gray'); carpet('carpet_blue', '#2e4a7a', seed=26)
    print('ok')
