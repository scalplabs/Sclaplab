"""Props HD batch 1: high-detail everyday hero objects for KURO close-ups.
typewriter (type: keys press, typebar strikes, carriage steps), fountain pen + ink bottle (uncap), leather briefcase (open),
gold bars stack (drop), perfume bottle (spray), rangefinder film camera (shoot: shutter + advance lever), sneakers pair,
structured handbag (open), wine bottle + glasses (pour), terrarium, car key fob (press: button + LED), tube radio (tune: dial glow).
run: python3 a_props_hd1.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector, Euler, Matrix

def node(name, parent, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); link(o, parent); o.location = loc; o.rotation_euler = rot; return o
def stick(name, a, b, r, m, parent, n=12):
    a, b = Vector(a), Vector(b); d = b - a
    o = cyl(name, r, d.length, tuple(a), m, parent, n); o.rotation_euler = Vector((0, 0, 1)).rotation_difference(d).to_euler(); return o

# ---------------------------------------------------------------- materials
def M_chrome(): return mat('HD_Chrome', 0xeceef2, 1, .08)
def M_satin(): return mat('HD_SatinChrome', 0xc8ccd2, 1, .3, rtex='brushed_rgh.jpg')
def M_gold(): return mat('HD_Gold', 0xf0c25a, 1, .16, rtex='rough_metal.jpg')
def M_brass(): return mat('HD_Brass', 0xc9a24a, 1, .26, rtex='rough_metal.jpg')
def M_blackgloss(): return mat('HD_BlackGloss', 0x0b0b0d, 0, .12, coat=1)
def M_blackmatte(): return mat('HD_BlackMatte', 0x151517, 0, .6)
def M_rubber(): return mat('HD_Rubber', 0x111112, 0, .85)
def M_glass(): return mat('HD_Glass', 0xffffff, 0, .02, transm=1.0, ior=1.5)
def M_crystal(): return mat('HD_Crystal', 0xffffff, 0, .0, transm=1.0, ior=1.6)
def M_leather(c='brown'): return mat(f'HD_Leather_{c}', 0xffffff, 0, .55, tex=f'leather_{c}_col.jpg', rtex=f'leather_{c}_rgh.jpg', ntex=f'leather_{c}_nrm.jpg', nstr=.7)
def M_paper(): return mat('HD_Paper', 0xf4f1e8, 0, .85)
def M_glow(name, col, s=4.0): return mat(name, col, 0, .4, emit=col, emit_s=s)
def M_walnut(): return mat('HD_Walnut', 0xffffff, 0, .35, tex='wood_walnut_col.jpg', rtex='wood_walnut_rgh.jpg', ntex='wood_walnut_nrm.jpg', nstr=.5, coat=.6)

def rbox(name, size, loc, m, parent, r=.004, seg=3, rot=(0, 0, 0)):
    o = box(name, size, loc, m, parent, rot=rot); bevel(o, r, seg, 60); shade(o, True, 45); return o

def knurl(name, r, h, loc, m, parent, n=60, depth=.0006, rot=(0, 0, 0)):
    """knurled ring: cylinder whose side alternates radius"""
    prof = []
    verts, faces = [], []
    rings = 2
    for k in range(rings):
        z = h * k
        for i in range(n):
            a = 2 * math.pi * i / n; rr = r + (depth if i % 2 else 0)
            verts.append((rr * math.cos(a), rr * math.sin(a), z))
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))
    faces.append(tuple(reversed(range(n)))); faces.append(tuple(n + i for i in range(n)))
    o = mesh_obj(name, verts, faces, m, parent); o.location = loc; o.rotation_euler = rot
    shade(o, False); return o

def taper_box(name, w0, d0, w1, d1, h, loc, m, parent, bev=.003):
    """box whose top (w1,d1) differs from bottom (w0,d0)"""
    v = [(-w0 / 2, -d0 / 2, 0), (w0 / 2, -d0 / 2, 0), (w0 / 2, d0 / 2, 0), (-w0 / 2, d0 / 2, 0),
         (-w1 / 2, -d1 / 2, h), (w1 / 2, -d1 / 2, h), (w1 / 2, d1 / 2, h), (-w1 / 2, d1 / 2, h)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = mesh_obj(name, v, f, m, parent); o.location = loc
    if bev: bevel(o, bev, 3, 60)
    shade(o, True, 45); return o

def text_mesh(name, s, size, loc, m, parent, depth=.0004, rot=(math.pi / 2, 0, 0), align='CENTER'):
    t = text(name + '_crv', s, size, (0, 0, 0), m, None, depth, align, (0, 0, 0))
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(t, do_unlink=True)
    o = bpy.data.objects.new(name, me); link(o, parent); o.location = loc; o.rotation_euler = rot
    if m and not me.materials: me.materials.append(m)
    return o

# ================================================================ 1. typewriter
def typewriter(rt):
    body_m = mat('TW_Enamel', 0x1d3b33, .2, .3, coat=.8)   # deep green enamel
    blk, chrome, rub = M_blackgloss(), M_chrome(), M_rubber()
    keytop = mat('TW_KeyTop', 0xf0ead8, 0, .3, coat=.5)
    # main shell: tapered body with front slope
    taper_box('shell', .34, .30, .30, .20, .085, (0, .01, 0), body_m, rt, .012)
    rbox('base_plate', (.35, .31, .012), (0, .01, .006), blk, rt, .003)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'foot{sx}{sy}', .012, .008, (sx * .15, .01 + sy * .13, -.008), rub, rt, 24)
    # keyboard: 4 staggered rows, slanted steps
    keys = []
    rows = [(11, -.125, .045), (11, -.105, .057), (10, -.085, .069), (9, -.065, .081)]
    for ri, (nk, y, z) in enumerate(rows):
        off = ri * .006
        for k in range(nk):
            x = -.12 + off + k * .022
            kn = node(f'key{ri}_{k}', rt, (x, y, z))
            stick(f'key_stem{ri}_{k}', (0, .012, -.03), (0, 0, 0), .0012, chrome, kn, 6)
            cyl(f'key_rim{ri}_{k}', .0085, .004, (0, 0, 0), chrome, kn, 24)
            cyl(f'key_cap{ri}_{k}', .0075, .0045, (0, 0, .0005), keytop, kn, 24)
            keys.append(kn)
    # space bar
    sp = node('spacebar', rt, (0, -.14, .036))
    rbox('space', (.17, .008, .005), (0, 0, 0), chrome, sp, .002)
    for sx in (-1, 1): stick(f'space_arm{sx}', (sx * .08, 0, 0), (sx * .08, .03, -.02), .0015, chrome, sp, 6)
    # segment / typebar basket: fan of bars
    bars = []
    for i in range(29):
        a = math.radians(-70 + 140 * i / 28)
        b = node(f'typebar{i}', rt, (math.sin(a) * .075, .06 - math.cos(a) * .035 + .03, .088), (0, 0, -a))
        rbox(f'bar{i}', (.0016, .07, .0035), (0, -.035, 0), M_satin(), b, .0006, 1)
        bars.append(b)
    rbox('segment', (.17, .02, .012), (0, .095, .092), blk, rt, .003)
    # carriage on top-rear
    car = node('carriage', rt, (0, .07, .11))
    cyl('platen', .022, .30, (-.15, 0, .02), rub, car, 48, rot=(0, math.pi / 2, 0))
    for sx in (-1, 1):
        cyl(f'platen_knob{sx}', .018, .018, (sx * .16 - (.018 if sx < 0 else 0), 0, .02), blk, car, 32, rot=(0, math.pi / 2, 0))
        knurl(f'knob_knurl{sx}', .0185, .012, (sx * .16 - (.015 if sx < 0 else -.003), 0, .02), blk, car, 48, .0008, (0, math.pi / 2, 0))
    rbox('carriage_frame', (.33, .05, .012), (0, .02, .0), blk, car, .003)
    cyl('paper_bail', .0025, .28, (-.14, -.025, .035), chrome, car, 12, rot=(0, math.pi / 2, 0))
    for x in (-.06, .06): cyl(f'bail_roller{x}', .005, .012, (x - .006, -.025, .035), rub, car, 16, rot=(0, math.pi / 2, 0))
    # paper sheet curling out of the platen
    pts = [Vector((0, .005, .045)), Vector((0, .01, .08)), Vector((0, .03, .14)), Vector((0, .045, .2))]
    verts, faces = [], []
    for i, p in enumerate(pts):
        verts += [(-.105, p.y, p.z), (.105, p.y, p.z)]
        if i: faces.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
    ppr = mesh_obj('paper', verts, faces, mat('TW_Paper', 0xf4f1e8, 0, .85, double=True), car, smooth=True)
    solidify(ppr, .0004)
    text_mesh('paper_text', 'Dear KURO,', .009, (-.09, .012, .085), mat('TW_Ink', 0x151515, 0, .7), car, rot=(math.radians(110), 0, 0), align='LEFT')
    # return lever
    stick('return_lever', (-.165, 0, .03), (-.21, -.05, .06), .0028, chrome, car, 10)
    sphere('lever_tip', .007, (-.21, -.05, .06), chrome, car, 20, 12)
    # ribbon spools
    for sx in (-1, 1):
        cyl(f'spool{sx}', .022, .006, (sx * .1, .045, .086), blk, rt, 40)
        cyl(f'ribbon{sx}', .017, .007, (sx * .1, .045, .086), mat('TW_Ribbon', 0x1a1a1a, 0, .8), rt, 40)
        cyl(f'spool_hub{sx}', .004, .01, (sx * .1, .045, .086), chrome, rt, 16)
    rbox('ribbon_strip', (.2, .002, .008), (0, .055, .1), mat('TW_RibbonRed', 0x7a1010, 0, .8), rt, .0005, 1)
    # badge
    text_mesh('badge', 'KURO', .018, (0, -.09, .075), chrome, rt, .001, (math.radians(58), 0, 0))
    # clip 'type': 4 key strikes; each strike: key down, a typebar flips up, carriage steps left
    D = 2.4; order = [(2, 3), (1, 6), (3, 2), (2, 7)]
    for n, (ri, k) in enumerate(order):
        kn = [x for x in keys if x.name == f'key{ri}_{k}'][0]; z = kn.location.z; t0 = .2 + n * .5
        clip(kn, 'type', 'location', [(0, kn.location[:]), (t0, kn.location[:]), (t0 + .07, (kn.location.x, kn.location.y, z - .006)), (t0 + .18, kn.location[:]), (D, kn.location[:])])
        b = bars[[9, 18, 4, 22][n]]; r0 = b.rotation_euler[:]
        clip(b, 'type', 'rotation_euler', [(0, r0), (t0, r0), (t0 + .08, (1.25, r0[1], r0[2])), (t0 + .2, r0), (D, r0)])
    ck = [(0, (0, .07, .11))]
    for n in range(4): ck += [(.2 + n * .5 + .15, (-n * .0026, .07, .11)), (.2 + n * .5 + .2, (-(n + 1) * .0026, .07, .11))]
    ck += [(2.1, (-.0104, .07, .11)), (2.35, (0, .07, .11)), (D, (0, .07, .11))]
    clip(car, 'type', 'location', ck)
typewriter.keep_origin = False

# ================================================================ 2. fountain pen + ink bottle
def fountain_pen(rt):
    resin = mat('FP_Resin', 0x0b1a3a, 0, .1, coat=1)        # midnight blue resin
    gold = M_gold()
    pen = node('pen', rt, (.0, .0, .007), (0, math.pi / 2, 0))
    # barrel (lathe along local z, which is world x after rotation)
    barrel = [(0, 0), (.0035, .0), (.0052, .004), (.0058, .02), (.0062, .07), (.006, .095), (.0057, .1)]
    lathe('barrel', barrel, (0, 0, 0), resin, pen, 64)
    torus('barrel_ring', .0058, .0006, (0, 0, .004), gold, pen, 48, 8)
    lathe('section', [(.0045, .1), (.0048, .101), (.0043, .114), (.0038, .122), (0, .1225)], (0, 0, 0), M_blackgloss(), pen, 48)
    # nib: tapered plate with breather hole and slit
    nib_pts = [(-.0042, .0), (.0042, .0), (.0036, .006), (.0022, .013), (.0004, .0185), (-.0004, .0185), (-.0022, .013), (-.0036, .006)]
    nb = node('nib_node', pen, (0, .0038, .118), (-math.pi / 2, 0, 0))
    nib = extrude_shape('nib', nib_pts, .0005, mat('FP_NibGold', 0xe8c060, 1, .12), nb)
    nib.rotation_euler = (math.pi / 2, 0, 0)
    cyl('nib_hole', .0007, .002, (0, .001, .124), M_blackgloss(), pen, 12, rot=(math.pi / 2, 0, 0))
    lathe('feed', [(.0028, .114), (.0026, .126), (.0012, .132), (0, .1325)], (0, 0, 0), M_blackmatte(), pen, 24)
    # cap lying on its own (posted off) -> anim lifts it
    cap = node('cap', rt, (.12, 0, .0075), (0, -math.pi / 2, 0))
    capp = [(0, 0), (.0062, 0), (.0066, .004), (.0068, .055), (.0063, .062), (.0045, .066), (0, .067)]
    lathe('cap_shell', capp, (0, 0, 0), resin, cap, 64)
    for z, w in ((.004, .0012), (.009, .0006)): torus(f'cap_band{z}', .0068, w, (0, 0, z), gold, cap, 48, 8)
    lathe('cap_jewel', [(0, .066), (.003, .066), (.0025, .069), (0, .0695)], (0, 0, 0), gold, cap, 32)
    # clip
    cpts = bezier_pts([(0, .0075, .062), (0, .0095, .055), (0, .0085, .03), (0, .0072, .02)], 20)
    tube('cap_clip', cpts, .0008, gold, cap, 8)
    sphere('clip_ball', .0013, (0, .0076, .02), gold, cap, 16, 8)
    # ink bottle (faceted glass with ink)
    bt = node('ink_bottle', rt, (.04, .07, 0))
    lathe('bottle_glass', [(0, 0), (.022, 0), (.024, .003), (.024, .036), (.016, .044), (.011, .046), (.011, .052), (0, .052)], (0, 0, 0), M_glass(), bt, 8, smooth=False)
    lathe('ink', [(0, .002), (.0215, .002), (.0215, .026), (0, .026)], (0, 0, 0), mat('FP_Ink', 0x0a1e5c, 0, .05, transm=.6, ior=1.34), bt, 8, smooth=False)
    cyl('bottle_cap', .0125, .014, (0, 0, .051), M_blackgloss(), bt, 48, bev=.001)
    knurl('bottle_cap_ribs', .0128, .01, (0, 0, .053), M_blackgloss(), bt, 64, .0006)
    lb = node('label', bt, (0, -.0232, .018))
    rbox('label_paper', (.028, .0008, .016), (0, 0, 0), M_paper(), lb, .0003, 1)
    text_mesh('label_txt', 'MIDNIGHT', .0042, (0, -.0006, .001), mat('FP_LabelInk', 0x0a1e5c, 0, .6), lb)
    # anim 'uncap': cap lifts, turns, sets down beside
    D = 2.0
    clip(cap, 'uncap', 'location', [(0, (.12, 0, .0075)), (.5, (.12, 0, .04)), (1.2, (.15, -.03, .04)), (1.6, (.15, -.03, .0075)), (D, (.15, -.03, .0075))])
    clip(cap, 'uncap', 'rotation_euler', [(0, (0, -math.pi / 2, 0)), (.5, (0, -math.pi / 2, 0)), (1.2, (0, -math.pi / 2, .5)), (D, (0, -math.pi / 2, .5))])

# ================================================================ 3. leather briefcase
def leather_briefcase(rt):
    L = M_leather('brown'); Ld = mat('BC_Piping', 0x3a2416, 0, .5); br = M_brass()
    W, Dp, H = .44, .11, .32
    cb = rbox('case_body', (W, Dp, H * .78), (0, 0, H * .39), L, rt, .018, 4)
    cut = box('case_cut', (W - .016, Dp - .016, H * .78), (0, 0, H * .39 + .012), None, rt)
    for md in list(cb.modifiers): pass
    boolean(cb, [cut])
    rbox('case_lining', (W - .018, Dp - .018, .004), (0, 0, .014), mat('BC_Lining', 0x5a1a1a, 0, .9, ntex='fabric_red_nrm.jpg'), rt, .001, 1)
    # piping along the gusset edges
    for sy in (-1, 1):
        q = .0055
        pts = [Vector((-W / 2 + q, sy * (Dp / 2 - q), .012)), Vector((-W / 2 + q, sy * (Dp / 2 - q), H * .78 - .012)),
               Vector((W / 2 - q, sy * (Dp / 2 - q), H * .78 - .012)), Vector((W / 2 - q, sy * (Dp / 2 - q), .012))]
        tube(f'piping{sy}', pts, .0035, Ld, rt, 8)
    # stitch dashes along the front edge
    st = mat('BC_Stitch', 0xd8c49a, 0, .8)
    for i in range(46):
        x = -W / 2 + .025 + i * (W - .05) / 45
        box(f'stitch_b{i}', (.004, .001, .0012), (x, -Dp / 2 - .0005, .02), st, rt)
    # documents inside (visible when open)
    for k, c in enumerate((0xf2efe6, 0xe8e2d0, 0xc9d9ea)):
        rbox(f'doc{k}', (W - .05, .004, H * .7), (0, -.025 + k * .012, H * .38), mat(f'BC_Doc{k}', c, 0, .85), rt, .001, 1)
    # lid (flap) hinged at the back top edge
    lid = node('lid', rt, (0, Dp / 2, H * .78))
    rbox('lid_top', (W, Dp, .035), (0, -Dp / 2, .0175), L, lid, .016, 4)
    rbox('lid_front', (W, .012, .07), (0, -Dp - .001, -.02), L, lid, .006, 3)
    # handle with brass loops
    hp = bezier_pts([(-.075, -Dp / 2, .035), (-.075, -Dp / 2, .095), (.075, -Dp / 2, .095), (.075, -Dp / 2, .035)], 28)
    tube('handle', hp, .011, L, lid, 16)
    for sx in (-1, 1):
        torus(f'handle_loop{sx}', .011, .003, (sx * .075, -Dp / 2, .04), br, lid, 32, 10, (math.pi / 2, 0, 0))
        rbox(f'handle_plate{sx}', (.03, .02, .004), (sx * .075, -Dp / 2, .037), br, lid, .002, 2)
    # latches: base plates on body, flip-up hasps
    hasps = []
    for sx in (-1, 1):
        rbox(f'latch_base{sx}', (.045, .008, .03), (sx * .14, -Dp / 2 - .004, H * .74), br, rt, .002, 2)
        cyl(f'latch_lock{sx}', .004, .006, (sx * .14, -Dp / 2 - .01, H * .735), M_blackgloss(), rt, 16, rot=(math.pi / 2, 0, 0))
        hz = node(f'hasp{sx}', rt, (sx * .14, -Dp / 2 - .009, H * .745))
        rbox(f'hasp_plate{sx}', (.038, .005, .034), (0, 0, .017), br, hz, .0015, 2)
        hasps.append(hz)
    for sx in (-1, 1):
        for sz in (0,):
            for cx in (-1, 1): cyl(f'foot_stud{sx}{cx}', .006, .006, (sx * .19, cx * .03, -.004), br, rt, 20)
    D = 2.4
    for hz in hasps:
        clip(hz, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (.55, (1.9, 0, 0)), (D, (1.9, 0, 0))])
    clip(lid, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.7, (0, 0, 0)), (1.6, (-1.9, 0, 0)), (1.75, (-1.82, 0, 0)), (D, (-1.85, 0, 0))])

# ================================================================ 4. gold bars stack
def _bar(name, parent, loc, rz=0.0, txt=True):
    g = M_gold()
    nd = node(name, parent, loc, (0, 0, rz))
    taper_box(name + '_ingot', .118, .053, .1, .036, .03, (0, 0, 0), g, nd, .003)
    if txt:
        e = mat('GB_Engrave', 0xb88a30, 1, .35)
        text_mesh(name + '_t1', 'FINE GOLD', .0068, (0, -.003, .0302), e, nd, .0003, (0, 0, 0))
        text_mesh(name + '_t2', '999.9', .0085, (0, .0075, .0302), e, nd, .0003, (0, 0, 0))
        text_mesh(name + '_t3', '1 KG', .005, (0, -.012, .0302), e, nd, .0003, (0, 0, 0))
        rbox(name + '_stamp', (.09, .03, .0004), (0, -.002, .0301), mat('GB_Field', 0xe4b450, 1, .1), nd, .0002, 1)
    return nd

def gold_bars(rt):
    sq = 0
    for row, (n, z) in enumerate(((4, 0), (3, .03), (2, .06))):
        for i in range(n):
            for j, y in enumerate((-.03, .03)):
                x = (i - (n - 1) / 2) * .122
                rz = (0 if (row % 2 == 0) else 0) + random.Random(sq).uniform(-.02, .02); sq += 1
                _bar(f'bar{row}_{i}_{j}', rt, (x, y, z), rz, txt=(row == 2 or j == 0))
    top = _bar('bar_top', rt, (0, 0, .09), .04)
    D = 1.6
    clip(top, 'drop', 'location', [(0, (0, 0, .3)), (.55, (0, 0, .09)), (.65, (0, 0, .096)), (.75, (0, 0, .09)), (D, (0, 0, .09))])
    clip(top, 'drop', 'rotation_euler', [(0, (0, 0, .6)), (.55, (0, 0, .04)), (D, (0, 0, .04))])
    rest(1.6)
gold_bars.keep_origin = True

# ================================================================ 5. perfume bottle
def perfume_bottle(rt):
    juice = mat('PF_Juice', 0xe9a54a, 0, .02, transm=.85, ior=1.36)
    g = M_gold()
    # thick-walled faceted body (outer crystal, inner juice lathe with fewer facets)
    outer = [(0, 0), (.028, 0), (.032, .006), (.034, .045), (.03, .062), (.012, .07), (.0085, .072), (0, .072)]
    lathe('bottle', outer, (0, 0, 0), M_crystal(), rt, 10, smooth=False)
    lathe('juice', [(0, .009), (.025, .009), (.028, .014), (.028, .045), (.024, .055), (0, .055)], (0, 0, 0), juice, rt, 10, smooth=False)
    cyl('collar', .0095, .009, (0, 0, .071), g, rt, 48, bev=.0008)
    knurl('collar_ribs', .0097, .006, (0, 0, .0725), g, rt, 72, .0004)
    # atomizer neck (spray head)
    sp = node('sprayer', rt, (0, 0, .08))
    cyl('pump', .0062, .012, (0, 0, 0), g, sp, 40, bev=.0006)
    cyl('pump_top', .007, .004, (0, 0, .012), g, sp, 40, bev=.0008)
    cyl('nozzle', .0012, .003, (0, -.006, .009), M_blackgloss(), sp, 12, rot=(math.pi / 2, 0, 0))
    tube('dip_tube', [Vector((0, 0, .079)), Vector((0, 0, .01)), Vector((.008, 0, .004))], .0008, mat('PF_Tube', 0xffffff, 0, .1, transm=.7), rt, 6)
    # faceted crystal cap beside the bottle
    cp = node('cap', rt, (.055, .01, 0))
    lathe('cap_crystal', [(0, 0), (.012, 0), (.022, .012), (.026, .03), (.016, .046), (0, .05)], (0, 0, 0), mat('PF_CapCrystal', 0xfff4e0, 0, 0, transm=1, ior=1.7), cp, 8, smooth=False)
    cyl('cap_ring', .0115, .004, (0, 0, -.0005), g, cp, 40)
    # engraved label plate
    lp = node('plate', rt, (0, -.0335, .028), (0, 0, 0))
    rbox('plate_gold', (.03, .0008, .011), (0, 0, 0), g, lp, .0003, 1)
    text_mesh('plate_txt', 'NUIT', .0055, (0, -.0006, -.002), M_blackgloss(), lp)
    # mist puffs (anim 'spray')
    mist = mat('PF_Mist', 0xffffff, 0, .9, alpha=.25, emit=0xfff2df, emit_s=.3)
    puffs = []
    for k in range(6):
        p = node(f'mist{k}', rt, (0, -.012, .089)); p.scale = (.01, .01, .01)
        sphere(f'mist_ball{k}', .012, (0, 0, 0), mist, p, 16, 10); puffs.append(p)
    D = 1.6
    clip(sp, 'spray', 'location', [(0, (0, 0, .08)), (.2, (0, 0, .08)), (.3, (0, 0, .0765)), (.45, (0, 0, .08)), (D, (0, 0, .08))])
    for k, p in enumerate(puffs):
        t0 = .3 + k * .03; y1 = -.06 - k * .025
        clip(p, 'spray', 'location', [(0, (0, -.012, .089)), (t0, (0, -.012, .089)), (t0 + .6, (random.Random(k).uniform(-.01, .01), y1, .095 + k * .004)), (D, (0, y1, .095))])
        clip(p, 'spray', 'scale', [(0, (.01,) * 3), (t0, (.01,) * 3), (t0 + .15, (1.2,) * 3), (t0 + .6, (2.2,) * 3), (t0 + .7, (.01,) * 3), (D, (.01,) * 3)])
    rest(.55)

# ================================================================ 6. rangefinder film camera
def film_camera(rt):
    lea = mat('FC_Leatherette', 0xffffff, 0, .7, tex='leather_black_col.jpg', rtex='leather_black_rgh.jpg', ntex='leather_black_nrm.jpg', nstr=1.2)
    ch, sat, blk = M_chrome(), M_satin(), M_blackgloss()
    W, Dp, H = .138, .032, .077
    rbox('body_core', (W, Dp, H * .78), (0, 0, H * .39), lea, rt, .012, 5)
    rbox('top_plate', (W - .002, Dp + .001, H * .24), (0, 0, H * .78 + H * .1), sat, rt, .006, 4)
    rbox('bottom_plate', (W - .002, Dp + .001, .006), (0, 0, .003), sat, rt, .004, 3)
    # viewfinder / rangefinder windows (front face y = -Dp/2)
    for (x, w, h) in ((-.045, .016, .011), (.012, .022, .012), (.045, .009, .009)):
        rbox(f'window_frame{x}', (w + .003, .002, h + .003), (x, -Dp / 2 - .0012, H * .87), M_blackgloss(), rt, .001, 2)
        rbox(f'window{x}', (w, .0015, h), (x, -Dp / 2 - .002, H * .87), mat('FC_Window', 0x3a4a5a, .3, .02, coat=1), rt, .0005, 1)
    text_mesh('brand', 'KURO', .007, (-.02, -Dp / 2 - .001, H * .93), M_blackgloss(), rt, .0003)
    # lens: mount, aperture ring, focus ring with tab, front ring, glass
    ln = node('lens', rt, (0, -Dp / 2, H * .42), (math.pi / 2, 0, 0))
    cyl('mount', .021, .004, (0, 0, 0), sat, ln, 64)
    knurl('aperture_ring', .019, .008, (0, 0, .004), blk, ln, 80, .0006)
    cyl('focus_ring', .0185, .01, (0, 0, .012), sat, ln, 64)
    for i in range(30):
        a = 2 * math.pi * i / 30
        box(f'focus_groove{i}', (.0006, .0012, .009), (math.cos(a) * .0188, math.sin(a) * .0188, .0165), blk, ln, rot=(0, 0, a))
    rbox('focus_tab', (.008, .006, .004), (0, -.021, .015), sat, ln, .0015, 2)
    lathe('front_barrel', [(.0175, .022), (.0175, .034), (.0165, .036), (.0135, .036), (.0128, .032)], (0, 0, 0), blk, ln, 64, close_top=False, close_bot=False)
    text_mesh('lens_txt', '50mm f/2', .0022, (0, -.0151, .035), mat('FC_Engr', 0xeeeeee, 0, .5), ln, .0002, (0, 0, 0))
    lathe('lens_glass', [(0, .029), (.0128, .03), (.0128, .031), (0, .0335)], (0, 0, 0), mat('FC_LensCoat', 0x1d2b3a, .2, .02, coat=1), ln, 48)
    # top controls: shutter speed dial, release button (animated), advance lever (animated), rewind knob, hot shoe
    tz = H * .78 + H * .2
    knurl('speed_dial', .0095, .006, (.03, 0, tz), sat, rt, 48, .0006)
    cyl('speed_dial_top', .009, .0012, (.03, 0, tz + .006), blk, rt, 48)
    rb = node('release', rt, (.046, -.004, tz))
    cyl('release_collar', .0045, .004, (0, 0, 0), sat, rb, 32)
    btn = node('release_btn', rb, (0, 0, .004))
    cyl('release_button', .0028, .003, (0, 0, 0), ch, btn, 24)
    adv = node('advance', rt, (.052, .008, tz + .003))
    cyl('advance_hub', .005, .003, (0, 0, 0), sat, adv, 32)
    ap = [(0, 0), (.006, -.001), (.014, -.004), (.019, -.008), (.021, -.011), (.019, -.013)]
    ext = extrude_shape('advance_lever', [(x, y) for x, y in ap] + [(x - .003, y + .003) for x, y in reversed(ap)], .002, sat, adv)
    ext.rotation_euler = (math.pi / 2, 0, 0); ext.location = (0, 0, .0025)
    knurl('rewind_knob', .008, .007, (-.05, 0, tz), sat, rt, 40, .0006)
    rbox('hot_shoe', (.018, .016, .003), (-.01, 0, tz + .0015), sat, rt, .001, 1)
    # strap lugs
    for sx in (-1, 1):
        torus(f'strap_lug{sx}', .004, .0011, (sx * (W / 2 + .002), 0, H * .82), sat, rt, 24, 8, (0, math.pi / 2, 0))
    D = 1.8
    clip(btn, 'shoot', 'location', [(0, (0, 0, .004)), (.3, (0, 0, .004)), (.36, (0, 0, .0022)), (.5, (0, 0, .004)), (D, (0, 0, .004))])
    clip(adv, 'shoot', 'rotation_euler', [(0, (0, 0, 0)), (.7, (0, 0, 0)), (1.05, (0, 0, 2.3)), (1.4, (0, 0, 0)), (D, (0, 0, 0))])

# ================================================================ 7. sneakers pair
_SOLE = [(.0, -.155), (.022, -.152), (.038, -.135), (.045, -.1), (.046, -.05), (.041, .0), (.038, .04), (.042, .085), (.04, .12), (.028, .14), (.0, .148),
         (-.026, .142), (-.04, .118), (-.044, .08), (-.04, .03), (-.036, -.02), (-.04, -.08), (-.04, -.12), (-.03, -.145)]

def _sole_ob(name, pts, z0, h, m, parent, inset=0.0, bev=.004):
    c = Vector((sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)))
    P = [(c.x + (x - c.x) * (1 - inset), c.y + (y - c.y) * (1 - inset)) for x, y in pts]
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, z0)) for x, y in P]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    nv = [g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=Vector((0, 0, h)), verts=nv)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = from_bm(name, bm, m, parent); bevel(o, bev, 3, 50); shade(o, True, 40); return o

def _wrap_strip(name, poly, side, target, m, parent, off=.0009, th=.0012, res=14):
    """flat polygon (y,z) on the shoe's side plane, subdivided and shrinkwrapped onto the upper"""
    bm = bmesh.new()
    vs = [bm.verts.new((side * .08, y, z)) for y, z in poly]
    f = bm.faces.new(vs)
    bmesh.ops.triangulate(bm, faces=[f])
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=res, use_grid_fill=True)
    o = from_bm(name, bm, m, parent)
    sw = o.modifiers.new('sw', 'SHRINKWRAP'); sw.target = target; sw.wrap_method = 'PROJECT'; sw.use_project_x = True
    sw.use_negative_direction = True; sw.use_positive_direction = True; sw.offset = off
    solidify(o, th, 1)
    shade(o, True, 60)
    return o

