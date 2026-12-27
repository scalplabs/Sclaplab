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

def refit_shirt(ob, full_body, suit=False):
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
    wt = 1 - sm(.15, .4, armw)
    if not suit:     # a tailored jacket keeps its cut; a tee or sweatshirt hangs from the chest
        Q, th, r = _hang(P, torso, centre, z_pit + .02, z.min(), .07, ease)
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
    wcol = sm(.03, .006, dcol) * (dist < .05) * (0 if suit else 1)
    tgt = near + nn * .0032
    P = P + (tgt - P) * wcol[:, None]
    for s in 'LR':
        h = ua[s][0]; dsh = np.linalg.norm((P - h) * np.array([1, 1.2, 1]), axis=1)
        wsh = sm(.085, .03, dsh) * (P[:, 2] > h[2] - .04) * (dist < .05) * (1 - wcol) * (.5 if suit else 1)
        off = np.clip(sign * .55, .0045, .02)
        P = P + (near + nn * off[:, None] - P) * wsh[:, None]
    # sleeves: halve the ease beyond 5 mm (keeps the folds, loses the inflated look)
    wsl = sm(.35, .7, armw) * (dist < .06) * (1 - wcol)
    off2 = (.009 if suit else .005) + np.clip(sign - (.009 if suit else .005), 0, None) * .45
    P = P + (near + nn * off2[:, None] - P) * wsl[:, None]
    set_verts(ob, P); N = vnormals(ob)
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    cx, cy = centre(z); th = np.arctan2(x - cx, -(y - cy)); r = np.hypot(x - cx, y - cy)
    d = np.zeros(len(P))
    hangw = sm(z_pit - .06, z_pit - .2, z) * wt
    # 4) drape folds falling from the chest and the shoulder blades, deeper toward the hem
    amp = (.0012 if suit else .0042) * hangw * sm(z_pit - .05, z.min() + .02, z) ** .8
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
    mid = (np.abs(B[:, 0]) < .004) & (B[:, 2] > zc + .004) & (B[:, 2] < EL[2] - .015) & (B[:, 1] < EL[1])
    zs = np.arange(zc + .004, EL[2] - .015, .002); prof = []
    for zz in zs:
        k = mid & (np.abs(B[:, 2] - zz) < .0012)
        prof.append(B[k, 1].min() if k.sum() else np.nan)
    prof = np.array(prof); ok = ~np.isnan(prof)
    if ok.sum() > 3:
        i_n = np.nanargmin(prof); nt = np.array([0, prof[i_n], zs[i_n]])
        below = (zs < zs[i_n]) & ok
        subn = zs[below][np.nanargmax(prof[below])] if below.sum() else zc + .014
    else:
        nt = np.array([0, y_t - .03, zc + .035]); subn = zc + .014
    return dict(zc=zc, y_front=y_t, EL=EL, ER=ER, de=de, nose=nt, subn=subn)

def displace(body, D):
    """move body vertices by D (N,3), keeping every shape key in step"""
    me = body.data
    P = verts(body) + D; set_verts(body, P)
    if me.shape_keys:
        for kb in me.shape_keys.key_blocks:
            a = np.zeros(len(me.vertices) * 3); kb.data.foreach_get('co', a); a = a.reshape(-1, 3) + D
            kb.data.foreach_set('co', a.ravel())
    me.update()

def lip_mask(B, L):
    s = L['de'] / .064; zc = L['zc']
    wm, hu, hl = .0245 * s, .0088 * s, .0105 * s
    x, y, z = B[:, 0], B[:, 1], B[:, 2]
    ax = np.clip(np.abs(x) / wm, 0, 1.2)
    zu = zc + hu * np.clip(1 - ax ** 2.2, 0, 1) ** .55 + .0011 * s * np.exp(-((ax - .24) / .12) ** 2) - .0007 * s * np.exp(-(ax / .07) ** 2)
    zl = zc - hl * np.clip(1 - ax ** 2, 0, 1) ** .6
    m = sm(-.0009, .0009, zu - z) * sm(-.0014, .001, z - zl) * sm(1.02, .93, ax) * (y < L['y_front'] + .007) * (y > L['y_front'] - .03)
    return m

