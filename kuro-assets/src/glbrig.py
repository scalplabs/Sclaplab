"""Minimal GLB rig access: read the skeleton and clips of a KURO person, write new clips, leave meshes and textures byte-identical."""
import json, struct, numpy as np
from scipy.spatial.transform import Rotation as R

class Glb:
    def __init__(s, path):
        d = open(path, 'rb').read(); n = struct.unpack('<I', d[12:16])[0]
        s.g = json.loads(d[20:20 + n]); m = struct.unpack('<I', d[20 + n:24 + n])[0]; s.bin = bytearray(d[28 + n:28 + n + m])
        g = s.g; s.N = g['nodes']; s.par = [-1] * len(s.N)
        for i, nd in enumerate(s.N):
            for c in nd.get('children', []): s.par[c] = i
        s.idx = {nd['name']: i for i, nd in enumerate(s.N)}
        s.order = []
        def rec(i):
            s.order.append(i)
            for c in s.N[i].get('children', []): rec(c)
        for r in g['scenes'][g.get('scene', 0)]['nodes']: rec(r)
        s.T = np.array([nd.get('translation', [0, 0, 0]) for nd in s.N], float)
        s.Q = np.array([nd.get('rotation', [0, 0, 0, 1]) for nd in s.N], float)
        s.S = np.array([nd.get('scale', [1, 1, 1]) for nd in s.N], float)
    def acc(s, i):
        a = s.g['accessors'][i]; bv = s.g['bufferViews'][a['bufferView']]
        k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]
        dt = {5126: np.float32, 5123: np.uint16, 5121: np.uint8, 5125: np.uint32}[a['componentType']]
        o = bv.get('byteOffset', 0) + a.get('byteOffset', 0); st = bv.get('byteStride')
        if st and st != k * np.dtype(dt).itemsize:
            raw = np.frombuffer(bytes(s.bin[o:o + st * a['count']]), np.uint8).reshape(a['count'], -1)[:, :k * np.dtype(dt).itemsize]
            return np.frombuffer(raw.tobytes(), dt).reshape(-1, k)
        return np.frombuffer(bytes(s.bin[o:o + a['count'] * k * np.dtype(dt).itemsize]), dt).reshape(-1, k)
    def rest_from_skin(s):
        """bind pose of the joints as world matrices (inverse of the inverse bind matrices)"""
        sk = s.g['skins'][0]; ibm = s.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
        return {s.N[j]['name']: np.linalg.inv(m) for j, m in zip(sk['joints'], ibm)}
    def clip(s, name):
        a = [a for a in s.g['animations'] if a['name'] == name][0]; out = {}
        for c in a['channels']:
            sm = a['samplers'][c['sampler']]
            out[(s.N[c['target']['node']]['name'], c['target']['path'])] = (s.acc(sm['input'])[:, 0].astype(float), s.acc(sm['output']).astype(float), sm.get('interpolation', 'LINEAR'))
        return out
    def _add(s, arr, typ):
        while len(s.bin) % 4: s.bin.append(0)
        o = len(s.bin); arr = arr.astype(np.float32); s.bin += arr.tobytes(); g = s.g
        g['bufferViews'].append({'buffer': 0, 'byteOffset': o, 'byteLength': arr.nbytes})
        a = {'bufferView': len(g['bufferViews']) - 1, 'componentType': 5126, 'count': len(arr), 'type': typ}
        if typ == 'SCALAR': a['min'] = [float(arr.min())]; a['max'] = [float(arr.max())]
        g['accessors'].append(a); return len(g['accessors']) - 1
    def add_clip(s, name, t, rots, trans, extras=None):
        """rots: {bone: (n,4) xyzw}, trans: {bone: (n,3)}"""
        ti = s._add(np.asarray(t).reshape(-1, 1), 'SCALAR'); sm = []; ch = []
        for path, D, ty in (('rotation', rots, 'VEC4'), ('translation', trans, 'VEC3')):
            for b, v in D.items():
                v = np.array(v, float)
                if path == 'rotation':
                    for i in range(1, len(v)):
                        if v[i] @ v[i - 1] < 0: v[i] = -v[i]
                if np.abs(v - v[0]).max() < 1e-6: tt = s._add(np.array([[t[0]], [t[-1]]]), 'SCALAR') if len(t) > 1 else ti; v = v[[0, -1]]
                else: tt = ti
                sm.append({'input': tt, 'output': s._add(v, ty), 'interpolation': 'LINEAR'})
                ch.append({'sampler': len(sm) - 1, 'target': {'node': s.idx[b], 'path': path}})
        s.g['animations'] = [a for a in s.g.get('animations', []) if a['name'] != name]
        a = {'name': name, 'samplers': sm, 'channels': ch}
        if extras: a['extras'] = extras
        s.g['animations'].append(a)
    def save(s, path):
        while len(s.bin) % 4: s.bin.append(0)
        s.g['buffers'][0]['byteLength'] = len(s.bin)
        j = json.dumps(s.g, separators=(',', ':'), ensure_ascii=False).encode(); j += b' ' * (-len(j) % 4)
        with open(path, 'wb') as f:
            f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(s.bin))); f.write(struct.pack('<I4s', len(j), b'JSON')); f.write(j)
            f.write(struct.pack('<I4s', len(s.bin), b'BIN\0')); f.write(s.bin)