def _slice(pts, y):
    xs = []
    for i in range(len(pts)):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
        if (y0 - y) * (y1 - y) <= 0 and y0 != y1:
            xs.append(x0 + (x1 - x0) * (y - y0) / (y1 - y0))
    return (min(xs), max(xs)) if xs else (0, 0)

_HP = [(-.155, .012), (-.13, .036), (-.09, .052), (-.05, .066), (-.01, .08), (.03, .09), (.08, .096), (.12, .097), (.15, .09)]
def _h(y):
    for (y0, h0), (y1, h1) in zip(_HP[:-1], _HP[1:]):
        if y0 <= y <= y1:
            t = (y - y0) / (y1 - y0); t = t * t * (3 - 2 * t); return h0 + (h1 - h0) * t
    return _HP[0][1] if y < _HP[0][0] else _HP[-1][1]

def _upper_loft(name, pts, m, parent, NU=46, NV=36):
    ymin = min(p[1] for p in pts) + .003; ymax = max(p[1] for p in pts) - .003
    verts, faces, grid = [], [], []
    for i in range(NU):
        t = i / (NU - 1); y = ymin + (ymax - ymin) * (.5 - .5 * math.cos(math.pi * t))
        x0, x1 = _slice(pts, y); cx = (x0 + x1) / 2; hw = max(.002, (x1 - x0) / 2 * .96)
        h = _h(y); row = []
        for j in range(NV):
            a = math.pi * j / (NV - 1)
            c, sn = math.cos(a), math.sin(a)
            xx = cx + hw * math.copysign(abs(c) ** .7, c); zz = h * abs(sn) ** .55
            row.append(len(verts)); verts.append((xx, y, zz))
        grid.append((y, row))
    for i in range(NU - 1):
        y = (grid[i][0] + grid[i + 1][0]) / 2
        op = 0.0
        if .028 < y < .14: op = .95 * math.sin(math.pi * (y - .028) / .112) ** .5
        for j in range(NV - 1):
            a = math.pi * (j + .5) / (NV - 1)
            if abs(a - math.pi / 2) < op: continue
            faces.append((grid[i][1][j], grid[i][1][j + 1], grid[i + 1][1][j + 1], grid[i + 1][1][j]))
    # close the toe and heel ends with a fan
    for k in (0, NU - 1):
        r = grid[k][1]; c = len(verts); y = grid[k][0]
        verts.append((sum(verts[v][0] for v in r) / NV, y, _h(y) * .4))
        for j in range(NV - 1): faces.append((r[j], r[j + 1], c) if k else (r[j + 1], r[j], c))
    o = mesh_obj(name, verts, faces, m, parent, smooth=True)
    solidify(o, .0035, 1); subsurf(o, 1); uv_box(o, .05)
    return o

