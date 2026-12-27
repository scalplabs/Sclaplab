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

def face_tone(body, base_rgb=(200, 146, 112), skin=1.0, age=0.0, beard=.2, crease='soft'):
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
        if crease == 'double':
            dk += .26 * g(B, E + np.array([sg * .002 * s, -.0125 * s, .0098 * s]), np.array([.016, .008, .0018]) * s)  # double-lid fold line
        elif crease == 'mono':
            dk += .05 * g(B, E + np.array([0, -.012 * s, .0115 * s]), np.array([.015, .008, .004]) * s)
        else:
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
        Eb = edges(body); one = np.ones(len(B))
        D = laplace(D, Eb, one, 8); dk2 = laplace(dk2[:, None].repeat(3, 1), Eb, one, 8)[:, 0]
        displace(body, D)
        T = T * (1 - np.clip(dk2 * .8, 0, .3))[:, None]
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

def brow_strands(rt, body, arm, color=0x1b130d, n=260, seed=11, lift=.0145, name='brow_hairs', mat_name='HQ_BrowHair', arch_h=.0016, tilt=0.0, thick=1.0, inner=.0112, tail_drop=.0024, span=.051):
    L = landmarks(body); s = L['de'] / .064
    bv = bvh_of(body); rnd = random.Random(seed)
    m = P2.M_card(mat_name, brow_tex(), color, .55)
    bm = bmesh.new(); uvl = bm.loops.layers.uv.verify()
    for sg, E in ((1, L['EL']), (-1, L['ER'])):
        for k in range(n):
            t = rnd.random() if rnd.random() > .22 else rnd.random() * .22     # extra density at the inner end
            x = sg * (inner + span * t) * s
            if t < .6: prof = .0021 + (arch_h + .0011) * math.sin(math.pi / 2 * t / .6)
            else: prof = .0032 + arch_h - (arch_h + tail_drop) * ((t - .6) / .4) ** 1.4
            zc = E[2] + s * (lift + prof + tilt * (t - .3))
            h = s * thick * (.0052 * (1 - t) ** .6 + .0026)
            v = rnd.uniform(-.5, .5)
            if abs(v) > .42 and rnd.random() < .6: continue
            zr = zc + v * h
            hit = bv.ray_cast(Vector((x, E[1] - .2, zr)), Vector((0, 1, 0)))
            if hit[0] is None: continue
            root = np.array(hit[0]); nrm = np.array(hit[1]); nrm /= np.linalg.norm(nrm)
            if t < .14: ang = math.radians(rnd.uniform(48, 66) - 26 * t / .14)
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
        for it in range(40):
            sm_p = path.copy(); sm_p[1:-1] = .25 * path[:-2] + .5 * path[1:-1] + .25 * path[2:]
            path = np.where(free[:, None] > 0, path, sm_p)
            if it % 4 == 3:
                for i in range(n_):
                    if free[i]: continue
                    q, n = on_body(path[i], 1.0)
                    if (path[i] - q) @ n < 0: path[i] = q
                    nr[i] = n
        for _ in range(12): nr[1:-1] = .25 * nr[:-2] + .5 * nr[1:-1] + .25 * nr[2:]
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

def rebuild_tie(rt, shirt, arm, col=(.015, .025, .09), z_tip=1.0):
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
    zk_top, zk_bot = 1.452, 1.418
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

# ---------------------------------------------------------------- v2 pass 2: faces, hair styles, collars, uniform kit
def _followers():
    return [o for o in bpy.data.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0] is not None
            and o.data.materials[0].name.split('.')[0] == 'HQ_Brow' and o.name != 'brows']

def face_sculpt(body, lip_back=.0018, lip_thin=.22, mouth_w=0.0, jaw=0.0, cheek=0.0, chin=0.0, nose_len=0.0,
                nose_bridge=0.0, cheek_hollow=0.0, temple=0.0, eye_tilt=0.0, lid_fold=0.0, eye_w=0.0):
    """per-person bone structure on top of the MakeHuman targets: lips set back and thinner, mouth width, jaw width,
    cheek fullness / hollows, chin projection, nose length and bridge height.  The same offsets move the strand brows
    and moustache (nearest skin vertex), so nothing floats."""
    L = landmarks(body); s = L['de'] / .064; B = verts(body); x, y, z = B[:, 0], B[:, 1], B[:, 2]
    zc = L['zc']; nt = L['nose']; EL = L['EL']; ER = L['ER']; yf = L['y_front']
    front = sm(EL[1] + .03, EL[1] - .005, y)
    D = np.zeros_like(B)
    def g(c, sg):
        return np.exp(-np.sum(((B - np.asarray(c)) / (np.asarray(sg) * s)) ** 2, 1))
    wm = .0245 * s
    gl = np.exp(-(np.abs(x) / (wm * 1.3)) ** 4) * np.exp(-((z - zc) / (.015 * s)) ** 2) * sm(yf + .03, yf - .006, y)
    D[:, 1] += lip_back * gl
    D[:, 2] -= (z - zc) * lip_thin * gl
    D[:, 0] += x * mouth_w * gl
    zj = zc - .036 * s
    gj = np.exp(-((z - zj) / (.028 * s)) ** 2) * sm(.015 * s, .05 * s, np.abs(x)) * (y < EL[1] + .07) * (z < zc + .004)
    D[:, 0] += np.sign(x) * jaw * gj
    for sg in (1, -1):
        D[:, 0] += sg * cheek * g((sg * .046, EL[1] - .004, EL[2] - .036 * s), (.02, .02, .018))
        D[:, 1] -= .5 * cheek * g((sg * .046, EL[1] - .004, EL[2] - .036 * s), (.02, .02, .018))
        D[:, 0] -= sg * cheek_hollow * g((sg * .05, EL[1] + .01, zc + .005), (.012, .02, .014))
        D[:, 0] -= sg * temple * g((sg * .062, EL[1] + .03, EL[2] + .02 * s), (.012, .025, .02))
    for sg, E in ((1, EL), (-1, ER)):
        gcan = g((E[0] + sg * .016 * s, E[1] - .006, E[2]), (.006, .012, .007))      # outer eye corner up / down
        D[:, 2] += eye_tilt * gcan
        D[:, 0] += sg * eye_w * gcan
        gfold = g((E[0] + sg * .002 * s, E[1] - .011, E[2] + .0098 * s), (.013, .008, .0016))  # double-lid fold
        D -= vnormals(body) * (lid_fold * gfold)[:, None]
    gc = g((0, yf - .005, zc - .046 * s), (.02, .02, .016))
    D[:, 1] -= chin * gc; D[:, 2] -= .4 * chin * gc
    gn = g(nt, (.01, .012, .011))
    D[:, 2] -= nose_len * gn; D[:, 1] -= .25 * nose_len * gn
    gb = g((0, nt[1] + .012, (nt[2] + EL[2]) / 2 + .004), (.007, .012, .016))
    D[:, 1] -= nose_bridge * gb
    D = laplace(D, edges(body), np.ones(len(B)), 6)
    displace(body, D)
    kd = KDTree(len(B))
    for i, p in enumerate(B): kd.insert(Vector(p), i)
    kd.balance()
    for o in _followers():
        P = verts(o); Do = np.array([D[kd.find(Vector(p))[1]] for p in P]); displace(o, Do)
    return L

