"""Landmark 4: Gothic cathedral (real scale, ~95 m long incl. plaza, towers 70 m), walk-in.
Outside: twin west towers with lancets, louvred belfries, pinnacles, gargoyles and octagonal spires; portal with archivolts, tympanum and
gable; rose window; buttressed aisles with flying buttresses and pinnacles; steep lead roofs; half-round apse with tall windows.
Inside: compound piers and pointed arcades, triforium strip, clerestory, ribbed pointed vault with gold bosses, aisles with stained
glass, organ loft with pipe organ under the rose, pews, candle coronas, votive stands, font, pulpit, lectern, raised chancel with
communion rail, two angel statues and the altar in an apse of tall stained-glass windows.
Clips: 'illuminate' (stained glass lights up in a wave), 'open' (west doors), 'flicker' (all candles), 'glint' (angels),
'flythrough' (20 s: plaza -> portal -> down the nave -> look up into the vault -> turn back to the rose window).
Props alone: ka_church_pew, ka_cathedral_altar, ka_pulpit, ka_baptismal_font, ka_votive_stand, ka_candle_corona, ka_pipe_organ,
ka_stained_glass_window, ka_rose_window.  run: python3 a_lm_cathedral.py [name ...]"""
from lm_common import *
from a_museum import winged_statue

CST = lambda: mat('CathStone', 0xb3ab99, 0, .7)
CSTD = lambda: mat('CathStoneDark', 0x837a6a, 0, .75)
LEAD = lambda: mat('CathLeadRoof', 0x56616b, .35, .5)
WOOD = lambda: mat('PewOak', 0x4a2e1a, 0, .45, coat=.3)
LEADC = lambda: mat('LeadCame', 0x1c1c1e, .6, .5)
RED = lambda: mat('AltarRed', 0x8a1420, 0, .6)
FLAME = lambda: M_glow('CandleFlame', 0xffb050, 9)
WAX = lambda: mat('CandleWax', 0xf4eedc, 0, .5)
SG = lambda: [M_glow('SG_Blue', 0x2a4ed8, 3.2), M_glow('SG_Ruby', 0xc4202e, 3.2), M_glow('SG_Gold', 0xe6a826, 3.2),
              M_glow('SG_Green', 0x2f9a52, 3.2), M_glow('SG_Violet', 0x7432b0, 3.2)]
RZD = {'-y': 0, '+y': math.pi, '-x': -math.pi / 2, '+x': math.pi / 2}

def parch(cx, w, zs, rr=.7, n=10):
    """pointed (rr>.5) or round (rr=.5) arch outline in XZ, left springing -> apex -> right springing"""
    r = rr * w; ta = math.acos(max(-1, min(1, (r - w / 2) / r)))
    L = [(cx + w / 2 - r + r * math.cos(t), zs + r * math.sin(t)) for t in [math.pi + (ta - math.pi) * i / n for i in range(n + 1)]]
    R = [(cx - w / 2 + r + r * math.cos(t), zs + r * math.sin(t)) for t in [(math.pi - ta) * (1 - i / n) for i in range(n + 1)]]
    return L + R[1:]
def apex(w, zs, rr=.7):
    r = rr * w; return zs + r * math.sin(math.acos((r - w / 2) / r))