def _sneaker(rt, name, loc, rz, mirror=False):
    from a_hero2 import sculpt, E
    from mathutils.bvhtree import BVHTree
    s = -1 if mirror else 1
    nd = node(name, rt, loc, (0, 0, rz))
    pts = [(x * s, y) for x, y in _SOLE]
    if mirror: pts = pts[::-1]
    white = mat('SN_Midsole', 0xf3f1ec, 0, .55, ntex='concrete_nrm.jpg', nstr=.15)
    gum = mat('SN_Gum', 0x8a5a2b, 0, .7)
    _sole_ob(name + '_outsole', pts, 0, .008, gum, nd, 0, .002)
    ms = _sole_ob(name + '_midsole', pts, .008, .024, white, nd, .02, .006)
    up = mat('SN_Upper', 0xffffff, 0, .75, tex='fabric_gray_col.jpg', ntex='fabric_gray_nrm.jpg', nstr=.8)
    u = _upper_loft(name + '_upper', pts, up, nd)
    u.location.z += .03
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = u.evaluated_get(dg).to_mesh()
    vv = [u.matrix_world @ v.co for v in me.vertices]
    inv = nd.matrix_world.inverted()
    bvh = BVHTree.FromPolygons([tuple(inv @ v) for v in vv], [tuple(p.vertices) for p in me.polygons])
    u.evaluated_get(dg).to_mesh_clear()
    def surf(x, y):
        h = bvh.ray_cast(Vector((x, y, .3)), Vector((0, 0, -1)))
        return h[0] if h[0] is not None else Vector((x, y, .1))
    navy = mat('SN_Overlay', 0x1d2a44, 0, .45, ntex='leather_black_nrm.jpg', nstr=.4)
    suede = mat('SN_Suede', 0xd9d2c4, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=1.0)
    # overlays wrapped on the surface: toe cap, heel counter, side swoop (both sides), eyestay
    for side in (-1, 1):
        _wrap_strip(f'{name}_heel{side}', [(.075, .034), (.128, .034), (.128, .1), (.1, .097), (.075, .07)], side, u, navy, nd)
        _wrap_strip(f'{name}_swoop{side}', [(-.07, .05), (-.02, .056), (.04, .068), (.09, .085), (.065, .066), (.0, .049), (-.06, .043)], side, u, navy, nd, .0012)
    # laces + eyelets snapped to the vamp surface
    lace = mat('SN_Lace', 0xf6f6f4, 0, .8)
    for i in range(6):
        y = -.082 + i * .017
        pa, pb = surf(-.019, y), surf(.019, y + .012)
        mid = (pa + pb) / 2; mid.z += .006
        tube(f'{name}_lace{i}', [pa + Vector((0, 0, .002)), mid, pb + Vector((0, 0, .002))], .0021, lace, nd, 8)
        for sx, p in ((-1, pa), (1, pb)):
            torus(f'{name}_eyelet{i}{sx}', .0032, .0009, tuple(p + Vector((0, 0, .0006))), M_satin(), nd, 16, 6)
    # tongue rising out of the opening + bow
    t0, t1 = surf(0, -.05), surf(0, .0)
    tp = bezier_pts([tuple(t0 + Vector((0, 0, .001))), tuple(t0 + Vector((0, .03, .02))), tuple(t1 + Vector((0, .015, .03))), (0, t1.y + .045, t1.z + .04)], 16)
    tv, tf = [], []
    for i, pnt in enumerate(tp):
        w = .017 + .004 * math.sin(math.pi * i / 16)
        tv += [(pnt.x - w, pnt.y, pnt.z - .002 * (1 - i / 16)), (pnt.x + w, pnt.y, pnt.z - .002 * (1 - i / 16))]
        if i: tf.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
    tg = mesh_obj(name + '_tongue', tv, tf, suede, nd, smooth=True); solidify(tg, .005, 0); subsurf(tg, 1)
    # padded collar following the foot opening edge
    from math import sin, cos, pi
    ymin = min(p[1] for p in pts) + .003; ymax = max(p[1] for p in pts) - .003
    L, R = [], []
    for k in range(30):
        y = .03 + .108 * k / 29
        op = .95 * math.sin(math.pi * (y - .028) / .112) ** .5
        x0, x1 = _slice(pts, y); cx = (x0 + x1) / 2; hw = (x1 - x0) / 2 * .96; h = _h(y)
        for side, lst in ((-1, L), (1, R)):
            a = pi / 2 + side * op; c, sn = cos(a), sin(a)
            lst.append(Vector((cx + hw * math.copysign(abs(c) ** .7, c), y, h * abs(sn) ** .55 + .03)))
    tube(name + '_collar', L + R[::-1], .0048, navy, nd, 10, closed=True)
    bz = t1 + Vector((0, 0, .008))
    for sx in (-1, 1):
        tube(f'{name}_bow{sx}', bezier_pts([tuple(bz), (bz.x + sx * .028, bz.y - .01, bz.z + .012), (bz.x + sx * .03, bz.y + .018, bz.z + .006), tuple(bz)], 16), .0021, lace, nd, 8)
        tube(f'{name}_lace_end{sx}', [bz, bz + Vector((sx * .01, -.02, -.03)), bz + Vector((sx * .014, -.03, -.05))], .002, lace, nd, 8)
    hz = surf(0, .145)
    rbox(name + '_heel_tab', (.018, .006, .028), (0, .148, hz.z - .004), navy, nd, .002, 2)
    return nd