def styled_cards(rt, m, cap, n=4000, seed=5, style='side', recede=0.0, length=1.0):
    """hair cards in different cuts (same frame as human_parts2.hair_cards): 'buzz', 'swept' (combed straight back),
    'center' (middle part, falling to both sides), 'bowl' (kid fringe straight down), 'short' (short side part)"""
    from human_parts2 import _BVH, scalp_surface, hairline_h
    _BVH[0] = BVHTree.FromObject(cap, bpy.context.evaluated_depsgraph_get())
    rnd = random.Random(seed); crown = np.array([.012, .06, 1.765])
    bm = bmesh.new(); uvl = bm.loops.layers.uv.verify()
    def ok(p):
        h = float(hairline_h(np.array([abs(p[0])]), np.array([p[1]]))[0]) + .002
        h += recede * sm(.012, .045, abs(p[0])) * sm(-.02, -.075, p[1])          # receding temples
        return p[2] > h
    made = tries = 0
    while made < n and tries < n * 6:
        tries += 1
        u = rnd.uniform(-1, 1); a = rnd.uniform(0, 2 * math.pi)
        dv = np.array([math.sqrt(1 - u * u) * math.cos(a), math.sqrt(1 - u * u) * math.sin(a), abs(u) * .9 + .1])
        root, nr = scalp_surface(np.array([0, .02, 1.665]) + dv * .2)
        if not ok(root): continue
        top = root[2] > 1.715
        if style == 'buzz':
            fl = root - crown; L = rnd.uniform(.006, .011); w = rnd.uniform(.005, .008); segs = 3; lift = .4
        elif style == 'swept':
            fl = np.array([.12 * np.sign(root[0]), 1.0, .15]) if top else (root - crown) + np.array([0, .4, 0])
            L = (rnd.uniform(.05, .075) if top else rnd.uniform(.016, .026)) * length; w = rnd.uniform(.009, .014); segs = 6; lift = 1.1
        elif style == 'center':
            fl = np.array([np.sign(root[0] + 1e-4) * 1.0, -.15, -.35]) if top else root - crown
            L = (rnd.uniform(.05, .075) if top else rnd.uniform(.02, .034)) * length; w = rnd.uniform(.009, .014); segs = 6; lift = 1.0
        elif style == 'bowl':
            fl = root - crown
            if root[1] < -.02 and top: fl = np.array([.05 * root[0] / .05, -.4, -1.0])
            L = (rnd.uniform(.05, .068) if top else rnd.uniform(.03, .045)) * length; w = rnd.uniform(.009, .013); segs = 6; lift = 1.0
        else:   # short side part
            fl = root - crown
            if top and root[1] < .07: fl = fl + np.array([.05 + .3 * max(-root[0], 0), -.03, 0])
            L = (rnd.uniform(.028, .042) if top else rnd.uniform(.012, .02)) * length; w = rnd.uniform(.008, .012); segs = 5; lift = .8
        fl = fl - (fl @ nr) * nr; fl /= np.linalg.norm(fl) + 1e-9
        pts = []; p = root.copy(); off0 = .0012 + rnd.uniform(0, .003) * lift
        for i in range(segs + 1):
            t = i / segs; sp, sn = scalp_surface(p)
            pts.append((sp + sn * ((off0 + .003 * t * lift) * (1 if top else .5)), sn))
            fl2 = fl - (fl @ sn) * sn; fl2 /= np.linalg.norm(fl2) + 1e-9
            p = sp + fl2 * (L / segs)
            if style in ('bowl', 'center') and p[1] < -.09 and p[2] < 1.705: fl = fl + np.array([0, 0, -.35]); fl /= np.linalg.norm(fl)
        vs = []
        for i, (pp, sn) in enumerate(pts):
            tan = pts[min(i + 1, segs)][0] - pts[max(i - 1, 0)][0]; tan /= np.linalg.norm(tan) + 1e-9
            side = np.cross(sn, tan); side /= np.linalg.norm(side) + 1e-9
            ww = w * (1 - .55 * i / segs)
            vs.append((bm.verts.new(Vector(pp - side * ww / 2)), bm.verts.new(Vector(pp + side * ww / 2))))
        u0 = rnd.choice((0, .5))
        for i in range(segs):
            fc = bm.faces.new((vs[i][0], vs[i][1], vs[i + 1][1], vs[i + 1][0]))
            for l, uv in zip(fc.loops, ((u0, i / segs), (u0 + .5, i / segs), (u0 + .5, (i + 1) / segs), (u0, (i + 1) / segs))): l[uvl].uv = uv
        made += 1
    ob = from_bm('hair_cards', bm, m, rt); shade(ob, True, 0)
    return ob

