"""Realism helpers for the HQ people (first used by a_human_hq23, the bike mechanic).

- refit_shirt / refit_pants: turn body-hugging shells into hanging garments.  Below the chest (shirt) and the seat
  (trousers) every angle around the torso / leg keeps the largest girth above it, so the cloth falls from the chest,
  shoulder blades and buttocks instead of following the waist and calves.  Then the collar is pulled onto the neck,
  the shoulder caps are brought close, and seams (shoulder, side, armhole, outer leg), drape folds and armpit folds
  are displaced into the surface.
- face_tone: skin colour features (lips with a vermilion border and cupid's bow, nose and cheek warmth, ears,
  under-eye shadow, shaved beard shadow) placed from the real landmarks of the morphed head (teeth, eyes, nose tip),
  so they cannot drift off the mouth on a different face shape.
- skin_maps: bake that colour and a roughness map (oily T-zone, lips, drier cheeks) into the body UVs, add mottling,
  and wire them into HQ_Skin.
- brow_strands: eyebrows from ~230 single tapered hairs per side rooted on the brow ridge.
- bib_apron: canvas bib apron with neck strap, brass grommets, waist ties and bow, a three-way front pocket and a pen
  pocket, top-stitching, rolled hems, folds and grease stains; skinned from the shirt and trousers.
Coordinates are the HQ build frame (1.78 m, -y front) before the root is scaled."""
import math, random, os
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from kit import TEX, mat, from_bm, shade, solidify, tube, torus, link
import human_parts2 as P2

def sm(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
def verts(ob):
    a = np.zeros(len(ob.data.vertices) * 3); ob.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)
def set_verts(ob, P):
    ob.data.vertices.foreach_set('co', np.asarray(P, float).ravel()); ob.data.update()
def vnormals(ob):
    ob.data.update(); a = np.zeros(len(ob.data.vertices) * 3); ob.data.vertices.foreach_get('normal', a); return a.reshape(-1, 3)
def edges(ob):
    E = np.zeros(len(ob.data.edges) * 2, np.int32); ob.data.edges.foreach_get('vertices', E); return E.reshape(-1, 2)
def laplace(P, E, w, it, k=.5):
    cnt = np.zeros(len(P)); np.add.at(cnt, E[:, 0], 1); np.add.at(cnt, E[:, 1], 1)
    for _ in range(it):
        acc = np.zeros_like(P); np.add.at(acc, E[:, 0], P[E[:, 1]]); np.add.at(acc, E[:, 1], P[E[:, 0]])
        P = P + (acc / np.maximum(cnt, 1)[:, None] - P) * (k * w)[:, None]
    return P
def group_w(ob, prefixes):
    nv = len(ob.data.vertices); w = np.zeros(nv)
    idx = {vg.index for vg in ob.vertex_groups if vg.name.startswith(prefixes)}
    if not idx: return w
    for v in ob.data.vertices:
        for g in v.groups:
            if g.group in idx: w[v.index] += g.weight
    return np.clip(w, 0, 1)
def boundary_verts(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data); b = [v.index for v in bm.verts if any(e.is_boundary for e in v.link_edges)]; bm.free()
    return np.array(b, int)
def bvh_of(ob):
    return BVHTree.FromObject(ob, bpy.context.evaluated_depsgraph_get())
def find_arm():
    for o in bpy.data.objects:
        if o.type == 'ARMATURE' and 'upper_arm.L' in o.data.bones and 'grip.L' not in o.data.bones: return o
    for o in bpy.data.objects:
        if o.type == 'ARMATURE' and 'upper_arm.L' in o.data.bones: return o

def ridge(s, w=.0022, a=.0011):
    """seam profile across signed distance s: raised stitch line with a groove each side"""
    return a * np.exp(-(s / w) ** 2) - .45 * a * np.exp(-((np.abs(s) - 2.2 * w) / w) ** 2)

def _hang(Q, sel, centre_fn, z_top, z_bot, slope, ease, nth=96, dz=.006, smooth_th=2):
    """push points out so that, per angle, radius never drops faster than `slope` per metre going down from z_top"""
    x, y, z = Q[:, 0], Q[:, 1], Q[:, 2]
    cx, cy = centre_fn(z)
    th = np.arctan2(x - cx, -(y - cy)); r = np.hypot(x - cx, y - cy)
    zb = np.arange(z_top, z_bot - dz, -dz); nz = len(zb)
    ti = ((th + np.pi) / (2 * np.pi) * nth).astype(int) % nth
    zi = np.clip(((z_top - z) / dz).astype(int), 0, nz - 1)
    Rm = np.full((nz, nth), np.nan)
    s = sel & (z <= z_top + .03) & (z >= z_bot - .02)
    np.fmax.at(Rm, (zi[s], ti[s]), r[s])
    # top rows above z_top count too (the girth the cloth falls from)
    top = sel & (z > z_top) & (z < z_top + .03)
    for j in np.unique(ti[top]):
        v = r[top][ti[top] == j].max(); Rm[0, j] = np.fmax(Rm[0, j], v)
    R = np.zeros_like(Rm)
    for j in range(nth):
        cur = np.nan
        for k in range(nz):
            v = Rm[k, j]
            cur = v if np.isnan(cur) else (np.fmax(v, cur - slope * dz) if not np.isnan(v) else cur - slope * dz)
            R[k, j] = cur
    R = np.nan_to_num(R, nan=0.0)
    for _ in range(smooth_th):
        R = .5 * R + .25 * (np.roll(R, 1, 1) + np.roll(R, -1, 1))
    R[1:-1] = .5 * R[1:-1] + .25 * (R[:-2] + R[2:])
    Rt = R[zi, ti] + ease(z)
    out = Q.copy(); k = s & (z <= z_top) & (Rt > r)
    f = (Rt[k] / np.maximum(r[k], 1e-6))
    out[k, 0] = cx[k] + (x[k] - cx[k]) * f; out[k, 1] = cy[k] + (y[k] - cy[k]) * f
    return out, th, r

