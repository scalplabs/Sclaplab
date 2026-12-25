"""HQ human v2 parts: anatomical head, hair cards, brow/lash cards, nails, skin vertex colours, AO bake, weight smoothing."""
import math, os, random
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
import sdfmesh as S
from PIL import Image, ImageDraw, ImageFilter

PI = math.pi
def V(*a): return np.array(a, float)
def M_(p, s=1): p = np.array(p, float); p[0] *= s; return p
EYE = V(.0325, -.0735, 1.645); EYE_R = .0122

def groove(f, pts, r, k=.0015):
    for i in range(len(pts) - 1):
        f.sub(S.rcone(np.asarray(pts[i], float), np.asarray(pts[i + 1], float), r, r), k)

# ================================================================ head
def head_field():
    f = S.Field()
    # neck (goes down inside the collar)
    f.add(S.rcone(V(0, .018, 1.415), V(0, .006, 1.55), .063, .056), .02)
        # skull: vault, occiput (full back of head), parietal width, temples
    f.add(S.ellipsoid(V(0, .016, 1.67), (.0755, .099, .092)), .02)
    f.add(S.ellipsoid(V(0, .058, 1.655), (.066, .058, .075)), .03)
    f.add(S.ellipsoid(V(0, .03, 1.715), (.07, .075, .05)), .03)
    for s in (1, -1): f.sub(S.ellipsoid(M_((.077, -.045, 1.664), s), (.012, .02, .018)), .012)      # temple hollow
    # forehead + brow ridge + glabella
    f.add(S.ellipsoid(V(0, -.05, 1.69), (.066, .048, .05)), .02)
    for s in (1, -1):
        f.add(S.rcone(M_((.008, -.094, 1.664), s), M_((.05, -.083, 1.668), s), .0085, .0065), .01)
    f.add(S.ellipsoid(V(0, -.093, 1.661), (.012, .008, .01)), .008)
    # face mass, cheekbones, cheeks, jaw
    f.add(S.ellipsoid(V(0, -.04, 1.61), (.063, .06, .058)), .03)
    f.add(S.ellipsoid(V(0, -.054, 1.571), (.043, .048, .034)), .025)
    for s in (1, -1):
        f.add(S.rcone(M_((.062, -.022, 1.627), s), M_((.045, -.066, 1.625), s), .0115, .0125), .016)   # zygomatic arch + cheekbone
        f.add(S.ellipsoid(M_((.039, -.075, 1.6), s), (.016, .012, .015)), .016)                       # malar fat
        f.add(S.rcone(M_((.058, .004, 1.61), s), M_((.051, -.008, 1.568), s), .011, .0115), .014)     # ramus
        f.add(S.rcone(M_((.051, -.008, 1.568), s), M_((.017, -.079, 1.537), s), .0105, .0095), .012)    # mandible body
        f.add(S.rcone(M_((.05, -.004, 1.598), s), M_((.013, -.044, 1.452), s), .0105, .0085), .016)  # sternocleidomastoid
    f.add(S.ellipsoid(V(0, -.0875, 1.539), (.0175, .013, .0155)), .012)                              # chin pad
    f.add(S.ellipsoid(V(0, -.043, 1.502), (.008, .008, .012)), .012)                                  # larynx
    # eye sockets + lids
    for s in (1, -1):
        f.sub(S.ellipsoid(M_(EYE + V(0, -.011, .0005), s), (.0168, .0145, .0128)), .004)
        c = M_(EYE, s)
        def lid(P, c=c):                                     # lower lid shell
            q = P - c; r = np.linalg.norm(q, axis=1)
            d = np.abs(r - (EYE_R + .0013)) - .001
            d = np.maximum(d, q[:, 2] + .0054)
            return np.maximum(d, q[:, 1] + .002)
        f.add((lid, (c - .02, c + .02)), .0018)
        def lidu(P, c=c):                                    # upper lid skin above the moving lid
            q = P - c; r = np.linalg.norm(q, axis=1)
            d = np.abs(r - (EYE_R + .0028)) - .0011
            d = np.maximum(d, -(q[:, 2] - .0092))
            return np.maximum(d, q[:, 1] + .003)
        f.add((lidu, (c - .02, c + .02)), .0025)
        # eyelid crease, under-eye (tear trough) and orbital rim softness
        groove(f, [M_(EYE + V(-.012, -.009, .0105), s), M_(EYE + V(-.003, -.0125, .0128), s), M_(EYE + V(.008, -.011, .012), s), M_(EYE + V(.0145, -.006, .0085), s)], .0009, .0012)
        f.add(S.ellipsoid(M_(EYE + V(.002, -.008, -.0128), s), (.012, .006, .0035)), .004)
    # nose: radix, dorsum, tip lobules, alae with creases, columella, nostrils
    f.add(S.chain([V(0, -.091, 1.654), V(0, -.1, 1.633), V(0, -.108, 1.612)], [.0055, .0062, .0072]), .007)
    for s in (1, -1):
        f.add(S.ellipsoid(M_((.0045, -.1115, 1.6005), s), (.0072, .0078, .0074)), .004)
        f.add(S.ellipsoid(M_((.0122, -.1005, 1.5945), s), (.0068, .0078, .0062), (0, 0, s * .35)), .004)
        groove(f, [M_((.0175, -.1035, 1.6), s), M_((.0192, -.099, 1.594), s), M_((.0175, -.096, 1.588), s)], .0008, .0012)
        f.sub(S.ellipsoid(M_((.0066, -.1065, 1.5885), s), (.0034, .0044, .0022), (0, 0, s * .35)), .0012)
    f.add(S.ellipsoid(V(0, -.1085, 1.5915), (.0032, .0055, .004)), .003)                              # columella
    # philtrum columns + upper lip with cupid's bow, lower lip, corners, sulcus
    for s in (1, -1):
        f.add(S.rcone(M_((.0042, -.1025, 1.5875), s), M_((.0052, -.1005, 1.5775), s), .0019, .0021), .003)
    f.add(S.ellipsoid(V(0, -.0962, 1.5745), (.0192, .0064, .0042)), .0035)
    for s in (1, -1): f.add(S.ellipsoid(M_((.0055, -.1012, 1.5752), s), (.0062, .0028, .0034)), .0025)
    f.add(S.ellipsoid(V(0, -.0985, 1.5728), (.0036, .0032, .0028)), .0025)                           # tubercle
    f.add(S.ellipsoid(V(0, -.0958, 1.5612), (.017, .007, .0054)), .0035)
    for s in (1, -1): f.add(S.ellipsoid(M_((.0068, -.1005, 1.5605), s), (.0068, .0035, .004)), .0025)
    f.sub(S.ellipsoid(V(0, -.1015, 1.5678), (.0205, .0125, .0014)), .0011)                            # mouth line
    for s in (1, -1):
        f.sub(S.sphere(M_((.0215, -.0925, 1.5678), s), .0024), .0018)                                 # corners
    groove(f, [V(-.012, -.0985, 1.5515), V(0, -.0995, 1.5505), V(.012, -.0985, 1.5515)], .0011, .005)  # mentolabial sulcus
    # ears: shell, helix rim, antihelix, concha, tragus, lobe
    for s in (1, -1):
        e = M_((.0765, .012, 1.626), s)
        f.add(S.ellipsoid(e, (.0072, .019, .029), (0, s * .2, s * -.1)), .005)
        hel = [M_((.079, -.004, 1.638), s), M_((.082, .004, 1.654), s), M_((.083, .02, 1.655), s), M_((.083, .03, 1.64), s), M_((.082, .03, 1.62), s), M_((.08, .022, 1.602), s)]
        f.add(S.chain(hel, [.0026, .003, .0032, .0032, .003, .0028]), .003)
        f.add(S.chain([M_((.0835, .0, 1.642), s), M_((.0845, .014, 1.645), s), M_((.0845, .02, 1.63), s), M_((.083, .016, 1.612), s)], [.0018, .002, .002, .0018]), .002)
        f.sub(S.ellipsoid(M_((.0835, .01, 1.62), s), (.0042, .0085, .0095)), .0025)
        f.add(S.ellipsoid(M_((.078, -.0035, 1.619), s), (.0035, .0035, .0045)), .002)
        f.add(S.ellipsoid(M_((.0785, .006, 1.598), s), (.0055, .0075, .0085)), .004)
    return f