def _rig_to(o, arm, bone_w):
    """bone_w: {bone: weight} for every vertex, or a callable P -> {bone: weights array}"""
    for vg in list(o.vertex_groups): o.vertex_groups.remove(vg)
    P = verts(o); W = bone_w(P) if callable(bone_w) else {b: np.full(len(P), w) for b, w in bone_w.items()}
    for b, w in W.items():
        vg = o.vertex_groups.new(name=b)
        for i in np.where(w > 1e-3)[0]: vg.add([int(i)], float(w[i]), 'REPLACE')
    md = o.modifiers.new('arm', 'ARMATURE'); md.object = arm; o.parent = arm

def shirt_collar(rt, shirt, col, name='shirt_collar', stand=.017, fall=.032, gap=.42, point=.03, spread=1.0, body=None):
    """turn-down shirt collar sewn onto the neckline of `shirt`: a band standing up round the neck and a fall that
    folds over it, ending in two points at the front; returns the object (skin it from the shirt)"""
    P = verts(shirt)
    up = P[P[:, 2] > 1.36]
    if len(up) < 50: return None
    cy = float(np.median(up[np.abs(up[:, 0]) < .03, 1])) if (np.abs(up[:, 0]) < .03).any() else 0.0
    c = np.array([0, cy, 0])
    r_ = np.hypot(up[:, 0], up[:, 1] - cy); up = up[r_ < .1]
    if len(up) < 30: return None
    ang = np.arctan2(up[:, 0], -(up[:, 1] - cy))            # 0 at the front centre
    th = np.linspace(-math.pi, math.pi, 73)
    keep = np.abs(th) > gap
    rows = [[], [], [], []]
    bvb = bvh_of(body) if body is not None else None; bvs_ = bvh_of(shirt)
    for t in th:
        d = np.abs((ang - t + math.pi) % (2 * math.pi) - math.pi); k = np.where(d < .09)[0]
        if len(k) == 0: k = np.argsort(d)[:3]
        rr = np.hypot(up[k, 0], up[k, 1] - cy); top = k[np.argsort(rr)[:3]]
        base = up[top].mean(0)
        rad = base - np.array([0, c[1], base[2]]); rad[2] = 0; rad /= np.linalg.norm(rad) + 1e-9
        fr = max(0.0, math.cos(t)) ** 2                    # 1 at the front
        b0 = base + rad * .001
        b1 = base + np.array([0, 0, stand * (1 - .35 * fr)]) - rad * .002
        if bvb is not None:                                      # the band wraps the neck, not the wide neckline
            o_ = np.array([0, cy, b1[2]])
            h = bvb.ray_cast(Vector(o_), Vector(rad), .2)
            if h[0] is not None and np.linalg.norm(np.array(h[0]) - o_) < .085:
                q = np.array(h[0]) + rad * .004
                b1 = np.array([q[0], q[1], b1[2]])
        b2 = b1 + rad * .006 + np.array([0, 0, .002])
        fl = fall * (1 - .25 * fr) + point * max(0.0, math.cos(t) - math.cos(gap + .6)) / (1 - math.cos(gap + .6)) * (abs(t) < gap + .9)
        b3 = b2 + rad * (fl * spread * .75) + np.array([0, 0, -fl * 1.05])
        if bvs_ is not None:
            h = bvs_.find_nearest(Vector(b3), .05)
            if h[0] is not None:
                n_ = np.array(h[1]); q = np.array(h[0])
                b3 = q + n_ * .0022
        for r_, p_ in zip(rows, (b0, b1, b2, b3)): r_.append(p_)
    bm = bmesh.new(); V_ = [[bm.verts.new(Vector(p)) for p in r_] for r_ in rows]
    for i in range(len(th) - 1):
        if not (keep[i] and keep[i + 1]): continue
        for r in range(3): bm.faces.new((V_[r][i], V_[r][i + 1], V_[r + 1][i + 1], V_[r + 1][i]))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    m = P2.use_vcol(mat('HQ_Collar', 0xffffff, 0, .62, ntex='hq23_fabric_canvas_nrm.jpg', nstr=.5, double=True))
    ob = from_bm(name, bm, m, rt); shade(ob, True, 60); solidify(ob, .0018, 1); apply_mod_(ob)
    P2.set_vcol(ob, np.tile(np.array(col), (len(ob.data.vertices), 1)))
    return ob

def apply_mod_(ob):
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.view_layer.objects: o.select_set(False)
    ob.select_set(True); bpy.ops.object.modifier_apply(modifier=ob.modifiers[-1].name)