def refit_shirt(ob, full_body):
    arm = find_arm(); bones = arm.data.bones
    P = verts(ob); E = edges(ob)
    armw = group_w(ob, ('upper_arm', 'forearm', 'hand', 'f_'))
    torso = armw < .4
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    # torso centre line from the shirt's own front/back at the midline
    zs = np.arange(.8, 1.5, .01); cyv = []
    for zz in zs:
        m = (np.abs(x) < .03) & (np.abs(z - zz) < .006) & torso
        cyv.append((y[m].min() + y[m].max()) / 2 if m.sum() > 3 else np.nan)
    cyv = np.array(cyv); ok = ~np.isnan(cyv); cyv = np.interp(zs, zs[ok], cyv[ok])
    centre = lambda zz: (np.zeros_like(zz), np.interp(zz, zs, cyv))
    ua = {s: (np.array(bones[f'upper_arm.{s}'].head_local), np.array(bones[f'upper_arm.{s}'].tail_local)) for s in 'LR'}
    z_pit = min(ua['L'][0][2], ua['R'][0][2]) - .085
    # 1) cloth hangs from the chest / shoulder blades (loose tee)
    ease = lambda zz: .004 + .006 * sm(z_pit, z_pit - .3, zz)
    Q, th, r = _hang(P, torso, centre, z_pit + .02, z.min(), .07, ease)
    wt = 1 - sm(.15, .4, armw)
    P = P + (Q - P) * wt[:, None]
    # 2) flatten printed nipples / pecs into a smooth bridge
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    wch = sm(z_pit - .12, z_pit - .05, z) * sm(z_pit + .1, z_pit + .03, z) * (y < centre(z)[1] - .03) * sm(.19, .12, np.abs(x)) * wt
    P2_ = laplace(P, E, wch, 40, .6)
    dy = P2_[:, 1] - P[:, 1]; P2_[:, 1] = P[:, 1] + np.clip(dy, -.002, .006)
    P = P2_
    # 3) collar hugs the neck, shoulder caps close to the body
    bv = bvh_of(full_body)
    bnd = boundary_verts(ob); bz = P[bnd]
    neck = bnd[(bz[:, 2] > z_pit + .05) & (np.abs(bz[:, 0]) < .14)]
    if len(neck):
        kd = KDTree(len(neck))
        for i, v in enumerate(P[neck]): kd.insert(Vector(v), i)
        kd.balance()
        dcol = np.array([kd.find(Vector(v))[2] for v in P])
    else: dcol = np.full(len(P), 1.0)
    near = np.zeros((len(P), 3)); nn = np.zeros((len(P), 3)); dist = np.full(len(P), 9.0)
    for i, v in enumerate(P):
        h = bv.find_nearest(Vector(v), .06)
        if h[0] is not None: near[i] = h[0]; nn[i] = h[1]; dist[i] = h[3]
    sign = np.einsum('ij,ij->i', P - near, nn)
    wcol = sm(.03, .006, dcol) * (dist < .05)
    tgt = near + nn * .0032
    P = P + (tgt - P) * wcol[:, None]
    for s in 'LR':
        h = ua[s][0]; dsh = np.linalg.norm((P - h) * np.array([1, 1.2, 1]), axis=1)
        wsh = sm(.085, .03, dsh) * (P[:, 2] > h[2] - .04) * (dist < .05) * (1 - wcol)
        off = np.clip(sign * .55, .0045, .02)
        P = P + (near + nn * off[:, None] - P) * wsh[:, None]
    # sleeves: halve the ease beyond 5 mm (keeps the folds, loses the inflated look)
    wsl = sm(.35, .7, armw) * (dist < .06) * (1 - wcol)
    off2 = .005 + np.clip(sign - .005, 0, None) * .45
    P = P + (near + nn * off2[:, None] - P) * wsl[:, None]
    set_verts(ob, P); N = vnormals(ob)
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    cx, cy = centre(z); th = np.arctan2(x - cx, -(y - cy)); r = np.hypot(x - cx, y - cy)
    d = np.zeros(len(P))
    hangw = sm(z_pit - .06, z_pit - .2, z) * wt
    # 4) drape folds falling from the chest and the shoulder blades, deeper toward the hem
    amp = .0042 * hangw * sm(z_pit - .05, z.min() + .02, z) ** .8
    d += amp * (np.sin(th * 6 + 1.1 * np.sin(z * 9)) * .6 + np.sin(th * 11 + 2.3 + z * 4) * .3 + np.sin(th * 3.5 - 1) * .3)
    # soft horizontal sag lines just above the hem
    d += .0018 * sm(z.min() + .09, z.min() + .02, z) * np.sin(z * 260 + th * 2) * wt
    # 5) armpit folds: diagonal from the front of the armpit toward the chest
    for s, sg in (('L', 1), ('R', -1)):
        h = ua[s][0]; q = P - h
        u = q[:, 0] * sg * .7 - q[:, 2] * .7
        wp = np.exp(-((np.linalg.norm(q, axis=1) - .07) / .05) ** 2) * (q[:, 1] < .02) * (q[:, 2] < .02)
        d += .0035 * wp * np.sin(u * 140)
    # 6) seams: side seams, shoulder seams, armholes
    side = sm(.08, .12, np.abs(x)) * torso * (z < z_pit + .01)
    s_side = r * (np.abs(th) - np.pi / 2)
    d += ridge(s_side) * side
    sh_top = (z > z_pit + .06) & (np.abs(x) > .055) & torso
    s_sh = y - (cy + .006)
    d += ridge(s_sh) * sh_top * sm(.05, .07, np.abs(x))
    for s in 'LR':
        h, t = ua[s]; ax = (t - h) / np.linalg.norm(t - h); c = h + ax * .045
        sa = (P - c) @ ax; rad = np.linalg.norm((P - c) - sa[:, None] * ax, axis=1)
        d += ridge(sa) * (rad < .085) * (np.abs(sa) < .02)
    set_verts(ob, P + N * d[:, None])
    return ob

