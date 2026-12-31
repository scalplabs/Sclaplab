"""phone and paper cup: meshes, the pages on the glass, and fixing them into the hand of a finished person (a child node of the hand bone)"""
import sys, io, json, pickle, numpy as np; sys.path[:0]=['/home/user/work/act','/home/user/sclaplab/kuro-assets/src/person2','/home/user/sclaplab/kuro-assets/src']
from glbrig import Glb; from PIL import Image, ImageDraw, ImageFont, ImageFilter
PV = '/mnt/project-files/kuro-assets/previews/yeouido/'; PIC = [PV + x for x in ('yd_hangang_bridge.jpg', 'batch3/after_securities_street.jpg', 'batch1/tp_tower_sky_beacon.jpg', 'yd_park.jpg')]; FT = '/home/user/work/font/package/dist/public/static/alternative/Pretendard-Bold.ttf'
SW, SH = 536, 1112; NM = ['한강 산책로', '여의도 골목', '하늘에서 본 여의도', '여의도 공원']; WHO_ = ['민지', '도윤', '하늘', '서연']
def crop(f, w, h): im = Image.open(f).convert('RGB'); k = max(w / im.width, h / im.height); im = im.resize((int(im.width * k + 1), int(im.height * k + 1)), Image.LANCZOS); return im.crop(((im.width - w) // 2, (im.height - h) // 2, (im.width - w) // 2 + w, (im.height - h) // 2 + h))
_c = {}
def pic(i, w, h):
    if (i, w, h) not in _c: _c[i, w, h] = crop(PIC[i % len(PIC)], w, h)
    return _c[i, w, h]
def ft(s): return ImageFont.truetype(FT, s)
def heart(d, x, y, s, c): d.ellipse((x - s, y - s, x, y), fill=c); d.ellipse((x, y - s, x + s, y), fill=c); d.polygon([(x - s * .95, y - s * .28), (x + s * .95, y - s * .28), (x, y + s * .95)], fill=c)
def bar(im, dark):
    d = ImageDraw.Draw(im); c = (240, 240, 240) if dark else (30, 30, 34); d.text((34, 14), '11:07', font=ft(24), fill=c); d.rounded_rectangle((SW - 74, 18, SW - 36, 36), 5, outline=c, width=2); d.rectangle((SW - 71, 21, SW - 48, 33), fill=c); d.ellipse((SW // 2 - 11, 14, SW // 2 + 11, 36), fill=(0, 0, 0)); return im
CARD = 640
def feed(off, like):
    """off: pixels scrolled; like: 0..1 size of the heart that pops up"""
    im = Image.new('RGB', (SW, SH), (250, 250, 251)); d = ImageDraw.Draw(im); y0 = 118 - off; k = int(max(off, 0) // CARD)
    for i in range(max(k - 1, 0), k + 4):
        y = int(y0 + i * CARD); 
        if y > SH or y < -CARD: continue
        d.ellipse((24, y + 14, 72, y + 62), fill=[(255, 176, 120), (120, 190, 255), (150, 215, 160), (220, 160, 240)][i % 4]); d.text((86, y + 22), WHO_[i % 4], font=ft(27), fill=(25, 25, 30)); im.paste(pic(i, SW, 440), (0, y + 78)); heart(d, 46, y + 550, 17, (240, 60, 90) if like > 0 and i == k_like else (190, 190, 196)); d.text((78, y + 532), NM[i % 4], font=ft(27), fill=(40, 40, 46))
        if i == k_like and 0 < like < 1: s = 80 * np.sin(np.pi * min(like * 1.15, 1)) ** .6; heart(d, SW // 2, y + 290, s, (255, 255, 255))
    d.rectangle((0, 0, SW, 112), fill=(255, 255, 255)); d.text((28, 58), '오늘', font=ft(38), fill=(20, 20, 24)); d.line((0, 112, SW, 112), fill=(228, 228, 232), width=2); return bar(im, False)
k_like = 2
def viewer(i, zoom, sl):
    """one picture on black; zoom about the point between the fingers; sl: 0..1 slides on to the next picture"""
    im = Image.new('RGB', (SW, SH), (8, 8, 10)); cx, cy = SW * .47, SH * .36
    for j, y in ((i, 0), (i + 1, 1)):
        o = int((y - sl) * SH); 
        if abs(o) >= SH: continue
        h = 700; z = zoom if y == 0 else 1.; q = pic(j, SW, h); 
        if z > 1.001: a, b = SW / z, h / z; px, py = cx, cy - 170; q = q.resize((SW, h), Image.BICUBIC, box=(px - px / z, py - py / z, px - px / z + a, py - py / z + b))
        im.paste(q, (0, 170 + o)); ImageDraw.Draw(im).text((30, 900 + o), NM[j % 4], font=ft(32), fill=(235, 235, 238))
    return bar(im, True)
def page(P, i, fps=30):
    """what the glass shows at frame i of the phone clip"""
    t = i / fps; off = P['off'][i] * SH * 146 / 142; t_open = 5.55
    if t < t_open: return feed(min(off, (k_like + .2) * CARD), np.clip((t - 5.0) / .5, 0, 1))
    x = np.clip((t - 10.95) / .5, 0, 1); return viewer(k_like, P['zoom'][i], 1 - (1 - x) ** 3)
def rrect(w, h, r, n=8): a = np.concatenate([np.linspace(k * np.pi / 2, (k + 1) * np.pi / 2, n) for k in range(4)]); c = np.repeat([[1, 1], [-1, 1], [-1, -1], [1, -1]], n, 0) * [w - r, h - r]; return c + r * np.stack([np.cos(a), np.sin(a)], 1)
def phone_parts():
    w, h, t = .0355, .0730, .0040; rings = [(.0012, -t), (.0003, -t + .0009), (0, -t + .0020), (0, t - .0020), (.0003, t - .0009), (.0012, t)]; P = []; F = []
    for i, z in rings: q = rrect(w - i, h - i, .0105 - i); P.append(np.c_[q, np.full(len(q), z)])
    n = len(q); P = np.concatenate(P); F = [[k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n, (k + 1) * n + j] for k in range(5) for j in range(n)]; caps = [[0, j + 1, j] for j in range(1, n - 1)] + [[5 * n, 5 * n + j, 5 * n + j + 1] for j in range(1, n - 1)]
    T = np.array([[a, b, c] for a, b, c, d in F] + [[a, c, d] for a, b, c, d in F] + caps); o = [('phone_case', P, T, None, (.06, .075, .11), .30, .7)]
    q = rrect(w - .0017, h - .0017, .0088); S = np.c_[q, np.full(len(q), t + .00012)]; uv = np.c_[(q[:, 0] + w - .0017) / (2 * (w - .0017)), 1 - (q[:, 1] + h - .0017) / (2 * (h - .0017))]; o.append(('phone_screen', S, np.array([[0, j, j + 1] for j in range(1, len(q) - 1)]), uv, None, .08, 0.))
    q = rrect(.0115, .0125, .004) + [w - .016, h - .017]; m = len(q); A = np.r_[np.c_[q, np.full(m, -t)], np.c_[q * 1, np.full(m, -t - .0011)]]; o.append(('phone_camera', A, np.array([[j, m + (j + 1) % m, (j + 1) % m] for j in range(m)] + [[j, m + j, m + (j + 1) % m] for j in range(m)] + [[m, m + j + 1, m + j] for j in range(1, m - 1)]), None, (.03, .04, .06), .15, .3)); return o
def cup_parts():
    from more import cupmesh, CUP
    P, F, c = cupmesh(); T = lambda f: np.concatenate([f[:, [0, 2, 1]], f[:, [0, 3, 2]]]); o = [('paper_cup', P, T(F[c == 0]), None, (.86, .84, .80), .75, 0.), ('coffee', P, T(F[c == 1][40:]), None, (.05, .022, .010), .06, 0.), ('cup_inside', P, T(F[c == 1][:40]), None, (.86, .84, .80), .75, 0.)]
    n = 40; t = np.linspace(0, 2 * np.pi, n, endpoint=False); r = lambda y: CUP['r0'] + (CUP['r1'] - CUP['r0']) * (y + CUP['h']) / (2 * CUP['h']) + .0006; B = np.concatenate([np.stack([r(y) * np.cos(t), np.full(n, y), r(y) * np.sin(t)], 1) for y in (-.020, .014)]); o.append(('cup_sleeve', B, np.array([[j, n + j, n + (j + 1) % n] for j in range(n)] + [[j, n + (j + 1) % n, (j + 1) % n] for j in range(n)]), None, (.40, .25, .14), .9, 0.)); return o
def attach(glb, out, name, parts, X, c, W, Ph, bone='hand.R', screen=None, only=None):
    """W, Ph: bind frame and place of the hand bone. The prop is shown only in clips named in `only`"""
    from scipy.spatial.transform import Rotation as R
    g = Glb(glb); G = g.g; pr = []
    for nm, P, T, uv, col, ro, me in parts:
        us = np.unique(T); rm = np.full(len(P), -1); rm[us] = np.arange(len(us)); P, T = P[us], rm[T]; uv = uv[us] if uv is not None else None; fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); N = np.zeros_like(P); [np.add.at(N, T[:, k], fn) for k in range(3)]; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
        pa = g._add(P, 'VEC3'); G['accessors'][pa].update(min=[float(x) for x in P.min(0)], max=[float(x) for x in P.max(0)]); at = {'POSITION': pa, 'NORMAL': g._add(N, 'VEC3')}; m = {'name': nm, 'pbrMetallicRoughness': {'baseColorFactor': [*(col or (0, 0, 0)), 1.], 'roughnessFactor': ro, 'metallicFactor': me}}
        if uv is not None:
            at['TEXCOORD_0'] = g._add(uv, 'VEC2'); f = io.BytesIO(); screen.save(f, 'PNG')
            while len(g.bin) % 4: g.bin.append(0)
            G['bufferViews'].append({'buffer': 0, 'byteOffset': len(g.bin), 'byteLength': len(f.getvalue())}); g.bin += f.getvalue(); G['images'].append({'name': 'screen', 'bufferView': len(G['bufferViews']) - 1, 'mimeType': 'image/png'}); G['textures'].append({'source': len(G['images']) - 1, 'sampler': 0}); m['emissiveTexture'] = {'index': len(G['textures']) - 1}; m['emissiveFactor'] = [1., 1., 1.]
        G['materials'].append(m); ix = np.asarray(T, 'u4').ravel()
        while len(g.bin) % 4: g.bin.append(0)
        G['bufferViews'].append({'buffer': 0, 'byteOffset': len(g.bin), 'byteLength': ix.nbytes}); g.bin += ix.tobytes(); G['accessors'].append({'bufferView': len(G['bufferViews']) - 1, 'componentType': 5125, 'count': len(ix), 'type': 'SCALAR'}); pr.append({'attributes': at, 'indices': len(G['accessors']) - 1, 'material': len(G['materials']) - 1})
    G['meshes'].append({'name': name, 'primitives': pr}); G['nodes'].append({'name': name, 'mesh': len(G['meshes']) - 1, 'rotation': [float(x) for x in R.from_matrix(W.T @ X).as_quat()], 'translation': [float(x) for x in W.T @ (np.asarray(c) - Ph)]}); k = len(G['nodes']) - 1; G['nodes'][g.idx[bone]].setdefault('children', []).append(k)
    for a in G['animations']:
        if a['name'] == '_range' or only is None: continue
        s = 1. if a['name'] in only else 1e-4; a['samplers'].append({'input': g._add(np.array([[0.], [.1]]), 'SCALAR'), 'output': g._add(np.full((2, 3), s), 'VEC3'), 'interpolation': 'LINEAR'}); a['channels'].append({'sampler': len(a['samplers']) - 1, 'target': {'node': k, 'path': 'scale'}})
    g.save(out)
if __name__ == '__main__':
    who = sys.argv[1]
    from build import *; V, fl, rig, G_, W_, b = body(CAST[who]); Wh, Ph = rig.W['hand.R'].as_matrix(), rig.P['hand.R']; src = f'/home/user/work/p9/{who}.glb'; out = f'/home/user/work/p9/{who}_act.glb'
    if who == 'suit': J = json.load(open('/home/user/work/o/phone_suit.json')); attach(src, out, 'phone', phone_parts(), np.array(J['X']), J['c'], Wh, Ph, screen=page(J, 0), only=['act_phone'])
    if who == 'security_guard': g = pickle.load(open('/home/user/work/o/cup_security_guard.pkl', 'rb')); attach(src, out, 'cup', cup_parts(), g['X'], g['c'], Wh, Ph, only=['act_coffee'])
    print('ok', out)