def surface_patch(rt, bvhs, name, centre, size, normal_dir, m, thick=.002, lift=.0015, n=(8, 6), round_=0.0, up=(0, 0, 1)):
    """a flat rectangle (pocket, flap, name tag, epaulette) laid onto the outermost of `bvhs`, cast along -normal_dir
    from outside; size = (width, height) in the surface plane, `up` gives the height direction"""
    c = np.array(centre, float); nd = np.array(normal_dir, float); nd /= np.linalg.norm(nd)
    upv = np.array(up, float); upv = upv - (upv @ nd) * nd; upv /= np.linalg.norm(upv)
    sv = np.cross(upv, nd)
    bm = bmesh.new(); G = []
    for j in range(n[1] + 1):
        row = []
        for i in range(n[0] + 1):
            u = (i / n[0] - .5) * size[0]; v = (j / n[1] - .5) * size[1]
            if round_ and j == 0: u *= 1 - round_ * (2 * abs(i / n[0] - .5)) ** 2 * 0
            o_ = c + sv * u + upv * v + nd * .25
            best = None
            for bv in bvhs:
                h = bv.ray_cast(Vector(o_), Vector(-nd), .5)
                if h[0] is not None and (best is None or h[3] < best[3]): best = h
            if best is None:
                q0 = c + sv * u + upv * v; hn = bvhs[0].find_nearest(Vector(q0), .1)
                p = (np.array(hn[0]) + np.array(hn[1]) * lift) if hn[0] is not None else q0
            else: p = np.array(best[0]) + np.array(best[1]) * lift
            row.append(bm.verts.new(Vector(p)))
        G.append(row)
    for j in range(n[1]):
        for i in range(n[0]): bm.faces.new((G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]))
    ob = from_bm(name, bm, m, rt); shade(ob, True, 40); solidify(ob, thick, 1); apply_mod_(ob)
    return ob

def glasses(rt, body, arm, frame=0x1c1a18, metal=0.0, w=.025, h=.0175, r=.0016):
    """rectangular reading glasses: two rims, bridge, nose pads, temples to the ears, clear lenses; rigid on the head"""
    L = landmarks(body); B = verts(body); EL, ER = L['EL'], L['ER']
    yl = min(EL[1], ER[1]) - .0215
    band = (np.abs(B[:, 2] - EL[2]) < .006) & (B[:, 1] > EL[1]) & (B[:, 1] < EL[1] + .06)
    hw = np.abs(B[band, 0]).max() + .004 if band.sum() else .075
    fm = mat('HQ_Glasses', frame, metal, .35, coat=.6)
    lm = mat('HQ_Lens', 0xffffff, 0, .02, transm=1.0, alpha=.15, ior=1.5)
    out = []
    for sg, E in ((1, EL), (-1, ER)):
        cx, cz = E[0] + sg * .002, E[2] - .003
        ring = []
        for k in range(40):
            a = 2 * math.pi * k / 40; ca, sa = math.cos(a), math.sin(a)
            ex = 3.0                                                     # superellipse (rounded rectangle)
            xx = w * np.sign(ca) * abs(ca) ** (2 / ex); zz = h * np.sign(sa) * abs(sa) ** (2 / ex)
            if zz < 0: xx *= 1 - .12 * (-zz / h) * (1 if xx * sg < 0 else .3)
            ring.append(Vector((cx + xx, yl + .0015 * (xx * sg / w) ** 2, cz + zz)))
        out.append(tube(f'glasses_rim{sg}', ring, r, fm, rt, 8, closed=True, caps=False))
        bm = bmesh.new(); vs = [bm.verts.new(p) for p in ring]; bm.faces.new(vs)
        out.append(from_bm(f'glasses_lens{sg}', bm, lm, rt))
        t0 = Vector((cx + sg * w * 1.02, yl + .002, cz + h * .6))
        hinge = Vector((sg * (hw + .002), yl + .012, cz + h * .6))
        ear = Vector((sg * (hw + .001), E[1] + .072, cz + .003)); tip = Vector((sg * (hw - .006), E[1] + .092, cz - .022))
        out.append(tube(f'glasses_temple{sg}', [t0, hinge, (hinge + ear) / 2, ear, tip], r * .85, fm, rt, 8))
        pad = Vector((sg * .009, yl + .009, cz - h * .3))
        out.append(tube(f'glasses_pad{sg}', [Vector((cx - sg * w * .9, yl, cz - h * .1)), pad], r * .6, fm, rt, 6))
    br = [Vector((EL[0] + .002 - w * .98, yl, EL[2] + .001)), Vector((0, yl - .003, EL[2] + .006)), Vector((ER[0] - .002 + w * .98, yl, ER[2] + .001))]
    out.append(tube('glasses_bridge', br, r, fm, rt, 8))
    for o in out: _rig_to(o, arm, {'head': 1.0})
    return out

def fold_pass(ob, amp=.0025, seed=1, horiz=1.0, freq=(28, 60), regions=None):
    """irregular cloth wrinkles: a sum of soft ridges, mostly running round the body (horizontal), stronger where
    regions (callable P -> weight) say; displaced along the normals"""
    P = verts(ob); N = vnormals(ob); rng = np.random.default_rng(seed); d = np.zeros(len(P))
    for k in range(10):
        f = rng.uniform(*freq); ph = rng.uniform(0, 6.3)
        v = rng.normal(size=3); v[2] = abs(v[2]) * (1 + 3 * horiz); v[:2] *= .6; v /= np.linalg.norm(v)
        warp = .02 * np.sin(P @ rng.normal(size=3) * 18 + ph)
        r = np.sin((P @ v + warp) * f + ph)
        d += (1 - np.abs(r)) ** 3 - .25
    d /= 10
    env = .6 + .4 * np.sin(P @ rng.normal(size=3) * 9)
    w = regions(P) if regions else 1.0
    D = N * (amp * d * env * w)[:, None]
    D = laplace(D, edges(ob), np.ones(len(P)), 2)
    set_verts(ob, P + D)

