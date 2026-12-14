"""Museum interior props (used inside ka_hero_grand_rotunda, also usable alone; origin kept, real scale).
winged statue (glint), grand chandelier (sway, flicker), display case (spin), tufted bench, rope barrier (sway),
framed painting with picture light (light), reception desk (ring), wall sconce (flicker), potted palm in urn (sway),
hanging banner (sway).  run: python3 a_museum.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils import Vector
from a_meta2 import M_glow

TEAL, MAG = 0x15aba4, 0xdb078f
OFF = (.001,) * 3
def node(name, parent, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); link(o, parent); o.location = loc; o.rotation_euler = rot; return o
def cyck(dur, vals):
    n = len(vals); return [(dur * i / n, vals[i]) for i in range(n)] + [(dur, vals[0])]
def stick(name, a, b, r, m, parent, n=12):
    a, b = Vector(a), Vector(b); d = b - a
    o = cyl(name, r, d.length, tuple(a), m, parent, n); o.rotation_euler = Vector((0, 0, 1)).rotation_difference(d).to_euler(); return o
MARBLE = lambda: mat('HeroMarble', 0xf1ebdf, 0, .45, coat=.15)
STATUE = lambda: mat('StatueMarble', 0xf6f2ea, 0, .35, coat=.3)
STONE = lambda: mat('HeroStone', 0xd9cfbd, 0, .6)
GOLD = lambda: mat('HeroGold', 0xd8b04a, 1, .22)
BRASS = lambda: mat('MuseumBrass', 0xb8903a, 1, .28)
WOOD = lambda: mat('MuseumWalnut', 0x3a2214, 0, .35, coat=.6)
VELVET = lambda: mat('Velvet', 0x8a1020, 0, .85)
CRYSTAL = lambda: mat('Crystal', 0xffffff, 0, .02, transm=1, ior=1.6, alpha=.6, coat=1)
GLASSC = lambda: mat('CaseGlass', 0xeaf4ff, 0, .02, transm=1, alpha=.18, ior=1.5, coat=1)
FLAME = lambda: M_glow('CandleFlame', 0xffd28a, 8)

# ------------------------------------------------------------ winged statue on a stepped plinth (hero centrepiece)
def winged_statue(rt):
    S = 1.0
    for k, (w, h) in enumerate(((2.6, .3), (2.2, .25), (1.7, 1.2))):
        z = sum(hh for _, hh in ((2.6, .3), (2.2, .25), (1.7, 1.2))[:k])
        box(f'ws_plinth{k}', (w, w, h), (0, 0, z + h / 2), MARBLE() if k < 2 else STONE(), rt, bev=.03)
    box('ws_plinth_cap', (1.9, 1.9, .15), (0, 0, 1.825), MARBLE(), rt, bev=.03)
    box('ws_plaque', (.9, .03, .3), (0, -.865, 1.15), GOLD(), rt, bev=.01)
    text('ws_plaque_text', 'KURO', .16, (0, -.885, 1.1), mat('PlaqueInk', 0x2a1a0a, 0, .5), rt, .005)
    fig = node('ws_figure', rt, (0, 0, 1.9))
    lathe('ws_robe', [(.55, 0), (.5, .15), (.42, .6), (.36, 1.1), (.3, 1.5), (.27, 1.75), (.3, 1.95), (.24, 2.1), (0, 2.12)], (0, 0, 0), STATUE(), fig, 32)
    random.seed(4)
    for k in range(14):
        a = k * 2 * math.pi / 14
        tube(f'ws_fold{k}', [(math.cos(a) * .52, math.sin(a) * .52, .02), (math.cos(a + .05) * .4, math.sin(a + .05) * .4, .7), (math.cos(a + .1) * .3, math.sin(a + .1) * .3, 1.4)], .035, STATUE(), fig, 6)
    sphere('ws_chest', .27, (0, -.02, 2.05), STATUE(), fig, 24, 12, (1.1, .8, 1.1))
    cyl('ws_neck', .08, .18, (0, 0, 2.25), STATUE(), fig, 16)
    sphere('ws_head', .15, (0, -.01, 2.52), STATUE(), fig, 24, 16, (.9, 1, 1.1))
    sphere('ws_hair', .155, (0, .03, 2.56), STATUE(), fig, 24, 12, (.95, 1, .9))
    for s in (-1, 1):
        tube(f'ws_arm{s}', [(s * .25, 0, 2.15), (s * .4, -.05, 2.5), (s * .32, -.1, 2.95)], .055, STATUE(), fig, 10)
        sphere(f'ws_hand{s}', .06, (s * .3, -.1, 3.0), STATUE(), fig, 12, 8)
    wr = node('ws_wreath', fig, (0, -.1, 3.08))
    torus('ws_wreath_s', .3, .035, (0, 0, 0), GOLD(), wr, 32, 8, rot=(math.pi / 2, 0, 0))
    for k in range(18):
        a = k * 2 * math.pi / 18
        sphere(f'ws_leaf{k}', .05, (math.cos(a) * .3, -.02, math.sin(a) * .3), GOLD(), wr, 8, 6, (1, .4, .55))
    clip(wr, 'glint', 'rotation_euler', cyck(4, [(0, 0, -.05), (0, 0, .05)]))
    for s in (-1, 1):
        wg = node(f'ws_wing{s}', fig, (s * .14, .18, 2.2), (0, 0, s * 1.15))
        for k in range(14):
            L = 1.75 - k * .085; ang = math.radians(12 + k * 5.5)
            pts = [(0, 0), (L * .45, .1), (L * .9, .06), (L, 0), (L * .9, -.035), (L * .45, -.06)]
            f = extrude_shape(f'ws_feather{s}{k}', pts, .035, STATUE(), wg)
            f.rotation_euler = (0, -ang if s > 0 else ang, 0)
            if s < 0: f.scale = (-1, 1, 1)
            f.location = (0, .012 * k, -.01 * k)
        clip(wg, 'glint', 'rotation_euler', cyck(4, [(0, 0, s * 1.15), (0, 0, s * 1.22)]))
    rest(0)

# ------------------------------------------------------------ grand crystal chandelier (hangs from z = top; origin at ceiling point)
def grand_chandelier(rt, drop=3.0):
    top = node('gc_hang', rt, (0, 0, drop + 2.4))
    stick('gc_chain', (0, 0, 0), (0, 0, -drop), .025, BRASS(), top, 8)
    body = node('gc_body', top, (0, 0, -drop))
    lathe('gc_stem', [(.06, 0), (.12, -.2), (.08, -.5), (.18, -.75), (.1, -1.1), (.22, -1.4), (.05, -1.7), (0, -1.75)], (0, 0, 0), GOLD(), body, 24)
    flames = []
    for tier, (R, z, n) in enumerate(((1.0, -1.25, 12), (.65, -.75, 8), (.35, -.35, 6))):
        torus(f'gc_ring{tier}', R, .03, (0, 0, z), GOLD(), body, 64, 8)
        for k in range(n):
            a = k * 2 * math.pi / n + tier * .2
            tip = (math.cos(a) * R, math.sin(a) * R, z)
            tube(f'gc_arm{tier}_{k}', [(math.cos(a) * .1, math.sin(a) * .1, z - .25), (math.cos(a) * R * .6, math.sin(a) * R * .6, z - .3), tip], .018, GOLD(), body, 6)
            cyl(f'gc_cup{tier}_{k}', .05, .05, tip, GOLD(), body, 12, r2=.07)
            cyl(f'gc_candle{tier}_{k}', .025, .16, (tip[0], tip[1], z + .05), mat('Candle', 0xfff8e8, 0, .4), body, 10)
            fl = node(f'gc_flame{tier}_{k}', body, (tip[0], tip[1], z + .25))
            sphere(f'gc_flame_s{tier}_{k}', .03, (0, 0, 0), FLAME(), fl, 8, 6, (1, 1, 1.8)); flames.append(fl)
            for d in range(3):
                sphere(f'gc_drop{tier}_{k}_{d}', .028 - d * .005, (tip[0] * (1 + .04 * d), tip[1] * (1 + .04 * d), z - .12 - d * .07), CRYSTAL(), body, 8, 6, (1, 1, 1.6))
        for k in range(n * 2):
            a = k * math.pi / n
            sphere(f'gc_swag{tier}_{k}', .022, (math.cos(a) * R * .85, math.sin(a) * R * .85, z - .18), CRYSTAL(), body, 6, 4)
    sphere('gc_finial', .12, (0, 0, -1.85), CRYSTAL(), body, 12, 8, (1, 1, 1.6))
    clip(top, 'sway', 'rotation_euler', cyck(6, [(.012, 0, 0), (0, .012, 0), (-.012, 0, 0), (0, -.012, 0)]))
    random.seed(17)
    for fl in flames:
        p = random.uniform(.8, 1.2)
        clip(fl, 'flicker', 'scale', cyck(.8, [(1, 1, 1), (.9, .9, p), (1.05, 1.05, .95), (.95, .95, 1.1)]))
    rest(0)
    return flames
grand_chandelier.keep_origin = True

# ------------------------------------------------------------ display case with turntable artifact
def display_case(rt):
    box('dc_cabinet', (.9, .9, .9), (0, 0, .45), WOOD(), rt, bev=.02)
    box('dc_kick', (.95, .95, .08), (0, 0, .04), mat('Plinth', 0x1a120a, 0, .5), rt)
    box('dc_trim', (.94, .94, .05), (0, 0, .9), BRASS(), rt, bev=.01)
    box('dc_label', (.3, .01, .12), (0, -.455, .7), BRASS(), rt, bev=.005)
    box('dc_glass', (.86, .86, .8), (0, 0, 1.33), GLASSC(), rt)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'dc_post{sx}{sy}', (.025, .025, .8), (sx * .43, sy * .43, 1.33), BRASS(), rt)
    box('dc_lid', (.92, .92, .05), (0, 0, 1.755), BRASS(), rt, bev=.01)
    tt = node('dc_turntable', rt, (0, 0, .93))
    cyl('dc_stand', .18, .06, (0, 0, 0), mat('Velvet', 0x8a1020, 0, .85), tt, 32)
    lathe('dc_vase', [(.07, .06), (.11, .1), (.16, .25), (.15, .38), (.08, .5), (.06, .58), (.1, .62), (0, .62)], (0, 0, 0), mat('VaseTerracotta', 0xb85a2a, 0, .5, coat=.4), tt, 40)
    torus('dc_vase_band', .158, .012, (0, 0, .3), mat('VaseBlack', 0x1a1410, 0, .5), tt, 40, 6)
    torus('dc_vase_band2', .13, .01, (0, 0, .42), GOLD(), tt, 40, 6)
    for s in (-1, 1): tube(f'dc_handle{s}', [(s * .08, 0, .52), (s * .17, 0, .5), (s * .15, 0, .38)], .012, mat('VaseTerracotta', 0xb85a2a, 0, .5, coat=.4), tt, 6)
    clip(tt, 'spin', 'rotation_euler', [(0, (0, 0, 0)), (12, (0, 0, 2 * math.pi))], linear=True)
    lg = node('dc_light', rt, (0, 0, 1.72))
    cyl('dc_light_s', .12, .02, (0, 0, 0), M_glow('CaseLight', 0xfff2d8, 5), lg, 20)
    rest(0)

# ------------------------------------------------------------ tufted museum bench
def museum_bench(rt):
    L = 1.9
    box('mb_seat', (L, .55, .14), (0, 0, .42), mat('Leather', 0x2a1a14, 0, .35, coat=.5), rt, bev=.05)
    for i in range(7):
        for j in range(2):
            sphere(f'mb_button{i}{j}', .015, (-L / 2 + .15 + i * (L - .3) / 6 + (j * .1), -.12 + j * .24, .49), BRASS(), rt, 8, 6)
    box('mb_rail', (L - .1, .5, .04), (0, 0, .33), WOOD(), rt, bev=.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl(f'mb_leg{sx}{sy}', .03, .33, (sx * (L / 2 - .1), sy * .2, 0), BRASS(), rt, 12, r2=.022)
    rest(0)

# ------------------------------------------------------------ rope barrier (3 stanchions, 2 velvet ropes)
def stanchion(name, parent, loc):
    s = node(name, parent, loc)
    lathe(f'{name}_base', [(.16, 0), (.16, .02), (.1, .05), (0, .06)], (0, 0, 0), BRASS(), s, 24)
    cyl(f'{name}_post', .025, .9, (0, 0, .05), BRASS(), s, 12)
    sphere(f'{name}_top', .045, (0, 0, .98), BRASS(), s, 12, 8)
    return s
def velvet_rope(name, parent, a, b, sag=.18, cname='sway', D=3.0):
    a, b = Vector(a), Vector(b)
    r = node(name, parent, tuple(a))
    d = b - a
    pts = [tuple(d * (i / 10) + Vector((0, 0, -sag * 4 * (i / 10) * (1 - i / 10)))) for i in range(11)]
    tube(f'{name}_s', pts, .018, VELVET(), r, 8)
    ax = d.normalized()
    k = math.atan2(ax.y, ax.x)
    clip(r, cname, 'rotation_euler', cyck(D, [(0, 0, 0), (math.cos(k + math.pi / 2) * .06, math.sin(k + math.pi / 2) * .06, 0)]))
    return r
def rope_barrier(rt):
    for i in range(3): stanchion(f'rb_st{i}', rt, (-1.2 + i * 1.2, 0, 0))
    for i in range(2): velvet_rope(f'rb_rope{i}', rt, (-1.2 + i * 1.2 + .03, 0, .9), (-1.2 + (i + 1) * 1.2 - .03, 0, .9))
    rest(0)

# ------------------------------------------------------------ framed painting with picture light (hangs on a wall facing -y; origin at wall point)
def framed_painting(rt, W=2.4, H=1.6):
    p = node('fp_canvas_node', rt, (0, -.04, 0))
    box('fp_backing', (W, .03, H), (0, .0, 0), mat('Canvas', 0xe8dcc0, 0, .8), p)
    layers = [(0x4a7ab8, .55, .45), (0xf0b070, .25, .2), (0xe87a5a, .12, .1)]
    box('fp_sky', (W * .96, .01, H * .6), (0, -.02, H * .2), mat('PaintSky', 0x6a9ad0, 0, .8), p)
    box('fp_sky_glow', (W * .96, .011, H * .2), (0, -.021, -.02), mat('PaintDusk', 0xf0b070, 0, .8), p)
    cyl('fp_sun', H * .1, .012, (W * .2, -.02, H * .02), mat('PaintSun', 0xffe8a0, 0, .6), p, 32, rot=(math.pi / 2, 0, 0))
    for k, (c, h, x) in enumerate(((0x3a5a4a, .35, -.25), (0x2a4a3a, .28, .2), (0x5a7a4a, .2, -.05))):
        prof = [(-W * .48, -H * .48)] + [(-W * .48 + W * .96 * i / 12, -H * .48 + H * (h + .08 * math.sin(i * .9 + k * 2))) for i in range(13)] + [(W * .48, -H * .48)]
        o = extrude_shape(f'fp_hill{k}', prof, .01, mat(f'PaintHill{k}', c, 0, .8), p); o.location = (0, -.025 - k * .003, 0)
    fr = .14
    for s in (-1, 1):
        box(f'fp_frame_v{s}', (fr, .1, H + fr * 2), (s * (W / 2 + fr / 2), -.04, 0), GOLD(), rt, bev=.03)
        box(f'fp_frame_h{s}', (W + fr * 2, .1, fr), (0, -.04, s * (H / 2 + fr / 2)), GOLD(), rt, bev=.03)
        box(f'fp_frame_iv{s}', (.03, .12, H), (s * (W / 2 + .01), -.06, 0), mat('FrameDark', 0x6a4a1a, 1, .4), rt)
        for t in (-1, 1): sphere(f'fp_rosette{s}{t}', .09, (s * (W / 2 + fr / 2), -.1, t * (H / 2 + fr / 2)), GOLD(), rt, 12, 8, (1, .5, 1))
    pl = node('fp_light', rt, (0, -.05, H / 2 + .25))
    tube('fp_light_arm', [(0, 0, 0), (0, -.2, .05), (0, -.35, 0)], .015, BRASS(), pl, 6)
    box('fp_light_hood', (W * .5, .08, .06), (0, -.38, -.02), BRASS(), pl, bev=.02)
    gl = node('fp_light_glow', pl, (0, -.38, -.055))
    box('fp_light_glow_s', (W * .48, .06, .01), (0, 0, 0), M_glow('PictureLight', 0xfff0d0, 6), gl)
    clip(gl, 'light', 'scale', [(0, OFF), (.3, OFF), (.5, (1, 1, 1)), (2, (1, 1, 1))])
    rest(2)
    return gl
framed_painting.keep_origin = True

# ------------------------------------------------------------ curved marble reception desk
def reception_desk(rt):
    R = 1.6
    lathe('rd_body', [(R - .5, 0), (R, 0), (R, 1.0), (R - .5, 1.0), (R - .5, 0)], (0, 0, 0), MARBLE(), rt, 64, close_top=False, close_bot=False).scale = (1, .6, 1)
    lathe('rd_top', [(R - .55, 1.0), (R + .06, 1.0), (R + .06, 1.06), (R - .55, 1.06), (R - .55, 1.0)], (0, 0, 0), mat('DeskTop', 0x1a1a1e, .3, .2, coat=1), rt, 64, close_top=False, close_bot=False).scale = (1, .6, 1)
    torus('rd_gold_band', R + .01, .02, (0, 0, .75), GOLD(), rt, 64, 6).scale = (1, .6, 1)
    sign = node('rd_sign', rt, (0, -R * .6 - .02, .45))
    text('rd_sign_text', 'INFORMATION', .14, (0, -.01, 0), GOLD(), sign, .01)
    bell = node('rd_bell', rt, (1.3, -.15, 1.06))
    lathe('rd_bell_s', [(.06, 0), (.07, .005), (.055, .04), (.02, .06), (0, .065)], (0, 0, 0), GOLD(), bell, 24)
    pl = node('rd_bell_plunger', bell, (0, 0, .065))
    cyl('rd_bell_pl_s', .008, .02, (0, 0, 0), GOLD(), pl, 8)
    clip(pl, 'ring', 'location', [(0, (0, 0, .065)), (.3, (0, 0, .065)), (.35, (0, 0, .055)), (.45, (0, 0, .065)), (1.5, (0, 0, .065))])
    lamp = node('rd_lamp', rt, (-1.32, .1, 1.06), (0, 0, math.pi / 2))
    cyl('rd_lamp_base', .07, .03, (0, 0, 0), BRASS(), lamp, 16)
    stick('rd_lamp_pole', (0, 0, .03), (0, 0, .4), .012, BRASS(), lamp, 8)
    box('rd_lamp_shade', (.3, .12, .08), (0, 0, .43), mat('BankerGreen', 0x1a6a3a, 0, .2, coat=1, alpha=.9), lamp, bev=.03)
    box('rd_lamp_glow', (.26, .1, .01), (0, 0, .39), M_glow('DeskLamp', 0xfff0c8, 5), lamp)
    for k in range(5): box(f'rd_brochure{k}', (.15, .21, .006), (.05 + k * .02, -.82, 1.065 + k * .006), mat(f'Brochure{k % 3}', [TEAL, MAG, 0xf0f0f0][k % 3], 0, .5), rt).rotation_euler = (0, 0, .1 * k)
    rest(0)
reception_desk.keep_origin = True

# ------------------------------------------------------------ wall sconce (origin at wall point, faces -y)
def wall_sconce(rt):
    box('sc_plate', (.18, .03, .35), (0, -.015, 0), BRASS(), rt, bev=.02)
    flames = []
    for s in (-1, 1):
        tube(f'sc_arm{s}', [(0, -.03, -.05), (s * .12, -.15, -.08), (s * .2, -.2, 0)], .015, BRASS(), rt, 8)
        cyl(f'sc_cup{s}', .04, .04, (s * .2, -.2, 0), BRASS(), rt, 12, r2=.055)
        lathe(f'sc_shade{s}', [(.03, .05), (.07, .1), (.1, .25), (0.0, .25)], (s * .2, -.2, 0), mat('SconceShade', 0xfff4e0, 0, .6, alpha=.85, double=True), rt, 24, close_top=False)
        fl = node(f'sc_flame{s}', rt, (s * .2, -.2, .12))
        sphere(f'sc_flame_s{s}', .045, (0, 0, 0), M_glow('SconceBulb', 0xffe0a8, 8), fl, 10, 8, (1, 1, 1.4)); flames.append(fl)
        clip(fl, 'flicker', 'scale', cyck(1.2, [(1, 1, 1), (.95, .95, .95), (1.03, 1.03, 1.03)]))
    rest(0)
    return flames
wall_sconce.keep_origin = True

# ------------------------------------------------------------ potted palm in a marble urn
def potted_palm(rt):
    lathe('pp_urn', [(.25, 0), (.3, .05), (.2, .15), (.32, .45), (.4, .7), (.42, .78), (.36, .8), (0, .78)], (0, 0, 0), MARBLE(), rt, 40)
    torus('pp_urn_rim', .41, .025, (0, 0, .78), GOLD(), rt, 40, 6)
    cyl('pp_soil', .37, .02, (0, 0, .76), mat('Soil', 0x2a1a10, 0, 1), rt, 32)
    random.seed(77)
    leaf = mat('PalmLeaf', 0x2a6a32, 0, .55)
    for k in range(11):
        a = k * 2 * math.pi / 11 + random.uniform(-.2, .2); L = random.uniform(1.0, 1.45); h = random.uniform(1.0, 1.6)
        fr = node(f'pp_frond{k}', rt, (0, 0, .78))
        P = lambda u: Vector((math.cos(a) * L * u, math.sin(a) * L * u, h * (2.1 * u - 1.5 * u * u)))
        tube(f'pp_stem{k}', [tuple(P(i / 8)) for i in range(9)], .013, mat('PalmStem', 0x5a6a2a, 0, .6), fr, 5)
        for j in range(16):
            u = .28 + j * .045; c = P(u); dt = (P(u + .01) - c).normalized()
            ll = .42 * (1 - (j / 16) ** 1.5) + .08
            for sd in (-1, 1):
                side = Vector((-math.sin(a), math.cos(a), 0)) * sd
                tip = c + side * ll + Vector((0, 0, -ll * .55)) + dt * ll * .3
                lf = stick(f'pp_leaf{k}_{j}{sd}', tuple(c), tuple(tip), .018, leaf, fr, 4)
                lf.scale = (1.6, .25, 1)
        clip(fr, 'sway', 'rotation_euler', cyck(5, [(0, 0, 0), (math.sin(a) * .04, -math.cos(a) * .04, 0)]))
    rest(0)

# ------------------------------------------------------------ hanging banner (origin at hanging rod, fabric hangs down along -z, faces -y)
def hanging_banner(rt, col=TEAL, label='KURO', L=6.0, W=1.6):
    stick('hb_rod', (-W / 2 - .15, 0, 0), (W / 2 + .15, 0, 0), .03, GOLD(), rt, 12)
    for s in (-1, 1): sphere(f'hb_rod_end{s}', .06, (s * (W / 2 + .15), 0, 0), GOLD(), rt, 12, 8)
    fab = mat(f'Banner{col:06x}', col, 0, .75, double=True)
    N = 8; seg = L / N; parent = rt
    nodes = []
    for i in range(N):
        n = node(f'hb_seg{i}', parent, (0, 0, 0 if i == 0 else -seg))
        box(f'hb_cloth{i}', (W, .012, seg + .01), (0, 0, -seg / 2), fab, n)
        nodes.append(n); parent = n
    tip = node('hb_tip', parent, (0, 0, -seg))
    tri = extrude_shape('hb_tail', [(-W / 2, 0), (W / 2, 0), (W / 2, -.5), (0, -.2), (-W / 2, -.5)], .012, fab, tip)
    for k in range(9): sphere(f'hb_tassel{k}', .02, (-W / 2 + k * W / 8, 0, -.5 + .3 * (1 - abs(k - 4) / 4)), GOLD(), tip, 6, 4)
    lbl = text('hb_label', label, W * .26, (0, -.012, -L * .05), mat('BannerInk', 0xffffff, 0, .5), nodes[1], .005)
    lbl.rotation_euler = (math.pi / 2, math.pi / 2, 0)
    torus('hb_emblem', W * .22, .03, (0, -.01, -seg * .6), GOLD(), nodes[4], 40, 8, rot=(math.pi / 2, 0, 0))
    for i, n in enumerate(nodes):
        clip(n, 'sway', 'rotation_euler', cyck(4, [(.015 * (1 + i * .3), 0, 0), (-.015 * (1 + i * .3), 0, 0)]))
    rest(0)
hanging_banner.keep_origin = True

for _f in (winged_statue, display_case, museum_bench, rope_barrier, potted_palm): _f.keep_origin = True

ASSETS = {'ka_winged_statue': winged_statue, 'ka_grand_chandelier': grand_chandelier, 'ka_display_case': display_case, 'ka_museum_bench': museum_bench,
          'ka_rope_barrier': rope_barrier, 'ka_framed_painting': framed_painting, 'ka_reception_desk': reception_desk, 'ka_wall_sconce': wall_sconce,
          'ka_potted_palm': potted_palm, 'ka_hanging_banner': hanging_banner}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