def sneakers_pair(rt):
    _sneaker(rt, 'shoe_l', (-.06, 0, 0), .08, False)
    _sneaker(rt, 'shoe_r', (.065, .03, 0), -.12, True)
sneakers_pair.keep_origin = False

# ================================================================ 8. structured handbag
def handbag(rt):
    L = mat('HB_Leather', 0x6a1420, 0, .35, ntex='leather_black_nrm.jpg', nstr=.6, coat=.25)   # burgundy pebbled
    g = M_gold()
    W, Dp, H = .27, .12, .2
    taper_box('bag_body', W, Dp, W * .82, Dp * .55, H, (0, 0, 0), L, rt, .02)
    # side gussets seams
    st = mat('HB_Stitch', 0xe8d6c0, 0, .8)
    for sx in (-1, 1):
        for i in range(18):
            t = i / 17; x = sx * (W / 2 - (W - W * .82) / 2 * t) * .97; z = .012 + t * (H - .03)
            box(f'seam{sx}_{i}', (.001, .0012, .005), (x, -Dp / 2 + (Dp - Dp * .55) / 2 * t - .0006, z), st, rt)
    # flap hinged at back-top
    fl = node('flap', rt, (0, -Dp * .55 / 2, H))
    fp = [(-W * .41, 0), (W * .41, 0), (W * .41, -.02), (W * .3, -.1), (0, -.122), (-W * .3, -.1), (-W * .41, -.02)]
    flap = extrude_shape('flap_panel', fp, .008, L, fl, bev=.003)
    ang = -math.atan2((Dp - Dp * .55) / 2, H)
    flap.location = (0, -.005, 0); flap.rotation_euler = (ang, 0, 0)
    # turn-lock clasp near the flap tip
    zc = -.105
    cl = node('clasp', fl, (0, -.011 + zc * math.tan(-ang), zc), (ang, 0, 0))
    rbox('clasp_plate', (.04, .006, .025), (0, 0, 0), g, cl, .003, 3)
    tk = node('turnlock', cl, (0, -.004, 0))
    rbox('turn_knob', (.012, .006, .02), (0, 0, 0), g, tk, .004, 3)
    # top handle with gold hardware
    hp = bezier_pts([(-.07, 0, H + .005), (-.07, 0, H + .1), (.07, 0, H + .1), (.07, 0, H + .005)], 30)
    tube('top_handle', hp, .007, L, rt, 14)
    for sx in (-1, 1):
        torus(f'd_ring{sx}', .01, .0022, (sx * .07, 0, H + .008), g, rt, 32, 10, (0, math.pi / 2, 0))
        rbox(f'tab{sx}', (.018, .012, .016), (sx * .07, 0, H - .004), L, rt, .003, 2)
    # chain strap drooping behind
    links = []
    pts = bezier_pts([(-W * .42, Dp * .3, H * .9), (-W * .3, Dp * .6, H * .15), (W * .3, Dp * .6, H * .15), (W * .42, Dp * .3, H * .9)], 46)
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]; mid = (a + b) / 2; d = (b - a)
        q = Vector((1, 0, 0)).rotation_difference(d)
        ln = torus(f'chain{i}', .007, .0016, tuple(mid), g, rt, 16, 6)
        e = q.to_euler(); e.rotate_axis('X', (i % 2) * math.pi / 2); ln.rotation_euler = e; ln.scale = (1.35, .8, 1)
    for sx in (-1, 1): torus(f'strap_ring{sx}', .009, .002, (sx * W * .42, Dp * .3, H * .9), g, rt, 24, 8, (math.pi / 2, 0, 0))
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'feet{sx}{sy}', .006, .004, (sx * .1, sy * .04, -.004), g, rt, 20)
    D = 2.0
    clip(tk, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (.6, (0, math.pi / 2, 0)), (D, (0, math.pi / 2, 0))])
    clip(fl, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.7, (0, 0, 0)), (1.5, (-2.0, 0, 0)), (D, (-2.0, 0, 0))])