def refit_pants(ob, full_body):
    P = verts(ob); E = edges(ob); x, y, z = P[:, 0], P[:, 1], P[:, 2]
    mid = np.abs(x) < .008
    zcr = z[mid].min() if mid.sum() else .8
    out = P.copy()
    for sg in (1, -1):
        leg = (x * sg > 0) & (z < zcr + .06)
        zs = np.arange(z.min(), zcr + .07, .01); cxv, cyv = [], []
        for zz in zs:
            m = leg & (np.abs(z - zz) < .006)
            cxv.append(x[m].mean() if m.sum() > 3 else np.nan); cyv.append(y[m].mean() if m.sum() > 3 else np.nan)
        cxv, cyv = np.array(cxv), np.array(cyv); ok = ~np.isnan(cxv)
        cxv = np.interp(zs, zs[ok], cxv[ok]); cyv = np.interp(zs, zs[ok], cyv[ok])
        centre = lambda zz: (np.interp(zz, zs, cxv), np.interp(zz, zs, cyv))
        prof = lambda zz: np.interp(zz, [z.min(), .3, .5, zcr - .05, zcr], [.06, .062, .068, .086, .09])
        ease = lambda zz: .003 + .003 * sm(zcr, zcr - .2, zz)
        Q, th, r = _hang(P, leg, centre, zcr + .02, z.min(), .06, ease)
        cx, cy = centre(z)
        # straight-leg minimum girth
        pr = prof(z); rq = np.hypot(Q[:, 0] - cx, Q[:, 1] - cy)
        k = leg & (z < zcr) & (rq < pr)
        f = pr[k] / np.maximum(rq[k], 1e-6)
        Q[k, 0] = cx[k] + (Q[k, 0] - cx[k]) * f; Q[k, 1] = cy[k] + (Q[k, 1] - cy[k]) * f
        # never past the crotch line between the legs
        Q[leg, 0] = sg * np.maximum(Q[leg, 0] * sg, .007)
        bl = sm(zcr + .06, zcr - .02, z)[leg]
        out[leg] = P[leg] + (Q[leg] - P[leg]) * bl[:, None]
    out = laplace(out, E, (z < zcr + .03).astype(float), 3, .4)
    set_verts(ob, out); N = vnormals(ob)
    P = out; x, y, z = P[:, 0], P[:, 1], P[:, 2]
    d = np.zeros(len(P))
    for sg in (1, -1):
        leg = x * sg > 0
        cx = np.where(leg, np.interp(z, [z.min(), zcr], [sg * .1, sg * .085]), 0)
        th = np.arctan2((x - cx) * sg, -(y - .0))
        # vertical drape and the outer side seam
        d += leg * (.0026 * np.sin(th * 4 + z * 6) + .0016 * np.sin(th * 9 - z * 13)) * sm(zcr, zcr - .15, z)
        s_out = .07 * (th - np.pi / 2)
        d += ridge(s_out, .0024, .0012) * leg * (z < zcr + .12)
        # break above the shoe
        d += leg * .0035 * np.sin(z * 120 + th * 3) * sm(z.min() + .09, z.min() + .02, z)
    # front fly seam and back seam
    d += ridge(x, .002, .0010) * (z > zcr) * (np.abs(x) < .01)
    set_verts(ob, P + N * d[:, None])
    return ob

# ---------------------------------------------------------------- face
def landmarks(body):
    ut = bpy.data.objects.get('upper-teeth'); eL = bpy.data.objects.get('eye_L'); eR = bpy.data.objects.get('eye_R')
    U = verts(ut); EL = verts(eL).mean(0); ER = verts(eR).mean(0)
    fr = np.abs(U[:, 0]) < .01
    z_inc = U[fr, 2].min(); y_t = U[fr, 1].min()
    B = verts(body)
    col = (np.abs(B[:, 0]) < .0025) & (B[:, 1] < y_t + .004) & (np.abs(B[:, 2] - z_inc) < .02)
    zc = z_inc + .0015                       # stomion sits just above the upper incisal edge (closed mouth)
    if col.sum() > 4:
        zz = B[col, 2]; yy = B[col, 1]
        win = (zz > z_inc - .002) & (zz < z_inc + .006)
        if win.sum() > 2: zc = zz[win][np.argmax(yy[win])]
    de = abs(EL[0] - ER[0])
    head = (B[:, 2] > EL[2] - .075) & (B[:, 2] < EL[2] - .005) & (np.abs(B[:, 0]) < .02)
    nt = B[head][np.argmin(B[head, 1])]
    return dict(zc=zc, y_front=y_t, EL=EL, ER=ER, de=de, nose=nt)

def lip_mask(B, L):
    s = L['de'] / .064; zc = L['zc']
    wm, hu, hl = .0245 * s, .0088 * s, .0105 * s
    x, y, z = B[:, 0], B[:, 1], B[:, 2]
    ax = np.clip(np.abs(x) / wm, 0, 1.2)
    zu = zc + hu * np.clip(1 - ax ** 2.2, 0, 1) ** .55 + .0011 * s * np.exp(-((ax - .24) / .12) ** 2) - .0007 * s * np.exp(-(ax / .07) ** 2)
    zl = zc - hl * np.clip(1 - ax ** 2, 0, 1) ** .6
    m = sm(-.0009, .0009, zu - z) * sm(-.0014, .001, z - zl) * sm(1.02, .93, ax) * (y < L['y_front'] + .007) * (y > L['y_front'] - .03)
    return m