def is_lip_w(P):
    """smooth lip weight 0..1 per point (N,3)"""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    u = (x / .021) ** 2 + ((z - 1.5745) / .0062) ** 2
    l = (x / .0185) ** 2 + ((z - 1.5612) / .0072) ** 2
    w = np.clip(1.2 - np.minimum(u, l), 0, 1) ** .6
    return w * (y < -.088)

# ================================================================ hair cards
def _png(name, size, fn):
    from kit import TEX
    p = os.path.join(TEX, name)
    if not os.path.exists(p):
        im = Image.new('RGBA', size, (0, 0, 0, 0)); fn(im); im.save(p)
    return name

def _strands(im, seed=1, dens=90):
    W, H = im.size; d = ImageDraw.Draw(im); r = random.Random(seed)
    for k in range(dens):
        x = r.uniform(4, W - 4); L = r.uniform(.65, 1.0) * H; w = r.choice((2, 2, 3, 4))
        c = r.uniform(.6, 1.4)
        col = (int(34 * c), int(25 * c), int(19 * c))
        x2 = x + r.uniform(-10, 10)
        for t in range(0, int(L), 3):
            a = 255 if t < L * .7 else int(255 * (1 - (t - L * .7) / (L * .3)))
            xx = x + (x2 - x) * t / L
            d.line([(xx, H - t), (xx, H - t - 3)], fill=col + (a,), width=w)
    return im