# ================================================================ 9. wine bottle + glasses (pour)
def wine_bottle_glasses(rt):
    gl = mat('WN_BottleGlass', 0x1d3a1c, 0, .03, transm=.92, ior=1.5)
    wine = mat('WN_Wine', 0x5a0a16, 0, .03, transm=.75, ior=1.34)
    bt = node('bottle', rt, (-.09, .04, 0))
    prof = [(0, .008), (.012, .004), (.036, 0), (.0375, .006), (.0375, .21), (.034, .235), (.02, .26), (.0145, .285), (.0145, .305), (.0158, .31), (.0158, .318), (.0, .318)]
    lathe('bottle_glass', prof, (0, 0, 0), gl, bt, 64)
    lathe('bottle_wine', [(0, .012), (.034, .006), (.034, .18), (0, .18)], (0, 0, 0), wine, bt, 48)
    lathe('foil', [(.0152, .27), (.0162, .275), (.0162, .319), (0, .3195)], (0, 0, 0), mat('WN_Foil', 0x7a1220, .9, .3), bt, 48)
    # label: partial cylinder
    verts, faces = [], []; n = 36; a0, a1 = -2.2, 2.2
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n - math.pi / 2
        for z in (.07, .16): verts.append((math.cos(a) * .0382, math.sin(a) * .0382, z))
        if i: faces.append((2 * i - 2, 2 * i, 2 * i + 1, 2 * i - 1))
    lab = mesh_obj('label', verts, faces, mat('WN_Label', 0xefe6cf, 0, .8, ntex='paper_old_col.jpg', nstr=.05), bt, smooth=True)
    text_mesh('label_name', 'CHATEAU KURO', .0075, (0, -.0386, .13), mat('WN_LabelInk', 0x1a1410, 0, .6), bt, .0002)
    text_mesh('label_year', '2019', .009, (0, -.0386, .1), mat('WN_LabelGold', 0xb8902c, 1, .3), bt, .0002)
    text_mesh('label_sub', 'GRAND CRU', .0045, (0, -.0386, .085), mat('WN_LabelInk', 0x1a1410, 0, .6), bt, .0002)
    # wine glasses: thin-walled bowls via outer+inner profile in one lathe
    def wglass(name, loc, fill):
        g = node(name, rt, loc)
        p = [(0, 0), (.036, 0), (.037, .002), (.004, .006), (.0035, .09), (.012, .1), (.036, .13), (.043, .17), (.04, .21), (.0385, .21), (.0415, .17), (.0345, .131), (.011, .1015), (0, .1012)]
        lathe(name + '_glass', p, (0, 0, 0), M_glass(), g, 64)
        lq = node(name + '_liquid', g, (0, 0, .1015))
        lathe(name + '_wine', [(0, 0), (.011, .0003), (.0335, .03), (.0395, .068), (0, .068)], (0, 0, 0), wine, lq, 48)
        lq.scale = (1, 1, fill)
        return g, lq
    g1, l1 = wglass('glass_a', (.03, -.02, 0), .55)
    g2, l2 = wglass('glass_b', (.11, .03, 0), .05)
    # cork on the table + corkscrew
    cyl('cork', .0115, .044, (.02, .1, .0115), mat('WN_Cork', 0xb48a5a, 0, .85, ntex='sponge_nrm.jpg', nstr=.4), rt, 32, rot=(0, math.pi / 2, .3))
    D = 3.0
    # pour into glass_b: bottle lifts, tilts toward it, level rises
    p0 = (-.09, .04, 0); p1 = (-.196, .03, .305)
    clip(bt, 'pour', 'location', [(0, p0), (.5, (-.14, .035, .16)), (.9, p1), (2.1, p1), (2.6, (-.14, .035, .16)), (D, p0)])
    clip(bt, 'pour', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, .6, 0)), (.9, (0, 1.75, 0)), (2.1, (0, 1.75, 0)), (2.6, (0, .6, 0)), (D, (0, 0, 0))])
    clip(l2, 'pour', 'scale', [(0, (1, 1, .05)), (1.0, (1, 1, .05)), (2.1, (1, 1, .5)), (D, (1, 1, .5))])
    # stream (thin cylinder scaled in z)
    stn = node('stream', rt, (.11, .03, .248)); stn.scale = (1, 1, .001)
    cyl('stream_wine', .0028, -.135, (0, 0, 0), wine, stn, 16)
    clip(stn, 'pour', 'scale', [(0, (1, 1, .001)), (.95, (1, 1, .001)), (1.05, (1, 1, 1)), (2.05, (1, 1, 1)), (2.15, (1, 1, .001)), (D, (1, 1, .001))])
    rest(0)
