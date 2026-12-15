"""Textures for the restaurant set: onyx_backlit.jpg (warm backlit onyx slab with veins and banding)."""
import os, math, random
from PIL import Image, ImageFilter
TEX = os.path.join(os.path.dirname(__file__), '..', 'tex')

def onyx_backlit():
    W = H = 1024; r = random.Random(11)
    import numpy as np
    y, x = np.mgrid[0:H, 0:W].astype(np.float32) / W
    v = np.zeros((H, W), np.float32)
    for k in range(7):
        fx, fy, ph = r.uniform(1, 5), r.uniform(1, 5), r.uniform(0, 6.3)
        v += np.sin((x * fx + y * fy) * 6.3 + ph + 1.5 * np.sin(x * r.uniform(3, 9) + y * r.uniform(3, 9))) / (k + 1)
    band = (np.sin(v * 5.0) * .5 + .5) ** 2
    veins = np.exp(-np.abs(np.sin(v * 13.0 + y * 4)) * 18.0)
    base = .55 + .45 * band
    R = np.clip(255 * base * 1.0 - 90 * veins, 0, 255); G = np.clip(185 * base * .95 - 80 * veins, 0, 255); B = np.clip(90 * base * .8 - 40 * veins, 0, 255)
    im = Image.fromarray(np.stack([R, G, B], -1).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2))
    im.save(os.path.join(TEX, 'onyx_backlit.jpg'), quality=90)

if __name__ == '__main__':
    onyx_backlit(); print('ok')