def tail_blend(tail, jacket, hem, rt=None, col=None):
    """hide the seam between a jacket and its separate skirt part: round the body, the tail's top is brought just
    inside the jacket's hem radius and eases back to its own drape over the next 7 cm, so the jacket overlaps it"""
    Pj = verts(jacket); P = verts(tail)
    cy = float(np.median(P[:, 1]))
    nb = 72; edges_ = np.linspace(-math.pi, math.pi, nb + 1)
    band = Pj[np.abs(Pj[:, 2] - (hem + .012)) < .01]
    if len(band) < 20: return
    aj = np.arctan2(band[:, 0], -(band[:, 1] - cy)); rj = np.hypot(band[:, 0], band[:, 1] - cy)
    R = np.full(nb, np.nan)
    for k in range(nb):
        m = (aj >= edges_[k]) & (aj < edges_[k + 1])
        if m.any(): R[k] = rj[m].max()
    ok = ~np.isnan(R)
    if ok.sum() < 6: return
    R = np.interp(np.arange(nb), np.where(ok)[0], R[ok], period=nb)
    for _ in range(3): R = (np.roll(R, 1) + 2 * R + np.roll(R, -1)) / 4
    at = np.arctan2(P[:, 0], -(P[:, 1] - cy)); rr_ = np.hypot(P[:, 0], P[:, 1] - cy) + 1e-9
    rtar = np.interp(at, (edges_[:-1] + edges_[1:]) / 2, R, period=2 * math.pi) - .003
    w = sm(hem - .07, hem - .005, P[:, 2])
    rn = rr_ * (1 - w) + rtar * w
    P[:, 0] *= rn / rr_; P[:, 1] = cy + (P[:, 1] - cy) * rn / rr_
    set_verts(tail, P)
    # a clean turned hem round the jacket's bottom edge (covers the cut edge and the join)
    th = (edges_[:-1] + edges_[1:]) / 2
    zs = [hem - .004, hem + .003, hem + .012, hem + .022]; off = [.0007, .0011, .0009, .0002]
    bm = bmesh.new(); rows = []
    for zz, oo in zip(zs, off):
        rows.append([bm.verts.new((math.sin(a) * (R[k] + oo), cy - math.cos(a) * (R[k] + oo), zz)) for k, a in enumerate(th)])
    for r in range(len(rows) - 1):
        for k in range(nb):
            k2 = (k + 1) % nb; bm.faces.new((rows[r][k], rows[r][k2], rows[r + 1][k2], rows[r + 1][k]))
    m = jacket.data.materials[0]
    band = from_bm('jacket_hemband', bm, m, rt); shade(band, True, 60); solidify(band, .0016, 1); apply_mod_(band)
    if col is not None: P2.set_vcol(band, np.tile(np.array(col, float), (len(band.data.vertices), 1)))
    return band

def heather_textures(kind, prefix='hqv2'):
    """the woven fabric set with yarn-level colour variation (heather / slub), wash mottling and a crinkle normal, so
    garments stop reading as a uniform rubbery surface"""
    from PIL import Image
    import pbrgen
    col, rgh, nrm = f'hq23_{kind}_col.jpg', f'hq23_{kind}_rgh.jpg', f'hq23_{kind}_nrm.jpg'
    oc, orr, on = f'{prefix}_{kind}_col.jpg', f'{prefix}_{kind}_rgh.jpg', f'{prefix}_{kind}_nrm.jpg'
    if os.path.exists(os.path.join(TEX, on)): return oc, orr, on
    rng = np.random.default_rng(77); n = 1024
    C = np.asarray(Image.open(os.path.join(TEX, col))).astype(float) / 255
    R = np.asarray(Image.open(os.path.join(TEX, rgh))).astype(float) / 255
    Nn = np.asarray(Image.open(os.path.join(TEX, nrm))).astype(float) / 255
    def z(a): return (a - a.mean()) / (a.std() + 1e-9)
    slub = z(pbrgen.fbm(n, rng, 90, 3, .5, (1.0, 6.0))); mott = z(pbrgen.fbm(n, rng, 3, 4, .6)); fib = z(rng.random((n, n)))
    lum = 1 + .03 * slub + .02 * mott + .012 * fib
    Image.fromarray((np.clip(C * lum[:, :, None], 0, 1) * 255).astype(np.uint8)).save(os.path.join(TEX, oc), quality=92)
    Image.fromarray((np.clip(R + .04 * z(pbrgen.fbm(n, rng, 20, 3, .5))[:, :, None] * .5, 0, 1) * 255).astype(np.uint8)).save(os.path.join(TEX, orr), quality=92)
    crk = pbrgen.fbm(n, rng, 6, 4, .55, (1.0, 2.5))
    cn = pbrgen.normal_from(crk * 1.0, 6.0)
    nn = (Nn - .5) * 2; cc = (np.clip(cn, 0, 1) - .5) * 2
    o = nn + cc * np.array([1, 1, 0]); o[:, :, 2] = nn[:, :, 2]; o /= np.linalg.norm(o, axis=2, keepdims=True) + 1e-9
    Image.fromarray((np.clip(o * .5 + .5, 0, 1) * 255).astype(np.uint8)).save(os.path.join(TEX, on), quality=92)
    return oc, orr, on

