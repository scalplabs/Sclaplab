"""Load the MakeHuman hm08 base mesh (CC0) + macro targets, convert to Blender metres (Z up, -Y front)."""
import os, numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'third_party', 'makehuman')

def load_obj():
    V = []; UV = []; groups = {}; cur = None
    for l in open(os.path.join(D, 'base.obj')):
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('vt '): UV.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('g '): cur = l.split()[1]
        elif l.startswith('f '):
            tok = [t.split('/') for t in l.split()[1:]]
            groups.setdefault(cur, []).append(([int(t[0]) - 1 for t in tok], [int(t[1]) - 1 if len(t) > 1 and t[1] else -1 for t in tok]))
    return np.array(V), np.array(UV), groups

def target(name):
    p = os.path.join(D, name if name.endswith('.target') else name + '.target'); idx = []; d = []
    for l in open(p):
        if l[0] == '#' or not l.strip(): continue
        a = l.split(); idx.append(int(a[0])); d.append([float(x) for x in a[1:4]])
    return np.array(idx, int), np.array(d)

MIX = {'macrodetails_asian-male-young': .7, 'macrodetails_caucasian-male-young': .3,
       'macrodetails_proportions_male-young-averagemuscle-averageweight-idealproportions': .6,
       'macrodetails_height_male-young-averagemuscle-averageweight-maxheight': .15,
       'macrodetails_universal-male-young-maxmuscle-averageweight': .12}

def morphed(mix=MIX, height=1.78):
    V, UV, G = load_obj()
    for n, w in mix.items():
        i, d = target(n); V[i] += w * d
    body = np.unique(np.concatenate([np.array(f) for f, _ in G['body']]))
    # MH: Y up, Z front, decimetres -> Blender: X, -Z, Y
    B = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1)
    zmin = B[body, 2].min(); zmax = B[body, 2].max()
    s = height / (zmax - zmin)
    B = (B - np.array([0, 0, zmin])) * s
    return B, UV, G, s

def centre(B, G, name):
    ids = np.unique(np.concatenate([np.array(f) for f, _ in G[name]])); return B[ids].mean(0)