def face_tone(body, base_rgb=(200, 146, 112), skin=1.0, age=0.0, beard=.2):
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
    lipc = lin(np.array([160, 106, 98]) / 255.) * skin
    lipc_hi = lin(np.array([170, 114, 104]) / 255.) * skin
    up = (B[:, 2] > L['zc'])[:, None]
    T = T * (1 - lm[:, None]) + np.where(up, lipc, lipc_hi) * lm[:, None]
    # shaved beard shadow: upper lip, chin, jaw line
    zc = L['zc']; x, y, z = B[:, 0], B[:, 1], B[:, 2]
    bw = (sm(nt[2] - .006, nt[2] - .016, z) * sm(zc - .062 * s, zc - .04 * s, z) * sm(.075 * s, .045 * s, np.abs(x)) * (y < nt[1] + .07)) * (1 - lm)
    bc = lin(np.array([128, 122, 128]) / 255.) * skin
    T = T * (1 - beard * bw[:, None]) + bc * beard * bw[:, None]
    if age > 0:
        N = vnormals(body); D = np.zeros_like(B); dk2 = np.zeros(len(B))
        def line(a, b, w, depth, dark):
            a, b = np.asarray(a, float), np.asarray(b, float); ab = b - a
            t = np.clip((B - a) @ ab / (ab @ ab), 0, 1); dd = np.linalg.norm(B - (a + t[:, None] * ab), axis=1)
            g_ = np.exp(-(dd / w) ** 2) * np.sin(np.pi * t) ** .5 * (B[:, 1] < L['EL'][1] + .02)
            D[:] += -N * (depth * g_)[:, None]; dk2[:] += dark * g_
        wm = .0245 * s
        for sg in (1, -1):
            E = L['EL'] if sg > 0 else L['ER']
            ala = nt + np.array([sg * .018 * s, .014 * s, -.008 * s]); corner = np.array([sg * wm * 1.08, nt[1] + .03, zc - .004 * s])
            line(ala, corner + np.array([sg * .004, 0, -.008 * age]), .0042 * (1 + age), .0042 * age, .34 * age)          # nasolabial fold
            for k in range(3):                                                                                           # crow's feet
                a_ = E + np.array([sg * .018 * s, .006, (k - 1) * .005 * s]); line(a_, a_ + np.array([sg * .014 * s, .006, (k - 1) * .006 * s]), .0026, .0011 * age, .3 * age)
            line(E + np.array([-sg * .008 * s, -.004, -.012 * s]), E + np.array([sg * .012 * s, -.002, -.013 * s]), .0036, -.0014 * age, .28 * age)   # eye bag
            line(np.array([sg * wm * 1.1, nt[1] + .03, zc - .006 * s]), np.array([sg * wm * 1.3, nt[1] + .045, zc - .03 * s]), .0036, .0026 * age, .26 * age)  # marionette
        for k in range(3):                                                                                               # forehead
            zz = L['EL'][2] + (.042 + .009 * k) * s
            line(np.array([-.04 * s, nt[1] + .03, zz]), np.array([.04 * s, nt[1] + .03, zz + .002]), .0026, .0012 * age, .2 * age)
        displace(body, D)
        T = T * (1 - np.clip(dk2, 0, .42))[:, None]
        if age > .6:                                                                                                     # age spots
            rr = np.random.default_rng(5)
            for _ in range(int(14 * age)):
                c = np.array([rr.uniform(-.06, .06), 0, L['EL'][2] + rr.uniform(-.05, .06)]); c[1] = nt[1] + .03 + abs(c[0]) * .6
                T *= (1 - .22 * np.exp(-np.sum(((B - c) / np.array([.004, .03, .004])) ** 2, 1)))[:, None]
        T = T * (1 - .1 * age) + T.mean(1, keepdims=True) * .1 * age                                                    # less saturated
    out = T * aof[:, None]
    ca.data.foreach_set('color', np.concatenate([out, np.ones((len(out), 1))], 1).astype(np.float32).ravel())
    rough = .5 + 0 * x
    rough -= .13 * g(B, np.array([0, nt[1] + .01, nt[2] + .004]), np.array([.012, .02, .03]) * s)                  # nose + bridge
    rough -= .1 * g(B, np.array([0, nt[1] + .025, L['EL'][2] + .045 * s]), np.array([.04, .03, .022]) * s)         # forehead
    rough -= .07 * g(B, np.array([0, nt[1] + .02, zc - .045 * s]), np.array([.018, .02, .014]) * s)                # chin
    rough = rough * (1 - lm) + .38 * lm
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