def rib_collar(rt, shirt, col, h=.015, name='neck_rib'):
    """knit rib band round a crew neckline: hides a ragged cut edge and gives the neckline its real thickness"""
    P = verts(shirt); up = P[P[:, 2] > 1.36]
    if len(up) < 50: return None
    cy = float(np.median(up[np.abs(up[:, 0]) < .03, 1])) if (np.abs(up[:, 0]) < .03).any() else 0.0
    r_ = np.hypot(up[:, 0], up[:, 1] - cy); up = up[r_ < .11]
    ang = np.arctan2(up[:, 0], -(up[:, 1] - cy))
    th = np.linspace(-math.pi, math.pi, 97)[:-1]; base = []
    for t in th:
        d = np.abs((ang - t + math.pi) % (2 * math.pi) - math.pi); k = np.where(d < .07)[0]
        if len(k) == 0: k = np.argsort(d)[:3]
        rr = np.hypot(up[k, 0], up[k, 1] - cy); top = k[np.argsort(rr)[:3]]; base.append(up[top].mean(0))
    base = np.array(base)
    for _ in range(4): base = (np.roll(base, 1, 0) + 2 * base + np.roll(base, -1, 0)) / 4
    rows = []
    for dz, dr in ((-h * .8, .0008), (-h * .35, .0024), (h * .15, .0026), (h * .55, .0008), (h * .75, -.0025), (h * .7, -.0045)):
        R = []
        for p in base:
            rad = np.array([p[0], p[1] - cy, 0]); rad /= np.linalg.norm(rad) + 1e-9
            R.append(p + rad * dr + np.array([0, 0, dz]))
        rows.append(R)
    bm = bmesh.new(); V_ = [[bm.verts.new(Vector(p)) for p in r] for r in rows]; n = len(th)
    for r in range(len(rows) - 1):
        for i in range(n):
            j = (i + 1) % n; bm.faces.new((V_[r][i], V_[r][j], V_[r + 1][j], V_[r + 1][i]))
    m = shirt.data.materials[0]
    ob = from_bm(name, bm, m, rt); shade(ob, True, 60); solidify(ob, .0015, 1); apply_mod_(ob)
    Q = verts(ob); a = np.arctan2(Q[:, 0], -(Q[:, 1] - cy))
    P2.set_vcol(ob, np.tile(np.array(col, float), (len(Q), 1)) * (.94 - .05 * (np.sin(a * 110) > .2))[:, None])
    return ob

# ---------------------------------------------------------------- pass 3: one-piece jacket / lab coat
def _ring_radius(P, cy, z, nb=96, tol=.006, keep=None):
    th = np.linspace(-math.pi, math.pi, nb + 1); c = (th[:-1] + th[1:]) / 2
    band = P[(np.abs(P[:, 2] - z) < tol) & (keep if keep is not None else True)]
    if len(band) < 10: return None, c
    a = np.arctan2(band[:, 0], -(band[:, 1] - cy)); r = np.hypot(band[:, 0], band[:, 1] - cy)
    R = np.full(nb, np.nan)
    for k in range(nb):
        m = (a >= th[k]) & (a < th[k + 1])
        if m.any(): R[k] = r[m].max()
    ok = ~np.isnan(R)
    if ok.sum() < 8: return None, c
    R = np.interp(np.arange(nb), np.where(ok)[0], R[ok], period=nb)
    for _ in range(2): R = (np.roll(R, 1) + 2 * R + np.roll(R, -1)) / 4
    return R, c