def hair_card_tex():
    return _png('hq_hair_card.png', (256, 512), lambda im: _strands(im, 1, 110))

def M_card(name, fn, color=0xffffff, rough=.5):
    from kit import mat, TEX
    m = mat(name, color, 0, rough, tex=fn, tex_alpha=True, double=True)
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    img = [n for n in nt.nodes if n.type == 'TEX_IMAGE'][0]
    rd = nt.nodes.new('ShaderNodeMath'); rd.operation = 'ROUND'
    nt.links.new(img.outputs['Alpha'], rd.inputs[0]); nt.links.new(rd.outputs[0], b.inputs['Alpha'])
    m.surface_render_method = 'DITHERED'
    return m

_BVH = [None]
def scalp_surface(p):
    """nearest point + normal on the hair cap mesh (set by hair_cards)"""
    loc, nrm, i, d = _BVH[0].find_nearest(Vector(p))
    n = np.array(nrm); return np.array(loc), n / np.linalg.norm(n)

def hairline_h(x, y):
    h = 1.684 - .95 * np.clip(y + .08, 0, None) + .012 * np.clip((x - .025) / .03, 0, 1) * np.exp(-((y + .075) / .02) ** 2)
    side = np.clip((x - .05) / .02, 0, 1)
    h = h + side * (.082 * np.exp(-((y - .016) / .034) ** 2) - .028 * np.exp(-((y + .03) / .009) ** 2))
    return h - .5 * np.clip(x - .05, 0, None) * np.exp(-((y + .06) / .02) ** 2)

def hair_cap_field(off=.0045):
    f = S.Field()
    f.add(S.ellipsoid(V(0, .016, 1.67), (.0755 + off, .099 + off, .092 + off)), .02)
    f.add(S.ellipsoid(V(0, .058, 1.655), (.066 + off, .058 + off, .075 + off)), .03)
    f.add(S.ellipsoid(V(0, .03, 1.715), (.07 + off, .075 + off, .05 + off)), .03)
    f.add(S.ellipsoid(V(0, -.05, 1.69), (.066 + off, .048 + off, .05 + off)), .02)
    def cut(Pp): return -(Pp[:, 2] - hairline_h(np.abs(Pp[:, 0]), Pp[:, 1]) - .016 * np.clip((-.04 - Pp[:, 1]) / .03, 0, 1))
    f.inter((cut, None), .004)
    return f