def plate(name, faces2d, depth, m, parent):
    """several convex XZ polygons sharing vertices -> one plate extruded along y (centred); robust for concave outlines"""
    import bmesh
    bm = bmesh.new(); V = {}
    def v(x, z):
        k = (round(x, 4), round(z, 4))
        if k not in V: V[k] = bm.verts.new((x, 0, z))
        return V[k]
    for f in faces2d:
        vs = []
        for x, z in f:
            vv = v(x, z)
            if not vs or vs[-1] is not vv: vs.append(vv)
        if len(vs) >= 3 and vs[0] is not vs[-1]: bm.faces.new(vs)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        if f.normal.y > 0: f.normal_flip()
    r = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
    nv = [g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=Vector((0, depth, 0)), verts=nv)
    bmesh.ops.translate(bm, vec=Vector((0, -depth / 2, 0)), verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = from_bm(name, bm, m, parent); shade(o, False); return o

def arch_faces(s0, s1, zb, top, cx, w, zs, rr):
    A = parch(cx, w, zs, rr)
    F = [[(s0, zb), (cx - w / 2, zb), (cx - w / 2, zs), (s0, zs)], [(cx + w / 2, zb), (s1, zb), (s1, zs), (cx + w / 2, zs)],
         [(s0, zs), (A[0][0], zs), (A[0][0], top), (s0, top)], [(A[-1][0], zs), (s1, zs), (s1, top), (A[-1][0], top)]]
    for a, b in zip(A[:-1], A[1:]): F.append([a, b, (b[0], top), (a[0], top)])
    return F

def wall_run(name, parent, bays, z0, top, op, thick, m):
    """wall in local XZ (x along the wall), extruded along local y; each bay (s0, s1) gets a pointed opening op=(w, zbot, zs, rr)"""
    for k, (s0, s1) in enumerate(bays):
        cx = (s0 + s1) / 2
        if op is None: box(f'{name}_b{k}', (s1 - s0, thick, top - z0), (cx, 0, (z0 + top) / 2), m, parent); continue
        w, zb, zs, rr = op
        if zb > z0 + 1e-6: box(f'{name}_sill{k}', (s1 - s0, thick, zb - z0), (cx, 0, (z0 + zb) / 2), m, parent)
        plate(f'{name}_b{k}', arch_faces(s0, s1, zb, top, cx, w, zs, rr), thick, m, parent)

def lancet_glass(name, parent, cx, w, zbot, zs, rr=.7, seed=0, y=0.0):
    """stained-glass lancet in the parent's XZ plane: coloured panes, lead cames, roundel in the head"""
    g = glow_on(node(name, parent, (0, y, 0)), .3 + (seed % 17) * .09)
    pal = SG(); rnd = random.Random(seed)
    cols = 2 if w < 2 else 3; rows = max(2, int((zs - zbot) / .9))
    cw, rh = w / cols, (zs - zbot) / rows
    for i in range(cols):
        for j in range(rows):
            box(f'{name}_p{i}_{j}', (cw - .05, .02, rh - .05), (cx - w / 2 + (i + .5) * cw, 0, zbot + (j + .5) * rh), rnd.choice(pal), g)
        if i: box(f'{name}_mull{i}', (.06, .07, zs - zbot), (cx - w / 2 + i * cw, 0, (zs + zbot) / 2), LEADC(), g)
    for j in range(1, rows): box(f'{name}_bar{j}', (w, .07, .05), (cx, 0, zbot + j * rh), LEADC(), g)
    extrude_shape(f'{name}_head', parch(cx, w, zs, rr), .02, pal[(seed + 2) % 5], g)
    ap = apex(w, zs, rr); rz = zs + (ap - zs) * .42
    torus(f'{name}_roundel', w * .2, .035, (cx, 0, rz), LEADC(), g, 24, 6, rot=(math.pi / 2, 0, 0))
    cyl(f'{name}_roundel_g', w * .19, .03, (cx, .015, rz), pal[(seed + 4) % 5], g, 24, rot=(math.pi / 2, 0, 0))
    box(f'{name}_sillbar', (w, .07, .05), (cx, 0, zs), LEADC(), g)
    return g

def candle(name, parent, loc, h=.25, r=.025, seed=0):
    c = node(name, parent, loc)
    cyl(f'{name}_wax', r, h, (0, 0, 0), WAX(), c, 10)
    f = node(f'{name}_flame', c, (0, 0, h + .03))
    sphere(f'{name}_flame_s', r * .9, (0, 0, 0), FLAME(), f, 8, 6, (1, 1, 2.2))
    rnd = random.Random(seed)
    clip(f, 'flicker', 'scale', cyck(.9 + rnd.random() * .5, [(1, 1, 1), (.85, .85, 1.18), (1.08, 1.08, .9), (.92, .92, 1.1)]))
    return c

# ------------------------------------------------------------------ props
def church_pew(rt, L=4.2):
    box('pw_seat', (L, .42, .06), (0, 0, .45), WOOD(), rt, bev=.01)
    box('pw_back', (L, .05, .5), (0, -.22, .78), WOOD(), rt, bev=.01)
    box('pw_shelf', (L - .1, .14, .03), (0, -.3, .82), WOOD(), rt)
    box('pw_kneeler', (L - .1, .18, .1), (0, -.55, .1), RED(), rt, bev=.02)
    box('pw_rail', (L, .05, .05), (0, -.22, 1.05), WOOD(), rt, bev=.01)
    for s in (-1, 1):
        e = extrude_shape(f'pw_end{s}', [(-.62, 0), (.25, 0), (.25, .5), (.1, .55), (-.15, .95), (-.25, 1.12), (-.35, 1.08), (-.45, .95), (-.62, .9)], .06, WOOD(), rt)
        e.rotation_euler = (0, 0, math.pi / 2); e.location = (s * L / 2, 0, 0)
        sphere(f'pw_knob{s}', .05, (s * L / 2, -.28, 1.13), WOOD(), rt, 10, 6)
church_pew.keep_origin = True

def cathedral_altar(rt):
    for k in range(3): box(f'al_step{k}', (4.2 - k * .5, 2.4 - k * .4, .15), (0, 0, .075 + k * .15), CST(), rt, bev=.02)
    box('al_block', (3.0, 1.1, 1.0), (0, 0, .95), mat('HeroMarble', 0xf1ebdf, 0, .45, coat=.15), rt, bev=.03)
    box('al_top', (3.2, 1.25, .08), (0, 0, 1.49), mat('HeroMarble', 0xf1ebdf, 0, .45, coat=.15), rt, bev=.02)
    box('al_cloth', (3.22, 1.27, .02), (0, 0, 1.54), mat('AltarLinen', 0xf6f2e8, 0, .8), rt)
    box('al_frontal', (1.6, .02, .7), (0, -.64, 1.05), RED(), rt)
    for k in range(3): box(f'al_frontal_band{k}', (1.6, .025, .05), (0, -.65, .75 + k * .3), GOLD(), rt)
    cr = node('al_cross', rt, (0, .3, 1.55))
    box('al_cross_v', (.08, .08, 1.0), (0, 0, .55), GOLD(), cr, bev=.01)
    box('al_cross_h', (.5, .08, .08), (0, 0, .75), GOLD(), cr, bev=.01)
    lathe('al_cross_base', [(.18, 0), (.15, .05), (.06, .12), (.05, .06)], (0, 0, 0), GOLD(), cr, 16)
    for k, x in enumerate((-1.35, -.95, -.55, .55, .95, 1.35)):
        lathe(f'al_stick{k}', [(.07, 0), (.03, .05), (.02, .25), (.045, .3), (.02, .32)], (x, .35, 1.55), GOLD(), rt, 14)
        candle(f'al_candle{k}', rt, (x, .35, 1.87), .35 - abs(x) * .08, .022, k)
    bk = node('al_missal', rt, (.4, -.2, 1.56), (0, 0, .25))
    box('al_missal_s', (.36, .26, .05), (0, 0, .025), RED(), bk)
    box('al_missal_pages', (.34, .24, .03), (0, 0, .06), mat('AltarLinen', 0xf6f2e8, 0, .8), bk)
    rest(0)
cathedral_altar.keep_origin = True

def pulpit(rt):
    lathe('pu_column', [(.45, 0), (.3, .15), (.25, 1.3), (.6, 2.0), (0.6, 2.05), (0, 2.05)], (0, 0, 0), CST(), rt, 8, smooth=False)
    cp = lathe('pu_cup', [(.95, 2.05), (1.0, 2.15), (1.0, 3.1), (1.1, 3.2), (1.1, 3.28), (.9, 3.28), (.9, 2.2), (0, 2.2)], (0, 0, 0), WOOD(), rt, 8, smooth=False)
    cp.rotation_euler = (0, 0, math.pi / 8)
    for k in range(8):
        a = (k + .5) * math.pi / 4
        nd = node(f'pu_panel{k}', rt, (math.cos(a) * 1.02, math.sin(a) * 1.02, 2.65), (0, 0, a + math.pi / 2))
        extrude_shape(f'pu_panel_s{k}', [(-.25, -.35)] + parch(0, .5, .2, .7, 6) + [(.25, -.35)], .03, GOLD(), nd).location = (0, -.01, 0)
    box('pu_desk', (.6, .4, .05), (0, -.85, 3.35), WOOD(), rt).rotation_euler = (.35, 0, 0)
    stair = node('pu_stair', rt, (0, 0, 0))
    for k in range(9): box(f'pu_step{k}', (.32, .7, .1 + k * .23), (1.15 + (8 - k) * .3, 0, (.1 + k * .23) / 2 + .1), WOOD(), stair)
    tube('pu_stair_rail', [(1.15 + (8 - k) * .3, .35, 1.1 + k * .23) for k in range(9)], .025, BRASS_(), stair, 6)
    stick('pu_canopy_post', (0, 1.05, 3.28), (0, 1.05, 5.6), .08, WOOD(), rt, 8)
    lathe('pu_canopy', [(1.25, 5.6), (1.25, 5.75), (.9, 6.0), (.2, 6.6), (0, 6.7)], (0, 0, 0), WOOD(), rt, 8, smooth=False).rotation_euler = (0, 0, math.pi / 8)
    sphere('pu_canopy_dove', .12, (0, 0, 6.8), GOLD(), rt, 12, 8)
pulpit.keep_origin = True
BRASS_ = lambda: mat('MuseumBrass', 0xb8903a, 1, .28)

def baptismal_font(rt):
    lathe('ft_base', [(.7, 0), (.7, .15), (.45, .25), (.3, .3), (.28, .75), (.55, .85), (.75, 1.0), (.8, 1.1), (.68, 1.1), (.6, 1.0), (0, 1.0)], (0, 0, 0), CST(), rt, 8, smooth=False)
    cyl('ft_water', .62, .02, (0, 0, .96), mat('FontWater', 0x6fa8c8, 0, .02, transm=.8, alpha=.6, ior=1.33), rt, 24)
    cv = node('ft_cover', rt, (0, 0, 1.1))
    lathe('ft_cover_s', [(.8, 0), (.8, .1), (.5, .25), (.15, .9), (0, 1.1)], (0, 0, 0), WOOD(), cv, 8, smooth=False)
    sphere('ft_cover_knob', .07, (0, 0, 1.15), GOLD(), cv, 10, 6)
    clip(cv, 'open', 'location', [(0, (0, 0, 1.1)), (.5, (0, 0, 1.1)), (2.0, (0, 0, 2.3)), (3, (0, 0, 2.3))])
    rest(0)
baptismal_font.keep_origin = True

def votive_stand(rt):
    for k in range(3):
        box(f'vs_tier{k}', (1.6, .5 - k * .1, .05), (0, k * .14, .8 + k * .22), mat('CastIron', 0x232326, .7, .5), rt)
        for j in range(8):
            x = -.7 + j * .2
            cyl(f'vs_cup{k}_{j}', .035, .06, (x, k * .14, .825 + k * .22), mat('VotiveGlass', 0xc0202a, 0, .1, transm=.6, alpha=.7), rt, 10)
            candle(f'vs_c{k}_{j}', rt, (x, k * .14, .83 + k * .22), .03, .025, k * 8 + j)
    for s in (-1, 1): box(f'vs_leg{s}', (.05, .5, .8), (s * .75, 0, .4), mat('CastIron', 0x232326, .7, .5), rt)
    box('vs_box', (.3, .2, .25), (0, -.25, .55), mat('CastIron', 0x232326, .7, .5), rt)
    rest(0)
votive_stand.keep_origin = True

def candle_corona(rt, chain=2.0):
    """origin at the hook; ring hangs `chain` m below"""
    stick('cc_chain', (0, 0, 0), (0, 0, -chain), .015, mat('CastIron', 0x232326, .7, .5), rt, 6)
    hd = node('cc_ring', rt, (0, 0, -chain - .9))
    for k in range(4):
        a = k * math.pi / 2
        stick(f'cc_strap{k}', (0, 0, .9), (math.cos(a) * 1.2, math.sin(a) * 1.2, 0), .012, mat('CastIron', 0x232326, .7, .5), hd, 4)
    torus('cc_band', 1.2, .05, (0, 0, 0), GOLD(), hd, 48, 8)
    torus('cc_band2', 1.2, .03, (0, 0, -.12), GOLD(), hd, 48, 6)
    for k in range(12):
        a = k * math.pi / 6
        cyl(f'cc_pan{k}', .06, .02, (math.cos(a) * 1.2, math.sin(a) * 1.2, .05), GOLD(), hd, 10)
        candle(f'cc_c{k}', hd, (math.cos(a) * 1.2, math.sin(a) * 1.2, .07), .22, .025, k)
    clip(hd, 'sway', 'rotation_euler', cyck(6, [(0, 0, 0), (.015, .01, 0), (0, 0, 0), (-.015, -.01, 0)]))
    rest(0)
candle_corona.keep_origin = True

def pipe_organ(rt):
    """organ case with three pipe towers; origin at the floor centre of the case front"""
    box('og_case', (8.0, 1.0, 6.2), (0, .5, 3.1), WOOD(), rt, bev=.03)
    box('og_console', (2.0, .8, 1.1), (0, -.7, .55), WOOD(), rt, bev=.02)
    for k in range(4): box(f'og_manual{k}', (1.5, .2, .03), (0, -.95 + k * .1, 1.12 + k * .08), mat('Ivory', 0xf2ecd8, 0, .4), rt)
    box('og_bench', (1.5, .4, .5), (0, -1.5, .25), WOOD(), rt)
    for k in range(8): cyl(f'og_stop{k}', .025, .06, (-.8 + k * .23 if k < 4 else .1 + (k - 4) * .23, -.32, 1.5), mat('Ivory', 0xf2ecd8, 0, .4), rt, 8, rot=(math.pi / 2, 0, 0))
    PIPE = mat('OrganPipe', 0xd7d9dc, 1, .18)
    for t, (cx, n, hmax) in enumerate(((-2.8, 7, 4.6), (0, 9, 5.4), (2.8, 7, 4.6))):
        tw = node(f'og_tower{t}', rt, (cx, -.05, 1.4))
        for k in range(n):
            u = (k - (n - 1) / 2); h = hmax - abs(u) * .45; x = u * .26
            cyl(f'og_pipe{t}_{k}', .11, h, (x, 0, .25), PIPE, tw, 16)
            lathe(f'og_foot{t}_{k}', [(.02, 0), (.11, .25)], (x, 0, 0), PIPE, tw, 16, close_bot=False, close_top=False)
            box(f'og_mouth{t}_{k}', (.12, .02, .1), (x, -.105, .4), mat('OrganMouth', 0x202022, .5, .5), tw)
        box(f'og_crest{t}', (n * .26 + .2, .4, .25), (0, .1, hmax + .4), WOOD(), tw, bev=.02)
        for s in (-1, 1): box(f'og_pilaster{t}{s}', (.18, .3, hmax + .4), (s * (n * .13 + .1), .1, (hmax + .4) / 2), WOOD(), tw)
        sphere(f'og_finial{t}', .14, (0, .1, hmax + .7), GOLD(), tw, 12, 8)
    for s in (-1, 1):
        for k in range(5): cyl(f'og_flat{s}_{k}', .07, 2.6 - k * .12, (s * (1.35 + k * .07), -.02, 2.4), PIPE, rt, 12)
pipe_organ.keep_origin = True

def stained_glass_window(rt, w=2.2, h=6.0, seed=3):
    fr = node('sw_frame', rt, (0, 0, 0))
    zs = h - w * .8
    extrude_shape('sw_surround', [(-w / 2 - .35, -.3)] + parch(0, w + .7, zs, .7) + [(w / 2 + .35, -.3)], .3, CST(), fr).location = (0, .2, 0)
    lancet_glass('sw_glass', fr, 0, w, 0, zs, .7, seed, y=0.0)
    finish(3.0)
stained_glass_window.keep_origin = True

def rose_window(rt, R=4.2, glow_t=.5):
    """in the XY plane of rt, facing +z; tracery, 16 coloured sectors, petals and hub"""
    pal = SG(); g = glow_on(node('rw_glass', rt, (0, 0, .45)), glow_t)
    for k in range(16):
        a0, a1 = k * math.pi / 8, (k + 1) * math.pi / 8
        vs = [(math.cos(a0 + (a1 - a0) * i / 6) * 1.05, math.sin(a0 + (a1 - a0) * i / 6) * 1.05, 0) for i in range(7)]
        vs += [(math.cos(a1 - (a1 - a0) * i / 6) * (R - .1), math.sin(a1 - (a1 - a0) * i / 6) * (R - .1), 0) for i in range(7)]
        mesh_obj(f'rw_sector{k}', vs, [tuple(range(14))], pal[k % 2 if k % 4 < 2 else 2 + (k // 4) % 3], g)
    cyl('rw_hub', 1.05, .02, (0, 0, -.01), pal[2], g, 32)
    torus('rw_rim', R, .2, (0, 0, .45), CST(), rt, 96, 10)
    torus('rw_hubring', 1.0, .12, (0, 0, .45), CST(), rt, 48, 8)
    for k in range(16):
        a = k * math.pi / 8 + math.pi / 16
        box(f'rw_spoke{k}', (.14, R - 1.0, .16), (math.cos(a) * (R + 1.0) / 2, math.sin(a) * (R + 1.0) / 2, .45), CST(), rt).rotation_euler = (0, 0, a - math.pi / 2)
        torus(f'rw_foil{k}', .5, .06, (math.cos(a + math.pi / 16) * (R - .75), math.sin(a + math.pi / 16) * (R - .75), .45), CST(), rt, 24, 6)
    for k in range(8):
        a = k * math.pi / 4
        torus(f'rw_petal{k}', .62, .07, (math.cos(a) * 2.1, math.sin(a) * 2.1, .45), CST(), rt, 32, 6)
    for k in range(6): torus(f'rw_hubfoil{k}', .32, .04, (math.cos(k * math.pi / 3) * .5, math.sin(k * math.pi / 3) * .5, .45), CST(), rt, 20, 5)

def rose_window_prop(rt):
    fr = node('rwp_frame', rt, (0, 0, 4.9), (math.pi / 2, 0, 0))
    square_ring('rwp_wall', fr, 4.9, 4.2, 0, .9, CST())
    rose_window(fr)
    finish(3.0)
rose_window_prop.keep_origin = True

def tower_lancet(name, parent, loc, face, w, h, rr=.75, kind='glass', glow_t=1.0):
    """gothic window on a wall facing `face`, origin at the window bottom centre"""
    g = node(name, parent, loc, (0, 0, RZD[face]))
    zs = h - w * .7
    extrude_shape(f'{name}_surround', [(-w / 2 - .32, -.2)] + parch(0, w + .64, zs, rr) + [(w / 2 + .32, -.2)], .3, CSTD(), g).location = (0, -.12, 0)
    extrude_shape(f'{name}_hood', parch(0, w + .9, zs, rr), .12, CST(), g).location = (0, -.3, 0)
    extrude_shape(f'{name}_hood_in', parch(0, w + .64, zs, rr), .14, CSTD(), g).location = (0, -.3, 0)
    extrude_shape(f'{name}_open', [(-w / 2, 0)] + parch(0, w, zs, rr) + [(w / 2, 0)], .05, mat('CathDarkGlass', 0x141a24, .2, .15, coat=1), g).location = (0, -.33, 0)
    if kind == 'louvre':
        for k in range(int(zs / .4)): box(f'{name}_louvre{k}', (w - .1, .05, .3), (0, -.42, .25 + k * .4), LEAD(), g).rotation_euler = (.55, 0, 0)
    else:
        box(f'{name}_mullion', (.1, .1, zs), (0, -.38, zs / 2), CSTD(), g)
        gl = glow_on(node(f'{name}_glow', g, (0, -.36, 0)), glow_t)
        extrude_shape(f'{name}_glow_s', [(-w / 2 + .05, .05)] + parch(0, w - .1, zs, rr) + [(w / 2 - .05, .05)], .01, M_glow('CathWindowWarm', 0xffc880, 2.5), gl)
    return g

def pinnacle(name, parent, loc, s=1.0, h=4.0):
    p = node(name, parent, loc); p.scale = (s,) * 3
    lathe(f'{name}_s', [(.55, 0), (.55, .7), (.4, .85), (0, h)], (0, 0, 0), CST(), p, 4, smooth=False).rotation_euler = (0, 0, math.pi / 4)
    for k in range(4):
        zz = 1.3 + k * (h - 1.6) / 4; rr = .4 * (1 - (zz - .85) / (h - .85)) + .08
        for a in range(4): sphere(f'{name}_crocket{k}_{a}', .09, (math.cos(a * math.pi / 2) * rr, math.sin(a * math.pi / 2) * rr, zz), CST(), p, 6, 4)
    sphere(f'{name}_finial', .13, (0, 0, h + .08), CST(), p, 8, 6)
    return p

# ------------------------------------------------------------------ the cathedral
NW, NH, VS = 6.0, 25.5, 21.0          # nave wall centre x, outer wall top, vault springing
Y0, Y1 = -30.0, 22.0                   # west facade plane (outer face), apse centre
def cathedral(rt):
    random.seed(11)
    box('ca_plaza', (80, 120, .2), (0, -18, -.1), mat('HeroPaving', 0xcdc3b2, 0, .7), rt)
    for k in range(3): box(f'ca_plinth_step{k}', (30 - k * .6, 1.0, .12), (0, Y0 - 2.2 + k * .5, .06 + k * .0), CSTD(), rt)
    bays = [(-22 + 5.5 * k, -22 + 5.5 * (k + 1)) for k in range(8)]
    piers = [b[0] for b in bays] + [bays[-1][1]]
    # floor
    box('ca_floor', (24, Y1 - Y0, .1), (0, (Y0 + Y1) / 2, -.05), mat('FloorMarbleA', 0xece4d4, 0, .18, coat=.6), rt)
    for i in range(-5, 5):
        for j in range(int((Y1 - Y0) / 1.2)):
            if (i + j) % 2: box(f'ca_tile{i}_{j}', (1.2, 1.2, .005), (i * 1.2 + .6, Y0 + .6 + j * 1.2, .002), mat('FloorMarbleB', 0x24453c, 0, .15, coat=.7), rt)
    cyl('ca_apse_floor', 6.2, .1, (0, Y1, -.1), mat('FloorMarbleA', 0xece4d4, 0, .18, coat=.6), rt, 48)
    # ---- nave walls: arcade + clerestory + upper band, with stained glass
    for s in (-1, 1):
        wn = node(f'ca_navewall{s}', rt, (s * NW, 0, 0), (0, 0, math.pi / 2))
        wall_run(f'ca_arcade{s}', wn, bays, 0, 10.0, (4.0, 0, 7.0, .7), .8, CST())
        box(f'ca_triforium_band{s}', (44, .8, .4), (0, 0, 10.2), CSTD(), wn)
        wall_run(f'ca_clere{s}', wn, bays, 10.0, VS, (3.0, 15.8, 18.6, .65), .8, CST())
        box(f'ca_upper{s}', (Y1 + 22 + 8, .8, NH - VS), ((Y1 - 30) / 2, 0, (VS + NH) / 2), CST(), wn)
        for k, (a, b) in enumerate(bays):
            lancet_glass(f'ca_cl_glass{s}_{k}', wn, (a + b) / 2, 3.0, 15.8, 18.6, .65, 100 + k * 2 + (s > 0))
            # triforium: four small arches per bay on the nave face
            for j in range(4):
                xx = a + .9 + j * 1.25
                tr = node(f'ca_trif{s}_{k}_{j}', wn, (0, s * .48, 0))
                tube(f'ca_trif_arch{s}_{k}_{j}', [(x, 0, z) for x, z in parch(xx, 1.0, 11.9, .7, 8)], .06, CSTD(), tr, 6)
                for e in (-1, 1): cyl(f'ca_trif_col{s}_{k}_{j}{e}', .06, 1.3, (xx + e * .5, 0, 10.6), CSTD(), tr, 8)
        for k, py in enumerate(piers):
            cyl(f'ca_pier{s}_{k}', .75, 6.6, (s * NW, py, 0), CST(), rt, 24)
            for a in range(4): cyl(f'ca_pier_shaft{s}_{k}_{a}', .2, 6.6, (s * NW + math.cos(a * math.pi / 2) * .78, py + math.sin(a * math.pi / 2) * .78, 0), CST(), rt, 10)
            box(f'ca_pier_cap{s}_{k}', (1.9, 1.9, .4), (s * NW, py, 6.8), CSTD(), rt, bev=.05)
            box(f'ca_pier_base{s}_{k}', (2.0, 2.0, .35), (s * NW, py, .175), CSTD(), rt, bev=.04)
            cyl(f'ca_vshaft{s}_{k}', .16, VS - 7.0, (s * (NW - .5), py, 7.0), CST(), rt, 10)
            box(f'ca_vshaft_cap{s}_{k}', (.5, .5, .25), (s * (NW - .5), py, VS - .1), CSTD(), rt)
    # ---- nave vault (pointed barrel with transverse, diagonal and ridge ribs, gold bosses)
    inner = parch(0, 2 * (NW - .4), VS, .65, 16); ztop = max(z for _, z in inner)
    outer = [(x * (NW - .05) / (NW - .4), z + .35) for x, z in inner]
    extrude_shape('ca_vault', inner + outer[::-1], Y1 - Y0 - .4, CST(), rt).location = (0, (Y0 + Y1) / 2 + .2, 0)
    rib = [(x * .98, z - .12) for x, z in inner]
    for k, py in enumerate(piers + [Y0 + .9]):
        tube(f'ca_trib{k}', [(x, py, z) for x, z in rib], .17, CSTD(), rt, 8)
    for k, (a, b) in enumerate(bays + [(-29.1, -22.0)]):
        for d in (0, 1):
            pts = [(x, (a if d == 0 else b) + ((b - a) if d == 0 else (a - b)) * (x + rib[0][0] * -1) / (2 * -rib[0][0]) * 1.0, z) for x, z in rib]
            tube(f'ca_drib{k}_{d}', pts, .13, CSTD(), rt, 8)
        sphere(f'ca_boss{k}', .38, (0, (a + b) / 2, ztop - .25), GOLD(), rt, 16, 10)
    tube('ca_ridge_rib', [(0, Y0 + .9, ztop - .15), (0, Y1, ztop - .15)], .12, CSTD(), rt, 8)
    # ---- apse: seven walls with tall windows, half-dome vault, ribs
    for k in range(7):
        a = (k + .5) * math.pi / 7
        an = node(f'ca_apsewall{k}', rt, (math.cos(a) * NW, Y1 + math.sin(a) * NW, 0), (0, 0, a + math.pi / 2))
        hw = NW * math.sin(math.pi / 14) + .05
        wall_run(f'ca_apse{k}', an, [(-hw, hw)], 0, VS, (1.7, 3.0, 15.5, .7), .8, CST())
        box(f'ca_apse_upper{k}', (2 * hw, .8, NH - VS), (0, 0, (VS + NH) / 2), CST(), an)
        lancet_glass(f'ca_apse_glass{k}', an, 0, 1.7, 3.0, 15.5, .7, 300 + k)
        ja = k * math.pi / 7
        cyl(f'ca_apse_buttress{k}', .55, NH - 4, (math.cos(ja) * (NW + .5), Y1 + math.sin(ja) * (NW + .5), 0), CST(), rt, 8)
        pinnacle(f'ca_apse_pin{k}', rt, (math.cos(ja) * (NW + .5), Y1 + math.sin(ja) * (NW + .5), NH - 4), .9, 4.5)
    ja = math.pi; cyl('ca_apse_buttress7', .55, NH - 4, (-(NW + .5), Y1, 0), CST(), rt, 8)
    prof = [(x, z) for x, z in inner if x >= -1e-6]
    for i in range(len(prof) - 1):
        (x0, z0), (x1, z1) = prof[i], prof[i + 1]
        tapered_shell(f'ca_apsevault{i}', rt, max(x0, .02), x0 + .35, max(x1, .02), x1 + .35, z0, z1, CST(), 0, math.pi, 24).location = (0, Y1, 0)
    for k in range(8):
        ja = k * math.pi / 7
        tube(f'ca_apse_rib{k}', [(math.cos(ja) * x * .98, Y1 + math.sin(ja) * x * .98, z - .12) for x, z in prof], .13, CSTD(), rt, 8)
    # ---- aisles: outer walls with stained glass, vaults, end walls, lean-to roofs, flying buttresses
    for s in (-1, 1):
        an = node(f'ca_aislewall{s}', rt, (s * 12.0, 0, 0), (0, 0, math.pi / 2))
        wall_run(f'ca_aisle{s}', an, bays, 0, 12.4, (3.0, 2.5, 7.6, .7), .8, CST())
        box(f'ca_aisle_plinth{s}', (44, 1.2, .6), (0, 0, .3), CSTD(), an)
        for k, (a, b) in enumerate(bays): lancet_glass(f'ca_ai_glass{s}_{k}', an, (a + b) / 2, 3.0, 2.5, 7.6, .7, 200 + k * 2 + (s > 0))
        ain = parch(s * 9.0, 5.2, 9.8, .55, 10)
        extrude_shape(f'ca_aisle_vault{s}', ain + [(s * 9.0 + (x - s * 9.0) * 1.04, z + .3) for x, z in ain][::-1], 44, CST(), rt)
        box(f'ca_aisle_end{s}', (5.6, .8, 12.4), (s * 9.0, Y1 + .4, 6.2), CST(), rt)
        rf = extrude_shape(f'ca_aisle_roof{s}', [(s * 12.9, 12.3), (s * 12.9, 12.55), (s * 6.4, 15.55), (s * 6.4, 15.3)], 45.6, LEAD(), rt)
        rf.location = (0, 0, 0)
        for k, py in enumerate(piers):
            box(f'ca_buttress{s}_{k}', (2.2, .9, 13.0), (s * 13.5, py, 6.5), CST(), rt, bev=.03)
            box(f'ca_buttress_up{s}_{k}', (1.2, .9, 5.6), (s * 14.0, py, 15.8), CST(), rt, bev=.03)
            pinnacle(f'ca_bpin{s}_{k}', rt, (s * 14.0, py, 18.6), 1.0, 4.5)
            fl = node(f'ca_flyer{s}_{k}', rt, (0, py, 0))
            bot = [(s * (6.6 + 6.8 * math.cos(t)), 18.0 + 2.2 * math.sin(t)) for t in [i / 10 * math.pi / 2 for i in range(11)]]
            pts = [(s * 13.4, 18.6), (s * 6.6, 22.2)] + bot[::-1]
            pts = pts if s > 0 else pts[::-1]
            extrude_shape(f'ca_flyer_s{s}_{k}', pts, .6, CST(), fl)
    # ---- roofs
    extrude_shape('ca_nave_roof', [(-NW - .9, NH), (NW + .9, NH), (0, NH + 11.0)], Y1 - Y0 - 1.3, LEAD(), rt).location = (0, (Y0 + Y1) / 2 + .65, 0)
    box('ca_nave_ridge', (.3, Y1 - Y0, .3), (0, (Y0 + Y1) / 2, NH + 11.0), GOLD(), rt)
    for s in (-1, 1): box(f'ca_parapet{s}', (.5, Y1 - Y0 - 8, .8), (s * (NW + .2), (Y0 + Y1) / 2 + 4, NH + .4), CSTD(), rt)
    tapered_shell('ca_apse_roof', rt, NW + .5, NW + .9, .02, .3, NH, NH + 11.0, LEAD(), 0, math.pi, 24).location = (0, Y1, 0)
    pinnacle('ca_crossing_fleche', rt, (0, Y1 - 3.0, NH + 9.5), 1.2, 9.0)
    # ---- west towers
    for s in (-1, 1):
        tx = s * 10.0; ty = Y0 + 4.0
        box(f'ca_tower{s}', (8.0, 8.0, 44.0), (tx, ty, 22.0), CST(), rt)
        for z in (12.0, 24.0, 33.5, 44.0): box(f'ca_tcourse{s}_{z}', (8.5, 8.5, .45), (tx, ty, z), CSTD(), rt, bev=.04)
        for cx_, cy_ in ((s * 6.0, Y0), (s * 14.0, Y0), (s * 14.0, Y0 + 8.0)):
            for j, (w, z0, z1) in enumerate(((1.6, 0, 14), (1.3, 14, 28), (1.0, 28, 42))):
                box(f'ca_tbut{s}_{cx_}_{cy_}_{j}', (w, w, z1 - z0), (cx_ + math.copysign(w / 2 - .3, cx_ - tx), cy_ + math.copysign(w / 2 - .3, cy_ - ty), (z0 + z1) / 2), CST(), rt, bev=.03)
            pinnacle(f'ca_tpin{s}_{cx_}_{cy_}', rt, (cx_, cy_, 44.2), 1.1, 5.5)
        pinnacle(f'ca_tpin{s}_in', rt, (s * 6.0, Y0 + 8.0, 44.2), 1.1, 5.5)
        for face, (fx, fy), zs_ in (('-y', (tx, Y0), (14.0, 25.5)), (('+x' if s > 0 else '-x'), (s * 14.0, ty), (14.0, 25.5)), ('+y', (tx, Y0 + 8.0), (25.5,))):
            for zz in zs_:
                for o in ((-1.6, 1.6) if zz < 20 else (0,)):
                    w, h = (1.3, 6.0) if zz < 20 else (1.8, 6.5)
                    loc = (fx + (o if face[1] == 'y' else 0), fy + (o if face[1] == 'x' else 0), zz)
                    tower_lancet(f'ca_twin{s}_{face}_{zz}_{o}', rt, loc, face, w, h, .75, 'glass', 1.4 + zz * .02)
        for face, (fx, fy) in (('-y', (tx, Y0)), ('+y', (tx, Y0 + 8.0)), ('-x', (tx - 4, ty)), ('+x', (tx + 4, ty))):
            for o in (-1.5, 1.5):
                loc = (fx + (o if face[1] == 'y' else 0), fy + (o if face[1] == 'x' else 0), 34.5)
                tower_lancet(f'ca_tbel{s}_{face}_{o}', rt, loc, face, 1.6, 8.0, .75, 'louvre')
            for gx in (-3.6, 3.6):   # gargoyles
                gp = (fx + (gx if face[1] == 'y' else 0), fy + (gx if face[1] == 'x' else 0), 43.3)
                gn = node(f'ca_garg{s}_{face}_{gx}', rt, gp, (0, 0, RZD[face]))
                box(f'ca_garg_body{s}_{face}_{gx}', (.35, 1.4, .35), (0, -.6, 0), CSTD(), gn).rotation_euler = (-.25, 0, 0)
                sphere(f'ca_garg_head{s}_{face}_{gx}', .28, (0, -1.35, .15), CSTD(), gn, 10, 7, (1, 1.3, .9))
                for w_ in (-1, 1): box(f'ca_garg_wing{s}_{face}_{gx}{w_}', (.5, .6, .06), (w_ * .3, -.5, .2), CSTD(), gn).rotation_euler = (0, w_ * .7, 0)
        for k in range(16):   # crenellated parapet
            a = k / 16
            for side in range(4):
                v = -3.7 + 7.4 * a
                p = [(tx + v, Y0 - .1), (tx + 4.1, ty + v), (tx - v, Y0 + 8.1), (tx - 4.1, ty - v)][side]
                if k % 2 == 0: box(f'ca_tcren{s}_{k}_{side}', (.45, .45, .9), (p[0], p[1], 44.65), CST(), rt)
        sp = lathe(f'ca_spire{s}', [(4.3, 44.2), (3.9, 45.0), (0, 70.0)], (tx, ty, 0), LEAD() if False else CST(), rt, 8, smooth=False)
        sp.rotation_euler = (0, 0, math.pi / 8)
        for e in range(8):
            a = e * math.pi / 4 + math.pi / 8 + math.pi / 8
            for k in range(9):
                zz = 46.5 + k * 2.5; rr = 3.9 * (1 - (zz - 45) / 25) + .12
                sphere(f'ca_spcrocket{s}_{e}_{k}', .16, (tx + math.cos(a - math.pi / 8) * rr, ty + math.sin(a - math.pi / 8) * rr, zz), CST(), rt, 6, 4)
        for face in ('-y', '+y', '-x', '+x'):
            d = {'-y': (0, -1), '+y': (0, 1), '-x': (-1, 0), '+x': (1, 0)}[face]
            ln = node(f'ca_lucarne{s}{face}', rt, (tx + d[0] * 3.3, ty + d[1] * 3.3, 46.4), (0, 0, RZD[face]))
            extrude_shape(f'ca_lucarne_s{s}{face}', [(-.7, 0), (.7, 0), (.7, 1.6), (0, 3.2), (-.7, 1.6)], 1.2, CST(), ln)
            extrude_shape(f'ca_lucarne_o{s}{face}', [(-.4, .2)] + parch(0, .8, 1.4, .7, 6) + [(.4, .2)], .05, mat('CathDarkGlass', 0x141a24, .2, .15, coat=1), ln).location = (0, -.62, 0)
        sphere(f'ca_spire_knop{s}', .4, (tx, ty, 70.2), GOLD(), rt, 14, 10)
        cr = node(f'ca_spire_cross{s}', rt, (tx, ty, 70.5))
        box(f'ca_spire_cross_v{s}', (.15, .15, 2.4), (0, 0, 1.2), GOLD(), cr)
        box(f'ca_spire_cross_h{s}', (1.2, .15, .15), (0, 0, 1.6), GOLD(), cr)
    # ---- west facade between the towers: portal, gallery, rose, gable
    fw = node('ca_facade', rt, (0, Y0 + .5, 0))
    wall_run('ca_facade_low', fw, [(-6.0, 6.0)], 0, 15.6, (4.4, 0, 6.5, .75), 1.0, CST())
    sq = node('ca_rose_frame', rt, (0, Y0 + 1.0, 20.5), (math.pi / 2, 0, 0))
    square_ring('ca_rose_wall', sq, 4.9, 4.2, 0, 1.0, CST())
    for s in (-1, 1): box(f'ca_rose_side{s}', (1.1, 1.0, 9.8), (s * 5.45, Y0 + .5, 20.5), CST(), rt)
    extrude_shape('ca_gable', [(-6.0, 25.4), (6.0, 25.4), (6.0, 26.4), (0, 37.0), (-6.0, 26.4)], 1.0, CST(), fw)
    extrude_shape('ca_gable_trim', [(-6.3, 26.2), (0, 37.4), (6.3, 26.2), (6.3, 26.6), (0, 37.9), (-6.3, 26.6)], 1.2, CSTD(), fw)
    rw = node('ca_rose', rt, (0, Y0 + .5, 20.5), (math.pi / 2, 0, 0))
    rose_window(node('ca_rose_in', rw, (0, 0, -.45)), 4.2, 1.0)
    torus('ca_rose_hood', 4.55, .25, (0, 0, .55), CSTD(), rw, 96, 8)
    # gallery of small arches above the portal
    for k in range(9):
        xx = -4.8 + k * 1.2
        cyl(f'ca_gal_col{k}', .09, 1.6, (xx - .6, Y0 - .15, 12.9), CSTD(), rt, 8)
        extrude_shape(f'ca_gal_arch{k}', [(xx - .55, 14.5)] + parch(xx, 1.1, 14.5, .7, 6) + [(xx + .55, 14.5)], .2, CSTD(), fw).location = (0, -.6, 0)
        st = node(f'ca_gal_statue{k}', rt, (xx, Y0 - .3, 12.9))
        cyl(f'ca_gal_statue_body{k}', .22, 1.1, (0, 0, 0), CSTD(), st, 10, r2=.15)
        sphere(f'ca_gal_statue_head{k}', .14, (0, 0, 1.25), CSTD(), st, 10, 6)
    cyl('ca_gal_col9', .09, 1.6, (5.4, Y0 - .15, 12.9), CSTD(), rt, 8)
    box('ca_gal_sill', (12, .8, .3), (0, Y0 - .2, 12.75), CSTD(), rt)
    box('ca_gal_top', (12, .8, .3), (0, Y0 - .2, 15.75), CSTD(), rt)
    # portal: archivolts, jamb colonnettes, tympanum, gable, flanking pinnacles, doors
    for k in range(4):
        w = 4.6 + k * .7; yy = Y0 - .1 - k * .45
        tube(f'ca_archivolt{k}', [(x, yy, z) for x, z in parch(0, w, 6.5, .75, 14)], .2, CSTD() if k % 2 else CST(), rt, 8)
        for s in (-1, 1):
            cyl(f'ca_jamb_col{k}{s}', .16, 6.5, (s * w / 2, yy, 0), CST(), rt, 10)
            box(f'ca_jamb_cap{k}{s}', (.45, .45, .25), (s * w / 2, yy, 6.4), CSTD(), rt)
            box(f'ca_jamb_wall{k}{s}', (.7, .5, 6.5), (s * (w / 2 + .25), yy - .05, 3.25), CST(), rt)
    extrude_shape('ca_tympanum', parch(0, 4.4, 6.9, .75), .2, CST(), rt).location = (0, Y0 + .3, 0)
    box('ca_lintel', (4.6, .6, .45), (0, Y0 + .3, 6.7), CSTD(), rt)
    mand = node('ca_mandorla', rt, (0, Y0 + .15, 8.3))
    sphere('ca_mandorla_s', .7, (0, 0, 0), GOLD(), mand, 24, 12, (.8, .15, 1.3))
    sphere('ca_mandorla_fig', .35, (0, -.1, .1), CST(), mand, 12, 8, (.7, .4, 1.6))
    extrude_shape('ca_wimperg', [(-3.9, 10.2), (3.9, 10.2), (3.9, 10.5), (0, 12.5), (-3.9, 10.5)], .4, CSTD(), rt).location = (0, Y0 - 1.65, 0)
    torus('ca_wimperg_trefoil', .45, .08, (0, Y0 - 1.9, 11.1), CST(), rt, 24, 6, rot=(math.pi / 2, 0, 0))
    for s in (-1, 1):
        box(f'ca_portal_pier{s}', (.9, 1.8, 10.6), (s * 4.3, Y0 - .9, 5.3), CST(), rt, bev=.03)
        pinnacle(f'ca_portal_pin{s}', rt, (s * 4.3, Y0 - .9, 10.6), .9, 4.0)
    DOORS = []
    for s in (-1, 1):
        dl = node(f'ca_door{s}', rt, (s * 2.2, Y0 + .55, 0))
        box(f'ca_door_leaf{s}', (2.2, .12, 6.45), (-s * 1.1, 0, 3.225), WOOD(), dl, bev=.02)
        for k in range(4): box(f'ca_door_strap{s}{k}', (2.0, .05, .1), (-s * 1.05, -.08, .8 + k * 1.6), mat('CastIron', 0x232326, .7, .5), dl)
        torus(f'ca_door_ring{s}', .12, .02, (-s * .25, -.1, 3.0), mat('CastIron', 0x232326, .7, .5), dl, 16, 6, rot=(math.pi / 2, 0, 0))
        clip(dl, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (2.6, (0, 0, -s * 1.5)), (3, (0, 0, -s * 1.5))])
        DOORS.append((dl, s))
    # ---- interior furnishing
    lo = node('ca_loft', rt, (0, 0, 0))
    box('ca_loft_floor', (11.2, 3.2, .4), (0, Y0 + 2.6, 7.8), WOOD(), lo)
    for s in (-1, 1):
        cyl(f'ca_loft_col{s}', .3, 7.6, (s * 3.6, Y0 + 4.0, 0), CST(), lo, 16)
    box('ca_loft_rail', (11.2, .12, .1), (0, Y0 + 4.15, 9.1), WOOD(), lo)
    for k in range(28): cyl(f'ca_loft_bal{k}', .05, 1.1, (-5.4 + k * .4, Y0 + 4.15, 8.0), WOOD(), lo, 8)
    place(pipe_organ, rt, 'ca_organ', (0, Y0 + 2.6, 8.0), math.pi, .85)
    for r_ in range(21):
        y = -16.5 + r_ * 1.08
        for s in (-1, 1): place(church_pew, rt, f'ca_pew{r_}_{s}', (s * 3.05, y, 0), 0, 1.0, L=3.9)
    box('ca_carpet', (1.6, 34.0, .01), (0, -10.0, .006), RED(), rt)
    place(baptismal_font, rt, 'ca_font', (-3.6, -24.6, 0))
    for s in (-1, 1): place(votive_stand, rt, f'ca_votive{s}', (s * 10.4, -18.0, 0), s * math.pi / 2)
    for k, y in enumerate((-14.0, -3.0)): place(candle_corona, rt, f'ca_corona{k}', (0, y, ztop - .4), 0, 1.0, chain=ztop - .4 - 9.5)
    # chancel
    box('ca_chancel', (11.2, Y1 - 12.0, .6), (0, (Y1 + 12.0) / 2, .3), CST(), rt)
    cyl('ca_chancel_apse', NW - .4, .6, (0, Y1, 0), CST(), rt, 48)
    for k in range(3): box(f'ca_chancel_step{k}', (11.2, .3, .2 * (k + 1)), (0, 11.4 - (2 - k) * .3 + .45, .1 * (k + 1)), CST(), rt)
    for k in range(26):
        if abs(-5.0 + k * .4) < .8: continue
        lathe(f'ca_rail_bal{k}', [(.06, 0), (.04, .1), (.07, .45), (.04, .8), (0.05, .85)], (-5.0 + k * .4, 12.6, .6), CST(), rt, 8)
    for s in (-1, 1): box(f'ca_rail_top{s}', (4.3, .22, .08), (s * 2.95, 12.6, 1.49), CST(), rt)
    place(cathedral_altar, rt, 'ca_altar', (0, Y1 + .8, .6))
    place(pulpit, rt, 'ca_pulpit', (-4.4, 9.2, 0), -math.pi / 2 + .5)
    ln = node('ca_lectern', rt, (4.2, 11.0, 0))
    lathe('ca_lectern_s', [(.35, 0), (.08, .2), (.06, 1.1), (.1, 1.2)], (0, 0, 0), BRASS_(), ln, 12)
    box('ca_lectern_desk', (.6, .45, .04), (0, 0, 1.3), BRASS_(), ln).rotation_euler = (.4, 0, 0)
    box('ca_lectern_book', (.5, .36, .05), (0, -.02, 1.35), RED(), ln).rotation_euler = (.4, 0, 0)
    for s in (-1, 1): place(winged_statue, rt, f'ca_angel{s}', (s * 4.6, 12.3, .6), math.pi + s * .3, .65)
    for s in (-1, 1):
        cs = node(f'ca_altar_candlestand{s}', rt, (s * 2.8, Y1 - 1.0, .6))
        lathe(f'ca_cstand_s{s}', [(.3, 0), (.08, .15), (.05, 1.5), (.14, 1.6), (.04, 1.62)], (0, 0, 0), BRASS_(), cs, 12)
        candle(f'ca_paschal{s}', cs, (0, 0, 1.62), .7, .05, 40 + s)
    sl = node('ca_sanctuary_lamp', rt, (3.0, Y1 - 3.0, 4.6))
    stick('ca_sl_chain', (0, 0, 0), (0, 0, ztop - 4.6 - .5), .01, BRASS_(), sl, 4)
    lathe('ca_sl_cup', [(.0, -.2), (.15, -.1), (.17, .05), (.1, .1)], (0, 0, 0), BRASS_(), sl, 16, close_top=False)
    g = glow_on(node('ca_sl_glow', sl, (0, 0, .02)), 2.2)
    sphere('ca_sl_glow_s', .1, (0, 0, 0), M_glow('SanctuaryRed', 0xff2a20, 7), g, 10, 6)
    # ---- fly-through
    U = math.pi / 2
    flycam(rt, [(0, (0, -86, 4.0), (U + .24, 0, 0)), (4, (0, -56, 3.8), (U + .15, 0, 0)), (6.5, (0, -40, 3.6), (U + .06, 0, 0)),
                (9, (0, -30.8, 3.4), (U + .04, 0, 0)), (11, (0, -19, 4.0), (U + .16, 0, 0)), (13.5, (0, -3, 5.5), (U + .5, 0, 0)),
                (16, (0, 9, 8.0), (U + 1.15, 0, 0)), (18, (0, 15.5, 9.5), (U + .7, 0, 1.6)), (20, (0, 17.0, 10.0), (U + .22, 0, math.pi))],
           [(d, 'rotation_euler', (0, 0, 0), (0, 0, -s * 1.5)) for d, s in DOORS], (5.0, 7.5))
    finish(3.0)
cathedral.keep_origin = True

ASSETS = {'ka_lm_cathedral': cathedral, 'ka_church_pew': church_pew, 'ka_cathedral_altar': cathedral_altar, 'ka_pulpit': pulpit,
          'ka_baptismal_font': baptismal_font, 'ka_votive_stand': votive_stand, 'ka_candle_corona': candle_corona, 'ka_pipe_organ': pipe_organ,
          'ka_stained_glass_window': stained_glass_window, 'ka_rose_window': rose_window_prop}
if __name__ == '__main__': run(ASSETS)