def face_tone(body, base_rgb=(200, 146, 112), skin=1.0):
    """recolour the body's 'Col' attribute (POINT domain: tone x AO) with landmark-placed features"""
    L = landmarks(body); B = verts(body); s = L['de'] / .064
    me = body.data; ca = me.color_attributes['Col']
    C = np.zeros(len(B) * 4, np.float32); ca.data.foreach_get('color', C); C = C.reshape(-1, 4)[:, :3].astype(float)
    base = P2.lin(np.array(base_rgb) / 255.) * skin
    aof = np.clip(C / np.maximum(base, 1e-4), 0, 1.2).mean(1)
    # per-vertex AO from the build is noisy (blotches on the face and hands): smooth it on the mesh and soften it
    aof = laplace(aof[:, None].repeat(3, 1), edges(body), np.ones(len(aof)), 30, .5)[:, 0]
    aof = .55 + .45 * np.clip(aof / max(np.percentile(aof, 95), 1e-3), 0, 1)
    lin = P2.lin; g = P2.g
    T = np.tile(base, (len(B), 1))
    red = lin(np.array([214, 124, 104]) / 255.) * skin
    w = np.zeros(len(B)); nt = L['nose']
    w += .42 * g(B, nt + np.array([0, .004, -.002]), np.array([.011, .012, .01]) * s)
    for sg in (1, -1):
        w += .32 * g(B, nt + np.array([sg * .016 * s, .012 * s, -.006 * s]), np.array([.008, .008, .007]) * s)
        E = L['EL'] if sg > 0 else L['ER']
        w += .3 * g(B, E + np.array([sg * .01 * s, -.006 * s, -.034 * s]), np.array([.02, .02, .018]) * s)       # cheeks
        ear = (np.abs(B[:, 0] - E[0]) > .034 * s) & (B[:, 0] * sg > 0) & (np.abs(B[:, 2] - E[2]) < .04 * s) & (B[:, 1] > E[1] + .01)
        w += .38 * ear * sm(.034 * s, .05 * s, np.abs(B[:, 0] - E[0]))
    w += .12 * g(B, np.array([0, nt[1] + .02, L['EL'][2] + .05 * s]), np.array([.05, .03, .02]) * s)               # forehead warmth
    w = np.clip(w, 0, 1)[:, None]; T = T * (1 - w * .55) + red * w * .55
    dk = np.zeros(len(B))
    for E, sg in ((L['EL'], 1), (L['ER'], -1)):
        dk += .2 * g(B, E + np.array([sg * .002, -.009 * s, -.0135 * s]), np.array([.015, .01, .0055]) * s)      # tear trough
        dk += .16 * g(B, E + np.array([0, -.012 * s, .0115 * s]), np.array([.015, .008, .004]) * s)               # lid crease
    T *= (1 - np.clip(dk, 0, .3))[:, None]
    lm = lip_mask(B, L)
    lipc = lin(np.array([166, 104, 96]) / 255.) * skin
    lipc_hi = lin(np.array([178, 114, 104]) / 255.) * skin
    up = (B[:, 2] > L['zc'])[:, None]
    T = T * (1 - lm[:, None]) + np.where(up, lipc, lipc_hi) * lm[:, None]
    # shaved beard shadow: upper lip, chin, jaw line
    zc = L['zc']; x, y, z = B[:, 0], B[:, 1], B[:, 2]
    bw = (sm(nt[2] - .006, nt[2] - .016, z) * sm(zc - .062 * s, zc - .04 * s, z) * sm(.075 * s, .045 * s, np.abs(x)) * (y < nt[1] + .07)) * (1 - lm)
    bc = lin(np.array([128, 122, 128]) / 255.) * skin
    T = T * (1 - .2 * bw[:, None]) + bc * .2 * bw[:, None]
    out = T * aof[:, None]
    ca.data.foreach_set('color', np.concatenate([out, np.ones((len(out), 1))], 1).astype(np.float32).ravel())
    rough = .5 + 0 * x
    rough -= .13 * g(B, np.array([0, nt[1] + .01, nt[2] + .004]), np.array([.012, .02, .03]) * s)                  # nose + bridge
    rough -= .1 * g(B, np.array([0, nt[1] + .025, L['EL'][2] + .045 * s]), np.array([.04, .03, .022]) * s)         # forehead
    rough -= .07 * g(B, np.array([0, nt[1] + .02, zc - .045 * s]), np.array([.018, .02, .014]) * s)                # chin
    rough = rough * (1 - lm) + .3 * lm
    return L, np.clip(rough, .25, .7)

def _bake_attr(body, attr_vals, name, size=2048, domain_point=True):
    """bake a per-vertex colour (N,3) into the body UVs; returns an (H,W,3) float array"""
    me = body.data
    tmp = 'BakeTmp'
    if tmp in me.color_attributes: me.color_attributes.remove(me.color_attributes[tmp])
    ca = me.color_attributes.new(tmp, 'FLOAT_COLOR', 'POINT')
    ca.data.foreach_set('color', np.concatenate([attr_vals, np.ones((len(attr_vals), 1))], 1).astype(np.float32).ravel())
    img = bpy.data.images.new(name, size, size, float_buffer=True)
    m = bpy.data.materials.new('BakeMat'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = tmp
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img; nt.nodes.active = tx; tx.select = True
    nt.links.new(vc.outputs['Color'], em.inputs['Color']); nt.links.new(em.outputs['Emission'], o.inputs['Surface'])
    old = list(me.materials); me.materials.clear(); me.materials.append(m)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 1
    sc.render.bake.margin = 12; sc.render.bake.use_clear = True
    for ob in bpy.context.view_layer.objects: ob.select_set(False)
    bpy.context.view_layer.objects.active = body; body.select_set(True)
    hid = [md for md in body.modifiers if md.show_render]
    bpy.ops.object.bake(type='EMIT', target='IMAGE_TEXTURES')
    me.materials.clear()
    for mm in old: me.materials.append(mm)
    me.color_attributes.remove(me.color_attributes[tmp])
    a = np.array(img.pixels[:], np.float32).reshape(size, size, 4)[:, :, :3]
    bpy.data.images.remove(img); bpy.data.materials.remove(m)
    return a

def skin_maps(body, rough_v, prefix, size=2048):
    import pbrgen
    from PIL import Image
    me = body.data; ca = me.color_attributes['Col']
    C = np.zeros(len(me.vertices) * 4, np.float32); ca.data.foreach_get('color', C); C = C.reshape(-1, 4)[:, :3]
    col = _bake_attr(body, C, 'bk_col', size)
    rg = _bake_attr(body, np.repeat(rough_v[:, None], 3, 1), 'bk_rgh', size)[:, :, 0]
    rng = np.random.default_rng(7); n = size
    zs_ = lambda a: (a - a.mean()) / (a.std() + 1e-9)
    f1 = zs_(pbrgen.fbm(n, rng, 40, 4, .55)); f2 = zs_(pbrgen.fbm(n, rng, 160, 3, .5)); f3 = zs_(pbrgen.fbm(n, rng, 12, 3, .5))
    lum = 1 + .035 * f1 + .02 * f2
    col = col * lum[:, :, None]
    col[:, :, 0] *= 1 + .03 * f3; col[:, :, 1] *= 1 - .01 * f3; col[:, :, 2] *= 1 - .03 * f3
    # a few small moles / freckles
    yy, xx = np.mgrid[0:n, 0:n]
    for _ in range(40):
        cx, cy, rr = rng.integers(0, n), rng.integers(0, n), rng.uniform(.8, 2.2) * n / 2048
        ww = np.exp(-(((xx[max(cy-8,0):cy+8, max(cx-8,0):cx+8] - cx) ** 2 + (yy[max(cy-8,0):cy+8, max(cx-8,0):cx+8] - cy) ** 2) / (rr * rr)))
        col[max(cy-8,0):cy+8, max(cx-8,0):cx+8] *= (1 - .35 * ww)[:, :, None]
    rg = np.clip(rg + .025 * f2 + .02 * f1, .22, .75)
    srgb = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.power(np.clip(a, 0, None), 1 / 2.4) - .055)
    c8 = (np.clip(srgb(np.clip(col, 0, 1)), 0, 1) * 255).astype(np.uint8)[::-1]
    r8 = (np.clip(rg, 0, 1) * 255).astype(np.uint8)[::-1]
    fc, fr = f'{prefix}_skin_col.jpg', f'{prefix}_skin_rgh.jpg'
    Image.fromarray(c8).save(os.path.join(TEX, fc), quality=92)
    Image.fromarray(np.stack([r8] * 3, 2)).save(os.path.join(TEX, fr), quality=92)
    m = bpy.data.materials.get('HQ_Skin'); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    uvn = nt.nodes.new('ShaderNodeUVMap'); uvn.uv_map = me.uv_layers[0].name
    ci = nt.nodes.new('ShaderNodeTexImage'); ci.image = bpy.data.images.load(os.path.join(TEX, fc), check_existing=True)
    ri = nt.nodes.new('ShaderNodeTexImage'); ri.image = bpy.data.images.load(os.path.join(TEX, fr), check_existing=True); ri.image.colorspace_settings.name = 'Non-Color'
    for t in (ci, ri): nt.links.new(uvn.outputs['UV'], t.inputs['Vector'])
    for l in list(b.inputs['Base Color'].links): nt.links.remove(l)
    nt.links.new(ci.outputs['Color'], b.inputs['Base Color'])
    for l in list(b.inputs['Roughness'].links): nt.links.remove(l)
    sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(ri.outputs['Color'], sp.inputs['Color']); nt.links.new(sp.outputs['Green'], b.inputs['Roughness'])
    return fc, fr