def _uv_density(ob):
    me = ob.data
    if not me.uv_layers: return .4
    uv = me.uv_layers[0].data; P = verts(ob); r = []
    polys = list(me.polygons); step = max(1, len(polys) // 400)
    for p in polys[::step]:
        li = list(p.loop_indices); vi = list(p.vertices)
        for a in range(len(li)):
            b = (a + 1) % len(li)
            d3 = np.linalg.norm(P[vi[a]] - P[vi[b]]); d2 = np.linalg.norm(np.array(uv[li[a]].uv) - np.array(uv[li[b]].uv))
            if d3 > 1e-5: r.append(d2 / d3)
    return float(np.median(r)) if r else .4

def jacket_skirt(rt, jacket, tail, hem, col, cutaway=0.0, zb=None, name='jacket_skirt', z_cut=None, coat=False):
    """replace the separate tail with a skirt that continues the jacket: it starts tucked just inside the jacket a few
    cm above the hem, comes out flush (half a millimetre), and hangs from there over the hips and seat (the old
    tail's envelope sets the minimum girth). The two front edges meet at the centre line; cutaway > 0 curves them
    apart below z_cut (suit). Same UV density and vertex colour as the jacket, so the cloth reads as one piece;
    weights come from the jacket at the top and the old tail lower down"""
    Pj = verts(jacket); Pt = verts(tail)
    torso = group_w(jacket, ('upper_arm', 'forearm', 'hand', 'f_', 'shoulder')) < .05
    cy = float(np.median(Pt[:, 1])); zb = zb if zb is not None else float(Pt[:, 2].min()) + .003
    nb = 96; z_top = hem + .03
    # the jacket's lower body hangs straight from the chest toward the hips instead of nipping into the waist, so
    # there is no crease where it meets the skirt: per angle, a straight line from z1 down to the hip girth at z2
    z1, z2 = hem + .14, hem - .06
    Rtop, th0 = _ring_radius(Pj, cy, z1, keep=torso); Rhip, _ = _ring_radius(Pt, cy, z2, tol=.01)
    if Rtop is not None and Rhip is not None:
        Rhip = Rhip - .006
        a_ = np.arctan2(Pj[:, 0], -(Pj[:, 1] - cy)); r_ = np.hypot(Pj[:, 0], Pj[:, 1] - cy) + 1e-9
        rt_ = np.interp(a_, th0, Rtop, period=2 * math.pi); rh_ = np.interp(a_, th0, Rhip, period=2 * math.pi)
        t_ = np.clip((z1 - Pj[:, 2]) / (z1 - z2), 0, 1)
        line = rt_ + (rh_ - rt_) * t_
        w_ = sm(z1, z1 - .05, Pj[:, 2]) * (Pj[:, 2] > hem - .01) * torso
        Nj = vnormals(jacket); radial = np.stack([np.sin(a_), -np.cos(a_), np.zeros(len(a_))], 1)
        outer = np.sum(Nj * radial, 1) > 0
        delta = np.where(outer, np.clip(line - r_, 0, None) * w_, 0.0)
        oi = np.where(outer)[0]
        if len(oi):
            kd = KDTree(len(oi))
            for k_, i_ in enumerate(oi): kd.insert(Vector(Pj[i_]), k_)
            kd.balance()
            for i_ in np.where(~outer & (w_ > 0))[0]: delta[i_] = delta[oi[kd.find(Vector(Pj[i_]))[1]]]
        rn = r_ + delta
        Pj[:, 0] *= rn / r_; Pj[:, 1] = cy + (Pj[:, 1] - cy) * rn / r_
        set_verts(jacket, Pj); Pj = verts(jacket)
    z_top = hem + .1
    zs = list(np.linspace(z_top, hem - .005, 16)) + list(np.linspace(hem - .015, zb, 26))
    R0, th = _ring_radius(Pj, cy, hem + .012, keep=torso)
    rows = []; prev = None
    for i_, zz in enumerate(zs):
        Rj, _ = _ring_radius(Pj, cy, zz, keep=torso) if zz > hem + .004 else (None, th)
        Rt, _ = _ring_radius(Pt, cy, zz, tol=.008)
        if Rj is not None: R = Rj + (-.004 + .0066 * min(i_ / 10, 1) ** 1.3)
        else:
            base = R0 + .0026
            tgt = np.maximum(base, Rt - .006) if Rt is not None else base.copy()
            R = base + (tgt - base) * sm(hem, hem - .09, zz)
        if prev is not None and i_ > 1: R = np.maximum(R, prev - .001)
        rows.append(R); prev = R
    rows = np.array(rows)
    for _ in range(4): rows[2:-1] = (rows[1:-2] + 2 * rows[2:-1] + rows[3:]) / 4
    for _ in range(3): rows[1:] = (np.roll(rows[1:], 1, 1) + 2 * rows[1:] + np.roll(rows[1:], -1, 1)) / 4
    # jacket colour per angle near the hem (keeps its baked shading)
    ca = jacket.data.color_attributes.get('Col')
    jc = None
    if ca is not None and ca.domain == 'POINT':
        cc = np.zeros(len(Pj) * 4); ca.data.foreach_get('color', cc); cc = cc.reshape(-1, 4)[:, :3]
        sel = np.abs(Pj[:, 2] - (hem + .02)) < .012
        if sel.sum() > 20:
            aj = np.arctan2(Pj[sel, 0], -(Pj[sel, 1] - cy)); jc = (aj, cc[sel])
    dens = _uv_density(jacket)
    a0z = []
    for zz in zs:
        zc = z_cut if z_cut is not None else hem + .02
        u = np.clip((zc - zz) / max(zc - zb, 1e-6), 0, 1) if cutaway > 0 else 0.0
        a0z.append(.006 + cutaway * u ** 1.4)
    bm = bmesh.new(); uvl = bm.loops.layers.uv.verify(); V_ = []; UV = []
    nk = nb + 1
    for i_, zz in enumerate(zs):
        al = np.linspace(a0z[i_], 2 * math.pi - a0z[i_], nk)
        aw = (al + math.pi) % (2 * math.pi) - math.pi
        R = np.interp(aw, th, rows[i_], period=2 * math.pi)
        V_.append([bm.verts.new((math.sin(a) * r, cy - math.cos(a) * r, zz)) for a, r in zip(aw, R)])
        arc = np.concatenate([[0], np.cumsum(np.hypot(np.diff(np.sin(aw) * R), np.diff(np.cos(aw) * R)))])
        UV.append([(.1 + arc[k] * dens, .2 + zz * dens) for k in range(nk)])
    for i_ in range(len(zs) - 1):
        for k in range(nk - 1):
            f = bm.faces.new((V_[i_][k], V_[i_][k + 1], V_[i_ + 1][k + 1], V_[i_ + 1][k]))
            for l, (ii, kk) in zip(f.loops, ((i_, k), (i_, k + 1), (i_ + 1, k + 1), (i_ + 1, k))): l[uvl].uv = UV[ii][kk]
    sk = from_bm(name, bm, jacket.data.materials[0], rt); shade(sk, True, 60)
    if jacket.data.uv_layers: sk.data.uv_layers[0].name = jacket.data.uv_layers[0].name
    solidify(sk, .0022, -1); apply_mod_(sk)
    Q = verts(sk)
    if jc is not None:
        aq = np.arctan2(Q[:, 0], -(Q[:, 1] - cy)); order = np.argsort(jc[0])
        C = np.stack([np.interp(aq, jc[0][order], jc[1][order, c], period=2 * math.pi) for c in range(3)], 1)
        for _ in range(1): pass
        P2.set_vcol(sk, C)
    else:
        P2.set_vcol(sk, np.tile(np.array(col, float), (len(Q), 1)))
    skin_from([sk], [jacket, tail])
    bpy.data.objects.remove(tail)
    # the jacket's own bottom edge goes in under the skirt, so nothing stacks on it
    w = sm(hem + .022, hem + .008, Pj[:, 2]) * torso
    a_ = np.arctan2(Pj[:, 0], -(Pj[:, 1] - cy)); d = np.stack([np.sin(a_), -np.cos(a_), np.zeros(len(a_))], 1)
    set_verts(jacket, Pj - d * (.004 * w)[:, None])
    return sk

def lapels(rt, jacket, col, z_bot=1.12, notch=1.355, w_max=.068, name='lapel'):
    """notched lapels laid along both edges of the jacket's V opening, rolled a little off the chest, with an edge
    stitch; returns the objects (skin them from the jacket)"""
    P = verts(jacket); bv = bvh_of(jacket)
    front = P[(P[:, 1] < np.median(P[:, 1])) & (P[:, 2] > z_bot - .01) & (P[:, 2] < 1.47)]
    out = []
    m = P2.use_vcol(mat('HQ_Lapel', 0xffffff, 0, .55, ntex='hq23_fabric_twill_nrm.jpg', nstr=.6))
    for sg in (1, -1):
        zs = np.linspace(z_bot, 1.455, 34); edge = []
        for zz in zs:
            k = front[(np.abs(front[:, 2] - zz) < .006) & (front[:, 0] * sg > 0)]
            edge.append(np.abs(k[:, 0]).min() if len(k) else np.nan)
        edge = np.array(edge); ok = ~np.isnan(edge)
        if ok.sum() < 6: continue
        edge = np.interp(zs, zs[ok], edge[ok])
        for _ in range(3): edge[1:-1] = (edge[:-2] + 2 * edge[1:-1] + edge[2:]) / 4
        bm = bmesh.new(); grid = []
        for i, zz in enumerate(zs):
            u = (zz - z_bot) / (notch - z_bot)
            if zz <= notch: w = .012 + (w_max - .012) * min(u, 1) ** .75
            elif zz <= notch + .012: w = .03                                  # the notch
            else: w = .036 - .016 * (zz - notch - .012) / (1.455 - notch - .012)
            row = []
            for j in range(5):
                xx = sg * (edge[i] + w * j / 4 - .002)
                h = bv.ray_cast(Vector((xx, -.6, zz)), Vector((0, 1, 0)))
                yy = (h[0].y if h[0] is not None else front[:, 1].min()) - .0022 - .0035 * (j / 4) * (1 - j / 4) * 2
                row.append(bm.verts.new((xx, yy, zz)))
            grid.append(row)
        for i in range(len(zs) - 1):
            for j in range(4):
                if zs[i] > notch and zs[i] < notch + .012 and j >= 3: continue
                bm.faces.new((grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]))
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        ob = from_bm(f'{name}{sg}', bm, m, rt); shade(ob, True, 50); solidify(ob, .0022, 1); apply_mod_(ob)
        Q = verts(ob); ed = np.interp(Q[:, 2], zs, edge)
        st = (np.abs(np.abs(Q[:, 0]) - ed - .004) < .0012).astype(float)
        P2.set_vcol(ob, np.tile(np.array(col, float) * .93, (len(Q), 1)) * (1 - .25 * st)[:, None])
        out.append(ob)
    return out

