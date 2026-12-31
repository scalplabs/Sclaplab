"""MakeHuman CC0 character data (body, photo skins, sewn-pattern clothes, hair) read from the ara3d-data package.
All positions in metres, y up, person faces +z."""
import gzip, struct, json, os, numpy as np
A = os.environ.get('MH_ASSETS', '/home/user/work/npm/ara3d-data/package/assets/')
DT = {'Uint32Array': '<u4', 'Float32Array': '<f4', 'Uint8Array': 'u1', 'Uint16Array': '<u2', 'Int16Array': '<i2'}
_c = {}
def pack(f):
    if f in _c: return _c[f]
    d = gzip.decompress(open(A + f, 'rb').read()); n = struct.unpack('<I', d[4:8])[0]; h = json.loads(d[8:8 + n]); o = 8 + n; o += -o % 4; r = {}
    for a in h['arrays']: r[a['name']] = np.frombuffer(d, DT[a['type']], a['length'], o + a['offset'])
    _c[f] = (h['meta'], r); return _c[f]
def target(name):
    m, a = pack('targets.pack'); s, n, k = m['targets'][name]; sl = slice(s, s + n)
    v = lambda lo, hi: np.cumsum(a[lo][sl].astype(np.uint16) | (a[hi][sl].astype(np.uint16) << 8), dtype=np.uint16).astype(np.int16).astype(float) * k      # delta coded
    return np.cumsum(a['idx'][sl].astype(np.int64)), np.stack([v('xlo', 'xhi'), v('ylo', 'yhi'), v('zlo', 'zhi')], 1)
def morph(mix):
    m, a = pack('base.pack'); V = a['positions'].reshape(-1, 3).astype(float).copy()
    for k, w in mix.items():
        if abs(w) < 1e-6: continue
        i, d = target(k); np.add.at(V, i, d * w)
    return V                                                         # decimetres
def macro(gender='male', age='young', race=(('asian', 1.0),), muscle=.55, weight=.5, height=.5, prop=.8):
    """same weighting as MakeHuman: muscle/weight run min(0) - average(.5) - max(1); age may be a dict {'young':.6,'old':.4}"""
    ages = age if isinstance(age, dict) else {age: 1.0}
    lv = lambda x, s: {'min' + s: max(0, 1 - 2 * x), 'average' + s: 1 - abs(2 * x - 1), 'max' + s: max(0, 2 * x - 1)}
    mix = {}
    for ag, wa in ages.items():
        for r, wr in race: mix[f'macrodetails/{r}-{gender}-{ag}'] = wa * wr
        for mu, wm in lv(muscle, 'muscle').items():
            for we, ww in lv(weight, 'weight').items():
                w = wa * wm * ww
                if w < 1e-6: continue
                mix[f'macrodetails/universal-{gender}-{ag}-{mu}-{we}'] = w
                if height != .5: mix[f'macrodetails/height/{gender}-{ag}-{mu}-{we}-{"max" if height > .5 else "min"}height'] = w * abs(2 * height - 1)
                if prop != .5: mix[f'macrodetails/proportions/{gender}-{ag}-{mu}-{we}-{"ideal" if prop > .5 else "uncommon"}proportions'] = w * abs(2 * prop - 1)
    names = pack('targets.pack')[0]['targets']; return {k: v for k, v in mix.items() if k in names}
def proxy(f, V):
    """clothes / hair / eyes fitted to the morphed body V -> dict verts, faces (list of quads/tris), uvs per corner"""
    m, a = pack(f); r = a['refs'].reshape(-1, 3); w = a['weights'].reshape(-1, 3); o = a['offsets'].reshape(-1, 3)
    s = np.array([abs(V[p[0], ax] - V[p[1], ax]) / p[2] for ax, p in zip((0, 1, 2), m['scale'])]) if m.get('scale') else 1.0
    P = (V[r] * w[:, :, None]).sum(1) + o * s
    return dict(name=m['id'], P=P, sizes=a['faceSizes'], fv=a['faceVerts'], fuv=a['faceUVs'], uv=a['uvs'].reshape(-1, 2), refs=r, rw=w, delete=a['deleteVerts'], mat=m.get('material'))
def base_mesh(V):
    m, a = pack('base.pack'); n = m['faceCount']
    return dict(name='body', P=V, sizes=np.full(n, 4), fv=a['faceVerts'], fuv=a['faceUVs'], uv=a['uvs'].reshape(-1, 2), regions=a['regions'])
def joints(V):
    m, _ = pack('base.pack'); return {k: V[i].mean(0) for k, i in m['joints'].items()}
def weights():
    m, a = pack('base.pack'); B = [b['name'] for b in m['bones']]; W = np.zeros((m['vertexCount'], len(B)))
    o = a['wOff']; rows = np.repeat(np.arange(len(o) - 1), np.diff(o.astype(int))); np.add.at(W, (rows, a['wBone']), a['wVal']); return B, W, m['bones']