def hair_cards(rt, m, cap, n=1700, seed=5):
    """flat-lying hair cards combed from the crown: forward fringe over the forehead, down at the sides and back"""
    from mathutils.bvhtree import BVHTree
    _BVH[0] = BVHTree.FromObject(cap, bpy.context.evaluated_depsgraph_get())
    rnd = random.Random(seed)
    crown = np.array([.012, .06, 1.765])
    bm = bmesh.new(); uvl = bm.loops.layers.uv.verify()
    def hairline_ok(p):
        return p[2] > float(hairline_h(np.array([abs(p[0])]), np.array([p[1]]))[0]) + .002
    made = 0; tries = 0
    while made < n and tries < n * 6:
        tries += 1
        # sample a root on the hair cap
        u = rnd.uniform(-1, 1); a = rnd.uniform(0, 2 * PI)
        dirv = np.array([math.sqrt(1 - u * u) * math.cos(a), math.sqrt(1 - u * u) * math.sin(a), abs(u) * .9 + .1])
        root, nr = scalp_surface(np.array([0, .02, 1.665]) + dirv * .2)
        if not hairline_ok(root): continue
        # flow direction: away from the crown along the surface, the top combed forward and a little to the left
        fl = root - crown
        if root[2] > 1.715 and root[1] < .07: fl = fl + np.array([.05 + .3 * max(-root[0], 0), -.045, 0])   # swept to the left side
        if root[1] < -.035 and root[2] > 1.7: fl = np.array([.85, -.55, -.1])                                   # fringe sweeps sideways
        fl = fl - (fl @ nr) * nr; fl = fl / (np.linalg.norm(fl) + 1e-9)
        top = root[2] > 1.715
        L = rnd.uniform(.045, .07) if top else rnd.uniform(.018, .032)
        if root[1] < -.03 and top: L = rnd.uniform(.045, .065)
        w = rnd.uniform(.009, .014); segs = 6
        pts = []; p = root.copy(); off0 = .0015 + rnd.uniform(0, .004)
        for i in range(segs + 1):
            t = i / segs
            sp, sn = scalp_surface(p)
            pts.append((sp + sn * ((off0 + .004 * t + .0015 * math.sin(t * 3)) * (1 if top else .45)), sn))
            step = fl * (L / segs)
            p = sp + step
            if p[1] < -.09 and p[2] < 1.705: fl = fl + np.array([0, 0, -.25]); fl = fl / np.linalg.norm(fl)   # fringe tips fall a little
        vs = []
        for i, (pp, sn) in enumerate(pts):
            tan = (pts[min(i + 1, segs)][0] - pts[max(i - 1, 0)][0]); tan /= (np.linalg.norm(tan) + 1e-9)
            side = np.cross(sn, tan); side /= (np.linalg.norm(side) + 1e-9)
            ww = w * (1 - .55 * i / segs)
            vs.append((bm.verts.new(Vector(pp - side * ww / 2)), bm.verts.new(Vector(pp + side * ww / 2))))
        u0 = rnd.choice((0, .5))
        for i in range(segs):
            fc = bm.faces.new((vs[i][0], vs[i][1], vs[i + 1][1], vs[i + 1][0]))
            for l, uv in zip(fc.loops, ((u0, i / segs), (u0 + .5, i / segs), (u0 + .5, (i + 1) / segs), (u0, (i + 1) / segs))): l[uvl].uv = uv
        made += 1
    from kit import from_bm, shade
    ob = from_bm('hair_cards', bm, m, rt); shade(ob, True, 0)
    return ob

def brow_cards(rt, m, head, n=52, w=.0032):
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get(); bvh = BVHTree.FromObject(head, dg)
    bm = bmesh.new(); uvl = bm.loops.layers.uv.verify(); rnd = random.Random(3)
    for s in (1, -1):
        for k in range(n):
            t = rnd.uniform(0, 1)
            x = .011 + .047 * t
            z = 1.6665 + .0058 * math.sin(PI * min(t * 1.2, 1)) - .0025 * t + rnd.uniform(-.0022, .0022) * (1 - .6 * t)
            hit = bvh.ray_cast(Vector((s * x, -.2, z)), Vector((0, 1, 0)))
            if hit[0] is None: continue
            root = np.array(hit[0]); nrm = np.array(hit[1]); nrm /= np.linalg.norm(nrm)
            ang = math.radians(75 - 70 * min(t / .3, 1)) if t < .3 else math.radians(8 - 12 * t)
            d = np.array([s * math.cos(ang), 0, math.sin(ang)]); d = d - (d @ nrm) * nrm; d /= np.linalg.norm(d)
            L = .0075 + .0035 * (1 - t)
            side = np.cross(nrm, d); side /= np.linalg.norm(side)
            r0 = root + nrm * .0004
            pts = (r0 - side * w / 2, r0 + side * w / 2, r0 + side * w / 2 + d * L + nrm * .0006, r0 - side * w / 2 + d * L + nrm * .0006)
            vs = [bm.verts.new(Vector(p)) for p in pts]
            fc = bm.faces.new(vs)
            for l, uv in zip(fc.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uvl].uv = uv
    from kit import from_bm, shade
    ob = from_bm('brows', bm, m, rt); shade(ob, False, 0); return ob

