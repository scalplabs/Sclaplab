"""Batch 38: scene-transition & reveal props. Each one is built to fill (or clear) the frame on cue, so a cut can hide behind it:
theater curtain, giant page turn, camera iris, roller shutter, paper tear, film projector, countdown leader, Korean folding screen,
venetian blinds, giant card flip, hanji sliding doors, CRT switch-off.  run: python3 a_transitions.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
from mathutils import Vector
from a_buildings import M_steel
from a_meta2 import M_brass, M_wood, M_dark_wood, M_glow, M_paper

KO = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
def ktext(name, s, size, loc, m, parent, depth=.002, rot=(math.pi / 2, 0, 0)):
    o = text(name, s, size, loc, m, parent, depth, rot=rot)
    try: o.data.font = bpy.data.fonts.load(KO, check_existing=True)
    except Exception: pass
    return o
def node(name, parent, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); link(o, parent); o.location = loc; o.rotation_euler = rot; return o
TEAL, MAG = 0x15aba4, 0xdb078f

def sheet(name, w, h, nx, nz, f, m, parent, thick=0.0):
    """grid sheet in the x-z plane; f(u, v) -> (x, y, z) with u, v in [0, 1]"""
    bm = bmesh.new(); vs = []
    for j in range(nz + 1):
        row = []
        for i in range(nx + 1): row.append(bm.verts.new(f(i / nx, j / nz)))
        vs.append(row)
    for j in range(nz):
        for i in range(nx): bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = from_bm(name, bm, m, parent)
    if thick:
        md = ob.modifiers.new('sol', 'SOLIDIFY'); md.thickness = thick; md.offset = 0
    shade(ob, True, 60)
    return ob

# ------------------------------------------------------------ theater curtain ('open' / 'close'), pleated velvet halves gather to the sides
def stage_curtain(rt):
    vel = mat('Velvet', 0x8c1424, 0, .75, coat=.0)
    gold = M_brass()
    W, H = 6.0, 4.2
    box('proscenium_top', (W + .8, .35, .6), (0, .15, H + .3), mat('Proscenium', 0x2a1a14, 0, .5), rt, bev=.02)
    for sx in (-1, 1): box(f'proscenium_{sx}', (.4, .35, H + .6), (sx * (W / 2 + .2), .15, (H + .6) / 2), mat('Proscenium', 0x2a1a14, 0, .5), rt, bev=.02)
    box('stage_floor', (W + .8, 2.0, .3), (0, -.6, -.15), mat('StageFloor', 0x6b4a2e, 0, .55), rt, bev=.01)
    # valance (fixed swag along the top)
    sheet('valance', W, .7, 72, 4, lambda u, v: (-W / 2 + u * W, .02 + .06 * math.sin(u * 2 * math.pi * 12), H - .65 + v * .7 - .18 * math.sin(u * math.pi * 6) ** 2 * (1 - v)),
          vel, rt, .02)
    tube('valance_trim', [(-W / 2 + u / 60 * W, -.03, H - .62 - .18 * math.sin(u / 60 * math.pi * 6) ** 2) for u in range(61)], .025, gold, rt, 8)
    for sx in (-1, 1):
        piv = node(f'curtain_{"L" if sx < 0 else "R"}', rt, (sx * W / 2, .08, 0))
        half = W / 2 + .1
        sheet(f'drape_{sx}', half, H, 48, 12,
              lambda u, v, sx=sx: (-sx * u * half, .07 * math.sin(u * 2 * math.pi * 9) * (1 + .3 * (1 - v)), v * (H - .05)), vel, piv, .025)
        tie = node(f'tieback_{sx}', rt, (sx * (W / 2 - .45), -.05, 1.3))
        torus(f'tassel_ring_{sx}', .08, .015, (0, 0, 0), gold, tie, 16, 8, rot=(math.pi / 2, 0, 0))
        cyl(f'tassel_{sx}', .05, .22, (0, 0, -.26), gold, tie, 12, r2=.015)
        clip(piv, 'open', 'scale', [(0, (1, 1, 1)), (2.2, (.16, 1, 1))])
        clip(piv, 'close', 'scale', [(0, (.16, 1, 1)), (2.2, (1, 1, 1))])
    rest(0)

# ------------------------------------------------------------ giant book page turn ('flip'): 4 hinged strips curl over the spine
def page_flip(rt):
    cover = mat('BookCover', 0x1d3b52, 0, .5); paper = M_paper(); ink = mat('Ink', 0x22262b, 0, .6)
    W, D = 1.6, 2.2
    for sx in (-1, 1):
        box(f'cover_{sx}', (W + .08, D + .1, .04), (sx * (W / 2 + .02), 0, .02), cover, rt, bev=.01)
        box(f'block_{sx}', (W - .04, D - .04, .16), (sx * W / 2, 0, .12), paper, rt, bev=.004)
        for k in range(9):
            box(f'line_{sx}_{k}', (W * .7, .018, .002), (sx * W / 2, .7 - k * .17, .201), ink, rt)
    cyl('spine', .05, D + .1, (0, -(D + .1) / 2, .05), cover, rt, 16, rot=(-math.pi / 2, 0, 0))
    # the turning page: 4 strips, each hinged to the previous, so it bends like paper
    p = node('page', rt, (0, 0, .205)); seg = W / 4; strips = []
    par = p
    for k in range(4):
        h = node(f'page_hinge{k}', par, (0 if k == 0 else seg, 0, 0))
        box(f'page_strip{k}', (seg + .002, D - .06, .006), (seg / 2, 0, 0), paper, h)
        if k in (1, 2):
            for j in range(4): box(f'page_ink{k}_{j}', (seg * .8, .018, .002), (seg / 2, .5 - j * .3, .004), ink, h)
        strips.append(h); par = h
    # total angle goes 0 -> pi; outer strips lag, then catch up (curl)
    T = [0, .4, .8, 1.2, 1.6]
    tot = [0, .5, 1.6, 2.8, math.pi]
    lag = [[0, .1, .35, .55, 0], [0, -.15, -.35, -.2, 0], [0, -.25, -.4, -.15, 0], [0, -.3, -.3, -.05, 0]]
    for k, h in enumerate(strips):
        keys = []
        for i, t in enumerate(T):
            a = (tot[i] + lag[0][i]) if k == 0 else lag[k][i]
            keys.append((t, (0, -a, 0)))
        clip(h, 'flip', 'rotation_euler', keys)
    rest(0)

# ------------------------------------------------------------ camera iris ('close' / 'open'): 9 blades slide in with a twist
def iris_wipe(rt):
    R = 1.5; n = 9
    house = mat('IrisHousing', 0x1c1e22, .6, .35)
    holder = node('iris', rt, (0, 0, R * 2.15 + .05))
    lathe('housing', [(R, -.08), (R * 2.15, -.08), (R * 2.15, .08), (R, .08), (R, -.08)], (0, 0, 0), house, holder, 96, smooth=False, close_top=False, close_bot=False)
    torus('lens_lip', R, .03, (0, 0, .08), mat('IrisLip', 0x3a3d42, .8, .3), holder, 96, 8)
    holder.rotation_euler = (math.pi / 2, 0, 0)
    for k in range(12):
        a = k / 12 * 2 * math.pi
        cyl(f'screw{k}', .05, .03, (math.cos(a) * (R * 1.9), math.sin(a) * (R * 1.9), .08), M_steel(), holder, 10)
    text('fstop', 'f/1.4', .25, (0, -(R * 1.55), .085), mat('Engrave', 0xd8d8d0, 0, .4), holder, rot=(0, 0, 0))
    blade_m = mat('IrisBlade', 0x6a6f78, .9, .25)
    sec = 2 * math.pi / n * 1.9
    for k in range(n):
        a = k / n * 2 * math.pi
        g = node(f'blade_rot{k}', holder, (0, 0, (k % 3) * .006 - .006), (0, 0, a))
        sl = node(f'blade{k}', g)
        pts = []
        for i in range(13):
            t = -sec / 2 + sec * i / 12; pts.append((math.cos(t) * R * 1.02, math.sin(t) * R * 1.02))
        for i in range(13):
            t = sec / 2 - sec * i / 12; pts.append((math.cos(t) * R * .08 + R * .02, math.sin(t) * R * .3))
        bm = bmesh.new(); vs = [bm.verts.new((x, y, 0)) for x, y in pts]; f = bm.faces.new(vs)
        r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=Vector((0, 0, .01)), verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); from_bm(f'blade_plate{k}', bm, blade_m, sl)
        clip(sl, 'close', 'location', [(0, (R * 1.05, 0, 0)), (1.2, (0, 0, 0))])
        clip(g, 'close', 'rotation_euler', [(0, (0, 0, a)), (1.2, (0, 0, a + .55))])
        clip(sl, 'open', 'location', [(0, (0, 0, 0)), (1.2, (R * 1.05, 0, 0))])
        clip(g, 'open', 'rotation_euler', [(0, (0, 0, a + .55)), (1.2, (0, 0, a))])
    rest(0)
iris_wipe.keep_origin = True

# ------------------------------------------------------------ roller shutter ('down' / 'up'), slats unroll from the housing
def roller_shutter(rt):
    W, H = 3.2, 2.6; sh = .1; n = int(H / sh)
    m = mat('ShutterSlat', 0xa9adb2, .75, .38); dark = mat('ShutterBox', 0x55595e, .5, .45)
    wall = mat('ShopWall', 0xd6cfc2, 0, .9)
    box('wall_L', (.6, .4, H + .7), (-(W / 2 + .3), .1, (H + .7) / 2), wall, rt)
    box('wall_R', (.6, .4, H + .7), ((W / 2 + .3), .1, (H + .7) / 2), wall, rt)
    box('housing', (W + .2, .42, .45), (0, -.02, H + .225), dark, rt, bev=.02)
    for sx in (-1, 1): box(f'guide{sx}', (.06, .08, H), (sx * (W / 2 + .02), -.08, H / 2), dark, rt)
    box('interior', (W, .05, H), (0, .32, H / 2), mat('ShopInside', 0x2c2a28, 0, .9), rt)
    box('sign', (W + .4, .08, .5), (0, -.22, H + .75), mat('SignBoard', TEAL, 0, .5), rt, bev=.02)
    ktext('sign_txt', '오늘 휴무', .3, (0, -.265, H + .64), mat('SignText', 0xffffff, 0, .5), rt)
    top = H + .05; D = H; Tt = 2.0
    for k in range(n):
        zk = H - (k + .5) * sh
        s = node(f'slat{k}', rt, (0, -.08, zk))
        box(f'slat_plate{k}', (W, .025, sh * .92), (0, 0, 0), m, s, bev=.006)
        box(f'slat_rib{k}', (W, .035, .012), (0, -.012, sh * .4), m, s)
        if k == n - 1:
            box('bottom_bar', (W, .06, .05), (0, 0, -sh / 2), dark, s)
            box('handle', (.3, .05, .03), (0, -.05, -.02), M_steel(), s)
        tk = Tt * max(0, 1 - (top - zk) / D)
        clip(s, 'down', 'location', [(0, (0, -.08, min(top, zk + D))), (tk, (0, -.08, top)), (Tt, (0, -.08, zk))], linear=True)
        clip(s, 'up', 'location', [(0, (0, -.08, zk)), (Tt - tk, (0, -.08, top)), (Tt, (0, -.08, min(top, zk + D)))], linear=True)
    rest(2.0)

# ------------------------------------------------------------ paper tear ('tear'): a sheet rips along a jagged line, halves fall apart
def paper_tear(rt):
    m = mat('TearPaper', 0xf6f2e8, 0, .85); edge = mat('TearFibre', 0xffffff, 0, .95); ink = mat('Ink', 0x22262b, 0, .6)
    W, H = 3.0, 2.0
    rnd = random.Random(7); jag = [(0, 0)]
    for k in range(1, 18): jag.append((rnd.uniform(-.12, .12) + .04 * math.sin(k), k / 18 * H))
    jag.append((0, H))
    for side, sx in (('L', -1), ('R', 1)):
        g = node(f'half_{side}', rt, (0, 0, .05))
        pts = [(x, z) for x, z in jag]
        pts = pts + [(sx * W / 2, H), (sx * W / 2, 0)] if sx > 0 else [(-W / 2, 0), (-W / 2, H)] + pts[::-1]
        if sx > 0: pts = pts[::-1]
        extrude_shape(f'paper_{side}', pts, .01, m, g)
        tube(f'fibre_{side}', [(x + sx * .012, -.006, z) for x, z in jag], .008, edge, g, 5)
        ktext(f'headline_{side}', '진짜' if sx < 0 else '이유', .3, (sx * W * .2, -.008, H * .84), mat('Headline', MAG, 0, .5), g)
        for j in range(5): box(f'text_{side}{j}', (W * .32, .004, .04), (sx * W * .27, -.007, H * .62 - j * .2), ink, g)
        clip(g, 'tear', 'location', [(0, (0, 0, .05)), (.3, (sx * .05, 0, .05)), (1.4, (sx * 1.6, -.2, -.6))])
        clip(g, 'tear', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, sx * .03, 0)), (1.4, (.2, sx * .5, sx * .2))])
    rest(0)

# ------------------------------------------------------------ film projector ('spin'): two reels turn, beam glows
def film_projector(rt):
    body = mat('ProjBody', 0x2b2d31, .5, .4); chrome = M_steel(); film = mat('FilmStrip', 0x15120f, 0, .5)
    box('table', (1.1, .7, .05), (0, 0, .75), M_dark_wood(), rt, bev=.01)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'leg{sx}{sy}', .025, .75, (sx * .48, sy * .3, 0), M_dark_wood(), rt, 10)
    box('body', (.36, .5, .32), (0, 0, .94), body, rt, bev=.03)
    box('vent', (.3, .01, .14), (0, -.255, .95), mat('Vent', 0x111111, .4, .5), rt)
    cyl('lens_barrel', .06, .22, (.18, 0, .96), chrome, rt, 24, rot=(0, math.pi / 2, 0))
    cyl('lens_glass', .052, .01, (.4, 0, .96), mat('LensGlass', 0x88aacc, 0, .05, transm=.6, ior=1.5), rt, 24, rot=(0, math.pi / 2, 0))
    beam = lathe('beam', [(.05, 0), (.75, 3.0)], (.41, 0, .96), mat('Beam', 0xfff3d0, 0, 1, emit=0xfff3d0, emit_s=.6, alpha=.12), rt, 32, smooth=True)
    beam.rotation_euler = (0, math.pi / 2 - .12, 0)
    for i, (x, z) in enumerate(((-.12, 1.32), (.08, 1.32))):
        arm = box(f'reel_arm{i}', (.03, .03, .26), (x * .5, 0, 1.13), chrome, rt)
        r = node(f'reel{i}', rt, (x * 1.6, 0, z), (math.pi / 2, 0, 0))
        torus(f'reel_rim{i}', .2, .012, (0, 0, 0), chrome, r, 40, 8)
        cyl(f'reel_film{i}', .15 if i == 0 else .09, .03, (0, 0, -.015), film, r, 40)
        cyl(f'reel_hub{i}', .03, .05, (0, 0, -.025), chrome, r, 16)
        for s in range(3):
            a = s / 3 * 2 * math.pi
            box(f'reel_spoke{i}_{s}', (.18, .025, .006), (math.cos(a) * .1, math.sin(a) * .1, .016), chrome, r).rotation_euler = (0, 0, a)
        clip(r, 'spin', 'rotation_euler', [(0, (math.pi / 2, 0, 0)), (2, (math.pi / 2, 0, -2 * math.pi))], linear=True)
    tube('film_path', [(-.19, .0, 1.2), (-.1, .0, 1.08), (0, 0, 1.1), (.1, 0, 1.08), (.13, 0, 1.25)], .006, film, rt, 4)
    clip(beam, 'spin', 'scale', [(0, (1, 1, 1)), (.08, (1, .97, .97)), (.16, (1, 1, 1))])
    rest(0)

# ------------------------------------------------------------ film countdown leader ('count'): sweep hand, 3-2-1 digits swap
def countdown(rt):
    g = node('leader', rt, (0, 0, 1.25), (math.pi / 2, 0, 0))
    cyl('backplate', 1.25, .03, (0, 0, -.04), mat('LeaderGrey', 0x9a968e, 0, .8), g, 64)
    line = mat('LeaderLine', 0x1a1a1a, 0, .6)
    for r in (.75, .95): torus(f'ring{r}', r, .015, (0, 0, 0), line, g, 64, 6)
    box('cross_h', (2.5, .02, .01), (0, 0, 0), line, g).rotation_euler = (math.pi / 2, 0, 0)
    box('cross_v', (.02, 2.5, .01), (0, 0, 0), line, g)
    sweep = node('sweep', g)
    pts = [(0, 0)] + [(math.cos(t / 20 * math.pi / 2) * 1.2, math.sin(t / 20 * math.pi / 2) * 1.2) for t in range(21)]
    bm = bmesh.new(); vs = [bm.verts.new((x, y, 0)) for x, y in pts]; bm.faces.new(vs)
    from_bm('sweep_wedge', bm, mat('SweepShade', 0x000000, 0, 1, alpha=.35), sweep).location.z = -.02
    clip(sweep, 'count', 'rotation_euler', [(t, (0, 0, -t * 2 * math.pi)) for t in range(4)], linear=True)
    dm = mat('LeaderDigit', 0x111111, 0, .5)
    for i, d in enumerate(('3', '2', '1')):
        dn = node(f'digit_{d}', g, (0, 0, .01))
        o = text(f'digit_{d}_glyph', d, 1.2, (0, -.42, 0), dm, dn, .02, rot=(0, 0, 0))
        on = [(0, (0, 0, 0))] if i else []
        keys = on + [(i, (0, 0, 0)), (i + .02, (1, 1, 1)), (i + .98, (1, 1, 1)), (i + 1, (0, 0, 0)), (3, (0, 0, 0))]
        keys = sorted({k[0]: k for k in keys}.values())
        clip(dn, 'count', 'scale', keys)
    rest(.5)

# ------------------------------------------------------------ Korean folding screen (byeongpung, 'unfold'): 6 hinged panels, ink mountains
def folding_screen(rt):
    frame = mat('ScreenFrame', 0x5a2e1c, 0, .45); silk = mat('ScreenSilk', 0xefe4c8, 0, .85)
    ink = mat('InkWash', 0x3a3d40, 0, .8); inkl = mat('InkWashLight', 0x8b9092, 0, .85); red = mat('Seal', 0xb3261e, 0, .6)
    W, H, n = .6, 1.8, 6
    par = rt; hs = []
    rnd = random.Random(5)
    for k in range(n):
        h = node(f'panel_hinge{k}', par, (0 if k == 0 else W, 0, 0))
        box(f'panel_frame{k}', (W, .035, H), (W / 2, 0, H / 2), frame, h, bev=.006)
        box(f'panel_silk{k}', (W - .08, .04, H - .2), (W / 2, 0, H / 2 + .02), silk, h)
        # a continuous ink landscape: ridge heights depend on global x
        for layer, (mm, base, amp) in enumerate(((inkl, .95, .35), (ink, .55, .3))):
            pts = [(W * .04 + (W * .92) * i / 12, 0) for i in range(13)]
            prof = []
            for i in range(13):
                gx = k * W + W * .04 + W * .92 * i / 12
                prof.append((W * .04 + W * .92 * i / 12, base + amp * (.5 + .5 * math.sin(gx * 2.3 + layer)) * (.6 + .4 * math.sin(gx * 5.1))))
            shape = [(W * .04, base - .25)] + prof + [(W * .96, base - .25)]
            extrude_shape(f'mount{k}_{layer}', shape, .004, mm, h).location = (0, -.022 - layer * .001, .15)
        if k == n - 1:
            box('seal', (.07, .006, .07), (W * .78, -.024, H * .78), red, h)
            ktext('poem', '산', .14, (W * .78, -.025, H * .68), ink, h)
        for z in (.25, H - .25): cyl(f'hinge_pin{k}_{z:.1f}', .012, .08, (0, 0, z - .04), M_brass(), h, 10)
        hs.append(h); par = h
    # folded: zig-zag closed (alternating ~pi); unfolded: gentle zig-zag
    for k, h in enumerate(hs):
        if k == 0:
            clip(h, 'unfold', 'rotation_euler', [(0, (0, 0, .2)), (1.6, (0, 0, .3))])
        else:
            s = 1 if k % 2 else -1
            clip(h, 'unfold', 'rotation_euler', [(0, (0, 0, s * 3.0)), (1.6, (0, 0, s * .55))])
    rest(1.6)

# ------------------------------------------------------------ venetian blinds ('tilt' open/closed, 'raise')
def venetian_blinds(rt):
    W, H = 1.6, 1.8; n = 30; sp = H / n
    slat = mat('BlindSlat', 0xf1efe9, .1, .45); dark = mat('BlindRail', 0xdedbd2, .1, .5)
    win = mat('WinFrame', 0xffffff, 0, .5)
    for sx in (-1, 1): box(f'frame{sx}', (.08, .12, H + .3), (sx * (W / 2 + .04), .08, (H + .3) / 2), win, rt)
    box('frame_top', (W + .16, .12, .08), (0, .08, H + .3), win, rt); box('frame_bot', (W + .16, .2, .06), (0, .04, 0), win, rt)
    box('outside', (W, .02, H + .2), (0, .25, (H + .2) / 2), mat('SkyGlow', 0xbfe3ff, 0, 1, emit=0xbfe3ff, emit_s=1.2), rt)
    box('head_rail', (W, .07, .07), (0, 0, H + .2), dark, rt, bev=.01)
    bot = node('bottom', rt, (0, 0, .1))
    box('bottom_rail', (W, .06, .03), (0, 0, 0), dark, bot, bev=.008)
    for k in range(n):
        z = .1 + (k + 1) * sp
        s = node(f'slat{k}', rt, (0, 0, z))
        box(f'slat_plate{k}', (W - .02, .05, .004), (0, 0, 0), slat, s, bev=.0015)
        clip(s, 'tilt', 'rotation_euler', [(0, (1.3, 0, 0)), (1.0, (0, 0, 0)), (2.0, (1.3, 0, 0))])
        zr = H + .14 - (n - k) * .008
        clip(s, 'raise', 'location', [(0, (0, 0, z)), (1.6, (0, 0, max(z, zr)))])
    clip(bot, 'raise', 'location', [(0, (0, 0, .1)), (1.6, (0, 0, H + .1))])
    for sx in (-.5, .5): tube(f'ladder_cord{sx}', [(sx * W * .8, .028, .1), (sx * W * .8, .028, H + .18)], .002, dark, rt, 4)
    tube('pull_cord', [(W / 2 - .06, -.04, H + .17), (W / 2 - .06, -.04, .8)], .003, dark, rt, 4)
    cyl('wand', .008, .7, (-W / 2 + .06, -.04, .4), mat('Wand', 0xe8e6e0, 0, .3), rt, 8)
    rest(1.0)

# ------------------------------------------------------------ giant reveal card ('flip'): question side -> answer side
def card_flip(rt):
    g = node('card', rt, (0, 0, 1.0))
    box('card_body', (1.3, .03, 1.9), (0, 0, 0), mat('CardCore', 0xffffff, 0, .5), g, bev=.06, seg=4)
    box('card_front', (1.16, .005, 1.76), (0, -.016, 0), mat('CardFront', MAG, 0, .45), g, bev=.05, seg=4)
    box('card_back', (1.16, .005, 1.76), (0, .016, 0), mat('CardBack', TEAL, 0, .45), g, bev=.05, seg=4)
    w = mat('CardInk', 0xffffff, 0, .4)
    text('q_mark', '?', 1.1, (0, -.02, -.38), w, g, .02)
    text('a_mark', '!', 1.1, (0, .02, -.38), w, g, .02, rot=(math.pi / 2, 0, math.pi))
    for i, (x, z) in enumerate(((-.48, .78), (.48, -.78))):
        for side, y in ((0, -.02), (1, .02)):
            sphere(f'pip{i}{side}', .05, (x, y, z), w, g, 12, 8, (1, .3, 1))
    cyl('stand', .35, .04, (0, 0, 0), mat('CardStand', 0x22252a, .3, .4), rt, 40)
    clip(g, 'flip', 'rotation_euler', [(0, (0, 0, 0)), (.25, (0, 0, .4)), (.9, (0, 0, math.pi))])
    clip(g, 'flip', 'location', [(0, (0, 0, 1.0)), (.45, (0, 0, 1.25)), (.9, (0, 0, 1.0))])
    rest(0)

# ------------------------------------------------------------ hanji sliding doors (changho, 'open'): lattice frames slide apart
def hanji_doors(rt):
    wood = mat('ChangWood', 0x8a5a36, 0, .55); paper = mat('Hanji', 0xf3ead5, 0, .9, transm=.15)
    W, H = .9, 2.0
    box('lintel', (2 * W + .3, .18, .14), (0, 0, H + .07), wood, rt, bev=.01)
    box('sill', (2 * W + .3, .2, .06), (0, 0, .03), wood, rt, bev=.01)
    for sx in (-1, 1): box(f'post{sx}', (.14, .18, H + .14), (sx * (W + .08), 0, (H + .14) / 2), wood, rt, bev=.01)
    box('room_glow', (2 * W, .02, H), (0, .2, H / 2 + .06), mat('RoomWarm', 0xffd9a0, 0, 1, emit=0xffd9a0, emit_s=1.5), rt)
    for side, sx in (('L', -1), ('R', 1)):
        d = node(f'door_{side}', rt, (sx * W / 2, sx * .025, .06))
        y = 0
        for z in (.03, H - .03): box(f'rail_{side}{z:.2f}', (W, .045, .06), (0, y, z), wood, d)
        for x in (-W / 2 + .03, W / 2 - .03): box(f'stile_{side}{x:.2f}', (.06, .045, H), (x, y, H / 2), wood, d)
        box(f'paper_{side}', (W - .1, .004, H - .1), (0, y + .012, H / 2), paper, d)
        for i in range(1, 6): box(f'mul_v{side}{i}', (.016, .03, H - .1), (-W / 2 + .05 + (W - .1) * i / 6, y, H / 2), wood, d)
        for j in range(1, 12): box(f'mul_h{side}{j}', (W - .1, .03, .016), (0, y, .05 + (H - .1) * j / 12), wood, d)
        cyl(f'pull_{side}', .025, .01, (-sx * (W / 2 - .12), y - .025, H * .48), M_brass(), d, 16, rot=(math.pi / 2, 0, 0))
        clip(d, 'open', 'location', [(0, (sx * W / 2, sx * .025, .06)), (1.4, (sx * (W / 2 + W * .92), sx * .025, .06))])
    rest(0)

# ------------------------------------------------------------ CRT TV switch-off ('off'): picture squashes to a line, then a dot
def crt_off(rt):
    shell = mat('CRTShell', 0x6e5a44, 0, .5); dark = mat('CRTDark', 0x1b1c1e, .2, .5)
    box('cabinet', (1.0, .8, .8), (0, .1, .55), shell, rt, bev=.06, seg=4)
    box('bezel', (.82, .05, .64), (0, -.31, .57), dark, rt, bev=.04, seg=3)
    sc = node('screen', rt, (0, -.34, .58))
    box('tube_face', (.7, .01, .52), (0, .005, 0), mat('Phosphor', 0x0b0d0e, .1, .2), sc, bev=.03, seg=3)
    pic = node('picture', sc, (0, -.004, 0))
    box('picture_glow', (.66, .004, .48), (0, 0, 0), M_glow('CRTGlow', 0xcfe8ff, 3.0), pic)
    for k in range(10): box(f'scanline{k}', (.66, .002, .006), (0, -.003, -.22 + k * .049), mat('Scan', 0x9fc4e6, 0, .5, emit=0x9fc4e6, emit_s=1), pic)
    dot = node('dot', sc, (0, -.006, 0))
    sphere('dot_glow', .02, (0, 0, 0), M_glow('CRTDot', 0xffffff, 6), dot, 12, 8, (1, .2, 1))
    for i in range(2): cyl(f'knob{i}', .035, .04, (.4, -.3, .75 - i * .14), dark, rt, 20, rot=(math.pi / 2, 0, 0))
    for sx in (-1, 1): cyl(f'tv_leg{sx}', .02, .16, (sx * .38, .1, 0), dark, rt, 8)
    tube('antenna_L', [(0, .2, .95), (-.35, .25, 1.5)], .008, M_steel(), rt, 6)
    tube('antenna_R', [(0, .2, .95), (.3, .3, 1.55)], .008, M_steel(), rt, 6)
    clip(pic, 'off', 'scale', [(0, (1, 1, 1)), (.25, (1.05, 1, .012)), (.45, (.004, 1, .006))])
    clip(dot, 'off', 'scale', [(0, (0, 0, 0)), (.38, (0, 0, 0)), (.45, (2.5, 2.5, 2.5)), (1.2, (0, 0, 0))])
    rest(0)

ASSETS = {'ka_tr_stage_curtain': stage_curtain, 'ka_tr_page_flip': page_flip, 'ka_tr_iris': iris_wipe, 'ka_tr_roller_shutter': roller_shutter,
          'ka_tr_paper_tear': paper_tear, 'ka_tr_projector': film_projector, 'ka_tr_countdown': countdown, 'ka_tr_folding_screen': folding_screen,
          'ka_tr_blinds': venetian_blinds, 'ka_tr_card_flip': card_flip, 'ka_tr_hanji_doors': hanji_doors, 'ka_tr_crt_off': crt_off}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
