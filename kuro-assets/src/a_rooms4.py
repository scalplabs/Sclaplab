"""Batch 30: idea-heavy interiors for philosophy/essay scenes (cutaways, open front -Y).
미술관 gallery (spot lights, paintings), 법정 courtroom (gavel), 감옥 cell (bar door slides), 도서관 library (ladder slides),
욕실 bathroom (shower runs), 강의실 lecture hall (chalk writing).  run: python3 a_rooms4.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from furn import *
from a_rooms2 import M_glow, floor, M_glowscreen

TEAL, MAG = 0x15aba4, 0xdb078f
BOOK = [0x8a2a2a, 0x2a3a6a, 0x2a6a3a, 0x6a5a2a, 0x4a2a5a, 0x1b1d21, 0xa87a3a, 0x3a5a6a, 0x7a3a2a, 0xd8c8a0]

def abstract_canvas(name, w, h, loc, rt, seed, rot=0.0):
    """framed painting: gilded frame + colour blocks / circles (stand-in art, no images needed)."""
    rnd = random.Random(seed)
    g = bpy.data.objects.new(name, None); link(g, rt); g.location = loc; g.rotation_euler = (0, 0, rot)
    fr = MB()
    for s in (-1, 1):
        fr.box((w + .16, .06, .08), (0, 0, s * (h / 2 + .04)), 0)
        fr.box((.08, .06, h), (s * (w / 2 + .04), 0, 0), 0)
    fr.box((w, .02, h), (0, .02, 0), 1)
    fr.done(f'{name}_frame', [mat('GiltFrame', 0xc9a24a, 1, .35), mat('Canvas', 0xf2eee4, 0, .85)], g, uv=0)
    pal = [(0xe8402c, 0x2e5ab0, 0xf2c230, 0x1b1d21), (TEAL, MAG, 0xf2eee4, 0x1b2a3a), (0x3a6a4a, 0xd8a060, 0x8a3a2a, 0xe8e0c8)][seed % 3]
    for k in range(rnd.randint(3, 6)):
        c = pal[k % 4]; m = mat(f'Paint{seed}_{k}', c, 0, .6)
        if rnd.random() < .5:
            box(f'{name}_blk{k}', (rnd.uniform(.15, w * .6), .004, rnd.uniform(.1, h * .5)), (rnd.uniform(-w / 4, w / 4), .005, rnd.uniform(-h / 4, h / 4)), m, g)
        else:
            cyl(f'{name}_dot{k}', rnd.uniform(.06, min(w, h) * .25), .004, (rnd.uniform(-w / 4, w / 4), .008, rnd.uniform(-h / 4, h / 4)), m, g, 32, rot=(math.pi / 2, 0, 0))
    return g

# ------------------------------------------------------------ 미술관 gallery
def room_gallery(rt):
    W, D, H, t = 8.0, 5.0, 3.6, .15
    floor('floor', W, D, mat('GalleryFloor', 0xffffff, 0, .35, tex='wood_oak_col.jpg', ntex='wood_oak_nrm.jpg', nstr=.4, coat=.3), rt, 1.5)
    mb = MB()
    wall(mb, 'x', D / 2, -W / 2, W / 2, H, t, [], 0)
    wall(mb, 'y', -W / 2, -D / 2, D / 2, H, t, [], 0)
    wall(mb, 'y', W / 2, -D / 2, D / 2, H, t, [(0, 1.8, 0, 2.6)], 0)
    for x in (-2.4, 0, 2.4): mb.box((.06, D, .12), (x, 0, H - .06), 2)   # track lights rails
    baseboard(mb, W, D, 2)
    mb.done('walls', [M_paint('GalleryWall', 0xf4f2ee), M_paint('GalleryCeil', 0xffffff), mat('TrackBlack', 0x1b1d21, .4, .4)], rt, uv=1.0)
    arts = [(-2.6, 1.6, 1.2, 0), (0, 2.2, 1.5, 1), (2.6, 1.2, 1.6, 2)]
    for k, (x, w, h, sd) in enumerate(arts):
        abstract_canvas(f'painting{k}', w, h, (x, D / 2 - .1, 1.75), rt, sd)
        box(f'label{k}', (.18, .01, .1), (x + w / 2 + .25, D / 2 - .08, 1.35), mat('LabelCard', 0xffffff, 0, .6), rt)
        sp = bpy.data.objects.new(f'spot{k}', None); link(sp, rt); sp.location = (x, .6, H - .12)
        cyl(f'spot_can{k}', .07, .2, (0, 0, -.2), mat('TrackBlack', 0x1b1d21, .4, .4), sp, 16, rot=(-.9, 0, 0))
        sphere(f'spot_lens{k}', .05, (0, .17, -.34), M_glow('SpotWarm', 0xfff0d0, 12), sp, 12, 8)
        cone = cyl(f'spot_beam{k}', .05, 2.2, (0, .15, -.3), mat('BeamWarm', 0xfff2d8, 0, 1, emit=0xfff2d8, emit_s=.5, alpha=.12, double=True), sp, 24, r2=.6, rot=(-2.25, 0, 0))
    abstract_canvas('painting_side', 1.4, 1.0, (-W / 2 + .1, 0, 1.75), rt, 4, rot=math.pi / 2)
    # bench, rope barrier, plinth with sculpture
    mb2 = MB(); mb2.box((2.0, .5, .08), (0, .2, .45), 0)
    for x in (-.8, .8): mb2.box((.08, .45, .41), (x, .2, .2), 1)
    mb2.done('bench', [M_oak(), M_steel()], rt, uv=1.0)
    for k, x in enumerate((-2.6, -1.3, 0, 1.3, 2.6)):
        cyl(f'post{k}', .03, .95, (x, 1.6, 0), mat('BrassPost', 0xc9a24a, 1, .3), rt, 12)
        cyl(f'post_base{k}', .12, .03, (x, 1.6, 0), mat('BrassPost', 0xc9a24a, 1, .3), rt, 24)
        if k < 4: tube(f'rope{k}', [Vector((x, 1.6, .9)), Vector((x + .65, 1.6, .72)), Vector((x + 1.3, 1.6, .9))], .018, mat('RopeVelvet', 0x8a1a2a, 0, .8), rt, 8)
    box('plinth', (.6, .6, 1.0), (2.8, -.8, .5), M_paint('PlinthWhite', 0xffffff, .5), rt, bev=.01)
    lathe('sculpture', [(0, 0), (.15, 0), (.08, .2), (.18, .45), (.05, .7), (.12, .82), (0, .9)], (2.8, -.8, 1.0), mat('Bronze', 0x7a5a2a, 1, .4), rt, 32)

# ------------------------------------------------------------ 법정 courtroom ('gavel')
def room_courtroom(rt):
    W, D, H, t = 9.0, 7.0, 4.2, .15
    floor('floor', W, D, mat('CourtFloor', 0xffffff, 0, .4, tex='wood_walnut_col.jpg', ntex='wood_walnut_nrm.jpg', nstr=.5, coat=.3), rt, 1.5)
    Wd = mat('CourtWood', 0xffffff, 0, .45, tex='wood_walnut_col.jpg', rtex='wood_walnut_rgh.jpg', ntex='wood_walnut_nrm.jpg', nstr=.5)
    mb = MB()
    wall(mb, 'x', D / 2, -W / 2, W / 2, H, t, [], 0)
    wall(mb, 'y', -W / 2, -D / 2, D / 2, H, t, [(0, 1.6, 1.4, 2.0)], 0)
    window(mb, 'y', -W / 2, 0, 1.6, 1.4, 2.0, 2, 3)
    wall(mb, 'y', W / 2, -D / 2, D / 2, H, t, [(-2.0, 1.6, 0, 2.6)], 0)
    for x in [-W / 2 + .2 + k * (W - .4) / 9 for k in range(10)]: mb.box((.05, .04, 1.4), (x, D / 2 - .1, .7), 1)
    mb.box((W, .06, .06), (0, D / 2 - .1, 1.42), 1)
    mb.done('walls', [M_paint('CourtWall', 0xe8e0d0), Wd, mat('WinSky', 0xbfe0f5, 0, .1, emit=0xcfe8ff, emit_s=1.2), M_fw()], rt, uv=1.0)
    # judge's bench (raised), emblem, flags
    j = MB()
    j.box((3.6, 1.2, .35), (0, D / 2 - 1.0, .175), 0)
    j.box((3.6, .12, 1.4), (0, D / 2 - 1.55, .7), 0)
    j.box((3.8, .3, .06), (0, D / 2 - 1.55, 1.43), 0)
    j.box((3.4, .8, .05), (0, D / 2 - 1.15, 1.15), 0)
    for x in (-1.2, 0, 1.2): j.box((.6, .03, .9), (x, D / 2 - 1.62, .7), 1)
    # witness stand + two counsel tables + gallery benches + bar rail
    j.box((1.2, 1.0, .25), (2.6, D / 2 - 1.4, .125), 0); j.box((1.2, .08, 1.1), (2.6, D / 2 - 1.9, .55), 0); j.box((.08, 1.0, 1.1), (2.0, D / 2 - 1.4, .55), 0)
    for x in (-2.0, 2.0):
        j.box((2.2, .9, .05), (x, -.2, .74), 0)
        for sx in (-1, 1): j.box((.06, .8, .72), (x + sx * 1.0, -.2, .36), 0)
    j.box((W - 1, .08, .9), (0, -1.2, .45), 0)
    for r in range(2):
        y = -2.0 - r * 1.0
        for x in (-2.4, 2.4):
            j.box((3.4, .45, .06), (x, y, .45), 0); j.box((3.4, .06, .5), (x, y - .22, .7), 0)
            for sx in (-1, 1): j.box((.06, .5, .45), (x + sx * 1.65, y, .225), 0)
    j.done('furniture', [Wd, mat('Panel', 0x5a3a2a, 0, .5)], rt, uv=1.0)
    lathe('emblem', [(0, 0), (.5, 0), (.5, .04), (0, .04)], (0, D / 2 - .1, 3.0), mat('EmblemGold', 0xc9a24a, 1, .3), rt, 48).rotation_euler = (math.pi / 2, 0, 0)
    sc = bpy.data.objects.new('emblem_scales', None); link(sc, rt); sc.location = (0, D / 2 - .16, 3.0)
    cyl('sc_post', .012, .5, (0, 0, -.25), mat('Ink', 0x1b1d21, 0, .5), sc, 8)
    box('sc_beam', (.5, .01, .015), (0, 0, .22), mat('Ink', 0x1b1d21, 0, .5), sc)
    for s in (-1, 1): sphere(f'sc_pan{s}', .07, (s * .25, 0, .05), mat('Ink', 0x1b1d21, 0, .5), sc, 16, 8, (1, .2, .4))
    for s in (-1, 1):
        cyl(f'flag_pole{s}', .02, 2.6, (s * 2.2, D / 2 - .4, 0), mat('BrassPost', 0xc9a24a, 1, .3), rt, 10)
        sphere(f'flag_top{s}', .05, (s * 2.2, D / 2 - .4, 2.63), mat('BrassPost', 0xc9a24a, 1, .3), rt, 12, 8)
        curtain(f'flag{s}', .7, 1.0, M_fab(f'Flag{s}', TEAL if s < 0 else 0xf2f2ee), rt, (s * 2.2 + .37, D / 2 - .4, 1.5), folds=4, depth=.04, rot=math.pi / 2, seed=s + 2)
    # gavel + block (clip 'gavel')
    box('gavel_block', (.12, .12, .03), (.6, D / 2 - 1.15, 1.19), Wd, rt, bev=.005)
    gv = bpy.data.objects.new('gavel', None); link(gv, rt); gv.location = (.75, D / 2 - 1.15, 1.25)
    cyl('gavel_handle', .012, .25, (0, 0, 0), Wd, gv, 12, rot=(0, -math.pi / 2, 0))
    cyl('gavel_head', .035, .12, (-.26, -.06, 0), Wd, gv, 20, rot=(math.pi / 2, 0, 0))
    clip(gv, 'gavel', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, .9, 0)), (.42, (0, -.1, 0)), (.55, (0, .05, 0)), (.8, (0, 0, 0))])
    ch = MB()
    for x in (-1.2, 0, 1.2): chair(ch, x, D / 2 - .7, math.pi, 0, 1, h=.85, back=.9)
    ch.done('judge_chairs', [mat('LeatherBlack', 0xffffff, 0, .45, tex='leather_black_col.jpg', ntex='leather_black_nrm.jpg', nstr=.5), M_steel()], rt, uv=1.0)
    for x in (-2.0, 2.0):
        box(f'papers{x}', (.3, .22, .02), (x + .3, -.2, .78), M_paint('PaperWhite', 0xf7f5ef), rt)
        cyl(f'water_glass{x}', .03, .1, (x - .5, -.1, .765), mat('CupGlass', 0xf2f8fa, 0, .03, transm=.9), rt, 16)
    for k in range(3): box(f'ceil_light{k}', (.8, .8, .04), (-2.5 + k * 2.5, 0, H - .02), M_glow('CourtLight', 0xfff6e8, 4), rt)

# ------------------------------------------------------------ 감옥 prison cell ('door' slides open)
def room_prison_cell(rt):
    W, D, H, t = 3.0, 3.4, 2.8, .2
    floor('floor', W, D, M_conc(), rt, 1)
    mb = MB()
    wall(mb, 'x', D / 2, -W / 2, W / 2, H, t, [(.4, .5, 1.9, .35)], 0)
    wall(mb, 'y', -W / 2, -D / 2, D / 2, H, t, [], 0)
    wall(mb, 'y', W / 2, -D / 2, D / 2, H, t, [], 0)
    for k in range(4): mb.cyl(.012, .35, (.4 - .18 + k * .12, D / 2, 1.9), 1, 8)
    mb.done('walls', [mat('CellWall', 0xffffff, 0, .9, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=.8), mat('Bars', 0x3a3d42, .8, .4)], rt, uv=1.0)
    # front bars: fixed half + sliding door
    Br = mat('Bars', 0x3a3d42, .8, .4)
    fx = MB()
    for k in range(8): fx.cyl(.018, H, (-W / 2 + .1 + k * .17, -D / 2, 0), 0, 10)
    for z in (.1, 1.1, H - .1): fx.box((1.4, .04, .05), (-W / 2 + .7, -D / 2, z), 0)
    fx.box((W, .08, .12), (0, -D / 2, H - .06), 0)
    fx.done('bars_fixed', [Br], rt, uv=0)
    dr = bpy.data.objects.new('bar_door', None); link(dr, rt); dr.location = (.75, -D / 2 - .06, 0)
    for k in range(8): cyl(f'door_bar{k}', .018, H - .15, (-.6 + k * .17, 0, 0), Br, dr, 10)
    for z in (.1, 1.1, H - .2): box(f'door_rail{k}{z}', (1.3, .04, .05), (0, 0, z), Br, dr)
    box('lock_box', (.12, .08, .18), (-.6, -.01, 1.05), Br, dr, bev=.01)
    clip(dr, 'door', 'location', [(0, (.75, -D / 2 - .06, 0)), (.3, (.75, -D / 2 - .06, 0)), (1.3, (-.55, -D / 2 - .06, 0))])
    # cot, thin mattress, blanket, steel toilet+sink, tally marks
    box('cot', (.75, 1.9, .06), (-W / 2 + .45, .5, .45), M_steel(), rt)
    for y in (-.4, 1.4): box(f'cot_leg{y}', (.7, .05, .45), (-W / 2 + .45, y, .225), M_steel(), rt)
    box('mattress', (.7, 1.85, .08), (-W / 2 + .45, .5, .52), M_fab('CellMattress', 0xb8b4a8), rt, bev=.03)
    box('blanket', (.72, .9, .03), (-W / 2 + .45, .1, .57), M_fab('CellBlanket', 0x5a5e52), rt, bev=.01)
    lathe('toilet', [(0, 0), (.16, 0), (.2, .3), (.21, .4), (.17, .42), (0, .35)], (W / 2 - .35, D / 2 - .45, 0), mat('SteelPolish', 0xd8dce0, 1, .15), rt, 32)
    box('sink', (.35, .3, .08), (W / 2 - .2, .5, .8), mat('SteelPolish', 0xd8dce0, 1, .15), rt, bev=.02)
    for g in range(4):
        for k in range(5):
            if k < 4: box(f'tally{g}{k}', (.006, .01, .12), (-W / 2 + .11, -.4 + g * .2 + k * .03, 1.5), mat('Chalk', 0xe8e8e0, 0, .9), rt)
            else: box(f'tally{g}{k}', (.006, .01, .15), (-W / 2 + .11, -.4 + g * .2 + .045, 1.5), mat('Chalk', 0xe8e8e0, 0, .9), rt).rotation_euler = (.9, 0, 0)
    beam = box('window_beam', (.4, 2.4, .01), (.4, .6, 1.3), mat('BeamCool', 0xdfeeff, 0, 1, emit=0xdfeeff, emit_s=.4, alpha=.05, double=True), rt)
    beam.rotation_euler = (.6, 0, 0)
    cyl('ceil_bulb_wire', .005, .4, (0, 0, H - .4), Br, rt, 6)
    sphere('ceil_bulb', .05, (0, 0, H - .45), M_glow('Bulb', 0xffd49a, 8), rt, 12, 8)
    rest(0)

# ------------------------------------------------------------ 도서관 library ('ladder' slides along the shelf)
def room_library(rt):
    W, D, H, t = 8.0, 6.0, 4.4, .15
    floor('floor', W, D, mat('LibFloor', 0xffffff, 0, .4, tex='wood_dark_col.jpg', ntex='wood_dark_nrm.jpg', nstr=.5, coat=.3), rt, 1.5)
    Wd = mat('LibWood', 0xffffff, 0, .45, tex='wood_walnut_col.jpg', rtex='wood_walnut_rgh.jpg', ntex='wood_walnut_nrm.jpg', nstr=.5)
    mb = MB()
    wall(mb, 'x', D / 2, -W / 2, W / 2, H, t, [], 0)
    wall(mb, 'y', -W / 2, -D / 2, D / 2, H, t, [(0, 1.4, 1.2, 2.6)], 0)
    window(mb, 'y', -W / 2, 0, 1.4, 1.2, 2.6, 2, 1)
    wall(mb, 'y', W / 2, -D / 2, D / 2, H, t, [], 0)
    mb.done('walls', [M_paint('LibWall', 0x6a4a3a), Wd, mat('WinSky', 0xbfe0f5, 0, .1, emit=0xcfe8ff, emit_s=1.2)], rt, uv=1.0)
    rnd = random.Random(8)
    sh = MB()
    def shelf(x0, x1, y, face, levels=8, Hs=H - .3):
        sh.box((x1 - x0, .4, .06), ((x0 + x1) / 2, y, .03), 0)
        sh.box((x1 - x0, .03, Hs), ((x0 + x1) / 2, y + face * .2, Hs / 2), 0)
        n = max(1, int((x1 - x0) / 1.0))
        for i in range(n + 1): sh.box((.05, .4, Hs), (x0 + i * (x1 - x0) / n, y, Hs / 2), 0)
        for lv in range(levels + 1):
            z = .1 + lv * (Hs - .2) / levels
            sh.box((x1 - x0, .4, .04), ((x0 + x1) / 2, y, z), 0)
            if lv == levels: continue
            x = x0 + .05
            while x < x1 - .1:
                bw = rnd.uniform(.03, .07); bh = rnd.uniform(.22, (Hs - .2) / levels - .06)
                if rnd.random() < .06: x += .12; continue
                tilt = rnd.random() < .05
                sh.box((bw, rnd.uniform(.22, .3), bh), (x + bw / 2, y - face * .02, z + .02 + bh / 2), 1 + rnd.randrange(len(BOOK)), ry=(.2 if tilt else 0))
                x += bw + .004
    shelf(-W / 2 + .2, W / 2 - .2, D / 2 - .25, 1)
    for x in (-2.6, 2.6): shelf(x - .9, x + .9, .6, 1, levels=5, Hs=2.0)
    sh.done('shelves', [Wd] + [mat(f'Book{k}', c, 0, .6) for k, c in enumerate(BOOK)], rt, uv=1.0)
    # rolling ladder on a rail along the back shelf
    tube('ladder_rail', [Vector((-W / 2 + .2, D / 2 - .6, H - .7)), Vector((W / 2 - .2, D / 2 - .6, H - .7))], .02, mat('BrassPost', 0xc9a24a, 1, .3), rt, 8)
    ld = bpy.data.objects.new('ladder', None); link(ld, rt); ld.location = (-2.5, D / 2 - .6, 0)
    lm = MB()
    for s in (-1, 1): lm.box((.05, .05, H - .6), (s * .25, -.35, (H - .6) / 2), 0, rx=-.18)
    for k in range(11): lm.box((.5, .05, .03), (0, -.35 - (H - .6) * math.tan(.18) * (.5 - k / 11) + .0, .3 + k * .33), 0)
    lm.done('ladder_wood', [Wd], ld, uv=1.0)
    for s in (-1, 1): cyl(f'ladder_wheel{s}', .04, .03, (s * .25, -.62, .04), mat('Wheel', 0x2b2d30, 0, .5), ld, 12, rot=(0, math.pi / 2, 0))
    clip(ld, 'ladder', 'location', [(0, (-2.5, D / 2 - .6, 0)), (2.5, (2.0, D / 2 - .6, 0))])
    # reading table with green banker lamps, chairs, open book
    tb = MB(); table(tb, 0, -1.8, 2.6, 1.0, .76, 0, 0)
    for x in (-.8, .8):
        chair(tb, x, -2.5, 0, 0, 0, h=.46)
        chair(tb, x, -1.1, math.pi, 0, 0, h=.46)
    tb.done('reading_table', [Wd], rt, uv=1.0)
    for x in (-.7, .7):
        cyl(f'lamp_base{x}', .07, .02, (x, -1.8, .76), mat('BrassPost', 0xc9a24a, 1, .3), rt, 20)
        cyl(f'lamp_stem{x}', .01, .3, (x, -1.8, .78), mat('BrassPost', 0xc9a24a, 1, .3), rt, 8)
        sh2 = cyl(f'lamp_shade{x}', .08, .32, (x - .16, -1.8, 1.06), mat('BankerGreen', 0x1e6a3a, .2, .15, transm=.3, emit=0x1e6a3a, emit_s=.4), rt, 24, rot=(0, math.pi / 2, 0))
        sh2.scale = (1, 1, 1)
        box(f'lamp_glow{x}', (.28, .1, .01), (x, -1.8, .995), M_glow('LampWarm', 0xffd49a, 6), rt)
    ob = box('open_book_l', (.22, .3, .015), (-.12, -1.75, .78), M_paint('PaperWhite', 0xf7f5ef), rt); ob.rotation_euler = (0, -.12, 0)
    ob = box('open_book_r', (.22, .3, .015), (.12, -1.75, .78), M_paint('PaperWhite', 0xf7f5ef), rt); ob.rotation_euler = (0, .12, 0)
    for k in range(3): box(f'stack_book{k}', (.24, .32, .05), (1.0, -1.6, .79 + k * .05), mat(f'Book{k}', BOOK[k], 0, .6), rt, bev=.004).rotation_euler = (0, 0, k * .2)
    globe = sphere('globe', .2, (-W / 2 + .8, -D / 2 + .9, 1.05), mat('GlobeMap', 0xffffff, 0, .5, tex='globe_col.jpg'), rt, 32, 16)
    lathe('globe_stand', [(0, 0), (.2, 0), (.05, .1), (.04, .8), (0, .8)], (-W / 2 + .8, -D / 2 + .9, 0), Wd, rt, 24)
    for k in range(3):
        cyl(f'chandelier_wire{k}', .005, .8, (-2.5 + k * 2.5, -.5, H - .8), M_steel(), rt, 6)
        sphere(f'chandelier{k}', .14, (-2.5 + k * 2.5, -.5, H - .9), M_glow('ChandWarm', 0xffe0b0, 5), rt, 16, 10)

# ------------------------------------------------------------ 욕실 bathroom ('shower' water streams)
def room_bathroom(rt):
    W, D, H, t = 2.6, 2.4, 2.4, .12
    floor('floor', W, D, mat('BathFloor', 0xffffff, 0, .4, tex='tile_checker_col.jpg', ntex='tile_checker_nrm.jpg', nstr=.4), rt, .6)
    Tl = mat('BathTile', 0xffffff, 0, .15, tex='tile_white_col.jpg', ntex='tile_white_nrm.jpg', nstr=.5, coat=.6)
    mb = MB()
    wall(mb, 'x', D / 2, -W / 2, W / 2, H, t, [], 0)
    wall(mb, 'y', -W / 2, -D / 2, D / 2, H, t, [], 0)
    wall(mb, 'y', W / 2, -D / 2, D / 2, H, t, [(-.6, .8, 0, 2.0)], 0)
    mb.done('walls', [Tl], rt, uv=.6)
    Cer = mat('Ceramic', 0xfafaf8, 0, .12, coat=.8); Ch = mat('Chrome', 0xe8eaee, 1, .1)
    # toilet
    lathe('toilet_bowl', [(0, 0), (.13, 0), (.18, .25), (.2, .38), (.16, .4), (0, .32)], (.6, D / 2 - .45, 0), Cer, rt, 32).scale = (1, 1.25, 1)
    box('toilet_tank', (.4, .18, .38), (.6, D / 2 - .14, .55), Cer, rt, bev=.03)
    lid = bpy.data.objects.new('toilet_lid', None); link(lid, rt); lid.location = (.6, D / 2 - .25, .42)
    sphere('lid_shell', .2, (0, -.22, 0), Cer, lid, 24, 8, (.9, 1.2, .08))
    clip(lid, 'lid', 'rotation_euler', [(0, (0, 0, 0)), (.8, (-1.5, 0, 0))])
    # vanity + mirror + toothbrush cup
    box('vanity', (.7, .45, .8), (-.2, D / 2 - .25, .4), mat('VanityWood', 0xffffff, 0, .5, tex='wood_oak_col.jpg', ntex='wood_oak_nrm.jpg', nstr=.4), rt, bev=.01)
    lathe('basin', [(0, 0), (.06, 0), (.2, .1), (.22, .14), (.21, .145), (.19, .11), (0, .03)], (-.2, D / 2 - .25, .8), Cer, rt, 32)
    cyl('faucet', .015, .2, (-.2, D / 2 - .05, .8), Ch, rt, 12)
    cyl('faucet_spout', .012, .1, (-.2, D / 2 - .05, 1.0), Ch, rt, 12, rot=(math.pi / 2, 0, 0))
    box('mirror', (.7, .02, .8), (-.2, D / 2 - .01, 1.55), mat('Mirror', 0xf2f4f6, 1, .02), rt)
    box('mirror_light', (.7, .03, .04), (-.2, D / 2 - .02, 1.98), M_glow('MirrorLight', 0xfff6e8, 5), rt)
    cyl('brush_cup', .035, .1, (.12, D / 2 - .1, .8), mat('CupBlue', 0x9ec6e0, 0, .3), rt, 16)
    for k, c in enumerate((TEAL, MAG)): cyl(f'toothbrush{k}', .006, .2, (.11 + k * .02, D / 2 - .1, .82), mat(f'Brush{k}', c, 0, .4), rt, 8)
    # shower corner with glass screen, head, water streams
    box('shower_tray', (1.0, 1.0, .04), (-W / 2 + .5, -.1, .02), Cer, rt)
    box('glass_screen', (.02, 1.0, 1.9), (-W / 2 + 1.0, -.1, .97), mat('ShowerGlass', 0xf2f8fa, 0, .02, transm=.95), rt)
    cyl('shower_pipe', .015, 1.9, (-W / 2 + .08, .3, .2), Ch, rt, 12)
    cyl('shower_arm', .012, .3, (-W / 2 + .08, .3, 2.05), Ch, rt, 12, rot=(0, math.pi / 2, 0))
    cyl('shower_head', .1, .03, (-W / 2 + .38, .3, 2.02), Ch, rt, 24)
    rnd = random.Random(2)
    for k in range(14):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(0, .07)
        x, y = -W / 2 + .38 + math.cos(a) * r, .3 + math.sin(a) * r
        st = cyl(f'water{k}', .003, 1.95, (x, y, .05), mat('WaterStream', 0xeaf6ff, 0, .05, transm=.6, alpha=.6), rt, 6)
        t0 = rnd.uniform(0, .3)
        clip(st, 'shower', 'scale', [(0, (1, 1, .05)), (t0, (1, 1, .05)), (t0 + .4, (1, 1, 1)), (2, (1, 1, 1))])
    steam = sphere('steam', .6, (-W / 2 + .5, -.1, 1.7), mat('Steam', 0xffffff, 0, 1, alpha=.12, double=True), rt, 16, 10, (1, 1, .5))
    clip(steam, 'shower', 'scale', [(0, (0, 0, 0)), (.6, (0, 0, 0)), (2, (1, 1, 1))])
    # towel rail, towel, bath mat, washing basket, slippers (Korean bathroom slippers!)
    cyl('towel_rail', .012, .6, (W / 2 - .07, .5, 1.3), Ch, rt, 10, rot=(math.pi / 2, 0, 0))
    curtain('towel', .5, .6, M_fab('Towel', 0xf2d8c0), rt, (W / 2 - .09, .5, .7), folds=5, depth=.03, rot=math.pi / 2, seed=1)
    box('bath_mat', (.6, .4, .015), (-.2, D / 2 - .8, .008), M_fab('BathMat', 0x9ec6e0), rt, bev=.005)
    for s in (-1, 1):
        box(f'slipper{s}', (.11, .26, .03), (W / 2 - .5 + s * .08, -D / 2 + .4, .015), mat('SlipperBlue', 0x2e6be6, 0, .5), rt, bev=.012)
        box(f'slipper_strap{s}', (.12, .1, .04), (W / 2 - .5 + s * .08, -D / 2 + .47, .04), mat('SlipperBlue', 0x2e6be6, 0, .5), rt, bev=.015)
    box('ceil_light', (.4, .4, .03), (0, 0, H - .02), M_glow('BathLight', 0xf8fbff, 4), rt)
    door_leaf(rt, 'door', 'y', W / 2, -.6, .8, 2.0, M_paint('BathDoor', 0xf2f2ee, .4), side=-1, swing=-1)
    rest(0)

# ------------------------------------------------------------ 강의실 lecture hall ('write': chalk line draws itself)
def room_lecture_hall(rt):
    W, D, H, t = 10.0, 8.0, 4.0, .15
    floor('floor', W, D, mat('LectFloor', 0xffffff, 0, .7, tex='carpet_gray_col.jpg', ntex='carpet_gray_nrm.jpg', nstr=.6), rt, 1.5)
    mb = MB()
    wall(mb, 'x', D / 2, -W / 2, W / 2, H, t, [], 0)
    wall(mb, 'y', -W / 2, -D / 2, D / 2, H, t, [(-1.5, 1.6, 1.2, 2.0), (1.5, 1.6, 1.2, 2.0)], 0)
    for y in (-1.5, 1.5): window(mb, 'y', -W / 2, y, 1.6, 1.2, 2.0, 2, 1)
    wall(mb, 'y', W / 2, -D / 2, D / 2, H, t, [], 0)
    mb.done('walls', [M_paint('LectWall', 0xe8e4dc), M_fw(), mat('WinSky', 0xbfe0f5, 0, .1, emit=0xcfe8ff, emit_s=1.2), M_paint('Ceil', 0xffffff)], rt, uv=1.0)
    Wd = M_oak()
    # stage + lectern + chalkboard (two panels)
    st = MB(); st.box((W - .4, 2.0, .3), (0, D / 2 - 1.0, .15), 0)
    st.box((.7, .5, 1.1), (2.6, D / 2 - 1.5, .85), 1); st.box((.8, .55, .05), (2.6, D / 2 - 1.5, 1.42), 1, rx=-.25)
    st.box((6.4, .06, 1.6), (-.6, D / 2 - .1, 1.85), 2)
    st.box((6.6, .1, .08), (-.6, D / 2 - .14, 1.0), 1)
    for x in (-3.8, 2.6): st.box((.08, .08, 1.7), (x, D / 2 - .12, 1.85), 1)
    st.done('stage', [M_paint('StageGray', 0x5a5e64, .7), Wd, mat('Chalkboard', 0xffffff, 0, .9, tex='paint_green_col.jpg', rtex='paint_green_rgh.jpg')], rt, uv=1.0)
    Ck = mat('Chalk', 0xf2f2ea, 0, .9, emit=0xf2f2ea, emit_s=.15)
    text('board_title', 'COGITO, ERGO SUM', .22, (-.6, D / 2 - .14, 2.3), Ck, rt, .002)
    # the chalk underline grows (clip 'write')
    ul = box('board_underline', (3.4, .004, .02), (-.6, D / 2 - .14, 2.15), Ck, rt)
    clip(ul, 'write', 'scale', [(0, (0, 1, 1)), (1.5, (1, 1, 1))])
    text('board_note', '?  =  I  think', .14, (-.6, D / 2 - .14, 1.6), Ck, rt, .002)
    # tiered seats: 5 rows of curved desks stepping up toward the camera side
    tr = MB()
    for r in range(5):
        y = 1.2 - r * 1.0; z0 = r * .25
        tr.box((W - .4, 1.0, z0 + .001), (0, y - .2, z0 / 2), 0) if r else None
        tr.box((W - 2.0, .45, .04), (0, y, z0 + .74), 1)
        tr.box((W - 2.0, .04, .7), (0, y + .2, z0 + .37), 1)
        for x in [-(W - 2.6) / 2 + k * .75 for k in range(int((W - 2.6) / .75) + 1)]:
            tr.box((.48, .45, .06), (x, y - .5, z0 + .45), 2)
            tr.box((.48, .06, .45), (x, y - .74, z0 + .7), 2, rx=.15)
    tr.done('tiers', [M_paint('TierGray', 0x8a8e94, .8), Wd, M_fab('SeatRed', 0x9a2a2a)], rt, uv=1.0)
    sc = bpy.data.objects.new('projector_screen', None); link(sc, rt)
    box('screen_case', (2.4, .15, .12), (3.0, D / 2 - .4, H - .2), M_fw(), rt)
    box('screen', (2.3, .01, 1.5), (3.0, D / 2 - .4, H - 1.0), M_glowscreen('LectScreen', 0xeaf2ff, 1.2), rt)
    for k in range(3): box(f'ceil_light{k}', (2.0, .3, .03), (-3 + k * 3, 0, H - .02), M_glow('LectLight', 0xf4f8ff, 4), rt)

ASSETS = {'ka_room_gallery': room_gallery, 'ka_room_courtroom': room_courtroom, 'ka_room_prison_cell': room_prison_cell,
          'ka_room_library': room_library, 'ka_room_bathroom': room_bathroom, 'ka_room_lecture_hall': room_lecture_hall}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