wine_bottle_glasses.keep_origin = True

# ================================================================ 10. terrarium
def terrarium(rt):
    br = mat('TR_Brass', 0xb08a3e, 1, .3, rtex='rough_metal.jpg')
    R, H = .13, .22
    sides = 6
    top = [(math.cos(2 * math.pi * i / sides) * R, math.sin(2 * math.pi * i / sides) * R) for i in range(sides)]
    # glass panes (hex prism + pyramid roof)
    lathe('glass_walls', [(0, 0), (R, 0), (R, H), (.0, H + .09)], (0, 0, 0), mat('TR_Glass', 0xffffff, 0, .01, transm=1, ior=1.45, double=True), rt, sides, smooth=False)
    # brass frame edges
    for i in range(sides):
        a, b = top[i], top[(i + 1) % sides]
        stick(f'post{i}', (a[0], a[1], 0), (a[0], a[1], H), .0035, br, rt, 8)
        stick(f'base_edge{i}', (a[0], a[1], 0), (b[0], b[1], 0), .0035, br, rt, 8)
        stick(f'top_edge{i}', (a[0], a[1], H), (b[0], b[1], H), .0035, br, rt, 8)
        stick(f'roof_edge{i}', (a[0], a[1], H), (0, 0, H + .09), .003, br, rt, 8)
    sphere('finial', .008, (0, 0, H + .094), br, rt, 20, 10)
    rr = R * .93
    # layered soil: pebbles, charcoal, soil (hex)
    lathe('layer_pebble', [(0, .002), (rr, .002), (rr, .025), (0, .025)], (0, 0, 0), mat('TR_Pebble', 0xffffff, 0, .7, tex='cobble_col.jpg', ntex='cobble_nrm.jpg'), rt, sides, smooth=False)
    lathe('layer_char', [(0, .025), (rr, .025), (rr, .035), (0, .035)], (0, 0, 0), mat('TR_Charcoal', 0x1b1a19, 0, .9), rt, sides, smooth=False)
    lathe('layer_soil', [(0, .035), (rr, .035), (rr, .055), (rr * .6, .065), (0, .07)], (0, 0, 0), mat('TR_Soil', 0xffffff, 0, .95, tex='dirt_col.jpg', ntex='dirt_nrm.jpg'), rt, sides, smooth=False)
    rnd = random.Random(7)
    moss = mat('TR_Moss', 0x4f7a2a, 0, .9, ntex='grass_nrm.jpg', nstr=.8)
    for k in range(14):
        a = rnd.uniform(0, 2 * math.pi); d = rnd.uniform(.02, .09)
        crumple(f'moss{k}', rnd.uniform(.012, .022), (math.cos(a) * d, math.sin(a) * d, .062), moss, rt, k, 2, .5).scale = (1, 1, .45)
    stone = mat('TR_Stone', 0xffffff, 0, .7, tex='stone_gray_col.jpg', ntex='stone_gray_nrm.jpg')
    for k, (x, y, r) in enumerate(((.05, -.03, .022), (-.04, .05, .016), (.065, .04, .012))):
        crumple(f'rock{k}', r, (x, y, .066), stone, rt, k + 20, 3, .3).scale = (1.2, 1, .8)
    # succulents: rosettes of fleshy leaves
    def rosette(name, loc, n, ln, col, tilt=.9, layers=3):
        nd = node(name, rt, loc)
        lm = mat(f'TR_Leaf_{name}', col, 0, .45, coat=.3)
        for L in range(layers):
            for i in range(n):
                a = 2 * math.pi * (i + L * .5) / n
                l = ln * (1 - L * .25)
                e = sphere(f'{name}_leaf{L}_{i}', 1, (0, 0, 0), lm, nd, 16, 8, (l * .32, l * .5, l * .14))
                pivot = Vector((math.cos(a) * l * .45, math.sin(a) * l * .45, .004 + L * .006))
                e.location = pivot; e.rotation_euler = (tilt - L * .3, 0, a - math.pi / 2)
                e.rotation_euler = Euler((0, 0, a + math.pi / 2)); e.rotation_euler.rotate_axis('X', -(tilt - L * .3))
        return nd
    rosette('echeveria', (-.02, -.035, .066), 9, .045, 0x8fb5a0)
    rosette('haworthia', (.035, .055, .066), 11, .03, 0x3c6b3a, 1.2)
    rosette('sedum', (-.06, .0, .066), 7, .022, 0xa7c46a, .7, 2)
    # tiny figurine: a little KURO sign stake
    stick('stake', (.06, -.065, .06), (.06, -.065, .1), .0012, mat('TR_Wood', 0x8a6034, 0, .7), rt, 6)
    rbox('sign', (.03, .003, .014), (.06, -.066, .1), mat('TR_Wood', 0x8a6034, 0, .7), rt, .001, 1)