# ---------------------------------------------------------------- brows
def brow_tex():
    def fn(im):
        from PIL import ImageDraw
        W, H = im.size; px = im.load()
        for j in range(H):
            t = j / (H - 1); wd = (W * .42) * (1 - .85 * t ** 1.4)
            for i in range(W):
                a = math.exp(-((i - W / 2) / max(wd / 2, .6)) ** 2)
                if a > .5: px[i, j] = (int(40 + 30 * t), int(29 + 22 * t), int(21 + 16 * t), 255)
    return P2._png('hq23_brow_hair.png', (16, 128), fn)

def brow_strands(rt, body, arm, color=0x1b130d, n=230, seed=11):
    L = landmarks(body); s = L['de'] / .064
    bv = bvh_of(body); rnd = random.Random(seed)
    m = P2.M_card('HQ_BrowHair', brow_tex(), color, .55)
    bm = bmesh.new(); uvl = bm.loops.layers.uv.verify()
    for sg, E in ((1, L['EL']), (-1, L['ER'])):
        for k in range(n):
            t = rnd.random() ** 1.05
            x = sg * (.0125 + .05 * t) * s
            arch = math.sin(math.pi / 2 * min(t / .62, 1)) if t < .62 else math.cos(math.pi / 2 * (t - .62) / .38 * .75)
            zc = E[2] + s * (.0158 + .0058 * arch - .002 * max(t - .8, 0) / .2)
            h = s * (.0078 * (1 - t) ** .7 + .0028)
            v = rnd.uniform(-.5, .5)
            if abs(v) > .42 and rnd.random() < .6: continue
            zr = zc + v * h
            hit = bv.ray_cast(Vector((x, E[1] - .2, zr)), Vector((0, 1, 0)))
            if hit[0] is None: continue
            root = np.array(hit[0]); nrm = np.array(hit[1]); nrm /= np.linalg.norm(nrm)
            if t < .18: ang = math.radians(rnd.uniform(62, 85))
            else: ang = math.radians(rnd.uniform(8, 24) - 26 * v - 22 * max(t - .7, 0) / .3)
            d = np.array([sg * math.cos(ang), 0, math.sin(ang)]); d = d - (d @ nrm) * nrm; d /= np.linalg.norm(d)
            Lh = s * rnd.uniform(.0055, .0085) * (.8 if t < .18 else 1)
            wdt = rnd.uniform(.0007, .001)
            side = np.cross(nrm, d); side /= np.linalg.norm(side)
            r0 = root + nrm * .00015
            pts = [r0, r0 + d * Lh * .5 + nrm * .0005, r0 + d * Lh + nrm * .0004]
            row = []
            for j, p in enumerate(pts):
                ww = wdt * (1 - .3 * j / 2)
                row.append((bm.verts.new(Vector(p - side * ww / 2)), bm.verts.new(Vector(p + side * ww / 2))))
            for j in range(2):
                f = bm.faces.new((row[j][0], row[j][1], row[j + 1][1], row[j + 1][0]))
                for l, uv in zip(f.loops, ((0, j / 2), (1, j / 2), (1, (j + 1) / 2), (0, (j + 1) / 2))): l[uvl].uv = uv
    ob = from_bm('brow_hairs', bm, m, rt); shade(ob, True, 0)
    vg = ob.vertex_groups.new(name='head'); vg.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
    md = ob.modifiers.new('arm', 'ARMATURE'); md.object = arm; ob.parent = arm
    return ob

# ---------------------------------------------------------------- apron
def _ribbon(name, pts, nrms, w, t, m, rt):
    """flat strap of width w and thickness t along pts, lying on the surface with normals nrms"""
    P = [np.array(p, float) for p in pts]; N = [np.array(n, float) / np.linalg.norm(n) for n in nrms]
    bm = bmesh.new(); rows = []
    for i in range(len(P)):
        tg = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; tg /= np.linalg.norm(tg) + 1e-9
        n = N[i] - (N[i] @ tg) * tg; n /= np.linalg.norm(n) + 1e-9
        sd = np.cross(tg, n)
        c = P[i]
        rows.append([bm.verts.new(Vector(c + sd * w / 2)), bm.verts.new(Vector(c + sd * w / 2 + n * t)),
                     bm.verts.new(Vector(c - sd * w / 2 + n * t)), bm.verts.new(Vector(c - sd * w / 2))])
    for i in range(len(rows) - 1):
        for j in range(4):
            bm.faces.new((rows[i][j], rows[i][(j + 1) % 4], rows[i + 1][(j + 1) % 4], rows[i + 1][j]))
    bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])
    ob = from_bm(name, bm, m, rt); shade(ob, True, 40); return ob