def lash_strip(rt, m, s, R, th1, c):
    """upper lash card around the moving lid rim"""
    bm = bmesh.new(); uvl = bm.loops.layers.uv.verify(); seg = 16
    rr = R * math.sin(th1); zc = R * math.cos(th1)
    vs = []
    for j in range(seg + 1):
        ph = PI * (1.15 + .7 * j / seg)                       # front arc (facing -y)
        p0 = Vector((rr * math.cos(ph), rr * math.sin(ph), zc))
        out = Vector((math.cos(ph), math.sin(ph), 0)) * .0035 + Vector((0, 0, .0022))
        vs.append((bm.verts.new(c + p0), bm.verts.new(c + p0 + out)))
    for j in range(seg):
        fc = bm.faces.new((vs[j][0], vs[j + 1][0], vs[j + 1][1], vs[j][1]))
        for l, uv in zip(fc.loops, ((j / seg, 0), ((j + 1) / seg, 0), ((j + 1) / seg, 1), (j / seg, 1))): l[uvl].uv = uv
    from kit import from_bm, shade
    ob = from_bm(f'lashes_{"L" if s > 0 else "R"}', bm, m, rt); shade(ob, True, 0); return ob

def lash_tex():
    def fn(im):
        W, H = im.size; d = ImageDraw.Draw(im); r = random.Random(9)
        for k in range(120):
            x = r.uniform(0, W); L = r.uniform(.5, 1) * H
            d.line([(x, H), (x + r.uniform(-6, 6), H - L)], fill=(14, 10, 8, 255), width=2)
    return _png('hq_lash.png', (512, 64), fn)

def brow_tex():
    def fn(im):
        W, H = im.size; d = ImageDraw.Draw(im); r = random.Random(4)
        for k in range(40):
            x = r.uniform(W * .2, W * .8)
            d.line([(x, 0), (x + r.uniform(-8, 8), H * r.uniform(.6, 1))], fill=(26, 19, 14, 255), width=3)
    return _png('hq_brow.png', (64, 128), fn)

# ================================================================ skin colour (vertex colours)
def set_vcol(ob, cols, name='Col'):
    me = ob.data
    if name in me.color_attributes: me.color_attributes.remove(me.color_attributes[name])
    ca = me.color_attributes.new(name, 'FLOAT_COLOR', 'POINT')
    flat = np.concatenate([cols, np.ones((len(cols), 1))], 1).astype(np.float32).ravel()
    ca.data.foreach_set('color', flat)
    me.color_attributes.active_color = ca
    return ca

def lin(c): c = np.asarray(c, float); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)

def g(P, c, r):
    d = (P - np.asarray(c)) / np.asarray(r); return np.exp(-np.einsum('ij,ij->i', d, d))