# ================================================================ 11. car key fob
def car_key_fob(rt):
    from a_hero2 import sculpt, E
    body = mat('KF_Body', 0x0c0c0e, 0, .18, coat=1)
    ch = M_chrome()
    el = [E((0, 0, .008), .03, (.95, 1.75, .3)), E((0, .03, .008), .026, (.95, 1.0, .34))]
    b = sculpt('fob_body', el, rt, body, .0012, uv=.03, smooth_it=10)
    # chrome bezel ring around the waist
    pts = []
    for i in range(64):
        a = 2 * math.pi * i / 64
        pts.append(Vector((math.cos(a) * .0285, math.sin(a) * .052 + .003, .0085)))
    tube('bezel', pts, .0016, ch, rt, 10, closed=True)
    # buttons: lock / unlock / trunk with icons
    btn_m = mat('KF_Button', 0x1a1a1d, 0, .45)
    icon = mat('KF_Icon', 0xdfe3e8, .2, .3)
    btns = []
    for i, (y, sym) in enumerate(((.022, 'L'), (.0, 'U'), (-.022, 'T'))):
        bn = node(f'button{i}', rt, (0, y, .017))
        cyl(f'btn{i}', .0085, .0025, (0, 0, 0), btn_m, bn, 40, bev=.0008)
        text_mesh(f'btn_icon{i}', sym, .006, (0, -.002, .0026), icon, bn, .0002, (0, 0, 0))
        btns.append(bn)
    # logo badge
    cyl('logo', .006, .0012, (0, -.042, .0145), ch, rt, 40)
    text_mesh('logo_k', 'K', .006, (0, -.044, .0158), M_blackgloss(), rt, .0002, (0, 0, 0))
    # key ring + tag
    torus('ring_loop', .0045, .0016, (0, .055, .008), ch, rt, 24, 8, (0, math.pi / 2, 0))
    torus('key_ring', .016, .0012, (0, .072, .008), ch, rt, 48, 8, (0, math.pi / 2 - .4, 0))
    rbox('leather_tag', (.018, .035, .003), (0, .096, .004), M_leather('brown'), rt, .003, 2)
    # LED
    led = mat('KF_LED', 0xff2a1a, 0, .3, emit=0xff2a1a, emit_s=0.0)
    ld = node('led', rt, (0, .04, .0155)); sphere('led_dot', .0013, (0, 0, 0), led, ld, 12, 6)
    D = 1.4
    clip(btns[0], 'press', 'location', [(0, (0, .022, .017)), (.2, (0, .022, .017)), (.28, (0, .022, .0155)), (.45, (0, .022, .017)), (D, (0, .022, .017))])
    # LED blink via scale (glTF can't animate emission) -> a glow ball that grows
    gl = node('led_glow', rt, (0, .04, .0155)); gl.scale = (.01,) * 3
    sphere('led_glow_ball', .004, (0, 0, 0), M_glow('KF_Glow', 0xff3a20, 6), gl, 16, 8)
    clip(gl, 'press', 'scale', [(0, (.01,) * 3), (.3, (.01,) * 3), (.35, (1,) * 3), (.6, (1,) * 3), (.65, (.01,) * 3), (.8, (.01,) * 3), (.85, (1,) * 3), (1.1, (1,) * 3), (1.15, (.01,) * 3), (D, (.01,) * 3)])