def bib_apron(rt, shirt, pants, full_body, col=(.16, .1, .055), stitch_col=0xd8c8a8):
    """canvas bib apron; returns the list of new objects (not yet skinned)"""
    src = []
    for o in (shirt, pants):
        if o is None: continue
        c = o.copy(); c.data = o.data.copy(); c.modifiers.clear(); link(c, rt); src.append(c)
    dg = bpy.context.evaluated_depsgraph_get()
    bvs = [BVHTree.FromObject(o, dg) for o in src]
    def front_hit(x, z):
        best = None
        for bv in bvs:
            h = bv.ray_cast(Vector((x, -.6, z)), Vector((0, 1, 0)))
            if h[0] is not None and (best is None or h[0].y < best[0].y): best = h
        return best
    cm = P2.use_vcol(mat('HQ_Apron', 0xffffff, 0, .78, double=True))
    # half-width profile (z) and grid
    z_top, z_waist, z_hem = 1.385, 1.0, .56
    def hw(zz):
        if zz >= z_waist + .14: return .118
        if zz >= z_waist: return .118 + (.215 - .118) * sm(z_waist + .14, z_waist + .01, zz)
        return .215 + .04 * (z_waist - zz) / (z_waist - z_hem)
    nu, nv = 41, 72
    Zs = np.linspace(z_top, z_hem, nv); grid = np.zeros((nv, nu, 3))
    for i, zz in enumerate(Zs):
        h = hw(zz)
        for j in range(nu):
            u = -1 + 2 * j / (nu - 1); xx = u * h
            hit = front_hit(xx, zz)
            grid[i, j] = (xx, (hit[0].y - .0045) if hit is not None else np.nan, zz)
    # hang: below the most forward point the canvas falls straight, pulled back at the waist tie
    for j in range(nu):
        col_ = grid[:, j, 1]; prev = np.nan
        for i in range(nv):
            v = col_[i]
            if np.isnan(prev): prev = v if not np.isnan(v) else prev; continue
            zz = Zs[i]
            back_ok = .03 * (Zs[i - 1] - zz) if abs(zz - z_waist) > .05 else .5 * (Zs[i - 1] - zz)
            hang = prev + back_ok
            col_[i] = min(v, hang) if not np.isnan(v) else hang
            prev = col_[i]
        grid[:, j, 1] = col_
    # sides wrap toward the hips at the waist
    for i, zz in enumerate(Zs):
        for j in range(nu):
            u = -1 + 2 * j / (nu - 1)
            wrap = sm(.7, 1.0, abs(u)) * np.exp(-((zz - z_waist) / .08) ** 2)
            grid[i, j, 1] += .035 * wrap
    # folds: soft verticals below the waist, a little sag under the pocket
    for i, zz in enumerate(Zs):
        below = sm(z_waist, z_waist - .12, zz)
        for j in range(nu):
            u = -1 + 2 * j / (nu - 1)
            grid[i, j, 1] -= below * (.0055 * math.sin(u * 7.5 + .6) + .003 * math.sin(u * 15 + 2.1)) * (.4 + .6 * (z_waist - zz) / (z_waist - z_hem))
    bm = bmesh.new(); uvl = bm.loops.layers.uv.verify()
    V = [[bm.verts.new(Vector(grid[i, j])) for j in range(nu)] for i in range(nv)]
    for i in range(nv - 1):
        for j in range(nu - 1):
            f = bm.faces.new((V[i][j], V[i][j + 1], V[i + 1][j + 1], V[i + 1][j]))
            for l, (a, b) in zip(f.loops, ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))): l[uvl].uv = (b / (nu - 1) * .55, 1 - a / (nv - 1))
    ap = from_bm('apron', bm, cm, rt); shade(ap, True, 0)
    md = ap.modifiers.new('sub', 'SUBSURF'); md.levels = 1
    bpy.context.view_layer.objects.active = ap
    for o in bpy.context.view_layer.objects: o.select_set(False)
    ap.select_set(True); bpy.ops.object.modifier_apply(modifier=md.name)
    # rolled hems: thicken a band along the bottom and side edges
    P = verts(ap); N = vnormals(ap)
    bnd = np.zeros(len(P), bool); bnd[boundary_verts(ap)] = True
    kd = KDTree(int(bnd.sum()))
    for i, v in enumerate(P[bnd]): kd.insert(Vector(v), i)
    kd.balance(); de = np.array([kd.find(Vector(v))[2] for v in P])
    hem = sm(.016, .012, de) * sm(-.0, .003, de)
    set_verts(ap, P - N * hem[:, None] * .0022)
    solidify(ap, .0019, 1); bpy.ops.object.modifier_apply(modifier=ap.modifiers[-1].name)
    # vertex colour: canvas, darker hem roll, grease and wear
    P = verts(ap); rng = np.random.default_rng(3)
    bnd = np.zeros(len(P), bool); bnd[boundary_verts(ap)] = True
    if bnd.sum() == 0:   # solidified: use the rim faces' verts as the edge
        bm_ = bmesh.new(); bm_.from_mesh(ap.data)
        rim = [v.index for v in bm_.verts if any(abs(f.normal.y) < .5 for f in v.link_faces)]; bm_.free(); bnd[rim] = True
    kd = KDTree(int(bnd.sum()))
    for i, v in enumerate(P[bnd]): kd.insert(Vector(v), i)
    kd.balance(); de = np.array([kd.find(Vector(v))[2] for v in P])
    base = np.array(col)
    c = np.tile(base, (len(P), 1))
    import pbrgen
    noise = np.sin(P[:, 0] * 37 + P[:, 2] * 23) * .5 + np.sin(P[:, 0] * 91 - P[:, 2] * 57 + 1) * .3
    c *= (1 + .06 * noise)[:, None]
    stains = np.zeros(len(P))
    for _ in range(9):
        cc = np.array([rng.uniform(-.2, .2), 0, rng.uniform(.6, 1.0)]); rr = rng.uniform(.012, .04)
        stains += rng.uniform(.25, .55) * np.exp(-(((P[:, 0] - cc[0]) ** 2 + (P[:, 2] - cc[2]) ** 2) / rr ** 2))
    stains += .3 * sm(.03, .0, de) * np.clip(1 + .5 * noise, 0, 1)            # grubby edges
    c *= (1 - np.clip(stains, 0, .6))[:, None]
    P2.set_vcol(ap, c)
    objs = [ap]
    # pockets: one wide three-way pocket and a pen pocket on the bib
    bva = BVHTree.FromObject(ap, bpy.context.evaluated_depsgraph_get())
    def on_apron(xx, zz, off):
        h = bva.ray_cast(Vector((xx, -.6, zz)), Vector((0, 1, 0)))
        return (np.array(h[0]) + np.array(h[1]) * 0 + np.array([0, -off, 0])) if h[0] is not None else None
    def patch(name, x0, x1, z0, z1, splits):
        nu_, nv_ = 24, 12; bm = bmesh.new(); uvl = bm.loops.layers.uv.verify(); VV = []
        for i in range(nv_ + 1):
            zz = z1 - (z1 - z0) * i / nv_; row = []
            for j in range(nu_ + 1):
                xx = x0 + (x1 - x0) * j / nu_
                p = on_apron(xx, zz, .0022 + .004 * (i == 0) + .0015 * math.sin(math.pi * j / nu_) * (i < 2))
                row.append(bm.verts.new(Vector(p if p is not None else (xx, -.1, zz))))
            VV.append(row)
        for i in range(nv_):
            for j in range(nu_):
                f = bm.faces.new((VV[i][j], VV[i][j + 1], VV[i + 1][j + 1], VV[i + 1][j]))
                for l, (a, b) in zip(f.loops, ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))): l[uvl].uv = (.6 + b / nu_ * .35, 1 - a / nv_ * .3)
        ob = from_bm(name, bm, cm, rt); shade(ob, True, 0); solidify(ob, .0017, 1)
        bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier=ob.modifiers[-1].name)
        Pp = verts(ob); cc = np.tile(base * .92, (len(Pp), 1))
        cc *= (1 - .25 * sm(.012, 0, np.minimum(np.abs(Pp[:, 2] - z1), 9)))[:, None]   # worn pocket mouth
        P2.set_vcol(ob, cc); objs.append(ob)
        # top-stitching: dashes 4 mm along the sides, bottom, splits and the hem of the mouth
        lines = [((x0 + .004, z1 - .002), (x0 + .004, z0 + .004)), ((x1 - .004, z1 - .002), (x1 - .004, z0 + .004)),
                 ((x0 + .004, z0 + .004), (x1 - .004, z0 + .004)), ((x0 + .003, z1 - .01), (x1 - .003, z1 - .01))]
        for sx in splits: lines.append(((sx, z1 - .006), (sx, z0 + .004)))
        return lines
    stitch = []
    stitch += patch('apron_pocket', -.17, .17, .79, .93, [-.055, .06])
    stitch += patch('apron_penpocket', .03, .1, 1.235, 1.33, [.052])
    # stitching around the bib top and along the hems
    stitch += [((-.11, z_top - .008), (.11, z_top - .008)), ((-.2, z_hem + .01), (.2, z_hem + .01))]
    sm_ = mat('HQ_Stitch', stitch_col, 0, .6)
    dashes = []
    for (xa, za), (xb, zb) in stitch:
        Lh = math.hypot(xb - xa, zb - za); k = int(Lh / .0045)
        for q in range(k):
            t0, t1 = q / k, (q + .62) / k
            pa = on_apron(xa + (xb - xa) * t0, za + (zb - za) * t0, .0032); pb = on_apron(xa + (xb - xa) * t1, za + (zb - za) * t1, .0032)
            if pa is None or pb is None: continue
            dashes.append((pa, pb))
    bm = bmesh.new()
    for pa, pb in dashes:
        dv = pb - pa; L_ = np.linalg.norm(dv)
        if L_ < 1e-5: continue
        geo = bmesh.ops.create_cone(bm, cap_ends=True, segments=5, radius1=.0006, radius2=.0006, depth=L_)
        q = Vector((0, 0, 1)).rotation_difference(Vector(dv / L_))
        bmesh.ops.rotate(bm, verts=geo['verts'], cent=(0, 0, 0), matrix=q.to_matrix())
        bmesh.ops.translate(bm, verts=geo['verts'], vec=Vector((pa + pb) / 2))
    st = from_bm('apron_stitch', bm, sm_, rt); objs.append(st)
    # pocket contents: a marker and a small screwdriver
    pm = mat('HQ_Marker', 0x101010, 0, .35, coat=.4); pr = mat('HQ_DriverHandle', 0xc8281e, 0, .35, coat=.3); stl = mat('HQ_DriverSteel', 0xb8bcc0, 1, .3)
    p0 = on_apron(.066, 1.31, .007)
    if p0 is not None:
        mk = tube('apron_marker', [tuple(p0 + np.array([0, 0, -.05])), tuple(p0 + np.array([0, 0, .035]))], .0055, pm, rt, 14)
        cap = tube('apron_marker_clip', [tuple(p0 + np.array([0, -.006, .0])), tuple(p0 + np.array([0, -.006, .03]))], .0014, mat('HQ_MarkerClip', 0x606064, .8, .3), rt, 6)
        objs += [mk, cap]
    p1 = on_apron(-.11, .9, .008)
    if p1 is not None:
        h_ = tube('apron_driver', [tuple(p1 + np.array([0, 0, -.04])), tuple(p1 + np.array([0, 0, .055]))], .0085, pr, rt, 6)
        s_ = tube('apron_driver_tip', [tuple(p1 + np.array([0, 0, -.12])), tuple(p1 + np.array([0, 0, -.04]))], .0022, stl, rt, 8)
        objs += [h_, s_]
    # straps: neck loop from the bib corners round the back of the neck, waist ties to a bow at the back
    def on_body(p, off):
        """outermost garment surface: cast inward toward the body axis from just outside the torso (inside the
        hanging arms); round the neck, sit on the skin nearest point over the collar"""
        p = np.array(p, float)
        if p[2] > 1.42:
            h = fbv.find_nearest(Vector(p), .2)
            if h[0] is not None:
                n = np.array(h[1]); return np.array(h[0]) + n * .0095, n
        ax = np.array([0, .015, p[2]]); dv = p - ax; dv[2] = 0
        if np.linalg.norm(dv) < 1e-6: dv = np.array([0, -1, 0.])
        dv /= np.linalg.norm(dv); org = ax + dv * .3
        best = None
        for bv in bvs + [fbv]:
            h = bv.ray_cast(Vector(org), Vector(-dv), .4)
            if h[0] is not None and (best is None or h[3] < best[3]): best = h
        if best is None: return p, -dv
        n = np.array(best[1]);
        if n @ dv < 0: n = -n
        return np.array(best[0]) + n * .003, n
    fbv = bvh_of(full_body)
    strap_m = mat('HQ_ApronStrap', 0x2a1a0c, 0, .7, double=True)
    corners = {}
    for sg in (1, -1):
        p = on_apron(sg * .1, z_top - .012, .0)
        corners[sg] = p
    if corners[1] is not None and corners[-1] is not None:
        ctrl = []
        for sg in (1, -1): pass
        path = []
        for t in np.linspace(0, 1, 26):
            # corner (front) -> side of the neck -> back of the neck (and mirrored)
            a = t * 2
            if a <= 1:
                pa = corners[1] * (1 - a) + np.array([.068, .01, 1.468]) * a
            else:
                b = a - 1; pa = np.array([.068, .01, 1.468]) * (1 - b) + np.array([0, .075, 1.452]) * b
            path.append(pa)
        full = path + [np.array([-p[0], p[1], p[2]]) for p in path[::-1][1:]]
        full = [corners[1]] + full[1:-1] + [corners[-1]]
        pts, nr = [], []
        for p in full:
            q, n = on_body(p, .0042 if p[2] > z_top + .02 else .0)
            if p[2] <= z_top + .02: q = p + np.array([0, -.001, 0]); n = np.array((0, -1, 0))
            pts.append(q); nr.append(n)
        objs.append(_ribbon('apron_neckstrap', pts, nr, .02, .0022, strap_m, rt))
        gm = mat('HQ_Grommet', 0xb08a3c, 1, .32)
        for sg in (1, -1):
            g = torus(f'apron_grommet{sg}', .0058, .0016, tuple(corners[sg] + np.array([0, -.0028, 0])), gm, rt, 20, 8, rot=(math.pi / 2, 0, 0))
            objs.append(g)
    # waist ties
    for sg in (1, -1):
        p = on_apron(sg * .205, z_waist + .01, .0)
        if p is None: continue
        path = []
        for t in np.linspace(0, 1, 30):
            ang = -math.pi / 2 + t * (math.pi / 2 + .95)       # front-side -> round the hip -> near the spine
            q0 = np.array([sg * .2 * math.cos(t * 1.2), -.07 * math.cos(t * 1.9) + .1 * t, z_waist + .01 - .006 * t])
            q, n = on_body(q0, .0045); path.append((q, n))
        pts = [p] + [q for q, _ in path[2:]]; nr = [np.array((0, -1, 0))] + [n for _, n in path[2:]]
        objs.append(_ribbon(f'apron_tie{sg}', pts, nr, .02, .0022, strap_m, rt))
    # bow at the back: two loops and two tails
    bc, bn = on_body(np.array([0, .14, z_waist + .002]), .0065)
    for sg in (1, -1):
        loop = []
        for t in np.linspace(0, 1, 20):
            a = t * 2 * math.pi
            loop.append(bc + np.array([sg * (.032 * (1 - math.cos(a)) / 2 * 1.6), .006 * math.sin(a) + .004, .014 * math.sin(a)]))
        objs.append(_ribbon(f'apron_bowloop{sg}', loop, [bn] * len(loop), .018, .002, strap_m, rt))
        tail = [bc + np.array([sg * .008 * t, .004 + .01 * t, -.2 * t]) for t in np.linspace(0, 1, 14)]
        objs.append(_ribbon(f'apron_bowtail{sg}', tail, [bn] * len(tail), .02, .002, strap_m, rt))
    for o in src: bpy.data.objects.remove(o)
    return objs

