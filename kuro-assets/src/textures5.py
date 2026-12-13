"""Batch 18 textures: food surfaces (rice, fried crust, pork belly, seaweed, bread crust, sponge cake, noodle soup, pizza).
run: python3 textures5.py
"""
from textures import fbm, save, normal_from_height
from textures2 import hexc
import numpy as np

N = 512

def splat_grains(n, count, a, b, seed, H=None, C=None, col=None):
    """random rotated ellipses (rice grains); returns height map and per-pixel grain id mask"""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:N, 0:N]
    H = np.zeros((N, N)) if H is None else H
    for _ in range(count):
        cx, cy = rng.random(2) * N; th = rng.random() * np.pi
        R = int(a + 2)
        x0, x1 = int(cx - R), int(cx + R + 1); y0, y1 = int(cy - R), int(cy + R + 1)
        xs = (np.arange(x0, x1) % N); ys = (np.arange(y0, y1) % N)
        gx, gy = np.meshgrid(np.arange(x0, x1) - cx, np.arange(y0, y1) - cy)
        u = gx * np.cos(th) + gy * np.sin(th); v = -gx * np.sin(th) + gy * np.cos(th)
        d = 1 - (u / a) ** 2 - (v / b) ** 2
        h = np.sqrt(np.clip(d, 0, 1)) * (.8 + .2 * rng.random())
        sub = H[np.ix_(ys, xs)]
        H[np.ix_(ys, xs)] = np.maximum(sub, h)
    return H

def rice():
    H = splat_grains(N, 6000, 9, 4.2, 51)
    n = fbm(N, 5, 51, 8)
    base = hexc('#f4f1ea')
    col = base[None, None] * (.78 + .22 * H[..., None] + .04 * n[..., None])
    col = np.where((H < .05)[..., None], hexc('#e4dfd3')[None, None] * .9, col)
    save('rice_col.jpg', col); save('rice_nrm.jpg', normal_from_height(H * .8, 3.0))

def crust(name, a='#b8641f', b='#e3a04a', seed=52, dark=.35):
    n1 = fbm(N, 7, seed, 24); n2 = fbm(N, 5, seed + 1, 6)
    bumps = np.clip((n1 - .45) * 3, 0, 1)
    t = np.clip(n2 * .9 + bumps * .4, 0, 1)[..., None]
    col = hexc(a)[None, None] * (1 - t) + hexc(b)[None, None] * t
    col *= (1 - dark * np.clip((.5 - n1) * 2, 0, 1))[..., None]
    save(name + '_col.jpg', col); save(name + '_nrm.jpg', normal_from_height(n1 * 1.2 + bumps * .5, 4.0))

def pork_belly():
    """layered fat/meat bands along v (u wraps): pink meat, cream fat, golden seared skin at top"""
    y, x = np.mgrid[0:N, 0:N] / N
    n = fbm(N, 5, 53, 6)
    w = y + .04 * (n - .5)
    layers = (np.sin(w * np.pi * 7) > .25)
    meat = hexc('#c9645c'); fat = hexc('#f1ddc8')
    col = np.where(layers[..., None], fat[None, None], meat[None, None]) * (.88 + .2 * n[..., None])
    sear = np.clip((y - .82) * 8, 0, 1)[..., None]
    col = col * (1 - sear) + hexc('#a8622b')[None, None] * sear * (.8 + .3 * n[..., None])
    save('porkbelly_col.jpg', col); save('porkbelly_nrm.jpg', normal_from_height(layers * .3 + n * .4, 2.0))

def seaweed():
    n = fbm(N, 6, 54, 10); y, x = np.mgrid[0:N, 0:N] / N
    fib = fbm(N, 4, 55, 40) * .5 + .5 * np.sin((x * 60 + n * 8))
    col = hexc('#1d2a1e')[None, None] * (.7 + .5 * n[..., None]) + hexc('#2e4a2a')[None, None] * .25 * fib[..., None]
    save('seaweed_col.jpg', col); save('seaweed_nrm.jpg', normal_from_height(n * .6 + fib * .2, 2.0))

def bread():
    n1 = fbm(N, 6, 56, 6); n2 = fbm(N, 6, 57, 30)
    t = np.clip(n1 * 1.2 - .1, 0, 1)[..., None]
    col = hexc('#a5561c')[None, None] * t + hexc('#e2a55a')[None, None] * (1 - t)
    col *= (.9 + .15 * n2[..., None])
    save('bread_col.jpg', col); save('bread_nrm.jpg', normal_from_height(n2 * .5 + n1 * .3, 2.5))

def sponge():
    n = fbm(N, 6, 58, 40); pores = np.clip((.42 - n) * 6, 0, 1)
    col = hexc('#f2d79a')[None, None] * (1 - pores[..., None]) + hexc('#c99a4a')[None, None] * pores[..., None]
    save('sponge_col.jpg', col); save('sponge_nrm.jpg', normal_from_height(-pores * .8 + n * .2, 3.0))

def pizza():
    """top of a pizza: tomato sauce + melted cheese patches + pepperoni-free speckles"""
    n1 = fbm(N, 6, 59, 8); n2 = fbm(N, 5, 60, 20)
    cheese = np.clip((n1 - .38) * 5, 0, 1)[..., None]
    col = hexc('#c33a1c')[None, None] * (1 - cheese) + hexc('#f2cf6b')[None, None] * cheese
    brown = np.clip((n2 - .66) * 6, 0, 1)[..., None]
    col = col * (1 - brown * .6) + hexc('#9a5a22')[None, None] * brown * .6
    save('pizza_col.jpg', col); save('pizza_nrm.jpg', normal_from_height(cheese[..., 0] * .5 + n2 * .3, 2.5))

if __name__ == '__main__':
    rice(); crust('fried'); crust('kimchi', '#b3261a', '#e0562e', 61, .2); pork_belly(); seaweed(); bread(); sponge(); pizza()
    print('ok')
