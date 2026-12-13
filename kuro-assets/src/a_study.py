"""Batch 1: study / philosophy props.  run: python3 a_study.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector

def M_walnut(): return mat('Walnut', 0xffffff, 0, .45, tex='wood_walnut_col.jpg', rtex='wood_walnut_rgh.jpg', ntex='wood_walnut_nrm.jpg', nstr=.6, coat=.3)
def M_brass(): return mat('Brass', 0xc9a25a, 1, .28, rtex='rough_metal.jpg')
def M_brassD(): return mat('BrassDark', 0x8a6a32, 1, .4)
def M_glass(): return mat('Glass', 0xf4f8f8, 0, .03, transm=1.0, ior=1.5)

def sym(prof_half, zmid):
    """mirror a bottom-half lathe profile [(r,z)...] (z<=zmid) to the top"""
    top = [(r, 2 * zmid - z) for (r, z) in reversed(prof_half) if abs(z - zmid) > 1e-6]
    return prof_half + top

# ------------------------------------------------------------ hourglass
def hourglass(rt):
    W = M_walnut(); B = M_brass()
    base = [(0, 0), (.084, 0), (.088, .003), (.089, .010), (.086, .014), (.082, .015), (.080, .019), (.074, .022), (0, .022)]
    b0 = lathe('base_bot', base, m=W, parent=rt, n=72, angle=25); uv_cyl(b0, .25)
    b1 = lathe('base_top', [(r, .262 - z) for (r, z) in reversed(base)], m=W, parent=rt, n=72, angle=25); uv_cyl(b1, .25)
    torus('ring_b', .074, .0025, (0, 0, .0225), B, rt, 72, 10)
    torus('ring_t', .074, .0025, (0, 0, .2395), B, rt, 72, 10)
    sp = sym([(.0075, .022), (.010, .028), (.0065, .036), (.0058, .055), (.0085, .066), (.0092, .072), (.0062, .080), (.0050, .110), (.0070, .121), (.0060, .127), (.0080, .131)], .131)
    for i in range(3):
        a = math.radians(90 + 120 * i)
        o = lathe(f'spindle{i}', sp, (math.cos(a) * .071, math.sin(a) * .071, 0), W, rt, n=24, angle=40); uv_cyl(o, .2)
    gp = sym([(.030, .022), (.048, .030), (.060, .042), (.064, .058), (.061, .076), (.050, .094), (.032, .110), (.016, .122), (.0095, .128), (.0085, .131)], .131)
    lathe('glass', gp, m=M_glass(), parent=rt, n=72, angle=60, close_top=False, close_bot=False)
    sand = mat('Sand', 0xd8b47a, 0, .92)
    lathe('sand_bottom', [(.047, .023), (.055, .031), (.045, .046), (.026, .058), (.008, .064), (0, .065)], m=sand, parent=rt, n=48)
    lathe('sand_top', [(0, .136), (.012, .141), (.034, .158), (.052, .176), (.058, .186), (0, .186)], m=sand, parent=rt, n=48)
    st = cyl('sand_stream', .0011, .072, (0, 0, .063), sand, rt, n=8)
    top = [o for o in rt.children if o.name == 'sand_top'][0]; bot = [o for o in rt.children if o.name == 'sand_bottom'][0]
    set_origin(top, .134); set_origin(bot, .023)
    clip(top, 'flow', 'scale', [(0, (1, 1, 1)), (10, (.15, .15, .02))], linear=True)
    clip(bot, 'flow', 'scale', [(0, (.55, .55, .15)), (10, (1, 1, 1))], linear=True)
    clip(st, 'flow', 'scale', [(0, (1, 1, 1)), (9.6, (1, 1, 1)), (10, (0, 0, 1))], linear=True)

# ------------------------------------------------------------ banker's lamp
def banker_lamp(rt):
    B = M_brass(); BD = M_brassD()
    bp = lathe('base', [(0, 0), (.095, 0), (.098, .004), (.098, .012), (.090, .018), (.070, .024), (.060, .030), (.030, .034), (0, .034)], m=B, parent=rt, n=72)
    bp.scale = (1.35, .8, 1)
    lathe('felt', [(0, -.001), (.094, -.001), (.094, .0005), (0, .0005)], m=mat('Felt', 0x1d3a2a, 0, 1), parent=rt, n=48).scale = (1.35, .8, 1)
    stem = [(.020, .032), (.022, .040), (.014, .050), (.011, .060), (.010, .200), (.016, .212), (.016, .222), (.010, .230), (.009, .285), (.014, .292), (.014, .300), (0, .304)]
    lathe('stem', stem, m=B, parent=rt, n=40)
    # bracket (arc under the shade)
    tube('bracket', [Vector((x, 0, .300 + .010 * (1 - (x / .11) ** 2))) for x in [i / 20 * .22 - .11 for i in range(21)]], .0045, B, rt, 12)
    for s in (-1, 1):
        sphere(f'bracket_end{s}', .0075, (s * .11, 0, .300), B, rt, 24, 12)
    # shade: superellipse dome along X, open at the bottom, cased glass (green outside, white inside)
    L, R, p = .135, .072, .22
    nu, nv = 64, 40
    verts, faces = [], []
    for i in range(nu + 1):
        ph = -math.pi / 2 + math.pi * i / nu
        x = L * math.copysign(abs(math.sin(ph)) ** p, math.sin(ph)); r = R * abs(math.cos(ph)) ** p
        for j in range(nv + 1):
            th = math.pi * j / nv
            verts.append((x, -r * math.cos(th), r * math.sin(th) * 1.08))
    for i in range(nu):
        for j in range(nv):
            a = i * (nv + 1) + j
            faces.append((a, a + 1, a + nv + 2, a + nv + 1))
    sh = mesh_obj('shade', verts, faces, None, rt, smooth=True)
    sh.data.materials.append(mat('ShadeInner', 0xf6f1e4, 0, .5, emit=0xfff0d0, emit_s=.3))
    sh.data.materials.append(mat('ShadeGreen', 0x0c5a36, 0, .08, coat=1.0))
    solidify(sh, .0035, 1); md = sh.modifiers['solid']; md.material_offset = 1; md.use_rim = True
    sh.location = (0, 0, .318)
    # rim band
    rim = []
    for i in range(nu + 1):
        ph = -math.pi / 2 + math.pi * i / nu
        rim.append(Vector((L * math.copysign(abs(math.sin(ph)) ** p, math.sin(ph)), -R * abs(math.cos(ph)) ** p, .318)))
    for i in range(nu, -1, -1):
        ph = -math.pi / 2 + math.pi * i / nu
        rim.append(Vector((L * math.copysign(abs(math.sin(ph)) ** p, math.sin(ph)), R * abs(math.cos(ph)) ** p, .318)))
    tube('shade_rim', rim[:-1], .0028, B, rt, 10, closed=True)
    # bulb + socket
    cyl('socket', .012, .022, (0, 0, .300), BD, rt, 32)
    bulb = lathe('bulb', [(.0, .318), (.008, .320), (.020, .332), (.024, .345), (.020, .357), (.010, .363), (0, .364)], m=mat('Bulb', 0xfff3d6, 0, .2, emit=0xffd9a0, emit_s=6.0), parent=rt, n=32)
    bulb.location.y = 0
    # pull chain
    ch = [Vector((.06, -.02, .322 - i * .006)) for i in range(14)]
    for k, c in enumerate(ch):
        sphere(f'chain{k}', .0018, c, B, rt, 10, 6)
    lathe('chain_pull', [(0, .224), (.004, .228), (.006, .238), (.004, .246), (0, .25)], (.06, -.02, 0), B, rt, 20)

# ------------------------------------------------------------ books
def make_book(name, W, D, T, cover_col, parent, loc=(0, 0, 0), rz=0, bands=2, title=False):
    g = bpy.data.objects.new(name, None); link(g, parent); g.location = loc; g.rotation_euler = (0, 0, rz)
    cm = mat('Cover_' + hex(cover_col), cover_col, 0, .5, tex='leather_gray_col.jpg', rtex='leather_gray_rgh.jpg', ntex='leather_gray_nrm.jpg', nstr=.5)
    pg = mat('Pages', 0xf1e7cc, 0, .85, tex='paper_old_col.jpg')
    gold = mat('Gold', 0xd4a94a, 1, .3)
    c = .0028; ins = .004
    top = box(name + '_ct', (W, D, c), (0, 0, T - c / 2), cm, g, bev=.0012); uv_box(top, .3)
    bot = box(name + '_cb', (W, D, c), (0, 0, c / 2), cm, g, bev=.0012); uv_box(bot, .3)
    pgs = box(name + '_pg', (W - 2 * ins, D - ins - T * .25, T - 2 * c + .0004), (0, ins / 2 + T * .12, T / 2), pg, g, bev=.0008)
    uv_box(pgs, .5)
    sp = cyl(name + '_sp', T / 2, W, (-W / 2, -D / 2 + T * .28, T / 2), cm, g, n=24, rot=(0, math.pi / 2, 0)); uv_cyl(sp, .3)
    sp.scale = (1, .55, 1)
    xs = [(-W / 2 + W * (k + 1) / (bands + 1)) for k in range(bands)] if bands else []
    for k, x in enumerate(xs):
        t = torus(name + f'_band{k}', T / 2 + .0002, .0011, (x, -D / 2 + T * .28, T / 2), gold, g, 24, 6, rot=(0, math.pi / 2, 0), arc=math.pi, a0=math.pi * .5)
        t.scale = (1, .58, 1)
    return g

def books_stack(rt):
    random.seed(4)
    spec = [(.30, .22, .055, 0x6b1d1d), (.27, .20, .040, 0x1f3a5a), (.25, .185, .048, 0x2d4a2b), (.22, .16, .030, 0x3b2a20), (.20, .145, .036, 0x1b1b1d), (.17, .12, .024, 0x7a5a2a)]
    z = 0
    for i, (W, D, T, col) in enumerate(spec):
        make_book(f'book{i}', W, D, T, col, rt, (random.uniform(-.012, .012), random.uniform(-.01, .01), z), random.uniform(-.09, .09), bands=random.choice([2, 3, 4]))
        z += T

def book_open(rt):
    W, D = .21, .28   # one page
    cm = mat('Cover_6b1d1d', 0x6b1d1d, 0, .5, tex='leather_gray_col.jpg', rtex='leather_gray_rgh.jpg', ntex='leather_gray_nrm.jpg', nstr=.5)
    page = mat('Page', 0xffffff, 0, .85, tex='page_text_col.jpg')
    edge = mat('Pages', 0xf1e7cc, 0, .85, tex='paper_old_col.jpg')
    for s in (-1, 1):
        cv = box(f'cover{s}', (W + .012, D + .014, .003), (s * (W + .012) / 2, 0, .0015), cm, rt, bev=.0012); uv_box(cv, .3)
        # page block with a curved top (u across page, v along height)
        nu, nv = 40, 2
        T = .022
        verts, faces = [], []
        def ztop(u): return .003 + T * (1 - (1 - u) ** 3 * 0) * (.35 + .65 * math.sin(min(1, u * 1.15) * math.pi / 2)) * (1 - .25 * u ** 4)
        for i in range(nu + 1):
            u = i / nu
            x = s * (.004 + u * (W - .006))
            zt = ztop(u) if u > .02 else .003 + .002
            for (yy, zz) in ((-D / 2, .003), (-D / 2, zt), (D / 2, zt), (D / 2, .003)):
                verts.append((x, yy, zz))
        for i in range(nu):
            a, b = i * 4, (i + 1) * 4
            q = [(a, b, b + 1, a + 1), (a + 1, b + 1, b + 2, a + 2), (a + 2, b + 2, b + 3, a + 3), (a + 3, b + 3, b, a)]
            for f in q: faces.append(f if s > 0 else tuple(reversed(f)))
        e = nu * 4
        faces.append((e, e + 1, e + 2, e + 3) if s > 0 else (e + 3, e + 2, e + 1, e))
        faces.append((3, 2, 1, 0) if s > 0 else (0, 1, 2, 3))
        pb = mesh_obj(f'pages{s}', verts, faces, edge, rt, smooth=False)
        shade(pb, True, 50)
        # top sheet with 'Page' material and 0..1 UV (swap in a canvas texture for text)
        tv, tf = [], []
        for i in range(nu + 1):
            u = i / nu; x = s * (.004 + u * (W - .006)); zt = (ztop(u) if u > .02 else .005) + .0004
            tv += [(x, -D / 2 + .002, zt), (x, D / 2 - .002, zt)]
        for i in range(nu):
            f = (2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1)
            tf.append(f if s > 0 else tuple(reversed(f)))
        ts = mesh_obj(f'page_{"right" if s > 0 else "left"}', tv, tf, page, rt, smooth=True)
        me = ts.data; bm = bmesh.new(); bm.from_mesh(me); uvl = bm.loops.layers.uv.verify()
        for f in bm.faces:
            for l in f.loops:
                co = l.vert.co; u = abs(co.x) / W; v = (co.y + D / 2) / D
                l[uvl].uv = (u if s > 0 else 1 - u, v)
        bm.to_mesh(me); bm.free()
    # one loose page that can be turned (pivot on the spine); clip 'turn_page'
    tp = []; tf2 = []
    for i in range(41):
        u = i / 40; x = .004 + u * (W - .006); z = .026 + .006 * math.sin(u * math.pi)
        tp += [(x, -D / 2 + .002, z), (x, D / 2 - .002, z)]
    for i in range(40): tf2.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    tpo = mesh_obj('turn_page', tp, tf2, mat('PageTurn', 0xffffff, 0, .85, tex='page_text_col.jpg', double=True), rt, smooth=True)
    me = tpo.data; bm = bmesh.new(); bm.from_mesh(me); uvl = bm.loops.layers.uv.verify()
    for f in bm.faces:
        for l in f.loops: l[uvl].uv = (l.vert.co.x / W, (l.vert.co.y + D / 2) / D)
    bm.to_mesh(me); bm.free()
    clip(tpo, 'turn_page', 'rotation_euler', [(0, (0, 0, 0)), (.6, (0, -1.7, 0)), (1.2, (0, -math.pi + .03, 0))])
    # ribbon bookmark
    rib = mat('Ribbon', 0x8a1520, 0, .6, double=True)
    pts = [Vector((.004, .05 - i * .02, .03 - .004 * i)) for i in range(4)] + [Vector((.01 + .004 * i, -.03 - i * .025, .02 - .006 * i)) for i in range(5)]
    tube('ribbon', pts, .0015, rib, rt, 6).scale = (2.5, 1, .35)

# ------------------------------------------------------------ candle in a brass chamberstick
def candle(rt):
    B = M_brass()
    lathe('dish', [(0, 0), (.068, 0), (.072, .004), (.074, .012), (.070, .014), (.064, .008), (.020, .006), (0, .006)], m=B, parent=rt, n=72)
    lathe('socket', [(.020, .006), (.022, .012), (.016, .020), (.015, .040), (.019, .046), (.021, .050), (.017, .052), (0, .052)], m=B, parent=rt, n=48)
    # ring handle
    torus('handle', .020, .0035, (.074 + .012, 0, .018), B, rt, 40, 10, rot=(math.pi / 2, 0, 0))
    wax = mat('Wax', 0xf3ead6, 0, .45)
    lathe('candle', [(0, .05), (.0125, .05), (.0125, .150), (.0118, .158), (.0090, .161), (.0040, .158), (0, .157)], m=wax, parent=rt, n=40)
    random.seed(2)
    for k in range(5):
        a = random.uniform(0, 6.28); h = random.uniform(.012, .035)
        o = sphere(f'drip{k}', .0028, (math.cos(a) * .0123, math.sin(a) * .0123, .156 - h / 2), wax, rt, 16, 10, (1, 1, h / .0056))
    cyl('wick', .0009, .012, (0, 0, .156), mat('Wick', 0x141210, 0, .9), rt, n=8)
    fl = lathe('flame', [(0, .162), (.004, .165), (.0068, .172), (.0062, .182), (.0035, .192), (0, .203)], m=mat('Flame', 0xffc061, 0, .5, emit=0xffb347, emit_s=12), parent=rt, n=24)
    set_origin(fl, .162)
    random.seed(5)
    ks = [(i / 15, (1 + random.uniform(-.12, .12), 1 + random.uniform(-.12, .12), 1 + random.uniform(-.18, .12))) for i in range(30)] + [(2, (1, 1, 1))]
    ks[0] = (0, (1, 1, 1))
    clip(fl, 'flicker', 'scale', ks)
    clip(fl, 'flicker', 'rotation_euler', [(i / 10, (random.uniform(-.08, .08), random.uniform(-.08, .08), 0)) for i in range(20)] + [(2, (0, 0, 0))])

# ------------------------------------------------------------ globe
def globe(rt):
    W = M_walnut(); B = M_brass()
    lathe('base', [(0, 0), (.090, 0), (.092, .006), (.088, .014), (.075, .020), (.060, .024), (.030, .030), (.022, .045), (.018, .080), (.025, .090), (.022, .098), (.012, .104), (0, .104)], m=W, parent=rt, n=64, angle=25)
    uv_cyl(rt.children[-1], .3)
    tilt = math.radians(23.4)
    c = Vector((0, 0, .26))
    ax = bpy.data.objects.new('globe_axis', None); link(ax, rt); ax.location = c; ax.rotation_euler = (0, tilt, 0)
    bm = bmesh.new(); bm.loops.layers.uv.new(); bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=48, radius=.15, calc_uvs=True)
    g = from_bm('globe', bm, mat('GlobeMap', 0xffffff, 0, .35, tex='globe_col.jpg', coat=.6), ax); shade(g, True, 0)
    g.rotation_euler = (0, 0, 0)
    clip(g, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (12, (0, 0, 2 * math.pi))], linear=True)
    # meridian half ring + axis pin
    torus('meridian', .162, .004, (0, 0, 0), B, ax, 96, 10, rot=(math.pi / 2, 0, 0), arc=math.pi * 1.25, a0=-math.pi * .62)
    cyl('pin', .003, .34, (0, 0, -.17), B, ax, 12)
    # support arm from base to the meridian
    tube('arm', [Vector((0, 0, .100)), Vector((0, 0, .105)) + Vector((0, 0, 0))] + [c + Vector((-math.sin(tilt) * .162 * math.cos(a), 0, -math.cos(tilt) * .162 * math.cos(a) + 0)) * 0 + Vector((0, 0, 0)) for a in []] + [Vector((math.sin(tilt) * .162 * -1 * -1 * 0, 0, .104))], .006, B, rt, 12)
    for o in list(rt.children):
        if o.name == 'arm': bpy.data.objects.remove(o)
    # meridian lower point in world, joined to base by a short post
    lp = Vector((math.sin(tilt) * -.162, 0, -math.cos(tilt) * .162))  # local axis bottom rotated
    lp = Vector((-math.sin(tilt) * -.162 * -1, 0, 0))
    bot = c + Vector((-math.sin(tilt) * .162, 0, -math.cos(tilt) * .162))
    cyl('post', .006, bot.z - .100, (bot.x, 0, .100), B, rt, 16)
    lathe('post_cap', [(.0, .096), (.012, .098), (.009, .106), (0, .108)], (bot.x, 0, 0), B, rt, 24)

# ------------------------------------------------------------ inkwell + quill
def inkwell(rt):
    G = M_glass(); B = M_brass()
    bt = box('bottle', (.062, .062, .045), (0, 0, .0225), G, rt, bev=.008, seg=4)
    ink = box('ink', (.052, .052, .026), (0, 0, .015), mat('Ink', 0x0a0c18, 0, .1), rt, bev=.006, seg=3)
    lathe('neck', [(.016, .045), (.016, .052), (.019, .054), (.019, .060), (0, .060)], m=G, parent=rt, n=32)
    lathe('cap', [(.0, .060), (.021, .060), (.022, .064), (.020, .070), (.012, .073), (.006, .078), (0, .080)], (.040, -.04, -.06), B, rt, 40)
    # quill: shaft + vane leaning in the bottle
    fe = mat('Feather', 0xf2efe8, 0, .75, double=True)
    base = Vector((0, 0, .02)); d = Vector((.30, .10, 1)).normalized(); L = .30
    shaft = [base + d * (L * i / 30) + Vector((0, 0, 0)) + Vector((-.02, 0, 0)) * (i / 30) ** 2 for i in range(31)]
    tube('shaft', shaft, .0016, mat('Quill', 0xe9e2d0, 0, .4), rt, 8)
    side = d.cross(Vector((0, 1, 0))).normalized(); fwd = Vector((0, -1, 0))
    verts, faces = [], []
    n = 60
    for i in range(n + 1):
        t = i / n; p = base + d * (L * (.25 + .75 * t)) + Vector((-.02, 0, 0)) * (.25 + .75 * t) ** 2
        w1 = .022 * math.sin(math.pi * min(1, t * 1.05)) ** .6 * (1 - .4 * t)
        w2 = .012 * math.sin(math.pi * min(1, t * 1.05)) ** .6
        jag = .003 * ((i % 3) == 0)
        curl = .006 * math.sin(t * math.pi)
        verts += [p + side * (w1 - jag) + fwd * curl, p, p - side * (w2 - jag * .6) + fwd * curl]
    for i in range(n):
        a = i * 3; b = a + 3
        faces += [(a, b, b + 1, a + 1), (a + 1, b + 1, b + 2, a + 2)]
    v = mesh_obj('vane', verts, faces, fe, rt, smooth=True)
    solidify(v, .0006, 0)
    # tray
    tr = box('tray', (.16, .11, .006), (.01, 0, -.003), M_walnut(), rt, bev=.002); uv_box(tr, .3)

# ------------------------------------------------------------ fluted Doric column
def column(rt, H=2.6, broken=False):
    Mm = mat('Marble', 0xffffff, 0, .25, tex='marble_white_col.jpg', rtex='marble_white_rgh.jpg')
    pl = box('plinth', (.78, .78, .12), (0, 0, .06), Mm, rt, bev=.01); uv_box(pl, 1.2)
    b = lathe('base_moulding', [(.0, .12), (.36, .12), (.37, .14), (.36, .17), (.32, .19), (.31, .21), (.33, .23), (.32, .25), (.29, .26), (0, .26)], m=Mm, parent=rt, n=96, angle=30); uv_cyl(b, 1.5)
    R0, R1, z0, z1 = .28, .235, .26, H - .30
    if broken: z1 = H * .55
    nfl, depth = 20, .022
    rings, verts, faces = 60, [], []
    nseg = nfl * 8
    random.seed(9)
    for i in range(rings + 1):
        t = i / rings; z = z0 + (z1 - z0) * t
        R = R0 + (R1 - R0) * (t ** 1.4) + .006 * math.sin(t * math.pi)   # entasis
        for j in range(nseg):
            a = 2 * math.pi * j / nseg
            f = abs(math.sin(nfl * a / 2))      # 0 at arris, 1 in flute
            r = R - depth * (f ** .7) * (1 if (f > .08) else 0)
            zz = z
            if broken and i == rings:
                zz = z + .10 * math.sin(a * 3 + 1) * .6 + .04 * random.random() - (.08 if (j // 9) % 3 == 0 else 0)
            verts.append((r * math.cos(a), r * math.sin(a), zz))
    for i in range(rings):
        for j in range(nseg):
            a = i * nseg + j; b = i * nseg + (j + 1) % nseg
            faces.append((a, b, b + nseg, a + nseg))
    faces.append(tuple(range(nseg - 1, -1, -1)))
    faces.append(tuple(rings * nseg + j for j in range(nseg)))
    sh = mesh_obj('shaft', verts, faces, Mm, rt, smooth=True); shade(sh, True, 60); uv_cyl(sh, 1.6, 1.6)
    if broken:
        # rubble chunks at the foot
        for k in range(4):
            a = random.uniform(0, 6.28); r = random.uniform(.45, .7)
            ch = box(f'rubble{k}', (random.uniform(.08, .2), random.uniform(.06, .15), random.uniform(.05, .1)), (math.cos(a) * r, math.sin(a) * r, .04), Mm, rt, bev=.01, rot=(random.uniform(-.3, .3), random.uniform(-.3, .3), a))
            uv_box(ch, 1)
        return
    c = lathe('capital', [(.235, H - .30), (.245, H - .28), (.240, H - .265), (.25, H - .255), (.30, H - .22), (.34, H - .17), (.355, H - .14), (0, H - .14)], m=Mm, parent=rt, n=96, angle=25); uv_cyl(c, 1.5)
    ab = box('abacus', (.76, .76, .14), (0, 0, H - .07), Mm, rt, bev=.008); uv_box(ab, 1.2)

def column_broken(rt): column(rt, 2.6, True)

# ------------------------------------------------------------ pedestal (for busts / objects of attention)
def pedestal(rt):
    Mm = mat('MarbleGreen', 0xffffff, 0, .2, tex='marble_green_col.jpg', rtex='marble_green_rgh.jpg', coat=.4)
    parts = [box('foot', (.52, .52, .08), (0, 0, .04), Mm, rt, bev=.008),
             box('foot2', (.46, .46, .05), (0, 0, .105), Mm, rt, bev=.01),
             box('body', (.38, .38, .70), (0, 0, .48), Mm, rt, bev=.006),
             box('neck', (.44, .44, .04), (0, 0, .85), Mm, rt, bev=.012),
             box('top', (.50, .50, .07), (0, 0, .905), Mm, rt, bev=.008)]
    for p in parts: uv_box(p, .9)
    # recessed panel on the front
    pn = box('panel', (.26, .01, .50), (0, -.19, .48), Mm, rt, bev=.004); uv_box(pn, .9)
    gold = mat('Gold', 0xd4a94a, 1, .3)
    box('plaque', (.16, .006, .045), (0, -.197, .62), gold, rt, bev=.002)

ASSETS = {'ka_hourglass': hourglass, 'ka_banker_lamp': banker_lamp, 'ka_books_stack': books_stack, 'ka_book_open': book_open,
          'ka_candle': candle, 'ka_globe': globe, 'ka_inkwell_quill': inkwell, 'ka_column': column, 'ka_column_broken': column_broken,
          'ka_pedestal': pedestal}

if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    import traceback
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
