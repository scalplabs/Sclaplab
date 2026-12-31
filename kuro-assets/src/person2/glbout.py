"""Writes the finished person: KURO node tree (same names), skinned meshes, face + cloth morph targets, all clips."""
import json, struct, io, copy, numpy as np
from PIL import Image
class Out:
    def __init__(s): s.bin = bytearray(); s.g = dict(asset={'version': '2.0', 'generator': 'kuro person2'}, scene=0, buffers=[{}], bufferViews=[], accessors=[], images=[], textures=[], materials=[], meshes=[], nodes=[], skins=[], animations=[], samplers=[{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 10497, 'wrapT': 10497}]); s.im = {}
    def view(s, b, target=None):
        while len(s.bin) % 4: s.bin.append(0)
        v = {'buffer': 0, 'byteOffset': len(s.bin), 'byteLength': len(b)}; s.bin += b
        if target: v['target'] = target
        s.g['bufferViews'].append(v); return len(s.g['bufferViews']) - 1
    def acc(s, a, typ, target=None, mm=False, norm=False, stride=None):
        a = np.ascontiguousarray(a); ct = {'float32': 5126, 'uint16': 5123, 'uint8': 5121, 'uint32': 5125, 'int8': 5120, 'int16': 5122}[a.dtype.name]; b = a
        if stride: b = np.zeros((len(a), stride // a.dtype.itemsize), a.dtype); b[:, :a.shape[1]] = a
        d = {'bufferView': s.view(b.tobytes(), target), 'componentType': ct, 'count': len(a), 'type': typ}
        if stride: s.g['bufferViews'][-1]['byteStride'] = stride
        if norm: d['normalized'] = True
        if mm: q = a.reshape(len(a), -1); d['min'] = [float(x) for x in q.min(0)]; d['max'] = [float(x) for x in q.max(0)]
        s.g['accessors'].append(d); return len(s.g['accessors']) - 1
    def sparse(s, a):
        """mostly-zero vec3 array: only the changed rows are stored"""
        a = a.astype('f4'); i = np.where(np.abs(a).max(1) > 2e-6)[0]
        if len(i) > .7 * len(a) or len(i) == 0: return s.acc(a, 'VEC3', None, True)
        s.g['accessors'].append({'componentType': 5126, 'count': len(a), 'type': 'VEC3', 'min': [float(x) for x in a.min(0)], 'max': [float(x) for x in a.max(0)], 'sparse': {'count': len(i), 'indices': {'bufferView': s.view(i.astype('u4').tobytes()), 'componentType': 5125}, 'values': {'bufferView': s.view(a[i].tobytes())}}}); return len(s.g['accessors']) - 1
    def tex(s, path, q=90, size=None):
        k = (path, size)
        if k in s.im: return s.im[k]
        im = Image.open(path)
        if size and max(im.size) > size: im = im.resize((size, size * im.height // im.width), Image.LANCZOS)
        f = io.BytesIO(); al = im.mode in ('RGBA', 'LA', 'P') and im.convert('RGBA').getextrema()[3][0] < 255
        if al: im.convert('RGBA').save(f, 'PNG', optimize=True)
        else: im.convert('RGB').save(f, 'JPEG', quality=q)
        s.g['images'].append({'bufferView': s.view(f.getvalue()), 'mimeType': 'image/png' if al else 'image/jpeg'}); s.g['textures'].append({'source': len(s.g['images']) - 1, 'sampler': 0}); s.im[k] = len(s.g['textures']) - 1; return s.im[k]
    def mat(s, name, tex=None, color=(1, 1, 1), rough=.6, alpha=None, normal=None, nscale=None, nstr=1., two=False, spec=None, size=None, sheen=None, mr=None):
        m = {'name': name, 'pbrMetallicRoughness': {'baseColorFactor': [*map(float, color), 1.], 'metallicFactor': 0., 'roughnessFactor': rough}}
        if tex: m['pbrMetallicRoughness']['baseColorTexture'] = {'index': s.tex(tex, size=size)}
        if mr: m['pbrMetallicRoughness']['metallicRoughnessTexture'] = {'index': s.tex(mr, 92)}
        if sheen: m.setdefault('extensions', {})['KHR_materials_sheen'] = {'sheenColorFactor': [float(x) for x in sheen[0]], 'sheenRoughnessFactor': sheen[1]}; s.use('KHR_materials_sheen')
        if normal:
            m['normalTexture'] = {'index': s.tex(normal, 95), 'scale': nstr}
            if nscale: m['normalTexture']['extensions'] = {'KHR_texture_transform': {'scale': [nscale, nscale]}}; s.use('KHR_texture_transform')
        if alpha == 'mask': m['alphaMode'] = 'MASK'; m['alphaCutoff'] = .4
        elif alpha: m['alphaMode'] = 'BLEND'
        if two: m['doubleSided'] = True
        if spec is not None: m.setdefault('extensions', {})['KHR_materials_specular'] = {'specularFactor': spec}; s.use('KHR_materials_specular')
        s.g['materials'].append(m); return len(s.g['materials']) - 1
    def use(s, e): 
        if e not in s.g.setdefault('extensionsUsed', []): s.g['extensionsUsed'].append(e)
    def need(s, e):
        s.use(e)
        if e not in s.g.setdefault('extensionsRequired', []): s.g['extensionsRequired'].append(e)
    def mesh(s, name, P, F, UV, W, joints, mat, N, morphs=None, mnames=None, weights=None, vuv=False):
        """F (m,4) quads (-1 for tris), UV per corner (m,4,2) or per vertex (vuv); joints: column -> skin joint index. morphs: list of (dP, dN)"""
        if vuv: vi = np.arange(len(P)); uvv = UV; Q = F
        else:
            q = F >= 0; key = np.zeros(q.sum(), dtype=[('v', 'i8'), ('a', 'i8'), ('b', 'i8')]); key['v'] = F[q]; u = np.round(UV[q] * 16384).astype('i8'); key['a'], key['b'] = u[:, 0], u[:, 1]; uq, ix, inv = np.unique(key, return_index=True, return_inverse=True); Q = np.full_like(F, -1); Q[q] = inv; vi = uq['v']; uvv = UV[q][ix]
        T = np.concatenate([Q[:, :3], Q[Q[:, 3] >= 0][:, [0, 2, 3]]]); uvv = uvv * [1, -1] + [0, 1]; Wv = W[vi]; o = np.argsort(-Wv, 1)[:, :4]; w = np.take_along_axis(Wv, o, 1); w = w / w.sum(1, keepdims=True); jj = joints[o]; jj[w == 0] = 0
        at = {'POSITION': s.acc(P[vi].astype('f4'), 'VEC3', 34962, True), 'NORMAL': s.acc(N[vi].astype('f4'), 'VEC3', 34962), 'TEXCOORD_0': s.acc(uvv.astype('f4'), 'VEC2', 34962), 'JOINTS_0': s.acc(jj.astype('u1'), 'VEC4', 34962), 'WEIGHTS_0': s.acc(w.astype('f4'), 'VEC4', 34962)}
        pr = {'attributes': at, 'indices': s.acc(T.ravel().astype('u4'), 'SCALAR', 34963), 'material': mat}; m = {'name': name, 'primitives': [pr]}
        if morphs:
            pr['targets'] = [{'POSITION': s.sparse(dp[vi]), 'NORMAL': s.sparse(dn[vi])} for dp, dn in morphs]; m['extras'] = {'targetNames': mnames}; m['weights'] = [float(x) for x in (weights if weights is not None else np.zeros(len(morphs)))]
        s.g['meshes'].append(m); return len(s.g['meshes']) - 1
    def clip(s, name, chans, extras=None):
        """chans: list of (node index, path, t, values)"""
        A = {'name': name, 'samplers': [], 'channels': []}; cache = {}
        for nd, path, t, v in chans:
            v = np.array(v, 'f4')
            if path == 'rotation':
                for i in range(1, len(v)):
                    if v[i] @ v[i - 1] < 0: v[i] = -v[i]
            if len(t) > 1 and np.abs(v - v[0]).max() < 1e-6: t = t[[0, -1]]; v = v[[0, -1]]
            k = t.astype('f4').tobytes()
            if k not in cache: cache[k] = s.acc(t.astype('f4').reshape(-1, 1), 'SCALAR', None, True)
            A['samplers'].append({'input': cache[k], 'output': s.acc(v.reshape(-1, 1) if path == 'weights' else v, {'rotation': 'VEC4', 'weights': 'SCALAR'}.get(path, 'VEC3')), 'interpolation': 'LINEAR'}); A['channels'].append({'sampler': len(A['samplers']) - 1, 'target': {'node': nd, 'path': path}})
        if extras: A['extras'] = extras
        s.g['animations'].append(A)
    def save(s, path):
        while len(s.bin) % 4: s.bin.append(0)
        s.g['buffers'] = [{'byteLength': len(s.bin)}]; g = {k: v for k, v in s.g.items() if v != []}; j = json.dumps(g, separators=(',', ':'), ensure_ascii=False).encode(); j += b' ' * (-len(j) % 4)
        with open(path, 'wb') as f: f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(s.bin))); f.write(struct.pack('<I4s', len(j), b'JSON')); f.write(j); f.write(struct.pack('<I4s', len(s.bin), b'BIN\0')); f.write(s.bin)