def skin_from(objs, sources, soften_below=None):
    """copy deform weights from the nearest source surface (data transfer), then add an armature modifier.
    soften_below=(z, keep): below z, leg weights are scaled by keep and the rest goes to the hips (an apron skirt
    swings with the pelvis instead of splitting between the thighs)"""
    arm = find_arm()
    tmp = []
    sc = bpy.context.scene.collection
    for o in sources:
        c = o.copy(); c.data = o.data.copy(); c.modifiers.clear(); c.parent = None; c.matrix_world = o.matrix_world.copy(); sc.objects.link(c); tmp.append(c)
    for o in bpy.context.view_layer.objects: o.select_set(False)
    for c in tmp: c.select_set(True)
    bpy.context.view_layer.objects.active = tmp[0]
    if len(tmp) > 1: bpy.ops.object.join()
    srcob = tmp[0]
    bpy.context.view_layer.update()
    for ob in objs:
        if ob.type != 'MESH': continue
        for vg in list(ob.vertex_groups): ob.vertex_groups.remove(vg)
        for vg in srcob.vertex_groups: ob.vertex_groups.new(name=vg.name)
        md = ob.modifiers.new('dt', 'DATA_TRANSFER'); md.object = srcob; md.use_vert_data = True
        md.data_types_verts = {'VGROUP_WEIGHTS'}; md.vert_mapping = 'POLYINTERP_NEAREST'
        md.layers_vgroup_select_src = 'ALL'; md.layers_vgroup_select_dst = 'NAME'
        for o in bpy.context.view_layer.objects: o.select_set(False)
        bpy.context.view_layer.objects.active = ob; ob.select_set(True)
        bpy.ops.object.modifier_apply(modifier=md.name)
        # straps and the apron follow the torso and legs only, never the arms they sit next to in the rest pose
        arm_g = [vg for vg in ob.vertex_groups if vg.name.startswith(('upper_arm', 'forearm', 'hand', 'f_', 'grip'))]
        if arm_g:
            ids = {vg.index for vg in arm_g}
            for v in ob.data.vertices:
                tot = sum(g.weight for g in v.groups if g.group not in ids)
                for g in v.groups:
                    if g.group in ids: g.weight = 0.0
                    elif tot > 1e-6: g.weight = g.weight / tot
                if tot <= 1e-6:
                    ch = ob.vertex_groups.get('chest') or ob.vertex_groups.new(name='chest'); ch.add([v.index], 1.0, 'REPLACE')
        if soften_below is not None:
            zb, keep = soften_below; Pz = verts(ob)[:, 2]
            gi = {vg.name: vg.index for vg in ob.vertex_groups}
            hips = ob.vertex_groups.get('hips') or ob.vertex_groups.new(name='hips')
            for v in ob.data.vertices:
                if Pz[v.index] >= zb: continue
                f = keep + (1 - keep) * float(sm(zb - .12, zb, Pz[v.index]))
                moved = 0.0
                for g in v.groups:
                    nm = ob.vertex_groups[g.group].name
                    if nm.startswith(('thigh', 'shin')): moved += g.weight * (1 - f); g.weight *= f
                if moved > 0: hips.add([v.index], moved, 'ADD')
        am = ob.modifiers.new('arm', 'ARMATURE'); am.object = arm; ob.parent = arm
    bpy.data.objects.remove(srcob)