def skin_colors_head(P):
    base = lin(np.array([200, 146, 112]) / 255.)
    C = np.tile(base, (len(P), 1))
    red = lin(np.array([206, 128, 108]) / 255.); C = C * 1
    w = np.zeros(len(P))
    for s in (1, -1):
        w += .55 * g(P, (s * .046, -.075, 1.598), (.022, .02, .02))           # cheeks
        w += .45 * g(P, (s * .08, .012, 1.625), (.012, .025, .035))           # ears
    w += .5 * g(P, (0, -.115, 1.6), (.014, .012, .012))                         # nose tip
    w = np.clip(w, 0, 1)[:, None]; C = C * (1 - w * .6) + red * w * .6
    lipw = is_lip_w(P)[:, None]; lipc = lin(np.array([176, 92, 84]) / 255.); C = C * (1 - lipw) + lipc * lipw
    # under-eye and eyelid darkening, beard shadow, forehead warmth, neck slightly paler under jaw shadow
    dk = np.zeros(len(P))
    for s in (1, -1):
        dk += .28 * g(P, M_(EYE + V(.002, -.008, -.012), s), (.014, .01, .006)) + .2 * g(P, M_(EYE + V(0, -.012, .011), s), (.014, .008, .004))
    C *= (1 - np.clip(dk, 0, .35))[:, None]
    beard = np.clip((1.585 - P[:, 2]) / .03, 0, 1) * np.clip((-.02 - P[:, 1]) / .03, 0, 1) * np.clip((1 - np.abs(P[:, 0]) / .07), 0, 1)
    beard = beard * (1 - lipw[:, 0]) * np.clip((P[:, 2] - 1.505) / .02, 0, 1)
    bc = lin(np.array([150, 140, 140]) / 255.)
    C = C * (1 - .18 * beard[:, None]) + bc * .18 * beard[:, None]
    return C

def skin_colors_hand(P, side):
    base = lin(np.array([200, 146, 112]) / 255.); C = np.tile(base, (len(P), 1))
    return C

def bake_ao(obs, samples=24, dist=.08):
    """Cycles AO bake into a vertex colour attribute 'AO' on each object (rest pose)."""
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = samples
    sc.world = sc.world or bpy.data.worlds.new('w')
    sc.world.light_settings.distance = dist
    out = {}
    for ob in obs:
        me = ob.data
        if 'AO' in me.color_attributes: me.color_attributes.remove(me.color_attributes['AO'])
        ca = me.color_attributes.new('AO', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = ca
        for o in bpy.context.view_layer.objects: o.select_set(False)
        bpy.context.view_layer.objects.active = ob; ob.select_set(True)
        try:
            bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
            a = np.zeros(len(me.vertices) * 4, np.float32); ca.data.foreach_get('color', a); out[ob.name] = a.reshape(-1, 4)[:, 0].copy()
        except Exception as e:
            print('AO bake failed', ob.name, e); out[ob.name] = np.ones(len(me.vertices))
        me.color_attributes.remove(me.color_attributes['AO'])
    return out

def use_vcol(m, name='Col'):
    """multiply a material's base colour by vertex colour attribute `name` (exported as glTF COLOR_0)"""
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    ca = nt.nodes.new('ShaderNodeVertexColor'); ca.layer_name = name
    src = b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].links else None
    if src is None:
        nt.links.new(ca.outputs['Color'], b.inputs['Base Color'])
    else:
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = 1
        nt.links.new(src, mix.inputs['A']); nt.links.new(ca.outputs['Color'], mix.inputs['B']); nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])
    return m

# ================================================================ weights
def smooth_weights(ob, iters=3, lock=None):
    me = ob.data; nv = len(me.vertices)
    names = [vg.name for vg in ob.vertex_groups]
    W = np.zeros((nv, len(names)), np.float32)
    for v in me.vertices:
        for ge in v.groups: W[v.index, ge.group] = ge.weight
    E = np.array([e.vertices[:] for e in me.edges])
    deg = np.bincount(E.ravel(), minlength=nv).astype(np.float32)[:, None]
    for _ in range(iters):
        acc = np.zeros_like(W); np.add.at(acc, E[:, 0], W[E[:, 1]]); np.add.at(acc, E[:, 1], W[E[:, 0]])
        W = .5 * W + .5 * acc / np.maximum(deg, 1)
    idx = np.argsort(-W, 1)[:, :4]
    for vg in list(ob.vertex_groups): ob.vertex_groups.remove(vg)
    vgs = [ob.vertex_groups.new(name=n) for n in names]
    for i in range(nv):
        ws = W[i, idx[i]]; s = ws.sum()
        if s <= 0: continue
        for j, w in zip(idx[i], ws):
            if w / s > .01: vgs[j].add([i], float(w / s), 'REPLACE')