def brow_strands(rt, body, arm, color=0x1b130d, n=260, seed=11, lift=.0145, name='brow_hairs', mat_name='HQ_BrowHair'):
    L = landmarks(body); s = L['de'] / .064
    bv = bvh_of(body); rnd = random.Random(seed)
    m = P2.M_card(mat_name, brow_tex(), color, .55)
    bm = bmesh.new(); uvl = bm.loops.layers.uv.verify()
    for sg, E in ((1, L['EL']), (-1, L['ER'])):
        for k in range(n):
            t = rnd.random() if rnd.random() > .22 else rnd.random() * .22     # extra density at the inner end
            x = sg * (.0112 + .051 * t) * s
            arch = math.sin(math.pi / 2 * min(t / .64, 1)) if t < .64 else math.cos(math.pi / 2 * (t - .64) / .36 * .8)
            zc = E[2] + s * (lift + .0068 * arch - .0035 * max(t - .75, 0) / .25)
            h = s * (.0066 * (1 - t) ** .6 + .0026)
            v = rnd.uniform(-.5, .5)
            if abs(v) > .42 and rnd.random() < .6: continue
            zr = zc + v * h
            hit = bv.ray_cast(Vector((x, E[1] - .2, zr)), Vector((0, 1, 0)))
            if hit[0] is None: continue
            root = np.array(hit[0]); nrm = np.array(hit[1]); nrm /= np.linalg.norm(nrm)
            if t < .14: ang = math.radians(rnd.uniform(38, 60) - 20 * t / .14)
            else: ang = math.radians(rnd.uniform(8, 22) - 22 * v - 20 * max(t - .7, 0) / .3)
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
    ob = from_bm(name, bm, m, rt); shade(ob, True, 0)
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
        gm = mat('HQ_Grommet', 0xb08a3c, 1, .32)
        half = []
        for sg in (1, -1):
            g0 = corners[sg] + np.array([0, -.0032, 0])
            ctrl = [g0, g0 + np.array([0, -.004, .045]), np.array([sg * .078, -.03, 1.455]), np.array([sg * .07, .03, 1.478]), np.array([0, .078, 1.46])]
            # Catmull-Rom through the control points
            P_ = [ctrl[0]] + ctrl + [ctrl[-1]]; pts = []
            for i in range(1, len(P_) - 2):
                p0, p1, p2, p3 = P_[i - 1], P_[i], P_[i + 1], P_[i + 2]
                for t in np.linspace(0, 1, 16, endpoint=False):
                    pts.append(.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
            pts.append(ctrl[-1]); half.append(np.array(pts))
            objs.append(torus(f'apron_grommet{sg}', .0095, .0022, tuple(g0), gm, rt, 24, 8, rot=(math.pi / 2, 0, 0)))
        path = np.concatenate([half[0], half[1][::-1][1:]])
        n_ = len(path); free = np.zeros(n_); free[:4] = 1; free[-4:] = 1
        nr = np.tile(np.array([0, -1.0, 0]), (n_, 1))
        for it in range(6):
            for i in range(n_):
                if free[i]: continue
                q, n = on_body(path[i], 1.0); path[i] = q; nr[i] = n
            sm_p = path.copy(); sm_p[1:-1] = .25 * path[:-2] + .5 * path[1:-1] + .25 * path[2:]
            path = np.where(free[:, None] > 0, path, sm_p)
        for i in range(n_):
            if not free[i]: q, n = on_body(path[i], 1.0); path[i] = q; nr[i] = n
        for _ in range(3): nr[1:-1] = .25 * nr[:-2] + .5 * nr[1:-1] + .25 * nr[2:]
        objs.append(_ribbon('apron_neckstrap', list(path), list(nr), .018, .0022, strap_m, rt))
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

# ---------------------------------------------------------------- facial hair, perm, helmet, tie
def mustache(rt, body, arm, color=0x2a2420, n=700, seed=21, mat_name='HQ_Moustache'):
    """moustache: short strands on the upper lip between the vermilion border and the nose, drooping at the corners"""
    L = landmarks(body); s = L['de'] / .064; zc = L['zc']; zn = L['subn']
    bv = bvh_of(body); rnd = random.Random(seed)
    m = P2.M_card(mat_name, brow_tex(), color, .6)
    bm = bmesh.new(); uvl = bm.loops.layers.uv.verify()
    wm = .0255 * s
    for k in range(n):
        u = rnd.uniform(-1, 1); x = u * wm * 1.05
        ax = abs(u)
        zlo = zc + .0088 * s * max(1 - ax ** 2.2, 0) ** .55 + .0012 - .006 * s * ax ** 3      # just above the lip, dropping at the corners
        zhi = zn - .0015 - .004 * s * ax ** 2
        if zhi <= zlo: continue
        zz = rnd.uniform(zlo, zhi)
        hit = bv.ray_cast(Vector((x, -.4, zz)), Vector((0, 1, 0)))
        if hit[0] is None: continue
        root = np.array(hit[0]); nrm = np.array(hit[1]); nrm /= np.linalg.norm(nrm)
        ang = math.radians(-rnd.uniform(55, 80) + 25 * ax)
        sg = 1 if u >= 0 else -1
        d = np.array([sg * math.cos(ang) * .7, 0, math.sin(ang)]); d = d - (d @ nrm) * nrm; d /= np.linalg.norm(d)
        Lh = s * rnd.uniform(.0065, .0105); wdt = rnd.uniform(.0007, .001)
        side = np.cross(nrm, d); side /= np.linalg.norm(side)
        r0 = root + nrm * .0002
        pts = [r0, r0 + d * Lh * .5 + nrm * .0009, r0 + d * Lh + nrm * .0007]
        row = [(bm.verts.new(Vector(p - side * wdt * (1 - .3 * j / 2) / 2)), bm.verts.new(Vector(p + side * wdt * (1 - .3 * j / 2) / 2))) for j, p in enumerate(pts)]
        for j in range(2):
            f = bm.faces.new((row[j][0], row[j][1], row[j + 1][1], row[j + 1][0]))
            for l, uv in zip(f.loops, ((0, j / 2), (1, j / 2), (1, (j + 1) / 2), (0, (j + 1) / 2))): l[uvl].uv = uv
    ob = from_bm('moustache', bm, m, rt); shade(ob, True, 0)
    vg = ob.vertex_groups.new(name='head'); vg.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
    md = ob.modifiers.new('arm', 'ARMATURE'); md.object = arm; ob.parent = arm
    return ob

def perm_hair(rt, arm, cap, cols=(0xe8e6e0, 0xcfcbc4, 0xb8b4ae), n=1500, seed=31, vol=.011):
    """short permed hair: the cap is puffed out with curl bumps, then covered in small tight curls (helices)"""
    P = verts(cap); N = vnormals(cap); rng = np.random.default_rng(seed)
    bump = (np.sin(P[:, 0] * 260) * np.sin(P[:, 1] * 250 + 1) * np.sin(P[:, 2] * 240 + 2))
    set_verts(cap, P + N * (vol + .0035 * bump)[:, None])
    me = cap.data; me.materials.clear(); me.materials.append(mat('HQ_PermCap', cols[1], 0, .7))
    bv = bvh_of(cap); P = verts(cap); N = vnormals(cap)
    tri = np.array([[v for v in p.vertices][:3] for p in me.polygons]); area = np.array([p.area for p in me.polygons])
    pick = rng.choice(len(tri), n, p=area / area.sum())
    mats = [mat(f'HQ_Perm{i}', c, 0, .6) for i, c in enumerate(cols)]
    for mi, mt in enumerate(mats):
        Vv, Ff = [], []
        sel = pick[mi::len(mats)]
        nseg, nr = 18, 5
        for fi in sel:
            a, b, c = P[tri[fi]]; w = rng.dirichlet((1, 1, 1)); root = a * w[0] + b * w[1] + c * w[2]
            nn = N[tri[fi]].mean(0); nn /= np.linalg.norm(nn)
            t1 = np.cross(nn, [0, 0, 1.0]); t1 = t1 / (np.linalg.norm(t1) + 1e-9) if np.linalg.norm(t1) > 1e-3 else np.array([1.0, 0, 0]); t2 = np.cross(nn, t1)
            R = rng.uniform(.0028, .0042); pitch = rng.uniform(.0022, .0032); ph = rng.uniform(0, 6.28); turns = rng.uniform(1.6, 2.6)
            axis = nn + rng.normal(0, .35, 3); axis /= np.linalg.norm(axis)
            u1 = np.cross(axis, t2); u1 /= np.linalg.norm(u1) + 1e-9; u2 = np.cross(axis, u1)
            base = len(Vv)
            cen = [root - nn * .002 + axis * pitch * turns * i / nseg + (u1 * np.cos(ph + 6.283 * turns * i / nseg) + u2 * np.sin(ph + 6.283 * turns * i / nseg)) * R for i in range(nseg)]
            for i, cc in enumerate(cen):
                tg = cen[min(i + 1, nseg - 1)] - cen[max(i - 1, 0)]; tg /= np.linalg.norm(tg) + 1e-9
                q1 = np.cross(tg, axis); q1 /= np.linalg.norm(q1) + 1e-9; q2 = np.cross(tg, q1)
                for j in range(nr):
                    an = 6.283 * j / nr; Vv.append(cc + (q1 * np.cos(an) + q2 * np.sin(an)) * .00085)
            for i in range(nseg - 1):
                for j in range(nr):
                    j2 = (j + 1) % nr; Ff.append((base + i * nr + j, base + i * nr + j2, base + (i + 1) * nr + j2, base + (i + 1) * nr + j))
        from kit import mesh_obj
        ob = mesh_obj(f'perm_curls{mi}', Vv, Ff, mt, rt, smooth=True)
        vg = ob.vertex_groups.new(name='head'); vg.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
        md = ob.modifiers.new('arm', 'ARMATURE'); md.object = arm; ob.parent = arm
    return cap

def jet_helmet(rt, body, arm, col=0xf2f2f0, stripe=0xe84a1a):
    """open-face scooter helmet: shell over the crown, back and ears, edge above the brows, flip-up visor raised,
    padding rim, chin strap with buckle"""
    for nm in ('helmet', 'visor', 'helmet_stripe'):
        o = bpy.data.objects.get(nm)
        if o: bpy.data.objects.remove(o)
    L = landmarks(body); B = verts(body); E = (L['EL'] + L['ER']) / 2
    hd = B[(B[:, 2] > E[2] - .02) & (np.abs(B[:, 0]) < .12) & (B[:, 1] > E[1] - .06) & (B[:, 1] < E[1] + .2)]
    lo, hi = hd.min(0), hd.max(0); c = (lo + hi) / 2; rad = (hi - lo) / 2
    c[2] = E[2] + .01; rad = np.array([rad[0] + .028, rad[1] + .03, hi[2] - c[2] + .03])
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=40, radius=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * rad[0], v.co.y * rad[1], v.co.z * rad[2])) + Vector(c)
    brow_z = E[2] + .028
    def cut(v):
        p = v.co; front = p.y < c[1] - rad[1] * .25
        zl = brow_z if front else (E[2] - .06 if p.y > c[1] else E[2] - .045)
        return p.z < zl
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(cut(v) for v in f.verts) or sum(cut(v) for v in f.verts) >= 2], context='FACES')
    hm = mat('HQ_Helmet2', col, 0, .22, coat=.9)
    sh = from_bm('helmet', bm, hm, rt); shade(sh, True, 0)
    solidify(sh, .016, -1); bev = sh.modifiers.new('bev', 'BEVEL'); bev.width = .004; bev.segments = 3; bev.limit_method = 'ANGLE'
    for md in list(sh.modifiers):
        bpy.context.view_layer.objects.active = sh
        for o in bpy.context.view_layer.objects: o.select_set(False)
        sh.select_set(True); bpy.ops.object.modifier_apply(modifier=md.name)
    out = [sh]
    # padding rim inside the opening, dark
    bnd = boundary_verts(sh); Pb = verts(sh)[bnd]
    pad = mat('HQ_HelmetPad', 0x1a1a1c, 0, .85)
    order = np.argsort(np.arctan2(Pb[:, 0] - c[0], Pb[:, 1] - c[1]))
    ring = [Pb[i] + (c - Pb[i]) * .06 for i in order[::3]]
    if len(ring) > 8: out.append(tube('helmet_pad', [Vector(p) for p in ring], .006, pad, rt, 8, closed=True))
    # visor flipped up on the forehead
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=28, radius=1.0)
    rv = rad * np.array([1.06, 1.08, 1.04])
    for v in bm.verts: v.co = Vector((v.co.x * rv[0], v.co.y * rv[1], v.co.z * rv[2])) + Vector(c)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all((v.co.y < c[1] - rv[1] * .35) and (v.co.z > brow_z + .022) and (v.co.z < c[2] + rv[2] * .75) for v in f.verts)], context='FACES')
    vz = from_bm('visor', bm, mat('HQ_Visor2', 0x2a2e36, .2, .05, coat=1, alpha=.55), rt); shade(vz, True, 0); solidify(vz, .003, 1)
    out.append(vz)
    out.append(torus('helmet_stripe', 1.0, .004, tuple(c), mat('HQ_HelmetStripe2', stripe, 0, .3, coat=.6), rt, 64, 6))
    st = out[-1]; st.scale = (rad[0] + .001, rad[1] + .001, 1); st.location = (c[0], c[1], E[2] + .045); st.rotation_euler = (0, 0, 0)
    # chin strap: from below each ear round under the chin, buckle on one side
    sm_ = mat('HQ_ChinStrap', 0x141416, 0, .7)
    fb = bvh_of(body)
    pts = []
    for t in np.linspace(-1, 1, 25):
        a = t * 1.25; p = np.array([math.sin(a) * (rad[0] - .03), c[1] - math.cos(a) * .045 + .01, E[2] - .06 - .045 * math.cos(a)])
        h = fb.find_nearest(Vector(p), .1)
        pts.append(np.array(h[0]) + np.array(h[1]) * .004 if h[0] is not None else p)
    out.append(_ribbon('helmet_chinstrap', pts, [np.array([0, -1.0, 0])] * len(pts), .016, .0018, sm_, rt))
    from a_props_hd1 import rbox
    out.append(rbox('helmet_buckle', (.004, .022, .016), tuple(pts[7] + np.array([0, -.004, 0])), mat('HQ_Buckle', 0x2a2a2c, .2, .4), rt, .002))
    for o in out:
        for vg in list(o.vertex_groups): o.vertex_groups.remove(vg)
        vg = o.vertex_groups.new(name='head'); vg.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
        md = o.modifiers.new('arm', 'ARMATURE'); md.object = arm; o.parent = arm
    return out