def place_buttons(rt, surfs, zs, col=0x1e1a16, r=.0085, x=0.0, name='jbutton'):
    """sew-through buttons laid on the outermost of surfs at the front centre line"""
    from kit import cyl
    bvs = [bvh_of(o) for o in surfs]; out = []
    m = mat('HQ_Button2', col, 0, .35, coat=.5)
    for k, zz in enumerate(zs):
        best = None
        for bv in bvs:
            h = bv.ray_cast(Vector((x, -.6, zz)), Vector((0, 1, 0)))
            if h[0] is not None and (best is None or h[3] < best[3]): best = h
        if best is None: continue
        b = cyl(f'{name}{k}', r, .0035, (x, best[0].y - .0022, zz), m, rt, 18, rot=(math.pi / 2, 0, 0)); out.append(b)
    return out

def remove_objects(prefix):
    for o in [o for o in bpy.data.objects if o.name.startswith(prefix)]: bpy.data.objects.remove(o)

def stitch_vcol(ob, col):
    """jacket colour with a darker top-stitch line 3 mm in from the patch's outline"""
    P = verts(ob); lo, hi = P.min(0), P.max(0)
    dx = np.minimum(P[:, 0] - lo[0], hi[0] - P[:, 0]); dz = np.minimum(P[:, 2] - lo[2], hi[2] - P[:, 2])
    d = np.minimum(dx, dz)
    st = np.exp(-((d - .003) / .0009) ** 2)
    P2.set_vcol(ob, np.tile(np.array(col, float) * .97, (len(P), 1)) * (1 - .35 * st)[:, None])

def front_edge(rt, surfs, col, z_top=1.125, z_bot=.89, x0=.004, w=.0022, name='front_edge'):
    """the closing edge of a jacket / coat: a fine darker edge with a top-stitch running from the bottom of the lapel
    down the centre front to the hem (one front lies over the other, so it sits just off the centre)"""
    bvs = [bvh_of(o) for o in surfs]
    zs = np.linspace(z_top, z_bot, 60); bm = bmesh.new(); rows = []
    for zz in zs:
        row = []
        for xx in (x0 - w, x0, x0 + w * 2.2):
            best = None
            for bv in bvs:
                h = bv.ray_cast(Vector((xx, -.6, zz)), Vector((0, 1, 0)))
                if h[0] is not None and (best is None or h[3] < best[3]): best = h
            if best is None: row = None; break
            row.append(bm.verts.new(Vector(np.array(best[0]) + np.array(best[1]) * .0007)))
        rows.append(row)
    for i in range(len(rows) - 1):
        if rows[i] is None or rows[i + 1] is None: continue
        for j in range(2): bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    if not bm.verts: bm.free(); return None
    m = P2.use_vcol(mat('HQ_FrontEdge', 0xffffff, 0, .7))
    ob = from_bm(name, bm, m, rt); shade(ob, True, 30)
    P = verts(ob); c = np.where(P[:, 0] < x0 + w * .5, .45, .82)
    P2.set_vcol(ob, np.array(col, float)[None, :] * c[:, None])
    return ob

def trim_neck_flaps(shirt, z_max=1.5, r_max=.11):
    """drop the strips of a crew-neck / shirt shell that the collar fitting pulled up the sides of the neck
    (they showed as shirt-coloured scraps under the ears)"""
    P = verts(shirt)
    up = P[(P[:, 2] > 1.38) & (np.abs(P[:, 0]) < .03)]
    cy = float(np.median(up[:, 1])) if len(up) else 0.0
    bm = bmesh.new(); bm.from_mesh(shirt.data)
    kill = []
    for f in bm.faces:
        c = f.calc_center_median()
        if c.z > z_max and math.hypot(c.x, c.y - cy) < r_max: kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(shirt.data); bm.free(); shirt.data.update()
    return len(kill)