car_key_fob.keep_origin = False

# ================================================================ 12. tube radio (cathedral)
def tube_radio(rt):
    wd = M_walnut(); br = M_brass()
    W, Dp, H = .3, .17, .38
    # arched cabinet outline (front view, x,z)
    arch = [(-W / 2, 0), (W / 2, 0), (W / 2, H * .55)]
    for i in range(25):
        a = math.pi * i / 24
        arch.append((W / 2 * math.cos(a), H * .55 + (H * .45) * math.sin(a)))
    arch.append((-W / 2, H * .55))
    cab = extrude_shape('cabinet', arch, Dp, wd, rt, bev=.008)
    uv_box(cab, .3)
    # inset front panel + grille cloth
    inner = [(x * .78, .05 + z * .8) for x, z in arch]
    cloth = extrude_shape('grille_cloth', inner, .004, mat('TR_Cloth', 0xc8ab78, 0, .95, tex='fabric_gray_col.jpg', ntex='fabric_gray_nrm.jpg', nstr=.9), rt)
    cloth.location = (0, -Dp / 2 - .0005, 0)
    # fretwork: gothic bars over cloth
    darkwd = mat('TR_DarkWood', 0xffffff, 0, .4, tex='wood_dark_col.jpg', ntex='wood_dark_nrm.jpg', coat=.5)
    for i in range(-3, 4):
        x = i * .03
        ztop = .05 + (H * .55 + H * .45 * math.sqrt(max(0, 1 - (x / (W / 2 * .78)) ** 2))) * .8 - .02
        rbox(f'fret{i}', (.008, .012, ztop - .16), (x, -Dp / 2 - .004, .16 + (ztop - .16) / 2), darkwd, rt, .002, 2)
    for k in range(3):
        pts = arc_pts((0, -Dp / 2 - .006, H * .55 * .8 + .05), .085 + k * .012, .15, math.pi - .15, 20, 'xz')
        tube(f'fret_arc{k}', pts, .003, darkwd, rt, 8)
    # lower band with dial window and knobs
    rbox('dial_band', (W * .86, .02, .1), (0, -Dp / 2 - .006, .075), darkwd, rt, .006, 3)
    rbox('dial_bezel', (.12, .012, .045), (0, -Dp / 2 - .016, .085), br, rt, .004, 3)
    dial_face = mat('TR_DialFace', 0xf2d79a, 0, .4, emit=0xffb04a, emit_s=.6)
    rbox('dial_face', (.105, .004, .032), (0, -Dp / 2 - .022, .085), dial_face, rt, .002, 2)
    for i in range(11):
        x = -.045 + i * .009
        box(f'tick{i}', (.0008, .001, .006 if i % 2 == 0 else .003), (x, -Dp / 2 - .0245, .092), M_blackmatte(), rt)
    text_mesh('dial_txt', '55  70  90  110  140  160', .0042, (0, -Dp / 2 - .0245, .079), M_blackmatte(), rt, .0002)
    needle = node('needle', rt, (-.045, -Dp / 2 - .025, .085))
    box('needle_bar', (.0012, .001, .03), (0, 0, 0), mat('TR_Needle', 0xc01a10, 0, .4), needle)
    for sx, z in ((-1, .06), (0, .045), (1, .06)):
        if sx == 0: continue
        kn = node(f'knob{sx}', rt, (sx * .1, -Dp / 2 - .016, z), (math.pi / 2, 0, 0))
        lathe(f'knob_body{sx}', [(0, 0), (.019, 0), (.019, .008), (.016, .018), (.006, .022), (0, .022)], (0, 0, 0), M_blackgloss(), kn, 48)
        knurl(f'knob_grip{sx}', .0192, .008, (0, 0, .0), M_blackgloss(), kn, 40, .0008)
        cyl(f'knob_cap{sx}', .007, .0015, (0, 0, .022), br, kn, 32)
    # glow behind the dial (tubes warming up) — scale anim
    glow = node('tube_glow', rt, (0, -Dp / 2 - .0245, .085)); glow.scale = (.01, 1, .01)
    rbox('glow_plate', (.104, .0006, .031), (0, 0, 0), M_glow('TR_DialGlow', 0xffb050, 2.5), glow, .001, 1)
    for sx in (-1, 1): rbox(f'foot{sx}', (.04, Dp * .9, .012), (sx * .11, 0, -.006), darkwd, rt, .003, 2)
    D = 3.0
    clip(needle, 'tune', 'location', [(0, (-.045, -Dp / 2 - .025, .085)), (.8, (-.045, -Dp / 2 - .025, .085)), (1.8, (.02, -Dp / 2 - .025, .085)), (2.2, (.012, -Dp / 2 - .025, .085)), (D, (.012, -Dp / 2 - .025, .085))])
    k1 = [o for o in rt.children_recursive if o.name == 'knob1'][0]
    clip(k1, 'tune', 'rotation_euler', [(0, (math.pi / 2, 0, 0)), (.8, (math.pi / 2, 0, 0)), (2.2, (math.pi / 2, 0, -3.5)), (D, (math.pi / 2, 0, -3.5))])
    clip(glow, 'tune', 'scale', [(0, (.01, 1, .01)), (.2, (.01, 1, .01)), (.9, (1, 1, 1)), (D, (1, 1, 1))])
    rest(2.5)

for _f in (fountain_pen, leather_briefcase, perfume_bottle, film_camera, handbag, terrarium, tube_radio):
    _f.keep_origin = False

def _grounded(fn):
    def w(rt):
        fn(rt)
        bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
        mn = Vector((1e9,) * 3); mx = -mn
        for o in rt.children_recursive:
            if o.type != 'MESH': continue
            for c in o.bound_box:
                p = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, p)); mx = Vector(map(max, mx, p))
        off = node('offset', rt, (-(mn.x + mx.x) / 2, -(mn.y + mx.y) / 2, -mn.z))
        for o in list(rt.children):
            if o is off: continue
            o.parent = off
    w.keep_origin = True
    return w

for _k in ('typewriter', 'fountain_pen', 'leather_briefcase', 'perfume_bottle', 'film_camera', 'sneakers_pair', 'handbag', 'terrarium', 'car_key_fob', 'tube_radio'):
    globals()[_k] = _grounded(globals()[_k])

ASSETS = {'ka_typewriter': typewriter, 'ka_fountain_pen': fountain_pen, 'ka_leather_briefcase': leather_briefcase, 'ka_gold_bars': gold_bars,
          'ka_perfume_bottle': perfume_bottle, 'ka_film_camera': film_camera, 'ka_sneakers_pair': sneakers_pair, 'ka_handbag': handbag,
          'ka_wine_bottle_glasses': wine_bottle_glasses, 'ka_terrarium': terrarium, 'ka_car_key_fob': car_key_fob, 'ka_tube_radio': tube_radio}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