def rebuild_tie(rt, shirt, arm, col=(.015, .025, .09)):
    """four-in-hand tie lying on the dress shirt: knot tucked into the collar, blade tapering to a point near the belt,
    skinned from the shirt so it follows the torso"""
    o = bpy.data.objects.get('tie')
    if o: bpy.data.objects.remove(o)
    bv = bvh_of(shirt)
    def front(z, x=0.0):
        h = bv.ray_cast(Vector((x, -.5, z)), Vector((0, 1, 0)))
        return h[0].y if h[0] is not None else None
    tm = P2.use_vcol(mat('HQ_Tie2', 0xffffff, 0, .38, coat=.25))
    bm = bmesh.new(); rows = []
    zk_top, zk_bot, z_tip = 1.452, 1.418, 1.0
    zs = list(np.linspace(zk_top, zk_bot, 6)) + list(np.linspace(zk_bot - .006, z_tip, 30))
    for i, zz in enumerate(zs):
        knot = zz >= zk_bot - .001
        if knot:
            u = (zk_top - zz) / (zk_top - zk_bot); w = .019 - .007 * u; bulge = .007 * math.sin(math.pi * min(u * 1.1, 1)) + .003
        else:
            u = (zk_bot - zz) / (zk_bot - z_tip); w = .016 + .029 * u ** .8; bulge = .0014
        yf = front(zz)
        if yf is None: continue
        row = []
        for j, xx in enumerate((-w, -w * .5, 0, w * .5, w)):
            yy = (front(zz, xx) if front(zz, xx) is not None else yf) - .0012 - bulge * (1 - (xx / w) ** 2) - (.0012 if j == 2 and not knot else 0)
            row.append(bm.verts.new((xx, yy, zz)))
        rows.append(row)
    tip = bm.verts.new((0, rows[-1][2].co.y, z_tip - .035))
    for i in range(len(rows) - 1):
        for j in range(4): bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
    for j in range(4): bm.faces.new((rows[-1][j], rows[-1][j + 1], tip))
    tie = from_bm('tie', bm, tm, rt); shade(tie, True, 50)
    solidify(tie, .0024, 1)
    bpy.context.view_layer.objects.active = tie
    for o in bpy.context.view_layer.objects: o.select_set(False)
    tie.select_set(True); bpy.ops.object.modifier_apply(modifier=tie.modifiers[-1].name)
    Pt = verts(tie)
    stripes = (np.sin((Pt[:, 0] * .7 + Pt[:, 2]) * 260) > .55).astype(float)
    P2.set_vcol(tie, np.array(col)[None, :] * (1 + .9 * stripes[:, None]))
    return tie
